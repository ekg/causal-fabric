import Mathlib

/-!
# Configuration-local influence, intervention algebra, and indefinite order

This file formalizes the Wave-3 priority 2 target of the Computation-as-Spacetime
program: configuration-relative ancestry and effective influence on rooted
configuration structures with stable finite enabling presentations.

The central objects are:

* `StableEventStructure E`: a rooted configuration family `configs` together
  with a finite enabling relation `enabling`, a chosen minimal enabling
  `minEn C e` for every event `e` in a configuration `C`, and a strict rank.
* `LocalLe F C d e`: the configuration-local order inside `C`: every
  subconfiguration of `C` admitting `e` also admits `d`.  This is the finite
  Winskel local causal order; it is derived from the configuration family, not
  supplied as an order.
* `LocalStep` / `LocalAncestor`: immediate enabling ancestry and its reflexive
  transitive closure inside `C`.
* `Profile` and `InterventionAlgebra`: an explicit algebra of mechanism
  replacements on Boolean valuations at a configuration.  `Profile.replace P u b`
  replaces the local mechanism at event `u` by the constant `b`; replacements at
  distinct events commute and replacement at the same event overwrites.
* `Compatible` and `EffectiveDep`: admissibility of a valuation under an
  intervention and interventional effective dependence of `v` on `u`.

Main formal results:

* `effectiveDep_imp_localLe` / `effectiveDep_imp_localLt`: in a configuration
  `C`, if an intervention on `u` changes the value at `v`, then `u` lies below
  `v` in the configuration-local order (strictly when `u ≠ v`).  The proof is an
  induction along the rank of the minimal enabling scopes, so no global order
  or supplied time is used.
* `localLe_iff_eq_of_hereditary`: in a rooted *hereditary* configuration family
  the configuration-local order collapses to equality on occurring events.
  Thus nontrivial local causal order requires either a secured non-hereditary
  family (as in stable disjunctive event structures) or an added local
  factorization, which is exactly the distinction isolated by Wave-2 T3/L8.
* `disj_*`: the finite stable disjunctive event structure on `{0,1,2}` with
  enablings `{0} ⊢ 2` and `{1} ⊢ 2` and conflicting alternatives `0,1`.
  Global forcing is discrete, while configuration-local order has `0 < 2` in
  `{0,2}` and `1 < 2` in `{1,2}`; both effective dependences are realized by
  explicit admissible valuations.  The family is rooted and non-hereditary
  (`{2}` is not a configuration, `{0,2}` is).
* `indefinite_*`: a finite rooted configuration family with two contexts in
  which the same pair `0,1` has opposite configuration-local orders `0 < 1` and
  `1 < 0`.  No strict partial order on the events can extend both local orders,
  and the local strict relation is not transitive.  This is the finite
  "indefinite/cyclic order failure" boundary: without a chosen configuration
  and a local acyclicity/coherence hypothesis, effective influence cannot be
  promoted to a single global ancestry order.

No `sorry`, `admit`, `native_decide`, `unsafe`, or custom axioms are used.
-/

namespace CausalFabric
namespace InfluenceConfig

universe u

/-! ## Rooted stable event structures and configuration-local order -/

/-- A finite rooted configuration structure with a stable finite enabling
presentation and a strict rank.  No global clock, order, metric, or lattice is
supplied: `configs` is an arbitrary rooted family, and `minEn C e` is the
chosen minimal enabling scope of `e` within `C`.  The minimality clause says
this chosen scope is contained in every enabling of `e` lying inside `C`;
together with `minEn_subset` this forces every event of `e` to occur whenever
`e` occurs in any subconfiguration of `C`. -/
structure StableEventStructure (E : Type u) [Fintype E] [DecidableEq E] where
  /-- Admissible finite configurations (histories). -/
  configs : Set (Set E)
  /-- Rootedness: the empty history is admissible. -/
  rooted : (∅ : Set E) ∈ configs
  /-- The available enabling scopes of each event. -/
  enabling : E → Set (Finset E)
  /-- The chosen minimal enabling of `e` inside `C`. -/
  minEn : (C : Set E) → C ∈ configs → (e : E) → e ∈ C → Finset E
  /-- The chosen enabling is one of the declared enablings. -/
  minEn_mem : ∀ C hC e he, minEn C hC e he ∈ enabling e
  /-- The chosen enabling lies inside the configuration. -/
  minEn_subset : ∀ C hC e he u, u ∈ minEn C hC e he → u ∈ C
  /-- Minimality: every declared enabling inside `C` contains the chosen one. -/
  minEn_minimal : ∀ C hC e he X, X ∈ enabling e → (∀ u ∈ X, u ∈ C) →
    ∀ u ∈ minEn C hC e he, u ∈ X
  /-- A strict local rank grading. -/
  rank : E → ℕ
  /-- Every enabling predecessor has strictly smaller rank. -/
  minEn_rank : ∀ C hC e he u, u ∈ minEn C hC e he → rank u < rank e

namespace StableEventStructure

variable {E : Type u} [Fintype E] [DecidableEq E] (F : StableEventStructure E)

/-- An event occurs if it belongs to some admissible configuration. -/
def Occurs (e : E) : Prop := ∃ C ∈ F.configs, e ∈ C

/-- Global forcing order: every admissible history containing `f` contains `e`. -/
def Forcing (e f : E) : Prop := ∀ C ∈ F.configs, f ∈ C → e ∈ C

/-- Strict global forcing. -/
def StrictForcing (e f : E) : Prop := F.Forcing e f ∧ ¬ F.Forcing f e

/-- The configuration family is hereditary (downward closed under arbitrary
subsets of events, not merely under causal predecessors). -/
def Hereditary : Prop :=
  ∀ ⦃C D : Set E⦄, C ∈ F.configs → D ⊆ C → D ∈ F.configs

/-- Configuration-local order inside `C`: `d` is below `e` in `C` iff every
admissible subconfiguration of `C` containing `e` also contains `d`. -/
def LocalLe (C : Set E) (d e : E) : Prop :=
  d ∈ C ∧ e ∈ C ∧ ∀ C' ∈ F.configs, C' ⊆ C → e ∈ C' → d ∈ C'

/-- Strict configuration-local order. -/
def LocalLt (C : Set E) (d e : E) : Prop := F.LocalLe C d e ∧ d ≠ e

/-- Immediate local enabling step inside `C`. -/
def LocalStep {C : Set E} (hC : C ∈ F.configs) (a b : E) : Prop :=
  ∃ hb : b ∈ C, a ∈ F.minEn C hC b hb

/-- Local enabling ancestry inside `C`. -/
def LocalAncestor {C : Set E} (hC : C ∈ F.configs) (a b : E) : Prop :=
  Relation.ReflTransGen (F.LocalStep hC) a b

theorem localLe_refl {C : Set E} {d : E} (hd : d ∈ C) :
    F.LocalLe C d d :=
  ⟨hd, hd, fun _ _ _ h => h⟩

theorem localLe_trans {C : Set E} {a b c : E}
    (h1 : F.LocalLe C a b) (h2 : F.LocalLe C b c) : F.LocalLe C a c := by
  refine ⟨h1.1, h2.2.1, ?_⟩
  intro C' hC' hsub hc
  have hb : b ∈ C' := h2.2.2 C' hC' hsub hc
  exact h1.2.2 C' hC' hsub hb

/-- In a rooted hereditary family, global forcing between occurring events is
equality.  (Proved via the singleton subconfiguration.) -/
theorem forcing_eq_of_hereditary (hF : F.Hereditary) {e f : E}
    (hf : F.Occurs f) (hef : F.Forcing e f) : e = f := by
  rcases hf with ⟨C, hC, hfC⟩
  have hsing : ({f} : Set E) ∈ F.configs := by
    refine hF hC ?_
    intro x hx
    rw [Set.mem_singleton_iff] at hx
    subst hx
    exact hfC
  have he : e ∈ ({f} : Set E) := hef {f} hsing (Set.mem_singleton f)
  exact Set.mem_singleton_iff.mp he

/-- In a rooted hereditary family the configuration-local order also collapses
to equality on events in an admissible configuration. -/
theorem localLe_iff_eq_of_hereditary (hF : F.Hereditary) {C : Set E}
    (hC : C ∈ F.configs) {d e : E} (hd : d ∈ C) (he : e ∈ C) :
    F.LocalLe C d e ↔ d = e := by
  constructor
  · intro hle
    have hsing : ({e} : Set E) ∈ F.configs := by
      refine hF hC ?_
      intro x hx
      rw [Set.mem_singleton_iff] at hx
      subst hx
      exact he
    have hdmem : d ∈ ({e} : Set E) := hle.2.2 {e} hsing
      (by intro x hx; rw [Set.mem_singleton_iff] at hx; subst hx; exact he)
      (Set.mem_singleton e)
    exact Set.mem_singleton_iff.mp hdmem
  · intro h
    subst h
    exact F.localLe_refl hd

/-- Every immediate local enabling step is below in the configuration-local
order, thanks to minimality of the chosen enabling. -/
theorem localStep_localLe {C : Set E} (hC : C ∈ F.configs) {a b : E}
    (hstep : F.LocalStep hC a b) : F.LocalLe C a b := by
  rcases hstep with ⟨hb, hab⟩
  refine ⟨F.minEn_subset C hC b hb a hab, hb, ?_⟩
  intro C' hC' hsub hb'
  have hXmem : F.minEn C' hC' b hb' ∈ F.enabling b :=
    F.minEn_mem C' hC' b hb'
  have hXsub : ∀ u ∈ F.minEn C' hC' b hb', u ∈ C :=
    fun u hu => hsub (F.minEn_subset C' hC' b hb' u hu)
  have hmin : ∀ u ∈ F.minEn C hC b hb, u ∈ F.minEn C' hC' b hb' :=
    F.minEn_minimal C hC b hb _ hXmem hXsub
  exact F.minEn_subset C' hC' b hb' a (hmin a hab)

/-- Local enabling ancestry implies the configuration-local order. -/
theorem localAncestor_localLe {C : Set E} (hC : C ∈ F.configs) {a b : E}
    (ha : a ∈ C) (hanc : F.LocalAncestor hC a b) : F.LocalLe C a b := by
  induction hanc with
  | refl => exact F.localLe_refl ha
  | tail _ hstep ih => exact F.localLe_trans ih (F.localStep_localLe hC hstep)

/-! ## Boolean profiles and the explicit intervention algebra -/

/-- A mechanism profile: a Boolean local rule for each event, reading a global
valuation.  Locality is imposed by `InterventionAlgebra.local`. -/
abbrev Profile (E : Type u) := E → (E → Bool) → Bool

/-- Mechanism replacement at one event: `do(u := b)`. -/
def Profile.replace {E : Type u} [DecidableEq E] (P : Profile E) (u : E) (b : Bool) : Profile E :=
  fun e => if e = u then (fun _ => b) else P e

@[simp] theorem Profile.replace_same {E : Type u} [DecidableEq E] (P : Profile E) (u : E) (b : Bool) :
    Profile.replace P u b u = fun _ => b := by
  funext val
  simp [Profile.replace]

@[simp] theorem Profile.replace_other {E : Type u} [DecidableEq E] (P : Profile E) {u e : E}
    (h : e ≠ u) (b : Bool) : Profile.replace P u b e = P e := by
  funext val
  simp [Profile.replace, h]

/-- Replacing the same event twice overwrites (the latest intervention wins). -/
theorem Profile.replace_overwrite {E : Type u} [DecidableEq E] (P : Profile E) (u : E) (b b' : Bool) :
    Profile.replace (Profile.replace P u b) u b' = Profile.replace P u b' := by
  funext e val
  by_cases h : e = u <;> simp [Profile.replace, h]

/-- Mechanism interventions at distinct events commute. -/
theorem Profile.replace_comm {E : Type u} [DecidableEq E] (P : Profile E) {u v : E} (huv : u ≠ v)
    (b c : Bool) :
    Profile.replace (Profile.replace P u b) v c =
      Profile.replace (Profile.replace P v c) u b := by
  funext e val
  by_cases heu : e = u
  · subst heu
    simp [Profile.replace, huv]
  · by_cases hev : e = v
    · subst hev
      simp [Profile.replace, heu]
    · simp [Profile.replace, heu, hev]

/-- An intervention algebra: a base mechanism profile at every configuration,
reading only the chosen minimal enabling scope of each event. -/
structure InterventionAlgebra (F : StableEventStructure E) where
  /-- The un-intervened local mechanism profile at each configuration. -/
  base : (C : Set E) → C ∈ F.configs → Profile E
  /-- Locality: the rule at `e` depends only on the values in `minEn C e`. -/
  locality : ∀ C hC e he (val val' : E → Bool),
    (∀ u ∈ F.minEn C hC e he, val u = val' u) →
      base C hC e val = base C hC e val'

namespace InterventionAlgebra

variable {F : StableEventStructure E}

/-- A valuation is compatible with the mechanism intervention `do(u := b)` if
it is a fixed point of the profile with the rule at `u` replaced by the
constant `b`. -/
def Compatible (A : InterventionAlgebra F) {C : Set E} (hC : C ∈ F.configs)
    (u : E) (b : Bool) (val : E → Bool) : Prop :=
  ∀ e, e ∈ C → val e = Profile.replace (A.base C hC) u b e val

/-- If `minEn C e` is empty then the local rule at `e` is constant in the
valuation. -/
theorem base_const_of_empty (A : InterventionAlgebra F) {C : Set E}
    (hC : C ∈ F.configs) {e : E} (he : e ∈ C)
    (hemp : F.minEn C hC e he = ∅) (val val' : E → Bool) :
    A.base C hC e val = A.base C hC e val' :=
  A.locality C hC e he val val' (by intro u hu; simp [hemp] at hu)

/-- Effective dependence: there are two distinct values `b ≠ b'` at `u` such
that compatible valuations under `do(u := b)` and `do(u := b')` differ at `v`. -/
def EffectiveDep (A : InterventionAlgebra F) {C : Set E} (hC : C ∈ F.configs)
    (u v : E) : Prop :=
  u ∈ C ∧ v ∈ C ∧
    ∃ (b b' : Bool) (val val' : E → Bool),
      b ≠ b' ∧ A.Compatible hC u b val ∧ A.Compatible hC u b' val' ∧
        val v ≠ val' v

/-- **Configuration-local influence-ancestry theorem.**  In a configuration `C`,
if two mechanism interventions on `u` produce compatible valuations differing at
`v`, then `u` is a local enabling ancestor of `v` inside `C`.  The proof is an
induction on the strict rank of the target event. -/
theorem effectiveDep_localAncestor (A : InterventionAlgebra F) {C : Set E}
    (hC : C ∈ F.configs) {u v : E} (hu : u ∈ C) (hv : v ∈ C)
    {b b' : Bool} {val val' : E → Bool}
    (hval : A.Compatible hC u b val) (hval' : A.Compatible hC u b' val')
    (hchange : val v ≠ val' v) : F.LocalAncestor hC u v := by
  have key : ∀ n, ∀ w : E, w ∈ C → F.rank w ≤ n →
      val w ≠ val' w → F.LocalAncestor hC u w := by
    intro n
    induction n with
    | zero =>
      intro w hw hrank hdiff
      by_cases hwu : w = u
      · subst hwu
        exact Relation.ReflTransGen.refl
      · have h1 : val w = A.base C hC w val := by
          have := hval w hw
          simpa [Profile.replace, hwu] using this
        have h2 : val' w = A.base C hC w val' := by
          have := hval' w hw
          simpa [Profile.replace, hwu] using this
        have hbase : A.base C hC w val ≠ A.base C hC w val' := by
          intro hEq
          exact hdiff (by rw [h1, h2, hEq])
        by_cases hemp : F.minEn C hC w hw = ∅
        · exact absurd (A.base_const_of_empty hC hw hemp val val') hbase
        · have hex : ∃ p ∈ F.minEn C hC w hw, val p ≠ val' p := by
            by_contra hno
            have hno' : ∀ u ∈ F.minEn C hC w hw, val u = val' u := by
              intro u hu
              by_contra hne
              exact hno ⟨u, hu, hne⟩
            exact hbase (A.locality C hC w hw val val' hno')
          rcases hex with ⟨p, hp, hpdiff⟩
          have hprank := F.minEn_rank C hC w hw p hp
          omega
    | succ n ih =>
      intro w hw hrank hdiff
      by_cases hwu : w = u
      · subst hwu
        exact Relation.ReflTransGen.refl
      · have h1 : val w = A.base C hC w val := by
          have := hval w hw
          simpa [Profile.replace, hwu] using this
        have h2 : val' w = A.base C hC w val' := by
          have := hval' w hw
          simpa [Profile.replace, hwu] using this
        have hbase : A.base C hC w val ≠ A.base C hC w val' := by
          intro hEq
          exact hdiff (by rw [h1, h2, hEq])
        by_cases hemp : F.minEn C hC w hw = ∅
        · exact absurd (A.base_const_of_empty hC hw hemp val val') hbase
        · have hex : ∃ p ∈ F.minEn C hC w hw, val p ≠ val' p := by
            by_contra hno
            have hno' : ∀ u ∈ F.minEn C hC w hw, val u = val' u := by
              intro u hu
              by_contra hne
              exact hno ⟨u, hu, hne⟩
            exact hbase (A.locality C hC w hw val val' hno')
          rcases hex with ⟨p, hp, hpdiff⟩
          have hpC : p ∈ C := F.minEn_subset C hC w hw p hp
          have hprank : F.rank p < F.rank w := F.minEn_rank C hC w hw p hp
          have hple : F.rank p ≤ n := by omega
          have hanc := ih p hpC hple hpdiff
          exact Relation.ReflTransGen.tail hanc ⟨hw, hp⟩
  exact key (F.rank v) v hv le_rfl hchange

/-- Effective dependence implies the configuration-local order. -/
theorem effectiveDep_imp_localLe (A : InterventionAlgebra F) {C : Set E}
    (hC : C ∈ F.configs) {u v : E} (h : A.EffectiveDep hC u v) :
    F.LocalLe C u v := by
  rcases h with ⟨hu, hv, b, b', val, val', hbb, hval, hval', hchange⟩
  have hanc := A.effectiveDep_localAncestor hC hu hv hval hval' hchange
  exact F.localAncestor_localLe hC hu hanc

/-- Strict version: distinct events related by effective dependence are
strictly below in the configuration-local order. -/
theorem effectiveDep_imp_localLt (A : InterventionAlgebra F) {C : Set E}
    (hC : C ∈ F.configs) {u v : E} (huv : u ≠ v) (h : A.EffectiveDep hC u v) :
    F.LocalLt C u v :=
  ⟨A.effectiveDep_imp_localLe hC h, huv⟩

end InterventionAlgebra

end StableEventStructure

/-! ## Finite nonvacuous witnesses -/

namespace Witnesses

/-! ### Helper: a config containing `f` but not `e` refutes forcing `e → f` -/

theorem not_forcing_of_witness {E : Type u} [Fintype E] [DecidableEq E]
    {F : StableEventStructure E} {e f : E} (C : Set E)
    (hC : C ∈ F.configs) (hf : f ∈ C) (he : e ∉ C) : ¬ F.Forcing e f :=
  fun h => he (h C hC hf)

/-! ### Witness 1: stable disjunctive cause, discrete forcing, local order -/

/-- Configurations of the disjunctive cause: `∅, {0}, {1}, {0,2}, {1,2}`.
This is the L8/Winskel family; it is rooted and explicitly non-hereditary
because `{2}` is omitted. -/
def disjConfigs : Set (Set (Fin 3)) :=
  {C | C = ∅ ∨ C = ({0} : Set (Fin 3)) ∨ C = ({1} : Set (Fin 3)) ∨
       C = ({0, 2} : Set (Fin 3)) ∨ C = ({1, 2} : Set (Fin 3))}

/-- Enablings: `0` and `1` are spontaneous, `2` is enabled by `{0}` or `{1}`. -/
def disjEnabling : Fin 3 → Set (Finset (Fin 3))
  | 0 => {∅}
  | 1 => {∅}
  | 2 => {({0} : Finset (Fin 3)), {1}}

/-- Chosen minimal enabling: `{0}` for `2` in `{0,2}`, `{1}` for `2` in
`{1,2}`, and `∅` for the spontaneous events `0,1`. -/
noncomputable def disjMinEn (C : Set (Fin 3)) (e : Fin 3) : Finset (Fin 3) := by
  classical
  exact if e = 2 then
    (if (1 : Fin 3) ∈ C then ({1} : Finset (Fin 3)) else {0})
  else ∅

/-- Strict local rank: `0,1` at rank 0 and `2` at rank 1. -/
def disjRank (e : Fin 3) : ℕ := if e = 2 then 1 else 0

/-- The finite stable disjunctive event structure. -/
noncomputable def disjES : StableEventStructure (Fin 3) where
  configs := disjConfigs
  rooted := by simp [disjConfigs]
  enabling := disjEnabling
  minEn := fun C _ e _ => disjMinEn C e
  minEn_mem := by
    intro C hC e he
    rcases hC with rfl | rfl | rfl | rfl | rfl <;>
      fin_cases e <;> simp [disjEnabling, disjMinEn]
  minEn_subset := by
    intro C hC e he u hu
    rcases hC with rfl | rfl | rfl | rfl | rfl <;>
      fin_cases e <;> fin_cases u <;> simp_all [disjMinEn]
  minEn_minimal := by
    intro C hC e he X hX hXsub u hu
    rcases hC with rfl | rfl | rfl | rfl | rfl
    · simp at he
    · fin_cases e
      · simp [disjMinEn] at hu
      · simp at he
      · simp at he
    · fin_cases e
      · simp at he
      · simp [disjMinEn] at hu
      · simp at he
    · fin_cases e
      · simp [disjMinEn] at hu
      · simp at he
      · simp [disjEnabling] at hX
        rcases hX with rfl | rfl
        · simp [disjMinEn] at hu ⊢
          exact hu
        · have h1 := hXsub 1 (by simp)
          simp at h1
    · fin_cases e
      · simp at he
      · simp [disjMinEn] at hu
      · simp [disjEnabling] at hX
        rcases hX with rfl | rfl
        · have h0 := hXsub 0 (by simp)
          simp at h0
        · simp [disjMinEn] at hu ⊢
          exact hu
  rank := disjRank
  minEn_rank := by
    intro C hC e he u hu
    rcases hC with rfl | rfl | rfl | rfl | rfl <;>
      fin_cases e <;> fin_cases u <;> simp_all [disjMinEn, disjRank]

/-- Concrete configuration lemmas. -/
theorem config_0 : ({0} : Set (Fin 3)) ∈ disjES.configs := by
  simp [disjES, disjConfigs]

theorem config_1 : ({1} : Set (Fin 3)) ∈ disjES.configs := by
  simp [disjES, disjConfigs]

theorem config_02 : ({0, 2} : Set (Fin 3)) ∈ disjES.configs := by
  simp [disjES, disjConfigs]

theorem config_12 : ({1, 2} : Set (Fin 3)) ∈ disjES.configs := by
  simp [disjES, disjConfigs]

/-- The disjunctive family is not hereditary: `{0,2}` is admissible but the
subset `{2}` is not. -/
theorem disj_not_hereditary : ¬ disjES.Hereditary := by
  intro h
  have hsub : ({2} : Set (Fin 3)) ⊆ ({0, 2} : Set (Fin 3)) := by
    intro x hx
    rw [Set.mem_singleton_iff] at hx
    subst hx
    simp
  have h2 : ({2} : Set (Fin 3)) ∈ disjES.configs := h config_02 hsub
  rcases h2 with h2 | h2 | h2 | h2 | h2
  · have hmem : (2 : Fin 3) ∈ (∅ : Set (Fin 3)) := by
      rw [← h2]
      simp
    simp at hmem
  · have hmem : (2 : Fin 3) ∈ ({0} : Set (Fin 3)) := by
      rw [← h2]
      simp
    simp at hmem
  · have hmem : (2 : Fin 3) ∈ ({1} : Set (Fin 3)) := by
      rw [← h2]
      simp
    simp at hmem
  · have hmem : (0 : Fin 3) ∈ ({2} : Set (Fin 3)) := by
      rw [h2]
      simp
    simp [Set.mem_singleton_iff] at hmem
  · have hmem : (1 : Fin 3) ∈ ({2} : Set (Fin 3)) := by
      rw [h2]
      simp
    simp [Set.mem_singleton_iff] at hmem

/-- Global forcing is discrete: no distinct events are globally forced. -/
theorem disj_forcing_of_ne (e f : Fin 3) (hne : e ≠ f) :
    ¬ disjES.Forcing e f := by
  fin_cases e <;> fin_cases f
  all_goals try exact absurd rfl hne
  · exact not_forcing_of_witness ({1} : Set (Fin 3)) config_1
      (by decide) (by decide)
  · exact not_forcing_of_witness ({1, 2} : Set (Fin 3)) config_12
      (by decide) (by decide)
  · exact not_forcing_of_witness ({0} : Set (Fin 3)) config_0
      (by decide) (by decide)
  · exact not_forcing_of_witness ({0, 2} : Set (Fin 3)) config_02
      (by decide) (by decide)
  · exact not_forcing_of_witness ({0} : Set (Fin 3)) config_0
      (by decide) (by decide)
  · exact not_forcing_of_witness ({1} : Set (Fin 3)) config_1
      (by decide) (by decide)

theorem disj_forcing_iff (e f : Fin 3) : disjES.Forcing e f ↔ e = f := by
  by_cases h : e = f
  · subst h
    constructor
    · intro _; rfl
    · intro _ C _ hf; exact hf
  · exact ⟨fun hf => absurd hf (disj_forcing_of_ne e f h),
      fun heq => absurd heq h⟩

/-- Local order in `{0,2}`: `0 <_C 2`. -/
theorem disj_localLe_02 : disjES.LocalLe ({0, 2} : Set (Fin 3)) 0 2 := by
  refine ⟨by simp, by simp, ?_⟩
  intro C' hC' hsub h2
  rcases hC' with rfl | rfl | rfl | rfl | rfl
  · simp at h2
  · simp at h2
  · simp at h2
  · simp
  · have hmem1 : (1 : Fin 3) ∈ ({1, 2} : Set (Fin 3)) := by simp
    have h1 := hsub hmem1
    simp at h1

theorem disj_localLt_02 : disjES.LocalLt ({0, 2} : Set (Fin 3)) 0 2 :=
  ⟨disj_localLe_02, by decide⟩

/-- Local order in `{1,2}`: `1 <_C 2`. -/
theorem disj_localLe_12 : disjES.LocalLe ({1, 2} : Set (Fin 3)) 1 2 := by
  refine ⟨by simp, by simp, ?_⟩
  intro C' hC' hsub h2
  rcases hC' with rfl | rfl | rfl | rfl | rfl
  · simp at h2
  · simp at h2
  · simp at h2
  · have hmem0 : (0 : Fin 3) ∈ ({0, 2} : Set (Fin 3)) := by simp
    have h0 := hsub hmem0
    simp at h0
  · simp

theorem disj_localLt_12 : disjES.LocalLt ({1, 2} : Set (Fin 3)) 1 2 :=
  ⟨disj_localLe_12, by decide⟩

/-- The mechanism profile on the disjunctive structure: event `2` copies the
value of its chosen minimal predecessor; `0,1` have no internal rule. -/
noncomputable def disjBase (C : Set (Fin 3)) : StableEventStructure.Profile (Fin 3) :=
  fun e val =>
    if e = 2 then
      (if (1 : Fin 3) ∈ disjMinEn C 2 then val 1 else val 0)
    else false

/-- The intervention algebra on the disjunctive event structure. -/
noncomputable def disjIntervention : disjES.InterventionAlgebra where
  base := fun C _ => disjBase C
  locality := by
    intro C hC e he val val' hagree
    classical
    fin_cases e
    · simp [disjBase]
    · simp [disjBase]
    · by_cases h1 : (1 : Fin 3) ∈ C
      · have hmem : (1 : Fin 3) ∈ disjMinEn C 2 := by simp [disjMinEn, h1]
        have hEq := hagree 1 (by simpa [disjES] using hmem)
        simpa [disjBase, hmem] using hEq
      · have hmem : (0 : Fin 3) ∈ disjMinEn C 2 := by simp [disjMinEn, h1]
        have hnot1 : (1 : Fin 3) ∉ disjMinEn C 2 := by simp [disjMinEn, h1]
        have hEq := hagree 0 (by simpa [disjES] using hmem)
        simpa [disjBase, hnot1] using hEq

/-- Nonvacuous effective dependence in `{0,2}`: changing the mechanism at `0`
changes the value at `2`. -/
theorem disj_effectiveDep_02 :
    disjIntervention.EffectiveDep config_02 0 2 := by
  refine ⟨by simp, by simp, false, true,
    (fun e : Fin 3 => if e = 1 then false else false),
    (fun e : Fin 3 => if e = 1 then false else true), by decide, ?_, ?_, ?_⟩
  · intro e he
    rcases (by simpa using he : e = 0 ∨ e = 2) with rfl | rfl <;>
      simp [StableEventStructure.Profile.replace, disjIntervention, disjBase, disjMinEn]
  · intro e he
    rcases (by simpa using he : e = 0 ∨ e = 2) with rfl | rfl <;>
      simp [StableEventStructure.Profile.replace, disjIntervention, disjBase, disjMinEn]
  · simp

/-- Nonvacuous effective dependence in `{1,2}`: changing the mechanism at `1`
changes the value at `2`. -/
theorem disj_effectiveDep_12 :
    disjIntervention.EffectiveDep config_12 1 2 := by
  refine ⟨by simp, by simp, false, true,
    (fun e : Fin 3 => if e = 0 then false else false),
    (fun e : Fin 3 => if e = 0 then false else true), by decide, ?_, ?_, ?_⟩
  · intro e he
    rcases (by simpa using he : e = 1 ∨ e = 2) with rfl | rfl <;>
      simp [StableEventStructure.Profile.replace, disjIntervention, disjBase, disjMinEn]
  · intro e he
    rcases (by simpa using he : e = 1 ∨ e = 2) with rfl | rfl <;>
      simp [StableEventStructure.Profile.replace, disjIntervention, disjBase, disjMinEn]
  · simp

/-- Application of the configuration-local influence-ancestry theorem to the
disjunctive witness: effective dependence of `2` on `0` in `{0,2}` yields the
strict local order `0 <_{0,2} 2`. -/
theorem disj_influence_imp_localLt_02 :
    disjIntervention.EffectiveDep config_02 0 2 →
      disjES.LocalLt ({0, 2} : Set (Fin 3)) 0 2 :=
  fun h => disjIntervention.effectiveDep_imp_localLt config_02 (by decide) h

/-- The analogous instance in the other conflicting branch `{1,2}`. -/
theorem disj_influence_imp_localLt_12 :
    disjIntervention.EffectiveDep config_12 1 2 →
      disjES.LocalLt ({1, 2} : Set (Fin 3)) 1 2 :=
  fun h => disjIntervention.effectiveDep_imp_localLt config_12 (by decide) h

/-- Bundled witness: global forcing is discrete, while configuration-local
order and effective dependence are nonvacuous in both conflicting branches. -/
theorem disjunctive_witness :
    (∀ e f : Fin 3, disjES.Forcing e f ↔ e = f) ∧
      (¬ disjES.Forcing 0 2) ∧ (¬ disjES.Forcing 1 2) ∧
      disjES.LocalLt ({0, 2} : Set (Fin 3)) 0 2 ∧
      disjES.LocalLt ({1, 2} : Set (Fin 3)) 1 2 ∧
      disjIntervention.EffectiveDep config_02 0 2 ∧
      disjIntervention.EffectiveDep config_12 1 2 := by
  refine ⟨disj_forcing_iff, ?_, ?_, disj_localLt_02, disj_localLt_12,
    disj_effectiveDep_02, disj_effectiveDep_12⟩
  · exact disj_forcing_of_ne 0 2 (by decide)
  · exact disj_forcing_of_ne 1 2 (by decide)

/-! ### Witness 2: indefinite / cyclic order failure -/

/-- A rooted configuration family with two contexts in which events `0` and `1`
have opposite configuration-local orders.  Events are `0,1,2,3`; the two
contexts are `{0,1,2}` and `{0,1,3}`, with subconfigurations `{0,2}` and
`{1,3}` separating each local comparison. -/
def indefiniteConfigs : Set (Set (Fin 4)) :=
  {C | C = ∅ ∨ C = ({0, 2} : Set (Fin 4)) ∨ C = ({1, 3} : Set (Fin 4)) ∨
       C = ({0, 1, 2} : Set (Fin 4)) ∨ C = ({0, 1, 3} : Set (Fin 4))}

/-- The indefinite-order structure, with trivial enablings and rank.  Its
configuration-local order is nevertheless nontrivial (and cyclic across
contexts) because it is derived from the configuration family. -/
noncomputable def indefiniteES : StableEventStructure (Fin 4) where
  configs := indefiniteConfigs
  rooted := by simp [indefiniteConfigs]
  enabling := fun _ => {∅}
  minEn := fun _ _ _ _ => ∅
  minEn_mem := by intro C hC e he; simp
  minEn_subset := by intro C hC e he; simp
  minEn_minimal := by intro C hC e he X hX hXsub; simp at hX; subst hX; simp
  rank := fun _ => 0
  minEn_rank := by intro C hC e he u hu; simp at hu

theorem indefinite_config_012 : ({0, 1, 2} : Set (Fin 4)) ∈ indefiniteES.configs := by
  simp [indefiniteES, indefiniteConfigs]

theorem indefinite_config_013 : ({0, 1, 3} : Set (Fin 4)) ∈ indefiniteES.configs := by
  simp [indefiniteES, indefiniteConfigs]

theorem indefinite_localLe_01 :
    indefiniteES.LocalLe ({0, 1, 2} : Set (Fin 4)) 0 1 := by
  refine ⟨by simp, by simp, ?_⟩
  intro C' hC' hsub h1
  rcases hC' with rfl | rfl | rfl | rfl | rfl
  · simp at h1
  · have hmem0 : (0 : Fin 4) ∈ ({0, 2} : Set (Fin 4)) := by simp
    -- `{0,2}` is not a subset of `{0,1,2}`? It is, and contains 1? No.
    simp at h1
  · have hmem1 : (1 : Fin 4) ∈ ({1, 3} : Set (Fin 4)) := by simp
    have h3 := hsub hmem1
    have hmem3 : (3 : Fin 4) ∈ ({1, 3} : Set (Fin 4)) := by simp
    have h3sub := hsub hmem3
    simp at h3sub
  · simp
  · have hmem3 : (3 : Fin 4) ∈ ({0, 1, 3} : Set (Fin 4)) := by simp
    have h3sub := hsub hmem3
    simp at h3sub

theorem indefinite_localLt_01 :
    indefiniteES.LocalLt ({0, 1, 2} : Set (Fin 4)) 0 1 :=
  ⟨indefinite_localLe_01, by decide⟩

theorem indefinite_localLe_10 :
    indefiniteES.LocalLe ({0, 1, 3} : Set (Fin 4)) 1 0 := by
  refine ⟨by simp, by simp, ?_⟩
  intro C' hC' hsub h0
  rcases hC' with rfl | rfl | rfl | rfl | rfl
  · simp at h0
  · have hmem0 : (0 : Fin 4) ∈ ({0, 2} : Set (Fin 4)) := by simp
    have h2 := hsub hmem0
    have hmem2 : (2 : Fin 4) ∈ ({0, 2} : Set (Fin 4)) := by simp
    have h2sub := hsub hmem2
    simp at h2sub
  · simp at h0
  · have hmem2 : (2 : Fin 4) ∈ ({0, 1, 2} : Set (Fin 4)) := by simp
    have h2sub := hsub hmem2
    simp at h2sub
  · simp

theorem indefinite_localLt_10 :
    indefiniteES.LocalLt ({0, 1, 3} : Set (Fin 4)) 1 0 :=
  ⟨indefinite_localLe_10, by decide⟩

/-- No strict partial order on events can extend both local orders: the two
contexts demand opposite comparisons `0 < 1` and `1 < 0`. -/
theorem indefinite_no_global_strict_order :
    ¬ ∃ R : Fin 4 → Fin 4 → Prop,
      (∀ x, ¬ R x x) ∧
      (∀ x y z, R x y → R y z → R x z) ∧
      R 0 1 ∧ R 1 0 := by
  rintro ⟨R, hirref, htrans, h01, h10⟩
  exact hirref 0 (htrans 0 1 0 h01 h10)

/-- No strict partial order can *extend the two derived local orders* (i.e.
contain the comparisons `0 < 1` of `{0,1,2}` and `1 < 0` of `{0,1,3}`). -/
theorem indefinite_no_global_extension :
    ¬ ∃ R : Fin 4 → Fin 4 → Prop,
      (∀ x, ¬ R x x) ∧
      (∀ x y z, R x y → R y z → R x z) ∧
      (indefiniteES.LocalLt ({0, 1, 2} : Set (Fin 4)) 0 1 → R 0 1) ∧
      (indefiniteES.LocalLt ({0, 1, 3} : Set (Fin 4)) 1 0 → R 1 0) := by
  rintro ⟨R, hirref, htrans, hext1, hext2⟩
  exact hirref 0 (htrans 0 1 0
    (hext1 indefinite_localLt_01) (hext2 indefinite_localLt_10))

/-- Bundled indefinite-order witness: rooted non-hereditary configuration
family, opposite local orders, no global strict partial order extending both. -/
theorem indefinite_witness :
    (indefiniteES.LocalLt ({0, 1, 2} : Set (Fin 4)) 0 1) ∧
      (indefiniteES.LocalLt ({0, 1, 3} : Set (Fin 4)) 1 0) ∧
      (¬ ∃ R : Fin 4 → Fin 4 → Prop,
        (∀ x, ¬ R x x) ∧
        (∀ x y z, R x y → R y z → R x z) ∧
        (indefiniteES.LocalLt ({0, 1, 2} : Set (Fin 4)) 0 1 → R 0 1) ∧
        (indefiniteES.LocalLt ({0, 1, 3} : Set (Fin 4)) 1 0 → R 1 0)) :=
  ⟨indefinite_localLt_01, indefinite_localLt_10, indefinite_no_global_extension⟩

end Witnesses

end InfluenceConfig
end CausalFabric

#print axioms CausalFabric.InfluenceConfig.StableEventStructure.localLe_iff_eq_of_hereditary
#print axioms CausalFabric.InfluenceConfig.StableEventStructure.InterventionAlgebra.effectiveDep_localAncestor
#print axioms CausalFabric.InfluenceConfig.StableEventStructure.InterventionAlgebra.effectiveDep_imp_localLe
#print axioms CausalFabric.InfluenceConfig.StableEventStructure.InterventionAlgebra.effectiveDep_imp_localLt
#print axioms CausalFabric.InfluenceConfig.Witnesses.disjunctive_witness
#print axioms CausalFabric.InfluenceConfig.Witnesses.disj_influence_imp_localLt_02
#print axioms CausalFabric.InfluenceConfig.Witnesses.disj_influence_imp_localLt_12
#print axioms CausalFabric.InfluenceConfig.Witnesses.indefinite_witness
