"""Round-18 Wave-15 lane `round18_ca_composition4`: exact intrinsic CA
composition and tradeoff theory (claim prefix ``R18CC4-``).

Central arithmetic is exact throughout: Python integers, GF(2) bit-mask
polynomials in ``R_n = GF(2)[S]/(S^n+1)``, extended Euclid over GF(2)[S],
exact integer radii / word lengths / support statistics and exact GF(2)
group-ring products.  No floating point, no randomness, no wall clock, no
third-party import, no sibling-lane import.
"""

from . import core as C
