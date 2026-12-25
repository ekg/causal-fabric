# Round-26 coordination notes

Starting baseline: clean approved Round-25 commit `d025a7b`; root `claims.tsv`
and all Rounds 1–25 artifacts preserved byte-identically (only the disclosed
test-runner discovery file differs). Round-26 material is additive:
`proofs/lean_mathlib/NecessaryOrganizationMathlib/Round26/`,
`experiments/round26_*`, `round26_tests/`, `round26_metadata/`, manuscripts,
report and `claims_round26.tsv`.

Key outcomes:
- Historical `PhasedCausalEncoder` proved uninhabited for nonempty source;
  retracted/reclassified without rewriting Round 25; replaced by inhabited
  `ReachableSliceEncoder` with finite phase slices, concrete saturated examples
  and `reachableSlice_memory_lower_bound`.
- Lean rigidity: all-state length-D history bijection, exact path counts,
  `transitionMatrix_pow_eq_one` (`A^D = J`, all entries 1), row sums `q^2`.
- Cumulative-input recoding counterexample operational decoder/memory verified
  on binary D=1,2; nonconjugacy to the shift register proved in Lean.
- Exact prefix law `K_r=q^(D+1-r)` for projective grids; exhaustive N=4 binary
  `A^2=J` enumeration (12 labeled, one orbit) with central-groupoid prior art;
  resource counterexample `M_2(1,2)=5 > (3)√2`; causal-interval transfer and
  geometry-profile lab; inverse reconstruction hierarchy.
- Independent freshest audit is recorded in `notes/independent_round26_audit.md`
  after the final clean commit; all current checks and quick verification pass.

Final Round-26 verification snapshot: quick suite 4,796 tests/425 files; Round-26 checkers PASS (29 hashes, 30 claims, 3 Lean modules/34 declarations/10 statement correspondences); root claims preserved from d025a7b; fresh independent reviewer audit recorded in notes/independent_round26_audit.md (initial 5d1ce62 audit preserved as v1).

Round-26 deeper remediation: affected claims/manuscript/theorem-map classification ledger, standing nonvacuity audit across all Lean modules with negative tests, exact-hypothesis prefix double-counting Lean theorem plus OA/nested-design analysis, central-groupoid/line-digraph transition structure, near-optimal/nonlinear search, actual-Cadence two-node causal DAG interval/transfer audit, full recoding hierarchy, machine library, and substantially expanded manuscripts were added. Final counts: 33 manifest hashes, 39-claim union, 4 Lean modules/36 declarations/12 statement correspondences, 4,800 quick tests/426 files.

Causal-cut erratum: corrected the order-ideal predicate in the actual Cadence network lab; exact counts are 19 downsets and 19 realizable boundary states (not interim 256/25). Manuscript, claims, tests, audit notes and results updated; secondary scope notes added for rectangular/amalgamation, distributed saturation/inverse and stability.
