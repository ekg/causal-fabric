"""Deterministic runner for the Round-20 lane ``round20_graph``."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from . import core, sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round20_graph"
OWNER = "round20-graph"
ROUND = 20
PREFIX = "R20GRAPH-"
COMMAND = "python3 -m experiments.round20_graph.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round20_graph.py"

SOURCE_NAMES = [
    "__init__.py",
    "core.py",
    "sections.py",
    "run_all.py",
    "notes.md",
    "claims.tsv",
]

PARAMETERS = {
    "exact_arithmetic": sections.CAPS["exact_arithmetic"],
    "model": "four-state graph model: X=range(4); each vertex chooses a partition; each edge requires meet=discrete",
    "cost": "exact log-product sum_v log2 q_v (integer product) and ceiling-bit sum_v ceil(log2 q_v)",
    "no_floating_point": True,
    "no_randomness": True,
    "no_sibling_imports": True,
    "caps": sections.CAPS,
}


def sanitize(obj):
    """Convert exact objects to JSON values; refuse floating point values."""
    if isinstance(obj, float):
        raise TypeError("float value in results")
    if isinstance(obj, Fraction):
        if obj.denominator == 1:
            return str(obj.numerator)
        return "%d/%d" % (obj.numerator, obj.denominator)
    if isinstance(obj, (tuple, list)):
        return [sanitize(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (int, str, bool)) or obj is None:
        return obj
    raise TypeError("non-serializable type: %s" % type(obj).__name__)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def claim_count():
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


def build_results():
    checks, failed = sections.build_checks()
    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": PARAMETERS,
        "definitions": {**core.definitions_report(), **sections.DEFINITIONS},
        "startup_provenance": sections.STARTUP_PROVENANCE,
        "theorems": sections.THEOREMS,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "all_checks_passed": len(failed) == 0,
            "claim_count": claim_count(),
        },
    }
    return sanitize(results)


def write_results(results):
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    path = data_dir / "results.json"
    path.write_text(text, encoding="utf-8")
    return path


def build_manifest(results, results_path):
    source_hashes = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_hashes[str(p.relative_to(ROOT))] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round20_graph.py"
    if test_path.exists():
        source_hashes[str(test_path.relative_to(ROOT))] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "claim_ids": [PREFIX + "%02d" % i for i in range(1, claim_count() + 1)],
        "claim_count": claim_count(),
        "check_count": results["summary"]["check_count"],
        "evidence_type": (
            "exact finite deterministic collision-set enumeration and search over the 15 "
            "partitions of range(4), exact integer/Fraction cost products, exhaustive unlabeled "
            "graphs n<=5 and named graphs n<=11, exact GF(2^t) polynomial partition constructions, "
            "analytic proofs in notes.md, and cited background existence theorems"
        ),
        "parameters": PARAMETERS,
        "notes": (
            "Four-state graph model with collision sets on 6 state pairs.  Uniform binary cap "
            "q<=2 on non-isolated vertices feasible iff 3-colorable; collision inequality "
            "sum a(q_v) <= 6 alpha; sharp b=2 profile relaxation E(N,alpha); candidate "
            "2|V|-3alpha valid lower bound and false upper bound (K2); high-girth local/global "
            "separation conditional on cited alpha/|V|->0 families; b^2 extension and GF(2^t) "
            "projective t-copy encoding with exact/interval clique certificates and explicit open "
            "questions."
        ),
        "notes_file": "notes.md",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": results_path.stat().st_size,
        "source_sha256": source_hashes,
    }
    path = LANE_DIR / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def main():
    results = build_results()
    results_path = write_results(results)
    manifest_path = build_manifest(results, results_path)
    print("wrote", results_path.relative_to(ROOT))
    print("wrote", manifest_path.relative_to(ROOT))
    print(
        "checks:",
        results["summary"]["check_count"],
        "failed:",
        results["summary"]["failed_checks"],
    )
    if results["summary"]["failed_checks"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
