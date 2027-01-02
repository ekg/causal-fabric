# R3 — Repaired Blinded Generativity Classification (Wave 4)

Executed 22-minute repaired version of the Wave-3 R1 falsification suite. No commit; no physical-spacetime, curvature or agency claim. Prereg SHA-256 `9a28a304c3d92d53…` (full hash in `results.json`), frozen before the held-out 510xxx run (DEV seed only for engineering: 520xxx).

## Files

- `PREREGISTRATION.md` — frozen schema, families, seeds (out-of-sample `510001..510020`), axes, bands, and pre-reveal DEV-only amendments note.
- `generator.py` — only module with family/seed/rule truth; emits public records containing only `{"format":"blind_binary_transcript_v1","tokens":[256 bits]}`.
- `observer.py` — blind feature extraction + non-saturating variable-order context predictor (unbounded table, max order 32, α=0.02); never imports generator.
- `evaluator.py` — frozen bands, scalars, baselines, ideal-observer comparison, misses.
- `run_experiment.py` — orchestration, blinding checks, shuffled-token control, writes `results.json`.
- `tests/test_r3_generativity_blind.py` — 8 DEV-seed tests.
- `results.json` — full per-family/axis/gadget results.

Run: `python3 experiments/computation_as_spacetime/wave4/R3_generativity_blind/run_experiment.py` (~14 s; 1,300 records + 60 shuffled + 200 random baselines).
Tests: `python3 -m pytest -q experiments/computation_as_spacetime/wave4/R3_generativity_blind/tests/test_r3_generativity_blind.py` (8 passed).

## Design

New held-out families: positives `POS-ACCUM-XOR/ROT/CMP` (new block types constructed from recent earlier types, one new type at blocks 4,8,12,16,24); controls `NEG-2CYC`, `NEG-DUP`, `NEG-NOISE`, `NEG-FSM`, `NEG-TOWER` (preprogrammed fixed 15-node XOR tree), `NEG-REPAIR` (corruption + exact repair copy), two sterile gadgets (`alt`, `noise`) and gadget inflation `k∈{1,2,4}` of positives and controls. All records identical schema/length (256 tokens, 562-byte JSON).

Multi-axis certificate `C = (a1_new_late≥0.0625) ∧ (a2_incorporation≥0.25) ∧ (a4_nonperiodic=1)`. Axis 3 persistence is diagnostic. Observer-relative G2 (axis 5) is separate: non-saturating context predictor, cumulative novelty at t=64, common-window `[160,256)` learnability (`>0.20` nats); O_ideal is generator-aware (loss 0 deterministic, ln2 on noise).

## Headline results (held-out)

- **Certificate C:** positives 60/60, sterile controls 0/120, BA=1.0 (Wilson 95% [0.9791,1.0]), permutation p=0.001. Per family: all three positives 20/20; all six controls 0/20.
- **Scalar insufficiency (B4 passes):** axis1 alone BA 0.917 (accepts NOISE 20/20); axis2 alone BA 0.896 (accepts TOWER 20/20, REPAIR 5/20); axis4 alone BA 0.833 (accepts NOISE 20/20, REPAIR 20/20); axis5 alone BA 0.679 (accepts TOWER 20/20, DUP 15/20); equal-weight sum of axes 1,2,4 at threshold 1.5 BA 0.908 (accepts NOISE 20/20).
- **Blinding (B5 passes):** forbidden metadata violations 0, schema variation 0, wrapper metadata classifier BA 0.50 (all features constant), shuffled-token positive certificate acceptance 1/60 (0.0167).
- **Baselines (B6 passes):** fair-coin 200 draws false accept 0 (Wilson upper 0.0188); majority baseline 0.50.
- **Observer-relative G2 (B3 MISSED):** O_ideal G2 0/20 everywhere; learner G2: XOR 13/20, ROT 13/20, CMP 17/20, TOWER 20/20 (disagreement 20/20), NOISE 6/20, DUP 15/20, REPAIR 2/20. Misses: positive learner G2 below 18/20 each; NOISE false learnability above 2/20; positive disagreement below 18/20. Non-saturation: predictor state strictly grows 256 vs 128 tokens on positives (all 60), never shrinks on any main record.
- **Gadget inflation (B7 MISSED):** sterile gadgets alone 0/40; inflated positives 20/20 in every family/k/gadget; but inflated controls become accepted: TOWER 39/40 at each k, REPAIR 9/40, FSM 3/40, NOISE 1/40 at k=4. Mean axis increases: `a1_new_late +0.125` (gadget adds a late first-occurrence block), `a2 −0.149`, `a4 0.0`, `a5_G2 −0.25`. This is a genuine boundary finding: appending a single inert novel block at the end both satisfies the late-novelty axis and breaks block periodicity, so the structural certificate is not robust to foreign appended gadgets.

## Honest misses / interpretation

1. B3 fails: the corrected non-saturating predictor still gives false learnability on 6/20 noise transients and only 13-17/20 on positives; the observer-relative test remains fragile under finite windows even though ideal/learner divergence on TOWER is 20/20.
2. B7 fails: the multi-axis certificate can be inflated by appending a sterile gadget block; disjoint-union-like append is not invariant for axes 1 and 4. The gadget-inflation control therefore refutes certificate robustness, not just the scalar claim.
3. Certificate separation (B1/B2/B4/B6) and blinding (B5) pass on held-out families/seeds, but no unbounded G1 claim is made from 256-token transients.
4. Prior art verified this pass: Hughes et al. (2024) arXiv:2406.04268v1 §2.1 HTML read (novelty `∀t∀T>t∃T'>T: E[ℓ(t,T')]>E[ℓ(t,T)]`; learnability `∀T∀t<T∀T>t'>t: E[ℓ(t',T)]<E[ℓ(t,T)]`). Banzhaf et al. (2016) DOI 10.1007/s12064-016-0229-7 search metadata only this pass; primary locators carried from `FALSIFICATION_PROGRAM_WAVE2.md` §7. No novelty claim.
