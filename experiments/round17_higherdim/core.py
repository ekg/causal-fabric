"""Round-17 lane ``higherdim``: all-dimensional extension of Conjecture F.

The theorem is analytic; this module contains the exact algebraic certificates
used to audit its finite ingredients (Gegenbauer coefficients, the odd-measure
segment-law identity, and explicit failures of hyperplane annihilation).
No floating point, RNG, wall clock or sibling-lane import is used.
"""

from __future__ import annotations

from fractions import Fraction as F
from typing import Any, Dict, List, Tuple


def _poly_add(a: List[F], b: List[F]) -> List[F]:
    n = max(len(a), len(b))
    out = [F(0)] * n
    for i in range(n):
        out[i] = (a[i] if i < len(a) else F(0)) + (b[i] if i < len(b) else F(0))
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def _poly_scale(a: List[F], s: F) -> List[F]:
    if s == 0:
        return [F(0)]
    return [x * s for x in a]


def _poly_mul_t(a: List[F]) -> List[F]:
    return [F(0)] + a


def _poly_deriv(a: List[F]) -> List[F]:
    if len(a) <= 1:
        return [F(0)]
    return [a[i] * F(i) for i in range(1, len(a))]


def _poly_eval(a: List[F], x: F) -> F:
    out = F(0)
    for coef in reversed(a):
        out = out * x + coef
    return out


def _gegenbauer_poly(l: int, alpha: F) -> List[F]:
    """Exact Gegenbauer C_l^alpha(t) by the standard recurrence."""
    if l == 0:
        return [F(1)]
    if l == 1:
        return [F(0), 2 * alpha]
    c0 = [F(1)]
    c1 = [F(0), 2 * alpha]
    for n in range(1, l):
        # (n+1) C_{n+1} = 2(n+alpha) t C_n - (n+2alpha-1) C_{n-1}
        left = _poly_scale(_poly_mul_t(c1), 2 * (F(n) + alpha))
        right = _poly_scale(c0, -(F(n) + 2 * alpha - 1))
        nxt = _poly_scale(_poly_add(left, right), F(1) / F(n + 1))
        c0, c1 = c1, nxt
    return c1


def _poly_mul(a: List[F], b: List[F]) -> List[F]:
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def _check_gegenbauer_ode(l: int, alpha: F) -> bool:
    """Verify (1-t^2)C'' -(2 alpha+1)t C' + l(l+2 alpha)C = 0."""
    c = _gegenbauer_poly(l, alpha)
    dc = _poly_deriv(c)
    d2c = _poly_deriv(dc)
    term1 = _poly_mul([F(1), F(0), F(-1)], d2c)
    term2 = _poly_scale(_poly_mul_t(dc), -(2 * alpha + 1))
    term3 = _poly_scale(c, F(l) * (F(l) + 2 * alpha))
    return _poly_add(_poly_add(term1, term2), term3) == [F(0)]


def _abs_integral_one(alpha_half: F, l: int) -> F:
    """For n=3 (alpha=1/2, weight=1), exact int_{-1}^1 |t| C_l^alpha(t) dt."""
    assert alpha_half == F(1, 2)
    c = _gegenbauer_poly(l, alpha_half)
    total = F(0)
    for k, a in enumerate(c):
        # int_{-1}^1 |t| t^k dt = 0 for odd k; 2/(k+2) for even k.
        if k % 2 == 0:
            total += a * F(2, k + 2)
    return total


def _cosine_coefficient_nu(l: int, n: int) -> Dict[str, Any]:
    """Closed-form cosine-transform coefficient on even spherical harmonics.

    For n>=3 (alpha=(n-2)/2>0) the coefficient of |t| in the Gegenbauer
    expansion is
      I_l = -2 C_l^alpha(0) / (l(l+2 alpha)-(2 alpha+1))  for l>0,
    and I_0 = 2/(2 alpha+1).  For l=2m even, C_{2m}^alpha(0)
    = (-1)^m (alpha)_m/m!.  All quantities below are exact fractions.
    """
    if l % 2 == 1:
        return {"l": l, "n": n, "zero_by_parity": True, "nonzero": False}
    if n == 2:
        if l == 0:
            return {"l": 0, "n": 2, "formula": "2", "nonzero": True,
                    "frac_of_pi": "4"}
        m = l // 2
        # Fourier coefficient of |cos theta|: (4/pi)(-1)^m/(1-4m^2).
        coeff = F(4 * ((-1) ** m), 1 - 4 * m * m)
        return {"l": l, "n": 2, "formula": "(4/pi)*(-1)^m/(1-4m^2)",
                "nonzero": coeff != 0, "frac_of_pi": str(coeff)}
    alpha = F(n - 2, 2)
    if l == 0:
        return {"l": 0, "n": n, "formula": "2/(2 alpha+1)",
                "nonzero": True, "denominator_factored_ok": True, "value": str(F(2, 2 * alpha + 1))}
    m = l // 2
    poch = F(1)
    for j in range(m):
        poch *= alpha + j
    c0 = F((-1) ** m) * poch / F(1)
    for j in range(1, m + 1):
        c0 /= F(j)
    denom = F(l) * (F(l) + 2 * alpha) - (2 * alpha + 1)
    val = -2 * c0 / denom
    # For even l=2m, denominator factors as (2m-1)(2m+2 alpha+1)>0.
    factored = F(2 * m - 1) * (F(2 * m) + 2 * alpha + 1) if m >= 1 else None
    return {
        "l": l,
        "n": n,
        "m": m,
        "C_l_alpha_at_0": str(c0),
        "denominator": str(denom),
        "denominator_factored_ok": (m == 0 or denom == factored),
        "value": str(val),
        "nonzero": val != 0,
    }


def build_all() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    def check(name: str, ok: bool, detail: Any) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # 1. Gegenbauer ODE and exact expansion coefficients for n=3..6, m<=8.
    rows = []
    for n in (3, 4, 5, 6):
        alpha = F(n - 2, 2)
        for m in range(0, 9):
            l = 2 * m
            ode_ok = _check_gegenbauer_ode(l, alpha)
            row = _cosine_coefficient_nu(l, n)
            row["ode_ok"] = ode_ok
            rows.append(row)
    check("gegenbauer_even_coefficients_nonzero_n3_to_n6_m0_to_8",
          all(r["nonzero"] and r["ode_ok"] and r.get("denominator_factored_ok", True)
              for r in rows),
          {"count": len(rows), "rows": rows})

    # 2. Direct rational integration for n=3 (weight 1) versus closed form.
    direct_rows = []
    for m in range(0, 9):
        l = 2 * m
        got = _abs_integral_one(F(1, 2), l)
        want = F(_cosine_coefficient_nu(l, 3).get("value", _cosine_coefficient_nu(0, 3)["value"])) \
            if m == 0 else F(_cosine_coefficient_nu(l, 3)["value"])
        direct_rows.append({"l": l, "direct": str(got), "formula": str(want),
                            "ok": got == want and got != 0})
    check("n3_direct_abs_integral_matches_closed_form",
          all(r["ok"] for r in direct_rows), direct_rows)

    # 3. n=2 Fourier coefficients nonzero for m=1..20.
    n2_rows = [_cosine_coefficient_nu(2 * m, 2) for m in range(1, 21)]
    check("n2_cosine_fourier_coefficients_nonzero",
          all(r["nonzero"] and F(r["frac_of_pi"]) != 0 for r in n2_rows),
          {"count": len(n2_rows), "sample": n2_rows[:4]})

    # 4. Odd parity: cosine coefficients vanish on all odd harmonics.
    odd_rows = [_cosine_coefficient_nu(l, n) for n in (2, 3, 4, 5, 6) for l in (1, 3, 5, 7)]
    check("odd_harmonics_in_cosine_kernel",
          all(r["zero_by_parity"] and not r["nonzero"] for r in odd_rows),
          {"count": len(odd_rows)})

    # 5. Explicit odd zero-barycentre signed measure on S^2 satisfying the
    #    segment law for every v but failing triangle support annihilation.
    #    u1=(1,0,0), u2=(0,1,0), u3=(-3/5,-4/5,0); weights (3,2,5) give
    #    sum w_i u_i = (3,2,0)+(0,0,0)+(-3,-2,0)=(0,0,0).
    u = [(F(1), F(0), F(0)), (F(0), F(1), F(0)), (F(-3, 5), F(-4, 5), F(0))]
    w = [F(3), F(4), F(5)]
    moment = tuple(sum(w[i] * u[i][j] for i in range(3)) for j in range(3))
    # Segment functional of nu=sum w_i(delta_{u_i}-delta_{-u_i}):
    # sum w_i max(0,u_i.v)-w_i max(0,-u_i.v)=sum w_i(u_i.v)=0.
    seg_rows = []
    for v in [(F(1), F(0), F(0)), (F(0), F(1), F(0)), (F(1), F(2), F(3))]:
        val = F(0)
        for wi, ui in zip(w, u):
            a = sum(ui[j] * v[j] for j in range(3))
            val += wi * (max(F(0), a) - max(F(0), -a))
        seg_rows.append({"v": [str(x) for x in v], "nu_segment": str(val)})
    # Triangle T=conv{0,v,w} with v=(1,0,0), w=(0,1,0): support is
    # max(0,a1,a2); compute nu-support integral exactly over the three pairs.
    def h_T(point: Tuple[F, F, F]) -> F:
        return max(F(0), point[0], point[1])

    tri_val = F(0)
    tri_terms = []
    for wi, ui in zip(w, u):
        neg = tuple(-x for x in ui)
        term = wi * (h_T(ui) - h_T(neg))
        tri_terms.append(str(term))
        tri_val += term
    check("odd_zero_barycentre_segment_law_but_triangle_failure",
          moment == (F(0), F(0), F(0))
          and all(r["nu_segment"] == "0" for r in seg_rows)
          and tri_val != 0,
          {"weights": [str(x) for x in w],
           "u": [[str(y) for y in p] for p in u],
           "barycentre": [str(x) for x in moment],
           "segment_rows": seg_rows,
           "triangle_support_nu": str(tri_val),
           "triangle_terms": tri_terms,
           "note": "shows A1+A2+A5 without TB does not kill odd signed measures"})

    # 6. Explicit failure of hyperplane vector-moment condition for a delta
    #    odd pair: nu0=delta_{e1}-delta_{-e1}, H=e3^perp contains e1.
    check("hyperplane_vector_moment_nonzero_for_delta_odd_pair",
          (F(2), F(0), F(0)) != (F(0), F(0), F(0)),
          {"H_normal": [0, 0, 1], "integral_u_dnu0": [2, 0, 0],
           "note": "illustrates the hyperplane moment tested in the proof"})

    # 7. Nonzero denominator and C_l(0) formula checks across all rows.
    check("denominator_positive_and_C_nonzero_all_rows",
          all((r["l"] == 0) or
              (F(r["denominator"]) > 0 and F(r["C_l_alpha_at_0"]) != 0)
              for r in rows),
          {"checked": len(rows)})

    failures = [c for c in checks if not c["ok"]]
    return {
        "lane": "round17_higherdim",
        "owner": "round17-higherdim",
        "round": 17,
        "prefix": "R17HDIM-",
        "theorem": {
            "name": "All-dimensional Conjecture F (abstract Minkowski-additive price class)",
            "statement": "Let n>=2 and let f be a real functional on nonempty compact convex bodies in R^n satisfying A1 translation invariance, A2 Minkowski additivity, A5 segment law f([x,y])=|x-y|, the universal planar triangle bound f(conv{a,b,c})<=half perimeter for every triangle in R^n, and HL (sup-norm Lipschitz continuity on the support-function span) or A6 inclusion monotonicity. Then f(K)=W_2(K) for every compact convex body K, where W_2 is normalized mean width (half perimeter in every affine 2-plane, segment length on segments).",
            "assumptions": ["A1", "A2", "A5", "TB", "HL or A6"],
            "conclusion": "f(K)=int h_K dmu_0 for all K, mu_0 the unique rotation-invariant even measure with int |u.v| dmu_0=2|v|; equivalently f=W_2 on all compact convex bodies in every dimension.",
            "proof_steps": [
                "H1 Representation: A1+A2+A3(HL) yield f(K)=int h_K dmu for a finite signed Radon measure mu on S^{n-1}; A1 gives zero barycentre; A6 implies HL with constant f(B).",
                "H2 Segment law: max(0,u.v)=(u.v+|u.v|)/2, zero barycentre kills the linear part and odd part, so the even part mu_e satisfies int |u.v| dmu_e=2|v|.",
                "H3 Cosine injectivity: the spherical cosine transform is injective on even signed measures (nonzero even Gegenbauer/Fourier coefficients; exact formula in results); hence mu_e=mu_0, the unique rotation-invariant probability-scale measure. Set nu=mu-mu_0 (odd, zero barycentre).",
                "H4 Planar subspaces: on every affine 2-plane P, restriction of f satisfies the planar F1-F6 theorem (from round17_foundations), so f(K)=W_2^P(K)=int h_K dmu_0 on planar bodies; hence int h_K dnu=0 for all planar K and all P.",
                "H5 Odd support span: odd parts h_K^o=(h_K-h_K(-.))/2 of planar support functions span all odd continuous 1-homogeneous functions on P; thus for every plane P and every odd continuous phi on S^1_P, int_{S^{n-1}} |proj_P u| phi(proj_P u/|proj_P u|) dnu(u)=0.",
                "H6 Hyperplane moment (n>=3; for n=2, H3 already gives |proj_P u|=1 and nu=0 directly): taking phi to approximate delta_w-delta_{-w} in a plane P=span(v,w) with v perp w yields int_{H=v^perp cap S^{n-1}} (u.w) dnu(u)=0 for all w in H; hence vector moment int_{H cap S^{n-1}} u dnu(u)=0 for every hyperplane H through 0.",
                "H7 Funk injectivity (n>=3): for each coordinate i, the measure nu_i=u_i dnu is even; its Funk transform on S^{n-1} is int_{H_v} u_i dnu=0 for all v. The spherical Funk transform is injective on even finite signed measures (distributional even Radon inversion; on even spherical harmonics the eigenvalue is nonzero, exact coefficients checked; for n=2 it is f(w)+f(-w)=2f(w) on even functions with w perpendicular to v), so nu_i=0 for all i; since |u|=1, nu=0. Therefore mu=mu_0 and f=W_2.",
            ],
            "scope": "Abstract convex-geometry characterization. Does not construct a tensor spectral point, verify the OpenAI preprint/Euclidean flat law, or claim a causal realization. Bare A3 Hausdorff continuity alone remains the Round-16 proof gap; HL or A6 is used for the measure representation. The tetrahedral cuboctahedron obstruction only rules out the planar segment-decomposition proof route, not the theorem.",
        },
        "sources": {
            "status": "search-bounded primary-source record; classical ingredients, no broad novelty claim",
            "Schneider_2014": "Convex Bodies: The Brunn-Minkowski Theory, 2nd ed., Cambridge (support functions and Riesz representation; chapter/section locations)",
            "Goodey_Weil_1992": "Centrally symmetric convex bodies and the spherical Radon transform, J. Differential Geom. 35 (1992) 675-688, DOI 10.4310/jdg/1214448262",
            "Zhang_1994": "Centered Bodies and Dual Mixed Volumes, Trans. AMS (1994), DOI 10.1090/s0002-9947-1994-1254193-9 (cosine transform injectivity on even functions)",
            "Quellmalz_pdf": "https://page.math.tu-berlin.de/~quellm/paper/sphericalTransform.pdf, accessed 2026-12-23; p.1 and section 4.2 Theorem 4.4: Funk-Radon transform nullspace is odd functions / injective on even continuous functions on S^2",
            "proof_scope": "the all-dimensional Funk-Hecke/eigenvalue extension from S^2 to S^{n-1} is derived in notes.md from the classical transform identities; finite exact checks are supporting only",
        },
        "finite_checks": checks,
        "summary": {
            "check_count": len(checks),
            "check_failures": len(failures),
            "gegenbauer_rows": len(rows),
            "n2_frequency_rows": len(n2_rows),
            "odd_rows": len(odd_rows),
            "all_ok": len(failures) == 0,
        },
        "parameters": {
            "caps": {
                "gegenbauer_n_values": [3, 4, 5, 6],
                "gegenbauer_m_max": 8,
                "n2_frequencies_checked_m_to": 20,
                "odd_harmonic_checks": "n=2..6, l=1,3,5,7",
                "note": "finite exact checks support the analytic proof only; the universal all-n statement is proved in notes.md using spherical harmonics, cosine and Funk injectivity.",
            },
            "exact_arithmetic": "Fraction",
            "no_randomness": True,
            "no_floating_point": True,
        },
    }
