import Mathlib

open Classical
set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Sustained Organization Stage 2: resource-indexed necessity, replaceable roles, and non-identifiability -/

namespace NecessaryOrganization
namespace Stage2

structure MooreRealization (State Input Output : Type*) where
  start : State
  step : State → Input → State
  output : State → Output

def runState {State Input Output : Type*} (R : MooreRealization State Input Output) (w : List Input) : State :=
  w.foldl R.step R.start

def runFrom {State Input Output : Type*} (R : MooreRealization State Input Output)
    (s : State) (w : List Input) : State :=
  w.foldl R.step s

def residual {State Input Output : Type*} (R : MooreRealization State Input Output) (s : State) (w : List Input) : Output :=
  R.output (w.foldl R.step s)

def BehaviorallyEquivalent {State Input Output : Type*}
    (R : MooreRealization State Input Output) (s t : State) : Prop :=
  ∀ w : List Input, residual R s w = residual R t w

lemma behavioralEquiv_refl {State Input Output : Type*}
    (R : MooreRealization State Input Output) (s : State) : BehaviorallyEquivalent R s s := by
  intro w; rfl

lemma behavioralEquiv_symm {State Input Output : Type*}
    {R : MooreRealization State Input Output} {s t : State}
    (h : BehaviorallyEquivalent R s t) : BehaviorallyEquivalent R t s := by
  intro w; exact (h w).symm

lemma behavioralEquiv_trans {State Input Output : Type*}
    {R : MooreRealization State Input Output} {s t u : State}
    (h1 : BehaviorallyEquivalent R s t) (h2 : BehaviorallyEquivalent R t u) :
    BehaviorallyEquivalent R s u := by
  intro w; exact (h1 w).trans (h2 w)

/-- Behaviorally equivalent states are replaceable roles: every future observation
row agrees. -/
def RoleReplaceable {State Input Output : Type*}
    (R : MooreRealization State Input Output) (s t : State) : Prop :=
  BehaviorallyEquivalent R s t

lemma roleReplaceable_iff {State Input Output : Type*}
    (R : MooreRealization State Input Output) (s t : State) :
    RoleReplaceable R s t ↔ BehaviorallyEquivalent R s t := Iff.rfl

/-- Resource-indexed admissible class: at most 2^B internal states. -/
def AdmissibleStateBound {State : Type*} [Fintype State] (B : Nat) : Prop :=
  Fintype.card State ≤ 2^B

lemma finite_distinguishable_histories_card_le {State Input Output : Type*}
    [Fintype State] [DecidableEq State]
    (R : MooreRealization State Input Output) (H : Finset (List Input))
    (h : ∀ u ∈ H, ∀ v ∈ H, u ≠ v →
      ∃ w : List Input, residual R (runState R u) w ≠ residual R (runState R v) w) :
    H.card ≤ Fintype.card State := by
  classical
  have hinj : Set.InjOn (fun w : List Input => runState R w) (H : Set (List Input)) := by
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

/-- Resource-indexed necessity: pairwise distinguishable public histories require at
least that many internal states, hence bound B must satisfy H.card ≤ 2^B. -/
theorem resource_indexed_necessity {State Input Output : Type*}
    [Fintype State] [DecidableEq State]
    (R : MooreRealization State Input Output) (B : Nat)
    (hbound : AdmissibleStateBound (State := State) B)
    (H : Finset (List Input))
    (h : ∀ u ∈ H, ∀ v ∈ H, u ≠ v →
      ∃ w : List Input, residual R (runState R u) w ≠ residual R (runState R v) w) :
    H.card ≤ 2^B :=
  le_trans (finite_distinguishable_histories_card_le R H h) hbound

/-- Concrete toggle realization instantiating the resource bound and role-replaceability
framework. -/
def toggleR : MooreRealization Bool Unit Bool :=
  { start := false, step := fun s _ => !s, output := fun s => s }

lemma toggle_histories_distinguishable :
    ∀ u ∈ ({[], [()]} : Finset (List Unit)),
      ∀ v ∈ ({[], [()]} : Finset (List Unit)), u ≠ v →
        ∃ w : List Unit, residual toggleR (runState toggleR u) w ≠ residual toggleR (runState toggleR v) w := by
  intro u hu v hv huv
  simp only [Finset.mem_insert, Finset.mem_singleton] at hu hv
  rcases hu with rfl | rfl <;> rcases hv with rfl | rfl
  · exact False.elim (huv rfl)
  · exact ⟨[], by decide⟩
  · exact ⟨[], by decide⟩
  · exact False.elim (huv rfl)

lemma toggle_resource_lower_bound :
    ({[], [()]} : Finset (List Unit)).card ≤ 2^1 := by
  have hadm : AdmissibleStateBound (State := Bool) 1 := by simp [AdmissibleStateBound]
  refine resource_indexed_necessity toggleR 1 hadm _ toggle_histories_distinguishable

/-- Concrete two-state duplicate-role world: distinct states are behaviorally
equivalent and hence replaceable roles. -/
def duplicateR : MooreRealization (Fin 2) Unit Bool :=
  { start := 0, step := fun s _ => s, output := fun _ => false }

lemma duplicate_roles_replaceable :
    (0 : Fin 2) ≠ 1 ∧ RoleReplaceable duplicateR 0 1 := by
  constructor
  · decide
  · intro w; simp [residual, runState, duplicateR]

/-- Non-identifiability impossibility: W2 adds an unreachable absorbing state to W1,
so every action-word trace (of any bounded or unbounded length) is identical while
state counts differ. No query word can identify the hidden state count. -/
def hideR1 : MooreRealization Bool Unit Bool := toggleR
def hideR2 : MooreRealization (Option Bool) Unit Bool :=
  { start := some false,
    step := fun s _ => match s with | some b => some (!b) | none => none,
    output := fun s => match s with | some b => b | none => false }

def trace {State Input Output : Type*} (R : MooreRealization State Input Output)
    (s : State) : List Input → List Output
  | [] => [R.output s]
  | a :: rest => R.output s :: trace R (R.step s a) rest

lemma hide_trace_some : ∀ (w : List Unit) (b : Bool),
    trace hideR2 (some b) w = trace hideR1 b w := by
  intro w
  induction w with
  | nil => intro b; simp [trace, hideR2, hideR1, toggleR]
  | cons a rest ih =>
      intro b
      simp [trace, hideR2, hideR1, toggleR]
      exact ih (!b)

lemma runFrom_hideR2_some : ∀ (w : List Unit) (b : Bool),
    ∃ b' : Bool, runFrom hideR2 (some b) w = some b' := by
  intro w
  induction w with
  | nil => intro b; exact ⟨b, rfl⟩
  | cons a rest ih =>
      intro b
      have hstep : hideR2.step (some b) a = some (!b) := rfl
      have := ih (!b)
      simpa [runFrom, hstep] using this

lemma hide_unreachable_none : ¬ ∃ w : List Unit, runState hideR2 w = none := by
  intro h
  rcases h with ⟨w, hw⟩
  rcases runFrom_hideR2_some w false with ⟨b, hb⟩
  change runFrom hideR2 (some false) w = none at hw
  rw [hb] at hw
  simp at hw

theorem hidden_state_count_not_identifiable :
    (∀ w : List Unit, trace hideR2 hideR2.start w = trace hideR1 hideR1.start w) ∧
    Fintype.card Bool ≠ Fintype.card (Option Bool) ∧
    (¬ ∃ w : List Unit, runState hideR2 w = none) := by
  refine ⟨?_, ?_, hide_unreachable_none⟩
  · intro w; simpa [hideR2, hideR1, toggleR] using hide_trace_some w false
  · decide


/-- Transition-redirection replacement: redirect any transition that would enter state
`s` to an equivalent state `t`. Behaviorally equivalent roles are interchangeable. -/
noncomputable def redirectStep {State Input Output : Type*} (R : MooreRealization State Input Output)
    (s t : State) (u : State) (a : Input) : State :=
  if R.step u a = s then t else R.step u a

noncomputable def redirected {State Input Output : Type*} (R : MooreRealization State Input Output)
    (s t : State) : MooreRealization State Input Output :=
  { start := R.start, step := redirectStep R s t, output := R.output }

lemma redirected_step_equiv {State Input Output : Type*}
    {R : MooreRealization State Input Output} {s t : State}
    (h : BehaviorallyEquivalent R s t) (u : State) (a : Input) :
    BehaviorallyEquivalent R (redirectStep R s t u a) (R.step u a) := by
  unfold redirectStep
  by_cases hstep : R.step u a = s
  · simp [hstep]
    exact behavioralEquiv_symm h
  · simp [hstep]
    exact behavioralEquiv_refl R (R.step u a)

lemma redirected_residual_eq {State Input Output : Type*}
    {R : MooreRealization State Input Output} {s t : State}
    (h : BehaviorallyEquivalent R s t) :
    ∀ (u : State) (w : List Input),
      residual (redirected R s t) u w = residual R u w := by
  intro u w
  induction w generalizing u with
  | nil => rfl
  | cons a rest ih =>
      change residual (redirected R s t) (redirectStep R s t u a) rest =
             residual R (R.step u a) rest
      rw [ih (redirectStep R s t u a)]
      exact redirected_step_equiv h u a rest

theorem role_replaceable_preserves_behavior {State Input Output : Type*}
    {R : MooreRealization State Input Output} {s t : State}
    (h : RoleReplaceable R s t) :
    ∀ w : List Input,
      residual (redirected R s t) R.start w = residual R R.start w := by
  intro w
  exact redirected_residual_eq h R.start w

end Stage2
end NecessaryOrganization

#print axioms NecessaryOrganization.Stage2.behavioralEquiv_trans
#print axioms NecessaryOrganization.Stage2.roleReplaceable_iff
#print axioms NecessaryOrganization.Stage2.finite_distinguishable_histories_card_le
#print axioms NecessaryOrganization.Stage2.resource_indexed_necessity
#print axioms NecessaryOrganization.Stage2.toggle_resource_lower_bound
#print axioms NecessaryOrganization.Stage2.duplicate_roles_replaceable
#print axioms NecessaryOrganization.Stage2.hide_unreachable_none
#print axioms NecessaryOrganization.Stage2.hidden_state_count_not_identifiable
#print axioms NecessaryOrganization.Stage2.redirected_step_equiv
#print axioms NecessaryOrganization.Stage2.redirected_residual_eq
#print axioms NecessaryOrganization.Stage2.role_replaceable_preserves_behavior
