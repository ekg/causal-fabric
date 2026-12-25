import Mathlib
import NecessaryOrganization.JointEncoding
import NecessaryOrganization.ConstantsForbidden

namespace NecessaryOrganizationMathlib
namespace HalfIntegral

open NecessaryOrganization
open Partition Network Graph Gstar JointEncoding ConstantsForbidden

noncomputable section

def Polytope {m : Nat} (G : JointGraph m) : Set (Fin m → ℝ) :=
  { x | (∀ v, 0 ≤ x v ∧ x v ≤ 1) ∧
        ∀ e ∈ G, (1 : ℝ) ≤ x e.1 + x e.2 }

private theorem polytope_nonempty {m : Nat} (G : JointGraph m) :
    (Polytope G).Nonempty := by
  refine ⟨fun _ => 1, ?_⟩
  constructor
  · intro v; norm_num
  · intro e _; norm_num

private theorem polytope_convex {m : Nat} (G : JointGraph m) :
    Convex ℝ (Polytope G) := by
  intro x hx y hy a b ha hb hab
  constructor
  · intro v
    have hx0 := (hx.1 v).1
    have hx1 := (hx.1 v).2
    have hy0 := (hy.1 v).1
    have hy1 := (hy.1 v).2
    constructor
    · simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
      nlinarith
    · simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
      nlinarith
  · intro e he
    have hxe := hx.2 e he
    have hye := hy.2 e he
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    nlinarith

private theorem polytope_closed {m : Nat} (G : JointGraph m) :
    IsClosed (Polytope G) := by
  have hbox : IsClosed (Set.univ.pi fun _ : Fin m => Set.Icc (0 : ℝ) 1) := by
    apply isClosed_set_pi
    intro i _
    exact isClosed_Icc
  have hcons : IsClosed { x : Fin m → ℝ | ∀ e ∈ G, (1 : ℝ) ≤ x e.1 + x e.2 } := by
    induction G with
    | nil =>
      have : { x : Fin m → ℝ | ∀ e ∈ ([] : List (Fin m × Fin m)),
          (1 : ℝ) ≤ x e.1 + x e.2 } = Set.univ := by
        ext x; simp
      rw [this]; exact isClosed_univ
    | cons e es ih =>
      have hsingle : IsClosed { x : Fin m → ℝ | (1 : ℝ) ≤ x e.1 + x e.2 } := by
        have hc : Continuous fun x : Fin m → ℝ => x e.1 + x e.2 :=
          (continuous_apply e.1).add (continuous_apply e.2)
        exact isClosed_le continuous_const hc
      have heq : { x : Fin m → ℝ | ∀ e' ∈ e :: es, (1 : ℝ) ≤ x e'.1 + x e'.2 } =
          { x : Fin m → ℝ | (1 : ℝ) ≤ x e.1 + x e.2 } ∩
            { x : Fin m → ℝ | ∀ e' ∈ es, (1 : ℝ) ≤ x e'.1 + x e'.2 } := by
        ext x; simp
      rw [heq]
      exact hsingle.inter ih
  have heq : Polytope G =
      (Set.univ.pi fun _ : Fin m => Set.Icc (0 : ℝ) 1) ∩
        { x : Fin m → ℝ | ∀ e ∈ G, (1 : ℝ) ≤ x e.1 + x e.2 } := by
    ext x
    constructor
    · intro h
      refine ⟨?_, h.2⟩
      intro i _
      exact h.1 i
    · intro h
      exact ⟨fun i => (Set.mem_univ_pi.mp h.1) i, h.2⟩
  rw [heq]
  exact hbox.inter hcons

private theorem polytope_compact {m : Nat} (G : JointGraph m) :
    IsCompact (Polytope G) := by
  have hbox : IsCompact (Set.univ.pi fun _ : Fin m => Set.Icc (0 : ℝ) 1) := by
    exact isCompact_univ_pi fun _ => isCompact_Icc
  refine IsCompact.of_isClosed_subset hbox (polytope_closed G) ?_
  intro x hx
  intro i _
  exact hx.1 i

private theorem exists_pos_lt_list (l : List ℝ) (h : ∀ a ∈ l, (0 : ℝ) < a) :
    ∃ ε : ℝ, 0 < ε ∧ ∀ a ∈ l, ε < a := by
  induction l with
  | nil => exact ⟨1, by norm_num, by simp⟩
  | cons a as ih =>
    have ha : 0 < a := h a (by simp)
    rcases ih (fun b hb => h b (by simp [hb])) with ⟨ε, hεpos, hεlt⟩
    refine ⟨min a ε / 2, ?_, ?_⟩
    · have hmin : 0 < min a ε := lt_min ha hεpos
      linarith
    · intro b hb
      simp only [List.mem_cons] at hb
      rcases hb with hba | hb'
      · have hle : min a ε ≤ a := min_le_left _ _
        have hminpos : 0 < min a ε := lt_min ha hεpos
        have : min a ε / 2 < a := by linarith
        simpa [hba] using this
      · have hle : min a ε ≤ ε := min_le_right _ _
        have hminpos : 0 < min a ε := lt_min ha hεpos
        have : min a ε / 2 < ε := by linarith
        exact lt_trans this (hεlt b hb')

theorem extreme_point_half_integral {m : Nat} {G : JointGraph m}
    {x : Fin m → ℝ} (hxP : x ∈ Polytope G)
    (hxext : x ∈ Set.extremePoints ℝ (Polytope G)) :
    ∀ v : Fin m, x v = 0 ∨ x v = 1 ∨ x v = (1 / 2 : ℝ) := by
  classical
  by_contra hnv
  push_neg at hnv
  rcases hnv with ⟨v, hv0, hv1, hvhalf⟩
  have hvbox := hxP.1 v
  have hv0sym : (0 : ℝ) ≠ x v := Ne.symm hv0
  have hvpos : 0 < x v := lt_of_le_of_ne hvbox.1 hv0sym
  have hvlt : x v < 1 := lt_of_le_of_ne hvbox.2 hv1
  let frac : Fin m → Prop := fun i => 0 < x i ∧ x i < 1
  let I := {i : Fin m // frac i}
  let T := {e : Fin m × Fin m // e ∈ G ∧ frac e.1 ∧ frac e.2 ∧ x e.1 + x e.2 = 1}
  let M : (I → ℝ) →ₗ[ℝ] (T → ℝ) :=
    { toFun := fun d e => d ⟨e.1.1, e.2.2.1⟩ + d ⟨e.1.2, e.2.2.2.1⟩
      map_add' := by
        intro d1 d2
        funext e
        change d1 ⟨e.1.1, e.2.2.1⟩ + d2 ⟨e.1.1, e.2.2.1⟩ +
            (d1 ⟨e.1.2, e.2.2.2.1⟩ + d2 ⟨e.1.2, e.2.2.2.1⟩) =
          (d1 ⟨e.1.1, e.2.2.1⟩ + d1 ⟨e.1.2, e.2.2.2.1⟩) +
            (d2 ⟨e.1.1, e.2.2.1⟩ + d2 ⟨e.1.2, e.2.2.2.1⟩)
        ring
      map_smul' := by
        intro c d
        funext e
        simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply]
        ring }
  let xI : I → ℝ := fun i => x i.1
  let halfI : I → ℝ := fun _ => (1 / 2 : ℝ)
  have hMx : M xI = M halfI := by
    funext e
    rcases e with ⟨⟨u, v⟩, hmem, hfu, hfv, htight⟩
    change (x u + x v) = ((1 / 2 : ℝ) + (1 / 2 : ℝ))
    rw [htight]
    norm_num
  have hnotinj : ¬ Function.Injective M := by
    intro hinj
    have hxIhalf : xI = halfI := hinj hMx
    have h := congrFun hxIhalf (Subtype.mk v (show frac v from ⟨hvpos, hvlt⟩))
    change x v = (1 / 2 : ℝ) at h
    exact hvhalf h
  have hkerne : M.ker ≠ ⊥ := by
    intro hbot
    exact hnotinj ((LinearMap.ker_eq_bot).mp hbot)
  rcases (Submodule.ne_bot_iff M.ker).mp hkerne with ⟨d, hdker, hdne⟩
  let dFull : Fin m → ℝ := fun i => if h : frac i then d ⟨i, h⟩ else 0
  have hdFull_ne : dFull ≠ 0 := by
    intro hzero
    apply hdne
    funext i
    have hi : frac i.1 := i.2
    have := congrFun hzero i.1
    simp only [dFull, hi, dif_pos] at this
    exact this
  have hMd : M d = 0 := LinearMap.mem_ker.mp hdker
  have htight_zero : ∀ ⦃e : Fin m × Fin m⦄, e ∈ G →
      frac e.1 → frac e.2 → x e.1 + x e.2 = 1 →
      dFull e.1 + dFull e.2 = 0 := by
    intro e hmem hfu hfv htight
    have h := congrFun hMd ⟨e, hmem, hfu, hfv, htight⟩
    simp only [Pi.zero_apply] at h
    change d ⟨e.1, hfu⟩ + d ⟨e.2, hfv⟩ = 0 at h
    simp only [dFull, hfu, hfv, dif_pos]
    exact h
  have hfrac_tight : ∀ {a b : Fin m}, frac a → x a + x b = 1 → frac b := by
    intro a b hfa hsum
    constructor <;> linarith [hfa.1, hfa.2, (hxP.1 b).1, (hxP.1 b).2]
  have hnonfrac_tight : ∀ {a b : Fin m}, ¬ frac a → x a + x b = 1 → ¬ frac b := by
    intro a b hna hsum hfb
    apply hna
    constructor <;> linarith [hfb.1, hfb.2, (hxP.1 a).1, (hxP.1 a).2]
  -- margins list
  let vlist : List ℝ := (List.finRange m).flatMap (fun i =>
    if frac i then [x i, 1 - x i] else [])
  let elist : List ℝ := G.flatMap (fun e =>
    if x e.1 + x e.2 = 1 then [] else [x e.1 + x e.2 - 1])
  let margins := vlist ++ elist
  have hmargins_pos : ∀ a ∈ margins, (0 : ℝ) < a := by
    intro a ha
    simp only [margins, List.mem_append, vlist, elist, List.mem_flatMap, List.mem_cons,
      List.not_mem_nil, or_false] at ha
    rcases ha with ⟨i, hi, hmem⟩ | ⟨e, he, hmem⟩
    · -- if frac i then [x i,1-x i]
      by_cases hf : frac i
      · simp [hf] at hmem
        rcases hmem with hxi | hone
        · rw [hxi]; exact hf.1
        · rw [hone]; linarith [hf.2]
      · simp [hf] at hmem
    · by_cases htight : x e.1 + x e.2 = 1
      · simp [htight] at hmem
      · simp [htight] at hmem
        rw [hmem]
        have hedge := hxP.2 e he
        have hne : (1 : ℝ) ≠ x e.1 + x e.2 := Ne.symm htight
        have hgt : (1 : ℝ) < x e.1 + x e.2 := lt_of_le_of_ne hedge hne
        exact sub_pos.mpr hgt
  rcases exists_pos_lt_list margins hmargins_pos with ⟨δ, hδpos, hδlt⟩
  let Sabs : ℝ := ∑ i : Fin m, |dFull i|
  have hSabs_nonneg : 0 ≤ Sabs := Finset.sum_nonneg (fun i _ => abs_nonneg (dFull i))
  let C : ℝ := Sabs + 1
  have hCpos : 0 < C := by dsimp [C]; linarith
  let ε : ℝ := δ / (4 * C)
  have hεpos : 0 < ε := by
    dsimp [ε]
    positivity
  have hεC : ε * C = δ / 4 := by
    dsimp [ε]
    field_simp
  have hεC_lt_δ : ε * C < δ := by
    rw [hεC]; linarith
  have hd_abs_le (i : Fin m) : |dFull i| ≤ Sabs := by
    dsimp [Sabs]
    exact Finset.single_le_sum (fun j _ => abs_nonneg (dFull j)) (Finset.mem_univ i)
  have hd_abs_lt_C (i : Fin m) : |dFull i| < C := by
    have h1 := hd_abs_le i
    dsimp [C]; linarith
  have hmargin_delta {a : ℝ} (ha : a ∈ margins) : δ < a := hδlt a ha
  let yvec : Fin m → ℝ := ε • dFull
  let xPlus : Fin m → ℝ := x + yvec
  let xMinus : Fin m → ℝ := x - yvec
  have hxPlus_mem : xPlus ∈ Polytope G := by
    constructor
    · intro i
      have hb := hxP.1 i
      by_cases hfi : frac i
      · have hm1 : x i ∈ margins := by
          simp only [margins, vlist, List.mem_append, List.mem_flatMap, List.mem_cons]
          left
          exact ⟨i, List.mem_finRange i, by simp [hfi]⟩
        have hm2 : 1 - x i ∈ margins := by
          simp only [margins, vlist, List.mem_append, List.mem_flatMap, List.mem_cons]
          left
          exact ⟨i, List.mem_finRange i, by simp [hfi]⟩
        have hdx : δ < x i := hmargin_delta hm1
        have hdx1 : δ < 1 - x i := hmargin_delta hm2
        have hyabs : |yvec i| < δ := by
          dsimp [yvec]
          change |ε * dFull i| < δ
          rw [abs_mul, abs_of_pos hεpos]
          have h1 := hd_abs_lt_C i
          have h2 : ε * |dFull i| < ε * C := by
            exact mul_lt_mul_of_pos_left h1 hεpos
          linarith
        have hy := abs_lt.mp hyabs
        constructor
        · dsimp [xPlus]; linarith
        · dsimp [xPlus]; linarith
      · have hy0 : yvec i = 0 := by
          dsimp [yvec, dFull]
          simp [hfi]
        dsimp [xPlus]
        simp [hy0, hb]
    · intro e he
      have hedge := hxP.2 e he
      by_cases htight : x e.1 + x e.2 = 1
      · have hy_sum : yvec e.1 + yvec e.2 = 0 := by
          dsimp [yvec]
          change ε * dFull e.1 + ε * dFull e.2 = 0
          rw [← mul_add]
          by_cases hf1 : frac e.1
          · by_cases hf2 : frac e.2
            · have hz := htight_zero he hf1 hf2 htight
              have hzsum : dFull e.1 + dFull e.2 = 0 := hz
              rw [hzsum, mul_zero]
            · have hf2' := hfrac_tight hf1 htight
              exact absurd hf2' hf2
          · have hf2 : ¬ frac e.2 := hnonfrac_tight hf1 htight
            have hz1 : dFull e.1 = 0 := by simp [dFull, hf1]
            have hz2 : dFull e.2 = 0 := by simp [dFull, hf2]
            rw [hz1, hz2]
            ring
        dsimp [xPlus]
        -- hy_sum gives yvec sum 0
        linarith
      · have hmem : x e.1 + x e.2 - 1 ∈ margins := by
          simp only [margins, elist, List.mem_append, List.mem_flatMap, List.mem_cons]
          right
          exact ⟨e, he, by simp [htight]⟩
        have hdelta_slack := hmargin_delta hmem
        have hne : (1 : ℝ) ≠ x e.1 + x e.2 := Ne.symm htight
        have hgt : (1 : ℝ) < x e.1 + x e.2 := lt_of_le_of_ne hedge hne
        have hy_bound : |yvec e.1 + yvec e.2| < δ := by
          dsimp [yvec]
          change |ε * dFull e.1 + ε * dFull e.2| < δ
          have hlin : ε * dFull e.1 + ε * dFull e.2 = ε * (dFull e.1 + dFull e.2) := by ring
          rw [hlin, abs_mul, abs_of_pos hεpos]
          have hsum_le : |dFull e.1 + dFull e.2| ≤ |dFull e.1| + |dFull e.2| := abs_add_le _ _
          have hb1 := hd_abs_lt_C e.1
          have hb2 := hd_abs_lt_C e.2
          have hsum_lt : |dFull e.1 + dFull e.2| < 2 * C := by linarith
          have hmul : ε * |dFull e.1 + dFull e.2| < ε * (2 * C) :=
            mul_lt_mul_of_pos_left hsum_lt hεpos
          have h2C : ε * (2 * C) = 2 * (ε * C) := by ring
          rw [h2C] at hmul
          have : 2 * (ε * C) = δ / 2 := by rw [hεC]; ring
          rw [this] at hmul
          linarith
        have hy := abs_lt.mp hy_bound
        dsimp [xPlus]
        linarith
  have hxMinus_mem : xMinus ∈ Polytope G := by
    constructor
    · intro i
      have hb := hxP.1 i
      by_cases hfi : frac i
      · have hm1 : x i ∈ margins := by
          simp only [margins, vlist, List.mem_append, List.mem_flatMap, List.mem_cons]
          left; exact ⟨i, List.mem_finRange i, by simp [hfi]⟩
        have hm2 : 1 - x i ∈ margins := by
          simp only [margins, vlist, List.mem_append, List.mem_flatMap, List.mem_cons]
          left; exact ⟨i, List.mem_finRange i, by simp [hfi]⟩
        have hdx : δ < x i := hmargin_delta hm1
        have hdx1 : δ < 1 - x i := hmargin_delta hm2
        have hyabs : |yvec i| < δ := by
          dsimp [yvec]
          change |ε * dFull i| < δ
          rw [abs_mul, abs_of_pos hεpos]
          have h1 := hd_abs_lt_C i
          have h2 : ε * |dFull i| < ε * C := mul_lt_mul_of_pos_left h1 hεpos
          linarith
        have hy := abs_lt.mp hyabs
        constructor
        · dsimp [xMinus]; linarith
        · dsimp [xMinus]; linarith
      · have hy0 : yvec i = 0 := by
          dsimp [yvec, dFull]; simp [hfi]
        dsimp [xMinus]; simp [hy0, hb]
    · intro e he
      have hedge := hxP.2 e he
      by_cases htight : x e.1 + x e.2 = 1
      · have hy_sum : yvec e.1 + yvec e.2 = 0 := by
          dsimp [yvec]
          change ε * dFull e.1 + ε * dFull e.2 = 0
          rw [← mul_add]
          by_cases hf1 : frac e.1
          · by_cases hf2 : frac e.2
            · have hz := htight_zero he hf1 hf2 htight
              rw [hz, mul_zero]
            · have hf2' := hfrac_tight hf1 htight
              exact absurd hf2' hf2
          · have hf2 : ¬ frac e.2 := hnonfrac_tight hf1 htight
            have hz1 : dFull e.1 = 0 := by simp [dFull, hf1]
            have hz2 : dFull e.2 = 0 := by simp [dFull, hf2]
            rw [hz1, hz2]
            ring
        dsimp [xMinus]
        linarith
      · have hmem : x e.1 + x e.2 - 1 ∈ margins := by
          simp only [margins, elist, List.mem_append, List.mem_flatMap, List.mem_cons]
          right; exact ⟨e, he, by simp [htight]⟩
        have hdelta_slack := hmargin_delta hmem
        have hne : (1 : ℝ) ≠ x e.1 + x e.2 := Ne.symm htight
        have hgt : (1 : ℝ) < x e.1 + x e.2 := lt_of_le_of_ne hedge hne
        have hy_bound : |yvec e.1 + yvec e.2| < δ := by
          dsimp [yvec]
          change |ε * dFull e.1 + ε * dFull e.2| < δ
          have hlin : ε * dFull e.1 + ε * dFull e.2 = ε * (dFull e.1 + dFull e.2) := by ring
          rw [hlin, abs_mul, abs_of_pos hεpos]
          have hsum_lt : |dFull e.1 + dFull e.2| < 2 * C := by
            have hsum_le := abs_add_le (dFull e.1) (dFull e.2)
            have hb1 := hd_abs_lt_C e.1
            have hb2 := hd_abs_lt_C e.2
            linarith
          have hmul : ε * |dFull e.1 + dFull e.2| < ε * (2 * C) :=
            mul_lt_mul_of_pos_left hsum_lt hεpos
          have h2C : ε * (2 * C) = 2 * (ε * C) := by ring
          rw [h2C] at hmul
          have : 2 * (ε * C) = δ / 2 := by rw [hεC]; ring
          rw [this] at hmul
          linarith
        have hy := abs_lt.mp hy_bound
        dsimp [xMinus]
        linarith
  have hxseg : x ∈ openSegment ℝ xMinus xPlus := by
    have h := mem_openSegment_sub_add (𝕜 := ℝ) (x := x) (y := yvec)
    simpa [xMinus, xPlus] using h
  have hxprop := hxext.2
  have hxleft : xMinus = x := hxprop hxMinus_mem hxPlus_mem hxseg
  have hyzero : yvec = 0 := by
    have h1 : x - yvec = x := hxleft
    calc
      yvec = x - (x - yvec) := by abel
      _ = x - x := by rw [h1]
      _ = 0 := sub_self x
  have hdFull_zero : dFull = 0 := by
    dsimp [yvec] at hyzero
    exact (smul_eq_zero.mp hyzero).resolve_left (ne_of_gt hεpos)
  exact hdFull_ne hdFull_zero


def obj {m : Nat} (w : Fin m → Nat) (x : Fin m → ℝ) : ℝ :=
  ∑ v : Fin m, (w v : ℝ) * x v

private theorem obj_continuous {m : Nat} (w : Fin m → Nat) :
    Continuous (obj w) := by
  unfold obj
  exact continuous_finsetSum _ (fun i _ =>
    continuous_const.mul (continuous_apply i))

private theorem obj_smul_add {m : Nat} (w : Fin m → Nat)
    (a b : ℝ) (x y : Fin m → ℝ) :
    obj w (a • x + b • y) = a * obj w x + b * obj w y := by
  unfold obj
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro i _
  simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
  ring

/-- Fractional vertex-cover rounding theorem: every fractional cover in the
unit box can be rounded to a half-integral cover without increasing any
nonnegative weighted cost. -/
theorem fractional_half_integral_rounding {m : Nat} (G : JointGraph m)
    (w : Fin m → Nat) (y : Fin m → ℝ) (hy : y ∈ Polytope G) :
    ∃ x2 : Fin m → Nat, HalfIntegralCover G x2 ∧
      ((∑ v : Fin m, (w v : ℝ) * (x2 v : ℝ)) / 2) ≤
        ∑ v : Fin m, (w v : ℝ) * y v := by
  classical
  have hcompact := polytope_compact G
  have hne := polytope_nonempty G
  have hcont : ContinuousOn (obj w) (Polytope G) := (obj_continuous w).continuousOn
  obtain ⟨z0, hz0P, hz0min⟩ := hcompact.exists_isMinOn hne hcont
  let F : Set (Fin m → ℝ) := { z ∈ Polytope G | obj w z = obj w z0 }
  have hFne : F.Nonempty := ⟨z0, hz0P, rfl⟩
  have hFclosed : IsClosed F := by
    have hpre : IsClosed { z : Fin m → ℝ | obj w z = obj w z0 } :=
      isClosed_eq (obj_continuous w) continuous_const
    exact (polytope_closed G).inter hpre
  have hFcompact : IsCompact F := by
    refine IsCompact.of_isClosed_subset hcompact hFclosed ?_
    intro z hz; exact hz.1
  obtain ⟨x, hxextF⟩ := hFcompact.extremePoints_nonempty hFne
  have hxF : x ∈ F := hxextF.1
  have hxP : x ∈ Polytope G := hxF.1
  have hxextP : x ∈ Set.extremePoints ℝ (Polytope G) := by
    refine ⟨hxP, ?_⟩
    intro a ha b hb hxseg
    have hxseg0 := hxseg
    rcases hxseg0 with ⟨α, β, hα, hβ, hαβ, hxeq⟩
    have hxobj : obj w x = α * obj w a + β * obj w b := by
      rw [← hxeq, obj_smul_add]
    have hmina : obj w z0 ≤ obj w a := hz0min ha
    have hminb : obj w z0 ≤ obj w b := hz0min hb
    have hxmin : obj w x = obj w z0 := hxF.2
    have hdiff : α * (obj w a - obj w z0) + β * (obj w b - obj w z0) = 0 := by
      calc
        α * (obj w a - obj w z0) + β * (obj w b - obj w z0)
            = α * obj w a + β * obj w b - (α + β) * obj w z0 := by ring
        _ = obj w x - obj w z0 := by rw [← hxobj, hαβ]; ring
        _ = 0 := by rw [hxmin]; ring
    have htermA_nonneg : 0 ≤ α * (obj w a - obj w z0) :=
      mul_nonneg hα.le (sub_nonneg.mpr hmina)
    have htermB_nonneg : 0 ≤ β * (obj w b - obj w z0) :=
      mul_nonneg hβ.le (sub_nonneg.mpr hminb)
    have htermA_zero : α * (obj w a - obj w z0) = 0 := by
      have : α * (obj w a - obj w z0) ≤ 0 := by linarith
      exact le_antisymm this htermA_nonneg
    have htermB_zero : β * (obj w b - obj w z0) = 0 := by
      have : β * (obj w b - obj w z0) ≤ 0 := by linarith
      exact le_antisymm this htermB_nonneg
    have ha_eq : obj w a = obj w z0 := by
      have hz : obj w a - obj w z0 = 0 :=
        (mul_eq_zero.mp htermA_zero).resolve_left (ne_of_gt hα)
      linarith
    have hb_eq : obj w b = obj w z0 := by
      have hz : obj w b - obj w z0 = 0 :=
        (mul_eq_zero.mp htermB_zero).resolve_left (ne_of_gt hβ)
      linarith
    have haF : a ∈ F := ⟨ha, ha_eq⟩
    have hbF : b ∈ F := ⟨hb, hb_eq⟩
    exact hxextF.2 haF hbF hxseg
  have hhalf := extreme_point_half_integral hxP hxextP
  let x2 : Fin m → Nat := fun v =>
    if x v = 0 then 0 else if x v = 1 then 2 else 1
  have hx2_cast (v : Fin m) : (x2 v : ℝ) = 2 * x v := by
    rcases hhalf v with h0 | h1 | hh
    · have : x v = 0 := h0
      simp [x2, this]
    · have : x v = 1 := h1
      simp [x2, this]
    · have : x v = (1 / 2 : ℝ) := hh
      simp [x2, this]
  have hcover : HalfIntegralCover G x2 := by
    constructor
    · intro v
      dsimp [x2]
      split_ifs <;> norm_num
    · intro e he
      have hreal : (1 : ℝ) ≤ x e.1 + x e.2 := hxP.2 e he
      have h2real : (2 : ℝ) ≤ (x2 e.1 : ℝ) + (x2 e.2 : ℝ) := by
        rw [hx2_cast e.1, hx2_cast e.2]
        linarith
      exact_mod_cast h2real
  refine ⟨x2, hcover, ?_⟩
  have hcost : ((∑ v : Fin m, (w v : ℝ) * (x2 v : ℝ)) / 2) =
      obj w x := by
    unfold obj
    rw [Finset.sum_div]
    apply Finset.sum_congr rfl
    intro v _
    rw [hx2_cast v]
    ring
  rw [hcost]
  exact le_trans (by rw [hxF.2]) (hz0min hy)

end

end HalfIntegral
end NecessaryOrganizationMathlib
