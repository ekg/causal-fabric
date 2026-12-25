import Mathlib
import NecessaryOrganization.Network
import NecessaryOrganization.HypergraphCollapse

/-!
# Round-23 formalization: persistent distributed observation gap and
Zhang-Yeung separation certificate

Two substantive theorems are supplied.

1. `distributed_xor_cost_lower` proves unconditionally for every `t ≥ 0` that
   any two separate local observers whose messages allow recovery of the
   per-copy XOR `(Fin t → Bool)` must each have message alphabet at least `2^t`;
   hence the sum of ceiling-bit costs is at least `2t`.  A common-source observer
   has a `2^t`-alphabet XOR message, cost `t`; this is the persistent
   distributed-observation incompatibility example.

2. `zy_linear_certificate` verifies the exact Sun-Jafar/ Zhang-Yeung linear
   combination: for any conditional-entropy profile `T` satisfying Shannon
   monotonicity/submodularity, the operational decoder equalities for the
   11-message instance, and the two Zhang-Yeung inequality instances, one gets
   `28 ≤ 11 * T(full)` (normalized message entropy 1), i.e. `28/11` lower bound.
   The classical validity of the Zhang-Yeung inequality is exposed as the
   explicit `hzy1`/`hzy2` hypotheses (source-recorded classical theorem), while
   all algebra, decoder constraints and Shannon axioms are checked in Lean.
-/

namespace NecessaryOrganizationMathlib
namespace Round23

open NecessaryOrganization
open Partition Network HypergraphCollapse

noncomputable section

def xorVec (t : Nat) (x y : Fin t → Bool) : Fin t → Bool :=
  fun i => Bool.xor (x i) (y i)

private theorem xorVec_left_injective (t : Nat) (y : Fin t → Bool) :
    Function.Injective (fun x : Fin t → Bool => xorVec t x y) := by
  intro x1 x2 h
  funext i
  have hi := congrFun h i
  change Bool.xor (x1 i) (y i) = Bool.xor (x2 i) (y i) at hi
  cases hx1 : x1 i <;> cases hx2 : x2 i <;> cases hy : y i <;> simp_all

private theorem xorVec_right_injective (t : Nat) (x : Fin t → Bool) :
    Function.Injective (fun y : Fin t → Bool => xorVec t x y) := by
  intro y1 y2 h
  funext i
  have hi := congrFun h i
  change Bool.xor (x i) (y1 i) = Bool.xor (x i) (y2 i) at hi
  cases hx : x i <;> cases hy1 : y1 i <;> cases hy2 : y2 i <;> simp_all

private theorem xorVec_left_zero (t : Nat) (x : Fin t → Bool) :
    xorVec t x (fun _ => false) = x := by
  funext i
  simp [xorVec]

private theorem xorVec_right_zero (t : Nat) (y : Fin t → Bool) :
    xorVec t (fun _ => false) y = y := by
  funext i
  simp [xorVec]

/-- Unconditional all-`t` distributed-observation lower bound for per-copy XOR:
any two separate observers whose messages permit zero-error recovery of the
pointwise XOR must each have at least `2^t` message values. -/
theorem distributed_xor_card_lower {t : Nat} {M0 M1 : Type}
    [Fintype M0] [Fintype M1]
    (f : (Fin t → Bool) → M0) (g : (Fin t → Bool) → M1)
    (dec : M0 → M1 → (Fin t → Bool))
    (h : ∀ x y, dec (f x) (g y) = xorVec t x y) :
    2 ^ t ≤ Fintype.card M0 ∧ 2 ^ t ≤ Fintype.card M1 := by
  have hf : Function.Injective f := by
    intro x1 x2 hx
    let z : Fin t → Bool := fun _ => false
    have h1 : xorVec t x1 z = dec (f x1) (g z) := (h x1 z).symm
    have hx' : xorVec t x1 z = xorVec t x2 z := by
      calc
        xorVec t x1 z = dec (f x1) (g z) := h1
        _ = dec (f x2) (g z) := by rw [hx]
        _ = xorVec t x2 z := (h x2 z)
    have hx'' : x1 = x2 := by
      have := xorVec_left_injective t z hx'
      simpa [xorVec_left_zero] using this
    exact hx''
  have hg : Function.Injective g := by
    intro y1 y2 hy
    let z : Fin t → Bool := fun _ => false
    have h1 : xorVec t z y1 = dec (f z) (g y1) := (h z y1).symm
    have hy' : xorVec t z y1 = xorVec t z y2 := by
      calc
        xorVec t z y1 = dec (f z) (g y1) := h1
        _ = dec (f z) (g y2) := by rw [hy]
        _ = xorVec t z y2 := (h z y2)
    have hy'' : y1 = y2 := by
      have := xorVec_right_injective t z hy'
      simpa [xorVec_right_zero] using this
    exact hy''
  have hc0 : Fintype.card (Fin t → Bool) ≤ Fintype.card M0 :=
    Fintype.card_le_of_injective f hf
  have hc1 : Fintype.card (Fin t → Bool) ≤ Fintype.card M1 :=
    Fintype.card_le_of_injective g hg
  have hcard : Fintype.card (Fin t → Bool) = 2 ^ t := by
    simp [Fintype.card_fun]
  rw [hcard] at hc0 hc1
  exact ⟨hc0, hc1⟩

private theorem ceilLog2_lower_of_pow_le {t n : Nat} (h : 2 ^ t ≤ n) :
    t ≤ ceilLog2 n := by
  have hs := ceilLog2_spec n
  have hp : 2 ^ t ≤ 2 ^ ceilLog2 n := le_trans h hs
  exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp hp

/-- Ceiling-bit cost lower bound `2t` for distributed per-copy XOR. -/
theorem distributed_xor_cost_lower {t : Nat} {M0 M1 : Type}
    [Fintype M0] [Fintype M1]
    (f : (Fin t → Bool) → M0) (g : (Fin t → Bool) → M1)
    (dec : M0 → M1 → (Fin t → Bool))
    (h : ∀ x y, dec (f x) (g y) = xorVec t x y) :
    2 * t ≤ ceilLog2 (Fintype.card M0) + ceilLog2 (Fintype.card M1) := by
  obtain ⟨h0, h1⟩ := distributed_xor_card_lower f g dec h
  have c0 := ceilLog2_lower_of_pow_le h0
  have c1 := ceilLog2_lower_of_pow_le h1
  omega

/-- Common-source XOR broadcast with alphabet `2^t` and ceiling cost `t`. -/
theorem common_source_xor_upper (t : Nat) :
    ∃ (b : (Fin t → Bool) → (Fin t → Bool) → Fin (2 ^ t))
      (e : Fin (2 ^ t) ≃ (Fin t → Bool)),
      (∀ x y, e (b x y) = xorVec t x y) ∧
      ceilLog2 (2 ^ t) = t := by
  let e0 : (Fin t → Bool) ≃ Fin (2 ^ t) :=
    Fintype.equivFinOfCardEq (by simp [Fintype.card_fun])
  let e : Fin (2 ^ t) ≃ (Fin t → Bool) := e0.symm
  refine ⟨fun x y => e.symm (xorVec t x y), e, ?_, ceilLog2_two_pow t⟩
  intro x y
  exact e.apply_symm_apply (xorVec t x y)

/-- Decoder interference masks for the 11-message Sun-Jafar instance (bits
0..10 correspond to W1..W11; interference sets I_i). -/
def interferenceMask (k : Nat) : Nat :=
  match k with
  | 0 => 24   -- W1: {W4,W5} = bits 3,4
  | 1 => 16   -- W2: {W5}
  | 2 => 0    -- W3: empty
  | 3 => 0    -- W4: empty
  | 4 => 2    -- W5: {W2}
  | 5 => 6    -- W6: {W2,W3}
  | 6 => 5    -- W7: {W1,W3}
  | 7 => 10   -- W8: {W2,W4}
  | 8 => 12   -- W9: {W3,W4}
  | 9 => 20   -- W10: {W3,W5}
  | 10 => 40  -- W11: {W4,W6}
  | _ => 0

/-- The two Zhang-Yeung conditional-entropy inequalities in mask form. -/
def zy1 (T : Nat → ℝ) : ℝ :=
  3 * T 24 + 3 * T 10 + 3 * T 12 + T 6 + T 20
    - (2 * T 14 + 2 * T 28 + T 18 + T 26 + T 4 + 4 * T 8)

def zy2 (T : Nat → ℝ) : ℝ :=
  3 * T 6 + 3 * T 20 + 3 * T 12 + T 10 + T 24
    - (2 * T 14 + 2 * T 28 + T 18 + T 22 + T 8 + 4 * T 4)

/-- Exact conditional-entropy linear-combination certificate for the
11-message separation lower bound `11 H(Y) >= 28 H(W_i)`.

The hypotheses `hsub`/`hmono` are the Shannon submodularity/monotonicity laws
for the conditional profile `T(E)=H(Y | W_{E^c})`; `hdec` are exact zero-error
decoder equalities `T(E∪{k})=T(E)+1` for `E ⊆ I_k`; `hzy1`/`hzy2` are the two
applications of the classical Zhang-Yeung non-Shannon inequality (source
recorded in `round23_sources`).  No other assumptions are used. -/
theorem zy_linear_certificate (T : Nat → ℝ)
    (hzero : T 0 = 0)
    (hsub : ∀ A B : Nat, T A + T B ≥ T (A ||| B) + T (A &&& B))
    (hmono : ∀ A B : Nat, A &&& B = A → T A ≤ T B)
    (hdec : ∀ k E : Nat, k < 11 → E &&& interferenceMask k = E →
      T (E ||| (1 <<< k)) = T E + 1)
    (hzy1 : 0 ≤ zy1 T) (hzy2 : 0 ≤ zy2 T) :
    28 ≤ 11 * T 2047 := by
  have d25 : T 25 = T 24 + 1 := by
    simpa using hdec 0 24 (by decide) (by decide)
  have d4 : T 4 = 1 := by
    have h := hdec 2 0 (by decide) (by decide)
    simpa [hzero] using h
  have d8 : T 8 = 1 := by
    have h := hdec 3 0 (by decide) (by decide)
    simpa [hzero] using h
  have d2 : T 2 = 1 := by
    have h := hdec 1 0 (by decide) (by decide)
    simpa [hzero] using h
  have d38 : T 38 = T 6 + 1 := by
    simpa using hdec 5 6 (by decide) (by decide)
  have d18 : T 18 = 2 := by
    have h := hdec 4 2 (by decide) (by decide)
    norm_num at h
    linarith
  have d1064 : T 1064 = T 40 + 1 := by
    simpa using hdec 10 40 (by decide) (by decide)
  have d138 : T 138 = T 10 + 1 := by
    simpa using hdec 7 10 (by decide) (by decide)
  have d268 : T 268 = T 12 + 1 := by
    simpa using hdec 8 12 (by decide) (by decide)
  have d532 : T 532 = T 20 + 1 := by
    simpa using hdec 9 20 (by decide) (by decide)
  have inf13 : 0 ≤ T 2047 - T 5 - 1 := by
    have d69 : T 69 = T 5 + 1 := by
      simpa using hdec 6 5 (by decide) (by decide)
    have m69 : T 69 ≤ T 2047 := hmono 69 2047 (by decide)
    linarith
  have inf40 : 0 ≤ T 2047 - T 40 - 1 := by
    have m1064 : T 1064 ≤ T 2047 := hmono 1064 2047 (by decide)
    linarith
  have inf10 : 0 ≤ T 2047 - T 10 - 1 := by
    have m138 : T 138 ≤ T 2047 := hmono 138 2047 (by decide)
    linarith
  have inf12 : 0 ≤ T 2047 - T 12 - 1 := by
    have m268 : T 268 ≤ T 2047 := hmono 268 2047 (by decide)
    linarith
  have inf20 : 0 ≤ T 2047 - T 20 - 1 := by
    have m532 : T 532 ≤ T 2047 := hmono 532 2047 (by decide)
    linarith
  -- First alignment chain: H + T28 - T24 - 3 >= 0.
  have p1 : 0 ≤ T 2047 + T 28 - T 24 - 3 := by
    have s1 : T 5 + T 28 ≥ T 29 + T 4 := by
      have h := hsub 5 28
      norm_num at h
      exact h
    have m1 : T 25 ≤ T 29 := hmono 25 29 (by decide)
    linarith
  -- Symmetric chain: H + T14 - T6 - 3 >= 0.
  have p2 : 0 ≤ T 2047 + T 14 - T 6 - 3 := by
    have s2 : T 40 + T 14 ≥ T 46 + T 8 := by
      have h := hsub 40 14
      norm_num at h
      exact h
    have m2 : T 38 ≤ T 46 := hmono 38 46 (by decide)
    linarith
  have p22 : 0 ≤ 2 * T 2047 + T 14 + T 28 - T 6 - T 24 - 6 := by linarith
  -- ZY part 1: 7H - 16 + 3T24 + T6 - 2T14 - 2T28 >= 0.
  have p29 : 0 ≤ 7 * T 2047 - 16 + 3 * T 24 + T 6 - 2 * T 14 - 2 * T 28 := by
    have m18 : T 18 ≤ T 26 := hmono 18 26 (by decide)
    have eq25 : T 18 - 2 = 0 := by linarith
    have eq3 : T 4 - 1 = 0 := by linarith
    have eq4 : T 8 - 1 = 0 := by linarith
    unfold zy1 at hzy1
    linarith
  -- ZY part 2 (swapped A,B): 7H - 16 + T24 + 3T6 - 2T14 - 2T28 >= 0.
  have p30 : 0 ≤ 7 * T 2047 - 16 + T 24 + 3 * T 6 - 2 * T 14 - 2 * T 28 := by
    have m18b : T 18 ≤ T 22 := hmono 18 22 (by decide)
    have eq25 : T 18 - 2 = 0 := by linarith
    have eq3 : T 4 - 1 = 0 := by linarith
    have eq4 : T 8 - 1 = 0 := by linarith
    unfold zy2 at hzy2
    linarith
  have p31 : 0 ≤ 7 * T 2047 - 16 + 2 * T 24 + 2 * T 6 - 2 * T 14 - 2 * T 28 := by
    linarith
  linarith

end
end Round23
end NecessaryOrganizationMathlib
