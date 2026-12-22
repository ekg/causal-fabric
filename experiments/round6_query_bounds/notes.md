# Lane 6 — Round 6: grammar-compressed query bounds

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`. Everything computed in this lane is exact
integer/boolean arithmetic; no floating point, numerical SVD, random
generator state or wall-clock claim is used in the certificates. Ratios in
the prose below are rounded illustrations of exact integer pairs; the
machine-readable `data/results.json` stores only exact integer/boolean
`_num`/`_den` fields and counts.

## 0. Reproduction

```bash
python3 -m experiments.round6_query_bounds.run_all
python3 -m pytest -q tests/test_round6_query_bounds.py
```

Artifacts:

- `experiments/round6_query_bounds/core.py` — 1D/2D SLP grammars, exact
  queries, DFA/transducer evaluation, ROBDD/residual helpers, CA cone and
  Rule-90 shortcut.
- `experiments/round6_query_bounds/examples.py` — exact families, tables,
  boundary table.
- `experiments/round6_query_bounds/checks.py` — bounded verification batteries.
- `experiments/round6_query_bounds/data/results.json` — deterministic results.
- `experiments/round6_query_bounds/manifest.json` — SHA-256/parameters.
- `experiments/round6_query_bounds/claims.tsv` — claim ledger.

The committed test suite has 8 tests and passes in about 0.3 s. The run_all
script takes about 0.2 s. All counts below come from the committed
`data/results.json`.

---

## 1. Question and short answer

We ask when membership/query/evaluation on grammar-compressed CA/transducers
is cheap versus hard, and prove an exact query-versus-size tradeoff for named
representations rather than a universal complexity claim.

**Short answer.** For the named representations here, **fixed-output bitmaps
and finite-state queries are provably cheap**:

- a cell of a 2D SLP spacetime bitmap costs at most `depth <= g` node
  inspections and never requires expansion, while the expansion can be
  `Theta(2^g)` cells;
- evaluation of a total finite-state machine with `s` states on an
  SLP-compressed word takes exactly `g*s` bottom-up transition-table lookups
  (or at most `g*s` memoized `(node,state)` pairs), independent of expanded
  length `N`;
- a cell of a radius-one CA at time `t` from an SLP-compressed initial ring
  row requires exactly `sum_{r=0}^{t-1} min(N,2r+1)` local rule evaluations
  and `min(N,2t+1)` SLP point queries, hence at most
  `sum + g*min(N,2t+1)` elementary operations.

**Hardness appears when the recognizer/query has unbounded memory, not from
grammar compression alone.** Compressed membership in a fixed deterministic
linear language is reported PSPACE-complete, whereas the finite-monoid
compressed word problem is polynomial; finding the smallest grammar is
NP-hard/inapproximable; and explicit Rule-110 prediction is P-complete.
These are external results (Section 6) and are not reproved here.

**No universal advantage:** the finite-state full-map method beats explicit
streaming in transition lookups iff `g*s < N`; increasing the machine state
count can reverse the gain (`s=64` wins on an `N=1024,g=12` row, `s=128`
loses). For CA spacetime bitmaps, a dyadic 2D grammar compresses structured
zeros/Rule-90 seed/Rule-204 rows at `N=32,h=64`, but expands chaotic Rule-30
and Rule-110 rows above the explicit bitmap size. Generic causal-cone query
cost is not optimal for linear rules: Rule 90 has an exact GF(2) binomial
shortcut using `2^popcount(t)` SLP queries instead of `t^2` rule evaluations.

---

## 2. Declared representations and cost accounting

### 2.1 1D SLP

Nodes are terminal bits (`op="bit"`, value 0/1) or binary concatenations
(`op="cat"`, ordered children). Nodes are created in topological order and
hash-consed. The root denotes a finite word of length `N`.

### 2.2 2D SLP

Nodes are terminal bits or horizontal/vertical concatenations
(`hcat`/`vcat`) subject to equal-height/equal-width preconditions as in the
Round-5 2D SLP model. The root denotes an `H x W` bitmap of area `A=H*W`.
This represents a **fixed spacetime trajectory/bitmap**, not a boundary-input
transducer; it answers cell queries for that fixed bitmap only.

### 2.3 Declared bit serialization

Every bit total below is an explicit serialization convention, not an
optimality claim:

- terminal bit node: 2-bit opcode + 1 value bit = 3 bits;
- `cat`/`hcat`/`vcat` node: 2-bit opcode + two child references of
  `r=max(1,ceil_log2(node_count))` bits;
- root reference: `r` bits;
- metadata: 1D length header `ceil_log2(N+1)` bits; 2D headers
  `ceil_log2(H+1)+ceil_log2(W+1)` bits.

`program_bits = node_bits + root_ref_bits + header_bits`. Explicit baselines
are `explicit_bits=N` (1D) or `A=H*W` (2D), with header-inclusive variants
also reported. All components are in `data/results.json` so an alternative
encoding can be recomputed.

### 2.4 Query and evaluation units

- **Node inspection**: reading one grammar node record (opcode, children,
  dimensions, terminal bit). A point/cell query counts every inspected node
  including the terminal leaf.
- **DFA transition lookup**: one table lookup in `delta(q, symbol)`.
- **ROBDD width at level `v`**: number of distinct reachable nonterminal
  nodes with variable `v` in the fixed order `x_0 < x_1 < ... < x_{n-1}`.
- **Residual class**: one distinct suffix truth-table vector after a fixed
  prefix length.
- **CA rule evaluation**: one application of the local radius-one rule.
- No wall-clock timing, energy, or physical wiring cost is asserted.

---

## 3. Theorems and exact proofs

### Theorem 1 (SLP expansion bound and point-query tradeoff) — proved

Let `G` be a 1D binary-concatenation SLP with `g` nodes (including terminals)
and expansion length `N`; or a 2D `hcat`/`vcat` SLP with `g` nodes and area
`A=H*W`. Then:

1. **Size bound.** `N <= 2^{g-1}` and `A <= 2^{g-1}`.
2. **Depth bound.** The number of nodes on a longest root-to-leaf path is at
   most `g`; every point/cell query inspects at most `depth <= g` node records.
3. **Tightness.** The self-concatenation chain `node_0 = bit(b)`,
   `node_i = cat(node_{i-1}, node_{i-1})` has `g` nodes, length `N=2^{g-1}`,
   depth `g`, and **every** cell query inspects exactly `g` nodes. In 2D,
   alternating `vcat(node,node)`/`hcat(node,node)` doubles area at every node
   and has `A=2^{g-1}`, depth `g`, and every cell query visits exactly `g`.
4. **Pointer-model query lower bound.** In the online node-inspection model
   (the query algorithm receives a root id, inspects one node record per step,
   has no side table or cached expansion, and must answer for every SLP of
   the class), the chain family requires `g` inspections: every root-to-leaf
   path has `g` nodes, and two chains differing only in the terminal bit have
   identical topology/dimensions and opposite answers on every cell.

**Proof.**

For size, number nodes `0..g-1` in creation order and let `L_i` be the
expanded length/area of node `i`. A terminal has `L_i=1=2^0`. An internal
node `i` references `a,b < i`; by induction `L_i=L_a+L_b <= 2^a+2^b <=
2^{i-1}+2^{i-1}=2^i`. Hence the root at index `g-1` has `L_{g-1} <=
2^{g-1}`. Depth: child indices strictly decrease, so any path has at most
`g` nodes. The descent algorithm follows exactly one root-to-leaf path; the
count includes the leaf. For the chain, each node's only children are the
single previous node, so the unique path has all `g` nodes. In the pointer
model, to answer correctly for the two chain grammars with terminal bit 0
and 1, an algorithm must distinguish the terminal bit; it cannot know which
cell path reaches a terminal without following the child references from the
root, which requires inspecting all `g` nodes on every path. In 2D the same
induction applies with additive area under `hcat`/`vcat`; the alternating
self-duplication chain doubles area at each of the `g-1` internal nodes. ∎

**Dense-census corollary (exact work, no preprocessing).** Answering `q`
independent cell queries by descent costs at most `q*g` node inspections;
enumerating the entire expansion via a memoized DFS costs `O(g+A)` work and
outputs `A` cells. The crossing condition is `q*g < A`. On the 1D and 2D
`g=12` chains, `A=N=2048` and the exact sum of path visits over all cells is
`12*2048=24576`, whereas expansion reads each output cell once. Sparse
queries favor the grammar; dense queries favor expansion.

**Balancing connection (cited).** For 1D SLPs, balancing converts a size-`m`
SLP into size `O(m)` and derivation depth `O(log N)` (Ganardi–Jeż–Lohrey
FOCS 2019, direct abstract), and random access is `O(log N)` time with
`O(m)` space (Bille et al. SODA 2011/SICOMP 2015, Theorems 1.1–1.3 read in
the Round-5B audit). For 2D SLPs, Carfagna et al. (2024/2025) report random
access in `O(h)` with balancing adapting to `h=O(log N)`. Our unbalanced
descent bound `depth <= g` is representation-independent; balancing changes
the shape-dependent cost but cannot beat `g >= log2 N + 1` on the maximally
compressed chain.

**Exact certification (`results.examples.doubling_1d/2d`).**
All `g=1..12` rows satisfy `node_count=g`, tight `N=A=2^{g-1}`, depth `g`,
and every-cell visits equal `g`; expansions match. For example:

| `g` | `N=A` | depth/max visits | program bits 1D | program bits 2D | explicit bits |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 5 | 6 | 1 |
| 7 | 64 | 7 | 61 | 62 | 64 |
| 10 | 512 | 10 | 107 | 108 | 512 |
| 12 | 2048 | 12 | 129 | 130 | 2048 |

Under the declared serialization, program bits first beat explicit bits at
`g=7` in both 1D and 2D. Small `g` loses due to fixed overhead (`g=1`:
`5>1`, `6>1`), another explicit negative result.

**Exact certification (`results.checks.doubling_bounds`).** 12 1D rows + 12
2D rows, 24 chain checks (two terminal values for `g=1..12`), 127
opposite-answer cells checked, 0 failures.

---

### Theorem 2 (Finite-state SLP evaluation tradeoff) — proved

Let `A` be a 1D SLP with `g` nodes (hash-consed terminals), expansion `w` of
length `N`, and let `M` be a complete deterministic finite automaton/Mealy
machine with `s` states and transition table `delta`.

1. **Bottom-up transition-map evaluation.** Each node `u` has a function
   `f_u : Q -> Q`, `f_u(q) = delta*(q, expand(u))`. Computing all maps bottom
   up takes **exactly `g*s` transition-table lookups** for a hash-consed
   grammar (each distinct terminal map costs `s`; each of the `g - t` internal
   nodes costs `s`; `t` distinct terminal maps plus `g-t` internal nodes
   equals `g`). Storing all maps conservatively costs `g*s*ceil_log2(s)`
   bits. The root map answers acceptance/final state for any start state in
   one lookup.
2. **Memoized single-start evaluation.** Recursive evaluation memoized on
   `(node,state)` uses at most `g*s` distinct cache entries and exactly
   `1+2*(number of computed internal pairs) <= 1+2*g*s` recursive calls
   (each newly computed internal pair triggers two child calls; leaf pairs
   perform one transition lookup).
3. **Explicit streaming.** Reading the expanded word symbol by symbol uses
   exactly `N` transition steps and `ceil_log2(s)` state bits (plus grammar
   traversal stack if the word is not materialized).
4. **Exact time condition.** Under unit-cost transition lookups and ignoring
   grammar-generation overhead, the full-map method beats explicit streaming
   in time iff **`g*s < N`**. It is not asymptotically better when `g` is
   comparable to `N`, and can be far worse when `s` is large.

**Proof.** Induction on node creation order: terminal map is `q -> delta(q,bit)`;
for `cat(a,b)`, `f_cat(q)=f_b(f_a(q))`, computed with `s` lookups. Counting
gives `g*s`. For memoization, each distinct `(node,state)` key is evaluated
once; only internal keys invoke two recursive calls, so total calls are
bounded by `1+2*(number of keys) <= 1+2*g*s`. Explicit streaming performs one
transition per symbol. The inequality is immediate. ∎

**Exact threshold family.** For the word `(01)^{2^k}` built from the base
`cat(bit0,bit1)` plus `k` self-concatenations, `g=k+3` and `N=2^{k+1}`.
Then `g*s = s(k+3)` and the full-map method wins iff `s(k+3) < 2^{k+1}`:

- **Parity DFA** (`s=2`, accepting `{1}`): first win at `k=3`
  (`g=6,N=16`, lookups `12<16`); at `k=2`, `g=5,N=8`, lookups `10>8`.
- **Count-ones-mod-3 DFA** (`s=3`, accepting `{0}`): first win at `k=4`
  (`g=7,N=32`, lookups `21<32`); at `k=3`, `g=6,N=16`, lookups `18>16`.
- At `k=9` (`N=1024,g=12`), parity lookups are `24` (vs `1024` explicit
  steps), mod-3 lookups are `36`.

**Exact reversal witnesses (`results.examples.dfa_compressed_eval.high_state_rows`).**

| word / SLP | states `s` | `g` | `N` | full-map lookups `g*s` | explicit steps | full-map stored bits | result |
|---|---:|---:|---:|---:|---:|---:|---|
| random length 8 | 64 | 7 | 8 | 448 | 8 | 2688 | full-map loses (`448>8`) |
| random length 8 | 100 | 7 | 8 | 700 | 8 | 4900 | full-map loses (`700>8`) |
| `(01)^512` (k=9) | 64 | 12 | 1024 | 768 | 1024 | 4608 | full-map wins (`768<1024`) |
| `(01)^512` (k=9) | 128 | 12 | 1024 | 1536 | 1024 | 10752 | full-map loses (`1536>1024`) |

Thus the same compressed general representation is cheap or expensive
depending on the recognizer state bound and the grammar size relative to the
expanded length; memory `g*s*ceil_log2 s` can be orders of magnitude above
the streaming state bits. The memoized single-start strategy can avoid the
full map: on random length 8 with `s=64`, it visits 14 `(node,state)` pairs
and 7 leaf transitions; on `(01)^512` with `s=64`, 258 entries and 128 leaf
transitions. These are still bounded by `g*s`, and do not change the
explicit-streaming `N` lower bound in that model.

**Verification (`results.checks.dfa_eval_battery`).** 5 automata, 42 words
(all binary words lengths 1–4 plus alternating, all-one and LCG words of
lengths 8–64), 840 state evaluations comparing explicit runs vs full root
map vs memoized recursion: 0 failures; `total_lookups == g*s` in every row.

---

### Theorem 3 (OBDD width, residuals, and one-way streaming memory) — proved

Fix `n`, let `f_n : {0,1}^n -> {0,1}` be any Boolean function, with variables
ordered `x_0 < ... < x_{n-1}`. Let `W_v` be the ROBDD width (number of
distinct reachable nonterminal nodes) at variable level `v`, and let `r_v`
be the number of distinct residual suffix functions after prefixes of length
`v`:

`r_v = |{ (s -> f_n(p || s)) : p in {0,1}^v }|`.

Then:

1. `W_v <= r_v` for every `v` (a level-`v` nonterminal node is a distinct
   nonconstant cofactor determined by a prefix; distinct nodes yield distinct
   residual functions).
2. If `f_n` is the length-`n` acceptance function of DFA `M` with `s` states,
   then `r_v <= #reachable states after v symbols <= s`, hence
   `max_v r_v <= s` and `max_v W_v <= s`.
3. Any deterministic one-way streaming algorithm with `M` memory states
   deciding `f_n` satisfies `M >= r_v` for every `v`, hence
   `M >= max_v r_v` and memory bits `>= ceil_log2(max_v r_v)`.
4. The SLP bottom-up maps of Theorem 2 are exactly the compositional maps
   over the same transition monoid: one-way streaming stores `ceil_log2 s`
   bits per prefix, while SLP evaluation stores/combines `g` maps of size `s`.
   Thus the OBDD/streaming width is a **per-prefix** bound; it does not upper
   bound the grammar-compressed query cost by itself.

**Proof.** A prefix `p` determines left quotient/residual `u -> f_n(pu)`.
Two prefixes yielding different residuals must lead to distinct streaming
states: otherwise some continuation would force the same output on different
true values. For the BDD, fix a variable level `v`; every nonterminal node at
level `v` represents a cofactor of `f_n` after fixing `x_0..x_{v-1}` that
depends nontrivially on `x_v`. Different nodes represent different Boolean
functions and hence different residuals. For a DFA, the residual depends only
on the state reached after the prefix, so the number of residuals is at most
the number of reachable states. ∎

**Exact certificates at `n=8` (`results.examples.obdd_streaming`).**

| DFA | `s` | BDD widths by level | residual counts (prefix lengths 0..8) | max residual | max width | streaming bits lower bound |
|---|---:|---|---|---:|---:|---:|
| parity | 2 | (1,2,2,2,2,2,2,2) | (1,2,2,2,2,2,2,2,2) | 2 | 2 | 1 |
| contains `11` | 3 | (1,2,2,2,2,2,2,1) | (1,2,3,3,3,3,3,3,2) | 3 | 2 | 2 |
| count ones mod 3 | 3 | (1,2,3,3,3,3,3,2) | (1,2,3,3,3,3,3,3,2) | 3 | 3 | 2 |
| count ones mod 5 | 5 | (1,2,3,4,5,4,3,2) | (1,2,3,4,5,5,4,3,2) | 5 | 5 | 3 |

The strict `W_v < r_v` cases show equality is not universal: e.g. `contains
11` has max BDD width 2 while max residual count is 3, and mod-5 level 5 has
width 4 vs residual 5. All four rows satisfy `W_v <= r_v` and `r_v <= s`;
ROBDD truth tables and direct residual recomputation were checked for all
`n=2..6` and all assignments (4 automata, 20 cases, 496 assignment checks, 0
failures in `results.checks.obdd_residual_battery`).

**Position.** The equality of time-ordered OBDD width, one-way deterministic
communication, and streaming memory in the total open-loop deterministic
setting is the Round-5B lane-5 lower-bound hierarchy result; this lane adds
only the exact finite residual/ROBDD certificate and the connection to SLP
monoid composition, not a new general lower bound. Variable order matters
for OBDD size; we fix the time order only (knowledge-compilation succinctness
caveat: Darwiche–Marquis 2002, see Round-5 audit F3).

---

### Theorem 4 (CA point query from an SLP-compressed initial row) — proved

Let a closed ring of width `N` carry a deterministic radius-one total local
rule `f(l,c,r)` (calibration convention `f_r(l,c,h) = (r >> (4l+2c+h)) & 1`).
Let the initial row `x^0` be given by a 1D SLP of size `g` (root length `N`).
For any target cell `i` and time `t`, evaluate `x^t[i]` by memoized
causal-cone recursion over `(time, position mod N)` without expanding the
SLP. Then the exact work is:

1. **Rule evaluations**:
   `E(N,t) = sum_{r=0}^{t-1} min(N, 2r+1)`.
   When `N >= 2t+1` this is `t^2`; once the cone wraps it saturates at `N`
   per outer level.
2. **Distinct base SLP point queries**: `B(N,t) = min(N, 2t+1)`; each query
   inspects at most `g` nodes (at most `depth <= g`), so total SLP
   inspections are at most `g*B(N,t)`.
3. **Total upper bound**: `E(N,t) + g*min(N,2t+1)`, independent of implicit
   table enlargement beyond `N`, and independent of explicit row expansion.
   Expanded row simulation for comparison performs `N*t` rule evaluations
   plus `N` input bits / expansion work.
4. **Non-optimality caveat (proved):** for Rule 90,
   `x^t[i] = XOR_{a subset of bits(t)} x^0[(i + 2a - t) mod N]` over GF(2)
   (binomial expansion mod 2), using exactly `2^popcount(t)` SLP queries and
   `2^popcount(t)-1` XOR operations, which can beat the generic cone. Thus
   the cone formula is an exact upper bound for the generic recursion, not a
   lower bound over all query algorithms.

**Proof.** Backward dependency: computing `x^t[i]` requires the three cells
`i-1,i,i+1` at time `t-1`, those require the five cells `i-2..i+2` at time
`t-2`, and generally time `s` cells in `[i-(t-s), i+(t-s)] mod N`, whose
distinct count is `min(N, 2(t-s)+1)`. Memoization evaluates each cell at most
once. Renaming `r=t-s` gives `r=0..t-1` and the sum. At `s=0`, the interval
`[i-t,i+t] mod N` has `min(N,2t+1)` distinct cells, each a separate SLP point
query of at most `g` inspections. Rule 90: one step is multiplication by
`(L+R)` in `GF(2)` on cyclic row indices; for bit decomposition
`t=sum 2^j`, `(L+R)^t = product_{j:bit j set}(L^{2^j}+R^{2^j})`, giving
terms indexed by submasks `a` of the set bits of `t` with offsets `2a-t`. ∎

**Exact certificates (`results.examples.ca_cone`).** Periodic SLP row
`(01)^16` on `N=32` has `g=7` nodes, depth 6, and program bits 55 vs
explicit 32 bits (small-size overhead). For rules `30, 90, 110, 150` and
target 17, `t=1..8` all match explicit simulation; the tables report
`rule_evals = t^2`, `base_queries = 2t+1`, and `slp_visits` exactly. The
full battery additionally checks every target for rows `N=8,16` through
`t=6` (576 cone cases, 0 failures). Examples at target 17:

| `t` | rule evals | base queries | SLP visits | cone total work | full explicit simulation rule evals |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 3 | 18 | 19 | 32 |
| 4 | 16 | 9 | 54 | 70 | 128 |
| 8 | 64 | 17 | 102 | 166 | 256 |

At `t=8`, the compressed-input cone does 166 elementary operations vs 256
rule evaluations for full explicit simulation (ignoring expansion), while
crossing over as `t` approaches `N`.

**Wraparound saturation (`results.examples.ca_cone.wrap_rows`).** On `N=8`
at `t=4,5,6`, rule evaluations are exactly `16,24,32` and base queries
saturate at `8`, matching `E(8,t)` and `B(8,t)`; all bits match explicit
simulation.

**Grammar-shape dependence (`grammar_shape_comparison`).** The same 16-bit
LCG initial row compressed two ways:

| grammar | nodes | depth | program bits | max cell visits | cone visits at `t=4` | cone total work |
|---|---:|---:|---:|---:|---:|---:|
| balanced dyadic | 13 | 5 | 125 | 5 | 45 | 61 |
| left-fold | 17 | 16 | 196 | 16 | 81 | 97 |

Both match explicit CA simulation. Thus query cost tracks root-to-leaf depth
(and therefore grammar shape), not just node count; balancing matters.

**Rule-90 shortcut (`results.examples.ca_cone.rule90_shortcut_rows`).**

| `t` | terms `2^popcount(t)` | shortcut SLP visits | shortcut total work | generic cone rule evals | generic cone total work |
|---:|---:|---:|---:|---:|---:|
| 7 | 8 | 48 | 55 | 49 | 139 |
| 8 | 2 | 12 | 13 | 64 | 166 |

All 8 rows match generic cone and explicit simulation; 448 shortcut cases
across `N=8,16,32`, `t=1..8`, all targets had 0 failures. The shortcut refutes
any claim that the generic cone cost is optimal over all algorithms; this
mirrors the Round-5 lane-5 Rule-90 caveat while adding SLP-input accounting.

**Verification total (`results.checks.ca_cone_battery`).** 576 cone cases and
448 shortcut cases, 0 failures.

---

## 4. Workload-dependent 2D grammar compression of CA spacetime

`results.examples.ca_spacetime` builds a dyadic hash-consed 2D SLP for rows
`x^1..x^{64}` of closed rings `N=32` (area 2048 cells) and verifies every
expansion cell against direct simulation.

| configuration | rule | 2D SLP nodes | program bits | explicit bits | ratio program/explicit | depth | max cell visits |
|---|---:|---:|---:|---:|---:|---:|---:|
| all zero | 0 | 12 | 130 | 2048 | 0.0635 | 12 | 12 |
| single seed | 90 | 47 | 655 | 2048 | 0.3198 | 12 | 12 |
| LCG row identity | 204 | 36 | 501 | 2048 | 0.2446 | 12 | 12 |
| LCG row | 90 | 122 | 1946 | 2048 | 0.9502 | 12 | 12 |
| LCG row | 110 | 242 | 4347 | 2048 | 2.1226 | 12 | 12 |
| LCG row | 30 | 309 | 6168 | 2048 | 3.0117 | 12 | 12 |

All expansions match simulation and all cells inspect exactly 12 nodes at
`g=12` depth. Positive compression is exact for structured trajectories
(≈3×–16× bit reduction; ≈43× node reduction for Rule 90 single seed); chaotic
Rules 30 and 110 are **not** compressed by this heuristic grammar and expand
to 2–3× explicit size. This is a finite, compressor-specific certificate (not
an optimality or asymptotic claim); it matches the Round-5/5B warning that
grammar compression is workload-sensitive (HashLife-style), and the dyadic
compressor is only an upper bound on the optimal 2D SLP size.

An open-boundary demo (`rule30, width 33, horizon 8`) yields 49 nodes, 680
program bits vs 264 explicit cells (expansion 264, max visits 10); expansion
matches simulation. Again small shapes can lose under bit accounting.

---

## 5. Cheap-versus-hard query-class boundary (local proofs plus cited facts)

`examples.query_class_boundaries()` records 8 classes with explicit status
and hypothesis strings; the table below is the synthesis. **Only rows marked
"proved here" are local proofs; others are citations from source audits, not
independently reproduced in this lane.**

| query class | representation/query | bound | status/source |
|---|---|---|---|
| 1D SLP point query | binary SLP size `g`, length `N` | `<= depth <= g` inspections; `O(log N)` after `O(g)` balancing; tight `g` on doubling chain | **proved here** (T1) + cited Bille et al. 2015 Thms 1.1–1.3; Ganardi–Jeż–Lohrey FOCS 2019 |
| 2D SLP cell query | `hcat/vcat` SLP size `g`, area `A` | `A<=2^{g-1}` tight; `<= depth <= g` inspections; 2D random access `O(h)`, balanced `h=O(log A)` | **proved here** (T1) + cited Carfagna et al. 2024/2025 Prop. 3, p.6; 2D size decision NP-complete Prop. 4 |
| finite-state evaluation on SLP word | SLP size `g`, total DFA/Mealy `s` states | exactly `g*s` lookups / at most `g*s` memo pairs / `g*s log s` stored bits; explicit `N` steps / `log s` bits | **proved here** (T2); finite-monoid compressed word problem polynomial cited (Lohrey survey, reported) |
| membership in fixed deterministic linear language | SLP word, unbounded-state recognizer | **PSPACE-complete** | cited: Lohrey 2006 SIAM J. Comput. 35(5):1210–1240 Cor. 6.7 (reported in Round-5 audit R5-S23; primary full text not re-read in this lane); conditional no poly algorithm unless P=PSPACE |
| time-ordered OBDD width / one-way streaming | length-`n` acceptance function of DFA `s` states | `W_v <= r_v <= s`; any deterministic one-way stream uses `>= max_v r_v` states, `ceil_log2(max)` bits | **proved here** (T3) + matches Round-5B lane-5 hierarchy; exact n=8 certificates |
| CA cell query from SLP row | ring `N`, radius-one rule, SLP `g`, time `t` | `E(N,t)=sum_{r<t} min(N,2r+1)` rule evals + `min(N,2t+1)` SLP queries (`<=g` each); explicit `N*t` rule evals | **proved here** (T4); Rule-90 `2^popcount(t)` shortcut caveat proved |
| smallest grammar / 2D SLP size | optimal grammar optimization | 1D no poly approx `<8569/8568` unless `P=NP`; 2D SLP size `<=k` NP-complete | cited: Charikar et al. 2005 Thm 1 (read in R5/R5B audit); Carfagna et al. 2024/2025 Prop. 4 |
| CA prediction from explicit configuration | explicit row, `t` unary, Rule 110 | P-complete (in P; no NC unless P=NC) | cited: Neary–Woods (reported in Round-5 audit R5-S34; not re-read here) |

**Hardness interpretation.** The hard/boundary rows do not contradict the
cheap rows:

- finite-state queries are cheap because a finite monoid has small state
  space `s` and composition is associative; the cost `g*s` is polynomial in
  grammar size and machine size;
- PSPACE-hardness for a fixed deterministic linear language comes from the
  unbounded stack/language recognition, not from SLP traversal itself
  (Lohrey Cor. 6.7 reported); the hardness is conditional in the standard
  `P != PSPACE` sense;
- explicit Rule-110 prediction is P-complete already with explicit input and
  `t` unary; our cone query is polynomial in `g,t` but worst-case `g=Theta(N)`
  makes it polynomial in `N,t`, so no contradiction and no compressed-input
  PSPACE-hardness claim is made;
- smallest-grammar optimization is a different problem from query cost:
  a provided grammar's query cost is measured here; finding an optimal
  grammar is NP-hard/inapproximable (cited).

---

## 6. External prior art and citations (not reproved here)

The following are from `sources/round5_findings.md`,
`sources/round5_sources.md`, `sources/round5b_findings.md` and
`sources/round5b_sources.md`; this lane did not re-fetch or reprove them.
They are included only to locate the boundary and are explicitly flagged as
cited in the boundary table.

- **SLP random access / balancing.** Bille et al. SODA 2011 / SICOMP 2015
  (R5B-S4, primary PDF read in R5B audit): substring decompression in
  `O(m+log N)` after `O(n alpha_k(n))` pointer-machine or `O(n)` RAM
  preprocessing/space; navigation operations `O(log N)`. Ganardi–Jeż–Lohrey
  FOCS 2019 (R5-S24, abstract read): linear-time transformation to `O(m)`
  size and derivation depth `O(log N)`; top DAGs and forest SLPs analogously.
- **2D SLP.** Carfagna et al. SPIRE 2024/TCS 2025 (R5B-S5, primary postprint
  read): 2D SLP `g=Omega(log(mn))` (Prop. 3), 2D SLP size `<=k` NP-complete
  (Prop. 4), random access in `O(h)` and balancing adapts to `h=O(log N)`
  (p.6). Measures in 2D are incomparable (Props. 8–9); our `A<=2^{g-1}` is a
  tight upper bound on the expansion of a given grammar, not a lower bound
  on optimal grammar size.
- **Compressed membership hardness.** Lohrey 2006 SIAM J. Comput.
  35(5):1210–1240 (R5-S23, reported from abstract/snippet): Cor. 6.7 reports
  a fixed deterministic linear language with PSPACE-complete compressed
  membership. Lohrey 2012 survey (R5-S22, search-level): compressed word
  problem for finite monoids polynomial-time; other monoids harder. The
  finite-monoid positive result matches Theorem 2.
- **Smallest grammar / 2D hardness.** Charikar et al. 2005 IEEE Trans. IT
  (R5-S25, primary PDF read): Theorem 1 no polynomial approximation ratio
  `<8569/8568` unless `P=NP`; upper bounds `O(log^3 n)` etc. Carfagna et al.
  Prop. 4 (R5B-S5). These do not imply query hardness for a supplied grammar.
- **CA prediction P-completeness.** Neary–Woods, "P-completeness of cellular
  automaton Rule 110" (R5-S34, reported abstract/search): Rule 110 prediction
  is P-complete with `t` unary; in P by direct simulation. This is the
  explicit-input baseline, not a compressed-input theorem.
- **OBDD/streaming/one-way equality.** Round-5B lane-5 (report_round5.md
  Sec. 5) established equality of contextual quotient bits, arbitrary
  replacement, one-way deterministic communication, reduced time-ordered OBDD
  width, and streaming memory in the total open-loop deterministic setting;
  knowledge compilation's succinctness-vs-query tradeoff is Darwiche–Marquis
  JAIR 2002 (R5-S02). Our Theorem 3 is an exact finite residual/BDD
  certificate and SLP-composition bridge; it claims no new general lower
  bound.

**What is narrow/new here (search-based, not priority proof).** The named
exact tradeoff formulas (`N,A<=2^{g-1}`, depth/g visits, `g*s` monoid
lookups vs `N`, `W_v<=r_v<=s` finite certificate, `E(N,t)`/`B(N,t)` cone
with SLP-input accounting, Rule-90 `2^popcount(t)` shortcut, and the exact
finite tables) are instantiated in this repository's CA/transducer model and
accounting. The general ingredients are classical SLP/monoid/streaming
theory; no new hardness reduction or general query lower bound is claimed.

---

## 7. Negative results and scope limitations

1. **Compression is not universal or monotone.** 1D program bits lose at
   `g<=6` under the declared encoding; 2D dyadic CA spacetime grammars expand
   Rule 30/110 random rows above explicit size; Rule 204/zero/structured
   Rule 90 seed compress. The compressor is heuristic, not optimal.
2. **Node count alone does not determine query cost.** For the same 16-bit
   row, balanced dyadic `g=13`, depth 5, cone total 61 vs left-fold `g=17`,
   depth 16, cone total 97. The proved bound is in terms of `depth`, with
   `depth<=g` only a worst-case bound; balancing is essential for the
   `O(log N)` random-access bound (cited).
3. **No lower bound over all query algorithms.** The `Omega(g)` lower bound
   is only in the online pointer-inspection model with no side table/cached
   expansion. Precomputation, balanced grammars, and algebraic shortcuts
   (Rule 90) beat the naive traversal. The generic cone is an upper bound,
   not an optimality theorem.
4. **Finite-state evaluation is a time-space tradeoff, not free speedup.**
   Full transition maps cost `g*s` lookups and `g*s*log s` bits; when `s` is
   large relative to `N/g`, explicit streaming wins in both time and memory.
   Memoized single-start evaluation can beat the full map on time/space for
   specific words but still has worst-case `g*s` pairs.
5. **No equality between BDD width and residual count.** We prove
   `W_v<=r_v<=s`; strict inequality occurs in exact examples. Do not quote
   `width=s` as a theorem without extra hypotheses.
6. **External hardness claims are not independent local proofs.** PSPACE-hard
   compressed membership (Lohrey Cor. 6.7) and Rule 110 P-completeness
   (Neary–Woods) are source-reported; no claim about PSPACE/EXPTIME hardness
   of SLP-compressed CA input is made.
7. **No asymptotic extrapolation from finite sizes.** All CA/grammar numbers
   are exact at the stated finite shapes/parameters; no exponent or scaling
   law is inferred.

---

## 8. Open risks and next steps

- Verify Lohrey 2006 Cor. 6.7 against the full primary text (currently a
  reported result in the Round-5 audit) and check whether the fixed language
  is deterministic linear (not deterministic context-free) exactly as
  stated; if it is a different language class, restate the boundary row.
- Verify the exact 2D-SLP balancing/random-access statement attributed to
  Carfagna et al. p.6 and its adaptation from Ganardi et al.; our 2D `O(h)`
  citation is from the R5B audit, not reproved here.
- Add a bounded exhaustive enumeration of all small 1D/2D SLP DAGs (not just
  the chain family) to check the `2^{g-1}` bound uniformly; the analytical
  induction proof already covers all grammars, but a bounded enumeration
  would strengthen the certificate.
- Explore intermediate SLP-memoization/caching strategies for an exact
  Pareto frontier between `N` streaming steps/`log s` bits and `g*s` map
  entries; this lane only reports three concrete strategies and their
  crossing condition.
- Test nonlinear/spatial P-complete CA families and compressed initial
  configurations only within bounded sizes; do not claim hardness from SLP
  input without a reduction.
