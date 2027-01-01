# L5 — Blinded Generation–Reconstruction–Evaluation: Report

*Experiment under `experiments/computation_as_spacetime/wave2/L5_blinded/`. Pre-registration: `PREREGISTRATION.md` (SHA-256 `fb60c85ab598dabc…`, recorded in `results.json`). No commit made.*

## Orientation record (per `DIRECTION.md`)

- **Conceptual question.** What can be reconstructed about a computational fabric from its unlabelled causal structure and event labels alone, when neither the generating rule, coordinates, timestamps, family, nor rank is supplied? Specifically: effective dependency arity, localized persistent objects, dimension class, and temporal-arrow identifiability.
- **Alternatives / assumptions.** (a) The fabric includes an ordered local input interface (`preds`), declared as local structure rather than global coordinate metadata. (b) No global reversal of the serialized causal order is applied; the arrow target is *identifiability* (does the reverse direction also admit a deterministic local read-out), not recovery of a hidden flip. (c) Three structured rule families (synchronous ECA, asynchronous local rewriting, constraint-network local propagation) plus three negative controls (period-2 chains, pure duplication trees, random-label DAGs). (d) Effective dependency is rule-level essential arity; realized correlation, syntactic fan-in and rule-level effective arity can diverge.
- **Advance / boundary / failure.** Advance: a reproducible blinded pipeline with strict module separation and a genuine negative-control baseline. Boundary: constant/symmetric realized orbits make rule-level effective dependence unidentifiable; ordered local ports are a strong supplied interface; unlabelled reverse-direction port roles can make reversible side-specific rules look directional. Failure would be methodological: leaking metadata to the observer, scoring after seeing test outputs, or claiming reconstruction beyond the declared interface. No theorem-count or accuracy scalar is treated as conceptual progress by itself.
- **Unresolved.** Whether reconstruction survives removing ordered local ports; larger and richer orbits; statistical uncertainty over seeds; random-guessing baseline distributions for each metric; whether `object` ground truth should be defined independently of generator-side thresholds.

## Method

`generator.py` builds 92 small fabrics from the frozen held-out specification: CA (7 rules × 2 initial conditions × 2 replicates), async rewriting (6 × 2 × 2), constraint propagation (6 × 2 × 2), period-2 controls (4), duplication controls (4), noise controls (8). It serializes only `{"format", "events":[{"id","label","preds"}]}` with randomly permuted event ids. `observer.py` receives only that public object and computes pre-registered graph/label features and decisions; it does not import the generator or inspect ground truth. `evaluator.py` receives predictions and truth dicts only. `run_experiment.py` orchestrates, records the pre-registration hash, checks for forbidden metadata, and writes `results.json`.

## Primary results (all 92 examples; pre-registered metrics)

| Target | Overall accuracy | Structured (n=76) | Controls (n=16) |
|---|---:|---:|---:|
| Effective arity | 0.4674 | 0.5132 | 0.2500 |
| Object present | 0.9348 (balanced 0.9420) | 0.9342 | 0.9375 |
| Dimension class | 0.9891 | 1.0000 | 0.9375 |
| Arrow class | 0.9565 | 0.9474 | 1.0000 |

Confusion matrices are in `results.json`. Dimension: all 76 structured examples `1+1` correct; all 4 `0+1` and all 4 `branching` controls correct; one noise example predicted `1+1`. Arrow: 38/40 directional correct, 42/44 ambiguous correct, 8/8 `none` (noise) correct; no controls called directional. Object: 64/69 absent and 22/23 present correct; five false positives (`ca-r90-loc` ×2, `constraint-copy_left-loc` ×2, `control-noise-2`) and one false negative (`async-toggle-loc-rep0`).

## Pre-registration miss and honest diagnosis

**Effective arity missed its predicted band** (predicted structured ≥0.65; observed 0.5132; overall 0.4674). The confusion matrix is dominated by truth 1/2/3 predicted as 0 (10, 15, 12 cases respectively) plus four truth-3 predicted as 1. The main cause is a boundary result, not a hidden threshold: 38 structured examples use a uniform initial condition, so the realized fabric has constant labels and cannot distinguish a constant rule from any rule whose orbit collapses. The observer reports arity 0, which is correct for the realized data but wrong for rule-level ground truth. A post-hoc diagnostic (clearly labelled in `results.json`, not used to change predictions) splits structured accuracy by initial condition: localized orbits 31/38 = 0.816 (CA 14/14, async 9/12, constraint 8/12); uniform orbits 8/38 = 0.211 (only the constant-rule cases). Remaining misses on localized orbits are also realized-neighborhood under-determination: `maj3`/`majority` orbits happen to satisfy output = center (predicted 1 vs truth 3, as in F1 C1), and AND rules collapse to all zeros (predicted 0 vs truth 2). On the unique-state duplication control, all labels are 1, so copy (truth arity 1) is indistinguishable from constant (predicted 0); all eight noise controls are reported `unresolved` (truth arity 0). Thus the pre-registered expectation that a rule's effective arity is recoverable from a single realized fabric was too strong; this matches Wave-1 F1's realized-neighbourhood caveat.

Other pre-registered expectations were met or exceeded: object accuracy 0.9348 (predicted ≥0.70), dimension 0.9891 (≥0.80), arrow 0.9565 (predicted 0.60–0.85 for structured), ambiguous controls 8/8 identified, random noise all `none`. Arrow errors: rule 170 localized orbits truth `ambiguous` → predicted `directional` (×2) because the structural reverse-port orderings do not recover side chirality; `async-maj3-loc-rep0` and `async-toggle-uni-rep1` truth `directional` → predicted `ambiguous`.

## Negative controls (explicit)

- Period-2 chains (4/4): arity 1, `0+1`, object absent, arrow ambiguous all correct.
- Duplication trees (4/4): dimension `branching`, object absent, arrow ambiguous correct; arity wrong (constant all-1 labels).
- Random-label noise (8): arrow `none` 8/8, dimension `none` 7/8, object absent 7/8; arity `unresolved` in all 8 (never a false nonzero dependency claim). No false directional calls and no false nonzero arity claims on controls.

## Blinding / validation

- `results.json` reports `forbidden_metadata_violations: []` across all 92 public fabrics; public format counts are all `unlabelled_local_fabric_v1`.
- `tests/test_l5_blinded.py` (9 tests) checks: public schema contains only `format/events/id/label/preds`; no rule/truth names or metadata keys in serialized text; deterministic generation; observer ignores injected extra metadata and its source has no generator/truth access; estimator sanity on development CA seeds; control ground truths; evaluator confusion totals; frozen dataset counts; and `results.json` matching the current pre-registration SHA-256.

## Prior-art check (primary sources consulted)

- **A. H. Petersen (2025), “Are You Doing Better Than Random Guessing? A Call for Using Negative Controls When Evaluating Causal Discovery Algorithms,”** *Proceedings of the Forty-first Conference on Uncertainty in Artificial Intelligence*, PMLR 286:3465–3479. URL: https://proceedings.mlr.press/v286/petersen25a.html (abstract read). Shows that typical causal-discovery evaluation metrics can look favourable under random guessing and argues for always reporting negative-control/random-guessing baselines. Our design follows the call to include negative controls but does **not** yet compute exact random-guessing distributions for each metric; that is a residual weakness.
- **P. Arrighi and G. Dowek (2012), “Causal graph dynamics,”** arXiv:1202.1098v3 [cs.DM], DOI: https://doi.org/10.48550/arXiv.1202.1098. URL: https://arxiv.org/abs/1202.1098 (abstract read). Formalizes labelled graphs evolving in time under bounded information speed and generalizes translation invariance; relevant background for causal-graph dynamics and graph-rewriting universes. Our finite event fabrics are a small static-history laboratory, not that dynamical formalism; no novelty claim is made.

Wave-1 internal primary source: `notes/computation_as_spacetime/wave1/F1-ca-rule-reconstruction.md` (realized-neighborhood under-determination C1, reversible-rule gauge, rank/middle-cover reconstruction) directly anticipates our arity/arrow findings.

## Residual risks / limits

1. Ordered local input ports are supplied; without them effective arity and forward determinism are substantially weaker.
2. Ground-truth arity is rule-level, while the observer only sees one realized orbit; constant and collapsed orbits make the primary arity metric a test of identifiability, not estimator quality.
3. Reverse-arrow ground truth uses hidden role ordering; observer uses a small fixed family of structural orderings, so side-specific reversible rules (170) can be mislabelled directionally.
4. Object ground truth is a generator-side threshold criterion; two of its misses (CA 90 spread) reflect where the 0.40/0.45 thresholds disagree, not a deep structural fact.
5. Small deterministic sample (92 examples, no seed-level confidence intervals) and a rule set chosen by the investigator; no claim of generalization beyond this laboratory.
