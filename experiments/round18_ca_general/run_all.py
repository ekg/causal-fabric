"""Deterministic runner for Round-18 lane `round18_ca_general` (prefix R18CAG-).

Usage (from repo root):
    python3 -m experiments.round18_ca_general.run_all

Writes ``data/results.json`` (canonical sorted JSON, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of all owned sources, claims,
notes and the test file.  No floating point, randomness, wall clock or
sibling-lane import.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_ca_general"
OWNER = "round18-ca-general"
ROUND = 18
PREFIX = "R18CAG-"
COMMAND = "python3 -m experiments.round18_ca_general.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_ca_general.py"

SOURCE_NAMES = [
    "__init__.py", "core.py", "sections.py", "run_all.py",
    "notes.md", "claims.tsv",
]


def sha256_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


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
        "claim_prefix": PREFIX,
        **body,
    }


def write_results_and_manifest(results: dict) -> dict:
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
    test_path = ROOT / "tests" / "test_round18_ca_general.py"
    if test_path.exists():
        source_sha["tests/test_round18_ca_general.py"] = sha256_file(test_path)
    checks = results["summary"]
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "notes_file": "notes.md",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "source_sha256": source_sha,
        "claim_count": claim_count(),
        "check_count": checks["check_count"],
        "checks_passed": checks["checks_passed"],
        "all_checks_passed": checks["all_checks_passed"],
        "caps": sections.CONVENTIONS["caps"],
        "theorem_index": sorted(sections.THEOREMS.keys()),
        "evidence_type": ("exact GF(2) bit-mask polynomial arithmetic, extended Euclid and exact "
                          "GF(2) Gaussian elimination, exact finite unit-group BFS, exact integer "
                          "combinatorics, analytic all-n proofs and primary-source provenance"),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = build_results()
    manifest = write_results_and_manifest(results)
    s = results["summary"]
    print(f"wrote {LANE_DIR / 'data' / 'results.json'} ({manifest['results_bytes']} bytes)")
    print(f"all_checks_passed={s['all_checks_passed']} "
          f"checks={s['checks_passed']}/{s['check_count']} "
          f"claims={manifest['claim_count']}")
    uc = results["unit_inverse_census"]
    print(f"unit_census units={uc['total_units']} fixed={uc['total_fixed_units']} "
          f"pairs={uc['total_distinct_pairs']} failures={uc['total_failures']}")
    r150 = results["rule150_layout_certificate"]
    print(f"rule150_layout rows={r150['n_checked']} failures={r150['failures']}")
    for row in r150["rows"]:
        if row["n"] in (5, 7, 8, 10, 11, 13, 16, 32, 64):
            print(f"  n={row['n']} k={row['k_floor_n_minus_1_over_3']} "
                  f"rho_circ {row['rho_circ_P']} vs {row['rho_circ_Q']} "
                  f"shared_min_gap={row['shared_min_gap']} ok={row['ok']}")


if __name__ == "__main__":
    main()
