import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Stage-3 embedded observer obstruction and provenance repair

Concrete finite executions are represented by processes' local indices, visible
labels, and explicit send-to-receive message edges. Causality is computed by
transitive closure of process order plus message edges. The monitor trace is
computed from the monitor's local events and incoming message deliveries in both
executions, not hardcoded. Provenance records are computed from the causal
ancestor relation; a general finite-poset lemma shows that removing
past-dominated origins from ancestor-complete records equals visible covering
predecessors (capping at two). -/

namespace NecessarySpacetime
namespace Stage3

abbrev Ev := Fin 5

def isA (e : Ev) : Bool := e.val = 0 || e.val = 1
def isB (e : Ev) : Bool := e.val = 4
def isVisible (e : Ev) : Bool := isA e || isB e
def eventLabel (e : Ev) : Option Nat :=
  if isA e then some 0 else if isB e then some 1 else none

structure Execution where
  proc : Ev → Nat
  loc : Ev → Nat
  msgs : List (Ev × Ev)

def chainExec : Execution :=
  { proc := fun e => if e.val = 0 || e.val = 1 then 1 else 0,
    loc := fun e => if e.val = 0 then 0 else if e.val = 1 then 1 else e.val - 2,
    msgs := [(0, 2), (1, 3)] }

def forkExec : Execution :=
  { proc := fun e => if e.val = 0 then 1 else if e.val = 1 then 2 else 0,
    loc := fun e => if e.val = 0 then 0 else if e.val = 1 then 0 else e.val - 2,
    msgs := [(0, 2), (1, 3)] }

def directEdges (E : Execution) : List (Ev × Ev) :=
  (List.finRange 5).flatMap (fun p =>
    (List.finRange 5).filterMap (fun q =>
      if (E.proc p == E.proc q && E.loc p < E.loc q) || E.msgs.contains (p, q)
      then some (p, q) else none))

def closeStep (edges : List (Ev × Ev)) (k : Ev) : List (Ev × Ev) :=
  let incoming := edges.filter (fun e => e.2 = k)
  let outgoing := edges.filter (fun e => e.1 = k)
  (edges ++ incoming.flatMap (fun a => outgoing.map (fun b => (a.1, b.2)))).dedup

def causalEdges (E : Execution) : List (Ev × Ev) :=
  (List.finRange 5).foldl (fun es k => closeStep es k) (directEdges E)

def reaches (E : Execution) (p q : Ev) : Bool := (causalEdges E).contains (p, q)

def capStat (E : Execution) : Nat :=
  let covers := (List.finRange 5).filter (fun p =>
    isA p && reaches E p 4 &&
      !((List.finRange 5).any (fun q =>
        isVisible q && q.val ≠ p.val && q.val ≠ 4 && reaches E p q && reaches E q 4)))
  min 2 covers.length

def visPerms : List (List Ev) :=
  [[0,1,4],[0,4,1],[1,0,4],[1,4,0],[4,0,1],[4,1,0]]

def respects (E : Execution) (l : List Ev) : Bool :=
  (List.finRange 5).all (fun p =>
    (List.finRange 5).all (fun q =>
      !isVisible p || !isVisible q || !reaches E p q || l.idxOf p < l.idxOf q))

def langOf (E : Execution) : List (List Nat) :=
  ((visPerms.filter (respects E)).map
    (fun l => l.map (fun e => if isB e then 1 else 0))).dedup

/-- Derived monitor trace: inspect monitor process 0 local events in local-index order;
each message edge into that event delivers identity-free token 0 (a), visible b emits 1. -/
def monitorEvents (E : Execution) : List Ev :=
  (List.range 5).filterMap (fun i =>
    (List.finRange 5).find? (fun e => E.proc e == 0 && E.loc e == i))

def monitorTrace (E : Execution) : List Nat :=
  (monitorEvents E).flatMap (fun e =>
    (List.replicate (E.msgs.filter (fun m => m.2 = e)).length 0) ++
    (match eventLabel e with
     | some 1 => [1]
     | some 0 => [0]
     | _ => []))

/-- Provenance records (origin, visible ancestor origins) derived from the causal
ancestor closure. This is the union of all records delivered by the metadata-complete
provenance protocol at b: origin identifies process/local event; past contains every
visible a event causally preceding it. -/
structure Rec where
  origin : Nat
  past : List Nat
  deriving DecidableEq, Repr

def originOf (E : Execution) (e : Ev) : Nat := E.proc e * 10 + E.loc e

def visibleAEvents : List Ev := (List.finRange 5).filter (fun e => isA e)

def protocolRecords (E : Execution) : List Rec :=
  visibleAEvents.map (fun e =>
    { origin := originOf E e,
      past := (visibleAEvents.filter (fun f => f.val ≠ e.val && reaches E f e)).map (originOf E) })

def originsOf (rs : List Rec) : List Nat := (rs.map Rec.origin).dedup
def dominatedOf (rs : List Rec) : List Nat := (rs.map Rec.past).flatten.dedup
def maximalOf (rs : List Rec) : List Nat :=
  (originsOf rs).filter (fun o => !(dominatedOf rs).contains o)
def repairMax (rs : List Rec) : Nat := min 2 (maximalOf rs).length

/-- General finite-set lemma: when every element of visible predecessor set S is
below b and R is irreflexive, the maximal elements of S (no R-successor in S) are
exactly the visible predecessors of b with no visible intermediate element below b.
-/
def maximalElements {α : Type*} (S : Finset α) (R : α → α → Prop) [DecidableRel R] : Finset α :=
  S.filter (fun x => ¬ ∃ y ∈ S, R x y)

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
    rintro ⟨y, hyS, hyx, hyb, hxy, hyb'⟩
    exact hmax ⟨y, hyS, hxy⟩
  · rintro ⟨hxS, hxb, hcov⟩
    refine ⟨hxS, ?_⟩
    rintro ⟨y, hyS, hxy⟩
    have hyx : y ≠ x := by intro h; rw [h] at hxy; exact hirr x hxy
    have hyb : y ≠ b := by intro h; subst h; exact hb hyS
    exact hcov ⟨y, hyS, hyx, hyb, hxy, hRb y hyS⟩

/-- Repair output over an ancestor-complete record set equals capped maximal visible
predecessors (for any finite visible set below b), formalizing the general
unbounded-m repair correctness argument. -/
def repairMaxRel {α : Type*} [DecidableEq α] (S : Finset α)
    (R : α → α → Prop) [DecidableRel R] : Nat :=
  min 2 (maximalElements S R).card

theorem repairMaxRel_eq_cap_covers
    {α : Type*} [DecidableEq α] (S : Finset α) (b : α)
    (R : α → α → Prop) [DecidableRel R]
    (hb : b ∉ S) (hRb : ∀ x ∈ S, R x b) (hirr : ∀ x, ¬ R x x) :
    repairMaxRel S R = min 2 (coverElements S b R).card := by
  classical
  rw [repairMaxRel, maximal_eq_covers S b R hb hRb hirr]

theorem chain_strict_irrefl : ∀ e : Ev, reaches chainExec e e = false := by decide
theorem fork_strict_irrefl : ∀ e : Ev, reaches forkExec e e = false := by decide
theorem chain_cap_stat : capStat chainExec = 1 := by decide
theorem fork_cap_stat : capStat forkExec = 2 := by decide
theorem chain_fork_same_visible_language : langOf chainExec = langOf forkExec := by decide
theorem chain_monitor_trace : monitorTrace chainExec = [0, 0, 1] := by decide
theorem fork_monitor_trace : monitorTrace forkExec = [0, 0, 1] := by decide
theorem chain_fork_same_trace : monitorTrace chainExec = monitorTrace forkExec := by decide

theorem chain_repair_via_protocol : repairMax (protocolRecords chainExec) = capStat chainExec := by decide
theorem fork_repair_via_protocol : repairMax (protocolRecords forkExec) = capStat forkExec := by decide

/-- General operational obstruction: deterministic monitors of local traces cannot
separate executions with equal derived trace but distinct reference statistics. -/
theorem anonymous_monitor_impossible
    {T : Type*} (tx ty : T) (sx sy : Nat)
    (hTrace : tx = ty) (hDiff : sx ≠ sy) :
    ¬ ∃ M : T → Nat, M tx = sx ∧ M ty = sy := by
  intro h
  rcases h with ⟨M, hx, hy⟩
  rw [hTrace] at hx
  exact hDiff (hx.symm.trans hy)

theorem chain_fork_anonymous_obstruction :
    monitorTrace chainExec = monitorTrace forkExec ∧
    langOf chainExec = langOf forkExec ∧
    capStat chainExec ≠ capStat forkExec ∧
    ¬ ∃ M : List Nat → Nat,
      M (monitorTrace chainExec) = capStat chainExec ∧
      M (monitorTrace forkExec) = capStat forkExec := by
  refine ⟨chain_fork_same_trace, chain_fork_same_visible_language, ?_, ?_⟩
  · rw [chain_cap_stat, fork_cap_stat]; decide
  · exact anonymous_monitor_impossible (monitorTrace chainExec) (monitorTrace forkExec)
      (capStat chainExec) (capStat forkExec) chain_fork_same_trace
      (by rw [chain_cap_stat, fork_cap_stat]; decide)

theorem provenance_repair_correct_witnesses :
    repairMax (protocolRecords chainExec) = capStat chainExec ∧
    repairMax (protocolRecords forkExec) = capStat forkExec :=
  ⟨chain_repair_via_protocol, fork_repair_via_protocol⟩

theorem stage3_operational_summary :
    monitorTrace chainExec = monitorTrace forkExec ∧
    langOf chainExec = langOf forkExec ∧
    capStat chainExec = 1 ∧ capStat forkExec = 2 ∧
    repairMax (protocolRecords chainExec) = 1 ∧
    repairMax (protocolRecords forkExec) = 2 := by
  refine ⟨chain_fork_same_trace, chain_fork_same_visible_language,
    chain_cap_stat, fork_cap_stat, ?_, ?_⟩
  · exact chain_repair_via_protocol.trans chain_cap_stat
  · exact fork_repair_via_protocol.trans fork_cap_stat

end Stage3
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage3.maximal_eq_covers
#print axioms NecessarySpacetime.Stage3.repairMaxRel_eq_cap_covers
#print axioms NecessarySpacetime.Stage3.anonymous_monitor_impossible
#print axioms NecessarySpacetime.Stage3.chain_fork_anonymous_obstruction
#print axioms NecessarySpacetime.Stage3.provenance_repair_correct_witnesses
#print axioms NecessarySpacetime.Stage3.stage3_operational_summary
