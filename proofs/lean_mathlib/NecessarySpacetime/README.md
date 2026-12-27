# NecessarySpacetime/Inaugural.lean

Self-contained Lean 4 formalization of foundational load-bearing statements for the
computational-spacetime program.  It imports only Mathlib and contains no `sorry`,
`admit`, `native_decide`, `unsafe`, or custom axioms.

## Compile / audit

```bash
cd proofs/lean_mathlib && lake env lean NecessarySpacetime/Inaugural.lean
```

Axiom audit (`#print axioms`) on the main results reports only the standard Lean
axioms `propext`, `Classical.choice`, and `Quot.sound`; several theorems are
axiom-free.  In particular no `Classical.choice` is needed for the trace
congruence, residual homomorphism, tagged-model residual lemmas, or the
two-process and interchangeable-tag witnesses.

## Intended semantics

The development deliberately separates four levels that must not be conflated:

1. **Causal order (events, no clock).**  A `CausalOrder E` carries only a partial
   order.  `Strict` is causal precedence; `Spacelike` means causally
   incomparable.  A causal order is `Total` iff every event pair is comparable.
   `total_iff_exists_nat_clock` proves that an injective order-reflecting clock
   `E → Nat` exists iff the order is total.  Thus a non-total causal order has
   spacelike pairs and admits **no** exact global clock; any total time would
   have to add an arbitrary linearization.  `parallel` composes two causal orders
   with no cross-component influence; `parallel_cross_spacelike` and
   `parallel_not_total` prove that parallel composition of two nonempty causal
   orders is never total and never admits a global causal clock.

2. **Trace equivalence (local processes and commutation).**  `TraceStep` swaps
   adjacent actions whose process labels differ; actions from the same process
   do not commute.  `TraceEq` is its reflexive-transitive closure.
   `traceEq_append_congr` proves congruence for sequential composition (and
   `traceEq_append_left/right` are the one-sided forms).
   `traceEq_project` proves that each per-process projection
   (`project proc p`) is invariant under trace equivalence: an observer attached
   to one process sees the same local trace after any global commutation across
   other processes.  `two_process_swap_traceEq` shows cross-process commutation
   is nonempty, and `same_process_swap_not_traceEq` shows same-process order is
   not erased.

3. **Causal/Moore observation model and residual quotient.**  A
   `MooreModel State Input Output` has deterministic transition `step` and local
   observation `obs`; the schedule is a finite word of local probes, with no
   global tick.  `residual m s : List Input → Output` is the complete future
   observation profile ("local residual") at state `s`.
   `ResidualState m` collects distinct residuals, and `residualQuotient m` is the
   canonical model on residuals.  `residualQuotient_separated` proves distinct
   quotient states have distinct residuals; `residualQuotient_card_le` proves
   the quotient has at most as many states as any finite source model;
   `residualQuotient_unique_iso` proves that any separated finite realization
   with the same residual range is isomorphic to the canonical quotient.  Thus
   the minimal residual quotient is unique up to isomorphism.

4. **Representation changes and non-identifiability.**  A `Hom m n` is a declared
   representation change: a state map, an output relabeling, and commutation
   with `obs` and `step`; the input/probe alphabet is fixed.  `Hom.residual`
   proves residuals transport by the observation map.  `Hom.residual_eq` proves
   residual equality is preserved forward under any declared representation
   change; `Hom.residual_eq_iff_of_injective_mapOut` proves the transport is an
   exact iff when the observation relabeling is injective.  Conversely,
   `taggedModel` attaches an unobserved tag; `residual_taggedModel` and
   `taggedModel_residual_indep_tag` prove the tag dynamics are invisible at every
   state, so arbitrary tag evolutions are interchangeable.  Concrete witness
   models `hiddenIdModel` and `hiddenFlipModel` have the same state cardinality
   and identical residuals at every pair of states
   (`hiddenModels_observationally_equivalent`), yet are not isomorphic
   (`hiddenModels_not_isomorphic`).  `nonidentifiability_witness` packages this
   as an existence theorem: observation alone cannot identify hidden internal
   dynamics even when state counts agree.

## Theorem map (main declarations)

| Area | Declaration | Statement |
| --- | --- | --- |
| Causal order | `CausalOrder.strict_irrefl`, `strict_asymm`, `strict_trans` | Strict precedence is a strict partial order. |
| Causal order | `CausalOrder.spacelike_symm`, `spacelike_irrefl` | Spacelike incomparability is symmetric and irreflexive. |
| Causal order | `CausalOrder.not_total_iff_exists_spacelike` | Non-totality is equivalent to existence of a spacelike pair. |
| Clock | `CausalOrder.total_iff_exists_nat_clock` | Injective order-reflecting `E → Nat` clock exists iff causal order is total. |
| Clock | `CausalOrder.no_nat_clock_of_spacelike` | Any spacelike pair obstructs an exact global clock. |
| Clock | `antichainBool_spacelike`, `antichainBool_no_global_clock` | Two-event antichain witness: spacelike pair exists, no global clock. |
| Parallel | `CausalOrder.parallel`, `parallel_le_inl/inr`, `parallel_cross_spacelike` | Parallel composition adds no cross-component causal influence. |
| Parallel | `CausalOrder.parallel_not_total` | Parallel composition of two nonempty causal orders is never total. |
| Trace | `TraceStep`, `TraceEq`, `traceEq_refl/trans/symm` | Commutation-generated trace equivalence. |
| Trace | `traceEq_append_left/right`, `traceEq_append_congr` | Trace equivalence is a sequential-composition congruence. |
| Trace | `project`, `traceStep_project`, `traceEq_project` | Per-process projection is invariant under trace equivalence. |
| Trace | `two_process_swap_traceEq`, `same_process_swap_not_traceEq` | Cross-process commutation holds; same-process order does not. |
| Residuals | `MooreModel.run`, `residual`, `residual_cons`, `residual_step_congr` | Local residual and its recursive transition law. |
| Residuals | `ResidualState`, `residualQuotient`, `residualQuotient_residual` | Canonical minimal residual quotient construction. |
| Residuals | `residualQuotient_separated` | Quotient states are pairwise separated by residuals. |
| Residuals | `residualQuotient_card_le` | Quotient state count is at most source state count. |
| Residuals | `residualQuotient_unique_iso` | Any separated model with the same residual range is isomorphic to the quotient. |
| Representation | `Hom`, `Hom.residual` | Local residuals transport along declared state/output changes. |
| Representation | `Hom.residual_eq`, `Hom.residual_eq_iff_of_injective_mapOut` | Residual equality forward-invariant, and exact when observation relabeling is injective. |
| Non-identifiability | `taggedModel`, `residual_taggedModel`, `taggedModel_residual_indep_tag` | Hidden tag dynamics produce identical residuals. |
| Non-identifiability | `hiddenModels_observationally_equivalent`, `hiddenModels_not_isomorphic` | Same cardinality and identical residuals, but non-isomorphic models. |
| Non-identifiability | `nonidentifiability_witness` | Existence theorem for behaviorally identical non-isomorphic realizations. |

## Non-vacuity

The file includes explicit compiled witnesses for the existence branches and
separation claims:

- `antichainBool` has a spacelike pair and no exact global clock.
- `two_process_swap_traceEq` gives a positive trace equivalence;
  `same_process_swap_not_traceEq` gives a negative one.
- `hiddenIdModel` and `hiddenFlipModel` satisfy the hypotheses of the
  non-identifiability theorem with identical residuals and equal state counts,
  while `hiddenModels_not_isomorphic` proves no isomorphism exists.

## Limits and non-goals

- Causal orders here are abstract partial orders on events; they do not assert
  physical metric structure, dimensionality, or quantum/tensor realization.
- `total_iff_exists_nat_clock` concerns finite orders clocked into `Nat`; it does
  not claim that non-total orders cannot be embedded in larger total orders, only
  that no order-reflecting global clock exists on the events themselves.
- Trace equivalence assumes a fixed process-label independence relation of the
  form `proc a ≠ proc b`; it is not the full Mazurkiewicz trace theory with
  arbitrary independence alphabets.
- The Moore model fixes the input/probe alphabet and output type; representation
  changes are state encodings plus output relabelings.  Relabeling probes would
  require transporting words and is not formalized here.
- Residual quotients capture deterministic future observation equivalence; they
  do not by themselves model probabilistic, reversible, distributed, or
  resource-constrained causal realizations.
