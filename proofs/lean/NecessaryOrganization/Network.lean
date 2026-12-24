import NecessaryOrganization.Partition

/-!
# NecessaryOrganization.Network

Finite deterministic partition networks, their realizations, and exact
integer cost measures.  All data are computable; costs use integer class-count
products and integer ceiling bit lengths (real logarithms are not used).
-/

namespace NecessaryOrganization
namespace Network

open Partition

/-- Least `k` with `n ≤ 2^k` (for `n ≤ 1`, `0`). -/
def ceilLog2 (n : Nat) : Nat :=
  if n ≤ 1 then 0 else Nat.log2 (n - 1) + 1

theorem ceilLog2_spec (n : Nat) : n ≤ 2 ^ ceilLog2 n := by
  unfold ceilLog2
  by_cases h : n ≤ 1
  · simp [h]
  · rw [if_neg h]
    have hn2 : 2 ≤ n := by omega
    have hlt := Nat.lt_log2_self (n := n - 1)
    rw [Nat.pow_succ] at hlt
    omega

theorem ceilLog2_least {n k : Nat} (h : n ≤ 2 ^ k) : ceilLog2 n ≤ k := by
  unfold ceilLog2
  by_cases hn : n ≤ 1
  · simp [hn]
  · rw [if_neg hn]
    have hn2 : 2 ≤ n := by omega
    cases k with
    | zero =>
      simp at h
      omega
    | succ k' =>
      have hlogle : Nat.log2 (n - 1) ≤ k' := by
        have hloglt : Nat.log2 (n - 1) < k' + 1 :=
          (Nat.log2_lt (n := n - 1) (k := k' + 1) (by omega)).mpr (by omega)
        omega
      omega

theorem ceilLog2_2048 : ceilLog2 2048 = 11 := by decide

theorem ceilLog2_1458 : ceilLog2 1458 = 11 := by decide

/-- Exact product of a list of natural numbers. -/
def productList : List Nat → Nat
  | [] => 1
  | a :: as => a * productList as

/-- Exact sum of a list of natural numbers. -/
def sumList : List Nat → Nat
  | [] => 0
  | a :: as => a + sumList as

theorem productList_append (l₁ l₂ : List Nat) :
    productList (l₁ ++ l₂) = productList l₁ * productList l₂ := by
  induction l₁ with
  | nil => simp [productList]
  | cons a as ih =>
    simp [productList, ih, Nat.mul_assoc]

/-- Arithmetic list-power identity (not an optimality statement). -/
theorem productList_replicate (a t : Nat) :
    productList (List.replicate t a) = a ^ t := by
  induction t with
  | zero => simp [productList]
  | succ t ih =>
    rw [List.replicate_succ, productList, ih, Nat.pow_succ]
    rw [Nat.mul_comm]

theorem sumList_append (l₁ l₂ : List Nat) :
    sumList (l₁ ++ l₂) = sumList l₁ + sumList l₂ := by
  induction l₁ with
  | nil => simp [sumList]
  | cons a as ih =>
    simp [sumList, ih, Nat.add_assoc]

/-- A finite deterministic partition network.  `edges` is the declared
cost-bearing edge list; `sourceEdge` marks boundary source outputs. -/
structure Network (n : Nat) (V E O : Type) where
  edges : List E
  sourceEdge : E → Bool
  cap : E → Nat
  inEdges : V → List E
  outEdges : V → List E
  outputEdges : O → List E
  outputKernel : O → Part n

/-- Common refinement of a list of partitions; the empty meet is `top`. -/
def meetList {n : Nat} : List (Part n) → Part n
  | [] => top n
  | p :: ps => ps.foldl meet p

theorem meetList_singleton {n : Nat} (p : Part n) : meetList [p] = p := rfl

theorem meetList_pair {n : Nat} (p q : Part n) : meetList [p, q] = meet p q := rfl

/-- A global realization assigns a partition to every edge and satisfies
local factorization, output kernels, and declared capacities. -/
structure Realization {n : Nat} {V E O : Type} (N : Network n V E O) where
  msg : E → Part n
  vertexOK : ∀ (v : V) (e : E), e ∈ N.outEdges v → N.sourceEdge e = false →
    Refines (meetList (List.map msg (N.inEdges v))) (msg e)
  outputOK : ∀ j : O,
    Refines (meetList (List.map msg (N.outputEdges j))) (N.outputKernel j)
  capOK : ∀ e : E, e ∈ N.edges → classCount (msg e) ≤ N.cap e

/-- Existence of a global realization. -/
def Realizable {n : Nat} {V E O : Type} (N : Network n V E O) : Prop :=
  Nonempty (Realization N)

/-- Exact class-count product over the declared edges. -/
def edgeCosts {n : Nat} {V E O : Type} (N : Network n V E O)
    (R : Realization N) : List Nat :=
  N.edges.map (fun e => classCount (R.msg e))

def totalClasses {n : Nat} {V E O : Type} (N : Network n V E O)
    (R : Realization N) : Nat :=
  productList (edgeCosts N R)

/-- Sum of per-edge ceiling bit lengths. -/
def totalBitCeiling {n : Nat} {V E O : Type} (N : Network n V E O)
    (R : Realization N) : Nat :=
  sumList (N.edges.map (fun e => ceilLog2 (classCount (R.msg e))))

def realization_capacity_monotone {n : Nat} {V E O : Type}
    {N : Network n V E O} (R : Realization N) (cap' : E → Nat)
    (hle : ∀ e, N.cap e ≤ cap' e) :
    Realization { N with cap := cap' } :=
  { msg := R.msg
    vertexOK := R.vertexOK
    outputOK := R.outputOK
    capOK := fun e he => Nat.le_trans (R.capOK e he) (hle e) }

theorem realization_capacity_monotone_totalClasses {n : Nat} {V E O : Type}
    {N : Network n V E O} (R : Realization N) (cap' : E → Nat)
    (hle : ∀ e, N.cap e ≤ cap' e) :
    totalClasses { N with cap := cap' } (realization_capacity_monotone R cap' hle) =
      totalClasses N R := by
  simp [totalClasses, edgeCosts, realization_capacity_monotone]

/-- A network whose declared edge list is empty has unit product cost. -/
theorem totalClasses_no_edges {n : Nat} {V E O : Type} (N : Network n V E O)
    (hnil : N.edges = []) (R : Realization N) : totalClasses N R = 1 := by
  simp [totalClasses, edgeCosts, productList, hnil]

end Network
end NecessaryOrganization
