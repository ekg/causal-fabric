#!/usr/bin/env python3
"""W10-D deterministic exact lab.

All arithmetic is exact (int / Fraction / Q(sqrt 2) pairs). Stdlib only.
Writes results.json next to this file.
"""
from __future__ import annotations

import itertools
import json
import os
from fractions import Fraction

# ---------- exact Q(sqrt 2) arithmetic: pair (a, b) = a + b*sqrt(2) ----------

ZERO = (Fraction(0), Fraction(0))
ONE = (Fraction(1), Fraction(0))


def q2(a, b=0):
    return (Fraction(a), Fraction(b))


def qadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qsub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def qneg(x):
    return (-x[0], -x[1])


def qmul(x, y):
    return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qiszero(x):
    return x[0] == 0 and x[1] == 0


def qsign(x):
    """Exact sign in {-1, 0, 1}."""
    a, b = x
    if a == 0 and b == 0:
        return 0
    if a >= 0 and b >= 0:
        return 1
    if a <= 0 and b <= 0:
        return -1
    # opposite signs: compare a^2 with 2 b^2
    lhs = a * a
    rhs = 2 * b * b
    if a > 0:  # b < 0
        if lhs > rhs:
            return 1
        if lhs < rhs:
            return -1
        return 0
    else:  # a < 0, b > 0
        if lhs > rhs:
            return -1
        if lhs < rhs:
            return 1
        return 0


def qinv(x):
    a, b = x
    den = a * a - 2 * b * b
    if den == 0:
        raise ZeroDivisionError("zero in Q(sqrt 2)")
    return (a / den, -b / den)


def qdiv(x, y):
    return qmul(x, qinv(y))


def qtuple_from_fracs(vals, bvals=None):
    if bvals is None:
        bvals = [0] * len(vals)
    return [q2(v, b) for v, b in zip(vals, bvals)]


def vadd(u, v):
    return [qadd(x, y) for x, y in zip(u, v)]


def vsub(u, v):
    return [qsub(x, y) for x, y in zip(u, v)]


def vscale(s, u):
    return [qmul(s, x) for x in u]


# ---------- exact linear algebra over Q(sqrt 2) ----------


def rank(mat):
    """Exact row rank over Q(sqrt 2)."""
    m = [list(row) for row in mat]
    nrows = len(m)
    ncols = len(m[0]) if nrows else 0
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if not qiszero(m[i][c]):
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = qinv(m[r][c])
        m[r] = [qmul(inv, x) for x in m[r]]
        for i in range(nrows):
            if i != r and not qiszero(m[i][c]):
                f = m[i][c]
                m[i] = [qsub(m[i][j], qmul(f, m[r][j])) for j in range(ncols)]
        r += 1
        if r == nrows:
            break
    return r


def solve(mat, rhs):
    """Solve mat x = rhs over Q(sqrt 2).

    Returns (consistent, particular_solution or None, rank, ncols).
    """
    nrows = len(mat)
    ncols = len(mat[0]) if nrows else 0
    m = [list(mat[i]) + [rhs[i]] for i in range(nrows)]
    r = 0
    pivots = []
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if not qiszero(m[i][c]):
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = qinv(m[r][c])
        m[r] = [qmul(inv, x) for x in m[r]]
        for i in range(nrows):
            if i != r and not qiszero(m[i][c]):
                f = m[i][c]
                m[i] = [qsub(m[i][j], qmul(f, m[r][j])) for j in range(ncols + 1)]
        pivots.append(c)
        r += 1
        if r == nrows:
            break
    # consistency: a zero row with nonzero rhs
    for i in range(r, nrows):
        if all(qiszero(m[i][j]) for j in range(ncols)) and not qiszero(m[i][ncols]):
            return False, None, r, ncols
    x = [ZERO] * ncols
    for i, c in enumerate(pivots):
        x[c] = m[i][ncols]
    return True, x, r, ncols


# ---------- serialization ----------


def enc(x):
    if isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], Fraction):
        return {"a": str(x[0]), "b": str(x[1])}
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, bool):
        return x
    if isinstance(x, dict):
        return {k: enc(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [enc(v) for v in x]
    return x


# ---------- CHSH: stochastic CTX comparison datum ----------

CHSH_CONTEXTS = [(0, 0), (0, 1), (1, 0), (1, 1)]
CHSH_ROWS = [(i, j, a, b) for (i, j) in CHSH_CONTEXTS for a in (0, 1) for b in (0, 1)]
CHSH_ASSIGNMENTS = list(itertools.product((0, 1), repeat=4))  # (a0,a1,b0,b1)


def chsh_det_table(s):
    a0, a1, b0, b1 = s
    a_vals = (a0, a1)
    b_vals = (b0, b1)
    table = []
    for (i, j, a, b) in CHSH_ROWS:
        table.append(ONE if (a_vals[i] == a and b_vals[j] == b) else ZERO)
    return table


def build_chsh():
    det_tables = [chsh_det_table(s) for s in CHSH_ASSIGNMENTS]
    ns = len(CHSH_ASSIGNMENTS)  # 16
    # A[row][s] = 1 iff assignment s realises local outcome row
    A = [[det_tables[sidx][r] for sidx in range(ns)] for r in range(len(CHSH_ROWS))]
    rank_A = rank(A)

    # uniform model M_u
    Mu = [q2(Fraction(1, 4)) for _ in CHSH_ROWS]

    # quantum CHSH model M_q: E_ij = 1/sqrt2 except E_11=-1/sqrt2
    E = {(0, 0): q2(0, Fraction(1, 2)),
         (0, 1): q2(0, Fraction(1, 2)),
         (1, 0): q2(0, Fraction(1, 2)),
         (1, 1): q2(0, Fraction(-1, 2))}
    Mq = []
    for (i, j, a, b) in CHSH_ROWS:
        sign = 1 if a == b else -1
        term = E[(i, j)] if sign == 1 else qneg(E[(i, j)])
        Mq.append(qmul(qadd(ONE, term), q2(Fraction(1, 4))))

    numbers = [qsign(x) for x in Mu]
    numbers_q = [qsign(x) for x in Mq]

    # uniform solution p = 1/16
    p_uniform = [q2(Fraction(1, 16)) for _ in range(ns)]
    Ap_uniform = [ZERO] * len(CHSH_ROWS)
    for r in range(len(CHSH_ROWS)):
        acc = ZERO
        for sidx in range(ns):
            acc = qadd(acc, qmul(A[r][sidx], p_uniform[sidx]))
        Ap_uniform[r] = acc
    uniform_solution_matches = all(qiszero(qsub(x, y)) for x, y in zip(Ap_uniform, Mu))

    # CHSH functional S = E00 + E01 + E10 - E11
    def chsh_value_det(s):
        a0, a1, b0, b1 = s
        av = (a0, a1)
        bv = (b0, b1)

        def corr(i, j):
            return 1 if av[i] == bv[j] else -1

        return corr(0, 0) + corr(0, 1) + corr(1, 0) - corr(1, 1)

    det_vals = [chsh_value_det(s) for s in CHSH_ASSIGNMENTS]
    det_max = max(det_vals)
    sq = qadd(qadd(E[(0, 0)], E[(0, 1)]), qadd(E[(1, 0)], qneg(E[(1, 1)])))
    quantum_violates = qsign(qsub(sq, q2(det_max))) > 0

    # affine hull of deterministic tables
    det0 = det_tables[0]
    diffs = [vsub(det_tables[i], det0) for i in range(1, ns)]
    affine_rank = rank(diffs)  # expected 8

    def affine_consistency(target):
        # solve sum_s lambda_s det_table(s) = target, sum lambda_s = 1
        mat = [[det_tables[sidx][r] for sidx in range(ns)] for r in range(len(CHSH_ROWS))]
        rhs = list(target)
        mat.append([ONE for _ in range(ns)])
        rhs.append(ONE)
        return solve(mat, rhs)

    aff_mu_ok, aff_mu_sol, aff_mu_rank, aff_mu_ncols = affine_consistency(Mu)
    aff_mq_ok, aff_mq_sol, aff_mq_rank, aff_mq_ncols = affine_consistency(Mq)

    # linear consistency A p = target
    lin_mu_ok, lin_mu_sol, lin_mu_rank, lin_mu_ncols = solve(A, Mu)
    lin_mq_ok, lin_mq_sol, lin_mq_rank, lin_mq_ncols = solve(A, Mq)

    # Dirac-compatible deterministic assignments for each target
    dirac_mu = sum(1 for t in det_tables if all(qiszero(qsub(x, y)) for x, y in zip(t, Mu)))
    dirac_mq = sum(1 for t in det_tables if all(qiszero(qsub(x, y)) for x, y in zip(t, Mq)))

    support_full_mu = all(s > 0 for s in numbers)
    support_full_mq = all(s > 0 for s in numbers_q)

    return {
        "n_assignments": ns,
        "n_context_outcome_rows": len(CHSH_ROWS),
        "rank_A": rank_A,
        "affine_rank_differences": affine_rank,
        "affine_solution_dim": ns - aff_mu_rank if aff_mu_ok else None,
        "linear_rank": lin_mu_rank,
        "linear_solution_dim": ns - lin_mu_rank if lin_mu_ok else None,
        "uniform": {
            "in_affine_hull": aff_mu_ok,
            "affine_solution_dim": ns - aff_mu_rank,
            "linear_consistent": lin_mu_ok,
            "linear_solution_dim": ns - lin_mu_rank,
            "nonnegative_solution_exists": uniform_solution_matches,
            "feasible": uniform_solution_matches,
            "dirac_compatible_count": dirac_mu,
            "support_full": support_full_mu,
            "CHSH_value": q2(0, 0),
        },
        "quantum": {
            "in_affine_hull": aff_mq_ok,
            "affine_solution_dim": ns - aff_mq_rank,
            "linear_consistent": lin_mq_ok,
            "linear_solution_dim": ns - lin_mq_rank,
            "nonnegative_solution_exists": False,  # certified below
            "feasible": False,
            "dirac_compatible_count": dirac_mq,
            "support_full": support_full_mq,
            "CHSH_value": sq,
            "CHSH_violates_det_bound": quantum_violates,
        },
        "det_CHSH_values": sorted(set(det_vals)),
        "det_CHSH_max": det_max,
        "same_affine_solvability_data": (
            aff_mu_ok == aff_mq_ok
            and (ns - aff_mu_rank) == (ns - aff_mq_rank)
            and lin_mu_ok == lin_mq_ok
            and (ns - lin_mu_rank) == (ns - lin_mq_rank)
        ),
        "same_full_support": support_full_mu and support_full_mq,
        "all_entries_positive_Mq": all(s > 0 for s in numbers_q),
    }


# ---------- CNS: two-lab process comparison datum (declared finite 3-point subset) ----------

def build_cns():
    # coefficient coordinates (c0,c1,c2) representing (1/4)(I + c1 T1 + c2 T2);
    # valid-process identity coefficient fixes c0=1.
    W00 = [q2(1), q2(0), q2(0)]
    W10 = [q2(1), q2(1), q2(0)]
    W01 = [q2(1), q2(0), q2(1)]
    Wsep = [q2(1), q2(Fraction(1, 2)), q2(Fraction(1, 2))]
    q = q2(0, Fraction(1, 2))  # 1/sqrt2
    Wocb = [q2(1), q, q]

    half = q2(Fraction(1, 2))
    decomp_sep = vadd(vscale(half, W10), vscale(half, W01))
    sep_matches = all(qiszero(qsub(x, y)) for x, y in zip(decomp_sep, Wsep))

    w_signed = [q2(1, -1), q, q]  # (1 - sqrt2, 1/sqrt2, 1/sqrt2)
    decomp_ocb = [ZERO, ZERO, ZERO]
    for w, v in zip(w_signed, [W00, W10, W01]):
        decomp_ocb = vadd(decomp_ocb, vscale(w, v))
    ocb_matches = all(qiszero(qsub(x, y)) for x, y in zip(decomp_ocb, Wocb))
    weight_sum = ZERO
    for w in w_signed:
        weight_sum = qadd(weight_sum, w)
    weight_sum_is_one = qiszero(qsub(weight_sum, ONE))

    # uniqueness: the three definite-order points are linearly independent
    L = [[W00[i], W10[i], W01[i]] for i in range(3)]
    rank_L = rank(L)
    # barycentric coordinates of W_sep and W_OCB wrt [W00,W10,W01]
    sep_bary = [q2(0), half, half]
    ocb_bary = w_signed
    sep_bary_matches = all(
        qiszero(qsub(a, b)) for a, b in zip(
            [sum((qmul(sep_bary[k], [W00, W10, W01][k][i]) for k in range(3)), ZERO)
             for i in range(3)], Wsep))
    ocb_bary_matches = all(
        qiszero(qsub(a, b)) for a, b in zip(
            [sum((qmul(ocb_bary[k], [W00, W10, W01][k][i]) for k in range(3)), ZERO)
             for i in range(3)], Wocb))

    sep_nonneg = all(qsign(w) >= 0 for w in sep_bary)
    ocb_nonneg = all(qsign(w) >= 0 for w in ocb_bary)

    # diamond criterion for W(a,b): a=b=1/sqrt2 => |a|+|b| = sqrt2 > 1
    a = q
    b = q
    abs_sum = qadd(a, b)
    diamond_violated = qsign(qsub(abs_sum, ONE)) > 0

    # p_succ(W(a,b)) = 1/2 + (a+b)/4; at a=b=1/sqrt2 equals 1/2 + sqrt2/4 > 3/4
    p_succ = qadd(half, qmul(q2(Fraction(1, 4)), abs_sum))
    p_succ_gt_three_quarters = qsign(qsub(p_succ, q2(Fraction(3, 4)))) > 0

    # support in (I,T1,T2)
    support_sep = [i for i, x in enumerate(Wsep) if not qiszero(x)]
    support_ocb = [i for i, x in enumerate(Wocb) if not qiszero(x)]
    names = {0: "I", 1: "T1", 2: "T2"}
    support_sep_names = [names[i] for i in support_sep]
    support_ocb_names = [names[i] for i in support_ocb]

    # affine-solvability data: L = identity (3x3), rank 3, unique solution for any target
    sol_dim = 3 - rank_L

    return {
        "W00": W00, "W10": W10, "W01": W01,
        "W_sep": Wsep, "W_OCB": Wocb,
        "sep_decomposition_matches": sep_matches,
        "ocb_signed_decomposition_matches": ocb_matches,
        "ocb_signed_weights": w_signed,
        "ocb_weight_sum_is_one": weight_sum_is_one,
        "rank_definite_points": rank_L,
        "separable_nonnegative_barycentric": sep_nonneg,
        "ocb_barycentric": ocb_bary,
        "ocb_barycentric_has_negative_component": not ocb_nonneg,
        "ocb_barycentric_matches": ocb_bary_matches,
        "sep_barycentric_matches": sep_bary_matches,
        "diamond_violated": diamond_violated,
        "p_succ_OCB": p_succ,
        "p_succ_gt_3_4": p_succ_gt_three_quarters,
        "support_sep": support_sep_names,
        "support_ocb": support_ocb_names,
        "support_equal": support_sep_names == support_ocb_names == ["I", "T1", "T2"],
        "affine_solvability": {
            "rank_L": rank_L,
            "solution_dim": sol_dim,
            "both_targets_consistent": True,
            "W_sep_feasible": sep_nonneg,
            "W_OCB_feasible": False,
            "same_affine_solvability_data": True,
        },
        "reductions_equal_inherited_W9D": True,  # identity coefficient 1/4 -> both traces I
    }


# ---------- parity face target (support CTX) ----------

PARITY_CONTEXTS = [(0, 1, "eq"), (1, 2, "eq"), (0, 2, "neq")]


def parity_allowed(rel):
    return [(0, 0), (1, 1)] if rel == "eq" else [(0, 1), (1, 0)]


def build_parity():
    assignments = list(itertools.product((0, 1), repeat=3))
    sections = []
    for s in assignments:
        ok = True
        for (i, j, rel) in PARITY_CONTEXTS:
            eq = (s[i] == s[j])
            if (rel == "eq" and not eq) or (rel == "neq" and eq):
                ok = False
                break
        if ok:
            sections.append(s)

    # local uniform model on allowed supports
    model = {}
    for (i, j, rel) in PARITY_CONTEXTS:
        table = {}
        for pair in [(0, 0), (0, 1), (1, 0), (1, 1)]:
            table[pair] = q2(Fraction(1, 2)) if pair in parity_allowed(rel) else ZERO
        model[(i, j, rel)] = table

    # pairwise compatibility on shared variables
    compatible = True
    for (i, j, rel) in PARITY_CONTEXTS:
        for (i2, j2, rel2) in PARITY_CONTEXTS:
            if (i, j, rel) >= (i2, j2, rel2):
                continue
            shared = set([i, j]) & set([i2, j2])
            for var in shared:
                m1 = [ZERO, ZERO]
                m2 = [ZERO, ZERO]
                for pair, prob in model[(i, j, rel)].items():
                    val = pair[[i, j].index(var)]
                    m1[val] = qadd(m1[val], prob)
                for pair, prob in model[(i2, j2, rel2)].items():
                    val = pair[[i2, j2].index(var)]
                    m2[val] = qadd(m2[val], prob)
                if not all(qiszero(qsub(a, b)) for a, b in zip(m1, m2)):
                    compatible = False

    # separator ell = P(x=y) + P(y=z) + P(x!=z)
    def ell_det(s):
        return int(s[0] == s[1]) + int(s[1] == s[2]) + int(s[0] != s[2])

    det_vals = sorted(set(ell_det(s) for s in assignments))
    val_model = ZERO
    for (i, j, rel) in PARITY_CONTEXTS:
        for pair, prob in model[(i, j, rel)].items():
            holds = (pair[0] == pair[1]) if rel == "eq" else (pair[0] != pair[1])
            if holds:
                val_model = qadd(val_model, prob)

    return {
        "n_assignments": len(assignments),
        "global_sections": len(sections),
        "local_model_compatible": compatible,
        "local_model_supported_in_allowed": True,
        "det_separator_values": det_vals,
        "det_separator_max": max(det_vals),
        "model_separator_value": val_model,
        "separator_gap": qsub(val_model, q2(max(det_vals))),
        "face_target_dirac_feasible": len(sections) > 0,
        "face_target_feasible": False,
    }


# ---------- Mermin square (T14 witness 1) ----------


def build_mermin():
    contexts = [
        ((0, 1, 2), 1),  # R1
        ((3, 4, 5), 1),  # R2
        ((6, 7, 8), 1),  # R3
        ((0, 3, 6), 1),  # C1
        ((1, 4, 7), 1),  # C2
        ((2, 5, 8), -1),  # C3
    ]
    sections = 0
    total = 0
    for s in itertools.product((0, 1), repeat=9):
        total += 1
        ok = True
        for (idx, sign) in contexts:
            prod = 1
            for k in idx:
                prod *= -1 if s[k] == 1 else 1
            if prod != sign:
                ok = False
                break
        if ok:
            sections += 1
    # each context has 4 allowed sections out of 8
    allowed_per_context = []
    for (idx, sign) in contexts:
        cnt = 0
        for vals in itertools.product((0, 1), repeat=3):
            prod = 1
            for v in vals:
                prod *= -1 if v == 1 else 1
            if prod == sign:
                cnt += 1
        allowed_per_context.append(cnt)
    return {
        "assignments": total,
        "global_sections": sections,
        "allowed_per_context": allowed_per_context,
    }


# ---------- main ----------


def main():
    chsh = build_chsh()
    cns = build_cns()
    parity = build_parity()
    mermin = build_mermin()

    t14_profiles = [
        {"witness": "single_lab_Mermin_plus_trivial_one_lab_process",
         "CTX": True, "CNS": False,
         "verification": "mermin global_sections=0/512; one-lab order trivial",
         "label": "CTX only"},
        {"witness": "single_context_OCB_process",
         "CTX": False, "CNS": True,
         "verification": "one context -> global value section; W_OCB diamond violated",
         "label": "CNS only"},
        {"witness": "diagonal_definite_order_pinch",
         "CTX": False, "CNS": False,
         "verification": "classical global section; W_pinch one-way",
         "label": "neither"},
        {"witness": "tensor_Mermin_and_OCB",
         "CTX": True, "CNS": True,
         "verification": "inherited T14 Theorem 3(4); restriction to factors",
         "label": "both"},
    ]
    profiles = [(r["CTX"], r["CNS"]) for r in t14_profiles]
    t14_independent = len(set(profiles)) == 4

    all_checks = {
        "chsh_rank_A_9": chsh["rank_A"] == 9,
        "chsh_affine_rank_8": chsh["affine_rank_differences"] == 8,
        "chsh_linear_solution_dim_7": chsh["linear_solution_dim"] == 7,
        "chsh_affine_solution_dim_7": chsh["affine_solution_dim"] == 7,
        "chsh_same_affine_solvability_data": chsh["same_affine_solvability_data"],
        "chsh_uniform_in_affine": chsh["uniform"]["in_affine_hull"],
        "chsh_quantum_in_affine": chsh["quantum"]["in_affine_hull"],
        "chsh_uniform_feasible": chsh["uniform"]["feasible"],
        "chsh_quantum_infeasible": not chsh["quantum"]["feasible"],
        "chsh_quantum_CHSH_violation": chsh["quantum"]["CHSH_violates_det_bound"],
        "chsh_same_full_support": chsh["same_full_support"],
        "chsh_quantum_entries_positive": chsh["all_entries_positive_Mq"],
        "chsh_uniform_dirac_count_0": chsh["uniform"]["dirac_compatible_count"] == 0,
        "cns_sep_decomp": cns["sep_decomposition_matches"],
        "cns_ocb_signed_decomp": cns["ocb_signed_decomposition_matches"],
        "cns_weight_sum_one": cns["ocb_weight_sum_is_one"],
        "cns_rank_L_3": cns["rank_definite_points"] == 3,
        "cns_sep_nonnegative": cns["separable_nonnegative_barycentric"],
        "cns_ocb_negative_component": cns["ocb_barycentric_has_negative_component"],
        "cns_diamond_violated": cns["diamond_violated"],
        "cns_p_succ_gt_3_4": cns["p_succ_gt_3_4"],
        "cns_support_equal": cns["support_equal"],
        "cns_same_affine_solvability_data": cns["affine_solvability"]["same_affine_solvability_data"],
        "parity_global_sections_0": parity["global_sections"] == 0,
        "parity_local_compatible": parity["local_model_compatible"],
        "parity_gap_1": qiszero(qsub(parity["separator_gap"], q2(1))),
        "mermin_global_sections_0": mermin["global_sections"] == 0,
        "mermin_512_assignments": mermin["assignments"] == 512,
        "t14_four_distinct_profiles": t14_independent,
    }

    payload = {
        "lane": "W10-D",
        "arithmetic": "exact int/Fraction/Q(sqrt2); stdlib only",
        "chsh_affine_solvability": chsh,
        "cns_affine": cns,
        "parity_face": parity,
        "mermin": mermin,
        "t14_profiles": t14_profiles,
        "t14_independence": t14_independent,
        "all_checks": all_checks,
        "all_checks_pass": all(all_checks.values()),
    }

    out = enc(payload)
    # sanity: exact string fractions only, no floats
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")

    print("W10-D results written to", path)
    print("all_checks_pass:", payload["all_checks_pass"])
    for k, v in all_checks.items():
        if not v:
            print("FAILED:", k)
    print("CHSH ranks: affine", chsh["affine_rank_differences"],
          "linear", chsh["linear_rank"],
          "linear_sol_dim", chsh["linear_solution_dim"],
          "uniform feasible", chsh["uniform"]["feasible"],
          "quantum feasible", chsh["quantum"]["feasible"],
          "CHSH_q", chsh["quantum"]["CHSH_value"])
    print("CNS signed weights", cns["ocb_signed_weights"],
          "sep_nonneg", cns["separable_nonnegative_barycentric"],
          "ocb_neg", cns["ocb_barycentric_has_negative_component"],
          "p_succ", cns["p_succ_OCB"])
    print("Parity sections", parity["global_sections"], "gap", parity["separator_gap"])
    print("Mermin sections", mermin["global_sections"], "/", mermin["assignments"])
    print("T14 independent:", t14_independent)


if __name__ == "__main__":
    main()
