import Mathlib

/-!
# Embedded observers in finite causal fabrics

Lean formal core for Wave 2 of the Computation-as-Spacetime program, lane
"observers and causal horizons".  It formalizes the finite-causal-fabric
objects of Wave 1 reports G1 (observer substructure, causal horizon, local
underdetermination, intrinsic-but-not-recoverable) and G4 (observer-invariant
vs architecture-dependent facts).

Orientation (DIRECTION.md): what can an observer that is itself an extended
substructure of a finite causal fabric establish, given no global clock,
labels, coordinates, or preferred foliation?  The central distinction kept
explicit here is between an event *existing* in the complete fabric, being in
the *causal past* of the observer, and being in the *accessed past* used by a
readout.  The only primitives are a finite event type and a partial order.
Assume no metric, dimension, topology, linear extension, or supplied state.

Main results:
* `Observer.causalPast`, `Observer.accessPast`: causal horizon and accessed past.
* `causal_horizon_locality`: a boundary readout depends only on the accessible
  past, and hence is independent of all events outside the causal horizon.
* `record_eq_of_boundary_view_iso`: records agree for iso-matched boundary
  views, giving extension-indistinguishability/underdetermination of the
  outside (no separate declaration `extension_indistinguishability` is named).
* `finite_record_capacity`, `finite_record_pigeonhole`: finite-record capacity.
* `chain3_fork3_same_local_record`, `chain3_not_iso_fork3`,
  `totality_intrinsic_but_not_recoverable`: explicit tiny non-isomorphic
  witnesses with identical local record.
* `event_exists_but_causally_inaccessible`,
  `causal_present_but_not_record_accessible`: event existence vs causal
  accessibility vs record accessibility.

Correspondence to the pen-and-paper reports is partial and deliberately
declarative: G1's Definitions 1--3, Theorems 4.1--4.3, 5.5 and 6.1 are
represented in finite form; G1's infinite-chain counterexample and full
configuration/conflict structure are not formalized here.  The finite
property shown intrinsic-but-not-recoverable is global totality of a fabric's
order (not finiteness); the capacity theorem is the separate finite-record
bound.  No novelty claim is made.
-/

namespace CausalFabric
namespace Observers

/-! ## Finite causal fabrics and observer substructures -/

/-- A finite causal fabric: a finite event type with a partial order.  Conflict
relations, event types, and configurations are intentionally omitted in this
finite core and remain a declared specialization (G1, Def. 1). -/
structure Fabric where
  Event : Type
  finite : Fintype Event
  decEq : DecidableEq Event
  le : Event → Event → Prop
  le_refl : ∀ x, le x x
  le_trans : ∀ x y z, le x y → le y z → le x z
  le_antisymm : ∀ x y, le x y → le y x → x = y

attribute [instance] Fabric.finite Fabric.decEq

namespace Fabric

/-- Global totality of the causal order: every pair of events is comparable.
This is an intrinsic (isomorphism-invariant) property of a fabric. -/
def Total (F : Fabric) : Prop := ∀ x y : F.Event, F.le x y ∨ F.le y x

/-- The causal past of a finite set of events, `↓S`. -/
noncomputable def past (F : Fabric) (S : Finset F.Event) : Finset F.Event := by
  classical
  letI : Fintype F.Event := F.finite
  exact Finset.univ.filter (fun x => ∃ b ∈ S, F.le x b)

@[simp] theorem mem_past {F : Fabric} {S : Finset F.Event} {x : F.Event} :
    x ∈ F.past S ↔ ∃ b ∈ S, F.le x b := by
  classical
  letI : Fintype F.Event := F.finite
  simp [Fabric.past]

/-- Isomorphism of finite causal fabrics: an order-preserving and
order-reflecting bijection. -/
def Iso (F G : Fabric) : Prop :=
  ∃ e : F.Event ≃ G.Event, ∀ x y, F.le x y ↔ G.le (e x) (e y)

theorem Iso.symm {F G : Fabric} (h : Fabric.Iso F G) : Fabric.Iso G F := by
  rcases h with ⟨e, he⟩
  refine ⟨e.symm, ?_⟩
  intro x y
  have h' := he (e.symm x) (e.symm y)
  simpa using h'.symm

theorem Total.of_iso {F G : Fabric} (h : Fabric.Iso F G) (hF : F.Total) :
    G.Total := by
  rcases h with ⟨e, he⟩
  intro a b
  rcases hF (e.symm a) (e.symm b) with h1 | h1
  · left
    have := (he (e.symm a) (e.symm b)).mp h1
    simpa using this
  · right
    have := (he (e.symm b) (e.symm a)).mp h1
    simpa using this

theorem total_iff_of_iso {F G : Fabric} (h : Fabric.Iso F G) :
    F.Total ↔ G.Total :=
  ⟨Total.of_iso h, Total.of_iso h.symm⟩

/-- Restriction of a fabric to a finite subset of its events (the induced
subfabric / view). -/
noncomputable def restrict (F : Fabric) (A : Finset F.Event) : Fabric where
  Event := {x : F.Event // x ∈ A}
  finite := by classical exact Subtype.fintype (fun x => x ∈ A)
  decEq := by classical exact inferInstance
  le := fun x y => F.le x.1 y.1
  le_refl := fun x => F.le_refl x.1
  le_trans := fun x y z h1 h2 => F.le_trans x.1 y.1 z.1 h1 h2
  le_antisymm := fun x y h1 h2 => Subtype.ext (F.le_antisymm x.1 y.1 h1 h2)

/-- The finite size of a fabric (intrinsic under isomorphism). -/
noncomputable def card (F : Fabric) : ℕ := Fintype.card F.Event

end Fabric

/-- An embedded observer substructure of a finite causal fabric.  `carrier` is
the observer body/memory, `boundary` its readout events, and `access b` the
events actually read at boundary event `b`.  `integrated` and
`access_subset_past` are the finite counterparts of G1 Definitions 2--3. -/
structure Observer (F : Fabric) where
  carrier : Finset F.Event
  boundary : Finset F.Event
  boundary_nonempty : boundary.Nonempty
  boundary_subset : boundary ⊆ carrier
  integrated : ∀ o ∈ carrier, ∃ b ∈ boundary, F.le o b
  access : F.Event → Finset F.Event
  access_subset_past : ∀ b x, x ∈ access b → F.le x b

namespace Observer

variable {F : Fabric}

/-- The causally accessible region at the boundary, `↓B`. -/
noncomputable def causalPast (O : Observer F) : Finset F.Event :=
  F.past O.boundary

/-- The accessed region: events in some boundary event's access set. -/
noncomputable def accessPast (O : Observer F) : Finset F.Event := by
  classical
  letI : Fintype F.Event := F.finite
  exact Finset.univ.filter (fun x => ∃ b ∈ O.boundary, x ∈ O.access b)

@[simp] theorem mem_causalPast {O : Observer F} {x : F.Event} :
    x ∈ O.causalPast ↔ ∃ b ∈ O.boundary, F.le x b := by
  simp [Observer.causalPast, Fabric.mem_past]

@[simp] theorem mem_accessPast {O : Observer F} {x : F.Event} :
    x ∈ O.accessPast ↔ ∃ b ∈ O.boundary, x ∈ O.access b := by
  classical
  letI : Fintype F.Event := F.finite
  simp [Observer.accessPast]

theorem accessPast_subset_causalPast (O : Observer F) :
    O.accessPast ⊆ O.causalPast := by
  intro x hx
  rw [mem_accessPast] at hx
  rw [mem_causalPast]
  rcases hx with ⟨b, hb, hxb⟩
  exact ⟨b, hb, O.access_subset_past b x hxb⟩

theorem access_subset_causalPast (O : Observer F) {b : F.Event}
    (hb : b ∈ O.boundary) : O.access b ⊆ O.causalPast := by
  intro x hx
  rw [mem_causalPast]
  exact ⟨b, hb, O.access_subset_past b x hx⟩

/-- Any event outside the causal past is absent from the access set of every
boundary event (causal-horizon locality at the level of data). -/
theorem outside_causalPast_not_mem_access (O : Observer F) {x b : F.Event}
    (hxb : ¬ F.le x b) : x ∉ O.access b :=
  fun hx => hxb (O.access_subset_past b x hx)

theorem outside_causalPast_not_mem_accessPast (O : Observer F) {x : F.Event}
    (h : x ∉ O.causalPast) : x ∉ O.accessPast :=
  fun hx => h (accessPast_subset_causalPast O hx)

/-- The accessible view at a boundary event: the induced subfabric on
`access b`. -/
noncomputable def viewAt (O : Observer F) (b : F.Event) : Fabric :=
  F.restrict (O.access b)

/-- The accessible view of the whole stage: the induced subfabric on the
accessed past. -/
noncomputable def accessView (O : Observer F) : Fabric :=
  F.restrict O.accessPast

end Observer

/-! ## Readout architectures and causal-horizon locality -/

/-- A readout architecture is label-invariant: it computes a record value from
the accessible view up to order isomorphism.  No architecture can depend on
event names or on events outside the view. -/
structure Architecture (Color : Type) where
  readout : Fabric → Color
  respects_iso : ∀ {V W : Fabric}, Fabric.Iso V W → readout V = readout W

namespace Architecture

variable {Color : Type} (A : Architecture Color)

/-- The record emitted at a boundary event.  The membership proof witnesses
that the event is a genuine boundary event; the value is computed from its
accessible view alone. -/
noncomputable def recordAt {F : Fabric} (O : Observer F) (b : F.Event)
    (_hb : b ∈ O.boundary) : Color :=
  A.readout (O.viewAt b)

/-- The full record tuple over the observer's boundary. -/
noncomputable def record {F : Fabric} (O : Observer F) :
    {b : F.Event // b ∈ O.boundary} → Color :=
  fun b => A.recordAt O b.1 b.2

/-- **Causal-horizon locality.**  Records at a boundary event factor through
the accessible past and hence are independent of events outside it. -/
theorem causal_horizon_locality {F : Fabric} (O : Observer F) (b : F.Event)
    (hb : b ∈ O.boundary) :
    A.recordAt O b hb = A.readout (F.restrict (O.access b)) := rfl

/-- **View-equivalence locality.**  Any two boundary events with isomorphic
accessible views have equal records, regardless of what else exists in their
respective fabrics. -/
theorem recordAt_eq_of_view_iso {F G : Fabric} (O : Observer F) (O' : Observer G)
    (b : F.Event) (b' : G.Event) (hb : b ∈ O.boundary) (hb' : b' ∈ O'.boundary)
    (hview : Fabric.Iso (O.viewAt b) (O'.viewAt b')) :
    A.recordAt O b hb = A.recordAt O' b' hb' :=
  A.respects_iso hview

/-- **Extension indistinguishability.**  A bijection of boundary events such
that corresponding accessible views are isomorphic forces the full record
tuples to agree.  Global additions or changes outside those views cannot alter
the record. -/
theorem record_eq_of_boundary_view_iso {F G : Fabric} (O : Observer F)
    (O' : Observer G)
    (e : {b : F.Event // b ∈ O.boundary} ≃
         {b' : G.Event // b' ∈ O'.boundary})
    (hview : ∀ b : {b : F.Event // b ∈ O.boundary},
      Fabric.Iso (O.viewAt b.1) (O'.viewAt (e b).1)) :
    ∀ b, A.record O b = A.record O' (e b) := by
  intro b
  exact A.respects_iso (hview b)

end Architecture

/-! ## Finite-record capacity bound -/

/-- The set of record values actually attained is bounded by the finite record
alphabet. -/
theorem finite_record_capacity {Scenario Color : Type} [Fintype Scenario]
    [Fintype Color] [DecidableEq Color] (record : Scenario → Color) :
    (Finset.univ.image record).card ≤ Fintype.card Color := by
  classical
  calc (Finset.univ.image record).card
      ≤ (Finset.univ : Finset Color).card :=
        Finset.card_le_card (Finset.subset_univ _)
    _ = Fintype.card Color := Finset.card_univ

/-- Pigeonhole consequence: a finite record alphabet cannot distinguish more
scenarios than it has values. -/
theorem finite_record_pigeonhole {Scenario Color : Type} [Fintype Scenario]
    [Fintype Color] (record : Scenario → Color)
    (hcard : Fintype.card Color < Fintype.card Scenario) :
    ∃ s t : Scenario, s ≠ t ∧ record s = record t := by
  by_contra h
  push_neg at h
  have hinj : Function.Injective record := by
    intro s t hst
    by_contra hne
    exact h s t hne hst
  have hle := Fintype.card_le_of_injective record hinj
  omega

/-- A single binary record cannot separate three scenarios. -/
theorem binary_record_three_scenarios_collide (record : Fin 3 → Bool) :
    ∃ s t : Fin 3, s ≠ t ∧ record s = record t := by
  apply finite_record_pigeonhole record
  decide

/-! ## Explicit tiny witnesses: existence vs accessibility -/

/-- The three-event chain `0 < 1 < 2`. -/
abbrev chainLe (a b : Fin 3) : Prop := a.1 ≤ b.1

abbrev chain3 : Fabric where
  Event := Fin 3
  finite := inferInstance
  decEq := inferInstance
  le := chainLe
  le_refl := by decide
  le_trans := by decide
  le_antisymm := by decide

/-- The three-event fork: `0 < 1`, `0 < 2`, and `1`, `2` incomparable. -/
abbrev forkLe (a b : Fin 3) : Prop :=
  a = b ∨ (a.1 = 0 ∧ (b.1 = 1 ∨ b.1 = 2))

abbrev fork3 : Fabric where
  Event := Fin 3
  finite := inferInstance
  decEq := inferInstance
  le := forkLe
  le_refl := by decide
  le_trans := by decide
  le_antisymm := by decide

/-- Observer in `chain3`: body `{0,1}`, boundary `{1}`, reading the accessible
past `{0,1}`. -/
noncomputable def chainObserver : Observer chain3 where
  carrier := {0, 1}
  boundary := {1}
  boundary_nonempty := by decide
  boundary_subset := by decide
  integrated := by
    intro o ho
    simp only [Finset.mem_insert, Finset.mem_singleton] at ho
    rcases ho with rfl | rfl <;> decide
  access := fun b => if b = 1 then {0, 1} else ∅
  access_subset_past := by
    intro b x hx
    by_cases hb : b = 1
    · rw [hb] at hx ⊢
      simp at hx
      rcases hx with hx | hx
      · subst hx; decide
      · subst hx; decide
    · rw [if_neg hb] at hx
      simp at hx

/-- Observer in `fork3` with the same body, boundary, and accessible past. -/
noncomputable def forkObserver : Observer fork3 where
  carrier := {0, 1}
  boundary := {1}
  boundary_nonempty := by decide
  boundary_subset := by decide
  integrated := by
    intro o ho
    simp only [Finset.mem_insert, Finset.mem_singleton] at ho
    rcases ho with rfl | rfl <;> decide
  access := fun b => if b = 1 then {0, 1} else ∅
  access_subset_past := by
    intro b x hx
    by_cases hb : b = 1
    · rw [hb] at hx ⊢
      simp at hx
      rcases hx with hx | hx
      · subst hx; decide
      · subst hx; decide
    · rw [if_neg hb] at hx
      simp at hx

/-- A tighter observer in `chain3`: it reads only the boundary event itself,
so event `0` is in the causal past but not in the accessed past. -/
noncomputable def tightObserver : Observer chain3 where
  carrier := {0, 1}
  boundary := {1}
  boundary_nonempty := by decide
  boundary_subset := by decide
  integrated := by
    intro o ho
    simp only [Finset.mem_insert, Finset.mem_singleton] at ho
    rcases ho with rfl | rfl <;> decide
  access := fun b => if b = 1 then {1} else ∅
  access_subset_past := by
    intro b x hx
    by_cases hb : b = 1
    · rw [hb] at hx ⊢
      simp at hx
      subst hx
      exact chain3.le_refl 1
    · rw [if_neg hb] at hx
      simp at hx

/-- **Event existence vs causal accessibility.**  Event `2` is an event of the
fabric, but it is outside the causal past (and not shown by the witness). -/
theorem event_exists_but_causally_inaccessible :
    (2 : Fin 3) ∈ (Finset.univ : Finset chain3.Event) ∧
    (2 : Fin 3) ∉ chainObserver.causalPast ∧
    (2 : Fin 3) ∉ chainObserver.accessPast := by
  refine ⟨by simp, ?_, ?_⟩
  · rw [Observer.mem_causalPast]
    simp [chainObserver, chain3, chainLe]
  · rw [Observer.mem_accessPast]
    simp [chainObserver]

/-- **Causal accessibility vs record accessibility.**  Event `0` lies in the
causal past of `tightObserver` but is not in its accessed past, and hence is
invisible to that architecture. -/
theorem causal_present_but_not_record_accessible :
    (0 : Fin 3) ∈ tightObserver.causalPast ∧
    (0 : Fin 3) ∉ tightObserver.accessPast := by
  constructor
  · rw [Observer.mem_causalPast]
    simp [tightObserver, chain3, chainLe]
  · rw [Observer.mem_accessPast]
    simp [tightObserver]

/-! ## Underdetermination of the outside and intrinsic non-recoverability -/

theorem chainObserver_access_one :
    chainObserver.access 1 = ({0, 1} : Finset (Fin 3)) := by
  simp [chainObserver]

theorem forkObserver_access_one :
    forkObserver.access 1 = ({0, 1} : Finset (Fin 3)) := by
  simp [forkObserver]

/-- The accessible views of `chainObserver` and `forkObserver` at boundary `1`
are isomorphic, even though the two full fabrics are not isomorphic. -/
theorem chain_fork_view_iso :
    Fabric.Iso (chainObserver.viewAt 1) (forkObserver.viewAt 1) := by
  refine ⟨Equiv.refl _, ?_⟩
  intro x y
  rcases x with ⟨a, ha⟩
  rcases y with ⟨b, hb⟩
  change chainLe a b ↔ forkLe a b
  rw [chainObserver_access_one] at ha
  rw [chainObserver_access_one] at hb
  have hxa : a = 0 ∨ a = 1 := by simpa using ha
  have hyb : b = 0 ∨ b = 1 := by simpa using hb
  rcases hxa with hxa | hxa <;> rcases hyb with hyb | hyb <;>
    rw [hxa, hyb] <;> decide

/-- Any architecture emits the same record for the two observers.  Together
with `chain3_not_iso_fork3`, this is underdetermination of the outside by the
accessible past. -/
theorem chain3_fork3_same_local_record {Color : Type} (A : Architecture Color) :
    A.recordAt chainObserver 1 (by decide) =
    A.recordAt forkObserver 1 (by decide) :=
  A.respects_iso chain_fork_view_iso

theorem chain3_total : chain3.Total := by
  intro x y
  exact Nat.le_total x.1 y.1

theorem fork3_not_total : ¬ fork3.Total := by
  intro h
  have h12 := h 1 2
  simp [fork3, forkLe] at h12

/-- The two full fabrics are non-isomorphic despite identical local records. -/
theorem chain3_not_iso_fork3 : ¬ Fabric.Iso chain3 fork3 := by
  intro h
  exact fork3_not_total (Fabric.Total.of_iso h chain3_total)

/-- **Intrinsic but not recoverable.**  Totality of the causal order is
invariant under fabric isomorphism, but no architecture reading the observer's
accessible past can recover it: `chain3` is total, `fork3` is not, and every
architecture gives the same local record. -/
theorem totality_intrinsic_but_not_recoverable {Color : Type}
    (A : Architecture Color) :
    (∀ F G : Fabric, Fabric.Iso F G → (F.Total ↔ G.Total)) ∧
    chain3.Total ∧ ¬ fork3.Total ∧
    A.recordAt chainObserver 1 (by decide) =
      A.recordAt forkObserver 1 (by decide) :=
  ⟨fun _ _ h => Fabric.total_iff_of_iso h, chain3_total, fork3_not_total,
    chain3_fork3_same_local_record A⟩

end Observers
end CausalFabric

#print axioms CausalFabric.Observers.Architecture.causal_horizon_locality
#print axioms CausalFabric.Observers.Architecture.record_eq_of_boundary_view_iso
#print axioms CausalFabric.Observers.finite_record_capacity
#print axioms CausalFabric.Observers.finite_record_pigeonhole
#print axioms CausalFabric.Observers.binary_record_three_scenarios_collide
#print axioms CausalFabric.Observers.event_exists_but_causally_inaccessible
#print axioms CausalFabric.Observers.causal_present_but_not_record_accessible
#print axioms CausalFabric.Observers.chain_fork_view_iso
#print axioms CausalFabric.Observers.chain3_fork3_same_local_record
#print axioms CausalFabric.Observers.chain3_not_iso_fork3
#print axioms CausalFabric.Observers.totality_intrinsic_but_not_recoverable
