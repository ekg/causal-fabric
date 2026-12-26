# Round 34 Report

- Baseline approved Round-33 `afe39ec`; additive nested lane `experiments/round26_round32/round33/round34/`, notes/proofs/sources inside preserved allowed prefixes; root claims and all Round1–33 files untouched.
- Exact classification of 91 positive budgets sum≤14: unrestricted iff b1≥3,b2≥3 (min budgets {(3,3)}, min peak3, min total6); lossless iff (b1≥6,b2≥3) or (b1≥3,b2≥6) (min budgets {(6,3),(3,6)}, min peak6, min total9); premium peak3/total3; peak interval closed to 6.
- Verified witnesses: unrestricted (3,3) loss1; lossless (6,3) layout [6,0] loss0, (3,6) layout [0,16] loss0; replicated (7,7) lossless. Region sufficiency via (7,7) peak7,total14 proven; no unrestricted frontier claim beyond budget criterion.
- Exclusion certificates: zero local options n=1,2; all 9 profiles in {3,4,5}² have zero filtered lossless layouts (up to 106,276 layouts checked at (5,5)), independently recomputed; Lean necessary filters.
- Separated cost reports state count/state bits/table entries/table bits/interface/sync; lossless premium +3 states/+1 bit/+21 entries/+84 table bits.
- Verifier: 14/14 tamper rejections; independent worker harness; Lean 3 load-bearing theorems standard axioms; 8 claims; 11 inherited metadata sources; 9-row novelty matrix; preserved Round26–33 checkers + quick gate pass.

- Collective-search fix: lazy exhaustive DFS over all allowed local targets recovers lossless witness for auditor R=3,A=3 regression (28 branches, 6 configs, network verified), replacing first-witness-only reliance; regression checked by verifier/checker/tests.
