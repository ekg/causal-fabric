# Round 31 Report: Guard Criterion, Complexity, and Duplicate Boundary

Baseline: clean approved Round-30 commit
`141badebba4cd7309f5813a6e07a44137e552f8e`.

## Delivered
- **Manuscript** `manuscript_round26_round31_refinement.md`: Theorem 1 (k=2
  marginal-minimum guard-correlation criterion), Theorem 2 (exact decision
  condition and relation to Round-30 solver/m_i=1 corollary), Theorem 3
  (complexity/search-space classification and bounds), Theorem 4 (canonical
  view-set vs same-budget congruent quotient boundary), Theorem 5 (Round-28 vs
  Round-30 dead-state divergence).
- **Exact lane** `experiments/round26_round31/`: `core.py`, independent
  `verifier.py`, `lab.py`, `run_all.py`, deterministic `data/results.json`,
  claims `R31REF-01..09`, manifest. Lab checks 4/4:
  1. `guard_criterion`: exhaustive quotient-dedup R=2,A=2 all-output domain
     (6012 specs; 3052 marginal-feasible; 2760 GC-true = 2760 jointly feasible;
     0 mismatches; m_i=1 400/400); 60 generated held-out cases seed31337 0
     mismatches; known calibration/positive product certificate verified.
  2. `complexity_measurements`: tight all-candidate constructions R3=7, R4=15;
     candidate/layout/target/profile bounds and parameterized classification;
     measured search/pruning/cutoff slack on chain/seed/pure-guard/all-candidate
     instances; verifier-checked certificates.
  3. `duplicate_boundary`: congruent quotient instance (2,1)->(1,1), strict
     noncongruent duplicate instance (2,3)->view profile (2,2) with comp0
     unchanged, dead-state divergence minimal witness (Round28 (2,2) vs
     Round30 reject, equal frontiers).
  4. `certificate_verifier`: valid guard/complexity/boundary certificates pass;
     16 tampered fields rejected.
- **Lean** `proofs/lean_mathlib/round26_metadata/Round31/CausalCanonicalViewSupport.lean`:
  63 theorem/lemma declarations proving canonical view-set exact support equals
  view set, injection/no duplicate supports, C3 nonvacuous instance and
  single-configuration collapse corollaries, full product realization theorem `gc_product_realization`, and DFS leaf bound `dfs_leaf_bound`; direct compile rc=0, no forbidden
  tokens, standard axioms only; theorem map 63/63.
- **Sources/novelty**: 19-record ledger (preserved inherited Round30 verified
  records plus new metadata-level complexity/asynchronous synthesis records
  with caveats), conservative novelty matrix, no priority claims.
- **Reconciliation**: additive errata note records stale Round30 secondary
  duplicate/claim-count wording without modifying Round-30 history; Round31
  notes/STATUS/theorem map/claims consistent.

## Scoped open items
- General k≥3 closed-form guard condition (exact solver criterion is the
  general decision procedure; pairwise projections do not suffice).
- Unconditional inherent complexity lower bounds beyond exact search-space
  bounds/tight candidate construction and parameter-regime NEXP membership classification (no FPT claim).
- Cutoff 2^R tightness/asymptotics; no efficiency/asymptotic claim.
- Full algorithmic completeness theorem in Lean beyond checked components: Lean
  covers canonical view-set exact support, Pareto dominance/m_i=1, product
  realization (`gc_product_realization`) and DFS leaf bound (`dfs_leaf_bound`);
  the exact Python verifier/lab covers algorithms, while binomial/BFS
  accounting and full solver correctness remain prose plus exact finite
  arithmetic certificates.


## Post-worker complexity correction

An independent complexity worker audit corrected the Round-31 search bounds: initial-state-distinguished option counts use q_i*binom(C_i+n_i-2,n_i-1) (multiset) and q_i*binom(C_i-1,n_i-1) (distinct), target DFS branches by n_i (not C_i) with depth D=sum n_i d_i and leaves prod n_i^{n_i d_i}, and fixed-parameter wording was removed in favor of explicit parameter regimes because input length includes R,k,A. The corrected bounds are implemented in core/verifier and claims R31REF-03/04; 2^R stays the only proved cutoff and all computed frontier rows have max coordinate R.
