#!/usr/bin/env python3
"""Run the pytest suite with file-level parallelism.

Each ``tests/test_*.py`` file runs in its own pytest process, up to
``--jobs`` concurrent processes.  The Lean checker files (``*_lean.py``) are
grouped into a single sequential process because each invokes ``lake`` in
``proofs/lean``; running them concurrently could race on build artifacts.
The Round-16 test files are likewise grouped sequentially because several
lanes invoke ``run_all`` and rewrite committed ``data/results.json`` files
while the adversarial audit lanes hash those files for provenance.
Round-17 producer tests run in parallel first (each writes only its own lane);
round-17 audit tests then run sequentially after all producers finish so that
their committed-file hash/provenance reads are race-free.

Usage:
    python3 tools/run_tests_parallel.py [--jobs N] [test-file ...]

Environment overrides: ``REPRO_JOBS`` (default min(cpu_count, 16)),
``REPRO_TEST_TIMEOUT`` seconds per process (default 3600).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PASS_RE = re.compile(r"(\d+)\s+passed")
FAIL_RE = re.compile(r"(\d+)\s+failed")
ERR_RE = re.compile(r"(\d+)\s+error")


def _counts(text: str) -> tuple[int, int, int]:
    passed = sum(int(m) for m in PASS_RE.findall(text))
    failed = sum(int(m) for m in FAIL_RE.findall(text))
    errors = sum(int(m) for m in ERR_RE.findall(text))
    return passed, failed, errors


def _run(files: list[str], timeout: int) -> dict[str, object]:
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        *files,
    ]
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    t0 = time.time()
    try:
        proc = subprocess.run(
            cmd,
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        rc = proc.returncode
    except subprocess.TimeoutExpired as exc:
        out = f"TIMEOUT after {timeout}s\n{exc.stdout or ''}{exc.stderr or ''}"
        rc = 124
    return {
        "files": files,
        "rc": rc,
        "out": out,
        "secs": time.time() - t0,
        "counts": _counts(out),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--jobs", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=0)
    ap.add_argument("paths", nargs="*")
    args = ap.parse_args(argv)

    jobs = args.jobs or int(os.environ.get("REPRO_JOBS", "0") or 0)
    if jobs <= 0:
        jobs = min(os.cpu_count() or 8, 16)
    timeout = args.timeout or int(os.environ.get("REPRO_TEST_TIMEOUT", "3600") or 3600)

    if args.paths:
        files = list(args.paths)
    else:
        files = sorted(
            str(p.relative_to(ROOT)) for p in (ROOT / "tests").glob("test_*.py")
        )
    if not files:
        print("no test files found", file=sys.stderr)
        return 2

    lean_files = [f for f in files if Path(f).name.endswith("_lean.py")]
    round16_files = [f for f in files if Path(f).name.startswith("test_round16_") and not Path(f).name.endswith("_lean.py")]
    round17_files = [f for f in files if Path(f).name.startswith("test_round17_") and not Path(f).name.endswith("_lean.py")]

    def _is_round17_audit(f: str) -> bool:
        stem = Path(f).stem[len("test_round17_"):]
        parts = stem.split("_")
        return any(part.startswith("audit") or part in ("adv", "adv2") for part in parts)

    round17_audit_files = [f for f in round17_files if _is_round17_audit(f)]
    round17_prod_files = [f for f in round17_files if not _is_round17_audit(f)]
    grouped = set(lean_files) | set(round16_files)
    other_files = [f for f in files if f not in grouped and f not in round17_files]

    work: list[list[str]] = []
    if lean_files:
        work.append(lean_files)
    if round16_files:
        work.append(round16_files)
    work.extend([f] for f in round17_prod_files)
    work.extend([f] for f in other_files)

    t0 = time.time()
    results: list[dict[str, object]] = []

    def _run_stage(stage_work: list[list[str]]) -> None:
        if not stage_work:
            return
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(jobs, len(stage_work)))) as pool:
            futs = {pool.submit(_run, group, timeout): group for group in stage_work}
            for fut in concurrent.futures.as_completed(futs):
                res = fut.result()
                results.append(res)
                passed, failed, errors = res["counts"]
                label = res["files"][0] if len(res["files"]) == 1 else f"{len(res['files'])} grouped test files"
                if res["rc"] == 0:
                    print(
                        f"ok   {label} ({passed} passed, {res['secs']:.1f}s)",
                        flush=True,
                    )
                else:
                    print(
                        f"FAIL {label} (rc={res['rc']}, {passed} passed, {failed} failed, {errors} errors, {res['secs']:.1f}s)",
                        flush=True,
                    )

    _run_stage(work)
    # Round-17 audit files run after all producer files finish. Level-1 audits
    # are independent of one another; audit2/wave3_audit depend on level-1
    # audit lanes, and spec_adv runs after audit2.
    def _audit_name(f: str) -> str:
        return Path(f).stem[len("test_round17_"):]

    late2 = {"audit2", "wave3_audit"}
    late3 = {"spec_adv"}
    stage1_audits = [f for f in round17_audit_files if _audit_name(f) not in late2 | late3]
    stage2_audits = [f for f in round17_audit_files if _audit_name(f) in late2]
    stage3_audits = [f for f in round17_audit_files if _audit_name(f) in late3]
    _run_stage([[f] for f in stage1_audits])
    _run_stage([[f] for f in stage2_audits])
    _run_stage([[f] for f in stage3_audits])

    failures = [r for r in results if r["rc"] != 0]
    total_passed = sum(r["counts"][0] for r in results)
    total_time = time.time() - t0
    if failures:
        for res in failures:
            print("\n" + "=" * 72, flush=True)
            print("FAILED: " + " ".join(str(f) for f in res["files"]), flush=True)
            print("=" * 72, flush=True)
            print(res["out"], flush=True)
        print(
            f"\nparallel pytest: {total_passed} passed, {len(failures)} failing groups in {total_time:.1f}s (jobs={jobs})",
            flush=True,
        )
        return 1
    print(
        f"parallel pytest: {total_passed} passed across {len(files)} files in {total_time:.1f}s (jobs={jobs})",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
