# Stage-2 Discoveries — Resource-Indexed Necessity and Adaptive Identification (Rework)

## Findings
- Causal-depth family: 18,688 exact worlds across k=2,3,4 ring/complete and depth d=1,2, 12 resource classes (64/64/512/512/4096/4096 per depth); 2,287 re-encoding orbits, all properties invariant. Property counts: distinction_closed 6442, static_viable 13418, periodic_viable 6650, repairable 9690, generative 10286, role_replaceability 8484.
- Boundary/controls: all six properties min thresholds components2/memory2/comm1/causal_depth1/shared0 with implementation_contingent=True and low-resource satisfying vs high-resource complete-k4 failing witnesses; computed controls for identity/static/noise/centralized F maps (centralized 1-site/2-bit/0-comm/1-action restores all 4 states).
- Adaptive lab disjoint queries: passive unique9/ambiguity9/abstention0 cells199/89/0; active (≤3 length-3 oracle queries disjoint from 16 length-4 targets, 25 queries used) unique10/ambiguity8/abstention0 cells271/17/0, zero in-class wrong; raw predictions/transcripts stored; verifier recomputes all eval fields from raw data. Active reduces ambiguity; target cells are never queried.
- Adversary 12 cases (8 unseen n=2..5 + pairs); active in-class wrong0; pair45 n=4 4-cycle unique terminal SCC vs n=5 same reachable behavior + unreachable absorbing state 4 (two terminal SCCs) identical behavior all words, different computed class, no bounded/unbounded query resolves class; pair23 retained.
- Lean Stage2Necessity rc0 standard axioms only: resource_indexed_necessity, concrete toggle lower bound, behavioral equivalence/role replaceability with non-definitional transition redirection theorem (redirected_step_equiv, redirected_residual_eq, role_replaceable_preserves_behavior), duplicate role witness, unreachable-state and hidden_state_count_not_identifiable impossibility pair.
- Stage1 audit fixes: all 26 DIRECTION works verified in ledger with clean numbering (1–26 external; 27–29 internal/meta), garbled clauses fixed, claims statuses retagged, stale review line fixed; Stage1 manifest refreshed and checker PASS. 3 Stage2 SVGs.

## Surprises
- Restricting active oracle queries to length-3 interventions strictly disjoint from length-4 scored cells still lowers compatible_set cells 89->17 and raises unique cases 9->10 with zero in-class wrong; no leakage of scored cells.
- All six properties have identical minimal resource floors yet high-resource complete-k4 worlds fail every property; resource level is neither necessary-equivalent nor sufficient.
- Causal depth d=2 changes property distribution while communication/shared classes stay fixed; unreachable state 4 remains invisible to every action word.

## Open questions
Richer resource models (shared memory, bandwidth, causal depth>2, asynchronous worlds), larger rule families, tighter query-complexity bounds beyond explicit pairs, model-mismatch adaptivity, full-text prior-art theorem labels, role identity under repair/replacement remain for later stages.
