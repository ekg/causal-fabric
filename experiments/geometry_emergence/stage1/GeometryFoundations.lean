import Mathlib

open Classical

set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Stage 1 of Dialectic II: causal-depth lower bound foundation

This file formalizes the minimal clock-free causal propagation skeleton used in the
resource-separation laboratory: local radius-one flooding can only carry influence
along directed paths of length at most the number of causal steps. For the `LocalFlood` flooding skeleton formalized here, computing OR-all at every
site at step n forces every ordered pair of sites to be reachable within n steps.
The extension of this lower bound to arbitrary radius-one local protocols is a prose
locality/sensitivity argument, not a separate Lean theorem in this stage.
Synchronous-round timing is only a presentation convention; the theorem is stated in
terms of the local causal propagation relation.
-/

namespace NecessaryGeometry
namespace Stage1

structure Graph (V : Type*) where
  edge : V → V → Bool

/-- `ReachAtMost G n u v`: a directed walk from u to v of length at most n (with
stuttering allowed at each step). -/
inductive ReachAtMost {V : Type*} (G : Graph V) : Nat → V → V → Prop
  | zero (v : V) : ReachAtMost G 0 v v
  | succ_self {n u v} : ReachAtMost G n u v → ReachAtMost G (n + 1) u v
  | succ_edge {n u w v} : ReachAtMost G n u w → G.edge w v = true →
      ReachAtMost G (n + 1) u v

/-- Local radius-one OR flooding from an input assignment: at step n+1, site v's
value is true iff it was true at v at step n or true at some predecessor w with
an edge w → v at step n. -/
def LocalFlood {V : Type*} (G : Graph V) (inp : V → Bool) : Nat → V → Prop
  | 0, v => inp v = true
  | n + 1, v => LocalFlood G inp n v ∨
      ∃ w, G.edge w v = true ∧ LocalFlood G inp n w

/-- Exact support characterization: a flooded site is true iff some input-true site
can reach it in at most n causal steps. -/
lemma localFlood_iff_reach {V : Type*} (G : Graph V) (inp : V → Bool) :
    ∀ n v, LocalFlood G inp n v ↔
      ∃ u, ReachAtMost G n u v ∧ inp u = true := by
  intro n
  induction n with
  | zero =>
      intro v
      constructor
      · intro h; exact ⟨v, ReachAtMost.zero v, h⟩
      · rintro ⟨u, hr, hu⟩
        cases hr with
        | zero => exact hu
  | succ n ih =>
      intro v
      constructor
      · intro h
        rcases h with h | ⟨w, hedge, hw⟩
        · rcases (ih v).mp h with ⟨u, huR, hu⟩
          exact ⟨u, ReachAtMost.succ_self huR, hu⟩
        · rcases (ih w).mp hw with ⟨u, huR, hu⟩
          exact ⟨u, ReachAtMost.succ_edge huR hedge, hu⟩
      · rintro ⟨u, huR, hu⟩
        cases huR with
        | succ_self h => exact Or.inl ((ih v).mpr ⟨u, h, hu⟩)
        | succ_edge h hedge => exact Or.inr ⟨_, hedge, (ih _).mpr ⟨u, h, hu⟩⟩

/-- If the `LocalFlood` radius-one flooding skeleton computes an all-inputs-sensitive
predicate at every site at causal depth n, then every ordered pair of sites is
reachable within n causal steps. The predicate `∃ u, inp u = true` (OR-all) is used
as the witness: fixing the only true input at u forces influence from u to every v.
The extension to arbitrary local protocols is a prose locality/sensitivity argument,
not formalized by this theorem. -/
theorem or_certificate_forces_reach {V : Type*} (G : Graph V) (n : Nat)
    (h : ∀ (inp : V → Bool) (v : V),
      LocalFlood G inp n v ↔ ∃ u, inp u = true) :
    ∀ u v, ReachAtMost G n u v := by
  intro u v
  have hsing : (fun x : V => decide (x = u)) u = true := by simp
  have hl : LocalFlood G (fun x : V => decide (x = u)) n v :=
    (h (fun x : V => decide (x = u)) v).mpr ⟨u, hsing⟩
  rcases (localFlood_iff_reach G (fun x : V => decide (x = u)) n v).mp hl with
    ⟨x, hxR, hx⟩
  have hxu : x = u := by simpa using hx
  rw [hxu] at hxR
  exact hxR

/-- Concrete 3-site path: vertices 0 — 1 — 2. -/
def path3 : Graph (Fin 3) :=
  { edge := fun u v => decide (u.val + 1 = v.val ∨ v.val + 1 = u.val) }

lemma edge_path3_01 : path3.edge 0 1 = true := by decide
lemma edge_path3_12 : path3.edge 1 2 = true := by decide

lemma path3_not_reach_one : ¬ ReachAtMost path3 1 0 2 := by
  intro h
  cases h with
  | succ_self h0 =>
      cases h0
  | succ_edge h0 hedge =>
      cases h0 with
      | zero => simp [path3] at hedge

lemma p3_self2 (a : Fin 3) : ReachAtMost path3 2 a a := by
  apply ReachAtMost.succ_self
  apply ReachAtMost.succ_self
  exact ReachAtMost.zero (G := path3) a

lemma p3_edge1 {a b : Fin 3} (h : path3.edge a b = true) : ReachAtMost path3 1 a b :=
  ReachAtMost.succ_edge (G := path3) (ReachAtMost.zero (G := path3) a) h

lemma p3_edge2 {a b : Fin 3} (h : path3.edge a b = true) : ReachAtMost path3 2 a b :=
  ReachAtMost.succ_self (G := path3) (p3_edge1 h)

lemma p3_02 : ReachAtMost path3 2 (0 : Fin 3) 2 :=
  ReachAtMost.succ_edge (G := path3) (p3_edge1 edge_path3_01) edge_path3_12

lemma p3_20 : ReachAtMost path3 2 (2 : Fin 3) 0 :=
  ReachAtMost.succ_edge (G := path3) (p3_edge1 (by decide : path3.edge 2 1 = true))
    (by decide : path3.edge 1 0 = true)

lemma path3_reach_two : ∀ u v : Fin 3, ReachAtMost path3 2 u v := by
  intro u v
  fin_cases u <;> fin_cases v
  · exact p3_self2 0
  · exact p3_edge2 edge_path3_01
  · exact p3_02
  · exact p3_edge2 (by decide : path3.edge 1 0 = true)
  · exact p3_self2 1
  · exact p3_edge2 edge_path3_12
  · exact p3_20
  · exact p3_edge2 (by decide : path3.edge 2 1 = true)
  · exact p3_self2 2

/-- Concrete nonvacuity: no depth-1 local radius-one OR-all certificate exists on
the 3-site path, while depth 2 reaches every ordered pair. -/
theorem path3_no_depth_one_or_certificate :
    ¬ ∀ (inp : Fin 3 → Bool) (v : Fin 3),
      LocalFlood path3 inp 1 v ↔ ∃ u, inp u = true := by
  intro h
  exact path3_not_reach_one ((or_certificate_forces_reach path3 1 h) 0 2)

theorem path3_depth_two_reaches_all :
    ∀ u v : Fin 3, ReachAtMost path3 2 u v := path3_reach_two

end Stage1
end NecessaryGeometry

#print axioms NecessaryGeometry.Stage1.localFlood_iff_reach
#print axioms NecessaryGeometry.Stage1.or_certificate_forces_reach
#print axioms NecessaryGeometry.Stage1.path3_not_reach_one
#print axioms NecessaryGeometry.Stage1.path3_no_depth_one_or_certificate
#print axioms NecessaryGeometry.Stage1.path3_depth_two_reaches_all
