import Mathlib

/-!
# Wave-8 finite core: repair dependence and catalytic production

Orientation (DIRECTION.md, W9-I): restoration, dependency and productive
closure are different operational properties. Blocks, damage, repair and
non-consuming production rules are supplied specializations. The finite
witnesses delimit these models; they do not define sustained generativity.
-/

namespace CausalFabric.Wave9Formal

namespace Repair

variable {S Q : Type*} [DecidableEq S]

/-- The repair channel receives only surviving values and erasure positions. -/
def erase (D : Finset S) (w : S → Q) : S → Option Q :=
  fun i => if i ∈ D then none else some (w i)

/-- Exact restoration specializes W8-A's injective observed-type case. -/
def Restores (W : Finset (S → Q)) (damage : Finset (Finset S))
    (ρ : (S → Option Q) → S → Q) : Prop :=
  ∀ D ∈ damage, ∀ w ∈ W, ρ (erase D w) = w

/-- W8-A Definition 2.5, with its actual survivor-only repair channel. -/
def Dep (W : Finset (S → Q)) (damage : Finset (Finset S))
    (ρ : (S → Option Q) → S → Q) (i j : S) : Prop :=
  i ≠ j ∧ ∃ D ∈ damage, i ∈ D ∧ j ∉ D ∧
    ∃ w ∈ W, ∃ v ∈ W,
      (∀ k, k ∉ D → k ≠ j → w k = v k) ∧
      ρ (erase D w) i ≠ ρ (erase D v) i

def CoordinateInjective (W : Finset (S → Q)) : Prop :=
  ∀ k w, w ∈ W → ∀ v, v ∈ W → w k = v k → w = v

theorem dep_irrefl (W : Finset (S → Q)) (damage : Finset (Finset S))
    (ρ : (S → Option Q) → S → Q) (i : S) : ¬ Dep W damage ρ i i :=
  fun h => h.1 rfl

/-- A spare agreeing coordinate prevents dependence, independently of repair
correctness. This is the actual mechanism behind the corrected W8-A E1. -/
theorem no_dep_of_spare (W : Finset (S → Q)) (damage : Finset (Finset S))
    (ρ : (S → Option Q) → S → Q) (hc : CoordinateInjective W)
    (hs : ∀ D ∈ damage, ∀ j, ∃ k, k ∉ D ∧ k ≠ j) (i j : S) :
    ¬ Dep W damage ρ i j := by
  rintro ⟨_, D, hD, _, _, w, hw, v, hv, ha, hd⟩
  obtain ⟨k, hk, hkj⟩ := hs D hD j
  have he := hc k w hw v hv (ha k hk hkj)
  exact hd (by rw [he])

theorem no_dep_of_damage_card [Fintype S]
    (W : Finset (S → Q)) (damage : Finset (Finset S))
    (ρ : (S → Option Q) → S → Q) (hc : CoordinateInjective W)
    (hb : ∀ D ∈ damage, D.card + 1 < Fintype.card S) (i j : S) :
    ¬ Dep W damage ρ i j := by
  apply no_dep_of_spare W damage ρ hc _ i j
  intro D hD j
  by_contra hn
  push Not at hn
  have hu : (Finset.univ : Finset S) ⊆ insert j D := by
    intro k _
    by_cases hk : k ∈ D
    · exact Finset.mem_insert_of_mem hk
    · rw [hn k hk]
      exact Finset.mem_insert_self _ _
  have hcard := (Finset.card_le_card hu).trans (Finset.card_insert_le j D)
  have := hb D hD
  simp only [Finset.card_univ] at hcard
  omega

theorem single_erasure_no_dep [Fintype S]
    (W : Finset (S → Q)) (damage : Finset (Finset S))
    (ρ : (S → Option Q) → S → Q) (hc : CoordinateInjective W)
    (hs : 3 ≤ Fintype.card S) (hd : ∀ D ∈ damage, D.card ≤ 1) (i j : S) :
    ¬ Dep W damage ρ i j := by
  apply no_dep_of_damage_card W damage ρ hc _ i j
  intro D hD
  have := hd D hD
  omega

abbrev Block := Fin 3

def replicaWord (b : Bool) : Block → Bool := fun _ => b
def replicaWords : Finset (Block → Bool) := {replicaWord false, replicaWord true}

/-- Choose the first surviving block; the default is used only on total erasure. -/
def replicaRepair (u : Block → Option Bool) : Block → Bool :=
  fun _ => (u 0).getD ((u 1).getD ((u 2).getD false))

def singleDamage : Finset (Finset Block) := {∅, {0}, {1}, {2}}
def doubleDamage : Finset (Finset Block) :=
  {∅, {0}, {1}, {2}, {0, 1}, {0, 2}, {1, 2}}

theorem singleDamage_iff_card (D : Finset Block) :
    D ∈ singleDamage ↔ D.card ≤ 1 := by
  revert D
  decide

theorem doubleDamage_iff_card (D : Finset Block) :
    D ∈ doubleDamage ↔ D.card ≤ 2 := by
  revert D
  decide

theorem replica_coordinate_injective : CoordinateInjective replicaWords := by
  unfold CoordinateInjective
  decide

theorem replica_restores :
    Restores replicaWords doubleDamage replicaRepair := by
  unfold Restores
  decide

theorem replica_single_restores :
    Restores replicaWords singleDamage replicaRepair := by
  unfold Restores
  decide

theorem replica_single_no_dep (i j : Block) :
    ¬ Dep replicaWords singleDamage replicaRepair i j := by
  apply single_erasure_no_dep replicaWords singleDamage replicaRepair
    replica_coordinate_injective (by decide) (by decide)

/-- Exact counterexample: erasing blocks 0,1 makes block 2 essential to repair 0. -/
theorem replica_multiblock_dep :
    Dep replicaWords doubleDamage replicaRepair 0 2 := by
  unfold Dep
  decide

theorem replica_double_dep_iff (i j : Block) :
    Dep replicaWords doubleDamage replicaRepair i j ↔ i ≠ j := by
  revert i j
  unfold Dep
  decide

/-- Nonempty words, genuine damage, restoration, and the changed dependence
relation are checked on one and the same finite model. -/
theorem replica_boundary_witness :
    replicaWords.Nonempty ∧ (∅ : Finset Block) ∈ doubleDamage ∧
    ({0, 1} : Finset Block) ∈ doubleDamage ∧
    CoordinateInjective replicaWords ∧
    Restores replicaWords doubleDamage replicaRepair ∧
    (∀ i j, ¬ Dep replicaWords singleDamage replicaRepair i j) ∧
    Dep replicaWords doubleDamage replicaRepair 0 2 := by
  exact ⟨by decide, by decide, by decide, replica_coordinate_injective,
    replica_restores, replica_single_no_dep, replica_multiblock_dep⟩

end Repair

namespace Production

variable {X : Type*}

/-- Finite reactant/product sets; a firing adds products without consumption. -/
structure Reaction (X : Type*) where
  input : Finset X
  output : Finset X
  deriving DecidableEq

abbrev Fabric (X : Type*) := Set (Reaction X)

def Closed (F : Fabric X) (S : Set X) : Prop :=
  ∀ r ∈ F, (↑r.input : Set X) ⊆ S → (↑r.output : Set X) ⊆ S

def SourceFree (F : Fabric X) : Prop := ∀ r ∈ F, r.input.Nonempty

def SelfProducing (F : Fabric X) (S : Set X) : Prop :=
  ∀ x ∈ S, ∃ r ∈ F, r.input.Nonempty ∧ (↑r.input : Set X) ⊆ S ∧ x ∈ r.output

def Organization (F : Fabric X) (S : Set X) : Prop :=
  S.Nonempty ∧ Closed F S ∧ SelfProducing F S

/-- A finite derivation tree, with no chosen firing order or global clock. -/
inductive Generated (F : Fabric X) (S : Set X) : X → Prop
  | seed {x} : x ∈ S → Generated F S x
  | fire {r} : r ∈ F → (∀ a ∈ r.input, Generated F S a) →
      ∀ x ∈ r.output, Generated F S x

def closure (F : Fabric X) (S : Set X) : Set X := {x | Generated F S x}

theorem subset_closure (F : Fabric X) (S : Set X) : S ⊆ closure F S :=
  fun _ h => Generated.seed h

theorem closure_closed (F : Fabric X) (S : Set X) : Closed F (closure F S) := by
  intro r hr ha x hx
  exact Generated.fire hr ha x hx

theorem closure_least (F : Fabric X) {S T : Set X}
    (hst : S ⊆ T) (ht : Closed F T) : closure F S ⊆ T := by
  intro x hx
  induction hx with
  | seed h => exact hst h
  | fire hr _ x hx ih => exact ht _ hr ih hx

/-- Matches W8-K's intersection-of-closed-supersets definition exactly. -/
theorem closure_eq_intersection (F : Fabric X) (S : Set X) :
    closure F S = ⋂₀ {T | S ⊆ T ∧ Closed F T} := by
  apply Set.Subset.antisymm
  · intro x hx T hT
    exact closure_least F hT.1 hT.2 hx
  · intro x hx
    exact hx (closure F S) ⟨subset_closure F S, closure_closed F S⟩

theorem closure_mono (F : Fabric X) {S T : Set X} (h : S ⊆ T) :
    closure F S ⊆ closure F T :=
  closure_least F (h.trans (subset_closure F T)) (closure_closed F T)

theorem closure_eq_of_closed (F : Fabric X) {S : Set X} (h : Closed F S) :
    closure F S = S :=
  Set.Subset.antisymm (closure_least F (Set.Subset.refl _) h) (subset_closure F S)

theorem closure_idempotent (F : Fabric X) (S : Set X) :
    closure F (closure F S) = closure F S :=
  closure_eq_of_closed F (closure_closed F S)

theorem closed_iff_closure_eq (F : Fabric X) (S : Set X) :
    Closed F S ↔ closure F S = S := by
  constructor
  · exact closure_eq_of_closed F
  · intro h
    rw [← h]
    exact closure_closed F S

/-- A closed organization's generated subsets cannot strictly extend it. -/
theorem absorption (F : Fabric X) {S T : Set X} (hs : Closed F S)
    (ht : T ⊆ closure F S) : T ⊆ S := by
  simpa only [closure_eq_of_closed F hs] using ht

theorem organization_no_strict_expansion (F : Fabric X) {S : Set X}
    (hs : Organization F S) : ¬ S ⊂ closure F S := by
  rw [closure_eq_of_closed F hs.2.1]
  exact irrefl _

/-- Source-freeness is necessary for new types to have nonempty producers. -/
theorem closure_selfProducing (F : Fabric X) (hf : SourceFree F)
    {S : Set X} (hs : SelfProducing F S) : SelfProducing F (closure F S) := by
  intro x hx
  cases hx with
  | seed h =>
    obtain ⟨r, hr, hn, ha, ho⟩ := hs x h
    exact ⟨r, hr, hn, ha.trans (subset_closure F S), ho⟩
  | fire hr ha y hy =>
    exact ⟨_, hr, hf _ hr, ha, hy⟩

theorem closure_organization (F : Fabric X) (hf : SourceFree F)
    {S : Set X} (hn : S.Nonempty) (hs : SelfProducing F S) :
    Organization F (closure F S) :=
  ⟨hn.mono (subset_closure F S), closure_closed F S, closure_selfProducing F hf hs⟩

/-- One parallel expansion is a proof device, not a primitive clock. -/
def expand (F : Fabric X) (S : Set X) : Set X :=
  S ∪ {x | ∃ r ∈ F, (↑r.input : Set X) ⊆ S ∧ x ∈ r.output}

def rounds (F : Fabric X) (S : Set X) : ℕ → Set X
  | 0 => S
  | n + 1 => expand F (rounds F S n)

theorem subset_expand (F : Fabric X) (S : Set X) : S ⊆ expand F S :=
  Set.subset_union_left

theorem closed_of_expand_eq (F : Fabric X) {S : Set X}
    (h : expand F S = S) : Closed F S := by
  intro r hr ha x hx
  rw [← h]
  exact Or.inr ⟨r, hr, ha, hx⟩

theorem rounds_mono (F : Fabric X) (S : Set X) : Monotone (rounds F S) :=
  monotone_nat_of_le_succ (fun n => subset_expand F (rounds F S n))

theorem rounds_subset_closure (F : Fabric X) (S : Set X) (n : ℕ) :
    rounds F S n ⊆ closure F S := by
  induction n with
  | zero => exact subset_closure F S
  | succ n ih =>
    intro x hx
    rcases hx with hx | ⟨r, hr, ha, ho⟩
    · exact ih hx
    · exact closure_closed F S r hr (ha.trans ih) ho

theorem stationary_round_eq_closure (F : Fabric X) (S : Set X) (n : ℕ)
    (h : rounds F S (n + 1) = rounds F S n) :
    rounds F S n = closure F S := by
  apply Set.Subset.antisymm (rounds_subset_closure F S n)
  exact closure_least F (rounds_mono F S (Nat.zero_le n)) (closed_of_expand_eq F h)

/-- W8-K Proposition 1(3): some round at or before |X| is stationary.
The proof uses strict cardinality growth, not a bounded search. -/
theorem finite_stationary_round [Finite X] (F : Fabric X) (S : Set X) :
    ∃ n ≤ Nat.card X, rounds F S (n + 1) = rounds F S n := by
  classical
  by_contra hn
  push Not at hn
  have growth : ∀ n ≤ Nat.card X + 1, n ≤ (rounds F S n).ncard := by
    intro n
    induction n with
    | zero => intro _; exact Nat.zero_le _
    | succ n ih =>
      intro hb
      have hlt : rounds F S n ⊂ rounds F S (n + 1) :=
        Set.ssubset_iff_subset_ne.mpr
          ⟨rounds_mono F S (Nat.le_succ n), Ne.symm (hn n (by omega))⟩
      have hc := Set.ncard_lt_ncard hlt
      have hi := ih (by omega)
      omega
  have hg := growth (Nat.card X + 1) (le_refl _)
  have hc := Set.ncard_le_card (rounds F S (Nat.card X + 1))
  omega

theorem finite_closure_reached [Finite X] (F : Fabric X) (S : Set X) :
    ∃ n ≤ Nat.card X, rounds F S n = closure F S := by
  obtain ⟨n, hn, he⟩ := finite_stationary_round F S
  exact ⟨n, hn, stationary_round_eq_closure F S n he⟩

/-- A reactant-to-product edge, derived from the rule hypergraph. -/
def Depends (F : Fabric X) (x y : X) : Prop :=
  ∃ r ∈ F, x ∈ r.input ∧ y ∈ r.output

/-- A cycle is a nonempty closed directed walk (`TransGen`, not reflexive
closure). Self-production already requires nonempty inputs, so no separate
source-free assumption is needed for this finite necessity result. -/
theorem finite_selfProducing_cycle [Finite X] (F : Fabric X) {S : Set X}
    (hn : S.Nonempty) (hs : SelfProducing F S) :
    ∃ x, Relation.TransGen (Depends F) x x := by
  classical
  by_contra hc
  push Not at hc
  let : Std.Irrefl (Relation.TransGen (Depends F)) := ⟨hc⟩
  have wf := Finite.wellFounded_of_trans_of_irrefl (Relation.TransGen (Depends F))
  obtain ⟨x, hx, hm⟩ := wf.has_min S hn
  obtain ⟨r, hr, ⟨a, ha⟩, hi, ho⟩ := hs x hx
  exact hm a (hi ha) (Relation.TransGen.single ⟨r, hr, ha, ho⟩)

/-- W8-K's cycle-without-renewal example: a+b→a and b→∅. -/
def blockedCycle : Fabric Bool :=
  {r | r = ⟨{false, true}, {false}⟩ ∨ r = ⟨{true}, ∅⟩}

theorem blockedCycle_sourceFree : SourceFree blockedCycle := by
  intro r hr
  rcases hr with rfl | rfl <;> simp

theorem blockedCycle_has_cycle :
    Relation.TransGen (Depends blockedCycle) false false := by
  exact Relation.TransGen.single
    ⟨⟨{false, true}, {false}⟩, Or.inl rfl, by simp, by simp⟩

theorem blockedCycle_no_organization : ¬ ∃ S, Organization blockedCycle S := by
  rintro ⟨S, ⟨x, hx⟩, _, hs⟩
  have ht : true ∉ S := by
    intro h
    obtain ⟨r, hr, _, _, ho⟩ := hs true h
    rcases hr with rfl | rfl <;> simp at ho
  obtain ⟨r, hr, _, ha, ho⟩ := hs x hx
  rcases hr with rfl | rfl
  · exact ht (ha (by simp))
  · simp at ho

theorem cycle_not_sufficient_witness :
    SourceFree blockedCycle ∧
    Relation.TransGen (Depends blockedCycle) false false ∧
    ¬ (∃ S, Organization blockedCycle S) :=
  ⟨blockedCycle_sourceFree, blockedCycle_has_cycle, blockedCycle_no_organization⟩

/-- Self-loop decoration changes producers but not the closed-set test. -/
def withLoops [DecidableEq X] (F : Fabric X) (L : Set X) : Fabric X :=
  F ∪ {r | ∃ x ∈ L, r = ⟨{x}, {x}⟩}

theorem closed_withLoops_iff [DecidableEq X]
    (F : Fabric X) (L S : Set X) : Closed (withLoops F L) S ↔ Closed F S := by
  constructor
  · intro h r hr
    exact h r (Or.inl hr)
  · intro h r hr ha
    rcases hr with hr | ⟨x, _, rfl⟩
    · exact h r hr ha
    · exact ha

theorem closure_withLoops [DecidableEq X] (F : Fabric X) (L S : Set X) :
    closure (withLoops F L) S = closure F S := by
  apply Set.Subset.antisymm
  · exact closure_least _ (subset_closure F S)
      ((closed_withLoops_iff F L _).mpr (closure_closed F S))
  · exact closure_least F (subset_closure _ S)
      ((closed_withLoops_iff F L _).mp (closure_closed _ S))

/-- W8-K's one-type pair includes the inert output/decay rule in both fabrics. -/
def decay : Reaction Unit := ⟨{()}, ∅⟩
def inert : Fabric Unit := {decay}
def renewing : Fabric Unit := withLoops inert Set.univ

theorem inert_closed (S : Set Unit) : Closed inert S := by
  intro r hr _ x hx
  have he : r = decay := hr
  subst r
  simp [decay] at hx

theorem inert_no_organization : ¬ ∃ S, Organization inert S := by
  rintro ⟨S, ⟨x, hx⟩, _, hs⟩
  obtain ⟨r, hr, _, _, ho⟩ := hs x hx
  have he : r = decay := hr
  subst r
  simp [decay] at ho

theorem renewing_organization : Organization renewing Set.univ := by
  refine ⟨⟨(), Set.mem_univ _⟩, ?_, ?_⟩
  · exact (closed_withLoops_iff inert Set.univ Set.univ).mpr (inert_closed _)
  · intro x _
    exact ⟨⟨{x}, {x}⟩, Or.inr ⟨x, Set.mem_univ _, rfl⟩,
      Finset.singleton_nonempty x, Set.subset_univ _, Finset.mem_singleton_self x⟩

theorem renewal_not_determined_by_closure :
    (∀ S, closure inert S = closure renewing S) ∧
    (¬ ∃ S, Organization inert S) ∧ Organization renewing Set.univ := by
  exact ⟨fun S => (closure_withLoops inert Set.univ S).symm,
    inert_no_organization, renewing_organization⟩

/-- Two-type expansion: false produces itself and true. -/
def expansion : Fabric Bool := {r | r = ⟨{false}, {false}⟩ ∨ r = ⟨{false}, {true}⟩}

theorem expansion_sourceFree : SourceFree expansion := by
  intro r hr
  rcases hr with rfl | rfl <;> exact Finset.singleton_nonempty false

theorem expansion_seed_selfProducing : SelfProducing expansion {false} := by
  intro x hx
  have he : x = false := hx
  subst x
  exact ⟨⟨{false}, {false}⟩, Or.inl rfl, Finset.singleton_nonempty _,
    by simp, by simp⟩

theorem expansion_closure : closure expansion {false} = Set.univ := by
  apply Set.Subset.antisymm (Set.subset_univ _)
  intro x _
  cases x with
  | false => exact Generated.seed (Set.mem_singleton false)
  | true =>
    apply Generated.fire (r := ⟨{false}, {true}⟩) (Or.inr rfl) _ true (by simp)
    intro a ha
    have he : a = false := Finset.mem_singleton.mp ha
    subst a
    exact Generated.seed (Set.mem_singleton false)

theorem expansion_witness :
    SelfProducing expansion {false} ∧
    ({false} : Set Bool) ⊂ closure expansion {false} ∧
    Organization expansion Set.univ ∧
    closure expansion Set.univ = Set.univ := by
  refine ⟨expansion_seed_selfProducing, ?_, ?_, ?_⟩
  · rw [expansion_closure]
    exact Set.ssubset_iff_subset_ne.mpr ⟨Set.subset_univ _, by
      intro h
      have : true ∈ ({false} : Set Bool) := h.symm ▸ Set.mem_univ true
      simp at this⟩
  · rw [← expansion_closure]
    exact closure_organization expansion expansion_sourceFree
      (Set.singleton_nonempty _) expansion_seed_selfProducing
  · exact closure_eq_of_closed expansion (by intro r _ _; exact Set.subset_univ _)

end Production

end CausalFabric.Wave9Formal
