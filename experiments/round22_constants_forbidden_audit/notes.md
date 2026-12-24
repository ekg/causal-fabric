# Round-22 constants-forbidden independent audit

This lane independently reimplements the finite checks in
`experiments/round22_constants_forbidden` without importing its code. It reads the target
`data/results.json`, manifest and claims table only as committed JSON/TSV data.

Checks:
1. target manifest, source SHA-256 hashes, 11 checks, 10 claims and exact schema;
2. independent unlabelled graph atlas, half-integral cover enumeration, chromatic thresholds,
   actual GF(2^t) partition construction and edge-discrete verification for all 52 graphs
   n<=5 at threshold and threshold+1, compared with target values;
3. independent exhaustive t=1 constants-forbidden base search over all 15 partitions of four
   states for 18 graphs n<=4, confirming K4 product 32 / ceiling 5 and all target rows;
4. independent prime-power star integer-product minimization for p=3,t=1,2 and p=5,t=1,
   confirming naive formula refutation (p=3,t=1: 20 versus 18);
5. independent lower-bound algebra scan and K4 calibration: three lines in F2^2 versus five
   GF(4) projective directions with pairwise trivial intersections;
6. claim status ledger: eight proved rows, one explicitly refuted naive prime-power extension,
   and explicit open scope.

Audit verdict: no discrepancy found. The audit confirms the finite certificates and the
analytic identities they encode; it does not claim priority or a completed general
prime-power/below-threshold formula beyond the target's declared scope.
