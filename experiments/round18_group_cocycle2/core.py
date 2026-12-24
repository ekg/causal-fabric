"""Exact arithmetic and algebraic core for Round-18 lane ``round18_group_cocycle2``.

All central arithmetic is exact: Python ``int`` and ``fractions.Fraction``,
cyclotomic fields ``Q(zeta_n)`` represented as polynomials in ``zeta_n`` modulo
``Phi_n`` (n in {1,3,4,6,8,12}), and exact GF(2) bit-mask linear algebra.  There
is no floating point, no randomness, no wall clock, no third-party numerical
library and no sibling-lane import in this module.  Bounded finite computations
certify finite facts only; asymptotic statements are symbolic or cited.
"""

from __future__ import annotations

from fractions import Fraction

# ---------------------------------------------------------------------------
# Exact cyclotomic fields Q(zeta_n) = Q[x] / (Phi_n(x)), n in {1,3,4,6,8,12}
# ---------------------------------------------------------------------------

PHI = {
    1: (-1, 1),            # x - 1  (Q(zeta_1) = Q, zeta_1 = 1)
    3: (1, 1, 1),          # x^2 + x + 1
    4: (1, 0, 1),          # x^2 + 1
    6: (1, -1, 1),         # x^2 - x + 1
    8: (1, 0, 0, 0, 1),    # x^4 + 1
    12: (1, 0, -1, 0, 1),  # x^4 - x^2 + 1
}
DEG = {1: 1, 3: 2, 4: 2, 6: 2, 8: 4, 12: 4}


def _strip(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def _poly_add(a, b):
    n = max(len(a), len(b))
    return _strip([(a[i] if i < len(a) else Fraction(0))
                   + (b[i] if i < len(b) else Fraction(0)) for i in range(n)])


def _poly_sub(a, b):
    n = max(len(a), len(b))
    return _strip([(a[i] if i < len(a) else Fraction(0))
                   - (b[i] if i < len(b) else Fraction(0)) for i in range(n)])


def _poly_mul(a, b):
    if not a or not b:
        return []
    r = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x == 0:
            continue
        for j, y in enumerate(b):
            if y != 0:
                r[i + j] += x * y
    return _strip(r)


def _poly_divmod(a, b):
    a = _strip(list(a))
    b = _strip(list(b))
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    q = [Fraction(0)] * max(0, len(a) - len(b) + 1)
    while a and len(a) >= len(b):
        d = len(a) - len(b)
        c = a[-1] / b[-1]
        q[d] += c
        for i in range(len(b)):
            a[d + i] -= c * b[i]
        a = _strip(a)
    return _strip(q), a


def _poly_extgcd(a, b):
    old_r, r = _strip(list(a)), _strip(list(b))
    old_s, s = [Fraction(1)], [Fraction(0)]
    while r:
        q, rem = _poly_divmod(old_r, r)
        old_r, r = r, rem
        old_s, s = s, _poly_sub(old_s, _poly_mul(q, s))
    return old_r, old_s


class Cyc:
    """Element of Q(zeta_n) as a tuple of ``DEG[n]`` Fractions."""

    __slots__ = ("n", "v")

    def __init__(self, n, coeffs):
        if n not in PHI:
            raise ValueError("unsupported cyclotomic field n=%r" % (n,))
        p = [Fraction(c) for c in PHI[n]]
        c = [Fraction(x) for x in coeffs]
        while len(c) >= len(p):
            d = len(c) - len(p)
            lead = c[-1] / p[-1]
            if lead != 0:
                for i in range(len(p)):
                    c[d + i] -= lead * p[i]
            while c and c[-1] == 0:
                c.pop()
        deg = DEG[n]
        c = c + [Fraction(0)] * (deg - len(c))
        self.n = n
        self.v = tuple(c)

    def __repr__(self):
        return "Cyc(%d,%r)" % (self.n, self.v)

    def __eq__(self, other):
        other = _coerce(other, self.n)
        return self.v == other.v

    def __hash__(self):
        return hash((self.n, self.v))

    def is_zero(self):
        return all(c == 0 for c in self.v)

    def __add__(self, other):
        o = _coerce(other, self.n)
        return Cyc(self.n, [a + b for a, b in zip(self.v, o.v)])

    __radd__ = lambda self, other: self + other

    def __neg__(self):
        return Cyc(self.n, [-a for a in self.v])

    def __sub__(self, other):
        return self + (-_coerce(other, self.n))

    def __rsub__(self, other):
        return _coerce(other, self.n) - self

    def __mul__(self, other):
        o = _coerce(other, self.n)
        r = [Fraction(0)] * (2 * len(self.v) - 1)
        for i, a in enumerate(self.v):
            if a == 0:
                continue
            for j, b in enumerate(o.v):
                if b != 0:
                    r[i + j] += a * b
        return Cyc(self.n, r)

    __rmul__ = lambda self, other: self * other

    def inv(self):
        p = [Fraction(c) for c in PHI[self.n]]
        a = list(self.v)
        g, s = _poly_extgcd(a, p)
        g = _strip(g)
        if len(g) != 1 or g[0] == 0:
            raise ZeroDivisionError("element not invertible")
        c = g[0]
        return Cyc(self.n, [x / c for x in s])

    def __truediv__(self, other):
        o = _coerce(other, self.n)
        return self * o.inv()

    def __pow__(self, k):
        if k < 0:
            return (self.inv()) ** (-k)
        r = Cyc(self.n, [Fraction(1)])
        b = self
        while k:
            if k & 1:
                r = r * b
            b = b * b
            k >>= 1
        return r

    def conj(self):
        n = self.n
        if n == 1:
            return Cyc(1, self.v)
        zinv = Cyc(n, [0, 1]).inv()
        out = Cyc(n, [0])
        pk = Cyc(n, [1])
        for c in self.v:
            if c != 0:
                out = out + Cyc(n, [c]) * pk
            pk = pk * zinv
        return out


def _coerce(x, n):
    if isinstance(x, Cyc):
        if x.n != n:
            raise TypeError("Cyc field mismatch: %d vs %d" % (x.n, n))
        return x
    if isinstance(x, (int, Fraction)):
        return Cyc(n, [x])
    raise TypeError("cannot coerce %r into Cyc(%d)" % (type(x), n))


def c0(n):
    return Cyc(n, [Fraction(0)])


def c1(n):
    return Cyc(n, [Fraction(1)])


def cconst(n, x):
    return Cyc(n, [Fraction(x)])


def root_of_unity(n, k=1):
    return Cyc(n, [0, 1]) ** k


def embed(x, n):
    """Embed a rational or cyclotomic element into Q(zeta_n) when declared."""
    if isinstance(x, (int, Fraction)):
        return Cyc(n, [x])
    if not isinstance(x, Cyc):
        raise TypeError("cannot embed %r" % (type(x),))
    m = x.n
    if m == n:
        return x
    if n % m != 0:
        raise ValueError("Q(zeta_%d) is not embedded by this map into Q(zeta_%d)" % (m, n))
    z = root_of_unity(n) ** (n // m)
    out = c0(n)
    pk = c1(n)
    for c in x.v:
        if c != 0:
            out = out + Cyc(n, [c]) * pk
        pk = pk * z
    return out


def cyc_str(x):
    """Deterministic string for exact JSON serialization."""
    if isinstance(x, (int, Fraction)):
        x = Cyc(1, [x])
    if x.n == 1:
        q = x.v[0]
        return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)
    if x.n == 4:
        a, b = x.v
        def fs(q):
            return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)
        if b == 0:
            return fs(a)
        if a == 0:
            return ("" if b == 1 else ("-" if b == -1 else fs(b) + "*")) + "i"
        return "%s+%s*i" % (fs(a), fs(b))
    parts = []
    for k, c in enumerate(x.v):
        if c == 0:
            continue
        s = str(c.numerator) if c.denominator == 1 else "%d/%d" % (c.numerator, c.denominator)
        if k == 0:
            parts.append(s)
        elif k == 1:
            parts.append(s + "*zeta_%d" % x.n)
        else:
            parts.append(s + "*zeta_%d^%d" % (x.n, k))
    return "+".join(parts) if parts else "0"


# ---------------------------------------------------------------------------
# Exact ranks: integer, rational, cyclotomic (via Q-realification)
# ---------------------------------------------------------------------------

def gcd_int(a, b):
    a = abs(a)
    b = abs(b)
    while b:
        a, b = b, a % b
    return a


def lcm_int(a, b):
    if a == 0 or b == 0:
        return 0
    return abs(a) // gcd_int(a, b) * abs(b)


def rank_int(A):
    """Exact rank of an integer matrix via gcd-reduced fraction-free elimination."""
    if not A:
        return 0
    M = [list(row) for row in A]
    n = len(M)
    m = len(M[0])
    r = 0
    for col in range(m):
        piv = None
        for i in range(r, n):
            if M[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            M[r], M[piv] = M[piv], M[r]
        ar = M[r]
        ar_c = ar[col]
        for i in range(r + 1, n):
            aic = M[i][col]
            if aic == 0:
                continue
            g = gcd_int(aic, ar_c)
            a = ar_c // g
            b = aic // g
            row = M[i]
            for j in range(col, m):
                row[j] = a * row[j] - b * ar[j]
            gg = 0
            for j in range(col + 1, m):
                gg = gcd_int(gg, row[j])
                if gg == 1:
                    break
            if gg > 1:
                for j in range(col + 1, m):
                    row[j] //= gg
            row[col] = 0
        r += 1
        if r == n:
            break
    return r


def _clear_denominators_frac(M):
    den = 1
    for row in M:
        for x in row:
            q = Fraction(x)
            den = lcm_int(den, q.denominator)
    return [[int(Fraction(x) * den) for x in row] for row in M]


def rank_rational(M):
    return rank_int(_clear_denominators_frac(M))


def _mult_basis(n):
    """Matrices of multiplication by zeta_n^k (k=0..DEG[n]-1) in power basis."""
    f = DEG[n]
    z = Cyc(n, [0, 1])
    mats = []
    for k in range(f):
        cols = [(z ** (k + j)).v for j in range(f)]
        mats.append([[cols[j][i] for j in range(f)] for i in range(f)])
    return mats


def _regular_matrix(x, n):
    """DEG[n] x DEG[n] rational matrix of multiplication by x in Q(zeta_n)."""
    f = DEG[n]
    x = embed(x, n)
    mats = _mult_basis(n)
    R = [[Fraction(0)] * f for _ in range(f)]
    for k, c in enumerate(x.v):
        if c == 0:
            continue
        Mk = mats[k]
        for i in range(f):
            for j in range(f):
                R[i][j] += c * Mk[i][j]
    return R


def rank_cyc(M, n=1):
    """Exact rank of a matrix over Q(zeta_n) via Q-realification."""
    if not M:
        return 0
    f = DEG[n]
    rows = len(M)
    cols = len(M[0])
    big = [[Fraction(0)] * (cols * f) for _ in range(rows * f)]
    for i in range(rows):
        for j in range(cols):
            R = _regular_matrix(M[i][j], n)
            for a in range(f):
                for b in range(f):
                    big[i * f + a][j * f + b] = R[a][b]
    rk = rank_rational(big)
    if rk % f != 0:
        raise AssertionError("realification rank not divisible by field degree")
    return rk // f


def rank_mod_prime(M, n, p, zeta_mod_value):
    """Modular rank of a Cyc matrix at prime p with zeta_n mapped to zeta_mod_value.

    Exploration/diagnostic only; lane evidence uses exact ranks above.
    """
    def ev(x):
        x = embed(x, n)
        z = 1
        s = 0
        for c in x.v:
            val = (c.numerator % p) * pow(c.denominator % p, p - 2, p) % p
            s = (s + val * z) % p
            z = z * zeta_mod_value % p
        return s
    A = [[ev(x) for x in row] for row in M]
    rows = len(A)
    if rows == 0:
        return 0
    cols = len(A[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c], p - 2, p)
        A[r] = [x * inv % p for x in A[r]]
        for i in range(rows):
            if i != r and A[i][c] % p:
                f = A[i][c]
                A[i] = [(x - f * y) % p for x, y in zip(A[i], A[r])]
        r += 1
        if r == rows:
            break
    return r


# ---------------------------------------------------------------------------
# Exact determinants over Q(zeta_n)
# ---------------------------------------------------------------------------

def det_cyc(M, n=1):
    A = [[embed(x, n) for x in row] for row in M]
    d = len(A)
    if d == 0:
        return Cyc(n, [1])
    det = Cyc(n, [1])
    sign = 1
    for c in range(d):
        piv = None
        for i in range(c, d):
            if not A[i][c].is_zero():
                piv = i
                break
        if piv is None:
            return Cyc(n, [0])
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            sign = -sign
        pv = A[c][c]
        det = det * pv
        invpv = pv.inv()
        for i in range(c + 1, d):
            if not A[i][c].is_zero():
                f = A[i][c] * invpv
                for j in range(c + 1, d):
                    A[i][j] = A[i][j] - f * A[c][j]
                A[i][c] = Cyc(n, [0])
    return -det if sign < 0 else det


# ---------------------------------------------------------------------------
# Finite groups and cocycles
# ---------------------------------------------------------------------------

class Group:
    __slots__ = ("name", "elements", "index", "d", "_mul", "_id")

    def __init__(self, name, elements, mul, identity):
        self.name = name
        self.elements = list(elements)
        self._mul = mul
        self._id = identity
        self.d = len(self.elements)
        self.index = {g: i for i, g in enumerate(self.elements)}

    def mul(self, a, b):
        return self._mul(a, b)

    @property
    def id(self):
        return self._id

    def inv(self, g):
        for h in self.elements:
            if self._mul(g, h) == self._id:
                return h
        raise ValueError("no inverse")

    def verify(self):
        els = self.elements
        idt = self._id
        for g in els:
            if self.mul(idt, g) != g or self.mul(g, idt) != g:
                return False
        for a in els:
            for b in els:
                for c in els:
                    if self.mul(self.mul(a, b), c) != self.mul(a, self.mul(b, c)):
                        return False
        for g in els:
            cnt = sum(1 for h in els if self.mul(g, h) == idt and self.mul(h, g) == idt)
            if cnt != 1:
                return False
        return True


def cyclic(n):
    return Group("C_%d" % n, list(range(n)), lambda a, b: (a + b) % n, 0)


def abelian2(m, n):
    els = [(a, b) for a in range(m) for b in range(n)]
    return Group("Z_%d x Z_%d" % (m, n), els,
                 lambda x, y: ((x[0] + y[0]) % m, (x[1] + y[1]) % n), (0, 0))


def _perm_comp(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def _permutations(n):
    if n == 1:
        return [(0,)]
    res = []

    def rec(prefix, rest):
        if not rest:
            res.append(tuple(prefix))
            return
        for i, x in enumerate(rest):
            rec(prefix + [x], rest[:i] + rest[i + 1:])

    rec([], list(range(n)))
    return res


def symmetric3():
    els = _permutations(3)
    return Group("S_3", els, _perm_comp, (0, 1, 2))


def alternating4():
    els = []
    for p in _permutations(4):
        inv = 0
        for i in range(4):
            for j in range(i + 1, 4):
                if p[i] > p[j]:
                    inv += 1
        if inv % 2 == 0:
            els.append(p)
    return Group("A_4", els, _perm_comp, (0, 1, 2, 3))


def dihedral4():
    els = [(k, l) for k in range(4) for l in range(2)]

    def mul(x, y):
        k, l = x
        k2, l2 = y
        return ((k + ((-1) ** l) * k2) % 4, (l + l2) % 2)

    return Group("D_4", els, mul, (0, 0))


def quaternion8():
    els = [(s, a) for s in (1, -1) for a in range(4)]
    tab = {
        (0, 0): (1, 0), (0, 1): (1, 1), (0, 2): (1, 2), (0, 3): (1, 3),
        (1, 0): (1, 1), (1, 1): (-1, 0), (1, 2): (1, 3), (1, 3): (-1, 2),
        (2, 0): (1, 2), (2, 1): (-1, 3), (2, 2): (-1, 0), (2, 3): (1, 1),
        (3, 0): (1, 3), (3, 1): (1, 2), (3, 2): (-1, 1), (3, 3): (-1, 0),
    }

    def mul(x, y):
        s, a = x
        t, b = y
        sg, c = tab[(a, b)]
        return (s * t * sg, c)

    return Group("Q_8", els, mul, (1, 0))


def trivial_cocycle(G, n=1):
    return {(a, b): Cyc(n, [1]) for a in G.elements for b in G.elements}


def abelian_bilinear_cocycle(G, w, n):
    """alpha((a1,a2),(b1,b2)) = w^{a2 * b1} on G = Z_m x Z_n."""
    return {(a, b): (w ** (a[1] * b[0])) for a in G.elements for b in G.elements}


def verify_cocycle(G, alpha, n):
    """Exact verification of normalised unit-modulus 2-cocycle; returns violations."""
    bad = 0
    idt = G.id
    for a in G.elements:
        for b in G.elements:
            x = embed(alpha[(a, b)], n)
            if not (x * x.conj() == Cyc(n, [1])):
                bad += 1
            if a == idt or b == idt:
                if not (x == Cyc(n, [1])):
                    bad += 1
    for a in G.elements:
        for b in G.elements:
            for c in G.elements:
                lhs = embed(alpha[(a, b)], n) * embed(alpha[(G.mul(a, b), c)], n)
                rhs = embed(alpha[(b, c)], n) * embed(alpha[(a, G.mul(b, c))], n)
                if lhs != rhs:
                    bad += 1
    return bad


# ---------------------------------------------------------------------------
# Projective representation builders (Wedderburn certificates & determinant RHS)
# ---------------------------------------------------------------------------

def _cyc_mat(n, rows):
    return [[embed(x, n) for x in row] for row in rows]


def mat_mul(A, B, n):
    r = len(A)
    k = len(B)
    c = len(B[0])
    zero = Cyc(n, [0])
    out = [[zero] * c for _ in range(r)]
    for i in range(r):
        for t in range(k):
            a = A[i][t]
            if a.is_zero():
                continue
            for j in range(c):
                out[i][j] = out[i][j] + a * B[t][j]
    return out


def mat_pow(A, e, n):
    d = len(A)
    r = [[Cyc(n, [1 if i == j else 0]) for j in range(d)] for i in range(d)]
    b = A
    while e:
        if e & 1:
            r = mat_mul(r, b, n)
        b = mat_mul(b, b, n)
        e >>= 1
    return r


def check_rep(G, alpha, rep, n):
    """Verify rho(g) rho(h) = alpha(g,h) rho(gh) on all pairs; return violations."""
    bad = 0
    for a in G.elements:
        for b in G.elements:
            L = mat_mul(rep[a], rep[b], n)
            ab = G.mul(a, b)
            coeff = embed(alpha[(a, b)], n)
            for i in range(len(L)):
                for j in range(len(L[0])):
                    if L[i][j] != coeff * rep[ab][i][j]:
                        bad += 1
    return bad


def char_of_rep(G, rep, n):
    out = {}
    for g in G.elements:
        M = rep[g]
        s = Cyc(n, [0])
        for i in range(len(M)):
            s = s + M[i][i]
        out[g] = s
    return out


def entry_span_rank(G, reps, n):
    """Rank over Q(zeta_n) of the span of all matrix-entry functions of reps."""
    funcs = []
    for _, deg, rep in reps:
        for i in range(deg):
            for j in range(deg):
                funcs.append([rep[g][i][j] for g in G.elements])
    return rank_cyc(funcs, n)


def _select_twists(G, base_rep, genuine_chars, alpha, n, expected):
    """Twist base_rep by genuine characters and pick first occurrence of each character."""
    seen = {}
    for cname, chi in genuine_chars:
        rep = {}
        for g in G.elements:
            c = embed(chi[g], n)
            rep[g] = [[c * x for x in row] for row in base_rep[g]]
        key = tuple(char_of_rep(G, rep, n)[g] for g in G.elements)
        if key not in seen:
            seen[key] = (cname, rep)
    reps = [(name, len(rep[G.elements[0]]), rep) for name, rep in seen.values()]
    reps.sort(key=lambda item: item[0])
    if expected is not None and len(reps) != expected:
        raise AssertionError("expected %d inequivalent projective irreps, got %d"
                             % (expected, len(reps)))
    return reps


def _build_abelian_proj(G, m, nn, g1, g2, alpha, n):
    d = len(g1)
    one = Cyc(n, [1])
    zero = Cyc(n, [0])
    I = [[one if i == j else zero for j in range(d)] for i in range(d)]
    P = {(0, 0): I}
    if (1 % m, 0) not in P:
        P[(1 % m, 0)] = g1
    if (0, 1 % nn) not in P:
        P[(0, 1 % nn)] = g2
    queue = [(1 % m, 0), (0, 1 % nn)]
    qi = 0
    while qi < len(queue):
        cur = queue[qi]
        qi += 1
        a1, a2 = cur
        A = P[cur]
        for step, B in (((1, 0), g1), ((0, 1), g2)):
            nxt = ((a1 + step[0]) % m, (a2 + step[1]) % nn)
            if nxt in P:
                continue
            M = mat_mul(A, B, n)
            inv = embed(alpha[(cur, step)], n).inv()
            P[nxt] = [[inv * x for x in row] for row in M]
            queue.append(nxt)
    return {g: P[g] for g in G.elements}


# --- explicit irreps for trivial nonabelian groups ---

def _s3_irreps(n=1):
    G = symmetric3()
    els = G.elements
    one = Cyc(n, [1])
    triv = {g: [[one]] for g in els}

    def sgn(p):
        inv = 0
        for i in range(3):
            for j in range(i + 1, 3):
                if p[i] > p[j]:
                    inv += 1
        return Cyc(n, [-1 if inv % 2 else 1])

    sign = {g: [[sgn(g)]] for g in els}

    def coords(vec):
        return [vec[0], -vec[2]]

    def apply_p(p, vec):
        out = [Fraction(0)] * 3
        for i in range(3):
            out[p[i]] = vec[i]
        return out

    std = {}
    for p in els:
        w1 = [Fraction(1), Fraction(-1), Fraction(0)]
        w2 = [Fraction(0), Fraction(1), Fraction(-1)]
        c1 = coords(apply_p(p, w1))
        c2 = coords(apply_p(p, w2))
        std[p] = [[Cyc(n, [c1[0]]), Cyc(n, [c2[0]])],
                  [Cyc(n, [c1[1]]), Cyc(n, [c2[1]])]]
    return G, [("s3_triv", 1, triv), ("s3_sign", 1, sign), ("s3_std2", 2, std)]


def _d4_triv_irreps(n=1):
    G = dihedral4()
    els = G.elements
    irreps = []
    for er in (1, -1):
        for es in (1, -1):
            rep = {}
            for (k, l) in els:
                rep[(k, l)] = [[Cyc(n, [(er ** k) * (es ** l)])]]
            irreps.append(("d4_1d_%d_%d" % (er, es), 1, rep))
    one = Cyc(n, [1])
    zero = Cyc(n, [0])
    R = [[zero, -one], [one, zero]]
    S = [[one, zero], [zero, -one]]
    rep = {}
    for (k, l) in els:
        rep[(k, l)] = mat_mul(mat_pow(R, k, n), mat_pow(S, l, n), n)
    irreps.append(("d4_std2", 2, rep))
    return G, irreps


def _q8_triv_irreps(field_n=4):
    G = quaternion8()
    els = G.elements
    irreps = []
    zero = Cyc(field_n, [0])
    one = Cyc(field_n, [1])
    # four 1-dim characters (rho(-1) = 1)
    for a in (1, -1):
        for b in (1, -1):
            rep = {}
            for (s, ax) in els:
                if ax == 0:
                    val = 1
                elif ax == 1:
                    val = a
                elif ax == 2:
                    val = b
                else:
                    val = a * b
                rep[(s, ax)] = [[Cyc(field_n, [val])]]
            irreps.append(("q8_1d_%d_%d" % (a, b), 1, rep))
    ii = root_of_unity(4, 1)
    ii = embed(ii, field_n)
    I2 = [[one, zero], [zero, one]]
    Qi = [[ii, zero], [zero, -ii]]
    Qj = [[zero, one], [-one, zero]]
    Qk = mat_mul(Qi, Qj, field_n)
    rep = {}
    for (s, ax) in els:
        B = [I2, Qi, Qj, Qk][ax]
        rep[(s, ax)] = [[embed(s, field_n) * x for x in row] for row in B]
    irreps.append(("q8_std2", 2, rep))
    return G, irreps


def _a4_triv_irreps(field_n=3):
    G = alternating4()
    els = G.elements
    idt = G.id
    V4 = {idt, (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0)}
    x = (1, 2, 0, 3)
    # cosets of V4
    cosets = []
    seen = set()
    for g in els:
        if g in seen:
            continue
        cos = frozenset(G.mul(g, v) for v in V4)
        seen.update(cos)
        cosets.append(cos)
    cid = next(c for c in cosets if idt in c)
    cx = next(c for c in cosets if x in c)
    cx2 = next(c for c in cosets if c not in (cid, cx))
    order_cos = [cid, cx, cx2]

    def cls3(g):
        for i, c in enumerate(order_cos):
            if g in c:
                return i
        raise ValueError

    w3 = embed(root_of_unity(3, 1), field_n)
    irreps = []
    for k in range(3):
        rep = {}
        for g in els:
            val = w3 ** (k * cls3(g)) if k else Cyc(field_n, [1])
            rep[g] = [[val]]
        irreps.append(("a4_1d_%d" % k, 1, rep))
    # 3-dim standard rep on sum-zero subspace of C^4
    def coords(vec):
        return [vec[0], vec[0] + vec[1], vec[0] + vec[1] + vec[2]]

    def apply_p(p, vec):
        out = [Fraction(0)] * 4
        for i in range(4):
            out[p[i]] = vec[i]
        return out

    ws = [[Fraction(1), Fraction(-1), Fraction(0), Fraction(0)],
          [Fraction(0), Fraction(1), Fraction(-1), Fraction(0)],
          [Fraction(0), Fraction(0), Fraction(1), Fraction(-1)]]
    std = {}
    for p in els:
        cols = [coords(apply_p(p, w)) for w in ws]
        std[p] = [[Cyc(field_n, [cols[j][i]]) for j in range(3)] for i in range(3)]
    irreps.append(("a4_std3", 3, std))
    return G, irreps


# --- nontrivial cocycle records (derived from projective representations) ---

def _cocycle_from_rep(G, rep, n):
    alpha = {}
    for a in G.elements:
        for b in G.elements:
            ab = G.mul(a, b)
            M = mat_mul(rep[a], rep[b], n)
            val = None
            for i in range(len(M)):
                for j in range(len(M[0])):
                    if not rep[ab][i][j].is_zero():
                        val = M[i][j] / rep[ab][i][j]
                        break
                if val is not None:
                    break
            if val is None:
                raise AssertionError("rep product cannot determine scalar")
            for i in range(len(M)):
                for j in range(len(M[0])):
                    if M[i][j] != val * rep[ab][i][j]:
                        raise AssertionError("cocycle scalar check failed")
            alpha[(a, b)] = val
    return alpha


def _d4_nontrivial_record():
    n = 8
    G = dihedral4()
    z = root_of_unity(8, 1)
    zero = Cyc(n, [0])
    one = Cyc(n, [1])
    S = [[zero, one], [one, zero]]
    R1 = [[z, zero], [zero, z.inv()]]
    R3 = [[z ** 3, zero], [zero, z ** (-3)]]

    def build(R):
        rep = {}
        for (k, l) in G.elements:
            rep[(k, l)] = mat_mul(mat_pow(R, k, n), mat_pow(S, l, n), n)
        return rep

    rep1 = build(R1)
    rep3 = build(R3)
    alpha = _cocycle_from_rep(G, rep1, n)
    reps = [("d4_spin_k1", 2, rep1), ("d4_spin_k3", 2, rep3)]
    return G, alpha, reps, n


def _a4_nontrivial_record():
    n = 12
    half = Fraction(1, 2)

    def qmul(u, v):
        w1, x1, y1, z1 = u
        w2, x2, y2, z2 = v
        return (w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
                w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2)

    units = [(Fraction(1), Fraction(0), Fraction(0), Fraction(0)),
             (Fraction(0), Fraction(1), Fraction(0), Fraction(0)),
             (Fraction(0), Fraction(0), Fraction(1), Fraction(0)),
             (Fraction(0), Fraction(0), Fraction(0), Fraction(1))]
    qs = set()
    for u in units:
        qs.add(u)
        qs.add(tuple(-c for c in u))
    for s0 in (1, -1):
        for s1 in (1, -1):
            for s2 in (1, -1):
                for s3 in (1, -1):
                    qs.add((Fraction(s0) * half, Fraction(s1) * half,
                            Fraction(s2) * half, Fraction(s3) * half))
    qs = sorted(qs)

    def neg(q):
        return tuple(-c for c in q)

    seen = set()
    classes = []
    for q in qs:
        if q in seen:
            continue
        cl = frozenset([q, neg(q)])
        seen.add(q)
        seen.add(neg(q))
        classes.append(cl)
    classes = sorted(classes, key=lambda c: min(c))
    cls_index = {c: i for i, c in enumerate(classes)}

    def cls_of(q):
        return cls_index[frozenset([q, neg(q)])]

    def cls_mul(ci, cj):
        return cls_of(qmul(min(classes[ci]), min(classes[cj])))

    id_cls = cls_of((Fraction(1), Fraction(0), Fraction(0), Fraction(0)))

    def order(ci):
        k = 1
        c = ci
        while c != id_cls:
            c = cls_mul(c, ci)
            k += 1
            if k > 24:
                raise AssertionError("class order overflow")
        return k

    A = alternating4()
    elsA = A.elements
    x = (1, 2, 0, 3)

    def ginv(g):
        for h in elsA:
            if A.mul(g, h) == A.id:
                return h
        raise ValueError

    y = None
    for e in elsA:
        if e in (A.id, x, A.mul(x, x)):
            continue
        if A.mul(e, A.mul(e, e)) == A.id and A.mul(A.mul(x, e), A.mul(x, e)) == A.id:
            y = e
            break
    if y is None:
        raise AssertionError("no second order-3 generator")
    xinv = ginv(x)
    yinv = ginv(y)

    def clsinv(ci):
        for j in range(12):
            if cls_mul(ci, j) == id_cls:
                return j
        raise AssertionError("no coset inverse")

    cand = [i for i in range(12) if order(i) == 3]
    c3 = cand[0]
    c3b = None
    for j in cand:
        if j == c3:
            continue
        if order(cls_mul(c3, j)) == 2:
            c3b = j
            break
    if c3b is None:
        raise AssertionError("no coset pair")
    cmap = {x: c3, y: c3b, xinv: clsinv(c3), yinv: clsinv(c3b)}
    mapping = {A.id: id_cls}
    queue = [A.id]
    qi = 0
    while qi < len(queue):
        g = queue[qi]
        qi += 1
        for h, ch in ((x, c3), (y, c3b), (xinv, clsinv(c3)), (yinv, clsinv(c3b))):
            ng = A.mul(g, h)
            nc = cls_mul(mapping[g], ch)
            if ng in mapping:
                if mapping[ng] != nc:
                    raise AssertionError("isomorphism inconsistency")
            else:
                mapping[ng] = nc
                queue.append(ng)
    if len(mapping) != 12:
        raise AssertionError("A4 isomorphism incomplete")

    # 2 x 2 matrices over Q(i) for 1, i, j, k
    one4 = Cyc(4, [1])
    i4 = root_of_unity(4, 1)
    z4 = Cyc(4, [0])
    I2 = [[one4, z4], [z4, one4]]
    Qi = [[i4, z4], [z4, -i4]]
    Qj = [[z4, one4], [-one4, z4]]
    Qk = mat_mul(Qi, Qj, 4)

    def qmat(q):
        w, xx, yy, zz = q
        M = [[z4, z4], [z4, z4]]
        for coef, B in ((w, I2), (xx, Qi), (yy, Qj), (zz, Qk)):
            cf = Cyc(4, [coef])
            for i in range(2):
                for j in range(2):
                    M[i][j] = M[i][j] + cf * B[i][j]
        return M

    rep_of_cls = {ci: min(classes[ci]) for ci in range(12)}
    rep_of_cls[id_cls] = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
    U = {}
    for a in elsA:
        M4 = qmat(rep_of_cls[mapping[a]])
        U[a] = [[embed(xv, n) for xv in row] for row in M4]
    alpha = _cocycle_from_rep(A, U, n)

    # genuine characters of A4 (quotient by V4 ~= Z3)
    V4 = {A.id, (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0)}
    cosets = []
    seen2 = set()
    for g in elsA:
        if g in seen2:
            continue
        cos = frozenset(A.mul(g, v) for v in V4)
        seen2.update(cos)
        cosets.append(cos)
    cid = next(c for c in cosets if A.id in c)
    cx = next(c for c in cosets if x in c)
    cx2 = next(c for c in cosets if c not in (cid, cx))
    order_cos = [cid, cx, cx2]

    def cl3(g):
        for i, c in enumerate(order_cos):
            if g in c:
                return i
        raise ValueError

    w3 = embed(root_of_unity(3, 1), n)
    reps = [("a4_spin_0", 2, U)]
    for k in (1, 2):
        rep = {}
        for g in elsA:
            chi = w3 ** (k * cl3(g))
            rep[g] = [[chi * xv for xv in row] for row in U[g]]
        reps.append(("a4_spin_%d" % k, 2, rep))
    return A, alpha, reps, n


def _z2z4_nontrivial_record():
    n = 4
    G = abelian2(2, 4)
    z0 = Cyc(n, [0])
    one = Cyc(n, [1])
    X = [[one, z0], [z0, -one]]
    Y = [[z0, one], [one, z0]]
    alpha = {(a, b): (Cyc(n, [-1]) if (a[1] * b[0]) % 2 else Cyc(n, [1]))
             for a in G.elements for b in G.elements}
    base = _build_abelian_proj(G, 2, 4, X, Y, alpha, n)
    i4 = root_of_unity(4, 1)
    chars = []
    for p in (0, 1):
        for q in range(4):
            chi = {g: (Cyc(n, [-1]) ** (p * g[0])) * (i4 ** (q * g[1])) for g in G.elements}
            chars.append(("z2z4_chi_%d_%d" % (p, q), chi))
    reps = _select_twists(G, base, chars, alpha, n, expected=2)
    return G, alpha, reps, n


def _z2z6_nontrivial_record():
    n = 6
    G = abelian2(2, 6)
    z0 = Cyc(n, [0])
    one = Cyc(n, [1])
    X = [[one, z0], [z0, -one]]
    Y = [[z0, one], [one, z0]]
    alpha = {(a, b): (Cyc(n, [-1]) if (a[1] * b[0]) % 2 else Cyc(n, [1]))
             for a in G.elements for b in G.elements}
    base = _build_abelian_proj(G, 2, 6, X, Y, alpha, n)
    w6 = root_of_unity(6, 1)
    chars = []
    for p in (0, 1):
        for q in range(6):
            chi = {g: (Cyc(n, [-1]) ** (p * g[0])) * (w6 ** (q * g[1])) for g in G.elements}
            chars.append(("z2z6_chi_%d_%d" % (p, q), chi))
    reps = _select_twists(G, base, chars, alpha, n, expected=3)
    return G, alpha, reps, n


def _z4z4_records():
    n = 4
    G = abelian2(4, 4)
    els = G.elements
    z0 = Cyc(n, [0])
    one = Cyc(n, [1])
    i4 = root_of_unity(4, 1)
    # trivial
    chars = []
    for p in range(4):
        for q in range(4):
            chi = {g: (i4 ** (p * g[0] + q * g[1])) for g in els}
            chars.append(("z4z4_chi_%d_%d" % (p, q), chi))
    repstriv = [(nm, 1, {g: [[embed(chi[g], n)]] for g in els}) for nm, chi in chars]
    alpha_triv = trivial_cocycle(G, n)
    # w = -1
    X = [[one, z0], [z0, -one]]
    Y = [[z0, one], [one, z0]]
    alpha_m1 = {(a, b): (Cyc(n, [-1]) if (a[1] * b[0]) % 2 else Cyc(n, [1]))
                for a in els for b in els}
    base_m1 = _build_abelian_proj(G, 4, 4, X, Y, alpha_m1, n)
    chars_m1 = []
    for p in range(4):
        for q in range(4):
            chi = {g: (i4 ** (p * g[0] + q * g[1])) for g in els}
            chars_m1.append(("z4z4m1_chi_%d_%d" % (p, q), chi))
    reps_m1 = _select_twists(G, base_m1, chars_m1, alpha_m1, n, expected=4)
    # w = i (clock / shift)
    Zc = [[ (i4 ** k if i == k else z0) for k in range(4)] for i in range(4)]
    Xs = [[(one if (i + 1) % 4 == k else z0) for k in range(4)] for i in range(4)]
    alpha_i = {(a, b): (i4 ** (a[1] * b[0])) for a in els for b in els}
    rep_i = _build_abelian_proj(G, 4, 4, Zc, Xs, alpha_i, n)
    reps_i = [("z4z4_i_std4", 4, rep_i)]
    # conjugate rep for alpha^{-1}
    rep_i_conj = {g: [[x.conj() for x in row] for row in M] for g, M in rep_i.items()}
    return {
        "Z4Z4_triv": (G, alpha_triv, repstriv, None, n),
        "Z4Z4_wm1": (G, alpha_m1, reps_m1, None, n),
        "Z4Z4_wi": (G, alpha_i, reps_i, [("z4z4_i_std4_conj", 4, rep_i_conj)], n),
    }


# ---------------------------------------------------------------------------
# Master catalogue (14 exact records)
# ---------------------------------------------------------------------------

def make_records():
    """Return the declared list of records with exact group, cocycle and reps.

    Each record is a dict with keys: key, G, alpha, field_n, reps_alpha,
    reps_gamma (projective irreps of C^{alpha^{-1}}[G] used in the determinant
    formula; equal to reps_alpha when alpha is real, i.e. alpha == alpha^{-1}),
    and text metadata.
    """
    records = []

    def add(key, G, alpha, reps_alpha, field_n, reps_gamma=None, note=""):
        if reps_gamma is None:
            reps_gamma = reps_alpha
        records.append({
            "key": key, "G": G, "alpha": alpha, "field_n": field_n,
            "reps_alpha": reps_alpha, "reps_gamma": reps_gamma, "note": note,
        })

    # --- order 6 ---
    G = cyclic(6)
    w6 = root_of_unity(6, 1)
    chars = [(f"c6_chi{k}", 1, {g: [[w6 ** (k * g)]] for g in G.elements}) for k in range(6)]
    add("C6_triv", G, trivial_cocycle(G, 6), chars, 6, note="cyclic order 6, trivial cocycle")
    G, reps = _s3_irreps(1)
    add("S3_triv", G, trivial_cocycle(G, 1), reps, 1, note="nonabelian S3, trivial cocycle")

    # --- order 8 ---
    G = abelian2(2, 4)
    i4 = root_of_unity(4, 1)
    chars = []
    for p in (0, 1):
        for q in range(4):
            chi = {g: (Cyc(4, [-1]) ** (p * g[0])) * (i4 ** (q * g[1])) for g in G.elements}
            chars.append((f"z2z4_chi{p}_{q}", 1, {g: [[chi[g]]] for g in G.elements}))
    add("Z2Z4_triv", G, trivial_cocycle(G, 4), chars, 4,
        note="abelian Z2 x Z4, trivial cocycle")
    G, alpha, reps, n = _z2z4_nontrivial_record()
    add("Z2Z4_nontriv", G, alpha, reps, n,
        note="abelian Z2 x Z4, alpha=(-1)^{a2 b1}, blocks M2^2")
    G, reps = _d4_triv_irreps(1)
    add("D4_triv", G, trivial_cocycle(G, 1), reps, 1,
        note="nonabelian D4, trivial cocycle (cross-check with sibling lane)")
    G, alpha, reps, n = _d4_nontrivial_record()
    add("D4_nontriv", G, alpha, reps, n,
        note="nonabelian D4, nontrivial Schur class, blocks M2^2")
    G, reps = _q8_triv_irreps(4)
    add("Q8_triv", G, trivial_cocycle(G, 4), reps, 4,
        note="nonabelian Q8, trivial cocycle, quaternionic std2 over Q(i)")

    # --- order 12 ---
    G, reps = _a4_triv_irreps(3)
    add("A4_triv", G, trivial_cocycle(G, 3), reps, 3,
        note="nonabelian A4, trivial cocycle, blocks C^3 + M3")
    G, alpha, reps, n = _a4_nontrivial_record()
    add("A4_nontriv", G, alpha, reps, n,
        note="nonabelian A4, nontrivial Schur class from SL(2,3)/2T, blocks M2^3")
    G = abelian2(2, 6)
    w6 = root_of_unity(6, 1)
    chars = []
    for p in (0, 1):
        for q in range(6):
            chi = {g: (Cyc(6, [-1]) ** (p * g[0])) * (w6 ** (q * g[1])) for g in G.elements}
            chars.append((f"z2z6_chi{p}_{q}", 1, {g: [[chi[g]]] for g in G.elements}))
    add("Z2Z6_triv", G, trivial_cocycle(G, 6), chars, 6,
        note="abelian Z2 x Z6, trivial cocycle")
    G, alpha, reps, n = _z2z6_nontrivial_record()
    add("Z2Z6_nontriv", G, alpha, reps, n,
        note="abelian Z2 x Z6, alpha=(-1)^{a2 b1}, blocks M2^3")

    # --- order 16 ---
    z44 = _z4z4_records()
    G, alpha, reps, reps_gamma, n = z44["Z4Z4_triv"]
    add("Z4Z4_triv", G, alpha, reps, n, reps_gamma,
        note="abelian Z4^2, trivial cocycle")
    G, alpha, reps, _, n = z44["Z4Z4_wm1"]
    add("Z4Z4_wm1", G, alpha, reps, n, note="abelian Z4^2, alpha=(-1)^{a2 b1}, blocks M2^4")
    G, alpha, reps, reps_gamma, n = z44["Z4Z4_wi"]
    add("Z4Z4_wi", G, alpha, reps, n, reps_gamma,
        note="abelian Z4^2, alpha=i^{a2 b1}, nondegenerate, block M4")

    return records


# ---------------------------------------------------------------------------
# Tensors T_{G,alpha} (4-party) and A_{G,alpha} (3-party)
# ---------------------------------------------------------------------------

def tensor_T(G, alpha, field_n):
    out = []
    for a in G.elements:
        for b in G.elements:
            c = G.mul(a, b)
            out.append(((a, b, c, G.inv(c)), embed(alpha[(a, b)], field_n)))
    return out


def tensor_A(G, alpha, field_n):
    out = []
    for a in G.elements:
        for b in G.elements:
            c = G.mul(a, b)
            out.append(((a, b, c), embed(alpha[(a, b)], field_n)))
    return out


def _conj_field(x, n):
    return embed(x, n).conj() if n > 1 else embed(x, n)


def _union_find_components(items, other_to_items):
    parent = {x: x for x in items}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for items_list in other_to_items.values():
        first = items_list[0]
        for x in items_list[1:]:
            union(first, x)
    comp = {}
    for x in items:
        comp.setdefault(find(x), []).append(x)
    return list(comp.values())


def cut_gram_report(tensor, dims, mask, field_n):
    """Exact Gram block decomposition, rank, and flatness for one labelled cut."""
    n = len(dims)
    left_pos = [i for i in range(n) if (mask >> i) & 1]
    right_pos = [i for i in range(n) if not ((mask >> i) & 1)]
    left_counts = {}
    right_counts = {}
    entries = []
    for key, coeff in tensor:
        lk = tuple(key[i] for i in left_pos)
        rk = tuple(key[i] for i in right_pos)
        left_counts[lk] = left_counts.get(lk, 0) + 1
        right_counts[rk] = right_counts.get(rk, 0) + 1
        entries.append((lk, rk, coeff))
    gram_on_left = len(left_counts) <= len(right_counts)
    if gram_on_left:
        items = sorted(left_counts.keys())
        per_item = {x: {} for x in items}
        other_to_items = {}
        for lk, rk, coeff in entries:
            per_item[lk][rk] = per_item[lk].get(rk, Cyc(field_n, [0])) + coeff
            other_to_items.setdefault(rk, []).append(lk)
    else:
        items = sorted(right_counts.keys())
        per_item = {x: {} for x in items}
        other_to_items = {}
        for lk, rk, coeff in entries:
            per_item[rk][lk] = per_item[rk].get(lk, Cyc(field_n, [0])) + coeff
            other_to_items.setdefault(lk, []).append(rk)
    comps = _union_find_components(items, other_to_items)
    norm_sq = Cyc(field_n, [0])
    for _, _, c in entries:
        norm_sq = norm_sq + c * c.conj()
    block_info = []
    total_rank = 0
    max_block = 0
    local_flat = True
    for comp in comps:
        comp = sorted(comp)
        k = len(comp)
        max_block = max(max_block, k)
        K = [[Cyc(field_n, [0])] * k for _ in range(k)]
        for i in range(k):
            di = per_item[comp[i]]
            for j in range(k):
                dj = per_item[comp[j]]
                keys = di.keys() if len(di) <= len(dj) else dj.keys()
                s = Cyc(field_n, [0])
                for y in keys:
                    if y in di and y in dj:
                        s = s + di[y] * _conj_field(dj[y], field_n)
                K[i][j] = s
        rk = rank_cyc(K, field_n)
        total_rank += rk
        trace = Cyc(field_n, [0])
        for i in range(k):
            trace = trace + K[i][i]
        flat = True
        if rk == 0:
            flat = trace.is_zero()
        else:
            lam = trace / Cyc(field_n, [rk])
            K2 = mat_mul(K, K, field_n)
            for i in range(k):
                for j in range(k):
                    if K2[i][j] != lam * K[i][j]:
                        flat = False
        if not flat:
            local_flat = False
        block_info.append((k, rk, flat, trace))
    # global flat eigenvalue check: every block eigenvalue equals norm_sq/total_rank
    flat_eigen_ok = True
    if total_rank > 0:
        target = norm_sq / Cyc(field_n, [total_rank])
        total_trace = Cyc(field_n, [0])
        for k, rk, flat, trace in block_info:
            total_trace = total_trace + trace
            if rk > 0:
                if trace / Cyc(field_n, [rk]) != target:
                    flat_eigen_ok = False
        if total_trace != norm_sq:
            flat_eigen_ok = False
    all_flat = local_flat and flat_eigen_ok
    return {
        "mask": mask,
        "left_parties": left_pos,
        "right_parties": right_pos,
        "gram_on_left": gram_on_left,
        "num_components": len(comps),
        "max_block_size": max_block,
        "rank": total_rank,
        "flat": all_flat,
        "flat_eigen_ok": flat_eigen_ok,
        "block_sizes": [b[0] for b in block_info],
        "block_ranks": [b[1] for b in block_info],
        "norm_sq": cyc_str(norm_sq),
    }


def full_profile_report(tensor, dims, field_n):
    n = len(dims)
    full = (1 << n) - 1
    cuts = {}
    for mask in range(1, full):
        cuts[mask] = cut_gram_report(tensor, dims, mask, field_n)
    # complement reciprocity: ranks and flatness agree
    recip = True
    for mask in range(1, full):
        cm = full ^ mask
        if cuts[mask]["rank"] != cuts[cm]["rank"]:
            recip = False
        if cuts[mask]["flat"] != cuts[cm]["flat"]:
            recip = False
    canonical_masks = [m for m in range(1, full) if m & 1]
    canonical = [cuts[m]["rank"] for m in canonical_masks]
    singleton_ok = True
    for i in range(n):
        m = 1 << i
        if cuts[m]["rank"] != dims[i] or not cuts[m]["flat"]:
            singleton_ok = False
    connected = all(cuts[m]["rank"] > 1 for m in range(1, full))
    # expected flat condition: every block eigenvalue equals norm_sq / rank
    all_flat = all(cuts[m]["flat"] for m in cuts)
    return {
        "masks": sorted(cuts.keys()),
        "cuts": {str(m): cuts[m] for m in sorted(cuts.keys())},
        "canonical_masks": canonical_masks,
        "canonical_ranks": canonical,
        "complement_pair_consistent": recip,
        "balanced": singleton_ok,
        "concise": singleton_ok,
        "connected": connected,
        "all_flat": all_flat,
    }


# ---------------------------------------------------------------------------
# Twisted group algebra centre, degree multisets, PT rank
# ---------------------------------------------------------------------------

def centre_dim(G, alpha, field_n):
    d = G.d
    els = G.elements
    zero = Cyc(field_n, [0])
    rows = []
    for h in els:
        hi = G.inv(h)
        for k in els:
            row = [zero] * d
            g1 = G.mul(k, hi)
            i1 = G.index[g1]
            row[i1] = row[i1] + embed(alpha[(g1, h)], field_n)
            g2 = G.mul(hi, k)
            i2 = G.index[g2]
            row[i2] = row[i2] - embed(alpha[(h, g2)], field_n)
            rows.append(row)
    return d - rank_cyc(rows, field_n)


def degree_multisets(d, t):
    """All nondecreasing t-tuples of positive ints with sum of squares d."""
    res = []

    def rec(rem, last, cur):
        if len(cur) == t:
            if rem == 0:
                res.append(tuple(cur))
            return
        slots = t - len(cur)
        x = last
        while x * x <= rem:
            # remaining slots need at least x^2 each
            if rem - x * x >= (slots - 1) * x * x:
                rec(rem - x * x, x, cur + [x])
            x += 1

    rec(d, 1, [])
    return res


def alpha_gaussian_pair(x, field_n):
    """Map a unit-modulus alpha value (in our records) to a Gaussian integer pair."""
    x = embed(x, field_n)
    if x.n == 4:
        if all(c.denominator == 1 for c in x.v):
            return (int(x.v[0]), int(x.v[1]))
        raise AssertionError("alpha value is not a Gaussian integer")
    # fields 1,3,6,8,12 in this lane have rational alpha values +-1
    for q in (Fraction(1), Fraction(-1)):
        if x == Cyc(field_n, [q]):
            return (int(q), 0)
    raise AssertionError("alpha value not (+-1 or +-i): %r" % (x,))


def pt_matrix_gauss(G, alpha, field_n):
    """Gaussian-integer matrix of rho_{01}^{T_1} for T_{G,alpha}."""
    d = G.d
    els = G.elements
    N = d * d
    M = [[(0, 0)] * N for _ in range(N)]
    for ia, a in enumerate(els):
        for iy, y in enumerate(els):
            row = ia * d + iy
            for r in els:
                ap = G.mul(a, r)
                z = G.mul(r, y)
                col = G.index[ap] * d + G.index[z]
                za = embed(alpha[(a, z)], field_n)
                zb = embed(alpha[(ap, y)], field_n).conj() if field_n > 1 else embed(alpha[(ap, y)], field_n)
                ga = alpha_gaussian_pair(za, field_n)
                gb = alpha_gaussian_pair(zb, field_n)
                re = ga[0] * gb[0] - ga[1] * gb[1]
                im = ga[0] * gb[1] + ga[1] * gb[0]
                M[row][col] = (re, im)
    return M


def pt_rank_exact(G, alpha, field_n):
    M = pt_matrix_gauss(G, alpha, field_n)
    N = len(M)
    need_im = any(b != 0 for row in M for (a, b) in row)
    if not need_im:
        A = [[a for (a, b) in row] for row in M]
        return rank_int(A)
    R = [[0] * (2 * N) for _ in range(2 * N)]
    for i in range(N):
        for j in range(N):
            a, b = M[i][j]
            if a or b:
                R[2 * i][2 * j] = a
                R[2 * i][2 * j + 1] = -b
                R[2 * i + 1][2 * j] = b
                R[2 * i + 1][2 * j + 1] = a
    rk = rank_int(R)
    if rk % 2:
        raise AssertionError("realified rank not even")
    return rk // 2


# ---------------------------------------------------------------------------
# GF(2) cocycle cohomology linear algebra
# ---------------------------------------------------------------------------

def _rref_gf2_rows(rows, nvars):
    """Return rank and reduced row-echelon pivot columns for GF(2) bitmask rows."""
    basis = {}
    rank = 0
    for row in rows:
        x = row
        while x:
            b = x.bit_length() - 1
            if b in basis:
                x ^= basis[b]
            else:
                basis[b] = x
                rank += 1
                break
    return rank, basis


def _in_gf2_span(vec, basis):
    x = vec
    while x:
        b = x.bit_length() - 1
        if b in basis:
            x ^= basis[b]
        else:
            return False
    return True


def gf2_cohomology(G):
    """Exact GF(2) cocycle/coboundary dimensions and 2-torsion image dimension."""
    els = G.elements
    idt = G.id
    d = G.d
    free_pairs = [(a, b) for a in els if a != idt for b in els if b != idt]
    var = {pair: i for i, pair in enumerate(free_pairs)}
    nvars = len(free_pairs)

    def qvar(a, b):
        if a == idt or b == idt:
            return None
        return var[(a, b)]

    rows = []
    for a in els:
        for b in els:
            for c in els:
                row = 0
                terms = [(a, b), (G.mul(a, b), c), (b, c), (a, G.mul(b, c))]
                for pair in terms:
                    idx = qvar(pair[0], pair[1])
                    if idx is not None:
                        row ^= (1 << idx)
                if row:
                    rows.append(row)
    rank_z, basis_z = _rref_gf2_rows(rows, nvars)
    dim_z2 = nvars - rank_z

    # coboundaries delta f(a,b) = f(a)+f(b)+f(a+b), f(1)=0
    fvars = [g for g in els if g != idt]
    findex = {g: i for i, g in enumerate(fvars)}
    nf = len(fvars)
    b_rows = []
    for a in els:
        for b in els:
            row = 0
            for g in (a, b, G.mul(a, b)):
                if g != idt:
                    row ^= (1 << findex[g])
            b_rows.append(row)
    rank_b, basis_b = _rref_gf2_rows(b_rows, nf)
    dim_b2 = rank_b
    dim_hom = nf - rank_b

    dim_h2 = dim_z2 - dim_b2
    image_dim = dim_h2 - dim_hom
    out = {
        "group": G.name,
        "order": d,
        "free_cocycle_bits": nvars,
        "dim_Z2_f2": dim_z2,
        "dim_B2_f2": dim_b2,
        "dim_H2_f2": dim_h2,
        "dim_Hom_G_F2": dim_hom,
        "image_2torsion_dim": image_dim,
        "plus_minus_one_classes": 1 << image_dim,
        "count_Z2_f2": 1 << dim_z2,
    }
    # check a given +-1 cocycle against B^2
    out["_basis_b"] = basis_b
    out["_findex"] = findex
    return out


def cocycle_is_coboundary_mod2(G, alpha, field_n, basis_b, findex):
    """Check whether a +-1-valued cocycle is a GF(2) coboundary."""
    vec = 0
    for (a, b), val in alpha.items():
        if a == G.id or b == G.id:
            continue
        g = alpha_gaussian_pair(val, field_n)
        if g[1] != 0:
            return None
        if g[0] == -1:
            idx = findex_pair_index(G, a, b)
            # index in free_pairs order used by gf2_cohomology
            vec ^= (1 << idx)
    return _in_gf2_span(vec, basis_b)


def findex_pair_index(G, a, b):
    # reconstruct deterministic index matching gf2_cohomology's free_pairs order
    idx = 0
    idt = G.id
    for x in G.elements:
        if x == idt:
            continue
        for y in G.elements:
            if y == idt:
                continue
            if x == a and y == b:
                return idx
            idx += 1
    raise KeyError((a, b))


# ---------------------------------------------------------------------------
# Determinant formula pieces and factor pattern helpers
# ---------------------------------------------------------------------------

def inversion_sign(G):
    els = G.elements
    perm = [G.index[G.inv(g)] for g in els]
    seen = [False] * len(els)
    sign = 1
    for i in range(len(els)):
        if not seen[i]:
            j = i
            ln = 0
            while not seen[j]:
                seen[j] = True
                j = perm[j]
                ln += 1
            if ln % 2 == 0:
                sign = -sign
    return sign


def diag_alpha_product(G, alpha, field_n):
    prod = Cyc(field_n, [1])
    for b in G.elements:
        prod = prod * embed(alpha[(b, G.inv(b))], field_n)
    return prod


def determinant_formula_probe(G, alpha, reps_gamma, field_n, probe):
    """Evaluate det(M_lambda) and the twisted Frobenius block-product RHS."""
    els = G.elements
    lam = {g: Cyc(field_n, [x]) for g, x in zip(els, probe)}
    d = G.d
    M = [[lam[G.mul(a, b)] * embed(alpha[(a, b)], field_n) for b in els] for a in els]
    DM = det_cyc(M, field_n)
    gamma = {pair: embed(val, field_n).inv() for pair, val in alpha.items()}
    N = []
    for a in els:
        row = []
        for b in els:
            g = G.mul(a, G.inv(b))
            row.append(lam[g] * gamma[(g, b)])
        N.append(row)
    DN = det_cyc(N, field_n)
    eps = inversion_sign(G)
    prod = diag_alpha_product(G, alpha, field_n)
    block_prod = Cyc(field_n, [1])
    reps_check_bad = 0
    for name, deg, rep in reps_gamma:
        reps_check_bad += check_rep(G, gamma, rep, field_n)
        Z = [[Cyc(field_n, [0])] * deg for _ in range(deg)]
        for g in els:
            for i in range(deg):
                for j in range(deg):
                    Z[i][j] = Z[i][j] + lam[g] * rep[g][i][j]
        block_prod = block_prod * (det_cyc(Z, field_n) ** deg)
    rhs = Cyc(field_n, [eps]) * prod * block_prod
    mid = Cyc(field_n, [eps]) * prod * DN
    return {
        "probe": list(probe),
        "det_slice_pencil": cyc_str(DM),
        "det_regular_alpha_inv": cyc_str(DN),
        "eps": eps,
        "diag_alpha_product": cyc_str(prod),
        "block_product_rhs": cyc_str(rhs),
        "mid_identity_holds": (DM == mid),
        "full_identity_holds": (DM == rhs),
        "gamma_rep_violations": reps_check_bad,
    }


def quadratic_form_rank(G, rep, field_n):
    """Symmetric coefficient matrix of Q(lambda)=det(sum_g lambda_g rep[g])."""
    els = G.elements
    d = G.d
    deg = len(rep[els[0]])
    proto = [[Cyc(field_n, [0])] * deg for _ in range(deg)]
    zero_vec = [Cyc(field_n, [0])] * d

    def Q_terms(indices_coeffs):
        Z = [[Cyc(field_n, [0])] * deg for _ in range(deg)]
        for idx, coef in indices_coeffs:
            g = els[idx]
            for i in range(deg):
                for j in range(deg):
                    Z[i][j] = Z[i][j] + Cyc(field_n, [coef]) * rep[g][i][j]
        return det_cyc(Z, field_n)

    # Q(lambda) = sum_{i<=j} c_{ij} lambda_i lambda_j (deg=2 homogeneous)
    coeffs = {}
    for i in range(d):
        coeffs[(i, i)] = Q_terms([(i, 1)])
    for i in range(d):
        for j in range(i + 1, d):
            v = Q_terms([(i, 1), (j, 1)])
            diag_part = coeffs[(i, i)] + coeffs[(j, j)]
            coeffs[(i, j)] = (v - diag_part)  # coefficient of lambda_i lambda_j
    # symmetric matrix S with S_ii = c_ii, S_ij = c_ij/2
    S = [[Cyc(field_n, [0])] * d for _ in range(d)]
    for i in range(d):
        S[i][i] = coeffs[(i, i)]
    for i in range(d):
        for j in range(i + 1, d):
            half = coeffs[(i, j)] / Cyc(field_n, [2])
            S[i][j] = half
            S[j][i] = half
    rk = rank_cyc(S, field_n)
    # coefficient vector for distinctness (off-diagonal cross terms and diagonal)
    vec = [coeffs[(i, j)] for i in range(d) for j in range(i, d)]
    return rk, vec


def vecs_proportional_up_to_scalar(vecs, field_n):
    """Check pairwise non-proportionality of a list of coefficient vectors."""
    pairs_ok = True
    for i in range(len(vecs)):
        for j in range(i + 1, len(vecs)):
            # find first nonzero coordinate in vecs[i], scale vecs[j] and compare
            a = vecs[i]
            b = vecs[j]
            pivot = None
            for k in range(len(a)):
                if not a[k].is_zero() and not b[k].is_zero():
                    pivot = k
                    break
            if pivot is None:
                # supports disjoint -> not proportional (both nonzero vectors)
                continue
            ratio = b[pivot] / a[pivot]
            prop = all(b[k] == ratio * a[k] for k in range(len(a)))
            if prop:
                pairs_ok = False
    return pairs_ok


def gcd_int_list(vals):
    g = 0
    for v in vals:
        g = gcd_int(g, v)
    return g


def alder_strassen_window(degrees):
    """Exact rank window from Alder-Strassen plus known M1/M2/M3/M4 bounds."""
    d = sum(x * x for x in degrees)
    t = len(degrees)
    lower = 2 * d - t
    # exact/known small block ranks: R(M_1)=1, R(M_2)=7; upper M_3<=27, M_4<=49
    upper = 0
    for x in degrees:
        if x == 1:
            upper += 1
        elif x == 2:
            upper += 7
        elif x == 3:
            upper += 27
        elif x == 4:
            upper += 49
        else:
            upper += x ** 3
    return {"dim": d, "centre_t": t, "alder_strassen_lower": lower,
            "upper": upper, "exact": lower == upper}


# ---------------------------------------------------------------------------
# Small finite field-generated shapes used across sections
# ---------------------------------------------------------------------------

def mat_identity(d, n):
    return [[Cyc(n, [1 if i == j else 0]) for j in range(d)] for i in range(d)]


def beta_radical_report(G, alpha, field_n):
    """For any finite G compute beta(a,b)=alpha(a,b)/alpha(b,a) and its radical.

    For finite abelian G, beta is an alternating bicharacter whose radical size
    determines the Wedderburn blocks: |R| copies of M_{sqrt(|G|/|R|)}(C).
    For nonabelian G the radical is recorded as data only (no block formula).
    """
    els = G.elements
    vals = set()
    for a in els:
        for b in els:
            beta = embed(alpha[(a, b)], field_n) / embed(alpha[(b, a)], field_n)
            vals.add(cyc_str(beta))
    radical = []
    for a in els:
        ok = True
        for b in els:
            beta = embed(alpha[(a, b)], field_n) / embed(alpha[(b, a)], field_n)
            if not (beta == Cyc(field_n, [1])):
                ok = False
                break
        if ok:
            radical.append(a)
    return {
        "radical_size": len(radical),
        "nondegenerate": len(radical) == 1,
        "nontrivial_beta": len(radical) < G.d,
        "distinct_beta_values": len(vals),
        "radical_elements": [str(x) for x in radical],
    }


def inverse_cocycle(alpha, field_n):
    return {pair: embed(val, field_n).inv() for pair, val in alpha.items()}
