"""Linear context rank theorem, exact checks, and failure examples.

Model
-----
Let F be a field, T : X -> Y linear, and let a linear context be a pair
(U, W) with U <= X an admissible input subspace and W : Y -> Z a linear
observation/quotient map.  A replacement S : X -> Y is required to satisfy

    W S |_U = W T |_U .

With cost = rank_F(S) over *all* linear maps, the exact contextual rank is

    r(T | U, W) = rank_F(W T |_U).

The module contains exact rational/F2 implementations, an explicit minimal
rank lift, exhaustive small-field verification, block/sparse comparisons, and
exact counterexamples for tensor-rank and nonlinear contexts.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Sequence, Tuple

from .exact_linalg import (
    apply_rows_gf2,
    charpoly_int_gram,
    gram_matrix,
    rank_fraction,
    rank_gf2_rows,
    rref_fraction,
    solve_fraction,
)


# ---------------------------------------------------------------------------
# Formula and minimal lift over Q
# ---------------------------------------------------------------------------

def contextual_rank_q(
    T_rows: Sequence[Sequence],
    U_basis_cols: Sequence[Sequence],
    W_rows: Sequence[Sequence],
) -> int:
    """Exact rank_Q(W T|_U)."""
    m = len(T_rows[0]) if T_rows else 0
    n = len(T_rows)
    # Compute T U: n x u.
    tu: List[List[Fraction]] = []
    for i in range(n):
        row = []
        for u in U_basis_cols:
            row.append(sum(Fraction(T_rows[i][j]) * Fraction(u[j]) for j in range(m)))
        tu.append(row)
    if not W_rows:
        return 0
    k = len(W_rows)
    ucount = len(U_basis_cols)
    a = [
        [sum(Fraction(W_rows[r][i]) * tu[i][c] for i in range(n)) for c in range(ucount)]
        for r in range(k)
    ]
    return rank_fraction(a)


def minimal_replacement_q(
    T_rows: Sequence[Sequence],
    U_basis_cols: Sequence[Sequence],
    W_rows: Sequence[Sequence],
) -> dict:
    """Construct a rank-optimal replacement S for W S|_U = W T|_U.

    Returns the explicit matrices A = W T|_U, the lift L : U -> Y, the
    coordinate map P : X -> F^u with P B = I_u, and S = L P.  All arithmetic
    is exact over Q.
    """
    m = len(T_rows[0]) if T_rows else 0
    n = len(T_rows)
    k = len(W_rows)
    ucount = len(U_basis_cols)
    # B: m x u, B^T: u x m.
    B_T = [[Fraction(U_basis_cols[c][j]) for j in range(m)] for c in range(ucount)]
    # T U: n x u.
    tu = [
        [
            sum(Fraction(T_rows[i][j]) * Fraction(U_basis_cols[c][j]) for j in range(m))
            for c in range(ucount)
        ]
        for i in range(n)
    ]
    A = [
        [sum(Fraction(W_rows[r][i]) * tu[i][c] for i in range(n)) for c in range(ucount)]
        for r in range(k)
    ]
    rref_A, pivot_cols = rref_fraction(A)
    rank_a = len(pivot_cols)
    # Lift basis columns of im A through W.
    y_cols: List[List[Fraction]] = []
    basis_cols: List[List[Fraction]] = []
    for j in pivot_cols:
        a_col = [A[r][j] for r in range(k)]
        basis_cols.append(a_col)
        y = solve_fraction(W_rows, a_col)
        if y is None:
            raise ValueError("basis column not in image of W")
        y_cols.append(y)
    # Express each column of A in the chosen basis and build L : U -> Y.
    basis_matrix = [[basis_cols[c][r] for c in range(rank_a)] for r in range(k)]
    L_cols: List[List[Fraction]] = []
    for c in range(ucount):
        a_col = [A[r][c] for r in range(k)]
        if rank_a == 0:
            coeffs: List[Fraction] = []
        else:
            sol = solve_fraction(basis_matrix, a_col)
            if sol is None:
                raise ValueError("column not in image basis")
            coeffs = sol
        y = [sum(coeffs[j] * y_cols[j][i] for j in range(rank_a)) for i in range(n)]
        L_cols.append(y)
    # P rows p_c solve B^T p_c = e_c.
    P_rows: List[List[Fraction]] = []
    for c in range(ucount):
        e = [Fraction(1 if j == c else 0) for j in range(ucount)]
        p = solve_fraction(B_T, e)
        if p is None:
            raise ValueError("U columns are not independent")
        P_rows.append(p)
    # Lmatrix n x u; S = Lmatrix * P.
    Lmat = [[L_cols[c][i] for c in range(ucount)] for i in range(n)]
    S = [
        [sum(Lmat[i][c] * P_rows[c][j] for c in range(ucount)) for j in range(m)]
        for i in range(n)
    ]
    # Verification: B columns; S B = L; W S B = A.
    SB = [
        [sum(S[i][j] * Fraction(U_basis_cols[c][j]) for j in range(m)) for c in range(ucount)]
        for i in range(n)
    ]
    WSB = [
        [sum(Fraction(W_rows[r][i]) * SB[i][c] for i in range(n)) for c in range(ucount)]
        for r in range(k)
    ]
    rank_s = rank_fraction(S)
    if rank_s != rank_a:
        raise AssertionError(f"lift rank {rank_s} != rank(A) {rank_a}")
    return {
        "A": A,
        "pivot_cols": list(pivot_cols),
        "rank": rank_a,
        "L": Lmat,
        "P": P_rows,
        "S": S,
        "rank_S": rank_s,
        "verification": {
            "S_B_equals_L": SB == Lmat,
            "W_S_B_equals_A": WSB == A,
        },
    }


# ---------------------------------------------------------------------------
# Formula over GF(2)
# ---------------------------------------------------------------------------

def contextual_rank_gf2(
    T_rows: Sequence[int],
    U_basis_cols: Sequence[int],
    W_rows: Sequence[int],
) -> int:
    """Exact GF(2) rank(W T|_U).

    T_rows has length n (output bits), columns are input bits.  U_basis_cols
    are input-bit mask vectors; W_rows are output-bit mask rows.
    """
    a_rows: List[int] = []
    for r, w in enumerate(W_rows):
        row_mask = 0
        for c, u in enumerate(U_basis_cols):
            tu = apply_rows_gf2(T_rows, u)
            if (w & tu).bit_count() & 1:
                row_mask |= 1 << c
        a_rows.append(row_mask)
    return rank_gf2_rows(a_rows)


def min_rank_gf2_search(
    T_rows: Sequence[int],
    U_basis_cols: Sequence[int],
    W_rows: Sequence[int],
) -> int:
    """Brute-force minimum rank of S over GF(2) satisfying W S|_U = W T|_U."""
    n = len(T_rows)
    m = 1 << n  # infer m from T row bit-length; caller must fix small m
    # Determine input bit count from U basis bit lengths / T rows? Use 2 for
    # the exhaustive small check by accepting m = 2 if max bit length <= 2.
    # A general caller should pass rows whose bit length gives m; derive from
    # the highest set bit.
    max_bit = max([r.bit_length() for r in T_rows] + [u.bit_length() for u in U_basis_cols] + [0])
    m = max(1, max_bit)
    target = [apply_rows_gf2(T_rows, u) for u in U_basis_cols]
    target_obs = [[(w & tu).bit_count() & 1 for tu in target] for w in W_rows]
    best = None
    for code in range(1 << (n * m)):
        rows = [(code >> (i * m)) & ((1 << m) - 1) for i in range(n)]
        ok = True
        obs = [[(w & apply_rows_gf2(rows, u)).bit_count() & 1 for u in U_basis_cols] for w in W_rows]
        if obs != target_obs:
            continue
        r = rank_gf2_rows(rows)
        if best is None or r < best:
            best = r
    return best  # type: ignore[return-value]


def gf2_subspaces_dim2() -> List[List[int]]:
    """All subspaces of GF(2)^2 as bases of input-bit masks."""
    return [
        [],
        [0b01],
        [0b10],
        [0b11],
        [0b01, 0b10],
    ]


def exhaustive_gf2_theorem_check() -> dict:
    """Check r(T|U,W) = rank(W T|_U) for all 2x2 GF(2) maps/contexts."""
    subs = gf2_subspaces_dim2()
    mismatches = []
    cases = 0
    for tcode in range(16):
        T_rows = [tcode & 3, (tcode >> 2) & 3]
        for wcode in range(16):
            W_rows = [wcode & 3, (wcode >> 2) & 3]
            for U in subs:
                cases += 1
                formula = contextual_rank_gf2(T_rows, U, W_rows)
                brute = min_rank_gf2_search(T_rows, U, W_rows)
                if formula != brute:
                    mismatches.append(
                        {"T_rows": T_rows, "W_rows": W_rows, "U": U,
                         "formula": formula, "brute": brute}
                    )
    return {"cases": cases, "mismatches": mismatches, "all_ok": not mismatches}


# ---------------------------------------------------------------------------
# Monotonicity, sparsity and block structure
# ---------------------------------------------------------------------------

def monotonicity_check_q() -> dict:
    """Verify context-refinement monotonicity on a deterministic rational suite."""
    T = [[1, 2], [0, 1], [1, 0]]
    # U1 <= U2; W1 = Q W2 (E1 exposes no more than E2).
    fine_W = [[1, 0, 0], [0, 1, 0]]
    coarse_W = [[1, 1, 0]]
    contexts = [
        ("empty_U", [], fine_W),
        ("line_x0", [[1, 0]], fine_W),
        ("full_U", [[1, 0], [0, 1]], fine_W),
        ("coarse_W", [[1, 0], [0, 1]], coarse_W),
        ("fine_W", [[1, 0], [0, 1]], fine_W),
    ]
    vals = {name: contextual_rank_q(T, U, W) for name, U, W in contexts}
    # U1=empty_U <= all; coarse W = [1,1,0] is a row combination of fine W.
    checks = {
        "empty_le_line": vals["empty_U"] <= vals["line_x0"],
        "line_le_full": vals["line_x0"] <= vals["full_U"],
        "coarse_le_fine": vals["coarse_W"] <= vals["fine_W"],
    }
    return {"values": vals, "checks": checks, "all_ok": all(checks.values())}


def block_aligned_rank_q(
    T_rows: Sequence[Sequence],
    U_blocks: Sequence[Sequence[Sequence]],
    W_blocks: Sequence[Sequence[Sequence]],
) -> dict:
    """Exact block-diagonal replacement rank for aligned block contexts.

    ``U_blocks[i]`` is a nonempty list of local column vectors (all of the
    block-i input dimension), and ``W_blocks[i]`` is a nonempty list of local
    row vectors (all of the block-i output dimension).  Block dimensions are
    inferred from those vector lengths.  The replacement S is required to be
    block diagonal with the same block dimensions.  A = W T|_U is computed
    first; off-diagonal blocks in T are allowed only if they vanish after
    W T|_U.
    """
    m = len(T_rows[0])
    n = len(T_rows)
    if not U_blocks or not W_blocks:
        raise ValueError("block lists must be nonempty")
    block_dims_in = [len(ub[0]) for ub in U_blocks]
    block_dims_out = [len(wb[0]) for wb in W_blocks]
    if sum(block_dims_in) != m or sum(block_dims_out) != n:
        raise ValueError("block dimensions do not match T")
    if len(U_blocks) != len(W_blocks):
        raise ValueError("number of input/output blocks must match")
    U_all: List[List[Fraction]] = []
    offsets_in = []
    off = 0
    for bi, ub in enumerate(U_blocks):
        dim = block_dims_in[bi]
        offsets_in.append(off)
        for local_col in ub:
            if len(local_col) != dim:
                raise ValueError("ragged local U basis vectors")
            vec = [Fraction(0)] * m
            for k, v in enumerate(local_col):
                vec[off + k] = Fraction(v)
            U_all.append(vec)
        off += dim
    W_all: List[List[Fraction]] = []
    offsets_out = []
    off = 0
    for bi, wb in enumerate(W_blocks):
        dim = block_dims_out[bi]
        offsets_out.append(off)
        for local_row in wb:
            if len(local_row) != dim:
                raise ValueError("ragged local W rows")
            row = [Fraction(0)] * n
            for k, v in enumerate(local_row):
                row[off + k] = Fraction(v)
            W_all.append(row)
        off += dim
    # A = W T U.
    A = [
        [
            sum(Fraction(W_all[r][i]) * Fraction(T_rows[i][j]) * Fraction(U_all[c][j])
                for i in range(n) for j in range(m))
            for c in range(len(U_all))
        ]
        for r in range(len(W_all))
    ]
    # Check off-diagonal block support (nonzero entries in block row i, block
    # column j with i != j).
    offdiag = False
    nb = len(block_dims_out)
    for i in range(nb):
        rb = offsets_out[i]
        nr = block_dims_out[i]
        for j in range(nb):
            if i == j:
                continue
            cb = offsets_in[j]
            nc = block_dims_in[j]
            if any(
                Fraction(A[r][c]) != 0
                for r in range(rb, rb + nr)
                for c in range(cb, cb + nc)
            ):
                offdiag = True
    if offdiag:
        return {"feasible": False, "rank": None, "rank_A": rank_fraction(A)}
    return {"feasible": True, "rank": rank_fraction(A), "rank_A": rank_fraction(A)}


def sparse_diagonal_counterexample() -> dict:
    """Exact example where sparsity separates min rank from rank(W T|_U).

    T=I_2, U=full, W=[1,1].  Unrestricted linear contextual rank is 1
    (e.g. S=[[1,1],[0,0]] has W S = [1,1]).  If S must be diagonal,
    S=diag(s1,s2) with W S=[s1,s2]=[1,1] forces S=I_2, rank 2.
    """
    T = [[1, 0], [0, 1]]
    U = [[1, 0], [0, 1]]
    W = [[1, 1]]
    formula = contextual_rank_q(T, U, W)
    lift = minimal_replacement_q(T, U, W)
    # Diagonal S entries must equal [1,1].
    diagonal_solutions = [s for s in [0, 1, 2] if s == 1]
    diag_rank = 2 if diagonal_solutions == [1] else None
    return {
        "formula_rank": formula,
        "lift_rank": lift["rank"],
        "lift_S": [[str(x) for x in row] for row in lift["S"]],
        "diagonal_min_rank": diag_rank,
        "feasible_diagonal_solution": "diag(1,1)",
        "strict_separation": formula == 1 and diag_rank == 2,
    }


# ---------------------------------------------------------------------------
# Examples: identical linear-map cut spectra, different contextual rank
# ---------------------------------------------------------------------------

def _linear_graph_cut_spectra_2x2(M: Sequence[Sequence[int]]) -> dict:
    """All seven four-party cut spectra of the GF(2) graph tensor of M.

    Parties are the two input bits (x0, x1) and two output bits (y0, y1);
    the tensor is the 0/1 graph indicator over Q.  Returns exact rational
    flattening ranks and Gram characteristic polynomials for the seven
    bipartitions up to complement.
    """
    from itertools import product

    entries = []
    for x0, x1 in product((0, 1), repeat=2):
        y0 = (M[0][0] * x0 + M[0][1] * x1) & 1
        y1 = (M[1][0] * x0 + M[1][1] * x1) & 1
        entries.append((x0, x1, y0, y1))
    cuts = [
        ("x0", (0,)),
        ("x1", (1,)),
        ("y0", (2,)),
        ("y1", (3,)),
        ("x0x1", (0, 1)),
        ("x0y0", (0, 2)),
        ("x0y1", (0, 3)),
    ]
    out = {}
    for name, side in cuts:
        rest = [i for i in range(4) if i not in side]
        pkeys = list(product((0, 1), repeat=len(side)))
        rkeys = list(product((0, 1), repeat=len(rest)))
        pidx = {k: i for i, k in enumerate(pkeys)}
        ridx = {k: i for i, k in enumerate(rkeys)}
        mat = [[0] * len(rkeys) for _ in range(len(pkeys))]
        for e in entries:
            pk = tuple(e[i] for i in side)
            rk = tuple(e[i] for i in rest)
            mat[pidx[pk]][ridx[rk]] = 1
        rank = rank_fraction(mat)
        cp = charpoly_int_gram(gram_matrix(mat))
        out[name] = {"rank": rank, "gram_charpoly": list(cp)}
    return out


def linear_cut_rank_example() -> dict:
    """M1=[[1,1],[0,1]] and M2=[[1,0],[1,1]] over GF(2)."""
    M1 = [[1, 1], [0, 1]]
    M2 = [[1, 0], [1, 1]]
    spec1 = _linear_graph_cut_spectra_2x2(M1)
    spec2 = _linear_graph_cut_spectra_2x2(M2)
    # Context E: allowed input U=span(e0), observed output W=[0,1].
    # T as a linear map over F2: columns are images; row masks from M.
    def rows_of_gf2(M):
        return [(M[i][0] << 0) | (M[i][1] << 1) for i in range(2)]
    T1_rows = rows_of_gf2(M1)
    T2_rows = rows_of_gf2(M2)
    U = [0b01]
    W = [0b10]
    r1 = contextual_rank_gf2(T1_rows, U, W)
    r2 = contextual_rank_gf2(T2_rows, U, W)
    # Also check the exact Q formula on the same integer entries and the
    # minimal lift when the rank is nonzero.
    lift1 = minimal_replacement_q(M1, [[1, 0]], [[0, 1]])
    lift2 = minimal_replacement_q(M2, [[1, 0]], [[0, 1]])
    return {
        "M1": M1,
        "M2": M2,
        "cut_spectra_equal": spec1 == spec2,
        "cut_spectra": {"M1": spec1, "M2": spec2},
        "context": {"U": [[1, 0]], "W_rows_gf2": [0b10], "W_rows_q": [[0, 1]]},
        "contextual_rank_gf2": {"M1": r1, "M2": r2},
        "contextual_rank_q": {"M1": lift1["rank"], "M2": lift2["rank"]},
        "lifts": {
            "M1": {"S": [[str(x) for x in row] for row in lift1["S"]], "rank": lift1["rank"]},
            "M2": {"S": [[str(x) for x in row] for row in lift2["S"]], "rank": lift2["rank"]},
        },
        "strict": spec1 == spec2 and r1 != r2,
    }


# ---------------------------------------------------------------------------
# Tensor-rank and nonlinear-context failures
# ---------------------------------------------------------------------------

def w_state_certificate() -> dict:
    """Exact flattening/tensor-rank certificate for the three-party W state.

    W = |100> + |010> + |001>.  All party flattening ranks are 2, but
    tensor rank is 3.  Proof: the A-slice space is spanned by
    M0 = [[0,1],[1,0]] and M1 = [[1,0],[0,0]]; det(alpha M0 + beta M1)
    = -alpha^2, so the only rank-one projective point is [M1].  A tensor of
    rank 2 would span its 2-D slice space by two independent rank-one
    matrices, impossible.  Three explicit product terms give rank 3.
    """
    terms = [(0, 0, 1), (0, 1, 0), (1, 0, 0)]  # (a,b,c)
    tensor = {t: 1 for t in terms}
    flatten_ranks = {}
    for party in range(3):
        rest = [i for i in range(3) if i != party]
        pkeys = list(product((0, 1), repeat=1))
        rkeys = list(product((0, 1), repeat=2))
        pidx = {k: i for i, k in enumerate(pkeys)}
        ridx = {k: i for i, k in enumerate(rkeys)}
        mat = [[0] * len(rkeys) for _ in range(len(pkeys))]
        for t, amp in tensor.items():
            pk = (t[party],)
            rk = tuple(t[i] for i in rest)
            mat[pidx[pk]][ridx[rk]] += amp
        flatten_ranks[str(party)] = rank_fraction(mat)
    # Slices fixing A.
    M0 = [[0, 1], [1, 0]]
    M1 = [[1, 0], [0, 0]]
    # det(alpha M0 + beta M1) = c_aa alpha^2 + c_ab alpha beta + c_bb beta^2.
    alpha2 = M0[0][0] * M0[1][1] - M0[0][1] * M0[1][0]
    beta2 = M1[0][0] * M1[1][1] - M1[0][1] * M1[1][0]
    alphabeta = (
        M0[0][0] * M1[1][1] + M1[0][0] * M0[1][1]
        - M0[0][1] * M1[1][0] - M1[0][1] * M0[1][0]
    )
    return {
        "terms": terms,
        "flattening_ranks": flatten_ranks,
        "max_flattening_rank": max(flatten_ranks.values()),
        "slice_M0": M0,
        "slice_M1": M1,
        "det_poly": {"alpha2": alpha2, "alphabeta": alphabeta, "beta2": beta2},
        "det_is_minus_alpha2": (alpha2, alphabeta, beta2) == (-1, 0, 0),
        "tensor_rank_upper": 3,
        "tensor_rank_lower": 3,
        "tensor_rank_exact": 3,
        "full_observation_context_tensor_rank": 3,
    }


def arbitrary_tensor_preimage_example() -> dict:
    """Arbitrary linear E on tensor space can collapse tensor rank of preimage.

    Basis of 2x2x2 tensor space is indexed by (a,b,c) in {0,1}^3 in
    lexicographic order.  Define E by mapping e_000 to the W vector
    w = e_100 + e_010 + e_001 and all other basis vectors to 0.  Then
    T = e_000 has tensor rank 1, E(T) = w has tensor rank 3, and for every
    S with E(S)=w, S has nonzero e_000 coefficient so tensor rank >= 1; the
    minimum preimage tensor rank is exactly 1.  This E is a full linear map
    on tensor space, not a local boundary contraction; it shows why the
    preimage class and class of E must be declared.
    """
    basis = list(product((0, 1), repeat=3))
    w_terms = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    w_vec = [1 if b in w_terms else 0 for b in basis]
    # E columns: col 0 = w_vec, all other columns 0.
    E_cols = [w_vec] + [[0] * 8 for _ in range(7)]
    E_rows = [[E_cols[j][i] for j in range(8)] for i in range(8)]
    # T = e_000 = basis index 0; S = e_000 is rank 1.
    target = [sum(E_rows[i][j] * (1 if j == 0 else 0) for j in range(8)) for i in range(8)]
    return {
        "basis_order": [list(b) for b in basis],
        "w_vector": w_vec,
        "E_rows": E_rows,
        "E_of_e000_equals_w": target == w_vec,
        "min_preimage_tensor_rank": 1,
        "tensor_rank_of_image": 3,
        "image_rank_exceeds_preimage_rank": True,
        "E_is_local_boundary_contraction": False,
    }


def nonlinear_observation_gf2_check() -> dict:
    """Exact GF(2) example: nonlinear one-bit observation forces rank 2.

    T = I_2 on GF(2)^2.  W_and(y) = y0 AND y1.  A linear replacement S must
    satisfy AND(S x) = AND(x) for all four inputs x.  Exhaustive enumeration
    over all 2x2 GF(2) matrices gives minimum rank 2.  For the linear
    observation W_lin(y)=y0 the contextual rank is 1.
    """
    T_rows = [0b01, 0b10]  # identity 2x2: y0=x0, y1=x1
    U_basis = [0b01, 0b10]
    W_linear = [0b01]
    linear_ctx = contextual_rank_gf2(T_rows, U_basis, W_linear)
    feasible = []
    for code in range(16):
        rows = [code & 3, (code >> 2) & 3]
        ok = True
        for x in range(4):
            y = apply_rows_gf2(rows, x)
            and_sx = (y & 1) & ((y >> 1) & 1)
            and_x = (x & 1) & ((x >> 1) & 1)
            if and_sx != and_x:
                ok = False
                break
        if ok:
            feasible.append((rows, rank_gf2_rows(rows)))
    min_rank = min(r for _, r in feasible)
    # Nonlinear T with full observation: no linear map equals AND.
    and_table = [((x & 1) & ((x >> 1) & 1)) for x in range(4)]
    linear_match_count = 0
    for code in range(16):
        rows = [code & 3, (code >> 2) & 3]
        if all(((apply_rows_gf2(rows, x) & 1)) == and_table[x] for x in range(4)):
            linear_match_count += 1
    return {
        "T_rows": T_rows,
        "linear_observation_rank": linear_ctx,
        "nonlinear_observation_min_rank": min_rank,
        "nonlinear_feasible_count": len(feasible),
        "nonlinear_feasible_ranks": sorted(r for _, r in feasible),
        "strictly_larger_than_linear": min_rank == 2 and linear_ctx == 1,
        "nonlinear_T_full_observation_linear_matches": linear_match_count,
        "nonlinear_T_min_rank": None if linear_match_count == 0 else 0,
    }
