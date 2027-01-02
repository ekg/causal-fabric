import Mathlib

/-!
# Quantum observer boundary: diagonal embedding, pinching retraction, and what fails

Wave-4 formal core for the Computation-as-Spacetime program at the boundary
between a classical definite/possibility fabric and a finite-dimensional
operator layer.  It formalizes the finite-dimensional part of Wave-3 T8
Proposition 1 (the diagonal embedding/pinching retraction) and Wave-2 T4's
warning that the classical diagonal shadow is neither canonical nor a
definite-order decomposition.

Nothing here assumes a global clock, causal order, geometry, dynamics, or a
quantum-gravity lift.  All definitions are finite-dimensional and rational;
the same definitions work over `ℝ` (and any commutative ring with `0`), and the
concrete witnesses are rational matrices.

The load-bearing results are:

1. `pinch_diagEmbed`: `Π ∘ E = id` on finite tables (`pinch_comp_diagEmbed`).
2. `diagEmbed_injective`: `E` is injective, hence the diagonal sector is a
   faithful copy of the classical table space.
3. `pinch_manyToOne`: two distinct *valid* toy states (the maximally mixed
   state and the pure `|+⟩` projector) have the same pinched distribution;
   thus the retraction is many-to-one and loses coherence.
4. `pinch_basisDependent`: the same rational pure state has pinch
   `(9/25, 16/25)` in the standard pointer basis and `(1, 0)` in a rational
   orthonormal basis; the embedding/pinching depends on a chosen pointer basis
   and is not canonical.
5. `pinch_not_multiplicative`: coherences that vanish under `pinch` contribute
   to the diagonal of a product; hence `E ∘ Π` is not a multiplicative
   retraction and the classical layer is not a quotient functor on composition.

The final section states, without axiomatizing, what fails for definite-order
and multipartite classicality: the retraction lands in the diagonal sector but
does not carry a definite causal order; for three or more parties a logically
consistent diagonal classical process need not be a mixture of definite orders
(Baumeler–Wolf); and the diagonal shadow does not determine the operator.
-/

namespace CausalFabric.QuantumObserverBoundary

universe u v

/-! ## 1. Diagonal embedding and pinching on finite tables and matrices -/

/-- The diagonal embedding `E` of a finite classical table `p : ι → α` into
the finite matrix algebra, `E(p) = ∑ i, p i • |i⟩⟨i|`.

It depends on the chosen pointer basis/index set `ι`; see
`pinch_basisDependent` below. -/
def diagEmbed {ι : Type u} {α : Type v} [DecidableEq ι] [Zero α] (p : ι → α) : Matrix ι ι α :=
  Matrix.diagonal p

/-- The pinching retraction `Π(X) = diag(X)` reading off the pointer
probabilities. -/
def pinch {ι : Type u} {α : Type v} (X : Matrix ι ι α) : ι → α :=
  Matrix.diag X

/-- `Π ∘ E = id` on finite classical tables. -/
@[simp]
theorem pinch_diagEmbed {ι : Type u} {α : Type v} [DecidableEq ι] [Zero α]
    (p : ι → α) : pinch (diagEmbed p) = p :=
  Matrix.diag_diagonal p

/-- The composite `Π ∘ E` is the identity map on tables. -/
@[simp]
theorem pinch_comp_diagEmbed {ι : Type u} {α : Type v} [DecidableEq ι] [Zero α] :
    (pinch (ι := ι) (α := α)) ∘ (diagEmbed (ι := ι) (α := α)) = id := by
  funext p
  exact pinch_diagEmbed p

/-- The diagonal embedding is injective: its image is a faithful copy of the
classical table space. -/
theorem diagEmbed_injective {ι : Type u} {α : Type v} [DecidableEq ι] [Zero α] :
    Function.Injective (diagEmbed (ι := ι) (α := α)) :=
  Function.LeftInverse.injective (fun p => pinch_diagEmbed p)

/-- The diagonal/classical sector of the finite matrix algebra: the range of
the diagonal embedding.  For the rational toy family this contains all
pointer-diagonal tables, including mixtures of deterministic diagonal tables. -/
def DiagonalSector (d : ℕ) : Set (Matrix (Fin d) (Fin d) ℚ) :=
  Set.range (diagEmbed (ι := Fin d) (α := ℚ))

/-! ## 2. A toy finite process/state family

We model a toy finite classical family as probability vectors on `d` outcomes,
and the corresponding operator family as rational positive semidefinite
matrices of trace one.  These are the finite-dimensional objects on which the
state-level part of T8 Proposition 1 lives; no general process-matrix
realizability claim is made here. -/

/-- Toy finite classical family: rational probability vectors on `d` outcomes. -/
def classicalFamily (d : ℕ) : Set (Fin d → ℚ) :=
  {p | (∀ i, 0 ≤ p i) ∧ ∑ i, p i = 1}

/-- Toy finite operator family: rational positive semidefinite matrices of
trace one (finite-dimensional density/state operators). -/
def operatorFamily (d : ℕ) : Set (Matrix (Fin d) (Fin d) ℚ) :=
  {X | X.PosSemidef ∧ Matrix.trace X = 1}

/-- The diagonal embedding maps the toy classical family into the toy operator
family. -/
theorem diagEmbed_mem_operatorFamily {d : ℕ} {p : Fin d → ℚ}
    (hp : p ∈ classicalFamily d) : diagEmbed p ∈ operatorFamily d := by
  refine ⟨?_, ?_⟩
  · exact Matrix.posSemidef_diagonal_iff.mpr hp.1
  · simp [diagEmbed, Matrix.trace_diagonal, hp.2]

/-- Pinching maps the toy operator family back into the toy classical family
(diagonal entries of a positive semidefinite matrix are nonnegative and sum to
its trace). -/
theorem pinch_mem_classicalFamily {d : ℕ} {X : Matrix (Fin d) (Fin d) ℚ}
    (hX : X ∈ operatorFamily d) : pinch X ∈ classicalFamily d := by
  refine ⟨fun i => hX.1.diag_nonneg, ?_⟩
  rw [show ∑ i, pinch X i = Matrix.trace X by simp [pinch, Matrix.trace, Matrix.diag]]
  exact hX.2

/-- On the toy families, `Π` is a left inverse to `E`. -/
theorem pinch_diagEmbed_mem {d : ℕ} {p : Fin d → ℚ}
    (_hp : p ∈ classicalFamily d) : pinch (diagEmbed p) = p :=
  pinch_diagEmbed p

/-! ## 3. Concrete witnesses: many-to-one and non-canonicality -/

/-- The maximally mixed rational qubit state `(1/2) I`. -/
def mixedState : Matrix (Fin 2) (Fin 2) ℚ :=
  diagEmbed ![1 / 2, 1 / 2]

/-- The pure rational `|+⟩` state projector `(1/2) [[1,1],[1,1]]`. -/
def purePlus : Matrix (Fin 2) (Fin 2) ℚ :=
  (1 / 2 : ℚ) • Matrix.vecMulVec (fun _ : Fin 2 => (1 : ℚ)) (fun _ => (1 : ℚ))

theorem mixedState_mem : mixedState ∈ operatorFamily 2 := by
  apply diagEmbed_mem_operatorFamily
  refine ⟨?_, ?_⟩ <;> norm_num [classicalFamily]

theorem purePlus_mem : purePlus ∈ operatorFamily 2 := by
  constructor
  · -- `(1/2) • vecMulVec 1 1` is positive semidefinite.
    have hv : (Matrix.vecMulVec (fun _ : Fin 2 => (1 : ℚ)) (fun _ => (1 : ℚ))).PosSemidef := by
      simpa using Matrix.posSemidef_vecMulVec_self_star (fun _ : Fin 2 => (1 : ℚ))
    have hsm : ((1 / 2 : ℚ) • Matrix.vecMulVec (fun _ : Fin 2 => (1 : ℚ))
        (fun _ => (1 : ℚ))).PosSemidef :=
      hv.smul (by norm_num)
    exact hsm
  · simp [purePlus, Matrix.trace, Matrix.diag, Matrix.vecMulVec]

theorem mixedState_ne_purePlus : mixedState ≠ purePlus := by
  intro h
  have h01 := congrFun (congrFun h 0) 1
  simp [mixedState, purePlus, diagEmbed, Matrix.diagonal, Matrix.vecMulVec] at h01

theorem pinch_mixedState : pinch mixedState = ![1 / 2, 1 / 2] := by
  simp [mixedState]

theorem pinch_purePlus : pinch purePlus = ![1 / 2, 1 / 2] := by
  ext i
  fin_cases i <;> simp [purePlus, pinch, Matrix.diag, Matrix.vecMulVec]

theorem mixedState_mem_diagonalSector : mixedState ∈ DiagonalSector 2 :=
  ⟨![1 / 2, 1 / 2], rfl⟩

/-- The pure `|+⟩` state is coherent (not diagonal), so it lies outside the
diagonal/classical sector even though its pinch is a perfectly good classical
table. -/
theorem purePlus_not_diagonalSector : purePlus ∉ DiagonalSector 2 := by
  rintro ⟨p, hp⟩
  have h01 := congrFun (congrFun hp 0) 1
  simp [purePlus, diagEmbed, Matrix.vecMulVec] at h01

/-- Both toy states are valid and distinct, yet their pinched classical tables
agree: the retraction is many-to-one and forgets coherence. -/
theorem pinch_manyToOne :
    mixedState ∈ operatorFamily 2 ∧ purePlus ∈ operatorFamily 2 ∧
      mixedState ≠ purePlus ∧ pinch mixedState = pinch purePlus := by
  refine ⟨mixedState_mem, purePlus_mem, mixedState_ne_purePlus, ?_⟩
  rw [pinch_mixedState, pinch_purePlus]

/-- In particular, pinching is not injective on the toy operator family. -/
theorem pinch_not_injective :
    ¬ Function.Injective (pinch (ι := Fin 2) (α := ℚ)) := by
  intro hinj
  have h := hinj (show pinch mixedState = pinch purePlus from by
    rw [pinch_mixedState, pinch_purePlus])
  exact mixedState_ne_purePlus h

/-- Rational orthogonal change of pointer basis: rotation by the 3-4-5 angle,
`(1/5) [[3,4],[-4,3]]`.  All entries and matrix products are rational. -/
def rotation : Matrix (Fin 2) (Fin 2) ℚ :=
  !![3 / 5, 4 / 5; -4 / 5, 3 / 5]

/-- The transpose of `rotation` as an explicit matrix. -/
def rotationT : Matrix (Fin 2) (Fin 2) ℚ :=
  !![3 / 5, -4 / 5; 4 / 5, 3 / 5]

theorem transpose_rotation : Matrix.transpose rotation = rotationT := by
  ext i j
  fin_cases i <;> fin_cases j <;> rfl

theorem rotation_orthogonal :
    Matrix.transpose rotation * rotation = 1 ∧
      rotation * Matrix.transpose rotation = 1 := by
  rw [transpose_rotation]
  constructor <;>
    ext i j <;> fin_cases i <;> fin_cases j <;>
    simp [rotation, rotationT, Matrix.mul_apply, Fin.sum_univ_two] <;>
    norm_num

/-- The pure state `U |0⟩⟨0| Uᵀ` obtained by rotating the pointer basis of
`|0⟩` by `rotation`. -/
def rotatedState : Matrix (Fin 2) (Fin 2) ℚ :=
  rotation * diagEmbed ![1, 0] * Matrix.transpose rotation

theorem rotatedState_eq :
    rotatedState = !![9 / 25, -12 / 25; -12 / 25, 16 / 25] := by
  rw [rotatedState, transpose_rotation]
  simp only [diagEmbed, Matrix.diagonal_vec2, rotation, rotationT]
  rw [Matrix.mul_fin_two, Matrix.mul_fin_two]
  ext i j
  fin_cases i <;> fin_cases j <;> norm_num

theorem rotatedState_eq_outer :
    rotatedState = Matrix.vecMulVec (fun i : Fin 2 => (![3 / 5, -4 / 5] : Fin 2 → ℚ) i)
      (fun j : Fin 2 => (![3 / 5, -4 / 5] : Fin 2 → ℚ) j) := by
  rw [rotatedState_eq]
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.vecMulVec] <;> norm_num

theorem rotatedState_mem : rotatedState ∈ operatorFamily 2 := by
  constructor
  · rw [rotatedState_eq_outer]
    exact Matrix.posSemidef_vecMulVec_self_star (fun i : Fin 2 => (![3 / 5, -4 / 5] : Fin 2 → ℚ) i)
  · rw [rotatedState_eq]
    simp [Matrix.trace_fin_two]
    norm_num

/-- The pinch of `rotatedState` in the standard pointer basis. -/
theorem pinch_rotatedState : pinch rotatedState = ![9 / 25, 16 / 25] := by
  rw [rotatedState_eq]
  ext i
  fin_cases i <;> simp [pinch, Matrix.diag]

/-- The pinch of the *same* operator after rotating back to the `rotation`
pointer basis: `Π(Uᵀ X U) = (1, 0)`. -/
theorem pinch_rotatedState_basis :
    pinch (Matrix.transpose rotation * rotatedState * rotation) = ![1, 0] := by
  rw [transpose_rotation, rotatedState_eq]
  simp only [rotationT, rotation, Matrix.mul_fin_two]
  ext i
  fin_cases i <;> simp [pinch, Matrix.diag] <;> norm_num

/-- The same rational pure state has two different pinched classical tables in
two rational orthonormal pointer bases; the diagonal embedding/pinching is not
canonical (it is relative to the declared pointer basis). -/
theorem pinch_basisDependent :
    pinch rotatedState ≠ pinch (Matrix.transpose rotation * rotatedState * rotation) := by
  rw [pinch_rotatedState, pinch_rotatedState_basis]
  intro h
  have h0 := congrFun h 0
  simp at h0
  norm_num at h0

/-! ### Non-functoriality of pinching

`E` is multiplicative on diagonal tables, but `Π` is not a homomorphism for
matrix multiplication: coherences invisible to `Π` contribute to the diagonal
of a product.  Hence `E ∘ Π` is not a multiplicative retraction and the
classical layer is a retract on tables/states, not a quotient functor on the
full channel/process category (T8 Proposition 1(4)). -/

/-- Raising matrix `|0⟩⟨1|` (purely off-diagonal). -/
def cohA : Matrix (Fin 2) (Fin 2) ℚ :=
  !![0, 1; 0, 0]

/-- Lowering matrix `|1⟩⟨0|` (purely off-diagonal). -/
def cohB : Matrix (Fin 2) (Fin 2) ℚ :=
  !![0, 0; 1, 0]

theorem pinch_cohA : pinch cohA = 0 := by
  ext i
  fin_cases i <;> simp [cohA, pinch, Matrix.diag]

theorem pinch_cohB : pinch cohB = 0 := by
  ext i
  fin_cases i <;> simp [cohB, pinch, Matrix.diag]

theorem cohA_mul_cohB : cohA * cohB = !![1, 0; 0, 0] := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [cohA, cohB, Matrix.mul_apply, Fin.sum_univ_two]

theorem pinch_cohA_mul_cohB : pinch (cohA * cohB) = ![1, 0] := by
  rw [cohA_mul_cohB]
  ext i
  fin_cases i <;> simp [pinch, Matrix.diag]

/-- Pinching does not preserve products (pointwise product on tables):
`Π(XY) ≠ Π(X) * Π(Y)` for `X = |0⟩⟨1|`, `Y = |1⟩⟨0|`. -/
theorem pinch_not_multiplicative :
    pinch (cohA * cohB) ≠ pinch cohA * pinch cohB := by
  rw [pinch_cohA_mul_cohB, pinch_cohA, pinch_cohB]
  intro h
  have h0 := congrFun h 0
  simp at h0

/-- Equivalently, the diagonal retraction `X ↦ E(Π X)` is not multiplicative:
the composite `cohA * cohB` has diagonal shadow `diag(1,0)` although both
factors have zero diagonal shadow. -/
theorem diagonalRetraction_not_multiplicative :
    diagEmbed (pinch (cohA * cohB)) ≠ diagEmbed (pinch cohA) * diagEmbed (pinch cohB) := by
  rw [pinch_cohA_mul_cohB, pinch_cohA, pinch_cohB]
  intro h
  have h00 := congrFun (congrFun h 0) 0
  simp [diagEmbed] at h00

/-! ## 4. What fails for definite-order and multipartite classicality

The retraction above is onto the **pointer-diagonal table sector**.  It does
not supply, recover, or preserve definite causal order:

* **Definite order is not recovered by pinching.**  The diagonal shadow of a
  general operator is not accompanied by a definite-order decomposition;
  `pinch_not_multiplicative` shows that `E ∘ Π` is not even a functor on
  composition.  A causally nonseparable process is a global operator object
  with no decomposition into definite-order combs (Wave-2 T4 Axis B), and
  `pinch` cannot detect that from the table alone.
* **Diagonalization does not restore definite history for `≥ 3` parties.**
  Even a diagonal classical process that is logically consistent can fail to
  be a mixture of definite orders once there are three or more parties
  (Baumeler–Wolf, *The space of logically consistent classical processes
  without causal order*, New J. Phys. 18, 013036 (2016), arXiv:1507.01714).
  The classical limit is causally ordered in the two-party/definite-order
  sector (Oreshkov–Costa–Brukner Appendix §.6), so "diagonal classical shadow"
  and "mixture of definite orders" must not be conflated in the multipartite
  setting.
* **No canonical classical shadow.**  `pinch_basisDependent` shows the same
  rational pure state gives `(9/25, 16/25)` or `(1, 0)` depending on the
  chosen rational orthonormal pointer basis; and `pinch_manyToOne` shows the
  maximally mixed and pure `|+⟩` states are indistinguishable under a fixed
  pinch.  The embedding additionally depends on the declared laboratory
  partition.  Thus the retraction is basis- and partition-relative, not a
  representation-invariant classical quotient.

Items (2) and the general process-matrix statements are **stated boundary
facts from the cited operational literature, not proved as theorems in this
file**; only the finite retraction, many-to-one, basis-dependence, and
non-multiplicativity claims above are formally proved here. -/

/-- Boundary record: the finite retraction proves `Π ∘ E = id` on the diagonal
sector but does not establish a definite-order or multipartite classical
decomposition.  The three fields name the failures recorded in the section
comment above; none is assumed as an axiom. -/
structure BoundaryFailures where
  /-- There exist valid processes with no definite-order comb decomposition. -/
  causalNonseparability : Prop
  /-- For `≥ 3` parties, logically consistent diagonal classical processes need
  not be mixtures of definite orders. -/
  multipartiteClassicalNoncausality : Prop
  /-- The pinched diagonal shadow is basis-dependent and many-to-one. -/
  nonCanonicalManyToOne : Prop

end CausalFabric.QuantumObserverBoundary

#print axioms CausalFabric.QuantumObserverBoundary.pinch_diagEmbed
#print axioms CausalFabric.QuantumObserverBoundary.pinch_comp_diagEmbed
#print axioms CausalFabric.QuantumObserverBoundary.diagEmbed_injective
#print axioms CausalFabric.QuantumObserverBoundary.diagEmbed_mem_operatorFamily
#print axioms CausalFabric.QuantumObserverBoundary.pinch_mem_classicalFamily
#print axioms CausalFabric.QuantumObserverBoundary.mixedState_mem_diagonalSector
#print axioms CausalFabric.QuantumObserverBoundary.purePlus_not_diagonalSector
#print axioms CausalFabric.QuantumObserverBoundary.pinch_manyToOne
#print axioms CausalFabric.QuantumObserverBoundary.pinch_not_injective
#print axioms CausalFabric.QuantumObserverBoundary.pinch_basisDependent
#print axioms CausalFabric.QuantumObserverBoundary.pinch_not_multiplicative
#print axioms CausalFabric.QuantumObserverBoundary.diagonalRetraction_not_multiplicative
