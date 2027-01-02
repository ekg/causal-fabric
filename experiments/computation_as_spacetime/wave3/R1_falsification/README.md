# R1 — Generativity Falsification Suite (Wave 3)

Executed finite falsification test adapted from `notes/computation_as_spacetime/wave2/FALSIFICATION_PROGRAM_WAVE2.md` §5 (H-GEN-D, H-GEN-F, H-GEN-O) and Wave-3 priorities 1/8. No commit; no physical-spacetime/curvature/agency claim.

## Files

- `PREREGISTRATION.md` — frozen design (SHA-256 `c27ef11cbf10cf44…`, recorded in `results.json`).
- `generator.py` — only module with family/seed/rule truth; emits opaque public records.
- `observer.py` — receives public records only; computes `P(H)`, scalars `S1–S12`, transcript + 52-state bounded observer losses.
- `evaluator.py` — receives observer outputs + truth + aux (gadget/blinding); never imports generator.
- `run_experiment.py` — orchestration, prereg hash, blinding checks, writes `results.json`.
- `tests/test_r1_falsification.py` — 8 tests on DEV seeds.
- `results.json` — all per-family metrics, scalar table, gadget inflation, baselines, blind diagnostic, misses.

Run: `python3 experiments/computation_as_spacetime/wave3/R1_falsification/run_experiment.py` (~4.6 s).
Tests: `python3 -m pytest -q experiments/computation_as_spacetime/wave3/R1_falsification/tests/test_r1_falsification.py` (8 passed).

## Headline results (n = 40 held-out seeds per family; 480 fabrics; H ∈ {4,6,8,10,12})

- **Composite certificate** `C = (slope≥0.9) ∧ (N_types(H)≥H) ∧ (I_inc≥0.9) ∧ (C_ess=1.0)`:
  - Positives accepted 40/40 each (`POS-C8`, `POS-VN`, `POS-GENRAF`); all 8 sterile controls 0/40 accepted; BA = 1.0 (Wilson lower 0.9913).
  - Boundary `NEG-TOWER` accepted 40/40 — as pre-registered, finite `h_⊏` cannot separate a preprogrammed tower.
- **H-GEN-D verdict: `refuted` by pre-registered scalar rule.** Scalar `S8` (total gate-table size along deepest chain) has BA 1.0 on controls and `max |ΔS| = 0.0` under gadget inflation (disjoint union leaves a longest chain unchanged). `S6` (compressed length) also separates controls (BA 1.0) but fails gadget inflation (`ΔS = 1.044`). All other scalars fail at least one control. So the suite does **not** support "no scalar"; `S8` functions as a chain-complexity scalar on this construction. It does not certify generativity (it accepts the tower and ignores incorporation semantics beyond the chain proxy).
- **H-GEN-F verdict: `supported`.** For every sterile finite-resource control: `h_⊏ ≤ N_types+1` in 40/40 seeds at all horizons, `h ≥ N_types+2` violations 0, slope after H=8 ≤0.1 in 40/40; all positives have slope ≥0.9 and `N_types(H)≥H` in 40/40. Finite alphabet bounds (256 types) mean open-resource positives saturate in principle; not tested past H=12.
- **H-GEN-O verdict: `refuted` (degenerate adaptation failure).** Ideal observer novelty fail 40/40 for tower and enum (loss 0). Bounded observer: noise passes novelty 16/40 and fails learnability 40/40; C8 bounded novelty 17/40, learnability **0/40**, G2 0/40; tower bounded novelty/learnability/G2 0/40. The pre-registered finite-window learnability criterion (`≥90%` of all nested triples improve by `δ=0.05`) fails for every family because after predictor saturation longer prefixes no longer reduce average loss; therefore tower and C8 receive identical verdicts in 40/40 and the formal refutation fires, but it is an artifact of the finite-window quantifier adaptation, not evidence of observer-independence of G2.
- **Gadget inflation:** disjoint-union `h_⊏` invariance held for all `k ∈ {1,2,4,8,16}` and both gadgets (0 violations).
- **Blinding:** forbidden-metadata violations `[]`; metadata-only nearest-centroid classifier BA = **0.9938** (>0.60 acceptance threshold) on features `n_modules, n_edges, max_depth, raw_type_count, S5, S6, slope`. The strict module separation holds, but record-level metadata leaks positive/sterile class; this is a pre-registered **blinding failure** and a residual risk for any claim that the observer was informationally blind to family class.
- **Random baselines:** fair-coin composite BA mean 0.500 (95% range 0.398–0.602); majority baseline 0.500. Exact binomial/Wilson interval recorded.

## Honest misses / redirect

1. `S8` survives controls + gadget inflation → scalar claim restricted; it is a longest-chain/gate-complexity scalar, not a generativity certificate, and accepts the preprogrammed tower. Record in historical record.
2. H-GEN-O bounds are not established by this run: the finite-window learnability definition is too strong for a saturating 52-state predictor; novelty/learnability pass counts are reported as misses. A revised operationalization (e.g. per-window improvement conditioned on non-saturated prefixes) would need a new pre-registration.
3. Metadata classifier BA > 0.60: blinding acceptance fails; regenerate with matched event counts/compression or restrict claims to the declared local interface.
4. Computation-only positives (`POS-IUCA`, `POS-R110`) and the geometry/effective/observer/class hypotheses are deferred.

## Prior-art note

Hughes et al. (2024, §2.1) formal definition verified from the arXiv HTML (`arXiv:2406.04268`): novelty `∀t∀T>t ∃T'>T: E[ℓ(t,T')] > E[ℓ(t,T)]`; learnability `∀T∀t<T∀T>t'>t: E[ℓ(t',T)] < E[ℓ(t,T)]`. This suite's `δ_loss` and finite-window pass fractions are an adaptation, not the original quantifiers. Banzhaf et al. (2016) search metadata only in this pass (see PREREGISTRATION §5). Wave-2/FALSIFICATION_PROGRAM_WAVE2.md is the direct internal design source. No novelty claim is made.
