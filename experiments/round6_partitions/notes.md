# Round 6 lane 4 — General-k port-partition theorem

Owner: lane 4. Scope: static tensors on labeled ports over a field `K`, with
minimization over **all** `k`-block port partitions (nonempty blocks), plus
comparison to prescribed block-size optimization and Bell-product graph
tensors on vertex ports. All finite certificates are exact GF(2) ranks,
exact `fractions.Fraction` ranks, or exact integer graph cut sizes. No SVD or
floating-point value is used as certificate evidence; the only floats in
`data/results.json` are explicitly labelled `log2` displays of certified
integer ranks.

Files owned by this lane:

- `experiments/round6_partitions/theory.py` — closed-form `m(n,k)`, sum bound,
  CP bound formulas, exact graph partition formulas and exhaustive graph
  panel.
- `experiments/round6_partitions/tensors.py` — GHZ/W constructions, exact GF(2)
  cut-profile checks, explicit rational full-cut tensor mask 5804, exact
  rational Bell-product graph cut-rank checks, W5 GF(2) CP-rank certificate.
- `experiments/round6_partitions/exhaustive.py` — exact partition-cost tables
  for all 256 3-qubit and all 65,536 4-qubit GF(2) tensors.
- `experiments/round6_partitions/run_checks.py`,
  `data/results.json`.
- `tests/test_round6_partitions.py`, `claims.tsv`, `notes.md`.

Reproduction (about 10.5 s for `run_checks`, about 10.5 s for the test file):

```bash
python3 -m experiments.round6_partitions.run_checks
python3 -m pytest -q tests/test_round6_partitions.py
```

## 0. Status labels and conventions

- **proved**: algebraic/combinatorial proof in these notes and/or exact
  exhaustive finite verification over the stated finite domain.
- **exact certificate**: exact integer/GF(2)/Fraction computation recorded in
  `data/results.json` and reproducible by `run_checks.py`.
- **standard external fact**: a classical fact used as an explicit premise and
  not re-proved here; cited in the claim row.
- **coverage-limited negative / exhaustive finite result**: holds only over the
  explicitly stated finite domain (all 3/4-qubit GF(2) tensors, graphs up to
  `n=7`, etc.).
- **open**: unsolved gap recorded in Section 8; no extrapolation is claimed.

Conventions:

- Port set `L = {1,...,n}`; a `k`-block partition `pi = {B_1,...,B_k}` is an
  unordered partition of `L` into `k` nonempty blocks, `2 <= k <= n`.
- Local dimension `d` per port for the uniform-dimension theorem (`d=2` for
  qubit ports); `d_B = prod_{i in B} d_i` in general.
- Cut rank across a block: `R_B(T) = rank_K(T_{B | L\B})`, the matrix
  flattening rank.  The associated **log cut rank** is
  `lambda_B(T) = log2 R_B(T)` (the standard log-rank of the flattening
  matrix).  Report integer ranks; `log2` displays are monotone transforms.
- Objectives minimized over `k`-block partitions:
  - `M_cut^K(T;k) = min_pi max_B R_B(T)` (integer max cut rank);
  - `C_cut^K(T;k) = log2 M_cut^K(T;k) = min_pi max_B lambda_B(T)` (the
    log-rank minimax cost);
  - `C_sum^K(T;k) = min_pi sum_B lambda_B(T)` (sum cost);
  - `C_CP^K(T;k) = min_pi CP_K(T; pi)`, where `CP_K(T;pi)` is the minimum
    number of nonzero product tensors across the blocks of `pi`.
- For a `k`-block partition on a qubit tensor, merging blocks only coarsens
  the party structure: a product tensor across the blocks is a product tensor
  across the individual qubits, so `CP` is monotone under merging.
- Prescribed-size variants fix the block size multiset `(b_1,...,b_k)`; these
  are separate from the unrestricted `k`-block objective throughout.

## 1. Main theorem: uniform-dimension cut/log-rank collapse is tight

**Theorem 1 (general `k` cut-rank bound and tightness).** Let `T` be a nonzero
tensor on `n >= k >= 2` ports with local dimensions at most `d`. Define

```
m(n,k) = min( ceil(n/k), k-1 ).
```

(a) **Universal upper bound (any field).** For every `T` and every
`2 <= k <= n`,

```
M_cut^K(T;k) <= d^{m(n,k)},      C_cut^K(T;k) <= m(n,k) log2 d.
```

(b) **Tightness over infinite fields.** For `K = Q` or `C` and uniform local
dimension `d`, there exists a tensor `T*` whose flattening rank is maximal,
`R_B(T*) = d^{min(|B|, n-|B|)}`, for every nonempty proper `B subseteq L`
(a generic tensor: each rank-drop condition is a proper Zariski-closed
condition and a finite union of such sets cannot cover `K^{d^n}`).  For such
`T*`,

```
C_cut^K(T*;k) = m(n,k) log2 d = min_{b_1+...+b_k=n, b_i>=1} max_i min(b_i, n-b_i) * log2 d.
```

Thus the upper bound is exact for every `n >= k >= 2`, and the worst-case
unrestricted cut-rank minimax cost is the simple function `m(n,k)` of
`(n,k,d)` only.

**Proof of (a).**
For a block `B`, the flattening matrix has size `d^{|B|} x d^{n-|B|}` (at most
`d^{|B|}` rows and `d^{n-|B|}` columns), hence
`R_B(T) <= d^{min(|B|, n-|B|)} <= d^{|B|}`.
Two extremal partitions give the two terms in `min`:

1. **Balanced partition:** split `n` ports into `k` nonempty blocks of size at
   most `ceil(n/k)` (possible since `n >= k`).  Every block has
   `R_B <= d^{ceil(n/k)}`.
2. **Singleton peel:** take `k-1` singleton blocks and one block `B_0` of
   `n-k+1` ports.  A singleton cut has rank at most `d`; the big block's
   complement has `k-1` ports, so `R_{B_0} <= d^{k-1}`.  Hence
   `max_B R_B <= d^{k-1}`.

Combining gives `M_cut <= d^{min(ceil(n/k), k-1)}`.  The log version is
`log2` of the rank bound.  (If some local dimensions are smaller than `d`,
the same inequalities hold with the stated `d` as an upper bound.)

**Proof of (b).** For the generic full-cut tensor,
`lambda_B(T*) = min(|B|, n-|B|)`.  Therefore for a partition with block sizes
`b_i` the objective is `max_i min(b_i, n-b_i)` times `log2 d`.  The
combinatorial lemma below evaluates its minimum.

**Combinatorial lemma.** For integers `n >= k >= 2`,

```
min_{b_1+...+b_k=n, b_i>=1} max_i min(b_i, n-b_i) = min(ceil(n/k), k-1) = m(n,k).
```

Proof. Let `t = min(ceil(n/k), k-1)`.  Upper bounds:
- If `ceil(n/k) <= k-1`, choose `k` positive parts each at most
  `ceil(n/k)` (possible because `n <= k ceil(n/k)`); then every
  `min(b_i, n-b_i) <= b_i <= t`.
- If `k-1 < ceil(n/k)`, choose sizes `(n-k+1, 1, ..., 1)`.  The big block has
  `min(n-k+1, k-1) = k-1` (because `n >= 2k-2` when `k-1 < ceil(n/k)`), and
  every singleton has `min(1,n-1)=1 <= k-1 = t`.  So the max is `t`.

Lower bound: suppose a composition had `max_i min(b_i,n-b_i) = s < t`.
Then `s < k-1` and `s < ceil(n/k)`.  For each block, `min(b_i,n-b_i) <= s`
means either `b_i <= s` or `b_i >= n-s`.  If some block has `b_i >= n-s`,
the remaining `k-1` positive blocks sum to `n-b_i <= s`, forcing
`s >= k-1`, contradiction.  Hence all blocks satisfy `b_i <= s`, so
`n = sum b_i <= k s`, forcing `s >= ceil(n/k)`, contradiction.  Therefore
`s >= t`.  QED.

Exact exhaustive verification of both the max and sum composition formulas for
all `2 <= k <= n <= 10` is in
`results.combinatorial_lemmas` (`max_mismatches = 0`, `sum_mismatches = 0`).

**Corollary 1 (unrestricted cut rebundling saturates the simple invariant).**
Over `Q` or `C` and uniform local dimension `d`, the maximum over all tensors
of the unrestricted `k`-partition log-cut-rank cost equals exactly
`m(n,k) log2 d`, attained by a generic tensor.  So no unbounded
tensor-specific cut-rank cost survives unrestricted rebundling: the worst-case
value is a function of `(n,k,d)` only.  Individual tensors can be strictly
below the bound: a product tensor has `C_cut = 0`, and GHZ_n and W_n have every
cut rank `2` hence `C_cut = 1` bit for every `k >= 2` (Section 4).  The bound
is not a statement that every tensor attains it.

**Corollary 2 (sum of log cut ranks; singleton peeling is rewarded).** For
uniform qubit ports,

```
C_sum^K(T;k) = min_pi sum_B lambda_B(T) <= min(n, 2(k-1)) =: s(n,k),
```

and a generic tensor over `Q`/`C` attains equality.  Proof: each block satisfies
`lambda_B <= min(b_i, n-b_i)`.  For any partition, if all blocks have
`b_i <= n/2`, the sum is `n`; if one block has `b > n/2`, the sum is
`2(n-b) >= 2(k-1)` because the other `k-1` blocks are nonempty.  Hence the sum
is at least `min(n,2(k-1))` and this is achievable by the same two extremal
partitions (balanced when `n <= 2k-2`, singleton peel otherwise); a generic
tensor has equality in every `lambda_B <= min(b_i,n-b_i)` term.  This makes
explicit why the sum objective visibly rewards unbalanced singleton peeling
(the `k-1` singleton terms cost only `1` bit each, and the big block costs at
most `k-1` bits).

## 2. CP/tensor rank: finite-k upper bound, generic lower bound, non-collapse

**Theorem 2 (CP-rank bounds and non-collapse).** Let `T` be a tensor on `n`
qubit ports (`d=2`), `2 <= k <= n`.

(a) **Universal upper bound (any field).**

```
C_CP^K(T;k) <= 2^{2k-3}.
```

For `k=2` this is `2`; for `k=3` it is `8`; for `k=4` it is `32`.  The bound
is independent of `n` for fixed `k` (for uniform local dimension `d`, the same
singleton-peel argument gives the bound `d^{2k-3}`).

(b) **Generic lower bound (infinite field).** For a generic tensor `T*` over
`Q` or `C` with all flattening ranks maximal,

```
C_CP^K(T*;k) >= 2^{m(n,k)}.
```

In particular, for `n >= k(k-1)` (so `m(n,k)=k-1`),

```
2^{k-1} <= C_CP^K(T*;k) <= 2^{2k-3}.
```

Thus unrestricted CP-partition cost grows at least exponentially in `k`
(and is at least `2^{m(n,k)}`), not merely linearly, and is bounded above by
a `k`-only function; it does not collapse to a constant in `n` or in the cut
function.

(c) **Non-collapse for every `k >= 3`: GHZ_n versus W_n.** For `n >= k >= 3`,
the `n`-qubit GHZ and W states have identical complete cut functions (every
nontrivial bipartition flattening rank is exactly `2`), so they have identical
`M_cut` and `C_cut` for every `k`-block partition, yet

```
C_CP(GHZ_n;k) = 2,        C_CP(W_n;k) = k.
```

For `k=2` both values are `2` (tie).  For every `k >= 3` the CP-rank
partition minimax strictly exceeds the cut-rank minimax, and no cut-based
invariant can see the difference.

**Proof of (a).** Use the singleton-peel partition: `k-1` singleton blocks
(call their union `S`, a `(k-1)`-qubit register) and one big block `B` of
`n-k+1` ports.  The flattening across `B | S` has rank
`r = R_B(T) <= dim(S) = 2^{k-1}`.  Write

```
T = sum_{a=1}^r u_a^{(B)} otimes v_a^{(S)}.
```

Each `v_a` is a state on `k-1` qubits.  Any `q`-qubit vector has CP rank at
most `2^{q-1}` over any field: flatten off one qubit (rank at most `2`), write
it as a sum of at most two product terms on the remaining `q-1` qubits, and
induct (`q=1`: a single vector is rank 1).  With `q=k-1` each `v_a` has CP
rank at most `2^{k-2}`.  Substituting those decompositions expresses `T` as
at most `2^{k-1} * 2^{k-2} = 2^{2k-3}` product tensors across the `k` blocks
(one big block plus `k-1` singletons).  Hence the minimum over all `k`-block
partitions is at most `2^{2k-3}`.

**Proof of (b).** For any `k`-block partition `pi` and any block `B`,
`CP_K(T;pi) >= R_B(T)` because a sum of `r` product tensors contributes a sum
of at most `r` rank-one matrices to the flattening across `B | B^c`.  For the
generic tensor `T*`, `R_B(T*) = 2^{min(|B|,n-|B|)}`, so every `k`-block
partition has a block of rank at least `2^{m(n,k)}` by the combinatorial lemma.
Therefore `CP_K(T*;pi) >= 2^{m(n,k)}` for every `pi`, and `C_CP(T*;k) >=
2^{m(n,k)}`.  For `n >= k(k-1)`, `ceil(n/k) >= k-1`, so `m(n,k)=k-1`.

**Proof of (c).**
*GHZ:* `GHZ_n = (|0>^{otimes n} + |1>^{otimes n})/sqrt2` (unnormalized in the
cut computations); its flattening across any nonempty proper bipartition has
rank `2`, and across any `k`-block partition it remains a sum of two product
tensors across the blocks, so `CP=2` for every `k >= 2`.

*W_n upper bound:* for any `k`-block partition `pi`, let
`v_b = sum_{i in b} |e_i>` be the single-excitation vector in block `b`'s
local space and `z_b = |0...0>_b`.  Then

```
W_n = sum_{b=1}^k (v_b on B_b) otimes (z_c on the other blocks c),
```

a sum of `k` product tensors across the blocks, so `CP(W_n; pi) <= k`.

*W_n lower bound:* define a local linear map `L_b` on each block's local space
sending `z_b -> |0>`, `v_b -> |1>`, and every other local basis state to `0`.
Applying `L_1 otimes ... otimes L_k` to the `k`-party tensor `W_n^{(pi)}`
produces the standard `k`-qubit W state `W_k = sum_{b=1}^k |0...1_b...0>`.
CP rank cannot increase under local linear maps (apply the maps termwise to a
CP decomposition; zero terms drop).  Hence
`CP(W_n^{(pi)}) >= CP(W_k)`.  We use the standard external fact
`CP_K(W_k) = k` over any field (generalizing the CSLib-formalized `k=3`
statement; locally verified exactly for `k=3,4` over `Q`/`GF(2)` and for
`k=5` over `GF(2)` in Section 3).  Therefore `CP(W_n^{(pi)}) = k` for every
`k`-block partition and `C_CP(W_n;k)=k`.

*Identical cut functions:* for any nonempty proper bipartition `(A, A^c)`:
- GHZ_n has flattening rank `2` (two nonzero rows/columns, all-zero and
  all-one).
- W_n has flattening rank `2`: rows with a single excitation inside `A` all
  map to the all-zero column on `A^c`, while the all-zero row on `A` maps to
  the vector of single excitations in `A^c`; these two column vectors are
  linearly independent.  The two cases are symmetric across the cut.  Hence
  every cut rank is `2` over any field.

So `M_cut(GHZ_n) = M_cut(W_n) = 2` and `C_cut=1` bit for every `k`, while
`C_CP` is `2` versus `k`.

**Verdict on “does unrestricted rebundling always saturate simple
invariants?”**
- For cut-rank/log-rank minimax: **yes in the worst case** over infinite
  fields, with the tight simple invariant `m(n,k) log2 d`; individual tensors
  range from `0` (product) to `1` bit (GHZ/W) up to the generic bound.
- For the sum-of-log-ranks objective: **yes**, tight value
  `min(n,2(k-1))` for uniform qubit ports.
- For CP/tensor rank: **no**.  Unrestricted `k`-partition CP cost is not
  determined by the cut function (GHZ_n vs W_n: identical complete cut
  function, `C_CP=2` vs `k` for every `k >= 3`) and generic tensors force
  exponential `2^{m(n,k)}` growth; the only simple universal statement is the
  `k`-only upper bound `2^{2k-3}` and the generic lower bound.
- The cut-rank collapse is an **unrestricted block-size** phenomenon; fixing
  block sizes restores NP-hardness (Section 5).

## 3. Exact finite checks (check small `k` and `n` where feasible)

### 3.1 All `256` 3-qubit GF(2) tensors (`exhaustive_n3_gf2`)

Objectives for `k=2` (bipartitions, 3 partitions) and `k=3` (unique singleton
partition).  For `k=2`, CP rank equals flattening rank, so
`cp_min[2] = cut_min[2]`.

| objective | k=2 distribution | k=3 distribution |
|---|---|---|
| `cut_min` (max block cut rank) | `{0:1, 1:81, 2:174}` | `{0:1, 1:27, 2:228}` |
| `cp_min` exact GF(2) CP rank | `{0:1, 1:81, 2:174}` | `{0:1, 1:27, 2:162, 3:66}` |

Maxima: `cut_min` is `2` for both `k`; `cp_min` is `2` (`k=2`) and `3` (`k=3`).
GHZ3 mask `129` and W3 mask `22` have identical complete cut maps (all six
proper subsets rank 2), identical `cut_min` `{2:2, 3:2}`, and `cp_min`
`{k=2: 2, k=3: 2}` vs `{k=2: 2, k=3: 3}`.  This matches r5b's exact Q/GF(2)
W3 rank 3 and the minimal GHZ/W separation.

### 3.2 All `65,536` 4-qubit GF(2) tensors (`exhaustive_n4_gf2`)

All `2,3,4`-block partition objectives were computed exactly:

| objective | k=2 | k=3 | k=4 |
|---|---|---|---|
| `cut_min` | `{0:1, 1:2601, 2:62934}` | `{0:1, 1:405, 2:15666, 3:49464}` | `{0:1, 1:81, 2:65454}` |
| `cp_min` | `{0:1, 1:2601, 2:62934}` | `{0:1, 1:405, 2:13860, 3:51270}` | `{0:1, 1:81, 2:2268, 3:21744, 4:37530, 5:3888, 6:24}` |
| max value | `2` | `3` | cut `2`, CP `6` |

- The `k=3` `cut_min` vs `cp_min` joint distribution is
  `{(0,0):1, (1,1):405, (2,2):13860, (2,3):1806, (3,3):49464}`.  In
  particular 1,806 4-qubit GF(2) tensors have optimal 3-block cut-rank `2`
  but optimal 3-block CP rank `3`, so even at fixed finite `k` the CP minimum
  is not a function of the cut minimum.
- `cp_min[3]` and `cp_min[4]` reproduce r5b's `R3_min` and `R4` distributions
  (`max R3_min=3`, `max R4=6`).
- **Field defect / tightness caveat:** the universal `m(4,3)=2` bound gives
  `M_cut <= 4`.  Over GF(2), no 4-qubit tensor has all three 2|2 cuts of rank
  `4` (`count_all_three_pair_cuts_rank4_gf2 = 0`), so the exact GF(2) maximum
  of `cut_min` at `k=3` is `3` (log2 `3 ≈ 1.585` bits), strictly below the
  generic infinite-field value `4` (`2` bits).  The universal upper bound is
  still valid over GF(2); only its tightness can fail on a small finite field.
- Named tensors:
  - GHZ4 mask `384`: `cut_min` `{2:2, 3:2, 4:2}`, `cp_min` `{2:2, 3:2, 4:2}`,
    all six pair-merged GF(2) CP ranks `2`.
  - W4 mask `278`: same `cut_min` `{2:2, 3:2, 4:2}` and same all-2 complete
    cut map, but `cp_min` `{2:2, 3:3, 4:4}`, all pair-merged ranks `3`.
  - mask `27606` (all 7 cuts rank 2): `cp_min[4] = 6`, the maximum full
    4-party GF(2) CP rank in the exhaustive table.
  - mask `300`: an explicit tensor with `cut_min[3]=3`, witness to the GF(2)
    maximum (the exact `k=3` min-max partition achieves rank 3).

### 3.3 Explicit rational full-cut tensor mask 5804 (`mask5804_rational_certificate`)

Support states `[2,3,5,7,9,10,12]` with all amplitudes `1` over `Q`.  Exact
`Fraction` flattening ranks for all 15 nonempty proper subsets:

- singleton cuts: rank `2`;
- pair cuts (three distinct 2|2 bipartitions): rank `4`;
- triple cuts (complements of singletons): rank `2`.

So the complete cut vector is maximal for 4 qubits (`2,4,2` by side size).
Its `cut_min` values are `{k=2: 2, k=3: 4, k=4: 2}`, exactly realizing
`d^{m(4,k)}` for `k=2,3,4` (`M_cut` ranks `2,4,2`, log costs `1,2,1` bits).
Every 3-block partition of 4 ports has sizes `2+1+1`, so it has a pair block
of cut rank `4`; therefore `CP_K(T;pi) >= 4` for every 3-block partition and
`C_CP^Q(T;3) >= 4`.  This is an explicit exact rational witness that the
generic lower bound `2^{m(4,3)}=4` is realizable (the upper bound is `8`; the
exact CP value of this tensor over `Q` is not certified here).

### 3.4 W5 GF(2) exact CP rank (`w5_gf2_cp_rank`)

The five-qubit W state has support states `[1,2,4,8,16]` (mask with five packed
bits).  Using all `3^5 = 243` nonzero GF(2) product tensors and meet-in-the-
middle pair sums (`25,192` distinct pair sums):
`rank_le_1 = rank_le_2 = rank_le_3 = rank_le_4 = false`.  The support states
give an explicit 5-term product decomposition, so `CP_GF(2)(W5) = 5` exactly.
This is a finite-field confirmation of the standard `CP(W_k)=k` fact for
`k=5`; it does not by itself replace the cited general theorem.

## 4. Star, complete, path and matching graph-tensor examples

For a simple graph `G=(V,E)`, let `T_G` be the Bell-product tensor on **vertex
ports**: one EPR pair `|00>+|11>` per edge, with port `v` having local
dimension `2^{deg(v)}` (basis indexed by incident edge bits).  Over any field,

```
R_S(T_G) = rank_K(flatten_{S|V\S} T_G) = 2^{|delta_G(S)|}.
```

Proof: internal edges contribute a local product factor (rank 1); each
crossing edge contributes an independent EPR pair across the cut (rank 2);
tensor-product flattening rank multiplies.  Exact rational checks on
`star K_{1,4}` (support 16, center port dim 16) and `complete K_4` (support
64) verify every canonical cut rank (`graph_tensor_cut_rank_formula` all ok),
extending r5b's `P4`, `K_{1,3}`, `C4`, `P6` checks.

Consequently the unrestricted `k`-block cut-rank minimax on vertex ports is
exactly the combinatorial graph objective

```
min_{|pi|=k} max_{B in pi} |delta_G(B)|,
```

with linear rank `2^{that value}`.  Exact formulas (verified by exhaustive
`k`-block set-partition enumeration for all `n <= 7`, 63 graph/`k` checks, 0
mismatches in `graph_formula_panel`):

| graph `G` on `n` vertices | `min_{|pi|=k} max_B |delta_G(B)|` |
|---|---|---|
| star `K_{1,n-1}` | `k-1` |
| complete `K_n` | `a(n-a)`, `a = m(n,k) = min(ceil(n/k), k-1)` |
| path `P_n` (`n>=3`) | `1` if `k=2`; `2` if `3 <= k <= n` |
| matching of `m` edges (`n=2m`, `k<=m`) | `0` |

Proofs:

- **Star.**  Let the center block contain `a` leaves; the remaining `m-a`
  leaves are split among the other `k-1` blocks, each nonempty.  Every leaf
  block of size `t` has cut `t` (one edge per leaf to the center), and the
  center block cut is `m-a = sum t >= k-1`.  Hence the max is at least `k-1`;
  putting all remaining leaves with the center and taking `k-1` singleton leaf
  blocks gives max `max(k-1,1)=k-1`.
- **Complete.**  For block size `b`, cut size is `f(b)=b(n-b)`, increasing on
  `[0,n/2]` and symmetric.  Set `a=m(n,k)`.
  - If `a=ceil(n/k) <= k-1`, choose `k` positive parts `<= a` summing to `n`
    (possible since `n<=ka`); every `f(b_i) <= f(a)` because `a <= n/2`.
  - If `a=k-1 < ceil(n/k)`, use sizes `(n-k+1,1,...,1)`; the big block has
    complement `k-1`, so its cut is `f(k-1)`, and `f(1) <= f(k-1)`.
  - Lower bound: if all blocks had `f(b_i) <= f(t)` for some `t < a`, then
    each block satisfies `b_i <= t` or `b_i >= n-t`.  If one block has
    `b_i >= n-t`, the other `k-1` positive blocks sum to at most `t`,
    forcing `t >= k-1 >= a`, contradiction.  Otherwise all `b_i <= t`, so
    `n <= kt`, forcing `t >= ceil(n/k) >= a`, contradiction.  Thus max
    `f(b_i) >= f(a)`.
- **Path.**  `k=2`: split one edge, both blocks cut 1.  `k>=3`: contiguous
  intervals give internal cuts at most 2; a partition into `k>=3` blocks must
  have at least one block not touching an end (or an internal vertex block),
  whose cut is at least 2 in the connected path.
- **Matching.**  Each edge is an independent EPR pair; grouping each edge's
  two vertices into one block gives cut 0 when `k <= m`.

**Important local-dimension caveat.**  These vertex-port graph examples have
local dimensions `2^{deg(v)}`, which grow with `n` on the complete graph.  The
uniform-dimension theorem (Section 1) requires all local dimensions `<= d`
fixed; it does not apply to vertex ports of unbounded degree.  In particular,
for complete `K_n` and fixed `k>=2`, `a = min(ceil(n/k), k-1)` becomes `k-1`
once `n >= k(k-1)`, so the optimal max cut is `(k-1)(n-k+1) = Theta((k-1)n)`,
unbounded in `n` even with unrestricted block sizes.  If one instead expands
every graph edge into two individual qubit ports (so `2|E|` qubit ports),
Theorem 1 applies to those qubit ports and gives `C_cut <= m(2|E|,k) log2 2`
bits, but arbitrary rebundling of the individual qubits can break the vertex
grouping and destroys the graph cut-size interpretation.  The two port models
must not be conflated.

**Uniform qubit specialization:** for `d=2`, `m(n,k) log2 d = m(n,k)` bits.
For `k=3` and `n >= 4`, `m(n,3)=2` for all `n >= 4` (and `m(3,3)=1`), so every
nonzero `n`-qubit tensor with `n>=4` has `C_cut <= 2` bits, tight over `Q`
(mask 5804 for `n=4`; generic tensors for larger `n`).  For `n=9,k=3` this
matches r5b's exact N=9,t=3 cell-port (9 ports, local dim 4) min max `s=4`
bits and individual-qubit (18 ports, dim 2) min max `lambda=2` bits; see
`test_transducer_port_count_consistency_with_r5b`.

## 5. Prescribed-size optimization is NP-hard; unrestricted collapse is size relaxation

Bell-product vertex-port tensors give a direct reduction:
for any simple graph `G=(V,E)` and any prescribed block-size vector
`s=(s_1,...,s_k)` with sum `n=|V|`,

```
min_{pi with block sizes s} max_B log2 R_B(T_G)
  = min_{pi with block sizes s} max_B |delta_G(B)|.
```

For `k=2` and equal sizes this is exactly minimum bisection on `G`, a standard
NP-hard problem; for general fixed `k` it is the balanced `k`-section/min-max
cut partition problem (standard NP-hard graph partitioning).  For `k=2`, the
CP rank of a bipartite tensor equals its flattening rank, so the same reduction
shows prescribed-size CP-rank minimization is NP-hard as well.  (The reduction
uses vertex ports with local dimension `2^{deg(v)}`; it is a hardness statement
about the prescribed-size optimization, not about uniform-qubit
unrestricted-size optimization.)

Thus the unrestricted-size collapse in Theorem 1 is not a claim that
port-partition optimization is easy in general: the hardness lives entirely in
the declared block-size constraint.  Two further nuances:

- For a fixed declared partition, exact CP rank computation is itself NP-hard
  in general (Håstad's tensor-rank theorem for 3-tensors over finite fields and
  `Q`, standard external fact).  The `k`-partition minimum over all partitions
  can only be harder; our finite exhaustive tables are restricted to tiny
  formats.
- The unrestricted `k`-block existence question for cut rank has the trivial
  singleton-peel certificate at the optimal bound; this does not make
  computing the exact optimum for every fixed tensor trivial, only bounded by
  `d^{m(n,k)}`.

## 6. Minimal examples and certificate table

| witness | exact statement | certificate |
|---|---|---|
| Generic full-cut tensor (infinite field) | `C_cut = m(n,k) log2 d` exactly; `CP` lower `2^{m(n,k)}` | Theorem 1(b), 2(b) proof; explicit `n=4` rational mask 5804 |
| GHZ3 vs W3 | identical 6-cut map all 2; `cut_min` `{2:2,3:2}`; `cp_min` `{k=2:2,k=3:3}` | `exhaustive_n3_gf2` |
| GHZ4 vs W4 | identical all-7 cut vector `[2,...,2]`; `cut_min` `{2:2,3:2,4:2}`; `cp_min` GHZ `{2,2,2}` vs W `{2,3,4}` | `exhaustive_n4_gf2.named`, `tensors.w4_ghz4_named_certificate` |
| W5 GF(2) | exact CP rank `5` (not ≤4) | `tensors.w5_gf2_cp_rank_certificate` |
| mask 5804 over Q | all cuts maximal `2,4,2`; `cut_min` ranks `{2,4,2}`; CP lower `4` at `k=3` | `tensors.mask5804_rational_certificate` |
| star `K_{1,n-1}` | min max cut `k-1`, tight singleton-peel rank `2^{k-1}` | Section 4 proof, `graph_formula_panel` |
| complete `K_n` | min max cut `a(n-a)`, `a=m(n,k)` | Section 4 proof, `graph_formula_panel` |
| path `P_n` | min max cut `1` (`k=2`), `2` (`k>=3`) | Section 4 proof, `graph_formula_panel` |
| matching of `m` EPRs | min max cut `0` for `k<=m` | Section 4; `test_graph_partition_formulas_star_complete_path` |
| GF(2) n=4 field defect | max `cut_min[3]=3` over all 65,536 tensors; 0 tensors with all three 2|2 cuts rank 4 | `exhaustive_n4_gf2` |
| prescribed-size hardness | min max cut on Bell graph tensor = balanced `k`-partition; `k=2` equal = min bisection (NP-hard) | Section 5 reduction, r5b `bell_product_graph_tensor_exact_checks` |

## 7. Scope boundary and relation to prior rounds

- Everything here is a **static tensor** statement on labeled ports.  It does
  not assert a causal-state memory, runtime, or physical-energy price.  A
  finite-horizon CA transducer has a spacetime tensor on its boundary ports, so
  the cut/CP partition theorems apply to that tensor exactly as in r5b, but
  contextual quotient cost remains interface/task-relative.
- The cut-rank minimax value is invariant under `GL` local maps on individual
  ports and equivariant under port permutations (r5b Lemmas 1–2), hence so is
  its minimization over all `k`-block partitions.  CP rank is likewise a
  `GL x S_n` invariant for individual qubit ports.
- The CP non-collapse is not a new invariant in the sense of exotic tensor
  geometry: W vs GHZ is already separated by conventional tensor rank /
  SLOCC invariants (r5b; CSLib W3; standard W-state rank).  What is new here is
  the exact general-`k` port-partition accounting: tight `m(n,k)` cut/log-rank
  collapse, sum bound, generic `2^{k-1}` lower versus `2^{2k-3}` upper CP
  bounds, exact small-format tables, explicit rational tight tensor, and the
  star/complete/path graph formulas.
- The contest between unrestricted and prescribed size is the precise sense in
  which “arbitrary rebundling” collapses simple invariants: relaxation removes
  the NP-hard balanced-partition content, while CP rank still carries
  higher-order tensor structure invisible to all cuts.

## 8. Open risks, coverage limits, and unresolved gaps

- **CP upper/lower gap for general `k`:** the universal upper bound is
  `2^{2k-3}` and the generic lower bound is `2^{m(n,k)}` (so `2^{k-1}` for
  `n>=k(k-1)`).  These coincide only at `k=2` (`2=2`) and leave a gap at
  `k>=3` (e.g. `4 <= C_CP <= 8` at `k=3`, `8 <= C_CP <= 32` at `k=4`).  No
  exact general formula for the worst-case CP-partition minimax is claimed.
- **Standard external fact for W_k rank:** the general statement
  `CP_K(W_k)=k` over any field is cited, not re-proved for arbitrary `k`.
  Local exact checks cover `k=3,4` over `Q`/`GF(2)` (r5b) and `k=5` over
  `GF(2)` (this lane).  If one insists on a fully self-contained proof, the
  GHZ/W separation for general `k` is conditional on this standard fact; the
  `k=3,4` separations are unconditional exact certificates.
- **Finite-field tightness failure:** the generic full-cut existence proof
  uses an infinite field.  Over `GF(2)`, the `n=4,k=3` exhaustive maximum is
  `3` not `4`.  We did not determine the exact GF(2) max for larger formats
  (and cannot exhaustive-scan them); the theorem remains an upper bound there.
- **Local dimensions:** Theorem 1 assumes uniform (or bounded by `d`) local
  dimensions.  Vertex-port graph tensors have unbounded local dimension at
  high-degree vertices; complete-graph costs therefore grow with `n`.  If
  edges are expanded to qubit ports, the graph-vertex grouping is lost under
  arbitrary rebundling; no hardness claim is made for uniform-qubit
  unrestricted-size optimization.
- **Hardness citations:** minimum bisection and balanced `k`-partition
  NP-hardness, and Håstad tensor-rank hardness, are standard external facts not
  re-proved here.  The local contribution is the exact Bell-product cut-rank
  reduction and the explicit small-format exhaustive certificates.
- **Exact CP rank of mask 5804:** only the lower bound `>=4` at `k=3` is
  certified over `Q`; the exact CP rank (whether 4 or larger) is open here.
  The GF(2) exact tables are finite-field facts and do not automatically equal
  `Q`/`C` CP ranks for general tensors (r5b caveat).
- **No runtime/CA claim:** the `N=9,t=3` consistency check uses r5b's exact
  collapse summary; no new CA scan is performed in this lane, and no physical
  or operational cost is inferred from static tensor ranks.
