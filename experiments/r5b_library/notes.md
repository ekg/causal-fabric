# Lane 7 — Round 5B: heterogeneous compiled-program library and caching economics

All computations in this lane are exact integer / exact fraction / exact
exhaustive enumerations over the declared finite model.  Status labels follow
the repository protocol (`proved`, `independently reproduced`, `numerically
supported`, `conjectural`, `refuted`).  The machine-readable ledger is
`experiments/r5b_library/claims.tsv`; results are
`experiments/r5b_library/results.json` with SHA-256 manifest
`experiments/r5b_library/manifest.json`.  **No asymptotic complexity or
scaling claim is made from these finite instances.**

## 1. Question and answer in one paragraph

We price a heterogeneous population of CA region types (different block
widths / elementary rules) under four designs: per-instance direct tables,
homogeneous-copy sharing (the Round 5 lane 2/10 amortized form
\(M_{\rm program} + n M_{\rm state}\), applied per identical-copy group),
a shared full library compiling every distinct type, and a partial shared
library compiled under a limited program-storage budget.  A compiled
local-rule program is smaller in storage and compile work than a direct
transition table but slower per step; therefore storage-only accounting
favours the full library for every \(n\ge1\), while runtime weighting and/or
a binding program-storage capacity create exact crossover thresholds where
a **partial** library strictly beats both per-instance tables and the full
library.  Exact static selection reduces to an explicit 0/1 knapsack over
per-type deltas; exact dynamic caching is a bitmask-subset DP whose
storage-price frontier has exact rational intervals where a partial cache
is strictly optimal, and weighted/variable-size Belady/LRU/FIFO fail on
explicit small counterexamples.  Multi-host placement with compile-once
global cost additionally beats host-independent per-host sharing.

## 2. Model and accounting units

A catalog type is a width-\(w\) open block with local rules
\(f_r(l,c,h) = (r \gg (4l+2c+h)) \& 1\) and exact transition
\(x' = \texttt{block\_step}(\texttt{rules},w,x,b)\), \(b=2L+R\in\{0,1,2,3\}\)
(the Round 3/4 convention; reused via
`experiments.contextual_use.core`).

Two exact realizations of the one-step transition function are priced:

| realization | storage | compile gates | runtime per block step | state per instance |
|---|---:|---:|---|---:|
| direct table `t` | \(t = 4\cdot 2^w\cdot w\) bits | \(b = 4\cdot 2^w\cdot w\) truth-table output evaluations | 1 table lookup | \(w\) bits |
| compiled local-rule program `p` | \(p = 8w\) bits | \(q = 8w\) truth-table output bits | \(w\) cell-rule gate evaluations | \(w\) bits |

The direct table stores the next state for all \(2^w\cdot4\) pairs
\((x,b)\); the compiled program stores the \(w\) 8-bit local truth tables.
The program is verified to reproduce `block_step` on every \((x,b)\) pair for
all six catalog types (224 entries, 0 mismatches) and the table metrics
match Round-4 `cost_full_state` (`full_transition_entries`,
`full_transition_bits`, `preprocessing_cell_evals_if_full_table`,
`runtime_table_lookups_per_step`, `runtime_on_the_fly_cell_evals_per_step`).

A shared library stores one compiled program per compiled type; all
instances of that type are **library hits**.  Instances of uncompiled types
store their own direct tables and are **table fallbacks** (library misses).
Program storage/compile work is charged once; table storage/compile work is
charged per instance; the \(w\)-bit state is charged per instance in every
design and cancels in design differences.

Components are always reported separately: discrete storage bits, compile
gates, table lookups per step and program gate evaluations per step.  The
headline scalarisation is an **explicit declared convention**

\[
\text{scalar} = \text{total\_storage\_bits}
 + \lambda\,\text{compile\_gates}
 + \mu\,(\text{table\_lookups} + \text{program\_gate\_evals}),
\]

with nonnegative integer weights \((\lambda,\mu)\) from the presets in
`results.json.meta.weight_presets`: `storage_only` (0,0), `storage_compile`
(1,0), `storage_runtime` (0,1), `balanced` (1,1), `compile_heavy` (4,1),
`runtime_heavy` (1,4), `runtime_moderate` (1,20), `runtime_high` (1,80).
Weights are accounting conventions, not physical exchange rates; every
result below is also accompanied by its raw component vector, and no
exchange rate is inferred from the model.

Catalog types (mixed local rules, seed 20250501, horizon \(h=2\) default):
`W2_A=(30,90)`, `W2_B=(110,150)`, `W3_A=(110,30,90)`,
`W3_B=(150,60,204)`, `W4_A=(90,150,30,60)`, `W4_B=(30,110,204,90)`.
Per-type metrics are \((t,b,p,q,g)=(32,32,16,16,2)\) for \(w=2\),
\((96,96,24,24,3)\) for \(w=3\), \((256,256,32,32,4)\) for \(w=4\).

## 3. Homogeneous-copy sharing and exact thresholds

For \(n\) identical instances of one type over horizon \(h\), compare
per-instance tables (cost \(n(w+t)+\lambda n b+\mu n h\)) with one shared
program (cost \(p+n w+\lambda q+\mu n h g\)).

**Threshold theorem (exact integer arithmetic; proved).**
Shared program strictly beats per-instance tables iff

\[
n\,\underbrace{(t+\lambda b-\mu h(g-1))}_{D} > p+\lambda q .
\]

- When \(D>0\), the smallest strictly winning multiplicity is
  \(n_{\min}=\lfloor (p+\lambda q)/D\rfloor+1\); if \((p+\lambda q)\bmod D=0\)
  there is an exact tie at \(n=(p+\lambda q)/D\).
- When \(D\le 0\), sharing is never strictly better for any \(n\ge1\).
- Storage-only (\(\lambda=\mu=0\)): \(n_{\min}=\lfloor p/t\rfloor+1=1\).
- Compile-only: \(n_{\min}=\lfloor q/b\rfloor+1=1\).
- For given \(n,\lambda=1\), the critical runtime weight where costs tie is
  \(\mu_{\rm crit}=\dfrac{n(t+\lambda b)-(p+\lambda q)}{n h(g-1)}\); sharing
  is strictly cheaper iff \(\mu<\mu_{\rm crit}\) (for \(g>1\)).

Verified exhaustively: 2,304 checks over 6 catalog types × 8 weight presets ×
\(h\in\{1,2,3,4\}\) × \(n=1..12\), **0 mismatches**; critical-μ rows also 0
mismatches.  Representative \(h=2\) smallest winning multiplicities:

| preset \((\lambda,\mu)\) | W2 | W3 | W4 |
|---|---:|---:|---:|
| storage_only (0,0) | 1 | 1 | 1 |
| storage_compile (1,0) | 1 | 1 | 1 |
| storage_runtime (0,1) | 1 | 1 | 1 |
| balanced (1,1) | 1 | 1 | 1 |
| compile_heavy (4,1) | 1 | 1 | 1 |
| runtime_heavy (1,4) | 1 | 1 | 1 |
| runtime_moderate (1,20) | **2** | 1 | 1 |
| runtime_high (1,80) | never | never | **3** |

Exact critical runtime weights at \(h=2,\lambda=1\):

| type | \(n=1\) | \(n=2\) | \(n=4\) | \(n=8\) |
|---|---:|---:|---:|---:|
| W2 | 16 | 24 | 28 | 30 |
| W3 | 36 | 42 | 45 | 93/2 |
| W4 | 224/3 | 80 | 248/3 | 84 |

Example component comparison (homogeneous, \(h=2\)):

| type | \(n\) | preset | table scalar | shared scalar | shared better? |
|---|---:|---|---:|---:|---|
| W2 | 1 | balanced | 68 | 38 | yes |
| W2 | 1 | runtime_moderate | 106 | 114 | no (table faster) |
| W2 | 2 | runtime_moderate | 212 | 196 | yes |
| W4 | 1 | runtime_high | 676 | 708 | no |
| W4 | 4 | runtime_high | 2704 | 2640 | yes |

At \(\mu=16\), W2 \(n=1\) is an exact tie (68 = 68); \(n\ge2\) strictly
prefers the shared program.  This is the homogeneous-copy baseline from
Round 5 lane 2/10 in the declared model.

## 4. Static heterogeneous library: subset compilation and exact solvers

Population: types \(i=1..m\) with multiplicities \(n_i\).  A compiled subset
\(S\) stores program \(i\) once if \(i\in S\) and gives every instance of
type \(i\) a library hit; types outside \(S\) use per-instance direct tables.
Let \(\Delta_i\) be the shared-program minus per-instance-table scalar
difference:

\[
\Delta_i = p_i+\lambda q_i+\mu n_i h g_i
          - n_i\bigl(t_i+\lambda b_i+\mu h\bigr).
\]

Then

\[
\text{scalar}(S) = \text{scalar}(\varnothing) + \sum_{i\in S}\Delta_i,
\qquad \sum_{i\in S} p_i \le B .
\]

**Exact characterization (proved).** Static library placement is exactly a
0/1 knapsack with item weight \(p_i\) and cost delta \(\Delta_i\).
Consequently:
- if every \(\Delta_i\ge0\), \(S=\varnothing\) (per-instance tables) is
  optimal; if every \(\Delta_i\le0\) and \(\sum_i p_i\le B\), the full
  library is optimal;
- a **strict partial optimum** \(0<|S|<m\) beating both tables and the
  feasible full library requires some \(\Delta_i<0\) and some \(\Delta_j>0\)
  (or a binding capacity that excludes types with \(\Delta<0\));
- unconstrained homogeneous-group sharing is \(S_{\rm hom}=\{i:\Delta_i<0\}\);
  it equals the capacity-constrained partial optimum iff
  \(\sum_{i\in S_{\rm hom}}p_i\le B\), and is **infeasible** when the
  capacity binds.  This is the exact sense in which capacity couples the
  homogeneous-copy economics across heterogeneous types.

Exhaustive `enumerate_subsets` and `subset_knapsack_dp` agree on all
**444** capacity-constrained panel cases (0 mismatches).  Baselines reported
for every population: `table_only` (\(S=\emptyset\)), `full_library`
(\(S=\) all; capacity feasibility flagged), `homogeneous_group_sharing`
(\(S=\{i:\Delta_i<0\}\)), `dominant_type_sharing` (only the largest
multiplicity group), `best_single_type_compilation`, and
`partial_library_optimum` (exact best feasible subset).

### 4.1 Exact partial-library witnesses (W2:1, W3:6, W4:3, \(h=2\), 10 instances)

(a) **No capacity, runtime_moderate (1,20)** — partial beats both tables and
the feasible full library:
\(\Delta=[8,-624,-1112]\), optimal \(S=\{W3,W4\}\) (mask 6),
scalar 1448 vs table 3184 vs full 1456.  Full library is feasible and has
lower storage (104 vs 120 bits) and compile gates (72 vs 88) but higher
runtime-weighted scalar; the rare W2 has \(\Delta_0=+8>0\) and is excluded.

| design | compiled | storage bits | compile gates | lookups | program gate evals | scalar | hits/fallbacks | capacity |
|---|---|---:|---:|---:|---:|---:|---|---:|
| per-instance tables | {} | 1408 | 1376 | 20 | 0 | 3184 | 0 / 10 | — |
| homogeneous group | {W3,W4} | 120 | 88 | 2 | 60 | **1448** | 9 / 1 | — |
| dominant type only | {W3} | 856 | 824 | 8 | 36 | 2560 | 6 / 4 | — |
| full library | {W2,W3,W4} | 104 | 72 | 0 | 64 | 1456 | 10 / 0 | — |
| partial optimum | {W3,W4} | 120 | 88 | 2 | 60 | **1448** | 9 / 1 | — |

(b) **Capacity \(B=48\), balanced (1,1)** — capacity binds; full library
infeasible (program storage 72 > 48), optimal subset \(\{W2,W4\}\) (mask 5),
scalar 1320 vs table 2804; homogeneous group \(\{W2,W3,W4\}\) is infeasible.
\(\Delta=[-30,-1080,-1454]\); knapsack chooses W4 (32 bits) + W2 (16 bits)
over W3 alone (24 bits; scalar 1724) or other feasible subsets.

| design | compiled | program storage | table storage | total storage | compile gates | runtime ops | scalar | feasible |
|---|---|---:|---:|---:|---:|---:|---:|---|
| per-instance tables | {} | 0 | 1376 | 1408 | 1376 | 20 | 2804 | yes |
| homogeneous group | all | 72 | 0 | 104 | 72 | 64 | 240 | **no** |
| partial optimum | {W2,W4} | 48 | 576 | 656 | 624 | 40 | **1320** | yes |

(c) **Capacity \(B=56\), balanced**: optimal \(\{W3,W4\}\), scalar 270 vs
table 2804; full still infeasible.  (d) **Capacity \(B=72\),
runtime_moderate**: full feasible, partial 1448 < full 1456.

Exact general condition for partial beating all-or-none is therefore:
with \(B\) finite, the knapsack optimum \(S^*\notin\{\emptyset,\text{all}\}\)
satisfies \(\sum_{i\in S^*}\Delta_i<0\) and either the full library is
infeasible (\(\sum p_i>B\)) or \(\Delta_j>0\) for at least one excluded
type \(j\) (or ties); the witnesses above realize every branch.

### 4.2 Seeded heterogeneous population panel (seed 20250501)

120 deterministic populations: \(m\in\{3,4,5\}\) distinct catalog types,
multiplicities \(n_i\in[1,8]\), capacity drawn from
\(\{None,16,24,32,40,48,56,64,72,80,96,112,128\}\).  Each population is
solved exactly for each preset; 480 analyses, all DP cross-checks passed.

| preset | table_only | partial | full_library | partial beats all-or-none | full feasible | full infeasible | hom. group feasible | hom. group infeasible | partial beats dominant | ties |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| storage_only (0,0) | 2 | 83 | 35 | 83 | 35 | 85 | 35 | 85 | 96 | 5 |
| balanced (1,1) | 2 | 83 | 35 | 83 | 35 | 85 | 35 | 85 | 96 | 5 |
| runtime_moderate (1,20) | 4 | 85 | 31 | 85 | 35 | 85 | 36 | 84 | 96 | 5 |
| runtime_high (1,80) | 43 | 77 | 0 | 77 | 35 | 85 | 98 | 22 | 100 | 15 |

Key exact observations:
- In every preset partial never strictly beats the unconstrained
  homogeneous-group optimum in scalar cost (0/120): an unconstrained per-type
  optimum is the scalar lower bound; capacity binding makes it infeasible
  (85/120 in storage_only/balanced/runtime_moderate, 22/120 runtime_high),
  and the exact knapsack then differs.
- `partial_beats_full_library_scalar` is 5/120 at runtime_moderate (full
  feasible in those cases) and 120/120 at runtime_high because the full
  library compiles types whose positive \(\Delta_i\) exceeds their table
  fallback; note that whenever full is infeasible its scalar is computed
  ignoring capacity and is only an unconstrained reference.
- `runtime_high` makes per-instance tables optimal or part of the optimum
  much more often (43 table_only, 77 partial), because table runtime 1
  lookup beats program runtime \(w\) gate evals when \(\mu=80\).

### 4.3 Two-type threshold grid (W2, W3; \(h=2\))

\(n_1,n_2\in[1,8]\), capacities \(\{None,16,40\}\), presets
balanced/runtime_moderate: 384 grid points; closed-form delta subset
prediction matches exhaustive optimum on **all 384** points (0 mismatches).
Exact regime counts:

| preset | capacity | regime counts (compiled set) |
|---|---:|---|
| balanced | None | full {0,1}: 64/64 |
| balanced | 16 | partial {0}: 64/64 |
| balanced | 40 | full {0,1}: 64/64 |
| runtime_moderate | None | partial {1}: 8 (n1=1), full {0,1}: 56 |
| runtime_moderate | 16 | table_only {}: 8 (n1=1), partial {0}: 56 |
| runtime_moderate | 40 | partial {1}: 8 (n1=1), full {0,1}: 56 |

Exact boundary cell: runtime_moderate, no capacity, (n1,n2)=(1,1):
\(\Delta=[8,-64]\), optimal partial {W3} scalar 277 vs full 285 vs table
341; at (2,1) \(\Delta=[-16,-64]\), full is optimal (scalar 367).  At
capacity 16 the boundary is n1=1 → table_only (scalar 341), n1≥2 → partial
{W2}; the boundary follows exactly
\(n_1 > (p_0+\lambda q_0)/(t_0+\lambda b_0-\mu h(g_0-1))=32/24\).

## 5. Dynamic compiled-program caching

Requests are a finite sequence of type indices.  A cache of capacity \(B\)
bits holds a subset of compiled programs with total program storage ≤ \(B\).
Every request executes the compiled program; a hit costs no compile gates;
a miss pays \(q_i\) compile gates and may insert \(i\), evicting any
feasible subset (or bypass insertion and discard).  Runtime program gate
evaluations are identical across policies and reported separately; the
exact objective here is compile gates (or scalar storage price
\(\sigma B + \lambda\cdot\text{compile\_gates}\)).

**Exact solvers.** `cache_dp` is a Bellman DP over resident subsets
(bitmasks); `cache_mandatory_insert_dp` forbids bypass; `cache_belady`,
`cache_lru`, `cache_fifo` simulate policies.  The offline DP matches an
independent exhaustive enumeration of every feasible action path on all
three-type sequences of length ≤4 over 7 capacities (tests).  Only subset
sums of program sizes can be strictly optimal capacities (any capacity
between two subset sums admits the same cache states at higher storage
charge); `cache_capacity_frontier` computes exact rational storage-price
intervals where each capacity is strictly optimal.

### 5.1 Capacity frontier and partial-cache thresholds

Catalog types [W2,W3,W4] (programs 16,24,32 bits), compile gates [16,24,32].

Sequence `short_cycle = [0,1,2,0,1]`:

| capacity bits | min compile gates | misses | hits | strict-optimal sigma interval |
|---:|---:|---:|---:|---|
| 0 | 112 | 5 | 0 | \(\sigma>1\) |
| 16 | 96 | 4 | 1 | never |
| 24 | 88 | 4 | 1 | never |
| 32 | 88 | 4 | 1 | never |
| 40 | 72 | 3 | 2 | \(0<\sigma<1\) |
| 48 | 72 | 3 | 2 | never (dominated by 40) |
| 56 | 72 | 3 | 2 | never (dominated by 40) |
| 72 (full) | 72 | 3 | 2 | never for \(\sigma>0\) (tie at 0) |

Partial capacity 40 has the same compile cost as full capacity 72 with
40 bits rather than 72 bits storage, so it strictly beats full cache at
every positive storage price; at \(\sigma=1\), capacities 0, 16, 24 and 40 tie at
scalar 112.

Sequence `long_cycle = [0,1,2,0,1,0,2,0,1]`:

| capacity bits | min compile gates | misses | hits | strict-optimal sigma interval |
|---:|---:|---:|---:|---|
| 0 | 200 | 9 | 0 | \(\sigma>3\) |
| 16 | 152 | 6 | 3 | \(2<\sigma<3\) |
| 24, 32 | 152 | 6 | 3 | never (dominated by 16) |
| 40 | 104 | 4 | 5 | \(1<\sigma<2\) |
| 48, 56 | 104 | 4 | 5 | never (dominated by 40) |
| 72 (full) | 72 | 3 | 6 | \(0<\sigma<1\) |

Thus at storage price \(\sigma=5/2\), partial capacity 16 is strictly
optimal: scalar \(2.5\cdot16+152=192\) versus no-cache 200 and full-cache
\(2.5\cdot72+72=252\).  At \(\sigma=3/2\), partial capacity 40 is optimal
(164 vs 200 vs 180).  At \(\sigma=1/2\), full capacity 72 is optimal
(108 vs 200 vs 160).  At \(\sigma=3\), capacities 0 and 16 tie (200), and at
\(\sigma=4\) capacity 0 wins (200).  This is an exact instance where a
partial cache beats both all-or-none policies (no cache and full cache).

### 5.2 Weighted and variable-size cache replacement failures

Standard Belady farthest-in-future with mandatory insertion is optimal for
unit-size uniform-cost caching; it fails here for two distinct exact
reasons:

1. **Bypass / oversized or expensive transient program** (CA-linked):
   sequence `[W2,W3,W2]`, capacity 24 bits.  W3 is 24 bits and evicts W2
   (16 bits); Belady recompiles W2: 56 compile gates, 3 misses, 0 hits.
   Exact DP bypasses caching W3 and keeps W2: 40 compile gates, 2 misses,
   1 hit.  Abstract equal-size weighted: 16-bit programs with compile costs
   [1,50,2], sequence `[0,1,0]`, capacity 16: Belady 52 vs exact 51.
2. **Eviction choice ignoring compile weights** (CA-linked with mandatory
   insertion): `[W2,W3,W4,W2,W3]`, capacity 56 bits.  Belady evicts W3
   (next use farther, compile cost 24) instead of W2 (compile cost 16):
   96 compile gates, 4 misses.  Mandatory-insertion optimum evicts W2:
   88 gates, 4 misses; bypass-enabled exact DP 72 gates, 3 misses (bypass
   W4 keeps both W2,W3 cached).  Abstract equal-size weighted [1,50,2],
   `[0,1,2,0,1]`, capacity 32: Belady 103/4 misses vs mandatory optimum
   54/4.

Seeded sequence panel (seed 20250602, 60 sequences of length 8 over 3
types, 7 capacities × = 420 checks): exact DP strictly better than Belady
in 185 checks, LRU in 202, FIFO in 198, mandatory-insertion DP in 184; never
worse than any policy; total hits 1600 / misses 1760; max Belady regret 64
gates; at full capacity all policies agree 60/60 (same as `full_cache`).
Thus policy choice is not a rounding detail: exact offline optimization is
strictly required for weighted/variable-size program caches.

## 6. Multi-host placement

\(H=2\) hosts, per-host multiplicities \(n_{i,h}\), per-host program storage
capacity \(B_h\).  If type \(i\) is placed at host \(h\), that host's
instances run the compiled program; otherwise they use per-instance tables.
Compilation is charged **once per type if placed on any host** (shared
object store), while program storage is charged per host copy.  Exact
exhaustive enumeration over all feasible per-host masks is compared with
all-local tables, full replication and a host-independent optimum that
solves each host separately and pays compile per host.

Exact witnesses (\(h=2\)):

| witness | counts per host | caps | preset | optimal masks | scalar | all-local | full replicated | host-independent |
|---|---|---|---:|---|---:|---:|---:|---:|
| A | [[9,2,1],[2,2,3]] | [40,48] | balanced | [[W2,W3],[W2,W4]] | **1192** | 3608 | infeasible (72>40/48) | 1208 |
| A' | same | [40,48] | runtime_moderate | [[W2,W3],[W2,W4]] | **2826** | 4330 | infeasible | 2842 |
| B | [[1,4,3],[1,5,2]] | [72,72] | runtime_high | [[W4],[W4]] | **6963** | 7027 | feasible, 8427 | 6995 |

Witness A hand-check: state 50, program storage 88, table storage 448,
compile program 72, compile table 448, runtime lookups 6, runtime program
gate evals 80; balanced scalar \(586+520+86=1192\).  W2 is replicated to
both hosts after one global compile, W3 placed only at host 0, W4 only at
host 1; the other host's instances of those types use tables.  Witness B
shows the same partial structure when full replication is feasible: rare
width-2/width-3 types prefer tables at runtime weight 80 while W4 is
compiled at both hosts.

Seeded 40-case panel (seed 202503, H=2, 3 types, per-host counts 0..6,
capacity pairs from (40,40),(40,48),(48,48),(56,56),(72,72)):

| preset | partial placement optimum | beats all-local | full feasible | full infeasible | beats all-or-none | beats host-independent | feasible configs checked |
|---|---:|---:|---:|---:|---:|---:|---:|
| balanced (1,1) | 36/40 | 40/40 | 9 | 31 | 36/40 | 34/40 | 1746 |
| runtime_moderate (1,20) | 36/40 | 40/40 | 9 | 31 | 35/40 | 39/40 | 1725 |
| runtime_high (1,80) | 32/40 | 32/40 | 4 | 36 | 32/40 | 19/40 | 1599 |

Total 5,070 feasible configurations checked, 0 errors.  Host-independent
sharing loses when compile-once global sharing makes replicating a popular
program to both hosts cheaper (witness B difference 32 = one W4 compile).

## 7. Compile/gate/storage/runtime summary and negative results

1. **No free lunch in storage-only accounting.** For every \(w\ge2\),
   \(p=8w<t=4\cdot2^w\cdot w\) and \(q=8w<b=4\cdot2^w\cdot w\), so under
   \((\lambda,\mu)=(0,0)\) or \((1,0)\), the full library is the unique
   scalar optimum when unconstrained (up to zero-delta ties).  Partial
   library optimality requires either a binding storage capacity \(B\) or a
   positive runtime weight above the exact \(\mu_{\rm crit}\) of some rare
   type.  In the seeded panel partial is optimal in 83/120 balanced cases
   only because 85/120 capacities bind; the 35 unconstrained feasible cases
   choose full library.
2. **Homogeneous-copy sharing is not sufficient for heterogeneous
   populations.** Group-wise homogeneous sharing equals the unconstrained
   partial optimum in scalar but is infeasible whenever
   \(\sum_{\Delta_i<0}p_i>B\) (85/120 balanced, 84/120 runtime_moderate,
   22/120 runtime_high).  The naive transfer of homogeneous results by
   compiling only the dominant multiplicity group is suboptimal in
   96/120–100/120 seeded populations.  Exact capacity-constrained partial
   selection is a knapsack, not a single threshold.
3. **No raw-unit mixing.** State bits (identical across designs) cancel in
   deltas; program storage, table storage, compile gates, lookups and cell
   gate evaluations are reported separately; scalar totals are always
   labelled with their \((\lambda,\mu)\).  Reversals between component
   winners and scalar winners are visible in the witness tables (e.g.
   witness A full library wins storage/compile but loses scalar at
   runtime_moderate).
4. **Dynamic caching is not Belady.** Belady/LRU/FIFO are not optimal under
   weighted compile costs and/or variable program sizes; exact offline DP
   finds strict improvements in 185–202 of 420 seeded checks and has explicit
   L=3/L=5 counterexamples, including same-miss-count eviction failures
   (96 vs 88 gates) and bypass failures (56 vs 40; 52 vs 51).
5. **Partial cache thresholds are exact and finite.** Storage-price intervals
   are exact rationals; partial capacity beats both no-cache and full-cache
   in explicit intervals (long_cycle: 16 bits for \(\sigma\in(2,3)\), 40 bits
   for \(\sigma\in(1,2)\), 72 bits for \(\sigma\in(0,1)\); short_cycle: 40 bits
   strictly optimal for \(\sigma\in(0,1)\) and dominates 72-bit full cache
   at every \(\sigma>0\)).
6. **Placement differs from per-host independent sharing.** Global
   compile-once cost creates exact gains for replicating a program to
   multiple hosts; partial/replicated placements beat all-or-none and the
   host-independent optimum in exact small instances (witnesses A/B and
   32–36/40 seeded cases depending on preset).
7. **Quantitative non-claims.** Finite sizes only (catalog widths 2–4,
   horizons 1–4, panels ≤120 populations, cache sequences length ≤9,
   placement ≤40 cases); no asymptotic exponent, average-case frequency,
   NP-hardness proof or hardware cost model is claimed.  The static model
   prices the stateless transition function only; Round-4 interface/encoder
   tables for a declared environment/task are not included, and no bridge
   between this library accounting and a physical CA simulation bound is
   asserted.

## 8. Open risks and scope limits

- **Program representation.** The compiled local-rule LUT program (8 bits
  per cell) is a deliberately simple exact representation.  Circuit
  minimization, reduced decision diagrams, shared sub-programs across
  types, and rule-equivalence canonicalization can reduce \(p,q,g\) and
  change the exact crossovers; Round 5 lane 2/10 results should be compared
  on the same representation before integrating numbers.
- **Cross-lane normalization.** The homogeneous-copy comparison here uses
  the declared amortized formula and the local-LUT metrics; it is not a
  numerical import of the Round 5 lane 2/10 held-out CA results (those
  lanes are in separate worktrees and were not readable here).  The
  comparison is formula-level and exact in this model.
- **Scalarization dependence.** Partial-library and cache outcomes often
  depend on \((\lambda,\mu)\) or storage price \(\sigma\).  We report raw
  component vectors and exact intervals; no universal scalar ranking is
  claimed.
- **Cache model.** Compile-on-miss, no persistence to secondary storage,
  single shared cache, no write-back/coherence/multi-core.  Multi-level or
  distributed cache hierarchies, prefetching, and compile-time parallelism
  are not modeled.
- **Placement model.** Only \(H=2\) hosts and compile-once global object
  store; no transfer/network latency, no eviction in placement, no
  fractional program sharing, and per-host capacities in bits.
- **Task-level coupling.** For actual simulation tasks, minimizing a
  region quotient (Round 4) may produce smaller per-instance tables than a
  direct full transition table; a combined library of minimized task
  programs and shared local-rule programs is left to integration.

## 9. Reproduction, files, manifest

Files:
- `experiments/r5b_library/core.py` — model, metrics, thresholds, subset and
  knapsack solvers, cache DP/policies/frontier/search, placement solver.
- `experiments/r5b_library/run_benchmark.py` — deterministic benchmark
  driver (writes `results.json` and `manifest.json`).
- `experiments/r5b_library/results.json` (172,310 bytes) and
  `manifest.json`; `claims.tsv`; `notes.md`.
- `tests/test_r5b_library.py` — exact unit/integration tests, independent
  brute-force cache verifier, hand-recomputed placement witness, manifest
  and source-reproducibility checks.

Commands from repository root:
```bash
python3 -m experiments.r5b_library.run_benchmark   # <1 s, writes results + manifest
python3 -m pytest -q tests/test_r5b_library.py
```

Deterministic parameters (also in manifest): `SEED = 20250501`, default
horizon `h = 2`, catalog specs as in section 2, seeded panels seeds
`20250501` (static), `20250602` (dynamic cache, `SEED+101`), `20250703`
(placement, `SEED+202`); no wall-clock or unseeded randomness.  Verification totals:
224 compiled-program entries checked (0 mismatches), 2304 threshold checks
(0 mismatches), 444 static DP cross-checks (0 mismatches), 384 two-type grid
points (0 prediction mismatches), 420 cache policy checks exact never worse
than policies, 5,070 placement feasible configurations checked.

Current SHA-256 (regenerate after any source edit):
- `results.json`:
  `89e3931a83278b2ae7a9c12cdf384ee9f6c151ef9f0312d6a8cfd25a433f3b16`
  (172,310 bytes);
- `manifest.json` source hashes: `core.py`
  `66ec7d145790c9ba9518e058a820668cde5856e4e699bffbcfcd67087e941bcd`,
  `run_benchmark.py`
  `74be3a8efb61d777a75e8b02b8a3330d47f34fc9940f3f577880a3884708f3a1`.
