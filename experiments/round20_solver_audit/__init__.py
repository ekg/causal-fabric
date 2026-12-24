"""Round-20 lane `round20_solver_audit`: independent collision-set solver/auditor.

Second exact solver/auditor for finite deterministic message networks built
independently from message functions/collision sets; reads committed
Round-19 foundation JSON text only and performs differential, semantic,
certificate and metamorphic audits.  Pure stdlib integer arithmetic; no floats,
RNG, clock or sibling-lane imports.
"""
