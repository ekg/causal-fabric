import Mathlib

/-!
# Round-25 endogenous causal-network trace invariants

Finite local pass chains induce strict causal order; independent trace events
commute under linear-extension permutation; observable scheduling symbols are
explicitly charged in the observation alphabet.
-/

namespace NecessaryOrganizationMathlib
namespace Round25
namespace CausalNetworkTrace

def localPrec {k : Nat} (i j : Fin k) : Prop := i.val < j.val

theorem localPrec_irrefl {k : Nat} (i : Fin k) : ¬ localPrec i i := by
  simp [localPrec]

theorem localPrec_trans {k : Nat} {i j l : Fin k}
    (hij : localPrec i j) (hjl : localPrec j l) : localPrec i l := by
  simp only [localPrec] at hij hjl ⊢
  omega

theorem localPrec_asymmetric {k : Nat} {i j : Fin k}
    (h : localPrec i j) : ¬ localPrec j i := by
  simp only [localPrec] at h ⊢
  omega

/-- Two independent event labels commute as a trace under extension order. -/
theorem independent_trace_commutation (a b : Nat) :
    ([a, b] : List Nat).Perm [b, a] := (List.Perm.swap a b []).symm

/-- Send-before-receive message order is strict and cannot reverse. -/
def messageCausalOrder (send recv : Nat) : Prop := send < recv

theorem message_order_not_reversed {s r : Nat} (h : messageCausalOrder s r) :
    ¬ messageCausalOrder r s := by
  simp only [messageCausalOrder] at h ⊢
  omega

/-- Observation alphabet with an explicit scheduling/order symbol of size `k`:
base source-pair alphabet size `q^2` multiplies by `k`; leaving order uncharged
would suppress that factor. -/
theorem charged_order_alphabet_card (q k : Nat) :
    Fintype.card (Fin q × Fin q × Fin k) = q * q * k := by
  simp [Fintype.card_prod, mul_assoc]

/-- A four-state two-bit source with an extra binary order symbol has eight
observable trace classes; the same source without charging order has four. -/
theorem binary_order_channel_count :
    Fintype.card (Fin 2 × Fin 2 × Fin 2) = 8 ∧
      Fintype.card (Fin 2 × Fin 2) = 4 := by
  simp


/-- General cut-residual compatibility predicate: distinct residual histories
must be separated by every pair of declared stream observations through a
state/residual factor. -/
def CutResidualCompatible {H S Obs : Type} {m : Nat}
    (stateOf : H → S) (obs : Fin m → S → Obs) : Prop :=
  ∀ i j : Fin m, i ≠ j → ∀ h h' : H, h ≠ h' →
    (obs i (stateOf h), obs j (stateOf h)) ≠
      (obs i (stateOf h'), obs j (stateOf h'))

/-- Any state/residual factor realizing a pairwise-compatible family is
injective on the residual histories, yielding the general cut memory lower
bound `|H| ≤ |S|`. -/
theorem cut_residual_state_injective {H S Obs : Type} {m : Nat}
    (stateOf : H → S) (obs : Fin m → S → Obs)
    (hcomp : CutResidualCompatible stateOf obs)
    {i j : Fin m} (hij : i ≠ j) : Function.Injective stateOf := by
  intro h h' heq
  by_contra hne
  exact hcomp i j hij h h' hne (by rw [heq])

end CausalNetworkTrace
end Round25
end NecessaryOrganizationMathlib
