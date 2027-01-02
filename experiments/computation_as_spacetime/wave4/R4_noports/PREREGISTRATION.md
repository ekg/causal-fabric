# R4 — Blinded Reconstruction Without Supplied Port Order (Wave 4): Pre-Registration

*Written 2027-01-01 before the R4 evaluation run. Dataset, seeds, observer features, decision bands and
leak checks below are frozen; the SHA-256 of this file is recorded in `results.json`. No post-hoc
threshold changes.*

## 1. Question and relation to Wave-3 R2 / Wave-2 L5

Wave-2 L5 and Wave-3 R2 supplied an **ordered local predecessor interface** (`preds` list whose slot
order defines local ports: left/center/right for ECA, (self, partner) magnitude 2 for swap families).
R4 removes that supplied interface: every non-initial event's predecessor list is serialized as an
**anonymous unordered set** (a randomly permuted list whose order carries no meaning; the observer is
required to be invariant to that order). The conceptual question:

> When local predecessor ports are unordered and anonymous, what is still reconstructible about
> effective dependency arity, persistent objects, dimension class and temporal-arrow identifiability —
> and what *provably* cannot be reconstructed from the supplied encoding?

R2's legacy status is unchanged and re-audited: its preregistered localized arity passed (0.8026) but
five bands missed (underdetermined split 0.6121 vs <=0.50; uniform diagnostic 0.2105 vs <=0.20;
`ca_reversible` ambiguous-rate 25% vs >=70%; reversed presentation arrow 0.5714 vs >=0.70; label-shuffle
object 0.7851 vs <=0.65). R2's ordered-port dependence was its first residual risk. R4 addresses it
directly on new held-out seeds, larger fabrics, richer orbits and an explicit ordered-port reference
block, with random-guessing baselines and three permutation leak checks.

## 2. Frozen dataset (new held-out seeds; disjoint from L5 and R2)

L5 seeds: 91xxx/92xxx/93xxx. R2 seeds: 96001-96012, 97001-97024. **R4 uses only 98xxx.**

- Structured master replicate seeds: `98001, 98002, 98003, 98004`.
- Seed derivation: `seed = master*100000 + family_index*1000 + rule_index*10 + orbit_index`;
  family indices `ca=1, async=2, constraint=3, ca_reversible=4, async_swap=5`; orbit indices
  `uniform=0, single=1, two=2, three=3, sparse=4, alternating=5`.
- **Larger fabrics:** CA `N=16, T=8` (144 events); asynchronous/constraint `N=16, steps=96`
  (112 events); asynchronous pair swap `N=16, steps=96` (208 events). (R2: N=12 / 76-140 events.)
- **Richer orbits (6):**
  - `uniform`: all 0.
  - `single`: site 0 = 1.
  - `two`: sites 0 and N/2 = 1.
  - `three`: sites 0, N/3, 2N/3 = 1.
  - `sparse`: iid Bernoulli(0.25), resampled if all-0 or all-1.
  - `alternating`: sites with even index = 1.
- **Families (21 rules):**
  - CA (7): rules 0, 204, 170, 90, 60, 150, 110.
  - async rewriting (6): set1, toggle, xor_pair, and_pair, maj3, xor3.
  - constraint propagation (6): const_set1, copy_left, xor_sides, and_sides, majority, xor_all.
  - asynchronous/reversing (2): reversible pair-swap CA (`swap_pairs`), asynchronous pair-swap
    (`async_swap_pairs`).
- **Blocks:**
  | Block | Families | Orbits | Replicates | Count |
  |---|---|---|---:|---:|
  | Main `noports` | 19 core rules + 2 swap families | 6 | 4 | 504 |
  | Main `noports` controls | period-2 (6), duplication (4), noise (12) | - | 1 each | 22 |
  | Ordered-port reference | 19 core rules + 2 swap families, ordered `preds` | 6 | 4 | 504 |
  | **All examples** | | | | **1030** |

  Main `noports` block: 504 structured + 22 controls = **526**. Reference block is the same 504
  structured examples from the same seeds serialized with ordered `preds` and scored with the frozen
  R2 ordered-port observer (`observer_ordered.py`, copied verbatim from Wave-3 R2).
- Controls: period-2 configs/seeds `(4,14),(5,12),(6,11),(4,16),(5,14),(6,13)` seeds `98101-98106`;
  duplication depths `5,5,6,7` seeds `98111-98114`; noise 12 DAGs n in {48,64,96} edge p in
  {.06,.08,.10}, seeds `98201-98212`.

## 3. Public/private separation and leak protocol

Public schema v2: `{"format": "unlabelled_local_fabric_v2_no_ports", "events":
[{"id": int, "label": 0|1, "preds": [int, ...]}]}`. Event ids are randomly permuted per example.
In the main `noports` block each event's `preds` list is independently randomly permuted (anonymous
ports): list order carries no semantics. No family, rule, seed, orbit, rank, coordinate, timestamp,
truth or ordered-port field is serialized.

Frozen integrity checks (all recorded in `results.json`):
1. zero forbidden metadata keys/values in every public fabric;
2. serialized-text scan for forbidden keys plus all rule-name tokens;
3. **id-permutation invariance**: randomly relabel ids and preds; observer output unchanged;
4. **event-order invariance**: randomly reorder `events` list; observer output unchanged;
5. **preds-order invariance** (new, load-bearing for noports): independently randomly shuffle every
   event's `preds` list; observer output unchanged;
6. **label-shuffle sanity** on core localized examples: permute event labels, re-run observer, report
   accuracies.

## 4. Ground truth and what the anonymous encoding can and cannot carry

- **Effective arity (rule-level):** essential variable count of the generating local Boolean function
  on its role arguments (0-3), computed from exhaustive truth tables.
- **Rule symmetry flag:** `positional_rule = True` iff the generating function is *not* invariant under
  permutations of its role arguments (e.g. `copy_left`, `toggle`, `xor_pair`, rule 170, rule 60,
  `swap_pairs` output = slot 1). `positional_rule = False` for symmetric rules (const, rule 90, rule
  150, xor3, majority, xor_sides, and_sides, xor_all).
- **Unordered-orbit consistency (new):** for each example, enumerate all symmetric Boolean functions
  on k anonymous bits (determined by the count of 1s, `2^(k+1)` functions for k in {1,2,3} matching
  the realized predecessor count) and retain those consistent with every realized transition
  `(count of 1s in pred multiset) -> output label`. Record `consistent_symmetric_arities`,
  `symmetric_consistent` (any consistent symmetric function exists) and
  `symmetric_identifiable = (consistent_symmetric_arities == {rule arity})`. A symmetric function on
  k bits has essential arity 0 or k, so the only arities the anonymous encoding can represent are
  {0,1,2,3}.
- **Arrow truth:**
  - `arrow` (primary, unordered semantics): forward read-out deterministic iff groups keyed by
    `(degree, sorted predecessor labels)` are single-valued; reverse read-out deterministic iff groups
    keyed by `(successor count, sorted successor labels)` are single-valued. `ambiguous` iff both,
    `directional` iff forward only, `reversed` iff reverse only, `none` otherwise.
  - `arrow_ordered` (reference semantics, unchanged R2 role-aware truth): computed from the hidden
    ordered predecessor interface and hidden site offsets with the signed-offset role sort.
- **Candidate object:** `orbit != uniform` and final state neither all-background nor saturated and
  non-background event fraction <= 0.45 with >= 2 non-background events; controls false (unchanged
  from R2; deliberately order-free).
- **Dimension:** declared family class (structured local families `1+1`; period-2 `0+1`; duplication
  `branching`; noise `none`); declared truth, not recovered dimension.

## 5. Observer features and decision rules (frozen for R4)

The R4 `noports` observer sees only the public v2 fabric and is **provably order-invariant**: it
sorts every predecessor/successor list by label or id before forming keys, uses only graph degrees,
components, cycle rank, height, layer widths and label counts. Decision list (parallel to L5/R2):
- **arity:** if all non-initial outputs identical -> 0. Else for k in (1,2,3), take events with
  `len(preds)==k`; require >= 8 events and >= 2 distinct observed counts; if some symmetric function
  of the count is consistent with all those transitions, return k. If no k is consistent -> `None`
  (`unresolved`).
- **forward determinism:** fraction of events whose `(degree, sorted pred labels)` group is
  single-valued. **reverse determinism:** maximum over the same fixed conventions as R2, but every
  successor multiset is label-sorted (no structural successor ordering is available).
- **object:** unchanged R2 feature rule (minority fraction <= 0.40, largest minority component >= 2,
  rank span >= 2).
- **dimension:** same decision list as R2 (`cycle_rank==0 and max_out>=2` -> branching; multiple
  components and max undirected degree <=2 -> 0+1; forward determinism < 0.5 -> none; else 1+1).
- **arrow:** forward determinism >= 0.95 -> ambiguous if reverse >= 0.95 else directional; else
  reverse >= 0.95 -> reversed; else none.

The ordered reference block uses `observer_ordered.py`, the Wave-3 R2 observer copied verbatim.

## 6. Pre-registered predictions and bands

Primary stratum: main `noports` block, core structured families (ca, async_rewrite,
constraint_network), localized orbits (non-uniform; n = 19 x 5 x 4 = 380).

- **P1 (symmetric-identifiable arity).** On localized core examples with `symmetric_identifiable`,
  effective-arity accuracy >= 0.80.
- **P2 (non-reconstructible boundary).** On localized core examples with `positional_rule` and
  `symmetric_consistent == False`, observer arity accuracy <= 0.15 and unresolved rate >= 0.85. These
  are the example class where the unordered encoding provably cannot carry the rule's slot structure.
- **P3 (ordered reference replication).** On the ordered-port reference block, R2 ordered observer
  localized core arity accuracy >= 0.80 and identifiability split reported exactly as in R2.
- **P4 (order-free invariants).** On the 504 structured examples, `noports` vs ordered-reference
  object-prediction agreement = 1.0000 (object features use no port order), and `noports` object
  localized accuracy >= 0.70.
- **P5 (dimension under anonymous ports).** On localized core examples with `symmetric_consistent`,
  dimension accuracy >= 0.80; overall noports dimension accuracy reported without a skill claim.
- **P6 (arrow under anonymous ports).** `noports` arrow accuracy on localized core >= 0.85; report
  truth transitions `arrow_ordered -> arrow` and prediction invariance between ordered and noports
  observers. Predict: >= 50% of localized core examples whose ordered truth is `directional` do **not**
  remain `directional` under anonymous multiset read-out.
- **P7 (random baselines).** For localized core: symmetric-identifiable arity accuracy exceeds both the
  uniform-guess and label-prior permutation 95% intervals (one-sided p < 0.05, B=1000); object
  accuracy exceeds the majority-class baseline. Report analytic uniform chance and majority baselines
  for every target/stratum; no inferential claim for prevalence-dominated dimension.
- **P8 (blinding).** Zero forbidden-metadata violations; zero forbidden-text leaks; 100%
  id-permutation, event-order and preds-order invariance; label-shuffle arity on core localized
  <= 0.35.
- **P9 (controls, noports block).** Period-2 6/6 arity, dimension, arrow `ambiguous`; duplication
  object/dimension/arrow 4/4 and arity <= 0.50 (constant-label boundary); noise false nonzero arity
  claims <= 1/12, dimension `none` >= 10/12, arrow `none` >= 10/12, object false positives <= 2/12,
  false directional calls across all controls <= 1.
- **P10 (explicit non-identifiability statement).** Report separately, from the encoding alone, the
  number of examples with no consistent symmetric function at all, the number of rules that are
  positional, and the mass of ordered-`directional` truth that becomes non-directional when port order
  is removed. These are the quantities R4 claims truly cannot be reconstructed from the supplied
  anonymous encoding.

## 7. Scoring and reporting rules

- Primary metrics: main noports block (526 examples) and its localized core (380). The ordered
  reference block (504) is reported separately as the direct comparison.
- Confusion domains: arity `{0,1,2,3,unresolved}`; object `{False,True}`; dimension
  `{0+1,1+1,branching,none}`; arrow `{directional,ambiguous,none,reversed}`.
- Wilson 95% intervals accompany primary accuracies; every missed band is reported with observed
  value and cause; no band changed after evaluation. Post-evaluation diagnostics are labelled
  exploratory and kept separate.
- Legacy L5 and R2 numbers are retained only as historical audit with original status.
- No physical-spacetime, dimensional, curvature or agency claim is made or tested.
