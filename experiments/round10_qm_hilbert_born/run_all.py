"""Entry point for the Round-10 Hilbert/tensor/path-sum/Born lane.

Run from the repository root:

    python3 -m experiments.round10_qm_hilbert_born.run_all

Writes deterministic ``data/results.json`` and ``manifest.json``.  All
arithmetic is exact over Q(zeta_8); no floating point is used.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path

from experiments.round10_qm_hilbert_born import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"

SOURCE_PATHS = (
    "experiments/round10_qm_hilbert_born/__init__.py",
    "experiments/round10_qm_hilbert_born/core.py",
    "experiments/round10_qm_hilbert_born/run_all.py",
    "experiments/round10_qm_hilbert_born/notes.md",
    "experiments/round10_qm_hilbert_born/claims.tsv",
    "tests/test_round10_qm_hilbert_born.py",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sanitize(obj: object) -> object:
    """Convert exact field elements to deterministic strings for JSON."""
    if isinstance(obj, core.Cyc8):
        return str(obj)
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}" if obj.denominator != 1 else str(obj.numerator)
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return [sanitize(v) for v in sorted(obj, key=lambda x: str(x))]
    return obj


def main() -> None:
    results = core.run_all_checks()
    DATA_DIR.mkdir(exist_ok=True)
    RESULTS_PATH.write_text(
        json.dumps(sanitize(results), indent=2, sort_keys=True) + "\n"
    )
    source_hashes = {}
    for rel in SOURCE_PATHS:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)
    manifest = {
        "lane": "round10-qm-hilbert-born",
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round10_qm_hilbert_born.run_all",
        "deterministic": True,
        "arithmetic_field": "exact Q(zeta_8)=Q(i,sqrt(2)); fractions.Fraction only",
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    totals = results["totals"]
    print(
        "round10_qm_hilbert_born: total_checks",
        totals["total_checks"],
        "total_failures",
        totals["total_failures"],
    )
    for name, section in results["sections"].items():
        print(f"  {name}: checks={section.get('checks', 0)} failures={len(section.get('failures', []))}")


if __name__ == "__main__":
    main()
