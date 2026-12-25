# Round-26 report — inverse theory, rigidity and vacuity correction

Starting baseline: clean approved Round-25 commit `d025a7b`; all Rounds 1–25
artifacts and root `claims.tsv` preserved byte-identically (only disclosed
`tools/run_tests_parallel.py` discovery changed).

Delivered four Round-26 lanes:
- `round26_reconcile`: baseline preservation, Cadence snapshot, historical
  `PhasedCausalEncoder` impossible-structure audit, retraction and inhabited
  ReachableSliceEncoder replacement.
- `round26_lab`: exact transition-matrix/rigidity checks (`A^D=J`), cumulative
  input operational recoding counterexample, projective prefix collision law,
  exhaustive N=2,3,4 binary `A^2=J` enumeration, resource counterexample
  `M_2(1,2)=5>(3)√2`, causal interval transfer/geometry profiles, inverse
  reconstruction hierarchy and Lean nonvacuity audit.
- `round26_sources`: 29 hashed/quoted primary records (26 inherited + central
  groupoid paper/preprint and Markov mixing paper) and 8-row conservative
  novelty matrix with prior-art caveats.
- `round26_adversarial_audit`: independent recomputations, manifests,
  baseline/historical preservation, requirement matrix R26REQ-01..10 and
  discrepancy ledger D-R26-01..05.

Lean Round-26 modules: `CausalTimeVaryingRemediation` (impossibility,
ReachableSliceEncoder, inhabited/saturated examples, genuine memory lower
bound), `CausalRigidity` (all-state history-state bijection, pathCard,
transitionMatrix `A^D=J` and row sum), `CausalRecoding` (cumulative-input
nonconjugacy counterexample).  Historical Round-25 file remains untouched and
is explicitly classified as a recorded vacuous counterexample.

Manuscripts: `manuscript_round26_rigidity.md`,
`manuscript_round26_inverse.md`.  Nonvacuity audit:
`notes/round26_nonvacuity_audit.md`.  All claims carry explicit scoped statuses;
open nonlinear/asymptotic/geometry directions are recorded as research rather
than overclaimed.

## Verification snapshot

`REPRO_JOBS=16 bash tools/reproduce.sh --quick` passes with zero failures
(4,800 pytest tests across 426 files, including round26_tests contract rebuilds,
assertions, nonvacuity tests and deep-check assertions); Round-24/25 historical checkers/manifests pass; Round-26
`check_round26_all` PASS (four lanes, 33 manifest hashes, 35 lane rows (+4 metadata rows = 39-claim union)),
`verify_round26_manifests` PASS, and `check_round26_lean` PASS (4 modules,
36 public declarations, 12 statement-token correspondences, allowed axioms
only, historical Round-25 file byte-preserved and nonvacuity markers checked).
Root `claims.tsv` is byte-identical to d025a7b (5,655 rows); tree clean and
`HEAD == origin/main`.  An initial fresh reviewer audit is preserved in `notes/independent_round26_audit_v1.md`; the post-remediation independent audit records (including fresh review of 2611bed) are in `notes/independent_round26_audit.md`, with earlier 5d1ce62 audit preserved as `notes/independent_round26_audit_v1.md`.
