# Additive Round-31 Errata / Reconciliation (Round 32)

This note reconciles Round-31 secondary wording without rewriting Round-31 history:

- Round31 R31REF-01/T1 marked the k=2 marginal-minimum GC **necessity** conjectural; Round32 initially claimed a factorization proof, but the certified external counterexample now **refutes** necessity. See `notes/round26_round32_counterexample_errata.md`; Round31 sufficiency remains valid.
- Round31 R31REF-04/T3 left universal `n_i<=R` open and observed max frontier coordinate `R`; Round32 initially claimed an R=3 multiset `(8,1)` witness attained `2^R=8`, but this is RETRACTED: `(8,1)` is dominated by feasible distinct-only `(3,1)` and does not establish cutoff tightness. Instead duplicate support removal yields the improved bound `2^R-1` (candidate count attained 7/15 at R=3/4), and universal feasible-profile `n_i<=R` is REFUTED by a distinct-only R=2 profile `(2,3)` (n=3>2, dominated by `(2,1)`, so no Pareto-frontier claim).
- Round31 REALIZE(Q) membership and binomial/BFS prose are explicitly demoted in Round32 Theorem 3 / R32REF-07; Round31 dfs_leaf_bound remains Lean-checked.
- Round31 `pairwise projections do not suffice` statement is refined in Round32 Theorem 2 with an explicit positive/negative k=3 certificate pair and Lean abstraction `pairwise_projection_not_sufficient`.
