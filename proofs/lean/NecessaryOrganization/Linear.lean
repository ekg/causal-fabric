import NecessaryOrganization.Partition

/-!
# NecessaryOrganization.Linear

A self-contained GF(2) linear-map model: kernel containment, rowspace
factorization, explicit arbitrary-field duality hypotheses, a proved
dimension-one GF(2) duality certificate, and the declared finite Ingleton
profile violation.
-/

namespace NecessaryOrganization
namespace Linear

/-- The two-element field as Booleans (XOR/AND). -/
abbrev GF2 := Bool

def gf2Xor (a b : GF2) : GF2 := xor a b
def gf2And (a b : GF2) : GF2 := and a b

/-- Vectors over GF(2) indexed by `Fin n`. -/
abbrev Vec (n : Nat) := Fin n → GF2

def zeroVec (n : Nat) : Vec n := fun _ => false

def addVec {n : Nat} (x y : Vec n) : Vec n := fun i => gf2Xor (x i) (y i)

/-- Declared GF(2)-linear map, with its linearity laws. -/
structure LinMap (n m : Nat) where
  toFun : Vec n → Vec m
  map_zero : toFun (zeroVec n) = zeroVec m
  map_add : ∀ x y : Vec n, toFun (addVec x y) = addVec (toFun x) (toFun y)

def LinMap.id (n : Nat) : LinMap n n where
  toFun := fun x => x
  map_zero := rfl
  map_add := fun _ _ => rfl

def LinMap.zero (n m : Nat) : LinMap n m where
  toFun := fun _ => zeroVec m
  map_zero := rfl
  map_add := fun _ _ => by
    funext i
    simp [addVec, zeroVec, gf2Xor]

def LinMap.comp {n m k : Nat} (A : LinMap m k) (B : LinMap n m) : LinMap n k where
  toFun := fun x => A.toFun (B.toFun x)
  map_zero := by rw [B.map_zero, A.map_zero]
  map_add := fun x y => by rw [B.map_add, A.map_add]

/-- Kernel containment `ker M ⊆ ker L`. -/
def KernelContained {n m k : Nat} (M : LinMap n m) (L : LinMap n k) : Prop :=
  ∀ x : Vec n, M.toFun x = zeroVec m → L.toFun x = zeroVec k

/-- Factorization (rowspace inclusion) `L = A M`. -/
def RowspaceContained {n m k : Nat} (M : LinMap n m) (L : LinMap n k) : Prop :=
  ∃ A : LinMap m k, ∀ x : Vec n, A.toFun (M.toFun x) = L.toFun x

theorem factorization_imp_kernelContained {n m k : Nat}
    {M : LinMap n m} {L : LinMap n k}
    (h : RowspaceContained M L) : KernelContained M L := by
  rcases h with ⟨A, hA⟩
  intro x hx
  rw [← hA x, hx, A.map_zero]

theorem factorization_iff {n m k : Nat} (M : LinMap n m) (L : LinMap n k) :
    RowspaceContained M L ↔
      ∃ A : LinMap m k, ∀ x : Vec n, A.toFun (M.toFun x) = L.toFun x :=
  Iff.rfl

/-- Factorization-rank upper-bound predicate: `M` factors through `Vec d`. -/
def factorizationRankLE {n m : Nat} (M : LinMap n m) (d : Nat) : Prop :=
  ∃ (B : LinMap n d) (C : LinMap d m),
    ∀ x : Vec n, C.toFun (B.toFun x) = M.toFun x

theorem factorizationRankLE_self {n m : Nat} (M : LinMap n m) :
    factorizationRankLE M m :=
  ⟨M, LinMap.id m, fun _ => rfl⟩

/-- Arbitrary-field linear duality law, carried as an explicit hypothesis. -/
structure FieldDuality where
  kernel_rowspace : ∀ {n m k : Nat} (M : LinMap n m) (L : LinMap n k),
    KernelContained M L ↔ RowspaceContained M L

/-- Kernel/rowspace duality under a declared field duality law. -/
theorem kernelContainment_iff_rowspace (F : FieldDuality)
    {n m k : Nat} (M : LinMap n m) (L : LinMap n k) :
    KernelContained M L ↔ RowspaceContained M L :=
  F.kernel_rowspace M L

/-- A local linear network stage is realizable iff the outgoing message
factors through the incoming message. -/
def LinearLocalRealizable {n m k : Nat} (M : LinMap n m) (L : LinMap n k) : Prop :=
  RowspaceContained M L

theorem linearNetwork_realizable_iff (F : FieldDuality)
    {n m k : Nat} (M : LinMap n m) (L : LinMap n k) :
    LinearLocalRealizable M L ↔ KernelContained M L :=
  (F.kernel_rowspace M L).symm

theorem linearNetwork_realizable_imp_kernelContained {n m k : Nat}
    (M : LinMap n m) (L : LinMap n k)
    (h : LinearLocalRealizable M L) : KernelContained M L :=
  factorization_imp_kernelContained h

/-! ## A proved dimension-one GF(2) duality certificate -/

private def bitVec1 : Vec 1 := fun _ => true

private theorem vec1_cases (x : Vec 1) : x = zeroVec 1 ∨ x = bitVec1 := by
  have hx : x = fun _ => x 0 := by
    funext i
    have hi : i = 0 := Fin.ext (by omega)
    rw [hi]
  rw [hx]
  cases h : x 0
  · left
    funext i
    simp [zeroVec, h]
  · right
    funext i
    simp [bitVec1, h]

private theorem linMap1_eq_of_values (A B : LinMap 1 1)
    (h : A.toFun bitVec1 = B.toFun bitVec1) : A = B := by
  cases A with
  | mk fA hzA haA =>
    cases B with
    | mk fB hzB haB =>
      have hfun : fA = fB := by
        funext x
        rcases vec1_cases x with rfl | rfl
        · exact hzA.trans hzB.symm
        · exact h
      subst hfun
      rfl

theorem gf2_duality_dim1 (M L : LinMap 1 1) :
    KernelContained M L ↔ RowspaceContained M L := by
  constructor
  · intro hker
    rcases vec1_cases (L.toFun bitVec1) with hL0 | hL1
    · refine ⟨LinMap.zero 1 1, ?_⟩
      intro x
      rcases vec1_cases x with hx | hx
      · rw [hx]
        simp [LinMap.zero, M.map_zero, L.map_zero]
      · rw [hx]
        exact hL0.symm
    · rcases vec1_cases (M.toFun bitVec1) with hM0 | hM1
      · exfalso
        have hLz := hker bitVec1 hM0
        rw [hLz] at hL1
        have hpt := congrFun hL1 ⟨0, by decide⟩
        simp [zeroVec, bitVec1] at hpt
      · refine ⟨LinMap.id 1, ?_⟩
        intro x
        change M.toFun x = L.toFun x
        rcases vec1_cases x with hx | hx
        · rw [hx, M.map_zero, L.map_zero]
        · rw [hx]
          exact hM1.trans hL1.symm
  · exact factorization_imp_kernelContained

/-! ## Declared finite Ingleton profile violation -/

/-- Declared 15 joint class counts of the 8-point four-partition profile
(`R19ALG-06`). -/
def ingletonProfile : List Nat :=
  [4, 3, 5, 3, 5, 4, 6, 3, 5, 5, 6, 6, 6, 7, 7]

def ingletonLHS : Nat := 2592
def ingletonRHS : Nat := 2500

theorem ingletonProfile_length : ingletonProfile.length = 15 := by decide

theorem ingleton_witness_violation : ingletonRHS < ingletonLHS := by decide

/-- The profile-expression derivation `2592 > 2500` is recorded as a
declared finite witness; the partition-to-expression derivation is audited in
the Python lane rather than re-derived here. -/
def ingletonProfileExpressionStatement : Prop :=
  ingletonProfile.length = 15 ∧ ingletonRHS < ingletonLHS

theorem ingletonProfileExpressionStatement_proved :
    ingletonProfileExpressionStatement :=
  ⟨ingletonProfile_length, ingleton_witness_violation⟩

end Linear
end NecessaryOrganization
