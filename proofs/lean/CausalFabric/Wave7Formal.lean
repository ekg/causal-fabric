import CausalFabric.ConflictStructures

/-!
# Wave-6 finite core: anchored fibres and cofinality boundaries

Orientation (`DIRECTION.md`, W7-I): which distinctions survive a change of
history presentation, and what can finite positive observations establish about
continued accumulation? We specialize to finite rooted set configurations with
an explicit restriction condition, and to families of subsets of the naturals.
Neither configuration labels nor sequence indices are physical clocks.

The W6-E core proves restriction bijective along admissible one-event paths,
from configuration injectivity and anchored unique event lifting. Restriction
closure is explicit; we do not silently infer it from rootedness. The W6-B core
proves that a finite directed covering family contains the top, and constructs
opposite infinite completions of every finite positive datum. Neither theorem
asserts organized generativity, minimum-base uniqueness, or geometric forcing.
-/

namespace CausalFabric.Wave7Formal

open ConflictStructures

namespace Anchored

variable {X Y : Type*} [Fintype X] [DecidableEq X] [Fintype Y] [DecidableEq Y]

/-- Set-only anchored fibration with the restriction property made explicit.
For labelled poset configurations, this property must instead be derived for
actual down-closed prefixes. It does not follow from a rooted set family. -/
structure Fibration (P : ConfStruct X) (B : ConfStruct Y) where
  map : X → Y
  injective_on : ∀ C ∈ P.configs, Set.InjOn map (C : Set X)
  image_mem : ∀ C ∈ P.configs, C.image map ∈ B.configs
  coverage : ∀ D ∈ B.configs, ∃ C ∈ P.configs, C.image map = D
  restriction_mem : ∀ C ∈ P.configs, ∀ D ∈ B.configs,
    D ⊆ C.image map → C.filter (fun x => map x ∈ D) ∈ P.configs
  lift_unique : ∀ C ∈ P.configs, C.Nonempty → ∀ b, b ∉ C.image map →
    insert b (C.image map) ∈ B.configs →
    ∃! e, e ∉ C ∧ map e = b ∧ insert e C ∈ P.configs

namespace Fibration

variable {P : ConfStruct X} {B : ConfStruct Y} (p : Fibration P B)

/-- Configurations over a specified base history. -/
abbrev Fiber (D : Finset Y) := {C : Finset X // C ∈ P.configs ∧ C.image p.map = D}

/-- The actual event-set restriction, not an arbitrary cardinality bijection. -/
def restrict (C : Finset X) (D : Finset Y) : Finset X :=
  C.filter (fun x => p.map x ∈ D)

theorem image_restrict {C : Finset X} {D : Finset Y} (h : D ⊆ C.image p.map) :
    (p.restrict C D).image p.map = D := by
  ext y
  constructor
  · intro hy
    obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hy
    exact (Finset.mem_filter.mp hx).2
  · intro hy
    obtain ⟨x, hx, hxy⟩ := Finset.mem_image.mp (h hy)
    exact Finset.mem_image.mpr ⟨x, Finset.mem_filter.mpr ⟨hx, hxy ▸ hy⟩, hxy⟩

def restriction {D E : Finset Y} (hD : D ∈ B.configs) (hDE : D ⊆ E) :
    p.Fiber E → p.Fiber D := fun C =>
  ⟨p.restrict C.val D,
    p.restriction_mem C.val C.property.1 D hD (by simpa only [C.property.2] using hDE),
    p.image_restrict (by simpa only [C.property.2] using hDE)⟩

theorem restrict_insert {C : Finset X} {D : Finset Y} {e : X}
    (hC : C.image p.map = D) (he : p.map e ∉ D) :
    p.restrict (insert e C) D = C := by
  ext x
  simp only [restrict, Finset.mem_filter, Finset.mem_insert]
  constructor
  · rintro ⟨rfl | hx, hmap⟩
    · exact (he hmap).elim
    · exact hx
  · intro hx
    exact ⟨Or.inr hx, hC ▸ Finset.mem_image.mpr ⟨x, hx, rfl⟩⟩

/-- Each history over a one-event extension decomposes into its restriction
and the unique event over the new base event. Configuration injectivity matters. -/
theorem decompose {C : Finset X} (hC : C ∈ P.configs) {D : Finset Y} {b : Y}
    (hb : b ∉ D) (himage : C.image p.map = insert b D) :
    ∃ e, e ∉ p.restrict C D ∧ p.map e = b ∧ C = insert e (p.restrict C D) := by
  obtain ⟨e, he, hpe⟩ := Finset.mem_image.mp
    (himage.symm ▸ Finset.mem_insert_self b D)
  refine ⟨e, ?_, hpe, ?_⟩
  · simp [restrict, hpe, hb]
  · ext x
    constructor
    · intro hx
      have hm : p.map x ∈ insert b D := himage ▸ Finset.mem_image.mpr ⟨x, hx, rfl⟩
      rcases Finset.mem_insert.mp hm with hm | hm
      · exact Finset.mem_insert.mpr (Or.inl (p.injective_on C hC hx he (hm.trans hpe.symm)))
      · exact Finset.mem_insert.mpr (Or.inr (Finset.mem_filter.mpr ⟨hx, hm⟩))
    · intro hx
      rcases Finset.mem_insert.mp hx with rfl | hx
      · exact he
      · exact (Finset.mem_filter.mp hx).1

/-- W6-E one-step fibre theorem; the empty anchor is excluded. -/
theorem restriction_bijective_step {D : Finset Y} (hD : D ∈ B.configs)
    (hne : D.Nonempty) {b : Y} (hb : b ∉ D) (hE : insert b D ∈ B.configs) :
    Function.Bijective (p.restriction hD (Finset.subset_insert b D)) := by
  have anchor : ∀ C : p.Fiber D, C.val.Nonempty := by
    intro C
    exact Finset.image_nonempty.mp (C.property.2.symm ▸ hne)
  constructor
  · intro U V huv
    have hr : p.restrict U.val D = p.restrict V.val D := congrArg Subtype.val huv
    let C : p.Fiber D := p.restriction hD (Finset.subset_insert b D) U
    obtain ⟨e, he, hemap, hU⟩ := p.decompose U.property.1 hb U.property.2
    obtain ⟨f, hf, hfmap, hV⟩ := p.decompose V.property.1 hb V.property.2
    obtain ⟨g, _, hg⟩ := p.lift_unique C.val C.property.1 (anchor C) b
      (C.property.2.symm ▸ hb) (C.property.2.symm ▸ hE)
    have heg : e = g := hg e ⟨he, hemap, hU ▸ U.property.1⟩
    have hfg : f = g := hg f ⟨by change f ∉ p.restrict U.val D; rw [hr]; exact hf,
      hfmap, by change insert f (p.restrict U.val D) ∈ P.configs; rw [hr, ← hV]; exact V.property.1⟩
    apply Subtype.ext
    calc U.val = insert e (p.restrict U.val D) := hU
      _ = insert f (p.restrict V.val D) := by rw [heg, hfg, hr]
      _ = V.val := hV.symm
  · intro C
    obtain ⟨e, he, _⟩ := p.lift_unique C.val C.property.1 (anchor C) b
      (C.property.2.symm ▸ hb) (C.property.2.symm ▸ hE)
    refine ⟨⟨insert e C.val, he.2.2, ?_⟩, ?_⟩
    · rw [Finset.image_insert, he.2.1, C.property.2]
    · apply Subtype.ext
      exact p.restrict_insert C.property.2 (he.2.1.symm ▸ hb)

/-- One new event, with both endpoint configurations admissible. -/
def Step (B : ConfStruct Y) (D E : Finset Y) : Prop :=
  D ∈ B.configs ∧ ∃ b, b ∉ D ∧ E = insert b D ∧ E ∈ B.configs

abbrev Path (B : ConfStruct Y) := Relation.ReflTransGen (Step B)

theorem path_subset {D E : Finset Y} (h : Path B D E) : D ⊆ E := by
  induction h with
  | refl => exact Finset.Subset.refl _
  | tail _ hs ih =>
    obtain ⟨_, b, _, rfl, _⟩ := hs
    exact ih.trans (Finset.subset_insert b _)

theorem restrict_restrict {C : Finset X} {D E : Finset Y} (hDE : D ⊆ E) :
    p.restrict (p.restrict C E) D = p.restrict C D := by
  ext x
  simp only [restrict, Finset.mem_filter]
  constructor
  · exact fun h => ⟨h.1.1, h.2⟩
  · exact fun h => ⟨⟨h.1, hDE h.2⟩, h.2⟩

/-- Restriction is bijective along any finite admissible extension path.
No assertion that arbitrary inclusions admit such a path is installed. -/
theorem restriction_bijective_path {D E : Finset Y} (hD : D ∈ B.configs)
    (hne : D.Nonempty) (h : Path B D E) :
    Function.Bijective (p.restriction hD (path_subset h)) := by
  induction h with
  | refl =>
    have hid : p.restriction hD (path_subset (B := B) (Relation.ReflTransGen.refl)) = id := by
      funext C
      apply Subtype.ext
      ext x
      simp only [restriction, restrict, Finset.mem_filter, id_eq]
      exact ⟨fun h => h.1, fun hx => ⟨hx, C.property.2 ▸ Finset.mem_image.mpr ⟨x, hx, rfl⟩⟩⟩
    rw [hid]
    exact Function.bijective_id
  | @tail E F hpath hs ih =>
    obtain ⟨hE, b, hb, rfl, hF⟩ := hs
    have hDE := path_subset hpath
    have stepbij := p.restriction_bijective_step hE (hne.mono hDE) hb hF
    have heq : p.restriction hD (path_subset (Relation.ReflTransGen.tail hpath
        ⟨hE, b, hb, rfl, hF⟩)) =
        (p.restriction hD hDE) ∘ (p.restriction hE (Finset.subset_insert b E)) := by
      funext C
      apply Subtype.ext
      exact (p.restrict_restrict hDE).symm
    rw [heq]
    exact ih.comp stepbij

theorem fiber_card_eq_of_path {D E : Finset Y} (hD : D ∈ B.configs)
    (hne : D.Nonempty) (h : Path B D E) :
    Fintype.card (p.Fiber E) = Fintype.card (p.Fiber D) := by
  exact Fintype.card_congr (Equiv.ofBijective _ (p.restriction_bijective_path hD hne h))

end Fibration

open Fibration

/-! W6-E W1: two alternative causes share one consequence. -/

def chainBase : ConfStruct (Fin 2) where
  configs := {∅, {0}, {0, 1}}
  rooted := by decide

def forkCover : ConfStruct (Fin 3) where
  configs := {∅, {0}, {1}, {0, 2}, {1, 2}}
  rooted := by decide

def foldMap : Fin 3 → Fin 2 := ![0, 0, 1]

def forkFibration : Fibration forkCover chainBase where
  map := foldMap
  injective_on := by decide
  image_mem := by decide
  coverage := by decide
  restriction_mem := by decide
  lift_unique := by unfold ExistsUnique; decide

theorem fork_fiber_counts :
    Fintype.card (forkFibration.Fiber ∅) = 1 ∧
    Fintype.card (forkFibration.Fiber {0}) = 2 ∧
    Fintype.card (forkFibration.Fiber {0, 1}) = 2 := by decide

theorem fork_event_fibers_differ :
    (Finset.univ.filter (fun x => foldMap x = 0)).card = 2 ∧
    (Finset.univ.filter (fun x => foldMap x = 1)).card = 1 := by decide

theorem fork_restriction_bijective : Function.Bijective
    (forkFibration.restriction (D := {0}) (E := {0, 1}) (by decide) (by decide)) :=
  forkFibration.restriction_bijective_path (by decide) (by decide)
    (Relation.ReflTransGen.single ⟨by decide, 1, by decide, by decide, by decide⟩)

/-- Nonempty anchoring cannot be dropped even in this three-event example. -/
theorem empty_restriction_not_injective : ¬ Function.Injective
    (forkFibration.restriction (D := ∅) (E := {0}) (by decide) (by decide)) := by
  intro h
  let C : forkFibration.Fiber {0} := ⟨{0}, by decide⟩
  let D : forkFibration.Fiber {0} := ⟨{1}, by decide⟩
  have heq : C = D := h (by apply Subtype.ext; decide)
  have hne : C.val ≠ D.val := by decide
  exact hne (congrArg Subtype.val heq)

/-- A merely rooted family may hide an extra full history with no admissible
prefix over `{0}`. This is outside the prefix-closed PES specialization. -/
def missingPrefixCover : ConfStruct (Fin 4) where
  configs := {∅, {0}, {0, 2}, {1, 3}}
  rooted := by decide

def missingPrefixMap : Fin 4 → Fin 2 := ![0, 0, 1, 1]

/-- Configuration morphism, coverage, and anchored event lifting alone do not
give fibre invariance for arbitrary rooted set families. The missing restriction
is exhibited explicitly, so the extra hypothesis is a substantive boundary. -/
theorem rooted_lifting_not_enough :
    (∀ C ∈ missingPrefixCover.configs, Set.InjOn missingPrefixMap (C : Set (Fin 4))) ∧
    (∀ C ∈ missingPrefixCover.configs, C.image missingPrefixMap ∈ chainBase.configs) ∧
    (∀ D ∈ chainBase.configs,
      ∃ C ∈ missingPrefixCover.configs, C.image missingPrefixMap = D) ∧
    (∀ C ∈ missingPrefixCover.configs, C.Nonempty → ∀ b,
      b ∉ C.image missingPrefixMap → insert b (C.image missingPrefixMap) ∈ chainBase.configs →
      ∃! e, e ∉ C ∧ missingPrefixMap e = b ∧ insert e C ∈ missingPrefixCover.configs) ∧
    (missingPrefixCover.configs.filter (fun C => C.image missingPrefixMap = {0})).card = 1 ∧
    (missingPrefixCover.configs.filter (fun C => C.image missingPrefixMap = {0, 1})).card = 2 ∧
    (({1, 3} : Finset (Fin 4)).filter (fun x => missingPrefixMap x ∈ ({0} : Finset (Fin 2))))
      ∉ missingPrefixCover.configs := by
  refine ⟨by decide, by decide, by decide, ?_, by decide, by decide, by decide⟩
  unfold ExistsUnique
  decide

end Anchored

namespace Cofinality

/-- A finite directed family has a member containing all its members. -/
theorem finite_directed_has_top {H : Type*} [Preorder H]
    (S : Finset H) (hne : S.Nonempty)
    (hdir : ∀ A ∈ S, ∀ B ∈ S, ∃ C ∈ S, A ≤ C ∧ B ≤ C) :
    ∃ C ∈ S, ∀ A ∈ S, A ≤ C := by
  classical
  have bound : ∀ T : Finset H, T ⊆ S → ∃ C ∈ S, ∀ A ∈ T, A ≤ C := by
    intro T
    induction T using Finset.induction_on with
    | empty =>
      intro _
      obtain ⟨C, hC⟩ := hne
      exact ⟨C, hC, by simp⟩
    | @insert A T ha ih =>
      intro hT
      obtain ⟨C, hC, hbound⟩ := ih ((Finset.subset_insert A T).trans hT)
      obtain ⟨U, hU, hAU, hCU⟩ := hdir A (hT (Finset.mem_insert_self A T)) C hC
      refine ⟨U, hU, ?_⟩
      intro V hV
      rcases Finset.mem_insert.mp hV with rfl | hV
      · exact hAU
      · exact (hbound V hV).trans hCU
  exact bound S (Finset.Subset.refl S)

/-- Arbitrary event carriers and possibly infinite histories: no finite
directed family of proper histories covers the carrier. This is the finite
witness obstruction in W6-B's countable `CofScheme` formulation. -/
theorem no_finite_proper_cofinal_family {E : Type*} (S : Finset (Set E))
    (hne : S.Nonempty)
    (hdir : ∀ A ∈ S, ∀ B ∈ S, ∃ C ∈ S, A ⊆ C ∧ B ⊆ C)
    (hcover : ∀ e : E, ∃ C ∈ S, e ∈ C)
    (hproper : ∀ C ∈ S, C ≠ Set.univ) : False := by
  obtain ⟨U, hU, htop⟩ := finite_directed_has_top S hne hdir
  apply hproper U hU
  apply Set.eq_univ_of_forall
  intro e
  obtain ⟨C, hC, he⟩ := hcover e
  exact htop C hC he

variable {E : Type*} [Fintype E]

/-- The proper cofinal witness in W6-B cannot be a finite directed family. -/
theorem no_finite_proper_cover (S : Finset (Finset E)) (hne : S.Nonempty)
    (hdir : ∀ A ∈ S, ∀ B ∈ S, ∃ C ∈ S, A ⊆ C ∧ B ⊆ C)
    (hcover : ∀ e : E, ∃ C ∈ S, e ∈ C)
    (hproper : ∀ C ∈ S, C ≠ Finset.univ) : False := by
  obtain ⟨U, hU, htop⟩ := finite_directed_has_top S hne hdir
  apply hproper U hU
  apply Finset.eq_univ_of_forall
  intro e
  obtain ⟨C, hC, he⟩ := hcover e
  exact htop C hC he

/-- Accumulation is a strict sequence of admitted histories covering the entire
event carrier. This is global cofinality, not branch-relative generativity. -/
def CofAcc (T : Set (Set ℕ)) : Prop :=
  ∃ h : ℕ → Set ℕ, (∀ n, h n ∈ T) ∧
    (∀ n, h n ⊆ h (n + 1) ∧ ∃ e, e ∈ h (n + 1) ∧ e ∉ h n) ∧
    (∀ e, ∃ n, e ∈ h n)

/-- All histories are allowed; finite initial segments give a cofinal chain. -/
theorem full_cofAcc : CofAcc Set.univ := by
  refine ⟨fun n => {e | e < n}, (fun _ => Set.mem_univ _), ?_, ?_⟩
  · intro n
    exact ⟨fun e he => Nat.lt_succ_of_lt he, n, Nat.lt_succ_self n, Nat.lt_irrefl n⟩
  · intro e
    exact ⟨e + 1, Nat.lt_succ_self e⟩

/-- Finite positive datum: finitely many finite admitted histories. No negative
observations, local-rule code, or presentation axioms are included. -/
abbrev Datum := Finset (Finset ℕ)

def Realizes (T : Set (Set ℕ)) (data : Datum) : Prop :=
  ∀ C ∈ data, (C : Set ℕ) ∈ T

def Rooted (T : Set (Set ℕ)) : Prop := ∅ ∈ T

/-- An infinite-ground-set completion that admits any history in a finite core
and the whole carrier, but nothing between the core and the whole carrier. -/
def jumpCompletion (K : Finset ℕ) : Set (Set ℕ) :=
  {C | C ⊆ (K : Set ℕ) ∨ C = Set.univ}

theorem jump_not_cofAcc (K : Finset ℕ) : ¬ CofAcc (jumpCompletion K) := by
  rintro ⟨h, hadm, hstep, hcover⟩
  obtain ⟨e, he⟩ := Infinite.exists_notMem_finset K
  obtain ⟨n, hn⟩ := hcover e
  have htop : h n = Set.univ := by
    rcases hadm n with hcore | htop
    · exact (he (hcore hn)).elim
    · exact htop
  obtain ⟨x, _, hx⟩ := (hstep n).2
  exact hx (htop.symm ▸ Set.mem_univ x)

theorem jump_realizes (data : Datum) :
    Realizes (jumpCompletion (data.biUnion id)) data := by
  intro C hC
  left
  intro e he
  exact Finset.mem_biUnion.mpr ⟨C, hC, he⟩

/-- W6-B finite-positive-data obstruction, on the same infinite carrier ℕ.
Both opposite completions are rooted and even contain the full carrier.
Topological closedness is not part of this formalized statement. -/
theorem no_finite_positive_certificate (data : Datum) :
    ∃ Tplus Tminus : Set (Set ℕ),
      Rooted Tplus ∧ Rooted Tminus ∧
      Realizes Tplus data ∧ Realizes Tminus data ∧
      Set.univ ∈ Tplus ∧ Set.univ ∈ Tminus ∧
      CofAcc Tplus ∧ ¬ CofAcc Tminus := by
  refine ⟨Set.univ, jumpCompletion (data.biUnion id),
    Set.mem_univ _, Or.inl (Set.empty_subset _), (fun _ _ => Set.mem_univ _),
    jump_realizes data, Set.mem_univ _, Or.inr rfl, full_cofAcc,
    jump_not_cofAcc _⟩

/-- Nonempty observed histories are allowed; the datum need not be rooted. -/
theorem positive_datum_witness :
    Realizes (jumpCompletion {0, 1, 2}) {{0, 1}, {2}} ∧
    Rooted (jumpCompletion {0, 1, 2}) ∧
    ¬ CofAcc (jumpCompletion {0, 1, 2}) := by
  refine ⟨?_, Or.inl (Set.empty_subset _), jump_not_cofAcc _⟩
  intro C hC
  rcases Finset.mem_insert.mp hC with rfl | hC
  · left; exact_mod_cast (show ({0, 1} : Finset ℕ) ⊆ {0, 1, 2} by decide)
  · have heq := Finset.mem_singleton.mp hC
    subst C
    left; exact_mod_cast (show ({2} : Finset ℕ) ⊆ {0, 1, 2} by decide)

end Cofinality

end CausalFabric.Wave7Formal
