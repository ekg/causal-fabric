import Mathlib

/-!
# Repair bounds: deterministic exact restoration and finite records

Formal core for the Wave-3 T1 Theorem 4 / T6 Proposition 6 repair-record bound,
at the level of a deterministic exact-restoration replacement/repair model.

A model has a fixed number `r` of surviving record bits.  A prescribed damage
operation leaves `damage s : Record r`, and a deterministic repair procedure
`repair` replaces the damaged stage using only that record.  Exact restoration
is `repair (damage s) = s` for every stage `s`.  Because repair is deterministic
and exact, `damage` is injective on stage types.  Hence a progressive chain of
`n + 1` pairwise distinct stage types must satisfy `n + 1 ≤ 2^r`, i.e.
`n ≤ 2^r - 1`.

The file also records non-vacuity and a tiny separation:

* `identityModel r` is an exact-restoration model attaining the bound for every
  `r` (`identityModel_sharp`, `identityModel_attains_bound`).
* `record_repairClosed_not_generative`: the `r`-bit record type is exact-repair
  closed but carries no unbounded progressive lineage.
* `nat_generative_not_exactRepairClosed`: `ℕ` carries an unbounded progressive
  lineage but admits no exact-restoration model with a fixed `r`-bit record.

The "generativity" used in the separation is only the unbounded chain of
pairwise distinct stage types (the finite-stage accumulation fragment); it does
not assert the algorithmic innovation predicate `GA`.  No global clock,
foliation, geometry or physical interpretation is assumed.
-/

namespace CausalFabric
namespace RepairBounds

/-! ## Finite records and deterministic exact restoration -/

/-- The finite alphabet of surviving records of at most `r` bits. -/
abbrev Record (r : ℕ) := Fin r → Bool

/-- Cardinality of the `r`-bit record alphabet. -/
theorem card_record (r : ℕ) : Fintype.card (Record r) = 2 ^ r := by
  simp [Record]

/-- A stage type is exact-restoration closed with `r`-bit records if a
    deterministic damage map and a deterministic repair map restore every stage
    from its record alone. -/
def ExactRepairClosed (Stage : Type) (r : ℕ) : Prop :=
  ∃ damage : Stage → Record r, ∃ repair : Record r → Stage,
    ∀ s : Stage, repair (damage s) = s

/-- Unbounded progressive lineage: infinitely many pairwise distinct stage
    types, indexed by the natural chain order.  This is only the stage-accumulation
    fragment of generativity, not algorithmic innovation `GA`. -/
def Generative (Stage : Type) : Prop :=
  ∃ seq : ℕ → Stage, Function.Injective seq

/-- A deterministic exact-restoration replacement/repair model with finite
`r`-bit records.  `damage` is the declared erasure (the damage operation leaves
only this surviving record); `repair` is the unique replacement selected by
that record; `exact` says repair restores the original stage exactly. -/
structure ExactRepairModel where
  r : ℕ
  Stage : Type
  damage : Stage → Record r
  repair : Record r → Stage
  exact : ∀ s : Stage, repair (damage s) = s

namespace ExactRepairModel

variable (M : ExactRepairModel)

/-- Damage-record injectivity: two distinct stage types cannot share one
surviving record, since deterministic exact repair would have to return both. -/
theorem damage_injective : Function.Injective M.damage := by
  intro x y h
  have h' := congrArg M.repair h
  rw [M.exact x, M.exact y] at h'
  exact h'

/-- Record injection bound: a progressive chain of `n + 1` pairwise distinct
stage types in a model with `r`-bit records satisfies `n + 1 ≤ 2^r`. -/
theorem chain_bound {n : ℕ} {stage : Fin (n + 1) → M.Stage}
    (hstage : Function.Injective stage) :
    n + 1 ≤ 2 ^ M.r := by
  have hinj : Function.Injective (fun i : Fin (n + 1) => M.damage (stage i)) :=
    M.damage_injective.comp hstage
  have hcard := Fintype.card_le_of_injective
    (fun i : Fin (n + 1) => M.damage (stage i)) hinj
  simpa [Record] using hcard

/-- The same bound in the T1 Theorem 4 form: chain length `n ≤ 2^r - 1`. -/
theorem chain_length_le {n : ℕ} {stage : Fin (n + 1) → M.Stage}
    (hstage : Function.Injective stage) :
    n ≤ 2 ^ M.r - 1 := by
  have h := M.chain_bound hstage
  have hpos : 0 < 2 ^ M.r := by positivity
  omega

end ExactRepairModel

/-! ## Non-vacuity: the bound is attained -/

/-- Canonical no-loss model on all `r`-bit records: damage and repair are the
identity, so restoration is exact. -/
def identityModel (r : ℕ) : ExactRepairModel where
  r := r
  Stage := Record r
  damage := id
  repair := id
  exact := fun _ => rfl

/-- The `r`-bit record alphabet is exact-restoration closed. -/
theorem identityModel_exactRepairClosed (r : ℕ) :
    ExactRepairClosed (Record r) r :=
  ⟨id, id, fun _ => rfl⟩

/-- Non-vacuity and sharpness: `identityModel r` has a chain of all `2^r`
pairwise distinct stage types, corresponding to chain length `n = 2^r - 1`. -/
theorem identityModel_sharp (r : ℕ) :
    ∃ stage : Fin (2 ^ r) → (identityModel r).Stage,
      Function.Injective stage := by
  have hcard : Fintype.card (Fin (2 ^ r)) = Fintype.card (Record r) := by
    simp [Record]
  let e : Fin (2 ^ r) ≃ Record r := Fintype.equivOfCardEq hcard
  exact ⟨e, e.injective⟩

/-- Explicit `n = 2^r - 1` indexing of the sharp chain. -/
theorem identityModel_attains_bound (r : ℕ) :
    ∃ stage : Fin ((2 ^ r - 1) + 1) → (identityModel r).Stage,
      Function.Injective stage := by
  have hpos : 0 < 2 ^ r := by positivity
  have hsucc : 2 ^ r - 1 + 1 = 2 ^ r := by omega
  obtain ⟨stage, hstage⟩ := identityModel_sharp r
  rw [hsucc]
  exact ⟨stage, hstage⟩

/-! ## Tiny separation: repair closure versus unbounded progressive lineage -/

/-- The finite `r`-bit record type is not generative. -/
theorem record_not_generative (r : ℕ) : ¬ Generative (Record r) := by
  rintro ⟨seq, hseq⟩
  let g : Fin (2 ^ r + 1) → Record r := fun i => seq i.val
  have hcard : Fintype.card (Record r) < Fintype.card (Fin (2 ^ r + 1)) := by
    simp [Record]
  obtain ⟨i, j, hij, heq⟩ := Fintype.exists_ne_map_eq_of_card_lt g hcard
  exact hij (Fin.ext (hseq heq))

/-- `ℕ` has an unbounded progressive lineage. -/
theorem nat_generative : Generative ℕ :=
  ⟨id, fun _ _ h => h⟩

/-- `ℕ` admits no exact-restoration repair model with a fixed `r`-bit record:
exact restoration would make `damage : ℕ → Record r` injective, impossible by
the finite pigeonhole principle. -/
theorem nat_not_exactRepairClosed (r : ℕ) : ¬ ExactRepairClosed ℕ r := by
  rintro ⟨damage, repair, hexact⟩
  have hdamage : Function.Injective damage := by
    intro x y h
    have h' := congrArg repair h
    rw [hexact x, hexact y] at h'
    exact h'
  obtain ⟨seq, hseq⟩ := nat_generative
  let g : Fin (2 ^ r + 1) → Record r := fun i => damage (seq i.val)
  have hcard : Fintype.card (Record r) < Fintype.card (Fin (2 ^ r + 1)) := by
    simp [Record]
  obtain ⟨i, j, hij, heq⟩ := Fintype.exists_ne_map_eq_of_card_lt g hcard
  exact hij (Fin.ext (hseq (hdamage heq)))

/-- Repair closure without generativity: a repair-closed finite-record design
with no unbounded progressive lineage. -/
theorem repairClosed_without_generativity (r : ℕ) :
    ExactRepairClosed (Record r) r ∧ ¬ Generative (Record r) :=
  ⟨identityModel_exactRepairClosed r, record_not_generative r⟩

/-- Generativity without bounded-record exact repair closure: an unbounded
progressive lineage on `ℕ` has no exact-restoration model with fixed `r`-bit
records. -/
theorem generativity_without_exactRepairClosed (r : ℕ) :
    Generative ℕ ∧ ¬ ExactRepairClosed ℕ r :=
  ⟨nat_generative, nat_not_exactRepairClosed r⟩

#print axioms CausalFabric.RepairBounds.ExactRepairModel.damage_injective
#print axioms CausalFabric.RepairBounds.ExactRepairModel.chain_bound
#print axioms CausalFabric.RepairBounds.ExactRepairModel.chain_length_le
#print axioms CausalFabric.RepairBounds.identityModel_sharp
#print axioms CausalFabric.RepairBounds.identityModel_attains_bound
#print axioms CausalFabric.RepairBounds.record_not_generative
#print axioms CausalFabric.RepairBounds.nat_not_exactRepairClosed
#print axioms CausalFabric.RepairBounds.repairClosed_without_generativity
#print axioms CausalFabric.RepairBounds.generativity_without_exactRepairClosed

end RepairBounds
end CausalFabric
