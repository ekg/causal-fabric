"""Deterministic runner for Round-21 joint-encoding lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round21_joint_encoding"
OWNER = "round21-joint-encoding"
ROUND = 21
PREFIX = "R21JE-"
COMMAND = "python3 -m experiments.round21_joint_encoding.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round21_joint_encoding.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]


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
    body = sections.build_results()
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        **body,
    }


def main() -> None:
    results = build_results()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    results_path = data_dir / "results.json"
    results_path.write_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round21_joint_encoding.py"
    if test_path.exists():
        source_sha["tests/test_round21_joint_encoding.py"] = sha256_file(test_path)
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
        "parameters": sections.CAPS,
        "notes": "Round-21 exact joint-encoding verification lane: theorem proof/certificates, weighted extension, atlas base and regularized checks, clique thresholds, constants-forbidden variants, open scope.",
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
