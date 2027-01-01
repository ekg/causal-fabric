import Mathlib

/-!
# Configuration structures, forcing, and conflict

Finite event-occurrence tokens, hereditary nonempty configuration families,
the derived forcing preorder, its quotient partial order, and two finite
witnesses:

* `ternaryFabric`: all events occur and every pair is jointly admissible, but
  the full triple is not a configuration.  Binary conflict is therefore empty,
  so pairwise compatibility does not determine global admissibility.
* `disjunctiveFabric`: a hereditary family whose global forcing order is
  discrete (in fact, in any hereditary family forcing relates distinct
  occurring events only trivially).  `disjunctiveLocalDep` is a deliberately
  supplied configuration-labelled annotation recording the local pattern
  `0` or `1` locally enabling `2`; it is **not** a derived configuration-local
  forced order and is not the lab's non-hereditary disjunctive witness.  The
  witness package proves the annotation is sound/nonvacuous while global
  forcing is discrete.

No supplied global clock, order, geometry, or dynamics is used.
-/

namespace CausalFabric

universe u

/-- A finite configuration family of event-occurrence tokens. -/
structure Fabric (E : Type u) [Fintype E] where
  /-- The admissible configurations (possible histories). -/
  configs : Set (Set E)
  /-- At least one configuration exists. -/
  nonempty : configs.Nonempty
  /-- Heredity: subcollections of admitted histories are admitted. -/
  hereditary : ∀ {C D : Set E}, C ∈ configs → D ⊆ C → D ∈ configs

variable {E : Type u} [Fintype E]

namespace Fabric

/-- An event occurs when it lies in some admissible configuration. -/
def Occurs (F : Fabric E) (e : E) : Prop :=
  ∃ C ∈ F.configs, e ∈ C

/-- Forcing preorder: every admitted history containing `f` contains `e`. -/
def Forcing (F : Fabric E) (e f : E) : Prop :=
  ∀ C ∈ F.configs, f ∈ C → e ∈ C

/-- Asymmetric forcing (strict part of the forcing preorder). -/
def StrictForcing (F : Fabric E) (e f : E) : Prop :=
  F.Forcing e f ∧ ¬ F.Forcing f e

/-- Coincidence: mutual forcing. -/
def ForcingEquiv (F : Fabric E) (e f : E) : Prop :=
  F.Forcing e f ∧ F.Forcing f e

/-- Conflict: no admissible configuration contains both events. -/
def Conflict (F : Fabric E) (e f : E) : Prop :=
  ∀ C ∈ F.configs, ¬ (e ∈ C ∧ f ∈ C)

theorem empty_mem (F : Fabric E) : (∅ : Set E) ∈ F.configs := by
  rcases F.nonempty with ⟨C, hC⟩
  exact F.hereditary hC (Set.empty_subset C)

theorem forcing_refl (F : Fabric E) (e : E) : F.Forcing e e := by
  intro C _ hC
  exact hC

theorem forcing_trans (F : Fabric E) {e f g : E}
    (hef : F.Forcing e f) (hfg : F.Forcing f g) : F.Forcing e g := by
  intro C hC hg
  exact hef C hC (hfg C hC hg)

/-- Every admitted configuration is a lower set for the forcing preorder. -/
theorem config_lower (F : Fabric E) {C : Set E} (hC : C ∈ F.configs)
    {e f : E} (hf : f ∈ C) (hef : F.Forcing e f) : e ∈ C :=
  hef C hC hf

theorem occurs_of_forcing (F : Fabric E) {e f : E}
    (hef : F.Forcing e f) (hf : F.Occurs f) : F.Occurs e := by
  rcases hf with ⟨C, hC, hfC⟩
  exact ⟨C, hC, hef C hC hfC⟩

/-- Heredity makes every occurring event's singleton an admissible history. -/
theorem singleton_mem_of_occurs (F : Fabric E) {e : E} (he : F.Occurs e) :
    ({e} : Set E) ∈ F.configs := by
  rcases he with ⟨C, hC, heC⟩
  apply F.hereditary hC
  intro x hx
  rw [Set.mem_singleton_iff] at hx
  subst hx
  exact heC

/-- Boundary lemma: in a hereditary family, forcing between occurring events
collapses to equality.  Non-trivial forcing can only concern events that never
occur (or non-hereditary families). -/
theorem forcing_eq_of_occurs (F : Fabric E) {e f : E}
    (hf : F.Occurs f) (hef : F.Forcing e f) : e = f := by
  have hsing : ({f} : Set E) ∈ F.configs := F.singleton_mem_of_occurs hf
  have he : e ∈ ({f} : Set E) := hef {f} hsing (Set.mem_singleton f)
  exact Set.mem_singleton_iff.mp he

theorem forcing_iff_of_occurs (F : Fabric E) {e f : E}
    (_he : F.Occurs e) (hf : F.Occurs f) :
    F.Forcing e f ↔ e = f := by
  constructor
  · exact F.forcing_eq_of_occurs hf
  · intro h
    subst h
    exact F.forcing_refl e

theorem conflict_symm (F : Fabric E) {e f : E} (h : F.Conflict e f) :
    F.Conflict f e := by
  intro C hC hpair
  exact h C hC ⟨hpair.2, hpair.1⟩

theorem conflict_self_iff (F : Fabric E) (e : E) :
    F.Conflict e e ↔ ¬ F.Occurs e := by
  constructor
  · intro h ho
    rcases ho with ⟨C, hC, he⟩
    exact h C hC ⟨he, he⟩
  · intro hno C hC hpair
    exact hno ⟨C, hC, hpair.1⟩

/-- Conflict is hereditary upward along forcing on the first argument. -/
theorem conflict_of_forcing_left (F : Fabric E) {e e' f : E}
    (he : F.Conflict e f) (h : F.Forcing e e') : F.Conflict e' f := by
  intro C hC hpair
  have heC : e ∈ C := h C hC hpair.1
  exact he C hC ⟨heC, hpair.2⟩

/-- Conflict is hereditary upward along forcing on the second argument. -/
theorem conflict_of_forcing_right (F : Fabric E) {e f f' : E}
    (hf : F.Conflict e f) (h : F.Forcing f f') : F.Conflict e f' := by
  intro C hC hpair
  have hfC : f ∈ C := h C hC hpair.2
  exact hf C hC ⟨hpair.1, hfC⟩

end Fabric

/-! ## Quotient of the forcing preorder -/

namespace Fabric

def forcingSetoid (F : Fabric E) : Setoid E where
  r := F.ForcingEquiv
  iseqv :=
    { refl := fun e => ⟨F.forcing_refl e, F.forcing_refl e⟩
      symm := fun h => ⟨h.2, h.1⟩
      trans := fun h₁ h₂ =>
        ⟨F.forcing_trans h₁.1 h₂.1, F.forcing_trans h₂.2 h₁.2⟩ }

/-- Classes of events under mutual forcing (coincidence). -/
abbrev EventClass (F : Fabric E) := Quotient F.forcingSetoid

/-- The induced relation on forcing classes. -/
def classLe (F : Fabric E) (x y : F.EventClass) : Prop :=
  Quotient.liftOn₂ (s₁ := F.forcingSetoid) (s₂ := F.forcingSetoid) x y
    (fun e f => F.Forcing e f)
    (by
      intro a₁ b₁ a₂ b₂ h₁ h₂
      apply propext
      constructor
      · intro h
        exact F.forcing_trans h₁.2 (F.forcing_trans h h₂.1)
      · intro h
        exact F.forcing_trans h₁.1 (F.forcing_trans h h₂.2))

instance eventClassPartialOrder (F : Fabric E) : PartialOrder F.EventClass where
  le := F.classLe
  le_refl x := Quotient.inductionOn x (fun e => F.forcing_refl e)
  le_trans x y z :=
    Quotient.inductionOn₃ x y z (fun e f g => F.forcing_trans)
  le_antisymm x y :=
    Quotient.inductionOn₂ x y (fun e f hxy hyx => Quotient.sound ⟨hxy, hyx⟩)

theorem classLe_antisymm (F : Fabric E) {x y : F.EventClass}
    (hxy : F.classLe x y) (hyx : F.classLe y x) : x = y :=
  le_antisymm hxy hyx

theorem classLe_iff_rep (F : Fabric E) (e f : E) :
    F.classLe (Quotient.mk F.forcingSetoid e)
      (Quotient.mk F.forcingSetoid f) ↔ F.Forcing e f :=
  Iff.rfl

/-- Mutual forcing of occurring events means equality of occurrence tokens. -/
theorem forcingEquiv_iff_eq_of_occurs (F : Fabric E) {e f : E}
    (_he : F.Occurs e) (hf : F.Occurs f) :
    F.ForcingEquiv e f ↔ e = f := by
  constructor
  · intro h
    exact F.forcing_eq_of_occurs hf h.1
  · intro h
    subst h
    exact ⟨F.forcing_refl e, F.forcing_refl e⟩

end Fabric

/-! ## Witness 1: ternary conflict with empty binary conflict -/

/-- All proper subsets of `Fin 3`: every pair is admissible, the full triple is
not. -/
def ternaryFabric : Fabric (Fin 3) where
  configs := {C | C ≠ Set.univ}
  nonempty := ⟨∅, by simp⟩
  hereditary := by
    intro C D hC hD hDuniv
    apply hC
    have hCsub : (Set.univ : Set (Fin 3)) ⊆ C := by
      rw [← hDuniv]
      exact hD
    exact Set.Subset.antisymm (Set.subset_univ C) hCsub

theorem ternary_no_full_config :
    (Set.univ : Set (Fin 3)) ∉ ternaryFabric.configs := by
  intro h
  exact h rfl

/-- Every individual event occurs in `ternaryFabric`. -/
theorem ternary_occurs (e : Fin 3) : ternaryFabric.Occurs e := by
  refine ⟨{e}, ?_, Set.mem_singleton e⟩
  intro h
  have h0 : (0 : Fin 3) ∈ ({e} : Set (Fin 3)) := by rw [h]; trivial
  have h1 : (1 : Fin 3) ∈ ({e} : Set (Fin 3)) := by rw [h]; trivial
  have h01 : (0 : Fin 3) = e := Set.mem_singleton_iff.mp h0
  have h11 : (1 : Fin 3) = e := Set.mem_singleton_iff.mp h1
  exact absurd (h01.trans h11.symm) (by decide)

/-- Binary conflict is empty in `ternaryFabric`: every pair of events is
jointly admissible. -/
theorem ternary_no_binary_conflict :
    ∀ e f : Fin 3, ¬ ternaryFabric.Conflict e f := by
  intro e f hconf
  have hex : ∃ k : Fin 3, k ≠ e ∧ k ≠ f := by
    fin_cases e <;> fin_cases f <;> decide
  rcases hex with ⟨k, hke, hkf⟩
  let C : Set (Fin 3) := Set.univ \ {k}
  have hC : C ∈ ternaryFabric.configs := by
    intro hCuniv
    have hk : k ∈ C := by rw [hCuniv]; trivial
    exact hk.2 (Set.mem_singleton k)
  have heC : e ∈ C := ⟨trivial, fun he => hke (Set.mem_singleton_iff.mp he).symm⟩
  have hfC : f ∈ C := ⟨trivial, fun hf => hkf (Set.mem_singleton_iff.mp hf).symm⟩
  exact hconf C hC ⟨heC, hfC⟩

/-- The ternary witness bundles the pair/admissibility facts. -/
theorem ternary_witness :
    (Set.univ : Set (Fin 3)) ∉ ternaryFabric.configs ∧
      (∀ e f : Fin 3, ¬ ternaryFabric.Conflict e f) ∧
      (∀ e : Fin 3, ternaryFabric.Occurs e) :=
  ⟨ternary_no_full_config, ternary_no_binary_conflict, ternary_occurs⟩

/-! ## Witness 2: disjunctive causation with discrete global forcing -/

/-- Configurations are the subsets of `{0,2}` or of `{1,2}`.  In particular all
singletons and empty are admitted, `{0,2}` and `{1,2}` are admitted, but
`{0,1}` and the full triple are not. -/
def disjunctiveFabric : Fabric (Fin 3) where
  configs := {C |
    C ⊆ ({0, 2} : Set (Fin 3)) ∨ C ⊆ ({1, 2} : Set (Fin 3))}
  nonempty := by
    refine ⟨∅, ?_⟩
    exact Or.inl (Set.empty_subset _)
  hereditary := by
    intro C D hC hD
    rcases hC with hC | hC
    · exact Or.inl (Set.Subset.trans hD hC)
    · exact Or.inr (Set.Subset.trans hD hC)

/-- Every event occurs in the disjunctive witness. -/
theorem disjunctive_occurs (e : Fin 3) : disjunctiveFabric.Occurs e := by
  refine ⟨{e}, ?_, Set.mem_singleton e⟩
  fin_cases e
  · exact Or.inl (by intro x hx; rw [Set.mem_singleton_iff] at hx; subst hx; simp)
  · exact Or.inr (by intro x hx; rw [Set.mem_singleton_iff] at hx; subst hx; simp)
  · exact Or.inl (by intro x hx; rw [Set.mem_singleton_iff] at hx; subst hx; simp)

/-- The global forcing order of `disjunctiveFabric` is discrete. -/
theorem disjunctive_forcing_iff (e f : Fin 3) :
    disjunctiveFabric.Forcing e f ↔ e = f :=
  disjunctiveFabric.forcing_iff_of_occurs (disjunctive_occurs e)
    (disjunctive_occurs f)

/-- No strict forcing holds globally in the disjunctive witness. -/
theorem disjunctive_no_strict_forcing (e f : Fin 3) :
    ¬ disjunctiveFabric.StrictForcing e f := by
  intro h
  have heq : e = f := (disjunctive_forcing_iff e f).mp h.1
  subst heq
  exact h.2 (disjunctiveFabric.forcing_refl e)

/-- A **supplied** configuration-labelled local dependency annotation.  This is
not a derived configuration-local forced order: heredity makes global forcing
discrete on occurring events, while this annotation is posited separately.
It differs from the lab's non-hereditary `witness_disjunctive_causation`; see
`CORRESPONDENCE.md` for the operational-correspondence gap. -/
def disjunctiveLocalDep (C : Set (Fin 3)) (e f : Fin 3) : Prop :=
  (C = ({0, 2} : Set (Fin 3)) ∧ e = 0 ∧ f = 2) ∨
    (C = ({1, 2} : Set (Fin 3)) ∧ e = 1 ∧ f = 2)

/-- The local annotation is sound for the fabric: each claimed dependency lies
inside an admitted configuration and relates its two events. -/
theorem disjunctiveLocalDep_sound {C : Set (Fin 3)} {e f : Fin 3}
    (h : disjunctiveLocalDep C e f) :
    C ∈ disjunctiveFabric.configs ∧ e ∈ C ∧ f ∈ C := by
  rcases h with ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩
  · refine ⟨Or.inl ?_, by simp, by simp⟩
    intro x hx
    simp at hx
    rcases hx with rfl | rfl <;> simp
  · refine ⟨Or.inr ?_, by simp, by simp⟩
    intro x hx
    simp at hx
    rcases hx with rfl | rfl <;> simp

/-- Supplied disjunctive annotation pattern: in `{0,2}` the annotation pairs
`0` with `2` (and not `1`), while in `{1,2}` it pairs `1` with `2` (and not
`0`).  This states facts about the supplied predicate, not derived local
forcing. -/
theorem disjunctive_local_pattern :
    disjunctiveLocalDep ({0, 2} : Set (Fin 3)) 0 2 ∧
      disjunctiveLocalDep ({1, 2} : Set (Fin 3)) 1 2 ∧
      ¬ disjunctiveLocalDep ({0, 2} : Set (Fin 3)) 1 2 ∧
      ¬ disjunctiveLocalDep ({1, 2} : Set (Fin 3)) 0 2 := by
  refine ⟨Or.inl ⟨rfl, rfl, rfl⟩, Or.inr ⟨rfl, rfl, rfl⟩, ?_, ?_⟩
  · rintro (⟨_, he, _⟩ | ⟨hC, _, _⟩)
    · exact (by decide : (1 : Fin 3) ≠ 0) he
    · have h : (0 : Fin 3) ∈ ({0, 2} : Set (Fin 3)) := by simp
      rw [hC] at h
      simp at h
  · rintro (⟨hC, _, _⟩ | ⟨_, he, _⟩)
    · have h : (1 : Fin 3) ∈ ({1, 2} : Set (Fin 3)) := by simp
      rw [hC] at h
      simp at h
    · exact (by decide : (0 : Fin 3) ≠ 1) he

/-- Witness package: global forcing is discrete, neither `0` nor `1` globally
forces `2`, and the supplied disjunctive annotation is sound/nonvacuous on the
two admitted histories. -/
theorem disjunctive_witness :
    (∀ e f : Fin 3, disjunctiveFabric.Forcing e f ↔ e = f) ∧
      ¬ disjunctiveFabric.Forcing 0 2 ∧
      ¬ disjunctiveFabric.Forcing 1 2 ∧
      disjunctiveLocalDep ({0, 2} : Set (Fin 3)) 0 2 ∧
      disjunctiveLocalDep ({1, 2} : Set (Fin 3)) 1 2 := by
  refine ⟨disjunctive_forcing_iff, ?_, ?_, ?_, ?_⟩
  · intro h
    exact absurd ((disjunctive_forcing_iff 0 2).mp h) (by decide)
  · intro h
    exact absurd ((disjunctive_forcing_iff 1 2).mp h) (by decide)
  · exact Or.inl ⟨rfl, rfl, rfl⟩
  · exact Or.inr ⟨rfl, rfl, rfl⟩

end CausalFabric

#print axioms CausalFabric.Fabric.forcing_refl
#print axioms CausalFabric.Fabric.forcing_trans
#print axioms CausalFabric.Fabric.forcing_eq_of_occurs
#print axioms CausalFabric.Fabric.eventClassPartialOrder
#print axioms CausalFabric.Fabric.classLe_antisymm
#print axioms CausalFabric.ternary_witness
#print axioms CausalFabric.ternary_no_full_config
#print axioms CausalFabric.ternary_no_binary_conflict
#print axioms CausalFabric.disjunctive_witness
#print axioms CausalFabric.disjunctive_no_strict_forcing
