"""Independent audit sections for Round-22 hypergraph collapse."""

from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "experiments" / "round22_hypergraph"


def _res():
    return json.loads((TARGET / "data" / "results.json").read_text(encoding="utf-8"))


def _man():
    return json.loads((TARGET / "manifest.json").read_text(encoding="utf-8"))


def check_target_integrity():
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
        res["lane"] == "round22_hypergraph"
        and res["summary"]["check_count"] == 8
        and res["summary"]["checks_passed"] == 8
        and not res["summary"]["failed_checks"]
        and man["results_sha256"] == actual
        and not bad
        and len(lines) - 1 == man["claim_count"] == len(rows) == 9
        and [r["id"] for r in rows] == [f"R22HG-{i:02d}" for i in range(1, 10)]
    )
    return {
        "name": "target_manifest_claims_schema",
        "passed": bool(ok),
        "results_sha256": actual,
        "source_hash_issues": bad,
        "claim_ids": [r["id"] for r in rows],
    }


def check_lp():
    examples = [
        ("triangle_pair_edges", 3, [(0, 1), (1, 2), (0, 2)], [1, 1, 1], "3/2"),
        ("path_P3", 3, [(0, 1), (1, 2)], [1, 1, 1], "1"),
        ("complete_3_uniform_K4_3", 4, [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)], [1, 1, 1, 1], "4/3"),
        ("weighted_triangle", 3, [(0, 1), (1, 2), (0, 2)], [2, 1, 2], "5/2"),
        ("single_3_hyperedge", 3, [(0, 1, 2)], [1, 1, 1], "1"),
    ]
    tmap = {r["name"]: r for r in _res()["checks"]["exact_fractional_cover_lp_vertex_enumeration"]["rows"]}
    rows = []
    bad = []
    for name, n, edges, w, known in examples:
        tau, verts = core.lp_cover(n, edges, w)
        rows.append({"name": name, "tau": str(tau), "known": known, "verts": len(verts)})
        if str(tau) != known or name not in tmap or tmap[name]["optimal"] != str(tau):
            bad.append((name, tau, known, tmap.get(name)))
    return {
        "name": "independent_rational_lp_vertex_enumeration",
        "passed": not bad and len(rows) == 5,
        "rows": rows,
        "mismatches": bad,
    }


def check_mds():
    examples = {
        "triangle_pair_edges": (3, [(0, 1), (1, 2), (0, 2)], [1, 1, 1]),
        "path_P3": (3, [(0, 1), (1, 2)], [1, 1, 1]),
        "complete_3_uniform_K4_3": (4, [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)], [1, 1, 1, 1]),
        "weighted_triangle": (3, [(0, 1), (1, 2), (0, 2)], [2, 1, 2]),
        "single_3_hyperedge": (3, [(0, 1, 2)], [1, 1, 1]),
    }
    target_rows = _res()["checks"]["exact_mds_vandermonde_constructions"]["rows"]
    mismatches = []
    recs = []
    for tr in target_rows:
        name = tr["example"]
        k = tr["k_scale"]
        n, edges, w = examples[name]
        got = core.mds_recheck(n, edges, w, k)
        recs.append({"example": name, "k": k, "R": got["R"], "M": got["M"], "s": got["s"],
                     "t": got["t"], "bad_subsets": got["bad_subsets"], "cost": got["cost"]})
        checks = [
            got["R"] == tr["R"], got["M"] == tr["M"], got["s"] == tr["s"],
            got["t"] == tr["input_bits_t"], got["class_counts"] == tr["class_counts"],
            got["cost"] == tr["cost_bits_exact"], got["edge_ok"] is True,
            got["bad_subsets"] == 0,
        ]
        if not all(checks):
            mismatches.append({"example": name, "k": k, "got": got, "checks": checks})
    return {
        "name": "independent_mds_vandermonde_recheck",
        "passed": not mismatches and len(recs) == 10,
        "rows": recs,
        "mismatches": mismatches,
    }


def check_finite_partitions():
    tri = [(0, 1), (1, 2), (0, 2)]
    path = [(0, 1), (1, 2)]
    got = []
    for name, edges in (("triangle_pair_edges", tri), ("path_P3", path)):
        for t in (1, 2):
            r = core.exact_partitions(3, edges, t)
            got.append({"example": name, "t": t, **r})
    target = _res()["checks"]["exact_finite_blocklength_partition_checks"]["rows"]
    tmap = {(r["example"], r["t"]): (r["min_product"], r["min_ceil_bits"]) for r in target}
    bad = []
    for r in got:
        if tmap.get((r["example"], r["t"])) != (r["product"], r["ceil"]):
            bad.append((r, tmap.get((r["example"], r["t"]))))
    return {
        "name": "independent_finite_partition_search",
        "passed": not bad and len(got) == 4,
        "rows": got,
        "mismatches": bad,
    }


def check_analytic_and_block():
    # Independent block-bound arithmetic for triangle t0=4 tau=3/2 W=3.
    rows = []
    for t in (4, 5, 8, 9, 40, 43):
        a, b = divmod(t, 4)
        upper = a * 6 + 3 * b  # a*4*(3/2)=6a
        rows.append({"t": t, "upper": upper,
                     "lower_frac_numer": 3 * t, "lower_frac_denom": 2,
                     "bound_ok": Fraction(3 * t, 2) <= upper})
    fixed = []
    for B, e, t in ((2, 2, 5), (4, 2, 5), (8, 3, 10)):
        fixed.append({"B": B, "e": e, "t": t, "infeasible": B ** e < (1 << t)})
    return {
        "name": "independent_block_and_fixed_alphabet_bounds",
        "passed": all(r["bound_ok"] for r in rows) and all(r["infeasible"] for r in fixed[:2]),
        "block_rows": rows,
        "fixed_rows": fixed,
    }


def check_claim_ledger():
    rows = list(csv.DictReader((TARGET / "claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    statuses = {r["status"] for r in rows}
    proved = [r["id"] for r in rows if r["status"] == "proved"]
    ok = statuses <= {"proved", "refuted", "conjectural", "qualified"} and len(proved) == 8 and any(
        r["status"] == "conjectural" for r in rows)
    return {
        "name": "claim_status_ledger",
        "passed": bool(ok),
        "statuses": sorted(statuses),
        "proved_count": len(proved),
    }


def build_results():
    checks = [
        check_target_integrity(),
        check_lp(),
        check_mds(),
        check_finite_partitions(),
        check_analytic_and_block(),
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
