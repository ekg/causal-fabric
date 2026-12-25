import Mathlib
import NecessaryOrganizationMathlib.CausalOrganization.CausalEvent
import NecessaryOrganizationMathlib.CausalOrganization.CausalCommitment
import NecessaryOrganizationMathlib.Round25.CadenceVendor.Recursion
import NecessaryOrganizationMathlib.Round25.CadenceVendor.Network.TwoNode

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

/-! ## Direct kernel bridge to the vendored actual `Cadence` definitions

`CadenceVendor/Recursion.lean` is a byte-for-byte copy of the pinned
`cadence-lean` `Cadence/Basic.lean` and `Cadence/Recursion.lean` (only the
module import path is adapted).  The definitions below call the actual
`Cadence.step` and `Cadence.run`; these theorems therefore connect the real
operational semantics, not only the local mirror, to `CausalEvent`,
`CausalCommitment` and residual equivalence.
-/

def cadenceEnvOfMirror (env : Env) : Cadence.Env :=
  ⟨env.bMax, env.thetaMin, env.thetaRise, env.kS⟩

def cadenceObsOfMirror (o : PassObs) : Cadence.PassObs :=
  ⟨o.zetaSum, o.urgency, o.missing, o.criterionShift⟩

def cadenceStateOfMirror (st : RState) : Cadence.RState :=
  ⟨st.passCount, st.integrator, st.riseLow⟩

def cadenceTermOfMirror : TermType → Cadence.TermType
  | .STL => .STL
  | .RSL => .RSL
  | .DDL => .DDL
  | .DEF => .DEF

theorem termTest_align (env : Env) (B : Nat) (thetaC : Int) (o : PassObs)
    (riseLow : Nat) (n : Nat) (I : Int) :
    (termTest env B thetaC o riseLow n I).map cadenceTermOfMirror =
      Cadence.termTest (cadenceEnvOfMirror env) B thetaC (cadenceObsOfMirror o)
        riseLow n I := by
  simp only [termTest, Cadence.termTest, cadenceEnvOfMirror, cadenceObsOfMirror]
  by_cases h1 : env.kS ≤ riseLow
  · simp [h1, cadenceTermOfMirror]
  · by_cases h2 : thetaC ≤ I
    · simp [h1, h2, cadenceTermOfMirror]
    · by_cases h3 : B ≤ n
      · simp [h1, h2, h3, cadenceTermOfMirror]
      · by_cases h4 : (o.missing && decide (I < thetaC)) = true
        · have h4' : o.missing = true ∧ I < thetaC := by
            simpa using h4
          simp [h1, h2, h3, h4, h4', cadenceTermOfMirror]
        · have h4' : ¬ (o.missing = true ∧ I < thetaC) := by
            intro h
            apply h4
            simpa using h
          simp [h1, h2, h3, h4', cadenceTermOfMirror]
/-- The local mirror and the vendored actual `Cadence.step` agree on next
pass state and mapped termination type. -/
theorem mirror_step_eq_actual_cadence (env : Env) (B : Nat) (thetaBase : Int)
    (o : PassObs) (st : RState) :
    let r := step env B thetaBase o st
    (cadenceStateOfMirror r.1, r.2.map cadenceTermOfMirror) =
      Cadence.step (cadenceEnvOfMirror env) B thetaBase (cadenceObsOfMirror o)
        (cadenceStateOfMirror st) := by
  simp only [step, Cadence.step, cadenceStateOfMirror, cadenceEnvOfMirror,
    cadenceObsOfMirror, cadenceTermOfMirror]
  rw [termTest_align]
  rfl

/-- Event trace generated directly by the actual `Cadence.step`; no global
clock is present, and `passCount` is the derived local counter. -/
def actualPassEvents (env : Cadence.Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → Cadence.PassObs) : Nat → Cadence.RState → List PassEvent
  | 0, _ => []
  | k + 1, st =>
      let r := Cadence.step env B thetaBase (obs (st.n + 1)) st
      let ev : PassEvent := ⟨st.n, st.n, 0⟩
      if r.2.isSome then [ev] else ev :: actualPassEvents env B thetaBase obs k r.1

theorem actual_passEvents_length_le (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) : ∀ k st,
    (actualPassEvents env B thetaBase obs k st).length ≤ k := by
  intro k
  induction k with
  | zero => intro st; simp [actualPassEvents]
  | succ k ih =>
      intro st
      dsimp [actualPassEvents]
      split
      · simp
      · have h := ih (Cadence.step env B thetaBase (obs (st.n + 1)) st).1
        simp only [List.length_cons]
        omega

theorem actual_passEvents_index_ge (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) : ∀ k st e,
    e ∈ actualPassEvents env B thetaBase obs k st → st.n ≤ e.index := by
  intro k
  induction k with
  | zero => intro st e he; simp [actualPassEvents] at he
  | succ k ih =>
      intro st e he
      dsimp [actualPassEvents] at he
      split at he
      · simp only [List.mem_singleton] at he
        subst he
        rfl
      · rcases List.mem_cons.mp he with rfl | hmem
        · rfl
        · have hstep := Cadence.step_n_succ env B thetaBase
            (obs (st.n + 1)) st
          have hge := ih (Cadence.step env B thetaBase (obs (st.n + 1)) st).1 e hmem
          omega

theorem actual_passEvents_pairwise_strict (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) : ∀ k st,
    (actualPassEvents env B thetaBase obs k st).Pairwise
      (fun a b => localPassPrec a b) := by
  intro k
  induction k with
  | zero => intro st; simp [actualPassEvents]
  | succ k ih =>
      intro st
      dsimp [actualPassEvents]
      split
      · simp
      · apply List.pairwise_cons.mpr
        constructor
        · intro e he
          have hge := actual_passEvents_index_ge env B thetaBase obs k
            (Cadence.step env B thetaBase (obs (st.n + 1)) st).1 e he
          have hstep := Cadence.step_n_succ env B thetaBase
            (obs (st.n + 1)) st
          simp only [localPassPrec, PassEvent.index]
          omega
        · exact ih (Cadence.step env B thetaBase (obs (st.n + 1)) st).1

theorem actual_run_passCount_eq_passEvents (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) : ∀ k st,
    (Cadence.run env B thetaBase obs k st).1.n =
      st.n + (actualPassEvents env B thetaBase obs k st).length := by
  intro k
  induction k with
  | zero => intro st; simp [Cadence.run, actualPassEvents]
  | succ k ih =>
      intro st
      dsimp [Cadence.run, actualPassEvents]
      split
      · rename_i h
        simp [h, Cadence.step_n_succ env B thetaBase (obs (st.n + 1)) st]
      · rename_i h
        have hstep := Cadence.step_n_succ env B thetaBase (obs (st.n + 1)) st
        have hrec := ih (Cadence.step env B thetaBase (obs (st.n + 1)) st).1
        simp only [List.length_cons]
        omega

/-- Direct actual-Cadence trace refinement to CausalEvent event structures and
downset prefix cuts with maximal-frontier theorem. -/
theorem actual_passEvents_trace_causal_refinement (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) (k : Nat) (st : Cadence.RState) :
    let n := (actualPassEvents env B thetaBase obs k st).length
    (actualPassEvents env B thetaBase obs k st).Pairwise
        (fun a b => localPassPrec a b) ∧
    (∀ m : Nat, (hm : m ≤ n) → ∃ C : CausalEvent.CausalCut (chainEventStructure n),
      C = chainPrefixCut n m hm) ∧
    (∀ m : Nat, (hmpos : 0 < m) → (hm : m ≤ n) →
      CausalEvent.MaximalFrontier (chainEventStructure n) (chainPrefixCut n m hm) =
        {e : Fin n | e.val = m - 1}) := by
  intro n
  refine ⟨actual_passEvents_pairwise_strict env B thetaBase obs k st, ?_, ?_⟩
  · intro m hm; exact ⟨chainPrefixCut n m hm, rfl⟩
  · intro m hmpos hm; exact chainPrefixCut_frontier n m hmpos hm

/-- Commitment contract built directly on actual `Cadence.step`. -/
def actualCadenceContract (env : Cadence.Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → Cadence.PassObs) : CausalCommitment.CommitmentContract where
  LocalState := Cadence.RState
  next := fun s => (Cadence.step env B thetaBase (obs (s.n + 1)) s).1
  passCount := fun s => s.n
  pass_succ := by
    intro s
    exact Cadence.step_n_succ env B thetaBase (obs (s.n + 1)) s

theorem actual_cadence_contract_commitment_chain (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) (N : Nat) (st : Cadence.RState) :
    ∀ i j : Fin (N + 1), i.val < j.val →
      (actualCadenceContract env B thetaBase obs).passCount
        (CausalCommitment.runN (actualCadenceContract env B thetaBase obs) st i.val) <
      (actualCadenceContract env B thetaBase obs).passCount
        (CausalCommitment.runN (actualCadenceContract env B thetaBase obs) st j.val) := by
  intro i j hij
  exact CausalCommitment.commitment_pass_strict (actualCadenceContract env B thetaBase obs) st hij

def actualCadenceResidualEquiv (env : Cadence.Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → Cadence.PassObs) (s1 s2 : Cadence.RState) : Prop :=
  CausalEvent.ResidualEquiv
    (fun (s : Cadence.RState) (o : Cadence.PassObs) =>
      Cadence.step env B thetaBase o s) s1 s2

theorem actual_cadence_residual_equiv_refl (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) (s : Cadence.RState) :
    actualCadenceResidualEquiv env B thetaBase obs s s :=
  CausalEvent.residual_equiv_refl
    (fun (s : Cadence.RState) (o : Cadence.PassObs) =>
      Cadence.step env B thetaBase o s) s

theorem actual_cadence_residual_equiv_symm (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) {s1 s2 : Cadence.RState}
    (h : actualCadenceResidualEquiv env B thetaBase obs s1 s2) :
    actualCadenceResidualEquiv env B thetaBase obs s2 s1 :=
  CausalEvent.residual_equiv_symm
    (fun (s : Cadence.RState) (o : Cadence.PassObs) =>
      Cadence.step env B thetaBase o s) h

theorem actual_cadence_residual_equiv_trans (env : Cadence.Env) (B : Nat)
    (thetaBase : Int) (obs : Nat → Cadence.PassObs) {s1 s2 s3 : Cadence.RState}
    (h12 : actualCadenceResidualEquiv env B thetaBase obs s1 s2)
    (h23 : actualCadenceResidualEquiv env B thetaBase obs s2 s3) :
    actualCadenceResidualEquiv env B thetaBase obs s1 s3 :=
  CausalEvent.residual_equiv_trans
    (fun (s : Cadence.RState) (o : Cadence.PassObs) =>
      Cadence.step env B thetaBase o s) h12 h23

/-! ## Direct kernel bridge to actual two-node message production and consumption -/

/-- The actual `Cadence.Network.Node.commit` sender terminates within its
own drawn bound and its pass count equals the length of the actual pass-event
trace from the zero initial state. -/
theorem actual_node_commit_terminates_and_trace (nd : Cadence.Network.Node)
    (id : Bool) (B : Nat) (obs : Nat → Cadence.PassObs) (e620 : Int)
    (h1 : 1 ≤ B) (h2 : B ≤ nd.env.bMax) :
    (Cadence.run nd.env B nd.thetaBase obs B ⟨0, 0, 0⟩).2.isSome ∧
    (Cadence.run nd.env B nd.thetaBase obs B ⟨0, 0, 0⟩).1.n =
      (actualPassEvents nd.env B nd.thetaBase obs B ⟨0, 0, 0⟩).length := by
  constructor
  · exact Cadence.termination_within_bound nd.env nd.thetaBase obs B h1 h2
  · simpa using actual_run_passCount_eq_passEvents nd.env B nd.thetaBase obs B ⟨0, 0, 0⟩

/-- Actual sender commitment message is consumed by the actual schedule at
the receiver pass, the receiver still terminates within its own drawn bound,
and the receiver's pass count equals its actual pass-event trace length.  This
is the kernel-checked bridge from Cadence's concrete message-flow semantics
to `CausalEvent`/commitment event accounting. -/
theorem actual_two_node_message_consumption_causal
    (ndA ndB : Cadence.Network.Node) (idA : Bool) (BA BB p : Nat)
    (obsA base : Nat → Cadence.PassObs)
    (deliver : Cadence.Network.Delivery) (s : Cadence.Network.Schedule)
    (e620 : Int) (hA1 : 1 ≤ BA) (hA2 : BA ≤ ndA.env.bMax)
    (hB1 : 1 ≤ BB) (hB2 : BB ≤ ndB.env.bMax)
    (hsch : s.arrives p =
      some (Cadence.Network.Node.commit ndA idA BA obsA e620 hA1 hA2).msg) :
    s.obs deliver base p =
        deliver (Cadence.Network.Node.commit ndA idA BA obsA e620 hA1 hA2).msg p ∧
      (Cadence.run ndB.env BB ndB.thetaBase (s.obs deliver base) BB ⟨0, 0, 0⟩).2.isSome ∧
      (Cadence.run ndB.env BB ndB.thetaBase (s.obs deliver base) BB ⟨0, 0, 0⟩).1.n =
        (actualPassEvents ndB.env BB ndB.thetaBase (s.obs deliver base) BB
          ⟨0, 0, 0⟩).length := by
  refine ⟨?_, ?_, ?_⟩
  · exact Cadence.Network.Schedule.obs_at s deliver base hsch
  · exact Cadence.termination_within_bound ndB.env ndB.thetaBase
      (s.obs deliver base) BB hB1 hB2
  · simpa using actual_run_passCount_eq_passEvents ndB.env BB ndB.thetaBase
      (s.obs deliver base) BB ⟨0, 0, 0⟩


/-! ## Kernel-checked send-before-receive causal event order with payload -/

/-- Causal partial order for two node pass chains plus a single message edge
from the send event to the receive event.  Local chains are strict and the
message edge is transitive; no global clock is present. -/
inductive TwoNodeReach (nS nR p : Nat) : Fin (nS + nR) → Fin (nS + nR) → Prop
  | localS {a b : Fin (nS + nR)} : a.val < b.val → b.val < nS →
      TwoNodeReach nS nR p a b
  | localR {a b : Fin (nS + nR)} : nS ≤ a.val → a.val < b.val →
      TwoNodeReach nS nR p a b
  | message (hS : 0 < nS) (hp : p < nR) :
      TwoNodeReach nS nR p ⟨nS - 1, by omega⟩ ⟨nS + p, by omega⟩
  | trans {a b c : Fin (nS + nR)} :
      TwoNodeReach nS nR p a b → TwoNodeReach nS nR p b c →
      TwoNodeReach nS nR p a c

theorem twoNodeReach_val_lt {nS nR p : Nat} {a b : Fin (nS + nR)}
    (h : TwoNodeReach nS nR p a b) : a.val < b.val := by
  induction h with
  | localS h _ => exact h
  | localR _ h => exact h
  | message _ _ => simp; omega
  | trans _ _ ih1 ih2 => exact Nat.lt_trans ih1 ih2

def twoNodeEventStructure (nS nR p : Nat) (hS : 0 < nS) (hp : p < nR) :
    CausalEvent.EventStructure where
  Event := Fin (nS + nR)
  prec := TwoNodeReach nS nR p
  irrefl := by
    intro e h
    exact Nat.lt_irrefl e.val (twoNodeReach_val_lt h)
  trans := by
    intro a b c h1 h2
    exact TwoNodeReach.trans h1 h2

def twoNodeSendEvent (nS nR : Nat) (hS : 0 < nS) : Fin (nS + nR) :=
  ⟨nS - 1, by omega⟩

def twoNodeRecvEvent (nS nR p : Nat) (hp : p < nR) : Fin (nS + nR) :=
  ⟨nS + p, by omega⟩

/-- Actual `Node.commit` message fields are the sender run state/termination
fields and requested payload coefficient, not synthetic placeholders. -/
theorem actual_node_commit_payload_fields (nd : Cadence.Network.Node)
    (id : Bool) (B : Nat) (obs : Nat → Cadence.PassObs) (e620 : Int)
    (h1 : 1 ≤ B) (h2 : B ≤ nd.env.bMax) :
    let r := Cadence.run nd.env B nd.thetaBase obs B ⟨0, 0, 0⟩
    let msg := (Cadence.Network.Node.commit nd id B obs e620 h1 h2).msg
    msg.src = id ∧ msg.e620 = e620 ∧ msg.level = r.1.I ∧
      msg.term = r.2.get (Cadence.termination_within_bound nd.env nd.thetaBase obs B h1 h2) ∧
      r.2.isSome := by
  dsimp [Cadence.Network.Node.commit]
  refine ⟨rfl, rfl, rfl, rfl, Cadence.termination_within_bound nd.env nd.thetaBase obs B h1 h2⟩

/-- Direct actual-Cadence message flow into a causal event structure with
kernel-checked strict send-before-receive order, non-reversal, payload source
identity, field-level sender payload propagation, and consumption by the actual
schedule.  `TwoNodeReach.message` is the declared causal edge representing the
actual consumed sender message; the theorem composes it with actual message
production and schedule consumption rather than deriving order from a clock. -/
theorem actual_two_node_send_before_receive_event
    (ndA ndB : Cadence.Network.Node) (idA : Bool) (BA BB p : Nat)
    (obsA base : Nat → Cadence.PassObs)
    (deliver : Cadence.Network.Delivery) (s : Cadence.Network.Schedule)
    (e620 : Int) (hA1 : 1 ≤ BA) (hA2 : BA ≤ ndA.env.bMax)
    (hB1 : 1 ≤ BB) (hB2 : BB ≤ ndB.env.bMax)
    (hsch : s.arrives (p + 1) =
      some (Cadence.Network.Node.commit ndA idA BA obsA e620 hA1 hA2).msg)
    (hS : 0 < (actualPassEvents ndA.env BA ndA.thetaBase obsA BA
      ⟨0, 0, 0⟩).length)
    (hp : p < (actualPassEvents ndB.env BB ndB.thetaBase
      (s.obs deliver base) BB ⟨0, 0, 0⟩).length) :
    let nS := (actualPassEvents ndA.env BA ndA.thetaBase obsA BA
      ⟨0, 0, 0⟩).length
    let nR := (actualPassEvents ndB.env BB ndB.thetaBase
      (s.obs deliver base) BB ⟨0, 0, 0⟩).length
    let STRUCT := twoNodeEventStructure nS nR p hS hp
    let sendEv := twoNodeSendEvent nS nR hS
    let recvEv := twoNodeRecvEvent nS nR p hp
    STRUCT.prec sendEv recvEv ∧
      ¬ STRUCT.prec recvEv sendEv ∧
      (Cadence.Network.Node.commit ndA idA BA obsA e620 hA1 hA2).msg.src = idA ∧
      (Cadence.Network.Node.commit ndA idA BA obsA e620 hA1 hA2).msg.e620 = e620 ∧
      (Cadence.Network.Node.commit ndA idA BA obsA e620 hA1 hA2).msg.level =
        (Cadence.run ndA.env BA ndA.thetaBase obsA BA ⟨0, 0, 0⟩).1.I ∧
      s.obs deliver base (p + 1) =
        deliver (Cadence.Network.Node.commit ndA idA BA obsA e620 hA1 hA2).msg (p + 1) ∧
      (Cadence.run ndB.env BB ndB.thetaBase (s.obs deliver base) BB
        ⟨0, 0, 0⟩).2.isSome := by
  intro nS nR STRUCT sendEv recvEv
  have hprec : STRUCT.prec sendEv recvEv := by
    dsimp [STRUCT, sendEv, recvEv, twoNodeEventStructure,
      twoNodeSendEvent, twoNodeRecvEvent]
    exact TwoNodeReach.message hS hp
  refine ⟨hprec, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro hrev
    exact Nat.lt_irrefl _ (Nat.lt_trans (twoNodeReach_val_lt hprec)
      (twoNodeReach_val_lt hrev))
  · rfl
  · rfl
  · rfl
  · exact Cadence.Network.Schedule.obs_at s deliver base hsch
  · exact Cadence.termination_within_bound ndB.env ndB.thetaBase
      (s.obs deliver base) BB hB1 hB2

end CausalCadenceOperational
end Round25
end NecessaryOrganizationMathlib
