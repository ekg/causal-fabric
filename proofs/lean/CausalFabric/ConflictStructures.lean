import Mathlib

/-!
# Conflict structures: rooted vs hereditary families, local forcing, ρ, β, S2

Wave-4 formal core for the Computation-as-Spacetime program, closing the
Wave-3 `ConflictStructures` gap identified in `SYNTHESIS_WAVE3.md` and the
Wave-4 brief.  The carrier is a finite family of finite configurations of
event-occurrence tokens (`Finset E`), so every finite fact below is decidable
and kernel-checked; no global clock, order, geometry, or dynamics is assumed.
A `ConfStruct` satisfying `Hereditary` is exactly the rooted-hereditary family
used as `Config.Fabric`; keeping `Hereditary` a separate predicate lets the
non-hereditary Winskel/Rensink witness and its derived local order be stated.

Contents:

1. `Rooted` and `Hereditary` predicates and their exact relation: rootedness
   and heredity are independent; heredity plus nonemptiness gives rootedness;
   heredity gives singleton membership for occurring events and collapses the
   derived forcing order to equality on occurring events.
2. The non-hereditary Winskel stable-disjunctive family
   `C = {∅,{0},{1},{0,1},{0,2},{1,2}}`: global forcing is discrete, while the
   *derived* configuration-local forced order (`LocalForcing`) has `0 < 2` in
   `{0,2}` and `1 < 2` in `{1,2}`.  No global partial order whose downsets
   contain all configurations restricts to both local orders.
3. Ternary conflict `P(Fin 3) \ {univ}`: all pairs are jointly admissible and
   binary conflict is empty, yet the triple is inadmissible; `S2` fails; the
   family has no model as a prime event structure (a partial order plus a
   binary conflict relation generating the configurations by conflict-free
   downsets).
4. Conflict order `ρ` (maximum cardinality of an inclusion-minimal non-face)
   and prime multiplicity `β(e)` (number of least configurations in a
   configuration containing `e`).  Finite proxies: `ρ(ternary) = 3`,
   `ρ(disjunctive) = 1` even though `S2` fails there (so heredity is required
   for minimal non-faces to detect `S2` failure); `β(2) = 2`, `β(0) = β(1) = 1`.
5. Rensink's family (the same rooted non-hereditary set system as the stable
   disjunctive witness) fails `S2` closure: it is coherent at the pairwise
   level (`Cn2` of the full triple holds) but the triple is not a
   configuration.  All witnesses are nonvacuous: every event occurs, and the
   required pairs/triples are explicitly checked.

No `sorry`, `admit`, `native_decide`, `unsafe` or custom axioms are used.
-/

namespace CausalFabric.ConflictStructures

universe u

/-! ## Rooted vs hereditary configuration families -/

/-- A rooted finite configuration structure: a finite family of finite
configurations containing the empty configuration.  No heredity is assumed
(vGP Def. 1.1/1.15: rooted means `∅ ∈ C`). -/
structure ConfStruct (E : Type u) [Fintype E] [DecidableEq E] where
  /-- The admissible configurations (possible histories). -/
  configs : Finset (Finset E)
  /-- Rootedness: the empty history is admissible. -/
  rooted : (∅ : Finset E) ∈ configs

variable {E : Type u} [Fintype E] [DecidableEq E]

/-- Rootedness of an arbitrary finite family of finite configurations. -/
abbrev IsRootedFamily (F : Finset (Finset E)) : Prop :=
  (∅ : Finset E) ∈ F

/-- Heredity (downward closure under arbitrary subcollections) of a finite
family of finite configurations. -/
abbrev IsHereditaryFamily (F : Finset (Finset E)) : Prop :=
  ∀ ⦃C D : Finset E⦄, C ∈ F → D ⊆ C → D ∈ F

namespace ConfStruct

/-- Heredity of a rooted configuration structure. -/
abbrev Hereditary (S : ConfStruct E) : Prop :=
  IsHereditaryFamily S.configs

/-- An event occurs when it lies in some admissible configuration. -/
abbrev Occurs (S : ConfStruct E) (e : E) : Prop :=
  ∃ C ∈ S.configs, e ∈ C

/-- Global forcing: every configuration containing `f` contains `e`. -/
abbrev Forcing (S : ConfStruct E) (e f : E) : Prop :=
  ∀ C ∈ S.configs, f ∈ C → e ∈ C

/-- Configuration-local forcing at a configuration `C` (T3 DEF-2). -/
abbrev LocalForcing (S : ConfStruct E) (C : Finset E) (e f : E) : Prop :=
  ∀ D ∈ S.configs, D ⊆ C → f ∈ D → e ∈ D

/-- Binary conflict: no admissible configuration contains both events. -/
abbrev BinaryConflict (S : ConfStruct E) (e f : E) : Prop :=
  ∀ C ∈ S.configs, ¬ (e ∈ C ∧ f ∈ C)

/-! ### The exact relation between rootedness and heredity -/

omit [Fintype E] [DecidableEq E] in
/-- A hereditary family with at least one configuration is rooted: the empty
configuration is a subconfiguration of any member.  Under the `ConfStruct`
carrier rootedness is already a field, so this records the general fact. -/
theorem rooted_of_hereditary_nonempty (F : Finset (Finset E))
    (hher : IsHereditaryFamily F) (hne : F.Nonempty) : IsRootedFamily F := by
  rcases hne with ⟨C, hC⟩
  exact hher hC (Finset.empty_subset C)

/-- Rootedness does not imply heredity. -/
theorem rooted_not_hereditary :
    ∃ F : Finset (Finset (Fin 2)),
      IsRootedFamily F ∧ ¬ IsHereditaryFamily F := by
  refine ⟨{∅, {0, 1}}, ?_, ?_⟩
  · simp [IsRootedFamily]
  · intro h
    have hmem : ({0, 1} : Finset (Fin 2)) ∈ ({∅, {0, 1}} : Finset (Finset (Fin 2))) := by
      decide
    have hsub : ({0} : Finset (Fin 2)) ⊆ ({0, 1} : Finset (Fin 2)) := by decide
    have h0 := h hmem hsub
    exact absurd h0 (by decide)

/-- Heredity does not imply rootedness (the empty family is hereditary). -/
theorem hereditary_not_rooted :
    ∃ F : Finset (Finset (Fin 2)),
      IsHereditaryFamily F ∧ ¬ IsRootedFamily F := by
  refine ⟨∅, ?_, ?_⟩
  · intro C D hC
    simp at hC
  · simp [IsRootedFamily]

/-- Heredity puts every occurring event's singleton into the family. -/
theorem singleton_mem_of_hereditary {S : ConfStruct E} (hS : S.Hereditary)
    {e : E} (he : S.Occurs e) : ({e} : Finset E) ∈ S.configs := by
  rcases he with ⟨C, hC, heC⟩
  refine hS hC ?_
  intro x hx
  rw [Finset.mem_singleton] at hx
  subst hx
  exact heC

/-- Boundary lemma: in a hereditary rooted family, forcing between occurring
events collapses to equality.  Non-trivial forcing requires non-heredity (or
non-occurring events). -/
theorem forcing_eq_of_hereditary {S : ConfStruct E} (hS : S.Hereditary)
    {e f : E} (hf : S.Occurs f) (hef : S.Forcing e f) : e = f := by
  have hsing : ({f} : Finset E) ∈ S.configs := singleton_mem_of_hereditary hS hf
  have he : e ∈ ({f} : Finset E) := hef {f} hsing (by simp)
  simpa using he

/-- Local forcing is monotone under shrinking the base configuration: fewer
subconfigurations means more forced events (T3 PROP-1(3)). -/
theorem localForcing_of_subset {S : ConfStruct E} {C D : Finset E} (hDC : D ⊆ C)
    {e f : E} (h : S.LocalForcing C e f) : S.LocalForcing D e f :=
  fun E' hE' hE'D hf => h E' hE' (hE'D.trans hDC) hf

end ConfStruct

/-! ## Finite conflict order ρ, prime multiplicity β, and S2 closure -/

namespace ConflictProxies

/-- An inclusion-minimal non-face of a configuration family. -/
abbrev MinNonFace (S : ConfStruct E) (F : Finset E) : Prop :=
  F ∉ S.configs ∧ ∀ D : Finset E, D ⊆ F → D ≠ F → D ∈ S.configs

/-- `ρ(S) = k`: the maximum cardinality of an inclusion-minimal non-face is
`k` (finite conflict-order proxy; T3 Prop. 3 assumes heredity). -/
abbrev RhoEq (S : ConfStruct E) (k : ℕ) : Prop :=
  (∃ F : Finset E, MinNonFace S F ∧ F.card = k) ∧
    ∀ F : Finset E, MinNonFace S F → F.card ≤ k

/-- A set is consistent if some configuration contains it. -/
abbrev Consistent (S : ConfStruct E) (X : Finset E) : Prop :=
  ∃ C ∈ S.configs, X ⊆ C

/-- 2-consistency `Cn₂(U)`: every subcollection of `U` of size at most 2 is
consistent. -/
abbrev Cn2 (S : ConfStruct E) (U : Finset E) : Prop :=
  ∀ X : Finset E, X ⊆ U → X.card ≤ 2 → Consistent S X

/-- `S₂` closure (vGP Def. 5.2): the union of a family of configurations whose
union is 2-consistent is itself a configuration. -/
abbrev S2Closed (S : ConfStruct E) : Prop :=
  ∀ A : Finset (Finset E), (∀ a ∈ A, a ∈ S.configs) →
    Cn2 S (A.biUnion id) → A.biUnion id ∈ S.configs

/-- `L` is the least configuration inside `x` containing `e`. -/
abbrev LeastIn (S : ConfStruct E) (x : Finset E) (e : E) (L : Finset E) : Prop :=
  L ∈ S.configs ∧ L ⊆ x ∧ e ∈ L ∧
    ∀ y ∈ S.configs, y ⊆ x → e ∈ y → L ⊆ y

/-- The set of least configurations containing `e` (complete primes
`[e]_x`), filtered out of the configurations. -/
def LeastPasts (S : ConfStruct E) (e : E) : Finset (Finset E) :=
  S.configs.filter (fun L => ∃ x ∈ S.configs, e ∈ x ∧ LeastIn S x e L)

/-- Prime multiplicity `β(e)`: number of distinct least pasts of `e`. -/
def PrimeMult (S : ConfStruct E) (e : E) : ℕ := (LeastPasts S e).card

/-- `e` has a unique global past across all configurations. -/
abbrev UniquePast (S : ConfStruct E) (e : E) : Prop := PrimeMult S e = 1

end ConflictProxies

/-! ### Exact `ρ` characterization of `S₂` closure on hereditary families -/

lemma exists_minNonFace_of_not_mem {S : ConfStruct E}
    {U : Finset E} (hU : U ∉ S.configs) :
    ∃ F : Finset E, F ⊆ U ∧ ConflictProxies.MinNonFace S F := by
  have key : ∀ n, ∀ U : Finset E, U.card = n → U ∉ S.configs →
      ∃ F : Finset E, F ⊆ U ∧ ConflictProxies.MinNonFace S F := by
    intro n
    induction n using Nat.strong_induction_on with
    | ind n ih =>
      intro U hcard hU
      by_cases hmin : ∀ D : Finset E, D ⊆ U → D ≠ U → D ∈ S.configs
      · exact ⟨U, Finset.Subset.refl U, hU, hmin⟩
      · push Not at hmin
        rcases hmin with ⟨D, hDU, hDne, hDnot⟩
        have hlt : D.card < n := by
          rw [← hcard]
          exact Finset.card_lt_card (Finset.ssubset_iff_subset_ne.mpr ⟨hDU, hDne⟩)
        rcases ih D.card hlt D rfl hDnot with ⟨F, hFD, hFmin⟩
        exact ⟨F, hFD.trans hDU, hFmin⟩
  exact key U.card U rfl hU

/-- For a rooted hereditary family on a finite event set, `S₂` closure is
exactly the statement that every inclusion-minimal non-face has size at most
2, i.e. the conflict order satisfies `ρ ≤ 2` (T3 Prop. 3). -/
theorem hereditary_s2Closed_iff_rho_le_two {S : ConfStruct E} (hS : S.Hereditary) :
    ConflictProxies.S2Closed S ↔
      ∀ F : Finset E, ConflictProxies.MinNonFace S F → F.card ≤ 2 := by
  constructor
  · intro hS2 F hF
    by_contra hgt
    have hFcard : 2 < F.card := by omega
    let A : Finset (Finset E) := F.powerset.filter (fun X => X ≠ F)
    have hA_mem : ∀ a ∈ A, a ∈ S.configs := by
      intro a ha
      simp only [A, Finset.mem_filter, Finset.mem_powerset] at ha
      exact hF.2 a ha.1 ha.2
    have hUnion : A.biUnion id = F := by
      apply Finset.Subset.antisymm
      · intro x hx
        rw [Finset.mem_biUnion] at hx
        rcases hx with ⟨a, ha, hxa⟩
        simp only [A, Finset.mem_filter, Finset.mem_powerset] at ha
        exact ha.1 hxa
      · intro x hx
        have hxsing : ({x} : Finset E) ∈ A := by
          simp only [A, Finset.mem_filter, Finset.mem_powerset]
          constructor
          · intro y hy
            rw [Finset.mem_singleton] at hy
            subst hy
            exact hx
          · intro hEq
            have hsub : ({x} : Finset E) ⊆ F := by
              intro y hy
              rw [Finset.mem_singleton] at hy
              subst hy
              exact hx
            have hcardle : ({x} : Finset E).card ≤ 1 := by simp
            rw [hEq] at hcardle
            omega
        rw [Finset.mem_biUnion]
        exact ⟨{x}, hxsing, by simp⟩
    have hcn : ConflictProxies.Cn2 S (A.biUnion id) := by
      rw [hUnion]
      intro X hXF hXcard
      have hXne : X ≠ F := by
        intro hEq
        subst hEq
        omega
      exact ⟨X, hF.2 X hXF hXne, Finset.Subset.refl X⟩
    have hmem := hS2 A hA_mem hcn
    rw [hUnion] at hmem
    exact hF.1 hmem
  · intro hρ A hA hcn
    by_contra hU
    rcases exists_minNonFace_of_not_mem (S := S) hU with ⟨F, hFsub, hFmin⟩
    have hFcard : F.card ≤ 2 := hρ F hFmin
    rcases hcn F hFsub hFcard with ⟨C, hC, hFC⟩
    exact hFmin.1 (hS hC hFC)

/-! ## Ternary conflict: pairwise compatible, no binary conflict, no prime model -/

/-- All proper subsets of `Fin 3`. -/
def ternaryConfigs : Finset (Finset (Fin 3)) :=
  Finset.univ.filter (fun C => C ≠ Finset.univ)

def ternaryConf : ConfStruct (Fin 3) where
  configs := ternaryConfigs
  rooted := by decide

@[simp] theorem ternary_mem_configs (C : Finset (Fin 3)) :
    C ∈ ternaryConf.configs ↔ C ≠ Finset.univ := by
  simp [ternaryConf, ternaryConfigs]

theorem ternary_full_not_mem : (Finset.univ : Finset (Fin 3)) ∉ ternaryConf.configs := by
  decide

theorem ternary_hereditary : ternaryConf.Hereditary := by
  intro C D hC hD
  rw [ternary_mem_configs] at hC ⊢
  intro hDuniv
  apply hC
  have hsub : (Finset.univ : Finset (Fin 3)) ⊆ C := by
    rw [← hDuniv]
    exact hD
  exact Finset.Subset.antisymm (Finset.subset_univ C) hsub

theorem ternary_all_occur : ∀ e : Fin 3, ternaryConf.Occurs e := by
  intro e
  refine ⟨{e}, ?_, by simp⟩
  rw [ternary_mem_configs]
  fin_cases e <;> decide

/-- Every pair of events is jointly admissible: binary conflict is empty. -/
theorem ternary_pair_joint : ∀ e f : Fin 3,
    ∃ C ∈ ternaryConf.configs, e ∈ C ∧ f ∈ C := by
  decide

theorem ternary_no_binary_conflict :
    ∀ e f : Fin 3, ¬ ternaryConf.BinaryConflict e f := by
  intro e f hconf
  rcases ternary_pair_joint e f with ⟨C, hC, he, hf⟩
  exact hconf C hC ⟨he, hf⟩

/-- `S₂` fails: the three pair-configurations form a 2-consistent family whose
union (the full triple) is not admissible. -/
theorem ternary_s2_failure : ¬ ConflictProxies.S2Closed ternaryConf := by
  intro h
  let A : Finset (Finset (Fin 3)) := {{0, 1}, {0, 2}, {1, 2}}
  have hA : ∀ a ∈ A, a ∈ ternaryConf.configs := by decide
  have hunion : A.biUnion id = Finset.univ := by decide
  have hcn : ConflictProxies.Cn2 ternaryConf (A.biUnion id) := by
    rw [hunion]
    intro X hX hXcard
    refine ⟨X, ?_, Finset.Subset.refl X⟩
    rw [ternary_mem_configs]
    intro hXuniv
    rw [hXuniv] at hXcard
    exact absurd hXcard (by decide)
  have hmem := h A hA hcn
  rw [hunion] at hmem
  exact ternary_full_not_mem hmem

theorem ternary_rho_three :
    ConflictProxies.RhoEq ternaryConf 3 := by
  constructor
  · refine ⟨Finset.univ, ?_, by decide⟩
    refine ⟨ternary_full_not_mem, ?_⟩
    intro D hD hne
    rw [ternary_mem_configs]
    exact hne
  · intro F _
    simpa using Finset.card_le_card (Finset.subset_univ F)

/-- A prime event structure (Winskel 1987): a partial order together with a
binary conflict relation, whose configurations are exactly the conflict-free
down-sets.  This is the "poset + binary conflict" model class. -/
structure PrimeEventModel (S : ConfStruct E) where
  le : E → E → Prop
  cf : E → E → Prop
  le_refl : ∀ x, le x x
  le_antisymm : ∀ x y, le x y → le y x → x = y
  le_trans : ∀ x y z, le x y → le y z → le x z
  cf_irrefl : ∀ x, ¬ cf x x
  cf_symm : ∀ x y, cf x y → cf y x
  cf_hered : ∀ x y z, cf x y → le y z → cf x z
  mem_iff : ∀ C : Finset E, C ∈ S.configs ↔
    (∀ y ∈ C, ∀ x, le x y → x ∈ C) ∧ (∀ x ∈ C, ∀ y ∈ C, ¬ cf x y)

/-- No partial order plus binary conflict relation generates the ternary
conflict family. -/
theorem ternary_no_prime_model : ¬ Nonempty (PrimeEventModel ternaryConf) := by
  rintro ⟨M⟩
  have hpairmem : ∀ x y : Fin 3, x ≠ y →
      ({x, y} : Finset (Fin 3)) ∈ ternaryConf.configs := by
    intro x y hxy
    fin_cases x <;> fin_cases y <;> simp_all [ternaryConf, ternaryConfigs] <;> decide
  have hdown : ∀ x y : Fin 3, M.le x y → x = y := by
    intro x y hxy
    have hsingle : ({y} : Finset (Fin 3)) ∈ ternaryConf.configs := by
      rw [ternary_mem_configs]
      fin_cases y <;> decide
    have h := (M.mem_iff {y}).mp hsingle
    have hxmem : x ∈ ({y} : Finset (Fin 3)) := h.1 y (by simp) x hxy
    simpa using hxmem
  have hcfree : ∀ x ∈ (Finset.univ : Finset (Fin 3)),
      ∀ y ∈ Finset.univ, ¬ M.cf x y := by
    intro x _ y _
    by_cases hxy : x = y
    · subst hxy
      exact M.cf_irrefl x
    · have hpair := hpairmem x y hxy
      exact ((M.mem_iff {x, y}).mp hpair).2 x (by simp) y (by simp)
  have huniv : (Finset.univ : Finset (Fin 3)) ∈ ternaryConf.configs := by
    rw [M.mem_iff]
    refine ⟨?_, ?_⟩
    · intro y hy x hxy
      rw [hdown x y hxy]
      exact hy
    · intro x hx y hy
      exact hcfree x hx y hy
  exact ternary_full_not_mem huniv

/-! ## The non-hereditary stable-disjunctive / Rensink family -/

/-- Configurations of the stable disjunctive witness (Winskel 1987 Ex. 1.2.2):
`{∅,{0},{1},{0,1},{0,2},{1,2}}`.  It is rooted but **not** hereditary because
`{2} ⊆ {0,2}` is absent; this is also vGP Example 19 (Rensink). -/
def disjunctiveConfigs : Finset (Finset (Fin 3)) :=
  {∅, {0}, {1}, {0, 1}, {0, 2}, {1, 2}}

def disjunctiveConf : ConfStruct (Fin 3) where
  configs := disjunctiveConfigs
  rooted := by decide

/-- Rensink's configuration family (vGP Example 19, p. 36). -/
def rensinkConfigs : Finset (Finset (Fin 3)) := disjunctiveConfigs

def rensinkConf : ConfStruct (Fin 3) where
  configs := rensinkConfigs
  rooted := by decide

theorem rensinkConfigs_eq_disjunctiveConfigs :
    rensinkConfigs = disjunctiveConfigs := rfl

@[simp] theorem disjunctive_mem_configs (C : Finset (Fin 3)) :
    C ∈ disjunctiveConf.configs ↔
      C = ∅ ∨ C = {0} ∨ C = {1} ∨ C = {0, 1} ∨ C = {0, 2} ∨ C = {1, 2} := by
  simp [disjunctiveConf, disjunctiveConfigs]

theorem disjunctive_not_hereditary : ¬ disjunctiveConf.Hereditary := by
  intro h
  have hmem : ({0, 2} : Finset (Fin 3)) ∈ disjunctiveConf.configs := by decide
  have hsub : ({2} : Finset (Fin 3)) ⊆ ({0, 2} : Finset (Fin 3)) := by decide
  have h2 := h hmem hsub
  exact absurd h2 (by decide)

/-- Global forcing of the disjunctive family is discrete, despite non-trivial
configuration-local forcing. -/
theorem disjunctive_forcing_iff (e f : Fin 3) :
    disjunctiveConf.Forcing e f ↔ e = f := by
  fin_cases e <;> fin_cases f <;> decide

theorem disjunctive_no_global_forcing_0_2 :
    ¬ disjunctiveConf.Forcing 0 2 := by
  intro h
  exact absurd ((disjunctive_forcing_iff 0 2).mp h) (by decide)

theorem disjunctive_no_global_forcing_1_2 :
    ¬ disjunctiveConf.Forcing 1 2 := by
  intro h
  exact absurd ((disjunctive_forcing_iff 1 2).mp h) (by decide)

/-- Derived configuration-local forced order in `{0,2}`: `0` precedes `2`. -/
theorem disjunctive_local_forcing_0_2 :
    disjunctiveConf.LocalForcing ({0, 2} : Finset (Fin 3)) 0 2 := by decide

/-- The local order in `{0,2}` is strict: `2` does not locally force `0`. -/
theorem disjunctive_local_strict_0_2 :
    disjunctiveConf.LocalForcing ({0, 2} : Finset (Fin 3)) 0 2 ∧
      ¬ disjunctiveConf.LocalForcing ({0, 2} : Finset (Fin 3)) 2 0 := by
  decide

/-- Derived configuration-local forced order in `{1,2}`: `1` precedes `2`. -/
theorem disjunctive_local_forcing_1_2 :
    disjunctiveConf.LocalForcing ({1, 2} : Finset (Fin 3)) 1 2 := by decide

theorem disjunctive_local_strict_1_2 :
    disjunctiveConf.LocalForcing ({1, 2} : Finset (Fin 3)) 1 2 ∧
      ¬ disjunctiveConf.LocalForcing ({1, 2} : Finset (Fin 3)) 2 1 := by
  decide

/-- In `{0,1}` the configuration-local forced order is discrete. -/
theorem disjunctive_local_discrete_0_1 :
    ¬ disjunctiveConf.LocalForcing ({0, 1} : Finset (Fin 3)) 0 1 ∧
      ¬ disjunctiveConf.LocalForcing ({0, 1} : Finset (Fin 3)) 1 0 := by
  decide

/-- No global partial order restricts to the configuration-local forced order
while keeping every configuration down-closed: the branch-local orders
`0 < 2` (in `{0,2}`) and `1 < 2` (in `{1,2}`) cannot be glued. -/
theorem disjunctive_no_global_poset :
    ¬ ∃ le : Fin 3 → Fin 3 → Prop,
      (∀ x ∈ disjunctiveConf.configs, ∀ u v : Fin 3, u ∈ x → v ∈ x →
        disjunctiveConf.LocalForcing x u v → le u v) ∧
      (∀ x ∈ disjunctiveConf.configs, ∀ u v : Fin 3, v ∈ x → le u v → u ∈ x) := by
  rintro ⟨le, hforce, hdown⟩
  have hloc : disjunctiveConf.LocalForcing ({0, 2} : Finset (Fin 3)) 0 2 := by decide
  have hle : le 0 2 :=
    hforce {0, 2} (by decide) 0 2 (by decide) (by decide) hloc
  have hmem : (0 : Fin 3) ∈ ({1, 2} : Finset (Fin 3)) :=
    hdown {1, 2} (by decide) 0 2 (by decide) hle
  exact absurd hmem (by decide)

/-- `β(2) = 2`: event `2` has two distinct least pasts, `{0,2}` and `{1,2}`. -/
theorem disjunctive_primeMult_two :
    ConflictProxies.PrimeMult disjunctiveConf 2 = 2 := by decide

/-- The two least pasts of `2` are exactly the two branch configurations. -/
theorem disjunctive_leastPasts_two :
    ConflictProxies.LeastPasts disjunctiveConf 2 = {{0, 2}, {1, 2}} := by decide

/-- `β(0) = 1` and `β(1) = 1`: events `0` and `1` have unique global pasts. -/
theorem disjunctive_primeMult_zero :
    ConflictProxies.PrimeMult disjunctiveConf 0 = 1 := by decide

theorem disjunctive_primeMult_one :
    ConflictProxies.PrimeMult disjunctiveConf 1 = 1 := by decide

theorem disjunctive_two_not_unique :
    ¬ ConflictProxies.UniquePast disjunctiveConf 2 := by
  unfold ConflictProxies.UniquePast
  rw [disjunctive_primeMult_two]
  decide

theorem disjunctive_zero_unique :
    ConflictProxies.UniquePast disjunctiveConf 0 := disjunctive_primeMult_zero

/-- The conflict order of the non-hereditary disjunctive family is `ρ = 1`
(its only inclusion-minimal non-face is `{2}`), even though it fails `S₂`.
Thus heredity is needed for minimal non-faces to capture `S₂` failure. -/
theorem disjunctive_rho_one :
    ConflictProxies.RhoEq disjunctiveConf 1 := by decide

/-- Every event of the Rensink family occurs. -/
theorem rensink_all_occur : ∀ e : Fin 3, rensinkConf.Occurs e := by decide

/-- Rensink's family is not hereditary: `{c} ⊆ {a,c}` is missing. -/
theorem rensink_not_hereditary : ¬ rensinkConf.Hereditary := by
  intro h
  have hmem : ({0, 2} : Finset (Fin 3)) ∈ rensinkConf.configs := by decide
  have hsub : ({2} : Finset (Fin 3)) ⊆ ({0, 2} : Finset (Fin 3)) := by decide
  exact absurd (h hmem hsub) (by decide)

/-- `Cn₂` of the full triple holds in Rensink's family: every pair of events
is consistent (contained in an admissible configuration). -/
theorem rensink_cn2_univ :
    ConflictProxies.Cn2 rensinkConf (Finset.univ : Finset (Fin 3)) := by decide

/-- The full triple is not a Rensink configuration. -/
theorem rensink_full_not_mem :
    (Finset.univ : Finset (Fin 3)) ∉ rensinkConf.configs := by decide

/-- Rensink's `S₂` failure: a 2-consistent family of admissible configurations
has an inadmissible union. -/
theorem rensink_s2_failure : ¬ ConflictProxies.S2Closed rensinkConf := by
  intro h
  let A : Finset (Finset (Fin 3)) := {{0, 1}, {0, 2}, {1, 2}}
  have hA : ∀ a ∈ A, a ∈ rensinkConf.configs := by decide
  have hunion : A.biUnion id = Finset.univ := by decide
  have hcn : ConflictProxies.Cn2 rensinkConf (A.biUnion id) := by
    rw [hunion]
    exact rensink_cn2_univ
  have hmem := h A hA hcn
  rw [hunion] at hmem
  exact rensink_full_not_mem hmem

/-- Bundled nonvacuous finite witnesses. -/
theorem witness_bundle :
    (ternaryConf.Hereditary ∧
      (Finset.univ : Finset (Fin 3)) ∉ ternaryConf.configs ∧
      (∀ e f : Fin 3, ¬ ternaryConf.BinaryConflict e f) ∧
      ¬ ConflictProxies.S2Closed ternaryConf ∧
      ¬ Nonempty (PrimeEventModel ternaryConf) ∧
      ConflictProxies.RhoEq ternaryConf 3) ∧
    (¬ disjunctiveConf.Hereditary ∧
      (∀ e f : Fin 3, disjunctiveConf.Forcing e f ↔ e = f) ∧
      disjunctiveConf.LocalForcing ({0, 2} : Finset (Fin 3)) 0 2 ∧
      disjunctiveConf.LocalForcing ({1, 2} : Finset (Fin 3)) 1 2 ∧
      ConflictProxies.PrimeMult disjunctiveConf 2 = 2 ∧
      ConflictProxies.RhoEq disjunctiveConf 1) ∧
    (∀ e : Fin 3, rensinkConf.Occurs e ∧
      ¬ rensinkConf.Hereditary ∧
      ConflictProxies.Cn2 rensinkConf (Finset.univ : Finset (Fin 3)) ∧
      (Finset.univ : Finset (Fin 3)) ∉ rensinkConf.configs ∧
      ¬ ConflictProxies.S2Closed rensinkConf) := by
  refine ⟨⟨ternary_hereditary, ternary_full_not_mem, ternary_no_binary_conflict,
    ternary_s2_failure, ternary_no_prime_model, ternary_rho_three⟩, ?_, ?_⟩
  · exact ⟨disjunctive_not_hereditary, disjunctive_forcing_iff,
      disjunctive_local_forcing_0_2, disjunctive_local_forcing_1_2,
      disjunctive_primeMult_two, disjunctive_rho_one⟩
  · intro e
    exact ⟨rensink_all_occur e, rensink_not_hereditary, rensink_cn2_univ,
      rensink_full_not_mem, rensink_s2_failure⟩

end CausalFabric.ConflictStructures

#print axioms CausalFabric.ConflictStructures.ConfStruct.rooted_of_hereditary_nonempty
#print axioms CausalFabric.ConflictStructures.ConfStruct.forcing_eq_of_hereditary
#print axioms CausalFabric.ConflictStructures.ternary_hereditary
#print axioms CausalFabric.ConflictStructures.ternary_no_binary_conflict
#print axioms CausalFabric.ConflictStructures.ternary_s2_failure
#print axioms CausalFabric.ConflictStructures.ternary_rho_three
#print axioms CausalFabric.ConflictStructures.ternary_no_prime_model
#print axioms CausalFabric.ConflictStructures.disjunctive_not_hereditary
#print axioms CausalFabric.ConflictStructures.disjunctive_forcing_iff
#print axioms CausalFabric.ConflictStructures.disjunctive_local_strict_0_2
#print axioms CausalFabric.ConflictStructures.disjunctive_local_strict_1_2
#print axioms CausalFabric.ConflictStructures.disjunctive_no_global_poset
#print axioms CausalFabric.ConflictStructures.disjunctive_primeMult_two
#print axioms CausalFabric.ConflictStructures.disjunctive_leastPasts_two
#print axioms CausalFabric.ConflictStructures.disjunctive_rho_one
#print axioms CausalFabric.ConflictStructures.rensink_s2_failure
#print axioms CausalFabric.ConflictStructures.hereditary_s2Closed_iff_rho_le_two
#print axioms CausalFabric.ConflictStructures.witness_bundle
