"""Audit sections for Round-22 hierarchies."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "experiments" / "round22_hierarchies"


def _res():
    return json.loads((TARGET / "data" / "results.json").read_text(encoding="utf-8"))


def _man():
    return json.loads((TARGET / "manifest.json").read_text(encoding="utf-8"))


def integrity():
    res, man = _res(), _man()
    rp = TARGET / "data" / "results.json"
    actual = hashlib.sha256(rp.read_bytes()).hexdigest()
    bad = []
    for rel, want in man["source_sha256"].items():
        p = ROOT / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
            bad.append(rel)
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    ok = (res["lane"] == "round22_hierarchies" and res["summary"]["check_count"] == 6
          and res["summary"]["checks_passed"] == 6 and not res["summary"]["failed_checks"]
          and man["results_sha256"] == actual and not bad
          and len(rows) == man["claim_count"] == 7
          and [r["id"] for r in rows] == [f"R22HIE-{i:02d}" for i in range(1, 8)])
    return {"name": "target_integrity", "passed": bool(ok), "results_sha256": actual,
            "source_hash_issues": bad, "claim_count": len(rows)}


def local_checks():
    p = core.ac_path_all()
    t3 = core.cycle_not_equal(3)
    t5 = core.cycle_not_equal(5)
    target = _res()["checks"]["local_relaxation_hierarchy_and_join_tree_gluing"]
    ok = p["ok"] and t3["ok"] and t5["ok"] and target["passed"] is True
    return {"name": "independent_tree_cycle_check", "passed": bool(ok), "path": p,
            "k3": t3, "c5": t5}


def algebra_checks():
    k = core.minplus_kernels()
    s = core.star_limits()
    target = _res()["checks"]["min_plus_composition_kronecker_and_pareto"]
    ok = k["ok"] and s["ok"] and target["passed"] is True
    return {"name": "independent_kernel_pareto_limit_check", "passed": bool(ok),
            "kernels": k, "star_limits": s}


def claim_ledger():
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    proved = sum(1 for r in rows if r["status"] == "proved")
    ok = proved == 6 and any(r["status"] == "conjectural" for r in rows)
    return {"name": "claim_ledger", "passed": bool(ok), "proved": proved}


def build_results():
    checks = [integrity(), local_checks(), algebra_checks(), claim_ledger()]
    passed = sum(1 for c in checks if c["passed"])
    return {"checks": {c["name"]: c for c in checks},
            "summary": {"check_count": len(checks), "checks_passed": passed,
                        "failed_checks": [c["name"] for c in checks if not c["passed"]],
                        "all_checks_passed": passed == len(checks)}}
