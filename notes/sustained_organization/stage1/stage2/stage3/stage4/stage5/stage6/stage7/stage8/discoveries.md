# Stage 8 Discoveries (Rework)

## Findings
- Fixed 8-rule async: raw-derived complete flip table has 8 distinct functions; Lean proves arbitrary-k complete-topology iff characterization; k2=78/k3=680/k4 ring5542 vs complete5790; k4 ring-only separator rules[7,6,0,0] schedule[1,1,0,0] rows derived in Lean, complete invariant false at states0/6 site0, Lean proves not complete-generated; infinite self/const0 rows computed k2..5 (e.g. k2 self[1,2,4,8], const0[1,3,5,6]); all nonloop edges single-bit; ring arbitrary-k closed form open.
- Rational normalization: Lean proves arbitrary Nat row-sum product scaling, arbitrary num/positive-den clearing/scaling and hit/miss complement; concrete rational matrix clearing D=96, cleared[[48,32],[24,24]], row sums80/48, L=3840, normalized[[2304,1536],[1920,1920]] with all identities true and hits 2/5,16/25,98/125 equal original; integer W[[3,2],[1,1]] L10 [[6,4],[5,5]]; 81 kernels/243 hit checks exact.
- Strategy: Lean proves scaled Bellman optimality for arbitrary finite horizon/action lists/terminal costs/denominator; exact rational DP verified horizons0..5 final-blind2/0..3 full56/loss sweep; repeating word family w_t=100(00111)^t errors 1/4,5/32,53/512,289/4096,6413/131072,35995/1048576 strictly decreasing positive to infimum0 not attained; Lean derives actual n12 traces/Hamming1,3,5 and error chain from machine definitions.
- Stochastic/nondeterministic: exact rational gadget weights/support/TV/threshold; Fraction absorbing-chain Gauss certs repair A/B 1/2 vs1/4, full1/0, partial0/0; repair shortest min1; nd2-state exhaustive 324 machines/52,326 pairs (8,154 equivalent/44,172 distinguishable, max shortest length2, bound16), Lean closed-invariant sound criterion + concrete equivalent codes85/out0 vs85/out2 and distinguishing codes101/out2 vs165/out2 word11.
- Lean/gates: Stage8OpenFrontiers.lean rc0 standard axioms only, 18 printed theorem checks, no forbidden tokens; independent verifier recomputes all new raw definitions/certificates/conditions/summary/SVG metadata; 170/170 tamper probes rejected; 16 conditions (8 theorem/5 counterexample/3 open), 12 claims, 4 SVGs; Stage1..7 checkers green.

## Surprises
- Product row-sum scaling gives a simple exact common-multiple certificate for arbitrary Nat/rational kernels without lcm; rational clearing followed by product scaling yields D=96/L=3840 (not reduced) while preserving all probabilities and hits exactly.
- All 8 complete-topology rules yield distinct flip functions of (self,totalParity); ring and complete relation sets coincide through k3 and diverge massively at k4 (5112 ring-only); the k4 separator violates the complete flip invariant at just states0/6 site0, enabling a short Lean non-generation proof.
- The exhaustive 2-state subset study's maximum shortest distinguishing length is only2 (well below product bound16), yet raw machine pairs can be equivalent for all words due unreachable/different state coding (e.g. codes85/out0 vs85/out2).
- Repeating a distinguishing product cycle keeps query cost1 while Bayes error strictly decreases to unattained0; rational clearing/scaling examples and exact gadget weights can be fully derived in Lean from small transition tables.

## Open questions
- Complete arbitrary-k parametric characterization for the fixed 8-rule library ring topology beyond k4 separator/counts and infinite-family obstruction.
- General arbitrary-rational stochastic repair attainability criterion beyond finite gadget absorbing-chain certificates/thresholds and scoped Lean complement/rational theorems.
- General arbitrary-n nondeterministic subset-product bound proof and general shortest 0/1 repair-path theorem beyond Lean closed-invariant soundness, 2-state exhaustive enumeration and concrete witnesses.
- General non-candidate-set adaptive optimization (bounded length cap/hardness/impossibility) and arbitrary-loss full-trace Pareto characterization beyond finite grids.
