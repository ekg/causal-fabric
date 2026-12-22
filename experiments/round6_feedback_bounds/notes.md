# Round 6 lane 2 — Lower-bound chain under partial observation and output feedback

Scope owner: Round 6 lane 2 (`experiments/round6_feedback_bounds/`,
`tests/test_round6_feedback_bounds.py`).  All evidence is exact finite tables,
integer arithmetic, GF(2)-free bitmask graph search, or exhaustive rollout
verification.  No floating point, SVD, randomness, or asymptotic extrapolation
is used.

Files owned by this lane:

- `experiments/round6_feedback_bounds/core.py` — declared models, literal
  residual profiles, exact clique cover/coloring, exact horizon-1/2 arbitrary
  layered replacement solver, output-feedback coupled/prescribed trajectory and
  replacement search, bounded exhaustive scans.
- `experiments/round6_feedback_bounds/witnesses.py` — named witnesses P-W1,
  P-W2, FB-W1, FB-W2, FB-W3, exact reports and initial-set/schedule
  sensitivity tables.
- `experiments/round6_feedback_bounds/run_all.py` — deterministic driver
  writing `results.json` and `manifest.json`.
- `experiments/round6_feedback_bounds/claims.tsv` — claim ledger.
- `tests/test_round6_feedback_bounds.py` — exact test suite (8 tests).

Reproduction from repository root:

```bash
python3 -m experiments.round6_feedback_bounds.run_all
python3 -m pytest -q tests/test_round6_feedback_bounds.py
```

Driver runtime is ~7.9 s and the test suite ~14 s on the development machine.
`results.json` is deterministic; SHA-256 at this round:
`2b6bde7ab53654e5130a2b37bac69ba052f9160f446ec5be7e512ffb38d27b44`.

---

## 1. Declared models, feedback semantics, initial sets, cost units

### 1.1 Open-loop total / partial-observation model (finite horizon, free clock)

- **Region:** total deterministic Mealy machine
  `R = (S, A, B, delta, lambda, S0)` with nonempty declared initial set `S0`.
- **Horizon:** `T >= 0`; reachable layers `S_t = delta(S0, A^t)`.
- **Observation schedule:** declared maps `mu_t: B -> O_t U {DC}` for
  `t = 0..T-1`.  `DC` is a free don't-care symbol: a replacement's observed
  symbol at that step imposes no constraint.  All non-DC values are observed
  labels.  **Full raw-output observation** means every `mu_t` is injective on
  `B` with no `DC` (so `B` may be identified with `O_t`).  **Total observed
  behavior** means no `DC` occurs even if `mu_t` is non-injective (outputs are
  coarsened to observed labels); **input restriction** is the same model on a
  restricted input alphabet.  Our witnesses use time-dependent schedules
  because a step-0 hidden raw output and a step-1 observed output are the
  smallest way to express the separation.
- **Partial observed residual:** for `s in S_t` and continuation word
  `u in A^(T-t)`, the tuple of symbols
  `P_{s,t}(u) = (mu_{t+j}(lambda(s_j,u_j)))_{j < T-t}` with `s_0 = s`.
- **Literal equality quotient:** `q_t = # distinct functions P_{s,t}`;
  `Q_lit = ceil(log2(max_t q_t))`.  This is the direct partial-spec analogue of
  the Round-5 contextual quotient (equality of residuals, DC treated as a
  third symbol).
- **Compatibility:** rows `s, s'` are compatible iff for every continuation
  word `u` and position `j`, their symbols at `j` are not both specified and
  different.  Let `chi_t` be the minimum number of pairwise-compatible classes
  covering `S_t` (equivalently the chromatic number of the incompatibility
  graph; overlapping cliques never reduce the number below a clique partition
  because each vertex can be assigned to one containing clique).  Let
  `D_ow = ceil(log2(max_t chi_t))`.
- **One-way deterministic communication (partial table):** Alice holds a
  reachable state `s in S_t` and sends one fixed-length message; Bob holds a
  continuation word `u` and must output a total observed trace agreeing with
  every row assigned to that message at all specified positions.  Minimum
  messages = `chi_t`; proof in §2.
- **Arbitrary layered replacement:** finite state sets `U_0..U_T`, initial map
  `rho_0: S0 -> U_0`, transitions `delta_t: U_t x A -> U_{t+1}`, raw outputs
  `lambda_t: U_t x A -> B`.  Valid iff for every `s0 in S0` and every input
  word of length `T`, every specified observed symbol of `R` equals the
  observed symbol `mu_t(lambda_t(u_t,a_t))` of the replacement.  Occurrence
  splitting is allowed: the same source state may occur in several replacement
  states at a layer.  We only count **reachable** replacement states in the
  union of rollouts over all `s0 in S0` and words in `A^T`.
  `C_arb = ceil(log2(min_U max_t |U_t|))`; profile = reachable state counts per
  layer (terminal layer `T` has one state with empty residual).
- **Partial OBDD:** (i) literal partial OBDD treats `DC` as an output symbol;
  (ii) completion OBDD minimizes reduced time-ordered multi-output OBDD width
  over all total completions of the specification.  Streaming memory is the
  minimum free-clock deterministic one-pass completion machine.

### 1.2 Output-feedback model (coupled and prescribed semantics)

- **Environment:** deterministic Moore-style `E = (Q, omega, Phi, Q0)` with
  nonempty declared initial set `Q0`; `omega: Q -> A` emits the current input,
  `Phi: Q x B -> Q` updates the environment from a **raw interface output**
  `B`.
- **Coupled (true output-feedback) rollout:** for each initial pair
  `(s0, q0) in S0 x Q0`, the replacement starts at `rho_0(s0)` and the
  environment at `q0`; at step `t`:
  `a_t = omega(q_t)`, `b^U_t = lambda^U_t(u_t,a_t)`,
  `b^R_t = lambda_R(s_t,a_t)`, external observation is `mu_t(b^U_t)` and must
  equal `mu_t(b^R_t)` whenever the latter is specified; region state advances
  by `R` on `a_t`; environment advances by `q_{t+1} = Phi(q_t, b^U_t)` using
  the **replacement's** raw output.  This is the key difference from the
  prescribed relaxation.
- **Prescribed-trajectory relaxation:** the inputs and environment states are
  fixed to the trajectories of the product `R x E` (environment updated by
  `b^R_t`); the replacement must match observations along those fixed paths
  and its raw output does not steer the environment.
- **Initial sets:** every witness states both `S0` and `Q0`; validity is
  quantified over the full product `S0 x Q0`.  The replacement observes only
  the input history, not the environment state or the region initial state.
  Sensitivity tables vary all nonempty `S0` and `Q0` subsets of the declared
  finite sets.
- **Feedback residual paths (prescribed table):** for each pair `(s,q)`
  reachable in `R x E` at layer `t`, the future input word `w_{s,q}` and
  observed symbol tuple `y_{s,q}` generated by `R x E`.  The associated partial
  constraint function on continuation words `u of length T-t` constrains the
  output symbols along the common prefix of `u` and `w_{s,q}` and is `DC`
  after the first input divergence.  Compatibility is agreement on common
  input prefixes (no specified conflict); `chi_t^fb` is its clique cover
  number and `D_fb = ceil(log2(max_t chi_t^fb))`.  The literal path index
  counts distinct partial constraint functions (`Q_fb`).
- **Coupled cost:** `C_arb^fb` is the minimum persistent bits over layered
  replacements valid in the coupled semantics (search bounded to horizon <= 2
  and declared nominal state caps; see §6).

---

## 2. Partial observation / free don't-care: exact inequalities and proofs

**Theorem P1 (partial-observation split).** In the finite-horizon layered
open-loop partial-observation model of §1.1:

1. `D_ow` equals the minimum one-way deterministic message bit cost with Alice
   holding the reachable state and Bob outputting a valid completion of the
   partial trace.
2. `D_ow <= C_arb <= Q_lit` (all in bits).
3. The literal partial OBDD width bits equal `Q_lit`.
4. The minimum completion-OBDD width bits and free-clock streaming completion
   memory bits both equal `C_arb`.

**Proof.**

*(1)* Let a message class be the set of states mapped to one message.  If two
members are incompatible, there is a continuation word `u` and position `j`
where both specify different symbols; Bob's output for `(message, u)` is a
single trace, so it cannot match both.  Thus every message class is a clique
of the compatibility graph and at least `chi_t` messages are needed.
Conversely, a clique cover with `chi_t` blocks assigns one message per block;
for each block and word `u`, all specified symbols at each position agree
(because every pair is compatible and conflict is pairwise), so Bob outputs a
specified symbol where one exists and a default symbol otherwise.  This
reproduces every specified entry.  Fixed-length bits are
`ceil(log2 chi_t)`; worst-case prefix-free variable-length messages give the
same worst-case bound by Kraft's inequality.

*(2) Lower bound `chi_t <= |U_t|`.*  Fix any valid layered replacement U and a
layer `t`.  Every reachable `s in S_t` is reached along some prefix from some
`s0 in S0`; following U along that prefix reaches some reachable `u in U_t`.
Let `B_u` be the set of source states `s` that co-occur with replacement state
`u` at layer `t`.  If `s, s' in B_u` are incompatible, choose a continuation
word and position where both specify different symbols.  Starting from the
same replacement state `u` on the same continuation word, the deterministic
replacement emits one fixed trace and cannot match both specified symbols.
Hence each `B_u` is a clique; the family covers `S_t`; therefore
`|U_t| >= chi_t` for every `t`.  Thus
`max_t chi_t <= min_U max_t |U_t|`, and applying `ceil(log2)` gives
`D_ow <= C_arb`.

*Upper bound `C_arb <= Q_lit`.*  Quotient the source by literal equality of
partial residual functions.  If `P_{s,t} = P_{s',t}` then for every input `a`
the immediate symbols `mu_t(lambda(s,a))` and `mu_t(lambda(s',a))` are equal
(including both `DC`) and the successor residuals are equal, so transitions
and outputs are well defined on classes.  Choose an arbitrary raw output
preimage for each specified class symbol and an arbitrary raw output when the
class symbol is `DC`.  By induction on input words every specified symbol is
matched.  This gives a valid replacement with profile `(q_t)`, so
`C_arb <= Q_lit`.

*(3)* Backward induction: at layer `T` all states have the empty partial
residual (one class).  At layer `t`, two states have equal literal partial
residual functions iff for every input symbol the immediate observed symbol
(including `DC`) is equal and the successor literal residual functions are
equal.  This is exactly the reduced partial OBDD node signature, so its width
at layer `t` is `q_t`; persistent width bits are `ceil(log2(max_t q_t))`.

*(4)* Completion OBDD: every valid layered replacement is a total completion;
merging states with equal total observed residual functions at each layer can
only reduce width and stays valid, so the minimum completion OBDD width is at
most `min_U max_t |U_t|`.  Conversely the reduced OBDD of any total
completion is itself a valid layered replacement with the same layer widths,
so `C_arb` (state count) is at most the minimum completion width.  Streaming:
a free-clock deterministic one-pass online completion machine is literally a
layered replacement (memory states = `U_t`), and conversely every layered
replacement streams; hence the minimum persistent bits equal `C_arb`.  ∎

**Theorem P2 (total-observation invariant).** If no `mu_t` value is `DC`
(observation maps may be non-injective, and inputs may be restricted), then
two partial residual rows are compatible iff they are equal (any difference at
a specified inspected position is a conflict).  Therefore compatibility
classes equal literal residual classes, `chi_t = q_t` for every layer,
`D_ow = C_arb = Q_lit`, and literal/completion OBDD and streaming memory all
coincide.  The Round-5 equality chain survives observation coarsening and
input restriction; **free don't-care (DC) is the source of the failure**.

### 2.1 Exact exhaustive scans

`partial_observation_scan` verifies the inequalities and the total-observation
identity on three bounded families:

| family | machines | horizon | observation schedules | checks | violations | `C_arb < Q_lit` | `messages < C_arb` |
|---|---:|---:|---|---:|---:|---:|---:|
| A: 2-state, 1-input, 2-output, all nonempty `S0` | 48 | 2 | all 7×7 canonical maps | 2,352 | 0 | 120 | 0 |
| B: 2-state, 2-input, 2-output, all nonempty `S0` | 768 | 1 | all 7 maps | 5,376 | 0 | 384 | 0 |
| C: 3-state, 1-input, 2-output, all-state `S0` | 216 | 2 | all 7×7 canonical maps | 10,584 | 0 | 3,060 | 0 |
| **total** | | | | **18,312** | **0** | **3,564** | **0** |

The 7 canonical maps are `id`, `swap`, `const0`, `const1`, `hide0`
(`0->DC,1->1`), `hide1` (`0->0,1->DC`), `all_dc`.  Total-observation schedules
(`id`/`swap` only) give 2,592 equality checks, 0 failures: messages, `C_arb`
profile and literal profile all match exactly.  Every replacement construction
passed exhaustive rollout verification.  No `messages < C_arb` strict case
occurs in these bounded families; P-W2 below supplies one with 4 declared
initial states.

---

## 3. Exact partial-observation witnesses

### 3.1 P-W1: two-state hidden output at horizon 1

`R_hidden_output_h1`: states `{0,1}`, input `a`, outputs `{0,1}`, self-loops;
state 0 emits raw 1, state 1 emits raw 0; `S0={0,1}`; `T=1`;
`mu_0(0)=0, mu_0(1)=DC`.

| quantity | exact value |
|---|---|
| literal partial residual classes | `[2, 1]` (states 0/1 differ: `(DC)` vs `(0)`), bits **1** |
| one-way compatibility messages | `[1, 1]`, bits **0** |
| arbitrary replacement profile | `[1, 1]`, bits **0** (one state emits raw 0 on `a`) |
| completion OBDD width profile | `[1, 1]`, bits **0** |
| streaming completion memory | **0** bits |
| literal partial OBDD width | **1** bit |
| total-observation schedule comparison | literal/one-way/`C_arb` all **1** bit |

Exact replacement verified on all `|S0| * |A| = 2` words.  Initial-set
sensitivity: `S0={0}` or `{1}` gives literal/one-way/`C_arb` all 0 bits; the
simultaneous declaration `S0={0,1}` is required for the `1 > 0` quotient
separation.  This is the finite-horizon layered version of the Round-4/
Round-5 `C_arb=0 < C_quot=1` hidden-output witness, and additionally places
one-way messages, completion OBDD and streaming memory at 0 bits.

### 3.2 P-W2: strict three-level chain `1 < 2 < 3`

`R_chain_three_levels_h2`: declared initial set `S0={p1,p2,q1,q2}`, inputs
`{0,1,2}`, raw outputs `{0,1,h}` with `mu_1(h)=mu_0(h)=DC` and `0,1`
observed; horizon 2.

- Layer 0: `p1,p2` emit raw 0; `q1,q2` emit raw 1.
- Transitions from `p1,p2`: on input 0 -> `(a1,b2)`, input 1 -> `(a2,b3)`,
  input 2 -> `(a3,b1)`.  From `q1,q2`: all inputs -> `a1`.
- Layer 1: `a_i` emits raw 0 on input `i` and hidden `h` on the other two
  inputs; `b_i` emits raw 1 on input `i` and hidden `h` elsewhere.

Exact profile table (all rows verified by the exact solver and exhaustive
rollout on `4 * 3^2 = 36` words):

| measure | per-layer profile | persistent bits |
|---|---|---:|
| literal quotient classes `q_t` | `[3, 6, 1]` | **3** |
| one-way compatibility messages `chi_t` | `[2, 2, 1]` | **1** |
| arbitrary layered replacement states | `[2, 3, 1]` | **2** |
| completion OBDD width | `[2, 3, 1]` | **2** |
| streaming completion memory | — | **2** |
| literal partial OBDD width | `[3, 6, 1]` | **3** |

The strict ordering is **`D_ow = 1 < C_arb = 2 < Q_lit = 3`**.

**Exact lower-bound certificate for `C_arb > D_ow`.**  Layer-0 compatibility
has exactly the two maximal cliques `{p1,p2}` and `{q1,q2}` (cross pairs
conflict on the specified step-0 symbol 0 vs 1).  Any replacement with at
most 2 layer-0 states must use these two blocks.  For block `{p1,p2}`, the
three input buckets at layer 1 are
`C1={a1,b2}`, `C2={a2,b3}`, `C3={a3,b1}`.  Layer-1 incompatibility pairs are
exactly `(a1,b1)`, `(a2,b2)`, `(a3,b3)`.  Each `C_i` is a clique, but no
clique contains two of them: `C1 U C2` contains `(a2,b2)`, `C2 U C3` contains
`(a3,b3)`, `C3 U C1` contains `(a1,b1)`.  A single layer-1 replacement state
must contain all successors of one bucket, so the three buckets require three
distinct layer-1 states.  If layer 0 uses >=3 states, the maximum is already
>=3.  Hence `min_U max_t |U_t| = 3`.  The exact solver enumerates all 15 set
partitions of `S0` and all exact bucket colorings; its optimal cost is
`(max=3, sum=6, profile=(2,3,1))`, with the alternative `(3,2,1)` tied on
max/sum and ordered after lexicographically.

Initial-set sensitivity (full table in `results.json`, 15 nonempty subsets):
with `S0={p1,p2}` the profile becomes literal `[3,...]` bits 3, messages 1,
`C_arb` profile `[2,2,1]` bits 1; with singleton `{p1}` literal bits 2,
messages 0, `C_arb` 0 bits; `{q1}` gives all 0 bits.  The strict `1<2<3`
three-level separation requires all four declared initial states.

---

## 4. Output feedback: theorems and exact witnesses

### 4.1 Full-observation equivalence theorem (F1)

**Theorem F1.** Suppose every `mu_t` is injective on `B` with no `DC`.  Then
for every layered replacement `U`, coupled validity is equivalent to
prescribed-trajectory validity.  Consequently
`C_arb^coupled = C_arb^prescribed` (same bit cost).

**Proof.**  Induct on `t`.  At `t=0`, `q0` is the same in both semantics and
`a_0 = omega(q0)` is the same.  If the observed symbols match and `mu_t` is
injective with no `DC`, then the raw outputs `b^U_t` and `b^R_t` are equal.
Then `q_{t+1} = Phi(q_t, b^U_t) = Phi(q_t, b^R_t)` coincides in both
semantics, so the next input `a_{t+1} = omega(q_{t+1})` also coincides.
Inductively the replacement receives exactly R's input word, and matching
observed outputs is exactly matching R's output trace along the fixed
`R x E` trajectories.  ∎

Exact finite scan `feedback_full_observation_equivalence_scan`: 16 two-state
one-input two-output regions (initial set all states) × 16 two-state
environments (`Phi` all `2^4` update tables, initial set all states), horizon
2, identity observation; every replacement with nominal `k0,k1 <= 2`
(78,848 replacement instances over 256 region-environment pairs) is verified
in both coupled and prescribed modes: **0 mismatches**.  This supports but does
not replace the general induction proof.

### 4.2 Full-observation feedback inequalities (F2)

For full raw-output observation (every `mu_t` injective on `B`, no `DC`), let
compatibility on reachable coupled pairs at layer `t` be agreement of required
output symbols on the common prefix of their future coupled input words (the
prescribed-table relation).  Then:

- `D_fb <= C_arb^fb` universally: any coupled-valid replacement's layer-`t`
  states cover all reachable pairs by compatible classes (same argument as
  Theorem P1 lower bound; a state receiving the same future input prefix must
  emit one trace for all pairs assigned to it).
- If `|Q0| = 1`, `C_arb^fb <= Q_fb`: distinct literal path functions give a
  valid quotient replacement (each region initial state has one initial pair,
  so initial mapping is well defined; matching outputs forces the coupled
  environment trajectory along the path).  With multiple environment initial
  states, the initial map cannot select among several environment-dependent
  paths, so we do not claim this upper bound in general.
- Any open-loop-valid replacement is coupled-valid and prescribed-valid: for
  any coupled rollout, the input history is some word in `A^T`, and open-loop
  validity matches all specified outputs for every word from each `s0`.
  Hence `C_arb^coupled <= C_arb^open` and
  `C_arb^prescribed <= C_arb^open`.  Fixed-environment feedback can only
  reduce replacement cost.

### 4.3 FB-W1: partial-observation output feedback splits prescribed table from coupled replacement

Model: region states `{0,1}`, inputs/outputs `{0,1}`, self-loops, output
`lambda(s,a)=s`, `S0={0,1}`.  Environment states `{0,1}`, `omega(q)=q`,
`Phi(q,b)=b` (depends on raw interface output), `Q0={0}`.  Horizon `T=2`,
schedule `mu_0(b)=DC` for both raw outputs, `mu_1(b)=b`.

| quantity | exact value |
|---|---|
| open-loop reference: literal / one-way / `C_arb` | profile `[2,2,1]`, all **1** bit |
| R×E reachable pair counts | `[2, 2, 2]` |
| feedback literal path functions | `[2, 2, 1]`, **1** bit |
| prescribed-table one-way compatibility messages | `[1, 1, 1]`, **0** bits |
| prescribed fixed-trajectory `C_arb` | profile `[1,1,1]`, **0** bits (4/16 one-state candidates valid) |
| coupled `C_arb`, max 1 state/layer | no valid candidate (0/16) |
| coupled `C_arb`, max 2 states/layer | profile `[2,1,1]`, **1** bit (1552/16,912 candidates valid) |
| canonical one-bit coupled replacement | verified on all `(s0,q0)` for every `Q0 subset of {0,1}` |

Exact R×E prescribed paths from initial pairs `(s0,q0)=(0,0)` and `(1,0)`,
written as `(input word, observed word)`, are `((0,0),(DC,0))` and
`((0,1),(DC,1))`.  At layer 0 these two rows are
**compatible** in the static table because the step-0 observation is `DC` and
the input words diverge at step 1, so one-way messages are 0 bits.  In the
coupled semantics, however, a single layer-0 replacement state has one raw
output on input 0 (fixed environment input), so both region initial states
steer the environment to the same next input `a1`; a single layer-1 state then
emits one observed symbol and cannot match required 0 for state 0 and 1 for
state 1.  Two layer-0 states distinguishing `s0` can emit raw `b0=s0`, steer
the environment to `a1=s0`, and a single layer-1 state outputs observed
`a1`; this explicit replacement is valid for all environment initial subsets.

Initial-set sensitivity (full 9 rows in `results.json`): with `S0={0}` or
`S0={1}`, all measures are 0 bits regardless of `Q0`; with `S0={0,1}` and
`Q0={0}` we get the 0 vs 1 separation above; with `S0={0,1}`, `Q0={0,1}`
feedback literal index rises to 2 bits while coupled `C_arb` stays 1 bit.
Observation-schedule sensitivity for `S0={0,1}`, `Q0={0}`:

| schedule `(mu_0, mu_1)` | open-loop `C_arb` | feedback literal | feedback one-way | prescribed `C_arb` | coupled `C_arb` |
|---|---:|---:|---:|---:|---:|
| `(DC, identity)` | 1 | 1 | 0 | 0 | 1 |
| `(identity, identity)` | 1 | 1 | 1 | 1 | 1 |
| `(DC, DC)` | 0 | 0 | 0 | 0 | 0 |
| `(identity, DC)` | 1 | 1 | 1 | 1 | 1 |

Thus output feedback plus free DC breaks both the prescribed-trajectory
relaxation (0 < 1) and the static one-way message bound (0 < 1).  With full
raw observation the coupled and prescribed costs coincide (1 = 1), matching
Theorem F1.  The mechanism is that the replacement's **unobserved raw output
steers the future environment input**, so the future column set is not the
fixed `R x E` path table.

### 4.4 FB-W2: feedback restriction lowers cost below the open-loop chain

Model: region states `{0,1}`, inputs `{a,b}`, outputs `{0,1}`, self-loops;
outputs `0` on `a` from both states, `0` on `b` from state 0, `1` on `b` from
state 1; `S0={0,1}`.  Environment one state `q` emitting `a` always,
`Q0={q}`, `Phi` ignores output.  Horizon 2, full identity observation.

| measure | open loop (all input words) | feedback (coupled, full obs) |
|---|---:|---:|
| literal quotient / path functions | `[2,2,1]`, 1 bit | `[1,1,1]`, 0 bits |
| one-way messages | `[2,2,1]`, 1 bit | `[1,1,1]`, 0 bits |
| arbitrary replacement profile/bits | `[2,2,1]`, 1 bit | `[1,1,1]`, 0 bits (verified) |
| prescribed replacement | — | `[1,1,1]`, 0 bits |
| coupled = prescribed (Theorem F1) | — | yes |

Initial sets: `S0={0,1}` is needed for the open-loop 1-bit cost; either
singleton has open-loop `C_arb=0`.  Feedback drops all measures to 0 because
input `b`, the only place the two states differ, is never emitted.

### 4.5 FB-W3: feedback literal path index exceeds replacement cost and open-loop quotient

Model: one region state `s`, inputs `{0,1}`, outputs `{0,1}`, self-loop,
`lambda(s,a)=a`, `S0={s}`.  Environment two states `{0,1}`, `omega(q)=q`,
`Phi(q,b)=q` (ignores output), `Q0={0,1}`.  Horizon 1, full identity
observation.

| measure | exact value |
|---|---|
| open-loop literal classes / one-way / `C_arb` | `[1,1]`, all **0** bits |
| R×E reachable pairs | `[2, 2]` |
| feedback literal path functions | `[2, 1]`, **1** bit |
| feedback compatibility messages | `[1, 1]`, **0** bits |
| coupled `C_arb` | `[1,1]`, **0** bits (verified) |
| prescribed `C_arb` | `[1,1]`, **0** bits |

The two environment initial states emit different inputs `0` and `1`; the
resulting paths `(0,0)` and `(1,1)` are distinct literal residual functions
(1 bit) but compatible (different first input, no common nonempty prefix), so
a single replacement state with `lambda(s,0)=0, lambda(s,1)=1` works and costs
0 bits.  With singleton `Q0`, feedback literal bits drop to 0.  This shows
that even with full observation, feedback residual rows are **partial prefix
constraints** (compatibility is not equality), so the Round-5 contextual
quotient identity fails; it also shows the feedback literal pair index can
exceed the open-loop contextual quotient (1 > 0) while replacement cost stays
0.

---

## 5. Verdict: what survives and what fails

Let `Q` denote the literal residual/path equality index and `D` the relevant
one-way compatibility message cost, and `C_arb` the exact layered replacement
cost with free layer clock (which is also free-clock streaming completion
memory and minimum completion OBDD width in the open-loop partial model).

| setting | exact relations proved | strict witnesses | chain verdict |
|---|---|---|---|
| Open loop total observation (no DC; input restriction and non-injective `mu` allowed) | `D = C_arb = Q`; literal/completion OBDD and streaming all equal | none possible | **survives exactly** |
| Open loop partial observation / free DC | `D <= C_arb <= Q`; literal OBDD = `Q`; completion OBDD = streaming = `C_arb` | P-W1 `Q 1 > C_arb/D 0`; P-W2 `D 1 < C_arb 2 < Q 3` | **fails**: quotient equality and one-way/arbitrary equality both break; only `C_arb = completion OBDD = streaming` and literal `OBDD = Q` survive |
| Output feedback, full raw observation | coupled = prescribed; `D_fb <= C_arb^fb`; `C_arb^fb/C_arb^prescribed <= C_arb^open`; for `|Q0|=1`, `C_arb^fb <= Q_fb` | FB-W2 open 1 > feedback 0; FB-W3 `Q_fb 1 > D_fb/C 0` and `Q_fb > open Q 0` | **partly survives**: coupled/prescribed equality restored, restriction monotonicity holds; literal quotient identity fails; universal `C_arb <= Q_fb` needs singleton `Q0` or compatible grouping |
| Output feedback, partial observation (`mu_t` with DC/non-injective) | coupled <= open-loop; prescribed and static path table are relaxations, not equivalence; no universal static `D`/`C` relation to coupled cost | FB-W1 prescribed `C_arb 0 = D_table 0 < coupled C_arb 1`; FB-W3 `Q_fb 1 > coupled 0` | **fails**: replacement's raw output steers environment; where unobserved output matters, fixed-trajectory table cannot certify the coupled cost |

No new independent lower-bound principle appears.  Partial observation splits
the single latent quantity into several distinct deterministic quantities:
literal partial residual index, compatibility/clique-cover message index, and
minimum closed-cover/occurrence-splitting layered replacement index; output
feedback further splits the prescribed fixed-path table from the steering-aware
coupled replacement index.  The Round-5 equality chain is exact only in the
total-observation open-loop model; every extension introduces genuine
separations witnessed above, while the identities `streaming = completion
OBDD = arbitrary layered replacement` remain true in the open-loop partial
model by definition/construction and coupled=prescribed holds for full raw
observation feedback.

---

## 6. Open risks and scope limits

1. **Bounded exact solvers.**  Open-loop arbitrary replacement is solved
   exactly only for horizon <= 2 (all initial-set partitions and exact bucket
   coloring).  Feedback replacement is exhaustive over all nominal tables with
   at most `max_states` states per nonterminal layer for horizon <= 2; used
   with `max_states=1` for exact 0-bit impossibility and `max_states=2` for
   the displayed one-bit constructions.  No claim is made for horizon >= 3 or
   larger state caps.
2. **Minimality.**  P-W1 is minimal in region states/horizon for
   `C_arb < Q` (2 states, horizon 1).  P-W2 has 4 declared initial states and
   3 input symbols; the 18,312-check scan over the declared small families
   found no `messages < C_arb` case, so P-W2 is a small witness, but general
   minimality over all machines/horizons is not proved.
3. **Feedback update convention.**  The environment consumes the **raw
   interface output** `B` (as in the Round-4 coupled ring), not the external
   observed label `mu_t(b)`.  If the environment instead reacted only to the
   observed label, unobserved raw outputs could not steer it and FB-W1 would
   need rechecking; the coupled/prescribed equivalence for full observation is
   unaffected.
4. **No time-invariant minimization or table/runtime accounting.**  All costs
   are persistent state bits with free layer clock.  Single time-invariant
   machines, transition/output/encoder table bits, lifting relations, and
   runtime operations are separate accounting conventions not priced here.
5. **Feedback `C_arb <= Q_fb` scope.**  For full observation, the literal path
   quotient is proved to give a valid replacement only when the initial map
   can choose one path per region initial state (e.g. `|Q0|=1` or compatible
   grouping); with multiple environment initial states the initial map cannot
   select among environment-dependent paths.  FB-W3 has `Q_fb > C_arb` anyway,
   but the general upper bound for multiple `Q0` is left open.
6. **No strict `C_arb^fb > D_fb` witness in full-observation feedback.**  The
   inequality `D_fb <= C_arb^fb` is proved, but we did not find a full
   observation feedback example where it is strict; the strict transition/
   clique-cover separation is supplied by P-W2 in the open-loop partial model
   and by FB-W1 against the prescribed static table.  Whether full-observation
   feedback can force extra states beyond the per-layer compatibility clique
   cover via transition merging remains open.
7. **Communication model limits.**  One-way messages are deterministic
   worst-case fixed-length for trace-valued tables; no two-way, randomized,
   nondeterministic, average-case, or quantum claims are made.  Multi-output
   traces are treated symbolically per layer.
8. **Initial-set sensitivity scope.**  Every witness declares both `S0` and
   `Q0`; sensitivity tables vary only nonempty subsets of the declared finite
   sets (2 or 4 region states, 1 or 2 environment states), not arbitrary
   enlarged initial sets or other environments.

---

## 7. Claim ledger pointer

See `experiments/round6_feedback_bounds/claims.tsv` for the machine-readable
ledger with statuses, evidence pointers, assumptions, and strongest
objections.
