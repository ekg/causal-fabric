# Round 32 Report

- Baseline: clean approved Round-31 `f9b69d03939bfda0c1faed57b4fc21f2844bb084`.
- Lane `experiments/round26_round32/`: 4/4 checks (`factorization`, `projection_hierarchy`, `cutoff_tightness`, `certificate_verifier`).
- Theorem 1: k=2 minimal-profile support factorization proved in manuscript; Lean reduction `gc_of_reachable_singletons`; exhaustive 6012/3052/2760=2760 diagnostics (2760 factorization checked, 0 violations) and 120 generated cases 0 mismatches.
- Theorem 2: k>=3 projection hierarchy; explicit negative k=3 R=2 A=2 witness (profile 2,2,2) with all pair-GC certificates and full infeasible; positive chain_L2_k3 profile (1,1,2); verifier reconstructs and rejects corruptions.
- Theorem 3: R=3 cutoff-tightness witness profile (8,1) attains 2^R=8 (8 reachable local states, 3 distinct supports) and refutes universal n_i<=R in multiset exact-support convention; distinct profile (3,1) feasible; no distinct-only >R found. Binomial/BFS/REALIZE membership demoted to qualified prose; Round31 dfs_leaf_bound preserved.
- Verifier: 20/20 corrupted fields rejected; committed worker harness reproduces counts and 80-case spot check (73=73, 0 mismatches).
- Provenance: Round1-31 preserved; additive errata and source ledger/novelty matrix; checker and quick gate pass.
