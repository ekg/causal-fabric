# Stage-10 Rework After Independent Completion Auditor Rejection

Auditor rejected completion for two concrete gaps; both are addressed substantively in a follow-up additive commit (preserving c841cdc history):

1. **Universal S0 certification characterization was prose-only composition.** `Stage10CrashSurvivors.lean` now directly proves:
   - `requiredSigMsg`/`essentialMessages U roster reportFinal S R`: finite essential messages are exactly roster closure reports `closure p (reportFinal p)` plus true maximal records `record o past` with `o ∈ maximalElements S R` and exact relation `∀x∈S, x∈past ↔ R x o` in U.
   - `S0Evidence_reachableEvidence_iff_essential`: concrete S0Evidence for reachable evidence iff every essential message is held by a survivor-reachable holder (uses exact past subset/uniqueness, roster report and maximal-record bridge).
   - `crash_universal_S0_certification_characterization`: quantifies **every prefix run** `pre` with `pre 0 = s0` and `Step G` transitions, **every crash timing T** including 0, **every weak-fair suffix** on `deleteGraph G f` starting at `cutState (pre T) f`, and **every survivor v ≠ f**; proves universal eventual S0Evidence iff initial source-SCC coverage `ActiveSourceCoverage G f (cutState s0 f) Essential`.
   - `no_crash_universal_S0_certification_characterization`: quantifies every weak-fair no-crash run and all observers; iff `SourceSCCCondition G s0 Essential`.
   All compile rc=0 with standard axioms only and no placeholders; `#print axioms` included for each new theorem. Source-SCC monotonicity theorems remain as supporting lemmas.

2. **Stabilization mismatches were literal zeros, not computed evidence.** `core.py` now computes `_fair_closure_mask` via an explicit atomic fair-continuation simulation (repeated edge-scan transfers to fixpoint) for every graph/induced deletion/cut state. In every time-zero deletion case and every pre-crash BFS state × crash case, certification uses the simulated stabilized holdings and `stabilization_mismatches` counts any discrepancy against independently computed reachability closure (`local_reach` in core; `_floyd` in verifier). `verifier.py` independently implements `_sim_closure` plus `_floyd_closure` and compares every case, with tamper case `summary_stabilization` (suite now 33/33). Published summary proves `stabilization_mismatches=0` and `precrash_stabilization_mismatches=0` by computation, not literal assignment.

Supporting claims/report/ASSUMPTIONS/manuscript/checker/tests and theorem_map inventory updated accordingly (all ten Lean declarations listed). Final verification reruns Stage-10 checker (including prior stages), Stage-10 contract pytest, and Lean compile/axioms.
