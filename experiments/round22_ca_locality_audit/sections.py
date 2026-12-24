"""Audit sections for Round-22 CA/locality."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "experiments" / "round22_ca_locality"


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
    ok = (res["lane"] == "round22_ca_locality" and res["summary"]["check_count"] == 5
          and res["summary"]["checks_passed"] == 5 and not res["summary"]["failed_checks"]
          and man["results_sha256"] == actual and not bad
          and len(rows) == man["claim_count"] == 6
          and [r["id"] for r in rows] == [f"R22CAL-{i:02d}" for i in range(1, 7)])
    return {"name": "target_integrity", "passed": bool(ok), "results_sha256": actual,
            "source_hash_issues": bad, "claim_count": len(rows)}


def recompute():
    lc = core.layout_conflict()
    cl = core.cut_and_lightcone()
    r150 = core.rule150()
    k4 = core.k4()
    target = _res()["checks"]["conflicting_layout_persistence_resolution_and_batching"]
    ok = lc["ok"] and cl["cut_ok"] and cl["lc_ok"] and r150["ok"] and k4["ok"] and target["passed"] is True
    return {"name": "independent_layout_cut_ca_k4_recheck", "passed": bool(ok),
            "layout": lc, "cut_lightcone": cl, "rule150": r150, "k4": k4}


def claims():
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    proved = sum(1 for r in rows if r["status"] == "proved")
    return {"name": "claim_ledger", "passed": bool(proved == 5 and any(r["status"] == "conjectural" for r in rows)),
            "proved": proved}


def build_results():
    checks = [integrity(), recompute(), claims()]
    passed = sum(1 for c in checks if c["passed"])
    return {"checks": {c["name"]: c for c in checks},
            "summary": {"check_count": len(checks), "checks_passed": passed,
                        "failed_checks": [c["name"] for c in checks if not c["passed"]],
                        "all_checks_passed": passed == len(checks)}}
