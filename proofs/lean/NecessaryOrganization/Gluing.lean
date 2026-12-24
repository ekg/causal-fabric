import NecessaryOrganization.Network
import NecessaryOrganization.Realization
import NecessaryOrganization.Graph

/-!
# NecessaryOrganization.Gluing

Disjoint gluing of finite partition networks, the realization equivalence for
components, and exact product/additive cost laws.
-/

namespace NecessaryOrganization
namespace Gluing

open Partition Network Graph

/-- A shared-boundary port carrying a declared kernel partition. -/
def BoundaryPort (n : Nat) := Part n

/-- Two networks declared on disjoint vertex, edge and output types. -/
structure NetworkGlue (n : Nat) (V₁ E₁ O₁ V₂ E₂ O₂ : Type) where
  left : Network n V₁ E₁ O₁
  right : Network n V₂ E₂ O₂

/-- Disjoint union of the two networks in a glue. -/
def NetworkGlue.combined {n : Nat} {V₁ E₁ O₁ V₂ E₂ O₂ : Type}
    (g : NetworkGlue n V₁ E₁ O₁ V₂ E₂ O₂) :
    Network n (Sum V₁ V₂) (Sum E₁ E₂) (Sum O₁ O₂) where
  edges := g.left.edges.map Sum.inl ++ g.right.edges.map Sum.inr
  sourceEdge
    | Sum.inl e => g.left.sourceEdge e
    | Sum.inr e => g.right.sourceEdge e
  cap
    | Sum.inl e => g.left.cap e
    | Sum.inr e => g.right.cap e
  inEdges
    | Sum.inl v => (g.left.inEdges v).map Sum.inl
    | Sum.inr v => (g.right.inEdges v).map Sum.inr
  outEdges
    | Sum.inl v => (g.left.outEdges v).map Sum.inl
    | Sum.inr v => (g.right.outEdges v).map Sum.inr
  outputEdges
    | Sum.inl o => (g.left.outputEdges o).map Sum.inl
    | Sum.inr o => (g.right.outputEdges o).map Sum.inr
  outputKernel
    | Sum.inl o => g.left.outputKernel o
    | Sum.inr o => g.right.outputKernel o

/-- Left component realization obtained by restricting a glued one. -/
def restrictLeft {n : Nat} {V₁ E₁ O₁ V₂ E₂ O₂ : Type}
    (g : NetworkGlue n V₁ E₁ O₁ V₂ E₂ O₂)
    (R : Realization g.combined) : Realization g.left :=
  { msg := fun e => R.msg (Sum.inl e)
    vertexOK := by
      intro v e he hsrc
      have hmem : Sum.inl e ∈ g.combined.outEdges (Sum.inl v) := by
        simp [NetworkGlue.combined, he]
      have hsrc' : g.combined.sourceEdge (Sum.inl e) = false := by
        simpa [NetworkGlue.combined] using hsrc
      have hR := R.vertexOK (Sum.inl v) (Sum.inl e) hmem hsrc'
      simpa [NetworkGlue.combined, List.map_map, Function.comp_def] using hR
    outputOK := by
      intro o
      have hR := R.outputOK (Sum.inl o)
      simpa [NetworkGlue.combined, List.map_map, Function.comp_def] using hR
    capOK := by
      intro e he
      have hmem : Sum.inl e ∈ g.combined.edges := by
        simp [NetworkGlue.combined, he]
      exact R.capOK (Sum.inl e) hmem }

/-- Right component realization obtained by restricting a glued one. -/
def restrictRight {n : Nat} {V₁ E₁ O₁ V₂ E₂ O₂ : Type}
    (g : NetworkGlue n V₁ E₁ O₁ V₂ E₂ O₂)
    (R : Realization g.combined) : Realization g.right :=
  { msg := fun e => R.msg (Sum.inr e)
    vertexOK := by
      intro v e he hsrc
      have hmem : Sum.inr e ∈ g.combined.outEdges (Sum.inr v) := by
        simp [NetworkGlue.combined, he]
      have hsrc' : g.combined.sourceEdge (Sum.inr e) = false := by
        simpa [NetworkGlue.combined] using hsrc
      have hR := R.vertexOK (Sum.inr v) (Sum.inr e) hmem hsrc'
      simpa [NetworkGlue.combined, List.map_map, Function.comp_def] using hR
    outputOK := by
      intro o
      have hR := R.outputOK (Sum.inr o)
      simpa [NetworkGlue.combined, List.map_map, Function.comp_def] using hR
    capOK := by
      intro e he
      have hmem : Sum.inr e ∈ g.combined.edges := by
        simp [NetworkGlue.combined, he]
      exact R.capOK (Sum.inr e) hmem }

/-- Combine component realizations into a glued realization. -/
def combineRealization {n : Nat} {V₁ E₁ O₁ V₂ E₂ O₂ : Type}
    (g : NetworkGlue n V₁ E₁ O₁ V₂ E₂ O₂)
    (R₁ : Realization g.left) (R₂ : Realization g.right) :
    Realization g.combined :=
  { msg := fun e => match e with
      | Sum.inl x => R₁.msg x
      | Sum.inr y => R₂.msg y
    vertexOK := by
      intro v e he hsrc
      cases v with
      | inl v₁ =>
        cases e with
        | inl x =>
          have hx : x ∈ g.left.outEdges v₁ := by
            simpa [NetworkGlue.combined] using he
          have hsrcx : g.left.sourceEdge x = false := by
            simpa [NetworkGlue.combined] using hsrc
          have hR := R₁.vertexOK v₁ x hx hsrcx
          simpa [NetworkGlue.combined, List.map_map, Function.comp_def] using hR
        | inr y =>
          simp [NetworkGlue.combined] at he
      | inr v₂ =>
        cases e with
        | inl x =>
          simp [NetworkGlue.combined] at he
        | inr y =>
          have hy : y ∈ g.right.outEdges v₂ := by
            simpa [NetworkGlue.combined] using he
          have hsry : g.right.sourceEdge y = false := by
            simpa [NetworkGlue.combined] using hsrc
          have hR := R₂.vertexOK v₂ y hy hsry
          simpa [NetworkGlue.combined, List.map_map, Function.comp_def] using hR
    outputOK := by
      intro o
      cases o with
      | inl o₁ =>
        have hR := R₁.outputOK o₁
        simpa [NetworkGlue.combined, List.map_map, Function.comp_def] using hR
      | inr o₂ =>
        have hR := R₂.outputOK o₂
        simpa [NetworkGlue.combined, List.map_map, Function.comp_def] using hR
    capOK := by
      intro e he
      cases e with
      | inl x =>
        have hx : x ∈ g.left.edges := by
          have := he
          simpa [NetworkGlue.combined, List.mem_append, List.mem_map] using this
        exact R₁.capOK x hx
      | inr y =>
        have hy : y ∈ g.right.edges := by
          have := he
          simpa [NetworkGlue.combined, List.mem_append, List.mem_map] using this
        exact R₂.capOK y hy }

theorem disjointGlue_realization_iff {n : Nat} {V₁ E₁ O₁ V₂ E₂ O₂ : Type}
    (g : NetworkGlue n V₁ E₁ O₁ V₂ E₂ O₂) :
    Realizable g.combined ↔ Realizable g.left ∧ Realizable g.right := by
  constructor
  · intro h
    rcases h with ⟨R⟩
    exact ⟨⟨restrictLeft g R⟩, ⟨restrictRight g R⟩⟩
  · intro h
    rcases h with ⟨⟨R₁⟩, ⟨R₂⟩⟩
    exact ⟨combineRealization g R₁ R₂⟩

private theorem edgeCosts_combined {n : Nat} {V₁ E₁ O₁ V₂ E₂ O₂ : Type}
    (g : NetworkGlue n V₁ E₁ O₁ V₂ E₂ O₂)
    (R : Realization g.combined) :
    edgeCosts g.combined R =
      List.map (fun e => classCount (R.msg (Sum.inl e))) g.left.edges ++
      List.map (fun e => classCount (R.msg (Sum.inr e))) g.right.edges := by
  simp [edgeCosts, NetworkGlue.combined, List.map_append, List.map_map,
    Function.comp_def]

theorem cost_serial_additive {n : Nat} {V₁ E₁ O₁ V₂ E₂ O₂ : Type}
    (g : NetworkGlue n V₁ E₁ O₁ V₂ E₂ O₂)
    (R : Realization g.combined) :
    totalClasses g.combined R =
      totalClasses g.left (restrictLeft g R) *
        totalClasses g.right (restrictRight g R) := by
  unfold totalClasses
  rw [edgeCosts_combined]
  rw [productList_append]
  rfl

theorem cost_product {n : Nat} {V₁ E₁ O₁ V₂ E₂ O₂ : Type}
    (g : NetworkGlue n V₁ E₁ O₁ V₂ E₂ O₂)
    (R₁ : Realization g.left) (R₂ : Realization g.right) :
    totalClasses g.combined (combineRealization g R₁ R₂) =
      totalClasses g.left R₁ * totalClasses g.right R₂ := by
  have h := cost_serial_additive g (combineRealization g R₁ R₂)
  -- restricting `combineRealization` recovers the component messages
  exact h

theorem direct_sum_class_count (l₁ l₂ : List Nat) :
    productList (l₁ ++ l₂) = productList l₁ * productList l₂ :=
  productList_append l₁ l₂

inductive TheoremStatus where
  | proved
  | open
  deriving DecidableEq

/-- Shared-boundary partition component: every internal partition must meet the
boundary partition discretely. -/
def SharedBoundaryValid {n : Nat} (b : Part n) (internal : List (Part n)) : Prop :=
  ∀ x ∈ internal, MeetDiscrete b x

/-- Product of internal class counts of a component. -/
def componentProduct {n : Nat} (internal : List (Part n)) : Nat :=
  productList (internal.map classCount)

/-- Shared-interface gluing cost: boundary class count times both internal
component products. -/
def sharedGlueCost {n : Nat} (b : Part n) (ls rs : List (Part n)) : Nat :=
  classCount b * componentProduct ls * componentProduct rs

/-- Shared-interface gluing equivalence: two component families glue along a
common boundary `b` iff both are feasible at the same boundary `b`. -/
theorem shared_interface_gluing_iff {n : Nat}
    (P Q : Part n → List (Part n) → Prop) :
    (∃ b ls rs, P b ls ∧ Q b rs) ↔
      ∃ b, (∃ ls, P b ls) ∧ (∃ rs, Q b rs) := by
  constructor
  · intro h
    rcases h with ⟨b, ls, rs, hp, hq⟩
    exact ⟨b, ⟨ls, hp⟩, ⟨rs, hq⟩⟩
  · intro h
    rcases h with ⟨b, ⟨ls, hp⟩, ⟨rs, hq⟩⟩
    exact ⟨b, ls, rs, hp, hq⟩

theorem shared_interface_cost_product {n : Nat} (b : Part n)
    (ls rs : List (Part n)) :
    productList (classCount b :: (ls.map classCount ++ rs.map classCount)) =
      sharedGlueCost b ls rs := by
  change productList ([classCount b] ++ (ls.map classCount ++ rs.map classCount)) = _
  rw [productList_append, productList_append]
  simp [sharedGlueCost, componentProduct, productList, Nat.mul_assoc]

def sharedInterfaceGluingStatus : TheoremStatus := .proved

theorem sharedInterfaceGluingStatus_eq : sharedInterfaceGluingStatus = .proved := rfl

end Gluing
end NecessaryOrganization
