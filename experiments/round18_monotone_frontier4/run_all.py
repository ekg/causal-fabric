"""Deterministic runner for Round-18 Wave-10 lane ``round18_monotone_frontier4``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_monotone_frontier4"
OWNER = "round18-monotone-frontier4"
ROUND = 18
PREFIX = "R18MF4-"
COMMAND = "python3 -m experiments.round18_monotone_frontier4.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_monotone_frontier4.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]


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
    test_path = ROOT / "tests" / "test_round18_monotone_frontier4.py"
    if test_path.exists():
        source_sha["tests/test_round18_monotone_frontier4.py"] = sha256_file(test_path)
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
        "evidence_type": ("symbolic proof + exact integer/rational certificates + "
                          "exact Koszul/slice-rank obstruction checks + cited "
                          "primary theorem statements"),
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Round-18 Wave-10 lane round18_monotone_frontier4 (R18MF4-): "
            "4-party cut-rank-vector classification no-go (MF4-1, exact 7-tensor "
            "basis determinant -8), nonlinear 4-party rank-candidate axiom audit, "
            "slice-rank axiom audit with exact finite multiplicativity witness "
            "(Tx tensor Ty: 2 > 1), exact slice-rank values and rank-2 obstruction "
            "lemma, Koszul flattening values/groupings and restriction-monotonicity "
            "no-go, matched-profile ledger and open problems. Startup web_search "
            "response id my106s59xvpfbd; fetch response ids my106zovy2ls78, "
            "my10cd33bgpkzi, my10cfj9xwzl7v, my10cjr4t42ctp, my10exo4e1g2hq, "
            "my10f2e7sys6t2."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "source_files": len(manifest["source_sha256"]),
        "checks": results["summary"]["check_count"],
        "failures": results["summary"]["check_failures"],
        "failed_checks": results["summary"]["failed_checks"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
