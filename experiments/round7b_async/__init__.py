"""Round 7B lane 1: clock-free asynchronous interaction protocols.

Modules:
- ``core``: finite event structures (partial-order semantics), configurations,
  linear extensions, quotient by event identification, parallel composition and
  feedback wiring, and bounded exhaustive checks.
- ``aia``: finite asynchronous interface automata with multi-port atomic steps,
  rendezvous composition, blocking/quiescence/deadlock classification, fairness
  on ultimately periodic runs, confluence, and synchronous explicit-clock
  comparison.
- ``protocols``: handshake encodings (2-phase toggle, 4-phase level), bounded
  backpressure buffers, feedback channels, and bounded protocol witnesses.
- ``checker``: runs all bounded exact checks and builds ``results.json``.
"""
