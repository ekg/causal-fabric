"""Round-8 lane B1: formalization and audit of the H1/H110-ring lift.

The lane proves the conditional implication theorems (H1_block(r) =>
M4 EXPTIME-completeness, H1_smallring(r) => M3 PSPACE-completeness),
separates the two hypotheses, records precise obstructions to naive
variants, and provides bounded exact checks of the wrappers and arithmetic.
Cook's glider-level Rule-110 gadget is not verified here; that remains the
conjectural premise.
"""

from . import core, checks, hypotheses

__all__ = ["core", "checks", "hypotheses"]
