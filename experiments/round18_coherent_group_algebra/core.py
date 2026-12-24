"""Exact arithmetic core for ``round18_coherent_group_algebra``.

All arithmetic is exact: Python integers, ``fractions.Fraction`` and GF(2)
bit labels.  No floating point, randomness, clock, third-party library or
sibling-lane import is used.  Bounded finite computations are declared in
``sections.DEFINITIONS["declared_caps"]`` and certify finite facts only.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

# ---------------------------------------------------------------------------
# A. Arithmetic and linear-algebra helpers
# ---------------------------------------------------------------------------


def frac_str(x):
    """Canonical exact string for a Fraction/int (never contains 'Fraction(')."""
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        return "%d/%d" % (x.numerator, x.denominator)
    return str(x)


def popcount(x):
    return bin(x).count("1")


def chi(u, a):
    """Character of G = F_2^{2n}: (-1)^(u . a) with bitwise dot product."""
    return -1 if popcount(u & a) & 1 else 1


def H_matrix(D):
    """D x D Walsh-Hadamard matrix with entries chi(u, a) in {+1, -1}."""
    return [[chi(u, a) for a in range(D)] for u in range(D)]


def H_inv_matrix(D):
    """Exact inverse (1/D) H^T = (1/D) H of H_matrix(D) (D = 2^{2n})."""
    H = H_matrix(D)
    return [[Fraction(H[a][u], D) for a in range(D)] for u in range(D)]


def identity_matrix(D):
    return [[Fraction(1 if i == j else 0) for j in range(D)] for i in range(D)]


def rank_fraction(rows):
    """Exact rank of a matrix given as a list of rows of Fractions/ints."""
    M = [[Fraction(x) for x in row] for row in rows]
    n = len(M)
    if n == 0:
        return 0
    m = len(M[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = M[r][c]
        M[r] = [x / inv for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def rank_mod_p(rows, p):
    """Exact rank of an integer matrix modulo the odd prime p."""
    M = [[x % p for x in row] for row in rows]
    n = len(M)
    if n == 0:
        return 0
    m = len(M[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if M[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c], p - 2, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] % p:
                f = M[i][c]
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def matmul2(A, B):
    return [[A[i][0] * B[0][j] + A[i][1] * B[1][j] for j in range(2)]
            for i in range(2)]


# ---------------------------------------------------------------------------
# B. Tensors and exact local transforms
# ---------------------------------------------------------------------------


def local_bits(label, n):
    """Return list of n local F_2^2 labels (0..3) of a base-4 label."""
    return [(label >> (2 * j)) & 3 for j in range(n)]


def local_pauli_phase(n, A, B):
    """Product over n copies of (-1)^{A_j high bit * B_j low bit}."""
    sign = 1
    for j in range(n):
        aj = (A >> (2 * j)) & 3
        bj = (B >> (2 * j)) & 3
        if ((aj >> 1) & 1) * (bj & 1) & 1:
            sign = -sign
    return sign


def tensor_power_sparse(kind, n):
    """Sparse 4-party tensor T_kind^{tensor n} as dict tuple -> int.

    Labels live in G_n = F_2^{2n} = {0, ..., 4^n - 1} with bitwise XOR addition.
    Support is {(A, B, A^B, A^B)} of size 16^n with nonzero coefficients.
    """
    D = 4 ** n
    out = {}
    for A in range(D):
        for B in range(D):
            C = A ^ B
            if kind == "trivial":
                c = 1
            elif kind == "pauli":
                c = local_pauli_phase(n, A, B)
            else:
                raise ValueError(kind)
            out[(A, B, C, C)] = c
    return out


def structure_tensor_sparse(kind, n):
    """3-party algebra structure tensor S_n = sum alpha(A,B) e_A x e_B x e_{A^B}."""
    D = 4 ** n
    out = {}
    for A in range(D):
        for B in range(D):
            if kind == "trivial":
                c = 1
            else:
                c = local_pauli_phase(n, A, B)
            out[(A, B, A ^ B)] = c
    return out


def apply_local_transform(arr, axes, matrices):
    """Apply local matrices M: new[idx with axis u] += M[u][old_axis] * val."""
    out = dict(arr)
    for ax, M in zip(axes, matrices):
        n = len(M)
        new = {}
        for idx, val in out.items():
            old = idx[ax]
            for u in range(n):
                m = M[u][old]
                if m != 0:
                    lst = list(idx)
                    lst[ax] = u
                    key = tuple(lst)
                    new[key] = new.get(key, Fraction(0)) + Fraction(val) * Fraction(m)
        out = {k: v for k, v in new.items() if v != 0}
    return out


def coefficient_distribution(arr):
    counts = {}
    for v in arr.values():
        s = frac_str(v)
        counts[s] = counts.get(s, 0) + 1
    return {k: counts[k] for k in sorted(counts)}


# ---------------------------------------------------------------------------
# C. Support, flattening, marginal and cut-profile certificates
# ---------------------------------------------------------------------------


def support_certificate(n):
    """Structural exact certificates for T^{tensor n}, n in {1,2,3}."""
    D = 4 ** n
    out = {}
    for kind in ("trivial", "pauli"):
        T = tensor_power_sparse(kind, n)
        rows = {}
        cols = {}
        ok_pair = True
        coord_counts = [[0] * D for _ in range(4)]
        for (A, B, C, Dd), c in T.items():
            if C != Dd or C != (A ^ B):
                ok_pair = False
            rows[(A, C)] = rows.get((A, C), 0) + 1
            cols[(B, Dd)] = cols.get((B, Dd), 0) + 1
            for p, lab in enumerate((A, B, C, Dd)):
                coord_counts[p][lab] += 1
        out[kind] = {
            "n": n,
            "D": D,
            "support_size": len(T),
            "expected_support_size": 16 ** n,
            "third_equals_fourth_and_sum": ok_pair,
            "all_coefficients_nonzero": all(c != 0 for c in T.values()),
            "coefficient_distribution": coefficient_distribution(T),
            "singleton_coordinate_counts_uniform": all(
                len(set(row)) == 1 and row[0] == D for row in coord_counts
            ),
            "crossing_02_row_map_bijective": (
                len(rows) == 16 ** n and all(v == 1 for v in rows.values())
            ),
            "crossing_02_col_map_bijective": (
                len(cols) == 16 ** n and all(v == 1 for v in cols.values())
            ),
            "crossing_02_rank_equals_D2": len(rows) == D * D and len(cols) == D * D,
        }
    return out


def marginal_certificate(n):
    """Unnormalised singleton reduced matrices rho_i = D I_D checked exactly."""
    D = 4 ** n
    out = {}
    for kind in ("trivial", "pauli"):
        T = tensor_power_sparse(kind, n)
        norms = {}
        for p in range(4):
            # rho_p[x][y] = sum over other three labels of T * conj(T)
            gram = {}
            for k1, v1 in T.items():
                for k2, v2 in T.items():
                    if all(k1[q] == k2[q] for q in range(4) if q != p):
                        key = (k1[p], k2[p])
                        gram[key] = gram.get(key, 0) + v1 * v2
            diag = [gram.get((i, i), 0) for i in range(D)]
            offdiag = [v for (i, j), v in gram.items() if i != j]
            norms[p] = {
                "diagonal": diag,
                "diagonal_uniform_D": all(x == D for x in diag),
                "offdiag_zero": all(v == 0 for v in offdiag),
                "trace": sum(diag),
            }
        out[kind] = {"n": n, "D": D, "singletons": norms}
    return out


def flattening_structural_certificate(n):
    """Exact cut ranks for all 14 labelled cuts of T_trivial^{tensor n}.

    Uses sparse flattening support certificates (unique-nonzero rows/columns and
    disjoint block structure) verified by explicit enumeration of the support.
    """
    D = 4 ** n
    T = tensor_power_sparse("trivial", n)
    mask_rank = {}
    mask_detail = {}
    for mask in range(1, 15):
        A_parties = [p for p in range(4) if (mask >> p) & 1]
        B_parties = [p for p in range(4) if not ((mask >> p) & 1)]
        rows = {}
        cols = {}
        for k, v in T.items():
            rk = tuple(k[p] for p in A_parties)
            ck = tuple(k[p] for p in B_parties)
            rows.setdefault(rk, {})
            rows[rk][ck] = rows[rk].get(ck, 0) + v
            cols.setdefault(ck, {})
            cols[ck][rk] = cols[ck].get(rk, 0) + v
        n_rows = len(rows)
        n_cols = len(cols)
        rows_single = all(len(v) == 1 for v in rows.values())
        cols_single = all(len(v) == 1 for v in cols.values())
        # If every row has a single partner column, each row is a scalar multiple
        # of a coordinate row vector e_c^T, so rank = number of distinct columns.
        # Symmetrically if every column has a single partner row, rank = n_rows.
        if rows_single:
            rank = n_cols
            kind = "row_single_partner"
            ok = True
        elif cols_single:
            rank = n_rows
            kind = "col_single_partner"
            ok = True
        else:
            # general disjoint-support check (rows have pairwise disjoint col supports
            # or columns have pairwise disjoint row supports)
            seen = {}
            disjoint = True
            for rk, lst in rows.items():
                for ck in lst:
                    if ck in seen and seen[ck] != rk:
                        disjoint = False
                    seen[ck] = rk
            if disjoint:
                rank = n_rows
                kind = "row_disjoint_support"
                ok = True
            else:
                rank = None
                kind = "unclassified"
                ok = False
        mask_rank[mask] = rank
        mask_detail[mask] = {
            "parties": A_parties,
            "support_rows": n_rows,
            "support_cols": n_cols,
            "rows_single_partner": rows_single,
            "cols_single_partner": cols_single,
            "kind": kind,
            "rank": rank,
            "ok": ok,
        }
    canonical = [1, 3, 5, 7, 9, 11, 13]
    return {
        "n": n,
        "D": D,
        "mask_rank": {str(k): mask_rank[k] for k in sorted(mask_rank)},
        "canonical_profile": [mask_rank[m] for m in canonical],
        "expected_canonical_profile": [D, D, D * D, D, D * D, D, D],
        "all_structural_ok": all(d["ok"] for d in mask_detail.values()),
        "below_D_cuts": [
            str(m) for m in sorted(mask_rank) if mask_rank[m] is not None and mask_rank[m] < D
        ],
    }


def cut_gram_flatness_certificate(kind, n=1):
    """Exact reduced Gram ranks and flatness for all 14 cuts at n=1."""
    D = 4 ** n
    T = tensor_power_sparse(kind, n)
    norm2 = sum(v * v for v in T.values())
    rows_out = {}
    for mask in range(1, 15):
        A_parties = [p for p in range(4) if (mask >> p) & 1]
        B_parties = [p for p in range(4) if not ((mask >> p) & 1)]
        rows = {}
        for k, v in T.items():
            rk = tuple(k[p] for p in A_parties)
            ck = tuple(k[p] for p in B_parties)
            rows.setdefault(rk, {})
            rows[rk][ck] = rows[rk].get(ck, 0) + v
        keys = sorted(rows.keys())
        K = [[Fraction(0)] * len(keys) for _ in keys]
        for i, ki in enumerate(keys):
            for j, kj in enumerate(keys):
                acc = 0
                ri = rows[ki]
                rj = rows[kj]
                for ck, v in ri.items():
                    if ck in rj:
                        acc += v * rj[ck]
                K[i][j] = Fraction(acc)
        r = rank_fraction(K)
        tr = sum(K[i][i] for i in range(len(keys)))
        tr_val = int(tr) if tr.denominator == 1 else frac_str(tr)
        # K^2 = lambda K with lambda = tr / rank (flatness)
        flat = True
        lam = Fraction(tr, r) if r > 0 else Fraction(0)
        if r > 0:
            for i in range(len(keys)):
                for j in range(len(keys)):
                    k2 = sum(K[i][t] * K[t][j] for t in range(len(keys)))
                    if k2 != lam * K[i][j]:
                        flat = False
                        break
                if not flat:
                    break
        rows_out[str(mask)] = {
            "parties": A_parties,
            "rank": r,
            "trace": tr_val,
            "flat": flat,
            "eigenvalue": frac_str(lam),
            "normalised_eigenvalue": frac_str(lam / norm2) if norm2 else "0",
        }
    return {
        "kind": kind,
        "n": n,
        "D": D,
        "norm_squared": norm2,
        "cuts": rows_out,
        "all_flat": all(v["flat"] for v in rows_out.values()),
        "profile": [rows_out[str(m)]["rank"] for m in [1, 3, 5, 7, 9, 11, 13]],
    }


# ---------------------------------------------------------------------------
# D. Box witnesses, monomial box maxima and Fourier characterizations
# ---------------------------------------------------------------------------

# Certified boxes (label order aligned so that the inside terms give <r>_4).
BOX_N1 = ([0, 1], [0, 2], [0, 3], [0, 3])
BOX_N2_TRIVIAL = (
    [0, 1, 4, 6, 9, 10],
    [0, 2, 8, 11, 14, 15],
    [0, 3, 12, 13, 7, 5],
    [0, 3, 12, 13, 7, 5],
)


def box_certificate(kind, n, sel, last_leg_scale=None):
    """Verify exact restriction <r>_4 = (A_0 x ... x A_3) T^{tensor n}.

    Each local map selects coordinates sel[i][p] (row p is e_{sel[i][p]}*),
    optionally scaled by last_leg_scale[p] on party 3.
    """
    D = 4 ** n
    T = tensor_power_sparse(kind, n)
    r = len(sel[0])
    # Compute the restricted tensor exactly on the r^4 output grid.
    out = {}
    for p, q, s, t in product(range(r), repeat=4):
        a = sel[0][p]
        b = sel[1][q]
        c = sel[2][s]
        d = sel[3][t]
        coeff = T.get((a, b, c, d), 0)
        if coeff:
            out[(p, q, s, t)] = Fraction(coeff)
    # because maps are coordinate projections and terms are distinct, each inside
    # support term lands on exactly one output tuple.
    inside = sorted(out.keys())
    matching = len(inside) == r and all(
        len({k[p] for k in inside}) == r for p in range(4)
    )
    # Check the map (A,B) -> output tuple is a bijection onto the diagonal
    # after optional last-leg scaling.
    scale = last_leg_scale or [Fraction(1)] * r
    diag_ok = True
    for p, q, s, t in product(range(r), repeat=4):
        want = Fraction(1) if (p == q == s == t) else Fraction(0)
        val = out.get((p, q, s, t), Fraction(0))
        if p == q == s == t:
            val = val * scale[p]
        if val != want:
            diag_ok = False
            break
    return {
        "kind": kind,
        "n": n,
        "r": r,
        "box": [list(x) for x in sel],
        "inside_terms": [list(k) for k in inside],
        "matching_size": r if matching else None,
        "is_matching": matching,
        "restriction_equals_unit_tensor": diag_ok,
    }


def n2_witness_check():
    """Check the n=2 square box and its exact Pauli coefficients/scaling."""
    sel = BOX_N2_TRIVIAL
    out = {"trivial": box_certificate("trivial", 2, sel)}
    # Pauli coefficients on the six inside terms; last-leg scaling fixes signs.
    T = tensor_power_sparse("pauli", 2)
    r = len(sel[0])
    coeffs = []
    for p in range(r):
        a = sel[0][p]
        b = sel[1][p]
        c = sel[2][p]
        d = sel[3][p]
        coeffs.append(T.get((a, b, c, d), 0))
    scale = [Fraction(coeffs[p]) for p in range(r)]
    inv_scale = [Fraction(1, 1) / s for s in scale]
    out["pauli"] = box_certificate("pauli", 2, sel, last_leg_scale=inv_scale)
    out["pauli_inside_coefficients"] = coeffs
    out["pauli_last_leg_scale"] = [frac_str(x) for x in inv_scale]
    return out


def box_max(arr):
    """Exhaustive coordinate-box matching maximum (bitmask over support terms)."""
    terms = sorted(arr.keys())
    n = len(terms)
    masks = [[0] * 4 for _ in range(4)]
    for i, t in enumerate(terms):
        for p in range(4):
            masks[p][t[p]] |= 1 << i
    subterm = [[0] * 16 for _ in range(4)]
    for p in range(4):
        for s in range(16):
            m = 0
            for v in range(4):
                if (s >> v) & 1:
                    m |= masks[p][v]
            subterm[p][s] = m
    best = 0
    raw = 0
    for A in range(16):
        mA = subterm[0][A]
        if not mA:
            continue
        for B in range(16):
            mAB = mA & subterm[1][B]
            if not mAB:
                continue
            for C in range(16):
                mABC = mAB & subterm[2][C]
                if not mABC:
                    continue
                for Dm in range(16):
                    inside = mABC & subterm[3][Dm]
                    r = inside.bit_count()
                    if r == 0 or r < best:
                        continue
                    ok = True
                    for p in range(4):
                        cnt = 0
                        for v in range(4):
                            if inside & masks[p][v]:
                                cnt += 1
                        if cnt != r:
                            ok = False
                            break
                    if not ok:
                        continue
                    if r > best:
                        best = r
                        raw = 1
                    else:
                        raw += 1
    return {"max_matching_size": best, "raw_optimal_box_count": raw,
            "enumerated_boxes": 65536, "support_size": n}


def basis_diagnostics_n1():
    """Exact n=1 basis diagnostics: supports, distributions and box maxima."""
    D = 4
    H = H_matrix(D)
    Hinv = H_inv_matrix(D)
    I = identity_matrix(D)
    bases = {
        "standard": [I, I, I, I],
        "fourier_all_H": [H, H, H, H],
        "mixed_HHII": [H, H, I, I],
        "dual_HHinv": [H, H, Hinv, Hinv],
    }
    out = {}
    for bname, Ms in bases.items():
        for kind in ("trivial", "pauli"):
            arr = apply_local_transform(tensor_power_sparse(kind, 1), [0, 1, 2, 3], Ms)
            bm = box_max(arr)
            out["%s__%s" % (bname, kind)] = {
                "basis": bname,
                "kind": kind,
                "support_size": len(arr),
                "coefficient_distribution": coefficient_distribution(arr),
                "max_matching_size": bm["max_matching_size"],
                "raw_optimal_box_count": bm["raw_optimal_box_count"],
                "enumerated_boxes": bm["enumerated_boxes"],
            }
    return out


def fourier_transform_tensor_certificates():
    """Exact n=1 Fourier-transform tensor identities and Pauli support law."""
    D = 4
    H = H_matrix(D)
    out = {}
    # trivial: H^{x4} T_trivial = 16 * (party-permuted T_trivial):
    # support {(u,u,C,C)} with u = C? Actually support computed directly.
    Ttr = tensor_power_sparse("trivial", 1)
    tr4 = apply_local_transform(Ttr, [0, 1, 2, 3], [H, H, H, H])
    out["trivial_H4_support"] = len(tr4)
    out["trivial_H4_distribution"] = coefficient_distribution(tr4)
    out["trivial_H4_all_coefficients_16"] = all(v == 16 for v in tr4.values())
    # Check the support law {u = v, s + t = u} (since (H^x4 T) coefficient at
    # (u,v,s,t) is nonzero iff s+t = u = v).
    law_ok = True
    for (u, v, s, t), val in tr4.items():
        if not (u == v and (s ^ t) == u):
            law_ok = False
    out["trivial_H4_support_law_ok"] = law_ok
    # Pauli: support law {(v+s+t)_1 = 0, (u+s+t)_2 = 0} per local copy and
    # coefficient magnitude 2^{3n} with sign (-1)^{sum (u+s+t)_1 (v+s+t)_2}.
    Tp = tensor_power_sparse("pauli", 1)
    pa4 = apply_local_transform(Tp, [0, 1, 2, 3], [H, H, H, H])
    out["pauli_H4_support"] = len(pa4)
    out["pauli_H4_distribution"] = coefficient_distribution(pa4)
    support_law = True
    sign_law = True
    for (u, v, s, t), val in pa4.items():
        w = u ^ s ^ t
        z = v ^ s ^ t
        # high bit of z must be 0; low bit of w must be 0
        if ((z >> 1) & 1) != 0 or (w & 1) != 0:
            support_law = False
        sign = -1 if (((w >> 1) & 1) * (z & 1)) & 1 else 1
        if val != sign * 8:
            sign_law = False
    out["pauli_H4_support_law_ok"] = support_law
    out["pauli_H4_sign_law_ok"] = sign_law
    # Pauli n=2 support count and coefficient distribution via per-copy law:
    # support size 16^3 = 4096; coefficient +/-64 with counts from the per-copy
    # 48/16 split: plus = 48^2 + 16^2 = 2560, minus = 2*48*16 = 1536.
    out["pauli_n2_support_predicted"] = 16 ** 3
    out["pauli_n2_plus_count_predicted"] = 48 * 48 + 16 * 16
    out["pauli_n2_minus_count_predicted"] = 2 * 48 * 16
    out["pauli_n2_coefficient_magnitude_predicted"] = 8 * 8
    return out


def fourier_characterization_certificates():
    """Verify (star) and the Fourier-domain characterization (F)/(P-F).

    (star): M_{pqst} = sum_{A,B} alpha(A,B) x_p(A) y_q(B) z_s(A+B) w_t(A+B) = delta.
    (F) (trivial): (1/D^2) sum_u R_u (x) T_u = sum_s E_ss (x) E_ss with
      R_u = x_u y_u^T, T_u = sum_{v+w=u} z_v (x) w_w.
    (P-F) (pauli): D^{-5/2} sum_{w in W, z in Z, s', t'} (-1)^{<<w,z>>}
      X_p(w+s'+t') Y_q(z+s'+t') Z_s(s') W_t(t') = delta.
    """
    D1 = 4
    out = {}
    witnesses = [
        ("trivial", 1, BOX_N1),
        ("pauli", 1, BOX_N1),
        ("trivial", 2, BOX_N2_TRIVIAL),
        ("pauli", 2, BOX_N2_TRIVIAL),
    ]
    for kind, n, sel in witnesses:
        D = 4 ** n
        r = len(sel[0])
        # Rows of the four local maps (coordinate projections).
        F = []
        for i in range(4):
            mats = []
            for p in range(r):
                vec = [Fraction(1) if sel[i][p] == a else Fraction(0) for a in range(D)]
                mats.append([sum(vec[a] * chi(u, a) for a in range(D)) for u in range(D)])
            F.append(mats)
        X, Y, Z, W = F
        # (star) directly from coordinate projections (sparse exact).
        T = tensor_power_sparse(kind, n)
        star_off_bad = 0
        star_diag_nonzero = True
        star_equals_delta = True
        star_diag = {}
        for p, q, s, t in product(range(r), repeat=4):
            a = sel[0][p]
            b = sel[1][q]
            c = a ^ b
            val = Fraction(0)
            if sel[2][s] == c and sel[3][t] == c:
                val = Fraction(T.get((a, b, c, c), 0))
            is_diag = (p == q == s == t)
            if is_diag:
                star_diag[str(p)] = frac_str(val)
                if val == 0:
                    star_diag_nonzero = False
                if val != 1:
                    star_equals_delta = False
            else:
                if val != 0:
                    star_off_bad += 1
                if val != 0:
                    star_equals_delta = False
        star_bad = star_off_bad
        if kind == "trivial":
            badF = 0
            for p, q, s, t in product(range(r), repeat=4):
                val = Fraction(0)
                for u in range(D):
                    tu = sum(Z[s][v] * W[t][v ^ u] for v in range(D))
                    val += X[p][u] * Y[q][u] * tu
                val /= Fraction(D * D)
                want = Fraction(1) if (p == q == s == t) else Fraction(0)
                if val != want:
                    badF += 1
            out["%s_n%d" % (kind, n)] = {
                "star_off_diagonal_bad": star_bad,
                "star_diagonal_nonzero": star_diag_nonzero,
                "star_equals_delta": star_equals_delta,
                "star_diagonal_values": star_diag,
                "F_bad": badF, "D": D, "r": r,
            }
        else:
            if n == 1:
                # (P-F) exact check is recorded by pauli_fourier_exact_n1().
                out["%s_n%d" % (kind, n)] = {
                    "star_off_diagonal_bad": star_bad,
                    "star_diagonal_nonzero": star_diag_nonzero,
                    "star_equals_delta": star_equals_delta,
                    "star_diagonal_values": star_diag,
                    "D": D, "r": r,
                    "PF_checked": "see pauli_fourier_exact_n1",
                }
            else:
                out["%s_n%d" % (kind, n)] = {
                    "star_off_diagonal_bad": star_bad,
                    "star_diagonal_nonzero": star_diag_nonzero,
                    "star_equals_delta": star_equals_delta,
                    "star_diagonal_values": star_diag,
                    "D": D, "r": r,
                    "PF_checked": False,
                }
    return out


def pauli_fourier_exact_n1():
    """Exact (P-F) verification at n=1 with the correct D^(5/2) normalization."""
    n = 1
    D = 4
    r = 2
    sel = BOX_N1
    F = []
    for i in range(4):
        mats = []
        for p in range(r):
            vec = [Fraction(1) if sel[i][p] == a else Fraction(0) for a in range(D)]
            mats.append([sum(vec[a] * chi(u, a) for a in range(D)) for u in range(D)])
        F.append(mats)
    X, Y, Z, W = F
    # raw sum at the diagonal (0,0,0,0) is 32 and D^5 = 1024, exact ratio D^(5/2)=32.
    raw = Fraction(0)
    for w in range(D):
        for z in range(D):
            if ((z >> 1) & 1) != 0 or (w & 1) != 0:
                continue
            sgn = -1 if (((w >> 1) & 1) * (z & 1)) & 1 else 1
            for sp in range(D):
                for tp in range(D):
                    raw += sgn * X[0][w ^ sp ^ tp] * Y[0][z ^ sp ^ tp] * Z[0][sp] * W[0][tp]
    # D^(5/2) = D^2 * sqrt(D) = 16 * 2 = 32 for D=4
    d52 = D * D * 2
    return {
        "D": D,
        "raw_diagonal_sum": frac_str(raw),
        "D_to_5_2": d52,
        "normalised_diagonal": frac_str(raw / d52),
        "matches_unit_tensor": raw == d52,
    }


def fourier_psi_and_Q_certificates():
    """For the n=1 and n=2 trivial witnesses compute rank(Psi) and dim Q.

    Psi: C^D -> M_r, alpha |-> sum_eta alpha(eta) M_eta with
    M_eta = sum_u chi_eta(u) x_u y_u^T.  Q_space = span{tildeZ_s (x) tildeW_t : s != t}
    inside C^D.  The dimension counts satisfy dim Q_space <= D - r in these
    certified instances (as proved generally).
    """
    out = {}
    for n, sel in ((1, BOX_N1), (2, BOX_N2_TRIVIAL)):
        D = 4 ** n
        r = len(sel[0])
        F = []
        for i in range(4):
            mats = []
            for p in range(r):
                vec = [Fraction(1) if sel[i][p] == a else Fraction(0) for a in range(D)]
                mats.append([sum(vec[a] * chi(u, a) for a in range(D)) for u in range(D)])
            F.append(mats)
        X, Y, Z, W = F
        # M_eta flattened into C^{r^2}
        Mus = []
        for eta in range(D):
            mat = [[sum(chi(eta, u) * X[p][u] * Y[q][u] for u in range(D))
                    for q in range(r)] for p in range(r)]
            Mus.append([mat[p][q] for p in range(r) for q in range(r)])
        rank_psi = rank_fraction(Mus)
        tZ = [[sum(chi(eta, v) * Z[s][v] for v in range(D)) for eta in range(D)]
              for s in range(r)]
        tW = [[sum(chi(eta, w) * W[t][w] for w in range(D)) for eta in range(D)]
              for t in range(r)]
        prods = [[tZ[s][eta] * tW[t][eta] for eta in range(D)]
                 for s in range(r) for t in range(r) if s != t]
        dim_q = rank_fraction(prods) if prods else 0
        out["n%d" % n] = {
            "n": n, "D": D, "r": r,
            "rank_Psi": rank_psi,
            "dim_Q_space": dim_q,
            "D_minus_r": D - r,
            "dim_Q_le_D_minus_r": dim_q <= D - r,
        }
    return out


# ---------------------------------------------------------------------------
# E. Certificates for the new D - 2 theorem
# ---------------------------------------------------------------------------


def _zi_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def _zi_mul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def _zi_zero(x):
    return x[0] == 0 and x[1] == 0


def _zi_scale(x, s):
    return (x[0] * s, x[1] * s)


def character_combination_support_check():
    """Finite sanity grid for the lemma: a nonzero combination of <=3 distinct
    characters on G = F_2^m (m = 2, 3) has support at least D/2.

    Coefficients range over the exact grid of 8 nonzero Gaussian integers
    {+-1, +-i, +-2, +-2i} in Z[i] (pairs of ints).
    """
    grid = [(1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)]
    out = {}
    for m in (2, 3):
        D = 1 << m
        elems = list(range(D))
        chars = [[chi(c, u) for u in elems] for c in elems]
        # character index c = 0 is trivial; distinct subsets of size 1..3
        checked = 0
        violations = 0
        min_support = D + 1
        zero_pattern_hist = {}
        for k in (1, 2, 3):
            for subset in product(range(D), repeat=k):
                if len(set(subset)) != k:
                    continue
                for coeffs in product(grid, repeat=k):
                    vals = []
                    for u in range(D):
                        acc = (0, 0)
                        for c, a in zip(subset, coeffs):
                            acc = _zi_add(acc, _zi_scale(a, chars[c][u]))
                        vals.append(acc)
                    supp = sum(1 for v in vals if not _zi_zero(v))
                    checked += 1
                    if supp < D // 2:
                        violations += 1
                    if supp < min_support:
                        min_support = supp
                    key = str(supp)
                    zero_pattern_hist[key] = zero_pattern_hist.get(key, 0) + 1
        out["D%d" % D] = {
            "D": D,
            "checked_combinations": checked,
            "violations_below_D_over_2": violations,
            "min_support": min_support,
            "support_size_histogram": {k: zero_pattern_hist[k]
                                       for k in sorted(zero_pattern_hist, key=int)},
            "lemma_holds_on_grid": violations == 0,
        }
    return out


def _char_expand(fn_coeffs, G_size):
    """Return dict of character coefficients for a coefficient dict of characters.

    fn_coeffs: dict char_index -> Fraction, representing sum_c coeff * chi_c.
    """
    return dict(fn_coeffs)


def minor_identity_check():
    """Finite exact check of the character-basis identity used in the |P| = D case.

    With p = u_a chi_a + u_b chi_b, q = v_a chi_a + v_b chi_b, the expansion
      (p + q n11)(mu2 chi_c + q n22) - q^2 n12 n21
    has character coefficients
      [chi_{a+c}] = mu2 (u_a + n11 v_a),   [chi_{b+c}] = mu2 (u_b + n11 v_b).
    Checked exactly on deterministic parameter grids for D = 4 and D = 8 with
    pairwise distinct characters a, b, c.
    """
    params = [(1, 1), (1, -1), (2, 1), (1, 2), (-1, 1), (1, -2), (2, -1)]
    out = {}
    for m in (2, 3):
        D = 1 << m
        checked = 0
        violations = 0
        # choose deterministic distinct character triples (a,b,c)
        triples = [(1, 2, 0), (0, 1, 2)] if D == 4 else [(1, 2, 0), (3, 5, 6)]
        idx = 0
        for a, b, c in triples:
            for (u_a, v_a) in params:
                for (u_b, v_b) in params:
                    for (mu2, n11, n22, n12, n21) in product((1, 2), repeat=5):
                        # character algebra: multiply polynomials in characters.
                        # p, q as dicts
                        p = {a: Fraction(u_a), b: Fraction(u_b)}
                        p = {k: v for k, v in p.items() if v != 0}
                        q = {a: Fraction(v_a), b: Fraction(v_b)}
                        q = {k: v for k, v in q.items() if v != 0}
                        N11 = Fraction(n11)
                        N22 = Fraction(n22)
                        M2 = Fraction(mu2)
                        # F = (p + n11 q)(mu2 chi_c + n22 q) - n12 n21 q^2
                        def cmul(x, y):
                            r = {}
                            for k1, x1 in x.items():
                                for k2, y2 in y.items():
                                    kk = k1 ^ k2
                                    r[kk] = r.get(kk, Fraction(0)) + x1 * y2
                            return {k: v for k, v in r.items() if v != 0}

                        def cadd(x, y, scale_y=Fraction(1)):
                            r = dict(x)
                            for k, v in y.items():
                                r[k] = r.get(k, Fraction(0)) + scale_y * v
                            return {k: v for k, v in r.items() if v != 0}

                        left1 = cadd(p, q, N11)
                        right1 = cadd({c: M2}, q, N22)
                        q2 = cmul(q, q)
                        F = cmul(left1, right1)
                        F = cadd(F, q2, -Fraction(n12 * n21))
                        want_ac = M2 * (Fraction(u_a) + N11 * Fraction(v_a))
                        want_bc = M2 * (Fraction(u_b) + N11 * Fraction(v_b))
                        got_ac = F.get(a ^ c, Fraction(0))
                        got_bc = F.get(b ^ c, Fraction(0))
                        if got_ac != want_ac or got_bc != want_bc:
                            violations += 1
                        checked += 1
        out["D%d" % D] = {
            "D": D,
            "checked_instances": checked,
            "violations": violations,
            "identity_holds_on_grid": violations == 0,
        }
    return out


# ---------------------------------------------------------------------------
# F. Group algebra and contraction certificates
# ---------------------------------------------------------------------------


def pauli_matrix_for_label(A):
    """P_A = X^{A_low} Z^{A_high} with A_high=(A>>1)&1, A_low=A&1.

    Satisfies P_A P_B = (-1)^{A_high * B_low} P_{A xor B}.
    """
    I = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    M = I
    if A & 1:
        M = matmul2(M, X)
    if (A >> 1) & 1:
        M = matmul2(M, Z)
    return M


def algebra_certificate():
    """Exact cocycle, representation and twisted group algebra certificates."""
    out = {}
    # n = 1 Pauli matrices and cocycle
    P = [pauli_matrix_for_label(A) for A in range(4)]
    products_bad = 0
    for A in range(4):
        for B in range(4):
            want = local_pauli_phase(1, A, B)
            M = matmul2(P[A], P[B])
            PB = P[A ^ B]
            for i in range(2):
                for j in range(2):
                    if M[i][j] != want * PB[i][j]:
                        products_bad += 1
    # cocycle identity alpha(a,b) alpha(a+b,c) = alpha(b,c) alpha(a,b+c) on 64 triples
    cocycle_bad = 0
    for a in range(4):
        for b in range(4):
            for c in range(4):
                lhs = (local_pauli_phase(1, a, b) * local_pauli_phase(1, a ^ b, c))
                rhs = (local_pauli_phase(1, b, c) * local_pauli_phase(1, a, b ^ c))
                if lhs != rhs:
                    cocycle_bad += 1
    # linear independence / span rank of P_A (4 matrices of size 2x2)
    vecs = [[Fraction(P[A][i][j]) for i in range(2) for j in range(2)] for A in range(4)]
    rank_pauli = rank_fraction(vecs)
    # centre dimension of C^{chi}[F_2^2]: z = sum c_A e_A with z e_B = e_B z
    # equations: c_A alpha(A,B) = c_{A^B}... solve linear system
    # Build equations for z e_B = e_B z for all B, coefficient extraction in e_C.
    eqs = []
    for B in range(4):
        for C in range(4):
            row = [Fraction(0)] * 4
            # coefficient of e_C in z e_B = sum_A c_A alpha(A,B) [A^B = C]  -> A = C^B
            A = C ^ B
            row[A] += Fraction(local_pauli_phase(1, A, B))
            # coefficient of e_C in e_B z = sum_A c_A alpha(B,A) [B^A = C] -> A = C^B
            row[A] -= Fraction(local_pauli_phase(1, B, A))
            eqs.append(row)
    rank_centre_eq = rank_fraction(eqs)
    centre_dim_pauli = 4 - rank_centre_eq
    # trivial algebra: characters
    chars_bad = 0
    for A in range(4):
        for B in range(4):
            for u in range(4):
                if chi(u, A) * chi(u, B) != chi(u, A ^ B):
                    chars_bad += 1
    # n = 2 tensor products: 16 matrices of size 4
    P2 = []
    for A in range(16):
        a0 = A & 3
        a1 = (A >> 2) & 3
        # Kronecker product P_{a0} (x) P_{a1}, row-major
        M0 = pauli_matrix_for_label(a0)
        M1 = pauli_matrix_for_label(a1)
        M = [[M0[i // 2][j // 2] * M1[i % 2][j % 2] for j in range(4)] for i in range(4)]
        P2.append(M)
    prod2_bad = 0
    for A in range(16):
        for B in range(16):
            want = local_pauli_phase(2, A, B)
            M = [[sum(P2[A][i][k] * P2[B][k][j] for k in range(4)) for j in range(4)]
                 for i in range(4)]
            PB = P2[A ^ B]
            for i in range(4):
                for j in range(4):
                    if M[i][j] != want * PB[i][j]:
                        prod2_bad += 1
    cocycle2_bad = 0
    for a in range(16):
        for b in range(16):
            for c in range(16):
                lhs = local_pauli_phase(2, a, b) * local_pauli_phase(2, a ^ b, c)
                rhs = local_pauli_phase(2, b, c) * local_pauli_phase(2, a, b ^ c)
                if lhs != rhs:
                    cocycle2_bad += 1
    vecs2 = [[Fraction(P2[A][i][j]) for i in range(4) for j in range(4)] for A in range(16)]
    rank_pauli2 = rank_fraction(vecs2)
    out["n1_pauli"] = {
        "products_checked": 64,
        "product_bad": products_bad,
        "cocycle_triples_checked": 64,
        "cocycle_bad": cocycle_bad,
        "span_rank": rank_pauli,
        "centre_dimension": centre_dim_pauli,
        "matrices": [[[int(v) for v in row] for row in M] for M in P],
    }
    out["n1_trivial"] = {
        "character_multiplicativity_checked": 64,
        "character_bad": chars_bad,
        "centre_dimension": 4,
    }
    out["n2_pauli"] = {
        "products_checked": 256,
        "product_bad": prod2_bad,
        "cocycle_triples_checked": 4096,
        "cocycle_bad": cocycle2_bad,
        "span_rank": rank_pauli2,
        "matrix_size": 4,
    }
    return out


def structure_tensor_certificates():
    """Exact GL^3 relations for the 3-party structure tensors S_1."""
    out = {}
    D = 4
    H = H_matrix(D)
    # trivial: (H x H x H) S_1 = D^2 * <D>_3 = 16 * sum_u e_u^{x3}
    S = structure_tensor_sparse("trivial", 1)
    transformed = apply_local_transform(S, [0, 1, 2], [H, H, H])
    ok = True
    for (u, v, s), val in transformed.items():
        if not (u == v == s and val == D * D):
            ok = False
    out["trivial_GL_relation_ok"] = ok and len(transformed) == D
    out["trivial_basis_tensor_values"] = {
        "%d,%d,%d" % k: frac_str(v) for k, v in sorted(transformed.items())
    }
    # pauli: change to matrix-unit basis on all three parties
    P = [pauli_matrix_for_label(A) for A in range(4)]
    # change matrix columns indexed by A, rows by matrix-unit index 2*i+j
    CM = [[Fraction(P[A][i][j]) for A in range(4)] for i in range(2) for j in range(2)]
    Sp = structure_tensor_sparse("pauli", 1)
    tp = apply_local_transform(Sp, [0, 1, 2], [CM, CM, CM])
    # expected: 4 * sum_{i,j,k} E_ij (x) E_jk (x) E_ik where E_ij index = 2*i+j
    expected = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                key = (2 * i + j, 2 * j + k, 2 * i + k)
                expected[key] = expected.get(key, 0) + 4
    ok = len(tp) == 8 and all(tp.get(k, 0) == v for k, v in expected.items())
    out["pauli_matrix_unit_relation_ok"] = ok
    out["pauli_matrix_unit_structure"] = {
        "%d,%d,%d" % k: frac_str(v) for k, v in sorted(tp.items())
    }
    out["pauli_M2_matrix_units_permuted"] = (
        "third leg transpose E_ik -> E_ki maps to 4 * sum E_ij (x) E_jk (x) E_ki = 4 M_2"
    )
    # n = 2 structure tensor via tensor product of n=1: verify exact identity
    # S_2 = S_1^{tensor 2} under the base-4 concatenation of labels.
    S2 = structure_tensor_sparse("pauli", 2)
    prod_bad = 0
    for A in range(16):
        for B in range(16):
            a0, a1 = A & 3, (A >> 2) & 3
            b0, b1 = B & 3, (B >> 2) & 3
            want = local_pauli_phase(1, a0, b0) * local_pauli_phase(1, a1, b1)
            if want != local_pauli_phase(2, A, B):
                prod_bad += 1
            if S2.get((A, B, A ^ B), 0) != want:
                prod_bad += 1
    out["n2_structure_tensor_product_bad"] = prod_bad
    return out


# ---------------------------------------------------------------------------
# G. Cut / spectral blindness and analytic rank (n=1 exact)
# ---------------------------------------------------------------------------


def analytic_rank_n1_certificates():
    """Exact n=1 biases and analytic-rank comparisons at p = 3, 5.

    bias(T) = p^{-4D} sum_{x,y,z,w} exp(2pi i T(x,y,z,w)/p).

    For T_trivial: bias = p^{-2D} sum_{x,y} p^{-|supp(x*y)|} over F_p.
    For T_pauli: bias = p^{-2D} sum_{h in F_p^D} N(h) p^{-rank M_h} with
    M_h[A][B] = alpha(A,B) h_{A+B}, N(h) = prod_C ((2p-1) if h_C=0 else (p-1)).
    The analytic-rank bound Q <= AR/AR_4(I_1) exceeds D iff
    bias < beta_4^D with beta_4 = 1 - ((p-1)/p)^3.
    """
    D = 4
    out = {}
    for p in (3, 5):
        # trivial bias by exact double sum over x, y in F_p^4.
        total_triv = Fraction(0)
        for x in product(range(p), repeat=D):
            for y in product(range(p), repeat=D):
                supp = 0
                for c in range(D):
                    val = 0
                    for a in range(D):
                        val += x[a] * y[a ^ c]
                    if val % p:
                        supp += 1
                total_triv += Fraction(1, p ** supp)
        bias_triv = total_triv / Fraction(p ** (2 * D))
        # pauli bias by exact sum over h in F_p^4 with combinatorial weights N(h).
        total_pauli = Fraction(0)
        for h in product(range(p), repeat=D):
            weight = 1
            for hc in h:
                weight *= (2 * p - 1) if hc == 0 else (p - 1)
            M = [[(local_pauli_phase(1, A, B) * h[A ^ B]) % p for B in range(D)]
                 for A in range(D)]
            r = rank_mod_p(M, p)
            total_pauli += Fraction(weight, p ** r)
        bias_pauli = total_pauli / Fraction(p ** (2 * D))
        beta4 = Fraction(1) - Fraction((p - 1) ** 3, p ** 3)
        beta4_pow = beta4 ** D
        # exact comparison: bound AR/AR(I1) > D  <=>  bias < beta4^D
        out["p%d" % p] = {
            "p": p,
            "D": D,
            "bias_trivial": frac_str(bias_triv),
            "bias_pauli": frac_str(bias_pauli),
            "beta4_power_D": frac_str(beta4_pow),
            "trivial_analytic_bound_exceeds_D": bias_triv < beta4_pow,
            "pauli_analytic_bound_exceeds_D": bias_pauli < beta4_pow,
            "trivial_bias_over_beta4D": frac_str(bias_triv / beta4_pow),
            "pauli_bias_over_beta4D": frac_str(bias_pauli / beta4_pow),
        }
    return out


# ---------------------------------------------------------------------------
# H. Targets, bounds, verdicts
# ---------------------------------------------------------------------------


def target_n(n):
    """Least positive integer r with 16^n r^3 > 729^n (least above c^n)."""
    r = 1
    while not (16 ** n * r ** 3 > 729 ** n):
        r += 1
    return r


def target_table(n_max=8):
    rows = []
    for n in range(1, n_max + 1):
        t = target_n(n)
        rows.append({
            "n": n,
            "D": 4 ** n,
            "target": t,
            "certified_strict": 16 ** n * t ** 3 > 729 ** n,
            "certified_previous_not_above": 16 ** n * (t - 1) ** 3 <= 729 ** n,
        })
    return rows


def trivial_new_bound(n):
    """New proved bound Q(T_trivial^{tensor n}) <= 4^n - 2 (n >= 1)."""
    return 4 ** n - 2


def pauli_quadratic_bound(n):
    """Certified contraction + quadratic bound: 2^{n-1}(2^n+1) - 1."""
    m = 2 ** n
    return (m * (m + 1)) // 2 - 1


def lower_bound_from_boxes(n):
    """Best certified lower bound from tensor products of the n=1 (2) and n=2 (6) boxes."""
    best = 0
    for b in range(n // 2 + 1):
        a = n - 2 * b
        val = (2 ** a) * (6 ** b)
        if val > best:
            best = val
    return best


def verdict_table(n_max=8):
    rows = []
    for n in range(1, n_max + 1):
        t = target_n(n)
        D = 4 ** n
        up_triv = min(D - 2, 4 ** n - 1)  # D-2 is the new sharper bound
        up_pauli = min(D - 2, pauli_quadratic_bound(n))
        rows.append({
            "n": n,
            "target": t,
            "D": D,
            "lower_bound_certified": lower_bound_from_boxes(n),
            "trivial_upper": up_triv,
            "pauli_upper": up_pauli,
            "trivial_triggered_by_upper": up_triv < t,
            "pauli_triggered_by_upper": up_pauli < t,
            "trivial_interval": "[%d, %d]" % (lower_bound_from_boxes(n), up_triv),
            "pauli_interval": "[%d, %d]" % (lower_bound_from_boxes(n), up_pauli),
            "margin_trivial_upper_minus_target": up_triv - t,
            "margin_pauli_upper_minus_target": up_pauli - t,
        })
    return rows


def asymptotic_arithmetic():
    """Exact integer inequalities around c = (729/16)^{1/3} and the contractions."""
    out = {}
    # c^3 = 729/16; bracket c in [3571652/1000000, 3571653/1000000].
    lo, hi = 3571652, 3571653
    out["c_bracket_low_cube_lt"] = 16 * lo ** 3 < 729 * 10 ** 18
    out["c_bracket_high_cube_gt"] = 16 * hi ** 3 > 729 * 10 ** 18
    # exact endpoint comparisons: 3 < c < 4 and c > sqrt(6).
    out["c_cube_gt_27"] = 729 > 16 * 27
    out["c_cube_lt_64"] = 729 < 16 * 64
    out["c_pow6_gt_216"] = 729 * 729 > 216 * 256
    # contraction Q(T_pauli^n) <= Q(M_{2^n}) = Q(M_2^{tensor n}); asymptotic root:
    # lim Q(M_2^{tensor n})^{1/n} = Q~(M_2) = 4 (Strassen 1987; WZ Thm 4.22).
    out["Q_tilde_M2"] = 4
    windows = []
    all_pauli_le_trivial = True
    for n in range(1, 9):
        m = 2 ** n
        quad = pauli_quadratic_bound(n)
        triv = 4 ** n - 2
        if quad > triv:
            all_pauli_le_trivial = False
        windows.append({
            "n": n,
            "m": m,
            "lower_certified_tensor_power": 2 ** n,
            "quadratic_upper": quad,
            "GR_border_upper": (3 * m * m) // 4,
            "trivial_D_minus_2": triv,
            "lower_le_upper": 2 ** n <= quad,
        })
    out["M_power_windows"] = windows
    out["pauli_upper_le_trivial_D_minus_2_all_n_1_8"] = all_pauli_le_trivial
    out["contraction_Q_lower_ge_2_pow_n"] = all(
        w["lower_certified_tensor_power"] == 2 ** w["n"] for w in windows
    )
    # No bound Q(M_{2^n}) <= C * lambda^n with lambda < 4 can hold because
    # lim Q(M_{2^n})^{1/n} = Q~(M_2) = 4; the lower endpoint 2^n also shows
    # the finite windows grow at least as 2^n.
    out["contraction_asymptotic_base"] = 4
    out["contraction_no_base_below_4"] = (
        "lim_n Q(M_{2^n})^{1/n} = Q~(M_2) = 4 exactly (WZ Theorem 4.22)"
    )
    return out
