# Stage 3 Adversarial Review

- All-n formulas independently recomputed BFS n=3..6; guarded formula mismatch gate->0 corrected; dead shortcut gap n-2 and words [1..n-1] verified.
- Birth-death exact Fraction solves verified against closed form for all 12 models incl r=q,q=0,r=0; nondet graph criterion exact on 18 models; cycles/dead traps recorded.
- Continuous lab: heldout ho_direct_jump initially aliased BD_m (ratio1); changed transition rows to nonconstant delta ratios so exact out-of-class detection; 2/2 detected, zero confident wrong, no behaviorally out-of-class confident predictions; nonidentifiability cert bd_case0/1 exact.
- Lean rc0 standard axioms only; no forbidden tokens; 5 general theorems; quantitative gap proof check.
- Verifier 205/205 tamper probes rejected coverage5/92/26/54/28 categories72/10/12/60/5/4; pytest5/5; check_stage3 root/tmp; prior Stage1+2 byte identity/cascade preserved.
