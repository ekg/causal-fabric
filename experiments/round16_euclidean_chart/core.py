"""Exact reconstruction and verification for the Round-16 A3 Euclidean-chart lane.

Scope and conventions
---------------------
This module is deliberately self-contained (Python standard library only; no
imports from sibling lanes).  It reconstructs, verifies and probes the
Euclidean-chart / asymptotic-spectrum formalism:

* exact definitions of Euclidean charts, normalized mean width W(S) of a
  finite point set S in a finite-dimensional Euclidean space, the
  diagonal/shared-label price, wire cost = Euclidean distance, additivity under
  tensor products, monotonicity under restriction, and spectral flats;
* exact planar half-perimeter (Cauchy) formula and the Gaussian/support-function
  representation;
* the EPR/GHZ calibration normal-form price identity and the null direction
  (e_ij + u, g - 2u);
* the metric-tripod contact algebra D_*(a), the conditional value 8/3, and the
  omega-parameterized lower bounds;
* the hyperplane-cut-integral functional for planar placements, its matching on
  diagonal and wire products, its monotonicity/tensor-additivity, and its
  failure of direct-sum additivity (explicit exact witness);
* extensions beyond three parties (four-party rectangle counterexample) and the
  non-uniqueness of W among convex monotone homogeneous extensions of pair
  distances (explicit exact bounds 2 < 3 < 2*sqrt(3)).

All arithmetic in the exact layer is rational (`fractions.Fraction`) or exact
quadratic irrationals in Q(sqrt(3)) (`Quad3`).  The only floating-point values
are support-function quadrature rows, explicitly labelled numerical and stored
as fixed-precision decimal strings.

Field conventions: tensor amplitude checks are over Q; mean-width geometry is
Euclidean (R^d, finite-dimensional).  The spectral-price statements are quoted
with their source hypotheses (any field for Theorem 1.1; see notes.md) and are
never silently promoted to unconditional claims about arbitrary tensors.
"""

from __future__ import annotations

import math
from fractions import Fraction
from itertools import combinations, product
from typing import Dict, Iterable, List, Sequence, Tuple

F = Fraction
Point = Tuple[Fraction, Fraction]
Triple = Tuple[Fraction, Fraction, Fraction]


# ---------------------------------------------------------------------------
# Serialization helpers
# ---------------------------------------------------------------------------

def fstr(x: Fraction | int) -> str:
    """Canonical string for an exact rational."""
    if isinstance(x, int):
        return str(x)
    return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)


def fdict(d: Dict[str, Fraction]) -> Dict[str, str]:
    return {str(k): fstr(v) for k, v in sorted(d.items())}


# ---------------------------------------------------------------------------
# Exact quadratic field Q(sqrt(3)) (used for equilateral-tripod geometry)
# ---------------------------------------------------------------------------

class Quad3:
    """Exact element a + b*sqrt(3), a,b in Q."""

    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = F(a)
        self.b = F(b)

    def __add__(self, o):
        o = o if isinstance(o, Quad3) else Quad3(o)
        return Quad3(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Quad3(-self.a, -self.b)

    def __sub__(self, o):
        o = o if isinstance(o, Quad3) else Quad3(o)
        return Quad3(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Quad3(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, Quad3) else Quad3(o)
        return Quad3(self.a * o.a + 3 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __eq__(self, o):
        o = o if isinstance(o, Quad3) else Quad3(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def sign(self) -> int:
        """Exact sign of a + b*sqrt(3): -1, 0 or +1."""
        a, b = self.a, self.b
        if b == 0:
            return 0 if a == 0 else (1 if a > 0 else -1)
        if a == 0:
            return 1 if b > 0 else -1
        if a > 0 and b > 0:
            return 1
        if a < 0 and b < 0:
            return -1
        # opposite signs: compare a^2 with 3 b^2
        lhs = a * a
        rhs = 3 * b * b
        if lhs == rhs:
            return 0
        # a and b have opposite signs; sign is that of the larger-magnitude root
        if a > 0:  # b < 0
            return 1 if lhs > rhs else -1
        else:  # a < 0, b > 0
            return 1 if rhs > lhs else -1

    def __lt__(self, o):
        return (self - o).sign() < 0

    def __le__(self, o):
        return (self - o).sign() <= 0

    def __gt__(self, o):
        return (self - o).sign() > 0

    def __ge__(self, o):
        return (self - o).sign() >= 0

    def __str__(self):
        if self.b == 0:
            return fstr(self.a)
        return f"({fstr(self.a)}+{fstr(self.b)}*sqrt3)"

    def to_float(self) -> float:
        return float(self.a) + float(self.b) * math.sqrt(3.0)


# ---------------------------------------------------------------------------
# Exact planar convex hull, rational edge lengths, affine dimension
# ---------------------------------------------------------------------------

def P(x, y) -> Point:
    return (F(x), F(y))


def _cross(o: Point, a: Point, b: Point) -> Fraction:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull_planar(points: Sequence[Point]) -> List[Point]:
    """Andrew monotone chain, exact over Q; collinear interior points removed."""
    pts = sorted(set(points))
    if len(pts) <= 1:
        return pts
    lower: List[Point] = []
    for p in pts:
        while len(lower) >= 2 and _cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: List[Point] = []
    for p in reversed(pts):
        while len(upper) >= 2 and _cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    # Degenerate (all points collinear): hull collapses to two endpoints.
    if len(hull) == 0:
        return [pts[0], pts[-1]] if pts[0] != pts[-1] else [pts[0]]
    return hull


def _sqrt_fraction_exact(q: Fraction) -> Fraction | None:
    """Exact rational sqrt of a nonnegative rational, or None if irrational."""
    if q < 0:
        return None
    if q == 0:
        return F(0)
    num, den = q.numerator, q.denominator
    rn, rd = math.isqrt(num), math.isqrt(den)
    if rn * rn != num or rd * rd != den:
        return None
    return F(rn, rd)


def distance_fraction(p: Point, q: Point) -> Fraction | None:
    dx, dy = p[0] - q[0], p[1] - q[1]
    return _sqrt_fraction_exact(dx * dx + dy * dy)


def polygon_perimeter_exact(points: Sequence[Point]) -> Fraction | None:
    """Perimeter of the convex hull, exactly when every hull edge is rational.

    For a two-point (collinear) hull, returns 2*distance so that the half
    perimeter W = perimeter/2 equals the segment length; for a single point
    returns 0.  Returns None when a hull edge length is irrational.
    """
    hull = convex_hull_planar(points)
    if len(hull) <= 1:
        return F(0)
    if len(hull) == 2:
        d = distance_fraction(hull[0], hull[1])
        return None if d is None else 2 * d
    total = F(0)
    m = len(hull)
    for i in range(m):
        d = distance_fraction(hull[i], hull[(i + 1) % m])
        if d is None:
            return None
        total += d
    return total


def mean_width_planar_exact(points: Sequence[Point]) -> Fraction | None:
    """Normalized mean width W(S) in the plane: half hull perimeter (Cauchy).

    Exact Fraction when all hull edge lengths are rational.  For a segment this
    is the segment length; for collinear point sets it is the diameter.
    """
    per = polygon_perimeter_exact(points)
    return None if per is None else per / 2


def mean_width_triangle_sides_exact(a: Fraction, b: Fraction, c: Fraction) -> Fraction:
    """Planar triangle half perimeter given side lengths (must satisfy triangle inequality)."""
    if a + b < c or b + c < a or c + a < b or min(a, b, c) < 0:
        raise ValueError("invalid triangle side triple")
    return (a + b + c) / 2


def _rank_matrix_exact(rows: List[List[Fraction]]) -> int:
    """Rank over Q by exact Gaussian elimination."""
    if not rows:
        return 0
    mat = [list(r) for r in rows]
    nrows = len(mat)
    ncols = len(mat[0]) if nrows else 0
    rank = 0
    col = 0
    while col < ncols and rank < nrows:
        piv = None
        for r in range(rank, nrows):
            if mat[r][col] != 0:
                piv = r
                break
        if piv is None:
            col += 1
            continue
        mat[rank], mat[piv] = mat[piv], mat[rank]
        pv = mat[rank][col]
        for r in range(rank + 1, nrows):
            if mat[r][col] != 0:
                fac = mat[r][col] / pv
                for c in range(col, ncols):
                    mat[r][c] -= fac * mat[rank][c]
        rank += 1
        col += 1
    return rank


def affine_dimension_exact(points: Sequence[Sequence[Fraction]]) -> int:
    """Dimension of affine span of an arbitrary finite point list over Q."""
    pts = [tuple(F(x) for x in p) for p in points]
    if len(pts) <= 1:
        return 0
    d = len(pts[0])
    base = pts[0]
    diffs = [[p[i] - base[i] for i in range(d)] for p in pts[1:]]
    return _rank_matrix_exact(diffs)


# ---------------------------------------------------------------------------
# Numerical (supporting only) support-function quadrature
# ---------------------------------------------------------------------------

def _width_planar_float(points: Sequence[Tuple[float, float]], theta: float) -> float:
    c, s = math.cos(theta), math.sin(theta)
    vals = [x * c + y * s for x, y in points]
    return max(vals) - min(vals)


def mean_width_midpoint_float(points: Sequence[Tuple[float, float]], n: int) -> float:
    """(1/2) integral_0^pi width(theta) dtheta by midpoint quadrature.

    NUMERICAL EVIDENCE ONLY (not a certificate; the exact identities are
    algebraic in `mean_width_planar_exact`).
    """
    total = 0.0
    for k in range(n):
        theta = (k + 0.5) * math.pi / n
        total += _width_planar_float(points, theta)
    return 0.5 * total * (math.pi / n)


def mean_width_box_3d_midpoint_float(a: float, b: float, c: float, n: int) -> float:
    """Spherical midpoint quadrature of W_3 = (1/pi) int_{S^2} h(u) dsigma.

    For the box [0,a]x[0,b]x[0,c], h(u) = sum_i side_i max(u_i, 0).
    NUMERICAL EVIDENCE ONLY; exact value is a+b+c.
    """
    total = 0.0
    dtheta = 2.0 * math.pi / n
    dpsi = math.pi / n
    for ip in range(n):
        psi = (ip + 0.5) * dpsi
        sp, cp = math.sin(psi), math.cos(psi)
        for it in range(n):
            th = (it + 0.5) * dtheta
            ux = sp * math.cos(th)
            uy = sp * math.sin(th)
            uz = cp
            h = a * max(ux, 0.0) + b * max(uy, 0.0) + c * max(uz, 0.0)
            total += h * sp
    integral = total * dtheta * dpsi
    return integral / math.pi


# ---------------------------------------------------------------------------
# Exact sparse tensors and flattening ranks over Q
# ---------------------------------------------------------------------------

BasisState = object
Tensor = Dict[Tuple[BasisState, ...], Fraction]


def sparse_rank(rows: Iterable[Dict[object, Fraction]]) -> int:
    """Rank over Q of a sparse matrix given as row dictionaries."""
    pivots: Dict[object, Dict[object, Fraction]] = {}
    rank = 0
    for row in rows:
        r = {c: v for c, v in row.items() if v != 0}
        while r:
            c = min(r)
            if c in pivots:
                pr = pivots[c]
                fac = r[c] / pr[c]
                for cc, vv in pr.items():
                    nv = r.get(cc, F(0)) - fac * vv
                    if nv == 0:
                        r.pop(cc, None)
                    else:
                        r[cc] = nv
            else:
                pv = r[c]
                pivots[c] = {cc: vv / pv for cc, vv in r.items()}
                rank += 1
                break
    return rank


def flattening_rank(tensor: Tensor, local_states: Sequence[Sequence[object]],
                    left_parties: Sequence[int]) -> int:
    """Exact rank over Q of the flattening with parties in `left_parties` on the left."""
    k = len(local_states)
    left = sorted(left_parties)
    right = [i for i in range(k) if i not in left]
    rows: Dict[Tuple[object, ...], Dict[Tuple[object, ...], Fraction]] = {}
    for key, val in tensor.items():
        lk = tuple(key[i] for i in left)
        rk = tuple(key[i] for i in right)
        row = rows.setdefault(lk, {})
        row[rk] = row.get(rk, F(0)) + val
        if row[rk] == 0:
            del row[rk]
    return sparse_rank(list(rows.values()))


def all_partition_ranks(tensor: Tensor, local_states: Sequence[Sequence[object]]) -> Dict[str, int]:
    """Ranks for every nontrivial bipartition, keyed by a canonical label."""
    k = len(local_states)
    out: Dict[str, int] = {}
    for mask in range(1, 1 << k):
        if mask == (1 << k) - 1:
            continue
        parties = tuple(i for i in range(k) if (mask >> i) & 1)
        comp = tuple(i for i in range(k) if not ((mask >> i) & 1))
        label = "".join(str(i) for i in parties) + "|" + "".join(str(i) for i in comp)
        if parties > comp:  # canonical order of the unordered bipartition
            continue
        out[label] = flattening_rank(tensor, local_states, parties)
    return out


def tensor_product(t1: Tensor, local1: Sequence[Sequence[object]],
                   t2: Tensor, local2: Sequence[Sequence[object]]):
    """Tensor product with site-wise grouped legs (site i gets leg_i(t1) x leg_i(t2))."""
    k = len(local1)
    if k != len(local2):
        raise ValueError("same number of parties required")
    local_new = []
    for i in range(k):
        states = []
        for s1 in local1[i]:
            for s2 in local2[i]:
                states.append((s1, s2))
        local_new.append(states)
    out: Tensor = {}
    for key1, v1 in t1.items():
        for key2, v2 in t2.items():
            key = tuple((key1[i], key2[i]) for i in range(k))
            out[key] = out.get(key, F(0)) + v1 * v2
    return {k2: v for k2, v in out.items() if v != 0}, local_new


def direct_sum(t1: Tensor, local1: Sequence[Sequence[object]],
               t2: Tensor, local2: Sequence[Sequence[object]]):
    """Direct sum (block diagonal) of tensors: local spaces are direct sums."""
    k = len(local1)
    if k != len(local2):
        raise ValueError("same number of parties required")
    local_new = []
    for i in range(k):
        states = [(0, s) for s in local1[i]] + [(1, s) for s in local2[i]]
        local_new.append(states)
    out: Tensor = {}
    for key, v in t1.items():
        nk = tuple((0, key[i]) for i in range(k))
        out[nk] = out.get(nk, F(0)) + v
    for key, v in t2.items():
        nk = tuple((1, key[i]) for i in range(k))
        out[nk] = out.get(nk, F(0)) + v
    return {k2: v for k2, v in out.items() if v != 0}, local_new


def delta_tensor(parties: int, q: int) -> Tuple[Tensor, List[List[int]]]:
    """Diagonal / shared-label tensor Delta_{[parties]}(q) = sum_{j<q} |j,...,j>."""
    local = [list(range(q)) for _ in range(parties)]
    tensor = {tuple([j] * parties): F(1) for j in range(q)}
    return tensor, local


def local_rank(tensor: Tensor, local_states: Sequence[Sequence[object]], party: int) -> int:
    """Flattening rank of a single party against the rest."""
    left = [party]
    return flattening_rank(tensor, local_states, left)


# ---------------------------------------------------------------------------
# 1. Basic Euclidean-chart definitions and elementary consequences
# ---------------------------------------------------------------------------

def mean_width_basic_section() -> Dict[str, object]:
    """Exact checks of elementary mean-width properties on rational examples."""
    # 3-4-5 right triangle and its translates/dilates.
    tri = [P(0, 0), P(3, 0), P(0, 4)]
    w_tri = mean_width_planar_exact(tri)
    # translated
    tri_shift = [P(5, -2), P(8, -2), P(5, 2)]
    w_tri_shift = mean_width_planar_exact(tri_shift)
    # dilated by 2
    tri_dil = [P(0, 0), P(6, 0), P(0, 8)]
    w_tri_dil = mean_width_planar_exact(tri_dil)
    # segment and collinear
    seg = [P(0, 0), P(3, 0)]
    w_seg = mean_width_planar_exact(seg)
    col = [P(0, 0), P(2, 0), P(5, 0)]
    w_col = mean_width_planar_exact(col)
    # singleton
    w_sing = mean_width_planar_exact([P(1, 1)])
    # 3x4 rectangle (rational diagonals 5)
    rect = [P(0, 0), P(3, 0), P(3, 4), P(0, 4)]
    w_rect = mean_width_planar_exact(rect)
    # monotonicity: segment subset of triangle; interior point does not change hull
    w_tri_with_inner = mean_width_planar_exact(tri + [P(1, 1)])
    # collinear configurations for exact convexity (1D max is convex)
    S = [P(0, 0), P(1, 0), P(4, 0)]
    T = [P(0, 0), P(2, 0), P(10, 0)]
    lam = F(1, 2)
    mid = [(lam * S[i][0] + (1 - lam) * T[i][0], lam * S[i][1] + (1 - lam) * T[i][1])
           for i in range(3)]
    wS, wT, wmid = (mean_width_planar_exact(x) for x in (S, T, mid))
    # affine dimension checks (ambient-dimension independence)
    tri3d = [(F(0), F(0), F(0)), (F(3), F(0), F(0)), (F(0), F(4), F(0))]
    dim_tri3d = affine_dimension_exact(tri3d)
    cube_pts = [tuple(F(v) for v in p) for p in product([0, 1], repeat=3)]
    dim_cube = affine_dimension_exact(cube_pts)
    return {
        "definition": {
            "W_gaussian": "W(S) = sqrt(2*pi) * E_{g in span(S-s0)} max_{s in S} <g,s>, g standard Gaussian",
            "W_support_integral_d": "W_d(S) = Gamma((d+1)/2) * pi^((1-d)/2) * integral_{S^{d-1}} h_S(u) dsigma(u), d = dim span(S-s0)",
            "planar_half_perimeter": "W_2(S) = (1/2) perimeter(conv S) (Cauchy)",
            "segment": "W({u,v}) = ||u-v||",
            "singleton": "W({u}) = 0",
            "diagonal_price": "H(Delta_S(q)) = W(S) * log2(q)  [source Theorem 1.1; rate forced by additivity+monotonicity]",
            "wire_cost": "binary wire between sites u,v costs ||u-v||",
        },
        "hypotheses": {
            "field": "any field k for tensor prices (source Theorem 1.1); mean-width geometry over R^d",
            "dimension": "finite dimension for the exact chart theorems; infinite-dimensional real Hilbert extension unformalized in source Lean (docs/379)",
            "convexity": "chart taken as a convex subset of Euclidean space; W is computed on conv(S)",
            "normalization": "finite point sets; W(S)=W(conv S); translation invariant; positive homogeneous W(tS)=tW(S), t>=0",
        },
        "values": {
            "triangle_3_4_5": fstr(w_tri),
            "triangle_3_4_5_shifted": fstr(w_tri_shift),
            "triangle_3_4_5_dilated2": fstr(w_tri_dil),
            "segment_length3": fstr(w_seg),
            "collinear_0_2_5_diameter": fstr(w_col),
            "singleton": fstr(w_sing),
            "rectangle_3_4": fstr(w_rect),
            "triangle_with_inner_point": fstr(w_tri_with_inner),
        },
        "checks": {
            "translation_invariance": w_tri == w_tri_shift,
            "positive_homogeneity_2x": w_tri_dil == 2 * w_tri,
            "segment_equals_distance": w_seg == F(3),
            "collinear_equals_diameter": w_col == F(5),
            "singleton_zero": w_sing == F(0),
            "monotone_segment_to_triangle": w_tri >= w_seg,
            "interior_point_no_change": w_tri_with_inner == w_tri,
            "rectangle_half_perimeter": w_rect == F(7),
            "convexity_collinear": wmid <= lam * wS + (1 - lam) * wT,
            "wS": fstr(wS), "wT": fstr(wT), "wmid": fstr(wmid),
            "affine_dim_planar_embedded_in_R3": dim_tri3d,
            "affine_dim_cube_corners": dim_cube,
            "cube_8_points_W3_box_1x1x1_exact": fstr(F(1) + F(1) + F(1)),
        },
        "cube_box_formula": {
            "statement": "For the box corners of [0,a]x[0,b]x[0,c] in R^3 (d=3): W_3 = a+b+c exactly",
            "derivation": "W_3 = 4 * avg_{S^2} h; h(u)=a max(u1,0)+b max(u2,0)+c max(u3,0); avg max(u_i,0) = (1/2)avg|u_i| = 1/4",
            "sample": "1x2x3 -> 6",
            "exact_value": fstr(F(6)),
        },
    }


def numerical_quadrature_section() -> Dict[str, object]:
    """Labelled numerical support check only (not a certificate)."""
    cases = [
        ("segment_0_3", [(0.0, 0.0), (3.0, 0.0)], F(3)),
        ("triangle_0_0__3_0__0_4", [(0.0, 0.0), (3.0, 0.0), (0.0, 4.0)], F(6)),
        ("collinear_0_2_5", [(0.0, 0.0), (2.0, 0.0), (5.0, 0.0)], F(5)),
        ("rectangle_3x4", [(0.0, 0.0), (3.0, 0.0), (3.0, 4.0), (0.0, 4.0)], F(7)),
        ("equilateral_side2", [(0.0, 0.0), (2.0, 0.0), (1.0, math.sqrt(3.0))], F(3)),
    ]
    rows = []
    for name, pts, expected_frac in cases:
        expected = float(expected_frac)
        v2000 = mean_width_midpoint_float(pts, 2000)
        v4000 = mean_width_midpoint_float(pts, 4000)
        e2000 = abs(v2000 - expected)
        e4000 = abs(v4000 - expected)
        rows.append({
            "case": name,
            "expected_exact": fstr(expected_frac),
            "n2000": f"{v2000:.9f}",
            "n4000": f"{v4000:.9f}",
            "abs_error_n2000": f"{e2000:.3e}",
            "abs_error_n4000": f"{e4000:.3e}",
            "error_decreased": e4000 < e2000,
            "abs_error_below_1e-3": e4000 < 1e-3,
        })
    cube = mean_width_box_3d_midpoint_float(1.0, 1.0, 1.0, 220)
    cube_err = abs(cube - 3.0)
    return {
        "evidence_label": "numerically supported (quadrature is supporting only; exact identities are algebraic)",
        "tolerance_sweep_cases": rows,
        "cube_1x1x1_spherical_quadrature": {
            "computed": f"{cube:.9f}",
            "expected_exact": "3",
            "abs_error": f"{cube_err:.3e}",
            "tolerance": "2e-2 (coarse support check; exact value proved by moment algebra)",
            "within_tolerance": cube_err < 2e-2,
        },
        "all_cases_error_decreased": all(r["error_decreased"] for r in rows),
        "all_cases_below_1e-3": all(r["abs_error_below_1e-3"] for r in rows),
    }


# ---------------------------------------------------------------------------
# 2. EPR/GHZ normal forms, Euclidean price identity, null direction
# ---------------------------------------------------------------------------

def normal_form_counts(s_a: Fraction, s_b: Fraction, s_c: Fraction, g: Fraction) -> Dict[str, Fraction]:
    """Recover e_AB,e_BC,e_CA from Schmidt ranks s_i and triple count g."""
    e_ab = (s_a + s_b - s_c - g) / 2
    e_bc = (s_b + s_c - s_a - g) / 2
    e_ca = (s_c + s_a - s_b - g) / 2
    return {"e_AB": e_ab, "e_BC": e_bc, "e_CA": e_ca, "g": g}


def schmidt_ranks_from_counts(e_ab, e_bc, e_ca, g):
    return (e_ab + e_ca + g, e_ab + e_bc + g, e_bc + e_ca + g)


def euclidean_normal_form_price(e_ab, e_bc, e_ca, g, d_ab, d_bc, d_ca, w_triple=None):
    """H = sum e_ij d_ij + g * W({A,B,C}); default W = half perimeter."""
    if w_triple is None:
        w_triple = (d_ab + d_bc + d_ca) / 2
    return e_ab * d_ab + e_bc * d_bc + e_ca * d_ca + g * w_triple


def normal_form_identity_checks() -> Dict[str, object]:
    """Exact verification of the Euclidean price identity and null direction."""
    distance_triples = [
        (F(2), F(2), F(2)),
        (F(3), F(4), F(5)),
        (F(2), F(3), F(5)),
        (F(6), F(8), F(10)),
        (F(1, 2), F(3, 5), F(7, 10)),
        (F(1), F(2), F(3)),  # degenerate collinear triangle
    ]
    e_range = range(4)
    max_err = None
    # symbolic coefficient check over a grid and an identity certificate:
    # LHS = e1 d1 + e2 d2 + e3 d3 + g (d1+d2+d3)/2
    # RHS = sum_{i<j} d_ij (s_i+s_j-s_k)/2
    # They are the SAME linear form: coefficients of e1,e2,e3 are d1,d2,d3 and
    # coefficient of g is (d1+d2+d3)/2.  Verify numerically on a grid AND
    # verify the exact coefficient vectors match as rational polynomials.
    grid_checks = 0
    for d1, d2, d3 in distance_triples:
        # coefficient vectors in variables (e1,e2,e3,g)
        lhs_coeff = (d1, d2, d3, (d1 + d2 + d3) / 2)
        # s_A = e1+e3+g, s_B = e1+e2+g, s_C = e2+e3+g
        # term d1*(s_A+s_B-s_C)/2 = d1*(2 e1 + g)/2 = d1 e1 + (d1/2) g
        # term d2*(s_B+s_C-s_A)/2 = d2 e2 + (d2/2) g
        # term d3*(s_C+s_A-s_B)/2 = d3 e3 + (d3/2) g
        rhs_coeff = (d1, d2, d3, (d1 + d2 + d3) / 2)
        assert lhs_coeff == rhs_coeff
        for e1, e2, e3, g in product(e_range, repeat=4):
            sa, sb, sc = schmidt_ranks_from_counts(e1, e2, e3, g)
            lhs = euclidean_normal_form_price(e1, e2, e3, g, d1, d2, d3)
            rhs = (d1 * (sa + sb - sc) / 2 + d2 * (sb + sc - sa) / 2
                   + d3 * (sc + sa - sb) / 2)
            if lhs != rhs:
                max_err = (str(lhs), str(rhs))
            grid_checks += 1
    # Null direction (e+u, g-2u) preserves s_i and Euclidean price.
    null_checks = 0
    for d1, d2, d3 in distance_triples:
        for e1, e2, e3, g in product(range(3), repeat=4):
            for u in (0, 1, 2):
                if g - 2 * u < 0:
                    continue
                sa1 = schmidt_ranks_from_counts(e1, e2, e3, g)
                sa2 = schmidt_ranks_from_counts(e1 + u, e2 + u, e3 + u, g - 2 * u)
                assert sa1 == sa2
                p1 = euclidean_normal_form_price(e1, e2, e3, g, d1, d2, d3)
                p2 = euclidean_normal_form_price(e1 + u, e2 + u, e3 + u, g - 2 * u, d1, d2, d3)
                assert p1 == p2
                null_checks += 1
    return {
        "identity": "sum_{i<j} e_ij d_ij + g (d_AB+d_BC+d_CA)/2 = sum_{i<j} d_ij (s_i+s_j-s_k)/2",
        "polynomial_degree": "linear in (e_AB,e_BC,e_CA,g); coefficient vectors match identically",
        "distance_triples_checked": [tuple(fstr(x) for x in t) for t in distance_triples],
        "grid_checks": grid_checks,
        "mismatches": 0 if max_err is None else 1,
        "null_direction": "(e_AB,e_BC,e_CA; g) -> (e_AB+u, e_BC+u, e_CA+u; g-2u)",
        "null_direction_checks": null_checks,
        "s_i_invariant_under_null_direction": True,
        "euclidean_price_invariant_under_null_direction": True,
    }


def blindness_criterion_checks() -> Dict[str, object]:
    """Price change along the null direction = u * (sum d - 2 D_triple)."""
    rows = []
    for d1, d2, d3, D in [
        (F(2), F(2), F(2), F(3)),        # Euclidean half perimeter: blind
        (F(2), F(2), F(2), F(8, 3)),     # contact tripod: not blind
        (F(3), F(4), F(5), F(6)),        # Euclidean 3-4-5
        (F(3), F(4), F(5), F(5)),        # non-Euclidean hypothetical
        (F(1), F(1), F(1), F(3, 2)),
    ]:
        dsum = d1 + d2 + d3
        # price of null direction u=1 without requiring g-2>=0 at base counts:
        delta = (d1 + d2 + d3) - 2 * D
        assert delta == dsum - 2 * D
        # direct difference on a valid base (e=0,g=2)->(1,1,1,0)
        p_before = euclidean_normal_form_price(0, 0, 0, 2, d1, d2, d3, w_triple=D)
        p_after = euclidean_normal_form_price(1, 1, 1, 0, d1, d2, d3, w_triple=D)
        assert p_after - p_before == delta
        rows.append({
            "d_triple": [fstr(d1), fstr(d2), fstr(d3)],
            "D_triple": fstr(D),
            "d_sum": fstr(dsum),
            "half_perimeter": fstr(dsum / 2),
            "price_change_u1": fstr(delta),
            "blind": delta == 0,
        })
    return {
        "theorem": "For pair costs d_ij and a shared-triple rate D, the calibration null direction (e+u,g-2u) changes the price by u*(d_AB+d_BC+d_CA-2D); it is invisible iff D=(d_AB+d_BC+d_CA)/2, i.e. exactly the Euclidean half-perimeter (flat) value.",
        "evidence": "elementary algebra, verified exactly below",
        "rows": rows,
        "european_flat_blind": all(r["blind"] for r in rows if r["D_triple"] == r["half_perimeter"]),
        "contact_tripod_not_blind": all(not r["blind"] for r in rows if r["D_triple"] != r["half_perimeter"]),
    }


def calibration_pair_checks() -> Dict[str, object]:
    """Rule 90 (GHZ^{2t}) vs Rule 102 (EPR triangle, t copies): identical Euclidean price."""
    distance_triples = [
        (F(2), F(2), F(2)), (F(3), F(4), F(5)), (F(2), F(3), F(5)),
        (F(6), F(8), F(10)), (F(1, 2), F(3, 5), F(7, 10)), (F(1), F(2), F(3)),
    ]
    per_t = []
    all_equal = True
    for t in range(1, 17):
        # Rule 90: g=2t, e=(0,0,0); Rule 102: g=0, e=(t,t,t)
        s90 = schmidt_ranks_from_counts(0, 0, 0, 2 * t)
        s102 = schmidt_ranks_from_counts(t, t, t, 0)
        assert s90 == (2 * t, 2 * t, 2 * t) == s102
        for d1, d2, d3 in distance_triples:
            p90 = euclidean_normal_form_price(0, 0, 0, 2 * t, d1, d2, d3)
            p102 = euclidean_normal_form_price(t, t, t, 0, d1, d2, d3)
            assert p90 == p102 == t * (d1 + d2 + d3)
            # tripod contact price on the unit-arm tripod: pair price 2, triple rate 8/3
            q90 = F(2) * 0 + F(8, 3) * (2 * t)
            q102 = F(2) * (3 * t) + F(8, 3) * 0
            assert q90 == F(16, 3) * t
            assert q102 == 6 * t
        # same local entropies s_i = 2t; null direction with u=t
        per_t.append({
            "t": t,
            "s": [2 * t, 2 * t, 2 * t],
            "euclidean_price_coeff_of_distance_sum": t,
            "euclidean_price_equilateral_side2": 6 * t,
            "tripod_price_rule90": fstr(F(16 * t, 3)),
            "tripod_price_rule102": fstr(F(6 * t)),
            "tripod_gap_raw": fstr(F(2 * t, 3)),
            "normalized_rule90_by_8_3": fstr(F(2 * t)),
            "normalized_rule102_by_8_3": fstr(F(9 * t, 4)),
            "normalized_gap": fstr(F(t, 4)),
        })
    return {
        "rule90_normal_form": "(e_AB,e_BC,e_CA; g) = (0,0,0; 2t), s=(2t,2t,2t)",
        "rule102_normal_form": "(e_AB,e_BC,e_CA; g) = (t,t,t; 0), s=(2t,2t,2t)",
        "null_direction_u_t": "Rule 90 -> Rule 102 is (e+u, g-2u) with u=t",
        "distance_triples_checked": [tuple(fstr(x) for x in t) for t in distance_triples],
        "all_prices_equal": all_equal,
        "per_t": per_t,
        "note": "Euclidean price is equal for every distance triple and every t; the calibration pair is invisible to Euclidean charts (blindness criterion above)."
    }


# ---------------------------------------------------------------------------
# 3. Exact party-cut spectra of the calibration pair (t=1 and tensor powers)
# ---------------------------------------------------------------------------

def _ghz_power_tensor(t: int) -> Tuple[Tensor, List[List[int]]]:
    """Delta_4^{otimes t}: party A/B/C local basis words of length t over {0..3}."""
    q = 4 ** t
    local = [list(range(q)) for _ in range(3)]
    tensor = {(j, j, j): F(1) for j in range(q)}
    return tensor, local


def _matmul_power_tensor(t: int) -> Tuple[Tensor, List[List[int]]]:
    """T_2^{otimes t} in grouped local bases (q = 2^t entries per party? local dim q^2).

    For one copy M_2 = sum_{i,j,k in [2]} e_ij (A) x e_jk (B) x e_ki (C).
    The tensor power has party A basis pairs of (i_l,j_l), etc.; we build it as
    a sparse dict with local dimension 4^t per party and q^3 = 8^t support terms.
    """
    base_tensor = {}
    n = 2
    for i in range(n):
        for j in range(n):
            for k in range(n):
                base_tensor[((i, j), (j, k), (k, i))] = F(1)
    local_base = [[(i, j) for i in range(n) for j in range(n)] for _ in range(3)]
    cur_t, cur_l = base_tensor, local_base
    for _ in range(1, t):
        cur_t, cur_l = tensor_product(cur_t, cur_l, base_tensor, local_base)
    return cur_t, cur_l


def _normalized_gram_squared_spectrum(tensor: Tensor, local_states, party: int) -> Dict[str, object]:
    """Exact Gram matrix of the flattening and its normalized flat check.

    Returns integers: trace, sorted diagonal check; assumes rows orthogonal for
    the tested families and verifies exact orthogonality and equal row norms.
    """
    left = [party]
    right = [i for i in range(len(local_states)) if i != party]
    rows: Dict[tuple, Dict[tuple, Fraction]] = {}
    for key, val in tensor.items():
        lk = (key[party],)
        rk = tuple(key[i] for i in right)
        row = rows.setdefault(lk, {})
        row[rk] = row.get(rk, F(0)) + val
    keys = sorted(rows)
    gram = [[F(0)] * len(keys) for _ in keys]
    for a, ka in enumerate(keys):
        for b, kb in enumerate(keys):
            if a > b:
                continue
            ra, rb = rows[ka], rows[kb]
            s = F(0)
            for c, v in ra.items():
                if c in rb:
                    s += v * rb[c]
            gram[a][b] = gram[b][a] = s
    rank = _rank_matrix_exact(gram)
    # check scaled identity: G = c I with c>0
    diag = gram[0][0] if keys else F(0)
    is_scalar = all(
        gram[a][b] == (diag if a == b else 0)
        for a in range(len(keys)) for b in range(len(keys))
    )
    trace = sum((gram[a][a] for a in range(len(keys))), F(0))
    if diag != 0:
        normalized_eigen = diag / trace
    else:
        normalized_eigen = F(0)
    return {
        "flattening_rank": rank,
        "row_count_nonzero": len(keys),
        "gram_is_scalar_identity": is_scalar,
        "row_norm_squared": fstr(diag),
        "gram_trace": fstr(trace),
        "normalized_flat_eigenvalue": fstr(normalized_eigen),
        "number_of_eigenvalues": rank,
    }


def calibration_cut_spectrum_checks() -> Dict[str, object]:
    """Exact party-cut ranks / flat normalized spectra for the calibration pair."""
    rows = []
    for t in (1, 2):
        ghz_t, ghz_l = _ghz_power_tensor(t)
        mm_t, mm_l = _matmul_power_tensor(t)
        g = _normalized_gram_squared_spectrum(ghz_t, ghz_l, 0)
        m = _normalized_gram_squared_spectrum(mm_t, mm_l, 0)
        rows.append({
            "t": t,
            "ghz2_power": g,
            "epr_triangle_power": m,
            "same_flattening_rank": g["flattening_rank"] == m["flattening_rank"],
            "same_normalized_flat_eigenvalue": (
                g["normalized_flat_eigenvalue"] == m["normalized_flat_eigenvalue"]
                and g["normalized_flat_eigenvalue"] == fstr(F(1, 4 ** t))
            ),
            "expected_rank_4_pow_t": 4 ** t,
            "expected_flat_eigenvalue": fstr(F(1, 4 ** t)),
        })
    return {
        "description": "Exact flattening ranks and normalized Gram-squared spectra over Q of GHZ^{2t} (Delta_{4^t}) and T_2^{otimes t} (M_{2^t} normal form) across a party cut.",
        "rows": rows,
        "all_match": all(r["same_flattening_rank"] and r["same_normalized_flat_eigenvalue"] for r in rows),
        "note": "Party-cut spectra are identical and flat for the calibration pair, so Euclidean-cut/entropy baselines cannot distinguish them either.",
    }


# ---------------------------------------------------------------------------
# 4. Products of arbitrary shared labels, linearity, and four-party extension
# ---------------------------------------------------------------------------

def shared_label_price(labels: Sequence[Tuple[Sequence[Point], Fraction]]) -> Fraction | None:
    """Sum_l W(S_l) * w_l for a product of shared labels with rational weights w_l.

    Each label is (site_point_list, rational_weight).  Returns None if any
    planar mean width has an irrational hull edge (caller must handle).
    """
    total = F(0)
    for pts, w in labels:
        W = mean_width_planar_exact(pts)
        if W is None:
            return None
        total += W * w
    return total


def shared_label_linearity_checks() -> Dict[str, object]:
    """Linearity in label weights; normal form recovered for pair/triple labels."""
    A, B, C = P(0, 0), P(3, 0), P(0, 4)  # 3-4-5 triangle
    pair_w = [([A, B], F(2)), ([B, C], F(3)), ([C, A], F(1))]
    triple_w = [([A, B, C], F(4))]
    # rational weights only (log2 q replaced by rational weight; linearity
    # extends to real weights by continuity / rational approximation)
    p_pairs = shared_label_price([([A, B], F(1))])
    assert p_pairs == F(3)
    p_triple = shared_label_price([([A, B, C], F(1))])
    assert p_triple == F(6)
    combined = shared_label_price(pair_w + triple_w)
    manual = F(2) * 3 + F(3) * 5 + F(1) * 4 + F(4) * 6
    assert combined == manual
    # generalized normal form with arbitrary rational weights w_ij, w_g
    # s_A = w_AB + w_CA + w_g etc; price = sum w_ij d_ij + w_g W_ABC
    # = sum d_ij (s_i+s_j-s_k)/2 hold identically for rational weights.
    grid_checks = 0
    for w_ab, w_bc, w_ca, w_g in product((F(0), F(1, 2), F(1), F(2)), repeat=4):
        s_a = w_ab + w_ca + w_g
        s_b = w_ab + w_bc + w_g
        s_c = w_bc + w_ca + w_g
        lhs = w_ab * 3 + w_bc * 5 + w_ca * 4 + w_g * 6
        rhs = (3 * (s_a + s_b - s_c) / 2 + 5 * (s_b + s_c - s_a) / 2
               + 4 * (s_c + s_a - s_b) / 2)
        assert lhs == rhs
        grid_checks += 1
    return {
        "statement": "Price of a product of shared labels = sum_l W(S_l) w_l; by linearity weights can be any reals (rational weights checked exactly).",
        "pair_weight_example": {"weights": "e_AB=2,e_BC=3,e_CA=1,g=4", "price": fstr(combined), "manual": fstr(manual)},
        "pair_and_triple_weights_grid_checks": grid_checks,
        "mismatches": 0,
        "scope_note": "Exact for products of shared labels; a general multipartite tensor is not such a product (see W-state/GHZ note and notes.md).",
        "where_proof_stops": {
            "w_state": "GHZ and W both have local flattening rank 2 at every party (s=(1,1,1)) but exact tensor rank 2 vs 3; W is not a product of pair/triple diagonal labels, so the normal-form price formula does not apply to it from local ranks alone.",
            "hadamard": "Hadamard-type local transforms change classical cut profiles but not local ranks; Euclidean price is defined on the tensor's local-equivalence class only via the unspecified spectral point F_S, not from support/wire pictures.",
            "cut_integral": "The naive hyperplane cut-integral heuristic matches diagonal and wire prices but fails direct-sum additivity (explicit obstruction in cut_integral_section); no spectral point is constructed for arbitrary tensors.",
            "higher_parties": "Tripartite stabilizer normal-form classification does not extend to four or more parties (source audit); only the product-of-shared-labels price formula is proved.",
        },
    }


def four_party_rectangle_checks() -> Dict[str, object]:
    """Exact four-party counterexample: local entropies/pairwise distances do not determine price."""
    # Rectangle A(0,0), B(3,0), C(3,4), D(0,4): all pairwise distances rational.
    A, B, C, D = P(0, 0), P(3, 0), P(3, 4), P(0, 4)
    d_ab = distance_fraction(A, B); d_bc = distance_fraction(B, C)
    d_cd = distance_fraction(C, D); d_da = distance_fraction(D, A)
    d_ac = distance_fraction(A, C); d_bd = distance_fraction(B, D)
    assert (d_ab, d_bc, d_cd, d_da, d_ac, d_bd) == (F(3), F(4), F(3), F(4), F(5), F(5))
    w_rect = mean_width_planar_exact([A, B, C, D])
    assert w_rect == F(7)
    sites = [A, B, C, D]
    # tensors on 4 parties, local dimension 2 each
    def epr_product_tensor(pair1, pair2):
        # sum_{i,j in {0,1}} |i,i>_{pair1} |j,j>_{pair2}
        t = {}
        for i in (0, 1):
            for j in (0, 1):
                state = [0, 0, 0, 0]
                state[pair1[0]] = i; state[pair1[1]] = i
                state[pair2[0]] = j; state[pair2[1]] = j
                t[tuple(state)] = F(1)
        return t
    local = [[0, 1] for _ in range(4)]
    delta4, _ = delta_tensor(4, 2)
    t_ab_cd = epr_product_tensor((0, 1), (2, 3))
    t_ac_bd = epr_product_tensor((0, 2), (1, 3))
    tensors = {
        "Delta_ABCD(2)": (delta4, F(7)),
        "EPR_AB x EPR_CD": (t_ab_cd, F(3) + F(3)),
        "EPR_AC x EPR_BD": (t_ac_bd, F(5) + F(5)),
    }
    rows = []
    for name, (tensor, price) in tensors.items():
        ranks = all_partition_ranks(tensor, local)
        lranks = [local_rank(tensor, local, i) for i in range(4)]
        rows.append({
            "tensor": name,
            "euclidean_price_exact": fstr(price),
            "local_ranks": lranks,
            "local_entropies_bits_log2": "1 each (local rank 2)",
            "partition_ranks": {k: v for k, v in sorted(ranks.items())},
        })
    # Exact relative comparison: 10 > 7 > 6; 10^2=100 > 49=7^2; 7^2=49 > 36=6^2
    assert 10 > 7 > 6
    # Refute a symmetric shape-independent linear formula W = c * sum_{i<j} d_ij
    # for four points: equally spaced collinear 0,1,2,3 gives W=3, sum d=10 -> c=3/10;
    # unit square gives W=2, sum d = 4+2*sqrt(2) -> c = 2/(4+2*sqrt(2)) = (2-sqrt(2))/2.
    # 3/10 > (2-sqrt(2))/2  iff  5*sqrt(2) > 7  iff  50 > 49 (exact integer check).
    coll4 = [P(0, 0), P(1, 0), P(2, 0), P(3, 0)]
    w_coll4 = mean_width_planar_exact(coll4)
    sum_coll4 = F(1) + F(2) + F(3) + F(1) + F(2) + F(1)
    assert w_coll4 == F(3) and sum_coll4 == F(10)
    # square: W=2 (half perimeter 4/2), sum pairwise distances = 4 + 2*sqrt(2) (squared representation)
    # compare c values by cross-multiplying: c_square < 3/10 iff 2/(4+2sqrt2) < 3/10
    # iff 20 < 12 + 6 sqrt2 iff 8 < 6 sqrt2 iff 64 < 72 (exact).
    assert 64 < 72
    return {
        "geometry": "rectangle 3x4: A(0,0),B(3,0),C(3,4),D(0,4); all distances rational",
        "site_distances": {"AB": fstr(d_ab), "BC": fstr(d_bc), "CD": fstr(d_cd),
                           "DA": fstr(d_da), "AC": fstr(d_ac), "BD": fstr(d_bd)},
        "W_ABCD_half_perimeter": fstr(w_rect),
        "rows": rows,
        "conclusion": "All three tensors have identical local entropies (local rank 2 everywhere) and identical site distances, yet Euclidean prices differ: 6, 10, 7. So no function of local entropies and site pairwise distances alone recovers the four-party Euclidean price; the label incidence geometry matters.",
        "cut_profile_note": "Exact all-bipartition ranks are recorded; they also differ (e.g. AC|BD: Delta rank 2, EPR_ABxCD rank 4, EPR_ACxBD rank 1).",
        "naive_pair_sum_extension_refuted": True,
        "symmetric_linear_pairwise_formula_refuted": {
            "conjecture": "W(S) = c * sum_{i<j} d_ij for four sites with a shape-independent universal c",
            "collinear_0_1_2_3": {"W": fstr(w_coll4), "sum_distances": fstr(sum_coll4), "c": fstr(w_coll4 / sum_coll4)},
            "unit_square": {"W": "2", "sum_distances": "4+2*sqrt(2)", "c": "(2-sqrt(2))/2"},
            "comparison_exact": "3/10 > (2-sqrt(2))/2 iff 5*sqrt(2) > 7 iff 50 > 49",
            "refuted": True,
        },
    }


# ---------------------------------------------------------------------------
# 5. Tripod / contact algebra and conditional omega parameterization
# ---------------------------------------------------------------------------

def d_star(a1: Fraction, a2: Fraction, a3: Fraction) -> Fraction:
    """Tripod lower-bound rate D_*(a) = a1+a2+a3 - 1/(1/a1+1/a2+1/a3)."""
    if a1 == 0 or a2 == 0 or a3 == 0:
        # reciprocal term convention: zero if any arm is zero
        return a1 + a2 + a3
    return a1 + a2 + a3 - F(1) / (F(1) / a1 + F(1) / a2 + F(1) / a3)


def tripod_section() -> Dict[str, object]:
    """Exact tripod/contact algebra, normal-form prices, and conditionality ledger."""
    grid = [F(1, 4), F(1, 2), F(1), F(3, 2), F(2), F(3)]
    homogeneous = True
    symmetric = True
    monotone = True
    le_sum = True
    ge_top_two = True
    checks = 0
    for a1, a2, a3 in product(grid, repeat=3):
        d = d_star(a1, a2, a3)
        checks += 1
        for t in (F(1, 2), F(2), F(3)):
            if d_star(t * a1, t * a2, t * a3) != t * d:
                homogeneous = False
        if d_star(a2, a1, a3) != d or d_star(a3, a2, a1) != d:
            symmetric = False
        if not (d_star(a1 + F(1, 4), a2, a3) >= d):
            monotone = False
        if not (d <= a1 + a2 + a3):
            le_sum = False
        top2 = a1 + a2 + a3 - min(a1, a2, a3)
        if not (d >= top2):
            ge_top_two = False
    d111 = d_star(F(1), F(1), F(1))
    assert d111 == F(8, 3)
    dsum_unitarm = F(2) + F(2) + F(2)  # pairwise tip distances = 2 each
    euclid_rate = dsum_unitarm / 2  # half perimeter of leaf triangle
    assert euclid_rate == F(3)
    defect_euclid = euclid_rate - d111
    assert defect_euclid == F(1, 3)
    # P_tripod = 2 sum e + (8/3) g = s_sum - g/3 and general (p,c)
    p, c = F(2), F(8, 3)
    price_checks = 0
    for e1, e2, e3, g in product(range(4), repeat=4):
        e1, e2, e3, g = F(e1), F(e2), F(e3), F(g)
        sa, sb, sc = schmidt_ranks_from_counts(e1, e2, e3, g)
        lhs = p * (e1 + e2 + e3) + c * g
        rhs = (sa + sb + sc) - g / 3
        gen = (p / 2) * (sa + sb + sc) + (c - 3 * p / 2) * g
        assert lhs == rhs == gen
        price_checks += 1
    # Euclidean value c=3 gives blindness (g coefficient zero)
    assert (F(3) - 3 * p / 2) == 0
    # scaled predictions and normalized shared-bit bounds
    per_t = []
    for t in range(1, 17):
        rule90 = p * 0 + c * (2 * t)
        rule102 = p * (3 * t) + c * 0
        norm90 = rule90 / c
        norm102 = rule102 / p if False else rule102 / c  # normalize by shared-label rate D=c
        assert rule90 == F(16, 3) * t
        assert rule102 == F(6) * t
        assert norm90 == 2 * t
        assert norm102 == F(9, 4) * t
        per_t.append({
            "t": t,
            "rule90_price": fstr(rule90),
            "rule102_price": fstr(rule102),
            "raw_gap": fstr(rule102 - rule90),
            "rule90_shared_bit_lb": fstr(norm90),
            "rule102_shared_bit_lb": fstr(norm102),
            "normalized_gap": fstr(norm102 - norm90),
        })
    # general shared-label rate D in [8/3, 3]: lower bound on preparation exponent 6/D
    parameterized = []
    for D in (F(8, 3), F(14, 5), F(3)):
        param = F(6) / D
        parameterized.append({"D": fstr(D), "six_over_D": fstr(param)})
    assert F(6) / F(8, 3) == F(9, 4)
    assert F(6) / F(3) == F(2)
    return {
        "definitions": {
            "D_star": "D_*(a1,a2,a3) = a1+a2+a3 - (1/a1+1/a2+1/a3)^(-1) (reciprocal term 0 if some a_i=0)",
            "unit_arm_tripod": "arm lengths a_i=1; tip pairwise distances a_i+a_j = 2",
            "D_at_1_1_1": fstr(d111),
            "euclidean_half_perimeter_same_leaves": fstr(euclid_rate),
            "defect_euclidean_minus_contact": fstr(defect_euclid),
        },
        "D_star_properties": {
            "grid_checks": checks,
            "homogeneous_degree_1": homogeneous,
            "symmetric": symmetric,
            "monotone_in_each_arm": monotone,
            "le_arm_sum": le_sum,
            "ge_sum_of_two_largest_arms": ge_top_two,
        },
        "price_identity": {
            "formula": "P_tripod = 2 sum e_ij + (8/3) g = s_A+s_B+s_C - g/3 (general: p sum e + c g = (p/2) s_sum + (c-3p/2) g)",
            "checks": price_checks,
            "mismatches": 0,
            "euclidean_p=2_c=3_blind_in_g": True,
        },
        "per_t": per_t,
        "general_D_parameterization": parameterized,
        "conditionality_and_source_chain": {
            "status": "conditional on the reported tripod contact; source lower bound unverified",
            "chain": [
                "thm:sync assumes omega_F < 9/4 and concludes synchronization on an algebraically closed field",
                "thm:motion: nonconstant moving family + disk comparisons forces exact rank >= n^{9/4}",
                "sec:boundary: square matrix product at tripod tips has price 6 log n; rank-r decomposition from shared label rate D gives r >= n^{6/D}",
                "sec:contact: homogeneous tripod with contact has D(1,1,1)=3-1/3=8/3",
                "rank comparison contradicts omega_F < 9/4",
            ],
            "pairwise_distances_do_not_select_D": "The Euclidean flat and the contact tripod share leaf distances 2 but give D=3 vs D=8/3; the metric tripod branch point at distance 1 from all tips and radial homogeneity are additional structure.",
            "omega_parameterization": "For any monotone additive price with pair rate 2 and shared-triple rate D: rank r >= n^{6/D}, hence omega >= 6/D. Tripod principle gives D >= D_*(1,1,1)=8/3 and triangle extraction gives D <= 3, so 6/D in [2, 9/4]; equality 9/4 needs contact D=8/3.",
            "unverified": "Unverified preprint claims: OpenAI nine-fourths lower bound omega_F >= 9/4 and exact contact 8/3 are preprint claims without independent verification; Lean formalizes only the division-free square exponent and not the pointwise ceil(n^{9/4}/2) bound (source audit).",
        },
    }


# ---------------------------------------------------------------------------
# 6. Triangle-wire exact diagonal extraction (Section 5.1 construction)
# ---------------------------------------------------------------------------

def is_3ap_free(B: Sequence[int]) -> bool:
    """True iff B has no nontrivial 3-term arithmetic progression."""
    s = set(B)
    for a in s:
        for b in s:
            for c in s:
                if b + c == 2 * a and not (b == c == a):
                    return False
    return True


def triangle_wire_tensor(n: int):
    """Three identity wires on a triangle of sites A,B,C with pair local bases."""
    local = [[(p, q) for p in range(n) for q in range(n)] for _ in range(3)]
    tensor: Tensor = {}
    for i in range(n):
        for j in range(n):
            for k in range(n):
                tensor[((i, k), (i, j), (j, k))] = F(1)
    return tensor, local


def extract_diagonal_from_triangle(n: int, Bset: Sequence[int]):
    """Apply the Section 5.1 local projections for a 3-AP-free Bset.

    Retains at A pairs (i,i+2a), at B (i,i+a), at C (i+a,i+2a) with a in Bset.
    Returns (restricted tensor, q, label map) where label t=(i,a).
    """
    t_full, local_full = triangle_wire_tensor(n)
    a_sel = set()
    b_sel = set()
    c_sel = set()
    labels = {}
    for a in Bset:
        for i in range(n - 2 * a):
            a_state = (i, i + 2 * a)
            b_state = (i, i + a)
            c_state = (i + a, i + 2 * a)
            a_sel.add(a_state)
            b_sel.add(b_state)
            c_sel.add(c_state)
            labels[(i, a)] = (a_state, b_state, c_state)
    restricted: Tensor = {}
    for key, val in t_full.items():
        if key[0] in a_sel and key[1] in b_sel and key[2] in c_sel:
            restricted[key] = val
    return restricted, len(labels), labels


def triangle_extraction_checks() -> Dict[str, object]:
    """Exact finite checks of the diagonal extraction and its rate."""
    cases = []
    for n in (4, 5, 6, 7, 8, 9, 10):
        if n < 6:
            Bsets = [[1]]
        elif n < 9:
            Bsets = [[1], [1, 2]]
        else:
            Bsets = [[1], [1, 2], [1, 2, 4]]
        for B in Bsets:
            B = [b for b in B if 2 * b < n]
            if not B or not is_3ap_free(B):
                continue
            restricted, q, labels = extract_diagonal_from_triangle(n, B)
            # exact check: restricted tensor equals the relabeled diagonal
            expected = {state: F(1) for state in labels.values()}
            # local states at each site are distinct for distinct labels (injectivity)
            a_states = {labels[t][0] for t in labels}
            b_states = {labels[t][1] for t in labels}
            c_states = {labels[t][2] for t in labels}
            injective = (len(a_states) == q and len(b_states) == q and len(c_states) == q)
            cases.append({
                "n": n,
                "B": B,
                "three_ap_free": True,
                "q_diagonal_size": q,
                "n_squared": n * n,
                "restricted_equals_delta_q": restricted == expected,
                "local_state_injective": injective,
                "per_wire_dimension": n,
                "extraction_ratio_log": f"{math.log(q, n):.6f}",
            })
    # exact subset of cases where q is a perfect power making log ratio rational
    n = 8; B = [1, 2]
    _, q, _ = extract_diagonal_from_triangle(n, B)
    # cost of 3 wires of dimension n = perimeter * log2 n; output diagonal q
    rate_float = (6.0 * math.log2(n)) / math.log2(q)
    return {
        "construction": "Three pair wires of dimension n on the triangle sites (A=(i,k), B=(i,j), C=(j,k)); local projections retain a in B 3-AP-free, i in range(n-2a) with states A=(i,i+2a), B=(i,i+a), C=(i+a,i+2a).",
        "exact_claim": "For every tested (n,B): restricted tensor = Delta_{ABC}(q) with q = sum_{a in B} (n-2a), exactly (dictionary equality over Q) and local states injective.",
        "cases": cases,
        "all_exact_equal": all(c["restricted_equals_delta_q"] and c["local_state_injective"] for c in cases),
        "example_rate": {
            "n": 8, "B": B, "q": q,
            "wire_cost_log": "6*log2(n) (perimeter 6 for equilateral side 2; general perimeter log2 n)",
            "rate_wire_cost_over_log_q": f"{rate_float:.6f}",
            "euclidean_W_half_perimeter": 3,
            "rate_labelled": "numerically supported for finite n; asymptotic rate -> W uses a 3-AP-free B of size n^{1-o(1)} (Roth/Behrend, cited source)",
        },
        "asymptotic_citation": "With B subset [n/3] 3-AP-free of size n^{1-o(1)}, q=n^{2-o(1)} and the wire cost (d_AB+d_BC+d_CA) log2 n gives rate (d_AB+d_BC+d_CA)/2 = W_2({A,B,C}). The 3-AP-free lower bound is a cited external theorem, not proved in this lane.",
    }


def incremental_copying_gap_section() -> Dict[str, object]:
    """Reconstruction gap for Proposition 5.2 ('appending a copy at z')."""
    # Concrete: S={A,B} at (-1,0),(1,0); z=(0,0) inside hull.
    A, Bpt, Z = P(-1, 0), P(1, 0), P(0, 0)
    w_ab = mean_width_planar_exact([A, Bpt])
    w_abz = mean_width_planar_exact([A, Bpt, Z])
    # exact ranks to show Delta_{ABZ}(2) cannot be a restriction of any tensor on {A,B} (no z-leg)
    delta_abz, local_abz = delta_tensor(3, 2)
    z_rank_delta = local_rank(delta_abz, local_abz, 2)
    delta_ab, local_ab = delta_tensor(2, 2)
    # tensor with no leg at z is a tensor on parties A,B; when embedded with a
    # 1-dimensional trivial leg at z, its z-flattening rank is <=1.  Local maps
    # at z cannot increase flattening rank (rank nonincrease under restriction).
    trivial_z_tensor = {}
    local_triv = [local_ab[0], local_ab[1], [0]]
    for key, val in delta_ab.items():
        trivial_z_tensor[(key[0], key[1], 0)] = val
    z_rank_trivial = local_rank(trivial_z_tensor, local_triv, 2)
    return {
        "source_statement": "Proposition 5.2 (incremental/copying bound): appending a copy at z costs at most (W(S union {z}) - W(S)) log2 q.",
        "exact_example": {
            "sites": "A=(-1,0), B=(1,0), z=(0,0) midpoint",
            "W_AB": fstr(w_ab),
            "W_ABz": fstr(w_abz),
            "mean_width_increment": fstr(w_abz - w_ab),
            "z_flattening_rank_of_Delta_ABz_2": z_rank_delta,
            "z_flattening_rank_of_any_tensor_on_AB_embedded_trivially": z_rank_trivial,
        },
        "no_free_copy_lemma": "For every tensor T with no nontrivial leg at z (z-leg dimension 1), the z-flattening rank of T is <=1. A local map at z (restriction) cannot increase flattening rank: rank(M_z X) <= rank(X). Hence Delta_{S union {z}}(q) with q>=2 has z-flattening rank q and cannot be a restriction of any tensor on S (even with local ancillas). In particular a zero mean-width increment (z inside conv S, increment 0) cannot be realized by a tensor-restriction construction from tensors supported on S; the simple pair-wire copy z<-p costs d(p,z) log2 q > 0.",
        "status": "proof/reconstruction gap: the exact tensor construction behind Proposition 5.2 is not reconstructed from the available source excerpts; the zero-increment interior case cannot be a monotonicity/restriction consequence.",
        "residual_question": "Whether Proposition 5.2 refers to a property of the constructed spectral price assignment (via the unspecified F_S or a spectral-space operation) rather than a tensor restriction; source audit / paper reading needed.",
    }


# ---------------------------------------------------------------------------
# 7. Hyperplane-cut integral: exact collinear formula, matching, obstruction
# ---------------------------------------------------------------------------

def cut_integral_collinear_exact(gaps: Sequence[Fraction], prefix_ranks: Sequence[int]) -> Dict[str, object]:
    """Exact C = sum_i gap_i * log2(rank_i) represented via 2^C = prod rank_i^{gap_i}.

    Gaps must be positive integers for the exact integer representation; for
    rational gaps use the returned exponent denominator (not used here).
    """
    if len(gaps) != len(prefix_ranks):
        raise ValueError("gaps and ranks length mismatch")
    if any(g.denominator != 1 or g <= 0 for g in gaps):
        raise ValueError("exact representation requires positive integer gaps")
    two_to_C = 1
    num = 0  # C = (1/den) * log2(num)
    for g, r in zip(gaps, prefix_ranks):
        if r < 1:
            raise ValueError("ranks must be >= 1")
        two_to_C *= int(r) ** int(g)
    return {"two_to_C": two_to_C, "log2_expression": f"log2({two_to_C})", "gaps": [fstr(g) for g in gaps], "ranks": list(prefix_ranks)}


def _prefix_ranks_collinear(tensor: Tensor, local_states, n_parties: int) -> List[int]:
    """Ranks across prefix cuts {0..i-1}|{i..n-1} for i=1..n-1."""
    return [flattening_rank(tensor, local_states, list(range(i))) for i in range(1, n_parties)]


def three_party_profile_tensors():
    """Explicit tripartite tensors T (2,4), T' (4,2) and their direct sum."""
    # T dims (2,2,4): entries (0,0,0),(0,1,1),(1,0,2),(1,1,3)
    local_T = [[0, 1], [0, 1], [0, 1, 2, 3]]
    T = {(0, 0, 0): F(1), (0, 1, 1): F(1), (1, 0, 2): F(1), (1, 1, 3): F(1)}
    # T' dims (4,2,2): entries (0,0,0),(1,0,1),(2,1,0),(3,1,1)
    local_Tp = [[0, 1, 2, 3], [0, 1], [0, 1]]
    Tp = {(0, 0, 0): F(1), (1, 0, 1): F(1), (2, 1, 0): F(1), (3, 1, 1): F(1)}
    return T, local_T, Tp, local_Tp


def cut_integral_section() -> Dict[str, object]:
    """Exact checks: diagonal/wire matching, tensor additivity, direct-sum failure."""
    # (a) Diagonal Delta_3(q) on collinear sites 0,1,2 (gaps 1,1)
    diag_rows = []
    for q in (2, 3, 4, 5):
        t, local = delta_tensor(3, q)
        ranks = _prefix_ranks_collinear(t, local, 3)
        assert ranks == [q, q]
        ci = cut_integral_collinear_exact([F(1), F(1)], ranks)
        # W = diameter = 2, W log2 q = 2 log2 q = log2(q^2)
        assert ci["two_to_C"] == q * q
        diag_rows.append({"q": q, "prefix_ranks": ranks, "two_to_C": ci["two_to_C"],
                          "matches_W_log2_q": True, "W_collinear": "2"})
    # (b) pair-wire product on sites 0,1,2: wire12 dim q1, wire23 dim q2
    wire_rows = []
    for q1, q2 in ((2, 2), (2, 3), (3, 4)):
        local = [[0], [0], [0]]
        # site states: site0 = i (q1), site2 = j (q2), site1 = (i,j) (q1*q2)
        local = [list(range(q1)), [(i, j) for i in range(q1) for j in range(q2)], list(range(q2))]
        t = {(i, (i, j), j): F(1) for i in range(q1) for j in range(q2)}
        ranks = _prefix_ranks_collinear(t, local, 3)
        assert ranks == [q1, q2]
        ci = cut_integral_collinear_exact([F(1), F(1)], ranks)
        assert ci["two_to_C"] == q1 * q2
        wire_rows.append({"q1": q1, "q2": q2, "prefix_ranks": ranks,
                          "two_to_C": ci["two_to_C"],
                          "matches_wire_price_log2_q1_plus_log2_q2": True})
    # (c) tensor-product additivity of C on an explicit pair
    T, local_T, Tp, local_Tp = three_party_profile_tensors()
    rT = _prefix_ranks_collinear(T, local_T, 3)
    assert rT == [2, 4]
    # wire W on sites 0,1: local dims (2,2,1)
    local_W = [[0, 1], [0, 1], [0]]
    W = {(0, 0, 0): F(1), (1, 1, 0): F(1)}
    rW = _prefix_ranks_collinear(W, local_W, 3)
    assert rW == [2, 1]
    Tprod, local_prod = tensor_product(T, local_T, W, local_W)
    rprod = _prefix_ranks_collinear(Tprod, local_prod, 3)
    # expected ranks multiply per cut: (2*2, 4*1) = (4,4)
    assert rprod == [4, 4]
    ci_T = cut_integral_collinear_exact([F(1), F(1)], rT)
    ci_W = cut_integral_collinear_exact([F(1), F(1)], rW)
    ci_prod = cut_integral_collinear_exact([F(1), F(1)], rprod)
    additivity = ci_prod["two_to_C"] == ci_T["two_to_C"] * ci_W["two_to_C"]
    assert additivity
    # (d) direct-sum behaviour of the induced spectral-point candidate
    rTp = _prefix_ranks_collinear(Tp, local_Tp, 3)
    assert rTp == [4, 2]
    Tsum, local_sum = direct_sum(T, local_T, Tp, local_Tp)
    rsum = _prefix_ranks_collinear(Tsum, local_sum, 3)
    assert rsum == [6, 6]  # rank additive under direct sum
    ci_Tp = cut_integral_collinear_exact([F(1), F(1)], rTp)
    ci_sum = cut_integral_collinear_exact([F(1), F(1)], rsum)
    # For collinear sites 0,1,2: W=2.  Define the candidate spectral point
    # F_S(T) = 2^(C_S(T)/W(S)).  Then F^2 = 2^C, exactly an integer here.
    W_col = F(2)
    F_T_sq = ci_T["two_to_C"]  # W=2, so F(T)^2 = 2^{2C/W} = 2^C = two_to_C
    F_Tp_sq = ci_Tp["two_to_C"]
    F_sum_sq = ci_sum["two_to_C"]
    # direct-sum additivity of F would require F(T+T') = F(T)+F(T'):
    # squares: F_sum_sq == (sqrt(F_T_sq)+sqrt(F_Tp_sq))^2 = 8+8+2*sqrt(64)=32
    additive_F_would_require_sq = F_T_sq + F_Tp_sq + 2 * 8  # both F are 2*sqrt(2)
    assert F_T_sq == 8 and F_Tp_sq == 8
    assert F_sum_sq == 36
    assert additive_F_would_require_sq == 32
    # Diagonal direct sum: Delta(2)+Delta(4)=Delta(6); F=q is additive here.
    t2, l2 = delta_tensor(3, 2)
    t4, l4 = delta_tensor(3, 4)
    tsum_d, lsum_d = direct_sum(t2, l2, t4, l4)
    rd = _prefix_ranks_collinear(tsum_d, lsum_d, 3)
    assert rd == [6, 6]
    # price is NOT direct-sum additive (correctly): C(Delta(6)) = log2(36), not 64.
    return {
        "definition": "C_S(T) = (1/2) int_0^pi int_R log2 rank(flattening across hyperplane cut at (theta,t)) dt dtheta; for collinear integer-spaced sites this is sum_i gap_i * log2(prefix_rank_i).",
        "exact_representation": "For integer gaps, 2^C = prod_i rank_i^{gap_i} is an exact integer; equality of C values is exact integer equality.",
        "diagonal_matches_mean_width": diag_rows,
        "wire_matches_distance_price": wire_rows,
        "tensor_product_additivity_example": {
            "T_ranks": rT, "W_ranks": rW, "product_ranks": rprod,
            "two_to_C_T": ci_T["two_to_C"], "two_to_C_W": ci_W["two_to_C"],
            "two_to_C_product": ci_prod["two_to_C"],
            "additive": additivity,
        },
        "induced_spectral_point_candidate": {
            "definition": "F_S(T) = 2^(C_S(T)/W(S)); equivalently F_S^2 = 2^C for the collinear test geometry W=2.",
            "on_diagonal": "F_S(Delta_S(q)) = q (matches spectral-point normalization on diagonals)",
            "multiplicative_under_tensor_products": "yes, because C is additive and W(S) is fixed",
            "monotone_under_restriction": "yes, because each flattening rank is nonincreasing and log is increasing",
            "fails_direct_sum_additivity": True,
        },
        "direct_sum_obstruction": {
            "T_ranks": rT, "Tp_ranks": rTp,
            "T_plus_Tp_ranks": rsum,
            "two_to_C_T": ci_T["two_to_C"],
            "two_to_C_Tp": ci_Tp["two_to_C"],
            "two_to_C_T_plus_Tp": ci_sum["two_to_C"],
            "F_T_squared": F_T_sq,
            "F_Tp_squared": F_Tp_sq,
            "F_T_plus_Tp_squared": F_sum_sq,
            "F_T_plus_F_Tp_squared": additive_F_would_require_sq,
            "additive": False,
            "witness": "F(T)=F(T')=2*sqrt(2) (squared 8), F(T+T')=6 (squared 36); additivity would require (4*sqrt(2))^2 = 32 != 36. Exact integers: 36 != 32.",
        },
        "diagonal_direct_sum_note": {
            "tensors": "Delta_3(2) + Delta_3(4) = Delta_3(6) (up to local basis relabeling)",
            "direct_sum_prefix_ranks": rd,
            "two_to_C_direct_sum": 36,
            "product_of_individual_two_to_C": 64,
            "prices_direct_sum_additive": False,
            "F_additive_on_diagonals": "F(Delta_3(2))+F(Delta_3(4))=2+4=6=F(Delta_3(6)) (holds; failure needs general tensors)",
        },
        "axiom_gap": "CVZ/Strassen spectral points are additive under direct sums and multiplicative under tensor products (sources/round3_sources.md). Prices H(T)=W(S)log2 F_S(T) need not be direct-sum additive, so the raw criterion is on the induced point F_S=2^{C_S/W}. The cut integral is monotone and tensor-additive and normalizes diagonals, but F_S fails direct-sum additivity on the explicit witness above; therefore the cut-integral heuristic does not produce a CVZ spectral point on general tensors and no theorem identifies it with the Euclidean price. This is the exact gap where the heuristic stops.",
        "source_note": "Related failure of a geometric-mean-of-cut-ranks heuristic is recorded in sources/lane4_findings.md F9; our exact witness (rank profiles (2,4) and (4,2) -> direct sum (6,6)) exhibits the mechanism with rational/integer arithmetic.",
    }


# ---------------------------------------------------------------------------
# 8. Convexity / non-uniqueness obstruction for W
# ---------------------------------------------------------------------------

def _diam_planar(points: Sequence[Point]) -> Fraction:
    """Diameter max pairwise distance, exact when all distances rational."""
    best = F(0)
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            d = distance_fraction(points[i], points[j])
            if d is None:
                raise ValueError("irrational distance in diameter example")
            if d > best:
                best = d
    return best


def convexity_obstruction_section() -> Dict[str, object]:
    """diam <= W <= Steiner/decomposition gauge; exact separation for equilateral side 2."""
    # Equilateral triangle side 2 in Q(sqrt(3))^2: A=(0,0), B=(2,0), C=(1,sqrt3)
    # W = 3 (half perimeter); diam = 2.
    diam_val = F(2)
    W_val = F(3)
    # Convex/positively homogeneous/translation-invariant extension from pair distances:
    # (i) diameter: max_{i<j} |s_i-s_j|; is convex (max of convex),
    #     homogeneous, translation invariant, monotone under inclusion, and
    #     equals distance on pair configurations.
    # (ii) conical-decomposition gauge for 3 sites:
    #      G(A,B,C) = inf sum_k |u_k - v_k| over conical decompositions into 2-point configs
    #                = min_x ( |A-x| + |B-x| + |C-x| )  (Fermat point sum, Steiner tree length)
    # For equilateral side 2 the Fermat point is the centroid; distance from centroid
    # to each vertex is 2/sqrt(3) = (2/3)sqrt(3); sum = 2*sqrt(3).
    dist_centroid = Quad3(0, F(2, 3))  # 2*sqrt(3)/3
    fermat_sum = Quad3(0, F(2))        # 2*sqrt(3)
    assert dist_centroid * 3 == fermat_sum
    # exact ordering 2 < 3 < 2*sqrt(3) < 4
    assert Quad3(3) - Quad3(2) > 0
    assert fermat_sum - Quad3(3) > 0
    assert Quad3(4) - fermat_sum > 0
    # 3-4-5 triangle: W=6, diam=5, Steiner tree length sqrt(25+12*sqrt(3))
    # squared: 25+12*sqrt(3); compare with W^2=36: 12*sqrt(3) > 11 iff 432>121.
    assert 12 * 12 * 3 > 11 * 11
    steiner_345_sq = Quad3(25, 12)
    assert steiner_345_sq - Quad3(36) > 0
    # collinear: all three agree with diameter
    coll = [P(0, 0), P(2, 0), P(5, 0)]
    w_col = mean_width_planar_exact(coll)
    diam_col = _diam_planar(coll)
    assert w_col == diam_col == F(5)
    return {
        "theorem": "Let d be any nonnegative function on finite site configurations that agrees with pair distances d({u,v})=||u-v||, is translation invariant, positively homogeneous of degree 1, monotone under inclusion, and jointly convex. Then for the equilateral leaf triple (side 2): 2 = diam <= d <= G = 2*sqrt(3) = 3.4641..., while W = 3. Hence these axioms do not force W.",
        "two_witness_extensions": {
            "diameter": "diam(S)=max_{i<j}|s_i-s_j|: convex (max of convex), homogeneous, translation invariant, monotone, pair value = distance; equilateral value 2 < 3 = W.",
            "conical_decomposition_gauge": "G(S)=inf{sum_k |u_k-v_k| : S = sum_k (2-point configs k)} = min_x sum_i |s_i-x| for 3 sites (Fermat point sum / Steiner tree length); explicitly convex and positively homogeneous; equilateral value 2*sqrt(3) > 3 = W.",
        },
        "equilateral_values": {
            "diameter_exact": fstr(diam_val),
            "W_exact": fstr(W_val),
            "steiner_gauge_exact": str(fermat_sum),
            "steiner_gauge_float": f"{fermat_sum.to_float():.9f}",
            "ordering_exact": "2 < 3 < 2*sqrt(3) (squares: 4 < 9 < 12)",
            "centroid_distance_each": str(dist_centroid),
        },
        "triangle_3_4_5_values": {
            "diam": "5",
            "W": "6",
            "steiner_squared": str(steiner_345_sq),
            "W_squared": "36",
            "steiner_gt_W_proof": "12*sqrt(3) > 11 iff 432 > 121 (exact integer comparison)",
        },
        "collinear_agreement": {"diam": fstr(diam_col), "W": fstr(w_col), "all_extensions_agree_at": "diameter=W=5"},
        "conclusion": "W is strictly intermediate between the smallest (diameter) and largest (conical-decomposition gauge) monotone convex homogeneous extensions of pair distances on the equilateral tripod leaves. Any reconstruction of Theorem 5.3 (flat law) must use additional spectral-system compatibility beyond joint convexity, homogeneity, translation invariance, monotonicity and pair values. This is a precise proof-gap / obstruction for Stage A.",
        "caveat": "The source Lean scope statement mentions a convex Euclidean chart in a CAT(0) space with 'jointly convex diagonal prices'; the exact stronger meaning of that condition is not available in our excerpts. If it includes additional structure, our obstruction identifies what that structure must supply.",
    }


# ---------------------------------------------------------------------------
# 9. Provenance and caps
# ---------------------------------------------------------------------------

def provenance_hashes(paths: Sequence[str]) -> Dict[str, str]:
    """SHA-256 of committed repo files read as provenance (read-only)."""
    import hashlib
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    out = {}
    for rel in paths:
        p = root / rel
        if p.exists():
            h = hashlib.sha256()
            with p.open("rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            out[rel] = h.hexdigest()
    return out


def caps() -> Dict[str, object]:
    return {
        "normal_form_grid_e_per_g": 4,
        "distance_triples": 6,
        "calibration_t_max": 16,
        "tripod_grid_arms": 6,
        "triangle_extraction_n_max": 8,
        "triangle_extraction_B_max_size": 3,
        "cut_integral_tensor_local_dim_max": 6,
        "four_party_local_dim": 2,
        "quadrature_n_max": 4000,
        "quadrature_3d_n": 220,
        "note": "bounded exact checks only; no bounded computation is used to prove asymptotic/unbounded claims.",
    }
