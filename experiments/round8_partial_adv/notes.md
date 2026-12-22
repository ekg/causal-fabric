# Round 8 lane C4 — independent adversarial audit of target C

Status labels: **proved**, **independently reproduced**, **numerically supported**, **conjectural**, **refuted**. Every assertion in this lane is an exact finite computation on bounded objects (integer/Boolean/finite trace sets, exact `Fraction` distributions); no floating point, random sampling, timing claims, or asymptotics are used.

Owner: lane C4 (`experiments/round8_partial_adv/`, `tests/test_round8_partial_adv.py`).

## 0. Reproduction

```bash
python3 -m experiments.round8_partial_adv.run_all
python3 -m pytest -q tests/test_round8_partial_adv.py
```

`run_all` writes `results.json` (~24 kB) and `manifest.json` (source SHA-256s) in about 2 s; the 12-test suite runs in about 4 s.  No sibling Round-6/7/8 module is imported.  All solvers in this lane are fresh implementations; prior rounds are compared only by copied values (e.g. the Round-4 S3 fixture and Round-6 P-W/P-W2 semantics).

## 1. Model and definitions used for the audit

### 1.1 Time-invariant interface process (event trace semantics)

A finite process is `P = (S, S0, Sigma, delta)` with nonempty states and initial set and a **partial deterministic** transition `delta: S x Sigma -> S` (undefined event = blocked).  There is no global time index.  `Tr_h(P)` is the set of raw event words length `<= h` from `S0`; `En(s)` is the set of enabled events.  Cost is reported as `(reachable states in layers 0..h, ceil_log2 states, enabled entries out of layers 0..h-1, layer sizes)`.

### 1.2 Static event observation vs time-indexed output schedule

Two observation semantics are kept strictly separate:

* **Static event observation** (`pi_O: Sigma -> O U {HIDDEN}`): observed language is the projection of raw traces (`Obs_h(P)`).  This is the Round-7 interface convention.  Unless stated otherwise, `h` bounds **raw global events**; Section 3.3 also tests the alternative observed-event horizon.
* **Time-indexed output schedule** (Round-6 style): a total deterministic Mealy source with maps `mu_t: B -> O_t U {DC}`; `DC` is a free wildcard at step `t`, non-DC symbols must match the source.  This schedule is *not* an event observation map: it can constrain different steps with different maps.

### 1.3 Bus composition and feedback readings

Bus composition is synchronous shared-event product: global event `e` is enabled at a product vector iff every component projecting `e` enables its local projection; components without a projection stutter.  Cyclic buses are allowed and are the event-semantics reading of feedback.  Two other feedback readings are audited separately: instantaneous algebraic equations `a=f(b), b=g(a)` (and three-variable cycles) with all/least/greatest/unique solution semantics, and one-slot delayed feedback `a_t=b_{t-1}, b_t=a_t` with a declared initial token.

### 1.4 Partial/don't-care specification semantics

Fresh `PartialSpec`: states, inputs, total or DC-successor transitions, outputs in `{0,1,DC}`, nonempty initial set.  Compatibility is the greatest fixed point of Paull-Unger pairwise compatibility (a free DC output or DC successor imposes no constraint).  A **closed cover** is a family of pairwise-compatible blocks covering all states such that for each block `B` and input `a`, the set of specified successors `delta(B,a)` is contained in at least one block.  A **partition congruence** is a partitioning into compatible blocks with all specified successors of a block in one block.  These are distinct from the source-state presentation quotient and from situation-level quotients.

### 1.5 Initial sets, exact and distributional validity

Per-initial validity uses an explicit correspondence `rho0: S0^R -> S0^M` and equality per initial; union-language validity checks only the union of observed traces.  Exact validity is pointwise per initial and input word.  Distributional validity is compared on exact `Fraction` distributions over observed traces from a declared distribution over initial states (no event probabilities are assumed).  Per-step marginals and joint trace distributions are distinguished.

## 2. What was independently confirmed (positive results)

### 2.1 Raw trace compositionality and observation projection

`checks.bus_trace_formula_check` enumerates all 85 partial deterministic processes with 1 or 2 states over 2 events, 3 bus layouts (shared identity, private disjoint, asymmetric stutter), horizon 2:

* `Tr_h(P ⊗ Q) = {w in E^{<=h} : pi_i(w) in Tr_h(P_i) all i}`: **21,675** checks, **0 mismatches**;
* projection commutes with composition (`Obs(comp) = {project(w) : w in Tr(comp)}`) over 4 static observation maps: **86,700** checks, **0 mismatches**.

This reproduces the raw-trace substitutivity theorem of Round 7 on an independent implementation.  `feedback.event_bus_determinism_check` additionally checks 85 shared-event cyclic products: 0 trace-formula mismatches; the product transition is a deterministic partial function per global event.

### 2.2 Fresh partial/don't-care closed-cover reproduction

`partial_cover_scan` rebuilds S3 from scratch:

| quantity | value |
|---|---|
| compatibility pairs `0~1`, `0~2` | true / true |
| compatibility pair `1~2` | false |
| minimum closed cover | 2 states, 1 bit, unique `{0,1},{0,2}` |
| minimum partition congruence | 3 states, 2 bits (identity) |
| independent brute-force raw replacement | 2 states, 1 bit (1-state examined 2 candidates, none; 2-state hit after 25 examined) |

Exhaustive 1-input scans over outputs `{0,1,DC}`, all states initial:

| states / transitions | specs | strict closed-cover < partition gaps |
|---|---|---|
| n=2 total | 36 | 0 |
| n=2 free-DC successor | 81 | 0 |
| n=3 total | 729 | 6 |
| n=3 free-DC successor | 1728 | 6 |

All six n=3 total-transition gaps are isomorphic under state relabeling to S3 (one canonical class).  This agrees with the Round-4/6 finite classification and independently confirms that under free DC/don't-care, minimum arbitrary replacement is a closed-cover object, not a partition/quotient of the source presentation.

### 2.3 Feedback algebra/table facts

Fresh enumeration of all 16 one-bit zero-delay pairs `a=f(b), b=g(a)`:

* 0 solutions: **2** pairs — `(id, not)`, `(not, id)`;
* 1 solution: **12** pairs;
* 2 solutions: **2** pairs — `(id, id)` with `(0,0),(1,1)`, `(not, not)` with `(0,1),(1,0)`.

Pairwise satisfiability does **not** imply global satisfiability: `a=b, b=c, c=1-a` has 2 solutions for each of the 3 pairs but 0 global assignments.  One-slot delayed feedback `a_t=b_{t-1}, b_t=a_t` has a unique trajectory for each declared token; token 0 yields all `(0,0)`, token 1 yields all `(1,1)`.  Shared-event bus trace semantics (15 words at horizon 3) strictly contains both least-fixpoint (4 words) and greatest-fixpoint (4 words) traces.  These are three genuinely different feedback semantics on the same consistent-wire components.

### 2.4 Phase-clock cost conventions and bare-tick bounds

`clock.phase_clock_cost_table(8)`:

* acyclic quiescent source: `T+1` states, `ceil_log2(T+1)` bits, `T` entries;
* cyclic T-state source: `T` states, `ceil_log2 T` bits, `T` entries;
* bit difference is exactly at `T in {1,2,4,8}` for `T <= 8` (matches Round-7 convention split).

Bounded source search: minimal acyclic source at `T=1` is 2 states (7 candidates examined); at `T=2` is 3 states (all k<3 exhausted before hit); at `T=3` no source with `<= 2` states exists (8+729 candidates examined), while the explicit construction has 4 states.  The `T=3` statement is bounded (`k<=2`) and is not a proof that `k=3` is impossible.

Bare tick:

* Bundled constant tick coordinate relabeling on the 3-state chain preserves trace bijection and full cost profile (6 traces horizon 5; both 3 states / 2 bits / 5 entries).
* Independent hidden local tick on the chain output `001` at `T=3` under an IO-step driver: no matching region with 1 state (8 candidates examined) or 2 states (729 candidates examined); the explicit 3-state source matches.  This is bounded negative evidence (k<=2) for the narrow claim; hidden tick events still add declared alphabet entries and need an explicit horizon convention.

### 2.5 Finite-horizon cycle reuse (definitional warning)

Source chain `0 -o-> 1 -o-> 2` (blocked), initial `{0}`, total observation, horizon 2 has observed language `{(),(O,),(O,O)}`.  The naive per-state observed residual languages at horizon 2 are 3 distinct sets (`{(),O,OO}`, `{(),O}`, `{()}`), but a 1-state `o`-loop matches the horizon-2 language exactly at 0 bits (2 entries).  At horizon 3 the loop overproduces `OOO` while the source does not.  Conclusion: horizon-bounded quotient/minimum must be defined at the **situation (layer, state) level** relative to a declared horizon, not by source-state presentation residuals; this is a definition pitfall, not a refutation of the situation-congruence collapse for functional open-loop behavior.

## 3. Counterexamples and refuted overclaims

Each item below is a concrete finite witness verified by the lane code; the falsified statement is stated in the narrow form the witness refutes.

### 3.1 Observed-language equality is not a congruence (hidden-shared partner)

Processes `P` (alphabet `{h,a}`; `h` hidden, `a -> A`) and `P'` (same alphabet, no `h` transition) have equal `Obs_2 = {(),(A,),(AA)}`.  Partner `Q` sees `h` and `o` and emits visible `o` after `h`; global `h` is hidden.  Then `Obs_2(P⊗Q)` contains `(O,)`, `(O,A)`, `(A,O)`, `(O,O)` etc. while `Obs_2(P'⊗Q)` contains only `A`-words.  So local observed-trace equality is not substitutive when a partner observes a hidden event.

### 3.2 Observed-language equality is not a congruence even when the partner ignores hidden events (global horizon)

This is the strongest new horizon finding.  Take:

* `RP1`: states `0,1`, initial `0`, events `{v,h}`, transitions `0 -h-> 1, 1 -v-> 0`;
* `RP2`: states `0,1`, initial `0`, events `{v,h}`, transition `0 -v-> 1`;
* `RQ`: one state, events `{v,p}`, visible self-loops on `v` and `p` (never projects `h`).

With `pi_O(h)=HIDDEN`, `v->V`, `p->P`, both components have `Obs_2 = {(),(V,)}`.  Yet with global-event horizon 2, `RP1⊗RQ` has observed language `{(),(P,),(PP,),(V,)}` while `RP2⊗RQ` additionally has `(P,V)` and `(V,P)`.  Reason: in `RP1` the hidden `h` consumes one unit of global horizon before `v`, so a length-2 global word cannot contain `h`, `v`, and partner `p`; in `RP2` it can.  A bounded scan over 9 pairs × 85 restricted partners (765 checks) has **96 mismatches**.

A second horizon convention does not rescue finite-raw equality: under an **observed-event horizon** (hidden events free), `RP1` and `RP2` already differ at observed horizon 2 (`{(),V,VV}` vs `{(),V}`), and `P_hidden_then_obs` vs `P_empty` are equal under raw horizon 1 (`{()}`) but differ under observed horizon 1 (`{(),O}` vs `{()}`).

**Precise replacement:** raw trace equality `Tr_h(P)=Tr_h(P')` up to a declared global-event horizon *is* substitutive (Section 2.1).  Observed-language equality needs either an unbounded/length-refined observed equivalence, or the theorem must explicitly declare that hidden events do not consume horizon, or constrain contexts beyond "does not observe hidden events".

### 3.3 Observed-language state quotient is not right-congruent on hidden events

Three-state witness with `o` observed, `h` hidden:

* transitions `1 -h-> 2`, `2 -o-> 0`, `2 -h-> 0`, initial `{1}` (all three states reachable);
* `Obs_4(1) = Obs_4(2) = {(),(O,)}`, `Obs_4(0) = {()}`;
* hidden transition targets: from state 1 to 2, from state 2 to 0, which lie in different observed-language classes.

Thus the equivalence “same observed language from the state” is not a right congruence for hidden events; no deterministic quotient transition on `h` is well-defined on the merged class `{1,2}`.  A separate explicit 2-state single-initial replacement realizes the target observed language `{(),(O,)}` at horizon 2 (all 4 one-state processes fail), so the issue is quotient construction well-definedness, not replacement nonexistence.  A valid quotient requires bisimulation/congruence or an observation-closed construction.

### 3.4 Time-indexed DC observation cannot be transferred to static clock-free event observation

Source Mealy `R`: one input `a`, states `0 -> 1` with raw output `0` from state 0 and raw output `1` from state 1 (self-loop), horizon 2, raw outputs `{0,1,2}`.

* Time-indexed schedule `mu_0 = DC` (wildcard for all outputs), `mu_1 = identity`: one-state constant-`1` machine is valid (`min_states = 1`, 0 bits); constant `0`, constant `2` and sequence `(2,1)` probe validity pattern is `{const0:false, const1:true, const2:false, seq21:true}`.
* Static event observation identity (`0->0,1->1,2->2`): no one-state machine is valid; source itself is a valid 2-state replacement (`min_states = 2`, 1 bit).
* All 15 static symbol observation maps up to relabeling/hiding (4 injective) were enumerated: **0** reproduce the time-indexed validity pattern.  If a static map merges 0 and 1 it accepts the invalid constant-0 replacement; if it distinguishes them it rejects the valid constant-1 replacement.

Conclusion: Round-6 time-indexed partial observation/don't-care numbers do not silently define a clock-free static-observation model.  Emulating a time-dependent mask requires phase/time tags in event labels or an explicit observer clock, whose alphabet/state/program cost must be charged.

### 3.5 Initial sets: union-language validity can understate per-initial cost

Source `R` has two initial states `{0,1}` each enabling one observed event: state 0 enables `o0` (self-loop), state 1 enables `o1` (self-loop); horizon 1, identity observation.

* Union observed language `{(),(O0,),(O1,)}` is matched by 1-state nondeterministic `M1` enabling both events (cost 1 state, **0 bits**, 2 entries).
* `M1`'s single-initial language `{(),O0,O1}` matches neither source initial's per-initial language (`{(),O0}` and `{(),O1}`), so it fails per-initial equality.
* Explicit 2-state `M2` (`0 -o0-> 0`, `1 -o1-> 1`, initial `{0,1}`, `rho0: 0->0,1->1`) matches per-initial equality (cost 2 states, **1 bit**).  All 4 one-state processes give 0 per-initial hits.

A theorem using only union-language equality can accept a replacement that is invalid under per-initial correspondence; the initial map and per-initial quantifier must be declared.

### 3.6 Exact vs distributional semantics

**Per-step marginals vs joint traces.**  Two 2-initial-state deterministic processes over observed outputs `{0,1}`:

* `A_constant`: state 0 outputs `0` forever, state 1 outputs `1` forever; uniform initial distribution gives trace distribution `{00: 1/2, 11: 1/2}`;
* `B_alternating`: state 0 emits `0` then toggles to state 1 (`1`), state 1 emits `1` then toggles to 0; uniform initial gives `{01: 1/2, 10: 1/2}`.

Per-step marginals are `{0: 1/2, 1: 1/2}` at both steps for both processes, yet full trace distributions differ.  The observable equality statistic `z = [y0 == y1]` is deterministically `1` for A and `0` for B, so a feedback/history-dependent observer separates them even though no single-step marginal does.  Distributional equality must be declared over joint trace distributions, and is not preserved by history-dependent feedback observers if only marginals are matched.

**Zero-weight initial states.**  Source with two initials emitting distinct observed events; declared weights `{0: 1, 1: 0}` give source weighted distribution `{('0',): 1}`.  A one-state replacement emitting `o0` matches this distribution at horizon 1 (1 state, **0 bits**, 1 entry), while exact per-initial validity requires 2 states (**1 bit**); exhaustive 4 one-state processes give 0 per-initial hits.  If weights are required strictly positive, zero-weight support holes disappear, but per-initial vs aggregate support still differ (union-language witness 3.5).

### 3.7 Feedback well-definedness is not a single property

* Instantaneous Boolean table (Section 2.3) has 0, 1, and 2 solutions across the 16 pairs.  “Feedback is automatically well-defined” is false, and even “unique or none” is false (2 nonunique pairs).
* Pairwise well-definedness does not imply global well-definedness (`a=b, b=c, c=1-a`: all pairs 2 solutions, global 0).
* State nonuniqueness ≠ observation non-well-definedness: `id/id` has two state solutions; with a coarse one-symbol observation of the current output both yield the same observed output `O`, but under a two-step time-indexed observation (coarse `t0`, raw `t1`) the solutions yield two distinct observed traces `(O,0)` and `(O,1)`.  Well-definedness must be declared over the observation map and horizon.
* Event-bus feedback is deterministic per global event (85 products checked) but its trace semantics is not least-fixpoint or greatest-fixpoint semantics (15 vs 4 vs 4 words at horizon 3).  A theorem must fix one reading.
* Delayed feedback is well-defined only after the initial token is declared; token 0 vs 1 yield different trajectories (`all0` vs `all1`), so a hidden token is a hidden initial-state resource that must be charged.

### 3.8 Explicit phase lower bound is observation-relative

Source with states `S0,S1`, inputs `{0,1}`: `S0` outputs raw `0` on either input and moves to `S0` on input `0`, `S1` on input `1`; `S1` outputs raw `1` on either input and self-loops; horizon 2.

* Full raw observation layered observed residuals: `[1,2,1]`, `q = max = 2`;
* constant output observation (all raw outputs map to one symbol `O`): residuals `[1,1,1]`, `q_obs = 1`;
* with a fixed sequence phase source, the phase-tagged region with full observation needs 2 states (exhaustive 1-state phase-region candidates = 0; explicit 2-state region realizes all 4 length-2 source event traces exactly);
* under constant observation a 1-state phase-tagged region suffices (8 phase-tagged raw event traces all project to `O,O`; observed language `{(),(O,),(O,O)}`).

An unqualified “explicit phase clock region minimum = `q=max_t q_t`” statement is false under partial observation unless `q` is computed from **observed** residual classes and the observation map is declared.  This is a correction/clarification, not a refutation of the Round-7 full-observation theorem.

## 4. Bounded-checks summary table

| check | scope | result |
|---|---|---|
| bus trace formula | 85×85×3 layout pairs, horizon 2 | 21,675 checks, 0 mismatches |
| observation projection commutation | same + 4 maps | 86,700 checks, 0 mismatches |
| observed congruence counterexample | P/P' + hidden partner | separated |
| restricted partner scan (global horizon) | 9 pairs × 85 partners | 765 checks, 96 mismatches |
| minimal restricted-partner witness | RP1/RP2/RQ | separates at global h=2; raw-horizon pair differs at observed h=2 |
| horizon convention witness | P_hidden_then_obs vs empty | raw h=1 equal; observed h=1 differs |
| observed quotient right-congruence | 3 states, 1 hidden event | fails on class {1,2}; 1-state replacement 0/4; 2-state exists |
| S3 closed cover | 3 states, 1 input, DC output | cover 2/1 bit vs partition 3/2 bits; brute 2 states |
| exhaustive partial scans | n=2,3 total/free | 36/81/729/1728 specs; gaps 0/0/6/6; all six n=3 total gaps isomorphic to S3 |
| time-indexed vs static | 15 static maps, 3 one-state candidates, 2 probes | time min 1; static identity min 2; 0 maps match validity pattern |
| finite-horizon cycle reuse | chain o,o horizon 2/3 | naive state classes 3 vs 1-state loop 0 bits; loop fails h3 |
| initial-set union vs per-initial | 2 source modes, 1 input | M1 1 state/0 bits union-valid; per-initial 2 states/1 bit; 0/4 one-state hits |
| exact vs distributional | 2-mode uniform + zero weight | marginals equal / joints differ; zero-weight min 1 vs exact 2 |
| feedback pair table | all 16 Boolean pairs | 2 unsat / 12 unique / 2 nonunique |
| pairwise vs global | 3 cyclic equations | pairs 2 solutions each; global 0 |
| event bus vs fixpoint | 1-state consistent wire, h=3 | 15 vs 4 vs 4 words; bus contains both |
| event bus determinism | 85 small products | 0 trace-formula mismatches |
| clock source conventions | T=1..8 table; k search T=1,2; T=3 k<=2 | bits differ at 1,2,4,8; min 2,3 states; T=3 no k<=2 |
| phase partial-observation witness | 2-state source, horizon 2 | q full [1,2,1] vs partial [1,1,1]; full region 2 states, partial 1 |
| hidden tick bounded search | k=1,2; T=3; alphabet {io0,io1,tick} | 8+729 candidates, 0 matches; 3-state source matches |
| bare tick relabeling | 3-state chain horizon 5 | trace bijection; identical 3 states/2 bits/5 entries |

## 5. Adversarial claim checklist (what a valid target-C theorem must state)

The following candidate claim forms were tested; statuses are in `claims.tsv`:

1. **Raw trace composition/substitutivity** — supported (independently reproduced, bounded).
2. **Observed-language equality as a congruence** — refuted in both horizon readings (3.1–3.3).
3. **Observed-language state quotient well-definedness** — refuted (3.3); quotient must be congruence/bisimulation/situation-level.
4. **Quotient vs arbitrary replacement** — strict gap exists under free don't-care (S3: cover 2 vs partition 3; arbitrary 2), and state-level residual count can exceed minimum under finite-horizon cycle reuse (2.5); source presentation quotient is not the model-independent cost.
5. **Time-indexed partial observation transfers to clock-free static observation** — refuted (3.4); phase/time tags or observer clock must be charged.
6. **Initial sets: union-language suffices** — refuted (3.5); per-initial correspondence required.
7. **Exact vs distributional equality interchangeable** — refuted (3.6); support/weights, joint vs per-step, and per-initial vs aggregate must be declared; a history-dependent observer separates marginal-equal processes.
8. **Feedback automatically well-defined / state-unique** — refuted (3.7); instantaneous equations have 0/1/2 solutions; pairwise ≠ global; observation/horizon relative; event-bus vs fixpoint semantics differ; delayed token must be declared.
9. **Explicit phase clock region minimum = observation-independent q** — refuted (3.8); use observed residual classes.
10. **Bare tick cannot beat stationary cost** — narrow bundled relabeling reproduced; bounded hidden-tick search found no k<3 match; hidden events still consume declared alphabet/entries and horizon convention must be fixed.
11. **Hidden clock/phase** — no free clock may be hidden in phase labels, internal events, or time-indexed observation schedules: each must be charged as alphabet/entries/state/observer protocol; see 2.4, 3.4, 3.8.

## 6. Open risks and limitations

* All results are bounded finite checks.  The n<=3 partial-spec classification and the k<=2 hidden-tick/phase-region searches are supporting evidence, not general impossibility proofs.
* The observed-congruence counterexample depends on a global-event horizon counting hidden events.  If a target-C theorem intentionally chooses unbounded traces or an observed-event horizon, the counterexample no longer applies as stated; that choice must be written in the theorem and then the observed-event-horizon witness (3.2) shows finite raw truncation is still insufficient.
* S3 is a don't-care/partial-spec witness; it is not claimed to be realizable as a static event observation map without a partial specification/don't-care layer.  Section 3.4 shows why the distinction matters.
* Distributional semantics here assumes randomness only over initial-state weights.  If events themselves have probabilities, additional state-cost separations may exist; the declared support/weights caveat remains.
* Feedback semantics is parameterized (event product vs algebraic all/least/greatest/unique vs delay token); no claim is made that one is the uniquely correct semantics.  The audit only refutes unqualified statements.
* No source/novelty claim is made in this lane; source audit is lane S1.

## 7. Recommended next step

C1/C2 should state the target-C theorem with explicit clauses for: (i) raw vs observed trace equality and horizon counting convention; (ii) per-initial correspondence `rho0`; (iii) static observation map vs time-indexed schedule and charged phase labels/observer clock; (iv) situation-level vs state-level quotient and partial/don't-care closed cover; (v) distributional support/joint semantics; (vi) feedback reading and observation-relative well-definedness.  Re-run this lane's witnesses as regression tests against any proposed definition; the `results.json` summary already encodes the current pass conditions.

---

## 8. Round-8 follow-up: independent audit of C1 (`round8_partial_feedback`)

Read-only source: `/home/erikg/causal-fabric/experiments/round8_partial_feedback/notes.md` and `claims.tsv` on main (`00911b6`). Audit code: `experiments/round8_partial_adv/c1_audit.py`, a fresh implementation of C1's total-Mealy region / controller / context solution-set semantics, profiles, costs and full-interface quotient. No C1 code is imported by the lane or its tests. `run_all` now includes the C1 audit; `results.json` carries `c1_audit` and `c1_audit_verdict`.

### 8.1 Verdict

**Narrow refute + core pass:** `REFUTE_NARROW_C1_7__PASS_CORE_C1_2_3_4_5_6_8_9_10_11`.

- **Pass (independently reproduced exactly):** C1-1 normal form for total functional Mealy/atomic bus, C1-2 feedback trichotomy/delayed/initial-state witness, C1-3 raw-reading witness and observation-respecting condition, C1-4 feasible-set collapse for deterministic finite-horizon/stationary scopes, C1-5 scope separations, C1-6 quotient inequality and W3 strict gap, C1-8 initial-set/accounting, C1-9 chain/clock table T=1..4, C1-10 bounded 2601-machine scan counts.
- **Refute (finite-horizon):** C1-7 / Corollary "interface-testing implies `C_arb = C_quot`" is false as an unrestricted claim when the declared scope is a finite horizon. Two total-Mealy witnesses over C1's own scan alphabet `A={0,1}, B={0,1,2}`:
  - `R_h1` (2 states, horizon 1): state 0 outputs 0 on both inputs and transitions to state 1; state 1 outputs 1. Depth-1 profile from initial state 0 is identical to the 1-state constant-0 region (depth 1 does not observe the boundary-layer state 1); `C_arb=1 state/0 bits`, full quotient has 2 classes, `C_quot=2 states/1 bit` in `open_full` (injective observation, all inputs offered).
  - `R_h2` (3 states, horizon 2): state 0/1 output 0, state 2 outputs 1, chain 0->1->2; depth-2 profile equals constant-0 (state 2 is reached on the boundary layer after two transitions), `C_arb=1 state/0 bits`, full quotient 3 classes, `C_quot=3 states/2 bits` in `open_full`; at horizon 3 the profile differs from constant-0. This lies inside C1's scan alphabet and horizon-2 scope, only outside the scan's 2-state cap.
  - **Why:** C1 `finite_horizon_root_key` depth `h` observes outputs at layers `0..h-1` and does not constrain the boundary layer `h`, while `reachable_report`/`region_cost` for horizon `h` counts region states reached in layers `0..h` (including the boundary layer). A valid finite-horizon candidate can redirect/merge boundary transitions; the full-interface quotient cannot. C1-4 collapse and C1-6 inequality `C_arb <= C_quot` are untouched; strict inequality is not exclusive to partial observation/feedback. C1-7 should be restricted to stationary scope (or the horizon/profile convention adjusted so boundary states are constrained/costed consistently).

### 8.2 Proof versus finite-restricted assessment

- **C1-4 is actually proved for its declared deterministic finite-horizon and stationary scopes**, not merely finite-restricted: the proof is a valid feasible-set-invariance argument (nearly tautological once validity is defined by the declared response profile). Given profile set `Phi` and intrinsic candidate class, the set of valid candidates and hence their minimum candidate-only cost depend only on `Phi`.
- **It is not a new existence/uniqueness theorem:** it assumes the declared profile and intrinsic class and does not establish minimal-realization existence for arbitrary presentations, nor an independent lower bound. For distributional scope, notes correctly remark that the profile must be weighted/indexed; C1's `profile_key` is unindexed (loses initial weights), so it cannot by itself decide full-law distributional validity. For set-valued stationary scope, C1's implementation only returns a deterministic key or a state-name ill-defined marker; set-valued stationary families are asserted in the proof, not defined/computed recursively, and the 2601 scan uses strictly causal contexts (all unique solutions), so set-valued stationary collapse is not finitely verified.
- **Finite scan status:** fresh `audit_scan_reproduction()` enumerates the same 2601 machines (9 one-state + 2592 two-state) and reproduces every C1 scan summary exactly: `open_full` stationary 873 groups/42,768 pairs and horizon 2 225 groups/47,952 pairs; `open_coarse` 148/298,520 and 40/322,712 (384 strict gaps each); `fb_raw_coarse` 542/254,974 and 46/296,438 (304/448 strict gaps); 0 cost/hierarchy/direct-sample mismatches; congruence `fb_obs_coarse` 0, `fb_raw_full` 0, `fb_raw_coarse` 132 groups/45,570 pairs. It is bounded evidence only (max 2 states, singleton initial, five strictly causal contexts, stationary/horizon 2). The 3-state `R_h2` witness is exactly a case the cap misses.

### 8.3 C1 hypothesis reconciliation with C4 counterexamples

| C4 witness/axis | C1 status | Reconciliation |
|---|---|---|
| Observed congruence noncongruence with hidden-event horizon (RP1/RP2/RQ, global/observed horizon) | Outside primary C1 model | C1 regions are total Mealy: one raw output per external input step; no independent local hidden events consuming global horizon. C1 atomic bus events are `(u,a,b)`; hidden raw outputs still consume a step. If C1-1 were read as inheriting all Round-7 interface traces with hidden local events, our horizon witness refutes that reading; C1-1's stated normal form is functional over `A x B` only. |
| Raw-reading feedback failure (our observed congruence witness; C1 W2) | Inside C1; confirmed | C1-3's observation-respecting condition excludes raw-reading controllers; C1 W2 independently reproduced (open profiles equal stationary/h2; raw feedback separates on word 00; observation-respecting feedback equal; both strictly causal). |
| Observed-language quotient not right-congruent on hidden events | Not C1's quotient | C1 defines `C_quot` as full raw Mealy congruence (always well-defined for total Mealy), not observed-language quotient. W3 independently reproduced (`C_arb=2 < C_quot=3`, 9 one-state candidates, all 3 source states reachable); our witness refutes an observed-language quotient extension, not C1's `C_quot`. |
| Time-indexed DC vs static event observation; S3 don't-care closed cover | Outside C1 model | C1 observation is static `mu: B -> O U {HIDDEN}`, not Round-6 time-dependent DC; no partial/free-transition DC. C1 notes do not recompute `C_part`; C4-05 remains an extension boundary. |
| Finite-horizon cycle reuse / boundary cost | New total-Mealy analogue hits C1 | Interface blocking witness is outside; total-Mealy `R_h1`/`R_h2` refute C1-7 interface-testing equality as above. C1-4 collapse and C1-6 inequality remain valid. |
| Initial-set union vs per-initial | Avoided by declaration | C1 declares initial sets and per-initial vectors (`R_two_consts`: 1 vs 2 states reproduced). Our 1-state nondeterministic union replacement is outside total Mealy (one raw output per input). Minor implementation nuance: C1 `candidate_min_cost` uses profile equality rather than the stated coverage for extra candidate initial states; minimum cost is unchanged because extra initial states can be dropped (our check records a candidate whose profile is a strict superset; cost 2, min still 1). |
| Exact vs distributional marginals/joint and zero-weight support | C1-5 agrees; C1-4 extension caveat | C1-5 output-marginal vs joint witness independently reproduced (uniform output laws TV 0 for lengths 1..4, joint TV 1, pointwise 00 differs, stationary costs 1 vs 2 states). C1-4 distributional extension requires weighted/indexed profile; unindexed `profile_key` cannot encode weights; our zero-weight C4 witness shows support/weight declarations are essential. |
| Feedback ambiguity: 0/1/many, pairwise/global, least/greatest, nonunique observation, delayed token | C1-2/C1-3 confirmed; multi-party outside | C1 declares one-region/one-controller solution-set semantics (`|Sol|=0` blocked, 1 unique, >1 set-valued); Boolean histogram `{0:2,1:12,2:2}` and delayed uniqueness reproduced. Pairwise/global multi-controller cycles and least/greatest fixpoint readings are outside C1; set-valued finite-horizon profile exists but set-valued stationary not implemented/scanned; our observation-relative well-definedness witness reinforces declaration need. |
| Hidden clock/phase: acyclic T+1 vs cyclic T, observation-relative q, bare tick | C1-9 consistent | C1-9 chain/clock table independently recomputed exactly for T=1..4 (modular/joint vectors, relations all true); acyclic T+1/cyclic T conventions match C4. C4 phase partial-observation witness (`q_full=2` vs `q_obs=1`) means any general explicit-clock `q` lower bound must be observation-relative; C1-9's chain has `q=1` and C1-3 profiles are observation-relative, so no conflict. |

### 8.4 Recommendation to C1 integration

Amend C1-7/Corollary interface-testing equality to stationary scope (or explicitly require horizon-complete raw residual constraints and exclude unconstrained boundary-layer states from both profile and cost). Add a clause that finite-horizon `C_arb` can be strictly below full quotient even under injective full observation; either include `R_h1`/`R_h2` as boundary witnesses or raise the scan cap to 3 states to catch the horizon-2 case. Label C1-4's distributional extension as requiring a weighted profile and its set-valued stationary extension as unformalized beyond the deterministic implementation. Clarify C1-1 is restricted to total functional Mealy regions/atomic `(u,a,b)` bus and does not cover arbitrary Round-7 interface processes with local hidden events.

Reproduction now includes:

```bash
python3 -m experiments.round8_partial_adv.run_all
python3 -m pytest -q tests/test_round8_partial_adv.py
```
