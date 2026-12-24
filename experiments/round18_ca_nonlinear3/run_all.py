"""Deterministic runner for Round-18 Wave-11 lane ``round18_ca_nonlinear3``.

Usage (from repo root):
    python3 -m experiments.round18_ca_nonlinear3.run_all

Writes ``data/results.json`` (canonical sorted JSON, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of all owned sources, the
test file, claims and notes.  No floating point, randomness, wall clock or
sibling-lane import.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round18_ca_nonlinear3"
OWNER = "round18-ca-nonlinear3"
ROUND = 18
PREFIX = "R18CNL3-"
BASE_COMMIT = "a597269"
COMMAND = "python3 -m experiments.round18_ca_nonlinear3.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_ca_nonlinear3.py"

SOURCE_NAMES = [
    "__init__.py",
    "core.py",
    "sections.py",
    "run_all.py",
    "notes.md",
    "claims.tsv",
]
TEST_REL = "tests/test_round18_ca_nonlinear3.py"


def sha256_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=True) + "\n"


def count_claims() -> int:
    path = LANE_DIR / "claims.tsv"
    if not path.exists():
        return 0
    n = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(PREFIX):
            n += 1
    return n


def main() -> None:
    results = sections.build()
    results_blob = canonical_json(results)
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(results_blob, encoding="utf-8")

    source_hashes = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_hashes[str(p.relative_to(ROOT))] = sha256_file(p)
    test_path = ROOT / TEST_REL
    if test_path.exists():
        source_hashes[TEST_REL] = sha256_file(test_path)

    summary = results.get("summary", {})
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": sha256_bytes(results_blob.encode("utf-8")),
        "results_bytes": len(results_blob.encode("utf-8")),
        "notes_file": "notes.md",
        "claims_file": "claims.tsv",
        "claim_count": count_claims(),
        "check_count": summary.get("check_count", 0),
        "checks_passed": summary.get("checks_passed", 0),
        "all_checks_passed": summary.get("all_checks_passed", False),
        "evidence_type": (
            "exact integer / GF(2) truth-table arithmetic, exact Myhill-Nerode partition refinement, "
            "exact local composition and ring conjugation, analytic all-n proofs, primary-source provenance"
        ),
        "caps": results.get("conventions", {}).get("caps", {}),
        "theorem_index": results.get("theorem_index", []),
        "source_sha256": source_hashes,
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(canonical_json(manifest), encoding="utf-8")

    print("lane", LANE)
    print("results_sha256", manifest["results_sha256"])
    print("results_bytes", manifest["results_bytes"])
    print("claims", manifest["claim_count"], "checks", manifest["check_count"],
          "passed", manifest["checks_passed"], "all_passed", manifest["all_checks_passed"])
    for cid, payload in sorted(results.get("checks", {}).items()):
        flags = ", ".join("%s=%s" % (k, v) for k, v in sorted(payload.items()))
        print(cid, flags)


if __name__ == "__main__":
    main()
