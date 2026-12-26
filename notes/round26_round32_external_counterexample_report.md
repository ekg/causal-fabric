# Reported Round-32 counterexample (external note, pending witness)

An external report describes a counterexample to Round-32 Theorem 1 with:
- k=2 components, R=7 observable residual states, A=7 actions,
- marginal minima m=(3,3), 4 candidate minimal-family combinations,
- 0 combinations satisfying all-pair guard correlation,
- joint realization at (3,3) present.

The reported solver output was `gc_pairs: 0`, `joint: True`, `order_ok: False`,
`factorization_ok: True`. The last value was caused by a diagnostic early return
in `experiments/round26_round32/core.py` when `gc_pairs == 0` and `joint == True`;
that branch is fixed in the working tree so `factorization_ok` is `False`.

The explicit controller/step/output/network fields for this witness have not yet
been provided or independently reproduced here. Until they are committed and
verified, Round-32 Theorem 1's general necessity claim must be treated as
**refuted by external report / provisional** rather than proved; the Lean
`gc_of_reachable_singletons` theorem only proves the conditional reduction from
reachable-singleton cover to GC, not the disputed minimality-to-reachability
step.
