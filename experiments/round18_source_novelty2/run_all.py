"""Deterministic runner for the Round-18 Wave-7 source/novelty audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_source_novelty2"
OWNER = "round18-source-novelty2"
ROUND = 18
PREFIX = "R18SRC2-"
COMMAND = "python3 -m experiments.round18_source_novelty2.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_source_novelty2.py"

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
    test_path = ROOT / "tests" / "test_round18_source_novelty2.py"
    if test_path.exists():
        source_sha["tests/test_round18_source_novelty2.py"] = sha256_file(test_path)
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
            "(exact URLs, versions, DOIs, authors, theorem numbers, response ids, "
            "declared ASCII quote sha256 and record sha256), deterministic exact "
            "arithmetic checks over int/Fraction/GF(2)/GF(p), novelty verdict "
            "ledger, clash register, read-only committed-artifact reconciliation, "
            "and committed-file SHA-256 snapshots"
        ),
        "notes_file": "notes.md",
        "parameters": results["definitions"]["caps"],
        "notes": (
            "Round-18 Wave-7 independent source/novelty audit. 14 exact checks "
            "pass (0 failures). 30 primary/secondary source records with fetched "
            "text or arXiv API metadata. Major findings: (1) literature collision "
            "-- Q~(Alt_3)=3 proved in Gesmundo-Zuiddam arXiv:2307.06115v2 Lemma "
            "2.5, contradicting R18MMD-10 open claim; (2) MAS-3 majorization "
            "direction inverted (explicit diag(1,1,1,2) filter counterexample); "
            "(3) manuscript_audit base inconsistency (3 failed checks vs stale "
            "claims/tests) and stale root docs/superseded target-13/46 status; "
            "(4) spectral_exotic2 BREMMER12 wrong authors/title; (5) various "
            "minor author/attribution omissions. Bounded novelty confirmed for "
            "crossing-cut Sylvester bound, 4^n-2 Fourier theorem, class/pair "
            "structured bounds and layout/tau package; Hexagon quadratic bound "
            "is unrefereed AI-generated."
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
        "source_count": results["summary"]["source_count"],
        "clash_count": results["summary"]["clash_count"],
        "novelty_verdict_count": results["summary"]["novelty_verdict_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
