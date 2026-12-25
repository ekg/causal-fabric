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

/-- Minimum height of an admissible realization of `F`.  Returns the explicit
sentinel `0` when `HasRealization U F` is false; theorems characterizing tau
assume a realization exists. -/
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


theorem tau_eq_zero_of_not_hasRealization [DecidableEq (List α)] {F : Finset (List α)}
    (h : ¬ HasRealization U F) : tau U F = 0 := by
  classical
  unfold tau
  have hS : ¬ ((Finset.univ.filter (fun r : U.R => U.admissible r ∧ U.behavior r = F)).image U.height).Nonempty := by
    intro hne
    rcases hne with ⟨n, hn⟩
    rcases Finset.mem_image.mp hn with ⟨r, hr, _⟩
    exact h ⟨r, (Finset.mem_filter.mp hr).2.1, (Finset.mem_filter.mp hr).2.2⟩
  simp [hS]

theorem tau_witness [DecidableEq (List α)] {F : Finset (List α)}
    (h : HasRealization U F) :
    ∃ r : U.R, U.admissible r ∧ U.behavior r = F ∧ U.height r = tau U F := by
  classical
  unfold tau
  let S : Finset Nat :=
    (Finset.univ.filter (fun r : U.R => U.admissible r ∧ U.behavior r = F)).image U.height
  have hS : S.Nonempty := by
    rcases h with ⟨r, hadm, hbeh⟩
    exact ⟨U.height r, Finset.mem_image.mpr
      ⟨r, Finset.mem_filter.mpr ⟨Finset.mem_univ r, hadm, hbeh⟩, rfl⟩⟩
  have hne : ((Finset.univ.filter (fun x : U.R => U.admissible x ∧ U.behavior x = F)).image U.height).Nonempty := hS
  simp only [dif_pos hne]
  obtain ⟨r, hr_mem, hheight⟩ := Finset.mem_image.mp (Finset.min'_mem _ hne)
  exact ⟨r, (Finset.mem_filter.mp hr_mem).2.1, (Finset.mem_filter.mp hr_mem).2.2, hheight⟩

/-- General order-characterization of `tau`: over realized behaviors, `tau(F)<=N`
iff an admissible realization of `F` has height at most `N`. -/
theorem tau_le_iff_exists [DecidableEq (List α)] {F : Finset (List α)}
    (h : HasRealization U F) (N : Nat) :
    tau U F ≤ N ↔
      ∃ r : U.R, U.admissible r ∧ U.behavior r = F ∧ U.height r ≤ N := by
  constructor
  · intro hle
    obtain ⟨r, hadm, hbeh, hheight⟩ := tau_witness U (F := F) h
    exact ⟨r, hadm, hbeh, by omega⟩
  · rintro ⟨r, hadm, hbeh, hheight⟩
    exact le_trans (tau_le_of_witness U hadm hbeh) hheight

/-- General lower-bound principle: if every admissible realization of `F` has
height at least `N`, then `tau(F)>=N`. -/
theorem le_tau_of_all_witness [DecidableEq (List α)] {F : Finset (List α)}
    (h : HasRealization U F) (N : Nat)
    (hN : ∀ r : U.R, U.admissible r → U.behavior r = F → N ≤ U.height r) :
    N ≤ tau U F := by
  obtain ⟨r, hadm, hbeh, hheight⟩ := tau_witness U (F := F) h
  rw [← hheight]
  exact hN r hadm hbeh

end
end CausalPriority
end NecessaryOrganizationMathlib
