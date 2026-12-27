import Mathlib

/-!
# Inaugural formal foundations for computational spacetime

This file is a self-contained Lean 4 development of four foundational
statements used by the Necessary Spacetime of Computation program:

1. **Partial-order causality has no intrinsic global clock.**  A finite causal
   order admits an injective order-reflecting clock into `Nat` if and only if
   it is total.  Parallel composition of two nonempty causal orders is never
   total and keeps cross-component events spacelike.

2. **Trace equivalence is a congruence and local projections are invariant.**
   A finite event word with a process-label independence relation admits
   commutations of adjacent actions from different processes.  The resulting
   trace equivalence is a congruence for sequential composition, and every
   per-process observation projection is invariant.

3. **Minimal residual quotient of a finite causal/Moore observation model is
   unique up to isomorphism.**  States carry local residuals (their complete
   future observation profiles under all finite schedules).  The canonical
   residual quotient is separated, has minimal state count, and any separated
   realization with the same residual range is isomorphic to it.

4. **Representation-change invariance and non-identifiability.**  A declared
   Moore homomorphism transports residual equality forward; an injective
   observation relabeling makes the transport exact.  Conversely, unobservable
   hidden tags and constant observations give explicit non-identifiability
   witnesses: behaviorally identical models of the same cardinality need not
   be isomorphic.

All proofs are checked by Lean's kernel using only standard axioms.  See
`README.md` for the theorem map, intended semantics, limitations, and
non-vacuity witnesses.
-/

namespace NecessarySpacetime
namespace Inaugural

/-! ## 1. Partial-order causality and the absence of an intrinsic global clock -/

/-- A finite (or arbitrary) causal order on events.  The only primitive is the
causal preorder `le`; no linear order, time coordinate, or global clock is
assumed. -/
structure CausalOrder (Event : Type) where
  le : Event → Event → Prop
  le_refl : ∀ a, le a a
  le_trans : ∀ a b c, le a b → le b c → le a c
  le_antisymm : ∀ a b, le a b → le b a → a = b

namespace CausalOrder

variable {E E₁ E₂ : Type}

/-- Strict causal precedence: `a` causally precedes `b` and not conversely. -/
def Strict (o : CausalOrder E) (a b : E) : Prop := o.le a b ∧ ¬ o.le b a

/-- Spacelike (causally incomparable) events. -/
def Spacelike (o : CausalOrder E) (a b : E) : Prop := ¬ o.le a b ∧ ¬ o.le b a

/-- A causal order is total when every pair of events is causally comparable. -/
def Total (o : CausalOrder E) : Prop := ∀ a b, o.le a b ∨ o.le b a

theorem strict_irrefl (o : CausalOrder E) (a : E) : ¬ o.Strict a a :=
  fun h => h.2 h.1

theorem strict_asymm (o : CausalOrder E) {a b : E} (h : o.Strict a b) :
    ¬ o.Strict b a :=
  fun hba => h.2 hba.1

theorem strict_trans (o : CausalOrder E) {a b c : E}
    (hab : o.Strict a b) (hbc : o.Strict b c) : o.Strict a c := by
  refine ⟨o.le_trans a b c hab.1 hbc.1, ?_⟩
  intro hca
  exact hbc.2 (o.le_trans c a b hca hab.1)

theorem spacelike_symm (o : CausalOrder E) {a b : E}
    (h : o.Spacelike a b) : o.Spacelike b a :=
  ⟨h.2, h.1⟩

theorem spacelike_irrefl (o : CausalOrder E) (a : E) : ¬ o.Spacelike a a :=
  fun h => h.1 (o.le_refl a)

theorem not_total_iff_exists_spacelike (o : CausalOrder E) :
    ¬ o.Total ↔ ∃ a b, o.Spacelike a b := by
  constructor
  · intro h
    simp only [Total, not_forall, not_or] at h
    obtain ⟨a, b, h1, h2⟩ := h
    exact ⟨a, b, h1, h2⟩
  · rintro ⟨a, b, hab, hba⟩ htot
    rcases htot a b with h | h
    · exact hab h
    · exact hba h

/-- Number of strict causal predecessors of an event.  This is the canonical
layer height used to construct a clock when the order is total. -/
noncomputable def strictPastCount (o : CausalOrder E) [Fintype E] (e : E) : Nat := by
  classical
  exact (Finset.univ.filter (fun x => o.Strict x e)).card

theorem strictPastCount_lt (o : CausalOrder E) [Fintype E] {a b : E}
    (h : o.Strict a b) : strictPastCount o a < strictPastCount o b := by
  classical
  let Sa := Finset.univ.filter (fun x => o.Strict x a)
  let Sb := Finset.univ.filter (fun x => o.Strict x b)
  have hsub : Sa ⊆ Sb := by
    intro x hx
    simp only [Sa, Sb, Finset.mem_filter, Finset.mem_univ, true_and] at hx ⊢
    exact o.strict_trans hx h
  have hne : Sa ≠ Sb := by
    intro heq
    have ha : a ∈ Sb := by
      simp only [Sb, Finset.mem_filter, Finset.mem_univ, true_and]
      exact h
    have hmem : a ∈ Sa := by rw [heq]; exact ha
    simp only [Sa, Finset.mem_filter, Finset.mem_univ, true_and] at hmem
    exact o.strict_irrefl a hmem
  have hssub : Sa ⊂ Sb := Finset.ssubset_iff_subset_ne.mpr ⟨hsub, hne⟩
  simpa [strictPastCount, Sa, Sb] using Finset.card_lt_card hssub

/-- **No intrinsic global clock without totality.**  For a finite causal order,
an injective clock `t : E → Nat` that exactly reflects causal order exists if
and only if the order is total.  Any non-total causal order therefore has
spacelike pairs that no exact global time coordinate can represent. -/
theorem total_iff_exists_nat_clock (o : CausalOrder E) [Fintype E] :
    o.Total ↔ ∃ t : E → Nat, Function.Injective t ∧
      ∀ a b, o.le a b ↔ t a ≤ t b := by
  constructor
  · intro htot
    refine ⟨strictPastCount o, ?_, ?_⟩
    · intro a b hab
      by_contra hne
      rcases htot a b with hle | hle
      · have hs : o.Strict a b :=
          ⟨hle, fun hba => hne (o.le_antisymm a b hle hba)⟩
        have hlt := strictPastCount_lt o hs
        omega
      · have hs : o.Strict b a :=
          ⟨hle, fun hab' => hne (o.le_antisymm a b hab' hle)⟩
        have hlt := strictPastCount_lt o hs
        omega
    · intro a b
      constructor
      · intro hle
        by_cases heq : a = b
        · subst heq
          exact Nat.le_refl _
        · have hs : o.Strict a b :=
            ⟨hle, fun hba => heq (o.le_antisymm a b hle hba)⟩
          exact Nat.le_of_lt (strictPastCount_lt o hs)
      · intro hleNat
        by_contra hnot
        rcases htot a b with h | h
        · exact hnot h
        · have hs : o.Strict b a := ⟨h, hnot⟩
          have hlt := strictPastCount_lt o hs
          omega
  · rintro ⟨t, _hinj, hreflect⟩ a b
    rcases le_total (t a) (t b) with h | h
    · exact Or.inl ((hreflect a b).mpr h)
    · exact Or.inr ((hreflect b a).mpr h)

/-- If a causal order has a spacelike pair, no injective order-reflecting clock
into `Nat` can exist. -/
theorem no_nat_clock_of_spacelike (o : CausalOrder E) [Fintype E] {a b : E}
    (h : o.Spacelike a b) :
    ¬ ∃ t : E → Nat, Function.Injective t ∧
      ∀ x y, o.le x y ↔ t x ≤ t y := by
  intro hclock
  have htot : o.Total := (total_iff_exists_nat_clock o).mpr hclock
  rcases htot a b with hle | hle
  · exact h.1 hle
  · exact h.2 hle

/-- Parallel composition of two causal orders: no cross-component causal
influence is added. -/
def parallel (o₁ : CausalOrder E₁) (o₂ : CausalOrder E₂) :
    CausalOrder (E₁ ⊕ E₂) where
  le x y := match x, y with
    | Sum.inl a, Sum.inl b => o₁.le a b
    | Sum.inr a, Sum.inr b => o₂.le a b
    | _, _ => False
  le_refl := by
    intro x
    cases x with
    | inl a => exact o₁.le_refl a
    | inr a => exact o₂.le_refl a
  le_trans := by
    intro x y z hxy hyz
    cases x with
    | inl a =>
      cases y with
      | inl b =>
        cases z with
        | inl c => exact o₁.le_trans a b c hxy hyz
        | inr c => exact False.elim hyz
      | inr b => exact False.elim hxy
    | inr a =>
      cases y with
      | inl b => exact False.elim hxy
      | inr b =>
        cases z with
        | inl c => exact False.elim hyz
        | inr c => exact o₂.le_trans a b c hxy hyz
  le_antisymm := by
    intro x y hxy hyx
    cases x with
    | inl a =>
      cases y with
      | inl b => exact congrArg Sum.inl (o₁.le_antisymm a b hxy hyx)
      | inr b => exact False.elim hxy
    | inr a =>
      cases y with
      | inl b => exact False.elim hyx
      | inr b => exact congrArg Sum.inr (o₂.le_antisymm a b hxy hyx)

theorem parallel_le_inl (o₁ : CausalOrder E₁) (o₂ : CausalOrder E₂)
    (a b : E₁) : (parallel o₁ o₂).le (Sum.inl a) (Sum.inl b) ↔ o₁.le a b :=
  Iff.rfl

theorem parallel_le_inr (o₁ : CausalOrder E₁) (o₂ : CausalOrder E₂)
    (a b : E₂) : (parallel o₁ o₂).le (Sum.inr a) (Sum.inr b) ↔ o₂.le a b :=
  Iff.rfl

theorem parallel_cross_spacelike (o₁ : CausalOrder E₁) (o₂ : CausalOrder E₂)
    (a : E₁) (b : E₂) :
    (parallel o₁ o₂).Spacelike (Sum.inl a) (Sum.inr b) := by
  constructor <;> intro h <;> exact h

/-- Parallel composition of two nonempty causal orders is never total, so it
never admits a global causal clock. -/
theorem parallel_not_total (o₁ : CausalOrder E₁) (o₂ : CausalOrder E₂)
    (h₁ : Nonempty E₁) (h₂ : Nonempty E₂) :
    ¬ (parallel o₁ o₂).Total := by
  intro htot
  obtain ⟨a⟩ := h₁
  obtain ⟨b⟩ := h₂
  have hsp := parallel_cross_spacelike o₁ o₂ a b
  rcases htot (Sum.inl a) (Sum.inr b) with h | h
  · exact hsp.1 h
  · exact hsp.2 h

end CausalOrder

/-- The two-event antichain: no causal relation between `false` and `true`. -/
def antichainBool : CausalOrder Bool where
  le a b := a = b
  le_refl := by intro a; rfl
  le_trans := by intro a b c h1 h2; exact h1.trans h2
  le_antisymm := by intro a b h1 h2; exact h1

theorem antichainBool_spacelike : antichainBool.Spacelike false true := by
  constructor <;> simp [antichainBool]

/-- Non-vacuity witness: the two-event antichain has spacelike events and hence
no exact global clock into `Nat`. -/
theorem antichainBool_no_global_clock :
    ¬ ∃ t : Bool → Nat, Function.Injective t ∧
      ∀ a b, antichainBool.le a b ↔ t a ≤ t b :=
  CausalOrder.no_nat_clock_of_spacelike antichainBool antichainBool_spacelike

/-! ## 2. Trace equivalence: congruence and local projection invariance -/

section Traces

variable {Act Proc : Type}

/-- One elementary commutation: swap two adjacent actions belonging to
different processes.  Actions of the same process do not commute. -/
inductive TraceStep (proc : Act → Proc) : List Act → List Act → Prop
  | swap (pre suf : List Act) (a b : Act) (h : proc a ≠ proc b) :
      TraceStep proc (pre ++ a :: b :: suf) (pre ++ b :: a :: suf)

/-- Mazurkiewicz-style trace equivalence: reflexive-transitive closure of
elementary commutations. -/
def TraceEq (proc : Act → Proc) (u v : List Act) : Prop :=
  Relation.ReflTransGen (TraceStep proc) u v

theorem traceEq_refl (proc : Act → Proc) (u : List Act) : TraceEq proc u u :=
  Relation.ReflTransGen.refl

theorem traceEq_trans {proc : Act → Proc} {u v w : List Act}
    (huv : TraceEq proc u v) (hvw : TraceEq proc v w) : TraceEq proc u w :=
  Relation.ReflTransGen.trans huv hvw

theorem traceStep_symm {proc : Act → Proc} {u v : List Act}
    (h : TraceStep proc u v) : TraceStep proc v u := by
  cases h with
  | swap pre suf a b hab =>
    exact TraceStep.swap pre suf b a (fun hba => hab hba.symm)

theorem traceEq_symm {proc : Act → Proc} {u v : List Act}
    (h : TraceEq proc u v) : TraceEq proc v u := by
  induction h with
  | refl => exact Relation.ReflTransGen.refl
  | tail _ hstep ih =>
    exact Relation.ReflTransGen.head (traceStep_symm hstep) ih

theorem traceStep_append_left {proc : Act → Proc} (pre : List Act)
    {u v : List Act} (h : TraceStep proc u v) :
    TraceStep proc (pre ++ u) (pre ++ v) := by
  cases h with
  | swap r suf a b hab =>
    simpa [List.append_assoc] using TraceStep.swap (pre ++ r) suf a b hab

theorem traceStep_append_right {proc : Act → Proc} (suf : List Act)
    {u v : List Act} (h : TraceStep proc u v) :
    TraceStep proc (u ++ suf) (v ++ suf) := by
  cases h with
  | swap r q a b hab =>
    simpa [List.append_assoc] using TraceStep.swap r (q ++ suf) a b hab

theorem traceEq_append_left {proc : Act → Proc} (pre : List Act)
    {u v : List Act} (h : TraceEq proc u v) :
    TraceEq proc (pre ++ u) (pre ++ v) := by
  induction h with
  | refl => exact Relation.ReflTransGen.refl
  | tail _ hstep ih =>
    exact Relation.ReflTransGen.tail ih (traceStep_append_left pre hstep)

theorem traceEq_append_right {proc : Act → Proc} (suf : List Act)
    {u v : List Act} (h : TraceEq proc u v) :
    TraceEq proc (u ++ suf) (v ++ suf) := by
  induction h with
  | refl => exact Relation.ReflTransGen.refl
  | tail _ hstep ih =>
    exact Relation.ReflTransGen.tail ih (traceStep_append_right suf hstep)

/-- **Sequential-composition congruence.**  Replacing two sub-traces by
trace-equivalent sub-traces preserves trace equivalence of their concatenation. -/
theorem traceEq_append_congr {proc : Act → Proc} {u v x y : List Act}
    (h₁ : TraceEq proc u v) (h₂ : TraceEq proc x y) :
    TraceEq proc (u ++ x) (v ++ y) :=
  Relation.ReflTransGen.trans (traceEq_append_right x h₁)
    (traceEq_append_left v h₂)

/-- Projection of a trace onto the actions of a single process. -/
def project [DecidableEq Proc] (proc : Act → Proc) (p : Proc) (u : List Act) :
    List Act :=
  u.filter (fun a => decide (proc a = p))

theorem project_swap [DecidableEq Proc] {proc : Act → Proc} {a b : Act}
    (hab : proc a ≠ proc b) (p : Proc) (pre suf : List Act) :
    project proc p (pre ++ a :: b :: suf) =
      project proc p (pre ++ b :: a :: suf) := by
  have hab_cons :
      (a :: b :: suf).filter (fun z => decide (proc z = p)) =
      (b :: a :: suf).filter (fun z => decide (proc z = p)) := by
    by_cases ha : proc a = p <;> by_cases hb : proc b = p
    · exact absurd (ha.trans hb.symm) hab
    · simp [ha, hb]
    · simp [ha, hb]
    · simp [ha, hb]
  simp only [project, List.filter_append, hab_cons]

theorem traceStep_project [DecidableEq Proc] {proc : Act → Proc}
    {u v : List Act} (h : TraceStep proc u v) (p : Proc) :
    project proc p u = project proc p v := by
  cases h with
  | swap pre suf a b hab => exact project_swap hab p pre suf

/-- **Local-view invariance.**  Every per-process projection is invariant under
trace equivalence; global commutations across processes never alter any local
observer's trace. -/
theorem traceEq_project [DecidableEq Proc] {proc : Act → Proc}
    {u v : List Act} (h : TraceEq proc u v) (p : Proc) :
    project proc p u = project proc p v := by
  induction h with
  | refl => rfl
  | tail _ hstep ih => exact ih.trans (traceStep_project hstep p)

/-- Non-vacuity: two actions of distinct processes commute. -/
theorem two_process_swap_traceEq :
    TraceEq (Act := Bool) (Proc := Bool) id [false, true] [true, false] :=
  Relation.ReflTransGen.tail Relation.ReflTransGen.refl
    (TraceStep.swap [] [] false true (by decide))

/-- Non-vacuity: two actions of the same process do not commute. -/
theorem same_process_swap_not_traceEq :
    ¬ TraceEq (Act := Bool) (Proc := Unit) (fun _ => ()) [false, true] [true, false] := by
  intro h
  have hproj := traceEq_project (proc := fun _ : Bool => ()) h ()
  simp [project] at hproj

end Traces

/-! ## 3. Finite causal/Moore observation models and residual quotients -/

section Observation

structure MooreModel (State Input Output : Type) where
  step : State → Input → State
  obs : State → Output

namespace MooreModel

variable {S T I O : Type}

/-- Execute a finite schedule of local probes, without any external clock:
the schedule is a word, not a tick sequence. -/
def run (m : MooreModel S I O) : S → List I → S
  | s, [] => s
  | s, a :: w => run m (m.step s a) w

/-- The local residual of a state: its complete future observation profile
under every finite probe word. -/
def residual (m : MooreModel S I O) (s : S) : List I → O :=
  fun w => m.obs (run m s w)

theorem residual_cons (m : MooreModel S I O) (s : S) (a : I) (w : List I) :
    residual m s (a :: w) = residual m (m.step s a) w := rfl

theorem residual_step_congr (m : MooreModel S I O) {s t : S}
    (h : residual m s = residual m t) (a : I) :
    residual m (m.step s a) = residual m (m.step t a) := by
  funext w
  exact congrFun h (a :: w)

/-- States modulo equality of local residuals. -/
def ResidualState (m : MooreModel S I O) : Type :=
  {r : List I → O // ∃ s : S, residual m s = r}

/-- The canonical residual quotient model: states are distinct residuals,
transitions shift the input word, and output reads the empty word. -/
noncomputable def residualQuotient (m : MooreModel S I O) :
    MooreModel (ResidualState m) I O where
  step r a := ⟨fun w => r.1 (a :: w), by
    obtain ⟨s, hs⟩ := r.2
    refine ⟨m.step s a, ?_⟩
    funext w
    rw [← hs]
    rfl⟩
  obs r := r.1 []

theorem residualQuotient_residual (m : MooreModel S I O) (r : ResidualState m) :
    residual (residualQuotient m) r = r.1 := by
  funext w
  induction w generalizing r with
  | nil => rfl
  | cons a w ih =>
    rw [residual_cons, ih ((residualQuotient m).step r a)]
    rfl

theorem residualQuotient_map_surjective (m : MooreModel S I O) :
    Function.Surjective (fun s : S =>
      (⟨residual m s, ⟨s, rfl⟩⟩ : ResidualState m)) := by
  intro r
  obtain ⟨s, hs⟩ := r.2
  exact ⟨s, Subtype.ext hs⟩

/-- Distinct residual-quotient states have distinct local residuals. -/
theorem residualQuotient_separated (m : MooreModel S I O) :
    Function.Injective (residual (residualQuotient m)) := by
  intro r₁ r₂ h
  apply Subtype.ext
  simpa [residualQuotient_residual m r₁, residualQuotient_residual m r₂] using h

noncomputable instance residualStateFintype (m : MooreModel S I O) [Fintype S] :
    Fintype (ResidualState m) := by
  classical
  exact Fintype.ofSurjective _ (residualQuotient_map_surjective m)

/-- The residual quotient has no more states than the original model. -/
theorem residualQuotient_card_le (m : MooreModel S I O) [Fintype S] :
    Fintype.card (ResidualState m) ≤ Fintype.card S := by
  classical
  exact Fintype.card_le_of_surjective _ (residualQuotient_map_surjective m)

/-- Isomorphism of Moore models with the same input and output alphabets. -/
structure Iso (m : MooreModel S I O) (n : MooreModel T I O) where
  toEquiv : S ≃ T
  obs_iso : ∀ s, n.obs (toEquiv s) = m.obs s
  step_iso : ∀ s a, toEquiv (m.step s a) = n.step (toEquiv s) a

/-- **Uniqueness of the minimal residual quotient up to isomorphism.**  Any
separated realization whose residual range equals that of `m` is isomorphic to
the canonical residual quotient of `m`. -/
theorem residualQuotient_unique_iso (m : MooreModel S I O) (n : MooreModel T I O)
    (hn_sep : Function.Injective (residual n))
    (hn_range : Set.range (residual n) = Set.range (residual m)) :
    Nonempty (Iso n (residualQuotient m)) := by
  classical
  let φ : T → ResidualState m := fun t =>
    ⟨residual n t, by
      have ht : residual n t ∈ Set.range (residual n) := ⟨t, rfl⟩
      rw [hn_range] at ht
      exact ht⟩
  have hφ_inj : Function.Injective φ := by
    intro t₁ t₂ h
    exact hn_sep (congrArg Subtype.val h)
  have hφ_surj : Function.Surjective φ := by
    intro r
    have hr : r.1 ∈ Set.range (residual m) := r.2
    rw [← hn_range] at hr
    obtain ⟨t, ht⟩ := hr
    exact ⟨t, Subtype.ext ht⟩
  have hbij : Function.Bijective φ := ⟨hφ_inj, hφ_surj⟩
  let e : T ≃ ResidualState m := Equiv.ofBijective φ hbij
  have he_apply : ∀ t, e t = φ t := fun t =>
    Equiv.ofBijective_apply φ hbij t
  have he : ∀ t, (e t).1 = residual n t := by
    intro t
    rw [he_apply t]
  refine ⟨{
    toEquiv := e
    obs_iso := by
      intro t
      change n.obs t = (residualQuotient m).obs (e t)
      change n.obs t = (e t).1 []
      rw [he t]
      rfl
    step_iso := by
      intro t a
      apply Subtype.ext
      funext w
      change residual n (n.step t a) w = (e t).1 (a :: w)
      rw [he t]
      rfl }⟩

end MooreModel

/-! ## 4. Observation equivalence under declared representation changes -/

/-- A declared representation change from model `m` to model `n`: a state map,
an output relabeling, and commutation with observation and transitions.  The
input/probe alphabet is held fixed. -/
structure Hom {S T I O O' : Type}
    (m : MooreModel S I O) (n : MooreModel T I O') where
  mapState : S → T
  mapOut : O → O'
  obs_comm : ∀ s, n.obs (mapState s) = mapOut (m.obs s)
  step_comm : ∀ s a, mapState (m.step s a) = n.step (mapState s) a

namespace Hom

variable {S T I O O' : Type} {m : MooreModel S I O} {n : MooreModel T I O'}

/-- A declared representation change transports local residuals along the
observation relabeling. -/
theorem residual (h : Hom m n) (s : S) (w : List I) :
    MooreModel.residual n (h.mapState s) w =
      h.mapOut (MooreModel.residual m s w) := by
  induction w generalizing s with
  | nil => exact h.obs_comm s
  | cons a w ih =>
    simpa [MooreModel.residual_cons, h.step_comm s a] using ih (m.step s a)

/-- Observational equivalence is preserved forward under any declared
representation change. -/
theorem residual_eq (h : Hom m n) {s t : S}
    (hst : MooreModel.residual m s = MooreModel.residual m t) :
    MooreModel.residual n (h.mapState s) = MooreModel.residual n (h.mapState t) := by
  funext w
  rw [h.residual s w, h.residual t w, congrFun hst w]

/-- If the observation relabeling is injective, observational equivalence is
reflected exactly as well as preserved. -/
theorem residual_eq_iff_of_injective_mapOut (h : Hom m n)
    (hinj : Function.Injective h.mapOut) {s t : S} :
    MooreModel.residual n (h.mapState s) = MooreModel.residual n (h.mapState t) ↔
      MooreModel.residual m s = MooreModel.residual m t := by
  constructor
  · intro hres
    funext w
    apply hinj
    have hw := congrFun hres w
    rw [h.residual s w, h.residual t w] at hw
    exact hw
  · intro hst
    exact h.residual_eq hst

end Hom

/-! ## 5. Non-identifiability and interchangeability witnesses -/

/-- Attach an unobserved tag to every base state.  The observation ignores the
tag, while `tagStep` may evolve it arbitrarily. -/
def taggedModel {S T I O : Type} (base : MooreModel S I O) (tagStep : T → T) :
    MooreModel (S × T) I O where
  step x a := (base.step x.1 a, tagStep x.2)
  obs x := base.obs x.1

/-- Unobservable tags have no effect on any local residual. -/
theorem residual_taggedModel {S T I O : Type} (base : MooreModel S I O)
    (tagStep : T → T) (s : S) (t : T) (w : List I) :
    MooreModel.residual (taggedModel base tagStep) (s, t) w =
      MooreModel.residual base s w := by
  induction w generalizing s t with
  | nil => rfl
  | cons a w ih =>
    change MooreModel.residual (taggedModel base tagStep)
      (base.step s a, tagStep t) w = MooreModel.residual base s (a :: w)
    rw [ih (base.step s a) (tagStep t)]
    rw [MooreModel.residual_cons]

/-- **Interchangeability theorem.**  Any two hidden-tag dynamics produce exactly
the same local residuals on the same base state. -/
theorem taggedModel_residual_indep_tag {S T I O : Type} (base : MooreModel S I O)
    (tagStep₁ tagStep₂ : T → T) (s : S) (t₁ t₂ : T) (w : List I) :
    MooreModel.residual (taggedModel base tagStep₁) (s, t₁) w =
      MooreModel.residual (taggedModel base tagStep₂) (s, t₂) w := by
  rw [residual_taggedModel, residual_taggedModel]

/-- Base model with one state, one trivial input, and constant output `false`. -/
def unitFalseModel : MooreModel Unit Unit Bool where
  step _ _ := ()
  obs _ := false

/-- Witness model 1: hidden tag kept fixed. -/
def hiddenIdModel : MooreModel (Unit × Bool) Unit Bool :=
  taggedModel unitFalseModel id

/-- Witness model 2: hidden tag flipped at every event. -/
def hiddenFlipModel : MooreModel (Unit × Bool) Unit Bool :=
  taggedModel unitFalseModel Bool.not

/-- The two witness models have identical residuals at every pair of states. -/
theorem hiddenModels_observationally_equivalent
    (x y : Unit × Bool) (w : List Unit) :
    MooreModel.residual hiddenIdModel x w = MooreModel.residual hiddenFlipModel y w := by
  have hx : MooreModel.residual hiddenIdModel x w = false := by
    rw [hiddenIdModel, residual_taggedModel]
    rfl
  have hy : MooreModel.residual hiddenFlipModel y w = false := by
    rw [hiddenFlipModel, residual_taggedModel]
    rfl
  rw [hx, hy]

/-- The two witness models have the same state cardinality but are not
isomorphic: an isomorphism preserves states fixed by every transition, while
the identity tag has fixed states and the flip tag has none. -/
theorem hiddenModels_not_isomorphic :
    ¬ Nonempty (MooreModel.Iso hiddenIdModel hiddenFlipModel) := by
  rintro ⟨iso⟩
  let x : Unit × Bool := ((), false)
  have hfix : hiddenIdModel.step x () = x := rfl
  have hstep := iso.step_iso x ()
  rw [hfix] at hstep
  have h2 := congrArg Prod.snd hstep
  simp [hiddenFlipModel, taggedModel, unitFalseModel] at h2

/-- **Non-identifiability witness theorem.**  There exist two finite models of
the same cardinality with literally identical local residuals at every state
that are nevertheless not isomorphic.  Observation alone cannot identify hidden
internal dynamics even when state counts agree. -/
theorem nonidentifiability_witness :
    ∃ (m₁ m₂ : MooreModel (Unit × Bool) Unit Bool),
      (∀ (x y : Unit × Bool) (w : List Unit),
        MooreModel.residual m₁ x w = MooreModel.residual m₂ y w) ∧
      ¬ Nonempty (MooreModel.Iso m₁ m₂) :=
  ⟨hiddenIdModel, hiddenFlipModel,
    hiddenModels_observationally_equivalent, hiddenModels_not_isomorphic⟩

end Observation

end Inaugural
end NecessarySpacetime
