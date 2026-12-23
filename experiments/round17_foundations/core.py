"""Round-17 Wave-1 lane `foundations`: complete and correct Round 16.

All central claims are proved symbolically in `notes.md` and checked here with
exact `fractions.Fraction` arithmetic.  Floating point appears only in a
clearly separated `decimal_support` field and is never used for a central
claim.  Deterministic: no randomness, wall clock, environment or sibling
imports.

Owned paths: `experiments/round17_foundations/`, `tests/test_round17_foundations.py`.
"""

from __future__ import annotations

import math
from fractions import Fraction as F
from itertools import product

ZERO = F(0)
ONE = F(1)


# ---------------------------------------------------------------------------
# Basic exact algebra / 2D convex geometry
# ---------------------------------------------------------------------------

def fr(x):
    if isinstance(x, F):
        return x
    if isinstance(x, tuple) and len(x) == 2:
        return (F(x[0]), F(x[1]))
    return F(x)


def pt(x, y):
    return (F(x), F(y))


def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def vscale(a, s):
    return (a[0] * F(s), a[1] * F(s))


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def cross3(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def exact_sqrt_frac(q: F) -> F:
    """Exact square root of a nonnegative rational, asserting rationality."""
    q = F(q)
    if q < 0:
        raise ValueError("negative sqrt")
    if q == 0:
        return ZERO
    n = math.isqrt(q.numerator)
    d = math.isqrt(q.denominator)
    if n * n != q.numerator or d * d != q.denominator:
        raise ValueError(f"irrational sqrt of {q}")
    return F(n, d)


def vnorm(a) -> F:
    return exact_sqrt_frac(a[0] * a[0] + a[1] * a[1])


def convex_hull_2d(points):
    pts = sorted(set((F(p[0]), F(p[1])) for p in points))
    if len(pts) <= 1:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cr(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cr(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def ensure_ccw(poly):
    poly = list(poly)
    n = len(poly)
    if n < 3:
        return poly
    area2 = sum(cross2(poly[i], poly[(i + 1) % n]) for i in range(n))
    if area2 < 0:
        poly.reverse()
    return poly


def poly_translate(poly, t):
    return [(p[0] + t[0], p[1] + t[1]) for p in poly]


def poly_support(poly, w):
    if not poly:
        raise ValueError("empty support")
    return max(dot(p, w) for p in poly)


def poly_support_int(poly, w):
    """Support value scaled so that integer test directions give integers."""
    return poly_support(poly, fr(w))


def poly_minkowski_sum(A, B):
    pts = [vadd(a, b) for a in A for b in B]
    return convex_hull_2d(pts)


def poly_difference_body(poly):
    pts = [vsub(a, b) for a in poly for b in poly]
    return convex_hull_2d(pts)


def segment_sum_polygon(vectors):
    pts = [(ZERO, ZERO)]
    for v in vectors:
        pts = pts + [vadd(p, v) for p in pts]
    return convex_hull_2d(pts)


def poly_vertex_set(poly):
    return set((F(p[0]), F(p[1])) for p in poly)


def poly_equal(A, B):
    return poly_vertex_set(A) == poly_vertex_set(B)


def poly_perimeter(poly):
    poly = ensure_ccw(convex_hull_2d(poly))
    n = len(poly)
    if n == 1:
        return ZERO
    if n == 2:
        return 2 * vnorm(vsub(poly[1], poly[0]))
    return sum(vnorm(vsub(poly[(i + 1) % n], poly[i])) for i in range(n))


def half_perimeter(poly):
    return poly_perimeter(poly) / 2


def clip_halfplane(poly, a, b, c):
    """Clip convex polygon to {a*x + b*y <= c} with exact Fractions."""
    a, b, c = F(a), F(b), F(c)
    if not poly:
        return []
    # Allow degenerate polygons represented by hull points.
    poly = convex_hull_2d(poly) if len(poly) >= 3 else list(poly)
    n = len(poly)
    out = []
    for i in range(n):
        p = poly[i]
        q = poly[(i + 1) % n]
        dp = a * p[0] + b * p[1] - c
        dq = a * q[0] + b * q[1] - c
        if dp <= 0:
            out.append(p)
        if (dp < 0 and dq > 0) or (dp > 0 and dq < 0):
            t = dp / (dp - dq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return convex_hull_2d(out)


def poly_intersection_convex(P, Q):
    """Intersection of full-dimensional CCW convex polygons P and Q."""
    P = ensure_ccw(convex_hull_2d(P))
    Q = ensure_ccw(convex_hull_2d(Q))
    cur = list(P)
    n = len(Q)
    for i in range(n):
        p = Q[i]
        q = Q[(i + 1) % n]
        dx = q[0] - p[0]
        dy = q[1] - p[1]
        # inside Q: cross(edge, x-p) >= 0  <=>  dy*x - dx*y <= dy*px - dx*py
        cur = clip_halfplane(cur, dy, -dx, dy * p[0] - dx * p[1])
        if not cur:
            return []
    return ensure_ccw(convex_hull_2d(cur)) if len(cur) >= 3 else cur


def split_polygon_by_line(poly, a, b, c):
    K = clip_halfplane(poly, a, b, c)
    D = clip_halfplane(poly, -a, -b, -c)
    return K, D


def support_fn_equals(A, B, directions):
    return all(poly_support(A, w) == poly_support(B, w) for w in directions)


# ---------------------------------------------------------------------------
# Exact support-function cosine/harmonic integrals for rational polygons
# ---------------------------------------------------------------------------

def _trig_multiples(c: F, s: F, kmax: int):
    res = [(ONE, ZERO)]
    ck, sk = ONE, ZERO
    for _ in range(kmax):
        ck, sk = ck * c - sk * s, sk * c + ck * s
        res.append((ck, sk))
    return res


def _primitive_linear_cos(a: F, b: F, m: int, c: F, s: F) -> F:
    """Primitive of (a cos t + b sin t) cos(m t), evaluated at angle with (c,s)."""
    if m < 2:
        raise ValueError("m>=2 required")
    cs = _trig_multiples(c, s, m + 1)
    sin_m1, cos_m1 = cs[m - 1][1], cs[m - 1][0]
    sin_p1, cos_p1 = cs[m + 1][1], cs[m + 1][0]
    term_cos = (sin_m1 / F(m - 1) + sin_p1 / F(m + 1)) / 2
    term_sin = (-cos_p1 / F(m + 1) + cos_m1 / F(m - 1)) / 2
    return a * term_cos + b * term_sin


def support_harmonic_cos_integral(poly, m: int) -> F:
    """Exact integral_0^{2pi} h_K(theta) cos(m theta) dtheta for m>=2.

    Requires a convex polygon with CCW orientation, no consecutive collinear
    vertices, and rational edge lengths (so outward unit normals are rational).
    """
    poly = ensure_ccw(convex_hull_2d(poly))
    n = len(poly)
    if n < 3:
        return ZERO
    normals = []
    for i in range(n):
        p = poly[i]
        q = poly[(i + 1) % n]
        dx = q[0] - p[0]
        dy = q[1] - p[1]
        L = exact_sqrt_frac(dx * dx + dy * dy)
        normals.append((dy / L, -dx / L))
    total = ZERO
    for i in range(n):
        n_i = normals[i]
        n_next = normals[(i + 1) % n]
        v = poly[(i + 1) % n]  # support vertex between outward normals n_i and n_{i+1}
        a, b = v
        total += _primitive_linear_cos(a, b, m, n_next[0], n_next[1])
        total -= _primitive_linear_cos(a, b, m, n_i[0], n_i[1])
    return total


def support_harmonic_sin_integral(poly, m: int) -> F:
    """Exact integral_0^{2pi} h_K(theta) sin(m theta) dtheta (m>=2)."""
    poly = ensure_ccw(convex_hull_2d(poly))
    n = len(poly)
    if n < 3:
        return ZERO
    normals = []
    for i in range(n):
        p = poly[i]
        q = poly[(i + 1) % n]
        dx = q[0] - p[0]
        dy = q[1] - p[1]
        L = exact_sqrt_frac(dx * dx + dy * dy)
        normals.append((dy / L, -dx / L))
    # primitive of (a cos + b sin) sin(m t):
    # a/2[-cos((m+1)t)/(m+1)-cos((m-1)t)/(m-1)] + b/2[sin((m-1)t)/(m-1)-sin((m+1)t)/(m+1)]
    def prim(a, b, c, s):
        cs = _trig_multiples(c, s, m + 1)
        sin_m1, cos_m1 = cs[m - 1][1], cs[m - 1][0]
        sin_p1, cos_p1 = cs[m + 1][1], cs[m + 1][0]
        return a * (-cos_p1 / F(m + 1) - cos_m1 / F(m - 1)) / 2 + b * (
            sin_m1 / F(m - 1) - sin_p1 / F(m + 1)
        ) / 2

    total = ZERO
    for i in range(n):
        n_i = normals[i]
        n_next = normals[(i + 1) % n]
        v = poly[(i + 1) % n]
        a, b = v
        total += prim(a, b, n_next[0], n_next[1]) - prim(a, b, n_i[0], n_i[1])
    return total


# ---------------------------------------------------------------------------
# Exact tensor spectra (Y_d, U_d)
# ---------------------------------------------------------------------------

def tensor_gram_partyA(entries, d):
    """Party-A Gram matrix for a 3-party tensor over the computational basis."""
    G = [[ZERO for _ in range(d)] for _ in range(d)]
    for (a, b, c), amp in entries.items():
        for (a2, b2, c2), amp2 in entries.items():
            if b == b2 and c == c2:
                G[a][a2] += amp * amp2
    return G


def tensor_flattening(entries, d):
    """Return dict row -> dict column -> amplitude for cut A|BC."""
    M = {}
    for (a, b, c), amp in entries.items():
        M.setdefault(a, {})[(b, c)] = amp
    return M


def normalized_gram_diagonal(entries, d):
    G = tensor_gram_partyA(entries, d)
    total = sum(G[i][i] for i in range(d))
    diag = [G[i][i] / total for i in range(d)]
    # verify off-diagonal zero (true for Y_d and U_d)
    offdiag_zero = all(G[i][j] == 0 for i in range(d) for j in range(d) if i != j)
    return {"gram": [[str(G[i][j]) for j in range(d)] for i in range(d)],
            "normalized_diagonal": [str(x) for x in diag],
            "trace": str(total),
            "offdiag_zero": offdiag_zero}


def make_Y_d(d):
    return {(j, j, j): ONE for j in range(d)}


def make_U_d(d):
    e = {}
    for j in range(1, d):
        for t in [(0, j, j), (j, 0, j), (j, j, 0)]:
            e[t] = e.get(t, ZERO) + ONE
    return e


# ---------------------------------------------------------------------------
# Workstream 1: Conjecture F step-by-step verification
# ---------------------------------------------------------------------------

def _rational_triangles():
    return [
        {"name": "right_3_4_5", "vertices": [pt(0, 0), pt(3, 0), pt(0, 4)]},
        {"name": "right_5_12_13", "vertices": [pt(0, 0), pt(5, 0), pt(0, 12)]},
        {"name": "right_8_15_17", "vertices": [pt(0, 0), pt(8, 0), pt(0, 15)]},
        {"name": "heronian_4_13_15", "vertices": [pt(0, 0), pt(13, 0), pt(F(-20, 13), F(48, 13))]},
        {"name": "degenerate_same_dir", "vertices": [pt(0, 0), pt(3, 0), pt(1, 0)]},
        {"name": "degenerate_opposite", "vertices": [pt(0, 0), pt(3, 0), pt(-1, 0)]},
    ]


def conjecture_F_checks():
    directions = [fr(w) for w in [
        (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (1, -1),
        (3, 4), (-4, 3), (5, 12), (7, -24), (1, 2), (2, -1), (3, -5),
    ]]
    rows = []
    all_pass = True
    for tri in _rational_triangles():
        verts = tri["vertices"]
        p0, p1, p2 = verts
        u = vsub(p1, p0)
        v = vsub(p2, p0)
        T = convex_hull_2d(verts)
        Tneg = convex_hull_2d([(-x, -y) for x, y in verts])
        TT = poly_difference_body(T)
        TT_alt = poly_minkowski_sum(T, Tneg)
        Z = segment_sum_polygon([u, v, vsub(v, u)])
        # Brief's decomposition: Z = (T - T) + v, where v = p2 - p0.
        Z_translated = poly_translate(TT, v)
        set_eq = poly_equal(Z, Z_translated)
        set_eq_mink = poly_equal(TT, TT_alt)
        # Support identity h_Z = h_{T-T} + w.v and width identity.
        support_identity = all(
            poly_support(Z, w) == poly_support(TT, w) + dot(w, v) for w in directions
        )
        width_identity = all(
            poly_support(TT, w) == poly_support(T, w) + poly_support(Tneg, w)
            for w in directions
        )
        # Perimeter: |u|+|v|+|v-u| equals twice half-perimeter of hull.
        edge_sum = vnorm(u) + vnorm(v) + vnorm(vsub(v, u))
        perim = poly_perimeter(T)
        perim_ok = edge_sum == perim
        # Segment law: f([0,edge]) = length for the three segments.
        seg_lengths = [vnorm(u), vnorm(v), vnorm(vsub(v, u))]
        half_perim = perim / 2
        # Logical equality consequence: if a<=H and b<=H and a+b=perim=2H
        # then a=b=H.  Check arithmetic consistency exactly.
        logical_ok = (edge_sum == 2 * half_perim)
        # For nondegenerate triangles with 3 area > 0 check half-perimeter
        area2 = abs(cross2(vsub(p1, p0), vsub(p2, p0)))
        row = {
            "name": tri["name"],
            "u": [str(u[0]), str(u[1])],
            "v": [str(v[0]), str(v[1])],
            "v_minus_u": [str(vsub(v, u)[0]), str(vsub(v, u)[1])],
            "area2": str(area2),
            "T_minus_T_polygon": [[str(x), str(y)] for x, y in TT],
            "Z_polygon": [[str(x), str(y)] for x, y in Z],
            "translation_vector_from_Z_to_T_minus_T": [str(v[0]), str(v[1])],
            "set_equality_Z_equals_TT_plus_v": bool(set_eq),
            "difference_body_equals_T_plus_negT": bool(set_eq_mink),
            "support_identity_h_Z_equals_h_TT_plus_w_dot_v": bool(support_identity),
            "support_identity_h_T_plus_h_negT_equals_width": bool(width_identity),
            "edge_length_sum": str(edge_sum),
            "perimeter": str(perim),
            "half_perimeter": str(half_perim),
            "perimeter_identity_ok": bool(perim_ok),
            "triangle_bound_forces_equality_arithmetic_ok": bool(logical_ok),
        }
        if tri["name"] == "right_3_4_5":
            row["C3"] = str(support_harmonic_cos_integral(T, 3))
            row["C5"] = str(support_harmonic_cos_integral(T, 5))
            row["C7"] = str(support_harmonic_cos_integral(T, 7))
            row["C9"] = str(support_harmonic_cos_integral(T, 9))
            row["C11"] = str(support_harmonic_cos_integral(T, 11))
            row["C3_reflected"] = str(support_harmonic_cos_integral(Tneg, 3))
            row["S3"] = str(support_harmonic_sin_integral(T, 3))
            row["S5"] = str(support_harmonic_sin_integral(T, 5))
            # f_eps for eps=1/2 (positive measure): W2=6, C3=18/25.
            f_half_T = half_perim + F(1, 2) * support_harmonic_cos_integral(T, 3)
            f_half_negT = half_perim + F(1, 2) * support_harmonic_cos_integral(Tneg, 3)
            row["f_eps_half_T"] = str(f_half_T)
            row["f_eps_half_negT"] = str(f_half_negT)
            row["f_eps_half_sum_equals_perimeter"] = bool(f_half_T + f_half_negT == perim)
            row["triangle_bound_violated_by_half_T"] = bool(f_half_T > half_perim)
            # f_eps on scaled inner triangle to exhibit monotonicity sample.
            K_inner = convex_hull_2d([pt(0, 0), pt(F(3, 2), 0), pt(0, 2)])
            C3_inner = support_harmonic_cos_integral(K_inner, 3)
            row["C3_scaled_half_triangle"] = str(C3_inner)
            row["f_eps_half_inner_triangle"] = str(
                half_perimeter(K_inner) + F(1, 2) * C3_inner
            )
        all_pass = all_pass and all(
            row[k] for k in (
                "set_equality_Z_equals_TT_plus_v",
                "difference_body_equals_T_plus_negT",
                "support_identity_h_Z_equals_h_TT_plus_w_dot_v",
                "support_identity_h_T_plus_h_negT_equals_width",
                "perimeter_identity_ok",
                "triangle_bound_forces_equality_arithmetic_ok",
            )
        )
        rows.append(row)

    # 3-4-5 expected table from Round 16 (independent recomputation).
    t345 = next(r for r in rows if r["name"] == "right_3_4_5")
    expected = {
        "C3": F(18, 25), "C5": F(234, 625), "C7": F(1638, 15625),
        "C9": F(-9954, 1953125), "C11": F(203346, 48828125),
        "S3": F(-24, 25), "S5": F(88, 625),
    }
    expected_match = all(F(t345[k]) == v for k, v in expected.items())

    return {
        "status": "proved_verified",
        "hypotheses": {
            "f_domain": "nonempty compact convex subsets of R^2",
            "A1": "translation invariance f(K+t)=f(K)",
            "A2": "Minkowski additivity f(K+L)=f(K)+f(L)",
            "A5": "segment law f([x,y])=|x-y|",
            "triangle_bound": "f(conv{a,b,c}) <= (|a-b|+|b-c|+|c-a|)/2 for all triples/placements",
            "extension": "Hausdorff continuity (A3) or inclusion monotonicity (A6) for bodies beyond polygons; not needed for polygon/triangle equality",
        },
        "steps": [
            {
                "id": "F1_difference_body_segment_sum",
                "status": "proved",
                "statement": "For T=conv{p0,p1,p2} and u=p1-p0, v=p2-p0, Z=[0,u]+[0,v]+[0,v-u] equals (T-T)+v exactly, so f(Z)=f(T-T)=f(T)+f(-T).",
                "proof": "Support identity: for x=u.w, y=v.w, h_Z(w)=max(0,x)+max(0,y)+max(0,y-x)=width_T(w)+y=h_{T-T}(w)+w.v; equality of support functions on S^1 gives set equality. Cases (x>=0,y>=0), (x<=0,y<=0), (x>=0,y<=0), (x<=0,y>=0) checked exhaustively. Degenerate collinear triangles included.",
            },
            {
                "id": "F2_perimeter_value",
                "status": "proved",
                "statement": "f(T)+f(-T)=f(T-T)=|u|+|v|+|v-u|=perimeter(T).",
                "proof": "A2 gives f(T)+f(-T)=f(T+(-T)); A1 gives f(Z)=f(Z-v)=f(T-T); A2 and A5 over the three segments give |u|+|v|+|v-u|. For nondegenerate T this is the usual perimeter; for collinear T it is twice the diameter, i.e. the Cauchy perimeter of the segment.",
            },
            {
                "id": "F3_triangle_bound_equality",
                "status": "proved",
                "statement": "If f(T)<=perimeter(T)/2 and f(-T)<=perimeter(T)/2 for every planar triangle, then f(T)=f(-T)=perimeter(T)/2 = W_2(T).",
                "proof": "Sum of the two upper bounds is perimeter(T), which equals f(T)+f(-T) by F2; hence both inequalities are equalities. Applied to -T as well (bound is universal in placements).",
            },
            {
                "id": "F4_convex_union_valuation",
                "status": "proved",
                "statement": "If K,D nonempty compact convex with K∪D convex (so A=K∪D=conv(K∪D)) and B=K∩D, then A+B=K+D and h_A+h_B=h_K+h_D; equivalently h_A=max(h_K,h_D), h_B=min(h_K,h_D).",
                "proof": "Inclusion K+B ⊆ K+D and D+B ⊆ K+D gives A+B ⊆ K+D. Conversely, for k∈K,d∈D: if k∈D or d∈K, write x=k+d with the other point in B and one in A. Otherwise k∈K\\D, d∈D\\K; convexity of A puts [k,d]⊆A. The closed sets {t:p(t)∈K} and {t:p(t)∈D} cover [0,1], so some b=p(t0)∈K∩D; then a=p(1-t0)=t0 k+(1-t0)d? More precisely p(t0)=(1-t0)k+t0 d=b and a=(1-t0)d+t0 k is the reflected convex combination on [k,d]⊆A; a+b=k+d. Hence K+D⊆A+B. Support functions turn set equality into h_A+h_B=h_K+h_D. Edge cases: nested K⊆D (B=K, A=D) trivial; segment intersection, collinear segments, point inside a body, identical bodies all covered by the same argument.",
            },
            {
                "id": "F5_triangulation_induction",
                "status": "proved",
                "statement": "For every convex polygon P, f(P)=W_2(P): fan triangulation plus F4 cancels internal diagonals once.",
                "proof": "Fan P=conv{v0,...,v_{m-1}} into triangles T_k=conv{v0,v_k,v_{k+1}}. Each P_k=conv{v0,...,v_{k+1}} is convex, P_k=P_{k-1}∪T_k with intersection the segment [v0,v_k]. F4 gives f(P_k)+f([v0,v_k])=f(P_{k-1})+f(T_k). Summing and using segment law, each internal diagonal occurs in two triangle half-perimeters and is subtracted once; boundary edges occur once, so f(P)=(1/2)perimeter(P).",
            },
            {
                "id": "F6_hausdorff_extension",
                "status": "proved",
                "statement": "Under A6 inclusion monotonicity, f is Lipschitz in Hausdorff distance with constant f(B) for the unit disk B; under (A1,A2,A5) plus continuity A3, monotone? no: continuity is assumed directly. In either case f=W_2 on all nonempty compact convex planar bodies.",
                "proof": "A6+A2: {0}⊆K gives f≥0; h_{K+delta B}=h_K+delta; monotonicity yields |f(K)-f(L)|<=f(B)d_H(K,L). A3 alone is assumed as Hausdorff continuity. Approximate any compact convex K by inscribed polygons P_n from an epsilon-net: d_H(P_n,K)->0; W_2 is continuous with |W_2(K)-W_2(L)|<=pi d_H(K,L); pass to the limit using F5.",
            },
        ],
        "weakest_sufficient_hypotheses": {
            "for_triangles_and_polygons": ["A1 translation invariance", "A2 Minkowski additivity", "A5 segment law", "universal triangle bound f(T)<=W_2(T) for all planar triangles/placements"],
            "for_all_compact_convex_bodies": "add Hausdorff continuity A3, or inclusion monotonicity A6 (which implies A3 and Lipschitz); monotonicity is not used in F1-F5 and is not needed for polygon equality",
            "not_needed": ["central reflection invariance", "rotation invariance", "joint convexity", "four-point axioms", "positive homogeneity (derivable)"],
            "monotonicity_relation": "A6 is stronger than A3; A3 alone suffices for extension if assumed as a hypothesis; A6 gives an explicit Lipschitz constant f(B)",
        },
        "exact_checks": {
            "triangles": rows,
            "all_pass": bool(all_pass),
            "round16_3_4_5_odd_harmonics_independently_reproduced": bool(expected_match),
            "counterexample_positive_measure_eps_half_violates_triangle_bound": bool(
                t345.get("triangle_bound_violated_by_half_T")
            ),
        },
    }


# ---------------------------------------------------------------------------
# Workstream 1b: convex-union identity exact checks
# ---------------------------------------------------------------------------

def convex_union_checks():
    directions = [fr(w) for w in [
        (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (1, -1),
        (-1, -1), (3, 4), (-4, 3), (4, 3), (-3, 4), (2, 5), (-5, 2),
    ]]
    cases = []
    # (1) 3x4 rectangle split by vertical line x=3/2
    rect34 = [pt(0, 0), pt(3, 0), pt(3, 4), pt(0, 4)]
    K, D = split_polygon_by_line(rect34, 2, 0, 3)
    B = poly_intersection_convex(K, D)
    cases.append(("rect_split_vertical_x_3_2", K, D, convex_hull_2d(K + D), B))
    # (2) 3x4 rectangle split by diagonal through (0,0)-(3,4): 4x-3y=0
    K, D = split_polygon_by_line(rect34, 4, -3, 0)
    B = poly_intersection_convex(K, D)
    cases.append(("rect_split_diagonal_3_4_5", K, D, convex_hull_2d(K + D), B))
    # (3) triangle 4-4-? split by x+y=2
    tri_big = [pt(0, 0), pt(4, 0), pt(0, 4)]
    K, D = split_polygon_by_line(tri_big, 1, 1, 2)
    B = poly_intersection_convex(K, D)
    cases.append(("triangle_split_x_plus_y_2", K, D, convex_hull_2d(K + D), B))
    # (4) nested: identical 3-4-5 triangle
    tri345 = [pt(0, 0), pt(3, 0), pt(0, 4)]
    cases.append(("identical_triangle", tri345, tri345, tri345, tri345))
    # (5) point inside rectangle
    P = [pt(1, 1)]
    cases.append(("point_inside_rectangle", P, rect34, rect34, P))
    # (6) segment inside rectangle (endpoint on boundary)
    S = [pt(1, 0), pt(2, 0)]
    cases.append(("segment_inside_rectangle", S, rect34, rect34, S))
    # (7) collinear overlapping segments
    S1 = [pt(0, 0), pt(2, 0)]
    S2 = [pt(1, 0), pt(3, 0)]
    cases.append(("collinear_overlapping_segments", S1, S2, [pt(0, 0), pt(3, 0)], [pt(1, 0), pt(2, 0)]))
    # (8) nested inner triangle strictly inside 3-4-5 triangle
    inner = [pt(F(1, 2), F(1, 2)), pt(F(3, 2), F(1, 2)), pt(F(1, 2), 1)]
    cases.append(("nested_inner_triangle", inner, tri345, tri345, inner))

    rows = []
    all_pass = True
    for name, K, D, A, B in cases:
        # Ensure A is convex hull of union; for constructed cases A given is convex.
        A_calc = convex_hull_2d(K + D)
        A_ok = poly_equal(A, A_calc) if (len(A) >= 1) else False
        hA_plus_hB = all(
            poly_support(A, w) + poly_support(B, w)
            == poly_support(K, w) + poly_support(D, w) for w in directions
        )
        hA_max = all(poly_support(A, w) == max(poly_support(K, w), poly_support(D, w)) for w in directions)
        hB_min = all(poly_support(B, w) == min(poly_support(K, w), poly_support(D, w)) for w in directions)
        AB = poly_minkowski_sum(A, B)
        KD = poly_minkowski_sum(K, D)
        set_eq = poly_equal(AB, KD)
        assert A_ok, f"A not convex hull for {name}"
        ok = hA_plus_hB and hA_max and hB_min and set_eq
        all_pass = all_pass and ok
        rows.append({
            "name": name,
            "K_vertices": [[str(x), str(y)] for x, y in K],
            "D_vertices": [[str(x), str(y)] for x, y in D],
            "A_vertices": [[str(x), str(y)] for x, y in A],
            "B_vertices": [[str(x), str(y)] for x, y in B],
            "A_equals_conv_K_union_D": bool(A_ok),
            "hA_plus_hB_equals_hK_plus_hD": bool(hA_plus_hB),
            "hA_equals_max": bool(hA_max),
            "hD_min_identity": bool(hB_min),
            "A_plus_B_equals_K_plus_D": bool(set_eq),
            "pass": bool(ok),
        })
    return {"status": "proved", "rows": rows, "all_pass": bool(all_pass), "directions_checked": len(directions)}


# ---------------------------------------------------------------------------
# Workstream 1c: triangulation induction checks
# ---------------------------------------------------------------------------

def triangulation_checks():
    rows = []
    all_pass = True
    for w, h in [(3, 4), (5, 12), (8, 15)]:
        rect = [pt(0, 0), pt(w, 0), pt(w, h), pt(0, h)]
        T1 = [pt(0, 0), pt(w, 0), pt(w, h)]
        T2 = [pt(0, 0), pt(w, h), pt(0, h)]
        diag_len = exact_sqrt_frac(F(w * w + h * h))
        W2 = half_perimeter(rect)
        sum_T = half_perimeter(T1) + half_perimeter(T2)
        lhs = sum_T - diag_len
        ok = lhs == W2
        # Same triangulation formula for f_eps = W2 + eps*C3 integral (eps=1/2).
        I3_rect = support_harmonic_cos_integral(rect, 3)
        I3_T1 = support_harmonic_cos_integral(T1, 3)
        I3_T2 = support_harmonic_cos_integral(T2, 3)
        odd_ok = I3_rect == I3_T1 + I3_T2  # segment diagonal has I3=0
        f_lhs = (half_perimeter(T1) + F(1, 2) * I3_T1) + (half_perimeter(T2) + F(1, 2) * I3_T2) - diag_len
        f_rhs = W2 + F(1, 2) * I3_rect
        f_ok = f_lhs == f_rhs
        all_pass = all_pass and ok and odd_ok and f_ok
        rows.append({
            "rectangle_width": w,
            "rectangle_height": h,
            "diagonal_length": str(diag_len),
            "W2_rectangle": str(W2),
            "sum_triangle_half_perimeters_minus_diagonal": str(lhs),
            "triangulation_identity_ok": bool(ok),
            "C3_rectangle": str(I3_rect),
            "C3_triangles_sum": str(I3_T1 + I3_T2),
            "odd_mode_valuation_identity_ok": bool(odd_ok),
            "f_eps_half_triangulation_identity_ok": bool(f_ok),
        })
    return {"status": "proved", "rows": rows, "all_pass": bool(all_pass)}


# ---------------------------------------------------------------------------
# Workstream 1d: Hausdorff continuity / Lipschitz exact checks
# ---------------------------------------------------------------------------

def hausdorff_checks():
    rows = []
    all_pass = True
    for w1, h, w2 in [(3, 4, 5), (3, 4, F(7, 2)), (5, 12, 13)]:
        K = [pt(0, 0), pt(w1, 0), pt(w1, h), pt(0, h)]
        L = [pt(0, 0), pt(w2, 0), pt(w2, h), pt(0, h)]
        WK = half_perimeter(K)
        WL = half_perimeter(L)
        dH = abs(F(w2) - F(w1))  # nested rectangles differing only in width
        assert (F(w2) >= F(w1))
        lip_with_pi_ok = abs(WK - WL) <= dH  # actual W2 is 1-Lipschitz (pi bound trivially)
        # Square-bound-body proof inequality: K subset L+delta B_sq if d_H<=delta.
        # For delta = dH, L + delta [-1,1]^2 has width w2+2delta, height h+2delta; W2 adds 4 delta.
        L_plus = poly_minkowski_sum(L, [pt(-dH, -dH), pt(dH, -dH), pt(dH, dH), pt(-dH, dH)])
        added = half_perimeter(L_plus) - WL
        storage_ok = added == 4 * dH
        monotone_ineq_ok = WK <= WL + 4 * dH
        ok = lip_with_pi_ok and storage_ok and monotone_ineq_ok
        all_pass = all_pass and ok
        rows.append({
            "w1": str(w1), "w2": str(w2), "h": str(h),
            "W2_K": str(WK), "W2_L": str(WL),
            "hausdorff_distance_euclidean": str(dH),
            "abs_W2_difference": str(abs(WK - WL)),
            "equals_distance": bool(abs(WK - WL) == dH),
            "W2_added_by_delta_square": str(added),
            "lipschitz_with_square_body_constant_4_ok": bool(monotone_ineq_ok),
            "pass": bool(ok),
        })
    return {
        "status": "proved",
        "lipschitz_proof": "A6 monotonicity with B=[-1,1]^2 (W2(B)=4): if d_H(K,L)<=delta then K subseteq L+delta B_euclid subseteq L+delta B_sq, hence W2(K)<=W2(L+delta B_sq)=W2(L)+4 delta. Exact checks below.",
        "rows": rows,
        "all_pass": bool(all_pass),
    }


# ---------------------------------------------------------------------------
# Workstream 1e: higher-dimensional status / obstruction
# ---------------------------------------------------------------------------

def higher_dim_checks():
    # Regular tetrahedron embedded in R^3.
    T = [(ONE, ONE, ONE), (ONE, -ONE, -ONE), (-ONE, ONE, -ONE), (-ONE, -ONE, ONE)]
    diffs = sorted(set((a[0] - b[0], a[1] - b[1], a[2] - b[2]) for a in T for b in T))
    n = (ONE, ONE, ONE)
    vals = [x[0] + x[1] + x[2] for x in diffs]
    max_val = max(vals)
    min_val = min(vals)
    face = [d for d in diffs if d[0] + d[1] + d[2] == max_val]
    # face should be three affinely independent vertices
    face_is_triangle = len(face) == 3
    f0, f1, f2 = face
    e1 = (f1[0] - f0[0], f1[1] - f0[1], f1[2] - f0[2])
    e2 = (f2[0] - f0[0], f2[1] - f0[1], f2[2] - f0[2])
    cr = cross3(e1, e2)
    affinely_independent = any(c != 0 for c in cr)
    centroid = ((f0[0] + f1[0] + f2[0]) / 3, (f0[1] + f1[1] + f2[1]) / 3, (f0[2] + f1[2] + f2[2]) / 3)
    reflected = (2 * centroid[0] - f0[0], 2 * centroid[1] - f0[1], 2 * centroid[2] - f0[2])
    centrally_symmetric_triangle = reflected in face
    return {
        "status": "proved_obstruction_to_direct_generalization",
        "superseded_by": "round17_higherdim: all-dimensional theorem f=W_2 for n>=2 under A1,A2,A5,TB+HL/A6 (tetrahedral non-zonotope fact remains only an obstruction to the direct segment-decomposition proof route)",
        "planar_subspace_theorem": {
            "status": "proved",
            "statement": "For every affine 2-plane P in R^n, the restriction of f to compact convex subsets of P satisfies A1,A2,A5, monotonicity/continuity and the planar triple bound; by the planar theorem f(K)=half_perimeter_P(K) for every compact convex K contained in P.",
        },
        "difference_body_non_zonotope_obstruction": {
            "status": "proved",
            "tetrahedron_vertices": [[str(c) for c in v] for v in T],
            "difference_body_distinct_vertices": [[str(c) for c in v] for v in diffs],
            "direction_n": [str(c) for c in n],
            "support_max": str(max_val),
            "support_min": str(min_val),
            "exposed_face_vertices": [[str(c) for c in v] for v in face],
            "exposed_face_is_triangle": bool(face_is_triangle),
            "face_affinely_independent": bool(affinely_independent),
            "triangle_centroid": [str(c) for c in centroid],
            "reflection_of_first_vertex_through_centroid": [str(c) for c in reflected],
            "face_centrally_symmetric": bool(centrally_symmetric_triangle),
            "conclusion": "The difference body T-T of a tetrahedron is a cuboctahedron; its exposed face in direction (1,1,1) is a non-centrally-symmetric triangle. Every face of a zonotope is a zonotope and hence centrally symmetric, so T-T is not a zonotope and cannot be a Minkowski sum of segments. Thus the planar 3-segment identity F1 has no 3D analogue, and a tetrahedron cannot be triangulated internally by 2D triangles.",
        },
        "what_triangle_bounds_force": {
            "proved": "Planar restriction value f=half_perimeter_P on every planar compact convex body in every 2-plane.",
            "not_proved_by_this_proof": "Determination of f on genuinely 3D bodies (e.g. tetrahedra) from triangle bounds alone by the proposed proof; the tetrahedron obstruction shows the planar proof does not extend as written.",
            "superseded_by_round17_higherdim": "Post-Wave-1 lane round17_higherdim proves the all-dimensional theorem f=W_2 for every n>=2 under A1,A2,A5,TB+HL/A6 using signed-support representation, cosine/Funk injectivity on even measures and hyperplane moments; the earlier open/conditional 3D status is superseded. The tetrahedral non-zonotope obstruction remains only against the direct segment-decomposition proof.",
            "priority_note": "Planar-subspace restriction is elementary; the direct 3-segment difference-body route is genuinely 2D (edges of a triangle sum to zero).",
        },
    }


# ---------------------------------------------------------------------------
# Workstream 2: d=25 overclaim correction and actual threshold bounds
# ---------------------------------------------------------------------------

def d25_checks():
    def g(d):
        return d ** 3 - 27 * (d - 1) ** 2

    scan = {str(d): str(g(d)) for d in range(2, 65)}
    first_positive = min(d for d in range(2, 200) if g(d) > 0)
    all_from_25 = all(g(d) > 0 for d in range(25, 65))
    none_2_24 = all(g(d) <= 0 for d in range(2, 25))
    # monotonic difference g(d+1)-g(d) = 3d^2 - 51d + 28
    diff_poly = {str(d): str(3 * d * d - 51 * d + 28) for d in [16, 17, 18, 20, 25]}
    monotone_positive_ge_17 = all(3 * d * d - 51 * d + 28 > 0 for d in range(17, 65))
    # actual price threshold bounds table
    rows = []
    for d in list(range(2, 31)):
        ratio = F(d ** 3, 27 * (d - 1) ** 2)
        cert_sep = ratio > 1
        # lower bound max(1, log2(d-1)) < (3/2)log2 d iff (d-1)^2 < d^3 and 4 < d^3
        lower_below_PY = (d - 1) ** 2 < d ** 3 and 4 < d ** 3
        rows.append({
            "d": d,
            "g_d": str(g(d)),
            "cube_over_27_square": str(ratio),
            "upper_bound_certificate_separates": bool(cert_sep),
            "lower_bound_strictly_below_PY": bool(lower_below_PY),
            "PY_exact_wire": f"(3/2) log2({d})",
            "PU_lower_bound": f"max(1, log2({d-1}))",
            "PU_upper_bound": f"(1/2) log2({27 * (d - 1) ** 2})",
            "status": "strict_separation_certified" if cert_sep else "bounds_inconclusive_open",
        })
    # exact decimal support only (not central)
    decimal_support = {
        "d_values": [2, 3, 4, 24, 25],
        "PY_over_PU_upper_gap_bits": {},
    }
    for d in decimal_support["d_values"]:
        PY = 1.5 * math.log2(d)
        UB = 0.5 * math.log2(27 * (d - 1) ** 2)
        LB = max(1.0, math.log2(d - 1) if d > 1 else 0.0)
        decimal_support["PY_over_PU_upper_gap_bits"][str(d)] = {
            "PY_decimal_support_only": f"{PY:.15f}",
            "PU_upper_decimal_support_only": f"{UB:.15f}",
            "PU_lower_decimal_support_only": f"{LB:.15f}",
            "certificate_gap_PY_minus_UB_decimal_support_only": f"{PY - UB:.15f}",
        }
    # d=3 exact spectral coincidence
    d3 = {}
    for name, entries in [("Y_3", make_Y_d(3)), ("U_3", make_U_d(3))]:
        d3[name] = normalized_gram_diagonal(entries, 3)
    d3_equal = d3["Y_3"]["normalized_diagonal"] == d3["U_3"]["normalized_diagonal"]
    return {
        "status": "corrected_scope",
        "claim": "d^3 > 27(d-1)^2 is a sufficient inequality for the wire-upper-bound certificate proving H_E(Y_d)>H_E(U_d); its first integer solution is d=25. It is NOT proof of the actual first tensor-price separation threshold.",
        "inequality_analysis": {
            "first_integer_d_with_g_positive": first_positive,
            "g_25": str(g(25)),
            "g_24": str(g(24)),
            "g_23": str(g(23)),
            "all_d_25_to_64_positive": bool(all_from_25),
            "all_d_2_to_24_nonpositive": bool(none_2_24),
            "g_d_values_2_to_30": {k: v for k, v in scan.items() if int(k) <= 30},
            "g_d_values_2_to_64": scan,
            "monotonicity_difference_values": diff_poly,
            "monotonicity_positive_for_all_d_ge_17_checked_to_64": bool(monotone_positive_ge_17),
            "monotonicity_formula": "g(d+1)-g(d)=3d^2-51d+28; positive for d>=17 (positive root ~16.43); g(25)=73>0",
        },
        "actual_threshold_bounds": {
            "conditional_premises": [
                "source Euclidean flat law Theorem 1.1/5.3 (preprint) gives H_E(Y_d)=(3/2)log2 d on the unit equilateral triangle",
                "source ordinary-sum upper bound H(sum_i T_i) <= W log2 sum_i 2^{H(T_i)/W} gives H_E(U_d) <= (3/2)log2 3 + log2(d-1)",
                "restriction monotonicity gives lower bound H_E(U_d) >= P(T_BC)=log2(d-1) (project party A onto |0>) and >=1 for d=2 (extract EPR pair from W_2; indeed P(U_d)>=P(W_2)>=1 for all d>=2)",
            ],
            "PY_lower_exact": "H_E(Y_d) = (3/2) log2 d",
            "PU_lower_bound": "max(1, log2(d-1))",
            "PU_upper_bound": "(1/2) log2(27 (d-1)^2) = (3/2) log2 3 + log2(d-1)",
            "strict_separation_certified_iff": "d^3 > 27(d-1)^2, first integer d=25",
            "certified_range": "all integer d>=25",
            "inconclusive_range": "2<=d<=24",
            "lower_bound_never_rules_out_separation": "For every d>=2, max(1,log2(d-1)) < (3/2)log2 d (equiv. (d-1)^2<d^3 and 4<d^3), so the rigorous lower bound always lies strictly below H_E(Y_d).",
            "actual_first_separation_threshold": "open; not proved to be 25; could be any integer in {2,...,24} or 25; d=3 unresolved",
            "rows_d_2_to_30": rows,
            "d3_spectral_coincidence": {
                "Y_3_gram": d3["Y_3"],
                "U_3_gram": d3["U_3"],
                "normalized_bipartite_spectra_equal": bool(d3_equal),
                "entropy_both_bits": "log2 3",
                "price_bounds": "H_E(Y_3)=(3/2)log2 3; 1 <= H_E(U_3) <= (3/2)log2 3 + 1; open",
                "note": "At d=3 all labeled party bipartitions of the 3-party tensors have identical normalized spectrum (1/3,1/3,1/3), so d=3 is a direct test case for the central Round-17 spectrum-determination question.",
            },
        },
        "decimal_support": decimal_support,
    }


# ---------------------------------------------------------------------------
# Workstream 3: entropy audit
# ---------------------------------------------------------------------------

def entropy_audit():
    # Exact sign proof: H(Y_d)-H(U_d) = (1/3) log2(4 d^3 / (27(d-1)^2)).
    # Sign equals sign of (d-3)^2 (4d-3), exact factorisation.
    factor_checked = {}
    for d in range(2, 31):
        lhs = 4 * d ** 3 - 27 * (d - 1) ** 2
        rhs = (d - 3) ** 2 * (4 * d - 3)
        factor_checked[str(d)] = {"poly": lhs, "factored": rhs, "equal": lhs == rhs}
    all_factor_ok = all(v["equal"] for v in factor_checked.values())

    # d=2
    U2_spectrum = [F(1, 3), F(2, 3)]
    Y2_spectrum = [F(1, 2), F(1, 2)]
    exact_less_than_one = 27 < 32  # log2 3 - 2/3 < 1 <=> 3 < 2^(5/3) <=> 27<32
    # general normalized spectra from Gram diagonals for d=2..6
    gram_rows = []
    spectra_rows = []
    for d in range(2, 7):
        y = normalized_gram_diagonal(make_Y_d(d), d)
        u = normalized_gram_diagonal(make_U_d(d), d)
        spectra_rows.append({
            "d": d,
            "Y_normalized_spectrum": y["normalized_diagonal"],
            "U_normalized_spectrum": u["normalized_diagonal"],
            "spectra_equal": y["normalized_diagonal"] == u["normalized_diagonal"],
            "formula_check": all(
                F(x) == F(1, 3) if i == 0 else F(x) == F(2, 3 * (d - 1))
                for i, x in enumerate(u["normalized_diagonal"])
            ),
        })
    # uniform maximization check on exact rational examples
    # H(p) <= log2 d for p=(1/3,2/3), d=2: 27<32; p=(1/3,1/3,1/3) equality.
    uniform_rows = [
        {"distribution": [str(F(1, 2)), str(F(1, 2))], "dimension": 2, "entropy": "1", "equals_log2_dim": True},
        {"distribution": [str(F(1, 3)), str(F(2, 3))], "dimension": 2, "entropy": "log2 3 - 2/3", "less_than_log2_dim": bool(exact_less_than_one)},
        {"distribution": [str(F(1, 3)), str(F(1, 3)), str(F(1, 3))], "dimension": 3, "entropy": "log2 3", "equals_log2_dim": True},
    ]
    return {
        "status": "corrected_and_audited",
        "normalization": "Von Neumann entropy base 2 of rho_A = Tr_{A^c}|T><T|/<T,T>; normalized squared Schmidt spectrum sums to 1. Quantum entropy equals log2(flattening rank) ONLY when the spectrum is flat (uniform).",
        "U2": {
            "normalized_squared_schmidt_spectrum": [str(x) for x in U2_spectrum],
            "entropy_exact_symbolic": "log2 3 - 2/3",
            "equals_1_bit_exact_check": "27 < 32 (cube both sides of 3 < 2^(5/3))",
            "less_than_1_bit": bool(exact_less_than_one),
            "entropy_decimal_support_only": f"{math.log2(3) - 2.0 / 3.0:.15f}",
            "Y2_spectrum": [str(x) for x in Y2_spectrum],
            "Y2_entropy_bits_exact": "1",
            "difference_Y2_minus_U2_decimal_support_only": f"{1.0 - (math.log2(3) - 2.0 / 3.0):.15f}",
            "note": "U_2 is the 3-qubit W tensor; its entropy is ~0.9182958340544896 bits, strictly less than 1 bit of Y_2 (GHZ_2). Round-16 round16_separations/notes.md line 183-184 erroneously said U_2 has larger entropy; corrected here.",
        },
        "general_d": {
            "Y_d_normalized_spectrum": "(1/d repeated d times)",
            "U_d_normalized_spectrum": "(1/3, 2/(3(d-1)) repeated d-1 times)",
            "HY_formula": "log2 d",
            "HU_formula": "log2 3 - 2/3 + (2/3) log2(d-1)",
            "difference_HY_minus_HU": "(1/3) log2(4 d^3 / (27(d-1)^2))",
            "difference_sign_exact": "sign of 4 d^3 - 27(d-1)^2 = (d-3)^2(4d-3); strictly positive for every integer d>=2 except d=3 where both spectra are uniform (1/3,1/3,1/3) and entropy is log2 3",
            "asymptotic_large_d": "H(Y_d)-H(U_d) = (1/3)log2 d - (log2 3 - 2/3) + o(1); so U_d has smaller entropy; leading deficit ~(1/3)log2 d",
            "factorisation_checks_2_to_30": factor_checked,
            "factorisation_all_ok": bool(all_factor_ok),
            "spectra_rows_d_2_to_6": spectra_rows,
        },
        "uniform_maximizes_entropy": {
            "status": "proved",
            "statement": "For any probability vector p on d outcomes, H(p) <= log2 d with equality iff p is uniform. Proof: Jensen on the strictly concave log or Gibbs inequality D_KL(p||u) = log2 d - H(p) >= 0, equality iff p=u.",
            "examples": uniform_rows,
        },
        "audit_findings": {
            "erroneous_round16_statement": "experiments/round16_separations/notes.md lines 183-184: 'd=2: U_2 has larger entropy' is false; U_2 has strictly smaller entropy (0.918296 < 1).",
            "correct_round16_statements_preserved": [
                "Experiments/round16_separations/notes.md lines 178-188: spectra coincide only at d=3; U_d smaller for large d ~(1/3)log2 d; full spectra/entropy separate for d != 3.",
                "report_round16.md lines 70,99,203: no directional entropy error found; Δ_4/M_2 flat 1/4 entropy 2 bits correct; Y_d/U_d entropy differ for d!=3 correct.",
                "GOAL_SPEC.md G11 has no erroneous U_2 entropy comparison; any added summary must use H(U_2)=log2 3-2/3<1=H(Y_2).",
            ],
            "no_one_bit_U2_claim_found_in_round16_text": True,
        },
    }


# ---------------------------------------------------------------------------
# Workstream 4: functional classification / signed Radon hypotheses audit
# ---------------------------------------------------------------------------

def functional_audit():
    # Recompute the 3-4-5 triangle exact C3 and f_eps values for counterexamples.
    T = convex_hull_2d([pt(0, 0), pt(3, 0), pt(0, 4)])
    Tneg = convex_hull_2d([(-3, 0), (0, -4), (0, 0)])
    W2 = half_perimeter(T)
    C3 = support_harmonic_cos_integral(T, 3)
    C3neg = support_harmonic_cos_integral(Tneg, 3)
    eps = F(9, 1)
    f_eps_negT = W2 + eps * C3neg
    # negative point/body monotonicity failure: point inside -T has f=0 > f(-T)
    point_inside = [pt(0, 0)]  # a vertex of -T, hence inside -T; singleton value 0
    # Instead use any point p in -T; singleton has f=0 and monotonicity p subset -T requires 0<=f(-T).
    density_min = F(1, 2) - eps  # cos3theta=-1
    # Atomic Round-16 witness row 05 exact recomputation:
    atomic_vectors = [pt(1, 0), pt(0, 1), pt(-1, -1)]
    F_nu_T = sum(poly_support(T, v) - poly_support(T, (-v[0], -v[1])) for v in atomic_vectors)
    F_nu_negT = -F_nu_T
    # Segment law: h_segment odd part integrates to 0; check segment [(0,0),(3,4)] support differences
    seg = [pt(0, 0), pt(3, 4)]
    F_nu_seg = sum(poly_support(seg, v) - poly_support(seg, (-v[0], -v[1])) for v in atomic_vectors)
    # Support-function curvature control witness (inside the cone): h_n(t)=2+(1/n^2)cos(nt)
    # has h_n''+h_n = 2-(1-1/n^2)cos(nt) >= 1 > 0 for n>=2, converges uniformly to 2,
    # while curvature amplitude does not vanish. It is a valid support function, so it
    # witnesses failure of sup-norm control of curvature, NOT empty interior of the cone.
    gap_witness = []
    outside_witness = []
    for n in [2, 3, 5, 10, 100]:
        sup_diff = F(1, n * n)
        min_curv = F(2) - (F(1) - F(1, n * n))
        gap_witness.append({
            "n": n,
            "sup_norm_h_n_minus_constant_2": str(sup_diff),
            "min_of_h_plus_h_second_derivative": str(min_curv),
            "is_support_function": bool(min_curv > 0),
            "role": "curvature_noncontrol_witness_inside_cone",
        })
        # Explicit outside-the-cone witness: g_n(t)=2+(3/n^2)cos(nt) has
        # g_n''+g_n = 2-3(1-1/n^2)cos(nt), whose minimum at cos(nt)=1 is -1+3/n^2 < 0.
        sup_g = F(3, n * n)
        min_g = F(-1) + F(3, n * n)
        outside_witness.append({
            "n": n,
            "sup_norm_g_n_minus_constant_2": str(sup_g),
            "min_of_g_plus_g_second_derivative": str(min_g),
            "is_support_function": bool(min_g > 0),
            "role": "outside_support_cone_witness",
        })
    return {
        "status": "audited_exact_hypotheses",
        "repaired_theorem": {
            "label": "proved",
            "hypotheses": [
                "(A1) translation invariance f(K+t)=f(K)",
                "(A2) Minkowski additivity f(K+L)=f(K)+f(L)",
                "(A5) segment law f([x,y])=|x-y| for all segments",
                "one of: (HL) Lipschitz on support-function span: exists C<infinity with |f(K)-f(L)| <= C ||h_K-h_L||_infinity for all compact convex K,L; OR (A6) inclusion monotonicity K subseteq L => f(K)<=f(L), which implies (HL) with C=f(B) for any compact convex B (e.g. unit disk)",
            ],
            "conclusion": "There is a unique finite signed Radon measure mu on S^1 with zero barycentre int u dmu=0 such that f(K)=int h_K dmu for every nonempty compact convex K. The even part is forced to mu_e=(1/2)dtheta, so f=W_2+L_nu with nu=mu-mu_e odd and zero-barycentre. Positive homogeneity in degree 1 and Hausdorff continuity follow automatically; they do not have to be assumed separately. Uniqueness is uniqueness of the signed measure.",
            "converse": "Every finite signed Radon measure mu on S^1 with zero barycentre and even part mu_e=(1/2)dtheta defines f(K)=int h_K dmu satisfying A1,A2,A5 and (HL) with C=|mu|(S^1); it satisfies A3 (Hausdorff continuity) and A4 (positive homogeneity) automatically, and A6 (monotonicity) if and only if mu>=0. A signed mu with mu_e=(1/2)dtheta but mu not >=0 satisfies A1,A2,A3,A4,A5,(HL) but NOT A6.",
            "not_sufficient_by_this_proof": "Bare Hausdorff continuity (A3) on compact convex bodies is not shown by the support-function-span density argument to bound the linear functional on the sup-norm span. h_n=2+(1/n^2)cos(nt) is a valid support function (h_n''+h_n>=1>0) converging uniformly to the constant 2 while curvature amplitude does not vanish: it witnesses sup-norm non-control of curvature, NOT empty interior. An explicit outside-the-cone witness is g_n=2+(3/n^2)cos(nt), whose curvature minimum is -1+3/n^2<0 for n>=2 and sup-norm distance 3/n^2->0 from constant 2. Therefore A3 alone is a proof gap for the Riesz extension, not an established hypothesis for the representation theorem. Monotonicity A6 or explicit span-Lipschitz (HL) is the exact hypothesis used/proved.",
        },
        "proof_steps_and_roles": [
            {"step": "A1 gives zero barycentre after representation; A2 gives rational homogeneity and additivity; A5 pins even part via |cos| Fourier transform", "status": "proved"},
            {"step": "A6 => nonnegativity f>=0, f({0})=0, and Lipschitz |f(K)-f(L)|<=f(B)d_H(K,L)", "status": "proved"},
            {"step": "A2+A6/A3 => real positive homogeneity by rational scaling sandwich", "status": "proved"},
            {"step": "Support functions span dense in C(S^1): smooth g+C is a support function for C large because spherical curvature g''+g+C>=0, and constant C is support of CB", "status": "classical/reproved"},
            {"step": "Extend phi linearly to span; (HL) bounds it in sup norm; Riesz representation gives unique finite signed Radon mu", "status": "proved under HL (A6 sufficient), gap if only A3"},
            {"step": "Segment law pins even part mu_e=(1/2)dtheta using I_0=2, I_{2k}=(-1)^{k-1}2/(4k^2-1) !=0, odd coefficients vanish on even mu_e; I_1=pi/2 is killed by zero barycentre, not by |cos|", "status": "proved"},
            {"step": "Monotonicity iff mu>=0", "status": "proved"},
        ],
        "counterexamples": {
            "zero_barycentre_without_even_part": {
                "measure": "mu = cos(3 theta) dtheta",
                "zero_barycentre": True,
                "even_part": "0 != (1/2)dtheta",
                "segment_value": "0 != length for every nonzero segment",
                "status": "refutes zero-barycentre-only converse",
            },
            "signed_measure_with_correct_even_part_not_monotone": {
                "measure": "mu_9 = (1/2 + 9 cos(3 theta)) dtheta",
                "zero_barycentre": True,
                "even_part": "(1/2)dtheta",
                "segment_law": "holds (odd mode invisible to |cos|)",
                "C3_345_triangle": str(C3),
                "C3_345_reflected": str(C3neg),
                "W2_345": str(W2),
                "f_eps_on_reflected_triangle": str(f_eps_negT),
                "density_at_cos3theta_minus_1": str(density_min),
                "monotonicity_failure": "point subseteq (-T) has f(point)=0 > f(-T)=" + str(f_eps_negT),
                "status": "refutes converse with A6 unless mu>=0; also shows monotonicity is equivalent to mu>=0",
            },
            "round16_atomic_odd_witness_recomputed": {
                "measure": "nu = sum_{v in {(1,0),(0,1),(-1,-1)}} (delta_v - delta_{-v})",
                "F_nu_on_345_triangle": str(F_nu_T),
                "F_nu_on_reflected_triangle": str(F_nu_negT),
                "F_nu_on_segment_0_3_4": str(F_nu_seg),
                "status": "independently reproduces round16_invariants claim 05 witness",
            },
        },
        "proof_gap_witness_support_cone": gap_witness,
        "outside_support_cone_witness": outside_witness,
        "synthesis_corrections": [
            "Round-16 synthesis phrases 'continuous translation-invariant Minkowski-additive planar segment-law prices are exactly...' must add 'with monotonicity (or sup-norm Lipschitz on the support-function span)'.",
            "Converse must not silently include inclusion monotonicity for signed mu; monotonicity iff mu>=0.",
            "A3 continuity alone is not established as sufficient by this proof; do not weaken hypotheses silently.",
        ],
    }


# ---------------------------------------------------------------------------
# Correction matrix and source audit
# ---------------------------------------------------------------------------

def correction_matrix():
    entries = [
        # d=25 overclaim
        {"id": "CM-D25-01", "area": "d=25", "file": "report_round16.md", "location": "Sec.1 item 3 (line ~96)", "current": "Euclidean price separates strictly iff d^3>27(d-1)^2, exact threshold d=25 and all d>=25", "issue": "Treats sufficient upper-bound inequality as iff for actual tensor-price separation", "required_correction": "State: the wire-upper-bound certificate proves separation whenever d^3>27(d-1)^2; first integer d=25; actual first separation threshold is not determined and remains open for 2<=d<=24 (including d=3).", "severity": "major_overclaim"},
        {"id": "CM-D25-02", "area": "d=25", "file": "report_round16.md", "location": "Sec.2(b) (line ~202)", "current": "Euclidean price separates strictly iff d^3>27(d-1)^2, i.e. first at d=25 (and all d>=25...)", "issue": "Same iff overclaim in worked example", "required_correction": "Replace 'iff' by 'is certified by the upper bound whenever'; add open threshold below 25.", "severity": "major_overclaim"},
        {"id": "CM-D25-03", "area": "d=25", "file": "report_round16.md", "location": "Sec.3 bullet / Sec.6 (lines ~211,319)", "current": "diag_d/W_d exact threshold separation d=25; Y_d/U_d threshold d=25 through d=64", "issue": "Names inequality threshold as exact separation threshold", "required_correction": "Rename to 'upper-bound-certificate inequality threshold d=25'; record actual price threshold open.", "severity": "qualification"},
        {"id": "CM-D25-04", "area": "d=25", "file": "GOAL_SPEC.md", "location": "G11 guarantee line 198, g11-c4 line 205, P line 209, certificates line 211", "current": "diag_d/W_d exact rank-level separation threshold d=25 (all d>=25); threshold d^3>27(d-1)^2 (first d=25, all d>=25)", "issue": "Spec guarantees exact threshold d=25 as actual separation", "required_correction": "Change to 'upper-bound-certificate inequality d^3>27(d-1)^2, first integer d=25; actual tensor-price separation threshold open below 25, d=3 unresolved'.", "severity": "major_overclaim"},
        {"id": "CM-D25-05", "area": "d=25", "file": "STATUS.md", "location": "line 206", "current": "diag_d vs W_d rank-level separation iff d^3>27(d-1)^2 (first d=25, all d>=25...)", "issue": "iff overclaim", "required_correction": "Change 'iff' to 'certified by upper bound whenever'; store actual threshold open.", "severity": "major_overclaim"},
        {"id": "CM-D25-06", "area": "d=25", "file": "README.md", "location": "line 76 central findings", "current": "diag_d/W_d exact rank-level separation threshold d=25", "issue": "Overclaim in summary", "required_correction": "Change to 'sufficient upper-bound-certificate inequality first at d=25; actual threshold open'.", "severity": "major_overclaim"},
        {"id": "CM-D25-07", "area": "d=25", "file": "notes/coordinator_round16.md", "location": "lines 70 and 110", "current": "separation iff d^3>27(d-1)^2 first at d=25/all d>=25; genuine only for d>=25 (threshold)", "issue": "Same iff/threshold wording", "required_correction": "Qualify as certified separation range; actual threshold open and d=3 open.", "severity": "qualification"},
        {"id": "CM-D25-08", "area": "d=25", "file": "experiments/round16_separations/notes.md", "location": "lines 213-218, 238-248, 425", "current": "strict inequality holds iff d^3>27(d-1)^2 ... exact threshold is d=25; price separation starts at d=25", "issue": "Line 213 correctly compares H_E(Y_d) with upper bound, but then calls it exact threshold and later says price separation starts at d=25 (only certified range)", "required_correction": "Clarify every occurrence: inequality between exact H_E(Y_d) and wire upper bound has threshold d=25; actual H_E(U_d) may be lower so separation for d<25 is not excluded; change 'price separation starts' to 'certified separation starts'.", "severity": "major_overclaim"},
        {"id": "CM-D25-09", "area": "d=25", "file": "experiments/round16_separations/claims.tsv", "location": "rows 07,08,15,16", "current": "row07 strict inequality holds iff d^3>27(d-1)^2 ... exact threshold d=25; row15 refuted for every d>=25", "issue": "Conditional/sufficient result stated with iff/threshold language; rows are labelled proved conditional but overstate actual separation", "required_correction": "Row07: 'sufficient upper-bound certificate strict iff d^3>27(d-1)^2, first d=25; actual price threshold open'. Row08/15: 'certified separation for d>=25'; row16 retains d=3/actual threshold open. Rebuild integrated claims.tsv.", "severity": "major_overclaim"},
        {"id": "CM-D25-10", "area": "d=25", "file": "experiments/round16_separations/{core.py,run_all.py,data/results.json}", "location": "w_family_separation threshold fields and checks", "current": "strict_inequality_first_d / threshold naming and detail 'first_d=25'", "issue": "Data fields do not distinguish inequality threshold from actual price threshold", "required_correction": "Add fields actual_price_threshold_status='open', separation_certificate='ordinary_sum_upper_bound', certified_d_range='d>=25'; rename or annotate threshold fields; regenerate results and manifests.", "severity": "qualification"},
        {"id": "CM-D25-11", "area": "d=25", "file": "experiments/round16_arithmetic_geom/{notes.md,claims.tsv,core.py,data/results.json}", "location": "notes lines 300-303, claim C07, check cw_gap_threshold_to_64", "current": "w(Y)>log2(d-1)+(3/2)log2 3 equivalent to d^3>27(d-1)^2, first true d=25", "issue": "Mathematically correct as a comparison with wire upper bound, but summary may be read as exact P(U) separation threshold", "required_correction": "Retain exact comparison statement, add explicit qualifier: does not prove P(U)=upper bound; actual tensor-price separation below 25 open.", "severity": "qualification"},
        {"id": "CM-D25-12", "area": "d=25", "file": "experiments/round16_tensor_foundations/{notes.md,claims.tsv,core.py}", "location": "FOUND-14 notes lines 523-525; core.py line 1446 label", "current": "epsilon-free price comparison ... first holds at d=25; label 'proved (exact threshold d=25 in this model)'", "issue": "Claim is already correctly scoped as comparison; label can still be misread", "required_correction": "Relabel 'exact threshold d=25 in this model' as 'wire-upper-bound comparison inequality threshold d=25'; keep caveat in strongest_objection.", "severity": "hygiene"},
        {"id": "CM-D25-13", "area": "d=25", "file": "experiments/round16_adv/{core.py,data/results.json,notes.md,claims.tsv}", "location": "audit checks w_family_price_threshold_d25 and ledger entries", "current": "threshold d=25 exact; separation conditional on source Euclidean theorem and ordinary-sum bound", "issue": "Adversarial audit accepted d=25 as threshold without distinguishing actual price threshold", "required_correction": "Reclassify as inequality/certificate threshold; record actual threshold open in audit ledger.", "severity": "qualification"},
        {"id": "CM-D25-14", "area": "d=25", "file": "experiments/round16_spec_adv/{core.py,data/results.json,notes.md}", "location": "R19 reconciliation row", "current": "Y_d/U_d price threshold d^3>27(d-1)^2 first at d=25 ... consistent", "issue": "Spec audit row treats inequality threshold as price threshold", "required_correction": "Change row subject to 'upper-bound-certificate inequality threshold'; note actual price threshold open; rerun manifest hashes.", "severity": "qualification"},
        # entropy
        {"id": "CM-ENT-01", "area": "entropy", "file": "experiments/round16_separations/notes.md", "location": "lines 183-184", "current": "e.g. d=2: U_2 has larger entropy; large d: U_d has smaller entropy by ~(1/3)log2 d", "issue": "d=2 direction is false: H(U_2)=log2 3 - 2/3 = 0.918295834... bits < 1 = H(Y_2)", "required_correction": "Replace by: d=2 U_2 has smaller entropy by 5/3 - log2 3 ~ 0.081704166 bits (exact 27<32); for all d>=2 HY>HU except equality at d=3 (both uniform 1/3, entropy log2 3); large d deficit ~(1/3)log2 d - (log2 3 - 2/3).", "severity": "major_error"},
        {"id": "CM-ENT-02", "area": "entropy", "file": "report_round16.md / GOAL_SPEC.md / SUMMARY files", "location": "entropy comparison mentions", "current": "full spectra/entropy differ for d!=3 (coincide only at d=3, open)", "issue": "Correct but omits normalization and exact U_2 value; any synthesis adding 'U_2=1 bit' would be wrong", "required_correction": "Add normalization note: entropy is base-2 von Neumann entropy of normalized squared spectrum; log2 rank only for flat spectra; U_2=(1/3,2/3) entropy log2 3-2/3 ~0.918296<1=H(Y_2); Y_2=(1/2,1/2); uniform maximizes entropy at fixed dimension.", "severity": "qualification"},
        {"id": "CM-ENT-03", "area": "entropy", "file": "experiments/round16_separations/claims.tsv", "location": "rows 06,07,16", "current": "spectra differ for every d!=3; entropy/spectra baseline blind at d=3", "issue": "No contradiction, but row evidence lacks corrected U_2 entropy direction and exact formula", "required_correction": "Add exact spectra/entropy formulas and explicit d=2 corrected statement; rebuild claims.tsv.", "severity": "hygiene"},
        {"id": "CM-ENT-04", "area": "entropy", "file": "Round-16 global search", "location": "all Round-16 lane notes/claims/reports", "current": "no explicit claim 'U_2 has 1 bit' found", "issue": "Audit finding: no erroneous 1-bit U_2 text exists; only the d=2 larger/smaller direction error", "required_correction": "Record in spec/adv audit that no 1-bit U_2 claim was present; preserve of Δ_4/M_2 entropy (2,2,2) bits and Y_2=1 bit.", "severity": "audit_note"},
        # functional classification
        {"id": "CM-FUNC-01", "area": "functional", "file": "report_round16.md", "location": "Sec.1 item 2 (line ~55) and Sec.2(a)", "current": "continuous translation-invariant Minkowski-additive planar geometric prices satisfying the segment law are exactly f(K)=int h_K dmu", "issue": "Silently weakens theorem hypothesis: proof uses inclusion monotonicity (or span-Lipschitz) to extend phi to C(S^1); bare A3 not proved sufficient", "required_correction": "State hypotheses explicitly: A1,A2,A5 plus A6 monotonicity (or sup-norm Lipschitz on support-function span); zero barycentre + even part 1/2dtheta for converse; A6 iff mu>=0; continuity/homogeneity follow.", "severity": "major_hypothesis_gap"},
        {"id": "CM-FUNC-02", "area": "functional", "file": "GOAL_SPEC.md", "location": "G11 guarantee line 198 and g11-c4 line 205", "current": "complete classification of continuous translation-invariant Minkowski-additive planar geometric prices; continuous ... segment-law prices exactly f=W_2+L_nu", "issue": "Spec drops monotonicity/span-Lipschitz hypothesis", "required_correction": "Add 'uniformly continuous/Hausdorff-Lipschitz on support-function span (supplied by monotonicity)' to the classification premise; mark bare continuity as proof gap.", "severity": "major_hypothesis_gap"},
        {"id": "CM-FUNC-03", "area": "functional", "file": "experiments/round16_invariants/run_all.py and notes.md", "location": "Theorem_A_classification statement", "current": "Conversely every signed Radon measure mu with zero barycentre AND even part mu_e=(1/2)dtheta defines such an f", "issue": "'such an f' is ambiguous: signed mu not >=0 does not satisfy monotonicity A6", "required_correction": "Write: defines f satisfying A1,A2,A3,A4,A5 and Lipschitz; A6 holds iff mu>=0. Counterexample mu=(1/2+9cos3theta)dtheta gives f(-T)=-12/25<0.", "severity": "major_hypothesis_gap"},
        {"id": "CM-FUNC-04", "area": "functional", "file": "experiments/round16_invariants/claims.tsv", "location": "row 01", "current": "converse requires zero barycentre together with even part ... inclusion monotonicity equivalent to mu>=0", "issue": "Mostly correct; needs explicit 'defines A1,A2,A5+HL but not necessarily A6' and note A3-only gap", "required_correction": "Clarify converse scope and record that Round-16 proof uses A6/HL; bare A3 not shown sufficient; rebuild claims.tsv.", "severity": "qualification"},
        {"id": "CM-FUNC-05", "area": "functional", "file": "notes/coordinator_round16.md / README.md / STATUS.md", "location": "classification summaries", "current": "complete classification of continuous translation-invariant Minkowski-additive planar segment-law prices", "issue": "Hypothesis omission in synthesis", "required_correction": "Add monotonicity or support-span Lipschitz premise and signed converse caveat to all summaries.", "severity": "qualification"},
        # Conjecture F
        {"id": "CM-CF-01", "area": "Conjecture F", "file": "experiments/round16_invariants/claims.tsv", "location": "row 14", "current": "Conjecture ... status conjectural; proof reduces to nonvanishing of every odd triangle harmonic", "issue": "Conjecture F is now proved by the Round-17 difference-body + valuation + triangulation proof for the stated abstract price axioms; Fourier nonvanishing route is unnecessary", "required_correction": "Change status to proved (under A1,A2,A5 + universal triangle bound + A3/A6 for all bodies); state proof steps F1-F6; retain finite odd-harmonic checks as supporting independent evidence only; distinguish abstract geometric characterization from existence of genuine tensor spectral points.", "severity": "status_update"},
        {"id": "CM-CF-02", "area": "Conjecture F", "file": "report_round16.md / GOAL_SPEC.md / STATUS.md / experiments/round16_invariants/notes.md", "location": "Conjecture F mentions", "current": "Conjecture F open; reduced to odd harmonic nonvanishing; 'if Conjecture F holds'", "issue": "Open status superseded by Round-17 proof in abstract class", "required_correction": "Update to proved for abstract Minkowski-additive prices with triangle bound; keep open/existence-separate: whether a genuine spectral-space price realizes W_2 or the source flat law remains conditional/unverified.", "severity": "status_update"},
        # higher-dim
        {"id": "CM-HD-01", "area": "higher_dim", "file": "experiments/round16_tensor_foundations/notes.md", "location": "higher-dimensional/extension open questions", "current": "planar case proved in detail; cites spherical harmonics for d>=3", "issue": "No higher-dimensional difference-body proof; T-T of a tetrahedron is not a zonotope (cuboctahedron with triangular facets), so the planar proof does not generalize", "required_correction": "Record obstruction; keep higher-dimensional classification open/conditional on spherical cosine/Radon injectivity and density; do not claim planar proof extends.", "severity": "qualification", "post_remediation_note": "Superseded by round17_higherdim all-dimensional theorem under HL/A6; obstruction remains only against direct segment-decomposition proof."},
        # causal/spectral distinction
        {"id": "CM-SP-01", "area": "spectral_realization", "file": "synthesis reports", "location": "Conjecture F significance", "current": "Conjecture F would prove odd Fourier freedom invisible to spectral prices", "issue": "Geometric characterization of abstract prices must be distinguished from existence of genuine tensor spectral points / Euclidean flat law", "required_correction": "Keep separate: F1-F6 prove an abstract convex-geometry characterization; they do not construct a spectral point or verify the source preprint.; no causal/nearest-neighbour realization claimed.", "severity": "scope_note"},
    ]
    return {"entries": entries, "count": len(entries)}


def source_audit():
    return {
        "entries": [
            {
                "id": "R17F-S01",
                "citation": "F. E. Schuster and T. Wannerer, 'Minkowski valuations and generalized valuations', J. Eur. Math. Soc. 20 (2018), 1851-1884, DOI 10.4171/JEMS/801.",
                "url": "https://ems.press/content/serial-article-files/32306",
                "accessed": "2026-12-17",
                "location": "abstract and introduction (search snippet verified; exact theorem numbering not independently fetched)",
                "quoted_content": "valuation phi(K)+phi(L)=phi(K union L)+phi(K intersection L) whenever K union L is convex; M_o(S^{n-1}) denotes signed finite Borel measures with center of mass at the origin; Minkowski valuations map K^n to K^n or abelian semigroup.",
                "use": "Establishes classical priority/terminology for valuations and center-of-mass-zero signed measures; our convex-union identity F4 is the elementary set identity underlying valuation additivity; not claimed as new.",
                "priority_verdict": "classical_antecedent",
            },
            {
                "id": "R17F-S02",
                "citation": "P. R. Goodey and W. Weil, 'Centrally symmetric convex bodies and the spherical Radon transform', J. Differential Geom. 35 (1992), 675-688, DOI 10.4310/jdg/1214448262.",
                "url": "https://doi.org/10.4310/jdg/1214448262",
                "accessed": "2026-12-17",
                "location": "article metadata/introduction (search snippet)",
                "quoted_content": "study of relationships between Radon transforms and centrally symmetric convex bodies in E^d, d>2; spherical integral transforms including the Cosine transform; equatorial characterizations in odd dimensions but not even dimensions.",
                "use": "Classical priority for spherical Radon/cosine transforms and centrally symmetric bodies; historically supported keeping higher-dimensional classification conditional, now resolved by round17_higherdim under HL/A6.",
                "priority_verdict": "classical_antecedent",
            },
            {
                "id": "R17F-S03",
                "citation": "G. Y. Zhang, 'Centered Bodies and Dual Mixed Volumes', Trans. Amer. Math. Soc. 345 (1994), DOI 10.1090/s0002-9947-1994-1254193-9.",
                "url": "https://doi.org/10.1090/s0002-9947-1994-1254193-9",
                "accessed": "2026-12-17",
                "location": "search snippet quote: 'The latter is known to be injective on even functions; see [9, Section 3.4] for details.'",
                "quoted_content": "cosine transform injective on even functions; used for origin-symmetric convex bodies.",
                "use": "Classical injectivity result for cosine transform on even functions; our 2D even-part pinning is a self-contained elementary special case (Fourier series of |cos|); no novelty claimed for injectivity.",
                "priority_verdict": "classical_antecedent",
            },
            {
                "id": "R17F-S04",
                "citation": "R. Schneider, Convex Bodies: The Brunn-Minkowski Theory, 2nd expanded ed., Encyclopedia of Mathematics and Its Applications 151, Cambridge University Press, 2014 (1st ed. 1993).",
                "url": "https://www.cambridge.org/core/books/convex-bodies-the-brunnminkowski-theory/400F6173EE613859F144E9598DDD8BDF",
                "accessed": "2026-12-17",
                "location": "Contents verified: Ch.1.7 support function, Ch.1.8 Hausdorff metric, Ch.5 mixed volumes; exact theorem numbers not independently fetched",
                "quoted_content": "Support functions determine convex bodies; Hausdorff distance = sup-norm of support functions; mixed volumes are translation invariant, Minkowski additive, monotone; Minkowski's theorem relates surface-area measures and support functions.",
                "use": "Standard reference for support-function/Hausdorff/mixed-volume machinery and classical antecedents of Minkowski-additive monotone functionals (mixed volumes V(K,M)=int h_K dmu_M).",
                "priority_verdict": "classical_antecedent",
            },
            {
                "id": "R17F-S05",
                "citation": "C. A. Rogers and G. C. Shephard, 'The difference body of a convex body', Archiv der Mathematik 8 (1957), DOI 10.1007/bf01899997; G. D. Chakerian, 'Inequalities for the Difference Body of a Convex Body', Proc. Amer. Math. Soc. 18 (1967), DOI 10.1090/s0002-9939-1967-0218972-8.",
                "url": "https://doi.org/10.1007/bf01899997 ; https://doi.org/10.1090/s0002-9939-1967-0218972-8",
                "accessed": "2026-12-17",
                "location": "metadata/introduction search snippets",
                "quoted_content": "difference body D K = K-K; Rogers-Shephard volume inequality; Chakerian inequalities for the difference body.",
                "use": "Classical difference-body framework; our planar identity T-T+v=[0,u]+[0,v]+[0,v-u] is the elementary 2D zonotope/difference-body special case, and our 3D cuboctahedron obstruction records its limitation.",
                "priority_verdict": "classical_antecedent",
            },
            {
                "id": "R17F-S06",
                "citation": "R. T. Zivaljevic, 'Illumination complexes, Delta-zonotopes, and the polyhedral curtain theorem', arXiv:1307.5138 (2013/2014).",
                "url": "https://arxiv.org/abs/1307.5138",
                "accessed": "2026-12-17",
                "location": "abstract/definition snippet",
                "quoted_content": "Delta-zonotopes as higher-dimensional analogues of the centrally symmetric hexagon used in the planar case; Minkowski sum [0,a_0]+...+[0,a_d] for simplex vertices summing to zero.",
                "use": "Shows the planar hexagon/difference-body zonotope construction is known and does not extend straightforwardly to higher-dimensional simplices; our tetrahedral obstruction is elementary and explicit.",
                "priority_verdict": "related_antecedent",
            },
            {
                "id": "R17F-S07",
                "citation": "A. Colesanti, M. Ludwig, F. Mussnig, 'The Hadwiger theorem on convex functions, III: Steiner formulas and mixed Monge-Ampere measures', 2022, PMC9276625; M. Ludwig and F. Mussnig, 'Valuations on Convex Bodies and Functions', arXiv:2302.00416.",
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9276625/ ; https://arxiv.org/pdf/2302.00416",
                "accessed": "2026-12-17",
                "location": "search snippets quoting Hadwiger theorem and valuation framework",
                "quoted_content": "Hadwiger: continuous, translation and rotation invariant valuations are linear combinations of intrinsic volumes; support function and width definitions.",
                "use": "Classical valuation/mixed-volume priority; reinforces that the representation/valuation components are established convex geometry, while our Round-17 contribution is the step-by-step audit, exact counterexample/correction matrix and Conjecture F proof for the abstract price class.",
                "priority_verdict": "classical_antecedent",
            },
            {
                "id": "R17F-S08",
                "citation": "OpenAI tensor geometry preprints as reconstructed in Round 16 (sources/round16_sources.md Theorem 1.1 and Section 5.1; Euclidean Thm 5.3 flat law; ordinary-sum bound), preprint/unverified status.",
                "url": "repo sources/round16_sources.md (fetched primary URLs recorded there); not independently fetched anew",
                "accessed": "2026-12-17 (repo snapshot)",
                "location": "sources/round16_sources.md Theorem 1.1 (thm:geometric-cost), Section 5.1 wire extraction; Round-16 Stage-A reconstructions",
                "quoted_content": "H(D_I(q))=Delta(I) log q for wire products on finite planar point sets; universal ordinary-sum price bound; triple extraction hypothesis.",
                "use": "Conditional premises for d=25 comparison and for interpreting Conjecture F in a spectral price setting; no new verification of the preprint claimed.",
                "priority_verdict": "conditional_source_premise",
            },
        ],
        "novelty_summary": "The representation of continuous translation-invariant Minkowski-additive monotone functionals via support functions/signed measures, mixed volumes, the planar triangle difference-body zonotope, the convex-union valuation identity, and cosine-transform injectivity on even measures are all classical. Round-17 foundations contributes: (i) an exact step-by-step verification of the proposed Conjecture F proof and its weakest hypotheses, (ii) the explicit non-zonotope tetrahedron obstruction and planar-subspace status, (iii) exact correction of d=25 overclaim and rigorous actual-threshold bounds/open range, (iv) exact entropy correction U_2=(1/3,2/3) with symbolic proof 27<32, and (v) an exact hypothesis audit of the signed Radon representation with counterexamples and a support-cone proof-gap witness. No broad priority claim is made.",
    }
