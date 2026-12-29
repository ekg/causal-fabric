import Mathlib

open Classical

set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Sustained Organization Stage 1: operational foundations

Finite causal worlds, observer views, resource declarations, Moore residual
behavior, and exact persistence/repair predicates. No primitive clock or
background geometry is built into the foundational types. -/

namespace NecessaryOrganization
namespace Stage1

/-- Finite-event causal world: irreflexive transitive dependency/influence. -/
structure CausalWorld (Event : Type*) where
  rel : Event → Event → Prop
  trans : ∀ a b c, rel a b → rel b c → rel a c
  irrefl : ∀ a, ¬ rel a a

/-- An observer view over a causal world. -/
structure Observer {Event : Type*} (W : CausalWorld Event) where
  view : Event → Bool

def SameView {Event : Type*} {W : CausalWorld Event}
    (o1 o2 : Observer W) : Prop :=
  ∀ e, o1.view e = o2.view e

lemma sameView_equivalence {Event : Type*} {W : CausalWorld Event} :
    Equivalence (@SameView Event W) :=
  ⟨fun o e => rfl, fun h e => (h e).symm, fun h1 h2 e => (h1 e).trans (h2 e)⟩

/-- Declared resource bounds for a realization. -/
structure ResourceBound where
  local_state_bits : Nat
  message_bits : Nat
  causal_depth : Nat

/-- A finite Moore realization with declared start state, input-dependent
transitions, and an observable output map. -/
structure MooreRealization (State Input Output : Type*) where
  start : State
  step : State → Input → State
  output : State → Output

def runState {State Input Output : Type*} (R : MooreRealization State Input Output)
    (w : List Input) : State :=
  w.foldl R.step R.start

def residual {State Input Output : Type*} (R : MooreRealization State Input Output)
    (s : State) (w : List Input) : Output :=
  R.output (w.foldl R.step s)

/-- If two residual states differ on some future input word, they cannot be the
same internal state in any realization with the same observable behavior. -/
lemma residual_distinguishable_ne {State Input Output : Type*}
    (R : MooreRealization State Input Output) (s t : State)
    (h : ∃ w : List Input, residual R s w ≠ residual R t w) : s ≠ t := by
  rintro rfl
  rcases h with ⟨w, hw⟩
  exact hw rfl

/-- Concrete two-state realization with distinguishable residuals (nonvacuity). -/
def twoStateRealization : MooreRealization Bool Unit Bool :=
  { start := false, step := fun s _ => s, output := fun s => s }

lemma twoState_residual_distinguishable :
    ∃ w : List Unit, residual twoStateRealization false w ≠ residual twoStateRealization true w := by
  refine ⟨[], ?_⟩
  decide

theorem twoState_distinct_residual_states :
    (false : Bool) ≠ true :=
  residual_distinguishable_ne twoStateRealization false true twoState_residual_distinguishable

/-- Persistence under autonomous dynamics: a viable predicate is invariant. -/
def ViableInvariant {State : Type*} (F : State → State) (V : State → Prop) : Prop :=
  ∀ s, V s → V (F s)

/-- Reachability within k autonomous steps. -/
def ReachesWithin {State : Type*} (F : State → State) (V : State → Prop)
    (s : State) (k : Nat) : Prop :=
  V (F^[k] s)

/-- Repair capability: every damaged state from every viable state returns to
the viable set under autonomous dynamics within some finite number of steps. -/
def RepairableFromDamage {State : Type*} (F : State → State) (V : State → Prop)
    (Damage : State → State → Prop) : Prop :=
  ∀ s, V s → ∀ d, Damage s d → ∃ k : Nat, ReachesWithin F V d k

/-- Concrete negative persistence/repair result: identity dynamics with a
one-way damage from viable true to nonviable false never repairs. -/
def boolDamage : Bool → Bool → Prop := fun s d => s = true ∧ d = false

theorem identity_fails_repair :
    ¬ RepairableFromDamage (id : Bool → Bool) (fun b => b = true) boolDamage := by
  intro h
  rcases h true rfl false (by simp [boolDamage]) with ⟨k, hk⟩
  have hfalse : (id : Bool → Bool)^[k] false = false := by
    induction k with
    | zero => rfl
    | succ k ih => simpa [Function.iterate_succ_apply'] using ih
  simp [ReachesWithin, hfalse] at hk

/-- Concrete positive repair witness: a constant map to the viable state true
repairs every damaged Boolean state in one step. -/
theorem constant_map_repairs_bool :
    RepairableFromDamage (fun _ : Bool => true) (fun b => b = true) boolDamage := by
  intro s hs d hd
  refine ⟨1, ?_⟩
  simp [ReachesWithin]

end Stage1
end NecessaryOrganization

#print axioms NecessaryOrganization.Stage1.sameView_equivalence
#print axioms NecessaryOrganization.Stage1.residual_distinguishable_ne
#print axioms NecessaryOrganization.Stage1.twoState_residual_distinguishable
#print axioms NecessaryOrganization.Stage1.twoState_distinct_residual_states
#print axioms NecessaryOrganization.Stage1.identity_fails_repair
#print axioms NecessaryOrganization.Stage1.constant_map_repairs_bool
