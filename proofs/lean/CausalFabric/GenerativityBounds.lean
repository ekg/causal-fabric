import Mathlib

/-!
# Generativity bounds: finite interfaces, horizons, conflict branches, towers, and repair records

Finite Lean cores for Wave-3 T1 Theorems 1, 2, 4 and the Wave-2 W6/W7 finite
schemas, used in Wave 4.  Everything is a finite combinatorial statement; no
global clock, foliation, geometry, or physical interpretation is assumed.

Contents:
1. `bounded_interface_chain_bound`: operational types are subsets of
   `PortWord q m × PortWord q m`, so an injective (pairwise distinct) chain of
   length `n` has `n + 1 ≤ 2 ^ (Nm q m ^ 2)` types.  Witness: `q = 2, m = 0`
   attains the bound `2`.
2. `FiniteHorizon.horizon_card_le`: a rooted causal past of depth `≤ h` where
   each event has at most `k` immediate predecessors has at most
   `∑_{j=0}^{h} k^j` events.  Witness: `k = 2, h = 1` attains `3`.
3. `W6`: finite conflict-branch schema; each branch config is a valid
   configuration of size at most `N + 1`, all sizes `1..N` heights occur across
   mutually conflicting branches, and no single configuration is unbounded.
4. `PreprogrammedTower`: finite W7 schema; designated embeddings with fresh
   elements force strictly increasing stage cardinalities, with explicit
   witness `finTower` of stage cardinality `n + 1`.
5. `ExactRepairModel`: deterministic exact restoration from `r` surviving
   record bits makes the damage record injective, giving `n + 1 ≤ 2^r`, i.e.
   `n ≤ 2^r - 1`; `identityModel` attains the bound for every `r`.
-/

namespace CausalFabric.GenerativityBounds

open Function
open scoped BigOperators

/-! ## 1. Finite bounded-interface type/cardinality bound -/

/-- Words of length at most `m` over an alphabet of size `q`. -/
abbrev PortWord (q m : ℕ) := Σ l : Fin (m + 1), (Fin l.val → Fin q)

/-- Number `N_m = 1 + q + ... + q^m` of words of length at most `m`. -/
def Nm (q m : ℕ) : ℕ := (Finset.range (m + 1)).sum (fun i => q ^ i)

/-- Operational types: binary behavior relations on words of length `≤ m`. -/
abbrev PortType (q m : ℕ) := Finset (PortWord q m × PortWord q m)

theorem card_portWord (q m : ℕ) : Fintype.card (PortWord q m) = Nm q m := by
  unfold PortWord Nm
  rw [Fintype.card_sigma]
  simp only [Fintype.card_fun, Fintype.card_fin]
  exact Fin.sum_univ_eq_sum_range (fun i => q ^ i) (m + 1)

theorem card_portType (q m : ℕ) :
    Fintype.card (PortType q m) = 2 ^ (Nm q m ^ 2) := by
  unfold PortType
  rw [Fintype.card_finset]
  rw [Fintype.card_prod, card_portWord]
  ring

/-- **T1 Theorem 1, finite form.**  A chain of `n + 1` pairwise distinct
operational types with at most `m` ports and alphabet size `q` satisfies
`n + 1 ≤ 2 ^ (N_m ^ 2)`.  Hence no arbitrarily long progressive chain fits in a
fixed finite interface and finite alphabet. -/
theorem bounded_interface_chain_bound {q m n : ℕ}
    (f : Fin (n + 1) → PortType q m) (hf : Function.Injective f) :
    n + 1 ≤ 2 ^ (Nm q m ^ 2) := by
  have hcard := Fintype.card_le_of_injective f hf
  rw [Fintype.card_fin, card_portType] at hcard
  exact hcard

/-- Non-vacuity and sharpness: with `q = 2, m = 0` there are two types
(empty and full behavior on the unique empty word), and the bound `2` is
attained by a two-stage chain. -/
def emptyType20 : PortType 2 0 := ∅
def fullType20 : PortType 2 0 := Finset.univ

theorem emptyType20_ne_fullType20 : emptyType20 ≠ fullType20 := by
  intro h
  let w : PortWord 2 0 := ⟨⟨0, Nat.zero_lt_one⟩, fun i => Fin.elim0 i⟩
  have hmem : (w, w) ∈ fullType20 := Finset.mem_univ (w, w)
  rw [← h] at hmem
  simp [emptyType20, fullType20] at hmem

theorem interface_bound_attained :
    ∃ f : Fin 2 → PortType 2 0, Function.Injective f ∧
      (2 : ℕ) = 2 ^ (Nm 2 0 ^ 2) := by
  refine ⟨fun i => if i = 0 then emptyType20 else fullType20, ?_, ?_⟩
  · intro i j hij
    fin_cases i <;> fin_cases j <;> simp at hij ⊢
    · exact emptyType20_ne_fullType20 hij
    · exact emptyType20_ne_fullType20 hij.symm
  · simp [Nm]

/-! ## 2. Finite causal-horizon bound -/

/-- A finite rooted causal past: `root` is the observer; `depth` is causal
distance from the root (so `preds e` are events immediately below `e`, at depth
`depth e + 1`), each event has at most `k` immediate predecessors, every
non-root event is covered by some predecessor set, and depth is at most `h`. -/
structure FiniteHorizon (k h : ℕ) where
  E : Type
  fintypeE : Fintype E
  decE : DecidableEq E
  root : E
  depth : E → ℕ
  preds : E → Finset E
  depth_root : depth root = 0
  depth_eq_zero : ∀ e, depth e = 0 ↔ e = root
  depth_le : ∀ e, depth e ≤ h
  preds_depth : ∀ e x, x ∈ preds e → depth x = depth e + 1
  preds_card : ∀ e, (preds e).card ≤ k
  covered : ∀ x, x ≠ root → ∃ e, x ∈ preds e

attribute [instance] FiniteHorizon.fintypeE FiniteHorizon.decE

namespace FiniteHorizon

variable {k h : ℕ} (H : FiniteHorizon k h)

/-- Events at depth `j`. -/
def layer (j : ℕ) : Finset H.E :=
  Finset.univ.filter (fun e => H.depth e = j)

theorem layer_zero_card_le : (H.layer 0).card ≤ 1 := by
  have hsub : H.layer 0 ⊆ {H.root} := by
    intro e he
    simp only [layer, Finset.mem_filter, Finset.mem_univ, true_and] at he
    exact Finset.mem_singleton.mpr ((H.depth_eq_zero e).mp he)
  calc (H.layer 0).card ≤ ({H.root} : Finset H.E).card := Finset.card_le_card hsub
    _ = 1 := by simp

theorem layer_succ_card_le (j : ℕ) :
    (H.layer (j + 1)).card ≤ k * (H.layer j).card := by
  have hsub : H.layer (j + 1) ⊆ (H.layer j).biUnion H.preds := by
    intro x hx
    simp only [layer, Finset.mem_filter, Finset.mem_univ, true_and] at hx
    have hxne : x ≠ H.root := by
      intro hxr
      subst hxr
      have := H.depth_root
      omega
    obtain ⟨e, he⟩ := H.covered x hxne
    have hd : H.depth x = H.depth e + 1 := H.preds_depth e x he
    have hde : H.depth e = j := by omega
    exact Finset.mem_biUnion.mpr ⟨e, by simp [layer, hde], he⟩
  have h1 := Finset.card_le_card hsub
  have h2 : ((H.layer j).biUnion H.preds).card ≤
      (H.layer j).sum (fun e => (H.preds e).card) := Finset.card_biUnion_le
  have h3 : ((H.layer j).sum (fun e => (H.preds e).card)) ≤ (H.layer j).sum (fun _ => k) :=
    Finset.sum_le_sum (fun e _ => H.preds_card e)
  have h4 : ((H.layer j).sum (fun _ => k)) = (H.layer j).card * k := by
    simp [Finset.sum_const, nsmul_eq_mul]
  calc (H.layer (j + 1)).card
      ≤ ((H.layer j).biUnion H.preds).card := h1
    _ ≤ (H.layer j).sum (fun e => (H.preds e).card) := h2
    _ ≤ (H.layer j).sum (fun _ => k) := h3
    _ = (H.layer j).card * k := h4
    _ = k * (H.layer j).card := Nat.mul_comm _ _

theorem layer_card_le : ∀ j, (H.layer j).card ≤ k ^ j := by
  intro j
  induction j with
  | zero => simpa using H.layer_zero_card_le
  | succ j ih =>
      calc (H.layer (j + 1)).card ≤ k * (H.layer j).card := H.layer_succ_card_le j
        _ ≤ k * k ^ j := Nat.mul_le_mul_left k ih
        _ = k ^ (j + 1) := by rw [pow_succ, Nat.mul_comm]

/-- **T1 Theorem 2, finite form.**  The whole causal past has at most
`1 + k + ... + k^h` events. -/
theorem horizon_card_le :
    Fintype.card H.E ≤ (Finset.range (h + 1)).sum (fun j => k ^ j) := by
  have hunion : (Finset.univ : Finset H.E) =
      (Finset.range (h + 1)).biUnion H.layer := by
    ext e
    constructor
    · intro _
      exact Finset.mem_biUnion.mpr ⟨H.depth e,
        Finset.mem_range.mpr (Nat.lt_succ_of_le (H.depth_le e)),
        by simp [layer]⟩
    · intro _
      exact Finset.mem_univ e
  calc Fintype.card H.E = (Finset.univ : Finset H.E).card := by simp
    _ = ((Finset.range (h + 1)).biUnion H.layer).card := by rw [hunion]
    _ ≤ (Finset.range (h + 1)).sum (fun j => (H.layer j).card) := Finset.card_biUnion_le
    _ ≤ (Finset.range (h + 1)).sum (fun j => k ^ j) :=
        Finset.sum_le_sum (fun j _ => H.layer_card_le j)

end FiniteHorizon

/-- Explicit non-vacuous witness: root with two immediate predecessors, so
`k = 2, h = 1`, cardinality `3 = 1 + 2`, attaining the bound. -/
def horizonWitness : FiniteHorizon 2 1 where
  E := Fin 3
  fintypeE := inferInstance
  decE := inferInstance
  root := 0
  depth := fun e => if e = 0 then 0 else 1
  preds := fun e => if e = 0 then {1, 2} else ∅
  depth_root := by simp
  depth_eq_zero := by intro e; fin_cases e <;> simp
  depth_le := by intro e; fin_cases e <;> simp
  preds_depth := by
    intro e x hx
    fin_cases e <;> fin_cases x <;> simp_all
  preds_card := by intro e; fin_cases e <;> simp
  covered := by
    intro x hx
    fin_cases x
    · exact absurd rfl hx
    · exact ⟨0, by simp⟩
    · exact ⟨0, by simp⟩

theorem horizonWitness_attains :
    Fintype.card horizonWitness.E = (Finset.range 2).sum (fun j => (2 : ℕ) ^ j) := by
  change Fintype.card (Fin 3) = (Finset.range 2).sum (fun j => (2 : ℕ) ^ j)
  norm_num

/-! ## 3. W6 finite conflict-branch schema -/

/-- Events of the finite W6 schema: `none` is the root; `some (b, i)` is
position `i` on branch `b` (valid positions satisfy `i < b.val + 1`). -/
abbrev W6Event (N : ℕ) := Option (Fin N × ℕ)

def w6Root {N : ℕ} : W6Event N := none

def w6Branch {N : ℕ} (b : Fin N) (i : Fin (b.val + 1)) : W6Event N :=
  some (b, i.val)

/-- Full branch `b`, with `b.val + 1` events plus the shared root. -/
def W6BranchConfig (N : ℕ) (b : Fin N) : Finset (W6Event N) :=
  insert none ((Finset.univ : Finset (Fin (b.val + 1))).image (fun i => w6Branch b i))

/-- Configurations are valid, root-downward-closed, prefix-closed, and use at
most one branch.  Branches conflict pairwise: no configuration contains events
from two distinct branches. -/
def W6IsConfig {N : ℕ} (x : Finset (W6Event N)) : Prop :=
  (∀ b n, some (b, n) ∈ x → n < b.val + 1) ∧
  (∀ e ∈ x, e ≠ none → none ∈ x) ∧
  (∀ b i, w6Branch b i ∈ x →
      ∀ j : Fin (b.val + 1), j.val ≤ i.val → w6Branch b j ∈ x) ∧
  (∀ b b' i i', b ≠ b' → w6Branch b i ∈ x → w6Branch b' i' ∈ x → False)

theorem W6_branchConfig_card {N : ℕ} (b : Fin N) :
    (W6BranchConfig N b).card = b.val + 2 := by
  unfold W6BranchConfig
  rw [Finset.card_insert_of_notMem]
  · rw [Finset.card_image_of_injective]
    · simp
    · intro i j hij
      have hval : i.val = j.val := by
        have := congrArg (fun e : W6Event N => match e with
          | none => 0
          | some p => p.2) hij
        simpa [w6Branch] using this
      exact Fin.ext hval
  · simp [w6Branch]

theorem W6_branchConfig_isConfig {N : ℕ} (b : Fin N) :
    W6IsConfig (W6BranchConfig N b) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro b' n hmem
    simp only [W6BranchConfig, Finset.mem_insert, Finset.mem_image, Finset.mem_univ,
      true_and, w6Branch, Option.some.injEq, Prod.mk.injEq] at hmem
    rcases hmem with hnone | ⟨i, hb, hi⟩
    · simp at hnone
    · subst hb
      omega
  · intro e he hne
    exact Finset.mem_insert.mpr (Or.inl rfl)
  · intro b' i' hmem j hj
    simp only [W6BranchConfig, Finset.mem_insert, Finset.mem_image, Finset.mem_univ,
      true_and, w6Branch, Option.some.injEq, Prod.mk.injEq] at hmem ⊢
    rcases hmem with hnone | ⟨k, hb, hk⟩
    · simp at hnone
    · subst hb
      exact Or.inr ⟨j, rfl, rfl⟩
  · intro b' b'' i i' hbb hmem1 hmem2
    simp only [W6BranchConfig, Finset.mem_insert, Finset.mem_image, Finset.mem_univ,
      true_and, w6Branch, Option.some.injEq, Prod.mk.injEq] at hmem1 hmem2
    rcases hmem1 with h1 | ⟨k1, hb1, _⟩
    · simp at h1
    · rcases hmem2 with h2 | ⟨k2, hb2, _⟩
      · simp at h2
      · exact hbb (hb1.symm.trans hb2)

/-- Every configuration is contained in a single branch configuration, so its
cardinality is at most `N + 1`. -/
theorem W6_config_subset_branch {N : ℕ} {x : Finset (W6Event N)}
    (hx : W6IsConfig x) (hne : ∃ e ∈ x, e ≠ none) :
    ∃ b : Fin N, x ⊆ W6BranchConfig N b := by
  obtain ⟨e, he, hne'⟩ := hne
  cases e with
  | none => exact absurd rfl hne'
  | some p =>
      obtain ⟨b, n⟩ := p
      have hvalid : n < b.val + 1 := hx.1 b n he
      refine ⟨b, ?_⟩
      intro y hy
      cases y with
      | none => exact Finset.mem_insert.mpr (Or.inl rfl)
      | some q =>
          obtain ⟨b', n'⟩ := q
          have hvalid' : n' < b'.val + 1 := hx.1 b' n' hy
          have hbb : b' = b := by
            by_contra hneq
            exact hx.2.2.2 b' b ⟨n', hvalid'⟩ ⟨n, hvalid⟩ hneq hy he
          subst hbb
          exact Finset.mem_insert.mpr (Or.inr
            (Finset.mem_image.mpr ⟨⟨n', hvalid'⟩, Finset.mem_univ _, by simp [w6Branch]⟩))

theorem W6_config_card_le {N : ℕ} {x : Finset (W6Event N)}
    (hx : W6IsConfig x) : x.card ≤ N + 1 := by
  by_cases hne : ∃ e ∈ x, e ≠ none
  · obtain ⟨b, hsub⟩ := W6_config_subset_branch hx hne
    calc x.card ≤ (W6BranchConfig N b).card := Finset.card_le_card hsub
      _ = b.val + 2 := W6_branchConfig_card b
      _ ≤ N + 1 := by omega
  · have hsub : x ⊆ {none} := by
      intro e he
      by_contra h
      have hne' : e ≠ none := by simpa using h
      exact hne ⟨e, he, hne'⟩
    calc x.card ≤ ({none} : Finset (W6Event N)).card := Finset.card_le_card hsub
      _ = 1 := by simp
      _ ≤ N + 1 := by omega

/-- **Finite W6 schema.**  For every height `n` with `1 ≤ n ≤ N` there is a
valid branch configuration of `n + 1` events (root plus `n` stages), so
arbitrary finite heights occur across configurations; but every configuration
has at most `N + 1` events, so no single configuration realizes height `> N`.
Branch configurations of distinct branches conflict. -/
theorem W6_all_heights_bounded {N n : ℕ} (h1 : 1 ≤ n) (hN : n ≤ N) :
    ∃ b : Fin N, W6IsConfig (W6BranchConfig N b) ∧
      (W6BranchConfig N b).card = n + 1 := by
  refine ⟨⟨n - 1, by omega⟩, W6_branchConfig_isConfig _, ?_⟩
  rw [W6_branchConfig_card]
  simp only [Fin.val_mk]
  omega

/-- Maximal branch height `N` is attained, while no configuration exceeds
`N + 1` events: the finite W6 boundary. -/
theorem W6_max_config_and_bound (N : ℕ) (hN : 1 ≤ N) :
    (∃ b : Fin N, (W6BranchConfig N b).card = N + 1) ∧
    (∀ x : Finset (W6Event N), W6IsConfig x → x.card ≤ N + 1) := by
  constructor
  · refine ⟨⟨N - 1, by omega⟩, ?_⟩
    rw [W6_branchConfig_card]
    simp only [Fin.val_mk]
    omega
  · intro x hx
    exact W6_config_card_le hx

/-- Explicit conflict witness (`N = 2`): the union of two distinct full
branches shares the root but contains events from both conflicting branches,
so it is not a configuration. -/
theorem W6_conflict_witness :
    let b0 : Fin 2 := ⟨0, by decide⟩
    let b1 : Fin 2 := ⟨1, by decide⟩
    W6IsConfig (W6BranchConfig 2 b0) ∧
    W6IsConfig (W6BranchConfig 2 b1) ∧
    ¬ W6IsConfig (W6BranchConfig 2 b0 ∪ W6BranchConfig 2 b1) := by
  intro b0 b1
  refine ⟨W6_branchConfig_isConfig b0, W6_branchConfig_isConfig b1, ?_⟩
  intro h
  have h0 : w6Branch b0 ⟨0, by decide⟩ ∈ W6BranchConfig 2 b0 ∪ W6BranchConfig 2 b1 :=
    Finset.mem_union.mpr (Or.inl (Finset.mem_insert.mpr (Or.inr
      (Finset.mem_image.mpr ⟨⟨0, by decide⟩, Finset.mem_univ _, by simp [w6Branch]⟩))))
  have h1 : w6Branch b1 ⟨0, by decide⟩ ∈ W6BranchConfig 2 b0 ∪ W6BranchConfig 2 b1 :=
    Finset.mem_union.mpr (Or.inr (Finset.mem_insert.mpr (Or.inr
      (Finset.mem_image.mpr ⟨⟨0, by decide⟩, Finset.mem_univ _, by simp [w6Branch]⟩))))
  exact h.2.2.2 b0 b1 ⟨0, by decide⟩ ⟨0, by decide⟩ (by decide) h0 h1

/-! ## 4. W7 preprogrammed-tower finite schema -/

/-- A preprogrammed construction tower: every finite stage has a designated
embedding into the next stage and a fresh element outside its image. -/
structure PreprogrammedTower where
  Stage : ℕ → Type
  fintypeStage : ∀ n, Fintype (Stage n)
  model : ∀ n, Stage n ↪ Stage (n + 1)
  fresh : ∀ n, ∃ y : Stage (n + 1), ∀ x : Stage n, model n x ≠ y

attribute [instance] PreprogrammedTower.fintypeStage

namespace PreprogrammedTower

variable (T : PreprogrammedTower)

def stageCard (n : ℕ) : ℕ := @Fintype.card (T.Stage n) (T.fintypeStage n)

theorem stageCard_strict (n : ℕ) : T.stageCard n < T.stageCard (n + 1) := by
  letI h₀ : Fintype (T.Stage n) := T.fintypeStage n
  letI h₁ : Fintype (T.Stage (n + 1)) := T.fintypeStage (n + 1)
  change @Fintype.card (T.Stage n) h₀ < @Fintype.card (T.Stage (n + 1)) h₁
  obtain ⟨y, hy⟩ := T.fresh n
  have hnot : y ∉ Set.range (T.model n) := by
    rintro ⟨x, hx⟩
    exact hy x hx
  exact Fintype.card_lt_of_injective_of_notMem (T.model n) (T.model n).injective hnot

theorem stageCard_lower_bound (n : ℕ) : n + T.stageCard 0 ≤ T.stageCard n := by
  induction n with
  | zero => simp
  | succ n ih =>
      have hs := T.stageCard_strict n
      omega

/-- Finite-prefix consequence: a preprogrammed tower of `n` steps inside a
finite host of capacity `C` needs `n + stageCard 0 ≤ C`, hence `n < C`.
Equivalently its stage types are pairwise distinct in cardinality. -/
theorem stageCard_le_host (n C : ℕ) (hC : T.stageCard n ≤ C) :
    n + T.stageCard 0 ≤ C := by
  have h := T.stageCard_lower_bound n
  omega

end PreprogrammedTower

/-- Explicit finite W7 witness: stage `n` is `Fin (n + 1)`; the model is
`Fin.castSuccEmb`, the fresh element `Fin.last`.  This single finite schema
computes every stage cardinality as `n + 1`. -/
def finTower : PreprogrammedTower where
  Stage := fun n => Fin (n + 1)
  fintypeStage := fun n => inferInstance
  model := fun n => Fin.castSuccEmb
  fresh := by
    intro n
    refine ⟨Fin.last (n + 1), ?_⟩
    intro x hx
    have hx' : x.castSucc = Fin.last (n + 1) := by
      simpa [Fin.castSuccEmb_apply] using hx
    exact Fin.castSucc_ne_last x hx'

theorem finTower_stageCard (n : ℕ) : finTower.stageCard n = n + 1 := by
  unfold PreprogrammedTower.stageCard finTower
  exact Fintype.card_fin (n + 1)

theorem finTower_distinct_cards (m n : ℕ) (hmn : m ≠ n) :
    finTower.stageCard m ≠ finTower.stageCard n := by
  rw [finTower_stageCard, finTower_stageCard]
  omega

/-! ## 5. Deterministic exact-restoration repair record bound -/

/-- Surviving records of `r` bits. -/
abbrev Record (r : ℕ) := Fin r → Bool

theorem card_record (r : ℕ) : Fintype.card (Record r) = 2 ^ r := by
  simp [Record]

/-- Deterministic exact-restoration model: damage leaves an `r`-bit record and
the deterministic repair map must restore the stage exactly. -/
structure ExactRepairModel where
  r : ℕ
  Stage : Type
  damage : Stage → Record r
  repair : Record r → Stage
  exact : ∀ s : Stage, repair (damage s) = s

namespace ExactRepairModel

variable (M : ExactRepairModel)

/-- Damage records of distinct stage types are distinct, since deterministic
repair cannot return two different stages from one record. -/
theorem damage_injective : Function.Injective M.damage := by
  intro x y h
  have h' := congrArg M.repair h
  rw [M.exact x, M.exact y] at h'
  exact h'

/-- **T1 Theorem 4 / T6 Proposition 6, finite form.**  A chain of `n + 1`
pairwise distinct stage types exactly restorable from `r`-bit records satisfies
`n + 1 ≤ 2^r`, equivalently `n ≤ 2^r - 1`. -/
theorem chain_bound {n : ℕ} {stage : Fin (n + 1) → M.Stage}
    (hstage : Function.Injective stage) : n + 1 ≤ 2 ^ M.r := by
  have hinj : Function.Injective (fun i : Fin (n + 1) => M.damage (stage i)) :=
    M.damage_injective.comp hstage
  have hcard := Fintype.card_le_of_injective
    (fun i : Fin (n + 1) => M.damage (stage i)) hinj
  rw [Fintype.card_fin, card_record] at hcard
  exact hcard

theorem chain_length_le {n : ℕ} {stage : Fin (n + 1) → M.Stage}
    (hstage : Function.Injective stage) : n ≤ 2 ^ M.r - 1 := by
  have h := M.chain_bound hstage
  have hpos : 0 < 2 ^ M.r := by positivity
  omega

end ExactRepairModel

/-- Canonical no-loss model attaining the bound: records are their own stages,
damage and repair are identities. -/
def identityModel (r : ℕ) : ExactRepairModel where
  r := r
  Stage := Record r
  damage := id
  repair := id
  exact := fun _ => rfl

/-- Sharpness: for every `r` there is an injective family of all `2^r` record
types, so the maximal chain length `n = 2^r - 1` is attained. -/
theorem identityModel_sharp (r : ℕ) :
    ∃ stage : Fin (2 ^ r) → (identityModel r).Stage, Function.Injective stage := by
  let e := (Fintype.equivFin (Record r)).symm
  have he : Function.Injective e := e.injective
  refine ⟨fun i => e (Fin.cast (card_record r).symm i), ?_⟩
  intro i j hij
  have h1 := he hij
  exact Fin.cast_injective _ h1

theorem identityModel_attains_bound (r : ℕ) :
    ∃ stage : Fin ((2 ^ r - 1) + 1) → (identityModel r).Stage,
      Function.Injective stage := by
  have hpos : 0 < 2 ^ r := by positivity
  have heq : (2 ^ r - 1) + 1 = 2 ^ r := by omega
  obtain ⟨stage, hstage⟩ := identityModel_sharp r
  refine ⟨fun i => stage (Fin.cast heq i), ?_⟩
  intro i j hij
  have h := hstage hij
  exact Fin.cast_injective _ h

end CausalFabric.GenerativityBounds

#print axioms CausalFabric.GenerativityBounds.bounded_interface_chain_bound
#print axioms CausalFabric.GenerativityBounds.interface_bound_attained
#print axioms CausalFabric.GenerativityBounds.FiniteHorizon.horizon_card_le
#print axioms CausalFabric.GenerativityBounds.horizonWitness_attains
#print axioms CausalFabric.GenerativityBounds.W6_all_heights_bounded
#print axioms CausalFabric.GenerativityBounds.W6_max_config_and_bound
#print axioms CausalFabric.GenerativityBounds.W6_conflict_witness
#print axioms CausalFabric.GenerativityBounds.PreprogrammedTower.stageCard_lower_bound
#print axioms CausalFabric.GenerativityBounds.finTower_stageCard
#print axioms CausalFabric.GenerativityBounds.ExactRepairModel.chain_bound
#print axioms CausalFabric.GenerativityBounds.ExactRepairModel.chain_length_le
#print axioms CausalFabric.GenerativityBounds.identityModel_sharp
#print axioms CausalFabric.GenerativityBounds.identityModel_attains_bound
