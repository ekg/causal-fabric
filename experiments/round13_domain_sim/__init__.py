"""Round-13 lane B1 (``domain-simulator``): domain-aware event-driven simulator.

Owned by: ``experiments/round13_domain_sim/`` and
``tests/test_round13_domain_sim.py``.

Module layout
-------------
``core``      exact ECA/ring primitives, rule-derived pure-shift vacuum orbit
              discovery (declared cap ``p <= 14``), phase background rows,
              deterministic SHA-256 helpers and exact operation counters.
``walls``     interface/morphism catalogue: local one-step certificate for a
              phase cut, deterministic alignment map, cycles/velocities,
              phase-displacement charges, morphism composition, rewrite table.
``domains``   domain configuration on a ring (cyclic cuts + phase domains),
              canonical cut extraction, exact row reconstruction, exact
              collision-time search, event loop, declarative failures.
``objects``   composite bound objects with a declared internal cycle
              (``q``-periodic rigid translation with residue condition
              ``D - s*q = 0 (mod p)``) used by the sustained experiment.
``experiments``  declared experiments, direct-CA verification, recurrence
              certificates, hypothesis-violation witnesses, cost accounting.
``run_all``   deterministic driver writing ``data/results.json`` and
              ``manifest.json``.
"""

from __future__ import annotations

LANE = "domain-simulator"
MODULE_OWNER = "round13-domain-simulator"
