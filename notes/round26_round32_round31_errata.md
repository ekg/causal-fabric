# Additive Round-31 Errata / Reconciliation (Round 32)

This note reconciles Round-31 secondary wording without rewriting Round-31 history:

- Round31 R31REF-01/T1 marked the k=2 marginal-minimum GC **necessity** conjectural; Round32 Theorem 1 supplies a minimal-profile support-factorization proof and retains the qualification that the full composed proof is manuscript-prose plus Lean reduction, not a fully Lean-formalized minimality proof.
- Round31 R31REF-04/T3 left universal `n_i<=R` open and observed max frontier coordinate `R`; Round32 Theorem 3 gives a verified R=3 multiset exact-support profile `(8,1)` attaining `2^R=8` and refuting `n_i<=R` in that convention; distinct-only n_i>R remains unfound/no claim.
- Round31 REALIZE(Q) membership and binomial/BFS prose are explicitly demoted in Round32 Theorem 3 / R32REF-07; Round31 dfs_leaf_bound remains Lean-checked.
- Round31 `pairwise projections do not suffice` statement is refined in Round32 Theorem 2 with an explicit positive/negative k=3 certificate pair and Lean abstraction `pairwise_projection_not_sufficient`.
