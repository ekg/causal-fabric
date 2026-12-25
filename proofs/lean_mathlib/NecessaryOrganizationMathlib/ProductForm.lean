import Mathlib
import NecessaryOrganization.Graph
import NecessaryOrganization.HypergraphCollapse
import NecessaryOrganizationMathlib.ConstantsForbiddenGeneral

namespace NecessaryOrganizationMathlib
namespace ProductForm

open NecessaryOrganization Partition Network Graph Gstar JointEncoding ConstantsForbidden
open NecessaryOrganizationMathlib.ConstantsForbiddenGeneral
open scoped BigOperators

noncomputable section

private noncomputable def eState (t : Nat) : (Fin t → Fin 4) ≃ Fin (4 ^ t) :=
  Fintype.equivFinOfCardEq (by simp [Fintype.card_fun])

private def rawProd (t : Nat) (p : Part 4) : FMap (4 ^ t) (Fin (4 ^ t)) :=
  fun x => eState t (fun i : Fin t => p ((eState t).symm x i))

private def productPart (t : Nat) (p : Part 4) : TPart t :=
  normalizeNat (rawProd t p)

private theorem meetDiscrete_of_raw {n : Nat} (p q : Part n)
    (h : ∀ x y : Fin n, p x = p y → q x = q y → x = y) :
    MeetDiscrete p q := by
  unfold MeetDiscrete Refines meet
  intro x y hxy
  have hpair := (normalizeNat_kernel_iff
    (fun z : Fin n => (p z, q z)) x y).mp hxy
  have hp : p x = p y := congrArg Prod.fst hpair
  have hq : q x = q y := congrArg Prod.snd hpair
  have hxy' := h x y hp hq
  simpa [discrete] using hxy'

private theorem match0_classCount : classCount match0 = 2 := by decide
private theorem match1_classCount : classCount match1 = 2 := by decide
private theorem match2_classCount : classCount match2 = 2 := by decide

private theorem meet_m01 : MeetDiscrete match0 match1 := by
  apply meetDiscrete_of_raw match0 match1
  intro x y hx hy
  fin_cases x <;> fin_cases y <;> simp [match0, match1] at hx hy ⊢

private theorem meet_m02 : MeetDiscrete match0 match2 := by
  apply meetDiscrete_of_raw match0 match2
  intro x y hx hy
  fin_cases x <;> fin_cases y <;> simp [match0, match2] at hx hy ⊢

private theorem meet_m12 : MeetDiscrete match1 match2 := by
  apply meetDiscrete_of_raw match1 match2
  intro x y hx hy
  fin_cases x <;> fin_cases y <;> simp [match1, match2] at hx hy ⊢

private theorem productPart_meetDiscrete_iff (t : Nat) (ht : 0 < t)
    (p q : Part 4) :
    MeetDiscrete (productPart t p) (productPart t q) ↔ MeetDiscrete p q := by
  constructor
  · intro hp
    unfold MeetDiscrete Refines meet at hp ⊢
    intro a b hmeet
    let tupleA : Fin t → Fin 4 := fun _ => a
    let tupleB : Fin t → Fin 4 := fun _ => b
    let x := eState t tupleA
    let y := eState t tupleB
    have hpair_base := (normalizeNat_kernel_iff
      (fun z : Fin 4 => (p z, q z)) a b).mp hmeet
    have hpa : p a = p b := congrArg Prod.fst hpair_base
    have hqa : q a = q b := congrArg Prod.snd hpair_base
    have hrawp : rawProd t p x = rawProd t p y := by
      dsimp [rawProd, x, y]
      rw [Equiv.symm_apply_apply, Equiv.symm_apply_apply]
      congr 1
      funext i
      exact hpa
    have hrawq : rawProd t q x = rawProd t q y := by
      dsimp [rawProd, x, y]
      rw [Equiv.symm_apply_apply, Equiv.symm_apply_apply]
      congr 1
      funext i
      exact hqa
    have hpp : productPart t p x = productPart t p y :=
      (normalizeNat_kernel_iff (rawProd t p) x y).mpr hrawp
    have hpq : productPart t q x = productPart t q y :=
      (normalizeNat_kernel_iff (rawProd t q) x y).mpr hrawq
    have hmeetprod : meet (productPart t p) (productPart t q) x =
        meet (productPart t p) (productPart t q) y := by
      unfold meet
      apply (normalizeNat_kernel_iff
        (fun z : Fin (4 ^ t) => (productPart t p z, productPart t q z)) x y).mpr
      exact Prod.ext hpp hpq
    have hxy := hp x y hmeetprod
    have hxy' : x = y := by simpa [discrete] using hxy
    have htuple := (eState t).injective hxy'
    have ha := congrFun htuple ⟨0, ht⟩
    exact ha
  · intro hp
    unfold MeetDiscrete Refines meet at hp ⊢
    intro x y hmeet
    have hpair := (normalizeNat_kernel_iff
      (fun z : Fin (4 ^ t) => (productPart t p z, productPart t q z)) x y).mp hmeet
    have hpp : productPart t p x = productPart t p y := congrArg Prod.fst hpair
    have hpq : productPart t q x = productPart t q y := congrArg Prod.snd hpair
    have hrawp := (normalizeNat_kernel_iff (rawProd t p) x y).mp hpp
    have hrawq := (normalizeNat_kernel_iff (rawProd t q) x y).mp hpq
    have hfun_p := (eState t).injective hrawp
    have hfun_q := (eState t).injective hrawq
    have htuple : (eState t).symm x = (eState t).symm y := by
      funext i
      have hpi := congrFun hfun_p i
      have hqi := congrFun hfun_q i
      have hmeet_base : meet p q ((eState t).symm x i) =
          meet p q ((eState t).symm y i) := by
        unfold meet
        exact (normalizeNat_kernel_iff (fun z : Fin 4 => (p z, q z))
          ((eState t).symm x i) ((eState t).symm y i)).mpr (Prod.ext hpi hqi)
      have hdisc := hp ((eState t).symm x i) ((eState t).symm y i) hmeet_base
      simpa [discrete] using hdisc
    have hxy : x = y := by
      rw [← Equiv.apply_symm_apply (eState t) x,
          ← Equiv.apply_symm_apply (eState t) y, htuple]
    simpa [discrete] using hxy

private noncomputable def eBoolState (t : Nat) :
    (Fin t → Fin 2) ≃ Fin (2 ^ t) :=
  Fintype.equivFinOfCardEq (by simp [Fintype.card_fun])

private theorem normalize_eq_iff_p {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (p : FMap n α) (x y : Fin n) :
    Partition.normalize p x = Partition.normalize p y ↔ p x = p y := by
  constructor
  · intro h
    have hv : List.idxOf (p x) ((values p).eraseDups) =
        List.idxOf (p y) ((values p).eraseDups) := congrArg Fin.val h
    have h' : normalizeNat p x = normalizeNat p y := by
      apply Fin.ext
      simpa [Partition.normalize, Partition.normalizeNat] using hv
    exact (normalizeNat_kernel_iff p x y).mp h'
  · intro h
    apply Fin.ext
    simp [Partition.normalize, h]

private theorem classCount_productPart_of_two (t : Nat) (p : Part 4)
    (hp : classCount p = 2) :
    classCount (productPart t p) = 2 ^ t := by
  classical
  let bin : Fin 4 → Fin 2 := fun a => Fin.cast hp (Partition.normalize p a)
  let g : FMap (4 ^ t) (Fin (2 ^ t)) := fun x =>
    eBoolState t (fun i : Fin t => bin ((eState t).symm x i))
  have hg_surj : ∀ k : Fin (2 ^ t), ∃ x : Fin (4 ^ t), g x = k := by
    intro k
    let target : Fin t → Fin 2 := (eBoolState t).symm k
    have hcoord : ∀ i : Fin t, ∃ a : Fin 4, bin a = target i := by
      intro i
      let kk : Fin (classCount p) := Fin.cast hp.symm (target i)
      rcases normalize_surjective p kk with ⟨a, ha⟩
      refine ⟨a, ?_⟩
      dsimp [bin]
      rw [ha]
      dsimp [kk]
    let tuple : Fin t → Fin 4 := fun i => Classical.choose (hcoord i)
    have htuple : ∀ i, bin (tuple i) = target i :=
      fun i => Classical.choose_spec (hcoord i)
    refine ⟨eState t tuple, ?_⟩
    dsimp [g]
    rw [Equiv.symm_apply_apply]
    have hfun : (fun i : Fin t => bin (tuple i)) = target := funext htuple
    rw [hfun]
    exact Equiv.apply_symm_apply (eBoolState t) k
  have hg_count : classCount g = 2 ^ t :=
    ConstantsForbidden.classCount_eq_of_surjective hg_surj
  have hker : ∀ x y : Fin (4 ^ t),
      normalizeNat g x = normalizeNat g y ↔
        productPart t p x = productPart t p y := by
    intro x y
    rw [normalizeNat_kernel_iff g x y]
    constructor
    · intro hg
      have hbool := (eBoolState t).injective hg
      have hcoord : ∀ i : Fin t,
          normalize p ((eState t).symm x i) =
            normalize p ((eState t).symm y i) := by
        intro i
        have hbi : bin ((eState t).symm x i) = bin ((eState t).symm y i) :=
          congrFun hbool i
        exact Fin.cast_injective hp hbi
      have hraw : rawProd t p x = rawProd t p y := by
        unfold rawProd
        congr 1
        funext i
        exact (normalize_eq_iff_p p _ _).mp (hcoord i)
      exact (normalizeNat_kernel_iff (rawProd t p) x y).mpr hraw
    · intro hprod
      have hraw := (normalizeNat_kernel_iff (rawProd t p) x y).mp hprod
      have hfun := (eState t).injective hraw
      dsimp [g]
      congr 1
      funext i
      dsimp [bin]
      have hpn : normalize p ((eState t).symm x i) =
          normalize p ((eState t).symm y i) :=
        (normalize_eq_iff_p p _ _).mpr (congrFun hfun i)
      rw [hpn]
  have h1 : Refines (normalizeNat g) (productPart t p) := by
    intro x y hxy
    exact (hker x y).mp hxy
  have h2 : Refines (productPart t p) (normalizeNat g) := by
    intro x y hxy
    exact (hker x y).mpr hxy
  have hle1 := classCount_mono_of_refines h1
  have hle2 := classCount_mono_of_refines h2
  have hnorm := classCount_normalizeNat g
  omega

private theorem meetDiscrete_discrete_left (n : Nat) (p : Part n) :
    MeetDiscrete (discrete n) p := by
  unfold MeetDiscrete
  simpa [discrete] using meet_refines_left (discrete n) p

private theorem meetDiscrete_discrete_right (n : Nat) (p : Part n) :
    MeetDiscrete p (discrete n) := by
  unfold MeetDiscrete
  simpa [discrete] using meet_refines_right p (discrete n)

private def k4Edges : JointGraph 4 :=
  [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]

private def unitW4 : Fin 4 → Nat := fun _ => 1

private theorem k4_simple : ∀ e ∈ k4Edges, e.1 ≠ e.2 := by
  decide

private theorem halfCover_one_k4 : HalfIntegralCover k4Edges (fun _ : Fin 4 => 1) := by
  constructor
  · intro v; norm_num
  · intro e he
    simp [k4Edges] at he
    rcases he with rfl | rfl | rfl | rfl | rfl | rfl <;> norm_num

private theorem halfCoverCost_unit_one_k4 :
    halfCoverCost unitW4 (fun _ : Fin 4 => 1) = 4 := by
  decide

private theorem product_witness_feasible :
    JointFeasible k4Edges 2
      (fun v : Fin 4 =>
        match v.val with
        | 0 => productPart 2 match0
        | 1 => productPart 2 match1
        | 2 => productPart 2 match2
        | _ => discrete (4 ^ 2)) ∧
    (∀ v : Fin 4,
      2 ≤ classCount
        (match v.val with
         | 0 => productPart 2 match0
         | 1 => productPart 2 match1
         | 2 => productPart 2 match2
         | _ => discrete (4 ^ 2))) := by
  let pProd : Fin 4 → TPart 2 := fun v =>
    match v.val with
    | 0 => productPart 2 match0
    | 1 => productPart 2 match1
    | 2 => productPart 2 match2
    | _ => discrete (4 ^ 2)
  have hpair : ∀ u v : Fin 4, u ≠ v → MeetDiscrete (pProd u) (pProd v) := by
    intro u v huv
    fin_cases u <;> fin_cases v <;> try contradiction
    · -- 0,1
      dsimp [pProd]
      exact (productPart_meetDiscrete_iff 2 (by norm_num) match0 match1).mpr meet_m01
    · -- 0,2
      dsimp [pProd]
      exact (productPart_meetDiscrete_iff 2 (by norm_num) match0 match2).mpr meet_m02
    · -- 0,3
      dsimp [pProd]
      exact meetDiscrete_discrete_right 16 (productPart 2 match0)
    · -- 1,0
      dsimp [pProd]
      exact meetDiscrete_symm
        ((productPart_meetDiscrete_iff 2 (by norm_num) match0 match1).mpr meet_m01)
    · -- 1,2
      dsimp [pProd]
      exact (productPart_meetDiscrete_iff 2 (by norm_num) match1 match2).mpr meet_m12
    · -- 1,3
      dsimp [pProd]
      exact meetDiscrete_discrete_right 16 (productPart 2 match1)
    · -- 2,0
      dsimp [pProd]
      exact meetDiscrete_symm
        ((productPart_meetDiscrete_iff 2 (by norm_num) match0 match2).mpr meet_m02)
    · -- 2,1
      dsimp [pProd]
      exact meetDiscrete_symm
        ((productPart_meetDiscrete_iff 2 (by norm_num) match1 match2).mpr meet_m12)
    · -- 2,3
      dsimp [pProd]
      exact meetDiscrete_discrete_right 16 (productPart 2 match2)
    · -- 3,0
      dsimp [pProd]
      exact meetDiscrete_discrete_left 16 (productPart 2 match0)
    · -- 3,1
      dsimp [pProd]
      exact meetDiscrete_discrete_left 16 (productPart 2 match1)
    · -- 3,2
      dsimp [pProd]
      exact meetDiscrete_discrete_left 16 (productPart 2 match2)
  refine ⟨?_, ?_⟩
  · intro e he
    have hne : e.1 ≠ e.2 := k4_simple e he
    exact hpair e.1 e.2 hne
  · intro v
    fin_cases v <;> simp [pProd]
    · rw [classCount_productPart_of_two 2 match0 match0_classCount]; norm_num
    · rw [classCount_productPart_of_two 2 match1 match1_classCount]; norm_num
    · rw [classCount_productPart_of_two 2 match2 match2_classCount]; norm_num
    · rw [HypergraphCollapse.classCount_discrete_eq_pub]; norm_num

private theorem product_witness_cost :
    weightedCeilCost unitW4 2
      (fun v : Fin 4 =>
        match v.val with
        | 0 => productPart 2 match0
        | 1 => productPart 2 match1
        | 2 => productPart 2 match2
        | _ => discrete (4 ^ 2)) = 10 := by
  have hc0 : classCount (productPart 2 match0) = 4 := by
    rw [classCount_productPart_of_two 2 match0 match0_classCount]; norm_num
  have hc1 : classCount (productPart 2 match1) = 4 := by
    rw [classCount_productPart_of_two 2 match1 match1_classCount]; norm_num
  have hc2 : classCount (productPart 2 match2) = 4 := by
    rw [classCount_productPart_of_two 2 match2 match2_classCount]; norm_num
  have hc3 : classCount (discrete 16) = 16 := by
    rw [HypergraphCollapse.classCount_discrete_eq_pub]
  have h2 : ceilLog2 4 = 2 := by decide
  have h4 : ceilLog2 16 = 4 := by decide
  unfold weightedCeilCost sumV
  simp [List.finRange, unitW4, hc0, hc1, hc2, hc3, h2, h4]

/-- Joint versus coordinatewise/product-form distinction on K4 at t=2:
a product-form (coordinatewise replication of a one-shot base assignment)
satisfies all constants-forbidden constraints with ceiling cost 10, whereas
unrestricted joint encoding has a feasible constants-forbidden realization
with ceiling cost at most 8 (the exact optimum, as also certified by the
general constants-forbidden theorem). -/
theorem joint_beats_coordinatewise_k4_t2 :
    (∃ pJoint : Fin 4 → TPart 2,
        JointFeasible k4Edges 2 pJoint ∧
        (∀ v, 2 ≤ classCount (pJoint v)) ∧
        weightedCeilCost unitW4 2 pJoint ≤ 8) ∧
    (∃ pProd : Fin 4 → TPart 2,
        JointFeasible k4Edges 2 pProd ∧
        (∀ v, 2 ≤ classCount (pProd v)) ∧
        weightedCeilCost unitW4 2 pProd = 10) := by
  constructor
  · obtain ⟨x2, hcov, hopt, hcf⟩ :=
      constants_forbidden_general (t := 2) (by norm_num) k4Edges k4_simple
        (by norm_num : 4 ≤ 2 ^ 2) unitW4
    have hle := hopt (fun _ : Fin 4 => 1) halfCover_one_k4
    have hcost_le : halfCoverCost unitW4 x2 ≤ 4 := by
      simpa [halfCoverCost_unit_one_k4] using hle
    have hval : (∑ v : Fin 4, unitW4 v) + (2 - 1) * halfCoverCost unitW4 x2 ≤ 8 := by
      have hW : (∑ v : Fin 4, unitW4 v) = 4 := by decide
      rw [hW]
      omega
    obtain ⟨⟨pJoint, hfeas, hnon, hcost⟩, _⟩ := hcf
    refine ⟨pJoint, hfeas, hnon, ?_⟩
    rw [hcost]
    exact hval
  · refine ⟨_, product_witness_feasible.1, product_witness_feasible.2,
      product_witness_cost⟩

end
end ProductForm
end NecessaryOrganizationMathlib
