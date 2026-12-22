"""Exact dispersion, gap-closing and doubler analysis of declared symbols.

Everything here is computed in the composite field ``Q(zeta_24)`` (declared),
which contains every panel coefficient field (``Q``, ``Q(i)``, ``Q(zeta_8)``)
and every exact momentum on the declared grids of 12th and 24th roots of unity.

Definitions used (all exact, no floating point):

* symbol ``U(z) = sum_delta A_delta z^delta``, ``z_a = exp(i k_a)``;
  eigenvalues satisfy ``lambda = exp(-i omega tau)`` with ``tau = 1``;
* ``det(lambda I - U(z)) = sum_k c_k(z) lambda^k`` (exact Laurent
  coefficients); ``c_k`` is the characteristic polynomial in ``lambda``;
* **gap closing** of ``U`` at ``lambda0``: a momentum with
  ``det(lambda0 I - U(z)) = 0``;
* **exact univariate root count**: for ``p(z) = sum a_e z^e`` let
  ``p^v(z) = conj_coeff(p(1/z))``.  Every unit-circle root of ``p`` is a common
  root of ``p`` and ``p^v``, so ``deg gcd(p, p^v)`` is an exact upper bound on
  the number of unit-circle roots counted with multiplicity (equality can fail
  only through reciprocal root pairs off the unit circle or included
  complex-conjugate structure).  On a declared grid order ``G`` we also compute
  the exact multiplicity of every grid momentum ``z = zeta_G^j`` by repeated
  exact division; the grid multiplicity sum is an exact lower bound.  The count
  is **certified exact** when the two agree;
* **doublers**: number of distinct momenta where the symbol vanishes minus the
  number of zeros of the corresponding continuum symbol in the folded
  Brillouin zone (``1`` zero per component for the naive centred difference).
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from . import algebras as Al
from . import fields as Fd

Exp = Tuple[int, ...]
Element = Fd.Element
MSym = Dict[Exp, Element]

F24 = Fd.field(24)
GRID_ORDERS = (12, 24)
TARGET_LAMBDAS = ("0", "1", "-1", "i", "-i")


def target_lambda(name: str) -> Element:
    i_el = F24.zeta(6)
    if name == "0":
        return F24.zero()
    if name == "1":
        return F24.one()
    if name == "-1":
        return F24.from_int(-1)
    if name == "i":
        return i_el
    if name == "-i":
        return F24.neg(i_el)
    raise ValueError(name)


# ==========================================================================
# multi-variable Laurent polynomials over Q(zeta_24)
# ==========================================================================
def ms_embed(sym: Dict[Exp, List[List[Element]]], index: int) -> Dict[Exp, List[List[Element]]]:
    """Embed a symbol from Q(zeta_index) into Q(zeta_24)."""
    src = Fd.field(index)
    out = {}
    for e, M in sym.items():
        out[e] = [
            [Fd.embed_element(x, src, F24) for x in row] for row in M
        ]
    return out


def ms_add(a: MSym, b: MSym) -> MSym:
    out = dict(a)
    for e, c in b.items():
        if e in out:
            s = F24.add(out[e], c)
            if F24.is_zero(s):
                out.pop(e)
            else:
                out[e] = s
        else:
            out[e] = c
    return out


def ms_neg(a: MSym) -> MSym:
    return {e: F24.neg(c) for e, c in a.items()}


def ms_scale(a: MSym, c: Element) -> MSym:
    if F24.is_zero(c):
        return {}
    return {e: F24.mul(v, c) for e, v in a.items()}


def ms_scale_frac(a: MSym, q: Fraction) -> MSym:
    return ms_scale(a, F24.from_fraction(q))


def ms_mul(a: MSym, b: MSym) -> MSym:
    out: MSym = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            e = tuple(x + y for x, y in zip(ea, eb))
            prod = F24.mul(ca, cb)
            if e in out:
                s = F24.add(out[e], prod)
                if F24.is_zero(s):
                    out.pop(e, None)
                else:
                    out[e] = s
            else:
                out[e] = prod
    return out


def ms_is_zero(a: MSym) -> bool:
    return not a



def ms_eval(a: MSym, zs: Sequence[Element]) -> Element:
    acc = F24.zero()
    for e, c in a.items():
        coef = F24.one()
        for ea, za in zip(e, zs):
            if ea:
                coef = F24.mul(coef, F24.pow(za, ea))
        acc = F24.add(acc, F24.mul(c, coef))
    return acc


def ms_to_str(a: MSym) -> str:
    if not a:
        return "0"
    parts = []
    for e in sorted(a):
        cs = Fd.element_str(a[e], 24)
        parts.append(f"({cs})*z^{e}")
    return " + ".join(parts)


# ==========================================================================
# characteristic polynomial of a symbol matrix over the Laurent ring
# ==========================================================================
class _MSymRingOps:
    zero: MSym = {}
    one: MSym = {(0,) * 1: F24.one()}

    def __init__(self, dim: int):
        self.dim = dim
        self.zero = {}
        self.one = {(0,) * dim: F24.one()}

    def add(self, a: MSym, b: MSym) -> MSym:
        return ms_add(a, b)

    def sub(self, a: MSym, b: MSym) -> MSym:
        return ms_add(a, ms_neg(b))

    def mul(self, a: MSym, b: MSym) -> MSym:
        return ms_mul(a, b)

    def scale_fraction(self, a: MSym, q: Fraction) -> MSym:
        return ms_scale_frac(a, q)

    def is_zero(self, a: MSym) -> bool:
        return ms_is_zero(a)


def symbol_charpoly(sym: Dict[Exp, List[List[Element]]], dim: int) -> List[MSym]:
    """Exact coefficients c_0..c_d (ascending) of det(lambda I - U(z))."""
    n = len(next(iter(sym.values())))
    mat = [
        [
            {e: M[i][j] for e, M in sym.items() if not F24.is_zero(M[i][j])}
            for j in range(n)
        ]
        for i in range(n)
    ]
    ops = _MSymRingOps(dim)
    return Al.faddeev_leverrier(ops, mat)


def symbol_trace(sym: Dict[Exp, List[List[Element]]], dim: int, n: int) -> MSym:
    out: MSym = {}
    for e, M in sym.items():
        tr = F24.zero()
        for i in range(n):
            tr = F24.add(tr, M[i][i])
        if not F24.is_zero(tr):
            out[e] = tr
    return out


def symbol_adjoint(sym: Dict[Exp, List[List[Element]]]) -> Dict[Exp, List[List[Element]]]:
    """Hermitian adjoint symbol: transpose, conjugate coefficients, z -> 1/z."""
    n = len(sym[next(iter(sym))])
    out: Dict[Exp, List[List[Element]]] = {}
    for e, M in sym.items():
        ne = tuple(-x for x in e)
        mat = [[F24.conj(M[j][i]) for j in range(n)] for i in range(n)]
        if not any(not F24.is_zero(mat[i][j]) for i in range(n) for j in range(n)):
            continue
        if ne in out:
            out[ne] = Al.mat_add(F24, out[ne], mat)
        else:
            out[ne] = mat
    return out


def symbol_is_unitary(sym: Dict[Exp, List[List[Element]]], dim: int) -> bool:
    n = len(sym[next(iter(sym))])
    prod = _sym_mat_mul(symbol_adjoint(sym), sym)
    ident = {(0,) * dim: Al.mat_identity(F24, n)}
    return _sym_mat_equal(prod, ident)


def _sym_mat_mul(A, B):
    n = len(A[next(iter(A))])
    out: Dict[Exp, List[List[Element]]] = {}
    for ea, Ma in A.items():
        for eb, Mb in B.items():
            e = tuple(x + y for x, y in zip(ea, eb))
            prod = Al.mat_mul(F24, Ma, Mb)
            if e in out:
                out[e] = Al.mat_add(F24, out[e], prod)
            else:
                out[e] = prod
    return {
        e: M
        for e, M in out.items()
        if any(not F24.is_zero(M[i][j]) for i in range(n) for j in range(n))
    }


def _sym_mat_equal(A, B) -> bool:
    n = len(A[next(iter(A))])
    keys = set(A) | set(B)
    zero_mat = Al.mat_zero(F24, n, n)
    for e in keys:
        Ma = A.get(e, zero_mat)
        Mb = B.get(e, zero_mat)
        for i in range(n):
            for j in range(n):
                if not F24.eq(Ma[i][j], Mb[i][j]):
                    return False
    return True


# ==========================================================================
# univariate root counting on the unit circle (exact gcd + exact grid)
# ==========================================================================
def univariate_dense(p: MSym) -> Tuple[int, List[Element]]:
    """Convert a one-variable Laurent poly to (lowest exponent, dense list)."""
    if not p:
        return 0, []
    lo = min(e[0] for e in p)
    hi = max(e[0] for e in p)
    coeffs = [F24.zero()] * (hi - lo + 1)
    for e, c in p.items():
        coeffs[e[0] - lo] = c
    return lo, coeffs


def reciprocal_conj_dense(a: Sequence[Element]) -> List[Element]:
    """Coefficients of z^deg * conj(p(1/z)) for a dense polynomial p."""
    deg = len(a) - 1
    return [F24.conj(a[deg - j]) for j in range(len(a))]


def unit_circle_root_bound(p: MSym) -> int:
    """Exact upper bound deg gcd(p, p^v) on unit-circle roots (with multiplicity)."""
    lo, coeffs = univariate_dense(p)
    if not coeffs:
        return 0
    coeffs = Al.poly_trim(F24, coeffs)
    if not coeffs:
        return 0
    q = reciprocal_conj_dense(coeffs)
    g = Al.poly_gcd(F24, coeffs, q)
    return max(0, len(g) - 1)


def grid_multiplicity_sum(p: MSym, grid_order: int) -> Tuple[int, int]:
    """(distinct exact grid zeros, total multiplicity) for z = zeta_G^j."""
    lo, coeffs = univariate_dense(p)
    coeffs = Al.poly_trim(F24, coeffs)
    if not coeffs:
        return 0, 0
    distinct = 0
    mult_total = 0
    field = Fd.field(grid_order)
    for j in range(grid_order):
        z0 = Fd.embed_element(field.zeta(j), field, F24)
        cur = coeffs
        mult = 0
        while cur:
            q, r = Al.poly_divmod(F24, cur, [F24.neg(z0), F24.one()])
            if r:
                break
            mult += 1
            cur = q
        if mult:
            distinct += 1
            mult_total += mult
    return distinct, mult_total


def modulus_cmp(a: Element, b: Element) -> int:
    """Exact sign of |a|^2 - |b|^2 in Q(zeta_24)."""
    d = F24.sub(F24.mul(a, F24.conj(a)), F24.mul(b, F24.conj(b)))
    return Fd.real_sign(d, 24)


def schur_no_unit_circle_roots(p: MSym):
    """Exact decision: does p have NO root with |z| = 1?

    Uses the Schur transform T(p) = conj(a_n) p - a_0 p* (with
    p*(z) = z^n conj_coeff(p(1/z))), which preserves the property of having
    unit-circle roots (both branches of Cohn's rule map zeros by z -> 1/conj(z),
    which fixes the unit circle).  Returns True when the chain terminates at
    degree 0 without hitting |a_0| = |a_n| (hence definitely no unit-circle
    root), False if a grid point is an exact root, and None when the chain hits
    |a_0| = |a_n| (undecided).
    """
    _lo, coeffs = univariate_dense(p)
    cur = Al.poly_trim(F24, coeffs)
    while cur and F24.is_zero(cur[0]):
        cur = cur[1:]  # zero at z = 0 is not on the unit circle
    for _ in range(len(cur) + 2):
        if len(cur) <= 1:
            return True
        a0, an = cur[0], cur[-1]
        cmp_ = modulus_cmp(a0, an)
        if cmp_ == 0:
            return None
        n = len(cur) - 1
        conj_an = F24.conj(an)
        t = []
        for k in range(n + 1):
            t.append(
                F24.sub(F24.mul(conj_an, cur[k]), F24.mul(a0, F24.conj(cur[n - k])))
            )
        q = Al.poly_trim(F24, t[1:])
        if len(q) >= len(cur):
            return None
        cur = q
    return None


def gap_closing_row(p: MSym, grid_orders: Sequence[int] = GRID_ORDERS) -> dict:
    """Exact gap-closing counts for one target eigenvalue."""
    bound = unit_circle_root_bound(p)
    per_grid = {}
    best_mult = 0
    best_distinct = 0
    for g in grid_orders:
        distinct, mult = grid_multiplicity_sum(p, g)
        per_grid[str(g)] = {"distinct_momenta": distinct, "multiplicity_sum": mult}
        if mult >= best_mult:
            best_mult = mult
            best_distinct = distinct
    schur_clean = schur_no_unit_circle_roots(p) if p else True
    certified = (
        True
        if not p
        else bool(best_mult == bound) or (best_mult == 0 and schur_clean is True)
    )
    return {
        "poly_nonzero": bool(p),
        "unit_circle_bound_deg_gcd": bound,
        "grid_scans": per_grid,
        "grid_distinct_momenta": best_distinct,
        "grid_multiplicity_sum": best_mult,
        "schur_no_unit_circle_roots": schur_clean,
        "certified_exact": certified,
    }


# ==========================================================================
# exact eigenvalues and group velocity of 2x2 symbols at grid momenta
# ==========================================================================
def exact_roots_monic_quadratic(c1: Element, c0: Element):
    """Roots of lambda^2 + c1 lambda + c0 = 0 in Q(zeta_24), or None."""
    disc = F24.sub(F24.mul(c1, c1), F24.mul(F24.from_int(4), c0))
    s = Fd.sqrt_element(disc, 24)
    if s is None:
        return None
    half = F24.inv(F24.from_int(2))
    r1 = F24.mul(F24.sub(s, c1), half)
    r2 = F24.mul(F24.sub(F24.neg(s), c1), half)
    return r1, r2


def derivative_1d(p: MSym) -> MSym:
    out: MSym = {}
    for e, c in p.items():
        if e[0] == 0:
            continue
        out[e] = F24.mul(c, F24.from_int(e[0]))
    return out


def eval_charpoly_1d(coeffs: Sequence[MSym], lam: Element) -> MSym:
    """Evaluate the lambda-polynomial at lam, keeping Laurent coefficients in z."""
    out: MSym = {}
    for k, c in enumerate(coeffs):
        if not c:
            continue
        out = ms_add(out, ms_scale(c, F24.pow(lam, k)))
    return out


def dispersion_at_momentum(coeffs: Sequence[MSym], dim: int, zs: Sequence[Element]) -> dict:
    """Exact characteristic polynomial and roots at one momentum."""
    vals = [ms_eval(c, zs) for c in coeffs]
    deg = len(coeffs) - 1
    out = {
        "charpoly_lambda": [Fd.element_str(v, 24) for v in vals],
        "eigenvalues_exact": None,
        "group_velocities_exact": None,
        "trace_exact": Fd.element_str(F24.neg(vals[deg - 1]) if deg >= 2 else vals[0], 24),
        "det_exact": Fd.element_str(
            vals[0] if deg % 2 == 0 else F24.neg(vals[0]), 24
        ),
    }
    if deg == 2:
        roots = exact_roots_monic_quadratic(vals[1], vals[0])
        if roots is not None:
            out["eigenvalues_exact"] = [Fd.element_str(r, 24) for r in roots]
            # v_g = d omega / d k = -(z * lambda'(z)) / lambda
            c1, c0 = coeffs[1], coeffs[0]
            dc1, dc0 = derivative_1d(c1), derivative_1d(c0)
            vels = []
            for r in roots:
                # implicit differentiation: lambda' = -(c1' lambda + c0')/(2 lambda + c1)
                num = ms_add(ms_scale(dc1, r), dc0)
                denom = F24.add(F24.mul(F24.from_int(2), r), vals[1])
                if F24.is_zero(denom) or F24.is_zero(r):
                    vels.append(None)
                    continue
                lamp = F24.neg(F24.mul(ms_eval(num, zs), F24.inv(denom)))
                zs_prod = F24.one()
                for za in zs:
                    zs_prod = F24.mul(zs_prod, za)
                vg = F24.neg(F24.mul(F24.mul(zs_prod, lamp), F24.inv(r)))
                vels.append(Fd.element_str(vg, 24))
            out["group_velocities_exact"] = vels
    return out


# ==========================================================================
# naive finite-difference doubler counts (2-variable aware)
# ==========================================================================
def gap_closing_report_dim2(p: MSym, grid_orders: Sequence[int] = GRID_ORDERS) -> dict:
    """Exact gap-closing count for a two-variable Laurent polynomial.

    For each exact grid momentum in variable 0 the polynomial is univariate in
    variable 1 and analysed with the same gcd/grid method.  The reported bound
    is the sum of the per-slice bounds; the count is certified when the grid
    multiplicity sum equals it.
    """
    per_slice_bound = 0
    distinct_total = 0
    mult_total = 0
    for g in grid_orders:
        field = Fd.field(g)
        b = 0
        d_total = 0
        m_total = 0
        for j in range(g):
            z0 = Fd.embed_element(field.zeta(j), field, F24)
            slice_poly: MSym = {}
            for e, c in p.items():
                if e[0] != 0:
                    c = F24.mul(c, F24.pow(z0, e[0]))
                e1 = (e[1],)
                if e1 in slice_poly:
                    s = F24.add(slice_poly[e1], c)
                    if F24.is_zero(s):
                        slice_poly.pop(e1, None)
                    else:
                        slice_poly[e1] = s
                else:
                    slice_poly[e1] = c
            row = gap_closing_row(slice_poly, [g])
            b += row["unit_circle_bound_deg_gcd"]
            d_total += row["grid_scans"][str(g)]["distinct_momenta"]
            m_total += row["grid_scans"][str(g)]["multiplicity_sum"]
        if m_total >= mult_total:
            per_slice_bound = b
            distinct_total = d_total
            mult_total = m_total
    return {
        "poly_nonzero": bool(p),
        "slice_bound_sum": per_slice_bound,
        "grid_distinct_momenta": distinct_total,
        "grid_multiplicity_sum": mult_total,
        "certified_exact": bool(mult_total == per_slice_bound) if p else True,
        "zero_set_note": (
            "two-variable Laurent polynomial: counts are per-slice on the declared "
            "grid and the zero set is generically one-dimensional, so these are not "
            "a finite root count"
        ),
    }
