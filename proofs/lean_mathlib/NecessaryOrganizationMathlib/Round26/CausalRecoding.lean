import Mathlib

/-!
# Round-26 causal recoding counterexample

A finite-state D=1 binary source example shows that optimal compatibility,
delay and memory do not force conjugacy to the ordinary shift register under a
fixed state relabeling preserving original inputs.  The cumulative transform
`u_n = x_n + u_{n-1}` uses state-dependent input-edge relabeling instead.
-/

namespace NecessaryOrganizationMathlib
namespace Round26
namespace CausalRecoding

abbrev Pair := Fin 2 × Fin 2

def zeroPair : Pair := (⟨0, by decide⟩, ⟨0, by decide⟩)
def onePair : Pair := (⟨1, by decide⟩, ⟨0, by decide⟩)

def xor2 (a b : Fin 2) : Fin 2 :=
  ⟨(a.val + b.val) % 2, by omega⟩

def pairXor (a b : Pair) : Pair :=
  (xor2 a.1 b.1, xor2 a.2 b.2)

/-- Cumulative-input recoding transition on the previous transformed pair. -/
def cumulativeStep (s x : Pair) : Pair := pairXor s x

/-- Ordinary one-symbol shift-register transition. -/
def shiftRegisterStep (_s x : Pair) : Pair := x

lemma pairXor_zero (s : Pair) : pairXor s zeroPair = s := by
  rcases s with ⟨a, b⟩
  fin_cases a <;> fin_cases b <;> simp [pairXor, xor2, zeroPair]

/-- No fixed state relabeling preserving the original input alphabet conjugates
the cumulative transition to the ordinary shift register. -/
theorem cumulative_not_fixed_input_conjugate :
    ¬ ∃ φ : Pair ≃ Pair, ∀ s x,
      φ (cumulativeStep s x) = shiftRegisterStep (φ s) x := by
  intro h
  rcases h with ⟨φ, hφ⟩
  have hzero : ∀ s : Pair, φ s = zeroPair := by
    intro s
    have hs := hφ s zeroPair
    have hcs : cumulativeStep s zeroPair = s := by
      simpa [cumulativeStep] using pairXor_zero s
    rw [hcs] at hs
    simpa [shiftRegisterStep] using hs
  have heq : φ onePair = φ zeroPair := by
    rw [hzero onePair, hzero zeroPair]
  have : onePair = zeroPair := φ.injective heq
  simp [onePair, zeroPair] at this

end CausalRecoding
end Round26
end NecessaryOrganizationMathlib
