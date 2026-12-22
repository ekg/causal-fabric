"""EPR/GHZ normal-form counts, Euclidean price identity, and exact checks.

For a tripartite stabilizer normal form (three parties A,B,C) let
  e_AB, e_BC, e_CA  = numbers of shared EPR pairs on the indicated edge,
  g                = number of shared GHZ bits (3-party diagonal bits).
Then local Schmidt ranks (log2 marginal ranks) are
  s_A = e_AB + e_CA + g,
  s_B = e_AB + e_BC + g,
  s_C = e_BC + e_CA + g.
For a Euclidean chart with party distances d_AB, d_BC, d_CA, the price of a
pair bit is d_ij and the price of a GHZ bit is the normalized mean width of
the convex hull of the three points, i.e. half the perimeter:
  (d_AB + d_BC + d_CA)/2.
The Euclidean price identity is checked exactly below.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple


def _f(x) -> Fraction:
    return Fraction(x)


@dataclass(frozen=True)
class Counts:
    """Exact EPR/GHZ normal-form counts (extended to rational weights)."""
    e_ab: Fraction = Fraction(0)
    e_bc: Fraction = Fraction(0)
    e_ca: Fraction = Fraction(0)
    g: Fraction = Fraction(0)

    def __post_init__(self):
        object.__setattr__(self, "e_ab", _f(self.e_ab))
        object.__setattr__(self, "e_bc", _f(self.e_bc))
        object.__setattr__(self, "e_ca", _f(self.e_ca))
        object.__setattr__(self, "g", _f(self.g))

    @property
    def e_total(self) -> Fraction:
        return self.e_ab + self.e_bc + self.e_ca

    @property
    def s(self) -> Tuple[Fraction, Fraction, Fraction]:
        return s_from_counts(self)

    def price(self, pair_price=Fraction(2), triple_price=Fraction(8, 3)) -> Fraction:
        pair_price = _f(pair_price)
        triple_price = _f(triple_price)
        return pair_price * self.e_total + triple_price * self.g

    def euclidean_price(self, d_ab, d_bc, d_ca) -> Fraction:
        d_ab, d_bc, d_ca = _f(d_ab), _f(d_bc), _f(d_ca)
        return (
            self.e_ab * d_ab
            + self.e_bc * d_bc
            + self.e_ca * d_ca
            + self.g * (d_ab + d_bc + d_ca) / 2
        )


def s_from_counts(counts: Counts) -> Tuple[Fraction, Fraction, Fraction]:
    s_a = counts.e_ab + counts.e_ca + counts.g
    s_b = counts.e_ab + counts.e_bc + counts.g
    s_c = counts.e_bc + counts.e_ca + counts.g
    return (s_a, s_b, s_c)


def counts_from_s_and_g(s: Sequence[Fraction], g: Fraction) -> Counts:
    """Recover counts from local entropies s and g (requires consistency)."""
    s_a, s_b, s_c = (_f(x) for x in s)
    g = _f(g)
    e_ab = (s_a + s_b - s_c - g) / 2
    e_bc = (s_b + s_c - s_a - g) / 2
    e_ca = (s_c + s_a - s_b - g) / 2
    return Counts(e_ab, e_bc, e_ca, g)


def euclidean_price_from_counts(counts: Counts, d_ab, d_bc, d_ca) -> Fraction:
    return counts.euclidean_price(d_ab, d_bc, d_ca)


def euclidean_price_from_s(s: Sequence[Fraction], d_ab, d_bc, d_ca) -> Fraction:
    s_a, s_b, s_c = (_f(x) for x in s)
    d_ab, d_bc, d_ca = _f(d_ab), _f(d_bc), _f(d_ca)
    return (
        d_ab * (s_a + s_b - s_c)
        + d_bc * (s_b + s_c - s_a)
        + d_ca * (s_c + s_a - s_b)
    ) / 2


def price_from_counts_in_s_form(counts: Counts, pair_price=Fraction(2), triple_price=Fraction(8, 3)) -> Fraction:
    """General identity for arbitrary pair and triple prices.

    For s_sum = s_A+s_B+s_C = 2*(sum e) + 3g,
      pair_price*(sum e) + triple_price*g
        = (pair_price/2)*s_sum + (triple_price - 3*pair_price/2)*g.
    For pair_price=2 this simplifies to s_sum + (triple_price-3)*g.
    """
    pair_price = _f(pair_price)
    triple_price = _f(triple_price)
    s_sum = sum(counts.s)
    return (pair_price / 2) * s_sum + (triple_price - 3 * pair_price / 2) * counts.g


def check_euclidean_identity(counts: Counts, d_ab, d_bc, d_ca) -> bool:
    s = counts.s
    lhs = euclidean_price_from_counts(counts, d_ab, d_bc, d_ca)
    rhs = euclidean_price_from_s(s, d_ab, d_bc, d_ca)
    return lhs == rhs


def check_general_price_identity(counts: Counts, pair_price, triple_price) -> bool:
    return counts.price(pair_price, triple_price) == price_from_counts_in_s_form(
        counts, pair_price, triple_price
    )


def calibration_counts(t=1) -> Tuple[Counts, Counts]:
    """Counts for scaled Rules 90 and 102/170 at t copies of the 3-site ring.

    Rule 90: 2t global GHZ bits, no pair bits.
    Rule 102: t pairs on each of the three edges, no GHZ bits.
    """
    t = _f(t)
    rule90 = Counts(e_ab=0, e_bc=0, e_ca=0, g=2 * t)
    rule102 = Counts(e_ab=t, e_bc=t, e_ca=t, g=0)
    return rule90, rule102


def null_direction(u) -> Tuple[Fraction, Fraction]:
    """Change in (e_AB,e_BC,e_CA;g) preserving all s_i: (+u,+u,+u;-2u)."""
    u = _f(u)
    return (u, -2 * u)


def check_null_direction_preserves_s(u=Fraction(1), base: Counts = None) -> bool:
    if base is None:
        base = Counts(0, 0, 0, 2)
    u = _f(u)
    shifted = Counts(base.e_ab + u, base.e_bc + u, base.e_ca + u, base.g - 2 * u)
    return shifted.s == base.s


def generalized_shared_label_weights(
    pair_weights: Dict[str, Fraction], triple_weight: Fraction
) -> Counts:
    """Product of arbitrary shared labels on edges/triple with weights log2(d).

    `pair_weights` keys are 'AB','BC','CA'; weights are arbitrary rationals
    (for d-level labels these represent log2 d; the algebraic identity is
    linear in the weights and therefore holds for real log2 d by linearity).
    """
    return Counts(
        e_ab=pair_weights.get("AB", 0),
        e_bc=pair_weights.get("BC", 0),
        e_ca=pair_weights.get("CA", 0),
        g=triple_weight,
    )


def all_small_counts(limit: int = 3) -> Iterable[Counts]:
    for e_ab in range(limit + 1):
        for e_bc in range(limit + 1):
            for e_ca in range(limit + 1):
                for g in range(limit + 1):
                    yield Counts(e_ab, e_bc, e_ca, g)
