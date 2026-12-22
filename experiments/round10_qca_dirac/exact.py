"""Exact algebra helpers for the Round-10 `qca-dirac` lane.

Contents (all exact; no floating point):
- ``QI``: Gaussian rationals a + b i with ``Fraction`` coordinates.
- ``CyclotomicField``: Q(zeta_N) for N = 2d with d a power of two, represented
  as Q[x]/(x^d + 1); complex conjugation is x -> -x^(d-1).
- ``LPoly``: multivariate Laurent polynomials over ``QI`` (symbol algebra).
- ``MVSeries``: multivariate truncated formal power series over ``Fraction``
  (total-degree truncation), with composition/inversion helpers.
"""
from __future__ import annotations
from fractions import Fraction


# ---------------------------------------------------------------- Gaussian Q

class QI:
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, Fraction) else Fraction(a)
        self.b = b if isinstance(b, Fraction) else Fraction(b)

    def __add__(self, o):
        if not isinstance(o, (QI, int, Fraction)):
            return NotImplemented
        o = _qi(o)
        return QI(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return QI(-self.a, -self.b)

    def __sub__(self, o):
        if not isinstance(o, (QI, int, Fraction)):
            return NotImplemented
        o = _qi(o)
        return QI(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        if not isinstance(o, (QI, int, Fraction)):
            return NotImplemented
        return _qi(o) - self

    def __mul__(self, o):
        if not isinstance(o, (QI, int, Fraction)):
            return NotImplemented
        o = _qi(o)
        return QI(self.a * o.a - self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def conj(self):
        return QI(self.a, -self.b)

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __eq__(self, o):
        o = _qi(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        if self.b == 0:
            return f"QI({self.a})"
        return f"QI({self.a},{self.b}i)"


def _qi(x):
    if isinstance(x, QI):
        return x
    if isinstance(x, (int, Fraction)):
        return QI(x, 0)
    raise TypeError(x)


QI_ZERO = QI(0)
QI_ONE = QI(1)
QI_I = QI(0, 1)


# ------------------------------------------------------------- Q(zeta_N)

class CyclotomicField:
    """Q(zeta_N), N = 2d, d a power of two, via Q[x]/(x^d + 1).

    Element = tuple of d Fractions.  x stands for zeta_N, so x^d = -1 and
    i = zeta_N^(N/4) = x^(d/2) for d >= 2.
    """

    def __init__(self, N):
        if N < 4 or (N & (N - 1)) != 0:
            raise ValueError("N must be a power of two >= 4")
        self.N = N
        self.d = N // 2
        self.zero = tuple(Fraction(0) for _ in range(self.d))
        one = [Fraction(0)] * self.d
        one[0] = Fraction(1)
        self.one = tuple(one)
        x = [Fraction(0)] * self.d
        x[1] = Fraction(1)
        self.x = tuple(x)
        self.i = self.pow_x(self.d // 2) if self.d >= 2 else None

    def from_frac(self, q):
        q = Fraction(q)
        return self.scalar(q)

    def scalar(self, q):
        q = Fraction(q)
        e = [Fraction(0)] * self.d
        e[0] = q
        return tuple(e)

    def pow_x(self, k):
        k %= self.N
        sign = 1
        if k >= self.d:
            k -= self.d
            sign = -1
        e = [Fraction(0)] * self.d
        e[k] = Fraction(sign)
        return tuple(e)

    def add(self, a, b):
        return tuple(x + y for x, y in zip(a, b))

    def sub(self, a, b):
        return tuple(x - y for x, y in zip(a, b))

    def neg(self, a):
        return tuple(-x for x in a)

    def mul(self, a, b):
        d = self.d
        out = [Fraction(0)] * (2 * d - 1)
        for i, ai in enumerate(a):
            if ai:
                for j, bj in enumerate(b):
                    if bj:
                        out[i + j] += ai * bj
        res = [Fraction(0)] * d
        for k, c in enumerate(out):
            if not c:
                continue
            if k < d:
                res[k] += c
            else:
                res[k - d] -= c
        return tuple(res)

    def smul(self, q, a):
        q = Fraction(q)
        return tuple(q * x for x in a)

    def conj(self, a):
        """Complex conjugation zeta -> zeta^{-1} = -x^(d-1)."""
        # x^{-1} = -x^{d-1}; x^{-k} = (-1)^k x^{(d-1)k mod N}
        d, N = self.d, self.N
        out = [Fraction(0)] * d
        for k, c in enumerate(a):
            if not c:
                continue
            kk = (-k) % N
            sign = 1
            if kk >= d:
                kk -= d
                sign = -1
            out[kk] += c * sign
        return tuple(out)

    def is_zero(self, a):
        return all(x == 0 for x in a)

    def eq(self, a, b):
        return a == b

    def from_qi(self, z):
        return self.add(self.scalar(z.a), self.mul(self.scalar(z.b), self.i))

    def to_qi(self, a):
        """Only valid when a is actually in Q(i) (other coordinates zero)."""
        d = self.d
        # i = x^(d/2)
        pos = d // 2
        for k, c in enumerate(a):
            if k not in (0, pos) and c != 0:
                raise ValueError("element not in Q(i)")
        b = a[pos] if pos < d else Fraction(0)
        return QI(a[0], b)


# ------------------------------------------------------- Laurent polynomials

class LPoly:
    """Multivariate Laurent polynomial over QI.  Exponents are int tuples."""

    __slots__ = ("terms", "nvars")

    def __init__(self, terms=None, nvars=1):
        self.nvars = nvars
        self.terms = {}
        if terms:
            for e, c in terms.items():
                c = _qi(c)
                if not c.is_zero():
                    self.terms[tuple(e)] = c

    @staticmethod
    def zero(nvars=1):
        return LPoly({}, nvars)

    @staticmethod
    def const(c, nvars=1):
        c = _qi(c)
        if c.is_zero():
            return LPoly({}, nvars)
        return LPoly({tuple([0] * nvars): c}, nvars)

    @staticmethod
    def var_laurent(i, power, nvars, coeff=QI_ONE):
        e = [0] * nvars
        e[i] = power
        return LPoly({tuple(e): _qi(coeff)}, nvars)

    def __add__(self, o):
        o = self._lift(o)
        out = dict(self.terms)
        for e, c in o.terms.items():
            nc = out.get(e, QI_ZERO) + c
            if nc.is_zero():
                out.pop(e, None)
            else:
                out[e] = nc
        return LPoly(out, self.nvars)

    __radd__ = __add__

    def __neg__(self):
        return LPoly({e: -c for e, c in self.terms.items()}, self.nvars)

    def __sub__(self, o):
        return self + (-self._lift(o))

    def __rsub__(self, o):
        return self._lift(o) + (-self)

    def __mul__(self, o):
        o = self._lift(o)
        out = {}
        for ea, ca in self.terms.items():
            for eb, cb in o.terms.items():
                e = tuple(x + y for x, y in zip(ea, eb))
                nc = out.get(e, QI_ZERO) + ca * cb
                if nc.is_zero():
                    out.pop(e, None)
                else:
                    out[e] = nc
        return LPoly(out, self.nvars)

    __rmul__ = __mul__

    def _lift(self, o):
        if isinstance(o, LPoly):
            if o.nvars != self.nvars:
                raise ValueError("nvars mismatch")
            return o
        return LPoly.const(o, self.nvars)

    def conj_inv(self):
        """dagger: conjugate coefficients and invert monomials."""
        out = {}
        for e, c in self.terms.items():
            out[tuple(-x for x in e)] = c.conj()
        return LPoly(out, self.nvars)

    def __eq__(self, o):
        o = self._lift(o)
        return self.terms == o.terms

    def is_zero(self):
        return not self.terms

    def __repr__(self):
        return f"LPoly({self.terms})"


# ------------------------------------------- multivariate truncated series

class MVSeries:
    """Truncated multivariate power series over Fraction (total degree cap)."""

    __slots__ = ("terms", "nvars", "maxdeg")

    def __init__(self, terms=None, nvars=1, maxdeg=6):
        self.nvars = nvars
        self.maxdeg = maxdeg
        self.terms = {}
        if terms:
            for e, c in terms.items():
                c = Fraction(c)
                e = tuple(e)
                if sum(e) <= maxdeg and c != 0:
                    self.terms[e] = c

    @staticmethod
    def zero(nvars, maxdeg):
        return MVSeries({}, nvars, maxdeg)

    @staticmethod
    def const(c, nvars, maxdeg):
        c = Fraction(c)
        return MVSeries({tuple([0] * nvars): c} if c else {}, nvars, maxdeg)

    @staticmethod
    def var(i, nvars, maxdeg, coeff=1):
        e = [0] * nvars
        e[i] = 1
        return MVSeries({tuple(e): Fraction(coeff)}, nvars, maxdeg)

    def _lift(self, o):
        if isinstance(o, MVSeries):
            if o.nvars != self.nvars or o.maxdeg != self.maxdeg:
                raise ValueError("series metadata mismatch")
            return o
        return MVSeries.const(o, self.nvars, self.maxdeg)

    def __add__(self, o):
        o = self._lift(o)
        out = dict(self.terms)
        for e, c in o.terms.items():
            nc = out.get(e, Fraction(0)) + c
            if nc == 0:
                out.pop(e, None)
            else:
                out[e] = nc
        return MVSeries(out, self.nvars, self.maxdeg)

    __radd__ = __add__

    def __neg__(self):
        return MVSeries({e: -c for e, c in self.terms.items()},
                        self.nvars, self.maxdeg)

    def __sub__(self, o):
        return self + (-self._lift(o))

    def __rsub__(self, o):
        return self._lift(o) + (-self)

    def __mul__(self, o):
        o = self._lift(o)
        out = {}
        md = self.maxdeg
        for ea, ca in self.terms.items():
            for eb, cb in o.terms.items():
                e = tuple(x + y for x, y in zip(ea, eb))
                if sum(e) > md:
                    continue
                nc = out.get(e, Fraction(0)) + ca * cb
                if nc == 0:
                    out.pop(e, None)
                else:
                    out[e] = nc
        return MVSeries(out, self.nvars, md)

    __rmul__ = __mul__

    def __pow__(self, n):
        n = int(n)
        if n < 0:
            raise ValueError("negative power unsupported")
        res = MVSeries.const(1, self.nvars, self.maxdeg)
        base = self
        while n:
            if n & 1:
                res = res * base
            base = base * base
            n >>= 1
        return res

    def is_zero(self):
        return not self.terms

    def const_term(self):
        return self.terms.get(tuple([0] * self.nvars), Fraction(0))

    def __eq__(self, o):
        o = self._lift(o)
        return self.terms == o.terms

    def compose(self, inner_series_list):
        """Evaluate self (nvars=m) at a list of m MVSeries (same target space)."""
        if len(inner_series_list) != self.nvars:
            raise ValueError("wrong number of substitution series")
        target_nvars = inner_series_list[0].nvars
        md = inner_series_list[0].maxdeg
        res = MVSeries.zero(target_nvars, md)
        for e, c in self.terms.items():
            term = MVSeries.const(c, target_nvars, md)
            for idx, p in enumerate(e):
                if p:
                    term = term * (inner_series_list[idx] ** p)
            res = res + term
        return res

    def __repr__(self):
        return f"MVSeries({self.terms}, nvars={self.nvars}, maxdeg={self.maxdeg})"


def mv_inv(a, maxdeg=None):
    """Inverse of a multivariate series with non-zero constant term."""
    if maxdeg is None:
        maxdeg = a.maxdeg
    a0 = a.const_term()
    if a0 == 0:
        raise ZeroDivisionError("series constant term is zero")
    nvars = a.nvars
    inv0 = Fraction(1) / a0
    # a = a0 (1 + delta)
    delta = MVSeries.const(inv0, nvars, maxdeg) * a - 1
    res = MVSeries.const(0, nvars, maxdeg)
    term = MVSeries.const(1, nvars, maxdeg)
    for m in range(maxdeg + 1):
        res = res + term
        term = term * (-1) * delta
        if term.is_zero():
            break
    return MVSeries.const(inv0, nvars, maxdeg) * res
