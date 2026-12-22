"""Graph tensors of finite boolean maps: exact flattenings, spectra, stabilizer counts."""

import math
import numpy as np

from .gf2 import gf2_rank, gf2_nullspace

MODULAR_PRIME = 2147483647  # 2^31 - 1
TOL_SWEEP = (1e-6, 1e-8, 1e-10)


# ---------------------------------------------------------------------------
# Structures (contiguous party partitions and dihedral output frames)
# ---------------------------------------------------------------------------


def make_blocks(n, sizes, offset=0, reflection=0):
    """Return (input_blocks, output_blocks) for three contiguous parties.

    sizes must sum to n.  Input blocks start at 0 and run clockwise:
    [0, sizes[0]), ...  Output blocks are the image of the same intervals
    under the dihedral map j -> offset + sign*j (mod n), sign = -1 if
    reflection else +1.
    """
    sizes = [int(s) for s in sizes]
    if len(sizes) != 3 or sum(sizes) != n or any(s < 0 for s in sizes):
        raise ValueError("three nonnegative block sizes summing to N required")
    starts = [0, sizes[0], sizes[0] + sizes[1]]
    sign = -1 if reflection else 1
    in_blocks = []
    out_blocks = []
    for st, sz in zip(starts, sizes):
        in_blocks.append([(st + j) % n for j in range(sz)])
        out_blocks.append([(offset + sign * (st + j)) % n for j in range(sz)])
    return in_blocks, out_blocks


def party_coords(in_blocks, out_blocks, party, n):
    """Coordinate positions (0..2N-1) of one party's input and output bits."""
    coords = [int(i) for i in in_blocks[party]]
    coords += [n + int(j) for j in out_blocks[party]]
    return coords


def coords_for_legs(n, leg_list):
    """Convert leg identifiers 'x0'/'y3' or ints to global coordinate positions."""
    out = []
    for leg in leg_list:
        if isinstance(leg, int):
            out.append(leg)
        elif isinstance(leg, str) and leg[0] == "x":
            out.append(int(leg[1:]))
        elif isinstance(leg, str) and leg[0] == "y":
            out.append(n + int(leg[1:]))
        else:
            raise ValueError(f"bad leg identifier {leg!r}")
    return out


# ---------------------------------------------------------------------------
# Sparse flattening Gram matrices.  Never materializes a dense 4^N tensor.
# ---------------------------------------------------------------------------


def _choose_smaller_side(n, coords):
    coords = list(dict.fromkeys(coords))
    full = set(range(2 * n))
    comp = sorted(full - set(coords))
    if len(comp) < len(coords):
        return comp, coords, True
    return coords, comp, False


def gram_from_table(ys, n, coords):
    """Integer Gram matrix M M^T of the flattening on coordinate set coords.

    Global bit position i<n is x_i; n+i is y_j.  Rows are indexed by the
    smaller-observation side of the flattening.  Only observed local basis
    rows are materialized, so the return value is already the active Gram
    matrix; no dense 4^N tensor or full 2^{2N} Gram is allocated.
    """
    m = 1 << n
    ys_arr = np.asarray(ys, dtype=np.int64)
    if ys_arr.shape[0] != m:
        raise ValueError("table length must be 2^N")
    u_coords, v_coords, swapped = _choose_smaller_side(n, coords)
    rdim = 1 << len(u_coords)
    xs = np.arange(m, dtype=np.int64)

    def encode(sites):
        code = np.zeros(m, dtype=np.int64)
        for k, c in enumerate(sites):
            if c < n:
                bit = (xs >> c) & 1
            else:
                bit = (ys_arr >> (c - n)) & 1
            code |= bit << k
        return code

    u_code = encode(u_coords)
    v_code = encode(v_coords)
    u_unique = np.unique(u_code)
    v_unique = np.unique(v_code)
    # The spectrum is invariant under transposition; index rows by whichever
    # observed side has fewer states to keep the dense active Gram small.
    if len(v_unique) < len(u_unique):
        u_code, v_code = v_code, u_code
        u_unique, v_unique = v_unique, u_unique
        swapped = not swapped
    u_index = {val: idx for idx, val in enumerate(u_unique.tolist())}
    cols = {}
    for u, v in zip(u_code.tolist(), v_code.tolist()):
        cols.setdefault(v, []).append(u_index[u])
    active_dim = len(u_unique)
    gram = np.zeros((active_dim, active_dim), dtype=np.int64)
    for rows in cols.values():
        for a in rows:
            for b in rows:
                gram[a, b] += 1
    info = {
        "u_qubits": len(u_coords),
        "v_qubits": len(v_coords),
        "basis_dim_smaller_side": int(rdim),
        "full_uncompressed_gram_bytes_estimate": int(rdim * rdim * 8),
        "active_gram_dim": int(active_dim),
        "active_gram_bytes": int(active_dim * active_dim * 8),
        "row_side_swapped": bool(swapped),
        "sparse_entries": int(m),
        "dense_4N_entries_exponent": int(2 * n),
    }
    return gram, info


def active_gram(gram):
    """Restrict a PSD integer Gram matrix to rows with positive diagonal."""
    diag = np.diag(gram)
    active = np.flatnonzero(diag != 0)
    if len(active) == gram.shape[0]:
        return gram, active
    return gram[np.ix_(active, active)], active


def rank_bareiss(matrix):
    """Exact rank over Q of an integer matrix via fraction-free elimination."""
    mat = [list(map(int, row)) for row in matrix]
    nrows = len(mat)
    ncols = len(mat[0]) if nrows else 0
    r = 0
    c = 0
    prev = 1
    while r < nrows and c < ncols:
        piv = None
        for i in range(r, nrows):
            if mat[i][c] != 0:
                piv = i
                break
        if piv is None:
            c += 1
            continue
        if piv != r:
            mat[r], mat[piv] = mat[piv], mat[r]
        pk = mat[r][c]
        rowr = mat[r]
        for i in range(r + 1, nrows):
            rowi = mat[i]
            aik = rowi[c]
            for j in range(c + 1, ncols):
                num = rowi[j] * pk - aik * rowr[j]
                if num % prev:
                    raise ArithmeticError("Bareiss division was not exact")
                rowi[j] = num // prev
            rowi[c] = 0
        prev = pk
        r += 1
        c += 1
    return r


def rank_mod_prime(matrix, prime=MODULAR_PRIME):
    """Rank over GF(prime); a certified lower bound on the rational rank."""
    if matrix.size == 0:
        return 0
    b = (np.asarray(matrix, dtype=np.int64) % int(prime)).astype(np.int64).copy()
    nrows, ncols = b.shape
    r = 0
    for c in range(ncols):
        nz = np.nonzero(b[r:, c])[0]
        if len(nz) == 0:
            continue
        piv = r + int(nz[0])
        if piv != r:
            b[[r, piv]] = b[[piv, r]]
        inv = pow(int(b[r, c]), -1, int(prime))
        b[r] = (b[r] * inv) % prime
        fac = b[r + 1 :, c].copy()
        idx = np.nonzero(fac)[0]
        if len(idx):
            b[r + 1 + idx] = (b[r + 1 + idx] - fac[idx, None] * b[r]) % prime
        r += 1
        if r == nrows:
            break
    return int(r)


def numerical_spectrum(gram, total_terms, exact_rank=None, tol_sweep=TOL_SWEEP):
    """Eigenvalues of the active Gram matrix divided by 2^N (tolerance sweep)."""
    gact, active = active_gram(gram)
    if gact.size == 0:
        return {
            "normalized_squared_spectrum": [],
            "spectrum_evidence": "numerical_eigvalsh_tol_sweep",
            "tolerances": list(tol_sweep),
            "ranks_at_tolerances": [0 for _ in tol_sweep],
            "rank_stable_across_tolerances": True,
            "matches_exact_rank": None if exact_rank is None else exact_rank == 0,
            "trace_normalized": 0.0,
            "flat": True,
            "flat_deviation": 0.0,
        }
    ev = np.linalg.eigvalsh(gact.astype(np.float64))
    ev_norm = ev / float(total_terms)
    ranks = [int((ev_norm > tol).sum()) for tol in tol_sweep]
    if exact_rank is not None:
        k = int(exact_rank)
        sorted_vals = np.sort(ev_norm)[::-1][:k]
        values = [float(max(0.0, v)) for v in sorted_vals]
    else:
        mask = ev_norm > tol_sweep[-1]
        values = [float(v) for v in np.sort(ev_norm[mask])[::-1]]
    if values:
        dev = float(max(values) - min(values))
    else:
        dev = 0.0
    return {
        "normalized_squared_spectrum": values,
        "spectrum_evidence": "numerical_eigvalsh_tol_sweep",
        "tolerances": list(tol_sweep),
        "ranks_at_tolerances": ranks,
        "rank_stable_across_tolerances": len(set(ranks)) == 1,
        "matches_exact_rank": None if exact_rank is None else (len(set(ranks)) == 1 and ranks[0] == exact_rank),
        "trace_normalized": float(ev_norm.sum()),
        "flat": bool(dev <= 1e-6),
        "flat_deviation": dev,
        "active_gram_dim": int(len(active)),
    }


def flatten_cut_profile(
    ys,
    n,
    coords,
    exact=True,
    max_exact_active=64,
    compute_spectrum=True,
    prime=MODULAR_PRIME,
    max_spectrum_active=1024,
):
    """Rank and optional normalized squared spectrum for a leg bipartition.

    Exact rational rank is computed by fraction-free Bareiss elimination only
    for small active Gram matrices (active_dim <= max_exact_active).  Larger
    cuts use a modular rank lower bound over a large prime; if that rank equals
    the active dimension it is a certified full-rank modulus witness and hence
    an exact rational rank.  Numerical eigenvalues are tolerance-swept and are
    never treated as exact certificates when the rational rank is unknown.
    """
    gram, info = gram_from_table(ys, n, coords)
    gact, active = active_gram(gram)
    active_dim = int(len(active))
    info["active_gram_dim"] = active_dim
    rank_exact = None
    rank_mod = None
    if exact and active_dim <= max_exact_active:
        rank_exact = int(rank_bareiss(gact))
        rank_value = rank_exact
        rank_evidence = "exact_rational_bareiss_integer_gram"
    else:
        rank_mod = rank_mod_prime(gact, prime)
        if rank_mod == active_dim:
            rank_exact = active_dim
            rank_value = rank_exact
            rank_evidence = (
                f"exact_rational_full_rank_modulus_witness_prime_{prime}"
            )
        else:
            rank_value = rank_mod
            rank_evidence = f"modular_lower_bound_prime_{prime}"
    is_power2_exact = (
        rank_exact is not None
        and rank_value > 0
        and (rank_value & (rank_value - 1)) == 0
    )
    out = {
        "rank": int(rank_value),
        "rank_evidence": rank_evidence,
        "rank_exact_rational": rank_exact,
        "rank_modular_lower_bound": rank_mod,
        "modular_prime": None if rank_mod is None else int(prime),
        "log2_rank_exact": (
            int(round(math.log2(rank_value))) if is_power2_exact else None
        ),
        "memory": info,
    }
    if compute_spectrum:
        if active_dim <= max_spectrum_active:
            spec = numerical_spectrum(
                gram, total_terms=1 << n, exact_rank=rank_exact
            )
        else:
            spec = {
                "normalized_squared_spectrum": None,
                "spectrum_evidence": "not_computed_active_gram_dim_limit",
                "flat": None,
                "flat_deviation": None,
                "rank": int(rank_value),
                "active_gram_dim": active_dim,
            }
        out["spectrum"] = spec
    return out


# ---------------------------------------------------------------------------
# Linear/affine exact formulas from the binary support code C.
# ---------------------------------------------------------------------------


def linear_graph_code_basis(f_rows, n):
    """Basis rows of C = {(x, F x)} in F_2^{2N}; bit i=x_i, bit N+i=y_i."""
    rows = []
    for j in range(n):
        v = 1 << j
        for i in range(n):
            if (f_rows[i] >> j) & 1:
                v |= 1 << (n + i)
        rows.append(v)
    return rows


def linear_cut_log2_rank(f_rows, n, coords, c_rows=None):
    """Exact log2 flattening rank = dim proj_U C + dim proj_V C - dim C."""
    if c_rows is None:
        c_rows = linear_graph_code_basis(f_rows, n)
    u_mask = 0
    for c in coords:
        u_mask |= 1 << int(c)
    full_mask = (1 << (2 * n)) - 1
    v_mask = full_mask ^ u_mask
    r_u = gf2_rank([row & u_mask for row in c_rows])
    r_v = gf2_rank([row & v_mask for row in c_rows])
    s = r_u + r_v - n
    if s < 0:
        raise AssertionError("negative log2 flattening rank")
    return int(s)


def linear_party_cut_profile(f_rows, n, in_blocks, out_blocks, party, c_rows=None):
    coords = party_coords(in_blocks, out_blocks, party, n)
    s = linear_cut_log2_rank(f_rows, n, coords, c_rows=c_rows)
    rank = 1 << s
    profile = {
        "party": ("A", "B", "C")[party],
        "coords": coords,
        "rank": int(rank),
        "rank_evidence": "exact_linear_code_projection_formula",
        "log2_rank_exact": int(s),
        "rank_exact_rational": int(rank),
        "rank_modular_lower_bound": None,
        "modular_prime": None,
        "flat_exact_normalized_squared_spectrum": True,
        "exact_squared_value": f"1/{rank}",
        "memory": {
            "sparse_entries": int(1 << n),
            "gram_dim_exact_spectrum_not_materialized": None,
            "dense_4N_entries_exponent": int(2 * n),
        },
    }
    if rank <= 64:
        profile["normalized_squared_spectrum"] = [1.0 / rank] * rank
    profile["spectrum"] = {
        "normalized_squared_spectrum": profile.get("normalized_squared_spectrum"),
        "spectrum_evidence": "exact_flat_linear_code_spectrum_theorem",
        "flat": True,
        "flat_deviation": 0.0,
        "rank": int(rank),
        "exact_squared_value": f"1/{rank}",
    }
    return profile


# ---------------------------------------------------------------------------
# Stabilizer g/e counts (Bravyi-Fattal-Gottesman / Looi-Griffiths convention)
# ---------------------------------------------------------------------------


def stabilizer_counts(f_rows, n, in_blocks, out_blocks, c_rows=None):
    """Exact tripartite stabilizer normal-form counts g and e_ij.

    L is the binary stabilizer generator space (2N symplectic vector bits:
    X part shifted by 2N, Z part low).  L_hat_P is the subspace of elements
    acting trivially (X and Z) on party P.  g = dim L - dim(sum L_hat_P).
    """
    if c_rows is None:
        c_rows = linear_graph_code_basis(f_rows, n)
    c_perp = gf2_nullspace(c_rows, 2 * n)
    if len(c_perp) != n:
        raise AssertionError("C^perp dimension is not N")
    # X^c for c in C and Z^d for d in C^perp.
    stab_basis = [row << (2 * n) for row in c_rows] + list(c_perp)
    dim_l = gf2_rank(stab_basis)
    if dim_l != 2 * n:
        raise AssertionError("stabilizer space dimension is not 2N")

    party_masks_2n = []
    for p in range(3):
        mask = 0
        for c in party_coords(in_blocks, out_blocks, p, n):
            mask |= 1 << c
        party_masks_2n.append(mask)

    dims_hat = []
    lhat_full_bases = []
    for p in range(3):
        sym_mask = party_masks_2n[p] | (party_masks_2n[p] << (2 * n))
        restricted = [row & sym_mask for row in stab_basis]
        restr_rank = gf2_rank(restricted)
        dim_hat = dim_l - restr_rank
        dims_hat.append(int(dim_hat))
        # Kernel of the restriction map in coefficient space F_2^{2N}.
        coord_bits = set()
        for row in restricted:
            x = row
            while x:
                low = x & -x
                coord_bits.add(low.bit_length() - 1)
                x -= low
        mat_rows = []
        for bit in sorted(coord_bits):
            coeff_row = 0
            for k, row in enumerate(restricted):
                if (row >> bit) & 1:
                    coeff_row |= 1 << k
            mat_rows.append(coeff_row)
        ker = gf2_nullspace(mat_rows, dim_l)
        if len(ker) != dim_hat:
            raise AssertionError("kernel dimension mismatch for L_hat")
        full_basis = []
        for coeff in ker:
            v = 0
            c = coeff
            k = 0
            while c:
                if c & 1:
                    v ^= stab_basis[k]
                c >>= 1
                k += 1
            full_basis.append(v)
        lhat_full_bases.append(full_basis)
    dim_sum = gf2_rank([v for basis in lhat_full_bases for v in basis])
    g = dim_l - dim_sum
    if g < 0:
        raise AssertionError("negative g")

    s = []
    for p in range(3):
        s.append(
            linear_cut_log2_rank(
                f_rows, n, party_coords(in_blocks, out_blocks, p, n), c_rows=c_rows
            )
        )
    e_ab = (s[0] + s[1] - s[2] - g) / 2
    e_bc = (s[1] + s[2] - s[0] - g) / 2
    e_ca = (s[2] + s[0] - s[1] - g) / 2
    for name, val in (("e_AB", e_ab), ("e_BC", e_bc), ("e_CA", e_ca)):
        if val != int(val) or int(val) < 0:
            raise AssertionError(f"invalid stabilizer count {name}={val}")
    e_ab, e_bc, e_ca = int(e_ab), int(e_bc), int(e_ca)
    # Normal-form consistency identities on local Schmidt ranks.
    if not (
        s[0] == e_ab + e_ca + g
        and s[1] == e_ab + e_bc + g
        and s[2] == e_bc + e_ca + g
    ):
        raise AssertionError("Schmidt rank identity failed for stabilizer counts")
    return {
        "defined": True,
        "g": int(g),
        "e_AB": e_ab,
        "e_BC": e_bc,
        "e_CA": e_ca,
        "local_schmidt_log2_ranks": [int(v) for v in s],
        "dim_L": int(dim_l),
        "dim_L_hat": dims_hat,
        "dim_L_hat_sum": int(dim_sum),
        "evidence": "exact_gf2_stabilizer_linear_algebra",
        "normal_form_upper_rank_exponent": int(g + e_ab + e_bc + e_ca),
    }


def nonlinear_stabilizer_unavailable(rule):
    return {
        "defined": False,
        "g": None,
        "e_AB": None,
        "e_BC": None,
        "e_CA": None,
        "reason": (
            f"rule {rule} is nonlinear: the graph support is not an affine "
            "subspace, so the tripartite stabilizer normal-form formula is not justified"
        ),
    }


# ---------------------------------------------------------------------------
# MPO bond dimensions for the fixed open-chain ordering.
# ---------------------------------------------------------------------------


def mpo_cut_coords(n, k):
    """Global coordinates of sites 0..k-1 in the paired open-chain ordering."""
    return [i for i in range(k)] + [n + i for i in range(k)]


def mpo_bond_dimensions_nonlinear(
    ys, n, exact=True, max_exact_active=64, compute_spectrum=False, prime=MODULAR_PRIME
):
    cuts = []
    for k in range(1, n):
        coords = mpo_cut_coords(n, k)
        prof = flatten_cut_profile(
            ys,
            n,
            coords,
            exact=exact,
            max_exact_active=max_exact_active,
            compute_spectrum=compute_spectrum,
            prime=prime,
        )
        cuts.append({"cut_after_site": k, "coordinates": coords, **prof})
    return {
        "bond_dimensions": [c["rank"] for c in cuts],
        "cuts": cuts,
        "evidence": (
            "exact_rational_all_cuts"
            if all(c["rank_exact_rational"] is not None for c in cuts)
            else "mixed_exact_rational_and_modular_lower_bounds"
        ),
        "ordering": "sites 0..N-1 left to right, each site holds (x_i, y_i)",
    }


def mpo_bond_dimensions_linear(f_rows, n):
    c_rows = linear_graph_code_basis(f_rows, n)
    cuts = []
    for k in range(1, n):
        coords = mpo_cut_coords(n, k)
        s = linear_cut_log2_rank(f_rows, n, coords, c_rows=c_rows)
        rank = 1 << s
        cuts.append(
            {
                "cut_after_site": k,
                "rank": int(rank),
                "rank_evidence": "exact_linear_code_projection_formula",
                "log2_rank_exact": int(s),
            }
        )
    return {
        "bond_dimensions": [c["rank"] for c in cuts],
        "log2_bond_dimensions": [c["log2_rank_exact"] for c in cuts],
        "cuts": cuts,
        "evidence": "exact_linear_code_projection_formula",
        "ordering": "sites 0..N-1 left to right, each site holds (x_i, y_i)",
    }


# ---------------------------------------------------------------------------
# Certified tensor-rank cost intervals.
# ---------------------------------------------------------------------------


def tensor_rank_cost_interval(n, party_profiles, mpo_info, stabilizer):
    """Certified interval [flattening LB, explicit-construction UB] on tensor rank.

    Every exact or modular flattening rank is a certified lower bound on the
    tensor rank over C.  Upper bounds come from the canonical sum of 2^N
    product terms and, when affine, from the stabilizer normal-form product
    decomposition (2^(g + sum e)).
    """
    rank_items = []
    all_exact = True
    for prof in party_profiles:
        rank_items.append(prof["rank"])
        if prof["rank_exact_rational"] is None and prof.get("rank_evidence") != "exact_linear_code_projection_formula":
            all_exact = False
    for cut in mpo_info.get("cuts", []):
        rank_items.append(cut["rank"])
        if cut.get("rank_exact_rational") is None and cut.get("rank_evidence") != "exact_linear_code_projection_formula":
            all_exact = False
    lower = int(max(rank_items)) if rank_items else 1
    canonical_upper = 1 << n
    upper = canonical_upper
    upper_evidence = "canonical_2^N_product_term_sum"
    if stabilizer.get("defined"):
        normal_upper = 1 << int(
            stabilizer["g"]
            + stabilizer["e_AB"]
            + stabilizer["e_BC"]
            + stabilizer["e_CA"]
        )
        if normal_upper < upper:
            upper = normal_upper
            upper_evidence = "stabilizer_normal_form_product_decomposition"
    return {
        "quantity": "tensor_rank_over_C",
        "lower": int(lower),
        "lower_evidence": (
            "max_of_exact_flattening_ranks"
            if all_exact
            else "max_of_exact_and_modular_flattening_lower_bounds"
        ),
        "upper": int(upper),
        "upper_evidence": upper_evidence,
        "canonical_upper": int(canonical_upper),
        "exact": bool(lower == upper),
        "note": "flattening ranks are lower bounds for tensor rank; canonical sum is an explicit construction",
    }


# ---------------------------------------------------------------------------
# Finer port cut profiles (individual x/y legs), used at the finest match stage.
# ---------------------------------------------------------------------------


def finer_port_masks(n, full=False):
    """List of canonical leg masks (bit i=x_i, bit N+i=y_i).

    For 2N <= 8 full=True enumerates every nontrivial bipartition.  Otherwise
    a structured family is used: all singleton legs, all prefixes in the
    interleaved order (x0,y0,x1,y1,...), and all party-union x-only and
    y-only cuts.
    """
    total = 2 * n
    full_mask = (1 << total) - 1
    masks = set()

    def add(mask):
        if mask == 0 or mask == full_mask:
            return
        comp = full_mask ^ mask
        masks.add(min(mask, comp))

    if full and total <= 8:
        for mask in range(1, full_mask):
            add(mask)
        return sorted(masks)

    for i in range(total):
        add(1 << i)
    order = []
    for i in range(n):
        order.extend([i, n + i])
    prefix = 0
    for leg in order[:-1]:
        prefix |= 1 << leg
        add(prefix)
    # party unions for x-only and y-only cuts (parties use equal block starts
    # 0..n/3 when N divisible by 3; caller can pass blocks separately instead)
    # We add site-prefix full-site cuts too.
    for k in range(1, n):
        add(sum(1 << i for i in range(k)) | sum(1 << (n + i) for i in range(k)))
    return sorted(masks)


def finer_port_profile(
    ys, n, in_blocks, out_blocks, f_rows=None, affine=False, full=False, exact=True
):
    """Rank profile across finer ports (individual x/y qubits).

    The mask bit convention is bit i=x_i, bit N+i=y_i.  For affine rules the
    exact code projection formula is used; otherwise sparse Gram + exact rank
    (or modular lower bound when active dimension is too large).
    """
    masks = set(finer_port_masks(n, full=full))
    # Party-union x-only and y-only cuts for actual block sizes.
    for subset in range(1, 7):
        xmask = 0
        ymask = 0
        for p in range(3):
            if (subset >> p) & 1:
                for i in in_blocks[p]:
                    xmask |= 1 << i
                for j in out_blocks[p]:
                    ymask |= 1 << (n + j)
        for m in (xmask, ymask):
            if m not in (0, (1 << (2 * n)) - 1):
                comp = ((1 << (2 * n)) - 1) ^ m
                masks.add(min(m, comp))
    masks = sorted(masks)
    c_rows = linear_graph_code_basis(f_rows, n) if affine else None
    cuts = []
    for mask in masks:
        coords = [bit for bit in range(2 * n) if (mask >> bit) & 1]
        if affine:
            s = linear_cut_log2_rank(f_rows, n, coords, c_rows=c_rows)
            cuts.append(
                {
                    "mask": hex(mask),
                    "num_legs": len(coords),
                    "rank": int(1 << s),
                    "log2_rank_exact": int(s),
                    "evidence": "exact_linear_code_projection_formula",
                }
            )
        else:
            prof = flatten_cut_profile(
                ys, n, coords, exact=exact, max_exact_active=64, compute_spectrum=False
            )
            cuts.append(
                {
                    "mask": hex(mask),
                    "num_legs": len(coords),
                    "rank": int(prof["rank"]),
                    "log2_rank_exact": prof["log2_rank_exact"],
                    "evidence": prof["rank_evidence"],
                }
            )
    return {
        "N": int(n),
        "leg_order": "bit i = x_i for i<N; bit N+i = y_i",
        "full_bipartition_enumeration": bool(full and 2 * n <= 8),
        "num_cuts": len(cuts),
        "cuts": cuts,
        "profile_hash_payload": [(c["mask"], c["rank"]) for c in cuts],
    }
