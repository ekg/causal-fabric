import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Stage-6 online observer fair-stream liveness and delivery-set order/duplicate invariance -/

namespace NecessarySpacetime
namespace Stage6

inductive Msg where
  | record (origin : Nat) (past : List Nat)
  | closure (producer : Nat) (final : Option Nat)
  deriving DecidableEq, Repr

/-- Set of messages appearing in the first N+1 positions of an infinite stream. -/
def deliveredBy (stream : Nat → Msg) (N : Nat) : Finset Msg :=
  (Finset.range (N + 1)).image stream

/-- Finite fairness: every message in a finite set occurs somewhere in the infinite stream. -/
theorem fair_stream_eventually_covers
    (msgs : Finset Msg) (stream : Nat → Msg)
    (hfair : ∀ m ∈ msgs, ∃ n, stream n = m) :
    ∃ N, msgs ⊆ deliveredBy stream N := by
  classical
  induction msgs using Finset.induction_on with
  | empty =>
      exact ⟨0, by intro m hm; simp at hm⟩
  | @insert a s ha ih =>
      rcases hfair a (by simp) with ⟨na, hna⟩
      have ih' : ∃ N, s ⊆ deliveredBy stream N := by
        apply ih
        intro m hm
        exact hfair m (by simp [hm])
      rcases ih' with ⟨Ns, hNs⟩
      refine ⟨max na Ns, ?_⟩
      intro m hm
      rcases Finset.mem_insert.mp hm with rfl | hms
      · unfold deliveredBy
        exact Finset.mem_image.mpr ⟨na, by simp [Nat.lt_succ_iff, Nat.le_max_left], hna⟩
      · have h := hNs hms
        unfold deliveredBy at h ⊢
        rcases Finset.mem_image.mp h with ⟨n, hn, hnm⟩
        have hnle : n ≤ Ns := by
          have := Finset.mem_range.mp hn
          omega
        exact Finset.mem_image.mpr ⟨n, by simp [Nat.lt_succ_iff, le_trans hnle (Nat.le_max_right na Ns)], hnm⟩

/-- Duplicate delivery is idempotent at the delivered-set level. -/
theorem duplicate_delivery_idempotent (D : Finset Msg) (m : Msg) :
    insert m (insert m D) = insert m D := by
  simp

/-- Delivery-set final state is independent of order of insertions. -/
theorem delivery_set_order_commutative (D : Finset Msg) (m₁ m₂ : Msg) :
    insert m₁ (insert m₂ D) = insert m₂ (insert m₁ D) := by
  simp [Finset.insert_comm]

/-- Whether an origin appears as a delivered record origin or in a delivered exact past. -/
def originDelivered (D : Finset Msg) (origin : Nat) : Prop :=
  (∃ past, Msg.record origin past ∈ D) ∨
  (∃ o past, Msg.record o past ∈ D ∧ origin ∈ past)

def reportsPresent (D : Finset Msg) (roster : Finset Nat) : Prop :=
  ∀ p ∈ roster, ∃ f, Msg.closure p f ∈ D

def finalsOccur (D : Finset Msg) (roster : Finset Nat) : Prop :=
  ∀ p ∈ roster, ∀ f, Msg.closure p (some f) ∈ D → originDelivered D f

/-- Stage-5 S0 stopping condition expressed on a delivered message set. -/
def stopCondition (D : Finset Msg) (roster : Finset Nat) : Prop :=
  reportsPresent D roster ∧ finalsOccur D roster

/-- Infinite fair-stream liveness for the S0 stopping condition: if a finite closed message
set contains every roster closure report and an own record for every reported final origin,
then every infinite stream from that set in which every message eventually occurs reaches
S0 at some finite prefix. Quantified over infinite runs and arbitrary delivery order; duplicate
deliveries/reorderings leave the delivered set unchanged. -/
theorem fair_stream_eventually_stopCondition
    (roster : Finset Nat) (msgs : Finset Msg) (stream : Nat → Msg)
    (hstream : ∀ n, stream n ∈ msgs)
    (hfair : ∀ m ∈ msgs, ∃ n, stream n = m)
    (hreports : ∀ p ∈ roster, ∃ f, Msg.closure p f ∈ msgs)
    (hrecords : ∀ f, (∃ p, Msg.closure p (some f) ∈ msgs) →
        ∃ past, Msg.record f past ∈ msgs) :
    ∃ N, stopCondition (deliveredBy stream N) roster := by
  classical
  rcases fair_stream_eventually_covers msgs stream hfair with ⟨N, hN⟩
  refine ⟨N, ?_⟩
  constructor
  · intro p hp
    rcases hreports p hp with ⟨f, hf⟩
    exact ⟨f, hN hf⟩
  · intro p hp f hfD
    have hfmem : Msg.closure p (some f) ∈ msgs := by
      unfold deliveredBy at hfD
      rcases Finset.mem_image.mp hfD with ⟨n, _, hn⟩
      rw [← hn]
      exact hstream n
    rcases hrecords f ⟨p, hfmem⟩ with ⟨past, hrec⟩
    have hrecD : Msg.record f past ∈ deliveredBy stream N := hN hrec
    exact Or.inl ⟨past, hrecD⟩

/-- A stream all of whose messages are in msgs and that is fair reaches S0 in finite time;
combined with Stage-5 closure_rule_safety this is conditional safety+liveness for the
online closure protocol under arbitrary reordered/duplicated delivery. -/
theorem fair_stream_s0_live
    (roster : Finset Nat) (msgs : Finset Msg) (stream : Nat → Msg)
    (hstream : ∀ n, stream n ∈ msgs)
    (hfair : ∀ m ∈ msgs, ∃ n, stream n = m)
    (hreports : ∀ p ∈ roster, ∃ f, Msg.closure p f ∈ msgs)
    (hrecords : ∀ f, (∃ p, Msg.closure p (some f) ∈ msgs) →
        ∃ past, Msg.record f past ∈ msgs) :
    ∃ N, stopCondition (deliveredBy stream N) roster :=
  fair_stream_eventually_stopCondition roster msgs stream hstream hfair hreports hrecords

end Stage6
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage6.fair_stream_eventually_covers
#print axioms NecessarySpacetime.Stage6.duplicate_delivery_idempotent
#print axioms NecessarySpacetime.Stage6.delivery_set_order_commutative
#print axioms NecessarySpacetime.Stage6.fair_stream_eventually_stopCondition
