# Stage-2 Discoveries — Resource-Indexed Necessity and Adaptive Identification

## Findings
- 9344 exact worlds across ring/complete k=2,3,4 (64/64/512/512/4096/4096), 1308 re-encoding orbits, all properties invariant. Property counts: distinction_closed 2508, static_viable 5154, periodic_viable 4954, repairable 5606, generative 3726, role_replaceability 3856. All six properties have min thresholds components=2, memory_bits=2, communication_degree=1, shared_organization=0; every property has low-resource satisfying and high-resource complete-k4 failing witnesses (necessity failures 6/6). Centralized single-site 2-bit/0-comm/1-action control restores all 4 states to V.
- Adaptive lab: 288 query cells; passive unique9/ambiguity9/abstain0, cells199/89/0, in-class wrong0; active adaptive (<=3 queries, 24 used) unique18/ambiguity0/abstain0, cells288/0/0, in-class wrong0. Active policy reduces compatible-set ambiguity to zero. Per-case compatible-model counts recorded.
- Adversary 12 cases (8 unseen n=2..5 + pairs); active in-class wrong0. pair45 (n=4 4-cycle unique terminal SCC vs n=5 same reachable behavior + unreachable absorbing state 4, two terminal SCCs) has identical reachable behavior/traces/queries but different computed class; no bounded/unbounded query resolves hidden structure (state 4 unreachable); pair23 retained.
- Lean Stage2Necessity.lean rc0 standard axioms only: BehaviorallyEquivalent equivalence, RoleReplaceable iff behavior equivalence, resource_indexed_necessity H.card<=2^B, concrete toggle lower bound, duplicate role witness, hidden_state_count_not_identifiable impossibility pair (Bool vs Option Bool).
- Stage-1 audit fixes: six remaining DIRECTION works verified with URLs/status, ledger E-series numbering fixed, garbled clauses fixed, claims statuses retagged, stale review line fixed; Stage1 manifest refreshed and checker PASS. 3 Stage2 SVGs.

## Surprises
- Adaptive queries remove all compatible-set ambiguity (cell compatible 89->0) with only 24 total queries and zero wrong in-class predictions.
- All properties share identical minimum resource thresholds yet high-resource complete-k4 worlds fail them; resource level is neither sufficient nor equivalent to property necessity.
- An unreachable absorbing state is invisible to every possible action word yet changes terminal-SCC class, proving bounded active querying cannot remove all structural non-identifiability.

## Open questions
Richer resource dimensions (shared memory, bandwidth, causal depth>1, asynchronous clock-free worlds), larger/local-rule families, general minimal realization/resource theorems beyond 2^B state bounds, general query-complexity lower bounds, adaptivity under model-class mismatch, full-text prior-art theorem labels, and role identity under repair/replacement remain for later stages.
