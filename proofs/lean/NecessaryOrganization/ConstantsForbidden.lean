import NecessaryOrganization.JointEncoding

/-!
# NecessaryOrganization.ConstantsForbidden

Unconditional all-t constants-forbidden star theorem in list form.  Explicit
parity/quotient partitions of `Fin (4^t)` replace supplied field or
projective-family certificates; the lower bound is elementary list induction
using only edge product and nonconstancy.
-/

namespace NecessaryOrganization
namespace ConstantsForbidden

open Partition Network Graph Gstar JointEncoding

/-- Center partition class count for t>=1: 2^(2t-1). -/
def centerQ (t : Nat) : Nat := 2 ^ (2 * t - 1)

theorem pow4_eq_two_centerQ (t : Nat) (ht : 1 ≤ t) : 4 ^ t = 2 * centerQ t := by
  calc
    4 ^ t = 2 ^ (2 * t) := by
      rw [show (4 : Nat) = 2 ^ 2 by decide, ← Nat.pow_mul]
    _ = 2 ^ (2 * t - 1 + 1) := by rw [show 2 * t - 1 + 1 = 2 * t by omega]
    _ = 2 ^ (2 * t - 1) * 2 := Nat.pow_succ _ _
    _ = 2 * centerQ t := by unfold centerQ; rw [Nat.mul_comm]

def leafFn (t : Nat) : FMap (4 ^ t) (Fin 2) :=
  fun i => ⟨i.val % 2, Nat.mod_lt _ (by decide : 0 < 2)⟩

def centerFn (t : Nat) (ht : 1 ≤ t) : FMap (4 ^ t) (Fin (centerQ t)) :=
  fun i =>
    ⟨i.val / 2, by
      have hpow := pow4_eq_two_centerQ t ht
      have hi : i.val < 2 * centerQ t := by
        have := i.isLt
        omega
      exact (Nat.div_lt_iff_lt_mul (by decide : 0 < 2)).mpr (by
        rw [Nat.mul_comm]
        exact hi)⟩

def leafPart (t : Nat) : Part (4 ^ t) := normalizeNat (leafFn t)

def centerPart (t : Nat) (ht : 1 ≤ t) : Part (4 ^ t) :=
  normalizeNat (centerFn t ht)

theorem classCount_eq_of_surjective {n q : Nat} {f : FMap n (Fin q)}
    (hsurj : ∀ k : Fin q, ∃ x : Fin n, f x = k) :
    classCount f = q := by
  let L := (values f).eraseDups
  have hnod : L.Nodup := eraseDups_nodup (values f)
  have hsub1 : L ⊆ List.finRange q := by
    intro v _; exact List.mem_finRange v
  have hsub2 : List.finRange q ⊆ L := by
    intro v _
    rcases hsurj v with ⟨x, hx⟩
    rw [List.mem_eraseDups]
    rw [values]
    exact List.mem_map.mpr ⟨x, List.mem_finRange x, hx⟩
  have hle1 := List.Nodup.length_le_of_subset hnod hsub1
  have hle2 := List.Nodup.length_le_of_subset (List.nodup_finRange q) hsub2
  change L.length = q
  rw [List.length_finRange] at hle1 hle2
  omega

theorem leaf_classCount (t : Nat) (ht : 1 ≤ t) : classCount (leafPart t) = 2 := by
  unfold leafPart
  rw [classCount_normalizeNat]
  apply classCount_eq_of_surjective
  intro k
  have hk : k.val < 2 := k.isLt
  have hlt : k.val < 4 ^ t := by
    have hge : 4 ^ 1 ≤ 4 ^ t := Nat.pow_le_pow_right (by decide : 1 ≤ 4) ht
    simp at hge
    omega
  refine ⟨⟨k.val, hlt⟩, ?_⟩
  apply Fin.ext
  have hk0 : k.val = 0 ∨ k.val = 1 := by omega
  rcases hk0 with h0 | h1
  · simp [leafFn, h0]
  · simp [leafFn, h1]

theorem center_classCount (t : Nat) (ht : 1 ≤ t) :
    classCount (centerPart t ht) = centerQ t := by
  unfold centerPart
  rw [classCount_normalizeNat]
  apply classCount_eq_of_surjective
  intro k
  have hpow := pow4_eq_two_centerQ t ht
  have hklt : k.val < centerQ t := k.isLt
  have hxlt : 2 * k.val < 4 ^ t := by
    rw [hpow]
    omega
  refine ⟨⟨2 * k.val, hxlt⟩, ?_⟩
  apply Fin.ext
  simp only [centerFn]
  exact Nat.mul_div_right k.val (by decide : 0 < 2)

theorem leaf_center_meetDiscrete (t : Nat) (ht : 1 ≤ t) :
    MeetDiscrete (leafPart t) (centerPart t ht) := by
  unfold MeetDiscrete Refines meet
  intro x y h
  have hpair := (normalizeNat_kernel_iff
    (fun i : Fin (4 ^ t) => (leafPart t i, centerPart t ht i)) x y).mp h
  have hleaf : leafPart t x = leafPart t y := congrArg Prod.fst hpair
  have hcenter : centerPart t ht x = centerPart t ht y := congrArg Prod.snd hpair
  have hl : leafFn t x = leafFn t y :=
    (normalizeNat_kernel_iff (leafFn t) x y).mp hleaf
  have hc : centerFn t ht x = centerFn t ht y :=
    (normalizeNat_kernel_iff (centerFn t ht) x y).mp hcenter
  have hmod : x.val % 2 = y.val % 2 := congrArg Fin.val hl
  have hdiv : x.val / 2 = y.val / 2 := congrArg Fin.val hc
  have hx := Nat.div_add_mod x.val 2
  have hy := Nat.div_add_mod y.val 2
  have hval : x.val = y.val := by omega
  exact Fin.ext hval

def bitsOfPart {n : Nat} (p : Part n) : Nat := ceilLog2 (classCount p)

def starBits {n : Nat} (center : Part n) (leaves : List (Part n)) : Nat :=
  bitsOfPart center + (leaves.map bitsOfPart).sum

theorem edge_bits_two (t : Nat) {p q : Part (4 ^ t)} (h : MeetDiscrete p q) :
    2 * t ≤ bitsOfPart p + bitsOfPart q := by
  unfold bitsOfPart
  exact edge_bits_lower_bound h

private theorem classCount_ge_two_cost (n : Nat) (h : 2 ≤ n) : 1 ≤ ceilLog2 n := by
  unfold ceilLog2
  have hnot : ¬ n ≤ 1 := by omega
  rw [if_neg hnot]
  omega

/-- General list-form lower bound for a constants-forbidden star with
nonconstant center/leaves and discrete meets on every spoke. -/
theorem star_list_lower (t : Nat) (ht : 1 ≤ t) :
    ∀ (center : Part (4 ^ t)) (leaves : List (Part (4 ^ t))),
      2 ≤ classCount center →
      (∀ p ∈ leaves, 2 ≤ classCount p) →
      (∀ p ∈ leaves, MeetDiscrete center p) →
      1 ≤ leaves.length →
      2 * t + leaves.length - 1 ≤ starBits center leaves := by
  intro center leaves
  revert center
  induction leaves with
  | nil =>
    intro center hc hl hmeet hlen
    simp at hlen
  | cons p rest ih =>
    intro center hc hl hmeet hlen
    cases rest with
    | nil =>
      have hp : 2 ≤ classCount p := hl p (by simp)
      have hmeetp : MeetDiscrete center p := hmeet p (by simp)
      have hedge := edge_bits_two t hmeetp
      simp [starBits, bitsOfPart] at hedge ⊢
      omega
    | cons q rest2 =>
      have htail_nonzero : 1 ≤ (q :: rest2).length := by simp
      have hl_tail : ∀ r ∈ q :: rest2, 2 ≤ classCount r := by
        intro r hr; exact hl r (by simp [hr])
      have hmeet_tail : ∀ r ∈ q :: rest2, MeetDiscrete center r := by
        intro r hr; exact hmeet r (by simp [hr])
      have htail := ih center hc hl_tail hmeet_tail htail_nonzero
      have hp : 2 ≤ classCount p := hl p (by simp)
      have hpcost : 1 ≤ bitsOfPart p := by
        exact classCount_ge_two_cost _ hp
      have hfullL : 2 * t + (p :: q :: rest2).length - 1 =
          (2 * t + (q :: rest2).length - 1) + 1 := by
        simp only [List.length_cons]
        omega
      have hstar : starBits center (p :: q :: rest2) =
          bitsOfPart p + starBits center (q :: rest2) := by
        unfold starBits
        simp only [List.map_cons, List.sum_cons]
        omega
      rw [hfullL, hstar]
      have h1 : (2 * t + (q :: rest2).length - 1) + 1 ≤
          starBits center (q :: rest2) + 1 := Nat.add_le_add_right htail 1
      have h2 : starBits center (q :: rest2) + 1 ≤
          bitsOfPart p + starBits center (q :: rest2) := by omega
      exact Nat.le_trans h1 h2

private theorem ceilLog2_two : ceilLog2 2 = 1 := by decide

private theorem ceilLog2_centerQ (t : Nat) (ht : 1 ≤ t) :
    ceilLog2 (centerQ t) = 2 * t - 1 := by
  unfold centerQ
  have hk : 1 ≤ 2 * t - 1 := by omega
  -- direct power-of-two ceiling proof for k=2t-1
  unfold ceilLog2
  have hgt : ¬ 2 ^ (2 * t - 1) ≤ 1 := by
    have hge : 2 ^ 1 ≤ 2 ^ (2 * t - 1) :=
      Nat.pow_le_pow_right (by decide : 1 ≤ 2) (by omega : 1 ≤ 2 * t - 1)
    simp at hge
    omega
  rw [if_neg hgt]
  have hne : 2 ^ (2 * t - 1) - 1 ≠ 0 := by
    have hge : 2 ^ 1 ≤ 2 ^ (2 * t - 1) :=
      Nat.pow_le_pow_right (by decide : 1 ≤ 2) (by omega : 1 ≤ 2 * t - 1)
    simp at hge
    omega
  have hpow_eq : 2 ^ (2 * t - 1) = 2 ^ (2 * t - 2) * 2 := by
    have hs : 2 * t - 1 = (2 * t - 2) + 1 := by omega
    rw [hs, Nat.pow_succ]
  have hlog : Nat.log2 (2 ^ (2 * t - 1) - 1) = 2 * t - 2 := by
    rw [Nat.log2_eq_iff hne]
    constructor
    · omega
    · have pos : 0 < 2 ^ (2 * t - 2) := Nat.pow_pos (by decide : 0 < 2)
      omega
  omega

theorem star_parts_list_cost (k t : Nat) (ht : 1 ≤ t) :
    starBits (centerPart t ht) (List.replicate k (leafPart t)) = 2 * t + k - 1 := by
  unfold starBits bitsOfPart
  rw [center_classCount t ht, ceilLog2_centerQ t ht]
  have hmap : (List.replicate k (leafPart t)).map (fun p => ceilLog2 (classCount p)) =
      List.replicate k (1 : Nat) := by
    induction k with
    | zero => rfl
    | succ k ih =>
      rw [List.replicate_succ, List.map_cons, ih, List.replicate_succ]
      rw [leaf_classCount t ht, ceilLog2_two]
  rw [hmap]
  simp
  omega

theorem constants_forbidden_star_exact (k t : Nat) (hk : 1 ≤ k) (ht : 1 ≤ t) :
    (∃ (center : Part (4 ^ t)) (leaves : List (Part (4 ^ t))),
        leaves.length = k ∧
        2 ≤ classCount center ∧
        (∀ p ∈ leaves, 2 ≤ classCount p) ∧
        (∀ p ∈ leaves, MeetDiscrete center p) ∧
        starBits center leaves = 2 * t + k - 1) ∧
    (∀ (center : Part (4 ^ t)) (leaves : List (Part (4 ^ t))),
        leaves.length = k →
        2 ≤ classCount center →
        (∀ p ∈ leaves, 2 ≤ classCount p) →
        (∀ p ∈ leaves, MeetDiscrete center p) →
        2 * t + k - 1 ≤ starBits center leaves) := by
  constructor
  · refine ⟨centerPart t ht, List.replicate k (leafPart t), ?_, ?_, ?_, ?_, ?_⟩
    · simp
    · rw [center_classCount]
      unfold centerQ
      have hge : 2 ^ 1 ≤ 2 ^ (2 * t - 1) :=
        Nat.pow_le_pow_right (by decide : 1 ≤ 2) (by omega : 1 ≤ 2 * t - 1)
      simp at hge
      omega
    · intro p hp
      rw [List.mem_replicate] at hp
      rcases hp with ⟨_, rfl⟩
      rw [leaf_classCount t ht]
      omega
    · intro p hp
      rw [List.mem_replicate] at hp
      rcases hp with ⟨_, rfl⟩
      exact meetDiscrete_symm (leaf_center_meetDiscrete t ht)
    · exact star_parts_list_cost k t ht
  · intro center leaves hlen hc hl hmeet
    have hlenpos : 1 ≤ leaves.length := by omega
    have := star_list_lower t ht center leaves hc hl hmeet hlenpos
    omega

end ConstantsForbidden
end NecessaryOrganization
