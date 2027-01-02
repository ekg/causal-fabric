import Mathlib

/-!
# Dynamic obstruction theory: branching, deadlock, and non-gluing

Wave-4 formal core for the Computation-as-Spacetime program, priority 3
(dynamic obstruction theory).  A *history* is a finite set of events that has
occurred; a *fabric* is a predicate `adm` on histories.  No global clock,
linear extension, metric, or lattice is assumed: `Step` is the extension of a
history by one enabled event, and all notions below are intrinsic to the
admissible-history family.

We separate three finite obstructions that are often conflated:

* `Branch h` -- at least two distinct one-event continuations of `h`;
* `Deadlock h` -- no one-event continuation of `h` (a continuation dead end);
* `NonGluing h₁ h₂` -- `h₁` and `h₂` are admissible and each has a
  continuation, but no admissible history contains both (local-to-global
  failure of gluing).

The file proves the general separation `branch_not_deadlock`,
`deadlock_not_branch`, `nongluing_not_deadlock`, a finite
maximal-extension theorem for finite event sets, and exact finite witnesses in
one four-event family (`F4`) showing that the three obstructions are pairwise
distinct and none of them is merely the others.
-/

namespace CausalFabric.DynamicObstruction

universe u

variable {E : Type*} [DecidableEq E]

/-- A fabric on event type `E`: a family `adm` of admissible finite histories. -/
structure Fabric (E : Type*) [DecidableEq E] where
  adm : Set (Finset E)

namespace Fabric

variable {E : Type*} [DecidableEq E]

/-- One-step continuation: `h'` is admissible and is obtained from `h` by
adjoining a single event not already in `h`. -/
def Step (F : Fabric E) (h h' : Finset E) : Prop :=
  h' ∈ F.adm ∧ ∃ e, e ∉ h ∧ h' = insert e h

/-- Branching: two distinct one-step continuations exist. -/
def Branch (F : Fabric E) (h : Finset E) : Prop :=
  ∃ h₁ h₂, F.Step h h₁ ∧ F.Step h h₂ ∧ h₁ ≠ h₂

/-- Deadlock: `h` is admissible and has no one-step continuation. -/
def Deadlock (F : Fabric E) (h : Finset E) : Prop :=
  h ∈ F.adm ∧ ∀ h', ¬ F.Step h h'

/-- Gluing: a common admissible upper history of `h₁` and `h₂`. -/
def Glues (F : Fabric E) (h₁ h₂ : Finset E) : Prop :=
  ∃ u, u ∈ F.adm ∧ h₁ ⊆ u ∧ h₂ ⊆ u

/-- Non-gluing: two admissible histories, each individually continuable, with
no common admissible upper history. -/
def NonGluing (F : Fabric E) (h₁ h₂ : Finset E) : Prop :=
  h₁ ∈ F.adm ∧ h₂ ∈ F.adm ∧
    (∃ h₁', F.Step h₁ h₁') ∧ (∃ h₂', F.Step h₂ h₂') ∧ ¬ F.Glues h₁ h₂

/-- Recovery after damage: some admissible history contains every surviving
event `h \ D` and avoids every damaged event `D`. -/
def Recovers (F : Fabric E) (h D : Finset E) : Prop :=
  ∃ r, r ∈ F.adm ∧ h \ D ⊆ r ∧ Disjoint r D

/-- Repair obstruction: `h` is admissible, every damaged event lies in `h`,
and no admissible history retains all survivors while avoiding the damage. -/
def RepairObstruction (F : Fabric E) (h D : Finset E) : Prop :=
  h ∈ F.adm ∧ D ⊆ h ∧ ¬ F.Recovers h D

/-- Decidability of the one-step relation for finite event types. -/
instance decidableStep (F : Fabric E) [Fintype E] [∀ s, Decidable (s ∈ F.adm)]
    (h h' : Finset E) : Decidable (F.Step h h') := by
  unfold Step
  infer_instance

/-- Decidability of branching. -/
instance decidableBranch (F : Fabric E) [Fintype E] [∀ s, Decidable (s ∈ F.adm)]
    (h : Finset E) : Decidable (F.Branch h) := by
  unfold Branch
  infer_instance

/-- Decidability of deadlock. -/
instance decidableDeadlock (F : Fabric E) [Fintype E] [∀ s, Decidable (s ∈ F.adm)]
    (h : Finset E) : Decidable (F.Deadlock h) := by
  unfold Deadlock
  infer_instance

/-- Decidability of gluing. -/
instance decidableGlues (F : Fabric E) [Fintype E] [∀ s, Decidable (s ∈ F.adm)]
    (h₁ h₂ : Finset E) : Decidable (F.Glues h₁ h₂) := by
  unfold Glues
  infer_instance

/-- Decidability of recovery. -/
instance decidableRecovers (F : Fabric E) [Fintype E] [∀ s, Decidable (s ∈ F.adm)]
    (h D : Finset E) : Decidable (F.Recovers h D) := by
  unfold Recovers
  infer_instance

/-- Decidability of repair obstruction. -/
instance decidableRepairObstruction (F : Fabric E) [Fintype E]
    [∀ s, Decidable (s ∈ F.adm)] (h D : Finset E) :
    Decidable (F.RepairObstruction h D) := by
  unfold RepairObstruction
  infer_instance

/-- Decidability of non-gluing. -/
instance decidableNonGluing (F : Fabric E) [Fintype E] [∀ s, Decidable (s ∈ F.adm)]
    (h₁ h₂ : Finset E) : Decidable (F.NonGluing h₁ h₂) := by
  unfold NonGluing
  infer_instance

/-- A maximal admissible history (no strictly larger admissible history). -/
def MaximalHist (F : Fabric E) (h : Finset E) : Prop :=
  h ∈ F.adm ∧ ∀ h' ∈ F.adm, h ⊆ h' → h' = h

/-- Branching and deadlock are mutually exclusive. -/
theorem branch_not_deadlock (F : Fabric E) {h : Finset E} (hb : F.Branch h) :
    ¬ F.Deadlock h := by
  rcases hb with ⟨h₁, _, hs₁, _, _⟩
  exact fun hd => hd.2 h₁ hs₁

/-- A deadlocked history never branches. -/
theorem deadlock_not_branch (F : Fabric E) {h : Finset E} (hd : F.Deadlock h) :
    ¬ F.Branch h := by
  rintro ⟨h₁, _, hs₁, _, _⟩
  exact hd.2 h₁ hs₁

/-- Both sides of a non-gluing pair are individually continuable, hence are
not deadlocked.  Non-gluing is therefore a relation between live histories,
not a dead end on either side. -/
theorem nongluing_not_deadlock (F : Fabric E) {h₁ h₂ : Finset E}
    (h : F.NonGluing h₁ h₂) : ¬ F.Deadlock h₁ ∧ ¬ F.Deadlock h₂ := by
  rcases h with ⟨_, _, ⟨h₁', hs₁⟩, ⟨h₂', hs₂⟩, _⟩
  exact ⟨fun hd => hd.2 h₁' hs₁, fun hd => hd.2 h₂' hs₂⟩

/-- A repair obstruction is by definition unrecoverable. -/
theorem repair_obstruction_no_recovery (F : Fabric E) {h D : Finset E}
    (ho : F.RepairObstruction h D) : ¬ F.Recovers h D := ho.2.2

/-- Any repair obstruction requires a nonempty damage set: with no damage,
`h` itself is an admissible recovery (it retains all survivors and avoids the
empty set). -/
theorem repair_obstruction_damage_nonempty (F : Fabric E) {h D : Finset E}
    (ho : F.RepairObstruction h D) : D.Nonempty := by
  rcases ho with ⟨hh, _, hno⟩
  by_contra hne
  rw [Finset.not_nonempty_iff_eq_empty] at hne
  subst hne
  exact hno ⟨h, hh, by simp, by simp⟩

/-- Finite maximal-extension theorem: in a finite-event fabric, every
admissible history is contained in a maximal admissible history.  The set of
admissible extensions is finite, so a subset-maximal element exists; the
proof uses only finiteness of the event type, not heredity or decidable
admissibility. -/
theorem exists_maximal_extension (F : Fabric E) [Fintype E] {h : Finset E}
    (hh : h ∈ F.adm) :
    ∃ m, h ⊆ m ∧ F.MaximalHist m := by
  classical
  let S : Finset (Finset E) :=
    Finset.univ.filter (fun m => m ∈ F.adm ∧ h ⊆ m)
  have hS : h ∈ S := by
    simp only [S, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨hh, subset_rfl⟩
  obtain ⟨m, hle, hmax⟩ := S.exists_le_maximal hS
  refine ⟨m, hle, ?_, ?_⟩
  · exact (Finset.mem_filter.mp hmax.1).2.1
  · intro h' hh' hmh'
    have hh'S : h' ∈ S := by
      simp only [S, Finset.mem_filter, Finset.mem_univ, true_and]
      exact ⟨hh', hle.trans hmh'⟩
    exact Finset.Subset.antisymm (hmax.2 hh'S hmh') hmh'

end Fabric

/-! ## Exact finite witnesses on four events -/

/-- Admissible histories on events `0,1,2,3`: a root `∅`, three one-event
branches `{0}`, `{1}`, `{3}`; `{0}` and `{1}` extend through event `2`; event
`3` then extends both `{0,2}` and `{1,2}`, but the two `2`-histories never
glue because `{0,1,2}` and its extensions are inadmissible. -/
def H4 : Finset (Finset (Fin 4)) :=
  {∅, {0}, {1}, {3}, {0, 2}, {1, 2}, {0, 2, 3}, {1, 2, 3}}

/-- The four-event witness fabric. -/
def F4 : Fabric (Fin 4) := ⟨{s | s ∈ H4}⟩

/-- Decidability of admissibility in the finite witness fabric. -/
instance : DecidablePred (fun s : Finset (Fin 4) => s ∈ F4.adm) := fun s => by
  change Decidable (s ∈ H4)
  infer_instance

/-- Branching witness: the empty history branches to `{0}` and `{1}` (also to
`{3}`) and is not deadlocked. -/
theorem branch_witness : F4.Branch ∅ ∧ ¬ F4.Deadlock ∅ := by decide

/-- Deadlock witness: `{3}` is admissible, has no one-event continuation, and
does not branch. -/
theorem deadlock_witness : F4.Deadlock ({3} : Finset (Fin 4)) ∧
    ¬ F4.Branch ({3} : Finset (Fin 4)) := by decide

/-- Non-gluing witness: `{0,2}` and `{1,2}` are admissible, each continues to
an admissible three-event history, neither is deadlocked or branching, and no
admissible history contains both. -/
theorem nongluing_witness :
    F4.NonGluing ({0, 2} : Finset (Fin 4)) ({1, 2} : Finset (Fin 4)) ∧
    ¬ F4.Deadlock ({0, 2} : Finset (Fin 4)) ∧
    ¬ F4.Deadlock ({1, 2} : Finset (Fin 4)) ∧
    ¬ F4.Branch ({0, 2} : Finset (Fin 4)) ∧
    ¬ F4.Branch ({1, 2} : Finset (Fin 4)) ∧
    (∀ u ∈ F4.adm, ¬ (({0, 2} : Finset (Fin 4)) ⊆ u ∧
      ({1, 2} : Finset (Fin 4)) ⊆ u)) := by decide

/-- Repair obstruction witness: the admissible history `{0,2,3}` loses event
`2`.  The survivors `{0,3}` cannot be embedded in any admissible history that
avoids `2`, since the only admissible history containing `{0,3}` is
`{0,2,3}` itself. -/
theorem repair_obstruction_witness :
    F4.RepairObstruction ({0, 2, 3} : Finset (Fin 4)) ({2} : Finset (Fin 4)) ∧
    ¬ F4.Recovers ({0, 2, 3} : Finset (Fin 4)) ({2} : Finset (Fin 4)) ∧
    (∀ r ∈ F4.adm, ({0, 3} : Finset (Fin 4)) ⊆ r →
      ¬ Disjoint r ({2} : Finset (Fin 4))) := by
  have ho : F4.RepairObstruction ({0, 2, 3} : Finset (Fin 4))
      ({2} : Finset (Fin 4)) := by decide
  refine ⟨ho, F4.repair_obstruction_no_recovery ho, ?_⟩
  intro r hr hsub hdisj
  exact ho.2.2 ⟨r, hr, hsub, hdisj⟩

/-- Bundled separation theorem: the same finite fabric exhibits a genuine
branch point, a deadlock, and a non-gluing pair, with the three phenomena
pairwise distinguished. -/
theorem three_obstruction_separation :
    (∃ h, F4.Branch h ∧ ¬ F4.Deadlock h) ∧
    (∃ h, F4.Deadlock h ∧ ¬ F4.Branch h) ∧
    (∃ h₁ h₂, F4.NonGluing h₁ h₂ ∧ ¬ F4.Deadlock h₁ ∧ ¬ F4.Deadlock h₂) := by
  refine ⟨⟨∅, branch_witness⟩, ⟨{3}, deadlock_witness⟩,
    ⟨{0, 2}, {1, 2}, nongluing_witness.1,
      nongluing_witness.2.1, nongluing_witness.2.2.1⟩⟩

end CausalFabric.DynamicObstruction

#print axioms CausalFabric.DynamicObstruction.Fabric.branch_not_deadlock
#print axioms CausalFabric.DynamicObstruction.Fabric.deadlock_not_branch
#print axioms CausalFabric.DynamicObstruction.Fabric.nongluing_not_deadlock
#print axioms CausalFabric.DynamicObstruction.Fabric.repair_obstruction_no_recovery
#print axioms CausalFabric.DynamicObstruction.Fabric.repair_obstruction_damage_nonempty
#print axioms CausalFabric.DynamicObstruction.Fabric.exists_maximal_extension
#print axioms CausalFabric.DynamicObstruction.branch_witness
#print axioms CausalFabric.DynamicObstruction.deadlock_witness
#print axioms CausalFabric.DynamicObstruction.nongluing_witness
#print axioms CausalFabric.DynamicObstruction.repair_obstruction_witness
#print axioms CausalFabric.DynamicObstruction.three_obstruction_separation
