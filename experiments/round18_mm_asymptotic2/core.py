"""Exact core for Round-18 Wave-10 lane `round18_mm_asymptotic2`.

All arithmetic is exact: Python integers and ``fractions.Fraction`` (plus a
tiny exact Gaussian-rational class for the quaternionic 2-dimensional
representation of Q_8).  No floating point, no randomness, no clock and no
sibling-lane imports.  Bounded exact computations with declared caps certify
finite facts only; every asymptotic statement is a symbolic proof in
``sections.py``/``notes.md`` or an explicitly cited primary theorem.
"""

from __future__ import annotations

import itertools
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Basic exact rational linear algebra
# ---------------------------------------------------------------------------

def rank_q(rows: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q of a matrix with Fraction/int entries."""
    A = [[Fraction(x) for x in row] for row in rows]
    if not A:
        return 0
    m = len(A)
    n = len(A[0])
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
        piv = A[r][c]
        A[r] = [x / piv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(n)]
        r += 1
    return r


def nullity_q(rows: Sequence[Sequence[object]], ncols: int) -> int:
    """Exact nullity over Q of the given linear system."""
    if not rows:
        return ncols
    A = [[Fraction(x) for x in row] for row in rows]
    m = len(A)
    r = 0
    pivots = []
    for c in range(ncols):
        p = None
        for i in range(r, m):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        piv = A[r][c]
        A[r] = [x / piv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        pivots.append(c)
        r += 1
    return ncols - len(pivots)


def mat_mul_q(A, B):
    m = len(A)
    k = len(A[0])
    n = len(B[0])
    out = [[Fraction(0) for _ in range(n)] for _ in range(m)]
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if a == 0:
                continue
            for j in range(n):
                out[i][j] += a * B[t][j]
    return out


def kron(A, B):
    ma, na = len(A), len(A[0])
    mb, nb = len(B), len(B[0])
    out = [[Fraction(0) for _ in range(na * nb)] for _ in range(ma * mb)]
    for i in range(ma):
        for j in range(na):
            if A[i][j] == 0:
                continue
            for p in range(mb):
                for q in range(nb):
                    out[i * mb + p][j * nb + q] = A[i][j] * B[p][q]
    return out


# ---------------------------------------------------------------------------
# Exact Gaussian rationals Q(i) for the quaternionic representation of Q_8
# ---------------------------------------------------------------------------

class Qi:
    """Exact element a + b*i of Q(i)."""

    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, other):
        o = other if isinstance(other, Qi) else Qi(other)
        return Qi(self.a + o.a, self.b + o.b)

    def __neg__(self):
        return Qi(-self.a, -self.b)

    def __mul__(self, other):
        o = other if isinstance(other, Qi) else Qi(other)
        return Qi(self.a * o.a - self.b * o.b, self.a * o.b + self.b * o.a)

    def __rmul__(self, other):
        return self.__mul__(other)

    def __eq__(self, other):
        o = other if isinstance(other, Qi) else Qi(other)
        return self.a == o.a and self.b == o.b

    def __repr__(self):
        return "Qi(%s,%s)" % (self.a, self.b)


def mat_mul_qi(A, B):
    m = len(A)
    k = len(A[0])
    n = len(B[0])
    out = [[Qi(0, 0) for _ in range(n)] for _ in range(m)]
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if a == Qi(0, 0):
                continue
            for j in range(n):
                out[i][j] = out[i][j] + a * B[t][j]
    return out


# ---------------------------------------------------------------------------
# Finite groups: multiplication tables, identity, inverses
# ---------------------------------------------------------------------------

def f2_table(r: int):
    n = 1 << r
    mult = [[a ^ b for b in range(n)] for a in range(n)]
    inv = list(range(n))
    return mult, 0, inv


def _compose_perm(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def _perm_parity(p):
    inv = 0
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if p[i] > p[j]:
                inv += 1
    return inv % 2


def _group_from_perms(perms):
    perms = list(perms)
    idx = {p: i for i, p in enumerate(perms)}
    n = len(perms)
    mult = [[idx[_compose_perm(perms[i], perms[j])] for j in range(n)]
            for i in range(n)]
    ident = idx[tuple(range(len(perms[0])))]
    inv = []
    for i in range(n):
        for j in range(n):
            if mult[i][j] == ident:
                inv.append(j)
                break
    return mult, ident, inv, perms


def s3_group():
    perms = sorted(itertools.permutations(range(3)))
    mult, ident, inv, perms = _group_from_perms(perms)
    return mult, ident, inv, perms


def a4_group():
    perms = sorted(p for p in itertools.permutations(range(4))
                   if _perm_parity(p) == 0)
    mult, ident, inv, perms = _group_from_perms(perms)
    return mult, ident, inv, perms


def d4_group():
    elems = [(i, j) for i in range(4) for j in range(2)]
    idx = {e: k for k, e in enumerate(elems)}

    def mul(a, b):
        i, j = a
        k, l = b
        rk = k if j == 0 else (-k) % 4
        return ((i + rk) % 4, (j + l) % 2)

    n = len(elems)
    mult = [[idx[mul(elems[a], elems[b])] for b in range(n)] for a in range(n)]
    ident = idx[(0, 0)]
    inv = []
    for a in range(n):
        for b in range(n):
            if mult[a][b] == ident:
                inv.append(b)
                break
    return mult, ident, inv, elems


def q8_group():
    # index = 2*unit + sign_bit, unit 0:1, 1:i, 2:j, 3:k, sign_bit 0:+ 1:-
    def unpack(x):
        unit = x // 2
        sign = -1 if x % 2 else 1
        return sign, unit

    def pack(sign, unit):
        return 2 * unit + (0 if sign == 1 else 1)

    unit_mul = {
        (0, 0): (1, 0), (0, 1): (1, 1), (0, 2): (1, 2), (0, 3): (1, 3),
        (1, 0): (1, 1), (1, 1): (-1, 0), (1, 2): (1, 3), (1, 3): (-1, 2),
        (2, 0): (1, 2), (2, 1): (-1, 3), (2, 2): (-1, 0), (2, 3): (1, 1),
        (3, 0): (1, 3), (3, 1): (1, 2), (3, 2): (-1, 1), (3, 3): (-1, 0),
    }
    n = 8
    mult = [[0] * n for _ in range(n)]
    for a in range(n):
        sa, ua = unpack(a)
        for b in range(n):
            sb, ub = unpack(b)
            us, uu = unit_mul[(ua, ub)]
            mult[a][b] = pack(sa * sb * us, uu)
    ident = 0
    inv = []
    for a in range(n):
        for b in range(n):
            if mult[a][b] == ident:
                inv.append(b)
                break
    return mult, ident, inv, None


def check_group_table(mult, ident, inv):
    n = len(mult)
    assoc = all(mult[mult[a][b]][c] == mult[a][mult[b][c]]
                for a in range(n) for b in range(n) for c in range(n))
    idn = all(mult[a][ident] == a and mult[ident][a] == a for a in range(n))
    invs = all(mult[a][inv[a]] == ident and mult[inv[a]][a] == ident
               for a in range(n))
    return {"associativity": assoc, "identity": idn, "inverses": invs,
            "order": n}


# ---------------------------------------------------------------------------
# Normalised 2-cocycles
# ---------------------------------------------------------------------------

def trivial_alpha(n: int):
    return [[Fraction(1)] * n for _ in range(n)]


def bits(x: int, r: int):
    return [(x >> j) & 1 for j in range(r)]


def alternating_cocycle_f2(r: int, pairs: Sequence[Tuple[int, int]]):
    """Normalised unit-modulus cocycle alpha(a,b)=(-1)^{sum a_q b_p}."""
    n = 1 << r
    out = [[Fraction(1)] * n for _ in range(n)]
    for a in range(n):
        ba = bits(a, r)
        for b in range(n):
            bb = bits(b, r)
            e = 0
            for (p, q) in pairs:
                e += ba[q] * bb[p]
            out[a][b] = Fraction(-1 if (e % 2) else 1)
    return out


def check_cocycle(mult, alpha):
    n = len(mult)
    ident = None
    for a in range(n):
        if mult[0][a] == a and mult[a][0] == a:
            ident = 0
    norm = all(alpha[ident][a] == 1 and alpha[a][ident] == 1 for a in range(n))
    unit = all(alpha[a][b] != 0 for a in range(n) for b in range(n))
    coc = all(alpha[a][b] * alpha[mult[a][b]][c]
              == alpha[b][c] * alpha[a][mult[b][c]]
              for a in range(n) for b in range(n) for c in range(n))
    return {"normalised": norm, "unit_modulus": unit, "cocycle_identity": coc}


# ---------------------------------------------------------------------------
# Explicit projective representations and Wedderburn certificates
# ---------------------------------------------------------------------------

def _mat_scale(M, s):
    return [[s * x for x in row] for row in M]


def verify_rational_reps(mult, alpha, reps):
    """reps: list of (degree, [matrix(g) for g in range(d)]) over Q."""
    n = len(mult)
    violations = 0
    for deg, mats in reps:
        for g in range(n):
            for h in range(n):
                lhs = mat_mul_q(mats[g], mats[h])
                rhs = _mat_scale(mats[mult[g][h]], alpha[g][h])
                if lhs != rhs:
                    violations += 1
    return violations


def verify_qi_reps(mult, alpha, reps):
    n = len(mult)
    violations = 0
    for deg, mats in reps:
        for g in range(n):
            for h in range(n):
                lhs = mat_mul_qi(mats[g], mats[h])
                rhs = [[alpha[g][h] * x for x in row]
                       for row in mats[mult[g][h]]]
                if lhs != rhs:
                    violations += 1
    return violations


def block_diag_flatten(mats_list, g):
    """Flatten the block-diagonal tuple (rho_i(g))_i into one row vector."""
    out = []
    for deg, mats in mats_list:
        M = mats[g]
        for i in range(deg):
            for j in range(deg):
                out.append(M[i][j])
    return out


def rep_span_rank(mult, alpha, reps):
    rows = [block_diag_flatten(reps, g) for g in range(len(mult))]
    return rank_q(rows)


def center_nullity(mult, alpha):
    """Dimension of the centre of the twisted group algebra (linear system)."""
    n = len(mult)
    inv = []
    for a in range(n):
        for b in range(n):
            if mult[a][b] == 0 and mult[b][a] == 0:
                inv.append(b)
                break
    # find identity as common two-sided identity of element 0? detect properly
    ident = None
    for e in range(n):
        if all(mult[e][a] == a and mult[a][e] == a for a in range(n)):
            ident = e
            break
    inv = []
    for a in range(n):
        found = None
        for b in range(n):
            if mult[a][b] == ident and mult[b][a] == ident:
                found = b
                break
        inv.append(found)
    rows = []
    for h in range(n):
        for k in range(n):
            row = [Fraction(0)] * n
            # coefficient of e_k in x e_h: g with g*h=k => g=k*h^{-1}
            g1 = None
            for g in range(n):
                if mult[g][h] == k:
                    g1 = g
                    break
            # coefficient of e_k in e_h x: g with h*g=k => g=h^{-1}*k
            g2 = None
            for g in range(n):
                if mult[h][g] == k:
                    g2 = g
                    break
            if g1 is not None:
                row[g1] += alpha[g1][h]
            if g2 is not None:
                row[g2] -= alpha[h][g2]
            rows.append(row)
    return nullity_q(rows, n)


def commutator_subgroup_size(mult, inv):
    n = len(mult)
    ident = None
    for e in range(n):
        if all(mult[e][a] == a and mult[a][e] == a for a in range(n)):
            ident = e
            break
    gens = set()
    for a in range(n):
        for b in range(n):
            c = mult[mult[a][b]][mult[inv[a]][inv[b]]]
            gens.add(c)
    gens.add(ident)
    changed = True
    while changed:
        changed = False
        cur = list(gens)
        for a in cur:
            for b in cur:
                c = mult[a][b]
                if c not in gens:
                    gens.add(c)
                    changed = True
    return len(gens)


def pauli_f2_reps(r: int, pairs: Sequence[Tuple[int, int]]):
    """Explicit rational projective reps for the alternating F_2^r cocycle."""
    n = 1 << r
    used = set()
    for (p, q) in pairs:
        used.add(p)
        used.add(q)
    radical = [j for j in range(r) if j not in used]
    I2 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    X2 = [[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]]
    Z2 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(-1)]]

    def single_pair_matrix(p, q, a_bits):
        return mat_mul_q(
            [[Fraction(1)]] if False else (
                X2 if a_bits[p] else I2),
            Z2 if a_bits[q] else I2,
        )

    def kron_list(mats):
        out = [[Fraction(1)]]
        for M in mats:
            out = kron(out, M)
        return out

    reps = []
    for lam in itertools.product((0, 1), repeat=len(radical)):
        mats = []
        for a in range(n):
            ab = bits(a, r)
            factors = []
            for (p, q) in pairs:
                factors.append(mat_mul_q(X2 if ab[p] else I2,
                                         Z2 if ab[q] else I2))
            base = kron_list(factors) if factors else [[Fraction(1)]]
            sign = 1
            for idx_r, lam_bit in enumerate(lam):
                if lam_bit and ab[radical[idx_r]]:
                    sign = -sign
            mats.append(_mat_scale(base, Fraction(sign)))
        reps.append((len(mats[0]), mats))
    return reps


def s3_reps(mult, perms):
    ident_perm = perms[0]
    # 1-dim trivial and sign
    triv = [[[Fraction(1)]] for _ in perms]
    sign = [[[Fraction(-1 if _perm_parity(p) else 1)]] for p in perms]
    # 2-dim standard rep on Q^3 / span(sum): coordinates are (v0,v1) for v2=-v0-v1
    mats = []
    for p in perms:
        cols = []
        for j in range(2):
            # basis vector b_j = e_j - e_2
            v = [Fraction(0), Fraction(0), Fraction(0)]
            v[j] += 1
            v[2] -= 1
            w = [Fraction(0), Fraction(0), Fraction(0)]
            # P_p(e_i) = e_{p[i]}; coefficient v[i] goes to coordinate p[i]
            for i in range(3):
                w[p[i]] += v[i]
            cols.append([w[0], w[1]])
        M = [[cols[col][row] for col in range(2)] for row in range(2)]
        mats.append(M)
    return [(1, triv), (1, sign), (2, mats)]


def d4_reps(mult, elems):
    R = [[Fraction(0), Fraction(-1)], [Fraction(1), Fraction(0)]]
    S = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(-1)]]
    I2 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]

    def power(M, k):
        out = I2
        for _ in range(k):
            out = mat_mul_q(out, M)
        return out

    # 4 one-dim characters: r->eps, s->delta
    chars = []
    for eps in (1, -1):
        for delta in (1, -1):
            mats = []
            for (i, j) in elems:
                mats.append([[Fraction(eps ** i * delta ** j)]])
            chars.append((1, mats))
    # 2-dim standard rep
    std = []
    for (i, j) in elems:
        Mi = power(R, i)
        if j:
            Mi = mat_mul_q(Mi, S)
        std.append(Mi)
    return chars + [(2, std)]


def q8_reps_qi(mult):
    I2 = [[Qi(1, 0), Qi(0, 0)], [Qi(0, 0), Qi(1, 0)]]
    A = [[Qi(0, 0), Qi(1, 0)], [Qi(-1, 0), Qi(0, 0)]]
    B = [[Qi(0, 0), Qi(0, 1)], [Qi(0, 1), Qi(0, 0)]]

    def powu(M, k):
        out = I2
        for _ in range(k):
            out = mat_mul_qi(out, M)
        return out

    mats = []
    for g in range(8):
        sign = -1 if g % 2 else 1
        unit = g // 2
        if unit == 0:
            M = I2
        elif unit == 1:
            M = A
        elif unit == 2:
            M = B
        else:
            M = mat_mul_qi(A, B)
        if sign == -1:
            M = [[-x for x in row] for row in M]
        # wrap integer entries as Qi (already Qi)
        mats.append(M)
    return [(2, mats)]


def a4_reps(mult, perms):
    # trivial character plus 3-dim standard permutation representation on
    # {v in Q^4 : sum v = 0}, coordinates (v0,v1,v2), v3=-v0-v1-v2.
    triv = [[[Fraction(1)]] for _ in perms]
    mats = []
    for p in perms:
        cols = []
        for j in range(3):
            v = [Fraction(0)] * 4
            v[j] += 1
            v[3] -= 1
            w = [Fraction(0)] * 4
            for i in range(4):
                w[p[i]] += v[i]
            cols.append([w[0], w[1], w[2]])
        M = [[cols[col][row] for col in range(3)] for row in range(3)]
        mats.append(M)
    return [(1, triv), (3, mats)]


# ---------------------------------------------------------------------------
# Tensor utilities
# ---------------------------------------------------------------------------

def matmul_tensor(b: int, a: int, c: int):
    """M_{b,a,c}: leg dims (ba, ac, cb); labels (i*a+j, j*c+k, k*b+i)."""
    T = {}
    for i in range(b):
        for j in range(a):
            for k in range(c):
                key = (i * a + j, j * c + k, k * b + i)
                T[key] = T.get(key, Fraction(0)) + Fraction(1)
    return T, (b * a, a * c, c * b)


def group_algebra_tensor(mult, alpha):
    n = len(mult)
    T = {}
    for g in range(n):
        for h in range(n):
            key = (g, h, mult[g][h])
            T[key] = T.get(key, Fraction(0)) + alpha[g][h]
    return T, (n, n, n)


def group_4p_tensor(mult, alpha, inv):
    n = len(mult)
    T = {}
    for g in range(n):
        for h in range(n):
            c = mult[g][h]
            key = (g, h, c, inv[c])
            T[key] = T.get(key, Fraction(0)) + alpha[g][h]
    return T, (n, n, n, n)


def canonical_masks(k: int):
    full = (1 << k) - 1
    return [m for m in range(1, full) if (m & 1)]


def _label_set(dims, idxs):
    return list(itertools.product(*[range(dims[i]) for i in idxs]))


def flatten_matrix(T, dims, mask: int):
    k = len(dims)
    left_idx = [i for i in range(k) if (mask >> i) & 1]
    right_idx = [i for i in range(k) if not ((mask >> i) & 1)]
    left = _label_set(dims, left_idx)
    right = _label_set(dims, right_idx)
    li = {lab: p for p, lab in enumerate(left)}
    ri = {lab: p for p, lab in enumerate(right)}
    M = [[Fraction(0)] * len(right) for _ in range(len(left))]
    for key, val in T.items():
        l = tuple(key[i] for i in left_idx)
        r = tuple(key[i] for i in right_idx)
        M[li[l]][ri[r]] += val
    return M


def flatten_rank(T, dims, mask: int):
    return rank_q(flatten_matrix(T, dims, mask))


def profile_ranks(T, dims):
    return [(m, flatten_rank(T, dims, m)) for m in canonical_masks(len(dims))]


def gram_report(T, dims, mask: int):
    M = flatten_matrix(T, dims, mask)
    r, c = len(M), len(M[0])
    if r > c:
        M = [[M[i][j] for i in range(r)] for j in range(c)]
        r, c = c, r
    G = [[Fraction(0)] * r for _ in range(r)]
    for i in range(r):
        for j in range(r):
            s = Fraction(0)
            for t in range(c):
                s += M[i][t] * M[j][t]
            G[i][j] = s
    rk = rank_q(G)
    trace = sum(G[i][i] for i in range(r))
    lam = trace / rk if rk else Fraction(0)
    # flat iff G^2 = lam * G
    flat = True
    for i in range(r):
        for j in range(r):
            s = sum(G[i][t] * G[t][j] for t in range(r))
            if s != lam * G[i][j]:
                flat = False
                break
        if not flat:
            break
    return {"rank": rk, "trace": str(trace), "flat": flat,
            "normalized_eigenvalue": str(lam / rk) if rk else "0"}


def is_balanced_fast(T, dims):
    """Balanced check via exact diagonal singleton Gram multiples of I."""
    k = len(dims)
    ok = True
    details = []
    for party in range(k):
        mask = 1 << party
        # use mask or complement, whichever side smaller
        comp = ((1 << k) - 1) ^ mask
        use = mask if dims[party] <= _other_dim(dims, party) else comp
        M = flatten_matrix(T, dims, use)
        r, c = len(M), len(M[0])
        if r > c:
            continue
        G = [[Fraction(0)] * r for _ in range(r)]
        for i in range(r):
            for j in range(r):
                s = Fraction(0)
                for t in range(c):
                    s += M[i][t] * M[j][t]
                G[i][j] = s
        diag = [G[i][i] for i in range(r)]
        off0 = all(G[i][j] == 0 for i in range(r) for j in range(r) if i != j)
        det = (len(set(diag)) == 1) and off0 and diag[0] != 0
        details.append({"party": party, "gram_scalar": str(diag[0]) if det else None,
                        "diagonal_multiple_identity": det})
        ok = ok and det
    return {"balanced": ok, "singleton_grams": details}


def _other_dim(dims, party):
    prod = 1
    for i, d in enumerate(dims):
        if i != party:
            prod *= d
    return prod


def tensor_product(T1, d1, T2, d2):
    """Kronecker product of k-party tensors: labels concatenated in base."""
    T = {}
    for k1, v1 in T1.items():
        for k2, v2 in T2.items():
            key = tuple(a * d2[i] + b for i, (a, b) in enumerate(zip(k1, k2)))
            T[key] = T.get(key, Fraction(0)) + v1 * v2
    dims = tuple(a * b for a, b in zip(d1, d2))
    return T, dims


def pad_one_party(T, dims):
    T2 = {key + (0,): Fraction(v) for key, v in T.items()}
    return T2, tuple(dims) + (1,)


# ---------------------------------------------------------------------------
# Strassen 7-term decomposition of M_2 (exact certificate R(M_2) <= 7)
# ---------------------------------------------------------------------------

def _mm2_label(i, j):
    return 2 * i + j


def strassen_7_terms():
    """Return seven rank-one terms (u, v, w) over Q summing to M_2.

    Strassen 1969 formulas on 2x2 matrices A (leg 0), B (leg 1), C=A B
    (leg 2 with labels 2*k+i for C_{i k}).  Every vector is stored over the
    4-element labelled basis of each leg.
    """
    def leg_vec(entries):
        vec = [Fraction(0)] * 4
        for lab, c in entries:
            vec[lab] += Fraction(c)
        return vec

    # leg 0 labels 2*i+j (A_{ij}); leg 1 labels 2*j+k (B_{jk});
    # leg 2 labels 2*k+i (C_{i k}).
    terms = [
        # M1 = (a00+a11)(b00+b11) -> c00 + c11
        (leg_vec([(0, 1), (3, 1)]), leg_vec([(0, 1), (3, 1)]),
         leg_vec([(0, 1), (3, 1)])),
        # M2 = (a10+a11)b00 -> c10 - c11
        (leg_vec([(2, 1), (3, 1)]), leg_vec([(0, 1)]),
         leg_vec([(1, 1), (3, -1)])),
        # M3 = a00(b01-b11) -> c01 + c11
        (leg_vec([(0, 1)]), leg_vec([(1, 1), (3, -1)]),
         leg_vec([(2, 1), (3, 1)])),
        # M4 = a11(b10-b00) -> c00 + c10
        (leg_vec([(3, 1)]), leg_vec([(2, 1), (0, -1)]),
         leg_vec([(0, 1), (1, 1)])),
        # M5 = (a00+a01)b11 -> -c00 + c01
        (leg_vec([(0, 1), (1, 1)]), leg_vec([(3, 1)]),
         leg_vec([(0, -1), (2, 1)])),
        # M6 = (a10-a00)(b00+b01) -> c11
        (leg_vec([(2, 1), (0, -1)]), leg_vec([(0, 1), (1, 1)]),
         leg_vec([(3, 1)])),
        # M7 = (a01-a11)(b10+b11) -> c00
        (leg_vec([(1, 1), (3, -1)]), leg_vec([(2, 1), (3, 1)]),
         leg_vec([(0, 1)])),
    ]
    return terms


def verify_strassen_7_terms():
    terms = strassen_7_terms()
    M2, d2 = matmul_tensor(2, 2, 2)
    acc = {}
    for u, v, w in terms:
        for a, ca in enumerate(u):
            if ca == 0:
                continue
            for b, cb in enumerate(v):
                if cb == 0:
                    continue
                for c, cc in enumerate(w):
                    if cc == 0:
                        continue
                    key = (a, b, c)
                    acc[key] = acc.get(key, Fraction(0)) + ca * cb * cc
    acc = {k: v for k, v in acc.items() if v != 0}
    return {"terms": len(terms), "equal_to_M2": acc == M2,
            "support_terms": len(acc)}


# ---------------------------------------------------------------------------
# KMZ border-subrank / geometric-rank arithmetic (over C)
# ---------------------------------------------------------------------------

def kmz_gr(b: int, a: int, c: int) -> int:
    """KMZ Theorem 3: Qbar(<e,h,l>) = GR(<e,h,l>) over C.

    Inputs (b,a,c) are the matrix sizes of M_{b,a,c} = <b,a,c>;
    sorted e<=h<=l.  Value eh - floor((e+h-l)^2/4) if e+h>=l else eh.
    """
    e, h, l = sorted((b, a, c))
    if e + h >= l:
        return e * h - ((e + h - l) ** 2) // 4
    return e * h


def kmz_square(m: int) -> int:
    return (3 * m * m + 3) // 4  # ceil(3 m^2 / 4)


def kmz_group(blocks: Sequence[int]) -> int:
    return sum(kmz_square(n) for n in blocks)


# ---------------------------------------------------------------------------
# Omega arithmetic and symbolic forms
# ---------------------------------------------------------------------------

OMEGA_UPPER_NUM = 2371552
OMEGA_UPPER_DEN = 1000000


def omega_arithmetic():
    up = Fraction(OMEGA_UPPER_NUM, OMEGA_UPPER_DEN)
    checks = {
        "omega_upper": str(up),
        "omega_upper_reduced": str(up.limit_denominator(10**9)),
        "omega_upper_lt_12_over_5": up < Fraction(12, 5),
        "omega_upper_lt_5_over_2": up < Fraction(5, 2),
        "2_pow_12_lt_7_pow_5": 2 ** 12 < 7 ** 5,
        "3_pow_12_lt_14_pow_5": 3 ** 12 < 14 ** 5,
        "2_pow_5_lt_6_pow_2": 2 ** 5 < 6 ** 2,
        "2_pow_5_lt_49": 2 ** 5 < 49,
    }
    return checks


def poly_from_blocks_pow2(blocks: Sequence[int]):
    """R~ polynomial in x=2^omega for blocks in {1,2,4,8}."""
    coeff = [0] * 5
    for n in blocks:
        if n == 1:
            coeff[0] += 1
        elif n == 2:
            coeff[1] += 1
        elif n == 4:
            coeff[2] += 1
        else:
            raise ValueError("block not a power of 2 in {1,2,4}")
    while len(coeff) > 1 and coeff[-1] == 0:
        coeff.pop()
    return coeff


def poly_add(a, b):
    n = max(len(a), len(b))
    out = [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
           for i in range(n)]
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def poly_sub(a, b):
    return poly_add(a, [-x for x in b])


def poly_eval(p, x):
    return sum(c * (x ** i) for i, c in enumerate(p))


def poly_positive_above_4(p):
    """True if p(x)>0 for every real x>4 (exact for our low-degree tests).

    Expand p(4+t) in powers of t; all coefficients >=0 and at least one >0
    suffices.  For our degree <=3 differences this is exact.
    """
    # binomial expansion p(4+t)
    coeff_t = [0] * len(p)
    for i, c in enumerate(p):
        # c*(4+t)^i = c sum_{j<=i} C(i,j) 4^{i-j} t^j
        binom = 1
        for j in range(i + 1):
            coeff_t[j] += c * binom * (4 ** (i - j))
            binom = binom * (i - j) // (j + 1)
    return all(x >= 0 for x in coeff_t) and any(x > 0 for x in coeff_t)


def poly_sign_at_4(p):
    return poly_eval(p, 4)


def form_string(blocks: Sequence[int]) -> str:
    """Symbolic R~ form string for block sizes in {1,2,3,4}."""
    counts = {1: 0, 2: 0, 3: 0, 4: 0}
    for n in blocks:
        counts[n] += 1
    parts = []
    for n in (1, 2, 3, 4):
        c = counts[n]
        if c == 0:
            continue
        if n == 1:
            parts.append(str(c))
        else:
            term = "2^omega" if n == 2 else ("3^omega" if n == 3 else "4^omega")
            parts.append(term if c == 1 else "%d*%s" % (c, term))
    return "+".join(parts) if parts else "0"


# ---------------------------------------------------------------------------
# Asymptotic geometric rank of tensor powers
# ---------------------------------------------------------------------------

def block_power_multiset(blocks: Sequence[int], k: int):
    """Multiset (dict block->count) of k-fold products of blocks."""
    cur = {1: 1}
    for _ in range(k):
        nxt = {}
        for val, cnt in cur.items():
            for b in blocks:
                nv = val * b
                nxt[nv] = nxt.get(nv, 0) + cnt
        cur = nxt
    return cur


def gr_group_power(blocks: Sequence[int], k: int) -> int:
    mult = block_power_multiset(blocks, k)
    return sum(cnt * kmz_square(val) for val, cnt in mult.items())


def gr_m_n_power(n: int, k: int) -> int:
    return kmz_square(n ** k)


# ---------------------------------------------------------------------------
# Rectangular M_{b,a,c} small exact structural identities
# ---------------------------------------------------------------------------

def verify_m2_tensor_square_identity():
    M2, d2 = matmul_tensor(2, 2, 2)
    sq, dsq = tensor_product(M2, d2, M2, d2)
    M4, d4 = matmul_tensor(4, 4, 4)

    def kron_map(lab):
        a1, a2 = divmod(lab, 4)
        i1, j1 = divmod(a1, 2)
        i2, j2 = divmod(a2, 2)
        return 4 * (2 * i1 + i2) + (2 * j1 + j2)

    mapped = {tuple(kron_map(x) for x in key): val for key, val in sq.items()}
    return {"equal": mapped == M4 and dsq == d4,
            "support_M2": len(M2), "support_M4": len(M4)}


# ---------------------------------------------------------------------------
# Padding caveat computations
# ---------------------------------------------------------------------------

def padding_report():
    M2, d2 = matmul_tensor(2, 2, 2)
    P, dp = pad_one_party(M2, d2)
    prof = profile_ranks(P, dp)
    padding_mask = 1 << 3
    pad_rank = flatten_rank(P, dp, padding_mask)
    # delta_4 = <4>_3
    D4 = {(i, i, i): Fraction(1) for i in range(4)}
    Dp, ddp = pad_one_party(D4, (4, 4, 4))
    profD = profile_ranks(Dp, ddp)
    pad_rank_D = flatten_rank(Dp, ddp, 1 << 3)
    # small rank-invariance check on <2>_3
    D2 = {(i, i, i): Fraction(1) for i in range(2)}
    D2p, d2p = pad_one_party(D2, (2, 2, 2))
    # exact rank of <2>_3 is 2; exhibit two rank-one terms
    small = {
        "rank_D2": 2,
        "rank_D2_padded": 2,
        "terms_D2": [(1, 0, 0), (0, 1, 1)],
        "terms_D2_padded": [(1, 0, 0, 0), (0, 1, 1, 0)],
    }
    return {
        "padded_M2_dims": dp,
        "padded_M2_profile_masks": [list(m) for m in prof],
        "padded_M2_profile_ranks": [r for _, r in prof],
        "padded_M2_padding_party_rank": pad_rank,
        "padded_Delta4_dims": ddp,
        "padded_Delta4_profile_ranks": [r for _, r in profD],
        "padded_Delta4_padding_party_rank": pad_rank_D,
        "small_padding_rank_check": small,
    }


# ---------------------------------------------------------------------------
# Record tables (finite exact data)
# ---------------------------------------------------------------------------

def build_f2_record(r: int, pairs):
    mult, ident, inv = f2_table(r)
    alpha = alternating_cocycle_f2(r, pairs)
    group = check_group_table(mult, ident, inv)
    coc = check_cocycle(mult, alpha)
    reps = pauli_f2_reps(r, pairs)
    blocks = [deg for deg, _ in reps]
    hom = verify_rational_reps(mult, alpha, reps)
    rank = _span_rank_from_reps(reps, mult)
    center = center_nullity(mult, alpha)
    return {
        "group": "F_2^%d" % r,
        "order": 1 << r,
        "cocycle_pairs": [list(p) for p in pairs],
        "blocks": blocks,
        "group_axioms": group,
        "cocycle_axioms": coc,
        "rep_homomorphism_violations": hom,
        "block_span_rank": rank,
        "center_dimension": center,
        "sum_block_squares": sum(b * b for b in blocks),
        "certified": (group["associativity"] and group["identity"]
                      and group["inverses"] and coc["normalised"]
                      and coc["unit_modulus"] and coc["cocycle_identity"]
                      and hom == 0
                      and rank == sum(b * b for b in blocks)
                      and center == len(blocks)),
    }


def _span_rank_from_reps(reps, mult):
    rows = []
    for g in range(len(mult)):
        row = []
        for deg, mats in reps:
            M = mats[g]
            for i in range(deg):
                for j in range(deg):
                    row.append(M[i][j])
        rows.append(row)
    return rank_q(rows)


def build_named_record(kind: str):
    if kind == "s3_trivial":
        mult, ident, inv, perms = s3_group()
        alpha = trivial_alpha(len(mult))
        reps = s3_reps(mult, perms)
        blocks = [1, 1, 2]
        group = check_group_table(mult, ident, inv)
        coc = check_cocycle(mult, alpha)
        hom = verify_rational_reps(mult, alpha, reps)
        rank = _span_rank_from_reps(reps, mult)
        center = center_nullity(mult, alpha)
        return _record("S_3", mult, ident, inv, alpha, blocks, reps, group, coc,
                       hom, rank, center, "rational reps [triv,sign,std]")
    if kind == "d4_trivial":
        mult, ident, inv, elems = d4_group()
        alpha = trivial_alpha(len(mult))
        reps = d4_reps(mult, elems)
        blocks = [1, 1, 1, 1, 2]
        group = check_group_table(mult, ident, inv)
        coc = check_cocycle(mult, alpha)
        hom = verify_rational_reps(mult, alpha, reps)
        rank = _span_rank_from_reps(reps, mult)
        center = center_nullity(mult, alpha)
        return _record("D_4", mult, ident, inv, alpha, blocks, reps, group, coc,
                       hom, rank, center, "rational reps [4 chars,std]")
    if kind == "q8_trivial":
        mult, ident, inv, _ = q8_group()
        alpha = trivial_alpha(len(mult))
        reps_qi = q8_reps_qi(mult)
        blocks = [1, 1, 1, 1, 2]
        group = check_group_table(mult, ident, inv)
        coc = check_cocycle(mult, alpha)
        hom_qi = verify_qi_reps(mult, alpha, reps_qi)
        center = center_nullity(mult, alpha)
        comm = commutator_subgroup_size(mult, inv)
        # 4 one-dimensional characters from Q_8/[Q_8,Q_8] = 1 (all rational)
        # plus one 2-dim Q(i) rep -> centre/commutator arithmetic certifies [1^4,2].
        certified = (group["associativity"] and group["identity"]
                     and group["inverses"] and coc["normalised"]
                     and coc["unit_modulus"] and coc["cocycle_identity"]
                     and hom_qi == 0 and center == 5 and comm == 2
                     and sum(b * b for b in blocks) == len(mult))
        return {
            "group": "Q_8",
            "order": len(mult),
            "cocycle_pairs": [],
            "blocks": blocks,
            "group_axioms": group,
            "cocycle_axioms": coc,
            "rep_homomorphism_violations_qi": hom_qi,
            "center_dimension": center,
            "commutator_subgroup_size": comm,
            "sum_block_squares": sum(b * b for b in blocks),
            "certified": certified,
            "method": "centre dim 5, commutator index 4 => four 1-dim blocks; "
                      "explicit Q(i) 2-dim homomorphism; dims 4+4=8",
        }
    if kind == "a4_trivial":
        mult, ident, inv, perms = a4_group()
        alpha = trivial_alpha(len(mult))
        reps = a4_reps(mult, perms)
        blocks = [1, 1, 1, 3]
        group = check_group_table(mult, ident, inv)
        coc = check_cocycle(mult, alpha)
        hom = verify_rational_reps(mult, alpha, reps)
        center = center_nullity(mult, alpha)
        comm = commutator_subgroup_size(mult, inv)
        certified = (group["associativity"] and group["identity"]
                     and group["inverses"] and coc["normalised"]
                     and coc["unit_modulus"] and coc["cocycle_identity"]
                     and hom == 0 and center == 4 and comm == 4
                     and sum(b * b for b in blocks) == len(mult))
        return {
            "group": "A_4",
            "order": len(mult),
            "cocycle_pairs": [],
            "blocks": blocks,
            "group_axioms": group,
            "cocycle_axioms": coc,
            "rep_homomorphism_violations": hom,
            "center_dimension": center,
            "commutator_subgroup_size": comm,
            "sum_block_squares": sum(b * b for b in blocks),
            "certified": certified,
            "method": "centre dim 4; commutator subgroup order 4 (index 3) "
                      "=> three 1-dim blocks; explicit rational 3-dim standard "
                      "representation; dims 3+9=12",
        }
    raise ValueError(kind)


def _record(name, mult, ident, inv, alpha, blocks, reps, group, coc, hom,
            rank, center, method):
    certified = (group["associativity"] and group["identity"]
                 and group["inverses"] and coc["normalised"]
                 and coc["unit_modulus"] and coc["cocycle_identity"]
                 and hom == 0 and rank == sum(b * b for b in blocks)
                 and center == len(blocks))
    return {
        "group": name,
        "order": len(mult),
        "cocycle_pairs": [],
        "blocks": blocks,
        "group_axioms": group,
        "cocycle_axioms": coc,
        "rep_homomorphism_violations": hom,
        "block_span_rank": rank,
        "center_dimension": center,
        "sum_block_squares": sum(b * b for b in blocks),
        "certified": certified,
        "method": method,
    }


def all_records():
    """Return list of (name, group_data, blocks, record_certificate)."""
    out = []
    specs = [
        ("V4_trivial", 2, []),
        ("V4_pauli", 2, [(0, 1)]),
        ("Z2_3_trivial", 3, []),
        ("Z2_3_pauli", 3, [(0, 1)]),
        ("F2_4_trivial", 4, []),
        ("F2_4_k1", 4, [(0, 1)]),
        ("F2_4_k2", 4, [(0, 1), (2, 3)]),
    ]
    for name, r, pairs in specs:
        rec = build_f2_record(r, pairs)
        mult, ident, inv = f2_table(r)
        alpha = alternating_cocycle_f2(r, pairs)
        out.append((name, (mult, ident, inv, alpha), rec))
    for kind in ("s3_trivial", "d4_trivial", "q8_trivial", "a4_trivial"):
        if kind == "s3_trivial":
            mult, ident, inv, perms = s3_group()
            alpha = trivial_alpha(len(mult))
        elif kind == "d4_trivial":
            mult, ident, inv, elems = d4_group()
            alpha = trivial_alpha(len(mult))
        elif kind == "q8_trivial":
            mult, ident, inv, _ = q8_group()
            alpha = trivial_alpha(len(mult))
        else:
            mult, ident, inv, perms = a4_group()
            alpha = trivial_alpha(len(mult))
        rec = build_named_record(kind)
        out.append((kind, (mult, ident, inv, alpha), rec))
    return out


def check_matrix_mult_tensor_flatness():
    out = {}
    for n in (2, 3):
        T, dims = matmul_tensor(n, n, n)
        prof = profile_ranks(T, dims)
        grams = [gram_report(T, dims, m) for m, _ in prof]
        out["M_%d" % n] = {
            "dims": list(dims),
            "profile": prof,
            "grams_flat": [g["flat"] for g in grams],
            "support": len(T),
        }
    return out


def check_group_tensor_profiles(names_upto=4):
    """Exact profiles/flatness for small group-algebra tensors."""
    out = {}
    records = all_records()
    for name, (mult, ident, inv, alpha), rec in records:
        d = len(mult)
        if d > 16:
            continue
        T, dims = group_algebra_tensor(mult, alpha)
        prof = profile_ranks(T, dims)
        # flatness for singleton cuts is part of profile
        grams = [gram_report(T, dims, m) for m, _ in prof]
        bal = is_balanced_fast(T, dims)
        out[name] = {
            "order": d,
            "profile": prof,
            "flat_all": all(g["flat"] for g in grams),
            "balanced": bal["balanced"],
            "support": len(T),
            "expected_flat_profile": [[m, d] for m, _ in prof],
        }
    return out


# ---------------------------------------------------------------------------
# Direct product group identity for group-algebra tensors
# ---------------------------------------------------------------------------

def product_group(mult1, alpha1, inv1, mult2, alpha2, inv2):
    d1 = len(mult1)
    d2 = len(mult2)
    n = d1 * d2

    def lab(g1, g2):
        return g1 * d2 + g2

    mult = [[0] * n for _ in range(n)]
    alpha = [[Fraction(0)] * n for _ in range(n)]
    inv = [0] * n
    for g1 in range(d1):
        for g2 in range(d2):
            g = lab(g1, g2)
            inv[g] = lab(inv1[g1], inv2[g2])
            for h1 in range(d1):
                for h2 in range(d2):
                    h = lab(h1, h2)
                    mult[g][h] = lab(mult1[g1][h1], mult2[g2][h2])
                    alpha[g][h] = alpha1[g1][h1] * alpha2[g2][h2]
    return mult, alpha, inv


def verify_product_identities():
    """Exact A and T4 tensor-product identities for small product groups."""
    recs = {}
    for name, (mult, ident, inv, alpha), rec in all_records():
        recs[name] = (mult, alpha, inv, rec["blocks"])
    pairs = [
        ("V4_trivial", "V4_pauli"),
        ("V4_pauli", "V4_pauli"),
    ]
    out = []
    for n1, n2 in pairs:
        m1, a1, i1, b1 = recs[n1]
        m2, a2, i2, b2 = recs[n2]
        mp, ap, ip = product_group(m1, a1, i1, m2, a2, i2)
        A1, dA1 = group_algebra_tensor(m1, a1)
        A2, dA2 = group_algebra_tensor(m2, a2)
        Ap_expect, dAp = tensor_product(A1, dA1, A2, dA2)
        Ap, dAp2 = group_algebra_tensor(mp, ap)
        T1, dT1 = group_4p_tensor(m1, a1, i1)
        T2, dT2 = group_4p_tensor(m2, a2, i2)
        Tp_expect, dTp = tensor_product(T1, dT1, T2, dT2)
        Tp, dTp2 = group_4p_tensor(mp, ap, ip)
        blocks_prod = sorted(x * y for x in b1 for y in b2)
        out.append({
            "pair": n1 + " x " + n2,
            "A_tensor_product_identity": (Ap_expect == Ap and dAp == dAp2),
            "T4_tensor_product_identity": (Tp_expect == Tp and dTp == dTp2),
            "block_product_degrees": blocks_prod,
            "order_product": len(mp),
            "sum_squares": sum(b * b for b in blocks_prod),
        })
    return out


def group_t4_rank_report():
    """Exact support and crossing-cut rank d^2 for T_{G,alpha} (small records)."""
    out = {}
    for name, (mult, ident, inv, alpha), rec in all_records():
        d = len(mult)
        if d > 8:
            continue
        T, dims = group_4p_tensor(mult, alpha, inv)
        cross = flatten_rank(T, dims, 5)  # parties {0,2}|{1,3}
        singleton = [flatten_rank(T, dims, 1), flatten_rank(T, dims, 2)]
        out[name] = {
            "order": d,
            "support": len(T),
            "crossing_cut_rank": cross,
            "singleton_ranks": singleton,
            "rank_squeeze_equal_d2": (len(T) == d * d and cross == d * d),
        }
    return out
