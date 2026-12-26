# Round 31 Independent Worker Coverage

Read-only independent workers on `lunaroute/deepseek-4.1-flash` (scratch under
`/tmp`; no repo edits) covered:

- **Guard criterion**: exhaustive R=3,A=2 all-output quotient study
  (436,932 specs; 130,292 marginal-tested; mismatch 0), R=4,A=1 (3,552 specs;
  1,440 marginal; GC=joint 1,244; 0 mismatches), R=5,A=1 (17,268 specs; 6,388
  marginal-tested; 0 mismatches), plus random network/spec checks; all report
  official exhaustive GC = joint feasibility and support product construction.
- **Boundary**: explored and verified strict/congruent examples and a worker-side Round28/Round30 divergence sweep; the committed claims use only the committed minimal witness and dominance proof, not uncommitted sweep counts.
- **Lean**: designed and compiled `CausalCanonicalViewSupport.lean` (48
  theorem/lemma declarations, standard axioms only, nonvacuous C3 instance).
- **Sources**: DOIs/metadata for asynchronous synthesis and bicriterion/Pareto
  complexity prior art, with metadata-level caveats.
- **Complexity**: exact candidate/layout/profile/target bounds, tight
  all-candidate R3/R4 constructions, parameterized classification and measured
  pruning/cutoff ratios. Two long exploratory workers were interrupted after
  delivering bounded negative results; their partial results are not used as
  proofs.
