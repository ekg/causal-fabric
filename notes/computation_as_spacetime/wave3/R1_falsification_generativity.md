# R1 — Generativity Falsification (Wave 3): Executed Note

*Companion to `experiments/computation_as_spacetime/wave3/R1_falsification/`. Pre-registration SHA-256 `c27ef11cbf10cf44…` (full hash in `results.json`). No commit.*

## Orientation record (per `DIRECTION.md`)

- **Question.** Does constructional generativity admit a non-scalar finite certificate that survives period-2, duplication, noise, finite-state, neutral-drift, repair and conflict controls, or can a scalar or preprogrammed tower mimic it?
- **Alternatives / assumptions.** (i) Finite operational proxy: module truth tables on 8 three-bit probes (256 types); strict extension requires a new type, a parent, and an essential ablation. (ii) Every fabric has a finite alphabet, so positives at H≤12 are finite-horizon witnesses, not G1. (iii) G2 adapted from Hughes et al. (2024) with δ=0.05 and finite-window pass fractions. (iv) Preprogrammed tower is a boundary, not a sterile negative.
- **Advance / boundary / failure.** The composite `(slope, N_types, I_inc, C_ess)` separated 3 positives (120/120 seeds) from 8 sterile controls (0/320 false accepts), while accepting the tower 40/40 as expected. Boundary: finite-state controls obey `h ≤ N_types+1` with zero violations. Failure: scalar `S8` survives controls and gadget inflation; metadata classifier BA 0.9938; G2 learnability adaptation fails for every family.
- **Unresolved / redirect.** Is `S8` merely a renamed constructional-chain measure (so the "no scalar" claim needs narrowing rather than abandonment)? Can a blind record be built whose metadata does not reveal class? Can G2 be operationalized without the saturating-prefix artifact? These redirect the next Wave-3 cycle.

## Executed results

| Hypothesis | Verdict | Key evidence |
|---|---|---|
| H-GEN-D | refuted (scalar rule) | composite BA 1.0, CI low 0.9913; control FP 0; S8 BA 1.0 and ΔS=0.0; S6 BA 1.0 but ΔS=1.044 |
| H-GEN-F | supported | all 8 sterile: `h≤N_types+1` 40/40, `h≥N_types+2` 0, slope-after-8 ≤0.1 40/40; positives slope≥0.9 40/40 |
| H-GEN-O | refuted (degenerate adaptation) | ideal novelty fail 40/40; bounded C8 learnability 0/40; tower bounded G2 0/40; noise novelty 16/40, learnability fail 40/40 |

Random baselines: fair-coin composite BA mean 0.500 (q025 0.398, q975 0.602). Gadget disjoint-union `h` violations: none. Forbidden-metadata violations: none. Blinding metadata classifier BA: 0.9938 (acceptance fails at 0.60).

## Prior-art check

- Hughes et al. (2024), ICML/PMLR 235, `arXiv:2406.04268`, §2.1 HTML read: novelty `∀t∀T>t∃T'>T`, learnability `∀T∀t<T∀T>t'>t`. Our δ_loss/finite-window fractions are a declared adaptation.
- Banzhaf et al. (2016), *Theory in Biosciences* 135:131–161: search metadata only in this pass (carried Wave-2 locators in `FALSIFICATION_PROGRAM_WAVE2.md` §7).
- No novelty claim; the contribution is execution plus honest misses.

## Historical record of misses

1. `S8` passes controls + gadget inflation, accepting the preprogrammed tower: the Wave-2 "every scalar fails" prediction is not supported for `S8` on this suite. `S8` is a chain/complexity proxy, not a certificate.
2. H-GEN-O's pre-registered learnability quantifier (`≥90%` of nested triples improve) is unsatisfiable for a saturating 52-state predictor; the observed refutation is degenerate and must not be read as establishing observer-independence of G2.
3. Metadata-only classifier exceeds the blinding threshold; record-level cardinality/compression leaks class despite clean local-interface separation.
