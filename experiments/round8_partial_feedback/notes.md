# Round 8 lane C1 — Clock-free partial-observation/feedback contextual realization

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**. Everything in
`experiments/round8_partial_feedback/` is exact finite-table, Boolean, integer
or rational arithmetic. There is no floating point, sampling, randomness,
wall-clock-dependent result, or asymptotic extrapolation. Bounded enumerations
have explicit caps (max two states; selected tiny unary catalogues).

Owned files:

- `core.py` — clock-free finite regions, feedback controllers/contexts,
  solution sets, reachable reports, exact finite-horizon/stationary profiles,
  exact Fraction distribution laws, periodic/asymptotic trace reports,
  source quotients, cost vector, bounded enumerators.
- `witnesses.py` — named exact witnesses W1–W8 and the clock/accounting table.
- `checker.py` — bus/interface bridge checks, bounded exhaustive contextual
  collapse/congruence scan, result assembly.
- `run_all.py` — deterministic driver writing `results.json` and
  `manifest.json`.
- `claims.tsv` — machine-readable claim ledger.
- `tests/test_round8_partial_feedback.py` — exact test suite.

Reproduce from the repository root:

```bash
python3 -m experiments.round8_partial_feedback.run_all
python3 -m pytest -q tests/test_round8_partial_feedback.py
```

`build_results()` takes about 2 s on the development machine; the test suite
takes about 2–3 s. No unbounded or quadratic candidate search is used.

---

## 0. Answer in one paragraph

A **clock-free partial-observation/feedback context** consists of a finite
time-invariant deterministic region `R`, a finite feedback controller `E` with
declared read map, action, update, external inputs and initial states, an
external observation map `mu` on raw outputs, and a declared response scope
(exact finite horizon, exact stationary, full distributional law, or an
asymptotic functional). Feedback at `(s,q,u)` has solution set
`{(a,b) : b=lambda(s,a), a=gamma(q,u,read(b))}`; delayed controllers are
always uniquely well-defined, while zero-delay controllers realize the exact
trichotomy 0/1/many solutions (blocked/default, deterministic, nondeterministic)
and initial sets decide reachable well-definedness. The exact realization
theorem is:

> **C1-4 (contextual collapse).** Fix the context declaration, scope
> functional `Phi`, and an intrinsic replacement class `M`. The feasible set
> `{M' in M : M' valid for R in context}` depends on `R` only through
> `Phi(R))`, so equal context response profiles imply equal minimum
> candidate-only realization costs (states, persistent bits, program entries)
> for exact finite-horizon and exact stationary scopes (and for full-law
> distributional or declared asymptotic scopes relative to the corresponding
> functional).

This is the clock-free partial-observation/feedback lift of Round 4's
response-equality collapse and Round 7's unclocked-interface collapse. Its
genuinely new boundaries are exact: (i) partial-observation equality is a
congruence under feedback **iff** the controller's action/update factor
through the observation (or observation is injective); raw-reading controllers
with hidden raw distinctions break it with a 1-state region / 2-state
controller witness and 132 violating groups in the bounded scan; (ii) the
quotient-of-source cost can strictly exceed arbitrary intrinsic realization in
a genuine partial-observation/feedback example with all source states
reachable (`C_arb=2 states/1 bit` vs `C_quot=3 states/2 bits`); (iii) exact
horizon-2, output-marginal distributional, and asymptotic equality each fail
to determine exact stationary cost, with explicit witnesses; (iv) the cost
vector separates candidate-only collapse from source-dependent total
description and charges clock/observation/controller/interface rows explicitly.
No global time index appears anywhere; layered/free-clock behavior is recovered
only by an explicit phase port or stored phase state, and both are charged.

---

## 1. Declared model and scope

### 1.1 Clock-free interaction region and interface normal form

A **finite time-invariant interaction region** is a total deterministic Mealy
transducer

```
R = (S, S0, A, B, delta, lambda)
```

with finite nonempty `S`, `S0 subseteq S`, input alphabet `A`, raw output
alphabet `B`, `delta: S x A -> S`, `lambda: S x A -> B`. No step/layer index
occurs in the semantics; a run length is a derived trace length, not a
resource.

**Interface normal form.** Embed `R` as the partial deterministic interface
process `P_R = (S, S0, Sigma = A x B, delta_P)` with
`delta_P(s,(a,b)) = delta(s,a)` defined iff `b = lambda(s,a)`. At state `s`
the enabled events are exactly `{(a, lambda(s,a)) : a in A}`. Conversely, an
interface process with exactly one enabled output `b` per input `a` at every
reachable state is such a region. Open-loop total observation and bus
composition then coincide with Round 7's interface model (Theorem C1-1).

### 1.2 Controller, context, feedback equations

A **controller** is a finite tuple

```
E = (Q, Q0, U, read, gamma, eta)
```

where `Q` finite, `Q0 subseteq Q` nonempty, `U` finite external inputs,
`read: B -> V` (controller access to raw output), `gamma: Q x U x V -> A`
(feedback action), `eta: Q x U x V -> Q` (state update). A **context** adds
`mu: B -> O union {HIDDEN}`, the external observation map, and a response
scope `sigma` and cost-unit declaration.

At regional/controller state `(s,q)` and external input `u`, the **feedback
solution set** is

```
Sol_R,E(s,q,u) = {(a,b) in A x B : b = lambda(s,a) and a = gamma(q,u,read(b))}.
```

Semantics:

- `|Sol| = 1`: unique closed-loop step `(s,q) --u/(mu(b))--> (delta(s,a), eta(q,u,read(b)))`;
- `|Sol| = 0`: blocked/undefined at that step (no closed-loop transition);
- `|Sol| > 1`: nondeterministic step with the full set of possible observed
  outputs/successors (set-valued trace semantics).

A controller is **strictly causal (delayed)** iff `gamma(q,u,v)` is independent
of `v` for all `q,u`. It is **observation-respecting** iff for all
`b1,b2 in B` with `mu(b1)=mu(b2)` and all `q,u`, both `gamma` and `eta` agree
on `(q,u,read(b1))` and `(q,u,read(b2))`. When `mu` is injective (full
observation), every controller is observation-respecting.

Initial pairs are `S0 x Q0`. **Global well-definedness** means every
`(s,q,u)` has `|Sol|=1`. **Well-definedness on reachable states** means every
pair reachable from `S0 x Q0` through unique-solution steps has `|Sol|=1` for
every `u in U`. Only reachable well-definedness is needed to define a
deterministic closed-loop trace; global well-definedness implies it, not
conversely, and changing `S0`/`Q0` can change it.

### 1.3 Cost vector (never scalarized)

For a realization `R` in context `C` up to scope `h` (finite horizon or
stationary):

- `reachable_states`: distinct region states reached in the closed loop;
- `persistent_bits = ceil(log2 reachable_states)` (0 for one state);
- `program_entries = reachable_states * |A|` (Mealy table rows over reachable
  states); `used_transition_entries` counts distinct `(s,a)` rows actually
  taken;
- controller reachable states, controller bits, `controller_table_entries =
  reachable_controller_states * |U| * |read_values|`;
- `observation_map_entries = |B|`, `read_map_entries = |B|`, `read_values =
  |range(read)|`, `hidden_outputs`, `interface_events = |A|+|B|+|U|`;
- `initial_entries = |S0|`, `declared_states`, `declared_program_entries`
  (source description);
- any explicit clock/phase source or phase-tagged alphabet rows are reported
  separately (§7).

No total scalar, energy, or runtime exchange rate is asserted. Comparisons are
componentwise or for a declared nonnegative weight vector.

### 1.4 Response scopes

For a deterministic context (unique solutions on reachable paths), fix initial
`s0` and controller initial `q0`. Define exact rooted behavior maps.

- **Exact finite horizon `h`**: the set-valued observed response tree of depth
  `h`; for each external word `w in U^{<=h}` the set of possible observed words
  `mu(b_1)...mu(b_k)` (empty/blocked and multi-solution outcomes are encoded).
- **Exact stationary**: the rooted infinite observed behavior (all finite words
  simultaneously; equality of rooted finite Mealy behavior, decided exactly by
  partition refinement / canonical rooted key).
- **Profile `Phi_C^sigma(R)`**: for every declared source initial `s0 in S0`,
  the vector of rooted keys over declared controller initials `q0 in Q0`; the
  profile is the unindexed set of these vectors (duplicates collapsed). Validity
  of a replacement `M` with initial map `rho0: S0 -> Init(M)` is equality of
  the response vectors for each `s0,q0`; equivalently, `Phi_C^sigma(R)` is
  covered by the response vectors of `M`'s initial states.
- **Distributional scope**: declared input law `rho` on external words and
  weights on initial states. `dist_out` is the exact output-word marginal law;
  `dist_joint` is the joint input/output law. Full-law equality means equality
  of the family of laws for every declared length/word; a one-step or output
  marginal law is a strictly weaker declared functional.
- **Asymptotic scope**: any declared functional of long-run behavior, e.g.,
  eventual constant output and exact long-run output frequencies under periodic
  input; this is weaker than the exact observed trace.

---

## 2. Basic theorems: normal form, feedback well-definedness, initial states

### Theorem C1-1 (interface normal form and bus bridge)

1. The embedding `R |-> P_R` preserves state count, raw behavior on every
   input word, and trace language over `A x B`; for any total region it is
   injective on behavior classes. Conversely every functional interface process
   over `A x B` yields a total Mealy region on reachable states.
2. For a controller `E`, the atomic bus over global events `(u,a,b)` with
   region projection `(a,b)` and controller projection `(u,a,b)` has enabled
   events at `(s,q)` exactly
   `{(u,a,b) : (a,b) in Sol_R,E(s,q,u)}`. Hence flow preservation, global
   well-definedness (`|Sol|=1` for all `(s,q,u)`), zero-solution blocking and
   non-singleton nondeterminism coincide with the bus trace semantics, and the
   external observation is the projection `(u,a,b) |-> (u, mu(b))`.

**Proof.** (1) By construction `P_R` enables `(a,b)` at `s` iff
`b=lambda(s,a)`, and its next state is `delta(s,a)`; induction on word length
gives the graph of `lambda`. The converse restricts to enabled events and
picks the unique output per input. (2) A bus global event at `(s,q)` must be
enabled by both projections: region enables `(a,b)` iff `b=lambda(s,a)`, and
the controller enables `(u,a,b)` iff `a=gamma(q,u,read(b))`, which is exactly
the definition of `Sol`. The cardinality assertions and observation projection
are immediate. ∎

*Bounded exact check.* `checker.bus_bridge_checks`: four 1-state binary regions
× five controllers (four zero-delay plus one delayed) × all `(s,q,u)` gives 24
solution-set comparisons with 0 mismatches; 20 trace-language and 20 observed
trace comparisons at horizon 2 have 0 mismatches; 20 global well-definedness
comparisons have 0 mismatches; six Mealy/interface graph embedding checks
(horizon 2, including chain T=2,3) are all equal. These are bounded checks,
not the proof.

### Theorem C1-2 (feedback well-definedness trichotomy and initial states)

1. Every strictly causal controller is globally well-defined on every total
   region: `Sol(s,q,u) = {(gamma(q,u), lambda(s,gamma(q,u)))}` is a singleton.
2. Zero-delay feedback realizes all three cardinalities. In the bounded domain
   of four 1-state binary regions × four zero-delay controllers over `Q=1`,
   `U={0}` (`gamma(b) in {0,1,b,1-b}`), the 16-case solution-size histogram is
   `{0: 2, 1: 12, 2: 2}`.
3. Global well-definedness is strictly stronger than reachable
   well-definedness, and reachable well-definedness depends on the declared
   initial sets. Witness `R_unreachable_bad`: states `{0,1}`, inputs/outputs
   binary, `delta(0,a)=0`, `delta(1,a)=1`, `lambda(0,0)=lambda(0,1)=0`,
   `lambda(1,0)=1`, `lambda(1,1)=0`, controller `gamma(b)=b` (`Q={0}`,
   `U={0}`). At state 0 the unique solution is `(a,b)=(0,0)`; at state 1 the
   solution set is empty. The system is globally ill-defined. From `S0={0}` it
   is well-defined on all reachable states (0 obstructions, 1 reachable state);
   from `S0={1}` or `S0={0,1}` it fails at the initial state (1 obstruction).

**Proof.** (1) is direct substitution. (2) is exact enumeration of the four
Boolean functions `gamma` on each of the four one-state binary output tables
(constant-0, constant-1, identity, negation). (3) follows by evaluating the
two solution sets; see the row table in `results.json` / witness output. ∎

---

## 3. Partial observation and feedback congruence

### Theorem C1-3 (congruence boundary)

Let `R1,R2` be regions with the same interface, declared initial
correspondence, and context `C=(E,mu)`.

1. **Full-interface congruence.** If `R1,R2` have identical full raw interface
   behavior from corresponding states (equality of raw trace trees), then under
   any controller `E` (including raw-reading and zero-delay algebraic feedback)
   the solution sets, set-valued observed trace families, and closed-loop
   observed behavior coincide whenever defined; in particular full-interface
   equality is preserved by feedback and parallel/cascade composition.
2. **Observation-respecting partial congruence.** Suppose `R1,R2` have
   identical open-loop `mu`-observed behavior for every input word (or
   corresponding reachable states are related by a `mu`-output bisimulation).
   If `E` is observation-respecting, then the closed-loop `mu`-observed
   behavior trees/families from corresponding initial pairs coincide; unique
   solution sets at corresponding reachable pairs also match, hence
   well-definedness and deterministic cost-relevant reachability match.
3. **Raw-reading failure.** If `E` reads a raw distinction hidden by `mu`, the
   implication in (2) fails, even with a delayed (strictly causal) controller.

**Proof.** (1) Induct on input words: full raw outputs equal, so controller
updates/actions equal, raw successors behavior-equal; the solution set in
terms of `(a,b)` is identical because it is defined from the equal raw
behavior. The set-valued case follows because the same pairs `(a,b)` solve the
equations. (2) Assume `s1 ~ s2` is the `mu`-behavioral relation (for all inputs
`mu(lambda1(s1,a))=mu(lambda2(s2,a))` and successors related). For
observation-respecting `E`, `read(b1)` and `read(b2)` may differ only if
`mu(b1) != mu(b2)`; since all visible outputs match along every input, the
controller action/update are equal. Candidate actions `a` satisfying
`a=gamma(q,u,read(lambda1(s1,a)))` and
`a=gamma(q,u,read(lambda2(s2,a)))` are identical because the visible outputs
for the same action match; successors remain related by the residual relation.
Induction gives the tree/behavior equality. (3) Concrete witness below. ∎

*Witness W2 (`witnesses.raw_feedback_noncongruence_witness`).* Inputs
`A={0,1}`, raw outputs `B={0,1,2}`, `mu(0)=mu(1)=HIDDEN`, `mu(2)=0`.

- `R1` (1 state): `lambda(0)=0` (hidden), `lambda(1)=2` (visible 0).
- `R2` (1 state): `lambda(0)=1` (hidden), `lambda(1)=2` (visible 0).

Open-loop `mu`-observed profiles are equal for all input words (stationary and
horizon 2). Controller `Q={0,1}`, `Q0={0}`, `U={0}`, delayed action
`gamma(q)=q`; raw-reading update toggles on raw output 1; observation-respecting
update sees only `{HIDDEN, 0}`. Word `(0,0)`:

| region | open-loop hidden trace | raw-feedback trace | observation-respecting feedback trace |
|---|---|---|---|
| R1 | `(HIDDEN,HIDDEN)` | `(HIDDEN,HIDDEN)` | `(HIDDEN,HIDDEN)` |
| R2 | `(HIDDEN,HIDDEN)` | `(HIDDEN,0)` | `(HIDDEN,HIDDEN)` |

Both controllers are strictly causal; the raw controller is not
observation-respecting, the observation-respecting one is. Exhaustive scan also
shows the boundary across 2601 machines: `fb_obs_coarse` and `fb_raw_full`
(observation injective) have 0 violating pairs, while `fb_raw_coarse` has 132
violating open-profile groups and 45,570 violating pairs.

**Consequence for composition.** Parallel/cascade composition with a partner
that observes or reacts to raw hidden output requires refining the declared
observation map (or making the partner observation-respecting); otherwise
`mu`-equality is not a congruence at that seam. This matches Round 4's
full-interface vs observed-interface distinction, lifted to clock-free
feedback.

---

## 4. Contextual realization collapse theorem

### Theorem C1-4 (response-equality collapse for intrinsic replacement classes)

Fix a declaration `D = (A,B, E, mu, S0, Q0, initial map convention, scope
sigma, intrinsic class M, candidate-only cost mu_cost)`. Let
`Phi_C^sigma(R)` be the context response profile of §1.4. Define

```
Val_C^sigma(R) = {M' in M : M' is valid for R in context C at scope sigma}.
```

Then:

1. `Val_C^sigma(R)` depends on `R` only through `Phi_C^sigma(R)`:
   `Val_C^sigma(R) = {M' in M : every response vector in Phi_C^sigma(R) is
   realized by some initial-state vector of M' in context C}`.
2. Hence if `Phi_C^sigma(R1) = Phi_C^sigma(R2)`, then for every candidate-only
   cost functional `c` (minimum reachable states, persistent bits, program rows,
   or any componentwise vector of these), the exact minima
   `C_c^sigma(R1 | C) = min_{M' in Val(R1)} c(M')` and
   `C_c^sigma(R2 | C)` are equal.
3. This holds in exact finite-horizon scope (`sigma=h`), exact stationary scope
   (`sigma=infinity`), and—relative to the corresponding declared functional—
   for full-law distributional scope and declared asymptotic scope.
4. For set-valued (zero-solution/multiple-solution) feedback, the same argument
   applies with response profiles as families of possible observed traces and
   declared validity as equality/inclusion of families; no deterministic
   closed-loop trace is assumed.

**Proof.** For each candidate initial state `u` of `M'`, let `v'(u)` be its
response vector over declared controller initial states `q0`. Validity of
`M'` from an initial map `rho0` says: for every `s0 in S0`, the vector
`v'(rho0(s0))` equals the vector of `Phi_C^sigma(R)` at `s0`. Therefore
`Val(R)` is exactly the set of candidates whose available initial vectors cover
the profile set `Phi_C^sigma(R)`; if two sources have the same profile set they
have the same feasible candidate subset of `M`, and any candidate-only cost has
the same minimum. The scope functional determines the vector key: response
tree for finite horizon, rooted behavior key for stationary, exact law family
for full distributional scope, declared limit/frequency for asymptotic scope.
The set-valued extension replaces deterministic keys by trace families and
uses the declared family comparison. ∎

*Bounded verification.* `checker.exhaustive_scan` enumerates all 2601
1-/2-state regions over `A={0,1}`, `B={0,1,2}` with singleton initial state,
five strictly causal contexts, and both stationary and horizon-2 scopes (10
rows). It groups by exact `profile_key` and computes `C_arb` as the minimum
reachable-state cost over the group. Results: 0 cost violations, 0 hierarchy
violations, 0 direct-sample mismatches; up to 322,712 response-equal pairs per
row. This checks the implementation and finite instances; the proof above is
the general statement.

---

## 5. Exact / distributional / asymptotic scope

### Theorem C1-5 (scope implications and non-implications)

For finite deterministic regions/contexts:

1. Exact stationary equality implies exact horizon-`h` profile equality for
   every finite `h` (restriction commutes with the response key). Exact
   pointwise equality for all words implies equality of output-word marginal
   laws and joint laws under every common input law and initial weighting.
2. None of the following converses holds:
   - horizon-`h` equality at a fixed `h` does not imply horizon `h+1` or
     stationary equality;
   - output-marginal law equality does not imply exact pointwise equality or
     equal exact stationary cost;
   - equality of a declared asymptotic functional does not imply equality of
     exact observed trace or stationary realization cost.
3. Each statement is relative to a declared scope functional; collapse
   (Theorem C1-4) holds for intrinsic classes relative to whichever functional
   is declared, but an equality result for a weaker functional cannot be used
   to certify a stronger realization cost or behavior.

**Witnesses.**

*Finite horizon vs stationary (`witnesses.horizon_stationary_witness`).* Unary
input, full observation. `R_const0` (1 state) outputs `0,0,0,...`;
`R_delay3` (states 0,1,2) outputs `0,0,1,1,1,...`. Horizon-2 profiles are
equal (words length ≤2 give `0,0`), so both have `C_arb=1` state at horizon 2
(a 1-state constant-0 replacement matches); at horizon 3 profiles differ
(`0,0,0` vs `0,0,1`). Exact stationary cost is 1 state (0 bits) vs 3 states
(2 bits). Exhaustive tiny unary catalogue (2 one-state + 32 two-state machines)
confirms no ≤2-state stationary replacement matches the delay's exact
stationary profile; the lower bound is additionally proved by the 3 distinct
output suffixes `0,0,1,1,...`, `0,1,1,...`, `1,1,...`.

*Distributional (`witnesses.distributional_witness`).* Full observation,
`A=B={0,1}`, iid fair input law. `R_not_a` outputs `1 XOR a_t`;
`R_parity_accumulate` outputs cumulative parity `a_1 XOR ... XOR a_t`. Both
input-to-output maps are triangular bijections, so output words of length `n`
are uniform on `{0,1}^n` for every `n`. Exact `Fraction` enumeration for
`n=1..4` gives support sizes `2,4,8,16`, output marginal total variation `0`
for all four lengths, while the joint input/output law total variation is `1`
and pointwise word `00` gives outputs `(1,1)` vs `(0,0)`. Exact stationary
costs are 1 state (0 bits) vs 2 states (1 bit); no 1-state machine matches the
parity profile (4 one-state candidates checked). If the declared scope were
only the output marginal law, one state suffices for both; that is a different,
weaker contextual cost.

*Asymptotic (`witnesses.asymptotic_witness`).* Unary input, full observation.
`R_const0` outputs `0,0,0,...`; `R_step1_then_0` outputs `1,0,0,0,...`. Both
have eventual constant output `0` and exact long-run frequency `{0:1}`. Exact
stationary costs are 1 state vs 2 states (no 1-state exact match among the 2
one-state unary candidates); a 1-state constant-0 realization matches the
asymptotic functional for both.

### Remark (initial weights and unindexed profiles)

The distributional and response profiles must state index/weight conventions.
An unindexed profile set ignores multiplicities of identical initial vectors;
if initial states carry different probability weights, the laws depend on the
weighting and the profile must be indexed by declared initial weights. The
collapse proof uses the declared weighted functional, not the unindexed set
alone. Similarly, omitting a declared initial state that has a distinct vector
changes the profile and the feasible set (Theorem C1-2 and §7).

---

## 6. Quotient-of-source versus arbitrary replacement

### Definition (source quotient)

A region `Q` is a **full-interface quotient** of `R` if there is a surjection
`phi: S_R -> S_Q` with `lambda_R(s,a) = lambda_Q(phi(s),a)` and
`phi(delta_R(s,a)) = delta_Q(phi(s),a)` for all `s,a`; initial states map to
`phi(S0_R)`. The coarsest such quotient is computed by exact Mealy partition
refinement (`core.full_interface_congruence`).

### Theorem C1-6 (hierarchy and strict partial-observation/feedback gap)

1. Every full-interface quotient of `R` preserves raw behavior from mapped
   initial states, so it is valid in every context `C` (including feedback and
   partial observation). Therefore for candidate-only persistent state/bits
   costs,
   ```
   C_arb(R | C) <= C_quot(R | C)
   ```
   where `C_quot` minimizes over quotients of `R` whose states are reachable in
   `C` (the minimal full quotient has no larger reachable class count than any
   quotient).
2. Strict inequality is achievable in a clock-free partial-observation
   feedback context with **all source states reachable**, not by unreachable
   state removal.

**Witness W3 (`witnesses.quotient_gap_witness`).** Inputs `A={0,1}`, raw
outputs `B={v,h0,h1}`, observation `mu(v)=0`, `mu(h0)=mu(h1)=HIDDEN`.
Source `R_hidden_branch`, states `{0,1,2}`, initial `{0}`:

| state | input 0 | input 1 | lambda (both inputs) |
|---|---|---|---|
| 0 | ->1 | ->2 | v |
| 1 | ->1 | ->1 | h0 |
| 2 | ->2 | ->2 | h1 |

Both hidden states 1 and 2 are reachable (input 0 / input 1). Observed
behavior from initial 0 is `v` at the first step, then `HIDDEN` forever.
Explicit 2-state replacement `M2` has state 0 (`v`, both inputs ->1) and state
1 (`h0`, self-loop): it matches the exact stationary and horizon-2 profiles
both under open-loop partial observation and under an observation-respecting
delayed feedback controller (`Q={0,1}`, `U={0,1}`, `action=q XOR u`, update
toggles on the visible `v` event; globally well-defined, controller
observation-respecting). Exact checks:

- all 9 one-state machines over `A,B` fail to match either profile (0 valid
  matches);
- explicit `M2` is a valid 2-state realization, so `C_arb = 2 states / 1 bit`;
- `R_hidden_branch` has 3 pairwise distinguishable raw residuals (different
  raw outputs and self-loop vs branch transitions), so its full-interface
  quotient has 3 classes; every quotient has at least these 3 reachable
  classes in both contexts, so `C_quot = 3 states / 2 bits`;
- `C_arb=2 < C_quot=3` in both `open_partial` and
  `feedback_obs_respecting` contexts; cost vectors and per-context details are
  in `results.json`.

*Witness mechanism.* The two hidden states are distinguished by raw output
`h0` vs `h1`, which `mu` hides; they have identical future `mu`-observed
behavior and the observation-respecting controller cannot react to their
difference. An arbitrary intrinsic replacement may merge them; any quotient of
the raw source may not because raw interface congruence distinguishes them.
This is the clock-free partial-observation/feedback analogue of Round 4's
quotient-vs-arbitrary witnesses (including the coupled CA witness), with the
full feedback/initial-state semantics checked here.

### Corollary C1-7 (interface-testing restores equality)

If context `C` is **interface-testing**—the `mu`-observed behavior from every
source-reachable state determines the full raw interface behavior on all
declared inputs (e.g., `mu` injective and all inputs offered from reachable
states)—then every valid intrinsic replacement must realize all distinct raw
residuals of `R` reachable in context. Hence `C_arb(R|C) = C_quot(R|C)`. In the
bounded scan, the `open_full` and `fb_raw_full` (injective observation)
contexts have 0 strict gaps and 0 interface-testing violations across all 2601
machines, while coarse-observation contexts have 384 strict `C_arb < C_quot`
cases each. The condition is sufficient, not necessary.

---

## 7. Cost, accounting, initial sets, and clock/interface recovery

### Theorem C1-8 (accounting scope)

1. **Candidate-only components collapse.** For an intrinsic class, reachable
   state count, persistent bits, program rows over reachable states, and any
   candidate-only vector of these are constant across profile-equal sources
   (Theorem C1-4).
2. **Source-dependent total description need not collapse.** `R_const0` (1
   state, 1 row) and `R_delay3` (3 states, 3 rows) have equal horizon-2
   profiles and equal `C_arb=1` state, but total source+replacement descriptions
   are 2 vs 4 states/rows. Since the source's own table size is presentation
   data, not a candidate property, this is not a counterexample to C1-4; it
   fixes what "total storage" means.
3. **Initial sets are part of the declaration.** `R_two_consts` (states 0,1
   constant outputs 0,1) with `S0={0}` has a singleton profile and cost 1
   state; with `S0={0,1}` it has a 2-vector profile and cost 2 states; no
   1-state candidate matches the 2-vector profile. A declared initial state
   that is distinct cannot be silently dropped.
4. **Interface/context rows are charged separately.** For W3, source and
   replacement share the observation map (3 rows), read map, and controller rows
   (open-loop: 1 controller state, 6 table rows at `read_values=3`; feedback:
   2 controller states, 8 rows at `read_values=2`). The region-side replacement
   advantage is 1 state / 1 bit / 2 rows; all constant context rows are reported
   rather than amortized away. No scalar total or bit-encoding convention is
   asserted.

### Theorem C1-9 (clock-free vs explicit-clock recovery and cost)

Let `chain_T` be the unary time-invariant region producing
`0^(T-1) 1^infinity` (states `0..T-1`, `lambda(s)=1` iff `s=T-1`,
`delta(s)=min(s+1,T-1)`).

1. **Free-clock layered vector.** At layer `t<T` the reachable source residual
   is unique, so `q_t=1`, `q=max_t q_t=1`, `b_free=0`, and the declared layered
   table has `sum_t q_t|A| = T` entries.
2. **Clock-free stationary exact cost.** `chain_T` has `T` reachable states,
   `ceil(log2 T)` persistent bits and `T` program entries. This is minimal:
   the output sequence has `T` distinct residual suffixes
   `0^(T-1)1^inf, 0^(T-2)1^inf, ..., 1^inf`, so any deterministic clock-free
   region needs at least `T` states; the construction attains it.
3. **Explicit phase port recovers the layered vector with charged clock.** The
   fixed-sequence acyclic phase source has `T+1` states, `ceil(log2(T+1))`
   bits, `T` entries and `T` phase events (a declared cyclic convention has `T`
   states and `ceil(log2 T)` bits). A time-invariant tagged region over
   `Phase_T x A x B` with one common state realizes the layered behavior with
   1 state, 0 bits and `T` tagged entries; its declared alphabet has size
   `T|A||B|` (vs `|A||B|`). Modular package: `T+2` states,
   `ceil(log2(T+1))` bits, `2T` entries. Joint product: `sum_t q_t + 1 = T+1`
   states, `ceil(log2(T+1))` bits, `T` entries.
4. **Feedback controller-side phase.** The same separation holds when the phase
   is needed by a feedback policy: a pass-through region plus a time-invariant
   controller emitting `0^(T-1)1^infinity` needs `T` controller states
   (`ceil(log2 T)` bits); the free-clock layered policy has `q=1`, 0 bits and
   `T` entries; an explicit phase port lets a 1-state controller key its action
   on `PHASE(t)` and charges the same clock source.
5. **Accounting conclusion.** For `T=1..4`, all relations
   `q <= N_T`, `b_free <= b_stat`, `b_stat <= b_free + ceil(log2 T)`,
   `modular_bits >= b_stat`, `modular_states >= N_T`, `joint_states >= N_T`,
   `modular_entries >= N_T|A|`, `joint_entries = N_T|A|` hold exactly in the
   witness table. Charging the explicit clock removes the free-clock bit
   advantage; without charging it, the phase information has merely moved to an
   uncharged scheduler/clock. No global clock is implicit in the theorem.

**Proof.** (1)-(2) by the residual-suffix lower bound and direct evaluation.
(3)-(4) by the tagged-region construction and the Round 7 clock-source lemma:
at each prefix of the unique fixed phase sequence the source must enable the
next distinct phase event and nothing else, requiring `T+1` reachable states
(linear/acyclic) or `T` states (cyclic periodic convention); tagged events are
distinct per layer so `T` entries are needed. (5) is arithmetic on the exact
table. ∎

**Witness table (from `results.json`, exact).**

| T | chain prefix | free-clock layered `(q,q_t,b_free,entries)` | clock-free stationary `(states,bits,entries)` | explicit modular `(states,bits,entries)` | joint `(states,bits,entries)` | feedback policy controller states |
|---|---|---|---|---|---|---|
| 1 | 1,1 | (1,[1],0,1) | (1,0,1) | (3,1,2) | (2,1,1) | 1 |
| 2 | 0,1,1 | (1,[1,1],0,2) | (2,1,2) | (4,2,4) | (3,2,2) | 2 |
| 3 | 0,0,1,1 | (1,[1,1,1],0,3) | (3,2,3) | (5,2,6) | (4,2,3) | 3 |
| 4 | 0,0,0,1,1 | (1,[1,1,1,1],0,4) | (4,2,4) | (6,3,8) | (5,3,4) | 4 |

All accounting relation booleans are true for each row; the feedback policy
closed-loop output matches the chain sequence for each `T`.

---

## 8. Bounded exhaustive scan

Domain: all regions with states `{0,1}` (2 states, singleton initial in
`{0,1}`) plus all 1-state regions over `A={0,1}`, `B={0,1,2}`: 2592 + 9 =
2601 machines. Contexts (all strictly causal, so globally deterministic):

1. `open_full`: one-state open-loop controller offering all `A`, observation
   `(0,1,2)` identity (interface-testing).
2. `open_coarse`: same controller, observation `mu(0)=mu(1)=0`, `mu(2)=1`.
3. `fb_obs_coarse`: `Q={0,1}`, `U={0,1}`, read map = `mu_coarse`,
   `action=q XOR u`, update toggles on visible label 1; observation
   `mu_coarse`; observation-respecting.
4. `fb_raw_coarse`: same controller table keyed by raw outputs (read map
   identity), observation `mu_coarse`; raw-reading, not observation-respecting.
5. `fb_raw_full`: same raw-reading controller, observation identity
   (injective, hence observation-respecting).

Scopes: exact stationary and exact horizon 2. Exact scan summary (all exact
finite counts, no sampling):

| context | mode | profile groups | response-equal pairs | cost violations | hierarchy violations | strict `C_arb<C_quot` | interface-testing violations | direct sample mismatches |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| open_full | stationary | 873 | 42,768 | 0 | 0 | 0 | 0 | 0/24 |
| open_full | h2 | 225 | 47,952 | 0 | 0 | 0 | 0 | 0/24 |
| open_coarse | stationary | 148 | 298,520 | 0 | 0 | 384 | 0 | 0/24 |
| open_coarse | h2 | 40 | 322,712 | 0 | 0 | 384 | 0 | 0/24 |
| fb_obs_coarse | stationary | 148 | 298,520 | 0 | 0 | 384 | 0 | 0/24 |
| fb_obs_coarse | h2 | 40 | 322,712 | 0 | 0 | 384 | 0 | 0/24 |
| fb_raw_coarse | stationary | 542 | 254,974 | 0 | 0 | 304 | 0 | 0/24 |
| fb_raw_coarse | h2 | 46 | 296,438 | 0 | 0 | 448 | 0 | 0/24 |
| fb_raw_full | stationary | 873 | 42,768 | 0 | 0 | 0 | 0 | 0/24 |
| fb_raw_full | h2 | 225 | 47,952 | 0 | 0 | 0 | 0 | 0/24 |

Observation-respecting congruence scan (stationary, grouped by open-loop
`mu`-profile with the same observation map):

| context | observation-respecting | open groups | violation groups | violating pairs |
|---|---:|---:|---:|---:|
| fb_obs_coarse | yes | 148 | 0 | 0 |
| fb_raw_full (injective) | yes | 873 | 0 | 0 |
| fb_raw_coarse | no | 148 | 132 | 45,570 |

The scan is supporting finite evidence, not proof of the general statements;
its caps are explicit and no search exceeds two states.

---

## 9. Relation to Round 4 and Round 7 results

- **Round 4 (`context4_collapse`, `context4_partial`, `context4_composition`).**
  Setting controller `Q={0}` with action independent of the output recovers the
  Round 4 finite-horizon/stationary environment-restricted response collapse.
  Round 4 Theorem 1 is the special case of C1-4 with no feedback memory and no
  partial-observation feedback loop. Round 4's observation-difference
  counterexample is the ancestor of W2; C1-3 sharpens it to an exact
  observation-respecting congruence condition plus raw-reading failure. Round
  4's hierarchy `C_arb <= C_part <= C_quot` still applies; this lane defines
  and computes the full-interface `C_quot` explicitly and gives a new
  all-states-reachable partial-observation/feedback strict witness W3. Round
  4's finite-horizon vs stationary, distributional vs pointwise, and initial-set
  boundaries are reproduced in clock-free form in C1-5/C1-8.
- **Round 7 (`round7_clockfree_theory`, `round7b_async`, `round7b_observe`).**
  T1 normal form is the Round 7 unclocked open-loop interface collapse in the
  presence of partial observation/feedback. T1/C1-4 reduce to Round 7 Theorem
  A when observation is total and there is no feedback memory. C1-9 recovers
  Round 7 Theorem B's explicit phase-clock region vector and cost relations on
  the chain witness; the cyclic/acyclic clock convention distinction matches
  Round 7's declared convention. Round 7B's zero-delay feedback identification
  criterion is the event-structure version of the 0/1/many solution-set
  semantics in C1-2; delayed feedback corresponds to strictly causal controllers
  and acyclic wiring. Round 7B observation/control events are special cases of
  partial-observation interface maps.
- **What is new here (relative scope only; external source novelty is audited
  separately).** A single exact clock-free theorem packaging feedback solution
  semantics, partial observation, intrinsic-class collapse, scope lattice,
  quotient-vs-arbitrary strictness, and interface/clock accounting; the exact
  observation-respecting feedback congruence boundary; and explicit finite
  certificates and cost vectors. The collapse itself is classical feasible-set
  invariance, not a new algebraic invariant.

---

## 10. Strongest objection, limitations, open risks

**Strongest objection.** The contextual collapse theorem is a feasible-set
invariance argument: once "valid in context" is defined solely by the declared
context profile, collapse for intrinsic classes is tautological. The lane's
content is the precise clock-free partial-observation/feedback semantics, the
congruence boundary, the strict partial-observation quotient gap, and exact
accounting, not a new complexity lower bound. Also, the scan covers only
two-state regions and five curated contexts; it is bounded supporting evidence,
not a universal proof.

**Limitations / assumptions.**

- Regions in the primary theorem are total deterministic Mealy transducers;
  partial blocking interface processes are mapped through the interface normal
  form and the bus bridge. General nondeterministic regions are represented only
  through set-valued feedback solution families, not separately enumerated.
- The external observer sees `mu(b)`, not arbitrary `zeta(q,u,b)`. Adding
  controller-state dependence to the observation is a straightforward extension
  of the profile definition; the congruence condition would then require the
  observer and controller updates to factor through the same observational
  equivalence. This lane does not build witnesses for state-dependent zeta.
- Well-definedness is declared reachable-state-based for operational closure;
  global well-definedness is reported and shown to be strictly stronger.
  Infinite-state, timed, stochastic, or continuous feedback is outside scope.
- Full-interface quotient `C_quot` is one relative class; context-congruence or
  don't-care closed covers (`C_part`) are not recomputed here (Round 4 already
  provides the non-transitive `S_3` closed-cover witness and hierarchy). A
  context quotient could be smaller than the full-interface quotient; that is a
  different relative class.
- Distributional results use exact rational laws for iid fair inputs and
  lengths 1–4 explicitly; uniformity for all lengths is proved by the
  triangular-bijection argument, not by extrapolating from finite lengths.
  General non-iid input laws or initial weightings are covered by the general
  profile definition but not exhaustively scanned.
- Cost entries are counted as declared lookup rows, not bit-level encodings;
  state-label/bit rounding and shared-program/amortized accounting are separate
  conventions (Round 4/7). Clock source sharing across multiple regions is not
  modeled here; Round 7B shared synchronized clocks remain a separate result.
- The feedback phase-policy witness verifies the same sequence and controller
  state counts as the region chain; it does not enumerate all possible
  controller implementations beyond the displayed tables.

**Open risks / next experiments.**

1. Audit whether a state-dependent external observation `zeta(q,u,b)` or
   multi-party feedback composition changes the exact congruence condition;
   likely it becomes a common-observation bisimulation condition, but no witness
   is built here.
2. Combine with Round 4's partial/don't-care closed-cover semantics to give a
   clock-free `C_part` hierarchy witness and check whether min closed cover
   remains NP-hard under feedback coupling (Round 4 hardness reduces to graph
   coloring; feedback may alter the compatibility relation).
3. Independent adversarial replication (lane C4) should rerun the 2601-machine
   scan and check the quotient witness, raw-reading witness, and clock table
   from a clean worktree; source/novelty audit is lane S1's job.
4. Full Lean formalization of C1-4/C1-3 core lemmas is lane C3's scope; this
   lane supplies exact finite certificates and proof text.
5. Extend exact accounting to amortized/shared clocks and shared observation
   ports across many regions; the current vector deliberately keeps each
   context row separate and makes no scalar claim.

---

## 11. Files, results hash, reproduction

`python3 -m experiments.round8_partial_feedback.run_all` writes
`results.json` and `manifest.json` deterministically. Current hashes are
recorded in `manifest.json`; `results.json` SHA-256 is
`ce6ee8abcf9e11f9ecc331b6acb0e7b48a1cd17aa451c88f5dc6560d2045eab3`
(25,532 bytes). `tests/test_round8_partial_feedback.py` verifies the manifest
hashes, all key witness values, scan counts, and exact checks by rebuilding
results.
