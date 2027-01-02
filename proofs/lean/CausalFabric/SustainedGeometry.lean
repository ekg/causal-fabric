import Mathlib

/-!
# Sustained organization: bounded-fan-in causal-cone / regeneration-depth tradeoff

This file formalizes one finite tradeoff behind sustained organization in a
causal fabric (Wave-2 T2 Theorem 3.1 and Wave-3 T5 Theorem S2).

Model.  A finite causal presentation `P` has a finite set of events `V` and an
immediate-predecessor set `parents v : Finset V` for each event.  No global
clock, foliation, metric, lattice or graph topology is assumed.

`backCone P t v` is the set of events that can reach `v` in at most `t`
immediate causal steps.  The load-bearing lemma is the depth–volume bound

  `|backCone P t v| + 1 ≤ 2 ^ (t + 1)`   whenever every event has fan-in ≤ 2.

Sustained-organization reading.  Suppose that at an epoch a state family of
`2 ^ n` distinguishable states must be recorded (injectively) as one-bit
values on events `R` of the previous epoch, and that the next-epoch anchor `a`
decodes them from events within causal depth `t` of `a`.  Then, under fan-in
≤ 2, `n ≤ 2 ^ (t + 1) - 1`: fixed local fan-in forces the regeneration depth
`t` to grow at least logarithmically with the number of state bits.  This is
a conditional tradeoff, not a claim that any geometry is forced.

The file also contains:

* a nonvacuous sharp finite witness: the full binary fan-in tree of depth 2
  attains the cone bound with equality (`binaryTree2_cone_two_sharp`);
* a counterexample to the bound when the named fan-in hypothesis is dropped:
  a three-leaf star has fan-in 3 and its depth-1 cone has 4 events, exceeding
  the bound `2 ^ (1 + 1) - 1 = 3` (`star3_cone_violates_bound`).

Standard axioms only (`propext`, `Classical.choice`, `Quot.sound`).
-/

namespace CausalFabric.SustainedGeometry

/-- A finite causal presentation: a finite event set with immediate causal
predecessors for each event. -/
structure CausalPresentation where
  V : Type
  [fintype : Fintype V]
  [decEq : DecidableEq V]
  parents : V → Finset V

attribute [instance] CausalPresentation.fintype CausalPresentation.decEq

namespace CausalPresentation

variable (P : CausalPresentation)

/-- Backward causal cone of radius `t` at `v`: events reaching `v` in at most
`t` immediate causal steps.  `t = 0` is `{v}`; a step adds `v` itself and all
parents' cones of radius `t`. -/
def backCone : ℕ → P.V → Finset P.V
  | 0, v => {v}
  | t + 1, v => insert v ((P.parents v).biUnion fun u => backCone t u)

@[simp] theorem mem_backCone_zero (v u : P.V) :
    u ∈ P.backCone 0 v ↔ u = v := by
  simp [backCone]

theorem mem_backCone_succ (t : ℕ) (v u : P.V) :
    u ∈ P.backCone (t + 1) v ↔
      u = v ∨ ∃ p ∈ P.parents v, u ∈ P.backCone t p := by
  simp [backCone, Finset.mem_biUnion]

/-- **Depth–volume lemma.**  If every event has at most two immediate causal
predecessors, the backward cone of radius `t` has at most `2 ^ (t + 1) - 1`
events. -/
theorem card_backCone_le_pow (h : ∀ v, (P.parents v).card ≤ 2) (t : ℕ) (v : P.V) :
    (P.backCone t v).card ≤ 2 ^ (t + 1) - 1 := by
  induction t generalizing v with
  | zero => simp [backCone]
  | succ t ih =>
      set B : Finset P.V := (P.parents v).biUnion (fun u => P.backCone t u) with hB
      have hBcard : B.card ≤ 2 * (2 ^ (t + 1) - 1) := by
        calc
          B.card ≤ ∑ u ∈ P.parents v, (P.backCone t u).card := by
            rw [hB]
            exact Finset.card_biUnion_le
          _ ≤ ∑ u ∈ P.parents v, (2 ^ (t + 1) - 1) := by
            apply Finset.sum_le_sum
            intro u _
            exact ih u
          _ = (P.parents v).card * (2 ^ (t + 1) - 1) := by
            simp [Finset.sum_const]
          _ ≤ 2 * (2 ^ (t + 1) - 1) := Nat.mul_le_mul_right _ (h v)
      have hcard : (P.backCone (t + 1) v).card ≤ B.card + 1 := by
        rw [backCone]
        simpa using Finset.card_insert_le v B
      have hpow : 2 ^ (t + 1 + 1) = 2 * 2 ^ (t + 1) := by
        rw [pow_succ]
        ring
      have hx : 1 ≤ 2 ^ (t + 1) := Nat.one_le_pow _ _ (by norm_num)
      have hle : (P.backCone (t + 1) v).card + 1 ≤ 2 ^ (t + 1 + 1) := by
        rw [hpow]
        omega
      omega

/-- The same depth–volume tradeoff in bit-capacity form.  If `2 ^ n` states are
injectively recorded as one-bit values on events `R` lying in the depth-`t`
causal cone of anchor `a`, and fan-in is at most 2, then
`n ≤ 2 ^ (t + 1) - 1`. -/
theorem state_bits_le_of_record
    (hfan : ∀ v, (P.parents v).card ≤ 2)
    (a : P.V) (t : ℕ) (R : Finset P.V)
    (hR : R ⊆ P.backCone t a)
    (n : ℕ) (enc : Fin (2 ^ n) → (R → Bool))
    (henc : Function.Injective enc) :
    n ≤ 2 ^ (t + 1) - 1 := by
  have h1 : 2 ^ n ≤ Fintype.card (R → Bool) := by
    calc
      2 ^ n = Fintype.card (Fin (2 ^ n)) := (Fintype.card_fin _).symm
      _ ≤ Fintype.card (R → Bool) := Fintype.card_le_of_injective enc henc
  have h2 : Fintype.card (R → Bool) = 2 ^ R.card := by
    rw [Fintype.card_fun, Fintype.card_bool, Fintype.card_coe]
  have h3 : R.card ≤ (P.backCone t a).card := Finset.card_le_card hR
  have h4 : (P.backCone t a).card ≤ 2 ^ (t + 1) - 1 :=
    P.card_backCone_le_pow hfan t a
  have h5 : 2 ^ n ≤ 2 ^ (2 ^ (t + 1) - 1) := by
    calc
      2 ^ n ≤ 2 ^ R.card := by
        rw [h2] at h1
        exact h1
      _ ≤ 2 ^ (P.backCone t a).card :=
        Nat.pow_le_pow_right (by norm_num) h3
      _ ≤ 2 ^ (2 ^ (t + 1) - 1) :=
        Nat.pow_le_pow_right (by norm_num) h4
  exact (Nat.pow_le_pow_iff_right (by norm_num)).mp h5

end CausalPresentation

/-! ## Sharp finite witness: full binary fan-in tree of depth 2 -/

/-- Full binary tree of depth 2 on 7 events: root/anchor `0` has parents `1,2`;
`1` has parents `3,4`; `2` has parents `5,6`; leaves `3,4,5,6` are sources.
Every event has fan-in at most 2. -/
def binaryTree2 : CausalPresentation where
  V := Fin 7
  parents := ![{1, 2}, {3, 4}, {5, 6}, ∅, ∅, ∅, ∅]

theorem binaryTree2_fanin_le_two :
    ∀ v, (binaryTree2.parents v).card ≤ 2 := by
  decide

/-- The depth-2 cone of the root is all 7 events, meeting the bound
`2 ^ (2 + 1) - 1 = 7` with equality. -/
theorem binaryTree2_cone_two_sharp :
    binaryTree2.backCone 2 (0 : Fin 7) = Finset.univ ∧
      (binaryTree2.backCone 2 (0 : Fin 7)).card = 2 ^ (2 + 1) - 1 := by
  constructor
  · decide
  · decide

/-- The depth-1 cone of the root has 3 events and hence carries `2 ^ 3 = 8`
distinct one-bit record patterns; with `n = 3` the capacity bound
`n ≤ 2 ^ (1 + 1) - 1 = 3` is attained with equality. -/
theorem binaryTree2_cone_one_attains_capacity :
    (binaryTree2.backCone 1 (0 : Fin 7)).card = 3 ∧
      Fintype.card ((binaryTree2.backCone 1 (0 : Fin 7) : Finset binaryTree2.V) → Bool) = 8 ∧
      3 = 2 ^ (1 + 1) - 1 := by
  constructor
  · decide
  constructor
  · rw [Fintype.card_fun, Fintype.card_bool, Fintype.card_coe]
    decide
  · norm_num

/-! ## Counterexample when the fan-in hypothesis is dropped -/

/-- Three-leaf star on 4 events: hub/anchor `0` has all three leaves as parents,
leaves are sources.  Fan-in at the hub is 3, outside the hypothesis. -/
def star3 : CausalPresentation where
  V := Fin 4
  parents := ![{1, 2, 3}, ∅, ∅, ∅]

theorem star3_fanin_not_le_two :
    ¬ ∀ v, (star3.parents v).card ≤ 2 := by
  decide

/-- Without the fan-in ≤ 2 hypothesis the depth–volume bound fails: the depth-1
cone of the hub has 4 events, exceeding `2 ^ (1 + 1) - 1 = 3`. -/
theorem star3_cone_violates_bound :
    (star3.backCone 1 (0 : Fin 4)).card = 4 ∧
      ¬ (star3.backCone 1 (0 : Fin 4)).card ≤ 2 ^ (1 + 1) - 1 := by
  constructor
  · decide
  · decide

/-! ## Axiom audit -/

#print axioms CausalPresentation.card_backCone_le_pow
#print axioms CausalPresentation.state_bits_le_of_record
#print axioms binaryTree2_cone_two_sharp
#print axioms binaryTree2_cone_one_attains_capacity
#print axioms star3_cone_violates_bound

end CausalFabric.SustainedGeometry
