# Stage 5 Status

Status: complete Stage-5 implementation; `check_stage5.py --json` PASS from repository root and `/tmp` with Stage-1–4 checkers green; Stage-5 pytest contract passed; independent verifier PASS with raw recomputation and 100/109 distinct tamper probes rejected; `Stage5GeneralMonotonicity.lean` compiles rc=0 standard axioms only.

- General conditions: 256 library masks (restoring all `[1,2,4,64,128]`), 25 conditions (2 theorem/21 counterexample/2 open with witnesses); 50,625 stochastic kernels counts 2025/6525/900/43200/4864/735 and support-invariance 0; 50,625 async relations counts 2025/6525/14400/43200/4864/735; async schedule 32,128 systems, 13 points, failure counts 65/65/34/65/46/56, 5 restrictions all open.
- Adaptive5: 36 cases, 4 structural classes, control languages all_words/no_11/no_00 12 each; 6 policies all zero in-class wrong; noise ambiguous cells 483, min budget for Bayes bound ≤1/100 = 19; 4 non-identifiability pairs, 4 intervention-separating certificates, partial-control gated certificate, raw traces/budgets/predictions/abstentions stored.
- Full Lean enumeration: 12 classes, 18,688 maps, property counts 6442/13418/6650/9690/10286/8484, bitset proof; general conditions/support/randomized/intervention/partial-control/noise/lower-bound theorems.
- Preservation: root claims and prior artifacts preserved; living docs/Stage1–5 manifests refreshed; 3 Stage-5 SVGs; discoveries note `.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-5.md`.
