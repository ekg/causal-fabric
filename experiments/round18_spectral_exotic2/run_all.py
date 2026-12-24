"""Deterministic runner for Round-18 lane ``round18_spectral_exotic2``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_spectral_exotic2"
OWNER = "round18-spectral-exotic2"
ROUND = 18
PREFIX = "R18SPX2-"
COMMAND = "python3 -m experiments.round18_spectral_exotic2.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_spectral_exotic2.py"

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
    test_path = ROOT / "tests" / "test_round18_spectral_exotic2.py"
    if test_path.exists():
        source_sha["tests/test_round18_spectral_exotic2.py"] = sha256_file(test_path)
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
        "evidence_type": ("symbolic arguments + exact integer/rational certificates + "
                          "exact Koszul/Cayley/matroid finite certificates + cited theorem statements"),
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Round-18 lane round18_spectral_exotic2 (R18SPX2-): exact evaluation of "
            "algebraic/representation-theoretic/matroid/polynomial/regularized spectral "
            "candidates on T_trivial/T_pauli/K4/OA/M2/Delta_4/T_sk/S_prime; Koszul "
            "flattening K_p ranks and exact axiom failures; commutator/111, "
            "maxrank/ncrank, moment rank-product and Cayley-Det/matroid no-gos with "
            "exact witnesses; evaluation and open ledger. Startup search id "
            "my0y4ci7hvnert; fetch id my0yfs23v5xghw."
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
