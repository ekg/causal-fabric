# Round 30 Report: Exact Joint Support-Cover Synthesis

Baseline: clean approved Round-29 commit
`71970a56bcbf562932b95a81a8696ef1a38ad443`.

## Delivered

- **Theory** (`manuscript_round26_round30_joint_cover.md`): exact support-family
  characterization with reachable-state profile convention, local obligations
  (output consistency, initial closure, I-closure, private readiness,
  Step-target containment), jointly reachable functional refinement closure and
  exact guard/refusal correlation. Reachable joint configurations are kept
  separate from Cartesian marginal combinations; support families are separate
  from canonical-block partitions. Canonical-guard normal form and congruent
  duplicate elimination without changing other budgets is proved by canonical
  view-set replacement (Theorem 4); same-budget congruent quotient also proved.
- **Exact core** (`experiments/round26_round30/core.py`): bitmask residual
  context validated for disabled-action stuttering and finite availability
  shapes; candidate supports, local options, marginal/joint feasibility with
  `distinct_only` multiplicity flag, unrestricted Pareto search within the
  Round-29 `2^R` cutoff, cover certificate, parametric chain and adversarial
  specs including a pure guard/refusal gap example.
- **Independent verifier** (`experiments/round26_round30/verifier.py`): rebuilds
  residual quotient, validates well-formedness (stutter, participant sets,
  profile arity/positivity, owner=min(participant)), reconstructs candidates,
  initial closures, local options, transition/guard obligations and joint
  constraints from the original `Spec`; replays witnesses by product BFS/support
  reconstruction; independently checks all cover-certificate fields and
  digests; verifies frontier down-set minimality and cutoff/layer completeness.
- **Lab + runner** (`lab.py`, `run_all.py`, `data/results.json`): seven checks
  (`support_characterization`, `unrestricted_frontier`, `six_event_optimum`,
  `round28_crosscheck`, `certificate_verifier`, `parametric_chain`,
  `duplicate_support_scope`), **7/7 passed**; 18 tampered certificate categories
  rejected.
- **Duplicate-support bounded search** (`duplicate_search.py`): exhaustive
  quotient-dedup `k=2,A=2`, raw `R=2`, all participant patterns and all 16
  binary output patterns: 6,012 unique quotient specs (5,904 R=2, 108 R=1),
  63,296 profiles checked, 144 specs with duplicate local options, zero
  multiset-only profiles/counterexamples/layout caps; calibration multiset and
  distinct Pareto frontiers equal. Scoped finite evidence only.
- **Six-event reproduction**: reconstructed `R=12`, 26 candidate supports per
  component, exhaustive local family cover through size 6 (0 valid through
  size 5, 5 valid at size 6; 230,230 size-6 families checked per component),
  persisted 6x6 witness replayed with 12 reachable configurations => exact
  Pareto `[6,6]`, bits `[3,3]`, matching Round-29; it improves the previously
  exhibited Round-28 `[7,7]` witness without asserting Round-28 exhaustiveness.
- **Unrestricted Pareto frontiers** (exact, independently replayed and
  completeness-checked): chain `k=2,L=2` `[(1,2),(2,1)]`; `k=2,L=3`
  `[(1,3),(3,1)]`; `k=3,L=2` `[(1,1,2),(1,2,1),(2,1,1)]`; `k=3,L=3`
  `[(1,1,3),(1,3,1),(3,1,1)]`; seed51 `[(2,3),(3,1)]`; seed8 `[(2,1)]`.
- **Counterexample determination**: marginal support conditions alone are not
  sufficient; independent component minima are not simultaneously attainable
  in general; shared chain has marginal minimum 1 in every component while its
  exact Pareto frontier is the `k` incomparable unit profiles with `L` in one
  coordinate (proved for all `k>=2,L>=2`, checked on `k,L in {2,3}`). A pure
  guard/refusal gap `R=3,A=1` has marginal `(2,2)` feasible locally but joint
  frontier `[(2,3),(3,2)]`.
- **Round-28 cross-check**: exact support solver agrees with independent
  Round-28 exhaustive local-table bounded synthesis on chains, seed8, C3
  shared/private collective refusal, `k=3` shared-action, and six distinct
  generated held-out specs (seed stream 3001): zero mismatches. Round-28 is
  dead-state-permissive; declared grids are convention-insensitive, and
  broader differences are only dead-state artifacts.
- **Round-29 additive errata**: `notes/round26_round30_round29_errata.md`
  records stale partition-only prose in Round-29 core/source metadata and
  superseding 26-subset cover result; no Round-29 historical file changed.
- **Lean** (`proofs/lean_mathlib/round26_metadata/Round30/CausalJointCover.lean`):
  31 theorem/lemma declarations, arbitrary finite `k`, exact supports, output
  consistency, refusal equivalence, participant transition containment,
  nonparticipant closure, run refinement/trace realization, nonvacuous chain
  collective refusal. Direct `lake env lean` compile rc=0, no forbidden tokens,
  standard axioms only; theorem map 31/31.
- **Sources/novelty**: 13 records with inherited verified ledger plus
  Baudru–Morin 2005, Bruschi–Pighizzini–Sabadini STACS 88 1988 (metadata
  year/venue corrected; full-text caveat), Baudru 2011, conservative 6-row
  novelty matrix.
- **Claims**: `experiments/round26_round30/claims.tsv` `R30JNT-01..11` and
  union copy.

## Scoped open items

- Duplicate elimination is proved without changing other component budgets
  (Theorem 4; replacement component bounded by 2^R); same-budget congruent
  quotient proved. All-budget-simultaneous state reduction is not claimed.
- Asymptotic/polynomial complexity and overlapping-set Pareto structure beyond
  declared finite cases; full algorithmic completeness theorem not formalized
  in Lean (Lean covers load-bearing support/refusal/closure/realization
  implications and concrete instance).
- External human specialist review and classical asynchronous-automata
  undecidability boundaries remain outside this bounded lane.
