"""Deterministic runner for the Round-19 R19AUD prior-art/adversarial lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round19_prior_art"
OWNER = "round19-prior-art"
ROUND = 19
PREFIX = "R19AUD-"
COMMAND = "python3 -m experiments.round19_prior_art.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round19_prior_art.py"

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
    test_path = ROOT / "tests" / "test_round19_prior_art.py"
    if test_path.exists():
        source_sha["tests/test_round19_prior_art.py"] = sha256_file(test_path)
    summary = results["summary"]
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
        "check_count": summary["check_count"],
        "claim_count": claim_count(),
        "evidence_type": (
            "independent web_search/fetch_content primary-source provenance "
            "(response ids, URLs, versions, DOIs, theorem labels, declared ASCII "
            "quote sha256 and record sha256), deterministic exact finite-set / "
            "partition-lattice arithmetic checks, adversarial critique of "
            "ROUND19_BRIEF, novelty verdicts, clash register, coordinator "
            "revisions, read-only root-doc snapshot, and committed-file SHA-256"
        ),
        "notes_file": "notes.md",
        "parameters": results["definitions"]["caps"],
        "notes": (
            "Round-19 R19AUD prior-art/adversarial audit. 13 exact checks pass "
            "(0 failures). 27 source records, 9 search response ids, 31 fetch "
            "records. Major findings: (1) BRIEF local kernel condition and global "
            "partition model restate classical quotient factorization/FD/one-way "
            "footprint/network computing; (2) organization gap is a known "
            "cut/entropy relaxation gap that can be unbounded; (3) empty "
            "intersection convention and relaxation copy-cost accounting are "
            "unspecified and change realizability/Delta sign; (4) partition "
            "lattice is non-distributive/non-modular and scalar class-count "
            "relaxations are strictly weaker; (5) 'spacetime network' is a "
            "combinational DAG with no sequential semantics; (6) no unification "
            "theorem links the base model to tensor restriction, cybernetics or "
            "categorical systems theory; (7) required coordinator revisions listed."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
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
        "source_count": results["summary"]["source_count"],
        "search_count": results["summary"]["search_count"],
        "fetch_count": results["summary"]["fetch_count"],
        "clash_count": results["summary"]["clash_count"],
        "novelty_verdict_count": results["summary"]["novelty_verdict_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
