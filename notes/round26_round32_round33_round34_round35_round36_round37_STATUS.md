# Round 37 Status

Status: complete; arbitrary-width results, constructive Lean proof, independent audits, quick gate and manifest hashes finalized.

- Baseline approved Round-36 `ddfcf32`; additive nested lane only; root `claims.tsv` unchanged; Round-36 Lean file preserved byte-identically (new Round-37 Lean file self-contained).
- Lane: `experiments/round26_round32/round33/round34/round35/round36/round37/`.
- Results: baseline 937/835/833 reproduced; eight width-2 unrestricted-only survivors D14 all pass width3 (470 survivors) and reject width4 (3506 candidates, 1382 nonviable, 8 rounds) => least rejecting width 4, no full-width survivors; 825 checked full-width lossless total assignments/networks; least benchmark-sufficient width 4 with counts 937/835/833/833/825; 27/27 tamper rejected.
- Lean: self-contained `CausalArbitraryWidth.lean` 15 public theorems (10 inherited + 5 new arbitrary-width/full-width constructive), standard axioms only, compile rc=0.
- Finalization: independent adversarial reports (initial/final/final2/final3) persisted and hashed; quick-gate log at code commit c70ffbe (4814 passed/433 files, 237.0s; theorem_count=180 overall=PASS; manifests verified); stage-5 discoveries written; 27/27 tamper; checker PASS; clean pushed tree.
- Final3 report confirms all final2 P2s resolved; remaining P2 is a report-only dead verifier branch relying on earlier tree detail comparison, non-blocking.
