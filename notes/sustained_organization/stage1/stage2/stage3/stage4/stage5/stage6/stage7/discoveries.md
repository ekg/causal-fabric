# Stage 7 Discoveries

## Findings
- General-k rule resolution: restoring-all-finite-k masks [0,1,2,4]; const0/const1 profiles [F,F,F,F,F,T] and identity [T,T,F,F,F,T] Lean-proved for all k>=2; minimal failures r3/r4 k2 periodic, r5 k4 closed, r6 k5 generative, r7 k6 generative; 42 composition-closed masks only [1,2,4] restore all k; monotone generator closures singleton.
- Async local-rule realizability characterized by injective hypercube embedding Hamming1 for nonloop edges; C3/K2,3 obstructions; n3 343 relations 163 realizable/180 non; C4/C6 Gray embeddings; Stage2 k2 8-rule gives 78 unique relations all single-bit; fixed-library arbitrary-k open.
- Finite-state hitting: absorbing Q^n formula; Lean arbitrary-N equal-row-sum Nat complement hitW+missW=L^n; 1353 exact Fraction checks 0 mismatch; same-support threshold separation 2/3 vs1/3; rational row scaling example, Lean rational normalization scope honest.
- Strategy: horizon4 complete frontiers/certs gap0 stabilizing B2; full-trace BSC scalar DP strict improvement on final-blind query set 5 vs7/2 (triple 1,1/4,0 vs abstain), full56 both7/2, parity5 zero-distance; trace 010110 vs010100 reveals final-hidden distinction; max bit Hamming1, Bayes min budget19.
- Partial control: product bound 4096 pairs max observed len2 ≤3 0 violations; repair shortest path 768 cases 0 mismatch; new asymmetric gadget hides forever, full word11 reveals, enabled edge word011 reveals min repair1.
- Gates: 24 conditions (14/8/2), 16 claims, 4 SVGs, Lean rc0 standard axioms with 10 printed checks, verifier 164 tamper probes + raw tamper rejected, Stage-1..6 checkers green.

## Surprises
- self_or_parity that passed k<=5 fails at k6, so only three singleton rules restore all finite k; parity/not_self already fail k2.
- Under fixed partial control an asymmetric non-parity availability can hide a distinction forever, while full control resolves it in 2 bits and enabling one edge resolves it in 3 bits.
- On restricted final-blind query {10000,10001} final-output channel is completely uninformative while full-trace BSC gives strict error/abstention improvement.

## Open questions
- Arbitrary-k structural classification of relations realizable by the fixed Stage-2 8-rule ring/complete library (fixed-library realisability beyond k2).
- Full formal Lean proof of arbitrary-rational kernel normalization (currently scoped to equal-row-sum Nat weights with mathematical row-scaling and finite rational tests).
- Complete arbitrary-horizon/arbitrary-loss full-trace Pareto frontiers and general non-candidate-set query optimization beyond finite n<=12 machines/budgets<=4.
- General intervention/partial-control criteria for nondeterministic/stochastic systems beyond deterministic product bound, 0-1 repair path and explicit gadgets.
