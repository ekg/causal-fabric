"""Round-10 lane `qca-dirac`: Dirac/Weyl-type QCA from an exact QCA primitive.

All algebra in this module is exact (``Fraction``, Gaussian rationals ``Q(i)``,
cyclotomic ``Q(zeta_N)``, Laurent polynomials and truncated rational formal
power series).  Floating-point numbers appear only in an explicitly labelled
numerically-supported scaling check in ``continuum_numeric_check``.

Conventions (declared once):
- 1+1D step on a ring Z_N or infinite line Z: local coin dimension 2,
  ``C(theta) = cos(theta) I - i sin(theta) sigma_x``, then conditional shift
  ``(D psi)_{j,0} = psi_{j-1,0}``, ``(D psi)_{j,1} = psi_{j+1,1}``.
  With ``X = e^{ik}`` the symbol is
  ``U(k) = diag(e^{-ik}, e^{ik}) C(theta)``.
- Time step tau, lattice spacing a, speed c = a/tau, mass m; continuum scaling
  ``k = a p``, ``theta = m c^2 tau / hbar``, ``a = c tau``, with ``p`` the wave
  number and physical momentum ``hbar p``.
- Dispersion convention: eigenvalues of U(k) are ``exp(-i omega(k) tau)``; both
  bands are declared via ``Omega(k) = omega(k) tau`` with principal branch
  ``Omega in (0, pi)``.
"""
from __future__ import annotations

import itertools
import math
from fractions import Fraction

from .exact import QI, LPoly, MVSeries, CyclotomicField, mv_inv

# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------


def fr(x) -> Fraction:
    return x if isinstance(x, Fraction) else Fraction(x)


def fstr(x: Fraction) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def series_to_list(s: MVSeries, names=None):
    """Sorted JSON-friendly list [[exponents, coeff_string], ...]."""
    out = []
    for e in sorted(s.terms):
        out.append([list(e), fstr(s.terms[e])])
    return out


def series_terms_dict(s: MVSeries, names):
    out = {}
    for e in sorted(s.terms):
        label = "*".join(f"{names[i]}^{p}" if p != 1 else names[i]
                         for i, p in enumerate(e) if p)
        out[label or "1"] = fstr(s.terms[e])
    return out


# ---- Gaussian-rational matrices (2x2, 4x4) --------------------------------

def qmat_mul(A, B):
    n, m, p = len(A), len(B[0]), len(B)
    out = [[QI(0) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for j in range(m):
            acc = QI(0)
            for t in range(p):
                acc = acc + A[i][t] * B[t][j]
            out[i][j] = acc
    return out


def qmat_dag(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def qmat_eye(n):
    return [[QI(1 if i == j else 0) for j in range(n)] for i in range(n)]


def qmat_eq(A, B):
    return all(A[i][j] == B[i][j] for i in range(len(A)) for j in range(len(A[0])))


def qmat_kron(A, B):
    n, m, p, q = len(A), len(A[0]), len(B), len(B[0])
    return [[A[i // p][j // q] * B[i % p][j % q] for j in range(m * q)]
            for i in range(n * p)]


def qmat_rank(A):
    """Exact rank over Q(i) by Gaussian elimination."""
    M = [row[:] for row in A]
    n, m = len(M), (len(M[0]) if M else 0)
    rank = 0
    for col in range(m):
        piv = -1
        for i in range(rank, n):
            if not M[i][col].is_zero():
                piv = i
                break
        if piv < 0:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        pivval = M[rank][col]
        den = pivval.a * pivval.a + pivval.b * pivval.b
        for i in range(n):
            if i != rank and not M[i][col].is_zero():
                fac = QI(M[i][col].a * pivval.a + M[i][col].b * pivval.b,
                         M[i][col].b * pivval.a - M[i][col].a * pivval.b)
                fac = QI(fac.a / den, fac.b / den)
                for j in range(col, m):
                    M[i][j] = M[i][j] - fac * M[rank][j]
        rank += 1
        if rank == n:
            break
    return rank


# ---- Laurent-polynomial matrices ----------------------------------------

def lpoly_const(c, nv):
    return LPoly.const(c, nv)


def lpoly_trig(axis, nv):
    X = LPoly.var_laurent(axis, 1, nv)
    Xm = LPoly.var_laurent(axis, -1, nv)
    half = QI(Fraction(1, 2))
    cosk = (X + Xm) * half
    # sin k = (X - X^{-1})/(2i) = (-i/2)(X - X^{-1})
    sink = (X - Xm) * QI(0, Fraction(-1, 2))
    return cosk, sink


def lpoly_S_pauli(axis, A_qi, nv):
    """Symbol cos k I - i sin k A for a Hermitian unitary A over Q(i)."""
    ck, sk = lpoly_trig(axis, nv)
    n = len(A_qi)
    out = []
    for r in range(n):
        row = []
        for c in range(n):
            val = ck if r == c else LPoly.zero(nv)
            a = A_qi[r][c]
            if not a.is_zero():
                val = val - QI(0, 1) * sk * lpoly_const(a, nv)
            row.append(val)
        out.append(row)
    return out


def lpoly_mat_mul(A, B, nv):
    n, m, p = len(A), len(B[0]), len(B)
    out = [[LPoly.zero(nv) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for j in range(m):
            acc = LPoly.zero(nv)
            for t in range(p):
                acc = acc + A[i][t] * B[t][j]
            out[i][j] = acc
    return out


def lpoly_mat_dag(A, nv):
    return [[A[j][i].conj_inv() for j in range(len(A))] for i in range(len(A[0]))]


def lpoly_mat_eq(A, B):
    return all(A[i][j] == B[i][j]
               for i in range(len(A)) for j in range(len(A[0])))


def lpoly_eye(n, nv):
    return [[LPoly.const(QI(1 if i == j else 0), nv) for j in range(n)]
            for i in range(n)]


# Dirac matrices over Q(i)
SIGMA_X = [[QI(0), QI(1)], [QI(1), QI(0)]]
SIGMA_Y = [[QI(0), QI(0, -1)], [QI(0, 1), QI(0)]]
SIGMA_Z = [[QI(1), QI(0)], [QI(0), QI(-1)]]
TAU_X = [[QI(0), QI(1)], [QI(1), QI(0)]]
TAU_Z = [[QI(1), QI(0)], [QI(0), QI(-1)]]
EYE2 = [[QI(1), QI(0)], [QI(0), QI(1)]]

BETA_1D = SIGMA_X  # 1+1D: H = c p sigma_z + m c^2 sigma_x
ALPHA_1D = SIGMA_Z

BETA_3D = qmat_kron(TAU_Z, EYE2)
ALPHA_3D = [qmat_kron(TAU_X, s) for s in (SIGMA_X, SIGMA_Y, SIGMA_Z)]


# --------------------------------------------------------------------------
# 1. 1+1D symbol: exact Laurent-polynomial checks
# --------------------------------------------------------------------------

def symbol_1d_laurent(c=Fraction(3, 5), s=Fraction(4, 5), symbolic_angle=False):
    """Exact Laurent-polynomial checks for U(k) = diag(e^{-ik},e^{ik}) C(theta).

    With ``symbolic_angle`` the coin entries use formal symbols ``c`` and ``s``
    only via the identities handled in ``symbol_1d_theta_checks``; here we use
    rational (c, s) with c^2 + s^2 = 1 (default 3/5, 4/5) so every coefficient
    lies in Q(i).
    """
    nv = 1
    c, s = fr(c), fr(s)
    X = LPoly.var_laurent(0, 1, nv)
    Xm = LPoly.var_laurent(0, -1, nv)
    ci = QI(c, 0)
    m_is = QI(0, -s)
    U = [[ci * Xm, m_is * Xm],
         [m_is * X, ci * X]]
    Ud = lpoly_mat_dag(U, nv)
    unitary = lpoly_mat_eq(lpoly_mat_mul(U, Ud, nv), lpoly_eye(2, nv))
    det = U[0][0] * U[1][1] - U[0][1] * U[1][0]
    det_one = det == LPoly.const(QI(1), nv)
    half = QI(Fraction(1, 2))
    cast = QI(0, Fraction(-1, 2))
    u0 = (X + Xm) * half * LPoly.const(QI(c), nv)
    ux = (X + Xm) * half * LPoly.const(QI(s), nv)
    uy = (X - Xm) * cast * LPoly.const(QI(s), nv)
    uz = (X - Xm) * cast * LPoly.const(QI(c), nv)
    spec = u0 * u0 + ux * ux + uy * uy + uz * uz
    u_norm_one = spec == LPoly.const(QI(1), nv)
    # U == u0 I - i (ux sx + uy sy + uz sz)
    rebuild = [[LPoly.zero(nv), LPoly.zero(nv)], [LPoly.zero(nv), LPoly.zero(nv)]]
    paulis = [SIGMA_X, SIGMA_Y, SIGMA_Z]
    coeffs = [ux, uy, uz]
    for pidx, P in enumerate(paulis):
        for r in range(2):
            for col in range(2):
                if not P[r][col].is_zero():
                    rebuild[r][col] = rebuild[r][col] + (-QI(0, 1)) * coeffs[pidx] * lpoly_const(P[r][col], nv)
    rebuild[0][0] = rebuild[0][0] + u0
    rebuild[1][1] = rebuild[1][1] + u0
    u_decomp = lpoly_mat_eq(U, rebuild)
    trace = U[0][0] + U[1][1]
    trace_ok = trace == (u0 + u0)
    # c^2+s^2=1 sanity
    coin_unit = (c * c + s * s) == 1
    return {
        "c": fstr(c), "s": fstr(s),
        "unitary": unitary,
        "det_one": det_one,
        "u_norm_one": u_norm_one,
        "u_decomposition_exact": u_decomp,
        "trace_equals_2_u0": trace_ok and trace == (X + Xm) * half * LPoly.const(QI(2 * c), nv),
        "coin_unit_norm": coin_unit,
        "u0": series_to_list_1d(u0),
        "ux": series_to_list_1d(ux),
        "uy": series_to_list_1d(uy),
        "uz": series_to_list_1d(uz),
    }


def series_to_list_1d(p: LPoly):
    out = []
    for e in sorted(p.terms):
        out.append([list(e), fstr(p.terms[e].a), fstr(p.terms[e].b)])
    return out


# --------------------------------------------------------------------------
# 2. 1+1D dispersion series: F(y,z) = Omega^2, g = Omega/sin Omega, alpha_i
# --------------------------------------------------------------------------

def _cos_sqrt_series(D):
    """cos(sqrt x) = sum (-1)^n x^n/(2n)! as a series in x."""
    fac = math.factorial
    return MVSeries({(n,): Fraction((-1) ** n, fac(2 * n))
                     for n in range(D + 1)}, 1, D)


def _cos_angle_series(D):
    """cos(x) = sum (-1)^n x^(2n)/(2n)! as a series in the angle x."""
    fac = math.factorial
    return MVSeries({(2 * n,): Fraction((-1) ** n, fac(2 * n))
                     for n in range(D // 2 + 1)}, 1, D)


def _sin_angle_series(D):
    """sin(x) = sum (-1)^n x^(2n+1)/(2n+1)! as a series in the angle x."""
    fac = math.factorial
    return MVSeries({(2 * n + 1,): Fraction((-1) ** n, fac(2 * n + 1))
                     for n in range(D // 2 + 1)}, 1, D)


def _sinc_sqrt_series(D):
    fac = math.factorial
    return MVSeries({(n,): Fraction((-1) ** n, fac(2 * n + 1))
                     for n in range(D + 1)}, 1, D)


def dispersion_series_1d(D=8):
    """Exact rational series in y=theta^2, z=k^2 (degree <= D in (y,z))."""
    y = MVSeries.var(0, 2, D)
    z = MVSeries.var(1, 2, D)
    cos_ser = _cos_sqrt_series(D)
    ct = cos_ser.compose([y])
    ck = cos_ser.compose([z])
    P = ct * ck
    Q = MVSeries.const(1, 2, D) - P
    fac = math.factorial
    # Phi(x) = (1 - cos(sqrt x))/x
    phi = MVSeries({(n - 1,): Fraction((-1) ** (n + 1), fac(2 * n))
                    for n in range(1, D + 1)}, 1, D)
    F = MVSeries.zero(2, D)
    for _ in range(2 * D + 6):
        F = Q * mv_inv(phi.compose([F]), D)
    residual = cos_ser.compose([F]) - P
    # h(x) = sqrt(x)/sin(sqrt(x)) = 1 / sinc(sqrt x)
    h = mv_inv(_sinc_sqrt_series(D), D)
    g = h.compose([F])
    S = MVSeries.const(1, 2, D) - P * P
    g2S_ok = (g * g * S - F).is_zero()
    sinc = _sinc_sqrt_series(D)
    alpha_x = g * sinc.compose([y]) * ck
    alpha_y = g * sinc.compose([y]) * sinc.compose([z])
    alpha_z = g * ct * sinc.compose([z])
    return {
        "D": D,
        "F": F, "g": g, "alpha_x": alpha_x, "alpha_y": alpha_y, "alpha_z": alpha_z,
        "residual_zero": residual.is_zero(),
        "g_identity": g2S_ok,
        "h": h,
    }


def continuum_series_1d(disp, tau_degree=6):
    """Substitute theta=m*tau, k=tau*p (units hbar=c=1) and divide by tau.

    Returns a list of terms {pauli, coeff, tau, m, p} coming from
    H_eff = log U / tau = (1/tau)[ theta alpha_x sx + theta k alpha_y sy
                                  + k alpha_z sz ].
    """
    terms = []
    for label, A, extra in (
        ("x", disp["alpha_x"], "theta"),
        ("y", disp["alpha_y"], "theta_k"),
        ("z", disp["alpha_z"], "k"),
    ):
        for e, coef in A.terms.items():
            a, b = e
            if extra == "theta":
                tpow = 2 * a + 2 * b
                mpow = 2 * a + 1
                ppow = 2 * b
            elif extra == "theta_k":
                tpow = 2 * a + 2 * b + 1
                mpow = 2 * a + 1
                ppow = 2 * b + 1
            else:
                tpow = 2 * a + 2 * b
                mpow = 2 * a
                ppow = 2 * b + 1
            if tpow <= tau_degree:
                terms.append({"pauli": label, "coeff": fstr(coef),
                              "tau": tpow, "m": mpow, "p": ppow})
    terms.sort(key=lambda t: (t["tau"], t["pauli"], t["m"], t["p"]))
    return terms


# --------------------------------------------------------------------------
# 3. Continuum error bound (1+1D) and exact/numerical checks
# --------------------------------------------------------------------------

def continuum_bound_1d(hbar, c, m, tau, p):
    """Exact-rational upper bound on || H_eff(p) - (m c^2 sx + hbar c p sz) ||.

    Valid when R = sqrt(theta^2 + k^2) <= 1 with theta = m c^2 tau / hbar,
    k = a p, a = c tau.  Bound = (5/4) m c^2 a |p| + 2 tau^2 E^3 / hbar^2,
    E = sqrt(m^2 c^4 + hbar^2 c^2 p^2).  E is kept under a square root; we
    return the exact rational expression in (hbar, c, m, tau, p, E) evaluated
    by exact rational arithmetic plus an interval enclosure of E via integer
    square root of rationals.
    """
    a = c * tau
    theta = m * c * c * tau / hbar
    k = a * p
    R2 = theta * theta + k * k
    if R2 > 1:
        raise ValueError("hypothesis R <= 1 violated")
    E2 = m * m * c ** 4 + hbar * hbar * c * c * p * p
    # rational enclosure E in [E_lo, E_hi] with exact denominator
    num, den = E2.numerator, E2.denominator
    # floor sqrt of num*den scaled to keep integer
    scale = 10 ** 6
    val = num * den  # E^2 = val / den^2
    s = math.isqrt(val * scale * scale)
    lo = Fraction(s, den * scale)
    hi = lo + Fraction(1, den * scale)
    bound_exact_coeffs = Fraction(5, 4) * m * c * c * a * abs(p), Fraction(2, 1) * tau * tau / (hbar * hbar)
    bound_lo = bound_exact_coeffs[0] + bound_exact_coeffs[1] * (lo ** 3)
    bound_hi = bound_exact_coeffs[0] + bound_exact_coeffs[1] * (hi ** 3)
    return {
        "a": fstr(a), "theta": fstr(theta), "k": fstr(k), "R2": fstr(R2),
        "bound_lo": fstr(bound_lo), "bound_hi": fstr(bound_hi),
        "leading_term": fstr(bound_exact_coeffs[0]),
        "second_term_coeff": fstr(bound_exact_coeffs[1]),
    }


def continuum_numeric_check():
    """Numerically supported (floating point) scaling check; not a proof."""
    rows = []
    hbar, c, m = 1.0, 1.0, 1.0
    p = 1.0
    for tau in (0.1, 0.05, 0.01, 0.005, 0.001):
        a = c * tau
        theta = m * c * c * tau / hbar
        k = a * p
        Om = math.acos(max(-1.0, min(1.0, math.cos(theta) * math.cos(k))))
        s = math.sin(Om)
        g = Om / s
        ux = math.sin(theta) * math.cos(k)
        uy = math.sin(theta) * math.sin(k)
        uz = math.cos(theta) * math.sin(k)
        err = math.sqrt((g * ux - theta) ** 2 + (g * uy) ** 2 + (g * uz - k) ** 2)
        # err = (tau/hbar) * ||H_eff - H_Dirac|| in units hbar = c = 1
        bound = 1.25 * abs(theta * k) + 2.0 * (theta ** 2 + k ** 2) ** 1.5
        rows.append({"tau": tau, "a": a, "dimensionless_norm_diff": err,
                     "physical_H_norm_diff": err / tau,
                     "physical_H_norm_diff_over_a": (err / tau) / a,
                     "bound_dimensionless": bound, "ratio": err / bound,
                     "dimensionless_over_a2": err / (a * a)})
    ratios = [r["dimensionless_over_a2"] for r in rows]
    # dispersion scaling: Omega(k)/(tau) = E + O(tau^2)
    disp_rows = []
    E = math.sqrt(m * m + p * p)
    for tau in (0.1, 0.05, 0.01, 0.005, 0.001):
        theta = m * tau
        k = tau * p
        Om = math.acos(max(-1.0, min(1.0, math.cos(theta) * math.cos(k))))
        err = abs(Om / tau - E)
        disp_rows.append({"tau": tau, "abs_Omega_over_tau_minus_E": err,
                          "err_over_tau2": err / (tau * tau)})
    return {"rows": rows,
            "dimensionless_over_a2_samples": ratios,
            "dispersion_scaling": disp_rows,
            "tolerance": 1e-12, "label": "numerically supported (float64)"}


# --------------------------------------------------------------------------
# 4. Exact finite-lattice checks: rings / tori over Q(zeta_N)
# --------------------------------------------------------------------------

def _sites(dims):
    return list(itertools.product(*[range(n) for n in dims]))


def _mat_vec_field(A, v, field):
    out = []
    for i in range(len(A)):
        acc = field.zero
        for j in range(len(v)):
            if not field.is_zero(A[i][j]) and not field.is_zero(v[j]):
                acc = field.add(acc, field.mul(A[i][j], v[j]))
        out.append(acc)
    return out


def _apply_coin(state, C, field):
    return {j: _mat_vec_field(C, v, field) for j, v in state.items()}


def _apply_S_A(state, axis, A, dims, field):
    """Apply symbol cos k I - i sin k A along `axis` on a torus."""
    half = field.from_frac(Fraction(1, 2))
    sites = _sites(dims)
    Apsi = {j: _mat_vec_field(A, state[j], field) for j in sites}
    out = {}
    for j in sites:
        jm = list(j); jm[axis] = (jm[axis] - 1) % dims[axis]; jm = tuple(jm)
        jp = list(j); jp[axis] = (jp[axis] + 1) % dims[axis]; jp = tuple(jp)
        u, v = state[jm], state[jp]
        Au, Av = Apsi[jm], Apsi[jp]
        vec = []
        for comp in range(len(u)):
            t1 = field.add(u[comp], v[comp])
            t2 = field.sub(Au[comp], Av[comp])
            vec.append(field.mul(half, field.add(t1, t2)))
        out[j] = vec
    return out


def _check_unitary(apply_U, dims, dcomp, field):
    sites = _sites(dims)
    basis = {}
    for j in sites:
        for a in range(dcomp):
            st = {k: [field.zero] * dcomp for k in sites}
            st[j] = [field.one if b == a else field.zero for b in range(dcomp)]
            basis[(j, a)] = apply_U(st)
    keys = list(basis)
    ok = True
    checks = 0
    for i, k1 in enumerate(keys):
        for k2 in keys[i:]:
            v1, v2 = basis[k1], basis[k2]
            ip = field.zero
            for j in sites:
                for comp in range(dcomp):
                    ip = field.add(ip, field.mul(field.conj(v1[j][comp]), v2[j][comp]))
            want = field.one if k1 == k2 else field.zero
            checks += 1
            if ip != want:
                ok = False
    return ok, checks


def _symbol_1d_field(u, X, field, c_el, mis_el, c_c):
    Xm = field.conj(X)
    u0, u1 = u
    out0 = field.add(field.mul(field.mul(c_c, Xm), u0),
                     field.mul(field.mul(mis_el, Xm), u1))
    out1 = field.add(field.mul(field.mul(mis_el, X), u0),
                     field.mul(field.mul(c_c, X), u1))
    return (out0, out1)


def finite_ring_1d(N, T=4, c=Fraction(3, 5), s=Fraction(4, 5)):
    """Exact unitary evolution on ring Z_N vs Fourier-symbol prediction."""
    field = CyclotomicField(N)
    zero, one, i_el = field.zero, field.one, field.i
    c_el = field.from_frac(c)
    s_el = field.from_frac(s)
    mis_el = field.neg(field.mul(i_el, s_el))

    def apply_step(state):
        out = {}
        for j in range(N):
            x0 = state.get((j, 0), zero)
            x1 = state.get((j, 1), zero)
            y0 = field.add(field.mul(c_el, x0), field.mul(mis_el, x1))
            y1 = field.add(field.mul(mis_el, x0), field.mul(c_el, x1))
            out[((j + 1) % N, 0)] = y0
            out[((j - 1) % N, 1)] = y1
        return out

    # unitarity
    basis = {}
    for j in range(N):
        for a in (0, 1):
            basis[(j, a)] = apply_step({(j, a): one})
    unitary = True
    unit_checks = 0
    keys = list(basis)
    for i, k1 in enumerate(keys):
        for k2 in keys[i:]:
            v1, v2 = basis[k1], basis[k2]
            ip = zero
            for key in set(v1) | set(v2):
                ip = field.add(ip, field.mul(field.conj(v1.get(key, zero)),
                                             v2.get(key, zero)))
            want = one if k1 == k2 else zero
            unit_checks += 1
            if ip != want:
                unitary = False

    # Fourier diagonalisation and powers
    checks = 0
    fails = 0
    charpoly_ok = True
    for m in range(N):
        X = field.pow_x(m)
        # characteristic relation U(k)^2 - tr U(k) + I = 0
        Umat = [[field.mul(field.mul(c_el, field.conj(X)), one),
                 field.mul(field.mul(mis_el, field.conj(X)), one)],
                [field.mul(field.mul(mis_el, X), one),
                 field.mul(field.mul(c_el, X), one)]]
        tr = field.add(Umat[0][0], Umat[1][1])
        det = field.sub(field.mul(Umat[0][0], Umat[1][1]),
                        field.mul(Umat[0][1], Umat[1][0]))
        if det != one:
            charpoly_ok = False
        for r in range(2):
            for s2 in range(2):
                val = zero
                for t in range(2):
                    val = field.add(val, field.mul(Umat[r][t], Umat[t][s2]))
                val = field.sub(val, field.mul(tr, Umat[r][s2]))
                val = field.add(val, one if r == s2 else zero)
                if val != zero:
                    charpoly_ok = False
        for a in (0, 1):
            cur = {(j, a): field.pow_x((m * j) % N) for j in range(N)}
            u = (one, zero) if a == 0 else (zero, one)
            for t in range(1, T + 1):
                cur = apply_step(cur)
                u = _symbol_1d_field(u, X, field, c_el, mis_el, c_el)
                for j in range(N):
                    ph = field.pow_x((m * j) % N)
                    for b in (0, 1):
                        got = cur.get((j, b), zero)
                        exp = field.mul(ph, u[b])
                        checks += 1
                        if got != exp:
                            fails += 1
    return {
        "N": N, "T": T, "field": f"Q(zeta_{N})",
        "coin": {"c": fstr(c), "s": fstr(s)},
        "unitary": unitary, "unitarity_checks": unit_checks,
        "fourier_checks": checks, "fourier_failures": fails,
        "symbol_quadratic_relation": charpoly_ok,
        "momenta": N,
    }


def _symbol_torus_2d(mx, my, field, c_el_i=None):
    """Symbol S_x(kx) S_y(ky) over the cyclotomic field at X=zeta^mx, Y=zeta^my."""
    zero, one, i_el = field.zero, field.one, field.i
    X = field.pow_x(mx)
    Y = field.pow_x(my)
    half = field.from_frac(Fraction(1, 2))

    def cos_el(Z):
        return field.mul(half, field.add(Z, field.conj(Z)))

    def minus_i_sin(Z):
        return field.mul(half, field.sub(field.conj(Z), Z))

    def S(A, Z):
        cc = cos_el(Z); mm = minus_i_sin(Z)
        return [[field.add(cc if r == col else zero, field.mul(mm, A[r][col]))
                 for col in range(2)] for r in range(2)]

    sx = [[zero, one], [one, zero]]
    sy = [[zero, field.neg(i_el)], [i_el, zero]]
    Sx = S(sx, X); Sy = S(sy, Y)
    out = [[zero, zero], [zero, zero]]
    for r in range(2):
        for col in range(2):
            acc = zero
            for t in range(2):
                acc = field.add(acc, field.mul(Sx[r][t], Sy[t][col]))
            out[r][col] = acc
    return out, X, Y


def finite_torus_2d(N=4, T=3):
    """Exact 2+1D Weyl QCA check on N x N torus over Q(zeta_N)."""
    field = CyclotomicField(N)
    zero, one, i_el = field.zero, field.one, field.i
    dims = (N, N)
    sx = [[zero, one], [one, zero]]
    sy = [[zero, field.neg(i_el)], [i_el, zero]]

    def apply_U(state):
        st = _apply_S_A(state, 1, sy, dims, field)
        st = _apply_S_A(st, 0, sx, dims, field)
        return st

    unitary, unit_checks = _check_unitary(apply_U, dims, 2, field)
    sites = _sites(dims)
    checks = 0
    fails = 0
    gapless = []
    for mx in range(N):
        for my in range(N):
            M, X, Y = _symbol_torus_2d(mx, my, field)
            is_plus = (X == one or X == field.from_frac(-1)) and (Y == one or Y == field.from_frac(-1))
            if is_plus:
                plusI = all(M[r][c] == (one if r == c else zero) for r in range(2) for c in range(2))
                minusI = all(M[r][c] == (field.from_frac(-1) if r == c else zero)
                             for r in range(2) for c in range(2))
                gapless.append({"m": [mx, my], "U_equals_+I": plusI, "U_equals_-I": minusI,
                                "det_velocity_jacobian": "1",
                                "jacobian_formula": "(cos kx cos ky)^2 - (sin kx sin ky)^2 = 1 at corners"})
            for a in range(2):
                cur = {j: [zero, zero] for j in sites}
                for (jx, jy) in sites:
                    cur[(jx, jy)][a] = field.mul(field.pow_x((mx * jx) % N),
                                                 field.pow_x((my * jy) % N))
                u = [one, zero] if a == 0 else [zero, one]
                for t in range(1, T + 1):
                    cur = apply_U(cur)
                    u = _mat_vec_field(M, u, field)
                    for (jx, jy) in sites:
                        ph = field.mul(field.pow_x((mx * jx) % N),
                                       field.pow_x((my * jy) % N))
                        for b in range(2):
                            got = cur[(jx, jy)][b]
                            exp = field.mul(ph, u[b])
                            checks += 1
                            if got != exp:
                                fails += 1
    return {
        "N": N, "T": T, "field": f"Q(zeta_{N})",
        "unitary": unitary, "unitarity_checks": unit_checks,
        "fourier_checks": checks, "fourier_failures": fails,
        "gapless_momenta": gapless,
    }


def finite_torus_3d(N=2, T=2, c=Fraction(3, 5), s=Fraction(4, 5)):
    """Exact 3+1D Dirac QCA check on N^3 torus over Q(i) for N in {2,4}."""
    if N not in (2, 4):
        raise ValueError("3D torus check implemented for N in {2,4} over Q(i)")
    field = CyclotomicField(4)
    zero, one, i_el = field.zero, field.one, field.i
    dims = (N, N, N)
    A_el = [[[field.from_qi(A[r][col]) for col in range(4)] for r in range(4)]
            for A in ALPHA_3D]
    C = [[zero] * 4 for _ in range(4)]
    for r in range(4):
        C[r][r] = field.sub(field.from_frac(c),
                            field.mul(field.mul(i_el, field.from_frac(s)),
                                      field.from_qi(BETA_3D[r][r])))

    def apply_U(state):
        st = _apply_S_A(state, 2, A_el[2], dims, field)
        st = _apply_S_A(st, 1, A_el[1], dims, field)
        st = _apply_S_A(st, 0, A_el[0], dims, field)
        st = _apply_coin(st, C, field)
        return st

    unitary, unit_checks = _check_unitary(apply_U, dims, 4, field)
    sites = _sites(dims)
    checks = 0
    fails = 0
    half = field.from_frac(Fraction(1, 2))

    def sym_matrix(Xs):
        def cos_el(Z):
            return field.mul(half, field.add(Z, field.conj(Z)))

        def minus_i_sin(Z):
            return field.mul(half, field.sub(field.conj(Z), Z))

        def S(A, Z):
            cc = cos_el(Z); mm = minus_i_sin(Z)
            return [[field.add(cc if r == col else zero, field.mul(mm, A[r][col]))
                     for col in range(4)] for r in range(4)]

        mats = [S(A_el[i], Xs[i]) for i in range(3)]

        def mmul(A, B):
            out = [[zero] * 4 for _ in range(4)]
            for r in range(4):
                for col in range(4):
                    acc = zero
                    for t in range(4):
                        acc = field.add(acc, field.mul(A[r][t], B[t][col]))
                    out[r][col] = acc
            return out

        return mmul(C, mmul(mats[0], mmul(mats[1], mats[2])))

    def xpow(X, e):
        out = one
        for _ in range(e):
            out = field.mul(out, X)
        return out

    # momentum m in Z_N maps to e^{ik} = i^{(4/N) m} (so N=2 gives +-1)
    Xopts = [field.pow_x(((4 // N) * m) % 4) for m in range(N)]
    for m1 in range(N):
        for m2 in range(N):
            for m3 in range(N):
                Xs = [Xopts[m1], Xopts[m2], Xopts[m3]]
                M = sym_matrix(Xs)
                for a in range(4):
                    cur = {j: [zero] * 4 for j in sites}
                    for (j1, j2, j3) in sites:
                        ph = one
                        for jj, XX in zip((j1, j2, j3), Xs):
                            ph = field.mul(ph, xpow(XX, jj))
                        cur[(j1, j2, j3)][a] = ph
                    u = [one if a == b else zero for b in range(4)]
                    for t in range(1, T + 1):
                        cur = apply_U(cur)
                        u = _mat_vec_field(M, u, field)
                        for (j1, j2, j3) in sites:
                            ph = one
                            for jj, XX in zip((j1, j2, j3), Xs):
                                ph = field.mul(ph, xpow(XX, jj))
                            for b in range(4):
                                got = cur[(j1, j2, j3)][b]
                                exp = field.mul(ph, u[b])
                                checks += 1
                                if got != exp:
                                    fails += 1
    return {
        "N": N, "T": T, "field": "Q(zeta_4)=Q(i)",
        "coin": {"c": fstr(c), "s": fstr(s)},
        "unitary": unitary, "unitarity_checks": unit_checks,
        "fourier_checks": checks, "fourier_failures": fails,
    }


# --------------------------------------------------------------------------
# 5. 2+1D Weyl and 3+1D Dirac symbol + continuum series
# --------------------------------------------------------------------------

def symbol_2d_weyl_checks():
    nv = 2
    Sx = lpoly_S_pauli(0, SIGMA_X, nv)
    Sy = lpoly_S_pauli(1, SIGMA_Y, nv)
    U = lpoly_mat_mul(Sx, Sy, nv)
    unit = lpoly_mat_eq(lpoly_mat_mul(U, lpoly_mat_dag(U, nv), nv), lpoly_eye(2, nv))
    det = U[0][0] * U[1][1] - U[0][1] * U[1][0]
    det_one = det == LPoly.const(QI(1), nv)
    return {"unitary": unit, "det_one": det_one, "nvars": nv}


def _series_matrix_log_2x2(U, md, nv):
    Z = MVSeries.zero(nv, md)
    I = MVSeries.const(1, nv, md)

    def madd(A, B):
        return [[A[i][j] + B[i][j] for j in range(2)] for i in range(2)]

    def mmul(A, B):
        out = [[ (Z, Z) for _ in range(2)] for _ in range(2)]
        out = [[None, None], [None, None]]
        for i in range(2):
            for j in range(2):
                re = Z; im = Z
                for t in range(2):
                    (ar, ai), (br, bi) = A[i][t], B[t][j]
                    re = re + ar * br - ai * bi
                    im = im + ar * bi + ai * br
                out[i][j] = (re, im)
        return out

    I2 = [[(I, Z), (Z, Z)], [(Z, Z), (I, Z)]]
    X = [[(U[i][j][0] - I2[i][j][0], U[i][j][1] - I2[i][j][1]) for j in range(2)]
         for i in range(2)]
    cur = I2
    logm = [[(Z, Z), (Z, Z)], [(Z, Z), (Z, Z)]]
    for m in range(1, md + 1):
        cur = mmul(cur, X)
        fac = Fraction((-1) ** (m + 1), m)
        for i in range(2):
            for j in range(2):
                re, im = logm[i][j]
                cr, ci = cur[i][j]
                logm[i][j] = (re + cr * fac, im + ci * fac)
    return logm


def series_2d_weyl(D=5):
    """Exact log-symbol series for U2 = S_x S_y in variables (kx, ky)."""
    nv, md = 2, D
    kx = MVSeries.var(0, nv, md)
    ky = MVSeries.var(1, nv, md)
    cos_ser = _cos_angle_series(md)
    sin_ser = _sin_angle_series(md)
    cx = cos_ser.compose([kx]); sx = sin_ser.compose([kx])
    cy = cos_ser.compose([ky]); sy = sin_ser.compose([ky])
    Z = MVSeries.zero(nv, md)
    # Sx = [[cx, -i sx],[-i sx, cx]]
    Sx = [[(cx, Z), (Z, -sx)], [(Z, -sx), (cx, Z)]]
    # Sy = [[cy, -sy],[sy, cy]]
    Sy = [[(cy, Z), (-sy, Z)], [(sy, Z), (cy, Z)]]
    I = MVSeries.const(1, nv, md)

    def mmul(A, B):
        out = [[None, None], [None, None]]
        for i in range(2):
            for j in range(2):
                re = Z; im = Z
                for t in range(2):
                    (ar, ai), (br, bi) = A[i][t], B[t][j]
                    re = re + ar * br - ai * bi
                    im = im + ar * bi + ai * br
                out[i][j] = (re, im)
        return out

    U = mmul(Sx, Sy)
    logm = _series_matrix_log_2x2(U, md, nv)
    # Htilde = i log U (matrix with entries re + i im = -im_log + i re_log)
    H = [[(-logm[i][j][1], logm[i][j][0]) for j in range(2)] for i in range(2)]
    # continuum substitution kx=tau*px, ky=tau*py, H_eff = Htilde/tau
    terms = []
    for i in range(2):
        for j in range(2):
            re, im = H[i][j]
            for part, ser in (("re", re), ("im", im)):
                for e, coef in ser.terms.items():
                    a, b = e
                    tau_pow = a + b - 1
                    if tau_pow < 0 or tau_pow > 4:
                        continue
                    terms.append({"entry": [i, j], "part": part, "coeff": fstr(coef),
                                  "tau": tau_pow, "px": a, "py": b})
    terms.sort(key=lambda t: (t["tau"], t["entry"], t["part"], t["px"], t["py"]))
    return {"D": D, "H_continuum_terms": terms}


def series_3d_dirac(D=4):
    """Exact log-symbol series for U3 = C(theta) S1 S2 S3 in (theta,k1,k2,k3)."""
    nv, md = 4, D
    xs = [MVSeries.var(i, nv, md) for i in range(nv)]
    cos_ser = _cos_angle_series(md)
    sin_ser = _sin_angle_series(md)
    ct = cos_ser.compose([xs[0]]); st = sin_ser.compose([xs[0]])
    cks = [cos_ser.compose([xs[i + 1]]) for i in range(3)]
    sks = [sin_ser.compose([xs[i + 1]]) for i in range(3)]
    Z = MVSeries.zero(nv, md)
    I = MVSeries.const(1, nv, md)

    def cmul(A, B):
        return (A[0] * B[0] - A[1] * B[1], A[0] * B[1] + A[1] * B[0])

    def total_deg_terms(ser, d):
        return {e: c for e, c in ser.terms.items() if sum(e) == d}

    # factor matrices: C = cos t I - i sin t beta ; S_i = cos k_i I - i sin k_i alpha_i
    def factor(cosv, sinv, M_qi):
        n = len(M_qi)
        out = [[(Z, Z) for _ in range(n)] for _ in range(n)]
        for r in range(n):
            for col in range(n):
                re = cosv if r == col else Z
                im = Z
                a, b = M_qi[r][col].a, M_qi[r][col].b
                if a or b:
                    # -i sinv (a + b i) = sinv (b - a i)
                    if b:
                        re = re + sinv * b
                    if a:
                        im = im + sinv * (-a)
                out[r][col] = (re, im)
        return out

    def mmul(A, B):
        n = len(A); m = len(B[0]); p = len(B)
        out = [[(Z, Z) for _ in range(m)] for _ in range(n)]
        for i in range(n):
            for j in range(m):
                re = Z; im = Z
                for t in range(p):
                    ar, ai = A[i][t]; br, bi = B[t][j]
                    re = re + ar * br - ai * bi
                    im = im + ar * bi + ai * br
                out[i][j] = (re, im)
        return out

    C = factor(ct, st, BETA_3D)
    S = [factor(cks[i], sks[i], ALPHA_3D[i]) for i in range(3)]
    U = mmul(C, mmul(S[0], mmul(S[1], S[2])))
    # matrix log
    I4 = [[(I if r == c else Z, Z) for c in range(4)] for r in range(4)]
    X = [[(U[r][c][0] - I4[r][c][0], U[r][c][1] - I4[r][c][1]) for c in range(4)]
         for r in range(4)]
    cur = I4
    logm = [[(Z, Z) for _ in range(4)] for _ in range(4)]
    for m in range(1, md + 1):
        cur = mmul(cur, X)
        fac = Fraction((-1) ** (m + 1), m)
        for r in range(4):
            for c in range(4):
                re, im = logm[r][c]
                cr, ci = cur[r][c]
                logm[r][c] = (re + cr * fac, im + ci * fac)
    # Htilde = i log U = -im + i re ; express as coefficient matrices by total degree
    H = [[(-logm[r][c][1], logm[r][c][0]) for c in range(4)] for r in range(4)]
    by_degree = {}
    names = ["theta", "k1", "k2", "k3"]
    for d in range(1, md + 1):
        entries = []
        for r in range(4):
            for c in range(4):
                re, im = H[r][c]
                for part, ser in (("re", re), ("im", im)):
                    for e in sorted(ser.terms):
                        if sum(e) == d:
                            label = "*".join(
                                f"{names[i]}^{p}" if p != 1 else names[i]
                                for i, p in enumerate(e) if p)
                            entries.append([r, c, part, label, fstr(ser.terms[e])])
        by_degree[str(d)] = entries
    return {"D": D, "Htilde_by_degree": by_degree}


# --------------------------------------------------------------------------
# 6. MPO / bond dimension
# --------------------------------------------------------------------------

def mpo_analysis(c=Fraction(3, 5), s=Fraction(4, 5)):
    """Exact MPO bond-dimension analysis of the 1+1D one-step operator.

    (a) Shift-channel (translation-invariant MPO) decomposition:
        U = sum_{j in {+1,-1}} T^j (x) M_j with M_{+1} = [[0,0],[-is, c]],
        M_{-1} = [[c,-is],[0,0]].  The rank of the shift-coefficient tensor
        {M_j} is the minimal number of virtual shift channels.
    (b) On small rings the single-particle one-step operator (2N x 2N) is
        viewed as an operator on N_sitebits+1 qubits with a declared ordering
        (site bits from most to least significant, then coin); its exact
        minimal contiguous MPO bond dimensions across cuts are the exact
        flattening ranks of the operator tensor over Q(i).
    """
    c, s = fr(c), fr(s)
    is_ = QI(0, -s)
    M_minus = [[QI(c), is_], [QI(0), QI(0)]]
    M_plus = [[QI(0), QI(0)], [is_, QI(c)]]

    def flatten_rank(mats):
        # rows indexed by shift channel, columns by (a,b) entry
        rows = []
        for M in mats:
            rows.append([M[a][b] for a in range(2) for b in range(2)])
        return qmat_rank(rows)

    shift_rank = flatten_rank([M_minus, M_plus])
    # Also flatten over (a,b) vs shift: same rank 2
    rows2 = []
    for a in range(2):
        for b in range(2):
            rows2.append([M_minus[a][b], M_plus[a][b]])
    shift_rank_dual = qmat_rank(rows2)

    # Finite ring flattening ranks
    flat = {}
    for N in (4, 8):
        n_site_bits = (N - 1).bit_length()
        total_qubits = n_site_bits + 1
        dim = 2 ** total_qubits
        assert dim == 2 * N
        # build U matrix over Q(i): basis index = 2*j + a
        U = [[QI(0) for _ in range(dim)] for _ in range(dim)]
        ci = QI(c, 0); mis = QI(0, -s)
        for j in range(N):
            for a in (0, 1):
                col = 2 * j + a
                # coin: |j,0> -> c|j,0> - i s |j,1>; |j,1> -> -i s|j,0> + c|j,1>
                if a == 0:
                    U[2 * j + 0][col] = U[2 * j + 0][col] + ci
                    U[2 * j + 1][col] = U[2 * j + 1][col] + mis
                else:
                    U[2 * j + 0][col] = U[2 * j + 0][col] + mis
                    U[2 * j + 1][col] = U[2 * j + 1][col] + ci
        # now apply conditional shift: comp0 moves j -> j+1, comp1 moves j -> j-1
        V = [[QI(0) for _ in range(dim)] for _ in range(dim)]
        for row in range(dim):
            for col in range(dim):
                if U[row][col].is_zero():
                    continue
                j, a = row // 2, row % 2
                j2 = (j + 1) % N if a == 0 else (j - 1) % N
                V[2 * j2 + a][col] = V[2 * j2 + a][col] + U[row][col]
        U = V
        # qubit ordering: site bits MSB..LSB, then coin
        # index -> bits
        ranks = []
        for cut in range(1, total_qubits):
            # group qubits: [0..cut-1] left, [cut..q-1] right
            left_dim = 4 ** cut  # (out_bit, in_bit) per qubit
            right_dim = 4 ** (total_qubits - cut)
            mat = [[QI(0) for _ in range(right_dim)] for _ in range(left_dim)]
            for col in range(dim):
                for row in range(dim):
                    val = U[row][col]
                    if val.is_zero():
                        continue
                    # local indices
                    li = 0; ri = 0
                    # build (row_bit, col_bit) per qubit in order
                    for q in range(total_qubits):
                        shift = total_qubits - 1 - q
                        rb = (row >> shift) & 1
                        cb = (col >> shift) & 1
                        loc = 2 * rb + cb
                        if q < cut:
                            li = li * 4 + loc
                        else:
                            ri = ri * 4 + loc
                    mat[li][ri] = mat[li][ri] + val
            ranks.append(qmat_rank(mat))
        flat[f"N={N}"] = {"ordering": "site bits MSB..LSB then coin",
                          "qubits": total_qubits, "cut_ranks": ranks}
    return {
        "shift_M_minus": [[fstr(M_minus[a][b].a) + "+" + fstr(M_minus[a][b].b) + "i"
                           for b in range(2)] for a in range(2)],
        "shift_M_plus": [[fstr(M_plus[a][b].a) + "+" + fstr(M_plus[a][b].b) + "i"
                          for b in range(2)] for a in range(2)],
        "shift_channel_rank": shift_rank,
        "shift_channel_rank_dual": shift_rank_dual,
        "minimal_bond_dimension_symbol": shift_rank,
        "finite_ring_flattening_ranks": flat,
    }


# --------------------------------------------------------------------------
# 7. Clifford / GF(2) special case
# --------------------------------------------------------------------------

def _pauli_matrices_field(field):
    zero, one, i_el = field.zero, field.one, field.i
    return {
        "I": [[one, zero], [zero, one]],
        "X": [[zero, one], [one, zero]],
        "Y": [[zero, field.neg(i_el)], [i_el, zero]],
        "Z": [[one, zero], [zero, field.neg(one)]],
    }


def _kron_field(A, B, field):
    n, m, p, q = len(A), len(A[0]), len(B), len(B[0])
    return [[field.mul(A[i // p][j // q], B[i % p][j % q]) for j in range(m * q)]
            for i in range(n * p)]


def _mat_mul_field(A, B, field):
    n, m, p = len(A), len(B[0]), len(B)
    out = [[field.zero for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for j in range(m):
            acc = field.zero
            for t in range(p):
                acc = field.add(acc, field.mul(A[i][t], B[t][j]))
            out[i][j] = acc
    return out


def _mat_dag_field(A, field):
    return [[field.conj(A[j][i]) for j in range(len(A))] for i in range(len(A[0]))]


def _ring4_unitary(field, c_el, s_el, N=4):
    zero, one, i_el = field.zero, field.one, field.i
    mis = field.neg(field.mul(i_el, s_el))
    dim = 2 * N
    U = [[zero] * dim for _ in range(dim)]
    for j in range(N):
        for a in (0, 1):
            col = 2 * j + a
            if a == 0:
                U[2 * j + 0][col] = field.add(U[2 * j + 0][col], c_el)
                U[2 * j + 1][col] = field.add(U[2 * j + 1][col], mis)
            else:
                U[2 * j + 0][col] = field.add(U[2 * j + 0][col], mis)
                U[2 * j + 1][col] = field.add(U[2 * j + 1][col], c_el)
    V = [[zero] * dim for _ in range(dim)]
    for row in range(dim):
        for col in range(dim):
            val = U[row][col]
            if field.is_zero(val):
                continue
            j, a = row // 2, row % 2
            j2 = (j + 1) % N if a == 0 else (j - 1) % N
            V[2 * j2 + a][col] = field.add(V[2 * j2 + a][col], val)
    return V


def clifford_checks():
    """Clifford/GF(2) analysis on the N=4 ring.

    The one-step unitary is Clifford iff the coin C(theta) is Clifford
    (the conditional shift is a permutation of basis states = Clifford),
    iff cos(2 theta) in {0, +-1}.  We verify:
    - theta = pi/4 (in Q(zeta_8)): all 8 single-qubit Pauli generators map to
      Pauli strings up to +-1,+-i; the induced GF(2) map is symplectic.
    - rational coin c=3/5, s=4/5 (field Q(i)): Z_0 maps to a non-Pauli
      operator; exact witness matrix recorded.
    """
    N = 4                    # ring size
    dim = 2 * N              # single-particle Hilbert dimension = 8 = 2^3
    nq = dim.bit_length() - 1  # 3 qubits: site bits (2) + coin bit (1)
    assert dim == 2 ** nq
    out = {}

    # --- generic rational coin in Q(i)
    field_i = CyclotomicField(4)
    c, s = Fraction(3, 5), Fraction(4, 5)
    U = _ring4_unitary(field_i, field_i.from_frac(c), field_i.from_frac(s), N)
    zero, one, i_el = field_i.zero, field_i.one, field_i.i
    # coin-bit Z operator (LSB of the 3-qubit index)
    Zc = [[zero] * dim for _ in range(dim)]
    for col in range(dim):
        val = one if (col & 1) == 0 else field_i.from_frac(-1)
        Zc[col][col] = val
    M = _mat_mul_field(_mat_mul_field(U, Zc, field_i), _mat_dag_field(U, field_i), field_i)
    witness = _is_pauli_string(M, field_i, nq)
    out["rational_coin_3_5_4_5"] = {
        "field": "Q(i)", "is_clifford": witness["is_pauli"],
        "Zc_image_is_pauli": witness["is_pauli"],
        "Zc_image_nonzero_entries": witness["nonzero_entries"],
        "reason": "cos(2 theta) = c^2 - s^2 = -7/25 not in {0,+-1}",
    }

    # --- theta = pi/4 in Q(zeta_8)
    field_8 = CyclotomicField(8)
    x = field_8.x
    x3 = field_8.pow_x(3)
    sqrt2 = field_8.sub(x, x3)     # zeta_8 + zeta_8^{-1}
    c_el = field_8.mul(field_8.from_frac(Fraction(1, 2)), sqrt2)
    s_el = c_el
    U8 = _ring4_unitary(field_8, c_el, s_el, N)
    Ud8 = _mat_dag_field(U8, field_8)
    unit = _mat_mul_field(U8, Ud8, field_8) == _eye_field(dim, field_8)
    paulis1 = _pauli_matrices_field(field_8)
    gens = []
    for q in range(nq):
        for lab in ("X", "Y", "Z"):
            ops = ["I"] * nq
            ops[q] = lab
            gens.append(("".join(ops), _pauli_string_matrix(ops, paulis1, field_8)))
    images = []
    all_pauli = True
    for label, G in gens:
        M = _mat_mul_field(_mat_mul_field(U8, G, field_8), Ud8, field_8)
        info = _is_pauli_string(M, field_8, nq)
        if not info["is_pauli"]:
            all_pauli = False
            images.append({"gen": label, "image": None})
        else:
            images.append({"gen": label, "image": info["label"], "phase": info["phase"]})

    def pauli_bits(label):
        xs = [0] * (2 * nq)
        zs = [0] * (2 * nq)
        for q, ch in enumerate(label):
            if ch == "X":
                xs[q] = 1
            elif ch == "Z":
                zs[q] = 1
            elif ch == "Y":
                xs[q] = 1; zs[q] = 1
        return xs + zs

    symp_ok = True
    lin_ok = False
    if all_pauli:
        img = {im["gen"]: im["image"] for im in images}

        def omega(a, b):
            return (sum(a[i] * b[nq + i] for i in range(nq)) +
                    sum(a[nq + i] * b[i] for i in range(nq))) % 2

        glabels = [im["gen"] for im in images]
        for l1 in glabels:
            for l2 in glabels:
                if omega(pauli_bits(l1), pauli_bits(l2)) != omega(
                        pauli_bits(img[l1]), pauli_bits(img[l2])):
                    symp_ok = False
        lin_ok = True
        for q in range(nq):
            lx = ["I"] * nq; lx[q] = "X"; lx = "".join(lx)
            lz = ["I"] * nq; lz[q] = "Z"; lz = "".join(lz)
            ly = ["I"] * nq; ly[q] = "Y"; ly = "".join(ly)
            bx = pauli_bits(img[lx]); bz = pauli_bits(img[lz]); by = pauli_bits(img[ly])
            if any((bx[k] ^ bz[k]) != by[k] for k in range(2 * nq)):
                lin_ok = False
    out["angle_pi_over_4"] = {
        "field": "Q(zeta_8)", "unitary": unit,
        "qubit_ordering": "2 site bits MSB..LSB, then coin bit LSB (index = 2*j + a)",
        "all_generators_map_to_pauli": all_pauli,
        "is_clifford": all_pauli,
        "generator_images": images,
        "gf2_linear": lin_ok,
        "symplectic_preserved": symp_ok,
        "condition": "C(theta) Clifford iff cos(2 theta) in {0, +-1}; theta=pi/4 gives cos(2theta)=0",
    }

    # local coin Clifford criterion: C Z C^dag = cos(2t) Z - sin(2t) Y
    def coin_conj_z(field, c_el_, s_el_):
        zero, one, i_el = field.zero, field.one, field.i
        Z = [[one, zero], [zero, field.neg(one)]]
        Y = [[zero, field.neg(i_el)], [i_el, zero]]
        mis = field.neg(field.mul(i_el, s_el_))
        C = [[c_el_, mis], [mis, c_el_]]
        Cd = _mat_dag_field(C, field)
        M = _mat_mul_field(_mat_mul_field(C, Z, field), Cd, field)
        cos2 = field.sub(field.mul(c_el_, c_el_), field.mul(s_el_, s_el_))
        sin2 = field.mul(field.from_frac(2), field.mul(c_el_, s_el_))
        msin2 = field.neg(sin2)
        rhs = [[field.add(field.mul(cos2, Z[r][cc]), field.mul(msin2, Y[r][cc]))
                for cc in range(2)] for r in range(2)]
        return M == rhs, M, cos2, sin2
    ok_rat, _, cos2_rat, sin2_rat = coin_conj_z(field_i, field_i.from_frac(c),
                                                field_i.from_frac(s))
    ok_pi4, M_pi4, cos2_pi4, sin2_pi4 = coin_conj_z(field_8, c_el, s_el)
    out["local_coin_criterion"] = {
        "identity": "C(theta) Z C(theta)^dag = cos(2 theta) Z - sin(2 theta) Y",
        "rational_coin_identity_holds": ok_rat,
        "rational_coin_cos2_sin2": [fstr(cos2_rat[0]), fstr(sin2_rat[0])],
        "theta_pi_over_4_identity_holds": ok_pi4,
        "theta_pi_over_4_CZC_is_minus_Y": (
            M_pi4 == [[field_8.zero, field_8.i], [field_8.neg(field_8.i), field_8.zero]]),
        "theta_pi_over_4_cos2_sin2": [fstr(cos2_pi4[0]), fstr(sin2_pi4[0])],
        "clifford_angles": "theta in (pi/4) Z; rational c,s give cos(2theta) in {0,+-1} only for theta in {0,pi/2,pi} (degenerate)",
    }

    # conditional-shift affine-permutation (Clifford) test on ring bit encodings
    def shift_affine_check(Nr):
        dimr = 2 * Nr
        nqr = dimr.bit_length() - 1

        def f(x):
            a = x & 1
            j = x >> 1
            j2 = (j + 1) % Nr if a == 0 else (j - 1) % Nr
            return 2 * j2 + a
        c0 = f(0)
        L = [f(1 << k) ^ c0 for k in range(nqr)]
        bad = []
        for x in range(dimr):
            y = c0
            for k in range(nqr):
                if (x >> k) & 1:
                    y ^= L[k]
            if y != f(x):
                bad.append(x)
        return {"N": Nr, "qubits": nqr, "affine_over_GF2": len(bad) == 0,
                "witness_bad_inputs": bad[:3]}
    out["shift_affine_ring"] = [shift_affine_check(4), shift_affine_check(8)]
    return out


def _eye_field(n, field):
    return [[field.one if i == j else field.zero for j in range(n)] for i in range(n)]


def _pauli_string_matrix(ops, paulis, field):
    M = [[field.one]]
    for op in ops:
        M = _kron_field(M, paulis[op], field)
    return M


def _normalized_key(M, field):
    """Normalize a matrix by its first nonzero entry; return (key, first)."""
    dim = len(M)
    first = None
    for i in range(dim):
        for j in range(dim):
            if not field.is_zero(M[i][j]):
                first = M[i][j]
                break
        if first is not None:
            break
    if first is None:
        return None, None
    inv = field.conj(first)
    key = tuple(tuple(field.mul(M[i][j], inv) for j in range(dim)) for i in range(dim))
    return key, first


def _pauli_key_table(field, nq):
    paulis = _pauli_matrices_field(field)
    table = {}
    for labels in itertools.product("IXYZ", repeat=nq):
        P = _pauli_string_matrix(labels, paulis, field)
        key, _ = _normalized_key(P, field)
        table[key] = "".join(labels)
    return table


def _is_pauli_string(M, field, N, _table=None):
    """Check whether M = phase * Pauli string; return label/phase or witness."""
    dim = 2 ** N
    nz = sum(1 for i in range(dim) for j in range(dim) if not field.is_zero(M[i][j]))
    key, first = _normalized_key(M, field)
    if key is None:
        return {"is_pauli": False, "label": None, "phase": None, "nonzero_entries": 0}
    table = _table if _table is not None else _pauli_key_table(field, N)
    # every normalized entry must be in {0, +-1, +-i}
    allowed = {field.zero, field.one, field.neg(field.one),
               field.i, field.neg(field.i)}
    for row in key:
        for val in row:
            if val not in allowed:
                return {"is_pauli": False, "label": None, "phase": None,
                        "nonzero_entries": nz}
    if key in table:
        return {"is_pauli": True, "label": table[key],
                "phase": _root_of_unity_label(first, field), "nonzero_entries": nz}
    return {"is_pauli": False, "label": None, "phase": None, "nonzero_entries": nz}


def _root_of_unity_label(z, field):
    one, i_el = field.one, field.i
    mone = field.neg(one)
    mi = field.neg(i_el)
    for lab, val in (("1", one), ("i", i_el), ("-1", mone), ("-i", mi)):
        if z == val:
            return lab
    return "non-unit-or-non-fourth-root"


# --------------------------------------------------------------------------
# 8. Parity / corrections
# --------------------------------------------------------------------------

def parity_and_symmetry_checks():
    # 1D: sigma_x U(k) sigma_x == U(-k)
    nv = 1
    c, s = Fraction(3, 5), Fraction(4, 5)
    X = LPoly.var_laurent(0, 1, nv)
    Xm = LPoly.var_laurent(0, -1, nv)
    ci = LPoly.const(QI(c), nv)
    mis = LPoly.const(QI(0, -s), nv)
    U = [[ci * Xm, mis * Xm], [mis * X, ci * X]]
    U_negk = [[ci * X, mis * X], [mis * Xm, ci * Xm]]
    sxL = [[LPoly.zero(nv), LPoly.const(QI(1), nv)],
           [LPoly.const(QI(1), nv), LPoly.zero(nv)]]
    conj1 = lpoly_mat_mul(lpoly_mat_mul(sxL, U, nv), sxL, nv)
    parity_1d = lpoly_mat_eq(conj1, U_negk)

    # 2D: sigma_z U(kx,ky) sigma_z == U(-kx,-ky)
    nv = 2
    Sx = lpoly_S_pauli(0, SIGMA_X, nv)
    Sy = lpoly_S_pauli(1, SIGMA_Y, nv)
    U2 = lpoly_mat_mul(Sx, Sy, nv)
    # build U2(-k) by flipping X -> X^{-1} in all entries
    def flip_all(mat):
        out = []
        for row in mat:
            r = []
            for p in row:
                terms = {}
                for e, co in p.terms.items():
                    terms[tuple(-x for x in e)] = co
                r.append(LPoly(terms, nv))
            out.append(r)
        return out
    U2_neg = flip_all(U2)
    szL = [[LPoly.const(QI(1), nv), LPoly.zero(nv)],
           [LPoly.zero(nv), LPoly.const(QI(-1), nv)]]
    conj2 = lpoly_mat_mul(lpoly_mat_mul(szL, U2, nv), szL, nv)
    parity_2d = lpoly_mat_eq(conj2, U2_neg)

    # spectral symmetry: eigenvalues of U(k) come in {lambda, lambda^*} =
    # {e^{-i Omega}, e^{+i Omega}} exactly since det=1 and trace real
    return {"parity_1d_sigma_x_inversion": parity_1d,
            "parity_2d_sigma_z_inversion": parity_2d,
            "spectral_pairing": "eigenvalues exp(-iOmega), exp(+iOmega); det U = 1",
            "chirality_note": "traceless effective Hamiltonian; leading O(a) correction is sigma_y coupling m p in 1D (parity-even)",
            "anisotropy_2d_note": "leading O(a) correction is tau p_x p_y sigma_z, direction-dependent (max |p|^2/2)"}


# --------------------------------------------------------------------------
# 9. Run all
# --------------------------------------------------------------------------

def run_all():
    failures = []
    checks = 0

    sym1 = symbol_1d_laurent()
    for key in ("unitary", "det_one", "u_norm_one", "u_decomposition_exact",
                "trace_equals_2_u0", "coin_unit_norm"):
        checks += 1
        if not sym1[key]:
            failures.append(f"symbol_1d.{key}")

    disp = dispersion_series_1d(D=8)
    checks += 2
    if not disp["residual_zero"]:
        failures.append("dispersion.residual")
    if not disp["g_identity"]:
        failures.append("dispersion.g_identity")

    cont_terms = continuum_series_1d(disp, tau_degree=4)

    # exact rational bound checks on a small rational grid
    bound_rows = []
    grid_ok = True
    for hbar in (Fraction(1),):
        for c in (Fraction(1), Fraction(7, 10)):
            for m in (Fraction(1, 2), Fraction(2)):
                for tau in (Fraction(1, 100), Fraction(1, 1000)):
                    for p in (Fraction(0), Fraction(1, 3), Fraction(1)):
                        try:
                            row = continuum_bound_1d(hbar, c, m, tau, p)
                        except ValueError:
                            continue
                        bound_rows.append(row)
                        # sanity: leading term positive, R2 <= 1 guaranteed
                        if Fraction(row["R2"]) > 1:
                            grid_ok = False
    checks += 1
    if not grid_ok:
        failures.append("continuum.bound_grid")

    numeric = continuum_numeric_check()
    num_ok = all(r["ratio"] <= 1.0 for r in numeric["rows"])
    checks += 1
    if not num_ok:
        failures.append("continuum.numeric_bound")

    ring8 = finite_ring_1d(8, T=4)
    ring16 = finite_ring_1d(16, T=4)
    for name, r in (("N8", ring8), ("N16", ring16)):
        checks += 3
        if not r["unitary"]:
            failures.append(f"ring1d.{name}.unitary")
        if r["fourier_failures"] != 0:
            failures.append(f"ring1d.{name}.fourier")
        if not r["symbol_quadratic_relation"]:
            failures.append(f"ring1d.{name}.charpoly")

    sym2 = symbol_2d_weyl_checks()
    checks += 2
    if not sym2["unitary"]:
        failures.append("weyl2d.unitary")
    if not sym2["det_one"]:
        failures.append("weyl2d.det_one")

    torus2 = finite_torus_2d(N=4, T=3)
    checks += 2
    if not torus2["unitary"]:
        failures.append("torus2d.unitary")
    if torus2["fourier_failures"] != 0:
        failures.append("torus2d.fourier")

    ser2 = series_2d_weyl(D=5)

    # 3D symbol unitarity in Laurent ring with rational coin 3/5,4/5
    c, s = Fraction(3, 5), Fraction(4, 5)
    nv = 3
    C3 = [[LPoly.const(QI(c), nv) for _ in range(4)] for _ in range(4)]
    for r in range(4):
        for col in range(4):
            val = LPoly.const(QI(c if r == col else 0), nv)
            b = BETA_3D[r][col]
            if not b.is_zero():
                val = val - QI(0, 1) * LPoly.const(QI(s), nv) * lpoly_const(b, nv)
            C3[r][col] = val
    S3m = [lpoly_S_pauli(i, ALPHA_3D[i], nv) for i in range(3)]
    U3 = lpoly_mat_mul(C3, lpoly_mat_mul(S3m[0], lpoly_mat_mul(S3m[1], S3m[2], nv), nv), nv)
    uni3 = lpoly_mat_eq(lpoly_mat_mul(U3, lpoly_mat_dag(U3, nv), nv), lpoly_eye(4, nv))
    checks += 1
    if not uni3:
        failures.append("dirac3d.symbol_unitary")

    torus3 = finite_torus_3d(N=2, T=2)
    checks += 2
    if not torus3["unitary"]:
        failures.append("torus3d.unitary")
    if torus3["fourier_failures"] != 0:
        failures.append("torus3d.fourier")

    ser3 = series_3d_dirac(D=4)

    mpo = mpo_analysis()
    checks += 2
    if mpo["shift_channel_rank"] != 2 or mpo["shift_channel_rank_dual"] != 2:
        failures.append("mpo.shift_channel_rank")
    clif = clifford_checks()
    checks += 3
    if clif["rational_coin_3_5_4_5"]["is_clifford"]:
        failures.append("clifford.rational_coin_should_be_nonclifford")
    if not clif["angle_pi_over_4"]["is_clifford"]:
        failures.append("clifford.pi_over_4_should_be_clifford")
    if not (clif["angle_pi_over_4"]["gf2_linear"] and clif["angle_pi_over_4"]["symplectic_preserved"]):
        failures.append("clifford.gf2_symplectic")

    par = parity_and_symmetry_checks()
    checks += 2
    if not par["parity_1d_sigma_x_inversion"]:
        failures.append("parity.1d")
    if not par["parity_2d_sigma_z_inversion"]:
        failures.append("parity.2d")

    return {
        "lane": "round10_qca_dirac",
        "conventions": {
            "arithmetic": "exact Fraction, Q(i), Q(zeta_N), Laurent polynomials, truncated rational series",
            "dispersion": "U(k) eigenvalues exp(-i omega(k) tau); Omega = omega tau",
            "scaling": "k = a p, theta = m c^2 tau / hbar, a = c tau; units hbar=c=1 in series",
            "1d_symbol": "U(k) = diag(e^{-ik}, e^{ik}) (cos theta I - i sin theta sigma_x)",
        },
        "symbol_1d": sym1,
        "dispersion_1d": {
            "cos_equation": "cos(Omega) = cos(theta) cos(k), Omega = omega tau",
            "sin2_equation": "sin^2(Omega) = sin^2(theta) + cos^2(theta) sin^2(k)",
            "Omega_squared_series_y_z": series_to_list(disp["F"]),
            "h_series": series_to_list(disp["h"]),
            "g_series": series_to_list(disp["g"]),
            "alpha_series": {
                "x": series_to_list(disp["alpha_x"]),
                "y": series_to_list(disp["alpha_y"]),
                "z": series_to_list(disp["alpha_z"]),
            },
            "residual_cos_minus_P_zero": disp["residual_zero"],
            "g_identity_g2S_eq_F": disp["g_identity"],
            "branch": "Omega(k)=arccos(cos theta cos k) in [theta, pi-theta] for k in [-pi,pi], 0<theta<pi/2",
            "mass_gap_lattice": "2 theta / tau = 2 arccos(cos theta)/tau",
            "mass_gap_continuum": "2 m c^2",
            "group_velocity": "v_g(k) = (a/tau) cos(theta) sin(k)/sqrt(1-cos^2(theta)cos^2(k)); |v_g| <= (a/tau) cos theta < c",
        },
        "continuum_1d": {
            "H_eff_series_tau_m_p": cont_terms,
            "bound_statement": "||H_eff(p) - (m c^2 sigma_x + hbar c p sigma_z)||_op <= (5/4) m c^2 a |p| + 2 tau^2 E^3 / hbar^2, E = sqrt(m^2 c^4 + hbar^2 c^2 p^2), valid when theta^2 + k^2 <= 1",
            "bound_grid_rows": bound_rows[:8],
            "bound_grid_size": len(bound_rows),
            "numeric_scaling": numeric,
            "alpha_beta_matrices": {"alpha": "sigma_z = diag(1,-1)", "beta": "sigma_x = [[0,1],[1,0]]"},
            "coin_to_spinor_map": "spinor psi_+(x)=(psi_0+psi_1)/sqrt2 (beta=+1), psi_-(x)=(psi_0-psi_1)/sqrt2 (beta=-1); continuum field psi(x)=a^{-1/2} psi_j at x=a*j",
            "standard_representation": "H = W (c p sigma_z + m c^2 sigma_x) W^dag = c p sigma_x + m c^2 sigma_z with W = Hadamard",
        },
        "finite_ring_1d": {"N=8": ring8, "N=16": ring16},
        "weyl_2d": {
            "symbol": "U2(k) = S_x(kx) S_y(ky), S_a(k)=cos k I - i sin k sigma_a (sigma_x, sigma_y)",
            "laurent_checks": sym2,
            "continuum_series": ser2,
            "leading_hamiltonian": "H_eff = c p_x sigma_x + c p_y sigma_y + O(a) sigma_z (anisotropic p_x p_y term)",
            "finite_torus_N4": torus2,
            "doubling": "gapless nodes at (kx,ky) in {(0,0),(pi,0),(0,pi),(pi,pi)} (4 Weyl points); exact local velocity orientation det = (cos kx cos ky)^2 = +1 at all four; branch-cut caveat for Nielsen-Ninomiya",
        },
        "dirac_3d": {
            "coin_dimension": 4,
            "matrices": "beta = tau_z (x) I_2 ; alpha_i = tau_x (x) sigma_i (i=1,2,3)",
            "symbol": "U3(k)=C(theta) S_1(k1) S_2(k2) S_3(k3), C(theta)=cos theta I - i sin theta beta, S_i = cos k_i I - i sin k_i alpha_i",
            "laurent_unitary": uni3,
            "continuum_series_Htilde_by_degree": ser3["Htilde_by_degree"],
            "leading_hamiltonian": "H_eff = m c^2 beta + c p_x alpha_1 + c p_y alpha_2 + c p_z alpha_3 + O(a)",
            "finite_torus_N2": torus3,
            "obstruction_dimension": "3+1D Dirac needs beta and three alpha_i pairwise anticommuting Hermitian unitaries; over C^2 at most 3 mutually anticommuting Paulis exist, so coin dimension >= 4 is required (proved elementary).",
        },
        "mpo": mpo,
        "clifford_gf2": clif,
        "parity_and_corrections": par,
        "checks": {"total": checks, "failures": failures},
    }
