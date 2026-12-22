# Round 7 lane 1 — Clock-free interaction/interface contextual realization

Owner: lane 1 (clock-free theory), `experiments/round7_clockfree_theory/`,
`tests/test_round7_clockfree_theory.py`.

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every computation in this lane is
exact finite-table or integer arithmetic; bounded enumerations have explicit
caps.  There is no floating point, sampling, randomness, SVD, or asymptotic
extrapolation.

## 0. Answer in one paragraph

A region is a **time-invariant deterministic interface process**: a finite
state set, declared initial states, a finite alphabet of port-events, and a
partial deterministic transition function.  There is no global step index in
the semantics.  Environments are interface processes; closed systems are
**bus compositions** where a global event fires only when every component that
projects it enables its local projection, so blocking and quiescence are local
intersection/emptiness conditions.  Feedback is event wiring on the same bus;
observation is a projection of global traces.  Cost is an explicit vector
(states reachable up to the horizon, persistent bits `ceil log2 N`, transition
entries needed up to the horizon, declared/used interface events, ports, and
any clock source), with any scalar total left to declared weights.

The main exact results are:

1. **Collapse theorem (Theorem A):** on the unclocked open-loop protocol
   (events `A x B`, all inputs offered, all outputs observed) the interface
   model is exactly isomorphic — states, transition entries, initial map,
   behavior — to Round-6 time-invariant Mealy replacement.  Hence the minimum
   interface persistent state count is exactly Round-6 `N_T(R)`, minimum bits
   `b_stat = ceil log2 N_T(R)`, and minimum table entries `N_T(R)|A|`.  The
   unclocked open-loop interface model therefore introduces **no new
   lower-bound invariant**; its new content is compositional semantics
   (environment, feedback, blocking, quiescence, observation) and explicit
   clock accounting.
2. **Recovery theorem (Theorem B):** if a synchronous phase clock is made an
   explicit source process emitting `("phase", t)` for `t = 0..T-1` and the
   region is time-invariant over tagged events `(t, a, b)`, then the minimum
   **region** state count is exactly the Round-3–6 free-clock optimum
   `q = max_{t<T} q_t`, minimum region bits `b_free = ceil log2 q`, and minimum
   region table entries `sum_{t<T} q_t|A|`.  The free-clock cost is recovered
   exactly at the region level; the difference is the charged clock source.
   A minimal acyclic phase source has exactly `T+1` states, `T` transition
   entries, `T` declared phase events and `ceil log2(T+1)` persistent bits.  A
   **bare tick** (one repeated phase-free event) conveys no phase information
   and cannot reduce region states below `N_T(R)`.
3. **Exact cost relations:** `q <= N_T <= sum_{t<T} q_t <= T q`,
   `b_free <= b_stat <= b_free + ceil log2 T`, stationary table entries
   `N_T|A| <= (sum_{t<T} q_t)|A|` layered entries, modular explicit-clock
   bits `b_free + ceil log2(T+1) >= b_stat`, joint explicit-clock states
   `sum_{t<T} q_t + 1 >= N_T`.  Free-clock layered realization and isolated
   time-invariant realization optimize **opposite resources** (state bits vs
   table entries); explicit phase clock recovers the free-clock region vector
   but any charged combination of clock source is componentwise no better than
   the stationary realization, and strictly worse in the clock/table entries.
4. **Minimal finite witnesses:** `toggle_two_phase` at `T=2` gives free 0 bits
   vs stationary 1 bit; `branch_hidden_phase` and
   `single_input_three_state_witness` give 1 vs 2 bits; `chain_family(T)` has
   `q=1`, `N_T=T`, `b_free=0`, `b_stat=ceil log2 T` (tight additive gap);
   `split_residual_q_achieved` has `q=N_T=3` but layered table entries 8 vs
   stationary 3; `bit_equal_state_gap_witness` has equal bit costs 2 vs 2 but
   `N_T=4>q=3` and table entries 4 vs 5.  Bounded exhaustive searches at the
   interface level confirm no smaller interface/phase-region realizations for
   the minimal witnesses.
5. **Acceptance criteria:** candidate realization criteria (RAC1–RAC5) and
   theory-delivery criteria (AC1–AC7) are stated in Section 6 and are
   executable (`acceptance_criteria_report()`); all pass in `results.json`.

---

## 1. Clock-free interface model

### 1.1 Ports, events, interface processes

A **port declaration** is a finite tuple of items `(port_name, direction)` with
direction in `{"in", "out", "internal"}`.  Each port carries a finite message
alphabet; an **event label** is an opaque finite value such as `(port, msg)` or
a compound step event `(a, b)` / `(t, a, b)`.  For the algebra only the finite
event alphabet matters; port metadata is carried and costed separately.

An **interface process** is a tuple

```
P = (Pi, Sigma, S, S0, delta)
```

where `Pi` is the port declaration, `Sigma` is a finite declared local event
alphabet, `S` is a finite nonempty state set, `S0 subseteq S` is a nonempty
initial set, and `delta: S x Sigma -> S` is a **partial deterministic**
transition function.  Define

- enabled events `En_P(s) = {e in Sigma : delta(s,e) defined}`;
- blocked events `B_P(s) = Sigma \ En_P(s)`;
- quiescent states `Q_P = {s in S : En_P(s) = empty}`;
- trace language `Tr(P) = { e_0...e_{k-1} in Sigma* : exists s0 in S0 and path
  s0 --e_0--> s_1 ... --e_{k-1}--> s_k in delta }` (prefix closed);
- for a single initial state `u0`, `Tr(P, u0)` is the same language from `u0`.

**No free clock.**  The transition function is a function of `(state,
event)` only.  There is no layer index, no global time variable, no implicit
"one tick per transition".  The length of a trace is a derived observation, not
a primitive resource.  A synchronous clock, if used, must be an explicit event
source process in the bus (Section 1.5).

### 1.2 Bus composition

A **bus** over components `P_1,...,P_m` is a finite set `E` of global events
and partial **projection maps** `pi_i: E ⇀ Sigma_i` (a global event may be
projected into a component or not; components without a projection stutter).
Every global event must be projected by at least one component.

The composite `P_1 ⊗ ... ⊗ P_m` has

- state set `prod_i S_i`;
- initial set `prod_i S0_i`;
- alphabet `E` (declared global events);
- transition on global event `e`: enabled at vector `(s_1,...,s_m)` iff for
  every `i` with `i` in `dom(e)={i : e in dom pi_i}`, `delta_i(s_i, pi_i(e))`
  is defined; then the next vector changes those coordinates to
  `delta_i(s_i, pi_i(e))` and leaves unprojected coordinates unchanged.

This models synchronous multi-party handshake: a shared event requires all
participating components, local events proceed alone, and total blocking is
partiality.  Names of ports on shared events encode wiring and directions;
composition itself is direction-agnostic event synchronization.

### 1.3 Feedback, observation, blocking, quiescence

- **Feedback/wiring:** connecting an output port of one component to an input
  port of another is sharing the corresponding bus events (identity of event
  labels or a declared wiring bijection).  Cyclic buses are allowed directly;
  no acyclicity condition, no new clock, and no hidden delay is introduced.
- **Observation:** a declared observation is a projection `pi_O : E -> O ∪
  {hidden}`, deleting hidden events or relabelling observable ones:
  `Obs(P; O) = pi_O(Tr(P))`.  Observation of a component is defined by
  projecting the global trace; it never changes the underlying process state.
- **Blocking:** event `e` is blocked at a product state if any projecting
  component blocks its local projection.  Composition is **monotone in
  blocking**: adding components can only remove enabled events.
- **Quiescence:** a state is quiescent if no global event is enabled.  A
  composite can be quiescent while every factor is individually non-quiescent
  (deadlock, Section 2.3).
- **Initial states:** the initial set is the Cartesian product of factor
  initial sets (nondeterminism only from initial choice and from multiple
  enabled events; post-event transitions are deterministic).

### 1.4 Contexts and contextual realization

A **declared context** (environment protocol) is a bus `(E, {pi_i})`, an
environment process `E` (interface process), an observation map `pi_O`, a
horizon `h` (a bound on global events or on a declared progress event), and a
correspondence `rho0: S0^R -> S0^M` from source region initial states to
realization initial states.

A realization `M` (an interface process with the same declared interface) is
**valid in context E up to h** iff for every `s0 in S0^R`,

```
pi_O( Tr_h(M ⊗ E, rho0(s0)) )  =  pi_O( Tr_h(R ⊗ E, s0) )
```

where `Tr_h` denotes traces of length at most `h`.  Requirements can be
per-initial (as in Round 6) or unioned; the declaration must say which.

The **open-loop protocol** is the special case with inputs `A`, outputs `B`,
global events `A x B`, region projection identity, and environment `E_ol(T)`
whose local alphabet is `A`, states `0..T`, initial `0`, transitions
`(t, a) -> t+1` for every `a in A` and `t<T`, quiescent at `T`.  The
environment chooses the input `a` (via its trace language), the region
determines the output `b` by which `(a,b)` event it enables, and the horizon
is `T` steps.  `pi_O` is identity on global events for total observation.

**Environment-relative blocking.**  Under a restricted protocol, a realization
may block an event that the environment never offers on admissible traces; such
blocking is invisible and allowed.  Under the open-loop driver every protocol
event `(a,b)` is offered (its projection is `a` and all `a` are enabled at
every phase `<T`), so blocking any required input or enabling an extra output
is a trace mismatch.  The model therefore makes the Round-6 "total, all-input
open loop" assumption a consequence of the declared environment rather than a
global convention.

### 1.5 Cost vector

Fix a horizon `h` (number of global interaction events; in the open-loop and
phase-clock protocols one global event is one step).  For a process `P` whose
component states are restricted to those reached in the relevant closed bus
system at global lengths `0..h` (for a local process, use its own traces), let

- `R_j` = states reachable by global words of exact length `j`;
- `N_{<=h} = |union_{j<=h} R_j|` (persistent states);
- `b_h = ceil log2 N_{<=h}` (persistent bits; `0` for `N=1`);
- `E_{<h} = sum_{s in union_{j<h} R_j} |En_P(s)|` (transition entries needed
  to produce behavior through step `h-1`; transitions out of layer-`h`-only
  states are unconstrained, matching Round-6 accounting);
- `|Sigma|` declared local alphabet size, `u_h` distinct events used by those
  needed transitions, `#Pi` declared port count.

The **cost vector** is `C_h(P) = (N_{<=h}, b_h, E_{<h}, |Sigma|, u_h, #Pi)`,
plus a separate charged vector for any clock/environment source.  All
comparisons below are componentwise or hold for every declared nonnegative
weight vector `w`; no physical energy or exchange rate is asserted.  In
particular persistent state bits and program table entries are distinct
resources, and both are reported.

---

## 2. Composition theorems (proved)

### Theorem 1 (trace compositionality)

For any bus `(E, {pi_i})` and components `P_i`,

```
Tr( P_1 ⊗ ... ⊗ P_m )
  = { w in E* : for every i, pi_i(w) in Tr(P_i) },
```

where `pi_i(w)` deletes events not projected into `P_i` and maps projected
events to their local labels.  The equality holds truncated to length `<= h`
for every `h`.

**Proof.**  (`=>`) A run of the product from an initial tuple gives, after
restricting to events projected into `i`, a valid run of `P_i` from its
initial state; hence `pi_i(w) in Tr(P_i)`.  (`<=`) Suppose every `pi_i(w)` has
a run in `P_i`.  Fix one initial state for each component from the witnessed
runs (product initial set is the Cartesian product, so these combine).  Prove
by induction on the prefix length `k` that the unique product state after the
first `k` events exists and has `i`-th coordinate equal to the state reached
by `P_i` after `pi_i(w_0...w_{k-1})`.  For the next global event `e`, every
projecting component `P_i` has `pi_i(e)` enabled at that coordinate because
`pi_i(w_0...w_k)` is a trace of `P_i`; components without a projection stutter.
Thus the product transition is defined.  Determinism of `delta_i` makes the
state unique.  QED.

**Corollary 1a (associativity/commutativity):** flattening a nested bus or
permuting component order gives the same trace language (and an isomorphic
product state set).  One-component composition recovers the original trace
language.

**Corollary 1b (observation compositionality):**
`Obs_O(P_1 ⊗ ... ⊗ P_m) = { pi_O(w) : w in E*, pi_i(w) in Tr(P_i) all i }`;
hiding/relabelling commutes with composition.

### Theorem 2 (enabled events, blocking, quiescence)

At a product state `(s_1,...,s_m)`,

```
En_Π(s_1,...,s_m) = { e in E : for every i with e in dom(pi_i),
                      pi_i(e) in En_{P_i}(s_i) }.
```

Consequences:

1. **Monotone blocking:** if `e` is blocked in some projecting component at
   the reached state, it is blocked in the product; adding components can only
   shrink `En_Π` (never enable a blocked local event).
2. **Quiescence criterion:** the product state is quiescent iff the above set
   is empty.  If some factor has `En_{P_i}(s_i) = empty` and `pi_i` projects
   every global event (or that factor's domain covers `E`), the product is
   quiescent.  Conversely, the product can be quiescent although every factor
   has an enabled local event (deadlock: Section 2.3).
3. **Deadlock traces:** a trace `w` is quiescent if `end_states(w)` is
   nonempty and every reached product state is quiescent.

**Proof.**  Direct from the product transition definition: a global event is
enabled exactly when every projected local transition exists.  QED.

### Theorem 3 (trace congruence / substitutivity)

If `P` and `P'` have the same declared interface and
`Tr_h(P, u0) = Tr_h(P', u0')` (same initial correspondence), then for every
bus, every partner collection, and every observation map, replacing `P` by
`P'` leaves observed product traces up to length `h` unchanged.  Hence local
minimization of a component is contextually sound.

**Proof.**  By Theorem 1 the product trace language is determined solely by the
component trace languages (projected to each component).  The observation map
then applies to the same global trace set.  Truncation to `h` depends only on
projections of words of length `<= h`.  QED.

**Remark (limits of trace congruence).**  The congruence is for trace
semantics.  It does not equate branching structure or internal state of
different realizations, and it does not by itself preserve state count; it is
the statement that *behavior* is compositional, while cost is local.

### Theorem 4 (basic cost composition)

Let `P, Q` be interface processes with full state sets `S_P, S_Q` and
reachable counts `N_P, N_Q`, composed over bus `E` with projections
`pi_P, pi_Q`.  For a component and local event write
`cnt_P(e_P) = |{s in S_P : delta_P(s,e_P) defined}|`, and similarly `cnt_Q`.

- Full product state count is `|S_P| |S_Q|`; reachable up to `h` is a subset of
  the Cartesian product of component reachable sets, so
  `N_{P⊗Q} <= N_P N_Q`.
- Persistent bits are subadditive:
  `ceil log2(N_{P⊗Q}) <= ceil log2 N_P + ceil log2 N_Q`.
- **Exact full-table entry formula:**

  ```
  E(P⊗Q) =
      sum_{e projected only to P}  cnt_P(pi_P(e)) * |S_Q|
    + sum_{e projected only to Q}  |S_P| * cnt_Q(pi_Q(e))
    + sum_{e projected to both}    cnt_P(pi_P(e)) * cnt_Q(pi_Q(e)).
  ```

  In particular `E(P⊗Q) <= |E| |S_P| |S_Q|`; and with projection multiplicities
  `m_P = max_{e_P} |{e in E : pi_P(e)=e_P}|` and `m_Q` defined similarly,

  ```
  E(P⊗Q) <= m_P |S_Q| E(P) + m_Q |S_P| E(Q),
  ```

  where `E(P), E(Q)` are full factor table entry counts.  If both projections
  are injective (`m_P=m_Q=1`, in particular identity/shared-event buses), this
  reduces to `E(P⊗Q) <= |S_Q|E(P) + |S_P|E(Q)`.  Many-to-one projections (as
  in the phase-clock bus, where `(t,a,b)` projects to `a` in the environment
  and to `("phase",t)` in the clock) multiply the bound by `m_P, m_Q`; the
  naive injective bound is false in general (witnessed in tests: 1-state `P,Q`
  with 5 global events mapping to the same local events gives 5 product
  entries vs naive bound 2).
- For reachable-restricted entries the same derivation applies with reachable
  state sets in place of `|S_P|, |S_Q|`.
- Declared alphabet is the bus event set; ports are the merged declaration.
- For **disjoint alphabets** (parallel independent product, no shared events,
  projections injective and each global event projected by exactly one
  component) every interleaving of component traces is a product trace, so the
  reachable state set is exactly the product of reachable sets, and for full
  tables `E(P⊗Q) = |S_Q|E(P) + |S_P|E(Q)`.

**Proof.**  State/initial definitions give the product bounds.  For a fixed
global event `e`, the product transition on `e` exists at product state `(s,t)`
iff every projected local transition exists; the number of such states is the
product of the numbers of source states of those local transitions (times
unprojected factor state counts, absent in the two-component formula above
because each event is projected to at least one factor).  Summing over `e`
gives the exact formula.  Assigning each global event to one projecting
component and using `cnt_j <= |S_j|` gives `E(P⊗Q) <= m_P |S_Q|E(P) +
m_Q |S_P|E(Q)`; injective projections have `m=1`.  Disjoint-alphabet equality
follows because enabled events at `(s,t)` are the disjoint union of enabled
events of the two factors and every global event has multiplicity one.  QED.

---

## 3. Collapse theorem: unclocked open loop is Round-6 time-invariant Mealy

### 3.1 Exact embedding

For a finite deterministic Mealy machine `M = (S, A, B, delta, lambda, S0)`,
define `I(M)` as the interface process with:

- states `S`, initial `S0`, ports `req: in (A)`, `resp: out (B)`;
- declared alphabet `A x B`;
- transition `delta((s, (a, b))) = delta_M(s, a)` when `b = lambda_M(s, a)`,
  undefined otherwise.

Thus at `s`, exactly one event `(a, lambda_M(s,a))` is enabled for each input
`a`; events with the wrong output are blocked.  Conversely, if an interface
process `P` on alphabet `A x B` is **open-loop functional** on its reachable
states — exactly one `b` enabled for each `a` at every reached state — define
`M_P` by `lambda(u,a)=b`, `delta_M(u,a)=delta_P(u,(a,b))`.  On reachable
states `I(M_P)` agrees with `P` on all protocol transitions; unreachable
states and non-protocol events do not affect closed traces.

**Bijection lemma.**  On open-loop-functional interface processes with
alphabet `A x B`, `I` and `P |-> M_P` are inverse up to unreachable-state
padding; they preserve state count, initial set, transition-entry count
`|Reach_{<T}| |A|`, and traces under the open-loop driver.  A valid interface
realization of a total deterministic Mealy source `R` at horizon `T` on the
open-loop protocol must be open-loop functional: if at a reached state some
input `a` has zero enabled `(a,b)` events, the required trace is missing; if it
has two with distinct outputs, the environment (which offers all `a` and lets
the region determine `b`) yields an extra observed output trace.  (Extra
non-protocol events cannot fire because the bus has only `A x B`.)

### Theorem A (collapse / exact open-loop minimum)

For every finite deterministic Mealy region `R` and horizon `T >= 1`, on the
unclocked open-loop protocol with total observation:

```
min persistent state count  = N_T(R)          (Round-6 time-invariant optimum)
min persistent bits         = b_stat(R) = ceil log2 N_T(R)
min table entries           = N_T(R) * |A|
min declared alphabet       = |A| * |B|        (full protocol events)
```

and a minimizing realization is `I(M*)` for any Round-6 optimal time-invariant
replacement `M*` (with the same initial map).  Also the full observable
behavior up to `T` is exactly the set of required `(a,b)` traces.

**Proof.**  (Upper bound) `I(M*)` has `N_T` reachable states, at each state
enables `|A|` transitions (one per input), and by induction on word length
matches every source output trace up to `T`; `verify_interface_open_loop`
checks this exactly.  (Lower bound) Let `P` be any valid interface
realization.  By the bijection lemma, `M_P` is a valid time-invariant Mealy
replacement with at most `N_{P}` reachable states, so `N_T(R) <= N_P`.
Every reachable state before `T` must enable at least one event per input
(otherwise a required input trace is missing) so table entries are at least
`|Reach_{<T}(P)| |A| >= N_T |A|`; at most one per input by functionality.
Tracing the same run in `M_P` shows `|Reach_{<T}(P)| >= N_T`: if a valid
replacement had only `k < N_T` states reachable before `T`, redirect every
transition out of layer-`T-1` states into existing states; outputs on all words
of length `<= T` are unchanged (the target state at layer `T` produces no
observed output), yielding a valid time-invariant replacement with `k` states
reachable within `T`, contradicting the definition of `N_T`.  Hence table
entries are at least `N_T |A|`, and the witness machine attains it.  QED.

**Collapse statement.**  For open-loop total observation the unclocked
environment-relative interface model collapses exactly to Round-6
time-invariant Mealy replacement; no new state-count invariant arises.  What
remains genuinely new is (i) composition/feedback/blocking/quiescence/
observation semantics, (ii) the explicit clock accounting and recovery theorem
below, and (iii) the separation of persistent state bits from program table
entries and interface declarations.

---

## 4. Layered/free-clock model and explicit phase-clock recovery

### 4.1 Free-clock layered model (Round 3–6) in this accounting

The Round-3–6 free-clock replacement is a layer-indexed schedule
`L = (U_t, delta_t, lambda_t)_{t<T}` with layer states reachable `Reach_t`
and `|Reach_t| <= q_t`, where `q_t` is the number of distinct residual classes
of reachable source states at layer `t` under continuations of length `T-t`
(`q_T = 1`).  The minimum free-clock persistent state vector is
`q = max_{t<T} q_t`, `b_free = ceil log2 q`.  In the full accounting declared
here its layer-wise program table has `sum_{t<T} |Reach_t| |A|` entries
(minimum `sum_{t<T} q_t |A|`), and its protocol interface is `A x B` at each
layer.  It is **time-varying**; the phase `t` selects a different table.

### 4.2 Explicit phase-clock encoding

Let `Phase_T = {0,...,T-1}`.  Given the minimal layered realization of `R`:

- **Phase source `C_T`:** states `0..T`, initial `0`, alphabet
  `{("phase", t) : t<T}`, transition `(t, ("phase", t)) -> t+1` for `t<T`;
  state `T` is quiescent.
- **Tagged region `P_L`:** states `0..q-1` (a single common universe; class ids
  at layer `t` are `0..q_t-1`).  Declared alphabet `Phase_T x A x B`.  For
  `t<T`, `c<q_t`, and `a in A`, let `b = lambda_t(c,a)` and
  `c' = class_{t+1}(delta_t(c,a))` (for `t=T-1`, `c'=0` is the single terminal
  class); define transition `(c, (t,a,b)) -> c'`.  Initial states are
  `class_0(rho_0(s0))` for source initials.  The region is time-invariant over
  its event labels: the phase is **event data**, not hidden time.
- **Bus:** global events `(t,a,b)`; projections: region identity, clock
  `(t,a,b) |-> ("phase", t)`, open-loop environment `(t,a,b) |-> a`.

The closed product is exactly the layered schedule under the clock sequence
`0,1,...,T-1`.

### Theorem B (explicit-clock recovery, both directions)

For every finite deterministic Mealy region `R` and horizon `T>=1`, with the
tagged phase-clock interface protocol:

1. **Behavior:** the traced behavior of the constructed product from each
   source initial equals the source open-loop behavior for all input words of
   length `<= T`, and all length-`T` runs end quiescent.
2. **Region-state exactness (against the declared fixed-sequence phase
   source `C_T`):** the minimum number of reachable states of any region
   process valid with the explicit phase source `C_T` is exactly `q = max_t
   q_t`; minimum region persistent bits are exactly `b_free`.  The constructed
   region has reachable states `q` (at phase `t<T`: `q_t` states; at the
   terminal phase one state) and layer counts `q_0,...,q_{T-1},1`.  (For a more
   general clock that lets the region's blocking influence which phase fires,
   phase information can migrate between clock and region states; the robust
   invariant then is the joint state lower bound `>= N_T` from Theorem A, not
   region-alone `q`.)
3. **Region program exactness:** the minimum number of region table entries
   needed up to `T` is exactly `sum_{t<T} q_t |A|`.  The constructed region
   attains it (each phase layer `t` contributes `q_t |A|` distinct tagged
   events entries; shared state ids across layers still contribute distinct
   `(t,a,b)` entries).
4. **Clock recovery/cost:** free-clock region vector
   `(q, b_free, sum_{t<T} q_t |A|)` equals explicit-clock region vector
   exactly.  The explicit source is charged separately: minimal acyclic phase
   source has `T+1` states, `T` entries, `T` declared phase events and
   `ceil log2(T+1)` bits (Lemma below).  The explicit-clock region declares a
   larger alphabet `Phase_T x A x B` of size `T|A||B|` versus `|A||B|`; the
   phase dimension is part of the charged clock protocol.

**Proof.**

*Behavior* by induction on step `t`: at phase `t`, the region and clock force
the unique global event `(t,a,lambda_t(c,a))` for the environment's chosen
`a`; the region state is the layer-`t` residual class, which by construction
equals the source residual class evolution, so outputs match for every word
length `<=T`.  The clock reaches state `T` after `T` events, so all length-`T`
runs are quiescent (clock blocks every further event).

*Lower bounds.*  Let `P` be any region valid with the fixed-sequence source
`C_T`.  For any fixed layer `t<T`, the clock state after `t` ticks is the same
`t` for every run.  Suppose two distinct layer-`t` residual classes of `R`
reached by some prefixes would be in the same state `u` of `P` at phase `t`
(after the same clock prefix and suitable input prefixes).  Choose a continuation word
on which the two residual trees differ (within remaining horizon `T-t`).  The
clock provides the same phase sequence to both runs; from the same `P` state
and same event labels the deterministic region produces the same outputs on
that continuation, contradiction.  Thus layer `t` requires at least `q_t`
distinct reachable region states; hence total reachable states `>= max_t q_t
= q` and bits `>= b_free`.  Each reached state at phase `t` must enable at
least the required event `(t,a,source-output)` for every `a` (missing it
breaks a required trace; enabling extra phase-`t` outputs adds a trace and
breaks functionality).  Tagged events for distinct `t` are distinct, so
summing over layers gives at least `sum_{t<T} q_t |A|` entries.  The
construction attains all bounds.

*Clock source lemma.*  Suppose a deterministic interface source has unique
phase-event trace prefixes `(), (τ_0), (τ_0 τ_1), ..., (τ_0...τ_{T-1})` (on
the phase alphabet; i.e. it is a fixed-sequence phase source) and is quiescent
after `τ_{T-1}`.  At the state reached after prefix length `t`, the
set of enabled phase events must be exactly `{τ_t}` for `t<T` (any other
enabled event creates an extra trace) and empty at `t=T`.  These `T+1` enabled
sets are pairwise distinct, so the source has at least `T+1` reachable states.
(If one drops terminal quiescence and allows a periodic source, the cycle must
have length divisible by `T`, giving at least `T` states.)  The construction
`C_T` attains `T+1`; its entries are exactly `T` (one per phase transition),
declared events `T`, bits `ceil log2(T+1)`.  QED.

### Corollary B1 (bare tick carries no phase information)

A **bare tick** source has a single event `τ`, one state with self-loop
`(0,τ)->0`: cost `1` state, `0` bits, `1` entry, `1` event.  Consider a region
`P` over events `("tick", a, b)` interacting with a bare-tick driver.  Erasing
the constant tick coordinate from every trace gives the trace language of a
time-invariant Mealy machine `M_P` with the same reachable states (tick adds
no state-dependent choice; determinism is preserved).  By the collapse lower
bound `P` has at least `N_T(R)` reachable states, and table entries at least
`N_T(R)|A|`.  Conversely the no-clock optimal interface plus a bare tick works.
Thus bare tick cannot reduce region state/entry cost below the stationary
optimum; it adds strictly positive constant clock overhead
(`1` state, `1` entry, `1` event) over no clock.

### 4.3 Joint vs separate accounting for the explicit clock

Two exact ways to charge the explicit clock; both are reported:

- **Modular (separate components):** region vector plus clock vector.
  - State bits separately: `b_free + ceil log2(T+1)`.
  - Table entries: `sum_{t<T} q_t|A| + T`.
  - States: `q + (T+1)`.
  - Declared alphabets: region `T|A||B|`, clock `T` phase events.
- **Joint (product state):** the reachable states of `P_L ⊗ C_T` (ignoring the
  environment, which is a protocol driver) consist of `q_t` states at phase
  `t<T` and exactly one terminal joint state at phase `T`, because at
  `t=T-1` every transition targets class `0`.  Thus
  - joint reachable states `= sum_{t<T} q_t + 1`;
  - joint bits `= ceil log2(sum_{t<T} q_t + 1)`;
  - joint enabled table entries `= sum_{t<T} q_t|A|` (each joint state enables
    one global event per input `a`; the phase/clock coordinate is part of the
    joint state, so the clock's `T` transitions are not separate table entries
    in a monolithic implementation).

These two conventions explain the whole tradeoff: a monolithic phase-clock
implementation is essentially the Round-6 layered residual machine plus a
terminal state; a modular implementation pays the explicit clock source but
keeps the region at the free-clock optimum (`q` states, `b_free` bits).

---

## 5. Exact cost relations, coincidence and difference

### 5.1 Master relations (proved)

Let `R` be a finite deterministic Mealy region, horizon `T>=1`,
`q = max_{t<T} q_t`, `N_T` Round-6 stationary minimum, `b_free = ceil log2 q`,
`b_stat = ceil log2 N_T`, `S = sum_{t<T} q_t` (Round-6 layered nonterminal
nodes).

```
(1)  q <= N_T <= S <= T*q                                  [Round 6 Thm 1]
(2)  b_free <= b_stat <= b_free + ceil log2 T              [Round 6]
(3)  stationary entries N_T|A| <= layered entries S|A|     [N_T <= S]
(4)  modular explicit-clock bits b_free + ceil log2(T+1) >= b_stat
       because b_stat <= b_free + ceil log2 T <= b_free + ceil log2(T+1)
(5)  joint explicit-clock states S + 1 >= N_T              [N_T <= S]
(6)  modular explicit-clock entries S|A| + T >= N_T|A|      [strict: T>=1]
(7)  phase-clock region vector = (q, b_free, S|A|) = free-clock vector
(8)  bare-tick region min = (N_T, b_stat, N_T|A|) = no-clock vector
       plus constant clock cost (1 state, 1 entry, 1 event)
(9)  explicit phase-clock region declares T|A||B| protocol events vs
       |A||B| for unclocked open-loop (T>1 makes the declared phase-tagged
       alphabet strictly larger)
(10) free/phase-clock region states q <= N_T stationary states, but
       free/phase-clock table entries S|A| >= N_T|A| stationary entries.
```

Orientations: **free-clock layered** minimizes state bits (`q <= N_T`) and can
have **larger** table entries (`S >= N_T`); **unclocked stationary**
minimizes table entries (`N_T <= S`) and can have larger state bits
(`b_stat >= b_free`).  **Explicit phase clock** recovers the free-clock
region vector exactly, but pays the clock source; its joint monolithic states
`S+1` and modular separate bits `b_free+ceil log2(T+1)` are both `>=` the
stationary ones, and its entries with clock are strictly `>` stationary.  So
an explicit clock never improves total resources over the stationary machine;
it modularizes phase information and makes the hidden subsidy of the
free-clock model explicit.

### 5.2 Coincidence and strict-difference conditions

- **State counts coincide:** `N_T = q = max_t q_t` iff Round-6's max-layer
  situation congruence holds (Round-6 Theorem 2).  Then stationary and
  free/phase-clock region are both state-optimal; only clock overhead differs.
- **Bits coincide:** `b_stat = b_free` iff `N_T <= 2^{b_free}` (Round-6
  Corollary 2a).  This can hold even when `N_T > q` (e.g.
  `bit_equal_state_gap_witness`: `q=3, N_T=4`, both 2 bits).
- **Table entries coincide:** `N_T|A| = S|A|` iff `N_T = S = sum_{t<T} q_t`.
  Examples: `chain_family(T)` and `product_phase_family(T,q)` have `N_T=S`;
  `split_residual_q_achieved` (`N_T=3, S=8`), `bit_equal_state_gap_witness`
  (`4` vs `5`), and a constant machine (`1` vs `T`) have strict inequality
  favoring stationary entries.
- **All three coincide:** at `T=1`, `N_1=q_0=q=S`, so `b_free=b_stat` and all
  tables coincide; the only difference is the explicit clock/source/interface
  overhead (and even that is a fixed `T=1` source of `2` states/`1` entry/`1`
  event).  Also any machine meeting `N_T=q=S` has all three coincide.
- **Total weighted comparison (free-clock vs stationary):** with nonnegative
  weights `(w_b, w_t, w_i)` on (state bits, table entries, declared interface
  events), stationary beats or ties free-clock layered iff

  ```
  w_b (b_stat - b_free) + w_t |A| (N_T - S) + w_i (|A||B| - |A||B|) <= 0
  ```

  i.e. `w_b (b_stat-b_free) <= w_t |A| (S - N_T)` (interface term cancels for
  the same `A x B` protocol).  If `b_stat=b_free` and `N_T=S`, the weighted
  state-bit/entry totals tie (raw state counts may still differ); if
  `b_stat>b_free` and `N_T=S` (chain/product phase), stationary has no table
  advantage and is strictly worse in bits, so free-clock wins for any positive
  `w_b`; if `b_stat=b_free` and `N_T<S` (bit-equal/state-gap witness),
  stationary has strictly fewer entries and ties in bits, so stationary wins
  for any positive `w_t`.  The sign of the weighted difference
  is exactly the declared accounting tradeoff, not a universal scalar order.
- **Weights against explicit clock:** for any positive clock weight, modular or
  joint explicit clock is never better than stationary in states/bits/entries
  by (4)–(6), and the region alone only equals free-clock; explicit clock is
  therefore valuable only if modularity/interface separation is itself the
  requirement (e.g., isolating the clock source, reusing one region program
  table across phases with tagged events).

### 5.3 Exact witness table

All values are exact from `results.json` (`witness_reports`).  `A` is
`n_inputs`; entries in `phase region`/`clock` are closed-system table entries;
`joint states` is the monolithic `P_L ⊗ C_T` reachable state count.

| machine | T | q | N_T | b_free | b_stat | S=sum q_t | phase region states/entries | clock states/entries | joint states | bits coincide | states coincide | tables coincide |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| toggle_two_phase | 2 | 1 | 2 | 0 | 1 | 2 | 1 / 2 | 3 / 2 | 3 | no | no | yes |
| toggle_two_phase | 3 | 1 | 2 | 0 | 1 | 3 | 1 / 3 | 4 / 3 | 4 | no | no | no |
| branch_hidden_phase | 2 | 2 | 3 | 1 | 2 | 3 | 2 / 6 | 3 / 2 | 4 | no | no | yes |
| branch_hidden_phase | 3 | 2 | 3 | 1 | 2 | 5 | 2 / 10 | 4 / 3 | 6 | no | no | no |
| single_input_three_state_witness | 2 | 2 | 3 | 1 | 2 | 4 | 2 / 4 | 3 / 2 | 5 | no | no | no |
| split_residual_q_achieved | 3 | 3 | 3 | 2 | 2 | 8 | 3 / 8 | 4 / 3 | 9 | yes | yes | no |
| bit_equal_state_gap_witness | 2 | 3 | 4 | 2 | 2 | 5 | 3 / 5 | 3 / 2 | 6 | yes | no | no |
| chain_T1 | 1 | 1 | 1 | 0 | 0 | 1 | 1 / 1 | 2 / 1 | 2 | yes | yes | yes |
| chain_T2 | 2 | 1 | 2 | 0 | 1 | 2 | 1 / 2 | 3 / 2 | 3 | no | no | yes |
| chain_T5 | 5 | 1 | 5 | 0 | 3 | 5 | 1 / 5 | 6 / 5 | 6 | no | no | yes |
| chain_T8 | 8 | 1 | 8 | 0 | 3 | 8 | 1 / 8 | 9 / 8 | 9 | no | no | yes |
| chain_T16 | 16 | 1 | 16 | 0 | 4 | 16 | 1 / 16 | 17 / 16 | 17 | no | no | yes |
| product_phase_T2_q2 | 2 | 2 | 4 | 1 | 2 | 4 | 2 / 4 | 3 / 2 | 5 | no | no | yes |
| product_phase_T2_q3 | 2 | 3 | 6 | 2 | 3 | 6 | 3 / 6 | 3 / 2 | 7 | no | no | yes |
| product_phase_T3_q2 | 3 | 2 | 6 | 1 | 3 | 6 | 2 / 6 | 4 / 3 | 7 | no | no | yes |

Phase region table entries equal `S * n_inputs` exactly: `branch` has
`n_inputs=2` (`3*2=6` at `T=2`, `5*2=10` at `T=3`); all other listed witnesses
have `n_inputs=1`, so `toggle` gives `S=2,3`; `single_input` gives `4`;
`split_residual` gives `8`; `bit_equal` gives `5`; `chain_T` gives `T`;
`product_phase` gives `S`.  The clock columns are exact for the acyclic phase
source (`T+1` states, `T` entries).

Bounded minimality facts:

- `toggle_two_phase`, `T=2`: free `b=0` vs stationary `b=1`; direct exhaustive
  search over all `1`-state interface processes on `A x B` (4 processes) finds
  none valid; no 1-state phase-clocked region exists for the branch outcome (see
  next); `T=1` gives no gap (Round 6).
- `branch_hidden_phase` `T=2`: `q=2, N_T=3`, bits `1 -> 2`; direct exhaustive
  search over all `<=2`-state interface processes (6,561 deterministic partial
  tables on 4 events; 81 for `single_input`) finds none valid; exhaustive
  search over 1-state tagged phase regions (256 tables for branch, 16 for
  `single_input`) finds none valid; construction attains `q=2`.
- `split_residual_q_achieved` `T=3`: `q=N_T=3` (state counts and 2-bit costs
  coincide) yet `S=8`, so stationary entries 3 vs layered 8; joint explicit
  clock has 9 states vs stationary 3, showing that even when free-clock state
  optimum is achieved, the layered schedule is not entry-optimal.
- `bit_equal_state_gap_witness` `T=2`: `q=3, N_T=4`, both 2 bits, but states
  differ and stationary entries 4 vs layered 5; bit-optimality is strictly
  weaker than state-optimality.
- `chain_family(T)`: `q=1`, `b_free=0`, `N_T=T`, `b_stat=ceil log2 T`; `N_T=S`
  so table entries coincide; tight additive bit gap attained for every
  `T=1..16` checked; `product_phase_family(T,q)` has `N_T=Tq=S`, so state
  counts/bits strictly differ while table entries coincide.

### 5.4 Bounded exact validation summary

From `results.json` / `manifest.json`:

- **18 witness cases** (all relations true): toggle `T=2,3`; branch `T=2,3`;
  single-input `T=2`; split-residual `T=3`; bit-equal `T=2`; chain `T=1,2,3,
  4,5,8,9,16`; product phase `(2,2),(2,3),(3,2)`.
- **Explicit phase-clock system**: every witness closed-loop trace set equals
  the required open-loop trace set per source initial; phase sequence is
  `0..k-1`; all length-`T` runs quiescent.
- **Unclocked open-loop system**: every optimal Round-6 witness embeds and
  verifies per initial; region cost equals `(N_T, b_stat, N_T|A|)`.
- **Exhaustive two-state one-input scan** `(2 states, |A|=1, |B|=2, all nonempty
  S0)`: 48 rows at `T=2` and 48 at `T=3`, all recovery relations and exact
  identities hold.  At `T=2`: 32 rows `N=1=q`, 8 rows `N=2,q=1` (bit gap 1),
  8 rows `N=2,q=2`; at `T=3`: same `q,N` counts; `N=S` holds for the 8 rows with `N=2,q=1` at
  `T=2` and for no row at `T=3` (there `S=T` for `q=1` and `S>=2` for `q=2`,
  while `N<=2`).
- **Compositionality bounded checks:** 195 composition checks over all 1-state
  and 2-state partial processes on a 2-event alphabet against 5 fixed partners
  under shared-identity, local/shared and many-to-one projection buses; 462
  enabled-formula comparisons; 0 mismatches; blocking monotonicity 0 failures.
  Associativity/commutativity/observation commutation checked on 3-component
  bounded example (55 traces each at max length 4); deadlock/handshake feedback
  and trace-congruence substitution checks pass.
- **Phase source bounded checks:** exact path case split over all sequences for
  `T=2` (`5` sequences for `<=2` states) and `T=3` (`36` sequences for `<=3`
  states) finds no source with fewer than `T+1` states; explicit construction
  attains `T+1`, `ceil log2(T+1)` bits, `T` entries/events for `T=2,3,4`.
- **Phase-region and interface minimality bounded checks:** direct exhaustive
  search at the interface level and tagged phase-region level as above; all
  pass.

---

## 6. Acceptance criteria

### 6.1 Realization acceptance criteria (RAC)

A candidate interface realization `M` in declared context `(E, pi_i, E, pi_O,
h, rho0)` is accepted iff:

- **RAC1 (interface compatibility):** declared ports/event alphabets match the
  context projections and observation map; `rho0` maps every source initial to
  a declared initial state of `M`.
- **RAC2 (trace validity):** for every source initial `s0`, observed traces of
  `M ⊗ E` from `rho0(s0)` up to horizon `h` equal observed traces of `R ⊗ E`
  from `s0`; no missing required traces (blocking of offered events), no extra
  traces (extra enabled outputs), exact observation projection.
- **RAC3 (no hidden clock/phase):** no transition depends on an undeclared
  global step index; any synchronous phase is carried by declared events and
  supplied by an included source process.
- **RAC4 (quiescence/termination):** at horizon completion the declared
  environment/clock component is quiescent and all maximal length-`h` runs end
  in quiescent product states; blocking outside the offered/observed interface
  is explicitly reported.
- **RAC5 (cost declaration):** cost vector declared with horizon, reachability
  closure convention, persistent states/bits (`ceil log2`), table entries
  needed up to horizon, declared and used event counts, ports, and any charged
  clock/environment source; no omitted resource is claimed free.

These criteria are used by the verification functions
(`verify_interface_open_loop`, `phase_clock_system`,
`unclocked_system_from_candidate`) and checked in tests.

### 6.2 Theory-delivery acceptance criteria (AC)

- **AC1 Definitions complete:** process, bus composition, observation,
  feedback, blocking, quiescence, initial states, cost vector, explicit clock
  source defined.  **Satisfied** (`core.py`, Sections 1–4).
- **AC2 Composition theorems:** trace compositionality, enabled/blocking/
  quiescence formulas, associativity/commutativity, observation compatibility,
  trace congruence; proved and bounded-exact-checked.  **Satisfied**
  (Theorems 1–4; 195 composition checks + 462 enabled formula checks).
- **AC3 Collapse theorem exact:** unclocked open-loop interface is isomorphic
  to Round-6 time-invariant Mealy replacement; min states `N_T`, bits
  `b_stat`, entries `N_T|A|`.  **Satisfied** (Theorem A; 18 witness cases and
  96 scan rows).
- **AC4 Recovery and cost relation:** explicit phase clock recovers free-clock
  region optima `(q, b_free, S|A|)` exactly; charged clock source cost exact;
  bare tick cannot beat stationary; all relations and coincidence conditions
  proved and checked.  **Satisfied** (Theorem B, Section 5, phase source and
  adversarial checks).
- **AC5 Minimal finite witnesses:** exact minimal witnesses for free vs
  stationary cost difference, program-entry difference, and coincidence
  conditions, with bounded exhaustive minimality checks.  **Satisfied**
  (Section 5.3, `minimal_witness_checks`).
- **AC6 Bounded exact only:** all computations exact finite tables/integer
  arithmetic with explicit bounded enumeration caps; no float/randomness/
  asymptotics.  **Satisfied** (source audit of `core.py`/`checks.py`; all
  generators are finite `itertools.product` over declared bounds).
- **AC7 Reproducibility/reporting:** `notes.md`, `claims.tsv`, tests,
  `results.json`, `manifest.json` with hashes; branch/commit reported.
  **Satisfied** (`run_all.py`, `manifest.json`, tests).

`acceptance_criteria_report()` returns all AC statuses and `all_satisfied` in
`results.json`; tests assert it.

---

## 7. Relation to Rounds 3–6, strongest objection, adversarial limits

### 7.1 Exact relation to prior rounds

- **Round 3–5 free-clock/layered model:** the layer-specific schedule is a
  time-varying transducer whose layer index is supplied externally at zero
  cost.  In the interface model it is exactly the **explicit phase-clock
  region** with the clock source and phase-tagged protocol uncharged; the
  region state bits `b_free`, layer tables `S|A|`, initial map and behavior
  match.  The prior persistent-bit figure `b_free` therefore equals the
  explicit-clock region figure, while the clock's phase information and table
  selection are a hidden subsidy (charged source: `T+1` states/`T` entries/`T`
  events/`ceil log2(T+1)` bits).
- **Round 6 time-invariant model:** exactly the **unclocked open-loop
  interface model** by Theorem A; `N_T`, `b_stat`, `N_T|A|` carry over with
  proof, and the Round-6 gap `ceil log2 T` is exactly the phase information
  the free clock supplies without charge (or that a monolithic machine stores
  in `N_T <= S` states).
- **Round 6 partial/feedback models:** the interface model subsumes output
  feedback directly (feedback = shared events); the Round-6 coupled semantics
  is a restricted environment whose input choice depends on previous outputs.
  This lane defines the semantics and proves compositionality/substitutivity;
  exact feedback-witness replication belongs to lane 2.  Partial observation
  is represented by a non-injective observation map; trace validity uses the
  observed projection.  No claim here extends exact numbers to partial
  observation without repeating lane-2 analysis.
- **Round-5B lower-bound hierarchy:** the unclocked open-loop collapse says
  the interface model adds no new lower bound; Round-5B equality chain applies
  to the stationary interface model unchanged.  The new exact separation is
  resource-wise (state bits vs table entries vs clock source), not a new
  invariant.

### 7.2 Strongest objection: this collapses to time-invariant Mealy machines

**Objection:** "You have just renamed a Mealy machine plus a driver; there is
no new theory."  **Response (partly conceded):** For the unclocked open-loop
case this is exactly true — Theorem A is a collapse, not a new lower bound.
What does not collapse:

1. **Compositional interface semantics:** environments, feedback, blocking,
   quiescence and observation are not part of the Round-6 Mealy model; the bus
   trace-composition/congruence theorems make contextual minimization local and
   statement-explicit.
2. **Clock accounting:** the free-clock model is not a time-invariant machine;
   the explicit phase-clock construction identifies exactly what information
   the free clock carries, proves exact region recovery, and prices the clock
   source (`T+1` states, `T` entries, `T` events, `ceil log2(T+1)` bits).
3. **Resource non-comparability:** state bits and table entries move in
   opposite directions between stationary and layered schedules; the previous
   rounds' persistent-bit-only accounting hid this (witnesses `split_residual`
   3 vs 8 entries at equal states/bits, and constant machine `1` vs `T` entries
   at equal state bits).  The exact crossover condition makes the dependence on
   declared weights explicit.
4. **Bare-tick vs phase clock distinction:** a synchronous clock event is only
   useful if it carries phase information; we prove the distinction and its
   cost rather than assuming any tick is a clock.

### 7.3 Adversarial accounting checks

- If only persistent state bits are charged (Round 3–5 convention), free clock
  and explicit-clock region look equally optimal (`b_free`) and stationary can
  look worse (`b_stat`); but the clock source, whether modular or monolithic,
  pays extra states/entries/bits and the free clock is a subsidy.
- If table entries are charged, stationary `N_T|A|` is never worse than
  layered `S|A|`; examples with strict advantage (`split_residual`, `bit_equal`,
  constant machines) show the ordering can reverse relative to state bits.
- If the phase-tagged protocol alphabet is charged, the phase clock region
  declares `T|A||B|` events vs `|A||B|` unclocked (`T>1` strictly larger);
  used-event counts are reported separately and can be smaller than declared.
- If the clock's terminal state is dropped or the clock is cyclic, its cost
  shifts (`T` vs `T+1` states; bits accordingly); our acyclic quiescent source
  is one declared convention, and the lemma states both.  Joint product
  accounting adds a terminal joint state (`S+1` vs `S`); without it the
  monolithic phase-clock count is `S`, still `>= N_T`.
- If environment cost is charged or the environment is restricted, totals
  change; environment is protocol/context and excluded from region cost, but
  its process is always declared explicitly (`E_ol(T)` has `T+1` states, etc.)
  and reported.
- No claim is made that these bit counts are physical energy or universal
  complexity; all are exact accounting under declared weights.

### 7.4 Limits and open risks

1. **Lean formalization** of the core lemmas (trace compositionality, collapse,
   recovery, clock-source lower bound) is not in this lane (lane 3 owns
   `proofs/lean/Round7.lean`); the statements here are written to be
   formalizable with finite maps/lists and `Finset` cardinality.
2. **General environments/protocols:** the exact minimization theorems are
   proved for the open-loop total protocol and explicit phase clock.  General
   environment-relative contextual minimization is defined but not solved in
   closed form; restricted-environment blocking can make smaller realizations
   valid, and exact minima would require bounded enumeration or a separate
   theory (lane 2).
3. **Table-entry minimization for arbitrary interface realizations:** we proved
   exact `N_T|A|` / `S|A|` for the declared functional open-loop and phase
   protocol classes.  For general partial/restricted protocols, entry
   minimization can trade off against blocking and is not claimed.
4. **Used-event/interface alphabet optimization:** we report declared protocol
   alphabet and used-event counts; we did not solve minimal alphabet declaration
   beyond the exact constructions and strict `T>1` comparison for the declared
   phase-tagged protocol.
5. **Partial observation/feedback quantitative extension:** semantics and
   compositionality hold, but exact cost separations for partial observation
   and feedback are left to lane 2 / future work; Round-6 feedback witnesses
   were not re-minimized in this lane.  Also, if a clock is allowed to choose
   phases depending on region blocking (rather than being the fixed-sequence
   source `C_T`), region-alone state cost can trade against clock state; only
   the joint `>= N_T` bound is claimed in that generality.
6. **Infinite/streaming behavior:** all results are finite-horizon; the
   clock-source lemma and cost definitions use a finite horizon `T`.  Infinite
   traces / eventual behavior need a separate compactness/limit treatment.
7. **Small exhaustive bounds:** brute-force minimality checks are bounded
   (`<=1`/`<=2` states for interface, `<=1` state for phase region, clock path
   split `T=2,3`); the general minimality statements are proved mathematically,
   not inferred from bounded searches.

---

## 8. Reproduction

From the repository root:

```
python -m experiments.round7_clockfree_theory.run_all
python -m pytest tests/test_round7_clockfree_theory.py -q
```

`run_all.py` rewrites `results.json` and `manifest.json` (source hashes and
check counters) deterministically.  Exact witness and check outputs are in
`experiments/round7_clockfree_theory/results.json`; claims are in
`experiments/round7_clockfree_theory/claims.tsv`.
