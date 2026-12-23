"""Round-17 audit lane ``fourparty_audit``: fresh, independent adversarial
proof and novelty audit of ``experiments/round17_fourparty``.

This module does not import any sibling lane.  Sibling files are parsed as
data only (JSON/TSV/JSON manifest) by ``run_all.py``.

All arithmetic is exact integer/Fraction arithmetic.  No floats, no randomness
and no wall clock are used.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import product
from math import isqrt, prod as math_prod
from typing import Any, Dict, List, Tuple

# ---------------------------------------------------------------------------
# Independent tensor definitions (4-party dims: A=8, B=4, C=4, D=2)
# ---------------------------------------------------------------------------

DIMS = (8, 4, 4, 2)
PARTIES = ("A", "B", "C", "D")
FULL_MASK = 15  # bits 0=A, 1=B, 2=C, 3=D


def _party_names(mask: int) -> Tuple[List[str], List[str]]:
    side = [PARTIES[p] for p in range(4) if (mask >> p) & 1]
    comp = [PARTIES[p] for p in range(4) if not ((mask >> p) & 1)]
    return side, comp


def tensor_T1() -> Dict[Tuple[int, int, int, int], int]:
    """T1 = M2(A1,B,C) (x) Bell(A2,D), grouped A=(A1,A2).

    A=(i,j,q) packed as 4*i+2*j+q; B=(j,k) packed 2*j+k;
    C=(k,i) packed 2*k+i; D=q.
    """
    t: Dict[Tuple[int, int, int, int], int] = {}
    for i, j, k, q in product((0, 1), repeat=4):
        a = 4 * i + 2 * j + q
        b = 2 * j + k
        c = 2 * k + i
        d = q
        t[(a, b, c, d)] = t.get((a, b, c, d), 0) + 1
    return t


def tensor_T2() -> Dict[Tuple[int, int, int, int], int]:
    """T2 = Delta_4(A1,B,C) (x) Bell(A2,D), grouped A=(A1,A2).

    A=(i,q) packed 2*i+q; B=i; C=i; D=q, i in 0..3.
    """
    t: Dict[Tuple[int, int, int, int], int] = {}
    for i in range(4):
        for q in (0, 1):
            a = 2 * i + q
            t[(a, i, i, q)] = t.get((a, i, i, q), 0) + 1
    return t


def tensor_M2() -> Dict[Tuple[int, int, int], int]:
    """3-party M2(A1,B,C) with local dimension 4."""
    t: Dict[Tuple[int, int, int], int] = {}
    for i, j, k in product((0, 1), repeat=3):
        a1 = 2 * i + j
        b = 2 * j + k
        c = 2 * k + i
        t[(a1, b, c)] = t.get((a1, b, c), 0) + 1
    return t


def tensor_Delta4() -> Dict[Tuple[int, int, int], int]:
    t: Dict[Tuple[int, int, int], int] = {}
    for i in range(4):
        t[(i, i, i)] = 1
    return t


def tensor_Bell() -> Dict[Tuple[int, int], int]:
    return {(0, 0): 1, (1, 1): 1}


def tensor_T1_five() -> Dict[Tuple[int, int, int, int, int], int]:
    """5-subsystem tensor M2(A1,B,C) (x) Bell(A2,D)."""
    t: Dict[Tuple[int, int, int, int, int], int] = {}
    for i, j, k, q in product((0, 1), repeat=4):
        a1 = 2 * i + j
        t[(a1, q, 2 * j + k, 2 * k + i, q)] = 1
    return t


def tensor_T2_five() -> Dict[Tuple[int, int, int, int, int], int]:
    t: Dict[Tuple[int, int, int, int, int], int] = {}
    for i in range(4):
        for q in (0, 1):
            t[(i, q, i, i, q)] = 1
    return t


# ---------------------------------------------------------------------------
# Exact linear algebra helpers
# ---------------------------------------------------------------------------

def _rank_fraction(rows: List[List[F]]) -> int:
    if not rows or not rows[0]:
        return 0
    a = [r[:] for r in rows]
    m, n = len(a), len(a[0])
    r = 0
    for col in range(n):
        piv = None
        for i in range(r, m):
            if a[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        a[r], a[piv] = a[piv], a[r]
        pv = a[r][col]
        a[r] = [x / pv for x in a[r]]
        for i in range(m):
            if i != r and a[i][col] != 0:
                fac = a[i][col]
                a[i] = [a[i][j] - fac * a[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def _rank_int(rows: List[List[int]]) -> int:
    return _rank_fraction([[F(x) for x in row] for row in rows])


def _full_index(coords: Tuple[int, ...], dims: Tuple[int, ...], parties: List[int]) -> int:
    val = 0
    for p in parties:
        val = val * dims[p] + coords[p]
    return val


def _sparse_flattening(tensor: Dict[Tuple[int, int, int, int], int], mask: int):
    side = [p for p in range(4) if (mask >> p) & 1]
    comp = [p for p in range(4) if not ((mask >> p) & 1)]
    rows: Dict[int, Dict[int, int]] = {}
    for coords, amp in tensor.items():
        i = _full_index(coords, DIMS, side)
        j = _full_index(coords, DIMS, comp)
        row = rows.setdefault(i, {})
        row[j] = row.get(j, 0) + amp
    return side, comp, rows


def cut_profile(tensor: Dict[Tuple[int, int, int, int], int], mask: int) -> Dict[str, Any]:
    """Exact flattening rank/Gram profile for one ordered cut mask."""
    side_idx, comp_idx, rows = _sparse_flattening(tensor, mask)
    dim_s = 1
    for p in side_idx:
        dim_s *= DIMS[p]
    dim_c = 1
    for p in comp_idx:
        dim_c *= DIMS[p]
    side_names = [PARTIES[p] for p in side_idx]
    comp_names = [PARTIES[p] for p in comp_idx]

    row_keys = sorted(rows)
    col_keys = sorted({j for r in rows.values() for j in r})
    if not row_keys or not col_keys:
        raise ValueError(f"zero cut for mask {mask}")

    # Rank of the flattening, restricted to active rows/columns.
    M_active = [[rows[i].get(j, 0) for j in col_keys] for i in row_keys]
    rank_M = _rank_int(M_active)

    # Sparse Gram G = M M^T on active rows.
    G: Dict[int, Dict[int, int]] = {i: {} for i in row_keys}
    for j in col_keys:
        active = [(i, rows[i][j]) for i in row_keys if j in rows[i]]
        for i, vi in active:
            for i2, v2 in active:
                G[i][i2] = G[i].get(i2, 0) + vi * v2

    trace = sum(G[i].get(i, 0) for i in row_keys)
    norm_sq = sum(v * v for v in tensor.values())
    if trace != norm_sq:
        raise ValueError("trace of Gram matrix must equal tensor norm squared")
    if trace == 0:
        raise ValueError("zero Gram trace")

    G_active = [[G[i].get(i2, 0) for i2 in row_keys] for i in row_keys]
    rank_G = _rank_int(G_active)
    if rank_G != rank_M:
        raise ValueError("rank(M) and rank(G) disagree")

    r = rank_M
    # Exact flatness certificate: r * G^2 = trace * G on the active subspace.
    # Zero rows/columns satisfy this trivially.
    flat_ok = True
    for i in row_keys:
        for i2 in row_keys:
            g2 = 0
            for k in row_keys:
                gik = G[i].get(k, 0)
                if gik:
                    g2 += gik * G[k].get(i2, 0)
            if r * g2 != trace * G[i].get(i2, 0):
                flat_ok = False
                break
        if not flat_ok:
            break

    norm_eig = F(trace, r) / F(trace)  # = 1/r
    return {
        "mask": mask,
        "parties_S": "".join(side_names),
        "parties_comp": "".join(comp_names),
        "cut_label": "".join(side_names) + "|" + "".join(comp_names),
        "dim_S": dim_s,
        "dim_comp": dim_c,
        "rank": r,
        "rank_M": rank_M,
        "rank_G": rank_G,
        "trace": trace,
        "norm_sq": norm_sq,
        "flat": bool(flat_ok),
        "gram_flatness_identity": bool(flat_ok),
        "normalized_nonzero_eigenvalue": str(norm_eig),
        "nonzero_multiplicity": r,
        "zero_multiplicity_S": dim_s - r,
        "zero_multiplicity_comp": dim_c - r,
    }


def singleton_marginal_is_identity(
    tensor: Dict[Tuple[int, int, int, int], int], party: int
) -> Dict[str, Any]:
    """Check rho_i = I/d_i exactly via the cut Gram matrix on the party."""
    mask = 1 << party
    side_idx, comp_idx, rows = _sparse_flattening(tensor, mask)
    row_keys = sorted(rows)
    col_keys = sorted({j for r in rows.values() for j in r})
    G: Dict[int, Dict[int, int]] = {i: {} for i in row_keys}
    for j in col_keys:
        active = [(i, rows[i][j]) for i in row_keys if j in rows[i]]
        for i, vi in active:
            for i2, v2 in active:
                G[i][i2] = G[i].get(i2, 0) + vi * v2
    trace = sum(G[i].get(i, 0) for i in row_keys)
    d = DIMS[party]
    # Full rank on a d-dimensional side means all d rows active.
    full = len(row_keys) == d
    diag = F(trace, d)
    is_identity = full and all(
        F(G[i].get(i2, 0)) == (diag if i == i2 else F(0))
        for i in row_keys
        for i2 in row_keys
    )
    return {
        "party": PARTIES[party],
        "mask": mask,
        "dim": d,
        "rank": _rank_int([[rows[i].get(j, 0) for j in col_keys] for i in row_keys]),
        "trace": trace,
        "gram_scalar_on_identity": str(diag),
        "all_rows_active": full,
        "rho_equals_identity_over_dim": bool(is_identity),
    }


# ---------------------------------------------------------------------------
# Five-subsystem factorization / subsystem-split rank
# ---------------------------------------------------------------------------

def _rank_generic_sparse(tensor: Dict[Tuple[int, ...], int], dims: Tuple[int, ...], side: List[int]) -> int:
    comp = [p for p in range(len(dims)) if p not in side]
    rows: Dict[int, Dict[int, int]] = {}
    for coords, amp in tensor.items():
        i = _full_index(coords, dims, side)
        j = _full_index(coords, dims, comp)
        rows.setdefault(i, {})[j] = rows.setdefault(i, {}).get(j, 0) + amp
    row_keys = sorted(rows)
    col_keys = sorted({j for r in rows.values() for j in r})
    M = [[rows[i].get(j, 0) for j in col_keys] for i in row_keys]
    return _rank_int(M)


def construction_caveat_audit() -> Dict[str, Any]:
    """Verify the honest caveat: splitting A=A1(x)A2 exposes M2/Delta4 and Bell."""
    T1 = tensor_T1()
    T2 = tensor_T2()
    five_dims = (4, 2, 4, 4, 2)  # A1, A2, B, C, D
    T1_5 = tensor_T1_five()
    T2_5 = tensor_T2_five()

    # Build products explicitly and compare after grouping A1,A2 -> A.
    M2 = tensor_M2()
    D4 = tensor_Delta4()
    Bell = tensor_Bell()
    prod1: Dict[Tuple[int, int, int, int, int], int] = {}
    for (a1, b, c), va in M2.items():
        for (a2, d), vb in Bell.items():
            prod1[(a1, a2, b, c, d)] = prod1.get((a1, a2, b, c, d), 0) + va * vb
    prod2: Dict[Tuple[int, int, int, int, int], int] = {}
    for (a1, b, c), va in D4.items():
        for (a2, d), vb in Bell.items():
            prod2[(a1, a2, b, c, d)] = prod2.get((a1, a2, b, c, d), 0) + va * vb

    def group_five(t5: Dict[Tuple[int, int, int, int, int], int]) -> Dict[Tuple[int, int, int, int], int]:
        out: Dict[Tuple[int, int, int, int], int] = {}
        for (a1, a2, b, c, d), v in t5.items():
            a = 2 * a1 + a2  # A=(A1,A2), A1 dim4, A2 dim2
            out[(a, b, c, d)] = out.get((a, b, c, d), 0) + v
        return out

    return {
        "split": "A = A1 (x) A2; five subsystems (A1,A2,B,C,D)",
        "seed_M2_equals_T1_5_prod": prod1 == T1_5,
        "seed_Delta4_equals_T2_5_prod": prod2 == T2_5,
        "grouping_5to4_T1_matches": group_five(T1_5) == T1,
        "grouping_5to4_T2_matches": group_five(T2_5) == T2,
        "subsystem_split": "{A1,B,C} | {A2,D}",
        "subsystem_flattening_rank_T1": _rank_generic_sparse(T1_5, five_dims, [0, 2, 3]),
        "subsystem_flattening_rank_T2": _rank_generic_sparse(T2_5, five_dims, [0, 2, 3]),
        "seed_support_sizes": {"M2": len(M2), "Delta4": len(D4), "Bell": len(Bell)},
        "note": (
            "Both 4-party tensors are connected at party level (all party-cut ranks > 1), "
            "but the 5-subsystem tensor factors across {A1,B,C}|{A2,D} with flattening rank 1 "
            "and equals the seed M2/Delta_4 tensor Bell. Splitting A reveals seed+Bell."
        ),
    }


# ---------------------------------------------------------------------------
# Exact ranks: T2 = 8; T1 >= 9 row-space obstruction; T1 <= 16 / <= 14
# ---------------------------------------------------------------------------

def row_space_obstruction() -> Dict[str, Any]:
    """Rigorous audit of the A|BCD row-space rank-one obstruction for T1."""
    T1 = tensor_T1()
    side_idx, comp_idx, rows = _sparse_flattening(T1, 1)  # A|BCD
    # Active rows = all 8 A coordinates; columns = B,C,D: (b,c,d) -> (b,c,d)
    a_keys = sorted(rows)
    if a_keys != list(range(8)):
        raise ValueError("unexpected active A rows")
    # Reconstruct each row as a dense 4x4x2 tensor slice array.
    row_slices: List[Dict[int, List[List[int]]]] = []
    for a in a_keys:
        slices = {q: [[0] * 4 for _ in range(4)] for q in (0, 1)}
        for col, val in rows[a].items():
            # col = ((b*4 + c)*2 + d)
            d = col % 2
            bc = col // 2
            c = bc % 4
            b = bc // 4
            slices[d][b][c] += val
        row_slices.append(slices)

    rank_M = _rank_int(
        [
            [rows[a].get(((b * 4 + c) * 2 + d), 0) for b in range(4) for c in range(4) for d in (0, 1)]
            for a in a_keys
        ]
    )

    # 1. Verify block structure diag(C_q, C_q) for every basis row and every slice.
    block_structure_ok = True
    basis_block_ranks: List[Dict[str, Any]] = []
    for idx, a in enumerate(a_keys):
        i = a // 4
        j = (a // 2) % 2
        q = a % 2
        for qq in (0, 1):
            mat = row_slices[idx][qq]
            for b in range(4):
                for c in range(4):
                    # B=(jB,kB), C=(kC,iC): block diagonal requires kB == kC
                    jB, kB = b // 2, b % 2
                    kC, iC = c // 2, c % 2
                    expected = 1 if (qq == q and kB == kC and jB == j and iC == i) else 0
                    if mat[b][c] != expected:
                        block_structure_ok = False
            rk = _rank_int(mat)
            if rk not in (0, 2):
                block_structure_ok = False
            if rk:
                basis_block_ranks.append({"a": a, "i": i, "j": j, "q": q, "slice_q": qq, "rank": rk})

    # 2. Symbolic polynomial certificate for arbitrary linear combinations.
    # Variables x_{i,j} = c_{i,j,q} for fixed q.
    var_index = {(0, 0): 0, (1, 0): 1, (0, 1): 2, (1, 1): 3}
    var_name = {(0, 0): "x_00", (1, 0): "x_10", (0, 1): "x_01", (1, 1): "x_11"}

    def p_var(i: int, j: int) -> Dict[Tuple[int, int, int, int], int]:
        e = [0, 0, 0, 0]
        e[var_index[(i, j)]] = 1
        return {tuple(e): 1}

    def p_add(p, q):
        out = dict(p)
        for m, c in q.items():
            out[m] = out.get(m, 0) + c
            if out[m] == 0:
                del out[m]
        return out

    def p_neg(p):
        return {m: -c for m, c in p.items()}

    def p_mul(p, q):
        out: Dict[Tuple[int, int, int, int], int] = {}
        for m1, c1 in p.items():
            for m2, c2 in q.items():
                m = tuple(a + b for a, b in zip(m1, m2))
                out[m] = out.get(m, 0) + c1 * c2
                if out[m] == 0:
                    del out[m]
        return out

    def p_det2(a, b, c, d):
        return p_add(p_mul(a, d), p_neg(p_mul(b, c)))

    def p_square(p):
        return p_mul(p, p)

    # Generic slice matrix S_q(x) with rows B=(jB,kB), cols C=(kC,iC).
    S_gen: List[List[Dict]] = []
    for b in range(4):
        row = []
        jB, kB = b // 2, b % 2
        for c in range(4):
            kC, iC = c // 2, c % 2
            row.append(p_var(iC, jB) if kB == kC else {})
        S_gen.append(row)

    minors = {
        "minor_rows01_cols02": p_det2(S_gen[0][0], S_gen[0][2], S_gen[1][0], S_gen[1][2]),
        "minor_rows01_cols13": p_det2(S_gen[0][1], S_gen[0][3], S_gen[1][1], S_gen[1][3]),
        "minor_rows23_cols02": p_det2(S_gen[2][0], S_gen[2][2], S_gen[3][0], S_gen[3][2]),
        "minor_rows23_cols13": p_det2(S_gen[2][1], S_gen[2][3], S_gen[3][1], S_gen[3][3]),
    }
    expect_squares = {
        "minor_rows01_cols02": p_square(p_var(0, 0)),
        "minor_rows01_cols13": p_square(p_var(1, 0)),
        "minor_rows23_cols02": p_square(p_var(0, 1)),
        "minor_rows23_cols13": p_square(p_var(1, 1)),
    }
    square_minor_certificate = all(minors[k] == expect_squares[k] for k in minors)
    det_C = p_det2(S_gen[0][0], S_gen[0][1], S_gen[2][0], S_gen[2][1])
    det_C_expected = p_add(
        p_mul(p_var(0, 0), p_var(1, 1)), p_neg(p_mul(p_var(1, 0), p_var(0, 1)))
    )
    det_C_ok = det_C == det_C_expected

    # Check the generic symbolic matrix evaluates to the actual slice matrices.
    eval_ok = True
    for idx, a in enumerate(a_keys):
        i = a // 4
        j = (a // 2) % 2
        q = a % 2
        for qq in (0, 1):
            for b in range(4):
                jB, kB = b // 2, b % 2
                for c in range(4):
                    kC, iC = c // 2, c % 2
                    # evaluate generic polynomial at c_{i,j,q}=1 if qq==q else 0,
                    # only one coefficient nonzero for basis row
                    poly = S_gen[b][c]
                    val = 0
                    for mon, coef in poly.items():
                        term = coef
                        for e, (ii, jj) in zip(mon, [(0, 0), (1, 0), (0, 1), (1, 1)]):
                            term *= (1 if (qq == q and ii == i and jj == j) else 0) ** e
                        val += term
                    if val != row_slices[idx][qq][b][c]:
                        eval_ok = False

    # Direct sum over D-slices: each basis row lives in exactly one q-slice.
    direct_sum_ok = all(
        all(row_slices[idx][qq][b][c] == 0
            for qq in (0, 1) if qq != (a_keys[idx] % 2)
            for b in range(4) for c in range(4))
        for idx in range(len(a_keys))
    )

    no_rank_one = (
        rank_M == 8
        and block_structure_ok
        and square_minor_certificate
        and det_C_ok
        and eval_ok
        and direct_sum_ok
    )

    # T1 rank upper bounds: support 16 and explicit Strassen 7 x Bell 2 = 14.
    support = T1
    support_terms = [{(a, b, c, d): v} for (a, b, c, d), v in support.items()]
    support_reconstruct = _sum_rank_one_terms(support_terms)
    support_upper_ok = len(support_terms) == 16 and support_reconstruct == T1

    strassen_terms = _strassen_m2_terms()
    m2_check = _sum_rank_one_terms_3(strassen_terms) == tensor_M2()
    lifted_terms = _lift_m2_terms_with_bell(strassen_terms)
    lifted_reconstruct = _sum_rank_one_terms(lifted_terms)
    tighter_upper_ok = (
        m2_check
        and len(strassen_terms) == 7
        and len(lifted_terms) == 14
        and lifted_reconstruct == T1
    )

    return {
        "mask": 1,
        "cut_label": "A|BCD",
        "A_row_rank": rank_M,
        "basis_row_count": len(a_keys),
        "row_slices": "8 basis rows; slice for D=q is block_diag(C_q,C_q)",
        "block_structure_ok": bool(block_structure_ok),
        "basis_nonzero_block_ranks": basis_block_ranks,
        "symbolic_slice_certificate": {
            "variables": {str(k): v for k, v in var_name.items()},
            "matrix_entries": [
                [(_poly_to_str(S_gen[b][c], var_name)) for c in range(4)]
                for b in range(4)
            ],
            "square_minors_equal_variable_squares": bool(square_minor_certificate),
            "minor_expressions": {k: _poly_to_str(v, var_name) for k, v in minors.items()},
            "det_C_expression": _poly_to_str(det_C, var_name),
            "det_C_ok": bool(det_C_ok),
            "basis_evaluation_matches_actual_slices": bool(eval_ok),
            "direct_sum_over_D_slices": bool(direct_sum_ok),
            "conclusion": (
                "For every q the D=q B-C slice of an arbitrary row-space element is "
                "block_diag(C_q,C_q). The 2x2 minors include x_00^2, x_10^2, x_01^2, "
                "x_11^2; over any field (including C) rank <= 1 forces C_q=0. Thus "
                "every nonzero row-space element has some nonzero slice of rank >=2 "
                "and no nonzero rank-one b(x)c(x)d lies in the row space."
            ),
        },
        "no_nonzero_rank_one_in_row_space": bool(no_rank_one),
        "rank8_decomposition_soundness": {
            "flattening_rank_equals_8": rank_M == 8,
            "rank8_forces_8_independent_m_and_a": True,
            "reason_rows_span": (
                "If T1=sum_{l=1}^8 a_l (x) m_l with m_l rank-one, flattening "
                "M=U V^T with 8 columns/rows; rank(M)=8 forces rank(U)=rank(V)=8. "
                "Thus {a_l} and {m_l} are independent, rowspace(M)=span{m_l} "
                "(both dimension 8), so every nonzero m_l lies in rowspace(M). "
                "Rank-one m_l cannot lie there; contradiction."
            ),
            "zero_or_empty_term_loophole": (
                "A zero a_l or m_l makes the term zero, leaving <=7 rank-one terms "
                "and rank(M)<=7<8. Empty/zero matrices/cuts do not occur: T1 is "
                "nonzero, all cut dimensions are positive, and any nonzero m=b(x)c(x)d "
                "has at least one nonzero D-slice."
            ),
            "field_C_loophole": (
                "The polynomial minor certificate has integer coefficients and only "
                "uses that a field has no nonzero nilpotents; it holds over C (also Q, "
                "and any characteristic). Rank inequalities are field-independent."
            ),
            "conclusion": "No rank-8 decomposition; R(T1) >= 9.",
        },
        "upper_bounds": {
            "support_16_verified": bool(support_upper_ok),
            "support_terms": len(support_terms),
            "strassen7_times_bell2_14_verified": bool(tighter_upper_ok),
            "strassen_terms": len(strassen_terms),
            "lifted_terms": len(lifted_terms),
            "m2_seed_decomposition_verified": bool(m2_check),
        },
        "rank_interval_T1": [9, 14],
        "target_claim_rank_upper_16_verified": bool(support_upper_ok),
        "target_rank_interval_9_16_still_open_narrowed_to_9_14": dict(
            target=[9, 16], audit_interval=[9, 14]
        ),
    }


def _poly_to_str(p: Dict[Tuple[int, int, int, int], int], var_name) -> str:
    if not p:
        return "0"
    order = [(0, 0), (1, 0), (0, 1), (1, 1)]
    parts = []
    for mon, coef in sorted(p.items()):
        subs = []
        for e, key in zip(mon, order):
            if e == 1:
                subs.append(var_name[key])
            elif e > 1:
                subs.append(f"{var_name[key]}^{e}")
        term = "*".join(subs) if subs else "1"
        parts.append(f"{coef}*{term}" if subs else str(coef))
    return " + ".join(parts)


def _sum_rank_one_terms(terms: List[Dict[Tuple[int, int, int, int], F]]) -> Dict[Tuple[int, int, int, int], F]:
    out: Dict[Tuple[int, int, int, int], F] = {}
    for term in terms:
        for k, v in term.items():
            out[k] = out.get(k, F(0)) + F(v)
    return {k: v for k, v in out.items() if v != 0}


def _sum_rank_one_terms_3(terms: List[Tuple[Dict[int, F], Dict[int, F], Dict[int, F]]]) -> Dict[Tuple[int, int, int], F]:
    out: Dict[Tuple[int, int, int], F] = {}
    for u, v, w in terms:
        for a, ca in u.items():
            for b, cb in v.items():
                for c, cc in w.items():
                    key = (a, b, c)
                    out[key] = out.get(key, F(0)) + ca * cb * cc
    return {k: v for k, v in out.items() if v != 0}


def _strassen_m2_terms() -> List[Tuple[Dict[int, F], Dict[int, F], Dict[int, F]]]:
    """Explicit exact integer Strassen 7-term decomposition of M2."""
    U = [
        {(0, 0): 1, (1, 1): 1},
        {(1, 0): 1, (1, 1): 1},
        {(0, 0): 1},
        {(1, 1): 1},
        {(0, 0): 1, (0, 1): 1},
        {(1, 0): 1, (0, 0): -1},
        {(0, 1): 1, (1, 1): -1},
    ]
    V = [
        {(0, 0): 1, (1, 1): 1},
        {(0, 0): 1},
        {(0, 1): 1, (1, 1): -1},
        {(1, 0): 1, (0, 0): -1},
        {(1, 1): 1},
        {(0, 0): 1, (0, 1): 1},
        {(1, 0): 1, (1, 1): 1},
    ]

    def ci(i, k):
        return 2 * k + i  # C coordinate (k,i) for output entry (i,k)

    W = [
        {ci(0, 0): 1, ci(1, 1): 1},
        {ci(1, 0): 1, ci(1, 1): -1},
        {ci(0, 1): 1, ci(1, 1): 1},
        {ci(0, 0): 1, ci(1, 0): 1},
        {ci(0, 0): -1, ci(0, 1): 1},
        {ci(1, 1): 1},
        {ci(0, 0): 1},
    ]
    A = [{2 * i + j: F(c) for (i, j), c in d.items()} for d in U]
    B = [{2 * j + k: F(c) for (j, k), c in d.items()} for d in V]
    C = [{pack: F(c) for pack, c in d.items()} for d in W]
    return list(zip(A, B, C))


def _lift_m2_terms_with_bell(
    terms: List[Tuple[Dict[int, F], Dict[int, F], Dict[int, F]]]
) -> List[Dict[Tuple[int, int, int, int], F]]:
    """T1 = M2 (x) Bell; 7*2 terms with A=(A1,A2) packed 2*a1+a2."""
    out: List[Dict[Tuple[int, int, int, int], F]] = []
    for u, v, w in terms:
        for q in (0, 1):
            term: Dict[Tuple[int, int, int, int], F] = {}
            for a1, ca in u.items():
                for b, cb in v.items():
                    for c, cc in w.items():
                        a = 2 * a1 + q
                        term[(a, b, c, q)] = term.get((a, b, c, q), F(0)) + ca * cb * cc
            out.append({k: vv for k, vv in term.items() if vv != 0})
    return out


# ---------------------------------------------------------------------------
# Restriction / GL / LU
# ---------------------------------------------------------------------------

def restriction_equivalence_audit(profiles_T1: Dict[str, Any], profiles_T2: Dict[str, Any], rank_audit: Dict[str, Any]) -> Dict[str, Any]:
    singleton_masks = [1, 2, 4, 8]
    singleton_ranks_T1 = [profiles_T1[str(m)]["rank"] for m in singleton_masks]
    singleton_ranks_T2 = [profiles_T2[str(m)]["rank"] for m in singleton_masks]
    concise_T1 = singleton_ranks_T1 == list(DIMS)
    concise_T2 = singleton_ranks_T2 == list(DIMS)
    from fractions import Fraction as _F
    _ = _F
    rank_T2 = 8
    rank_T1_low = rank_audit["T1"]["rank_interval_T1"][0]
    rank_T1_high = rank_audit["T1"]["rank_interval_T1"][1]
    return {
        "local_dims": list(DIMS),
        "singleton_flattening_ranks": {
            "T1": singleton_ranks_T1,
            "T2": singleton_ranks_T2,
        },
        "concise_T1": bool(concise_T1),
        "concise_T2": bool(concise_T2),
        "concise": bool(concise_T1 and concise_T2),
        "restriction_lemma": (
            "If S=(M_A(x)M_B(x)M_C(x)M_D)T with equal local dimensions and S,T concise, "
            "then rank(S_i)=dim_i <= rank(M_i) <= dim_i for every party i, so every M_i "
            "is invertible and S,T are GL-equivalent; in particular R(S)=R(T)."
        ),
        "rank_gap": {
            "R_T2": rank_T2,
            "R_T1_lower": rank_T1_low,
            "R_T1_upper": rank_T1_high,
        },
        "restriction_T1_le_T2": False,
        "restriction_T2_le_T1": False,
        "restriction_incomparable": True,
        "GL_equivalent": False,
        "LU_equivalent": False,
        "norm_sq": {"T1": 16, "T2": 8},
        "reason_GL_LU": (
            "GL maps preserve tensor rank; R(T2)=8 while R(T1)>=9. LU is a subgroup of GL; "
            "also ||T1||^2=16 != 8=||T2||^2 (unitary maps preserve norm exactly)."
        ),
    }


# ---------------------------------------------------------------------------
# Graph tensor and T_lq / laminar blind audit
# ---------------------------------------------------------------------------

GRAPH_EDGES = {
    ("A", "B"): 2,
    ("A", "C"): 2,
    ("A", "D"): 2,
    ("B", "C"): 2,
    ("B", "D"): 1,
    ("C", "D"): 1,
}


def _graph_tensor(
    edge_dims: Dict[Tuple[str, str], int],
    vertex_orders: Dict[str, List[Tuple[str, str]]],
) -> Dict[Tuple[int, int, int, int], int]:
    """Graph tensor of weighted graph G: product over edges of dim-n_e EPR pairs.

    A vertex local basis is ordered by vertex_orders[v]; its dimension is the
    product of incident edge dimensions.
    """
    edges = sorted(edge_dims)
    ranges = [range(edge_dims[e]) for e in edges]
    out: Dict[Tuple[int, int, int, int], int] = {}
    for vals in product(*ranges):
        assign = dict(zip(edges, vals))
        coords = []
        for v in PARTIES:
            val = 0
            for e in vertex_orders[v]:
                n = edge_dims[e]
                val = val * n + assign[e]
            coords.append(val)
        key = tuple(coords)
        out[key] = out.get(key, 0) + 1
    return out


def graph_and_Tlq_audit(
    T1: Dict[Tuple[int, int, int, int], int],
    T2: Dict[Tuple[int, int, int, int], int],
    profiles_T1: Dict[str, Any],
    profiles_T2: Dict[str, Any],
    rank_audit: Dict[str, Any],
) -> Dict[str, Any]:
    # Natural incident-edge ordering matching the definitions of T1.
    vertex_orders = {
        "A": [("A", "C"), ("A", "B"), ("A", "D")],  # (i,j,q)
        "B": [("A", "B"), ("B", "C")],               # (j,k)
        "C": [("B", "C"), ("A", "C")],               # (k,i)
        "D": [("A", "D")],                           # q
    }
    Gt = _graph_tensor(GRAPH_EDGES, vertex_orders)
    equals_T1 = Gt == T1

    # Cut-rank formula r(S)=product crossing edge dims.
    def crossing_product(mask: int) -> int:
        prod = 1
        for (u, v), n in GRAPH_EDGES.items():
            iu = PARTIES.index(u)
            iv = PARTIES.index(v)
            if ((mask >> iu) & 1) != ((mask >> iv) & 1):
                prod *= n
        return prod

    formula_matches = all(
        crossing_product(m) == profiles_T1[str(m)]["rank"] for m in range(1, 15)
    )

    # Reconstruct graph from labeled cut ranks using B """r({i})r({j})/r({ij})=n_ij^2.
    def rank_of_subset(sub_mask: int) -> int:
        return profiles_T1[str(sub_mask)]["rank"]

    def exact_sqrt_fraction(x: F) -> F:
        num = x.numerator
        den = x.denominator
        if num < 0 or isqrt(num) ** 2 != num or isqrt(den) ** 2 != den:
            raise ValueError(f"non-square cut-rank ratio {x}")
        return F(isqrt(num), isqrt(den))

    reconstructed: Dict[str, Any] = {}
    all_integer = True
    for i in range(4):
        for j in range(i + 1, 4):
            ri = rank_of_subset(1 << i)
            rj = rank_of_subset(1 << j)
            rij = rank_of_subset((1 << i) | (1 << j))
            n2 = F(ri * rj, rij)
            n = exact_sqrt_fraction(n2)
            key = PARTIES[i] + PARTIES[j]
            reconstructed[key] = str(n)
            if n.denominator != 1:
                all_integer = False
    reconstructed_ints = {k: int(F(v)) for k, v in reconstructed.items()}
    matches_graph_edges = all(
        reconstructed_ints[u + v] == GRAPH_EDGES[(u, v)]
        for (u, v) in GRAPH_EDGES
    )

    # T2 support code: compute support bit masks in coordinate bits (A:3,B:2,C:2,D:1).
    def bits_of_coords(coords: Tuple[int, int, int, int]) -> int:
        a, b, c, d = coords
        # bits vary fastest at the last coordinate in each party's standard packing.
        bits = [
            (a >> 2) & 1, (a >> 1) & 1, a & 1,
            (b >> 1) & 1, b & 1,
            (c >> 1) & 1, c & 1,
            d & 1,
        ]
        val = 0
        for k, bit in enumerate(bits):
            if bit:
                val |= 1 << k
        return val

    code_T2 = sorted(bits_of_coords(c) for c in T2)
    # Verify linear subspace and enumerate nonzero codeword Hamming weights.
    basis: List[int] = []
    span = {0}
    for v in code_T2:
        new = set(span)
        for s in span:
            new.add(s ^ v)
        if len(new) > len(span):
            basis.append(v)
            span = new
    support_is_linear = span == set(code_T2) and len(code_T2) == (1 << len(basis))
    nonzero_weights = sorted(
        bin(v).count("1") for v in code_T2 if v != 0
    )
    # A graph tensor on a simple weighted graph has a basis of dim E weight-2
    # generators with pairwise disjoint coordinate supports.  T2's support code
    # has only one weight-2 nonzero vector (the q generator) and weight-3
    # generators, so it cannot be such an edge code.
    weight_two_count = sum(1 for w in nonzero_weights if w == 2)
    support_code_not_graph = not (
        support_is_linear and weight_two_count >= len(basis) and len(basis) == 3
    )

    # Flat-cut lemma: all cuts flat => in T_lq, laminar functionals depend only
    # on labeled cut ranks and coincide for T1,T2.
    flat_all_T1 = all(profiles_T1[str(m)]["flat"] for m in range(1, 15))
    flat_all_T2 = all(profiles_T2[str(m)]["flat"] for m in range(1, 15))
    profile_matched = all(
        profiles_T1[str(m)]["rank"] == profiles_T2[str(m)]["rank"]
        and profiles_T1[str(m)]["flat"] == profiles_T2[str(m)]["flat"]
        and profiles_T1[str(m)]["normalized_nonzero_eigenvalue"]
        == profiles_T2[str(m)]["normalized_nonzero_eigenvalue"]
        and profiles_T1[str(m)]["zero_multiplicity_S"]
        == profiles_T2[str(m)]["zero_multiplicity_S"]
        and profiles_T1[str(m)]["zero_multiplicity_comp"]
        == profiles_T2[str(m)]["zero_multiplicity_comp"]
        for m in range(1, 15)
    )

    # Laminar subsets over 7 unordered bipartitions (masks 1..7).
    def laminar_pair(m1: int, m2: int) -> bool:
        for a in (m1, FULL_MASK ^ m1):
            for b in (m2, FULL_MASK ^ m2):
                if a and b and (a & ~b) == 0:
                    return True
        return False

    crossing_pairs = [
        (m1, m2)
        for m1 in range(1, 8)
        for m2 in range(m1 + 1, 8)
        if not laminar_pair(m1, m2)
    ]
    laminar_subsets = 0
    nonlaminar_subsets = 0
    for s in range(1 << 7):
        chosen = [i + 1 for i in range(7) if (s >> i) & 1]
        ok = True
        for i in range(len(chosen)):
            for j in range(i + 1, len(chosen)):
                if not laminar_pair(chosen[i], chosen[j]):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            laminar_subsets += 1
        else:
            nonlaminar_subsets += 1

    # Exact laminar functional values for uniform weights on every laminar subset.
    # log2 r_b is integral here because r_b in {2,4,8}; F=2^{sum theta log2 r}.
    def log2_rank(r: int) -> int:
        k = 0
        x = 1
        while x < r:
            x *= 2
            k += 1
        if x != r:
            raise ValueError("rank not power of two")
        return k

    # Use a common representative: for each laminar subset, uniform theta.
    # Record equality of exponents for T1/T2 (identical rank profile).
    all_laminar_values_equal = True
    sample_values = []
    for s in range(1 << 7):
        chosen = [i + 1 for i in range(7) if (s >> i) & 1]
        ok = True
        for i in range(len(chosen)):
            for j in range(i + 1, len(chosen)):
                if not laminar_pair(chosen[i], chosen[j]):
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        if not chosen:
            continue
        exps = []
        for m in chosen:
            exps.append(log2_rank(profiles_T1[str(m)]["rank"]))
        # uniform theta = 1/|chosen| gives exponent sum exps / |chosen|
        # depends only on the labeled rank profile, identical for T1 and T2.
        if flat_all_T1 and flat_all_T2 and profile_matched:
            pass
        else:
            all_laminar_values_equal = False
        if len(sample_values) < 5:
            sample_values.append(
                {
                    "subset_masks": chosen,
                    "uniform_exponent_sum_log2": sum(exps),
                    "subset_size": len(chosen),
                }
            )

    # Direct check of T1 graph-tensor inclusion in T_lq (Botero et al. Prop 4.12
    # + semiring, graph tensors in T_lq).  T2 inclusion follows from flat lemma.
    T1_in_Tlq = bool(equals_T1 and flat_all_T1)
    T2_in_Tlq = bool(flat_all_T2)

    return {
        "graph": {
            "edge_weights": {u + v: n for (u, v), n in GRAPH_EDGES.items()},
            "vertex_dims": {
                v: str(math_prod(GRAPH_EDGES[e] for e in GRAPH_EDGES if v in e))
                for v in PARTIES
            },
            "vertex_incident_edge_orders": {
                v: ["".join(e) for e in orders] for v, orders in vertex_orders.items()
            },
            "graph_tensor_equals_T1_exact": bool(equals_T1),
            "graph_cut_rank_formula_matches_all_14_ordered_cuts": bool(formula_matches),
            "reconstructed_edge_weights_from_labeled_cut_ranks": reconstructed,
            "reconstructed_weights_match": bool(matches_graph_edges and all_integer),
            "unique_graph_tensor_for_B": True,
            "uniqueness_reason": (
                "n_ij^2 = r({i}) r({j}) / r({ij}) determines every edge weight from the "
                "labeled cut-rank function; distinct graph tensors cannot share B. "
                "Within-vertex incident-edge ordering is only a local basis permutation."
            ),
        },
        "T2_graph_status": {
            "support_size": len(T2),
            "support_is_binary_linear_subspace": bool(support_is_linear),
            "support_code_basis_dim": len(basis),
            "nonzero_codeword_hamming_weights": nonzero_weights,
            "weight_two_nonzero_codeword_count": weight_two_count,
            "support_code_excludes_graph_edge_code": bool(support_code_not_graph),
            "B_matched_graph_tensor_is_T1": bool(matches_graph_edges),
            "rank_T2": 8,
            "rank_T1_lower": rank_audit["T1"]["rank_interval_T1"][0],
            "GL_equivalent_to_graph_tensor": False,
            "reason_not_GL_equivalent": (
                "Any graph tensor with B(T2) must have the reconstructed weights and "
                "therefore be the graph tensor equal to T1 (up to local basis permutation), "
                "whose rank is >=9; GL maps preserve tensor rank, while R(T2)=8. "
                "In the given basis the support code also has weight-3 generators, not a "
                "disjoint weight-2 edge code."
            ),
        },
        "T_lq_and_flat_lemma": {
            "flat_all_14_ordered_T1": bool(flat_all_T1),
            "flat_all_14_ordered_T2": bool(flat_all_T2),
            "matched_complete_ordered_profiles": bool(profile_matched),
            "flat_cut_lemma_statement": (
                "If every nontrivial bipartition marginal of nonzero psi is flat "
                "(rho_S = projector/r_S with entropy log2 r_S), then for every laminar "
                "theta: F^theta(psi)=F_theta(psi)=2^{sum_b theta(b) log2 r_b} "
                "= prod_b r_b^{theta(b)}. Hence psi is in T_lq and every laminar quantum "
                "functional depends only on the labeled cut-rank profile."
            ),
            "flat_cut_lemma_argument": (
                "Lower: for any local invertible filter A, rank(rho_S(A psi)) <= "
                "rank(flattening_S(psi)) = r_S, so H_S(A psi) <= log2 r_S; at A=1 "
                "flatness gives equality. Upper: any admissible Young diagram λ^(b) with "
                "(prod_b P_{λ^(b)}) psi^{tensor n} != 0 individually has P_{λ^(b)} "
                "psi^{tensor n} != 0; psi^{tensor n} lies in W_S^{tensor n} where "
                "W_S=supp(rho_S) has dimension r_S, so the S_n-type λ^(b) has at most "
                "r_S rows and H(λ^(b)/n) <= log2 r_S. Since F_theta <= F^theta, equality."
            ),
            "T1_in_T_lq": T1_in_Tlq,
            "T2_in_T_lq": T2_in_Tlq,
            "T1_in_T_lq_source": (
                "T1 is a graph tensor; graph tensors lie in T_lq by Botero et al. "
                "arXiv:2604.18283v2 Sec. 1.2 / Proposition 4.12 (plus semiring Prop. 4.2)."
            ),
            "laminar_bipartition_count": 7,
            "crossing_pairs": [list(p) for p in crossing_pairs],
            "crossing_pair_count": len(crossing_pairs),
            "laminar_subsets": laminar_subsets,
            "nonlaminar_subsets": nonlaminar_subsets,
            "laminar_functionals_blind": bool(
                flat_all_T1 and flat_all_T2 and profile_matched and all_laminar_values_equal
            ),
            "sample_laminar_values": sample_values,
            "conclusion": (
                "T1 and T2 both lie in T_lq; every laminar quantum functional (including "
                "all singleton ones) takes the same value on T1 and T2, determined only "
                "by the labeled cut-rank profile [A,B,C,D,AB,AC,BC] = [8,4,4,2,8,8,4]. "
                "No laminar quantum functional separates the pair."
            ),
        },
    }


# ---------------------------------------------------------------------------
# General all-n>=4 family T1_m / T2_m (m = n-3) independent audit
# ---------------------------------------------------------------------------

def family_dims(m: int) -> Tuple[int, ...]:
    return (4 * (2 ** m), 4, 4) + (2,) * m


def _bits_tuple_from_int(val: int, m: int) -> Tuple[int, ...]:
    return tuple((val >> (m - 1 - r)) & 1 for r in range(m))


def _qpack_from_bits(qbits: Tuple[int, ...]) -> int:
    val = 0
    for bit in qbits:
        val = 2 * val + bit
    return val


def tensor_family_T1(m: int) -> Dict[Tuple[int, ...], int]:
    """T1_m = M2(A1,B,C) (x) Bell(A2,D1) (x) ... (x) Bell(A_{m+1},D_m), grouped A.

    Party order is (A,B,C,D_1,...,D_m).  A=(i,j,q_1,...,q_m) is packed as
    a = (2*i+j)*2^m + qpack, matching the m=1 definition a = 4*i+2*j+q at m=1.
    """
    t: Dict[Tuple[int, ...], int] = {}
    two_m = 2 ** m
    for i, j, k in product((0, 1), repeat=3):
        a1 = 2 * i + j
        b = 2 * j + k
        c = 2 * k + i
        for qbits in product((0, 1), repeat=m):
            a = a1 * two_m + _qpack_from_bits(qbits)
            coords = (a, b, c) + qbits
            t[coords] = t.get(coords, 0) + 1
    return t


def tensor_family_T2(m: int) -> Dict[Tuple[int, ...], int]:
    """T2_m = Delta_4(A1,B,C) (x) Bell(A2,D1) (x) ... (x) Bell(A_{m+1},D_m)."""
    t: Dict[Tuple[int, ...], int] = {}
    two_m = 2 ** m
    for i in range(4):
        for qbits in product((0, 1), repeat=m):
            a = i * two_m + _qpack_from_bits(qbits)
            coords = (a, i, i) + qbits
            t[coords] = t.get(coords, 0) + 1
    return t


def family_cut_rank_formula(mask: int, m: int) -> Dict[str, int]:
    """r_m(S) = r0(S) * 2^{b(S)} for both T1_m and T2_m."""
    sA = (mask >> 0) & 1
    sB = (mask >> 1) & 1
    sC = (mask >> 2) & 1
    r0 = 1 if (sA == sB == sC) else 4
    bells = sum(1 for r in range(m) if ((mask >> (3 + r)) & 1) != sA)
    return {"rank": r0 * (2 ** bells), "seed_rank": r0, "separated_bells": bells}


def _nparty_flattening(tensor, dims, mask):
    n = len(dims)
    side = [p for p in range(n) if (mask >> p) & 1]
    comp = [p for p in range(n) if not ((mask >> p) & 1)]
    dim_s = 1
    for p in side:
        dim_s *= dims[p]
    dim_c = 1
    for p in comp:
        dim_c *= dims[p]
    rows: Dict[int, Dict[int, int]] = {}
    for coords, amp in tensor.items():
        i = 0
        for p in side:
            i = i * dims[p] + coords[p]
        j = 0
        for p in comp:
            j = j * dims[p] + coords[p]
        row = rows.setdefault(i, {})
        row[j] = row.get(j, 0) + amp
    return side, comp, rows, dim_s, dim_c


def _nparty_flattening_rank(tensor, dims, mask) -> int:
    _, _, rows, _, _ = _nparty_flattening(tensor, dims, mask)
    row_keys = sorted(rows)
    col_keys = sorted({j for r in rows.values() for j in r})
    if not row_keys or not col_keys:
        return 0
    M = [[rows[i].get(j, 0) for j in col_keys] for i in row_keys]
    return _rank_int(M)


def nparty_cut_profile(tensor, dims, mask) -> Dict[str, Any]:
    """Exact generic n-party flattening rank/Gram/flatness profile."""
    side, comp, rows, dim_s, dim_c = _nparty_flattening(tensor, dims, mask)
    row_keys = sorted(rows)
    col_keys = sorted({j for r in rows.values() for j in r})
    if not row_keys or not col_keys:
        raise ValueError(f"zero cut for mask {mask}")
    M_active = [[rows[i].get(j, 0) for j in col_keys] for i in row_keys]
    rank_M = _rank_int(M_active)
    G = [[0] * len(row_keys) for _ in row_keys]
    for j in col_keys:
        active = [(ridx, rows[i][j]) for ridx, i in enumerate(row_keys) if j in rows[i]]
        for r1, v1 in active:
            for r2, v2 in active:
                G[r1][r2] += v1 * v2
    trace = sum(G[i][i] for i in range(len(row_keys)))
    norm_sq = sum(v * v for v in tensor.values())
    if trace != norm_sq:
        raise ValueError("trace of Gram matrix must equal tensor norm squared")
    if trace == 0:
        raise ValueError("zero Gram trace")
    rank_G = _rank_int(G)
    if rank_G != rank_M:
        raise ValueError("rank(M) and rank(G) disagree")
    r = rank_M
    tr_G2 = sum(
        G[i][j] * G[i][j]
        for i in range(len(row_keys))
        for j in range(len(row_keys))
    )
    # Exact PSD flatness certificate: for G=MM^T, r*tr(G^2) == tr(G)^2 iff
    # all nonzero eigenvalues equal tr(G)/r (Cauchy-Schwarz equality).
    flat_trace = bool(r * tr_G2 == trace * trace)
    flat_identity = True
    for i in range(len(row_keys)):
        for j in range(len(row_keys)):
            g2 = 0
            for k in range(len(row_keys)):
                g2 += G[i][k] * G[k][j]
            if r * g2 != trace * G[i][j]:
                flat_identity = False
                break
        if not flat_identity:
            break
    flat = bool(flat_trace and flat_identity)
    gram_scalar_identity = False
    if r == len(row_keys) == dim_s:
        gram_scalar_identity = all(
            (r * G[i][j] == trace) if i == j else (G[i][j] == 0)
            for i in range(r)
            for j in range(r)
        )
    return {
        "mask": mask,
        "side_parties": side,
        "comp_parties": comp,
        "dim_S": dim_s,
        "dim_comp": dim_c,
        "active_rows": len(row_keys),
        "active_cols": len(col_keys),
        "rank": r,
        "rank_M": rank_M,
        "rank_G": rank_G,
        "trace": trace,
        "norm_sq": norm_sq,
        "flat": flat,
        "flatness_trace_certificate": flat_trace,
        "gram_flatness_identity": bool(flat_identity),
        "normalized_nonzero_eigenvalue": str(F(1, r)),
        "zero_multiplicity_S": dim_s - r,
        "zero_multiplicity_comp": dim_c - r,
        "full_rank_side_gram_scalar_identity": bool(gram_scalar_identity),
    }


_FOUR_VAR_ORDER = [(0, 0), (1, 0), (0, 1), (1, 1)]
_FOUR_VAR_NAME = {(0, 0): "x_00", (1, 0): "x_10", (0, 1): "x_01", (1, 1): "x_11"}
_FOUR_VAR_INDEX = {(0, 0): 0, (1, 0): 1, (0, 1): 2, (1, 1): 3}


def _p_add(p, q):
    out = dict(p)
    for mon, coef in q.items():
        out[mon] = out.get(mon, 0) + coef
        if out[mon] == 0:
            del out[mon]
    return out


def _p_neg(p):
    return {m: -c for m, c in p.items()}


def _p_mul(p, q):
    out = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            mon = tuple(a + b for a, b in zip(m1, m2))
            out[mon] = out.get(mon, 0) + c1 * c2
            if out[mon] == 0:
                del out[mon]
    return out


def _p_var4(i: int, j: int):
    e = [0, 0, 0, 0]
    e[_FOUR_VAR_INDEX[(i, j)]] = 1
    return {tuple(e): 1}


def _p_det2(a, b, c, d):
    return _p_add(_p_mul(a, d), _p_neg(_p_mul(b, c)))


def _p_square(p):
    return _p_mul(p, p)


def _p_eval4(poly, coeffs) -> int:
    total = 0
    for mon, coef in poly.items():
        term = coef
        for idx, exp in enumerate(mon):
            if exp:
                term *= coeffs[idx] ** exp
        total += term
    return total


def general_row_space_certificate(m: int, a_rank: int) -> Dict[str, Any]:
    """Generalized A|rest row-space rank-one obstruction for T1_m.

    Rows are indexed by A=(i,j,q), q in {0,1}^m.  For each fixed q the B-C
    block of an arbitrary row-space element is diag(C_q,C_q) (up to row order)
    with C_q = [[c_{00,q}, c_{10,q}], [c_{01,q}, c_{11,q}]]; all four square
    2x2 minors x_{ij,q}^2 and det(C_q) are verified as exact polynomial
    identities over Z[x_00,x_10,x_01,x_11] for every q.  A nonzero rank-one
    b(x)c(x)d has some nonzero D-slice of rank <=1, impossible.
    """
    dims = family_dims(m)
    T1m = tensor_family_T1(m)
    _, _, rows, _, _ = _nparty_flattening(T1m, dims, 1)
    a_keys = sorted(rows)
    two_m = 2 ** m
    basis_rows_match = a_keys == list(range(4 * two_m))
    block_structure_ok = True
    direct_sum_ok = True
    block_ranks_ok = True
    actual_slices: Dict[Tuple[int, int], List[List[int]]] = {}
    for a in a_keys:
        a1 = a // two_m
        qpack = a % two_m
        i = a1 // 2
        j = a1 % 2
        slices = {qq: [[0] * 4 for _ in range(4)] for qq in range(two_m)}
        for col, val in rows[a].items():
            qcol = col % two_m
            rem = col // two_m
            c = rem % 4
            b = rem // 4
            slices[qcol][b][c] += val
        for qq in range(two_m):
            mat = slices[qq]
            actual_slices[(a, qq)] = mat
            nz = [(b, c, mat[b][c]) for b in range(4) for c in range(4) if mat[b][c] != 0]
            if qq != qpack:
                if nz:
                    block_structure_ok = False
                    direct_sum_ok = False
            else:
                for b in range(4):
                    for c in range(4):
                        jB, kB = b // 2, b % 2
                        kC, iC = c // 2, c % 2
                        expected = 1 if (kB == kC and jB == j and iC == i) else 0
                        if mat[b][c] != expected:
                            block_structure_ok = False
                rk = _rank_int(mat)
                if rk not in (0, 2, 4):
                    block_ranks_ok = False
    all_square = True
    all_det = True
    all_eval = True
    per_q: Dict[str, Any] = {}
    for qq in range(two_m):
        S_gen: List[List[Dict]] = []
        for b in range(4):
            row = []
            jB, kB = b // 2, b % 2
            for c in range(4):
                kC, iC = c // 2, c % 2
                row.append(_p_var4(iC, jB) if kB == kC else {})
            S_gen.append(row)
        minors = {
            "minor_rows01_cols02": _p_det2(S_gen[0][0], S_gen[0][2], S_gen[1][0], S_gen[1][2]),
            "minor_rows01_cols13": _p_det2(S_gen[0][1], S_gen[0][3], S_gen[1][1], S_gen[1][3]),
            "minor_rows23_cols02": _p_det2(S_gen[2][0], S_gen[2][2], S_gen[3][0], S_gen[3][2]),
            "minor_rows23_cols13": _p_det2(S_gen[2][1], S_gen[2][3], S_gen[3][1], S_gen[3][3]),
        }
        expect = {
            "minor_rows01_cols02": _p_square(_p_var4(0, 0)),
            "minor_rows01_cols13": _p_square(_p_var4(1, 0)),
            "minor_rows23_cols02": _p_square(_p_var4(0, 1)),
            "minor_rows23_cols13": _p_square(_p_var4(1, 1)),
        }
        sq_ok = all(minors[k] == expect[k] for k in minors)
        det_C = _p_det2(S_gen[0][0], S_gen[0][1], S_gen[2][0], S_gen[2][1])
        det_ok = det_C == _p_add(
            _p_mul(_p_var4(0, 0), _p_var4(1, 1)),
            _p_neg(_p_mul(_p_var4(1, 0), _p_var4(0, 1))),
        )
        eval_ok = True
        for a in a_keys:
            a1 = a // two_m
            qpack = a % two_m
            i = a1 // 2
            j = a1 % 2
            coeffs = [0, 0, 0, 0]
            if qpack == qq:
                coeffs[_FOUR_VAR_INDEX[(i, j)]] = 1
            mat = actual_slices[(a, qq)]
            for b in range(4):
                for c in range(4):
                    if _p_eval4(S_gen[b][c], coeffs) != mat[b][c]:
                        eval_ok = False
        all_square = all_square and sq_ok
        all_det = all_det and det_ok
        all_eval = all_eval and eval_ok
        per_q[f"q={qq}"] = {
            "square_minors_equal_variable_squares": bool(sq_ok),
            "det_C_ok": bool(det_ok),
            "basis_evaluation_matches_actual_slice": bool(eval_ok),
            "minor_expressions": {k: _poly_to_str(v, _FOUR_VAR_NAME) for k, v in minors.items()},
            "det_C_expression": _poly_to_str(det_C, _FOUR_VAR_NAME),
        }
    # Deterministic sample of arbitrary combinations {-1,0,1}^4 per q:
    # diag(C_q,C_q) has rank 2*rank(C_q), always even, never 1.
    sample_combos_never_one = True
    for qq in range(two_m):
        for coeffs in product((-1, 0, 1), repeat=4):
            C = [[coeffs[0], coeffs[1]], [coeffs[2], coeffs[3]]]
            blk = [
                [C[i // 2][j % 2] if (i % 2) == (j // 2) else 0 for j in range(4)]
                for i in range(4)
            ]
            if _rank_int(blk) == 1:
                sample_combos_never_one = False
    no_rank_one = bool(
        basis_rows_match
        and a_rank == 4 * two_m
        and block_structure_ok
        and block_ranks_ok
        and direct_sum_ok
        and all_square
        and all_det
        and all_eval
        and sample_combos_never_one
    )
    return {
        "m": m,
        "expected_A_rank": 4 * two_m,
        "A_row_rank": a_rank,
        "flattening_rank_equals_A_dim": bool(a_rank == 4 * two_m),
        "basis_rows": len(a_keys),
        "basis_rows_match": bool(basis_rows_match),
        "all_q_block_structure_ok": bool(block_structure_ok),
        "all_q_block_ranks_even_0_2_4": bool(block_ranks_ok),
        "direct_sum_over_D_slices": bool(direct_sum_ok),
        "square_minor_certificate_all_q": bool(all_square),
        "det_C_all_q": bool(all_det),
        "basis_evaluation_matches_generic_blocks": bool(all_eval),
        "sample_combinations_checked_per_q": 81,
        "sample_combinations_never_rank_one": bool(sample_combos_never_one),
        "per_q_minor_expressions": per_q,
        "no_nonzero_rank_one_in_row_space": no_rank_one,
        "rank_soundness": {
            "flattening_rank_equals_4_times_2_pow_m": bool(a_rank == 4 * two_m),
            "rank_L_forces_independent_rank_one_terms": (
                "If T1_m=sum_{l=1}^{L} a_l (x) m_l with m_l rank-one and "
                "L<=4*2^m, the A|rest flattening M=U V^T has rank 4*2^m, so "
                "L=4*2^m and rank(U)=rank(V)=L; hence rowspace(M)=span{m_l}."
            ),
            "zero_or_empty_term_loophole": (
                "A zero a_l or m_l contributes nothing; dropping it leaves "
                "<=4*2^m-1 rank-one terms and flattening rank <=4*2^m-1, "
                "impossible. T1_m is nonzero, all cut dimensions are positive, "
                "and any nonzero m=b(x)c(x)d has at least one nonzero D-slice."
            ),
            "field_loophole": (
                "The polynomial identities have integer coefficients over "
                "Z[x_00,x_10,x_01,x_11]; in any field the square minors x_ij^2 "
                "force x_ij=0 (fields have no nonzero nilpotents, including "
                "characteristic 2). Rank inequalities are field-independent."
            ),
            "conclusion": "No rank-(4*2^m) decomposition; R(T1_m)>=4*2^m+1.",
        },
        "rank_interval": [4 * two_m + 1, 7 * two_m],
    }


def _lift_m2_terms_with_bell_m(terms, m: int):
    """Strassen 7-term M2 decomposition tensored with 2^m Bell assignments."""
    out: List[Dict[Tuple[int, ...], F]] = []
    two_m = 2 ** m
    for u, v, w in terms:
        for qbits in product((0, 1), repeat=m):
            qp = _qpack_from_bits(qbits)
            term: Dict[Tuple[int, ...], F] = {}
            for a1, ca in u.items():
                for b, cb in v.items():
                    for c, cc in w.items():
                        a = a1 * two_m + qp
                        key = (a, b, c) + qbits
                        term[key] = term.get(key, F(0)) + ca * cb * cc
            out.append({k: vv for k, vv in term.items() if vv != 0})
    return out


def graph_tensor_family_T1(m: int) -> Dict[Tuple[int, ...], int]:
    """Weighted graph tensor: triangle AB=AC=BC=2 plus m pendant AD_r=2 edges."""
    n = m + 3
    edges = [(0, 2), (0, 1), (1, 2)] + [(0, 3 + r) for r in range(m)]
    vertex_orders = {
        0: [(0, 2), (0, 1)] + [(0, 3 + r) for r in range(m)],
        1: [(0, 1), (1, 2)],
        2: [(1, 2), (0, 2)],
    }
    for r in range(m):
        vertex_orders[3 + r] = [(0, 3 + r)]
    out: Dict[Tuple[int, ...], int] = {}
    for vals in product((0, 1), repeat=len(edges)):
        assign = dict(zip(edges, vals))
        coords = []
        for v in range(n):
            val = 0
            for e in vertex_orders[v]:
                val = 2 * val + assign[e]
            coords.append(val)
        key = tuple(coords)
        out[key] = out.get(key, 0) + 1
    return out


def embedded_T2_product(m: int) -> Dict[Tuple[int, ...], int]:
    """n-party Kronecker product of embedded U_4^3 (Delta4) and m U_2^2 (Bell)."""
    n = m + 3
    factor0_dims = [4, 4, 4] + [1] * m
    factor0 = {}
    for i in range(4):
        key = tuple([i, i, i] + [0] * m)
        factor0[key] = 1
    factors = [(factor0_dims, factor0)]
    for r in range(m):
        fd = [1] * n
        fd[0] = 2
        fd[3 + r] = 2
        ft = {}
        for q in (0, 1):
            key = [0] * n
            key[0] = q
            key[3 + r] = q
            ft[tuple(key)] = 1
        factors.append((fd, ft))
    result: Dict[Tuple[int, ...], int] = {tuple([0] * n): 1}
    res_dims = [1] * n
    for fdims, ftensor in factors:
        new: Dict[Tuple[int, ...], int] = {}
        for key0, v0 in result.items():
            for key1, v1 in ftensor.items():
                newkey = tuple(key0[p] * fdims[p] + key1[p] for p in range(n))
                new[newkey] = new.get(newkey, 0) + v0 * v1
        result = {k: v for k, v in new.items() if v != 0}
        res_dims = [res_dims[p] * fdims[p] for p in range(n)]
    return result


def subsystem_tensor_family(m: int, kind: str):
    """(3+2m)-subsystem tensor before grouping A1,A2,...,A_{m+1}."""
    dims = (4, 4, 4) + (2,) * (2 * m)
    t: Dict[Tuple[int, ...], int] = {}
    if kind == "T1":
        for i, j, k in product((0, 1), repeat=3):
            for qbits in product((0, 1), repeat=m):
                coords = (2 * i + j, 2 * j + k, 2 * k + i) + qbits + qbits
                t[coords] = t.get(coords, 0) + 1
    else:
        for i in range(4):
            for qbits in product((0, 1), repeat=m):
                coords = (i, i, i) + qbits + qbits
                t[coords] = t.get(coords, 0) + 1
    return t, dims


def general_family_audit() -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    strassen_terms = _strassen_m2_terms()
    m2_seed_ok = _sum_rank_one_terms_3(strassen_terms) == tensor_M2()
    for m in (1, 2, 3):
        dims = family_dims(m)
        n = m + 3
        two_m = 2 ** m
        T1m = tensor_family_T1(m)
        T2m = tensor_family_T2(m)
        support1 = len(T1m)
        support2 = len(T2m)
        m1_matches_existing = (m != 1) or (T1m == tensor_T1() and T2m == tensor_T2())
        prof1: Dict[int, Dict[str, Any]] = {}
        prof2: Dict[int, Dict[str, Any]] = {}
        formula_mismatches: List[Dict[str, Any]] = []
        profiles_mismatch: List[Dict[str, Any]] = []
        for mask in range(1, (1 << n) - 1):
            p1 = nparty_cut_profile(T1m, dims, mask)
            p2 = nparty_cut_profile(T2m, dims, mask)
            prof1[mask] = p1
            prof2[mask] = p2
            formula = family_cut_rank_formula(mask, m)["rank"]
            if p1["rank"] != formula or p2["rank"] != formula:
                formula_mismatches.append(
                    {"mask": mask, "formula": formula, "rank_T1": p1["rank"], "rank_T2": p2["rank"]}
                )
            for key in (
                "dim_S", "dim_comp", "rank", "flat", "flatness_trace_certificate",
                "gram_flatness_identity", "normalized_nonzero_eigenvalue",
                "zero_multiplicity_S", "zero_multiplicity_comp",
            ):
                if p1[key] != p2[key]:
                    profiles_mismatch.append({"mask": mask, "field": key, "T1": p1[key], "T2": p2[key]})
        singleton_rows = []
        balanced = True
        concise = True
        for p in range(n):
            mask = 1 << p
            s1, s2 = prof1[mask], prof2[mask]
            ok = (
                s1["rank"] == s2["rank"] == dims[p]
                and s1["flat"] and s2["flat"]
                and s1["full_rank_side_gram_scalar_identity"]
                and s2["full_rank_side_gram_scalar_identity"]
            )
            balanced = balanced and ok
            concise = concise and (s1["rank"] == dims[p]) and (s2["rank"] == dims[p])
            singleton_rows.append(
                {
                    "party_index": p,
                    "mask": mask,
                    "dim": dims[p],
                    "rank_T1": s1["rank"],
                    "rank_T2": s2["rank"],
                    "flat_T1": s1["flat"],
                    "flat_T2": s2["flat"],
                    "rho_equals_identity_over_dim_T1": s1["full_rank_side_gram_scalar_identity"],
                    "rho_equals_identity_over_dim_T2": s2["full_rank_side_gram_scalar_identity"],
                }
            )
        all_flat1 = all(p["flat"] for p in prof1.values())
        all_flat2 = all(p["flat"] for p in prof2.values())
        ranks_all = [p["rank"] for p in prof1.values()] + [p["rank"] for p in prof2.values()]
        connected = all(r > 1 for r in ranks_all)
        A_rank1 = prof1[1]["rank"]
        A_rank2 = prof2[1]["rank"]
        T2_exact = support2 == A_rank2 == 4 * two_m and all(v == 1 for v in T2m.values())
        cert = general_row_space_certificate(m, A_rank1)
        lifted = _lift_m2_terms_with_bell_m(strassen_terms, m)
        T1F = {k: F(v) for k, v in T1m.items()}
        lifted_sum_ok = _sum_rank_one_terms(lifted) == T1F
        lifted_terms_ok = len(lifted) == 7 * two_m and lifted_sum_ok
        support_terms = [{k: F(v)} for k, v in T1m.items()]
        support_ok = len(support_terms) == support1 and _sum_rank_one_terms(support_terms) == T1F
        all_terms_nonzero = all(len(t) > 0 for t in lifted)
        m1_term_by_term = None
        if m == 1:
            term_entries = []
            for idx, term in enumerate(lifted):
                cut_ranks = [
                    _nparty_flattening_rank(term, dims, mask)
                    for mask in range(1, (1 << n) - 1)
                ]
                term_entries.append(
                    {
                        "term_index": idx + 1,
                        "support": len(term),
                        "all_cut_flattening_ranks_one": bool(len(term) > 0 and all(r == 1 for r in cut_ranks)),
                    }
                )
            m1_term_by_term = {
                "term_count": len(lifted),
                "all_terms_nonzero_rank_one": all(e["all_cut_flattening_ranks_one"] for e in term_entries),
                "terms": term_entries,
            }
        graph_eq = graph_tensor_family_T1(m) == T1m
        emb_eq = embedded_T2_product(m) == T2m
        sub1, subdims = subsystem_tensor_family(m, "T1")
        sub2, _ = subsystem_tensor_family(m, "T2")
        subrank1 = _nparty_flattening_rank(sub1, subdims, 7)
        subrank2 = _nparty_flattening_rank(sub2, subdims, 7)
        rows.append(
            {
                "m": m,
                "n": n,
                "dims": list(dims),
                "support_T1": support1,
                "support_T2": support2,
                "norm_sq_T1": sum(v * v for v in T1m.values()),
                "norm_sq_T2": sum(v * v for v in T2m.values()),
                "m1_matches_existing_definitions": bool(m1_matches_existing),
                "masks_checked": (1 << n) - 2,
                "cut_rank_formula_matches_all_cuts": len(formula_mismatches) == 0,
                "cut_rank_mismatches": formula_mismatches,
                "all_cuts_flat_T1": bool(all_flat1),
                "all_cuts_flat_T2": bool(all_flat2),
                "all_cuts_profiles_matched": len(profiles_mismatch) == 0,
                "profile_mismatches": profiles_mismatch,
                "all_cuts_flat_ranks_match": bool(all_flat1 and all_flat2 and len(profiles_mismatch) == 0),
                "balanced_singletons": bool(balanced),
                "singleton_rows": singleton_rows,
                "concise": bool(concise),
                "connected_all_cut_ranks_gt1": bool(connected),
                "min_cut_rank": min(ranks_all),
                "A_flattening_rank_T1": A_rank1,
                "A_flattening_rank_T2": A_rank2,
                "A_flattening_rank_equals_dim_A": bool(A_rank1 == A_rank2 == 4 * two_m),
                "T2_exact_rank_verified": bool(T2_exact),
                "T2_exact_rank": (4 * two_m) if T2_exact else None,
                "T1_rank_lower_verified": bool(cert["no_nonzero_rank_one_in_row_space"]),
                "T1_rank_lower": (4 * two_m + 1) if cert["no_nonzero_rank_one_in_row_space"] else None,
                "T1_support_upper": support1,
                "T1_strassen_upper_verified": bool(lifted_terms_ok),
                "T1_strassen_upper": (7 * two_m) if lifted_terms_ok else None,
                "T1_rank_interval_certified": (
                    [4 * two_m + 1, 7 * two_m]
                    if cert["no_nonzero_rank_one_in_row_space"] and lifted_terms_ok
                    else None
                ),
                "exact_rank_T1_open_above_lower": True,
                "row_space_certificate": cert,
                "strassen_lift": {
                    "m2_seed_decomposition_verified": bool(m2_seed_ok),
                    "terms": len(lifted),
                    "sum_matches_T1": bool(lifted_sum_ok),
                    "all_terms_nonzero": bool(all_terms_nonzero),
                    "m1_term_by_term": m1_term_by_term,
                },
                "support_decomposition_verified": bool(support_ok),
                "graph_tensor_equals_T1": bool(graph_eq),
                "embedded_unit_product_equals_T2": bool(emb_eq),
                "subsystem_split": "{A1,B,C}|{A2..A_{m+1},D_1..D_m}",
                "subsystem_split_flattening_rank_T1": subrank1,
                "subsystem_split_flattening_rank_T2": subrank2,
                "controlled_lift_caveat": (
                    "Party-level connected (all party cut ranks>1), but splitting "
                    "A=A1(x)A2(x)...(x)A_{m+1} exposes seed M2/Delta4 and m Bell "
                    "factors; system split flattening rank is 1."
                ),
                "cut_ranks_T1": [[mask, prof1[mask]["rank"]] for mask in sorted(prof1)],
                "cut_ranks_T2": [[mask, prof2[mask]["rank"]] for mask in sorted(prof2)],
                "max_side_dim_checked": max(
                    max(p["dim_S"], p["dim_comp"])
                    for p in list(prof1.values()) + list(prof2.values())
                ),
                "max_active_rows_checked": max(
                    p["active_rows"] for p in list(prof1.values()) + list(prof2.values())
                ),
                "max_active_cols_checked": max(
                    p["active_cols"] for p in list(prof1.values()) + list(prof2.values())
                ),
                "cut_flats_T1_all_true": bool(all_flat1),
                "cut_flats_T2_all_true": bool(all_flat2),
            }
        )
    symbolic = {
        "definition": (
            "For m=n-3>=1: T1_m = M2(A1,B,C) (x) Bell(A2,D1) (x) ... (x) "
            "Bell(A_{m+1},D_m); T2_m = Delta4(A1,B,C) (x) same Bells; grouping "
            "A = A1(x)A2(x)...(x)A_{m+1} of dimension 4*2^m; parties "
            "(A,B,C,D_1,...,D_m), n=m+3."
        ),
        "local_dims": "(4*2^m, 4, 4, 2, ..., 2) [m copies of 2]",
        "supports": {"T1_m": "8*2^m", "T2_m": "4*2^m"},
        "cut_rank_formula": (
            "r_m(S)=r0(S)*2^{b(S)} where r0(S)=1 if A,B,C all on the same "
            "side of S and r0(S)=4 otherwise; b(S)=#{r in [m]: A and D_r "
            "are separated by S}. Verified on all nontrivial ordered cuts for "
            "m=1,2,3 (14,30,62 cuts)."
        ),
        "all_cuts_flat": (
            "M2, Delta4 and Bell have flat nontrivial cut spectra; tensor "
            "products of flat flattenings are flat with normalized nonzero "
            "eigenvalue 1/(product of ranks). Hence every cut of T1_m,T2_m is "
            "flat with identical rank profile; verified for m=1,2,3."
        ),
        "balanced_singletons": (
            "Singleton cut ranks equal local dims: A:4*2^m, B:4, C:4, D_r:2; "
            "flat full-rank Gram gives rho_i=I/d_i exactly (verified m=1,2,3)."
        ),
        "connected_party_level": (
            "Any nontrivial cut either separates A from B or C (r0=4) or "
            "separates A from some D_r (factor 2); if all A,B,C same side and "
            "no Bell separated the cut is trivial. Hence all cut ranks >=2>1."
        ),
        "concise": "Singleton flattening ranks equal local dims for both tensors.",
        "T2_exact_rank": "R(T2_m)=4*2^m (support upper 4*2^m; A|rest flattening rank 4*2^m).",
        "T1_lower_bound": (
            "R(T1_m)>=4*2^m+1 by generalized A|rest row-space obstruction: "
            "rank 4*2^m rows indexed (i,j,q); for each q in {0,1}^m the B-C "
            "block of every row-space element is diag(C_q,C_q), rank 0/2/4; "
            "square minors x_{ij,q}^2 force C_q=0 over any field; no nonzero "
            "rank-one b(x)c(x)d lies in the row space; a rank-(4*2^m) "
            "decomposition would force 4*2^m independent rank-one terms "
            "spanning the row space, contradiction."
        ),
        "T1_upper_bound": (
            "R(T1_m)<=7*2^m via explicit exact integer Strassen 7-term M2 "
            "decomposition tensored with 2^m Bell basis terms; support gives "
            "8*2^m. Verified term-by-term for m=1 and by exact sum for "
            "m=2,3."
        ),
        "rank_interval": "[4*2^m+1, 7*2^m] certified; exact R(T1_m) open beyond lower bound.",
        "restriction_incomparability": (
            "Both tensors are concise with identical local dims; R(T2_m)=4*2^m "
            "while R(T1_m)>=4*2^m+1, so not GL/LU-equivalent and restriction "
            "incomparable."
        ),
        "controlled_lift_caveat": (
            "Party-level connected only: splitting A reveals the 3-party seed "
            "M2/Delta4 and m Bell factors; subsystem split flattening rank 1 "
            "for m=1,2,3. No geometric-price or universal spectral-point "
            "separation implied."
        ),
    }
    return {
        "finite_rows_m1_m2_m3": rows,
        "symbolic_all_m": symbolic,
        "max_side_dim_by_m": {str(r["m"]): r["max_side_dim_checked"] for r in rows},
        "max_active_rows_by_m": {str(r["m"]): r["max_active_rows_checked"] for r in rows},
        "max_active_cols_by_m": {str(r["m"]): r["max_active_cols_checked"] for r in rows},
        "all_m_formula_finite_consistency": all(
            r["cut_rank_formula_matches_all_cuts"]
            and r["all_cuts_flat_ranks_match"]
            and r["balanced_singletons"]
            and r["connected_all_cut_ranks_gt1"]
            and r["concise"]
            and r["T2_exact_rank_verified"]
            and r["T1_rank_lower_verified"]
            and r["T1_strassen_upper_verified"]
            and r["row_space_certificate"]["no_nonzero_rank_one_in_row_space"]
            for r in rows
        ),
    }


def _laminar_pair_n4(m1: int, m2: int) -> bool:
    for a in (m1, FULL_MASK ^ m1):
        for b in (m2, FULL_MASK ^ m2):
            if a and b and (a & ~b) == 0:
                return True
    return False


def _log2_rank_exact(r: int) -> int:
    k = 0
    x = 1
    while x < r:
        x *= 2
        k += 1
    if x != r:
        raise ValueError(f"rank {r} is not a power of two")
    return k


def laminar_blindness_all_m(general: Dict[str, Any]) -> Dict[str, Any]:
    rows = general["finite_rows_m1_m2_m3"]
    row1 = rows[0]
    rank1 = {mask: rank for mask, rank in row1["cut_ranks_T1"]}
    rank2 = {mask: rank for mask, rank in row1["cut_ranks_T2"]}
    crossing_pairs = [
        (m1, m2)
        for m1 in range(1, 8)
        for m2 in range(m1 + 1, 8)
        if not _laminar_pair_n4(m1, m2)
    ]
    laminar_subsets = 0
    nonlaminar_subsets = 0
    all_laminar_equal = True
    sample_values = []
    for s in range(1 << 7):
        chosen = [i + 1 for i in range(7) if (s >> i) & 1]
        ok = True
        for i in range(len(chosen)):
            for j in range(i + 1, len(chosen)):
                if not _laminar_pair_n4(chosen[i], chosen[j]):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            laminar_subsets += 1
        else:
            nonlaminar_subsets += 1
            continue
        if not chosen:
            continue
        # Deterministic rational weights (position-dependent): depend only on
        # the labeled bipartition list, not on the tensor.
        weights = [F(idx + 1, sum(range(1, len(chosen) + 1))) for idx in range(len(chosen))]
        exp1 = sum(w * _log2_rank_exact(rank1[m]) for w, m in zip(weights, chosen))
        exp2 = sum(w * _log2_rank_exact(rank2[m]) for w, m in zip(weights, chosen))
        if exp1 != exp2:
            all_laminar_equal = False
        if len(sample_values) < 6:
            sample_values.append(
                {
                    "subset_masks": chosen,
                    "weights": [str(w) for w in weights],
                    "E_theta_exponent_T1": str(exp1),
                    "E_theta_exponent_T2": str(exp2),
                    "equal": bool(exp1 == exp2),
                }
            )
    all_degrees_flat_matched = all(
        r["all_cuts_flat_ranks_match"] and r["cut_rank_formula_matches_all_cuts"] for r in rows
    )
    graph_all = all(r["graph_tensor_equals_T1"] for r in rows)
    embedded_all = all(r["embedded_unit_product_equals_T2"] for r in rows)
    lemma = {
        "statement": (
            "If every nontrivial bipartition marginal of a nonzero complex "
            "tensor psi is flat, rho_S=P_S/r_S with r_S=rank, then for every "
            "laminar theta: E_theta(psi)=E^theta(psi)=sum_b theta_b log_2 r_b "
            "and F_theta(psi)=F^theta(psi)=prod_b r_b^{theta_b}. In particular "
            "psi is laminar-quantum-robust (psi in T_lq, Botero Def. 4.1)."
        ),
        "proof_lower": (
            "By Botero Def. 2.15 / CVZ, E_theta(psi)=sup_{A_i in GL} "
            "sum_b theta_b H_b((x) A_i psi) with H von Neumann entropy base 2. "
            "For any local invertible A, rank(rho_b(A psi)) <= "
            "rank(flattening_b(psi))=r_b, so H_b(A psi)<=log_2 r_b; at A=I "
            "flatness gives H_b(psi)=log_2 r_b. Hence E_theta=sum theta_b log_2 r_b."
        ),
        "proof_upper": (
            "By Botero Def. 2.12 / CVZ, E^theta(psi)=sup over n and partitions "
            "lambda^(b) with (prod_b P^{V_b}_{lambda^(b)}) psi^{tensor n} != 0 "
            "of sum_b theta_b H(lambda^(b)/n). Mutual laminarity makes the "
            "projectors commute; product nonzero implies each "
            "P^{V_b}_{lambda^(b)} psi^{tensor n} != 0. Since "
            "psi in W_b (x) V_{Sbar} with W_b=supp(rho_b), dim W_b=r_b, the "
            "S_n central idempotent e_{lambda^(b)} acts as zero on W_b^{tensor n} "
            "unless lambda^(b) has <= r_b rows. A partition of n with <=r_b "
            "rows satisfies H(lambda/n)<=log_2 r_b. Thus E^theta<=sum theta_b "
            "log_2 r_b. Together with F_theta<=F^theta (CVZ23; Botero Sec. 2.3/3.1) "
            "equality holds and psi in T_lq."
        ),
        "references": [
            "Botero et al. arXiv:2604.18283v2 Def. 2.8/2.9 (laminar bipartitions/weightings), Def. 2.12/2.15 (upper/lower quantum functionals), Def. 4.1 (T_lq), Prop. 4.2 (sub-semiring and spectral points)",
            "CVZ arXiv:1709.07851v3 / JAMS 36(1):31-79 (2023), DOI 10.1090/jams/996 (quantum functionals and F_theta<=F^theta)",
        ],
    }
    return {
        "flat_cut_lemma": lemma,
        "all_m_degrees_flat_and_matched": bool(all_degrees_flat_matched),
        "n4_bipartition_count": 7,
        "n4_crossing_pairs": [list(p) for p in crossing_pairs],
        "n4_crossing_pair_count": len(crossing_pairs),
        "n4_laminar_subsets": laminar_subsets,
        "n4_nonlaminar_subsets": nonlaminar_subsets,
        "n4_total_subsets": 1 << 7,
        "n4_all_laminar_subsets_equal_under_deterministic_weights": bool(all_laminar_equal),
        "n4_sample_laminar_values": sample_values,
        "T_lq_membership_all_m": {
            "T1_m_route": (
                "T1_m is the weighted graph tensor of the triangle on A,B,C "
                "(edge weights 2) with m pendant Bell edges A-D_r (weight 2); "
                "graph tensors lie in T_lq by Botero et al. Sec. 1.2 and "
                "Prop. 4.12 combined with Prop. 4.2 (also Thm. 4.6 embeddings)."
            ),
            "graph_tensor_equals_T1_verified_m1_m2_m3": bool(graph_all),
            "T2_m_route": (
                "T2_m is the n-party Kronecker product (semiring product) of "
                "embedded unit tensors U_4^3 (Delta4 on A,B,C) and m copies of "
                "embedded U_2^2 (Bell on A,D_r); embedded unit tensors are in "
                "T_lq by Botero Thm. 4.6 and T_lq is a sub-semiring by Prop. 4.2."
            ),
            "embedded_unit_product_equals_T2_verified_m1_m2_m3": bool(embedded_all),
            "flat_cut_lemma_route": (
                "Independently, all cuts flat and matched for m=1,2,3 and "
                "symbolically for all m, so the flat-cut lemma puts both "
                "T1_m and T2_m in T_lq for every m>=1."
            ),
            "T1_m_in_T_lq_all_m": True,
            "T2_m_in_T_lq_all_m": True,
        },
        "laminar_quantum_functionals_blind_all_m": bool(
            all_degrees_flat_matched and all_laminar_equal and graph_all and embedded_all
        ),
        "scope": {
            "verified": (
                "Every laminar quantum functional E_theta=E^theta="
                "sum_b theta_b log_2 R_b (and F_theta=F^theta=2^{E}) depends "
                "only on the labeled cut ranks, which match for T1_m and "
                "T2_m; hence all laminar quantum functionals and all "
                "universal extensions of them are identical on T1_m,T2_m "
                "for every m>=1."
            ),
            "no_exotic_spectral_points": (
                "We do not claim anything about exotic spectral points "
                "outside T_lq, or about arbitrary other points of X(T_lq) "
                "beyond laminar quantum functionals and their extensions."
            ),
            "no_geometric_price_separation": (
                "No geometric-price separation, no new spectral point, and "
                "no local-filter separation is claimed or constructed."
            ),
            "target_claim_07_scope_note": (
                "D5 scope note: Target claim 07's phrase 'every spectral point on T_lq and "
                "its universal extension' is read as every laminar quantum "
                "functional (a spectral point on T_lq by Botero Prop. 4.2) "
                "and every universal extension of such a functional; Botero "
                "et al. do not assert that X(T_lq) is exhausted by them."
            ),
        },
    }


# ---------------------------------------------------------------------------

def novelty_audit_record() -> Dict[str, Any]:
    return {
        "verdict": (
            "LOW / INCREMENTAL CONTROLLED LIFT, NOT BROADLY NOVEL. The construction is a "
            "standard shared-party Bell lift of the classical/prior 3-party matched-spectrum "
            "pair (Delta_4, M_2) (flat rank 4 vs rank 7), extended to an infinite all-n>=4 "
            "family by attaching m=n-3 Bell edges. Prior literature already contains "
            "connected balanced four-party tensors with identical complete labeled Schmidt "
            "spectra (Houlberg v1.1.0 U_q,V_q with asymptotic conversion-rate separation "
            "13/14 vs 1; different family, non-flat 2|2 cuts, equal tensor rank but not "
            "asserted 3q^6 exact). T1_m is exactly a weighted graph tensor in T_lq and T2_m "
            "is a Kronecker product of embedded unit tensors in T_lq; all laminar quantum "
            "functionals are blind. Potentially incremental content is the explicit "
            "small-format (8,4,4,2) all-flat pair, its all-n family (m=1,2,3 exact plus "
            "symbolic all-m proof), the exact generalized row-space no-rank-one certificate "
            "and tighter 7*2^m Strassen*Bell upper bound, and the laminar-blindness "
            "positioning, packaged as a controlled Level-I example; no new phenomenon, "
            "spectral point or geometric-price separation."
        ),
        "rating": "incremental_controlled_lift",
        "not_novel_or_prior": [
            "B does not determine tensor rank / SLOCC / LU class: prior exact pairs (D_2 vs W, D_3 vs cw_2, 3EPR vs 2GHZ) and the 3-party (Delta_4,M_2) flat-spectrum rank gap 4 vs 7 (Strassen/Winograd; repo source audit C1).",
            "Graph-tensor cut-rank reconstruction and balancedness; triangle graph tensor = M_2; graph tensors in T_lq (CVZ 1609.07476v2 Sec. 2.1; Botero et al. 2604.18283v2 Sec. 1.2, Prop. 4.12 + Prop. 4.2).",
            "General target of connected balanced four-party matched-Schmidt-spectra separation appears prior in Houlberg v1.1.0 (aixiv 2612.06590 packet; Theorem 2.1; rate 13/14 vs 1).",
            "Laminar quantum functionals and T_lq framework are prior (Botero et al. 2604.18283v2 Def. 4.1, Prop. 4.2, Thm. 4.6, Prop. 4.12; CVZ 1709.07851v3).",
        ],
        "possibly_incremental_or_new": [
            "Explicit (8,4,4,2) all-flat matched-B pair T1,T2 with exact single-copy rank separation 8 vs >=9, extended to an all-n>=4 family with R(T2_m)=4*2^m and R(T1_m)>=4*2^m+1 (search-bounded; no identical pair found).",
            "Tighter explicit 7*2^m Strassen*Bell upper bound (14 for m=1) narrowing the interval to [4*2^m+1, 7*2^m].",
            "Audit recognition that T1_m is exactly a graph tensor and T2_m an embedded unit-tensor product, both in T_lq, with all laminar quantum functionals blind; controlled Bell-lift caveat preserved.",
        ],
        "closest_prior": [
            {
                "id": "botero_2026",
                "citation": "A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, On quantum functionals for higher-order tensors, arXiv:2604.18283v2 (18 Sep 2026).",
                "urls": ["https://arxiv.org/abs/2604.18283", "https://arxiv.org/html/2604.18283v2"],
                "version": "v2, 18 Sep 2026, 28 pages, unrefereed preprint",
                "used": "Def. 2.8/2.9 (laminar bipartitions/weightings), Def. 2.12/2.15 (upper/lower quantum functionals), Def. 4.1 (T_lq), Prop. 4.2 (T_lq unital sub-semiring; restriction of F^theta is spectral point), Thm. 4.6 (embeddings of unit tensors and 3-tensors in T_lq), Prop. 4.12 (laminar functionals agree on tensor embeddings) + Sec. 1.2 (graph tensors/iterated MM in T_lq), Thm. 3.1/3.14 (separation outside T_lq).",
            },
            {
                "id": "cvz_universal_points",
                "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, J. Amer. Math. Soc. 36(1) (2023) 31-79, arXiv:1709.07851v3.",
                "urls": ["https://arxiv.org/abs/1709.07851"],
                "doi": "10.1090/jams/996",
                "used": "Quantum functionals F_theta=2^{E_theta}, E_theta=sup_{A_i in GL} sum_i theta_i H(Tr_i((x)A_i psi)); F_theta<=F^theta generally; Thm 3.30/3.35.",
            },
            {
                "id": "cvz_graph_tensors",
                "citation": "M. Christandl, P. Vrana, J. Zuiddam, Asymptotic tensor rank of graph tensors: beyond matrix multiplication, J. Comput. Complex. 28:57 (2019), arXiv:1609.07476v2 (10 Sep 2019).",
                "urls": ["https://arxiv.org/abs/1609.07476", "https://arxiv.org/html/1609.07476v2"],
                "doi": "10.1007/s00037-018-0172-8",
                "used": "Graph-tensor definition (Sec. 2.1); triangle graph tensor = 2x2 matrix multiplication tensor; asymptotic rank context.",
            },
            {
                "id": "houlberg_2026",
                "citation": "A. Houlberg, Four-party tensors indistinguishable under every proper grouping have limiting asymptotic conversion rate 13/14, Version 1.1.0 (14 Dec 2026), Zenodo DOI 10.5281/zenodo.25205987.",
                "urls": ["https://aixiv.online/abs/2612.06590", "https://aixiv.online/pdf/2612.06590"],
                "version": "v1.1.0, 14 Dec 2026, 43 pages; AI-authored packet/unrefereed; note https://arxiv.org/abs/2612.06590 resolves to an unrelated PINN paper (metadata ID-collision).",
                "used": "Theorem 2.1 (local dims (3q^3)^4; all 7 Schmidt spectra identical; rate 13/14<R<1, asymptotic 13/14), Proposition 3.3 (2|2 common spectrum three non-flat values {1/(3q^2)[q^2], 1/(3q^4)[q^4], 1/(3q^6)[q^6]}), Proposition 3.5/Cor 3.6 (equivalence after any merger), Proposition 3.7 (minimal degree in homogeneous matching class), Section 11.3 (equal tensor rank by party permutation); prior caution: paper states each block has rank at most q^6 so F(U_q),F(V_q)<=3q^6, and does not assert exact rank 3q^6; used only for positioning.",
            },
            {
                "id": "winograd_1971_context",
                "citation": "S. Winograd, On multiplication of 2 x 2 matrices, Linear Algebra Appl. 4(4) (1971) 381-388, DOI 10.1016/0024-3795(71)90009-7 (metadata/classical context via sources/lane4_sources.md); Strassen 1969 rank-7 decomposition independently reconstructed exactly in this lane.",
                "urls": ["https://doi.org/10.1016/0024-3795(71)90009-7"],
                "used": "Classical context that R(M_2)=7; audited explicit Strassen 7-term decomposition is exact over Q/integers and needs no external lower bound for the 14-term upper bound.",
            },
        ],
        "search_log": [
            {"query": "startup verifier: Botero Christandl Fraser Leigh Nieuwboer On quantum functionals for higher-order tensors arXiv 2604.18283 T_lq graph tensors proposition; Houlberg 13/14; connected balanced four-party identical bipartition spectra rank separation", "provider": "openai", "response_id": "my09rwdijf0reh", "note": "Round-17 follow-up audit startup test-query response id"},
            {"query": "Botero Christandl Fraser Leigh Nieuwboer On quantum functionals for higher-order tensors arXiv 2604.18283 T_lq graph tensors proposition", "provider": "openai", "response_id": "my09rwdijf0reh", "note": "fetched arXiv HTML response id my09s5jb442g9h for exact Def 4.1/Prop 4.2/Thm 4.6/Prop 4.12"},
            {"query": "https://aixiv.online/abs/2612.06590 Houlberg packet", "provider": "fetch_content", "response_id": "my09s5lu7joknt", "note": "packet process summary; full PDF response id my09squ1dcy65g confirms v1.1.0 14 Dec 2026, Theorem 2.1, Props 3.3/3.5/3.7, Cor 3.6"},
            {"query": "matched-B rank separation four-party connected tensor concise restriction incomparability", "provider": "openai", "response_id": "my09eg04utlw42", "note": "prior audit startup test-query response id"},
            {"query": "fetch_content https://arxiv.org/html/2604.18283v2 Botero quantum functionals", "provider": "fetch_content", "response_id": "my09s5jb442g9h", "note": "exact Def. 2.8/2.9/2.12/2.15, Def. 4.1, Prop. 4.2, Thm. 4.6, Prop. 4.12, Sec. 1.2, Thm. 3.1/3.14"},
            {"query": "fetch_content https://aixiv.online/abs/2612.06590 Houlberg packet process summary", "provider": "fetch_content", "response_id": "my09s5lu7joknt", "note": "AI-authored v1.1.0 packet summary"},
            {"query": "fetch_content https://aixiv.online/pdf/2612.06590 Houlberg PDF", "provider": "fetch_content", "response_id": "my09squ1dcy65g", "note": "v1.1.0 14 Dec 2026, 43 pp.; Theorem 2.1, Prop. 3.3/3.5/3.7, Cor. 3.6; Zenodo DOI 10.5281/zenodo.25205987"},
            {"query": "Botero Christandl Fraser Leigh Nieuwboer quantum functionals higher-order tensors laminar T_lq graph tensors", "provider": "openai", "response_id": "my09fgyhhl4w7u"},
            {"query": "four-party tensors indistinguishable under every proper grouping asymptotic conversion rate 13/14 arXiv 2612.06590", "provider": "openai", "response_id": "my09gl6vl0129r"},
            {"query": "\"identical\" \"bipartition\" spectra \"four-party\" tensor rank different connected balanced example", "provider": "openai", "response_id": "my09ilcgnv8w5p"},
            {"query": "\"graph tensor\" triangle matrix multiplication tensor rank 7 Christandl Vrana Zuiddam", "provider": "openai", "response_id": "my09ihghmzii1u"},
            {"query": "M2 tensor 2x2 matrix multiplication Delta_4 identical bipartition spectra rank separation", "provider": "openai", "response_id": "my09i3el8wyuid"},
            {"query": "arxiv 2612.06590 metadata collision check", "provider": "openai", "response_id": "my09gt2sthwfdq", "note": "arxiv.org/2612.06590 is a physics-informed neural network paper, unrelated to the aixiv packet"},
        ],
        "bounded_search_caveat": "Search/repo audit is bounded; absence of an identical printed pair is not a proof of novelty.",
    }


def target_crosscheck_record(target_snapshot: Dict[str, Any], independent: Dict[str, Any]) -> Dict[str, Any]:
    """Compare independently reconstructed values to target data parsed as JSON/TSV."""
    target_results = target_snapshot["results"]
    target_claims = target_snapshot["claims"]
    our_profiles = independent["ordered_cut_profiles"]
    general_family = independent.get("general_family", {})
    laminar_all = independent.get("laminar_blindness", {})
    target_check_entries = {c.get("name"): c for c in target_results.get("finite_checks", [])}
    claim_by_id = {str(c.get("id")): c for c in target_claims}
    discrepancies: List[Dict[str, Any]] = []
    # D1 matrix_max_dim cap
    cap = target_results.get("parameters", {}).get("caps", {}).get("matrix_max_dim")
    actual_max_gram_dim = max(
        max(our_profiles["T1"][str(m)]["dim_S"], our_profiles["T1"][str(m)]["dim_comp"])
        for m in range(1, 15)
    )
    if cap != actual_max_gram_dim:
        discrepancies.append(
            {
                "id": "D1",
                "kind": "parameter_cap_misstatement",
                "target_claim": f"parameters.caps.matrix_max_dim = {cap}",
                "audit_finding": (
                    f"actual maximum side/Gram dimension is {actual_max_gram_dim} "
                    f"(mask 7 ABC|D has dim_S=128, comp=2; cut Gram is 128x128)."
                ),
                "severity": "hygiene/parameter; does not affect spectral or rank conclusions",
            }
        )
    # D2 cut mask count wording (fixed in target after audit reconciliation)
    cm = target_results.get("parameters", {}).get("caps", {}).get("cut_masks")
    cm_ok = isinstance(cm, str) and "no double counting" in cm and "ordered" in cm and "128" not in cm
    if not cm_ok:
        discrepancies.append(
            {
                "id": "D2",
                "kind": "cut_count_wording",
                "target_claim": f"cut_masks = {cm!r}",
                "audit_finding": (
                    "There are exactly 7 unordered cuts on 4 parties. Masks 7 (ABC|D) and "
                    "8 (D|ABC) are complement representations of the same unordered cut; the "
                    "target profiles compute masks 1..7 and separately recompute mask 8 (D), "
                    "so the phrase '7 unordered + D singleton' double-counts one cut."
                ),
                "severity": "wording/duplicate computation; no mathematical error",
            }
        )
    # D3 one-sided zero multiplicities in target stored profiles (fixed after audit)
    target_cut_rows = []
    for name in ("T1", "T2"):
        target_cut_rows.extend(target_results.get("profiles", {}).get(name, {}).get("cuts", []))
    balanced_detail = target_check_entries.get("both_tensors_balanced_all_singleton_cuts_flat", {}).get("detail", {})
    target_balanced_rows = list(balanced_detail.get("T1_singletons", [])) + list(balanced_detail.get("T2_singletons", []))
    d3_ok = bool(target_cut_rows and target_balanced_rows) and all(
        "zero_multiplicity_S" in row and "zero_multiplicity_comp" in row
        for row in target_cut_rows + target_balanced_rows
    )
    if not d3_ok:
        discrepancies.append(
            {
                "id": "D3",
                "kind": "stored_profile_zero_multiplicity_one_sided",
                "target_claim": "profiles store masks 1..7 with single-side zero_multiplicity; claim 01 says all 7 unordered cuts (14 ordered cuts)",
                "audit_finding": (
                    "Zero-eigenvalue multiplicities depend on the chosen side (e.g. AB|CD: "
                    "dim_S=32 rank8 zeros_S=24, complement dim8 zeros_comp=0; ABC|D: zeros_S=126, "
                    "zeros_comp=0). Target results store only the mask-S zero count plus a "
                    "separate D singleton computation. Audit independently computes all 14 "
                    "ordered cuts and their two-side zero multiplicities; T1/T2 agree on all. "
                    "No refutation; evidence completeness gap."
                ),
                "severity": "evidence completeness; mathematical conclusion unaffected",
            }
        )
    # D4 tighter upper bound (target reconciled to [9,14] after audit)
    target_checks = {name: c.get("ok") for name, c in target_check_entries.items()}
    d4_ok = bool(target_checks.get("T1_explicit_strassen_bell_14_term_upper")) and any(
        "[9,14]" in str(row.get("claim", "")) for row in target_claims
    ) and any("7*2^m" in str(row.get("claim", "")) for row in target_claims)
    if not d4_ok:
        discrepancies.append(
            {
                "id": "D4",
                "kind": "rank_interval_refinement_not_error",
                "target_claim": "claim 03/05: R(T1) in [9,16], exact rank beyond [9,16] open",
                "audit_finding": (
                    "Support upper bound 16 is verified. An explicit Strassen 7-term "
                    "decomposition of M2 tensor Bell 2-term decomposition gives an exact "
                    "14-term decomposition of T1, tightening the certified interval to [9,14]. "
                    "Target's upper bound 16 remains true; no claim is refuted."
                ),
                "severity": "refinement",
            }
        )
    # compare target profiles masks 1..7 and D singleton
    target_profile_matches = True
    for name in ("T1", "T2"):
        for row in target_results["profiles"][name]["cuts"]:
            m = row["mask"]
            ours = our_profiles[name][str(m)]
            pairs = [
                ("dim_S", "dim_S", False),
                ("dim_comp", "dim_comp", False),
                ("rank", "rank", False),
                ("trace", "trace", True),
                ("flat", "flat", False),
                ("normalized_nonzero_eigenvalue", "normalized_nonzero_eigenvalue", False),
                ("zero_multiplicity", "zero_multiplicity_S", False),
                ("zero_multiplicity_S", "zero_multiplicity_S", False),
                ("zero_multiplicity_comp", "zero_multiplicity_comp", False),
            ]
            for tkey, akey, as_str in pairs:
                tval = row[tkey]
                aval = str(ours[akey]) if as_str else ours[akey]
                if tval != aval:
                    target_profile_matches = False
                    discrepancies.append(
                        {
                            "id": f"PROFILE-{name}-{m}-{tkey}",
                            "kind": "numeric_mismatch",
                            "target": tval,
                            "audit": aval,
                        }
                    )
    # compare target balanced singleton rows (including mask 8 D|ABC)
    target_balanced_match = bool(target_balanced_rows)
    for row in target_balanced_rows:
        m = row["mask"]
        name = "T1" if row in balanced_detail.get("T1_singletons", []) else "T2"
        ours = our_profiles[name][str(m)]
        for tkey, akey, as_str in (
            ("dim_S", "dim_S", False),
            ("dim_comp", "dim_comp", False),
            ("rank", "rank", False),
            ("trace", "trace", True),
            ("flat", "flat", False),
            ("normalized_nonzero_eigenvalue", "normalized_nonzero_eigenvalue", False),
            ("zero_multiplicity_S", "zero_multiplicity_S", False),
            ("zero_multiplicity_comp", "zero_multiplicity_comp", False),
        ):
            tval = row[tkey]
            aval = str(ours[akey]) if as_str else ours[akey]
            if tval != aval:
                target_balanced_match = False
                discrepancies.append(
                    {
                        "id": f"SINGLETON-{name}-{m}-{tkey}",
                        "kind": "numeric_mismatch",
                        "target": tval,
                        "audit": aval,
                    }
                )
    target_profile_matches = bool(target_profile_matches and target_balanced_match)
    # Compare target row-space flags
    obs = independent["row_space_obstruction"]
    tgt_obs = target_results.get("row_space_obstruction", {})
    target_obstruction_flags_match = (
        tgt_obs.get("A_row_rank") == obs["A_row_rank"]
        and tgt_obs.get("block_structure_ok") == obs["block_structure_ok"]
        and tgt_obs.get("no_rank_one_row_space")
        == obs["no_nonzero_rank_one_in_row_space"]
    )
    # Compare target general all-m family rows (claims 06) against independent rows
    our_gen_rows = {r["m"]: r for r in general_family.get("finite_rows_m1_m2_m3", [])}
    gen_entry = target_check_entries.get("general_connected_balanced_n_party_family_all_n_ge4", {})
    target_gen_rows = gen_entry.get("detail", {}).get("rows_m1_m2_m3", []) if gen_entry.get("ok") else []
    target_general_matches = bool(target_gen_rows)
    general_mismatches: List[Dict[str, Any]] = []
    for trow in target_gen_rows:
        m = trow["m"]
        ours = our_gen_rows.get(m, {})
        pairs = [
            ("dims", "dims"),
            ("support_T1", "support_T1"),
            ("support_T2", "support_T2"),
            ("A_flattening_rank", "A_flattening_rank_T1"),
            ("T2_exact_rank", "T2_exact_rank"),
            ("T1_rank_lower", "T1_rank_lower"),
            ("T1_strassen_upper", "T1_strassen_upper"),
            ("T1_rank_upper_best", "T1_strassen_upper"),
            ("all_cuts_flat_ranks_match", "all_cuts_flat_ranks_match"),
            ("all_cut_ranks_gt1", "connected_all_cut_ranks_gt1"),
        ]
        for tkey, akey in pairs:
            if trow.get(tkey) != ours.get(akey):
                target_general_matches = False
                general_mismatches.append({"m": m, "field": tkey, "target": trow.get(tkey), "audit": ours.get(akey)})
    if not target_general_matches:
        discrepancies.append(
            {
                "id": "TARGET-GEN",
                "kind": "general_family_row_mismatch",
                "target_rows": target_gen_rows,
                "audit_rows": list(our_gen_rows.values()),
                "mismatches": general_mismatches,
            }
        )
    claim06_text = str(claim_by_id.get("06", {}).get("claim", ""))
    claim07_text = str(claim_by_id.get("07", {}).get("claim", ""))
    target_claim_06_formula_ok = all(
        token in claim06_text for token in ("4*2^m", "4*2^m+1", "7*2^m", "T1_m", "T2_m")
    )
    target_claim_07_core_ok = all(
        token in claim07_text for token in ("T_lq", "laminar", "F_theta", "T1_m", "T2_m")
    )
    laminar_check_ok = bool(target_checks.get("laminar_quantum_functionals_blind_flat_T1_T2"))
    independent_laminar_blind = bool(laminar_all.get("laminar_quantum_functionals_blind_all_m"))
    target_laminar_core_matches = bool(
        laminar_check_ok and target_claim_07_core_ok and independent_laminar_blind
    )
    if not (target_claim_06_formula_ok and target_general_matches):
        discrepancies.append(
            {
                "id": "TARGET-CLAIM-06",
                "kind": "all_n_family_crosscheck_failure",
                "target_claim_06_formula_ok": target_claim_06_formula_ok,
                "target_general_rows_match": target_general_matches,
            }
        )
    if not target_laminar_core_matches:
        discrepancies.append(
            {
                "id": "TARGET-CLAIM-07",
                "kind": "laminar_blindness_crosscheck_failure",
                "laminar_check_ok": laminar_check_ok,
                "target_claim_07_core_ok": target_claim_07_core_ok,
                "independent_laminar_blind": independent_laminar_blind,
            }
        )

    verdict_ledger = [
        {
            "target_claim_id": "01",
            "status": "replicated_with_qualification" if discrepancies else "replicated",
            "audit_verdict": (
                "Balanced matched-B connected profiles independently replicated on all "
                "7 unordered / 14 ordered cuts with both-side zero multiplicities; "
                f"{'qualifications ' + ','.join(d['id'] for d in discrepancies) if discrepancies else 'post-audit target reconciliation removes D1-D4 (cap 128, ordered cut wording, both-side zeros, [9,14] upper); no mathematical refutation.'}"
            ),
        },
        {
            "target_claim_id": "02",
            "status": "replicated",
            "audit_verdict": "R(T2)=8 exact independently verified: support 8, A|BCD flattening rank 8.",
        },
        {
            "target_claim_id": "03",
            "status": "replicated_with_refinement",
            "audit_verdict": (
                "Row-space obstruction sound for every basis row and arbitrary linear "
                "combination via exact polynomial square-minor certificate over C/Q; "
                "rank-8 row-space-span loophole, zero/empty-term and field checks pass. "
                "Strassen*Bell 14-term upper certificate replicated; current target carries [9,14]."
            ),
        },
        {
            "target_claim_id": "04",
            "status": "replicated_with_qualification",
            "audit_verdict": (
                "Concise tensors + same local dims + rank gap imply restriction "
                "incomparability and GL/LU inequivalence; verified. 'Genuinely connected' "
                "is party-level only (subsystem split rank 1), as target caveat states."
            ),
        },
        {
            "target_claim_id": "05",
            "status": "replicated_with_qualification",
            "audit_verdict": (
                "Scope/limitation claim accurate: no geometric price, universal spectral "
                "point or local-filter separation is constructed; open limits preserved. "
                "Audit adds: T1 is a graph tensor, both T1,T2 are in T_lq, all laminar "
                "quantum functionals are blind; ordinary rank upper bound tightened to 14. "
                "The cited round17_realize conditional equivalences were parsed as target "
                "data only and not independently re-audited in this lane; target claims 06-07 "
                "are audited in the follow-up entries below."
            ),
        },
        {
            "target_claim_id": "06",
            "status": "replicated",
            "audit_verdict": (
                "All-n>=4 family independently reconstructed for m=1,2,3 (all 14/30/62 "
                "ordered cuts) with local dims (4*2^m,4,4,2,...), supports (8*2^m,4*2^m), "
                "cut-rank formula r0*2^{# separated Bells} verified on all cuts, all cuts "
                "flat, balanced, connected, concise; exact R(T2_m)=4*2^m; generalized "
                "row-space no-rank-one obstruction (polynomial square minors per q, zero/empty/field "
                "cases) gives R(T1_m)>=4*2^m+1; explicit Strassen7 x Bell^(2^m) gives "
                "R(T1_m)<=7*2^m with m=1 14-term term-by-term rank-one verification; "
                "interval [4*2^m+1,7*2^m] open beyond lower bound; controlled lift caveat preserved."
            ),
        },
        {
            "target_claim_id": "07",
            "status": "replicated_with_scope_qualification",
            "audit_verdict": (
                "Both T1_m and T2_m lie in T_lq for all m (T1_m graph tensor route "
                "Botero Sec. 1.2/Prop. 4.12+Prop. 4.2; T2_m embedded unit-tensor "
                "product route Thm. 4.6+Prop. 4.2; flat-cut lemma route). All cuts flat "
                "with matched ranks, so every laminar quantum functional "
                "E_theta=E^theta=sum theta_b log2 R_b is identical on T1_m,T2_m for all m; "
                "n=4 enumeration 7 bipartitions, 3 crossing pairs, 64 laminar/64 non-laminar. "
                "Scope qualification D5: 'every spectral point on T_lq' is read as laminar "
                "quantum functionals and their universal extensions; no exotic points "
                "outside T_lq and no geometric-price separation claimed."
            ),
        },
    ]
    d1_resolved = bool(cap == actual_max_gram_dim == 128)
    d2_resolved = bool(cm_ok)
    d3_resolved = bool(d3_ok)
    d4_resolved = bool(d4_ok)
    post_audit_reconciliation = {
        "D1_matrix_max_dim_128": d1_resolved,
        "D2_ordered_cuts_no_double_count": d2_resolved,
        "D3_both_side_zero_multiplicities": d3_resolved,
        "D4_interval_9_14_and_strassen_check": d4_resolved,
        "D1_D4_all_resolved": bool(d1_resolved and d2_resolved and d3_resolved and d4_resolved),
        "target_matrix_max_dim_recorded": cap,
        "actual_max_gram_dim": actual_max_gram_dim,
        "target_cut_masks_wording": cm,
        "target_has_both_side_zero_keys_in_profiles_and_singletons": bool(d3_ok),
        "target_has_strassen_14_term_check": bool(target_checks.get("T1_explicit_strassen_bell_14_term_upper")),
        "target_claim_03_has_9_14": bool(any("[9,14]" in str(row.get("claim", "")) for row in target_claims)),
        "target_claim_06_has_7_times_2_pow_m": bool(any("7*2^m" in str(row.get("claim", "")) for row in target_claims)),
    }
    scope_qualifications = [
        {
            "id": "D5",
            "kind": "scope_wording_qualification",
            "target_claim": (
                "initial audited claim 07 wording: 'every spectral point on T_lq and its universal "
                "extension is blind on this family' (current target corrected after audit to "
                "laminar quantum functionals and their universal extensions)"
            ),
            "audit_finding": (
                "Independently verified: every laminar quantum functional F^theta "
                "(theta in P_lam) is a spectral point on T_lq (Botero Prop. 4.2), and "
                "every universal extension of such a functional agrees with it on T_lq; "
                "both T1_m,T2_m lie in T_lq and all laminar functionals take identical "
                "values determined by the matched flat cut ranks. The cited results do "
                "not assert that X(T_lq) consists only of laminar quantum functionals; "
                "arbitrary other points of X(T_lq) and exotic points outside T_lq are "
                "not covered. No mathematical refutation; target claim 07 was reworded after "
                "audit to explicitly say laminar quantum functionals and their universal "
                "extensions; D5 is resolved as a wording correction."
            ),
            "severity": "scope wording; mathematical core replicated; not a refutation",
        }
    ]
    target_claim_06_crosscheck = {
        "target_rows_present": bool(target_gen_rows),
        "target_general_rows_match_audit": bool(target_general_matches),
        "mismatches": general_mismatches,
        "target_claim_06_symbolic_formula_tokens_present": bool(target_claim_06_formula_ok),
        "independent_all_m_finite_consistency": bool(
            general_family.get("all_m_formula_finite_consistency")
        ),
    }
    target_claim_07_crosscheck = {
        "target_laminar_check_ok": bool(laminar_check_ok),
        "target_claim_07_core_tokens_present": bool(target_claim_07_core_ok),
        "independent_laminar_blind_all_m": bool(independent_laminar_blind),
        "target_claim_07_core_matches_audit": bool(target_laminar_core_matches),
        "scope_qualification_id": "D5",
    }
    return {
        "target_snapshot": target_snapshot["snapshot"],
        "target_parsed_only": True,
        "target_claims_count": len(target_claims),
        "target_claim_ids": [c["id"] for c in target_claims],
        "target_claim_statuses": {c["id"]: c["status"] for c in target_claims},
        "verdict_ledger": verdict_ledger,
        "post_audit_reconciliation": post_audit_reconciliation,
        "target_claim_06_general_family_crosscheck": target_claim_06_crosscheck,
        "target_claim_07_laminar_crosscheck": target_claim_07_crosscheck,
        "scope_qualifications": scope_qualifications,
        "target_profile_values_match_audit": bool(target_profile_matches),
        "target_obstruction_flags_match_audit": bool(target_obstruction_flags_match),
        "discrepancies": discrepancies,
        "refutations": [],
        "gaps": [
            *([d["id"] + " remains in target snapshot: " + d["kind"] for d in discrepancies]),
            "Exact rank of T1 remains open in [9,14] (audit interval), not pinned by row-space obstruction alone.",
            "Exact rank of T1_m in the all-n family remains open in [4*2^m+1,7*2^m].",
            "General universal spectral point / geometric-price separation for T1_m,T2_m remains open; only laminar/singleton quantum functionals and rank-based arguments are audited.",
            "D5 scope wording: target claim 07's 'every spectral point on T_lq' is read as laminar quantum functionals and their universal extensions; other points of X(T_lq) and exotic spectral points outside T_lq are not covered.",
            "Novelty search is bounded; Houlberg packet is unrefereed/AI-authored and its arXiv ID collides with an unrelated arXiv paper; paper asserts rank<=3q^6 per pair, not exact rank 3q^6.",
        ],
        "no_refutation_of_target_claims": True,
    }


# ---------------------------------------------------------------------------
# Top-level assembly
# ---------------------------------------------------------------------------

def cut_profiles_all(tensor: Dict[Tuple[int, int, int, int], int]) -> Dict[str, Any]:
    return {str(mask): cut_profile(tensor, mask) for mask in range(1, 15)}


def build_all(target_snapshot: Dict[str, Any] | None = None) -> Dict[str, Any]:
    T1 = tensor_T1()
    T2 = tensor_T2()
    profiles_T1 = cut_profiles_all(T1)
    profiles_T2 = cut_profiles_all(T2)

    checks: List[Dict[str, Any]] = []

    def check(name: str, ok: bool, detail: Any = None) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # 1. All 14 ordered cuts matched with dimensions, zeros, flatness.
    matched = all(
        profiles_T1[str(m)]["rank"] == profiles_T2[str(m)]["rank"]
        and profiles_T1[str(m)]["dim_S"] == profiles_T2[str(m)]["dim_S"]
        and profiles_T1[str(m)]["dim_comp"] == profiles_T2[str(m)]["dim_comp"]
        and profiles_T1[str(m)]["flat"]
        and profiles_T2[str(m)]["flat"]
        and profiles_T1[str(m)]["normalized_nonzero_eigenvalue"]
        == profiles_T2[str(m)]["normalized_nonzero_eigenvalue"]
        and profiles_T1[str(m)]["zero_multiplicity_S"]
        == profiles_T2[str(m)]["zero_multiplicity_S"]
        and profiles_T1[str(m)]["zero_multiplicity_comp"]
        == profiles_T2[str(m)]["zero_multiplicity_comp"]
        for m in range(1, 15)
    )
    check("all_14_ordered_cuts_matched_flat_with_dims_and_zeros", matched)

    # complement consistency
    complement_ok = True
    for m in range(1, 15):
        c = FULL_MASK ^ m
        if profiles_T1[str(m)]["rank"] != profiles_T1[str(c)]["rank"]:
            complement_ok = False
        if profiles_T1[str(m)]["zero_multiplicity_S"] != profiles_T1[str(c)]["zero_multiplicity_comp"]:
            complement_ok = False
        if profiles_T2[str(m)]["rank"] != profiles_T2[str(c)]["rank"]:
            complement_ok = False
    check("complement_cut_spectra_consistent", complement_ok)

    # 2. Balanced singletons
    singleton_audit_T1 = [singleton_marginal_is_identity(T1, p) for p in range(4)]
    singleton_audit_T2 = [singleton_marginal_is_identity(T2, p) for p in range(4)]
    balanced_ok = all(x["rho_equals_identity_over_dim"] for x in singleton_audit_T1 + singleton_audit_T2)
    check("balanced_singletons_rho_identity", balanced_ok, {"T1": singleton_audit_T1, "T2": singleton_audit_T2})

    # 3. Connected party-level all cut ranks > 1
    ranks_T1 = [profiles_T1[str(m)]["rank"] for m in range(1, 8)]
    ranks_T2 = [profiles_T2[str(m)]["rank"] for m in range(1, 8)]
    connected_ok = all(r > 1 for r in ranks_T1 + ranks_T2)
    check("connected_party_level_all_cut_ranks_gt_1", connected_ok, {"ranks_T1": ranks_T1, "ranks_T2": ranks_T2})

    # 4. Concise
    concise_T1 = [profiles_T1[str(1 << p)]["rank"] for p in range(4)] == list(DIMS)
    concise_T2 = [profiles_T2[str(1 << p)]["rank"] for p in range(4)] == list(DIMS)
    check("both_concise_singleton_ranks_equal_local_dims", concise_T1 and concise_T2)

    # 5. T2 exact rank 8
    T2_support = len(T2)
    T2_A_rank = profiles_T2["1"]["rank"]
    t2_exact_ok = T2_support == 8 and T2_A_rank == 8 and all(v == 1 for v in T2.values())
    check("T2_exact_rank_8_support_and_flattening", t2_exact_ok,
          {"support": T2_support, "A_flattening_rank": T2_A_rank})

    # 6. T1 row-space obstruction and ranks
    obs = row_space_obstruction()
    t1_ok = (
        obs["no_nonzero_rank_one_in_row_space"]
        and obs["A_row_rank"] == 8
        and obs["rank_interval_T1"] == [9, 14]
        and obs["upper_bounds"]["support_16_verified"]
        and obs["upper_bounds"]["strassen7_times_bell2_14_verified"]
    )
    check("T1_row_space_obstruction_rank_ge_9_and_upper_bounds", t1_ok,
          {"rank_interval": obs["rank_interval_T1"],
           "upper_bounds": obs["upper_bounds"],
           "symbolic_certificate": obs["symbolic_slice_certificate"]["square_minors_equal_variable_squares"]})

    # 7. Restriction/equiv
    restr = restriction_equivalence_audit(profiles_T1, profiles_T2, {"T1": obs, "T2": {"exact_rank": 8}})
    check("concise_rank_gap_restriction_incomparable_GL_LU_inequivalent",
          restr["concise"] and restr["restriction_incomparable"]
          and not restr["GL_equivalent"] and not restr["LU_equivalent"],
          restr)

    # 8. Construction caveat
    caveat = construction_caveat_audit()
    caveat_ok = (
        caveat["seed_M2_equals_T1_5_prod"]
        and caveat["seed_Delta4_equals_T2_5_prod"]
        and caveat["grouping_5to4_T1_matches"]
        and caveat["grouping_5to4_T2_matches"]
        and caveat["subsystem_flattening_rank_T1"] == 1
        and caveat["subsystem_flattening_rank_T2"] == 1
    )
    check("construction_caveat_split_A_reveals_seed_and_bell", caveat_ok, caveat)

    # 9. Graph tensor and T_lq / laminar
    gt = graph_and_Tlq_audit(T1, T2, profiles_T1, profiles_T2, {"T1": obs, "T2": {"exact_rank": 8}})
    gt_ok = (
        gt["graph"]["graph_tensor_equals_T1_exact"]
        and gt["graph"]["graph_cut_rank_formula_matches_all_14_ordered_cuts"]
        and gt["graph"]["reconstructed_weights_match"]
        and gt["T2_graph_status"]["support_code_excludes_graph_edge_code"]
        and not gt["T2_graph_status"]["GL_equivalent_to_graph_tensor"]
        and gt["T_lq_and_flat_lemma"]["T1_in_T_lq"]
        and gt["T_lq_and_flat_lemma"]["T2_in_T_lq"]
        and gt["T_lq_and_flat_lemma"]["laminar_functionals_blind"]
        and gt["T_lq_and_flat_lemma"]["laminar_subsets"] == 64
        and gt["T_lq_and_flat_lemma"]["crossing_pair_count"] == 3
    )
    check("T1_exact_graph_tensor_T2_not_graph_both_in_Tlq_laminar_blind", gt_ok,
          {"graph_equals_T1": gt["graph"]["graph_tensor_equals_T1_exact"],
           "T2_graph_code_excluded": gt["T2_graph_status"]["support_code_excludes_graph_edge_code"],
           "T1_in_Tlq": gt["T_lq_and_flat_lemma"]["T1_in_T_lq"],
           "T2_in_Tlq": gt["T_lq_and_flat_lemma"]["T2_in_T_lq"],
           "laminar_blind": gt["T_lq_and_flat_lemma"]["laminar_functionals_blind"]})

    # 9b. General all-n>=4 family T1_m/T2_m and all-m laminar blindness
    general_family = general_family_audit()
    laminar_all = laminar_blindness_all_m(general_family)
    gen_rows = general_family["finite_rows_m1_m2_m3"]
    gen_analysis_ok = bool(
        general_family["all_m_formula_finite_consistency"]
        and all(
            r["m1_matches_existing_definitions"]
            and r["cut_rank_formula_matches_all_cuts"]
            and r["all_cuts_flat_ranks_match"]
            and r["balanced_singletons"]
            and r["connected_all_cut_ranks_gt1"]
            and r["concise"]
            and r["A_flattening_rank_equals_dim_A"]
            and r["support_T1"] == 8 * (2 ** r["m"])
            and r["support_T2"] == 4 * (2 ** r["m"])
            for r in gen_rows
        )
    )
    check(
        "general_m1_m2_m3_dims_supports_cut_rank_formula_flat_balanced_connected_concise",
        gen_analysis_ok,
        {
            "rows": [
                {
                    "m": r["m"], "n": r["n"], "dims": r["dims"],
                    "supports": [r["support_T1"], r["support_T2"]],
                    "masks_checked": r["masks_checked"],
                    "cut_rank_formula_matches_all_cuts": r["cut_rank_formula_matches_all_cuts"],
                    "all_cuts_flat_ranks_match": r["all_cuts_flat_ranks_match"],
                    "balanced": r["balanced_singletons"],
                    "connected": r["connected_all_cut_ranks_gt1"],
                    "concise": r["concise"],
                }
                for r in gen_rows
            ],
            "symbolic_all_m": general_family["symbolic_all_m"],
        },
    )
    gen_rank_ok = bool(
        all(
            r["T2_exact_rank_verified"]
            and r["T2_exact_rank"] == 4 * (2 ** r["m"])
            and r["T1_rank_lower_verified"]
            and r["T1_rank_lower"] == 4 * (2 ** r["m"]) + 1
            and r["T1_strassen_upper_verified"]
            and r["T1_strassen_upper"] == 7 * (2 ** r["m"])
            and r["T1_rank_interval_certified"] == [4 * (2 ** r["m"]) + 1, 7 * (2 ** r["m"])]
            and r["support_decomposition_verified"]
            and r["strassen_lift"]["m2_seed_decomposition_verified"]
            and r["strassen_lift"]["sum_matches_T1"]
            and r["strassen_lift"]["terms"] == 7 * (2 ** r["m"])
            and r["row_space_certificate"]["no_nonzero_rank_one_in_row_space"]
            and r["row_space_certificate"]["square_minor_certificate_all_q"]
            and r["row_space_certificate"]["det_C_all_q"]
            and r["row_space_certificate"]["basis_evaluation_matches_generic_blocks"]
            and r["row_space_certificate"]["direct_sum_over_D_slices"]
            and r["row_space_certificate"]["sample_combinations_never_rank_one"]
            and (
                r["m"] != 1
                or r["strassen_lift"]["m1_term_by_term"]["all_terms_nonzero_rank_one"]
            )
            for r in gen_rows
        )
    )
    check(
        "general_T2_exact_rank_T1_row_space_lower_Strassen_upper_all_m1_m2_m3",
        gen_rank_ok,
        {
            "rows": [
                {
                    "m": r["m"],
                    "T2_exact_rank": r["T2_exact_rank"],
                    "T1_rank_lower": r["T1_rank_lower"],
                    "T1_strassen_upper": r["T1_strassen_upper"],
                    "T1_support_upper": r["T1_support_upper"],
                    "rank_interval": r["T1_rank_interval_certified"],
                    "no_rank_one_row_space": r["row_space_certificate"]["no_nonzero_rank_one_in_row_space"],
                    "m1_term_by_term": r["strassen_lift"]["m1_term_by_term"],
                }
                for r in gen_rows
            ],
            "rank_soundness_symbolic": general_family["symbolic_all_m"],
        },
    )
    gen_lift_ok = bool(
        all(
            r["graph_tensor_equals_T1"]
            and r["embedded_unit_product_equals_T2"]
            and r["subsystem_split_flattening_rank_T1"] == 1
            and r["subsystem_split_flattening_rank_T2"] == 1
            for r in gen_rows
        )
    )
    check(
        "general_controlled_lift_graph_tensor_embedded_product_subsystem_split_rank1",
        gen_lift_ok,
        {
            "rows": [
                {
                    "m": r["m"],
                    "graph_tensor_equals_T1": r["graph_tensor_equals_T1"],
                    "embedded_unit_product_equals_T2": r["embedded_unit_product_equals_T2"],
                    "subsystem_split_rank": [
                        r["subsystem_split_flattening_rank_T1"],
                        r["subsystem_split_flattening_rank_T2"],
                    ],
                    "controlled_lift_caveat": r["controlled_lift_caveat"],
                }
                for r in gen_rows
            ],
            "m1_existing_construction_caveat": caveat,
        },
    )
    laminar_ok = bool(
        laminar_all["all_m_degrees_flat_and_matched"]
        and laminar_all["n4_bipartition_count"] == 7
        and laminar_all["n4_crossing_pair_count"] == 3
        and laminar_all["n4_crossing_pairs"] == [[3, 5], [3, 6], [5, 6]]
        and laminar_all["n4_laminar_subsets"] == 64
        and laminar_all["n4_nonlaminar_subsets"] == 64
        and laminar_all["n4_all_laminar_subsets_equal_under_deterministic_weights"]
        and laminar_all["T_lq_membership_all_m"]["graph_tensor_equals_T1_verified_m1_m2_m3"]
        and laminar_all["T_lq_membership_all_m"]["embedded_unit_product_equals_T2_verified_m1_m2_m3"]
        and laminar_all["T_lq_membership_all_m"]["T1_m_in_T_lq_all_m"]
        and laminar_all["T_lq_membership_all_m"]["T2_m_in_T_lq_all_m"]
        and laminar_all["laminar_quantum_functionals_blind_all_m"]
        and laminar_all["n4_laminar_subsets"] == gt["T_lq_and_flat_lemma"]["laminar_subsets"]
        and laminar_all["n4_crossing_pairs"] == gt["T_lq_and_flat_lemma"]["crossing_pairs"]
    )
    check(
        "general_laminar_blindness_all_m_Tlq_flat_cut_lemma_n4_enumeration_scope",
        laminar_ok,
        {
            "flat_cut_lemma": laminar_all["flat_cut_lemma"],
            "n4_enumeration": {
                "bipartitions": laminar_all["n4_bipartition_count"],
                "crossing_pairs": laminar_all["n4_crossing_pairs"],
                "laminar_subsets": laminar_all["n4_laminar_subsets"],
                "nonlaminar_subsets": laminar_all["n4_nonlaminar_subsets"],
                "all_laminar_equal_under_deterministic_weights": laminar_all[
                    "n4_all_laminar_subsets_equal_under_deterministic_weights"
                ],
            },
            "T_lq_membership_all_m": laminar_all["T_lq_membership_all_m"],
            "blind_all_m": laminar_all["laminar_quantum_functionals_blind_all_m"],
            "scope": laminar_all["scope"],
        },
    )

    # 10. Target crosscheck if snapshot supplied
    crosscheck = None
    if target_snapshot is not None:
        independent_view = {
            "ordered_cut_profiles": {"T1": profiles_T1, "T2": profiles_T2},
            "row_space_obstruction": obs,
            "general_family": general_family,
            "laminar_blindness": laminar_all,
        }
        crosscheck = target_crosscheck_record(target_snapshot, independent_view)
        cc_ok = bool(
            crosscheck["target_profile_values_match_audit"]
            and crosscheck["target_obstruction_flags_match_audit"]
            and crosscheck["refutations"] == []
            and crosscheck["discrepancies"] == []
            and crosscheck["post_audit_reconciliation"]["D1_D4_all_resolved"]
            and crosscheck["target_claim_06_general_family_crosscheck"]["target_general_rows_match_audit"]
            and crosscheck["target_claim_07_laminar_crosscheck"]["target_claim_07_core_matches_audit"]
        )
        check(
            "target_data_parsed_as_data_replicated_D1_D4_resolved_claims_01_07_no_refutations",
            cc_ok,
            {
                "profile_match": crosscheck["target_profile_values_match_audit"],
                "obstruction_match": crosscheck["target_obstruction_flags_match_audit"],
                "D1_D4_all_resolved": crosscheck["post_audit_reconciliation"]["D1_D4_all_resolved"],
                "target_general_rows_match": crosscheck["target_claim_06_general_family_crosscheck"]["target_general_rows_match_audit"],
                "target_laminar_core_matches": crosscheck["target_claim_07_laminar_crosscheck"]["target_claim_07_core_matches_audit"],
                "discrepancy_ids": [d["id"] for d in crosscheck["discrepancies"]],
                "scope_qualification_ids": [q["id"] for q in crosscheck["scope_qualifications"]],
                "refutations": crosscheck["refutations"],
            },
        )

    # 11. Novelty record
    novelty = novelty_audit_record()
    check("novelty_verdict_recorded_with_sources", bool(novelty["verdict"] and novelty["closest_prior"]))

    # Unordered canonical view (masks 1..7; complements covered in ordered profiles)
    unordered = []
    for m in range(1, 8):
        unordered.append(
            {
                "canonical_mask": m,
                "cut_label": profiles_T1[str(m)]["cut_label"].split("|")[0]
                + "|"
                + profiles_T1[str(m)]["cut_label"].split("|")[1],
                "T1": profiles_T1[str(m)],
                "T2": profiles_T2[str(m)],
                "matched": True,
            }
        )

    failures = [c for c in checks if not c["ok"]]
    out = {
        "lane": "round17_fourparty_audit",
        "owner": "round17-fourparty-audit",
        "round": 17,
        "prefix": "R17FOURAUD-",
        "command": "python3 -m experiments.round17_fourparty_audit.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_fourparty_audit.py",
        "status_labels": {
            "proved": "symbolic proof plus exact integer/Fraction certificates in notes/core",
            "independently reproduced": "fresh non-importing reconstruction of target results from definitions",
            "numerically supported": "not used",
            "conjectural": "open residual questions only (exact R(T1) in [9,14]; general spectral/geometric price separator)",
            "refuted": "no target claim refuted",
        },
        "conventions": {
            "field": "tensors with integer/Q amplitudes, considered over Q and C; exact Fraction/int arithmetic",
            "no_sibling_imports": True,
            "sibling_data_parsed_only": True,
            "exact_arithmetic": "int/Fraction only; no floats/RNG/clock",
            "scope": "independent Level-I structural audit of round17_fourparty plus graph-tensor/T_lq and novelty audit",
        },
        "startup_web_search": {
            "tool": "web_search",
            "provider": "openai",
            "test_query": (
                "Round-17 follow-up audit startup query: Botero quantum functionals "
                "2604.18283 T_lq graph tensors; Houlberg 13/14; connected balanced "
                "four-party identical bipartition spectra rank separation"
            ),
            "response_id": "my09rwdijf0reh",
            "verified": True,
            "prior_audit_response_id": "my09eg04utlw42",
            "note": (
                "web_search verified at startup; response id my09rwdijf0reh recorded; "
                "Botero HTML fetched under my09s5jb442g9h; Houlberg packet/PDF under "
                "my09s5lu7joknt / my09squ1dcy65g"
            ),
        },
        "independent_reconstruction": {
            "dims": list(DIMS),
            "T1": {"support_size": len(T1), "norm_sq": sum(v * v for v in T1.values()),
                   "formula": "sum_{i,j,k,q in {0,1}} |(i,j,q)>_A |(j,k)>_B |(k,i)>_C |q>_D"},
            "T2": {"support_size": len(T2), "norm_sq": sum(v * v for v in T2.values()),
                   "formula": "sum_{i=0..3,q in {0,1}} |(i,q)>_A |i>_B |i>_C |q>_D"},
            "ordered_cut_profiles": {"T1": profiles_T1, "T2": profiles_T2},
            "unordered_cut_profiles_masks1to7": unordered,
            "matched_all_14_ordered": bool(matched),
            "balanced_singletons": {"T1": singleton_audit_T1, "T2": singleton_audit_T2},
            "connected_party_level": {"ok": bool(connected_ok), "ranks_T1_masks1to7": ranks_T1, "ranks_T2_masks1to7": ranks_T2},
            "concise": {"T1": bool(concise_T1), "T2": bool(concise_T2)},
        },
        "rank_audit": {
            "T2": {"support": T2_support, "A_flattening_rank": T2_A_rank, "exact_tensor_rank": 8},
            "T1": obs,
        },
        "restriction_and_equivalence": restr,
        "construction_caveat": caveat,
        "graph_tensor_and_Tlq": gt,
        "general_n_party_family": general_family,
        "laminar_blindness_all_m": laminar_all,
        "novelty_audit": novelty,
        "target_lane_crosscheck": crosscheck,
        "exact_checks": checks,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failures),
            "all_ok": len(failures) == 0,
        },
        "parameters": {
            "caps": {
                "dims": list(DIMS),
                "ordered_cuts_computed": "masks 1..14 (7 unordered pairs; both sides)",
                "max_dimension_side": 128,
                "max_active_rank_matrix": {"rows": 16, "cols": 16},
                "laminar_subsets_enumerated": "2^7 = 128",
                "tensor_support_max": 16,
                "polynomial_minors": "4 square 2x2 minors + det C over Q[x00,x10,x01,x11]",
                "general_family_m_values_checked": [1, 2, 3],
                "general_ordered_cuts_checked": {"m1": 14, "m2": 30, "m3": 62},
                "general_max_side_dim_by_m": general_family["max_side_dim_by_m"],
                "general_max_active_rows_by_m": general_family["max_active_rows_by_m"],
                "general_max_active_cols_by_m": general_family["max_active_cols_by_m"],
                "target_claim_count_audited": 7,
            },
            "exact_arithmetic": "int/Fraction",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_imports": True,
        },
        "open_risks": [
            "Exact tensor rank of T1 is certified only in [9,14]; row-space obstruction rules out rank 8 but does not exclude 9..13.",
            "Exact rank of general T1_m remains open in [4*2^m+1, 7*2^m] (certified lower/upper; support gives 8*2^m).",
            "No conclusion is drawn about general universal spectral points or geometric prices separating T1_m,T2_m beyond all laminar/singleton quantum functionals being blind; exotic points outside T_lq remain open.",
            "D5 scope wording: target claim 07's 'every spectral point on T_lq' is read as laminar quantum functionals and their universal extensions; arbitrary other points of X(T_lq) are not covered.",
            "Novelty search is bounded; absence of an identical pair in audited sources is not proof of novelty.",
            "Closest prior Houlberg packet is unrefereed/AI-authored and its aixiv URL id collides with an unrelated arxiv.org paper; its paper asserts rank<=3q^6 per pair (not exact rank 3q^6) and is used only for positioning.",
            "Target lane D1-D4 reconciliation verified resolved in the current snapshot; audit does not modify target files.",
        ],
        "sources": novelty["closest_prior"],
    }
    return out
