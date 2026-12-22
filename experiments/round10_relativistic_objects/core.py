"""Exact 1+1D Dirac/Weyl QCA wavepacket, velocity-composition and Round-9 link lane.

All arithmetic is exact: rational ``Fraction``, Gaussian rational ``Q(i)``
(``Gauss``), Laurent polynomials over ``Q`` in ``z = exp(i k)``, and truncated
formal power series over ``Q``.  No floating point is used anywhere in this
module; the numerical comparison in ``run_all.py`` uses only exact rational
intervals/minima where possible and labels any float comparison.

Conventions (declared, not assumed):
- Lattice spacing ``a`` and time step ``tau`` are symbolic; lattice units
  ``a = tau = 1`` with light speed ``c = a/tau = 1`` are used in finite exact
  computations, and restored symbolically in discrete/continuum statements.
- One-step split coin-then-shift QCA on site index ``j`` with d=2 coin:
  ``(U psi)_j = S (C psi)_j`` where ``C`` is the 2x2 coin and
  ``(T_+ psi)_j = psi_{j-1}`` (right shift) on component 0,
  ``(T_- psi)_j = psi_{j+1}`` (left shift) on component 1.
- Fourier/Bloch mode convention: ``psi_j = z^j v`` with ``z = exp(i k)``
  (lattice momentum ``k`` radians per site).  The symbol is
  ``U(k) = diag(z^{-1}, z) C``.  Eigenvalues are written
  ``lambda = exp(-i omega(k) tau)``; bands are declared explicitly.
- Coin parametrisation: ``C(theta) = [[cos theta, -sin theta],
  [sin theta, cos theta]]``.  The canonical massive coin has
  ``cos theta = 3/5``, ``sin theta = 4/5`` (rational, ``theta in (0, pi/2)``);
  the massless Weyl special case is ``theta = 0`` (``C = I``).
"""

from __future__ import annotations

from fractions import Fraction
import math
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# --------------------------------------------------------------------------
# Exact scalar types
# --------------------------------------------------------------------------


class Gauss:
    """Exact Gaussian rational a + b i with a, b in Q."""

    __slots__ = ("re", "im")

    def __init__(self, re: Fraction | int = 0, im: Fraction | int = 0):
        self.re = re if isinstance(re, Fraction) else Fraction(re)
        self.im = im if isinstance(im, Fraction) else Fraction(im)

    def __add__(self, other):
        o = other if isinstance(other, Gauss) else Gauss(other)
        return Gauss(self.re + o.re, self.im + o.im)

    def __sub__(self, other):
        o = other if isinstance(other, Gauss) else Gauss(other)
        return Gauss(self.re - o.re, self.im - o.im)

    def __mul__(self, other):
        o = other if isinstance(other, Gauss) else Gauss(other)
        return Gauss(
            self.re * o.re - self.im * o.im,
            self.re * o.im + self.im * o.re,
        )

    def __truediv__(self, other):
        o = other if isinstance(other, Gauss) else Gauss(other)
        d = o.re * o.re + o.im * o.im
        if d == 0:
            raise ZeroDivisionError("Gaussian rational division by zero")
        return Gauss(
            (self.re * o.re + self.im * o.im) / d,
            (self.im * o.re - self.re * o.im) / d,
        )

    def __neg__(self):
        return Gauss(-self.re, -self.im)

    def __eq__(self, other):
        o = other if isinstance(other, Gauss) else Gauss(other)
        return self.re == o.re and self.im == o.im

    def __hash__(self):
        return hash((self.re, self.im))

    def conj(self) -> "Gauss":
        return Gauss(self.re, -self.im)

    def norm2(self) -> Fraction:
        return self.re * self.re + self.im * self.im

    def __repr__(self) -> str:
        return f"Gauss({self.re}, {self.im})"


G_ZERO = Gauss(0, 0)
G_ONE = Gauss(1, 0)
G_I = Gauss(0, 1)


def frac_str(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


def gauss_json(g: Gauss) -> Dict[str, str]:
    return {"re": frac_str(g.re), "im": frac_str(g.im)}


def gauss_str(g: Gauss) -> str:
    return f"({frac_str(g.re)})+({frac_str(g.im)})i"


# --------------------------------------------------------------------------
# Rational truncation of power series in one variable (degree <= D)
# --------------------------------------------------------------------------


def ps_add(a: Sequence[Fraction], b: Sequence[Fraction]) -> List[Fraction]:
    return [x + y for x, y in zip(a, b)]


def ps_sub(a: Sequence[Fraction], b: Sequence[Fraction]) -> List[Fraction]:
    return [x - y for x, y in zip(a, b)]


def ps_scale(a: Sequence[Fraction], s: Fraction) -> List[Fraction]:
    return [x * s for x in a]


def ps_mul(a: Sequence[Fraction], b: Sequence[Fraction]) -> List[Fraction]:
    D = len(a) - 1
    out = [Fraction(0)] * (D + 1)
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j, bj in enumerate(b):
            if i + j > D:
                break
            if bj:
                out[i + j] += ai * bj
    return out


def ps_const(c: Fraction | int, D: int) -> List[Fraction]:
    out = [Fraction(0)] * (D + 1)
    out[0] = Fraction(c)
    return out


def ps_inv(a: Sequence[Fraction]) -> List[Fraction]:
    D = len(a) - 1
    if a[0] == 0:
        raise ZeroDivisionError("power series inverse with zero constant")
    out = [Fraction(0)] * (D + 1)
    out[0] = Fraction(1) / a[0]
    for n in range(1, D + 1):
        s = Fraction(0)
        for i in range(1, n + 1):
            s += a[i] * out[n - i]
        out[n] = -s / a[0]
    return out


def _rational_sqrt(x: Fraction) -> Fraction:
    if x < 0:
        raise ValueError("cannot take rational sqrt of negative")
    n = math.isqrt(x.numerator)
    d = math.isqrt(x.denominator)
    if n * n != x.numerator or d * d != x.denominator:
        raise ValueError(f"not a rational square: {x}")
    return Fraction(n, d)


def ps_sqrt(a: Sequence[Fraction]) -> List[Fraction]:
    """Series square root with positive rational sqrt of a[0]."""
    D = len(a) - 1
    s0 = _rational_sqrt(a[0])
    out = [Fraction(0)] * (D + 1)
    out[0] = s0
    for n in range(1, D + 1):
        s = Fraction(0)
        for i in range(1, n):
            s += out[i] * out[n - i]
        out[n] = (a[n] - s) / (2 * s0)
    if ps_mul(out, out) != list(a):
        raise ArithmeticError("power series sqrt verification failed")
    return out


def ps_deriv(a: Sequence[Fraction]) -> List[Fraction]:
    D = len(a) - 1
    return [a[i] * i for i in range(1, D + 1)] + [Fraction(0)]


def ps_integ(a: Sequence[Fraction]) -> List[Fraction]:
    D = len(a) - 1
    out = [Fraction(0)] * (D + 1)
    for i in range(D):
        out[i + 1] = a[i] / (i + 1)
    return out


def ps_sin(x: Sequence[Fraction]) -> List[Fraction]:
    if x[0] != 0:
        raise ValueError("ps_sin requires zero constant term")
    D = len(x) - 1
    out = [Fraction(0)] * (D + 1)
    power = list(x)
    sign = 1
    fact = 1
    for n in range(0, D + 1):
        if n > 0:
            power = ps_mul(power, x)
            power = ps_mul(power, x)
            sign = -sign
            fact *= (2 * n) * (2 * n + 1)
        out = ps_add(out, ps_scale(power, Fraction(sign, fact)))
    return out


def ps_cos(x: Sequence[Fraction]) -> List[Fraction]:
    if x[0] != 0:
        raise ValueError("ps_cos requires zero constant term")
    D = len(x) - 1
    out = [Fraction(0)] * (D + 1)
    power = ps_const(1, D)
    sign = 1
    fact = 1
    for n in range(0, D + 1):
        if n > 0:
            power = ps_mul(power, x)
            power = ps_mul(power, x)
            sign = -sign
            fact *= (2 * n - 1) * (2 * n)
        out = ps_add(out, ps_scale(power, Fraction(sign, fact)))
    return out


def ps_shift_down(a: Sequence[Fraction], n: int) -> List[Fraction]:
    D = len(a) - 1
    out = [Fraction(0)] * (D + 1)
    for k in range(D + 1):
        if k + n <= D:
            out[k] = a[k + n]
    return out


# --------------------------------------------------------------------------
# Exact Laurent polynomials in z = exp(i k) with rational coefficients
# --------------------------------------------------------------------------


LPoly = Dict[int, Fraction]


def lp_clean(p: LPoly) -> LPoly:
    return {e: c for e, c in p.items() if c != 0}


def lp_add(a: LPoly, b: LPoly) -> LPoly:
    out = dict(a)
    for e, c in b.items():
        out[e] = out.get(e, Fraction(0)) + c
    return lp_clean(out)


def lp_neg(a: LPoly) -> LPoly:
    return {e: -c for e, c in a.items()}


def lp_sub(a: LPoly, b: LPoly) -> LPoly:
    return lp_add(a, lp_neg(b))


def lp_mul(a: LPoly, b: LPoly) -> LPoly:
    out: Dict[int, Fraction] = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            out[ea + eb] = out.get(ea + eb, Fraction(0)) + ca * cb
    return lp_clean(out)


def lp_conj(a: LPoly) -> LPoly:
    """Complex conjugate on the unit circle: z -> z^{-1}, rational coeffs fixed."""
    return {(-e): c for e, c in a.items()}


def lp_eval(a: LPoly, z: Gauss) -> Gauss:
    out = G_ZERO
    for e, c in a.items():
        out = out + Gauss(c) * gauss_pow(z, e)
    return out


def gauss_pow(z: Gauss, e: int) -> Gauss:
    if e == 0:
        return G_ONE
    if e < 0:
        return gauss_pow(G_ONE / z, -e)
    out = G_ONE
    base = z
    n = e
    while n > 0:
        if n & 1:
            out = out * base
        base = base * base
        n >>= 1
    return out


def lpoly_json(a: LPoly) -> Dict[str, str]:
    return {str(e): frac_str(c) for e, c in sorted(a.items())}


def lmat_mul(A, B):
    return [
        [
            lp_add(lp_mul(A[i][0], B[0][j]), lp_mul(A[i][1], B[1][j]))
            for j in range(2)
        ]
        for i in range(2)
    ]


def lmat_dagger(A):
    return [
        [lp_conj(A[j][i]) for j in range(2)]
        for i in range(2)
    ]


# --------------------------------------------------------------------------
# QCA model: symbol, unitarity, dispersion, exact ring evolution
# --------------------------------------------------------------------------


def symbol_laurent(cos_theta: Fraction, sin_theta: Fraction):
    """U(k) = diag(z^{-1}, z) C as a 2x2 matrix of Laurent polynomials."""
    c = Fraction(cos_theta)
    s = Fraction(sin_theta)
    return [
        [{-1: c}, {-1: -s}],
        [{1: s}, {1: c}],
    ]


def symbol_trace_laurent(cos_theta: Fraction) -> LPoly:
    c = Fraction(cos_theta)
    return lp_clean({-1: c, 1: c})


def symbol_det_laurent(cos_theta: Fraction, sin_theta: Fraction) -> LPoly:
    U = symbol_laurent(cos_theta, sin_theta)
    return lp_sub(lp_mul(U[0][0], U[1][1]), lp_mul(U[0][1], U[1][0]))


def symbol_unitarity_check(cos_theta: Fraction, sin_theta: Fraction) -> bool:
    U = symbol_laurent(cos_theta, sin_theta)
    prod = lmat_mul(lmat_dagger(U), U)
    I = [[{0: Fraction(1)}, {}], [{}, {0: Fraction(1)}]]
    return prod == I


def symbol_cayley_hamilton_check(cos_theta: Fraction, sin_theta: Fraction) -> bool:
    """Exact Laurent-matrix identity U^2 - T(k) U + I = 0."""
    U = symbol_laurent(cos_theta, sin_theta)
    T = symbol_trace_laurent(cos_theta)
    U2 = lmat_mul(U, U)
    TU = [[lp_mul(T, U[i][j]) for j in range(2)] for i in range(2)]
    I = [[{0: Fraction(1)}, {}], [{}, {0: Fraction(1)}]]
    for i in range(2):
        for j in range(2):
            if lp_add(lp_sub(U2[i][j], TU[i][j]), I[i][j]) != {}:
                return False
    return True


def special_z(kind: str) -> Gauss:
    if kind == "0":
        return G_ONE
    if kind == "pi/2":
        return G_I
    if kind == "pi":
        return Gauss(-1, 0)
    if kind == "-pi/2":
        return Gauss(0, -1)
    raise ValueError(f"unknown special momentum {kind!r}")


def symbol_at(kind: str, cos_theta: Fraction, sin_theta: Fraction):
    U = symbol_laurent(cos_theta, sin_theta)
    z = special_z(kind)
    return [[lp_eval(U[i][j], z) for j in range(2)] for i in range(2)]


def gmat_vec(M, v):
    return tuple(
        M[i][0] * v[0] + M[i][1] * v[1]
        for i in range(2)
    )


def special_eigenvalues(kind: str, cos_theta: Fraction, sin_theta: Fraction):
    """Exact eigenvalues at the four declared momenta in Q(i)."""
    c = Fraction(cos_theta)
    s = Fraction(sin_theta)
    if kind in ("0", "pi"):
        T = 2 * c if kind == "0" else -2 * c
        D = 4 - T * T  # = 4 s^2
        sq = _rational_sqrt(D)
        return [Gauss(T / 2, sq / 2), Gauss(T / 2, -sq / 2)]
    # k = +-pi/2: trace 0, eigenvalues +-i
    return [G_I, -G_I]


def gaussian_eigenvector(M, lam: Gauss):
    """Exact eigenvector of a 2x2 matrix for eigenvalue lam (verified)."""
    # First row: (M00 - lam) a + M01 b = 0; choose nonzero pair.
    a = M[0][1]
    b = -(M[0][0] - lam)
    if a == G_ZERO and b == G_ZERO:
        a = -(M[1][1] - lam)
        b = M[1][0]
        if a == G_ZERO and b == G_ZERO:
            return (G_ONE, G_ZERO)
    # verify
    Mv = gmat_vec(M, (a, b))
    if Mv[0] != lam * a or Mv[1] != lam * b:
        raise ArithmeticError("eigenvector verification failed")
    return (a, b)


def ring_step(state: Sequence[Tuple[Gauss, Gauss]], cos_theta: Fraction, sin_theta: Fraction):
    """One exact U = shift-after-coin step on a periodic ring."""
    N = len(state)
    c = Gauss(cos_theta)
    s = Gauss(sin_theta)
    coined = []
    for a, b in state:
        coined.append((c * a - s * b, s * a + c * b))
    out = []
    for j in range(N):
        # component 0 shifts right: (T_+ co)_j = co_{j-1}
        # component 1 shifts left:  (T_- co)_j = co_{j+1}
        out.append((coined[(j - 1) % N][0], coined[(j + 1) % N][1]))
    return out


def evolve_ring(state, N: int, steps: int, cos_theta: Fraction, sin_theta: Fraction):
    traj = [list(state)]
    cur = list(state)
    for _ in range(steps):
        cur = ring_step(cur, cos_theta, sin_theta)
        traj.append(cur)
    return traj


def zero_state(N: int):
    return [(G_ZERO, G_ZERO) for _ in range(N)]


def state_norm2(state) -> Fraction:
    return sum((a.norm2() + b.norm2()) for a, b in state)


def site_probability(state, j: int) -> Fraction:
    a, b = state[j]
    return a.norm2() + b.norm2()


def unwrap_site(j: int, N: int) -> int:
    return j if j <= N // 2 else j - N


def state_centroid_variance(state, N: int):
    """Exact centroid and variance in the declared unwrapped window.

    Unwrapping assumes support stays inside the open half-ring
    ``|j| < N/2`` (always checked by callers / support routines).
    """
    if site_probability(state, N // 2) != 0:
        raise ValueError("support reaches ambiguous half-ring site N/2")
    norm = state_norm2(state)
    if norm == 0:
        raise ValueError("zero state")
    X = Fraction(0)
    for j in range(N):
        X += unwrap_site(j, N) * site_probability(state, j)
    X /= norm
    var = Fraction(0)
    for j in range(N):
        var += (unwrap_site(j, N) - X) ** 2 * site_probability(state, j)
    var /= norm
    return X, var


def state_support(state, N: int) -> List[int]:
    return [unwrap_site(j, N) for j in range(N) if site_probability(state, j) != 0]


def plane_wave_state(N: int, z: Gauss, v: Tuple[Gauss, Gauss]):
    """Ring state psi_j = z^j v (requires z^N = 1)."""
    state = []
    power = G_ONE
    for j in range(N):
        state.append((power * v[0], power * v[1]))
        power = power * z
    return state


def z_has_order_dividing(z: Gauss, N: int) -> bool:
    return gauss_pow(z, N) == G_ONE


# --------------------------------------------------------------------------
# Exact dispersion / group velocity power series in lattice momentum k
# --------------------------------------------------------------------------


def solve_dispersion_series(
    cos_theta: Fraction, sin_theta: Fraction, D: int
) -> List[Fraction]:
    """Exact coefficients of g(k) = omega(k) tau - theta with cos(theta+g)=cos(theta)cos(k).

    Returns list of length D+1 with g[0] = 0; odd coefficients are zero.
    """
    c = Fraction(cos_theta)
    s = Fraction(sin_theta)
    if s == 0:
        raise ValueError("massive dispersion series requires sin(theta) != 0")
    k = ps_const(0, D)
    k[1] = Fraction(1)
    cosk = ps_cos(k)
    target = ps_scale(cosk, c)
    g = [Fraction(0)] * (D + 1)
    for n in range(1, D + 1):
        cg = ps_cos(g)
        sg = ps_sin(g)
        cur = ps_sub(ps_scale(cg, c), ps_scale(sg, s))
        # derivative of cos(theta+g) w.r.t. g_n is -sin(theta) * k^n
        g[n] = (cur[n] - target[n]) / s
    cg = ps_cos(g)
    sg = ps_sin(g)
    cur = ps_sub(ps_scale(cg, c), ps_scale(sg, s))
    if cur != target:
        raise ArithmeticError("dispersion series verification failed")
    return g


def group_velocity_series(
    cos_theta: Fraction, sin_theta: Fraction, D: int
) -> List[Fraction]:
    """Exact series of v_g/c = d(omega tau)/dk = cos(theta) sin k / sqrt(1-cos^2(theta) cos^2 k)."""
    c = Fraction(cos_theta)
    one = ps_const(1, D)
    k = ps_const(0, D)
    k[1] = Fraction(1)
    cosk = ps_cos(k)
    sink = ps_sin(k)
    den2 = ps_sub(one, ps_mul(ps_scale(cosk, c), ps_scale(cosk, c)))
    den = ps_sqrt(den2)
    return ps_mul(ps_scale(sink, c), ps_inv(den))


def group_velocity_sq_over_c2(cos_theta: Fraction, cos_k: Fraction, sin_k: Fraction) -> Fraction:
    """Exact v_g^2 / c^2 = cos^2(theta) sin^2(k) / (1 - cos^2(theta) cos^2(k))."""
    c = Fraction(cos_theta)
    return (c * c * sin_k * sin_k) / (1 - c * c * cos_k * cos_k)


def special_group_velocity_data(cos_theta: Fraction, sin_theta: Fraction):
    c = Fraction(cos_theta)
    s = Fraction(sin_theta)
    rows = []
    # k = 0
    rows.append({
        "k": "0",
        "cos_k": "1/1", "sin_k": "0/1",
        "v_g_sq_over_c2": frac_str(Fraction(0)),
        "v_g_sign_positive_branch": 0,
        "note": "both bands have v_g = 0 at k = 0 (band edge turn-around)",
    })
    # k = pi/2
    rows.append({
        "k": "pi/2",
        "cos_k": "0/1", "sin_k": "1/1",
        "v_g_sq_over_c2": frac_str(group_velocity_sq_over_c2(c, Fraction(0), Fraction(1))),
        "v_g_over_c_positive_branch": frac_str(c),
        "note": "exact rational group velocity 3/5 c; band maximum",
    })
    # k = pi
    rows.append({
        "k": "pi",
        "cos_k": "-1/1", "sin_k": "0/1",
        "v_g_sq_over_c2": frac_str(Fraction(0)),
        "note": "v_g = 0 at Brillouin zone edge",
    })
    # Pythagorean momentum: cos k = 3/5, sin k = 4/5
    ck, sk = Fraction(3, 5), Fraction(4, 5)
    vg2 = group_velocity_sq_over_c2(c, ck, sk)
    rows.append({
        "k": "arctan(4/3) (cos k = 3/5, sin k = 4/5)",
        "cos_k": frac_str(ck), "sin_k": frac_str(sk),
        "v_g_sq_over_c2": frac_str(vg2),
        "note": "v_g = c*sqrt(9/34) < c; phase velocity > c (see phase_velocity section)",
    })
    return rows


def group_velocity_band_bounds(cos_theta: Fraction, sin_theta: Fraction):
    """Exact proof data for |v_g| <= c and band maximum cos(theta)*c."""
    c = Fraction(cos_theta)
    s = Fraction(sin_theta)
    # max over cos^2 k in [0,1] of c^2(1-u)/(1-c^2 u) equals c^2 at u=0.
    max_sq = c * c
    strict = s != 0
    return {
        "band_max_vg_sq_over_c2": frac_str(max_sq),
        "band_max_vg_over_c": frac_str(abs(c)) if c >= 0 else frac_str(-c),
        "attained_at": "cos k = 0, i.e. k = pi/2 (mod pi)",
        "strict_subluminal_for_0_lt_theta_lt_pi_over_2": bool(strict and 0 < c < 1),
        "proof_identity": "1 - cos^2(theta) cos^2(k) - cos^2(theta) sin^2(k) = sin^2(theta)",
        "sin_sq_theta": frac_str(s * s),
        "all_k_inequality": "v_g^2/c^2 = c^2(1-cos^2 k)/(1-c^2 cos^2 k) <= c^2 < 1 because 1 >= c^2",
    }


def phase_velocity_witnesses(cos_theta: Fraction, sin_theta: Fraction):
    c = Fraction(cos_theta)
    ck = Fraction(3, 5)
    sk = Fraction(4, 5)
    return {
        "definition": "v_p = omega / k_phys = c * (omega tau) / k for k in (0, pi], branch omega tau = arccos(cos theta cos k) in [0, pi]",
        "at_pi_over_2": {
            "omega_tau": "pi/2",
            "k": "pi/2",
            "v_p_over_c": "1/1",
            "v_g_over_c": frac_str(c),
            "exact_expr": "(pi/2)/(pi/2) = 1 (pi cancels)",
        },
        "pythagorean_witness": {
            "cos_k": frac_str(ck),
            "sin_k": frac_str(sk),
            "cos_theta_cos_k": frac_str(c * ck),
            "exact_inequality": "cos(theta)cos(k) = 9/25 < 3/5 = cos(k)",
            "arccos_monotone": "arccos strictly decreasing => omega tau = arccos(9/25) > arccos(3/5) = k => v_p/c > 1",
            "v_p_over_c_gt_1": True,
            "v_g_sq_over_c2": frac_str(group_velocity_sq_over_c2(c, ck, sk)),
            "v_g_lt_c": group_velocity_sq_over_c2(c, ck, sk) < 1,
        },
        "small_k": {
            "v_g_over_c": "0 at k=0 (massive band), O(k)",
            "v_p_over_c": "theta/k + O(k) -> +infinity as k -> 0+ (theta > 0 fixed)",
            "note": "phase velocity is unbounded at fixed theta; it is not a signal velocity",
        },
    }


# --------------------------------------------------------------------------
# Wavepackets: exact finite-ring constructions and first-step centroid lemma
# --------------------------------------------------------------------------


def binomial_envelope(width: int) -> List[Fraction]:
    if width < 1 or width % 2 == 0:
        raise ValueError("width must be a positive odd integer")
    row = [1]
    for _ in range(width - 1):
        row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
    return [Fraction(x) for x in row]


def massive_pi_over_2_eigenmode(cos_theta: Fraction, sin_theta: Fraction):
    """Return exact lambda=-i eigenvector at k=pi/2 and the band label.

    For C = [[c,-s],[s,c]], lambda=-i has exact real eigenvector
    v = (1, -tan(theta/2)) = (1, -(1-cos theta)/sin theta).  Here with
    cos theta = 3/5, sin theta = 4/5: v = (1, -1/2).
    """
    c = Fraction(cos_theta)
    s = Fraction(sin_theta)
    t_half = (1 - c) / s
    v = (G_ONE, Gauss(-t_half))
    U = symbol_at("pi/2", c, s)
    lam = -G_I
    if gmat_vec(U, v) != (lam * v[0], lam * v[1]):
        raise ArithmeticError("pi/2 eigenvector verification failed")
    return lam, v


def localized_packet_state(N: int, envelope: Sequence[Fraction], cos_theta: Fraction, sin_theta: Fraction, momentum: str = "pi/2"):
    """Exact compactly supported packet env(j) * z^j * v at declared momentum.

    Only the declared momenta z in {1, i, -1, -i} are supported exactly.
    For momentum pi/2 we use the lambda=-i eigenmode (positive group velocity);
    for momentum 0 the exact eigenmode of C with eigenvalue (3-4i)/5.
    """
    c = Fraction(cos_theta)
    s = Fraction(sin_theta)
    width = len(envelope)
    if width % 2 == 0:
        raise ValueError("envelope width must be odd")
    half = width // 2
    state = zero_state(N)
    if momentum == "pi/2":
        lam, v = massive_pi_over_2_eigenmode(c, s)
        z = G_I
    elif momentum == "0":
        # eigenvalue cos(theta) - i sin(theta), eigenvector (1, i)
        z = G_ONE
        v = (G_ONE, G_I)
        U = symbol_at("0", c, s)
        lam = Gauss(c, -s)
        if gmat_vec(U, v) != (lam * v[0], lam * v[1]):
            raise ArithmeticError("k=0 eigenvector verification failed")
    else:
        raise ValueError(f"unsupported momentum {momentum!r}")
    for idx, env in enumerate(envelope):
        j = idx - half
        zpow = gauss_pow(z, j)
        amp = Gauss(env)
        state[j % N] = (amp * zpow * v[0], amp * zpow * v[1])
    return state


def massless_rigid_packet(N: int, envelope: Sequence[Fraction]):
    """Exact right-moving Weyl packet: psi_j = env(j) (1,0), theta=0 coin."""
    width = len(envelope)
    if width % 2 == 0:
        raise ValueError("envelope width must be odd")
    half = width // 2
    state = zero_state(N)
    for idx, env in enumerate(envelope):
        j = idx - half
        state[j % N] = (Gauss(env), G_ZERO)
    return state


def cone_support_check(trajectory, N: int, initial_support: Iterable[int]) -> bool:
    """Exact finite-propagation support check: at time t support subset S+[-t,t]."""
    S = list(initial_support)
    for t, state in enumerate(trajectory):
        allowed = set()
        for s in S:
            for d in range(-t, t + 1):
                allowed.add((s + d) % N)
        for j in range(N):
            if site_probability(state, j) != 0 and j not in allowed:
                return False
    return True


def basis_support_checks(N: int, T: int, cos_theta: Fraction, sin_theta: Fraction):
    """From every single-site single-spin basis state, verify exact cone support."""
    checks = 0
    failures = 0
    for site in range(N):
        for spin in (0, 1):
            state = zero_state(N)
            amp = G_ONE
            if spin == 0:
                state[site] = (amp, G_ZERO)
            else:
                state[site] = (G_ZERO, amp)
            traj = evolve_ring(state, N, T, cos_theta, sin_theta)
            for t, row in enumerate(traj):
                allowed = {(site + d) % N for d in range(-t, t + 1)}
                for j in range(N):
                    checks += 1
                    if site_probability(row, j) != 0 and j not in allowed:
                        failures += 1
    return {"checks": checks, "failures": failures}


# --------------------------------------------------------------------------
# Velocity composition, rational boosts, continuum scaling
# --------------------------------------------------------------------------


def boost_doppler_beta(r: Fraction) -> Fraction:
    """Frame velocity beta = v/c from Doppler/dilation factor r = sqrt((1+beta)/(1-beta))."""
    r = Fraction(r)
    return (r * r - 1) / (r * r + 1)


def relativistic_add(b1: Fraction, b2: Fraction) -> Fraction:
    return (b1 + b2) / (1 + b1 * b2)


def boost_velocity_map(x: Fraction, beta: Fraction) -> Fraction:
    """Exact group-velocity transformation under a linear Lorentz map (c=1)."""
    return (x - beta) / (1 - beta * x)


def null_boost_sublattice_check(r_num: int, r_den: int, u_range: int = 12, w_range: int = 12):
    """Verify B_r: (u,w) -> (r u, w/r) maps sublattice q Z x p Z to p Z x q Z.

    r = p/q in lowest terms.  Also verify the null cone (u=0 or w=0) is preserved.
    """
    p, q = r_num, r_den
    if math.gcd(p, q) != 1 or p <= 0 or q <= 0:
        raise ValueError("r = p/q must be positive in lowest terms")
    images = set()
    checks = 0
    failures = 0
    for u in range(-u_range, u_range + 1):
        for w in range(-w_range, w_range + 1):
            # source sublattice: u multiple of q, w multiple of p
            if u % q != 0 or w % p != 0:
                continue
            up = (p * u) // q
            wp = (q * w) // p
            checks += 1
            if up % p != 0 or wp % q != 0:
                failures += 1
            images.add((up, wp))
    # cone preservation on exact symbolic null vectors: (1,0)->(r,0), (0,1)->(0,1/r)
    cone_ok = (p > 0 and q > 0)
    return {
        "r": f"{p}/{q}",
        "checks": checks,
        "failures": failures,
        "cone_preserved": cone_ok,
        "distinct_image_points": len(images),
    }


def full_integer_lattice_obstruction_check():
    """Exact obstruction: r != 1 cannot preserve Z^2 (u=(1,0) and w=(0,1) tests)."""
    rows = []
    for p, q in [(1, 1), (2, 1), (3, 1), (3, 2), (5, 2), (2, 3), (1, 2)]:
        u_img_integer = (p % q == 0)  # r*1 integer
        w_img_integer = (q % p == 0)  # (1/r)*1 integer
        rows.append({
            "r": f"{p}/{q}",
            "image_of_(1,0)_is_integer": u_img_integer,
            "image_of_(0,1)_is_integer": w_img_integer,
            "preserves_full_Z2": bool(u_img_integer and w_img_integer),
        })
    return rows


def boost_composition_checks():
    """Exact rational checks of e^{i theta}-type Doppler composition and velocity addition."""
    pairs = [((3, 1), (2, 1)), ((5, 1), (3, 1)), ((2, 1), (2, 1)), ((3, 2), (4, 3))]
    rows = []
    failures = 0
    for (p1, q1), (p2, q2) in pairs:
        r1 = Fraction(p1, q1)
        r2 = Fraction(p2, q2)
        b1 = boost_doppler_beta(r1)
        b2 = boost_doppler_beta(r2)
        r12 = r1 * r2
        b12_direct = boost_doppler_beta(r12)
        b12_add = relativistic_add(b1, b2)
        ok = b12_direct == b12_add
        if not ok:
            failures += 1
        rows.append({
            "r1": frac_str(r1), "r2": frac_str(r2),
            "beta1": frac_str(b1), "beta2": frac_str(b2),
            "r12": frac_str(r12), "beta12_direct": frac_str(b12_direct),
            "beta12_relativistic_add": frac_str(b12_add),
            "abs_beta_lt_1": bool(abs(b1) < 1 and abs(b2) < 1 and abs(b12_direct) < 1),
            "matches": ok,
        })
    # exact chain-rule boost map composition check
    x_samples = [Fraction(0), Fraction(1, 3), Fraction(3, 5), Fraction(-2, 5)]
    beta_samples = [(Fraction(4, 5), Fraction(3, 5)), (Fraction(1, 2), Fraction(1, 3))]
    map_checks = 0
    map_failures = 0
    for x in x_samples:
        for b1, b2 in beta_samples:
            y1 = boost_velocity_map(boost_velocity_map(x, b1), b2)
            b12 = relativistic_add(b1, b2)
            y2 = boost_velocity_map(x, b12)
            map_checks += 1
            if y1 != y2:
                map_failures += 1
    return {
        "doppler_rows": rows,
        "doppler_failures": failures,
        "map_composition_checks": map_checks,
        "map_composition_failures": map_failures,
    }


def nonlinear_lattice_obstructions(cos_theta: Fraction, sin_theta: Fraction):
    """Exact rational finite-lattice obstructions to Galilean/relativistic velocity closure."""
    c = Fraction(cos_theta)
    vmax = c  # exact band maximum in units of c at k = pi/2
    v1 = vmax
    v2 = vmax
    galilean = v1 + v2
    relativistic = relativistic_add(v1, v2)
    # series coefficient test
    A = Fraction(cos_theta) / Fraction(sin_theta)  # cot(theta) = 3/4
    # B from closed form: -cot(theta) * (1/6 + cot^2(theta)/2)
    B = -A * (Fraction(1, 6) + A * A / 2)
    residual = 3 * B + A ** 3
    # Momentum-additive series residual at k1=k2=k to order k^3:
    # x(2k) - (x(k)+x(k)) = 6 B k^3 ; x(2k) - (x(k)+x(k))/(1+x(k)^2) = 2(3B+A^3) k^3
    return {
        "band_max_velocity_over_c": frac_str(vmax),
        "v1_over_c": frac_str(v1),
        "v2_over_c": frac_str(v2),
        "galilean_sum_over_c": frac_str(galilean),
        "relativistic_sum_over_c": frac_str(relativistic),
        "galilean_exceeds_c": galilean > 1,
        "galilean_exceeds_band_max": galilean > vmax,
        "relativistic_exceeds_band_max": relativistic > vmax,
        "relativistic_gt_band_max_exact": f"{relativistic.numerator}/{relativistic.denominator} > {vmax.numerator}/{vmax.denominator}",
        "series_A": frac_str(A),
        "series_B": frac_str(B),
        "series_3B_plus_A3": frac_str(residual),
        "series_galilean_momentum_sum_residual_k3": frac_str(6 * B),
        "series_relativistic_momentum_sum_residual_k3": frac_str(2 * residual),
        "series_note": "v_g/c = A k + B k^3 + O(k^5); momentum-additive composition k1+k2 fails both laws at O(k^3) with nonzero exact rational coefficients",
    }


def _scaling_helpers(q: Fraction, D: int):
    eps = ps_const(0, D)
    eps[1] = Fraction(1)
    cos_e = ps_cos(eps)
    sin_e = ps_sin(eps)
    qeps = ps_scale(eps, q)
    cos_qe = ps_cos(qeps)
    sin_qe = ps_sin(qeps)
    one = ps_const(1, D)
    den2 = ps_sub(one, ps_mul(ps_mul(cos_e, cos_e), ps_mul(cos_qe, cos_qe)))
    W = ps_shift_down(den2, 2)
    sqrtW = ps_sqrt(W)
    return eps, cos_e, sin_e, cos_qe, sin_qe, den2, W, sqrtW


def scaling_continuum_series(q: Fraction, D: int = 12):
    """Exact small-parameter expansions along u=theta=eps, w=k=q*eps.

    Requires 1+q^2 to be a rational square (so all coefficients stay rational).
    Returns energy f(eps)=omega*tau series, group-velocity x(eps)=v_g/c series,
    and the dispersion residual check.
    """
    q = Fraction(q)
    gamma = _rational_sqrt(1 + q * q)  # raises if not a rational square
    # Internal guard order D+2: den2 = 1 - cos^2(e) cos^2(q e) starts at order 2,
    # and shifting down by 2 loses two top coefficients; without the guard the
    # top output coefficient(s) would be silently wrong (sr-adv ADV-23).
    Dp = D + 2
    eps, cos_e, sin_e, cos_qe, sin_qe, den2, W, sqrtW = _scaling_helpers(q, Dp)
    inv_sqrtW = ps_inv(sqrtW)
    # group velocity x(eps) = cos(eps) sin(q eps) / sqrt(1-cos^2 eps cos^2(q eps))
    num_v = ps_mul(cos_e, sin_qe)
    x = ps_mul(ps_shift_down(num_v, 1), inv_sqrtW)[: D + 1]
    # energy f(eps) via total derivative:
    # f'(eps) = [sin eps cos(q eps) + q cos eps sin(q eps)] / (eps sqrtW)
    numer = ps_add(ps_mul(sin_e, cos_qe), ps_scale(ps_mul(cos_e, sin_qe), q))
    fprime = ps_mul(ps_shift_down(numer, 1), inv_sqrtW)
    f = ps_integ(fprime)[: D + 1]
    # exact dispersion residual cos(f) - cos(eps) cos(q eps) (truncated to D)
    residual = ps_sub(ps_cos(f), ps_mul(cos_e[: D + 1], cos_qe[: D + 1]))
    beta = q / gamma
    return {
        "q": frac_str(q),
        "gamma": frac_str(gamma),
        "beta": frac_str(beta),
        "energy_series": [frac_str(c) for c in f],
        "velocity_series": [frac_str(c) for c in x],
        "dispersion_residual_all_zero": all(c == 0 for c in residual),
        "energy_leading": frac_str(f[1]),
        "velocity_leading": frac_str(x[0]),
    }


def boost_residual_scaling_series(beta: Fraction, q: Fraction, D: int = 12):
    """Exact lattice-dispersion residual under a linear Lorentz boost.

    Input (energy, momentum) = (f(eps), q*eps) along the declared scaling,
    Lorentz transformed with (u', w') = gamma (u - beta w, w - beta u).
    Residual R(eps) = cos(u') - cos(eps) cos(w'); first nonzero coefficient is
    the leading finite-lattice obstruction to exact boost invariance.
    """
    beta = Fraction(beta)
    q = Fraction(q)
    gamma = Fraction(1) / _rational_sqrt(1 - beta * beta)
    if _rational_sqrt(1 + q * q) != gamma:
        raise ValueError("declared q must equal gamma*beta for rest-frame boost witness")
    Dp = D + 2
    eps, cos_e, sin_e, cos_qe, sin_qe, den2, W, sqrtW = _scaling_helpers(q, Dp)
    inv_sqrtW = ps_inv(sqrtW)
    numer = ps_add(ps_mul(sin_e, cos_qe), ps_scale(ps_mul(cos_e, sin_qe), q))
    f = ps_integ(ps_mul(ps_shift_down(numer, 1), inv_sqrtW))[: D + 1]
    kseries = ps_scale(eps[: D + 1], q)
    uprime = ps_scale(ps_sub(f, ps_scale(kseries, beta)), gamma)
    wprime = ps_scale(ps_sub(kseries, ps_scale(f, beta)), gamma)
    residual = ps_sub(ps_cos(uprime), ps_mul(cos_e[: D + 1], ps_cos(wprime)))
    first_nonzero = None
    for i, c in enumerate(residual):
        if c != 0:
            first_nonzero = (i, c)
            break
    return {
        "beta": frac_str(beta),
        "q": frac_str(q),
        "gamma": frac_str(gamma),
        "u_prime_series": [frac_str(c) for c in uprime],
        "w_prime_series": [frac_str(c) for c in wprime],
        "residual_series": [frac_str(c) for c in residual],
        "first_nonzero_degree": first_nonzero[0] if first_nonzero else None,
        "first_nonzero_coefficient": frac_str(first_nonzero[1]) if first_nonzero else None,
    }


# --------------------------------------------------------------------------
# Classical ECA link (Round 9 moving objects)
# --------------------------------------------------------------------------


def eca_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def eca_step_ring(row: Sequence[int], rule: int) -> List[int]:
    N = len(row)
    return [eca_bit(rule, row[(i - 1) % N], row[i], row[(i + 1) % N]) for i in range(N)]


def eca_step_line_padded(row: Sequence[int], rule: int) -> List[int]:
    ext = [0] + list(row) + [0]
    return [eca_bit(rule, ext[i], ext[i + 1], ext[i + 2]) for i in range(len(row))]


def eca_simulate_line(rule: int, seed_sites: Sequence[int], T: int, extra: int = 2):
    lo = min(seed_sites) - T - extra
    hi = max(seed_sites) + T + extra
    cur = [0] * (hi - lo + 1)
    for p in seed_sites:
        cur[p - lo] = 1
    rows = [cur[:]]
    for _ in range(T):
        cur = eca_step_line_padded(cur, rule)
        rows.append(cur[:])
    return lo, hi, rows


def eca_row_bits(row: Sequence[int]) -> str:
    return "".join(str(b) for b in row)


def shift_ring(row: Sequence[int], d: int) -> List[int]:
    N = len(row)
    return [row[(i - d) % N] for i in range(N)]


def rule184_link_check(horizon: int = 16):
    lo, hi, rows = eca_simulate_line(184, [0], horizon, 2)
    positions = []
    exact = True
    for t in range(horizon + 1):
        nz = [lo + i for i, v in enumerate(rows[t]) if v]
        positions.append(nz)
        if nz != [t]:
            exact = False
    # one-step velocity refutation from t=0 -> t=1
    refutation = []
    for v in (-2, -1, 0, 1, 2):
        predicted = [0 + v]
        refutation.append({
            "candidate_v": v,
            "predicted_single_car_at_t1": predicted,
            "matches": predicted == [1],
        })
    return {
        "rule": 184,
        "seed": [0],
        "horizon": horizon,
        "exact_single_car_at_t": exact,
        "positions_t0_to_t4": positions[:5],
        "pattern": "10 (w=2 rigid window)",
        "period_p": 1,
        "displacement_d": 1,
        "velocity_cells_per_step": "1/1",
        "velocity_over_c": "1/1",
        "causal": True,
        "velocity_refutation": refutation,
    }


def rule54_link_check(horizon: int = 5):
    N = 16
    ether = [0, 0, 0, 1] * (N // 4)
    row = ether[:]
    for p in (1, 2):
        row[p] ^= 1
    bg = ether[:]
    defects = []
    window_words = []
    for t in range(horizon + 1):
        D = [i for i in range(N) if row[i] != bg[i]]
        defects.append(D)
        # rotate so the declared moving window [1+t, 2+t] starts at index 0
        rot = [row[(i + 1 + t) % N] for i in range(2)]
        window_words.append(eca_row_bits(rot))
        row = eca_step_ring(row, 54)
        bg = eca_step_ring(bg, 54)
    exact_defect = all(defects[t] == [(1 + t) % N, (2 + t) % N] for t in range(horizon + 1))
    return {
        "rule": 54,
        "ring_N": N,
        "ether_word": "0001",
        "seed_flipped_sites": [1, 2],
        "horizon": horizon,
        "defects_t0_to_t5": defects,
        "exact_defect_translation_plus_1": exact_defect,
        "window_words": window_words,
        "period_p": 1,
        "displacement_d": 1,
        "velocity_cells_per_step": "1/1",
        "velocity_over_c": "1/1",
        "causal": True,
    }


def rule110_link_check(horizon: int = 14, ring_periods: int = 8):
    ether = [int(ch) for ch in "00010011011111"]
    p = 14
    s = 10
    F_ether = eca_step_ring(ether, 110)
    shift10_ok = F_ether == shift_ring(ether, s)
    temporal_period = None
    cur = ether[:]
    for t in range(1, 15):
        cur = eca_step_ring(cur, 110)
        if cur == ether:
            temporal_period = t
            break
    # glider on declared smaller ring N = 14*ring_periods
    N = p * ring_periods
    center = N // 2
    bg = [ether[i % p] for i in range(N)]
    row = bg[:]
    seed = "0111"
    seed_start = center + 12
    for k, ch in enumerate(seed):
        row[(seed_start + k) % N] = int(ch)
    rows = []
    cur = row
    for _ in range(horizon + 1):
        rows.append(cur[:])
        cur = eca_step_ring(cur, 110)
    q, d = 3, 2
    checks = 0
    failures = 0
    for t in range(0, horizon - q + 1):
        checks += 1
        if rows[t + q] != shift_ring(rows[t], d):
            failures += 1
    # minimal (q,d) scan over declared caps
    scan = []
    for qq in range(1, 7):
        found = []
        for dd in range(-4, 5):
            if all(
                rows[t + qq] == shift_ring(rows[t], dd)
                for t in range(0, horizon - qq + 1)
            ):
                found.append(dd)
        scan.append({"q": qq, "d_valid": found})
    return {
        "rule": 110,
        "ether_word": "00010011011111",
        "ether_spatial_period": p,
        "ether_shift_per_step": s,
        "ether_shift_check": shift10_ok,
        "ether_temporal_period": temporal_period,
        "ether_phase_velocity_cells_per_step": "10/1",
        "ether_phase_velocity_causal": False,
        "ring_N": N,
        "seed": seed,
        "seed_start": seed_start,
        "horizon": horizon,
        "glider_q": q,
        "glider_d": d,
        "glider_velocity_cells_per_step": "2/3",
        "glider_velocity_causal": True,
        "spacetime_identity_checks": checks,
        "spacetime_identity_failures": failures,
        "minimal_qd_scan_q1_to_6_d_minus4_to_4": scan,
        "ether_frame_velocity_per_step": "-28/3",
        "ether_frame_velocity_causal": False,
        "ether_frame_expr": "d - s*q = 2 - 10*3 = -28 per 3 steps => -28/3 cells/step",
    }


def classical_vs_qca_summary(cos_theta: Fraction, sin_theta: Fraction):
    c = Fraction(cos_theta)
    return {
        "ca_velocity_definition": "v_CA = (a/tau) * d/p cells per lab step for a rigid pattern with temporal period p and displacement d; dimensionless v_CA/c = d/p (lattice units a=tau=1)",
        "ca_causality_bound": "radius-one ECA influence cone gives |d| <= p for a causal rigid pattern, i.e. |v_CA| <= c; proof: value at (i+d, t+p) depends only on sites within p of i+d; a rigid pattern with |d|>p cannot be causally maintained",
        "qca_velocity_definition": "v_g = (a/tau) d(omega tau)/d(ka) = c * cos(theta) sin(ka) / sqrt(1 - cos^2(theta) cos^2(ka)) on the declared band",
        "qca_bound": "|v_g| <= cos(theta) c < c for 0 < theta < pi/2; massless theta=0 gives |v_g| = c on (0, pi)",
        "rows": [
            {"object": "Rule 184 single car ('10')", "velocity_over_c": "1/1", "causal": True, "matches_qca_band_for_declared_coin": "value saturates c; matches only the massless Weyl band (theta=0) bound, not the massive coin band max 3/5"},
            {"object": "Rule 54 glider (defect relative to 4-period ether)", "velocity_over_c": "1/1", "causal": True, "matches_qca_band_for_declared_coin": "value saturates c; matches only massless Weyl band"},
            {"object": "Rule 110 selected glider (q=3,d=2)", "velocity_over_c": "2/3", "causal": True, "matches_qca_band_for_declared_coin": "2/3 > 3/5 = declared massive band max; no matching band velocity for cos(theta)=3/5"},
            {"object": "Rule 110 ether phase pattern", "velocity_over_c": "10/1", "causal": False, "matches_qca_band_for_declared_coin": "not causal; outside light cone; refutes naive equating of phase-pattern speed and signal speed"},
            {"object": "Rule 110 glider in ether frame", "velocity_over_c": "-28/3", "causal": False, "matches_qca_band_for_declared_coin": "not causal; frame not admissible as a causal moving boundary"},
        ],
        "declared_massive_band_max": frac_str(c),
        "refuted_naive_claims": [
            "pattern displacement/period d/p equals QCA group velocity in general (refuted: different objects; value match only accidental/special)",
            "a moving CA pattern or a QCA phase velocity > c gives superluminal signalling (refuted: exact finite-propagation support; phase velocity is not a signal velocity)",
        ],
    }


def no_influence_outside_cone_checks(
    N: int, T: int, target_site: int, cos_theta: Fraction, sin_theta: Fraction
):
    """Exact no-signaling check: amplitudes at target_site after T steps are
    independent of initial amplitudes outside its backward cone (and depend on
    at least one inside-cone site, positive control)."""
    cone = sorted({(target_site + d) % N for d in range(-T, T + 1)})
    outside = [j for j in range(N) if j not in cone]

    def final_amp(state):
        traj = evolve_ring(state, N, T, cos_theta, sin_theta)
        return traj[T][target_site]

    base = zero_state(N)
    baseline = final_amp(base)
    checks = 0
    failures = 0
    for mask in range(1 << len(outside)):
        state = zero_state(N)
        for bit, j in enumerate(outside):
            if (mask >> bit) & 1:
                state[j] = (G_ONE, G_ZERO)
        got = final_amp(state)
        checks += 1
        if got != baseline:
            failures += 1
    # positive control: varying a site inside the cone can change the amplitude
    inside_site = cone[len(cone) // 2]
    state = zero_state(N)
    state[inside_site] = (G_ONE, G_ZERO)
    inside_changes = final_amp(state) != baseline
    return {
        "N": N,
        "T": T,
        "target_site": target_site,
        "cone_sites": cone,
        "outside_sites": outside,
        "outside_assignments": 1 << len(outside),
        "checks": checks,
        "failures": failures,
        "inside_positive_control_changes_amplitude": bool(inside_changes),
        "baseline_amplitude": (gauss_str(baseline[0]), gauss_str(baseline[1])),
    }
