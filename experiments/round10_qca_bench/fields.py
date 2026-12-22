"""Exact arithmetic fields for the qca-bench lane.

Declared arithmetic (no floating point anywhere in this lane):

* ``RationalField``  = Q, elements are 1-tuples of ``Fraction``.
* ``CyclotomicField(m)`` = Q(zeta_m) with zeta_m = exp(2*pi*i/m), elements
  are ``phi(m)``-tuples of ``Fraction`` giving coefficients of
  1, zeta, ..., zeta^(phi(m)-1) over the cyclotomic polynomial Phi_m.

Every field exposes the same interface (``zero, one, from_fraction, add, sub,
neg, mul, inv, is_zero, conj, eq, to_str``); ``conj`` is complex conjugation,
i.e. the automorphism zeta_m -> zeta_m^(-1) (the identity on Q).

Fields used by this lane all embed in Q(zeta_24): indices 1, 2, 3, 4, 6, 8,
12, 24 all divide 24, and ``embed`` maps Q(zeta_d) into Q(zeta_M) for d | M by
zeta_d -> zeta_M^(M/d).  ``real_sign`` decides the exact sign of a real
element of Q(zeta_24) by writing it as a + b*sqrt(2) + c*sqrt(3) + d*sqrt(6)
and deciding signs exactly with rational arithmetic.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from typing import Dict, List, Sequence, Tuple

Element = Tuple[Fraction, ...]


# --------------------------------------------------------------------------
# integer / rational polynomial helpers (ascending coefficient order)
# --------------------------------------------------------------------------
def _poly_trim(coeffs: Sequence[Fraction]) -> List[Fraction]:
    out = [Fraction(c) for c in coeffs]
    while out and out[-1] == 0:
        out.pop()
    return out


def _poly_mul(a: Sequence[Fraction], b: Sequence[Fraction]) -> List[Fraction]:
    if not a or not b:
        return []
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j, bj in enumerate(b):
            if bj == 0:
                continue
            out[i + j] += ai * bj
    return _poly_trim(out)


def _poly_divmod(a: Sequence[Fraction], b: Sequence[Fraction]):
    """Exact polynomial division over Q. Returns (q, r) with a = q*b + r."""
    a = _poly_trim(a)
    b = _poly_trim(b)
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    if len(a) < len(b):
        return [], a
    r = list(a)
    q = [Fraction(0)] * (len(a) - len(b) + 1)
    inv_lc = Fraction(1) / b[-1]
    while r and len(r) >= len(b):
        shift = len(r) - len(b)
        coeff = r[-1] * inv_lc
        q[shift] = coeff
        for j, bj in enumerate(b):
            r[shift + j] -= coeff * bj
        r = _poly_trim(r)
    return _poly_trim(q), r


def _poly_xgcd(a: Sequence[Fraction], b: Sequence[Fraction]):
    """Extended Euclid over Q[x]; returns (g, s, t) monic with g = s*a + t*b."""
    r0, r1 = _poly_trim(a), _poly_trim(b)
    s0, s1 = [Fraction(1)], []
    t0, t1 = [], [Fraction(1)]
    while r1:
        q, r2 = _poly_divmod(r0, r1)
        r0, r1 = r1, r2
        s0, s1 = s1, _poly_trim(_poly_sub(s0, _poly_mul(q, s1)))
        t0, t1 = t1, _poly_trim(_poly_sub(t0, _poly_mul(q, t1)))
    if not r0:
        return [], s0, t0
    inv = Fraction(1) / r0[-1]
    return (
        [c * inv for c in r0],
        [c * inv for c in s0],
        [c * inv for c in t0],
    )


def _poly_sub(a: Sequence[Fraction], b: Sequence[Fraction]) -> List[Fraction]:
    n = max(len(a), len(b))
    out = []
    for i in range(n):
        x = a[i] if i < len(a) else Fraction(0)
        y = b[i] if i < len(b) else Fraction(0)
        out.append(x - y)
    return _poly_trim(out)


def _divisors(n: int) -> List[int]:
    return [d for d in range(1, n + 1) if n % d == 0]


@lru_cache(maxsize=None)
def cyclotomic_polynomial(m: int) -> Tuple[int, ...]:
    """Monic cyclotomic polynomial Phi_m in Z[x], ascending coefficients."""
    if m < 1:
        raise ValueError("m >= 1 required")
    num = [Fraction(0)] * (m + 1)
    num[0] = Fraction(-1)
    num[m] = Fraction(1)
    for d in _divisors(m):
        if d == m:
            continue
        phi_d = [Fraction(c) for c in cyclotomic_polynomial(d)]
        num, rem = _poly_divmod(num, phi_d)
        if rem:
            raise AssertionError("cyclotomic division is not exact")
    return tuple(int(c) for c in num)


def euler_phi(m: int) -> int:
    return len([k for k in range(1, m + 1) if _gcd(k, m) == 1])


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


# --------------------------------------------------------------------------
# fields
# --------------------------------------------------------------------------
class Field:
    """Base class of the exact fields used by this lane."""

    name: str = ""
    index: int = 1
    deg: int = 1

    # -- construction ------------------------------------------------------
    def zero(self) -> Element:
        return (Fraction(0),) * self.deg

    def one(self) -> Element:
        return (Fraction(1),) + (Fraction(0),) * (self.deg - 1)

    def from_fraction(self, q) -> Element:
        return (Fraction(q),) + (Fraction(0),) * (self.deg - 1)

    def from_int(self, n: int) -> Element:
        return self.from_fraction(Fraction(n))

    # -- arithmetic --------------------------------------------------------
    def add(self, a: Element, b: Element) -> Element:
        if len(a) != self.deg or len(b) != self.deg:
            raise ValueError("element degree mismatch for this field")
        return tuple(x + y for x, y in zip(a, b))

    def sub(self, a: Element, b: Element) -> Element:
        if len(a) != self.deg or len(b) != self.deg:
            raise ValueError("element degree mismatch for this field")
        return tuple(x - y for x, y in zip(a, b))

    def neg(self, a: Element) -> Element:
        return tuple(-x for x in a)

    def mul(self, a: Element, b: Element) -> Element:
        raise NotImplementedError

    def inv(self, a: Element) -> Element:
        raise NotImplementedError

    def conj(self, a: Element) -> Element:
        return a

    def is_zero(self, a: Element) -> bool:
        return all(x == 0 for x in a)

    def eq(self, a: Element, b: Element) -> bool:
        return a == b

    def scale(self, a: Element, q) -> Element:
        q = Fraction(q)
        return tuple(x * q for x in a)

    def sum(self, items) -> Element:
        acc = self.zero()
        for it in items:
            acc = self.add(acc, it)
        return acc

    def prod(self, items) -> Element:
        acc = self.one()
        for it in items:
            acc = self.mul(acc, it)
        return acc

    def pow(self, a: Element, n: int) -> Element:
        if n < 0:
            return self.pow(self.inv(a), -n)
        acc = self.one()
        base = a
        while n:
            if n & 1:
                acc = self.mul(acc, base)
            base = self.mul(base, base)
            n >>= 1
        return acc

    # -- printing ----------------------------------------------------------
    def to_str(self, a: Element) -> str:
        raise NotImplementedError


class RationalField(Field):
    name = "Q"
    index = 1
    deg = 1

    def mul(self, a: Element, b: Element) -> Element:
        if len(a) != 1 or len(b) != 1:
            raise ValueError("element degree mismatch for Q")
        return (a[0] * b[0],)

    def inv(self, a: Element) -> Element:
        if a[0] == 0:
            raise ZeroDivisionError("zero inverse in Q")
        return (Fraction(1) / a[0],)

    def to_str(self, a: Element) -> str:
        return _fraction_str(a[0])


class CyclotomicField(Field):
    """Q(zeta_m) with zeta_m = exp(2*pi*i/m), basis 1, zeta, ..., zeta^(deg-1)."""

    def __init__(self, m: int):
        if m < 1:
            raise ValueError("m >= 1 required")
        self.index = m
        self.deg = euler_phi(m)
        self.name = "Q" if m == 1 else f"Q(zeta_{m})"
        phi = [Fraction(c) for c in cyclotomic_polynomial(m)]
        if len(phi) - 1 != self.deg:
            raise AssertionError("cyclotomic degree mismatch")
        self._phi = phi
        # zeta^k reduced to a degree < deg coefficient vector
        self._zeta_powers: List[Tuple[Fraction, ...]] = []
        cur: List[Fraction] = [Fraction(1)]
        for _ in range(m):
            self._zeta_powers.append(_pad(cur, self.deg))
            cur = self._reduce_shift(cur)
        # conjugation matrix: conj(zeta^j) = zeta^(m-j)
        self._conj_cols = [self._zeta_powers[(m - j) % m] for j in range(self.deg)]

    def _reduce_shift(self, coeffs: List[Fraction]) -> List[Fraction]:
        """Multiply by zeta and reduce modulo Phi_m."""
        c = [Fraction(0)] + list(coeffs)
        if len(c) > self.deg:
            top = c[self.deg]
            if top != 0:
                for j in range(self.deg):
                    c[j] -= top * self._phi[j]
            c = _poly_trim(c[: self.deg])
        return list(_pad(c, self.deg))

    def _reduce(self, coeffs: Sequence[Fraction]) -> Element:
        c = list(_poly_trim(coeffs))
        while len(c) > self.deg:
            top = c[-1]
            shift = len(c) - 1 - self.deg
            if top != 0:
                for j in range(self.deg):
                    c[shift + j] -= top * self._phi[j]
            c = _poly_trim(c[:-1])
        return _pad(c, self.deg)

    def mul(self, a: Element, b: Element) -> Element:
        if len(a) != self.deg or len(b) != self.deg:
            raise ValueError("element degree mismatch for this cyclotomic field")
        conv = [Fraction(0)] * (2 * self.deg - 1)
        for i, ai in enumerate(a):
            if ai == 0:
                continue
            for j, bj in enumerate(b):
                if bj == 0:
                    continue
                conv[i + j] += ai * bj
        out = self._reduce(conv)
        return out

    def inv(self, a: Element) -> Element:
        if self.is_zero(a):
            raise ZeroDivisionError("zero inverse in cyclotomic field")
        g, s, _t = _poly_xgcd([Fraction(c) for c in a], self._phi)
        if len(g) != 1:
            raise ZeroDivisionError("element is not invertible")
        scale = Fraction(1) / g[0]
        s = [c * scale for c in s]
        return self._reduce(s)

    def conj(self, a: Element) -> Element:
        out = [Fraction(0)] * self.deg
        for j, aj in enumerate(a):
            if aj == 0:
                continue
            col = self._conj_cols[j]
            for k in range(self.deg):
                out[k] += aj * col[k]
        return tuple(out)

    def to_str(self, a: Element) -> str:
        return _cyclo_str(a, self.index)

    # -- helpers -----------------------------------------------------------
    def zeta(self, k: int = 1) -> Element:
        return self._zeta_powers[k % self.index]


def _pad(c: Sequence[Fraction], deg: int) -> Element:
    out = [Fraction(x) for x in c]
    if len(out) < deg:
        out = out + [Fraction(0)] * (deg - len(out))
    return tuple(out[:deg])


def _fraction_str(q: Fraction) -> str:
    return f"{q.numerator}" if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def _cyclo_str(a: Element, m: int) -> str:
    terms = []
    for j, c in enumerate(a):
        if c == 0:
            continue
        if j == 0:
            terms.append(_fraction_str(c))
        elif j == 1:
            terms.append(f"{_fraction_str(c)}*zeta_{m}")
        else:
            terms.append(f"{_fraction_str(c)}*zeta_{m}^{j}")
    if not terms:
        return "0"
    return " + ".join(terms).replace("+ -", "- ")


@lru_cache(maxsize=None)
def field(index: int) -> Field:
    """Field Q(zeta_index); index 1 is Q."""
    if index == 1:
        return RationalField()
    return CyclotomicField(index)


def embed_element(x: Element, src: Field, dst: Field) -> Element:
    """Embed an element of Q(zeta_d) into Q(zeta_M) for d | M."""
    if src.index == dst.index:
        return x
    if dst.index % src.index != 0:
        raise ValueError(f"field index {src.index} does not divide {dst.index}")
    acc = dst.zero()
    for j, c in enumerate(x):
        if c == 0:
            continue
        # zeta_d^j -> zeta_M^(j * M/d)
        step = (j * (dst.index // src.index)) % dst.index
        # multiply zeta_M^step by c
        mon = dst.zeta(step)
        acc = dst.add(acc, dst.scale(mon, c))
    return acc


# --------------------------------------------------------------------------
# exact sign of real elements of Q(zeta_24)
# --------------------------------------------------------------------------
def _cos_table_24() -> Dict[int, Tuple[Fraction, Fraction, Fraction, Fraction]]:
    """cos(2*pi*j/24) in the basis (1, sqrt2, sqrt3, sqrt6) of Q(sqrt2,sqrt3)."""
    h = Fraction(1, 2)
    r2 = Fraction(1, 2)  # sqrt2/2
    r3 = Fraction(1, 2)  # sqrt3/2
    q = Fraction(1, 4)
    table: Dict[int, Tuple[Fraction, Fraction, Fraction, Fraction]] = {
        0: (Fraction(1), Fraction(0), Fraction(0), Fraction(0)),
        1: (Fraction(0), Fraction(0), q, q),          # (sqrt6+sqrt2)/4
        2: (Fraction(0), r2, Fraction(0), Fraction(0)),  # sqrt2/2
        3: (Fraction(0), Fraction(0), r3, Fraction(0)),  # sqrt3/2
        4: (h, Fraction(0), Fraction(0), Fraction(0)),
        5: (Fraction(0), Fraction(0), -q, q),         # (sqrt6-sqrt2)/4
        6: (Fraction(0), r2, Fraction(0), Fraction(0)),
        7: (Fraction(0), Fraction(0), -q, q),
        8: (Fraction(0), Fraction(0), -r3, Fraction(0)),
        9: (Fraction(0), Fraction(0), -q, -q),
        10: (Fraction(0), -r2, Fraction(0), Fraction(0)),
        11: (-h, Fraction(0), Fraction(0), Fraction(0)),
        12: (Fraction(-1), Fraction(0), Fraction(0), Fraction(0)),
    }
    out = dict(table)
    for j in range(13, 24):
        b = table[24 - j]
        out[j] = (b[0], -b[1], -b[2], -b[3])
    return out


_COS24 = _cos_table_24()


def _sign_frac(q: Fraction) -> int:
    return (q > 0) - (q < 0)


def _sign_qsqrt(a: Fraction, b: Fraction, d: int) -> int:
    """Exact sign of a + b*sqrt(d) with d > 0 non-square."""
    sa = _sign_frac(a)
    sb = _sign_frac(b)
    if sb == 0:
        return sa
    if sa == 0:
        return sb
    if sa == sb:
        return sa
    diff = a * a - d * b * b
    sd = _sign_frac(diff)
    if sd == 0:
        return 0
    return sd * sa


def _sign_biquadratic(coeffs: Tuple[Fraction, Fraction, Fraction, Fraction]) -> int:
    """Exact sign of a + b*sqrt2 + c*sqrt3 + d*sqrt6."""
    a, b, c, d = coeffs
    sp = _sign_qsqrt(a, b, 2)
    sq = _sign_qsqrt(c, d, 2)
    if sq == 0:
        return sp
    if sp == 0:
        return sq
    if sp == sq:
        return sp
    # p = a + b*sqrt2, q = c + d*sqrt2; compare p^2 with 3 q^2 in Q(sqrt2)
    diff = (
        a * a + 2 * b * b - 3 * c * c - 6 * d * d,
        2 * a * b - 6 * c * d,
    )
    sd = _sign_qsqrt(diff[0], diff[1], 2)
    if sd == 0:
        return 0
    return sd * sp


def real_sign(x: Element, index: int) -> int:
    """Exact sign of a real element of Q(zeta_index) for index | 24.

    Raises ValueError when x is not fixed by complex conjugation.
    """
    if 24 % index != 0:
        raise ValueError("real_sign supports only indices dividing 24")
    f = field(index)
    if f.conj(x) != x:
        raise ValueError("real_sign requires a real element")
    if index == 1:
        return _sign_frac(x[0])
    f24 = field(24)
    x24 = embed_element(x, f, f24)
    acc = [Fraction(0), Fraction(0), Fraction(0), Fraction(0)]
    for j, c in enumerate(x24):
        if c == 0:
            continue
        tab = _COS24[j % 24]
        for k in range(4):
            acc[k] += c * tab[k]
    return _sign_biquadratic(tuple(acc))


def reduce_to_subfield(x: Element, index: int) -> Tuple[int, Element]:
    """Express x in the smallest Q(zeta_d), d | index, that contains it.

    Exact linear-algebra membership test against the embedded basis.
    """
    src = field(index)
    if src.index == 1:
        return 1, x
    for d in _divisors(index):
        fd = field(d)
        target = field(index)
        # columns: embeddings of zeta_d^j into Q(zeta_index)
        cols = []
        for j in range(fd.deg):
            e = fd.one() if j == 0 else fd.zeta(j)
            cols.append(embed_element(e, fd, target))
        if _solve_in_span(cols, x, target) is not None:
            coeffs = _solve_in_span(cols, x, target)
            return d, tuple(coeffs)
    return index, x


def _solve_in_span(cols: List[Element], target: Element, f: Field):
    ncol = len(cols)
    nrow = f.deg
    aug = [[cols[c][r] for c in range(ncol)] + [target[r]] for r in range(nrow)]
    pivots = []
    row = 0
    for c in range(ncol):
        p = None
        for r in range(row, nrow):
            if aug[r][c] != 0:
                p = r
                break
        if p is None:
            continue
        aug[row], aug[p] = aug[p], aug[row]
        piv = aug[row][c]
        aug[row] = [v / piv for v in aug[row]]
        for r in range(nrow):
            if r != row and aug[r][c] != 0:
                fac = aug[r][c]
                aug[r] = [v - fac * w for v, w in zip(aug[r], aug[row])]
        pivots.append((row, c))
        row += 1
    for r in range(row, nrow):
        if aug[r][ncol] != 0:
            return None
    sol = [Fraction(0)] * ncol
    for r, c in pivots:
        sol[c] = aug[r][ncol]
    return sol


def element_str(x: Element, index: int) -> str:
    """Readable exact string, reduced to the smallest containing subfield."""
    d, y = reduce_to_subfield(x, index)
    fd = field(d)
    return fd.to_str(fd._reduce(y) if hasattr(fd, "_reduce") else y)


# --------------------------------------------------------------------------
# tower Q(zeta_24) = Q(i, sqrt2, sqrt3): exact square roots and conversions
# --------------------------------------------------------------------------
# A tower element is an 8-tuple of Fractions giving coefficients of
#   (1, i, sqrt2, i*sqrt2, sqrt3, i*sqrt3, sqrt6, i*sqrt6),
# i.e. four Q(i) coefficients multiplying (1, sqrt2, sqrt3, sqrt6).

TOWER_BASIS = ("1", "i", "sqrt2", "i*sqrt2", "sqrt3", "i*sqrt3", "sqrt6", "i*sqrt6")


def _cmul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def _cadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def _csub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def _cscale(x, s):
    return (x[0] * s, x[1] * s)


def _cinv(x):
    dn = x[0] * x[0] + x[1] * x[1]
    if dn == 0:
        raise ZeroDivisionError("zero inverse in Q(i)")
    return (x[0] / dn, -x[1] / dn)


def _tower_slots(a: Sequence[Fraction]):
    return [(a[2 * k], a[2 * k + 1]) for k in range(4)]


def _tower_pack(slots) -> Tuple[Fraction, ...]:
    out = []
    for re, im in slots:
        out.extend([re, im])
    return tuple(out)


def _tower_mul(a: Sequence[Fraction], b: Sequence[Fraction]) -> Tuple[Fraction, ...]:
    """Multiply in the tower basis; slot products use sqrt2^2=2, sqrt3^2=3."""
    sa, sb = _tower_slots(a), _tower_slots(b)
    out = [(Fraction(0), Fraction(0)) for _ in range(4)]
    for i in range(4):
        if sa[i] == (0, 0):
            continue
        for j in range(4):
            if sb[j] == (0, 0):
                continue
            # slot i = sqrt2^(bit0) * sqrt3^(bit1); square factors leave the basis
            e2 = (i & 1) + (j & 1)
            e3 = ((i >> 1) & 1) + ((j >> 1) & 1)
            fac = Fraction(1)
            if e2 == 2:
                fac *= 2
                e2 = 0
            if e3 == 2:
                fac *= 3
                e3 = 0
            k = e2 + 2 * e3
            prod = _cmul(sa[i], sb[j])
            out[k] = _cadd(out[k], _cscale(prod, fac))
    return _tower_pack(out)


_TOWER_ZETA24: Tuple[Fraction, ...] | None = None


def _tower_zeta24() -> Tuple[Fraction, ...]:
    """zeta_24 = (sqrt6+sqrt2)/4 + i*(sqrt6-sqrt2)/4 in the tower basis."""
    global _TOWER_ZETA24
    if _TOWER_ZETA24 is None:
        q = Fraction(1, 4)
        _TOWER_ZETA24 = (
            Fraction(0), Fraction(0),
            q, -q, Fraction(0), Fraction(0),
            q, q,
        )
    return _TOWER_ZETA24


_M_CACHE: Dict[int, List[List[Fraction]]] = {}
_MINV_CACHE: Dict[int, List[List[Fraction]]] = {}


def _solve_linear(M: List[List[Fraction]], rhs: List[Fraction]) -> List[Fraction]:
    n = len(M)
    aug = [list(M[r]) + [rhs[r]] for r in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if aug[r][c] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular system")
        aug[c], aug[piv] = aug[piv], aug[c]
        inv = Fraction(1) / aug[c][c]
        aug[c] = [v * inv for v in aug[c]]
        for r in range(n):
            if r != c and aug[r][c] != 0:
                fac = aug[r][c]
                aug[r] = [v - fac * w for v, w in zip(aug[r], aug[c])]
    return [aug[r][n] for r in range(n)]


def _tower_matrix() -> List[List[Fraction]]:
    """8x8 matrix: column j = tower coordinates of zeta_24^j."""
    z = _tower_zeta24()
    one = (Fraction(1),) + (Fraction(0),) * 7
    cols = [one]
    cur = one
    for _ in range(7):
        cur = _tower_mul(cur, z)
        cols.append(cur)
    return [[cols[col][row] for col in range(8)] for row in range(8)]


def tower_coords(x: Element, index: int) -> Tuple[Fraction, ...]:
    """Tower coordinates of an element of Q(zeta_index) embedded in Q(zeta_24)."""
    if 24 not in _M_CACHE:
        _M_CACHE[24] = _tower_matrix()
    M = _M_CACHE[24]
    x24 = embed_element(x, field(index), field(24))
    coords = [Fraction(0)] * 8
    for j, cj in enumerate(x24):
        if cj == 0:
            continue
        for r in range(8):
            coords[r] += cj * M[r][j]
    return tuple(coords)


def from_tower_coords(coords: Sequence[Fraction], index: int = 24) -> Element:
    """Convert tower coordinates back into the Q(zeta_index) basis."""
    if 24 not in _M_CACHE:
        _M_CACHE[24] = _tower_matrix()
    M = _M_CACHE[24]
    if 24 not in _MINV_CACHE:
        inv = [[Fraction(0)] * 8 for _ in range(8)]
        for j in range(8):
            e = [Fraction(1) if r == j else Fraction(0) for r in range(8)]
            sol = _solve_linear(M, e)
            for r in range(8):
                inv[r][j] = sol[r]
        _MINV_CACHE[24] = inv
    Minv = _MINV_CACHE[24]
    c24 = [Fraction(0)] * 8
    for r in range(8):
        if coords[r] == 0:
            continue
        for j in range(8):
            c24[j] += Minv[j][r] * coords[r]
    x24 = tuple(c24)
    if index == 24:
        return x24
    d, y = reduce_to_subfield(x24, 24)
    if index % d != 0:
        raise ValueError("element does not lie in the requested cyclotomic field")
    return embed_element(tuple(y[: field(d).deg]), field(d), field(index))



def _sqrt_frac(q: Fraction):
    if q < 0:
        return None
    import math

    n, d = q.numerator, q.denominator
    rn, rd = math.isqrt(n), math.isqrt(d)
    if rn * rn == n and rd * rd == d:
        return Fraction(rn, rd)
    return None


def _sqrt_di(z):
    """Exact square root in Q(i) of z = (re, im), or None."""
    a, b = z
    if b == 0:
        r = _sqrt_frac(a)
        if r is not None:
            return (r, Fraction(0))
        r = _sqrt_frac(-a)
        if r is not None:
            return (Fraction(0), r)
        return None
    s = _sqrt_frac(a * a + b * b)
    if s is None:
        return None
    for sign in (1, -1):
        p2 = (a + sign * s) / 2
        p = _sqrt_frac(p2)
        if p is None or p == 0:
            continue
        q = b / (2 * p)
        cand = (p, q)
        if _cmul(cand, cand) == (a, b):
            return cand
    return None


def _q2_mul(u, v):
    """Multiply in Q(i, sqrt2): u = (u0, u2) meaning u0 + u2*sqrt2."""
    return (
        _cadd(_cmul(u[0], v[0]), _cscale(_cmul(u[1], v[1]), 2)),
        _cadd(_cmul(u[0], v[1]), _cmul(u[1], v[0])),
    )


def _q2_add(u, v):
    return (_cadd(u[0], v[0]), _cadd(u[1], v[1]))


def _q2_scale(u, s: Fraction):
    return (_cscale(u[0], s), _cscale(u[1], s))


def _q2_inv(u):
    """Inverse in Q(i, sqrt2) of u = u0 + u2 sqrt2."""
    denom = _csub(_cmul(u[0], u[0]), _cscale(_cmul(u[1], u[1]), 2))
    inv_d = _cinv(denom)
    return (_cmul(u[0], inv_d), _cmul((-u[1][0], -u[1][1]), inv_d))


def _sqrt_q2(u):
    """Exact square root in Q(i, sqrt2) of u = u0 + u2 sqrt2, or None."""
    a, b = u
    zero = (Fraction(0), Fraction(0))
    if b == zero:
        r = _sqrt_di(a)
        if r is not None:
            return (r, zero)
        r = _sqrt_di(_cscale(a, Fraction(1, 2)))
        if r is not None:
            return (zero, r)  # (r sqrt2)^2 = 2 r^2 = a
        return None
    uconj = (a, (-b[0], -b[1]))
    norm = _q2_mul(u, uconj)[0]  # a^2 - 2 b^2 in Q(i)
    s = _sqrt_di(norm)
    if s is None:
        return None
    for sign in (1, -1):
        p2 = _cscale(_cadd(a, _cscale(s, Fraction(sign))), Fraction(1, 2))
        p = _sqrt_di(p2)
        if p is None or p == zero:
            continue
        q = _cmul(b, _cinv(_cscale(p, Fraction(2))))
        cand = (p, q)
        if _q2_mul(cand, cand) == u:
            return cand
    return None


def _tower_sqrt(coords: Sequence[Fraction]):
    """Exact square root in Q(i, sqrt2, sqrt3) of a tower element, or None."""
    slots = _tower_slots(coords)
    zero = (Fraction(0), Fraction(0))
    A = (slots[0], slots[1])  # parts without sqrt3
    B = (slots[2], slots[3])  # parts with sqrt3
    if B == (zero, zero):
        r = _sqrt_q2(A)
        if r is not None:
            return _tower_pack([r[0], r[1], zero, zero])
        r = _sqrt_q2(_q2_scale(A, Fraction(1, 3)))
        if r is not None:
            return _tower_pack([zero, zero, r[0], r[1]])  # (r sqrt3)^2 = 3 r^2 = A
        return None
    N = _q2_add(_q2_mul(A, A), _q2_scale(_q2_mul(B, B), Fraction(-3)))
    s = _sqrt_q2(N)
    if s is None:
        return None
    for sign in (1, -1):
        P2 = _q2_scale(_q2_add(A, _q2_scale(s, Fraction(sign))), Fraction(1, 2))
        P = _sqrt_q2(P2)
        if P is None:
            continue
        Q = _q2_mul(B, _q2_inv(_q2_scale(P, Fraction(2))))
        # choose sign of Q so that 2 P Q = B
        if _q2_scale(_q2_mul(P, Q), Fraction(2)) != B:
            Q = _q2_scale(Q, Fraction(-1))
        if (
            _q2_add(_q2_mul(P, P), _q2_scale(_q2_mul(Q, Q), Fraction(3))) == A
            and _q2_scale(_q2_mul(P, Q), Fraction(2)) == B
        ):
            return _tower_pack([P[0], P[1], Q[0], Q[1]])
    return None


def sqrt_element(x: Element, index: int) -> Element | None:
    """Exact square root in Q(zeta_index) (index must divide 24), or None.

    Returns a y with y*y == x exactly, or None when x is not a square in
    Q(zeta_24) (elements with indices dividing 24 all embed there).
    """
    if 24 % index != 0:
        raise ValueError("sqrt_element supports only indices dividing 24")
    y = _tower_sqrt(tower_coords(x, index))
    if y is None:
        return None
    f = field(index)
    cand = from_tower_coords(y, index)
    if f.eq(f.mul(cand, cand), x):
        return cand
    return None
