import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalSpatial

/-!
# Commitment-bounded local recursion

A finite commitment contract has a local state, a strict next-state operation
and a derived pass counter.  No global clock is an input.  Iterating the local
step `n` times advances the pass count by exactly `n`, and the resulting chain
is compatible with the finite causal path order.
-/

namespace NecessaryOrganizationMathlib
namespace CausalCommitment

open NecessaryOrganizationMathlib.CausalSpatial

universe u

structure CommitmentContract where
  LocalState : Type u
  next : LocalState → LocalState
  passCount : LocalState → Nat
  pass_succ : ∀ s, passCount (next s) = passCount s + 1

def runN (C : CommitmentContract) (s : C.LocalState) : Nat → C.LocalState
  | 0 => s
  | n + 1 => C.next (runN C s n)

theorem runN_passCount (C : CommitmentContract) (s : C.LocalState) (n : Nat) :
    C.passCount (runN C s n) = C.passCount s + n := by
  induction n with
  | zero => simp [runN]
  | succ n ih =>
      simp [runN, C.pass_succ, ih]
      omega

theorem commitment_pass_strict (C : CommitmentContract) (s : C.LocalState)
    {i j : Nat} (hij : i < j) :
    C.passCount (runN C s i) < C.passCount (runN C s j) := by
  rw [runN_passCount, runN_passCount]
  omega

theorem commitment_chain_pathOrder (C : CommitmentContract) (N : Nat)
    (s : C.LocalState) (i j : Fin (N + 1)) (hij : i.val < j.val) :
    pathPrec N i j ∧
      C.passCount (runN C s i.val) < C.passCount (runN C s j.val) := by
  exact ⟨hij, commitment_pass_strict C s hij⟩

/-- A local commitment run can be read as a `LocalExecution` over the finite
path event structure whenever the path indices are within the run length. -/
def commitmentLocalExecution (C : CommitmentContract) (N : Nat) :
    CausalEvent.LocalExecution (pathEventStructure N) where
  length := N
  event := fun i => i
  strict := by
    intro i j h
    exact h

theorem commitment_local_execution_advances (C : CommitmentContract) (N : Nat)
    (i j : Fin (N + 1)) (h : (i : Nat) < (j : Nat)) :
    (pathEventStructure N).prec i j :=
  (commitmentLocalExecution C N).strict i j h

end CausalCommitment
end NecessaryOrganizationMathlib
