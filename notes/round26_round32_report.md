# Round 32 Report

- Baseline: clean approved Round-31 `f9b69d03939bfda0c1faed57b4fc21f2844bb084`.
- Lane `experiments/round26_round32/`: 4/4 checks (`factorization`, `projection_hierarchy`, `cutoff_tightness`, `certificate_verifier`).
- Theorem 1 k=2 minimal-profile factorization is REFUTED by the certified R=7,A=7 counterexample (m=(3,3), 4 option pairs, gc_pairs=0, joint=True); `CausalCounterexample.lean` proves separation; corrected claims/errata committed.
- Theorem 2: k>=3 projection hierarchy; explicit negative k=3 R=2 A=2 witness (profile 2,2,2) with all pair-GC certificates and full infeasible; positive chain_L2_k3 profile (1,1,2); verifier reconstructs and rejects corruptions.
- Theorem 3 corrected: cutoff-tightness is RETRACTED because multiset (8,1) is dominated by distinct-only (3,1). The 2^R cutoff is not tight for minimal profiles: duplicate supports are removable giving upper bound 2^R-1 (candidate count 7/15 at R3/R4) and explicit-enumeration lower bound at least 2^R-2 valid size-2 families {R,X} (solver ordered options 12/37). Universal n_i<=R is refuted on feasible distinct-only profiles by R=2 profile (2,3) (network verified, dominated by (2,1)); no Pareto-frontier >R claim. Binomial/BFS/REALIZE membership demoted to qualified prose; Round31 dfs_leaf_bound preserved.
- Verifier: 37/37 corrupted fields rejected (including every new k2/k3/cutoff field); independent worker harness reproduces counts and 80-case spot check; committed worker harness reproduces counts and 80-case spot check (73=73, 0 mismatches).
- Provenance: Round1-31 preserved; additive errata and source ledger/novelty matrix; checker and quick gate pass.
