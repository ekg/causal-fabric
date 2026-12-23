"""Round-16 Stage-B lane B1 (ca-lab): exact CA spacetime tensor-geometry laboratory.

All arithmetic in the certificates is exact: integers, ``fractions.Fraction``,
binary linear algebra over GF(2) (Python integer bit masks), and modular ranks.
No floating point, randomness, wall-clock or sibling-lane imports.

Conventions (declared in ``notes.md``):

* ECA rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``; cell ``i`` is bit ``i``;
  ring neighbours are ``i-1, i+1 mod N``; open blocks are declared explicitly.
* Graph tensors carried amplitudes 1 over Q unless stated; GF(2) support codes are
  never conflated with Q amplitudes.  Normalization for entropies is ``2^(-N/2)``.
* Ring graph tensor legs are ``(x0,...,x_{N-1}, y0,...,y_{N-1})``.
* Three-party ring grouping uses three contiguous blocks of ``t`` cells paired
  input-output at the same coordinates (``N = 3*t``); output frames translate or
  reflect the output blocks.
"""

from __future__ import annotations

import hashlib
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

LINEAR_RULES = (0, 60, 90, 102, 150, 170, 204, 240)
MODULAR_PRIMES = (1000003, 1000033)
DISTANCE_TRIPLES = (
    (Fraction(2), Fraction(2), Fraction(2)),
    (Fraction(3), Fraction(4), Fraction(5)),
    (Fraction(2), Fraction(3), Fraction(5)),
    (Fraction(1, 2), Fraction(3, 5), Fraction(7, 10)),
)
CAPS = {
    "linear_formula_exhaustive_N": [3, 4],
    "linear_formula_exhaustive_T": [1, 2],
    "flat_spectrum_checks_N": [3],
    "flat_spectrum_checks_T": [1],
    "calibration_family_t": [1, 2, 4, 8],
    "frames_t": [1, 2],
    "open_formula_M": 2,
    "open_formula_T": [1, 2],
    "open_consistency_M": [2, 3],
    "open_consistency_T": [1, 2],
    "causal_cone_consistency_T": [1, 2],
    "field_screen_N3_T2_all_rules": True,
    "field_screen_N4_T1_all_rules": True,
    "causal_cone_screen_T2_all_rules": True,
    "exact_Q_rank_dim_cap": 20,
}
OBSERVATION_LIMIT = (
    "Bounded exact computations are supporting evidence only; they do not prove "
    "asymptotic or unbounded statements.  Theorems are stated and proved in "
    "notes.md with explicit fields, hypotheses and quantifiers."
)


# ---------------------------------------------------------------------------
# Exact GF(2) linear algebra (rows are Python integer bit masks)
# ---------------------------------------------------------------------------


def rank_gf2(rows):
    basis = {}
    rank = 0
    for r in rows:
        x = int(r)
        while x:
            b = x.bit_length() - 1
            if b in basis:
                x ^= basis[b]
            else:
                basis[b] = x
                rank += 1
                break
    return rank


def nullspace_gf2(rows, nbits):
    """Return a basis (integer bit masks) of the right nullspace over GF(2)."""
    basis = {}
    for r in rows:
        x = int(r)
        while x:
            b = x.bit_length() - 1
            if b in basis:
                x ^= basis[b]
            else:
                basis[b] = x
                break
    # clear lower pivot columns from higher pivot rows (RREF)
    piv = dict(basis)
    for b in sorted(piv):
        for b2 in list(piv):
            if b2 != b and ((piv[b2] >> b) & 1):
                piv[b2] ^= piv[b]
    free = [i for i in range(nbits) if i not in piv]
    out = []
    for f in free:
        v = 1 << f
        for b, row in piv.items():
            if (row >> f) & 1:
                v |= 1 << b
        out.append(v)
    return out


def gf2_matmul(a, b):
    """Composition ``a @ b`` on row-basis matrices over GF(2)."""
    out = []
    for row in a:
        acc = 0
        x = int(row)
        while x:
            low = x & -x
            j = low.bit_length() - 1
            acc ^= int(b[j])
            x -= low
        out.append(acc)
    return out


def gf2_pow(matrix, exponent):
    n = len(matrix)
    result = [1 << i for i in range(n)]
    base = [int(r) for r in matrix]
    e = int(exponent)
    while e:
        if e & 1:
            result = gf2_matmul(result, base)
        base = gf2_matmul(base, base)
        e >>= 1
    return result


def shift_rows(n, shift):
    """Rows of the permutation ``(S^s x)_i = x_{i+s mod n}``."""
    return [1 << ((i + shift) % n) for i in range(n)]


def identity_rows(n):
    return [1 << i for i in range(n)]


def xor_rows(*matrices):
    n = len(matrices[0])
    out = [0] * n
    for m in matrices:
        out = [a ^ b for a, b in zip(out, m)]
    return out


# ---------------------------------------------------------------------------
# Exact cellular automata
# ---------------------------------------------------------------------------


def rule_output(rule, left, center, right):
    return (int(rule) >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def evolve_ring(state, rule, steps=1):
    n = len(state)
    cur = tuple(int(b) for b in state)
    for _ in range(int(steps)):
        cur = tuple(
            rule_output(rule, cur[(i - 1) % n], cur[i], cur[(i + 1) % n])
            for i in range(n)
        )
    return cur


def evolve_open(x0, rule, steps, left_trace, right_trace):
    """Open-chain evolution with explicit external boundary traces.

    ``left_trace[s]`` and ``right_trace[s]`` are the external neighbour bits
    used at step ``s`` (0-indexed) for the left and right ends of the block.
    """
    m = len(x0)
    t = int(steps)
    if len(left_trace) != t or len(right_trace) != t:
        raise ValueError("boundary traces must have length steps")
    state = tuple(int(b) for b in x0)
    for s in range(t):
        nxt = [0] * m
        for i in range(m):
            left = left_trace[s] if i == 0 else state[i - 1]
            center = state[i]
            right = right_trace[s] if i == m - 1 else state[i + 1]
            nxt[i] = rule_output(rule, left, center, right)
        state = tuple(nxt)
    return state


def affine_rule_params(rule):
    """Return affine coefficients (a,b,d,e) or ``None`` if nonlinear."""
    rule = int(rule)
    e = rule_output(rule, 0, 0, 0)
    a = rule_output(rule, 1, 0, 0) ^ e
    b = rule_output(rule, 0, 1, 0) ^ e
    d = rule_output(rule, 0, 0, 1) ^ e
    for left, center, right in product((0, 1), repeat=3):
        val = (a & left) ^ (b & center) ^ (d & right) ^ e
        if rule_output(rule, left, center, right) != val:
            return None
    return {"a": a, "b": b, "d": d, "e": e}


def linear_part_rule(rule):
    params = affine_rule_params(rule)
    if params is None:
        raise ValueError(f"rule {rule} is not affine")
    return int(rule) ^ 255 if params["e"] else int(rule)


def rule_classification_counts():
    linear = []
    affine_only = []
    nonlinear = []
    for r in range(256):
        params = affine_rule_params(r)
        if params is None:
            nonlinear.append(r)
        elif params["e"] == 0:
            linear.append(r)
        else:
            affine_only.append(r)
    return {
        "linear_rules": linear,
        "affine_nonlinear_rules": affine_only,
        "nonlinear_rules_count": len(nonlinear),
        "all_256_checked": len(linear) + len(affine_only) + len(nonlinear) == 256,
    }


def ring_transfer_matrix(rule, n, steps):
    """One-T-step GF(2) transfer matrix of a *linear* radius-one rule.

    Rows are integer bit masks: ``row i`` has bit ``j`` iff the output cell
    ``i`` depends on input cell ``j``.  For affine rules use ``linear_part_rule``.
    """
    rows = [0] * n
    for j in range(n):
        x = [0] * n
        x[j] = 1
        y = evolve_ring(tuple(x), rule, steps)
        for i in range(n):
            if y[i]:
                rows[i] |= 1 << j
    return rows


def ring_transfer_via_pow(rule, n, steps):
    one_step = [0] * n
    for i in range(n):
        for j in range(n):
            x = [0] * n
            x[j] = 1
            y = evolve_ring(tuple(x), rule, 1)
            if y[i]:
                one_step[i] |= 1 << j
    return gf2_pow(one_step, steps)


def open_transfer_matrix(rule, m, steps):
    """Linear boundary-to-final transfer matrix for an open region.

    Input columns are ordered ``(x0..x_{M-1}, L0..L_{T-1}, R0..R_{T-1})``;
    rows are the final-row cells ``z0..z_{M-1}``.
    """
    d = m + 2 * steps
    rows = [0] * m
    for k in range(d):
        bits = [0] * d
        bits[k] = 1
        x0 = tuple(bits[:m])
        lt = tuple(bits[m : m + steps])
        rt = tuple(bits[m + steps : d])
        z = evolve_open(x0, rule, steps, lt, rt)
        for i in range(m):
            if z[i]:
                rows[i] |= 1 << k
    return rows


def expected_shift_polynomial_rows(rule, n, steps):
    """Expected Frobenius/one-step matrix for the eight linear rules at t=2^k."""
    rule = int(rule)
    s_pos = shift_rows(n, steps)
    s_neg = shift_rows(n, (-steps) % n)
    ident = identity_rows(n)
    zero = [0] * n
    if rule == 0:
        return zero
    if rule == 204:  # identity y_i = x_i
        return ident
    if rule == 170:  # right neighbour y_i = x_{i+1}
        return s_pos
    if rule == 240:  # left neighbour y_i = x_{i-1}
        return s_neg
    if rule == 90:  # y_i = x_{i-1} + x_{i+1}
        return xor_rows(s_neg, s_pos)
    if rule == 102:  # y_i = x_i + x_{i+1}
        return xor_rows(ident, s_pos)
    if rule == 60:  # y_i = x_{i-1} + x_i
        return xor_rows(ident, s_neg)
    if rule == 150:  # y_i = x_{i-1} + x_i + x_{i+1}
        return xor_rows(ident, s_neg, s_pos)
    raise ValueError(f"not a linear ECA rule: {rule}")


# ---------------------------------------------------------------------------
# Exact tensor constructions
# ---------------------------------------------------------------------------


def ring_graph_tensor(rule, n, steps, amplitude=1):
    legs = [f"x{i}" for i in range(n)] + [f"y{i}" for i in range(n)]
    entries = {}
    for mask in range(1 << n):
        x = tuple((mask >> i) & 1 for i in range(n))
        y = evolve_ring(x, rule, steps)
        key = x + tuple(y)
        entries[key] = entries.get(key, 0) + amplitude
    return legs, entries


def open_region_legs(m, steps):
    return (
        [f"x{i}" for i in range(m)]
        + [f"L{s}" for s in range(steps)]
        + [f"R{s}" for s in range(steps)]
        + [f"z{i}" for i in range(m)]
    )


def open_region_tensor(rule, m, steps, amplitude=1):
    d = m + 2 * steps
    legs = open_region_legs(m, steps)
    entries = {}
    for mask in range(1 << d):
        bits = tuple((mask >> k) & 1 for k in range(d))
        x0 = bits[:m]
        lt = bits[m : m + steps]
        rt = bits[m + steps : d]
        z = evolve_open(x0, rule, steps, lt, rt)
        key = bits + tuple(z)
        entries[key] = entries.get(key, 0) + amplitude
    return legs, entries


def causal_cone_legs(steps):
    return [f"x{p}" for p in range(-steps, steps + 1)] + ["y"]


def causal_cone_tensor(rule, steps, amplitude=1):
    """Tensor of the future light cone of the origin cell on the infinite line."""
    m = 2 * steps + 1
    legs = causal_cone_legs(steps)
    entries = {}
    for mask in range(1 << m):
        x = tuple((mask >> k) & 1 for k in range(m))
        state = {p: x[p + steps] for p in range(-steps, steps + 1)}
        for _ in range(steps):
            nxt = {}
            for p in range(-steps, steps + 1):
                nxt[p] = rule_output(
                    rule, state.get(p - 1, 0), state[p], state.get(p + 1, 0)
                )
            state = nxt
        y = state[0]
        key = x + (y,)
        entries[key] = entries.get(key, 0) + amplitude
    return legs, entries


def flatten_matrix_from_tensor(entries, n_legs, u_positions):
    """Exact 0/1/amplitude flattening matrix across the leg bipartition U|V."""
    u_pos = sorted(int(p) for p in u_positions)
    v_pos = [k for k in range(n_legs) if k not in u_pos]
    row_keys = set()
    col_keys = set()
    pairs = []
    for key, amp in entries.items():
        r = tuple(key[k] for k in u_pos)
        c = tuple(key[k] for k in v_pos)
        row_keys.add(r)
        col_keys.add(c)
        pairs.append((r, c, amp))
    rows_sorted = sorted(row_keys)
    cols_sorted = sorted(col_keys)
    ridx = {r: i for i, r in enumerate(rows_sorted)}
    cidx = {c: j for j, c in enumerate(cols_sorted)}
    matrix = [[0] * len(cols_sorted) for _ in range(len(rows_sorted))]
    for r, c, amp in pairs:
        matrix[ridx[r]][cidx[c]] += amp
    return matrix, rows_sorted, cols_sorted


# ---------------------------------------------------------------------------
# Exact ranks and modular certificates
# ---------------------------------------------------------------------------


def rank_gf2_matrix(matrix):
    rows = []
    for row in matrix:
        mask = 0
        for j, val in enumerate(row):
            if int(val) & 1:
                mask |= 1 << j
        rows.append(mask)
    return rank_gf2(rows)


def rank_mod_prime(matrix, prime):
    if not matrix:
        return 0
    p = int(prime)
    a = [[int(x) % p for x in row] for row in matrix]
    nr = len(a)
    nc = len(a[0]) if nr else 0
    r = 0
    for c in range(nc):
        piv = None
        for i in range(r, nr):
            if a[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            a[r], a[piv] = a[piv], a[r]
        inv = pow(a[r][c], p - 2, p)
        rowr = a[r]
        for i in range(r + 1, nr):
            if a[i][c] % p:
                f = a[i][c] * inv % p
                rowi = a[i]
                for j in range(c, nc):
                    rowi[j] = (rowi[j] - f * rowr[j]) % p
        r += 1
        if r == nr:
            break
    return r


def rank_Q_matrix(matrix):
    """Exact rational rank by Gaussian elimination over Fraction."""
    if not matrix:
        return 0
    a = [[Fraction(x) for x in row] for row in matrix]
    nr = len(a)
    nc = len(a[0]) if nr else 0
    r = 0
    for c in range(nc):
        piv = None
        for i in range(r, nr):
            if a[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        a[r], a[piv] = a[piv], a[r]
        pv = a[r][c]
        for i in range(r + 1, nr):
            if a[i][c] != 0:
                f = a[i][c] / pv
                rowi = a[i]
                rowr = a[r]
                for j in range(c, nc):
                    rowi[j] -= f * rowr[j]
        r += 1
        if r == nr:
            break
    return r


def determinant_int(matrix):
    n = len(matrix)
    if n == 0:
        return 1
    a = [[Fraction(x) for x in row] for row in matrix]
    det = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if a[i][c] != 0:
                piv = i
                break
        if piv is None:
            return 0
        if piv != c:
            a[c], a[piv] = a[piv], a[c]
            det = -det
        det *= a[c][c]
        pv = a[c][c]
        for i in range(c + 1, n):
            if a[i][c] != 0:
                f = a[i][c] / pv
                for j in range(c, n):
                    a[i][j] -= f * a[c][j]
    return int(det)


def rank_summary(matrix):
    shape = [len(matrix), len(matrix[0]) if matrix else 0]
    row_f2 = rank_gf2_matrix(matrix)
    mods = {str(p): rank_mod_prime(matrix, p) for p in MODULAR_PRIMES}
    exact_q = None
    if max(shape) <= CAPS["exact_Q_rank_dim_cap"]:
        exact_q = rank_Q_matrix(matrix)
    out = {
        "shape": shape,
        "rank_gf2": row_f2,
        "rank_mod_prime": mods,
        "rank_Q_exact": exact_q,
        "rank_Q_lower_bound_from_source": max([row_f2] + list(mods.values())),
        "modular_certificate_strict_over_gf2": any(v > row_f2 for v in mods.values()),
    }
    if exact_q is not None:
        out["exact_strict_separation"] = exact_q > row_f2
    if shape[0] == shape[1] and shape[0] > 0:
        out["determinant_int"] = determinant_int(matrix)
    return out


# ---------------------------------------------------------------------------
# Linear-code cut rank formula (Theorem B1-02)
# ---------------------------------------------------------------------------


def linear_lambda(P, d_inputs, I, J):
    """lambda(I,J) = rank P[J, I^c] + rank P[J^c, I] over GF(2)."""
    I = set(I)
    J = set(J)
    full = (1 << d_inputs) - 1
    mask_i = 0
    for j in I:
        mask_i |= 1 << j
    mask_ic = full ^ mask_i
    rows_j = [P[i] & mask_ic for i in sorted(J)]
    rows_jc = [P[i] & mask_i for i in range(len(P)) if i not in J]
    return rank_gf2(rows_j) + rank_gf2(rows_jc)


def linear_flattening_rank(P, d_inputs, I, J):
    lam = linear_lambda(P, d_inputs, I, J)
    return 1 << lam, lam


def graph_code_basis(P, n):
    """Basis of C = {(x, P x)} over GF(2); bit j = x_j, bit n+i = y_i."""
    basis = []
    for j in range(n):
        v = 1 << j
        for i in range(n):
            if (P[i] >> j) & 1:
                v |= 1 << (n + i)
        basis.append(v)
    return basis


def stabilizer_bfg_signature(P, n, party_coords):
    """Exact tripartite stabilizer normal-form counts (BFG convention).

    L is the binary stabilizer generator space (X part shifted by 2n, Z part
    low).  L_hat_P is the subspace acting trivially on party P.  g = dim L -
    dim(L_hat_A + L_hat_B + L_hat_C); s_P = log2 Schmidt rank; e_ij from the
    normal-form identities.
    """
    c_rows = graph_code_basis(P, n)
    c_perp = nullspace_gf2(c_rows, 2 * n)
    stab_basis = [row << (2 * n) for row in c_rows] + list(c_perp)
    dim_l = rank_gf2(stab_basis)
    hats = []
    for coords in party_coords:
        bit_positions = []
        for c in coords:
            bit_positions.append(int(c))
            bit_positions.append(int(c) + 2 * n)
        rows = []
        for v in stab_basis:
            w = 0
            for idx, c in enumerate(bit_positions):
                if (v >> c) & 1:
                    w |= 1 << idx
            rows.append(w)
        eqs = []
        for idx in range(len(bit_positions)):
            eq = 0
            for i, w in enumerate(rows):
                if (w >> idx) & 1:
                    eq |= 1 << i
            eqs.append(eq)
        coeffs = nullspace_gf2(eqs, len(stab_basis))
        hat_basis = []
        for cf in coeffs:
            v = 0
            r = cf
            while r:
                low = r & -r
                i = low.bit_length() - 1
                v ^= stab_basis[i]
                r -= low
            hat_basis.append(v)
        hats.append(hat_basis)
    dim_sum = rank_gf2(hats[0] + hats[1] + hats[2])
    g = dim_l - dim_sum
    s = []
    for coords in party_coords:
        inp = [c for c in coords if c < n]
        outp = [c - n for c in coords if c >= n]
        s.append(linear_lambda(P, n, inp, outp))
    e_vals = [s[0] + s[1] - s[2] - g, s[1] + s[2] - s[0] - g, s[2] + s[0] - s[1] - g]
    valid_parity = all(v >= 0 and v % 2 == 0 for v in e_vals)
    e = [v // 2 for v in e_vals] if valid_parity else None
    ok = (
        valid_parity
        and min([g] + e) >= 0
        and s[0] == e[0] + e[2] + g
        and s[1] == e[0] + e[1] + g
        and s[2] == e[1] + e[2] + g
    )
    return {
        "dim_L": int(dim_l),
        "dim_L_hat_sum": int(dim_sum),
        "local_schmidt_log2_ranks": [int(v) for v in s],
        "g": int(g),
        "e_AB": None if e is None else int(e[0]),
        "e_BC": None if e is None else int(e[1]),
        "e_CA": None if e is None else int(e[2]),
        "identity_ok": bool(ok),
    }


def party_coords_ring(n, t, party, offset=0, reflection=0):
    """Coordinates in 0..2n-1 for party input block and output frame block."""
    inp = list(range(party * t, (party + 1) * t))
    sign = -1 if reflection else 1
    outp = [n + ((offset + sign * (party * t + j)) % n) for j in range(t)]
    return inp + outp


def ring_bfg_signature(P, n, t, offset=0, reflection=0):
    coords = [party_coords_ring(n, t, p, offset, reflection) for p in range(3)]
    return stabilizer_bfg_signature(P, n, coords)


def normal_form_subset_entropy(e_ab, e_bc, e_ca, g, subset):
    """Entropy (cut genus) of a nonempty proper subset of parties."""
    subset = set(subset)
    total = int(g)
    if len(subset & {0, 1}) == 1:
        total += e_ab
    if len(subset & {1, 2}) == 1:
        total += e_bc
    if len(subset & {2, 0}) == 1:
        total += e_ca
    return total


def euclidean_price_from_counts(e_ab, e_bc, e_ca, g, d_ab, d_bc, d_ca):
    return (
        Fraction(e_ab) * Fraction(d_ab)
        + Fraction(e_bc) * Fraction(d_bc)
        + Fraction(e_ca) * Fraction(d_ca)
        + Fraction(g) * (Fraction(d_ab) + Fraction(d_bc) + Fraction(d_ca)) / 2
    )


def euclidean_price_from_s(s, d_ab, d_bc, d_ca):
    sa, sb, sc = (Fraction(v) for v in s)
    return (
        Fraction(d_ab) * (sa + sb - sc) / 2
        + Fraction(d_bc) * (sb + sc - sa) / 2
        + Fraction(d_ca) * (sc + sa - sb) / 2
    )


def ring_party_union_cut_genus(P, n, t, subset):
    inp = []
    outp = []
    for p in subset:
        inp.extend(range(p * t, (p + 1) * t))
        outp.extend(range(p * t, (p + 1) * t))
    return linear_lambda(P, n, inp, outp)


# ---------------------------------------------------------------------------
# Result sections
# ---------------------------------------------------------------------------


def conventions_section():
    return {
        "rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1; ring cell i is bit i, cell 0 leftmost",
        "bfg_normal_form": "tripartite stabilizer normal form (e_AB, e_BC, e_CA, g)",
        "bfg_normal_form_quote": "s_A = e_AB+e_CA+g (cyclic); Euclidean price is a function of s_A,s_B,s_C and site distances",
        "causal_cone": "initial interval x_{-T}..x_T of the infinite line, periodic zero outside cone, readout y at origin after T steps",
        "causal_cone_legs": "x_{-T},...,x_T,y (2T+2 binary legs)",
        "evidence_labels": {
            "proved": "exact identity/inequality or exhaustive exact finite certificate",
            "independently reproduced": "re-derived from definitions/source statements",
            "numerically supported": "floating point, none used in this lane",
            "conjectural": "open/conditional statement",
            "refuted": "explicit counterexample or exact obstruction",
        },
        "fields": {
            "GF(2)": "linear transfer matrix M_R^T over F_2; graph code C=graph(P); binary matroid cut genus",
            "Q/C": "graph tensor amplitudes 1 over Q; flattening rank over Q; normalized by 2^{-N/2} for entropies",
            "nonlinear_rule_Q_tensor": "same 0/1 graph tensor; support flattening matrix interpreted over GF(2) and over Q",
        },
        "gauge": "basis ordering fixed; static prices are invariant under local invertible maps; output frames translate/reflect output blocks",
        "frame_definition": "party input block p = cells [p*t,(p+1)*t); party output frame p = {(offset + sign*(p*t+j)) mod N} with sign=+1 lab, -1 reflection",
        "open_region_legs": "x0..x_{M-1}, L0..L_{T-1}, R0..R_{T-1}, z0..z_{M-1}",
        "open_region_semantics": "L_s,R_s are external neighbour bits used at time step s; z is the final row after T steps",
        "ring_graph_tensor": "unnormalized T = sum_x |x0,y0>_A ... |x_{N-1},y_{N-1}>_C; legs ordered x0..x_{N-1},y0..y_{N-1}",
        "mpo_local_tensor": "one-step local MPO tensor W[y_i,x_i,bL,bR] = delta(y_i, f(bL,x_i,bR)), bond dimension 4 over Q/C (declared)",
        "normalization": "flattening ranks are unnormalized; squared singular values normalized by 2^{-N} for entropies",
        "scope": "all results are static tensor-geometry statements, not CA runtime bounds, physical energy or operational protocol claims",
        "caps": CAPS,
        "observation_limit": OBSERVATION_LIMIT,
    }


def linear_algebra_sanity_section():
    samples = [
        [0b110, 0b011, 0b101],
        [0b110001, 0b101010, 0b111000],
        [0b1001, 0b0110, 0b1111],
    ]
    rows_out = []
    for rows in samples:
        nbits = max(r.bit_length() for r in rows)
        ns = nullspace_gf2(rows, nbits)
        orth = all(bin(r & v).count("1") % 2 == 0 for r in rows for v in ns)
        rows_out.append(
            {
                "rows": [bin(r) for r in rows],
                "nbits": nbits,
                "rank": rank_gf2(rows),
                "nullspace_basis": [bin(v) for v in ns],
                "nullity": len(ns),
                "orthogonal": bool(orth),
                "rank_nullity_sum": rank_gf2(rows) + len(ns),
                "nullspace_vectors_independent": rank_gf2(ns) == len(ns),
            }
        )
    # identity matrix multiplication sanity
    ident = identity_rows(4)
    s = shift_rows(4, 1)
    mul_ok = gf2_matmul(s, ident) == s and gf2_matmul(ident, s) == s
    pow_roundtrip = gf2_pow(s, 4) == ident
    return {
        "nullspace_checks": rows_out,
        "all_nullspace_checks_ok": all(
            r["orthogonal"]
            and r["rank_nullity_sum"] == r["nbits"]
            and r["nullspace_vectors_independent"]
            for r in rows_out
        ),
        "identity_multiplication_ok": bool(mul_ok),
        "shift_order_divides_n_4": bool(pow_roundtrip),
    }


def tensor_construction_section():
    ring_rows = []
    for rule in (90, 102, 110, 30):
        for n, steps in ((3, 1), (4, 1)):
            legs, entries = ring_graph_tensor(rule, n, steps)
            input_cut = list(range(n))
            matrix, _, _ = flatten_matrix_from_tensor(entries, 2 * n, input_cut)
            rank_input_output = rank_gf2_matrix(matrix)
            distinct_outputs = len({key[n:] for key in entries})
            ring_rows.append(
                {
                    "rule": rule,
                    "N": n,
                    "T": steps,
                    "legs": legs,
                    "term_count": len(entries),
                    "expected_terms": 1 << n,
                    "distinct_outputs": distinct_outputs,
                    "input_output_flattening_rank": int(rank_input_output),
                    "input_output_rank_equals_distinct_outputs": rank_input_output == distinct_outputs,
                }
            )
    # transfer matrix consistency including Frobenius polynomial checks
    transfer_rows = []
    for rule in LINEAR_RULES:
        for n, steps in ((3, 1), (3, 2), (6, 2), (6, 4)):
            direct = ring_transfer_matrix(rule, n, steps)
            powered = ring_transfer_via_pow(rule, n, steps)
            match = direct == powered
            poly_match = None
            if steps in (1, 2, 4):
                poly_match = direct == expected_shift_polynomial_rows(rule, n, steps)
            transfer_rows.append(
                {
                    "rule": rule,
                    "N": n,
                    "T": steps,
                    "direct_equals_pow": bool(match),
                    "matches_frobenius_shift_polynomial": poly_match,
                }
            )
    # open region consistency
    open_rows = []
    for rule in (90, 110, 22):
        for m, steps in ((2, 1), (2, 2)):
            legs, entries = open_region_tensor(rule, m, steps)
            d = m + 2 * steps
            open_rows.append(
                {
                    "rule": rule,
                    "M": m,
                    "T": steps,
                    "legs": legs,
                    "term_count": len(entries),
                    "expected_terms": 1 << d,
                    "boundary_entry_keys_unique": len(entries) == (1 << d),
                }
            )
    # causal cone consistency
    cone_rows = []
    for rule in (90, 110, 22, 30):
        for steps in (1, 2):
            legs, entries = causal_cone_tensor(rule, steps)
            cone_rows.append(
                {
                    "rule": rule,
                    "T": steps,
                    "legs": legs,
                    "term_count": len(entries),
                    "expected_terms": 1 << (2 * steps + 1),
                }
            )
    # one-step MPO local bond dimension contraction (N=3 exhaustive)
    mpo_rows = []
    for rule in (90, 102, 110):
        n = 3
        legs, entries = ring_graph_tensor(rule, n, 1)
        # contract local tensor W[y_i,x_i,bL,bR]=delta(y_i,f(bL,x_i,bR))
        # bonds between i-1,i carry pair (x_{i-1},x_i); ring contraction
        contracted = {}
        for xmask in range(1 << n):
            x = tuple((xmask >> i) & 1 for i in range(n))
            y = tuple(
                rule_output(rule, x[(i - 1) % n], x[i], x[(i + 1) % n])
                for i in range(n)
            )
            # the unique assignment of bond pairs (x_{i-1},x_i) satisfies all constraints
            ok = True
            for i in range(n):
                bL = (x[(i - 1) % n], x[i])
                bR = (x[i], x[(i + 1) % n])
                if bL[1] != bR[0]:
                    ok = False
                if y[i] != rule_output(rule, bL[0], bL[1], bR[1]):
                    ok = False
            if ok:
                key = x + y
                contracted[key] = contracted.get(key, 0) + 1
        mpo_rows.append(
            {
                "rule": rule,
                "N": n,
                "one_step_bond_dimension_declared": 4,
                "contraction_equals_graph_tensor": contracted == entries,
                "term_count": len(contracted),
            }
        )
    return {
        "ring_graph_tensor_checks": ring_rows,
        "ring_graph_all_consistent": all(
            r["term_count"] == r["expected_terms"] and r["input_output_rank_equals_distinct_outputs"]
            for r in ring_rows
        ),
        "transfer_matrix_checks": transfer_rows,
        "transfer_all_direct_equal_pow": all(r["direct_equals_pow"] for r in transfer_rows),
        "transfer_polynomial_checks_non_none": [
            r for r in transfer_rows if r["matches_frobenius_shift_polynomial"] is not None
        ],
        "transfer_all_polynomials_match": all(
            r["matches_frobenius_shift_polynomial"]
            for r in transfer_rows
            if r["matches_frobenius_shift_polynomial"] is not None
        ),
        "open_region_checks": open_rows,
        "open_region_all_consistent": all(r["boundary_entry_keys_unique"] for r in open_rows),
        "causal_cone_checks": cone_rows,
        "mpo_checks": mpo_rows,
        "mpo_all_contractions_equal": all(r["contraction_equals_graph_tensor"] for r in mpo_rows),
    }


def flat_spectrum_check(matrix):
    """Check that distinct nonzero rows are orthogonal and have equal weight.

    This is equivalent to the flattening Gram matrix on the row space being a
    scalar multiple of the identity, i.e. a flat nonzero singular spectrum.
    """
    nonzero = [row for row in matrix if any(row)]
    # collapse identical rows: distinct row patterns
    patterns = []
    for row in nonzero:
        t = tuple(row)
        if t not in patterns:
            patterns.append(t)
    weights = [sum(row) for row in patterns]
    orthogonal = True
    for a in range(len(patterns)):
        for b in range(a + 1, len(patterns)):
            dot = sum(x * y for x, y in zip(patterns[a], patterns[b]))
            if dot != 0:
                orthogonal = False
                break
        if not orthogonal:
            break
    return {
        "distinct_rows": len(patterns),
        "row_weights": sorted(set(weights)),
        "rows_pairwise_orthogonal": bool(orthogonal),
        "flat": bool(orthogonal and len(set(weights)) == 1),
    }


def linear_cut_formula_section():
    cuts_checked = 0
    mismatches = 0
    mismatches_f2 = 0
    mismatches_flat = 0
    flat_checks = 0
    by_rule = []
    for rule in LINEAR_RULES:
        rule_cuts = 0
        rule_mism = 0
        for n in CAPS["linear_formula_exhaustive_N"]:
            for steps in CAPS["linear_formula_exhaustive_T"]:
                P = ring_transfer_matrix(rule, n, steps)
                legs, entries = ring_graph_tensor(rule, n, steps)
                for mask in range(1, 1 << (2 * n)):
                    if bin(mask).count("1") > n:
                        continue
                    I = [j for j in range(n) if (mask >> j) & 1]
                    J = [i for i in range(n) if (mask >> (n + i)) & 1]
                    expected, lam = linear_flattening_rank(P, n, I, J)
                    u_pos = [k for k in range(2 * n) if (mask >> k) & 1]
                    matrix, _, _ = flatten_matrix_from_tensor(entries, 2 * n, u_pos)
                    rq = rank_Q_matrix(matrix)
                    r2 = rank_gf2_matrix(matrix)
                    cuts_checked += 1
                    rule_cuts += 1
                    if rq != expected:
                        mismatches += 1
                        rule_mism += 1
                    if r2 != expected:
                        mismatches_f2 += 1
                    if n == 3 and steps == 1:
                        flat_checks += 1
                        fs = flat_spectrum_check(matrix)
                        if not fs["flat"]:
                            mismatches_flat += 1
        by_rule.append(
            {"rule": rule, "cuts_checked": rule_cuts, "mismatches": rule_mism}
        )
    # affine extension: affine nonlinear rule profiles equal linear part profiles
    affine_checks = 0
    affine_mismatches = 0
    for rule in range(256):
        params = affine_rule_params(rule)
        if params is None or params["e"] != 1:
            continue
        lin = linear_part_rule(rule)
        n = 3
        P_lin = ring_transfer_matrix(lin, n, 1)
        legs_aff, entries_aff = ring_graph_tensor(rule, n, 1)
        for mask in range(1, 1 << (2 * n)):
            if bin(mask).count("1") > n:
                continue
            I = [j for j in range(n) if (mask >> j) & 1]
            J = [i for i in range(n) if (mask >> (n + i)) & 1]
            expected, _ = linear_flattening_rank(P_lin, n, I, J)
            u_pos = [k for k in range(2 * n) if (mask >> k) & 1]
            matrix, _, _ = flatten_matrix_from_tensor(entries_aff, 2 * n, u_pos)
            affine_checks += 1
            if rank_Q_matrix(matrix) != expected or rank_gf2_matrix(matrix) != expected:
                affine_mismatches += 1
    return {
        "theorem_id": "B1-02",
        "formula": "rank_Q = rank_GF(2) = 2^{lambda(I,J)}, lambda = rank_F2 P[J,I^c] + rank_F2 P[J^c,I]",
        "field_scope": "exact over Q and GF(2) for the 0/1 graph tensor; rank of P is over GF(2)",
        "rules_checked": list(LINEAR_RULES),
        "N_values": CAPS["linear_formula_exhaustive_N"],
        "T_values": CAPS["linear_formula_exhaustive_T"],
        "cuts_checked": cuts_checked,
        "mismatches_rank_Q": mismatches,
        "mismatches_rank_GF2": mismatches_f2,
        "by_rule": by_rule,
        "flat_spectrum_checks": flat_checks,
        "flat_spectrum_mismatches": mismatches_flat,
        "affine_extension_checks_N3_T1": affine_checks,
        "affine_extension_mismatches": affine_mismatches,
        "all_checks_pass": mismatches == 0 and mismatches_f2 == 0 and mismatches_flat == 0 and affine_mismatches == 0,
    }


def locality_bound_section():
    total_cuts = 0
    violations = 0
    saturations = 0
    strict = 0
    containment_checks = 0
    containment_failures = 0
    # Actual transfer supports contained in radius-T cyclic intervals
    for rule in LINEAR_RULES:
        for n in (3, 4, 5, 6, 7, 8, 9):
            for steps in (1, 2, min(3, n)):
                P = ring_transfer_matrix(rule, n, steps)
                for i in range(n):
                    support = [j for j in range(n) if (P[i] >> j) & 1]
                    allowed = {
                        j
                        for j in range(n)
                        if min((i - j) % n, (j - i) % n) <= steps
                    }
                    containment_checks += 1
                    if not set(support).issubset(allowed):
                        containment_failures += 1
    # Bound on lambda(I,J) using radius-T neighbourhoods
    for rule in LINEAR_RULES:
        for n in (4, 5, 6, 7):
            for steps in (1, 2):
                P = ring_transfer_matrix(rule, n, steps)
                for mask in range(1, 1 << (2 * n)):
                    if bin(mask).count("1") > n:
                        continue
                    I = [j for j in range(n) if (mask >> j) & 1]
                    J = [i for i in range(n) if (mask >> (n + i)) & 1]
                    lam = linear_lambda(P, n, I, J)
                    Ic = [j for j in range(n) if j not in I]
                    Jc = [i for i in range(n) if i not in J]
                    nb_J = set()
                    for i in J:
                        for j in range(n):
                            if min((i - j) % n, (j - i) % n) <= steps:
                                nb_J.add(j)
                    nb_I = set()
                    for j in I:
                        for i in range(n):
                            if min((i - j) % n, (j - i) % n) <= steps:
                                nb_I.add(i)
                    bound = min(len(J), len(nb_J & set(Ic))) + min(
                        len(I), len(nb_I & set(Jc))
                    )
                    total_cuts += 1
                    if lam > bound:
                        violations += 1
                    elif lam == bound:
                        saturations += 1
                    else:
                        strict += 1
    return {
        "theorem_id": "B1-04",
        "locality_support_checks": containment_checks,
        "locality_support_failures": containment_failures,
        "bound_cuts_checked": total_cuts,
        "bound_violations": violations,
        "bound_saturations": saturations,
        "bound_strict": strict,
        "formula": "lambda(I,J) <= min(|J|, |I^c cap N_T(J)|) + min(|I|, |J^c cap N_T(I)|)",
        "all_checks_pass": containment_failures == 0 and violations == 0,
    }


def calibration_family_section():
    rows = []
    for t in CAPS["calibration_family_t"]:
        n = 3 * t
        for rule in LINEAR_RULES:
            P = ring_transfer_matrix(rule, n, t)
            expected_poly = expected_shift_polynomial_rows(rule, n, t)
            # residue-class block diagonal property
            residue_ok = True
            for i in range(n):
                colmask = 0
                for k in range(3):
                    colmask |= 1 << (i % t + k * t)
                if P[i] & ~colmask:
                    residue_ok = False
                    break
            # induced 3x3 class matrix equals the N=3 one-step matrix
            class_matches_3cell = True
            if residue_ok:
                three = ring_transfer_matrix(rule, 3, 1)
                for r in range(t):
                    idx = [r, r + t, r + 2 * t]
                    sub = []
                    for a in range(3):
                        rowbits = 0
                        for b in range(3):
                            if (P[idx[a]] >> idx[b]) & 1:
                                rowbits |= 1 << b
                        sub.append(rowbits)
                    if sub != three:
                        class_matches_3cell = False
                        break
            sig = ring_bfg_signature(P, n, t, 0, 0)
            if rule in (0, 204):
                expected_s = [0, 0, 0]
                expected_eg = (0, 0, 0, 0)
                family = "trivial_local"
            elif rule in (90, 150):
                expected_s = [2 * t, 2 * t, 2 * t]
                expected_eg = (0, 0, 0, 2 * t)
                family = "pure_GHZ"
            else:
                expected_s = [2 * t, 2 * t, 2 * t]
                expected_eg = (t, t, t, 0)
                family = "pure_EPR_triangle"
            eg_tuple = (sig["e_AB"], sig["e_BC"], sig["e_CA"], sig["g"])
            rows.append(
                {
                    "t": t,
                    "N": n,
                    "rule": rule,
                    "family": family,
                    "shift_polynomial_matches": bool(P == expected_poly),
                    "residue_block_diagonal": bool(residue_ok),
                    "class_matches_3cell_rule": bool(class_matches_3cell),
                    "s": sig["local_schmidt_log2_ranks"],
                    "e_AB": sig["e_AB"],
                    "e_BC": sig["e_BC"],
                    "e_CA": sig["e_CA"],
                    "g": sig["g"],
                    "identity_ok": sig["identity_ok"],
                    "matches_expected_family": bool(
                        sig["local_schmidt_log2_ranks"] == expected_s
                        and eg_tuple == expected_eg
                        and sig["identity_ok"]
                    ),
                }
            )
    # Euclidean price and party-subset entropy comparisons, calibration pair 90 vs 102
    pair_rows = []
    for row in rows:
        if row["rule"] not in (90, 102):
            continue
        t = row["t"]
        sig = (row["e_AB"], row["e_BC"], row["e_CA"], row["g"])
        price_identity_ok = True
        for d_ab, d_bc, d_ca in DISTANCE_TRIPLES:
            p_counts = euclidean_price_from_counts(*sig, d_ab, d_bc, d_ca)
            p_s = euclidean_price_from_s(row["s"], d_ab, d_bc, d_ca)
            if p_counts != p_s:
                price_identity_ok = False
        pair_rows.append(
            {
                "rule": row["rule"],
                "t": t,
                "s": row["s"],
                "eg": list(sig),
                "euclidean_price_identity_all_triples": bool(price_identity_ok),
            }
        )
    # check equality between rule 90 and 102 for every t and distance triple
    equal_prices = True
    subset_entropy_equal = True
    subset_entropy_details = []
    for t in CAPS["calibration_family_t"]:
        n = 3 * t
        P90 = ring_transfer_matrix(90, n, t)
        P102 = ring_transfer_matrix(102, n, t)
        s90 = ring_bfg_signature(P90, n, t, 0, 0)
        s102 = ring_bfg_signature(P102, n, t, 0, 0)
        for d_ab, d_bc, d_ca in DISTANCE_TRIPLES:
            p90 = euclidean_price_from_s(s90["local_schmidt_log2_ranks"], d_ab, d_bc, d_ca)
            p102 = euclidean_price_from_s(s102["local_schmidt_log2_ranks"], d_ab, d_bc, d_ca)
            if p90 != p102:
                equal_prices = False
        subset_details_t = {}
        for subset in ([0], [1], [2], [0, 1], [1, 2], [2, 0]):
            lam90 = ring_party_union_cut_genus(P90, n, t, subset)
            lam102 = ring_party_union_cut_genus(P102, n, t, subset)
            nf90 = normal_form_subset_entropy(
                s90["e_AB"], s90["e_BC"], s90["e_CA"], s90["g"], subset
            )
            nf102 = normal_form_subset_entropy(
                s102["e_AB"], s102["e_BC"], s102["e_CA"], s102["g"], subset
            )
            if not (lam90 == lam102 == nf90 == nf102):
                subset_entropy_equal = False
            subset_details_t["".join("ABC"[p] for p in subset)] = {
                "rule90_lambda": lam90,
                "rule102_lambda": lam102,
                "normal_form_rule90": nf90,
                "normal_form_rule102": nf102,
            }
        subset_entropy_details.append({"t": t, "subset_entropies": subset_details_t})
    return {
        "theorem_id": "B1-05",
        "statement": "For N=3t, T=t, t=2^k, linear rules: (90,150) have (e,g)=(0,0,0,2t); (102,170,60,240) have (e,g)=(t,t,t,0); (0,204) trivial; all six nontrivial rules have s=(2t,2t,2t)",
        "t_values": CAPS["calibration_family_t"],
        "rows": rows,
        "all_shift_polynomial_matches": all(r["shift_polynomial_matches"] for r in rows),
        "all_residue_block_diagonal": all(r["residue_block_diagonal"] for r in rows),
        "all_class_match_3cell": all(r["class_matches_3cell_rule"] for r in rows),
        "all_match_expected_family": all(r["matches_expected_family"] for r in rows),
        "euclidean_price_pair_rows": pair_rows,
        "calibration_pair_euclidean_prices_equal_all_t_triples": bool(equal_prices),
        "party_subset_entropy_equal_all_t": bool(subset_entropy_equal),
        "party_subset_entropy_details": subset_entropy_details,
        "distance_triples": [[str(x) for x in triple] for triple in DISTANCE_TRIPLES],
        "tripod_price_conditionality": {
            "status": "conditional on reported contact tripod prices pair=2, triple=8/3",
            "rule90_tripod_price_unit_arm": "16t/3",
            "rule102_tripod_price_unit_arm": "6t",
            "raw_gap": "2t/3",
            "euclidean_price_unit_arm": "6t",
            "euclidean_normalized": "2t",
            "tripod_normalized_rule90": "2t",
            "tripod_normalized_rule102": "9t/4",
        },
    }


def no_go_collapse_section():
    rows = []
    mixed_cut_witness = None
    for rule in LINEAR_RULES:
        for t in (1, 2):
            n = 3 * t
            P = ring_transfer_matrix(rule, n, t)
            sig = ring_bfg_signature(P, n, t, 0, 0)
            if sig["e_AB"] is None:
                continue
            subset_match = True
            for subset in ([0], [1], [2], [0, 1], [1, 2], [2, 0]):
                lam = ring_party_union_cut_genus(P, n, t, subset)
                nf = normal_form_subset_entropy(
                    sig["e_AB"], sig["e_BC"], sig["e_CA"], sig["g"], subset
                )
                if lam != nf:
                    subset_match = False
            rows.append(
                {
                    "rule": rule,
                    "t": t,
                    "s": sig["local_schmidt_log2_ranks"],
                    "e_AB": sig["e_AB"],
                    "e_BC": sig["e_BC"],
                    "e_CA": sig["e_CA"],
                    "g": sig["g"],
                    "party_subset_entropies_match_normal_form": bool(subset_match),
                    "identity_ok": sig["identity_ok"],
                }
            )
            if rule == 90 and t == 1:
                # mixed individual-leg cut I={0,1}, J={0}; lam=3
                lam90 = linear_lambda(P, n, [0, 1], [0])
                P102 = ring_transfer_matrix(102, n, 1)
                lam102 = linear_lambda(P102, n, [0, 1], [0])
                mixed_cut_witness = {
                    "N": n,
                    "T": t,
                    "cut": "U={x0,x1,y0} (I={0,1},J={0})",
                    "rule90_lambda": lam90,
                    "rule90_flattening_rank": 1 << lam90,
                    "rule102_lambda": lam102,
                    "rule102_flattening_rank": 1 << lam102,
                    "cut_distinguishes_rule90_rule102": lam90 != lam102,
                }
    # verify 90 vs 102 share s at t=1,2,4 but differ in g
    pair = []
    for t in (1, 2, 4):
        n = 3 * t
        s90 = ring_bfg_signature(ring_transfer_matrix(90, n, t), n, t, 0, 0)
        s102 = ring_bfg_signature(ring_transfer_matrix(102, n, t), n, t, 0, 0)
        pair.append(
            {
                "t": t,
                "rule90_s": s90["local_schmidt_log2_ranks"],
                "rule102_s": s102["local_schmidt_log2_ranks"],
                "s_equal": s90["local_schmidt_log2_ranks"] == s102["local_schmidt_log2_ranks"],
                "rule90_g": s90["g"],
                "rule102_g": s102["g"],
                "g_differs": s90["g"] != s102["g"],
            }
        )
    return {
        "theorem_id": "B1-06/B1-07",
        "statement": "All spectral points/prices/entropies on tripartite affine CA graph tensors factor through the BFG normal form (e,g); Euclidean price depends only on s_A,s_B,s_C; party-subset entropies of rule 90 and 102 coincide at every t.",
        "conditionality": "BFG normal-form classification of tripartite stabilizer states is cited classical source; our exact GF(2) linear algebra verifies the counts and identities",
        "rows": rows,
        "all_party_subset_entropy_match": all(
            r["party_subset_entropies_match_normal_form"] for r in rows
        ),
        "all_identity_ok": all(r["identity_ok"] for r in rows),
        "mixed_cut_witness": mixed_cut_witness,
        "calibration_pair_s_equal_g_differs": pair,
        "all_checks_pass": all(r["identity_ok"] and r["party_subset_entropies_match_normal_form"] for r in rows),
    }


def frames_section():
    frame_rows = []
    orbit_multisets = {}
    t_values = CAPS["frames_t"]
    rules = (90, 102, 150, 170, 60, 240, 204, 0)
    for t in t_values:
        n = 3 * t
        for rule in rules:
            P = ring_transfer_matrix(rule, n, t)
            sigs = []
            for offset in range(n):
                for reflection in (0, 1):
                    sig = ring_bfg_signature(P, n, t, offset, reflection)
                    if sig["e_AB"] is None:
                        key = ("invalid",)
                    else:
                        key = (
                            tuple(sig["local_schmidt_log2_ranks"]),
                            (sig["e_AB"], sig["e_BC"], sig["e_CA"], sig["g"]),
                        )
                    sigs.append(key)
            counts = Counter(sigs)
            multiset_repr = [
                [
                    list(k[0]) if isinstance(k[0], tuple) else k[0],
                    list(k[1]) if len(k) > 1 and isinstance(k[1], tuple) else None,
                    int(v),
                ]
                for k, v in counts.items()
            ]
            multiset_repr.sort(key=lambda x: (str(x[0]), str(x[1]), x[2]))
            orbit_multisets[(t, rule)] = multisets_to_json(counts)
            frame_rows.append(
                {
                    "t": t,
                    "N": n,
                    "rule": rule,
                    "frame_count": len(sigs),
                    "unique_signatures": len(counts),
                    "signatures": multiset_repr,
                }
            )
    # check output-translation orbit equality for rule classes
    orbit_checks = []
    classes = {
        "calibration_class_90_102_60": [90, 102, 60],
        "shift_class_170_240_204": [170, 240, 204],
        "rule_150_single": [150],
        "rule_0_single": [0],
    }
    for t in t_values:
        for name, rule_list in classes.items():
            common = orbit_multisets[(t, rule_list[0])]
            equal = all(orbit_multisets[(t, r)] == common for r in rule_list)
            orbit_checks.append({"t": t, "class": name, "rules": rule_list, "orbit_multisets_equal": bool(equal)})
    return {
        "theorem_id": "B1-08",
        "statement": "Output-translation/reflection frames act by composing output permutations; transfer matrices differing by an output permutation have identical frame-orbit multisets of party-cut and BFG signature data.",
        "t_values": t_values,
        "rows": frame_rows,
        "orbit_checks": orbit_checks,
        "all_orbit_checks_pass": all(x["orbit_multisets_equal"] for x in orbit_checks),
        "sigma_output_translation_relation_at_2k": "For t=2^k, N=3t: P_90 = S^t P_102 = S^{2t} P_60; P_170 = S^t, P_240 = S^{-t}, P_204 = I; hence rule 90/102/60 share one frame orbit and 170/240/204 share the trivial frame orbit.",
    }


def multisets_to_json(counts):
    out = []
    for k, v in counts.items():
        if len(k) == 1:
            out.append(["invalid", None, int(v)])
        else:
            out.append(
                [
                    list(k[0]) if isinstance(k[0], tuple) else k[0],
                    list(k[1]) if isinstance(k[1], tuple) else k[1],
                    int(v),
                ]
            )
    out.sort(key=lambda x: (str(x[0]), str(x[1]), x[2]))
    return out


def open_spacetime_section():
    formula_rows = []
    cuts_checked = 0
    mismatches_f2 = 0
    mismatches_q = 0
    for rule in LINEAR_RULES:
        for m, steps in ((2, 1), (2, 2)):
            P = open_transfer_matrix(rule, m, steps)
            d = m + 2 * steps
            legs, entries = open_region_tensor(rule, m, steps)
            n_legs = d + m
            for mask in range(1, 1 << n_legs):
                if bin(mask).count("1") > n_legs // 2:
                    continue
                I = [k for k in range(d) if (mask >> k) & 1]
                J = [i for i in range(m) if (mask >> (d + i)) & 1]
                expected, lam = linear_flattening_rank(P, d, I, J)
                u_pos = [k for k in range(n_legs) if (mask >> k) & 1]
                matrix, _, _ = flatten_matrix_from_tensor(entries, n_legs, u_pos)
                rq = rank_Q_matrix(matrix)
                r2 = rank_gf2_matrix(matrix)
                cuts_checked += 1
                if r2 != expected:
                    mismatches_f2 += 1
                if rq != expected:
                    mismatches_q += 1
            formula_rows.append({"rule": rule, "M": m, "T": steps, "d_inputs": d, "legs": n_legs})
    # boundary trace causal reach sets
    reach_checks = 0
    reach_failures = 0
    for rule in LINEAR_RULES:
        for m, steps in ((2, 1), (2, 2), (3, 1), (3, 2)):
            P = open_transfer_matrix(rule, m, steps)
            d = m + 2 * steps
            for i in range(m):
                support = {k for k in range(d) if (P[i] >> k) & 1}
                allowed = set()
                for j in range(m):
                    if abs(i - j) <= steps:
                        allowed.add(j)
                for s in range(steps):
                    if i <= steps - 1 - s:
                        allowed.add(m + s)  # L_s
                    if (m - 1 - i) <= steps - 1 - s:
                        allowed.add(m + steps + s)  # R_s
                reach_checks += 1
                if not support.issubset(allowed):
                    reach_failures += 1
    return {
        "theorem_id": "B1-09/B1-10",
        "formula": "rank_Q = rank_GF(2) = 2^{lambda(I,J)} with lambda = rank_F2 P_open[J,I^c]+rank_F2 P_open[J^c,I] on boundary inputs (x0,L,R) of dimension M+2T",
        "formula_cases": formula_rows,
        "formula_cuts_checked": cuts_checked,
        "formula_mismatches_GF2": mismatches_f2,
        "formula_mismatches_Q": mismatches_q,
        "boundary_reach_checks": reach_checks,
        "boundary_reach_failures": reach_failures,
        "boundary_reach_rule": "x0_j allowed iff |i-j|<=T; L_s allowed iff i<=T-1-s; R_s allowed iff M-1-i<=T-1-s",
        "all_checks_pass": mismatches_f2 == 0 and mismatches_q == 0 and reach_failures == 0,
    }


def field_separation_section():
    # causal cone rule 110 T=2 cut U={x_{-2},x_{-1},x_0? positions first 3 indices 0,1,2}
    legs_c, entries_c = causal_cone_tensor(110, 2)
    matrix_c, rows_c, cols_c = flatten_matrix_from_tensor(entries_c, len(legs_c), [0, 1, 2])
    sum_c = rank_summary(matrix_c)
    # ring rule 22 N=4 T=2 cut U={x0,x2,y0,y1} positions 0,2,4,5
    legs_r, entries_r = ring_graph_tensor(22, 4, 2)
    matrix_r, rows_r, cols_r = flatten_matrix_from_tensor(entries_r, len(legs_r), [0, 2, 4, 5])
    sum_r = rank_summary(matrix_r)
    witness_rows = [
        {
            "name": "causal_cone_rule110_T2",
            "rule": 110,
            "T": 2,
            "cut": "base positions -2,-1,0 vs remaining base + output y",
            "shape": sum_c["shape"],
            "rank_gf2": sum_c["rank_gf2"],
            "rank_mod_prime": sum_c["rank_mod_prime"],
            "rank_Q_exact": sum_c["rank_Q_exact"],
            "determinant_int": sum_c.get("determinant_int"),
            "strict_Q_gt_gf2": bool(sum_c["rank_Q_exact"] > sum_c["rank_gf2"]),
            "modular_certificate_strict": sum_c["modular_certificate_strict_over_gf2"],
            "matrix_rows": ["".join(map(str, row)) for row in matrix_c],
        },
        {
            "name": "ring_rule22_N4_T2",
            "rule": 22,
            "N": 4,
            "T": 2,
            "cut": "U={x0,x2,y0,y1} (leg positions 0,2,4,5)",
            "shape": sum_r["shape"],
            "rank_gf2": sum_r["rank_gf2"],
            "rank_mod_prime": sum_r["rank_mod_prime"],
            "rank_Q_exact": sum_r["rank_Q_exact"],
            "determinant_int": sum_r.get("determinant_int"),
            "strict_Q_gt_gf2": bool(sum_r["rank_Q_exact"] > sum_r["rank_gf2"]),
            "modular_certificate_strict": sum_r["modular_certificate_strict_over_gf2"],
            "matrix_rows": ["".join(map(str, row)) for row in matrix_r],
        },
    ]
    # modular screens for absence in small cases
    screens = []
    # N=3 T=2 all 256 rules all cuts |U|<=3
    sep_found = 0
    rules_with_sep = set()
    cuts_total = 0
    for rule in range(256):
        legs, entries = ring_graph_tensor(rule, 3, 2)
        for mask in range(1, 1 << 6):
            if bin(mask).count("1") > 3:
                continue
            u_pos = [k for k in range(6) if (mask >> k) & 1]
            matrix, _, _ = flatten_matrix_from_tensor(entries, 6, u_pos)
            r2 = rank_gf2_matrix(matrix)
            mods = [rank_mod_prime(matrix, p) for p in MODULAR_PRIMES]
            cuts_total += 1
            if max(mods) > r2:
                sep_found += 1
                rules_with_sep.add(rule)
    screens.append(
        {
            "scope": "ring N=3,T=2, all 256 rules, all cuts |U|<=3",
            "cuts_checked": cuts_total,
            "separation_witness_cuts_detected": sep_found,
            "rules_with_detected_separation": sorted(rules_with_sep),
        }
    )
    # N=4 T=1 all 256 rules all cuts |U|<=4
    sep_found = 0
    rules_with_sep = set()
    cuts_total = 0
    for rule in range(256):
        legs, entries = ring_graph_tensor(rule, 4, 1)
        for mask in range(1, 1 << 8):
            if bin(mask).count("1") > 4:
                continue
            u_pos = [k for k in range(8) if (mask >> k) & 1]
            matrix, _, _ = flatten_matrix_from_tensor(entries, 8, u_pos)
            r2 = rank_gf2_matrix(matrix)
            mods = [rank_mod_prime(matrix, p) for p in MODULAR_PRIMES]
            cuts_total += 1
            if max(mods) > r2:
                sep_found += 1
                rules_with_sep.add(rule)
    screens.append(
        {
            "scope": "ring N=4,T=1, all 256 rules, all cuts |U|<=4",
            "cuts_checked": cuts_total,
            "separation_witness_cuts_detected": sep_found,
            "rules_with_detected_separation": sorted(rules_with_sep),
        }
    )
    # causal cone T=2 all 256 rules cuts |U|<=3
    sep_found = 0
    rules_with_sep = set()
    cuts_total = 0
    for rule in range(256):
        legs, entries = causal_cone_tensor(rule, 2)
        for mask in range(1, 1 << 6):
            if bin(mask).count("1") > 3:
                continue
            u_pos = [k for k in range(6) if (mask >> k) & 1]
            matrix, _, _ = flatten_matrix_from_tensor(entries, 6, u_pos)
            r2 = rank_gf2_matrix(matrix)
            mods = [rank_mod_prime(matrix, p) for p in MODULAR_PRIMES]
            cuts_total += 1
            if max(mods) > r2:
                sep_found += 1
                rules_with_sep.add(rule)
    screens.append(
        {
            "scope": "causal cone T=2 (5 base inputs + 1 output), all 256 rules, all cuts |U|<=3",
            "cuts_checked": cuts_total,
            "separation_witness_cuts_detected": sep_found,
            "rules_with_detected_separation": sorted(rules_with_sep),
        }
    )
    return {
        "theorem_id": "B1-11",
        "inequality": "rank_GF(2)(M) <= rank_Q(M) and rank_Fp(M) <= rank_Q(M) for every integer matrix M and prime p; hence rank_Fp > rank_GF(2) certifies strict rational/support separation",
        "witnesses": witness_rows,
        "any_witness_strict": any(w["strict_Q_gt_gf2"] and w["modular_certificate_strict"] for w in witness_rows),
        "modular_screens": screens,
        "conjecture": "Every non-affine radius-one ECA rule admits a finite spacetime tensor and cut with strict rank_Q > rank_GF(2); smallest witnesses found at depth 2 (N=4 ring rule 22; T=2 causal cone rule 110).",
    }


def mpo_baseline_section():
    rows = []
    for rule in (90, 102, 110, 22):
        n = 3
        legs, entries = ring_graph_tensor(rule, n, 1)
        # fixed open-chain ordering x0,y0,x1,y1,...
        order = []
        for i in range(n):
            order.extend([i, n + i])
        prefix_ranks = []
        for k in range(1, 2 * n):
            u_pos = order[:k]
            matrix, _, _ = flatten_matrix_from_tensor(entries, 2 * n, u_pos)
            prefix_ranks.append(rank_gf2_matrix(matrix))
        rows.append(
            {
                "rule": rule,
                "N": n,
                "T": 1,
                "ordering": "x0,y0,x1,y1,x2,y2",
                "prefix_flattening_ranks": [int(v) for v in prefix_ranks],
                "note": "minimal contiguous MPO bond dimensions equal these flattening ranks (baseline; not a new invariant)",
            }
        )
    return {
        "theorem_id": "baseline",
        "statement": "For a fixed open-chain ordering, exact minimal contiguous MPO bond dimensions are flattening ranks; computed here only as a baseline comparison.",
        "rows": rows,
        "one_step_MPO_bond_dimension_declared": 4,
    }


def provenance_hashes(paths):
    root = Path(__file__).resolve().parents[2]
    out = {}
    for rel in paths:
        p = root / rel
        if not p.exists():
            out[rel] = None
            continue
        h = hashlib.sha256()
        with p.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        out[rel] = h.hexdigest()
    return out
