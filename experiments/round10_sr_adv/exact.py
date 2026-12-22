"""Fresh exact-arithmetic toolkit for the round-10 ``sr-adv`` replication lane.

This module is deliberately independent of every wave-1 lane module: it imports
only the Python standard library.  All numbers are exact rationals
(``fractions.Fraction``), Gaussian rationals ``Q(i)``, quadratic rationals
``Q(sqrt 2)``, cyclotomic integers ``Q(zeta_N)`` for power-of-two ``N``,
finite Laurent polynomials, truncated formal power series, or rational
intervals.  No floating point is used anywhere in this module.
"""
from __future__ import annotations

from fractions import Fraction
from math import isqrt
from functools import lru_cache

F = Fraction


def _is_zero(x) -> bool:
    if isinstance(x, GQ):
        return x.is_zero()
    if isinstance(x, Cyclo):
        return all(c == 0 for c in x.c)
    if isinstance(x, Quad):
        return x.a == 0 and x.b == 0
    return x == 0


def conj_elem(x):
    if hasattr(x, "conj"):
        return x.conj()
    if hasattr(x, "conjugate"):
        return x.conjugate()
    return x


class GQ:
    """Exact Gaussian rational a + b i with a, b in Q."""

    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        if isinstance(re, GQ):
            self.re, self.im = re.re, re.im
        else:
            self.re = F(re)
            self.im = F(im)

    @classmethod
    def zero(cls):
        return GQ(0, 0)

    @classmethod
    def one(cls):
        return GQ(1, 0)

    @classmethod
    def imag(cls):
        return GQ(0, 1)

    def is_zero(self):
        return self.re == 0 and self.im == 0

    def conj(self):
        return GQ(self.re, -self.im)

    def __add__(self, other):
        other = _as_gq(other)
        return GQ(self.re + other.re, self.im + other.im)

    __radd__ = __add__

    def __sub__(self, other):
        other = _as_gq(other)
        return GQ(self.re - other.re, self.im - other.im)

    def __rsub__(self, other):
        return _as_gq(other).__sub__(self)

    def __neg__(self):
        return GQ(-self.re, -self.im)

    def __mul__(self, other):
        other = _as_gq(other)
        return GQ(
            self.re * other.re - self.im * other.im,
            self.re * other.im + self.im * other.re,
        )

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = _as_gq(other)
        norm = other.re * other.re + other.im * other.im
        if norm == 0:
            raise ZeroDivisionError("GQ division by zero")
        return self * GQ(other.re / norm, -other.im / norm)

    def __rtruediv__(self, other):
        return _as_gq(other).__truediv__(self)

    def __pow__(self, n):
        if not isinstance(n, int):
            raise TypeError("GQ exponent must be int")
        if n < 0:
            return (GQ.one() / self) ** (-n)
        result = GQ.one()
        base = self
        while n:
            if n & 1:
                result = result * base
            base = base * base
            n >>= 1
        return result

    def __eq__(self, other):
        try:
            other = _as_gq(other)
        except TypeError:
            return NotImplemented
        return self.re == other.re and self.im == other.im

    def __hash__(self):
        return hash((self.re, self.im))

    def __repr__(self):
        return f"GQ({self.re},{self.im})"


def _as_gq(x):
    if isinstance(x, GQ):
        return x
    if isinstance(x, (int, Fraction)):
        return GQ(x, 0)
    raise TypeError(f"cannot convert {type(x)} to GQ")


class Quad:
    """Exact quadratic rational a + b sqrt2 with a, b in Q."""

    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = F(a)
        self.b = F(b)

    @classmethod
    def zero(cls):
        return Quad(0, 0)

    @classmethod
    def one(cls):
        return Quad(1, 0)

    @classmethod
    def sqrt2(cls):
        return Quad(0, 1)

    def conj(self):
        return Quad(self.a, -self.b)

    def __add__(self, other):
        other = _as_quad(other)
        return Quad(self.a + other.a, self.b + other.b)

    __radd__ = __add__

    def __sub__(self, other):
        other = _as_quad(other)
        return Quad(self.a - other.a, self.b - other.b)

    def __rsub__(self, other):
        return _as_quad(other).__sub__(self)

    def __neg__(self):
        return Quad(-self.a, -self.b)

    def __mul__(self, other):
        other = _as_quad(other)
        return Quad(
            self.a * other.a + 2 * self.b * other.b,
            self.a * other.b + self.b * other.a,
        )

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = _as_quad(other)
        norm = other.a * other.a - 2 * other.b * other.b
        if norm == 0:
            raise ZeroDivisionError("Quad division by zero")
        return self * Quad(other.a / norm, -other.b / norm)

    def __pow__(self, n):
        if n < 0:
            return (Quad.one() / self) ** (-n)
        result = Quad.one()
        base = self
        while n:
            if n & 1:
                result = result * base
            base = base * base
            n >>= 1
        return result

    def __eq__(self, other):
        try:
            other = _as_quad(other)
        except TypeError:
            return NotImplemented
        return self.a == other.a and self.b == other.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        return f"Quad({self.a},{self.b})"


def _as_quad(x):
    if isinstance(x, Quad):
        return x
    if isinstance(x, (int, Fraction)):
        return Quad(x, 0)
    raise TypeError(f"cannot convert {type(x)} to Quad")


class Cyclo:
    """Exact element of Q(zeta_N) for N a power of two >= 2.

    Uses the relation zeta_N^(N/2) = -1, so an element is a length d = N/2
    coefficient vector in the basis 1, zeta, ..., zeta^(d-1) over Q.
    """

    __slots__ = ("N", "c")

    def __init__(self, N, coeffs):
        if N < 2 or (N & (N - 1)) != 0:
            raise ValueError("Cyclo requires power-of-two N >= 2")
        d = N // 2
        c = [F(x) for x in coeffs]
        if len(c) < d:
            c = c + [F(0)] * (d - len(c))
        elif len(c) > d:
            raise ValueError("too many coefficients")
        self.N = N
        self.c = tuple(c)

    @classmethod
    def zero(cls, N):
        return cls(N, [])

    @classmethod
    def one(cls, N):
        return cls(N, [1])

    @classmethod
    def zeta_power(cls, N, k):
        d = N // 2
        k = k % N
        if k < d:
            vec = [F(0)] * d
            vec[k] = F(1)
            return cls(N, vec)
        vec = [F(0)] * d
        vec[k - d] = F(-1)
        return cls(N, vec)

    def __add__(self, other):
        other = self._coerce(other)
        return Cyclo(self.N, [a + b for a, b in zip(self.c, other.c)])

    __radd__ = __add__

    def __sub__(self, other):
        other = self._coerce(other)
        return Cyclo(self.N, [a - b for a, b in zip(self.c, other.c)])

    def __rsub__(self, other):
        return self._coerce(other).__sub__(self)

    def __neg__(self):
        return Cyclo(self.N, [-a for a in self.c])

    def __mul__(self, other):
        other = self._coerce(other)
        d = self.N // 2
        out = [F(0)] * d
        for i, a in enumerate(self.c):
            if a == 0:
                continue
            for j, b in enumerate(other.c):
                if b == 0:
                    continue
                e = i + j
                if e < d:
                    out[e] += a * b
                else:
                    out[e - d] -= a * b
        return Cyclo(self.N, out)

    __rmul__ = __mul__

    def __pow__(self, n):
        if n < 0:
            raise ValueError("negative powers not implemented; use conj for units")
        result = Cyclo.one(self.N)
        base = self
        while n:
            if n & 1:
                result = result * base
            base = base * base
            n >>= 1
        return result

    def conj(self):
        """Complex conjugation zeta_N -> zeta_N^{-1}; exact for power-of-two N."""
        d = self.N // 2
        out = [F(0)] * d
        for k, c in enumerate(self.c):
            if c == 0:
                continue
            target = (-k) % self.N
            if target < d:
                out[target] += c
            else:
                out[target - d] -= c
        return Cyclo(self.N, out)

    def _coerce(self, other):
        if isinstance(other, Cyclo):
            if other.N != self.N:
                raise ValueError("Cyclo field mismatch")
            return other
        if isinstance(other, (int, Fraction)):
            return Cyclo(self.N, [F(other)])
        raise TypeError(f"cannot coerce {type(other)} to Cyclo")

    def __eq__(self, other):
        try:
            other = self._coerce(other)
        except (TypeError, ValueError):
            return NotImplemented
        return self.c == other.c

    def __hash__(self):
        return hash((self.N, self.c))

    def __repr__(self):
        return f"Cyclo({self.N},{self.c})"


# ---------------------------------------------------------------------------
# Generic matrix helpers (elements supply +, *, unary -, conj, ==)
# ---------------------------------------------------------------------------


def mat_zero(rows, cols, like):
    z = like - like
    return [[z for _ in range(cols)] for _ in range(rows)]


def mat_identity(n, like):
    z = like - like
    one = like / like if hasattr(like, "__truediv__") else None
    if one is None:
        raise TypeError("element type lacks division")
    out = [[z for _ in range(n)] for _ in range(n)]
    for i in range(n):
        out[i][i] = one
    return out


def mat_mul(A, B):
    rows = len(A)
    cols = len(B[0])
    inner = len(B)
    out = [[None] * cols for _ in range(rows)]
    for i in range(rows):
        for j in range(cols):
            s = A[i][0] * B[0][j]
            for k in range(1, inner):
                s = s + A[i][k] * B[k][j]
            out[i][j] = s
    return out


def mat_add(A, B):
    return [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_sub(A, B):
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def mat_scale(A, c):
    return [[a * c for a in row] for row in A]


def mat_conj(A):
    return [[conj_elem(a) for a in row] for row in A]


def mat_transpose(A):
    return [list(row) for row in zip(*A)]


def mat_dag(A):
    return mat_transpose(mat_conj(A))


def mat_eq(A, B):
    return len(A) == len(B) and all(
        len(ra) == len(rb) and all(a == b for a, b in zip(ra, rb))
        for ra, rb in zip(A, B)
    )


def mat_trace(A):
    s = A[0][0]
    for i in range(1, len(A)):
        s = s + A[i][i]
    return s


def mat_det2(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


def mat_pow(A, n, one):
    size = len(A)
    z = one - one
    result = [[z for _ in range(size)] for _ in range(size)]
    for i in range(size):
        result[i][i] = one
    base = [row[:] for row in A]
    while n:
        if n & 1:
            result = mat_mul(result, base)
        base = mat_mul(base, base)
        n >>= 1
    return result


def mat_vec_mul(A, v):
    out = []
    for row in A:
        s = row[0] * v[0]
        for a, b in zip(row[1:], v[1:]):
            s = s + a * b
        out.append(s)
    return out


def mat_kron(A, B):
    za = A[0][0] - A[0][0]
    out = []
    for ra in A:
        for rb in B:
            out.append([a * b for a in ra for b in rb])
    return out


def exact_rank(rows):
    """Exact rank over a field; entries support +, *, -, ==, /."""
    M = [list(row) for row in rows]
    if not M:
        return 0
    nrows = len(M)
    ncols = len(M[0])
    rank = 0
    for col in range(ncols):
        pivot = None
        for r in range(rank, nrows):
            if not _is_zero(M[r][col]):
                pivot = r
                break
        if pivot is None:
            continue
        M[rank], M[pivot] = M[pivot], M[rank]
        pv = M[rank][col]
        for r in range(rank + 1, nrows):
            if not _is_zero(M[r][col]):
                factor = M[r][col] / pv
                for c in range(col, ncols):
                    M[r][c] = M[r][c] - factor * M[rank][c]
        rank += 1
        if rank == nrows:
            break
    return rank


# ---------------------------------------------------------------------------
# Sparse finite Laurent polynomials (multivariate integer exponents)
# ---------------------------------------------------------------------------


def lp_add(A, B):
    out = dict(A)
    for k, v in B.items():
        nv = out.get(k)
        if nv is None:
            if not _is_zero(v):
                out[k] = v
        else:
            s = nv + v
            if _is_zero(s):
                out.pop(k, None)
            else:
                out[k] = s
    return out


def lp_sub(A, B):
    return lp_add(A, {k: -v for k, v in B.items()})


def lp_scale(A, c):
    if _is_zero(c):
        return {}
    out = {}
    for k, v in A.items():
        w = v * c
        if not _is_zero(w):
            out[k] = w
    return out


def lp_mul(A, B):
    out = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            key = tuple(x + y for x, y in zip(ka, kb))
            w = va * vb
            if key in out:
                s = out[key] + w
                if _is_zero(s):
                    out.pop(key, None)
                else:
                    out[key] = s
            elif not _is_zero(w):
                out[key] = w
    return out


def lp_conj(A):
    return {k: conj_elem(v) for k, v in A.items()}


def lp_dag(A):
    """Adjoint on the unit torus: conjugate coefficients and negate exponents."""
    return {tuple(-e for e in k): conj_elem(v) for k, v in A.items()}


def lpmat_mul(A, B):
    rows = len(A)
    cols = len(B[0])
    inner = len(B)
    out = [[{} for _ in range(cols)] for _ in range(rows)]
    for i in range(rows):
        for j in range(cols):
            acc = {}
            for k in range(inner):
                acc = lp_add(acc, lp_mul(A[i][k], B[k][j]))
            out[i][j] = acc
    return out


def lpmat_dag(A):
    return [[lp_dag(x) for x in row] for row in mat_transpose(A)]


def lpmat_sub(A, B):
    return [[lp_sub(a, b) for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


# ---------------------------------------------------------------------------
# Truncated univariate power series over Q
# ---------------------------------------------------------------------------


class SerQ:
    """Truncated formal power series over Q in one variable."""

    __slots__ = ("c", "N")

    def __init__(self, coeffs=(), N=None):
        coeffs = [F(x) for x in coeffs]
        if N is None:
            N = max(len(coeffs) - 1, 0)
        self.N = N
        c = coeffs[: N + 1] + [F(0)] * max(0, N + 1 - len(coeffs))
        self.c = tuple(c)

    @classmethod
    def zero(cls, N):
        return cls([], N)

    @classmethod
    def one(cls, N):
        return cls([1], N)

    @classmethod
    def const(cls, value, N):
        return cls([value], N)

    @classmethod
    def var(cls, N):
        return cls([0, 1], N)

    def coeff(self, k):
        return self.c[k] if 0 <= k <= self.N else F(0)

    def truncate(self, N):
        return SerQ(self.c, N)

    def __add__(self, other):
        if isinstance(other, (int, Fraction)):
            other = SerQ.const(other, self.N)
        N = min(self.N, other.N)
        return SerQ([self.coeff(k) + other.coeff(k) for k in range(N + 1)], N)

    __radd__ = __add__

    def __sub__(self, other):
        if isinstance(other, (int, Fraction)):
            other = SerQ.const(other, self.N)
        N = min(self.N, other.N)
        return SerQ([self.coeff(k) - other.coeff(k) for k in range(N + 1)], N)

    def __rsub__(self, other):
        return SerQ.const(other, self.N) - self

    def __neg__(self):
        return SerQ([-x for x in self.c], self.N)

    def scale(self, c):
        c = F(c)
        return SerQ([c * x for x in self.c], self.N)

    def __mul__(self, other):
        if isinstance(other, (int, Fraction)):
            return self.scale(other)
        N = min(self.N, other.N)
        out = [F(0)] * (N + 1)
        for i in range(N + 1):
            ai = self.coeff(i)
            if ai == 0:
                continue
            for j in range(N + 1 - i):
                bj = other.coeff(j)
                if bj:
                    out[i + j] += ai * bj
        return SerQ(out, N)

    __rmul__ = __mul__

    def __pow__(self, n):
        if n < 0:
            return (SerQ.one(self.N) / self) ** (-n)
        result = SerQ.one(self.N)
        base = self
        for _ in range(n):
            result = result * base
        return result

    def inv(self):
        a0 = self.c[0]
        if a0 == 0:
            raise ZeroDivisionError("series has zero constant term")
        N = self.N
        out = [F(0)] * (N + 1)
        out[0] = F(1) / a0
        for n in range(1, N + 1):
            s = F(0)
            for k in range(1, n + 1):
                s += self.c[k] * out[n - k]
            out[n] = -s / a0
        return SerQ(out, N)

    def __truediv__(self, other):
        if isinstance(other, (int, Fraction)):
            return self.scale(F(1) / F(other))
        return self * other.inv()

    def deriv(self):
        return SerQ([(k + 1) * self.coeff(k + 1) for k in range(self.N)], self.N)

    def sqrt(self):
        """Series square root when the constant term is a rational square."""
        a0 = self.c[0]
        if a0 < 0:
            raise ValueError("negative constant term in rational sqrt")
        num = isqrt(a0.numerator)
        den = isqrt(a0.denominator)
        if num * num != a0.numerator or den * den != a0.denominator:
            raise ValueError(f"constant term {a0} is not a rational square")
        b0 = F(num, den)
        N = self.N
        out = [F(0)] * (N + 1)
        out[0] = b0
        for n in range(1, N + 1):
            s = self.c[n] if n < len(self.c) else F(0)
            for k in range(1, n):
                s -= out[k] * out[n - k]
            out[n] = s / (2 * b0)
        return SerQ(out, N)

    def eval_series_comp(self, inner):
        """Compose self(inner) where inner has zero constant term."""
        if inner.c[0] != 0:
            raise ValueError("composition requires zero inner constant")
        N = min(self.N, inner.N)
        result = SerQ.zero(N)
        power = SerQ.one(N)
        for k, ak in enumerate(self.c[: N + 1]):
            if ak:
                result = result + power.scale(ak)
            power = power * inner
            power = SerQ(power.c, N)
        return result

    def __repr__(self):
        return f"SerQ({list(self.c)})"


def ser_sin(s):
    """sin of a Q-series with zero constant term (truncated to s.N)."""
    if s.c[0] != 0:
        raise ValueError("ser_sin requires zero constant term")
    N = s.N
    s2 = s * s
    result = SerQ.zero(N)
    term = s
    result = result + term
    n = 1
    while 2 * n + 1 <= N:
        term = SerQ((term * s2).c, N).scale(F(-1, (2 * n) * (2 * n + 1)))
        result = result + term
        n += 1
    return result


def ser_cos(s):
    """cos of a Q-series with zero constant term (truncated to s.N)."""
    if s.c[0] != 0:
        raise ValueError("ser_cos requires zero constant term")
    N = s.N
    s2 = s * s
    term = SerQ.one(N)
    result = term
    n = 1
    while 2 * n <= N:
        term = SerQ((term * s2).c, N).scale(F(-1, (2 * n - 1) * (2 * n)))
        result = result + term
        n += 1
    return result


def ser_atan(s):
    """arctan of a Q-series with zero constant term."""
    if s.c[0] != 0:
        raise ValueError("ser_atan requires zero constant term")
    N = s.N
    result = SerQ.zero(N)
    power = s
    s2 = s * s
    for n in range(N + 1):
        sign = 1 if n % 2 == 0 else -1
        term = SerQ(power.c, N).scale(F(sign) / F(2 * n + 1))
        result = result + term
        power = SerQ((power * s2).c, N)
    return result


# ---------------------------------------------------------------------------
# Truncated multivariate polynomials over Q (total-degree cap)
# ---------------------------------------------------------------------------


class PolyMV:
    """Sparse multivariate polynomial over Q truncated by total degree."""

    __slots__ = ("nv", "D", "terms")

    def __init__(self, nv, terms=None, D=None):
        self.nv = nv
        if D is None:
            D = max((sum(k) for k in (terms or {})), default=0)
        self.D = D
        clean = {}
        for k, v in (terms or {}).items():
            v = F(v)
            if v != 0 and sum(k) <= D:
                clean[tuple(k)] = clean.get(tuple(k), F(0)) + v
                if clean[tuple(k)] == 0:
                    del clean[tuple(k)]
        self.terms = clean

    @classmethod
    def zero(cls, nv, D):
        return cls(nv, {}, D)

    @classmethod
    def const(cls, value, nv, D):
        return cls(nv, {(0,) * nv: F(value)}, D)

    @classmethod
    def var(cls, nv, index, D):
        e = [0] * nv
        e[index] = 1
        return cls(nv, {tuple(e): F(1)}, D)

    def _check(self, other):
        if isinstance(other, (int, Fraction)):
            return PolyMV.const(other, self.nv, self.D)
        if other.nv != self.nv:
            raise ValueError("PolyMV variable count mismatch")
        return other

    def __add__(self, other):
        other = self._check(other)
        D = min(self.D, other.D)
        out = dict(self.terms)
        for k, v in other.terms.items():
            if sum(k) <= D:
                out[k] = out.get(k, F(0)) + v
                if out[k] == 0:
                    del out[k]
        return PolyMV(self.nv, {k: v for k, v in out.items() if sum(k) <= D}, D)

    __radd__ = __add__

    def __sub__(self, other):
        other = self._check(other)
        return self + (-other)

    def __rsub__(self, other):
        return self._check(other) - self

    def __neg__(self):
        return PolyMV(self.nv, {k: -v for k, v in self.terms.items()}, self.D)

    def scale(self, c):
        c = F(c)
        if c == 0:
            return PolyMV.zero(self.nv, self.D)
        return PolyMV(self.nv, {k: v * c for k, v in self.terms.items()}, self.D)

    def __mul__(self, other):
        if isinstance(other, (int, Fraction)):
            return self.scale(other)
        D = min(self.D, other.D)
        out = {}
        for ka, va in self.terms.items():
            for kb, vb in other.terms.items():
                key = tuple(x + y for x, y in zip(ka, kb))
                if sum(key) > D:
                    continue
                out[key] = out.get(key, F(0)) + va * vb
                if out[key] == 0:
                    del out[key]
        return PolyMV(self.nv, out, D)

    __rmul__ = __mul__

    def __pow__(self, n):
        result = PolyMV.const(1, self.nv, self.D)
        for _ in range(n):
            result = result * self
        return result

    def substitute_powers(self, mapping, D):
        """Substitute variable i -> mapping[i] (a PolyMV in possibly more vars)."""
        nv_new = mapping[0].nv if mapping else self.nv
        out = PolyMV.zero(nv_new, D)
        for exp, coeff in self.terms.items():
            term = PolyMV.const(coeff, nv_new, D)
            for i, e in enumerate(exp):
                if e:
                    term = term * (mapping[i] ** e)
            out = out + term
        return PolyMV(out.nv, {k: v for k, v in out.terms.items() if sum(k) <= D}, D)

    def coeff_of(self, exp):
        return self.terms.get(tuple(exp), F(0))

    def __eq__(self, other):
        try:
            other = self._check(other)
        except (ValueError, TypeError):
            return NotImplemented
        return self.terms == other.terms

    def __repr__(self):
        return f"PolyMV(nv={self.nv},D={self.D},terms={self.terms})"


# ---------------------------------------------------------------------------
# Rational intervals and certified elementary bounds
# ---------------------------------------------------------------------------


class Interval:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = F(lo if hi is None else hi)
        if self.lo > self.hi:
            raise ValueError("empty interval")

    @classmethod
    def point(cls, x):
        return cls(x, x)

    def width(self):
        return self.hi - self.lo

    def __add__(self, other):
        other = _as_interval(other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __sub__(self, other):
        other = _as_interval(other)
        return Interval(self.lo - other.hi, self.hi - other.lo)

    def __rsub__(self, other):
        return _as_interval(other) - self

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def scale(self, c):
        c = F(c)
        if c >= 0:
            return Interval(c * self.lo, c * self.hi)
        return Interval(c * self.hi, c * self.lo)

    def __mul__(self, other):
        other = _as_interval(other)
        vals = (
            self.lo * other.lo,
            self.lo * other.hi,
            self.hi * other.lo,
            self.hi * other.hi,
        )
        return Interval(min(vals), max(vals))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = _as_interval(other)
        if other.lo <= 0 <= other.hi:
            raise ZeroDivisionError("interval division crosses zero")
        return self * Interval(F(1) / other.hi, F(1) / other.lo)

    def pow_int(self, n):
        if n < 0:
            return Interval.point(1) / self.pow_int(-n)
        if n == 0:
            return Interval.point(1)
        if n % 2 == 0:
            if self.lo >= 0:
                return Interval(self.lo ** n, self.hi ** n)
            if self.hi <= 0:
                return Interval(self.hi ** n, self.lo ** n)
            return Interval(F(0), max(self.lo ** n, self.hi ** n))
        return Interval(self.lo ** n, self.hi ** n)

    def __repr__(self):
        return f"Interval[{self.lo},{self.hi}]"


def _as_interval(x):
    if isinstance(x, Interval):
        return x
    return Interval.point(F(x))


def interval_sin_point(x: Fraction, terms: int = 12) -> Interval:
    """Rigorous enclosure of sin(x) for rational |x| <= 1 by alternating series."""
    x = F(x)
    if abs(x) > 1:
        raise ValueError("interval_sin_point declared for |x| <= 1")
    partials = []
    term = x
    s = term
    partials.append(s)
    for k in range(1, terms + 1):
        term = -term * x * x / F((2 * k) * (2 * k + 1))
        s = s + term
        partials.append(s)
    last = partials[-1]
    prev = partials[-2]
    return Interval(min(last, prev), max(last, prev))


def interval_cos_point(x: Fraction, terms: int = 12) -> Interval:
    """Rigorous enclosure of cos(x) for rational |x| <= 1 by alternating series."""
    x = F(x)
    if abs(x) > 1:
        raise ValueError("interval_cos_point declared for |x| <= 1")
    partials = [F(1)]
    term = F(1)
    s = F(1)
    for k in range(1, terms + 1):
        term = -term * x * x / F((2 * k - 1) * (2 * k))
        s = s + term
        partials.append(s)
    last = partials[-1]
    prev = partials[-2]
    return Interval(min(last, prev), max(last, prev))


@lru_cache(maxsize=None)
def arcsin_coeff(n: int) -> Fraction:
    """c_n in arcsin(x) = sum_n c_n x^(2n+1), c_n = binom(2n,n)/(4^n (2n+1))."""
    # c_0 = 1; c_{n+1}/c_n = (2n+1)^2 / ((2n+2)(2n+3))
    c = F(1)
    for k in range(n):
        c = c * F((2 * k + 1) ** 2, (2 * k + 2) * (2 * k + 3))
    return c


def interval_arcsin_positive(x: Fraction, terms: int = 20) -> Interval:
    """Rigorous enclosure of arcsin(x) for rational 0 <= x <= 7/8.

    Uses the positive-coefficient Taylor series and geometric tail bound
    (term ratio <= x^2 < 1).
    """
    x = F(x)
    if x < 0 or x > F(7, 8):
        raise ValueError("interval_arcsin_positive declared for 0 <= x <= 7/8")
    s = F(0)
    powers = x  # x^(2n+1)
    x2 = x * x
    for n in range(terms):
        s += arcsin_coeff(n) * powers
        powers *= x2
    # next term is n=terms; tail ratio <= x^2
    next_term = arcsin_coeff(terms) * powers
    tail_upper = next_term / (1 - x2)
    return Interval(s, s + tail_upper)


def interval_arcsin_nonneg_diff(x: Fraction, terms: int = 24) -> Interval:
    """Enclosure of arcsin(x) for 0 <= x < 1 with the same positive series."""
    x = F(x)
    if x < 0 or x >= 1:
        raise ValueError("interval_arcsin_nonneg_diff declared for 0 <= x < 1")
    s = F(0)
    powers = x
    x2 = x * x
    for n in range(terms):
        s += arcsin_coeff(n) * powers
        powers *= x2
    next_term = arcsin_coeff(terms) * powers
    tail_upper = next_term / (1 - x2)
    return Interval(s, s + tail_upper)


# Precomputed G-coefficients g_n = 2^(2n+1) / (n^2 * binom(2n,n))
@lru_cache(maxsize=None)
def g_coeff(n: int) -> Fraction:
    """Coefficient of t^n in G(t) = 4 arcsin^2(sqrt t)."""
    # binom(2n,n)
    b = 1
    for k in range(n):
        b = b * (n + k + 1) // (k + 1)
    return F(2 ** (2 * n + 1), n * n * b)


def interval_G_positive(t: Interval, terms: int = 24) -> Interval:
    """Rigorous enclosure of G(t) = 4 arcsin^2(sqrt t) for 0 <= t <= 4/5.

    G(t) = sum_{n>=1} g_n t^n with g_n > 0 and sum_{n>=1} g_n = pi^2 < 10.
    """
    t_lo, t_hi = t.lo, t.hi
    if t_lo < 0 or t_hi > F(4, 5):
        raise ValueError("interval_G_positive declared for 0 <= t <= 4/5")
    lower = F(0)
    upper = F(0)
    p_lo = F(1)
    p_hi = F(1)
    for n in range(1, terms + 1):
        g = g_coeff(n)
        p_lo *= t_lo
        p_hi *= t_hi
        lower += g * p_lo
        upper += g * p_hi
    upper += 10 * (t_hi ** (terms + 1))
    return Interval(lower, upper)


def sinh_half_upper(terms: int = 8) -> Fraction:
    """Exact rational upper bound on sinh(1/2) from its positive Taylor series."""
    x = F(1, 2)
    s = F(0)
    term = x
    n = 0
    while n < terms:
        s += term
        n += 1
        term = term * x * x / F((2 * n) * (2 * n + 1))
    # remainder bounded by geometric ratio <= x^2/((2n+1)(2n+2))
    ratio = x * x / F((2 * n + 1) * (2 * n + 2))
    if ratio >= 1:
        raise ValueError("insufficient terms")
    return s + term / (1 - ratio)


def exact_sqrt_rational(x: Fraction):
    """Return Fraction r with r^2 = x, or None."""
    x = F(x)
    if x < 0:
        return None
    num = isqrt(x.numerator)
    den = isqrt(x.denominator)
    if num * num == x.numerator and den * den == x.denominator:
        return F(num, den)
    return None


def interval_arctan_alt(x: Fraction, terms: int = 30) -> Interval:
    """Rigorous enclosure of arctan(x) for rational 0 <= x <= 1.

    The Taylor series sum (-1)^n x^(2n+1)/(2n+1) is alternating with
    decreasing terms, so consecutive partial sums enclose the value.
    """
    x = F(x)
    if x < 0 or x > 1:
        raise ValueError("interval_arctan_alt declared for 0 <= x <= 1")
    s = F(0)
    term = x
    partials = [s]
    for n in range(terms):
        s += term / F(2 * n + 1)
        partials.append(s)
        term = -term * x * x
    return Interval(min(partials[-1], partials[-2]), max(partials[-1], partials[-2]))


def pi_interval(terms: int = 24) -> Interval:
    """Machin formula pi = 16 arctan(1/5) - 4 arctan(1/239)."""
    a = interval_arctan_alt(F(1, 5), terms)
    b = interval_arctan_alt(F(1, 239), terms)
    return Interval(16 * a.lo - 4 * b.hi, 16 * a.hi - 4 * b.lo)


def sqrt_rational_interval(n: int, scale: int = 1000) -> Interval:
    """Rational enclosure of sqrt(n) for positive integer n."""
    if n < 0:
        raise ValueError("negative radicand")
    lo_int = isqrt(n * scale * scale)
    hi_int = lo_int if lo_int * lo_int == n * scale * scale else lo_int + 1
    return Interval(F(lo_int, scale), F(hi_int, scale))


def dec_str(x, digits: int = 8) -> str:
    """Truncated decimal string for a rational (display/preview only)."""
    x = F(x)
    sign = "-" if x < 0 else ""
    num = abs(x.numerator)
    den = x.denominator
    scaled = (num * (10 ** digits)) // den
    ip = scaled // (10 ** digits)
    fp = scaled % (10 ** digits)
    return f"{sign}{ip}.{fp:0{digits}d}"
