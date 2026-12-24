"""Self-contained exact-arithmetic audit core for the standalone cellular
spacetime manuscript ``manuscript_cellular_spacetime.md``.

Owned paths: ``experiments/round18_cellular_spacetime_paper_audit/**`` and
``tests/test_round18_cellular_spacetime_paper_audit.py``.  Sibling lanes and
root artifacts are never imported or edited; they are read only as committed
text/JSON/TSV by ``sections.py``.

Every object here is exact: Python ``int`` bit masks, GF(2) linear algebra,
integer Grams, ``fractions.Fraction``, exact finite partition refinement and
exact finite-group BFS.  No floats, RNG, clock, third-party or sibling import.
All computations are bounded and certify only their declared caps.
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Declared caps (also recorded in results.json)
# ---------------------------------------------------------------------------

CAPS = {
    "rule150_formula_n_max": 60,
    "rule150_extended_n_max": 120,
    "unit_census_n_max": 14,
    "unit_census_pairs_n_max": 12,
    "duality_all_matrices_n_max": 3,
    "duality_rule150_exhaustive_n": [5, 7],
    "gram_flat_n": 4,
    "hadamard_all_matrices_n_max": 3,
    "memory_rule150_n": [5, 7, 8, 10, 11, 13],
    "profile_exhaustive_W_max": 2,
    "profile_W3_sample_size": 2048,
    "threshold_W_max": 8,
    "symmetric_W_max": 5,
    "classa_W_max": 4,
    "word_metric_n": [5, 7, 8, 10, 11, 13],
    "order_recurrence_n_max": 44,
    "ball_family_h_max": 5,
    "ball_family_k_max": 12,
    "ball_unit_n_max": 60,
    "partitioned_closure_n": [4, 6, 8, 10],
    "box_dimension_subset": [[1, 1, 1], [2, 1, 2], [1, 2, 3], [2, 2, 2]],
    "defect_family_n": [8, 16, 20],
    "layout_conflict_n": [7, 11, 13, 17],
}


# ---------------------------------------------------------------------------
# GF(2) cyclic ring R_n = GF(2)[S] / (S^n + 1)
# ---------------------------------------------------------------------------


def full_mask(n: int) -> int:
    return (1 << n) - 1


def poly_mul(a: int, b: int, n: int) -> int:
    full = full_mask(n)
    a &= full
    b &= full
    res = 0
    x = a
    while x:
        lsb = x & -x
        s = lsb.bit_length() - 1
        rot = b if s == 0 else ((b << s) | (b >> (n - s))) & full
        res ^= rot
        x ^= lsb
    return res


def poly_pow(a: int, k: int, n: int) -> int:
    base = a & full_mask(n)
    res = 1 & full_mask(n)
    e = k
    while e:
        if e & 1:
            res = poly_mul(res, base, n)
        base = poly_mul(base, base, n)
        e >>= 1
    return res


def support(mask: int, n: int) -> List[int]:
    return [e for e in range(n) if (mask >> e) & 1]


def weight(mask: int, n: int) -> int:
    return len(support(mask, n))


def radius(mask: int, n: int) -> int:
    vals = [min(e, n - e) for e in support(mask, n)]
    return max(vals) if vals else 0


def shift(n: int) -> int:
    return 1 << 1


def shift_inv(n: int) -> int:
    return 1 << (n - 1)


def rule150(n: int) -> int:
    return 1 ^ (1 << 1) ^ (1 << (n - 1))


def decimate(mask: int, m: int, n: int) -> int:
    """phi_m(p)(i) = p(m^{-1} i mod n): support exponents scaled by m^{-1}."""
    inv = pow(m, -1, n)
    out = 0
    for e in support(mask, n):
        out |= 1 << ((e * inv) % n)
    return out


# --- GF(2)[S] univariate polynomial arithmetic (for unit tests) ------------


def _poly_deg(a: int) -> int:
    return a.bit_length() - 1


def _gf2_divmod(a: int, b: int) -> Tuple[int, int]:
    q = 0
    db = _poly_deg(b)
    while a and _poly_deg(a) >= db:
        s = _poly_deg(a) - db
        q ^= 1 << s
        a ^= b << s
    return q, a


def _gf2_gcd(a: int, b: int) -> int:
    while b:
        _, r = _gf2_divmod(a, b)
        a, b = b, r
    return a


def cyclic_modulus(n: int) -> int:
    """S^n + 1 as a GF(2)[S] polynomial bit mask."""
    return (1 << n) | 1


def ring_inverse(a: int, n: int) -> int:
    """Exact inverse of a unit in R_n via extended Euclid; raises if not a unit."""
    mod = cyclic_modulus(n)
    r0, r1 = mod, a & full_mask(n)
    s0, s1 = 0, 1
    while r1:
        q, r = _gf2_divmod(r0, r1)
        r0, r1 = r1, r
        # multiply q*s1 over GF(2)[S]
        qs1 = 0
        qq = q
        while qq:
            lsb = qq & -qq
            sh = lsb.bit_length() - 1
            qs1 ^= s1 << sh
            qq ^= lsb
        s0, s1 = s1, s0 ^ qs1
    if r0 != 1:
        raise ZeroDivisionError("element is not a unit in R_n")
    # s0 * a == 1 mod mod
    _, inv = _gf2_divmod(s0, mod)
    return inv & full_mask(n)


def is_unit(a: int, n: int) -> bool:
    return _gf2_gcd(a & full_mask(n), cyclic_modulus(n)) == 1


def ring_units(n: int) -> List[int]:
    return [a for a in range(1 << n) if is_unit(a, n)]


# ---------------------------------------------------------------------------
# GF(2) linear algebra
# ---------------------------------------------------------------------------


def rank_gf2(rows: Sequence[int]) -> int:
    """Exact rank of GF(2) row vectors encoded as bit masks."""
    basis: Dict[int, int] = {}
    for r in rows:
        x = r
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)


def mat_mul_gf2(A: Sequence[int], B: Sequence[int], n: int) -> List[int]:
    """Matrix product where rows are n-bit masks: (A B) row i = sum_{j in A_i} B_j."""
    out = []
    for r in A:
        acc = 0
        x = r & full_mask(n)
        while x:
            lsb = x & -x
            j = lsb.bit_length() - 1
            acc ^= B[j]
            x ^= lsb
        out.append(acc)
    return out


def identity_mat(n: int) -> List[int]:
    return [1 << i for i in range(n)]


def invert_mat_gf2(P: Sequence[int], n: int) -> List[int]:
    """Invert an n x n GF(2) matrix given by rows; raises if singular."""
    aug = [(P[i] & full_mask(n)) | (1 << (n + i)) for i in range(n)]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if (aug[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            raise ZeroDivisionError("singular matrix")
        aug[r], aug[piv] = aug[piv], aug[r]
        for i in range(n):
            if i != r and ((aug[i] >> c) & 1):
                aug[i] ^= aug[r]
        r += 1
    return [(aug[i] >> n) & full_mask(n) for i in range(n)]


def transpose_mat(P: Sequence[int], n: int) -> List[int]:
    rows = [0] * n
    for i in range(n):
        for j in range(n):
            if (P[i] >> j) & 1:
                rows[j] |= 1 << i
    return rows


def circulant_rows(mask: int, n: int) -> List[int]:
    """Rows of the circulant transfer matrix of mask (row i <-> output cell i)."""
    rows = []
    for i in range(n):
        row = 0
        for e in support(mask, n):
            # output_i = sum_e x_{i - e}? fix convention: row i has bit (i + e) mod n
            row |= 1 << ((i + e) % n)
        rows.append(row)
    return rows


def invertible_matrices(n: int) -> List[List[int]]:
    """All invertible n x n matrices over GF(2), deterministic lexicographic."""
    mats: List[List[int]] = []
    rows_pool = list(range(1 << n))
    def rec(cur: List[int]) -> None:
        if len(cur) == n:
            mats.append(list(cur))
            return
        for r in rows_pool:
            if rank_gf2(cur + [r]) == len(cur) + 1:
                rec(cur + [r])
    rec([])
    return mats


# ---------------------------------------------------------------------------
# Graph codes, cut rank lambda, flat Gram and Hadamard identity
# ---------------------------------------------------------------------------


def graph_projection_rank(P: Sequence[int], n: int, in_legs: int, out_legs: int) -> int:
    """dim proj_A(C_P) for A = in_legs | out_legs (bit legs of 2n).

    C_P = {(x, P x)}.  proj_A is the linear map x -> (x|in, (Px)|out); its rank
    is the GF(2) rank of the stacked rows: unit rows e_i for i in in_legs plus
    rows P_j for j in out_legs (rows are vectors over input bits x).
    """
    rows: List[int] = [1 << i for i in range(n) if (in_legs >> i) & 1]
    rows += [P[j] for j in range(n) if (out_legs >> j) & 1]
    return rank_gf2(rows)


def cut_lambda(P: Sequence[int], n: int, cut: int) -> int:
    """lambda_C(A) = r(A)+r(A^c)-dim C for C=C_P, dim C = n."""
    in_legs = cut & full_mask(n)
    out_legs = (cut >> n) & full_mask(n)
    comp_in = full_mask(n) ^ in_legs
    comp_out = full_mask(n) ^ out_legs
    rA = graph_projection_rank(P, n, in_legs, out_legs)
    rC = graph_projection_rank(P, n, comp_in, comp_out)
    return rA + rC - n


def code_membership_set(P: Sequence[int], n: int) -> set:
    """C_P = {(x,Px)} as a set of 2n-bit masks (legs 0..n-1 input, n..2n-1 output)."""
    C = set()
    for x in range(1 << n):
        y = 0
        for i in range(n):
            if bin(P[i] & x).count("1") & 1:
                y |= 1 << i
        C.add(x | (y << n))
    return C


def dual_code(C: set, N: int) -> set:
    """Orthogonal complement of a binary linear code C <= GF(2)^N as a set."""
    D = set()
    C_list = sorted(C)
    for v in range(1 << N):
        ok = True
        for c in C_list:
            if bin(v & c).count("1") & 1:
                ok = False
                break
        if ok:
            D.add(v)
    return D


def gram_flat_identity(P: Sequence[int], n: int, cut: int) -> Tuple[bool, int, int]:
    """Check the exact flat Gram identity for cut A (nonempty proper).

    Builds the flattening M_A(x_A, x_{A^c}) = 1_C on C_P, the integer Gram
    G = M M^T, and verifies: rank(G) = 2^lambda, G^2 = 2^{n-lambda} G,
    trace(G) = 2^n and that after dividing by <T,T>=2^n the only nonzero
    eigenvalue is 2^{-lambda} with multiplicity 2^lambda.
    Returns (ok, lambda, rank).
    """
    in_legs = cut & full_mask(n)
    out_legs = (cut >> n) & full_mask(n)
    A_bits = [i for i in range(n) if (in_legs >> i) & 1] + \
             [n + j for j in range(n) if (out_legs >> j) & 1]
    Ac_bits = [i for i in range(2 * n) if i not in set(A_bits)]
    la = cut_lambda(P, n, cut)
    # enumerate C as 2n-bit words
    rowsA: Dict[int, List[int]] = {}
    C = code_membership_set(P, n)
    for word in C:
        a = 0
        for pos, b in enumerate(A_bits):
            if (word >> b) & 1:
                a |= 1 << pos
        c = 0
        for pos, b in enumerate(Ac_bits):
            if (word >> b) & 1:
                c |= 1 << pos
        rowsA.setdefault(a, []).append(c)
    a_states = sorted(rowsA)
    c_states = sorted({c for v in rowsA.values() for c in v})
    col_idx = {c: j for j, c in enumerate(c_states)}
    M = [[0] * len(c_states) for _ in a_states]
    for ii, a in enumerate(a_states):
        for c in rowsA[a]:
            M[ii][col_idx[c]] = 1
    # G = M M^T
    r = len(a_states)
    G = [[0] * r for _ in range(r)]
    for i in range(r):
        Mi = M[i]
        for j in range(r):
            Mj = M[j]
            G[i][j] = sum(Mi[k] * Mj[k] for k in range(len(c_states)))
    # rank over Q by exact elimination with Fractions
    def qrank(mat: List[List[int]]) -> int:
        A = [[Fraction(x) for x in row] for row in mat]
        m, ncol = len(A), len(A[0]) if A else 0
        rank = 0
        for c in range(ncol):
            piv = None
            for i in range(rank, m):
                if A[i][c] != 0:
                    piv = i
                    break
            if piv is None:
                continue
            A[rank], A[piv] = A[piv], A[rank]
            pv = A[rank][c]
            A[rank] = [x / pv for x in A[rank]]
            for i in range(m):
                if i != rank and A[i][c] != 0:
                    f = A[i][c]
                    A[i] = [A[i][k] - f * A[rank][k] for k in range(ncol)]
            rank += 1
        return rank
    rk = qrank(G)
    lam = la
    c = 1 << (n - lam)
    # G^2 == c G
    ok_sq = True
    for i in range(r):
        for j in range(r):
            v = sum(G[i][k] * G[k][j] for k in range(r))
            if v != c * G[i][j]:
                ok_sq = False
                break
        if not ok_sq:
            break
    tr = sum(G[i][i] for i in range(r))
    ok = ok_sq and rk == (1 << lam) and tr == (1 << n)
    return ok, la, rk


def hadamard_unitary_check(P: Sequence[int], n: int) -> bool:
    """Exact unnormalized-Hadamard identity: H^{tensor 2n} T_P = 2^n T_{(P^T)^{-1}}.

    T_P = sum_x |x>|Px> has 0/1 coefficients.  For (u,v) in (F_2^n)^2 the
    coefficient of H^{tensor 2n} T_P is sum_x (-1)^{u.x + v.Px}, which must
    equal 2^n when u = P^T v (i.e. v = (P^T)^{-1} u) and 0 otherwise.
    After normalization H_norm^{tensor 2n}(2^{-n/2} T_P) = 2^{-n/2} T_{(P^T)^{-1}}
    and both maps are unitaries (Hadamard orthogonality), so this exact integer
    check certifies the normalized identity up to the explicit 2^{-n} factors.
    """
    PT = transpose_mat(P, n)
    for u in range(1 << n):
        for v in range(1 << n):
            acc = 0
            for x in range(1 << n):
                y = 0
                for i in range(n):
                    if bin(P[i] & x).count("1") & 1:
                        y |= 1 << i
                par = (bin(u & x).count("1") + bin(v & y).count("1")) & 1
                acc += -1 if par else 1
            # H^{tensor 2n} T_P has coefficient 2^n at (u,v) with u = P^T v
            # and 0 elsewhere; support of T_{(P^T)^{-1}} is {(u,(P^T)^{-1}u)}.
            target = (1 << n) if u == PinvT_mul_vec(PT, v, n) else 0
            if acc != target:
                return False
    return True


def PinvT_mul_vec(M: Sequence[int], v: int, n: int) -> int:
    out = 0
    for i in range(n):
        if bin(M[i] & v).count("1") & 1:
            out |= 1 << i
    return out


# ---------------------------------------------------------------------------
# Local rules, Myhill-Nerode streaming transducers, suffix profiles
# ---------------------------------------------------------------------------


def tt_of(W: int, fn) -> Tuple[int, ...]:
    m = W + 1
    out = []
    for idx in range(1 << m):
        args = [(idx >> (m - 1 - j)) & 1 for j in range(m)]
        out.append(fn(*args) & 1)
    return tuple(out)


def tt_eval(W: int, tt: Sequence[int], z: Sequence[int]) -> int:
    idx = 0
    for j in range(W + 1):
        idx = (idx << 1) | (z[j] & 1)
    return tt[idx]


def dependency_offsets(a: int, W: int, tt: Sequence[int]) -> List[int]:
    m = W + 1
    D = []
    for j in range(m):
        genuine = False
        for idx in range(1 << m):
            args = [(idx >> (m - 1 - k)) & 1 for k in range(m)]
            a0 = list(args); a0[j] = 0
            a1 = list(args); a1[j] = 1
            if tt_eval(W, tt, a0) != tt_eval(W, tt, a1):
                genuine = True
                break
        if genuine:
            D.append(a + j)
    return D


def mealy_q(a: int, b: int, tt: Sequence[int], d: int) -> int:
    """Exact Myhill-Nerode class count of the canonical sliding-window machine.

    Model T4: rule y_i = f(x_{i+a},...,x_{i+b}), W=b-a, delay d>=max(0,b).
    State space {0,1}^L with L=d-a, state w = length-L past window oldest-first,
    transition append fresh bit v, output f(seq[0..W]) where
    seq = bits(w) + [v].
    """
    W = b - a
    L = d - a
    if L < 0:
        raise ValueError("invalid delay")
    S = 1 << L
    mask = S - 1
    trans0 = [0] * S
    trans1 = [0] * S
    out0 = [0] * S
    out1 = [0] * S
    for w in range(S):
        for v in (0, 1):
            nxt = ((w << 1) | v) & mask if L > 0 else 0
            if L == 0:
                bits = [v]
            else:
                bits = [((w >> (L - 1 - j)) & 1) for j in range(L)] + [v]
            z = bits[: W + 1]
            val = tt_eval(W, tt, z)
            if v == 0:
                trans0[w] = nxt
                out0[w] = val
            else:
                trans1[w] = nxt
                out1[w] = val
    mapping: Dict[tuple, int] = {}
    colors = []
    for w in range(S):
        key = (out0[w], out1[w])
        if key not in mapping:
            mapping[key] = len(mapping)
        colors.append(mapping[key])
    while True:
        mapping = {}
        new = []
        for w in range(S):
            key = (colors[w], colors[trans0[w]], colors[trans1[w]])
            if key not in mapping:
                mapping[key] = len(mapping)
            new.append(mapping[key])
        if new == colors:
            break
        colors = new
    return len(set(colors))


def profile_q(a: int, b: int, tt: Sequence[int]) -> int:
    """Exact number of distinct suffix-profile signatures (Theorem 4.2)."""
    W = b - a
    d0 = max(0, b)
    L = d0 - a
    S = 1 << L
    sigs = set()
    for w in range(S):
        bits = [((w >> (L - 1 - j)) & 1) for j in range(L)] if L > 0 else []
        sig: List[tuple] = []
        # in-state window outputs for s = 0 .. L-1-W
        for s in range(0, L - W):
            sig.append(("b", s, tt_eval(W, tt, bits[s:s + W + 1])))
        # cofactor profiles on suffixes of length r = min(W,L) .. 1
        for r in range(min(W, L), 0, -1):
            alpha = bits[L - r:]
            prof = []
            for uidx in range(1 << (W + 1 - r)):
                u = [((uidx >> (W - r - j)) & 1) for j in range(W + 1 - r)]
                prof.append(tt_eval(W, tt, alpha + u))
            sig.append(("p", r, tuple(prof)))
        sigs.add(tuple(sig))
    return len(sigs)


def reduced_rule(a: int, b: int, tt: Sequence[int]):
    """Reduce rule (a,b,tt) to its minimal dependency hull.

    Returns None for constant rules (empty dependency set), else (a', b', tt')
    with a'=min D, b'=max D and tt' on [a', b'] obtained by fixing all
    non-dependency arguments to 0.  q_min is rule-intrinsic and uses [min D,max D].
    """
    W = b - a
    D = dependency_offsets(a, W, tt)
    if not D:
        return None
    a2, b2 = min(D), max(D)
    W2 = b2 - a2
    pos_orig = [o - a for o in D]
    pos_new = [o - a2 for o in D]

    def fn(*z):
        full = [0] * (W + 1)
        for j in range(len(D)):
            full[pos_orig[j]] = z[pos_new[j]] & 1
        return tt_eval(W, tt, full)
    return a2, b2, tt_of(W2, fn)


def eca_tt(rule: int) -> Tuple[int, ...]:
    """ECA truth table on offsets [-1,1]: index 4*z_left + 2*z_center + z_right."""
    return tuple((rule >> idx) & 1 for idx in range(8))


# ---------------------------------------------------------------------------
# Threshold / symmetric / class-A families
# ---------------------------------------------------------------------------


def binom(n: int, k: int) -> int:
    if k < 0 or k > n or n < 0:
        return 0
    num = 1
    for i in range(k):
        num = num * (n - i) // (i + 1)
    return num


def threshold_tt(W: int, theta: int) -> Tuple[int, ...]:
    return tt_of(W, lambda *z: 1 if sum(z) >= theta else 0)


def threshold_formula(W: int, theta: int) -> int:
    return binom(W, theta - 2) + binom(W, theta - 1) + binom(W, theta)


def symmetric_tt(W: int, weights: Sequence[int]) -> Tuple[int, ...]:
    return tt_of(W, lambda *z: weights[sum(z)] & 1)


def classa_single_point_tt(W: int, pattern_ones: int) -> Tuple[int, ...]:
    """f(z) = z_W xor [z_0..z_{W-1} == pattern]; pattern bit j is bit j of pattern_ones
    with z_0 the least significant? Use explicit pattern list to avoid ambiguity."""
    pat = [(pattern_ones >> (W - 1 - j)) & 1 for j in range(W)]
    def fn(*z):
        z = list(z)
        return z[W] ^ (1 if z[:W] == pat else 0)
    return tt_of(W, fn)


def fib(n: int) -> int:
    a, b = 1, 1
    if n <= 2:
        return 1
    for _ in range(3, n + 1):
        a, b = b, a + b
    return b


# ---------------------------------------------------------------------------
# Word metric / composition in the radius-one semigroup G_n = <S, P_n>
# ---------------------------------------------------------------------------


def poly_order(a: int, n: int, cap: int = 100000) -> int:
    x = a & full_mask(n)
    cur = x
    k = 1
    while cur != 1 and k < cap:
        cur = poly_mul(cur, x, n)
        k += 1
    if cur != 1:
        raise ValueError("order exceeded cap")
    return k


def bfs_word_metric(n: int) -> Dict[int, int]:
    """Shortlex distance from 1 in G_n generated by {S, S^{-1}, P_n}, all radii 1."""
    gens = [shift(n), shift_inv(n), rule150(n)]
    dist = {1: 0}
    dq = deque([1])
    while dq:
        x = dq.popleft()
        dx = dist[x]
        for g in gens:
            y = poly_mul(x, g, n)
            if y not in dist:
                dist[y] = dx + 1
                dq.append(y)
    return dist


# ---------------------------------------------------------------------------
# Partitioned 2-block layer closure
# ---------------------------------------------------------------------------


def two_block_generators(n: int) -> List[List[int]]:
    """Translation-invariant 2-block layers on even ring n (offsets 0 and 1).

    Each block applies the same invertible 2x2 GF(2) matrix to (x_{2i}, x_{2i+1})
    (offset 0) or (x_{2i-1}, x_{2i}) (offset 1).  Returns n x n row matrices,
    deduplicated deterministically.
    """
    assert n % 2 == 0
    mats2 = invertible_matrices(2)
    gens: List[Tuple[int, ...]] = []
    seen = set()
    for offset in (0, 1):
        for M in mats2:
            rows = [0] * n
            if offset == 0:
                for i in range(0, n, 2):
                    rows[i] = (M[0] & 1) << i | ((M[0] >> 1) & 1) << (i + 1)
                    rows[i + 1] = (M[1] & 1) << i | ((M[1] >> 1) & 1) << (i + 1)
            else:
                for i in range(0, n, 2):
                    a = (i - 1) % n
                    b = i
                    ia = (M[0] & 1) << a | ((M[0] >> 1) & 1) << b
                    ib = (M[1] & 1) << a | ((M[1] >> 1) & 1) << b
                    rows[a] ^= ia
                    rows[b] ^= ib
            key = tuple(rows)
            if key not in seen:
                seen.add(key)
                gens.append(key)
    return [list(g) for g in gens]


def closure_with_members(n: int):
    """Closure of translation-invariant 2-block layers on even ring n.

    Returns (size, generators, element_set) as exact GF(2) matrices.
    """
    gens = two_block_generators(n)
    ident = tuple(identity_mat(n))
    seen = {ident}
    dq = deque([ident])
    while dq:
        A = dq.popleft()
        for g in gens:
            B = tuple(mat_mul_gf2(list(A), g, n))
            if B not in seen:
                seen.add(B)
                dq.append(B)
    return len(seen), gens, seen


def closure_size_and_members(n: int) -> Tuple[int, List[List[int]]]:
    size, gens, _ = closure_with_members(n)
    return size, gens


# ---------------------------------------------------------------------------
# Higher-dimensional boxes: product masks and Omega_min
# ---------------------------------------------------------------------------


def box_layer_volume(u: Sequence[int]) -> int:
    v = 1
    for x in u:
        v *= 2 * x + 1
    return v


def omega_box_layer(rho: Sequence[int], N: int) -> int:
    return N * box_layer_volume(rho)


def omega_axis_min(rho: Sequence[int], N: int) -> int:
    k = sum(1 for x in rho if x >= 1)
    return N * (2 * sum(rho) + k)


def box_strict_inequality(rho: Sequence[int]) -> bool:
    d = len(rho)
    if d < 2 or any(x < 1 for x in rho):
        return True
    lhs = box_layer_volume(rho)
    rhs = 2 * sum(rho) + d
    return lhs > rhs and lhs >= 1 + 2 * sum(rho) + 2 * d * (d - 1)


# ---------------------------------------------------------------------------
# Small exact helper: 2D torus ring masks (for product-mask checks)
# ---------------------------------------------------------------------------


def ring2_mul(a: int, b: int, n1: int, n2: int) -> int:
    out = 0
    for e1 in range(n1):
        for e2 in range(n2):
            if (a >> (e1 * n2 + e2)) & 1:
                for f1 in range(n1):
                    for f2 in range(n2):
                        if (b >> (f1 * n2 + f2)) & 1:
                            out ^= 1 << (((e1 + f1) % n1) * n2 + ((e2 + f2) % n2))
    return out


def product_mask(mask1: int, n1: int, mask2: int, n2: int) -> int:
    out = 0
    for e1 in support(mask1, n1):
        for e2 in support(mask2, n2):
            out |= 1 << (e1 * n2 + e2)
    return out
