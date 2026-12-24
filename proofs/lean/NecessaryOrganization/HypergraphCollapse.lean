import NecessaryOrganization.JointEncoding

/-!
# NecessaryOrganization.HypergraphCollapse

Finite common-source hypergraph model with exact edge-product lower bound for
arbitrary hyperedge length, and unconditional exact collapse for the single
full-recovery edge.  General weighted fractional-cover/MDS upper bounds are
recorded in the manuscript/Lean notes as requiring finite-field/Vandermonde
infrastructure; the edge lower bound here is unconditional and all-t.
-/

namespace NecessaryOrganization
namespace HypergraphCollapse

open Partition Network Graph JointEncoding

structure Hypergraph (m : Nat) where
  edges : List (List (Fin m))

def HyperFeasible {m t : Nat} (H : Hypergraph m) (p : Fin m → Part (2 ^ t)) : Prop :=
  ∀ e ∈ H.edges, Refines (meetList (e.map p)) (discrete (2 ^ t))

def hyperCeilCost {m t : Nat} (p : Fin m → Part (2 ^ t)) : Nat :=
  (List.finRange m).map (fun v => ceilLog2 (classCount (p v))) |>.sum

private theorem classCount_top_le_one (n : Nat) : classCount (top n) ≤ 1 := by
  unfold top
  rw [classCount_normalizeNat]
  unfold classCount values
  have hmap : List.map (fun _ : Fin n => ()) (List.finRange n) =
      List.replicate n () := by
    rw [List.map_const']
    simp [List.length_finRange]
  rw [hmap]
  cases n with
  | zero => simp
  | succ k =>
    rw [List.replicate_succ, List.eraseDups_cons]
    simp

theorem classCount_discrete_eq_pub (n : Nat) : classCount (discrete n) = n := by
  unfold discrete classCount values
  have hmap : List.map id (List.finRange n) = List.finRange n := by simp
  rw [hmap]
  let L := (List.finRange n).eraseDups
  have hnod : L.Nodup := eraseDups_nodup _
  have hsub1 : L ⊆ List.finRange n := by
    intro x hx; exact List.mem_finRange x
  have hsub2 : List.finRange n ⊆ L := by
    intro x hx; rw [List.mem_eraseDups]; exact hx
  have hle1 := List.Nodup.length_le_of_subset hnod hsub1
  have hle2 := List.Nodup.length_le_of_subset (List.nodup_finRange n) hsub2
  rw [List.length_finRange] at hle1 hle2
  change L.length = n
  omega

theorem classCount_foldl_meet_le (n : Nat) (init : Part n) (ps : List (Part n)) :
    classCount (ps.foldl meet init) ≤
      classCount init * productList (ps.map classCount) := by
  induction ps generalizing init with
  | nil =>
    simp [productList]
  | cons q qs ih =>
    simp only [List.foldl_cons, List.map_cons, productList]
    have h1 := ih (meet init q)
    have h2 := classCount_meet_le_mul init q
    have h3 := Nat.mul_le_mul_right (productList (List.map classCount qs)) h2
    have h4 := Nat.le_trans h1 h3
    rw [Nat.mul_assoc] at h4
    exact h4

theorem classCount_meetList_le_product {n : Nat} (ps : List (Part n)) :
    classCount (meetList ps) ≤ productList (ps.map classCount) := by
  cases ps with
  | nil =>
    unfold meetList
    have h := classCount_top_le_one n
    simpa [productList] using h
  | cons p rest =>
    unfold meetList
    have h := classCount_foldl_meet_le n p rest
    simpa [List.map_cons, productList, Nat.mul_comm] using h

theorem list_product_ceil_le {α : Type} (l : List α) (q : α → Nat) :
    productList (l.map q) ≤
      2 ^ (l.map (fun x => ceilLog2 (q x))).sum := by
  induction l with
  | nil => simp [productList]
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons, productList, Nat.pow_add]
    have hq := ceilLog2_spec (q a)
    exact Nat.mul_le_mul hq ih


theorem ceilLog2_two_pow (k : Nat) : ceilLog2 (2 ^ k) = k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    unfold ceilLog2
    have hpowpos : 0 < 2 ^ k := Nat.pow_pos (by decide : 0 < 2)
    have hge1 : 1 ≤ 2 ^ k := by omega
    have hgt : ¬ (2 ^ (k + 1) ≤ 1) := by
      rw [Nat.pow_succ]
      have h2 : 2 ≤ 2 * 2 ^ k := by
        have := Nat.mul_le_mul_left 2 hge1
        simpa using this
      omega
    rw [if_neg hgt]
    have hsubpos : 0 < 2 ^ (k + 1) - 1 := by
      rw [Nat.pow_succ]
      have h2 : 2 ≤ 2 * 2 ^ k := by
        have := Nat.mul_le_mul_left 2 hge1
        simpa using this
      omega
    have hne : 2 ^ (k + 1) - 1 ≠ 0 := by omega
    have hlog : Nat.log2 (2 ^ (k + 1) - 1) = k := by
      rw [Nat.log2_eq_iff hne]
      constructor
      · rw [Nat.pow_succ]
        have := Nat.mul_le_mul_left 2 hge1
        omega
      · rw [Nat.pow_succ]
        have hpos := hpowpos
        omega
    omega

theorem hyperedge_ceiling_lower {m t : Nat} (H : Hypergraph m)
    (p : Fin m → Part (2 ^ t)) (hf : HyperFeasible H p)
    (e : List (Fin m)) (he : e ∈ H.edges) :
    t ≤ (e.map (fun v => ceilLog2 (classCount (p v)))).sum := by
  have href := hf e he
  have hmono := classCount_mono_of_refines href
  -- classCount (discrete (2^t)) <= classCount (meetList ...)
  have hdiscrete : classCount (discrete (2 ^ t)) = 2 ^ t := classCount_discrete_eq_pub _
  rw [hdiscrete] at hmono
  have hmeet := classCount_meetList_le_product (e.map p)
  have hmeet' : classCount (meetList (e.map p)) ≤
      productList (e.map (fun v => classCount (p v))) := by
    simpa [List.map_map, Function.comp_def] using hmeet
  have hprod := Nat.le_trans hmono hmeet'
  have hceil := list_product_ceil_le e (fun v => classCount (p v))
  have hpow : 2 ^ t ≤ 2 ^ (e.map (fun v => ceilLog2 (classCount (p v)))).sum :=
    Nat.le_trans hprod hceil
  exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp hpow

/-- Single full-recovery hyperedge exact collapse: all-t, unconditional. -/
theorem single_edge_collapse_exact (m t : Nat) (hm : 1 ≤ m) (ht : 1 ≤ t) :
    let H : Hypergraph m := { edges := [List.finRange m] }
    (∃ p : Fin m → Part (2 ^ t), HyperFeasible H p ∧ hyperCeilCost p = t) ∧
    (∀ p : Fin m → Part (2 ^ t), HyperFeasible H p → t ≤ hyperCeilCost p) := by
  intro H
  cases m with
  | zero => omega
  | succ k =>
    constructor
    · let p : Fin (k + 1) → Part (2 ^ t) := fun v =>
        if v.val = 0 then discrete (2 ^ t) else top (2 ^ t)
      have hfeas : HyperFeasible H p := by
        intro e he
        simp only [H, List.mem_singleton] at he
        subst he
        unfold meetList
        rw [List.finRange_succ]
        have hmap : List.map p ((0 : Fin (k + 1)) :: List.map Fin.succ (List.finRange k)) =
            p 0 :: List.map p (List.map Fin.succ (List.finRange k)) := rfl
        rw [hmap]
        simp only [List.foldl_cons]
        have hp0 : p 0 = discrete (2 ^ t) := by
          simp [p]
        have hfold : ∀ (init : Part (2 ^ t)) (l : List (Part (2 ^ t))),
            Refines init (discrete (2 ^ t)) →
            Refines (l.foldl meet init) (discrete (2 ^ t)) := by
          intro init l hinit
          induction l generalizing init with
          | nil => exact hinit
          | cons q qs ih =>
            simp only [List.foldl_cons]
            exact ih (meet init q)
              (refines_trans (meet_refines_left init q) hinit)
        exact hfold (p 0) (List.map p (List.map Fin.succ (List.finRange k)))
          (by rw [hp0]; exact refines_refl _)
      have hpowceil : ceilLog2 (2 ^ t) = t := ceilLog2_two_pow t
      refine ⟨p, hfeas, ?_⟩
      unfold hyperCeilCost
      have h0f : ceilLog2 (classCount (p 0)) = t := by
        simp [p, classCount_discrete_eq_pub, hpowceil]
      have hlezero : ∀ i : Fin (k + 1), i.val ≠ 0 →
          ceilLog2 (classCount (p i)) = 0 := by
        intro i hne
        have h1 : classCount (p i) ≤ 1 := by
          unfold p; simp [hne]; exact classCount_top_le_one _
        unfold ceilLog2
        by_cases hsmall : classCount (p i) ≤ 1
        · simp [hsmall]
        · omega
      rw [List.finRange_succ]
      simp only [List.map_cons, List.sum_cons]
      rw [h0f]
      have hzero : (List.map (fun i : Fin k => ceilLog2 (classCount (p i.succ)))
          (List.finRange k)).sum = 0 := by
        induction (List.finRange k) with
        | nil => rfl
        | cons a as ih =>
          simp only [List.map_cons, List.sum_cons]
          have hne : a.succ.val ≠ 0 := by simp
          rw [hlezero a.succ hne, ih]
      have hmap' : List.map (fun v : Fin (k + 1) => ceilLog2 (classCount (p v)))
          (List.map Fin.succ (List.finRange k)) =
          List.map (fun i : Fin k => ceilLog2 (classCount (p i.succ))) (List.finRange k) := by
        rw [List.map_map]; rfl
      rw [hmap', hzero]
      omega
    · intro p hf
      have he : List.finRange (k + 1) ∈ H.edges := by simp [H]
      have h := hyperedge_ceiling_lower H p hf (List.finRange (k + 1)) he
      simpa [hyperCeilCost] using h

end HypergraphCollapse
end NecessaryOrganization
