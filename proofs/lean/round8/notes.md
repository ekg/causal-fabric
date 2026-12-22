# Round-8 lane C3 — partial-observation / feedback Lean core

File: `proofs/lean/Round8.lean` (namespace `ContextualProofs.Round8`).
Checker: `tests/test_round8_lean.py`.
Dependencies: `Contextual.lean` and `Round7.lean` (Lean 4.37.1 core, no
Mathlib, no `sorry`, no `admit`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**. Everything in this lane is a
kernel-checked Lean theorem; no numeric or asymptotic extrapolation is used.

## 0. Objective and short answer

Formalize a narrow decisive core of the Track-C theorem: exact contextual
realization for time-invariant interaction/interface regions with partial
observation and feedback, including quotient-vs-arbitrary replacement and
persistent-bit cost. The formalized core proves:

1. **Literal observed quotient exactness.** On any suffix-closed finite word
   context `E` and transition-closed state list `S`, the residual class count
   `obsClassCount` of a time-invariant observed machine is attained by an
   explicit quotient machine (`obsQuotientMachine`) and is a lower bound for
   every arbitrary literal replacement with the same observation alphabet
   (`obs_contextual_minimum_state_count`).
2. **Total-observation collapse.** If the source observation has no free
   (`none`/DC) symbols on the context (`TotalObservedOn`), then partial-spec
   matching and literal observed matching coincide
   (`totalObserved_specRealizes_iff_obsRealizes`), and the literal quotient is
   exact for arbitrary partial-observation replacements too
   (`totalObserved_minimum_state_count`).
3. **Partial-observation strict gap.** On a concrete two-state, one-step
   witness (`hiddenMachine` / `oneStepContext`), the literal residual quotient
   has exactly two classes (`hiddenWitness_classCount`, 1 bit) while a
   one-state replacement `hiddenReplacement` satisfies `SpecRealizes`
   (`hiddenWitness_specRealizes`, 0 bits). Hence
   `hiddenWitness_quotient_gap` and `hiddenWitness_bitGap` certify a strict
   quotient-vs-arbitrary-replacement separation under free don't-care
   observation.
4. **Incompatibility obstruction and non-transitivity.** If two source states
   have conflicting specified observations on a context word, no replacement
   can map them to a single state (`incompatible_need_two`); the concrete
   `conflictMachine` therefore needs two states and one state is impossible
   (`conflictWitness_exactMin`). The three-state `compatChainMachine` shows
   `SpecCompatible` is not transitive (`compatChain_not_transitive`), matching
   the classical Paull–Unger/Pfleeger closed-cover obstruction.
5. **Feedback invariance.** For deterministic time-invariant observed machines,
   equality under every adaptive history-dependent feedback strategy up to
   horizon `h` is exactly open-loop equality on all fixed input words of length
   at most `h` (`feedback_residual_invariance`, `obsEqAll_iff_feedbackAll`,
   `feedback_window_iff_obsResidualEq`). Feedback/adaptivity adds no
   distinguishing power beyond observed residuals for these machines.
6. **Clock/interface persistent-bit accounting.** `ObsMachine` has no layer
   index or free global clock; persistent interface cost is
   `interfaceBits m = Round7.ceilLog2 m` (`interfaceBits_one`,
   `interfaceBits_two`, `interfaceBits_mono`). The hidden witness separates
   literal quotient cost `1` bit from arbitrary spec-replacement cost `0` bit;
   exact clock/phase recovery and explicit-clock port inequalities remain in
   `Round7.lean`.

## 1. Model and encodings (explicit)

* **Machine.** `ObsMachine n I L` has `step : Fin n → I → Fin n` and
  `out : Fin n → I → Option L`. It is time-invariant: no layer index, no
  phase schedule, no implicit clock. A raw-output Mealy machine together with
  an observation map into `Option L` is represented by composing the map with
  the raw output; thus `ObsMachine` is the observed interface, and quantifying
  over all `ObsMachine m I L` covers all raw replacements observed through any
  map into `Option L` (including raw output `Option L` with identity map).
* **Observed trace.** `M.run x w : List (Option L)` records one symbol per
  input step. `some l` is a specified observed label; `none` is the declared
  free / don't-care (DC) symbol. No probability, amplitude, or numeric
  tolerance is involved.
* **Partial specification.** `SpecMatches target repl` is structural
  recursion on equal-length observation traces: a target `some l` requires
  replacement `some l`; a target `none` imposes no constraint. `SpecCompatible
  p q` is the indexed relation: no position has `p` and `q` specifying
  different labels. `SpecMatches` implies compatibility with a common
  replacement (`specCompatible_of_common_specMatches`), giving the
  incompatible-pair lower bound.
* **Feedback.** `FeedbackStrategy I L := List (Option L) → I` maps the
  reverse-chronological observed output history to the next input.
  `closedLoopAux` / `closedLoop` execute the deterministic loop; all
  transitions are total, and `closedLoop_length` shows the trace has exactly
  the declared horizon `h` (feedback well-definedness).
* **Context and quotient.** `E : Context I` is a finite list of admissible
  input words. `obsBehavior`/`obsResidualEq` use literal equality of
  `List (Option L)` runs on `E.words`. `obsClasses` deduplicates observed
  behaviors over `S`; `obsQuotientMachine` uses class representatives.
  `ObsTransitionClosed` and `Context.SuffixClosed` are the hypotheses needed
  for well-defined quotient transitions and behavior induction.
* **Cost unit.** Persistent interface bits are `Round7.ceilLog2 m` for `m`
  states (`0` for `m ≤ 1`), reusing the Round-7 bit-cost kernel. No runtime,
  port-count, or physical-energy unit is assigned.

## 2. Main theorem inventory

Main entry points (fully qualified under `ContextualProofs.Round8`):

* `obs_contextual_minimum_state_count` — quotient existence + exact lower
  bound for literal `ObsRealizes`.
* `totalObserved_specRealizes_iff_obsRealizes` and
  `totalObserved_minimum_state_count` — total-observation collapse for
  `SpecRealizes`.
* `hiddenWitness_quotient_gap`, `hiddenWitness_bitGap` — `2` classes / 1 bit
  vs one-state / 0-bit partial-spec replacement.
* `incompatible_need_two`, `conflictWitness_exactMin` — conflicting pair
  requires ≥ 2 states, and 2 states are attained.
* `compatChain_not_transitive` — explicit non-transitive compatibility triple.
* `feedback_residual_invariance`, `obsEqAll_iff_feedbackAll`,
  `feedback_window_iff_obsResidualEq` — adaptive feedback equivalence equals
  open-loop observed residual equivalence on the matching window.
* `interfaceBits_one`, `interfaceBits_two`, `interfaceBits_mono` — persistent
  bit-cost calculus.

Supporting results (all checked by the test probe): `ObsMachine.run_length`,
`specMatches_getElem?`, `specCompatible_refl`, `specCompatible_symm`,
`specCompatible_of_common_specMatches`, `specMatches_of_eq`,
`specMatches_eq_of_allSpecified`, `closedLoopAux_length`,
`closedLoop_length`, `closedLoopAux_succ`, `obsRun_step_eq`,
`obsRun_head_eq`, `closedLoopAux_constStrategy`,
`closedLoop_constStrategy_eq_run`, `closedLoopAux_eq_of_obsEqBounded`,
`closedLoop_eq_of_obsEqBounded`, `obsEqLen_of_feedbackEq`,
`obsResidualEq_iff_words`, `obsResidualEq_refl`, `obsResidualEq_symm`,
`obsResidualEq_trans`, `specRealizes_of_obsRealizes`,
`obsRealizes_of_specRealizes_of_total`, `obsClasses_nodup`,
`obsBehavior_mem_classes`, `obsClasses_subset_map`,
`exists_state_of_mem_obsClasses`, `obsClassRep_mem`, `obsClassRep_behavior`,
`exists_obsClass_index`, `obsClassOf_spec`, `obsClassOf_classRep`,
`obsClassCount_le_stateCount`, `obsClassCount_pos_of_mem`,
`obs_quotient_step_exists`, `obsQuotientMachine_realizes`,
`obs_realization_lower_bound`, `obsQuotientMachine_specRealizes`,
`oneStepContext_suffixClosed`, `twoStates_transitionClosed_hidden`,
`not_specCompatible_singletons`, `specCompatible_some_none`,
`specCompatible_none_some`, `hiddenWitness_classCount`,
`hiddenWitness_specRealizes`, `conflictWitness_classCount`,
`conflictWitness_conflict`, `conflictWitness_no_oneState`,
`conflictWitness_specRealizes_two`.

The exact theorem list is discovered by `tests/test_round8_lean.py` and every
name is `#check`ed; main theorems are probed with `#print axioms` and use only
`propext`, `Classical.choice`, and `Quot.sound` (or no axioms), never
`sorryAx`.

## 3. Relation to prior rounds and novelty position

* Extends `Contextual.lean` from Boolean-output machines to generic observed
  `Option L` interfaces and adds the partial-spec (`none`/DC) semantics,
  compatibility, and feedback strategies.
* Uses the Round-7 `ceilLog2` bit calculus and phase/clock core without
  re-proving it; `ObsMachine` itself is time-invariant and has no free clock.
* Instantiation of Round-6 lane-2 partial-observation theorem (Theorem P1/P2)
  and feedback invariance on the finite, time-invariant slice: total
  observation collapses to the literal quotient, free `none`/DC creates the
  strict quotient-vs-replacement gap, and compatibility is non-transitive.
  The general finite-horizon minimum clique-cover characterization and the
  coupled/prescribed feedback replacement search remain numerical/precise
  Python results outside this Lean core.
* Classical comparison points: Paull–Unger (1959) / Pfleeger (1973) closed
  cover and non-transitive compatibility; Moore/Nerode residual minimization
  for total observation; Valmari–Lehtinen (2008) partial-transition exception;
  Round-4/6 feedback well-definedness/observation caveats.

## 4. Scope caveats and strongest objections

* **Literal vs spec quotient.** `obs_contextual_minimum_state_count` is exact
  for the literal `ObsRealizes` relation (matching full `Option L` traces,
  including `none` positions). For `SpecRealizes` (free `none`), the quotient
  gives an upper bound; exact minimality is minimum clique cover, not proved
  here. The total-observation theorem recovers exactness when no `none` occurs;
  the hidden witness proves strict non-exactness in general.
* **Same observation alphabet.** Replacements are `ObsMachine m I L` with the
  same declared label type `L`; as noted above any raw replacement observed
  through a map into `Option L` induces such a machine, so no raw alphabet is
  excluded. Heterogeneous observation schedules per time step are collapsed to
  one map in the time-invariant model; time-varying `mu_t` schedules are
  outside this core.
* **Feedback observation.** Feedback strategies see the full
  `Option L` history (including `none`). Strategies with restricted
  observation of `none`, delayed/asynchronous feedback, blocking, quiescence,
  fairness, nondeterministic regions, and cost of the feedback environment
  itself are outside this file.
* **Finite horizon.** Contexts are finite word lists; no infinite-horizon
  stabilization or asymptotic statement is made. `OneStepContext` and the
  witnesses are finite.
* **No universal shortcut claim.** The invariant here is exact
  residual/quotation bookkeeping for the declared model; it does not by itself
  bound CA tensor/MPO costs or settle arbitrary-SLP additive or Rule-110
  hardness.

## 5. Reproduction and verification

From the repository root:

```sh
lake -d proofs/lean build Round7
lake -d proofs/lean env lean proofs/lean/Round8.lean
python3 -m pytest -q tests/test_round8_lean.py
```

The test builds `Round7` (which builds `Contextual`), compiles `Round8.lean`
directly with `lake env lean` when no Lake target exists (preferring
`lake build Round8` if an integration target is added), probes all theorem
names, and rejects `sorryAx` and unexpected axioms.
