# Round 35 Status

Status: complete candidate; final independent adversarial audit persisted and hashed; checker/gates pass.

- Baseline: approved Round-34 `99ff65a`; additive nested lane only; root `claims.tsv` unchanged.
- Lane: `experiments/round26_round32/round33/round34/round35/`.
- Key outcomes: 150 retained specs from 243 reassignments; 1182 layouts; static/refined/unrestricted/lossless = 1182/937/861/825; separation counts 321/245/76/36; budget-level static-without-lossless absence count 0; regression 5/loss1 vs 6/28; Lean 3 public theorems standard axioms.
- Verification: Round-35 checker PASS; 17/17 certificate tamper mutations rejected; Round-34 binding layer 10/10 mutations rejected; preserved Round-26–34 checkers PASS; quick gate at code commit `b64e843` passed 4814 tests/433 files, theorem_count=180 overall=PASS, manifests verified.
- P1 review correction applied: R35TRN-05/manuscript now report 299 exact-profile non-lossless layouts at (3,3) (831 static minus 532 lossless), with 263 no-unrestricted and 36 unrestricted-but-not-lossless.
