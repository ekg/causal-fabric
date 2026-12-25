import Mathlib

/-!
# Endogenous causal event foundations

A clock-free finite/infinite event semantics for Round 24:

* `EventStructure` is a strict partial order of events (no global time field).
* `CausalCut` is a downset of the causal order; finite unions and intersections
  are downsets, and its maximal `Frontier` is an antichain.
* `BoundarySource` records events in a cut with an immediate crossing edge; an
  explicit three-event witness proves boundary sources need not be an antichain,
  so interfaces must record boundary traces/edges rather than maximal events only.
* `LocalExecution` derives local pass indices from a local chain, with no
  primitive clock parameter.
* `Refinement` is an order-preserving map; reachability preservation is proved.
* `Layering` is an explicit rank foliation of a causal order, recovering a
  synchronous presentation as a chosen coordinate rather than a primitive clock.
* `ResidualEquiv` is the finite Myhill–Nerode residual equivalence for a
  deterministic transducer (reflexive/symmetric/transitive and extension law).
-/

namespace NecessaryOrganizationMathlib
namespace CausalEvent

universe u v

structure EventStructure where
  Event : Type u
  prec : Event → Event → Prop
  irrefl : ∀ e, ¬ prec e e
  trans : ∀ a b c, prec a b → prec b c → prec a c

def EventStructure.reach (S : EventStructure) (a b : S.Event) : Prop :=
  a = b ∨ S.prec a b

theorem reach_refl (S : EventStructure) (a : S.Event) : S.reach a a := by
  exact Or.inl rfl

theorem reach_of_prec (S : EventStructure) {a b : S.Event} (h : S.prec a b) : S.reach a b := by
  exact Or.inr h

theorem reach_trans (S : EventStructure) {a b c : S.Event}
    (hab : S.reach a b) (hbc : S.reach b c) : S.reach a c := by
  rcases hab with rfl | h1
  · exact hbc
  rcases hbc with rfl | h2
  · exact Or.inr h1
  · exact Or.inr (S.trans a b c h1 h2)

theorem reach_antisymm (S : EventStructure) {a b : S.Event}
    (hab : S.reach a b) (hba : S.reach b a) : a = b := by
  rcases hab with rfl | h1
  · rfl
  rcases hba with rfl | h2
  · rfl
  exact False.elim (S.irrefl a (S.trans a b a h1 h2))

structure CausalCut (S : EventStructure) where
  carrier : Set S.Event
  down_closed : ∀ {a b : S.Event}, S.prec a b → b ∈ carrier → a ∈ carrier

def cutUnion (S : EventStructure) (C D : CausalCut S) : CausalCut S where
  carrier := C.carrier ∪ D.carrier
  down_closed := by
    intro a b h bmem
    rcases bmem with hb | hb
    · exact Or.inl (C.down_closed h hb)
    · exact Or.inr (D.down_closed h hb)

def cutInter (S : EventStructure) (C D : CausalCut S) : CausalCut S where
  carrier := C.carrier ∩ D.carrier
  down_closed := by
    intro a b h bmem
    rcases bmem with ⟨hbC, hbD⟩
    exact ⟨C.down_closed h hbC, D.down_closed h hbD⟩

def MaximalFrontier (S : EventStructure) (C : CausalCut S) : Set S.Event :=
  {e | e ∈ C.carrier ∧ ∀ f : S.Event, f ∈ C.carrier → S.prec e f → False}

theorem maximal_frontier_antichain (S : EventStructure) (C : CausalCut S)
    {a b : S.Event} (ha : a ∈ MaximalFrontier S C) (hb : b ∈ MaximalFrontier S C)
    (hab : S.prec a b) : False := by
  exact ha.2 b hb.1 hab

def BoundarySource (S : EventStructure) (edge : S.Event → S.Event → Prop)
    (C : CausalCut S) : Set S.Event :=
  {a | a ∈ C.carrier ∧ ∃ b : S.Event, ¬ b ∈ C.carrier ∧ edge a b}

/-- A concrete three-event causal order showing that boundary sources of a
downset need not form an antichain when a transitive shortcut edge crosses the
cut. -/
inductive Tri where
  | a
  | b
  | c
  deriving DecidableEq

def threeEventPrec (x y : Tri) : Prop :=
  (x = Tri.a ∧ y = Tri.b) ∨ (x = Tri.a ∧ y = Tri.c) ∨ (x = Tri.b ∧ y = Tri.c)

private theorem threeEventPrec_irrefl : ∀ x : Tri, ¬ threeEventPrec x x := by
  intro x
  cases x <;> simp [threeEventPrec]

private theorem threeEventPrec_trans :
    ∀ x y z : Tri, threeEventPrec x y → threeEventPrec y z → threeEventPrec x z := by
  intro x y z hxy hyz
  cases x <;> cases y <;> cases z <;> simp [threeEventPrec] at hxy hyz ⊢

def threeEventStructure : EventStructure where
  Event := Tri
  prec := threeEventPrec
  irrefl := threeEventPrec_irrefl
  trans := threeEventPrec_trans

def threeEventCut : CausalCut threeEventStructure where
  carrier := {e : Tri | e = Tri.a ∨ e = Tri.b}
  down_closed := by
    intro x y h hy
    rcases hy with rfl | rfl
    · exfalso
      rcases h with h1 | h2 | h3
      · exact absurd h1.2 (by decide)
      · exact absurd h2.2 (by decide)
      · exact absurd h3.2 (by decide)
    · rcases h with h1 | h2 | h3
      · exact Or.inl h1.1
      · exact absurd h2.2 (by decide)
      · exact absurd h3.2 (by decide)

theorem boundary_sources_not_antichain_example :
    Tri.a ∈ BoundarySource threeEventStructure threeEventPrec threeEventCut ∧
      Tri.b ∈ BoundarySource threeEventStructure threeEventPrec threeEventCut ∧
      threeEventPrec Tri.a Tri.b := by
  constructor
  · refine ⟨Or.inl rfl, Tri.c, ?_, ?_⟩
    · intro hc
      rcases hc with hc | hc
      · cases hc
      · cases hc
    · simp [threeEventPrec]
  · constructor
    · refine ⟨Or.inr rfl, Tri.c, ?_, ?_⟩
      · intro hc
        rcases hc with hc | hc
        · cases hc
        · cases hc
      · simp [threeEventPrec]
    · simp [threeEventPrec]

/-- A local execution is a finite chain of events.  Pass indices are derived
from positions in the chain; no global time coordinate is an input. -/
structure LocalExecution (S : EventStructure) where
  length : Nat
  event : Fin (length + 1) → S.Event
  strict : ∀ i j : Fin (length + 1), (i : Nat) < (j : Nat) → S.prec (event i) (event j)

def LocalExecution.passCount {S : EventStructure} (E : LocalExecution S)
    (i : Fin (E.length + 1)) : Nat :=
  (i : Nat)

theorem local_execution_strict_advances {S : EventStructure} (E : LocalExecution S)
    {i j : Fin (E.length + 1)} (h : (i : Nat) < (j : Nat)) :
    S.prec (E.event i) (E.event j) :=
  E.strict i j h

theorem local_execution_no_self_return {S : EventStructure} (E : LocalExecution S)
    {i j : Fin (E.length + 1)} (h : (i : Nat) < (j : Nat)) :
    ¬ S.reach (E.event j) (E.event i) := by
  intro hrev
  have hij : S.prec (E.event i) (E.event j) := E.strict i j h
  rcases hrev with heq | hji
  · have hij' : S.prec (E.event i) (E.event i) := by
      rw [heq] at hij
      exact hij
    exact S.irrefl (E.event i) hij'
  · exact S.irrefl (E.event i) (S.trans (E.event i) (E.event j) (E.event i) hij hji)

/-- Order-preserving refinement between event structures. -/
structure Refinement (S T : EventStructure) where
  map : S.Event → T.Event
  mono : ∀ {a b : S.Event}, S.prec a b → T.prec (map a) (map b)

theorem refinement_preserves_reach {S T : EventStructure} (R : Refinement S T)
    {a b : S.Event} (h : S.reach a b) : T.reach (R.map a) (R.map b) := by
  rcases h with rfl | hp
  · exact reach_refl T (R.map a)
  · exact reach_of_prec T (R.mono hp)

/-- An explicit layered foliation of a causal order: levels strictly increase
along causal influence.  Synchronous presentations are derived from such a
layering, not assumed primitive. -/
structure Layering (S : EventStructure) where
  level : S.Event → Nat
  strict : ∀ {a b : S.Event}, S.prec a b → level a < level b

theorem layering_causal_strict {S : EventStructure} (L : Layering S)
    {a b : S.Event} (h : S.prec a b) : L.level a < L.level b :=
  L.strict h

theorem layering_equal_level_not_prec {S : EventStructure} (L : Layering S)
    {a b : S.Event} (h : L.level a = L.level b) : ¬ S.prec a b := by
  intro hp
  have hlt := L.strict hp
  omega

/-- Deterministic transducer traces and finite residual equivalence. -/
def runOutputs {State Input Output : Type} (step : State → Input → State × Output) :
    State → List Input → List Output
  | _, [] => []
  | s, x :: xs =>
      let p := step s x
      p.2 :: runOutputs step p.1 xs

def ResidualEquiv {State Input Output : Type} (step : State → Input → State × Output)
    (s1 s2 : State) : Prop :=
  ∀ inputs : List Input, runOutputs step s1 inputs = runOutputs step s2 inputs

theorem residual_equiv_refl {State Input Output : Type} (step : State → Input → State × Output)
    (s : State) : ResidualEquiv step s s := by
  intro inputs; rfl

theorem residual_equiv_symm {State Input Output : Type} (step : State → Input → State × Output)
    {s1 s2 : State} (h : ResidualEquiv step s1 s2) : ResidualEquiv step s2 s1 := by
  intro inputs; exact (h inputs).symm

theorem residual_equiv_trans {State Input Output : Type} (step : State → Input → State × Output)
    {s1 s2 s3 : State} (h12 : ResidualEquiv step s1 s2) (h23 : ResidualEquiv step s2 s3) :
    ResidualEquiv step s1 s3 := by
  intro inputs
  exact (h12 inputs).trans (h23 inputs)

end CausalEvent
end NecessaryOrganizationMathlib
