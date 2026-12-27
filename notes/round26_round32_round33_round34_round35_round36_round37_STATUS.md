# Round 37 Status

Status: complete candidate; independent adversarial audit and final gate log persistence in progress.

- Baseline approved Round-36 `ddfcf32`; additive nested lane only; root `claims.tsv` unchanged; Round-36 Lean file preserved byte-identically (new Round-37 Lean file self-contained).
- Lane: `experiments/round26_round32/round33/round34/round35/round36/round37/`.
- Results: baseline 937/835/833 reproduced; eight width-2 unrestricted-only survivors D14 all pass width3 (470 survivors) and reject width4 (3506 candidates, 1382 nonviable, 8 rounds) => least rejecting width 4, no full-width survivors; 825 checked full-width lossless total assignments/networks; least benchmark-sufficient width 4 with counts 937/835/833/833/825; 25/25 tamper rejected.
- Lean: self-contained `CausalArbitraryWidth.lean` 15 public theorems (10 inherited + 5 new arbitrary-width/full-width constructive), standard axioms only, compile rc=0.
- Pending: persist independent adversarial audit report, final quick gate log, manifest hashes/status/audit updates, stage-5 discoveries note, final checker and clean pushed tree.
