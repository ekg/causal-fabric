# Round 29 Independent Verification Record

This note records the supervisor's independently re-run deterministic gates and cross-checks for the Round-29 availability criterion and certificates. Independent shell-enabled worker audit completed with PASS and P2 findings; P2 fixes are incorporated: cover lower bound replaces matrix-partition assumption for exact six-event certification, generated/shared collective-refusal cross-checks added, 8-state component has 8 reachable states keeping other table unchanged, parametric k=3 data read from committed Round-28, Lean rewritten with successful-history viewSet construction and ViewCriterion realization plus nonvacuous shared-action C3 collective refusal, status updated.

- `python3 -m experiments.round26_round29.run_all`: 6/6 passing, deterministic results.
- Six-event canonical characterization: R=12, 7+7 local compatible sets, cutoff 4096, 12 reachable tuple states, 16 successful edges; witness verified by product BFS + refinement criterion.
- Exact six-event Pareto: all 877 partitions per component checked; locally valid only sizes 6/7; feasible profiles [[6,6],[6,7],[7,6],[7,7]], Pareto [6,6], bits [3,3]; witness verified.
- Criterion cross-check against independent Round-28 exhaustive bounded enumeration: E5 availability-lift (2,2), E4 infeasible, private two-flip (2,2); exact agreement.
- Coarser protocol: E4 availability fails disabled-not-stutter; outputs-only collapses to 1 residual/profile (1,1).
- Replacement: 8-state oversized component replaced by 2 canonical states, other component unchanged at 2; both realize.
- Lean Round-29 module directly compiles (8 declarations), theorem map 8/8, no forbidden tokens, standard axioms only; E5 shared-action instance nonvacuous.
- Round-26/27/28 checkers pass; root historical claims.tsv byte-identical to baseline 29b4bd0; preservation prefixes enforced; final quick gate and clean push run before completion.


## Independent worker audit (completed before final commit)

A fresh read-only worker with shell access independently verified all gates
(Round29 6/6, checker PASS, preserved Round26/27/28 gates PASS, pytest 2
passed, Lean compile and 8 declarations standard axioms only) and independently
reconstructed six-event canonical 7+7 sets, 12 reachable tuple states, 16
successful edges, all 877 canonical-block partitions/component, feasible
profiles `[[6,6],[6,7],[7,6],[7,7]]`, min `[6,6]`. It additionally searched all
1040 base-class-refining residual partitions and all 26 closed
output/private-readiness-consistent subsets, confirming no <=5-state family for
either component; independently simulated persisted 6x6 witness with 0
observation mismatches and 12 reachable configs. It reproduced E4 coarser
collapse, E5/E4/two-flip crosscheck, replacement behavior (noting the oversized
8-state component has 4 reachable states, effectively 4->2), source hashes and
root-claims preservation. No P0/P1 blockers. P2 wording on the canonical-block
reduction was corrected in claims/manuscript/report to cite the stronger
independent searches and avoid a general union-of-blocks overclaim; parametric
check now reads committed Round-28 results rather than hardcoding `ok`; final
commit/quick gate closes process wording. Remaining dead-code/nominal-8-state
observations are non-semantic (nominal state set has 4 reachable states; witness
verification and cutoff still valid).
