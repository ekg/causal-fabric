import Mathlib
import NecessaryOrganization.Network
import NecessaryOrganization.HypergraphCollapse

/-!
# Round-23 formalization: persistent distributed observation gap

`distributed_xor_cost_lower` proves unconditionally for every `t ≥ 0` that any
two separate local observers whose messages allow recovery of the per-copy XOR
`(Fin t -> Bool)` must each have message alphabet at least `2^t`; hence the sum
of ceiling-bit costs is at least `2t`.  A common-source observer has a
`2^t`-alphabet XOR message, cost `t`; this is the persistent
distributed-observation incompatibility example.

The general finite observation/demand model and coverage characterization live
in `Round23Model.lean`; the unconditional operational linear-code profile
reduction and Ingleton lower bound live in `Round23Linear.lean`.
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


end
end Round23
end NecessaryOrganizationMathlib
