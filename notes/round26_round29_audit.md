# Round 29 Independent Verification Record

This note records the supervisor's independently re-run deterministic gates and cross-checks for the Round-29 availability criterion and certificates. Independent shell-enabled worker audit completed with PASS and P2 findings; P2 fixes are incorporated: cover lower bound replaces matrix-partition assumption for exact six-event certification, generated/shared collective-refusal cross-checks added, 8-state component has 8 reachable states keeping other table unchanged, parametric k=3 data read from committed Round-28, Lean rewritten with successful-history viewSet construction and ViewCriterion realization plus nonvacuous shared-action C3 collective refusal, status updated.

- `python3 -m experiments.round26_round29.run_all`: 8/8 passing, deterministic results.
- Six-event canonical characterization: R=12, 7+7 local compatible sets, cutoff 4096, 12 reachable tuple states, 16 successful edges; witness verified by product BFS + refinement criterion.
- Exact six-event Pareto: all 877 partitions per component checked; locally valid only sizes 6/7; feasible profiles [[6,6],[6,7],[7,6],[7,7]], Pareto [6,6], bits [3,3]; witness verified.
- Criterion cross-check against independent Round-28 exhaustive bounded enumeration: E5 availability-lift (2,2), E4 infeasible, private two-flip (2,2); exact agreement.
- Coarser protocol: E4 availability fails disabled-not-stutter; outputs-only collapses to 1 residual/profile (1,1).
- Replacement: 8-state oversized component replaced by 2 canonical states, other component unchanged at 2; both realize.
- Lean Round-29 module directly compiles (7 declarations), theorem map 7/7, no forbidden tokens, standard axioms only; successful-history viewSet construction and shared-action C3 collective-refusal instance nonvacuous.
- Round-26/27/28 checkers pass; root historical claims.tsv byte-identical to baseline 29b4bd0; preservation prefixes enforced; final quick gate and clean push run before completion.


## Independent worker audit and subsequent remediation

An independent shell-enabled worker audited candidate `706f99c` before this remediation and returned PASS on numerical results but raised P0/P1/P2 objections: tautological Compatible-field Lean declarations; missing generated/held-out and local-vs-collective shared-action cross-checks; special-only six-event Pareto search with uninspectable 1040-partition claim; weak replacement/nominal 8-state/unreachable states; thin proof/manuscript and status/audit inconsistencies. All objections were addressed in the current revision (commit `fa57276`):
- Lean rewritten around successful commitment histories/projections, finite viewSet subsets of residuals, canonical netRun/netObs, and `viewCriterion_realizes` from ViewCriterion (stutter, output consistency, ready equivalence, part/nonpart/disabled view updates), plus shared-action C3 local-ready vs collective-refusal proof (7 declarations, standard axioms, direct compile).
- General `local_cover_lower_bound` committed with 26 candidate subsets/component and exhaustive family counts through size 6 (83681 families up to size5 zero valid; 5 valid size6; digests), proving six-event lower bound >=6 without matrix-merger assumption; persisted 6x6 witness verified.
- `generated_availability_crosscheck` committed: fixed 3-residual shared-action local-vs-collective refusal case plus six generated nontrivial availability networks (seed 2901) cross-checked against independent Round-28 bounded exhaustive synthesis.
- Replacement check now uses genuinely 8-reachable-state oversized component (8-cycle parity+pad) and keeps other component LocalChoice bit-for-bit unchanged; reduction 8->2.
- Parametric check reads committed Round-28 k=2 and k=3 mask111 values plus C2; no hardcoded ok.
- Report/manuscript/status expanded; final quick gate and clean pushed tree recorded below.


## Final-revision independent audit worker

A fresh shell-enabled independent worker audited final candidate commit
`fdff421572d23276c2b3579fbf876f6c144df662` read-only and returned PASS with no
P0/P1 blockers; output is committed verbatim as
`notes/round26_round29_final_audit_worker.md`. It independently reproduced
26-candidate/cover counts, 6x6 witness, k=4 witness, replacement 8->2 with
other LocalChoice unchanged, all generated/shared/k3 controls, executable
general Pareto R=1 calibration, Lean 7/7 statement/axiom checks, source
hashes and preservation. Its four P2s were addressed: stale union-of-blocks
notes removed, C3 `VS` witness scope clarified, certificate_data extended
with spec transition masks/nxt/outputs/parts and standalone verifier
re-derives the 26 candidates before family enumeration, and final worker
artifact committed separately from archived candidate-706f99c output.
