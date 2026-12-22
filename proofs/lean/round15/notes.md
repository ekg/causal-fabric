# Round-15 lane B4 (`lean-homeostasis`) — Lean core for endogenous homeostatic regulation, requisite variety and feedback minimality

File: `proofs/lean/Round15.lean` (namespace `ContextualProofs.Round15`).
Checker: `tests/test_round15_lean.py`.
Dependency: `Contextual.lean` import only (Lean 4.37.1 core, no Mathlib, no
`sorry`, no `admit`).  This lane owns only `proofs/lean/Round15.lean`,
`proofs/lean/round15/` and `tests/test_round15_lean.py`; `proofs/lean/lakefile.toml`
is not edited, so the checker builds `Contextual` and compiles with
`lake env lean Round15.lean`.

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every claim in this lane is a
kernel-checked Lean theorem over exact Boolean/integer/finite-type arithmetic;
no floating point, numerical scan, asymptotic extrapolation or biological
claim is used.

## 0. Objective and short answer

Provide a Mathlib-free Lean 4.37.1 core for Round-15 finite-state homeostatic
regulation and minimal-structure lemmas.  The file keeps four notions
explicitly separate:

1. **Endogenous sensor-conditioned control** — an action map factors through a
   declared sensor exactly when equal sensor readings imply equal actions; a
   constant sensor forces constant action; and an explicit two-state model
   separates exogenous disturbance-conditioned control from memoryless
   endogenous sensor-conditioned control.
2. **Requisite variety / finite regulator cardinality** — a finite pigeonhole
   lemma on injective maps `Fin m → Fin n`, exact cardinality lower bounds for
   sensors, internal states and actions realizing an injective required-action
   map, a Boolean-readout obstruction, and finite good-regulator / validity
   characterizations.
3. **Feedback, memory and finite-horizon restoration** — memoryless control is
   an exact one-memory-state special case, unit memory is equivalent to
   memoryless control, target-closed memory loops are persistent, reachability
   composes, and finite-horizon recovery composes with absorbing targets.
4. **Overgrowth resistance, fluctuation persistence, local tables and finite
   closure** — excess-supply obstruction, refusal sufficiency, persistence
   under arbitrary disturbance sequences, a finite-rank no-unbounded-growth
   obstruction, a set-point rank bound, entrywise Rule-54 local-table / ECA
   agreement, finite Boolean closure stabilization, and a two-state model
   separating persistence from declared maintenance.

The file contains **44 public theorem declarations** (the exact inventory
probed by `tests/test_round15_lean.py`), **12 private auxiliary theorems** and
**2 private definitions** (`skipFin`, `unskipFin`).  All declarations are
compiled by Lean 4.37.1; no declaration uses `sorry` or `admit`; every public
theorem depends only on `propext`, `Classical.choice`, `Quot.sound` or on no
axioms, never on `sorryAx`.

## 1. Conventions and definitions (explicit)

* **Iteration.** `iterateMap F 0 x = x` and `iterateMap F (k+1) x =
  F (iterateMap F k x)`; `private iterateMap_add` gives
  `iterateMap F (a+b) x = iterateMap F b (iterateMap F a x)`.
* **Target/closed set.** `ClosedUnder step P := ∀ x, P x = true →
  P (step x) = true`; `Persistent P step x := ∀ t, P (iterateMap step t x)
  = true`.  `RecoversWithin step P H x := ∃ t ≤ H, P (iterateMap step t x)
  = true`; `Reachable step x y := ∃ k, iterateMap step k x = y`.
* **Sensor conditioning.** `FactorsThrough act sensor := ∃ g,
  ∀ x, act x = g (sensor x)`.  `UniqueSafe step target x d u :=
  target (step x d u) = true ∧ ∀ v, target (step x d v) = true → v = u`.
* **Finite regulator.** `Injective f := ∀ a b, f a = f b → a = b`;
  `UniqueAdmissible T req := ∀ d u, T d u = true ↔ u = req d`;
  `ValidPolicy T f := ∀ d, T d (f d) = true`;
  `RealizedByRegulator req sensor lambda := ∀ d, lambda (sensor d) = req d`.
* **Memory feedback loop.** `memoryLoop step mu lam d s :=
  (mu s.1 s.2, step s.2 d (lam s.1 s.2))` on `M × X`.
* **Disturbance sequences.** `runSeq step seq 0 x = x`;
  `runSeq step seq (t+1) x = step (runSeq step seq t x) (seq t)`.
* **ECA/local table.** `ecaBit R l c h := Nat.testBit R (4*(if l then 1 else
  0) + 2*(if c then 1 else 0) + (if h then 1 else 0))`; `ecaStep R` and
  `tableStep T` act on `Int → Bool`; `rule54Table l c h := if c then (!l && !h)
  else (l || h)`.
* **Finite Boolean closure.** `SpeciesSet n := Fin n → Bool`;
  `leSet S T := ∀ i, S i = true → T i = true`;
  `cardSet S := List.countP (fun i => S i) (List.finRange n)`;
  `Inflationary Phi := ∀ S, leSet S (Phi S)`.
* **Declared maintenance.** `Maintains P step pert x :=
  Persistent P step x ∧ Recovers P step pert x`; `Recovers P step pert x :=
  ∃ t, P (iterateMap step t (pert x)) = true`.
* **Two-state countermodels.** `sepStep x d u := if x = 0 then (if u = d then
  0 else 1) else x` on `Fin 2`; `stateP s := decide (s = 0)`,
  `stateStep s := s`, `statePert s := if s = 0 then 1 else s` on `Fin 2`.

All statements are exact finite Boolean/integer arithmetic on declared finite
types (`Fin n`, `Fin n → Bool`, `M × X`, `Fin 2`, `Int → Bool`); there is no
infinite-state, stochastic, asymptotic or physical-energy assertion.

## 2. Public theorem inventory (exact count: 44)

**Sensor conditioning and invariant targets (9):**
`factorsThrough_iff_eq_on_fibers`,
`constant_sensor_implies_constant_action`,
`closedUnder_implies_persistent`, `persistent_all_iff_closedUnder`,
`closedUnder_intersection`, `fixed_point_implies_persistent`,
`unique_safe_no_distinction_obstruction`,
`endogenous_exogenous_separation`,
`no_endogenous_memoryless_from_target`.

**Requisite variety and good-regulator bounds (11):**
`finInjective_le`, `finInjective_comp`,
`injective_sensor_of_injective_required`, `requisite_action_variety`,
`requisite_internal_variety`, `bool_sensor_obstruction`,
`valid_policy_injective_of_unique_safe`, `valid_policy_variety_bound`,
`no_universal_action_obstruction`, `canonical_regulator_exists`,
`sensor_merge_obstruction`.

**Feedback, memory and finite-horizon restoration (9):**
`memoryless_embeds_memory`, `unit_memory_is_memoryless`,
`memory_loop_target_closed_implies_persistent`, `reachable_trans`,
`reachable_iterate`, `absorbing_recovery_persistent`,
`recoversWithin_implies_reachable`, `recoversWithin_mono_horizon`,
`damage_repair_horizon_add`.

**Overgrowth, fluctuation, rank and local tables (9):**
`excess_no_refusal_obstruction`, `excess_refusal_persistent`,
`fluctuation_persistent`, `finite_rank_no_unbounded_growth`,
`closed_target_rank_bound`, `composition_closed`,
`rule54Table_matches_ecaBit`, `tableStep_agrees_ecaStep`,
`tableEvolve_agrees_eca`.

**Finite closure and declared maintenance (6):**
`closure_iterate_prefix`, `closure_iterate_step`,
`closure_fixed_iff_no_new`, `finite_closure_fixed`,
`maintains_iff_persistent_and_recovery`,
`persistence_not_maintains_countermodel`.

Private helper theorems (12, compiler-checked, excluded from the public claim
inventory): `skipFin_unskipFin`, `iterateMap_add`, `strict_growth_ge`,
`countP_le_length`, `countP_mono`, `countP_lt_of_le_of_witness`,
`cardSet_le_universe`, `new_species_card_lt`,
`new_species_rounds_card_bound`, `new_species_rounds_le`,
`iterateMap_fixed_of_fixed_below`, `iterateMap_of_id`.

## 3. Formalized results and proof structure

### 3.1 Sensor conditioning, endogenous vs exogenous, invariant targets

* `factorsThrough_iff_eq_on_fibers` (with `[Inhabited α]`): an action map
  factors through a sensor iff it is constant on sensor fibers.  The forward
  direction is direct; the converse constructs the output map by classical
  choice on the fiber existential (only `Classical.choice` is used).
* `constant_sensor_implies_constant_action`: if all sensor readings agree,
  any factored action is constant.
* `closedUnder_implies_persistent` is induction on horizon `t`;
  `persistent_all_iff_closedUnder` is the two-directional characterization
  (`t = 1` in one direction, the induction in the other).
* `closedUnder_intersection`: Boolean conjunction of closed target predicates
  is closed.
* `fixed_point_implies_persistent`: induction on `t` using `step x = x`.
* `unique_safe_no_distinction_obstruction`: two target states with equal
  sensor readings and distinct unique safe actions under the same disturbance
  preclude any sensor-conditioned memoryless action that preserves the target.
* `endogenous_exogenous_separation`: on `Fin 2`, `sepStep` admits the
  exogenous action `act d = d` preserving target state `0` for both
  disturbances, while no constant action preserves target `0` for both
  disturbances (exact finite `decide` checks).
* `no_endogenous_memoryless_from_target`: consequently any sensor-conditioned
  memoryless map `g ∘ sensor` is defeated by some disturbance from state `0`.

These are separation theorems for the declared finite model; they do not
assert that a particular cellular automaton realizes the model.

### 3.2 Finite requisite variety, pigeonhole and good-regulator bounds

* `finInjective_le`: finite pigeonhole `Fin m → Fin n` injective implied
  `m ≤ n`.  Proof by induction on `m`; given `f : Fin (m+1) → Fin (n+1)`,
  remove the value `k = f 0` from the codomain with the private skip/unskip
  pair `skipFin`/`unskipFin` (with `skipFin_unskipFin`), restrict to
  `Fin m`, and apply the induction hypothesis.
* `finInjective_comp`: composition of injective finite maps is injective and
  gives the cardinality chain `a ≤ c`.
* `injective_sensor_of_injective_required`: if `lambda ∘ sensor = req` and
  `req` is injective, the sensor is injective.
* `requisite_action_variety` (`nD ≤ nU`) and `requisite_internal_variety`
  (`nD ≤ nC`) are immediate pigeonhole consequences.
* `bool_sensor_obstruction`: if `2 < nD` and `req` is injective, no
  Boolean/`Fin 2` sensor alphabet realizes `req`.
* `valid_policy_injective_of_unique_safe`: under `UniqueAdmissible T req`
  with injective `req`, every valid policy equals `req` pointwise, hence is
  injective; `valid_policy_variety_bound` extracts `nD ≤ nU`.
* `no_universal_action_obstruction`: if every action is invalid at some
  disturbance, no constant valid action exists.
* `canonical_regulator_exists`: every required-action map is realized by
  `sensor = req`, `lambda = id` (minimal-good-regulator sufficiency witness).
* `sensor_merge_obstruction`: if a sensor merges two disturbances whose
  required actions differ, no output map realizes `req`.

This block proves finite cardinality implications only; no claim is made that
`req` arises from a particular CA rule or that the bounds are tight outside
the declared finite formulation.

### 3.3 Feedback, memory and finite-horizon restoration

* `memoryless_embeds_memory`: the identity-update memory loop with initial
  memory `m` has plant projection exactly equal to the memoryless trajectory
  at every horizon.
* `unit_memory_is_memoryless`: any controller with one-element memory type
  `Unit` has an equivalent memoryless action with identical plant projection
  at every horizon.  Together with the embedding, this pins the minimal
  memory count: one memory state is exactly memoryless control.
* `memory_loop_target_closed_implies_persistent`: if every controller action
  available at a target state preserves the target, the plant projection of
  the memory loop stays in the target at every horizon.
* `reachable_trans` uses `iterateMap_add`; `reachable_iterate` supplies every
  finite iterate as a reachability witness.
* `absorbing_recovery_persistent`: if target is closed under `step` and
  reached at horizon `H`, then it holds at every `t ≥ H` (split
  `t = H + (t − H)`).
* `recoversWithin_implies_reachable`: finite-horizon recovery yields a target
  state reachable from `x`; `recoversWithin_mono_horizon` monotonicity in the
  horizon cap; `damage_repair_horizon_add` composes a `k`-step prefix with
  `H`-step recovery into `k + H`-step recovery.

No claim is made that memory is strictly necessary for a particular plant;
the formal statement is the minimality/equivalence and sufficient closure
conditions under the declared definitions.

### 3.4 Overgrowth resistance, fluctuation persistence, rank and local tables

* `excess_no_refusal_obstruction`: if excess supply moves every target state
  out of the target under every action, then no state-to-action policy makes
  the target closed under excess supply.
* `excess_refusal_persistent`: if a refusal action preserves the target under
  excess supply, the resulting excess trajectory is persistent at every
  horizon.
* `fluctuation_persistent`: if the target is preserved by every disturbance
  from every target state, then `runSeq` under an arbitrary sequence
  `seq : Nat → D` stays in the target at every finite horizon.
* `finite_rank_no_unbounded_growth`: a strictly increasing natural rank
  satisfies `r 0 + k ≤ r k` by `strict_growth_ge`, hence no finite cap `W`
  bounds it forever.
* `closed_target_rank_bound`: along a closed target trajectory, a rank
  nonincreasing on target states never exceeds its initial value.
* `composition_closed`: composition of two closed steps is closed.
* `rule54Table_matches_ecaBit`: exhaustive eight-neighbourhood kernel check
  that `rule54Table` agrees with `ecaBit 54`; `tableStep_agrees_ecaStep` is
  conditional on entrywise agreement and gives one-step global equality on
  `Int → Bool`; `tableEvolve_agrees_eca` is the horizon induction.

Only Rule 54 is certified entrywise; the generic table theorem is conditional
on entrywise matching and covers the `Int`-indexed line, not finite rings.

### 3.5 Finite Boolean closure and declared maintenance

* `closure_iterate_prefix`, `closure_iterate_step`,
  `closure_fixed_iff_no_new`, `finite_closure_fixed`: an inflationary closure
  operator `Phi` on `SpeciesSet n = Fin n → Bool` retains `S` through every
  iterate, grows monotonically between rounds, is fixed exactly when no new
  species witness exists, and reaches a fixed point by round `n`.  The proof
  uses exact `List.countP` cardinality bounds over `List.finRange n` and the
  private round-cardinality and fixed-below lemmas.
* `maintains_iff_persistent_and_recovery`: declared maintenance is exactly the
  conjunction of persistence and recovery.
* `persistence_not_maintains_countermodel`: in the explicit two-state model
  (`stateP`, `stateStep` identity, `statePert 0 = 1`), state `0` has a
  persistent trajectory but `stateP` is never recovered after perturbation,
  so `Maintains` fails.

## 4. Exact evidence

* `cd proofs/lean && lake env lean Round15.lean` exits 0 with no errors and no
  warnings; Lean 4.37.1 core only, `import Contextual` is the sole import.
* `python3 -m pytest -q tests/test_round15_lean.py` reports **3 passed**
  (build, no-Mathlib/no-sorry source check, theorem-inventory + `#print axioms`
  probe).  The probe discovers exactly **44** public theorem names, `#check`s
  every one, `#print axioms` every one, and finds no `sorryAx`; all axiom
  sets are subsets of `{propext, Classical.choice, Quot.sound}`.
* No `sorry` or `admit` occurs outside module documentation comments; no
  Mathlib or Std import is present.
* All proof steps are exact Boolean/integer/list arithmetic; no numerical
  scan, tolerance sweep or floating point is used.

## 5. Limitations and scope boundaries

* This is a kernel-checked formal core for declared finite definitions; it
  does not prove that any concrete cellular automaton or Rule-54 organization
  satisfies the models, nor that the models match sibling-lane operational
  definitions beyond the shared finite vocabulary.
* `sepStep`, `stateP`/`stateStep`/`statePert` are minimal separation
  countermodels; they separate the declared predicates only, not all possible
  notions of regulation.
* Pigeonhole and requisite-variety bounds concern finite types `Fin n` and
  exact Cartesian products; no asymptotic, infinite-state or continuous
  extension is claimed.
* The finite closure operator results are for inflationary Boolean operators
  on `Fin n → Bool`; no claim is made about arbitrary monotone/non-monotone CA
  closure, chemistry or computational complexity.
* `rule54Table` is certified only by exhaustive entrywise check; the generic
  local-table theorem is conditional on entrywise agreement and is stated on
  the infinite `Int`-indexed line.
* "Homeostasis", "thermostat", "requisite variety", "feedback", "repair" and
  "overgrowth" are operational finite-model terms; no biological-agency,
  actual-life, physical-thermostat/hardware or absolute "first thermostat"
  claim is made.

## 6. Next step

Use these theorems as the formal kernel for Stage-C reconciliation: check
that the operational predicates in the Stage-A/B lanes (`experiments/round15_*`)
match the Lean definitions (especially `FactorsThrough`, `ClosedUnder`,
`RecoversWithin`, `Maintains`, `ValidPolicy`,
`RealizedByRegulator`, `memoryLoop`), and add only integration-level prose or
manifest hooks if needed; do not edit `lakefile.toml` in this lane.
