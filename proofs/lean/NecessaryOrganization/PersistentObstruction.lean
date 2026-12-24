import NecessaryOrganization.ConstantsForbidden
import NecessaryOrganization.HypergraphCollapse
import NecessaryOrganization.Realization

/-!
# NecessaryOrganization.PersistentObstruction

Unconditional all-t persistent observation-topology obstruction: distributed
local encoders seeing separate t-bit sources need 2t bits to jointly recover
their modular sum, while a common-source encoder needs t bits.
-/

namespace NecessaryOrganization
namespace PersistentObstruction

open Partition Network Graph JointEncoding ConstantsForbidden HypergraphCollapse Realization

def zeroFin {N : Nat} (hN : 0 < N) : Fin N := ⟨0, hN⟩

def addMod (N : Nat) (hN : 0 < N) (x y : Fin N) : Fin N :=
  ⟨(x.val + y.val) % N, Nat.mod_lt _ hN⟩

def RecoverMod {N : Nat} (hN : 0 < N) (p q : Part N) : Prop :=
  ∀ x y x' y' : Fin N, p x = p x' → q y = q y' →
    addMod N hN x y = addMod N hN x' y'

private theorem addMod_right_zero {N : Nat} (hN : 0 < N) (x : Fin N) :
    addMod N hN x (zeroFin hN) = x := by
  apply Fin.ext
  unfold addMod zeroFin
  simp [Nat.mod_eq_of_lt x.isLt]

private theorem addMod_left_zero {N : Nat} (hN : 0 < N) (y : Fin N) :
    addMod N hN (zeroFin hN) y = y := by
  apply Fin.ext
  unfold addMod zeroFin
  simp [Nat.mod_eq_of_lt y.isLt]

private theorem injective_of_recover {N : Nat} (hN : 0 < N) {p q : Part N}
    (hr : RecoverMod hN p q) : ∀ x x' : Fin N, p x = p x' → x = x' := by
  intro x x' hpx
  have h := hr x (zeroFin hN) x' (zeroFin hN) hpx rfl
  rw [addMod_right_zero hN x, addMod_right_zero hN x'] at h
  exact h

private theorem injective_right_of_recover {N : Nat} (hN : 0 < N) {p q : Part N}
    (hr : RecoverMod hN p q) : ∀ y y' : Fin N, q y = q y' → y = y' := by
  intro y y' hqy
  have h := hr (zeroFin hN) y (zeroFin hN) y' rfl hqy
  rw [addMod_left_zero hN y, addMod_left_zero hN y'] at h
  exact h

private theorem nodup_map_of_injective {α β : Type} {f : α → β}
    (h : ∀ a b : α, f a = f b → a = b) :
    ∀ l : List α, l.Nodup → (l.map f).Nodup := by
  intro l
  induction l with
  | nil => intro _; simp
  | cons a as ih =>
    intro hn
    rw [List.map_cons, List.nodup_cons]
    rw [List.nodup_cons] at hn
    constructor
    · intro hmem
      rcases List.mem_map.mp hmem with ⟨b, hb, hfb⟩
      have hba : b = a := h b a hfb
      subst hba
      exact hn.1 hb
    · exact ih hn.2

private theorem classCount_eq_card_of_injective_part {N : Nat} {p : Part N}
    (hinj : ∀ x x' : Fin N, p x = p x' → x = x') :
    classCount p = N := by
  let V := values p
  have hVnod : V.Nodup := by
    unfold V values
    exact nodup_map_of_injective hinj (List.finRange N) (List.nodup_finRange N)
  let L := V.eraseDups
  have hLnod : L.Nodup := eraseDups_nodup V
  have hsub1 : L ⊆ V := by intro v hv; exact List.mem_eraseDups.mp hv
  have hsub2 : V ⊆ L := by intro v hv; rw [List.mem_eraseDups]; exact hv
  have hle1 := List.Nodup.length_le_of_subset hLnod hsub1
  have hle2 := List.Nodup.length_le_of_subset hVnod hsub2
  have hlenV : V.length = N := by
    unfold V values
    simp [List.length_map, List.length_finRange]
  change L.length = N
  omega

theorem distributed_mod_sum_lower (t : Nat) (ht : 1 ≤ t) :
    let N := 2 ^ t
    ∀ p q : Part N, RecoverMod (Nat.pow_pos (by decide : 0 < 2)) p q →
      2 * t ≤ bitsOfPart p + bitsOfPart q := by
  intro N p q hr
  have hN : 0 < N := Nat.pow_pos (by decide : 0 < 2)
  have hp : classCount p = N :=
    classCount_eq_card_of_injective_part (injective_of_recover hN hr)
  have hq : classCount q = N :=
    classCount_eq_card_of_injective_part (injective_right_of_recover hN hr)
  unfold bitsOfPart
  rw [hp, hq]
  have hNpow : N = 2 ^ t := rfl
  rw [hNpow, ceilLog2_two_pow]
  omega

def pairRep {N : Nat} (hN : 0 < N) (a b : Fin N) : Fin (N * N) :=
  ⟨a.val * N + b.val, by
    have ha := a.isLt
    have hb := b.isLt
    have h2 : a.val * N + N ≤ N * N := by
      have hle : a.val + 1 ≤ N := by omega
      have hm := Nat.mul_le_mul_right N hle
      have hsucc : a.val * N + N = (a.val + 1) * N := by rw [Nat.succ_mul]
      rw [hsucc]
      exact hm
    omega⟩

def sumTarget (N : Nat) (hN : 0 < N) (z : Fin (N * N)) : Fin N :=
  ⟨(z.val / N + z.val % N) % N, Nat.mod_lt _ hN⟩

def sumTargetPart (N : Nat) (hN : 0 < N) : Part (N * N) :=
  normalizeNat (sumTarget N hN)

private theorem sumTarget_pairRep {N : Nat} (hN : 0 < N) (a b : Fin N) :
    sumTarget N hN (pairRep hN a b) = addMod N hN a b := by
  apply Fin.ext
  change ((a.val * N + b.val) / N + (a.val * N + b.val) % N) % N =
      (a.val + b.val) % N
  have hval : a.val * N + b.val = b.val + a.val * N := by omega
  have hdiv : (a.val * N + b.val) / N = a.val := by
    rw [hval, Nat.add_mul_div_right b.val a.val hN]
    have hb0 : b.val / N = 0 := Nat.div_eq_of_lt b.isLt
    rw [hb0]
    omega
  have hmod : (a.val * N + b.val) % N = b.val := by
    rw [hval, Nat.add_mul_mod_self_right b.val a.val N]
    exact Nat.mod_eq_of_lt b.isLt
  rw [hdiv, hmod]

theorem sumTargetPart_classCount (t : Nat) (ht : 1 ≤ t) :
    classCount (sumTargetPart (2 ^ t) (Nat.pow_pos (by decide : 0 < 2))) = 2 ^ t := by
  have hN : 0 < 2 ^ t := Nat.pow_pos (by decide : 0 < 2)
  unfold sumTargetPart
  rw [classCount_normalizeNat]
  apply classCount_eq_of_surjective
  intro k
  refine ⟨pairRep hN k (zeroFin hN), ?_⟩
  rw [sumTarget_pairRep, addMod_right_zero]

def DeterminesTarget {n N : Nat} (target : Fin n → Fin N) (p : Part n) : Prop :=
  ∀ x y : Fin n, p x = p y → target x = target y

theorem sumTargetPart_determines (t : Nat) (ht : 1 ≤ t) :
    let N := 2 ^ t
    let hN : 0 < N := Nat.pow_pos (by decide : 0 < 2)
    DeterminesTarget (sumTarget N hN) (sumTargetPart N hN) := by
  intro N hN x y hxy
  unfold sumTargetPart at hxy
  exact (normalizeNat_kernel_iff (sumTarget N hN) x y).mp hxy

private theorem classCount_ge_sumTarget (N : Nat) (hN : 0 < N)
    (p : Part (N * N))
    (hdet : DeterminesTarget (sumTarget N hN) p) :
    N ≤ classCount p := by
  let reps : List (Fin N) := List.finRange N
  let vals : List (Fin (N * N)) := reps.map (fun k => p (pairRep hN k (zeroFin hN)))
  have hinj : ∀ k j : Fin N,
      p (pairRep hN k (zeroFin hN)) = p (pairRep hN j (zeroFin hN)) → k = j := by
    intro k j hpk
    have ht := hdet _ _ hpk
    rw [sumTarget_pairRep, sumTarget_pairRep,
      addMod_right_zero hN, addMod_right_zero hN] at ht
    exact ht
  have hvals_nod : vals.Nodup := by
    exact nodup_map_of_injective hinj reps (List.nodup_finRange N)
  have hsub : vals ⊆ (values p).eraseDups := by
    intro v hv
    rcases List.mem_map.mp hv with ⟨k, _, hk⟩
    rw [List.mem_eraseDups]
    rw [values]
    exact List.mem_map.mpr ⟨pairRep hN k (zeroFin hN), List.mem_finRange _, hk⟩
  have hle := List.Nodup.length_le_of_subset hvals_nod hsub
  have hlen : vals.length = N := by
    unfold vals reps
    simp [List.length_map, List.length_finRange]
  change N ≤ (values p).eraseDups.length
  omega

theorem common_source_mod_sum_exact (t : Nat) (ht : 1 ≤ t) :
    let N := 2 ^ t
    let hN : 0 < N := Nat.pow_pos (by decide : 0 < 2)
    (∃ p : Part (N * N), DeterminesTarget (sumTarget N hN) p ∧ bitsOfPart p = t) ∧
    (∀ p : Part (N * N), DeterminesTarget (sumTarget N hN) p → t ≤ bitsOfPart p) := by
  intro N hN
  have hNpow : N = 2 ^ t := rfl
  constructor
  · refine ⟨sumTargetPart N hN, sumTargetPart_determines t ht, ?_⟩
    unfold bitsOfPart
    rw [sumTargetPart_classCount t ht, ceilLog2_two_pow]
  · intro p hdet
    have hgeN := classCount_ge_sumTarget N hN p hdet
    have hlePow : classCount p ≤ 2 ^ ceilLog2 (classCount p) := ceilLog2_spec _
    have hpow : 2 ^ t ≤ 2 ^ ceilLog2 (classCount p) := by
      rw [← hNpow]
      exact Nat.le_trans hgeN hlePow
    exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp hpow

/-- Combined persistent-gap theorem: distributed local encoders cost at least
2t bits, while the common-source optimum is exactly t. -/
theorem distributed_vs_common_persistent_gap (t : Nat) (ht : 1 ≤ t) :
    let N := 2 ^ t
    let hN : 0 < N := Nat.pow_pos (by decide : 0 < 2)
    (∀ p q : Part N, RecoverMod hN p q → 2 * t ≤ bitsOfPart p + bitsOfPart q) ∧
    (∃ p : Part (N * N), DeterminesTarget (sumTarget N hN) p ∧ bitsOfPart p = t) ∧
    (∀ p : Part (N * N), DeterminesTarget (sumTarget N hN) p → t ≤ bitsOfPart p) := by
  intro N hN
  exact ⟨distributed_mod_sum_lower t ht,
    (common_source_mod_sum_exact t ht).1,
    (common_source_mod_sum_exact t ht).2⟩

end PersistentObstruction
end NecessaryOrganization
