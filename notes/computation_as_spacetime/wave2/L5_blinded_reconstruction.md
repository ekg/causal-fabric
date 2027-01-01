# L5 — Blinded Generation–Reconstruction–Evaluation (Wave 2 laboratory)

*Experiment: `experiments/computation_as_spacetime/wave2/L5_blinded/`. Pre-registration frozen before evaluation (`PREREGISTRATION.md`, SHA-256 `fb60c85ab598dabc…`). No commit.*

## Orientation record (per `DIRECTION.md`)

- **Question.** From a serialized unlabelled causal fabric alone (anonymous events, binary labels, ordered local predecessor interface; no family, rule, coordinate, timestamp or rank), what is reconstructible about effective dependency, persistent objects, dimension and temporal-arrow identifiability?
- **Alternatives / assumptions.** Ordered local input ports are declared local structure, not global coordinate metadata; serialized causal direction is not randomly flipped, so “arrow” means identifiability (whether the reverse also admits a deterministic local read-out). Three rule families (synchronous ECA, asynchronous local rewriting, constraint-network local propagation) plus negative controls (period-2 chains, pure duplication trees, random-label DAGs). Effective dependency is rule-level essential arity; syntactic fan-in and realized correlation are separated.
- **Advance / boundary / failure.** Advance: blinded pipeline with strict generator/observer/evaluator separation, frozen seeds, pre-registered decision rules and explicit controls. Boundary: uniform/collapsed orbits make rule-level effective arity unidentifiable (constant labels are consistent with any collapsed rule); ordered ports are a strong supplied interface; reverse side chirality is not recoverable by the observer's structural port orderings. Failure avoided: no metadata leak (`forbidden_metadata_violations: []`), no post-hoc threshold changes; the preregistered arity prediction was missed and is reported as such.
- **Avoiding proxy progress.** The accuracy table is not treated as conceptual progress; the load-bearing observations are the realized-neighbourhood under-determination and the control behaviour. Unresolved: reconstruction without ordered ports, richer orbits, random-guessing baselines (Petersen 2025), and whether object ground truth can be defined without generator thresholds.

## Results (n=92; frozen held-out seeds; full tables in `results.json`)

- Effective arity: **0.4674** overall (structured 0.5132; controls 0.2500). **Missed** pre-registered ≥0.65 structured prediction. Diagnosis: uniform seeds yield constant labels (observer correctly reports arity 0, wrong for rule-level truth); post-hoc localized-orbit accuracy is 31/38 = 0.816 (CA 14/14, async 9/12, constraint 8/12). `maj3`/`majority` realized orbits look center-only (4 cases, truth 3→pred 1); AND rules collapse (truth 2→pred 0); duplication all-1 labels look constant (truth 1→pred 0); all noise controls are `unresolved` (truth 0), with no false nonzero arity claims.
- Object present: **0.9348** (balanced 0.9420); 5 false positives, 1 false negative.
- Dimension: **0.9891**; all structured `1+1`, `0+1`, `branching` correct; one noise example predicted `1+1`.
- Arrow: **0.9565**; ambiguous controls 8/8 correct, noise `none` 8/8, no false directional calls; errors concentrated on rule 170 localized (truth ambiguous→pred directional) and two async cases.
- Negative controls: period-2 4/4 all targets; duplication arity 0/4 (constant-label boundary), others 4/4; noise arity 0/8 (all unresolved), object 7/8, dimension 7/8, arrow 8/8.

## Validation / evidence

- `python3 …/run_experiment.py` → `results.json`; prereg SHA-256 recorded before evaluation; blinding violation list empty.
- `pytest …/tests/test_l5_blinded.py` → 9 passed (public schema, metadata leakage, observer blindness, determinism, arity sanity, control truths, evaluator totals, prereg hash).
- Primary-source check: Petersen (2025), PMLR 286:3465–3479, https://proceedings.mlr.press/v286/petersen25a.html (negative controls/random-guessing baseline; our design lacks exact random-guessing distributions); Arrighi & Dowek (2012), arXiv:1202.1098v3, https://arxiv.org/abs/1202.1098 (causal graph dynamics; background only). Wave-1 `F1-ca-rule-reconstruction.md` anticipates realized-neighbourhood under-determination. No novelty claim.
