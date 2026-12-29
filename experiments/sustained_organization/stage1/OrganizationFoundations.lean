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


/-- A transition world with explicit actions (interventions) and observations. -/
structure TransitionWorld (State Action Observation : Type*) where
  step : State → Action → State
  observe : State → Observation

def trace {State Action Observation : Type*}
    (W : TransitionWorld State Action Observation) (s : State) : List Action → List Observation
  | [] => [W.observe s]
  | a :: rest => W.observe s :: trace W (W.step s a) rest

/-- Observational equivalence of two world/state pairs under all action sequences. -/
def ObsEquivalent {State Action Observation : Type*}
    (W1 W2 : TransitionWorld State Action Observation) (s1 s2 : State) : Prop :=
  ∀ actions : List Action, trace W1 s1 actions = trace W2 s2 actions

lemma obsEquivalent_refl {State Action Observation : Type*}
    (W : TransitionWorld State Action Observation) (s : State) :
    ObsEquivalent W W s s := by
  intro actions; rfl

lemma obsEquivalent_symm {State Action Observation : Type*}
    {W1 W2 : TransitionWorld State Action Observation} {s1 s2 : State}
    (h : ObsEquivalent W1 W2 s1 s2) : ObsEquivalent W2 W1 s2 s1 := by
  intro actions; exact (h actions).symm

lemma obsEquivalent_trans {State Action Observation : Type*}
    {W1 W2 W3 : TransitionWorld State Action Observation} {s1 s2 s3 : State}
    (h12 : ObsEquivalent W1 W2 s1 s2) (h23 : ObsEquivalent W2 W3 s2 s3) :
    ObsEquivalent W1 W3 s1 s3 := by
  intro actions; exact (h12 actions).trans (h23 actions)

/-- A one-step generative organization witness: a declared action reaches a new
autonomously stable role in a viable state. -/
def GenerativeStep {State : Type*} (role : State → Nat) (F : State → State)
    (V : State → Prop) (act : State → State) (seed : State) : Prop :=
  V seed ∧ V (act seed) ∧ role (act seed) ≠ role seed ∧ F (act seed) = act seed

def boolRole : Bool → Nat := fun b => if b then 1 else 0
def boolViable : Bool → Prop := fun _ => True

lemma generative_step_witness :
    ∃ seed : Bool, GenerativeStep boolRole id boolViable (fun b => !b) seed := by
  refine ⟨false, ?_⟩
  simp [GenerativeStep, boolRole, boolViable]

lemma identity_action_not_generative_at_false :
    ¬ GenerativeStep boolRole id boolViable id false := by
  simp [GenerativeStep, boolRole, boolViable]

/-- Concrete centralized degeneracy control: a single 2-bit site with a global
repair action restores all four states to a viable state in one step. -/
def centralViable : Fin 4 → Prop := fun s => s = 1 ∨ s = 2
def centralRepair : Fin 4 → Fin 4 := fun _ => 1
lemma centralized_repair_restores_all :
    ∀ s : Fin 4, centralViable (centralRepair s) := by
  intro s; simp [centralViable, centralRepair]


/-- Resource-bounded realization class: a Moore realization together with declared
state, message and causal-depth values meeting a bound. -/
structure ResourceBoundedRealization {State Action Output : Type*}
    (B : ResourceBound) where
  realization : MooreRealization State Action Output
  state_bits : Nat
  message_bits : Nat
  causal_depth : Nat
  state_ok : state_bits ≤ B.local_state_bits
  message_ok : message_bits ≤ B.message_bits
  depth_ok : causal_depth ≤ B.causal_depth

/-- Monotonicity of admissibility under relaxing resource bounds. -/
lemma resource_bound_monotone {State Action Output : Type*}
    {B1 B2 : ResourceBound}
    (h1 : B1.local_state_bits ≤ B2.local_state_bits)
    (h2 : B1.message_bits ≤ B2.message_bits)
    (h3 : B1.causal_depth ≤ B2.causal_depth)
    (R : @ResourceBoundedRealization State Action Output B1) :
    ∃ R2 : @ResourceBoundedRealization State Action Output B2, R2.realization = R.realization := by
  refine ⟨⟨R.realization, R.state_bits, R.message_bits, R.causal_depth,
      Nat.le_trans R.state_ok h1, Nat.le_trans R.message_ok h2, Nat.le_trans R.depth_ok h3⟩, rfl⟩

/-- A finite set of distinguishable residual histories requires at least that many
internal states in every Moore realization: pairwise distinguishability makes the
history-to-state map injective. -/
lemma finite_distinguishable_histories_card_le {State Action Output : Type*}
    [Fintype State] [DecidableEq State]
    (R : MooreRealization State Action Output) (H : Finset (List Action))
    (h : ∀ u ∈ H, ∀ v ∈ H, u ≠ v →
      ∃ w : List Action, residual R (runState R u) w ≠ residual R (runState R v) w) :
    H.card ≤ Fintype.card State := by
  classical
  have hinj : Set.InjOn (fun w : List Action => runState R w) (H : Set (List Action)) := by
    intro u hu v hv huv
    by_contra hne
    rcases h u (by simpa using hu) v (by simpa using hv) hne with ⟨w, hw⟩
    apply hw
    have heq : runState R u = runState R v := huv
    simp [residual, heq]
  have himg := Finset.card_image_of_injOn hinj
  calc H.card = (H.image (fun w => runState R w)).card := himg.symm
    _ ≤ (Finset.univ : Finset State).card := Finset.card_le_univ _
    _ = Fintype.card State := by simp

/-- Generative organization definition corresponding to the executable certificate:
declared action reaches a distinct new role, autonomously fixed, viable, and
damage/restore repair-stable. -/
structure OrganizationProgram (State : Type*) where
  role : State → Nat
  F : State → State
  viable : State → Prop
  act : State → State
  damage : State → State
  restore : State → State

def GenerativeAt {State : Type*} (P : OrganizationProgram State) (seed new : State) : Prop :=
  P.viable seed ∧ P.viable new ∧ new = P.act seed ∧ P.role new ≠ P.role seed ∧
  P.F new = new ∧ P.restore (P.damage new) = new

lemma generative_at_implies_distinct_role {State : Type*}
    (P : OrganizationProgram State) {seed new : State} (h : GenerativeAt P seed new) :
    P.role new ≠ P.role seed := h.2.2.2.1

def demoGenerativeProgram : OrganizationProgram Bool :=
  { role := boolRole, F := id, viable := boolViable,
    act := fun b => !b, damage := id, restore := id }

lemma demo_generative_witness :
    GenerativeAt demoGenerativeProgram false true := by
  simp [GenerativeAt, demoGenerativeProgram, boolRole, boolViable]

def demoStaticControl : OrganizationProgram Bool :=
  { role := boolRole, F := id, viable := boolViable,
    act := id, damage := id, restore := id }

lemma demo_static_control_not_generative :
    ¬ GenerativeAt demoStaticControl false true := by
  simp [GenerativeAt, demoStaticControl, boolRole, boolViable]


/-- Concrete toggle realization and two distinguishable histories instantiate the
finite-cardinality lower bound nonvacuously. -/
def toggleRealization : MooreRealization Bool Unit Bool :=
  { start := false, step := fun s _ => !s, output := fun s => s }

lemma toggle_two_histories_distinguishable :
    ∀ u ∈ ({[], [()]} : Finset (List Unit)),
      ∀ v ∈ ({[], [()]} : Finset (List Unit)), u ≠ v →
        ∃ w : List Unit,
          residual toggleRealization (runState toggleRealization u) w ≠
          residual toggleRealization (runState toggleRealization v) w := by
  intro u hu v hv huv
  simp only [Finset.mem_insert, Finset.mem_singleton] at hu hv
  rcases hu with rfl | rfl <;> rcases hv with rfl | rfl
  · exact False.elim (huv rfl)
  · exact ⟨[], by decide⟩
  · exact ⟨[], by decide⟩
  · exact False.elim (huv rfl)

lemma toggle_two_histories_lower_bound :
    ({[], [()]} : Finset (List Unit)).card ≤ Fintype.card Bool := by
  refine finite_distinguishable_histories_card_le toggleRealization _ ?_
  exact toggle_two_histories_distinguishable

/-- Concrete nontrivial three-state generative organization witness with
non-universal viable predicate and nontrivial damage/restore maps. -/
def role3 : Fin 3 → Nat := fun s => s.val
def viable3 : Fin 3 → Prop := fun s => s.val ≠ 2
def F3 : Fin 3 → Fin 3 := fun s => if s.val = 2 then 0 else s
def act3 : Fin 3 → Fin 3 := fun s => if s.val = 0 then 1 else s
def damage3 : Fin 3 → Fin 3 := fun s => if s.val = 1 then 2 else s
def restore3 : Fin 3 → Fin 3 := fun s => if s.val = 2 then 1 else s

def prog3 : OrganizationProgram (Fin 3) :=
  { role := role3, F := F3, viable := viable3, act := act3, damage := damage3, restore := restore3 }

lemma prog3_generative : GenerativeAt prog3 0 1 := by
  simp [GenerativeAt, prog3, role3, viable3, F3, act3, damage3, restore3]

def prog3Static : OrganizationProgram (Fin 3) :=
  { role := role3, F := F3, viable := viable3, act := id, damage := damage3, restore := restore3 }

lemma prog3_static_not_generative : ¬ GenerativeAt prog3Static 0 1 := by
  simp [GenerativeAt, prog3Static, role3, viable3, F3, act3, damage3, restore3]

/-- Concrete causal world/observer and resource-bounded realization connect the
foundational structures to behavioral and resource theorems. -/
def unitCausalWorld : CausalWorld Unit :=
  { rel := fun _ _ => False, trans := by intro a b c h; exact False.elim h,
    irrefl := by intro a h; exact h }

def unitObserver : Observer unitCausalWorld := { view := fun _ => true }

lemma unit_observer_sameView : SameView unitObserver unitObserver :=
  sameView_equivalence.refl unitObserver

def unitBound : ResourceBound :=
  { local_state_bits := 1, message_bits := 1, causal_depth := 1 }

def toggleBounded : ResourceBoundedRealization (State := Bool) (Action := Unit) (Output := Bool) unitBound :=
  { realization := toggleRealization, state_bits := 1, message_bits := 1, causal_depth := 1,
    state_ok := by decide, message_ok := by decide, depth_ok := by decide }

lemma toggle_bounded_exists :
    ∃ _ : ResourceBoundedRealization (State := Bool) (Action := Unit) (Output := Bool) unitBound, True :=
  ⟨toggleBounded, trivial⟩

end Stage1
end NecessaryOrganization

#print axioms NecessaryOrganization.Stage1.sameView_equivalence
#print axioms NecessaryOrganization.Stage1.residual_distinguishable_ne
#print axioms NecessaryOrganization.Stage1.twoState_residual_distinguishable
#print axioms NecessaryOrganization.Stage1.twoState_distinct_residual_states
#print axioms NecessaryOrganization.Stage1.identity_fails_repair
#print axioms NecessaryOrganization.Stage1.constant_map_repairs_bool
#print axioms NecessaryOrganization.Stage1.obsEquivalent_trans
#print axioms NecessaryOrganization.Stage1.generative_step_witness
#print axioms NecessaryOrganization.Stage1.identity_action_not_generative_at_false
#print axioms NecessaryOrganization.Stage1.centralized_repair_restores_all
#print axioms NecessaryOrganization.Stage1.resource_bound_monotone
#print axioms NecessaryOrganization.Stage1.finite_distinguishable_histories_card_le
#print axioms NecessaryOrganization.Stage1.generative_at_implies_distinct_role
#print axioms NecessaryOrganization.Stage1.demo_generative_witness
#print axioms NecessaryOrganization.Stage1.demo_static_control_not_generative
#print axioms NecessaryOrganization.Stage1.toggle_two_histories_lower_bound
#print axioms NecessaryOrganization.Stage1.prog3_generative
#print axioms NecessaryOrganization.Stage1.prog3_static_not_generative
#print axioms NecessaryOrganization.Stage1.unit_observer_sameView
#print axioms NecessaryOrganization.Stage1.toggle_bounded_exists
