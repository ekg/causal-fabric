# Stage 8 Discoveries (Rework 2)

## Findings
- Fixed 8-rule async: raw-derived complete flip table has 8 distinct functions; Lean proves arbitrary-k complete-topology iff characterization; k2=78/k3=680/k4 ring5542 vs complete5790; k4 ring-only separator rules[7,6,0,0] schedule[1,1,0,0] rows derived in Lean, complete invariant false at states0/6 site0, Lean proves not complete-generated; infinite self/const0 rows k2..5 (e.g. k2 self[1,2,4,8], const0[1,3,5,6]); all nonloop edges single-bit; ring arbitrary-k closed form open.
- Rational normalization: Lean proves arbitrary Nat row-sum product scaling, arbitrary num/positive-den clearing/scaling and hit/miss complement; concrete D=96, cleared[[48,32],[24,24]], row sums80/48, L=3840, normalized[[2304,1536],[1920,1920]] all identities true, hits2/5,16/25,98/125 equal original; integer W[[3,2],[1,1]] L10 [[6,4],[5,5]]; 81 kernels/243 checks exact.
- Strategy: Lean proves option-minimum Bellman recursion and policy lower bound evalPol8_lower_bound (every valid finite policy choice function cost >= BellmanV8); Python exact rational DP grid/loss sweep verified; repeating word family errors1/4,5/32,53/512,289/4096,6413/131072,35995/1048576 strictly decreasing positive to infimum0 not attained; Lean derives n12 traces/Hamming1,3,5 and error chain from machine definitions.
- Stochastic/nd: exact rational gadget weights/support/TV/threshold derived from raw; verifier derives Fraction absorbing linear-system certs (repair A/B1/2 vs1/4, full1/0, partial0/0), support target words, threshold separation flags (support_only_separates=false, probability=true), availability repair costs partial_to_repair1, partial_to_full2 (corrected), repair_to_full1, one-step target repair partial1/repair0/full0; nd2-state exhaustive 324 machines/52326 pairs(8154 eq/44172 dist,maxlen2,bound16), Lean closed-invariant soundness + concrete pair codes85/out0 vs85/out2 and codes101/out2 vs165/out2 word11.
- Gates/Lean: Stage8OpenFrontiers.lean rc0 standard axioms only, 19 printed theorem checks (incl. evalPol8_lower_bound), no forbidden tokens; 230/230 tamper probes rejected with coverage header5/open95/conditions32/summary61/visual37 including nested SVG metadata/SHA; raw tamper rejected; verifier recomputes every stochastic certificate; 16 conditions(8 theorem/5 counterexample/3 open),12 claims,4 SVGs; Stage1..7 checkers green.

## Surprises
- Product row-sum scaling gives simple exact common-multiple certificate; rational clearing uses D=96/L=3840 (unreduced) preserving hits exactly.
- All 8 complete rules yield distinct flip functions; ring/complete coincide through k3 and diverge at k4 (5112 ring-only); k4 separator violates complete flip invariant at just states0/6 site0.
- Exhaustive 2-state subset shortest distinguishing length is only2 << product bound16; equivalent machine pair85/out0 vs85/out2 shows different output codes can agree on reachable subset.
- Repaired partial_to_full availability cost is 2 while single-step target repair costs only1 (enable action1 or2); conflating these caused the prior contradictory certificate, now separated and derived.
- Repeating distinguishing cycle keeps query cost1 while Bayes error strictly tends to unattained0.

## Open questions
- Complete arbitrary-k ring topology fixed-library classification beyond k4 separator/infinite family.
- General arbitrary-rational stochastic repair attainability criterion, general arbitrary-n nondeterministic product bound and general 0/1 repair-path theorem.
- Policy-attainment constructor in Lean and general arbitrary-loss full-trace Pareto/non-candidate-set query optimization.
