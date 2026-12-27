# Report: finite event-log identifiability and interchangeability of causal worlds

*NSTC inaugural exact laboratory, 2026-12-27.  All claims below are exact
finite model-checking results at the declared bounds unless explicitly marked
as a proposition with proof.  All counts are reproducible by `run_all.py` and
replayable by `verifier.py`.  No floats are used in any central claim.*

## 1. Question and model in one paragraph

A finite causal world is a finite strict partial order of event occurrences,
each carrying an observable type; an observer sees the set of type-words of
all linear extensions (the **log language** `L(W)`).  We ask which structural
properties are identifiable from `L(W)` alone and which worlds are
interchangeable.  The full definitions, exact bitmask conventions, and scope
are in `README.md`; prior-art attributions and caveats are in `prior_art.md`.

## 2. Exhaustive census (`n=1..5`, `k=1..3`)

For each fixed `(n,k)` we enumerated every world isomorphism class
(unlabelled poset × label orbit under its automorphism group), computed its
log language, and grouped worlds into interchangeability classes.  Counts are
exact integers.  `V` = number of language classes where the property varies
(non-identifiable); for boolean properties `ft/ff` are the numbers of classes
where the property is forced true / forced false.  For numeric `height`/`width`
only `V` is shown.  Total language classes across the grid: **3018** (2366
proper-language classes, where all `k` declared types occur).

| n,k | posets | worlds | languages | proper | height V | width V | serial V (ft/ff) | tick V (ft/ff) | equigraded V (ft/ff) | ranked V (ft/ff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 (1/0) | 0 (1/0) | 0 (1/0) | 0 (1/0) |
| 1,2 | 1 | 2 | 2 | 0 | 0 | 0 | 0 (2/0) | 0 (2/0) | 0 (2/0) | 0 (2/0) |
| 1,3 | 1 | 3 | 3 | 0 | 0 | 0 | 0 (3/0) | 0 (3/0) | 0 (3/0) | 0 (3/0) |
| 2,1 | 2 | 2 | 1 | 1 | 1 | 1 | 1 (0/0) | 0 (1/0) | 0 (1/0) | 0 (1/0) |
| 2,2 | 2 | 7 | 5 | 3 | 2 | 2 | 2 (2/1) | 0 (5/0) | 0 (5/0) | 0 (5/0) |
| 2,3 | 2 | 15 | 12 | 0 | 3 | 3 | 3 (6/3) | 0 (12/0) | 0 (12/0) | 0 (12/0) |
| 3,1 | 5 | 5 | 1 | 1 | 1 | 1 | 1 (0/0) | 1 (0/0) | 1 (0/0) | 0 (1/0) |
| 3,2 | 5 | 32 | 14 | 12 | 8 | 8 | 6 (2/6) | 8 (6/0) | 8 (6/0) | 0 (14/0) |
| 3,3 | 5 | 100 | 58 | 19 | 21 | 21 | 15 (12/31) | 21 (31/6) | 21 (31/6) | 0 (58/0) |
| 4,1 | 16 | 16 | 1 | 1 | 1 | 1 | 1 (0/0) | 1 (0/0) | 1 (0/0) | 1 (0/0) |
| 4,2 | 16 | 192 | 44 | 42 | 31 | 31 | 14 (2/28) | 30 (10/4) | 31 (11/2) | 16 (28/0) |
| 4,3 | 16 | 885 | 339 | 210 | 153 | 153 | 57 (24/258) | 138 (87/114) | 165 (108/66) | 75 (258/6) |
| 5,1 | 63 | 63 | 1 | 1 | 1 | 1 | 1 (0/0) | 1 (0/0) | 1 (0/0) | 1 (0/0) |
| 5,2 | 63 | 1490 | 154 | 152 | 122 | 122 | 30 (2/122) | 98 (16/40) | 116 (16/22) | 100 (52/2) |
| 5,3 | 63 | 10275 | 2382 | 1923 | 1251 | 1257 | 195 (48/2139) | 720 (249/1413) | 1284 (327/771) | 1083 (1143/156) |

Across all 15 settings (3018 language classes):

| property | varying | ambiguity fraction (exact) | forced true | forced false |
|---|---:|---:|---:|---:|
| `height` | 1595 | 1595/3018 | — | — |
| `width` | 1601 | 1601/3018 | — | — |
| `serial` | 326 | 163/1509 | 104 | 2588 |
| `tick_layered` | 1018 | 509/1509 | 423 | 1577 |
| `equigraded` | 1628 | 814/1509 | 523 | 867 |
| `ranked` | 1276 | 638/1509 | 1578 | 164 |

`identifiable_at_setting` is exact per setting.  At `n=1` every property is
trivially identifiable.  For `n>=2` all inspected settings are
non-identifiable for `height`, `width`, and `serial`; `tick_layered` and
`equigraded` are constant on all 2-element posets (every 2-element poset is a
weak order and equigraded) and first become non-identifiable at `n=3`;
`ranked` is constant on all posets with `n<=3` and first varies at `n=4`.
At fixed `(n,k)` the degenerate collapse `k=1` gives the single language
`{0^n}` and every poset realizes it; the `k=1` rows therefore have the
maximal ambiguity at each `n` and are not used for the proper-alphabet
witnesses below.

## 3. Explicit interchangeability / non-identifiability certificates

All witnesses below use **proper** alphabets (`k>=2`, all `k` types appear)
and are minimal by `(n, k, language word count, realization count, language
mask)` over the census grid.  Exact world records, relations, languages, and
independent replay are in `data/results.json` under
`experiments.identifiability_census.witnesses`.

### 3.1 One indistinguishable pair separates depth, width, and seriality

Language `L = {aab}` at `n=3, k=2` has exactly two realization classes
(type digits `a=0, b=1`):

* `labels=(0,0,1)`, relation `0<2, 1<2` (two concurrent `a` events before
  `b`): `height=2, width=2, serial=False, tick_layered=True,
  equigraded=True, ranked=True`.
* `labels=(0,0,1)`, relation `0<1<2` (chain): `height=3, width=1,
  serial=True, tick_layered=True, equigraded=True, ranked=True`.

The two `a` occurrences are indistinguishable in the log, so whether they are
causally ordered or concurrent is not identifiable.  Causal depth (2 vs 3),
concurrency-width (2 vs 1), and seriality are all non-identifiable.  At the
same time this language is a positive certificate that **the existence of a
2-tick global clock is forced true**, while depth and seriality vary
(`tick_layered_pinned_true_proper`).

### 3.2 Global layered clock (tick-layeredness) is sometimes ambiguous, sometimes refuted

* **Ambiguous** at `n=3, k=2`, `L = {aab, aba}`:
  * `labels=(0,1,0)`, relation `0<1` (event 0 is `a`, event 1 is `b`, event 2
    is `a` isolated): `height=2, width=2, tick_layered=False,
    equigraded=False, ranked=True`.  Incomparability is not transitive:
    `2 || 0`, `0 < 1`, `2 || 1`.
  * `labels=(0,0,1)`, relation `0<1, 0<2` (V poset: two `a` events before
    `b`): `height=2, width=2, tick_layered=True, equigraded=True, ranked=True`;
    tick layers `{0}` then `{1,2}`.
  Identical log language; one world admits a global layered tick clock and one
  does not.  No observation of this language decides `tick_layered`.
  (`tick_layered_ambiguous_proper`; also `equigraded_ambiguous_proper`.)
* **Forced false with distinct labels** at `n=3, k=3`,
  `L = {abc, acb, bac}`:
  unique realization `labels=(0,2,1)`, relation `0<1` (a chain of events 0<1
  plus isolated event 2).  It has `height=2, width=2, tick_layered=False,
  equigraded=False, ranked=True`.  The observer recovers the world uniquely
  (labels are injective), and thereby *refutes* any global layered tick clock:
  every realization is non-tick.  (`tick_layered_forced_false_proper`;
  `equigraded_forced_false_proper`.)
* **Forced false with only two types** at `n=4, k=2`,
  `L = {abab, abba, baba}`:
  unique realization `labels=(0,1,0,1)`, relation `0<1, 0<2, 1<2` (chain
  `0<1<2` plus isolated event 3).  It has `height=3, width=2,
  tick_layered=False, equigraded=False, ranked=True`.  Coarse binary
  observation can still force non-tick-layeredness.
  (`tick_layered_forced_false_binary`.)

The census quantifies these modalities: for binary `n=5`, of 154 language
classes, `tick_layered` varies in 98, is forced true in 16, and forced false
in 40 (proper subset 152: 96/16/40).  For ternary `n=5`, of 2382 classes,
720 vary, 249 are forced true, 1413 forced false (proper 1923: 429/201/1293).

### 3.3 `ranked` and `equigraded` are distinct and both non-identifiable

* `L = {aaab}` at `n=4, k=2` has five realization classes.  One
  (`labels=(0,0,0,1)`, relations `0<1, 0<3, 1<3, 2<3`) has covers
  `0<1, 1<3, 2<3`; longest-path levels are `0,1,2,0`, so cover `2<3` jumps
  `0 -> 2` and `ranked=False`, `tick_layered=False`, `equigraded=False`.  An
  antichain-like realization in the same class has `ranked=True`,
  `tick_layered=True`.  (`ranked_ambiguous_proper`.)
* `L = {abca, acba, baca}` at `n=4, k=3` has a unique realization with
  `ranked=False` (`labels=(0,2,1,0)`, relations `0<1, 0<3, 1<3, 2<3`);
  `ranked_forced_false_proper` certifies an observation that forces no rank
  function.  The binary `n=5` census has two such classes
  (`ranked` forced false count 2), while binary `n=4` has none.
* `tick_layered_forced_false_binary` is additionally `equigraded=False` but
  `ranked=True`: disconnected chain+isolated events are cover-ranked, so
  `ranked` does not imply uniform maximal-chain depth.

### 3.4 Partial positive identifiability

At `n=4, k=2`, `L = {aabb, abab, abba, baab, baba}` has four realization
classes, **all with height 2**, while `width` takes 2 and 3
(`height_pinned_width_ambiguous_proper`).  Thus coarse observation can pin
causal depth exactly even while concurrency width remains ambiguous.  In the
full census, every language class has constant `height` and `width`
interval-attainment: the set of realized heights (resp. widths) is exactly the
integer interval `[min,max]` for **all 3018 classes** in the grid
(`height_interval_gaps=0`, `width_interval_gaps=0`; finite check only).

## 4. Positive identifiability: injective labels and general propositions

**Proposition 1 (unique-label recovery; proved and exhaustively checked for
`n<=5`).**  If all `n` event types are distinct (injective `lambda`), then
`Real_{n,k}(L)` is a singleton up to isomorphism: for any two types `x,y`,
the event labelled `x` precedes the event labelled `y` iff `x` precedes `y`
in every word of `L`.  *Proof.*  Every linear extension of a finite poset is
a total order; `x≺y` implies `x` before `y` in every linear extension, and if
`x` and `y` are incomparable there are linear extensions in both orders
(standard linear-extension extension argument, `prior_art.md` §2).  Every
word of `L` uses all `n` distinct types, so any `n`-event world realizing `L`
must be injective; the pairwise precedence relation recovered from `L` is
therefore the exact strict order.  Checked: worlds `n=1..5` with injective
labels number `1, 3, 19, 219, 4231` (labelled poset counts); all language
classes are singletons and all `4231` `n=5` reconstructions pass.

By contrast, at the full setting `(n,k=n)` including non-injective labelings,
non-injective worlds still make properties vary; Proposition 1 conditions on
the observer knowing labels are injective (equivalently, observing a word with
`n` distinct symbols forces injectivity in any realization).

**Proposition 2 (collapse for a single observable type).**  If `k=1`, then
`L(W) = {0^n}` for every `n`-event poset `W`; hence every poset is
interchangeable with every other and all structural properties are
non-identifiable whenever contrasting posets exist (`height`, `width`,
`serial` for `n>=2`; `tick_layered` for `n>=3`; `equigraded`/`ranked` for
`n>=4`).  Confirmed exactly by the `k=1` census rows.

**Proposition 3 (serial realizability criterion).**  A nonempty language `L`
has a serial (total-order) realization iff `|L|=1`.  *Proof.*  A total order has one
linear extension; conversely for a word `w` in `L`, put events in the total
order read by `w` and label them by the letters of `w`.  This is consistent
with the census (`serial` forced-false counts equal the number of classes with
more than one word; singleton languages are never forced false).

## 5. Trace-level dependence vs event-level causal comparability

For each language `L` we computed
`I_L = {(a,b): a!=b, for all u,v, uabv in L iff ubav in L}` and the
complementary dependence pairs `D_L`, then verified `L` is closed under swaps
of adjacent `I_L` pairs.  Across all 15 settings (13088 world records):

* `trace_closure_violations = 0`;
* `event_comparability_not_in_language_dependence = 1947` (at least one
  comparable cross-type occurrence pair is missed by `D_L`);
* `language_dependence_not_in_event_comparability = 0`.

Minimal gap witness: the unique chain `0<1<2` with distinct labels
`(0,1,2)`, language `L={abc}`.  `I_L={(0,2)}` because 0 and 2 are never
adjacent in the unique word, so `D_L={(0,1),(1,2)}`, while event-level
comparability between types is all three pairs `{(0,1),(0,2),(1,2)}`.  Thus
even a uniquely recoverable world has an adjacent-swap trace dependence that
is strictly weaker than its event-level causal order.  This is a concrete
instance of the classical caveat that a trace language need not determine a
unique intended independence alphabet (`prior_art.md` §1); recovery of the
poset in Proposition 1 uses "precedes in every word", not adjacent-swap
closure.  For binary alphabets with `n<=5` we observed no missing event
comparability (all 1947 records arise in ternary settings), a bounded fact,
not a general binary theorem.

## 6. Silent (unobserved) events

Add `m` unobserved events of type `tau` and delete them from every projected
word.  Base world: `a<b` (`n=2, k=2`), projected language `{ab}`.

* **Chain prelude**: `m` silent events ordered `s_0<...<s_{m-1}<0<1`.
  Projected language is `{ab}` for every `m=0..4`; `width=1`,
  `tick_layered/equigraded/ranked=True`; `height` is `[2,3,4,5,6]`.
  Hence no finite observed log bounds causal depth once silent internal
  events are permitted, even with injective observed labels.
* **Antichain extension**: base chain `0<1` plus `m` silent events
  incomparable to all.  Projected language remains `{ab}`; `height=2`,
  `width=[1,2,3,4,5]`, and `tick_layered=[True,False,False,False,False]`.
  Hence silent events can unboundedly raise width and can flip an individual
  world's `tick_layered` from true to false without changing the log.
* **General observation (proved).**  Let `W'` have observed events `O` and
  silent events `S`; let `W_O` be the induced poset on `O` (restriction of
  `W'`'s full relation, including silent-mediated comparisons) with observed
  labels.  The projected log language of `W'` equals `L(W_O)`: projections of
  linear extensions of `W'` are linear extensions of `W_O`, and every linear
  extension of an induced subposet extends to a linear extension of the full
  poset.  Since `tick_layered` (transitive incomparability) is inherited by
  induced subposets, `L` has a silent-extended tick-layered realization iff it
  has an observed-only tick-layered realization.  So silent events do **not**
  enlarge the modal possibility set, but they make an individual world's
  depth, width, and tick-layeredness unidentifiable; our certificate families
  demonstrate both effects.

## 7. Interpretation for Necessary Spacetime of Computation

1. **Observable event logs do not identify causal depth, concurrency width,
   seriality, or global tick-layeredness in general.**  The minimal proper
   witnesses show the failure already at `n=3,k=2` (and forced-global-clock
   refutation at `n=3,k=3` and `n=4,k=2`).  Exact depth/width are only
   bounds/derived invariants unless observations are refined (e.g., injective
   labels).
2. **A global layered clock is sometimes refutable, sometimes forced, and
   sometimes undecidable from the same kind of log.**  The modalities are
   observable properties of `L` even when the individual world property is
   not; this is a sharp finite demonstration of "hidden clock assumptions."
   Refutation pertains to the strong tick-layer specialization (weak order),
   not to every conceivable clock.
3. **Finer observation restores identifiability, but not automatically at the
   label-dependence level.**  Injective labels recover the poset exactly
   (Proposition 1), while adjacent-swap trace dependence can still miss
   mediated causal comparisons (`abc` chain).  Coarsening observation creates
   interchangeability classes whose sizes and property spreads are exact and
   finite.
4. **Unobserved internal events destroy depth/width identifiability
   completely without changing the projected language** (unbounded chains and
   antichains), while modal clock possibility is invariant under silent
   extension.  Any claim of necessary spacetime depth from behavior must
   either forbid silent events or bound them.

## 8. Limitations and residual risks

* **Observation model is idealized.**  The observer sees the complete finite
  log language of *all* linear extensions, noiselessly.  Real observers see a
  sampled subset, a finite prefix, projected sensor events, or noisy timing;
  identifiability profiles may differ (usually worsen) under those
  restrictions.  No claim is made for incomplete logs.
* **World class is restricted.**  Finite strict posets with all events
  occurring exactly once and total type maps.  No conflict/branching event
  structures, no probabilities/multiplicities, no infinite runs, no processes
  with state or message channels, no metric/topological geometry.  `height` is
  poset causal depth, not physical duration.
* **Clock notions.**  `tick_layered` is exactly weak order / ordinal sum of
  antichains, a strong synchronized global tick clock.  `equigraded` is
  uniform maximal-chain depth; `ranked` is local cover rank.  Refuting
  `tick_layered` does not refute weaker clocks or partial synchronizers, and
  proving `tick_layered` does not construct a physical clock resource.
* **Bounded model checking, not asymptotic classification.**  Census covers
  `n<=5, k<=3`; unique labels `n<=5`; silent extension `m<=4`.  Statements
  about "all settings" refer to the 15-row grid.  Propositions 1–3 and the
  silent induced-poset observation are separately argued; interval attainment
  and trace-dependence counts are finite checks only and may change for larger
  `n,k`.
* **Verifier independence is algorithmic, not formal.**  `verifier.py` shares
  the mathematical definitions and certificate schema (otherwise it could not
  check the intended claims) but reimplements linear extensions, properties,
  tick search, world enumeration, and dependence checks independently and
  never imports `core.py`.  There is no Lean/Coq formalization here.  Mutation
  tests are 15 finite corruptions of the certificate payload; they demonstrate
  rejection of those attacks, not universal verifier correctness.
* **Prior-art search is modest.**  `prior_art.md` records inspected URLs,
  theorem labels, snippets, and caveats (including 404s and tertiary sources);
  not a systematic priority proof.  Exact finite computations are new
  formulations/experiments at most; adjacent theory is classical.
* **Arithmetic.**  No float is used for central claims; results.json is
  recursively checked for floats in tests and verifier.  Fractions appear only
  as reduced `[numerator, denominator]` pairs.

## 9. Open questions

1. Characterize exactly which finite log languages have a `tick_layered`
   realization (weak orders factor into consecutive blocks with full
   permutation closure per block); is there a clean word-factorization
   criterion?  What is the minimal `n` for forced non-tick languages as a
   function of `k` (observed: binary needs `n=4`, ternary `n=3`; `k=1` never)?
2. Does the no-gap interval property for realized `height` and `width` hold
   for all `n,k`?  Our finite scan finds 0 gaps up to `n=5`; seek a proof or
   a counterexample at larger `n`.
3. Extend the census to `n=6` (318 unlabelled posets) and to conflict event
   structures, partial observation (projection away a subset of types),
   incomplete logs, and probability/rational weights; how do the
   identifiability profiles and forced-clock verdicts change?
4. Is there a useful finer/weaker clock notion (e.g., exists an acyclic
   dependency ranking, local clock with bounded skew, or a subset of ticks)
   that is identifiable in more cases than `tick_layered`?  Link to the
   program's no-primitive-global-clock commitment: which synchronization
   structures are truly forced by finite logs?
5. Formalize the core finite propositions in Lean (nonvacuity, no
   `sorry`/`native_decide`, exact statement correspondence) and connect to
   the Round-32 causal-profile work.

## 10. Concise synthesis points for the supervisor

* Built self-contained exact lab at `experiments/nstc_inaugural/exact_lab/`
  (README, core, independent verifier, run_all, results.json, pytest suite
  including 15 adversarial mutations, prior_art, report).
* New finite inverse question: event-log identifiability/interchangeability of
  finite causal worlds under coarse observable types.
* Exact census: 15 settings, 3018 language classes, 13 minimal proper
  witnesses; non-identifiability of height/width/seriality/tick-layeredness/
  equigradedness/rankedness; forced-false tick-layered languages at
  `(n=3,k=3)` and `(n=4,k=2)`; forced-true tick witness with varying depth.
* Positive results: injective labels uniquely recover the exact poset
  (`n<=5` verified; Proposition 1); height pinned while width varies; exact
  height/width interval attainment (0 gaps in grid).
* Trace dependence `D_L` strictly weaker than event-level comparability in
  1947/13088 records (0 trace-closure violations, 0 reverse gaps); silent
  events give unbounded depth/width and flip tick-layeredness while preserving
  projected log.
* Limits: finite bounds `n<=5,k<=3`, complete noiseless log model, conflict-free
  finite posets, `tick_layered` is one strong clock specialization; no
  asymptotic or Lean claims here.
