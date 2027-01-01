# L5 — Blinded Generation–Reconstruction–Evaluation: Pre-Registration

*Written 2027-01-01 before the evaluation run. The held-out test seeds and analysis rules below are frozen; the SHA-256 of this file is recorded in `results.json`.*

## Question

Given only a serialized unlabelled causal fabric (anonymous event ids, binary event labels, ordered local predecessor ports; no family, rule, coordinate, timestamp or rank metadata), how much of the following can be reconstructed with simple, pre-registered features?

1. **Effective dependency arity** — the number of inputs on which the generating local relation essentially depends (0–3; syntactic inputs may be inessential).
2. **Candidate object presence** — a localized, causally persistent non-background structure (not mere global periodicity, duplication or noise).
3. **Dimension class** — `0+1`, `1+1`, `branching`, or `none` (no coherent local dimension).
4. **Temporal-arrow identifiability** — `directional` (one admissible local read-out direction), `ambiguous` (both directions admissible), or `none` (no deterministic local read-out).

## Held-out dataset (frozen)

Master evaluation seeds: structured replicates `91001`, `91002`; controls: period-2 seeds `93001`–`93004`, duplication seeds `93011`–`93014`, noise seeds `92001`–`92008`. The unit tests use separate development seeds only; no evaluation seed is inspected before the final run.

| Family | Rules / configurations | Initial conditions | Replicates | Count |
|---|---|---|---|---|
| CA (ECA, N=8 ring, T=5) | 0, 204, 170, 90, 60, 150, 110 | uniform, localized defect | 2 | 28 |
| Async local rewriting (N=8 ring, 32 update events) | set1, toggle, xor_pair, and_pair, maj3, xor3 | uniform, localized block | 2 | 24 |
| Constraint-network propagation (N=8 ring, 32 propagation events, full 3-slot scope) | const_set1, copy_left, xor_sides, and_sides, majority, xor_all | uniform, localized block | 2 | 24 |
| Control: periodic persistence | N∈{3,4,5,4}, layers∈{10,9,8,12} independent 0/1 toggle chains | alternating | 1 each | 4 |
| Control: pure duplication | binary copy trees, depths 4,5,5,6 | all 1 | 1 each | 4 |
| Control: random noise | n∈{32,48,48,64}, DAG edge prob ∈{0.06,0.08,0.10}, iid labels | random | 8 | 8 |
| **Total** | | | | **92** |

## Public/private separation

- Generator returns `(public, truth)`. `public` contains **only** `format`, event `id` (randomly permuted), `label` (0/1) and `preds` (ordered list of predecessor event ids, i.e. the declared local interface). No `family`, `rule`, `seed`, coordinate, rank, timestamp, `effective_arity`, `object_present`, `dimension`, or `arrow` fields.
- Local port order is part of the declared local interface; it is not a global coordinate. Tests assert that no forbidden metadata key or value is present in the serialized public object.
- Observer receives only `public`. Evaluator receives only predictions and truth dicts, not the public fabrics.
- No random reversal of the serialized causal direction is applied; the arrow target is **identifiability of the arrow** (whether the reverse direction also admits a deterministic local read-out), not guessing a hidden flip.

## Pre-registered observer features and decision rules

Features are computed only from `public` (graph degrees, components, cycle rank, longest-path height/width, ordered input-pattern determinism, reverse-direction determinism, minority-label localization).

- **Effective arity.** Among events with non-empty `preds`, if all output labels are identical → 0. Otherwise find the smallest k∈{1,2,3} for which some subset of k input-port positions is single-valued (zero label conflicts) over all eligible events (eligible count ≥8). If none → `unresolved` (scored wrong).
- **Candidate object.** Majority label is background; predict `True` iff minority-label fraction is in (0, 0.40], the largest connected minority component has ≥2 events and spans ≥2 causal ranks.
- **Dimension.** (i) cycle-rank 0 and max out-degree ≥2 → `branching`; (ii) >1 undirected component and max undirected degree ≤2 → `0+1`; (iii) ordered input determinism <0.5 → `none`; (iv) otherwise → `1+1`.
- **Arrow.** Forward determinism = fraction of non-initial events in conflict-free ordered-port groups. Reverse determinism = best over local reorderings of successors (all permutations for ≤3 successors; canonical structural orders otherwise) of conflict-free successor-label groups. If forward ≥0.95: reverse ≥0.95 → `ambiguous`, else `directional`; if forward <0.95: reverse ≥0.95 → `reversed`, else `none`.

Ground truth is generated independently from the hidden construction: arity from the essential variables of the generating local rule/factor; object presence from whether a localized seeded defect leaves non-background final-state support with overall non-background event fraction ≤0.45 (controls: false); dimension from the family (structured local families `1+1`, period-2 `0+1`, duplication `branching`, noise `none`); arrow from a role-aware forward/reverse determinism check on the realized orbit (noise: `none`).

## Pre-registered predictions (before seeing evaluation output)

1. **Effective arity:** overall accuracy ≥ 0.65 on the three structured families; CA ≥ 0.75, async/constraint ≥ 0.60. Arity 1/2 should be most reliable. Arity 3 (notably rule 110 and rule 60/110-like asymmetric rules if the orbit under-covers tuples) may be under-estimated as 2. The random-noise control should fail in the informative direction: the estimator will report `unresolved` or a spurious low arity rather than true arity 0 (expected accuracy on noise ≤ 0.30).
2. **Candidate objects:** overall accuracy ≥ 0.70; balanced accuracy ≥ 0.65. Homogeneous/control fabrics should mostly be predicted absent. Localized defects in rules that spread broadly (e.g. XOR-class CA) may exceed the 0.40 minority threshold and become misses; random noise should occasionally produce a false localized cluster.
3. **Dimension:** overall accuracy ≥ 0.80. `branching` and `0+1` controls should be easy from forest/multiple-component signatures; random noise should be detected as `none` by low local determinism. Some async/constraint fabrics whose event graph happens to be tree-like may be misclassified as `branching`.
4. **Arrow:** ambiguous controls (period-2, duplication) should be called `ambiguous` in at least 2/3 of cases. Directional structured fabrics should be identified at 0.60–0.85, with errors concentrated on reversible/degenerate orbits (all-zero/homogeneous) and on asymmetric rules whose reverse ordering cannot be matched by a successor permutation. Random noise should be `none` (no false directional call).
5. **Blinding / controls:** Identity-rule (204) and shift-rule (170) orbits should reveal the gauge ambiguity: on non-degenerate seeds we predict they are often called `ambiguous` (or directional only via port-order mismatch), while rule 110/90/60/150 should be mostly directional. Negative controls are reported separately and any false positives (e.g. arity inferred from noise, arrow called on controls) are counted as failures, not excluded.

## Scoring and reporting

Confusion matrices and per-family accuracy/balanced accuracy for every target; controls reported separately and pooled; exact pre-registration SHA-256 included in `results.json`. No post-hoc threshold tuning; if a target misses its predicted band, the miss and likely cause are reported in `REPORT.md`.
