import Mathlib
import NecessaryOrganization.Network
import NecessaryOrganization.HypergraphCollapse

/-!
# Round-23 finite distributed-observation/demand model

Formalizes the operational model used in Round 23:
* finite source coordinates and t independent copies (`Source n t`);
* local deterministic encoders depending only on each observer's observed
  coordinate subset;
* heterogeneous demands with target set, side-information set, and decoder
  observer set;
* zero-error feasibility, weighted ceiling-bit cost, `CtCeil` and `Cinfty`;
* the relaxation-tier names;
* the coordinate coverage iff feasibility characterization and the exact cost
  theorem for single-demand disjoint observations.
-/

namespace NecessaryOrganizationMathlib
namespace Round23Model

open NecessaryOrganization Partition Network HypergraphCollapse
open scoped BigOperators

noncomputable section

abbrev Source (n t : Nat) := Fin t → Fin n → Bool

def dependsOnlyOn {n t : Nat} (O : Finset (Fin n)) (x y : Source n t) : Prop :=
  ∀ r i, i ∈ O → x r i = y r i

def agreesOn {n t : Nat} (O : Finset (Fin n)) (x y : Source n t) : Prop :=
  ∀ r i, i ∈ O → x r i = y r i

structure Demand (n m : Nat) where
  target : Finset (Fin n)
  sideInfo : Finset (Fin n)
  decoder : Finset (Fin m)

structure ObsInstance (n m : Nat) where
  obs : Fin m → Finset (Fin n)
  demands : List (Demand n m)

structure LocalEncoder {n t : Nat} (O : Finset (Fin n)) (q : Nat) where
  toFun : Source n t → Fin q
  q_pos : 0 < q
  obs_only : ∀ x y, dependsOnlyOn O x y → toFun x = toFun y

structure Realization {n m : Nat} (I : ObsInstance n m) (t : Nat)
    (q : Fin m → Nat) where
  msg : (v : Fin m) → LocalEncoder (I.obs v) (q v)
  feasible : ∀ d ∈ I.demands, ∀ x y : Source n t,
    agreesOn d.sideInfo x y →
    (∀ v, v ∈ d.decoder → (msg v).toFun x = (msg v).toFun y) →
    agreesOn d.target x y

/-- Weighted ceiling-bit cost of a message alphabet profile. -/
def weightedCeilCost {m : Nat} (w : Fin m → Nat) (q : Fin m → Nat) : Nat :=
  ∑ v : Fin m, w v * ceilLog2 (q v)

/-- Finite-block ceiling cost as the infimum of feasible realizations. -/
def CtCeil {n m : Nat} (I : ObsInstance n m) (t : Nat)
    (w : Fin m → Nat) : ℝ :=
  sInf { c : ℝ | ∃ q : Fin m → Nat,
    (∃ _ : Realization I t q, True) ∧ c = (weightedCeilCost w q : ℝ) }

/-- Asymptotic compatible rate predicate: eventually feasible at rate `c+ε`. -/
def AsymptoticRate {n m : Nat} (I : ObsInstance n m) (w : Fin m → Nat)
    (c : ℝ) : Prop :=
  ∀ ε : ℝ, 0 < ε → ∃ T : Nat, ∀ t : Nat, T ≤ t →
    ∃ q : Fin m → Nat, (∃ _ : Realization I t q, True) ∧
      (weightedCeilCost w q : ℝ) ≤ (t : ℝ) * (c + ε)

/-- Asymptotic compatible organization value (`C_infty`) as infimum of
eventually attainable linear rates. -/
def Cinfty {n m : Nat} (I : ObsInstance n m) (w : Fin m → Nat) : ℝ :=
  sInf { c : ℝ | AsymptoticRate I w c }

/-- Relaxation/operational hierarchy levels used by Round 23. -/
inductive RelaxationTier where
  | cardinalityCut
  | shannon
  | nonShannon
  | operational
  | asymptotic
deriving DecidableEq, Repr

def RelaxationTier.rank : RelaxationTier → Nat
  | .cardinalityCut => 0
  | .shannon => 1
  | .nonShannon => 2
  | .operational => 3
  | .asymptotic => 4

theorem relaxation_tier_order :
    RelaxationTier.rank .cardinalityCut < RelaxationTier.rank .shannon ∧
    RelaxationTier.rank .shannon < RelaxationTier.rank .nonShannon ∧
    RelaxationTier.rank .nonShannon < RelaxationTier.rank .operational ∧
    RelaxationTier.rank .operational < RelaxationTier.rank .asymptotic := by
  simp [RelaxationTier.rank]

/-- Coverage condition for coordinate-target demands. -/
def Covered {n m : Nat} (I : ObsInstance n m) (d : Demand n m) : Prop :=
  ∀ i ∈ d.target \ d.sideInfo, ∃ v ∈ d.decoder, i ∈ I.obs v

def Coverage {n m : Nat} (I : ObsInstance n m) : Prop :=
  ∀ d ∈ I.demands, Covered I d

theorem coverage_necessary {n m t : Nat} (I : ObsInstance n m) (ht : 0 < t)
    (q : Fin m → Nat) (R : Realization I t q) : Coverage I := by
  classical
  intro d hd i hi
  rw [Finset.mem_sdiff] at hi
  obtain ⟨hiT, hiS⟩ := hi
  by_contra hno
  push_neg at hno
  let r0 : Fin t := ⟨0, ht⟩
  let x : Source n t := fun _ _ => false
  let y : Source n t := fun r j => if r = r0 ∧ j = i then true else false
  have hside : agreesOn d.sideInfo x y := by
    intro r j hj
    have hji : j ≠ i := by
      intro hji
      apply hiS
      rw [← hji]; exact hj
    simp [x, y, hji]
  have hmsg : ∀ v, v ∈ d.decoder → (R.msg v).toFun x = (R.msg v).toFun y := by
    intro v hv
    apply (R.msg v).obs_only
    intro r j hj
    have hji : j ≠ i := by
      intro hji
      apply hno v hv
      rw [← hji]; exact hj
    simp [x, y, hji]
  have htarget := R.feasible d hd x y hside hmsg r0 i hiT
  simp [x, y, r0] at htarget

private theorem card_fun_bool_pow (t : Nat) (S : Finset (Fin n)) :
    Fintype.card (Fin t → {i : Fin n // i ∈ S} → Bool) =
      2 ^ (t * S.card) := by
  rw [Fintype.card_fun]
  rw [Fintype.card_fun]
  simp only [Fintype.card_fin, Fintype.card_bool, Fintype.card_coe]
  rw [← Nat.pow_mul, Nat.mul_comm S.card t]

/-- Sufficiency of coordinate coverage: raw forwarding of observed source bits. -/
theorem coverage_sufficient {n m t : Nat} (I : ObsInstance n m)
    (hcov : Coverage I) :
    ∃ q : Fin m → Nat, ∃ R : Realization I t q, True := by
  classical
  let q : Fin m → Nat := fun v =>
    Fintype.card (Fin t → {i : Fin n // i ∈ I.obs v} → Bool)
  have hqpos : ∀ v, 0 < q v := by
    intro v
    dsimp [q]
    exact Fintype.card_pos_iff.mpr ⟨fun _ _ => false⟩
  let e : ∀ v, (Fin t → {i : Fin n // i ∈ I.obs v} → Bool) ≃ Fin (q v) :=
    fun v => Fintype.equivFinOfCardEq rfl
  let msg : ∀ v : Fin m, LocalEncoder (I.obs v) (q v) := fun v =>
    { toFun := fun x => e v (fun r (i : I.obs v) => x r i.1)
      q_pos := hqpos v
      obs_only := by
        intro x y hxy
        have hEq : (fun r (i : I.obs v) => x r i.1) =
            (fun r (i : I.obs v) => y r i.1) := by
          funext r i
          exact hxy r i.1 i.2
        exact congrArg (e v) hEq }
  refine ⟨q, ⟨msg, ?_⟩, trivial⟩
  intro d hd x y hside hmsg r i hiT
  by_cases hiSide : i ∈ d.sideInfo
  · exact hside r i hiSide
  · have hiDiff : i ∈ d.target \ d.sideInfo := Finset.mem_sdiff.mpr ⟨hiT, hiSide⟩
    obtain ⟨v, hv, hiObs⟩ := hcov d hd i hiDiff
    have hm := hmsg v hv
    have hproj : (fun r (j : I.obs v) => x r j.1) =
        (fun r (j : I.obs v) => y r j.1) := (e v).injective hm
    exact congrFun (congrFun hproj r) ⟨i, hiObs⟩

/-- Coordinate coverage iff finite deterministic realizability (t>0). -/
theorem coverage_iff {n m t : Nat} (I : ObsInstance n m) (ht : 0 < t) :
    (∃ q : Fin m → Nat, ∃ R : Realization I t q, True) ↔ Coverage I := by
  constructor
  · rintro ⟨q, R, _⟩
    exact coverage_necessary I ht q R
  · intro h
    exact coverage_sufficient I h

private theorem ceilLog2_lower_of_pow_le {t n : Nat} (h : 2 ^ t ≤ n) :
    t ≤ ceilLog2 n := by
  have hs := ceilLog2_spec n
  have hp : 2 ^ t ≤ 2 ^ ceilLog2 n := le_trans h hs
  exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp hp

/-- Side information and target are disjoint for a demand. -/
def SideDisjoint {n m : Nat} (d : Demand n m) : Prop :=
  ∀ i : Fin n, i ∈ d.sideInfo → i ∉ d.target

/-- Decoder observations are pairwise disjoint on the target coordinates. -/
def DisjointTargetObs {n m : Nat} (I : ObsInstance n m) (d : Demand n m) : Prop :=
  ∀ i ∈ d.target, ∀ v1 ∈ d.decoder, ∀ v2 ∈ d.decoder,
    i ∈ I.obs v1 → i ∈ I.obs v2 → v1 = v2

/-- Lower bound for the exact single-demand disjoint-observation cost. -/
theorem single_demand_disjoint_lower {n m t : Nat} (I : ObsInstance n m)
    (d : Demand n m) (w : Fin m → Nat) (q : Fin m → Nat)
    (R : Realization I t q) (ht : 0 < t) (hd : d ∈ I.demands)
    (hside : SideDisjoint d) (hdisj : DisjointTargetObs I d) :
    t * (∑ v ∈ d.decoder, w v * (d.target ∩ I.obs v).card) ≤
      weightedCeilCost w q := by
  classical
  have hterm : ∀ v ∈ d.decoder,
      t * (d.target ∩ I.obs v).card ≤ ceilLog2 (q v) := by
    intro v hv
    let S : Finset (Fin n) := d.target ∩ I.obs v
    let P := Fin t → {i : Fin n // i ∈ S} → Bool
    let stateOf : P → Source n t := fun z r i =>
      if h : i ∈ S then z r ⟨i, h⟩ else false
    let f : P → Fin (q v) := fun z => (R.msg v).toFun (stateOf z)
    have hinj : Function.Injective f := by
      intro z1 z2 hz
      let x := stateOf z1
      let y := stateOf z2
      have hSideEq : agreesOn d.sideInfo x y := by
        intro r j hj
        have hjNotS : j ∉ S := by
          intro hjS
          have hjT : j ∈ d.target := (Finset.mem_inter.mp hjS).1
          exact hside j hj hjT
        simp [x, y, stateOf, hjNotS]
      have hMsgEq : ∀ u, u ∈ d.decoder → (R.msg u).toFun x = (R.msg u).toFun y := by
        intro u hu
        by_cases huv : u = v
        · subst u
          exact hz
        · apply (R.msg u).obs_only
          intro r j hj
          have hjNotS : j ∉ S := by
            intro hjS
            have hjT : j ∈ d.target := (Finset.mem_inter.mp hjS).1
            have hjV : j ∈ I.obs v := (Finset.mem_inter.mp hjS).2
            have hvu : v = u := hdisj j hjT v hv u hu hjV hj
            exact huv hvu.symm
          simp [x, y, stateOf, hjNotS]
      have hTarg := R.feasible d hd x y hSideEq hMsgEq
      funext r i
      have hti : i.1 ∈ d.target := (Finset.mem_inter.mp i.2).1
      have h := hTarg r i.1 hti
      simpa [x, y, stateOf, i.2] using h
    have hcard : Fintype.card P ≤ Fintype.card (Fin (q v)) :=
      Fintype.card_le_of_injective f hinj
    have hPcard : Fintype.card P = 2 ^ (t * S.card) := by
      dsimp [P]
      exact card_fun_bool_pow t S
    rw [hPcard, Fintype.card_fin] at hcard
    have hpow := ceilLog2_lower_of_pow_le hcard
    simpa [Nat.mul_comm] using hpow
  have hsum1 : ∑ v ∈ d.decoder, w v * (t * (d.target ∩ I.obs v).card) ≤
      ∑ v ∈ d.decoder, w v * ceilLog2 (q v) := by
    apply Finset.sum_le_sum
    intro v hv
    exact Nat.mul_le_mul_left (w v) (hterm v hv)
  have hsum2 : ∑ v ∈ d.decoder, w v * ceilLog2 (q v) ≤
      ∑ v : Fin m, w v * ceilLog2 (q v) := by
    have hsub : d.decoder ⊆ Finset.univ := Finset.subset_univ _
    exact Finset.sum_le_sum_of_subset_of_nonneg hsub (by
      intro v hv1 hv2
      exact Nat.zero_le (w v * ceilLog2 (q v)))
  have hleft : t * (∑ v ∈ d.decoder, w v * (d.target ∩ I.obs v).card) =
      ∑ v ∈ d.decoder, w v * (t * (d.target ∩ I.obs v).card) := by
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro v hv
    ring
  unfold weightedCeilCost
  rw [hleft]
  exact le_trans hsum1 hsum2

/-- Exact upper construction for a single-demand instance with all observers in
the decoder set and disjoint target observations. -/
theorem single_demand_disjoint_upper {n m t : Nat} (I : ObsInstance n m)
    (d : Demand n m) (w : Fin m → Nat) (ht : 0 < t)
    (hdem : I.demands = [d]) (hside : SideDisjoint d)
    (hdisj : DisjointTargetObs I d)
    (hdec_all : ∀ v : Fin m, v ∈ d.decoder) (hcov : Covered I d) :
    ∃ q : Fin m → Nat, ∃ R : Realization I t q,
      weightedCeilCost w q =
        t * (∑ v ∈ d.decoder, w v * (d.target ∩ I.obs v).card) := by
  classical
  let S : Fin m → Finset (Fin n) := fun v => d.target ∩ I.obs v
  let q : Fin m → Nat := fun v => 2 ^ (t * (S v).card)
  let e : ∀ v, (Fin t → {i : Fin n // i ∈ S v} → Bool) ≃ Fin (q v) := fun v =>
    Fintype.equivFinOfCardEq (card_fun_bool_pow t (S v))
  let msg : ∀ v : Fin m, LocalEncoder (I.obs v) (q v) := fun v =>
    { toFun := fun x => e v (fun r (i : S v) => x r i.1)
      q_pos := by dsimp [q]; positivity
      obs_only := by
        intro x y hxy
        have hEq : (fun r (i : S v) => x r i.1) =
            (fun r (i : S v) => y r i.1) := by
          funext r i
          exact hxy r i.1 (Finset.mem_inter.mp i.2).2
        exact congrArg (e v) hEq }
  refine ⟨q, ⟨msg, ?_⟩, ?_⟩
  · intro d' hd' x y hSideEq hMsgEq r i hiT
    have hd_eq : d' = d := by
      simp [hdem] at hd'
      exact hd'
    subst d'
    have hiNotSide : i ∉ d.sideInfo := by
      intro hiS
      exact hside i hiS hiT
    have hiDiff : i ∈ d.target \ d.sideInfo := Finset.mem_sdiff.mpr ⟨hiT, hiNotSide⟩
    obtain ⟨v, hv, hiObs⟩ := hcov i hiDiff
    have hm := hMsgEq v hv
    have hproj : (fun r (j : S v) => x r j.1) =
        (fun r (j : S v) => y r j.1) := (e v).injective hm
    have hiS : i ∈ S v := Finset.mem_inter.mpr ⟨hiT, hiObs⟩
    exact congrFun (congrFun hproj r) ⟨i, hiS⟩
  · have hdec_univ : d.decoder = Finset.univ := Finset.eq_univ_of_forall hdec_all
    unfold weightedCeilCost
    calc
      ∑ v : Fin m, w v * ceilLog2 (q v)
          = ∑ v : Fin m, w v * (t * (d.target ∩ I.obs v).card) := by
            apply Finset.sum_congr rfl
            intro v hv
            have hc : ceilLog2 (q v) = t * (d.target ∩ I.obs v).card := by
              dsimp [q, S]
              rw [HypergraphCollapse.ceilLog2_two_pow]
            rw [hc]
      _ = t * (∑ v : Fin m, w v * (d.target ∩ I.obs v).card) := by
            rw [Finset.mul_sum]
            apply Finset.sum_congr rfl
            intro v hv
            ring
      _ = t * (∑ v ∈ d.decoder, w v * (d.target ∩ I.obs v).card) := by
            rw [hdec_univ]

end
end Round23Model
end NecessaryOrganizationMathlib
