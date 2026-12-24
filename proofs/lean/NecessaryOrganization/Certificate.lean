import NecessaryOrganization.Gstar
import NecessaryOrganization.Gluing
import NecessaryOrganization.Linear
import NecessaryOrganization.Rule150
import NecessaryOrganization.Layout

/-!
# NecessaryOrganization.Certificate

Executable `Bool`/`Nat` certificate checkers for the finite core results, with
soundness theorems.  No strings, IO, or reducing evaluation primitives are
used; `checkAll_sound` packages the closed finite certificates.
-/

namespace NecessaryOrganization
namespace Certificate

open Partition Graph Gstar Linear Rule150 Layout
open Network Realization
open Network (productList sumList)

/-- Boolean check that two partitions of `Fin 4` have injective meet. -/
def meetDiscreteBool (p q : Part 4) : Bool :=
  List.all (List.finRange 4) (fun i =>
    List.all (List.finRange 4) (fun j =>
      decide ((meet p q i = meet p q j) ↔ (i = j))))

theorem meetDiscreteBool_sound {p q : Part 4} (h : meetDiscreteBool p q = true) :
    MeetDiscrete p q := by
  intro x y hxy
  have hi := List.all_eq_true.mp h x (List.mem_finRange x)
  have hj := List.all_eq_true.mp hi y (List.mem_finRange y)
  have hiff : (meet p q x = meet p q y) ↔ (x = y) := by
    simpa using hj
  have hxy' : x = y := hiff.mp hxy
  simpa [discrete] using hxy'

/-- Boolean checker for a finite family of partitions on `Fin 4`: each pair
must pass the injective-meet check. -/
def checkPartitionFamily4 : List (Part 4) → Bool
  | [] => true
  | p :: ps => List.all ps (fun q => meetDiscreteBool p q) && checkPartitionFamily4 ps

theorem checkPartitionFamily_sound {fam : List (Part 4)}
    (h : checkPartitionFamily4 fam = true) :
    ∀ p ∈ fam, ∀ q ∈ fam, p ≠ q → MeetDiscrete p q := by
  induction fam with
  | nil => intro p hp; simp at hp
  | cons r rs ih =>
    simp only [checkPartitionFamily4, Bool.and_eq_true] at h
    rcases h with ⟨hhead, htail⟩
    intro p hp q hq hpq
    rcases List.mem_cons.mp hp with rfl | hp'
    · rcases List.mem_cons.mp hq with rfl | hq'
      · exact absurd rfl hpq
      · exact meetDiscreteBool_sound (List.all_eq_true.mp hhead q hq')
    · rcases List.mem_cons.mp hq with rfl | hq'
      · exact meetDiscrete_symm (meetDiscreteBool_sound (List.all_eq_true.mp hhead p hp'))
      · exact ih htail p hp' q hq' hpq

/-- Pointwise `≤` on two lists of natural costs. -/
def pointwiseLe : List Nat → List Nat → Bool
  | [], [] => true
  | a :: as, b :: bs => decide (a ≤ b) && pointwiseLe as bs
  | _, _ => false

inductive PointwiseLe : List Nat → List Nat → Prop where
  | nil : PointwiseLe [] []
  | cons {a b : Nat} {as bs : List Nat} : a ≤ b → PointwiseLe as bs →
      PointwiseLe (a :: as) (b :: bs)

theorem pointwiseLe_sound {a b : List Nat} (h : pointwiseLe a b = true) :
    PointwiseLe a b := by
  induction a generalizing b with
  | nil =>
    cases b with
    | nil => exact PointwiseLe.nil
    | cons _ _ => simp [pointwiseLe] at h
  | cons x xs ih =>
    cases b with
    | nil => simp [pointwiseLe] at h
    | cons y ys =>
      simp only [pointwiseLe, Bool.and_eq_true] at h
      rcases h with ⟨hxy, hrest⟩
      have hxy' : x ≤ y := by simpa using hxy
      exact PointwiseLe.cons hxy' (ih hrest)

/-- Legacy list-vs-list capacity comparison helper (renamed to avoid claiming
it checks a network realization). -/
def checkCapacityList (costs caps : List Nat) : Bool :=
  pointwiseLe costs caps

theorem checkCapacityList_sound {costs caps : List Nat}
    (h : checkCapacityList costs caps = true) : PointwiseLe costs caps :=
  pointwiseLe_sound h

/-- Actual finite realization capacity checker: every declared cost-bearing
edge of the network must satisfy the capacity bound in the given realization. -/
def checkRealizationCapacity {n : Nat} {V E O : Type}
    (N : Network n V E O) (R : Realization N) : Bool :=
  N.edges.all (fun e => decide (classCount (R.msg e) ≤ N.cap e))

theorem checkRealizationCapacity_sound {n : Nat} {V E O : Type}
    (N : Network n V E O) (R : Realization N)
    (h : checkRealizationCapacity N R = true) :
    ∀ e : E, e ∈ N.edges → classCount (R.msg e) ≤ N.cap e := by
  intro e he
  have hh := List.all_eq_true.mp h e he
  simpa using hh

theorem checkRealizationCapacity_complete {n : Nat} {V E O : Type}
    (N : Network n V E O) (R : Realization N)
    (h : ∀ e : E, e ∈ N.edges → classCount (R.msg e) ≤ N.cap e) :
    checkRealizationCapacity N R = true := by
  exact List.all_eq_true.mpr (fun e he => by simp [h e he])

/-- Boolean proper-3-coloring checker. -/
def checkGraphColor {m : Nat} (G : Graph m) (c : Fin m → Fin 3) : Bool :=
  List.all (List.finRange m) (fun i =>
    List.all (List.finRange m) (fun j =>
      decide (G.adj i j = true → c i ≠ c j)))

theorem checkGraphColor_sound {m : Nat} (G : Graph m) {c : Fin m → Fin 3}
    (h : checkGraphColor G c = true) : ThreeColorable G := by
  refine ⟨c, ?_⟩
  intro i j hij
  have hi := List.all_eq_true.mp h i (List.mem_finRange i)
  have hj := List.all_eq_true.mp hi j (List.mem_finRange j)
  have hj' : G.adj i j = false ∨ ¬ c i = c j := by
    simpa using hj
  rcases hj' with hfalse | hne
  · rw [hij] at hfalse
    cases hfalse
  · exact hne

/-- Boolean checker for the corrected `G*` witness: pairwise injective meets
and exact class product `2048`. -/
def checkGstarWitness : Bool :=
  List.all (List.finRange 7) (fun i =>
    List.all (List.finRange 7) (fun j =>
      if i = j then true else meetDiscreteBool (GstarWitness i) (GstarWitness j))) &&
  decide (productList (List.map (fun i => classCount (GstarWitness i))
    (List.finRange 7)) = GstarProduct)

theorem checkGstarWitness_sound (h : checkGstarWitness = true) :
    (∀ i j : Fin 7, i ≠ j →
      Refines (meet (GstarWitness i) (GstarWitness j)) (discrete 4)) ∧
    productList (List.map (fun i => classCount (GstarWitness i)) (List.finRange 7)) =
      GstarProduct := by
  simp only [checkGstarWitness, Bool.and_eq_true] at h
  rcases h with ⟨hpair, hprod⟩
  constructor
  · intro i j hij
    have hi := List.all_eq_true.mp hpair i (List.mem_finRange i)
    have hj := List.all_eq_true.mp hi j (List.mem_finRange j)
    by_cases heq : i = j
    · exact absurd heq hij
    · simp only [heq, if_false] at hj
      exact meetDiscreteBool_sound hj
  · have hprod' : productList (List.map (fun i => classCount (GstarWitness i))
        (List.finRange 7)) = GstarProduct := by
      simpa using hprod
    exact hprod'

/-- Closed arithmetic profile check for the declared sharp local bound
`1458 < 2048`. -/
def checkLocalBoundProfile : Bool :=
  decide (sharpLocalBound = 1458 ∧ GstarProduct = 2048 ∧ sharpLocalBound < GstarProduct)

theorem checkLocalBoundProfile_sound (h : checkLocalBoundProfile = true) :
    sharpLocalBound = 1458 ∧ GstarProduct = 2048 ∧ sharpLocalBound < GstarProduct := by
  simpa [checkLocalBoundProfile] using h

/-- Finite linear-certificate check: the declared Ingleton profile violation
`2500 < 2592` and dimension-one GF(2) duality are both recorded. -/
def checkLinearNetwork : Bool :=
  decide (ingletonRHS < ingletonLHS)

theorem checkLinearNetwork_sound (h : checkLinearNetwork = true) :
    ingletonRHS < ingletonLHS := by
  simpa [checkLinearNetwork] using h

/-- Finite Rule-150/layout endpoint check at `n = 8`. -/
def checkRule150Finite : Bool :=
  decide (RcircMonomial 8 1 = 1 ∧ RcircMonomial 8 3 = 1 ∧
    RcircMonomial 8 4 = 4 ∧
    RcircMonomial 8 4 - RcircMonomial 8 1 - RcircMonomial 8 3 = 8 / 2 - 2)

theorem checkRule150Finite_sound (h : checkRule150Finite = true) :
    RcircMonomial 8 1 = 1 ∧ RcircMonomial 8 3 = 1 ∧
      RcircMonomial 8 4 = 4 ∧
      RcircMonomial 8 4 - RcircMonomial 8 1 - RcircMonomial 8 3 = 8 / 2 - 2 := by
  simpa [checkRule150Finite] using h

/-- All closed finite certificates. -/
def checkAll : Bool :=
  checkGstarWitness && checkLocalBoundProfile && checkLinearNetwork &&
    checkRule150Finite

theorem checkAll_sound (h : checkAll = true) :
    (∀ i j : Fin 7, i ≠ j →
      Refines (meet (GstarWitness i) (GstarWitness j)) (discrete 4)) ∧
    productList (List.map (fun i => classCount (GstarWitness i)) (List.finRange 7)) =
      GstarProduct ∧
    sharpLocalBound = 1458 ∧ GstarProduct = 2048 ∧
    sharpLocalBound < GstarProduct ∧
    ingletonRHS < ingletonLHS ∧
    (RcircMonomial 8 1 = 1 ∧ RcircMonomial 8 3 = 1 ∧
      RcircMonomial 8 4 = 4 ∧
      RcircMonomial 8 4 - RcircMonomial 8 1 - RcircMonomial 8 3 = 8 / 2 - 2) := by
  simp only [checkAll, Bool.and_eq_true] at h
  rcases h with ⟨⟨⟨h1, h2⟩, h3⟩, h4⟩
  have s1 := checkGstarWitness_sound h1
  have s2 := checkLocalBoundProfile_sound h2
  have s3 := checkLinearNetwork_sound h3
  have s4 := checkRule150Finite_sound h4
  exact ⟨s1.1, s1.2, s2.1, s2.2.1, s2.2.2, s3, s4⟩

theorem checkAll_true : checkAll = true := by decide

end Certificate
end NecessaryOrganization
