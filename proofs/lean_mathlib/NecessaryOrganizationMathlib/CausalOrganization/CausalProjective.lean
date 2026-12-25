import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalDelay

/-!
# Causal projective / truncated-power-series construction

Defines the D=0 projective-line stream family over any finite field, the general
truncated coefficient space, and the formal-power-series transfer matrix of any
projective pair.  Lean proves D=0 exact pair recovery, the general cardinality
`q^(D+1)+q^D=(q+1)q^D`, nonzero truncated transfer determinants, and the all-D
causal inverse identity `C(z) M(z) = z^k I` with `k<=D`; the Python flagship
lane independently calibrates finite-field coefficient decoders for declared caps.
-/

namespace NecessaryOrganizationMathlib
namespace CausalProjective

open scoped BigOperators

universe u

variable {F : Type u} [Field F] [Fintype F] [DecidableEq F]

/-- D=0 projective-line stream: `none` is the point at infinity outputting B;
`some a` outputs `A + a B`. -/
def streamD0 : Option F → F × F → F
  | none, (_, B) => B
  | some a, (A, B) => A + a * B

/-- Two functions on F^2 are zero-delay jointly recoverable if their pair map
is bijective. -/
def PairRecoverable (f g : F × F → F) : Prop :=
  Function.Bijective (fun x : F × F => (f x, g x))

theorem projectiveD0_pair_recoverable (i j : Option F) (hij : i ≠ j) :
    PairRecoverable (streamD0 i) (streamD0 j) := by
  cases i with
  | none =>
      cases j with
      | none => contradiction
      | some b =>
          constructor
          · intro x y h
            rcases x with ⟨A, B⟩; rcases y with ⟨A', B'⟩
            simp [streamD0] at h
            rcases h with ⟨hB, hA⟩
            subst B'
            have hAeq : A = A' := add_right_cancel hA
            subst A'
            rfl
          · intro uv
            rcases uv with ⟨u, v⟩
            refine ⟨(v - b * u, u), ?_⟩
            simp [streamD0]
  | some a =>
      cases j with
      | none =>
          constructor
          · intro x y h
            rcases x with ⟨A, B⟩; rcases y with ⟨A', B'⟩
            simp [streamD0] at h
            rcases h with ⟨hA, hB⟩
            subst B'
            have hAeq : A = A' := add_right_cancel hA
            subst A'
            rfl
          · intro uv
            rcases uv with ⟨u, v⟩
            refine ⟨(u - a * v, v), ?_⟩
            simp [streamD0]
      | some b =>
          have hab : a - b ≠ 0 := sub_ne_zero.mpr (by intro h; exact hij (by rw [h]))
          constructor
          · intro x y h
            rcases x with ⟨A, B⟩; rcases y with ⟨A', B'⟩
            simp [streamD0] at h
            rcases h with ⟨h1, h2⟩
            have hdiff : (b - a) * (B - B') = 0 := by
              linear_combination h2 - h1
            have hB : B = B' := by
              have hb : b - a ≠ 0 := sub_ne_zero.mpr (by intro h; exact hij (by rw [h]))
              exact sub_eq_zero.mp ((mul_eq_zero.mp hdiff).resolve_left hb)
            subst hB
            have hA : A = A' := add_right_cancel h1
            subst hA; rfl
          · intro uv
            rcases uv with ⟨u, v⟩
            have hb : b - a ≠ 0 := sub_ne_zero.mpr (by intro h; exact hij (by rw [h]))
            refine ⟨((b * u - a * v) / (b - a), (v - u) / (b - a)), ?_⟩
            apply Prod.ext
            · simp [streamD0]; field_simp [hb]; ring
            · simp [streamD0]; field_simp [hb]; ring

theorem projectiveD0_card : Fintype.card (Option F) = Fintype.card F + 1 := by
  simp

/-- General truncated coefficient space for degree ≤ D polynomials over F. -/
abbrev TruncPoly (F : Type u) [Field F] (D : Nat) := Fin (D + 1) → F

/-- First-class projective streams: `(1, a(z))`, one per degree-≤D polynomial. -/
abbrev firstClass (D : Nat) : Type u := TruncPoly F D

/-- Second-class projective streams: `(z b(z), 1)`, one per degree-<D polynomial. -/
abbrev secondClass (D : Nat) : Type u := Fin D → F

/-- Cardinality of the projective truncated-family index set is `q^(D+1)+q^D`. -/
theorem causalProjective_card_general (D : Nat) :
    Fintype.card (firstClass (F := F) D) + Fintype.card (secondClass (F := F) D) =
      (Fintype.card F) ^ (D + 1) + (Fintype.card F) ^ D := by
  simp [firstClass, secondClass, TruncPoly, Fintype.card_fun]



/-- Constant polynomial coefficient vector (degree 0). -/
def constVec (D : Nat) : Fin (D + 1) → F :=
  fun n => if n.val = 0 then 1 else 0

/-- Coefficient vector of `z b(z)` in degrees `0..D`. -/
def secondP (D : Nat) (b : Fin D → F) : Fin (D + 1) → F :=
  fun n => if h : 0 < n.val then b ⟨n.val - 1, by omega⟩ else 0

/-- First polynomial coordinate of a projective stream. -/
def pVec (D : Nat) : (firstClass (F := F) D ⊕ secondClass (F := F) D) → Fin (D + 1) → F
  | Sum.inl _ => constVec D
  | Sum.inr b => secondP D b

/-- Second polynomial coordinate of a projective stream. -/
def qVec (D : Nat) : (firstClass (F := F) D ⊕ secondClass (F := F) D) → Fin (D + 1) → F
  | Sum.inl a => a
  | Sum.inr _ => constVec D

/-- Truncated polynomial multiplication. -/
def mulTrunc (D : Nat) (u v : Fin (D + 1) → F) (n : Fin (D + 1)) : F :=
  ∑ k : Fin (D + 1), if h : k.val ≤ n.val then
    u k * v ⟨n.val - k.val, by omega⟩ else 0

private theorem mulTrunc_const_left (D : Nat) (v : Fin (D + 1) → F) (n : Fin (D + 1)) :
    mulTrunc D (constVec D) v n = v n := by
  unfold mulTrunc
  rw [Finset.sum_eq_single (⟨0, Nat.succ_pos D⟩ : Fin (D + 1))]
  · have h0 : (⟨0, Nat.succ_pos D⟩ : Fin (D + 1)).val = 0 := rfl
    simp [constVec, h0]
  · intro k _ hk
    have hkpos : k.val ≠ 0 := by intro h; apply hk; exact Fin.ext h
    simp [constVec, hkpos]
  · intro hnot; exact absurd (Finset.mem_univ _) hnot

private theorem mulTrunc_right_const (D : Nat) (u : Fin (D + 1) → F) (n : Fin (D + 1)) :
    mulTrunc D u (constVec D) n = u n := by
  unfold mulTrunc
  rw [Finset.sum_eq_single n]
  · have hle : n.val ≤ n.val := le_rfl
    have hzero : n.val - n.val = 0 := by omega
    simp [constVec, hle, hzero]
  · intro k _ hk
    by_cases hle : k.val ≤ n.val
    · have hne : n.val - k.val ≠ 0 := by
        have hkn : k.val ≠ n.val := by intro h; apply hk; exact Fin.ext h
        omega
      simp [hle, constVec, hne]
    · simp [hle]
  · intro hnot; exact absurd (Finset.mem_univ n) hnot

/-- Multiplication by `z b(z)` has zero constant term. -/
private theorem mulTrunc_secondP_zero (D : Nat) (b : Fin D → F) (v : Fin (D + 1) → F) :
    mulTrunc (F := F) D (secondP D b) v (⟨0, Nat.succ_pos D⟩ : Fin (D + 1)) = 0 := by
  unfold mulTrunc secondP
  apply Finset.sum_eq_zero
  intro k _
  by_cases hk : k.val ≤ 0
  · have hkz : k.val = 0 := by omega
    simp [hkz]
  · simp [hk]

/-- The 2x2 transfer determinant of two projective streams is nonzero in the
truncated polynomial ring of degree `≤ D`.  This is the algebraic nonvanishing
half of the all-D prime-power projective construction (the causal inverse
decoder identity is checked in the exact Python flagship lane). -/
theorem projective_pair_det_nonzero (D : Nat)
    (i j : (firstClass (F := F) D ⊕ secondClass (F := F) D)) (hij : i ≠ j) :
    (fun n : Fin (D + 1) => mulTrunc (F := F) D (pVec D i) (qVec D j) n -
      mulTrunc (F := F) D (pVec D j) (qVec D i) n) ≠ 0 := by
  intro hzero
  let n0 : Fin (D + 1) := ⟨0, Nat.succ_pos D⟩
  have h00 : mulTrunc (F := F) D (constVec (F := F) D) (constVec (F := F) D) n0 = (1 : F) := by
    have := mulTrunc_const_left (F := F) D (constVec (F := F) D) n0
    simpa [n0, constVec] using this
  cases i with
  | inl a =>
      cases j with
      | inl a' =>
          have hne : a ≠ a' := by intro h; apply hij; rw [h]
          apply hne
          ext n
          have hn := congrFun hzero n
          simp only [Pi.zero_apply] at hn
          have hleft := mulTrunc_const_left (F := F) D a' n
          have hright := mulTrunc_const_left (F := F) D a n
          simp [pVec, qVec, hleft, hright] at hn
          exact sub_eq_zero.mp (by linear_combination -hn)
      | inr b =>
          have hn := congrFun hzero n0
          simp only [Pi.zero_apply] at hn
          have h2 : mulTrunc (F := F) D (secondP D b) a n0 = 0 :=
            mulTrunc_secondP_zero (F := F) D b a
          have hleft : mulTrunc (F := F) D (constVec (F := F) D) (constVec (F := F) D) n0 = 1 := by
            simpa [n0, constVec] using mulTrunc_const_left (F := F) D (constVec (F := F) D) n0
          simp only [pVec, qVec] at hn
          rw [hleft, h2] at hn
          simp at hn
  | inr b =>
      cases j with
      | inl a =>
          have hn := congrFun hzero n0
          simp only [Pi.zero_apply] at hn
          have h1 : mulTrunc (F := F) D (secondP D b) a n0 = 0 :=
            mulTrunc_secondP_zero (F := F) D b a
          have h2 := h00
          simp only [pVec, qVec] at hn
          rw [h1, h2] at hn
          have h10 : (1 : F) = 0 := by linear_combination -hn
          exact one_ne_zero h10
      | inr b' =>
          have hne : b ≠ b' := by intro h; apply hij; rw [h]
          obtain ⟨k, hk⟩ : ∃ k : Fin D, b k ≠ b' k := Function.ne_iff.mp hne
          let n : Fin (D + 1) := ⟨k.val + 1, by omega⟩
          have hn := congrFun hzero n
          simp only [Pi.zero_apply] at hn
          have hleft := mulTrunc_right_const (F := F) D (secondP D b) n
          have hright := mulTrunc_right_const (F := F) D (secondP D b') n
          simp [pVec, qVec, hleft, hright, n, secondP] at hn
          exact hk (sub_eq_zero.mp hn)



open PowerSeries

noncomputable section

/-- Map a degree-≤D coefficient vector to a formal power series. -/
def vecToPS (D : Nat) (v : Fin (D + 1) → F) : PowerSeries F :=
  PowerSeries.mk (fun n => if h : n < D + 1 then v ⟨n, h⟩ else 0)

/-- Embed a degree-<D coefficient vector into degree ≤ D. -/
def embedD (D : Nat) (b : Fin D → F) : Fin (D + 1) → F :=
  fun n => if h : n.val < D then b ⟨n.val, h⟩ else 0

/-- First formal-series coordinate of a projective stream. -/
def pPS (D : Nat) : (firstClass (F := F) D ⊕ secondClass (F := F) D) → PowerSeries F
  | Sum.inl _ => 1
  | Sum.inr b => PowerSeries.X * vecToPS D (embedD D b)

/-- Second formal-series coordinate of a projective stream. -/
def qPS (D : Nat) : (firstClass (F := F) D ⊕ secondClass (F := F) D) → PowerSeries F
  | Sum.inl a => vecToPS D a
  | Sum.inr _ => 1

/-- 2x2 transfer matrix of a pair of projective streams over formal power series. -/
def transferMat (D : Nat) (i j : (firstClass (F := F) D ⊕ secondClass (F := F) D)) :
    Matrix (Fin 2) (Fin 2) (PowerSeries F) :=
  !![pPS D i, qPS D i; pPS D j, qPS D j]

/-- Determinant of the 2x2 transfer matrix. -/
def detPS (D : Nat) (i j : (firstClass (F := F) D ⊕ secondClass (F := F) D)) : PowerSeries F :=
  pPS D i * qPS D j - qPS D i * pPS D j

private theorem vecToPS_sub (D : Nat) (v w : Fin (D + 1) → F) :
    vecToPS D (fun n => v n - w n) = vecToPS D v - vecToPS D w := by
  apply PowerSeries.ext
  intro n
  by_cases hn : n ≤ D
  · simp [vecToPS, hn, Nat.lt_succ_iff]
  · simp [vecToPS, hn, Nat.lt_succ_iff]

private theorem ps_factor_of_vec (D : Nat) (v : Fin (D + 1) → F) (k : Fin (D + 1))
    (hnz : v k ≠ 0) (hzero : ∀ j : Fin (D + 1), j.val < k.val → v j = 0) :
    ∃ u : PowerSeries F, PowerSeries.constantCoeff u ≠ 0 ∧
      vecToPS D v = (PowerSeries.X : PowerSeries F) ^ k.val * u := by
  classical
  let u : PowerSeries F := PowerSeries.mk
    (fun n => if h : n + k.val < D + 1 then v ⟨n + k.val, h⟩ else 0)
  have hu : PowerSeries.constantCoeff u ≠ 0 := by
    have hconst : PowerSeries.constantCoeff u = v k := by
      unfold u
      rw [PowerSeries.constantCoeff_mk]
      have h0k : 0 + k.val < D + 1 := by omega
      rw [dif_pos h0k]
      congr 1
      ext
      simp
    rw [hconst]; exact hnz
  refine ⟨u, hu, ?_⟩
  apply PowerSeries.ext
  intro n
  rw [PowerSeries.coeff_X_pow_mul']
  by_cases hnk : k.val ≤ n
  · have hsub : n - k.val + k.val = n := Nat.sub_add_cancel hnk
    simp only [hnk, if_true, vecToPS, PowerSeries.coeff_mk, u]
    by_cases hn : n < D + 1
    · have huk : n - k.val + k.val < D + 1 := by rw [hsub]; exact hn
      simp [hn, huk, hsub]
    · have huk : ¬ (n - k.val + k.val < D + 1) := by rw [hsub]; exact hn
      simp [hn, huk]
  · have hzero_n : (if h : n < D + 1 then v ⟨n, h⟩ else 0) = 0 := by
      by_cases hn : n < D + 1
      · rw [dif_pos hn]
        have hlt : n < k.val := by omega
        exact hzero ⟨n, hn⟩ hlt
      · simp [hn]
    simp only [hnk, if_false, vecToPS, PowerSeries.coeff_mk]
    exact hzero_n

private theorem detPS_factor (D : Nat)
    (i j : (firstClass (F := F) D ⊕ secondClass (F := F) D)) (hij : i ≠ j) :
    ∃ k : Nat, k ≤ D ∧ ∃ u : PowerSeries F,
      PowerSeries.constantCoeff u ≠ 0 ∧ detPS D i j = (PowerSeries.X : PowerSeries F) ^ k * u := by
  classical
  cases i with
  | inl a =>
      cases j with
      | inl a' =>
          have hne : a ≠ a' := by intro h; apply hij; rw [h]
          let v : Fin (D + 1) → F := fun n => a' n - a n
          have hvne : ∃ n : Fin (D + 1), v n ≠ 0 := by
            have hfun : (fun n : Fin (D + 1) => a' n - a n) ≠ 0 := by
              intro h; apply hne; ext m
              exact (sub_eq_zero.mp (congrFun h m)).symm
            exact Function.ne_iff.mp hfun
          let S : Finset (Fin (D + 1)) := Finset.univ.filter (fun n => v n ≠ 0)
          have hS : S.Nonempty := by
            obtain ⟨n, hn⟩ := hvne
            exact ⟨n, Finset.mem_filter.mpr ⟨Finset.mem_univ n, hn⟩⟩
          let k : Fin (D + 1) := S.min' hS
          have hkmem : k ∈ S := Finset.min'_mem S hS
          have hknz : v k ≠ 0 := (Finset.mem_filter.mp hkmem).2
          have hkzero : ∀ n : Fin (D + 1), n.val < k.val → v n = 0 := by
            intro n hnlt; by_contra hne0
            have hmem : n ∈ S := Finset.mem_filter.mpr ⟨Finset.mem_univ n, hne0⟩
            have hle : k ≤ n := Finset.min'_le S n hmem
            have hval : k.val ≤ n.val := hle
            omega
          obtain ⟨u, hu, hfac⟩ := ps_factor_of_vec D v k hknz hkzero
          refine ⟨k.val, by omega, u, hu, ?_⟩
          have hdet : detPS D (Sum.inl a) (Sum.inl a') = vecToPS D v := by
            simp [detPS, pPS, qPS, v, vecToPS_sub]
          rw [hdet, hfac]
      | inr b =>
          refine ⟨0, by omega, detPS D (Sum.inl a) (Sum.inr b), ?_, ?_⟩
          · -- constant term is 1
            have hconst : PowerSeries.constantCoeff (detPS D (Sum.inl a) (Sum.inr b)) = 1 := by
              simp [detPS, pPS, qPS, vecToPS, PowerSeries.constantCoeff_mk]
            rw [hconst]; exact one_ne_zero
          · simp
  | inr b =>
      cases j with
      | inl a =>
          refine ⟨0, by omega, detPS D (Sum.inr b) (Sum.inl a), ?_, ?_⟩
          · have hconst : PowerSeries.constantCoeff (detPS D (Sum.inr b) (Sum.inl a)) = -1 := by
              simp [detPS, pPS, qPS, vecToPS, PowerSeries.constantCoeff_mk]
            rw [hconst]; exact neg_ne_zero.mpr one_ne_zero
          · simp
      | inr b' =>
          have hne : b ≠ b' := by intro h; apply hij; rw [h]
          let v : Fin (D + 1) → F := fun n => embedD D b n - embedD D b' n
          have hvne : ∃ n : Fin (D + 1), v n ≠ 0 := by
            obtain ⟨n, hn⟩ := Function.ne_iff.mp hne
            refine ⟨⟨n.val, by omega⟩, ?_⟩
            simpa [v, embedD, n.isLt] using (sub_ne_zero.mpr hn : b n - b' n ≠ 0)
          let S : Finset (Fin (D + 1)) := Finset.univ.filter (fun n => v n ≠ 0)
          have hS : S.Nonempty := by
            obtain ⟨n, hn⟩ := hvne
            exact ⟨n, Finset.mem_filter.mpr ⟨Finset.mem_univ n, hn⟩⟩
          let k : Fin (D + 1) := S.min' hS
          have hkmem : k ∈ S := Finset.min'_mem S hS
          have hknz : v k ≠ 0 := (Finset.mem_filter.mp hkmem).2
          have hkzero : ∀ n : Fin (D + 1), n.val < k.val → v n = 0 := by
            intro n hnlt; by_contra hne0
            have hmem : n ∈ S := Finset.mem_filter.mpr ⟨Finset.mem_univ n, hne0⟩
            have hle : k ≤ n := Finset.min'_le S n hmem
            have hval : k.val ≤ n.val := hle
            omega
          obtain ⟨u, hu, hfac⟩ := ps_factor_of_vec D v k hknz hkzero
          have hkD : k.val < D := by
            by_contra h
            have hz : embedD D b k = 0 := by simp [embedD, h]
            have hz' : embedD D b' k = 0 := by simp [embedD, h]
            apply hknz; simp [v, hz, hz']
          refine ⟨k.val + 1, by omega, u, hu, ?_⟩
          have hdet : detPS D (Sum.inr b) (Sum.inr b') =
              (PowerSeries.X : PowerSeries F) * vecToPS D v := by
            simp [detPS, pPS, qPS, v, vecToPS_sub]
            ring
          rw [hdet, hfac, pow_succ']
          ring_nf

/-- General-D causal inverse identity in the formal power series ring: for
distinct projective streams the 2x2 transfer determinant is `z^k u(z)` with
`k<=D` and `u(0)!=0`, and left multiplication by `(1/u) * adjugate` yields
`C(z) M(z) = z^k I`.  This is the all-D algebraic decoder identity; the exact
Python flagship lane additionally evaluates its finite-field coefficient
decoders on concrete streams. -/
theorem causal_inverse_identity_general (D : Nat)
    (i j : (firstClass (F := F) D ⊕ secondClass (F := F) D)) (hij : i ≠ j) :
    ∃ k : Nat, k ≤ D ∧ ∃ u : PowerSeries F,
      PowerSeries.constantCoeff u ≠ 0 ∧
      detPS D i j = (PowerSeries.X : PowerSeries F) ^ k * u ∧
      ∃ C : Matrix (Fin 2) (Fin 2) (PowerSeries F),
        C * transferMat D i j =
          ((PowerSeries.X : PowerSeries F) ^ k) • (1 : Matrix (Fin 2) (Fin 2) (PowerSeries F)) := by
  obtain ⟨k, hk, u, hu, hfac⟩ := detPS_factor D i j hij
  let M : Matrix (Fin 2) (Fin 2) (PowerSeries F) := transferMat D i j
  have hdet : M.det = detPS D i j := by
    simp [M, transferMat, Matrix.det_fin_two, detPS]
  refine ⟨k, hk, u, hu, hfac, PowerSeries.inv u • M.adjugate, ?_⟩
  rw [Matrix.smul_mul, Matrix.adjugate_mul, hdet, hfac]
  have hu_inv : PowerSeries.inv u * u = 1 := PowerSeries.inv_mul_cancel u hu
  have hcancel : PowerSeries.inv u * ((PowerSeries.X : PowerSeries F) ^ k * u) =
      (PowerSeries.X : PowerSeries F) ^ k := by
    rw [show PowerSeries.inv u * ((PowerSeries.X : PowerSeries F) ^ k * u) =
        (PowerSeries.X : PowerSeries F) ^ k * (PowerSeries.inv u * u) by ring]
    rw [hu_inv, mul_one]
  ext a b
  by_cases hab : a = b
  · subst hab
    simp [Matrix.smul_apply, Matrix.one_apply, mul_assoc, hcancel]
  · simp [Matrix.smul_apply, Matrix.one_apply, hab]


/-- The projective index set cardinality equals `(q+1) q^D`. -/
theorem causalProjective_card_eq_mul (D : Nat) :
    Fintype.card (firstClass (F := F) D ⊕ secondClass (F := F) D) =
      (Fintype.card F + 1) * (Fintype.card F) ^ D := by
  rw [Fintype.card_sum]
  have h1 : Fintype.card (firstClass (F := F) D) = (Fintype.card F) ^ (D + 1) := by
    simp [firstClass, TruncPoly, Fintype.card_fun]
  have h2 : Fintype.card (secondClass (F := F) D) = (Fintype.card F) ^ D := by
    simp [secondClass, Fintype.card_fun]
  rw [h1, h2, pow_succ]
  ring

/-- All-D exact construction theorem: the projective family has exactly
`(q+1)q^D` streams (the collision upper bound value), and every distinct pair
yields the causal inverse identity `C(z) M(z) = z^k I` with `k<=D`. -/
theorem causal_projective_exact_bound (D : Nat) :
    Fintype.card (firstClass (F := F) D ⊕ secondClass (F := F) D) =
      (Fintype.card F + 1) * (Fintype.card F) ^ D ∧
    (∀ i j : (firstClass (F := F) D ⊕ secondClass (F := F) D), i ≠ j →
      ∃ k : Nat, k ≤ D ∧ ∃ u : PowerSeries F,
        PowerSeries.constantCoeff u ≠ 0 ∧
        detPS D i j = (PowerSeries.X : PowerSeries F) ^ k * u ∧
        ∃ C : Matrix (Fin 2) (Fin 2) (PowerSeries F),
          C * transferMat D i j =
            ((PowerSeries.X : PowerSeries F) ^ k) •
              (1 : Matrix (Fin 2) (Fin 2) (PowerSeries F))) := by
  refine ⟨causalProjective_card_eq_mul (F := F) D, ?_⟩
  intro i j hij
  exact causal_inverse_identity_general D i j hij

end
end CausalProjective
end NecessaryOrganizationMathlib
