# Necessary Spacetime — Inaugural Rolling Research Roster

Status: stage 1 inaugural cycle delivered; persistent rolling queue for stage 2+. All paths additive relative to `NECESSARY_SPACETIME_PROGRAM.md` and baseline `fd78f10`.

## Governance
- Central question and commitments: `NECESSARY_SPACETIME_PROGRAM.md`
- Living synthesis: `manuscript_necessary_spacetime.md`
- Dialectician: `openai-codex/gpt-6.3-astra` (thinking max)
- Default worker/auditor: `lunaroute/deepseek-4.1-flash` (thinking max)
- Mixed research models: `lunaroute/deepseek-4.1-flash:max`, `lunaroute/ergo:max`, `lunaroute/glm-5.3:max`
- Rolling rule: completed lanes spawn follow-up/rebuttal/synthesis workers; at least one independent model checks every load-bearing claim; failed/paused lanes preserved with explicit status (never silent deletion).
- Independent audit status: GLM-5.3 adversarial review completed and P1 fixes applied (`audit/adversarial_review_glm.md`, `audit/audit_status.md`); parallel DeepSeek reviewer paused before report and queued (not counted).
- Execution discipline: exact arithmetic for central finite claims; web_search/primary sources for prior art; Lean proofs with no forbidden placeholders/axioms and nonvacuity checks; additive history preservation.

## Wave 1 — completed lanes

| Lane | Model | Deliverable | Status |
|---|---|---|---|
| Unexpected foundations | glm-5.3:max | `approaches/unexpected_foundations.md` | completed (6 unconventional approaches, experiments, hidden-clock audit) |
| Emergent geometry | glm-5.3:max | `approaches/emergent_geometry.md` | completed |
| Inverse realization | deepseek-4.1-flash:max | `approaches/inverse_realization.md` | completed |
| Tensor/algebra/combinatorics | glm-5.3:max | `approaches/tensor_algebra.md` | completed |
| CA computational universes | deepseek-4.1-flash:max | `approaches/ca_universes.md` | completed |
| Observers & interpretation | ergo:max | `approaches/observers_interpretation.md` | completed |
| Prior art: automata/residuals | deepseek-4.1-flash:max | `prior_art/automata_residuals.md` | completed (338 lines, citations) |
| Prior art: causal/contextuality | glm-5.3:max | `prior_art/causal_inference_contextuality.md` | completed |
| Prior art: tensor/geometry/CA | deepseek-4.1-flash:max | `prior_art/tensor_geometry_ca.md` | completed |
| Exact causal-observation lab | deepseek-4.1-flash:max | `experiments/nstc_inaugural/exact_lab/` | completed: 3018 language classes, 13 witnesses, 23/23 tests, verifier ok |
| Lean foundational formalization | deepseek-4.1-flash:max | `proofs/lean_mathlib/NecessarySpacetime/{Inaugural.lean,README.md}` | completed: direct compile rc=0, standard axioms only, nonvacuous witnesses |
| Foundational critique | glm-5.3:max | `critique/foundational_critique.md` | completed (hidden assumptions/scope/novelty risks) |

## Wave 1b — fresh perspective lanes

| Lane | Model | Deliverable | Status |
|---|---|---|---|
| Category/topos/operator | glm-5.3:max | `approaches_fresh/category_topos_operator.md` | completed |
| Information geometry/thermo | deepseek-4.1-flash:max | `approaches_fresh/information_geometry_thermo.md` | completed |
| Process/epistemic/operational | deepseek-4.1-flash:max | `approaches_fresh/process_epistemic_operational.md` | completed |
| Relational/operational physics | glm-5.3:max | `approaches_fresh/relational_operational_physics.md` | completed |
| Adversarial counterexample hunter | deepseek-4.1-flash:max | `approaches_fresh/counterexample_hunter.md` | completed (10 finite counterexamples) |

## Interrupted/paused lanes — retained partial artifacts, not run/not part of stage-1 evidence, queued for wave 2

| Lane | Partial path | Paused reason / next action |
|---|---|---|
| Information & organization memo | `notes/nstc_inaugural/stage2/approaches/information_organization.md` | **completed stage 2; closed** |
| Order/topology/geometry fresh memo | `notes/nstc_inaugural/stage2/approaches/intrinsic_geometry_locality.md` (scoped synthesis) | **explicitly retired for stage 2; no complete survey claimed** |
| Combinatorial embedding/dimension fresh memo | none | **explicitly retired for stage 2; not stage-2 evidence** |
| Distributed protocols/no-clocks fresh memo | `notes/nstc_inaugural/stage2/approaches/distributed_private_action.md` + executable local protocol in stage2 core | **completed stage 2; closed** |
| Prior art: distributed synthesis/partial order | `notes/nstc_inaugural/stage2/prior_art/distributed_synthesis_partial_order.md` | **completed stage 2; closed** |
| Novelty/inherited-claims audit | `notes/nstc_inaugural/stage2/audit/novelty_inherited_assumptions.md` (independent GLM-5.3 full audit, 265 lines) | **completed stage 2; closed** |
| CA universe reconstruction lab | `experiments/nstc_inaugural/ca_universe_lab/` scaffold only | **explicitly retired for stage 2; non-evidence (failing pilot; no data/results/report)** |
| Observability blinded lab | `experiments/nstc_inaugural/observability_lab/` scaffold only | **explicitly retired for stage 2; non-evidence (incomplete checker; replaced by stage2 exact observer lab)** |
| Observer clock/horizon lab | `experiments/nstc_inaugural/observer_clock_lab/core.py` only | **explicitly retired for stage 2; non-evidence (no data/tests/report)** |

## Wave 2 queue — closed/retired for stage 2 (see `stage2/audit/stage2_closeout_decisions.md`; historical priorities superseded)

All historical wave-2 items are explicitly closed or retired for stage 2: partial labs `observability_lab`, `ca_universe_lab`, `observer_clock_lab` are retired non-evidence; missing conceptual/prior-art lanes are completed (information/organization, distributed protocols/private action, distributed prior art, independent novelty audit) or scoped in delivered stage-2 notes; independent adversarial reviews are completed in `stage2/audit/`; exact observer lab, verifier, checker, tests and Lean are completed. No wave-2 item remains an open stage-2 deliverable.


## Stage-3 future opportunities (not unmet stage-2 lanes)

1. Extend local observer experiment to multi-hop/asynchronous embedded processes and private/proper-subset actions with explicit message/identity/sync/init budgets.
2. Independent intrinsic-geometry survey and exact locality/dimension experiments; broader distributed prior-art review.
3. Generalize threshold beyond n<=3 and one-hop/cap-per-event; observer hierarchies and minimal added observations; operational mapping from event posets to asynchronous process networks.
4. Reconcile living root assumption ledger with inherited round scopes and rerun stage-3 audits.

## Stage 3 — embedded asynchronous observers (active/completed lane record)

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Executable embedded observer lab | stage-3 synthesis | `experiments/nstc_inaugural/stage2/stage3/{core.py,verifier.py,run_all.py,data/results.json,check_stage3.py,test_stage3_contract.py}` | completed: 19 executions, 1,653 schedules, max 6 visible; repair matches reference all |
| Stage-3 Lean operational theorem | stage-3 formalization | `experiments/nstc_inaugural/stage2/stage3/Stage3DistributedObservers.lean` | completed: direct compile rc0 standard axioms; anonymous obstruction axiom-free |
| Distributed-causality prior art | stage-3 synthesis + independent Ergo audit | `notes/nstc_inaugural/stage2/stage3/prior_art/{distributed_causality.md,source_validation.json,prior_art_audit_ergo.md}` | completed source-checked memo with independent Ergo bibliographic audit PASS |
| Theory challenge/refutation | stage-3 synthesis + independent GLM-5.3 challenge | `notes/nstc_inaugural/stage2/stage3/approaches/{embedded_monitor_challenge.md,embedded_monitor_challenge_glm.md}` | completed GLM independent reimplementation confirms no refutation; stale wording fixed |
| Independent adversarial audit | DeepSeek reviewer + rework note | `notes/nstc_inaugural/stage2/stage3/audit/{adversarial_review_stage3.md,rework_after_auditor_rejection.md}` | APPROVE; auditor-rejection rework addressed derived Lean, mixed-model memos, verifier 27/27 |

Stage-3 lane is nested under the stage-2 allowed prefix to keep both earlier checkers passing without modifying approved artifacts. Stage-2 errata recorded additively in Stage-3 manuscript section 6 and `notes/nstc_inaugural/stage2/stage3/audit/stage2_errata.md`; approved Stage-2 data/Lean unchanged.

## Stage 4 — deadline routing and metadata tradeoffs

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Deadline/encoding exact lab | stage-4 synthesis | `experiments/nstc_inaugural/stage2/stage3/stage4/{core.py,verifier.py,run_all.py,data/results.json,check_stage4.py,test_stage4_contract.py}` | completed: 8 deadline executions/29 schedules (audited correction from stale 7/14); 19 encoding executions; VC 4/explicit 14/tie1 |
| Stage-4 Lean | stage-4 formalization | `experiments/.../stage4/Stage4DistributedObservers.lean` | completed: general repair/schedule invariance/partial-delivery/cost tradeoff; rc0 standard axioms |
| Mixed-model challenge/prior art | GLM-5.3 + Ergo | `notes/.../stage4/approaches/deadline_metadata_challenge_glm.md`, `prior_art/deadline_vectorclock_prior_art.md` | completed independent memos |
| Independent audit | reviewer | `notes/.../stage4/audit/` | persisted before final commit |


## Stage 5 — online completeness certification

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Online closure exact lab | stage-5 synthesis | `experiments/nstc_inaugural/stage2/stage3/stage4/stage5/{core.py,verifier.py,run_all.py,data/results.json,check_stage5.py,test_stage5_contract.py}` | completed: 10 executions/42,171 permutations; all stop/safe; closure-before-data 704; costs/delays |
| Stage-5 Lean | stage-5 formalization | `experiments/.../stage5/Stage5OnlineClosure.lean` | completed: general partial-delivery iff, closure safety, capped insufficiency, record-only no-go; rc0 standard axioms |
| Stage-4 erratum | living docs record | manuscript Stage-5 addendum + this roster | audited correction: 8 deadline executions/29 schedules (was stale 7/14); approved Stage-4 data unchanged |


## Stage 6 — optimized encoding, faults, churn, fair-stream Lean

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Stage-6 optimization/fault lab | stage-6 synthesis | `experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/{core.py,verifier.py,run_all.py,data/results.json,check_stage6.py,test_stage6_contract.py}` | completed: v1 402->v2 291 bits (delta -111), slot lower 22; 518 omissions (safety0), 46,081 duplicate perms; churn/crash boundaries |
| Stage-6 Lean fairness | stage-6 formalization | `experiments/.../stage6/Stage6OnlineFairness.lean` | completed: finite-fair infinite-stream liveness, duplicate idempotence, order commutativity; standard axioms |
| Stage-6 scope/evidence | stage-6 synthesis | `notes/.../stage6/{claims.tsv,ASSUMPTIONS.md,report.md,STATUS.md,theorem_map.tsv}`; manuscript Stage-6 addendum | completed; universal optimality/fault/churn/multi-observer gaps explicitly scoped |


## Stage 7 — two observers, S0 characterization, fair forwarding

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Two-observer exact lab | stage-7 synthesis | `experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/{core.py,verifier.py,run_all.py,data/results.json,check_stage7.py,test_stage7_contract.py}` | completed: 10 regenerated inputs, 77,332 4^m assignments; 0 unsafe/agreement/characterization mismatches; diagonal 518/27/491 |
| Stage-7 Lean | stage-7 formalization | `experiments/.../stage7/Stage7TwoObserver.lean` | completed: S0 iff true maxima, fair-forward iff, different-prefix agreement; rc0 standard axioms |
| Stage-7 erratum/scope | stage-7 synthesis | `notes/.../stage7/{claims.tsv,ASSUMPTIONS.md,report.md,STATUS.md,theorem_map.tsv,audit/erratum_epoch_tag.md}`; manuscript Stage-7 addendum | completed; epoch-tag cost erratum and open scopes recorded |

## Stage 8 — static observer graphs, weak fairness, source SCCs

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Observer-graph exact lab | stage-8 synthesis | `experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/{core.py,verifier.py,run_all.py,data/results.json,check_stage8.py,test_stage8_contract.py}` | completed: 64 graphs/4,949,248 cases, zero mismatches; Stage7 77,332 reproduction; witnesses/25 mutations |
| Stage-8 Lean graph/fairness/SCC | stage-8 formalization | `experiments/.../stage8/Stage8ObserverGraphs.lean` | completed: fair_run_exists, stabilization, Stage7 composition, source-SCC iff; rc0 standard axioms |
| Stage-8 evidence/scope | stage-8 synthesis | `notes/.../stage8/{claims.tsv,ASSUMPTIONS.md,report.md,STATUS.md,theorem_map.tsv}`; manuscript Stage-8 addendum | completed; static connectivity separated from churn/crash/unmodelled failures |

## Stage 9 — replicated placements, forwarding cost, static limits

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Replicated observer-graph lab | stage-9 synthesis | `experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/{core.py,verifier.py,run_all.py,data/results.json,check_stage9.py,test_stage9_contract.py}` | completed: 2,363,904 replicated cases zero mismatches; transfers/bits exact; 23 mutations (Stage9 audit correction) |
| Stage-9 transfer-cost Lean | stage-9 formalization | `experiments/.../stage9/Stage9ReplicationCosts.lean` | completed: nonstutter_step_card, transferCount_eq_card_difference/to_target; rc0 standard axioms |
| Stage-9 scope/witnesses | stage-9 synthesis | `notes/.../stage9/{claims.tsv,ASSUMPTIONS.md,report.md,STATUS.md,theorem_map.tsv}`; manuscript Stage-9 addendum | completed; replicated witness, multi-source replication, crash_stops_relay; dynamic/fault/encoding scopes explicit |


## Stage 10 — single permanent crash, induced survivor graph, continuation costs

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Single-crash exact lab | stage-10 synthesis | `experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/{core.py,verifier.py,run_all.py,data/results.json,check_stage10.py,test_stage10_contract.py}` | completed: no-crash reproduction + 7,091,712 time-zero deletion cases + pre-crash reachable states; zero mismatches |
| Stage-10 crash Lean | stage-10 formalization | `experiments/.../stage10/Stage10CrashSurvivors.lean` | completed: fair continuation existence, cut stabilization, survivor certification characterization, source-SCC universal equivalence, prefix+suffix transfer accounting; rc0 standard axioms |
| Stage-10 scope/audit | stage-10 synthesis | `notes/.../stage10/{claims.tsv,ASSUMPTIONS.md,report.md,STATUS.md,theorem_map.tsv,discoveries.md,audit/*}` | completed; Stage9 audit corrections recorded; recovery/churn/epoch/comm-fault/encoding/geometry open |
