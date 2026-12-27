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
| Information & organization memo | none completed | Was interrupted in long search; assign fresh writer with 20-min cap and explicit resource/information definitions. |
| Order/topology/geometry fresh memo | none completed | Interrupted after start; assign two-model pair for causal order topology/dimension. |
| Combinatorial embedding/dimension fresh memo | none completed | Interrupted after start; pair with exact lab extension on graph/order dimension. |
| Distributed protocols/no-clocks fresh memo | none completed | Interrupted; combine with missing distributed previous-art survey. |
| Prior art: distributed synthesis/partial order | none completed | Assign dedicated literature scout; key references: distributed synthesis, trace theory, I/O automata, epistemic knowledge. |
| Novelty/inherited-claims audit | none completed | Assign independent auditor to critique claims; note `critique/foundational_critique.md` already audits inherited Round32/34/37. |
| CA universe reconstruction lab | `experiments/nstc_inaugural/ca_universe_lab/` scaffold code/tests/verify only; no data/results/report generated | **Not run / not intended as completed evidence**; paused before README/results/report; resume/triage tests, cap enumeration, complete manifest/report. |
| Observability blinded lab | `experiments/nstc_inaugural/observability_lab/` scaffold/checker files only; no data/results/report generated | **Not run / not intended as completed evidence**; paused before README/results/report; run tests and finish or fold into exact_lab. |
| Observer clock/horizon lab | `experiments/nstc_inaugural/observer_clock_lab/core.py` only; no data/results/tests/report | **Not run / not intended as completed evidence**; paused; needs full lab/checker/tests/report or mark pilot only. |

## Wave 2 rolling queue (next stage priorities)

1. **Resume/complete partial labs** in order: observability_lab -> ca_universe_lab -> observer_clock_lab; independent verifier/tests; reconcile with exact_lab definitions.
2. **Finish missing prior-art and conceptual lanes**: distributed synthesis/partial-order; novelty audit; information/organization; order-topology; combinatorial embedding; distributed protocols. Use fresh-perspective teams only given central question/commitments.
3. **Independent adversarial review** of exact_lab, Lean Inaugural, manuscript and claims (two reviewers requested; reports in `notes/nstc_inaugural/audit/`).
4. **Extend exact_lab beyond linear-extension logs**: partial observation protocols, event/message local processes, silent/synchronized/async update comparison, charged communication/synchronization, causal distance/dimension experiments.
5. **Stronger Lean semantic bridge**: prove genuinely operational distributed/partial-order models and non-identifiability/general resource statements beyond finite Moore quotient/partial-order lemmas; ensure independent semantic review.
6. **Synthesis**: integrate completed memos/critiques into next living manuscript revision; explicitly separate established literature, rediscovery, novel formulations, evidence, speculation; maintain assumption ledger and scope tables.
7. **Rolling capacity**: spawn 20–40 mixed-model agents across new lanes; alternate reader/critic/prover/experimenter roles; preserve failed/refuted directions as discoveries.

---

## Stage 2 — completed and running lanes

| Lane | Model / team | Deliverable | Status |
|---|---|---|---|
| Exact observer lab | stage-2 synthesis/worker | `experiments/nstc_inaugural/stage2/` core/verifier/results/checker/tests | completed: baseline 3018/2366/13088 reproduced; domain 177; log observer classes 97/75/74/16; local cap 21/47/57; split 24; threshold cap2 |
| Lean Stage-2 observers | stage-2 formalization | `proofs/lean_mathlib/NecessarySpacetime/Stage2Observers.lean` | completed: factorization obstruction + concrete cap threshold, compile rc0 standard axioms |
| Distributed private-action realization | ergo/glm/nstc-researcher | `notes/nstc_inaugural/stage2/approaches/distributed_private_action.md` | completed memo (concise) |
| Information & organization | deepseek/glm/nstc-researcher | `notes/nstc_inaugural/stage2/approaches/information_organization.md` | completed memo |
| Intrinsic geometry under locality | stage-2 synthesis | `notes/nstc_inaugural/stage2/approaches/intrinsic_geometry_locality.md` | scoped synthesis completed; full independent survey queued |
| Distributed synthesis/partial-order prior art | deepseek/ergo/nstc-researcher | `notes/nstc_inaugural/stage2/prior_art/distributed_synthesis_partial_order.md` | completed memo with citations |
| Novelty/inherited-assumptions audit | stage-2 audit synthesis | `notes/nstc_inaugural/stage2/audit/novelty_inherited_assumptions.md` | scoped audit completed; independent full audit queued |
| Scaffold lane triage | stage-2 audit | `notes/nstc_inaugural/stage2/audit/scaffold_lane_triage.md` | completed: triaged as non-evidence — observer_clock current scaffold retired, ca kept frozen pilot with failing tests, observability flagged to complete/repair |

## Wave 3 rolling queue
1. Extend local observer experiment to multi-hop/asynchronous embedded processes and private/proper-subset actions with explicit message/identity/sync/init budgets.
2. Complete independent intrinsic-geometry survey and exact locality/dimension experiments; complete independent novelty and distributed prior-art checks.
3. Generalize threshold theorem beyond n<=3 and one-hop/cap-per-event; investigate observer hierarchies and minimal added observations; formalize operational mapping from event posets to asynchronous process networks.
4. Reconcile living assumption ledger with all inherited round scopes and rerun adversarial audits.
