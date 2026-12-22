# Lane 9 — Round 7B: exact compressed-query benchmark for affine/trivial/nonlinear ECA

**Status labels:** `proved` for exact finite-window identities and exact finite
arithmetic/verification results; `bounded exact evidence` for the finite
benchmark tables with the stated caps. All deterministic data below come from
`experiments/round7b_bench/data/results.json` (SHA-256 in `manifest.json`).
Wall-clock timings live separately in `data/timings.json` and are explicitly
excluded from the deterministic manifest. No exponent is fitted from small
sizes and no asymptotics are claimed from the finite benchmark grid.

## 0. Files and reproduction

```bash
python3 -m experiments.round7b_bench.run_all          # about 7 s on this machine
python3 -m pytest -q tests/test_round7b_bench.py      # 5 tests
```

Artifacts:

- `core.py` — exact ECA helpers, rule classification, SLP grammar families,
  brute ring simulation, and every benchmark algorithm with exact counters.
- `checks.py` — bounded verification batteries and false-positive scans.
- `examples.py` — selected rule panel, benchmark grid, summaries, wall-clock
  timing collector.
- `run_all.py` — deterministic results writer and manifest writer.
- `data/results.json` (2.45 MB committed deterministic output),
  `data/timings.json` (machine-dependent, unhashed), `manifest.json`.
- `claims.tsv`, `notes.md`.
- `tests/test_round7b_bench.py`.

## 1. Question and short answer

The goal is an exact finite benchmark of **expanded row simulation** versus
**compressed-query algorithms** for selected affine, trivial and nonlinear
elementary CA rules whose initial closed-ring row is given as a size-`g` 1D
binary-concatenation SLP. Counters are node visits, base SLP point queries,
local rule evaluations, declared Boolean bit operations, index/loop
operations, declared memory bits, and grammar size, with exact output equality
checked wherever brute force is feasible.

**Short answer.** There is a clear exact structural split among the 256
elementary rules:

1. **16 affine rules** (8 homogeneous linear + 8 with constant offset):
   exact GF(2) polynomial/Frobenius query with offset handling; Rule 90 has the
   additional exact Lucas/submask shortcut with ring parity cancellation.
2. **8 direct trivial rules** (2 constant + 6 single-input shift/negation):
   exact O(1) base-cell query after a modular position shift.
3. **6 monotone fold rules** (`128,136,192,238,252,254`): exact win length is
   the full/right/left cone window; query is a fold over that window.
4. **64 nonlinear rules with a verified finite shift-period identity**
   `F^t = S^d F^s` at `t <= 5` (plus 8 trivial affine rules also having such an
   identity): any time `T >= s` reduces exactly to a time `< t` and a spatial
   shift, so the general cone is only needed at bounded reduced time. Together
   with the 6 fold rules this gives **70 nonlinear rules with a certified
   shortcut** within the declared caps.
5. **170 nonlinear rules** have no shortcut in the declared families/cap;
   generic cone recursion is their only benchmarked compressed algorithm.
6. **False positives are real and quantified:** a homogeneous-linearity-only
   test flags 8 affine-with-offset rules as nonlinear; small-ring relation
   scans flag 178 (N=3) or 138 (N=4) rules without an infinite-line relation
   (170/134 nonlinear); a generic-cone speedup threshold on one compressed row
   flags all 256 rules, including all 170 nonlinear no-shortcut rules; Rule 30
   and Rule 110 collapse to all-zero on the width-3 ring at T=3 while not
   collapsing on N=6 or the infinite line.

All 1,440 benchmark grid cases return identical output across every applicable
algorithm and expanded simulation (0 mismatches). All verification batteries
report 0 failures (cone 81,920; affine 34,560; relation 50,688; fold 4,224;
Rule-90 2,112 query comparisons).

## 2. Declared model and exact cost units

**CA convention.** `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`, closed ring of
width `N`, row bits indexed `0..N-1`, `x_t` after `t` synchronous updates.
The brute-force reference expands the SLP row and performs `N*t` local rule
applications; the target output is `x_t[target]`.

**SLP encoding (same declared convention as Round-6 query bounds).** Terminal
bit node: 2-bit opcode + 1 value bit = 3 bits. `cat` node: 2-bit opcode + two
child references of `ref = max(1, ceil_log2(node_count))` bits. Root reference
`ref` bits; 1D length header `ceil_log2(N+1)` bits. `program_bits = node_bits
+ ref + length_header`. Derived derivation-tree expansion visits `2N-1` node
occurrences (full binary tree with `N` leaves) and writes `N` leaf bits. The
expanded baseline keeps two `N`-bit rows (`2N` bits).

**Counter definitions.**

- `slp_node_visits`: SLP node records inspected. Point query counts every node
  including the leaf; expanded derivation DFS counts each occurrence entered.
- `slp_point_queries`: base-row cells fetched through SLP point queries.
- `rule_evals`: local 3-bit truth-table applications (cone and expanded only;
  algebraic/direct/fold/relation-reduced shortcuts avoid rule evaluations).
- `bit_ops`: declared elementary bit operations = rule evaluations ×
  `(4 + anf_gate_ops(rule))` (3 input bit reads, 1 output write, plus exact
  ANF AND/XOR gate count of the local rule) + one bit read per base SLP query +
  XOR/fold/convolution/Frobenius toggles + explicit output XORs + expansion
  leaf writes and target read for expanded simulation.
- `index_ops`: declared index/loop operations counted by each algorithm:
  expanded `N*t` cell updates; cone `get_calls` (including memo hits);
  affine_poly Frobenius/convolution scans + exponent loop + support
  extraction; Rule-90 Lucas term enumeration count; fold offset iterations;
  finite_relation inner `get_calls` + 3 reduction operations; direct trivial
  small constant counts (2, or 1 for constant `t=0`).
- `total_ops = slp_node_visits + rule_evals + bit_ops + index_ops` — a declared
  unit-cost sum reported alongside the components; it is not a physical time.
- `memory_total_bits = grammar_program_bits + 16 rule-library bits +
  algorithm_state_bits + specialization_bits`. `algorithm_state_bits` is the
  explicit working state: expanded `2N`; cone `memo_entries ×
  (ceil_log2(t+1) + ceil_log2(N) + 1)`; affine_poly `3N + ceil_log2(t+1) + 4`;
  Rule-90 Lucas `N + 1 + ceil_log2(t+1)`; fold/direct small position/accumulator
  bits; finite_relation inner memo plus relation metadata bits; specialization
  bits are 4 for direct, 3 for fold, and `2*ceil_log2(t+1)+ceil_log2(2t+1)` for
  a relation. Recursion stack is not included in any algorithm's total; it is
  reported as `recursion_depth` for cone. All memory comparisons are within
  this declared convention, not an optimality claim.

## 3. Exact rule classification (all 256 rules)

### 3.1 Affine and trivial rules

Exact affine test `f(l,c,h) = a*l xor b*c xor c*h xor d`:

- **Homogeneous linear (8):** `0, 60, 90, 102, 150, 170, 204, 240`.
- **Affine with constant offset `d=1` (8):** `15, 51, 85, 105, 153, 165, 195,
  255` (all have `anf_degree=1`).
- **Direct trivial (8):** constant rules `0` (0) and `255` (1); single-input
  rules `15` (`NOT l`), `51` (`NOT c`), `85` (`NOT h`), `170` (`h`), `204`
  (`c`), `240` (`l`). Exact single-step shift/negation gives
  `x_T[i] = x_0[(i + T*p) mod N] xor ((T mod 2)*e)`.

The other 240 rules are genuinely nonlinear (`anf_degree >= 2`).

### 3.2 Monotone fold rules (6)

Exhaustively verified over every window of width `2t+1` for all `t=1..5`
(16,368 window checks; candidate set at `t=1` is exactly the six rules; 0
failures):

| rule | fold formula | window offsets | ANF degree / gate ops |
|---:|---|---|---:|
| 128 | `AND_{j=-T..T} x[i+j]` (`and_all`) | full cone | 3 / 2 |
| 254 | `OR_{j=-T..T} x[i+j]` (`or_all`) | full cone | 3 / 11 |
| 136 | `AND_{j=0..T} x[i+j]` (`and_right`) | right half | 2 / 1 |
| 192 | `AND_{j=0..T} x[i-j]` (`and_left`) | left half | 2 / 1 |
| 238 | `OR_{j=0..T} x[i+j]` (`or_right`) | right half | 2 / 3 |
| 252 | `OR_{j=0..T} x[i-j]` (`or_left`) | left half | 2 / 3 |

The formulas follow by induction (associativity and idempotence of AND/OR);
the finite window check is an exhaustive confirmation at `t<=5`. Fold query
counts `min(N, window_length)` distinct base positions and
`max(0, queries-1)` fold bit operations.

### 3.3 Finite shift-period identities (72 rules; 64 nonlinear)

For each rule we search for the lexicographically first identity `F^t = S^d F^s`
(`1 <= t <= 5`, `0 <= s < t`, `|d| <= t-s`) verified by exhaustive comparison
over all `2^(2t+1)` binary windows of radius `t`. Because the radius-1 CA map
`F^t` is radius-`t` local, this window exhaustion is an exact proof of the
global infinite-line map identity and therefore of the ring identity for every
width `N`. A verified relation gives the exact reduction, for every `T >= s`:
write `T = s + q*delta + r`, `delta=t-s`, `0<=r<delta`; then
`F^T = S^{q*d} F^{s+r}`, i.e. `x_T[target] = x_{s+r}[target + q*d]`.

- All 72 relation rules and their checked window totals are in
  `results.json.rule_classification.finite_relation_rules`; total window checks
  `8,568`.
- **64 nonlinear relation rules:** `1, 2, 3, 4, 5, 8, 10, 12, 16, 17, 19, 24,
  29, 34, 36, 38, 42, 46, 48, 52, 55, 63, 64, 66, 68, 71, 72, 76, 80, 95, 108,
  112, 116, 119, 127, 138, 139, 155, 171, 174, 175, 187, 189, 191, 200, 201,
  205, 207, 208, 209, 211, 219, 221, 223, 231, 236, 237, 239, 241, 243, 244,
  245, 247, 253`.
- The other 8 relation rules are the direct trivial affine rules
  `0,15,51,85,170,204,240,255`.
- Selected examples: Rule 2 `(t,s,d)=(2,1,1)`; Rule 4 `(2,1,0)` (idempotent
  after one step); Rule 8 `(3,2,-1)`; Rule 17 `(3,1,1)`; Rule 19 `(4,2,0)`;
  Rule 64 `(3,2,-1)`; Rule 119 `(3,1,1)`; Rule 200 `(2,1,0)`.

### 3.4 Candidate fast nonlinear families and coverage

Within the declared families and caps, **70 of 240 nonlinear rules** have an
exact certified shortcut: 64 finite-relation rules + 6 monotone fold rules.
The remaining **170 nonlinear rules** have no certified shortcut within these
families/cap; examples used in the benchmark panel are
`18, 30, 45, 57, 110, 184`. This is a bounded non-discovery statement, not an
impossibility claim: another identity at larger `t`, another representation or
another algebraic method could exist.

## 4. Exact query algorithms

1. **Expanded simulation.** Materialize the SLP row by derivation-tree DFS
   (`2N-1` node visits, `N` leaf writes), run `t` synchronous ring updates
   (`N*t` rule evaluations), return target bit.
2. **Cone query.** Memoized recursion over `(step, position mod N)` from the
   SLP without expansion; exact rule evaluations
   `E(N,t)=sum_{r=0}^{t-1} min(N,2r+1)` and base SLP point queries
   `min(N,2t+1)`.
3. **Affine polynomial query.** For all 16 affine rules: build the exact ring
   linear operator `p(S)^t over GF(2)` using Frobenius
   `p(S)^{2^j}=p(S^{2^j})` and exact XOR-toggled cyclic convolution; query the
   resulting support positions through SLP point queries; add the exact
   constant offset `d` using `eps=(a xor b xor c)` (for `t>=1`: offset `d` if
   `eps=0`, else `d*(t mod 2)`).
4. **Rule-90 Lucas query.** Exact submask formula
   `x_t[i] = XOR_{a submask of bits(t)} x_0[(i + 2a - t) mod N]` with parity
   cancellation of duplicate ring positions; applicable only to Rule 90.
5. **Finite-relation query.** Apply the verified reduction above and evaluate
   the reduced time via cone recursion. The reduced time is always `< t <= 5`
   in the declared cap, so its query work is bounded by the same small cone.
6. **Fold query.** Exact monotone fold for the six fold rules.
7. **Direct trivial query.** Exact constant or shift/negation formula for the
   eight direct rules (with `T=0` handled specially: it must return the base
   cell, not the constant output of the rule).

All algorithms return exactly the brute-force expanded simulation output in
all 1,440 benchmark cases and in the small verification batteries.

## 5. Benchmark grid and exact ratios

**Main grid:** 36 selected rules × 4 grammars (`alt_balanced`,
`seed_balanced`, `lcg_balanced`, `lcg_leftfold`) × sizes `N=16,32` × times
`t=0,1,4,8,16` with target `7 (N=16), 13 (N=32)` = **1,440 cases**. All outputs
match (0 mismatches). Algorithm case counts: expanded 1,440; cone 1,440;
affine_poly 640; finite_relation 640; direct_trivial 320; fold 240; Rule-90
Lucas 40.

### 5.1 Canonical exact ratios (`N=32, t=8, target=13`)

Each cell is `expanded_ops / best_compressed_ops` as an exact integer pair;
`0` denominator means the shortcut performs zero counted operations (constant
rule at `t>0`) so the ratio is formally undefined/unbounded in this model.

| rule | family | alt_balanced best alg | alt ratio exact | lcg_leftfold best alg | left ratio exact |
|---:|---|---|---:|---|---:|
| 0 | affine_trivial_direct | direct_trivial | 1632/0 (undefined) | direct_trivial | 1632/0 |
| 255 | affine_trivial_direct | direct_trivial | 1632/0 | direct_trivial | 1632/0 |
| 15 | affine_trivial_direct | direct_trivial | 1888/9 | direct_trivial | 1888/31 |
| 51 | affine_trivial_direct | direct_trivial | 1888/9 | direct_trivial | 1888/23 |
| 170 | affine_trivial_direct | direct_trivial | 1632/9 | direct_trivial | 1632/15 |
| 90 | affine_nontrivial | rule90_lucas | 1888/17 | rule90_lucas | 1888/45 |
| 60 | affine_nontrivial | affine_poly | 1888/39 | affine_poly | 1888/75 |
| 102 | affine_nontrivial | affine_poly | 1888/39 | affine_poly | 1888/59 |
| 105 | affine_nontrivial | affine_poly | 2400/57 | affine_poly | 2400/99 |
| 150 | affine_nontrivial | affine_poly | 2144/57 | affine_poly | 2144/99 |
| 4 | nonlinear_finite_relation | finite_relation | 3424/40 | finite_relation | 3424/82 |
| 2 | nonlinear_finite_relation | finite_relation | 3424/40 | finite_relation | 3424/61 |
| 8 | nonlinear_finite_relation | finite_relation | 2656/87 | finite_relation | 2656/187 |
| 19 | nonlinear_finite_relation | finite_relation | 3168/95 | finite_relation | 3168/165 |
| 200 | nonlinear_finite_relation | finite_relation | 3168/39 | finite_relation | 3168/81 |
| 128 | nonlinear_monotone_fold | fold_query | 2144/152 | fold_query | 2144/390 |
| 136 | nonlinear_monotone_fold | fold_query | 1888/80 | fold_query | 1888/170 |
| 238 | nonlinear_monotone_fold | fold_query | 2400/80 | fold_query | 2400/170 |
| 30 | nonlinear_no_certified_shortcut | cone_query | 2656/888 | cone_query | 2656/1126 |
| 110 | nonlinear_no_certified_shortcut | cone_query | 3168/1016 | cone_query | 3168/1254 |
| 18 | nonlinear_no_certified_shortcut | cone_query | 2912/952 | cone_query | 2912/1190 |

The full 36-row table and all 1,440 cases are in `results.json`; no ratio is
extrapolated to an exponent.

### 5.2 Componentwise accounting examples (`N=32, t=8, target=13`)

`Rule 90, alt_balanced` (grammar 55 bits; `g=7`, depth 6; row cost):

| algorithm | total_ops | node visits | point queries | rule evals | bit_ops | index_ops | memory bits |
|---|---:|---:|---:|---:|---:|---:|---:|
| expanded_simulation | 1888 | 63 | 0 | 256 | 1313 | 256 | 135 |
| cone_query | 696 | 102 | 17 | 64 | 337 | 193 | 881 |
| affine_poly_query | 39 | 12 | 2 | 0 | 9 | 18 | 175 |
| rule90_lucas_query | 17 | 12 | 2 | 0 | 3 | 2 | 108 |

`Rule 90, lcg_leftfold` (same row, grammar 452 bits, depth 32):
expanded 1,888; cone 934 (node visits 340); affine_poly 67 (node visits 40);
Lucas 45 (node visits 40). The same shortcut speedup changes by grammar shape:
the identical 2-point Lucas query inspects 12 nodes on the balanced grammar
and 40 on the left-fold grammar.

`Rule 4, alt_balanced`: expanded 3424 (nodes 63, rule evals 256, bit ops
2849); cone 1080 (nodes 102, rule evals 64, bit ops 721); finite_relation 40
(nodes 18, point queries 3, rule evals 1, bit ops 14, memory 106 bits).

`Rule 128, alt_balanced`: expanded 2144; cone 760; fold_query 152 (nodes 102,
point queries 17, bit ops 33, memory 87 bits). `Rule 30, alt_balanced`:
expanded 2656; cone 888 (nodes 102, rule evals 64, bit ops 529, memory 881
bits). `Rule 0, alt_balanced`: expanded 1632; cone 632; affine_poly 4;
direct_trivial 0 (zero time ops; memory 75 bits due grammar+rule metadata).

**Time-memory observation.** In these finite cases the generic cone is faster
than expanded simulation in time but uses more declared working memory (881
bits vs 135 bits for N=32, t=8) because it stores memo entries; the algebraic,
fold and direct shortcuts reduce both time and working memory relative to
cone in the sampled cases (with affine_poly keeping 3N mask bits: 175 bits at
N=32, still above expanded 135 bits but far below cone). Memory numbers are
serialization/model conventions, not physical lower bounds.

### 5.3 Rule-90 ring cancellation

On the ring width `N=16`, the exact GF(2) polynomial support of `A^8` is empty
(`support_weight=0`, `slp_point_queries=0`, output 0); the same zero support
occurs at `t=15,16`. The exact Lucas query at `t=8` enumerates 2 submasks whose
positions coincide mod 16 and cancel by parity (`odd_positions=0`,
`parity_cancelled_terms=2`). This is finite ring behavior verified against
brute force, not an asymptotic claim.

## 6. Grammar size table (exact declared encoding)

`program_bits` vs explicit row bits `N`; `nodes` includes terminal bit nodes
(hash-consed) and `cat` nodes; `depth` is root-to-leaf node count.

| N | grammar | nodes | depth | program_bits | explicit bits |
|---:|---|---:|---:|---:|---:|
| 16 | alt_balanced | 6 | 5 | 46 | 16 |
| 32 | alt_balanced | 7 | 6 | 55 | 32 |
| 64 | alt_balanced | 8 | 7 | 64 | 64 |
| 128 | alt_balanced | 9 | 8 | 88 | 128 |
| 256 | alt_balanced | 10 | 9 | 99 | 256 |
| 16 | seed_balanced | 9 | 5 | 85 | 16 |
| 32 | seed_balanced | 11 | 6 | 106 | 32 |
| 128 | seed_balanced | 15 | 8 | 148 | 128 |
| 256 | seed_balanced | 17 | 9 | 200 | 256 |
| 16 | lcg_balanced | 13 | 5 | 125 | 16 |
| 32 | lcg_balanced | 20 | 6 | 233 | 32 |
| 64 | lcg_balanced | 32 | 7 | 378 | 64 |
| 128 | lcg_balanced | 52 | 8 | 720 | 128 |
| 256 | lcg_balanced | 85 | 9 | 1350 | 256 |
| 16 | lcg_leftfold | 17 | 16 | 196 | 16 |
| 32 | lcg_leftfold | 33 | 32 | 452 | 32 |
| 64 | lcg_leftfold | 65 | 64 | 1028 | 64 |
| 128 | lcg_leftfold | 129 | 128 | 2308 | 128 |
| 256 | lcg_leftfold | 257 | 256 | 5124 | 256 |
| 16 | all_zero/one_balanced | 5 | 5 | 43 | 16 |
| 64 | all_zero/one_balanced | 7 | 7 | 61 | 64 |
| 128 | all_zero/one_balanced | 8 | 8 | 70 | 128 |
| 256 | all_zero/one_balanced | 9 | 9 | 96 | 256 |

First tested size at which declared `program_bits < N`: `alt_balanced` at
N=128, `seed_balanced` at N=256, all-zero/all-one at N=64; neither LCG grammar
wins at N<=256. At N=16/32 all programs are larger than the explicit row in
this declared bit encoding, even though node counts/depths compress structure;
compression is grammar- and encoding-dependent. All nodes are reachable in
every reported grammar (asserted by tests). The balanced and left-fold LCG
grammars expand to the identical row but differ at N=16 by nodes 13 vs 17,
depth 5 vs 16, program bits 125 vs 196, and point-query node visits (e.g.
target 7: both return the same bit with different path lengths).

## 7. False positives and negative results

1. **Homogeneous-linearity false positives (8 rules).** If "linear" is tested
   only as `a*l xor b*c xor c*h` without the constant term, the 8 affine-offset
   rules `15, 51, 85, 105, 153, 165, 195, 255` are flagged nonlinear; exact
   ANF has degree 1. Four are direct trivial and four (`105,153,165,195`) get
   the affine polynomial shortcut, so a naive "fast nonlinear" list would
   include affine rules as false positives.
2. **Small-ring false positives.** Ring relation scan at bounded `t<=4`:
   - `N=3`: 250/256 rules satisfy some `F^t=S^d F^s` on all 8 ring states,
     versus 72 infinite-line relation rules; **178 false positives (170
     nonlinear)**.
   - `N=4`: 210/256 ring rules versus 72 infinite-line; **138 false
     positives (134 nonlinear)**; selected witnesses include `110, 18, 57,
     184` (and `30` at N=3).
   - Rule 30 and Rule 110 send all 8 width-3 ring states to `(0,0,0)` at
     `T=3`, yet at N=6 a single-seed initial state is nonzero at `T=3`
     (exact witnesses in `results.json.false_positives.small_ring_collapse`)
     and neither has an infinite-line relation/fold certificate within caps.
   This is why finite-window exhaustion over all `2^(2t+1)` windows, not ring
   sampling, is used for classification.
3. **Empirical cone-speedup false positives.** On the fixture
   `alt_balanced, N=16, T=4, target=3`, the generic cone satisfies
   `cone_ops*2 <= expanded_ops` for **all 256 rules**, so a speedup threshold
   selects all 240 nonlinear rules, including **170 nonlinear false positives**
   with no certified shortcut (sample: `18,30,45,...`; e.g. Rule 30 cone 247
   vs expanded 688). Speedup comes from computing one cone instead of a full
   row and from the small grammar, not from rule structure.
4. **Fixture-specific separator caveat.** On
   `alt_balanced, N=32, T=8, target=13`, the best applicable compressed
   algorithm separates the 86 shortcut-capable rules (max ratio 152/2144 ≈
   0.0709, fold_query) from the 170 nonshortcut rules (min ratio 1272/4192 ≈
   0.3034, cone_query). This is an exact finite separator on this fixture only;
   it is not a classification theorem and is not extrapolated.
5. **Uniform-row degeneracy.** 128 rules satisfy `f(0,0,0)=0`; on an all-zero
   initial row they produce an all-zero trajectory (e.g., Rules 30,110,18,45 at
   T=8). A benchmark using only uniform rows would make those rules look
   trivially fast. Degenerate grammars (`all_zero`, `all_one`) are kept in the
   grammar-size table but excluded from the main benchmark grid.
6. **Grammar-shape reversal.** Generic cone on `N=16, T=16` beats expanded
   simulation on the balanced grammar (1825 < 1840) but loses on the left-fold
   grammar (1896 > 1840) for 8 rules: `15,51,60,85,90,102,136,192`. With the
   best certified shortcut portfolio in the selected finite grid, compressed
   queries never lose (0/360 cases), but the generic cone is not uniformly
   better than expanded simulation. No asymptotic claim is drawn from these
   finite reversals.

## 8. Verification summary

Deterministic checks in `data/results.json.checks` (all failures 0):

| battery | scope | comparisons / windows | failures |
|---|---|---:|---:|
| `classification` | all 256 rules, relation cap 5, fold cap 5 | 8,568 relation windows + 16,368 fold windows | 0 |
| `affine_battery` | all 16 affine rules, N=5, all 32 rows, t=0..8, all targets + Frobenius mask identity | 34,560 comparisons + 32 mask checks | 0 |
| `cone_battery` | all 256 rules, N=4, all 16 rows, t={0,1,2,3,5}, all targets | 81,920 comparisons | 0 |
| `relation_battery` | all 72 relation rules, N=4, all rows, t=0..10, all targets | 50,688 comparisons | 0 |
| `fold_battery` | all 6 fold rules, N=4, all rows, t=0..10, all targets | 4,224 comparisons | 0 |
| `rule90_battery` | all rows N=4 t<=10 all algorithms + N=16 cancellation | 2,112 comparisons; N16 t=8/15/16 weight 0 | 0 |
| `counter_formulas` | cone E/B formulas, wrap saturation, expanded counts, fold counts, affine offset cases, Lucas terms | all rows `ok` | 0 |
| benchmark grid | 36 rules × 4 grammars × 2 sizes × 5 times | 1,440 cases, all algorithm outputs match | 0 |

Independent test file adds small exact re-computations (grammar metrics,
selected profiles, canonical case, ring collapse N=3, claims ledger schema,
manifest SHA-256) rather than relying only on committed JSON.

## 9. Scope, limitations and open risks

- **Exact finite-window proofs are genuine for the stated identities** (`F^t =
  S^d F^s` and monotone fold formulas): because a radius-1 CA time-`t` map is
  radius-`t` local, checking every window of width `2t+1` proves the map
  identity for all configurations and all ring widths. The relation **search
  cap is t<=5**; absence of a relation for the 170 nonlinear rules is bounded
  by this cap and the six tested fold patterns, not a general impossibility.
- **Benchmark sizes are finite** (`N=16,32`, `t<=16`; full batteries N=4/5,
  t<=10). No exponent, scaling law, or asymptotic complexity is fitted or
  claimed from these numbers. Exact shortcut formulas are proved identities,
  but their bit/operation counts still follow the declared cost model.
- **Cost model conventions matter.** `total_ops` sums heterogeneous declared
  counters; ANF gate counts and memory serialization are explicit conventions,
  not physical energy/time. Wall-clock timings in `data/timings.json` are
  machine-dependent and excluded from the deterministic manifest. A different
  SLP encoding, alternative ANF circuit, or caching strategy changes small
  constants and crossover thresholds.
- **Not all rules/sizes are in the main grid.** All 256 rules are classified
  and tested in bounded batteries, but the main 1,440-case grid uses 36
  selected rules. Larger widths/times, open boundaries, periodic rings with
  arbitrary wrap effects beyond the sampled cases, rule as input, and binary
  time encodings are outside this lane.
- **Candidate nonlinear families are sufficient, not exhaustive.** 70
  nonlinear rules have verified shortcuts here; the 170 others may have
  identities at larger `t`, algebraic/block presentations, or specialized
  algorithms not implemented. Conversely, shortcuts like fold query still
  scale linearly with `T` (or with `min(N,2T+1)`); they are not claimed
  sublinear in `T` without qualification.
- **No lower bounds over all compressed-query algorithms are proved here.**
  The only generic upper bounds are cone recursion and the structural
  shortcuts; the benchmark measures implemented algorithms under exact
  counters and equality checks.

## 10. Strongest objection and next experiment

**Strongest objection.** Exact performance ratios on 1,440 finite small cases
cannot establish a rule family's asymptotic query complexity, and many
"nonlinear" shortcuts found here are simply finite-order/periodic ECA
dynamics (e.g. `F^2=F` or `F^3=S F`) that make the rule globally simple rather
than solving a genuinely complex compressed prediction problem. The benchmark
supports only exact bounded evidence plus the proved finite-window identities;
the 170-rule no-shortcut list is cap-relative.

**Next experiment.** Extend the relation search beyond `t=5` for the 170
remaining nonlinear rules (bounded exhaustive search over `t=6..8` windows or
de Bruijn/preimage automata), and test open-boundary / larger-ring variants to
see whether any additional finite-order families appear or whether the
remaining rules genuinely require generic cone work; keep all claims
parameterized by caps and sizes.
