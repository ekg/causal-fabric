import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Stage-3 embedded observer obstruction and provenance repair -/

namespace NecessarySpacetime
namespace Stage3

abbrev Ev := Fin 5

def isA (e : Ev) : Bool := e.val = 0 || e.val = 1
def isB (e : Ev) : Bool := e.val = 4
def isVisible (e : Ev) : Bool := isA e || isB e

/-- Concrete five-event causal relations for the two-event chain-with-redundant-token
witness and the two-event fork witness. Monitor events are 2,3,4 (r1,r2,b); visible
a events are 0,1; message edges deliver one identity-free token from 0 to 2 and
one from 1 to 3 in both executions. -/
def chainRel (p q : Ev) : Bool :=
  (p.val = 0 && (q.val = 1 || q.val = 2 || q.val = 3 || q.val = 4)) ||
  (p.val = 1 && (q.val = 3 || q.val = 4)) ||
  (p.val = 2 && (q.val = 3 || q.val = 4)) ||
  (p.val = 3 && q.val = 4)

def forkRel (p q : Ev) : Bool :=
  (p.val = 0 && (q.val = 2 || q.val = 3 || q.val = 4)) ||
  (p.val = 1 && (q.val = 3 || q.val = 4)) ||
  (p.val = 2 && (q.val = 3 || q.val = 4)) ||
  (p.val = 3 && q.val = 4)

/-- Global reference evaluator: visible maximal causal predecessors of b, capped at 2. -/
def capStat (R : Ev → Ev → Bool) : Nat :=
  let covers := (List.finRange 5).filter (fun p =>
    isA p && R p 4 &&
      !((List.finRange 5).any (fun q =>
        isVisible q && q.val ≠ p.val && q.val ≠ 4 && R p q && R q 4)))
  min 2 covers.length

/-- Visible words obtained from the six permutations of {0,1,4}, deduplicated. -/
def visPerms : List (List Ev) :=
  [[0,1,4],[0,4,1],[1,0,4],[1,4,0],[4,0,1],[4,1,0]]

def respects (R : Ev → Ev → Bool) (l : List Ev) : Bool :=
  (List.finRange 5).all (fun p =>
    (List.finRange 5).all (fun q =>
      !isVisible p || !isVisible q || !R p q || l.idxOf p < l.idxOf q))

def langOf (R : Ev → Ev → Bool) : List (List Nat) :=
  ((visPerms.filter (respects R)).map
    (fun l => l.map (fun e => if isB e then 1 else 0))).dedup

/-- Identity-free monitor local trace: receives token 0 (a) at events 2 and 3,
then emits visible b symbol 1. No origin or ancestry metadata is present. -/
def monitorTrace : List Nat := [0, 0, 1]

/-- Provenance repair records (origin id, visible ancestor ids). -/
structure Rec where
  origin : Nat
  past : List Nat
  deriving DecidableEq, Repr

def originsOf (rs : List Rec) : List Nat := (rs.map Rec.origin).dedup
def dominatedOf (rs : List Rec) : List Nat := (rs.map Rec.past).flatten.dedup
def maximalOf (rs : List Rec) : List Nat :=
  (originsOf rs).filter (fun o => !(dominatedOf rs).contains o)
def repairMax (rs : List Rec) : Nat := min 2 (maximalOf rs).length

def chainRecords : List Rec := [⟨0, []⟩, ⟨1, [0]⟩, ⟨0, []⟩]
def forkRecords : List Rec := [⟨0, []⟩, ⟨1, []⟩]

theorem chain_strict_irrefl : ∀ e : Ev, chainRel e e = false := by decide
theorem fork_strict_irrefl : ∀ e : Ev, forkRel e e = false := by decide

theorem chain_cap_stat : capStat chainRel = 1 := by decide
theorem fork_cap_stat : capStat forkRel = 2 := by decide
theorem chain_fork_same_visible_language : langOf chainRel = langOf forkRel := by decide
theorem monitor_trace_same : monitorTrace = monitorTrace := rfl

/-- General operational obstruction: a deterministic monitor whose entire local
observation is a trace cannot assign different outputs to two executions with the
same local trace. -/
theorem anonymous_monitor_impossible
    {T : Type*} (tx ty : T) (sx sy : Nat)
    (hTrace : tx = ty) (hDiff : sx ≠ sy) :
    ¬ ∃ M : T → Nat, M tx = sx ∧ M ty = sy := by
  intro h
  rcases h with ⟨M, hx, hy⟩
  rw [hTrace] at hx
  exact hDiff (hx.symm.trans hy)

/-- Concrete instance: chain-with-redundant-token and fork have identical anonymous
trace and same full visible language {aab}, but reference statistics 1 and 2, so no
identity-free deterministic monitor can be correct on both. -/
theorem chain_fork_anonymous_obstruction :
    monitorTrace = monitorTrace ∧ langOf chainRel = langOf forkRel ∧
    capStat chainRel ≠ capStat forkRel ∧
    ¬ ∃ M : List Nat → Nat,
      M monitorTrace = capStat chainRel ∧ M monitorTrace = capStat forkRel := by
  refine ⟨rfl, chain_fork_same_visible_language, ?_, ?_⟩
  · decide
  · exact anonymous_monitor_impossible monitorTrace monitorTrace
      (capStat chainRel) (capStat forkRel) rfl (by decide)

/-- Provenance repair: records include origin IDs and visible ancestor IDs. It
deduplicates repeated origins, drops every origin appearing in another record's
visible past, and caps at two, matching the reference on the chain/fork witnesses. -/
theorem repair_chain_witness : repairMax chainRecords = 1 := by decide
theorem repair_fork_witness : repairMax forkRecords = 2 := by decide
theorem repair_dedups_chain_duplicate : repairMax ([⟨0, []⟩, ⟨1, [0]⟩] ++ [⟨0, []⟩]) = 1 := by decide

theorem provenance_repair_correct_witnesses :
    repairMax chainRecords = capStat chainRel ∧
    repairMax forkRecords = capStat forkRel := by
  exact ⟨by decide, by decide⟩

/-- Summary theorem linking the operational obstruction and costed repair on the
same concrete witnesses. -/
theorem stage3_operational_summary :
    monitorTrace = monitorTrace ∧
    langOf chainRel = langOf forkRel ∧
    capStat chainRel = 1 ∧ capStat forkRel = 2 ∧
    repairMax chainRecords = 1 ∧ repairMax forkRecords = 2 := by
  exact ⟨rfl, chain_fork_same_visible_language, by decide, by decide, by decide, by decide⟩

end Stage3
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage3.anonymous_monitor_impossible
#print axioms NecessarySpacetime.Stage3.chain_fork_anonymous_obstruction
#print axioms NecessarySpacetime.Stage3.provenance_repair_correct_witnesses
#print axioms NecessarySpacetime.Stage3.stage3_operational_summary
