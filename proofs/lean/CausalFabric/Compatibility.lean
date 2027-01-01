import Mathlib

/-!
# Finite constraint families, global sections, and gluing obstructions

This file formalizes a small, self-contained core of the Wave-1 compatibility
reports (A3, C3, F4, J1) for the Computation-as-Spacetime program:

* finite constraint families and global sections;
* pairwise consistency of local relations (database/sheaf sense: equality of
  projections on overlaps);
* the parity-triangle counterexample: three binary constraints on
  `{0,1}`, `{1,2}`, `{0,2}` that are pairwise consistent (indeed every
  overlap projection is full) and have no global section;
* a positive acyclic (two-bag path) gluing theorem: for nonempty local
  relations on two scopes, pairwise projection consistency on the overlap
  yields a global section, provided the relations are local to their scopes;
* automatic gluing of a pairwise-agreeing family of local sections.

No global clock, order, geometry, or dynamics is supplied.  `Rel i` is a
predicate on total assignments `V → α`; `local_scope` records that it depends
only on the coordinates in `scope i`.  This is a purely extensional device:
it is equivalent to a relation on local assignments on `scope i`.
-/

namespace CausalFabric.Compatibility

universe u v w

variable {V : Type u} {α : Type v}

/-- Two assignments agree on a scope. -/
def AgreesOn (s : Finset V) (x y : V → α) : Prop :=
  ∀ v ∈ s, x v = y v

lemma agreesOn_refl (s : Finset V) (x : V → α) : AgreesOn s x x :=
  fun _ _ => rfl

lemma agreesOn_symm {s : Finset V} {x y : V → α}
    (h : AgreesOn s x y) : AgreesOn s y x :=
  fun v hv => (h v hv).symm

lemma agreesOn_trans {s : Finset V} {x y z : V → α}
    (hxy : AgreesOn s x y) (hyz : AgreesOn s y z) : AgreesOn s x z :=
  fun v hv => (hxy v hv).trans (hyz v hv)

/-- `g` lies in the projection of `R` to `s`: some member of `R` agrees with
`g` on the coordinates in `s`. -/
def Proj (s : Finset V) (R : Set (V → α)) (g : V → α) : Prop :=
  ∃ f ∈ R, AgreesOn s f g

/-- A finite family of local relations on scopes.  `local_scope` says that
membership in `Rel i` is determined by the coordinates in `scope i`. -/
structure ConstraintFamily (V : Type u) (α : Type v) (ι : Type w)
    [DecidableEq V] where
  /-- The scope (set of variables) of each local constraint. -/
  scope : ι → Finset V
  /-- The local relation, represented extensionally on total assignments. -/
  Rel : ι → Set (V → α)
  /-- Locality: `Rel i` depends only on `scope i`. -/
  local_scope : ∀ i (x y : V → α), AgreesOn (scope i) x y →
    (x ∈ Rel i ↔ y ∈ Rel i)

namespace ConstraintFamily

variable [DecidableEq V] (F : ConstraintFamily V α ι)

/-- A global section: an assignment satisfying every local constraint. -/
def Global (x : V → α) : Prop :=
  ∀ i, x ∈ F.Rel i

/-- Every local relation is nonempty (non-vacuous local consistency). -/
def NonemptyLocals : Prop :=
  ∀ i, (F.Rel i).Nonempty

/-- Pairwise consistency in the database/sheaf sense: on every overlap
`scope i ∩ scope j`, the two local relations have the same projection. -/
def PairwiseConsistent : Prop :=
  ∀ i j (g : V → α),
    Proj (F.scope i ∩ F.scope j) (F.Rel i) g ↔
    Proj (F.scope i ∩ F.scope j) (F.Rel j) g

/-- A family of local sections that agree pairwise on overlaps. -/
def CompatibleFamily (f : ι → V → α) : Prop :=
  (∀ i, f i ∈ F.Rel i) ∧
    ∀ i j v, v ∈ F.scope i → v ∈ F.scope j → f i v = f j v

end ConstraintFamily

/-! ## Positive results: gluing on a tree/path and sheaf gluing -/

/-- Two-bag tree gluing (a path of length two, or a tree with two nodes).
If two local relations are non-vacuous, local to their scopes, and have the
same projection on the overlap, then a global section exists.  No acyclicity
of a *causal* graph is assumed: the hypothesis is exactly acyclicity of the
constraint cover (a join tree with two bags). -/
theorem glue_two
    [DecidableEq V] (s₀ s₁ : Finset V) (R₀ R₁ : Set (V → α))
    (h0 : R₀.Nonempty)
    (hloc0 : ∀ x y : V → α, AgreesOn s₀ x y → (x ∈ R₀ ↔ y ∈ R₀))
    (hloc1 : ∀ x y : V → α, AgreesOn s₁ x y → (x ∈ R₁ ↔ y ∈ R₁))
    (hpc : ∀ g : V → α,
      Proj (s₀ ∩ s₁) R₀ g ↔ Proj (s₀ ∩ s₁) R₁ g) :
    ∃ x : V → α, x ∈ R₀ ∧ x ∈ R₁ := by
  rcases h0 with ⟨f0, hf0⟩
  have hp : Proj (s₀ ∩ s₁) R₀ f0 :=
    ⟨f0, hf0, agreesOn_refl _ _⟩
  obtain ⟨f1, hf1, hag⟩ := (hpc f0).mp hp
  let x : V → α := fun v => if v ∈ s₀ then f0 v else f1 v
  have hx0 : AgreesOn s₀ x f0 := by
    intro v hv
    simp [x, hv]
  have hx1 : AgreesOn s₁ x f1 := by
    intro v hv
    by_cases hv0 : v ∈ s₀
    · have hag' := hag v (Finset.mem_inter.mpr ⟨hv0, hv⟩)
      simpa [x, hv0] using hag'.symm
    · simp [x, hv0]
  exact ⟨x, (hloc0 x f0 hx0).mpr hf0, (hloc1 x f1 hx1).mpr hf1⟩

/-- Acyclic control in the simplest Boolean path setting: two binary
constraints `P` on `(a,b)` and `Q` on `(b,c)`.  If `P` is nonempty and the
`b`-projections agree for every value of `b`, then a global triple exists.
This is the elementary path instance of the Beeri-Fagin-Maier-Yannakakis
acyclicity theorem; no cyclic or higher-order compatibility is needed. -/
theorem path_gluing_bool (P Q : Bool → Bool → Prop)
    (hne : ∃ a b, P a b)
    (hpc : ∀ b : Bool, (∃ a : Bool, P a b) ↔ (∃ c : Bool, Q b c)) :
    ∃ a b c : Bool, P a b ∧ Q b c := by
  rcases hne with ⟨a, b, hab⟩
  obtain ⟨c, hc⟩ := (hpc b).mp ⟨a, hab⟩
  exact ⟨a, b, c, hab, hc⟩

/-- Automatic gluing of a pairwise-agreeing family of local sections when the
scopes cover all variables.  This is the "separation" half of the sheaf
formalism: compatible local data determine a global section (existence of
compatible data is the substantive hypothesis). -/
theorem glue_of_compatible
    [DecidableEq V] (F : ConstraintFamily V α ι)
    (hcover : ∀ v : V, ∃ i, v ∈ F.scope i)
    {f : ι → V → α} (hf : F.CompatibleFamily f) :
    ∃ x : V → α, F.Global x := by
  classical
  let x : V → α := fun v => f (Classical.choose (hcover v)) v
  have hx : ∀ i, AgreesOn (F.scope i) x (f i) := by
    intro i v hv
    have hmem : v ∈ F.scope (Classical.choose (hcover v)) :=
      Classical.choose_spec (hcover v)
    exact hf.2 (Classical.choose (hcover v)) i v hmem hv
  refine ⟨x, ?_⟩
  intro i
  exact (F.local_scope i x (f i) (hx i)).mpr (hf.1 i)

/-! ## The parity-triangle obstruction -/

/-- Scopes of the three edges of the triangle on `Fin 3`. -/
def parityScope : Fin 3 → Finset (Fin 3)
  | 0 => {0, 1}
  | 1 => {1, 2}
  | 2 => {0, 2}

/-- Local relations: `a = b`, `b ≠ c`, `a = c`.  Over `Bool` these are the
relations `R₁ = {(0,0),(1,1)}`, `R₂ = {(0,1),(1,0)}`, `R₃ = {(0,0),(1,1)}`
of A3/C3 (with coordinates `(A,B)`, `(B,C)`, `(A,C)`). -/
def parityRel : Fin 3 → Set (Fin 3 → Bool)
  | 0 => {x | x 0 = x 1}
  | 1 => {x | x 1 ≠ x 2}
  | 2 => {x | x 0 = x 2}

theorem parity_local (i : Fin 3) (x y : Fin 3 → Bool)
    (h : AgreesOn (parityScope i) x y) :
    (x ∈ parityRel i ↔ y ∈ parityRel i) := by
  fin_cases i <;> simp [AgreesOn, parityScope, parityRel] at h ⊢ <;> simp_all

/-- The parity family as a `ConstraintFamily`. -/
def parityFam : ConstraintFamily (Fin 3) Bool (Fin 3) where
  scope := parityScope
  Rel := parityRel
  local_scope := parity_local

/-- Every local relation of the parity triangle is nonempty. -/
theorem parity_nonempty : parityFam.NonemptyLocals := by
  intro i
  fin_cases i
  · exact ⟨fun _ => false, by simp [parityFam, parityRel]⟩
  · exact ⟨fun v : Fin 3 => if v = 2 then true else false,
      by simp [parityFam, parityRel]⟩
  · exact ⟨fun _ => false, by simp [parityFam, parityRel]⟩

/-- No global section of the parity triangle. -/
theorem parity_no_global : ¬ ∃ x : Fin 3 → Bool, parityFam.Global x := by
  rintro ⟨x, hx⟩
  have h0 : x 0 = x 1 := hx 0
  have h1 : x 1 ≠ x 2 := hx 1
  have h2 : x 0 = x 2 := hx 2
  exact h1 (h0.symm.trans h2)

/-- On each scope, every prescribed value at one coordinate extends to a
local section.  This is the projection-universality fact behind pairwise
consistency of the parity triangle. -/
theorem parity_proj_singleton (i v : Fin 3) (hv : v ∈ parityScope i)
    (g : Fin 3 → Bool) : Proj {v} (parityRel i) g := by
  fin_cases i <;> fin_cases v <;> simp [parityScope] at hv
  · -- i = 0, v = 0: `a = b`, prescribe `a`
    exact ⟨fun _ => g 0, by simp [parityRel], by
      intro w hw; simp at hw; subst hw; simp⟩
  · -- i = 0, v = 1: `a = b`, prescribe `b`
    exact ⟨fun _ => g 1, by simp [parityRel], by
      intro w hw; simp at hw; subst hw; simp⟩
  · -- i = 1, v = 1: `b ≠ c`, prescribe `b`
    refine ⟨fun w : Fin 3 => if w = 2 then !(g 1) else g 1, ?_, ?_⟩
    · simp [parityRel]
    · intro w hw; simp at hw; subst hw
      simp
  · -- i = 1, v = 2: `b ≠ c`, prescribe `c`
    refine ⟨fun w : Fin 3 => if w = 1 then !(g 2) else g 2, ?_, ?_⟩
    · simp [parityRel]
    · intro w hw; simp at hw; subst hw
      simp
  · -- i = 2, v = 0: `a = c`, prescribe `a`
    exact ⟨fun _ => g 0, by simp [parityRel], by
      intro w hw; simp at hw; subst hw; simp⟩
  · -- i = 2, v = 2: `a = c`, prescribe `c`
    exact ⟨fun _ => g 2, by simp [parityRel], by
      intro w hw; simp at hw; subst hw; simp⟩

/-- Distinct parity scopes meet in exactly one vertex. -/
theorem parity_overlap_singleton {i j : Fin 3} (hij : i ≠ j) :
    ∃ v : Fin 3, parityScope i ∩ parityScope j = {v} := by
  fin_cases i <;> fin_cases j <;> simp_all [parityScope]

/-- The parity triangle is pairwise consistent. -/
theorem parity_pairwise : parityFam.PairwiseConsistent := by
  intro i j g
  by_cases hij : i = j
  · subst hij
    exact Iff.rfl
  obtain ⟨v, hv⟩ := parity_overlap_singleton hij
  have hvi : v ∈ parityScope i := by
    have hmem : v ∈ parityScope i ∩ parityScope j := by rw [hv]; simp
    exact (Finset.mem_inter.mp hmem).1
  have hvj : v ∈ parityScope j := by
    have hmem : v ∈ parityScope i ∩ parityScope j := by rw [hv]; simp
    exact (Finset.mem_inter.mp hmem).2
  change Proj (parityScope i ∩ parityScope j) (parityRel i) g ↔
    Proj (parityScope i ∩ parityScope j) (parityRel j) g
  rw [hv]
  exact iff_of_true (parity_proj_singleton i v hvi g)
    (parity_proj_singleton j v hvj g)

/-- Bundled parity-triangle witness: local nonemptiness, pairwise consistency,
and absence of a global section. -/
theorem parity_triangle_witness :
    parityFam.NonemptyLocals ∧ parityFam.PairwiseConsistent ∧
      ¬ ∃ x : Fin 3 → Bool, parityFam.Global x :=
  ⟨parity_nonempty, parity_pairwise, parity_no_global⟩

/-! ## A finite non-geometric boundary: no supplied order is used

The parity witness is a constraint hypergraph (a triangle), not a causal
order.  `glue_two` shows that on an acyclic two-bag cover the same kind of
local data always glues; `parity_triangle_witness` shows that the cycle
allows pairwise-consistent data with no global section.  This is the exact
finite separation recorded in A3/C3/F4: order-typed local views have only
cyclic obstructions, while value-typed constraints allow parity/cohomological
obstructions even when all pairwise projections agree. -/

end CausalFabric.Compatibility

#print axioms CausalFabric.Compatibility.glue_two
#print axioms CausalFabric.Compatibility.path_gluing_bool
#print axioms CausalFabric.Compatibility.glue_of_compatible
#print axioms CausalFabric.Compatibility.parity_triangle_witness
#print axioms CausalFabric.Compatibility.parity_pairwise
#print axioms CausalFabric.Compatibility.parity_no_global
