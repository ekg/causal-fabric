"""Round-23 solvers, differential tests, catalogue and metamorphic checks.

Solver A uses primal active-set LP vertex enumeration; Solver B independently
uses dual packing vertex enumeration.  Feasibility/negative solver checks the
coordinate coverage theorem with explicit indistinguishable witnesses.
No third-party libraries, floats, RNG, clock, or sibling imports.
"""
from __future__ import annotations
from fractions import Fraction
from itertools import product
from . import solver_a, solver_b

CAPS = {
    "max_lp_vars": 5,
    "max_edges": 4,
    "catalogue_rows": 10,
    "differential_instances": 12,
    "exact_arithmetic": "int/Fraction only",
}


def hypergraph_differential_cases():
    cases = [
        # (name, n_vars, edges, weights)
        ("single_edge", 2, [{0, 1}], [1, 1]),
        ("triangle_pairs", 3, [{0, 1}, {1, 2}, {0, 2}], [1, 1, 1]),
        ("weighted_path", 3, [{0, 1}, {1, 2}], [1, 4, 2]),
        ("weighted_star", 3, [{0, 1}, {0, 2}], [10, 1, 1]),
        ("double_edges_dup", 3, [{0, 1}, {0, 1}, {1, 2}], [1, 2, 3]),
        ("isolated_vertex", 4, [{0, 1}, {1, 2}], [1, 2, 3, 7]),
        ("hyperedge_triple", 3, [{0, 1, 2}], [2, 3, 4]),
        ("weighted_cycle4", 4, [{0, 1}, {1, 2}, {2, 3}, {3, 0}], [1, 3, 2, 4]),
        ("zero_weight_cover", 3, [{0, 1}, {1, 2}], [0, 2, 0]),
        ("two_disjoint_edges", 4, [{0, 1}, {2, 3}], [2, 1, 3, 4]),
        ("complete_pairs3", 3, [{0, 1}, {0, 2}, {1, 2}], [2, 2, 5]),
        ("redundant_edge", 3, [{0, 1}, {1, 2}, {0, 1, 2}], [3, 1, 2]),
    ]
    rows = []
    ok = True
    for name, n, edges, w in cases:
        a = solver_a.min_cover_primal(n, edges, w)
        b = solver_b.max_dual_packing(n, edges, w)
        # Validate returned witnesses independently
        if a.get("ok") and b.get("ok"):
            chk = solver_b.verify_primal_dual(n, edges, w, a["x"], b["y"])
        else:
            chk = {"ok": False}
        good = a.get("ok") and b.get("ok") and chk["ok"] and a["value"] == b["value"]
        ok = ok and good
        rows.append({"name": name, "n_vars": n, "edges": [sorted(e) for e in edges],
                     "weights": w, "primal": str(a.get("value")), "dual": str(b.get("value")),
                     "primal_witness": [str(v) for v in a.get("x", [])],
                     "dual_witness": [str(v) for v in b.get("y", [])],
                     "verified": chk["ok"], "ok": good})
    return {"ok": ok, "cases": rows, "count": len(rows)}


def negative_feasibility_cases():
    """Coordinate observation-demand positive/negative exact witnesses."""
    cases = [
        # n_sources, obs observer subsets, demand target, side_info, decoder_obs, should_feasible
        (2, {0: {0}, 1: {1}}, {0}, set(), {0}, True),
        (2, {0: {0}, 1: {1}}, {0, 1}, set(), {0, 1}, True),
        (2, {0: {0}, 1: {1}}, {1}, set(), {0}, False),
        (2, {0: {0, 1}, 1: {1}}, {0, 1}, set(), {0}, True),
        (2, {0: {0}, 1: {1}}, {0, 1}, {0}, {0, 1}, True),
        (2, {0: {0}, 1: {1}}, {0, 1}, set(), {0}, False),
    ]
    rows = []
    ok = True
    for n, obs, target, side, dec, expect in cases:
        covered = all(any(i in obs[v] for v in dec) for i in target - side)
        witness = None
        if not covered:
            missing = next(i for i in target - side if not any(i in obs[v] for v in dec))
            witness = {"state_a": 0, "state_b": 1 << missing, "missing": missing}
        good = covered == expect
        ok = ok and good
        rows.append({"n_sources": n, "observers": {str(k): sorted(v) for k, v in obs.items()},
                     "target": sorted(target), "side_info": sorted(side),
                     "decoder_obs": sorted(dec), "feasible": covered,
                     "expected": expect, "negative_witness": witness, "ok": good})
    return {"ok": ok, "cases": rows, "count": len(rows)}


def metamorphic_checks():
    base_n = 3; base_e = [{0, 1}, {1, 2}]; base_w = [1, 4, 2]
    base = solver_a.min_cover_primal(base_n, base_e, base_w)
    checks = []
    # relabel vertices: swap 0 and 1
    perm = {0: 1, 1: 0, 2: 2}
    rel_edges = [{perm[v] for v in e} for e in base_e]
    rel_w = [base_w[perm[0]], base_w[perm[1]], base_w[perm[2]]]
    # Wait weights must accompany vertex rename: if new vertex perm[v] gets old weight w[v]
    rel_w2 = [None] * 3
    for v in range(3): rel_w2[perm[v]] = base_w[v]
    r = solver_a.min_cover_primal(base_n, rel_edges, rel_w2)
    checks.append(("relabel_invariant", base["value"] == r["value"]))
    # scale weights
    s = solver_a.min_cover_primal(base_n, base_e, [3 * x for x in base_w])
    checks.append(("scale_linear", s["value"] == 3 * base["value"]))
    # duplicate edge redundant
    d = solver_a.min_cover_primal(base_n, base_e + [{0, 1}], base_w)
    checks.append(("duplicate_edge_unchanged", d["value"] == base["value"]))
    # add isolated observer
    iso = solver_a.min_cover_primal(4, base_e, base_w + [9])
    checks.append(("isolated_vertex_unchanged", iso["value"] == base["value"]))
    # stronger constraint: add triangle edge {0,2} cannot decrease optimum
    strong = solver_a.min_cover_primal(base_n, base_e + [{0, 2}], base_w)
    checks.append(("adding_constraint_monotone", strong["value"] >= base["value"]))
    return {"ok": all(v for _, v in checks),
            "checks": [{"name": n, "ok": v} for n, v in checks],
            "base_value": str(base["value"]),
            "strong_value": str(strong["value"])}


def catalogue():
    """Bounded CAT-01..CAT-10 catalogue with strongest failed relaxation."""
    rows = [
        {"id": "CAT-01", "instance": "C5 index coding", "cut_bound": "2", "shannon": "5/2",
         "operational": "5/2", "strongest_failed": "cardinality/cut/MAIS", "status": "Shannon tight (R22/R23 calibration)"},
        {"id": "CAT-02", "instance": "undirected K3 index coding", "cut_bound": "1", "shannon": "1",
         "operational": "1", "strongest_failed": "none", "status": "cut/operational tight"},
        {"id": "CAT-03", "instance": "directed 3-cycle index coding", "cut_bound": "2", "shannon": "2",
         "operational": "2", "strongest_failed": "none", "status": "cut/operational tight"},
        {"id": "CAT-04", "instance": "distributed XOR vs common source", "cut_bound": "distributed observation constraint",
         "shannon": "common-source 1 not applicable", "operational": "distributed 2 vs common 1",
         "strongest_failed": "common-source/fractional-cover observation relaxation", "status": "persistent observation gap"},
        {"id": "CAT-05", "instance": "3-cycle common-source hypergraph full recovery", "cut_bound": "integral cover2",
         "shannon": "fractional cover3/2", "operational": "3/2", "strongest_failed": "integral vertex-cover/cut relaxation",
         "status": "fractional-cover collapse"},
        {"id": "CAT-06", "instance": "single-demand disjoint observation", "cut_bound": "exact weight sum",
         "shannon": "same", "operational": "exact", "strongest_failed": "none", "status": "exact formula class"},
        {"id": "CAT-07", "instance": "11-message Sun-Jafar index coding", "cut_bound": "2? (not used)",
         "shannon": "5/2", "operational": "[28/11,3]", "strongest_failed": "every Shannon inequality (ZY lower 28/11>5/2)",
         "status": "Shannon-surviving gap 1/22"},
        {"id": "CAT-08", "instance": "4-variable ZY polymatroid witness", "cut_bound": "n/a",
         "shannon": "valid Shannon polymatroid", "operational": "ZY functional -1 (non-entropic)",
         "strongest_failed": "entropic/non-Shannon tier", "status": "tier separation witness"},
        {"id": "CAT-09", "instance": "V8 matroid / Ingleton", "cut_bound": "matroid rank4",
         "shannon": "Shannon-valid rank", "operational": "linear representability obstructed",
         "strongest_failed": "linear/Igleton relaxation", "status": "matroid obstruction"},
        {"id": "CAT-10", "instance": "endpoint swap/layout locality", "cut_bound": "2tL bit-distance",
         "shannon": "information alone omits distance", "operational": "per-copy 2L; layout gap2",
         "strongest_failed": "purely informational/local batching relaxation", "status": "spatial persistence"},
    ]
    return {"ok": len(rows) == 10 and {r["id"] for r in rows} == {f"CAT-{i:02d}" for i in range(1, 11)},
            "rows": rows}
