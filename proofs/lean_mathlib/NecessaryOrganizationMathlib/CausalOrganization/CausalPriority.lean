import Mathlib
/-! # Representation-independent causal duration tau(F) -/
namespace NecessaryOrganizationMathlib
namespace CausalPriority
noncomputable section
universe u v
structure PriorityUniverse (α : Type u) where
  R : Type v
  instFintype : Fintype R
  instDecEq : DecidableEq R
  admissible : R → Prop
  behavior : R → Finset (List α)
  height : R → Nat
attribute [instance] PriorityUniverse.instFintype PriorityUniverse.instDecEq

variable {α : Type u} (U : PriorityUniverse α)

noncomputable def tau [DecidableEq (List α)] (F : Finset (List α)) : Nat := by
  classical
  let S : Finset Nat :=
    (Finset.univ.filter (fun r : U.R => U.admissible r ∧ U.behavior r = F)).image U.height
  exact if h : S.Nonempty then S.min' h else 0

def HasRealization [DecidableEq (List α)] (F : Finset (List α)) : Prop :=
  ∃ r : U.R, U.admissible r ∧ U.behavior r = F

theorem tau_le_of_witness [DecidableEq (List α)] {F : Finset (List α)}
    {r : U.R} (hadm : U.admissible r) (hbeh : U.behavior r = F) :
    tau U F ≤ U.height r := by
  classical
  unfold tau
  have hmem : U.height r ∈
      (Finset.univ.filter (fun x : U.R => U.admissible x ∧ U.behavior x = F)).image U.height := by
    exact Finset.mem_image.mpr ⟨r, Finset.mem_filter.mpr ⟨Finset.mem_univ r, hadm, hbeh⟩, rfl⟩
  have hne : ((Finset.univ.filter (fun x : U.R => U.admissible x ∧ U.behavior x = F)).image U.height).Nonempty := ⟨U.height r, hmem⟩
  simp only [dif_pos hne]
  exact Finset.min'_le _ _ hmem

theorem tau_composition_le_of_witness [DecidableEq (List α)] {C : Finset (List α)}
    {r s t : U.R} (hadmT : U.admissible t) (hbehT : U.behavior t = C)
    (hheight : U.height t ≤ U.height r + U.height s) :
    tau U C ≤ U.height r + U.height s := by
  have hle := tau_le_of_witness U hadmT hbehT
  omega

end
end CausalPriority
end NecessaryOrganizationMathlib
