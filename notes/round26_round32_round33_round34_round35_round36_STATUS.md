# Round 36 Status

Status: complete candidate; independent adversarial audits including new concrete-semantic Lean proof; final gate logs and manifest hashes finalized after final audit.

- Baseline approved Round-35 `5805795`; additive nested lane only; root `claims.tsv` unchanged.
- Lane: `experiments/round26_round32/round33/round34/round35/round36/`.
- Results: 1182 layouts; w0/w1/w2 = 937/835/833; 825 lossless preserved; 321 operational-impossible all rejected at w1; 36 unrestricted-only reduced to 8 at w2; 102 w1 strict improvements; 2 w2 strict improvements; convergence max rounds 2/4; Lean 5 public theorems.
- Verification: Round-36 checker PASS; 20/20 certificate tamper mutations rejected; preserved Round-26–35 gates PASS; quick-gate log persisted; final independent adversarial audit persisted (P1/P2 findings resolved: manifest/gate finalization, 15-branch manuscript count, replay-derived witness supports, complete-search exclusion replay, absence flags, trace round/domain checks, real subassignment tamper target).
- Final independent audited substantive code commit: `e32590d`; subsequent verifier/manuscript/bookkeeping edits documented in audit and final report hashed.

- Final quick gate at commit `ce6c5a8`: exit 0, 4814 passed across 433 files in 471.3s (jobs=16), theorem_count=180 overall=PASS, manifests verified; log persisted at `notes/round26_round32_round33_round34_round35_round36_quick_gate.txt`. New checker and contract tests pass; clean pushed tree.
