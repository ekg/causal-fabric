# Stage 4 Status

Status: complete Stage-4 implementation; `check_stage4.py --json` PASS from repository root and `/tmp` with Stage-1–3 checkers green; Stage-4 pytest contract passed; independent verifier PASS with raw-definition recomputation and 58/58 distinct tamper probes rejected; `Stage4Monotonicity.lean` compiles rc=0 standard axioms only.

- Monotonicity: base 20 points/28,034 instances (failure counts 134/134/105/134/134/126; statuses 6 necessary/0 sufficient/60 open); separated bandwidth 13 points (37/37/27/37/37/33; 0/0/42); stochastic 2 points (3 each; 0/0/12); async 4 points (9/9/3/9/9/9; 1/1/22).
- Bridge: 12 Stage-2 classes, total 18,688, 8^k formula, coverage ok, concrete state bounds 2≤2^1 and 3≤2^2; machine-checked in Lean.
- Adaptive4: 36 cases incl n=7/8, four structural classes (20/8/7/1), five policies zero in-class wrong; randomized policies 2, intervention policy 1; 4/4 non-identifiability and 4/4 intervention-separating certificates; raw traces/budgets/predictions/abstentions stored.
- Verification/preservation: 58 tamper probes; raw hidden tamper with refreshed manifest rejected; Stage-2 boundary SVG corrected; living docs and Stage1-4 manifests refreshed; root claims preserved.
