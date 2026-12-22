# Round 6 lane 1 — Time-invariant vs free-clock/layered contextual replacement

Owner: `lane-1-round6-invariant` (`experiments/round6_invariant/`,
`tests/test_round6_invariant.py`).  All evidence here is exact finite table or
integer arithmetic; there is no floating point, sampling, randomness or
asymptotic extrapolation.  Status labels: proved, independently reproduced,
numerically supported, conjectural, refuted.

## 0. Answer in one paragraph

Rounds 3-5 minimized exact replacements with a **free layer clock**: different
states/transition/output programs are allowed at each layer `t`, so the exact
persistent-bit cost is `b_free = ceil(log2(max_t q_t))` where `q_t` is the
number of distinct residual functions at layer `t`.  Requiring one
**time-invariant** Mealy machine (one transition/output program reused at every
layer, no free clock) changes the optimum to
`b_stat = ceil(log2(N_T))`, where `N_T` is the minimum state count of a single
deterministic Mealy machine valid for horizon `T` from the declared initial
map.  The exact bounds are
`q := max_t q_t <= N_T <= min(#reachable source states, sum_{t<T} q_t) <= T*q`,
so `b_free <= b_stat <= b_free + ceil(log2 T)`; the additive gap is unbounded
in `T` and exactly attained by a `T`-state transient chain (`b_free=0`,
`b_stat=ceil(log2 T)`), while a `Tq`-state phase-product family attains
`N_T = T*q`.  Exact state-optimality `N_T = q` has a finite congruence
characterization (max-layer situation labelling, Theorem 2), is strictly
stronger than bit-optimality `N_T <= 2^{b_free}`, and fails already for
minimal explicit machines: a 2-state toggle at horizon 2 gives `0 -> 1` bit,
and a 3-state branching machine at horizon 2 gives `1 -> 2` bits.  The
stationary state count is sandwiched between reduced time-ordered OBDD maximum
width and total node count (and is at most the source reachable-state count),
so the free-clock/layer-specific equality chain of Round 5B fails only in the
cross-layer aggregation step: layer lower bounds still hold, but the free
clock is worth up to `ceil(log2 T)` persistent bits.  Stationary state count is
never larger than the total layered nonterminal schedule, so the one shared
program is never larger in state-input entries than all layer tables combined;
persistent state and program storage can therefore point in opposite
directions under total-storage accounting.

## 1. Declared model and cost units

### 1.1 Open-loop deterministic Mealy model

- **Region:** finite deterministic Mealy machine
  `R = (S, A, B, delta, lambda, S0)`, `S0` nonempty.
- **Context:** open loop, full input alphabet `A`, full output observation `B`;
  at each step `t = 0..T-1` any `a_t in A` is presented and the exact output
  `b_t = lambda(s_t, a_t)` is observed.
- **Horizon:** `T >= 1`; reachable layer `S_t = delta(S0, A^t)`, `t=0..T`.
- **Residual tree at layer t:** for `s in S_t`, let `tau_{T-t}(s)` be the
  function mapping every continuation word `u in A^{<= T-t}` to the exact
  output trace from `s`.  Equivalence classes of equal `tau_{T-t}` at layer
  `t` have count `q_t`; `q_T = 1` (empty continuation).  The profile is
  computed by the same backward residual congruence as Round 3/5, and
  cross-checked against direct forward residual-row enumeration and
  `contextual_theory.model.layered_residual_realization`.

### 1.2 Free-clock / layered replacement (Rounds 3-5)

A layered transducer has layer-dependent state sets, transitions and outputs.
By Round-3/5 LB1, the exact minimum persistent-bit cost is

```
b_free = ceil(log2(q)),   q = max_{0 <= t <= T} q_t.
```

Layer-`t` state count `q_t` is also the layer-`t` one-way deterministic
communication message count / reduced time-ordered multi-output OBDD width /
free-clock streaming layer memory.  Transition/output/encoder tables are
separate accounting conventions and are not part of this persistent-bit unit.

### 1.3 Time-invariant replacement (this lane)

A **time-invariant replacement** is one finite deterministic Mealy machine
`M = (U, A, B, delta_M, lambda_M)` with an initial map `rho0: S0 -> U`.  It is
valid at horizon `T` iff for every `s0 in S0` and every input word `w` with
`|w| <= T`, the output trace of `M` from `rho0(s0)` on `w` equals the output
trace of `R` from `s0` on `w`.  (Outputs after step `T` are unconstrained.)

`U_T = { delta_M(rho0(s0), w) : s0 in S0, |w| <= T }` is the set of states
actually used by horizon `T`; unreachable states are not charged and the
terminal layer `T` carries no output constraint, so transitions out of layer
`T-1` states may be arbitrary and no extra terminal/clock state is required.
Define

```
N_T(R) = min over valid time-invariant replacements M of |U_T(M)|,
b_stat = ceil(log2(N_T(R))).
```

The source `R` itself is always a valid time-invariant replacement (with
reachable state count at most `|Reach_R^{<=T}|`).  A machine is allowed to
encode the layer phase in its state; that phase storage is exactly what makes
`b_stat` differ from `b_free`.  If an external `T`-valued clock is supplied for
free, the distinction disappears and the free-clock optimum `q` is achievable.

## 2. Main theorem — exact bounds

**Theorem 1 (bounds).** For every finite deterministic Mealy region `R` and
horizon `T >= 1`, with `q = max_t q_t`,

```
q <= N_T(R) <= min(|Reach_R^{<=T}|, sum_{t=0}^{T-1} q_t) <= T*q,
```

and therefore

```
b_free <= b_stat <= ceil(log2(min(|Reach_R^{<=T}|, T*q)))
                  <= min(ceil(log2 |Reach_R^{<=T}|), b_free + ceil(log2 T)).
```

Both state bounds and the additive bit bound are tight (Section 4).

**Proof.**

*Lower bound.*  Fix a valid time-invariant `M` and a layer `t` with `q_t`
classes.  For each class choose a reachable situation `(t,s)` (a prefix
`w` from some `s0 in S0` reaching `s`).  Following the same prefix in `M`
reaches some state `u in U_t`.  Suppose two situations with distinct residual
trees `tau_{T-t}(s) != tau_{T-t}(s')` lead to the same machine state `u`.
Choose a continuation `v` of length `<= T-t` on which the trees differ.  From
the same state `u`, determinism gives the same continuation output trace in
both runs, contradicting validity.  Hence distinct residual classes at layer
`t` map to distinct states of `U_t`, so `|U_t| >= q_t`, and
`N_T >= |U_T| >= max_t q_t = q`.

*Upper bound 1 (layered residual construction).*  Build states
`(t, c)` for `0 <= t < T` and each residual class `c` at layer `t`.  Output on
input `a` is the immediate output `lambda(s, a)` of any `s` in class `(t,c)`
(well-defined because equality of residual trees is a congruence).  For
`t < T-1`, transition on `a` goes to `(t+1, c')` where `c'` is the class of
`delta(s,a)`; for `t = T-1`, transition is arbitrary (e.g. self-loop), since
no output is read at layer `T`.  Initial states are the layer-0 classes of
`S0`.  By backward induction on `T-t`, this time-invariant machine reproduces
every trace of length `<= T`; it has `sum_{t<T} q_t` states.

*Upper bound 2.*  The region `R` (trimmed to states reachable from `S0` within
`T` steps) is itself valid.

*Bit bound.*  `q <= N_T <= T*q` gives
`ceil(log2 N_T) <= ceil(log2(T*q)) <= ceil(log2 T) + ceil(log2 q)`.  `T >= 1`,
`q >= 1`.

*T=1.*  At horizon `1`, layer-0 residual classes are exactly distinct
immediate output vectors; a `q_0`-state machine with those output vectors and
arbitrary transitions attains `q_0`, and the lower bound gives `N_1 = q_0`.
Thus there is no gap at `T=1`.

## 3. Exact characterization of free-clock state optimality

**Theorem 2 (max-layer situation congruence).**  Let `q = max_t q_t` and
`N_T = N_T(R)`.  Then `N_T = q` iff for some (equivalently every) nonterminal max-width
layer `t*` (`0 <= t* < T`) with `q_{t*} = q`, there exists a labelling `f` of all reachable
situations `(t, s)`, `0 <= t < T`, `s in S_t`, by residual classes
`C_{t*} = {1,..,q}` such that:

1. `f(t*, s) = class_{t*}(s)` (the layer-`t*` residual class of `s`);
2. `ov(t, s) = ov(t*, f(t, s))` for the immediate output vector
   `ov(t, s) = (lambda(s,a))_{a in A}`;
3. for every label `ell in C_{t*}` and input `a`, all non-terminal successor
   situations `(t+1, delta(s,a))` (`t < T-1`) of situations with `f(t,s)=ell`
   have one common label `delta(ell, a) in C_{t*}`.

**Proof.**  (`=>`) Let `M` be a valid `q`-state machine.  At a max-width layer
`t*`, the `q` distinct residual classes require `q` distinct states reached at
layer `t*`; since `M` has only `q` states and is trimmed to horizon `T`, each
state is reached at layer `t*` by at least one situation and each residual
class occupies exactly one state.  Label each machine state by that layer-`t*`
class.  Map a situation `(t,s)` to the label of the state reached from
`rho0(s0)` by a witnessing prefix.  Determinism gives: (1) a layer-`t*`
situation maps to its own class state; (2) same machine state has one output
vector, which equals that of its layer-`t*` class; (3) a common state has one
`a`-transition to a common successor state, so all successor situations of
label `ell` have the common label of `delta_M(ell, a)`.

(`<=`) Given `f`, define a `q`-state machine with states `C_{t*}`, output
`lambda_M(ell,a) = ov(t*, ell)(a)`, transition `delta_M(ell,a) = delta(ell,a)`
(arbitrary, e.g. self, for pairs not occurring), and initial states
`f(0, s0)` for `s0 in S0`.  Condition (2) and (3) make output and successor
labels well-defined; induction on word length shows exact trace equality up to
`T`.  Thus `N_T <= q`, and Theorem 1 gives `N_T = q`.  Which max-width layer
is chosen does not matter because both directions hold for every nonterminal
max-width layer.  For `q=1`, `q_0=1` so `t*=0` is a nonterminal max-width
layer and the criterion reduces to all situations having the same immediate
output vector. ∎

**Corollary 2a (bit-optimality versus state-optimality).**  The free-clock
persistent-bit optimum is achievable by a time-invariant machine iff
`N_T <= 2^{b_free}` (since `b_stat = b_free` iff `N_T <= 2^{ceil(log2 q)}`).
This is strictly weaker than `N_T = q`: witness
`bit_equal_state_gap_witness` has `q=3`, `N_T=4`, `b_free=b_stat=2` and
falsifies the max-layer congruence.  For `q=1`, `N_T=1` iff every reachable
situation has the same immediate output vector; otherwise the `T`-state chain
gives `N_T = T`.

**Corollary 2b (non-max layers can split a residual class).**  In a `q`-block
partition, situations at a non-max layer that belong to the same residual class
may be assigned to different blocks because those blocks are needed for
different deeper behaviors.  `split_residual_q_achieved` (`q=3,N_T=3`, horizon
3) has states 0 and 1 sharing the layer-2 depth-1 residual (output 0) while
occupying different stationary blocks.  Therefore a characterization in terms
of maps from residual classes at every layer to max-layer classes is false;
the situation-level labelling is required.

## 4. Minimal finite counterexamples and unbounded/tight families

All witness tables are explicit in `witnesses.py` and serialized in
`results.json`.  Every small witness is independently checked by bounded
brute-force enumeration of all labeled Mealy machines with fewer states.

### 4.1 Minimal bit separation `0 -> 1` (`toggle_two_phase`)

Two states `{0,1}`, singleton input `A={0}`, outputs `B={0,1}`, transitions
`0->1->0`, outputs `0` at 0 and `1` at 1, `S0={0}`.

- `T=2`: reachable layers `{0},{1},{0}` are singletons, so `q_t=1` for
  `t=0,1,2` and `b_free=0`.  The unique length-2 output word is `01`; one state
  has a fixed output symbol, so `N_2=2`, `b_stat=1`, `bit_gap=1`,
  `state_gap=1`.  Brute force over all one-state machines finds no valid
  replacement.
- Minimality: `T=1` has no gap by Theorem 1; a one-state source has constant
  immediate output vector at every layer, so `N_T=b_free=0`; `|B|=1` also
  forces a single output symbol and no gap.  Thus horizon 2 and source state
  count 2 are minimal, with singleton input alphabet enough.
- `T=3`: `q=1`, `N_T=2`, `layered_nodes=sum_{t<3} q_t=3`, so
  `q < N_T < layered_nodes`; the wheel `0->1->0` has incompatibilities across
  layers but the suffix `0` at layer 2 is compatible with the root `010`'s
  first step (depth 1), allowing one merge.

### 4.2 Minimal bit separation `1 -> 2` (`branch_hidden_phase`, `single_input_three_state_witness`)

`branch_hidden_phase`: 3 states, `A=B={0,1}`, singleton `S0={0}`, horizon `2`.
State 0 has output vector `(0,1)`, transitions `0->1` on input 0 and `0->2` on
input 1; states 1 and 2 self-loop with output vectors `(0,0)` and `(1,1)`.
Layer class counts `q=[1,2,1]`, `q=2`, `b_free=1`.  The root output vector is
different from both successor vectors, and the successors differ, so no block
merging is possible: `N_2=3`, `b_stat=2`, `bit_gap=1`.

`single_input_three_state_witness`: 3 states `{0,1,2}`, `A={0}`, `B={0,1}`,
outputs `0->0,1->1,2->0`, transitions `0->0,1->0,2->1`, `S0={0,2}`.  Layer
classes `q=[2,2,1]`, `q=2`, `b_free=1`, `N_2=3`, `b_stat=2`.  This shows
`|A|=1` suffices when multiple initial states are allowed.

Minimality: `T=1` has no gap; any source with at most 2 states has the source
itself as a valid stationary replacement with at most 2 states, so `N_T<=2`
and `b_stat<=1`, making a `1->2` bit gap impossible; `|B|=1` cannot create
distinct output vectors.  With a singleton initial state and `|A|=1` every
reachable layer is a singleton situation, so `q_t=1` at every layer and
`q=2` requires `|A|>=2`.  Brute force over all labeled 1- and 2-state
machines (both witnesses) finds no valid replacement.

`branch_hidden_phase` at horizon `T=3` gives `q=[1,2,2,1]`, `q=2`, `N_T=3`,
`layered_nodes=5`: another strict sandwich `2 < 3 < 5`.

### 4.3 State-optimality versus bit-optimality

- `split_residual_q_achieved`: 3 states, `A={0}`, `B={0,1}`, outputs
  `(0,0,1)`, transitions `(0->0,1->2,2->1)`, `S0={0,1,2}`, horizon 3;
  `q=[3,3,2,1]`, `q=3`, `N_3=3`, `b_free=b_stat=2`; max-layer criterion
  holds and the layer-2 residual class `{0,1}` splits across two blocks.
- `bit_equal_state_gap_witness`: 4 states, `A={0}`, `B={0,1,2}`, outputs
  `(0,1,2,0)`, transitions `(0,0,0,1)`, `S0={0,2,3}`, horizon 2;
  `q=[3,2,1]`, `q=3`, `N_2=4`, `b_free=b_stat=2`, `state_gap=1`,
  `bit_gap=0`; max-layer criterion false; brute force over all machines with
  `<=3` states finds no valid replacement.  So free-clock persistent-bit
  optimum is achieved while free-clock state optimum is not.

### 4.4 Unbounded separation and tight bounds

- **Chain family `chain_family(T)`** (`T` states, `A={0}`, `B={0,1}`;
  outputs `0` on states `0..T-2`, `1` on state `T-1`; transitions
  `i -> i+1` and last state self-loops; `S0={0}`).  At horizon `T` every layer
  is a singleton, so `q_t=1` for all `t`, `b_free=0`.  The required output
  word is `0^{T-1}1`; its `T` residual suffixes `0^{k}1` (`k=0..T-1`) are
  pairwise incompatible at the shorter suffix's final position, so `N_T = T`,
  `b_stat = ceil(log2 T)`, `bit_gap = ceil(log2 T)`.  Verified for
  `T=1,2,3,4,5,8,9,16`.  This proves the additive bound
  `b_stat - b_free <= ceil(log2 T)` is tight for every `T`, and the gap is
  unbounded in bits as `T` grows even with `q=1` and one input symbol.
- **Product phase family `product_phase_family(T,q)`** (`T*q` states
  `(t,c)`, singleton input, output `c` for `t<T-1` and `q+c` for `t=T-1`,
  transitions advance phase keeping `c`, last phase self-loops, initial states
  all `(0,c)`).  At horizon `T`, `q_t=q` for `0<=t<T`, so `q=max_t q_t = q`,
  `b_free=ceil(log2 q)`.  All `T*q` residual trees are pairwise incompatible
  (different colors differ immediately; same color at different phases differs
  at the shorter suffix end), so `N_T = T*q` and
  `b_stat = ceil(log2(T*q))`.  Verified for `(T,q)=(2,2),(2,3),(3,2)`.  This
  proves the state bound `N_T <= T*q` is tight and attains state gap
  `(T-1)q`; for `q` a power of two the bit gap is `ceil(log2 T)`.

### 4.5 Explicit table summary

| witness | T | q_t | q | N_T | b_free | b_stat | layered nodes Σ_{t<T}q_t |
|---|---|---|---|---|---|---|---|
| `toggle_two_phase` | 2 | `1,1,1` | 1 | 2 | 0 | 1 | 2 |
| `branch_hidden_phase` | 2 | `1,2,1` | 2 | 3 | 1 | 2 | 3 |
| `single_input_three_state_witness` | 2 | `2,2,1` | 2 | 3 | 1 | 2 | 4 |
| `split_residual_q_achieved` | 3 | `3,3,2,1` | 3 | 3 | 2 | 2 | 8 |
| `bit_equal_state_gap_witness` | 2 | `3,2,1` | 3 | 4 | 2 | 2 | 5 |
| `branch_hidden_phase` | 3 | `1,2,2,1` | 2 | 3 | 1 | 2 | 5 |
| `chain_family(T)` | T | `1,...,1` | 1 | T | 0 | `ceil log2 T` | T |
| `product_phase_family(T,q)` | T | `q,...,q,1` | q | Tq | `ceil log2 q` | `ceil log2(Tq)` | Tq |

## 5. Relation to streaming, OBDD and one-way communication

The Round-5B LB1 equalities hold **per layer** and for the free-clock optimum:

- layer-`t` minimum states = distinct residual rows = one-way deterministic
  message count = reduced time-ordered multi-output OBDD width = `q_t`;
- free-clock persistent bits = `ceil(log2(max_t q_t))`.

For a time-invariant machine, the layer diplomas remain valid lower bounds
(`|U_t| >= q_t`), but the aggregation is different:

1. **OBDD width vs total size.**  The reduced time-ordered multi-output OBDD
   for the horizon-`T` behavior has width `q_t` at layer `t` and total
   nonterminal nodes `Sigma = sum_{t<T} q_t` (plus one terminal node).  The
   upper-bound machine of Theorem 1 is literally the reduced residual DAG with
   level phase stored in the state, so
   `max_t width_t = q <= N_T <= Sigma = total nonterminal OBDD nodes`.
   Cross-level state sharing in a stationary machine can put `N_T` strictly
   between width and total size (`toggle_two_phase` at `T=3`: `1<2<3`;
   `branch_hidden_phase` at `T=3`: `2<3<5`), and phase storage can force
   `N_T > q` (`chain_family`); conversely a stationary state can serve
   several residual classes at a non-max layer (`split_residual_q_achieved`).
   For fixed horizon order, the gap `N_T <= T*q` is at most linear in the
   number of levels, giving the additive `ceil(log2 T)` bit bound.
2. **One-way communication.**  With layer-dependent Alice encoders/decoders
   (free clock), each layer needs `q_t` messages, worst-case `b_free` bits.
   If one fixed finite-state machine/encoder program must serve all layers
   online, its global state set must distinguish all reachable layered
   situations; the tight worst-case count becomes `N_T` (and bits `b_stat`).
   Every fixed-layer one-way lower bound `q_t` still applies, but is not tight
   across layers; `chain_family` shows the unrestricted time-dependent
   protocol can be exponentially smaller in bits than any time-invariant one
   as `T` grows (`0` versus `ceil(log2 T)` bits).
3. **Streaming with a free clock.**  A one-pass deterministic streaming
   algorithm whose transition/output program may depend on the layer index has
   minimum persistent memory `max_t q_t`.  A time-invariant streaming automaton
   has fixed update/output program; its minimum persistent state count is
   `N_T`.  Supplying an explicit `T`-valued clock plus the layered machine
   simulates a stationary machine with at most `T*q` states, i.e. the free
   clock is worth at most `ceil(log2 T)` extra bits of state; the transient
   chain attains exactly that.  If the clock is supplied for free, the two
   models coincide at `q`.
4. **Interpretation.**  `N_T` is the minimum deterministic Mealy state count
   realizing a finite-horizon multi-output behavior from declared initials — a
   stationary/homogeneous branching-program size (equivalently, minimum
   consistent DFA/Mealy states for a finite-depth tree).  Exact minimization is
   a state-merging problem with wildcard transitions at the horizon boundary;
   like incomplete-automaton/don't-care state minimization (Round 4 lane 2;
   Paull–Unger 1959, Pfleeger 1973), merges are not a unique coarsest
   congruence, which is why the characterization is a labelling/congruence
   condition and the implementation uses bounded exact backtracking.  No new
   general lower bound or complexity theorem is claimed.

## 6. Accounting note: persistent state versus shared program

Persistent bits and transition/output program storage are different resources:

- Free-clock layered schedule: persistent state `max_t q_t`; concatenated
  per-layer transition/output tables have `sum_{t<T} q_t * |A|` state-input
  entries (plus output symbols).
- Time-invariant machine: persistent state `N_T`; one transition/output table
  with `N_T * |A|` entries reused at every layer.

Because `N_T <= sum_{t<T} q_t`, the single stationary program has **no more**
state-input entries than the total layered tables, and can be strictly
smaller: for `toggle_two_phase` at `T=3` (`|A|=1`), layered entries `3` vs
stationary `2`; for `branch_hidden_phase` at `T=3` (`|A|=2`), layered entries
`5*2=10` vs stationary `3*2=6`.  Persistent bits point the
other way: `0 < 1`, `1 < 2`.  For `chain_family(T)` both program entry counts
are `T*1`, but persistent bits are `0` vs `ceil(log2 T)`.  Thus there is no
universal total-storage winner without weights, consistent with Round 5's
accounting conclusions; the declarative claims here are only about persistent
state/bits and the stated entry counts.

## 7. Exact bounded search evidence

Driver: `python3 -m experiments.round6_invariant.run_all` (~4.4 s, deterministic,
writes `results.json` and `manifest.json`).  Tests:
`python3 -m pytest -q tests/test_round6_invariant.py` (11 tests, <1 s).

Exhaustive exact scans (all use full enumeration, no sampling):

| family | declarations | horizons | status |
|---|---:|---|---|
| all 2-state, 2-input, 2-output machines, all nonempty `S0` | 768 per horizon | T=1,2,3 | 0 bound/congruence/profile/brute-force violations; mapping criterion checked on all 768 at T=2,3 (0 skipped, 0 mismatch); brute force matches solver; max bit gap 1, max state gap 1 |
| all 3-state, 1-input, 2-output machines, all nonempty `S0` | 1512 per horizon | T=2,3,4 | 0 violations; independent brute force `n<=2` matches solver (source 3-state upper); max bit gap 2, max state gap 2 |
| all 3-state, 2-input, 2-output machines, singleton `S0=(0,)` | 46656 | T=2 | 0 bound/congruence/profile violations; max bit gap 1; 3888 rows `q=2,N=3` |

Total scan rows: **52,728**.  `results.json` records full distributions and
first witness tables per `(bit_gap,state_gap,q,N)`; `manifest.json` records
content and source SHA-256 hashes.  Named witness brute-force minimality
checks (all labeled machines with fewer states, bounded to `<=3` states where
feasible) pass, and all witness constructed machines pass exact trace
verification with exactly `N_T` reachable states.

Known distributions (also in `results.json`):

- 2-state, T=2: `q=1,N=1` 288; `q=1,N=2` 96; `q=2,N=2` 384.
- 2-state, T=3: `q=1,N=1` 288; `q=1,N=2` 48; `q=2,N=2` 432.
- 3-state 1-input, T=2: `(1,1):720`, `(1,2):234`, `(2,2):414`, `(2,3):72`,
  `(3,3):72`.
- 3-state 1-input, T=3: `(1,1):684`, `(1,2):234`, `(1,3):36`, `(2,2):342`,
  `(2,3):144`, `(3,3):72`.
- 3-state 1-input, T=4: `(1,1):684`, `(1,2):198`, `(1,3):72`, `(2,2):342`,
  `(2,3):144`, `(3,3):72`.
- 3-state 2-input singleton, T=2: `(1,1):13608`, `(1,2):9720`, `(2,2):19440`,
  `(2,3):3888`.

The observed scans contain no violation of `q <= N_T <= min(layered_nodes,
source_reach, T*q)` and no mismatch between the solver and the independent
max-layer situation-congruence criterion (checked exhaustively on all 2-state
declarations at T=2,3) or independent brute force (checked on explicit
witnesses and on all 2-state and 3-state 1-input declarations).

## 8. Prior art and scope caveats

- The free-clock side is the Round-3/5 residual-index/one-way/OBDD-width/
  streaming identity (LB1), not re-proved as new here.
- `N_T` is the classical minimum state count of a deterministic Mealy machine
  realizing a finite-horizon behavior tree from named initial states; the
  max-layer congruence characterization, minimal witnesses, exact bound
  `q <= N_T <= T*q`, and additive `ceil(log2 T)` gap specialized to the
  Round-3-5 contextual model are the narrow additions of this lane.
- The wildcard-horizon state-merging problem is non-transitive like
  incomplete-automaton/don't-care minimization (Paull–Unger 1959; Pfleeger
  1973; Round 4 lane 2 closed-cover NP-hardness).  No NP-hardness of the
  exact `N_T` problem is claimed here; the bounded backtracking solver is
  exact only for the declared finite scans and returns exact values for
  individual witnesses.
- All claims are deterministic, total, open-loop, full-input/full-output with
  fixed declared `S0` and fixed horizon `T`.  Partial observation/don't-care,
  feedback, stochastic processes, variable input order (variable-order OBDD),
  and physical/causal implementation cost are outside this lane's claims.

## 9. Open risks / questions

1. **Solver complexity.**  Exact partition search is bounded backtracking on
   the situation graph.  The connection to NP-hard don't-care state
   minimization suggests possible hardness, but no reduction for the layered
   horizon problem is proved here; larger `|S|`, `|A|`, `T` could make exact
   search expensive.
2. **Accounting convention.**  `N_T` counts states reachable within `<=T`
   words; unreachable states and transitions after horizon `T` are free, and
   the terminal layer needs no extra state.  Charging a mandatory sink/clock
   or encoder/initial-map table bits would shift individual numbers by at most
   a constant; comparisons here follow the Round-3-5 persistent-state unit.
3. **Bounded search scope.**  Exhaustive scans cover the listed small families
   only; 3-state 2-input is scanned only at singleton `S0` and T=2.  Proofs
   are general; scans are finite evidence and a sanity check on the solver.
4. **Partial observation / coupled settings.**  If the environment does not
   supply all inputs or observations, or if the replacement is coupled to a
   reactive environment/feedback (Round 4/6 lane 2), the layered residual
   model and hence `N_T` change; this lane does not analyze those.
5. **Variable order / non-oblivious models.**  The OBDD relation is for the
   fixed time order and reduced multi-output OBDD.  Variable-order OBDD
   minimization or non-oblivious branching programs are different problems.
6. **Clock semantics.**  The separation is exactly the cost of not having the
   layer index available.  If `T` is known and supplied as a free clock to the
   replacement, `b_stat` collapses to `b_free`; if the clock is charged as
   state, the `T*q` upper bound and `ceil(log2 T)` additive bound apply.
