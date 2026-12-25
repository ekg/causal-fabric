import Mathlib
import NecessaryOrganization.HypergraphCollapse

namespace NecessaryOrganizationMathlib
namespace MDS

open NecessaryOrganization HypergraphCollapse
open scoped BigOperators

noncomputable section

private theorem coeff_zero_of_roots {F : Type} [Field F] {R : Nat}
    (d : Fin R → F) (α : Fin R → F) (hα : Function.Injective α)
    (h0 : ∀ j : Fin R, ∑ k : Fin R, d k * α j ^ k.val = 0) : d = 0 := by
  cases R with
  | zero => funext k; exact Fin.elim0 k
  | succ R' =>
    let P : Polynomial F := ∑ k : Fin (R'+1), Polynomial.monomial k.val (d k)
    have hdeg : P.natDegree < R'+1 := by
      have hle : P.natDegree ≤ R' := by
        apply Polynomial.natDegree_sum_le_of_forall_le
        intro k hk
        have hk : k.val ≤ R' := by have := k.isLt; omega
        exact (Polynomial.natDegree_monomial_le (d k) (m := k.val)).trans hk
      omega
    have hP : P = 0 := by
      apply Polynomial.eq_zero_of_natDegree_lt_card_of_eval_eq_zero P hα
      · intro j
        dsimp [P]
        rw [Polynomial.eval_finsetSum]
        simp only [Polynomial.eval_monomial]
        simpa [mul_comm] using h0 j
      · simpa using hdeg
    funext k
    have hcoeff := congrArg (fun q : Polynomial F => q.coeff k.val) hP
    dsimp [P] at hcoeff
    rw [Polynomial.finsetSum_coeff] at hcoeff
    simp only [Polynomial.coeff_monomial] at hcoeff
    have hsingle : (∑ i : Fin (R' + 1), (Finsupp.single i.val (d i) : ℕ →₀ F) k.val) = d k := by
      rw [Finset.sum_eq_single k]
      · simp
      · intro b hb hbk
        rw [Finsupp.single_eq_of_ne]
        intro h
        exact hbk (Fin.ext h.symm)
      · intro hk; exact (hk (Finset.mem_univ _)).elim
    rw [hsingle] at hcoeff
    simpa using hcoeff

/-- Any R distinct evaluation points determine an R-dimensional Vandermonde
linear map, for an arbitrary finite field and arbitrary `M` coordinates. -/
theorem mds_linear_injective {F : Type} [Field F] {R M : Nat}
    (α : Fin M → F) (hα : Function.Injective α)
    (rows : Fin R → Fin M) (hrows : Function.Injective rows) :
    Function.Injective (fun d : Fin R → F =>
      fun j : Fin R => ∑ k : Fin R, d k * (α (rows j)) ^ k.val) := by
  intro d e hde
  let diff : Fin R → F := d - e
  have hdiff_zero : ∀ j : Fin R, ∑ k : Fin R, diff k * (α (rows j)) ^ k.val = 0 := by
    intro j
    have h := congrFun hde j
    -- h: sum d * ... = sum e * ...
    calc
      ∑ k : Fin R, diff k * (α (rows j)) ^ k.val
          = (∑ k : Fin R, d k * (α (rows j)) ^ k.val) -
              (∑ k : Fin R, e k * (α (rows j)) ^ k.val) := by
                rw [← Finset.sum_sub_distrib]
                apply Finset.sum_congr rfl
                intro k _
                simp [diff]
                ring
      _ = 0 := by
        have h' : (∑ k : Fin R, d k * (α (rows j)) ^ k.val) =
            (∑ k : Fin R, e k * (α (rows j)) ^ k.val) := h
        rw [h', sub_self]
  have hdiff : diff = 0 := by
    apply coeff_zero_of_roots diff (fun j => α (rows j))
    · exact hα.comp hrows
    · intro j
      have := hdiff_zero j
      -- commutativity already same summand order
      exact this
  funext k
  have hd := congrFun hdiff k
  have : d k - e k = 0 := by simpa [diff] using hd
  exact sub_eq_zero.mp this

end

end MDS
end NecessaryOrganizationMathlib
