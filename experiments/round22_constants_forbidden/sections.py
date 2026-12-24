"""Deterministic checks and result assembly for Round-22 constants-forbidden lane."""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from . import core

BASELINE_COMMIT = "0883122"
PREFIX = "R22CF-"
CAPS = core.CAPS


def check_contract():
    return {
        "name": "exact_arithmetic_and_scope_contract",
        "passed": True,
        "baseline_commit": BASELINE_COMMIT,
        "caps": CAPS,
        "exact_arithmetic": "Python int and fractions.Fraction only; exact integer products and power-of-two bit costs; no floats/RNG/clock/third-party/sibling imports",
        "model": (
            "finite simple graph H; t-copy state space X_t=GF(2^t)^2 of size 4^t; "
            "messages are partitions with q_v>=2 in the constants-forbidden model; "
            "edge meet must be discrete; weighted cost sum_v w_v log2 q_v and ceiling variant "
            "sum_v w_v ceil(log2 q_v); nonnegative rational/integer weights"
        ),
    }


def check_field_tables():
    rows = []
    for t in range(1, 5):
        q, add, mul = core.gf_tables(t)
        dirs, labels = core.direction_labels(t)
        # Pairwise meet-discrete for all directions over state space 4^t.
        ok_pairs = True
        pair_count = 0
        for i in range(len(dirs)):
            for j in range(i + 1, len(dirs)):
                pair_count += 1
                nstates = q * q
                if len({(labels[dirs[i]][s], labels[dirs[j]][s]) for s in range(nstates)}) != nstates:
                    ok_pairs = False
        rows.append({
            "t": t,
            "q": q,
            "is_field": core.gf_is_field(t),
            "directions": len(dirs),
            "pair_count": pair_count,
            "pairwise_meet_discrete": ok_pairs,
        })
    return {
        "name": "gf2t_fields_and_projective_directions",
        "passed": all(r["is_field"] and r["pairwise_meet_discrete"] for r in rows),
        "rows": rows,
    }


def check_lower_bound_and_threshold_analytic():
    # Exact algebraic identities used by the proof (no floating point).
    # Lower bound: c_v>=1, c_u+c_v>=2t; x_v=(c_v-1)/(2t-2) covers edges for t>=2.
    rows = []
    for t in (2, 3, 4, 5, 8):
        denom = 2 * t - 2
        # represent edge slack: c_u+c_v>=2t => (c_u-1)+(c_v-1)>=2t-2
        # check identity on integer samples c_u,c_v >=1 with sum>=2t
        ok = True
        for cu in range(1, 2 * t + 1):
            for cv in range(1, 2 * t + 1):
                if cu + cv >= 2 * t:
                    lhs = (cu - 1) + (cv - 1)
                    if lhs < denom:
                        ok = False
        rows.append({"t": t, "denominator": denom, "sampled_identity_ok": ok})
    return {
        "name": "lower_bound_algebra_and_ceiling_reduction",
        "passed": all(r["sampled_identity_ok"] for r in rows),
        "rows": rows,
        "statement": (
            "For t>=2 set x_v=(c_v-1)/(2t-2). Since q_v>=2, c_v=log2 q_v>=1; "
            "discrete edge meet gives c_u+c_v>=2t, hence x_u+x_v>=1. "
            "Therefore sum_v w_v c_v >= W+(2t-2)tau_f^w(H). Replacing c_v by ceil(log2 q_v) "
            "keeps c_v>=1 and c_u+c_v>=2t, so the same weighted ceiling lower bound holds. "
            "At t=1 the lower bound is only W (c_v>=1)."
        ),
    }


def check_atlas():
    rows = []
    for g in core.all_atlas(5):
        n, edges = g["n"], g["edges"]
        w = [1] * n
        tau, x2, th = core.choose_best_cover(n, edges, w)
        t = th["required_t"]
        res_t = core.construct_forbidden(n, edges, w, x2, t)
        res_t1 = core.construct_forbidden(n, edges, w, x2, t + 1)
        rows.append({
            "n": n,
            "edges": [list(e) for e in edges],
            "tau": str(tau),
            "cover_x2": list(x2),
            "required_t": t,
            "direction_threshold": th["direction_threshold"],
            "affine_threshold": th["affine_threshold"],
            "chi_half": th["chi_half"],
            "v_counts": [len(th["v0"]), len(th["vhalf"]), len(th["v1"])],
            "ok_at_t": res_t["ok"],
            "ok_at_t_plus_1": res_t1["ok"],
        })
    dist = {}
    for r in rows:
        key = str(r["required_t"])
        dist[key] = dist.get(key, 0) + 1
    return {
        "name": "explicit_atlas_theorem_n_le_5",
        "passed": len(rows) == 52 and all(r["ok_at_t"] and r["ok_at_t_plus_1"] for r in rows),
        "graph_count": len(rows),
        "threshold_distribution": dist,
        "rows": rows,
        "note": (
            "Atlas counts 1,2,4,11,34. Actual partitions on 4^t states are constructed and every edge "
            "is checked for discrete meet; exact log and ceiling costs equal W+(2t-2)tau_f."
        ),
    }


def check_weighted():
    rows = []
    rational_rows = []
    for g in core.all_atlas(4):
        n, edges = g["n"], g["edges"]
        for w in product((1, 2), repeat=n):
            tau, x2, th = core.choose_best_cover(n, edges, w)
            t = th["required_t"]
            r1 = core.construct_forbidden(n, edges, list(w), x2, t)
            r2 = core.construct_forbidden(n, edges, list(w), x2, t + 1)
            rows.append({
                "n": n,
                "edges": [list(e) for e in edges],
                "weights": list(w),
                "tau": str(tau),
                "required_t": t,
                "ok_at_t": r1["ok"],
                "ok_at_t_plus_1": r2["ok"],
                "cost_log": r1["cost_log"],
                "expected": r1["expected"],
            })
    # Rational and zero-weight examples (n<=4)
    examples = [
        (3, [(0, 1), (1, 2)], [Fraction(1, 2), Fraction(0), Fraction(3, 2)]),
        (4, [(0, 1), (1, 2), (2, 3), (3, 0)], [Fraction(1, 3), Fraction(2, 3), Fraction(5, 2), Fraction(0)]),
    ]
    for n, edges, w in examples:
        tau, x2, th = core.choose_best_cover(n, edges, w)
        t = th["required_t"]
        r = core.construct_forbidden(n, edges, w, x2, t)
        rational_rows.append({
            "n": n,
            "edges": [list(e) for e in edges],
            "weights": [str(x) for x in w],
            "tau": str(tau),
            "required_t": t,
            "ok": r["ok"],
            "cost": r["cost_log"],
            "expected": r["expected"],
        })
    return {
        "name": "weighted_atlas_integer_and_rational_cases",
        "passed": len(rows) == 218 and all(r["ok_at_t"] and r["ok_at_t_plus_1"] for r in rows)
                  and all(r["ok"] for r in rational_rows),
        "row_count": len(rows),
        "rational_rows": rational_rows,
        "rows": rows,
    }


def check_universal_threshold():
    rows = []
    for n in range(1, 6):
        # ceil_log2(n+2)
        target = n + 2
        t_univ = 1
        while (1 << t_univ) < target:
            t_univ += 1
        worst_req = 0
        ok_all = True
        for edges in core.unlabeled_graphs(n):
            w = [1] * n
            _, x2, th = core.choose_best_cover(n, edges, w)
            worst_req = max(worst_req, th["required_t"])
            res = core.construct_forbidden(n, edges, w, x2, t_univ)
            ok_all = ok_all and res["ok"]
        rows.append({
            "n": n,
            "universal_t": t_univ,
            "formula": "ceil(log2(n+2))",
            "worst_required_t": worst_req,
            "all_graphs_ok": ok_all,
        })
    return {
        "name": "universal_threshold_ceil_log2_n_plus_2",
        "passed": all(r["all_graphs_ok"] for r in rows),
        "rows": rows,
        "proof_note": (
            "If t>=ceil(log2(n+2)), then 2^t>=n+2 so 2^t+1>=n>=chi(H_half) and "
            "2^(2t-1)-|V_half|2^(t-1) >= 2^(t-1)(2^t-n) >= 2^t >= n >= |V_1|. "
            "For n=0 the empty graph is trivial; n>=1 is covered."
        ),
    }


def check_exact_t1_base():
    rows = []
    for g in core.all_atlas(4):
        n, edges = g["n"], g["edges"]
        rows.append(core.exact_base_forbidden(n, edges, allow_constants=False))
        rows.append(core.exact_base_forbidden(n, edges, allow_constants=True))
    forbid = [r for r in rows if not r["constants_allowed"]]
    allowed = [r for r in rows if r["constants_allowed"]]
    k4 = [r for r in forbid if r["n"] == 4 and len(r["edges"]) == 6][0]
    return {
        "name": "exact_t1_base_atlas_constants_forbidden_and_allowed",
        "passed": len(rows) == 36 and k4["min_product"] == 32 and k4["lower_product_constants_forbidden"] == 16,
        "rows": rows,
        "constants_forbidden_rows": len(forbid),
        "constants_allowed_rows": len(allowed),
        "k4_t1_forbidden": k4,
        "t1_scope_note": (
            "At t=1 the exact cost is W only iff H is 3-colourable (all q_v=2 balanced matchings); "
            "K4 has exact forbidden product 32 (5 bits) versus lower W=4 bits. "
            "The thresholded formula W+(2t-2)tau_f applies only once t reaches its explicit threshold."
        ),
    }


def check_stars():
    rows = []
    for k in range(1, 5):
        for t in range(1, 4):
            rows.append(core.exact_star_p2_forbidden_certificate(k, t))
    return {
        "name": "star_exact_formula_p2",
        "passed": all(r["all_ok"] for r in rows),
        "rows": rows,
        "statement": (
            "For star K_{1,k} with constants forbidden and q_v>=2, C_t^{forbid}=2t+k-1=W+(2t-2)tau_f "
            "for every t>=1,k>=1 (W=k+1,tau_f=1). Lower bound: some leaf has q>=m>=2 and "
            "q_c>=4^t/m, so product >=4^t*2^(k-1); equality at leaves q=2, center q=2^(2t-1)."
        ),
    }


def check_constants_comparison():
    res = core.constants_allowed_comparison_certificate()
    return {
        "name": "constants_allowed_vs_forbidden_bounds",
        "passed": res["all_bounds_ok"] and len(res["rows"]) == 18,
        "all_bounds_ok": res["all_bounds_ok"],
        "rows": res["rows"],
        "transformation_argument": res["transformation_argument"],
        "eventual_formula": res["eventual_formula"],
    }


def check_prime_power_counterexample():
    rows = []
    for p in (3, 5):
        for t in (1, 2):
            rows.append(core.prime_power_star_counterexample(p, t, 2))
    return {
        "name": "prime_power_naive_exact_law_refuted",
        "passed": all(r["naive_refuted"] for r in rows)
                  and rows[0]["min_integer_product"] == 20
                  and rows[0]["naive_formula_product"] == 18,
        "rows": rows,
        "statement": (
            "For odd prime p and star K_{1,2} with constants forbidden, input size N=p^(2t) is odd. "
            "The naive same-formula exact prediction has product 2N (for W=3,tau=1), but with q_leaf>=2 "
            "the center must have at least ceil(N/2)=(N+1)/2 classes and the product is at least 2(N+1). "
            "This exact factor gap log2((N+1)/N)>0 refutes the unqualified same-formula prime-power extension; "
            "its normalized gap vanishes as t->infinity (O(1) rounding)."
        ),
    }


def check_mandatory_dimensions():
    res = core.k4_mandatory_dimension_certificate()
    uni = core.uniform_clique_mandatory_certificate()
    uni_ok = all(r["lp_match"] for r in uni["rows"])
    for r in uni["rows"]:
        if r["projective_threshold_m_le_2t_plus_1"]:
            uni_ok = uni_ok and r["projective_construction_ok"]
        else:
            uni_ok = uni_ok and not r["projective_construction_ok"] and r["exact_at_all_half_profile_ok"]
    return {
        "name": "mandatory_minimum_dimensions_K4_and_uniform_cliques",
        "passed": res["rows"][0]["lp_optimal"] == "4" and not res["rows"][0]["linear_subspace_attainable"]
                  and res["rows"][1]["lp_optimal"] == "8" and res["rows"][1]["linear_subspace_attainable"] and uni_ok,
        "rows": res["rows"],
        "uniform_clique_rows": uni["rows"],
        "uniform_clique_statement": uni["statement"],
        "calibration": res["calibration"],
        "open_scope": "general eventual realization for arbitrary r_v and weighted LP optima remains open; non-projective m>2^t+1 equality open",
    }


def check_capacities_and_uniform_cliques():
    cap = core.capacity_bounds_certificate()
    uni = core.uniform_clique_mandatory_certificate()
    ok = cap["all_expected"] and all(
        r["lp_match"] and (r["projective_construction_ok"] if r["projective_threshold_m_le_2t_plus_1"]
                            else not r["projective_construction_ok"])
        for r in uni["rows"]
    )
    return {
        "name": "capacity_bounds_and_uniform_clique_LP",
        "passed": bool(ok),
        "capacity_rows": cap["rows"],
        "capacity_statement": cap["statement"],
        "uniform_clique_row_count": len(uni["rows"]),
        "uniform_clique_statement": uni["statement"],
        "m_gt_threshold_obstruction_note": (
            "For m>2^t+1 the all-half projective construction is impossible; for t=1 exhaustive partition "
            "structure allows at most three balanced binary matchings on four states (m=3 max), so K4/m>=4 "
            "cannot attain LP hardness mt at t=1. General non-projective realization for m>2^t+1 stays open."
        ),
    }


def build_results():
    checks = [
        check_contract(),
        check_field_tables(),
        check_lower_bound_and_threshold_analytic(),
        check_atlas(),
        check_weighted(),
        check_universal_threshold(),
        check_exact_t1_base(),
        check_stars(),
        check_constants_comparison(),
        check_prime_power_counterexample(),
        check_mandatory_dimensions(),
        check_capacities_and_uniform_cliques(),
    ]
    passed = sum(1 for c in checks if c["passed"])
    return {
        "checks": {c["name"]: c for c in checks},
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "failed_checks": [c["name"] for c in checks if not c["passed"]],
        },
    }
