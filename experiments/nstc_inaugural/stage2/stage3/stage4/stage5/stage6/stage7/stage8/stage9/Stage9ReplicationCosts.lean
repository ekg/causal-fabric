import Mathlib

set_option maxRecDepth 10000
set_option maxHeartbeats 1000000

/-! # Stage-9 exact forwarding transfer-count lower bound -/

namespace NecessarySpacetime
namespace Stage9

structure Graph (Obs : Type*) where
  edge : Obs → Obs → Bool

abbrev State (Obs Msg : Type*) := Finset (Obs × Msg)

def Enabled {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s : State Obs Msg) (u v : Obs) (m : Msg) : Prop :=
  G.edge u v = true ∧ (u, m) ∈ s ∧ (v, m) ∉ s

def Step {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s t : State Obs Msg) : Prop :=
  t = s ∨ ∃ u v m, Enabled G s u v m ∧ t = insert (v, m) s

lemma step_subset {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {s t : State Obs Msg} (h : Step G s t) : s ⊆ t := by
  rcases h with rfl | ⟨u, v, m, hen, rfl⟩
  · intro x hx; exact hx
  · intro x hx
    exact Finset.mem_insert.mpr (Or.inr hx)

lemma nonstutter_step_card {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {s t : State Obs Msg} (h : Step G s t) (hne : t ≠ s) :
    t.card = s.card + 1 := by
  rcases h with rfl | ⟨u, v, m, hen, rfl⟩
  · exact False.elim (hne rfl)
  · exact Finset.card_insert_of_notMem hen.2.2

noncomputable def transferCount {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (run : Nat → State Obs Msg) : Nat → Nat
  | 0 => 0
  | n + 1 => transferCount run n + (if run (n + 1) = run n then 0 else 1)

lemma run_monotone_from_initial {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {run : Nat → State Obs Msg}
    (hstep : ∀ n, Step G (run n) (run (n + 1))) :
    ∀ n, run 0 ⊆ run n := by
  intro n
  induction n with
  | zero => intro x hx; exact hx
  | succ n ih =>
      intro x hx
      exact step_subset (hstep n) (ih hx)

/-- Any finite run prefix of stutter/single-message transfers has number of non-stutter
transfers exactly equal to the growth in the number of held (observer,message) pairs.
Each transfer is therefore necessary (cannot be duplicated) and gives an exact lower
bound on transfer count to reach any target closed evidence set. -/
theorem transferCount_eq_card_difference {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {run : Nat → State Obs Msg}
    (hstep : ∀ n, Step G (run n) (run (n + 1))) :
    ∀ n, transferCount run n = (run n).card - (run 0).card := by
  intro n
  induction n with
  | zero => simp [transferCount]
  | succ n ih =>
      rw [transferCount, ih]
      by_cases h : run (n + 1) = run n
      · rw [if_pos h, h]; omega
      · rw [if_neg h]
        have hcard : (run (n + 1)).card = (run n).card + 1 :=
          nonstutter_step_card (hstep n) h
        have hle : (run 0).card ≤ (run n).card :=
          Finset.card_le_card (run_monotone_from_initial hstep n)
        rw [hcard]
        omega

/-- Exact transfer count to any target evidence set reached at time N. -/
theorem transferCount_to_target
    {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {run : Nat → State Obs Msg}
    (hstep : ∀ n, Step G (run n) (run (n + 1))) (N : Nat)
    (target : State Obs Msg) (hN : run N = target) :
    transferCount run N = target.card - (run 0).card := by
  rw [transferCount_eq_card_difference hstep N, hN]

end Stage9
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage9.nonstutter_step_card
#print axioms NecessarySpacetime.Stage9.transferCount_eq_card_difference
#print axioms NecessarySpacetime.Stage9.transferCount_to_target
