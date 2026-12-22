"""Exact/modular linear algebra, cut spectra, MPO bond dimensions and g.

Exactness labels
----------------
* ``rational_rank`` is an exact rank over Q.  It is computed by deduplicating
  rows and columns, then either (a) a modular rank that equals a structural
  dimension upper bound (hence certifies the exact rank because every field
  rank is <= the Q rank <= the dimension bound), or (b) fraction-free
  Bareiss elimination over Z.
* GF(2) and mod-1000003 ranks are always reported separately as modular
  cross-checks / lower bounds on the rational rank.
* Gram characteristic polynomials are exact integer polynomials computed by
  SymPy from the exact integer Gram matrix on the smaller side of a
  flattening.  Their coefficient tuples are an exact certificate of the
  singular spectrum (with zero multiplicity determined by the matrix shape).
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

import sympy


# ---------------------------------------------------------------------------
# Bitmask / GF(2) utilities
# ---------------------------------------------------------------------------


def gf2_rank(rows: Iterable[int]) -> int:
    basis: Dict[int, int] = {}
    rank = 0
    for row in rows:
        x = int(row)
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                rank += 1
                break
    return rank


def gf2_rowspace_basis(rows: Iterable[int]) -> List[int]:
    basis: Dict[int, int] = {}
    for row in rows:
        x = int(row)
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return [basis[k] for k in sorted(basis, reverse=True)]


def gf2_nullspace(rows: Iterable[int], ncols: int) -> List[int]:
    """Basis of {v in GF(2)^ncols : row . v = 0 for all rows}."""
    # Row reduce with explicit pivot columns.
    mat = [int(r) for r in rows if r]
    pivots: List[int] = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, len(mat)):
            if (mat[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        for i in range(len(mat)):
            if i != r and ((mat[i] >> c) & 1):
                mat[i] ^= mat[r]
        pivots.append(c)
        r += 1
        if r == len(mat):
            break
    free = [c for c in range(ncols) if c not in set(pivots)]
    basis = []
    for f in free:
        v = 1 << f
        for row_idx, pcol in enumerate(pivots):
            if (mat[row_idx] >> f) & 1:
                v |= 1 << pcol
        basis.append(v)
    return basis


def gf2_mat_vec(rows: Sequence[int], x: int) -> int:
    y = 0
    for i, r in enumerate(rows):
        if ((r & x).bit_count() & 1):
            y |= 1 << i
    return y


# ---------------------------------------------------------------------------
# Exact rational rank (dedup + modular certificate + Bareiss)
# ---------------------------------------------------------------------------


def rank_mod_prime_dense(rows: Sequence[Sequence[int]], p: int) -> int:
    if not rows:
        return 0
    A = [[int(x) % p for x in row] for row in rows]
    m = len(A)
    n = len(A[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c]:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c], p - 2, p)
        rowr = A[r]
        for i in range(r + 1, m):
            if A[i][c]:
                f = (A[i][c] * inv) % p
                rowi = A[i]
                for j in range(c, n):
                    rowi[j] = (rowi[j] - f * rowr[j]) % p
        r += 1
        if r == m:
            break
    return r


def bareiss_rank(rows: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q by fraction-free Gaussian elimination."""
    if not rows:
        return 0
    A = [[int(x) for x in row] for row in rows]
    m = len(A)
    n = len(A[0])
    rank = 0
    prev = 1
    for c in range(n):
        piv = None
        for i in range(rank, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        pivot = A[rank][c]
        for i in range(rank + 1, m):
            aic = A[i][c]
            if aic == 0:
                # Bareiss still scales the rest of the row by pivot/prev.
                for j in range(c + 1, n):
                    A[i][j] = (A[i][j] * pivot) // prev
            else:
                rowi = A[i]
                rowr = A[rank]
                for j in range(c + 1, n):
                    num = rowi[j] * pivot - aic * rowr[j]
                    q, rem = divmod(num, prev)
                    if rem != 0:
                        raise ArithmeticError("Bareiss exact division failed")
                    rowi[j] = q
            A[i][c] = 0
        prev = pivot
        rank += 1
        if rank == m:
            break
    return rank


def _bit_rows_to_dense(row_masks: Sequence[int], active_cols: Sequence[int]) -> List[List[int]]:
    out = []
    for mask in row_masks:
        out.append([(mask >> c) & 1 for c in active_cols])
    return out


def exact_rank_from_bit_rows(
    row_bits: Sequence[int],
    ncols: int,
    *,
    compute_crosschecks: bool = True,
) -> dict:
    """Exact rank over Q of an integer 0/1 matrix given row bitmasks.

    Structural reduction deduplicates nonzero rows and drops all-zero columns;
    all upper bounds used for certificates are ordinary dimension bounds.
    """
    nonzero = [int(r) for r in row_bits if int(r)]
    gf2 = gf2_rank(nonzero)
    if not nonzero:
        return {
            "rational_rank": 0,
            "rank_status": "exact_rational",
            "exact_method": "zero_matrix",
            "dimension_upper_bound": 0,
            "unique_nonzero_rows": 0,
            "active_columns": 0,
            "unique_nonzero_columns": 0,
            "gf2_rank": 0,
            "mod_1000003_rank": 0,
            "modular_ranks_are_lower_bounds": True,
        }
    unique_rows = sorted(set(nonzero))
    active_cols = []
    union = 0
    for r in unique_rows:
        union |= r
    for c in range(ncols):
        if (union >> c) & 1:
            active_cols.append(c)
    # Unique nonzero columns (as bitmasks over unique rows) for a tighter bound.
    col_masks = []
    for k, c in enumerate(active_cols):
        cm = 0
        for i, r in enumerate(unique_rows):
            if (r >> c) & 1:
                cm |= 1 << i
        col_masks.append(cm)
    unique_cols = len(set(col_masks))
    bound = min(len(unique_rows), len(active_cols), unique_cols)

    # Dense reduced matrix for modular/Bareiss checks.
    dense = _bit_rows_to_dense(unique_rows, active_cols)
    if gf2 == bound:
        rational = bound
        method = "modular_rank_equals_dimension_bound"
        mod_p = bound  # no need to compute separately; GF(2) certifies
        if compute_crosschecks:
            # Compute mod p only if requested and not the certificate.
            mod_p = rank_mod_prime_dense(dense, 1000003)
    else:
        mod_p = rank_mod_prime_dense(dense, 1000003) if compute_crosschecks else 0
        if mod_p == bound:
            rational = bound
            method = "mod_1000003_equals_dimension_bound"
        else:
            rational = bareiss_rank(dense)
            method = "bareiss_exact"
    # Cross-check modular ranks never exceed rational rank.
    if gf2 > rational or (compute_crosschecks and mod_p > rational):
        raise AssertionError("modular rank exceeds exact rational rank")
    return {
        "rational_rank": rational,
        "rank_status": "exact_rational",
        "exact_method": method,
        "dimension_upper_bound": bound,
        "unique_nonzero_rows": len(unique_rows),
        "active_columns": len(active_cols),
        "unique_nonzero_columns": unique_cols,
        "gf2_rank": gf2,
        "mod_1000003_rank": mod_p,
        "modular_ranks_are_lower_bounds": True,
    }


def exact_rank_dense(rows: Sequence[Sequence[int]], compute_crosschecks: bool = True) -> dict:
    """Exact rank helper for dense matrices (converted through bit rows)."""
    if not rows:
        return exact_rank_from_bit_rows([], 0, compute_crosschecks=compute_crosschecks)
    ncols = len(rows[0])
    row_bits = []
    for row in rows:
        m = 0
        for j, v in enumerate(row):
            if v:
                m |= 1 << j
        row_bits.append(m)
    return exact_rank_from_bit_rows(row_bits, ncols, compute_crosschecks=compute_crosschecks)


# ---------------------------------------------------------------------------
# Port flattenings, spectra, time cuts, MPO
# ---------------------------------------------------------------------------


def encode_ports(vals: Mapping[Tuple[str, int], int], ports: Sequence[Tuple[str, int]]) -> int:
    idx = 0
    for k, p in enumerate(ports):
        idx |= (int(vals[p]) & 1) << k
    return idx


def indicator_bit_rows(
    port_entries: Sequence[Mapping[Tuple[str, int], int]],
    ports_a: Sequence[Tuple[str, int]],
    ports_b: Sequence[Tuple[str, int]],
) -> Tuple[List[int], int, int]:
    """Boolean-support flattening matrix as row bitmasks over ports_b."""
    n_rows = 0  # computed from port count by caller; bit rows can omit zero rows
    nb = len(ports_b)
    row_masks: Dict[int, int] = {}
    for vals in port_entries:
        r = encode_ports(vals, ports_a)
        c = encode_ports(vals, ports_b)
        row_masks[r] = row_masks.get(r, 0) | (1 << c)
    n_ra = 1 << len(ports_a)
    n_cb = 1 << nb
    dense_row_bits = [row_masks.get(i, 0) for i in range(n_ra)]
    return dense_row_bits, n_ra, n_cb


def gram_charpoly_for_flattening(
    row_bits: Sequence[int],
    n_rows: int,
    n_cols: int,
) -> dict:
    """Exact Gram characteristic polynomial on the smaller side of a matrix."""
    use_rows = n_rows <= n_cols
    if use_rows:
        vecs = [int(r) for r in row_bits]
        dim = n_rows
        side = "rows"
    else:
        # Build column bitmasks over row indices.
        vecs = [0] * n_cols
        for i, r in enumerate(row_bits):
            mm = int(r)
            while mm:
                lb = mm & -mm
                c = lb.bit_length() - 1
                vecs[c] |= 1 << i
                mm ^= lb
        dim = n_cols
        side = "cols"
    G = [[(vecs[i] & vecs[j]).bit_count() for j in range(dim)] for i in range(dim)]
    poly = sympy.Matrix(G).charpoly()
    coeffs = [int(c) for c in poly.all_coeffs()]
    return {
        "gram_side": side,
        "gram_dim": dim,
        "gram_charpoly_coefficients": coeffs,
    }


def flattening_summary(
    port_entries: Sequence[Mapping[Tuple[str, int], int]],
    ports_a: Sequence[Tuple[str, int]],
    ports_b: Sequence[Tuple[str, int]],
    *,
    with_spectrum: bool = False,
    compute_crosschecks: bool = True,
) -> dict:
    row_bits, n_rows, n_cols = indicator_bit_rows(port_entries, ports_a, ports_b)
    rank_info = exact_rank_from_bit_rows(
        row_bits, n_cols, compute_crosschecks=compute_crosschecks
    )
    out = {
        "ports_a": list(ports_a),
        "ports_b": list(ports_b),
        "bits_a": len(ports_a),
        "bits_b": len(ports_b),
        "matrix_shape": [n_rows, n_cols],
        "rank": rank_info,
        "bit_proxy_ceil_log2_rank": (
            (rank_info["rational_rank"] - 1).bit_length()
            if rank_info["rational_rank"] > 0
            else 0
        ),
    }
    if with_spectrum:
        out["spectrum"] = gram_charpoly_for_flattening(row_bits, n_rows, n_cols)
    return out


# ---------------------------------------------------------------------------
# Affine rule classification and linear observability helpers
# ---------------------------------------------------------------------------


def affine_form(rule: int) -> Tuple[int, int, int, int] | None:
    """Return (a,b,c,d) with f(l,c,h)=a*l xor b*c xor c*h xor d, or None."""
    def f(l, c, h):
        return (rule >> (4 * l + 2 * c + h)) & 1

    d = f(0, 0, 0)
    a = f(1, 0, 0) ^ d
    b = f(0, 1, 0) ^ d
    c = f(0, 0, 1) ^ d
    for l, cc, h in ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1),
                     (1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1)):
        if f(l, cc, h) != (a * l) ^ (b * cc) ^ (c * h) ^ d:
            return None
    return (a, b, c, d)


def affine_rules() -> List[int]:
    return [r for r in range(256) if affine_form(r) is not None]


def linear_part_rows_ring(rule: int, N: int) -> List[int]:
    """Rows of the linear part A for a periodic ring of N cells."""
    form = affine_form(rule)
    if form is None:
        raise ValueError("rule is not affine")
    a, b, c, _ = form
    rows = []
    for i in range(N):
        mask = 0
        if a:
            mask |= 1 << ((i - 1) % N)
        if b:
            mask |= 1 << i
        if c:
            mask |= 1 << ((i + 1) % N)
        rows.append(mask)
    return rows


def linear_part_rows_block(rule: int, w: int) -> Tuple[List[int], int, int]:
    """Rows of A and boundary column vectors B_L, B_R for an open block."""
    form = affine_form(rule)
    if form is None:
        raise ValueError("rule is not affine")
    a, b, c, d = form
    rows = []
    for i in range(w):
        mask = 0
        if b:
            mask |= 1 << i
        if a and i - 1 >= 0:
            mask |= 1 << (i - 1)
        if c and i + 1 < w:
            mask |= 1 << (i + 1)
        rows.append(mask)
    # Linear boundary contribution vectors (not constants).
    BL = 0
    BR = 0
    for i in range(w):
        if a and i == 0:
            BL |= 1 << i
        if c and i == w - 1:
            BR |= 1 << i
    return rows, BL, BR


def linear_affine_apply_rows(rows: Sequence[int], x: int) -> int:
    y = 0
    for i, r in enumerate(rows):
        if ((r & x).bit_count() & 1):
            y |= 1 << i
    return y


def linear_power_rows(rows: Sequence[int], k: int) -> List[int]:
    """Rows of A^k over GF(2) (k=0 returns the identity rows)."""
    n = len(rows)
    cols = [1 << j for j in range(n)]
    for _ in range(k):
        cols = [linear_affine_apply_rows(rows, v) for v in cols]
    out = []
    for i in range(n):
        mask = 0
        for j in range(n):
            if (cols[j] >> i) & 1:
                mask |= 1 << j
        out.append(mask)
    return out


def linear_observability_block(
    rule: int,
    w: int,
    h: int,
    *,
    init_all: bool,
    alphabet_by_time: Sequence[Sequence[int]],
    trace_mode: str,
    final_mode: str,
) -> dict | None:
    """GF(2) linear observability rank baseline for an affine open block.

    Reachable state-difference subspace D_t at layer t is propagated from
    initial differences (full if init_all else zero) and differences between
    allowed boundary inputs at each step.  Observability rows are the linear
    maps from x^t to the observed future trace and final outputs with future
    input differences cancelled.  Rank over GF(2) of these row maps restricted
    to D_t is the linear persistent-bit baseline.
    """
    if affine_form(rule) is None:
        return None
    A, BL, BR = linear_part_rows_block(rule, w)
    Bvec = {0: 0, 1: BR, 2: BL, 3: BL ^ BR}
    # Trace observation rows.
    if trace_mode == "pair":
        trace_rows = [1 << 0, 1 << (w - 1)]
    elif trace_mode == "left":
        trace_rows = [1 << 0]
    elif trace_mode == "right":
        trace_rows = [1 << (w - 1)]
    elif trace_mode == "parity":
        trace_rows = [(1 << 0) | (1 << (w - 1))]
    elif trace_mode == "none":
        trace_rows = []
    else:
        raise KeyError(trace_mode)
    if final_mode == "full":
        final_rows = [1 << i for i in range(w)]
    elif final_mode == "parity":
        final_rows = [(1 << w) - 1]
    elif final_mode == "site0":
        final_rows = [1 << 0]
    elif final_mode == "siteR":
        final_rows = [1 << (w - 1)]
    elif final_mode == "none":
        final_rows = []
    else:
        raise KeyError(final_mode)

    # Difference subspace bases D_t.
    D: List[List[int]] = []
    d0 = [1 << i for i in range(w)] if init_all else []
    D.append(gf2_rowspace_basis(d0))
    for t in range(h):
        nxt = [linear_affine_apply_rows(A, v) for v in D[t]]
        alph = sorted(set(alphabet_by_time[t]))
        for b1 in alph:
            for b2 in alph:
                if b1 < b2:
                    nxt.append(Bvec[b1] ^ Bvec[b2])
        D.append(gf2_rowspace_basis(nxt))

    layer_info = []
    for t in range(h + 1):
        rows: List[int] = []
        # Future trace observation rows C_trace A^k for k = 0..h-t-1.
        if t < h:
            A_powers = [linear_power_rows(A, k) for k in range(h - t)]
            for k in range(h - t):
                Ak = A_powers[k]
                # A^k rows: composition r_i(A^k x).  Row map for functional r
                # (mask on output coords) after k steps: XOR of rows of A^k.
                for rmask in trace_rows:
                    out_r = 0
                    for i in range(w):
                        if (rmask >> i) & 1:
                            out_r ^= Ak[i]
                    rows.append(out_r)
        # Final observation rows C_final A^(h-t).
        if final_rows:
            Ah = linear_power_rows(A, h - t)
            for rmask in final_rows:
                out_r = 0
                for i in range(w):
                    if (rmask >> i) & 1:
                        out_r ^= Ah[i]
                rows.append(out_r)
        # Restrict row functionals to D_t basis.
        basis = D[t]
        restricted = []
        for r in rows:
            coord = 0
            for j, v in enumerate(basis):
                if ((r & v).bit_count() & 1):
                    coord |= 1 << j
            restricted.append(coord)
        rank = gf2_rank(restricted)
        layer_info.append(
            {
                "t": t,
                "difference_dim": len(basis),
                "observable_rank_restricted": rank,
                "full_row_rank": gf2_rank(rows),
                "class_count_implied": 1 << rank,
            }
        )
    ranks = [x["observable_rank_restricted"] for x in layer_info]
    return {
        "field": "GF(2)",
        "method": "exact_gf2_linear_observability",
        "layers": layer_info,
        "persistent_bits": max(ranks),
        "implied_max_classes": 1 << max(ranks),
    }


def linear_observability_joint_ring(
    cell_rules: Sequence[int],
    N: int,
    h: int,
    *,
    block_positions: Sequence[int],
    w: int,
    initial_mode: str = "all",
    trace_mode: str = "pair",
    final_mode: str = "full",
) -> dict | None:
    """GF(2) observability rank of the full joint affine ring system.

    Returns None if any cell rule is nonlinear.  Observation rows are the
    block endpoint traces at t=0..h-1 and final block observation at h; the
    reachable difference subspace is generated by differences between allowed
    joint initial states.  This baseline counts joint (block + exterior)
    state information and is kept distinct from the block quotient.
    """
    forms = [affine_form(r) for r in cell_rules]
    if any(f is None for f in forms):
        return None
    # Build joint linear part A (N x N) and affine offsets for each rule.
    A_rows = []
    offsets = 0
    for i in range(N):
        a, b, c, d = forms[i]
        mask = 0
        if a:
            mask |= 1 << ((i - 1) % N)
        if b:
            mask |= 1 << i
        if c:
            mask |= 1 << ((i + 1) % N)
        A_rows.append(mask)
        if d:
            offsets |= 1 << i

    # Reachable joint difference subspace from initial modes.
    if initial_mode == "all":
        D0 = [1 << i for i in range(N)]
    elif initial_mode in ("zero",):
        D0 = []
    elif initial_mode == "block_zero_ext_all":
        block_set = set(block_positions)
        D0 = [1 << i for i in range(N) if i not in block_set]
    elif initial_mode == "ext_zero":
        D0 = [1 << i for i in block_positions]
    else:
        raise KeyError(initial_mode)
    D = [gf2_rowspace_basis(D0)]
    for _ in range(h):
        D.append(gf2_rowspace_basis([linear_affine_apply_rows(A_rows, v) for v in D[-1]]))

    # Trace observation rows on joint state at layer t: block endpoints at
    # times t..h-1 plus final block observation at h.
    if trace_mode == "pair":
        trace_positions = [block_positions[0], block_positions[-1]]
    elif trace_mode == "left":
        trace_positions = [block_positions[0]]
    elif trace_mode == "right":
        trace_positions = [block_positions[-1]]
    elif trace_mode == "parity":
        trace_positions = []  # handled as xor of two endpoints
    elif trace_mode == "none":
        trace_positions = []
    else:
        raise KeyError(trace_mode)
    trace_rmasks = []
    if trace_mode == "pair":
        trace_rmasks = [1 << p for p in trace_positions]
    elif trace_mode == "left":
        trace_rmasks = [1 << block_positions[0]]
    elif trace_mode == "right":
        trace_rmasks = [1 << block_positions[-1]]
    elif trace_mode == "parity":
        trace_rmasks = [(1 << block_positions[0]) | (1 << block_positions[-1])]
    if final_mode == "full":
        final_rmasks = [1 << p for p in block_positions]
    elif final_mode == "parity":
        fm = 0
        for p in block_positions:
            fm |= 1 << p
        final_rmasks = [fm]
    elif final_mode == "site0":
        final_rmasks = [1 << block_positions[0]]
    elif final_mode == "siteR":
        final_rmasks = [1 << block_positions[-1]]
    elif final_mode == "none":
        final_rmasks = []
    else:
        raise KeyError(final_mode)

    layer_info = []
    for t in range(h + 1):
        row_maps: List[int] = []
        if t < h:
            for k in range(h - t):
                Ak = linear_power_rows(A_rows, k)
                for rmask in trace_rmasks:
                    out_r = 0
                    for i in range(N):
                        if (rmask >> i) & 1:
                            out_r ^= Ak[i]
                    row_maps.append(out_r)
        if final_rmasks:
            Ah = linear_power_rows(A_rows, h - t)
            for rmask in final_rmasks:
                out_r = 0
                for i in range(N):
                    if (rmask >> i) & 1:
                        out_r ^= Ah[i]
                row_maps.append(out_r)
        basis = D[t]
        restricted = []
        for r in row_maps:
            coord = 0
            for j, v in enumerate(basis):
                if ((r & v).bit_count() & 1):
                    coord |= 1 << j
            restricted.append(coord)
        rank = gf2_rank(restricted)
        layer_info.append(
            {
                "t": t,
                "difference_dim": len(basis),
                "observable_rank_restricted": rank,
            }
        )
    ranks = [x["observable_rank_restricted"] for x in layer_info]
    return {
        "field": "GF(2)",
        "method": "exact_gf2_joint_linear_observability",
        "layers": layer_info,
        "persistent_bits": max(ranks),
        "joint_state_bits": N,
    }


# ---------------------------------------------------------------------------
# Tripartite stabilizer g for affine graph maps (N=3 calibration scope)
# ---------------------------------------------------------------------------


def graph_support_basis(f_rows: Sequence[int], n: int) -> List[int]:
    """Basis of C_F = {(x, F x)} in 2n-bit coordinates (x low, y high)."""
    rows = []
    for i in range(n):
        y = gf2_mat_vec(f_rows, 1 << i)
        rows.append((1 << i) | (y << n))
    basis = gf2_rowspace_basis(rows)
    if len(basis) != n:
        raise AssertionError("graph of a function must have dimension n")
    return basis


def tripartite_g_graph_map(
    f_rows: Sequence[int],
    n: int,
    blocks: Sequence[Sequence[int]],
) -> dict:
    """Compute tripartite stabilizer g = dim L - dim(sum L_hatA..C).

    Scope: pure 3-party graph tensor of a GF(2)-linear map (or the linear
    part of an affine map) on n cells with 2n qubits (input x_i, output y_i).
    """
    if len(blocks) != 3:
        raise ValueError("tripartite g requires exactly three parties")
    if sorted(c for b in blocks for c in b) != list(range(n)):
        raise ValueError("blocks must partition the n cells")
    support = graph_support_basis(f_rows, n)
    orth = gf2_nullspace(support, 2 * n)
    gens = [c for c in support] + [d << (2 * n) for d in orth]
    l_dim = gf2_rank(gens)
    if l_dim != 2 * n:
        raise AssertionError("graph state stabilizer space dimension != 2n")
    m = len(gens)
    party_qubits = []
    for block in blocks:
        qs = []
        for cell in block:
            qs.extend([cell, n + cell])
        party_qubits.append(qs)

    def local_trivial_basis(qubits: Sequence[int]) -> List[int]:
        constraints = []
        for q in qubits:
            x_row = 0
            z_row = 0
            for k, g in enumerate(gens):
                if (g >> q) & 1:
                    x_row |= 1 << k
                if (g >> (2 * n + q)) & 1:
                    z_row |= 1 << k
            if x_row:
                constraints.append(x_row)
            if z_row:
                constraints.append(z_row)
        coeff_basis = gf2_nullspace(constraints, m)
        out = []
        for alpha in coeff_basis:
            v = 0
            for k, g in enumerate(gens):
                if (alpha >> k) & 1:
                    v ^= g
            out.append(v)
        return gf2_rowspace_basis(out)

    l_hats = [local_trivial_basis(qs) for qs in party_qubits]
    sum_dim = gf2_rank([v for space in l_hats for v in space])
    g = l_dim - sum_dim
    if g < 0:
        raise AssertionError("g must be nonnegative")
    # Schmidt log-ranks s_P from party cut ranks (must be powers of two).
    s_vals = []
    for block in blocks:
        part_bits = []
        for cell in block:
            part_bits.extend([cell, n + cell])
        rest_bits = [q for q in range(2 * n) if q not in set(part_bits)]
        row_masks = []
        for x in range(1 << n):
            y = gf2_mat_vec(f_rows, x)
            v = x | (y << n)
            a = 0
            for k, q in enumerate(part_bits):
                if (v >> q) & 1:
                    a |= 1 << k
            b = 0
            for k, q in enumerate(rest_bits):
                if (v >> q) & 1:
                    b |= 1 << k
            row_masks.append((a, b))
        by_a: Dict[int, int] = {}
        for a, b in row_masks:
            by_a[a] = by_a.get(a, 0) | (1 << b)
        rows = [by_a.get(a, 0) for a in range(1 << len(part_bits))]
        rank_info = exact_rank_from_bit_rows(rows, 1 << len(rest_bits), compute_crosschecks=False)
        rank = rank_info["rational_rank"]
        if rank <= 0 or (rank & (rank - 1)):
            raise AssertionError("affine graph party rank not a power of two")
        s_vals.append(rank.bit_length() - 1)
    s_a, s_b, s_c = s_vals
    return {
        "g": g,
        "s_bits": s_vals,
        "dim_L": l_dim,
        "dim_local_trivial_sum": sum_dim,
        "e_AB": (s_a + s_b - s_c - g) // 2,
        "e_BC": (s_b + s_c - s_a - g) // 2,
        "e_CA": (s_c + s_a - s_b - g) // 2,
    }
