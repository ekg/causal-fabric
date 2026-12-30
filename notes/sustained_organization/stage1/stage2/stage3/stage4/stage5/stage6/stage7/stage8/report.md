# Stage 8 Report — Resolving Stage-7 Open Frontiers

## 1. Fixed 8-rule async library arbitrary-k
Complete topology: each of 8 rules yields a distinct flip function of (self,totalParity) (8 singleton equivalence classes), and every relation edge flips bit i iff enabled and flip_r_i(self,totalParity)=1, else self-loop; formula verified against all k2..4 enumeration. Counts: k2 ring=complete78, k3 ring=complete680, k4 ring5542 vs complete5790; minimal ring/complete separator k=4 rules[7,6,0,0] schedule[1,1,0,0] (5112 ring-only relations); all 314,448 nonloop edge checks single-bit. Explicit infinite family all-self identity loops on 2^k states vs const0 nonloop edges 4/12/32/80 for k2..5. Ring arbitrary-k closed form remains OPEN.

## 2. Rational hitting normalization
Arbitrary positive Nat row weights with row sums S_i>0: L=∏S_i divisible by every S_i; W'_ij=W_ij*(L/S_i) equal row sum L and W'_ij*S_i=W_ij*L exact; preserves rational probabilities. Rational row weights clear denominators to Nat weights exactly. Lean proves `stage8_nat_scaling`, copies `hit_miss_complement` (hitW+missW=L^n), and concrete [[1/2,1/3],[1/4,1/4]]→W[[3,2],[1,1]]→A=10[[6,4],[5,5]] with hits2/5,16/25,98/125; 81 two-state kernels/243 hit invariance checks 0 mismatch.

## 3. Strategy general DP and non-candidate-set obstruction
Exact rational Bellman DP over posterior likelihood states: horizons0..5 final-blind2 and0..3 full56, full-trace/final-output, all/parity; loss sweep 5 weight pairs; every policy recursively re-evaluated equals DP; scalar optimum Pareto. Non-candidate-set obstruction: w_t=100(00111)^t odd t=1..11 has query cost1, trace Hamming t, exact Bayes errors 1/4,5/32,53/512,289/4096,6413/131072,35995/1048576 strictly decreasing positive to infimum0 not attained by finite word.

## 4. Stochastic/nondeterministic partial control
Exact rational A/B gadget: partial blocked A=B ‘0B’ prob1; repair action1 gives same support{00,01} A(1/2,1/2) vs B(3/4,1/4) TV1/4; full action2 gives disjoint A{01} vs B{00} TV1. Threshold p=1/3: partial0/0, repair1/2 vs1/4 (support-only cannot separate; exact probabilities can), full1/0. Stochastic repair criterion via rational absorbing linear system (support-only p>0; p=1 no reachable closed class avoiding target); nondeterministic subset-automaton criterion with bound2^(n1+n2) and support-only repair shortest path.

## 5. Lean, verifier, preservation
`Stage8OpenFrontiers.lean` rc0 standard axioms only, no forbidden tokens: `stage8_nat_scaling`, `hit_miss_complement`, concrete scaling certificate, flip function distinctness, separator rows, repeating error chain, stochastic gadget witness. Independent cwd-independent verifier recomputes all raw/general/strategy/conditions/summary/visual fields from raw definitions without Stage-8 generator/core/visualize imports; 170/170 distinct tamper probes rejected, raw file tamper rejected. 16 conditions (10 theorem/5 counterexample/1 open), 12 claims, 4 semantic SVGs, Stage8 discoveries note; living docs/ancestor manifests (living hashes only) synced; root claims/prior preserved; Stage1..7 checkers green.
