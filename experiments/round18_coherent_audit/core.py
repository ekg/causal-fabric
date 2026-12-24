"""Exact-arithmetic core for Round-18 audit lane `round18_coherent_audit`.

Independent audit of the committed lanes `round18_coherent_obstruction`
(prefix R18COBS-) and `round18_coherent_construction` (prefix R18CCOH-), plus
the committed Round-17 claims they cite.  Committed target files are read only
as text/JSON/TSV (never imported or edited).

All arithmetic is exact: Python integers and fractions.Fraction.  There is no
floating point, randomness, wall clock or sibling-lane import.  Every bounded
check has a declared cap and certifies a finite fact only.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# exact rational helpers
# ---------------------------------------------------------------------------

def frac_str(x):
    if not isinstance(x, Fraction):
        x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


def _as_q(M):
    return [[Fraction(x) for x in row] for row in M]


def rref(M):
    A = _as_q(M)
    if not A:
        return A, []
    rows, cols = len(A), len(A[0])
    pivots = []
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(cols)]
        pivots.append(c)
        r += 1
        if r == rows:
            break
    return A, pivots


def rank_q(M):
    if not M:
        return 0
    return len(rref(M)[1])


def in_row_space(M, vec):
    if not M:
        return all(Fraction(x) == 0 for x in vec)
    base = rank_q(M)
    M2 = [list(row) for row in M] + [[Fraction(x) for x in vec]]
    # rank with the extra row
    return rank_q(M2) == base


def mat_mul(A, B):
    return [[sum(A[i][t] * B[t][j] for t in range(len(B)))
             for j in range(len(B[0]))] for i in range(len(A))]


def kron(A, B):
    na, ma = len(A), len(A[0])
    nb, mb = len(B), len(B[0])
    return [[A[i // nb][j // mb] * B[i % nb][j % mb]
             for j in range(ma * mb)] for i in range(na * nb)]


def mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


# ---------------------------------------------------------------------------
# tensor definitions (base n=1, n=2 and group T(G_m))
# ---------------------------------------------------------------------------

def pauli_phase(a, b):
    """(-1)^{a_1 b_2} on two-bit labels a=(a1,a2), b=(b1,b2)."""
    return -1 if (((a >> 1) & 1) and (b & 1)) else 1


def pauli_coef_n(kind, n, A, B):
    if kind == "trivial":
        return 1
    coef = 1
    for j in range(n):
        a = (A >> (2 * j)) & 3
        b = (B >> (2 * j)) & 3
        coef *= pauli_phase(a, b)
    return coef


def tensor4_power(kind, n):
    """Exact sparse dict of T_kind^{tensor n} on labels 0..4^n-1; cap n<=2."""
    if n not in (1, 2):
        raise ValueError("cap: n <= 2")
    N = 4 ** n
    T = {}
    for A in range(N):
        for B in range(N):
            C = A ^ B
            T[(A, B, C, C)] = pauli_coef_n(kind, n, A, B)
    return T


def group_tensor(m, kind="trivial"):
    """T_omega on G = F_2^m, local labels 0..2^m-1 (m <= 4 in this lane)."""
    if m > 4:
        raise ValueError("cap: m <= 4")
    N = 1 << m
    T = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            coef = 1
            if kind == "pauli":
                if m % 2:
                    raise ValueError("pauli needs even m")
                coef = pauli_coef_n("pauli", m // 2, a, b)
            T[(a, b, c, c)] = coef
    return T, N


# ---------------------------------------------------------------------------
# targets, constants, inequalities
# ---------------------------------------------------------------------------

def target_number(n):
    """Least positive integer r with 16^n r^3 > 729^n."""
    rhs = 729 ** n
    L = 16 ** n
    r = 1
    while L * (r ** 3) <= rhs:
        r += 1
    return r


def target_table(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        r = target_number(n)
        L, R = 16 ** n, 729 ** n
        rows.append({
            "n": n,
            "target": r,
            "strict_above": L * (r ** 3) > R,
            "previous_not_above": (r == 1) or (L * ((r - 1) ** 3) <= R),
            "pauli_contraction_upper_3_4n_1": 3 * (4 ** (n - 1)),
            "trivial_flattening_upper_4n": 4 ** n,
            "pauli_upper_below_target": 3 * (4 ** (n - 1)) < r,
            "trivial_upper_strictly_above_target": 4 ** n > r,
            "trivial_upper_equals_target": 4 ** n == r,
        })
    return rows


def c_checks():
    """Exact integer checks for c = (729/16)^{1/3}."""
    return {
        "c_cubed_num": 729,
        "c_cubed_den": 16,
        "c_gt_3": 729 > 16 * 27,
        "c_lt_4": 729 < 16 * 64,
        "c_gt_3571_over_1000": 16 * (3571 ** 3) < 729 * (1000 ** 3),
        "c_lt_3572_over_1000": 729 * (1000 ** 3) < 16 * (3572 ** 3),
        "c_squared_gt_6_cubed_form": 729 ** 2 > 216 * 16 ** 2,
        "c_squared_gt_6": 729 ** 2 > 6 * 16 ** 2,
    }


def pauli_upper_vs_c_n(nmax=12):
    """Exact check 3*4^{n-1} > c^n for n=3..nmax (cubed integer form)."""
    rows = []
    for n in range(3, nmax + 1):
        lhs = 27 * (1024 ** n)
        rhs = 64 * (729 ** n)
        rows.append({"n": n, "lhs_27_1024n": lhs, "rhs_64_729n": rhs,
                     "holds": lhs > rhs})
    return {
        "rows": rows,
        "ratio_1024_over_729_gt_1": 1024 > 729,
        "conclusion": (
            "27*1024^n > 64*729^n holds at n=3 and grows with n because "
            "1024/729 > 1; hence 3*4^{n-1} > c^n for every n>=3"
        ),
    }


# ---------------------------------------------------------------------------
# KMZ20 arithmetic and contraction certificates
# ---------------------------------------------------------------------------

def kmz20_arithmetic(nmax=12):
    rows = []
    for n in range(1, nmax + 1):
        m = 2 ** n
        m2 = m * m
        formula = m2 - (m2 // 4)          # m^2 - floor(m^2/4)
        ceil_3m2_4 = (3 * m2 + 3) // 4
        three_4n_1 = 3 * (4 ** (n - 1))
        rows.append({
            "n": n,
            "m": m,
            "m_squared": m2,
            "formula_m2_minus_floor_m2_over_4": formula,
            "ceil_3m2_over_4": ceil_3m2_4,
            "three_times_4_pow_n_minus_1": three_4n_1,
            "all_equal": formula == ceil_3m2_4 == three_4n_1,
            "m_squared_even": m2 % 2 == 0,
        })
    return {
        "rows": rows,
        "n2_upper": rows[1]["formula_m2_minus_floor_m2_over_4"],
        "n2_target": 13,
        "n2_strict_12_lt_13": rows[1]["formula_m2_minus_floor_m2_over_4"] < 13,
    }


def hadamard4():
    return [[1 if (bin(u & a).count("1") % 2 == 0) else -1 for a in range(4)]
            for u in range(4)]


def trivial_structure_tensor_fourier():
    """Exact certificate H_4^{x3} S_trivial = N^2 <N>_3 at n=1 (N=4)."""
    N = 4
    H = hadamard4()
    out = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            for u in range(N):
                for v in range(N):
                    for w in range(N):
                        val = H[u][a] * H[v][b] * H[w][c]
                        if val:
                            out[(u, v, w)] = out.get((u, v, w), 0) + val
    nz = {k: v for k, v in out.items() if v != 0}
    diag_support = all(k[0] == k[1] == k[2] for k in nz)
    return {
        "N": N,
        "N_squared": N * N,
        "nonzero_count": len(nz),
        "support_diagonal": diag_support,
        "all_coefficients_N_squared": all(v == N * N for v in nz.values()),
        "support_equals_unit3_support": set(nz) == {(w, w, w) for w in range(N)},
        "constants": {str(k): v for k, v in sorted(nz.items())},
    }


def _pauli_basis():
    I = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    XZ = mat_mul(X, Z)
    return [I, X, Z, XZ]


def _mat2(A, B):
    return mat_mul(A, B)


def _diag2(c, A):
    return [[c * x for x in row] for row in A]


def pauli_structure_tensor_certificate():
    """Exact GL^3-equivalence S_pauli ~ M_2 in the Pauli basis at n=1.

    * E_a E_b = omega(a,b) E_{a+b} for all 16 pairs.
    * Tr(E_a E_b E_c) = 2 * omega(a,b) * delta_{c,a+b} for all 64 triples,
      i.e. the trilinear evaluation of S_pauli equals (1/2) Tr(XYZ), which is
      the matrix-multiplication trilinear form on M_2(C).
    * {E_a} is a basis of M_2 (flattening rank 4).
    """
    E = _pauli_basis()
    products_ok = True
    for a in range(4):
        for b in range(4):
            lhs = _mat2(E[a], E[b])
            rhs = _diag2(pauli_phase(a, b), E[a ^ b])
            if lhs != rhs:
                products_ok = False
    trace_ok = True
    for a in range(4):
        for b in range(4):
            for c in range(4):
                prod = _mat2(_mat2(E[a], E[b]), E[c])
                tr = prod[0][0] + prod[1][1]
                d = a ^ b
                want = (2 * pauli_phase(a, b) * pauli_phase(d, d)
                        if c == d else 0)
                if tr != want:
                    trace_ok = False
    basis_rank = rank_q([[x for row in M for x in row] for M in E])
    # trace Gram matrix Tr(E_a E_b) is diagonal with entries 2*omega(a,a)
    gram = []
    gram_off_zero = True
    for a in range(4):
        row = []
        for b in range(4):
            P = _mat2(E[a], E[b])
            tr = P[0][0] + P[1][1]
            row.append(tr)
            if a != b and tr != 0:
                gram_off_zero = False
        gram.append(row)
    gram_diag = [gram[i][i] for i in range(4)]
    gram_diag_ok = gram_diag == [2 * pauli_phase(a, a) for a in range(4)]
    return {
        "products_all_16_exact": products_ok,
        "trace_identity_all_64_exact": trace_ok,
        "trace_identity_formula": (
            "Tr(E_a E_b E_c) = 2 omega(a,b) omega(a+b,a+b) delta_{c,a+b}; "
            "equivalently with Z'=sum_c z_c omega(c,c) E_c (invertible "
            "diagonal +-1 change), S_pauli(x,y,z) = (1/2) Tr(X Y Z') for "
            "X=sum x_a E_a, Y=sum y_b E_b"
        ),
        "trace_gram_off_diagonal_zero": gram_off_zero,
        "trace_gram_diagonal": gram_diag,
        "trace_gram_diagonal_formula": gram_diag_ok,
        "basis_rank": basis_rank,
        "trace_form_relation": (
            "The Pauli basis is a basis of M_2 with E_a E_b = omega(a,b) "
            "E_{a+b}; its structure tensor equals M_2's structure tensor up "
            "to invertible maps on all three parties (trace form plus the "
            "diagonal omega(c,c) change on the third party), so S_pauli is "
            "GL^3-equivalent to the M_2 matrix-multiplication tensor"
        ),
    }


def pauli_structure_n2_certificate():
    """Exact n=2: the 16 Kronecker Pauli matrices obey the chi_2 cocycle."""
    E = _pauli_basis()
    M = [kron(E[A & 3], E[(A >> 2) & 3]) for A in range(16)]
    prod_ok = True
    for A in range(16):
        for B in range(16):
            lhs = mat_mul(M[A], M[B])
            ph = pauli_coef_n("pauli", 2, A, B)
            rhs = [[ph * x for x in row] for row in M[A ^ B]]
            if lhs != rhs:
                prod_ok = False
    rank = rank_q([[x for row in MX for x in row] for MX in M])
    # trace orthogonality Tr(M_A M_B) = 4 delta_{AB}
    trace_ok = True
    for A in range(16):
        for B in range(16):
            P = mat_mul(M[A], M[B])
            tr = sum(P[i][i] for i in range(4))
            want = 4 if A == B else 0
            if tr != want:
                trace_ok = False
    return {
        "products_all_256_exact": prod_ok,
        "trace_orthogonality_all_256_exact": trace_ok,
        "basis_rank": rank,
        "algebra_dimension": 16,
        "conclusion": (
            "C^{chi_2}[F_2^4] = M_4(C) with trace-orthogonal basis M_A; "
            "structure tensor is GL^3-equivalent to M_4 (n=2)"
        ),
    }


# ---------------------------------------------------------------------------
# cut profiles, marginals, partial transpose, Fourier support, boxes
# ---------------------------------------------------------------------------

CANONICAL_MASKS = [1, 3, 5, 7, 9, 11, 13]


def _flattening_rank(T, mask):
    left = [i for i in range(4) if (mask >> i) & 1]
    right = [i for i in range(4) if not ((mask >> i) & 1)]
    li, ri, entries = {}, {}, {}
    for key, val in T.items():
        if val == 0:
            continue
        lk = tuple(key[i] for i in left)
        rk = tuple(key[i] for i in right)
        li.setdefault(lk, len(li))
        ri.setdefault(rk, len(ri))
        entries[(li[lk], ri[rk])] = entries.get((li[lk], ri[rk]), 0) + val
    M = [[entries.get((i, j), 0) for j in range(len(ri))]
         for i in range(len(li))]
    return rank_q(M)


def cut_profile(kind):
    T = tensor4_power(kind, 1)
    ranks = {str(m): _flattening_rank(T, m) for m in range(1, 15)}
    canonical = [ranks[str(m)] for m in CANONICAL_MASKS]
    return {
        "all_mask_ranks": ranks,
        "canonical_masks": CANONICAL_MASKS,
        "canonical_ranks": canonical,
        "min_rank": min(canonical),
        "max_rank": max(canonical),
    }


def singleton_marginals(kind):
    T = tensor4_power(kind, 1)
    out = {}
    for party in range(4):
        others = [i for i in range(4) if i != party]
        labels = sorted({key[party] for key in T})
        idx = {x: i for i, x in enumerate(labels)}
        n = len(labels)
        R = [[0] * n for _ in range(n)]
        grouped = {}
        for key, val in T.items():
            yk = tuple(key[i] for i in others)
            grouped.setdefault(yk, []).append((key[party], val))
        for yk, items in grouped.items():
            for x1, v1 in items:
                for x2, v2 in items:
                    R[idx[x1]][idx[x2]] += v1 * v2
        diag = [R[i][i] for i in range(n)]
        off = sum(abs(R[i][j]) for i in range(n) for j in range(n) if i != j)
        out[str(party)] = {
            "size": n,
            "diagonal": diag,
            "off_abs_sum": off,
            "is_4I": (n == 4 and all(x == 4 for x in diag) and off == 0),
        }
    return out


def partial_transpose_ranks(kind):
    T = tensor4_power(kind, 1)
    rho = {}
    for k1, v1 in T.items():
        for k2, v2 in T.items():
            if k1[2] == k2[2] and k1[3] == k2[3]:
                i = (k1[0], k1[1])
                j = (k2[0], k2[1])
                rho[(i, j)] = rho.get((i, j), 0) + v1 * v2
    labels = sorted({x for pair in rho for x in pair})
    idx = {x: i for i, x in enumerate(labels)}
    n = len(labels)
    R = [[0] * n for _ in range(n)]
    for (i, j), v in rho.items():
        R[idx[i]][idx[j]] = v
    PT = [[0] * n for _ in range(n)]
    for (i, j), v in rho.items():
        (a, b), (a2, b2) = i, j
        PT[idx[(a2, b)]][idx[(a, b2)]] = v
    return {"label_count": n, "rho_rank": rank_q(R),
            "partial_transpose_rank": rank_q(PT)}


def fourier_support_base(kind):
    T = tensor4_power(kind, 1)
    H = hadamard4()
    out = {}
    for (a, b, c, d), coef in T.items():
        for u in range(4):
            for v in range(4):
                for w in range(4):
                    for x in range(4):
                        val = coef * H[u][a] * H[v][b] * H[w][c] * H[x][d]
                        if val:
                            out[(u, v, w, x)] = out.get((u, v, w, x), 0) + val
    nz = {k: v for k, v in out.items() if v != 0}
    dist = {}
    for v in nz.values():
        dist[str(v)] = dist.get(str(v), 0) + 1
    return {
        "support_size": len(nz),
        "coefficient_distribution": dist,
        "projection_sizes": [len({k[i] for k in nz}) for i in range(4)],
    }


def box_terms(kind, n, subsets):
    T = tensor4_power(kind, n)
    A, B, C, D = [set(s) for s in subsets]
    terms = []
    for key, val in sorted(T.items()):
        if key[0] in A and key[1] in B and key[2] in C and key[3] in D:
            terms.append((key, val))
    proj = [len({k[i] for k, _ in terms}) for i in range(4)]
    r = len(terms)
    matching = (r > 0 and all(p == r for p in proj)
                and all(v != 0 for _, v in terms))
    # order by last-party label
    terms_sorted = sorted(terms, key=lambda kv: (kv[0][3], kv[0]))
    return {
        "subsets": [sorted(s) for s in subsets],
        "r": r,
        "terms": [[list(k), v] for k, v in terms_sorted],
        "projection_sizes": proj,
        "matching": matching,
        "coefficients": [v for _, v in terms_sorted],
    }


def n1_box_max_exhaustive(kind):
    """Exhaustive coordinate-box matching maximum at n=1 (15^4 = 50625 boxes)."""
    T = tensor4_power(kind, 1)
    items = [(k, v) for k, v in T.items() if v != 0]
    best = 0
    best_boxes = 0
    checked = 0
    for am in range(1, 16):
        for bm in range(1, 16):
            for cm in range(1, 16):
                for dm in range(1, 16):
                    checked += 1
                    terms = [k for k, _ in items
                             if ((am >> k[0]) & 1) and ((bm >> k[1]) & 1)
                             and ((cm >> k[2]) & 1) and ((dm >> k[3]) & 1)]
                    r = len(terms)
                    if r == 0:
                        continue
                    ok = True
                    for party in range(4):
                        if len({k[party] for k in terms}) != r:
                            ok = False
                            break
                    if ok:
                        if r > best:
                            best = r
                            best_boxes = 1
                        elif r == best:
                            best_boxes += 1
    return {
        "kind": kind,
        "boxes_checked": checked,
        "cap": 15 ** 4,
        "max_matching_size": best,
        "count_optimal_boxes": best_boxes,
    }


# ---------------------------------------------------------------------------
# Theorem-1 converse certificate and the counterexample to its proof lemma
# ---------------------------------------------------------------------------

def reduction_converse_certificate(kind, n, subsets):
    """Verify both P M_j Q^T = E_jj and (x_i A_i) T = <r>_4 for a box."""
    b = box_terms(kind, n, subsets)
    if not b["matching"]:
        return {"verified": False, "reason": "box not a matching"}
    r = b["r"]
    N = 4 ** n
    terms = [([int(x) for x in k], v) for k, v in b["terms"]]
    # singleton classes C_j = {c_j}, lambda_j = 1/coefficient_j
    P = [[Fraction(0)] * N for _ in range(r)]
    Q = [[Fraction(0)] * N for _ in range(r)]
    for j, (k, v) in enumerate(terms):
        P[j][k[0]] = Fraction(1)
        Q[j][k[1]] = Fraction(1)
    lam = [Fraction(1, v) for (k, v) in terms]
    class_c = [k[2] for k, v in terms]
    # P M_j Q^T = E_jj
    pmpq_ok = True
    for j in range(r):
        cj = class_c[j]
        for i in range(r):
            for ip in range(r):
                ai, bip = terms[i][0][0], terms[ip][0][1]
                val = Fraction(0)
                if (ai ^ bip) == cj:
                    val = lam[j] * pauli_coef_n(kind, n, ai, bip)
                want = Fraction(1) if (i == j and ip == j) else Fraction(0)
                if val != want:
                    pmpq_ok = False
    # A_i maps (r x N)
    A1, A2 = P, Q
    A3 = [[Fraction(0)] * N for _ in range(r)]
    A4 = [[Fraction(0)] * N for _ in range(r)]
    for j in range(r):
        cj = class_c[j]
        A3[j][cj] = lam[j]
        A4[j][cj] = Fraction(1)
    # exact forward evaluation grouped by output c = a ^ b
    out = {}
    by_c = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            by_c.setdefault(c, []).append((a, b, pauli_coef_n(kind, n, a, b)))
    for c, items in by_c.items():
        Tc = [[sum(w * A1[i][a] * A2[j][b] for a, b, w in items)
               for j in range(r)] for i in range(r)]
        u3 = [A3[k][c] for k in range(r)]
        u4 = [A4[l][c] for l in range(r)]
        for i in range(r):
            for j in range(r):
                if Tc[i][j] == 0:
                    continue
                for k in range(r):
                    if u3[k] == 0:
                        continue
                    for l in range(r):
                        if u4[l] == 0:
                            continue
                        key = (i, j, k, l)
                        out[key] = out.get(key, Fraction(0)) + Tc[i][j] * u3[k] * u4[l]
    nz = {k: v for k, v in out.items() if v != 0}
    expected = {(j, j, j, j): Fraction(1) for j in range(r)}
    rows_indep = rank_q(P) == r and rank_q(Q) == r
    return {
        "verified": bool(pmpq_ok and rows_indep and nz == expected),
        "r": r,
        "N": N,
        "classes": [[c] for c in class_c],
        "lambdas": [frac_str(x) for x in lam],
        "P_Mj_QT_equals_Ejj": pmpq_ok,
        "P_Q_full_row_rank": rows_indep,
        "contraction_equals_unit4": nz == expected,
        "nonzero_output_keys": [[list(k), frac_str(v)] for k, v in sorted(nz.items())],
    }


def theorem1_proof_lemma_counterexample():
    """Exact counterexample to the claim span{u_c} = D_r in Theorem 1 step 1.

    Mat_2 x Mat_2 identity sum_c T_c (x) u_c = sum_j E_jj (x) E_jj with
    T_1=E_11, T_2=E_22, T_3=E_11 and rank<=1 matrices
    u_1=E_11+E_12, u_2=E_22, u_3=-E_12.  Then dim span{u_c}=3 > 2=dim D_2
    and u_1 is not diagonal, so the claimed span/diagonalisation step fails.
    """
    E11 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(0)]]
    E22 = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(1)]]
    E12 = [[Fraction(0), Fraction(1)], [Fraction(0), Fraction(0)]]
    T_list = [E11, E22, E11]
    u_1 = mat_add(E11, E12)
    u_2 = E22
    u_3 = [[Fraction(0), Fraction(-1)], [Fraction(0), Fraction(0)]]
    u_list = [u_1, u_2, u_3]
    lhs = [[Fraction(0)] * 4 for _ in range(4)]
    for T_c, u_c in zip(T_list, u_list):
        lhs = mat_add(lhs, kron(T_c, u_c))
    rhs = mat_add(kron(E11, E11), kron(E22, E22))
    ranks = [rank_q(u) for u in u_list]
    span_vectors = [[x for row in u for x in row] for u in u_list]
    span_dim = rank_q(span_vectors)
    D2 = [E11, E22]  # basis of the diagonal 2-dimensional space
    dim_D2 = rank_q([[x for row in u for x in row] for u in D2])
    return {
        "identity_sum_Tc_outer_uc_equals_sum_Ejj_outer_Ejj": lhs == rhs,
        "ranks_of_uc": ranks,
        "all_uc_rank_le_1": all(r <= 1 for r in ranks),
        "span_dim": span_dim,
        "dim_D_r": dim_D2,
        "span_equals_D_r": span_dim == dim_D2,
        "u_1_is_diagonal": u_1[0][1] == 0 and u_1[1][0] == 0,
        "E12_in_span": in_row_space(span_vectors, [x for row in E12 for x in row]),
        "E12_in_D_r": in_row_space([[x for row in u for x in row] for u in D2],
                                   [x for row in E12 for x in row]),
        "scope_note": (
            "This is an abstract Mat_2 x Mat_2 counterexample (3 rank-one "
            "matrices, index set of size 3), not an instance of T_omega on an "
            "even group; it refutes the proof lemma, not the Theorem 1/2 "
            "statements in the T_omega setting."
        ),
    }


# ---------------------------------------------------------------------------
# N=8 coherent certificate (independent recomputation)
# ---------------------------------------------------------------------------

def chi3(p, a):
    return -1 if bin(p & a).count("1") % 2 else 1


def n8_certificate_independent():
    N = 8
    p = [3, 5, 6, 7]
    pairs = [(0, 4), (1, 3), (6, 7), (2, 5)]
    lam = {0: Fraction(1, 16), 4: Fraction(1, 16),
           1: Fraction(-1, 16), 3: Fraction(-1, 16),
           6: Fraction(1, 16), 7: Fraction(1, 16),
           2: Fraction(-1, 16), 5: Fraction(1, 16)}
    P = [[Fraction(chi3(pj, a)) for a in range(N)] for pj in p]
    A3 = [[Fraction(0)] * N for _ in range(4)]
    A4 = [[Fraction(0)] * N for _ in range(4)]
    for j, (c1, c2) in enumerate(pairs):
        A3[j][c1] = lam[c1]
        A3[j][c2] = lam[c2]
        A4[j][c1] = Fraction(1)
        A4[j][c2] = Fraction(1)
    # grouped evaluation on T(G_3) (trivial cocycle)
    T, _ = group_tensor(3, "trivial")
    by_c = {}
    for (a, b, c, d), val in T.items():
        by_c.setdefault(c, []).append((a, b, val))
    out = {}
    for c, items in by_c.items():
        Tc = [[sum(w * P[i][a] * P[j][b] for a, b, w in items)
               for j in range(4)] for i in range(4)]
        for i in range(4):
            for j in range(4):
                if Tc[i][j] == 0:
                    continue
                for k in range(4):
                    if A3[k][c] == 0:
                        continue
                    for l in range(4):
                        if A4[l][c] == 0:
                            continue
                        key = (i, j, k, l)
                        out[key] = out.get(key, Fraction(0)) + Tc[i][j] * A3[k][c] * A4[l][c]
    nz = {k: v for k, v in out.items() if v != 0}
    expected = {(j, j, j, j): Fraction(1) for j in range(4)}
    classes_disjoint = len({c for pair in pairs for c in pair}) == 8
    return {
        "N": N,
        "r": 4,
        "classes": [list(x) for x in pairs],
        "classes_disjoint_cover_G": classes_disjoint,
        "lambda_nonzero_on_all_G": all(lam.get(c, 0) != 0 for c in range(N)),
        "contraction_equals_unit4": nz == expected,
        "nonzero_output_keys": [[list(k), frac_str(v)] for k, v in sorted(nz.items())],
        "note": (
            "This certifies the exact lower bound <4>_4 <= T(G_3). The upper "
            "bound Q(T(G_3)) <= 4 needs an upper-bound theorem (the construction "
            "lane uses Theorem 2, whose proof has a gap); the unconditional "
            "contraction upper bound is Q(T(G_3)) <= Q_3(<8>_3) = 8."
        ),
    }


# ---------------------------------------------------------------------------
# tensor-product lemma and identities
# ---------------------------------------------------------------------------

def tensor_product_identity_check(a, b, kind="trivial"):
    """Exact check T(G_a)^{x} T(G_b) = T(G_{a+b}) under block labels."""
    if a + b > 4:
        raise ValueError("cap: a+b <= 4")
    Ta, Na = group_tensor(a, kind)
    Tb, Nb = group_tensor(b, kind)
    if kind == "pauli" and (a % 2 or b % 2):
        raise ValueError("pauli blocks need even m")
    prod = {}
    for k1, v1 in Ta.items():
        for k2, v2 in Tb.items():
            key = tuple(k1[i] + Na * k2[i] for i in range(4))
            prod[key] = prod.get(key, Fraction(0)) + v1 * v2
    prod = {k: v for k, v in prod.items() if v != 0}
    Tc, Nc = group_tensor(a + b, kind)
    return {
        "a": a, "b": b, "kind": kind,
        "local_dims": [Na, Nb, Nc],
        "support_sizes": [len(Ta), len(Tb), len(Tc)],
        "product_support_size": len(prod),
        "equals_T_G_ab": prod == {k: Fraction(v) for k, v in Tc.items()},
    }


def unit_tensor_product_check(r=2, s=3):
    """<r>_4 (x) <s>_4 = <rs>_4 under Kronecker labels (exact count check)."""
    labels = [(i, j) for i in range(r) for j in range(s)]
    distinct = len(set(labels)) == r * s
    return {
        "r": r, "s": s, "terms": len(labels), "distinct": distinct,
        "identity_holds": distinct and len(labels) == r * s,
    }


# ---------------------------------------------------------------------------
# non-tightness linear checks (CVZ Definition 4.1)
# ---------------------------------------------------------------------------

def tightness_linear_check(m):
    N = 1 << m
    nvar = 4 * N
    rows = []
    for a in range(N):
        for b in range(N):
            c = a ^ b
            row = [Fraction(0)] * nvar
            row[0 * N + a] += 1
            row[1 * N + b] += 1
            row[2 * N + c] += 1
            row[3 * N + c] += 1
            rows.append(row)
    rank = rank_q(rows)
    dim = nvar - rank
    forced = []
    for i in range(4):
        for a in range(N):
            for a2 in range(a + 1, N):
                vec = [Fraction(0)] * nvar
                vec[i * N + a] = Fraction(1)
                vec[i * N + a2] = Fraction(-1)
                if in_row_space(rows, vec):
                    forced.append([i, a, a2])
    return {
        "m": m, "N": N,
        "unknowns": nvar, "equations": len(rows),
        "rank": rank, "nullity": dim,
        "forced_equality_count": len(forced),
        "forced_equalities_sample": forced[:8],
        "no_injective_solution": len(forced) > 0,
    }


# ---------------------------------------------------------------------------
# geometric rank arithmetic
# ---------------------------------------------------------------------------

def gr_trivial_n1_certificate():
    N = 4
    rows = []
    for mask in range(16):
        S = [c for c in range(N) if (mask >> c) & 1]
        M = [[1 if bin(c & u).count("1") % 2 == 0 else -1 for u in range(N)]
             for c in S]
        rk = rank_q(M) if S else 0
        dim_VS = N - rk
        d_S = N + dim_VS
        rows.append({
            "mask": mask, "S": S, "constraint_rank": rk,
            "dim_VS": dim_VS, "d_S": d_S,
            "component_dim": len(S) + d_S,
        })
    ambient = 3 * N
    max_dim = max(r["component_dim"] for r in rows)
    return {"N": N, "ambient_dim": ambient, "max_component_dim": max_dim,
            "geometric_rank": ambient - max_dim, "rows": rows}


def gr_pauli_n1_certificate():
    m = 2
    rows = []
    for r in range(m + 1):
        rows.append({"r": r, "component_dim": 2 * (m ** 2) + r * m - r * r})
    ambient = 3 * (m ** 2)
    max_dim = max(x["component_dim"] for x in rows)
    return {
        "m": m, "ambient_dim": ambient, "rows": rows,
        "max_component_dim": max_dim, "geometric_rank": ambient - max_dim,
        "formula_3m2_over_4": 3 * (m ** 2) // 4,
    }


def gr_values(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        m = 2 ** n
        rows.append({
            "n": n, "m": m, "local_dim": 4 ** n,
            "trivial_gr": 4 ** n,
            "pauli_gr": 3 * (m ** 2) // 4,
            "pauli_3_times_4n_1": 3 * (4 ** (n - 1)),
            "pauli_match": 3 * (m ** 2) // 4 == 3 * (4 ** (n - 1)),
        })
    return rows


# ---------------------------------------------------------------------------
# class-K value report and qualification of the obstruction claim
# ---------------------------------------------------------------------------

def class_k_report(nmax=8):
    profiles = {}
    for kind in ("trivial", "pauli"):
        profiles[kind] = cut_profile(kind)
    masks_16 = [m for m in range(1, 15)
                if profiles["trivial"]["all_mask_ranks"][str(m)] == 16]
    masks_4 = [m for m in range(1, 15)
               if profiles["trivial"]["all_mask_ranks"][str(m)] == 4]
    targets = {n: target_number(n) for n in range(1, nmax + 1)}
    strict_4n_gt_target = {str(n): (4 ** n > targets[n])
                           for n in range(1, nmax + 1)}
    equal_at_n1 = (4 ** 1 == targets[1])
    return {
        "cut_ranks_trivial": profiles["trivial"]["all_mask_ranks"],
        "cut_ranks_pauli": profiles["pauli"]["all_mask_ranks"],
        "masks_rank_16": masks_16,
        "masks_rank_4": masks_4,
        "gauge_points_n1": [profiles["trivial"]["all_mask_ranks"][str(m)]
                            for m in (1, 2, 4, 8)],
        "singleton_quantum_functional_value": "4^n (balanced marginals rho=N I_N)",
        "support_functional_singleton_value": "4^n (projection size >= flattening rank 4^n)",
        "min_class_K_value": "4^n",
        "four_pow_n_strictly_gt_target": strict_4n_gt_target,
        "four_pow_1_equals_target_1": equal_at_n1,
        "claim_R18COBS_06_qualification": (
            "All four gauge points, all singleton quantum functionals and all "
            "singleton-theta support functionals equal 4^n. Bipartition "
            "flattening ranks equal 4^n for the singleton cuts and the "
            "{01}|{23} type, but equal 16^n for masks 5,6,9,10 (the "
            "{02}|{13} and {03}|{12} partitions). Hence the blanket claim that "
            "all bipartition flattening spectral points evaluate to 4^n is "
            "inaccurate; the minimum over class K is still 4^n. Also 4^n > "
            "target_n holds strictly only for n>=2 and is an equality at n=1 "
            "(4 = target_1), so '4^n > target_n for all n' is inaccurate at "
            "n=1, although class-K points still cannot obstruct any target "
            "(obstruction requires f(T^{x n}) < target_n)."
        ),
    }


# ---------------------------------------------------------------------------
# read-only snapshot of committed targets
# ---------------------------------------------------------------------------

TARGET_FILES = [
    "experiments/round18_coherent_obstruction/claims.tsv",
    "experiments/round18_coherent_obstruction/core.py",
    "experiments/round18_coherent_obstruction/sections.py",
    "experiments/round18_coherent_obstruction/notes.md",
    "experiments/round18_coherent_obstruction/data/results.json",
    "experiments/round18_coherent_obstruction/manifest.json",
    "experiments/round18_coherent_construction/claims.tsv",
    "experiments/round18_coherent_construction/core.py",
    "experiments/round18_coherent_construction/sections.py",
    "experiments/round18_coherent_construction/notes.md",
    "experiments/round18_coherent_construction/data/results.json",
    "experiments/round18_coherent_construction/manifest.json",
    "experiments/round17_k4_subrank/claims.tsv",
    "experiments/round17_k4_subrank/notes.md",
    "experiments/round17_tcsf/claims.tsv",
    "experiments/round17_pauli/claims.tsv",
    "tests/test_round18_coherent_obstruction.py",
    "tests/test_round18_coherent_construction.py",
]


def snapshot_targets():
    out = {}
    for rel in TARGET_FILES:
        p = ROOT / rel
        if not p.exists():
            out[rel] = {"exists": False}
            continue
        raw = p.read_bytes()
        out[rel] = {
            "exists": True,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    return out


def parse_claims_status(rel):
    """Read a committed claims.tsv as text and return {id: status}."""
    p = ROOT / rel
    if not p.exists():
        return {}
    lines = p.read_text().splitlines()
    if not lines:
        return {}
    header = lines[0].split("\t")
    try:
        i_id = header.index("id")
        i_st = header.index("status")
    except ValueError:
        return {}
    out = {}
    for line in lines[1:]:
        cells = line.split("\t")
        if len(cells) > max(i_id, i_st):
            out[cells[i_id].strip()] = cells[i_st].strip()
    return out


def sibling_claim_status_snapshot():
    obs = parse_claims_status("experiments/round18_coherent_obstruction/claims.tsv")
    con = parse_claims_status("experiments/round18_coherent_construction/claims.tsv")
    k4 = parse_claims_status("experiments/round17_k4_subrank/claims.tsv")
    keys_obs = ["R18COBS-03", "R18COBS-04", "R18COBS-06", "R18COBS-12", "R18COBS-13"]
    keys_con = ["R18CCOH-03", "R18CCOH-04", "R18CCOH-05", "R18CCOH-06", "R18CCOH-09"]
    keys_k4 = ["08"]
    return {
        "R18COBS": {k: obs.get(k) for k in keys_obs},
        "R18CCOH": {k: con.get(k) for k in keys_con},
        "R17K4": {k: k4.get(k) for k in keys_k4},
    }
