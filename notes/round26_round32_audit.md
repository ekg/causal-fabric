# Round 32 Audit Summary

- Checker reconstructs and verifies results, checks, claims, Lean theorem map/statements, source/novelty ledger, manifest hashes and additive preservation.
- 4/4 lane checks pass; 20/20 corrupted certificate fields rejected with explicit mismatch errors; worker harness reproduced.
- Lean `CausalRound32Refinement.lean`: 3 theorem declarations, direct compile rc=0, standard axioms only (`gc_of_reachable_singletons`, `pairwise_projection_not_sufficient`, `cutoff_arithmetic_tight`).
- Open/qualified scope: minimal-profile factorization printed proof is prose outside Lean; Lean formalizes the singleton-reachability reduction; binomial/BFS accounting and REALIZE membership explicitly demoted; distinct-only n_i>R remains untested/open; no hardness/asymptotic claim.
