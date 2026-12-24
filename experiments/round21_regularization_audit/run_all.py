"""Deterministic runner for Round-21 regularization audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round21_regularization_audit"
OWNER = "round21-regularization-audit"
ROUND = 21
PREFIX = "R21REGA-"
COMMAND = "python3 -m experiments.round21_regularization_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round21_regularization_audit.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def claim_count():
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    return max(0, len([l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]) - 1)


def build_results():
    body = sections.build_results()
    return {"lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX, **body}


def main():
    results = build_results()
    dd = LANE_DIR / "data"; dd.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (dd / "results.json").write_bytes(blob)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_bytes(p.read_bytes())
    tp = ROOT / "tests" / "test_round21_regularization_audit.py"
    if tp.exists():
        source_sha["tests/test_round21_regularization_audit.py"] = sha256_bytes(tp.read_bytes())
    target_sha = sha256_bytes((ROOT / "experiments" / "round21_regularization" / "data" / "results.json").read_bytes())
    manifest = {"lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
                "command": COMMAND, "test_command": TEST_COMMAND,
                "results_file": "data/results.json",
                "results_sha256": sha256_bytes(blob), "results_bytes": len(blob),
                "source_sha256": source_sha,
                "check_count": results["summary"]["check_count"],
                "claim_count": claim_count(), "notes_file": "notes.md",
                "parameters": {"audited_target_results_sha256": target_sha},
                "notes": "Independent audit of Round-21 regularization taxonomy: bipartite integrality, base gap, clique/product-form/star checks, claim verdicts."}
    (LANE_DIR / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"lane": LANE, "checks": manifest["check_count"],
                      "failures": results["summary"]["failed_checks"],
                      "results_sha256": manifest["results_sha256"]}, sort_keys=True))


if __name__ == "__main__":
    main()
