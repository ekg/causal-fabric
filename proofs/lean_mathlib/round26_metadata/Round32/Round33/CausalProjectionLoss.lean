import Mathlib

open scoped BigOperators

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Round-33 projection-loss theory: closure, lossless box criterion,
r-wise hierarchy, k=2 corner obstruction, parity witness and replicated
lossless fibers. -/

namespace NecessaryOrganizationMathlib
namespace Round33
namespace ProjectionLoss

variable {ι : Type*} [Fintype ι] [DecidableEq ι]
variable {S : ι → Type*} [∀ i, Fintype (S i)] [∀ i, DecidableEq (S i)]

abbrev StateTuple (S : ι → Type*) := ∀ i, S i

/-- Level-1 join closure: tuples whose every individual coordinate appears in E. -/
def boxClosure (E : Finset (StateTuple S)) : Finset (StateTuple S) :=
  Finset.univ.filter (fun s => ∀ i, ∃ t ∈ E, t i = s i)

theorem mem_boxClosure_iff (E : Finset (StateTuple S)) (s : StateTuple S) :
    s ∈ boxClosure E ↔ ∀ i, ∃ t ∈ E, t i = s i := by
  simp [boxClosure]

/-- A fiber is lossless at projection level 1 iff it equals its Cartesian box. -/
theorem lossless_box_iff (E : Finset (StateTuple S)) :
    boxClosure E = E ↔ ∀ s, (∀ i, ∃ t ∈ E, t i = s i) ↔ s ∈ E := by
  constructor
  · intro h s
    have hs : s ∈ boxClosure E ↔ s ∈ E := by rw [h]
    rwa [mem_boxClosure_iff] at hs
  · intro h
    apply Finset.ext
    intro s
    rw [mem_boxClosure_iff]
    exact h s

theorem projection_loss_witness_iff (E : Finset (StateTuple S)) :
    boxClosure E ≠ E ↔ ∃ s, s ∈ boxClosure E ∧ s ∉ E := by
  constructor
  · intro h
    by_contra hno
    apply h
    apply Finset.ext
    intro s
    constructor
    · intro hs
      by_contra hns
      exact hno ⟨s, hs, hns⟩
    · intro hs
      rw [mem_boxClosure_iff]
      intro i
      exact ⟨s, hs, rfl⟩
  · rintro ⟨s, hs, hns⟩ h
    exact hns (h ▸ hs)

theorem boxClosure_mono {E F : Finset (StateTuple S)} (h : E ⊆ F) :
    boxClosure E ⊆ boxClosure F := by
  intro s hs
  rw [mem_boxClosure_iff] at hs ⊢
  intro i
  obtain ⟨t, ht, hti⟩ := hs i
  exact ⟨t, h ht, hti⟩

theorem boxClosure_idempotent (E : Finset (StateTuple S)) :
    boxClosure (boxClosure E) = boxClosure E := by
  apply Finset.Subset.antisymm
  · intro s hs
    rw [mem_boxClosure_iff] at hs ⊢
    intro i
    obtain ⟨t, ht, hti⟩ := hs i
    rw [mem_boxClosure_iff] at ht
    obtain ⟨u, hu, huj⟩ := ht i
    exact ⟨u, hu, huj.trans hti⟩
  · exact boxClosure_mono (by
      intro s hs
      rw [mem_boxClosure_iff]
      intro i
      exact ⟨s, hs, rfl⟩)

/-- r-wise projection closure: all r-coordinate projections extend to E. -/
def rClosure (r : Nat) (E : Finset (StateTuple S)) : Finset (StateTuple S) :=
  Finset.univ.filter (fun s =>
    ∀ I : Finset ι, I.card = r → ∃ t ∈ E, ∀ i ∈ I, t i = s i)

theorem mem_rClosure_iff (r : Nat) (E : Finset (StateTuple S)) (s : StateTuple S) :
    s ∈ rClosure r E ↔
      ∀ I : Finset ι, I.card = r → ∃ t ∈ E, ∀ i ∈ I, t i = s i := by
  simp [rClosure]

theorem subset_rClosure (r : Nat) (E : Finset (StateTuple S)) : E ⊆ rClosure r E := by
  intro s hs
  rw [mem_rClosure_iff]
  intro I hI
  exact ⟨s, hs, fun i hi => rfl⟩

theorem rClosure_one_eq_boxClosure (E : Finset (StateTuple S)) :
    rClosure 1 E = boxClosure E := by
  apply Finset.Subset.antisymm
  · intro s hs
    rw [mem_boxClosure_iff]
    intro i
    rw [mem_rClosure_iff] at hs
    obtain ⟨t, ht, hti⟩ := hs {i} (by simp)
    exact ⟨t, ht, hti i (by simp)⟩
  · intro s hs
    rw [mem_rClosure_iff]
    intro I hI
    obtain ⟨i, rfl⟩ := Finset.card_eq_one.mp hI
    rw [mem_boxClosure_iff] at hs
    obtain ⟨t, ht, hti⟩ := hs i
    exact ⟨t, ht, by simpa using hti⟩

/-- Higher r-wise projections are stronger: J_{r'} ⊆ J_r for r≤r'. -/
theorem rClosure_antitone (E : Finset (StateTuple S)) {r r' : Nat}
    (hr : r ≤ r') (hr' : r' ≤ Fintype.card ι) :
    rClosure r' E ⊆ rClosure r E := by
  intro s hs
  rw [mem_rClosure_iff] at hs ⊢
  intro I hI
  have hcard : I.card ≤ r' := by omega
  obtain ⟨J, hIJ, hJcard⟩ := Finset.exists_superset_card_eq hcard hr'
  obtain ⟨t, ht, htJ⟩ := hs J hJcard
  exact ⟨t, ht, fun i hi => htJ i (hIJ hi)⟩

/-- Full r=|ι| projection closure is exact. -/
theorem rClosure_full_eq (E : Finset (StateTuple S)) :
    rClosure (Fintype.card ι) E = E := by
  apply Finset.Subset.antisymm
  · intro s hs
    rw [mem_rClosure_iff] at hs
    obtain ⟨t, ht, ht_all⟩ := hs Finset.univ (by simp)
    have hts : t = s := funext (fun i => ht_all i (Finset.mem_univ i))
    exact hts ▸ ht
  · exact subset_rClosure _ _

/-- Replicated residual fiber `{constant q}` is lossless. -/
theorem constant_fiber_lossless {Q : Type*} [Fintype Q] [DecidableEq Q] (q : Q) :
    boxClosure (S := fun _ : ι => Q) ({fun _ : ι => q} : Finset (ι → Q)) =
      ({fun _ : ι => q} : Finset (ι → Q)) := by
  apply Finset.Subset.antisymm
  · intro s hs
    rw [mem_boxClosure_iff] at hs
    have hconst : s = (fun _ : ι => q) := by
      funext i
      obtain ⟨t, ht, hti⟩ := hs i
      have htq : t = (fun _ : ι => q) := by simpa using ht
      simpa [htq] using hti.symm
    simpa [hconst]
  · intro s hs
    rw [mem_boxClosure_iff]
    have hs' : s = (fun _ : ι => q) := by simpa using hs
    subst hs'
    intro i
    exact ⟨fun _ => q, by simp, rfl⟩

section K2

variable {A B : Type*} [Fintype A] [DecidableEq A] [Fintype B] [DecidableEq B]

/-- Level-1 box closure for a k=2 fiber relation. -/
def box2 (E : Finset (A × B)) : Finset (A × B) :=
  Finset.univ.filter (fun p => (∃ b, (p.1, b) ∈ E) ∧ (∃ a, (a, p.2) ∈ E))

/-- k=2 losslessness is equivalent to absence of a 2-edge non-rectangular
corner: edges `(a,b')` and `(a',b)` with missing `(a,b)`. -/
theorem k2_box_iff_no_corner (E : Finset (A × B)) :
    box2 E = E ↔ ¬ ∃ a a' b b', (a, b') ∈ E ∧ (a', b) ∈ E ∧ (a, b) ∉ E := by
  constructor
  · intro h
    rintro ⟨a, a', b, b', hab', ha'b, hab⟩
    have hmem : (a, b) ∈ box2 E := by
      rw [box2, Finset.mem_filter]
      exact ⟨Finset.mem_univ _, ⟨⟨b', hab'⟩, ⟨a', ha'b⟩⟩⟩
    rw [h] at hmem
    exact hab hmem
  · intro hno
    apply Finset.Subset.antisymm
    · intro p hp
      rcases p with ⟨a, b⟩
      rw [box2, Finset.mem_filter] at hp
      obtain ⟨hleft, hright⟩ := hp.2
      obtain ⟨b', hb'⟩ := hleft
      obtain ⟨a', ha'⟩ := hright
      by_contra hab
      exact hno ⟨a, a', b, b', hb', ha', hab⟩
    · intro p hp
      rcases p with ⟨a, b⟩
      rw [box2, Finset.mem_filter]
      exact ⟨Finset.mem_univ _, ⟨⟨b, hp⟩, ⟨a, hp⟩⟩⟩

end K2

/-- Non-vacuous k=3 parity relation is not lossless at level 1 or pairwise
level 2, while every coordinate/pair occurs in it. -/
def parity3 : Finset (Fin 3 → Bool) :=
  Finset.univ.filter (fun s =>
    ((if s 0 then 1 else 0) + (if s 1 then 1 else 0) +
      (if s 2 then 1 else 0)) % 2 = 0)

theorem parity3_has_even_and_odd :
    (fun _ : Fin 3 => true) ∉ parity3 ∧
      (fun _ : Fin 3 => false) ∈ parity3 := by
  decide

theorem parity3_loss_witness :
    (fun _ : Fin 3 => true) ∈ boxClosure parity3 ∧
      (fun _ : Fin 3 => true) ∉ parity3 := by
  constructor
  · rw [mem_boxClosure_iff]
    intro i
    fin_cases i <;> decide
  · decide

theorem parity3_not_lossless : boxClosure parity3 ≠ parity3 := by
  intro h
  exact parity3_loss_witness.2 (h ▸ parity3_loss_witness.1)


/-- General even-parity separating family: for every k>=2 the even-parity
fiber on `Fin k -> ZMod 2` is not recovered from any r<k projections.
Here we prove non-losslessness directly by the one-hot point e0: each
coordinate has an even-parity witness matching e0 there, but e0 has odd parity. -/
abbrev Vec (k : Nat) := Fin k → ZMod 2

def parityEven (k : Nat) : Finset (Fin k → ZMod 2) :=
  Finset.univ.filter (fun x => ∑ i, x i = 0)

theorem parity_general_not_lossless (k : Nat) (hk : 2 ≤ k) :
    boxClosure (S := fun _ : Fin k => ZMod 2) (parityEven k) ≠ parityEven k := by
  intro h
  let i0 : Fin k := ⟨0, by omega⟩
  let i1 : Fin k := ⟨1, by omega⟩
  let e0 : Fin k → ZMod 2 := fun i => if i.val = 0 then (1 : ZMod 2) else 0
  have hsum_single (a : Fin k) (c : ZMod 2) :
      (∑ j : Fin k, (Pi.single a c : Fin k → ZMod 2) j) = c := by
    classical simp [Pi.single_apply]
  have he0_not : e0 ∉ parityEven k := by
    intro hm
    simp only [parityEven, Finset.mem_filter, Finset.mem_univ, true_and] at hm
    have hsum : (∑ i : Fin k, e0 i) = 1 := by
      change (∑ i : Fin k, (if i.val = 0 then (1 : ZMod 2) else 0)) = 1
      rw [Finset.sum_eq_single i0]
      · simp [i0]
      · intro b hb hbi
        have hb0 : b.val ≠ 0 := by
          intro h0; apply hbi; ext; simp [i0, h0]
        simp [hb0]
      · intro h0; exfalso; apply h0; simp [i0]
    rw [hsum] at hm
    exact one_ne_zero hm
  have he0_box : e0 ∈ boxClosure (S := fun _ : Fin k => ZMod 2) (parityEven k) := by
    rw [mem_boxClosure_iff]
    intro i
    by_cases hi : i.val = 0
    · refine ⟨(Pi.single i0 (1 : ZMod 2) : Fin k → ZMod 2) + Pi.single i1 1, ?_, ?_⟩
      · simp only [parityEven, Finset.mem_filter, Finset.mem_univ, true_and]
        simp only [Pi.add_apply]
        rw [Finset.sum_add_distrib, hsum_single, hsum_single]
        decide
      · have hii0 : i = i0 := by ext; simp [i0, hi]
        subst hii0
        have h10 : i1 ≠ i0 := by
          intro he; have := congrArg Fin.val he; simp [i0, i1] at this
        simp [e0, Pi.add_apply, Pi.single_apply, i0, i1, h10]
    · refine ⟨fun _ => (0 : ZMod 2), ?_, ?_⟩
      · simp [parityEven]
      · simp [e0, hi]
  exact he0_not (h ▸ he0_box)


/-- Diagonal k=2 fiber relation on `Fin m`. -/
def diag2 (m : Nat) : Finset (Fin 2 → Fin m) :=
  Finset.univ.filter (fun s => s 0 = s 1)

theorem diag2_box_eq_univ (m : Nat) :
    boxClosure (S := fun _ : Fin 2 => Fin m) (diag2 m) = Finset.univ := by
  apply Finset.eq_univ_of_forall
  intro s
  rw [mem_boxClosure_iff]
  intro i
  fin_cases i
  · exact ⟨fun _ => s 0, by simp [diag2], rfl⟩
  · exact ⟨fun _ => s 1, by simp [diag2], rfl⟩

theorem diag2_card (m : Nat) : (diag2 m).card = m := by
  classical
  let f : Fin m → (Fin 2 → Fin m) := fun a _ => a
  have himg : (Finset.univ.image f) = diag2 m := by
    ext s
    constructor
    · intro hs
      rcases Finset.mem_image.mp hs with ⟨a, _, rfl⟩
      simp [f, diag2]
    · intro hs
      have h01 : s 0 = s 1 := by simpa [diag2] using hs
      refine Finset.mem_image.mpr ⟨s 0, Finset.mem_univ _, ?_⟩
      funext i
      fin_cases i
      · rfl
      · simpa using h01
  have hinj : Function.Injective f := by
    intro a b h
    exact congrFun h 0
  rw [← himg, Finset.card_image_of_injective _ hinj, Finset.card_univ, Fintype.card_fin]

theorem diag2_loss_count (m : Nat) :
    (boxClosure (S := fun _ : Fin 2 => Fin m) (diag2 m)).card - (diag2 m).card = m * m - m := by
  rw [diag2_box_eq_univ, diag2_card, Finset.card_univ, Fintype.card_fun, Fintype.card_fin]
  simp [pow_two]


theorem zmod2_add_self (a : ZMod 2) : a + a = 0 := by
  fin_cases a <;> decide

/-- Every r<k projection closure of the even-parity fiber is the full cube;
this makes the infinite parity separating family fully Lean-checked. -/
theorem rClosure_parityEven_eq_univ (k r : Nat) (hrk : r < k) :
    rClosure r (S := fun _ : Fin k => ZMod 2) (parityEven k) = Finset.univ := by
  apply Finset.eq_univ_of_forall
  intro s
  rw [mem_rClosure_iff]
  intro I hI
  have hproper : I ⊂ (Finset.univ : Finset (Fin k)) := by
    rw [Finset.ssubset_iff_subset_ne]
    constructor
    · exact Finset.subset_univ I
    · intro h; rw [h, Finset.card_univ, Fintype.card_fin] at hI; omega
  obtain ⟨j, hjmem, hjI⟩ := Finset.exists_of_ssubset hproper
  let a : ZMod 2 := ∑ i ∈ I, s i
  let t : Fin k → ZMod 2 := (∑ i ∈ I, Pi.single i (s i)) + Pi.single j a
  have hzero : a + a = 0 := zmod2_add_self a
  refine ⟨t, ?_, ?_⟩
  · simp only [parityEven, Finset.mem_filter, Finset.mem_univ, true_and]
    have hsum1 : (∑ i : Fin k, (∑ i' ∈ I, Pi.single i' (s i')) i) = a := by
      simp only [Finset.sum_apply]
      calc
        (∑ i : Fin k, ∑ i' ∈ I, Pi.single i' (s i') i) = ∑ i' ∈ I, ∑ i : Fin k, Pi.single i' (s i') i := by
          rw [Finset.sum_comm]
        _ = ∑ i' ∈ I, s i' := by
          apply Finset.sum_congr rfl
          intro i' hi'
          simp
        _ = a := rfl
    have hsum2 : (∑ i : Fin k, (Pi.single j a : Fin k → ZMod 2) i) = a := by
      simp
    have hsum : (∑ i : Fin k, t i) = a + a := by
      simp only [t, Pi.add_apply]
      rw [Finset.sum_add_distrib, hsum1, hsum2]
    rw [hsum]; exact hzero
  · intro i hiI
    have hij : i ≠ j := fun h => hjI (h ▸ hiI)
    simp only [t, Pi.add_apply]
    have hsingle1 : (∑ i' ∈ I, Pi.single i' (s i')) i = s i := by
      rw [Finset.sum_apply]
      rw [Finset.sum_eq_single i]
      · simp
      · intro b hb hbi; simp [hbi]
      · intro hni; exact False.elim (hni hiI)
    have hsingle2 : (Pi.single j a : Fin k → ZMod 2) i = 0 := by simp [hij]
    simp [hsingle1, hsingle2]

end ProjectionLoss
end Round33
end NecessaryOrganizationMathlib

#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.lossless_box_iff
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.projection_loss_witness_iff
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.boxClosure_idempotent
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.rClosure_antitone
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.rClosure_full_eq
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.k2_box_iff_no_corner
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.parity3_not_lossless
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.parity_general_not_lossless
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.rClosure_parityEven_eq_univ
#print axioms NecessaryOrganizationMathlib.Round33.ProjectionLoss.diag2_loss_count
