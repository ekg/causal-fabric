"""Deterministic runner for Round-21 joint-encoding audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round21_joint_audit"
OWNER = "round21-joint-audit"
ROUND = 21
PREFIX = "R21JA-"
COMMAND = "python3 -m experiments.round21_joint_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round21_joint_audit.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results():
    body = sections.build_results()
    return {"lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX, **body}


def main():
    results = build_results()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round21_joint_audit.py"
    if test_path.exists():
        source_sha["tests/test_round21_joint_audit.py"] = sha256_file(test_path)
    import re
    target_res_sha = hashlib.sha256(
        (ROOT / "experiments" / "round21_joint_encoding" / "data" / "results.json").read_bytes()
    ).hexdigest()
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
        "check_count": results["summary"]["check_count"],
        "claim_count": claim_count(),
        "notes_file": "notes.md",
        "parameters": {"audit_target_results_sha256": target_res_sha},
        "notes": "Independent exact audit of Round-21 joint-encoding lane: reimplements GF(2^t) directions, base partition enumeration, clique costs, atlas cover/construction checks, weighted checks and analytic boundary cases from scratch.",
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"lane": LANE, "checks": manifest["check_count"],
                      "failures": results["summary"]["failed_checks"],
                      "results_sha256": manifest["results_sha256"]}, sort_keys=True))


if __name__ == "__main__":
    main()
