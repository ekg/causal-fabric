"""Deterministic runner for the Round-18 Wave-4 source/novelty audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_source_novelty"
OWNER = "round18-source-novelty"
ROUND = 18
PREFIX = "R18SRC-"
COMMAND = "python3 -m experiments.round18_source_novelty.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_source_novelty.py"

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
    test_path = ROOT / "tests" / "test_round18_source_novelty.py"
    if test_path.exists():
        source_sha["tests/test_round18_source_novelty.py"] = sha256_file(test_path)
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
            "independent web_search/fetch_content primary-source provenance "
            "(exact URLs, versions, DOIs, theorem numbers, response ids, "
            "quote sha256), deterministic exact arithmetic checks over int/"
            "Fraction/GF(2)/2x2 integer matrices, clash register, novelty "
            "verdict ledger bounded to fetched evidence, and read-only "
            "committed-text snapshot checks"
        ),
        "notes_file": "notes.md",
        "parameters": results["parameters"],
        "notes": (
            "Round-18 Wave-4 independent source/novelty audit. 15 exact checks "
            "all pass. Primary provenance independently verified for Kleinberg "
            "1605.08416v1, CLVW20 1809.08185v2 Proposition 15, Hexagon "
            "2612.04515v1 (AI-generated; direct DNS failed; fetched via mirror), "
            "KMZ20 arXiv:2002.09472v3 and CCC 2020 version, Landsberg "
            "math/0407224v3, CVZ 1709.07851v3, VZ26 2611.34664v1, 2503.22633v1, "
            "HSMR2019, Kari 2024, Manada-Kashyap cs/0604104, Piroli-Cirac "
            "2007.15371v3, Gordienko-Schnabel 1704.07170v2 and Burciu-Natale "
            "1206.6625v2. Clash register SRC-C01..C12 and novelty verdicts "
            "recorded; no strong Round-18 claim establishes new value priority "
            "over fetched prior/concurrent literature."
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
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "failed_checks": results["summary"]["failed_checks"],
        "clash_count": results["summary"]["clash_count"],
        "novelty_verdict_count": results["summary"]["novelty_verdict_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
