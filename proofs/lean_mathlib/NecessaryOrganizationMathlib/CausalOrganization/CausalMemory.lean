import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalEvent

/-!
# Finite-state residual lower bounds for causal engines

A deterministic finite-state transducer with `State` and transition
`step : State -> Input -> State × Output` cannot merge two histories whose
compatible future output residuals differ.  The main theorem
`distinct_residuals_need_states` turns any family of `N` pairwise
distinguishable histories into `N <= Fintype.card State`, a finite-state
Myhill–Nerode / residual lower bound.  No global clock is involved.
-/

namespace NecessaryOrganizationMathlib
namespace CausalMemory

open NecessaryOrganizationMathlib.CausalEvent

universe u v w

/-- Final state after consuming a finite input history. -/
def runState {State : Type u} {Input : Type v} {Output : Type w}
    (step : State → Input → State × Output) : State → List Input → State
  | s, [] => s
  | s, x :: xs => runState step (step s x).1 xs

/-- Universe-polymorphic output trace used for residuals. -/
def runOutputsC {State : Type u} {Input : Type v} {Output : Type w}
    (step : State → Input → State × Output) : State → List Input → List Output
  | _, [] => []
  | s, x :: xs =>
      let p := step s x
      p.2 :: runOutputsC step p.1 xs

/-- Output residual from a state on a future input suffix. -/
def residualOutputs {State : Type u} {Input : Type v} {Output : Type w}
    (step : State → Input → State × Output) (s : State) (suffix : List Input) : List Output :=
  runOutputsC step s suffix

/-- If `N` histories from a fixed initial state have pairwise distinguishable
future output behavior, then every deterministic realization has at least `N`
states. -/
theorem distinct_residuals_need_states {State : Type u} [Fintype State]
    {Input : Type v} {Output : Type w}
    (step : State → Input → State × Output) (start : State) (N : Nat)
    (hist : Fin N → List Input)
    (hdist : ∀ i j : Fin N, i ≠ j →
      ∃ suffix : List Input,
        residualOutputs step (runState step start (hist i)) suffix ≠
        residualOutputs step (runState step start (hist j)) suffix) :
    N ≤ Fintype.card State := by
  classical
  let stateAt : Fin N → State := fun i => runState step start (hist i)
  have hinj : Function.Injective stateAt := by
    intro i j hji
    by_contra hij
    obtain ⟨suffix, hs⟩ := hdist i j hij
    have h_eq : residualOutputs step (stateAt i) suffix =
        residualOutputs step (stateAt j) suffix := by
      unfold stateAt
      rw [show runState step start (hist i) = runState step start (hist j) from hji]
    exact hs h_eq
  have hcard := Fintype.card_le_of_injective stateAt hinj
  simpa using hcard

/-- Contrapositive in state-bound form: if a transducer has fewer than `N`
states, two of the declared histories must have identical residuals on every
future suffix. -/
theorem few_states_collide {State : Type u} [Fintype State]
    {Input : Type v} {Output : Type w}
    (step : State → Input → State × Output) (start : State) (N : Nat)
    (hist : Fin N → List Input) (hcard : Fintype.card State < N) :
    ∃ i j : Fin N, i ≠ j ∧
      ∀ suffix : List Input,
        residualOutputs step (runState step start (hist i)) suffix =
        residualOutputs step (runState step start (hist j)) suffix := by
  classical
  by_contra h
  have hdist : ∀ i j : Fin N, i ≠ j →
      ∃ suffix : List Input,
        residualOutputs step (runState step start (hist i)) suffix ≠
        residualOutputs step (runState step start (hist j)) suffix := by
    intro i j hij
    by_contra hno
    apply h
    refine ⟨i, j, hij, ?_⟩
    intro suffix
    by_contra hs
    exact hno ⟨suffix, hs⟩
  have := distinct_residuals_need_states step start N hist hdist
  omega

/-- State equality implies equality of all future output residuals. -/
theorem equal_state_equal_residuals {State : Type u} {Input : Type v} {Output : Type w}
    (step : State → Input → State × Output) {s t : State} (hst : s = t)
    (suffix : List Input) :
    residualOutputs step s suffix = residualOutputs step t suffix := by
  rw [hst]

end CausalMemory
end NecessaryOrganizationMathlib
