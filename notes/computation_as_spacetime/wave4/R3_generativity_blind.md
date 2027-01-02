# R3 — Generativity Blind Repair (Wave 4): Executed Note

*Companion to `experiments/computation_as_spacetime/wave4/R3_generativity_blind/`. Prereg SHA-256 `9a28a304c3d92d53…` (full hash in `results.json`). No commit; no other edits.*

## Orientation record (per `DIRECTION.md`)

- **Question.** Can a repaired, genuinely blind classification separate constructional accumulation from 2-cycle, duplication, noise, finite-state, preprogrammed-tower, repair/redundancy and gadget-inflation controls, with a non-scalar multi-axis certificate and a corrected non-saturating observer-relative G2 test?
- **Alternatives / assumptions.** Records are only 256-bit transcripts (identical schema/length); all structure must be read from token behavior. Held-out seeds `510001..510020`, new families not used in Wave-3 R1. Observer is a declared non-saturating variable-order context model (unbounded table, order ≤32, α=0.02), not a canonical observer. Positive construction uses recent types only; axis-2 operands restricted to 3 recent types to remove a byte-saturation artifact. Pre-reveal DEV-only changes (certificate = axes 1,2,4; axis-5 reported separately; learn δ=0.20 on common window) are recorded in the prereg note.
- **Advance / boundary / failure.** Repaired blinding passes (BA 0.50 wrapper classifier, 0 leakage, shuffle acceptance 0.0167) and the 3-axis certificate separates 60/60 positives from 0/120 controls (BA 1.0). Boundary failures: (i) O_learn G2 still fragile — 13-17/20 positives and 6/20 noise false learnability, though TOWER learner/ideal disagreement is 20/20; (ii) gadget inflation defeats the structural certificate: one appended inert novel block raises `a1_new_late` by 0.125 and breaks periodicity, accepting TOWER 39/40, REPAIR 9/40, FSM 3/40.
- **Unresolved / redirect.** The non-scalar certificate as specified is not append-robust; a repair needs a definition of constructive accumulation that rejects a single foreign first-occurrence block (e.g., requiring type novelty across multiple horizons plus recurrence/lineage), and an observer-relative test with variance-controlled finite-window learnability. Finiteness (256 tokens) cannot establish G1.

## Executed results (held-out)

| Band | Verdict | Key evidence |
|---|---|---|
| B1 positives | pass | each family 20/20; aggregate 60/60 |
| B2 sterile controls | pass | each family 0/20; aggregate 0/120 |
| B3 observer G2 | **miss** | ideal 0/20 everywhere; learner: XOR 13, ROT 13, CMP 17, TOWER 20, NOISE 6, DUP 15, REPAIR 2; disclosure/disagreement per positive 13-17/20 |
| B4 non-scalar | pass | axis1 BA .917 (NOISE 20/20); axis2 .896 (TOWER 20/20, REPAIR 5); axis4 .833 (NOISE 20, REPAIR 20); axis5 .679 (TOWER 20, DUP 15); sum .908 (NOISE 20) |
| B5 blinding | pass | 0 forbidden metadata, 0 schema variation, metadata BA 0.50, shuffle acceptance 0.0167 |
| B6 baselines | pass | BA 1.0, Wilson lower 0.9791, perm p .001, fair-coin 0/200 (upper .0188), majority .50 |
| B7 gadget inflation | **miss** | sterile gadget 0/40; inflated positives 20/20 all cells; inflated controls TOWER 39/40 per k, REPAIR 9/40, FSM 3/40, NOISE 1/40 at k=4; mean Δa1 +0.125 |

Predictor non-saturation: state(256) > state(128) on 60/60 positives and never shrinks on any of 180 main records.

## Prior-art check (this pass)

- **Hughes, Dennis, Parker-Holder et al. (2024)**, "Position: Open-Endedness is Essential for Artificial Superhuman Intelligence", ICML 2024, PMLR 235; arXiv:2406.04268v1 HTML read: §2.1 "Formal Definition" — novelty `∀t∀T>t ∃T'>T: E[ℓ(t,T')] > E[ℓ(t,T)]`; learnability `∀T∀t<T∀T>t'>t: E[ℓ(t',T)] < E[ℓ(t,T)]`; open-ended iff both from an observer. Our finite-window/δ adaptation is declared, not the original quantifiers.
- **Banzhaf et al. (2016)**, "Defining and simulating open-ended novelty: requirements, guidelines, and challenges", *Theory in Biosciences* 135(3):131-161, DOI 10.1007/s12064-016-0229-7: search metadata read this pass; primary locators carried from Wave-2 `FALSIFICATION_PROGRAM_WAVE2.md` §7 (variation/open-ended event/system, model-relativity of novelty).
- No novelty claim; contribution is repaired execution and honest misses.

## Historical record of misses

1. `B3`: corrected non-saturating predictor still has noise false learnability (6/20) and positive learnability shortfall (13-17/20), so the observer-relative G2 band fails as pre-registered; TOWER disagreement 20/20 is the only strong part.
2. `B7`: gadget inflation converts sterile controls into certificate-accepted records (TOWER 39/40) via a late first-occurrence gadget block and periodicity break. The 3-axis structural certificate is therefore append-sensitive; any future claim of a non-scalar certificate must add a robustness/lineage axis and re-test.
3. Scalar insufficiency (B4) is supported only for the tested single-axis thresholds; it does not prove no scalar exists.
