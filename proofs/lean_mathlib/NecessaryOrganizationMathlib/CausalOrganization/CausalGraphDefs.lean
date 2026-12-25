import Mathlib

/-!
# Finite graph, orthogonality and fractional-chromatic definitions

Defines finite simple graphs, independent sets, weighted independence number,
fractional-chromatic ratio/bound and the q=2 partition-orthogonality graph.
The q=2 three balanced binary partitions are proved pairwise orthogonal.
-/

namespace NecessaryOrganizationMathlib
namespace CausalGraphDefs

noncomputable section

structure FinGraph (V : Type) where
  adj : V → V → Prop
  symm : ∀ a b, adj a b → adj b a
  loopless : ∀ a, ¬ adj a a

def IsIndependent {V : Type} (G : FinGraph V) (S : Finset V) : Prop :=
  ∀ a ∈ S, ∀ b ∈ S, ¬ G.adj a b

def alphaWeighted {V : Type} [Fintype V] (G : FinGraph V) (w : V → ℝ) : ℝ :=
  sSup {x : ℝ | ∃ S : Finset V, IsIndependent G S ∧ x = ∑ v ∈ S, w v}

def weightedRatio {V : Type} [Fintype V] (G : FinGraph V) (w : V → ℝ) : ℝ :=
  (∑ v : V, w v) / alphaWeighted G w

def fractionalChromaticBound {V : Type} [Fintype V] (G : FinGraph V) (B : ℝ) : Prop :=
  ∀ w : V → ℝ, (∀ v, 0 ≤ w v) → 0 < alphaWeighted G w →
    (∑ v : V, w v) ≤ B * alphaWeighted G w

/-- A balanced partition of a finite state space into cells. -/
structure BalancedPartition (q : Nat) where
  cells : Finset (Finset (Fin (q * q)))
  card_cells : cells.card = q
  balanced : ∀ c ∈ cells, c.card = q
  cover : ∀ x : Fin (q * q), ∃ c ∈ cells, x ∈ c

def Orthogonal {q : Nat} (P Q : BalancedPartition q) : Prop :=
  ∀ a ∈ P.cells, ∀ b ∈ Q.cells, (a ∩ b).card = 1

/-- The three balanced binary partitions of `Fin 4` represented as cell sets. -/
def part2_0 : BalancedPartition 2 where
  cells := {{0,1},{2,3}}
  card_cells := by decide
  balanced := by decide
  cover := by decide

def part2_1 : BalancedPartition 2 where
  cells := {{0,2},{1,3}}
  card_cells := by decide
  balanced := by decide
  cover := by decide

def part2_2 : BalancedPartition 2 where
  cells := {{0,3},{1,2}}
  card_cells := by decide
  balanced := by decide
  cover := by decide

theorem orth2_pairwise_orthogonal :
    Orthogonal part2_0 part2_1 ∧ Orthogonal part2_0 part2_2 ∧
      Orthogonal part2_1 part2_2 := by
  simp [Orthogonal, part2_0, part2_1, part2_2]

/-- Orthogonality graph on the explicit three q=2 partitions. -/
inductive Orth2Point | p0 | p1 | p2 deriving DecidableEq

def Orth2Graph : FinGraph Orth2Point where
  adj a b := a ≠ b
  symm := by intro a b h; exact Ne.symm h
  loopless := by intro a h; exact h rfl

theorem orth2_complete_graph (a b : Orth2Point) (h : a ≠ b) : Orth2Graph.adj a b := h


/-- Link finite-graph independence weights to the collision upper-bound shape:
if `fractionalChromaticBound G B` holds with `B=(q+1)q^D`, then every
nonnegative weight vector with positive weighted independence number has
weighted ratio at most `B`. -/
theorem weighted_ratio_le_of_fractional_bound {V : Type} [Fintype V]
    (G : FinGraph V) {q D : Nat} (hB : 0 ≤ ((q : ℝ) + 1) * (q : ℝ) ^ D)
    (hfrac : fractionalChromaticBound G (((q : ℝ) + 1) * (q : ℝ) ^ D))
    (w : V → ℝ) (hw : ∀ v, 0 ≤ w v) (hpos : 0 < alphaWeighted G w) :
    weightedRatio G w ≤ ((q : ℝ) + 1) * (q : ℝ) ^ D := by
  unfold weightedRatio
  have hle := hfrac w hw hpos
  rw [div_le_iff₀ hpos]
  exact hle

end
end CausalGraphDefs
end NecessaryOrganizationMathlib
