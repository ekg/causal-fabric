import Mathlib
import NecessaryOrganization.ConstantsForbidden
import NecessaryOrganization.JointEncoding
import NecessaryOrganization.HypergraphCollapse
import NecessaryOrganizationMathlib.HalfIntegral
import NecessaryOrganizationMathlib.JointLaw

namespace NecessaryOrganizationMathlib
namespace ConstantsForbiddenGeneral

open NecessaryOrganization Partition Network Graph Gstar JointEncoding ConstantsForbidden
open NecessaryOrganizationMathlib.HalfIntegral JointLaw
open scoped BigOperators

noncomputable section

noncomputable instance factPrime2 : Fact (Nat.Prime 2) := ⟨by decide⟩
abbrev F (t : Nat) := GaloisField 2 t
noncomputable instance fintypeF (t : Nat) : Fintype (F t) := Fintype.ofFinite (F t)
noncomputable local instance decEqF (t : Nat) : DecidableEq (F t) := Classical.decEq (F t)
noncomputable instance moduleZMod2F (t : Nat) : Module (ZMod 2) (F t) :=
  { (ZMod.castHom dvd_rfl (F t) : ZMod 2 →+* F t).toModule with }

private theorem card_F (t : Nat) (ht : 1 ≤ t) : Fintype.card (F t) = 2 ^ t := by
  have h := GaloisField.card (p := 2) (n := t) (by omega : t ≠ 0)
  rw [Nat.card_eq_fintype_card] at h
  exact h

private theorem card_pair_F (t : Nat) (ht : 1 ≤ t) :
    Fintype.card (F t × F t) = 4 ^ t := by
  rw [Fintype.card_prod, card_F t ht]
  rw [show (4 : Nat) = 2 ^ 2 by norm_num, ← Nat.pow_mul, ← Nat.pow_add]
  congr 1; omega

private def pairEquiv (t : Nat) (ht : 1 ≤ t) : (F t × F t) ≃ Fin (4 ^ t) :=
  Fintype.equivFinOfCardEq (card_pair_F t ht)

private def eF (t : Nat) (ht : 1 ≤ t) : F t ≃ Fin (2 ^ t) :=
  Fintype.equivFinOfCardEq (card_F t ht)

private theorem one_add_one_F (t : Nat) : (1 : F t) + 1 = 0 := by
  have h : (2 : F t) = 0 := CharP.cast_eq_zero (F t) 2
  have h2 : (2 : F t) = 1 + 1 := by norm_num
  rw [h2] at h
  exact h

private def add1 (t : Nat) (x : F t) : F t := x + 1

private theorem add1_invol {t : Nat} (x : F t) : add1 t (add1 t x) = x := by
  unfold add1
  rw [add_assoc]
  have h := one_add_one_F t
  rw [show (1 : F t) + 1 = 0 from h, add_zero]

private theorem add1_inj {t : Nat} {x y : F t} (h : add1 t x = add1 t y) : x = y := by
  unfold add1 at h
  exact add_right_cancel h

private theorem one_zero_of_add1_eq {t : Nat} {x : F t} (h : add1 t x = x) :
    (1 : F t) = 0 := by
  have hh : x + 1 = x := h
  calc (1 : F t) = (x + 1) - x := by ring
    _ = x - x := by rw [hh]
    _ = 0 := sub_self x

private theorem add1_not_eq {t : Nat} (x : F t) : add1 t x ≠ x := by
  intro h
  exact one_ne_zero (one_zero_of_add1_eq h)

private def canon1 (t : Nat) (ht : 1 ≤ t) (x : F t) : F t :=
  if (eF t ht x).val ≤ (eF t ht (add1 t x)).val then x else add1 t x

private theorem canon1_eq_if_le (t : Nat) (ht : 1 ≤ t) (x : F t)
    (hle : (eF t ht x).val ≤ (eF t ht (add1 t x)).val) :
    canon1 t ht x = x := by
  unfold canon1
  rw [if_pos hle]

private theorem canon1_eq_if_not_le (t : Nat) (ht : 1 ≤ t) (x : F t)
    (h : ¬ (eF t ht x).val ≤ (eF t ht (add1 t x)).val) :
    canon1 t ht x = add1 t x := by
  unfold canon1
  rw [if_neg h]

private theorem canon1_eq_self_or_add1 (t : Nat) (ht : 1 ≤ t) (x : F t) :
    canon1 t ht x = x ∨ canon1 t ht x = add1 t x := by
  unfold canon1
  split_ifs <;> [left; right] <;> rfl

private theorem canon1_idem (t : Nat) (ht : 1 ≤ t) (x : F t) :
    canon1 t ht (canon1 t ht x) = canon1 t ht x := by
  by_cases hle : (eF t ht x).val ≤ (eF t ht (add1 t x)).val
  · rw [canon1_eq_if_le t ht x hle]
    exact canon1_eq_if_le t ht x hle
  · have hgt : (eF t ht (add1 t x)).val < (eF t ht x).val := by
      have hne : (eF t ht x).val ≠ (eF t ht (add1 t x)).val := by
        intro he
        have heq : eF t ht x = eF t ht (add1 t x) := Fin.ext he
        exact (add1_not_eq (t := t) x) ((eF t ht).injective heq).symm
      omega
    have hle' : (eF t ht (add1 t x)).val ≤ (eF t ht (add1 t (add1 t x))).val := by
      have hx := add1_invol (t := t) x
      have : (eF t ht (add1 t (add1 t x))).val = (eF t ht x).val := by rw [hx]
      omega
    rw [canon1_eq_if_not_le t ht x hle]
    exact canon1_eq_if_le t ht (add1 t x) hle'

private theorem canon1_inv (t : Nat) (ht : 1 ≤ t) (x : F t) :
    canon1 t ht (add1 t x) = canon1 t ht x := by
  by_cases hle : (eF t ht x).val ≤ (eF t ht (add1 t x)).val
  · have hne : (eF t ht x).val ≠ (eF t ht (add1 t x)).val := by
      intro he
      have heq : eF t ht x = eF t ht (add1 t x) := Fin.ext he
      exact (add1_not_eq (t := t) x) ((eF t ht).injective heq).symm
    have hgt : (eF t ht (add1 t x)).val > (eF t ht x).val := lt_of_le_of_ne hle hne
    have hnot : ¬ (eF t ht (add1 t x)).val ≤ (eF t ht (add1 t (add1 t x))).val := by
      have hx := add1_invol (t := t) x
      have : (eF t ht (add1 t (add1 t x))).val = (eF t ht x).val := by rw [hx]
      omega
    rw [canon1_eq_if_le t ht x hle, canon1_eq_if_not_le t ht (add1 t x) hnot]
    rw [add1_invol]
  · have hge : (eF t ht (add1 t x)).val ≤ (eF t ht x).val := le_of_lt (lt_of_not_ge hle)
    have hle' : (eF t ht (add1 t x)).val ≤ (eF t ht (add1 t (add1 t x))).val := by
      have hx := add1_invol (t := t) x
      have : (eF t ht (add1 t (add1 t x))).val = (eF t ht x).val := by rw [hx]
      omega
    rw [canon1_eq_if_not_le t ht x hle, canon1_eq_if_le t ht (add1 t x) hle']

private def S (t : Nat) (ht : 1 ≤ t) := {x : F t // canon1 t ht x = x}

private noncomputable instance fintypeS (t : Nat) (ht : 1 ≤ t) : Fintype (S t ht) := by
  classical
  exact Subtype.fintype (fun x : F t => canon1 t ht x = x)

private noncomputable def S_Bool_equiv (t : Nat) (ht : 1 ≤ t) : F t ≃ S t ht × Bool := by
  classical
  refine
    { toFun := fun x => (⟨canon1 t ht x, canon1_idem t ht x⟩,
        decide (canon1 t ht x = x))
      invFun := fun p => if p.2 then p.1.1 else add1 t p.1.1
      left_inv := ?_
      right_inv := ?_ }
  · intro x
    dsimp only
    by_cases hx : canon1 t ht x = x
    · simp only [decide_eq_true_eq, hx, if_true, hx]
    · have hsplit := canon1_eq_self_or_add1 t ht x
      have hadd : canon1 t ht x = add1 t x := by
        rcases hsplit with h1 | h2
        · exact absurd h1 hx
        · exact h2
      have hxb : add1 t (canon1 t ht x) = x := by
        rw [hadd, add1_invol]
      simp only [decide_eq_true_eq, hx, decide_eq_false_iff_not, if_false]
      exact hxb
  · intro p
    rcases p with ⟨s, b⟩
    cases b with
    | false =>
      have hs : canon1 t ht s.1 = s.1 := s.2
      have hcanon : canon1 t ht (add1 t s.1) = s.1 := by
        rw [canon1_inv t ht s.1, hs]
      have hfalse : ¬ canon1 t ht (add1 t s.1) = add1 t s.1 := by
        rw [hcanon]
        exact fun h => add1_not_eq (t := t) s.1 h.symm
      refine Prod.ext ?_ ?_
      · apply Subtype.ext
        exact hcanon
      · simp [Bool.false_eq_true, decide_eq_false_iff_not, hfalse]
    | true =>
      have hs : canon1 t ht s.1 = s.1 := s.2
      refine Prod.ext ?_ ?_
      · apply Subtype.ext
        exact hs
      · simp only [if_true, decide_eq_true_eq, hs]

private theorem card_S (t : Nat) (ht : 1 ≤ t) : Fintype.card (S t ht) = 2 ^ (t - 1) := by
  classical
  have hcard : Fintype.card (F t) = Fintype.card (S t ht × Bool) :=
    Fintype.card_congr (S_Bool_equiv t ht)
  rw [Fintype.card_prod, Fintype.card_bool, card_F t ht] at hcard
  have hpow : 2 ^ t = 2 ^ (t - 1) * 2 := by
    calc
      2 ^ t = 2 ^ ((t - 1) + 1) := by rw [Nat.sub_add_cancel ht]
      _ = 2 ^ (t - 1) * 2 := Nat.pow_succ _ _
  rw [hpow] at hcard
  omega

-- explicit partitions
private def partOf {t : Nat} (ht : 1 ≤ t) (q : Nat) (f : F t × F t → Fin q) : TPart t :=
  normalizeNat (fun x : Fin (4 ^ t) => f ((pairEquiv t ht).symm x))

private theorem classCount_partOf {t : Nat} (ht : 1 ≤ t) {q : Nat}
    (f : F t × F t → Fin q) (hsurj : ∀ k : Fin q, ∃ z : F t × F t, f z = k) :
    classCount (partOf ht q f) = q := by
  unfold partOf
  rw [classCount_normalizeNat]
  apply ConstantsForbidden.classCount_eq_of_surjective
  intro k
  rcases hsurj k with ⟨z, hz⟩
  refine ⟨pairEquiv t ht z, ?_⟩
  simp [Equiv.symm_apply_apply, hz]

private theorem exists_bit_functional (t : Nat) (ht : 1 ≤ t) :
    ∃ ψ : F t →ₗ[ZMod 2] ZMod 2, ψ 1 = 1 := by
  have h1 : (1 : F t) ≠ 0 := one_ne_zero
  obtain ⟨f, hf⟩ := Module.Projective.exists_dual_eq_one (ZMod 2) (V := F t) h1
  exact ⟨f, hf⟩

private noncomputable def bitFunctional (t : Nat) (ht : 1 ≤ t) :
    F t →ₗ[ZMod 2] ZMod 2 :=
  Classical.choose (exists_bit_functional t ht)

private theorem bitFunctional_one (t : Nat) (ht : 1 ≤ t) :
    bitFunctional t ht 1 = 1 :=
  Classical.choose_spec (exists_bit_functional t ht)

private noncomputable def eFin2 : ZMod 2 ≃ Fin 2 :=
  Fintype.equivFinOfCardEq (by simp)

private def l0 (t : Nat) : F t × F t → F t := fun z => z.1
private def ldir (t : Nat) (d : Option (F t)) (z : F t × F t) : F t :=
  match d with
  | none => z.2
  | some c => z.1 + c * z.2

private theorem ldir_surj (t : Nat) (d : Option (F t)) :
    ∀ y : F t, ∃ z : F t × F t, ldir t d z = y := by
  intro y
  cases d with
  | none => exact ⟨(0, y), by simp [ldir]⟩
  | some c => exact ⟨(y, 0), by simp [ldir]⟩

private noncomputable def part0 (t : Nat) (ht : 1 ≤ t) : TPart t :=
  partOf ht 2 (fun z => eFin2 (bitFunctional t ht z.1))

private theorem zmod2_cases (z : ZMod 2) : z = 0 ∨ z = 1 := by
  fin_cases z
  · exact Or.inl rfl
  · exact Or.inr rfl

private theorem classCount_part0 (t : Nat) (ht : 1 ≤ t) :
    classCount (part0 t ht) = 2 := by
  apply classCount_partOf ht _ ?_
  intro k
  let z : ZMod 2 := eFin2.symm k
  have hz := zmod2_cases z
  rcases hz with hz0 | hz1
  · refine ⟨(0, 0), ?_⟩
    have hk : k = eFin2 0 := by
      have h := congrArg eFin2 hz0
      simpa [z] using h
    rw [hk]
    simp
  · refine ⟨(1, 0), ?_⟩
    have hk : k = eFin2 1 := by
      have h := congrArg eFin2 hz1
      simpa [z] using h
    rw [hk]
    simp [bitFunctional_one]

private def partDir (t : Nat) (ht : 1 ≤ t) (d : Option (F t)) : TPart t :=
  partOf ht (2 ^ t) (fun z => eF t ht (ldir t d z))

private theorem classCount_partDir (t : Nat) (ht : 1 ≤ t) (d : Option (F t)) :
    classCount (partDir t ht d) = 2 ^ t := by
  apply classCount_partOf ht _ ?_
  intro k
  let y := (eF t ht).symm k
  rcases ldir_surj t d y with ⟨z, hz⟩
  refine ⟨z, ?_⟩
  simp only [ldir] at hz ⊢
  rw [hz, Equiv.apply_symm_apply]

-- kernel/meet lemmas

private theorem part0_kernel_iff (t : Nat) (ht : 1 ≤ t) (p q : F t × F t) :
    part0 t ht (pairEquiv t ht p) = part0 t ht (pairEquiv t ht q) ↔
      bitFunctional t ht p.1 = bitFunctional t ht q.1 := by
  have h := (normalizeNat_kernel_iff
    (fun x : Fin (4 ^ t) => eFin2 (bitFunctional t ht ((pairEquiv t ht).symm x).1))
    (pairEquiv t ht p) (pairEquiv t ht q))
  have h' : (normalizeNat
      (fun x : Fin (4 ^ t) => eFin2 (bitFunctional t ht ((pairEquiv t ht).symm x).1))
      (pairEquiv t ht p) =
      normalizeNat
      (fun x : Fin (4 ^ t) => eFin2 (bitFunctional t ht ((pairEquiv t ht).symm x).1))
      (pairEquiv t ht q)) ↔ bitFunctional t ht p.1 = bitFunctional t ht q.1 := by
    rw [h]
    simp [Equiv.symm_apply_apply, eFin2.injective.eq_iff]
  simpa [part0, partOf] using h'

private theorem partDir_kernel_iff (t : Nat) (ht : 1 ≤ t) (d : Option (F t))
    (p q : F t × F t) :
    partDir t ht d (pairEquiv t ht p) = partDir t ht d (pairEquiv t ht q) ↔
      ldir t d p = ldir t d q := by
  have h := (normalizeNat_kernel_iff
    (fun x : Fin (4 ^ t) => eF t ht (ldir t d ((pairEquiv t ht).symm x)))
    (pairEquiv t ht p) (pairEquiv t ht q))
  have h' : (normalizeNat
      (fun x : Fin (4 ^ t) => eF t ht (ldir t d ((pairEquiv t ht).symm x)))
      (pairEquiv t ht p) =
      normalizeNat
      (fun x : Fin (4 ^ t) => eF t ht (ldir t d ((pairEquiv t ht).symm x)))
      (pairEquiv t ht q)) ↔ ldir t d p = ldir t d q := by
    rw [h]
    simp [Equiv.symm_apply_apply, (eF t ht).apply_eq_iff_eq]
  simpa [partDir, partOf] using h'

private theorem partDir_pairwise (t : Nat) (ht : 1 ≤ t) (d₁ d₂ : Option (F t))
    (hne : d₁ ≠ d₂) : MeetDiscrete (partDir t ht d₁) (partDir t ht d₂) := by
  unfold MeetDiscrete Refines meet
  intro x y hxy
  have hpair := (normalizeNat_kernel_iff
    (fun z : Fin (4 ^ t) => (partDir t ht d₁ z, partDir t ht d₂ z)) x y).mp hxy
  have h1p : partDir t ht d₁ x = partDir t ht d₁ y := congrArg Prod.fst hpair
  have h2p : partDir t ht d₂ x = partDir t ht d₂ y := congrArg Prod.snd hpair
  let p := (pairEquiv t ht).symm x
  let q := (pairEquiv t ht).symm y
  have hx : pairEquiv t ht p = x := Equiv.apply_symm_apply _ _
  have hy : pairEquiv t ht q = y := Equiv.apply_symm_apply _ _
  have h1 : ldir t d₁ p = ldir t d₁ q := by
    apply (partDir_kernel_iff t ht d₁ p q).mp
    rw [hx, hy]; exact h1p
  have h2 : ldir t d₂ p = ldir t d₂ q := by
    apply (partDir_kernel_iff t ht d₂ p q).mp
    rw [hx, hy]; exact h2p
  have hpq : p = q := by
    cases d₁ with
    | none =>
      cases d₂ with
      | none => exact absurd rfl hne
      | some c =>
        simp only [ldir] at h1 h2
        exact Prod.ext (by
          have := h2
          rw [h1] at this
          simpa using this) h1
    | some c₁ =>
      cases d₂ with
      | none =>
        simp only [ldir] at h1 h2
        exact Prod.ext (by
          have := h1
          rw [h2] at this
          simpa using this) h2
      | some c₂ =>
        have hc : c₁ ≠ c₂ := by
          intro hcc; apply hne; rw [hcc]
        simp only [ldir] at h1 h2
        have hsub : (c₁ - c₂) * (p.2 - q.2) = 0 := by
          calc
            (c₁ - c₂) * (p.2 - q.2) =
                (p.1 + c₁ * p.2) - (p.1 + c₂ * p.2) -
                  ((q.1 + c₁ * q.2) - (q.1 + c₂ * q.2)) := by ring
            _ = 0 := by rw [h1, h2]; ring
        have hdiff : c₁ - c₂ ≠ 0 := sub_ne_zero.mpr hc
        have h2eq : p.2 = q.2 := sub_eq_zero.mp ((mul_eq_zero.mp hsub).resolve_left hdiff)
        have h1eq : p.1 = q.1 := by
          rw [h2eq] at h1
          have : p.1 = q.1 := by
            -- h1 : p.1 + c₁*q.2 = q.1 + c₁*q.2
            exact add_right_cancel h1
          exact this
        exact Prod.ext h1eq h2eq
  have hxy' : x = y := by rw [← hx, ← hy, hpq]
  simpa [discrete] using hxy'

-- canonical pair representatives for binary kernel cosets of (1,b)

private def addZ (t : Nat) (b : F t) (p : F t × F t) : F t × F t :=
  (add1 t p.1, p.2 + b)

private theorem addZ_invol (t : Nat) (b : F t) (p : F t × F t) :
    addZ t b (addZ t b p) = p := by
  unfold addZ
  rw [add1_invol]
  have hb : b + b = 0 := by
    have h2 := one_add_one_F t
    calc b + b = (1 : F t) * b + 1 * b := by ring
      _ = (1 + 1) * b := by ring
      _ = 0 := by rw [h2, zero_mul]
  rw [add_assoc, hb, add_zero]

private def canonPairF (t : Nat) (ht : 1 ≤ t) (b : F t) (p : F t × F t) : F t × F t :=
  if canon1 t ht p.1 = p.1 then p else (canon1 t ht p.1, p.2 + b)

private theorem canonPairF_canonical (t : Nat) (ht : 1 ≤ t) (b : F t) (p : F t × F t) :
    canon1 t ht (canonPairF t ht b p).1 = (canonPairF t ht b p).1 := by
  unfold canonPairF
  by_cases h : canon1 t ht p.1 = p.1
  · simp [h]
  · simp [h, canon1_idem]

private theorem canonPairF_of_canonical (t : Nat) (ht : 1 ≤ t) (b : F t)
    (p : F t × F t) (h : canon1 t ht p.1 = p.1) :
    canonPairF t ht b p = p := by
  unfold canonPairF
  simp [h]

private theorem canonPairF_of_not (t : Nat) (ht : 1 ≤ t) (b : F t)
    (p : F t × F t) (h : canon1 t ht p.1 ≠ p.1) :
    canonPairF t ht b p = (canon1 t ht p.1, p.2 + b) := by
  unfold canonPairF
  simp [h]

private theorem canonPairF_translate (t : Nat) (ht : 1 ≤ t) (b : F t)
    (p : F t × F t) :
    canonPairF t ht b (addZ t b p) = canonPairF t ht b p := by
  by_cases h : canon1 t ht p.1 = p.1
  · have hnot : canon1 t ht (add1 t p.1) ≠ add1 t p.1 := by
      rw [canon1_inv t ht p.1, h]
      exact (add1_not_eq (t := t) p.1).symm
    rw [canonPairF_of_canonical t ht b p h,
        canonPairF_of_not t ht b (addZ t b p) hnot]
    dsimp [addZ]
    rw [canon1_inv t ht p.1, h]
    have hb : b + b = 0 := by
      have h2 := one_add_one_F t
      calc b + b = (1 : F t) * b + 1 * b := by ring
        _ = (1 + 1) * b := by ring
        _ = 0 := by rw [h2, zero_mul]
    rw [add_assoc, hb, add_zero]
  · have hcan : canon1 t ht p.1 = add1 t p.1 := by
      rcases canon1_eq_self_or_add1 t ht p.1 with h1 | h2
      · exact absurd h1 h
      · exact h2
    have hcanon' : canon1 t ht (add1 t p.1) = add1 t p.1 := by
      rw [canon1_inv t ht p.1, hcan]
    rw [canonPairF_of_not t ht b p h,
        canonPairF_of_canonical t ht b (addZ t b p) hcanon']
    dsimp [addZ]
    rw [hcan]

private theorem canonPairF_eq_iff (t : Nat) (ht : 1 ≤ t) (b : F t)
    (p q : F t × F t) :
    canonPairF t ht b p = canonPairF t ht b q ↔
      p = q ∨ p = addZ t b q ∨ q = addZ t b p := by
  constructor
  · intro heq
    by_cases hp : canon1 t ht p.1 = p.1
    · by_cases hq : canon1 t ht q.1 = q.1
      · rw [canonPairF_of_canonical t ht b p hp,
            canonPairF_of_canonical t ht b q hq] at heq
        exact Or.inl heq
      · rw [canonPairF_of_canonical t ht b p hp,
            canonPairF_of_not t ht b q hq] at heq
        have h1 : p.1 = canon1 t ht q.1 := congrArg Prod.fst heq
        have h2 : p.2 = q.2 + b := congrArg Prod.snd heq
        have hqcan : canon1 t ht q.1 = add1 t q.1 := by
          rcases canon1_eq_self_or_add1 t ht q.1 with h | h
          · exact absurd h hq
          · exact h
        have hp1 : p.1 = add1 t q.1 := h1.trans hqcan
        have hqeq : q = addZ t b p := by
          apply Prod.ext
          · dsimp [addZ]
            rw [hp1, add1_invol]
          · dsimp [addZ]
            rw [h2]
            have hb : b + b = 0 := by
              have h2c := one_add_one_F t
              calc b + b = (1 : F t) * b + 1 * b := by ring
                _ = (1 + 1) * b := by ring
                _ = 0 := by rw [h2c, zero_mul]
            rw [add_assoc, hb, add_zero]
        exact Or.inr (Or.inr hqeq)
    · by_cases hq : canon1 t ht q.1 = q.1
      · rw [canonPairF_of_not t ht b p hp,
            canonPairF_of_canonical t ht b q hq] at heq
        have h1 : canon1 t ht p.1 = q.1 := congrArg Prod.fst heq
        have h2 : p.2 + b = q.2 := congrArg Prod.snd heq
        have hpcan : canon1 t ht p.1 = add1 t p.1 := by
          rcases canon1_eq_self_or_add1 t ht p.1 with h | h
          · exact absurd h hp
          · exact h
        have hq1 : q.1 = add1 t p.1 := h1.symm.trans hpcan
        have hpeq : p = addZ t b q := by
          apply Prod.ext
          · dsimp [addZ]
            rw [hq1, add1_invol]
          · dsimp [addZ]
            have hb : b + b = 0 := by
              have h2c := one_add_one_F t
              calc b + b = (1 : F t) * b + 1 * b := by ring
                _ = (1 + 1) * b := by ring
                _ = 0 := by rw [h2c, zero_mul]
            have hp2 : p.2 = q.2 + b := by
              have : p.2 = p.2 + b + b := by rw [add_assoc, hb, add_zero]
              rw [h2] at this
              exact this
            exact hp2
        exact Or.inr (Or.inl hpeq)
      · rw [canonPairF_of_not t ht b p hp,
            canonPairF_of_not t ht b q hq] at heq
        have hcan : canon1 t ht p.1 = canon1 t ht q.1 := congrArg Prod.fst heq
        have h2 : p.2 + b = q.2 + b := congrArg Prod.snd heq
        have h2eq : p.2 = q.2 := add_right_cancel h2
        have hpcan : canon1 t ht p.1 = add1 t p.1 := by
          rcases canon1_eq_self_or_add1 t ht p.1 with h | h
          · exact absurd h hp
          · exact h
        have hqcan : canon1 t ht q.1 = add1 t q.1 := by
          rcases canon1_eq_self_or_add1 t ht q.1 with h | h
          · exact absurd h hq
          · exact h
        have h1eq : p.1 = q.1 := by
          have h : add1 t p.1 = add1 t q.1 := by
            calc add1 t p.1 = canon1 t ht p.1 := hpcan.symm
              _ = canon1 t ht q.1 := hcan
              _ = add1 t q.1 := hqcan
          exact add1_inj h
        exact Or.inl (Prod.ext h1eq h2eq)
  · intro h
    rcases h with rfl | hp | hq
    · rfl
    · rw [hp, canonPairF_translate]
    · rw [hq, canonPairF_translate]

private def eS (t : Nat) (ht : 1 ≤ t) : S t ht ≃ Fin (2 ^ (t - 1)) :=
  Fintype.equivFinOfCardEq (card_S t ht)

private def kernelEquiv (t : Nat) (ht : 1 ≤ t) :
    (Fin (2 ^ (t - 1)) × Fin (2 ^ t)) ≃ Fin (2 ^ (2 * t - 1)) := by
  apply Fintype.equivFinOfCardEq
  rw [Fintype.card_prod, Fintype.card_fin, Fintype.card_fin, ← Nat.pow_add]
  congr 1
  omega

private def rawKernel (t : Nat) (ht : 1 ≤ t) (b : F t) (p : F t × F t) :
    Fin (2 ^ (2 * t - 1)) :=
  kernelEquiv t ht
    (eS t ht ⟨(canonPairF t ht b p).1, canonPairF_canonical t ht b p⟩,
      eF t ht (canonPairF t ht b p).2)

private def kernelPart (t : Nat) (ht : 1 ≤ t) (b : F t) : TPart t :=
  partOf ht (2 ^ (2 * t - 1)) (rawKernel t ht b)

private theorem rawKernel_surjective (t : Nat) (ht : 1 ≤ t) (b : F t) :
    ∀ k : Fin (2 ^ (2 * t - 1)), ∃ p : F t × F t, rawKernel t ht b p = k := by
  intro k
  let pair := (kernelEquiv t ht).symm k
  let s : S t ht := (eS t ht).symm pair.1
  let y : F t := (eF t ht).symm pair.2
  let p : F t × F t := (s.1, y)
  have hcan : canon1 t ht s.1 = s.1 := s.2
  have hcp : canonPairF t ht b p = (s.1, y) := by
    dsimp [p]
    rw [canonPairF_of_canonical t ht b (s.1, y) hcan]
  refine ⟨p, ?_⟩
  have hs_eq :
      (⟨(canonPairF t ht b p).1, canonPairF_canonical t ht b p⟩ : S t ht) = s := by
    apply Subtype.ext
    exact congrArg Prod.fst hcp
  have hy_eq : (canonPairF t ht b p).2 = y := congrArg Prod.snd hcp
  have hpair_eq :
      (eS t ht ⟨(canonPairF t ht b p).1, canonPairF_canonical t ht b p⟩,
        eF t ht (canonPairF t ht b p).2) = (eS t ht s, eF t ht y) := by
    apply Prod.ext
    · rw [hs_eq]
    · rw [hy_eq]
  dsimp [rawKernel]
  rw [hpair_eq]
  dsimp [s, y]
  rw [Equiv.apply_symm_apply, Equiv.apply_symm_apply]
  exact Equiv.apply_symm_apply (kernelEquiv t ht) k

private theorem classCount_kernelPart (t : Nat) (ht : 1 ≤ t) (b : F t) :
    classCount (kernelPart t ht b) = 2 ^ (2 * t - 1) := by
  apply classCount_partOf ht _ ?_
  intro k
  exact rawKernel_surjective t ht b k

private theorem rawKernel_eq_iff (t : Nat) (ht : 1 ≤ t) (b : F t)
    (p q : F t × F t) :
    rawKernel t ht b p = rawKernel t ht b q ↔
      canonPairF t ht b p = canonPairF t ht b q := by
  constructor
  · intro h
    have hpair := (kernelEquiv t ht).injective h
    have hfst : eS t ht ⟨(canonPairF t ht b p).1, canonPairF_canonical t ht b p⟩ =
        eS t ht ⟨(canonPairF t ht b q).1, canonPairF_canonical t ht b q⟩ :=
      congrArg Prod.fst hpair
    have hsnd : eF t ht (canonPairF t ht b p).2 = eF t ht (canonPairF t ht b q).2 :=
      congrArg Prod.snd hpair
    have hfst_val : (canonPairF t ht b p).1 = (canonPairF t ht b q).1 :=
      congrArg Subtype.val ((eS t ht).injective hfst)
    have hsnd_val : (canonPairF t ht b p).2 = (canonPairF t ht b q).2 :=
      (eF t ht).injective hsnd
    exact Prod.ext hfst_val hsnd_val
  · intro h
    simp [rawKernel, h]

private theorem kernelPart_kernel_iff (t : Nat) (ht : 1 ≤ t) (b : F t)
    (p q : F t × F t) :
    kernelPart t ht b (pairEquiv t ht p) = kernelPart t ht b (pairEquiv t ht q) ↔
      p = q ∨ p = addZ t b q ∨ q = addZ t b p := by
  have h := (normalizeNat_kernel_iff
    (fun x : Fin (4 ^ t) => rawKernel t ht b ((pairEquiv t ht).symm x))
    (pairEquiv t ht p) (pairEquiv t ht q))
  have h' : (normalizeNat
      (fun x : Fin (4 ^ t) => rawKernel t ht b ((pairEquiv t ht).symm x))
      (pairEquiv t ht p) =
      normalizeNat
      (fun x : Fin (4 ^ t) => rawKernel t ht b ((pairEquiv t ht).symm x))
      (pairEquiv t ht q)) ↔ rawKernel t ht b p = rawKernel t ht b q := by
    rw [h]
    simp [Equiv.symm_apply_apply]
  have h2 : kernelPart t ht b (pairEquiv t ht p) = kernelPart t ht b (pairEquiv t ht q) ↔
      rawKernel t ht b p = rawKernel t ht b q := by
    simpa [kernelPart, partOf] using h'
  rw [h2, rawKernel_eq_iff, canonPairF_eq_iff]

private theorem ldir_addZ (t : Nat) (d : Option (F t)) (b : F t) (p : F t × F t) :
    ldir t d (addZ t b p) = ldir t d p + ldir t d (1, b) := by
  cases d with
  | none => simp [ldir, addZ]
  | some c => unfold ldir addZ add1; ring

private theorem meet_kernel_dir (t : Nat) (ht : 1 ≤ t) (d : Option (F t)) (b : F t)
    (hne : ldir t d (1, b) ≠ 0) :
    MeetDiscrete (partDir t ht d) (kernelPart t ht b) := by
  unfold MeetDiscrete Refines meet
  intro x y hxy
  have hpair := (normalizeNat_kernel_iff
    (fun z : Fin (4 ^ t) => (partDir t ht d z, kernelPart t ht b z)) x y).mp hxy
  have hd : partDir t ht d x = partDir t ht d y := congrArg Prod.fst hpair
  have hk : kernelPart t ht b x = kernelPart t ht b y := congrArg Prod.snd hpair
  let p := (pairEquiv t ht).symm x
  let q := (pairEquiv t ht).symm y
  have hx : pairEquiv t ht p = x := Equiv.apply_symm_apply _ _
  have hy : pairEquiv t ht q = y := Equiv.apply_symm_apply _ _
  have hld : ldir t d p = ldir t d q := by
    apply (partDir_kernel_iff t ht d p q).mp
    rw [hx, hy]; exact hd
  have hker := (kernelPart_kernel_iff t ht b p q).mp (by rw [hx, hy]; exact hk)
  have hpq : p = q := by
    rcases hker with h | hp | hq
    · exact h
    · have hl := ldir_addZ t d b q
      rw [hp] at hld
      rw [hl] at hld
      have hLzero : ldir t d (1, b) = 0 := by
        have hsub : ldir t d q + ldir t d (1, b) - ldir t d q = 0 := by
          rw [hld]; ring
        simpa using hsub
      exact absurd hLzero hne
    · have hl := ldir_addZ t d b p
      rw [hq] at hld
      rw [hl] at hld
      have hLzero : ldir t d (1, b) = 0 := by
        have hsub : ldir t d p + ldir t d (1, b) - ldir t d p = 0 := by
          rw [← hld]; ring
        simpa using hsub
      exact absurd hLzero hne
  have hxy' : x = y := by rw [← hx, ← hy, hpq]
  simpa [discrete] using hxy'

private theorem meet_kernel0 (t : Nat) (ht : 1 ≤ t) (b : F t) :
    MeetDiscrete (part0 t ht) (kernelPart t ht b) := by
  unfold MeetDiscrete Refines meet
  intro x y hxy
  have hpair := (normalizeNat_kernel_iff
    (fun z : Fin (4 ^ t) => (part0 t ht z, kernelPart t ht b z)) x y).mp hxy
  have h0 : part0 t ht x = part0 t ht y := congrArg Prod.fst hpair
  have hk : kernelPart t ht b x = kernelPart t ht b y := congrArg Prod.snd hpair
  let p := (pairEquiv t ht).symm x
  let q := (pairEquiv t ht).symm y
  have hx : pairEquiv t ht p = x := Equiv.apply_symm_apply _ _
  have hy : pairEquiv t ht q = y := Equiv.apply_symm_apply _ _
  have h0k : bitFunctional t ht p.1 = bitFunctional t ht q.1 := by
    apply (part0_kernel_iff t ht p q).mp
    rw [hx, hy]; exact h0
  have hker := (kernelPart_kernel_iff t ht b p q).mp (by rw [hx, hy]; exact hk)
  have hpq : p = q := by
    rcases hker with h | hp | hq
    · exact h
    · have hflip : bitFunctional t ht (q.1 + 1) = bitFunctional t ht q.1 := by
        have hp1 : p.1 = q.1 + 1 := by rw [hp]; rfl
        rw [hp1] at h0k
        exact h0k
      have hlin : bitFunctional t ht (q.1 + 1) =
          bitFunctional t ht q.1 + 1 := by
        rw [map_add, bitFunctional_one]
      rw [hlin] at hflip
      have hzero : (1 : ZMod 2) = 0 := by
        have h' := congrArg
          (fun z : ZMod 2 => z - bitFunctional t ht q.1) hflip
        simpa using h'
      exact absurd hzero one_ne_zero
    · have hflip : bitFunctional t ht (p.1 + 1) = bitFunctional t ht p.1 := by
        have hq1 : q.1 = p.1 + 1 := by rw [hq]; rfl
        rw [hq1] at h0k
        exact h0k.symm
      have hlin : bitFunctional t ht (p.1 + 1) =
          bitFunctional t ht p.1 + 1 := by
        rw [map_add, bitFunctional_one]
      rw [hlin] at hflip
      have hzero : (1 : ZMod 2) = 0 := by
        have h' := congrArg
          (fun z : ZMod 2 => z - bitFunctional t ht p.1) hflip
        simpa using h'
      exact absurd hzero one_ne_zero
  have hxy' : x = y := by rw [← hx, ← hy, hpq]
  simpa [discrete] using hxy'

private theorem meet_kernel_kernel (t : Nat) (ht : 1 ≤ t) (b₁ b₂ : F t)
    (hne : b₁ ≠ b₂) :
    MeetDiscrete (kernelPart t ht b₁) (kernelPart t ht b₂) := by
  unfold MeetDiscrete Refines meet
  intro x y hxy
  have hpair := (normalizeNat_kernel_iff
    (fun z : Fin (4 ^ t) => (kernelPart t ht b₁ z, kernelPart t ht b₂ z)) x y).mp hxy
  have h1p : kernelPart t ht b₁ x = kernelPart t ht b₁ y := congrArg Prod.fst hpair
  have h2p : kernelPart t ht b₂ x = kernelPart t ht b₂ y := congrArg Prod.snd hpair
  let p := (pairEquiv t ht).symm x
  let q := (pairEquiv t ht).symm y
  have hx : pairEquiv t ht p = x := Equiv.apply_symm_apply _ _
  have hy : pairEquiv t ht q = y := Equiv.apply_symm_apply _ _
  have h1 := (kernelPart_kernel_iff t ht b₁ p q).mp (by rw [hx, hy]; exact h1p)
  have h2 := (kernelPart_kernel_iff t ht b₂ p q).mp (by rw [hx, hy]; exact h2p)
  have hq1 : q = p ∨ q = addZ t b₁ p := by
    rcases h1 with h | hp | hq
    · exact Or.inl h.symm
    · exact Or.inr (by rw [hp, addZ_invol])
    · exact Or.inr hq
  have hq2 : q = p ∨ q = addZ t b₂ p := by
    rcases h2 with h | hp | hq
    · exact Or.inl h.symm
    · exact Or.inr (by rw [hp, addZ_invol])
    · exact Or.inr hq
  have hpq : p = q := by
    rcases hq1 with hq | hq1z
    · exact hq.symm
    · rcases hq2 with hq0 | hq2z
      · exact hq0.symm
      · have hz : addZ t b₁ p = addZ t b₂ p := hq1z.symm.trans hq2z
        have hsecond : p.2 + b₁ = p.2 + b₂ := congrArg Prod.snd hz
        have hb : b₁ = b₂ := add_left_cancel hsecond
        exact absurd hb hne
  have hxy' : x = y := by rw [← hx, ← hy, hpq]
  simpa [discrete] using hxy'


private noncomputable def optionEquivFin (t : Nat) (ht : 1 ≤ t) :
    Option (F t) ≃ Fin (2 ^ t + 1) :=
  Fintype.equivFinOfCardEq (by rw [Fintype.card_option, card_F t ht])

private noncomputable def dirIndex {m : Nat} (t : Nat) (ht : 1 ≤ t) (hm : m ≤ 2 ^ t)
    (v : Fin m) : Option (F t) :=
  (optionEquivFin t ht).symm
    ⟨v.val, Nat.lt_of_lt_of_le v.isLt (by omega)⟩

private theorem dirIndex_injective {m : Nat} (t : Nat) (ht : 1 ≤ t) (hm : m ≤ 2 ^ t) :
    Function.Injective (dirIndex t ht hm) := by
  intro v w h
  have hv := (optionEquivFin t ht).symm.injective h
  have hval : v.val = w.val :=
    congrArg (fun z : Fin (2 ^ t + 1) => z.val) hv
  exact Fin.ext hval

private theorem ldir_zero_unique (t : Nat) (d : Option (F t)) {b₁ b₂ : F t}
    (h1 : ldir t d (1, b₁) = 0) (h2 : ldir t d (1, b₂) = 0) : b₁ = b₂ := by
  cases d with
  | none =>
    simp [ldir] at h1 h2
    exact h1.trans h2.symm
  | some c =>
    simp only [ldir, Prod.fst, Prod.snd, mul_one] at h1 h2
    have hsub : c * (b₁ - b₂) = 0 := by
      calc c * (b₁ - b₂) = (1 + c * b₁) - (1 + c * b₂) := by ring
        _ = 0 := by rw [h1, h2]; ring
    have hc : c ≠ 0 := by
      intro hc
      rw [hc] at h1
      simp at h1
    exact sub_eq_zero.mp ((mul_eq_zero.mp hsub).resolve_left hc)

private theorem exists_bAssign {m t : Nat} (ht : 1 ≤ t) (x2 : Fin m → Nat)
    (hle : ∀ v, x2 v ≤ 2) (dir : Fin m → Option (F t)) (hm : m ≤ 2 ^ t) :
    ∃ bOf : {v : Fin m // x2 v = 2} → F t,
      Function.Injective bOf ∧
      ∀ (v : Fin m) (hv : x2 v = 2) (u : Fin m), x2 u = 1 →
        ldir t (dir u) (1, bOf ⟨v, hv⟩) ≠ 0 := by
  classical
  let halfVerts : Finset (Fin m) := Finset.univ.filter (fun v => x2 v = 1)
  let v1Verts : Finset (Fin m) := Finset.univ.filter (fun v => x2 v = 2)
  let bad : Finset (F t) := Finset.univ.filter
    (fun b => ∃ u ∈ halfVerts, ldir t (dir u) (1, b) = 0)
  have hbad_le : bad.card ≤ halfVerts.card := by
    let witness : {b : F t // b ∈ bad} → {u : Fin m // u ∈ halfVerts} := fun b =>
      let hex : ∃ u ∈ halfVerts, ldir t (dir u) (1, b.1) = 0 := by
        have hmem := Finset.mem_filter.mp b.2
        exact hmem.2
      ⟨Classical.choose hex, (Classical.choose_spec hex).1⟩
    have hw_spec : ∀ b : {b : F t // b ∈ bad},
        (witness b).1 ∈ halfVerts ∧
        ldir t (dir (witness b).1) (1, b.1) = 0 := by
      intro b
      dsimp [witness]
      exact Classical.choose_spec (Finset.mem_filter.mp b.2).2
    have hw_inj : Function.Injective witness := by
      intro b₁ b₂ hEq
      have hb1prop : ldir t (dir (witness b₁).1) (1, b₁.1) = 0 := (hw_spec b₁).2
      have hb2prop : ldir t (dir (witness b₂).1) (1, b₂.1) = 0 := (hw_spec b₂).2
      have hu : (witness b₁).1 = (witness b₂).1 :=
        congrArg (fun z : {u : Fin m // u ∈ halfVerts} => z.1) hEq
      have h1' : ldir t (dir (witness b₂).1) (1, b₁.1) = 0 := by
        rw [← hu]; exact hb1prop
      have hbeq : b₁.1 = b₂.1 := ldir_zero_unique t (dir (witness b₂).1) h1' hb2prop
      exact Subtype.ext hbeq
    have hcard := Fintype.card_le_of_injective witness hw_inj
    simpa [Fintype.card_coe] using hcard
  have hdisj : Disjoint v1Verts halfVerts := by
    rw [Finset.disjoint_left]
    intro v hv1 hvh
    simp only [v1Verts, halfVerts, Finset.mem_filter, Finset.mem_univ, true_and] at hv1 hvh
    omega
  have hcount : v1Verts.card + bad.card ≤ 2 ^ t := by
    have h1 : v1Verts.card + halfVerts.card = (v1Verts ∪ halfVerts).card :=
      (Finset.card_union_of_disjoint hdisj).symm
    have h2 : (v1Verts ∪ halfVerts).card ≤ m := by
      have := Finset.card_le_univ (v1Verts ∪ halfVerts)
      simpa using this
    omega
  have hcomp_card : (Finset.univ \ bad).card = 2 ^ t - bad.card := by
    have hcardF : (Finset.univ : Finset (F t)).card = 2 ^ t := by
      simp [card_F t ht]
    have hsub : bad ⊆ Finset.univ := Finset.subset_univ _
    rw [Finset.card_sdiff_of_subset hsub, hcardF]
  have hleB : v1Verts.card ≤ (Finset.univ \ bad).card := by
    rw [hcomp_card]
    omega
  obtain ⟨B, hBsub, hBcard⟩ := Finset.exists_subset_card_eq hleB
  let eB : {v : Fin m // v ∈ v1Verts} ≃ {b : F t // b ∈ B} := by
    apply Fintype.equivOfCardEq
    rw [Fintype.card_coe, Fintype.card_coe, hBcard]
  let bOf : {v : Fin m // x2 v = 2} → F t := fun v =>
    let hv : v.1 ∈ v1Verts := by
      simp [v1Verts, v.2]
    (eB ⟨v.1, hv⟩).1
  have hbOf_inj : Function.Injective bOf := by
    intro v1 v2 hEq
    have hv1 : v1.1 ∈ v1Verts := by simp [v1Verts, v1.2]
    have hv2 : v2.1 ∈ v1Verts := by simp [v1Verts, v2.2]
    have hEq' : (eB ⟨v1.1, hv1⟩).1 = (eB ⟨v2.1, hv2⟩).1 := hEq
    have hsub : eB ⟨v1.1, hv1⟩ = eB ⟨v2.1, hv2⟩ := Subtype.ext hEq'
    have hin := eB.injective hsub
    have hval : v1.1 = v2.1 :=
      congrArg (fun z : {v : Fin m // v ∈ v1Verts} => z.1) hin
    exact Subtype.ext hval
  refine ⟨bOf, hbOf_inj, ?_⟩
  intro v hv u hu
  intro hzero
  have hb_mem_B : bOf ⟨v, hv⟩ ∈ B := by
    dsimp [bOf]
    let hmem : (⟨v, by simp [v1Verts, hv]⟩ : {v : Fin m // v ∈ v1Verts}) ∈
        (Finset.univ : Finset {v : Fin m // v ∈ v1Verts}) := Finset.mem_univ _
    exact (eB _).2
  have hb_sub : bOf ⟨v, hv⟩ ∈ Finset.univ \ bad := hBsub hb_mem_B
  have hb_not_bad : bOf ⟨v, hv⟩ ∉ bad := (Finset.mem_sdiff.mp hb_sub).2
  apply hb_not_bad
  simp only [bad, Finset.mem_filter, Finset.mem_univ, true_and]
  refine ⟨u, ?_, hzero⟩
  simp [halfVerts, hu]


def CFValue {m : Nat} (G : JointGraph m) (w : Fin m → Nat) (t k : Nat) : Prop :=
  (∃ p : Fin m → TPart t,
      JointFeasible G t p ∧ (∀ v, 2 ≤ classCount (p v)) ∧
      weightedCeilCost w t p = k) ∧
  (∀ p : Fin m → TPart t, JointFeasible G t p →
      (∀ v, 2 ≤ classCount (p v)) → k ≤ weightedCeilCost w t p)

private theorem sumV_eq_sum {m : Nat} (f : Fin m → Nat) :
    sumV f = ∑ v : Fin m, f v := by
  unfold sumV
  rw [← List.sum_toFinset f (List.nodup_finRange m)]
  have hto : (List.finRange m).toFinset = Finset.univ := by
    ext v
    simp only [List.mem_toFinset, Finset.mem_univ, iff_true]
    exact List.mem_finRange v
  rw [hto]

private theorem weightedCeilCost_eq_sum_real {m t : Nat} (w : Fin m → Nat)
    (p : Fin m → TPart t) :
    ((weightedCeilCost w t p : Nat) : ℝ) =
      ∑ v : Fin m, (w v : ℝ) * (ceilLog2 (classCount (p v)) : ℝ) := by
  unfold weightedCeilCost
  rw [sumV_eq_sum]
  push_cast
  rfl

private theorem halfCoverCost_eq_sum_real {m : Nat} (w x2 : Fin m → Nat) :
    ((halfCoverCost w x2 : Nat) : ℝ) =
      ∑ v : Fin m, (w v : ℝ) * (x2 v : ℝ) := by
  unfold halfCoverCost
  rw [sumV_eq_sum]
  push_cast
  rfl

private theorem exists_optimal_half_cover_local {m : Nat} (G : JointGraph m)
    (w : Fin m → Nat) :
    ∃ x2 : Fin m → Nat, HalfIntegralCover G x2 ∧
      ∀ y2 : Fin m → Nat, HalfIntegralCover G y2 →
        halfCoverCost w x2 ≤ halfCoverCost w y2 := by
  classical
  let P : Nat → Prop := fun n =>
    ∃ x2 : Fin m → Nat, HalfIntegralCover G x2 ∧ halfCoverCost w x2 = n
  have hP : ∃ n, P n := by
    refine ⟨halfCoverCost w (fun _ => 2), ?_⟩
    refine ⟨fun _ => 2, ?_, rfl⟩
    constructor
    · intro v; norm_num
    · intro e he; norm_num
  let n0 := Nat.find hP
  obtain ⟨x2, hcov, hcost⟩ := Nat.find_spec hP
  refine ⟨x2, hcov, ?_⟩
  intro y2 hy2
  have hyP : P (halfCoverCost w y2) := ⟨y2, hy2, rfl⟩
  have hle : n0 ≤ halfCoverCost w y2 := Nat.find_le hyP
  omega

private theorem ceilLog2_ge_one_of_classCount_ge_two {n : Nat} (h : 2 ≤ n) :
    1 ≤ ceilLog2 n := by
  have hs := ceilLog2_spec n
  by_contra hlt
  have h0 : ceilLog2 n = 0 := by omega
  rw [h0] at hs
  simp at hs
  omega

private theorem constants_forbidden_lower_bound {m t : Nat} (ht : 1 ≤ t)
    (G : JointGraph m) (w : Fin m → Nat)
    (x2 : Fin m → Nat) (hcov : HalfIntegralCover G x2)
    (hopt : ∀ y2 : Fin m → Nat, HalfIntegralCover G y2 →
      halfCoverCost w x2 ≤ halfCoverCost w y2)
    (p : Fin m → TPart t) (hf : JointFeasible G t p)
    (hnonconst : ∀ v, 2 ≤ classCount (p v)) :
    (∑ v : Fin m, w v) + (t - 1) * halfCoverCost w x2 ≤
      weightedCeilCost w t p := by
  classical
  let W : Nat := ∑ v : Fin m, w v
  let c : Fin m → Nat := fun v => ceilLog2 (classCount (p v))
  have hc1 : ∀ v, 1 ≤ c v := by
    intro v
    exact ceilLog2_ge_one_of_classCount_ge_two (hnonconst v)
  have hWle : W ≤ weightedCeilCost w t p := by
    unfold weightedCeilCost
    rw [sumV_eq_sum]
    apply Finset.sum_le_sum
    intro v hv
    have h1 := hc1 v
    calc
      w v = w v * 1 := by ring
      _ ≤ w v * ceilLog2 (classCount (p v)) :=
        Nat.mul_le_mul_left (w v) h1
  by_cases ht1 : t = 1
  · subst t
    simpa [W] using hWle
  · have ht2 : 2 ≤ t := by omega
    have hedge : ∀ e ∈ G, 2 * t ≤ c e.1 + c e.2 := by
      intro e he
      exact edge_bits_lower_bound (t := t) (p := p e.1) (q := p e.2) (hf e he)
    let D : ℝ := 2 * ((t : ℝ) - 1)
    have htR : (2 : ℝ) ≤ (t : ℝ) := by exact_mod_cast ht2
    have hDpos : 0 < D := by dsimp [D]; nlinarith
    let y : Fin m → ℝ := fun v => min (1 : ℝ) (((c v : ℝ) - 1) / D)
    have hybox : ∀ v, 0 ≤ y v ∧ y v ≤ 1 := by
      intro v
      have hc := hc1 v
      have h1 : (1 : ℝ) ≤ (c v : ℝ) := by exact_mod_cast hc
      have hraw0 : 0 ≤ ((c v : ℝ) - 1) / D :=
        div_nonneg (by linarith) hDpos.le
      constructor
      · exact le_min zero_le_one hraw0
      · exact min_le_left _ _
    have hyedge : ∀ e ∈ G, (1 : ℝ) ≤ y e.1 + y e.2 := by
      intro e he
      have hege := hedge e he
      let A : ℝ := ((c e.1 : ℝ) - 1) / D
      let B : ℝ := ((c e.2 : ℝ) - 1) / D
      have hA0 : 0 ≤ A := by
        have hc := hc1 e.1
        have h1 : (1 : ℝ) ≤ (c e.1 : ℝ) := by exact_mod_cast hc
        dsimp [A]; exact div_nonneg (by linarith) hDpos.le
      have hB0 : 0 ≤ B := by
        have hc := hc1 e.2
        have h1 : (1 : ℝ) ≤ (c e.2 : ℝ) := by exact_mod_cast hc
        dsimp [B]; exact div_nonneg (by linarith) hDpos.le
      have hAB : (1 : ℝ) ≤ A + B := by
        have hcast : 2 * (t : ℝ) ≤ (c e.1 : ℝ) + (c e.2 : ℝ) := by
          exact_mod_cast hege
        have hnum : D ≤ ((c e.1 : ℝ) - 1) + ((c e.2 : ℝ) - 1) := by
          dsimp [D]; linarith
        dsimp [A, B]
        rw [← add_div, le_div_iff₀ hDpos]
        simpa using hnum
      have hmin : min (1 : ℝ) A + min (1 : ℝ) B ≥ 1 := by
        by_cases hA : A ≤ 1
        · by_cases hB : B ≤ 1
          · simp [min_eq_right hA, min_eq_right hB]; linarith
          · have hB1 : 1 ≤ B := le_of_lt (lt_of_not_ge hB)
            simp [min_eq_right hA, min_eq_left hB1]; linarith
        · have hA1 : 1 ≤ A := le_of_lt (lt_of_not_ge hA)
          simp [min_eq_left hA1]; linarith
      simpa [y, A, B] using hmin
    have hyP : y ∈ Polytope G := ⟨hybox, hyedge⟩
    obtain ⟨x2', hcov', hround⟩ := fractional_half_integral_rounding G w y hyP
    have hround' : ((∑ v : Fin m, (w v : ℝ) * (x2' v : ℝ)) / 2) ≤
        ∑ v : Fin m, (w v : ℝ) * y v := by
      simpa [obj] using hround
    have hy_raw : (∑ v : Fin m, (w v : ℝ) * y v) ≤
        ∑ v : Fin m, (w v : ℝ) * (((c v : ℝ) - 1) / D) := by
      apply Finset.sum_le_sum
      intro v hv
      have hmin := min_le_right (1 : ℝ) (((c v : ℝ) - 1) / D)
      have hw0 : (0 : ℝ) ≤ (w v : ℝ) := Nat.cast_nonneg _
      exact mul_le_mul_of_nonneg_left hmin hw0
    have hraw_sum :
        (∑ v : Fin m, (w v : ℝ) * (((c v : ℝ) - 1) / D)) =
          ((∑ v : Fin m, (w v : ℝ) * (c v : ℝ)) -
            (∑ v : Fin m, (w v : ℝ))) / D := by
      calc
        ∑ v : Fin m, (w v : ℝ) * (((c v : ℝ) - 1) / D)
            = ∑ v : Fin m,
                (((w v : ℝ) * (c v : ℝ) - (w v : ℝ)) / D) := by
              apply Finset.sum_congr rfl
              intro v hv
              field_simp [ne_of_gt hDpos]
        _ = (∑ v : Fin m, ((w v : ℝ) * (c v : ℝ) - (w v : ℝ))) / D := by
              rw [Finset.sum_div]
        _ = ((∑ v : Fin m, (w v : ℝ) * (c v : ℝ)) -
              (∑ v : Fin m, (w v : ℝ))) / D := by
              rw [Finset.sum_sub_distrib]
    have hcombine : ((∑ v : Fin m, (w v : ℝ) * (x2' v : ℝ)) / 2) ≤
        ((∑ v : Fin m, (w v : ℝ) * (c v : ℝ)) -
          (∑ v : Fin m, (w v : ℝ))) / D := by
      exact le_trans hround' (le_trans hy_raw (le_of_eq hraw_sum))
    have hhalfcast : ((halfCoverCost w x2' : Nat) : ℝ) =
        ∑ v : Fin m, (w v : ℝ) * (x2' v : ℝ) := halfCoverCost_eq_sum_real w x2'
    have hweightcast : ((weightedCeilCost w t p : Nat) : ℝ) =
        ∑ v : Fin m, (w v : ℝ) * (c v : ℝ) := by
      simpa [c] using weightedCeilCost_eq_sum_real w p
    have hWcast : (W : ℝ) = ∑ v : Fin m, (w v : ℝ) := by
      dsimp [W]; push_cast; rfl
    have hmult := mul_le_mul_of_nonneg_left hcombine hDpos.le
    have hleft : D * ((∑ v : Fin m, (w v : ℝ) * (x2' v : ℝ)) / 2) =
        ((t : ℝ) - 1) * (∑ v : Fin m, (w v : ℝ) * (x2' v : ℝ)) := by
      dsimp [D]; ring
    have hright : D * (((∑ v : Fin m, (w v : ℝ) * (c v : ℝ)) -
          (∑ v : Fin m, (w v : ℝ))) / D) =
        (∑ v : Fin m, (w v : ℝ) * (c v : ℝ)) -
          (∑ v : Fin m, (w v : ℝ)) := by
      field_simp [ne_of_gt hDpos]
    rw [hleft, hright] at hmult
    have hkey : ((t : ℝ) - 1) * ((halfCoverCost w x2' : Nat) : ℝ) ≤
        (weightedCeilCost w t p : Nat) - (W : ℝ) := by
      rw [hhalfcast, hweightcast, hWcast]
      exact hmult
    have hopt' := hopt x2' hcov'
    have hoptR : ((halfCoverCost w x2 : Nat) : ℝ) ≤
        ((halfCoverCost w x2' : Nat) : ℝ) := by exact_mod_cast hopt'
    have htminus : (((t - 1 : Nat) : ℝ)) = (t : ℝ) - 1 := by
      rw [Nat.cast_sub (by omega : 1 ≤ t)]
      norm_num
    have hkey2 : ((t - 1 : Nat) : ℝ) * ((halfCoverCost w x2 : Nat) : ℝ) ≤
        (weightedCeilCost w t p : Nat) - (W : ℝ) := by
      calc
        ((t - 1 : Nat) : ℝ) * ((halfCoverCost w x2 : Nat) : ℝ)
            ≤ ((t - 1 : Nat) : ℝ) * ((halfCoverCost w x2' : Nat) : ℝ) :=
              mul_le_mul_of_nonneg_left hoptR (Nat.cast_nonneg _)
        _ = ((t : ℝ) - 1) * ((halfCoverCost w x2' : Nat) : ℝ) := by rw [htminus]
        _ ≤ (weightedCeilCost w t p : Nat) - (W : ℝ) := hkey
    have hreal : ((W + (t - 1) * halfCoverCost w x2 : Nat) : ℝ) ≤
        (weightedCeilCost w t p : Nat) := by
      have htarget : ((W + (t - 1) * halfCoverCost w x2 : Nat) : ℝ) =
          (W : ℝ) + ((t - 1 : Nat) : ℝ) * ((halfCoverCost w x2 : Nat) : ℝ) := by
        push_cast; rfl
      rw [htarget]
      linarith
    exact_mod_cast hreal


/-- General constants-forbidden weighted ceiling-bit theorem for all finite simple
graphs on the uniform sufficient range `m ≤ 2^t` (in particular every
`t ≥ ceilLog2 m`).  It chooses an optimal half-integral cover internally and
constructs actual partitions using the fixed functional, all-`t` projective
directions over `GF(2^t)`, and binary kernel-coset partitions avoiding those
directions. -/
theorem constants_forbidden_general {m t : Nat} (ht : 1 ≤ t)
    (G : JointGraph m) (hsimple : ∀ e ∈ G, e.1 ≠ e.2)
    (hm : m ≤ 2 ^ t) (w : Fin m → Nat) :
    ∃ x2 : Fin m → Nat, HalfIntegralCover G x2 ∧
      (∀ y2 : Fin m → Nat, HalfIntegralCover G y2 →
        halfCoverCost w x2 ≤ halfCoverCost w y2) ∧
      CFValue G w t ((∑ v : Fin m, w v) + (t - 1) * halfCoverCost w x2) := by
  classical
  obtain ⟨x2, hcov, hopt⟩ := exists_optimal_half_cover_local G w
  let dir : Fin m → Option (F t) := dirIndex t ht hm
  have hdirInj : Function.Injective dir := dirIndex_injective t ht hm
  obtain ⟨bOf, hbInj, hbAvoid⟩ := exists_bAssign ht x2 hcov.1 dir hm
  let p : Fin m → TPart t := fun v =>
    if h0 : x2 v = 0 then part0 t ht
    else if h1 : x2 v = 1 then partDir t ht (dir v)
    else if h2 : x2 v = 2 then kernelPart t ht (bOf ⟨v, h2⟩)
    else part0 t ht
  have hp_zero : ∀ v, x2 v = 0 → p v = part0 t ht := by
    intro v h; simp [p, h]
  have hp_one : ∀ v, x2 v = 1 → p v = partDir t ht (dir v) := by
    intro v h
    have h0 : x2 v ≠ 0 := by omega
    simp [p, h0, h]
  have hp_two : ∀ (v : Fin m) (h : x2 v = 2), p v = kernelPart t ht (bOf ⟨v, h⟩) := by
    intro v h
    have h0 : x2 v ≠ 0 := by omega
    have h1 : x2 v ≠ 1 := by omega
    simp [p, h0, h1, h]
  have hnonconst : ∀ v, 2 ≤ classCount (p v) := by
    intro v
    have hv := hcov.1 v
    have hcases : x2 v = 0 ∨ x2 v = 1 ∨ x2 v = 2 := by omega
    rcases hcases with h | h | h
    · rw [hp_zero v h, classCount_part0]
    · rw [hp_one v h, classCount_partDir]
      have := Nat.pow_le_pow_right (by decide : 1 ≤ 2) ht
      simpa using this
    · rw [hp_two v h, classCount_kernelPart]
      have hexp : 1 ≤ 2 * t - 1 := by omega
      have := Nat.pow_le_pow_right (by decide : 1 ≤ 2) hexp
      simpa using this
  have hfeas : JointFeasible G t p := by
    intro e he
    have hsum := hcov.2 e he
    have hu_le := hcov.1 e.1
    have hv_le := hcov.1 e.2
    have hne := hsimple e he
    have hcu : x2 e.1 = 0 ∨ x2 e.1 = 1 ∨ x2 e.1 = 2 := by omega
    have hcv : x2 e.2 = 0 ∨ x2 e.2 = 1 ∨ x2 e.2 = 2 := by omega
    rcases hcu with h0u | h1u | h2u <;> rcases hcv with h0v | h1v | h2v
    · omega
    · omega
    · -- (0,2)
      rw [hp_zero e.1 h0u, hp_two e.2 h2v]
      exact meet_kernel0 t ht (bOf ⟨e.2, h2v⟩)
    · omega
    · -- (1,1)
      rw [hp_one e.1 h1u, hp_one e.2 h1v]
      apply partDir_pairwise t ht
      intro hd
      apply hne
      exact hdirInj hd
    · -- (1,2)
      rw [hp_one e.1 h1u, hp_two e.2 h2v]
      apply meet_kernel_dir t ht (dir e.1) (bOf ⟨e.2, h2v⟩)
      exact hbAvoid e.2 h2v e.1 h1u
    · -- (2,0)
      rw [hp_two e.1 h2u, hp_zero e.2 h0v]
      exact meetDiscrete_symm (meet_kernel0 t ht (bOf ⟨e.1, h2u⟩))
    · -- (2,1)
      rw [hp_two e.1 h2u, hp_one e.2 h1v]
      exact meetDiscrete_symm
        (meet_kernel_dir t ht (dir e.2) (bOf ⟨e.1, h2u⟩)
          (hbAvoid e.1 h2u e.2 h1v))
    · -- (2,2)
      rw [hp_two e.1 h2u, hp_two e.2 h2v]
      apply meet_kernel_kernel t ht
      intro hb
      have hbij := hbInj hb
      have huv : e.1 = e.2 := congrArg Subtype.val hbij
      exact hne huv
  have hbits : ∀ v, ceilLog2 (classCount (p v)) = 1 + (t - 1) * x2 v := by
    intro v
    have hv := hcov.1 v
    have hcases : x2 v = 0 ∨ x2 v = 1 ∨ x2 v = 2 := by omega
    rcases hcases with h | h | h
    · rw [hp_zero v h, classCount_part0, h]
      have htwo : ceilLog2 2 = 1 := by decide
      rw [htwo]
      simp
    · rw [hp_one v h, classCount_partDir, HypergraphCollapse.ceilLog2_two_pow, h]
      omega
    · rw [hp_two v h, classCount_kernelPart, HypergraphCollapse.ceilLog2_two_pow, h]
      omega
  have hcost : weightedCeilCost w t p =
      (∑ v : Fin m, w v) + (t - 1) * halfCoverCost w x2 := by
    unfold weightedCeilCost
    rw [sumV_eq_sum]
    calc
      ∑ v : Fin m, w v * ceilLog2 (classCount (p v))
          = ∑ v : Fin m, w v * (1 + (t - 1) * x2 v) := by
            apply Finset.sum_congr rfl
            intro v hv
            rw [hbits v]
      _ = ∑ v : Fin m, (w v + (t - 1) * (w v * x2 v)) := by
            apply Finset.sum_congr rfl
            intro v hv
            ring
      _ = (∑ v : Fin m, w v) + (t - 1) * (∑ v : Fin m, w v * x2 v) := by
            rw [Finset.sum_add_distrib, Finset.mul_sum]
      _ = (∑ v : Fin m, w v) + (t - 1) * halfCoverCost w x2 := by
            rw [halfCoverCost, sumV_eq_sum]
  refine ⟨x2, hcov, hopt, ?_⟩
  constructor
  · exact ⟨p, hfeas, hnonconst, hcost⟩
  · intro q hfq hnonq
    exact constants_forbidden_lower_bound ht G w x2 hcov hopt q hfq hnonq

/-- Uniform threshold form: every finite simple graph on `m` vertices attains
the exact constants-forbidden weighted ceiling law once
`ceilLog2 m ≤ t`. -/
theorem constants_forbidden_uniform_threshold {m t : Nat} (ht : 1 ≤ t)
    (G : JointGraph m) (hsimple : ∀ e ∈ G, e.1 ≠ e.2)
    (hth : ceilLog2 m ≤ t) (w : Fin m → Nat) :
    ∃ x2 : Fin m → Nat, HalfIntegralCover G x2 ∧
      (∀ y2 : Fin m → Nat, HalfIntegralCover G y2 →
        halfCoverCost w x2 ≤ halfCoverCost w y2) ∧
      CFValue G w t ((∑ v : Fin m, w v) + (t - 1) * halfCoverCost w x2) := by
  have hm : m ≤ 2 ^ t := by
    have h1 : m ≤ 2 ^ ceilLog2 m := ceilLog2_spec m
    exact le_trans h1 (Nat.pow_le_pow_right (by decide : 1 ≤ 2) hth)
  exact constants_forbidden_general ht G hsimple hm w

end
end ConstantsForbiddenGeneral
end NecessaryOrganizationMathlib
