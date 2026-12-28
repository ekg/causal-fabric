# Stage 9 Report: Replicated Initial Placements, Forwarding Cost, and Static-Connectivity Limits

From approved Stage-8 commit `cd3fcff`; additive nested Stage-9 lane; root claims and Stage-1–8 artifacts preserved.

## Findings
- **Replicated exhaustive slice:** four approved specs (m=1,2,4,5) × 64 loop-free 3-observer graphs × 8^m initial subset assignments = **2,363,904** cases; local worklist vs Floyd-Warshall/S0 reference: zero stabilization/safety/agreement/characterization/source-condition mismatches; all-certified/source-condition 478,526; some-certified 1,144,820; certified observers 805,056 each.
- **Replicated source-SCC condition:** multi-source no-edge graph with report replicated at all observers certifies all, while single-holder0 only certifies observer0; graph0->1 + isolated2 with report at {0,2} certifies all after transfer1 (weakly disconnected components, source SCCs {0},{2}). Stage-8 arbitrary-initial-state Lean theorem applies.
- **Exact forwarding transfer/bit count:** each non-stutter transfer adds one held pair; exact transfers = |reachable closure|-|initial holders| per message; replicated slice total 8,657,280 transfers and 84,789,504 weighted bits under declared header/payload conventions; Lean `Stage9ReplicationCosts.lean` proves `nonstutter_step_card`, `transferCount_eq_card_difference`, `transferCount_to_target` standard axioms only.
- **Static-connectivity failure boundary:** `crash_stops_relay` shows static source-SCC condition holds but observer1 crashing after certifying blocks observer2 forever; static theorem explicitly not a crash/fault model.
- **Verification:** independent verifier/replay and 23/23 mutations; Stage-9 tests/checker plus Stage-1–8 regressions pass.

## Surprises
- Replication removes the single-holder multi-source impossibility: no-edge 3-source graph certifies all once each source SCC initially holds the report; exact source-SCC condition remains unchanged with replicated holders.
- Transfer count is already forced by pair-cardinality conservation: any fair stabilization has no duplicate transfers and exact count equals reachable pair growth; no scheduling optimality tradeoff remains in static dedup model.

## Open questions
- Dynamic membership/churn, stale epochs/evidence beyond Stage7 epoch tagging, crashes/loss/reordering/duplication, multi-observer partial failure remain open; crash witness is a boundary counterexample only.
- Universal encoding optimality/minimal metadata bits/digests remain open; Stage-9 weighted bits are declared conventions and exact static-model lower bound only.
- End-to-end Lean concrete message decoding/replicated slice beyond SigMsg/Evidence mapping; geometry/metric interpretation of observer graphs remains future work.
