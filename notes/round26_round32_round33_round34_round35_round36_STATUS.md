# Round 36 Status

Status: complete; concrete-semantic Lean proof audited; final reports, quick-gate log, checker, preserved gates and manifest hashes finalized.

- Baseline approved Round-35 `5805795`; additive nested lane only; root `claims.tsv` unchanged.
- Lane: `experiments/round26_round32/round33/round34/round35/round36/`.
- Results: 1182 layouts; w0/w1/w2 = 937/835/833; 825 lossless preserved; 321 operational-impossible all rejected at w1; 36 unrestricted-only reduced to 8 at w2; 102 w1 strict improvements; 2 w2 strict improvements; convergence max rounds 2/4; Lean 10 public theorems (5 generic + 5 concrete semantic).
- Verification: Round-36 checker PASS; 20/20 certificate tamper mutations rejected; preserved Round-26–35 gates PASS; quick-gate log persisted; final independent adversarial audit persisted (P1/P2 findings resolved: manifest/gate finalization, 15-branch manuscript count, replay-derived witness supports, complete-search exclusion replay, absence flags, trace round/domain checks, real subassignment tamper target).
- Final substantive code commit audited in final2: `5179e8f` (concrete Lean semantics); final quick gate recorded at that code commit; final doc/bookkeeping commit follows.

- Final quick gate at code commit `5179e8f`: exit 0, 4814 passed across 433 files in 237.9s (jobs=16), theorem_count=180 overall=PASS, manifests verified; log persisted at `notes/round26_round32_round33_round34_round35_round36_quick_gate.txt`. New checker and contract tests pass; clean pushed tree.
