import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalCommitment

/-!
# Cadence ↔ causal-fabric bridge and asynchronous compatibility

This module records the audited interface between Cadence's local-recursion
semantics and the causal-fabric event layer:

* `CadenceNodeModel` has local state, a local pass counter and a step that
  strictly advances the pass count; there is no global time field or time
  argument in the local transition.
* `CadenceNodeModel.eventOrder` gives the finite path causal order induced by
  local passes.
* Messages are ordered by send before receive (`MessageFlow`), excluding causal
  reversal; asynchronous compatibility is a declared message-flow family.
* A synchronous layering of the path recovers a linear extension coordinate
  without acquiring a primitive global clock.

The Cadence repository snapshot and source hashes are audited independently by
the Python reconciliation lane; this Lean interface is the verified logical
contract extracted from the audited `Recursion`/`Now`/`Arrow`/`TwoNode` layer.
-/

namespace NecessaryOrganizationMathlib
namespace CausalCadenceBridge

open NecessaryOrganizationMathlib.CausalEvent
open NecessaryOrganizationMathlib.CausalSpatial
open NecessaryOrganizationMathlib.CausalCommitment

universe u

/-- Clockless local node contract matching Cadence's local recursion present:
there is a derived `passCount` and a step with no global time parameter. -/
structure CadenceNodeModel where
  LocalState : Type u
  step : LocalState → LocalState
  passCount : LocalState → Nat
  pass_succ : ∀ s, passCount (step s) = passCount s + 1

def CadenceNodeModel.toContract (C : CadenceNodeModel) : CommitmentContract where
  LocalState := C.LocalState
  next := C.step
  passCount := C.passCount
  pass_succ := C.pass_succ

theorem cadence_node_pass_advances (C : CadenceNodeModel) (s : C.LocalState) :
    C.passCount (C.step s) = C.passCount s + 1 :=
  C.pass_succ s

theorem cadence_iterated_pass (C : CadenceNodeModel) (s : C.LocalState) (n : Nat) :
    C.passCount (runN C.toContract s n) = C.passCount s + n :=
  runN_passCount C.toContract s n

/-- The local event order induced by a Cadence-style node is a strict path
causal order; no global clock is used. -/
def cadenceEventOrder (N : Nat) : EventStructure := pathEventStructure N

theorem cadence_event_order_irrefl (N : Nat) (i : Fin (N + 1)) :
    ¬ (cadenceEventOrder N).prec i i :=
  (cadenceEventOrder N).irrefl i

/-- A declared asynchronous message flow has a send event causally preceding
its receive event; causal reversal is excluded by strict partiality. -/
structure MessageFlow (S : EventStructure) where
  send : S.Event
  recv : S.Event
  causal : S.prec send recv

theorem message_flow_not_reversed {S : EventStructure} (m : MessageFlow S) :
    ¬ S.prec m.recv m.send := by
  intro hrev
  exact S.irrefl m.send (S.trans m.send m.recv m.send m.causal hrev)

/-- Asynchronous compatibility of a finite network is a family of message
flows over one shared causal event structure. -/
structure AsyncCompatibility (S : EventStructure) where
  flows : List (MessageFlow S)

theorem async_message_reach {S : EventStructure} (A : AsyncCompatibility S)
    {m : MessageFlow S} (hm : m ∈ A.flows) : S.reach m.send m.recv :=
  reach_of_prec S m.causal

/-- Explicit rank layering of a finite path recovers a synchronous coordinate. -/
def pathLayering (N : Nat) : Layering (pathEventStructure N) where
  level := fun i => i.val
  strict := by
    intro a b h
    exact h

theorem path_layering_strict_order (N : Nat) {a b : Fin (N + 1)}
    (h : (pathEventStructure N).prec a b) :
    (pathLayering N).level a < (pathLayering N).level b :=
  (pathLayering N).strict h

theorem path_layering_same_level_implies_eq (N : Nat) {a b : Fin (N + 1)}
    (h : (pathLayering N).level a = (pathLayering N).level b) : a = b := by
  exact Fin.ext h

end CausalCadenceBridge
end NecessaryOrganizationMathlib
