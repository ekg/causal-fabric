# Stage 9 Status

Status: Stage-9 closure implementation complete; `check_stage9.py --json` PASS root and `/tmp` with Stage-1..8 checkers green; Stage-9 pytest contract passed; independent verifier PASS with 250/250 distinct tamper probes rejected (coverage open_frontiers108/conditions32/summary60/visual_metadata45/header5; categories corrected_simulator39/scope_typing50) and raw tamper rejected; `Stage9Closure.lean` rc0 standard axioms only with 18 printed checks.

- Fixed library: complete topology restated relation-level local invariant independent of flip defs (arbitrary k); ring topology arbitrary k>=3 local characterization with direct ruleEval semantics and ring-permitted 8-function table (includes r6 s&&!p table[0,0,1,0]) + parity invariance; counts k2=78/k3=680/k4 ring5542/complete5790, ring-only5112/intersection430; k4 separator rows complete-inv false/ring-inv true; infinite const0 edges k2..5 4/12/32/80; k5 sample 64 ok.
- Corrected simulator: raw transition B state2 action0->1 fixed; word10 repair A{000:1/2,011:1/2}, corrected B{000:3/4,010:1/4}, old B{000:3/4,011:1/4}, TV1/2 vs1/4; 36 exact certificates; partial/repair/full repair costs derived; policy missing costs1/2/1.
- Generalized criteria: trap chain h0=1/3 repaired1, naive det0 singular, threshold2/3 separates, support-only p1 fails; rational clearing D96/L3840; nd arbitrary-n bound theorem, n2 exhaustive max2/16, n3 first separating length4 word[0,1,0,1] traces00100/00101 bound64/63; 0/1 repair potential theorem + greedy min0 vs direct1 + gadget partial min1.
- Policy/Pareto/caps/audit: policy tree attainment/optimality Lean theorems; Python policy tree scalar7/2 q1/e1/4/a0; 12 scalar/5 loss verified; Pareto full-trace two-outcome H2 7 points, final-output H2 23; caps t1..13 error chain to407521/16777216 no finite min; conditions audit16 (8 true/8 boundary/0 untyped).
- Gates: 14 conditions(8/4/2),12 claims,4 SVGs,18 Lean axiom checks,250 tamper probes, raw tamper, Stage1-8 green; root/prior preserved.


Rework note: ring semantics corrected to direct Stage-2 ruleEval(r,x_i,neighborParity) with ring-permitted flip table; concrete k3 rules[6,0,0] schedule[1,0,0] rows[1,1,4,8,16,32,64,64], flip [0,0,1,0], allowed_ring=true/allowed_complete=false (stage9_ring_rule6_semantics_witness); audit 8 true/8 boundary/0 untyped; Lean 18 checks; verifier 250 tamper probes categories39/50.
