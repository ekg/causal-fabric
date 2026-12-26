import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Round-35 transition-aware lossless-memory filter necessity -/

namespace NecessaryOrganizationMathlib
namespace Round35
namespace TransitionFilter

variable {R A S0 S1 : Type*}
  [Fintype R] [DecidableEq R] [Fintype A] [DecidableEq A]
  [Fintype S0] [DecidableEq S0] [Fintype S1] [DecidableEq S1]

def Aproj (X : S0 → Finset R) (q : R) : Finset S0 :=
  Finset.univ.filter (fun s => q ∈ X s)
def Bproj (Y : S1 → Finset R) (q : R) : Finset S1 :=
  Finset.univ.filter (fun t => q ∈ Y t)
def boxAt (X : S0 → Finset R) (Y : S1 → Finset R) (q : R) : Finset (S0 × S1) :=
  Aproj X q ×ˢ Bproj Y q

inductive GenuineReach (nextR : R → A → R) (en : R → A → Prop)
    (X : S0 → Finset R) (Y : S1 → Finset R) (f0 : S0 → A → S0) (f1 : S1 → A → S1)
    (q0 : R) (s0 : S0) (t0 : S1) : R × S0 × S1 → Prop
  | init (hq0 : q0 ∈ X s0 ∧ q0 ∈ Y t0) :
      GenuineReach nextR en X Y f0 f1 q0 s0 t0 (q0, s0, t0)
  | step {q s t a} :
      GenuineReach nextR en X Y f0 f1 q0 s0 t0 (q, s, t) →
      en q a →
      nextR q a ∈ X (f0 s a) →
      nextR q a ∈ Y (f1 t a) →
      GenuineReach nextR en X Y f0 f1 q0 s0 t0 (nextR q a, f0 s a, f1 t a)

inductive OverReach (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1) :
    R × S0 × S1 → Prop
  | init (hq0 : q0 ∈ X s0 ∧ q0 ∈ Y t0) :
      OverReach nextR en allow0 allow1 X Y q0 s0 t0 (q0, s0, t0)
  | step {q s t a s' t'} :
      OverReach nextR en allow0 allow1 X Y q0 s0 t0 (q, s, t) →
      en q a →
      s' ∈ allow0 s a →
      t' ∈ allow1 t a →
      nextR q a ∈ X s' →
      nextR q a ∈ Y t' →
      OverReach nextR en allow0 allow1 X Y q0 s0 t0 (nextR q a, s', t')

theorem genuineReach_subset_overapprox
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (f0 : S0 → A → S0) (f1 : S1 → A → S1) (q0 : R) (s0 : S0) (t0 : S1)
    (hf0 : ∀ s a, f0 s a ∈ allow0 s a)
    (hf1 : ∀ t a, f1 t a ∈ allow1 t a) {c : R × S0 × S1}
    (h : GenuineReach nextR en X Y f0 f1 q0 s0 t0 c) :
    OverReach nextR en allow0 allow1 X Y q0 s0 t0 c := by
  induction h with
  | init hq0 => exact OverReach.init hq0
  | step hcell hen hx hy ih =>
      exact OverReach.step ih hen (hf0 _ _) (hf1 _ _) hx hy

private theorem overapprox_cell_supports
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    (hinit : q0 ∈ X s0 ∧ q0 ∈ Y t0) {c : R × S0 × S1}
    (h : OverReach nextR en allow0 allow1 X Y q0 s0 t0 c) :
    c.1 ∈ X c.2.1 ∧ c.1 ∈ Y c.2.2 := by
  induction h with
  | init hq0 => exact hq0
  | step _ _ _ _ hx hy _ => exact ⟨hx, hy⟩

theorem overapprox_cell_is_genuine_of_lossless
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (f0 : S0 → A → S0) (f1 : S1 → A → S1) (q0 : R) (s0 : S0) (t0 : S1)
    (E : R → Finset (S0 × S1))
    (hE : ∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y f0 f1 q0 s0 t0 (q, s, t))
    (hbox : ∀ q, E q = boxAt X Y q)
    {q : R} {s : S0} {t : S1} (hqX : q ∈ X s) (hqY : q ∈ Y t)
    (hov : OverReach nextR en allow0 allow1 X Y q0 s0 t0 (q, s, t)) :
    GenuineReach nextR en X Y f0 f1 q0 s0 t0 (q, s, t) := by
  have hs : s ∈ Aproj X q := by simp [Aproj, hqX]
  have ht : t ∈ Bproj Y q := by simp [Bproj, hqY]
  have hmem : (s, t) ∈ boxAt X Y q := Finset.mem_product.mpr ⟨hs, ht⟩
  have hmemE : (s, t) ∈ E q := by rw [hbox q]; exact hmem
  exact (hE q s t).mp hmemE

def EnabledTargetsExist
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1) : Prop :=
  ∀ q s t a, OverReach nextR en allow0 allow1 X Y q0 s0 t0 (q, s, t) → en q a →
    ∃ s' t', s' ∈ allow0 s a ∧ t' ∈ allow1 t a ∧ nextR q a ∈ X s' ∧ nextR q a ∈ Y t'

def SupportCoverage
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1) : Prop :=
  (∀ s q, q ∈ X s → ∃ t, OverReach nextR en allow0 allow1 X Y q0 s0 t0 (q, s, t)) ∧
  (∀ t q, q ∈ Y t → ∃ s, OverReach nextR en allow0 allow1 X Y q0 s0 t0 (q, s, t))

theorem lossless_implies_transition_filter
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (f0 : S0 → A → S0) (f1 : S1 → A → S1) (q0 : R) (s0 : S0) (t0 : S1)
    (E : R → Finset (S0 × S1))
    (hf0 : ∀ s a, f0 s a ∈ allow0 s a)
    (hf1 : ∀ t a, f1 t a ∈ allow1 t a)
    (hE : ∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y f0 f1 q0 s0 t0 (q, s, t))
    (hbox : ∀ q, E q = boxAt X Y q)
    (hinit : q0 ∈ X s0 ∧ q0 ∈ Y t0)
    (hcoverX : ∀ q, ∃ s, q ∈ X s) (hcoverY : ∀ q, ∃ t, q ∈ Y t)
    (hclosed : ∀ q s t a, GenuineReach nextR en X Y f0 f1 q0 s0 t0 (q, s, t) → en q a →
      nextR q a ∈ X (f0 s a) ∧ nextR q a ∈ Y (f1 t a)) :
    EnabledTargetsExist nextR en allow0 allow1 X Y q0 s0 t0 ∧
    SupportCoverage nextR en allow0 allow1 X Y q0 s0 t0 := by
  constructor
  · intro q s t a hov hen
    have hsup := overapprox_cell_supports nextR en allow0 allow1 X Y q0 s0 t0 hinit hov
    have hgen := overapprox_cell_is_genuine_of_lossless nextR en allow0 allow1 X Y f0 f1 q0 s0 t0 E hE hbox hsup.1 hsup.2 hov
    have hcls := hclosed q s t a hgen hen
    exact ⟨f0 s a, f1 t a, hf0 s a, hf1 t a, hcls.1, hcls.2⟩
  · constructor
    · intro s q hq
      obtain ⟨t, ht⟩ := hcoverY q
      have hs : s ∈ Aproj X q := by simp [Aproj, hq]
      have htt : t ∈ Bproj Y q := by simp [Bproj, ht]
      have hmem : (s, t) ∈ boxAt X Y q := Finset.mem_product.mpr ⟨hs, htt⟩
      have hmemE : (s, t) ∈ E q := by rw [hbox q]; exact hmem
      have hgen := (hE q s t).mp hmemE
      exact ⟨t, genuineReach_subset_overapprox nextR en allow0 allow1 X Y f0 f1 q0 s0 t0 hf0 hf1 hgen⟩
    · intro t q hq
      obtain ⟨s, hs⟩ := hcoverX q
      have hss : s ∈ Aproj X q := by simp [Aproj, hs]
      have ht : t ∈ Bproj Y q := by simp [Bproj, hq]
      have hmem : (s, t) ∈ boxAt X Y q := Finset.mem_product.mpr ⟨hss, ht⟩
      have hmemE : (s, t) ∈ E q := by rw [hbox q]; exact hmem
      have hgen := (hE q s t).mp hmemE
      exact ⟨s, genuineReach_subset_overapprox nextR en allow0 allow1 X Y f0 f1 q0 s0 t0 hf0 hf1 hgen⟩

end TransitionFilter
end Round35
end NecessaryOrganizationMathlib

#print axioms NecessaryOrganizationMathlib.Round35.TransitionFilter.genuineReach_subset_overapprox
#print axioms NecessaryOrganizationMathlib.Round35.TransitionFilter.overapprox_cell_is_genuine_of_lossless
#print axioms NecessaryOrganizationMathlib.Round35.TransitionFilter.lossless_implies_transition_filter
