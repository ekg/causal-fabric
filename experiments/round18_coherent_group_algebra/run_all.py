"""Deterministic runner for the Round-18 lane ``round18_coherent_group_algebra``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = sections.LANE
OWNER = sections.OWNER
ROUND = sections.ROUND
PREFIX = sections.PREFIX
COMMAND = sections.COMMAND
TEST_COMMAND = sections.TEST_COMMAND

SOURCE_NAMES = [
    "__init__.py",
    "core.py",
    "sections.py",
    "run_all.py",
    "notes.md",
    "claims.tsv",
]

PARAMETERS = {
    "exact_arithmetic": (
        "Python int and fractions.Fraction over Q; GF(2)/F_p labels; exact "
        "Gaussian-integer pairs for character-combination grid checks; no "
        "floating point, no RNG, no clock, no third-party library, no "
        "sibling-lane import"
    ),
    "field": sections.DEFINITIONS["fields"],
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": sections.DEFINITIONS["declared_caps"],
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results() -> dict:
    body = sections.build_all()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        **body,
    }


def write_results_and_manifest(results: dict):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round18_coherent_group_algebra.py"
    if test_path.exists():
        source_sha["tests/test_round18_coherent_group_algebra.py"] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "source_sha256": source_sha,
        "check_count": results["summary"]["check_count"],
        "claim_count": claim_count(),
        "evidence_type": (
            "exact integer/Fraction tensor, box, Fourier-characterization, "
            "group-algebra, cut-Gram and analytic-bias certificates; symbolic "
            "proof of the new Q(T_trivial^{tensor n}) <= 4^n - 2 theorem and "
            "of the contraction asymptotic no-go; cited primary theorems with "
            "exact versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "New theorem: Q(T_trivial^{tensor n}) <= 4^n - 2 for all n>=1 over "
            "fields of char != 2 (proved by a Fourier-domain characterization "
            "and rank/support analysis), reproving Q(T_trivial)=2 in-lane and "
            "improving [6,15] to [6,14] at n=2.  Contraction asymptotic no-go: "
            "lim_n Q(M_{2^n})^{1/n} = Q~(M_2) = 4 (WZ Theorem 4.22), so the "
            "duplicate-output contraction route provably cannot improve the "
            "asymptotic upper endpoint 4.  Analytic-rank n=1 biases exceed D "
            "at p=3,5 for both twists.  Exact Q~ remains open in "
            "[(729/16)^{1/3}, 4]."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print("lane=%s checks=%d all_ok=%s results_sha256=%s bytes=%d" % (
        LANE,
        results["summary"]["check_count"],
        results["summary"]["all_checks_passed"],
        manifest["results_sha256"],
        manifest["results_bytes"],
    ))
    if not results["summary"]["all_checks_passed"]:
        print("FAILED:", results["summary"]["failed_checks"])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
