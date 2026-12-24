"""Deterministic runner for the Round-18 lane ``round18_coherent_algebra``."""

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
        "Python int and fractions.Fraction over Q; GF(2) bitwise XOR labels; "
        "symbolic proof over an arbitrary field via extension F(T); no floating "
        "point, no RNG, no clock, no sibling-lane import"
    ),
    "field": (
        "Exact finite certificates over Q (and GF(2) labels); the quadratic "
        "subrank bound is symbolic over every field; contraction to M_{2^n} "
        "is over Q/C (char != 2)"
    ),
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
    test_path = ROOT / "tests" / "test_round18_coherent_algebra.py"
    if test_path.exists():
        source_sha["tests/test_round18_coherent_algebra.py"] = sha256_file(test_path)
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
            "exact integer/Fraction tensor, box, Fourier, Pauli-algebra and "
            "flattening certificates; self-contained symbolic proof of the "
            "quadratic exact-subrank bound; exact target obstruction table; "
            "cited primary theorems with exact versions/URLs/theorem numbers"
        ),
        "notes_file": "notes.md",
        "parameters": PARAMETERS,
        "notes": (
            "Quadratic bound Q(b,a,c) <= (a+1)bc/(b+c) (strict for even square "
            "sides) is independently audited and reproved here.  Contraction "
            "Q(T_pauli^tensor n) <= Q(M_{2^n}) together with exact integer "
            "bounds proves the finite witness targets 4,13,46,163,582 at "
            "n=1..5 are IMPOSSIBLE for T_pauli; targets n>=6 remain open.  For "
            "T_trivial, D-1 upper bounds obstruct target 4 at n=1 only; targets "
            "n=2..5 remain open.  Class-K support/quantum functionals equal D "
            "for all particle weights theta in P([4]); exact Q~ values remain open."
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
