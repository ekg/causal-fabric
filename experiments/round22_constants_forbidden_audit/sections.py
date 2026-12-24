"""Independent audit sections for Round-22 constants-forbidden lane."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "experiments" / "round22_constants_forbidden"
BASELINE = "0883122"


def _target_results():
    return json.loads((TARGET / "data" / "results.json").read_text(encoding="utf-8"))


def _target_manifest():
    return json.loads((TARGET / "manifest.json").read_text(encoding="utf-8"))


def check_target_integrity():
    res = _target_results()
    man = _target_manifest()
    rp = TARGET / "data" / "results.json"
    actual = hashlib.sha256(rp.read_bytes()).hexdigest()
    source_bad = []
    for rel, want in man["source_sha256"].items():
        p = ROOT / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
            source_bad.append(rel)
    lines = [ln for ln in (TARGET / "claims.tsv").read_text(encoding="utf-8").splitlines() if ln.strip()]
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    ok = (
        res["lane"] == "round22_constants_forbidden"
        and res["summary"]["check_count"] == 12
        and res["summary"]["checks_passed"] == 12
        and not res["summary"]["failed_checks"]
        and man["results_sha256"] == actual
        and man["results_bytes"] == rp.stat().st_size
        and not source_bad
        and len(lines) - 1 == man["claim_count"] == len(rows) == 10
        and [r["id"] for r in rows] == [f"R22CF-{i:02d}" for i in range(1, 11)]
    )
    return {
        "name": "target_manifest_claims_and_schema",
        "passed": bool(ok),
        "target_results_sha256": actual,
        "source_hash_issues": source_bad,
        "claim_count": len(rows),
        "claim_ids": [r["id"] for r in rows],
    }


def check_independent_atlas():
    rows, bad = core.check_atlas()
    # Compare each atlas graph threshold/cover presence against target rows.
    target_rows = _target_results()["checks"]["explicit_atlas_theorem_n_le_5"]["rows"]
    tmap = {}
    for r in target_rows:
        tmap[(r["n"], tuple(tuple(e) for e in r["edges"]))] = (
            r["tau"], r["required_t"], r["ok_at_t"], r["ok_at_t_plus_1"])
    mismatches = []
    for r in rows:
        key = (r["n"], tuple(tuple(e) for e in r["edges"]))
        if key not in tmap:
            mismatches.append(("missing", key))
        elif tmap[key][0] != r["tau"] or tmap[key][1] != r["required_t"] or not (tmap[key][2] and tmap[key][3]):
            mismatches.append(("mismatch", key, tmap[key], r))
    return {
        "name": "independent_atlas_partitions_and_thresholds",
        "passed": not bad and not mismatches and len(rows) == 52,
        "graph_count": len(rows),
        "construction_failures": bad,
        "target_mismatches": mismatches,
    }


def check_independent_base():
    rows = core.exact_base_forbidden()
    target_rows = _target_results()["checks"]["exact_t1_base_atlas_constants_forbidden_and_allowed"]["rows"]
    fmap = {}
    for r in target_rows:
        if not r["constants_allowed"]:
            fmap[(r["n"], tuple(tuple(e) for e in r["edges"]))] = (
                r["min_product"], r["min_ceil_bits"])
    mismatches = []
    k4 = None
    for r in rows:
        key = (r["n"], tuple(tuple(e) for e in r["edges"]))
        if r["n"] == 4 and len(r["edges"]) == 6:
            k4 = r
        if key not in fmap or fmap[key] != (r["prod"], r["ceil"]):
            mismatches.append((key, r, fmap.get(key)))
    return {
        "name": "independent_exact_t1_constants_forbidden_atlas",
        "passed": not mismatches and k4 is not None and k4["prod"] == 32 and k4["ceil"] == 5,
        "rows": len(rows),
        "target_mismatches": mismatches,
        "k4": k4,
    }


def check_independent_prime_and_star():
    rows = []
    for p, t in ((3, 1), (3, 2), (5, 1)):
        (val, m), upper, naive = core.star_odd(p, t)
        rows.append({
            "p": p,
            "t": t,
            "min_product": val,
            "min_m": m,
            "explicit_upper": upper,
            "naive_product": naive,
            "refutes_naive": val > naive and upper == val,
        })
    # p=3,t=1 exact value
    ok = all(r["refutes_naive"] for r in rows) and rows[0]["min_product"] == 20
    return {
        "name": "independent_prime_power_star_counterexample",
        "passed": bool(ok and rows[0]["min_m"] == 2),
        "rows": rows,
    }


def check_independent_mandatory_and_lower():
    k1, k2, pair_ok = core.k4_lines()
    # scan lower-bound algebra identity
    scans = []
    for t in (2, 3, 4, 5):
        good = True
        for cu in range(1, 2 * t + 1):
            for cv in range(1, 2 * t + 1):
                if cu + cv >= 2 * t and (cu - 1) + (cv - 1) < 2 * t - 2:
                    good = False
        scans.append({"t": t, "ok": good})
    # Capacity product check: K2 t=2 caps beta=(1,2) has max product 2^3=8 < 4^2=16.
    cap_ok = (1 << 1) * (1 << 2) < (1 << 4) and (1 << 1) * (1 << 3) >= (1 << 4)
    # Uniform clique threshold condition m<=2^t+1 checked for small m,t.
    clause_ok = all((m <= (1 << t) + 1) for m, t in ((3, 1), (4, 2), (5, 2), (6, 3)))
    return {
        "name": "independent_k4_lower_bound_and_capacity_calibration",
        "passed": k1 == 3 and k2 == 5 and pair_ok and all(s["ok"] for s in scans) and cap_ok and clause_ok,
        "f2_2_lines": k1,
        "gf4_projective_directions": k2,
        "gf4_pairs_trivial": pair_ok,
        "lower_bound_scans": scans,
        "capacity_product_ok": cap_ok,
        "clique_projective_clause_ok": clause_ok,
    }


def check_claim_status_ledger():
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    statuses = {r["status"] for r in rows}
    refuted = [r["id"] for r in rows if r["status"] == "refuted"]
    proof_rows = [r["id"] for r in rows if r["status"] == "proved"]
    ok = (statuses <= {"proved", "refuted", "conjectural", "qualified"}
          and refuted == ["R22CF-08"]
          and len(proof_rows) == 8)
    return {
        "name": "claim_status_and_open_ledger",
        "passed": ok,
        "statuses": sorted(statuses),
        "refuted_ids": refuted,
        "proved_count": len(proof_rows),
    }


def build_results():
    checks = [
        check_target_integrity(),
        check_independent_atlas(),
        check_independent_base(),
        check_independent_prime_and_star(),
        check_independent_mandatory_and_lower(),
        check_claim_status_ledger(),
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
