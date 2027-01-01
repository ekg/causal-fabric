import Mathlib

/-!
# Causal resources: influence, ancestry, cone bounds and separated frontiers

This file formalizes the load-bearing finite core of the Wave-1 reports H1/H2/H3
and the Wave-2 resource-bounded workstream of `COMPUTATION_AS_SPACETIME_PROGRAM.md`.

The model is deliberately minimal: a finite causal presentation is a finite set
of events `V`, a parent interface `parents v : Finset V` (immediate causal
predecessors), a strict grading `rank`, and a local Boolean rule at each event
depending only on the values of its parents. Sources (`parents v = ∅`) carry the
externally supplied input values. No global clock, spatial lattice, metric or
topology is assumed: `rank` is a strict grading used for well-founded induction,
and the statements below concern causal ancestry and interface capacity only.

Main results:

* `influence_mem_ancestor`: if changing a single source input changes the value
  at an event `v`, then that source is a causal ancestor of `v`.
* `card_sourceCone_le_pow` / `card_essential_le_pow`: with fan-in at most `b`, an
  event at rank `d` has at most `b^d` source ancestors; hence at most `b^d`
  essential variables and depth `d ≥ log_b n`.
* `boundary_separates` / `boundary_card_lower`: a finite down-set boundary
  separates computations; if `2^n` input states give pairwise distinct outputs
  while sharing all sources outside the down-set, then the boundary has at least
  `n` one-bit events.
* Nonvacuity: the generic bounds are nonvacuous for simple systems (e.g. one
  source feeding one event), but this module contains **no** named finite
  parity-tree, star, or serialized-equality witnesses.  Those three external
  witnesses are recorded in Wave-2 notes T2/T6 and the L1 lab and are mapped in
  `CORRESPONDENCE.md`; no in-module Lean nonvacuity claim is made for them.
-/

namespace CausalFabric

/-- A finite causal presentation with Boolean local states.  The local rule at
`v` receives only the values of `parents v`, which makes causal locality
structural rather than an extra axiom. -/
structure LocalSystem where
  V : Type
  [fintype : Fintype V]
  [decEq : DecidableEq V]
  /-- Immediate causal predecessors of an event. -/
  parents : V → Finset V
  /-- A strict grading; source events have rank 0. -/
  rank : V → ℕ
  parents_rank : ∀ v u, u ∈ parents v → rank u < rank v
  rank_source : ∀ v, parents v = ∅ → rank v = 0
  /-- Local Boolean rule, depending only on the values at `parents v`. -/
  rule : (v : V) → ((u : V) → u ∈ parents v → Bool) → Bool

attribute [instance] LocalSystem.fintype LocalSystem.decEq

namespace LocalSystem

variable (S : LocalSystem)

/-- A source event receives an externally supplied input value. -/
def IsSource (v : S.V) : Prop := S.parents v = ∅

/-- One immediate causal step: `u` is a parent of `v`. -/
def Step (u v : S.V) : Prop := u ∈ S.parents v

/-- Causal ancestry (reflexive-transitive closure of immediate causal steps). -/
def Ancestor (u v : S.V) : Prop := Relation.ReflTransGen S.Step u v

/-- A compatible global valuation for a source input assignment `x`: sources
equal their supplied values and every non-source satisfies its local rule. -/
def Compatible (x val : S.V → Bool) : Prop :=
  (∀ v, S.IsSource v → val v = x v) ∧
    (∀ v, ¬ S.IsSource v → val v = S.rule v (fun u _ => val u))

/-- The finite set of source events that are causal ancestors of `v`
(including `v` itself when `v` is a source). -/
noncomputable def sourceCone (v : S.V) : Finset S.V := by
  classical
  exact Finset.univ.filter (fun u => S.IsSource u ∧ S.Ancestor u v)

theorem mem_sourceCone {u v : S.V} :
    u ∈ S.sourceCone v ↔ S.IsSource u ∧ S.Ancestor u v := by
  classical
  simp [sourceCone]

theorem sourceCone_mono {u v w : S.V} (huv : S.Ancestor u v)
    (hstep : S.Step v w) : S.Ancestor u w :=
  Relation.ReflTransGen.tail huv hstep

theorem ancestor_of_mem_parents {u v : S.V} (h : u ∈ S.parents v) :
    S.Ancestor u v :=
  Relation.ReflTransGen.tail Relation.ReflTransGen.refl h

/-- Determinism: a source input determines at most one compatible valuation. -/
theorem compatible_unique {x val val' : S.V → Bool}
    (hv : S.Compatible x val) (hv' : S.Compatible x val') : val = val' := by
  funext v
  have key : ∀ n, ∀ w : S.V, S.rank w ≤ n → val w = val' w := by
    intro n
    induction n with
    | zero =>
      intro w hw
      have hs : S.IsSource w := by
        by_contra hns
        have hne : (S.parents w).Nonempty := Finset.ne_empty_iff_nonempty.mp hns
        rcases hne with ⟨u, hu⟩
        have := S.parents_rank w u hu
        omega
      rw [hv.1 w hs, hv'.1 w hs]
    | succ n ih =>
      intro w hw
      by_cases hs : S.IsSource w
      · rw [hv.1 w hs, hv'.1 w hs]
      · rw [hv.2 w hs, hv'.2 w hs]
        congr 1
        funext u hu
        exact ih u (by have := S.parents_rank w u hu; omega)
  exact key (S.rank v) v le_rfl

/-- Locality: a compatible valuation at `v` depends only on the source inputs
in the causal past of `v`. -/
theorem compatible_agree_on_cone {x y valx valy : S.V → Bool}
    (hx : S.Compatible x valx) (hy : S.Compatible y valy) (v : S.V)
    (hagree : ∀ s ∈ S.sourceCone v, x s = y s) : valx v = valy v := by
  have key : ∀ n, ∀ w : S.V, S.rank w ≤ n → S.Ancestor w v →
      valx w = valy w := by
    intro n
    induction n with
    | zero =>
      intro w hw hanc
      have hs : S.IsSource w := by
        by_contra hns
        rcases Finset.ne_empty_iff_nonempty.mp hns with ⟨u, hu⟩
        have := S.parents_rank w u hu
        omega
      have hwmem : w ∈ S.sourceCone v := (S.mem_sourceCone).mpr ⟨hs, hanc⟩
      rw [hx.1 w hs, hy.1 w hs, hagree w hwmem]
    | succ n ih =>
      intro w hw hanc
      by_cases hs : S.IsSource w
      · have hwmem : w ∈ S.sourceCone v := (S.mem_sourceCone).mpr ⟨hs, hanc⟩
        rw [hx.1 w hs, hy.1 w hs, hagree w hwmem]
      · rw [hx.2 w hs, hy.2 w hs]
        congr 1
        funext u hu
        have huanc_w : S.Ancestor u w := S.ancestor_of_mem_parents hu
        have huanc_v : S.Ancestor u v := Relation.ReflTransGen.trans huanc_w hanc
        exact ih u (by have := S.parents_rank w u hu; omega) huanc_v
  exact key (S.rank v) v le_rfl Relation.ReflTransGen.refl

/-- Influence implies causal ancestry: if two compatible valuations agree on
all source inputs except possibly `i`, and differ at `v`, then `i` is a causal
ancestor of `v`. -/
theorem influence_mem_ancestor {i v : S.V} {x y valx valy : S.V → Bool}
    (hi : S.IsSource i) (hx : S.Compatible x valx) (hy : S.Compatible y valy)
    (hagree : ∀ s, S.IsSource s → s ≠ i → x s = y s)
    (hchange : valx v ≠ valy v) : S.Ancestor i v := by
  by_contra hanc
  apply hchange
  apply S.compatible_agree_on_cone hx hy v
  intro s hs
  rcases (S.mem_sourceCone).mp hs with ⟨hssrc, hsanc⟩
  have hsi : s ≠ i := by
    intro h
    subst h
    exact hanc hsanc
  exact hagree s hssrc hsi

/-- A source input `i` is essential for the value at `v` if some intervention
changing only `i` changes the value at `v`. -/
def Essential (v i : S.V) : Prop :=
  S.IsSource i ∧ ∃ x y valx valy,
    S.Compatible x valx ∧ S.Compatible y valy ∧
      (∀ s, S.IsSource s → s ≠ i → x s = y s) ∧ valx v ≠ valy v

/-- The set of source events essential for the value at `v`. -/
noncomputable def essentialSet (v : S.V) : Finset S.V := by
  classical
  exact Finset.univ.filter (fun i => S.Essential v i)

theorem essential_mem_sourceCone {v i : S.V} (h : S.Essential v i) :
    i ∈ S.sourceCone v := by
  rcases h with ⟨hi, x, y, valx, valy, hx, hy, hagree, hchange⟩
  rw [S.mem_sourceCone]
  exact ⟨hi, S.influence_mem_ancestor hi hx hy hagree hchange⟩

theorem essentialSet_subset_sourceCone (v : S.V) :
    S.essentialSet v ⊆ S.sourceCone v := by
  intro i hi
  classical
  rw [essentialSet, Finset.mem_filter] at hi
  exact S.essential_mem_sourceCone hi.2

theorem card_essential_le_card_cone (v : S.V) :
    (S.essentialSet v).card ≤ (S.sourceCone v).card :=
  Finset.card_le_card (S.essentialSet_subset_sourceCone v)

/-- A source event has itself as its only source ancestor. -/
theorem sourceCone_eq_singleton {v : S.V} (hs : S.IsSource v) :
    S.sourceCone v = {v} := by
  classical
  ext u
  constructor
  · intro hu
    rw [S.mem_sourceCone] at hu
    rw [Finset.mem_singleton]
    have hpath : ∀ w : S.V, S.Ancestor w v → w = v := by
      intro w hw
      cases hw with
      | refl => rfl
      | tail _ hstep =>
          exfalso
          have hcontra : False := by
            have hmem := hstep
            change _ ∈ S.parents v at hmem
            rw [hs] at hmem
            exact Finset.notMem_empty _ hmem
          exact hcontra
    exact hpath u hu.2
  · intro huv
    rw [Finset.mem_singleton] at huv
    subst huv
    rw [S.mem_sourceCone]
    exact ⟨hs, Relation.ReflTransGen.refl⟩

/-- If `v` is not a source, every source ancestor of `v` is a source ancestor
of one of its immediate parents. -/
theorem sourceCone_subset_biUnion_parents {v : S.V} (hns : ¬ S.IsSource v) :
    S.sourceCone v ⊆ (S.parents v).biUnion (fun p => S.sourceCone p) := by
  classical
  intro u hu
  rcases (S.mem_sourceCone).mp hu with ⟨husrc, hanc⟩
  cases hanc with
  | refl => exact absurd husrc hns
  | tail hprev hstep =>
      rw [Finset.mem_biUnion]
      refine ⟨_, hstep, ?_⟩
      rw [S.mem_sourceCone]
      exact ⟨husrc, hprev⟩

/-- With fan-in at most `b`, the causal past of an event of rank `d` contains
at most `b^d` source events. -/
theorem card_sourceCone_le_pow (b : ℕ) (hb : 1 ≤ b)
    (hfan : ∀ v, (S.parents v).card ≤ b) :
    ∀ v, (S.sourceCone v).card ≤ b ^ S.rank v := by
  have key : ∀ n, ∀ v : S.V, S.rank v ≤ n →
      (S.sourceCone v).card ≤ b ^ S.rank v := by
    intro n
    induction n with
    | zero =>
      intro v hv
      have hs : S.IsSource v := by
        by_contra hns
        rcases Finset.ne_empty_iff_nonempty.mp hns with ⟨u, hu⟩
        have := S.parents_rank v u hu
        omega
      rw [S.sourceCone_eq_singleton hs, Finset.card_singleton,
        S.rank_source v hs, pow_zero]
    | succ n ih =>
      intro v hv
      by_cases hs : S.IsSource v
      · rw [S.sourceCone_eq_singleton hs, Finset.card_singleton,
          S.rank_source v hs, pow_zero]
      · have hsub := S.sourceCone_subset_biUnion_parents hs
        calc
          (S.sourceCone v).card
              ≤ ((S.parents v).biUnion (fun p => S.sourceCone p)).card :=
                Finset.card_le_card hsub
          _ ≤ (S.parents v).card * b ^ (S.rank v - 1) := by
            refine Finset.card_biUnion_le_card_mul _ _ _ ?_
            intro p hp
            have hpr : S.rank p < S.rank v := S.parents_rank v p hp
            have hle : S.rank p ≤ S.rank v - 1 := by omega
            exact (ih p (by omega)).trans (Nat.pow_le_pow_right hb hle)
          _ ≤ b * b ^ (S.rank v - 1) :=
            Nat.mul_le_mul_right _ (hfan v)
          _ = b ^ S.rank v := by
            have hpos : 0 < S.rank v := by
              by_contra hzero
              rcases Finset.ne_empty_iff_nonempty.mp hs with ⟨u, hu⟩
              have := S.parents_rank v u hu
              omega
            rw [mul_comm, ← Nat.pow_succ]
            congr 1
            omega
  intro v
  exact key (S.rank v) v le_rfl

/-- Bounded-fan-in depth lower bound: at most `b^d` distinct essential source
variables can influence a rank-`d` event. -/
theorem card_essential_le_pow (b : ℕ) (hb : 1 ≤ b)
    (hfan : ∀ v, (S.parents v).card ≤ b) (v : S.V) :
    (S.essentialSet v).card ≤ b ^ S.rank v :=
  (S.card_essential_le_card_cone v).trans (S.card_sourceCone_le_pow b hb hfan v)

/-! ## Down-sets and separated-frontier capacity -/

/-- A finite down-set: closed under taking causal parents. -/
def downSet (A : Finset S.V) : Prop :=
  ∀ v ∈ A, ∀ u ∈ S.parents v, u ∈ A

/-- The outgoing boundary of a down-set: events in `A` having a child outside
`A`. -/
noncomputable def boundary (A : Finset S.V) : Finset S.V := by
  classical
  exact A.filter (fun v => ∃ w, w ∉ A ∧ v ∈ S.parents w)

theorem mem_boundary {A : Finset S.V} {v : S.V} :
    v ∈ S.boundary A ↔ v ∈ A ∧ ∃ w, w ∉ A ∧ v ∈ S.parents w := by
  classical
  simp [boundary]

/-- Every ancestor of an event in a down-set lies in the down-set. -/
theorem ancestor_mem_of_downSet {A : Finset S.V} (hA : S.downSet A)
    {u v : S.V} (hanc : S.Ancestor u v) (hv : v ∈ A) : u ∈ A := by
  revert hv
  induction hanc with
  | refl => intro hv; exact hv
  | tail _ hstep ih =>
      intro hv
      exact ih (hA _ hv _ hstep)

/-- Source ancestors of an event in a down-set lie in the down-set. -/
theorem sourceCone_subset_of_downSet {A : Finset S.V} (hA : S.downSet A)
    {v : S.V} (hv : v ∈ A) : S.sourceCone v ⊆ A := by
  intro u hu
  rcases (S.mem_sourceCone).mp hu with ⟨_, hanc⟩
  exact S.ancestor_mem_of_downSet hA hanc hv

/-- The states on the outgoing boundary of a down-set separate computations
that agree on all sources outside the down-set. -/
theorem boundary_separates {A : Finset S.V} (hA : S.downSet A)
    {o : S.V} (ho : o ∉ A)
    {x x' : S.V → Bool} {val val' : S.V → Bool}
    (hval : S.Compatible x val) (hval' : S.Compatible x' val')
    (hout : ∀ s, S.IsSource s → s ∉ A → x s = x' s)
    (hbound : ∀ b ∈ S.boundary A, val b = val' b) :
    val o = val' o := by
  have key : ∀ n, ∀ w : S.V, S.rank w ≤ n → w ∉ A → val w = val' w := by
    intro n
    induction n with
    | zero =>
      intro w hw hwA
      have hs : S.IsSource w := by
        by_contra hns
        rcases Finset.ne_empty_iff_nonempty.mp hns with ⟨u, hu⟩
        have := S.parents_rank w u hu
        omega
      rw [hval.1 w hs, hval'.1 w hs]
      exact hout w hs hwA
    | succ n ih =>
      intro w hw hwA
      by_cases hs : S.IsSource w
      · rw [hval.1 w hs, hval'.1 w hs]
        exact hout w hs hwA
      · rw [hval.2 w hs, hval'.2 w hs]
        congr 1
        funext u hu
        by_cases huA : u ∈ A
        · have hub : u ∈ S.boundary A := by
            rw [S.mem_boundary]
            exact ⟨huA, w, hwA, hu⟩
          exact hbound u hub
        · exact ih u (by have := S.parents_rank w u hu; omega) huA
  exact key (S.rank o) o le_rfl ho

/-- Boundary capacity bound.  Let `ι` be a finite family of input states all
agreeing on sources outside the down-set `A`, with compatible valuations whose
outputs at `o` are pairwise distinct.  Then the boundary has at least
`log_2 |ι|` one-bit events; explicitly, `|ι| ≤ 2^{|∂A|}`. -/
theorem boundary_card_lower {A : Finset S.V} (hA : S.downSet A)
    {o : S.V} (ho : o ∉ A) {ι : Type} [Fintype ι]
    (x : ι → S.V → Bool) (val : ι → S.V → Bool)
    (hval : ∀ q, S.Compatible (x q) (val q))
    (hout : ∀ q q', ∀ s, S.IsSource s → s ∉ A → x q s = x q' s)
    (hinj : Function.Injective fun q => val q o)
    (n : ℕ) (hcard : Fintype.card ι = 2 ^ n) :
    n ≤ (S.boundary A).card := by
  classical
  let B := {b : S.V // b ∈ S.boundary A}
  let bm : ι → (B → Bool) := fun q b => val q b.1
  have hbm_inj : Function.Injective bm := by
    intro q q' hq
    apply hinj
    apply S.boundary_separates hA ho (hval q) (hval q') (hout q q')
    intro b hb
    have := congrFun hq ⟨b, hb⟩
    simpa [bm] using this
  have hle : Fintype.card ι ≤ Fintype.card (B → Bool) :=
    Fintype.card_le_of_injective bm hbm_inj
  have hB : Fintype.card B = (S.boundary A).card := Fintype.card_coe _
  have hfun : Fintype.card (B → Bool) = 2 ^ (S.boundary A).card := by
    rw [Fintype.card_fun, hB]
    simp
  rw [hcard, hfun] at hle
  exact (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).mp hle

end LocalSystem

end CausalFabric
