# Coordinator working notes — Round 15 (endogenous homeostatic regulation / first thermostat)

Goal id `mxz7xg16-lt6i14`. Tasks (10): homeostasis-formalism, rule54-thermostat-discovery,
regulatory-mechanisms, minimal-structural-conditions, panel-homeostasis,
sustained-homeostasis-horizon, lean-homeostasis, source-audit,
adversarial-replication, synthesis-verification.

## Setup and conventions
Scaffolding at `9ef9fb7`: `ROUND15_BRIEF.md`, `LANE_BOARD_ROUND15.md`, claim
prefixes (`R15FORM-`, `R15THERM-`, `R15PANEL-`, `R15MIN-`, `R15BENCH-`,
`R15COMP-`, `R15MECH-`, `R15SUST-`, `R15CYB-`, `R15SOURCE-`, `R15LEAN-`,
`R15ADV-`, `R15SPECADV-`), `verify_round15` in `tools/verify_manifests.py`,
Round-15 waves in `tools/reproduce.sh --full`.

## Stage execution
- Stage A (7 concurrent): homeostasis-formalism, rule54-thermostat, panel-homeostasis,
  minimal-conditions, bench, source-audit, competitive-thermostat. Merged at
  `aa13fc6`/`356bfbd`/`e622449`/`888bf28`/`f258437`/`cdaa75e`/`e5bb7b5`;
  integration commit `aa9e211`; 90 tests passed; 50 Round-15 hashes; claims 2,970 (118 R15).
- Stage B (4 concurrent): regulatory-mechanisms, sustained-homeostasis,
  cybernetic-requisite, lean-homeostasis. Merged at `48d9a1b`/`d0fa733`/
  `995e4e5`/`7a4ecc2`; integration commit `36087fb`; Lake `Round15` target
  added (57 jobs); 139 Round-15 tests passed; round15_hashes=75; claims 3,031 (179 R15).
- Stage C (2 concurrent): homeostasis-adv, spec-adv (workflow `3fed09f5`).

## Synthesis highlights
- Positive exact witness: declared non-ECA 4-state radius-3 thermostat construct
  (rule table 16,384 SHA `3b78b8f7...`): state-conditioned refusal vs repair,
  interior/boundary restoration, overgrowth max S-run 3/shedding, fluctuation
  T=240/T=200, sustained P=50 N=24 T=100000/T_verify=2500 full 100,001/100,001
  rows 0 mismatches, 0 predictor lattice steps, 66,001 event lookups; minimality
  sensor 2/actions 2/memory 1; 5,050 requisite tables, 25,185 good-regulator partitions.
- Honest negatives: Rule-54 A_n/M/P family unconditional uptake 1,040/1,040 &
  1,122/1,122, overgrowth A4->A32/33/excess escapes, partial phase-dependent
  restoration 108/308 interior, bounded Rule-54 thermostat refuted; 15-rule panel
  0 endogenous; literal "first thermostat in universe" priority refuted (source
  audit 66 entries/30 claims; every ingredient prior; partially novel at most).
- Final docs: report_round15.md, GOAL_SPEC G10, ASSUMPTIONS/COUNTEREXAMPLES/
  REFINEMENT R24-R25, STATUS, README, this file; final quick verification and
  push recorded after Stage-C merge.


## Stage-C integration and final synthesis

- `round15_homeostasis-adv` merged at `1161ca7` (commit `e59340c`): 1,798 field checks, 1,798 matches, 0 mismatches; 12 target artifacts (10 replicated, 2 replicated_with_qualification: cybernetic, regulatory_mechanisms; 0 refuted, 0 underdetermined); AST audit 0 target imports; claims audit 179 rows; discrepancies D1-D4; 10 tests. Integration repaired D2/D4 (B1 statuses, A4 wording) and refreshed adv results/claims/notes/tests.
- `round15_spec_adv` merged at `45e291c` (commit `3173bdc`): post-repair 373 schema checks 0 failed/0 contract violations; 9/9 manifests consistent; 142 convention anchors 0 failed; 17-row convention table 7/9/1; 20 conflict witnesses 8 consistent/9 scope/3 needs/0 conflict; 15 axiom checks 0 failed; 79 rederivation checks 0 failed; 30 ledger entries 24 consistent/11 scope/3 needs/0 conflict; 125 prohibited phrases all disclaimer/0 unresolved; 144 proved claims 0 unqualified universal/asymptotic; 8 hygiene deviations; 10 tests. Repairs: B1 claims statuses normalized (7 proved/1 independently reproduced), B1 notes ANF typo, A5 bench convention typo + results regenerated, A4 claim 17 wording, B3 prior provenance refreshed, spec-adv pycache exclusion & post-repair core/claims/notes/tests.
- Remaining qualifications: odd-order Rule-54 cycle representative (domain-seed vs Round-14 M-uptake; order 3 phase 0 safe anchors 14+14 vs 15+15; order 5 phase 2 component [4] restored true vs false; 108/308 vs 107/308), A1 Rule-170 p=2 shift label, A1/B3 predicate-name algebras, panel taxonomy/background policy differences, positive endogenous witnesses all non-ECA, no Rule-54 thermostat positive claim. Representative convention now stated in report §7.
- Final verification: `bash tools/reproduce.sh --quick` — **2,361 passed across 195 test files**, Lake build **57 jobs**, manifests **89 Round-15 hashes** across 11 manifests + all prior; `claims.tsv` **3,065** claims (213 Round-15: 169 proved, 21 independently reproduced, 13 conjectural, 10 refuted), 13 Round-15 ledgers; report_round15.md, GOAL_SPEC G10, ASSUMPTIONS, COUNTEREXAMPLES, REFINEMENT R24-R25, STATUS, README, this file updated; committed and pushed origin/main, git clean.
