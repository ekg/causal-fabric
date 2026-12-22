"""Round-10 lane W6 ``qca-doubling``: exact fermion-doubling / lattice-obstruction certificates.

All certificates use exact arithmetic in the number field ``Q(i, sqrt2)``
(``FieldNum``), exact univariate polynomials over that field (``Poly``) and
exact multivariate Laurent polynomials with integer exponents (``MPoly``).
No floating point is used in any certificate; floating-point checks live only
in ``run_all``'s explicitly labelled ``numerically_supported`` section.

Conventions (declared once, used by every symbol in this module)
-----------------------------------------------------------------
* Lattice spacing ``a``, time step ``tau``, speed unit ``c = a / tau``.
  Dimensionless momentum ``theta = k*a``; the Brillouin zone is
  ``T^d = R^d / (2*pi*Z)^d`` and ``z_j = exp(i*theta_j)`` on the unit torus
  ``|z_j| = 1``.
* Fourier convention ``|k> = sum_n exp(-i k a n) |n>``.  The right-shift
  operator ``T`` with ``(T psi)_n = psi_{n-1}`` has symbol ``z = exp(i theta)``;
  therefore ``sin(theta) = (z - z^{-1}) / (2 i)`` and
  ``cos(theta) = (z + z^{-1}) / 2``.
* Hamiltonian symbols are Hermitian ``m x m`` Laurent-polynomial matrices
  ``H(theta) = sum_{r in S} h_r exp(i r.theta)`` with finite support ``S``
  (finite-range locality).  Units ``a = 1`` are used in symbolic symbols
  unless an explicit ``1/a`` is restored; restoring ``a`` multiplies every
  ``sin(theta_j)`` by ``1/a`` and does not change any zero mode.
* QCA symbols are ``2 x 2`` unitary Laurent-polynomial matrices ``U(theta)``
  whose eigenvalues are written ``exp(-i omega(theta) tau)``.  A *gap closing
  at quasienergy* ``lambda = exp(i phi)`` (``phi in {0, pi}`` in this lane)
  is a momentum ``theta`` with ``det(U(theta) - lambda I) = 0``.
* Zero-mode / gap-closing loci are reported as exact finite sets of torus
  points; a "wrapper" certificate (symbolic polynomial identity, exact
  factorization over ``z``, cyclotomic/root-of-unity check, exact finite-ring
  nullity) is kept separate from bounded scans.

The four declared Hamiltonian families are

* ``d=1`` naive Dirac:  ``H = sin(theta_1) sigma_x + m sigma_z``;
* ``d=2`` naive Dirac:  ``H = sin(theta_1) sigma_x + sin(theta_2) sigma_y + m sigma_z``;
* ``d=3`` naive Weyl (2-component): ``H = sum_j sin(theta_j) sigma_j``;
* ``d=3`` naive Dirac (4-component, chiral basis):
  ``H = [[-sigma.s, m I_2], [m I_2, sigma.s]]``;
* Wilson variants add the momentum-dependent mass texture
  ``M(theta) = m + r sum_j (1 - cos theta_j)`` in place of ``m``.

The declared QCA families are

* coined walk ``U_1(t) = S(theta) C(t)`` with
  ``S(theta) = diag(z, z^{-1})`` and
  ``C(t) = cos(theta_c) I - i sin(theta_c) sigma_x`` parametrized by the
  rational half-angle parameter ``t = tan(theta_c/2)``;
* symmetric split-step walk ``U_2 = C_h S(theta) C_h`` with ``C_h = C(t_h)``;
* the Hadamard walk ``U_H = S(theta) H`` with
  ``H = (1/sqrt(2)) [[1, 1], [1, -1]]``.
"""

from __future__ import annotations

from fractions import Fraction as Fr
from math import gcd as _int_gcd

# ---------------------------------------------------------------------------
# Exact number field Q(i, sqrt2)
# ---------------------------------------------------------------------------


def _fr(x) -> Fr:
    if isinstance(x, Fr):
        return x
    if isinstance(x, int):
        return Fr(x)
    if isinstance(x, str):
        return Fr(x)
    return Fr(x)



def _as_field_or_none(x):
    if isinstance(x, FieldNum):
        return x
    if isinstance(x, (int, Fr)):
        return FieldNum.rat(x)
    return None

class FieldNum:
    """Exact element ``a + b*i + c*sqrt(2) + d*i*sqrt(2)`` of ``Q(i, sqrt2)``."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a=0, b=0, c=0, d=0):
        self.a = _fr(a)
        self.b = _fr(b)
        self.c = _fr(c)
        self.d = _fr(d)

    # constructors
    @staticmethod
    def rat(x) -> "FieldNum":
        return FieldNum(x, 0, 0, 0)

    @staticmethod
    def imag(x) -> "FieldNum":
        return FieldNum(0, x, 0, 0)

    @staticmethod
    def sqrt2(x) -> "FieldNum":
        return FieldNum(0, 0, x, 0)

    @staticmethod
    def isqrt2(x) -> "FieldNum":
        return FieldNum(0, 0, 0, x)

    def __repr__(self) -> str:
        return f"FieldNum({self.to_str()})"

    def to_str(self) -> str:
        terms = []
        for val, suffix in (
            (self.a, ""),
            (self.b, "i"),
            (self.c, "sqrt2"),
            (self.d, "i*sqrt2"),
        ):
            if val == 0:
                continue
            if not terms:
                terms.append(f"{val}{suffix}" if suffix else f"{val}")
            else:
                sign = "+" if val > 0 else "-"
                mag = abs(val)
                terms.append(f"{sign} {mag}{suffix}" if suffix else f"{sign} {mag}")
        if not terms:
            return "0"
        return " ".join(terms)

    # comparison / zero tests
    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0 and self.c == 0 and self.d == 0

    def __eq__(self, other) -> bool:
        if not isinstance(other, FieldNum):
            if isinstance(other, (int, Fr)):
                other = FieldNum.rat(other)
            else:
                return NotImplemented
        return (self.a, self.b, self.c, self.d) == (other.a, other.b, other.c, other.d)

    def __ne__(self, other) -> bool:
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def __hash__(self) -> int:
        return hash((self.a, self.b, self.c, self.d))

    # addition
    def __add__(self, other) -> "FieldNum":
        other = _as_field_or_none(other)
        if other is None:
            return NotImplemented
        return FieldNum(
            self.a + other.a, self.b + other.b, self.c + other.c, self.d + other.d
        )

    __radd__ = __add__

    def __neg__(self) -> "FieldNum":
        return FieldNum(-self.a, -self.b, -self.c, -self.d)

    def __sub__(self, other) -> "FieldNum":
        other = _as_field_or_none(other)
        if other is None:
            return NotImplemented
        return FieldNum(
            self.a - other.a, self.b - other.b, self.c - other.c, self.d - other.d
        )

    def __rsub__(self, other) -> "FieldNum":
        return (-self) + other

    # multiplication
    def __mul__(self, other) -> "FieldNum":
        other = _as_field_or_none(other)
        if other is None:
            return NotImplemented
        a, b, c, d = self.a, self.b, self.c, self.d
        e, f, g, h = other.a, other.b, other.c, other.d
        # (x1 + y1 r)(x2 + y2 r) = (x1 x2 + 2 y1 y2) + (x1 y2 + y1 x2) r, r^2 = 2
        p1r, p1i = a * e - b * f, a * f + b * e
        p2r, p2i = c * g - d * h, c * h + d * g
        p3r, p3i = a * g - b * h, a * h + b * g
        p4r, p4i = c * e - d * f, c * f + d * e
        return FieldNum(p1r + 2 * p2r, p1i + 2 * p2i, p3r + p4r, p3i + p4i)

    __rmul__ = __mul__

    def __pow__(self, n: int) -> "FieldNum":
        if n < 0:
            return self.inv() ** (-n)
        result = FieldNum.rat(1)
        base = self
        e = n
        while e:
            if e & 1:
                result = result * base
            base = base * base
            e >>= 1
        return result

    def inv(self) -> "FieldNum":
        if self.is_zero():
            raise ZeroDivisionError("zero has no inverse in Q(i, sqrt2)")
        a, b, c, d = self.a, self.b, self.c, self.d
        if c == 0 and d == 0:
            den = a * a + b * b
            return FieldNum(a / den, -b / den, 0, 0)
        # write x = x1 + y1 r with x1 = a + b i, y1 = c + d i, r = sqrt2.
        # 1/x = (x1 - y1 r) / (x1^2 - 2 y1^2), and x1^2 - 2 y1^2 is in Q(i).
        x1sq_r, x1sq_i = a * a - b * b, 2 * a * b
        y1sq_r, y1sq_i = c * c - d * d, 2 * c * d
        nr, ni = x1sq_r - 2 * y1sq_r, x1sq_i - 2 * y1sq_i
        den = nr * nr + ni * ni
        if den == 0:
            raise ZeroDivisionError("zero norm")
        inv_r, inv_i = nr / den, -ni / den
        # (x1 - y1 r) * (inv_r + inv_i i)
        ar = a * inv_r - b * inv_i
        ai = a * inv_i + b * inv_r
        cr = -(c * inv_r - d * inv_i)
        ci = -(c * inv_i + d * inv_r)
        return FieldNum(ar, ai, cr, ci)

    def __truediv__(self, other) -> "FieldNum":
        other = _as_field_or_none(other)
        if other is None:
            return NotImplemented
        return self * other.inv()

    def __rtruediv__(self, other) -> "FieldNum":
        other = _as_field_or_none(other)
        if other is None:
            return NotImplemented
        return other * self.inv()

    # conjugations
    def conj_complex(self) -> "FieldNum":
        return FieldNum(self.a, -self.b, self.c, -self.d)

    def conj_sqrt2(self) -> "FieldNum":
        return FieldNum(self.a, self.b, -self.c, -self.d)

    def is_real(self) -> bool:
        return self.b == 0 and self.d == 0

    def real_sign(self) -> int:
        """Exact sign of a real element ``a + c*sqrt2``."""
        if not self.is_real():
            raise ValueError("real_sign requires a real element of Q(sqrt2)")
        a, c = self.a, self.c
        if c == 0:
            return (a > 0) - (a < 0)
        if a == 0:
            return (c > 0) - (c < 0)
        sa = 1 if a > 0 else -1
        sc = 1 if c > 0 else -1
        if sa == sc:
            return sa
        if a * a > 2 * c * c:
            return sa
        if 2 * c * c > a * a:
            return sc
        return 0


F0 = FieldNum.rat(0)
F1 = FieldNum.rat(1)
FI = FieldNum.imag(1)
FSQRT2 = FieldNum.sqrt2(1)
INV_SQRT2 = FieldNum(0, 0, Fr(1, 2), 0)  # 1/sqrt2 = sqrt2/2


def F(x) -> FieldNum:
    """Coerce a rational/integer/FieldNum to FieldNum."""
    if isinstance(x, FieldNum):
        return x
    return FieldNum.rat(x)


# ---------------------------------------------------------------------------
# Exact multivariate Laurent polynomials (integer exponents)
# ---------------------------------------------------------------------------


class MPoly:
    """Sparse polynomial in declared variables with integer (possibly negative) exponents."""

    __slots__ = ("vars", "terms")

    def __init__(self, vars, terms=None):
        self.vars = tuple(vars)
        clean = {}
        for exps, coeff in (terms or {}).items():
            coeff = coeff if isinstance(coeff, FieldNum) else FieldNum.rat(coeff)
            if not coeff.is_zero():
                clean[tuple(int(e) for e in exps)] = coeff
        self.terms = clean

    # constructors
    @staticmethod
    def zero(vars) -> "MPoly":
        return MPoly(vars, {})

    @staticmethod
    def one(vars) -> "MPoly":
        return MPoly.const(vars, F1)

    @staticmethod
    def const(vars, c) -> "MPoly":
        vars = tuple(vars)
        c = F(c)
        if c.is_zero():
            return MPoly(vars, {})
        return MPoly(vars, {(0,) * len(vars): c})

    @staticmethod
    def var(vars, name) -> "MPoly":
        vars = tuple(vars)
        idx = vars.index(name)
        exps = [0] * len(vars)
        exps[idx] = 1
        return MPoly(vars, {tuple(exps): F1})

    @staticmethod
    def monomial(vars, exps, coeff) -> "MPoly":
        return MPoly(vars, {tuple(exps): F(coeff)})

    def is_zero(self) -> bool:
        return not self.terms

    def __bool__(self) -> bool:
        return bool(self.terms)

    def __eq__(self, other) -> bool:
        if not isinstance(other, MPoly):
            return NotImplemented
        return self.vars == other.vars and self.terms == other.terms

    def __ne__(self, other) -> bool:
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def __add__(self, other) -> "MPoly":
        if not isinstance(other, MPoly):
            other = MPoly.const(self.vars, other)
        if other.vars != self.vars:
            raise ValueError("MPoly vars mismatch")
        terms = dict(self.terms)
        for exps, coeff in other.terms.items():
            new = terms.get(exps, F0) + coeff
            if new.is_zero():
                terms.pop(exps, None)
            else:
                terms[exps] = new
        return MPoly(self.vars, terms)

    __radd__ = __add__

    def __neg__(self) -> "MPoly":
        return MPoly(self.vars, {k: -v for k, v in self.terms.items()})

    def __sub__(self, other) -> "MPoly":
        if not isinstance(other, MPoly):
            other = MPoly.const(self.vars, other)
        return self + (-other)

    def __rsub__(self, other) -> "MPoly":
        return (-self) + other

    def __mul__(self, other) -> "MPoly":
        if not isinstance(other, MPoly):
            other = MPoly.const(self.vars, other)
        if other.vars != self.vars:
            raise ValueError("MPoly vars mismatch")
        terms = {}
        for e1, c1 in self.terms.items():
            for e2, c2 in other.terms.items():
                exps = tuple(a + b for a, b in zip(e1, e2))
                new = terms.get(exps, F0) + c1 * c2
                if new.is_zero():
                    terms.pop(exps, None)
                else:
                    terms[exps] = new
        return MPoly(self.vars, terms)

    __rmul__ = __mul__

    def scale(self, c) -> "MPoly":
        c = F(c)
        if c.is_zero():
            return MPoly.zero(self.vars)
        return MPoly(self.vars, {k: v * c for k, v in self.terms.items()})

    def __pow__(self, n: int) -> "MPoly":
        if n < 0:
            raise ValueError("negative powers of MPoly not supported")
        result = MPoly.one(self.vars)
        base = self
        e = n
        while e:
            if e & 1:
                result = result * base
            base = base * base
            e >>= 1
        return result

    def torus_conj(self, z_names) -> "MPoly":
        """Conjugate coefficients and send z -> z^{-1} for the listed momentum variables."""
        z_idx = {self.vars.index(name) for name in z_names if name in self.vars}
        terms = {}
        for exps, coeff in self.terms.items():
            new_exps = tuple(-e if i in z_idx else e for i, e in enumerate(exps))
            terms[new_exps] = coeff.conj_complex()
        return MPoly(self.vars, terms)

    def evaluate_num(self, assign) -> FieldNum:
        total = F0
        for exps, coeff in self.terms.items():
            term = coeff
            for name, e in zip(self.vars, exps):
                if e == 0:
                    continue
                val = F(assign[name])
                if e > 0:
                    term = term * (val ** e)
                else:
                    if val.is_zero():
                        raise ZeroDivisionError("negative exponent evaluated at zero")
                    term = term * (val.inv() ** (-e))
            total = total + term
        return total

    def to_uni_poly(self):
        """For a one-variable MPoly return ``(Poly, shift)`` with ``self = z^shift * Poly``."""
        if len(self.vars) != 1:
            raise ValueError("to_uni_poly requires one variable")
        return _uni_from_terms({e[0]: c for e, c in self.terms.items()})

    def to_bivariate_z_poly(self, z_name, coeff_name):
        """Return ``(coeff_list, shift)`` for a 2-variable MPoly.

        The returned list holds ``Poly`` objects in the second variable such
        that ``self = z^shift * sum_k z^k coeff_list[k]``.
        """
        if len(self.vars) != 2:
            raise ValueError("to_bivariate_z_poly requires two variables")
        zi = self.vars.index(z_name)
        ci = self.vars.index(coeff_name)
        terms = {}
        for exps, coeff in self.terms.items():
            terms.setdefault(exps[zi], {})[exps[ci]] = coeff
        shift = min(0, min(terms.keys())) if terms else 0
        max_z = max(terms.keys()) if terms else 0
        coeffs = [Poly({}) for _ in range(max_z - shift + 1)]
        for z_exp, lam_terms in terms.items():
            coeffs[z_exp - shift] = Poly(lam_terms)
        return coeffs, shift

    def to_str(self) -> str:
        if not self.terms:
            return "0"
        parts = []
        for exps in sorted(self.terms.keys(), key=lambda t: (sum(abs(x) for x in t), t)):
            coeff = self.terms[exps]
            mono = []
            for name, e in zip(self.vars, exps):
                if e == 0:
                    continue
                mono.append(f"{name}" if e == 1 else f"{name}^{e}")
            mono_s = "*".join(mono)
            parts.append(f"({coeff.to_str()})*{mono_s}" if mono_s else coeff.to_str())
        return " + ".join(parts)


# ---------------------------------------------------------------------------
# Exact univariate polynomials over Q(i, sqrt2)
# ---------------------------------------------------------------------------


class Poly:
    """Dense-sparse univariate polynomial over FieldNum (dict exponent -> FieldNum)."""

    __slots__ = ("coeffs",)

    def __init__(self, coeffs=None):
        clean = {}
        for k, v in (coeffs or {}).items():
            v = F(v)
            if not v.is_zero():
                clean[int(k)] = v
        self.coeffs = clean

    # constructors
    @staticmethod
    def zero() -> "Poly":
        return Poly({})

    @staticmethod
    def one() -> "Poly":
        return Poly({0: F1})

    @staticmethod
    def const(c) -> "Poly":
        c = F(c)
        return Poly({0: c}) if not c.is_zero() else Poly({})

    @staticmethod
    def var() -> "Poly":
        return Poly({1: F1})

    @staticmethod
    def from_list(coeffs) -> "Poly":
        return Poly({i: c for i, c in enumerate(coeffs)})

    @staticmethod
    def from_int_list(coeffs) -> "Poly":
        return Poly.from_list([F(c) for c in coeffs])

    def is_zero(self) -> bool:
        return not self.coeffs

    def __bool__(self) -> bool:
        return bool(self.coeffs)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Poly):
            return NotImplemented
        return self.coeffs == other.coeffs

    def __ne__(self, other) -> bool:
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def degree(self) -> int:
        return max(self.coeffs) if self.coeffs else -1

    def lc(self) -> FieldNum:
        return self.coeffs[self.degree()] if self.coeffs else F0

    def coeff(self, k: int) -> FieldNum:
        return self.coeffs.get(int(k), F0)

    def is_monic(self) -> bool:
        return (not self.is_zero()) and self.lc() == F1

    def __add__(self, other) -> "Poly":
        if not isinstance(other, Poly):
            other = Poly.const(other)
        coeffs = dict(self.coeffs)
        for k, v in other.coeffs.items():
            new = coeffs.get(k, F0) + v
            if new.is_zero():
                coeffs.pop(k, None)
            else:
                coeffs[k] = new
        return Poly(coeffs)

    __radd__ = __add__

    def __neg__(self) -> "Poly":
        return Poly({k: -v for k, v in self.coeffs.items()})

    def __sub__(self, other) -> "Poly":
        if not isinstance(other, Poly):
            other = Poly.const(other)
        return self + (-other)

    def __rsub__(self, other) -> "Poly":
        return (-self) + other

    def __mul__(self, other) -> "Poly":
        if not isinstance(other, Poly):
            other = Poly.const(other)
        coeffs = {}
        for k1, v1 in self.coeffs.items():
            for k2, v2 in other.coeffs.items():
                k = k1 + k2
                new = coeffs.get(k, F0) + v1 * v2
                if new.is_zero():
                    coeffs.pop(k, None)
                else:
                    coeffs[k] = new
        return Poly(coeffs)

    __rmul__ = __mul__

    def scale(self, c) -> "Poly":
        c = F(c)
        if c.is_zero():
            return Poly.zero()
        return Poly({k: v * c for k, v in self.coeffs.items()})

    def __pow__(self, n: int) -> "Poly":
        if n < 0:
            raise ValueError("negative power")
        result = Poly.one()
        base = self
        e = n
        while e:
            if e & 1:
                result = result * base
            base = base * base
            e >>= 1
        return result

    def evaluate(self, x) -> FieldNum:
        x = F(x) if not isinstance(x, FieldNum) else x
        total = F0
        for k in range(self.degree(), -1, -1):
            total = total * x + self.coeff(k)
        return total

    def derivative(self) -> "Poly":
        return Poly({k - 1: v * F(k) for k, v in self.coeffs.items() if k > 0})

    def monic(self) -> "Poly":
        if self.is_zero():
            return Poly.zero()
        return self.scale(self.lc().inv())

    def __divmod__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        if other.is_zero():
            raise ZeroDivisionError("poly division by zero")
        rem = Poly(dict(self.coeffs))
        deg_b = other.degree()
        lc_b = other.lc()
        quot = Poly.zero()
        deg_r = rem.degree()
        while not rem.is_zero() and deg_r >= deg_b:
            fac = rem.lc() / lc_b
            shift = deg_r - deg_b
            quot = quot + Poly({shift: fac})
            rem = rem - Poly({shift: fac}) * other
            deg_r = rem.degree()
        return quot, rem

    def __mod__(self, other) -> "Poly":
        return divmod(self, other)[1]

    def __floordiv__(self, other) -> "Poly":
        return divmod(self, other)[0]

    def to_mpoly(self, var: str) -> MPoly:
        return MPoly(var, {(k,): v for k, v in self.coeffs.items()})

    def to_str(self, var: str = "z") -> str:
        if not self.coeffs:
            return "0"
        parts = []
        for k in sorted(self.coeffs.keys(), reverse=True):
            v = self.coeffs[k]
            if k == 0:
                parts.append(v.to_str())
            elif k == 1:
                parts.append(f"({v.to_str()})*{var}")
            else:
                parts.append(f"({v.to_str()})*{var}^{k}")
        return " + ".join(parts)

    @staticmethod
    def resultant(f: "Poly", g: "Poly") -> FieldNum:
        """Exact resultant Res(f, g) via Sylvester matrix and subset-DP determinant."""
        m, n = f.degree(), g.degree()
        if m < 0 or n < 0:
            raise ValueError("resultant of zero polynomial")
        size = m + n
        if size == 0:
            return F1
        mat = [[F0 for _ in range(size)] for _ in range(size)]
        # first n rows: shifted coefficients of f (descending)
        f_desc = [f.coeff(m - i) for i in range(m + 1)]
        g_desc = [g.coeff(n - i) for i in range(n + 1)]
        for row in range(n):
            for j in range(m + 1):
                mat[row][row + j] = f_desc[j]
        for row in range(m):
            for j in range(n + 1):
                mat[n + row][row + j] = g_desc[j]
        return det_dp(mat, F0, F1, lambda x, y: x + y, lambda x, y: x - y,
                      lambda x, y: x * y, lambda x: -x)


def _uni_from_terms(terms):
    """Turn {exponent: FieldNum} into (Poly, shift) with value = z^shift * Poly."""
    clean = {int(k): F(v) for k, v in terms.items() if not F(v).is_zero()}
    if not clean:
        return Poly.zero(), 0
    shift = min(0, min(clean.keys()))
    shifted = {k - shift: v for k, v in clean.items()}
    return Poly(shifted), shift


def poly_gcd(a: Poly, b: Poly) -> Poly:
    """Monic exact gcd over Q(i, sqrt2)."""
    x, y = a, b
    while not y.is_zero():
        _, r = divmod(x, y)
        x, y = y, r
    return x.monic()


def poly_resultant_matrix_det(f: Poly, g: Poly) -> FieldNum:
    return Poly.resultant(f, g)


def cyclotomic_poly(n: int) -> Poly:
    """Exact n-th cyclotomic polynomial over Q (monic integer coefficients)."""
    if n < 1:
        raise ValueError("n >= 1 required")
    # z^n - 1 = prod_{d | n} Phi_d(z)
    x = Poly.var()
    num = (x ** n) - Poly.one()
    for d in range(1, n):
        if n % d == 0:
            q, r = divmod(num, cyclotomic_poly(d))
            if not r.is_zero():
                raise ArithmeticError("cyclotomic division not exact")
            num = q
    return num.monic()


def cyclotomic_orders_of_root_of_unity(z: FieldNum, max_order: int = 12):
    """Return sorted orders m <= max_order with Phi_m(z) = 0 (empty if none)."""
    orders = []
    for m in range(1, max_order + 1):
        if cyclotomic_poly(m).evaluate(z).is_zero():
            orders.append(m)
    return orders


# ---------------------------------------------------------------------------
# Determinant by subset DP (works for FieldNum, Poly, MPoly matrices)
# ---------------------------------------------------------------------------


def det_dp(M, zero, one, add, sub, mul, neg):
    n = len(M)
    if n == 0:
        return one
    if n == 1:
        return M[0][0]
    size = 1 << n
    dp = [None] * size
    dp[0] = one
    for mask in range(size):
        val = dp[mask]
        if val is None:
            continue
        i = bin(mask).count("1")
        if i >= n:
            continue
        for j in range(n):
            if mask & (1 << j):
                continue
            entry = M[i][j]
            if entry == zero:
                continue
            term = mul(val, entry)
            inv_count = bin(mask >> (j + 1)).count("1")
            if inv_count % 2:
                term = neg(term)
            nm = mask | (1 << j)
            if dp[nm] is None:
                dp[nm] = term
            else:
                dp[nm] = add(dp[nm], term)
    return zero if dp[size - 1] is None else dp[size - 1]


# ---------------------------------------------------------------------------
# Matrices over FieldNum
# ---------------------------------------------------------------------------


def num_mat_zero(rows: int, cols: int):
    return [[F0 for _ in range(cols)] for _ in range(rows)]


def num_mat_eye(n: int):
    return [[F1 if i == j else F0 for j in range(n)] for i in range(n)]


def num_mat_copy(A):
    return [row[:] for row in A]


def num_mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def num_mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def num_mat_scale(A, c):
    c = F(c)
    return [[A[i][j] * c for j in range(len(A[0]))] for i in range(len(A))]


def num_mat_mul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = num_mat_zero(n, m)
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a.is_zero():
                continue
            for j in range(m):
                out[i][j] = out[i][j] + a * B[t][j]
    return out


def num_mat_transpose(A):
    return [list(row) for row in zip(*A)]


def num_mat_conj(A):
    return [[x.conj_complex() for x in row] for row in A]


def num_mat_dagger(A):
    return num_mat_conj(num_mat_transpose(A))


def num_mat_trace(A):
    total = F0
    for i in range(len(A)):
        total = total + A[i][i]
    return total


def num_mat_eq(A, B) -> bool:
    return len(A) == len(B) and len(A[0]) == len(B[0]) and all(
        A[i][j] == B[i][j] for i in range(len(A)) for j in range(len(A[0]))
    )


def num_mat_det(A):
    n = len(A)
    if n == 0:
        return F1
    M = num_mat_copy(A)
    det = F1
    sign_neg = False
    for k in range(n):
        piv = None
        for i in range(k, n):
            if not M[i][k].is_zero():
                piv = i
                break
        if piv is None:
            return F0
        if piv != k:
            M[k], M[piv] = M[piv], M[k]
            sign_neg = not sign_neg
        p = M[k][k]
        det = det * p
        inv_p = p.inv()
        for i in range(k + 1, n):
            if M[i][k].is_zero():
                continue
            fac = M[i][k] * inv_p
            for j in range(k, n):
                M[i][j] = M[i][j] - fac * M[k][j]
    if sign_neg:
        det = -det
    return det


def num_mat_rref(M):
    """Return (R, pivot_cols, rank) over the exact field."""
    A = num_mat_copy(M)
    n = len(A)
    if n == 0:
        return [], [], 0
    m = len(A[0])
    pivot_cols = []
    row = 0
    for col in range(m):
        if row >= n:
            break
        piv = None
        for i in range(row, n):
            if not A[i][col].is_zero():
                piv = i
                break
        if piv is None:
            continue
        A[row], A[piv] = A[piv], A[row]
        inv_p = A[row][col].inv()
        A[row] = [x * inv_p for x in A[row]]
        for i in range(n):
            if i != row and not A[i][col].is_zero():
                fac = A[i][col]
                A[i] = [A[i][j] - fac * A[row][j] for j in range(m)]
        pivot_cols.append(col)
        row += 1
    return A, pivot_cols, row


def num_mat_rank(M) -> int:
    return num_mat_rref(M)[2]


def num_mat_nullspace(M):
    """Exact basis of the right nullspace over the field."""
    R, pivots, rank = num_mat_rref(M)
    n = len(M)
    m = len(M[0]) if n else 0
    free = [j for j in range(m) if j not in pivots]
    basis = []
    for fj in free:
        vec = [F0] * m
        vec[fj] = F1
        for r, pc in enumerate(pivots):
            vec[pc] = -R[r][fj]
        basis.append(vec)
    return basis


def num_mat_is_hermitian(A) -> bool:
    return num_mat_eq(A, num_mat_dagger(A))


def num_mat_charpoly(A) -> Poly:
    """Exact characteristic polynomial det(x I - A) via Faddeev-LeVerrier."""
    n = len(A)
    if n == 0:
        return Poly.one()
    c = [F0] * (n + 1)
    c[0] = F1
    B = num_mat_eye(n)
    I = num_mat_eye(n)
    for k in range(1, n + 1):
        AB = num_mat_mul(A, B)
        ck = -(num_mat_trace(AB) / F(k))
        c[k] = ck
        B = num_mat_add(AB, num_mat_scale(I, ck))
    # charpoly(x) = x^n + c1 x^{n-1} + ... + cn -> coeff of x^k is c[n-k]
    return Poly({n - k: c[k] for k in range(n + 1)})


def num_apply_mat(A, v):
    return [
        sum((A[i][j] * v[j] for j in range(len(v))), F0) for i in range(len(A))
    ]


# ---------------------------------------------------------------------------
# Matrices over MPoly
# ---------------------------------------------------------------------------


def mp_mat_zero(n: int, m: int, vars):
    return [[MPoly.zero(vars) for _ in range(m)] for _ in range(n)]


def mp_mat_eye(n: int, vars):
    return [[MPoly.one(vars) if i == j else MPoly.zero(vars) for j in range(n)]
            for i in range(n)]


def mp_mat_coerce(rows, vars):
    return [[x if isinstance(x, MPoly) else MPoly.const(vars, x) for x in row]
            for row in rows]


def mp_mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mp_mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mp_mat_scale(A, c):
    return [[A[i][j].scale(c) for j in range(len(A[0]))] for i in range(len(A))]


def mp_mat_mul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    vars = A[0][0].vars
    out = mp_mat_zero(n, m, vars)
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a.is_zero():
                continue
            for j in range(m):
                out[i][j] = out[i][j] + a * B[t][j]
    return out


def mp_mat_det(M, vars):
    return det_dp(M, MPoly.zero(vars), MPoly.one(vars),
                  lambda x, y: x + y, lambda x, y: x - y,
                  lambda x, y: x * y, lambda x: -x)


def mp_mat_trace(M, vars):
    total = MPoly.zero(vars)
    for i in range(len(M)):
        total = total + M[i][i]
    return total


def mp_mat_eq(A, B) -> bool:
    return len(A) == len(B) and len(A[0]) == len(B[0]) and all(
        A[i][j] == B[i][j] for i in range(len(A)) for j in range(len(A[0]))
    )


def mp_mat_torus_dagger(M, z_names):
    n, m = len(M), len(M[0])
    return [[M[j][i].torus_conj(z_names) for j in range(n)] for i in range(m)]


# ---------------------------------------------------------------------------
# Trig helpers on the torus (z_j = exp(i theta_j))
# ---------------------------------------------------------------------------

_MOMENTUM_VARS = ("z1", "z2", "z3")


def mp_sin(theta_index: int, vars) -> MPoly:
    """Exact Laurent polynomial (z - z^{-1}) / (2 i) for theta_j."""
    name = _MOMENTUM_VARS[theta_index]
    z = MPoly.var(vars, name)
    # 1/(2i) = -i/2
    half_inv_i = FieldNum(0, Fr(-1, 2), 0, 0)
    exps_pos = [0] * len(vars)
    exps_neg = [0] * len(vars)
    idx = vars.index(name)
    exps_pos[idx] = 1
    exps_neg[idx] = -1
    return MPoly(vars, {tuple(exps_pos): half_inv_i, tuple(exps_neg): -half_inv_i})


def mp_cos(theta_index: int, vars) -> MPoly:
    name = _MOMENTUM_VARS[theta_index]
    exps_pos = [0] * len(vars)
    exps_neg = [0] * len(vars)
    idx = vars.index(name)
    exps_pos[idx] = 1
    exps_neg[idx] = -1
    return MPoly(vars, {tuple(exps_pos): FieldNum.rat(Fr(1, 2)),
                        tuple(exps_neg): FieldNum.rat(Fr(1, 2))})


# ---------------------------------------------------------------------------
# Pauli / Dirac constant matrices
# ---------------------------------------------------------------------------


def sigma_x():
    return [[F0, F1], [F1, F0]]


def sigma_y():
    return [[F0, -FI], [FI, F0]]


def sigma_z():
    return [[F1, F0], [F0, -F1]]


def block_matrix(blocks):
    """Assemble a matrix of matrices into a flat FieldNum matrix."""
    n_rows = len(blocks)
    n_cols = len(blocks[0])
    out = []
    for br in range(n_rows):
        sub = blocks[br]
        h = len(sub[0])
        for i in range(h):
            row = []
            for bc in range(n_cols):
                row.extend(sub[bc][i])
            out.append(row)
    return out


def sigma_dot_s_mpoly(vars, s_exprs):
    """2x2 matrix sigma_x*s1 + sigma_y*s2 + sigma_z*s3 as MPoly."""
    s1, s2, s3 = s_exprs[0], s_exprs[1], s_exprs[2]
    return [
        [s3, s1 - MPoly.const(vars, FI) * s2],
        [s1 + MPoly.const(vars, FI) * s2, -s3],
    ]


# ---------------------------------------------------------------------------
# Hamiltonian symbols
# ---------------------------------------------------------------------------


def naive_dirac_symbol(d: int):
    """Return (H, vars) for the naive finite-difference Dirac/Weyl symbol.

    d=1: 2x2 H = sin(theta_1) sigma_x + m sigma_z
    d=2: 2x2 H = sin(theta_1) sigma_x + sin(theta_2) sigma_y + m sigma_z
    d=3: 2x2 Weyl H = sum_j sin(theta_j) sigma_j
    """
    if d == 1:
        vars = ("z1", "m")
        H = [[MPoly.zero(vars), mp_sin(0, vars)],
             [mp_sin(0, vars), MPoly.zero(vars)]]
        # add m sigma_z
        H[0][0] = MPoly.var(vars, "m")
        H[1][1] = -MPoly.var(vars, "m")
        return H, vars
    if d == 2:
        vars = ("z1", "z2", "m")
        s1, s2 = mp_sin(0, vars), mp_sin(1, vars)
        m = MPoly.var(vars, "m")
        zi = MPoly.const(vars, FI)
        H = [
            [m, s1 - zi * s2],
            [s1 + zi * s2, -m],
        ]
        return H, vars
    if d == 3:
        vars = ("z1", "z2", "z3")
        s = [mp_sin(0, vars), mp_sin(1, vars), mp_sin(2, vars)]
        return sigma_dot_s_mpoly(vars, s), vars
    raise ValueError("d in {1,2,3} required")


def naive_dirac_4comp_symbol():
    """Return (H, vars) for 3+1D naive Dirac in the chiral basis.

    H = [[-sigma.s, m I_2], [m I_2, sigma.s]], gamma_5 = diag(-I_2, I_2).
    """
    vars = ("z1", "z2", "z3", "m")
    s = [mp_sin(0, vars), mp_sin(1, vars), mp_sin(2, vars)]
    m = MPoly.var(vars, "m")
    S = sigma_dot_s_mpoly(vars, s)
    minusS = [[-S[0][0], -S[0][1]], [-S[1][0], -S[1][1]]]
    mI = [[m, MPoly.zero(vars)], [MPoly.zero(vars), m]]
    H = [
        [-S[0][0], -S[0][1], m, MPoly.zero(vars)],
        [-S[1][0], -S[1][1], MPoly.zero(vars), m],
        [m, MPoly.zero(vars), S[0][0], S[0][1]],
        [MPoly.zero(vars), m, S[1][0], S[1][1]],
    ]
    return H, vars


def wilson_mass_mpoly(vars, r, d: int) -> MPoly:
    """M(theta) = m + r * sum_j (1 - cos theta_j)."""
    M = MPoly.var(vars, "m")
    one = MPoly.one(vars)
    r_const = MPoly.const(vars, F(r))
    for j in range(d):
        M = M + r_const * (one - mp_cos(j, vars))
    return M


def wilson_dirac_symbol(d: int, r):
    """Wilson term added to the naive symbol (d=1,2: 2x2; d=3: 4x4 chiral)."""
    r = F(r)
    if d == 1:
        vars = ("z1", "m")
        s1 = mp_sin(0, vars)
        M = wilson_mass_mpoly(vars, r, 1)
        H = [[M, s1], [s1, -M]]
        return H, vars
    if d == 2:
        vars = ("z1", "z2", "m")
        s1, s2 = mp_sin(0, vars), mp_sin(1, vars)
        zi = MPoly.const(vars, FI)
        M = wilson_mass_mpoly(vars, r, 2)
        H = [[M, s1 - zi * s2], [s1 + zi * s2, -M]]
        return H, vars
    if d == 3:
        vars = ("z1", "z2", "z3", "m")
        s = [mp_sin(0, vars), mp_sin(1, vars), mp_sin(2, vars)]
        M = wilson_mass_mpoly(vars, r, 3)
        S = sigma_dot_s_mpoly(vars, s)
        H = [
            [-S[0][0], -S[0][1], M, MPoly.zero(vars)],
            [-S[1][0], -S[1][1], MPoly.zero(vars), M],
            [M, MPoly.zero(vars), S[0][0], S[0][1]],
            [MPoly.zero(vars), M, S[1][0], S[1][1]],
        ]
        return H, vars
    raise ValueError("d in {1,2,3} required")


def energy_identity_poly(d: int, wilson: bool, r=0, four_comp: bool = False):
    """Return E = sum_j sin^2(theta_j) + mass_texture^2 as MPoly."""
    if four_comp or d == 3 and wilson:
        vars = ("z1", "z2", "z3", "m")
    elif d == 3:
        vars = ("z1", "z2", "z3")
    elif d == 2:
        vars = ("z1", "z2", "m")
    else:
        vars = ("z1", "m")
    E = MPoly.zero(vars)
    for j in range(d):
        s = mp_sin(j, vars)
        E = E + s * s
    if four_comp or d <= 2 or wilson:
        if wilson:
            M = wilson_mass_mpoly(vars, F(r), d)
        else:
            M = MPoly.var(vars, "m")
        E = E + M * M
    return E, vars


# ---------------------------------------------------------------------------
# Exact zero-mode corner enumeration for naive / Wilson Hamiltonian families
# ---------------------------------------------------------------------------


def corner_charges(d: int, wilson: bool, m, r, four_comp: bool = False) -> dict:
    """Exact zero-mode corner list and chirality charges for declared families.

    Zero modes lie at theta_j in {0, pi}: z_j = (-1)^{n_j}, n_j in {0,1}.
    The exact determinant identity det H = +/- E^{k} with E = sum sin^2 + M^2
    forces sin(theta_j) = 0 and M = 0 over real theta and rational parameters.

    d=1,2 (2-component): each node has kernel dimension 2 and a single charge
    chi = sign(prod_j cos theta_j) = (-1)^{sum_j n_j} (valid for naive and for
    Wilson with mass coordinate m_* = -2 r K, K = #{j: n_j = 1}).
    d=3 Weyl (2-component naive): each node has kernel dimension 2 and charge
    chi = (-1)^{sum_j n_j}.
    d=3 Dirac (4-component chiral basis): each node has kernel dimension 4,
    split by gamma_5 into two Weyl components with charges
    +(-1)^{sum_j n_j} and -(-1)^{sum_j n_j}.
    """
    m = Fr(m)
    r = Fr(r) if wilson else Fr(0)

    def charge_sign(ns):
        total = sum(ns)
        return 1 if total % 2 == 0 else -1

    nodes = []
    for bits in range(1 << d):
        ns = tuple((bits >> j) & 1 for j in range(d))
        K = sum(ns)
        mass_value = Fr(0) if not wilson else -2 * r * K
        if not wilson:
            if m != 0:
                continue
            mass_at_node = Fr(0)
        else:
            if m != mass_value:
                continue
            mass_at_node = m
        chi = charge_sign(ns)
        z_values = [("(-1)" if b else "1") for b in ns]
        if four_comp:
            charges = [chi, -chi]
            kernel_dim = 4
        else:
            charges = [chi]
            kernel_dim = 2
        nodes.append({
            "n": list(ns),
            "z": z_values,
            "theta_over_pi": [int(b) for b in ns],
            "mass": str(mass_at_node),
            "charge_per_weyl": chi,
            "weyl_charges": charges,
            "kernel_dim": kernel_dim,
        })
    # order by bits so output is deterministic
    nodes.sort(key=lambda rec: tuple(rec["n"]))
    positive = sum(sum(1 for c in rec["weyl_charges"] if c > 0) for rec in nodes)
    negative = sum(sum(1 for c in rec["weyl_charges"] if c < 0) for rec in nodes)
    net = sum(sum(rec["weyl_charges"]) for rec in nodes)
    return {
        "d": d,
        "wilson": wilson,
        "m": str(m),
        "r": str(r),
        "nodes": nodes,
        "distinct_momenta": len(nodes),
        "kernel_dimension_total": sum(rec["kernel_dim"] for rec in nodes),
        "weyl_positive": positive,
        "weyl_negative": negative,
        "net_chirality": net,
    }


def mass_axis_corner_summary(d: int, r, four_comp: bool = False) -> dict:
    """Sum of node charges over all mass values m on the declared family.

    For Wilson the zeros occur at m = -2 r K for K = 0..d, with
    C(d, K) corners each and charge signs (-1)^{sum n}; the total over the
    mass axis is sum_K C(d,K) (-1)^K = (1 - 1)^d = 0 (for Weyl weights).
    For naive (r = 0) only K = 0 occurs at m = 0 with sum over corners
    sum (-1)^{sum n} = 0 for d >= 1 (and for d=1 Weyl total +1-1=0).
    """
    r = Fr(r)
    totals = {}
    for K in range(d + 1):
        m_star = -2 * r * K
        rec = corner_charges(d, True, m_star, r, four_comp=four_comp)
        totals[str(m_star)] = {
            "K": K,
            "distinct_momenta": rec["distinct_momenta"],
            "net_chirality": rec["net_chirality"],
            "weyl_positive": rec["weyl_positive"],
            "weyl_negative": rec["weyl_negative"],
        }
    net_total = sum(v["net_chirality"] for v in totals.values())
    weyl_pos = sum(v["weyl_positive"] for v in totals.values())
    weyl_neg = sum(v["weyl_negative"] for v in totals.values())
    return {
        "d": d,
        "r": str(r),
        "per_mass": totals,
        "mass_axis_net_chirality": net_total,
        "mass_axis_weyl_positive": weyl_pos,
        "mass_axis_weyl_negative": weyl_neg,
    }


# ---------------------------------------------------------------------------
# QCA coins and symbols
# ---------------------------------------------------------------------------


def coin_from_t(t):
    """Return (C, c, s) for C(t) = c I - i s sigma_x, t = tan(theta_c/2) rational.

    For the antipodal limit theta_c = pi we represent t = None and return C = -I.
    """
    if t is None:
        return [[-F1, F0], [F0, -F1]], Fr(-1), Fr(0)
    t = Fr(t)
    den = 1 + t * t
    if den == 0:
        raise ValueError("t = infinity not representable; pass t=None")
    c = (1 - t * t) / den
    s = 2 * t / den
    C = [[FieldNum.rat(c), FieldNum(0, -s, 0, 0)],
         [FieldNum(0, -s, 0, 0), FieldNum.rat(c)]]
    # sanity: c^2 + s^2 = 1 over Q
    if c * c + s * s != 1:
        raise ArithmeticError("coin normalization failed")
    return C, c, s


def hadamard_coin():
    H = [[INV_SQRT2, INV_SQRT2], [INV_SQRT2, -INV_SQRT2]]
    return H


def qca_coin_laurent(coin) -> "list[list[MPoly]]":
    """Lift a 2x2 FieldNum coin matrix into Laurent polynomials in ('z',)."""
    vars = ("z",)
    return [[MPoly.const(vars, coin[i][j]) for j in range(2)] for i in range(2)]


def qca_shift_laurent() -> "list[list[MPoly]]":
    """Shift symbol S(theta) = diag(z, z^{-1}) in variable ('z',)."""
    vars = ("z",)
    z = MPoly.var(vars, "z")
    zinv = MPoly.monomial(vars, (-1,), F1)
    return [[z, MPoly.zero(vars)], [MPoly.zero(vars), zinv]]


def qca_symbol_laurent(coin) -> "list[list[MPoly]]":
    return mp_mat_mul(qca_shift_laurent(), qca_coin_laurent(coin))


def qca_split_step_symbol_laurent(coin_half) -> "list[list[MPoly]]":
    C = qca_coin_laurent(coin_half)
    S = qca_shift_laurent()
    return mp_mat_mul(mp_mat_mul(C, S), C)


def qca_symbol_identity_z(lam: FieldNum) -> "list[list[MPoly]]":
    vars = ("z",)
    lam_mp = MPoly.const(vars, lam)
    return [[lam_mp if i == j else MPoly.zero(vars) for j in range(2)] for i in range(2)]


def qca_gap_laurent(U, lam: FieldNum):
    """Return MPoly det(U(z) - lam I) in variables ('z',)."""
    vars = ("z",)
    M = mp_mat_sub(U, qca_symbol_identity_z(lam))
    return mp_mat_det(M, vars)


# ---------------------------------------------------------------------------
# Exact factorization helpers for declared torus polynomials
# ---------------------------------------------------------------------------


def factor_linear_exact(p: Poly, root: FieldNum):
    """Return (q, r) with p(z) = (z - root) q(z) + p(root); r is a constant Poly."""
    factor = Poly({1: F1, 0: -root})
    return divmod(p, factor)


def describe_poly_roots(p: Poly, declared_roots):
    """Verify p = lc * prod(z - r) and report exact root data.

    ``declared_roots`` is a list of FieldNum roots with multiplicities encoded
    by repetition.  Exact check: p equals lc * prod (z - r); additionally each
    listed root is checked by exact evaluation and derivative multiplicity.
    """
    roots = list(declared_roots)
    prod = Poly.one()
    for r in roots:
        prod = prod * Poly({1: F1, 0: -r})
    if p.is_zero():
        return {"verified": False, "exact_factorization": "0", "roots": [],
                "degree": -1}
    target = prod.scale(p.lc())
    verified = (p == target)
    multiplicity_ok = True
    for r in set(roots):
        mult = roots.count(r)
        d = p
        for _ in range(mult):
            if not d.evaluate(r).is_zero():
                multiplicity_ok = False
                break
            d = d.derivative()
        if multiplicity_ok and d.evaluate(r).is_zero():
            multiplicity_ok = False
    return {
        "verified": bool(verified and multiplicity_ok),
        "exact_factorization": f"({p.lc().to_str()}) * " + " * ".join(
            f"(z - ({r.to_str()}))" for r in roots
        ) if roots else f"({p.lc().to_str()})",
        "roots": [r.to_str() for r in roots],
        "degree": p.degree(),
    }


def is_rational_root_of_unity(r: Fr):
    """Exact classification of rational roots of unity: only +1 and -1."""
    r = Fr(r)
    if r == 1:
        return 1
    if r == -1:
        return 2
    return None


def unit_circle_check_rational(ratio: Fr) -> int:
    """Return sign of |ratio|^2 - 1 exactly, and equality flag for a real rational."""
    ratio = Fr(ratio)
    val = ratio * ratio - 1
    if val > 0:
        return 1
    if val < 0:
        return -1
    return 0


def resultant_on_unit_ring(laurent: MPoly, N: int):
    """Exact prod_{z^N = 1} p(z) as a Poly in a second variable if present.

    ``laurent`` must have variables ``('z',)`` (return value Poly in no var,
    i.e. scalar) or ``('z', <coeff var>)`` (return Poly in <coeff var>).
    The identity is ``Res(z^N - 1, p) = prod_{z^N=1} p(z)`` (first argument
    monic), with an exact sign factor for the cleared negative powers of z.
    """
    if len(laurent.vars) == 1:
        if laurent.vars[0] != "z":
            raise ValueError("expected variable z")
        if not laurent.terms:
            return Poly.zero()
        min_z = min(e[0] for e in laurent.terms)
        shift = min(0, min_z)
        terms = {}
        for exps, c in laurent.terms.items():
            terms[exps[0] - shift] = terms.get(exps[0] - shift, F0) + c
        coeffs = [Poly.zero() for _ in range(max(terms) + 1)]
        for k, c in terms.items():
            coeffs[k] = Poly.const(c)
        zN_minus_1 = Poly({N: F1, 0: -F1})
        res = _poly_resultant_general(zN_minus_1, coeffs)
        sign = 1 if ((shift * (N - 1)) % 2 == 0) else -1
        return res.scale(F(sign))
    if len(laurent.vars) == 2:
        z_name, other = laurent.vars
        if z_name != "z":
            raise ValueError("first variable must be z")
        coeffs, shift = laurent.to_bivariate_z_poly("z", other)
        zN_minus_1 = Poly({N: F1, 0: -F1})
        res = _poly_resultant_general(zN_minus_1, coeffs)
        sign = 1 if ((shift * (N - 1)) % 2 == 0) else -1
        return res.scale(F(sign))
    raise ValueError("only 1 or 2 variables supported")


def _poly_resultant_general(f_list, g_list):
    """Resultant of a univariate Poly and a list of Poly coefficients (ring).

    f_list is a scalar Poly (coefficients in FieldNum); g_list holds Poly
    objects representing coefficients in the coefficient variable.  Returns a
    Poly object.  The Sylvester determinant is evaluated in the polynomial ring
    over FieldNum via subset DP.
    """
    f = f_list
    # strip leading zeros of g_list (highest z degree may have zero coefficient)
    deg_g = len(g_list) - 1
    while deg_g >= 0 and g_list[deg_g].is_zero():
        deg_g -= 1
    if deg_g < 0:
        return Poly.zero()
    g_trim = g_list[: deg_g + 1]
    f_deg = f.degree()
    # f as list of Poly coefficients in z-descending order
    f_poly = [Poly.const(f.coeff(f_deg - i)) for i in range(f_deg + 1)]
    g_desc = [g_trim[deg_g - j] for j in range(deg_g + 1)]
    size = f_deg + deg_g
    mat = [[Poly.zero() for _ in range(size)] for _ in range(size)]
    for row in range(deg_g):
        for j in range(f_deg + 1):
            mat[row][row + j] = f_poly[j]
    for row in range(f_deg):
        for j in range(deg_g + 1):
            mat[deg_g + row][row + j] = g_desc[j]
    return det_poly(mat)


def det_poly(M):
    """Determinant of a matrix of Poly via subset DP."""
    return det_dp(M, Poly.zero(), Poly.one(),
                  lambda x, y: x + y, lambda x, y: x - y,
                  lambda x, y: x * y, lambda x: -x)


# ---------------------------------------------------------------------------
# Finite ring matrices (periodic boundary conditions, N sites per dimension)
# ---------------------------------------------------------------------------


def ring_shift(N: int):
    """Right-shift permutation T on Z_N: (T psi)_n = psi_{n-1 mod N}."""
    T = num_mat_zero(N, N)
    for n in range(N):
        T[n][(n - 1) % N] = F1
    return T


def kron(A, B):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = num_mat_zero(ra * rb, ca * cb)
    for i in range(ra):
        for j in range(ca):
            for k in range(rb):
                for l in range(cb):
                    out[i * rb + k][j * cb + l] = A[i][j] * B[k][l]
    return out


def add_num_mat(A, B):
    return num_mat_add(A, B)


def finite_ring_hamiltonian_1d(N: int, m, wilson_r=None):
    """Exact 2N x 2N 1+1D naive/Wilson Dirac Hamiltonian on the ring Z_N."""
    T = ring_shift(N)
    Tinv = num_mat_transpose(T)
    # sin symbol (z - z^{-1})/(2 i) -> (T - T^{-1}) / (2 i) = -(i/2)(T - T^{-1})
    Msin = num_mat_scale(num_mat_sub(T, Tinv), FieldNum(0, Fr(-1, 2), 0, 0))
    m = Fr(m)
    if wilson_r is None:
        Mdiag = num_mat_scale(num_mat_eye(N), F(m))
    else:
        r = Fr(wilson_r)
        # M = m I + r (I - (T + T^{-1})/2)
        Mdiag = num_mat_add(
            num_mat_scale(num_mat_eye(N), F(m)),
            num_mat_sub(num_mat_scale(num_mat_eye(N), F(r)),
                        num_mat_scale(num_mat_add(T, Tinv), F(Fr(r, 2)))),
        )
    H = num_mat_add(kron(Msin, sigma_x()), kron(Mdiag, sigma_z()))
    return H


def finite_ring_hamiltonian_2d(N: int, m, wilson_r=None):
    """Exact 2 N^2 x 2 N^2 2+1D naive/Wilson Dirac Hamiltonian on Z_N x Z_N."""
    T = ring_shift(N)
    Tinv = num_mat_transpose(T)
    IN = num_mat_eye(N)
    # 2D site ordering index (n1, n2) -> n1*N + n2
    T1 = kron(T, IN)
    T1inv = kron(Tinv, IN)
    T2 = kron(IN, T)
    T2inv = kron(IN, Tinv)
    Msin1 = num_mat_scale(num_mat_sub(T1, T1inv), FieldNum(0, Fr(-1, 2), 0, 0))
    Msin2 = num_mat_scale(num_mat_sub(T2, T2inv), FieldNum(0, Fr(-1, 2), 0, 0))
    m = Fr(m)
    if wilson_r is None:
        Mdiag = num_mat_scale(num_mat_eye(N * N), F(m))
    else:
        r = Fr(wilson_r)
        I2N = num_mat_eye(N * N)
        sumT = num_mat_add(num_mat_add(T1, T1inv), num_mat_add(T2, T2inv))
        Mdiag = num_mat_add(
            num_mat_scale(I2N, F(m)),
            num_mat_scale(num_mat_eye(N * N), F(2 * r)),
        )
        Mdiag = num_mat_sub(Mdiag, num_mat_scale(sumT, F(Fr(r, 2))))
    H = num_mat_add(
        num_mat_add(kron(Msin1, sigma_x()), kron(Msin2, sigma_y())),
        kron(Mdiag, sigma_z()),
    )
    return H


def finite_ring_shift_2coin(N: int):
    """2N x 2N QCA shift matrix on the ring: coin 0 moves right, coin 1 moves left."""
    T = ring_shift(N)
    Tinv = num_mat_transpose(T)
    S = num_mat_zero(2 * N, 2 * N)
    for i in range(N):
        for j in range(N):
            S[i][j] = T[i][j]          # coin 0 block: right shift
            S[N + i][N + j] = Tinv[i][j]  # coin 1 block: left shift
    return S


def finite_ring_qca(N: int, coin):
    """Exact 2N x 2N one-step QCA matrix on the ring Z_N with coin matrix `coin`."""
    S = finite_ring_shift_2coin(N)
    C = kron(coin, num_mat_eye(N))
    return num_mat_mul(S, C)


# ---------------------------------------------------------------------------
# Exact torus symbol analysis for the declared QCA families
# ---------------------------------------------------------------------------


def coined_walk_gap_analysis(t, lam: FieldNum):
    """Exact gap polynomial and root factorization for the coined walk U_1(t).

    Returns dict with the exact polynomial P_lam(z) = z * det(U(z) - lam I)
    (cleared of negative powers), its exact factorization, the unit-circle
    root classification and the list of gap-closing momenta on the torus.
    """
    C, c, s = coin_from_t(t)
    vars = ("c", "s", "z", "lamb")
    # symbolic charpoly certificate in the independent symbols c, s
    Ssym = [[MPoly.var(vars, "z"), MPoly.zero(vars)],
            [MPoly.zero(vars), MPoly.monomial(vars, (0, 0, -1, 0), F1)]]
    Csym = [
        [MPoly.var(vars, "c"), MPoly.const(vars, FieldNum(0, -1, 0, 0)) * MPoly.var(vars, "s")],
        [MPoly.const(vars, FieldNum(0, -1, 0, 0)) * MPoly.var(vars, "s"), MPoly.var(vars, "c")],
    ]
    U_sym = mp_mat_mul(Ssym, Csym)
    lam_sym = MPoly.var(vars, "lamb")
    I_l = [[lam_sym if i == j else MPoly.zero(vars) for j in range(2)] for i in range(2)]
    charpoly_sym = mp_mat_det(mp_mat_sub(I_l, U_sym), vars)
    charpoly_ok = (charpoly_sym == _expected_charpoly_sym(vars))

    U = qca_symbol_laurent(C)
    gap_mp = qca_gap_laurent(U, lam)
    z = MPoly.var(("z",), "z")
    P_mp = gap_mp * z
    P, shift = P_mp.to_uni_poly()
    lam_r = lam.a
    if lam == F1:
        P_expected = Poly({2: F(-c), 1: F(2), 0: F(-c)})
    elif lam == F(-1):
        P_expected = Poly({2: F(c), 1: F(2), 0: F(c)})
    else:
        raise ValueError("only lam = +-1 supported")
    expected_identity = (P == P_expected)
    if c == 0:
        roots = []
        factor_desc = {
            "verified": (P == Poly({1: F(2)})),
            "exact_factorization": "(2) * z",
            "roots": [],
            "degree": 1,
        }
    else:
        r_plus = Fr(1 + s) / c
        r_minus = Fr(1 - s) / c
        if lam == F1:
            roots = [F(r_plus), F(r_minus)]
        else:
            roots = [F(-r_plus), F(-r_minus)]
        factor_desc = describe_poly_roots(P, roots)
    # unit-circle classification of the rational roots
    root_data = []
    gap_closings = []
    U_laurent = qca_symbol_laurent(C)
    seen_roots = []
    for r in roots:
        if r not in seen_roots:
            seen_roots.append(r)
    for r in seen_roots:
        if not r.is_real():
            raise ArithmeticError("expected rational roots")
        ratio = r.a
        cmp_val = ratio * ratio - 1
        on_unit = (cmp_val == 0)
        order = is_rational_root_of_unity(ratio)
        mult = roots.count(r)
        rec = {
            "root": str(ratio),
            "multiplicity": mult,
            "abs_sq_minus_1": str(cmp_val),
            "on_unit_circle": bool(on_unit),
            "root_of_unity_order": order,
        }
        if on_unit:
            r_field = F(ratio)
            U_r = _eval_mp_mat(U_laurent, {"z": r_field})
            M = num_mat_sub(U_r, num_mat_scale(num_mat_eye(2), lam))
            kdim = len(num_mat_nullspace(M))
            rec["symbol_kernel_dim"] = kdim
            theta_pi = 0 if ratio == 1 else 1
            gap_closings.append({
                "z": str(ratio),
                "theta_over_pi": theta_pi,
                "lam": "+1" if lam == F1 else "-1",
                "det_root_multiplicity": mult,
                "symbol_kernel_dim": kdim,
            })
        root_data.append(rec)
    return {
        "t": "infinity" if t is None else str(Fr(t)),
        "c": str(c),
        "s": str(s),
        "lam": "+1" if lam == F1 else "-1",
        "P_lam": P.to_str("z"),
        "factorization_verified": factor_desc["verified"],
        "factorization": factor_desc["exact_factorization"],
        "expected_poly_identity_ok": bool(expected_identity),
        "roots": root_data,
        "gap_closings": gap_closings,
        "distinct_gap_closing_momenta": len(set(g["z"] for g in gap_closings)),
        "charpoly_identity_ok": bool(charpoly_ok),
    }


def _expected_charpoly_sym(vars):
    c = MPoly.var(vars, "c")
    s = MPoly.var(vars, "s")
    z = MPoly.var(vars, "z")
    zinv = MPoly.monomial(vars, (0, 0, -1, 0), F1)
    lam = MPoly.var(vars, "lamb")
    return lam * lam - c * (z + zinv) * lam + (c * c + s * s)


def hadamard_gap_analysis():
    """Exact gap-closing analysis of the Hadamard walk U_H = S H."""
    H = hadamard_coin()
    U = qca_symbol_laurent(H)
    vars = ("z",)
    # Unitarity over the Laurent ring: U^dagger U = I with z -> 1/z conjugation
    U_dag = mp_mat_torus_dagger(U, ("z",))
    unit_ok = mp_mat_eq(mp_mat_mul(U_dag, U), mp_mat_eye(2, vars))
    det_mp = mp_mat_det(U, vars)
    tr_mp = mp_mat_trace(U, vars)
    # det(U) = -1, Tr(U) = (z^{-1} - z)/sqrt2
    det_ok = (det_mp == MPoly.const(vars, F(-1)))
    z = MPoly.var(vars, "z")
    zinv = MPoly.monomial(vars, (-1,), F1)
    tr_expected = (z - zinv) * INV_SQRT2
    tr_ok = (tr_mp == tr_expected)

    gap_data = {}
    gap_closings = []
    for label, lam in (("+1", F1), ("-1", F(-1))):
        gap_mp = qca_gap_laurent(U, lam)
        # expected gap: lam=+1 -> -Tr = (z - z^{-1})/sqrt2; lam=-1 -> +Tr = (z^{-1}-z)/sqrt2
        expected_mp = (tr_mp.scale(F(-1)) if lam == F1 else tr_mp)
        identity_ok = (gap_mp == expected_mp)
        # cleared polynomial: z * gap = +- (z^2 - 1)/sqrt2
        P_mp = gap_mp * z
        P, shift = P_mp.to_uni_poly()
        factor_desc = describe_poly_roots(P, [F1, F(-1)])
        # kernel dimensions at z = +-1
        ker = {}
        for zval in (1, -1):
            assign = {"z": F(zval)}
            U_z = _eval_mp_mat(U, assign)
            M = num_mat_sub(U_z, num_mat_scale(num_mat_eye(2), lam))
            ker[str(zval)] = num_mat_nullspace(M)
            if not ker[str(zval)]:
                factor_desc["verified"] = False
        gap_data[label] = {
            "gap_identity_ok": bool(identity_ok),
            "cleared_poly": P.to_str("z"),
            "factorization_verified": factor_desc["verified"],
            "factorization": factor_desc["exact_factorization"],
            "roots": factor_desc["roots"],
            "kernel_dims": {k: len(v) for k, v in ker.items()},
            "kernel_witnesses": {k: [[x.to_str() for x in vec] for vec in v]
                                 for k, v in ker.items()},
        }
        for zval in (1, -1):
            gap_closings.append({
                "z": str(zval),
                "theta_over_pi": 0 if zval == 1 else 1,
                "lam": label,
                "kernel_dim": len(ker[str(zval)]),
            })
    # explicit Cartesian eigenvector witnesses of the Hadamard coin at z=1
    v_plus = [F1, FSQRT2 - F1]
    minus_one = F(-1)
    v_minus = [F1, minus_one - FSQRT2]
    coin_witnesses = {
        "v_plus": [x.to_str() for x in v_plus],
        "v_minus": [x.to_str() for x in v_minus],
        "H_v_plus_eq_v_plus": num_apply_mat(H, v_plus) == v_plus,
        "H_v_minus_eq_minus_v_minus": num_apply_mat(H, v_minus)
        == [minus_one * x for x in v_minus],
    }
    return {
        "unitary_ok": bool(unit_ok),
        "det_minus_one_ok": bool(det_ok),
        "trace_ok": bool(tr_ok),
        "trace": tr_mp.to_str(),
        "gaps": gap_data,
        "gap_closings": gap_closings,
        "distinct_momenta": 2,
        "distinct_gap_closing_pairs": len(gap_closings),
        "coin_eigenvectors": coin_witnesses,
    }


def _eval_mp_mat(M, assign):
    return [[entry.evaluate_num(assign) for entry in row] for row in M]


def split_step_identity_check(t_half):
    """Exact symbolic charpoly identity for symmetric split-step U_2 = C_h S C_h."""
    vars = ("c", "s", "z", "lamb")
    Ssym = [[MPoly.var(vars, "z"), MPoly.zero(vars)],
            [MPoly.zero(vars), MPoly.monomial(vars, (0, 0, -1, 0), F1)]]
    Csym = [
        [MPoly.var(vars, "c"), MPoly.const(vars, FieldNum(0, -1, 0, 0)) * MPoly.var(vars, "s")],
        [MPoly.const(vars, FieldNum(0, -1, 0, 0)) * MPoly.var(vars, "s"), MPoly.var(vars, "c")],
    ]
    U2 = mp_mat_mul(mp_mat_mul(Csym, Ssym), Csym)
    lam = MPoly.var(vars, "lamb")
    I_l = [[lam if i == j else MPoly.zero(vars) for j in range(2)] for i in range(2)]
    cp2 = mp_mat_det(mp_mat_sub(I_l, U2), vars)
    c = MPoly.var(vars, "c")
    s = MPoly.var(vars, "s")
    z = MPoly.var(vars, "z")
    zinv = MPoly.monomial(vars, (0, 0, -1, 0), F1)
    expected = lam * lam - (c * c - s * s) * (z + zinv) * lam + (c * c + s * s) ** 2
    identity_ok = (cp2 == expected)
    # numeric check for a rational half-angle parameter
    C_h, c_h, s_h = coin_from_t(t_half)
    U_num = qca_split_step_symbol_laurent(C_h)
    gap_closings = {}
    for label, lam_n in (("+1", F1), ("-1", F(-1))):
        gap_mp = qca_gap_laurent(U_num, lam_n)
        P_mp = gap_mp * MPoly.var(("z",), "z")
        P, shift = P_mp.to_uni_poly()
        c_full = c_h * c_h - s_h * s_h
        s_full = 2 * c_h * s_h
        if c_full == 0:
            roots_poly = Poly({1: F(2 * (-1 if lam_n == F1 else 1))})
            gap_closings[label] = {"roots_on_unit_circle": [], "cleared_poly": P.to_str("z")}
        else:
            rp = (1 + s_full) / c_full
            rm = (1 - s_full) / c_full
            if lam_n == F(-1):
                rp, rm = -rp, -rm
            roots = [F(rp), F(rm)]
            fd = describe_poly_roots(P, roots)
            on_unit = sorted({str(r.a) for r in roots if r.a * r.a == 1})
            gap_closings[label] = {
                "roots": [str(r.a) for r in roots],
                "roots_on_unit_circle": on_unit,
                "factorization_verified": fd["verified"],
                "cleared_poly": P.to_str("z"),
            }
    return {
        "t_half": str(Fr(t_half)),
        "symbolic_charpoly_identity_ok": bool(identity_ok),
        "expected_charpoly": "lamb^2 - (c^2 - s^2)(z + z^-1) lamb + (c^2 + s^2)^2",
        "gap_closings": gap_closings,
    }


def qca_symbol_charpoly_laurent(coin):
    """Return charpoly det(lamb I - U(z)) as MPoly in variables ('z', 'lamb')."""
    U = qca_symbol_laurent(coin)
    U2 = [[entry for entry in row] for row in U]
    # lift to vars ('z','lamb')
    vars2 = ("z", "lamb")
    U_l = [[_lift_mpoly(entry, ("z",), vars2) for entry in row] for row in U2]
    lam = MPoly.var(vars2, "lamb")
    I_l = [[lam if i == j else MPoly.zero(vars2) for j in range(2)] for i in range(2)]
    return mp_mat_det(mp_mat_sub(I_l, U_l), vars2)


def _lift_mpoly(p: MPoly, old_vars, new_vars):
    terms = {}
    for exps, coeff in p.terms.items():
        new_exps = [0] * len(new_vars)
        for name, e in zip(old_vars, exps):
            new_exps[new_vars.index(name)] = e
        terms[tuple(new_exps)] = coeff
    return MPoly(new_vars, terms)


def hamiltonian_symbol_charpoly_bivariate(d: int, wilson: bool, r=None,
                                           four_comp: bool = False):
    """Return MPoly det(lamb I - H(theta)) in variables ('z...', 'm', 'lamb')."""
    if d == 3 and four_comp:
        H, v = naive_dirac_4comp_symbol() if not wilson else wilson_dirac_symbol(3, r)
        new_vars = v + ("lamb",)
    else:
        if wilson:
            H, v = wilson_dirac_symbol(d, r)
        else:
            H, v = naive_dirac_symbol(d)
        new_vars = v + ("lamb",)
    Hl = [[_lift_mpoly(entry, v, new_vars) for entry in row] for row in H]
    n = len(Hl)
    lam = MPoly.var(new_vars, "lamb")
    I_l = [[lam if i == j else MPoly.zero(new_vars) for j in range(n)] for i in range(n)]
    return mp_mat_det(mp_mat_sub(I_l, Hl), new_vars), new_vars


def finite_ring_hamiltonian_charpoly_identity_1d(N: int, m, wilson_r=None):
    """Exact identity charpoly(H_N) = prod_{z^N=1} det(lamb I - H(z)).

    Returns dict with `ok`, both polynomials and the resultant evaluation.
    """
    H_N = finite_ring_hamiltonian_1d(N, m, wilson_r)
    cp_ring = num_mat_charpoly(H_N)
    cp_sym, vars_sym = hamiltonian_symbol_charpoly_bivariate(
        1, wilson_r is not None, wilson_r
    )
    # project to variables ('z1','m','lamb') -> we set m to the chosen value later
    assert vars_sym == ("z1", "m", "lamb")
    # evaluate m -> m0 (replace monomials) to get MPoly in ('z1','lamb')
    cp_eval = _substitute_param(cp_sym, "m", F(m))
    # rename for resultant helper: variables ('z1','lamb') -> ('z','lamb')
    cp_ren = _rename_vars(cp_eval, {"z1": "z"})
    prod_poly = resultant_on_unit_ring(cp_ren, N)
    ok = (prod_poly == cp_ring)
    return {
        "N": N,
        "m": str(Fr(m)),
        "wilson_r": None if wilson_r is None else str(Fr(wilson_r)),
        "identity_ok": bool(ok),
        "charpoly_ring": cp_ring.to_str("lamb"),
        "charpoly_from_symbol_resultant": prod_poly.to_str("lamb"),
    }


def _substitute_param(p: MPoly, name, value: FieldNum) -> MPoly:
    idx = p.vars.index(name)
    new_vars = tuple(v for v in p.vars if v != name)
    terms = {}
    for exps, coeff in p.terms.items():
        e = exps[idx]
        new_exps = tuple(ex for i, ex in enumerate(exps) if i != idx)
        new_coeff = coeff * (value ** e)
        if not new_coeff.is_zero():
            terms[new_exps] = terms.get(new_exps, F0) + new_coeff
    return MPoly(new_vars, {k: v for k, v in terms.items() if not v.is_zero()})


def _rename_vars(p: MPoly, mapping) -> MPoly:
    new_vars = tuple(mapping.get(v, v) for v in p.vars)
    return MPoly(new_vars, dict(p.terms))


def finite_ring_qca_charpoly_identity(N: int, coin):
    """Exact identity charpoly(U_N) = prod_{z^N=1} det(lamb I - U(z))."""
    U_N = finite_ring_qca(N, coin)
    cp_ring = num_mat_charpoly(U_N)
    cp_sym = qca_symbol_charpoly_laurent(coin)
    prod_poly = resultant_on_unit_ring(cp_sym, N)
    return {
        "N": N,
        "identity_ok": bool(prod_poly == cp_ring),
        "charpoly_ring": cp_ring.to_str("lamb"),
        "charpoly_from_symbol_resultant": prod_poly.to_str("lamb"),
    }


def finite_ring_hamiltonian_nullity_1d(N: int, m, wilson_r=None):
    """Exact ring nullity plus explicit nullspace basis at the declared parameters."""
    H_N = finite_ring_hamiltonian_1d(N, m, wilson_r)
    basis = num_mat_nullspace(H_N)
    return {
        "N": N,
        "m": str(Fr(m)),
        "wilson_r": None if wilson_r is None else str(Fr(wilson_r)),
        "hermitian": bool(num_mat_is_hermitian(H_N)),
        "rank": num_mat_rank(H_N),
        "nullity": len(basis),
        "nullspace_basis": [[x.to_str() for x in vec] for vec in basis],
    }


def finite_ring_qca_gap_nullity(N: int, coin):
    """Exact nullities of U_N - I and U_N + I plus explicit nullspace witnesses."""
    U_N = finite_ring_qca(N, coin)
    I = num_mat_eye(2 * N)
    out = {
        "N": N,
        "unitary": bool(
            num_mat_eq(num_mat_mul(num_mat_dagger(U_N), U_N), I)
        ),
    }
    for label, lam in (("+1", F1), ("-1", F(-1))):
        M = num_mat_sub(U_N, num_mat_scale(I, lam))
        basis = num_mat_nullspace(M)
        # verify each basis vector is an exact eigenvector
        witness_ok = all(
            num_apply_mat(U_N, v) == [lam * x for x in v] for v in basis
        )
        out[f"nullity_{label}"] = len(basis)
        out[f"witness_ok_{label}"] = bool(witness_ok)
        out[f"nullspace_basis_{label}"] = [[x.to_str() for x in v] for v in basis]
    return out


def eighth_roots_of_unity():
    """The eight roots of unity contained in Q(i, sqrt2) = Q(zeta_8)."""
    zeta = FieldNum(0, 0, Fr(1, 2), Fr(1, 2))  # exp(i*pi/4) = (1+i)/sqrt2
    roots = [F1]
    for _ in range(7):
        roots.append(roots[-1] * zeta)
    return roots


def qca_ring_nullity_from_symbol(N: int, coin):
    """Exact comparison of ring gap nullities with the torus symbol condition.

    Uses the exact factorization of the gap polynomials over Q(i, sqrt2): all
    roots of det(U(z) - lam I) in the declared QCA families lie in the field
    Q(i, sqrt2), whose root-of-unity subgroup is mu_8.  For each lam = +-1 we
    enumerate r in mu_8 with r^N = 1 and det(U(r) - lam I) = 0, compute the
    exact kernel dimension of U(r) - lam I, and compare the sum with the exact
    nullity of the finite-ring matrix U_N - lam I.
    """
    U_laurent = qca_symbol_laurent(coin)
    mu = eighth_roots_of_unity()
    out = {"N": N, "lam": {}}
    ring = finite_ring_qca_gap_nullity(N, coin)
    for label, lam in (("+1", F1), ("-1", F(-1))):
        gap_mp = qca_gap_laurent(U_laurent, lam)
        common = []
        predicted = 0
        for r in mu:
            if (r ** N) != F1:
                continue
            gap_val = gap_mp.evaluate_num({"z": r})
            if not gap_val.is_zero():
                continue
            U_r = _eval_mp_mat(U_laurent, {"z": r})
            M = num_mat_sub(U_r, num_mat_scale(num_mat_eye(2), lam))
            basis = num_mat_nullspace(M)
            common.append({"root": r.to_str(), "kernel_dim": len(basis)})
            predicted += len(basis)
        ring_nullity = ring[f"nullity_{label}"]
        out["lam"][label] = {
            "ring_nullity": ring_nullity,
            "symbol_predicted_nullity": predicted,
            "ok": bool(ring_nullity == predicted),
            "common_roots_of_unity": common,
        }
    out["unitary"] = ring["unitary"]
    out["witness_ok"] = bool(ring["witness_ok_+1"] and ring["witness_ok_-1"])
    return out


def hamiltonian_ring_nullity_from_symbol_1d(N: int, m, wilson_r=None):
    """Exact comparison of 1D ring Hamiltonian nullity with the torus symbol.

    For the declared 1+1D naive/Wilson families, det H = -(sin^2 + M^2) and on
    the torus |z|=1 both sin(theta) and M(theta) are real, so det H(z) = 0 iff
    z in {+1,-1} and the relevant mass condition holds.  Both roots lie in
    Q(i, sqrt2) and are roots of unity of order 1 and 2.
    """
    H_laurent, vars = (wilson_dirac_symbol(1, wilson_r)
                       if wilson_r is not None else naive_dirac_symbol(1))
    ring = finite_ring_hamiltonian_nullity_1d(N, m, wilson_r)
    common = []
    predicted = 0
    for zval in (F1, F(-1)):
        z_exp = N // 1
        if (zval ** N) != F1:
            continue
        H_z = _eval_mp_mat(H_laurent, {"z1": zval, "m": F(m)})
        det_z = num_mat_det(H_z)
        if det_z.is_zero():
            basis = num_mat_nullspace(H_z)
            common.append({"z": zval.to_str(), "kernel_dim": len(basis)})
            predicted += len(basis)
    return {
        "N": N,
        "m": str(Fr(m)),
        "wilson_r": None if wilson_r is None else str(Fr(wilson_r)),
        "ring_nullity": ring["nullity"],
        "symbol_predicted_nullity": predicted,
        "ok": bool(ring["nullity"] == predicted),
        "common_roots_of_unity": common,
    }


# ---------------------------------------------------------------------------
# Counterexample records and bounded-scan helpers
# ---------------------------------------------------------------------------


def naive_torus_zero_certificate(d: int):
    """Exact certificate for the naive zero-mode set on the torus.

    For d=1,2 the determinant is -(sum_j sin^2 theta_j + m^2); for d=3 Weyl
    it is -(sum_j sin^2 theta_j).  For d=3 4-component Dirac the determinant is
    (sum_j sin^2 theta_j + m^2)^2.
    """
    if d in (1, 2):
        H, vars = naive_dirac_symbol(d)
        E, _ = energy_identity_poly(d, False)
        H2 = mp_mat_mul(H, H)
        vars_mp = vars
        E_mp = E
        H2_identity = mp_mat_eq(
            H2, [[E_mp if i == j else MPoly.zero(vars_mp) for j in range(2)]
                 for i in range(2)]
        )
        det_H = mp_mat_det(H, vars)
        det_expected = E.scale(F(-1))
        det_identity = (det_H == det_expected)
        # exact factorization of sin(theta) = (z^2-1)/(2 i z): zeros at z = +-1
        s_poly = Poly({2: F1, 0: F(-1)})
        sin_factor_ok = (s_poly.degree() == 2 and s_poly.evaluate(F1).is_zero()
                         and s_poly.evaluate(F(-1)).is_zero()
                         and s_poly == Poly({1: F1, 0: F1}) * Poly({1: F1, 0: F(-1)}))
        return {
            "d": d,
            "H_squared_identity_ok": bool(H2_identity),
            "det_identity_ok": bool(det_identity),
            "det_formula": f"-({'+'.join(f'sin(theta_{j+1})^2' for j in range(d))} + m^2)",
            "sin_theta_zero_poly_z2_minus_1_ok": bool(sin_factor_ok),
            "massless_nodes_expected": 2 ** d,
        }
    if d == 3:
        Hw, vars = naive_dirac_symbol(3)
        Ew, _ = energy_identity_poly(3, False)
        Hw2 = mp_mat_mul(Hw, Hw)
        Ew_I = [[Ew if i == j else MPoly.zero(vars) for j in range(2)] for i in range(2)]
        weyl_h2 = mp_mat_eq(Hw2, Ew_I)
        weyl_det = mp_mat_det(Hw, vars)
        weyl_det_ok = (weyl_det == Ew.scale(F(-1)))
        Hd, varsd = naive_dirac_4comp_symbol()
        Ed, _ = energy_identity_poly(3, False, four_comp=True)
        Hd2 = mp_mat_mul(Hd, Hd)
        Ed_I = [[Ed if i == j else MPoly.zero(varsd) for j in range(4)]
                for i in range(4)]
        dirac_h2 = mp_mat_eq(Hd2, Ed_I)
        dirac_det = mp_mat_det(Hd, varsd)
        dirac_det_ok = (dirac_det == Ed * Ed)
        return {
            "d": 3,
            "weyl_2comp_H_squared_identity_ok": bool(weyl_h2),
            "weyl_2comp_det_identity_ok": bool(weyl_det_ok),
            "weyl_2comp_det_formula": "-(sin(theta_1)^2 + sin(theta_2)^2 + sin(theta_3)^2)",
            "dirac_4comp_H_squared_identity_ok": bool(dirac_h2),
            "dirac_4comp_det_identity_ok": bool(dirac_det_ok),
            "dirac_4comp_det_formula": "(sin(theta_1)^2 + sin(theta_2)^2 + sin(theta_3)^2 + m^2)^2",
            "massless_nodes_expected": 8,
        }
    raise ValueError("d in {1,2,3}")


def wilson_identity_certificate(d: int, r, four_comp: bool = False):
    """Exact symbolic identity for the Wilson family at parameter r."""
    H, vars = wilson_dirac_symbol(d, r)
    n = len(H)
    M = wilson_mass_mpoly(vars, F(r), d)
    E = MPoly.zero(vars)
    for j in range(d):
        s = mp_sin(j, vars)
        E = E + s * s
    E = E + M * M
    H2 = mp_mat_mul(H, H)
    E_I = [[E if i == j else MPoly.zero(vars) for j in range(n)] for i in range(n)]
    H2_ok = mp_mat_eq(H2, E_I)
    det_H = mp_mat_det(H, vars)
    if n == 2:
        det_expected = E.scale(F(-1))
    else:
        det_expected = E * E
    det_ok = (det_H == det_expected)
    return {
        "d": d,
        "r": str(Fr(r)),
        "four_component": four_comp,
        "H_squared_identity_ok": bool(H2_ok),
        "det_identity_ok": bool(det_ok),
        "H_squared_formula": "(sum_j sin(theta_j)^2 + M(theta)^2) * I",
        "det_formula": "-(sum_j sin(theta_j)^2 + M(theta)^2)" if n == 2
        else "(sum_j sin(theta_j)^2 + M(theta)^2)^2",
    }


def hermitean_symbol_checks(d: int, wilson: bool, r=None, four_comp=False):
    """Exact torus Hermiticity (H = H^dagger on |z|=1) checks."""
    if four_comp or (d == 3 and wilson):
        H, vars = wilson_dirac_symbol(3, r) if wilson else naive_dirac_4comp_symbol()
        z_names = ("z1", "z2", "z3")
    elif d == 3:
        H, vars = wilson_dirac_symbol(3, r) if wilson else naive_dirac_symbol(3)
        z_names = ("z1", "z2", "z3")
    elif d == 2:
        H, vars = wilson_dirac_symbol(2, r) if wilson else naive_dirac_symbol(2)
        z_names = ("z1", "z2")
    else:
        H, vars = wilson_dirac_symbol(1, r) if wilson else naive_dirac_symbol(1)
        z_names = ("z1",)
    H_dag = mp_mat_torus_dagger(H, z_names)
    return bool(mp_mat_eq(H, H_dag))


def cyclotomic_factorization(p: Poly, max_order: int = 16):
    """Extract cyclotomic factors Phi_m, m <= max_order, with multiplicities.

    Returns exact dict {m: multiplicity} and the remaining monic factor.
    """
    if p.is_zero():
        return {"factors": {}, "remainder": "0", "all_cyclotomic": False}
    rem = p.monic()
    factors = {}
    for m in range(1, max_order + 1):
        phi = cyclotomic_poly(m)
        while True:
            q, r = divmod(rem, phi)
            if r.is_zero():
                factors[m] = factors.get(m, 0) + 1
                rem = q
            else:
                break
    return {
        "factors": {str(k): v for k, v in sorted(factors.items())},
        "remainder": rem.to_str("z"),
        "all_cyclotomic": bool(rem == Poly.one()),
        "remainder_is_one": bool(rem == Poly.one()),
    }


def coined_walk_report(t):
    """Full exact report for the coined walk U_1(t) at quasienergies +-1."""
    C, c, s = coin_from_t(t)
    gaps = {}
    gap_closings = []
    for label, lam in (("+1", F1), ("-1", F(-1))):
        ana = coined_walk_gap_analysis(t, lam)
        # cyclotomic content of the cleared gap polynomial
        P_mp = (qca_gap_laurent(qca_symbol_laurent(C), lam)
                * MPoly.var(("z",), "z"))
        P, _ = P_mp.to_uni_poly()
        ana["cyclotomic"] = cyclotomic_factorization(P)
        gaps[label] = ana
        gap_closings.extend(ana["gap_closings"])
    # band structure data: cos(omega tau) = c cos(theta)
    if t is None:
        band = {
            "case": "theta_c = pi (C = -I)",
            "cos_theta_c": "-1",
            "gap_at_quasienergy_0": "0 (closed)",
            "gap_at_quasienergy_pi": "0 (closed)",
            "band_edge_momenta": "z in {+1,-1}",
        }
    else:
        t = Fr(t)
        abs_c = abs(c)
        if abs_c == 1:
            band = {
                "case": "theta_c = 0 (C = I)",
                "cos_theta_c": str(c),
                "gap_at_quasienergy_0": "0 (closed)",
                "gap_at_quasienergy_pi": "0 (closed)",
                "band_edge_momenta": "z = 1 (omega=0) and z = -1 (omega=pi/tau)",
            }
        elif c == 0:
            band = {
                "case": "theta_c = +-pi/2 (maximally mixing coin)",
                "cos_theta_c": "0",
                "gap_at_quasienergy_0": "pi/(2 tau) (flat bands)",
                "gap_at_quasienergy_pi": "pi/(2 tau) (flat bands)",
                "band_edge_momenta": "all theta (omega tau = pi/2 identically)",
            }
        else:
            band = {
                "case": "0 < |theta_c| < pi, cos(theta_c) != 0",
                "cos_theta_c": str(c),
                "cos_gap_times_tau": str(abs_c),
                "gap_equation": "cos(Delta * tau) = |cos(theta_c)|, Delta*tau in (0, pi/2)",
                "gap_at_quasienergy_0": f"arccos({abs_c})/tau > 0",
                "gap_at_quasienergy_pi": f"arccos({abs_c})/tau > 0",
                "unique_band_edge_momentum": "z = 1 (k=0)" if c > 0 else "z = -1 (k=pi/a)",
                "exact_unit_gap_check": "1 - cos(theta_c)^2 = sin(theta_c)^2 = "
                + str(s * s) + " > 0",
            }
    distinct_momenta = sorted(set(g["z"] for g in gap_closings))
    distinct_pairs = {(g["z"], g["lam"]) for g in gap_closings}
    return {
        "t": "infinity" if t is None else str(Fr(t)),
        "c": str(c),
        "s": str(s),
        "gaps": gaps,
        "gap_closings": gap_closings,
        "distinct_gap_closing_pairs": len(distinct_pairs),
        "distinct_gap_closing_momenta": len(distinct_momenta),
        "band_structure": band,
    }


def counterexample_records():
    """Exact records refuting naive universal claims about doublers/chirality.

    * 'all local QCA are doubler-free' is refuted by U_1(t=0) = S(theta) and by
      the Hadamard walk U_H: both local, translation-invariant, unitary, and
      both have exact gap-closing momenta at z = +1 and z = -1.
    * 'all local QCA have doublers' is refuted by every finite rational
      t != 0 (e.g. t = 1/2): U_1(t) has zero gap closings at lam = +-1 and
      exact gap arccos(|c|)/tau > 0.
    * 'constant-mass NN net chirality zero holds without the constant-mass
      hypothesis' is refuted by the Wilson family at m = 0 (d=1, d=2), which
      has a single zero-mode corner with net chirality +1.
    * 'a spectral chiral symmetry {Gamma, H} = 0 alone prevents a single zero
      mode at fixed mass' is refuted by 1D Wilson at m = 0, r != 0: it obeys
      {sigma_y, H_W} = 0 identically and still has a single zero mode at z = 1.
    """
    C0, c0, s0 = coin_from_t(0)
    C_half, c_half, s_half = coin_from_t(Fr(1, 2))
    r0 = coined_walk_report(0)
    rh = coined_walk_report(Fr(1, 2))
    H_had = hadamard_gap_analysis()
    # 1D Wilson chiral symmetry check {sigma_y, H_W} = 0
    Hw, vw = wilson_dirac_symbol(1, 1)
    sy = [[MPoly.const(vw, sigma_y()[0][0]), MPoly.const(vw, sigma_y()[0][1])],
          [MPoly.const(vw, sigma_y()[1][0]), MPoly.const(vw, sigma_y()[1][1])]]
    anti = mp_mat_add(mp_mat_mul(sy, Hw), mp_mat_mul(Hw, sy))
    chiral_sym_ok = mp_mat_eq(anti, mp_mat_zero(2, 2, vw))
    wilson_d1 = corner_charges(1, True, 0, 1)
    wilson_d2 = corner_charges(2, True, 0, 1)
    return {
        "translation_qca_t0": {
            "local_unitary_translation_invariant": True,
            "gap_closing_pairs": r0["distinct_gap_closing_pairs"],
            "gap_closing_momenta": r0["distinct_gap_closing_momenta"],
            "momentum_list": sorted(set(g["z"] for g in r0["gap_closings"])),
            "refutes": "all local QCA are doubler-free",
        },
        "hadamard_walk": {
            "local_unitary_translation_invariant": True,
            "gap_closing_pairs": H_had["distinct_gap_closing_pairs"],
            "gap_closing_momenta": H_had["distinct_momenta"],
            "refutes": "all local QCA are doubler-free",
        },
        "coined_walk_t_half": {
            "local_unitary_translation_invariant": True,
            "gap_closing_pairs": rh["distinct_gap_closing_pairs"],
            "gap_closing_momenta": rh["distinct_gap_closing_momenta"],
            "exact_positive_gap": rh["band_structure"]["gap_at_quasienergy_0"],
            "refutes": "all local QCA have doublers",
        },
        "wilson_d1_m0": {
            "distinct_zero_momenta": wilson_d1["distinct_momenta"],
            "net_chirality_at_fixed_m0": wilson_d1["net_chirality"],
            "mass_axis_net_chirality": mass_axis_corner_summary(1, 1)[
                "mass_axis_net_chirality"],
            "spectral_chiral_symmetry_anticommutator_zero_ok": bool(chiral_sym_ok),
            "refutes": "constant-mass net-chirality-zero theorem without the constant-mass hypothesis; and spectral chiral symmetry alone",
        },
        "wilson_d2_m0": {
            "distinct_zero_momenta": wilson_d2["distinct_momenta"],
            "net_chirality_at_fixed_m0": wilson_d2["net_chirality"],
            "mass_axis_net_chirality": mass_axis_corner_summary(2, 1)[
                "mass_axis_net_chirality"],
            "refutes": "constant-mass net-chirality-zero theorem without the constant-mass hypothesis",
        },
    }


# ---------------------------------------------------------------------------
# Exact Laurent factorization certificates on the unit torus
# ---------------------------------------------------------------------------


def naive_1d_det_factorization_check():
    """Exact Laurent factorization of det H_naive,1 at m=0.

    det H(z, m=0) = (z^2 - 1)^2 / (4 z^2) = (1/4) z^{-2} (z-1)^2 (z+1)^2,
    whose torus roots are z = +1 and z = -1 with cyclotomic content
    Phi_1^2 * Phi_2^2.
    """
    H, vars = naive_dirac_symbol(1)
    det_H = mp_mat_det(H, vars)
    det_m0 = _substitute_param(det_H, "m", F0)
    z = MPoly.var(("z1",), "z1")
    expected = ((z * z - MPoly.one(("z1",))) ** 2).scale(F(Fr(1, 4))) * MPoly.monomial(
        ("z1",), (-2,), F1
    )
    ok = (det_m0 == expected)
    P = Poly({4: F1, 2: F(-2), 0: F1})  # (z^2 - 1)^2
    return {
        "laurent_identity_ok": bool(ok),
        "formula": "(z^2 - 1)^2 / (4 z^2)",
        "cleared_poly": P.to_str("z"),
        "cyclotomic": cyclotomic_factorization(P),
    }


def naive_2d_torus_factorization_check():
    """Exact factorization of the 2+1D naive determinant.

    With z_j = exp(i theta_j), det H = -(sin^2 theta_1 + sin^2 theta_2 + m^2).
    At m=0, with A_pm = z2(z1^2-1) +- i z1(z2^2-1), one has the exact Laurent
    identity det H = A_+ A_- / (4 z1^2 z2^2) and the exact torus identity
    A_+ = 2 z1 z2 (i sin theta_1 - sin theta_2); since sin theta_j are real on
    the torus, det H = 0 iff sin theta_1 = sin theta_2 = 0.
    """
    H, vars = naive_dirac_symbol(2)
    det_H = mp_mat_det(H, vars)
    det_m0 = _substitute_param(det_H, "m", F0)
    zvars = ("z1", "z2")
    z1, z2 = MPoly.var(zvars, "z1"), MPoly.var(zvars, "z2")
    one = MPoly.one(zvars)
    i_const = MPoly.const(zvars, FI)
    A_plus = z2 * (z1 * z1 - one) + i_const * z1 * (z2 * z2 - one)
    A_minus = z2 * (z1 * z1 - one) - i_const * z1 * (z2 * z2 - one)
    denom_inv = MPoly.monomial(zvars, (-2, -2), F(Fr(1, 4)))
    identity_ok = (det_m0 == A_plus * A_minus * denom_inv)
    # torus identity A_+ = 2 z1 z2 (i sin theta_1 - sin theta_2)
    s1 = mp_sin(0, zvars)
    s2 = mp_sin(1, zvars)
    torus_identity_ok = (
        A_plus == (z1 * z2) * MPoly.const(zvars, F(2)) * (i_const * s1 - s2)
    )
    return {
        "A_plus": "z2*(z1^2-1) + i*z1*(z2^2-1)",
        "A_minus": "z2*(z1^2-1) - i*z1*(z2^2-1)",
        "laurent_identity_ok": bool(identity_ok),
        "torus_identity_ok": bool(torus_identity_ok),
        "conclusion": "det H = 0 on |z1|=|z2|=1 iff sin(theta_1)=sin(theta_2)=0",
    }


def wilson_1d_factorization_check(r=1):
    """Exact Laurent factorizations of det H_W,1 at the tuned masses m=0, -2r.

    With s = (z^2-1)/(2 i z), 1 - cos theta = -(z-1)^2/(2 z):
      m = 0:    det H_W = (z-1)^2 * [(z+1)^2 - r^2 (z-1)^2] / (4 z^2);
                at r = 1 this reduces to (z-1)^2 / z  (Phi_1^2 times extra
                roots z = (1 +- r)/(1 -+ r) of modulus != 1).
      m = -2r:  det H_W = (z+1)^2 * [(z-1)^2 - r^2 (z+1)^2] / (4 z^2);
                at r = 1 this reduces to -(z+1)^2 / z (Phi_2^2).
    The extra complex roots lie off the unit circle for rational r != 0, +-1;
    on the torus the real sum-of-squares identity det H_W = -(sin^2 + M^2)
    leaves only the double root z = 1 (m=0) or z = -1 (m=-2r).
    """
    r = Fr(r)
    H, vars = wilson_dirac_symbol(1, r)
    det_H = mp_mat_det(H, vars)
    zvars = ("z1",)
    z = MPoly.var(zvars, "z1")
    zinv = MPoly.monomial(zvars, (-1,), F1)
    one = MPoly.monomial(zvars, (0,), F1)
    inv4z2 = MPoly.monomial(zvars, (-2,), F(Fr(1, 4)))
    det_m0 = _substitute_param(det_H, "m", F0)
    factor_m0 = (z + one) * (z + one) - (z - one) * (z - one).scale(F(r * r))
    expected_m0 = (z - one) * (z - one) * factor_m0 * inv4z2
    ok_m0 = (det_m0 == expected_m0)
    m_tuned = -2 * r
    det_mt = _substitute_param(det_H, "m", F(m_tuned))
    factor_r = (z - one) * (z - one) - (z + one) * (z + one).scale(F(r * r))
    expected_mt = (z + one) * (z + one) * factor_r * inv4z2
    ok_mt = (det_mt == expected_mt)
    # extra roots for rational r not in {0, 1, -1}
    extra_m0 = []
    extra_mt = []
    if r not in (0, 1, -1):
        # (z+1) = +- r (z-1) -> z = (1+r)/(1-r), (1-r)/(1+r); same set negated for m=-2r
        rr = [(1 + r) / (1 - r), (1 - r) / (1 + r)]
        extra_m0 = [str(x) for x in rr]
        extra_mt = [str(-x) for x in rr]
    return {
        "r": str(r),
        "m0_factorization_ok": bool(ok_m0),
        "m0_factorization": "(z-1)^2 * [(z+1)^2 - r^2 (z-1)^2] / (4 z^2)",
        "m0_reduces_to": "(z-1)^2 / z" if r == 1 else None,
        "m0_cyclotomic": cyclotomic_factorization(
            Poly({2: F1, 1: F(-2), 0: F1})
        ) if r == 1 else None,
        "m_minus_2r_factorization_ok": bool(ok_mt),
        "m_minus_2r_factorization": "(z+1)^2 * [(z-1)^2 - r^2 (z+1)^2] / (4 z^2)",
        "m_minus_2r_reduces_to": "-(z+1)^2 / z" if r == 1 else None,
        "m_minus_2r_cyclotomic": cyclotomic_factorization(
            Poly({2: F1, 1: F(2), 0: F1})
        ) if r == 1 else None,
        "extra_m0_roots": extra_m0,
        "extra_m_minus_2r_roots": extra_mt,
        "extra_root_abs_sq_minus_1": (
            str(Fr(1 + r, 1 - r) ** 2 - 1) if r not in (0, 1, -1) else None
        ),
    }


def qca_unitarity_laurent_check(coin):
    """Exact Laurent-ring unitarity U^dagger U = I on the torus."""
    U = qca_symbol_laurent(coin)
    U_dag = mp_mat_torus_dagger(U, ("z",))
    return bool(mp_mat_eq(mp_mat_mul(U_dag, U), mp_mat_eye(2, ("z",))))


def mpoly_z_to_minus_z(p: MPoly) -> MPoly:
    """Exact substitution z -> -z (theta -> theta + pi) for the variable 'z'."""
    idx = p.vars.index("z")
    terms = {}
    for exps, coeff in p.terms.items():
        sign = 1 if exps[idx] % 2 == 0 else -1
        terms[exps] = coeff * F(sign)
    return MPoly(p.vars, terms)


def qca_staggered_antiperiodicity_check(coin, split_step: bool = False):
    """Exact identity U(theta + pi) = -U(theta) for constant-coin 1-step QCA.

    The shift symbol obeys S(theta + pi) = diag(-z, -z^{-1}) = -S(theta); for
    any momentum-independent coin C this gives U(theta+pi) = -U(theta) for both
    the coined walk S C and the symmetric split-step C S C.  Equivalently:
    lambda is an eigenvalue at theta iff -lambda is an eigenvalue at theta+pi.
    """
    if split_step:
        U = qca_split_step_symbol_laurent(coin)
    else:
        U = qca_symbol_laurent(coin)
    lhs = [[mpoly_z_to_minus_z(entry) for entry in row] for row in U]
    rhs = mp_mat_scale(U, F(-1))
    return bool(mp_mat_eq(lhs, rhs))
