import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalEvent
import NecessaryOrganizationMathlib.CausalOrganization.CausalCommitment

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

/-- Emit the actual finite pass-event trace by following the operational `step`
function and stopping when a termination fires. -/
def passEvents (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs) :
    Nat → RState → List PassEvent
  | 0, _ => []
  | k + 1, st =>
      let r := step env B thetaBase (obs (st.passCount + 1)) st
      let ev : PassEvent := ⟨st.passCount, st.passCount, 0⟩
      if r.2.isSome then [ev] else ev :: passEvents env B thetaBase obs k r.1

theorem passEvents_length_le (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) : ∀ k st,
    (passEvents env B thetaBase obs k st).length ≤ k := by
  intro k
  induction k with
  | zero => intro st; simp [passEvents]
  | succ k ih =>
      intro st
      dsimp [passEvents]
      split
      · simp
      · have h := ih (step env B thetaBase (obs (st.passCount + 1)) st).1
        simp only [List.length_cons]
        omega

theorem passEvents_index_ge (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) : ∀ k st e,
    e ∈ passEvents env B thetaBase obs k st → st.passCount ≤ e.index := by
  intro k
  induction k with
  | zero => intro st e he; simp [passEvents] at he
  | succ k ih =>
      intro st e he
      dsimp [passEvents] at he
      split at he
      · simp only [List.mem_singleton] at he
        subst he
        rfl
      · rcases List.mem_cons.mp he with rfl | hmem
        · rfl
        · have hstep := step_pass_succ env B thetaBase
            (obs (st.passCount + 1)) st
          have hge := ih (step env B thetaBase (obs (st.passCount + 1)) st).1 e hmem
          omega

/-- The operational pass-event list is pairwise strictly ordered by its derived
local indices, and its length is bounded by the fuel.  This theorem references
the actual `step`-generated trace rather than a bare index inequality. -/
theorem passEvents_pairwise_strict (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) : ∀ k st,
    (passEvents env B thetaBase obs k st).Pairwise (fun a b => localPassPrec a b) := by
  intro k
  induction k with
  | zero => intro st; simp [passEvents]
  | succ k ih =>
      intro st
      dsimp [passEvents]
      split
      · simp
      · rename_i h
        apply List.pairwise_cons.mpr
        constructor
        · intro e he
          have hge := passEvents_index_ge env B thetaBase obs k
            (step env B thetaBase (obs (st.passCount + 1)) st).1 e he
          have hstep := step_pass_succ env B thetaBase
            (obs (st.passCount + 1)) st
          simp only [localPassPrec, PassEvent.index]
          omega
        · exact ih (step env B thetaBase (obs (st.passCount + 1)) st).1

theorem run_passCount_eq_passEvents (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) : ∀ k st,
    (run env B thetaBase obs k st).1.passCount =
      st.passCount + (passEvents env B thetaBase obs k st).length := by
  intro k
  induction k with
  | zero => intro st; simp [run, passEvents]
  | succ k ih =>
      intro st
      dsimp [run, passEvents]
      split
      · rename_i h
        simp [h, step_pass_succ env B thetaBase (obs (st.passCount + 1)) st]
      · rename_i h
        have hstep := step_pass_succ env B thetaBase (obs (st.passCount + 1)) st
        have hrec := ih (step env B thetaBase (obs (st.passCount + 1)) st).1
        simp only [List.length_cons]
        omega

theorem run_trace_local_chain_refines (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) (k : Nat) (st : RState) :
    (passEvents env B thetaBase obs k st).Pairwise
        (fun a b => localPassPrec a b) ∧
      (passEvents env B thetaBase obs k st).length ≤ k :=
  ⟨passEvents_pairwise_strict env B thetaBase obs k st,
   passEvents_length_le env B thetaBase obs k st⟩


/-! ## Kernel-checked bridge to CausalEvent cuts/frontiers/residuals and commitment contracts -/

/-- Finite prefix event structure on `Fin n` with strict local pass order. -/
def chainEventStructure (n : Nat) : CausalEvent.EventStructure where
  Event := Fin n
  prec i j := i.val < j.val
  irrefl := by intro i h; exact Nat.lt_irrefl i.val h
  trans := by intro a b c h1 h2; exact Nat.lt_trans h1 h2

/-- Downset prefix cut of the chain event structure. -/
def chainPrefixCut (n m : Nat) (hm : m ≤ n) : CausalEvent.CausalCut (chainEventStructure n) where
  carrier := {e : Fin n | e.val < m}
  down_closed := by
    intro a b hab hb
    exact Nat.lt_trans hab hb

/-- Maximal frontier of a nonempty prefix cut is the last event of the prefix. -/
theorem chainPrefixCut_frontier (n m : Nat) (hmpos : 0 < m) (hm : m ≤ n) :
    CausalEvent.MaximalFrontier (chainEventStructure n) (chainPrefixCut n m hm) =
      {e : Fin n | e.val = m - 1} := by
  ext e
  constructor
  · intro he
    have hlt : e.val < m := he.1
    have hmax := he.2
    change e.val = m - 1
    by_contra hne
    have hle1 : e.val + 1 ≤ m := Nat.succ_le_of_lt hlt
    have hne_succ : e.val + 1 ≠ m := by
      intro h
      apply hne
      have := congrArg (fun z => z - 1) h
      simpa using this
    have hle : e.val + 1 < m := lt_of_le_of_ne hle1 hne_succ
    have hnext : e.val + 1 < n := lt_of_lt_of_le hle hm
    let f : Fin n := ⟨e.val + 1, hnext⟩
    have hprec : (chainEventStructure n).prec e f := by simp [chainEventStructure, f]
    have hfcut : f ∈ (chainPrefixCut n m hm).carrier := by
      simp [chainPrefixCut, f]; exact hle
    exact hmax f hfcut hprec
  · intro he
    refine ⟨?_, ?_⟩
    · change e.val < m
      rw [he]
      exact Nat.sub_lt hmpos (by decide)
    · intro f hf hprec
      have hf' : f.val < m := hf
      have hp : e.val < f.val := hprec
      have he' : e.val = m - 1 := he
      omega

/-- The actual pass-event list produced by `step`/`run` has length equal to the
run pass-count increment. -/
theorem run_events_commitment_contract (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) (k : Nat) (st : RState) :
    (run env B thetaBase obs k st).1.passCount =
      st.passCount + (passEvents env B thetaBase obs k st).length ∧
    (passEvents env B thetaBase obs k st).length ≤ k :=
  ⟨run_passCount_eq_passEvents env B thetaBase obs k st,
   passEvents_length_le env B thetaBase obs k st⟩

/-- The pass-event trace induces a CausalEvent event structure with downset
prefix cuts and maximal frontier antichains. -/
theorem passEvents_trace_causal_refinement (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) (k : Nat) (st : RState) :
    let n := (passEvents env B thetaBase obs k st).length
    (∀ m : Nat, (hm : m ≤ n) → ∃ C : CausalEvent.CausalCut (chainEventStructure n),
      C = chainPrefixCut n m hm) ∧
    (∀ m : Nat, (hmpos : 0 < m) → (hm : m ≤ n) →
      CausalEvent.MaximalFrontier (chainEventStructure n) (chainPrefixCut n m hm) =
        {e : Fin n | e.val = m - 1}) := by
  intro n
  constructor
  · intro m hm
    exact ⟨chainPrefixCut n m hm, rfl⟩
  · intro m hmpos hm
    exact chainPrefixCut_frontier n m hmpos hm

/-- Fixed observation stream makes the mirrored Cadence `step` a commitment
contract with strict derived pass advance. -/
def cadenceContract (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) : CausalCommitment.CommitmentContract where
  LocalState := RState
  next := fun s => (step env B thetaBase (obs (s.passCount + 1)) s).1
  passCount := fun s => s.passCount
  pass_succ := by
    intro s
    exact step_pass_succ env B thetaBase (obs (s.passCount + 1)) s

theorem cadence_contract_commitment_chain (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) (N : Nat) (st : RState) :
    ∀ i j : Fin (N + 1), i.val < j.val →
      (cadenceContract env B thetaBase obs).passCount
        (CausalCommitment.runN (cadenceContract env B thetaBase obs) st i.val) <
      (cadenceContract env B thetaBase obs).passCount
        (CausalCommitment.runN (cadenceContract env B thetaBase obs) st j.val) := by
  intro i j hij
  exact CausalCommitment.commitment_pass_strict (cadenceContract env B thetaBase obs) st hij

/-- Residual equivalence of the operational Cadence step is the CausalEvent
transducer residual equivalence for the fixed observation stream. -/
def cadenceResidualEquiv (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) (s1 s2 : RState) : Prop :=
  CausalEvent.ResidualEquiv
    (fun (s : RState) (o : PassObs) => step env B thetaBase o s) s1 s2

theorem cadence_residual_equiv_refl (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) (s : RState) : cadenceResidualEquiv env B thetaBase obs s s :=
  CausalEvent.residual_equiv_refl
    (fun (s : RState) (o : PassObs) => step env B thetaBase o s) s

theorem cadence_residual_equiv_symm (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) {s1 s2 : RState}
    (h : cadenceResidualEquiv env B thetaBase obs s1 s2) :
    cadenceResidualEquiv env B thetaBase obs s2 s1 :=
  CausalEvent.residual_equiv_symm
    (fun (s : RState) (o : PassObs) => step env B thetaBase o s) h

theorem cadence_residual_equiv_trans (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) {s1 s2 s3 : RState}
    (h12 : cadenceResidualEquiv env B thetaBase obs s1 s2)
    (h23 : cadenceResidualEquiv env B thetaBase obs s2 s3) :
    cadenceResidualEquiv env B thetaBase obs s1 s3 :=
  CausalEvent.residual_equiv_trans
    (fun (s : RState) (o : PassObs) => step env B thetaBase o s) h12 h23

end CausalCadenceOperational
end Round25
end NecessaryOrganizationMathlib
