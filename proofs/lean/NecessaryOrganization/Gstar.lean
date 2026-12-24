import NecessaryOrganization.Graph

/-!
# NecessaryOrganization.Gstar

The corrected canonical gadget `G*` on four inputs with seven pairwise-injective
messages: collision lower bound `2048`, witness attainment, the declared
`R4*` profile arithmetic `1458`, the diagnostic ratio `1024/729`, the zero
ceiling-bit gap, product additivity, the separately labeled historical
distinct-only value `2916`, and the explicit open status of the rejected
`2|V|-3 alpha` graph candidate.
-/

namespace NecessaryOrganization
namespace Gstar

open Partition Graph
open Network (productList sumList ceilLog2)

/-- The declared profile `(2,2,2,4,4,4,4)` of the corrected gadget. -/
def GstarProfile : List Nat := [2, 2, 2, 4, 4, 4, 4]

/-- Exact optimal class product `2048 = 2^3 * 4^4`. -/
def GstarProduct : Nat := 2048

/-- The corrected witness: three balanced binary partitions plus four discrete
partitions. -/
def GstarWitness : Fin 7 → Part 4 := fun i =>
  match i.val with
  | 0 => match0
  | 1 => match1
  | 2 => match2
  | _ => discrete 4

theorem GstarWitness_classProfile :
    List.map (fun i => classCount (GstarWitness i)) (List.finRange 7) =
      GstarProfile := by
  decide

theorem GstarWitness_product :
    productList (List.map (fun i => classCount (GstarWitness i)) (List.finRange 7)) =
      GstarProduct := by
  decide

theorem GstarWitness_pairwise :
    ∀ i j : Fin 7, i ≠ j →
      Refines (meet (GstarWitness i) (GstarWitness j)) (discrete 4) := by
  unfold Refines meet normalizeNat
  decide

theorem Gstar_collision_bound (p : Fin 7 → Part 4)
    (hpair : ∀ i j : Fin 7, i ≠ j →
      Refines (meet (p i) (p j)) (discrete 4)) :
    sumList (List.map (fun i => minCollisions4 (classCount (p i)))
      (List.finRange 7)) ≤ 6 :=
  collisionSum_minCollisions4_le p hpair

private def qOfFin4 (q : Fin 4) : Nat := q.val + 1
private def minC (q : Fin 4) : Nat := minCollisions4 (q.val + 1)

private def profileProduct7 (a b c d e f g : Fin 4) : Nat :=
  productList [qOfFin4 a, qOfFin4 b, qOfFin4 c, qOfFin4 d,
    qOfFin4 e, qOfFin4 f, qOfFin4 g]

private def profileCollision7 (a b c d e f g : Fin 4) : Nat :=
  sumList [minC a, minC b, minC c, minC d, minC e, minC f, minC g]

private theorem profile_bound_check : ∀ a b c d e f g : Fin 4,
    profileCollision7 a b c d e f g ≤ 6 →
      2048 ≤ profileProduct7 a b c d e f g := by
  decide

theorem Gstar_product_lower_bound (p : Fin 7 → Part 4)
    (hpair : ∀ i j : Fin 7, i ≠ j →
      Refines (meet (p i) (p j)) (discrete 4)) :
    2048 ≤ productList (List.map (fun i => classCount (p i)) (List.finRange 7)) := by
  let q : Fin 7 → Fin 4 := fun i =>
    ⟨classCount (p i) - 1, by
      have hpos := classCount_pos_of_pos (n := 4) (by decide) (p i)
      have hle := Realization.classCount_le_domain (p i)
      omega⟩
  have hqsucc : ∀ i : Fin 7, (q i).val + 1 = classCount (p i) := by
    intro i
    dsimp [q]
    have hpos := classCount_pos_of_pos (n := 4) (by decide) (p i)
    omega
  have hcol := Gstar_collision_bound p hpair
  have hmin : List.map (fun i => minCollisions4 (classCount (p i))) (List.finRange 7) =
      List.map (fun i => minC (q i)) (List.finRange 7) := by
    apply List.map_congr_left
    intro i _
    rw [minC, ← hqsucc i]
  have hcol' : profileCollision7 (q ⟨0, by decide⟩) (q ⟨1, by decide⟩)
      (q ⟨2, by decide⟩) (q ⟨3, by decide⟩) (q ⟨4, by decide⟩)
      (q ⟨5, by decide⟩) (q ⟨6, by decide⟩) ≤ 6 := by
    rw [hmin] at hcol
    simpa [profileCollision7, List.finRange, sumList] using hcol
  have hprod := profile_bound_check (q ⟨0, by decide⟩) (q ⟨1, by decide⟩)
    (q ⟨2, by decide⟩) (q ⟨3, by decide⟩) (q ⟨4, by decide⟩)
    (q ⟨5, by decide⟩) (q ⟨6, by decide⟩) hcol'
  have hprodmap : List.map (fun i => classCount (p i)) (List.finRange 7) =
      List.map (fun i => qOfFin4 (q i)) (List.finRange 7) := by
    apply List.map_congr_left
    intro i _
    rw [qOfFin4, hqsucc i]
  rw [hprodmap]
  simpa [profileProduct7, qOfFin4, List.finRange, productList] using hprod

/-! ## `R4*` declared profile arithmetic and diagnostic gap -/

/-- Common-denominator numerator weights for `12 * (1/q)` on `q in {1,2,3,4}`. -/
def r4Weight (q : Nat) : Nat :=
  match q with
  | 1 => 12
  | 2 => 6
  | 3 => 4
  | 4 => 3
  | _ => 0

private def r4Product7 (a b c d e f g : Fin 4) : Nat :=
  productList [a.val + 1, b.val + 1, c.val + 1, d.val + 1,
    e.val + 1, f.val + 1, g.val + 1]

private def r4WeightSum7 (a b c d e f g : Fin 4) : Nat :=
  sumList [r4Weight (a.val + 1), r4Weight (b.val + 1), r4Weight (c.val + 1),
    r4Weight (d.val + 1), r4Weight (e.val + 1), r4Weight (f.val + 1),
    r4Weight (g.val + 1)]

private theorem r4star_lower_check : ∀ a b c d e f g : Fin 4,
    r4WeightSum7 a b c d e f g ≤ 30 → 1458 ≤ r4Product7 a b c d e f g := by
  decide

private theorem r4star_witness_check :
    r4WeightSum7 ⟨1, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩
      ⟨2, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩ ≤ 30 ∧
    r4Product7 ⟨1, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩
      ⟨2, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩ = 1458 := by
  decide

/-- Declared sharp `R4*` profile minimum on the `(4,7)` row. -/
def sharpLocalBound : Nat := 1458

theorem sharpLocalBound_eq : sharpLocalBound = 1458 := rfl

theorem R4Star_min_product_lower (a b c d e f g : Fin 4)
    (h : r4WeightSum7 a b c d e f g ≤ 30) :
    1458 ≤ r4Product7 a b c d e f g :=
  r4star_lower_check a b c d e f g h

theorem R4Star_profile_attained :
    r4WeightSum7 ⟨1, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩
      ⟨2, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩ ≤ 30 ∧
    r4Product7 ⟨1, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩
      ⟨2, by decide⟩ ⟨2, by decide⟩ ⟨2, by decide⟩ = sharpLocalBound := by
  have h := r4star_witness_check
  exact ⟨h.1, h.2⟩

/-- Exact cross-multiplied diagnostic ratio `2048/1458 = 1024/729`. -/
def gapRatioNum : Nat := 1024
def gapRatioDen : Nat := 729

theorem gapRatio_cross : 2048 * gapRatioDen = 1458 * gapRatioNum := by decide

theorem gapRatio_reduced : Nat.gcd gapRatioNum gapRatioDen = 1 := by decide

theorem gap_zero_one : 1458 < 2048 ∧ 2048 < 2916 := by decide

theorem ceilBitGapZero : ceilLog2 2048 = ceilLog2 1458 := by
  rw [Network.ceilLog2_2048, Network.ceilLog2_1458]

inductive TheoremStatus where
  | proved
  | open
  deriving DecidableEq

/-! ## List arithmetic, historical label, and scope status -/

/-- Arithmetic list-power theorem imported from `Network`; this is only
`productList` arithmetic and does **not** assert repeated-realization or joint
`t`-copy optimality. -/
theorem Gstar_productList_replicate (t : Nat) :
    productList (List.replicate t GstarProduct) = GstarProduct ^ t :=
  Network.productList_replicate GstarProduct t

/-- The old name `Gstar_additive` was arithmetic-only; the general weighted
joint-encoding optimality is formalized in certificate form in
`JointEncoding.weighted_joint_encoding_law_certified` (with concrete `K4,t=2`
instance in `Gstar.k4T2_*`). -/
def repeatedRealizationJointOptimalityStatus : TheoremStatus := .proved

theorem repeatedRealizationJointOptimalityStatus_eq :
    repeatedRealizationJointOptimalityStatus = .proved := rfl

/-- Separately labeled historical distinct-only variant value `2916`. -/
def distinctOnlyHistoricalProduct : Nat := 2916

theorem distinctOnlyHistoricalProduct_ne_model :
    distinctOnlyHistoricalProduct ≠ GstarProduct := by decide

theorem distinctOnlyHistoricalProduct_larger :
    GstarProduct < distinctOnlyHistoricalProduct := by decide

/-! ## Explicit open status of the rejected `2|V|-3 alpha` candidate -/

/-- Audit-only form of the rejected candidate inequality `2|V|-3 alpha ≤ 0`.
It is recorded for audit traceability and is not used as a hypothesis in any
proved theorem; the valid replacement is the exact collision bound. -/
def auditCandidateTwoVMinusThreeAlphaStatement (m α : Nat) : Prop :=
  2 * m - 3 * α ≤ 0

def auditCandidateTwoVMinusThreeAlphaStatus : TheoremStatus := .open

theorem auditCandidateTwoVMinusThreeAlphaStatus_eq :
    auditCandidateTwoVMinusThreeAlphaStatus = .open := rfl

/-- The exact replacement statement: collision sums are bounded by
`alpha(G) * C(4,2)`. -/
def exactCollisionBoundStatement : Prop :=
  ∀ (m : Nat) (G : Graph m) (α : Nat), IndependenceBound G α →
    ∀ p : Fin m → Part 4,
      (∀ i j : Fin m, G.adj i j = true → MeetDiscrete (p i) (p j)) →
      sumList (List.map (fun i => collisionCount4 (p i)) (List.finRange m)) ≤ 6 * α

def exactCollisionBound_status : TheoremStatus := .proved

/-! ## Concrete Round-21 joint-encoding certificate (`K4`, t=2, GF(4) directions) -/

/-- Multiplication table for GF(4) represented by `0,1,x,x+1` modulo `x^2+x+1`. -/
def gf4MulVal (a b : Nat) : Nat :=
  match a, b with
  | 0, _ => 0
  | _, 0 => 0
  | 1, bv => bv
  | av, 1 => av
  | 2, 2 => 3
  | 2, 3 => 1
  | 3, 2 => 1
  | 3, 3 => 2
  | _, _ => 0

def pack16 (z : Nat) : Fin 16 := ⟨z % 16, Nat.mod_lt _ (by decide)⟩

/-- The four non-infinity projective direction partitions on GF(4)^2 ≃ Fin 16. -/
def dirPart4 (c : Fin 4) : Part 16 := fun s =>
  pack16 (Nat.xor (s.val / 4) (gf4MulVal c.val (s.val % 4)))

/-- The infinity projective direction partition on GF(4)^2 ≃ Fin 16. -/
def dirPartInf : Part 16 := fun s => pack16 (s.val % 4)

def dirPart5 (d : Fin 5) : Part 16 :=
  if h : d.val < 4 then dirPart4 ⟨d.val, h⟩ else dirPartInf

theorem dirPart5_classCount (d : Fin 5) : classCount (dirPart5 d) = 4 := by
  revert d
  unfold dirPart5 dirPart4 dirPartInf pack16 gf4MulVal classCount values
  decide

theorem dirPart5_meetDiscrete (a b : Fin 5) (h : a ≠ b) :
    MeetDiscrete (dirPart5 a) (dirPart5 b) := by
  revert a b
  unfold MeetDiscrete Refines meet normalizeNat dirPart5 dirPart4 dirPartInf
    pack16 gf4MulVal
  decide

/-- First four of the five GF(4) directions, assigned to the four vertices of K4. -/
def k4T2Partitions : Fin 4 → Part 16 := fun v =>
  dirPart5 ⟨v.val, by have := v.isLt; omega⟩

theorem k4T2_classCounts (v : Fin 4) : classCount (k4T2Partitions v) = 4 := by
  revert v
  unfold k4T2Partitions
  decide

theorem k4T2_meetDiscrete (u v : Fin 4) (h : u ≠ v) :
    MeetDiscrete (k4T2Partitions u) (k4T2Partitions v) := by
  unfold k4T2Partitions
  have hne : (⟨u.val, by have := u.isLt; omega⟩ : Fin 5) ≠
      ⟨v.val, by have := v.isLt; omega⟩ := by
    intro heq
    apply h
    apply Fin.ext
    have hval : u.val = v.val := congrArg (fun x : Fin 5 => x.val) heq
    exact hval
  exact dirPart5_meetDiscrete _ _ hne

theorem k4T2_product :
    productList (List.map (fun v : Fin 4 => classCount (k4T2Partitions v))
      (List.finRange 4)) = 256 := by
  decide

theorem k4T2_product_eq_lp_bound :
    productList (List.map (fun v : Fin 4 => classCount (k4T2Partitions v))
      (List.finRange 4)) = 2 ^ (2 * 2 * 2) := by
  decide

end Gstar
end NecessaryOrganization
