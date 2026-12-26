# Round 32 Audit Summary

- Checker reconstructs and verifies results, checks, claims, Lean theorem map/statements, source/novelty ledger, manifest hashes and additive preservation.
- 4/4 lane checks pass; 37/37 corrupted certificate fields rejected including all new fields; independent worker harness reproduced; certified counterexample and Lean CausalCounterexample.complete_separation verified.
- Lean `CausalRound32Refinement.lean`: 3 theorem declarations, direct compile rc=0, standard axioms only (`gc_of_reachable_singletons`, `pairwise_projection_not_sufficient`, `cutoff_arithmetic_tight`).
- Corrected scope: Theorem 1 necessity REFUTED by certified counterexample (Lean CausalCounterexample.lean); Round31 sufficiency retained; complexity: cutoff-tightness retracted, dedup bound 2^R-1 and candidate tightness 7/15 verified, feasible-profile n_i>R refuted by R=2 (2,3) dominated profile, frontier claim open; binomial/BFS/REALIZE demoted; verifier corruption coverage 37/37.
