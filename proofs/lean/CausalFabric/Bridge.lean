import CausalFabric.Resources
import CausalFabric.Config
import CausalFabric.ConflictStructures
import CausalFabric.Observers
import CausalFabric.Compatibility
import CausalFabric.SustainedGeometry

/-!
# Local-system carrier bridges and the heredity boundary

Orientation (`DIRECTION.md`, Wave-6 W6-I): which causal prerequisites and
operational distinctions survive passage between representations of the same
finite Boolean computation? Parents/rules/rank are supplied; ancestry, downset
forcing, and global constraint sections are related here, without a clock or
geometric lift. These correspondences, and the failure of arbitrary-subset
heredity, are the conceptual results; declaration counts are only audit data.

`Config.lean` defines `CausalFabric.Fabric`, whose arbitrary-subset heredity is
incompatible with the family of all causal downsets if any parent edge exists.
We preserve that definition and prove the obstruction. `downsetConfStruct`
uses the existing rooted carrier and faithfully recovers ancestry from forcing;
`toConfigFabric` is its hereditary envelope and explicitly loses that order.
The other bridges preserve ancestry, local Boolean constraints, and parents.
No lab JSON extraction or general sustained-organization claim is made.
-/

namespace CausalFabric.LocalSystem

variable (S : LocalSystem)

/-! ## Ancestry gives an observer partial order -/

theorem ancestor_eq_or_rank_lt {u v : S.V} (h : S.Ancestor u v) :
    u = v ∨ S.rank u < S.rank v := by
  induction h with
  | refl => exact Or.inl rfl
  | @tail v w _ hstep ih =>
      right
      have hs := S.parents_rank w v hstep
      rcases ih with rfl | hlt
      · exact hs
      · exact hlt.trans hs

theorem ancestor_rank_le {u v : S.V} (h : S.Ancestor u v) :
    S.rank u ≤ S.rank v := by
  rcases S.ancestor_eq_or_rank_lt h with rfl | hlt
  · exact le_rfl
  · exact hlt.le

theorem ancestor_antisymm {u v : S.V}
    (huv : S.Ancestor u v) (hvu : S.Ancestor v u) : u = v := by
  rcases S.ancestor_eq_or_rank_lt huv with heq | hlt
  · exact heq
  · have hle := S.ancestor_rank_le hvu
    omega

/-- Same event carrier, with reflexive-transitive parent ancestry as order. -/
def toObserverFabric : Observers.Fabric where
  Event := S.V
  finite := S.fintype
  decEq := S.decEq
  le := S.Ancestor
  le_refl := fun _ => Relation.ReflTransGen.refl
  le_trans := fun _ _ _ h₁ h₂ => Relation.ReflTransGen.trans h₁ h₂
  le_antisymm := fun _ _ h₁ h₂ => S.ancestor_antisymm h₁ h₂

theorem observer_le_eq_ancestor : S.toObserverFabric.le = S.Ancestor := rfl

@[simp] theorem observer_le_iff_ancestor (u v : S.V) :
    S.toObserverFabric.le u v ↔ S.Ancestor u v := Iff.rfl

/-! ## Faithful parent-closed configurations -/

/-- All ancestors, not just source ancestors. -/
noncomputable def ancestorSet (v : S.V) : Finset S.V := by
  classical
  exact Finset.univ.filter (fun u => S.Ancestor u v)

@[simp] theorem mem_ancestorSet {u v : S.V} :
    u ∈ S.ancestorSet v ↔ S.Ancestor u v := by
  classical
  simp [ancestorSet]

theorem downSet_ancestorSet (v : S.V) : S.downSet (S.ancestorSet v) := by
  intro w hw u hu
  exact S.mem_ancestorSet.mpr
    (Relation.ReflTransGen.trans (S.ancestor_of_mem_parents hu)
      (S.mem_ancestorSet.mp hw))

theorem downSet_empty : S.downSet ∅ := by
  intro v hv
  exact (Finset.notMem_empty v hv).elim

theorem downSet_univ : S.downSet Finset.univ := by
  intro v hv u hu
  exact Finset.mem_univ u

/-- Parent closure is exactly downward closure for the derived observer order. -/
theorem downSet_iff_observer_lower (A : Finset S.V) :
    S.downSet A ↔ ∀ v ∈ A, ∀ u, S.toObserverFabric.le u v → u ∈ A := by
  constructor
  · intro hA v hv u huv
    exact S.ancestor_mem_of_downSet hA huv hv
  · intro hA v hv u hu
    exact hA v hv u (S.ancestor_of_mem_parents hu)

/-- The rooted finite family of all parent-closed configurations. Heredity
under arbitrary subsets is deliberately not part of this carrier. -/
noncomputable def downsetConfStruct : ConflictStructures.ConfStruct S.V := by
  classical
  exact {
    configs := Finset.univ.filter S.downSet
    rooted := by simp [S.downSet_empty] }

@[simp] theorem mem_downsetConfStruct (A : Finset S.V) :
    A ∈ S.downsetConfStruct.configs ↔ S.downSet A := by
  classical
  simp [downsetConfStruct]

theorem downsetConfStruct_nonempty : S.downsetConfStruct.configs.Nonempty :=
  ⟨∅, S.downsetConfStruct.rooted⟩

/-- Causal prerequisites are exactly the forcing relation of all downsets. -/
theorem downset_forcing_iff_ancestor (u v : S.V) :
    S.downsetConfStruct.Forcing u v ↔ S.Ancestor u v := by
  constructor
  · intro h
    apply S.mem_ancestorSet.mp
    exact h (S.ancestorSet v)
      ((S.mem_downsetConfStruct _).mpr (S.downSet_ancestorSet v))
      (S.mem_ancestorSet.mpr Relation.ReflTransGen.refl)
  · intro h A hA hv
    exact S.ancestor_mem_of_downSet ((S.mem_downsetConfStruct A).mp hA) h hv

/-- Exact heredity boundary: the downset family is hereditary precisely when
there are no parent edges (every event is a source). -/
theorem downset_hereditary_iff_all_sources :
    S.downsetConfStruct.Hereditary ↔ ∀ v, S.IsSource v := by
  constructor
  · intro h v
    have hs : S.downSet {v} := (S.mem_downsetConfStruct _).mp
      (h ((S.mem_downsetConfStruct _).mpr S.downSet_univ) (Finset.subset_univ _))
    apply Finset.eq_empty_iff_forall_notMem.mpr
    intro u hu
    have heq : u = v := Finset.mem_singleton.mp (hs v (by simp) u hu)
    have hr := S.parents_rank v u hu
    rw [heq] at hr
    exact (lt_irrefl _ hr)
  · intro h C D hC hDC
    apply (S.mem_downsetConfStruct D).mpr
    intro v hv u hu
    rw [h v] at hu
    exact (Finset.notMem_empty u hu).elim

/-! ## Bridge to the hereditary Config carrier, with explicit loss -/

/-- Hereditary envelope of the closed histories: arbitrary subcollections of
downsets. It is a `Config.lean` fabric, but it cannot preserve causal forcing. -/
def toConfigFabric : CausalFabric.Fabric S.V where
  configs := {C | ∃ A : Finset S.V, S.downSet A ∧ C ⊆ (A : Set S.V)}
  nonempty := ⟨∅, ∅, S.downSet_empty, Set.empty_subset _⟩
  hereditary := by
    rintro C D ⟨A, hA, hCA⟩ hDC
    exact ⟨A, hA, hDC.trans hCA⟩

/-- Because the full event set is a downset, its hereditary envelope admits
every event subset. This conversion forgets causal prerequisites. -/
theorem mem_toConfigFabric (C : Set S.V) : C ∈ S.toConfigFabric.configs :=
  ⟨Finset.univ, S.downSet_univ, by intro v hv; exact Finset.mem_univ v⟩

theorem toConfigFabric_forcing_iff_eq (u v : S.V) :
    S.toConfigFabric.Forcing u v ↔ u = v :=
  S.toConfigFabric.forcing_iff_of_occurs
    ⟨{u}, S.mem_toConfigFabric _, Set.mem_singleton u⟩
    ⟨{v}, S.mem_toConfigFabric _, Set.mem_singleton v⟩

/-- There is no faithful Config fabric of precisely the downsets when an
edge exists. Arbitrary-subset heredity would admit the child's singleton. -/
theorem no_downset_configFabric_of_parent {u v : S.V} (hp : u ∈ S.parents v) :
    ¬ ∃ F : CausalFabric.Fabric S.V,
      ∀ A : Finset S.V, (A : Set S.V) ∈ F.configs ↔ S.downSet A := by
  rintro ⟨F, hF⟩
  have hfull : ((Finset.univ : Finset S.V) : Set S.V) ∈ F.configs :=
    (hF _).mpr S.downSet_univ
  have hsingle : (({v} : Finset S.V) : Set S.V) ∈ F.configs :=
    F.hereditary hfull (by intro w hw; exact Finset.mem_univ w)
  have heq : u = v := Finset.mem_singleton.mp ((hF _).mp hsingle v (by simp) u hp)
  have hr := S.parents_rank v u hp
  rw [heq] at hr
  exact lt_irrefl _ hr

/-- In the edgeless specialization, the downsets themselves do form a Config
fabric. This is the exact case where arbitrary-subset heredity is sound. -/
noncomputable def closedConfigFabric (hs : ∀ v, S.IsSource v) :
    CausalFabric.Fabric S.V := by
  classical
  exact {
    configs := {C | ∃ A : Finset S.V, S.downSet A ∧ (A : Set S.V) = C}
    nonempty := ⟨∅, ∅, S.downSet_empty, by simp⟩
    hereditary := by
      intro C D hC hDC
      refine ⟨D.toFinset, ?_, Set.coe_toFinset D⟩
      intro v hv u hu
      rw [hs v] at hu
      exact (Finset.notMem_empty u hu).elim }

@[simp] theorem mem_closedConfigFabric (hs : ∀ v, S.IsSource v) (A : Finset S.V) :
    (A : Set S.V) ∈ (S.closedConfigFabric hs).configs ↔ S.downSet A := by
  constructor
  · rintro ⟨B, hB, heq⟩
    have hBA : B = A := Finset.coe_injective heq
    simpa [hBA] using hB
  · intro hA
    exact ⟨A, hA, rfl⟩

/-- A faithful hereditary Config carrier of all downsets exists iff every
event is a source. The general conversion cannot be strengthened. -/
theorem exists_downset_configFabric_iff_all_sources :
    (∃ F : CausalFabric.Fabric S.V,
      ∀ A : Finset S.V, (A : Set S.V) ∈ F.configs ↔ S.downSet A) ↔
    ∀ v, S.IsSource v := by
  constructor
  · intro h v
    apply Finset.eq_empty_iff_forall_notMem.mpr
    intro u hu
    exact S.no_downset_configFabric_of_parent hu h
  · intro hs
    exact ⟨S.closedConfigFabric hs, S.mem_closedConfigFabric hs⟩

/-! ## Local constraints share the Boolean valuation carrier -/

/-- All non-source rules hold; source values are unrestricted. -/
def RuleCompatible (val : S.V → Bool) : Prop :=
  ∀ v, ¬ S.IsSource v → val v = S.rule v (fun u _ => val u)

/-- One relation per event, on the event together with its parents. -/
def toConstraintFamily : Compatibility.ConstraintFamily S.V Bool S.V where
  scope := fun v => insert v (S.parents v)
  Rel := fun v => {val | ¬ S.IsSource v → val v = S.rule v (fun u _ => val u)}
  local_scope := by
    intro v x y hag
    have hv : x v = y v := hag v (Finset.mem_insert_self _ _)
    have hp : (fun u (_ : u ∈ S.parents v) => x u) =
        (fun u (_ : u ∈ S.parents v) => y u) := by
      funext u hu
      exact hag u (Finset.mem_insert_of_mem hu)
    change (¬ S.IsSource v → x v = S.rule v (fun u _ => x u)) ↔
      (¬ S.IsSource v → y v = S.rule v (fun u _ => y u))
    rw [hv, hp]

theorem constraint_scope (v : S.V) :
    S.toConstraintFamily.scope v = insert v (S.parents v) := rfl

theorem global_iff_ruleCompatible (val : S.V → Bool) :
    S.toConstraintFamily.Global val ↔ S.RuleCompatible val := Iff.rfl

theorem compatible_iff_global_and_sources (x val : S.V → Bool) :
    S.Compatible x val ↔ S.toConstraintFamily.Global val ∧
      (∀ v, S.IsSource v → val v = x v) := by
  exact and_comm

theorem global_of_compatible {x val : S.V → Bool} (h : S.Compatible x val) :
    S.toConstraintFamily.Global val := h.2

/-- A section is compatible with some source assignment, namely itself. -/
theorem global_iff_exists_compatible (val : S.V → Bool) :
    S.toConstraintFamily.Global val ↔ ∃ x, S.Compatible x val := by
  constructor
  · intro h
    exact ⟨val, (fun _ _ => rfl), h⟩
  · rintro ⟨x, h⟩
    exact S.global_of_compatible h

/-! ## Forget rules/rank but preserve immediate causal interfaces -/

def toCausalPresentation : SustainedGeometry.CausalPresentation where
  V := S.V
  fintype := S.fintype
  decEq := S.decEq
  parents := S.parents

@[simp] theorem causalPresentation_parents (v : S.V) :
    S.toCausalPresentation.parents v = S.parents v := rfl

theorem mem_backCone_ancestor (t : ℕ) {u v : S.V}
    (h : u ∈ S.toCausalPresentation.backCone t v) : S.Ancestor u v := by
  induction t generalizing v with
  | zero =>
      have heq := (S.toCausalPresentation.mem_backCone_zero v u).mp h
      subst u
      exact Relation.ReflTransGen.refl
  | succ t ih =>
      rcases (S.toCausalPresentation.mem_backCone_succ t v u).mp h with heq | ⟨p, hp, hu⟩
      · subst u
        exact Relation.ReflTransGen.refl
      · exact Relation.ReflTransGen.tail (ih hu) hp

end CausalFabric.LocalSystem

namespace CausalFabric.ResourceWitnesses

/-- The same four-scenario witness has genuine causal edges, faithful closed
histories, and global constraint sections on the identical event carrier. -/
theorem twoCopy_bridge_witness :
    twoCopy.toObserverFabric.le (0 : Fin 4) (2 : Fin 4) ∧
    ¬ twoCopy.toObserverFabric.le (2 : Fin 4) (0 : Fin 4) ∧
    ({0, 2} : Finset twoCopy.V) ∈ twoCopy.downsetConfStruct.configs ∧
    ¬ twoCopy.downsetConfStruct.Hereditary ∧
    (∀ q : Fin 4, twoCopy.toConstraintFamily.Global (twoCopyVal q)) ∧
    twoCopy.toCausalPresentation.parents (2 : Fin 4) = ({0} : Finset (Fin 4)) := by
  refine ⟨twoCopy.ancestor_of_mem_parents (by decide), ?_, ?_, ?_,
    (fun q => twoCopy.global_of_compatible (twoCopy_compatible q)), rfl⟩
  · intro h
    have hr := twoCopy.ancestor_rank_le h
    norm_num [twoCopy] at hr
  · rw [LocalSystem.mem_downsetConfStruct]
    unfold LocalSystem.downSet
    decide
  · intro h
    have hs := (twoCopy.downset_hereditary_iff_all_sources).mp h 2
    have hn : ¬ twoCopy.IsSource 2 := by
      unfold LocalSystem.IsSource
      decide
    exact hn hs

theorem twoCopy_no_downset_configFabric :
    ¬ ∃ F : CausalFabric.Fabric twoCopy.V,
      ∀ A : Finset twoCopy.V, (A : Set twoCopy.V) ∈ F.configs ↔ twoCopy.downSet A :=
  twoCopy.no_downset_configFabric_of_parent (u := 0) (v := 2) (by decide)

end CausalFabric.ResourceWitnesses
