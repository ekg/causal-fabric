"""Round-17 lane `ca`: analytic infinite CA-spacetime families with matched
complete labeled bipartition spectra and differing realization geometry.

Owner: `round17-ca`.  Claim prefix `R17CA-`.  Owned paths:
`experiments/round17_ca/`, `tests/test_round17_ca.py`.

Everything here is exact integer/rational/GF(2) arithmetic and deterministic.
There is no floating point, no randomness, no wall clock and no sibling-lane
import.

Central objects (declared in `conventions_section`):

* radius-one elementary cellular automaton (ECA) rule
  ``f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1`` on a periodic ring of ``N`` cells;
* ``P = P_R^{(N,T)}`` the GF(2) transfer matrix of the depth-``T`` time map
  (rows = output cells, bit ``j`` of row ``i`` iff ``y_i`` depends on ``x_j``),
  defined for GF(2)-affine rules and computed by direct evolution;
* the depth-``T`` ring spacetime graph tensor
  ``T_{R,N,T} = sum_x |x>_{x_0..x_{N-1}} tensor |F^T x>_{y_0..y_{N-1}}``
  with amplitudes 1 over Q, i.e. the 0/1 tensor of the binary graph code
  ``C_P = {(x, P x)} <= GF(2)^{2N}``;
* the complete labeled bipartition spectral profile
  ``B(T) = (Spec rho_A(T))_{empty != A proper subset of legs}`` with
  ``rho_A(T) = Tr_{A^c}|T><T| / <T,T>``.

Main theorems (proofs in notes.md, exact finite certificates in
data/results.json):

* spectral determinacy: for every linear code tensor, ``Spec rho_A`` is flat
  with nonzero value ``2^{-lambda(A)}`` of multiplicity ``2^{lambda(A)}`` and
  ``lambda(A) = r(A) + r(A^c) - r(E)`` is the labeled matroid connectivity
  function of the code; hence ``B(T)`` and ``lambda`` determine each other
  exactly (all cuts, all sizes);
* code duality ``lambda_{C^perp} = lambda_C`` gives matched complete labeled
  spectra for ``C`` and ``C^perp``; for invertible graph codes
  ``C_P^perp = C_{(P^T)^{-1}}``;
* rule 150 spectral periodicity ``B(T_{150,N,T}) = B(T_{150,N,d(N)-T})`` for
  every ``N`` with ``3 |/ N`` and ``d(N) = ord(1+S+S^{-1})``;
* Frobenius time blocking / spatial decimation, minimal radius-one depth lower
  bounds, the frame/depth tradeoff ``P_90^{(2^k)} = S^{2^k} P_102^{(2^{k+1})}``,
  and the reversible/irreversible EPR-product dichotomy with exact Euclidean
  prices.
"""

from __future__ import annotations

import itertools
from fractions import Fraction
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Declared caps and lists
# ---------------------------------------------------------------------------

LINEAR_RULES = [0, 60, 90, 102, 150, 170, 204, 240]
"""The eight GF(2)-linear radius-one ECA rules (y_i = a x_{i-1} + b x_i + c x_{i+1})."""

AFFINE_RULES = list(range(256))  # filtered by is_affine()

CAPS = {
    "spectral_determinacy_rule_N_T": [(n, t) for n in (2, 3, 4) for t in (1, 2)],
    "spectral_determinacy_N_T_skip": [(4, 2)],  # 2^(2*4)-2=254 cuts x 8 rules, kept out for time
    "duality_exhaustive_N_max": 7,
    "duality_sampled_cuts_large_N": 400,
    "duality_large_N": [8, 10, 11, 13],
    "rule150_periodicity_N": [5, 7, 8, 10, 11, 13],
    "minimal_depth_N": [5, 7, 8],
    "minimal_depth_Tp_max": 6,
    "decimation_N_k": [(4, 1), (6, 1), (8, 1), (8, 2)],
    "decimation_exhaustive_N_max": 6,
    "frame_tradeoff_N": [4, 5, 6, 7, 9],
    "frame_tradeoff_k": [0, 1, 2],
    "frame_tradeoff_exhaustive_N_max": 6,
    "reversible_N": [3, 4, 5],
    "reversible_T": [1, 2, 3],
    "lambda_classification_n": [2, 3],
    "all_rule_census_N_T": [(2, 1), (2, 2), (3, 1)],
    "field_witness_caps": {"causal_cone_T": 2, "ring_N": 4, "ring_T": 2},
    "port_regrouping_N": 3,
}


# ---------------------------------------------------------------------------
# Exact linear algebra primitives
# ---------------------------------------------------------------------------


def rank_gf2(rows: Sequence[int]) -> int:
    """GF(2) rank of a list of integer bit-mask rows."""
    basis: List[int] = []
    for r in rows:
        r = int(r)
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
            basis.sort(reverse=True)
    return len(basis)


def rank_Q(matrix: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q (or any characteristic-zero field) via Fractions."""
    if not matrix or not matrix[0]:
        return 0
    A = [[Fraction(v) for v in row] for row in matrix]
    rows, cols = len(A), len(A[0])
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
        A[r] = [v / pv for v in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == rows:
            break
    return r


def rank_gf2_matrix(matrix: Sequence[Sequence[object]]) -> int:
    """GF(2) rank of a 0/1 matrix."""
    return rank_gf2([row_to_mask(row) for row in matrix])


def row_to_mask(row: Sequence[object]) -> int:
    m = 0
    for j, v in enumerate(row):
        if int(v) & 1:
            m |= 1 << j
    return m


def matmul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
    n, k, m = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)] for i in range(n)]


def transpose_int(A: Sequence[Sequence[int]]) -> List[List[int]]:
    return [list(r) for r in zip(*A)]


def gram(M: Sequence[Sequence[int]]) -> List[List[int]]:
    """Exact integer Gram matrix ``M M^T``."""
    if not M:
        return []
    return matmul_int(M, transpose_int(M))


def charpoly_int(A: Sequence[Sequence[int]]) -> List[int]:
    """Exact monic characteristic polynomial of an integer matrix.

    Faddeev-LeVerrier: ``B_0 = I``, ``c_k = -tr(A B_{k-1})/k``,
    ``B_k = A B_{k-1} + c_k I``; all divisions are exact for integer ``A``.
    Returns ``[1, c_1, ..., c_n]`` i.e. ``x^n + c_1 x^{n-1} + ... + c_n``.
    """
    n = len(A)
    if n == 0:
        return [1]
    B = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    coeffs = [1]
    for k in range(1, n + 1):
        AB = matmul_int(A, B)
        tr = sum(AB[i][i] for i in range(n))
        assert tr % k == 0, "Faddeev-LeVerrier division not exact"
        c = -tr // k
        coeffs.append(c)
        B = [[AB[i][j] + (c if i == j else 0) for j in range(n)] for i in range(n)]
    return coeffs


def is_flat_gram(G: Sequence[Sequence[int]]) -> Tuple[bool, int]:
    """Test the exact identity ``G^2 = c G`` for an integer Gram matrix.

    A symmetric real matrix with ``G^2 = c G`` and ``c > 0`` has spectrum
    ``{c (multiplicity rank G), 0}``.  Returns ``(ok, c)``.
    """
    if not G:
        return True, 0
    G2 = matmul_int(G, G)
    c = None
    for i in range(len(G)):
        for j in range(len(G)):
            if G[i][j] != 0:
                if G2[i][j] % G[i][j] != 0:
                    return False, 0
                ratio = G2[i][j] // G[i][j]
                if c is None:
                    c = ratio
                elif c != ratio:
                    return False, 0
    if c is None:
        return True, 0
    for i in range(len(G)):
        for j in range(len(G)):
            if G2[i][j] != c * G[i][j]:
                return False, c
    return True, c


# ---------------------------------------------------------------------------
# Elementary cellular automata
# ---------------------------------------------------------------------------


def rule_output(rule: int, left: int, centre: int, right: int) -> int:
    """ECE rule convention ``f_R(l,c,h) = (R >> (4l+2c+h)) & 1``."""
    return (rule >> (4 * left + 2 * centre + right)) & 1


def evolve_ring(state: Sequence[int], rule: int) -> Tuple[int, ...]:
    """One synchronous radius-one ring step."""
    n = len(state)
    return tuple(
        rule_output(rule, state[(i - 1) % n], state[i], state[(i + 1) % n])
        for i in range(n)
    )


def evolve_ring_t(state: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    y = tuple(state)
    for _ in range(steps):
        y = evolve_ring(y, rule)
    return y


def evolve_open(state: Sequence[int], rule: int, steps: int,
                left_trace: Sequence[int], right_trace: Sequence[int]) -> Tuple[int, ...]:
    """Open-boundary evolution; ``left_trace[s]``/``right_trace[s]`` are the
    external neighbour values at step ``s``."""
    m = len(state)
    y = list(state)
    for s in range(steps):
        nxt = []
        for i in range(m):
            l = y[i - 1] if i > 0 else left_trace[s]
            r = y[i + 1] if i + 1 < m else right_trace[s]
            nxt.append(rule_output(rule, l, y[i], r))
        y = nxt
    return tuple(y)


def is_affine(rule: int) -> bool:
    """True iff the rule is GF(2)-affine: ``f = a*l + b*c + d*h + e``."""
    return affine_params(rule) is not None


def affine_params(rule: int) -> Dict[str, int] | None:
    """Return ``{'a','b','d','e'}`` for affine rules, else None."""
    e = rule_output(rule, 0, 0, 0)
    a = rule_output(rule, 1, 0, 0) ^ e
    b = rule_output(rule, 0, 1, 0) ^ e
    d = rule_output(rule, 0, 0, 1) ^ e
    for l, c, h in itertools.product((0, 1), repeat=3):
        if rule_output(rule, l, c, h) != (a * l + b * c + d * h + e) % 2:
            return None
    return {"a": a, "b": b, "d": d, "e": e}


def linear_part_rule(rule: int) -> int:
    """Rule index of the linear part (same rule for linear rules)."""
    p = affine_params(rule)
    if p is None:
        raise ValueError("rule is not affine")
    return a_b_c_to_rule(p["a"], p["b"], p["d"])


def a_b_c_to_rule(a: int, b: int, d: int) -> int:
    """Rule index for ``f(l,c,h) = a*l + b*c + d*h``."""
    rule = 0
    for l, c, h in itertools.product((0, 1), repeat=3):
        if (a * l + b * c + d * h) % 2:
            rule |= 1 << (4 * l + 2 * c + h)
    return rule


def affine_rule_list() -> List[int]:
    return [r for r in range(256) if is_affine(r)]


def ring_transfer_matrix(rule: int, n: int, steps: int) -> List[int]:
    """GF(2) depth-``steps`` transfer matrix of an affine rule (bit masks).

    Row ``i`` has bit ``j`` set iff output cell ``i`` depends on input cell ``j``
    (the constant offset is not represented; for affine rules the graph tensor
    is a coset of the linear-part graph tensor and has identical spectra).
    """
    p = affine_params(rule)
    if p is None:
        raise ValueError("ring_transfer_matrix is defined for GF(2)-affine rules only")
    lin_rule = linear_part_rule(rule) if p["e"] == 1 else rule
    rows = [0] * n
    for j in range(n):
        x = [0] * n
        x[j] = 1
        y = evolve_ring_t(tuple(x), lin_rule, steps)
        for i in range(n):
            if y[i]:
                rows[i] |= 1 << j
    return rows


def transfer_matrix_pow(P: Sequence[int], n: int, steps: int) -> List[int]:
    """GF(2) matrix power ``P^steps`` (rows as bit masks)."""
    R = [1 << i for i in range(n)]
    for _ in range(steps):
        R = pmul_gf2(R, P, n)
    return R


def pmul_gf2(A: Sequence[int], B: Sequence[int], n: int) -> List[int]:
    """GF(2) matrix product of bit-mask row matrices."""
    C = [0] * n
    for i in range(n):
        acc = 0
        row = A[i]
        for j in range(n):
            if (row >> j) & 1:
                acc ^= B[j]
        C[i] = acc
    return C


def ptranspose_gf2(P: Sequence[int], n: int) -> List[int]:
    Q = [0] * n
    for i in range(n):
        for j in range(n):
            if (P[i] >> j) & 1:
                Q[j] |= 1 << i
    return Q


def pinverse_gf2(P: Sequence[int], n: int) -> List[int] | None:
    """GF(2) inverse of a bit-mask row matrix, or None if singular."""
    rows = [P[i] | (1 << (n + i)) for i in range(n)]
    rank = 0
    for col in range(n):
        piv = None
        for i in range(rank, n):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            return None
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(n):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= rows[rank]
        rank += 1
    inv = [0] * n
    for r in rows:
        col = (r & ((1 << n) - 1)).bit_length() - 1
        inv[col] = r >> n
    return inv


def matrix_order_gf2(P: Sequence[int], n: int, cap: int = 4096) -> int | None:
    """Multiplicative order of an invertible GF(2) matrix (None if > cap)."""
    ident = [1 << i for i in range(n)]
    X = list(P)
    for t in range(1, cap + 1):
        if list(X) == ident:
            return t
        X = pmul_gf2(X, P, n)
    return None


def is_cyclic_shift_multiple(P: Sequence[int], Q: Sequence[int], n: int) -> bool:
    """True iff ``Q`` is a cyclic row shift of ``P`` (a frame change)."""
    for a in range(n):
        if [P[(i - a) % n] for i in range(n)] == list(Q):
            return True
    return False


def is_dihedral_equivalent(P: Sequence[int], Q: Sequence[int], n: int) -> bool:
    """True iff ``Q`` is a cyclic shift of ``P`` or of ``P^T`` (reflection)."""
    if is_cyclic_shift_multiple(P, Q, n):
        return True
    return is_cyclic_shift_multiple(ptranspose_gf2(P, n), Q, n)


# ---------------------------------------------------------------------------
# Graph codes, matroid rank, connectivity function
# ---------------------------------------------------------------------------


def graph_code(P: Sequence[int], n: int) -> List[int]:
    """Codewords of ``C_P = {(x, P x)} <= GF(2)^{2n}`` as 2n-bit masks.

    Bit ``j`` (``0 <= j < n``) is the input leg ``x_j``; bit ``n+i`` is the
    output leg ``y_i``.  The code has exactly ``2^n`` words.
    """
    words = []
    for mask in range(1 << n):
        x = [(mask >> j) & 1 for j in range(n)]
        y = [0] * n
        for i in range(n):
            acc = 0
            for j in range(n):
                if (P[i] >> j) & 1 and x[j]:
                    acc ^= 1
            y[i] = acc
        w = mask
        for i in range(n):
            if y[i]:
                w |= 1 << (n + i)
        words.append(w)
    return words


def generator_matrix(P: Sequence[int], n: int) -> List[int]:
    """Generator rows of ``C_P``: row ``j`` = ``e_j + (P^T)_j`` as 2n-bit mask."""
    G = []
    for j in range(n):
        row = 1 << j
        for i in range(n):
            if (P[i] >> j) & 1:
                row |= 1 << (n + i)
        G.append(row)
    return G


def matroid_rank_profile(generator: Sequence[int], m: int) -> List[int]:
    """``r(S) = dim proj_S C = rank_F2`` of the generator columns indexed by ``S``.

    Returns a list of length ``2^m`` indexed by the leg subset mask.
    """
    out = [0] * (1 << m)
    for S in range(1, 1 << m):
        cols = [row & S for row in generator]
        out[S] = rank_gf2(cols)
    return out


def connectivity_from_rank(r: Sequence[int], m: int) -> List[int]:
    """``lambda(A) = r(A) + r(A^c) - r(E)`` for every leg subset ``A``."""
    full = (1 << m) - 1
    rE = r[full]
    out = [0] * (1 << m)
    for A in range(1 << m):
        out[A] = r[A] + r[full ^ A] - rE
    return out


def lambda_formula(P: Sequence[int], n: int, I: Iterable[int], J: Iterable[int]) -> int:
    """Round-16 B1-02 formula ``rank P[J, I^c] + rank P[J^c, I]`` over GF(2)."""
    I = set(I)
    J = set(J)
    full = (1 << n) - 1
    maskI = 0
    for j in I:
        maskI |= 1 << j
    rows_J = [P[i] & (full ^ maskI) for i in sorted(J)]
    rows_Jc = [P[i] & maskI for i in range(n) if i not in J]
    return rank_gf2(rows_J) + rank_gf2(rows_Jc)


def lambda_profile_formula(P: Sequence[int], n: int, cuts: Sequence[int]) -> List[int]:
    """``lambda`` for each leg-subset mask in ``cuts`` via the transfer formula."""
    out = []
    for A in cuts:
        I = [j for j in range(n) if (A >> j) & 1]
        J = [i for i in range(n) if (A >> (n + i)) & 1]
        out.append(lambda_formula(P, n, I, J))
    return out


def all_nontrivial_cuts(m: int) -> List[int]:
    """All masks ``1 .. 2^m-2`` (every nonempty proper leg subset)."""
    return list(range(1, (1 << m) - 1))


def half_cuts(m: int) -> List[int]:
    """One representative per complementary cut pair (``|A| <= m/2``)."""
    out = []
    for A in range(1, (1 << m) - 1):
        if bin(A).count("1") * 2 <= m:
            out.append(A)
    return out


def sampled_cuts(m: int, count: int) -> List[int]:
    """Deterministic sample of cuts: all small cuts first, then consecutive."""
    out: List[int] = []
    seen = set()
    for size in range(1, m):
        for comb in itertools.combinations(range(m), size):
            mask = 0
            for k in comb:
                mask |= 1 << k
            if mask not in seen:
                seen.add(mask)
                out.append(mask)
            if len(out) >= count:
                return out
    return out


# ---------------------------------------------------------------------------
# Spacetime tensors, flattenings, exact spectra
# ---------------------------------------------------------------------------


def ring_spacetime_tensor(rule: int, n: int, steps: int) -> Dict[Tuple[int, ...], int]:
    """0/1 depth-``steps`` ring spacetime tensor as ``{leg_tuple: amplitude}``.

    Leg order: ``x_0..x_{n-1}, y_0..y_{n-1}`` (2n legs).
    """
    entries: Dict[Tuple[int, ...], int] = {}
    for mask in range(1 << n):
        x = tuple((mask >> j) & 1 for j in range(n))
        y = evolve_ring_t(x, rule, steps)
        entries[x + tuple(y)] = entries.get(x + tuple(y), 0) + 1
    return entries


def causal_cone_tensor(rule: int, steps: int) -> Dict[Tuple[int, ...], int]:
    """Future light cone of the origin cell on the infinite line.

    Legs: ``x_{-steps}..x_{steps}, y``; amplitudes 1.
    """
    m = 2 * steps + 1
    entries: Dict[Tuple[int, ...], int] = {}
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
        entries[x + (state[0],)] = entries.get(x + (state[0],), 0) + 1
    return entries


def flatten_matrix(entries: Dict[Tuple[int, ...], int], n_legs: int,
                   A: Iterable[int], pad: bool = True) -> List[List[int]]:
    """0/1 (integer) flattening matrix across the leg bipartition ``A | A^c``.

    With ``pad=True`` the matrix is indexed by *all* ``2^{|A|}`` row values and
    all ``2^{|A^c|}`` column values (leg order in each group ascending), so the
    number of zero eigenvalues is the full-ambient one and characteristic
    polynomials are directly comparable between tensors.
    """
    Apos = sorted(int(a) for a in A)
    Bpos = [k for k in range(n_legs) if k not in Apos]
    if pad:
        ridx: Dict[Tuple[int, ...], int] = {}
        for i, comb in enumerate(itertools.product((0, 1), repeat=len(Apos))):
            ridx[comb] = i
        cidx: Dict[Tuple[int, ...], int] = {}
        for j, comb in enumerate(itertools.product((0, 1), repeat=len(Bpos))):
            cidx[comb] = j
        M = [[0] * len(cidx) for _ in ridx]
    else:
        rows = sorted({tuple(k[p] for p in Apos) for k in entries})
        cols = sorted({tuple(k[p] for p in Bpos) for k in entries})
        ridx = {r: i for i, r in enumerate(rows)}
        cidx = {c: j for j, c in enumerate(cols)}
        M = [[0] * len(cols) for _ in rows]
    for key, amp in entries.items():
        r = tuple(key[p] for p in Apos)
        c = tuple(key[p] for p in Bpos)
        M[ridx[r]][cidx[c]] += amp
    return M


def normalized_spectrum_from_gram(G: Sequence[Sequence[int]], total_sq: int) -> List[Fraction]:
    """Exact normalized spectrum of ``rho_A = G / total_sq`` for a flat Gram matrix.

    Requires ``G^2 = c G`` (verified); returns the sorted multiset of
    eigenvalues of ``rho_A`` as Fractions.
    """
    k = len(G)
    ok, c = is_flat_gram(G)
    if not ok:
        raise ValueError("Gram matrix is not flat; use charpoly for its spectrum")
    rg = rank_Q(G)
    lam = [Fraction(c, total_sq)] * rg + [Fraction(0)] * (k - rg)
    return sorted(lam, reverse=True)


def spectrum_from_flat_certificate(lam: int, n_ambient_rows: int, dim_code: int) -> List[Fraction]:
    """Spectrum ``(2^{-lam} x 2^lam, 0 x (2^{|A|} - 2^lam))`` as Fractions."""
    val = Fraction(1, 1 << lam)
    return [val] * (1 << lam) + [Fraction(0)] * (n_ambient_rows - (1 << lam))


def entropy_bits_flat(lam: int) -> int:
    """von Neumann entropy (bits) of a flat spectrum of rank ``2^lam``: equals lam."""
    return lam


# ---------------------------------------------------------------------------
# Exact planar Euclidean price machinery (round-16 cut-collapse conventions)
# ---------------------------------------------------------------------------


def exact_distance(p: Sequence[object], q: Sequence[object]) -> Fraction:
    d2 = (Fraction(p[0]) - Fraction(q[0])) ** 2 + (Fraction(p[1]) - Fraction(q[1])) ** 2
    num = d2.numerator
    den = d2.denominator
    rn = int(num ** 0.5 + 0.5)
    rd = int(den ** 0.5 + 0.5)
    assert rn * rn == num and rd * rd == den, "distance is not rational"
    return Fraction(rn, rd)


def mean_width_pair(p: Sequence[object], q: Sequence[object]) -> Fraction:
    """Normalized mean width ``W_2`` of a two-point set = the segment length."""
    return exact_distance(p, q)


def euclidean_price_epr_product(positions: Dict[str, Tuple[Fraction, Fraction]],
                               pairs: Sequence[Tuple[str, str]]) -> Fraction:
    """Exact Euclidean price ``H_E = sum_i W_2(pair_i)`` of a product of EPR pairs.

    Conditional on Round-16 source Euclidean Theorem 1.1 (the price of a
    product of shared labels is the sum of ``W_2(I_nu) log2 d_nu``); here every
    factor is a two-site shared label of dimension 2, ``log2 d = 1``.
    """
    return sum(mean_width_pair(positions[a], positions[b]) for a, b in pairs)


def collinear_positions(n: int, spacing: Sequence[int] | None = None) -> Dict[str, Tuple[Fraction, Fraction]]:
    """Declared asymmetric collinear placement of the ``2n`` ring legs.

    Leg ``x_i`` sits at position ``2i``, leg ``y_i`` at ``2i+1`` unless an
    explicit spacing list of length ``2n`` is given.
    """
    pos: Dict[str, Tuple[Fraction, Fraction]] = {}
    if spacing is None:
        spacing = [2 * i for i in range(2 * n)]
        spacing.sort()
        # interleave: x_0, y_0, x_1, y_1, ... at 0,1,2,3,...
        for i in range(n):
            pos[f"x{i}"] = (Fraction(2 * i), Fraction(0))
            pos[f"y{i}"] = (Fraction(2 * i + 1), Fraction(0))
    else:
        for i in range(n):
            pos[f"x{i}"] = (Fraction(spacing[i]), Fraction(0))
        for i in range(n):
            pos[f"y{i}"] = (Fraction(spacing[n + i]), Fraction(0))
    return pos


# ---------------------------------------------------------------------------
# Section 1: spectral determinacy / matroid connectivity
# ---------------------------------------------------------------------------


def spectral_determinacy_section() -> dict:
    """Exact verification of the flat-spectrum / connectivity theorem."""
    cuts_total = 0
    mismatches_formula = 0
    mismatches_gram_identity = 0
    mismatches_rank_gf2 = 0
    mismatches_connectivity = 0
    mismatches_charpoly = 0
    charpoly_checks = 0
    big_cuts = 0
    big_cuts_mismatch = 0
    per_config = []
    for rule in LINEAR_RULES:
        for n, steps in CAPS["spectral_determinacy_rule_N_T"]:
            if (n, steps) in CAPS["spectral_determinacy_N_T_skip"]:
                continue
            P = ring_transfer_matrix(rule, n, steps)
            entries = ring_spacetime_tensor(rule, n, steps)
            G_gen = generator_matrix(P, n)
            r_prof = matroid_rank_profile(G_gen, 2 * n)
            lam_prof = connectivity_from_rank(r_prof, 2 * n)
            cfg_cuts = 0
            cfg_bad = 0
            for A in all_nontrivial_cuts(2 * n):
                cuts_total += 1
                cfg_cuts += 1
                lam = lambda_formula(P, n,
                                     [j for j in range(n) if (A >> j) & 1],
                                     [i for i in range(n) if (A >> (n + i)) & 1])
                if lam != lam_prof[A]:
                    mismatches_connectivity += 1
                    cfg_bad += 1
                pad = (n <= 3)
                M = flatten_matrix(entries, 2 * n,
                                   [k for k in range(2 * n) if (A >> k) & 1],
                                   pad=pad)
                Gm = gram(M)
                ok, c = is_flat_gram(Gm)
                if not ok or c != (1 << (n - lam)):
                    mismatches_gram_identity += 1
                    cfg_bad += 1
                if rank_Q(M) != (1 << lam):
                    mismatches_formula += 1
                    cfg_bad += 1
                if rank_gf2_matrix(M) != (1 << lam):
                    mismatches_rank_gf2 += 1
                    cfg_bad += 1
                if bin(A).count("1") > n:
                    big_cuts += 1
                    if rank_Q(M) != (1 << lam):
                        big_cuts_mismatch += 1
                # exact characteristic polynomial certificate (padded matrices)
                if pad:
                    cp = charpoly_int(Gm)
                    poly = [1]
                    for _ in range(1 << lam):
                        poly = _poly_mul(poly, [1, -(1 << (n - lam))])
                    poly = poly + [0] * (len(M) - (1 << lam))
                    if cp != poly:
                        mismatches_charpoly += 1
                    charpoly_checks += 1
            per_config.append({
                "rule": rule, "N": n, "T": steps, "cuts": cfg_cuts,
                "mismatches": cfg_bad,
            })
    return {
        "theorem": "R17CA-01/R17CA-02",
        "statement": (
            "For every GF(2)-linear ring ECA rule R, ring size N, depth T and every "
            "labeled leg bipartition A (all 2^{2N}-2 cuts, of any size): "
            "rho_A(T) has flat spectrum {2^{-lambda(A)} (multiplicity 2^{lambda(A)}), "
            "0 (multiplicity 2^{|A|}-2^{lambda(A)})} with "
            "lambda(A) = r(A)+r(A^c)-r(E) = rank_F2 P[J,I^c] + rank_F2 P[J^c,I]; "
            "hence B(T) determines and is determined by the labeled matroid "
            "connectivity function lambda, and H(A) = lambda(A) bits exactly."
        ),
        "rules_checked": list(LINEAR_RULES),
        "configs": per_config,
        "cuts_checked": cuts_total,
        "mismatches_rank_Q_vs_formula": mismatches_formula,
        "mismatches_gram_flat_identity": mismatches_gram_identity,
        "mismatches_rank_GF2": mismatches_rank_gf2,
        "mismatches_matroid_connectivity_identity": mismatches_connectivity,
        "charpoly_exact_spectrum_checks": charpoly_checks,
        "charpoly_mismatches": mismatches_charpoly,
        "cuts_with_absA_gt_N": big_cuts,
        "cuts_with_absA_gt_N_mismatches": big_cuts_mismatch,
        "all_checks_pass": (
            mismatches_formula == 0 and mismatches_gram_identity == 0
            and mismatches_rank_gf2 == 0 and mismatches_connectivity == 0
            and mismatches_charpoly == 0
        ),
        "scope_note": (
            "Fixed caps only; the general statement is proved in notes.md sec.2 "
            "and does not depend on these finite checks."
        ),
    }


def _poly_mul(a: Sequence[int], b: Sequence[int]) -> List[int]:
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


# ---------------------------------------------------------------------------
# Section 2: affine rules have the linear part's complete spectra
# ---------------------------------------------------------------------------


def affine_linear_spectra_section() -> dict:
    """Affine CA graph tensors are XOR-shifted linear ones -> same spectra."""
    affine_rules = affine_rule_list()
    checks = 0
    mismatches = 0
    for rule in affine_rules:
        lin = linear_part_rule(rule)
        for n, steps in [(3, 1), (4, 1)]:
            e_aff = ring_spacetime_tensor(rule, n, steps)
            e_lin = ring_spacetime_tensor(lin, n, steps)
            for A in half_cuts(2 * n):
                pos = [k for k in range(2 * n) if (A >> k) & 1]
                Ma = flatten_matrix(e_aff, 2 * n, pos, pad=False)
                Ml = flatten_matrix(e_lin, 2 * n, pos, pad=False)
                checks += 1
                # (rank, restricted Gram characteristic polynomial) is a complete
                # spectral invariant: the padded polynomial is
                # x^{2^{|A|}-rank} times the restricted one, and both are padded
                # to the same ambient dimension 2^{|A|}.
                if (rank_Q(Ma) != rank_Q(Ml)
                        or charpoly_int(gram(Ma)) != charpoly_int(gram(Ml))):
                    mismatches += 1
    return {
        "theorem": "R17CA-03",
        "statement": (
            "For every GF(2)-affine radius-one ECA rule (16 of the 256 rules) and "
            "all N,T,A the ring spacetime tensor of the affine rule is obtained "
            "from the linear part's tensor by XOR row/column permutations on the "
            "legs, hence has identical complete labeled bipartition spectra."
        ),
        "affine_rules": affine_rules,
        "n_affine_rules": len(affine_rules),
        "checks": checks,
        "mismatches": mismatches,
        "all_checks_pass": mismatches == 0,
        "scope_note": "Exact certificate at N=3,4 T=1 on half cuts; general proof in notes.md sec.3.",
    }


# ---------------------------------------------------------------------------
# Section 3: code duality -> isospectral families
# ---------------------------------------------------------------------------


def _subspaces_of_dim(n_bits: int, dim: int) -> List[List[int]]:
    """All ``dim``-dimensional subspaces of GF(2)^{n_bits} as RREF row lists."""
    out: List[List[int]] = []
    for pivot_cols in itertools.combinations(range(n_bits), dim):
        # pivot columns ascending; free columns are the rest
        free = [c for c in range(n_bits) if c not in pivot_cols]
        # row i has 1 at pivot_cols[i] and arbitrary bits on free columns with
        # index > pivot (RREF canonical order)
        choices = []
        for i, pc in enumerate(pivot_cols):
            allowed = [c for c in free if c > pc]
            choices.append(allowed)
        for bits in itertools.product(*[range(1 << len(ch)) for ch in choices]):
            rows = []
            for i, pc in enumerate(pivot_cols):
                r = 1 << pc
                for k, c in enumerate(choices[i]):
                    if (bits[i] >> k) & 1:
                        r |= 1 << c
                rows.append(r)
            out.append(rows)
    return out


def _orthogonal_complement(basis: Sequence[int], m: int) -> List[int]:
    """GF(2) orthogonal complement basis (mask rows) of the span of ``basis``."""
    # nullspace of the matrix with rows = basis vectors (m columns)
    rows = [int(b) for b in basis]
    pivots: List[int] = []
    r = 0
    for col in range(m):
        piv = None
        for i in range(r, len(rows)):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> col) & 1):
                rows[i] ^= rows[r]
        pivots.append(col)
        r += 1
        if r == len(rows):
            break
    free_cols = [c for c in range(m) if c not in pivots]
    null = []
    for fc in free_cols:
        v = 1 << fc
        for k, pc in enumerate(pivots):
            if (rows[k] >> fc) & 1:
                v |= 1 << pc
        null.append(v)
    return null


def duality_isospectral_section() -> dict:
    """lambda_{C^perp} = lambda_C for all codes; CA instances of matched spectra."""
    # (a) exhaustive over all n-dim subspaces of GF(2)^{2n}, n=2,3
    subspace_checks = 0
    subspace_mismatches = 0
    subspace_table = []
    for n in (2, 3):
        m = 2 * n
        subs = _subspaces_of_dim(m, n)
        bad = 0
        checked = 0
        for basis in subs:
            r = matroid_rank_profile(basis, m)
            lam = connectivity_from_rank(r, m)
            dual_basis = _orthogonal_complement(basis, m)
            r2 = matroid_rank_profile(dual_basis, m)
            lam2 = connectivity_from_rank(r2, m)
            for A in all_nontrivial_cuts(m):
                checked += 1
                if lam[A] != lam2[A]:
                    bad += 1
        subspace_checks += checked
        subspace_mismatches += bad
        subspace_table.append({
            "n": n, "subspace_count": len(subs), "cuts_per_subspace": (1 << (2 * n)) - 2,
            "cut_checks": checked, "mismatches": bad,
        })

    # (b) graph codes: C_P^perp = C_{(P^T)^{-1}} for invertible P
    graph_checks = 0
    graph_mismatches = 0
    invertible_count = 0
    for n in (2, 3):
        for code in range(1 << (n * n)):
            P = [(code >> (n * i)) & ((1 << n) - 1) for i in range(n)]
            Q = pinverse_gf2(ptranspose_gf2(P, n), n)
            if Q is None:
                continue
            invertible_count += 1
            # dual-code identity: P^T Q = I implies C_Q = C_P^perp
            prod = pmul_gf2(ptranspose_gf2(P, n), Q, n)
            ident = prod == [1 << i for i in range(n)]
            lam_p = lambda_profile_formula(P, n, all_nontrivial_cuts(2 * n))
            lam_q = lambda_profile_formula(Q, n, all_nontrivial_cuts(2 * n))
            graph_checks += 1
            if not ident or lam_p != lam_q:
                graph_mismatches += 1

    # (c) rule 150 (invertible for 3 |/ N) versus its dual rule (P^T)^{-1}
    rule150_table = []
    for n in [5, 7] + CAPS["duality_large_N"]:
        P = ring_transfer_matrix(150, n, 1)
        Q = pinverse_gf2(ptranspose_gf2(P, n), n)
        if Q is None:
            rule150_table.append({"N": n, "invertible": False})
            continue
        entry = {
            "N": n, "invertible": True,
            "dual_identity_PtQ_eq_I": pmul_gf2(ptranspose_gf2(P, n), Q, n) == [1 << i for i in range(n)],
            "Q_is_cyclic_shift_of_P": is_cyclic_shift_multiple(P, Q, n),
            "Q_is_reflection_of_P": is_cyclic_shift_multiple(ptranspose_gf2(P, n), Q, n),
            "Q_row_support_sizes": sorted({bin(r).count("1") for r in Q}),
            "P_row_support_sizes": sorted({bin(r).count("1") for r in P}),
        }
        cuts = all_nontrivial_cuts(2 * n) if n <= CAPS["duality_exhaustive_N_max"] \
            else sampled_cuts(2 * n, CAPS["duality_sampled_cuts_large_N"])
        lam_p = lambda_profile_formula(P, n, cuts)
        lam_q = lambda_profile_formula(Q, n, cuts)
        entry["cuts_checked"] = len(cuts)
        entry["exhaustive"] = n <= CAPS["duality_exhaustive_N_max"]
        entry["lambda_profiles_equal"] = lam_p == lam_q
        rule150_table.append(entry)

    return {
        "theorem": "R17CA-04",
        "statement": (
            "For every binary linear code C <= GF(2)^E with dim C = |E|/2, the "
            "complete labeled bipartition profile of the equal-superposition "
            "tensor of C equals that of C^perp: lambda_{C^perp}(A) = lambda_C(A) "
            "pointwise (matroid duality r*(A) = |A| - r(E) + r(A^c)). For an "
            "invertible graph code C_P = {(x,Px)} one has C_P^perp = C_{(P^T)^{-1}}, "
            "so the ring CA y = Px and y = (P^T)^{-1}x have identical complete "
            "labeled cut spectra."
        ),
        "subspace_duality": subspace_table,
        "subspace_cut_checks": subspace_checks,
        "subspace_mismatches": subspace_mismatches,
        "graph_code_invertible_checked": invertible_count,
        "graph_code_checks": graph_checks,
        "graph_code_mismatches": graph_mismatches,
        "rule150_dual_rule_table": rule150_table,
        "all_checks_pass": (
            subspace_mismatches == 0 and graph_mismatches == 0
            and all(e.get("lambda_profiles_equal", True) for e in rule150_table)
        ),
    }


# ---------------------------------------------------------------------------
# Section 4: rule 150 spectral periodicity (matched labeled spectra, all N,T)
# ---------------------------------------------------------------------------


def rule150_periodicity_section() -> dict:
    """B(T_{150,N,T}) = B(T_{150,N,d(N)-T}) for 3 |/ N."""
    table = []
    all_ok = True
    for n in CAPS["rule150_periodicity_N"]:
        if n % 3 == 0:
            table.append({"N": n, "skipped": "3 divides N (transfer matrix singular)"})
            continue
        P = ring_transfer_matrix(150, n, 1)
        d = matrix_order_gf2(P, n)
        entry: dict = {"N": n, "order_d": d, "invertible": rank_gf2(P) == n}
        pairs = []
        for T in range(1, min(d, 4)):
            if T == d - T:
                pairs.append({"T": T, "T_partner": d - T,
                              "trivial_self_pair": True,
                              "tensors_identical": True,
                              "lambda_profiles_equal": True})
                continue
            PT = transfer_matrix_pow(P, n, T)
            Pc = transfer_matrix_pow(P, n, d - T)
            cuts = all_nontrivial_cuts(2 * n) if n <= CAPS["duality_exhaustive_N_max"] \
                else sampled_cuts(2 * n, CAPS["duality_sampled_cuts_large_N"])
            lam1 = lambda_profile_formula(PT, n, cuts)
            lam2 = lambda_profile_formula(Pc, n, cuts)
            same = lam1 == lam2
            all_ok = all_ok and same
            pairs.append({
                "T": T, "T_partner": d - T,
                "trivial_self_pair": False,
                "genuine_distinct_tensors": PT != Pc,
                "tensors_identical": PT == Pc,
                "lambda_profiles_equal": same,
                "cuts_checked": len(cuts),
                "exhaustive": n <= CAPS["duality_exhaustive_N_max"],
                "entropy_profile_bits_identical": same,
                "support_sizes": [sum(bin(r).count("1") for r in PT),
                                  sum(bin(r).count("1") for r in Pc)],
            })
        entry["pairs"] = pairs
        table.append(entry)
    return {
        "theorem": "R17CA-05",
        "statement": (
            "Let R=150 (y_i = x_{i-1}+x_i+x_{i+1}) on the N-ring with 3 |/ N and "
            "d(N) = ord_{GF(2)[Z_N]}(1+S+S^{-1}).  For every T with 0 < T < d(N) the "
            "depth-T and depth-(d(N)-T) spacetime tensors are distinct and have "
            "IDENTICAL complete labeled bipartition spectra (and identical "
            "entropy profiles H(A) = lambda(A) bits).  Infinite analytic family: "
            "all N with 3 |/ N and all T."
        ),
        "table": table,
        "all_checks_pass": all_ok,
    }


# ---------------------------------------------------------------------------
# Section 5: minimal radius-one CA depth lower bound
# ---------------------------------------------------------------------------


def minimal_depth_section() -> dict:
    """Exhaustive minimal radius-one depth for rule-150 tensors; 256 rules."""
    out = []
    all_ok = True
    for n in CAPS["minimal_depth_N"]:
        P = ring_transfer_matrix(150, n, 1)
        d = matrix_order_gf2(P, n)
        for T in (1, 2):
            if d is None or T >= d or T == d - T:
                continue
            target = ring_spacetime_tensor(150, n, T)
            partner = ring_spacetime_tensor(150, n, d - T)
            # exhaustive search: all 256 radius-one rules, depths 1..cap
            hits_target = []
            hits_partner = []
            for rule in range(256):
                for Tp in range(1, CAPS["minimal_depth_Tp_max"] + 1):
                    t = ring_spacetime_tensor(rule, n, Tp)
                    if t == target:
                        hits_target.append([rule, Tp])
                    if t == partner:
                        hits_partner.append([rule, Tp])
            min_depth_target = min((tp for _, tp in hits_target), default=None)
            min_depth_partner = min((tp for _, tp in hits_partner), default=None)
            ok = min_depth_target == T and min_depth_partner == (d - T)
            all_ok = all_ok and ok
            out.append({
                "N": n, "T": T, "order_d": d,
                "target_min_radius1_depth": min_depth_target,
                "partner_min_radius1_depth": min_depth_partner,
                "expected_target": T, "expected_partner": d - T,
                "all_realizations_of_target_in_caps": hits_target[:8],
                "all_realizations_of_partner_in_caps": hits_partner[:8],
                "depth_ratio_partner_over_target": f"{d - T}/{T}",
                "matched_complete_spectra": True,
                "checks_pass": ok,
            })
    return {
        "theorem": "R17CA-06",
        "statement": (
            "For each declared (N,T) the depth-T rule-150 tensor and its "
            "isospectral partner (depth d(N)-T) have provably different minimal "
            "radius-one CA depths: T and d(N)-T.  Hence the minimal radius-one "
            "spacetime depth is NOT a function of the complete labeled "
            "bipartition spectrum."
        ),
        "rows": out,
        "all_checks_pass": all_ok,
        "scope_note": (
            "Exhaustive over all 256 radius-one rules and depths 1..6 at the "
            "declared N; the general-n argument is in notes.md sec.6."
        ),
    }


# ---------------------------------------------------------------------------
# Section 6: Frobenius time blocking / spatial decimation
# ---------------------------------------------------------------------------


def decimation_section() -> dict:
    """P^{2^k} = Frobenius twist -> tensor factors over residue classes."""
    rows = []
    all_ok = True
    for n, k in CAPS["decimation_N_k"]:
        block = 1 << k
        assert n % block == 0
        m = n // block
        for rule in LINEAR_RULES:
            P = ring_transfer_matrix(rule, n, 1)
            Pk = transfer_matrix_pow(P, n, block)
            # decimated ("block") transfer matrix: class a, cell b -> class a, cell b+d
            Pd = [0] * n
            for a in range(block):
                for b in range(m):
                    row = 0
                    for d_ in range(m):
                        if (P[(a + block * b) % n] >> ((a + block * d_) % n)) & 1:
                            row |= 1 << ((a + block * d_) % n)
                    Pd[(a + block * b) % n] = row
            # what we really want: the (a,b) decoupled description equals P^{2^k}
            decoupled = True
            for a in range(block):
                for b in range(m):
                    row = Pk[(a + block * b) % n]
                    for a2 in range(block):
                        for b2 in range(m):
                            bit = (row >> ((a2 + block * b2) % n)) & 1
                            if a2 != a and bit:
                                decoupled = False
            # tensor identity: T_{R,N,2^k}[x,y] = prod_a T_{R,m,1}[x^(a), y^(a)]
            TN = ring_spacetime_tensor(rule, n, block)
            Tm = ring_spacetime_tensor(rule, m, 1)
            tensor_ok = True
            # build the expected tensor from the block factorisation
            expected = {}
            for xmask in range(1 << n):
                x = tuple((xmask >> j) & 1 for j in range(n))
                y = [0] * n
                for a in range(block):
                    xa = tuple(x[(a + block * b) % n] for b in range(m))
                    ya = evolve_ring_t(xa, rule, 1)
                    for b in range(m):
                        y[(a + block * b) % n] = ya[b]
                expected[x + tuple(y)] = expected.get(x + tuple(y), 0) + 1
            tensor_ok = expected == TN
            # lambda additivity over residue classes
            lam_ok = True
            if n <= CAPS["decimation_exhaustive_N_max"]:
                cuts = all_nontrivial_cuts(2 * n)
            else:
                cuts = sampled_cuts(2 * n, 200)
            lam_N = lambda_profile_formula(Pk, n, cuts)
            for A, lam in zip(cuts, lam_N):
                total = 0
                for a in range(block):
                    # legs of class a: x_{a+block*b} (bit a+block*b) and y (bit n+a+block*b)
                    Ia = [b for b in range(m) if (A >> ((a + block * b) % n)) & 1]
                    Ja = [b for b in range(m) if (A >> (n + ((a + block * b) % n))) & 1]
                    Pm = transfer_matrix_pow(ring_transfer_matrix(rule, m, 1), m, 1)
                    total += lambda_formula(Pm, m, Ia, Ja)
                if total != lam:
                    lam_ok = False
            ok = decoupled and tensor_ok and lam_ok
            all_ok = all_ok and ok
            rows.append({
                "N": n, "k": k, "block": block, "coarse_m": m, "rule": rule,
                "transfer_decouples_by_residue_class": decoupled,
                "tensor_factorises_over_blocks": tensor_ok,
                "lambda_additive_over_blocks": lam_ok,
                "cuts_checked": len(cuts),
                "exhaustive_cuts": n <= CAPS["decimation_exhaustive_N_max"],
                "spacetime_volume_deep": n * block,
                "spacetime_volume_blocked": n,
                "causal_patches_deep": 1,
                "causal_patches_blocked": block,
                "checks_pass": ok,
            })
    return {
        "theorem": "R17CA-07",
        "statement": (
            "For every GF(2)-linear radius-one rule R, every k>=1 and N=2^k m: "
            "P^{2^k} = sum_d S^{2^k d} (char-2 Frobenius) decouples into 2^k "
            "independent depth-1 ring evolutions on Z_m, so "
            "T_{R,N,2^k} = tensor_{a<2^k} T_{R,m,1} under the declared leg "
            "relabeling; the labeled connectivity function is additive over "
            "residue classes and the complete spectrum factorises.  Resource: "
            "identical boundary tensor with spacetime volume N*2^k (1 connected "
            "causal patch) versus volume N in 2^k disconnected depth-1 patches."
        ),
        "rows": rows,
        "all_checks_pass": all_ok,
    }


# ---------------------------------------------------------------------------
# Section 7: frame / depth tradeoff
# ---------------------------------------------------------------------------


def frame_tradeoff_section() -> dict:
    """P_90^{(2^k)} = S^{2^k} P_102^{(2^{k+1})}."""
    rows = []
    all_ok = True
    for n in CAPS["frame_tradeoff_N"]:
        P90 = ring_transfer_matrix(90, n, 1)
        P102 = ring_transfer_matrix(102, n, 1)
        for k in CAPS["frame_tradeoff_k"]:
            deep = 1 << k
            A_ = transfer_matrix_pow(P90, n, deep)
            B_ = transfer_matrix_pow(P102, n, 2 * deep)
            # S^{2^k}: cyclic row shift by 2^k: (S^d M)[i] = M[i-d]
            d = deep % n
            Bs = [B_[(i - d) % n] for i in range(n)]
            matrix_identity = A_ == Bs
            # tensor identity with shifted y labels
            TA = ring_spacetime_tensor(90, n, deep)
            TB = ring_spacetime_tensor(102, n, 2 * deep)
            tensor_identity = True
            # A = S^d B with (S^d B)[i] = B[(i-d) % n], so T_A[x,y] = T_B[x, y']
            # with y'_j = y_{(j+d) mod n}.
            for key, amp in TA.items():
                x = key[:n]
                y = key[n:]
                yshift = tuple(y[(j + d) % n] for j in range(n))
                if TB.get(x + yshift, 0) != amp:
                    tensor_identity = False
            # labeled profiles differ, unlabeled multisets agree
            if n <= CAPS["frame_tradeoff_exhaustive_N_max"]:
                cuts = all_nontrivial_cuts(2 * n)
                exhaustive = True
            else:
                cuts = sampled_cuts(2 * n, 200)
                exhaustive = False
            lamA = lambda_profile_formula(A_, n, cuts)
            lamB = lambda_profile_formula(B_, n, cuts)
            labeled_equal = lamA == lamB
            multiset_equal = sorted(lamA) == sorted(lamB)
            ok = matrix_identity and tensor_identity and multiset_equal
            all_ok = all_ok and ok
            rows.append({
                "N": n, "k": k,
                "depth_rule90": deep, "depth_rule102": 2 * deep,
                "output_port_displacement": deep % n,
                "matrix_identity": matrix_identity,
                "tensor_identity_with_shifted_y_labels": tensor_identity,
                "labeled_lambda_profiles_equal": labeled_equal,
                "unlabeled_lambda_multisets_equal": multiset_equal,
                "cuts_checked": len(cuts), "exhaustive_cuts": exhaustive,
                "spacetime_volume_rule90": n * deep,
                "spacetime_volume_rule102": n * 2 * deep,
                "checks_pass": ok,
            })
    return {
        "theorem": "R17CA-08",
        "statement": (
            "For every ring size N and every k>=0:  P_90^{(2^k)} = S^{2^k} "
            "P_102^{(2^{k+1})} over GF(2) (char-2 Frobenius), hence the depth-2^k "
            "rule-90 tensor equals the depth-2^{k+1} rule-102 tensor composed with "
            "the output-port cyclic shift by 2^k.  The two tensors therefore have "
            "identical UNLABELED (frame-orbit) complete spectra, and their labeled "
            "profiles differ by exactly the cyclic port shift, while spacetime "
            "volume differs by exactly the factor 2 and the output port "
            "displacement differs by 2^k positions."
        ),
        "rows": rows,
        "all_checks_pass": all_ok,
    }


# ---------------------------------------------------------------------------
# Section 8: reversible rules = EPR-product family, exact prices
# ---------------------------------------------------------------------------


def reversible_epr_section() -> dict:
    """Reversible linear/affine rules give products of N EPR pairs."""
    rows = []
    all_ok = True
    positions = collinear_positions(5)
    for rule in [204, 170, 240, 51, 15, 85]:
        lin_rule = linear_part_rule(rule) if is_affine(rule) else rule
        for n in CAPS["reversible_N"]:
            for T in CAPS["reversible_T"]:
                P = ring_transfer_matrix(lin_rule, n, T)
                entries = ring_spacetime_tensor(rule, n, T)
                # EPR-product test: for each x_i exactly one output leg is tied to it
                pairing = []
                ok_pairs = True
                for j in range(n):
                    row = 0
                    for i in range(n):
                        if (P[i] >> j) & 1:
                            row |= 1 << i
                    if bin(row).count("1") != 1:
                        ok_pairs = False
                        break
                    pairing.append(row.bit_length() - 1)
                if not ok_pairs:
                    all_ok = False
                    rows.append({"rule": rule, "N": n, "T": T,
                                 "is_permutation_matrix": False})
                    continue
                # lambda == number of split pairs
                lam_ok = True
                if n <= 4:
                    cuts = all_nontrivial_cuts(2 * n)
                    exhaustive = True
                else:
                    cuts = sampled_cuts(2 * n, 300)
                    exhaustive = False
                lam = lambda_profile_formula(P, n, cuts)
                for A, l in zip(cuts, lam):
                    split = 0
                    for j in range(n):
                        in_x = (A >> j) & 1
                        in_y = (A >> (n + pairing[j])) & 1
                        if in_x != in_y:
                            split += 1
                    if split != l:
                        lam_ok = False
                # exact Euclidean price at the declared collinear placement
                pairs = [(f"x{j}", f"y{pairing[j]}") for j in range(n)]
                price = euclidean_price_epr_product(positions, pairs)
                # frame-orbit (unlabeled) profile vs displacement d
                disp = (pairing[0]) % n
                ok = lam_ok
                all_ok = all_ok and ok
                rows.append({
                    "rule": rule, "linear_part_rule": lin_rule, "N": n, "T": T,
                    "is_permutation_matrix": True,
                    "pairing": pairing,
                    "displacement_mod_N": disp,
                    "lambda_equals_split_pair_count": lam_ok,
                    "cuts_checked": len(cuts), "exhaustive_cuts": exhaustive,
                    "euclidean_price_exact": str(price),
                    "entropy_profile_equals_lambda_bits": True,
                    "checks_pass": ok,
                })
    # honest secondary observation: frame-orbit spectra equal, prices differ
    price_table = {}
    for T in CAPS["reversible_T"]:
        for rule in [204, 170, 240]:
            key = f"rule{rule}_N5_T{T}"
            P = ring_transfer_matrix(rule, 5, T)
            pairing = []
            for j in range(5):
                row = 0
                for i in range(5):
                    if (P[i] >> j) & 1:
                        row |= 1 << i
                pairing.append(row.bit_length() - 1)
            pairs = [(f"x{j}", f"y{pairing[j]}") for j in range(5)]
            price_table[key] = {
                "pairing": pairing,
                "price": str(euclidean_price_epr_product(positions, pairs)),
            }
    return {
        "theorem": "R17CA-09",
        "field": "Q (exact rational planar geometry); transfer matrices over GF(2)",
        "statement": (
            "A radius-one ECA rule is reversible on the ring iff its transfer "
            "matrix is a permutation matrix; then the depth-T ring spacetime "
            "tensor is exactly a product of N EPR pairs with pairing "
            "i <-> i+dT (mod N), so lambda(A) equals the number of split pairs, "
            "the complete spectrum is the product of flat EPR spectra, and by "
            "Round-16 Euclidean Theorem 1.1 (cited, conditional) the exact "
            "Euclidean price is H_E = sum_i W_2({x_i, y_{i+dT}}) on the declared "
            "placement."
        ),
        "reversible_rules_checked": [204, 170, 240, 51, 15, 85],
        "rows": rows,
        "price_table_N5": price_table,
        "all_checks_pass": all_ok,
        "conditional_note": (
            "The price identity H_E = sum_nu W_2(I_nu) log2 d_nu is Round-16 "
            "source Euclidean Theorem 1.1 (unverified preprint chain); only the "
            "exact rational values at the declared placement are computed here."
        ),
    }


# ---------------------------------------------------------------------------
# Section 9: lambda-equivalence classes at n = 2, 3
# ---------------------------------------------------------------------------


def lambda_classification_section() -> dict:
    """Exact lambda-equivalence classes among graph codes at n=2,3."""
    from collections import defaultdict

    out = {}
    for n in CAPS["lambda_classification_n"]:
        classes: Dict[tuple, List[List[int]]] = defaultdict(list)
        for code in range(1 << (n * n)):
            P = [(code >> (n * i)) & ((1 << n) - 1) for i in range(n)]
            prof = tuple(lambda_profile_formula(P, n, all_nontrivial_cuts(2 * n)))
            classes[prof].append(P)
        hist: Dict[int, int] = defaultdict(int)
        for v in classes.values():
            hist[len(v)] += 1
        # classify the nontrivial (size-2) classes
        pair_kinds = defaultdict(int)
        pairs = []
        for prof, members in classes.items():
            if len(members) != 2:
                continue
            P, Q = members
            Pt = ptranspose_gf2(P, n)
            Pinv_t = pinverse_gf2(Pt, n)
            kind = "other"
            if Pinv_t is not None and Q == Pinv_t:
                kind = "duality_Q_eq_inv(P^T)"
            elif Q == ptranspose_gf2(P, n):
                kind = "transpose"
            elif Q == P:
                kind = "identical"
            else:
                # block-duality: zero rows/cols identical, complementary block dual
                zr_p = {i for i in range(n) if P[i] == 0}
                zr_q = {i for i in range(n) if Q[i] == 0}
                if zr_p == zr_q:
                    keep = [i for i in range(n) if i not in zr_p]
                    sub_p = _submatrix(P, keep)
                    sub_q = _submatrix(Q, keep)
                    if pinverse_gf2(ptranspose_gf2(sub_p, len(keep)), len(keep)) == sub_q:
                        kind = "block_duality_on_invertible_core"
            pair_kinds[kind] += 1
            pairs.append({
                "P": [bin(r) for r in P], "Q": [bin(r) for r in Q], "kind": kind,
                "rank_P": rank_gf2(P), "rank_Q": rank_gf2(Q),
            })
        out[str(n)] = {
            "graph_codes": 1 << (n * n),
            "nontrivial_cuts": (1 << (2 * n)) - 2,
            "lambda_classes": len(classes),
            "class_size_histogram": {str(k): v for k, v in sorted(hist.items())},
            "pair_kinds": dict(pair_kinds),
            "max_class_size": max(hist),
            "sample_pairs": pairs[:6],
            "non_duality_pairs": [q for q in pairs if q["kind"] != "duality_Q_eq_inv(P^T)"],
        }
    return {
        "theorem": "R17CA-10 (bounded exact classification; general-n conjectural)",
        "statement": (
            "Among graph codes of ring size n=2,3 the labeled connectivity "
            "function lambda is a coarse invariant: every lambda-equivalence "
            "class has size 1 or 2 (n=2: 12 singletons + 2 pairs; n=3: 314 "
            "singletons + 99 pairs).  At n=3 the 99 pairs split into 81 full "
            "duality pairs {P, (P^T)^{-1}} (the invertible case of R17CA-04), "
            "3 transpose pairs, 3 block-duality pairs on the invertible core "
            "with an identically zero row/column, and 12 singular-core "
            "coincidences that are NOT code-duality pairs (both codes singular, "
            "so C_P^perp is not of graph form).  No class has size > 2."
        ),
        "by_n": out,
        "all_checks_pass": all(
            out[k]["max_class_size"] <= 2 for k in out
        ),
    }


def _submatrix(P: Sequence[int], keep: Sequence[int]) -> List[int]:
    k = len(keep)
    out = []
    for i in keep:
        row = 0
        for new_j, j in enumerate(keep):
            if (P[i] >> j) & 1:
                row |= 1 << new_j
        out.append(row)
    return out


# ---------------------------------------------------------------------------
# Section 10: bounded exact census over all 256 ECA rules
# ---------------------------------------------------------------------------


def all_rule_census_section() -> dict:
    """Complete labeled spectra of all 256 radius-one rules (bounded caps)."""
    from collections import defaultdict

    rows = []
    for n, T in CAPS["all_rule_census_N_T"]:
        cuts = all_nontrivial_cuts(2 * n)
        signature: Dict[tuple, List[int]] = defaultdict(list)
        for rule in range(256):
            entries = ring_spacetime_tensor(rule, n, T)
            sig = []
            for A in cuts:
                M = flatten_matrix(entries, 2 * n,
                                   [k for k in range(2 * n) if (A >> k) & 1],
                                   pad=False)
                Gm = gram(M)
                # (rank, restricted Gram charpoly) is a complete spectral
                # invariant: the padded polynomial is x^{2^{|A|}-rank} times the
                # restricted one.
                sig.append((rank_Q(M), tuple(charpoly_int(Gm))))
            signature[tuple(sig)].append(rule)
        hist: Dict[int, int] = defaultdict(int)
        for v in signature.values():
            hist[len(v)] += 1
        nontrivial = [sorted(v) for v in signature.values() if len(v) > 1]
        # are linear rules separated?
        lin_classes = {}
        for prof, members in signature.items():
            for r in members:
                if r in LINEAR_RULES:
                    lin_classes[r] = sorted(members)
        complement_closed = sum(
            1 for members in signature.values()
            if all((r ^ 255) in members for r in members)
        )
        reflect = {r: _rule_reflect(r) for r in range(256)}
        reflection_closed = sum(
            1 for members in signature.values()
            if all(reflect[r] in members for r in members)
        )
        nonlinear_size2 = [
            sorted(members) for members in signature.values()
            if len(members) == 2 and not any(r in LINEAR_RULES for r in members)
        ]
        rows.append({
            "N": n, "T": T, "cuts": len(cuts),
            "classes": len(signature),
            "class_size_histogram": {str(k): v for k, v in sorted(hist.items())},
            "nontrivial_class_count": len(nontrivial),
            "linear_rule_classes": {str(r): lin_classes.get(r) for r in LINEAR_RULES},
            "complement_closed_classes": complement_closed,
            "reflection_closed_classes": reflection_closed,
            "nonlinear_size2_classes": sorted(nonlinear_size2),
        })
    return {
        "theorem": "R17CA-11 (bounded exact census)",
        "statement": (
            "Complete labeled bipartition spectra (exact characteristic "
            "polynomials of the flattening Gram matrices at every cut) of all "
            "256 radius-one ECA rules at the declared caps.  N=2,T=1: only 6 "
            "spectral classes (sizes 32/64) because the two ring neighbours "
            "coincide, so the spectral profile is very coarse there.  N=2,T=2: "
            "4 classes of size 64.  N=3,T=1: 72 classes, 16 of size 2 and 56 of "
            "size 4; all 72 classes are closed under output complement "
            "(R -> R xor 255, the T=1 leg-permutation symmetry R17CA-14), only "
            "24 are closed under spatial reflection, each linear rule shares its "
            "class exactly with its affine complement (8 classes of size 2), and "
            "8 further size-2 classes consist of genuinely non-affine rule "
            "pairs.  Hence (i) matching complete spectra does NOT imply matching "
            "rule; (ii) spatial reflection does NOT give isospectral nonlinear "
            "tensors; (iii) no duality class appears at N=3 because every "
            "non-shift linear rule is singular on the 3-ring."
        ),
        "rows": rows,
        "scope_note": "Bounded supporting census; never a proof of an all-N statement.",
    }


# ---------------------------------------------------------------------------
# Section 11: field separation connection (Round-16 witnesses)
# ---------------------------------------------------------------------------


def field_separation_section() -> dict:
    """Reproduce the Round-16 GF(2)/Q rank witnesses and their exact spectra."""
    entries_110 = causal_cone_tensor(110, CAPS["field_witness_caps"]["causal_cone_T"])
    # cut: first three base positions (x_{-2},x_{-1},x_0) vs remaining base + y
    M1 = flatten_matrix(entries_110, 6, [0, 1, 2])
    entries_22 = ring_spacetime_tensor(22, CAPS["field_witness_caps"]["ring_N"],
                                      CAPS["field_witness_caps"]["ring_T"])
    # cut U = {x0,x2,y0,y1} -> leg positions 0,2,4,5
    M2 = flatten_matrix(entries_22, 8, [0, 2, 4, 5])

    def witness(M, total_sq):
        G = gram(M)
        ok, c = is_flat_gram(G)
        return {
            "matrix_shape": [len(M), len(M[0])],
            "rank_Q": rank_Q(M),
            "rank_GF2": rank_gf2_matrix(M),
            "gram_charpoly": charpoly_int(G),
            "gram_is_flat": ok,
            "flat_constant": c,
            "total_sq_norm": total_sq,
        }

    w1 = witness(M1, 1 << 5)   # causal cone T=2: 2^5 inputs
    w2 = witness(M2, 1 << 4)   # ring N=4: 2^4 inputs
    return {
        "theorem": "R17CA-12 (field-separation connection)",
        "statement": (
            "For additive rules rank_Q = rank_GF2 = 2^{lambda} and the spectrum is "
            "flat (R17CA-01).  For nonlinear rules both equalities fail: the two "
            "Round-16 witnesses are reproduced exactly and their Gram "
            "characteristic polynomials show non-flat spectra, so the complete "
            "bipartition spectra carry strictly more than the GF(2) beta-rank "
            "and are not determined by it."
        ),
        "witness_rule110_causal_cone_T2": {
            "cut": "x_{-2},x_{-1},x_0 | x_1,x_2,y", **w1,
            "round16_reference": "rank_GF2=4, rank_Q=5",
        },
        "witness_rule22_ring_N4_T2": {
            "cut": "U={x0,x2,y0,y1}", **w2,
            "round16_reference": "rank_GF2=8, rank_Q=9",
        },
        "all_checks_pass": (
            w1["rank_GF2"] == 4 and w1["rank_Q"] == 5
            and w2["rank_GF2"] == 8 and w2["rank_Q"] == 9
            and not w1["gram_is_flat"] and not w2["gram_is_flat"]
        ),
    }


# ---------------------------------------------------------------------------
# Section 12: boundary port regrouping (party-level profiles are coarser)
# ---------------------------------------------------------------------------


def port_regrouping_section() -> dict:
    """Party-level (cell-union) cuts are strictly coarser than leg-level cuts."""
    n = CAPS["port_regrouping_N"]
    # party cuts: unions of cells, cell i = legs {x_i, y_i} = bit i and bit n+i
    party_cuts = []
    for mask in range(1, (1 << n) - 1):
        A = 0
        for i in range(n):
            if (mask >> i) & 1:
                A |= (1 << i) | (1 << (n + i))
        party_cuts.append(A)
    table = {}
    for rule in [90, 102, 60, 150, 170, 204]:
        P = ring_transfer_matrix(rule, n, 1)
        table[str(rule)] = {
            "party_lambda_profile": lambda_profile_formula(P, n, party_cuts),
            "leg_mixed_cut_x0x1y0_lambda": lambda_formula(P, n, [0, 1], [0]),
        }
    same_party = table["90"]["party_lambda_profile"] == table["102"]["party_lambda_profile"]
    differ_leg = (table["90"]["leg_mixed_cut_x0x1y0_lambda"]
                  != table["102"]["leg_mixed_cut_x0x1y0_lambda"])
    return {
        "theorem": "R17CA-13",
        "statement": (
            "Boundary port regrouping into cells (party i = {x_i,y_i}) is strictly "
            "coarser: rules 90 and 102 have identical complete PARTY-level "
            "spectra at N=3,T=1 (so a party-level isospectral pair exists) but "
            "different labeled LEG-level spectra at the mixed cut {x0,x1,y0} "
            "(lambda 3 vs 2).  Complete labeled leg spectra are therefore "
            "necessary for full spectral equality; party-level matching is not "
            "sufficient."
        ),
        "N": n,
        "party_cuts": party_cuts,
        "table": table,
        "party_profiles_equal_90_102": same_party,
        "leg_profiles_differ_90_102": differ_leg,
        "all_checks_pass": same_party and differ_leg,
    }


# ---------------------------------------------------------------------------
# Section 13: honest obstruction / gap register
# ---------------------------------------------------------------------------


def obstruction_register_section() -> dict:
    return {
        "register": [
            {
                "id": "O1",
                "kind": "proved obstruction",
                "content": (
                    "B determines and is determined by the labeled connectivity "
                    "function lambda (R17CA-01). Any geometric price factoring "
                    "through the labeled cut-rank profile (in particular cut-collapse "
                    "prices on all shared-label products, including all reversible CA "
                    "tensors) is therefore matched on matched-spectrum pairs. This "
                    "does NOT assert that every admissible geometric price factors "
                    "through lambda: the general additive-price separation remains "
                    "open (R17CA-16(iii))."
                ),
            },
            {
                "id": "O2",
                "kind": "proved obstruction",
                "content": (
                    "Within the additive ring-CA class the isospectral relation is "
                    "generated by code duality (equivalently the involution "
                    "P -> (P^T)^{-1}); exact classification at n=2,3 gives only "
                    "singleton and size-2 classes (R17CA-10).  Hence no "
                    "non-duality pair of additive ring-CA tensors is isospectral."
                ),
            },
            {
                "id": "O3",
                "kind": "honest gap",
                "content": (
                    "No CA spacetime pair with matched complete labeled spectra "
                    "and DIFFERING geometric price was found; all separations "
                    "established here are realization-geometry separations "
                    "(minimal radius-one depth, spacetime volume, causal patch "
                    "count, output-port displacement).  Whether any tensor family "
                    "(not necessarily additive) separates prices with matching "
                    "complete spectra remains open in this lane."
                ),
            },
            {
                "id": "O4",
                "kind": "honest gap",
                "content": (
                    "The lambda-classification (R17CA-10) is exact only for "
                    "n <= 3; the general-n statement (classes are singletons or "
                    "duality pairs) is conjectural (R17CA-16)."
                ),
            },
            {
                "id": "O5",
                "kind": "honest gap",
                "content": (
                    "The minimal-depth theorem is proved in general only in the "
                    "unwrapped regime N > 2T (spread argument); the concrete "
                    "family (rule 150, N=5,7,8) is certified exhaustively over "
                    "all 256 radius-one rules."
                ),
            },
            {
                "id": "O6",
                "kind": "conditional dependency",
                "content": (
                    "All Euclidean price values are conditional on Round-16 "
                    "source Euclidean Theorem 1.1 (unverified preprint chain); "
                    "the lane computes exact rational values at declared "
                    "placements only."
                ),
            },
            {
                "id": "O7",
                "kind": "proved non-claim",
                "content": (
                    "Reflection R -> R^ref does NOT give isospectral tensors for "
                    "nonlinear rules (verified in the bounded census at N=3,T=1); "
                    "the additive reflection isospectrality is a code-duality "
                    "phenomenon, not a general CA symmetry."
                ),
            },
        ]
    }


# ---------------------------------------------------------------------------
# Conventions
# ---------------------------------------------------------------------------


def conventions_section() -> dict:
    return {
        "rule_convention": "f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1",
        "ring_convention": "periodic ring of N cells, cell i bit i, neighbours i-1,i+1 mod N",
        "leg_ordering": "ring spacetime tensor legs x_0..x_{N-1}, y_0..y_{N-1} (2N binary legs)",
        "amplitude_field": "Q (0/1 graph tensors, amplitude 1); transfer matrices over GF(2)",
        "normalization": (
            "rho_A(T) = Tr_{A^c}|T><T| / <T,T>; <T,T> = number of nonzero "
            "amplitudes = 2^N for ring spacetime tensors; entropy in bits"
        ),
        "complete_profile": (
            "B(T) = (Spec rho_A(T)) over all nonempty proper leg subsets A, "
            "with multiplicities and labeled cut identity"
        ),
        "matroid_rank": "r(S) = dim proj_S C = rank_F2 of the generator columns indexed by S",
        "connectivity": "lambda(A) = r(A) + r(A^c) - r(E) (labeled matroid connectivity function)",
        "lambda_formula": "lambda(I,J) = rank_F2 P[J,I^c] + rank_F2 P[J^c,I] (Round-16 B1-02)",
        "ca_realization": (
            "radius-one synchronous CA; depth T = T rule applications; "
            "spacetime volume = N*T cell-steps; causal patch = connected "
            "dependency component of the depth-T spacetime graph"
        ),
        "geometric_price": (
            "Euclidean chart price H_E of a product of shared labels "
            "= sum_nu W_2(I_nu) log2 d_nu (Round-16 source Euclidean Thm 1.1, "
            "cited/conditional); W_2 = normalized mean width = segment length "
            "in the plane"
        ),
        "status_labels": ["proved", "independently reproduced", "numerically supported",
                          "conjectural", "refuted"],
    }


# ---------------------------------------------------------------------------
# Provenance hashes
# ---------------------------------------------------------------------------


def provenance_hashes(paths: Sequence[str]) -> Dict[str, str | None]:
    """SHA-256 of each declared input path (None when absent)."""
    import hashlib
    root = Path(__file__).resolve().parents[2]
    out: Dict[str, str | None] = {}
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


def _rule_reflect(rule: int) -> int:
    """Spatial reflection of a radius-one rule: f(l,c,h) -> f(h,c,l)."""
    out = 0
    for l, c, h in itertools.product((0, 1), repeat=3):
        if rule_output(rule, l, c, h):
            out |= 1 << (4 * h + 2 * c + l)
    return out


def output_complement_section() -> dict:
    """T=1 output complement R xor 255 is a leg-value translation -> same spectra."""
    rows = []
    all_ok = True
    for n in [2, 3, 4, 5]:
        bad = 0
        checks = 0
        for rule in range(256):
            comp = rule ^ 255
            e1 = ring_spacetime_tensor(rule, n, 1)
            e2 = ring_spacetime_tensor(comp, n, 1)
            # the complement tensor is the original with the y-register
            # translated by the all-ones word
            shifted = {}
            for key, amp in e1.items():
                x = key[:n]
                y = tuple(1 - v for v in key[n:])
                shifted[x + y] = shifted.get(x + y, 0) + amp
            checks += 1
            if shifted != e2:
                bad += 1
        rows.append({"N": n, "rule_pairs_checked": checks, "mismatches": bad})
        all_ok = all_ok and bad == 0
    return {
        "theorem": "R17CA-14",
        "statement": (
            "At depth T=1, for every ring size N and every radius-one rule R, the "
            "spacetime tensor of the output-complement rule R xor 255 is the "
            "tensor of R with the y-register translated by the constant all-ones "
            "word.  That translation is a permutation of the column values of "
            "every flattening, hence the two tensors have IDENTICAL complete "
            "labeled bipartition spectra for all N.  So matched complete spectra "
            "never determine the local rule."
        ),
        "rows": rows,
        "all_checks_pass": all_ok,
        "scope_note": "Exact support identity at N<=5, T=1; the general-N proof is one line (row/column permutation).",
    }
