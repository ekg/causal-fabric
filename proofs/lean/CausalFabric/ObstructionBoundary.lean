import Mathlib

/-!
# Obstruction boundaries: finite witnesses, finite obstructions, and cofinal failure

Wave-3 formal core for the Computation-as-Spacetime program, at the interface
of T3 (conflict/obstruction theory), T7 (infinite and locally finite fabrics)
and T9 (compatibility geometry).  Nothing here assumes a global clock, causal
order, geometry, or a particular dynamics: all statements are about explicitly
declared finite or infinite constraint/configuration classes.

The three load-bearing pieces are:

1. Two finite local-to-global obstructions:
   * `s2_obstruction`: an S2-like configuration-family failure in which three
     configurations are pairwise mergeable (every pairwise union is again
     admissible) but the union of the family is not admissible; and this
     family size is minimal (`s2_obstruction_minimal`).
   * `odd_cycle_parity_obstruction`: an odd-cycle parity (contextuality-style)
     family: every individual edge relation is nonempty, every pair of edge
     constraints is jointly satisfiable, and no global Boolean assignment
     exists.
2. `finite_witness_of_finite` and `compactness_of_finite`: in the declared
   finite class (finite variable set, finite value domain, arbitrary
   constraints), every unsatisfiable family has a finite unsatisfiable
   subfamily, and conversely finite-subfamily satisfiability implies a global
   section.  No acyclicity or locality of the scopes is needed.
3. `cofinal_boundary`: an explicit cofinal/infinite-domain counterexample.
   Over the infinite domain `ℕ`, the family `n ≤ x` (`n : ℕ`) has every finite
   subfamily satisfiable but no global section; in the compactification
   `WithTop ℕ` the very same local constraints admit the global section `⊤`.
   Thus finite-witness compactness fails for infinite domains and needs a
   compactness/limit-point assumption (here supplied by `WithTop`).
-/

namespace CausalFabric.ObstructionBoundary

universe u v w

/-! ## 1. Finite local-to-global obstructions -/

/-- Admissible configurations on four events: every proper subset is allowed,
but the full four-event set is not. -/
def s2Allowed : Set (Finset (Fin 4)) := {s | s ≠ Finset.univ}

/-- The minimal S2-like obstruction in this class: the three configurations
`{0}`, `{1,2}`, `{3}` are individually admissible and every pairwise union is
admissible, yet the union of the whole family is the inadmissible full set. -/
theorem s2_obstruction :
    (∀ s ∈ ({ {0}, {1, 2}, {3} } : Finset (Finset (Fin 4))), s ∈ s2Allowed) ∧
    (∀ s ∈ ({ {0}, {1, 2}, {3} } : Finset (Finset (Fin 4))),
      ∀ t ∈ ({ {0}, {1, 2}, {3} } : Finset (Finset (Fin 4))),
        s ∪ t ∈ s2Allowed) ∧
    (({ {0}, {1, 2}, {3} } : Finset (Finset (Fin 4))).biUnion id) ∉ s2Allowed := by
  refine ⟨?_, ?_, ?_⟩
  · intro s hs
    simp only [Finset.mem_insert, Finset.mem_singleton] at hs
    rcases hs with rfl | rfl | rfl <;> unfold s2Allowed <;> decide
  · intro s hs t ht
    simp only [Finset.mem_insert, Finset.mem_singleton] at hs ht
    rcases hs with rfl | rfl | rfl <;> rcases ht with rfl | rfl | rfl <;>
      unfold s2Allowed <;> decide
  · have huniv :
        (({ {0}, {1, 2}, {3} } : Finset (Finset (Fin 4))).biUnion id) = Finset.univ := by
      ext u
      fin_cases u <;> simp
    rw [huniv]
    simp [s2Allowed]

/-- No family of at most two admissible configurations can witness failure of
the S2 merge rule in this class: the three-configuration witness is exact. -/
theorem s2_obstruction_minimal
    (A : Finset (Finset (Fin 4)))
    (hA : ∀ s ∈ A, s ∈ s2Allowed)
    (hpair : ∀ s ∈ A, ∀ t ∈ A, s ∪ t ∈ s2Allowed)
    (hbad : A.biUnion id ∉ s2Allowed) :
    3 ≤ A.card := by
  by_contra h3
  have hle : A.card ≤ 2 := by omega
  interval_cases hcard : A.card
  · have h0 : A = ∅ := Finset.card_eq_zero.mp hcard
    subst h0
    simp [s2Allowed] at hbad
  · obtain ⟨s, rfl⟩ := Finset.card_eq_one.mp hcard
    have hs : s ∈ ({s} : Finset (Finset (Fin 4))) := by simp
    have hpair' := hpair s hs s hs
    simp at hbad
    exact hbad (by simpa using hpair')
  · obtain ⟨s, t, hst, rfl⟩ := Finset.card_eq_two.mp hcard
    have hs : s ∈ ({s, t} : Finset (Finset (Fin 4))) := by simp
    have ht : t ∈ ({s, t} : Finset (Finset (Fin 4))) := by simp
    have hpair' := hpair s hs t ht
    have hunion : ({s, t} : Finset (Finset (Fin 4))).biUnion id = s ∪ t := by
      ext u
      simp
    rw [hunion] at hbad
    exact hbad hpair'

/-- Edge relations of the three-cycle over `Bool`: inequality on each edge
`(0,1)`, `(1,2)`, `(2,0)`. -/
def oddCycleRel : Fin 3 → Set (Fin 3 → Bool)
  | 0 => {x | x 0 ≠ x 1}
  | 1 => {x | x 1 ≠ x 2}
  | 2 => {x | x 2 ≠ x 0}

/-- Odd-cycle parity obstruction: each edge relation is nonempty, each pair of
edges is jointly satisfiable, but there is no global Boolean assignment. -/
theorem odd_cycle_parity_obstruction :
    (∀ i : Fin 3, (oddCycleRel i).Nonempty) ∧
    (∀ i j : Fin 3, i ≠ j →
      ∃ x : Fin 3 → Bool, x ∈ oddCycleRel i ∧ x ∈ oddCycleRel j) ∧
    ¬ ∃ x : Fin 3 → Bool, ∀ i : Fin 3, x ∈ oddCycleRel i := by
  refine ⟨?_, ?_, ?_⟩
  · intro i
    refine ⟨fun v => decide (v = i), ?_⟩
    fin_cases i <;> simp [oddCycleRel]
  · intro i j hij
    fin_cases i <;> fin_cases j <;> simp_all [oddCycleRel]
    · exact ⟨fun v => decide (v = 1), by simp⟩
    · exact ⟨fun v => decide (v = 0), by simp⟩
    · exact ⟨fun v => decide (v = 1), by simp⟩
    · exact ⟨fun v => decide (v = 2), by simp⟩
    · exact ⟨fun v => decide (v = 0), by simp⟩
    · exact ⟨fun v => decide (v = 2), by simp⟩
  · rintro ⟨x, hx⟩
    have h0 : x 0 ≠ x 1 := hx 0
    have h1 : x 1 ≠ x 2 := hx 1
    have h2 : x 2 ≠ x 0 := hx 2
    cases hx0 : x 0 <;> cases hx1 : x 1 <;> cases hx2 : x 2 <;> simp_all

/-! ## 2. Finite-witness compactness in the finite class -/

/-- Declared finite class: a finite variable set `V`, a finite value domain
`α`, and an arbitrary (not necessarily local or acyclic) family of constraints
`F : ι → Set (V → α)`.  If the whole family has no global section, then a
finite subfamily already has no global section. -/
theorem finite_witness_of_finite
    {ι V α : Type*} [Fintype V] [Fintype α]
    (F : ι → Set (V → α))
    (h : ∀ x : V → α, ∃ i, x ∉ F i) :
    ∃ s : Finset ι, ∀ x : V → α, ∃ i ∈ s, x ∉ F i := by
  classical
  choose f hf using h
  refine ⟨Finset.univ.image f, ?_⟩
  intro x
  exact ⟨f x, Finset.mem_image_of_mem f (Finset.mem_univ x), hf x⟩

/-- Finite-witness compactness in the finite class: if every finite subfamily
has a global section, then the whole family has a global section. -/
theorem compactness_of_finite
    {ι V α : Type*} [Fintype V] [Fintype α]
    (F : ι → Set (V → α))
    (hfin : ∀ s : Finset ι, ∃ x : V → α, ∀ i ∈ s, x ∈ F i) :
    ∃ x : V → α, ∀ i, x ∈ F i := by
  classical
  by_contra h
  push Not at h
  obtain ⟨s, hs⟩ := finite_witness_of_finite F h
  obtain ⟨x, hx⟩ := hfin s
  obtain ⟨i, hi, hxi⟩ := hs x
  exact hxi (hx i hi)

/-! ## 3. Cofinal/infinite-domain failure of finite-witness compactness -/

/-- Cofinal unary constraints over `ℕ`: the single variable must be at least
`n`. -/
def cofinalFamily (n : ℕ) : Set (Unit → ℕ) := {x | n ≤ x ()}

/-- Every finite subfamily of the cofinal family is satisfiable in `ℕ`. -/
theorem cofinal_finite_satisfiable (s : Finset ℕ) :
    ∃ x : Unit → ℕ, ∀ n ∈ s, x ∈ cofinalFamily n := by
  refine ⟨fun _ => s.sup id, ?_⟩
  intro n hn
  exact Finset.le_sup (f := id) hn

/-- The cofinal family has no global section in `ℕ`: no single natural number
is above every natural number. -/
theorem cofinal_no_global :
    ¬ ∃ x : Unit → ℕ, ∀ n : ℕ, x ∈ cofinalFamily n := by
  rintro ⟨x, hx⟩
  have h : x () + 1 ≤ x () := hx (x () + 1)
  omega

/-- The same cofinal local constraints over the compactification `WithTop ℕ`
have a global section, namely the added top `⊤`. -/
def cofinalFamilyWithTop (n : ℕ) : Set (Unit → WithTop ℕ) :=
  {x | (n : WithTop ℕ) ≤ x ()}

theorem cofinal_global_withTop :
    ∃ x : Unit → WithTop ℕ, ∀ n : ℕ, x ∈ cofinalFamilyWithTop n := by
  refine ⟨fun _ => ⊤, ?_⟩
  intro n
  simp [cofinalFamilyWithTop]

/-- Bundled cofinal boundary: local finite satisfiability, global failure over
`ℕ`, and global reparability after adjoining the compactifying top. -/
theorem cofinal_boundary :
    (∀ s : Finset ℕ, ∃ x : Unit → ℕ, ∀ n ∈ s, x ∈ cofinalFamily n) ∧
    (¬ ∃ x : Unit → ℕ, ∀ n : ℕ, x ∈ cofinalFamily n) ∧
    (∃ x : Unit → WithTop ℕ, ∀ n : ℕ, x ∈ cofinalFamilyWithTop n) :=
  ⟨cofinal_finite_satisfiable, cofinal_no_global, cofinal_global_withTop⟩

end CausalFabric.ObstructionBoundary

#print axioms CausalFabric.ObstructionBoundary.s2_obstruction
#print axioms CausalFabric.ObstructionBoundary.s2_obstruction_minimal
#print axioms CausalFabric.ObstructionBoundary.odd_cycle_parity_obstruction
#print axioms CausalFabric.ObstructionBoundary.finite_witness_of_finite
#print axioms CausalFabric.ObstructionBoundary.compactness_of_finite
#print axioms CausalFabric.ObstructionBoundary.cofinal_boundary
