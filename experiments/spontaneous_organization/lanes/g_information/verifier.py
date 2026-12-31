#!/usr/bin/env python3
"""Independent verifier for Lane G results (no g_core import for checks)."""
from __future__ import annotations

import copy
import hashlib
import json
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESULTS = HERE / "data" / "results.json"
ROUND34_CERT = (
    ROOT / "experiments" / "round26_round32" / "round33" / "round34"
    / "data" / "synthesis_certificate.json"
)
STAGE1_RESULTS = (
    ROOT / "experiments" / "autonomous_organization" / "dialectic"
    / "stage1" / "data" / "results.json"
)
STAGE1_RAW = (
    ROOT / "experiments" / "autonomous_organization" / "dialectic"
    / "stage1" / "data" / "raw.json"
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


# --- independent exact log2-linear entropy helpers --------------------------

def _factor(n):
    out = {}
    x = n
    d = 2
    while d * d <= x:
        while x % d == 0:
            out[d] = out.get(d, 0) + 1
            x //= d
        d = 3 if d == 2 else d + 2
    if x > 1:
        out[x] = out.get(x, 0) + 1
    return out


def _log2_int(n):
    return {p: Fraction(e) for p, e in _factor(n).items()}


def _expr_add(a, b, sign=1):
    s = Fraction(sign)
    out = dict(a)
    for p, c in b.items():
        v = out.get(p, Fraction(0)) + s * Fraction(c)
        if v:
            out[p] = v
        elif p in out:
            del out[p]
    return out


def _expr_scale(a, c):
    c = Fraction(c)
    return {p: Fraction(v) * c for p, v in a.items() if Fraction(v) * c != 0}


def _log2_rational(q):
    q = Fraction(q)
    return _expr_add(_log2_int(q.numerator), _log2_int(q.denominator), -1)


def _entropy_counts_expr(counts):
    counts = [int(c) for c in counts if c > 0]
    total = sum(counts)
    out = _log2_int(total)
    for c in counts:
        out = _expr_add(out, _expr_scale(_log2_int(c), Fraction(c, total)), -1)
    return out


def _counts_of(E, i):
    d = {}
    for t in E:
        d[t[i]] = d.get(t[i], 0) + 1
    return [d[v] for v in sorted(d)]


def _tc_uniform_expr(E, k):
    out = {}
    for i in range(k):
        out = _expr_add(out, _entropy_counts_expr(_counts_of(E, i)))
    return _expr_add(out, _log2_int(len(E)), -1)


def _logbox_expr(E, k):
    bs = 1
    for i in range(k):
        bs *= len({t[i] for t in E})
    return _expr_add(_log2_int(bs), _log2_int(len(E)), -1)


def _kl_sum_expr(E, k):
    out = {}
    for i in range(k):
        counts = _counts_of(E, i)
        h = _entropy_counts_expr(counts)
        out = _expr_add(out, _expr_add(_log2_int(len(counts)), h, -1))
    return out


def _weighted_entropy_expr(weights):
    out = {}
    for p in weights:
        p = Fraction(p)
        if p > 0:
            out = _expr_add(out, _expr_scale(_log2_rational(Fraction(1, 1) / p), p))
    return out


def _weighted_tc_expr(joint, k):
    joint = {t: Fraction(p) for t, p in joint.items()}
    out = {}
    for i in range(k):
        marg = {}
        for t, p in joint.items():
            marg[t[i]] = marg.get(t[i], Fraction(0)) + p
        out = _expr_add(out, _weighted_entropy_expr(marg.values()))
    return _expr_add(out, _weighted_entropy_expr(joint.values()), -1)


def _coeffs(field):
    return {int(p): Fraction(c) for p, c in field["log2_prime_coefficients"].items()}


def _expr_strdict(expr):
    return {str(p): str(Fraction(c)) for p, c in sorted(expr.items()) if Fraction(c) != 0}


def _decimal_expr(expr, digits=12):
    with localcontext() as ctx:
        ctx.prec = max(50, digits + 35)
        ln2 = Decimal(2).ln()
        total = Decimal(0)
        for p, c in expr.items():
            c = Fraction(c)
            total += (Decimal(c.numerator) / Decimal(c.denominator)) * (Decimal(p).ln() / ln2)
        quant = Decimal(1).scaleb(-digits)
        return format(total.quantize(quant, rounding=ROUND_HALF_EVEN), "f")


@lru_cache(maxsize=None)
def _uniform_tc_census():
    out = {}
    for name, doms in [
        ("2x2", ((0, 1), (0, 1))),
        ("2x2x2", ((0, 1), (0, 1), (0, 1))),
        ("3x2x2", ((0, 1, 2), (0, 1), (0, 1))),
    ]:
        tuples = list(product(*doms))
        n = id_fail = eq_bad = zero_bad = mu_cnt = equal_cnt = zero_cnt = 0
        for mask in range(1 << len(tuples)):
            E = frozenset(tuples[i] for i in range(len(tuples)) if (mask >> i) & 1)
            if not E:
                continue
            n += 1
            tc = _tc_uniform_expr(E, len(doms))
            lb = _logbox_expr(E, len(doms))
            kl = _kl_sum_expr(E, len(doms))
            if _expr_add(_expr_add(tc, lb, -1), kl) != {}:
                id_fail += 1
            marg_u = all(len(set(_counts_of(E, i))) == 1 for i in range(len(doms)))
            if (tc == lb) != marg_u:
                eq_bad += 1
            bs = 1
            for i in range(len(doms)):
                bs *= len({t[i] for t in E})
            if (tc == {}) != (bs == len(E)):
                zero_bad += 1
            mu_cnt += int(marg_u)
            equal_cnt += int(tc == lb)
            zero_cnt += int(tc == {})
        out[name] = {
            "nonempty_relations": n,
            "exact_identity_failures": id_fail,
            "equality_iff_marginals_uniform_failures": eq_bad,
            "tc_zero_iff_box_failures": zero_bad,
            "marginals_uniform_count": mu_cnt,
            "tc_equals_logbox_count": equal_cnt,
            "tc_zero_count": zero_cnt,
        }
    return out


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
    lsh = cat["l_shape"]
    req(lsh["loss_L1"] == 1 and lsh["boolean_rank"] == 2, "L-shape")
    E_l = frozenset({(0, 0), (0, 1), (1, 0)})
    tc_l = _tc_uniform_expr(E_l, 2)
    lb_l = _logbox_expr(E_l, 2)
    kl_l = _kl_sum_expr(E_l, 2)
    diff_l = _expr_add(tc_l, lb_l, -1)
    req(tc_l == {3: Fraction(1), 2: Fraction(-4, 3)}, "independent L-shape TC expression")
    req(lb_l == {2: Fraction(2), 3: Fraction(-1)}, "independent L-shape log-box expression")
    req(kl_l == {2: Fraction(10, 3), 3: Fraction(-2)}, "independent L-shape KL expression")
    req(diff_l == {3: Fraction(2), 2: Fraction(-10, 3)}, "independent L-shape difference")
    req(_coeffs(lsh["uniform_TC_exact"]) == tc_l, "L-shape TC formula (must be log2(3)-4/3)")
    req(_coeffs(lsh["log2_box_over_E_exact"]) == lb_l, "L-shape log-box formula")
    req(_coeffs(lsh["marginal_KL_sum_exact"]) == kl_l, "L-shape KL sum formula")
    req(_coeffs(lsh["identity_residual_exact"]) == {}, "L-shape exact identity residual zero")
    req(_coeffs(lsh["uniform_TC_minus_log2_box_over_E_exact"]) == diff_l, "L-shape difference formula")
    req(lsh["identity_holds"] is True, "L-shape identity_holds")
    req(lsh["marginals_uniform_on_projections"] is False, "L-shape marginals not uniform")
    req(lsh["uniform_TC_equals_log2_box_over_E"] is False, "L-shape TC != log box ratio")
    req(lsh["uniform_TC_strictly_below_log2_box_over_E"] is True, "L-shape TC below box ratio")
    req(lsh["support_box_over_E_ratio"] == str(Fraction(4, 3)), "L-shape box ratio")
    req(lsh["uniform_TC_decimal_12dp"] == _decimal_expr(tc_l), "L-shape TC decimal recomputation")
    req(lsh["log2_box_over_E_decimal_12dp"] == _decimal_expr(lb_l), "L-shape logbox decimal recomputation")
    req(lsh["uniform_TC_decimal_12dp"].startswith("0.251629"), "L-shape TC 0.251629...")
    req(lsh["log2_box_over_E_decimal_12dp"].startswith("0.415037"), "L-shape logbox 0.415037...")
    w = lsh["strict_inequality_integer_witness"]
    req(w["lhs"] == 3 ** 6 == 729 and w["rhs"] == 2 ** 10 == 1024 and w["lhs"] < w["rhs"],
        "L-shape integer inequality witness")
    req("exp2_uniform_TC" not in lsh, "obsolete exp2_uniform_TC field must be absent")

    for row in cat["diagonal"]:
        m = row["m"]
        req(row["loss_L1"] == m * m - m and row["boolean_rank"] == m, f"diagonal m={m}")
        E_d = frozenset((i, i) for i in range(m))
        req(_coeffs(row["uniform_TC_exact"]) == _log2_int(m), f"diagonal m={m} exact TC=log2 m")
        req(_coeffs(row["log2_box_over_E_exact"]) == _log2_int(m), f"diagonal m={m} logbox=log2 m")
        req(_coeffs(row["identity_residual_exact"]) == {}, f"diagonal m={m} identity")
        req(row["support_box_over_E_ratio"] == str(Fraction(m)), f"diagonal m={m} box ratio")
        req(row["marginals_uniform_on_projections"] is True, f"diagonal m={m} marg uniform")
        req(row["uniform_TC_equals_log2_box_over_E"] is True, f"diagonal m={m} equality")
        req(row["uniform_TC_matches_log2_m"] is True, f"diagonal m={m} matches log2 m")
        req(row["uniform_TC_decimal_12dp"] == _decimal_expr(_log2_int(m)), f"diagonal m={m} decimal")
    for row in cat["parity_even"]:
        k = row["k"]
        for rr in range(1, k):
            req(row["loss_profile"][str(rr)] == 2 ** (k - 1), f"parity k={k} r={rr}")
        req(row["loss_profile"][str(k)] == 0, f"parity k={k} r=k")
        E_p = frozenset(t for t in product((0, 1), repeat=k) if sum(t) % 2 == 0)
        exp_tc = _tc_uniform_expr(E_p, k)
        req(exp_tc == {2: Fraction(1)}, f"independent parity k={k} TC=1bit")
        req(_coeffs(row["uniform_TC_exact"]) == exp_tc, f"parity k={k} exact TC=1 bit")
        req(_coeffs(row["identity_residual_exact"]) == {}, f"parity k={k} identity")
        req(row["support_box_over_E_ratio"] == "2", f"parity k={k} box ratio 2")
        req(row["marginals_uniform_on_projections"] is True, f"parity k={k} marg uniform")
        req(row["uniform_TC_equals_log2_box_over_E"] is True, f"parity k={k} equality")
        req(row["uniform_TC_matches_one_bit"] is True, f"parity k={k} matches one bit")
        req(row["uniform_TC_decimal_12dp"] == "1.000000000000", f"parity k={k} TC decimal")
    prod = cat["product_support_non_product_weights"]
    req(prod["support_is_full_box"] is True and prod["is_product"] is False,
        "non-product full-box example support/product flags")
    pmat = [[Fraction(2, 5), Fraction(1, 10)], [Fraction(1, 10), Fraction(2, 5)]]
    joint = {(i, j): pmat[i][j] for i in range(2) for j in range(2)}
    exp_prod_tc = _weighted_tc_expr(joint, 2)
    req(exp_prod_tc == {2: Fraction(13, 5), 5: Fraction(-1)},
        "independent non-product full-box TC expression")
    req(_coeffs(prod["total_correlation_exact"]) == exp_prod_tc, "non-product full-box exact TC")
    req(prod["exact_tc_positive"] is True and prod["exact_tc_zero"] is False,
        "non-product full-box TC positive flags")
    req(prod["total_correlation_decimal_12dp"] == _decimal_expr(exp_prod_tc),
        "non-product full-box decimal")
    req(prod["product_mismatches"] == [[0, 0], [0, 1], [1, 0], [1, 1]],
        "non-product full-box all entries mismatch product")
    req(prod["marginals"] == {"row": ["1/2", "1/2"], "col": ["1/2", "1/2"]},
        "non-product full-box marginals")

    prod0 = cat["product_support_product_weights"]
    req(prod0["support_is_full_box"] is True and prod0["is_product"] is True,
        "full-box product example support/product flags")
    pmat0 = [[Fraction(1, 3), Fraction(1, 3)], [Fraction(1, 6), Fraction(1, 6)]]
    joint0 = {(i, j): pmat0[i][j] for i in range(2) for j in range(2)}
    exp_prod0_tc = _weighted_tc_expr(joint0, 2)
    req(exp_prod0_tc == {}, "independent full-box product example TC must be exactly zero")
    req(_coeffs(prod0["total_correlation_exact"]) == {}, "full-box product example exact TC zero")
    req(prod0["exact_tc_zero"] is True and prod0["exact_tc_positive"] is False,
        "full-box product example zero flags")
    req(prod0["total_correlation_decimal_12dp"] == _decimal_expr(exp_prod0_tc),
        "full-box product example decimal")
    req(prod0["total_correlation_decimal_12dp"] == "0.000000000000",
        "full-box product example zero decimal text")
    req(prod0["product_mismatches"] == [], "full-box product example no product mismatches")
    req(prod0["marginals"] == {"row": ["2/3", "1/3"], "col": ["1/2", "1/2"]},
        "full-box product example marginals")
    for i in range(2):
        for j in range(2):
            row_m = sum(pmat0[i])
            col_m = sum(pmat0[k][j] for k in range(2))
            req(pmat0[i][j] == row_m * col_m, "full-box product independent factorization check")

    defs = r["definitions"]
    req("full_box_total_correlation_criterion" in defs,
        "full-box TC criterion definition present")
    req("factorizes" in defs["full_box_total_correlation_criterion"],
        "full-box TC criterion states factorization")
    g3 = next(t for t in r["proposed_theorems"] if t["id"] == "G3")["statement"]
    req("Arbitrary nonuniform weights on a full box have" not in g3,
        "obsolete arbitrary-nonuniform full-box positive-TC claim absent")
    req("factorizes as the product of its coordinate marginals" in g3,
        "G3 contains full-box factorization criterion")
    req("[[1/3,1/3],[1/6,1/6]]" in g3 and "TC=0" in g3,
        "G3 contains exact zero-TC product instance")
    req("arbitrary nonuniform weights on a full box have l_1=0 but positive tc"
        not in json.dumps(r).lower(),
        "obsolete full-box positive-TC claim absent from all results")

    req(r["uniform_tc_exhaustive"] == _uniform_tc_census(), "uniform TC exhaustive census mismatch")

    se = r["stage1_scheduling_evidence"]
    s1 = json.loads(STAGE1_RESULTS.read_text())
    raw = json.loads(STAGE1_RAW.read_text())
    sec = s1["summary"]["cross_family"]["scheduling_dependence"]
    sec2 = s1["summary"]["generational_organization"]["scheduling_dependence"]
    sec3 = raw["cross_family"]["scheduling_dependence"]
    def actual(d):
        return {
            "length5_enabled_disruption_free_total": d["path6_enabled_disruption_free_length5_total"],
            "length5_goal_reaching": d["path6_goal_words_count"],
            "length5_goal_words_list_length": len(d["path6_goal_words_all"]),
            "length6_enabled_disruption_free_total": d["path6_enabled_disruption_free_length6_total"],
            "length6_terminal_without_disruption": d["path6_length6_terminal_without_disruption_count"],
            "length6_goal_reaching": d["path6_length6_goal_words_count"],
            "length6_goal_words_list_length": len(d["path6_length6_goal_words_all"]),
            "length6_goal_failing": d["path6_length6_goal_failing_count"],
            "length6_all_scaffold_dead_end_subset": d["path6_length6_all_scaffold_dead_end_count"],
            "length6_distinct_endpoints": d["path6_length6_distinct_endpoint_count"],
            "length6_distinct_goal_endpoints": d["path6_length6_distinct_goal_endpoint_count"],
            "length6_all_terminal_without_disruption": d["path6_length6_all_terminal_without_disruption"],
        }
    ac = actual(sec)
    req(ac == actual(sec2) == actual(sec3), "Stage-1 schedule sections consistent")
    req(se["extracted_counts"] == ac, "Stage-1 schedule extracted counts")
    req(ac["length5_enabled_disruption_free_total"] == 80 and ac["length5_goal_reaching"] == 10,
        "Stage-1 length5 10/80")
    req(ac["length6_enabled_disruption_free_total"] == 160 and ac["length6_terminal_without_disruption"] == 160,
        "Stage-1 length6 160 terminal")
    req(ac["length6_goal_reaching"] == 35 and ac["length6_goal_failing"] == 125,
        "Stage-1 length6 35/160 goal, 125 fail")
    req(se["source_results_sha256"] == hashlib.sha256(STAGE1_RESULTS.read_bytes()).hexdigest(),
        "Stage-1 results sha256")
    req(se["source_raw_sha256"] == hashlib.sha256(STAGE1_RAW.read_bytes()).hexdigest(),
        "Stage-1 raw sha256")
    req(se["raw_sha256_matches_stage1_results_data_files"] is True, "Stage-1 raw hash linkage")
    req(se["cross_section_consistency"] is True, "Stage-1 cross-section consistency")
    req(se["expected_counts_match"] is True, "Stage-1 expected counts flag")
    blind = r["spontaneous_organization_implications"]["levels_1_2_3_blindness"]
    req("0/160" not in blind, "obsolete 0/160 claim absent")
    req("35/160" in blind and "125" in blind and "10/80" in blind, "corrected schedule claim text")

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
    add("lshape_tc_formula_as_logbox", lambda x: x["catalog"]["l_shape"]["uniform_TC_exact"].__setitem__(
        "log2_prime_coefficients", {"2": "2", "3": "-1"}))
    add("lshape_tc_equals_logbox_flag", lambda x: x["catalog"]["l_shape"].__setitem__(
        "uniform_TC_equals_log2_box_over_E", True))
    add("lshape_tc_decimal_logbox", lambda x: x["catalog"]["l_shape"].__setitem__(
        "uniform_TC_decimal_12dp", "0.415037499279"))
    add("parity_tc_tamper", lambda x: x["catalog"]["parity_even"][1]["uniform_TC_exact"].__setitem__(
        "log2_prime_coefficients", {"2": "2"}))
    add("diag_tc_tamper", lambda x: x["catalog"]["diagonal"][3]["uniform_TC_exact"].__setitem__(
        "log2_prime_coefficients", {"2": "12"}))
    add("product_tc_tamper", lambda x: x["catalog"]["product_support_non_product_weights"].__setitem__(
        "exact_tc_positive", False))
    add("product_zero_tc_flag_tamper", lambda x: x["catalog"]["product_support_product_weights"].__setitem__(
        "exact_tc_zero", False))
    add("product_zero_tc_expr_tamper", lambda x: x["catalog"]["product_support_product_weights"]["total_correlation_exact"].__setitem__(
        "log2_prime_coefficients", {"2": "1"}))
    add("g3_old_full_box_claim_tamper", lambda x: next(
        t for t in x["proposed_theorems"] if t["id"] == "G3"
    ).__setitem__("statement", "Arbitrary nonuniform weights on a full box have L_1=0 but positive TC."))
    add("uniform_tc_census_tamper", lambda x: x["uniform_tc_exhaustive"]["2x2"].__setitem__(
        "exact_identity_failures", 1))
    add("schedule_goal_tamper", lambda x: x["stage1_scheduling_evidence"]["extracted_counts"].__setitem__(
        "length6_goal_reaching", 0))
    add("schedule_blind_text_tamper", lambda x: x["spontaneous_organization_implications"].__setitem__(
        "levels_1_2_3_blindness", "10/80 five-event vs 35/160 six-event goal-reaching schedules"))
    add("schedule_length5_tamper", lambda x: x["stage1_scheduling_evidence"]["extracted_counts"].__setitem__(
        "length5_goal_reaching", 0))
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
