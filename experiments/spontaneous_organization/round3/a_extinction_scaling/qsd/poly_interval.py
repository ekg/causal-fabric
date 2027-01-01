#!/usr/bin/env python3
"""Exact rational polynomial, Sturm isolation and rational interval utilities.

Everything here is exact over ``fractions.Fraction``.  No floating point value
is load-bearing.  The routines are intentionally small and self-contained so
that ``verify_qsd.py`` can cross-check them with independent sympy calls.

Conventions
-----------
* Polynomials are lists of Fraction coefficients in *ascending* order,
  with trailing zeros stripped.  The zero polynomial is ``[]``.
* Intervals are closed rational intervals ``[lo, hi]`` with ``lo <= hi``.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

F = Fraction


# ---------------------------------------------------------------------------
# Polynomial arithmetic (ascending powers)
# ---------------------------------------------------------------------------

def ptrim(p: Sequence[F]) -> List[F]:
    out = [F(c) for c in p]
    while out and out[-1] == 0:
        out.pop()
    return out


def pconst(c) -> List[F]:
    c = F(c)
    return [] if c == 0 else [c]


def padd(a: Sequence[F], b: Sequence[F]) -> List[F]:
    m = max(len(a), len(b))
    out = [F(0)] * m
    for i in range(m):
        if i < len(a):
            out[i] += a[i]
        if i < len(b):
            out[i] += b[i]
    return ptrim(out)


def pneg(a: Sequence[F]) -> List[F]:
    return [-c for c in a]


def psub(a: Sequence[F], b: Sequence[F]) -> List[F]:
    return padd(a, pneg(b))


def pscale(a: Sequence[F], c) -> List[F]:
    c = F(c)
    return ptrim([c * x for x in a])


def pmul(a: Sequence[F], b: Sequence[F]) -> List[F]:
    if not a or not b:
        return []
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x == 0:
            continue
        for j, y in enumerate(b):
            out[i + j] += x * y
    return ptrim(out)


def pderiv(a: Sequence[F]) -> List[F]:
    return ptrim([F(i) * a[i] for i in range(1, len(a))])


def pdivmod(a: Sequence[F], b: Sequence[F]) -> Tuple[List[F], List[F]]:
    """Exact Euclidean division; raises on zero divisor."""
    a = ptrim(a)
    b = ptrim(b)
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    if len(a) < len(b):
        return [], a
    rem = list(a)
    q = [F(0)] * (len(a) - len(b) + 1)
    lb = b[-1]
    db = len(b) - 1
    while rem and len(rem) - 1 >= db:
        shift = len(rem) - 1 - db
        coef = rem[-1] / lb
        q[shift] += coef
        for i in range(len(b)):
            rem[shift + i] -= coef * b[i]
        rem = ptrim(rem)
    return ptrim(q), rem


def pgcd(a: Sequence[F], b: Sequence[F]) -> List[F]:
    a, b = ptrim(a), ptrim(b)
    while b:
        _, r = pdivmod(a, b)
        a, b = b, r
    if a:
        a = pscale(a, F(1) / a[-1])
    return a


def pmonic(a: Sequence[F]) -> List[F]:
    a = ptrim(a)
    if not a:
        return []
    return pscale(a, F(1) / a[-1])


def peval(a: Sequence[F], x) -> F:
    x = F(x)
    acc = F(0)
    for c in reversed(a):
        acc = acc * x + c
    return acc


def pcompose(a: Sequence[F], b: Sequence[F]) -> List[F]:
    """Return a(b(x)) (Horner)."""
    acc: List[F] = []
    for c in reversed(a):
        acc = padd(pmul(acc, b), pconst(c))
    return acc


def pmod(a: Sequence[F], m: Sequence[F]) -> List[F]:
    return pdivmod(a, m)[1]


def p_inverse_mod(a: Sequence[F], m: Sequence[F]) -> List[F]:
    """Inverse of a modulo monic m over Q (extended Euclid)."""
    a = pmod(a, m)
    r0, r1 = ptrim(m), a
    s0, s1 = [], [F(1)]
    while r1:
        q, r2 = pdivmod(r0, r1)
        r0, r1 = r1, r2
        s0, s1 = s1, psub(s0, pmul(q, s1))
    if len(r0) != 1 or r0[0] == 0:
        raise ValueError("polynomial not invertible modulo modulus")
    inv = pscale(s0, F(1) / r0[0])
    return pmod(inv, m)


def poly_from_sympy(poly, symbol) -> List[F]:
    """Convert a sympy Poly/expression in one symbol into ascending Fractions."""
    import sympy as sp

    P = sp.Poly(sp.expand(poly), symbol, domain=sp.QQ)
    out: List[F] = []
    deg = P.degree()
    for k in range(deg + 1):
        c = P.nth(k)
        out.append(F(int(c.p), int(c.q)))
    return ptrim(out)


def poly_to_str(p: Sequence[F], var: str = "x") -> str:
    p = ptrim(p)
    if not p:
        return "0"
    terms = []
    for k in range(len(p) - 1, -1, -1):
        c = p[k]
        if c == 0:
            continue
        if k == 0:
            body = f"{c}"
        elif k == 1:
            body = f"{c}*{var}" if c != 1 else var
        else:
            body = f"{c}*{var}^{k}" if c != 1 else f"{var}^{k}"
        terms.append(body)
    return " + ".join(terms).replace("+ -", "- ")


# ---------------------------------------------------------------------------
# Sturm sequences and exact root counting
# ---------------------------------------------------------------------------

def sturm_chain(p: Sequence[F]) -> List[List[F]]:
    """Sturm chain of a square-free polynomial."""
    p = ptrim(p)
    if len(p) <= 1:
        return [p]
    chain = [p, pderiv(p)]
    while chain[-1]:
        _, r = pdivmod(chain[-2], chain[-1])
        if not r:
            break
        chain.append(pneg(r))
    return [q for q in chain if q]


def sign_variations_at(chain: Sequence[Sequence[F]], x) -> int:
    signs: List[int] = []
    for q in chain:
        v = peval(q, x)
        if v > 0:
            signs.append(1)
        elif v < 0:
            signs.append(-1)
    return sum(1 for i in range(len(signs) - 1) if signs[i] != signs[i + 1])


def count_roots_open(p: Sequence[F], a, b) -> int:
    """Number of distinct real roots of square-free p in the open interval (a,b).

    Requires p(a) != 0 and p(b) != 0.  For a >= b returns 0.
    """
    a, b = F(a), F(b)
    if a >= b:
        return 0
    p = ptrim(p)
    if peval(p, a) == 0 or peval(p, b) == 0:
        raise ValueError("Sturm count requires non-root endpoints")
    chain = sturm_chain(p)
    return sign_variations_at(chain, a) - sign_variations_at(chain, b)


def check_isolating_interval(p: Sequence[F], a, b, expect_one: bool = True) -> bool:
    """Independent certificate that (a,b) is a non-degenerate isolating interval."""
    a, b = F(a), F(b)
    p = ptrim(p)
    if a >= b:
        return False
    if peval(p, a) == 0 or peval(p, b) == 0:
        return False
    if peval(p, a) * peval(p, b) > 0:
        return False
    # square-free check
    if len(pgcd(p, pderiv(p))) > 1:
        return False
    n = count_roots_open(p, a, b)
    return (n == 1) if expect_one else (n >= 1)


# ---------------------------------------------------------------------------
# Exact rational interval arithmetic
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class IV:
    lo: F
    hi: F

    def __post_init__(self):
        if not isinstance(self.lo, Fraction) or not isinstance(self.hi, Fraction):
            raise TypeError("IV endpoints must be Fractions")
        if self.lo > self.hi:
            raise ValueError("empty interval")

    @staticmethod
    def point(x) -> "IV":
        x = F(x)
        return IV(x, x)

    def __add__(self, other) -> "IV":
        if isinstance(other, IV):
            return IV(self.lo + other.lo, self.hi + other.hi)
        c = F(other)
        return IV(self.lo + c, self.hi + c)

    __radd__ = __add__

    def __neg__(self) -> "IV":
        return IV(-self.hi, -self.lo)

    def __sub__(self, other) -> "IV":
        if isinstance(other, IV):
            return IV(self.lo - other.hi, self.hi - other.lo)
        c = F(other)
        return IV(self.lo - c, self.hi - c)

    def __rsub__(self, other) -> "IV":
        return IV.point(other) - self

    def __mul__(self, other) -> "IV":
        if not isinstance(other, IV):
            other = IV.point(other)
        prods = [
            self.lo * other.lo,
            self.lo * other.hi,
            self.hi * other.lo,
            self.hi * other.hi,
        ]
        return IV(min(prods), max(prods))

    __rmul__ = __mul__

    def __truediv__(self, other) -> "IV":
        if not isinstance(other, IV):
            other = IV.point(other)
        if other.lo <= 0 <= other.hi:
            raise ZeroDivisionError("interval denominator contains zero")
        inv = IV(F(1) / other.hi, F(1) / other.lo)
        return self * inv

    def __rtruediv__(self, other) -> "IV":
        return IV.point(other) / self

    def __pow__(self, n: int) -> "IV":
        if n < 0:
            return IV.point(1) / (self ** (-n))
        if n == 0:
            return IV.point(1)
        if n == 1:
            return self
        if n % 2 == 0 and self.lo < 0 < self.hi:
            m = max(self.lo * self.lo, self.hi * self.hi)
            return IV(F(0), m)
        return IV(min(self.lo ** n, self.hi ** n), max(self.lo ** n, self.hi ** n))

    def contains(self, x) -> bool:
        return self.lo <= F(x) <= self.hi

    def width(self) -> F:
        return self.hi - self.lo

    def intersect(self, other: "IV") -> "IV":
        lo, hi = max(self.lo, other.lo), min(self.hi, other.hi)
        if lo > hi:
            raise ValueError("disjoint intervals")
        return IV(lo, hi)

    def to_json(self) -> Dict[str, str]:
        return {
            "lo": str(self.lo.numerator) + ("/" + str(self.lo.denominator) if self.lo.denominator != 1 else ""),
            "hi": str(self.hi.numerator) + ("/" + str(self.hi.denominator) if self.hi.denominator != 1 else ""),
            "lo_decimal": float(self.lo),
            "hi_decimal": float(self.hi),
        }


def poly_eval_iv(p: Sequence[F], x: IV) -> IV:
    """Guaranteed enclosure of polynomial p on interval x (Horner form)."""
    acc = IV.point(0)
    for c in reversed(p):
        acc = acc * x + IV.point(c)
    return acc


# ---------------------------------------------------------------------------
# Rigorous rational bracket for exp(-x), x >= 0
# ---------------------------------------------------------------------------

def _exp_neg_unit(y: F, terms: int = 13) -> IV:
    """Alternating-series bracket for exp(-y), valid for 0 <= y <= 1.

    Terms t_j = (-y)^j/j! decrease in absolute value for 0 <= y <= 1, so even
    partial sums S_{2m} overestimate exp(-y) and odd partial sums S_{2m+1}
    underestimate it.
    """
    if y < 0 or y > 1:
        raise ValueError("unit exp bracket requires 0 <= y <= 1")
    t = F(1)
    s = F(1)
    partials: List[F] = [s]
    for j in range(1, terms + 1):
        t = t * (-y) / j
        s += t
        partials.append(s)
    e = terms if terms % 2 == 0 else terms - 1
    upper = partials[e]
    if e + 1 <= terms:
        lower = partials[e + 1]
    else:
        t_next = t * (-y) / (terms + 1)
        lower = partials[e] + t_next
    return IV(lower, upper)


def exp_neg_bracket(x: F, terms: int = 13) -> IV:
    """Rigorous bracket for exp(-x) for rational x >= 0.

    Range reduction: choose s with y = x / 2^s <= 1, bracket exp(-y) by an
    alternating Taylor partial sum, then square s times (all interval ops are
    exact outward enclosures).
    """
    x = F(x)
    if x < 0:
        raise ValueError("exp_neg_bracket requires x >= 0")
    if x == 0:
        return IV.point(1)
    s = 0
    y = x
    while y > 1:
        y /= 2
        s += 1
    iv = _exp_neg_unit(y, terms=terms)
    for _ in range(s):
        iv = iv * iv
    return iv


def exp_neg_interval(iv_x: IV, terms: int = 13) -> IV:
    """Enclosure of exp(-X) for X in interval iv_x with 0 <= iv_x.lo <= iv_x.hi."""
    if iv_x.lo < 0:
        raise ValueError("negative exponent interval")
    # exp(-x) is decreasing in x
    lo = exp_neg_bracket(iv_x.hi, terms=terms).lo
    hi = exp_neg_bracket(iv_x.lo, terms=terms).hi
    return IV(lo, hi)


def fmt_frac(x) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
