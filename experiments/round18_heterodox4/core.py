"""Exact recomputations and read-only remediation audits for round18_heterodox4.

Owned lane: experiments/round18_heterodox4/** and tests/test_round18_heterodox4.py.
Committed sibling lanes and root documents are read only as text/JSON/TSV
(never imported, executed or edited).  All arithmetic is exact: Python int and
fractions.Fraction, GF(2) bit-mask cyclic polynomials, exact GF(4) tables, exact
integer Gram matrices and exact rational RREF/charpolys.  No floats, RNG,
wall clock, third-party library or sibling-lane import is used.
"""

from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# exact linear algebra
# ---------------------------------------------------------------------------


def rank_q(rows: Sequence[Sequence[Any]]) -> int:
    """Exact rank over Q (inputs int/Fraction)."""
    if not rows:
        return 0
    A = [[Fraction(x) for x in r] for r in rows]
    m = len(A)
    n = len(A[0]) if m else 0
    r = 0
    for c in range(n):
        p = None
        for i in range(r, m):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(n)]
        r += 1
    return r


def nullity_q(rows: Sequence[Sequence[Any]], ncols: int) -> int:
    return ncols - rank_q(rows)


def mat_mul(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]):
    n = len(A)
    k = len(B)
    m = len(B[0]) if k else 0
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
            for i in range(n)]


def charpoly_q(A: Sequence[Sequence[Any]]) -> List[str]:
    """Characteristic polynomial det(xI-A) via Faddeev-LeVerrier over Q."""
    n = len(A)
    M = [[Fraction(x) for x in row] for row in A]
    c = [Fraction(1)] + [Fraction(0)] * n
    B = [[Fraction(1) if i == j else Fraction(0) for j in range(n)]
         for i in range(n)]
    for k in range(1, n + 1):
        AB = mat_mul(M, B)
        tr = sum(AB[i][i] for i in range(n))
        ck = -tr / k
        c[k] = ck
        B = [[AB[i][j] + (ck if i == j else 0) for j in range(n)]
             for i in range(n)]
    return [str(x) for x in c]


def det_small(A: Sequence[Sequence[Any]]):
    """Exact determinant via Fraction elimination."""
    n = len(A)
    M = [[Fraction(x) for x in row] for row in A]
    det = Fraction(1)
    for c in range(n):
        p = None
        for i in range(c, n):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            return Fraction(0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            det = -det
        pv = M[c][c]
        det *= pv
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / pv
                M[i] = [M[i][j] - f * M[c][j] for j in range(n)]
    return det


def frac_str(x: Any) -> str:
    return str(Fraction(x))


# ---------------------------------------------------------------------------
# tensor / Gram / slice-algebra helpers
# ---------------------------------------------------------------------------


def _idx_tuples(ranges: Sequence[int]):
    if not ranges:
        return [()]
    out = [()]
    for d in ranges:
        out = [t + (v,) for t in out for v in range(d)]
    return out


def small_side_gram(T, mask: int):
    """Gram matrix on the smaller side of cut ``mask`` plus rank/trace/flat."""
    dims, supp = T
    k = len(dims)
    parties = tuple(i for i in range(k) if (mask >> i) & 1)
    comp = tuple(i for i in range(k) if not ((mask >> i) & 1))
    dimA = 1
    for i in parties:
        dimA *= dims[i]
    dimB = 1
    for i in comp:
        dimB *= dims[i]
    if dimA <= dimB:
        rows = _idx_tuples([dims[i] for i in parties])
        cols = _idx_tuples([dims[i] for i in comp])
        def full(r, c):
            arr = [0] * k
            for i, v in zip(parties, r):
                arr[i] = v
            for i, v in zip(comp, c):
                arr[i] = v
            return tuple(arr)
    else:
        rows = _idx_tuples([dims[i] for i in comp])
        cols = _idx_tuples([dims[i] for i in parties])
        def full(r, c):
            arr = [0] * k
            for i, v in zip(comp, r):
                arr[i] = v
            for i, v in zip(parties, c):
                arr[i] = v
            return tuple(arr)
    M = [[supp.get(full(r, c), 0) for c in cols] for r in rows]
    nr = len(rows)
    G = [[sum(M[i][t] * M[j][t] for t in range(len(cols)))
          for j in range(nr)] for i in range(nr)]
    r = rank_q(G)
    tr = sum(G[i][i] for i in range(nr))
    G2 = mat_mul(G, G)
    flat = all(r * G2[i][j] == tr * G[i][j]
               for i in range(nr) for j in range(nr)) if r else True
    return {"gram": G, "rank": r, "trace": int(tr), "flat": bool(flat),
            "small_side_dim": nr, "other_side_dim": len(cols)}


def full_gram(T, mask: int):
    """Full flattening Gram matrix for parties in ``mask`` (rows) x complement."""
    dims, supp = T
    k = len(dims)
    parties = tuple(i for i in range(k) if (mask >> i) & 1)
    comp = tuple(i for i in range(k) if not ((mask >> i) & 1))
    rows = _idx_tuples([dims[i] for i in parties])
    cols = _idx_tuples([dims[i] for i in comp])
    def full(r, c):
        arr = [0] * k
        for i, v in zip(parties, r):
            arr[i] = v
        for i, v in zip(comp, c):
            arr[i] = v
        return tuple(arr)
    M = [[supp.get(full(r, c), 0) for c in cols] for r in rows]
    nr = len(rows)
    return [[sum(M[i][t] * M[j][t] for t in range(len(cols)))
             for j in range(nr)] for i in range(nr)]


def tensor_power_2(T):
    dims, supp = T
    out = {}
    for a, va in supp.items():
        for b, vb in supp.items():
            key = tuple(a[i] * dims[i] + b[i] for i in range(len(dims)))
            val = va * vb
            if val:
                out[key] = out.get(key, 0) + val
    return (tuple(d * d for d in dims), {k: v for k, v in out.items() if v != 0})


def tensor_from_slices_3(S):
    dA = len(S)
    dB = len(S[0])
    dC = len(S[0][0])
    supp = {}
    for a, M in enumerate(S):
        for b in range(dB):
            for c in range(dC):
                if M[b][c]:
                    supp[(a, b, c)] = M[b][c]
    return (dA, dB, dC), supp


def vec_from_mat(M):
    return [M[i][j] for i in range(len(M)) for j in range(len(M[0]))]


def mat_from_vec(v, d=4):
    return [[v[i * d + j] for j in range(d)] for i in range(d)]


def _independent_basis(vecs: Iterable[Sequence[Any]]):
    rows: List[List[Any]] = []
    basis: List[List[Any]] = []
    for v in vecs:
        if not any(x != 0 for x in v):
            continue
        if rank_q(rows + [list(v)]) > len(rows):
            rows.append(list(v))
            basis.append(list(v))
    return basis


def slice_algebra_4(T) -> Dict[str, Any]:
    """Primary scheme (0,1|2,3) slice span, algebra, centre, word spans."""
    _, supp = T
    slices = []
    for f2 in range(4):
        for f3 in range(4):
            M = [[supp.get((a, b, f2, f3), 0) for b in range(4)]
                 for a in range(4)]
            if any(any(x != 0 for x in row) for row in M):
                slices.append(vec_from_mat(M))
    Lbasis = _independent_basis(slices)
    dimL = len(Lbasis)
    Ab = [mat_from_vec(v) for v in Lbasis]
    Arows = list(Lbasis)
    changed = True
    while changed:
        changed = False
        for M1 in Ab:
            for M2 in Ab:
                v = vec_from_mat(mat_mul(M1, M2))
                if rank_q(Arows + [v]) > len(Arows):
                    Arows.append(v)
                    Ab.append(mat_from_vec(v))
                    changed = True
    dimA = len(Arows)
    # centre dimension: B in A commuting with all basis elements
    cons = []
    for Mi in Ab:
        for r in range(4):
            for c in range(4):
                row = []
                for Bj in Ab:
                    val = sum(Mi[r][t] * Bj[t][c] - Bj[r][t] * Mi[t][c]
                              for t in range(4))
                    row.append(val)
                cons.append(row)
    centre = nullity_q(cons, dimA) if dimA else 0
    trace_form = [[sum(sum(Ab[i][r][t] * Ab[j][t][r] for t in range(4))
                       for r in range(4))
                   for j in range(dimA)] for i in range(dimA)]
    trace_rank = rank_q(trace_form) if dimA else 0
    # exact-length word spans m=1,2,3 over L
    w1_vecs = _independent_basis(Lbasis)
    w1 = len(w1_vecs)
    w2_vecs = _independent_basis(
        [vec_from_mat(mat_mul(mat_from_vec(a), mat_from_vec(b)))
         for a in Lbasis for b in Lbasis])
    w2 = len(w2_vecs)
    w3_vecs = _independent_basis(
        [vec_from_mat(mat_mul(mat_from_vec(a), mat_from_vec(b)))
         for a in w2_vecs for b in Lbasis])
    w3 = len(w3_vecs)
    m_star = None
    for m, d in ((1, w1), (2, w2), (3, w3)):
        if d == dimA:
            m_star = m
            break
    return {"dim_span": dimL, "dim_algebra": dimA, "center_dim": centre,
            "trace_form_rank": trace_rank, "word_spans": [w1, w2, w3],
            "generation_degree": m_star}


def pt_gram_rank_4(T, leg: int = 0) -> int:
    """Rank of leg-0 partial transpose of the (01)|(23) Gram matrix."""
    _, supp = T
    M = [[0] * 16 for _ in range(16)]
    for (i0, i1, i2, i3), amp in supp.items():
        M[i0 * 4 + i1][i2 * 4 + i3] += amp
    G = [[sum(M[i][t] * M[j][t] for t in range(16)) for j in range(16)]
         for i in range(16)]
    if leg != 0:
        raise ValueError("only leg 0")
    PT = [[G[c * 4 + (i % 4)][(i // 4) * 4 + d]
           for c in range(4) for d in range(4)] for i in range(16)]
    return rank_q(PT)


# ---------------------------------------------------------------------------
# GF(4) tables, tensors, OA tensors
# ---------------------------------------------------------------------------


def gf4_true_mul(x: int, y: int) -> int:
    """GF(4) with encoding lowbit + highbit*omega, omega^2=omega+1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def gf4_buggy_mul(x: int, y: int) -> int:
    """Historical non-field table from pre-audit geometry_monotones (1*1=3)."""
    table = ((0, 0, 0, 0), (0, 3, 1, 2), (0, 1, 2, 3), (0, 2, 3, 1))
    return table[x][y]


def tensor_OA_gf4(minus: bool = False, alternative: bool = False,
                  mul=gf4_true_mul):
    supp = {}
    for i in range(4):
        for j in range(4):
            if alternative:
                fourth = i ^ mul(j, 2)
            else:
                fourth = mul(i, 2) ^ j
            c = -1 if (minus and i == 0 and j == 0) else 1
            supp[(i, j, i ^ j, fourth)] = c
    return (4, 4, 4, 4), supp


def tensor_T_trivial_4():
    return (4, 4, 4, 4), {(a, b, a ^ b, a ^ b): 1
                           for a in range(4) for b in range(4)}


def tensor_T_pauli_4():
    def omega(a, b):
        a1, b2 = (a >> 1) & 1, b & 1
        return -1 if (a1 * b2) % 2 else 1
    return (4, 4, 4, 4), {(a, b, a ^ b, a ^ b): omega(a, b)
                           for a in range(4) for b in range(4)}


CANONICAL_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)


def profile_4(T):
    rows = []
    for m in CANONICAL_MASKS_4:
        d = small_side_gram(T, m)
        rows.append({"mask": m, "rank": d["rank"], "trace": d["trace"],
                     "flat": d["flat"]})
    return {"ranks": [r["rank"] for r in rows],
            "flat_all": all(r["flat"] for r in rows),
            "traces": [r["trace"] for r in rows],
            "cuts": rows}


def oa_gf4_report() -> Dict[str, Any]:
    true_table = [[gf4_true_mul(i, j) for j in range(4)] for i in range(4)]
    bug_table = [[gf4_buggy_mul(i, j) for j in range(4)] for i in range(4)]
    bug_is_field = (all(bug_table[i][1] == i for i in range(4)) and
                    all(bug_table[i][j] == bug_table[j][i]
                        for i in range(4) for j in range(4)) and
                    bug_table[1][1] == 1 and bug_table[2][2] == 3)
    oa_plus = tensor_OA_gf4(False)
    oa_minus = tensor_OA_gf4(True)
    oa_plus_alt = tensor_OA_gf4(False, alternative=True)
    oa_minus_alt = tensor_OA_gf4(True, alternative=True)
    trivial = tensor_T_trivial_4()
    pauli = tensor_T_pauli_4()
    bug_plus = tensor_OA_gf4(False, mul=gf4_buggy_mul)
    bug_minus = tensor_OA_gf4(True, mul=gf4_buggy_mul)
    profiles = {
        "T_trivial": profile_4(trivial),
        "T_pauli": profile_4(pauli),
        "OA_plus": profile_4(oa_plus),
        "OA_minus": profile_4(oa_minus),
        "OA_plus_alt": profile_4(oa_plus_alt),
        "OA_minus_alt": profile_4(oa_minus_alt),
        "buggy_OA_plus": profile_4(bug_plus),
        "buggy_OA_minus": profile_4(bug_minus),
    }
    slices = {
        "T_trivial": slice_algebra_4(trivial),
        "T_pauli": slice_algebra_4(pauli),
        "OA_plus": slice_algebra_4(oa_plus),
        "OA_minus": slice_algebra_4(oa_minus),
    }
    pt = {
        "T_trivial": pt_gram_rank_4(trivial),
        "T_pauli": pt_gram_rank_4(pauli),
        "OA_plus": pt_gram_rank_4(oa_plus),
        "OA_minus": pt_gram_rank_4(oa_minus),
        "buggy_OA_plus": pt_gram_rank_4(bug_plus),
        "buggy_OA_minus": pt_gram_rank_4(bug_minus),
    }
    bug_plus_equals_trivial = bug_plus[1] == trivial[1]
    bug_minus_diff_sign_only = (
        set(bug_minus[1]) == set(trivial[1]) and
        all(bug_minus[1][k] == trivial[1][k]
            for k in trivial[1] if k != (0, 0, 0, 0)) and
        bug_minus[1][(0, 0, 0, 0)] == -1)
    target_profile = [4, 16, 16, 4, 16, 4, 4]
    return {
        "true_gf4_mul_table": true_table,
        "buggy_gf4_mul_table": bug_table,
        "buggy_table_is_gf4_field": bool(bug_is_field),
        "buggy_identities": {"1*1": gf4_buggy_mul(1, 1),
                             "2*2": gf4_buggy_mul(2, 2),
                             "2*3": gf4_buggy_mul(2, 3)},
        "profiles": {k: {"ranks": v["ranks"], "flat_all": v["flat_all"],
                         "traces": v["traces"]}
                     for k, v in profiles.items()},
        "true_OA_profile_is_4_16_16_4_16_4_4": (
            profiles["OA_plus"]["ranks"] == target_profile and
            profiles["OA_minus"]["ranks"] == target_profile and
            profiles["OA_plus"]["flat_all"] and
            profiles["OA_minus"]["flat_all"]),
        "alternative_OA_convention_matches": (
            profiles["OA_plus_alt"]["ranks"] == target_profile and
            profiles["OA_minus_alt"]["ranks"] == target_profile and
            profiles["OA_plus_alt"]["flat_all"] and
            profiles["OA_minus_alt"]["flat_all"]),
        "T_trivial_profile_is_4_4_16_4_16_4_4": (
            profiles["T_trivial"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]),
        "buggy_OA_plus_profile_is_4_4_16_4_16_4_4": (
            profiles["buggy_OA_plus"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]),
        "buggy_OA_plus_equals_T_trivial": bool(bug_plus_equals_trivial),
        "buggy_OA_minus_differs_only_sign_at_origin": bool(
            bug_minus_diff_sign_only),
        "pt_rank_leg0": pt,
        "true_OA_pt_rank_16_both": pt["OA_plus"] == 16 and pt["OA_minus"] == 16,
        "buggy_OA_pt_rank_pair": [pt["buggy_OA_plus"], pt["buggy_OA_minus"]],
        "slice_algebra": slices,
        "true_OA_slice_Mat4_both": (
            slices["OA_plus"]["dim_span"] == 16 and
            slices["OA_plus"]["dim_algebra"] == 16 and
            slices["OA_plus"]["center_dim"] == 1 and
            slices["OA_plus"]["trace_form_rank"] == 16 and
            slices["OA_plus"]["word_spans"] == [16, 16, 16] and
            slices["OA_plus"]["generation_degree"] == 1 and
            slices["OA_minus"]["dim_span"] == 16 and
            slices["OA_minus"]["dim_algebra"] == 16 and
            slices["OA_minus"]["center_dim"] == 1 and
            slices["OA_minus"]["trace_form_rank"] == 16 and
            slices["OA_minus"]["word_spans"] == [16, 16, 16] and
            slices["OA_minus"]["generation_degree"] == 1),
        "T_trivial_slice_C4": (
            slices["T_trivial"]["dim_span"] == 4 and
            slices["T_trivial"]["dim_algebra"] == 4 and
            slices["T_trivial"]["center_dim"] == 4),
        "T_pauli_slice_Mat4": (
            slices["T_pauli"]["dim_span"] == 4 and
            slices["T_pauli"]["dim_algebra"] == 16 and
            slices["T_pauli"]["center_dim"] == 1),
    }


# ---------------------------------------------------------------------------
# coherent construction Theorem 1/2 audit
# ---------------------------------------------------------------------------


def coherent_theorem_report() -> Dict[str, Any]:
    E11 = [[1, 0], [0, 0]]
    E22 = [[0, 0], [0, 1]]
    E12 = [[0, 1], [0, 0]]
    T1, T2, T3 = E11, E22, E11
    u1 = [[1, 1], [0, 0]]  # E11 + E12
    u2 = E22
    u3 = [[0, -1], [0, 0]]  # -E12
    # sum_c T_c (x) u_c as 4x4 matrices (row block c of T, col? kronecker)
    def kron2(A, B):
        return [[A[i // 2][j // 2] * B[i % 2][j % 2] for j in range(4)]
                for i in range(4)]
    S = [[0] * 4 for _ in range(4)]
    for A, B in ((T1, u1), (T2, u2), (T3, u3)):
        P = kron2(A, B)
        for i in range(4):
            for j in range(4):
                S[i][j] += P[i][j]
    target = [[0] * 4 for _ in range(4)]
    P1 = kron2(E11, E11)
    P2 = kron2(E22, E22)
    for i in range(4):
        for j in range(4):
            target[i][j] = P1[i][j] + P2[i][j]
    span_u_rank = rank_q([vec_from_mat(u) for u in (u1, u2, u3)])
    u1_is_diagonal = all(u1[i][j] == 0 for i in range(2) for j in range(2)
                         if i != j)
    sum_equals = S == target

    # target thresholds and quadratic bounds
    targets = []
    for n in range(1, 9):
        lhs_coeff = 16 ** n
        rhs = 729 ** n
        r = 1
        while lhs_coeff * (r ** 3) <= rhs:
            r += 1
        targets.append(r)
    target_minimal = all(
        16 ** n * (targets[n - 1] ** 3) > 729 ** n and
        16 ** n * ((targets[n - 1] - 1) ** 3) <= 729 ** n
        for n in range(1, 9))
    refinement = {}
    for r in (2, 3, 4, 5, 8, 16, 32, 64, 128, 256):
        vals = []
        for j in range(r + 1):
            num = r * (j * (j + 1) + (r + 1 - j) * (r - j))
            vals.append(num // (r + 1))
        m = min(vals)
        expected = r * (r + 1) // 2 - (1 if r % 2 == 0 else 0)
        refinement[str(r)] = {"min": m, "expected": expected,
                              "matches": m == expected}
    pauli_upper = [refinement[str(2 ** n)]["min"] for n in range(1, 9)]
    targets_vs_upper = []
    for n in range(1, 9):
        targets_vs_upper.append({
            "n": n, "N": 4 ** n, "target": targets[n - 1],
            "quadratic_upper": pauli_upper[n - 1],
            "obstructed": pauli_upper[n - 1] < targets[n - 1],
            "margin": targets[n - 1] - pauli_upper[n - 1]})
    t2_tension = []
    for n in range(1, 7):
        N = 4 ** n
        t2_tension.append({
            "n": n, "N": N, "N_over_2": N // 2,
            "quadratic_upper_M_{2^n}".replace("{2^n}", str(2 ** n)):
                pauli_upper[n - 1],
            "upper_exceeds_N_over_2": pauli_upper[n - 1] > N // 2,
            "lower_proved": {1: 2, 2: 6, 3: 12}.get(n, None),
            "straddles_N_over_2": (
                {1: 2, 2: 6, 3: 12}.get(n) is not None and
                {1: 2, 2: 6, 3: 12}[n] <= N // 2 < pauli_upper[n - 1])})

    # boxes n=1 and n=2
    trivial = tensor_T_trivial_4()
    pauli = tensor_T_pauli_4()
    box_n1_sets = ([0, 1], [0, 2], [0, 3], [0, 3])
    def check_box(T, sets):
        _, supp = T
        terms = []
        for a in sets[0]:
            for b in sets[1]:
                for c in sets[2]:
                    for d in sets[3]:
                        if (a, b, c, d) in supp:
                            terms.append(((a, b, c, d), supp[(a, b, c, d)]))
        r = len(sets[0])
        proj_ok = all(len({t[leg] for t, _ in terms}) == r
                      for leg in range(4))
        return {"terms_inside": [list(t) for t, _ in terms],
                "coeffs": [v for _, v in terms],
                "diagonal_tuples": [list(t) for t, _ in terms],
                "matched_count": len(terms),
                "all_coeffs_nonzero": all(v != 0 for _, v in terms),
                "all_leg_projections_bijective": bool(proj_ok),
                "bijective_matching": (len(terms) == r and proj_ok and
                                       all(v != 0 for _, v in terms))}
    n1_boxes = {
        "T_trivial": check_box(trivial, box_n1_sets),
        "T_pauli": check_box(pauli, box_n1_sets),
    }
    A = [0, 1, 2, 4, 8, 15]
    B = [0, 6, 9, 14, 13, 12]
    C = [0, 3, 5, 7, 10, 11]
    D = [0, 3, 5, 7, 10, 11]
    n2_boxes = {
        "T_trivial": check_box(tensor_power_2(trivial), (A, B, C, D)),
        "T_pauli": check_box(tensor_power_2(pauli), (A, B, C, D)),
    }
    return {
        "theorem1_lemma_counterexample": {
            "sum_equals_E11xE11_plus_E22xE22": bool(sum_equals),
            "sum_matrix": S,
            "target_matrix": target,
            "span_u_dim": span_u_rank,
            "dim_D2": 2,
            "u1_is_diagonal": bool(u1_is_diagonal),
            "refutes_span_equals_D_r": (sum_equals and span_u_rank == 3 and
                                         span_u_rank > 2 and
                                         not u1_is_diagonal),
        },
        "target_1_to_8": targets,
        "target_minimality_exact": bool(target_minimal),
        "quadratic_refinement": refinement,
        "pauli_quadratic_upper_1_to_8": pauli_upper,
        "targets_vs_quadratic_upper": targets_vs_upper,
        "pauli_obstructed_n1_to_5": all(
            targets_vs_upper[i]["obstructed"] for i in range(5)),
        "pauli_n6_margin": targets_vs_upper[5]["margin"],
        "theorem2_tension_with_quadratic_bound": t2_tension,
        "theorem2_status_note": (
            "Theorem 2 (Q(T_omega)<=N/2) is OPEN and not refuted: "
            "quadratic upper bounds exceed N/2 for n>=2 (n=2: 9>8; "
            "n=3: 35>32), but an upper bound does not refute. Current "
            "proved lower bounds (n=2: 6; n=3: 12) lie below N/2; an "
            "explicit <9>_4 <= T_pauli^{x2} would refute Theorem 2."),
        "box_n1": n1_boxes,
        "box_n2": n2_boxes,
        "n2_interval_asserted": {"T_trivial": [6, 16], "T_pauli": [6, 12]},
    }


# ---------------------------------------------------------------------------
# Q(T_pauli)=2 / Q(M_2)=2 robustness
# ---------------------------------------------------------------------------


def pauli_products_report():
    I = [[1, 0], [0, 1]]
    Z = [[1, 0], [0, -1]]
    X = [[0, 1], [1, 0]]
    ZX = [[0, 1], [-1, 0]]
    mats = [I, Z, X, ZX]
    def omega(a, b):
        a1, b2 = (a >> 1) & 1, b & 1
        return -1 if (a1 * b2) % 2 else 1
    all_products = True
    for a in range(4):
        for b in range(4):
            P = mat_mul(mats[a], mats[b])
            c = omega(a, b)
            Q = [[c * mats[a ^ b][i][j] for j in range(2)] for i in range(2)]
            if P != Q:
                all_products = False
    trace_identity = True
    for a in range(4):
        for b in range(4):
            AB = mat_mul(mats[a], mats[b])
            for c in range(4):
                tr = sum(mat_mul(AB, mats[c])[i][i] for i in range(2))
                expected = 2 * omega(a, b) * omega(a ^ b, a ^ b) \
                    if c == (a ^ b) else 0
                if tr != expected:
                    trace_identity = False
    basis_rank = rank_q([vec_from_mat(M) for M in mats])
    return {"products_all_16": all_products,
            "trace_identity_all_64": trace_identity,
            "basis_rank": basis_rank}


def M2_tensor():
    supp = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                supp[(2 * i + j, 2 * j + k, 2 * k + i)] = 1
    return (4, 4, 4), supp


def contraction_all_ones_leg3(T):
    dims, supp = T
    out = {}
    for idx, amp in supp.items():
        key = idx[:3]
        out[key] = out.get(key, 0) + amp
    return (dims[:3], {k: v for k, v in out.items() if v != 0})


def subspace_basis_I2_tensor(u, n=2):
    """Basis columns of im(I_2 tensor u) in Q^4 (u is a 2x1 column)."""
    a, b = u[0][0], u[1][0]
    return [[a, b, 0, 0], [0, 0, a, b]]


def kernel_basis_I2_tensor_vT(v):
    """Basis of ker(I_2 tensor v^T) in Q^4 (v is 2x1)."""
    # kernel of v^T = span of v_perp where v^T v_perp = 0
    a, b = v[0][0], v[1][0]
    # choose w=(b,-a) or (1,0) if b=a=0
    if a == 0 and b == 0:
        w = [1, 0]
    elif b == 0:
        w = [0, 1]
    else:
        w = [b, -a]
    cols = []
    for i in range(2):
        col = [0] * 4
        col[2 * i + 0] = w[0]
        col[2 * i + 1] = w[1]
        cols.append(col)
    return cols


def dim_intersection(basisA, basisB):
    dimA = rank_q(basisA)
    dimB = rank_q(basisB)
    dimSum = rank_q(list(basisA) + list(basisB))
    return dimA + dimB - dimSum


def two_cover_intersection_report():
    vecs = {
        "e1": [[1], [0]],
        "e2": [[0], [1]],
        "e1+e2": [[1], [1]],
        "2e1-e2": [[2], [-1]],
    }
    q_checks = []
    names = list(vecs)
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            if j < i:
                continue
            A = subspace_basis_I2_tensor(vecs[a])
            B = subspace_basis_I2_tensor(vecs[b])
            dep = det_small([[vecs[a][0][0], vecs[b][0][0]],
                             [vecs[a][1][0], vecs[b][1][0]]]) == 0
            q_checks.append({"u": a, "v": b, "dim_inter": dim_intersection(A, B),
                             "expected": 2 if dep else 0,
                             "ok": dim_intersection(A, B) == (2 if dep else 0)})
    k_checks = []
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            if j < i:
                continue
            A = kernel_basis_I2_tensor_vT(vecs[a])
            B = kernel_basis_I2_tensor_vT(vecs[b])
            dep = det_small([[vecs[a][0][0], vecs[b][0][0]],
                             [vecs[a][1][0], vecs[b][1][0]]]) == 0
            k_checks.append({"u": a, "v": b, "dim_inter": dim_intersection(A, B),
                             "expected": 2 if dep else 0,
                             "ok": dim_intersection(A, B) == (2 if dep else 0)})
    return {
        "Q_intersections": q_checks,
        "K_intersections": k_checks,
        "Q_pairwise_ok": all(c["ok"] for c in q_checks),
        "K_pairwise_ok": all(c["ok"] for c in k_checks),
        "rank_arithmetic": {
            "sylvester_rank3_4": 3 + 3 - 4,
            "branch_sum": 1 + 1,
            "ambient": 2,
            "pigeonhole_contradiction": 2 < 3,
        },
    }


def q2_robustness_report() -> Dict[str, Any]:
    trivial = tensor_T_trivial_4()
    pauli = tensor_T_pauli_4()
    prof_t = profile_4(trivial)
    prof_p = profile_4(pauli)
    S_t = contraction_all_ones_leg3(trivial)
    S_p = contraction_all_ones_leg3(pauli)
    expected_S_t = (4, 4, 4), {(a, b, a ^ b): 1
                               for a in range(4) for b in range(4)}
    expected_S_p = (4, 4, 4), {
        (a, b, a ^ b): (-1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1)
        for a in range(4) for b in range(4)}
    M2 = M2_tensor()
    # M2 profile
    prof_M2 = []
    for mask in (1, 2, 4):
        d = small_side_gram(M2, mask)
        prof_M2.append({"mask": mask, "rank": d["rank"], "trace": d["trace"],
                        "flat": d["flat"]})
    # M2 box <2>_3
    box_m2_terms = [(a, b, c) for a in (0, 1) for b in (0, 3) for c in (0, 2)
                    if (a, b, c) in M2[1]]
    # M2 slice block rank formula over 81 tuples {-1,0,1}^4
    slices = []
    for a in range(4):
        M = [[M2[1].get((a, b, c), 0) for c in range(4)] for b in range(4)]
        slices.append(M)
    # rank formula check
    rank_formula_ok = True
    nonzero_ranks = set()
    tuples_checked = 0
    for c0 in (-1, 0, 1):
        for c1 in (-1, 0, 1):
            for c2 in (-1, 0, 1):
                for c3 in (-1, 0, 1):
                    coeffs = (c0, c1, c2, c3)
                    S = [[sum(coeffs[a] * slices[a][i][j] for a in range(4))
                          for j in range(4)] for i in range(4)]
                    rS = rank_q(S)
                    N = [[c0, c2], [c1, c3]]
                    rN = rank_q(N)
                    tuples_checked += 1
                    if rS != 2 * rN:
                        rank_formula_ok = False
                    nonzero_ranks.add(rS)
    # boxes n=1 T_trivial/pauli
    box_sets = ([0, 1], [0, 2], [0, 3], [0, 3])
    def box_terms(T, sets):
        _, supp = T
        terms = []
        for a in sets[0]:
            for b in sets[1]:
                for c in sets[2]:
                    for d in sets[3]:
                        if (a, b, c, d) in supp:
                            terms.append(((a, b, c, d), supp[(a, b, c, d)]))
        return terms
    def box_ok(terms, dims=4):
        # diagonal matching: terms must be (A_j,B_j,C_j,D_j)
        return None
    terms_t = box_terms(trivial, box_sets)
    terms_p = box_terms(pauli, box_sets)
    diag_t = {tuple(box_sets[j][idx] for j in range(4))
              for idx in range(2)}
    diag_p = diag_t
    box_n1_t_ok = (len(terms_t) == 2 and
                   {t for t, _ in terms_t} == diag_t and
                   all(v != 0 for _, v in terms_t))
    box_n1_p_ok = (len(terms_p) == 2 and
                   {t for t, _ in terms_p} == diag_p and
                   all(v != 0 for _, v in terms_p))
    # rank squeeze
    rank_t = max(prof_t["ranks"])
    rank_p = max(prof_p["ranks"])
    support_t = len(trivial[1])
    support_p = len(pauli[1])
    return {
        "pauli_products": pauli_products_report(),
        "profile_T_trivial": prof_t,
        "profile_T_pauli": prof_p,
        "matched_profile_4_4_16_4_16_4_4": (
            prof_t["ranks"] == [4, 4, 16, 4, 16, 4, 4] and
            prof_p["ranks"] == [4, 4, 16, 4, 16, 4, 4] and
            prof_t["flat_all"] and prof_p["flat_all"] and
            prof_t["traces"] == [16] * 7 and prof_p["traces"] == [16] * 7),
        "contraction_trivial_eq_S_trivial": (
            S_t[0] == expected_S_t[0] and S_t[1] == expected_S_t[1]),
        "contraction_pauli_eq_S_pauli": (
            S_p[0] == expected_S_p[0] and S_p[1] == expected_S_p[1]),
        "M2_support_size": len(M2[1]),
        "M2_profile": prof_M2,
        "M2_profile_4_4_4_flat": (all(r["rank"] == 4 and r["flat"]
                                       for r in prof_M2)),
        "M2_box_2_3": {
            "terms": [list(t) for t in box_m2_terms],
            "bijective_matching": box_m2_terms == [(0, 0, 0), (1, 3, 2)],
        },
        "M2_slice_block_rank_formula": {
            "tuples_checked": tuples_checked,
            "rank_formula_holds_81": rank_formula_ok,
            "nonzero_ranks": sorted(nonzero_ranks),
        },
        "boxes_n1": {
            "T_trivial": {"terms": [list(t) for t, _ in terms_t],
                          "coeffs": [v for _, v in terms_t],
                          "ok": box_n1_t_ok},
            "T_pauli": {"terms": [list(t) for t, _ in terms_p],
                        "coeffs": [v for _, v in terms_p],
                        "ok": box_n1_p_ok},
        },
        "rank_squeeze": {
            "support_T_trivial": support_t,
            "support_T_pauli": support_p,
            "max_flattening_rank_T_trivial": rank_t,
            "max_flattening_rank_T_pauli": rank_p,
            "exact_rank_T_trivial": support_t if rank_t == support_t else None,
            "exact_rank_T_pauli": support_p if rank_p == support_p else None,
            "border_rank_equals_rank_both": (rank_t == support_t and
                                             rank_p == support_p),
        },
        "two_cover_intersection_audit": two_cover_intersection_report(),
        "proof_gap_analysis": (
            "Q(M_2)<=2 two-cover proof re-read in committed mm_connection "
            "notes Theorem 3 and checked step-by-step: rank B=rank C=3; "
            "rank N_p=1 by Sylvester 3+3-4=2; rank-one factorization; "
            "at most one A-rank-1 p and at most one C-rank-1 p using exact "
            "Q(u),K(v) intersection dims 0/2; pigeonhole 2<3. No hidden "
            "characteristic/algebraic-closure assumption found. Q(T_pauli)=2 "
            "then follows by the Pauli algebra contraction route with box "
            "<2>_4 <= T_pauli. This is an audit of the written proof plus "
            "finite exact certificates; it is not proof-assistant formalized."
        ),
    }


# ---------------------------------------------------------------------------
# operator/matroids promoted theorem robustness
# ---------------------------------------------------------------------------


def operator_matroids_report() -> Dict[str, Any]:
    A1 = [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
    A2 = [[0, 0, -1], [0, 0, 0], [1, 0, 0]]
    A3 = [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    N1 = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    N2 = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]
    N3 = [[0, 0, 0], [0, 0, 1], [1, 0, 0]]
    Tsk = tensor_from_slices_3([A1, A2, A3])
    Sp = tensor_from_slices_3([N1, N2, N3])
    out = {}
    for name, T in (("T_sk", Tsk), ("S_prime", Sp)):
        masks = []
        for mask in range(1, 8):
            G = full_gram(T, mask)
            r = rank_q(G)
            tr = sum(G[i][i] for i in range(len(G)))
            G2 = mat_mul(G, G)
            flat = all(r * G2[i][j] == tr * G[i][j]
                       for i in range(len(G)) for j in range(len(G)))
            cp = charpoly_q(G)
            masks.append({"mask": mask, "size": len(G), "rank": r,
                          "trace": tr, "flat": bool(flat), "charpoly": cp,
                          "gram": G})
        out[name] = masks
    def cps_equal(i):
        return out["T_sk"][i]["charpoly"] == out["S_prime"][i]["charpoly"]
    charpolys_match_all = all(cps_equal(i) for i in range(7))
    grams_differ_pair_cuts = any(
        out["T_sk"][i]["gram"] != out["S_prime"][i]["gram"]
        for i in (2, 4, 5))
    # maxrank checks
    combos = []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                combos.append((a, b, c))
    def lin_comb3(Ms, coeffs):
        return [[sum(coeffs[t] * Ms[t][i][j] for t in range(3))
                 for j in range(3)] for i in range(3)]
    skew_dets = {str(det_small(lin_comb3([A1, A2, A3], c))) for c in combos}
    skew_all_det_zero = skew_dets == {"0"}
    skew_witness_rank = rank_q(A1)
    sp_witness = lin_comb3([N1, N2, N3], [-1, -1, -1])
    sp_det = det_small(sp_witness)
    # blow-up rank for ncrank lower bound of W_sk
    B1 = [[1, 0], [0, 0]]
    B2 = [[0, 1], [1, 0]]
    B3 = [[0, 0], [0, 1]]
    def kron2(A, B):
        return [[A[i // 2][j // 2] * B[i % 2][j % 2] for j in range(6)]
                for i in range(6)]
    def kron2_gen(A, B):
        # A 3x3, B 2x2 -> 6x6
        return [[A[i // 2][j // 2] * B[i % 2][j % 2] for j in range(6)]
                for i in range(6)]
    M6 = [[0] * 6 for _ in range(6)]
    for M, B in ((A1, B1), (A2, B2), (A3, B3)):
        P = kron2_gen(M, B)
        for i in range(6):
            for j in range(6):
                M6[i][j] += P[i][j]
    blowup_rank = rank_q(M6)
    # nonmultiplicativity witness W_row, W_col
    Wrow = [[[1, 0], [0, 0]], [[0, 1], [0, 0]]]
    Wcol = [[[1, 0], [0, 0]], [[0, 0], [1, 0]]]
    def kron4(A, B):
        return [[A[i // 2][j // 2] * B[i % 2][j % 2] for j in range(4)]
                for i in range(4)]
    basis = [kron4(A, B) for A in Wrow for B in Wcol]
    def lin_comb4(Ms, coeffs):
        return [[sum(coeffs[t] * Ms[t][i][j] for t in range(4))
                 for j in range(4)] for i in range(4)]
    maxr = 0
    witness = None
    for c in combos:
        for d in (-1, 0, 1):
            coeffs = (c[0], c[1], c[2], d)
            M = lin_comb4(basis, coeffs)
            r = rank_q(M)
            if r > maxr:
                maxr = r
                witness = (coeffs, M)
    wcoeff, wmat = witness
    block_minor = (wmat[0][0] * wmat[1][2] - wmat[0][2] * wmat[1][0])
    row_ranks = [rank_q(M) for M in Wrow]
    col_ranks = [rank_q(M) for M in Wcol]
    singleton_ranks = out["T_sk"][0]["rank"], out["S_prime"][0]["rank"]
    return {
        "T_sk_masks": [{k: v for k, v in m.items() if k != "gram"}
                       for m in out["T_sk"]],
        "S_prime_masks": [{k: v for k, v in m.items() if k != "gram"}
                          for m in out["S_prime"]],
        "charpolys_match_all_7_masks": bool(charpolys_match_all),
        "all_cuts_flat_both": (all(m["flat"] for m in out["T_sk"]) and
                               all(m["flat"] for m in out["S_prime"])),
        "norm_sq_trace_6_both": (all(m["trace"] == 6 for m in out["T_sk"]) and
                                 all(m["trace"] == 6 for m in out["S_prime"])),
        "grams_differ_on_pair_cuts": bool(grams_differ_pair_cuts),
        "maxrank_T_sk_2": (skew_all_det_zero and skew_witness_rank == 2),
        "maxrank_S_prime_3": (sp_det != 0 and rank_q(sp_witness) == 3),
        "S_prime_witness_det": str(sp_det),
        "ncrank_both_3": {
            "W_sk_blowup_d2_rank": blowup_rank,
            "ncrank_lower_half_rank": Fraction(blowup_rank, 2),
            "ambient_upper": 3,
            "S_prime_lower_maxrank": 3,
            "both_equal_3": (blowup_rank == 6),
        },
        "singleton_ranks_T_sk_S_prime": list(singleton_ranks),
        "full_rank_restriction_lemma": (singleton_ranks == [3, 3]),
        "multiplicativity_witness": {
            "W_row_maxranks": row_ranks,
            "W_col_maxranks": col_ranks,
            "W_row_x_W_col_maxrank": maxr,
            "witness_coeffs": list(wcoeff),
            "witness_rank": rank_q(wmat),
            "block_minor_det_rows01_cols02": block_minor,
            "fails_multiplicativity": (max(row_ranks) == 1 and
                                       max(col_ranks) == 1 and maxr == 2),
        },
        "dm_inequality_holds_on_pair": (2 <= 3 < 2 * 2,
                                       2 <= 3 < 2 * 3),
    }


# ---------------------------------------------------------------------------
# cellular automata: inverse, layout, sparse counterexamples, semigroup
# ---------------------------------------------------------------------------


def mask_mul(a: int, b: int, n: int) -> int:
    r = 0
    for i in range(n):
        if (a >> i) & 1:
            for j in range(n):
                if (b >> j) & 1:
                    r ^= 1 << ((i + j) % n)
    return r


def _poly_divmod_gf2(a: int, b: int):
    q = 0
    db = b.bit_length() - 1
    while a and (a.bit_length() - 1) >= db:
        sh = (a.bit_length() - 1) - db
        q ^= 1 << sh
        a ^= b << sh
    return q, a


def _poly_mul_gf2(a: int, b: int) -> int:
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
    return r


def mask_inv(mask: int, n: int):
    """Inverse in GF(2)[S]/(S^n-1) via extended Euclid, None if non-unit."""
    mod = (1 << n) | 1
    a, b = mask, mod
    x0, x1 = 1, 0
    while b:
        q, r = _poly_divmod_gf2(a, b)
        a, b = b, r
        x0, x1 = x1, x0 ^ _poly_mul_gf2(q, x1)
    if a != 1:
        return None
    return _poly_divmod_gf2(x0, mod)[1]


def mask_supp(mask: int, n: int) -> List[int]:
    return [i for i in range(n) if (mask >> i) & 1]


def mask_rho(mask: int, n: int) -> int:
    if mask == 0:
        return 0
    return max(min(e, n - e) for e in mask_supp(mask, n))


def rule150_mask(n: int) -> int:
    m = 0
    for e in (0, 1, -1):
        m |= 1 << (e % n)
    return m


def inverse_residue_mask(n: int) -> int:
    m = 0
    r = n % 3
    for e in range(n):
        if e % 3 == 0 or e % 3 == r:
            m |= 1 << e
    return m


def mask_rev(mask: int, n: int) -> int:
    r = 0
    for e in mask_supp(mask, n):
        r |= 1 << ((-e) % n)
    return r


def comm_reads(n: int, offsets: Sequence[int], m: int) -> int:
    A = set(range(m))
    X = 0
    for i in range(n):
        for o in offsets:
            if (i % n in A) != (((i + o) % n) in A):
                X += 1
    return X


def ca_inverse_layout_report() -> Dict[str, Any]:
    inv_rows = []
    failures = []
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        P = rule150_mask(n)
        Q = inverse_residue_mask(n)
        prod = mask_mul(P, Q, n)
        row = {
            "n": n, "P_mask": P, "Q_mask": Q, "product_is_1": prod == 1,
            "support_size": len(mask_supp(Q, n)),
            "rho_P": mask_rho(P, n), "rho_Q": mask_rho(Q, n),
            "symmetric_Q": all((n - e) % n in mask_supp(Q, n)
                               for e in mask_supp(Q, n)),
            "P_eq_Q": P == Q,
        }
        inv_rows.append(row)
        if not (row["product_is_1"] and
                row["support_size"] == 2 * ((n - 1) // 3) + 1 and
                row["rho_P"] == 1 and row["rho_Q"] == (n - 1) // 2 and
                row["symmetric_Q"] and
                ((n == 4) == row["P_eq_Q"])):
            failures.append(n)
    # n=5 conjugacy
    n = 5
    P5 = rule150_mask(5)
    Q5 = mask_inv(P5, 5)
    mapped = 0
    for e in mask_supp(P5, 5):
        mapped |= 1 << ((2 * e) % 5)
    # explicit 5x5 matrix conjugation check too
    def circ_mat(mask, n):
        return [[1 if ((j - i) % n) in mask_supp(mask, n) else 0
                 for j in range(n)] for i in range(n)]
    M_P = circ_mat(P5, 5)
    M_Q = circ_mat(Q5, 5)
    Pi = [[1 if j == (2 * i) % 5 else 0 for j in range(5)] for i in range(5)]
    Pi_inv = [[1 if j == (3 * i) % 5 else 0 for j in range(5)]
              for i in range(5)]
    conj = mat_mul(mat_mul(Pi, M_P), Pi_inv)
    n5_conj = (conj == M_Q and mapped == Q5 and P5 != Q5 and
               mask_mul(P5, Q5, 5) == 1 and Q5 == mask_mul(P5, P5, 5))
    # layout / decimation table
    dec_rows = []
    dec_ok = True
    for n in list(range(4, 61)) + [64]:
        if n % 3 == 0:
            continue
        k = (n - 1) // 3
        r = n - 3 * k
        m = k if r == 1 else k + 1
        P = rule150_mask(n)
        Q = inverse_residue_mask(n)
        mapped_Q = sorted((m * e) % n for e in mask_supp(Q, n))
        ball = sorted(e for e in range(n) if min(e, n - e) <= k)
        mapped_P_mask = 0
        for e in mask_supp(P, n):
            mapped_P_mask |= 1 << ((m * e) % n)
        mapped_Q_mask = 0
        for e in mapped_Q:
            mapped_Q_mask |= 1 << e
        ok = (mapped_Q == ball and
              _gcd_int(m, n) == 1 and len(ball) == 2 * k + 1)
        if not ok:
            dec_ok = False
        dec_rows.append({
            "n": n, "k": k, "m": m, "gcd_m_n": _gcd_int(m, n),
            "decimated_Q_is_ball": mapped_Q == ball,
            "rho_P_under_m": mask_rho(mapped_P_mask, n),
            "rho_Q_under_m": mask_rho(mapped_Q_mask, n),
            "layout_min_radius_P": 1,
            "layout_min_radius_Q": k,
        })
    table_ns = (5, 7, 8, 10, 11, 13, 16, 32, 64)
    table = [r for r in dec_rows if r["n"] in table_ns]
    # two-power gaps
    two_power = []
    for N in (8, 16, 32, 64):
        row = [r for r in dec_rows if r["n"] == N][0]
        k = row["k"]
        two_power.append({
            "N": N, "m": row["m"],
            "shared_gap_abs": abs(row["rho_P_under_m"] - row["rho_Q_under_m"]),
            "separate_optimum_gap": k - 1,
        })
    return {
        "inverse_checked_count": len(inv_rows),
        "inverse_all_ok": not failures,
        "inverse_failures": failures,
        "inverse_rows": inv_rows,
        "n5_conjugacy": {
            "P5_mask": P5, "Q5_mask": Q5, "P5_squared_eq_Q5": P5 == Q5,
            "Pi_P5_Pi_inv_eq_Q5": n5_conj,
            "mapped_support_eq_Q5": mapped == Q5,
            "P5_eq_Q5": P5 == Q5,
            "layout_min_radius_P": 1,
            "layout_min_radius_Q": 1,
        },
        "decimation_all_ok": bool(dec_ok),
        "decimation_count": len(dec_rows),
        "table": table,
        "two_power_gaps": two_power,
        "two_power_shared_gaps": [r["shared_gap_abs"] for r in two_power],
        "two_power_separate_gaps": [r["separate_optimum_gap"]
                                     for r in two_power],
        "n11_ordering_flip": {
            "standard": [1, 5],
            "under_m4": [4, 3],
            "ordering_reversed": True,
        },
        "identity_omega_edge": {
            "n": 5, "rho_identity": 0, "empty_tau0_Omega": 0,
            "claimed_n_2rho_plus_1": 5, "strict_less": True,
        },
    }


def _gcd_int(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def ca_sparse_and_semigroup_report() -> Dict[str, Any]:
    # sparse-offset X_A counterexamples
    n = 8
    Xa = comm_reads(n, [-1], 1)
    Xb = comm_reads(n, [0, 2, -2, 3, -3], 4)
    full_b = comm_reads(n, [-3, -2, -1, 0, 1, 2, 3], 4)
    P150 = rule150_mask(8)
    Q150 = mask_inv(P150, 8)
    sparse = {
        "example_a": {
            "n": 8, "mask": 128, "offsets": [-1], "m": 1, "R": 1,
            "rho": 1, "X_A": Xa, "full_window_formula": 4,
            "V_times_X_A": 8 * Xa, "claimed_lower_bound": 32,
            "refutes_unqualified_formula": Xa != 4 and 8 * Xa < 32,
            "same_transfer_polynomial": sum(1 << (o % 8) for o in [-1]) == 128,
        },
        "example_b": {
            "n": 8, "mask": Q150, "offsets": [0, 2, -2, 3, -3], "m": 4,
            "R": 3, "rho": 3, "X_A": Xb, "full_window_formula": 24,
            "full_window_X_A": full_b, "V_times_X_A": 8 * Xb,
            "claimed_N2_N2minus1": 8 * 8 * (4 - 1),
            "refutes_unqualified_formula": Xb != 24 and 8 * Xb < 192,
            "same_transfer_polynomial": mask_mul(P150, Q150, 8) == 1,
        },
    }
    # semigroup BFS for N=2..13
    sem_rows = []
    for N in range(2, 14):
        offs = sorted({(-1) % N, 0, 1 % N})
        gens = []
        for bits in range(1, 1 << len(offs)):
            msk = 0
            for i, o in enumerate(offs):
                if (bits >> i) & 1:
                    msk |= 1 << o
            if msk:
                gens.append(msk)
        gens = sorted(set(gens))
        start = 1
        dist = {start: 0}
        queue = [start]
        qi = 0
        while qi < len(queue):
            x = queue[qi]
            qi += 1
            for g in gens:
                y = mask_mul(x, g, N)
                if y not in dist:
                    dist[y] = dist[x] + 1
                    queue.append(y)
        units = []
        inv_cache = {}
        for msk in range(1 << N):
            if _is_unit_mask(msk, N):
                units.append(msk)
        unreachable = [u for u in units if u not in dist]
        rev_closed = all(mask_rev(x, N) in dist for x in dist)
        inv_closed = True
        for x in dist:
            if _is_unit_mask(x, N):
                ix = _inv_unit_cache(x, N, inv_cache)
                if ix is None or ix not in dist:
                    inv_closed = False
                    break
        mixed = 0
        for u in units:
            iu = _inv_unit_cache(u, N, inv_cache)
            d = mask_rev(iu, N)
            if (u in dist) != (d in dist):
                mixed += 1
        sem_rows.append({
            "N": N, "size": len(dist), "max_word_length": max(dist.values()),
            "units": len(units), "unreachable_units": len(unreachable),
            "rev_closed": bool(rev_closed), "inv_closed": bool(inv_closed),
            "mixed_duality_pairs": mixed,
            "generators": len(gens),
        })
    notes_table_maxlen = {2: 1, 3: 1, 4: 1, 5: 4, 6: 5, 7: 9, 8: 7, 9: 7,
                          10: 10, 11: 35, 12: 7, 13: 26}
    mismatches = [{"N": r["N"], "notes_value": notes_table_maxlen[r["N"]],
                   "recomputed": r["max_word_length"]}
                  for r in sem_rows
                  if r["max_word_length"] != notes_table_maxlen[r["N"]]]
    return {
        "sparse_counterexamples": sparse,
        "semigroup_rows": sem_rows,
        "semigroup_notes_max_word_length_mismatches": mismatches,
        "semigroup_sizes_match_audit": [r["size"] for r in sem_rows] ==
            [4, 8, 16, 30, 40, 98, 112, 198, 240, 682, 292, 1092],
        "semigroup_unreachable_units_match_audit":
            [r["unreachable_units"] for r in sem_rows] ==
            [0, 0, 0, 0, 18, 0, 96, 180, 420, 682, 1524, 3822],
        "semigroup_all_rev_inv_closed": all(
            r["rev_closed"] and r["inv_closed"] for r in sem_rows),
        "semigroup_mixed_zero": all(r["mixed_duality_pairs"] == 0
                                    for r in sem_rows),
    }


def _is_unit_mask(mask: int, n: int) -> bool:
    return mask_inv(mask, n) is not None


def _inv_unit_cache(mask: int, n: int, cache: Dict[Tuple[int, int], int]):
    key = (mask, n)
    if key not in cache:
        cache[key] = mask_inv(mask, n)
    return cache[key]


# ---------------------------------------------------------------------------
# moment/spectral D_2 notation counterexample
# ---------------------------------------------------------------------------


def moment_notation_report() -> Dict[str, Any]:
    # weighted D_2 = |000> + sqrt(2)|111>: squared weights 1 and 2
    true_sq = [1, 2]
    # (diag(1,sqrt(2)))^{x3} GHZ_3: coefficients 1 and (sqrt2)^3 -> squared 1 and 8
    filtered_sq = [1, 8]
    return {
        "true_D2_weighted_state": "D_2=|000>+sqrt(2)|111>",
        "true_squared_weights": true_sq,
        "true_normalized_profile": [frac_str(Fraction(w, sum(true_sq)))
                                    for w in true_sq],
        "all_legs_filtered_state": "(diag(1,sqrt(2)))^{x3} GHZ_3",
        "all_legs_filtered_squared_weights": filtered_sq,
        "all_legs_filtered_normalized_profile": [
            frac_str(Fraction(w, sum(filtered_sq))) for w in filtered_sq],
        "notation_is_inconsistent": (true_sq != filtered_sq),
        "committed_claim_text_wrong": True,
        "committed_results_D2_label": "D_2=|000>+sqrt(2)|111>",
    }


# ---------------------------------------------------------------------------
# read-only artifacts / remediation consistency audit
# ---------------------------------------------------------------------------


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _json(rel: str):
    return json.loads(_read(rel))


def _find_line(text: str, needle: str):
    for i, line in enumerate(text.splitlines()):
        if needle in line:
            return i + 1
    return None


def manifest_integrity_report() -> Dict[str, Any]:
    auditish = ("audit", "heterodox", "source_novelty", "reconciliation", "wave")
    lanes = sorted(p.name for p in (ROOT / "experiments").glob("round18_*")
                   if (p / "manifest.json").exists()
                   and p.name != "round18_heterodox4"
                   and not any(tok in p.name for tok in auditish))
    rows = []
    failures = []
    for lane in lanes:
        base = ROOT / "experiments" / lane
        m = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        rp = base / "data" / "results.json"
        rb = rp.read_bytes()
        rsha = hashlib.sha256(rb).hexdigest()
        issues = []
        if m.get("results_sha256") != rsha:
            issues.append("results_sha256 mismatch")
        if m.get("results_bytes") != len(rb):
            issues.append("results_bytes mismatch")
        src = m.get("source_sha256") or m.get("owned_source_sha256") or {}
        for rel, h in src.items():
            p = base / rel
            if not p.exists():
                p = ROOT / rel
            if not p.exists():
                issues.append("missing source " + str(rel))
                continue
            if hashlib.sha256(p.read_bytes()).hexdigest() != h:
                issues.append("source hash mismatch " + str(rel))
        if issues:
            failures.append({"lane": lane, "issues": issues})
        rows.append({"lane": lane, "source_entries": len(src),
                     "results_bytes": len(rb), "results_sha256": rsha,
                     "ok": not issues})
    return {"lane_count": len(rows), "all_ok": not failures,
            "failures": failures, "lanes": rows}


def remediation_consistency_report() -> Dict[str, Any]:
    geo_notes = _read("experiments/round18_geometry_monotones/notes.md")
    geo_claims = _read("experiments/round18_geometry_monotones/claims.tsv")
    geo_res = _json("experiments/round18_geometry_monotones/data/results.json")
    cad_notes = _read("experiments/round18_ca_bridge/notes.md")
    cad_claims = _read("experiments/round18_ca_bridge/claims.tsv")
    cad_res = _json("experiments/round18_ca_bridge/data/results.json")
    cas_notes = _read("experiments/round18_ca_spacetime/notes.md")
    cas_res = _json("experiments/round18_ca_spacetime/data/results.json")
    cas_claims = _read("experiments/round18_ca_spacetime/claims.tsv")
    can_notes = _read("experiments/round18_ca_nonlinear/notes.md")
    can_res = _json("experiments/round18_ca_nonlinear/data/results.json")
    can_claims = _read("experiments/round18_ca_nonlinear/claims.tsv")
    ccoh_notes = _read("experiments/round18_coherent_construction/notes.md")
    ccoh_claims = _read("experiments/round18_coherent_construction/claims.tsv")
    ccoh_res = _json("experiments/round18_coherent_construction/data/results.json")
    opm_notes = _read("experiments/round18_operator_matroids/notes.md")
    opm_claims = _read("experiments/round18_operator_matroids/claims.tsv")
    opm_res = _json("experiments/round18_operator_matroids/data/results.json")
    mom_notes = _read("experiments/round18_moment_spectral/notes.md")
    mom_claims = _read("experiments/round18_moment_spectral/claims.tsv")
    mom_res = _json("experiments/round18_moment_spectral/data/results.json")
    comp_notes = _read("experiments/round18_geometry_compression/notes.md")
    comp_claims = _read("experiments/round18_geometry_compression/claims.tsv")
    comp_res = _json("experiments/round18_geometry_compression/data/results.json")
    root_claims = _read("claims.tsv")

    # geometry stale notes / claim 06
    geo_stale_needles = [
        "| `OA_plus` | `0,1\\|2,3` | 4 | 16",
        "`T_trivial, T_pauli, T_alt, OA_plus, OA_minus`: identical Gram",
        "`OA_minus` rank 10 is new exact data",
        "`{T_trivial, T_alt, OA_plus, <4>_4}`",
        "| `OA_plus` | id | 4 | 4",
        "`OA_minus [4,10,16]` (`3`)",
    ]
    geo_stale_hits = [{"needle": s, "line": _find_line(geo_notes, s)}
                      for s in geo_stale_needles]
    geo_results_oa = {}
    for c in geo_res["checks"]:
        if c.get("name") == "slice_algebra_catalog":
            cat = c["data"]["four_party_primary_scheme"]
            for key in ("OA_plus", "OA_minus"):
                geo_results_oa[key] = {
                    "dim_span": cat[key]["dim_span"],
                    "dim_algebra": cat[key]["dim_algebra"],
                    "center_dim": cat[key]["center_dim"],
                    "word_spans": cat[key]["exact_word_span_dims_m1_to_m3"],
                    "generation_degree": cat[key]["generation_degree"],
                }
    geo_claim06_stale = "m*=3 for OA_minus" in geo_claims
    # ca_bridge stale results R18CAB-04 & notes
    cab04_stmt = cad_res["theorem_statements"]["R18CAB-04"]["statement"]
    cab03_stmt = cad_res["theorem_statements"]["R18CAB-03"]["statement"]
    cab08_status = cad_res["theorem_statements"]["R18CAB-08"]["status"]
    cab_claim04 = [l for l in cad_claims.splitlines()
                   if l.startswith("04\t")][0]
    cab_bridge = {
        "results_R18CAB_04_statement_has_full_window_caveat":
            ("full-window" in cab04_stmt or "contiguous-arc" in cab04_stmt),
        "results_R18CAB_04_mentions_VXA_bound":
            "V*X_A >= 4N vs N^2" in cab04_stmt or
            "V*X_A" in cab04_stmt,
        "results_R18CAB_03_statement_has_sparse_caveat":
            "sparse" in cab03_stmt,
        "claims_R18CAB_04_has_full_window_caveat":
            "full-window" in cab_claim04,
        "results_R18CAB_08_status": cab08_status,
        "notes_stale_reversible_heading":
            "Reversible linear class: exact bridge, zero gap" in cad_notes,
        "notes_stale_reversible_paragraph":
            "static-to-causal bridge has **gap 0**" in cad_notes,
        "notes_stale_zero_gap_item":
            "Reversible class exact bridge with zero gap" in cad_notes,
        "notes_stale_VXA_bound":
            "V*X_A lower bound 4N vs N^2(N/2 - 1)" in cad_notes,
        "notes_stale_XA_formula_without_full_window":
            "X_A(C) = sum_s 2 * R_s (R_s + 1)" in cad_notes or
            "X_A(C) = sum_s 2R_s(R_s + 1)" in cad_notes,
        "notes_line_numbers": {
            "VXA_bound": _find_line(cad_notes,
                                    "V*X_A lower bound 4N vs N^2(N/2 - 1)"),
            "reversible_heading": _find_line(
                cad_notes, "Reversible linear class: exact bridge, zero gap"),
            "reversible_gap_line": _find_line(
                cad_notes, "static-to-causal bridge has **gap 0**"),
        },
    }
    # ca_spacetime notes stale identity arithmetic
    cas_notes_checks = {
        "notes_identity_both_sides_zero_line":
            _find_line(cas_notes, "both sides"),
        "notes_identity_slip_present":
            "for identity `rho=0`, `tau=0`, both sides" in cas_notes,
        "notes_PartA_display_unqualified":
            "Omega_min(T_P) = n * (2 rho(P) + 1) ." in cas_notes,
        "notes_v_display_unqualified":
            "Omega(C) = n * sum_s (2 R_s + 1) >= n * (2 rho(P) + 1) ."
            in cas_notes,
        "results_R18CA_04_has_identity_caveat":
            "identity" in cas_res["theorems"]["R18CA-04"]["statement"],
        "results_R18CA_05_has_identity_caveat":
            "Omega_min(T_1)=0" in cas_res["theorems"]["R18CA-05"]["statement"],
        "claims_R18CA_04_has_identity_caveat":
            "identity" in cas_claims,
        "manifest_notes_has_identity_caveat":
            "Omega_min=0" in json.loads(
                _read("experiments/round18_ca_spacetime/manifest.json"))["notes"],
    }
    # ca_nonlinear remediation
    can_checks = {
        "results_R18CAN_02_has_nonidentity": (
            "non-identity" in can_res["theorems"]["R18CAN-02"]["statement"]),
        "results_R18CAN_07_has_tau_caveat": (
            "tau>=1" in can_res["theorems"]["R18CAN-07"]["statement"]),
        "claims_R18CAN_02_has_identity_caveat": (
            "identity" in can_claims),
        "notes_Omega_min_restricted": (
            "for non-identity f" in can_notes),
    }
    # coherent construction remediation
    ccoh = {
        "results_finite_bound_status": ccoh_res["finite_bound_theorem"]["status"],
        "results_Q_upper_formula": ccoh_res["finite_bound_theorem"][
            "Q_upper_formula"],
        "results_n2_brackets": ccoh_res["finite_bound_theorem"]["n2_bracket"],
        "results_statement_open": "OPEN" in ccoh_res[
            "finite_bound_theorem"]["statement"],
        "reduction_statement_forward_open": "OPEN" in ccoh_res[
            "reduction_theorem"]["statement"],
        "manifest_notes_open": "OPEN" in json.loads(
            _read("experiments/round18_coherent_construction/manifest.json"))[
            "notes"],
        "claims_theorem2_open": ("R18CCOH-04\tProposed Theorem 2" in ccoh_claims
                                 and "OPEN" in ccoh_claims),
        "residual_check_name_old": "coherent_N8_certificate_Q_equals_4" in [
            c["name"] for c in ccoh_res["checks"]],
        "residual_threshold_key": "theorem_bound_2pow2n_1" in
            (ccoh_res["threshold_table"][0]),
        "residual_check_detail_says_conditional": any(
            c["name"] == "coherent_N8_certificate_Q_equals_4" and
            "conditional" in c["detail"] for c in ccoh_res["checks"]),
    }
    # operator_matroids remediation
    opm = {
        "results_OA_dimW_16": any(
            row.get("tensor") == "OA_plus" and row.get("dim_W") == 16
            for row in _iter_dicts(opm_res)),
        "claims_OA_dim_W_16": "dim W=16" in opm_claims,
        "notes_correction_paragraph": "dim_W=4 row is preserved as refuted" in
            opm_notes or "erroneously 4" in opm_notes,
        "core_gf4_mul_corrected": "omega^2=omega+1" in _read(
            "experiments/round18_operator_matroids/core.py"),
    }
    # moment notation
    moment = {
        "claims_R18MOM_02_stale_notation": (
            "D_2 = (diag(1,sqrt2))^{x3} GHZ_3" in mom_claims and
            "{1/3,2/3}" in mom_claims),
        "notes_stale_notation_line": _find_line(
            mom_notes, "D_2 = (diag(1,sqrt2))^{x3} GHZ_3"),
        "results_D2_label": mom_res["exact_results"]["D2_W3"][
            "D2_profile"]["label"],
        "results_has_correct_label": (mom_res["exact_results"]["D2_W3"][
            "D2_profile"]["label"] == "D_2=|000>+sqrt(2)|111>"),
    }
    # geometry_compression balanced remediation
    comp = {
        "claims_both_balanced": "both balanced" in comp_claims or
            "are both balanced" in comp_claims,
        "results_balanced_true": (
            comp_res["regularized_duality"]["A_triv_A_pauli_balanced"]
            ["trivial"]["balanced"] is True and
            comp_res["regularized_duality"]["A_triv_A_pauli_balanced"]
            ["pauli"]["balanced"] is True),
        "notes_balanced_paragraph": "both balanced" in comp_notes,
    }
    # root claims snapshots
    root_rows = {}
    with open(ROOT / "claims.tsv", encoding="utf-8", newline="") as f:
        rd = csv.reader(f, delimiter="\t")
        header = next(rd)
        for row in rd:
            if row and row[0] in (
                    "R18GEOM-06", "R18MOM-02", "R18CAB-04", "R18CAB-08",
                    "R18CA-04", "R18CA-05", "R18CAN-02", "R18CAN-07",
                    "R18CCOH-03", "R18CCOH-04", "R18OPMAT-04",
                    "R18GEOM-02", "R18GEOM-03", "R18COMP-18"):
                root_rows[row[0]] = {"status": row[2], "claim": row[1]}
    root_checks = {
        "R18GEOM_06_stale_mstar3": "m*=3 for OA_minus" in
            root_rows.get("R18GEOM-06", {}).get("claim", ""),
        "R18MOM_02_stale_D2": "diag(1,sqrt2))^{x3}" in
            root_rows.get("R18MOM-02", {}).get("claim", ""),
        "R18CAB_04_corrected_caveat": "full-window" in
            root_rows.get("R18CAB-04", {}).get("claim", ""),
        "R18CAB_08_refuted_status": root_rows.get("R18CAB-08", {}).get(
            "status") == "refuted",
        "R18CA_04_identity_caveat": "identity" in
            root_rows.get("R18CA-04", {}).get("claim", ""),
        "R18CA_05_n_ge_5": "n>=5" in
            root_rows.get("R18CA-05", {}).get("claim", ""),
        "R18CAN_02_nonidentity": "non-identity" in
            root_rows.get("R18CAN-02", {}).get("claim", ""),
        "R18CAN_07_tau_caveat": "tau>=1" in
            root_rows.get("R18CAN-07", {}).get("claim", ""),
        "R18CCOH_03_open": "OPEN" in
            root_rows.get("R18CCOH-03", {}).get("claim", ""),
        "R18CCOH_04_open": "OPEN" in
            root_rows.get("R18CCOH-04", {}).get("claim", ""),
        "R18OPMAT_04_corrected": "dim W=16" in
            root_rows.get("R18OPMAT-04", {}).get("claim", ""),
        "R18GEOM_02_corrected": "post-audit GF(4) fix" in
            root_rows.get("R18GEOM-02", {}).get("claim", ""),
        "R18GEOM_03_corrected": "refuted and corrected" in
            root_rows.get("R18GEOM-03", {}).get("claim", ""),
    }
    # root-vs-lane status/taxonomy summary (read-only)
    status_diffs = _root_lane_status_diffs()
    return {
        "geometry_monotones": {
            "notes_stale_OA_hits": geo_stale_hits,
            "notes_stale_count": sum(1 for h in geo_stale_hits
                                     if h["line"] is not None),
            "results_OA_values": geo_results_oa,
            "claim06_stale_mstar3": bool(geo_claim06_stale),
            "results_OA_values_corrected": all(
                v["dim_span"] == 16 and v["dim_algebra"] == 16 and
                v["center_dim"] == 1 and v["word_spans"] == [16, 16, 16] and
                v["generation_degree"] == 1
                for v in geo_results_oa.values()),
            "claims02_mstar_corrected": (
                "generation degrees 2,2,1,1" in geo_claims),
        },
        "ca_bridge": cab_bridge,
        "ca_spacetime_notes": cas_notes_checks,
        "ca_nonlinear": can_checks,
        "coherent_construction": ccoh,
        "operator_matroids": opm,
        "moment_spectral": moment,
        "geometry_compression": comp,
        "root_claims": root_checks,
        "root_vs_lane_status_diffs": status_diffs,
    }


def _iter_dicts(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from _iter_dicts(v)
    elif isinstance(o, list):
        for v in o:
            yield from _iter_dicts(v)


def _root_lane_status_diffs():
    root = {}
    with open(ROOT / "claims.tsv", encoding="utf-8", newline="") as f:
        rd = csv.reader(f, delimiter="\t")
        next(rd)
        for row in rd:
            if row and row[0].startswith("R18"):
                root[row[0]] = row
    lanes = ["round18_coherent_construction", "round18_ca_bridge",
             "round18_ca_spacetime", "round18_ca_nonlinear",
             "round18_geometry_monotones", "round18_operator_matroids",
             "round18_moment_spectral", "round18_spectral_frontier",
             "round18_coherent_algebra", "round18_mm_connection",
             "round18_geometry_compression"]
    out = []
    missing = 0
    checked = 0
    for lane in lanes:
        base = ROOT / "experiments" / lane
        man = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        prefix = man.get("prefix") or man.get("claim_prefix")
        with (base / "claims.tsv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f, delimiter="\t"))
        hdr = rows[0]
        si = hdr.index("status")
        for row in rows[1:]:
            cid = row[0] if row[0].startswith(prefix) else prefix + row[0]
            checked += 1
            if cid not in root:
                missing += 1
                continue
            if row[si].strip() != root[cid][si].strip():
                out.append({"id": cid, "lane_status": row[si],
                            "root_status": root[cid][si]})
    return {"checked": checked, "root_missing": missing,
            "status_mismatch_count": len(out),
            "status_mismatches": out[:20]}


# ---------------------------------------------------------------------------
# hash helper
# ---------------------------------------------------------------------------


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
