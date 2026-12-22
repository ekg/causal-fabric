# Round 8 lane X4 — Cross-model bridge between A, B and C

Owner: lane X4 (`experiments/round8_bridge/`, `tests/test_round8_bridge.py`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  All computations in this lane are
exact integer / Boolean / GF(2) arithmetic over finite tables.  No floating
point, randomness, sampling, wall-clock timing, numerical SVD or asymptotic
extrapolation is used.  Bounded enumerations are exact certificates for the
declared finite instances; they are not proofs of asymptotic statements.

Reproduction from the repository root:

```bash
python3 -m experiments.round8_bridge.run_all
python3 -m pytest -q tests/test_round8_bridge.py
```

The driver writes deterministic `results.json` and `manifest.json` (SHA-256 in
the manifest).  The committed run performs **528,480 exact checks, 0
failures**.  The lane compares the formal models of

* **A — SLP-compressed spacetime prediction** (fixed/input radius-one CA,
  explicit/SLP row, unary/binary `T`, target cell bit);
* **B — Rule-110 reduction / gadget target model** (instance reductions,
  H1/H110-ring, local block simulation/gadget homomorphisms);
* **C — clock-free partial-observation/feedback realization** (time-invariant
  partial interface processes, bus/feedback composition, observation
  projection, cost vector).

The central conclusion is negative about free identifications and positive
about a small number of exact bridges:

1. **Exact embeddings exist** from finite CA block dynamics into C
   (time-invariant interface processes), from a periodic ring CA to the closed
   bus composition of a block region and an exterior feedback environment, and
   from `p`-ring CA dynamics into `pk`-ring dynamics via periodic repetition.
   These preserve trajectories and state/trace semantics exactly.
2. **One-shot prediction is not realization.**  A's target is one output bit
   `w_T[i]` at a supplied horizon; C's validity is an observed-trace equality
   for every allowed environment trace, and its cost is a vector
   (states/bits/entries/events/channels).  Exact witnesses (`rule 51`,
   `rule 102`, event records) show the tasks and units do not identify.
3. **Reduction is not gadget.**  A decision reduction (even a verified small
   CVP→TM→q-ary CA witness) preserves answers only; a local gadget homomorphism
   must commute with local dynamics.  For q=3, block width 2, all 24 injective
   encodings and all 256 ECA rules were checked: a rule injective in a
   neighbour has **0** one-step binary block simulators; a control rule has 36.
   Fixed binary Rule-110 binary-`T` hardness therefore remains conditional on
   H1/H110-ring; this lane does not verify it.

---

## 1. Declared formal models and axes

The machine-readable registry is `models.py` (`AXES`, `MODEL_A`, `MODEL_B`,
`MODEL_C`, `FORBIDDEN_IDENTIFICATIONS`).  `validate_registry()` returns no
declaration errors (checked in `battery_model_registry`, 23 declaration
checks).

### 1.1 Model A: SLP-compressed CA prediction

A prediction instance is `(R, G, i, T)` (or `R` as an 8-bit input) with:

* radius-one binary rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`;
* initial row `w0` of length `N`, given explicitly or by a topological
  binary-concatenation SLP `G` of `g` nodes (terminals included); every point
  query visits at most `g` nodes; `N <= 2^(g-1)`;
* boundary model either periodic ring of length `N` or zero-padded infinite
  line (`w0[j]=0` outside `[0,N-1]`);
* horizon `T` encoded in unary (`1^T`, length `T`) or binary
  (`ceil_log2(T+1)` bits);
* output either one bit `w_T[i]`, the whole row (`N` bits), or a light-cone
  field (`(T+1)^2` cells, `T^2` rule evaluations);
* access model either black-box cell queries or SLP-structure access.

The target question is `poly(g, log N, log T)` for arbitrary-SLP binary-`T`
prediction.  Cost units are not collapsed: SLP node visits, black-box cell
queries, local rule evaluations, input/output bits and memory bits are
separate.

### 1.2 Model B: Rule-110 reduction / gadget target

Model B distinguishes two objects that are often conflated:

* **Decision reduction:** a map from a source instance (circuit, TM, succinct
  circuit, compressed word) to a CA instance `(R, row, i, T)` such that the
  source answer equals the CA prediction.  The map may compute global target
  coordinate `i(t)` and horizon `T(t)` per instance and need not preserve local
  trajectories.
* **Local gadget / block simulation (`local_gadget_homomorphism`,
  `block_simulation`):** a uniform encoding `E` of source configurations into
  binary CA configurations, an update rule `g` and a fixed time dilation `s`
  such that `E` intertwines the source dynamics:
  `F_g^{s} ∘ E = E ∘ F_source` on all admitted configurations.  This is a
  local homomorphism, stronger than an instance reduction.

Hypotheses carried explicitly from Round 7/7B:

* **H1:** the Neary–Woods/Cook Rule-110 reduction is constructible in
  `poly(|M|,|x|,log t)` time and produces a light-cone window described by
  `O(1)` explicitly given periodic blocks plus one explicit seed, with
  repetition counts at most `poly(n)*t` in binary, target/time computable in
  `poly(log t)`, and output correctness.  H1 was **not** verified at
  glider/gadget level in Round 7 or here.
* **H110-ring:** the structural Rule-110 ring simulation needed to lift the
  fixed q-ary universal CA PSPACE/EXPTIME statements to fixed binary Rule 110.

### 1.3 Model C: clock-free partial-observation/feedback realization

As declared in Round 7 (`round7_clockfree_theory`) and Round 7B
(`round7b_observe`): a region is a finite **time-invariant partial
deterministic interface process**

```
P = (Pi, Sigma, S, S0, delta),   delta: S x Sigma ⇀ S,
```

with no layer/time index in `delta`.  A bus over global events `E` and partial
projections `pi_i: E ⇀ Sigma_i` composes components; a global event fires iff
every projecting component enables its local projection (others stutter).
Feedback is event sharing/cyclic wiring on the bus.  Observation is a declared
projection/filter `pi_O` of global or local output events; partial observation
hides or coarsens events without changing the underlying transition graph.
Validity at horizon `h` requires equality of observed traces for every declared
initial state and every allowed environment trace.  Cost is the vector
`(reachable states, ceil log2 states, transition entries, declared/used events,
ports, charged clock/environment source)`, with sensor channels, READ events,
actuator channels, policy bits, horizon ticks and wall-clock durations reported
separately.

*Scope note:* Round 8 C1/C2 lanes may refine the exact partial-observation /
feedback realization theorem.  The bridge statements below are exact with
respect to the declared Round 7/7B interface-process + event-interface model;
the counterexamples are symbolic witnesses and do not depend on any unproven
closure theorem.

---

## 2. Exact bridges and proofs

### 2.1 X4-T1: CA block dynamics embeds in time-invariant interface processes

**Theorem (proved; exact embedding).**  Fix a binary rule `R`, block width `w`
and observation `obs: {0,1}^w -> O` (`endpoints`, one cell, or full block).
Define the partial interface process `I(R,w,obs)` with

* states `X = {0,1}^w` (cell `i` = bit `i`);
* local alphabet `Sigma = {(b,o) : b in {0,1,2,3}, o in obs(X)}`;
* transition `delta_I(x,(b,o)) = block_step(R,w,x,b)` iff `o = obs(x)`,
  undefined otherwise;
* initial set `X` (or any declared subset).

Then `I(R,w,obs)` is a time-invariant interface process, and the identity map
on `X` is an isomorphism between the CA block transition graph with boundary
alphabet `b = 2*L+R` and the open-loop-functional subclass of such interface
processes.  For every initial `x0` and every boundary word
`b_0...b_{T-1}`, the unique enabled interface trace is
`(b_0,obs(x_0))...(b_{T-1},obs(x_{T-1}))`, ending at `x_T`; hence observed
values equal the CA trajectory.  State counts, reachable sets and used
transition entries are preserved (one enabled event per state per boundary
symbol).

*Proof.*  The enabled-event set at `x` is exactly
`{(b,obs(x)) : b in 0..3}` by the definition of `delta_I`; uniqueness of `o`
and determinism of `block_step` give the unique trace.  Induction on `t`
yields the state and output equality.  `I` contains no layer variable, so it is
clock-free.  ∎

**Limits (counterexample to full equivalence).**  This is an embedding of the
open-loop, full-boundary CA dynamics into C's restricted subclass, not an
equivalence of model classes:

* C permits arbitrary partial transitions, hidden/coarsened observations and
  cyclic feedback wiring; the CA block class does not.
* A allows exponentially compressed initial data (e.g. a 40-bit seed plus
  `N=2^40` padding has an 82-node SLP; checked), whereas an interface process
  that stores the full row in its state set would need up to `2^N` states.
  A's one-shot query is polynomial in `g`; C's state cost is not the same
  resource.
* Conversely a one-shot prediction bit can be much cheaper than an observed
  trace: X4-T6's rule-51 witness has 0-bit one-shot prediction but a 2-state /
  1-bit clock-free trace realization.

*Exact checks:* all 256 rules, widths 1 and 2, horizon 2, boundary alphabet
4: 55,296 state/trajectory checks, 0 mismatches; partial-interface embedding
verified for all states and all boundary words (9 additional rules are stored as
`interface_examples` in `results.json` without extra check credit).

### 2.2 X4-T2: periodic ring CA = block region + exterior feedback bus

**Theorem (proved; exact closed-bus isomorphism).**  Let `N = w + m` with
`w >= 2`, `m >= 1`, and a fixed rule `R`.  Let the region process have states
`x in {0,1}^w`, and the environment process have states `q in {0,1}^m`.  Let
the bus events be pairs `(b,e) in {0,1,2,3}^2`, with both projections the
identity.  Define

* region transition on `(b,e)` iff `e = endpoints(x) = 2*x_0 + x_{w-1}`:
  `x -> block_step(R,w,x,b)`;
* environment transition on `(b,e)` iff `b = boundary_pair(q,m) = 2*q_{m-1}+q_0`:
  `q -> exterior_update(R,w,m,e,q)`, where exterior cells use only the block
  endpoint bits `(x_0,x_{w-1})` and their own `q` bits.

Then at every product state `(x,q)` there is exactly one enabled bus event,
namely `(boundary_pair(q,m), endpoints(x))`, and the product next state equals
the decomposition `(x',q')` of the packed global ring update on the `N`-cell
periodic ring, where `x` occupies positions `0..w-1`, `q` positions `w..N-1`.
By induction on the event count, closed product traces are exactly the ring
trajectories; the map `g = x | (q << w)` is a bijection of the `2^(w+m)` global
states.

*Proof.*  For `w >= 2`, the only block cells adjacent to an exterior cell are
cell `0` (left neighbour of ring cell `N-1`) and cell `w-1` (left/right
neighbour of exterior boundary cells), both carried by `e`.  Thus the exterior
update reads no hidden block interior cell, and the ring update splits exactly
into the two component transitions.  `boundary_pair` is precisely the pair of
exterior neighbours of cells `0` and `w-1`.  The unique intersection of enabled
events follows because the region enables all `b` for fixed `e(x)` and the
environment enables all `e` for fixed `b(q)`.  Induction gives state and trace
equality.  ∎

This is an exact bridge from B's ring CA to C's feedback wiring.  Observation
hiding/coarsening is a post-projection of trace labels; it does not alter this
transition isomorphism (X4-T9 witnesses the cost change separately).

*Exact checks:* all 256 rules, `(w,m,h)=(2,1,2)` and `(3,1,1)`: 4,096 + 4,096
state/trace checks, 0 mismatches; direct closed-bus product check for all 256
rules at `(2,1,2)`; cross-check against Round-7 `compose`/`trace_language` on
9 rules (144 checks, 0 mismatches).

### 2.3 X4-T3: periodic repetition homomorphism

**Theorem (proved; equivariant embedding).**  For fixed rule `R`, period `p`
and repeat count `k >= 1`, define `rep_{p,k}(u) = u^k` (concatenate `u` `k`
times) from `{0,1}^p` to `{0,1}^{pk}`.  Then for every `t >= 0`

```
F_{R,pk}^t(rep_{p,k}(u)) = rep_{p,k}(F_{R,p}^t(u)).
```

Equivalently `rep_{p,k}` is an injective homomorphism (equivariant embedding)
of the `p`-cell ring dynamical system into the `pk`-cell ring dynamical system;
its image is the shift-by-`p` fixed subspace, size `2^p` inside `2^{pk}`, not
surjective for `k>1`.  Point predictions repeat: for every position `jp+r`
(`0 <= j < k`, `0 <= r < p`) and every `t`,
`Pred_{R,pk}(rep(u), jp+r, t) = Pred_{R,p}(u, r, t)`.

*Proof.*  For any `j`, the three local neighbours of cells `j`, `j±1` in
`rep(u)` depend only on `(j mod p)` and its neighbours mod `p`; the local rule
is translation invariant.  Induct on `t`: if the current configuration is
`p`-periodic, the next one is `p`-periodic with period block equal to the
`p`-ring update of the block.  Equivalently `F_{R,pk}(rep(u)) =
rep(F_{R,p}(u))`; iterating gives the claim.  Injectivity and image size are
immediate; non-surjectivity for `k>1` follows from the cardinality count or a
non-periodic word.  ∎

**Consequences/counterexamples.**  A purely periodic SLP row collapses to the
`p`-cell ring: for fixed `p` the orbit has at most `2^p` states and arbitrary
binary `T` is predicted by functional-graph cycle jumping in
`O(p 2^p + log T)` time (Round-7 `M5`).  Repetition alone cannot create
exponential workspace for hard computation.  A seed breaks periodicity and
leaves the image of `rep`; H1's seed+periodic-background construction uses
SLP compression of repetition counts plus a nonperiodic seed, not a gadget
homomorphism.

*Exact checks:* all 256 rules, `p in {1,2,3}`, `k=2`, `t<=2`: 62,976
trajectory/prediction checks, 0 mismatches.  Rule-110 ether
`00010011011111` (period 14 block) has orbit `(preperiod, period) = (0, 7)`;
Rule 30 ether has `(51, 1428)`; both within `2^14=16,384`; huge binary
`T=2^20` and `T=2^40+12345` predictions checked by verified cycle jump; wide
3-copy periodic rings match at small `t` (826 checks, 0 mismatches).

### 2.4 X4-T4: instance-invariance bridges within A/B

**Window/line-ring lemma (proved).**  For a ring of width `N`, cell `(i,T)`
depends only on the initial arc `i-T..i+T` mod `N`.  If the arc does not wrap
(`0 <= i-T` and `i+T < N`, implied by `N >= 2T+1` and interior `i`), then ring
prediction equals zero-padded infinite-line prediction; flipping cells outside
the arc leaves the answer unchanged.

*Checks:* all 256 rules, `N<=4`, `T<=2`, all rows/positions: 35,328 nonwrap
comparisons and 150,528 predictions, 0 mismatches; outside-cone flips
`N=5,T=1` all 256 rules: 16,384 checks, 0 mismatches.  Boundary witnesses:
rule 170, `N=3`, row `[1,0,0]`, `T=1`, `i=2`: line 0, ring 1; rule 90, `N=2`,
row `[1,0]`, `T=1`, `i=1`: line 1, ring 0.

**Explicit→SLP reduction (proved).**  The balanced binary parse of an explicit
`N`-bit row is an SLP with at most `2N-1` nodes and depth at most
`ceil_log2(N)+1`; each point query visits at most the depth.  It preserves
`Pred` for every rule/position/horizon.  This is a reduction from explicit-row
instances to SLP-row instances, not an inverse compression of arbitrary SLPs.

*Checks:* all 256 rules, `N<=4`, `T<=2`, all rows/positions: 75,264
prediction checks, 0 mismatches; max observed nodes 5 <= `2*4-1=7`, max depth
3, max query visits 3, no bound violations.  Seed+padding SLP of a 6-bit seed:
`N=2^40` row needs 82 nodes and depth 42; point queries at positions
`0, 5, 6, 2^40-1` return `1,1,0,0` with visits `41,42,40,41`; node growth
`20, 40` for two doublings of `log N` (linear in `log N`).

**Reflection/complement symmetries (proved).**  Define
`r^rev(l,c,h)=r(h,c,l)` and `r^comp(l,c,h)=1-r(1-l,1-c,1-h)`.  Then on every
ring `Pred_{r^rev}(reverse(row), N-1-i, T) = Pred_r(row,i,T)` and
`Pred_{r^comp}(comp(row), i, T) = 1 - Pred_r(row,i,T)`.  Verified with all 256
rules, `N<=4`, `T<=2`: 150,528 symmetry checks, 0 mismatches.

### 2.5 X4-T5: q-ary → binary block-gadget constraints

A **one-step block simulation** of a q-ary radius-one rule `f` by a binary
radius-one rule `g` with block width `b` and injective encoding
`e: {0,...,q-1} -> {0,1}^b` requires, for every symbol triple `(l,c,h)`,

```
e(f(l,c,h)) = F_g^block( e(c); left_bit = last(e(l)), right_bit = first(e(h)) ),
```

because a binary radius-one step can only see the boundary bits of the
neighbouring blocks plus the whole target block.

**Pigeonhole obstruction (proved).**  If `q > 2` and `f` is injective in the
left argument for fixed `(c,h)` (respectively right argument), then no
one-step block simulation exists with `s=1` for any `b` and any injective `e`:
among `q` left symbols, two distinct symbols `l1 != l2` share the last bit of
their codes; with the same `c,h`, the binary window is identical, but
`e(f(l1,c,h)) != e(f(l2,c,h))` because `f(l1,c,h) != f(l2,c,h)` and `e` is
injective.

*Exact exhaustive search:* `q=3`, `b=2`, all 24 injective encodings, all 256
ECA rules, all 27 symbol triples:
* for `f(l,c,h) = (l+1) mod 3`: **0** simulators (165,888 triple evaluations);
* for the degenerate center rule `f(l,c,h) = c`: 36 `(g,e)` pairs, distinct
binary rules `{76, 204, 205}` — positive simulators exist for degenerate rules.
Thus no blanket impossibility is claimed, only the exact obstruction.

**Encoding width and time dilation.**  Injectivity requires `q <= 2^b` (checked
for `(q,b) = (2,1),(3,2),(4,2),(5,3),(8,3)`).  After `s` binary radius-one
steps, a target block can see at most `min(b,s)` bits of each neighbouring
block; if `f` is injective in one neighbour, distinguishing all `q` symbols
requires `2^{min(b,s)} >= q` (necessary, not sufficient).  For `q=3,b=2`,
`s=1` fails (`2^1<3`) and `s=2` passes the necessary condition (`2^2>=3`); for
`q=4,b=2`, `s=1` fails and `s=2` passes; for `q=5,b=3`, `s=1,2` fail and `s=3`
passes.  Hence converting a q-ary universal CA/TM reduction into a fixed
binary radius-one gadget requires real encoding width and time dilation; it is
not a cell relabelling.

### 2.6 X4-T6/X4-T7: what cannot be conflated (exact counterexamples)

#### (a) Fixed rule vs rule in input

* For the 256 ECA, `fixed_8bit_eca` and `rule_in_input_8bit` are the same
  polynomial class: if each fixed rule has a polynomial bound `p_R`, then
  `max_R p_R` is a polynomial and an 8-bit dispatch gives one uniform
  algorithm.  This is a collapse, not a separation; finite rule count prevents
  reading an asymptotic exponent difference from it.
* A q-ary radius-one rule table has `q^3` entries and formatted size
  `q^3 ceil_log2 q` bits; there are `q^(q^3)` rules, requiring at least
  `ceil_log2(q^(q^3))` bits.  Exact table:

  | q | entries | formatted bits | min description bits |
  |---:|---:|---:|---:|
  | 2 | 8 | 8 | 8 |
  | 3 | 27 | 54 | 43 |
  | 4 | 64 | 128 | 128 |
  | 8 | 512 | 1536 | 1536 |

  A fixed 8-bit ECA cannot encode a q≥3 rule table; rule-in-input is a
  distinct axis.  Explicit small CVP→TM→q-ary CA reductions use `q=14`
  (`not1`, table 2,744 entries) and `q=30` (`and2`, table 27,000 entries) and
  match direct circuit evaluation on all 2+4 inputs; these are rule-in-input
  q-ary instances, not fixed binary ECA instances.
* The only fixed binary radius-one universal statements known here are
  Rule-110 unary-`T` P-completeness (cited) and conditional binary-`T`
  PSPACE/EXPTIME statements under H1/H110-ring.  A `q`-ary universal rule is
  a different axis (`fixed_qary_universal`).

#### (b) Unary vs binary `T`

* Unary `1^T` has length `T`; binary has `ceil_log2(T+1)` bits.  Exact
  values: `T=2^20`: 1,048,576 unary bits vs 21 binary bits; `T=2^60`:
  `2^60` vs 61 bits.  With unary `T`, the light cone has `T^2` cells and cone
  simulation is polynomial in input size (`M1`, `M2` in P for every fixed
  rule).  With binary `T`, `T` may be exponential in input length, but binary
  `T` **alone** does not yield hardness: explicit-row `M3` is in PSPACE and
  pure periodic `M5` is in P for fixed period via cycle jumping (X4-T3).
  Crossing to EXPTIME needs both succinct row structure (seed+padding SLP) and
  binary `T`, or a space-efficient simulation (open); see Round 7/7B.
* Hypothetical H1 succinct-lift arithmetic (reproduced, 8 rows `n=1..4`,
  overhead degrees 4 and 6): max `T_CA` bit length 110, max SLP node bound bit
  length 14, explicit-row length bit length exponential versus SLP node bound
  polynomial; all polynomial degree bounds hold.  This is scaling arithmetic
  for the conditional theorem, **not** a verification of H1.

#### (c) Observation vs feedback

All 256 ECA rules, `w=2`, `h=2`, exact minimum fixed sensor channels (crowd
trajectories on all initial states and boundary words; hidden/visible `END`
observation times free-boundary/ring-feedback environment):

| environment / observation | min sensor distribution |
|---|---|
| free, hidden `END` | `{1: 8, 2: 248}` |
| free, visible `END` | `{0: 256}` |
| ring, hidden `END` | `{1: 26, 2: 230}` |
| ring, visible `END` | `{0: 256}` |

* Observation effect (visible vs hidden): lower in 256/256 rules in both
  free and ring environments; equal 0, higher 0.
* Feedback effect (ring vs free): hidden lower 18, equal 238, higher 0;
  visible lower 0, equal 256.
* Interaction: 18 rules have a different feedback effect depending on whether
  `END` is hidden or visible.
* Witness rule 27: hidden free 2 sensors → hidden ring 1 sensor; visible both
  0 sensors.  So cyclic environmental feedback and endpoint visibility are
  distinct axes; hiding events is not wiring feedback.
* Observation quotient witness (rule 30, `w=2,h=2`): identity map gives
  layered class counts `[4,4,4]`, transition entries 32, time-invariant
  classes 4 / entries 16; left-endpoint-only map `(0,0,1,1)` gives layered
  `[4,3,2]` / entries 28 and time-invariant 4 / entries 16; constant map gives
  layered `[1,1,1]` / entries 8 and time-invariant 1 / entries 4.  All
  transition/output/replay errors 0.  Partial observation changes quotient
  tables without changing the transition graph.
* Query events vs sensor channels (rule 102, `w=3,h=2`, hidden `END`, free):
  minimum fixed sensor channels = **1** (mask 1), minimum adaptive READ events
  = **3** (optimal tree 21 nodes / 8 leaves, verified on 128 trajectories,
  0 mismatches).  Cost units are incomparable; adaptivity does not dominate
  channel count and vice versa.

#### (d) Cost units

* **A access units (rule 128, all-ones doubling chain):** at `g=64`,
  `N=2^63`, `T=2^62-1`, `i=2^62`: black-box cell queries `2T+1 = 2^63-1`,
  naive cone rule evaluations `T^2 ~ 2^124` (exact `21267647932558653957237540927630737409`),
  SLP range-query visits **126** (`<= 4g+1=257`), output bit 1.  Same
  prediction, three different units.
* **Affine support depends on binary digits of `T`:** two-term rules
  (60,90,102) have support `2^{popcount(T)}` (T=3→4, 7→8, 15→16); Rule 150
  has support 3 at `T=1,2,4,8,16` and `(4*2^k-(-1)^k)/3` at `T=2^k-1`
  (3→5, 7→11, 15→21).  No cost formula depending only on `log T` or `T`
  magnitude describes both.
* **C state bits vs entries:** Round-6 witnesses: `toggle_two_phase` free 0
  bits vs time-invariant 1 bit, entries 2 vs 2; `split_residual_q_achieved`
  bits 2 vs 2 but layered entries 8 vs stationary 3; `bit_equal_state_gap`
  bits 2 vs 2 but stationary states 4 vs free `q=3`, layered entries 5 vs
  stationary 4.  State count, bits and entries order differently.
* **Rule 51 (width 1, ring, `x0=0`):** observed trace at epochs 0..2 is
  `0,1,0`; the single prediction bit at `T=2` is `0` (and a formula for
  `T mod 2` needs 0 persistent bits if `T` is supplied).  A clock-free
  time-invariant realization of the full trace needs 2 states / 1 bit, while
  the free-clock layered residual has `[1,1,1]` classes / 0 bits.  The task
  (one bit vs trace) and phase accounting are both different.
* **Event units:** rule 1, `w=2`, `x0=0`, horizon 2, hidden `END`: horizon
  ticks 2, physical event count 7, observed events 0; two positive duration
  assignments on the same trace give total wall-clock 7 and 35 with identical
  observed outputs.  Horizon, event count and duration are separate.

### 2.7 X4-T8: reduction vs gadget and H1 status

A decision reduction preserves only the answer bit and may use a global
instance-dependent target/time map.  A gadget homomorphism must satisfy
`E ∘ F_source = F_g^s ∘ E` on local configurations, uniformly in the
instance.  The block-gadget obstruction in X4-T5 shows that converting a
q-ary universal rule into a fixed binary radius-one rule cannot be a simple
cell relabelling: for a full-neighbour-dependent q=3 rule no one-step
simulation exists, and time dilation must satisfy the bandwidth condition.
Whether a fixed binary Rule-110 gadget exists satisfying H1/H110-ring is
**not verified** in this lane or in the Round-7 material (H1 and H110-ring
remain explicit hypotheses).  Therefore:

* the exact bridges proved here are the CA-interface embedding, the ring
  feedback bus isomorphism, the periodic repetition homomorphism, and the
  instance-invariance reductions;
* the CVP/q-ary reduction is an instance reduction only (small cases verified,
  q=14/30, all outputs match); it is not a binary gadget and does not remove
  H1/H110-ring;
* any claim of fixed binary Rule-110 binary-`T` hardness must retain the
  H1/H110-ring condition (status: conjectural hypothesis; conditional lifting
  theorem proved in Round 7/7B).

---

## 3. Exact validation summary

Run command: `python3 -m experiments.round8_bridge.run_all` (~2.8 s in this
worktree).  `results.json` SHA-256 is recorded in `manifest.json`.

| battery | scope / cap | checks | failures |
|---|---|---:|---:|
| `model_registry` | axis values, models, 9 forbidden identifications | 23 | 0 |
| `time_encoding_and_periodic_homomorphism` | unary/binary bits, ether cycles, periodic equivariance 256 rules `p<=3,k=2,t<=2` | 63,823 | 0 |
| `rule_encoding_fixed_vs_input` | ECA 256/8-bit, q-ary table/description bits q=2,3,4,8 | 10 | 0 |
| `explicit_to_slp_reduction` | 256 rules, `N<=4`, `T<=2`; seed+padding up to `2^40` | 75,269 | 0 |
| `window_line_ring_symmetry_bridges` | 256 rules, `N<=4`, `T<=2`, all rows/positions; outside-cone flips `N=5,T=1` | 317,442 | 0 |
| `ca_interface_embedding_and_ring_feedback` | 256 rules `w=1,2,h=2`; ring feedback `(2,1,2)`, `(3,1,1)`, closed bus all 256; Round-7 compose 9 rules | 71,824 | 0 |
| `cost_units_A_and_C` | rule 128 g=10,20,64; affine supports; 3 C cost witnesses; rule 51; rule 102 queries/channels; event units | 47 | 0 |
| `observation_vs_feedback_factorial` | all 256 rules `w=2,h=2` 2×2 hidden/visible × free/ring; rule 30 quotient witness | 12 | 0 |
| `block_gadget_cvp_reduction_and_H1_arithmetic` | q=3,b=2 all 24 encodings ×256 ECA; CVP not1/and2; 8 H1 arithmetic rows | 30 | 0 |
| **total** | | **528,480** | **0** |

The committed `results.json` contains the detailed per-battery records,
including the full model registry, exact witnesses and arithmetic tables.
`tests/test_round8_bridge.py` re-runs the checks and asserts both the summary
figures and the committed manifest hash.

---

## 4. Proof vs conjecture / limitations

### Proved or independently reproduced here

* Formal model/axis registry with explicit forbidden identifications.
* CA-block interface embedding theorem and finite check (X4-T1).
* Periodic ring CA = region+environment feedback bus isomorphism and finite
  checks (X4-T2).
* Periodic repetition homomorphism and pure-periodic cycle collapse checks
  (X4-T3; related Round-7 result independently re-derived).
* Window/line-ring lemma, explicit→SLP reduction, reflection/complement
  symmetries (X4-T4; local proofs and exhaustive small checks).
* q-ary→binary block-simulation pigeonhole obstruction, encoding-width bound,
  time-dilation bandwidth necessary condition; exhaustive q=3,b=2 search (X4-T5).
* Axis-conflation counterexamples: fixed/input rule table scaling and ECA
  collapse; unary/binary `T` arithmetic and periodic collapse; observation vs
  feedback factorial; rule 102 query-vs-channel; cost-unit witnesses in A and
  C; rule 51 prediction-vs-trace; event count/horizon/duration (X4-T6/7).
* Small CVP→q-ary CA reduction outputs match direct evaluation (q=14/30);
  H1 scaling arithmetic (X4-T8).

### Conjectural / not established here

* **H1** (SLP-liftable Neary–Woods/Cook construction) and **H110-ring**
  (fixed binary Rule-110 ring simulation) are not verified; consequently fixed
  binary Rule-110 binary-`T` hardness remains conditional.  This lane proves a
  block-gadget obstruction, not an impossibility of all gadgets or an
  unconditional hardness theorem.
* No claim that all q-ary→binary gadgets require only the stated bandwidth
  condition; the condition is necessary, not sufficient.  No positive gadget
  for any nondegenerate q=3 rule was found in the one-step search.
* No asymptotic complexity class separation is derived from the finite sweeps;
  fixed-rule ECA/input collapses, while parameterized rule alphabets are a
  different family and only table-size arithmetic is given.
* No claim that the exact Round-8 C realization theorem (quotient vs arbitrary
  replacement, general partial observation/feedback) is proved in this lane;
  the C side is the declared Round-7/7B interface model.  If C1/C2 refine the
  definition, the bridge theorems should be restated, but the counterexamples
  (observations, feedback, units) remain valid.

### Scope and negative results preserved

* A's one-shot prediction bit is not a trace realization; rule 51 shows a
  0-bit prediction vs 1-bit time-invariant trace realization.
* Pure periodic SLP rows collapse to p-ring dynamics; binary `T` alone is not
  hardness evidence.
* q-ary rule-in-input is not fixed binary ECA; small CVP reductions use large
  q-ary rule tables and do not establish Rule-110 gadget universality.
* Sensor channels, READ events, SLP visits, black-box queries, rule
  evaluations, state bits, table entries, program bits, horizon ticks and
  wall-clock durations are not interchangeable; all are reported separately.
* Observation hiding/coarsening and feedback wiring are distinct axes; they
  can interact (18/256 rules), so one cannot be used as a proxy for the other.

---

## 5. Open risks / next experiments

1. **H1/H110-ring remains the main open premise.**  A concrete local
   Rule-110 gadget with verified phase/block mapping and target/time formulas
   would settle it; our block-simulation check gives the necessary bandwidth
   constraints and a template for testing candidate gadgets (local commuting
   condition on blocks + target mapping).
2. **Exact C partial-observation/feedback realization theorem.**  Integrate
   Round-8 C1/C2 definitions (quotient vs arbitrary replacement, observation
   equivalence, feedback well-definedness) with the bridge statements; in
   particular check whether observation projections change the allowed
   replacement class in ways not covered by Round-7 trace semantics.
3. **General q-ary→binary gadget search beyond s=1.**  Our search refutes
   one-step simulators for full-left-dependent q=3 rules and proves a
   bandwidth obstruction; finding/refuting s=2 gadgets for specific q-ary
   rules (and checking full ring dynamics, not only local triples) is the
   natural next B2/C integration task.
4. **SLP seed/periodic-block definitions.**  H1's periodic-block plus seed
   decomposition is a sufficient SLP shape; the exact node/depth accounting
   and query costs are verified only for our seed+padding fixture.  A
   different block decomposition can change constants and point-query depths,
   though not the polynomial class.
5. **Independent adversarial replication.**  This lane's exact checks should
   be reproduced by an independent implementation (especially the all-256
   factorial and block-gadget enumeration); we did not use an external
   reference implementation for those counts.
