"""Independent audit sections for Round-22 C5/persistent incompatibility."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "experiments" / "round22_index_coding"


def _res():
    return json.loads((TARGET / "data" / "results.json").read_text(encoding="utf-8"))


def _man():
    return json.loads((TARGET / "manifest.json").read_text(encoding="utf-8"))


def check_integrity():
    res, man = _res(), _man()
    rp = TARGET / "data" / "results.json"
    actual = hashlib.sha256(rp.read_bytes()).hexdigest()
    bad = []
    for rel, want in man["source_sha256"].items():
        p = ROOT / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
            bad.append(rel)
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    lines = [ln for ln in (TARGET / "claims.tsv").read_text(encoding="utf-8").splitlines() if ln.strip()]
    ok = (
        res["lane"] == "round22_index_coding"
        and res["summary"]["check_count"] == 7
        and res["summary"]["checks_passed"] == 7
        and not res["summary"]["failed_checks"]
        and man["results_sha256"] == actual
        and not bad
        and len(lines) - 1 == man["claim_count"] == len(rows) == 8
        and [r["id"] for r in rows] == [f"R22IC-{i:02d}" for i in range(1, 9)]
    )
    return {
        "name": "target_integrity_schema",
        "passed": bool(ok),
        "results_sha256": actual,
        "source_hash_issues": bad,
        "claim_count": len(rows),
    }


def check_codes():
    sc = core.check_scalar()
    vc = core.check_vector()
    target_s = _res()["checks"]["one_shot_binary_code_3_bits"]["row"]
    target_v = _res()["checks"]["two_copy_vector_code_rate_5_over_2"]["row"]
    ok = (
        sc["ok"] and vc["ok"]
        and sc["classes"] == target_s["broadcast_classes"] == 8
        and vc["classes"] == target_v["broadcast_classes"] == 32
        and vc["rank"] == target_v["broadcast_rank"] == 5
    )
    return {
        "name": "independent_scalar_and_vector_code_verification",
        "passed": bool(ok),
        "scalar": sc,
        "vector": vc,
    }


def check_mais_and_entropy():
    m = core.recompute_mais()
    e = core.entropy_certificate()
    target_m = _res()["checks"]["mais_cardinality_relaxation_bound_2"]["row"]
    ok = (
        m["mais"] == 2
        and len(m["max_sets"]) == 5
        and target_m["mais"] == 2
        and e["ok"]
        and _res()["checks"]["shannon_entropy_lower_bound_certificate"]["row"]["ok"] is True
    )
    return {
        "name": "independent_mais_and_entropy_certificate",
        "passed": bool(ok),
        "mais": m,
        "entropy": e,
    }


def check_block_bounds():
    rows = core.block_bounds(8)
    target_rows = _res()["checks"]["block_rate_bounds_subadditivity_and_strict_gap"]["rows"]
    bad = []
    for a, b in zip(rows, target_rows):
        if a["lower"] != b["lower_bits"] or a["upper"] != b["upper_bits"]:
            bad.append((a, b))
    return {
        "name": "independent_block_bounds_and_strict_gap",
        "passed": not bad and len(rows) == len(target_rows) == 8 and all(r["ok"] for r in rows),
        "rows": rows,
        "mismatches": bad,
    }


def check_claim_ledger():
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    statuses = {r["status"] for r in rows}
    proved = [r["id"] for r in rows if r["status"] == "proved"]
    ok = statuses <= {"proved", "refuted", "conjectural", "qualified"} and len(proved) == 7
    return {
        "name": "claim_status_ledger",
        "passed": bool(ok),
        "statuses": sorted(statuses),
        "proved_count": len(proved),
    }


def build_results():
    checks = [
        check_integrity(),
        check_codes(),
        check_mais_and_entropy(),
        check_block_bounds(),
        check_claim_ledger(),
    ]
    passed = sum(1 for c in checks if c["passed"])
    return {
        "checks": {c["name"]: c for c in checks},
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "failed_checks": [c["name"] for c in checks if not c["passed"]],
            "all_checks_passed": passed == len(checks),
        },
    }
