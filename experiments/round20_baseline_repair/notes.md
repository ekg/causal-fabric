# Round-20 lane `round20_baseline_repair`

Owner `round20-baseline-repair`, prefix `R20BASE-`. Baseline commit `2fa96cc`.
This lane independently reproduces the Round-19 baseline repair from message
functions and collision sets, without importing `round19_gap` or reusing its
profile/clique solver.  All arithmetic is exact `int` / `fractions.Fraction`;
no floats, RNG, clock, third-party library or sibling import occur in owned
modules.  Bounded scans certify finite statements only.

Run:

```bash
python3 -m experiments.round20_baseline_repair.run_all
python3 -m pytest -q tests/test_round20_baseline_repair.py
```

## 1. Independent model

Let `X = {0,1,2,3}`.  A message on an edge is a function `m: X -> A`; only its
kernel matters, and we encode it by its value tuple.  Define its collision set
`C(m) = {{x,y}: x<y, m(x)=m(y)}`.  Two messages are pairwise injective (their
meet is the discrete partition) iff `C(m_i) ∩ C(m_j) = ∅`.  This is equivalent
to the kernel-partition meet condition of the Round-19 BRIEF: the common
refinement is discrete iff no unordered input pair is identified by both maps.
For a 7-edge broadcast gadget with all 21 pair outputs having identity kernel,
a realization is a multiset of 7 messages with pairwise disjoint collision sets.
Class count is `q = |image(m)|`, and exact log-product cost is `log2(prod_i q_i)`.

## 2. Witness and exhaustive enumeration

The witness rows are

`0011, 0101, 0110, 0123, 0123, 0123, 0123`.

All 21 pairwise meets are discrete (`pairwise_meet_class_counts` all 4).  The
first three rows are self-non-injective balanced binary partitions; the four
`0123` copies are discrete and self-injective, so repeated discrete partitions
are legal in the message model.  Class profile `(2,2,2,4,4,4,4)`, product
`2^3 · 4^4 = 2048`.

The independent exhaustive check enumerates all `C(15+7-1,7)=116280` multisets
of 7 from the 15 partitions (constants included) and finds 158 pairwise-injective
multisets with unique optimal multiset product 2048.  The all-distinct variant
enumerates `C(15,7)=6435` subsets: the unique feasible subset has profile
`(3,3,3,3,3,3,4)` and product `2916 = 4·3^6`; it is not the standard message
model and is kept only as a labelled variant.

## 3. Collision bound and R4*

On a 4-set, the minimum number of identified unordered pairs for a `q`-class
partition is `a(1)=6, a(2)=2, a(3)=1, a(4)=0`; balanced block sizes minimize
this by convexity.  Pairwise injectivity makes the 7 collision sets pairwise
disjoint, so `Σ_i a(q_i) ≤ C(4,2) = 6`.  Pointwise, `q^2 2^{a(q)} ≥ 16` for
`q=1,2,3,4` (64, 16, 18, 16), hence multiplying over 7 messages gives
`(Π q_i)^2 ≥ 16^7 / 2^6 = 2^22`, so `Π q_i ≥ 2^11 = 2048`.  The witness attains
equality.  Integer profile search under `Σ a(q_i) ≤ 6` returns unique minimum
2048, profile `(2,2,2,4,4,4,4)`.

R4* uses the exact averaging inequality `Σ 1/q_i ≤ (n−1)/n + m/n = 5/2` plus
pairwise capacity `q_i q_j ≥ 4` and integrality.  Both `q_i ∈ [1,4]` and the
historical nonconstant domain `q_i ∈ [2,4]` give minimum product `1458 = 2·3^6`
with profile `(2,3,3,3,3,3,3)`.  R4c gives 2048; the combined valid bound
`max(R4*, R4c) = 2048` equals the exact realizable minimum, so the standard
model combined gap is zero.  R4* alone leaves the diagnostic exact log-product
gap `log2(2048/1458) = log2(1024/729)`, verified exactly to lie in
`(49/100, 50/100)` by comparing `(1024/729)^100` with `2^49` and `2^50`.

## 4. Cost conventions

Two conventions must not be mixed:

* Exact log-product convention: `P* = 2048 > R4* = 1458`, with combined bound
  2048 and zero combined gap.
* Fixed-length per-edge ceiling convention: witness profile
  `(2,2,2,4,4,4,4)` has ceiling sum `3·1 + 4·2 = 11` (= exact `log2 2048`).
  The R4*-optimal profile `(2,3,3,3,3,3,3)` has exact log cost `1 + 6 log2 3`
  (non-integer) but ceiling sum `1 + 6·2 = 13`.  The valid ceiling lower bound
  derived from `R4* = 1458` is `ceil(log2 1458) = 11`, and the minimum ceiling
  sum over all R4*-feasible profiles is also 11.  Thus "13 vs 11" is an
  artifact of comparing the ceiling sum of the minimum-exact-product profile
  with the witness, not a contradiction.

## 5. Repository scan at baseline `2fa96cc`

The scan is an exact point-in-time inventory (path, line, category, verdict in
`results.json` under `repo_reflexive_clique_qmin_scan_inventory`):

* **No live standard-model solver error found.**  `round19_gap/core.py` line 846
  passes `include_self=not distinct_only`; lines 865/872 special-case repeated
  discrete partitions in the standard path.
* **Reviewed distinct-only code/statistics:** `_orthogonality_graph` (lines
  783–793) uses `i<j`; `_orthogonality_bitsets`/`_get_bitsets` default
  `include_self=False` (lines 796, 813); `max_clique_size` (line 953) and its
  test comment (tests/test_round19_gap.py:329) report 7 distinct partitions
  (one discrete vertex plus six 3-class vertices).  These are correct for the
  distinct-only statistic but must not be read as the maximum repeated-message
  count.
* **Latent dead code:** `bush_bound_product` (line 668) and `bush_bound_graph`
  (line 760) hard-code `q ≥ 2`; neither has a call site in the live solver.
* **Historical/refuted records:** audit-lane references and notes explicitly
  label the old irreflexive distinct-only error and 2916 variant.
* **Arithmetic typo:** `2916 = 2·3^6` (which equals 1458) appears in
  `experiments/round19_gap/historical_ledger.md:4`,
  `experiments/round19_gap/claims.tsv:9`, `claims.tsv:5184`, and
  `manuscript_necessary_organization.md:432,466`; correct is `2916 = 4·3^6`.
* **Stale coordinator-owned root docs:** `COUNTEREXAMPLES.md:204`,
  `GOAL_SPEC.md:285`, `README.md:107`, `REFINEMENT.md:59`, `STATUS.md:47`,
  `report_round19.md:15` still present the refuted 2916 / Δ=1 / Δ(tG*)=t
  values as current.  Root files are not edited by this lane.

## 6. Historical refuted ledger

At snapshot `64cb316`, R19GAP-07/08/09/10/11 asserted `G*` minimum product 2916,
`R4* = 1458`, `Δ = 1` bit and `Δ(tG*) = t` for the standard model.  These are
refuted by the independent repeated-discrete witness (2048) and the collision
bound R4c (2048).  The distinct-only variant remains a labelled non-model
variant with optimum 2916 (and additive 1-bit gap against R4* alone).  The
512-network census and 3-edge structural counterexample are unaffected.  Full
ledger: `historical_ledger.md`.
