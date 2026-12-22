# Lane 5 — Lower-bound hierarchy: contextual bits vs communication, rank, OBDD, streaming, Hankel

Scope owner: Round 5B lane 5 (`experiments/r5b_lower_bounds/`,
`tests/test_r5b_lower_bounds.py`).  All computational evidence is exact finite
tables, integer arithmetic, GF(2) rank, or exact rational (`fractions.Fraction`)
rank.  No floating point, SVD, random seed, or asymptotic extrapolation is used.

Files owned by this lane:

- `experiments/r5b_lower_bounds/core.py` — finite open-loop residual profile;
  exact one-way communication, streaming memory and reduced multi-output OBDD
  widths; exact Boolean rank/fooling/rectangle-partition tools; exhaustive
  3×3 Boolean hierarchy scan; equality/INDEX matrices and protocol bounds.
- `experiments/r5b_lower_bounds/witnesses.py` — named Mealy machines
  (`EQ_n`, `INDEX_k`, shift register), separator certificates, and exhaustive
  small-Mealy identity scan.
- `experiments/r5b_lower_bounds/linear_bounds.py` — linear contextual quotient,
  contextual Hankel rank, ordinary observability rank, static tensor rank and
  CA single-final-time vs two-time reports (delegating exact linear algebra to
  the Round-3 `contextual_bridge` lane).
- `experiments/r5b_lower_bounds/partial_bounds.py` — imported exact Round-4
  partial-observation/don't-care and coupled-ring separations.
- `experiments/r5b_lower_bounds/run_all.py` — deterministic driver writing
  `results.json` and `manifest.json`.
- `experiments/r5b_lower_bounds/claims.tsv` — claim ledger.
- `tests/test_r5b_lower_bounds.py` — exact test suite.

Reproduction from repository root:

```bash
python3 -m experiments.r5b_lower_bounds.run_all
python3 -m pytest -q tests/test_r5b_lower_bounds.py
```

Driver run is ~0.6 s and the 9-test suite is ~0.9 s on the development machine.
`results.json` is deterministic (no randomness); SHA-256 at this round:
`c2b39887fcd7c9264921a6cb2205d84d036cdf356e7cb09bf2eaed201d0ece01`.

---

## 1. Declared models, interfaces and cost units

### 1.1 Open-loop deterministic Mealy model (for Theorems LB1–LB2)

- **Region:** finite deterministic Mealy machine
  `M = (S, A, B, δ, λ, S0)`, `S0` nonempty declared initial subset.
- **Context / interface:** open loop; at each step `t = 0..T-1` the context
  chooses any input `a_t ∈ A` (full input alphabet) and observes the output
  `b_t = λ(s_t, a_t) ∈ B` (full output observation).
- **Horizon:** `T ≥ 1`; reachable layer `S_t = δ(S0, A^t)`.
- **Residual function at layer `t`:** for `s ∈ S_t`, map
  `R_{s,t}: A^(T-t) → B^(T-t)` sending continuation `u` to the exact output
  trace of length `T-t`.  Let
  `q_t = |{R_{s,t} : s ∈ S_t}|`, with `q_T = 1` (empty continuation).
- **Allowed replacements:** arbitrary deterministic layered machines with the
  same interface/initial-set mapping and exact output-trace equality for every
  input word of length `T`.  Layer-dependent states and transitions are free
  (free clock/layer index).
- **Cost unit:** persistent bits `ceil(log2(max_t q_t))` (`0` for one state).
  Transition/output/encoder table storage, runtime, and time-invariant
  single-machine descriptions are separate accounting conventions and are not
  part of these state-count theorems.

### 1.2 Communication / OBDD / streaming models (for Theorem LB2)

- A layer-`t` **residual communication table** has Alice input = reachable
  state `s ∈ S_t`, Bob input = continuation word `u ∈ A^(T-t)`, output =
  trace `R_{s,t}(u)`.
- **One-way deterministic communication `D^ow_{A→B}`:** one message from
  Alice to Bob; Bob must output the exact trace; worst-case fixed-length
  binary message.  (For prefix-free variable-length messages the worst-case
  length is the same `ceil(log2 q_t)` by Kraft's inequality.)
- **Standard two-way deterministic communication `D^tw`** (for Boolean
  predicate tables `F: X×Y→{0,1}`): protocol tree whose leaves are
  monochromatic rectangles and whose leaf label is known to both parties;
  cost is worst-case number of communicated bits.
- **Rank, fooling, rectangle partition bounds for Boolean `F`:**
  - `r_R(F)` = rank over `R` of the sign matrix `S_F(x,y)=(-1)^{F(x,y)}`;
  - fooling set: a set of entries all equal to `b ∈ {0,1}` such that every
    pair has at least one cross entry `≠ b`; `fs(F)` is the maximum size;
  - `π(F)` = minimum number of disjoint monochromatic combinatorial
    rectangles partitioning `X×Y`;
  - corresponding bit bounds are `ceil(log2 r_R(F))`,
    `ceil(log2 fs(F))`, `ceil(log2 π(F))`.  (Matrix rank over GF(2)/Q of
    the 0/1 table satisfies the same `rank ≤ #distinct rows` inequality and
    is reported, but sign rank is the standard communication lower bound.)
- **Reduced layered multi-output OBDD:** input order is time order; if `S0`
  has multiple declared initial states, an initial-choice block is read before
  the input stream.  A node at layer `t` is a distinct residual function to
  the remaining trace; edges are labelled by `(immediate output, successor
  residual node)`.  Width at layer `t` is the node count; bit width is
  `ceil(log2 max_t width_t)`.
- **Deterministic one-pass streaming memory:** online machine with layer state
  sets `U_t`; exact trace output on every input word; free clock/layer index;
  cost = `ceil(log2 max_t |U_t|)`.  Time-invariant single-machine minimization
  is a different model and is not claimed here.

### 1.3 Linear finite-horizon model (for Theorem LB3)

Follows Round-3 lane 9 (`experiments/contextual_bridge/`): over GF(2),
`x_{t+1} = A x_t + B u_t`, `y_t = C x_t`, initial affine subspace `X0`,
product allowed input subspace `U^T`, per-time observed output quotient `W`,
observed time set, horizon `T`.  Reachable difference subspace
`R_t = A^t X0 + span{A^{t-1-j} B u}`.  Contextual quotient rank at layer `t`:

```
r_t = rank_GF(2)( W_{>=t} H_{T-t} |_{R_t} ),
H_k = [C; CA; ...; CA^k],
```

with contextual quotient class count `2^{r_t}` and persistent bits
`max_t r_t` (Moore-style observed output convention including observed
terminal times, as in `contextual_bridge`).  Ordinary observability rank is
`ρ_obs = rank([C; CA; ...; CA^{n-1}])` of the raw output map `C`.  Static
tensor/trajectory log-rank is the exact rank of the input-to-output graph
flattening (`contextual_bridge.tensor_bridge`).

### 1.4 Partial-observation/don't-care model (for Theorem LB4)

Imported unchanged from Round 4: total Mealy region plus hidden-output/input
restriction contexts with free don't-care (`DC`) or coupled ring partial
observation; arbitrary layered replacement cost `C_arb` (minimum closed cover
or minimum coupled-layered machine) versus quotient-of-source `C_quot`.

---

## 2. Theorem LB1 — exact identity chain in the open-loop deterministic model

**Theorem LB1.** For every finite Mealy machine, horizon `T`, and layer
`t ∈ {0..T}`, with `q_t` as in §1.1:

1. Contextual quotient classes at layer `t` are exactly equality classes of
   residual functions `R_{s,t}`; their count is `q_t`, and the quotient
   transition/output tables are well defined.
2. The following four quantities are equal to `q_t` (and their bit costs are
   equal to `Q_t = ceil(log2 q_t)`):
   - minimum number of states at layer `t` of any exact arbitrary layered
     deterministic replacement;
   - minimum number of distinct rows of the layer-`t` residual table;
   - exact one-way deterministic communication cost `D^ow_{A→B}` with Alice
     holding the reachable state, Bob the continuation word, Bob outputting the
     trace;
   - reduced multi-output OBDD width at layer `t` in time order (after the
     initial-choice block if `S0` has multiple states).
3. With a free layer clock, the minimum deterministic one-pass streaming memory
   and the minimum exact arbitrary replacement cost both have persistent bit
   cost `C_quot = C_arb = ceil(log2(max_t q_t))`.

**Proof.**
(1) By backward induction on `t`: at `t=T` every reachable state has the
empty residual, one class.  At `t<T`, two states have equal residual functions
on all continuations iff they have the same immediate output and, for every
input symbol `a ∈ A`, their `a`-successors have equal residual functions at
`t+1`.  This is exactly the signature used to build the classes.  Equality of
residual functions is therefore a congruence: transitions to next-layer
classes and immediate outputs are constant on each class.

(3) Local state count lower bound and attainment: each reachable state
`s_t ∈ S_t` is reached by some prefix word `w ∈ A^t` from some `s0 ∈ S0`;
any exact replacement following the same prefix reaches some layer-`t` state
`u`.  Suppose two states `s_t, s'_t` with different residuals lead to the same
replacement state `u` (possibly via different prefixes and initial states).
Choose a continuation `v ∈ A^(T-t)` on which the two residuals differ.  From
the same replacement state `u`, the deterministic replacement produces the
same output trace on `v` in both runs, contradicting exact reproduction on the
two trajectories.  Hence the map from residual classes to reachable
replacement states is injective and every replacement has at least `q_t`
reachable states at layer `t`.  The quotient machine with state set = residual
classes at each layer attains `q_t`, so its persistent bits are
`ceil(log2 max_t q_t)`.  Since any quotient of the region is itself an exact
intrinsic replacement, the minimum over arbitrary replacements equals this
same value (`C_arb = C_quot`).

(2) Distinct rows of the residual table are by definition the distinct
residual functions, so row count = `q_t`.  A one-way message must distinguish
every pair of distinct rows (otherwise Bob with a distinguishing continuation
would output the same trace for both), requiring at least `q_t` messages and
`ceil(log2 q_t)` worst-case bits; sending the residual-class index attains it.
The reduced OBDD node at layer `t` represents exactly the residual function
from the prefix; hence its width is `q_t`, and its bit width is
`ceil(log2 max_t q_t)`.  Streaming memory is the same argument as (3): layer-`t`
memory states must separate residual classes, and the quotient machine attains
the bound.  ∎

**Corollary LB1a (reduction to known measures).** In the completely specified
open-loop deterministic model, `C_quot` is not a new lower-bound principle:
it is exactly the Myhill-Nerode residual index in bits, the one-way
deterministic communication cost (Bob-output convention), the reduced
time-ordered OBDD width, and deterministic streaming memory.  `C_arb` equals
the same quantity; strict separation between `C_arb` and `C_quot` requires
partial observation/don't-care (Theorem LB4).

Exact exhaustive check: `exhaustive_small_mealy_identity_scan` verifies all
parts of LB1 for 768 two-state/2-input/2-output machines (all nonempty
initial sets, horizon 2) and 216 three-state/1-input/2-output machines
(initial set all states, horizon 3): 984 checks, **0 failures**.  In every
checked machine the independent direct residual-row enumeration equals the
backward class profile and the Round-3 `layered_residual_realization` counts.

---

## 3. Theorem LB2 — Boolean residual matrices: inequalities and incomparability

For a Boolean residual predicate table `F: X×Y→{0,1}` (e.g. a one-step
`B={0,1}` Mealy behavior or any Boolean predicate of an output trace), let
`q = #distinct rows`, `Q = ceil(log2 q)`.  Let
`rank_graph = ceil(log2 r_R(F))`, `fool_bound = ceil(log2 fs(F))`,
`part_bound = ceil(log2 π(F))`.

**Theorem LB2.** Under the declarations of §1.2:

1. **Exact equalities / protocol model.**
   `D^ow_{A→B}(F) = Q`.  For a Boolean table the standard two-way cost obeys
   `D^tw(F) ≤ Q + 1` (Alice sends residual class id; Bob replies the answer
   bit).
2. **Valid but potentially weak lower bounds.**
   `rank_graph ≤ Q` and `fool_bound ≤ Q`.  Moreover
   `rank_graph ≤ part_bound ≤ D^tw(F)`.
3. **Rectangle partition and two-way DCC are incomparable with contextual
   bits.**  There is no universal inequality either way between `Q` and
   `part_bound`, and none either way between `Q` and `D^tw(F)`.
4. **Strictness.**  `rank_graph` and `fool_bound` can be strictly smaller than
   `Q`; `part_bound` and `D^tw` can be strictly larger or strictly smaller
   than `Q`.

**Proof.**
(1) is Theorem LB1(2).  The two-way upper bound follows by Alice sending a
`Q`-bit class identifier and Bob sending one answer bit.

(2) The sign matrix has at most `q` distinct rows (distinct Boolean rows give
distinct sign rows), so `r_R(F) ≤ q`; taking ceilings gives `rank_graph ≤ Q`.
A b-fooling set has entries in distinct rows (two entries in the same row have
both cross entries equal to their own value `b`) and distinct columns; hence
`fs(F) ≤ q` and `ceil(log2 fs(F)) ≤ Q`.  In a deterministic protocol with `c`
bits there are at most `2^c` leaves, each a monochromatic rectangle; hence the
minimum partition number satisfies `π(F) ≤ 2^c`, so `part_bound ≤ D^tw`.  The
sign matrix is a sum of `π(F)` signed rectangle-indicator matrices (each of
rank 1), so `r_R(F) ≤ π(F)` and `rank_graph ≤ part_bound`.

(3)-(4) Exact finite witnesses below.

### 3.1 Exact witness tables

`EQ_n`: `n` states/inputs, output `1` iff state equals input (`T=1`).
`INDEX_k`: states `x ∈ {0,1}^k`, inputs coordinates `j=0..k-1`, output
`bit_j(x)` (`T=1`).  All row/column values and ranks are exact.

| witness | `q` | `Q` bits | sign rank | rank bound | max fooling | fooling bound | `π` | partition bound | `D^tw` exact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `EQ_3` | 3 | 2 | 3 | 2 | 3 | 2 | 6 | 3 | 3 |
| `INDEX_2` | 4 | 2 | 2 | 1 | 2 | 1 | 4 | 2 | 2 |
| `INDEX_3` | 8 | 3 | 3 | 2 | 3 | 2 | 6 | 3 | 3 |
| `INDEX_4` | 16 | 4 | 4 | 2 | 4 | 2 | 8 | 3 | 3 |

- **`EQ_3` gives `part_bound > Q` and `D^tw > Q`:** `π = 6` (three singleton
  1-rectangles on the diagonal plus three row-wise 0-rectangles; lower bound
  because the three 1-cells need distinct 1-rectangles and the off-diagonal
  zeros cannot be covered by fewer than three 0-rectangles).  Lower bound
  `ceil(log2 6) = 3`; explicit protocol Alice sends 2-bit symbol, Bob returns
  1 equality bit = 3; so `D^tw = 3 > Q = 2`.  Here `rank_bound = fool_bound =
  Q = 2`.
- **`INDEX_4` gives `rank_bound, fool_bound, part_bound < Q` and
  `D^tw < Q`:** 16 rows all 4-bit patterns, 4 columns.  Sign matrix columns
  `(-1)^{x_j}` are orthogonal, so rank = 4 and `rank_bound = ceil(log2 4) = 2`.
  Max fooling set size is 4 (at most one entry per column; rows `e_j` attain
  4), so `fool_bound = 2`.  `π = 8` (for each column `j`, row `e_j` forces a
  distinct 1-rectangle with column set `{j}`; row `all_ones_except_j` forces a
  distinct 0-rectangle with column set `{j}`; `2k = 8` rectangles suffice),
  so `part_bound = ceil(log2 8) = 3`.  Explicit protocol Bob sends the 2-bit
  coordinate and Alice sends 1 answer bit = 3; so `D^tw = 3 < Q = 4`.
  For general `k ≥ 1`, `π = 2k`, `D^tw = ceil(log2 k)+1 = ceil(log2(2k))`,
  while `Q = k`; `rank_bound = fool_bound = ceil(log2 k)`.
- Thus neither `D^tw` nor `π` bounds `Q` from one side:
  `EQ_3: Q=2 < π=6, D^tw=3`; `INDEX_4: Q=4 > π=8 (bound 3), D^tw=3`.
  Rank and fooling-set bounds are always `≤ Q`, strictly so at `INDEX_4`.
Equivalently, the usual streaming-memory lower bounds obtained from matrix rank
or a fooling set are valid but can be much weaker than the exact contextual
streaming-memory value `Q` (`INDEX_k`: rank bound `ceil(log2 k)` and fooling
bound `ceil(log2 k)` vs `Q = k`).

### 3.2 Exhaustive 3×3 Boolean scan

`exhaustive_3x3_hierarchy_scan` enumerates all `2^9 = 512` binary `3×3`
matrices and computes exact distinct-row count, sign rank, maximum fooling set
over both values, and exact minimum monochromatic rectangle partition
(all-rectangle cell-mask DP; witness reconstruction checked).  Results:

| relation | rank bound vs `Q` | fooling bound vs `Q` | partition bound vs `Q` |
|---|---:|---:|---:|
| `< Q` | 168 | 114 | 0 |
| `= Q` | 344 | 398 | 80 |
| `> Q` | 0 | 0 | 432 |

`Q` histogram: `0: 8, 1: 168, 2: 336`.  Partition-number histogram:
`1: 2, 2: 12, 3: 72, 4: 162, 5: 180, 6: 84`.  No matrix violates
`rank_bound ≤ Q` or `fool_bound ≤ Q`; the theorem proof is general, and the
scan supplies exact finite coverage.  In `3×3` matrices the partition bound is
never below `Q`; the strict `<` direction appears in the `INDEX_4` 16×4
witness (no minimality claim for 16×4 is made).

---

## 4. Theorem LB3 — linear finite-horizon specialization

**Theorem LB3.** For the GF(2) finite-horizon linear system of §1.3:

1. At layer `t`, contextual quotient classes are affine cosets of
   `R_t ∩ ker(W_{>=t} H_{T-t})`, class count is `2^{r_t}` with
   `r_t = rank(W_{>=t} H_{T-t}|_{R_t})`, and persistent bits are
   `max_t r_t`.
2. The contextual Hankel matrix
   `M_t = (W_{>=t} H_{T-t}) R_t` has rank exactly `r_t`; the maximum over cuts
   equals the persistent bits.  Consequently in the linear class
   `C_quot = C_arb = max_t rank(M_t)` (in bits), i.e. contextual quotient bits
   **equal** contextual Hankel rank rather than a new bound.
3. Ordinary observability rank `ρ_obs` of the raw output map satisfies
   `max_t r_t ≤ ρ_obs`; it is an **upper bound**, with equality under full
   initial set, full observed output trajectory, and stabilized horizon
   `T ≥ n-1` (Theorem 3 of `contextual_bridge`).  It is not a lower bound when
   the output quotient `W`, initial subspace, or horizon restricts the
   behavior.
4. With zero initial state and product allowed inputs (or including
   initial-state columns in the trajectory map), the static input-to-output
   graph-tensor log-rank `R_full` satisfies
   `memory_bits = max_t r_t ≤ R_full = log2(raw flattening rank)`; it is an
   **upper bound** on causal memory, not a lower bound.  Equality holds for a
   single observed time slice, and strictness occurs for multi-time chains.

**Proof sketch.** For two states `x,x'` at layer `t`, a common continuation
cancels the additive input term, so residual difference is
`W_{>=t} H_{T-t}(x-x')`; equality of residuals on `R_t` is exactly
`x-x' ∈ R_t ∩ ker(W H)`.  Cosets have size `2^{dim(R_t∩ker)}`, number
`2^{r_t}`, and the same counting lower bound as LB1 gives `C_arb = max_t r_t`.
The Hankel matrix factors as the observability operator times the
past-state map whose image is `R_t`, so its rank is `r_t`.  Every row `C A^r`
lies in the row space of `[C; CA; ...; CA^{n-1}]` (Cayley-Hamilton), and `W`
and reachable restriction cannot increase rank, giving `max_t r_t ≤ ρ_obs`.
The trajectory-map rank is the rank of the full map whose cut submatrix is
`M_t`, so each cut rank is at most `R_full` (a submatrix rank bound).  ∎

### 4.1 Exact linear computations

All cases below are exact GF(2) ranks; `all_ok` confirms finite-state quotient
class counts equal `2^{r_t}` and `persistent_bits`, and `all_hankel_equal`
confirms Hankel rank equals `r_t` at every cut.

| case | contextual ranks `r_t` | class counts | bits | Hankel ranks | `ρ_obs` | relation |
|---|---|---|---:|---|---:|---|
| canonical swap, full `X0`, `T=2` | `[2,2,1]` | `[4,4,2]` | 2 | `[2,2,1]` | 2 | equality |
| canonical swap, `X0={0}`, `T=2` | `[0,1,1]` | `[1,2,2]` | 1 | `[0,1,1]` | 2 | `ρ_obs > bits` |
| `A=I2,C=I2,W=[1]`, `T=1` | `[1,1]` | `[2,2]` | 1 | `[1,1]` | 2 | `ρ_obs > bits` |
| Rule 170, `n=3,C=e0`, `T=0/1/2` | `[1]` / `[2,1]` / `[3,2,1]` | powers | 1 / 2 / 3 | same | 3 | strict until `T=n-1` |
| all 8 linear rules `n=3,C=e0,T=2` | `r0=ρ_obs` | `2^{r_t}` | `ρ_obs` | same | equal | equality |

The eight linear rules `0,60,90,102,150,170,204,240` all satisfy
`persistent_bits = ρ_obs` at `T=2=n-1` with full initial set and `C=e0`.
Rule 170 with single sensor demonstrates horizon strictness: `ρ_obs=3` while
bits are 1 (`T=0`) and 2 (`T=1`), equal at `T=2`.  The output-quotient witness
`A=I2,C=I2,W=[1]` shows raw observability rank 2 vs contextual bits 1; the
declared observed map is `W C` (rank 1), so the raw `C` rank is indeed only an
upper bound.

### 4.2 Static tensor log-rank is an upper bound, not a lower bound

`delay_chain_static_vs_memory` (scalar `x_{t+1}=u_t`, `y_t=x_t`, `x0=0`, all
times observed):

| `T` | contextual ranks | memory bits | contextual Hankel ranks | input-output map rank | static log2 tensor rank | raw flattening rank |
|---:|---|---:|---|---:|---:|---:|
| 2 | `[0,1,1]` | 1 | `[0,1,1]` | 2 | 2 | 4 |
| 3 | `[0,1,1,1]` | 1 | `[0,1,1,1]` | 3 | 3 | 8 |

The raw flattening rank is `2^{R_full}` while memory is 1 bit; `memory_bits ≤
R_full` holds strictly.  Using static rank as a lower bound on memory would be
refuted by `T=2` (raw rank 4 or log-rank 2 vs memory 1).  Single-time equality
does hold: for all 8 linear CA rules `n=3`, `C=I`, observing only final `x_1`
gives bits `rank(A)` equal to static log-rank; observing both `x_0` and `x_1`
gives bits 3, strictly larger than `rank(A)` for singular rules
`0,60,90,102,150` (and equal 3 for invertible `170,204,240`).

---

## 5. Theorem LB4 — partial observation/don't-care: `C_arb` can be below `C_quot`

In general `C_arb ≤ C_quot`: every quotient of the source that respects the
declared context is an admissible intrinsic replacement, so minimizing over
all arbitrary replacements cannot be worse.  In the total open-loop model of
Theorem LB1 equality holds (`C_arb = C_quot`).  The gap opens with partial
observation/don't-care, where arbitrary replacements may use non-partition
closed covers or occurrence splitting and are not required to be a quotient of
the source presentation.

Exact imported Round-4 witnesses (computed in `partial_separation_report`):

| witness | region states | `C_arb` states/bits | `C_quot` states/bits | note |
|---|---:|---|---|---|
| two-state hidden output (`R2_hidden_output`) | 2 | 1 / 0 | 2 / 1 | 1-state replacement verified; hidden raw output is free |
| three-state `S3` | 3 | 2 / 1 | 3 / 2 | unique minimum closed cover `{{0,1},{0,2}}`; every partition quotient 3 states; 2-state replacement `0 --a/0-->1 --a/1-->0` verified |
| Rule 6 coupled ring `N=4, w=2,h=2`, trace none, final parity | 4 block states all reachable `[4,4,4]` | 2 per layer / 1 | `[4,3,2]` / 2 | coupled replacement `[2,2,2]` verified on all 16 initial global configurations; this is not unreachable-state removal |

These prove strict `C_arb < C_quot` (including a genuine coupled CA witness),
and show why partial/don't-care arbitrary bits are a minimum closed-cover /
occurrence-splitting machine index rather than the quotient residual index.
They do not create a new lower-bound principle: `C_arb` is the minimum
deterministic machine cost over admissible completions/covers, while the
classical communication/rank/streaming bounds apply to the quotient residual
table of a completely specified behavior.

---

## 6. Verdict: lower-bound hierarchy and repackaging

| measure | relation to contextual quotient bits `Q` / arbitrary bits `C_arb` | verdict |
|---|---|---|
| residual-class index / Myhill-Nerode | exactly `Q` in open-loop total model | same quantity |
| one-way deterministic communication (Bob outputs) | exactly `Q` per layer | repackaging (equality) |
| reduced time-ordered multi-output OBDD width | exactly `Q` in bits | repackaging (equality) |
| deterministic one-pass streaming memory (free clock) | exactly `Q` | repackaging (equality) |
| arbitrary deterministic replacement bits (open loop total) | `C_arb = Q` | equality |
| contextual Hankel rank (linear GF(2) model) | `max_t r_t = Q`; `C_arb = Q` | repackaging (exact rank) |
| sign-rank / GF(2) / Q matrix rank of Boolean residual table | `ceil(log2 rank) ≤ Q`, can be strict (`INDEX_4`: 2 < 4) | valid but weaker lower bound |
| fooling-set bound | `ceil(log2 fs) ≤ Q`, can be strict (`INDEX_4`: 2 < 4) | valid but weaker lower bound |
| monochromatic rectangle partition bound | incomparable with `Q`: `EQ_3` 3 > 2; `INDEX_4` 3 < 4 | not a universal bound on `Q`; lower-bounds two-way DCC |
| standard two-way deterministic communication `D^tw` | incomparable with `Q`: `EQ_3` 3 > 2; `INDEX_4` 3 < 4; always `D^tw ≤ Q+1` for Boolean tables | distinct model; not determined by `Q` |
| ordinary observability rank `ρ_obs` (linear) | upper bound `Q ≤ ρ_obs`; equal under full `X0`, full `W`, stabilized `T≥n-1`; strict witnesses | upper bound / conditional equality, not general lower bound |
| static tensor/trajectory flattening log-rank | upper bound `Q ≤ R_full`; strict delay chain (1 vs 2/3) | not a lower bound on causal memory |
| `C_arb` vs `C_quot` under partial/don't-care | `C_arb ≤ C_quot`; strict 0<1, 1<2, Rule 6 1<2 | repackaging of closed-cover/minimum-machine index; no new communication principle |

**Bottom line.** In the declared finite deterministic models, no contextual
measure is a new independent lower bound.  The contextual quotient bits are
exactly the classical deterministic residual index in bits, equivalently the
one-way deterministic communication cost, reduced OBDD width, deterministic
streaming memory, and (in the linear finite-horizon model) the maximum
contextual Hankel rank.  Rank and fooling-set bounds are valid but can be
strictly weaker; rectangle-partition and two-way communication bounds are
incomparable with contextual bits; ordinary observability rank and static
tensor rank are upper bounds rather than lower bounds; arbitrary-replacement
bits coincide with quotient bits for total open-loop behavior and can be
strictly smaller only through partial observation/don't-care presentation.

---

## 7. Open risks and scope limits

1. **Free clock vs time-invariant machine.**  All state-count theorems here
   use free layer-dependent states/transitions.  A single time-invariant
   machine without layer indexing may need a larger state set; no claim is
   made about that optimum.  OBDD claims are for the declared time order;
   non-oblivious branching programs are not classified.
2. **Communication model details.**  Exact two-way communication values are
   stated for Boolean tables with standard both-output protocol trees.
   Multi-output trace communication adds output-length accounting; our
   equality/INDEX exactness does not automatically extend to multi-symbol
   trace protocols without that accounting.
3. **Multi-output trace vs Boolean predicates.**  `Q` is the residual index for
   the full trace.  Any Boolean predicate of the trace has a coarser residual
   table, so rank/fooling inequalities apply to each predicate table and to
   the full table via its indicator matrices; the exact two-way DCC of the full
   multi-output relation is not claimed.
4. **Linear convention and fields.**  Linear statements use the GF(2) ranks
   and Moore-style observed times of `contextual_bridge`; rank can be
   field-sensitive and no rational/real rank is substituted for GF(2).  Raw
   `ρ_obs` uses the raw `C`; the declared observed output map is `W C`.
5. **Static tensor rank.**  Rational or complex ranks are exact for the
   specific 0/1 graph tensors tested; no nonlinear tensor bridge, arbitrary
   cut bundle, or local tensor-network cost is asserted.
6. **Partial-observation coverage.**  The three separation witnesses are
   imported exact Round-4 fixtures; no new exhaustive partial-observation scan
   was performed in this lane.  Rule-6 coupled verification checks all 16
   initial global configurations of that declared ring, not all rules/sizes.
7. **Small-size scope.**  The exhaustive Mealy check covers only the two
   declared small families (984 machines); the Boolean scan covers all 512
   3×3 matrices plus named `INDEX_k` witnesses.  No asymptotic exponent,
   minimality of `INDEX_4`/16×4, or NP-hardness claim is derived from these
   finite enumerations.
8. **Protocol variants.**  Only deterministic worst-case communication is
   analyzed; randomized, nondeterministic, quantum, and average-case models
   are out of scope.

---

## 8. Claim ledger pointer

See `experiments/r5b_lower_bounds/claims.tsv` for the machine-readable ledger
with statuses, evidence pointers, assumptions, and strongest objections.
