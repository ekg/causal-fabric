"""Runner for Round-22 hypergraph independent audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round22_hypergraph_audit"
OWNER = "round22-hypergraph-audit"
ROUND = 22
PREFIX = "R22HGA-"
COMMAND = "python3 -m experiments.round22_hypergraph_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round22_hypergraph_audit.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]
TARGET_RESULTS = ROOT / "experiments" / "round22_hypergraph" / "data" / "results.json"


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


def main() -> None:
    body = sections.build_results()
    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        **body,
    }
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round22_hypergraph_audit.py"
    if test_path.exists():
        source_sha["tests/test_round22_hypergraph_audit.py"] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(blob),
        "results_bytes": len(blob),
        "source_sha256": source_sha,
        "target_results_sha256": sha256_file(TARGET_RESULTS) if TARGET_RESULTS.exists() else None,
        "check_count": results["summary"]["check_count"],
        "claim_count": claim_count(),
        "notes_file": "notes.md",
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "lane": LANE,
        "results_bytes": len(blob),
        "results_sha256": manifest["results_sha256"],
        "check_count": manifest["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "failed_checks": results["summary"]["failed_checks"],
        "claim_count": manifest["claim_count"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
