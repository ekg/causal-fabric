# Stage-2 Lane Closure and Retirement Decisions

This additive closeout record resolves every stage-1/stage-2 queued scaffold and research lane for stage 2. Historical audits (`scaffold_lane_triage.md`, initial adversarial review) are preserved; statuses below are the final stage-2 disposition. No retired/paused lane is counted as evidence, and no unfinished lane remains queued as a stage-2 deliverable.

## Scaffold laboratories

| Lane | Final disposition | Documented reason |
|---|---|---|
| `experiments/nstc_inaugural/observer_clock_lab/` | **Explicitly retired for stage 2; non-evidence** | Scaffold `core.py` only; no data/results/tests/report; no stage-2 claim depends on clock/horizon heuristics. Question of observer-specific horizons is carried as future research, not an open stage-2 deliverable. |
| `experiments/nstc_inaugural/ca_universe_lab/` | **Explicitly retired for stage 2; non-evidence** | Frozen pilot has 13 tests with failing tests and no data/results/report; not suitable as stage-2 evidence. CA-universe reconstruction remains a future direction only. |
| `experiments/nstc_inaugural/observability_lab/` | **Explicitly retired for stage 2; non-evidence** | Incomplete scaffold/checker (`NameError: TARGET_NAMES`, 9/10 mutations killed) with no data/results/report; its blinded-observability question is already addressed by the completed deterministic stage-2 observer lab, not by the unfinished scaffold. |

## Research/memo/prior-art/audit lanes from the stage-1 interruption list

| Lane | Final disposition | Documented reason |
|---|---|---|
| Information & organization memo | **Completed and closed** | Delivered `approaches/information_organization.md`; speculative session E1 counts carry explicit non-evidence caveat. |
| Order/topology/geometry fresh memo | **Explicitly retired for stage 2; scoped coverage only** | No standalone memo was required; causal-order/locality limits are recorded in `approaches/intrinsic_geometry_locality.md` and stage-2 manuscript; no stage-2 geometry survey claim is made. |
| Combinatorial embedding/dimension fresh memo | **Explicitly retired for stage 2; not stage-2 evidence** | No exact graph/order-dimension experiment was performed; stage-2 domain uses finite posets and one-hop observer only; queued only as future research, not an open stage-2 deliverable. |
| Distributed protocols/no-clocks fresh memo | **Completed and closed** | Delivered `approaches/distributed_private_action.md` plus executable local asynchronous mailbox protocol/resource ledger in stage2 core/verifier; scope limited to declared finite event-poset model. |
| Prior art: distributed synthesis/partial order | **Completed and closed** | Delivered source-checked `prior_art/distributed_synthesis_partial_order.md` with citations and caveats. |
| Novelty/inherited-claims audit | **Completed and closed** | Independent full audit persisted at `audit/novelty_inherited_assumptions.md` (265 lines, independent reviewer GLM-5.3, source/artifact-cited; covers Round 32/34/37 scope, prior-art overlaps, and inherited-assumption risks). |
| CA universe reconstruction lab | **Explicitly retired for stage 2; non-evidence** | Same frozen pilot as above; no data/results/report. |
| Observability blinded lab | **Explicitly retired for stage 2; non-evidence** | Same incomplete scaffold as above; replaced by completed stage-2 exact observer lab. |
| Observer clock/horizon lab | **Explicitly retired for stage 2; non-evidence** | Same scaffold-only lane as above. |

## Stage-2 research lanes

- **Local observer exact lab, executable protocol, partitions/forced counts, threshold, silent controls, single-run inference, Verifier/checker/tests/Lean:** completed and independently re-reviewed; final review persisted as `audit/adversarial_review_final2.md`.
- **Distributed private-action realization, information/organization, intrinsic-geometry locality synthesis, distributed-synthesis/partial-order prior art, independent novelty/inherited-assumption audit, scaffold triage:** completed/closed at the scopes stated in each file. `intrinsic_geometry_locality.md` is a scoped synthesis, not an exhaustive literature survey; no exhaustive survey is claimed or left as an open stage-2 deliverable.
- **Queued stage-1 wave-2 priorities:** marked closed/retired here; wave-3 list in ROSTER is future research opportunities, not unmet stage-2 deliverables.

## Verification disposition

Independent verifier recomputes observer partitions/forced-status counts and executable local protocol resource fields and rejects 22/22 adversarial mutations. Stage-2 checker and pytest pass; `Stage2Observers.lean` direct compile rc=0 with standard axioms only; root `claims.tsv` preserved; stage-1 exact-lab/Lean unchanged. Final independent adversarial re-review is required before completion request.
