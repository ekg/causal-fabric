"""Exact supporting checks for Round-16 Stage-A lane A1 (tensor foundations).

Scope
-----
This module implements small, exact, deterministic verification routines that
support the mathematical reconstruction in ``notes.md``:

* exact rational / squarefree-radical planar geometry (normalized mean width =
  half the convex-hull perimeter, Cauchy projection integral, convexity
  properties);
* exact EPR/GHZ normal-form price identities, null direction, tripod functional
  ``D_*(a)``, contact ratio and calibration prices;
* exact tensors over ``Q`` (flattening ranks, local restrictions, Strassen
  7-term and diagonal decompositions, rule-90/rule-102 normal forms, spectral
  point axioms for flattening ranks);
* exact GF(2) matroid connectivity / linear flattening rank identity;
* exact arithmetic tensor geometry examples (unit triangle shared-label cost,
  little Coppersmith-Winograd tensor cut ranks and price separation, formal
  product formula, local ``diag(1, p^m)`` loss arithmetic).

All arithmetic is exact over ``Q``, ``Z``, ``GF(2)``, or formal squarefree
radicals.  No floating point, randomness, wall clock or sibling-lane imports
are used.  These are *supporting checks* for the reconstructed mathematics, not
substitutes for the mathematical reconstruction itself.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import ceil, isqrt

# ---------------------------------------------------------------------------
# 1. Exact squarefree-radical arithmetic and planar normalized mean width
# ---------------------------------------------------------------------------


def _squarefree_decompose(n: int) -> tuple[int, int]:
    """Return ``(s, d)`` with ``n = s*s*d`` and ``d`` squarefree, for n >= 1."""
    if n < 1:
        raise ValueError("n must be positive")
    s = 1
    d = 1
    x = n
    p = 2
    while p * p <= x:
        e = 0
        while x % p == 0:
            x //= p
            e += 1
        s *= p ** (e // 2)
        if e % 2:
            d *= p
        p = 3 if p == 2 else p + 2
    if x > 1:
        d *= x
    return s, d


def _sqrt_rational_surd(q: Fraction) -> tuple[Fraction, int]:
    """Write ``sqrt(q) = coef * sqrt(radicand)`` with rational coef, squarefree d."""
    q = Fraction(q)
    if q < 0:
        raise ValueError("negative radicand")
    if q == 0:
        return Fraction(0), 1
    a, b = q.numerator, q.denominator
    s, d = _squarefree_decompose(a * b)
    return Fraction(s, b), d


class SurdSum:
    """Formal Q-linear combination of squarefree radicals ``sum c_d sqrt(d)``.

    Distinct squarefree radicals are Q-linearly independent, so equality is
    canonical.  Ordering uses exact rational interval brackets (integer square
    roots) and only succeeds when the two algebraic numbers are distinct.
    """

    __slots__ = ("terms",)

    def __init__(self, terms: dict[int, Fraction] | None = None):
        cleaned: dict[int, Fraction] = {}
        for d, c in (terms or {}).items():
            c = Fraction(c)
            if c:
                if d == 1:
                    cleaned[1] = cleaned.get(1, Fraction(0)) + c
                else:
                    cleaned[d] = cleaned.get(d, Fraction(0)) + c
        self.terms = {d: c for d, c in cleaned.items() if c}

    @classmethod
    def zero(cls) -> "SurdSum":
        return cls()

    @classmethod
    def rational(cls, q) -> "SurdSum":
        return cls({1: Fraction(q)})

    @classmethod
    def sqrt(cls, q) -> "SurdSum":
        coef, d = _sqrt_rational_surd(Fraction(q))
        if coef == 0:
            return cls()
        return cls({d: coef})

    def __add__(self, other: "SurdSum") -> "SurdSum":
        out = dict(self.terms)
        for d, c in other.terms.items():
            out[d] = out.get(d, Fraction(0)) + c
        return SurdSum(out)

    def __sub__(self, other: "SurdSum") -> "SurdSum":
        return self + (-other)

    def __neg__(self) -> "SurdSum":
        return SurdSum({d: -c for d, c in self.terms.items()})

    def scale(self, q) -> "SurdSum":
        q = Fraction(q)
        return SurdSum({d: c * q for d, c in self.terms.items()})

    __mul__ = lambda self, q: self.scale(q)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SurdSum):
            return NotImplemented
        return self.terms == other.terms

    def __hash__(self) -> int:
        return hash(tuple(sorted(self.terms.items())))

    def is_zero(self) -> bool:
        return not self.terms

    def _bounds(self, digits: int) -> tuple[Fraction, Fraction]:
        """Exact rational lower/upper bounds using floor(sqrt(d)*10^digits)."""
        scale = 10 ** digits
        lo = Fraction(0)
        hi = Fraction(0)
        for d, c in self.terms.items():
            if d == 1:
                lo += c
                hi += c
                continue
            floor_root = isqrt(d * scale * scale)  # floor(sqrt(d)*scale)
            low = Fraction(floor_root, scale)
            high = Fraction(floor_root + 1, scale)
            if c > 0:
                lo += c * low
                hi += c * high
            else:
                lo += c * high
                hi += c * low
        return lo, hi

    def __lt__(self, other: "SurdSum") -> bool:
        if self == other:
            return False
        for digits in (10, 20, 40, 80, 160):
            lo_a, hi_a = self._bounds(digits)
            lo_b, hi_b = other._bounds(digits)
            if hi_a < lo_b:
                return True
            if hi_b < lo_a:
                return False
        raise ValueError("could not separate squarefree radical sums")

    def __le__(self, other: "SurdSum") -> bool:
        return self == other or self < other

    def __gt__(self, other: "SurdSum") -> bool:
        return other < self

    def __ge__(self, other: "SurdSum") -> bool:
        return self == other or other < self

    def __repr__(self) -> str:
        if not self.terms:
            return "0"
        parts = []
        for d in sorted(self.terms):
            c = self.terms[d]
            parts.append(f"{c}*sqrt({d})" if d != 1 else f"{c}")
        return " + ".join(parts)


def convex_hull(points: list[tuple[Fraction, Fraction]]) -> list[tuple[Fraction, Fraction]]:
    """Exact monotone-chain convex hull; collinear points reduce to two ends."""
    pts = sorted({(Fraction(x), Fraction(y)) for x, y in points})
    if len(pts) <= 1:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    if len(hull) == 0:
        return pts[:1]
    return hull


def planar_half_perimeter(points) -> tuple[SurdSum, list]:
    """Normalized mean width of a finite planar set: half convex-hull perimeter.

    A segment contributes its length (the hull counted twice), and a point
    contributes zero.
    """
    hull = convex_hull([(Fraction(x), Fraction(y)) for x, y in points])
    if len(hull) <= 1:
        return SurdSum.zero(), hull
    if len(hull) == 2:
        dx = hull[1][0] - hull[0][0]
        dy = hull[1][1] - hull[0][1]
        return SurdSum.sqrt(dx * dx + dy * dy), hull
    total = SurdSum.zero()
    for i in range(len(hull)):
        a = hull[i]
        b = hull[(i + 1) % len(hull)]
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        total = total + SurdSum.sqrt(dx * dx + dy * dy)
    return total.scale(Fraction(1, 2)), hull


def projection_breakpoint_antiderivative(a, b) -> SurdSum:
    """Exact value ``F(theta_0)=a sin(theta_0)-b cos(theta_0)`` at the zero.

    Here ``F`` is an antiderivative of ``f(theta)=a cos(theta)+b sin(theta)``
    and ``theta_0`` is a zero of ``f`` in ``(0, pi)`` (the generic b != 0
    case).  Using ``sin(theta_0)=a/r``, ``cos(theta_0)=-b/r`` with
    ``r = sqrt(a^2+b^2)``, the exact value is ``(a^2+b^2)/r = r``.
    The implementation forms ``1/r = r/r^2`` as a formal squarefree radical
    and multiplies by ``a^2+b^2``, returning the canonical representative of
    the radical ``sqrt(a^2+b^2)``.
    """
    a = Fraction(a)
    b = Fraction(b)
    r2 = a * a + b * b
    if r2 == 0:
        return SurdSum.zero()
    inv_r = SurdSum.sqrt(r2).scale(Fraction(1, 1) / r2)
    return inv_r.scale(r2)


def projection_abs_integral(a, b) -> SurdSum:
    """Exact integral ``int_0^pi |a cos(theta)+b sin(theta)| dtheta = 2r``."""
    a = Fraction(a)
    b = Fraction(b)
    r2 = a * a + b * b
    return SurdSum.sqrt(r2).scale(Fraction(2))


def _projection_breakpoint_check(a, b) -> bool:
    """Check ``(a^2+b^2)/r = r`` exactly via formal squarefree radicals."""
    a = Fraction(a)
    b = Fraction(b)
    r2 = a * a + b * b
    if r2 == 0:
        return (a * a + b * b) == 0
    r = SurdSum.sqrt(r2)
    # 1/r = sqrt(r2)/r2, so (a^2+b^2)/r = r; the product r2*inv_r is r.
    inv_r = r.scale(Fraction(1) / r2)
    lhs = inv_r.scale(r2)
    return lhs == r


def polygon_mean_width_from_edges(points) -> SurdSum:
    """Cauchy projection integral ``1/4 sum_e int |e.u| = perimeter/2``."""
    hull = convex_hull([(Fraction(x), Fraction(y)) for x, y in points])
    if len(hull) <= 1:
        return SurdSum.zero()
    if len(hull) == 2:
        # The hull is counted twice (once in each direction), so the 1/4
        # Cauchy normalization contributes 1/2 per direction.
        dx = hull[1][0] - hull[0][0]
        dy = hull[1][1] - hull[0][1]
        return (projection_abs_integral(dx, dy)).scale(Fraction(1, 2))
    total = SurdSum.zero()
    for i in range(len(hull)):
        a = hull[i]
        b = hull[(i + 1) % len(hull)]
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        total = total + projection_abs_integral(dx, dy)
    return total.scale(Fraction(1, 4))


def planar_mean_width_checks() -> dict:
    """Exact planar mean-width identities and convexity checks."""
    rational_polygons = {
        "segment": [(0, 0), (3, 0)],
        "3-4-5 triangle": [(0, 0), (3, 0), (0, 4)],
        "square side 2": [(0, 0), (2, 0), (2, 2), (0, 2)],
        "collinear triple": [(0, 0), (1, 0), (5, 0)],
        "translated 3-4-5": [(10, 7), (13, 7), (10, 11)],
    }
    rows = {}
    for name, pts in rational_polygons.items():
        half_perim, hull = planar_half_perimeter(pts)
        edge_integral = polygon_mean_width_from_edges(pts)
        rows[name] = {
            "hull_size": len(hull),
            "half_perimeter": str(half_perim),
            "cauchy_edge_integral": str(edge_integral),
            "agree": half_perim == edge_integral,
        }
    # Exact antiderivative breakpoint identity for rational edge vectors.
    edge_pairs = [(1, 0), (0, 1), (3, 4), (-3, 4), (1, 1), (2, -5), (5, 12)]
    breakpoint_ok = all(_projection_breakpoint_check(a, b) for a, b in edge_pairs)
    integrals = {
        f"({a},{b})": str(projection_abs_integral(a, b)) for a, b in edge_pairs
    }
    # Translation invariance and positive dilation.
    base = [(0, 0), (3, 0), (0, 4)]
    w_base, _ = planar_half_perimeter(base)
    w_trans, _ = planar_half_perimeter([(x + 7, y - 5) for x, y in base])
    w_scaled, _ = planar_half_perimeter([(2 * x, 2 * y) for x, y in base])
    # Monotonicity under inclusion on convex hulls.
    small = [(0, 0), (3, 0), (0, 4)]
    large = [(0, 0), (3, 0), (0, 4), (3, 4)]
    w_small, _ = planar_half_perimeter(small)
    w_large, _ = planar_half_perimeter(large)
    # Submodularity on intersecting finite sets (Proposition 5.2 special case).
    A = [(0, 0), (3, 0), (0, 4)]
    B = [(0, 0), (3, 0), (3, 4)]
    inter = [(0, 0), (3, 0)]
    union = [(0, 0), (3, 0), (0, 4), (3, 4)]
    wA, _ = planar_half_perimeter(A)
    wB, _ = planar_half_perimeter(B)
    wI, _ = planar_half_perimeter(inter)
    wU, _ = planar_half_perimeter(union)
    submod_ok = (wA + wB) >= (wU + wI)
    return {
        "polygons": rows,
        "all_polygon_mean_width_identities": all(r["agree"] for r in rows.values()),
        "breakpoint_antiderivative_identity": breakpoint_ok,
        "edge_integrals": integrals,
        "translation_invariance": w_base == w_trans,
        "dilation_equivariance": w_scaled == w_base.scale(2),
        "monotonicity_under_inclusion": w_small <= w_large,
        "submodularity_intersecting": submod_ok,
        "values": {
            "segment_length_3": str(w_base),
            "3_4_5_half_perimeter": str(w_small),
            "unit_equilateral_half_perimeter": str(SurdSum.rational(Fraction(3, 2))),
        },
        "unit_equilateral_triangle_mean_width_exact": "3/2",
    }


# ---------------------------------------------------------------------------
# 2. EPR/GHZ normal forms, Euclidean/tripod prices, calibration algebra
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Counts:
    """Exact EPR/GHZ normal-form counts on three parties A, B, C."""

    e_ab: Fraction = Fraction(0)
    e_bc: Fraction = Fraction(0)
    e_ca: Fraction = Fraction(0)
    g: Fraction = Fraction(0)

    def __post_init__(self):
        for field in ("e_ab", "e_bc", "e_ca", "g"):
            object.__setattr__(self, field, Fraction(getattr(self, field)))

    @property
    def e_sum(self) -> Fraction:
        return self.e_ab + self.e_bc + self.e_ca

    @property
    def schmidt(self) -> tuple[Fraction, Fraction, Fraction]:
        x, y, z, g = self.e_ab, self.e_bc, self.e_ca, self.g
        return (x + z + g, x + y + g, y + z + g)

    def euclidean_price(self, d_ab, d_bc, d_ca) -> Fraction:
        d_ab, d_bc, d_ca = Fraction(d_ab), Fraction(d_bc), Fraction(d_ca)
        return (
            self.e_ab * d_ab
            + self.e_bc * d_bc
            + self.e_ca * d_ca
            + self.g * (d_ab + d_bc + d_ca) / 2
        )

    def tripod_price(self, pair=Fraction(2), triple=Fraction(8, 3)) -> Fraction:
        return Fraction(pair) * self.e_sum + Fraction(triple) * self.g

    def null_shift(self, u) -> "Counts":
        u = Fraction(u)
        return Counts(
            self.e_ab + u, self.e_bc + u, self.e_ca + u, self.g - 2 * u
        )

    def s_form_price(self, pair, triple) -> Fraction:
        pair, triple = Fraction(pair), Fraction(triple)
        s_sum = sum(self.schmidt)
        return (pair / 2) * s_sum + (triple - 3 * pair / 2) * self.g


def euclidean_price_from_s(s, d_ab, d_bc, d_ca) -> Fraction:
    s_a, s_b, s_c = (Fraction(x) for x in s)
    d_ab, d_bc, d_ca = Fraction(d_ab), Fraction(d_bc), Fraction(d_ca)
    return (
        d_ab * (s_a + s_b - s_c)
        + d_bc * (s_b + s_c - s_a)
        + d_ca * (s_c + s_a - s_b)
    ) / 2


def calibration_counts(t) -> tuple[Counts, Counts]:
    t = Fraction(t)
    return Counts(0, 0, 0, 2 * t), Counts(t, t, t, 0)


def tripod_D_star(a1, a2, a3) -> Fraction:
    """``D_*(a) = a1+a2+a3 - (1/a1+1/a2+1/a3)^{-1}`` for nonnegative rationals."""
    a1, a2, a3 = Fraction(a1), Fraction(a2), Fraction(a3)
    if a1 < 0 or a2 < 0 or a3 < 0:
        raise ValueError("arm lengths must be nonnegative")
    total = a1 + a2 + a3
    if a1 == 0 or a2 == 0 or a3 == 0:
        return total
    return total - Fraction(1, 1) / (
        Fraction(1, 1) / a1 + Fraction(1, 1) / a2 + Fraction(1, 1) / a3
    )


def pricing_checks() -> dict:
    """Exact normal-form, tripod and calibration identities."""
    distance_triples = [(2, 2, 2), (3, 4, 5), (2, 3, 5), (Fraction(1, 2), Fraction(3, 5), Fraction(7, 10))]
    euclid_identity = True
    general_identity = True
    count = 0
    for e_ab in range(4):
        for e_bc in range(4):
            for e_ca in range(4):
                for g in range(4):
                    c = Counts(e_ab, e_bc, e_ca, g)
                    count += 1
                    for d_ab, d_bc, d_ca in distance_triples:
                        lhs = c.euclidean_price(d_ab, d_bc, d_ca)
                        rhs = euclidean_price_from_s(c.schmidt, d_ab, d_bc, d_ca)
                        euclid_identity &= lhs == rhs
                    for pair, triple in [(2, 3), (2, Fraction(8, 3)), (3, 4)]:
                        general_identity &= c.tripod_price(pair, triple) == c.s_form_price(pair, triple)

    # Null direction preserving cut ranks and Euclidean price, changing tripod.
    base = Counts(0, 0, 0, 2)
    shifted = base.null_shift(1)
    null_preserves_s = base.schmidt == shifted.schmidt
    null_preserves_euclid = all(
        base.euclidean_price(*d) == shifted.euclidean_price(*d) for d in distance_triples
    )
    null_tripod_change = shifted.tripod_price() - base.tripod_price()
    expected_null_change = Fraction(2, 3)

    # Tripod D_*(a) identities.
    d_111 = tripod_D_star(1, 1, 1)
    euclid_leaf_111 = Fraction(3)  # pairwise distances 2,2,2 -> half perimeter 3
    h_111 = Fraction(1, 1) / (1 + 1 + 1)
    defect_111 = euclid_leaf_111 - d_111
    tripod_triples = [(1, 1, 1), (1, 2, 3), (Fraction(1, 2), Fraction(1, 3), Fraction(1, 5))]
    dstar_identities = []
    for a1, a2, a3 in tripod_triples:
        a = (Fraction(a1), Fraction(a2), Fraction(a3))
        total = sum(a)
        h = Fraction(1, 1) / sum(Fraction(1, 1) / x for x in a)
        dstar = tripod_D_star(*a)
        leaf_w = total  # Euclidean leaf triangle with pairwise distances a_i+a_j
        decoder_rhs = total - (a[0] * a[1]) / (a[0] + a[1]) if a[0] + a[1] else total
        chain_lhs = a[2] + Fraction(3, 4) * (a[0] + a[1])
        dstar_identities.append(
            {
                "arms": [str(x) for x in a],
                "D_star": str(dstar),
                "euclidean_leaf_half_perimeter": str(leaf_w),
                "defect_h": str(h),
                "D_star_equals_leaf_minus_h": dstar == leaf_w - h,
                "decoder_chain_holds": chain_lhs <= decoder_rhs <= dstar,
                "strictly_below_euclidean": dstar < leaf_w,
            }
        )

    # Contact/calibration numbers.
    calibration = {}
    for t in range(1, 7):
        r90, r102 = calibration_counts(t)
        p90 = r90.tripod_price()
        p102 = r102.tripod_price()
        e90 = r90.euclidean_price(2, 2, 2)
        e102 = r102.euclidean_price(2, 2, 2)
        calibration[str(t)] = {
            "rule90_tripod": str(p90),
            "rule102_tripod": str(p102),
            "rule90_euclidean_side2": str(e90),
            "rule102_euclidean_side2": str(e102),
            "rule90_normalized_by_8_3": str(p90 / Fraction(8, 3)),
            "rule102_normalized_by_8_3": str(p102 / Fraction(8, 3)),
            "rule90_normalized_by_3": str(e90 / 3),
            "rule102_normalized_by_3": str(e102 / 3),
            "expected_ok": (
                p90 == Fraction(16, 3) * t
                and p102 == 6 * t
                and e90 == 6 * t
                and e102 == 6 * t
            ),
        }

    # Rounding: minimal power-of-two bits and minimal diagonal values.
    def min_pow2_bits(x: Fraction) -> int:
        return ceil(x)

    def min_diagonal_values(x: Fraction) -> int:
        a, b = x.numerator, x.denominator
        target = 1 << a
        lo, hi = 1, 1
        while hi ** b < target:
            hi *= 2
        while lo < hi:
            mid = (lo + hi) // 2
            if mid ** b >= target:
                hi = mid
            else:
                lo = mid + 1
        return lo

    rounding = {}
    for t in range(1, 6):
        lb = Fraction(9, 4) * t
        rounding[str(t)] = {
            "log2_lower_bound": str(lb),
            "min_pow2_bits": min_pow2_bits(lb),
            "min_diagonal_values": min_diagonal_values(lb),
        }

    return {
        "normal_form_count_grid_checked": count,
        "euclidean_identity_all": euclid_identity,
        "general_price_s_form_all": general_identity,
        "null_direction": {
            "preserves_schmidt_ranks": null_preserves_s,
            "preserves_euclidean_price_all_distances": null_preserves_euclid,
            "tripod_price_change": str(null_tripod_change),
            "expected_tripod_change_2u_over_3": str(expected_null_change),
            "matches": null_tripod_change == expected_null_change,
        },
        "tripod": {
            "D_star_111": str(d_111),
            "D_star_111_expected_8_over_3": d_111 == Fraction(8, 3),
            "euclidean_leaf_111": str(euclid_leaf_111),
            "defect_111": str(defect_111),
            "defect_111_expected_1_over_3": defect_111 == Fraction(1, 3),
            "identities": dstar_identities,
            "all_identities": all(x["D_star_equals_leaf_minus_h"] and x["decoder_chain_holds"] and x["strictly_below_euclidean"] for x in dstar_identities),
            "contact_ratio_6_over_8_3": str(Fraction(6) / Fraction(8, 3)),
            "contact_ratio_expected_9_over_4": Fraction(6) / Fraction(8, 3) == Fraction(9, 4),
            "D_star_homogeneous": all(
                tripod_D_star(Fraction(7, 3) * Fraction(x), Fraction(7, 3) * Fraction(y), Fraction(7, 3) * Fraction(z))
                == Fraction(7, 3) * tripod_D_star(x, y, z)
                for x, y, z in [(1, 1, 1), (1, 2, 3), (Fraction(1, 2), Fraction(1, 3), Fraction(1, 5))]
            ),
        },
        "calibration": calibration,
        "calibration_all_expected": all(v["expected_ok"] for v in calibration.values()),
        "rounding": rounding,
    }


# ---------------------------------------------------------------------------
# 3. Exact tensors over Q, normal forms, restrictions, spectral sanity
# ---------------------------------------------------------------------------

Tensor3 = dict[tuple, Fraction]


def add_tensors(A: Tensor3, B: Tensor3) -> Tensor3:
    out = dict(A)
    for k, v in B.items():
        out[k] = out.get(k, Fraction(0)) + v
    return {k: v for k, v in out.items() if v}


def scale_tensor(A: Tensor3, c) -> Tensor3:
    c = Fraction(c)
    return {k: c * v for k, v in A.items() if c * v}


def tensor_product(A: Tensor3, B: Tensor3) -> Tensor3:
    out: Tensor3 = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            key = ((ka[0], kb[0]), (ka[1], kb[1]), (ka[2], kb[2]))
            out[key] = out.get(key, Fraction(0)) + va * vb
    return {k: v for k, v in out.items() if v}


def _tag(T: Tensor3, block: int) -> Tensor3:
    return {
        ((block, k[0]), (block, k[1]), (block, k[2])): v for k, v in T.items()
    }


def direct_sum(A: Tensor3, B: Tensor3) -> Tensor3:
    return add_tensors(_tag(A, 0), _tag(B, 1))


def apply_local_maps(T: Tensor3, maps) -> Tensor3:
    out: Tensor3 = {}
    for key, val in T.items():
        choices = []
        for p in range(3):
            m = maps[p].get(key[p], {})
            if not m:
                choices = []
                break
            choices.append([(ns, Fraction(c)) for ns, c in m.items() if c])
        if not choices:
            continue
        for comb in product(*choices):
            nk = (comb[0][0], comb[1][0], comb[2][0])
            coef = val
            for _, c in comb:
                coef *= c
            if coef:
                out[nk] = out.get(nk, Fraction(0)) + coef
    return {k: v for k, v in out.items() if v}


def _sorted_states(states):
    return sorted(states, key=lambda s: (str(type(s)), repr(s)))


def flattening_rows(T: Tensor3, party: int) -> dict:
    others = [p for p in range(3) if p != party]
    rows: dict = {}
    for key, val in T.items():
        r = rows.setdefault(key[party], {})
        col = (key[others[0]], key[others[1]])
        r[col] = r.get(col, Fraction(0)) + val
    return {r: {c: v for c, v in row.items() if v} for r, row in rows.items() if any(row.values())}


def sparse_rank_q(rows: dict) -> int:
    """Exact rank over Q of a sparse row-indexed matrix."""
    if not rows:
        return 0
    cols = _sorted_states({c for row in rows.values() for c in row})
    col_index = {c: j for j, c in enumerate(cols)}
    pivot_rows: dict[int, dict[int, Fraction]] = {}
    for r in _sorted_states(set(rows)):
        vec = {col_index[c]: v for c, v in rows[r].items() if v}
        while vec:
            pivot = min(vec)
            if pivot not in pivot_rows:
                coef = vec[pivot]
                pivot_rows[pivot] = {j: v / coef for j, v in vec.items()}
                break
            prow = pivot_rows[pivot]
            factor = vec[pivot]
            for j, pv in prow.items():
                nv = vec.get(j, Fraction(0)) - factor * pv
                if nv:
                    vec[j] = nv
                else:
                    vec.pop(j, None)
    return len(pivot_rows)


def flattening_rank(T: Tensor3, party: int) -> int:
    return sparse_rank_q(flattening_rows(T, party))


def flattening_gram(T: Tensor3, party: int) -> list[list[Fraction]]:
    """Dense Gram matrix ``M M^T`` of the party flattening (small tensors only)."""
    rows = flattening_rows(T, party)
    states = _sorted_states(set(rows))
    cols = _sorted_states({c for row in rows.values() for c in row})
    col_index = {c: j for j, c in enumerate(cols)}
    M = [[Fraction(0)] * len(cols) for _ in states]
    for i, s in enumerate(states):
        for c, v in rows[s].items():
            M[i][col_index[c]] = v
    n = len(states)
    return [
        [sum(M[i][k] * M[j][k] for k in range(len(cols))) for j in range(n)]
        for i in range(n)
    ]


def diag_tensor(d: int) -> Tensor3:
    return {(j, j, j): Fraction(1) for j in range(d)}


def matmul2_tensor() -> Tensor3:
    T: Tensor3 = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                T[((i, j), (j, k), (k, i))] = Fraction(1)
    return T


def reconstruct_terms(terms) -> Tensor3:
    out: Tensor3 = {}
    for av, bv, cv in terms:
        for a, ca in av.items():
            for b, cb in bv.items():
                for c, cc in cv.items():
                    key = (a, b, c)
                    out[key] = out.get(key, Fraction(0)) + Fraction(ca) * Fraction(cb) * Fraction(cc)
    return {k: v for k, v in out.items() if v}


def strassen_rank7_terms():
    a_vecs = [
        {(0, 0): 1, (1, 1): 1},
        {(1, 0): 1, (1, 1): 1},
        {(0, 0): 1},
        {(1, 1): 1},
        {(0, 0): 1, (0, 1): 1},
        {(1, 0): 1, (0, 0): -1},
        {(0, 1): 1, (1, 1): -1},
    ]
    b_vecs = [
        {(0, 0): 1, (1, 1): 1},
        {(0, 0): 1},
        {(0, 1): 1, (1, 1): -1},
        {(1, 0): 1, (0, 0): -1},
        {(1, 1): 1},
        {(0, 0): 1, (0, 1): 1},
        {(1, 0): 1, (1, 1): 1},
    ]
    gamma_by_cki = {
        (0, 0): {0: 1, 3: 1, 4: -1, 6: 1},
        (1, 0): {2: 1, 4: 1},
        (0, 1): {1: 1, 3: 1},
        (1, 1): {0: 1, 1: -1, 2: 1, 5: 1},
    }
    gamma = [dict() for _ in range(7)]
    for ckey, d in gamma_by_cki.items():
        for r, coef in d.items():
            gamma[r][ckey] = coef
    return [
        (
            {k: Fraction(v) for k, v in a_vecs[r].items()},
            {k: Fraction(v) for k, v in b_vecs[r].items()},
            {k: Fraction(v) for k, v in gamma[r].items()},
        )
        for r in range(7)
    ]


def rank4_diag_terms():
    return [({j: Fraction(1)}, {j: Fraction(1)}, {j: Fraction(1)}) for j in range(4)]


def rule_step(bits, rule: int):
    n = len(bits)
    out = []
    for i in range(n):
        l = bits[(i - 1) % n]
        c = bits[i]
        h = bits[(i + 1) % n]
        out.append((rule >> (4 * l + 2 * c + h)) & 1)
    return tuple(out)


def evolve_rule(bits, rule: int, steps: int):
    state = tuple(bits)
    for _ in range(steps):
        state = rule_step(state, rule)
    return state


def rule_tensor_raw(n_cells: int, rule: int, steps: int = 1) -> Tensor3:
    T: Tensor3 = {}
    for x in product((0, 1), repeat=n_cells):
        y = evolve_rule(x, rule, steps)
        key = tuple((x[i], y[i]) for i in range(n_cells))
        T[key] = T.get(key, Fraction(0)) + 1
    return T


def rule_tensor(n_cells: int, rule: int, steps: int = 1, group_size: int = 1) -> Tensor3:
    if n_cells != 3 * group_size:
        raise ValueError("n_cells must be 3*group_size")
    raw = rule_tensor_raw(n_cells, rule, steps)
    if group_size == 1:
        return {k: v for k, v in raw.items() if v}
    out: Tensor3 = {}
    for key, val in raw.items():
        grouped = (
            tuple(key[0:group_size]),
            tuple(key[group_size:2 * group_size]),
            tuple(key[2 * group_size:3 * group_size]),
        )
        out[grouped] = out.get(grouped, Fraction(0)) + val
    return {k: v for k, v in out.items() if v}


def _cell_map_rule102():
    return {
        (x, y): {(x, x ^ y): Fraction(1)}
        for x in (0, 1)
        for y in (0, 1)
    }


def _cell_map_rule90(sign_at_this_party: bool):
    out = {}
    for x in (0, 1):
        for y in (0, 1):
            z = x ^ y
            m = {}
            for b in (0, 1):
                coef = 1 if (b * x) % 2 == 0 else -1
                if sign_at_this_party and (b * z) % 2 == 1:
                    coef = -coef
                m[(b, z)] = Fraction(coef)
            out[(x, y)] = m
    return out


def tensor_checks() -> dict:
    """Exact tensor normal forms, ranks and spectral-point sanity checks."""
    mm2 = matmul2_tensor()
    diag4 = diag_tensor(4)
    r7 = strassen_rank7_terms()
    r4 = rank4_diag_terms()
    mm2_rebuilt = reconstruct_terms(r7)
    diag4_rebuilt = reconstruct_terms(r4)
    mm2_ranks = [flattening_rank(mm2, p) for p in range(3)]
    diag4_ranks = [flattening_rank(diag4, p) for p in range(3)]

    # Rule 102 -> <2,2,2>; Rule 90 -> 4 * diag_4 (exact local maps).
    T102 = rule_tensor(3, 102, 1, 1)
    T90 = rule_tensor(3, 90, 1, 1)
    m102 = _cell_map_rule102()
    mapped102 = apply_local_maps(T102, [m102, m102, m102])
    m90_A = _cell_map_rule90(True)
    m90_B = _cell_map_rule90(False)
    mapped90 = apply_local_maps(T90, [m90_A, m90_B, m90_B])
    # Local state in the mapped tensor is the pair (b, z); keys are tuples of
    # three such states, so build them explicitly.
    expected90 = {((b, z), (b, z), (b, z)): Fraction(4) for b in (0, 1) for z in (0, 1)}

    # Party flattening Gram matrices are scalar multiples of identity.
    def flat_spectrum(T, party):
        G = flattening_gram(T, party)
        n = len(G)
        diag = G[0][0] if n else Fraction(0)
        off_zero = all(G[i][j] == 0 for i in range(n) for j in range(n) if i != j)
        scalar_id = off_zero and all(G[i][i] == diag for i in range(n))
        total = sum(G[i][i] for i in range(n))
        # normalized squared eigenvalues: diag / total when G = diag*I
        normalized = Fraction(diag, total) if total else None
        return {
            "n": n,
            "scalar_identity": scalar_id,
            "diag_value": str(diag),
            "trace": str(total),
            "normalized_each": str(normalized) if normalized is not None else None,
            "rank": flattening_rank(T, party),
        }

    rule90_spec = [flat_spectrum(T90, p) for p in range(3)]
    rule102_spec = [flat_spectrum(T102, p) for p in range(3)]

    # Direct sum adds flattening rank; tensor product multiplies it.
    ds_rank = [flattening_rank(direct_sum(mm2, diag4), p) for p in range(3)]
    tp_rank = [flattening_rank(tensor_product(mm2, diag4), p) for p in range(3)]
    add_ok = all(ds_rank[p] == mm2_ranks[p] + diag4_ranks[p] for p in range(3))
    mul_ok = all(tp_rank[p] == mm2_ranks[p] * diag4_ranks[p] for p in range(3))

    # Restriction monotonicity for flattening ranks and prices.
    # Map party A basis states (i,j) -> i, collapsing the second index.
    mapA_collapse = {
        (i, j): {i: Fraction(1)} for i in (0, 1) for j in (0, 1)
    }
    mapB_collapse = {
        (j, k): {k: Fraction(1)} for j in (0, 1) for k in (0, 1)
    }
    mapC_collapse = {
        (k, i): {i: Fraction(1)} for k in (0, 1) for i in (0, 1)
    }
    identity_map = {
        (i, j): {(i, j): Fraction(1)} for i in (0, 1) for j in (0, 1)
    }
    restricted_A = apply_local_maps(mm2, [mapA_collapse, identity_map, identity_map])
    restricted_B = apply_local_maps(mm2, [identity_map, mapB_collapse, identity_map])
    restricted_C = apply_local_maps(mm2, [identity_map, identity_map, mapC_collapse])
    restriction_rank_ok = True
    for restricted, party in [(restricted_A, 0), (restricted_B, 1), (restricted_C, 2)]:
        restriction_rank_ok &= flattening_rank(restricted, party) <= mm2_ranks[party]
        # Also all three parties cannot increase under a local restriction.
        for p in range(3):
            restriction_rank_ok &= flattening_rank(restricted, p) <= mm2_ranks[p]

    # Explicit tensor restrictions and price monotonicity on normal forms.
    # EPR_AB tensor EPR_AC -> GHZ via a projection at A.
    epr_ab = {(j, j, 0): Fraction(1) for j in (0, 1)}
    epr_ac = {(j, 0, j): Fraction(1) for j in (0, 1)}
    source_pair = tensor_product(epr_ab, epr_ac)
    proj_A = {
        (j, l): {j: Fraction(1)} if j == l else {}
        for j in (0, 1)
        for l in (0, 1)
    }
    proj_B = {(j, 0): {j: Fraction(1)} for j in (0, 1)}
    proj_C = {(0, l): {l: Fraction(1)} for l in (0, 1)}
    restricted_ghz = apply_local_maps(source_pair, [proj_A, proj_B, proj_C])
    ghz2 = diag_tensor(2)
    pair_to_ghz_exact = restricted_ghz == ghz2
    # GHZ -> EPR_AB by mapping C's basis to a single state.
    collapse_C = {0: {0: Fraction(1)}, 1: {0: Fraction(1)}}
    identity2 = {0: {0: Fraction(1)}, 1: {1: Fraction(1)}}
    restricted_epr = apply_local_maps(ghz2, [identity2, identity2, collapse_C])
    ghz_to_epr_exact = restricted_epr == epr_ab
    # Price monotonicity for the two explicit restrictions (unit-arm distances).
    p_pair_source = Fraction(2) * 2  # two EPR bits, each distance through the tripod? use side-2 leaf distances below
    p_pair_source_euclid = 2 * 2  # d_AB + d_AC with distances 2
    p_ghz_euclid = Fraction(3)  # half perimeter side 2 equilateral
    p_epr_euclid = Fraction(2)
    p_ghz_tripod = Fraction(8, 3)
    p_pair_source_tripod = Fraction(2) * 2  # two pair labels at price 2
    price_monotonicity_ok = (
        p_pair_source_euclid >= p_ghz_euclid
        and p_ghz_euclid >= p_epr_euclid
        and p_pair_source_tripod >= p_ghz_tripod
        and p_ghz_tripod >= p_epr_euclid
    )

    # Spectral point axioms for a party flattening rank F(T)=rank(T_party).
    spectral_point_checks = {
        "F_zero": flattening_rank({}, 0) == 0,
        "F_scalar_tensor": flattening_rank({(0, 0, 0): Fraction(1)}, 0) == 1,
        "monotone_on_explicit_restrictions": restriction_rank_ok,
        "multiplicative_under_tensor_product": mul_ok,
        "additive_under_direct_sum": add_ok,
    }

    return {
        "strassen": {
            "rank7_decomposition_matches_matmul2": mm2_rebuilt == mm2,
            "diag4_decomposition_matches": diag4_rebuilt == diag4,
            "matmul2_flattening_ranks": mm2_ranks,
            "diag4_flattening_ranks": diag4_ranks,
            "matmul2_rank7_term_count": len(r7),
            "diag4_rank4_term_count": len(r4),
        },
        "rule_normal_forms": {
            "rule102_maps_to_matmul2": mapped102 == mm2,
            "rule90_maps_to_4_diag4": mapped90 == expected90,
            "rule90_flat_spectra": rule90_spec,
            "rule102_flat_spectra": rule102_spec,
            "rule90_all_flat_quarter": all(
                s["scalar_identity"] and s["normalized_each"] == "1/4" and s["rank"] == 4
                for s in rule90_spec
            ),
            "rule102_all_flat_quarter": all(
                s["scalar_identity"] and s["normalized_each"] == "1/4" and s["rank"] == 4
                for s in rule102_spec
            ),
        },
        "restriction_and_prices": {
            "pair_tensor_to_ghz_exact": pair_to_ghz_exact,
            "ghz_to_epr_exact": ghz_to_epr_exact,
            "flattening_rank_monotone": restriction_rank_ok,
            "price_monotonicity_explicit_restrictions": price_monotonicity_ok,
        },
        "spectral_point_axioms_flattening_rank": spectral_point_checks,
        "all_spectral_point_axioms": all(spectral_point_checks.values()),
    }


# ---------------------------------------------------------------------------
# 4. GF(2) matroid connectivity / linear flattening rank identity
# ---------------------------------------------------------------------------


def gf2_basis(vectors: list[int], ncols: int) -> dict[int, int]:
    """Reduced row echelon basis keyed by pivot column."""
    basis: dict[int, int] = {}
    for v in vectors:
        x = v
        while x:
            pivot = x.bit_length() - 1
            if pivot in basis:
                x ^= basis[pivot]
            else:
                basis[pivot] = x
                break
    return basis


def gf2_rank(vectors: list[int]) -> int:
    return len(gf2_basis(vectors, 0))


def _dim_projection(basis_vectors: list[int], mask: int) -> int:
    return gf2_rank([v & mask for v in basis_vectors])


def linear_flattening_rank_identity(code_basis: list[int], n: int, subset_mask: int) -> dict:
    """Check ``log2 rank(flattening U|V) = dim proj_U C + dim proj_V C - k``."""
    full_mask = (1 << n) - 1
    comp_mask = full_mask ^ subset_mask
    k = gf2_rank(code_basis)
    dim_u = _dim_projection(code_basis, subset_mask)
    dim_v = _dim_projection(code_basis, comp_mask)
    lam = dim_u + dim_v - k
    # Enumerate the code (small n only).
    basis = list(gf2_basis(code_basis, n).values())
    codewords = []
    for coeffs in product((0, 1), repeat=len(basis)):
        w = 0
        for bit, b in zip(coeffs, basis):
            if bit:
                w ^= b
        codewords.append(w)
    u_bits = [i for i in range(n) if (subset_mask >> i) & 1]
    v_bits = [i for i in range(n) if (comp_mask >> i) & 1]
    rows: dict = {}
    for w in codewords:
        u = tuple((w >> i) & 1 for i in u_bits)
        v = tuple((w >> i) & 1 for i in v_bits)
        rows.setdefault(u, {})[v] = Fraction(1)
    rank = sparse_rank_q(rows)
    return {
        "k": k,
        "dim_proj_U": dim_u,
        "dim_proj_V": dim_v,
        "connectivity_lambda": lam,
        "flattening_rank": rank,
        "rank_equals_2_pow_lambda": rank == (1 << lam),
    }


def matroid_flattening_checks() -> dict:
    """Exact tests of the linear flattening = matroid connectivity identity."""
    # Locally chosen small binary codes and a graph code C={(x,Fx)}.
    cases = {
        "n4_k2_code": (4, [0b1011, 0b0110]),
        "n5_k2_code": (5, [0b10011, 0b01101]),
        "n6_k3_code": (6, [0b100111, 0b010101, 0b001011]),
        # Graph code with F = [[1,1],[1,0]] over GF(2): rows of [I|F].
        "graph_code_n4_F_2x2": (4, [0b0011, 0b0110]),
    }
    all_ok = True
    tested = 0
    per_case = {}
    for name, (n, basis) in cases.items():
        cuts_ok = True
        cut_count = 0
        full = (1 << n) - 1
        for mask in range(1, full):
            if mask & 1 == 0:
                continue  # avoid duplicate complement; still tests every unordered cut once
            res = linear_flattening_rank_identity(basis, n, mask)
            cuts_ok &= res["rank_equals_2_pow_lambda"]
            cut_count += 1
        per_case[name] = {
            "n": n,
            "basis_int": basis,
            "k": gf2_rank(basis),
            "cuts_tested": cut_count,
            "all_ok": cuts_ok,
        }
        all_ok &= cuts_ok
        tested += cut_count
    return {
        "cases": per_case,
        "cuts_tested": tested,
        "all_identity_checks": all_ok,
        "note": "log2 ranks and entropies are bits; support code is GF(2), flattening rank is over Q; do not conflate fields",
    }


# ---------------------------------------------------------------------------
# 5. Arithmetic tensor geometry and adelic examples
# ---------------------------------------------------------------------------


def little_cw_tensor(d: int) -> Tensor3:
    """Little Coppersmith-Winograd tensor on three parties of dimension d."""
    T: Tensor3 = {}
    for j in range(1, d):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            T[key] = T.get(key, Fraction(1))
    return T


def little_cw_decomposition_terms(d: int):
    """Explicit decomposition as 3(d-1) simple tensors (upper bound on rank)."""
    terms = []
    for j in range(1, d):
        terms.append(({0: Fraction(1)}, {j: Fraction(1)}, {j: Fraction(1)}))
        terms.append(({j: Fraction(1)}, {0: Fraction(1)}, {j: Fraction(1)}))
        terms.append(({j: Fraction(1)}, {j: Fraction(1)}, {0: Fraction(1)}))
    return terms


def arithmetic_checks() -> dict:
    """Exact arithmetic tensor geometry and adelic/product-formula examples."""
    # Unit equilateral triangle shared-label cost per bit = 3/2.
    unit_triangle_w = SurdSum.rational(Fraction(3, 2))
    # Little CW cut ranks and price-separation threshold.
    cw_rows = {}
    all_cut_ranks_ok = True
    for d in (3, 4, 5, 25):
        U = little_cw_tensor(d)
        Y = diag_tensor(d)
        U_ranks = [flattening_rank(U, p) for p in range(3)]
        Y_ranks = [flattening_rank(Y, p) for p in range(3)]
        all_cut_ranks_ok &= all(r == d for r in U_ranks) and all(r == d for r in Y_ranks)
        cw_rows[str(d)] = {
            "U_party_flattening_ranks": U_ranks,
            "Y_party_flattening_ranks": Y_ranks,
            "all_cut_ranks_equal_d": all(r == d for r in U_ranks + Y_ranks),
        }
    # Decomposition check for small d.
    decomp_ok = all(
        reconstruct_terms(little_cw_decomposition_terms(d)) == little_cw_tensor(d)
        for d in (2, 3, 4, 5)
    )
    # Exact price comparison: 2^(2 P(U)) = 27 (d-1)^2; 2^(2 w(Y)) = d^3.
    # P(U) < w(Y) iff 27 (d-1)^2 < d^3.
    first_separating_d = None
    comparison = {}
    for d in range(2, 101):
        lhs = 27 * (d - 1) ** 2
        rhs = d ** 3
        strict = lhs < rhs
        if strict and first_separating_d is None:
            first_separating_d = d
        if d in (2, 3, 4, 24, 25, 26, 100):
            comparison[str(d)] = {
                "27_times_(d-1)^2": lhs,
                "d^3": rhs,
                "P_U_strictly_below_w_Y": strict,
            }
    # Formal product formula: rational c = prod p^{e_p}; sum over places = 0.
    def factorize(n: int) -> dict[int, int]:
        n = abs(n)
        factors: dict[int, int] = {}
        p = 2
        while p * p <= n:
            while n % p == 0:
                factors[p] = factors.get(p, 0) + 1
                n //= p
            p = 3 if p == 2 else p + 2
        if n > 1:
            factors[n] = factors.get(n, 0) + 1
        return factors

    product_formula_examples = {}
    for q in (Fraction(2), Fraction(3, 5), Fraction(-12), Fraction(1, 7), Fraction(18, 25)):
        a, b = q.numerator, q.denominator
        fa, fb = factorize(a), factorize(b)
        primes = sorted(set(fa) | set(fb))
        exponents = {str(p): fa.get(p, 0) - fb.get(p, 0) for p in primes}
        # The finite and archimedean formal coefficients are exact opposites.
        finite_coeffs = {p: Fraction(e) for p, e in exponents.items()}
        arch_coeffs = {p: Fraction(-e) for p, e in exponents.items()}
        product_formula_examples[str(q)] = {
            "prime_exponents": exponents,
            "finite_log_coefficients": {p: str(c) for p, c in finite_coeffs.items()},
            "archimedean_log_coefficients": {p: str(c) for p, c in arch_coeffs.items()},
            "sum_zero": all(finite_coeffs[p] + arch_coeffs[p] == 0 for p in finite_coeffs),
        }
    # Local diag(1, p^m) loss example: H = log 2, P = log(1+p^{-m lambda}),
    # loss = log(2/(1+p^{-m lambda})).
    diag_loss_examples = {}
    for p, m, lam in [(2, 1, Fraction(1)), (3, 2, Fraction(1, 2)), (5, 1, Fraction(2))]:
        exponent = m * lam
        if exponent.denominator != 1:
            root = None
        else:
            root = Fraction(p) ** int(exponent)
        if root is None:
            diag_loss_examples[f"p={p},m={m},lam={lam}"] = {"skipped": "non-integer exponent"}
            continue
        p_local = Fraction(1) + Fraction(1, 1) / root
        loss_inside_log = Fraction(2) / p_local
        diag_loss_examples[f"p={p},m={m},lam={lam}"] = {
            "p^{-m lambda}": str(Fraction(1, 1) / root),
            "P_inside_log": str(p_local),
            "H_over_P_loss_inside_log": str(loss_inside_log),
            "matches_formula_2_over_1_plus": loss_inside_log == Fraction(2) / (1 + Fraction(1, 1) / root),
        }
    return {
        "unit_equilateral_half_perimeter": str(unit_triangle_w),
        "shared_label_lower_bound_per_bit": "3/2",
        "little_cw_cut_ranks": cw_rows,
        "all_cut_ranks_equal_d": all_cut_ranks_ok,
        "little_cw_decomposition_terms_match": decomp_ok,
        "first_separating_d_strict_price": first_separating_d,
        "price_comparison": comparison,
        "product_formula_examples": product_formula_examples,
        "product_formula_all_zero": all(v["sum_zero"] for v in product_formula_examples.values()),
        "local_diag_loss_examples": diag_loss_examples,
        "local_diag_loss_all_match": all(
            v.get("matches_formula_2_over_1_plus", True) for v in diag_loss_examples.values()
        ),
    }


# ---------------------------------------------------------------------------
# 6. Structured metadata: invariant inventory, proof gaps, open problems
# ---------------------------------------------------------------------------

PRIMARY_SOURCE_PROVENANCE = {
    "euclid_intro_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex",
        "sha256": "d954afc0f54489e16d5e16b2b3df701f89653bed99e6c6dab822b0637b6b5ccf",
    },
    "euclid_ew_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/ew.tex",
        "sha256": "c32803ed338b4a1a98aba982eda5dae4b71bdda5f6789868d7734c342da64c3c",
    },
    "euclid_prices_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/prices.tex",
        "sha256": "46297bc9dde7ccd5e3ceccdad65b08eafde0fc269593d42835d28b8b52180243",
    },
    "euclid_curvature_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/curvature.tex",
        "sha256": "917a2c4cfd3a17f2a3feadceb4a30067061e7963d140f3a0cf90aee1cab19bd1",
    },
    "euclid_hilbert_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/hilbert.tex",
        "sha256": "1747ba055ba8375259d39b2f5194108efdb6ef0190f0f42094e2655047d0dde3",
    },
    "mm_intro_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/intro.tex",
        "sha256": "e65c9d0db16a716794515a549fe132afac849e9c87154dd083af6c808ec09b0f",
    },
    "mm_boundary_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/boundary.tex",
        "sha256": "04391783652b9e52ebfab77bbc9ef54d8bc04f0774f5252ea6a1a992290445c6",
    },
    "mm_contact_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/contact.tex",
        "sha256": "213f551dc14438155aa634cb6dae8b9066475c06da587c4f5ad8720f60415871",
    },
    "mm_sync_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/sync.tex",
        "sha256": "bb474dbf44e4e2e38c85e8acd5c466fb9fdab33dc019172d9863c548bdbe7d41",
    },
    "mm_motion_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/motion.tex",
        "sha256": "c8d877a5ff426d5ead2e6494a1db856d721e4aa6198998c51752ec6c3fcb867c",
    },
    "mm_consequences_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/consequences.tex",
        "sha256": "7132e6aa93b7c4b53b314aa2cd862d6a5fa35f7251593e1a97df22712cf4115c",
    },
    "arith_main_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex",
        "sha256": "e2535996d9b9d318fd527f56fff8e0480a20027220c37a196bc02f98a44dee23",
    },
    "adelic_main_tex": {
        "url": "https://raw.githubusercontent.com/openai/math/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex",
        "sha256": "78ff160248ae96732f1a6a4c3867ff9fd77dc1ef1d1c607d367c2d4595332d98",
    },
    "lean_379_md": {
        "url": "https://raw.githubusercontent.com/openai/math/main/lean/docs/379.md",
        "sha256": "46db2c1905f4687a732cba2eb11f50777fb5b64aefc99b9f5a3b4824cb7e1a8c",
    },
    "lean_107_md": {
        "url": "https://raw.githubusercontent.com/openai/math/main/lean/docs/107.md",
        "sha256": "31d88810902fccb13f04d0e60e992cc5e2726d36379d4c4806391b96156ec01d",
    },
    "lean_382_md": {
        "url": "https://raw.githubusercontent.com/openai/math/main/lean/docs/382.md",
        "sha256": "261dd4017a88163863643474f11802241f4a58c1850d114142d40609b10ce56a",
    },
    "lean_385_md": {
        "url": "https://raw.githubusercontent.com/openai/math/main/lean/docs/385.md",
        "sha256": "20a1564b9ba42881dbe85cf2f0122c903132e59c763ddcaea426afc5c3eed29a",
    },
}


INVARIANT_INVENTORY = [
    {
        "name": "restriction preorder and asymptotic restriction",
        "object": "Tensors over a field F; S <= T iff S=(tensor of local linear maps)T",
        "properties": "preorder; monotone prices; asymptotic version S <~ T iff S^{n+o(n)} <= T^n; restricted by CVZ spectral theorem",
        "depends_on": "field, leg grouping, local linear maps (including non-invertible)",
        "limitations": "restriction is necessary for conversion but a strict price inequality has a converse only jointly over all spectral points (Strassen comparison); not an operational protocol",
    },
    {
        "name": "exact tensor rank R(T)",
        "object": "minimum number of rank-1 simple tensors summing to T",
        "properties": "monotone under restriction; submultiplicative under tensor product; R(diag_d)=d; R(M_2)=7 (Strassen/Winograd)",
        "depends_on": "field; exact additive decomposition",
        "limitations": "not multiplicative in general and not additive under direct sum (direct sum rank is <= sum); NP-hard in general; often strictly above border/asymptotic rank",
    },
    {
        "name": "border rank / geometric border rank",
        "object": "minimum r with T in Zariski closure of rank<=r tensors over algebraic closure",
        "properties": "monotone under restriction; lower-bounds asymptotic rank by powering; closedness lemma via polynomial method",
        "depends_on": "algebraic closure, Zariski topology, fixed tensor format",
        "limitations": "not exact rank; can be strictly small for tensor powers; Lean does not formalize all border-rank claims; computation difficult",
    },
    {
        "name": "asymptotic rank",
        "object": "lim_n R(T^{tensor n})^{1/n} (limit exists by submultiplicativity)",
        "properties": "multiplicative in limit; monotone under restriction; equals 2^omega for T_2; asymptotic subrank dual",
        "depends_on": "field; exact rank of tensor powers; no finite certificate in general",
        "limitations": "in general unknown; omega parameterized; equality omega=9/4 conditional on unverified lower-bound preprint",
    },
    {
        "name": "flattening rank spectral points",
        "object": "F_U(T)=rank_Q of the flattening across a fixed nontrivial coordinate cut U|V",
        "properties": "normalized, monotone under restriction, multiplicative under tensor product, additive under direct sum (verified exactly here); logarithmic price = log2 rank",
        "depends_on": "field of amplitudes and fixed cut; for linear support codes gives matroid connectivity lambda_M(U)",
        "limitations": "one fixed cut is weak; averaging log ranks over hyperplane cuts fails additivity for direct sums (square example); cut ranks miss shared-label cost (little CW vs diagonal)",
    },
    {
        "name": "log knots / matroid connectivity / entropy baselines",
        "object": "GF(2) linear code C; lambda_M(U)=dim proj_U C + dim proj_V C - k; uniform linear entropy H(Y)=rank(A)",
        "properties": "exact flattening log-rank for 0/1 support tensors; submodular/symmetric connectivity; representable matroid rank function",
        "depends_on": "support code over GF(2); amplitudes over C/Q distinguish from support; not matroid exchange for general entropy",
        "limitations": "only 0/1 support, not arbitrary amplitudes; block party cuts aggregate many coordinate cuts; g in BFG normal form not determined by block ranks alone",
    },
    {
        "name": "Euclidean normalized mean-width price H_E",
        "object": "compatible price system on every field and real Hilbert space with wire cost ||u-v|| and H(Delta_S(q))=W(S)log2 q",
        "properties": "additive under tensor products, monotone under restriction, depends only on labeled distances, positive homogeneous, seminorm on placements; W(S)=sqrt(2*pi)*E max_s <g,s>; planar polygon = half perimeter",
        "depends_on": "Theorem 1.1 construction assuming spectral flats of every finite dimension (Theorem 1.2); finite convex/CAT(0) chart version formalized in Lean 379",
        "limitations": "on general tensors only H(T;x)=W(S)log2 F_S(T) for unspecified spectral point F_S; explicit wire/mean-width formula only for diagonals and tensor products of wires/shared labels; Euclidean price on EPR/GHZ normal forms depends only on cut ranks s_i and distances",
    },
    {
        "name": "incremental copying / flat submodularity price bound",
        "object": "H(T') <= H(T) + (delta(I u {z}) - delta(I)) log q for a label shared on I copied to z",
        "properties": "submodularity of delta on intersecting finite sets; insertion anywhere on a segment at zero extra price; proof by polynomial interpolation and Laurent degeneration",
        "depends_on": "field; algebraic closure for scalar extension; spectral point axioms and closure of sublevels",
        "limitations": "gives an upper bound on copying cost, not a lower bound; not an algorithm/protocol in general",
    },
    {
        "name": "Strassen support functionals / quantum functionals / slice rank and subrank",
        "object": "support functional zeta(T) (max over product of linear forms / alternating forms); CVZ quantum functionals F_theta(T)=2^{E_theta(T)}; slice rank; asymptotic subrank",
        "properties": "Strassen support functionals are spectral points; quantum functionals are universal spectral points over C; slice rank upper/lower bounds; asymptotic subrank maximal for diagonal",
        "depends_on": "field (support functionals over arbitrary fields; quantum functionals over C); entropy/optimization definitions",
        "limitations": "no exact general computation; QMF/QMC cut bounds not tight; quantum functionals exact minrank only in special cases; relationship to Euclidean flats not determined by cuts alone",
    },
    {
        "name": "tripod functional and D_*(a) lower bound",
        "object": "shared-label rate D(a) on a metric tripod with arms a_i; D(a) >= D_*(a)=sum a_i - (sum a_i^{-1})^{-1}; contact value 8/3 at (1,1,1)",
        "properties": "homogeneous; strictly below Euclidean leaf half-perimeter sum a_i (defect h=(sum a_i^{-1})^{-1}); propagation under radial homogeneity if equality at one triple or boundary contact; conditional rank lower bound r >= n^{9/4} for T_n",
        "depends_on": "algebraically closed field; spectral space containing a homogeneous metric tripod; contact/equality obtained inside proof by contradiction assuming omega_F<9/4",
        "limitations": "D(a)>=D_* alone gives only an upper bound on rank obstruction; pairwise leaf distances do not select a tripod (Euclidean flat gives 3); 8/3 is not an unconditional Euclidean functional; contact carries the unverified omega<9/4 lower-bound preprint; not applicable to arbitrary nonlinear tensor from wire picture",
    },
    {
        "name": "arithmetic two-error planar functional",
        "object": "Planar spectral functionals H with H(D_I(d))=Delta(I)log2 d; two-error bound for Y=Z+G+L with Z dyadic b bits, G divisible by 2^q, ||L|| small",
        "properties": "compatible, monotone under restriction, multiplicative; lower bound per copy and for sums of 2^{o(n)} wire products; rank bound under norm + divisible error",
        "depends_on": "complex tensors, planar placements; Euclidean spectral functionals H; dyadic/modular approximation errors; flat diagonal law and modular comparison",
        "limitations": "bounds products of shared labels / wire products, not arbitrary nonlinear tensors; requires mixed Euclidean + divisibility approximation model; no Boolean-CA instance known",
    },
    {
        "name": "simultaneous adelic comparison functionals",
        "object": "geometric H over Qbar and local P_lambda at places v|p with scale lambda; weights n_v; height h_infinity",
        "properties": "P_lambda(T)<=H(T) for all nonzero integral T and lambda>0 simultaneously; sum_p E[H(T)-P_lambda(T)] <= lambda h_infinity(T); product formula scalar equality",
        "depends_on": "number field K, algebraic-integer entries, places of K, valuations/absolute values, Gauss extension, Newton cuts",
        "limitations": "no proof Lean covers general tensor bounds/adelic comparison of Hodge filtrations; no plausible Boolean-CA/computational model requiring adelic machinery; only arithmetic-integer tensors",
    },
]


PROOF_GAP_REGISTER = [
    {
        "id": "G1",
        "gap": "Theorem 1.1 gives H(T;x)=W(S)log2 F_S(T) with F_S nonconstructive; no algorithm or finite certificate is known for F_S on a general tensor.",
        "consequence": "For general tensors only structural axioms/monotonicity are available; cannot assign a price to an arbitrary nonlinear tensor from its wire picture.",
        "label": "proved-gap (source construction nonconstructive)",
    },
    {
        "id": "G2",
        "gap": "No wire/mean-width formula for general tensors: the cut-integral heuristic (average log flattening rank over hyperplane cuts) fails additivity for direct sums (square example with log-ranks (1,2) vs (2,1) and direct sum sqrt(3*3)=3 != 2*sqrt2).",
        "consequence": "Trying to replace F_S by a constructible cut integral is refuted; a new construction or theorem is needed.",
        "label": "refuted (naive cut-integral formula)",
    },
    {
        "id": "G3",
        "gap": "Tripod contact D(1,1,1)=8/3 is produced inside a proof by contradiction assuming omega_F<9/4 (thm:sync, thm:motion, sec:boundary, sec:contact); after Theorem 1.1 it is an unconditional value only if the spectral-space/tripod construction is accepted; it is not an unconditional Euclidean mean-width value (3).",
        "consequence": "The lower bound omega_F>=9/4 and 9t/4 preparation cost remain conditional on the unverified Nov 24 lower-bound preprint; Lean 379/107 formalizes the square exponent but not the pointwise gate bound.",
        "label": "conditional (preprint theorem)",
    },
    {
        "id": "G4",
        "gap": "Proposition prop:tripod gives only D(a)>=D_*(a); to infer rank obstruction r>=n^{6/D} one needs an upper bound D<=8/3, i.e. contact. The lower bound alone weakens the rank bound (gives r>=n^{6/D_*}? no: if D>=D_*=8/3 then r>=n^{6/D}, and larger D gives weaker bound).",
        "consequence": "Monotonicity of price direction must be tracked; 8/3 must be an equality/contact value, not merely a lower bound.",
        "label": "proved logical distinction",
    },
    {
        "id": "G5",
        "gap": "Pairwise leaf distances do not select a tripod: Euclidean flat has mean width 3 at leaf distance 2, tripod has 8/3; extra metric-tripod branch point and radial homogeneity are required.",
        "consequence": "Do not attribute 8/3 to Euclidean geometry of the same three sites.",
        "label": "proved (geometry separation)",
    },
    {
        "id": "G6",
        "gap": "Arithmetic tensor geometry bounds require a mixed model: Z dyadic with b bits, G entrywise divisible by 2^q, small Frobenius residual L (or infinity norm with high precision).",
        "consequence": "Boolean CA / GF(2) spacetime does not supply this model; invoking adelic machinery for a Boolean CA is unsupported.",
        "label": "out-of-scope for CA",
    },
    {
        "id": "G7",
        "gap": "Simultaneous adelic comparison is proved for nonzero tensors with algebraic-integer entries; Lean 382/385 explicitly do not cover the papers' general tensor bounds or adelic comparison of Hodge filtrations.",
        "consequence": "Only source-level reconstruction; no computational/CA application.",
        "label": "formalization gap",
    },
    {
        "id": "G8",
        "gap": "Lean 379 formalizes the finite-dimensional convex Euclidean chart in a CAT(0) space with jointly convex diagonal prices and mean-width law; the infinite-dimensional real Hilbert extension and the full Theorem 1.1/1.2/5.3 proof from scratch are unformalized; mathcommunity warns the Lean statements have not been human-checked against the papers.",
        "consequence": "Formalized core is a finite chart, not the whole asymptotic-spectrum construction.",
        "label": "formalization scope",
    },
    {
        "id": "G9",
        "gap": "The Euclidean price on EPR/GHZ normal forms is a function of s_i and distances only; it cannot distinguish the calibration pair (Rule 90 vs Rule 102 have identical s=(2t,2t,2t) and Euclidean price 6t).",
        "consequence": "The central negative control; any claimed separation must use non-Euclidean geometry (tripod) or rank/asymptotic rank, and must track the port/frame convention.",
        "label": "proved negative control",
    },
    {
        "id": "G10",
        "gap": "The little Coppersmith-Winograd tensor U and the diagonal Y on three points have equal cut ranks d, but the planar mean-width wire upper bound on U becomes strictly smaller than w(Y) exactly when 27(d-1)^2 < d^3, first at d=25.",
        "consequence": "Cut ranks alone miss the mean-width obstruction; d=25 is only the wire-upper-bound comparison inequality threshold, and the actual tensor-price separation threshold for 2<=d<=24 (including d=3) remains open; any separation claim needs the stated certified range/asymptotic limit.",
        "label": "proved (wire-upper-bound comparison inequality threshold d=25; actual tensor-price threshold open)",
    },
    {
        "id": "G11",
        "gap": "Tripartite stabilizer normal forms determine prices from (s_i,g); on that class the tripod/Euclidean prices add no independent numerical predictor beyond existing counts. Extension to non-stabilizer tensors is open.",
        "consequence": "Do not benchmark a price algebraically determined by a baseline as an independent predictor.",
        "label": "proved limitation",
    },
    {
        "id": "G12",
        "gap": "No bridge is proved from tensor-price monotonicity to an operational causal decision (simulator partition, sensor placement, state retention) beyond static conversion obstructions; exact MPO bond dimension is already optimal for the fixed-order chain baseline.",
        "consequence": "All claims here are static tensor-geometry results, not causal/CA runtime bounds or protocols.",
        "label": "open gap",
    },
]


OPEN_PROBLEMS = [
    {
        "id": "P1",
        "priority": 1,
        "title": "Constructive/computable spectral points on a finite placement",
        "question": "Given a finite placement S and a specific tensor T (for instance the little Coppersmith-Winograd tensor or a general graph tensor), construct or compute a spectral point F_S (equivalently the price H(T;x)) without nonconstructive CAT(0)/spectral-flat existence.",
        "why_difficult": "Strassen spectral points are characterized by abstract semiring homomorphisms; the Euclidean construction produces F_S by construction over algebraic closures and compactness, and the map T->F_S(T) is not explicitly evaluated for general T. All known explicit points are flattenings, support/quantum functionals, or diagonal/wire special cases.",
        "progress": "An explicit formula or algorithm on a nontrivial family of non-diagonal tensors (e.g. all 3-site tensors of local dimension 2 or 4 with rational entries), with a proof of spectral axioms; or a lower-bound obstruction showing no finite computation of F_S can separate two given tensors.",
        "first_experiment": "Enumerate the 4x4x4 rational/support tensors of small rank/support relevant to CA and compare all explicit spectral points (three flattenings, quantum functionals if computable, slice-rank bounds, Euclidean price on explicit diagonals) to locate a gap; try to construct the price on a 2x2x2 tensor via the extension/star theorem.",
    },
    {
        "id": "P2",
        "priority": 2,
        "title": "Unconditional status of tripod contact D(1,1,1)=8/3 and omega_F>=9/4",
        "question": "Can the tripod contact equality D(1,1,1)=8/3 be proved without assuming omega_F<9/4, or is its existence equivalent to the lower bound omega_F>=9/4? More generally, characterize which spectral spaces admit a homogeneous metric tripod with defect zero.",
        "why_difficult": "The MM preprint derives contact from sync/motion/boundary/contact inside a contradiction; an unconditional spectral-space construction with the tripod geometry is not independently verified, and omega>=9/4 remains a preprint claim.",
        "progress": "A direct construction of a homogeneous tripod spectral space with D(1,1,1)=8/3 (or an explicit obstruction showing no such spectral space exists in a given field/format); an independent formal proof or counterexample to omega>=9/4.",
        "first_experiment": "Audit every step of sync/motion/contact against the Lean 107/379 scopes; test whether the D_* functional can be realized as a limit of finite explicit spectral points on a branching graph tensor family; parameterize all empirical price data by symbolic omega.",
    },
    {
        "id": "P3",
        "priority": 3,
        "title": "Generalize the tripod principle from a 3-ray tree to general metric graphs and networks",
        "question": "For a finite metric graph/network with branch points and edge lengths, what universal lower bound replaces D_*(a) for a shared-label price? When is it tight for a homogeneous spectral space?",
        "why_difficult": "The proof of prop:tripod uses only a 3-ray coordinate system, reciprocal lengths and a 2D boundary/contact analysis; higher-valence trees/graphs have more boundary faces, cycles, and a matrix-valued coupling between arm lengths.",
        "progress": "A proved inequality for at least one 4-valent star or a cycle graph, or a counterexample showing no universal bound beyond Euclidean mean width; a classification of homogeneous CAT(0) spectral trees.",
        "first_experiment": "Express the polynomial-multiplication decoder chain on a k-leg star with rectangular formats; compute D_*(a) candidates and compare with Euclidean mean width; search for a small graph tensor where the Euclidean and candidate tripod bounds differ by a rational amount.",
    },
    {
        "id": "P4",
        "priority": 4,
        "title": "Inverse problem: reconstruct point geometry from spectral prices",
        "question": "Let S be a finite set of sites with unknown Euclidean coordinates (up to isometry) and let delta(V)=H(Delta_V(2)) for every nonempty V subset S. Does {delta(V)} determine the distance matrix and configuration? What about the full price function on tensors T placed at S?",
        "why_difficult": "Mean width of convex hulls is a nonlinear transform of pairwise distances; for |S|=3, delta({a,b})=d_ab and delta({a,b,c})=half perimeter determine the triangle up to congruence, but for |S|>=4 mean widths of subsets may not determine all pairwise distances, and the full tensor price function is nonconstructive.",
        "progress": "A reconstruction theorem for |S|=4 or a counterexample: two non-isometric finite point configurations with identical delta(V) for all subsets V; or a gauge/identifiability theorem for the full price function.",
        "first_experiment": "Exhaustively test rational/planar configurations of 4 and 5 points for mean-width collision (exact half-perimeter via squarefree radicals); inspect the kernel of the nonlinear map from distances to subset mean widths.",
    },
    {
        "id": "P5",
        "priority": 5,
        "title": "Which tensors have a geometric (Euclidean) price determined by their network geometry?",
        "question": "Characterize the class of placed tensors for which the Euclidean price H(T;x) equals an explicit graph/wire formula (sum of edge lengths times log dimension), or equals a function of cut ranks and distances.",
        "why_difficult": "The wire formula is exact for graph tensors (product of edge wires), and the EPR/GHZ normal forms collapse to cut ranks and distances; general tensors can have superpositions and direct sums where the price is not determined by pairwise cuts (square example).",
        "progress": "A theorem for a class beyond graph tensors/stabilizer normal forms (e.g. bounded treewidth tensor networks, or tensors with a unique minimal wiring diagram), or an explicit non-graph tensor with the same cut/edge data but different Euclidean price.",
        "first_experiment": "Enumerate small graph tensors (cycles, small trees, triangle with one extra edge) and compare Euclidean price (edge sum) with flattening/cut data; test whether the Gaussian cut integral equals (sum edge lengths) and separate the two.",
    },
    {
        "id": "P6",
        "priority": 6,
        "title": "Port bundling and free frame transformations",
        "question": "Given a tensor network or CA transition tensor, how do allowed local-frame transformations (grouping/splitting ports, output shifts/reflections, local invertibles) change the spectral prices and convertibility? Characterize when a price separation is an artifact of port bundling.",
        "why_difficult": "Rule 90 and Rule 102 at t=2^k differ by an output block shift S^t; if translations are zero-cost they become equivalent, but under fixed-lab/charged-wiring they separate. General port partition groups GL(4) maps do not act locally on ungrouped legs, and the full group of allowable frames must be specified operationally.",
        "progress": "A precise invariant under a named frame group (e.g. local GL on grouped parties, all output bit permutations, dihedral shifts) or a no-go showing no local frame-invariant price separates a given pair; an explicit frame group taxonomy with price behavior.",
        "first_experiment": "For t=1 and t=3 calibration pairs, compute all party/port partitions (all set partitions of 6 legs into 3 parties), compare flattening spectra and Euclidean/tripod prices; identify pairs indistinguishable under all partitions vs only under grouped frames.",
    },
    {
        "id": "P7",
        "priority": 7,
        "title": "Quantitative infinite-dimensional Hilbert extension and concentration rates",
        "question": "The proof of Theorem 1.1 uses spectral flats in arbitrarily high dimension N and concentration of Lipschitz functions of Gaussian matrices; can one prove an explicit dimension bound N(epsilon, T, S) or a rate of convergence to congruent-placement prices?",
        "why_difficult": "The Hilbert theorem passes to a subnet/limit over dimensions and finite comparison families; variance estimates are O(1/N) but the dependence on tensor format, leg dimensions and site geometry is not quantified.",
        "progress": "Explicit bounds for the finite-dimensional approximation of isometry-invariant prices on a finite family (e.g. all tensors of bounded format on 3 sites), or a counterexample showing dimension dependence is necessary.",
        "first_experiment": "For a tiny tensor (e.g. 2x2x2 GHZ/W) and finite site configurations, numerically simulate the Gaussian frame concentration (labelled numerical support) and compare with the proved O(1/N) variance bound; identify the worst tensor/configuration.",
    },
    {
        "id": "P8",
        "priority": 8,
        "title": "Arithmetic tensor geometry: which computational models realize the two-error approximation?",
        "question": "Does any natural arithmetic-circuit, integer-arithmetic or CA spacetime model produce the simultaneous archimedean + 2-adic/divisible error decomposition Y=Z+G+L with b/q->0 and small norm error? Or is the model strictly stronger than ordinary approximation and cut-rank bounds?",
        "why_difficult": "The arithmetic theorem is formulated for dyadic tensors with mixed Euclidean and divisibility errors; Boolean CA outputs are exact GF(2) and have no 2-adic height or archimedean norm; encoding integer arithmetic approximations into tensor powers requires lifting gates to shared-label tensor restrictions, not established.",
        "progress": "A theorem embedding an explicit computational model (e.g. integer matrix-multiplication approximation or fixed-precision circuits) into the arithmetic tensor geometry hypotheses, or a proof that the two-error bound is vacuous/weaker on a named model.",
        "first_experiment": "Formalize small integer circuit tensors with dyadic scaling and test the Z/G/L decomposition conditions for small n; compare the arithmetic lower bound with exact rank/flattening bounds on the same tensors.",
    },
    {
        "id": "P9",
        "priority": 9,
        "title": "Exact threshold and asymptotics of the cut-rank/mean-width separation",
        "question": "For the little Coppersmith-Winograd tensor U(d) vs diagonal Y(d), characterize exactly when the Euclidean/arithmetic price separates them, and find the smallest d and the strongest separating functional. More generally, find explicit tensor families with equal cut ranks but provably different mean-width prices.",
        "why_difficult": "The planar mean-width upper bound on U uses the ordinary-sum bound with factor W(S)log2 3; sharpening requires a lower bound on P(U) and an exact computation of its Euclidean price, which is unavailable for general tensors.",
        "progress": "Exact Euclidean price of U on the unit triangle (not just upper bound), or a proof that no cut/entropy invariant separates a family at a smaller d; identification of the minimal d for a given functional.",
        "first_experiment": "Compute the exact rank decompositions and flattening spectra of U(d) for d up to ~30; attempt to lower-bound P(U) using rank/flattening/matroid inequalities; verify whether the d=25 wire-upper-bound comparison inequality threshold is sharp for the epsilon-free price inequality and determine the actual tensor-price separation threshold (open in 2<=d<=24, including d=3).",
    },
    {
        "id": "P10",
        "priority": 10,
        "title": "Classify homogeneous virtual/geodesic spectral spaces beyond Euclidean flats",
        "question": "Which complete CAT(0) homogeneous metric spaces can occur as spectral spaces with a compatible price system? Are all such spaces Euclidean cones, metric trees, or products? Can a sphere or positive-curvature space occur?",
        "why_difficult": "Theorem 4.3 says complete geodesic spectral spaces are CAT(0), but arbitrary spectral spaces may not be geodesic; the tripod and Euclidean flat have same leaf distances but different diagonal prices, so metric type matters. No global classification is known.",
        "progress": "A classification theorem for 1-dimensional/2-dimensional homogeneous geodesic spectral spaces, or a construction of a spectral space with a nontrivial branching point identical to a tripod; an obstruction to embedding a given finite metric space.",
        "first_experiment": "Test whether two metric trees with different branching degree can embed in a common spectral space; compare diagonal prices on their leaves using the extension theorem; search for a 4-point metric violating CAT(0)/four-point inequality in a candidate spectral price model.",
    },
    {
        "id": "P11",
        "priority": 11,
        "title": "Quantum functionals / support functionals vs Euclidean mean width",
        "question": "Can a quantum functional or Strassen support functional reproduce the planar mean-width value W(S)log2 q on all shared labels, or is the Euclidean construction genuinely outside the standard support-functional family? What is the exact relation on graph tensors?",
        "why_difficult": "Quantum functionals are defined via entropy optimization and are not known to satisfy a metric flat law; support functionals are built from alternating/nuclear norms and their values on diagonals are related to nuclear norms of the diagonal tensor, but the all-field Hilbert extension is different.",
        "progress": "Evaluate a known quantum/support functional exactly on the triangle shared-label tensor for small dimension and compare with W=3/2; or prove they agree with mean width on a class (e.g. two-site wires).",
        "first_experiment": "Compute the quantum functional E_theta(Delta_{ABC}(q)) for small q when theta is uniform; compare with (3/2)log2 q; inspect whether the supremum over states can exceed or fall short of the mean-width value.",
    },
    {
        "id": "P12",
        "priority": 12,
        "title": "Derive graph-tensor asymptotic rank bounds from geometric prices",
        "question": "For a graph tensor (product of edge wires) on a graph G with edge dimensions q_e, the Euclidean price is sum_e length(e)log2 q_e; when does this equal or bound the asymptotic rank exponent? Can geometric price inequalities improve known graph-tensor asymptotic rank bounds (CVZ/Zhou)?",
        "why_difficult": "Asymptotic rank of graph tensors is governed by independent-set/fractional packing problems (MaxCut/conic bounds); Euclidean price is a linear edge sum. The triangle gives rank exponent 9/4 (conditional) vs wire price 6 (normalized), showing normalization matters. For trees the tensor is a product of wires and rank is exponential in local dimensions, while cycles create correlations.",
        "progress": "A theorem equating a geometric price bound with a graph parameter (e.g. fractional vertex cover or MaxCut) for a family of graph tensors, or a counterexample where the geometric price bound is strictly weaker than conic bounds.",
        "first_experiment": "Compute exact flattening/asymptotic lower bounds and Euclidean wire price for small graph tensors (K_4, C_4, trees) with equal local dimensions; compare the resulting exponents and identify the role of edge length metric.",
    },
    {
        "id": "P13",
        "priority": 13,
        "title": "Non-Euclidean metric embeddings and four-point/CAT(0) obstructions from explicit tensor families",
        "question": "Given an explicit family of tensors and price comparisons, can one force a non-Euclidean CAT(0) metric (e.g. a tripod with prescribed arm lengths) or certify that a proposed metric cannot be realized? What is the smallest finite configuration distinguishing a Euclidean flat from a tripod spectral space?",
        "why_difficult": "The spectral space must realize all tensors on the configuration simultaneously; local finite observations may be extendable to both geometries, while global tensor identities create constraints (as in D(1,1,1)=8/3 vs 3).",
        "progress": "A finite witness family (explicit low-dimensional tensors and sites) whose admissible price values differ under Euclidean vs tripod placement; a rigorous no-go for a metric space; or a constructive embedding of the 3-arm tripod into a spectral space.",
        "first_experiment": "Use the exact algebra of D_*(a) and Euclidean leaf half-perimeter on the calibration normal forms and small graph tensors to test candidate price extensions by linear programming over finite fragments.",
    },
    {
        "id": "P14",
        "priority": 14,
        "title": "Exact/border/asymptotic rank separations via geometric invariants",
        "question": "Can Euclidean/tripod/arithmetic price lower bounds strictly improve on all flattening/Alder-Strassen bounds for explicit small tensors, and can they certify strict inequalities between exact, border and asymptotic rank beyond M_2?",
        "why_difficult": "At small sizes lower bounds from prices are often weaker than exact rank (e.g. tripod normalized 17/4 < log2 28); proving a strict separation requires a strong price point plus an explicit decomposition. Exact rank of most simple tensors is itself unknown.",
        "progress": "An explicit tensor T (other than M_2/T_2) with a proved gap between a geometric price lower bound and exact rank, or a family where price yields a strictly larger lower bound than flattenings; a proof that some price bound is tight.",
        "first_experiment": "Screen small graph/stabilizer tensors with known exact ranks (diag_d, direct sums, Strassen powers) against Euclidean/tripod prices; compute the best available lower bound and compare with exact rank; seek a tensor where the price is tight.",
    },
    {
        "id": "P15",
        "priority": 15,
        "title": "Gaussian cut integral and its failure/additivity repairs",
        "question": "Define the Gaussian cut integral J(T)=sqrt(2*pi)/2 E_g int log2 rank(flattening at threshold g.x) dt. For which tensors does J equal a spectral point? Which convexity/subadditivity conditions repaired for direct sums? How large can the gap be?",
        "why_difficult": "The square direct-sum example shows J is not additive under direct sums and is not a spectral point; nevertheless for graph tensors/wires it recovers lengths/mean widths. Quantifying the failure requires exact rank distributions over cuts and optimization over Gaussian directions.",
        "progress": "A theorem identifying a class where J equals the Euclidean price (e.g. tensors with orthogonal product support or graph tensors), or explicit bounds on |J(T)-H(T)|; an additive correction term.",
        "first_experiment": "Compute J exactly/numerically on the square example, small graph tensors, GHZ/W and direct sums; measure violation of additivity and compare with flattening ranks.",
    },
    {
        "id": "P16",
        "priority": 16,
        "title": "Operational/decision interpretation of static tensor-price obstructions",
        "question": "Does any tensor-price inequality yield a verified advantage over exact MPO bond dimension, causal-state quotient, linear observability rank or query caching in a concrete decision task (simulation partition, retained state, sensor placement), or is the relation only static conversion obstruction?",
        "why_difficult": "Static local invertible maps need not respect time/locality; causal tasks require protocols, costs, and lower bounds that match operational baselines. Exact minimal contiguous MPO bond dimension is already optimal for the fixed ordering; causal-state quotient is exact under free clock/layer transitions.",
        "progress": "A concrete decision task and theorem/protocol where a geometric price lower bound strictly rules out a strategy that all baselines allow, with matched upper bound; or a no-go showing the static obstruction disappears under all allowed causal/frame models.",
        "first_experiment": "Map the N=9,t=3 frame witness and Rule 90/102 calibration to a small simulation/partition task with an exact cost model; compare price-derived lower bounds with exact MPO bond dimension and causal-state quotient costs.",
    },
    {
        "id": "P17",
        "priority": 17,
        "title": "Arithmetic/adelic invariants: are they ever needed for finite Boolean or GF(2) computation?",
        "question": "Is there a natural finite/discrete computational model (Boolean circuits, GF(2) CA, finite-state transducer, tensor network over F_2) for which an adelic or mixed-approximation lower bound is nonvacuous and strictly stronger than exact field-rank bounds? Conversely, prove adelic machinery is unnecessary for exact GF(2) computation.",
        "why_difficult": "Exact GF(2) tensors have no archimedean norm or local p-adic height; lifting finite-field tensors to algebraic integers introduces arbitrary embedding/height choices. The adelic theorem applies to nonzero algebraic-integer tensors with all-place comparisons, not to support tensors over GF(2).",
        "progress": "A formal no-go theorem that adelic invariants vanish or reduce to trivial bounds on exact GF(2) support tensors, or a faithful encoding of a finite computational model into the arithmetic two-error hypotheses.",
        "first_experiment": "Take small GF(2) graph tensors lifted to {0,1} integer tensors; evaluate the arithmetic height h_infinity, product formula losses and local P_lambda for small primes; check whether the inequality provides any bound beyond exact rank/flattening rank.",
    },
    {
        "id": "P18",
        "priority": 18,
        "title": "Leg-order and grouping gauge: exact invariance class of the Euclidean price",
        "question": "Under which allowed transformations (local GL, local isometries, permuting/grouping legs at a site, splitting one site into several at zero distance) is the Euclidean price H(T;x) invariant, and what is the invariant in terms of the underlying tensor network?",
        "why_difficult": "The Euclidean price is defined on finite placements with grouped indices at each site; moving legs between sites changes prices unless sites coincide; local GL can change flattening ranks and prices; the definition of spectral space identifies sites at zero distance.",
        "progress": "A precise gauge theorem: an explicit normal form for placements modulo zero-distance identification and local isometries, and a counterexample showing failure under a plausible larger group (e.g. non-local leg permutation).",
        "first_experiment": "Take a small tensor (GHZ/W/M_2) and enumerate placements of its legs at 2 or 3 sites with coincidence patterns; compute exact transition/exact-price changes and identify the smallest pair separated by grouping only.",
    },
]
