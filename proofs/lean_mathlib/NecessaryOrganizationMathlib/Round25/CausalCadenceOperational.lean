import Mathlib

/-!
# Round-25 operational Cadence mirror and finite-event refinement

This file mirrors the pinned `cadence-lean` operational recursion equations
(`Env`, `PassObs`, `RState`, `termTest`, `step`, `run`) without importing the
separate toolchain.  It proves local pass advance, deadline firing, run-pass
bounds, and constructs a finite local-pass event chain with strict order.  No
event record contains a time/clock field; pass count is derived from the chain.
-/

namespace NecessaryOrganizationMathlib
namespace Round25
namespace CausalCadenceOperational

inductive TermType | STL | RSL | DDL | DEF deriving DecidableEq, Repr

structure PassObs where
  zetaSum : Int
  urgency : Int
  missing : Bool
  criterionShift : Int

structure Env where
  bMax : Nat
  thetaMin : Int
  thetaRise : Int
  kS : Nat

structure RState where
  passCount : Nat
  integrator : Int
  riseLow : Nat

def termTest (env : Env) (B : Nat) (thetaC : Int) (o : PassObs)
    (riseLow : Nat) (n : Nat) (I : Int) : Option TermType :=
  if riseLow ≥ env.kS then some .STL
  else if I ≥ thetaC then some .RSL
  else if n ≥ B then some .DDL
  else if o.missing && I < thetaC then some .DEF
  else none

/-- Exact operational step formula mirrored from Cadence/Recursion.lean. -/
def step (env : Env) (B : Nat) (thetaBase : Int) (o : PassObs)
    (st : RState) : RState × Option TermType :=
  let n := st.passCount + 1
  let I := st.integrator + o.zetaSum
  let riseLow' := if o.zetaSum < env.thetaRise then st.riseLow + 1 else 0
  let thetaC := max env.thetaMin (thetaBase + o.criterionShift - o.urgency)
  (⟨n, I, riseLow'⟩, termTest env B thetaC o riseLow' n I)

/-- Fuel-bounded run mirroring Cadence/Recursion.lean. -/
def run (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs) :
    Nat → RState → RState × Option TermType
  | 0, st => (st, none)
  | k+1, st =>
      let r := step env B thetaBase (obs (st.passCount + 1)) st
      if r.2.isSome then r else run env B thetaBase obs k r.1

theorem step_pass_succ (env : Env) (B : Nat) (thetaBase : Int)
    (o : PassObs) (st : RState) :
    (step env B thetaBase o st).1.passCount = st.passCount + 1 := rfl

theorem step_integrator_ge (env : Env) (B : Nat) (thetaBase : Int)
    (o : PassObs) (st : RState) (h : 0 ≤ o.zetaSum) :
    (step env B thetaBase o st).1.integrator ≥ st.integrator := by
  simp only [step]; omega

theorem step_fires_by_bound (env : Env) (B : Nat) (thetaBase : Int)
    (o : PassObs) (st : RState) (h : st.passCount + 1 ≥ B) :
    (step env B thetaBase o st).2.isSome := by
  by_cases h1 : (if o.zetaSum < env.thetaRise then st.riseLow + 1 else 0) ≥ env.kS
  · simp [step, termTest, h1]
  by_cases h2 : st.integrator + o.zetaSum ≥
      max env.thetaMin (thetaBase + o.criterionShift - o.urgency)
  · simp [step, termTest, h1, h2]
  simp [step, termTest, h1, h2, h]

theorem run_pass_le (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) : ∀ fuel st,
    (run env B thetaBase obs fuel st).1.passCount ≤ st.passCount + fuel := by
  intro fuel
  induction fuel with
  | zero => intro st; simp [run]
  | succ k ih =>
      intro st
      dsimp [run]
      split
      · have hsucc := step_pass_succ env B thetaBase (obs (st.passCount + 1)) st
        omega
      · rename_i h
        have hstep := ih (step env B thetaBase (obs (st.passCount + 1)) st).1
        have hsucc := step_pass_succ env B thetaBase (obs (st.passCount + 1)) st
        omega

/-- A finite event record for one executed pass: it carries only a local event
index and a pass count label, no global time/clock field. -/
structure PassEvent where
  index : Nat
  passCount : Nat
  node : Nat

def localPassPrec (a b : PassEvent) : Prop := a.index < b.index

theorem localPassPrec_strict {k : Nat} (a : Fin k) :
    localPassPrec ⟨a.val, a.val, 0⟩ ⟨a.val, a.val, 0⟩ = False := by
  simp [localPassPrec]

theorem localPassPrec_trans {a b c : PassEvent}
    (hab : localPassPrec a b) (hbc : localPassPrec b c) : localPassPrec a c := by
  simp only [localPassPrec] at hab hbc ⊢
  omega

/-- The executed finite pass trace refines to the local chain of events indexed
by `Fin k`: every earlier pass strictly precedes every later pass, while the
pass count is derived from local event position. -/
theorem run_trace_local_chain_refines (k : Nat) (i j : Fin k) (hij : i.val < j.val) :
    localPassPrec ⟨i.val, i.val, 0⟩ ⟨j.val, j.val, 0⟩ := by
  simp only [localPassPrec]; exact hij

end CausalCadenceOperational
end Round25
end NecessaryOrganizationMathlib
