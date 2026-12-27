import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Stage-4 general provenance repair, schedule invariance, partial-delivery witnesses, and metadata tradeoff -/

namespace NecessarySpacetime
namespace Stage4

/-- Maximal visible predecessors under a causal relation R. -/
def maximalElements {α : Type*} (S : Finset α) (R : α → α → Prop) [DecidableRel R] : Finset α :=
  S.filter (fun x => ¬ ∃ y ∈ S, R x y)

/-- Visible covers of b among S: visible predecessors with no visible intermediate below b. -/
def coverElements {α : Type*} [DecidableEq α] (S : Finset α) (b : α)
    (R : α → α → Prop) [DecidableRel R] : Finset α :=
  S.filter (fun x => R x b ∧ ¬ ∃ y, y ∈ S ∧ y ≠ x ∧ y ≠ b ∧ R x y ∧ R y b)

theorem maximal_eq_covers
    {α : Type*} [DecidableEq α] (S : Finset α) (b : α)
    (R : α → α → Prop) [DecidableRel R]
    (hb : b ∉ S) (hRb : ∀ x ∈ S, R x b) (hirr : ∀ x, ¬ R x x) :
    maximalElements S R = coverElements S b R := by
  classical
  ext x
  simp only [maximalElements, coverElements, Finset.mem_filter]
  constructor
  · rintro ⟨hxS, hmax⟩
    refine ⟨hxS, hRb x hxS, ?_⟩
    rintro ⟨y, hyS, _, _, hxy, _⟩
    exact hmax ⟨y, hyS, hxy⟩
  · rintro ⟨hxS, hxb, hcov⟩
    refine ⟨hxS, ?_⟩
    rintro ⟨y, hyS, hxy⟩
    have hyx : y ≠ x := by intro h; rw [h] at hxy; exact hirr x hxy
    have hyb : y ≠ b := by intro h; rw [h] at hyS; exact hb hyS
    exact hcov ⟨y, hyS, hyx, hyb, hxy, hRb y hyS⟩

/-- Provenance repair based on exact causal past sets: origin x is dropped iff it appears in
the past of another delivered visible origin. -/
def repairOriginsFromPast {α : Type*} [DecidableEq α] (S : Finset α)
    (past : α → Finset α) : Finset α :=
  S.filter (fun x => ¬ ∃ y ∈ S, x ∈ past y)

def repairMaxFromPast {α : Type*} [DecidableEq α] (S : Finset α)
    (past : α → Finset α) : Nat :=
  min 2 (repairOriginsFromPast S past).card

/-- Exact causal-past sets for an execution graph. -/
def causalPast (R : α → α → Prop) [DecidableRel R] (S : Finset α) (x : α) : Finset α :=
  S.filter (fun y => R y x)

/-- General metadata-complete provenance repair theorem for any finite visible predecessor
set below b and any irreflexive causal relation: past-set repair equals capped covers. -/
theorem repair_correct_for_any_finite_event_network
    {α : Type*} [DecidableEq α] (S : Finset α) (b : α)
    (R : α → α → Prop) [DecidableRel R]
    (hb : b ∉ S) (hRb : ∀ x ∈ S, R x b) (hirr : ∀ x, ¬ R x x) :
    repairMaxFromPast S (causalPast R S) = min 2 (coverElements S b R).card := by
  classical
  have hset : repairOriginsFromPast S (causalPast R S) = maximalElements S R := by
    ext x
    simp only [repairOriginsFromPast, causalPast, maximalElements, Finset.mem_filter]
    constructor
    · rintro ⟨hxS, hno⟩
      refine ⟨hxS, ?_⟩
      rintro ⟨y, hyS, hxy⟩
      exact hno ⟨y, hyS, hxS, hxy⟩
    · rintro ⟨hxS, hmax⟩
      refine ⟨hxS, ?_⟩
      rintro ⟨y, hyS, hx, hxy⟩
      exact hmax ⟨y, hyS, hxy⟩
  rw [repairMaxFromPast, hset, maximal_eq_covers S b R hb hRb hirr]

/-- Past set of an event x extracted from an arbitrary schedule list l (order irrelevant). -/
def pastSetOnSchedule {α : Type*} [DecidableEq α] (R : α → α → Prop) [DecidableRel R]
    (l : List α) (x : α) : Finset α :=
  (l.filter (fun y => decide (R y x))).toFinset

theorem pastSet_schedule_invariant
    {α : Type*} [DecidableEq α] (R : α → α → Prop) [DecidableRel R]
    (l₁ l₂ : List α) (h : ∀ y, y ∈ l₁ ↔ y ∈ l₂) (x : α) :
    pastSetOnSchedule R l₁ x = pastSetOnSchedule R l₂ x := by
  classical
  ext y
  simp only [pastSetOnSchedule, List.mem_toFinset, List.mem_filter, decide_eq_true_eq]
  exact ⟨fun hy => ⟨(h y).mp hy.1, hy.2⟩, fun hy => ⟨(h y).mpr hy.1, hy.2⟩⟩

/-- General schedule invariance of repaired origins/readout when schedules contain the same
event set and hence induce identical causal past sets. -/
theorem repair_schedule_invariant
    {α : Type*} [DecidableEq α] (R : α → α → Prop) [DecidableRel R]
    (S : Finset α) (l₁ l₂ : List α) (h : ∀ y, y ∈ l₁ ↔ y ∈ l₂) :
    repairMaxFromPast S (fun x => pastSetOnSchedule R l₁ x) =
    repairMaxFromPast S (fun x => pastSetOnSchedule R l₂ x) := by
  have hp : (fun x => pastSetOnSchedule R l₁ x) = (fun x => pastSetOnSchedule R l₂ x) := by
    funext x; exact pastSet_schedule_invariant R l₁ l₂ h x
  rw [hp]

/-- Concrete three-event finite posets: chain 0<1<2 (covers of 2 = {1}) and fork
0<2,1<2 (covers = {0,1}). -/
abbrev E3 := Fin 3
def chainR (x y : E3) : Prop := x.val < y.val
def forkR (x y : E3) : Prop := (x.val = 0 ∧ y.val = 2) ∨ (x.val = 1 ∧ y.val = 2)
def vis3 : Finset E3 := {0, 1}

instance : DecidableRel chainR := fun x y => by unfold chainR; infer_instance
instance : DecidableRel forkR := fun x y => by unfold forkR; infer_instance

theorem chain_covers3 : coverElements vis3 2 chainR = ({1} : Finset E3) := by
  ext x; fin_cases x <;> simp [coverElements, vis3, chainR, forkR]
theorem fork_covers3 : coverElements vis3 2 forkR = ({0, 1} : Finset E3) := by
  ext x; fin_cases x <;> simp [coverElements, vis3, chainR, forkR]
theorem parsed :
    coverElements vis3 2 chainR = ({1} : Finset E3) ∧ coverElements vis3 2 forkR = ({0, 1} : Finset E3) :=
  ⟨chain_covers3, fork_covers3⟩

/-- Partial-delivery witnesses: missing dominated record (D={1} in chain) still gives the
correct maximal set {1}; missing cover (D={0} in fork) undercounts to {0}, not {0,1}. -/
theorem chain_max_delivered_one : maximalElements ({(1 : E3)} : Finset E3) chainR = ({1} : Finset E3) := by
  ext x; fin_cases x <;> simp [maximalElements, chainR]
theorem fork_max_delivered_zero : maximalElements ({(0 : E3)} : Finset E3) forkR = ({0} : Finset E3) := by
  ext x; fin_cases x <;> simp [maximalElements, forkR]
theorem partial_delivery_witnesses :
    maximalElements ({(1 : E3)} : Finset E3) chainR = ({1} : Finset E3) ∧
    maximalElements ({(0 : E3)} : Finset E3) forkR = ({0} : Finset E3) ∧
    coverElements vis3 2 chainR = ({1} : Finset E3) ∧
    coverElements vis3 2 forkR = ({0, 1} : Finset E3) :=
  ⟨chain_max_delivered_one, fork_max_delivered_zero, chain_covers3, fork_covers3⟩

/-- Exact metadata cost tradeoff: with identical base/routing/origin/readout conventions,
the total charged-bit difference is linear in the per-record metadata difference. -/
theorem metadata_cost_tradeoff (base occ mem vcbits oldbits : Nat)
    (hk : 0 < occ + mem) :
    base + (occ + mem) * vcbits <= base + (occ + mem) * oldbits ↔ vcbits <= oldbits := by
  constructor
  · intro h
    have h1 : (occ + mem) * vcbits <= (occ + mem) * oldbits := Nat.le_of_add_le_add_left h
    exact Nat.le_of_mul_le_mul_left h1 hk
  · intro h
    exact Nat.add_le_add_left (Nat.mul_le_mul_left (occ + mem) h) base

/-- Summary of Stage-4 general operational results. -/
theorem stage4_operational_summary
    (base occ mem vcbits oldbits : Nat) (hk : 0 < occ + mem)
    (S : Finset E3) (hb : (2 : E3) ∉ S) (hRb : ∀ x ∈ S, chainR x 2) (hirr : ∀ x, ¬ chainR x x) :
    repairMaxFromPast S (causalPast chainR S) = min 2 (coverElements S 2 chainR).card ∧
    maximalElements ({(1 : E3)} : Finset E3) chainR = ({1} : Finset E3) ∧
    (base + (occ + mem) * vcbits <= base + (occ + mem) * oldbits ↔ vcbits <= oldbits) := by
  refine ⟨repair_correct_for_any_finite_event_network S 2 chainR hb hRb hirr, ?_, metadata_cost_tradeoff base occ mem vcbits oldbits hk⟩
  exact partial_delivery_witnesses.1

end Stage4
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage4.repair_correct_for_any_finite_event_network
#print axioms NecessarySpacetime.Stage4.pastSet_schedule_invariant
#print axioms NecessarySpacetime.Stage4.repair_schedule_invariant
#print axioms NecessarySpacetime.Stage4.partial_delivery_witnesses
#print axioms NecessarySpacetime.Stage4.metadata_cost_tradeoff
#print axioms NecessarySpacetime.Stage4.stage4_operational_summary
