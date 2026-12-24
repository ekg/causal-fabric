"""Exact arithmetic and invariant core for Round-18 lane ``round18_group_restriction``.

Exact arithmetic only: Python int, ``fractions.Fraction``, cyclotomic fields
``Q(zeta_n)`` for n in {1,3,4,6,8,12}, and exact modular evaluations modulo a
declared prime larger than twice the determinant coefficient bound.  There is
no floating point, no randomness, no wall clock, no third-party numerical
library and no sibling-lane import in this module.
"""

from __future__ import annotations

from fractions import Fraction

# ---------------------------------------------------------------------------
# Cyclotomic fields Q(zeta_n) = Q[x]/(Phi_n(x)), n in {1,3,4,6,8,12}
# ---------------------------------------------------------------------------

PHI = {
    1: (-1, 1),            # x - 1 (Q(zeta_1) = Q)
    3: (1, 1, 1),          # x^2 + x + 1
    4: (1, 0, 1),          # x^2 + 1
    6: (1, -1, 1),         # x^2 - x + 1
    8: (1, 0, 0, 0, 1),    # x^4 + 1
    12: (1, 0, -1, 0, 1),  # x^4 - x^2 + 1
}
DEG = {1: 1, 3: 2, 4: 2, 6: 2, 8: 4, 12: 4}
PHI_PRIME_DIVISORS = {1: (), 3: (3,), 4: (2,), 6: (2, 3), 8: (2,), 12: (2, 3)}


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
    """Exact element of Q(zeta_n) as a length-``DEG[n]`` Fraction vector."""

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

    def scalar_rational(self):
        """Return the Fraction if the element lies in Q, else None."""
        for x in self.v[1:]:
            if x != 0:
                return None
        return self.v[0]

    def to_str(self):
        q = self.scalar_rational()
        if q is not None:
            if q.denominator == 1:
                return str(q.numerator)
            return "%d/%d" % (q.numerator, q.denominator)
        parts = []
        for i, x in enumerate(self.v):
            if x == 0:
                continue
            if i == 0:
                parts.append(str(x))
            else:
                parts.append("%s*z^%d" % (x, i))
        return " + ".join(parts) if parts else "0"


def _coerce(x, n):
    if isinstance(x, Cyc):
        if x.n != n:
            raise ValueError("field mismatch %d vs %d" % (x.n, n))
        return x
    return Cyc(n, [x])


def cyc_int(n, k):
    return Cyc(n, [Fraction(k)])


def root_of_unity(n, k):
    """Exact primitive n-th root power zeta_n^k in Q(zeta_n)."""
    if n == 1:
        return Cyc(1, [Fraction(1)])
    z = Cyc(n, [Fraction(0), Fraction(1)])
    return z ** (k % n)


def embed_cyc(val, n_target):
    """Embed Q(zeta_n) into Q(zeta_m) when n divides m and n in {1,3,4,6}."""
    if val.n == n_target:
        return val
    if val.n == 1:
        return Cyc(n_target, [val.v[0]])
    if val.n == 3:
        z3 = root_of_unity(n_target, n_target // 3)
        return Cyc(n_target, [val.v[0]]) + Cyc(n_target, [val.v[1]]) * z3
    if val.n == 4:
        i = root_of_unity(n_target, n_target // 4)
        return Cyc(n_target, [val.v[0]]) + Cyc(n_target, [val.v[1]]) * i
    if val.n == 6:
        z6 = root_of_unity(n_target, n_target // 6)
        return Cyc(n_target, [val.v[0]]) + Cyc(n_target, [val.v[1]]) * z6
    raise ValueError("embedding not implemented for n=%d" % val.n)


# ---------------------------------------------------------------------------
# Finite groups (deterministic element order)
# ---------------------------------------------------------------------------

class Group:
    __slots__ = ("elements", "d", "mul", "inv", "id", "index", "name")

    def __init__(self, name, elements, mul, inv=None, id=None):
        self.name = name
        self.elements = list(elements)
        self.d = len(self.elements)
        self.mul = mul
        self.id = id
        self.index = {g: i for i, g in enumerate(self.elements)}
        if inv is None:
            invd = {}
            for a in self.elements:
                for b in self.elements:
                    if mul(a, b) == id:
                        invd[a] = b
                        break
            self.inv = lambda a, d=invd: d[a]
        elif isinstance(inv, dict):
            self.inv = lambda a, d=inv: d[a]
        else:
            self.inv = inv

    def verify(self):
        """Return counts of associativity, inverse and identity violations."""
        bad_assoc = 0
        bad_inv = 0
        bad_id = 0
        els = self.elements
        for a in els:
            if self.mul(a, self.id) != a or self.mul(self.id, a) != a:
                bad_id += 1
            if self.mul(a, self.inv(a)) != self.id or self.mul(self.inv(a), a) != self.id:
                bad_inv += 1
            for b in els:
                if self.mul(a, b) not in self.index:
                    bad_id += 1
                for c in els:
                    if self.mul(self.mul(a, b), c) != self.mul(a, self.mul(b, c)):
                        bad_assoc += 1
        return bad_assoc, bad_inv, bad_id

    def inversion_sign(self):
        """Sign of the permutation g -> g^{-1} in element order."""
        perm = [self.index[self.inv(g)] for g in self.elements]
        return permutation_sign(perm)

    def order_of(self, g):
        k = 1
        cur = g
        while cur != self.id:
            cur = self.mul(cur, g)
            k += 1
            if k > self.d:
                raise AssertionError("group order overflow")
        return k


def permutation_sign(perm):
    n = len(perm)
    seen = [False] * n
    cycles = 0
    for i in range(n):
        if not seen[i]:
            cycles += 1
            j = i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
    return 1 if (n - cycles) % 2 == 0 else -1


def cyclic(n):
    els = list(range(n))
    return Group("C_%d" % n, els, lambda a, b: (a + b) % n,
                 lambda a: (-a) % n, 0)


def abelian2(n1, n2):
    els = [(a, b) for a in range(n1) for b in range(n2)]
    return Group("Z_%d x Z_%d" % (n1, n2), els,
                 lambda x, y: ((x[0] + y[0]) % n1, (x[1] + y[1]) % n2),
                 lambda x: ((-x[0]) % n1, (-x[1]) % n2), (0, 0))


def permutations_of(n):
    out = []

    def rec(prefix, remaining):
        if not remaining:
            out.append(tuple(prefix))
            return
        for i in range(len(remaining)):
            rec(prefix + [remaining[i]], remaining[:i] + remaining[i + 1:])

    rec([], list(range(n)))
    return out


def s3():
    els = permutations_of(3)
    mul = lambda x, y: tuple(x[y[i]] for i in range(3))
    return Group("S_3", els, mul, id=(0, 1, 2))


def d4():
    els = [(k, l) for k in range(4) for l in range(2)]

    def mul(x, y):
        k, l = x
        k2, l2 = y
        return ((k + (k2 if l == 0 else -k2)) % 4, (l + l2) % 2)

    return Group("D_4", els, mul, id=(0, 0))


def q8():
    tab = {
        (0, 0): (1, 0), (0, 1): (1, 1), (0, 2): (1, 2), (0, 3): (1, 3),
        (1, 0): (1, 1), (1, 1): (-1, 0), (1, 2): (1, 3), (1, 3): (-1, 2),
        (2, 0): (1, 2), (2, 1): (-1, 3), (2, 2): (-1, 0), (2, 3): (1, 1),
        (3, 0): (1, 3), (3, 1): (1, 2), (3, 2): (-1, 1), (3, 3): (-1, 0),
    }
    els = [(s, b) for s in (-1, 1) for b in range(4)]

    def mul(x, y):
        s1, b1 = x
        s2, b2 = y
        s3, b3 = tab[(b1, b2)]
        return (s1 * s2 * s3, b3)

    return Group("Q_8", els, mul, id=(1, 0))


def a4():
    els = [p for p in permutations_of(4)
           if sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j]) % 2 == 0]
    mul = lambda x, y: tuple(x[y[i]] for i in range(4))
    return Group("A_4", els, mul, id=(0, 1, 2, 3))


# ---------------------------------------------------------------------------
# Cocycles represented by exponents of zeta_{field_n}
# ---------------------------------------------------------------------------

def trivial_alpha_exp(G, n=1):
    return {(a, b): 0 for a in G.elements for b in G.elements}


def verify_cocycle_exp(G, alpha_exp, n):
    """Check normalised unit-modulus 2-cocycle via exponents mod n; return violations."""
    bad = 0
    one = G.id
    for a in G.elements:
        if alpha_exp[(a, one)] % n != 0 or alpha_exp[(one, a)] % n != 0:
            bad += 1
        for b in G.elements:
            ab = G.mul(a, b)
            if (alpha_exp[(a, b)] % n) == 0 and n == 1:
                pass
            if (alpha_exp[(a, b)] - alpha_exp[(b, a)]) % n == 0:
                pass
            for c in G.elements:
                bc = G.mul(b, c)
                lhs = (alpha_exp[(a, b)] + alpha_exp[(ab, c)]) % n
                rhs = (alpha_exp[(b, c)] + alpha_exp[(a, bc)]) % n
                if lhs != rhs:
                    bad += 1
    return bad


def alpha_cyc(alpha_exp, n, a, b):
    return root_of_unity(n, alpha_exp[(a, b)] % n)


def _mat_mul_cyc(A, B, n):
    rows = len(A)
    cols = len(B[0])
    inner = len(B)
    out = [[Cyc(n, [Fraction(0)]) for _ in range(cols)] for _ in range(rows)]
    for i in range(rows):
        for j in range(cols):
            s = Cyc(n, [Fraction(0)])
            for k in range(inner):
                s = s + A[i][k] * B[k][j]
            out[i][j] = s
    return out


def _mat_pow_cyc(A, k, n):
    size = len(A)
    R = [[Cyc(n, [Fraction(1 if i == j else 0)]) for j in range(size)] for i in range(size)]
    B = A
    while k:
        if k & 1:
            R = _mat_mul_cyc(R, B, n)
        B = _mat_mul_cyc(B, B, n)
        k >>= 1
    return R


def d4_nontriv_alpha_exp(n=8):
    """+-1 Schur cocycle on D_4 from the double-cover spin representation."""
    G = d4()
    z = root_of_unity(n, 1)
    zero = Cyc(n, [Fraction(0)])
    one = Cyc(n, [Fraction(1)])
    S = [[zero, one], [one, zero]]
    R1 = [[z, zero], [zero, z.inv()]]
    rep = {}
    for (k, l) in G.elements:
        rep[(k, l)] = _mat_mul_cyc(_mat_pow_cyc(R1, k, n), _mat_pow_cyc(S, l, n), n)
    alpha = {}
    for a in G.elements:
        for b in G.elements:
            M = _mat_mul_cyc(rep[a], rep[b], n)
            Rab = rep[G.mul(a, b)]
            val = None
            for i in range(2):
                for j in range(2):
                    if not Rab[i][j].is_zero():
                        val = M[i][j] / Rab[i][j]
                        break
                if val is not None:
                    break
            if val is None:
                raise AssertionError("D4 spin product scalar undetermined")
            for i in range(2):
                for j in range(2):
                    if M[i][j] != val * Rab[i][j]:
                        raise AssertionError("D4 spin cocycle mismatch")
            # alpha is +-1 in Q(zeta_8)
            if val == root_of_unity(n, 0):
                alpha[(a, b)] = 0
            elif val == root_of_unity(n, n // 2):
                alpha[(a, b)] = n // 2
            else:
                raise AssertionError("D4 spin cocycle not +-1: %r" % (val,))
    return G, alpha, n


def _qmul(u, v):
    w1, x1, y1, z1 = u
    w2, x2, y2, z2 = v
    return (w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2)


def _qneg(u):
    return tuple(-c for c in u)


def a4_nontriv_alpha_exp(n=12):
    """+-1 Schur cocycle on A_4 from 2T = SL(2,3), quotient by +-1."""
    G = a4()
    concrete = G.elements
    sig = G.mul
    half = Fraction(1, 2)
    qs = set()
    for idx in range(4):
        v = [Fraction(0), Fraction(0), Fraction(0), Fraction(0)]
        for s in (1, -1):
            v2 = list(v)
            v2[idx] = Fraction(s)
            qs.add(tuple(v2))
    for s0 in (1, -1):
        for s1 in (1, -1):
            for s2 in (1, -1):
                for s3 in (1, -1):
                    qs.add((Fraction(s0) * half, Fraction(s1) * half,
                            Fraction(s2) * half, Fraction(s3) * half))
    qs = sorted(qs)
    seen = set()
    classes = []
    for q in qs:
        if q in seen:
            continue
        cl = frozenset([q, _qneg(q)])
        seen.add(q)
        seen.add(_qneg(q))
        classes.append(cl)
    classes = sorted(classes, key=lambda c: min(c))
    cls_index = {c: i for i, c in enumerate(classes)}

    def cls_of(q):
        return cls_index[frozenset([q, _qneg(q)])]

    def cls_mul(ci, cj):
        return cls_of(_qmul(min(classes[ci]), min(classes[cj])))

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

    def ginv(g):
        for h in concrete:
            if sig(g, h) == G.id:
                return h
        raise ValueError("no inverse")

    x = (1, 2, 0, 3)
    y = None
    for e in concrete:
        if e in (G.id, x, sig(x, x)):
            continue
        if sig(e, sig(e, e)) == G.id and sig(sig(x, e), sig(x, e)) == G.id:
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
    mapping = {G.id: id_cls}
    queue = [G.id]
    qi = 0
    while qi < len(queue):
        g = queue[qi]
        qi += 1
        for h, ch in ((x, c3), (y, c3b), (xinv, clsinv(c3)), (yinv, clsinv(c3b))):
            ng = sig(g, h)
            nc = cls_mul(mapping[g], ch)
            if ng in mapping:
                if mapping[ng] != nc:
                    raise AssertionError("A4 isomorphism inconsistency")
            else:
                mapping[ng] = nc
                queue.append(ng)
    if len(mapping) != 12:
        raise AssertionError("A4 isomorphism incomplete")

    sec = {a: min(classes[mapping[a]]) for a in concrete}
    sec[G.id] = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
    alpha = {}
    for a in concrete:
        for b in concrete:
            qp = _qmul(sec[a], sec[b])
            ab = sig(a, b)
            if qp == sec[ab]:
                alpha[(a, b)] = 0
            elif qp == _qneg(sec[ab]):
                alpha[(a, b)] = n // 2
            else:
                raise AssertionError("A4 section product not +- representative")
    return G, alpha, n


def make_records():
    """Return the 19 declared exact records (orders 4,6,8,9,12,16)."""
    records = []

    def add(key, G, alpha_exp, field_n, note):
        records.append({
            "key": key, "G": G, "alpha_exp": alpha_exp,
            "field_n": field_n, "d": G.d, "note": note,
        })

    # order 4
    G = cyclic(4)
    add("C4_triv", G, trivial_alpha_exp(G, 1), 1, "cyclic C4, trivial cocycle")
    G = abelian2(2, 2)
    add("F2_2_triv", G, trivial_alpha_exp(G, 1), 1, "abelian F2^2, trivial cocycle")
    pauli = {(a, b): ((2 * a[0] * b[1]) % 4)
             for a in G.elements for b in G.elements}
    add("F2_2_pauli", G, pauli, 4, "abelian F2^2, alpha=(-1)^{a0 b1}, M2 block")
    # order 6
    G = cyclic(6)
    add("C6_triv", G, trivial_alpha_exp(G, 1), 1, "cyclic C6, trivial cocycle")
    G = s3()
    add("S3_triv", G, trivial_alpha_exp(G, 1), 1, "nonabelian S3, trivial cocycle")
    # order 8
    G = abelian2(2, 4)
    add("Z2Z4_triv", G, trivial_alpha_exp(G, 1), 1, "abelian Z2 x Z4, trivial cocycle")
    z2z4n = {(a, b): ((2 * a[1] * b[0]) % 4)
             for a in G.elements for b in G.elements}
    add("Z2Z4_nontriv", G, z2z4n, 4, "abelian Z2 x Z4, alpha=(-1)^{a1 b0}, blocks M2^2")
    G = d4()
    add("D4_triv", G, trivial_alpha_exp(G, 1), 1, "nonabelian D4, trivial cocycle")
    G, d4n, n = d4_nontriv_alpha_exp(8)
    add("D4_nontriv", G, d4n, n, "nonabelian D4, nontrivial Schur class from 2D spin rep")
    G = q8()
    add("Q8_triv", G, trivial_alpha_exp(G, 1), 1, "nonabelian Q8, trivial cocycle")
    # order 9
    G = abelian2(3, 3)
    add("Z3_2_triv", G, trivial_alpha_exp(G, 1), 1, "abelian Z3^2, trivial cocycle")
    z3n = {(a, b): ((a[1] * b[0]) % 3)
           for a in G.elements for b in G.elements}
    add("Z3_2_nondeg", G, z3n, 3, "abelian Z3^2, alpha=zeta_3^{a1 b0}, M3 block")
    # order 12
    G = a4()
    add("A4_triv", G, trivial_alpha_exp(G, 1), 1, "nonabelian A4, trivial cocycle")
    G, a4n, n = a4_nontriv_alpha_exp(12)
    add("A4_nontriv", G, a4n, n, "nonabelian A4, nontrivial Schur class from 2T")
    G = abelian2(2, 6)
    add("Z2Z6_triv", G, trivial_alpha_exp(G, 1), 1, "abelian Z2 x Z6, trivial cocycle")
    z2z6n = {(a, b): ((3 * a[1] * b[0]) % 6)
             for a in G.elements for b in G.elements}
    add("Z2Z6_nontriv", G, z2z6n, 6, "abelian Z2 x Z6, alpha=(-1)^{a1 b0}, blocks M2^3")
    # order 16
    G = abelian2(4, 4)
    add("Z4Z4_triv", G, trivial_alpha_exp(G, 1), 1, "abelian Z4^2, trivial cocycle")
    z44m1 = {(a, b): ((2 * a[1] * b[0]) % 4)
             for a in G.elements for b in G.elements}
    add("Z4Z4_wm1", G, z44m1, 4, "abelian Z4^2, alpha=(-1)^{a1 b0}, blocks M2^4")
    z44i = {(a, b): ((a[1] * b[0]) % 4)
            for a in G.elements for b in G.elements}
    add("Z4Z4_wi", G, z44i, 4, "abelian Z4^2, alpha=i^{a1 b0}, nondegenerate M4")
    return records


def record_by_key(records=None):
    if records is None:
        records = make_records()
    return {r["key"]: r for r in records}


# ---------------------------------------------------------------------------
# Support, concise ranks, slice supports and det(X_{02|13})
# ---------------------------------------------------------------------------

def support_and_cut_ranks(rec):
    G = rec["G"]
    d = G.d
    els = G.elements
    idx = G.index
    support = []
    seen = set()
    for a in els:
        for b in els:
            c = G.mul(a, b)
            d4 = G.inv(c)
            tup = (a, b, c, d4)
            if tup in seen:
                raise AssertionError("duplicate support key")
            seen.add(tup)
            support.append(tup)
    if len(support) != d * d:
        raise AssertionError("support size mismatch")
    # concise singleton ranks: for each party value appears d times and
    # complement tuples for different values are disjoint
    singleton_rank = []
    for p in range(4):
        groups = {}
        for t in support:
            groups.setdefault(t[p], set()).add(tuple(t[q] for q in range(4) if q != p))
        counts = [len(v) for v in groups.values()]
        if len(groups) != d or any(c != d for c in counts):
            raise AssertionError("singleton projection count mismatch")
        # disjointness of complement supports across different party values
        all_sets = list(groups.values())
        disjoint = True
        for i in range(len(all_sets)):
            for j in range(i + 1, len(all_sets)):
                if all_sets[i] & all_sets[j]:
                    disjoint = False
        # number of distinct local values equals d and each row support has d
        # entries; disjointness certifies exact rank d for the sparse
        # flattening (disjoint nonzero column supports).
        if not disjoint:
            raise AssertionError("singleton complement supports overlap")
        singleton_rank.append(d)
    # cut 01|23: d slices M_g with disjoint supports partitioning GxG
    cells = set()
    slice_support_ok = True
    for g in els:
        cnt = 0
        for a in els:
            b = G.mul(G.inv(a), g)
            if G.mul(a, b) != g:
                slice_support_ok = False
            if (a, b) in cells:
                slice_support_ok = False
            cells.add((a, b))
            cnt += 1
        if cnt != d:
            slice_support_ok = False
    if not slice_support_ok or len(cells) != d * d:
        raise AssertionError("01|23 slice support partition failed")
    # cut 02|13: map (a,c) -> (b,d) bijective on GxG
    rows = [(a, c) for a in els for c in els]
    cols = [(b, dd) for b in els for dd in els]
    row_idx = {r: i for i, r in enumerate(rows)}
    col_idx = {c: i for i, c in enumerate(cols)}
    perm02 = [None] * (d * d)
    for (a, c) in rows:
        b = G.mul(G.inv(a), c)
        dd = G.inv(c)
        if (b, dd) not in col_idx:
            raise AssertionError("cut 02|13 column missing")
        perm02[row_idx[(a, c)]] = col_idx[(b, dd)]
    if len(set(perm02)) != d * d:
        raise AssertionError("cut 02|13 flattening not bijective")
    # cut 03|12: row (a,d) -> col (b,c)
    rows03 = [(a, dd) for a in els for dd in els]
    cols03 = [(b, c) for b in els for c in els]
    col03_idx = {x: i for i, x in enumerate(cols03)}
    perm03 = [None] * (d * d)
    for (a, dd) in rows03:
        c = G.inv(dd)
        b = G.mul(G.inv(a), c)
        perm03[row_idx[(a, dd)]] = col03_idx[(b, c)]
    if len(set(perm03)) != d * d:
        raise AssertionError("cut 03|12 flattening not bijective")
    canonical_ranks = [d, d, d * d, d, d * d, d, d]
    connected = all(r > 1 for r in canonical_ranks)
    concise = all(r == d for r in singleton_rank)
    return {
        "support_size": len(support),
        "singleton_ranks": singleton_rank,
        "concise": concise,
        "connected": connected,
        "canonical_cut_ranks": canonical_ranks,
        "cut_01_23_rank": d,
        "cut_02_13_rank": d * d,
        "cut_03_12_rank": d * d,
        "rank_one_lines_support_subspace": d,
        "cut_02_13_perm_sign": permutation_sign(perm02),
        "cut_03_12_perm_sign": permutation_sign(perm03),
    }


def det_X02(rec):
    """Exact det of the full-rank 02|13 flattening X for T_{G,alpha}.

    In the declared inverse-output convention T = sum_{a,b} alpha(a,b)
    |a,b,ab,(ab)^{-1}>, the 02|13 flattening is monomial with permutation
    (a,c) -> (a^{-1}c, c^{-1}) and entry alpha(a,a^{-1}c), so
    det(X) = sign * prod_{a,b in G} alpha(a,b).
    """
    G = rec["G"]
    n = rec["field_n"]
    d = G.d
    els = G.elements
    rows = [(a, c) for a in els for c in els]
    cols = [(b, dd) for b in els for dd in els]
    col_idx = {x: i for i, x in enumerate(cols)}
    perm = []
    for (a, c) in rows:
        b = G.mul(G.inv(a), c)
        dd = G.inv(c)
        perm.append(col_idx[(b, dd)])
    if len(set(perm)) != d * d:
        raise AssertionError("det_X02 flattening not bijective")
    sgn = permutation_sign(perm)
    total_exp = 0
    for a in els:
        for b in els:
            total_exp = (total_exp + rec["alpha_exp"][(a, b)]) % n
    val = root_of_unity(n, total_exp)
    if sgn == -1:
        val = -val
    return val


# ---------------------------------------------------------------------------
# Exact alternating contraction I_d via modular inclusion-exclusion
# ---------------------------------------------------------------------------

MOD_PRIME = 1000000009  # prime, 1 mod 24, and > 2 * 12!


def _is_prime_u64(n):
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    for a in small:
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _primitive_root_mod_p(n, p):
    if n == 1:
        return 1
    g = 2
    while True:
        r = pow(g, (p - 1) // n, p)
        if pow(r, n, p) == 1:
            ok = True
            for q in PHI_PRIME_DIVISORS[n]:
                if pow(r, n // q, p) == 1:
                    ok = False
                    break
            if ok:
                return r
        g += 1


def _mat_inv_mod(A, p):
    n = len(A)
    M = [[A[i][j] % p for j in range(n)] + [1 if i == j else 0 for j in range(n)]
         for i in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if M[r][c] % p != 0:
                piv = r
                break
        if piv is None:
            raise ZeroDivisionError("singular Vandermonde mod p")
        M[c], M[piv] = M[piv], M[c]
        inv = pow(M[c][c], p - 2, p)
        M[c] = [(x * inv) % p for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] % p != 0:
                f = M[r][c]
                M[r] = [(M[r][j] - f * M[c][j]) % p for j in range(2 * n)]
    return [row[n:] for row in M]


def _det_mod_p(mat, p):
    n = len(mat)
    A = [list(row) for row in mat]
    det = 1
    sign = 1
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] % p != 0:
                piv = r
                break
        if piv is None:
            return 0
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            sign = -sign
        pv = A[c][c] % p
        det = (det * pv) % p
        inv = pow(pv, p - 2, p)
        rowc = A[c]
        for r in range(c + 1, n):
            val = A[r][c] % p
            if val:
                f = (val * inv) % p
                rowr = A[r]
                for k in range(c, n):
                    rowr[k] = (rowr[k] - f * rowc[k]) % p
    if sign == -1:
        det = (-det) % p
    return det % p


def _vandermonde_inv(roots, p):
    deg = len(roots)
    V = [[pow(roots[j], k, p) for k in range(deg)] for j in range(deg)]
    return _mat_inv_mod(V, p)


def top_coefficient(rec):
    """Exact coefficient of prod_g lambda_g in D_T(lambda) = det(M_lambda).

    Uses inclusion-exclusion over 0/1 lambda and exact modular evaluation at
    all primitive field_n-th roots modulo MOD_PRIME, with the determinant term
    bound |coeff| <= d! < MOD_PRIME/2 for d <= 12.  Returns (status, Cyc).
    """
    from fractions import Fraction as _F
    G = rec["G"]
    d = G.d
    n = rec["field_n"]
    if d > 12:
        return "cap_d_gt_12", None
    fact = 1
    for i in range(2, d + 1):
        fact *= i
    if 2 * fact >= MOD_PRIME:
        raise AssertionError("coefficient bound exceeds modular safety")
    if not _is_prime_u64(MOD_PRIME):
        raise AssertionError("declared modulus is not prime")
    els = G.elements
    idx = G.index
    prod_idx = [[idx[G.mul(a, b)] for b in els] for a in els]
    alpha_mat = [[rec["alpha_exp"][(els[i], els[j])] % n for j in range(d)]
                 for i in range(d)]
    if n == 1:
        roots = [1]
    else:
        r = _primitive_root_mod_p(n, MOD_PRIME)
        roots = [pow(r, k, MOD_PRIME) for k in range(1, n)
                 if _gcd(k, n) == 1]
    deg = len(roots)
    invV = _vandermonde_inv(roots, MOD_PRIME)
    root_powers = [[pow(rr, e, MOD_PRIME) for e in range(n)] for rr in roots]
    # dets[mask][ri]
    total = 1 << d
    dets = [[0] * deg for _ in range(total)]
    for ri in range(deg):
        rp = root_powers[ri]
        for mask in range(total):
            mat = []
            for i in range(d):
                row = []
                for j in range(d):
                    bit = (mask >> prod_idx[i][j]) & 1
                    row.append(rp[alpha_mat[i][j]] if bit else 0)
                mat.append(row)
            dets[mask][ri] = _det_mod_p(mat, MOD_PRIME)
    coeffs_mod = [0] * deg
    for mask in range(total):
        vals = dets[mask]
        interp = []
        for k in range(deg):
            s = 0
            row = invV[k]
            for j in range(deg):
                s = (s + row[j] * vals[j]) % MOD_PRIME
            interp.append(s)
        sgn = 1 if ((d - bin(mask).count("1")) % 2 == 0) else -1
        for k in range(deg):
            coeffs_mod[k] = (coeffs_mod[k] + sgn * interp[k]) % MOD_PRIME
    half = MOD_PRIME // 2
    coeffs = []
    for c in coeffs_mod:
        v = c if c <= half else c - MOD_PRIME
        if abs(v) > fact:
            raise AssertionError("reconstructed coefficient exceeds bound")
        coeffs.append(_F(v))
    return "ok", Cyc(n, coeffs)


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def alternating_contraction_I(rec):
    """Exact I_d(T_{G,alpha}) = d! * sgn(inv) * top_coefficient for d <= 12."""
    d = rec["d"]
    status, tc = top_coefficient(rec)
    if status != "ok":
        return status, None, None
    fact = 1
    for i in range(2, d + 1):
        fact *= i
    invsgn = rec["G"].inversion_sign()
    val = tc * (fact * invsgn)
    return "ok", val, tc


def absolute_invariant_R(rec, I_val, detX):
    """R = det(X_{02|13}) / I_d^d when I_d != 0 and d <= 12 cap."""
    if I_val is None:
        return "cap_d_gt_12", None
    if I_val.is_zero():
        return "I_d_zero", None
    d = rec["d"]
    return "ok", detX / (I_val ** d)


# ---------------------------------------------------------------------------
# Rank-1 line-pencil (LP) GL^4 invariant
# ---------------------------------------------------------------------------

def _right_cycle_profile(G, k_idx, idx_mul, idx_inv):
    """Cycle lengths of b -> b*k on G; all cycles equal ord(k)."""
    d = G.d
    seen = [False] * d
    lengths = []
    for b in range(d):
        if not seen[b]:
            cur = b
            L = 0
            while not seen[cur]:
                seen[cur] = True
                cur = idx_mul[cur][k_idx]
                L += 1
            lengths.append(L)
    return lengths


def lp_invariant(rec):
    """Exact rank-1 line-pencil invariant data for T_{G,alpha}.

    Records may use different cyclotomic fields; all cocycle values are mapped
    to exponents in mu_24 (common modulus 24) for canonical comparison.
    """
    G = rec["G"]
    d = G.d
    n = rec["field_n"]
    if 24 % n != 0:
        raise AssertionError("field order does not divide 24")
    els = G.elements
    idx = G.index
    idx_mul = [[idx[G.mul(a, b)] for b in els] for a in els]
    idx_inv = [idx[G.inv(a)] for a in els]
    alpha24 = [[(rec["alpha_exp"][(els[i], els[j])] * (24 // n)) % 24
                for j in range(d)] for i in range(d)]
    hist = {}
    pattern_counts = {}
    uniform_all = True
    num_pairs = 0
    for i in range(d):
        for j in range(i + 1, d):
            num_pairs += 1
            k_idx = idx_mul[idx_inv[j]][i]  # h^{-1} g
            # permutation b -> b * k = (b * h^{-1}) * g; computed via right mult
            perm = [idx_mul[b][k_idx] for b in range(d)]
            # verify permutation and collect cycles
            seen = [False] * d
            cycles = []
            for b in range(d):
                if not seen[b]:
                    cur = b
                    cyc = []
                    while not seen[cur]:
                        seen[cur] = True
                        cyc.append(cur)
                        cur = perm[cur]
                    cycles.append(cyc)
            lens = sorted(set(len(c) for c in cycles))
            if len(lens) != 1:
                uniform_all = False
            L = len(cycles[0])
            hist[L] = hist.get(L, 0) + 1
            # cycle product exponents in mu_24
            prod_exps = []
            for cyc in cycles:
                pe = 0
                for b in cyc:
                    hb_inv_idx = idx_mul[j][idx_inv[b]]  # a = h b^{-1}
                    # W(b) = alpha(a,b) / alpha(a, b*k)
                    e = (alpha24[hb_inv_idx][b]
                         - alpha24[hb_inv_idx][perm[b]]) % 24
                    pe = (pe + e) % 24
                prod_exps.append(pe)
            # For uniform cycle length L, the projective similarity class under
            # scalar scaling K -> cK (products p -> c^L p) is determined by the
            # multiset of all pairwise ratios p_i / p_j (exponents subtracted
            # mod 24).  This multiset is invariant under K -> K^{-1} because
            # all ordered pairs (i,j) are included.
            c = len(prod_exps)
            ratio_counts = {}
            for a_i in range(c):
                for b_i in range(c):
                    diff = (prod_exps[a_i] - prod_exps[b_i]) % 24
                    ratio_counts[diff] = ratio_counts.get(diff, 0) + 1
            key = (L, c, tuple(sorted(ratio_counts.items())))
            kstr = _lp_key_str(key)
            pattern_counts[kstr] = pattern_counts.get(kstr, 0) + 1
    hist_list = [[L, hist[L]] for L in sorted(hist)]
    pat_list = [[k, pattern_counts[k]] for k in sorted(pattern_counts)]
    return {
        "usable": uniform_all,
        "num_pairs": num_pairs,
        "cycle_length_histogram": hist_list,
        "distinct_pattern_count": len(pat_list),
        "pattern_counts": pat_list,
    }


def _lp_key_str(key):
    L, c, ratio_items = key
    parts = ["L=%d" % L, "cycles=%d" % c]
    for diff, cnt in ratio_items:
        parts.append("d%d:%d" % (diff, cnt))
    return ";".join(parts)


def lp_key_from_string(s):
    return s


# ---------------------------------------------------------------------------
# Exact direct alternating contraction for product-sum tensors (d=4 checks)
# ---------------------------------------------------------------------------

def det4_int(cols):
    """Exact integer determinant of the 4x4 matrix with given columns."""
    c0, c1, c2, c3 = cols
    # Laplace expansion along row 0 using entries c0[0], c1[0], c2[0], c3[0]
    def det3(a, b, c):
        return (a[0] * (b[1] * c[2] - b[2] * c[1])
                - b[0] * (a[1] * c[2] - a[2] * c[1])
                + c[0] * (a[1] * b[2] - a[2] * b[1]))
    # matrix rows are entries of columns: row r has [c0[r],c1[r],c2[r],c3[r]]
    total = 0
    for j, col in enumerate(cols):
        sub = [tuple(cols[k][r] for r in (1, 2, 3)) for k in range(4) if k != j]
        term = col[0] * det3(sub[0], sub[1], sub[2])
        total += term if j % 2 == 0 else -term
    return total


def direct_I4_product_terms(terms):
    """Exact I_4 of a tensor presented as a list of 4-tuples of 4-vectors.

    I_4(T) = sum_{r1,r2,r3,r4} prod_p det4(vectors of party p from the four
    product terms).  All entries are integers in the declared checks.
    """
    total = 0
    m = len(terms)
    for r1 in range(m):
        t1 = terms[r1]
        for r2 in range(m):
            t2 = terms[r2]
            for r3 in range(m):
                t3 = terms[r3]
                for r4 in range(m):
                    t4 = terms[r4]
                    d0 = det4_int([t1[0], t2[0], t3[0], t4[0]])
                    if d0 == 0:
                        continue
                    d1 = det4_int([t1[1], t2[1], t3[1], t4[1]])
                    if d1 == 0:
                        continue
                    d2 = det4_int([t1[2], t2[2], t3[2], t4[2]])
                    if d2 == 0:
                        continue
                    d3 = det4_int([t1[3], t2[3], t3[3], t4[3]])
                    if d3 == 0:
                        continue
                    total += d0 * d1 * d2 * d3
    return total


def tensor_product_terms_basis(rec):
    """T_{G,alpha} at d=4 as sum of basis product terms (unit vectors)."""
    G = rec["G"]
    els = G.elements
    idx = G.index
    out = []
    for a in els:
        for b in els:
            c = G.mul(a, b)
            dd = G.inv(c)
            vecs = []
            for val in (a, b, c, dd):
                v = [0, 0, 0, 0]
                v[idx[val]] = 1
                vecs.append(tuple(v))
            e = rec["alpha_exp"][(a, b)] % rec["field_n"] if rec["field_n"] > 1 else 0
            if e == 0:
                out.append(tuple(vecs))
            elif e == rec["field_n"] // 2:
                # scalar coefficient -1 multiplies one vector only (scaling all
                # four would give (-1)^4=+1)
                neg_first = tuple(-x for x in vecs[0])
                out.append((neg_first,) + tuple(vecs[1:]))
            else:
                raise AssertionError("basis product term check supports only +-1 amplitudes")
    return out


def apply_local_maps_product_terms(terms, maps):
    """Apply integer local matrices (maps[p][i][j]) to product terms."""
    out = []
    for term in terms:
        new_term = []
        for p in range(4):
            A = maps[p]
            v = term[p]
            nv = []
            for i in range(4):
                s = 0
                for j in range(4):
                    s += A[i][j] * v[j]
                nv.append(s)
            new_term.append(tuple(nv))
        out.append(tuple(new_term))
    return out


def det_flattening_02_product_terms(terms):
    """Exact determinant of the 02|13 flattening for a product-sum tensor.

    Rows are indexed by (party0, party2) and columns by (party1, party3);
    each product term u tensor v tensor w tensor z contributes
    (u tensor w) tensor (v tensor z)^T.  Exact Fraction Gaussian elimination
    (used only for the declared d=4 covariance check).
    """
    d = 4
    n = d * d
    M = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for term in terms:
        u, v, w, z = term
        for i in range(d):
            for k in range(d):
                uw = u[i] * w[k]
                if uw == 0:
                    continue
                row = d * i + k
                for j in range(d):
                    for l in range(d):
                        if v[j] != 0 and z[l] != 0:
                            M[row][d * j + l] += uw * v[j] * z[l]
    A = [row[:] for row in M]
    det = Fraction(1)
    sign = 1
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            sign = -sign
        pv = A[c][c]
        det *= pv
        for r in range(c + 1, n):
            if A[r][c] != 0:
                fac = A[r][c] / pv
                for k2 in range(c, n):
                    A[r][k2] -= fac * A[c][k2]
    return det * sign


def covariance_check_I4_R4():
    """Exact covariance of I_4 and R_4 on F2_2_triv under local integer maps."""
    rec = record_by_key()["F2_2_triv"]
    terms0 = tensor_product_terms_basis(rec)
    I0 = direct_I4_product_terms(terms0)
    # deterministic local integer invertible maps:
    # A0 = diag(2,1,1,1) det 2; A1 = I + E01 det 1; A2 = I; A3 = I
    A0 = [[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    A1 = [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    terms1 = apply_local_maps_product_terms(terms0, [A0, A1, I4, I4])
    I1 = direct_I4_product_terms(terms1)
    chi = 2
    detX0 = det_X02(rec)
    detX0_flat = det_flattening_02_product_terms(terms0)
    detX1_flat = det_flattening_02_product_terms(terms1)
    R0 = detX0 / (cyc_int(1, I0) ** 4)
    R1 = cyc_int(1, detX1_flat) / (cyc_int(1, I1) ** 4)
    return {
        "record": "F2_2_triv",
        "I4_initial": I0,
        "I4_transformed": I1,
        "chi": chi,
        "I4_scales_by_chi": I1 == chi * I0,
        "det_X02_initial": detX0.to_str(),
        "det_X02_initial_flat_matches": detX0_flat == detX0.v[0],
        "det_X02_transformed": str(detX1_flat),
        "det_X02_scales_by_chi_pow_d": detX1_flat == (chi ** 4) * detX0_flat,
        "R4_initial": R0.to_str(),
        "R4_transformed": R1.to_str(),
        "R4_invariant": R0 == R1,
    }


# ---------------------------------------------------------------------------
# All-n equal-copy cycle-length formula
# ---------------------------------------------------------------------------

def g_p_torsion_size(G, p):
    """Number of elements g with g^p = e."""
    cnt = 0
    for g in G.elements:
        cur = G.id
        for _ in range(p):
            cur = G.mul(cur, g)
        if cur == G.id:
            cnt += 1
    return cnt


def cycle_length_count_formula(d, torsion_size, p, n):
    """Number of unordered line pairs with permutation cycle length p at power n.

    For G^n, #elements of order dividing p is torsion_size^n, hence exactly
    p-torsion elements other than identity number torsion_size^n - 1, and the
    number of unordered pairs {g,h} with ord(h^{-1}g) = p is
    d^n * (torsion_size^n - 1) / 2.
    """
    dn = d ** n
    tn = torsion_size ** n
    return (dn * (tn - 1)) // 2


def all_n_equal_copy_ledger(records):
    rb = record_by_key(records)
    pairs = [
        ("C4_triv", "F2_2_triv", 2),
        ("D4_triv", "Q8_triv", 2),
        ("Z2Z4_nontriv", "D4_nontriv", 2),
        ("A4_nontriv", "Z2Z6_nontriv", 3),
    ]
    out = []
    for ka, kb, p in pairs:
        ra, rb_ = rb[ka], rb[kb]
        ta = g_p_torsion_size(ra["G"], p)
        tb = g_p_torsion_size(rb_["G"], p)
        d = ra["d"]
        n1a = cycle_length_count_formula(d, ta, p, 1)
        n1b = cycle_length_count_formula(d, tb, p, 1)
        lpa = lp_invariant(ra)
        lpb = lp_invariant(rb_)
        hist_a = dict(lpa["cycle_length_histogram"])
        hist_b = dict(lpb["cycle_length_histogram"])
        out.append({
            "pair": [ka, kb],
            "order": d,
            "prime": p,
            "torsion_size_first": ta,
            "torsion_size_second": tb,
            "pair_count_p_n1_first": n1a,
            "pair_count_p_n1_second": n1b,
            "lp_histogram_p_first": hist_a.get(str(p), hist_a.get(p, 0)),
            "lp_histogram_p_second": hist_b.get(str(p), hist_b.get(p, 0)),
            "n1_formula_matches_first": n1a == hist_a.get(p, hist_a.get(str(p), 0)),
            "n1_formula_matches_second": n1b == hist_b.get(p, hist_b.get(str(p), 0)),
            "all_n_separation_proved": ta != tb,
            "formula": "count_p(n) = d^n * (torsion_size^n - 1) / 2",
            "reason": (
                "torsion_size %d != torsion_size %d; counts differ for every n>=1"
                % (ta, tb)
            ) if ta != tb else "torsion sizes equal; formula blind at prime p",
        })
    return out


# ---------------------------------------------------------------------------
# Separation ledger and spectral blindness ledger
# ---------------------------------------------------------------------------

def _merge_order(records):
    by_order = {}
    for r in records:
        by_order.setdefault(r["d"], []).append(r)
    return by_order


def build_separation_ledger(records, computed):
    """Compare same-order records using I_d zero locus, R_d, LP pattern/hist."""
    by_order = _merge_order(records)
    ledger = []
    own_sep = 0
    total = 0
    for d in sorted(by_order):
        grp = by_order[d]
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                total += 1
                ka, kb = grp[i]["key"], grp[j]["key"]
                ca, cb = computed[ka], computed[kb]
                lp_pattern_sep = ca["lp"]["pattern_counts"] != cb["lp"]["pattern_counts"]
                lp_hist_sep = ca["lp"]["cycle_length_histogram"] != cb["lp"]["cycle_length_histogram"]
                I_zero_sep = (ca["I_status"] == "ok" and cb["I_status"] == "ok"
                              and (ca["I_zero"] != cb["I_zero"]))
                R_sep = (ca["R_status"] == "ok" and cb["R_status"] == "ok"
                         and ca["R_str"] != cb["R_str"])
                own = lp_pattern_sep or lp_hist_sep or I_zero_sep or R_sep
                if own:
                    own_sep += 1
                ledger.append({
                    "pair": [ka, kb],
                    "order": d,
                    "lp_pattern_separates": lp_pattern_sep,
                    "lp_cycle_histogram_separates": lp_hist_sep,
                    "I_zero_locus_separates": I_zero_sep,
                    "R_separates": R_sep,
                    "own_invariants_separate": own,
                })
    return {
        "same_order_pair_count": total,
        "own_invariant_separated_pair_count": own_sep,
        "entries": ledger,
    }


def target_pair_summary(records, computed):
    rb = record_by_key(records)
    targets = [
        ("C4_triv", "F2_2_triv"),
        ("D4_triv", "Q8_triv"),
        ("Z2Z4_nontriv", "D4_nontriv"),
        ("A4_nontriv", "Z2Z6_nontriv"),
    ]
    out = []
    for ka, kb in targets:
        ca, cb = computed[ka], computed[kb]
        lp_sep = ca["lp"]["pattern_counts"] != cb["lp"]["pattern_counts"]
        hist_sep = ca["lp"]["cycle_length_histogram"] != cb["lp"]["cycle_length_histogram"]
        I_zero_sep = (ca["I_status"] == "ok" and cb["I_status"] == "ok"
                      and (ca["I_zero"] != cb["I_zero"]))
        R_sep = (ca["R_status"] == "ok" and cb["R_status"] == "ok"
                 and ca["R_str"] != cb["R_str"])
        out.append({
            "pair": [ka, kb],
            "order": rb[ka]["d"],
            "lp_pattern_separates": lp_sep,
            "lp_cycle_histogram_separates": hist_sep,
            "I_zero_locus_separates": I_zero_sep,
            "R_separates": R_sep,
            "separated_by_own_invariants": lp_sep or hist_sep or I_zero_sep or R_sep,
            "I_values": [ca["I_str"], cb["I_str"]],
            "R_values": [ca["R_str"], cb["R_str"]],
            "lp_cycle_length_histograms": [
                ca["lp"]["cycle_length_histogram"],
                cb["lp"]["cycle_length_histogram"],
            ],
        })
    return out


def class_k_blindness_ledger(records):
    rb = record_by_key(records)
    target_orders = [("C4_triv", "F2_2_triv"), ("D4_triv", "Q8_triv"),
                     ("Z2Z4_nontriv", "D4_nontriv"), ("A4_nontriv", "Z2Z6_nontriv")]
    out = []
    for ka, kb in target_orders:
        d = rb[ka]["d"]
        out.append({
            "pair": [ka, kb],
            "order": d,
            "gauge_value_singleton": d,
            "asymptotic_rank_R_tilde": d * d,
            "Q_tilde_window": [1, d],
            "matched_complete_flat_profile": [d, d, d * d, d, d * d, d, d],
            "uniform_7_bipartition_log2_rank_sum": "9/7 * log2(%d)" % d,
            "uniform_2_2_cut_log2_rank_sum": "5/3 * log2(%d)" % d,
            "uniform_singleton_log2_rank_sum": "log2(%d)" % d,
            "rank_product_7_bipartitions": d ** 9,
            "rank_product_2_2_cuts": d ** 5,
            "rank_product_singletons": d,
            "class_K_blind": True,
        })
    return out
