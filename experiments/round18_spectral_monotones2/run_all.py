"""Deterministic runner for Round-18 lane ``round18_spectral_monotones2``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_spectral_monotones2"
OWNER = "round18-spectral-monotones2"
ROUND = 18
PREFIX = "R18SM2-"
COMMAND = "python3 -m experiments.round18_spectral_monotones2.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_spectral_monotones2.py"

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
    test_path = ROOT / "tests" / "test_round18_spectral_monotones2.py"
    if test_path.exists():
        source_sha["tests/test_round18_spectral_monotones2.py"] = sha256_file(test_path)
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
        "evidence_type": ("symbolic proofs + exact integer/rational certificates + exact "
                          "slicing-partition scans + cited primary theorem statements"),
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Round-18 lane round18_spectral_monotones2 (R18SM2-): rank-vector classification "
            "no-go (SM2-1), rank/moment candidate axiom audit, exhaustive canonical-partition "
            "maxrank/ncrank scan on declared balanced matched-profile pairs, multiplicativity "
            "failure and dim-W gauge audit, minrank/rank-locus/sheaf-iota refutations, "
            "slice-algebra/filter audit, support-only no-go theorem SM2-4, and no-go/open "
            "ledger. Startup web_search response id my0yiof0y2hktw; fetch response ids "
            "my0yioeljvyp7x, my0yioarsn5qv6, my0yips4bsmsme, my0yit3wm9sjuw."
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
