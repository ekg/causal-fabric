#!/usr/bin/env python3
"""Independent verifier for Lane G results (no g_core import for checks)."""
from __future__ import annotations

import copy
import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "data" / "results.json"
ROUND34_CERT = (
    HERE.parents[3] / "experiments" / "round26_round32" / "round33" / "round34"
    / "data" / "synthesis_certificate.json"
)


# --- independent minimal relation functions ---------------------------------

def all_rel(doms):
    ts = list(product(*doms))
    for m in range(1 << len(ts)):
        yield frozenset(ts[i] for i in range(len(ts)) if (m >> i) & 1)


def proj(E, k):
    if not E:
        return tuple(frozenset() for _ in range(k))
    return tuple(frozenset(t[i] for t in E) for i in range(k))


def box(E, doms):
    if not E:
        return frozenset()
    return frozenset(product(*proj(E, len(doms))))


def loss1(E, doms):
    return len(box(E, doms)) - len(E)


def boxes_inside(E, doms):
    out = []
    ps = proj(E, len(doms))
    opts = []
    for i in range(len(doms)):
        vals = sorted(ps[i])
        o = [frozenset(c) for r in range(1, len(vals) + 1) for c in combinations(vals, r)]
        opts.append(o)
    for ch in product(*opts):
        b = frozenset(product(*ch))
        if b <= E:
            out.append(b)
    return out


def br_small(E, doms):
    if not E:
        return 0
    bs = boxes_inside(E, doms)
    for k in range(1, len(E) + 1):
        for comb in combinations(bs, k):
            if frozenset().union(*comb) == E:
                return k
    return len(E)


def closure2(E, doms):
    """J_2 for any arity: tuple whose every 2-coordinate projection occurs."""
    k = len(doms)
    if not E:
        return frozenset()
    if k <= 2:
        return frozenset(E)
    allowed = []
    for i, j in combinations(range(k), 2):
        allowed.append((i, j, frozenset((t[i], t[j]) for t in E)))
    out = []
    for t in product(*doms):
        if all((t[i], t[j]) in s for i, j, s in allowed):
            out.append(t)
    return frozenset(out)


# --- validation -------------------------------------------------------------

def validate(r, cert34):
    errs = []

    def req(cond, msg):
        if not cond:
            errs.append(msg)

    ex = r["exhaustive"]
    req(ex["2x2"]["relation_count"] == 16, "2x2 relation count")
    req(ex["2x3"]["relation_count"] == 64, "2x3 relation count")
    req(ex["ternary_binary"]["relation_count"] == 256, "ternary relation count")
    req(ex["ternary_binary"]["rwise_hierarchy_0_le_L2_le_L1_L3_zero_count"] == 256, "hierarchy")
    for key in ["permutation_flip_invariance_violations", "quotient_monotonicity_violations",
                "marginalization_monotonicity_violations", "conditioning_monotonicity_violations"]:
        req(ex["ternary_binary"][key] == 0, f"{key} must be 0")
    req(ex["ternary_binary"]["duplication"]["decreases"] == 0, "duplication decreases")
    req(ex["ternary_binary"]["duplication"]["strict_increases"] > 0, "duplication witness")
    ru = ex["ternary_binary"]["residual_union_ordered_pairs"]
    req(ru["increases"] > 0 and ru["decreases"] > 0, "residual union both directions")
    t32 = ex["three_by_two"]
    req(t32["relation_count"] == 4096, "3x2x2 relation count")
    req(t32["quotient_3_to_2_L1_violations"] == 0, "L1 quotient survives on 3x2x2")
    req(t32["quotient_3_to_2_L2_violations"] == 240, "L2 quotient violations count")
    req(t32["quotient_J2_not_commute_with_image_count"] == 240, "J2 commutation failures")
    req(t32["conditioning_L2_violations"] == 0, "conditioning L2 monotone")
    req(t32["duplication_L1_decreases"] == 0, "duplication L1 no decreases")
    cex = ex["r_ge_2_counterexamples"]
    req(cex["quotient_L2_increase"]["profile_before"]["2"] == 0, "quotient cex before")
    req(cex["quotient_L2_increase"]["profile_after"]["2"] == 1, "quotient cex after")
    req(cex["marginalization_L2_increase"]["profile_before"]["2"] == 0, "marg cex before")
    req(cex["marginalization_L2_increase"]["profile_after"]["2"] == 1, "marg cex after")

    # Independent recomputation of the two r=2 counterexamples.
    d3 = ((0, 1, 2), (0, 1), (0, 1))
    E_q = frozenset({(0, 1, 1), (1, 0, 1), (2, 0, 0)})
    map_q = ((0, 1, 0), (0, 1), (0, 1))
    Eq_img = frozenset((map_q[0][t[0]], t[1], t[2]) for t in E_q)
    dq = ((0, 1), (0, 1), (0, 1))
    req(len(closure2(E_q, d3)) - len(E_q) == 0, "quotient counterexample before L2=0")
    req(len(closure2(Eq_img, dq)) - len(Eq_img) == 1, "quotient counterexample after L2=1")
    d4 = ((0, 1), (0, 1), (0, 1), (0, 1, 2))
    E_m = frozenset({(0, 0, 1, 1), (0, 1, 0, 0), (1, 0, 0, 2)})
    Em_img = frozenset((t[0], t[1], t[2]) for t in E_m)
    dm = ((0, 1), (0, 1), (0, 1))
    req(len(closure2(E_m, d4)) - len(E_m) == 0, "marginalization counterexample before L2=0")
    req(len(closure2(Em_img, dm)) - len(Em_img) == 1, "marginalization counterexample after L2=1")

    # Independent recheck of all 2x2 census and ternary monotonicity (own functions).
    d2 = ((0, 1), (0, 1))
    cnt = {}
    for E in all_rel(d2):
        key = (loss1(E, d2), br_small(E, d2))
        cnt[key] = cnt.get(key, 0) + 1
    got = {(x["loss"], x["boolean_rank"]): x["count"] for x in ex["2x2"]["loss_boolean_rank_counts"]}
    req(cnt == got, "2x2 independent census mismatch")

    d3 = ((0, 1), (0, 1), (0, 1))
    q_v = m_v = c_v = 0
    for E in all_rel(d3):
        L1 = loss1(E, d3)
        L2 = len(closure2(E, d3)) - len(E)
        # quotient coordinate 0
        E2 = frozenset((0, t[1], t[2]) for t in E)
        dq = ((0,), (0, 1), (0, 1))
        if loss1(E2, dq) > L1 or (len(closure2(E2, dq)) - len(E2)) > L1:
            q_v += 1
        # marginalization
        E3 = frozenset((t[0], t[1]) for t in E)
        dm = ((0, 1), (0, 1))
        if loss1(E3, dm) > L1:
            m_v += 1
        # conditioning
        E4 = frozenset(t for t in E if t[0] == 0)
        if loss1(E4, d3) > L1:
            c_v += 1
        req(L2 <= L1, "J2 <= J1 violated") if E else None
    req(q_v == 0, "independent quotient monotonicity failed")
    req(m_v == 0, "independent marginalization monotonicity failed")
    req(c_v == 0, "independent conditioning monotonicity failed")

    cat = r["catalog"]
    req(cat["l_shape"]["loss_L1"] == 1 and cat["l_shape"]["boolean_rank"] == 2, "L-shape")
    for row in cat["diagonal"]:
        m = row["m"]
        req(row["loss_L1"] == m * m - m and row["boolean_rank"] == m, f"diagonal m={m}")
    for row in cat["parity_even"]:
        k = row["k"]
        for rr in range(1, k):
            req(row["loss_profile"][str(rr)] == 2 ** (k - 1), f"parity k={k} r={rr}")
        req(row["loss_profile"][str(k)] == 0, f"parity k={k} r=k")
        req(row["exp2_uniform_TC"] == "2", f"parity k={k} TC")
    prod = cat["product_support_non_product_weights"]
    req(prod["support_is_full_box"] is True and prod["is_product"] is False, "product-support example")

    st = r["static_premium_trivialization"]
    req(len(st["rows"]) == 12, "static rows")
    for row in st["rows"]:
        req(row["static_correlation_premium"] == 0, f"static premium R={row['R']}")
        req(row["static_unrestricted_min_total"] == row["static_lossless_min_total"], f"static minima R={row['R']}")
    req(st["grid_optimality_check_for_R_1_12"] is True, "grid optimality")

    a = r["round32_round34_audit"]
    req(a["fiber_audit"]["total_L1"] == 1, "fiber total loss")
    req(a["fiber_audit"]["loss_matches_certificate"] is True, "fiber loss cert")
    req(a["fiber_audit"]["support_box_loss_total"] == 1, "support box loss")
    req(a["fiber_audit"]["pair_2_2_support_intersection"] == [5, 6], "pair 2,2 intersection")
    req(a["fiber_audit"]["pair_2_2_realized_residual"] == 6, "pair 2,2 residual")
    req(a["static_snapshot"]["observable_class_count"] == 5, "class count")
    req(a["static_snapshot"]["ssr_witness_error_count"] == 0, "SSR witness")
    req(a["static_snapshot"]["ssr_min_total_states"] == 5, "SSR min")
    req(a["static_snapshot"]["operational_unrestricted_min_total"] == 6, "op min")
    req(a["static_snapshot"]["operational_lossless_min_total"] == 9, "lossless min")
    req(a["static_snapshot"]["replicated_lossless_profile"] == [7, 7], "replicated profile")
    req(a["support_matroid_check"]["exchange_violations_count"] > 0, "matroid violation count")
    req(a["support_matroid_check"]["maximal_face_sizes_uniform"] is False, "matroid uniformity")
    # Specific exchange violation I={2,5}, J={0,3,4}.
    faces = a["support_matroid_check"]["faces"]
    ind = {frozenset()}
    for f in faces:
        for rr in range(1, len(f) + 1):
            for c in combinations(f, rr):
                ind.add(frozenset(c))
    I = frozenset({2, 5})
    J = frozenset({0, 3, 4})
    req(I in ind and J in ind and not any(frozenset(I | {e}) in ind for e in J - I),
        "specified matroid exchange violation")

    bg = a["budget_region_geometry"]
    req(bg["budget_row_count"] == 91 == bg["certificate_budget_row_count"], "budget rows")
    req(bg["expected_budgets_exact"] is True, "expected budgets")
    req(bg["unrestricted_matches_criterion"] is True, "unrestricted criterion")
    req(bg["lossless_matches_criterion"] is True, "lossless criterion")
    req(bg["unrestricted_pareto_minima"] == [[3, 3]], "unrestricted Pareto")
    req(bg["lossless_pareto_minima"] == [[3, 6], [6, 3]], "lossless Pareto")
    req(bg["premium_matches_certificate"] is True, "premium cert")
    req(bg["premium_peak_states"] == 3 and bg["premium_total_states"] == 3, "premium values")
    req(bg["lossless_set_convex_midpoint_9_2_9_2_excluded"] is True, "nonconvex midpoint")
    req(bg["lossless_set_is_principal_orthant"] is False, "lossless non-principal")
    req(bg["unrestricted_set_is_principal_orthant"] is True, "unrestricted principal")
    # Independent budget recomputation from the committed certificate.
    rows = cert34["budget_rows"]
    un = {(r["budget"][0], r["budget"][1]) for r in rows if r["unrestricted_feasible"]}
    lo = {(r["budget"][0], r["budget"][1]) for r in rows if r["lossless_feasible"]}
    req(len(rows) == 91, "cert rows")
    req(all((b1 >= 3 and b2 >= 3) == ((b1, b2) in un) for b1 in range(1, 15) for b2 in range(1, 15) if b1 + b2 <= 14),
        "independent unrestricted criterion")
    req(all(((b1 >= 6 and b2 >= 3) or (b1 >= 3 and b2 >= 6)) == ((b1, b2) in lo)
            for b1 in range(1, 15) for b2 in range(1, 15) if b1 + b2 <= 14),
        "independent lossless criterion")

    pl = a["projection_loss_vs_premium"]
    req(pl["minimal_operational_realization_total_L1"] == 1, "minimal loss")
    req(pl["state_count_premium_total"] == 3, "premium total")
    req(pl["premium_exceeds_loss"] is True, "premium > loss")

    d0 = r["diagonal_premium_zero_witness"]
    req(d0["fiber_loss"] == 0 and d0["premium_bound"] == 0, "diagonal premium zero witness")

    return errs


def tamper_mutations(r):
    muts = []

    def add(name, fn):
        muts.append((name, fn))

    add("2x2_count", lambda x: x["exhaustive"]["2x2"].__setitem__("relation_count", 15))
    add("quotient_viol", lambda x: x["exhaustive"]["ternary_binary"].__setitem__("quotient_monotonicity_violations", 1))
    add("dup_dec", lambda x: x["exhaustive"]["ternary_binary"]["duplication"].__setitem__("decreases", 1))
    add("lshape_loss", lambda x: x["catalog"]["l_shape"].__setitem__("loss_L1", 0))
    add("parity_loss", lambda x: x["catalog"]["parity_even"][1]["loss_profile"].__setitem__("1", 3))
    add("diag_loss", lambda x: x["catalog"]["diagonal"][3].__setitem__("loss_L1", 10))
    add("static_premium", lambda x: x["static_premium_trivialization"]["rows"][0].__setitem__("static_correlation_premium", 1))
    add("class_count", lambda x: x["round32_round34_audit"]["static_snapshot"].__setitem__("observable_class_count", 4))
    add("fiber_loss", lambda x: x["round32_round34_audit"]["fiber_audit"].__setitem__("total_L1", 2))
    add("budget_count", lambda x: x["round32_round34_audit"]["budget_region_geometry"].__setitem__("budget_row_count", 90))
    add("pareto", lambda x: x["round32_round34_audit"]["budget_region_geometry"].__setitem__("lossless_pareto_minima", [[3, 3]]))
    add("premium_total", lambda x: x["round32_round34_audit"]["budget_region_geometry"].__setitem__("premium_total_states", 2))
    add("matroid", lambda x: x["round32_round34_audit"]["support_matroid_check"].__setitem__("exchange_violations_count", 0))
    add("product", lambda x: x["catalog"]["product_support_non_product_weights"].__setitem__("is_product", True))
    add("three_by_two_L2", lambda x: x["exhaustive"]["three_by_two"].__setitem__("quotient_3_to_2_L2_violations", 0))
    add("r_ge_2_counterexample", lambda x: x["exhaustive"]["r_ge_2_counterexamples"]["quotient_L2_increase"]["profile_after"].__setitem__("2", 0))
    return muts


def main() -> int:
    r = json.loads(RESULTS.read_text())
    cert34 = json.loads(ROUND34_CERT.read_text())
    errs = validate(r, cert34)
    if errs:
        print("FAIL", errs[:10])
        return 1
    muts = tamper_mutations(r)
    caught = 0
    missed = []
    for name, fn in muts:
        x = copy.deepcopy(r)
        fn(x)
        if validate(x, cert34):
            caught += 1
        else:
            missed.append(name)
    print(f"independent validation PASS ({len(muts)} tamper probes, {caught} caught, missed={missed})")
    return 0 if not missed else 1


if __name__ == "__main__":
    raise SystemExit(main())
