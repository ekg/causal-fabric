import Mathlib
import NecessaryOrganizationMathlib.Projective
import NecessaryOrganizationMathlib.HalfIntegral
import NecessaryOrganization.ConstantsForbidden
import NecessaryOrganization.JointEncoding

/-!
# Mathlib-backed unconditional weighted joint-encoding law

Combines the all-`t` Galois-field projective families (`Projective.lean`) and
the fractional-to-half-integral rounding theorem (`HalfIntegral.lean`) to
discharge the supplied half-integral cover, dual certificate and projective
family hypotheses of the Round-21 weighted law, and proves unconditional clique
equality on the projective range.
-/

namespace NecessaryOrganizationMathlib
namespace JointLaw

open NecessaryOrganization Partition Network Graph Gstar JointEncoding ConstantsForbidden
open NecessaryOrganizationMathlib.Projective HalfIntegral
open scoped BigOperators

noncomputable section

private theorem list_sum_eq_fintype_sum {m : Nat} (f : Fin m → ℝ) :
    ((List.finRange m).map f).sum = ∑ i : Fin m, f i := by
  have hnod := List.nodup_finRange m
  rw [← List.sum_toFinset f hnod]
  have hto : (List.finRange m).toFinset = Finset.univ := by
    ext i
    simp only [List.mem_toFinset, Finset.mem_univ, iff_true]
    exact List.mem_finRange i
  rw [hto]

private theorem weightedCeilCost_eq_sum_real {m t : Nat} (w : Fin m → Nat)
    (p : Fin m → TPart t) :
    ((weightedCeilCost w t p : Nat) : ℝ) =
      ∑ v : Fin m, (w v : ℝ) * (ceilLog2 (classCount (p v)) : ℝ) := by
  unfold weightedCeilCost sumV
  let f : Fin m → Nat := fun v => w v * ceilLog2 (classCount (p v))
  have hcast : ∀ l : List (Fin m),
      (((l.map f).sum : Nat) : ℝ) = (l.map (fun v => (f v : ℝ))).sum := by
    intro l
    induction l with
    | nil => rfl
    | cons a as ih => simp [List.map_cons, List.sum_cons, Nat.cast_add, ih]
  change (((List.finRange m).map f).sum : ℝ) = _
  rw [hcast (List.finRange m)]
  rw [list_sum_eq_fintype_sum (fun v => (f v : ℝ))]
  apply Finset.sum_congr rfl
  intro v _
  dsimp [f]
  norm_num

private theorem halfCoverCost_eq_sum_real {m : Nat} (w x2 : Fin m → Nat) :
    ((halfCoverCost w x2 : Nat) : ℝ) =
      ∑ v : Fin m, (w v : ℝ) * (x2 v : ℝ) := by
  unfold halfCoverCost sumV
  let f : Fin m → Nat := fun v => w v * x2 v
  have hcast : ∀ l : List (Fin m),
      (((l.map f).sum : Nat) : ℝ) = (l.map (fun v => (f v : ℝ))).sum := by
    intro l
    induction l with
    | nil => rfl
    | cons a as ih => simp [List.map_cons, List.sum_cons, Nat.cast_add, ih]
  change (((List.finRange m).map f).sum : ℝ) = _
  rw [hcast (List.finRange m)]
  rw [list_sum_eq_fintype_sum (fun v => (f v : ℝ))]
  apply Finset.sum_congr rfl
  intro v _
  dsimp [f]
  norm_num

private theorem exists_optimal_half_cover {m : Nat} (G : JointGraph m)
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
  have hspec : P n0 := Nat.find_spec hP
  rcases hspec with ⟨x2, hcov, hcost⟩
  refine ⟨x2, hcov, ?_⟩
  intro y2 hy2
  have hyP : P (halfCoverCost w y2) := ⟨y2, hy2, rfl⟩
  have hle : n0 ≤ halfCoverCost w y2 := Nat.find_le hyP
  omega

private theorem directionAssignment_of_projective {m t : Nat} (G : JointGraph m)
    (hsimple : ∀ e ∈ G, e.1 ≠ e.2) (hm : m ≤ 2 ^ t + 1)
    (x2 : Fin m → Nat) (hmem : ∃ PF : ProjectiveFamily t, True) :
    ∃ da : DirectionAssignment G t x2, True := by
  rcases hmem with ⟨PF, _⟩
  let emb : Fin m → Fin (2 ^ t + 1) :=
    fun v => ⟨v.val, Nat.lt_of_lt_of_le v.isLt hm⟩
  let da : DirectionAssignment G t x2 :=
    { part := fun v => PF.dir (emb v)
      class_on_half := by
        intro v hv
        exact PF.class_count (emb v)
      edge_on_half := by
        intro e he hu hv
        have hne : e.1 ≠ e.2 := hsimple e he
        exact PF.pairwise (emb e.1) (emb e.2) (by
          intro heq
          apply hne
          exact Fin.ext (congrArg (fun x : Fin (2 ^ t + 1) => x.val) heq)) }
  exact ⟨da, trivial⟩

private theorem rounding_lower_bound {m t : Nat} (ht : 1 ≤ t) (G : JointGraph m)
    (w : Fin m → Nat) (x2opt : Fin m → Nat)
    (hopt : ∀ y2 : Fin m → Nat, HalfIntegralCover G y2 →
      halfCoverCost w x2opt ≤ halfCoverCost w y2)
    (p : Fin m → TPart t) (hp : JointFeasible G t p) :
    t * halfCoverCost w x2opt ≤ weightedCeilCost w t p := by
  classical
  let c : Fin m → Nat := fun v => ceilLog2 (classCount (p v))
  have hc_edge : ∀ e ∈ G, 2 * t ≤ c e.1 + c e.2 := by
    intro e he
    exact edge_bits_lower_bound (t := t) (p := p e.1) (q := p e.2) (hp e he)
  let y : Fin m → ℝ := fun v => min (1 : ℝ) ((c v : ℝ) / (2 * (t : ℝ)))
  have hdenpos : (0 : ℝ) < 2 * (t : ℝ) := by positivity
  have hybox : ∀ v, 0 ≤ y v ∧ y v ≤ 1 := by
    intro v
    have hc0 : (0 : ℝ) ≤ (c v : ℝ) := by positivity
    have hr0 : 0 ≤ (c v : ℝ) / (2 * (t : ℝ)) := div_nonneg hc0 hdenpos.le
    constructor
    · exact le_min zero_le_one hr0
    · exact min_le_left _ _
  have hyedge : ∀ e ∈ G, (1 : ℝ) ≤ y e.1 + y e.2 := by
    intro e he
    have hedge := hc_edge e he
    have hreal : (1 : ℝ) ≤ (c e.1 : ℝ) / (2 * (t : ℝ)) + (c e.2 : ℝ) / (2 * (t : ℝ)) := by
      have hcast : (2 * t : ℝ) ≤ (c e.1 + c e.2 : Nat) := by exact_mod_cast hedge
      rw [Nat.cast_add] at hcast
      have : ((c e.1 : ℝ) + (c e.2 : ℝ)) / (2 * (t : ℝ)) ≥ 1 := by
        rw [ge_iff_le, one_le_div hdenpos]
        linarith
      calc
        1 ≤ ((c e.1 : ℝ) + (c e.2 : ℝ)) / (2 * (t : ℝ)) := this
        _ = (c e.1 : ℝ) / (2 * (t : ℝ)) + (c e.2 : ℝ) / (2 * (t : ℝ)) := by ring
    have hminadd : min (1 : ℝ) ((c e.1 : ℝ) / (2 * (t : ℝ))) +
        min (1 : ℝ) ((c e.2 : ℝ) / (2 * (t : ℝ))) ≥ 1 := by
      set A : ℝ := (c e.1 : ℝ) / (2 * (t : ℝ))
      set B : ℝ := (c e.2 : ℝ) / (2 * (t : ℝ))
      have hA0 : 0 ≤ A := by dsimp [A]; positivity
      have hB0 : 0 ≤ B := by dsimp [B]; positivity
      by_cases hA : A ≤ 1
      · by_cases hB : B ≤ 1
        · simp [min_eq_right hA, min_eq_right hB]; linarith
        · have hB1 : 1 ≤ B := le_of_lt (lt_of_not_ge hB)
          simp [min_eq_right hA, min_eq_left hB1]; linarith
      · have hA1 : 1 ≤ A := le_of_lt (lt_of_not_ge hA)
        simp [min_eq_left hA1]; linarith
    simpa [y] using hminadd
  have hyP : y ∈ Polytope G := ⟨hybox, hyedge⟩
  obtain ⟨x2r, hcovr, hround⟩ := fractional_half_integral_rounding G w y hyP
  have hreal_round : (∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ)) / 2 ≤
      ∑ v : Fin m, (w v : ℝ) * y v := by
    simpa [obj] using hround
  have hy_le_c : (∑ v : Fin m, (w v : ℝ) * y v) ≤
      ∑ v : Fin m, (w v : ℝ) * ((c v : ℝ) / (2 * (t : ℝ))) := by
    apply Finset.sum_le_sum
    intro v _
    have hmin := min_le_right (1 : ℝ) ((c v : ℝ) / (2 * (t : ℝ)))
    have hw0 : (0 : ℝ) ≤ (w v : ℝ) := by positivity
    exact mul_le_mul_of_nonneg_left hmin hw0
  have hmul : (∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ)) * (t : ℝ) ≤
      ∑ v : Fin m, (w v : ℝ) * (c v : ℝ) := by
    have h2 : (∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ)) ≤
        ∑ v : Fin m, (w v : ℝ) * ((c v : ℝ) / (t : ℝ)) := by
      have := le_trans hreal_round hy_le_c
      -- multiply both sides by 2
      have h := mul_le_mul_of_nonneg_left this (by norm_num : (0 : ℝ) ≤ 2)
      calc
        ∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ)
            = 2 * ((∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ)) / 2) := by ring
        _ ≤ 2 * (∑ v : Fin m, (w v : ℝ) * ((c v : ℝ) / (2 * (t : ℝ)))) := h
        _ = ∑ v : Fin m, (w v : ℝ) * ((c v : ℝ) / (t : ℝ)) := by
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro v _
          field_simp
    have htpos : (0 : ℝ) < (t : ℝ) := by exact_mod_cast (lt_of_lt_of_le (by norm_num : 0 < 1) ht)
    have hsumdiv : (∑ v : Fin m, (w v : ℝ) * ((c v : ℝ) / (t : ℝ))) =
        (∑ v : Fin m, (w v : ℝ) * (c v : ℝ)) / (t : ℝ) := by
      rw [Finset.sum_div]
      apply Finset.sum_congr rfl
      intro v _
      field_simp
    calc
      (∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ)) * (t : ℝ)
          ≤ ((∑ v : Fin m, (w v : ℝ) * (c v : ℝ)) / (t : ℝ)) * (t : ℝ) := by
            rw [← hsumdiv]
            exact mul_le_mul_of_nonneg_right h2 htpos.le
      _ = ∑ v : Fin m, (w v : ℝ) * (c v : ℝ) := by field_simp
  have hcostopt_le : ((t * halfCoverCost w x2opt : Nat) : ℝ) ≤
      ((weightedCeilCost w t p : Nat) : ℝ) := by
    -- Convert Nat inequalities and real costs
    have hx2opt_le : (∑ v : Fin m, (w v : ℝ) * (x2opt v : ℝ)) ≤
        ∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ) := by
      have h := hopt x2r hcovr
      have hcast : ((halfCoverCost w x2opt : Nat) : ℝ) ≤ (halfCoverCost w x2r : Nat) := by exact_mod_cast h
      rwa [halfCoverCost_eq_sum_real w x2opt, halfCoverCost_eq_sum_real w x2r] at hcast
    have hmult_opt : (t : ℝ) * (∑ v : Fin m, (w v : ℝ) * (x2opt v : ℝ)) ≤
        (t : ℝ) * (∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ)) :=
      mul_le_mul_of_nonneg_left hx2opt_le (by positivity)
    have hc_sum : (∑ v : Fin m, (w v : ℝ) * (c v : ℝ)) =
        ((weightedCeilCost w t p : Nat) : ℝ) := by
      rw [weightedCeilCost_eq_sum_real]
    rw [Nat.cast_mul, halfCoverCost_eq_sum_real w x2opt]
    -- Now goal: t * sumReal ≤ weightedCost_cast
    calc
      (t : ℝ) * (∑ v : Fin m, (w v : ℝ) * (x2opt v : ℝ))
          ≤ (t : ℝ) * (∑ v : Fin m, (w v : ℝ) * (x2r v : ℝ)) := hmult_opt
      _ ≤ ∑ v : Fin m, (w v : ℝ) * (c v : ℝ) := by
            rw [mul_comm]; exact hmul
      _ = ((weightedCeilCost w t p : Nat) : ℝ) := hc_sum
  exact_mod_cast hcostopt_le

/-- Unconditional weighted joint-encoding law on the proved projective range.
The threshold condition `m ≤ 2^t + 1` is conservative and always holds for
sufficiently large `t`.  No half-integral, dual, projective-family or direction
assignment certificate is assumed. -/
theorem weighted_joint_encoding_law_unconditional {m t : Nat} (ht : 1 ≤ t)
    (G : JointGraph m) (hsimple : ∀ e ∈ G, e.1 ≠ e.2) (hm : m ≤ 2 ^ t + 1)
    (w : Fin m → Nat) :
    ∃ x2 : Fin m → Nat, HalfIntegralCover G x2 ∧
      CtValue G w t (t * halfCoverCost w x2) ∧
      ∀ p : Fin m → TPart t, JointFeasible G t p →
        t * halfCoverCost w x2 ≤ weightedCeilCost w t p := by
  obtain ⟨x2, hcov, hopt⟩ := exists_optimal_half_cover G w
  have hPF : ∃ PF : ProjectiveFamily t, True := by
    rcases projectiveFamily_exists t ht with ⟨PF⟩
    exact ⟨PF, trivial⟩
  obtain ⟨da, _⟩ := directionAssignment_of_projective G hsimple hm x2 hPF
  have hfeas : JointFeasible G t (coverPartition G x2 da) :=
    coverPartition_feasible G x2 hcov da
  have hcost : weightedCeilCost w t (coverPartition G x2 da) = t * halfCoverCost w x2 :=
    weightedCeilCost_coverPartition G w x2 hcov da
  have hlower : ∀ p : Fin m → TPart t, JointFeasible G t p →
      t * halfCoverCost w x2 ≤ weightedCeilCost w t p :=
    rounding_lower_bound ht G w x2 hopt
  refine ⟨x2, hcov, ?_, hlower⟩
  constructor
  · exact ⟨coverPartition G x2 da, hfeas, hcost⟩
  · intro p hp
    exact hlower p hp

/-- Unconditional clique equality on the projective range `m ≤ 2^t + 1`. -/
theorem clique_threshold_unconditional {m t : Nat} (ht : 1 ≤ t)
    (hm2 : 2 ≤ m) (hm : m ≤ 2 ^ t + 1) :
    CliqueCtValue m t (m * t) := by
  rcases projectiveFamily_exists t ht with ⟨PF⟩
  exact clique_threshold_of_projective_family PF hm2 hm

end

end JointLaw
end NecessaryOrganizationMathlib
