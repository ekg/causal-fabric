"""Independent audit sections for Round-22 campaigns."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "experiments" / "round22_campaigns"


def _res():
    return json.loads((TARGET / "data" / "results.json").read_text(encoding="utf-8"))


def _man():
    return json.loads((TARGET / "manifest.json").read_text(encoding="utf-8"))


def check_target():
    res, man = _res(), _man()
    rp = TARGET / "data" / "results.json"
    actual = hashlib.sha256(rp.read_bytes()).hexdigest()
    bad = []
    for rel, want in man["source_sha256"].items():
        p = ROOT / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
            bad.append(rel)
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    ok = (
        res["lane"] == "round22_campaigns"
        and res["summary"]["check_count"] == 6 and res["summary"]["checks_passed"] == 6
        and not res["summary"]["failed_checks"]
        and man["results_sha256"] == actual and not bad
        and len(rows) == man["claim_count"] == 7
        and [r["id"] for r in rows] == [f"R22CMP-{i:02d}" for i in range(1, 8)]
    )
    return {"name": "target_integrity_schema", "passed": bool(ok), "results_sha256": actual,
            "source_hash_issues": bad, "claim_count": len(rows)}


def check_xor_and_triangle():
    x1 = core.dist_xor(1)
    x2 = core.dist_xor(2)
    t = core.triangle()
    target_x = _res()["checks"]["distributed_vs_common_xor_source_topology"]["exact_rows"]
    ok = (
        x1["prod"] == 4 and x1["common"] == 2 and x1["profile"] == [2, 2]
        and x2["prod"] == 16 and x2["common"] == 4 and x2["profile"] == [4, 4]
        and all(t[k] for k in ("u_ok", "d_ok")) and t["u_classes"] == 2 and t["d_classes"] == 4
        and target_x[0]["distributed_min_product"] == 4 and target_x[1]["distributed_min_product"] == 16
    )
    return {"name": "independent_xor_and_triangle_recheck", "passed": bool(ok),
            "xor": [x1, x2], "triangle": t}


def check_matroid_and_zy():
    v = core.vamos()
    z = core.zy()
    tv = _res()["checks"]["vamos_matroid_ingleton_representability_obstruction"]["row"]
    tz = _res()["checks"]["zhang_yeung_non_shannon_polymatroid_witness"]["row"]
    ok = (
        v["ok"] and v["lhs"] == 15 and v["rhs"] == 16 and v["defect"] == -1
        and tv["ingleton_lhs"] == 15 and tv["ingleton_rhs"] == 16
        and z["ok"] and z["zy"] == "-1" and z["vals"]["I_CD"] == "1"
        and tz["zy_expression_left_minus_rhs"] == "-1"
    )
    return {"name": "independent_vamos_and_zy_recheck", "passed": bool(ok), "vamos": v, "zy": z}


def check_claims():
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    proved = [r for r in rows if r["status"] == "proved"]
    ok = len(proved) == 6 and any(r["status"] == "conjectural" for r in rows)
    return {"name": "claim_ledger", "passed": bool(ok), "proved": len(proved)}


def build_results():
    checks = [check_target(), check_xor_and_triangle(), check_matroid_and_zy(), check_claims()]
    passed = sum(1 for c in checks if c["passed"])
    return {"checks": {c["name"]: c for c in checks},
            "summary": {"check_count": len(checks), "checks_passed": passed,
                        "failed_checks": [c["name"] for c in checks if not c["passed"]],
                        "all_checks_passed": passed == len(checks)}}
