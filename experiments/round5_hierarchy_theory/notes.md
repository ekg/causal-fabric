# Lane 5 — Hierarchical / grammar-compressed transducers (Round 5)

Status labels: `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything computed here is exact integer/boolean
arithmetic; no floating point, numerical SVD or statistical inference is used.
All numbers quoted below are reproduced by
`python3 -m experiments.round5_hierarchy_theory.run_all`, which writes
`experiments/round5_hierarchy_theory/data/results.json` (49 KB, deterministic).

This lane formalises a DAG/straight-line-program representation of finite
deterministic transducers and spacetime regions, defines program size,
exposed interface/residual parameters, expansion size, composition, and
evaluation/query/update operations without full expansion, proves elementary
bounds and closure, and records exact small cases where compression wins and
where interface/query costs erase the gain.

---

## 1. Objects, grammar, semantics

### 1.1 Alphabets and atoms

A finite alphabet is either a **bit-vector alphabet** `B_w = {0,1}^w` with
tuple symbols, or a finite symbol set.  Products of bit-vector alphabets
concatenate; other products use symbol pairs.  A **transducer atom**
`R = (S, X, Y, delta, lambda, s0)` is a finite total deterministic Mealy
machine: `delta : S x X -> S`, `lambda : S x X -> Y`.  A stateless atom has
`|S| = 1` and is a combinational map `X -> Y`.  All atoms in our fixtures are
small tables (≤ 8 input symbols, ≤ 2 states).

### 1.2 Typed transducer-expression DAG

A **program** `P = (nodes, root)` is a finite acyclic straight-line grammar.
A node may reference only earlier nodes (building order), and the root is a
node index.  Node constructors:

| node | typing | semantics | raw states | state bits |
|---|---|---|---|---|
| `Atom(R)` | `X -> Y` | table atom | `|S|` | `ceil_log2 |S|` |
| `Series(A,B)` | `X_A -> Y_B`, `Y_A = X_B` | synchronous cascade: `y_t = B(A(x_t))`; state pair | `raw(A)*raw(B)` | sum |
| `Parallel(A,B)` | shared `X`, `Y_A x Y_B` | product on same input symbol; outputs paired/concatenated | `raw(A)*raw(B)` | sum |
| `Rewire(A, n_in, src)` | `B_{n_in} -> Y_A`, `X_A = B_a` | coordinate/constant input map `src` (duplicate/drop/permute/const 0,1) | `raw(A)` | same |
| `RewireTable(A, table)` | `X_new -> Y_A` | arbitrary explicit input map table | `raw(A)` | same |
| `Feedback(A, ext_in, ext_out, delay, d0)` | `B_{ext_in} -> B_{ext_out}`, `X_A=B_{ext_in+delay}`, `Y_A=B_{ext_out+delay}`, `delay>=1` | one-step delayed feedback with initial register `d0` exposed | `raw(A)*2^delay` | `state_bits(A)+delay` |
| `Repeat(A,k)` | `X_A -> Y_A` | `k`-fold series power of an endomorphic block; for stateful `A` this is a `k`-copy cascade, for stateless `A` function iteration | `raw(A)^k` | `k*state_bits(A)` |

`Rewire` implements fanout, projection, permutation and constant boundary
wiring through **coordinate slots**: slot values `0..n_in-1` select a
coordinate; `-1/-2` select constants 0/1.  `RewireTable` is included as the
honest alternative when the interface is specified by an explicit map table
rather than by coordinate structure.  `Feedback` uses a strictly causal
one-step delay: `d0` is a declared exposed residual parameter and
`delay >= 1`; there is no algebraic zero-delay loop, so every node is total
by construction (consistent with Round-4 lane 6 well-definedness findings).

Shared node references are **program-level sharing only**.  Each occurrence
of a shared node in the unfolded expression tree has its own runtime state
component; sharing does not merge states and does not eliminate the need to
update each occurrence.

### 1.3 Program size, interface parameters, expansion size

Declared encodings (exact in `core.py`; fixed constants cannot change the
exponential comparisons):

- `ceil_log2(n) = 0` for `n <= 1`.
- alphabet descriptor: bit-vector `B_w` costs `1 + ceil_log2(w+1)` bits; a
  finite symbol alphabet of size `n` costs `1 + ceil_log2(n+1)` bits.
- atom table: for each of `|S|*|X|` state/input entries, store the next-state
  index (`ceil_log2 |S|` bits) and output symbol (`ceil_log2 |Y|` bits), plus
  the initial state index and the atom's own input/output alphabet
  descriptors.
- DAG node: 3-bit tag; each child reference costs `ceil_log2(m)` bits for a
  program with `m` reachable nodes.  Payloads: `Rewire` costs
  `ceil_log2(n_in+1)` width bits plus `arity * ceil_log2(n_in+2)` slot bits;
  `RewireTable` costs `1 + ceil_log2(|X_new|+1) + |X_new|*ceil_log2(|X_child|)`;
  `Feedback` costs three width fields plus `delay` initial-register bits;
  `Repeat` costs `ceil_log2(k+1)` count bits.
- the root interface descriptor is charged once in `program_bits` and once in
  `flat_table_bits`, so it cancels in direct comparisons.

Definitions:

- **DAG/program size** `program_nodes(P)` = number of reachable nodes;
  `program_bits(P)` = root interface descriptor + node bits.  Both are
  reported; node counts are convention-free.
- **Unfolded/tree expansion**: replace each node reference recursively by a
  copy of its definition.  `unfolded_tree_nodes(P)` counts constructor
  occurrences; `unfolded_atom_leaves(P)` counts atom occurrences.  For a
  `Repeat(A,k)` node the unfolded tree has one repeat node and `k` child
  occurrences, so its tree size is `1 + k*tree(A)`; any explicit `Series` DAG
  doubling reproduces the usual `2^{m+1}-1` tree for `m` series nodes.
- **Explicit flat expansion** `expand_program(P)`: the concrete Mealy machine
  with the raw product state space, each atom occurrence wrapped as a
  distinct state component.  `raw_states` is the product formula in the
  table above.  `reachable_states` is the BFS reachable subset from the
  initial state; `minimal_states` is the exact Myhill-Nerode Mealy quotient;
  `flat_table_bits` is the atom table encoding of the expanded machine (or of
  its minimal quotient, using `minimal_states` labels).  For stateless maps
  the flat table has `|X|` entries of `log|Y|` output bits.
- **Exposed interface / residual parameters**: the root input/output
  alphabets (and their widths), the initial state index of each atom, and
  every `Feedback` register initial value `d0`.  `d0` is a genuine residual
  boundary parameter: changing it changes initial behavior without changing
  program bits.  In addition, `minimal_states(P)` counts Myhill-Nerode
  residuals of the realized transducer; a DAG can be exponentially smaller
  than its residual table.
- **Operations without full expansion**:
  - `initial_state` / `hier_step` / `eval_word_hier`: recursive structured
    state evaluation; exact counters `node_visits`, `atom_evals`.
  - `eval_stateless_dag_query` / `eval_word_dag_cse`: for stateless
    (combinational) programs only, memoised on `(node_id, input_symbol)` to
    exploit safe common-subexpression sharing within one query.
  - `hier_residual(word)`: state after a word, without expansion.
  - `patch_atom(idx, new_machine)`: one-node DAG update; all uses see it.
    Program bits change only by the atom payload difference; cached flat
    tables must be rebuilt or invalidated (charged separately in notes).
  - `program_use_counts`: unfolded occurrence multiplicity of each node.
  - CA-specific `ca_power_program` plus `ca_query_cell(rule,w,t,cell,row)`:
    causal-cone evaluation of one output cell without expanding the grid.

### 1.4 What is shared vs per instance

A program encodes a **template**: node definitions, root interface, and
exposed parameter values (`d0`, atom initial states).  For a batch of `n`
instances sharing one template but using `r` distinct exposed parameter
values, the declared total is

    template_bits + r * param_bits + n * ceil_log2(max(r,2))   (reference bits)

when parameter values are stored once per distinct value and referenced per
instance; independent per-instance flat tables cost `n * flat_instance_bits`.
Runtime state is paid per instance (`state_bits` per instance) and query work
is paid per query.  This is the same two-part accounting as
`M_program + n*M_state`; see `report_round4.md` §9 and Rissanen/Grünwald
(R4-S33) for MDL context.  No bits are silently shared between state and
program.

---

## 2. Theorems and proofs

Throughout, `m = program_nodes(P)`, `T = unfolded_tree_nodes(P)`, and `K` is
the maximum `Repeat` count (binary constructors have branching 2).

### Theorem 1 (composition closure and determinism)

If the children of a node satisfy the typing side conditions, the node
denotes a finite total deterministic Mealy machine with the interfaces and
raw-state counts of §1.2.  In particular:

1. `Series` is total deterministic: `A` emits an output in `X_B`, so `B`'
   transition is always defined; state is `S_A x S_B`.
2. `Parallel` is total deterministic on the shared input alphabet; state is
   `S_A x S_B`; output pairing is total.
3. `Rewire`/`RewireTable` change only the input alphabet; total deterministic.
4. `Feedback` with `delay >= 1` is total deterministic with no fixed-point
   side condition: `d` comes from the previous state, so one step is a
   table lookup in `A`; state is `S_A x B_delay`.
5. `Repeat` is the `k`-fold `Series` of `A` with itself (stateless case:
   `k`-fold function composition), total deterministic with state `S_A^k`.
6. Any finite DAG of these nodes therefore denotes one finite Mealy machine;
   the class is closed under all constructors, and exact full-interface
   behavior is preserved by expansion.

*Proof.* Direct induction on topological node order; each case is a finite
total map on a finite product set.  Verified computationally by
`checks.closure_battery` (7/7 cases, 0 errors), `checks.feedback_total_check`
(16 state/input pairs and wrapper totality, 0 failures), and the 1,525-term
enumeration in §5 (0 failures).  `Feedback` semantics intentionally excludes
zero-delay algebraic loops; Round-4 lane 6 shows those require an explicit
unique-solution hypothesis.

### Theorem 2 (unfolding size bound)

Let `t_i` be the unfolded tree size of the subprogram rooted at DAG node
`i`, for nodes in topological order.  Then `t_1 = 1` and, for `i >= 2`,

    t_i <= 1 + K * t_{i-1}    (unary nodes: 1+t; binary: 1+2t; repeat: 1+k*t)

hence

    T = t_m <= (K^m - 1) / (K - 1)   for K >= 2,
    and T <= 2^m - 1 when K = 2 (pure binary SLP).

Also `m <= T`, and `unfolded_atom_leaves <= T`.  The binary bound is tight:
the parity doubling DAG with `m` series nodes (`dag_nodes = m+1`) unfolds to
exactly `2^{m+1}-1` tree nodes (`slp_doubling_family`: m=6 gives 7 DAG nodes,
64 atom leaves, 127 tree nodes).

*Proof.* Induction: each constructor adds one node and at most `K` copies of
a strictly earlier subprogram.  Solving `t_i = 1 + K t_{i-1}` gives the bound.
The doubling DAG attains equality.  This is the same recurrence as a string
SLP's expansion-length bound; no string content is used.

### Theorem 3 (state / residual bound; sharing does not share state)

For every program, `minimal_states(P) <= reachable_states(P) <= raw_states(P)`,
and `raw_states(P)` is the product of atom state counts and feedback delay
factors over **unfolded occurrences**:

    raw_states(P) = prod_{atom occurrences v} |S_v| * prod_{feedback occurrences f} 2^{delay_f}.

Broadcast state bits are additive over occurrences:
`state_bits(P) = sum_v ceil_log2|S_v| + sum_f delay_f`, and
`2^{state_bits(P)} >= raw_states(P)`.  If a stateful DAG node is referenced
`c` times, its runtime state is a product of `c` copies, not one shared copy;
consequently program sharing can compress `program_bits` without reducing
runtime state bits or the number of atom evaluations per step.

*Proof.* `raw_states` follows by induction from the constructor formulas in
§1.2.  Reachable ⊆ raw, and Myhill-Nerode quotient size ≤ reachable.  Every
unfolded occurrence contributes an independent state component because
`Series`/`Parallel`/`Repeat` take Cartesian products and `expand_program`
tags components by occurrence position; two occurrences of the same DAG node
never share a state tuple.  The parity cascade (`B^k`) is the sharp example:
`m = O(log k)` DAG nodes/bits, raw = reachable = minimal = `2^k`, state bits
= `k`, unfolded atom occurrences = `k` (Theorem 4).

### Theorem 4 (exact parity-cascade separation)

Let `B` be the 2-state atom `y = s XOR x`, `s' = y` over `B_1`.  The `k`-fold
series cascade `B^k` (a) has all `2^k` raw states reachable, (b) distinguishes
all states by future outputs, hence has exactly `2^k` minimal states, and
(c) has a DAG description with `O(log k)` nodes/bits (`Repeat` form: 1 atom +
1 repeat node with `ceil_log2(k+1)` count bits; pure SLP doubling for
`k=2^m`: 1 atom + `m` series nodes) while its explicit flat table has `2^k`
states and `2^{k+1}` transition/output entries with
`2^{k+1}(k+1)` table bits plus metadata.

*Proof of (a),(b).* Enumerate states as `a in GF(2)^k` from first to last
copy.  One step with input `x` is
`a_i' = (a_1 XOR ... XOR a_i) XOR x`, i.e. `a' = A a + b x` over GF(2)
where `A_{ij} = 1` for `j <= i`, `b` is the all-ones column, and the output
is `w a + x` with `w` the all-ones row.  Write `A = I + N` with `N` the
strictly lower-triangular all-ones matrix (a single nilpotent Jordan block).
The reachable subspace from 0 is spanned by `{N^r b : r >= 0}`; its
coordinates satisfy `(N^r b)_i = binom(i-1, r) mod 2`, giving a triangular
matrix with diagonal 1, hence rank `k`.  The observability rows satisfy
`(w N^r)_j = binom(k-j, r) mod 2`, again triangular with diagonal 1, hence
rank `k`.  Thus every one of the `2^k` states is reachable and no two states
have identical future output behavior; the minimal Mealy machine has `2^k`
states.  Exact GF(2) ranks were checked for `k=1..16`
(`parity_linear_rank.full_rank_for_all_k = true`) and exact minimization
for `k=1..8` gives 2,4,8,16,32,64,128,256 states.  The DAG size is immediate
from the `Repeat` count and doubling construction.  ∎

Exact E1 table (all trace checks agree; 0 errors):

| k | repeat bits | SLP nodes/bits | flat table bits | flat entries | states | unfolded tree (repeat) | atom evals/symbol |
|---|---|---|---|---|---|---|---|
| 1 | 22 | 1 / 22 | 15 | 4 | 2 | 1 | 1 |
| 2 | 28 | 2 / 27 | 33 | 8 | 4 | 3 | 2 |
| 3 | 28 | 3 / 36 | 75 | 16 | 8 | 4 | 3 |
| 4 | 29 | 3 / 36 | 173 | 32 | 16 | 5 | 4 |
| 6 | 29 | 4 / 43 | 913 | 128 | 64 | 7 | 6 |
| 8 | 30 | 4 / 43 | 4629 | 512 | 256 | 9 | 8 |

At `k=1` the DAG program is larger than the flat table (22 > 15) because of
node-format overhead; from `k=2` onward the table is larger, and the ratio
grows exponentially (`4629/30 = 154.3x` at k=8; table bits
`(k+1)2^{k+1}+O(1)` vs repeat bits `O(log k)`).  Runtime state bits are `k`
in both representations, but generic hierarchical evaluation performs `k`
atom evaluations and `1+k` node visits per input symbol versus one flat-table
lookup.  Thus the program compresses the transition description, not the
runtime state, and per-step evaluation pays for the unfolding.

### Theorem 5 (stateless parity DAG vs truth table; query costs)

For `n`-bit parity built from the shared identity atom and shared `xor2`
atom using balanced rewiring, the DAG has `O(log n)` nodes (at most two
widths per recursion level; one parity subcircuit per width plus two rewires,
one parallel and one series node per width present) and, under our
coordinate-slot `Rewire` encoding, `O(n log n)` program bits because a
rewire of arity `a` costs `a * ceil_log2(n_in+2)` slot bits; the flat truth
table has `2^n` entries (one output bit each, `2^n + O(n)` bits).  Thus the
program is polynomial in `n` while the table is exponential; the observed
first crossover is at n=8.  A single query
with stateless `(node,input)` CSE is evaluated in `O(n)` unique node/input
evals in the worst case; without CSE the generic unfolded tree has `6n-5`
node visits (exact in our construction), and the flat table costs one lookup
after its `2^n`-entry table exists.

Exact E2 rows:

| n | program nodes | program bits | flat table bits | unfolded tree nodes | CSE unique evals (exact min/max) | flat lookup |
|---|---|---|---|---|---|---|
| 1 | 1 | 14 | 7 | 1 | 1 / 1 | 1 |
| 2 | 6 | 66 | 10 | 7 | 6 / 7 | 1 |
| 4 | 10 | 127 | 23 | 19 | 10 / 17 | 1 |
| 6 | 14 | 182 | 71 | 31 | 14 / 26 | 1 |
| 7 | 18 | 270 | 135 | 37 | 18 / 30 | 1 |
| 8 | 14 | 204 | 264 | 43 | 14 / 34 | 1 |
| 10 | 18 | 288 | 1032 | 55 | 18 / 42 | 1 |
| 12 | 18 | 299 | 4104 | 67 | 25 / 50 (256-input sample) | 1 |
| 16 | 18 | 355 | 65545 | 91 | 30 / 50 (256-input sample) | 1 |

(Full all-input CSE censuses n≤10; n=12 and n=16 are deterministic 256-input
samples, labelled as such in `results.json`, not all-input censuses.)
Program bits win from `n=8` (204 < 264) and lose for small `n≤7` due to node
format overhead; at `n=16`, 355 vs 65,545 bits (184.6x).  Evaluating all
2^n inputs with per-query CSE costs `sum_x cse_evals(x)` node evaluations:
7,207 at n=8 and 36,874 at n=10 (exact censuses) — each is much larger than
the `2^n`-entry flat table bits/entries (256 and 1024 output bits), so
complete tabulation erases the compression advantage.  A single sparse query, conversely, costs ~n forward
evals without materialising `2^n` rows.  This is a genuine time/materialisation
tradeoff, not free compression.

### Theorem 6 (spacetime CA rectangle: layer and time bounds)

Fix a local elementary CA rule `r` and periodic ring width `w`.  The one-step
layer node built from one shared local-rule atom, `w` coordinate `Rewire`
nodes (left, center, right slots, wrapping modulo `w`) and `w-1`
shared-input `Parallel` nodes has:

- DAG nodes `2w` (`1` atom + `w` rewires + `w-1` parallels);
- unfolded tree nodes `3w-1`, unfolded atom leaves `w`, and raw/output map
  is `B_w -> B_w` stateless (1 state);
- flat one-step table: `2^w` entries × `w` output bits (`w*2^w` bits plus
  descriptors);
- program bits `O(w log w)` (exact: `w=5` 164, `w=6` 194, `w=7` 245,
  `w=8` 288, `w=9` 347, `w=10` 384) versus flat bits (169, 393, 905, 2059,
  4619, 10251).  Local coordinate compression first beats the flat table at
  `w=5`; for `w=3,4` the program is larger (92 vs 31, 124 vs 73).

A `t`-step rectangle is the `t`-fold series power of the layer.  `Repeat`
uses `2w+1` DAG nodes and `O(w log w + log t)` bits; pure SLP doubling uses
`2w + ceil(log2 t)` (plus popcount) nodes.  The explicit unrolled circuit has
`t*w` local gate occurrences (and `t*(3w-1)+1` unfolded tree nodes for the
repeat form); the flat t-step table still has only `2^w` entries / `w*2^w`
bits because interface width is unchanged.  Exact rows (`rule 30`):

- `w=5`: layer/flat bits 164/169; t=2 repeat bits 173 > 169 (storage
  reversal due to repeat node overhead), t=4 174, t=8 175, t=16 176; SLP bits
  175, 186, 197, 208.  Unrolled gate counts t*w = 10,20,40,80 while DAG
  repeat nodes are 11 and unfolded trees 29,57,113,225.
- `w=6`: flat 393; repeat bits 194,203,204,205,206 for t=1,2,4,8,16 (still
  below flat), SLP 194,205,216,227,238; unrolled gate counts 6..96; unfolded
  repeat trees 17..273.
- `w=8`: flat 2059; repeat bits 288..323 for t=1..16; unrolled 8..128 gates;
  unfolded trees 23..369.

All sampled time rows agree with explicit row simulation (0 errors).

### Theorem 7 (causal-cone query cost and where it is erased)

For a one-cell target at time `t` on a ring of width `w`, the backward causal
cone computes exactly

    C(w,t) = sum_{r=0}^{t-1} min(w, 2r+1)

distinct local gate evaluations (`= t^2` when `2t-1 < w`), while a full-row
layer simulation costs `t*w` gate evaluations and a precomputed flat t-step
table costs one lookup returning the whole row of `w` bits.  The cone
algorithm agrees with full simulation on all checked rows: 992 checks in
`ca_examples` (w=3,4,5; t=1..4 all inputs/cells) and 744 checks in
`checks.ca_cone_bounded_checks` (w=3,4,5; t=1..3), 0 failures.

Building the one-step flat table from the program costs `w*2^w` gate
evaluations; composing it to a t-step table costs `(t-1)*2^w` table lookups.
For `q` single-cell queries or `q` full-row queries, compare
`q*C(w,t)` (or `q*t*w`) against `table_build + q`.  Exact break-even query
counts (from `query_rows`):

| w | t | cone gates | full-row gates | table build ops | cone break-even q | full-row break-even q |
|---|---|---|---|---|---|---|
| 5 | 1 | 1 | 5 | 160 | none (cone already 1) | 40 |
| 5 | 2 | 4 | 10 | 192 | 64 | 22 |
| 5 | 4 | 14 | 20 | 256 | 20 | 14 |
| 6 | 2 | 4 | 12 | 448 | 150 | 41 |
| 6 | 4 | 15 | 24 | 576 | 42 | 26 |
| 6 | 8 | 39 | 48 | 832 | 22 | 18 |

So sparse queries (one cell, or a handful of outputs) benefit from the DAG
and cone; dense queries (all `w` outputs, repeated query streams beyond the
listed thresholds) erase the gain and are better served by a flat table.
Thresholds depend on the declared operation granularity: we count one local
gate evaluation and one table lookup as unit operations and report the
precomputation separately; changing the relative cost of a lookup vs a gate
rescales these numbers.  Moreover, **Rule 90 is linear**: `y_i = x_{i-1} XOR
x_{i+1}` holds on all 248 checked (w=3..5) cases.  A matrix/polynomial
shortcut (or lifting the linear map) can evaluate Rule 90 far faster than
the generic cone; therefore no optimality claim for DAG query cost is made
against algebraic shortcuts.  Rule 30 (the primary fixture) is nonlinear,
but any universal query-cost theorem would have to specify the allowed
algorithms, not only the representation.

### Theorem 8 (interface / wiring tables and exposed parameters)

1. **Wiring tables.** Replacing each coordinate `Rewire` of a width-`w` CA
   layer by a `RewireTable` with a `2^w`-entry map costs `2^w*3` bits per
   gate (the local arity is 3); the layer program becomes
   `~w*2^w*3` bits, larger than the flat `w*2^w`-bit table for every checked
   width.  Exact `(local bits, table-wiring bits, flat bits)`:
   `w=3: (92,145,31)`, `w=4: (124,290,73)`, `w=5: (164,617,169)`,
   `w=6: (194,1320,393)`, `w=7: (245,2889,905)`.  Thus changing the declared
   interface from coordinate wiring to arbitrary map tables reverses the
   compression claim: the interface representation must be part of the model.
2. **Exposed residual parameters.** A constant-output transducer on trivial
   input and `B_k` output has flat per-instance table `k + O(1)` bits
   (`k=8` gives 15 bits).  A shared template has 13 bits of node/interface/
   slot metadata and exposes a `k=8`-bit parameter.  Sharing identical
   parameters pays: 21 bits total versus `n*15` for any `n` (`n=160`: 2379
   bits saved).  With `r=n` all-distinct parameters under the declared
   `n*ceil_log2(n)` reference encoding, the shared total is
   `13 + 8n + n*ceil_log2(n)`: within the scanned range `n<=160` it wins for
   `n=3..64` and loses at `n=2`
   (31 > 30) and for `n >= 65` (e.g. n=65: 988 > 975; n=128: 1933 > 1920;
   n=160: 2573 > 2400).  The `n=65` jump is exactly the reference-index bit
   width increase from 6 to 7.  Eight distinct parameter machines are
   pairwise behavior-inequivalent (28/28 pairs), so the `8n` parameter bits
   are incompressible information, not a coding artifact.  Sharing pays for
   repeated parameters, not for independent residual values.

### Theorem 9 (feedback and update accounting)

A `Feedback` wrapper over the 2-state `feedback_atom` with `delay=1` has
`raw_states = 2*2 = 4`, reachable = minimal = 4, and is total at every
state/input pair (16 checked pairs; wrapper totality 0 failures).  The
exposed initial register `d0 in {0,1}` costs one interface bit; changing
`d0` changes the output traces (`d0=0` traces `0,1,1,...`; `d0=1` traces
`1,0,0,...` on the probe words) while leaving program bits unchanged (48 bit
program vs 33 bit flat table; the tiny program is larger than the flat table
because of node format overhead, an explicit negative case).

**Update semantics.** `patch_atom` replaces one DAG node; all unfolded uses
observe the change.  In the 8-bit parity circuit, patching the shared `xor2`
atom to constant 0 changes one DAG node, all 7 unfolded XOR occurrences, and
128 of 256 flat table entries (all inputs with odd parity); program bits stay
204, node count stays 14, and all outputs become 0.  This update is cheap at
the program level, but any cached expanded table or CSE query cache must be
rebuilt/invalidated, and the changed behavior touches all 128 affected entries
if an explicit table is maintained.  No free update is claimed.

---

## 3. Bounded exhaustive verification

`checks.dag_bounds_enumeration` enumerates typed DAG terms over a declared
atom pool (`id1`, `zero1`, `xor2`, `parity_toggle`), widths `0..2`, a finite
declared wiring set, feedback variants (`delay=1,2`, external widths `0..2`,
all `d0`), repeat counts `2,3`, with caps `raw_states <= 32` and
`tree_nodes <= 80`:

- sizes 1, 2, 3 are exhaustive over the declared pool/wiring/feedback/repeat
  variants: 4 + 56 + 665 terms;
- size 4 has 7,988 eligible terms, deterministically truncated to 800
  (lexicographic order);
- 1,525 terms checked total, **0 failures** across: unfolded tree size vs
  independent term recurrence, raw state product, interface widths, tree
  bound `(3^m-1)/2` (with repeat factor `K=3`), `m <= T`,
  `atom_leaves <= T`, state-bit coverage, explicit expansion,
  reachable ≤ raw, minimal ≤ reachable, minimization behavior equality,
  hierarchical trace agreement on all one-symbol words and selected two-symbol
  words, exact work counters `node_visits = T*len`, `atom_evals = leaves*len`,
  and program-bit breakdown sum.
- Totals: 5,292 DAG nodes, 5,981 unfolded tree nodes, 2,071 atom leaves;
  maximum observed tree/dag ratio 4.33 within the cap; first shared example
  recorded at 3 DAG nodes / 4 tree nodes / 8 raw states.

Separately: `parity_cascade` traces 0 errors across k=1..8 and all minimization
counts equal `2^k`; `ca_examples` time rows all correct; `ca_cone` 992 + 744
checks 0 failures; `closure_battery` 7 cases 0 errors; `feedback` 0 errors.
No assertion of exhaustive coverage beyond these declared caps is made, and
no numerical/tolerance claim is involved.

---

## 4. Relation to grammar compression and prior art (conceptual)

The following are conceptual anchors; lane 9 owns the exact primary-source
audit in `sources/round5_*`.  No external theorem is used as a premise for a
local claim.

**String SLP / grammar compression.** A straight-line program for a string
is a sequence of rules `A_i := a` or `A_i := A_j A_k`; its expansion length
can be exponential in the grammar size (same unfolding recurrence as
Theorem 2).  Classic anchors: Kieffer & Yang's grammar-based codes; Charikar,
Lehman, Liu, Panigrahy, Prabhakaran, Sahai & Shelat, "The smallest grammar
problem" (IEEE Trans. Inform. Theory, 2005) for NP-hardness of minimum
grammar; Bille, Landau, Raman, Sadakane & Weimann, "Random access to
grammar-compressed strings and trees" (SODA 2011 / SICOMP 2015) for
random-access/query data structures.  Our DAG shares the rule/DAG form and
exponential unfolding, but is **not** string compression:

1. An SLP denotes one fixed finite string; its semantics is equality of that
   word.  Our nodes denote typed stateful relations on interfaces; outputs
   are traces/behaviors, not concatenated text.
2. Series/power composition overloads concatenation with cascade semantics.
   In a stateful cascade, a shared block used `k` times contributes `k`
   distinct runtime states and `k` atom evaluations per step (Theorem 3),
   whereas an SLP's repeated nonterminal contributes `k` copies of the same
   fixed word with no state.  For parity cascades the state count is
   `2^k` where the DAG has `O(log k)` nodes: state count is double-exponential
   in DAG size, while SLP expansion length is only exponential in grammar
   size.
3. Parallel composition has port alphabets, shared-input typing, and output
   pairing; `Rewire` has coordinate/constant or explicit-table interface
   encodings; `Feedback` has a one-step delay register and well-definedness
   semantics with no string analogue.
4. Query costs differ.  Bille et al. give sophisticated `O(log N)` random
   access on grammar-compressed strings with extra index structures; we do
   not claim any such bound for generic transducer evaluation (our generic
   evaluator takes unfolded work, with CSE only in the stateless case), and
   we explicitly account for materialisation/threshold queries.

**Circuits, BDDs, DAG sharing.** Stateless atoms are combinational gates; a
stateless DAG is a circuit DAG, where common-subexpression elimination is
sound and shared-input `Parallel(G,G)` evaluates `G` once per query (our
`shared_input_cse_example`: DAG 2 nodes, unfolded tree 3 nodes, 2 unique
`(node,input)` evaluations vs 3 unfolded node visits).  Bryant's BDDs (1986)
and symbolic model checking (McMillan 1993) are the standard DAG-sharing
analogues; our stateful/feedback nodes are not BDDs and no BDD size claim is
made.

**Recursive / hierarchical state machines.** Recursive state machines and
hierarchical statecharts (Harel 1987; Alur–Yannakakis 2001; Alur, Benedikt,
Etessami, Godefroid, Reps, Yannakakis 2005) model recursion/calls with
stacks and hierarchical preemption.  Our grammar is an **acyclic** SLP with
finite `Repeat` compression; there is no stack or recursive call, and the
expansion bound is a finite product, not pushdown reachability.

**Tensor-network DAG sharing.** Expression DAGs for tensor-network
contraction are standard practice; this lane makes no tensor-rank or
contraction-cost claim and does not identify static tensor rank with
transducer memory (Round-1/4 bridges remain separate).  The grammar here is
a transducer/Mealy hierarchy, not a tensor-network ansatz.

**MDL / amortised accounting.** Two-part description length
`L(program) + n*L(state/instance)` is the Rissanen/Grünwald MDL principle
(see R4-S33); our batch accounting in Theorem 8 is an exact tiny instance of
that principle, showing when shared program amortisation is real (identical
parameters) and when per-instance residual parameters/wiring tables erase or
reverse it (Theorem 8).  Lane 1 owns the general amortised threshold theory;
this lane supplies the grammar/hierarchy side and exact fixtures.

**Feedback causality.** The one-step-delay convention is consistent with the
well-definedness requirement documented in Round-4 lane 6 (Tripakis et al.
2011; Preoteasa–Tripakis 2016; Reissig–Weber–Rungger 2017): Moore/delay
interfaces or explicit unique-fixpoint hypotheses are required for
deterministic feedback.  This lane deliberately restricts to `delay >= 1`.

**What is repackaging vs plausibly new.** Repackaging: DAG grammar sharing,
unfolding bounds, circuit CSE, causal-cone simulation, product/cascade state
bounds, MDL parameter accounting, SLP random-access literature.  Plausibly
new here: (i) the unified typed transducer DAG grammar with declared exact
bit encodings and exposed feedback delay parameter; (ii) the parity-cascade
family with proved exact minimal state count `2^k` for all `k` and exact
double-exponential state-vs-program separation; (iii) the exact small
crossover/reversal fixtures for interface/query/parameter cost erasure
(CA widths 3–10, `w=5,t>=2` storage reversal, table wiring reversal,
parameter bank distinct-value threshold `n=65`, query break-even table);
(iv) the bounded exhaustive verification of bounds/closure/trace agreement.
No general new compression theorem is claimed beyond standard DAG unfolding
and the specific parity structural proof; no optimality claim is made for
generic query cost.

---

## 5. Negative results and open risks

- **Small-instance overhead can beat compression.** `B^1` repeat program bits
  22 > flat 15; parity circuit loses for `n<=7`; CA layer loses for `w=3,4`;
  feedback program 48 > flat 33.  Any claim "DAG is smaller" must state the
  parameter regime and encoding; we report both nodes and declared bits.
- **Storage reversal vs flat table.** CA `w=5,t>=2` repeat-program bits
  exceed the t-step flat table bits (173 > 169) while still beating the
  unrolled circuit (`t*w` gates).  This is a clean example where adding a
  repeat node erases a marginal width-compression win against the flat table.
- **Interface representation is part of the model.** With arbitrary
  `2^w`-entry wiring tables, program bits exceed the flat table at every
  checked width; coordinate wiring is what makes the layer small.  The
  `Rewire` encoding (slot count) is a declared restricted interface, not a
  universal free operation.
- **Query work.** Generic hierarchical evaluation touches every unfolded
  occurrence per symbol; stateless CSE only helps identical `(node,input)`
  pairs.  Dense/all-output/all-input queries are better served by a flat
  table beyond exact break-even thresholds.  Rule 90's linearity gives an
  algebraic shortcut not captured by generic cone cost; query-cost lower
  bounds would need an explicit algorithm class.
- **Residual parameters are incompressible.** The parameter bank shows
  distinct `k`-bit parameters cost `n*k` bits; under our reference encoding,
  all-distinct sharing wins for `n=3..64` but loses at `n=2` and `n>=65`
  (not monotone due to integer index-bit jumps).  Whether template
  instantiation is charged per reference or packed differently is an
  accounting convention; the information-theoretic `n*k` parameter bits are
  not removable.
- **Scope of feedback.** Only one-step delayed feedback is formalized; no
  claim for zero-delay algebraic feedback or non-unique loops (see Round-4
  lane 6).  Parallel is shared-input product; disjoint product is derived via
  projection rewiring only for bit-vector ports.
- **Bounded verification.** Enumeration covers 1,525 terms with explicit
  caps (widths ≤2, raw states ≤32, tree ≤80, size 4 truncated from 7,988 to
  800); it is not an exhaustive theorem prover.  The parity rank certificate
  is GF(2)-linear and exact for `k<=16`; minimization was exact for `k<=8`.
  The CA query/Rule-90 checks are bounded to stated widths/times.  CSE
  n=16 is a 256-input sample, not an all-input census.
- **No operational claim.** This lane gives theory and exact small fixtures;
  no runtime wall-clock benchmark, no statement that a particular real CA
  simulator should use these DAGs, and no comparison against held-out
  rules/sizes (lanes 6/10 own those).
