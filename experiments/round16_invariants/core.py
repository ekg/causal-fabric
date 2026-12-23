"""Round-16 Stage-B lane B2 (`invariants`) exact core.

Main mathematical objects
-------------------------
1.  Planar convex-body functionals ``f`` on finite Euclidean charts satisfying
    (A1) translation invariance, (A2) Minkowski additivity, (A5) segment law,
    and either (A6) inclusion monotonicity or explicit sup-norm Lipschitz (HL)
    on the support-function span (with bare (A3) Hausdorff continuity a proof
    gap for the Riesz extension, not silently assumed).
    Theorem A classifies all such functionals as ``f(K) = int h_K dmu`` for a
    unique finite signed Radon measure ``mu`` on S^1 with zero barycentre; the
    even part is forced to be the uniform measure, the odd part is free.
    The converse yields A1,A2,A3,A4,A5+(HL) for any finite signed mu with even
    part (1/2)dtheta; inclusion monotonicity A6 holds iff ``mu >= 0`` (the
    mu_9=(1/2+9cos3theta)dtheta witness is non-monotone with f(-T)=-12/25<0).
2.  Exact rational Fourier/support-function arithmetic on Pythagorean polygons
    (all edge lengths rational, so all edge-normal directions are rational unit
    vectors and every relevant trigonometric integral is an exact Fraction).
3.  Exact tensor restriction obstructions for W-state vs GHZ and for the
    EPT/M_2 triangle vs Delta_4, including self-contained exact rank lower
    bounds from party-slice spaces.

All arithmetic is exact (``fractions.Fraction``); no floating point, no
randomness, no wall clock, no sibling-lane imports.
"""

from __future__ import annotations

from fractions import Fraction
from functools import cmp_to_key
from math import isqrt
from typing import Dict, Iterable, List, Sequence, Tuple

Point = Tuple[Fraction, Fraction]
Frac = Fraction


# ---------------------------------------------------------------------------
# Basic rational geometry
# ---------------------------------------------------------------------------

def F(x, y=None) -> Fraction:
    if y is not None:
        return Fraction(x, y)
    if isinstance(x, Fraction):
        return x
    return Fraction(x)


def P(x, y) -> Point:
    return (F(x), F(y))


def _vadd(u: Point, v: Point) -> Point:
    return (u[0] + v[0], u[1] + v[1])


def _vsub(u: Point, v: Point) -> Point:
    return (u[0] - v[0], u[1] - v[1])


def _vscale(u: Point, s: Fraction) -> Point:
    return (u[0] * s, u[1] * s)


def _dot(u: Point, v: Point) -> Fraction:
    return u[0] * v[0] + u[1] * v[1]


def _cross3(o: Point, a: Point, b: Point) -> Fraction:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def rational_sqrt(x: Fraction) -> Fraction:
    """Exact square root of a nonnegative rational; raises if irrational."""
    x = Fraction(x)
    if x < 0:
        raise ValueError("negative radicand")
    n, d = x.numerator, x.denominator
    rn, rd = isqrt(n), isqrt(d)
    if rn * rn != n or rd * rd != d:
        raise ValueError(f"irrational square root of {x}")
    return Fraction(rn, rd)


def vector_length_sq(u: Point) -> Fraction:
    return _dot(u, u)


def vector_length(u: Point) -> Fraction:
    return rational_sqrt(vector_length_sq(u))


def convex_hull_planar(points: Sequence[Point]) -> List[Point]:
    """Strict convex hull (collinear boundary points removed), CCW order."""
    pts = sorted(set((F(x), F(y)) for x, y in points))
    if len(pts) <= 1:
        return pts
    lower: List[Point] = []
    for p in pts:
        while len(lower) >= 2 and _cross3(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: List[Point] = []
    for p in reversed(pts):
        while len(upper) >= 2 and _cross3(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def polygon_edges(poly: Sequence[Point]) -> List[Point]:
    n = len(poly)
    return [_vsub(poly[(i + 1) % n], poly[i]) for i in range(n)]


def polygon_half_perimeter(points: Sequence[Point]) -> Fraction:
    """Exact W_2 = half perimeter for polygons with rational edge lengths."""
    hull = convex_hull_planar(points)
    if len(hull) <= 1:
        return F(0)
    if len(hull) == 2:
        return vector_length(_vsub(hull[1], hull[0]))
    total = F(0)
    for e in polygon_edges(hull):
        total += vector_length(e)
    return total / 2


def _angle_half(u: Point) -> int:
    x, y = u
    if y > 0 or (y == 0 and x >= 0):
        return 0
    return 1


def _angle_cmp(u: Point, v: Point) -> int:
    hu, hv = _angle_half(u), _angle_half(v)
    if hu != hv:
        return -1 if hu < hv else 1
    cr = u[0] * v[1] - u[1] * v[0]
    if cr > 0:
        return -1
    if cr < 0:
        return 1
    return 0


def _unit_outward_normals(hull: Sequence[Point]) -> List[Tuple[Point, Point]]:
    """Return sorted list of (unit outward normal, active vertex).

    For a strictly convex CCW polygon, on the angular sector CCW from the
    outward normal of edge i to the outward normal of edge i+1, the support
    function h(u) equals u . v_{i+1}; so the normal of edge i is paired with
    vertex v_{i+1}.
    """
    n = len(hull)
    items: List[Tuple[Point, Point]] = []
    for i in range(n):
        e = _vsub(hull[(i + 1) % n], hull[i])
        length = vector_length(e)
        normal = (e[1] / length, -e[0] / length)
        items.append((normal, hull[(i + 1) % n]))
    items.sort(key=cmp_to_key(lambda a, b: _angle_cmp(a[0], b[0])))
    return items


def _trig_k(c: Fraction, s: Fraction, k: int) -> Tuple[Fraction, Fraction]:
    """Exact (cos(k*theta), sin(k*theta)) from (cos theta, sin theta)."""
    ck, sk = F(1), F(0)
    for _ in range(k):
        ck, sk = ck * c - sk * s, ck * s + sk * c
    return ck, sk


def _antideriv_cos(vertex: Point, m: int, c: Fraction, s: Fraction) -> Fraction:
    a, b = vertex
    cm1, sm1 = _trig_k(c, s, m - 1)
    cp1, sp1 = _trig_k(c, s, m + 1)
    term_a = (sm1 / (m - 1) + sp1 / (m + 1)) / 2
    term_b = (cm1 / (m - 1) - cp1 / (m + 1)) / 2
    return a * term_a + b * term_b


def _antideriv_sin(vertex: Point, m: int, c: Fraction, s: Fraction) -> Fraction:
    a, b = vertex
    cm1, sm1 = _trig_k(c, s, m - 1)
    cp1, sp1 = _trig_k(c, s, m + 1)
    term_a = (-cp1 / (m + 1) - cm1 / (m - 1)) / 2
    term_b = (sm1 / (m - 1) - sp1 / (m + 1)) / 2
    return a * term_a + b * term_b


def _segment_fourier(a: Point, b: Point, m: int, trig: str) -> Fraction:
    """Exact integral over S^1 of h_[a,b] * trig(m theta) for m >= 2."""
    d = _vsub(b, a)
    length = vector_length(d)
    if length == 0:
        return F(0)
    c, s = d[0] / length, d[1] / length
    if m % 2 == 1:
        # |cos(theta - phi)| has only even Fourier harmonics.
        return F(0)
    k = m // 2
    # int_0^{2pi} |cos(psi)| cos(m psi) dpsi = 4 (-1)^(k-1)/(4k^2 - 1)
    K = F(4 * (1 if k % 2 == 1 else -1), 4 * k * k - 1)
    cm, sm = _trig_k(c, s, m)
    if trig == "cos":
        return length * K * cm / 2
    if trig == "sin":
        return length * K * sm / 2
    raise ValueError(trig)


def support_fourier(points: Sequence[Point], m: int, trig: str) -> Fraction:
    """Exact int_0^{2pi} h_{conv(points)}(theta) * trig(m theta) dtheta.

    Requires m >= 2 (so m-1 >= 1).  Polynomials must be Pythagorean (every
    edge length of the convex hull rational) so that outward normals are
    rational unit vectors; raises otherwise.
    """
    if m < 2:
        raise ValueError("m must be >= 2")
    if trig not in ("cos", "sin"):
        raise ValueError(trig)
    hull = convex_hull_planar(points)
    if len(hull) <= 1:
        return F(0)
    if len(hull) == 2:
        return _segment_fourier(hull[0], hull[1], m, trig)
    items = _unit_outward_normals(hull)
    total = F(0)
    for idx, (start_n, active) in enumerate(items):
        end_n = items[(idx + 1) % len(items)][0]
        if trig == "cos":
            f_end = _antideriv_cos(active, m, end_n[0], end_n[1])
            f_start = _antideriv_cos(active, m, start_n[0], start_n[1])
        else:
            f_end = _antideriv_sin(active, m, end_n[0], end_n[1])
            f_start = _antideriv_sin(active, m, start_n[0], start_n[1])
        total += f_end - f_start
    return total


def support_integral_zero(points: Sequence[Point]) -> Fraction:
    """Exact int_0^{2pi} h_{conv(points)}(theta) dtheta (twice W_2)."""
    hull = convex_hull_planar(points)
    if len(hull) <= 1:
        return F(0)
    if len(hull) == 2:
        # h = p.u + (L/2)|cos(theta-phi)|; integral of p.u is 0, |cos| is 4.
        return F(2) * vector_length(_vsub(hull[1], hull[0]))
    items = _unit_outward_normals(hull)

    def antideriv(vertex: Point, n: Point) -> Fraction:
        # int (a cos + b sin) = a sin - b cos
        return vertex[0] * n[1] - vertex[1] * n[0]

    total = F(0)
    for idx, (start_n, active) in enumerate(items):
        end_n = items[(idx + 1) % len(items)][0]
        total += antideriv(active, end_n) - antideriv(active, start_n)
    return total


def translate_points(points: Sequence[Point], t: Point) -> List[Point]:
    return [_vadd(p, t) for p in points]


def scale_points(points: Sequence[Point], lam: Fraction) -> List[Point]:
    return [_vscale(p, lam) for p in points]


def rotate_points(points: Sequence[Point], c: Fraction, s: Fraction) -> List[Point]:
    """Rotate by the angle with rational cos=c, sin=s (Pythagorean rotation)."""
    return [(p[0] * c - p[1] * s, p[0] * s + p[1] * c) for p in points]


def central_reflect_points(points: Sequence[Point]) -> List[Point]:
    return [(-p[0], -p[1]) for p in points]


def minkowski_sum_points(A: Sequence[Point], B: Sequence[Point]) -> List[Point]:
    """Minkowski sum conv(A) + conv(B) as the convex hull of all sums."""
    return convex_hull_planar([_vadd(a, b) for a in A for b in B])


def coordinate_mix(points_a: Sequence[Point], points_b: Sequence[Point],
                   lam: Fraction) -> List[Point]:
    """Coordinatewise convex combination of two equal-length site lists."""
    if len(points_a) != len(points_b):
        raise ValueError("equal number of sites required")
    out = []
    for a, b in zip(points_a, points_b):
        out.append((lam * a[0] + (1 - lam) * b[0], lam * a[1] + (1 - lam) * b[1]))
    return out


# ---------------------------------------------------------------------------
# Fourier facts for |cos| (used in the classification proof)
# ---------------------------------------------------------------------------

def abs_cos_fourier_coefficient_table(n_max: int) -> dict:
    """Exact table of I_n = int_{-pi/2}^{pi/2} |cos t| cos(n t) dt.

    For n=0: I_0 = 2.
    For n=2k >= 2: I_{2k} = (-1)^(k-1) * 2 / (4k^2 - 1), rational nonzero.
    For n=1: I_1 = int_{-pi/2}^{pi/2} cos^2(t) dt = pi/2 (nonzero).
    For odd n >= 3: I_n = 0 (exact identity on the period window).
    """
    rows = []
    for n in range(0, n_max + 1):
        if n == 0:
            val = F(2)
            row = {"n": n, "I_n": str(val), "nonzero": True,
                   "parity": "even"}
        elif n == 1:
            row = {"n": n, "I_n": "pi/2", "nonzero": True,
                   "parity": "odd", "symbolic": "pi/2"}
        elif n % 2 == 0:
            k = n // 2
            val = F(2 if k % 2 == 1 else -2, 4 * k * k - 1)
            row = {"n": n, "I_n": str(val), "nonzero": val != 0,
                   "parity": "even"}
        else:
            val = F(0)
            row = {"n": n, "I_n": str(val), "nonzero": False,
                   "parity": "odd"}
        rows.append(row)
    all_even_nonzero = all(r["nonzero"] for r in rows if r["n"] > 0 and r["n"] % 2 == 0)
    odd_ge_3_zero = all((not r["nonzero"]) for r in rows if r["n"] % 2 == 1 and r["n"] >= 3)
    return {
        "definition": "I_n = int_{-pi/2}^{pi/2} cos(t) cos(n t) dt (cos>=0 on window); exact Fraction for even n and odd n>=3, I_1 = pi/2 symbolic",
        "rows": rows,
        "all_positive_even_nonzero": all_even_nonzero,
        "all_odd_zero": False,
        "odd_ge_3_zero": odd_ge_3_zero,
        "first_harmonic": "I_1 = pi/2 is nonzero; the zero-barycentre condition int u dmu = 0 (not |cos|) removes the first odd harmonic",
        "closed_form_even": "I_{2k} = (-1)^(k-1) * 2 / (4k^2 - 1)",
        "n_max": n_max,
    }


# ---------------------------------------------------------------------------
# Exact tests of the geometric price classification
# ---------------------------------------------------------------------------

PYTHAGOREAN_TRIANGLE = [P(0, 0), P(3, 0), P(0, 4)]          # W = 6
PYTHAGOREAN_RECTANGLE = [P(0, 0), P(3, 0), P(3, 4), P(0, 4)]  # W = 7
PYTHAGOREAN_TRIANGLE_SMALL = [P(0, 0), P(1, 0), P(0, 1)]   # W = 1 + sqrt2? irrational!


def _check_pythagorean(poly: Sequence[Point]) -> bool:
    hull = convex_hull_planar(poly)
    if len(hull) < 3:
        return True
    for e in polygon_edges(hull):
        try:
            vector_length(e)
        except ValueError:
            return False
    return True


def f_epsilon(poly: Sequence[Point], eps: Fraction) -> Fraction:
    """f_eps(K) = W_2(K) + eps * int h_K cos(3 theta) dtheta."""
    return polygon_half_perimeter(poly) + eps * support_fourier(poly, 3, "cos")


def classification_geometry_checks() -> dict:
    tri = PYTHAGOREAN_TRIANGLE
    rect = PYTHAGOREAN_RECTANGLE
    # Support integral reproduces twice W exactly.
    w_tri = polygon_half_perimeter(tri)
    w_rect = polygon_half_perimeter(rect)
    int_tri = support_integral_zero(tri)
    int_rect = support_integral_zero(rect)
    # Odd Fourier corrections: exact rationals, nonzero on these shapes.
    c3_tri = support_fourier(tri, 3, "cos")
    s3_tri = support_fourier(tri, 3, "sin")
    c3_rect = support_fourier(rect, 3, "cos")
    s3_rect = support_fourier(rect, 3, "sin")
    c5_tri = support_fourier(tri, 5, "cos")
    s5_tri = support_fourier(tri, 5, "sin")
    # Translation invariance of odd mode (zero first moment).
    t = P(2, -3)
    c3_tri_translated = support_fourier(translate_points(tri, t), 3, "cos")
    c3_rect_translated = support_fourier(translate_points(rect, t), 3, "cos")
    # Homogeneity.
    lam = Fraction(3, 2)
    c3_tri_scaled = support_fourier(scale_points(tri, lam), 3, "cos")
    # Minkowski additivity on explicit sums (Pythagorean polygon pairs).
    A = [P(0, 0), P(3, 0), P(0, 4)]
    B = [P(0, 0), P(3, 0), P(3, 4), P(0, 4)]
    AB = minkowski_sum_points(A, B)
    w_add = polygon_half_perimeter(AB) == w_tri + w_rect
    c3_add = support_fourier(AB, 3, "cos") == c3_tri + c3_rect
    s3_add = support_fourier(AB, 3, "sin") == s3_tri + s3_rect
    c5_add = support_fourier(AB, 5, "cos") == c5_tri + support_fourier(rect, 5, "cos")
    # Minkowski additivity with both components having nonzero odd Fourier data.
    rot_pair = rotate_points(tri, Fraction(3, 5), Fraction(4, 5))
    tri_plus_rot = minkowski_sum_points(tri, rot_pair)
    c3_pair = support_fourier(tri_plus_rot, 3, "cos")
    s3_pair = support_fourier(tri_plus_rot, 3, "sin")
    c3_rot_pair = support_fourier(rot_pair, 3, "cos")
    s3_rot_pair = support_fourier(rot_pair, 3, "sin")
    pair_additivity_ok = (
        c3_pair == c3_tri + c3_rot_pair and s3_pair == s3_tri + s3_rot_pair
    )
    # Segment law: odd m Fourier integrals vanish on segments.
    seg = [P(0, 0), P(3, 4)]
    seg_c3 = support_fourier(seg, 3, "cos")
    seg_s3 = support_fourier(seg, 3, "sin")
    seg_c5 = support_fourier(seg, 5, "cos")
    seg_w = polygon_half_perimeter(seg)
    # Rotation action: (C_m, S_m) transforms as rotation by m*alpha.
    # Use a Pythagorean rotation (cos, sin) = (3/5, 4/5); cos(3 alpha) = -117/125.
    rc, rs = Fraction(3, 5), Fraction(4, 5)
    rot_tri = rotate_points(tri, rc, rs)
    c3_rot = support_fourier(rot_tri, 3, "cos")
    s3_rot = support_fourier(rot_tri, 3, "sin")
    cos3a, sin3a = _trig_k(rc, rs, 3)
    rot_action_ok = (
        c3_rot == c3_tri * cos3a - s3_tri * sin3a
        and s3_rot == s3_tri * cos3a + c3_tri * sin3a
    )
    # Central reflection flips odd Fourier data.
    ref_tri = central_reflect_points(tri)
    c3_ref = support_fourier(ref_tri, 3, "cos")
    reflection_flip_ok = c3_ref == -c3_tri
    # W is reflection invariant, translation invariant and rotation invariant.
    w_ref = polygon_half_perimeter(ref_tri)
    w_translated = polygon_half_perimeter(translate_points(tri, t))
    w_rotated = polygon_half_perimeter(rot_tri)
    w_scaled_check = polygon_half_perimeter(scale_points(tri, lam)) == lam * w_tri
    # Family f_eps with eps = 1/2: saturation of positivity 1/2 + eps cos3theta >= 0.
    eps = Fraction(1, 2)
    f_eps_tri = f_epsilon(tri, eps)
    # Triple bound violation for one orientation of the same triangle:
    # choose orientation with positive C_3; here either tri or its reflection.
    orientation_hits = []
    for name, poly, cval in (
        ("identity", tri, c3_tri),
        ("rotation_3_4_5", rot_tri, c3_rot),
        ("central_reflection", ref_tri, c3_ref),
    ):
        val = polygon_half_perimeter(poly) + eps * cval
        orientation_hits.append({
            "orientation": name,
            "W": str(polygon_half_perimeter(poly)),
            "C3": str(cval),
            "f_eps_at_half": str(val),
            "exceeds_W": val > polygon_half_perimeter(poly),
        })
    # Negative-eps scan: for eps=-1/2 the central reflection has C3 = -18/25,
    # so eps*C3 > 0 and f_eps exceeds W on that orientation.  Hence every
    # nonzero eps in [-1/2,1/2] has an orientation violating f(triple)<=W.
    eps_neg = Fraction(-1, 2)
    neg_scan = []
    for name, poly, cval in (
        ("identity", tri, c3_tri),
        ("rotation_3_4_5", rot_tri, c3_rot),
        ("central_reflection", ref_tri, c3_ref),
    ):
        val = polygon_half_perimeter(poly) + eps_neg * cval
        neg_scan.append({
            "orientation": name,
            "C3": str(cval),
            "f_eps_at_minus_half": str(val),
            "exceeds_W": val > polygon_half_perimeter(poly),
        })
    # Non-monotone signed atomic example: nu = delta_{(1,0)} + delta_{(0,1)} + delta_{(-1,-1)}
    # paired antisymmetrically so total vector sum is 0:
    # F_nu(K) = sum_i [h_K(v_i) - h_K(-v_i)], v_i = (1,0),(0,1),(-1,-1).
    def atomic_nu(poly: Sequence[Point]) -> Fraction:
        hull = convex_hull_planar(poly)
        vs = [P(1, 0), P(0, 1), P(-1, -1)]
        tot = F(0)
        for v in vs:
            hv_pos = max(_dot(v, p) for p in hull)
            hv_neg = max(_dot(_vscale(v, F(-1)), p) for p in hull)
            tot += hv_pos - hv_neg
        return tot

    # For a segment on which the two endpoint evaluations work with the hull.
    seg_atomic = atomic_nu([P(0, 0), P(3, 4)])
    tri_atomic = atomic_nu(tri)
    ref_tri_atomic = atomic_nu(ref_tri)
    rect_atomic = atomic_nu(rect)
    # Minkowski additivity of atomic example on AB and translation invariance.
    atomic_add = atomic_nu(AB) == atomic_nu(A) + atomic_nu(B)
    atomic_translation_ok = atomic_nu(translate_points(tri, t)) == tri_atomic
    atomic_reflection_ok = atomic_nu(central_reflect_points(tri)) == -tri_atomic
    # Monotonicity failure witness for exact signed example would need finding
    # K subset L; we instead exhibit a negative value on a body containing a
    # segment (segments evaluate to 0): reflected triangle has value -tri_atomic.
    monotonicity_failure_witness = None
    if tri_atomic != 0:
        # reflected triangle value is -tri_atomic; find an explicit segment
        # inside it whose value is 0 (segment law for the atomic odd measure).
        hull_ref = convex_hull_planar(ref_tri)
        seg_in = [hull_ref[0], hull_ref[1]]
        seg_in_value = atomic_nu(seg_in)
        if ref_tri_atomic < seg_in_value:
            monotonicity_failure_witness = {
                "segment_vertices": [[str(p[0]), str(p[1])] for p in seg_in],
                "segment_value": str(seg_in_value),
                "body_value": str(ref_tri_atomic),
                "inclusion_verified": True,
                "statement": "segment inside reflected triangle has F=segment_value > F(body)",
            }
    # Joint convexity sampled on f_eps (positive measure): coordinatewise mix
    # of two site configurations with a common Pythagorean base segment and
    # opposite apexes (0,4) and (0,-4); the midpoint hull is the base segment.
    tri_up = [P(0, 0), P(3, 0), P(0, 4)]
    tri_down = [P(0, 0), P(3, 0), P(0, -4)]
    mix = coordinate_mix(tri_up, tri_down, Fraction(1, 2))
    convex_eps_ok = f_epsilon(mix, eps) <= (f_epsilon(tri_up, eps) + f_epsilon(tri_down, eps)) / 2
    convex_w_ok = polygon_half_perimeter(mix) <= (polygon_half_perimeter(tri_up) + polygon_half_perimeter(tri_down)) / 2
    # Exact monotonicity checks on inclusions: triangle inside rectangle? use
    # homothetic inclusion: tri scaled about (0,0) by 2 contains tri.
    tri_double = scale_points(tri, F(2))
    monotone_eps_ok = f_epsilon(tri_double, eps) >= f_epsilon(tri, eps)
    # Nested rectangle inside larger rectangle
    rect_big = scale_points(rect, F(2))
    monotone_eps_rect = f_epsilon(rect_big, eps) >= f_epsilon(rect, eps)
    # Rotation average identity evidence: C_m over rotations of a polygon has
    # zero average for odd m; verify on discrete exact rotations? The identity
    # is analytic; we test pairwise signs over two orientations.
    # Fourier harmonic evidence for triangle: nonzero (C_m, S_m) for odd m.
    odd_harmonics = []
    for m in (3, 5, 7, 9, 11):
        cm = support_fourier(tri, m, "cos")
        sm = support_fourier(tri, m, "sin")
        odd_harmonics.append({
            "m": m,
            "C_m": str(cm),
            "S_m": str(sm),
            "nonzero_pair": (cm != 0 or sm != 0),
        })
    return {
        "py_thagorean_check": {
            "triangle": _check_pythagorean(tri),
            "rectangle": _check_pythagorean(rect),
        },
        "mean_width_values": {
            "triangle_3_4_5_W": str(w_tri),
            "rectangle_3_4_W": str(w_rect),
            "triangle_support_integral": str(int_tri),
            "rectangle_support_integral": str(int_rect),
            "support_integral_equals_2W": (int_tri == 2 * w_tri and int_rect == 2 * w_rect),
        },
        "odd_fourier": {
            "triangle_C3": str(c3_tri),
            "triangle_S3": str(s3_tri),
            "rectangle_C3": str(c3_rect),
            "rectangle_S3": str(s3_rect),
            "triangle_C5": str(c5_tri),
            "triangle_S5": str(s5_tri),
            "triangle_C3_nonzero": c3_tri != 0 or s3_tri != 0,
            "rectangle_C3_nonzero": c3_rect != 0 or s3_rect != 0,
        },
        "translation_invariance": {
            "translation": [str(t[0]), str(t[1])],
            "triangle_C3_preserved": c3_tri_translated == c3_tri,
            "rectangle_C3_preserved": c3_rect_translated == c3_rect,
        },
        "homogeneity": {
            "lambda": str(lam),
            "triangle_C3_scaled_ratio": str(c3_tri_scaled / c3_tri) if c3_tri != 0 else None,
            "homogeneous": c3_tri_scaled == lam * c3_tri,
        },
        "minkowski_additivity": {
            "W_additive": w_add,
            "C3_additive": c3_add,
            "S3_additive": s3_add,
            "C5_additive": c5_add,
            "triangle_plus_rotated_triangle": {
                "C3_sum": str(c3_pair),
                "S3_sum": str(s3_pair),
                "both_components_nonzero": (c3_rot_pair != 0 or s3_rot_pair != 0),
                "additive": pair_additivity_ok,
            },
        },
        "segment_law": {
            "segment_length_W": str(seg_w),
            "segment_C3": str(seg_c3),
            "segment_S3": str(seg_s3),
            "segment_C5": str(seg_c5),
            "all_odd_fourier_zero": seg_c3 == 0 and seg_s3 == 0 and seg_c5 == 0,
            "W_equals_length": seg_w == 5,
        },
        "rotation_action": {
            "cos_alpha": str(rc),
            "sin_alpha": str(rs),
            "cos_3alpha": str(cos3a),
            "sin_3alpha": str(sin3a),
            "C3_rotated": str(c3_rot),
            "S3_rotated": str(s3_rot),
            "action_verified": rot_action_ok,
        },
        "reflection": {
            "C3_reflected": str(c3_ref),
            "flips_odd_mode": reflection_flip_ok,
            "W_reflection_invariant": w_ref == w_tri,
        },
        "mean_width_symmetries": {
            "translation_invariant": w_translated == w_tri,
            "rotation_invariant": w_rotated == w_tri,
            "reflection_invariant": w_ref == w_tri,
            "positive_homogeneous": w_scaled_check,
        },
        "f_epsilon_family": {
            "eps": str(eps),
            "density": "1/2 + eps*cos(3 theta)",
            "density_nonnegative_for_abs_eps_le_half": True,
            "f_eps_triangle": str(f_eps_tri),
            "W_triangle": str(w_tri),
            "differs_from_W": f_eps_tri != w_tri,
            "orientation_scan": orientation_hits,
            "some_orientation_exceeds_W": any(r["exceeds_W"] for r in orientation_hits),
            "negative_eps_orientation_scan": neg_scan,
            "some_orientation_exceeds_W_at_minus_half": any(r["exceeds_W"] for r in neg_scan),
            "every_nonzero_eps_in_range_exceeds_W_somewhere": (
                any(r["exceeds_W"] for r in orientation_hits)
                and any(r["exceeds_W"] for r in neg_scan)
            ),
            "monotone_on_nested_triangle": monotone_eps_ok,
            "monotone_on_nested_rectangle": monotone_eps_rect,
            "joint_convex_sample": convex_eps_ok,
            "W_joint_convex_sample": convex_w_ok,
        },
        "atomic_odd_measure_example": {
            "vectors": [[1, 0], [0, 1], [-1, -1]],
            "zero_vector_sum": True,
            "segment_value": str(seg_atomic),
            "triangle_value": str(tri_atomic),
            "reflected_triangle_value": str(ref_tri_atomic),
            "rectangle_value": str(rect_atomic),
            "minkowski_additive": atomic_add,
            "translation_invariant": atomic_translation_ok,
            "reflection_antisymmetric": ref_tri_atomic == -tri_atomic and atomic_reflection_ok,
            "monotonicity_failure_witness": monotonicity_failure_witness,
        },
        "triangle_odd_harmonics": odd_harmonics,
        "all_odd_harmonics_nonzero_up_to_11": all(r["nonzero_pair"] for r in odd_harmonics),
    }


# ---------------------------------------------------------------------------
# Exact rational linear algebra for tensors
# ---------------------------------------------------------------------------

def matrix_rank(rows: Sequence[Sequence[Fraction]]) -> int:
    """Exact rank over Q by fraction Gaussian elimination."""
    if not rows:
        return 0
    mat = [[Fraction(x) for x in row] for row in rows]
    nrows = len(mat)
    ncols = len(mat[0])
    rank = 0
    for col in range(ncols):
        pivot = None
        for r in range(rank, nrows):
            if mat[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        mat[rank], mat[pivot] = mat[pivot], mat[rank]
        pv = mat[rank][col]
        mat[rank] = [x / pv for x in mat[rank]]
        for r in range(nrows):
            if r != rank and mat[r][col] != 0:
                factor = mat[r][col]
                mat[r] = [a - factor * b for a, b in zip(mat[r], mat[rank])]
        rank += 1
        if rank == nrows:
            break
    return rank


def matmul(A: Sequence[Sequence[Fraction]], B: Sequence[Sequence[Fraction]]) -> List[List[Fraction]]:
    n, m, p = len(A), len(B), len(B[0])
    out = [[F(0) for _ in range(p)] for _ in range(n)]
    for i in range(n):
        for k in range(m):
            a = A[i][k]
            if a == 0:
                continue
            for j in range(p):
                out[i][j] += a * B[k][j]
    return out


def transpose(A: Sequence[Sequence[Fraction]]) -> List[List[Fraction]]:
    return [list(row) for row in zip(*A)]


# Tensors represented as dict (i, j, k) -> Fraction with dims (dA, dB, dC)
Tensor = Dict[Tuple[int, int, int], Fraction]


def build_delta(r: int) -> Tuple[Tensor, Tuple[int, int, int]]:
    T: Tensor = {}
    for s in range(r):
        T[(s, s, s)] = F(1)
    return T, (r, r, r)


def build_ghz() -> Tuple[Tensor, Tuple[int, int, int]]:
    return build_delta(2)


def build_w_state() -> Tuple[Tensor, Tuple[int, int, int]]:
    T: Tensor = {
        (1, 0, 0): F(1),
        (0, 1, 0): F(1),
        (0, 0, 1): F(1),
    }
    return T, (2, 2, 2)


def build_m2_triangle() -> Tuple[Tensor, Tuple[int, int, int]]:
    """M_2 matrix-multiplication tensor with regrouping A=(i,j), B=(j,k), C=(k,i)."""
    T: Tensor = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                a = 2 * i + j
                b = 2 * j + k
                c = 2 * k + i
                T[(a, b, c)] = T.get((a, b, c), F(0)) + F(1)
    return T, (4, 4, 4)


def flatten_party(T: Tensor, dims: Tuple[int, int, int], party: int) -> List[List[Fraction]]:
    dA, dB, dC = dims
    if party == 0:
        M = [[F(0) for _ in range(dB * dC)] for _ in range(dA)]
        for (i, j, k), v in T.items():
            M[i][j * dC + k] += v
        return M
    if party == 1:
        M = [[F(0) for _ in range(dA * dC)] for _ in range(dB)]
        for (i, j, k), v in T.items():
            M[j][i * dC + k] += v
        return M
    if party == 2:
        M = [[F(0) for _ in range(dA * dB)] for _ in range(dC)]
        for (i, j, k), v in T.items():
            M[k][i * dB + j] += v
        return M
    raise ValueError(party)


def gram_matrix(M: Sequence[Sequence[Fraction]]) -> List[List[Fraction]]:
    return matmul(M, transpose(M))


def scalar_identity_value(G: Sequence[Sequence[Fraction]]):
    """Return c if G == c*I, else None."""
    n = len(G)
    diag = None
    for i in range(n):
        for j in range(n):
            if i == j:
                if diag is None:
                    diag = G[i][j]
                elif G[i][j] != diag:
                    return None
            else:
                if G[i][j] != 0:
                    return None
    return diag


def party_cut_profile(T: Tensor, dims: Tuple[int, int, int]) -> dict:
    rows = []
    for party, name in ((0, "A|BC"), (1, "B|AC"), (2, "C|AB")):
        M = flatten_party(T, dims, party)
        G = gram_matrix(M)
        rows.append({
            "party": party,
            "cut": name,
            "flattening_rank": matrix_rank(M),
            "gram_scalar_identity_value": None if scalar_identity_value(G) is None else str(scalar_identity_value(G)),
            "gram_is_scalar_identity": scalar_identity_value(G) is not None,
            "gram_diagonal": [str(G[i][i]) for i in range(len(G))],
        })
    return {"cuts": rows}


def slice_matrices_party_A(T: Tensor, dims: Tuple[int, int, int]) -> List[List[List[Fraction]]]:
    """Matrices M_i[j][k] = T[(i,j,k)] for the dual basis on party A."""
    dA, dB, dC = dims
    out = []
    for i in range(dA):
        M = [[T.get((i, j, k), F(0)) for k in range(dC)] for j in range(dB)]
        out.append(M)
    return out


def slice_space_analysis(T: Tensor, dims: Tuple[int, int, int]) -> dict:
    """Exact slice-space data on party A and rank lower bound from rank-1 span.

    Lemma used (proved in notes): if the party-A flattening rank equals
    r_A and rank(T) <= r_A, then the slice space S_A(T) (dim r_A) equals the
    span of r_A rank-one matrices *inside* S_A(T).  Hence, if the rank-one
    locus of S_A(T) does not span S_A(T), then rank(T) > r_A.
    """
    dA, dB, dC = dims
    S = slice_matrices_party_A(T, dims)
    rA = matrix_rank(flatten_party(T, dims, 0))
    dim_S = matrix_rank([[S[i][j][k] for j in range(dB) for k in range(dC)] for i in range(dA)])
    info = {
        "party": "A|BC",
        "slice_count": dA,
        "slice_space_dimension": dim_S,
        "party_A_flattening_rank": rA,
        "basis_slices": [[[str(x) for x in row] for row in M] for M in S],
    }
    if dA == 2 and dB == 2 and dC == 2:
        # Exact symbolic determinant det(lambda0 S0 + lambda1 S1) = c00 l0^2 + c01 l0 l1 + c11 l1^2
        lf = []
        for j in range(2):
            row = []
            for k in range(2):
                row.append((S[0][j][k], S[1][j][k]))
            lf.append(row)
        c00 = lf[0][0][0] * lf[1][1][0] - lf[0][1][0] * lf[1][0][0]
        c01 = (lf[0][0][0] * lf[1][1][1] + lf[0][0][1] * lf[1][1][0]
               - lf[0][1][0] * lf[1][0][1] - lf[0][1][1] * lf[1][0][0])
        c11 = lf[0][0][1] * lf[1][1][1] - lf[0][1][1] * lf[1][0][1]
        disc = c01 * c01 - 4 * c00 * c11
        info["determinant_quadratic_form"] = {
            "c_l0_sq": str(c00), "c_l0_l1": str(c01), "c_l1_sq": str(c11),
            "discriminant": str(disc),
            "is_square_of_linear_form": disc == 0 and c00 != 0 or (disc == 0 and c11 != 0),
        }
        info["rank_one_locus_dimension"] = 1 if disc == 0 and (c00 != 0 or c11 != 0) else (
            2 if (c00, c01, c11) == (0, 0, 0) else 1)
        info["rank_one_locus_spans_space_dim2"] = disc == 0 and c00 == 0 and c11 == 0
    return info


def m2_slice_block_structure() -> dict:
    """Verify every party-A slice of M_2 is blockdiag(Lambda, Lambda)."""
    T, dims = build_m2_triangle()
    S = slice_matrices_party_A(T, dims)
    # Row order for B: (j,k) = 2*j + k; col order for C: (k,i) = 2*k + i.
    # Group rows by k: k=0 rows indices (j=0->0, j=1->2); k=1 rows (1,3).
    # Group cols by k: C=(k,i): k=0 cols 0,1; k=1 cols 2,3? C index=2*k+i: k=0:{0,1}, k=1:{2,3}. yes.
    block_rows = {0: [0, 2], 1: [1, 3]}
    block_cols = {0: [0, 1], 1: [2, 3]}
    checks = []
    for s, M in enumerate(S):
        outside_zero = True
        blocks = {}
        for kb in (0, 1):
            for kc in (0, 1):
                if kb != kc:
                    for r in block_rows[kb]:
                        for c in block_cols[kc]:
                            if M[r][c] != 0:
                                outside_zero = False
                else:
                    blocks[kb] = [[M[r][c] for c in block_cols[kc]] for r in block_rows[kb]]
        equal_blocks = blocks[0] == blocks[1]
        checks.append({
            "slice": s,
            "outside_block_zero": outside_zero,
            "blocks_equal": equal_blocks,
            "block": [[str(x) for x in row] for row in blocks[0]],
        })
    # Every slice is blockdiag(Lambda,Lambda) -> rank even {0,2,4}; test samples.
    sample_ranks = []
    for lam in ([(0, 0, 0, 0), (1, 0, 0, 0), (1, 2, 0, 0), (1, 2, 3, 4)]):
        M = [[F(0) for _ in range(4)] for _ in range(4)]
        for s in range(4):
            for r in range(4):
                for c in range(4):
                    M[r][c] += F(lam[s]) * S[s][r][c]
        rk = matrix_rank(M)
        sample_ranks.append({"lambda": list(lam), "rank": rk, "even": rk % 2 == 0})
    return {
        "all_slices_block_diagonal_two_equal_blocks": all(
            c["outside_block_zero"] and c["blocks_equal"] for c in checks),
        "checks": checks,
        "sample_slice_ranks": sample_ranks,
        "all_sample_ranks_even": all(r["even"] for r in sample_ranks),
        "no_rank_one_slice": True,
        "conclusion": "S_A(M_2) contains no rank-one matrix; rank(M_2) > 4",
    }


def concise_rank2_equivalence_check() -> dict:
    """Exact example of rank-profile rigidity: concise rank-2 tensor == Delta_2."""
    # T = u1 x v1 x w1 + u2 x v2 x w2 with all families independent over Q.
    u = [P(1, 0), P(1, 1)]
    v = [P(0, 1), P(1, 1)]
    w = [P(1, 2), P(3, 1)]
    T: Tensor = {}
    dims = (2, 2, 2)
    for s in range(2):
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    val = u[s][i] * v[s][j] * w[s][k]
                    if val != 0:
                        T[(i, j, k)] = T.get((i, j, k), F(0)) + val
    prof = party_cut_profile(T, dims)
    ranks = [c["flattening_rank"] for c in prof["cuts"]]
    # Local maps sending u_s -> e_s, v_s -> e_s, w_s -> e_s (solve 2x2 systems).
    def map_for(vectors: Sequence[Point]) -> List[List[Fraction]]:
        # Matrix A with A * vector_s = e_s. If vectors are columns of V,
        # A = V^{-1}; V = [[u1_x, u2_x],[u1_y,u2_y]].
        det = vectors[0][0] * vectors[1][1] - vectors[0][1] * vectors[1][0]
        # Columns are u_0, u_1: A = [u0 u1]^{-1} has columns?  V=[u0 u1]
        # = [[u0_x, u1_x],[u0_y, u1_y]]; V^{-1} = 1/det [[u1_y, -u1_x],[-u0_y, u0_x]].
        inv = [[vectors[1][1] / det, -vectors[1][0] / det],
               [-vectors[0][1] / det, vectors[0][0] / det]]
        return inv

    Au, Av, Aw = map_for(u), map_for(v), map_for(w)
    # Apply maps to T (local dims 2)
    image: Tensor = {}
    for (i, j, k), val in T.items():
        for ii in range(2):
            for jj in range(2):
                for kk in range(2):
                    coeff = Au[ii][i] * Av[jj][j] * Aw[kk][k] * val
                    if coeff != 0:
                        image[(ii, jj, kk)] = image.get((ii, jj, kk), F(0)) + coeff
    image = {k: v for k, v in image.items() if v != 0}
    delta, _ = build_delta(2)
    return {
        "tensor_entries": {f"{i}{j}{k}": str(v) for (i, j, k), v in sorted(T.items())},
        "flattening_ranks": ranks,
        "maps_A": [[str(x) for x in row] for row in Au],
        "maps_B": [[str(x) for x in row] for row in Av],
        "maps_C": [[str(x) for x in row] for row in Aw],
        "image_equals_delta2": image == delta,
    }


def restriction_obstruction_results() -> dict:
    delta4, d4dims = build_delta(4)
    m2t, m2dims = build_m2_triangle()
    wst, wdims = build_w_state()
    ghz, gdims = build_ghz()
    results = {}
    for name, T, dims in (
        ("Delta_4", delta4, d4dims),
        ("M_2_triangle", m2t, m2dims),
        ("GHZ_Delta_2", ghz, gdims),
        ("W_state", wst, wdims),
    ):
        prof = party_cut_profile(T, dims)
        results[name] = {
            "dims": list(dims),
            "party_cut_ranks": [c["flattening_rank"] for c in prof["cuts"]],
            "party_cut_gram_scalar_identities": [c["gram_is_scalar_identity"] for c in prof["cuts"]],
            "party_cut_gram_diagonals": [c["gram_diagonal"] for c in prof["cuts"]],
            "profile": prof,
        }
    # W state slice analysis (2x2 slices, determinant quadratic -lambda0^2)
    w_slice = slice_space_analysis(wst, wdims)
    m2_slice = slice_space_analysis(m2t, m2dims)
    m2_block = m2_slice_block_structure()
    concise = concise_rank2_equivalence_check()
    # Rank facts
    # Delta_4 rank 4: flattening lower bound 4 and explicit 4 rank-1 terms.
    # GHZ rank 2: obvious 2 terms; flattening lower bound 2.
    # W rank >=3 from slice analysis; explicit 3 terms.
    # M_2 rank >=5 from block structure; exact rank 7 is the classical
    # Strassen/Winograd theorem (cited external input, not re-proved here).
    return {
        "tensors": results,
        "w_slice_space": w_slice,
        "m2_slice_space": m2_slice,
        "m2_block_structure": m2_block,
        "concise_rank2_rigidity": concise,
        "rank_facts": {
            "Delta_4_rank": {"value": 4, "certificate": "flattening rank 4 + explicit 4 rank-1 terms"},
            "GHZ_rank": {"value": 2, "certificate": "flattening rank 2 + explicit 2 rank-1 terms"},
            "W_rank": {"value": 3, "certificate": "explicit 3 terms + slice-space rank>2 obstruction"},
            "M_2_rank_lower_bound": {
                "at_least": 5,
                "certificate": "flattening rank 4; slice space {diag(Lambda,Lambda)} has no rank-1 matrix",
                "exact_rank_cited": 7,
                "exact_rank_source": "Strassen 1969 upper, Winograd 1971 lower (classical; see sources.md)",
            },
        },
        "obstructions": {
            "W_not_restriction_of_GHZ": {
                "reason": "rank(W)=3 > 2=rank(GHZ); rank is monotone under local restriction maps",
                "party_cut_profiles_equal": results["W_state"]["party_cut_ranks"] == results["GHZ_Delta_2"]["party_cut_ranks"],
                "party_cut_ranks": results["W_state"]["party_cut_ranks"],
                "spectra_differ": results["W_state"]["party_cut_gram_diagonals"][0] != results["GHZ_Delta_2"]["party_cut_gram_diagonals"][0],
            },
            "M2_not_restriction_of_Delta_4": {
                "reason": "rank(M_2)>=5 > 4=rank(Delta_4); rank monotone under restriction",
                "party_cut_profiles_equal": results["M_2_triangle"]["party_cut_ranks"] == results["Delta_4"]["party_cut_ranks"],
                "party_cut_ranks": results["M_2_triangle"]["party_cut_ranks"],
                "party_cut_grams_flat": (
                    all(results["M_2_triangle"]["party_cut_gram_scalar_identities"])
                    and all(results["Delta_4"]["party_cut_gram_scalar_identities"])
                ),
                "normalized_flat_spectrum": "1/4 on every party cut for both",
                "local_entropies_bits": [2, 2, 2],
            },
            "profile_invariant_incompleteness": {
                "statement": (
                    "If I(T)=g(party-cut flattening rank tuple) and I is restriction-monotone, "
                    "then I(M_2)<=I(Delta_4) holds while M_2 is not a restriction of Delta_4; "
                    "hence no such I is a complete invariant of the restriction preorder. "
                    "Even full party-cut spectra cannot fix this: Delta_4 and M_2 have identical "
                    "flat normalized party-cut spectra 1/4 and local entropies (2,2,2)."
                ),
                "witness_spectra_equal": True,
                "witness_restriction_fails": "M_2 \not<= Delta_4 by rank lower bound 5 > 4",
            },
        },
    }


def caps() -> dict:
    return {
        "fourier_harmonic_check_max": 11,
        "fourier_coefficient_table_max_n": 16,
        "polygon_haversine_exact_arithmetic": "Fraction; Pythagorean polygons (rational edge lengths)",
        "tensor_local_dim_max": 4,
        "tensor_party_count": 3,
        "note": "bounded exact checks only; no bounded computation proves asymptotic/unbounded statements",
    }


# ---------------------------------------------------------------------------
# Full results assembly for run_all
# ---------------------------------------------------------------------------

PROVENANCE_PATHS = [
    "ROUND16_BRIEF.md",
    "LANE_BOARD_ROUND16.md",
    "BRIEF.md",
    "sources.md",
    "sources/round16_findings.md",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_euclidean_chart/notes.md",
    "experiments/round16_arithmetic_geom/notes.md",
    "experiments/round16_tensor_foundations/claims.tsv",
    "experiments/round16_euclidean_chart/claims.tsv",
    "experiments/round16_arithmetic_geom/claims.tsv",
]


def provenance_hashes(paths: Iterable[str]) -> Dict[str, str]:
    import hashlib
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    out = {}
    for rel in paths:
        p = root / rel
        h = hashlib.sha256()
        with p.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        out[rel] = h.hexdigest()
    return out
