import Mathlib

/-!
# Wave-9 cores: finite semantic resources and repairable feasible supports

Following DIRECTION.md, composition and intervention feasibility are distinct
operational specializations. Finite resource sets, substitution, and parallel
composition are explicit in `Semantics`. `Feasible` studies single deletions
and supplied feasible families, without assuming a causal order. The examples
do not assert sustained generativity, physical geometry, or a recovery process.
-/

namespace CausalFabric.Wave10Formal

namespace Semantics

variable {B : Type*} [DecidableEq B]

/-- W9-A I1--I4 restricted to finite resource sets. Structure fields are
model hypotheses, not extra logical axioms. -/
structure System (B : Type*) [DecidableEq B] where
  impl : Finset B → B → Prop
  mono : ∀ {P Q b}, P ⊆ Q → impl P b → impl Q b
  identity : ∀ b, impl {b} b
  subst : ∀ {P Q b}, (∀ a ∈ Q, impl P a) → impl Q b → impl P b
  pair : B → B → B
  pair_intro : ∀ a b, impl {a, b} (pair a b)
  pair_left : ∀ a b, impl {pair a b} a
  pair_right : ∀ a b, impl {pair a b} b

namespace System

variable (S : System B)

def Dominates (a b : B) : Prop := S.impl {a} b
def Equivalent (a b : B) : Prop := S.Dominates a b ∧ S.Dominates b a
def Incomparable (a b : B) : Prop := ¬ S.Dominates a b ∧ ¬ S.Dominates b a

def JointSep (a b c : B) : Prop :=
  S.Incomparable a b ∧ S.impl {a, b} c ∧
    ¬ S.Dominates a c ∧ ¬ S.Dominates b c

def JointDom (a b c : B) : Prop :=
  S.JointSep a b c ∧ S.Dominates c a ∧ S.Dominates c b

theorem of_mem {P : Finset B} {b : B} (h : b ∈ P) : S.impl P b :=
  S.mono (Finset.singleton_subset_iff.mpr h) (S.identity b)

theorem dominates_trans {a b c : B}
    (hab : S.Dominates a b) (hbc : S.Dominates b c) : S.Dominates a c := by
  apply S.subst (Q := {b}) _ hbc
  intro x hx
  have he : x = b := Finset.mem_singleton.mp hx
  subst x
  exact hab

/-- W9-A Lemma 3.1, with no incomparability premise needed for collapse. -/
theorem join_collapse {a b c : B} (h : S.impl {a, b} c)
    (ha : S.Dominates c a) (hb : S.Dominates c b) :
    S.Equivalent c (S.pair a b) := by
  constructor
  · apply S.subst (Q := {a, b}) _ (S.pair_intro a b)
    intro x hx
    simp only [Finset.mem_insert, Finset.mem_singleton] at hx
    rcases hx with rfl | rfl
    · exact ha
    · exact hb
  · apply S.subst (Q := {a, b}) _ h
    intro x hx
    simp only [Finset.mem_insert, Finset.mem_singleton] at hx
    rcases hx with rfl | rfl
    · exact S.pair_left _ _
    · exact S.pair_right _ _

theorem jointDom_collapses {a b c : B} (h : S.JointDom a b c) :
    S.Equivalent c (S.pair a b) :=
  S.join_collapse h.1.2.1 h.2.1 h.2.2

/-- Every nonempty finite resource set has an implementable parallel ceiling.
No finiteness of the behavior universe or of the semantic closure is assumed. -/
theorem finite_ceiling (P : Finset B) (hne : P.Nonempty) :
    ∃ t, S.impl P t ∧ ∀ b, S.impl P b → S.Dominates t b := by
  suffices h : ∃ t, S.impl P t ∧ ∀ a ∈ P, S.Dominates t a by
    obtain ⟨t, ht, hp⟩ := h
    exact ⟨t, ht, fun _ hb => S.subst hp hb⟩
  induction P using Finset.induction_on with
  | empty => simp at hne
  | @insert a P ha ih =>
    by_cases hempty : P = ∅
    · subst P
      refine ⟨a, ?_, ?_⟩
      · simpa using S.identity a
      · intro b hb
        have : b = a := by simpa using hb
        subst b
        exact S.identity a
    · obtain ⟨t, ht, hp⟩ := ih (Finset.ne_empty_iff_nonempty.mp hempty)
      refine ⟨S.pair a t, ?_, ?_⟩
      · apply S.subst (Q := {a, t}) _ (S.pair_intro a t)
        intro b hb
        simp only [Finset.mem_insert, Finset.mem_singleton] at hb
        rcases hb with rfl | rfl
        · exact S.of_mem (Finset.mem_insert_self _ _)
        · exact S.mono (Finset.subset_insert a P) ht
      · intro b hb
        rcases Finset.mem_insert.mp hb with rfl | hb
        · exact S.pair_left _ _
        · exact S.dominates_trans (S.pair_right a t) (hp b hb)

def prior (P : Finset B) (b : ℕ → B) (n : ℕ) : Finset B :=
  P ∪ (Finset.range n).image b

/-- W9-A Theorem 3.3's induction, including the indispensable base condition.
The natural index orders the construction proof; it is not a global clock. -/
theorem staged_closed (P : Finset B) (b : ℕ → B)
    (hzero : S.impl P (b 0))
    (hstep : ∀ n, S.impl (prior P b (n + 1)) (b (n + 1))) :
    ∀ n, S.impl P (b n) := by
  intro n
  induction n using Nat.strong_induction_on with
  | ind n ih =>
    cases n with
    | zero => exact hzero
    | succ n =>
      apply S.subst (Q := prior P b (n + 1)) _ (hstep n)
      intro a ha
      rcases Finset.mem_union.mp ha with ha | ha
      · exact S.of_mem ha
      · obtain ⟨i, hi, rfl⟩ := Finset.mem_image.mp ha
        exact ih i (Finset.mem_range.mp hi)

theorem staged_ceiling (P : Finset B) (hne : P.Nonempty) (b : ℕ → B)
    (hzero : S.impl P (b 0))
    (hstep : ∀ n, S.impl (prior P b (n + 1)) (b (n + 1))) :
    ∃ t, S.impl P t ∧ ∀ n, S.Dominates t (b n) := by
  obtain ⟨t, ht, hb⟩ := S.finite_ceiling P hne
  exact ⟨t, ht, fun n => hb _ (S.staged_closed P b hzero hstep n)⟩

/-- An escape contradicts at least one declared construction hypothesis;
it is not evidence for an external primitive under those same hypotheses. -/
theorem escape_requires_failed_hypothesis (P : Finset B) (b : ℕ → B)
    (hexit : ∃ n, ¬ S.impl P (b n)) :
    ¬ (S.impl P (b 0) ∧
      ∀ n, S.impl (prior P b (n + 1)) (b (n + 1))) := by
  rintro ⟨hz, hs⟩
  obtain ⟨n, hn⟩ := hexit
  exact hn (S.staged_closed P b hz hs n)

end System

/-- An exact finite capability model: a resource supplies its atom set,
and protocols can combine supplied capabilities. This is not a Boolean clone. -/
def capabilities (A : Type*) [DecidableEq A] : System (Finset A) where
  impl P b := b ⊆ P.biUnion id
  mono := by
    intro P Q b hPQ hb x hx
    obtain ⟨a, ha, hxa⟩ := Finset.mem_biUnion.mp (hb hx)
    exact Finset.mem_biUnion.mpr ⟨a, hPQ ha, hxa⟩
  identity := by intro b; simp
  subst := by
    intro P Q b hall hb x hx
    obtain ⟨a, ha, hxa⟩ := Finset.mem_biUnion.mp (hb hx)
    exact hall a ha hxa
  pair := (· ∪ ·)
  pair_intro := by intro a b; simp
  pair_left := by intro a b; simp
  pair_right := by intro a b; simp

theorem capabilities_dominates {A : Type*} [DecidableEq A] (a b : Finset A) :
    (capabilities A).Dominates a b ↔ b ⊆ a := by
  simp [System.Dominates, capabilities]

theorem jointDom_nonvacuous :
    (capabilities Bool).JointDom {false} {true} {false, true} := by
  unfold System.JointDom System.JointSep System.Incomparable System.Dominates
  simp only [capabilities]
  decide

/-- Joint requirement need not dominate either component. -/
theorem jointSep_not_jointDom :
    (capabilities (Fin 4)).JointSep {0, 1} {2, 3} {0, 2} ∧
    ¬ (capabilities (Fin 4)).JointDom {0, 1} {2, 3} {0, 2} := by
  unfold System.JointDom System.JointSep System.Incomparable System.Dominates
  simp only [capabilities]
  decide

def examplePrimitives : Finset (Finset Bool) := {{false}, {true}}

def exampleStage (n : ℕ) : Finset Bool :=
  if n = 0 then {false} else {false, true}

theorem exampleStage_from_primitives (n : ℕ) :
    (capabilities Bool).impl examplePrimitives (exampleStage n) := by
  by_cases hn : n = 0
  · simp [capabilities, examplePrimitives, exampleStage, hn]
  · simp [capabilities, examplePrimitives, exampleStage, hn]

/-- An inhabited initial set, genuine initial expansion, all stage premises,
and the resulting uniform ceiling on one finite capability model. -/
theorem staged_nonvacuous :
    examplePrimitives.Nonempty ∧
    exampleStage 0 ≠ exampleStage 1 ∧
    (capabilities Bool).impl examplePrimitives (exampleStage 0) ∧
    (∀ n, (capabilities Bool).impl
      (System.prior examplePrimitives exampleStage (n + 1)) (exampleStage (n + 1))) ∧
    (∃ t, (capabilities Bool).impl examplePrimitives t ∧
      ∀ n, (capabilities Bool).Dominates t (exampleStage n)) := by
  have hs : ∀ n, (capabilities Bool).impl
      (System.prior examplePrimitives exampleStage (n + 1)) (exampleStage (n + 1)) :=
    fun n => (capabilities Bool).mono Finset.subset_union_left
      (exampleStage_from_primitives (n + 1))
  exact ⟨by decide, by decide, exampleStage_from_primitives 0, hs,
    (capabilities Bool).staged_ceiling examplePrimitives (by decide) exampleStage
      (exampleStage_from_primitives 0) hs⟩

/-- Dropping the base condition allows a constant external behavior even
though every successor is implementable from its predecessors. -/
theorem missing_base_counterexample :
    let S := capabilities Bool
    let P : Finset (Finset Bool) := {{false}}
    let b : ℕ → Finset Bool := fun _ => {true}
    (∀ n, S.impl (System.prior P b (n + 1)) (b (n + 1))) ∧
      ¬ S.impl P (b 0) := by
  dsimp
  constructor
  · intro n
    apply System.of_mem
    apply Finset.mem_union_right
    exact Finset.mem_image.mpr ⟨0, Finset.mem_range.mpr (Nat.zero_lt_succ n), rfl⟩
  · simp [capabilities]

end Semantics

namespace Feasible

variable {X : Type*} [DecidableEq X]

def Antimatroid (F : Finset (Finset X)) : Prop :=
  ∅ ∈ F ∧
  (∀ S ∈ F, ∀ T ∈ F, S ∪ T ∈ F) ∧
  ∀ S ∈ F, S ≠ ∅ → ∃ x ∈ S, S.erase x ∈ F

def IntersectionClosed (F : Finset (Finset X)) : Prop :=
  ∀ S ∈ F, ∀ T ∈ F, S ∩ T ∈ F

/-- W9-J deletion feasibility, not an algorithm for reconstructing the loss. -/
def DeletionRobust (F : Finset (Finset X)) (S : Finset X) : Prop :=
  S ∈ F ∧ ∀ x ∈ S, S.erase x ∈ F

def Forces (F : Finset (Finset X)) (x y : X) : Prop :=
  ∀ S ∈ F, y ∈ S → x ∈ S

def Down (R : X → X → Prop) (S : Finset X) : Prop :=
  ∀ x y, R x y → y ∈ S → x ∈ S

def Represents (R : X → X → Prop) (F : Finset (Finset X)) : Prop :=
  ∀ S, S ∈ F ↔ Down R S

theorem down_inter (R : X → X → Prop) {S T : Finset X}
    (hS : Down R S) (hT : Down R T) : Down R (S ∩ T) := by
  intro x y hxy hy
  exact Finset.mem_inter.mpr
    ⟨hS x y hxy (Finset.mem_inter.mp hy).1,
     hT x y hxy (Finset.mem_inter.mp hy).2⟩

/-- Even an arbitrary binary relation has intersection-closed downsets. -/
theorem represented_intersectionClosed {R : X → X → Prop}
    {F : Finset (Finset X)} (h : Represents R F) : IntersectionClosed F := by
  intro S hS T hT
  exact (h _).mpr (down_inter R ((h _).mp hS) ((h _).mp hT))

/-- The obstruction behind W9-J Theorem 3, stated for any relation:
every lower prerequisite of an element of a robust downset is that element. -/
theorem robust_down_no_strict_prerequisite {R : X → X → Prop}
    {F : Finset (Finset X)} (hrep : Represents R F)
    {S : Finset X} (hS : DeletionRobust F S)
    {x y : X} (hy : y ∈ S) (hxy : R x y) : x = y := by
  have hx : x ∈ S := (hrep S).mp hS.1 x y hxy hy
  by_contra hne
  have hyd : y ∈ S.erase x := Finset.mem_erase.mpr ⟨Ne.symm hne, hy⟩
  have hxd : x ∈ S.erase x := (hrep _).mp (hS.2 x hx) x y hxy hyd
  exact (Finset.mem_erase.mp hxd).1 rfl

theorem robust_down_primitive {R : X → X → Prop}
    {F : Finset (Finset X)} (hrep : Represents R F)
    {S : Finset X} (hS : DeletionRobust F S) {y : X} (hy : y ∈ S) :
    {y} ∈ F := by
  apply (hrep _).mpr
  intro x z hxz hz
  have : z = y := Finset.mem_singleton.mp hz
  subst z
  exact Finset.mem_singleton.mpr (robust_down_no_strict_prerequisite hrep hS hy hxz)

/-- A robust feasible set containing a nonprimitive element refutes every
binary-relation downset representation, in particular every poset one. -/
theorem robust_dependency_no_representation {F : Finset (Finset X)}
    {S : Finset X} (hS : DeletionRobust F S) {y : X}
    (hy : y ∈ S) (hdep : {y} ∉ F) :
    ¬ ∃ R : X → X → Prop, Represents R F := by
  rintro ⟨R, hR⟩
  exact hdep (robust_down_primitive hR hS hy)

def w3 : Finset (Finset (Fin 3)) :=
  {∅, {0}, {1}, {0, 1}, {0, 2}, {1, 2}, {0, 1, 2}}

theorem w3_antimatroid : Antimatroid w3 := by
  unfold Antimatroid
  decide

theorem w3_full : (Finset.univ : Finset (Fin 3)) ∈ w3 := by decide

theorem w3_robust : DeletionRobust w3 Finset.univ := by
  unfold DeletionRobust
  decide

theorem w3_nonprimitive : ({2} : Finset (Fin 3)) ∉ w3 := by decide

theorem w3_disjunctive (S : Finset (Fin 3)) :
    S ∈ w3 ↔ (2 ∈ S → 0 ∈ S ∨ 1 ∈ S) := by
  revert S
  decide

theorem w3_forcing_identity (x y : Fin 3) : Forces w3 x y ↔ x = y := by
  revert x y
  unfold Forces
  decide

theorem w3_not_intersectionClosed : ¬ IntersectionClosed w3 := by
  unfold IntersectionClosed
  decide

theorem w3_no_representation :
    ¬ ∃ R : Fin 3 → Fin 3 → Prop, Represents R w3 :=
  robust_dependency_no_representation w3_robust (Finset.mem_univ 2) w3_nonprimitive

def w4 : Finset (Finset (Fin 4)) :=
  {∅, {0}, {0, 1}, {0, 2}, {0, 1, 2},
   {0, 1, 3}, {0, 2, 3}, {0, 1, 2, 3}}

theorem w4_antimatroid : Antimatroid w4 := by
  unfold Antimatroid
  decide

theorem w4_full : (Finset.univ : Finset (Fin 4)) ∈ w4 := by decide

theorem w4_not_intersectionClosed : ¬ IntersectionClosed w4 := by
  unfold IntersectionClosed
  decide

theorem w4_no_representation :
    ¬ ∃ R : Fin 4 → Fin 4 → Prop, Represents R w4 := by
  rintro ⟨R, hR⟩
  exact w4_not_intersectionClosed (represented_intersectionClosed hR)

theorem w4_robust_iff (S : Finset (Fin 4)) :
    DeletionRobust w4 S ↔ S = ∅ ∨ S = {0} := by
  revert S
  unfold DeletionRobust
  decide

theorem w4_robust_all_primitive (S : Finset (Fin 4))
    (hS : DeletionRobust w4 S) : ∀ x ∈ S, {x} ∈ w4 := by
  revert S
  unfold DeletionRobust
  decide

/-- Non-poset feasibility is necessary for the robust dependency above,
but is insufficient: W4 is full and non-poset, with no robust dependency. -/
theorem repair_boundary_witness :
    Antimatroid w3 ∧ DeletionRobust w3 Finset.univ ∧
    ({2} : Finset (Fin 3)) ∉ w3 ∧
    Antimatroid w4 ∧
    (¬ ∃ R : Fin 4 → Fin 4 → Prop, Represents R w4) ∧
    (∀ S, DeletionRobust w4 S → ∀ x ∈ S, {x} ∈ w4) :=
  ⟨w3_antimatroid, w3_robust, w3_nonprimitive,
   w4_antimatroid, w4_no_representation, w4_robust_all_primitive⟩

end Feasible

end CausalFabric.Wave10Formal
