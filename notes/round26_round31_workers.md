# Round 31 Independent Worker Coverage

Read-only independent workers on `lunaroute/deepseek-4.1-flash` (scratch under
`/tmp`; no repo edits) covered:

- **Guard criterion**: exhaustive R=3,A=2 all-output quotient study
  (436,932 specs; 130,292 marginal-tested; mismatch 0), R=4,A=1 (3,552 specs;
  1,440 marginal; GC=joint 1,244; 0 mismatches), R=5,A=1 (17,268 specs; 6,388
  marginal-tested; 0 mismatches), plus random network/spec checks; all report
  official exhaustive GC = joint feasibility and support product construction.
- **Boundary**: found and verified strict-boundary R=3,k=2,A=1 duplicate
  instance, congruent quotient instance, view-increases/congruent-reduces
  instance, and exhaustive Round28/Round30 divergence sweep: 6,852
  quotient-unique specs, 912 divergences, all dead-state padding, 0
  state/bit frontier mismatches; all 912 witnesses reconstructed and checked.
- **Lean**: designed and compiled `Round31CanonicalViewSupport.lean` (46
  theorem/lemma declarations, standard axioms only, nonvacuous C3 instance).
- **Sources**: DOIs/metadata for asynchronous synthesis and bicriterion/Pareto
  complexity prior art, with metadata-level caveats.
- **Complexity**: exact candidate/layout/profile/target bounds, tight
  all-candidate R3/R4 constructions, parameterized classification and measured
  pruning/cutoff ratios. Two long exploratory workers were interrupted after
  delivering bounded negative results; their partial results are not used as
  proofs.
