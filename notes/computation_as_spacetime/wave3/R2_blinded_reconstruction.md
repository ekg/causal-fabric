# R2 — Blinded Reconstruction (Wave 3)

*Experiment: `experiments/computation_as_spacetime/wave3/R2_blinded/`. Pre-registration frozen before evaluation (`PREREGISTRATION.md`, SHA-256 `a85a4008bce09c5e9af432e6c2ae25d9c422a46f328a6898533ab13b5cd248bd`). No commit.*

## Orientation record (per `DIRECTION.md`)

- **Question.** What can be reconstructed from an unlabelled local causal fabric alone — effective dependency arity, candidate persistent objects, dimension class, temporal-arrow identifiability — when the observer sees one realized orbit and no family/rule/seed/coordinate/rank metadata?
- **Alternatives / assumptions.** Ordered local ports are supplied local structure; arrow target is identifiability, not a hidden global flip; rule-level ground truth can diverge from realized-orbit minimal arity; three rule families and explicit controls; richer orbits and larger fabrics than Wave-2 L5; new asynchronous/reversing families and a separately reported edge-reversed presentation.
- **Advance / boundary / failure.** Advance: preregistered larger-n replication on held-out seeds, exact orbit-consistency identifiability analysis, random-guessing baselines, and metadata-leak checks. Boundary: rule arity is recoverable when the realized orbit pins it down (112/112) and fails under downward collapse (0/45); reversed-presentation arrow identification fails below a majority baseline; label-shuffle object accuracy is prevalence-confounded. Failure avoided: no threshold tuning, no leakage, no promotion of L5's exploratory post-hoc number.
- **Avoiding proxy progress.** Accuracy is not treated as progress; the load-bearing points are the identifiability boundary, control behavior, guessing baselines, and explicit misses.
- **Unresolved.** Ordered-port dependence; role-sorted arrow truth; generator-threshold object truth; whether richer asynchronous schedules improve constraint-family arity; robust reversed-presentation reconstruction.

## Legacy L5 status (reported, not re-scored)

Wave-2 L5 missed its preregistered structured effective-arity band (predicted ≥0.65; observed **0.5132**; overall **0.4674**). L5's localized-orbit **31/38 = 0.816** was computed post hoc and is explicitly exploratory in L5 `results.json`; **it is not promoted** and is not used as an R2 estimate. L5's negative-control boundaries (duplication constant-label arity 0/4; noise unresolved 0/8) are retained and re-tested.

## Frozen R2 design

384 examples on new seeds (`96001–96012`, `97001–97024`, disjoint from L5). Main 356, reversed block 28. Core structured 304: CA rules {0,204,170,90,60,150,110} ×4 orbits×4 reps; async {set1,toggle,xor_pair,and_pair,maj3,xor3} ×4×4; constraint {const_set1,copy_left,xor_sides,and_sides,majority,xor_all} ×4×4. Orbits: uniform, single defect, two defects, sparse Bernoulli(0.25). CA `N=12,T=7`; async/constraint `N=12,steps=64`. New: `ca_reversible` (reversible pair swap) 16, `async_swap` (asynchronous pair swap) 16, `reversed_presentation` 28 (CA edges reversed, role-sorted ports). Controls: period-2 4, duplication 4, noise 12. Observer decision logic copied unchanged from L5 (no tuning); evaluator receives predictions + truth only. Full spec in `PREREGISTRATION.md` and `results.json`.

## Primary results

| Target | Main n=356 | Localized core n=228 (95% CI) |
|---|---:|---:|
| Effective arity | 0.6376 | **0.8026** [0.7461, 0.8491] |
| Object present | 0.9185 (balanced 0.9028) | 0.8816 (balanced 0.8738) |
| Dimension | 1.0000 | 1.0000 |
| Arrow | 0.9607 | 0.9386 [0.8996, 0.9631] |

Localized arity: CA **1.0000**, async **0.7500**, constraint **0.6250**. Orbit-consistency split: identifiable **112/112 = 1.0000**; pooled underdetermined **71/116 = 0.6121**. Uniform-orbit arity **0.2105** (16/76). New families: `ca_reversible` and `async_swap` both arity 0.75 (four misses are uniform collapses), dimension 1.0, arrow 1.0; truth is `directional` on 12/16 asymmetric orbits and `ambiguous` only on uniform orbits under the inherited signed-offset role ordering. Reversed presentation: arrow accuracy **0.5714** (16/28), below majority class `reversed` (0.9643); 12/27 reversed-truth cases predicted `none`; original→reversed truth transitions `directional→reversed` 20, `ambiguous→reversed` 7, `ambiguous→ambiguous` 1; original-vs-reversed prediction invariance **0.0357**.

## Pre-registered misses (bands unchanged)

1. **Underdetermined arity split ≤0.50 predicted → 0.6121 observed (71/116).** Exploratory post-hoc split: 45 downward collapses (accuracy 0.0) + 71 upward-only extensions (accuracy 1.0); the min-arity estimator returns rule arity unless a lower consistent arity exists. Labelled exploratory in `results.json`; not promoted.
2. **Uniform arity ≤0.20 predicted → 0.2105 observed (16/76),** marginal miss by one example.
3. **`ca_reversible` predicted-ambiguous ≥70% predicted → 25% observed (4/16),** because truth itself is directional on non-uniform orbits; arrow accuracy 1.0. Prediction was wrong about the truth class.
4. **Reversed presentation arrow accuracy ≥0.70 predicted → 0.5714 observed;** invariance ≥0.50 predicted → 0.0357 observed.
5. **Label-shuffle object accuracy ≤0.65 predicted → 0.7851 observed (balanced 0.7886).** Exploratory diagnosis: label shuffle preserves per-example binary label counts, and object truth is partly a prevalence/threshold criterion (134 False / 94 True); confounded, not evidence objects survive label destruction.

All other preregistered bands passed: object, dimension, core arrow, `async_swap` arity/arrow, control behavior, random-guessing comparisons, zero forbidden metadata/text leaks, 100% id-permutation and event-order invariance, label-shuffle arity 0.0.

## Random-guessing baselines and controls

Per Petersen (2025, PMLR 286:3465–3479, Sec. 6 p. 3470 simulation protocol; Table 3 p. 3468 for skeleton expectations), `results.json` reports analytic uniform chance, majority class, and B=2000 uniform-guess and label-prior permutation baselines with one-sided empirical p-values. Localized arity 0.8026 vs uniform 95% [0.1491, 0.2500] and label-prior [0.1842, 0.2939] (p=0.0005); localized arrow 0.9386 vs label-prior [0.8333, 0.8684] (p=0.0005); object 0.8816 > majority 0.5877. Dimension is prevalence-dominated (core majority 1.0) and claimed without skill. Reversed arrow 0.5714 is below its majority 0.9643. Controls: period-2 4/4 all targets; duplication object/dim/arrow 4/4, arity 0/4 (constant-label boundary); noise arity unresolved 12/12 (false nonzero claims 0), dimension `none` 12/12, arrow `none` 12/12, object false positives 1/12; false directional calls 0.

## Blinding / metadata checks (stronger than L5)

Forbidden metadata violations 0/384; forbidden-text scan (keys + all rule-name tokens) 0/384; id-permutation invariance 384/384; event-order invariance 384/384; label-shuffle diagnostic on 228 localized core examples: arity 0.0 (passes), object 0.7851 (miss, prevalence-confounded), dimension/arrow 0.0088 (shows dimension accuracy is label-dependent despite declared-family truth). Permutation checks recorded in `results.json`.

## Evidence / validation

- `python3 experiments/computation_as_spacetime/wave3/R2_blinded/run_experiment.py` → exit 0, deterministic `results.json`; prereg SHA-256 `a85a4008…48bd`.
- `python3 -m pytest -q experiments/computation_as_spacetime/wave3/R2_blinded/tests/test_r2_blinded.py` → **9 passed** (schema/no leaks, observer blindness and id/order invariance, determinism, arity/consistency sanity, control truths, evaluator totals/baselines, dataset counts/seed disjointness, results/prereg integrity).
- Primary literature verified from full PDF: Petersen (2025), UAI 2025, PMLR **286**:3465–3479, https://proceedings.mlr.press/v286/petersen25a.html (Sec. 3 pp. 3467–3468 exact `TP ~ HyperGeom(m_max,m_true,m_est)`; Table 3 p. 3468; Sec. 5 p. 3469 exact fit test; Sec. 6 p. 3470 simulation-based negative-control pipeline with empirical one-sided p-values). We use the Sec. 6 simulation protocol for classification targets; no exact-hypergeometric transfer claimed. No novelty claim. L5 `results.json` SHA-256 `d4101af8…` audited only as legacy record.

## Residual risks

1. Ordered ports strong supplied interface.
2. Arrow truth's signed-offset role sorting makes globally reversible swap `directional` on asymmetric orbits and makes identifiability non-invariant under naive edge reversal.
3. Object ground truth and observer heuristic share prevalence thresholds; label-shuffle check cannot certify object detection.
4. Dimension target is declared family class and prevalence-dominated; not recovered spatial dimension.
5. Finite sample (384 examples; 4 replicate seeds); no claim beyond the declared rule/fabric laboratory.
