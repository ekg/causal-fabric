# R2 — Blinded Reconstruction, Wave 3: Pre-Registration

*Written 2027-01-01 before the R2 evaluation run. The dataset, seeds, observer
features, analysis strata and decision bands below are frozen; the SHA-256 of
this file is recorded in `results.json`. No post-hoc threshold changes.*

## 1. Question and relation to Wave-2 L5

This is a preregistered strengthening of the Wave-2 `L5_blinded` experiment.
The conceptual question is unchanged: from a serialized unlabelled causal
fabric (anonymous event ids, binary event labels, ordered local predecessor
ports; no family, rule, seed, coordinate, timestamp, orbit or rank metadata),
what is reconstructible about effective dependency arity, candidate persistent
objects, dimension class and temporal-arrow identifiability?

**Honest legacy statement (frozen before R2 evaluation).** Wave-2 L5's
preregistered effective-arity prediction (structured accuracy >= 0.65) was
missed: observed overall arity accuracy 0.4674 and structured 0.5132. Its
localized-orbit accuracy 31/38 = 0.816 was computed *post hoc* after the L5
evaluation and is recorded in L5 as exploratory; it is **not** promoted to a
Wave-3 primary result and is not used as an R2 estimate. R2 preregisters the
localized-orbit analysis separately on new held-out seeds and larger fabrics.
L5's negative-control behavior (duplication constant-label arity failure,
noise unresolved arity) is retained and re-tested; any R2 miss is reported,
not repaired post hoc.

## 2. Frozen dataset (new held-out seeds; disjoint from L5)

L5 used structured seeds `91001-91002`, noise `92001-92008`, controls
`93001-93014`. R2 uses only new seeds `96xxx`/`97xxx`.

- Structured master replicate seeds: `97001, 97002, 97003, 97004`.
- Seed derivation: `seed = master*100000 + family_index*1000 + rule_index*10 + orbit_index`,
  with `orbit_index` uniform=0, single=1, two=2, sparse=3; family indices
  `ca=1, async=2, constraint=3, ca_reversible=4, async_swap=5, reversed=6`.
- Orbit definitions (initial condition on a ring of `N=12`):
  - `uniform`: all 0.
  - `single`: site 0 = 1.
  - `two`: sites 0 and `N/2` = 1.
  - `sparse`: iid Bernoulli(0.25) draw, resampled only if all-0 or all-1.
- Fabrics are larger than L5: CA `N=12, T=7` (96 events); asynchronous and
  constraint propagation `N=12, steps=64` (76 events); reversible pair-swap
  CA `N=12, T=7`; asynchronous pair-swap `N=12, steps=64` (140 events).

| Block | Families / rules | Orbits | Replicates | Count |
|---|---|---|---:|---:|
| Core structured | CA rules 0, 204, 170, 90, 60, 150, 110 | 4 | 4 | 112 |
| Core structured | async rewriting: set1, toggle, xor_pair, and_pair, maj3, xor3 | 4 | 4 | 96 |
| Core structured | constraint propagation: const_set1, copy_left, xor_sides, and_sides, majority, xor_all | 4 | 4 | 96 |
| New async/reversing | reversible pair-swap CA (`swap_pairs`) | 4 | 4 | 16 |
| New async/reversing | asynchronous pair-swap (`async_swap_pairs`) | 4 | 4 | 16 |
| Reversed presentation | CA rules 0, 204, 170, 90, 60, 150, 110, all edges reversed, role-sorted ports | single, sparse | 2 | 28 |
| Control: period-2 | disconnected toggle chains, configs `(N,layers)` = (4,14), (5,12), (6,11), (4,16), seeds 97011-97014 | alternating | 1 each | 4 |
| Control: pure duplication | binary copy trees, depths 5,5,6,7, seeds 97021-97024 | all 1 | 1 each | 4 |
| Control: random noise | 12 DAGs, n = 48,64,64,96,48,96,64,96,64,96,48,96; edge prob = .06,.08,.10 cycling; iid labels; seeds 96001-96012 | random | 1 each | 12 |
| **Main total** | | | | **356** |
| **All examples** | | | | **384** |

Reversed-presentation examples are reported in a separate block and excluded
from all main aggregates. Core structured `localized` strata contain
`19 rules x 3 non-uniform orbits x 4 replicates = 228` examples; the uniform
stratum contains 76.

## 3. Public/private separation and metadata-leak protocol

`generator.py` returns `(public, truth)`. `public` has only
`{"format": "unlabelled_local_fabric_v1", "events": [{"id", "label", "preds"}]}`;
event ids are randomly permuted per example. No family, rule, seed, orbit,
rank, coordinate, timestamp or truth field is serialized. `observer.py`
receives only `public` and is frozen verbatim in decision logic from L5 (no
feature or threshold tuning). `evaluator.py` receives predictions and truth
dicts only.

Pre-registered integrity checks (all recorded in `results.json`):
1. zero forbidden metadata keys/values in every public fabric;
2. serialized-text scan for all rule-name tokens and for forbidden keys;
3. **id-permutation invariance**: randomly relabel all event ids (and preds)
   on every example and assert the observer output is unchanged;
4. **event-order invariance**: randomly reorder the `events` list on every
   example and assert the observer output is unchanged;
5. **label-shuffle sanity**: for each core localized example, permute event
   labels across events (fixed analysis seed), re-run the observer, and report
   arity and object accuracy; this checks that predictions do not exploit
   id/order leaks rather than causal labels.

## 4. Ground truth and the orbit-identifiability diagnostic

- **Effective arity:** rule-level essential variable count of the generating
  local Boolean function (0-3), computed independently from exhaustive truth
  tables, not from the observer's estimator.
- **Orbit consistency / identifiability (new, pre-registered):** for each core
  structured example, enumerate all `2^(2^3) = 256` Boolean functions on the
  three ordered port positions and retain those consistent with every realized
  non-initial transition `(port labels) -> output label`. Report the set of
  essential arities among consistent functions, the number of observed input
  tuples, and `orbit_identifiable = (consistent arities == {rule-level arity})`.
  A rule-level arity target is not identifiable from a realized orbit if a
  consistent function has a different essential arity.
- **Candidate object:** localized orbit (`orbit != uniform`) whose final state
  is neither all-background nor saturated and whose non-background event
  fraction is <= 0.45 with at least 2 non-background events; controls false.
- **Dimension:** declared family class (`1+1` for structured local families,
  `0+1` period-2, `branching` duplication, `none` noise; reversed block not
  evaluated for dimension).
- **Arrow:** role-aware forward/reverse deterministic local read-out on the
  realized orbit (unchanged from L5); `ambiguous` iff both orientations admit
  a single-valued local read-out, `directional` iff only forward, `reversed`
  iff only reverse, `none` otherwise. Noise truth `none`. For the reversed
  presentation block, truth is the same role-aware computation performed on
  the reversed event graph with role-sorted supplied ports.

## 5. Observer features and decision rules (frozen from L5)

The L5 observer is copied unchanged: graph degrees/components/cycle rank,
longest-path height/layer width, ordered-port forward determinism, reverse
determinism over seven fixed structural successor orderings, minority-label
localization, and the L5 decision lists for arity, object, dimension and
arrow. No feature is added and no threshold is tuned for R2.

## 6. Pre-registered primary and secondary predictions

Primary localized-orbit analysis = core structured families, non-uniform orbits
(n=228).

**P1 — Localized-orbit rule-level arity.**
- Overall localized accuracy >= 0.70; by family: CA >= 0.80, async >= 0.60,
  constraint >= 0.60.
- Identifiability ceiling: accuracy on `orbit_identifiable` examples >= 0.80;
  accuracy on `underdetermined` examples <= 0.50.
- Uniform-orbit diagnostic arity accuracy <= 0.20 (rule-level arity should
  collapse under constant orbits).

**P2 — Candidate object.** Core structured balanced accuracy >= 0.60;
localized core object accuracy >= 0.70; false object positives across all 20
controls <= 2.

**P3 — Dimension.** Core structured accuracy >= 0.85; new async/reversing
families accuracy >= 0.80; controls accuracy >= 0.85.

**P4 — Arrow.** Core structured accuracy >= 0.80; period-2+duplication controls
predicted `ambiguous` in >= 6/8 cases; noise predicted `none` in >= 10/12;
false directional calls on all controls <= 1.

**P5 — New asynchronous/reversing tasks.**
- `ca_reversible`: arrow accuracy >= 0.70; predicted `ambiguous` on >= 70% of
  its 16 examples.
- `async_swap`: arrow accuracy >= 0.70; effective-arity accuracy >= 0.60.
- `reversed_presentation`: arrow accuracy >= 0.70; original-vs-reversed
  observer arrow-prediction invariance reported (weak descriptive prediction
  >= 0.50, no inferential claim).

**P6 — Random-guessing baselines (Petersen 2025 negative-control protocol).**
For every target, report analytic uniform chance, majority-class accuracy, and
B=2000 label-prior permutation and uniform-guess draws with one-sided empirical
p-values. Predictions: localized-core arity accuracy exceeds both the uniform
and label-prior permutation 95th percentiles (p < 0.05); localized-core arrow
accuracy exceeds the label-prior permutation 95th percentile (p < 0.05); object
accuracy exceeds the majority-class baseline. Dimension is prevalence-dominated
(core structured truth is `1+1`); it is reported against the majority baseline
without a skill claim.

**P7 — Metadata/blinding.** Zero forbidden-metadata violations; 100%
id-permutation invariance; 100% event-order invariance; label-shuffle arity
accuracy on localized core <= 0.35; label-shuffle object accuracy <= 0.65.

**P8 — Negative controls.**
- Period-2: arity accuracy >= 0.75, dimension 4/4 correct, arrow ambiguous 4/4.
- Duplication: object/dimension/arrow 4/4 correct; arity expected <= 0.50
  because true all-1 labels are constant (boundary, reported as a miss if
  scored against rule-level arity).
- Noise: false nonzero arity claims <= 1/12; dimension `none` >= 9/12; arrow
  `none` >= 10/12; object false positives <= 2/12.

## 7. Scoring and reporting rules

- Primary metrics are computed on all 356 main examples and on the 228
  localized-core examples; reversed-presentation block (28) is reported
  separately.
- Confusion matrices use declared label domains:
  arity `{0,1,2,3,unresolved}`, object `{False,True}`, dimension
  `{0+1,1+1,branching,none}`, arrow `{directional,ambiguous,none,reversed}`.
- Wilson 95% intervals accompany primary accuracies.
- Every missed prediction is reported in `README.md` and the companion Wave-3
  note with the observed value and likely cause; no band is changed after
  evaluation. Any post-evaluation diagnostic is explicitly labelled
  exploratory and kept separate from primary metrics.
- Legacy L5 numbers are included only as a historical audit with their original
  status (preregistered miss; post-hoc localized number exploratory).
- No physical-spacetime, dimensional, curvature or agency claim is made or
  tested.
