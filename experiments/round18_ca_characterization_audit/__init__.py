"""Round-18 independent audit lane ``round18_ca_characterization_audit``.

Adversarial/heterodox audit of ``experiments/round18_ca_characterization``
(R18CACH-).  All arithmetic is this lane's own exact implementation: Python
``int`` bit masks, GF(2) elimination, exact ``fractions.Fraction`` ranks and
exact finite enumeration.  No float, no RNG, no clock, no third-party import,
no sibling-lane import (the audited lane is read as committed text/JSON/TSV
only).
"""

LANE = "round18_ca_characterization_audit"
OWNER = "round18-ca-characterization-audit"
ROUND = 18
PREFIX = "R18CAAU-"
