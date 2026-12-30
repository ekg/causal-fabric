# Stage 9 Discoveries

## Findings
- Fixed library: complete-topology relation-level local invariant theorem arbitrary k; ring-topology local neighbor-xor characterization arbitrary k>=3 plus parity-class invariance; counts k2=78/k3=680/k4 ring5542/complete5790 ring-only5112/intersection430; all ring/complete invariants hold; k5 64 sample ok; k4 separator rows complete-inv false/ring-inv true; infinite const0 nonloop edges2..5 4/12/32/80.
- Corrected simulator: raw B state2 action0->1; word10 repair A{000:1/2,011:1/2}, B corrected{000:3/4,010:1/4}, old absorbing B{000:3/4,011:1/4}, TV1/2 vs1/4; 36 exact certificates; word1 repair same support hits1/2 vs1/4 support-only fails threshold1/3; policy missing costs1/2/1; repair costs partial1/repair0/full0.
- Generalized: trap chain base h=(1/3,0,2/3,1) harmonic exact, naive full determinant0 singular, repaired h=1 and threshold2/3 separates, support-only p1 fails; rational clearing D96/L3840. nd arbitrary-n bound Lean theorem; n2 324/52326/8154/44172 max2 bound16; n3 first separating length4 word[0,1,0,1] traces00100/00101 bound64/63. 0/1 potential theorem; greedy min0 vs direct1; gadget partial min1.
- Policy/Pareto/caps/audit: Lean Policy9 tree attainment/lower/optimality; Python policy scalar7/2; 12 scalar/5 loss verified; Pareto full-trace 7 points/final-output 23; caps t1..13 errors to407521/16777216 no finite min; audit16=8 true/8 boundary/0 untyped.
- Gates: Stage9Closure.lean rc0 standard axioms only 18 checks; verifier recomputes all; 250/250 tamper probes rejected coverage open108/conditions32/summary60/visual45/header5 categories corrected_simulator39/scope_typing50; raw tamper; 14 conditions(8/4/2),12 claims,4 SVGs.

## Surprises
- Raw B action0 from state2 returns to state1, so word10 exposes Stage8 absorbing simulator error dramatically (TV1/2 vs1/4); single-symbol conclusions did not reveal it.
- Naive full non-target linear system singular (closed trap state) while unique hitting probabilities exist on backward-reachable B; restricted support reachability is essential for exact rational criterion.
- 2-state exhaustive shortest witness max2 misses n3 DFA-encoded pair shortest length4; gap vs product bound persists (4 vs63) at first larger state count.
- Policy attainment in Lean needed constructing policy tree children per branch while maintaining scale denominator D^(H+1); attainable tree theorem plus lower bound yields arbitrary-loss scalarized optimality.
- Exact 7-point full-trace two-outcome BSC H2 Pareto frontier is tiny compared with earlier 731 combinatorial branch frontier when arbitrary terminal choices per observation remain unrestricted; finite-instance scope matters.

## Open questions
- Arbitrary-horizon/all-policy full-trace Pareto frontier characterization and general non-candidate-set query optimizer beyond bounded cap t<=13 and finite frontier instances.
- General stochastic/nondeterministic intervention criteria beyond restricted-reachability linear/harmonic certs, potential path theorem, and n2/n3 instances.
- Ring k2 special convention extension and arbitrary-n exhaustive shortest-witness maxima (n3 all-pairs not enumerated; only first separating witness).


Rework note: ring semantics corrected to direct Stage-2 ruleEval(r,x_i,neighborParity) with ring-permitted flip table; concrete k3 rules[6,0,0] schedule[1,0,0] rows[1,1,4,8,16,32,64,64], flip [0,0,1,0], allowed_ring=true/allowed_complete=false (stage9_ring_rule6_semantics_witness); audit 8 true/8 boundary/0 untyped; Lean 18 checks; verifier 250 tamper probes categories39/50.
