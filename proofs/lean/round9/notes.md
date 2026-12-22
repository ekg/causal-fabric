# Round-9 lane W10 — boundary-transducer / quotient / composition / frame Lean core

File: `proofs/lean/Round9.lean` (namespace `ContextualProofs.Round9`).
Checker: `tests/test_round9_lean.py`.
Dependencies: `Contextual.lean` and `Round7.lean` (Lean 4.37.1 core, no
Mathlib, no `sorry`, no `admit`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**. All claims recorded here are
kernel-checked Lean theorems; no numeric or asymptotic extrapolation is used.

## 0. Objective and short answer

Formalize a narrow, Mathlib-free core of the Round-9 boundary-transducer
programme: the behavioral quotient/minimal realization, replacement
invariance, product/cascade state accounting and bit-cost subadditivity,
time-shift invariance, time-blocking output stacking, and an identifiability
negative witness. The file contains exactly **30 theorem declarations**.

Main formalized results:

1. **Behavioral equivalence.** For any finite deterministic time-invariant
   Mealy transducer `Mealy n I O`, all-word behavioral equivalence `BehEq` is
   an equivalence relation (`behEq_refl`, `behEq_symm`, `behEq_trans`,
   `behEq_equivalence`) and a congruence for `out` and `step` (`behEq_out`,
   `behEq_step`). Finite-horizon residual equivalence `ResidualEq` is literal
   equality of runs on the declared finite context (`residualEq_iff_words`).
2. **Quotient realization and exact minimality.** On a suffix-closed finite
   word context `E : Context I` and a transition-closed state list
   `S : List (Fin n)`, the explicit residual quotient `quotientMachine`
   realizes the source behavior from every state in `S` using the class map
   `classOf` (`quotientMachine_run_classOf`, `quotientMachine_realizes`).
   Every replacement `Realizes M E S m M'` satisfies the Myhill–Nerode lower
   bound `classCount M E S ≤ m` (`realization_lower_bound`,
   `behavioral_quotient_minimal`). If `classCount > 0`, any realization
   admits a surjection of its state set onto the quotient class set
   (`realization_quotient_surjection`).
3. **Replacement invariance.** Any explicit-map replacement
   (`RealizesMap`) agrees with the quotient behavior on the context
   (`quotient_replacement_invariance`), and any behavior-preserving
   relabeling preserves the residual class count
   (`quotient_classCount_behaviorMap`).
4. **Product and cascade composition.** Parallel product and serial cascade
   state spaces decompose componentwise (`product_run_zip`, `cascade_run`).
   The number of residual classes of a parallel product is at most the
   product of the component residual class counts
   (`product_classCount_le_mul`), and the persistent bit cost
   `Round7.ceilLog2` is subadditive under state-space product/cascade
   (`composition_bits_subadditive`).
5. **Frame/time operations.** Running through a prefix advances the state and
   decomposes runs (`run_append`); finite-horizon equivalence at horizon `h`
   descends to shifted states at residual horizon `h - |pre|`
   (`timeShift_behavior_horizon`). For arbitrary time blocks, flattening the
   outputs of the block machine equals the unblocked run
   (`timeBlocking_outputStack`). This includes uniform block size `τ` as a
   special case.
6. **Identifiability negative.** A one-state and a two-state constant-output
   machine are behaviorally identical from designated states, and the
   two-state machine has two distinct internal states with identical behavior
   (`constantMachine_run`, `identifiability_negative`). Internal state count
   and state identity are not identifiable from behavioral traces alone.

## 1. Model and encodings (explicit)

* **Transducer.** `Mealy n I O` has `step : Fin n → I → Fin n` and
  `out : Fin n → I → O`; no layer index, phase schedule, or implicit clock.
  The model is deterministic and total.
* **All-word and finite-horizon equivalence.** `BehEq M x y` quantifies over
  all input words `w : List I`. For a finite context `E : Context I`,
  `behaviorOn M E x = E.words.map (fun w => M.run x w)` and `ResidualEq`
  is equality of these behavior lists.
* **Quotient data.** `classes` is `eraseDups` of `behaviorOn` over the
  declared state list `S`, requiring `[BEq O] [LawfulBEq O]`; `classCount` is
  its length; `classRep` and `classOf` use classical choice on the finite list
  (as in `Contextual.lean`/`Round8.lean`).
* **Replacement.** `Realizes M E S m M'` is the existential replacement
  relation; `RealizesMap M E S m M' f` exposes the state map `f`.
* **Product/cascade state encoding.** `productMachine` and `cascadeMachine`
  use `Round7.encodePair : Fin n → Fin m → Fin (n * m)` and
  `Round7.decodePhase`/`decodeLocal` with a positive second factor `m`.
  The product state list is `S1.flatMap (fun x => S2.map (fun y =>
  Round7.encodePair x y))`.
* **Time operations.** `stepsWord` applies the transition along a word.
  `wordMachine` consumes a whole block and emits the whole block output stack.
* **Cost unit.** Persistent state bits use `Round7.ceilLog2` for state-count
  encoding only. No runtime, interface-port, or physical-energy unit is
  assigned here.

## 2. Theorem inventory (exact count: 30)

Behavioral equivalence:
`behEq_refl`, `behEq_symm`, `behEq_trans`, `behEq_equivalence`,
`behEq_out`, `behEq_step`, `residualEq_iff_words`.

Residual quotient and replacement:
`exists_state_of_mem_classes`, `classRep_mem_behavior`,
`exists_class_index`, `classOf_spec`, `classCount_le_stateCount`,
`quotient_step_exists`, `quotientMachine_run_classOf`,
`quotientMachine_realizes`, `realization_lower_bound`,
`realization_quotient_surjection`, `behavioral_quotient_minimal`,
`quotient_replacement_invariance`, `quotient_classCount_behaviorMap`.

Composition and cost:
`product_run_zip`, `cascade_run`, `product_component_class_exists`,
`product_classCount_le_mul`, `composition_bits_subadditive`.

Frame/time:
`run_append`, `timeShift_behavior_horizon`, `timeBlocking_outputStack`.

Identifiability:
`constantMachine_run`, `identifiability_negative`.

The exact list is discovered by `tests/test_round9_lean.py`; the test asserts
the exact count `30`, probes every theorem with `#check @name`, and verifies
all main theorems use only `propext`, `Classical.choice`, and `Quot.sound`
(or no axioms), never `sorryAx`.

## 3. Relation to prior rounds and novelty position

* Extends the Round-3/8 residual-quotient machinery from `Contextual.lean`
  (`Machine n I`, Boolean output, finite contexts) to a generic-output
  `Mealy n I O` transducer and adds all-word behavioral equivalence,
  replacement-map invariance, and explicit quotient-onto-realization
  surjectivity.
* Reuses the Round-7 phase/state encoding and bit-cost kernel
  (`Round7.ceilLog2`, `Round7.ceilLog2_mul_le`, `encodePair`,
  `decodePhase`, `decodeLocal`) without adding a free clock.
* New Round-9 content relative to prior Lean files: generic parallel product
  and serial cascade state decompositions, product quotient class-count
  submultiplicativity, composition bit-cost subadditivity, prefix time-shift
  decomposition and bounded-horizon descent, time-blocking output-stack
  flattening, and an explicit identifiability negative witness.
* Classical comparison points: Myhill–Nerode/Moore residual minimization for
  deterministic Mealy machines; standard product/cascade state-count
  accounting; standard finite-horizon time blocking.

## 4. Scope caveats and strongest objections

* **Finite horizon and literal residual relation.** Quotient minimality is for
  literal equality of finite-horizon runs on the declared suffix-closed
  context. No infinite-horizon stabilization, asymptotic state growth,
  partial-observation (`none`/DC) semantics, or non-deterministic transducer is
  formalized here; partial observation lives in `Round8.lean`.
* **Same input/output alphabets.** A replacement is a `Mealy m I O` with the
  same declared `I` and `O`; heterogeneous I/O encoding or raw-output
  observation maps are not modeled in this file.
* **Product/cascade scope.** `product_classCount_le_mul` bounds the parallel
  product quotient by the product of component quotient class counts. It does
  not claim a sharp bound for cascade composition (where the intermediate
  output context depends on the first component) or exact minimal cascade
  state counts.
* **Positive state counts.** `productMachine` and `cascadeMachine` require
  `0 < m` to decode the second state coordinate; `composition_bits_subadditive`
  requires `0 < n` and `0 < m`. Empty-state machines are outside these
  composition encodings.
* **Time blocking.** `timeBlocking_outputStack` is stated for arbitrary block
  lists, hence for any uniform block size `τ`, but the block machine is not
  minimized at the macro-step level and no frame/Galilean geometry is claimed.
* **Identifiability negative.** The witness shows that behavioral traces do
  not determine internal state count or state identity for the declared class
  of total deterministic transducers. It does not assert anything about a
  restricted class of minimal/reachable machines or about sensors/actuators in
  a specific CA spacetime region.

## 5. Reproduction and verification

From the repository root:

```sh
cd proofs/lean && lake build Round7 && lake env lean Round9.lean
cd ../.. && python3 -m pytest -q tests/test_round9_lean.py
```

Current verification: `Round9.lean` compiles with `lake env lean` with no
errors and no warnings; `tests/test_round9_lean.py` reports `3 passed`.
