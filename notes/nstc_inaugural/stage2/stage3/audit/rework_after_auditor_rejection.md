# Stage-3 Rework After Auditor Rejection

This additive note records changes made after the completion auditor rejected the first Stage-3 closeout on `f89f517`. Historical review artifacts (`adversarial_review_stage3.md`, `embedded_monitor_challenge_glm.md`, `prior_art_audit_ergo.md`) are preserved; where their details mention the pre-rework version they are time-stamped review notes, and the current authoritative artifacts are those listed below.

## Blocking gap 1 — Lean semantic correspondence/nonvacuity
Previous Lean file hardcoded `monitorTrace` and hand-wrote `chainRecords`/`forkRecords`; it did not derive trace/provenance from relations and had no unbounded-m repair theorem. Reworked `Stage3DistributedObservers.lean`:
- Defines `Execution` with process/local-index/visible-label layout and explicit message edges; `directEdges`/`closeStep`/`causalEdges` compute transitive causal closure from process order + send-to-receive edges.
- `capStat` and `langOf` are derived from `causalEdges` and labels.
- `monitorEvents`/`monitorTrace` derive the local monitor trace from monitor process 0 local events and incoming message deliveries in each execution; `chain_monitor_trace`, `fork_monitor_trace`, `chain_fork_same_trace` are decided results (not `rfl` on a constant).
- `protocolRecords` derives origin IDs and visible ancestor origins from causal closure; `chain_repair_via_protocol`/`fork_repair_via_protocol` decide derived record repair equals `capStat`.
- General finite-poset theorem `maximal_eq_covers` and corollary `repairMaxRel_eq_cap_covers` prove that for ancestor-complete records over any finite visible set below b, maximal-origin repair equals capped visible covers (formal unbounded-m repair-correctness core, not just witnesses).
- `anonymous_monitor_impossible` remains axiom-free; concrete language/trace/cap/repair witness theorems and `stage3_operational_summary` compile with standard axioms only (`propext`, `Classical.choice`, `Quot.sound`), no placeholders/custom axioms. Theorem map updated.

## Blocking gap 2 — rolling mixed-model proof/refutation teams
Fresh mixed-model worker lanes were run on reduced concrete tasks and produced accepted artifacts:
- **GLM-5.3 independent challenge/refutation memo:** `approaches/embedded_monitor_challenge_glm.md` — independent from-scratch reimplementation (not importing `core.py`) plus verifier execution; confirmed chain/fork trace collision/language/stats, schedule counts 1653, silent/redundant controls, provenance dedup/past-dominance, chain_m2 resource bits, single-execution vs language; no refutation; flagged stale 25/25 wording (now fixed to 27/27).
- **Ergo independent prior-art audit:** `prior_art/prior_art_audit_ergo.md` — independently spot-checked Lamport 1978, Chandy–Lamport 1985, Halpern–Moses 1990 bibliographic facts; PASS for bounded accuracy/relevance, no priority overclaim; noted limited scope and source caveats (unverified Mattern citation removed from memo; source-validation caveats retained).
- **DeepSeek independent adversarial review:** `audit/adversarial_review_stage3.md` — APPROVE no P1; P2 notes (Lean constant, verifier partial coverage) are superseded by the rework above and the 27/27 verifier; historical report preserved.
Earlier long-running mixed-model worker lanes that paused without accepted output are recorded as not counted in ROSTER/claims; concise fresh lanes above are the accepted mixed-model artifacts. No claim of exhaustive mixed-model teams is made.

## Blocking gap 3 — independent recomputation and unbounded repair
- `verifier.py` now recomputes and compares the stored single-execution trace groups and full-language groups (`single_trace_groups`, `full_language_groups`), schedule ancillary fields (`monitor_records`, `maximal_origins`, `payload_counts_per_message`, `process_record_counts`), reference ancillary fields (`visible_event_count`, `visible_a_count`, `visible_event_ids`), and anonymous resource ancillary fields; it still independently recomputes core reference/covers/language/trace/schedule-invariance/provenance/resource fields. Mutation set extended to **27/27** (added `single_trace_group_stat`, `stored_schedule_records`); checker/tests/claims/docs updated to 27/27 and group recomputation wording.
- General repair correctness core formalized in Lean `maximal_eq_covers`/`repairMaxRel_eq_cap_covers` for arbitrary finite visible predecessor sets with ancestor-complete records; Python verifies schedule-level provenance protocol on all 1,653 slice schedules. Metadata-complete delivery assumption and finite-slice/unbounded-m distinction remain explicit.

## Documentation reconciliation
Manuscript Stage-3 addendum, `report.md`, `STATUS.md`, `claims.tsv`, `ROSTER.md`, and the Stage-3 discoveries note are updated to describe: derived Lean semantics/general theorem, 27/27 mutations and group/ancillary recomputation, accepted GLM/Ergo/DeepSeek team artifacts, and earlier paused lanes not counted. Approved Stage-1/2 files and root claims remain unchanged; Stage-2 errata remain additive.
