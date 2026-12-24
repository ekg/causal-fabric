"""Round-18 lane `round18_ca_higherdim`: exact cellular-spacetime costs on
``d``-dimensional tori (claim prefix ``R18CAHD-``).

Central arithmetic is exact throughout: Python integers, GF(2) bit-mask
polynomials, GF(2) linear algebra, exact Boolean truth tables, exact integer
Gram matrices and exact integer characteristic polynomials (Faddeev-LeVerrier
over ``Z``), fractions.Fraction only for ratio reduction.  No floating point,
no randomness, no wall clock, no third-party import, no sibling-lane import.
"""

from . import core as C
from . import sections as S
