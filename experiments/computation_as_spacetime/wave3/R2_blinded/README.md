# R2 — Blinded Reconstruction (Wave 3)

*Experiment: `experiments/computation_as_spacetime/wave3/R2_blinded/`. Pre-registration written before evaluation (`PREREGISTRATION.md`, SHA-256 `a85a4008bce09c5e…`). No commit.*

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

- **Conceptual question.** From a serialized unlabelled causal fabric alone (anonymous ids, binary labels, ordered local predecessor ports; no family, rule, seed, coordinate, timestamp, orbit or rank), what is reconstructible about effective dependency arity, persistent objects, dimension class and temporal-arrow identifiability — and what remains unidentifiable when a realized orbit collapses?
- **Alternatives / assumptions.** Ordered local ports are a supplied local interface, not a global coordinate. Arrow truth is *identifiability* (whether one or both orientations admit a deterministic local read-out), not a hidden global flip. Three core structured rule families (ECA, asynchronous local rewriting, constraint propagation) are compared against period-2, duplication and random-noise controls; two new asynchronous/reversing families (`ca_reversible`, `async_swap`) and a separately reported reversed-presentation control are added. Ground truth is rule-level, while the observer sees one realized orbit.
- **Advance / boundary / failure.** Advance: a genuinely preregistered, larger-n, held-out-seed replication with exact orbit-consistency identifiability analysis, random-guessing baselines and stronger blinding checks. Boundary: rule-level arity is recoverable exactly when the realized orbit pins down the essential arity (112/112), but collapses under downward-consistent orbits (0/45); the label-shuffle object check is prevalence-confounded; the reversed-presentation arrow task fails below the majority-class baseline. Failures avoided: no threshold tuning, no metadata leak, no promotion of L5's post-hoc number.
- **Avoiding proxy progress.** Accuracy is not treated as conceptual progress. The load-bearing observations are the orbit-identifiability boundary, the control behaviour, the random-guessing comparisons, and the negative results on reversed presentation and label-shuffle object validity.
- **Unresolved.** Ordered-port dependence and the role-sorted arrow truth; object truth remains generator-threshold-relative; reversed-presentation truth shows identifiability is not invariant under naive edge reversal; whether richer schedules close the async/constraint arity gap.

## Legacy Wave-2 L5 audit (historical record; not re-scored)

- L5 preregistered effective-arity band **missed**: structured accuracy **0.5132** (predicted ≥0.65), overall **0.4674**.
- L5's localized-orbit diagnostic **31/38 = 0.816** was computed *post hoc* and is explicitly exploratory in L5 `results.json`. **It is not promoted** to a Wave-3 estimate and is not used as an R2 result. R2 preregisters the localized analysis separately on new seeds/fabrics.
- L5 controls retained: duplication arity 0/4 (constant-label boundary), noise arity 0/8 unresolved, period-2 all four targets correct.

## Frozen R2 design (evaluated once)

- **Held-out seeds:** structured masters `97001–97004`; controls `97011–97024`, `96001–96012`; disjoint from L5's `91xxx/92xxx/93xxx`.
- **Larger fabrics:** CA `N=12, T=7` (96 events); async/constraint `N=12, steps=64` (76 events); async swap (140 events).
- **Richer orbits:** `uniform`, `single`, `two`, `sparse` (Bernoulli 0.25) — four orbits per rule/replicate.
- **Counts:** core structured 304 (112 CA, 96 async, 96 constraint; 228 localized, 76 uniform); new async/reversing 32 (`ca_reversible` 16, `async_swap` 16); reversed presentation 28; controls 20 (4 period-2, 4 duplication, 12 noise). **Main 356; all 384.**
- **Observer:** decision logic copied unchanged from L5 (no tuning). **Evaluator:** predictions + truth only.

## Primary results (main n=356; localized core n=228)

| Target | Main accuracy (Wilson 95% CI) | Localized core accuracy (n=228) |
|---|---|---:|
| Effective arity | 0.6376 [0.5865, 0.6859] | **0.8026** [0.7461, 0.8491] |
| Object present | 0.9185 (balanced 0.9028) [0.8855, 0.9427] | 0.8816 (balanced 0.8738) |
| Dimension | 1.0000 [0.9893, 1.0000] | 1.0000 |
| Arrow | 0.9607 [0.9351, 0.9764] | 0.9386 [0.8996, 0.9631] |

Localized rule-level arity by family: CA **1.0000** (84/84), async **0.7500** (54/72), constraint **0.6250** (45/72). Uniform-orbit arity diagnostic: **0.2105** (16/76). Orbit-identifiability split (core localized): `orbit_identifiable` **112/112 = 1.0000**; pooled `underdetermined` **71/116 = 0.6121**.

### New asynchronous/reversing and reversed-presentation blocks

- `ca_reversible`: n=16; arity 0.75 (all 4 misses are uniform collapses), object 0.9375, dimension 1.0, arrow 1.0. `async_swap`: n=16; arity 0.75, object 1.0, dimension 1.0, arrow 1.0.
- Role-aware truth on these swap families is `directional` on 12/16 non-uniform orbits and `ambiguous` only on uniform orbits (signed-offset successor ordering breaks left–right symmetry); the observer matches this truth perfectly. This is **not** evidence about global reversibility.
- `reversed_presentation` (all CA edges reversed, role-sorted ports): arrow accuracy **0.5714** (16/28); 12/27 truth-`reversed` cases predicted `none`; minority baseline (`reversed`) is **0.9643**. Original→reversed truth transitions: `directional→reversed` 20, `ambiguous→reversed` 7, `ambiguous→ambiguous` 1. Prediction invariance original-vs-reversed = **0.0357**.

## Pre-registered predictions: passes and misses

**Passed:** localized arity overall ≥0.70 (0.8026), CA ≥0.80 (1.0), async ≥0.60 (0.75), constraint ≥0.60 (0.625); identifiable subset ≥0.80 (1.0); object localized ≥0.70 (0.8816), core balanced ≥0.60 (0.8887), control false positives ≤2 (1); dimension core/new/controls all ≥0.85 (all 1.0); arrow core ≥0.80 (0.9539), control ambiguity 8/8, noise `none` 12/12, false directional 0; `async_swap` arrow/arity bands; random-guessing bands for localized arity (p=0.0005 vs both uniform and label-prior permutation), localized arrow (p=0.0005), object > majority (0.8816 vs 0.5877); zero metadata/text leaks; 100% id-permutation and event-order invariance; label-shuffle arity 0.0 ≤0.35; controls as in P8 (period-2 4/4 all; duplication object/dim/arrow 4/4, arity ≤0.50; noise false arity 0, dimension 12/12, arrow 12/12, object false positives 1).

**Misses (honest, unchanged bands):**
1. **P1 underdetermined split:** predicted ≤0.50; observed **0.6121** (71/116). *Exploratory post-hoc diagnosis (not promoted):* pooled set mixed 45 downward collapses (0.0 accuracy) with 71 upward-only extensions (1.0 accuracy); the minimal-arity estimator returns rule arity unless a lower arity is consistent.
2. **P1 uniform diagnostic:** predicted ≤0.20; observed **0.2105** (16/76), marginal miss by one example.
3. **P5 `ca_reversible` ambiguous-rate prediction:** predicted predicted-`ambiguous` ≥70%; observed **4/16 = 25%** (truth itself is directional on 12/16; arrow accuracy 1.0). The prediction was wrong about the truth class under the signed-offset arrow convention.
4. **P5 reversed presentation:** predicted arrow accuracy ≥0.70; observed **0.5714**, below the majority baseline 0.9643. Predicted invariance ≥0.50; observed **0.0357**.
5. **P7 label-shuffle object:** predicted ≤0.65; observed **0.7851** (balanced 0.7886). *Exploratory diagnosis:* shuffling preserves each example's binary label count and object truth is partly a prevalence/threshold criterion (134 False / 94 True; majority baseline 0.5877); this is a prevalence confound, not evidence that objects survive label destruction.

## Random-guessing baselines (Petersen 2025)

For every target and stratum `results.json` reports analytic uniform chance, majority-class accuracy, and B=2000 uniform-guess and label-prior permutation draws with one-sided empirical p-values. Key comparisons: localized arity 0.8026 vs uniform 95% CI [0.1491, 0.2500] and label-prior [0.1842, 0.2939] (p=0.0005); localized arrow 0.9386 vs label-prior [0.8333, 0.8684] (p=0.0005); overall main arity 0.6376 vs label-prior [0.1770, 0.2584]; controls arity 0.2000 is at chance/majority (majority 0.6000) as expected; dimension on core structured is prevalence-dominated (majority 1.0000) and no skill claim is made. Reversed arrow 0.5714 does not exceed its majority baseline.

## Negative controls (explicit)

- **Period-2 (4):** arity 4/4, dimension 4/4 (`0+1`), arrow ambiguous 4/4, object absent 4/4.
- **Duplication (4):** object/dimension/arrow 4/4; arity 0/4 — true all-1 labels are constant, so rule-level arity is unidentifiable (unchanged L5 boundary).
- **Random noise (12):** arity unresolved 12/12 (no false nonzero claims, false_arity_claims=0), dimension `none` 12/12, arrow `none` 12/12, object absent 11/12 (1 false positive). No false directional calls on any control.

## Blinding / metadata checks

- Forbidden metadata violations: **0/384**; forbidden-text leaks: **0/384** (scanned forbidden keys plus all rule-name tokens).
- ID-permutation invariance: **384/384 = 1.0**; event-list order invariance: **1.0**.
- Label-shuffle diagnostic on 228 localized core examples: arity accuracy **0.0000**; dimension/arrow 0.0088; object 0.7851 (prevalence-confounded miss above).

## Validation and evidence

- `python3 experiments/computation_as_spacetime/wave3/R2_blinded/run_experiment.py` → exit 0, wrote `results.json` (prereg SHA-256 `a85a4008bce09c5e9af432e6c2ae25d9c422a46f328a6898533ab13b5cd248bd`).
- `python3 -m pytest -q experiments/computation_as_spacetime/wave3/R2_blinded/tests/test_r2_blinded.py` → **9 passed**.
- `results.json` records prereg hash, dataset spec, blinding checks, primary metrics, localized analysis, baselines, controls, reversed block, `legacy_l5_audit` (L5 `results.json` SHA-256 `d4101af8…`, prereg SHA `fb60c85a…`) and an explicitly labelled `post_hoc_diagnostics` block.
- **Primary source consulted:** A. H. Petersen (2025), “Are You Doing Better Than Random Guessing? A Call for Using Negative Controls When Evaluating Causal Discovery Algorithms,” *Proceedings of the 41st Conference on Uncertainty in Artificial Intelligence*, PMLR **286**:3465–3479, https://proceedings.mlr.press/v286/petersen25a.html. Read full PDF (15 pp.): Sec. 3, pp. 3467–3468 gives exact hypergeometric `TP | m_max,m_true,m_est ~ HyperGeom(...)` for skeleton estimation; Table 3, p. 3468 gives random-guessing expectations/quantiles; Sec. 5, p. 3469 exact overall-fit test; Sec. 6, p. 3470 proposes simulation-based negative controls with B repetitions and pairwise one-sided empirical p-values for metrics without exact results. Our classification targets use that Sec. 6 simulation protocol plus analytic uniform chance and majority-class baselines; no claim that Petersen's exact hypergeometric result applies to our targets. No novelty claim.
- Internal prior-art witness: L5 `REPORT.md`/`results.json` and Wave-2 synthesis §2.12 already recorded the uniform-collapse arity boundary and the exploratory status of the localized diagnostic; R2 confirms the boundary on new held-out data (0/45 downward collapses recoverable) without promoting post-hoc numbers.

## Residual risks / limits

1. Ordered local ports remain a strong supplied interface; without them arity and forward determinism are weaker.
2. Arrow truth inherits the signed-offset role-sorting convention, so globally reversible pair swaps appear `directional` on asymmetric orbits and reversal changes identifiability classes; this is a ground-truth convention boundary, not a claim about reversibility.
3. Object truth and the observer heuristic both use label-prevalence thresholds; the label-shuffle object test is confounded and does not independently certify object detection.
4. Dimension targets are declared from family classes and prevalence-dominated (core must be `1+1`); high accuracy is not recovered spatial dimension.
5. Finite finite-sample laboratory (384 examples, 4 replicate seeds); no claim beyond declared rules/fabrics.
