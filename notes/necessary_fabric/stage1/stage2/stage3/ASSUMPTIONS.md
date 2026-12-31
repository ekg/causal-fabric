# Stage 3 Assumptions

- **A1 Finite deterministic policy worlds:** Stage-3 adaptive policy synthesis
  runs on Stage-2 finite local-event worlds plus active_probe (3 sites: role
  bits 0,1; sensor site2 copies site0 on `probe`). Belief states are finite sets
  of `(original,current)` pairs; policies map observation histories to actions;
  finite belief AND-OR attractor is exact for reachability to goal predicate.
- **A2 Policy scope:** k-step/branching policy trees are deterministic; hidden
  original-label oracles and pre-damage observation memory are distinguished
  from post-damage observation only. Arbitrary stochastic/continuous-history
  controllers remain open.
- **A3 Stochastic model:** each stochastic action is a finite rational
  probability distribution over ordinary one-site-write Stage-1 `LocalEvent`
  branches; probabilities sum to1. Step probabilities are exact Fractions;
  eventual hitting solves finite rational linear systems `(I-Q)h=b` on states
  that can reach target (non-reaching states have h=0). Fixed-action policies;
  arbitrary adaptive stochastic policies open.
- **A4 Bounded counter:** W_m has one site value 0..m and one action inc
  incrementing until m; observer reads only `at_bound=(value==m)`. Trace equality
  up to B and minimal separating length are exact for words over one action.
  This is a boundary example, not a claim about all infinite-state systems.
- **A5 Fabric families:** finite directed/bidirectional graph propagation
  fabrics n=6; operational distance = shortest directed path; shortcut response
  is exact difference of source/all-pairs sums. Interface scaling rows call
  Stage-2 exact product bisimulation for ring n=4..10. No physical geometry or
  universal shared-fabric law claim.
- **A6 Lean/axioms:** Stage-3 Lean theorem no axioms/no Mathlib; forbidden
  tokens absent; Stage-1 retention 3 no axioms/resource 2 standard Mathlib
  axioms; Stage-2 theorems no axioms.
- **A7 Preservation:** Stage-1 and Stage-2 frozen stage files byte-identical;
  Stage-1 manifest living-doc hashes refreshed only; Stage-2 manifest unchanged;
  Stage-1 and Stage-2 checkers PASS.
