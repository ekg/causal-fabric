# Lane 5 — Round 7B: exact SLP query/evaluation bounds and CA-cone tradeoffs

Status labels: `proved`, `numerically supported`, `conjectural`, `refuted`.
This lane uses exact integer/boolean arithmetic only. Ratios quoted in prose
are rounded illustrations of exact integer pairs stored in
`data/results.json`; no floating point, wall-clock, or asymptotic claim is a
certificate. Bounded exhaustive checks certify only the declared finite
instances.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round7b_slp_bounds.run_all
python3 -m pytest -q tests/test_round7b_slp_bounds.py
```

Artifacts:

- `experiments/round7b_slp_bounds/core.py` — window cover decomposition,
  occurrence identity, batch CA cone, additive GF(2) support, bounded truth
  tables.
- `experiments/round7b_slp_bounds/examples.py` — named exact families/tables.
- `experiments/round7b_slp_bounds/checks.py` — bounded exact batteries.
- `experiments/round7b_slp_bounds/data/results.json` — deterministic results.
- `experiments/round7b_slp_bounds/manifest.json` — SHA-256 and parameters.
- `experiments/round7b_slp_bounds/claims.tsv` — claim ledger.

`run_all` takes about 3.3 s; the committed test module has 8 tests and passes
in about 3.3 s. All check `failure_count` fields are 0.

---

## 1. Question and short answer

Round 6 proved the point-query bound `depth <= g` and the single-target cone
formula. This lane asks what changes for **substring/window extraction**,
**batch queries with memoization**, **online pointer-inspection models**, and
**exact tradeoffs in `g, N, T`**; and which costs are properties of the
representation versus artifacts of a chosen algorithm or cost model.

**Short answer.**

1. **Canonical window extraction is bounded by depth, not length:** any
   nonempty interval in a binary parse tree of depth `d >= 3` decomposes into
   at most `2d-4` cover nodes with at most `4d-7` node inspections for internal
   intervals, at most `d-1` covers / `2d-2` inspections for proper prefixes
   and suffixes, and `1` inspection for the whole tree. The doubling chain is
   tight for all three regimes.
2. **That `4d-7` is an algorithm artifact, not an optimality theorem:** on the
   hash-consed doubling chain, a sharing-aware algorithm reads one
   root-to-terminal path (`g = d` inspections) and observes equal child ids,
   answering any nonempty window in exactly `g` record reads plus `L` output
   bit writes. The strict online pointer-inspection lower bound is `g`, and
   sharing-aware descent attains it.
3. **There is an exact visit-sum identity:** summing point-query visits over
   all positions equals `sum_u occ(u) * len(u)`, where `occ(u)` is the number
   of occurrences of node `u` in the expanded derivation tree. This separates
   distinct-node grammar size `g` from expanded occurrence structure `N`.
4. **Batch memoized CA-cone evaluation has an exact union formula:** for `q`
   contiguous targets at time `T` on a ring of width `N`, shared memoization
   needs exactly `sum_{r=0}^{T-1} min(N, q+2r)` rule evaluations and
   `min(N, q+2T)` base SLP queries. For arbitrary target sets the same exact
   counts follow from interval unions. Sharing saves exact rule evaluations
   and can lose to full expansion at a computable target width.
5. **Exact additive support can be much smaller than the generic cone, and can
   vanish or become periodic:** for `N = 2^k`, Rule 90 has nilpotency index
   exactly `N/2`; Rule 102 has nilpotency index exactly `N`; Rule 150 has
   period exactly `N/2` (`N >= 4`, period 1 at `N = 2`); Rules 170 and 204
   need one base query always. Deduplicating equal positions modulo `N` and
   cancelling even multiplicities changes exact base-query counts (e.g.
   Rule 90, `N=8`, `T=4`: raw submask formula has 2 terms, exact support is 0,
   so 0 SLP visits versus 8 generic base queries).
6. **There is a genuine fixed-rule base-query lower bound:** Rule 128 is the
   AND of the backward cone and Rule 254 is the OR; in the base-cell-oracle
   model each requires all `min(N,2T+1)` distinct base queries in the worst
   case. This does not by itself imply `g * B` node inspections because
   grammar scans and per-cell descents are different algorithms.
7. **Representation size alone does not determine query cost:** exact bounded
   enumeration finds two grammars of the same size `g=5`, same length `N=4`,
   same represented word `(0,0,0,1)`, with depths 3 vs 4 and max visits 3 vs 4.
   On a 16-bit word, the balanced grammar is larger (`g=13` vs `17`) but
   shallower (`depth 5` vs `16`) and cheaper per query (`max visits 5` vs
   `16`; `sum visits 80` vs `151`).

---

## 2. Declared models and cost accounting

### 2.1 Grammar model

1D binary-concatenation SLP as in Round 6: terminals carry one bit; internal
nodes are ordered concatenations; node creation order is topological; our
concrete builders hash-cons terminals and subtrees. A grammar has `g` distinct
nodes and expands to a word of length `N`; `N <= 2^{g-1}` and derivation depth
`d <= g` (Round 6 Theorem 1).

For window extraction, the **expanded parse tree** is the full binary tree
obtained by unfolding the DAG from the root. Its depth equals `d`, and a
grammar node with multiple occurrences is inspected once per occurrence in the
canonical decomposition. The **distinct-node memoized** variant caches
expansion by node id and is reported separately.

### 2.2 Inspection and operation units

- **Record inspection:** one inspected grammar-node record. As in Round 6,
  the record exposes opcode, own expanded length, child ids, terminal bit, and
  branch metadata needed to compare an offset with a child length. The cost
  is one unit per visited node; the terminal leaf is counted.
- **Output bit write:** one emitted bit. Window extraction returns `L` bits
  and a point query returns 1 bit.
- **Rule evaluation:** one application of the radius-one local rule at one
  spacetime cell.
- **Base SLP point query:** one descent to an initial-row cell; its record
  inspections are charged separately.
- **GF(2) support size:** number of distinct offsets with odd parity after
  reducing modulo `N`. Each support term costs one base SLP point query and
  one XOR, except the first term; duplicate equal positions cancel.

All comparisons are exact operation counts. We do not mix record inspections
and output writes without saying so: the census threshold differs depending on
whether only record reads or total operations are counted (Section 4).

### 2.3 Online pointer-inspection model

The strict online model gives the algorithm a root id and one target position
(or window) and charges one unit per record inspected; there is no side table,
no preprocessing, and no cached expanded word. The lower-bound statements in
Sections 3 and 6 are stated only for this or for explicitly named oracle
models. They are not lower bounds over all algorithms with preprocessing,
balancing, sharing analysis, or algebraic shortcuts.

---

## 3. Window and substring extraction

### Theorem W1 (canonical cover bounds) — proved

Let `T` be the expanded binary parse tree of a 1D SLP of depth `d` and let
`[a,b)` be a nonempty interval of leaf positions (`0 <= a < b <= N`). Run the
canonical interval decomposition: inspect a node; if its whole interval is in
`[a,b)`, emit it as one cover node; otherwise recurse into intersecting
children. Let `P` be the number of partial (recursed) nodes, `C` the number of
cover nodes, and `V = P + C` the number of node inspections. Then:

1. **Whole tree (`a=0, b=N`):** `C = 1`, `V = 1`.
2. **Proper prefix or suffix (`a=0<b<N` or `0<a<N=b`):** `P <= d-1`,
   `C <= d-1`, `V <= 2d-2`.
3. **Internal interval (`0 < a < b < N`), `d >= 3`:** `P <= 2d-3`,
   `C <= P-1 <= 2d-4`, `V <= 2P-1 <= 4d-7`.
4. **Small depths:** `d=1` only the whole tree; `d=2` any proper interval has
   `C=1, V=2`.

**Proof.** Partial nodes lie on the union of the ancestor paths of the two
boundary leaves `a` and `b-1` (leaves themselves are full-cover nodes when
nonempty). Each path has at most `d-1` internal ancestors, and the root is
shared, giving `P <= 2d-3` in the internal case. Cover nodes are children of
partial nodes; an edge from a partial node to a partial child is among the
`P-1` edges of the rooted partial-node tree. Each partial node has at most two
in-range child edges, so at most `2P` total. For an internal interval, the
path to `a` has at least one right turn, whose left child is wholly before
`a` (out of range), and the path to `b-1` has at least one left turn, whose
right child is wholly after `b-1`; these are two distinct out-of-range edges
from partial nodes. Hence in-range child edges `<= 2P-2`, and subtracting the
`P-1` partial-child edges leaves `C <= P-1`. Therefore
`V = P+C <= 2P-1 <= 4d-7`. For a proper prefix (symmetrically suffix), only
the cut at `b` matters: partial nodes are ancestors of the cut, at most
`d-1`; each partial node has at most one cover child, so `C <= P <= d-1` and
`V <= 2d-2`. The whole interval stops at the root. For `d=2` direct check. ∎

### Theorem W2 (tightness on the doubling chain) — proved

For the hash-consed doubling chain with `g` nodes and `N = 2^{g-1}`:

1. Every point query inspects exactly `g` records.
2. The canonical decomposition's worst case over all intervals is
   - `C = 2g-4`, `V = 4g-7` for `g >= 3`, attained by the internal interval
     `[1, N-1)` excluding the first and last bit;
   - `C = g-1`, `V = 2g-2` for proper prefix `[0, N-1)` or suffix `[1, N)`
     (`g >= 2`);
   - `C = 1`, `V = 1` for the whole word.
   For `g=1` only the whole interval exists (`V=1`); for `g=2` proper `V=2`.
3. The expanded parse tree of this grammar is the perfect binary tree of
   depth `g`, so Theorem W1's bounds are attained exactly.

**Proof.** In `doubling_chain`, node `j` has expansion length `2^j` and both
children equal for every internal node; its expanded parse tree is a perfect
binary tree of depth `g`. The theorem follows by evaluating the decomposition
on that tree: interval `[1,N-1)` has two internal boundary paths, achieving
the `P = 2g-3` and two out-of-range child edges of Theorem W1; the prefix
`[0,N-1)` has one cut path, achieving `P=C=g-1`. Point queries have a unique
path of all `g` nodes. ∎

**Verification.** `results.examples.doubling_window` checks all intervals for
`g=1..9` (32896 intervals at `g=9`, `2^{g-1}(2^{g-1}+1)/2` total; all bits
and bound equalities match), and evaluates structured extremes for `g=10..12`.
`results.checks.window_cover_battery` checks 508 words (`n=1..7`, dyadic and
left-fold, 11260 intervals) plus 11050 chain intervals for `g=1..8`, with
0 failures. `results.checks.exhaustive_slp_battery` additionally checks all
231986 intervals over all 4892 canonical SLPs of size `g <= 6` (Section 8).

### Theorem W3 (window expansion read costs) — proved

Write the cover sequence as `c` node occurrences whose total expansion length
is `L` (each cover node has length `L_i` and `sum L_i = L`).

1. **Occurrence-level expansion:** descending each cover occurrence to its
   leaves reads `2L-c` node occurrences in the cover forest; the `c` cover
   roots were already inspected by the decomposition, so the additional
   record reads are exactly `2L-2c`, and total record reads are `V+2L-2c`.
   Total operations including `L` steady output bit writes are
   `V+2L-2c+L = V+3L-2c`.
2. **Distinct-node memoized expansion:** let `D` be the number of distinct
   grammar node ids in the union of cover subtrees and `r` the number of
   distinct cover-root ids. The extra record reads are `D-r`, total record
   reads `V+D-r <= V+g`, and total operations `V+D-r+L`.

**Proof.** A full binary tree with `L_i` leaves has `2L_i-1` node occurrences.
Summing over `c` cover occurrences gives `2L-c`; `c` of these are the cover
roots already counted in `V`. For the memoized variant, each distinct id in
the union is read once, except that ids already read as a cover root (possibly
repeated) need no new read. ∎

### Theorem W4 (online pointer lower bound and algorithm artifact) — proved

In the strict online pointer-inspection model on the hash-consed doubling
chain (read-only records, no side table/cache):

1. Any correct algorithm that outputs any nonempty window (in particular any
   single bit) must inspect at least `g` node records, because the two chains
   whose terminal bit is 0 and 1 have identical records above the terminal and
   require opposite outputs; every root-to-terminal path has `g` nodes.
2. A sharing-aware algorithm attains `g` record inspections: follow one path,
   observe at each cat node that `left == right`, reach the terminal and read
   its bit; the equality of child ids proves all leaves equal, so any window
   can be emitted. It spends exactly `g` record reads plus `L` output bit
   writes.
3. Therefore `V = 4g-7` for canonical cover on the doubling chain is an
   artifact of not exploiting sharing; it is an upper bound for a general
   black-box cover algorithm, not a lower bound on window queries.

**Exact certificate.** For `g=9`, `N=256`, internal window `[1,255)`:
canonical cover size 14, visits 29 = `4*9-7`, sharing-aware record reads 9,
factor 29/9 (`results.examples.artifact_witness.chain_canonical_vs_sharing`).
The chain is self-similar (`is_self_similar_doubling_chain` true for all
`g=1..12`, checked in `doubling_window`).

---

## 4. Visit-sum identity, census tradeoff, and query batching

### Theorem V1 (exact visit-sum identity) — proved

For any 1D binary SLP `G` with expansion length `N`, let `occ(u)` be the
number of occurrences of node id `u` in the root's expanded derivation tree.
Let `V(p)` be the number of node inspections of a root-to-leaf point query at
position `p`. Then:

`sum_{p=0}^{N-1} V(p) = sum_u occ(u) * len(u)`.

**Proof.** Double-count pairs `(p, occurrence of u)` where the root-to-leaf
path for position `p` passes through an occurrence of `u`. For each position
`p` there are exactly `V(p)` node occurrences on its path (including the
terminal), giving the left side. For each grammar node `u`, each occurrence
covers exactly `len(u)` leaf positions, and there are `occ(u)` occurrences,
giving the right side. ∎

Consequences (also exact):

- `max_p V(p) = d` (there is a deepest leaf; its path has length `d`).
- `min_p V(p)` is the shortest root-to-leaf path length in the expanded tree.
- **Doubling chain:** `occ(node_j) = 2^{g-1-j}` and `len=2^j`, so each node
  contributes `N`; `sum V = gN`, `min=max=g`.
- **Left-fold grammar of length `n`:** cat nodes occur once and `n` leaves
  occur once each, giving `sum V = n(n+3)/2 - 1` independent of the word
  (lengths of cat nodes are `2..n`). For `n=16`, `sum V = 151` and
  `max=16`, `min=2`.
- **Balanced dyadic 16-bit word:** perfect tree, `V(p)=5` for all `p`,
  `sum V = 80`.

**Verification.** `check_visit_sum_identity_battery`: 252 words (`n=1..6`,
dyadic and left-fold), 1284 queries, 0 failures; min-visit shortest path,
max-visit depth equality, and visit-list sums all checked. Named grammars
encode exact pairs in `results.examples.visit_identity`:

| grammar | `g` | `N` | `d` | min/max | `sum V` | program bits / explicit |
|---|---:|---:|---:|---:|---:|---:|
| doubling `g=7` | 7 | 64 | 7 | 7/7 | 448 | 61/64 |
| doubling `g=10` | 10 | 512 | 10 | 10/10 | 5120 | 107/512 |
| periodic `(01)^16` | 7 | 32 | 6 | 6/6 | 192 | 55/32 |
| balanced random16 | 13 | 16 | 5 | 5/5 | 80 | 125/16 |
| left-fold random16 | 17 | 16 | 16 | 2/16 | 151 | 196/16 |

### Theorem V2 (three named query-batch strategies) — proved

For a query list `Q` of `q` positions (with multiplicity), let `V(Q)` be the
sum of point-query visits over the list and `g_r` the number of distinct
reachable nodes from the root. Define exact costs:

1. **Independent descents:** `V(Q)` record reads, `q` output bit writes,
   total `V(Q)+q`.
2. **Duplicate-aware position cache:** `V(unique(Q))` record reads (one cache
   entry per distinct position), output `q`; saves `V(Q)-V(unique(Q))` reads.
3. **Full memoized expansion census:** read each reachable node record once
   (`g_r`), write all `N` expanded bits, then output/read `q` answers: record
   reads `g_r`, operations `g_r + N + q`.

Hence census beats independent descent in **record reads** iff
`g_r < V(Q)`, and in **total operations** iff `g_r + N < V(Q)`. These differ:
on the doubling chain prefix queries have `V(Q)=qg`, `g_r=g`, so census
read-record cost `g` is below `qg` for any `q >= 2`, yet total operations only
win once `g+N < qg`, i.e. `q >= floor(N/g)+2`. Exact examples:
`g=7,N=64 -> q_min=11`; `g=10,N=512 -> q_min=53`; periodic `g=7,N=32` (all
visits 6) -> `g+N=39<6q` gives `q_min=7`; balanced random16 -> `q_min=6`;
left-fold random16 prefix is expensive (`16,16,15,...`) -> `q_min=3`.

**Window strategies on named grammars** (`results.examples.window_strategy`,
25 selected blocks; all cover expansions match):

| grammar / block | cover | decomp `V` | occurrence ops | memoized ops | independent ops |
|---|---:|---:|---:|---:|---:|
| balanced start 0, `L=1` | 1 | 5 | 6 | 6 | 6 |
| balanced start 0, `L=4` | 1 | 3 | 13 | 11 | 24 |
| left-fold start 0, `L=4` | 1 | 13 | 23 | 21 | 65 |
| left-fold start 8, `L=4` | 4 | 12 | 16 | 16 | 34 |
| periodic start 0, `L=32` | 1 | 1 | 95 | 39 | 224 |

A window beats independent point queries for `L >= 2` in these named cases
(and ties at `L=1`); memoization of distinct cover subtrees can save further
reads (e.g. periodic whole word: 39 vs 95 ops). These are algorithm-specific
exact costs, not a universal window lower bound.

---

## 5. Batch CA cones: exact union formula and tradeoffs

### Theorem C1 (contiguous target block) — proved

Let a deterministic radius-one rule act on a closed ring of width `N`, and let
`Q` be a contiguous cyclic block of `q` target cells at time `T` (`1 <= q <= N`).
Shared memoized causal-cone evaluation computes exactly:

`E_q(N,T) = sum_{r=0}^{T-1} min(N, q + 2r)` local rule evaluations,
`B_q(N,T) = min(N, q + 2T)` distinct base SLP point queries.

With `s = min(T, floor((N-q)/2) + 1)`, the closed form is
`E_q = s(q+s-1) + (T-s)N` and `B_q = min(N, q+2T)`.

For an arbitrary target set `Q`, required cells at time `s` are the union of
cyclic intervals `[target-(T-s), target+(T-s)]`; the exact required rule
evaluations are the sum over `s=1..T` of those union sizes, and base queries
are the union size at `s=0`. The implementation uses exact sets for arbitrary
targets and verifies both counts.

**Proof.** At time `T`, the targets are `q` cells. One backward step expands a
contiguous block of width `w` to width `w+2` (capped at the whole ring `N`).
By induction the required set at level `s` (distance `r=T-s` from `T`) is one
cyclic interval of size `min(N, q+2(T-s))`. Cells at levels `s=1..T` each
perform one rule evaluation; level `s=0` cells are base queries. Memoization
evaluates each distinct `(s,pos)` once, so no cell is repeated. Renaming
`r=T-s` gives the sums. For arbitrary targets, the backward dependency of
each target is its interval, and the required set is the union; memoization
evaluates exactly the union cells. ∎

**Verification.** `check_cone_batch_battery`: all `T=0..4`, `N in {4,8,16}`,
rules `{30,90,110,150,128,254}`, blocks of widths `1,2,N-1,N` at every cyclic
start, 3360 batch cases + 18 non-contiguous cases; every result matches
explicit simulation, every formula matches direct sums, every union count
matches memoization stats; 0 failures. Wrap rows on `N=8` match formulas
(e.g. `T=2,q=1` gives `E=4,B=5`; `T=2,q=8` gives `E=16,B=8`).

### Theorem C2 (sharing savings and explicit-expansion crossing) — proved

For `q` independent single-target cones without sharing, rule evaluations are
`q E_1(N,T) = q * sum_{r=0}^{T-1} min(N,1+2r)`; shared batch evaluation uses
`E_q(N,T)`, saving exactly `q E_1 - E_q` rule evaluations (and similarly
sharing base queries saves duplicates only when intervals overlap). Comparing
`q`-block shared work (`E_q + actual SLP visits + q` output bits) against
fresh SLP expansion plus full explicit simulation (`g + N + N*T` with `g`
record reads and `N` bit writes for expansion, `q=N` output included or
compared separately) gives a finite exact crossing.

**Exact certificate (`N=32,T=8,g=7,d=6`, periodic `(01)^16`; explicit ops
`g+N+N*T=295`):**

| `q` | `E_q` | `B_q` | shared SLP visits | shared work + `q` | independent `E` | saved `E` | beats explicit? |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 64 | 17 | 102 | 167 | 64 | 0 | yes |
| 2 | 72 | 18 | 108 | 182 | 128 | 56 | yes |
| 4 | 88 | 20 | 120 | 212 | 256 | 168 | yes |
| 8 | 120 | 24 | 144 | 272 | 512 | 392 | yes |
| 16 | 184 | 32 | 192 | 392 | 1024 | 840 | no |
| 32 | 256 | 32 | 192 | 480 | 2048 | 1792 | no |

The first integer width where shared batch work + `q` is `>= 295` is
`q=10` (`results.examples.cone_batch.first_q_batch_exceeds_explicit`).
For `q=32` the shared batch performs all `N*T=256` rule evaluations and
`B_q=N=32` base queries (192 SLP visits), exceeding explicit expansion plus
simulation once output bits are charged. These are algorithm/model costs: an
algebraic shortcut can beat both (Section 6).

### Theorem C3 (per-query inspection bound) — proved

Each distinct base SLP point query inspects at most `depth <= g` node records,
so the batch total satisfies `inspections <= depth * B_q <= g * B_q`, and
total generic shared work is at most
`E_q(N,T) + depth * B_q`. This is an upper bound on the generic recursion, not
a lower bound over all algorithms (Section 6).

---

## 6. Additive rules: exact dependency masks, nilpotency, and periods

### Theorem A1 (exact GF(2) support) — proved

For a homogeneous GF(2)-linear radius-one rule with local kernel
`K subset {-1,0,1}` (Rule 90: `K={-1,+1}`; 102: `{0,+1}`; 150: `{-1,0,+1}`;
170: `{+1}`; 204: `{0}`), one step maps a row by
`x^T[i] = XOR_{d in K} x^{T-1}[i+d]` (calibration convention). In the group
algebra `GF(2)[R]/(R^N - 1)` (where `R` shifts by +1), the operator is
`P(R) = sum_{d in K} R^d`, and
`x^T[i] = XOR_{off in Supp(P(R)^T mod (R^N-1))} x^0[(i+off) mod N]`,
where `Supp` retains offsets with odd coefficient after collisions modulo `N`.
This requires exactly `|Supp|` distinct base SLP point queries (zero if the
support is empty) and `|Supp|-1` XOR operations.

The exact support for bounded tables is computed by symmetric-difference
updates modulo `N` (`dependency_coefficients`).

### Theorem A2 (exact exponents on rings `N = 2^k`) — proved

Let `N = 2^k` and work in `GF(2)[R]/(R^N-1) = GF(2)[R]/((R+1)^N)`.

1. **Rule 90 (`L+R = R^{-1}(1+R)^2`):** `(L+R)^T = R^{-T}(1+R)^{2T}`.
   Since `(1+R)^N = 0`, the operator is zero iff `2T >= N`. Thus Rule 90 has
   nilpotency index exactly `N/2`: for `0 <= T < N/2`,
   `Supp = {-T + 2a mod N : a subset of bits(T)}` with size `2^{popcount(T)}`
   (all offsets distinct because they lie in an interval of length `2T < N`);
   for `T >= N/2`, the support is empty and every output is 0.
   In particular `N=8,T=4` (and all `T >= 4`) needs 0 base queries, whereas
   the generic cone bound asks for `min(N,2T+1)=8`; the raw submask formula
   lists 2 terms at `T=4`, which are the same ring position and cancel.
2. **Rule 102 (`1+R`):** `(1+R)^T = 0` iff `T >= N`; nilpotency index
   exactly `N`. For `0 <= T < N`,
   `Supp = {a mod N : a subset of bits(T)}` of size `2^{popcount(T)}`.
3. **Rule 150 (`I+L+R`):** Frobenius gives
   `F^{2^j} = I + L^{2^j} + R^{2^j}`. At `2^j = N/2`, the two shifts
   `L^{N/2}` and `R^{N/2}` coincide modulo `N`, so they cancel in GF(2):
   `F^{N/2} = I`. For `N >= 4`, `F^{N/4} = I + L^{N/4} + R^{N/4} != I`
   because the two shifts are distinct and nonzero; every proper divisor of
   `N/2` is at most `N/4`, so the exact order is `N/2`. For `N=2`, `F=I`
   (period 1). Thus `x^T = x^{T mod P}[.]` with `P = N/2` (`N>=4`).
4. **Rule 170 (`R`):** `x^T[i] = x^0[(i+T) mod N]`; support size 1, period
   `N` in `T`.
5. **Rule 204 (`I`):** `x^T[i] = x^0[i]`; support size 1, period 1.

**Proof.** The shift identities and Frobenius over characteristic 2 are direct;
the ideal equality `(R^N-1) = (R+1)^N` holds for `N=2^k` since
`(R+1)^N = R^N + 1` in GF(2). Distinctness of offsets when the span is `< N`
follows because the interval length is at most `N-1`; when the operator is
zero the support is empty. The exact lower bounds on nilpotency/period follow
from nonzeroness in the stated ranges and the power-of-two divisor argument. ∎

**Exact tables** (`results.examples.additive_support`; 130 rows for
`N in {8,16}`, `T=0..N`, all rules, periodic SLP, every result matches
explicit simulation; `check_additive_support_battery` has 780 query rows and
3990 target checks over `N in {2,4,8,16}` with 0 failures):

| `N=8` support by `T=0..8` | values |
|---|---|
| Rule 90 | `[1, 2, 2, 4, 0, 0, 0, 0, 0]` |
| Rule 102 | `[1, 2, 2, 4, 2, 4, 4, 8, 0]` |
| Rule 150 | `[1, 3, 3, 5, 1, 3, 3, 5, 1]` |
| Rule 170 | `[1, 1, 1, 1, 1, 1, 1, 1, 1]` |
| Rule 204 | `[1, 1, 1, 1, 1, 1, 1, 1, 1]` |

For `N=16`: Rule 90 is `[1,2,2,4,2,4,4,8,0,...,0]`; Rule 102 is
`[1,2,2,4,2,4,4,8,2,4,4,8,4,8,8,16,0]`; Rule 150 is
`[1,3,3,5,3,9,5,11,1,3,3,5,3,9,5,11,1]`; Rules 170/204 are all 1. Operator
checks confirm Rule 90 formula and identity at `N/2`, Rule 102 formula and
identity at `N`, Rule 150 period equality, for `N=2,4,8,16` over
`T=0..2N` (`operator_rows` all booleans true).

**Interpretation (representation/algorithm artifact).** The generic cone's
`B_q = min(N,q+2T)` base queries is a worst-shape upper bound, not a
rule-intrinsic lower bound. At `N=8,T=4`, Rule 90 exact base queries = 0
(generic 8; raw submask terms 2); Rule 150 exact base queries = 1 (identity;
generic 8); Rule 170 exact =1 at every `T` (generic up to 8). Even among
nonlinear rules, bounded truth tables show dependency can be smaller than the
full cone: Rule 110, `N=8,T=3` has exactly 6 essential variables versus
generic 7 (Section 7). Conversely Rule 30 has all cone cells essential for
`N=6,8`, `T<=3`, and Rules 128/254 have full cone dependence by Theorem N1.

---

## 7. AND/OR cone identity and bounded nonlinear dependency

### Theorem N1 (Rules 128 and 254) — proved

Rule 128 is `f(l,c,r) = l AND c AND r`; Rule 254 is
`f(l,c,r) = l OR c OR r`. On a closed ring of width `N`,
`x^T[i] = AND_{d=-T}^{T} x^0[(i+d) mod N]` for Rule 128 and the OR analogue
for Rule 254, where the distinct cells in the indexed set are counted with
multiplicity removed, i.e. the `min(N,2T+1)` cells of the backward cone.

**Proof.** Induction on `T`. One step applies AND/OR to the three cells
`i-1,i,i+1`; the union of the three backward intervals at time `T-1` is the
interval `[i-T,i+T]` modulo the ring, and AND/OR is associative and
idempotent so duplicates collapse. ∎

**Base-oracle lower bound.** In a model where the initial row is accessed only
through base-cell queries returning bits, computing the AND of
`B=min(N,2T+1)` cells needs at least `B` distinct queries in the worst case
(adversary answers 1 to every query; any unqueried cell could be 0 and flip
the output). The OR analogue uses all-0 answers. This is a fixed-rule lower
bound in the base-query oracle model, not a node-inspection lower bound for
all SLP algorithms: a whole-grammar scan (about `g` record reads) or a
balanced grammar can beat independent per-cell descent; Section 8 shows this
distinction explicitly.

**Verification.** `check_nonlinear_dependency_battery` exhaustively verifies
the AND/OR formula for all `2^N` rows, all targets, `N in {6,8}`, `T in
{1,2,3}`: 14592 target checks, 0 failures; all AND/OR cone cells are essential
in the same table.

### Bounded nonlinear essential-variable table — exact finite, not general

Using full truth tables for all `2^N` initial rows (`N in {6,8}`):
`results.examples.nonlinear_dependency` and
`check_nonlinear_dependency_battery` (24 rule/time rows, 168 target
comparisons, 0 failures):

- Rules 128, 254: all `min(N,2T+1)` cone cells essential (matches Theorem N1).
- Rule 30: all `min(N,2T+1)` cone cells essential at `N=6,8`, `T=1,2,3`
  (3,5,7 or 6,8 at wrap).
- Rule 110: `N=6` full; `N=8,T=1,2` full; **but `N=8,T=3` at every target
  has exactly 6 essential variables versus generic cone 7** (witness
  target 7 in `results.checks.nonlinear_dependency_battery.rule110_witness`).

This bounded table only certifies those finite truth functions; no general
"nonlinear implies full cone dependence" claim is made, and Rule 110 already
refutes such a universal statement at this finite size.

---

## 8. Bounded exhaustive SLP enumeration and artifact witnesses

### Bounded exhaustive enumeration — proved for all enumerated grammars

`check_exhaustive_slp_battery` enumerates every canonical reachable
hash-consed binary SLP with `g=1..6` nodes (at most one bit-0 and one bit-1
terminal record, terminals ordered first where present, unique cat pairs,
children ids smaller, every node reachable from the last node as root):

| `g` | 1 | 2 | 3 | 4 | 5 | 6 | total |
|---:|---:|---:|---:|---:|---:|---:|---:|
| grammars | 2 | 2 | 8 | 44 | 368 | 4468 | **4892** |

Across these 4892 grammars the battery verified `N <= 2^{g-1}`, `depth <= g`,
the visit-sum identity, max-visit = depth, min-visit = shortest expanded path
(42,478 point queries), and Theorem W1's window bounds plus exact cover bit
reconstruction for all 231,986 intervals (all `g <= 6`), with 0 failures. This
is a bounded exact certificate for the declared canonical grammar class, not
an enumeration over non-minimal duplicate-node grammars or larger `g`.

### Representation size versus algorithm artifacts — explicit witnesses

1. **Same `g`, same `N`, same word, different depth/cost**
   (`results.examples.artifact_witness.same_g_same_N_same_word_pair`):
   word `(0,0,0,1)`, `g=5`, `N=4`:
   - depth 3 grammar: max visits 3, min visits 3, sum visits 12;
   - depth 4 grammar: max visits 4, min visits 2, sum visits 13.
   Thus `g` and `N` alone do not determine query cost.
2. **Smaller grammar, worse queries** (16-bit word, seed 271828182):
   balanced dyadic has `g=13`, depth 5, program bits 125, max visits 5,
   sum visits 80; left-fold has `g=17`, depth 16, program bits 196, max visits
   16, sum visits 151. The larger grammar is shallower and cheaper. (Both
   program-bit values exceed the 16 explicit bits at this small size; another
   negative result.)
3. **Canonical window cover vs sharing-aware descent on chain:** at
   `g=9,N=256`, internal window `[1,255)` costs 29 canonical inspections
   (`4g-7`) vs 9 sharing-aware reads; `29/9` is an algorithm factor, not a
   representation lower bound.
4. **Generic cone vs additive shortcut:** at `N=8,T=4`, Rule 90 needs 0 base
   queries (nilpotent) and Rule 150 needs 1 (identity), while the generic cone
   formula asks for 8 base queries and 16-ish rule evaluations. At
   `N=32,T=8`, batch sharing beats explicit expansion up to `q=9` and loses
   from `q=10`, while additive shortcuts can beat both for the named additive
   rules.
5. **Census cost accounting:** on the doubling chain census record reads `g`
   beat `qg` for every `q>=2`, but total operations include `N` expansion bit
   writes and only win at `q >= floor(N/g)+2`. Mixing record-read and
   bit-write units changes the threshold; we report both.

---

## 9. Verification totals and negative results

All exact batteries have `failure_count == 0`:

| battery | exact coverage |
|---|---|
| `window_cover_battery` | 508 words, 11260 word intervals, 11050 chain intervals |
| `visit_sum_identity_battery` | 252 words, 1284 point queries |
| `exhaustive_slp_battery` | 4892 canonical SLPs `g<=6`, 42478 point queries, 231986 intervals |
| `cone_batch_battery` | 3360 block cases + 18 non-contiguous cases, rules 30/90/110/150/128/254 |
| `additive_support_battery` | 780 query rows, 3990 target checks, N=2,4,8,16 |
| `nonlinear_dependency_battery` | 24 rule/time rows, 168 target comparisons, 14592 AND/OR formula checks |
| `artifact_witnesses` | pair + 2 shape rows + chain 29/9 factor |

**Negative results / scope limitations.**

1. The canonical cover bound `4d-7` is not optimal on self-similar grammars
   (sharing-aware chain is `d`); it is a general black-box cover algorithm
   bound.
2. Generic cone `E_q` and `B_q` are exact for the generic memoized recursion
   and are not lower bounds over all algorithms: additive rules have empty,
   periodic, or small supports; Rule 110 has essential count 6 < 7 at
   `N=8,T=3`.
3. The strict pointer-inspection lower bound `g` is only for the online model
   without preprocessing/side tables on the chain. Full-grammar scans and
   sharing-aware/balanced algorithms can beat canonical cover; the AND/OR base
   oracle lower bound is also a base-query statement, not a node lower bound.
4. No asymptotic claim is inferred from finite sizes; threshold formulas such
   as `q_min=floor(N/g)+2` are derived for the named census strategy, and
   additive nilpotency/period formulas are proved for rings `N=2^k`, not
   general `N` (for general `N` only the exact support algorithm and bounded
   tables apply).
5. The exhaustive SLP enumeration covers canonical reachable hash-consed
   grammars up to `g=6`; it does not range over non-minimal duplicate nodes or
   unbounded grammar size.
6. The nonlinear essential-variable table is finite truth-table evidence for
   `N in {6,8}, T<=3`; no general classification theorem is claimed.
7. External lower-bound/hardness results are not reproved here; no
   compressed-CA hardness claim is made.

---

## 10. External prior art and boundary (not reproved here)

From the Round-5/5B/6 source audits (see `sources/round5_sources.md`,
`sources/round5b_sources.md`, and Round-6 lane-5 notes): SLP random access in
`O(log N)` time with `O(g)` space and balancing to `O(g)` size / `O(log N)`
depth (Bille et al. SODA 2011/SICOMP 2015; Ganardi–Jeż–Lohrey FOCS 2019);
2D SLP balancing/random access and 2D SLP size NP-completeness (Carfagna et
al. 2024/2025); compressed membership PSPACE-completeness for a fixed
deterministic linear language (Lohrey 2006 Cor. 6.7, reported); finite-monoid
compressed word problem polynomial (Lohrey survey); smallest grammar
inapproximability (Charikar et al. 2005); Rule-110 explicit prediction
P-completeness (Neary–Woods, reported). This lane adds exact finite
implementations and narrow proofs in the repository's model, not a new
general lower-bound hierarchy. The `q_min`, window, batch-cone, and additive
support formulas are instantiations with explicit accounting; they do not
assert a universal complexity class or a new reduction.

---

## 11. Open risks and next steps

- Extend exact window-cover lower bounds to a **space/preprocessing tradeoff**
  model with a charged side table or checkpoint table; the present pointer
  lower bound is only the no-preprocessing online model, and the chain
  sharing-aware / balanced-grammar algorithms show how quickly it is bypassed.
- Verify the general-`N` Rule 90/102/150 support and period behavior for rings
  with odd factors (bounded tables currently prove exact formulas only for
  `N=2^k`; the general support algorithm is exact but closed forms may change).
- Check whether the bounded Rule-110 `6 < 7` essential-variable witness at
  `N=8,T=3` persists for larger `N,T` or is a wrap/small-ring artifact; do not
  generalize without a proof.
- Explore exact memoization/caching Pareto frontiers for batch window queries
  (e.g. shared cover-subtree caching across many target blocks) beyond the
  three named strategies here.
- Audit the source attribution of the PSPACE/2D-SLP/P-completeness rows
  against primary texts before external citation; they remain reported, not
  local proofs.
