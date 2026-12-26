import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Round-34 necessary lossless-memory filters for two-component realizations. -/

namespace NecessaryOrganizationMathlib
namespace Round34
namespace LosslessMemory

variable {R S0 S1 : Type*}
  [Fintype R] [DecidableEq R] [Fintype S0] [DecidableEq S0] [Fintype S1] [DecidableEq S1]

def A (X : S0 → Finset R) (q : R) : Finset S0 :=
  Finset.univ.filter (fun s => q ∈ X s)
def B (Y : S1 → Finset R) (q : R) : Finset S1 :=
  Finset.univ.filter (fun t => q ∈ Y t)
def boxAt (X : S0 → Finset R) (Y : S1 → Finset R) (q : R) : Finset (S0 × S1) :=
  A X q ×ˢ B Y q

def Functional (E : R → Finset (S0 × S1)) : Prop :=
  ∀ q q' s t, (s, t) ∈ E q → (s, t) ∈ E q' → q = q'

def Lossless (E : R → Finset (S0 × S1)) (X : S0 → Finset R) (Y : S1 → Finset R) : Prop :=
  ∀ q, E q = boxAt X Y q

theorem lossless_pairIntersectionsLeOne (E : R → Finset (S0 × S1))
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (hfun : Functional E) (hbox : Lossless E X Y) :
    ∀ s t, (X s ∩ Y t).card ≤ 1 := by
  intro s t
  rw [Finset.card_le_one]
  intro q hq q' hq'
  have hq_inter := Finset.mem_inter.mp hq
  have hq'_inter := Finset.mem_inter.mp hq'
  have hqs : s ∈ A X q := by simp [A, hq_inter.1]
  have hqt : t ∈ B Y q := by simp [B, hq_inter.2]
  have hqmem : (s, t) ∈ E q := by
    have h : (s, t) ∈ boxAt X Y q := Finset.mem_product.mpr ⟨hqs, hqt⟩
    simpa [hbox q] using h
  have hq's : s ∈ A X q' := by simp [A, hq'_inter.1]
  have hq't : t ∈ B Y q' := by simp [B, hq'_inter.2]
  have hq'mem : (s, t) ∈ E q' := by
    have h : (s, t) ∈ boxAt X Y q' := Finset.mem_product.mpr ⟨hq's, hq't⟩
    simpa [hbox q'] using h
  exact hfun q q' s t hqmem hq'mem

theorem lossless_initial_intersection_singleton (E : R → Finset (S0 × S1))
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (hfun : Functional E) (hbox : Lossless E X Y)
    (s0 : S0) (t0 : S1) (q0 : R) (hq0 : q0 ∈ X s0 ∩ Y t0) :
    X s0 ∩ Y t0 = {q0} := by
  have hpair := lossless_pairIntersectionsLeOne E X Y hfun hbox s0 t0
  rw [Finset.card_le_one] at hpair
  rw [Finset.eq_singleton_iff_unique_mem]
  refine ⟨hq0, ?_⟩
  intro q hq
  exact hpair q hq q0 hq0

def ready (Ea : Finset R) (X : S0 → Finset R) (s : S0) : Prop :=
  (X s ∩ Ea).Nonempty
def ready1 (Ea : Finset R) (Y : S1 → Finset R) (t : S1) : Prop :=
  (Y t ∩ Ea).Nonempty

def GuardOnReach (Ea : Finset R) (E : R → Finset (S0 × S1))
    (X : S0 → Finset R) (Y : S1 → Finset R) : Prop :=
  ∀ q s t, (s, t) ∈ E q → (q ∈ Ea ↔ ready Ea X s ∧ ready1 Ea Y t)

def PairGC (Ea : Finset R) (X : S0 → Finset R) (Y : S1 → Finset R) : Prop :=
  ∀ s t q, q ∈ X s ∩ Y t → (q ∈ Ea ↔ ready Ea X s ∧ ready1 Ea Y t)

theorem lossless_implies_pairGC (E : R → Finset (S0 × S1))
    (X : S0 → Finset R) (Y : S1 → Finset R) (Ea : Finset R)
    (hbox : Lossless E X Y) (hguard : GuardOnReach Ea E X Y) :
    PairGC Ea X Y := by
  intro s t q hq
  have hq_inter := Finset.mem_inter.mp hq
  have hqs : s ∈ A X q := by simp [A, hq_inter.1]
  have hqt : t ∈ B Y q := by simp [B, hq_inter.2]
  have hqmem : (s, t) ∈ E q := by
    have h : (s, t) ∈ boxAt X Y q := Finset.mem_product.mpr ⟨hqs, hqt⟩
    simpa [hbox q] using h
  exact hguard q s t hqmem

end LosslessMemory
end Round34
end NecessaryOrganizationMathlib

#print axioms NecessaryOrganizationMathlib.Round34.LosslessMemory.lossless_pairIntersectionsLeOne
#print axioms NecessaryOrganizationMathlib.Round34.LosslessMemory.lossless_initial_intersection_singleton
#print axioms NecessaryOrganizationMathlib.Round34.LosslessMemory.lossless_implies_pairGC
