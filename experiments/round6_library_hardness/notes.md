# Lane 7 — Round 6: complexity of optimal subset compilation and cache placement

**Status labels:** proved, independently reproduced, numerically supported,
conjectural, refuted. All computations in this lane are exact integer or
exact `Fraction` arithmetic over declared finite instances. The machine
ledger is `claims.tsv`; deterministic results are `results.json` with
`manifest.json`. **No exponent, average-case frequency, or physical cost
model is inferred from finite panels.**

## 1. Question and headline answer

Round 5B (`experiments/r5b_library`) priced a heterogeneous catalog under an
explicit scalar accounting and reduced single-host static selection to a
0/1 knapsack, without stating a complexity theorem, exact reduction domain,
or approximation bounds. This lane supplies those reductions and separates
the exact domain from the restricted CA-catalog metric family.

**Headline:** in the abstract declared-metrics library model, static subset
compilation is exactly 0/1 knapsack (weakly NP-hard in binary encoding,
polynomial via capacity DP when sizes are unary or explicitly listed), and
bypass-enabled offline cache placement reduces exactly to weighted interval
selection with per-segment capacities and contains knapsack as the
two-pass specialization; strong NP-hardness of general caching is prior art
(Folwarczný–Sgall 2015, page sizes {1,2,3}). In the **explicit** CA catalog
representation inherited from Round 5B (each type lists its `w` local rules),
static subset compilation is polynomial time because the effective capacity
is at most `8 * sum(w) = O(input length)`. A task-coverage extension (one
compiled program may serve several tasks) gives an exact Set Cover
reduction. Multi-host placement contains static knapsack at `H=1`, and for a
fixed globally compiled set decomposes into independent per-host knapsacks.

## 2. Accounting assumptions (exact domain)

All positive results use the exact `experiments.r5b_library.core` accounting
without silently changing units:

- A type `i` has nonnegative integer metrics: program storage `p_i`,
  program compile gates `q_i`, program runtime gate evaluations per block step
  `g_i`, per-instance direct-table storage `t_i`, table compile gates `b_i`,
  state bits `w_i`; multiplicities `n_i`, horizon `h >= 1`, and nonnegative
  integer scalar weights `(lambda, mu)`.
- `scalar = total_storage_bits + lambda * compile_gates
  + mu * runtime_operations`, where `runtime_operations` is the declared sum
  of table lookups and program gate evaluations. State bits are identical in
  compiled and fallback designs and cancel in per-type deltas.
- A shared compiled library stores one program per compiled type; every
  uncompiled instance uses its own direct table. A static capacity `B` bounds
  total shared program storage.
- The **CA catalog** fixes `p_i = q_i = 8 w_i`,
  `t_i = b_i = 4 * 2^{w_i} * w_i`, `g_i = w_i`, with `rules` an explicit
  list of `w_i` 8-bit local rules.
- The **abstract reduction domain** lets all metrics be arbitrary declared
  nonnegative integers (compile/runtime metrics may be 0). This is the
  standard heterogeneous-library accounting model; the reductions are *not*
  claimed to be realizable by the restricted CA-catalog metric family.
- Dynamic cache: one cache of bit capacity `B` holding a resident subset
  with total program storage `<= B`; each request executes the compiled
  program; a miss pays `q_i` compile gates and may insert the program,
  evict any feasible subset, or bypass insertion. Runtime program gate
  evaluations are identical across policies and reported separately. The
  exact cache objective used in this lane is compile gates.
- Coverage extension (clearly flagged as a variant): each compiled program
  covers a subset of tasks, costs a declared storage once, and every
  uncovered task pays a declared fallback penalty. The Round-5B additive
  model is the disjoint-coverage special case (one program per type).
- Multi-host placement: compile a program once globally if placed on any
  host, pay program storage per host copy, and use per-instance tables where
  not placed; per-host capacities are in bits.

## 3. Static subset compilation: exact complexity and bounds

### 3.1 Theorem 1 (exact 0/1-knapsack equivalence; proved)

Let a 0/1 knapsack instance have `m` items with positive integer weights
`a_i`, nonnegative integer values `v_i`, and integer capacity `C`. Construct
one library type per item with `n_i = 1`, `h = 1`, `(lambda, mu) = (0, 0)`,
`state_bits = 0`, program storage `p_i = a_i`, table storage
`t_i = a_i + v_i`, and zero compile/runtime metrics. Then for every feasible
compiled subset `S` (`sum_{i in S} a_i <= C`):

```
scalar(S) = sum_{i not in S} (a_i + v_i) + sum_{i in S} a_i
          = table_only_scalar - sum_{i in S} v_i.
```

Hence minimizing scalar is exactly maximizing `sum_{i in S} v_i` subject to
`sum_{i in S} a_i <= C`; optimal subsets and optimal values correspond
one-to-one. The r5b functions `enumerate_subsets` and
`subset_knapsack_dp` recover the source optimum on all **5,103** exhaustive
`m=3` instances with `a_i, v_i in {1,2,3}` and `C` from `0` to `sum a_i`
(0 mismatches; `tests/test_round6_library_hardness.py`).

### 3.2 Corollary 1.1 (weak NP-hardness, pseudo-poly DP, FPTAS)

Because the reduced problem is the general 0/1 knapsack problem, static
subset compilation in the abstract accounting model is weakly NP-hard with
binary-encoded sizes (Karp 1972; standard), solvable exactly by the
`O(m * min(B, sum p_i))` capacity DP already in `r5b_library`, and admits
the standard FPTAS by value/weight scaling (Ibarra–Kim 1975). The reduction
is exact for arbitrary declared metrics; it does not require CA semantic
realizability.

### 3.3 Theorem 2 (tractability for the explicit CA catalog; proved)

In the explicit CA catalog representation, every type carries its `w_i`
local rules, so input length is at least `sum_i w_i`. Since
`p_i = 8 w_i`, any capacity `B` is equivalent to
`B_eff = min(B, sum_i p_i) <= 8 * sum_i w_i`. The collapse
`scalar(S) = table_only + sum_{i in S} Delta_i` with item weight `p_i`
therefore uses at most `B_eff + 1` DP capacity states per item and

```
DP work <= m * (8 * sum_i w_i + 1) = O((sum_i w_i)^2)  for m <= sum_i w_i.
```

For the six-type Round-5B catalog (`sum w_i = 18`, total program storage
`144` bits), the DP has at most 145 capacity states and work bound `6 * 145
= 870`; at capacity 48 the bound is `6 * 49 = 294` states. Exhaustive and DP
optima agree for capacities `{none, 0, 16, 48, 96, 144, 200}` (0
mismatches). Thus the exact r5b CA-catalog static problem is **not** NP-hard
under the explicit rule-list representation. Whether a *succinct* CA catalog
(width in binary, uniform rule implicit) is NP-hard is not settled here and
is recorded as an open boundary rather than claimed.

### 3.4 Exact small-instance approximation bounds

The exhaustive 5,103-instance panel gives exact comparisons:

- Fractional-knapsack LP relaxation is a valid upper bound (0 violations)
  and satisfies `LP < 2 * OPT` on the panel; the worst ratio is exactly `2`
  at weights `[1,2,3]`, values `[1,1,3]`, `C=2` (`LP=2`, `OPT=1`).
- Plain density-ordered greedy has **no constant approximation guarantee**:
  weights `[1,10]`, values `[10001,100000]`, `C=10` gives greedy value
  `10001` versus `OPT=100000` (ratio `10001/100000`); on the small panel its
  minimum ratio is `1/3` (`weights=[1,3,3]`, `values=[1,1,3]`, `C=3`) and it
  is suboptimal on 223 / 5,103 instances.
- Density greedy augmented by the best single fitting item satisfies
  `value >= OPT/2` on all 5,103 panel instances (0 violations; slack witness
  `[6,5,5]`, values `[7,5,5]`, `C=10`: `7` versus `OPT=10`).

These are declared-basis bounds for the exact 0/1-knapsack reduction, not
claims about an online or distributional library workload.

## 4. Dynamic offline cache: interval formulation and reductions

### 4.1 Lemma 3 (exact interval-selection characterization; proved)

For a request sequence `sigma`, let `B0 = sum_t q[sigma_t]` be the all-miss
baseline. For each type `i` and each consecutive pair of its request
positions `a < b`, create an interval `[a, b)` with size `p_i` and weight
`q_i`. A bypass-enabled cache policy is equivalent to selecting intervals so
that on every elementary segment `s` (between request `s` and `s+1`), the
sum of sizes of selected intervals covering `s` is `<= B`, with exact
compile-gate cost

```
compile_gates(selected) = B0 - sum_{selected intervals} q_i.
```

Proof sketch: a hit at the later request `b` occurs exactly when the type
was resident continuously since its previous request `a`; selected intervals
therefore correspond to hits, and the cache contents after request `s` are
precisely the selected intervals covering segment `s`. Conversely, any
pointwise-feasible interval subset is realized by retaining requested types
whose next interval is selected and bypassing the rest. This is an
independent exact formulation of the r5b `cache_dp` state DP; on **2,520**
checks (3 abstract types, sequence lengths 2–5, capacities 0–6) the two
optima agree with 0 mismatches. On the same panel, the exact optimum is
bounded below by one compile per distinct requested type and above by the
all-miss baseline (0 violations each); it lies strictly between these bounds
on **384** checks, with worst lower-bound ratio `5` (sequence `[0,0,0,0,0]`,
capacity 0, lower bound 2, exact cost 10).

**Bypass is not a cosmetic convention.** With abstract equal `p=q` pages
`P0(size=1,cost=1)`, `P1(size=2,cost=2)`, capacity 2, sequence `[0,1,0]`:
bypass-enabled `cache_dp` costs **3** compile gates (2 misses, 1 hit)
while mandatory insertion costs **4** (3 misses), because mandatory insertion
evicts `P0` to load `P1`. The r5b model is bypass-enabled; any hardness
citation must state its bypass convention.

### 4.2 Theorem 4 (explicit knapsack reduction for bypass-enabled cache; proved)

Given a 0/1 knapsack instance `(a_i, v_i, C)`, make type `i` an abstract
program with `p_i = a_i` (size) and `q_i = v_i` (compile cost), and use the
request sequence

```
sigma = [0, 1, ..., m-1, 0, 1, ..., m-1].
```

Each type has exactly one consecutive-request interval between its two
requests, covering segments `i, i+1, ..., m+i-1`; all `m` intervals overlap
on segment `m-1` between the two passes, and every segment sees a subset of
those intervals. Hence a selected interval set is feasible iff its total
size is `<= C`, and

```
cache_opt_compile_gates = 2 * sum_i v_i - knapsack_opt.
```

Exhaustive verification over **5,508** instances (`m=2,3`, `a_i,v_i in
{1,2,3}`, `C` from `0` to `sum a_i`) gives 0 mismatches against
`cache_dp` and against the interval-selection solver. This proves weak
NP-hardness of bypass-enabled offline cache optimization in the abstract
weighted-size/weighted-cost model by an explicit reduction whose transformed
instance has sequence length `2m`.

### 4.3 Corollary 4.1 (strong hardness of general caching is prior art; reported + domain map)

Folwarczný–Sgall (2015, arXiv:1506.07905v1, abstract read in the Round-5B
source audit R5B-S47) report that general caching with pages of different
sizes and fault costs is **strongly NP-hard even when page sizes are limited
to `{1,2,3}`**, in the fault model (unit fault cost) and the bit model
(fault cost = size), with a short proof also for `{1,2,3}` and arbitrary
costs. Exact domain mapping to this lane: identify page size with
`program_storage_bits` and fault cost with `program_compile_gates`; in the
bit model with CA widths `w_i in {1,2,3}` one has `p_i = q_i = 8 w_i`, so a
cache capacity `K` maps to `8K` bits and total compile gates equal `8` times
the bit-model fault cost. Unit-size paging is the polynomial baseline
(offline MIN is optimal, Belady 1966; LRU/FIFO are `k`-competitive,
Sleator–Tarjan 1985).

Caveat (recorded, not hidden): the cited abstract-level audit did not pin
whether the standard general-caching model permits bypass or mandates
insertion. Lemma 4.1's witness shows the variants differ. Therefore the
strong hardness statement is recorded as **reported standard prior art for
the standard general-caching model**, while the exact bypass-enabled
`cache_dp` model has an unconditional *weak* NP-hardness proof from
Theorem 4; whether strong hardness transfers verbatim to bypass-enabled
`cache_dp` is not re-proved here (open convention check).

## 5. Task-coverage extension and Set Cover

### 5.1 Model and Theorem 5 (exact Set Cover reduction; proved)

The additive Round-5B library model has one program per type, so its
selection problem is knapsack, not general set cover. To model a program
library where one compiled program can serve several tasks (e.g. several
region types sharing an implementation) and an uncovered task pays a
fallback penalty, declare programs `P` with `storage_bits` and covered task
sets `covers(p)`, and task penalties `c_t`; cost is

```
sum_{p selected} storage_bits(p) + sum_{t uncovered} c_t.
```

Given a Set Cover instance with universe `U` and `m` sets `S_1..S_m`, make
one program per set with storage 1 and `covers = S_i`, and give every task
penalty `m+1`. Then `min coverage cost <= k` iff a cover of size `<= k`
exists, for every `k <= m` (any non-cover pays at least `m+1 > m`). On all
**98** families of 1–4 distinct nonempty subsets of a 3-element universe,
exact minimum cover size equals exact coverage cost and all `k`-decision
answers agree (0 mismatches). This is a model extension, explicitly not the
additive r5b single-program-per-type problem.

### 5.2 Standard hardness/approximation context

Set Cover has `(1-epsilon) ln n` inapproximability (Feige 1998) and budgeted
maximum coverage is NP-hard (Khuller–Moss–Naor 1999). For the cardinality
maximum-coverage variant, deterministic greedy reaches
`1 - 1/e ~= 0.63212`; on the 98-family panel × all `k` (392 checks), the
minimum greedy/exact coverage ratio is exactly `1` on these tiny instances.
No claim is made that tiny-instance empirical ratios approximate the
worst-case bound.

## 6. Multi-host placement

### 6.1 Structure and reductions (proved)

- **H=1 is static subset compilation.** One host with multiplicity vector
  `n_i`, capacity `B`, weight `(lambda, mu)` gives exactly the same scalar
  as `enumerate_subsets`; verified on **315** CA-catalog cases (counts
  0–3, capacities `{0,16,24,48,96}`, `h=2`, weights `(1,20)`, 0
  mismatches). Hence the knapsack reduction and weak NP-hardness transfer to
  multi-host placement by setting `H=1` (and `H>=1` generalizes it).
- **Fixed globally compiled set `G`.** If `G` is the set of types compiled
  at least somewhere, then once `G` is fixed, each host `h` independently
  chooses `S_h subseteq G` with `sum_{i in S_h} p_i <= B_h`; the host-local
  benefit of placing `i` is additive and independent across hosts. The only
  cross-host coupling is the global compile cost `lambda * sum_{i in G} q_i`
  and the requirement `union_h S_h = G`. Thus exact optimization is an
  outer fixed-charge choice (exponential in `m` in general) over an inner
  per-host 0/1 knapsack.
- **Valid relaxation lower bound.** Ignoring all capacity constraints and the
  global compile cost, sum the cheaper of table fallback and compiled-copy
  cost for each `(host, type)` pair (plus always-paid state bits):
  `LB = sum_{h,i} [n_{h,i} w_i + min(n_{h,i}(t_i + lambda b_i + mu h),
  p_i + mu n_{h,i} h g_i)]`. Every feasible placement has scalar cost
  `>= LB`; verified 0 violations on 315 H=1 cases and on the 24-case H=2
  panel.

### 6.2 Small H=2 exact panel (numerically supported)

24 seeded cases (seed 20260607, 3 CA catalog types, `H=2`, counts 0–3,
capacities from `{(16,16),(16,24),(24,24),(24,40),(40,40)}`, presets
balanced/runtime_moderate/runtime_high): exact enumeration beats all-local
tables in 16/24 cases and beats the host-independent optimum in 9/24 cases;
the exact/lower-bound ratio is at most `805/141` (sample cases in
`results.json`). This is a small exact witness panel, not a frequency claim.

## 7. Negative results, limits, and open risks

1. **Exact domain matters.** The static knapsack reduction uses arbitrary
   `p_i, t_i`; the CA catalog has `p_i=8w_i` and `t_i=4*2^{w_i}w_i`, and its
   explicit rule-list encoding makes static selection polynomial. Do not
   cite this lane as NP-hardness of the explicit CA catalog.
2. **Succinct CA catalog open.** Width-in-binary/uniform-rule succinct
   catalogs break the `sum w_i` input-length bound, but whether the
   constrained CA metric family embeds NP-hard knapsack/caching instances is
   not shown; record as open.
3. **Strong cache hardness convention.** Folwarczný–Sgall hardness is cited
   at abstract level for the standard general-caching model; bypass-enabled
   vs mandatory-insertion semantics differ on an explicit small witness.
   Our own unconditional cache hardness proof is weak (knapsack).
4. **Coverage extension is a variant.** Set Cover reduction needs one
   program to cover multiple tasks with penalties, which is not the r5b
   additive one-program-per-type model; the additive model is the disjoint
   special case.
5. **No exact approximation for general caching here.** Strong hardness
   rules out a general FPTAS; our exact small-instance solver is exponential
   in `m` and the interval formulation is exact, not an approximation
   algorithm. LP/integrality gaps for general interval packing are not
   bounded in this lane.
6. **Scalarization/units.** All bounds are for the declared exact integer
   scalar and separately reported components; no physical energy, wall-clock
   timing, average-case workload frequency, or asymptotic exponent is
   asserted. Abstract reduction metrics are not CA-semantic realizations.

## 8. Reproduction, files, manifest

Files:
- `experiments/round6_library_hardness/core.py` — reductions, solvers,
  bounds, exhaustive panels.
- `experiments/round6_library_hardness/run_benchmark.py` — deterministic
  driver writing `results.json` and `manifest.json`.
- `experiments/round6_library_hardness/results.json`,
  `manifest.json`, `claims.tsv`, `notes.md`.
- `tests/test_round6_library_hardness.py` — exact verification, exhaustive
  panels, independent checks, manifest reproducibility.

Commands from repository root:

```bash
python3 -m experiments.round6_library_hardness.run_benchmark
python3 -m pytest -q tests/test_round6_library_hardness.py
```

Deterministic seed: `20260607`; no wall-clock or unseeded randomness is used
for numerical results. Verification totals from the committed run:
5,103 static knapsack reduction checks (0 mismatches), 2,520 interval/cache
equivalence checks (0 mismatches), 5,508 cache knapsack reduction checks
(0 mismatches), 98 coverage families / 392 greedy checks (0 decision
mismatches), 315 H=1 placement checks (0 mismatches), 24 H=2 placement
cases (0 LB violations).
