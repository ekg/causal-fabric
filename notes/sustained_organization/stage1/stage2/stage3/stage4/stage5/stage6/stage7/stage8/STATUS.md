# Stage 8 Status

Status: complete Stage-8 implementation; `check_stage8.py --json` PASS root and `/tmp` with Stage-1..7 checkers green; pytest contract passed; independent verifier PASS with 170/170 distinct new tamper probes rejected and raw tamper rejected; `Stage8OpenFrontiers.lean` rc0 standard axioms only.

- Fixed library: flip functions 8 distinct, formula checked, counts k2=78/k3=680/k4 ring5542 complete5790, separator k4 rules[7,6,0,0] schedule[1,1,0,0], infinite family k2..5, all edges single-bit; ring arbitrary-k open.
- Rational: L=10 example [[6,4],[5,5]] hits2/5,16/25,98/125; 81 kernels/243 hit checks; Lean Nat scaling + hit/miss complement + concrete certs; arbitrary rational clears denominators.
- Strategy: exact Bellman DP horizons up to5/loss sweep all policies verified; repeating obstruction errors 1/4..35995/1048576 strictly decreasing to infimum0 not attained.
- Stochastic: gadget verified; partial equal; repair same support TV1/4 weights1/2 vs1/4; full disjoint TV1; threshold1/3 repair1/2 vs1/4; product/repair criteria.
- Lean/verifier/preservation: 16 conditions(10/5/1),12 claims,4 SVGs,7 Lean axiom checks; zipped? no; 170 tamper; root/prior preserved; discoveries note `.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-8.md`.
