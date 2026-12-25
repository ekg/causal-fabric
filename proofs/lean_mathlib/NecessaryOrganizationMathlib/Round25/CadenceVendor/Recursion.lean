import NecessaryOrganizationMathlib.Round25.CadenceVendor.Basic

/-!
# One recursion: the DRes accumulation and its four terminations

This is the kernel of the Computational Embodiment (Eqs. 20-22, the
termination test order, and the DRes state machine), stated as a step
function over a pass oracle whose contracts are the definitional content
the specification's guarantees rest on.
-/

namespace Cadence

/-- Installed constants relevant to the recursion loop (Table 3 subset). -/
structure Env where
  /-- `B_max`: the largest terminal bound the realization represents. -/
  bMax : Nat
  /-- `θ_min`: the criterion floor (Eq. 21). -/
  thetaMin : Int
  /-- `θ_rise`: the criterion the node holds over the rise (saturation). -/
  thetaRise : Int
  /-- `K_s`: the stall window, in passes. -/
  kS : Nat

/-- What the rest of the node supplies to DRes during one pass (Eqs. 20,
21, 25): the separability increment, the urgency pressure, the DEF
missing-arrival flag, and Eq. 25's signed criterion shift. -/
structure PassObs where
  /-- `Σ_{i∈A} ω(π(i)) ς_i(n)` — Eq. 20's per-pass increment. -/
  zetaSum : Int
  /-- `u(n)` — urgency (Eq. 21); `α / r_e(n)`, floored, `≥ 0`. -/
  urgency : Int
  /-- A channel the active prior predicts has produced no arrival beyond
  the prior's own tolerance `μ_τ,i + λ_d σ_τ,i` (DEF condition 1). -/
  missing : Bool
  /-- Eq. 25's `λ_θ · e₆₂₀`: a *signed* criterion shift.  Positive raises
  the criterion — a hostile modulation that `urgency ≥ 0` cannot express. -/
  criterionShift : Int

/-- Working state carried across passes within one recursion. -/
structure RState where
  /-- Passes completed so far in this recursion. -/
  n : Nat
  /-- The integrator `I`. -/
  I : Int
  /-- Consecutive passes whose rise fell below `θ_rise`. -/
  riseLow : Nat

/-- The termination test, in the spec's order: stall, resolution,
deadline, deferral — "the node meets the stall condition first." -/
def termTest (env : Env) (B : Nat) (thetaC : Int) (o : PassObs)
    (riseLow : Nat) (n : Nat) (I : Int) : Option TermType :=
  if riseLow ≥ env.kS then some .STL
  else if I ≥ thetaC then some .RSL
  else if n ≥ B then some .DDL
  else if o.missing && I < thetaC then some .DEF
  else none

/-- One pass of the recursion (pseudocode block "--- DRes: integrate and
test ---").  The state update is independent of which termination fires. -/
def step (env : Env) (B : Nat) (thetaBase : Int) (o : PassObs)
    (st : RState) : RState × Option TermType :=
  (⟨st.n + 1, st.I + o.zetaSum,
     if o.zetaSum < env.thetaRise then st.riseLow + 1 else 0⟩,
   termTest env B (max env.thetaMin (thetaBase + o.criterionShift - o.urgency)) o
     (if o.zetaSum < env.thetaRise then st.riseLow + 1 else 0)
     (st.n + 1) (st.I + o.zetaSum))

/-- Run the recursion under a fuel bound.  `obs m` is the observation
taken during pass `m`.  On termination the run returns the state and
type; otherwise it continues from the state the pass left behind. -/
def run (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs) :
    Nat → RState → RState × Option TermType
  | 0, st => (st, none)
  | k+1, st =>
    if (step env B thetaBase (obs (st.n + 1)) st).2.isSome then
      step env B thetaBase (obs (st.n + 1)) st
    else
      run env B thetaBase obs k (step env B thetaBase (obs (st.n + 1)) st).1

/-! ## The contracts -/

/-- Eq. 9/20 contract: separability is nonnegative, so the integrator
never falls within a recursion. -/
def ZetaNonneg (obs : Nat → PassObs) : Prop :=
  ∀ m, (obs m).zetaSum ≥ 0

/-- Eq. 21 contract: urgency is nonnegative (it only lowers the
criterion, never raises it above `θ_base`). -/
def UrgencyNonneg (obs : Nat → PassObs) : Prop :=
  ∀ m, (obs m).urgency ≥ 0

/-- Eq. 9/20 cap: the per-pass separability increment is bounded by the
admitted count.  This is a **refinement contract** assumed of the
observation stream, not derived here: Eq. 9 puts each `ς_i` on
`[0, 1)` and Eq. 20's width weights satisfy `ω(p) ≤ 1` (the embodiment
`ω(p) = 2^(−(p−1)/w)` starts at 1 and decreases), which makes
`Σ_{i∈A} ω(π(i)) ς_i(n) ≤ |A|` plausible, but the development does not
yet model those per-channel quantities.  Discharging it is
`REFINEMENT.md` R2. -/
def ZetaCap (obs : Nat → PassObs) (nA : Nat) : Prop :=
  ∀ m, (obs m).zetaSum ≤ ((nA : Nat) : Int)

/-! ## Guarantees -/

/-- **Criterion floor.**  The criterion never stands below `θ_min`,
whatever urgency does (Eq. 21). -/
theorem theta_c_ge_min (env : Env) (thetaBase : Int) (o : PassObs) :
    max env.thetaMin (thetaBase + o.criterionShift - o.urgency) ≥ env.thetaMin :=
  le_max_left _ _

/-- **Integrator monotone.**  `I` does not fall within a recursion:
each pass adds a nonnegative separability increment (Eqs. 9, 20). -/
theorem integrator_mono (env : Env) (B : Nat) (thetaBase : Int) (o : PassObs)
    (st : RState) (h : o.zetaSum ≥ 0) :
    (step env B thetaBase o st).1.I ≥ st.I := by
  simp only [step, RState.I]; omega

/-- A pass advances the pass count by exactly one, termination or not. -/
theorem step_n_succ (env : Env) (B : Nat) (thetaBase : Int) (o : PassObs)
    (st : RState) : (step env B thetaBase o st).1.n = st.n + 1 := by
  rfl

/-- If no termination fired, the next pass count is still below the
drawn bound. -/
theorem step_none_lt (env : Env) (B : Nat) (thetaBase : Int) (o : PassObs)
    (st : RState) (h : (step env B thetaBase o st).2 = none) :
    st.n + 1 < B := by
  by_cases h1 : (if o.zetaSum < env.thetaRise then st.riseLow + 1 else 0) ≥ env.kS
  · simp [step, h1, termTest] at h
  by_cases h2 : st.I + o.zetaSum ≥ max env.thetaMin (thetaBase + o.criterionShift - o.urgency)
  · simp [step, h1, h2, termTest] at h
  by_cases h3 : st.n + 1 ≥ B
  · simp [step, h1, h2, h3, termTest] at h
  linarith

/-- **The deadline catches everything by the bound.**  When the pass
count reaches the drawn bound, some termination fires: the deadline
test itself applies, so only a termination earlier in the order
(stall or resolution) can preempt it.  The proof does not need the
deferral branch. -/
theorem step_fires_by_bound (env : Env) (B : Nat) (thetaBase : Int)
    (o : PassObs) (st : RState) (h : st.n + 1 ≥ B) :
    (step env B thetaBase o st).2.isSome := by
  by_cases h1 : (if o.zetaSum < env.thetaRise then st.riseLow + 1 else 0) ≥ env.kS
  · simp [step, h1, termTest]
  by_cases h2 : st.I + o.zetaSum ≥ max env.thetaMin (thetaBase + o.criterionShift - o.urgency)
  · simp [step, h1, h2, termTest]
  simp [step, h1, h2, h, termTest]

/-- Unfold lemma: when the pass did not terminate, the run continues
from the state the pass left behind. -/
theorem run_none (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs)
    (k : Nat) (st : RState)
    (h : (step env B thetaBase (obs (st.n + 1)) st).2 = none) :
    run env B thetaBase obs (k+1) st =
      run env B thetaBase obs k (step env B thetaBase (obs (st.n + 1)) st).1 := by
  simp only [run, h]; simp

/-- Unfold lemma: when the pass terminated with type `t`, the run stops
there. -/
theorem run_some (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs)
    (k : Nat) (st : RState) (t : TermType)
    (h : (step env B thetaBase (obs (st.n + 1)) st).2 = some t) :
    run env B thetaBase obs (k+1) st = step env B thetaBase (obs (st.n + 1)) st := by
  simp only [run, h]; simp

/-- Pass count never runs ahead of the fuel. -/
theorem run_n_le (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs) :
    ∀ fuel st, (run env B thetaBase obs fuel st).1.n ≤ st.n + fuel := by
  intro fuel
  induction fuel with
  | zero => intro st; simp [run]
  | succ k ih =>
    intro st
    have h1 : (step env B thetaBase (obs (st.n + 1)) st).1.n = st.n + 1 :=
      step_n_succ env B thetaBase (obs (st.n + 1)) st
    cases hr : (step env B thetaBase (obs (st.n + 1)) st).2 with
    | none =>
      rw [run_none env B thetaBase obs k st hr]
      have h2 := ih (step env B thetaBase (obs (st.n + 1)) st).1
      omega
    | some t =>
      rw [run_some env B thetaBase obs k st t hr]
      omega

/-- A fuel-exhausted run did not terminate, and executed every pass. -/
theorem run_none_eq (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs) :
    ∀ fuel st, (run env B thetaBase obs fuel st).2 = none →
      (run env B thetaBase obs fuel st).1.n = st.n + fuel := by
  intro fuel
  induction fuel with
  | zero => intro st _; simp [run]
  | succ k ih =>
    intro st h
    cases hr : (step env B thetaBase (obs (st.n + 1)) st).2 with
    | none =>
      rw [run_none env B thetaBase obs k st hr] at h ⊢
      have h1 : (step env B thetaBase (obs (st.n + 1)) st).1.n = st.n + 1 :=
        step_n_succ env B thetaBase (obs (st.n + 1)) st
      have h2 := ih (step env B thetaBase (obs (st.n + 1)) st).1 h
      omega
    | some t =>
      rw [run_some env B thetaBase obs k st t hr] at h
      simp [hr] at h

/-- **The integrator is capped by passes × sources.**  Under the
per-pass cap (`ZetaCap`), a run of `k` passes raises the integrator by
at most `k · nA` — whatever the arrivals do, and whether or not it
fires early. -/
theorem run_I_cap (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs)
    {nA : Nat} (hcap : ZetaCap obs nA) :
    ∀ k (st : RState), (run env B thetaBase obs k st).1.I
      ≤ st.I + ((k : Nat) : Int) * ((nA : Nat) : Int) := by
  intro k
  induction k with
  | zero => intro st; simp [run]
  | succ k ih =>
    intro st
    cases hr : (step env B thetaBase (obs (st.n + 1)) st).2 with
    | none =>
      rw [run_none env B thetaBase obs k st hr]
      have h1 : (step env B thetaBase (obs (st.n + 1)) st).1.I
          = st.I + (obs (st.n + 1)).zetaSum := rfl
      have h2 := ih (step env B thetaBase (obs (st.n + 1)) st).1
      have hz := hcap (st.n + 1)
      have hcast : ((k + 1 : Nat) : Int) * ((nA : Nat) : Int)
          = ((k : Nat) : Int) * ((nA : Nat) : Int) + ((nA : Nat) : Int) := by
        push_cast
        ring
      omega
    | some t =>
      rw [run_some env B thetaBase obs k st t hr]
      have hz := hcap (st.n + 1)
      have hcast : ((k + 1 : Nat) : Int) * ((nA : Nat) : Int)
          = ((k : Nat) : Int) * ((nA : Nat) : Int) + ((nA : Nat) : Int) := by
        push_cast
        ring
      show st.I + (obs (st.n + 1)).zetaSum
          ≤ st.I + ((k + 1 : Nat) : Int) * ((nA : Nat) : Int)
      have hnn : (0 : Int) ≤ ((k : Nat) : Int) * ((nA : Nat) : Int) := by
        positivity
      omega

/-- **A recursion's peak is capped by the drawn bound times the
admitted count** — the adopted revision's "bounded above by `B_max` times the
admitted count", verified from the per-pass cap: the integrator of a
recursion run under bound `B ≤ B_max` never exceeds `B_max · nA`,
whatever the arrivals do. -/
theorem attempt_peak_le (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs)
    {nA : Nat} (hcap : ZetaCap obs nA) (hB : B ≤ env.bMax) :
    (run env B thetaBase obs B ⟨0, 0, 0⟩).1.I ≤ ((env.bMax * nA : Nat) : Int) := by
  have h0 : (⟨0, 0, 0⟩ : RState).I = 0 := rfl
  have h1 := run_I_cap env B thetaBase obs hcap B ⟨0, 0, 0⟩
  have hmono : ((B : Nat) : Int) * ((nA : Nat) : Int)
      ≤ ((env.bMax : Nat) : Int) * ((nA : Nat) : Int) :=
    Int.mul_le_mul_of_nonneg_right (by omega) (by omega)
  have hcast : ((env.bMax * nA : Nat) : Int)
      = ((env.bMax : Nat) : Int) * ((nA : Nat) : Int) := by
    push_cast
    ring
  omega

/-- **Guarantee (spec, "Non-Determinism and Testing"): every recursion
ends within `B_max` passes.**  Given the draw contract `1 ≤ B ≤ B_max`,
a recursion started at pass 0 terminates by pass `B ≤ B_max`, with no
fairness condition on the rest of the system. -/
theorem run_terminates (env : Env) (B : Nat) (thetaBase : Int)
    (obs : Nat → PassObs) :
    ∀ fuel st, st.n < B → st.n + fuel ≥ B → (run env B thetaBase obs fuel st).2.isSome := by
  intro fuel
  induction fuel with
  | zero => intro st hlt hge; omega
  | succ k ih =>
    intro st hlt hge
    cases hr : (step env B thetaBase (obs (st.n + 1)) st).2 with
    | none =>
      rw [run_none env B thetaBase obs k st hr]
      have hlt' : st.n + 1 < B :=
        step_none_lt env B thetaBase (obs (st.n + 1)) st hr
      have h1 : (step env B thetaBase (obs (st.n + 1)) st).1.n = st.n + 1 :=
        step_n_succ env B thetaBase (obs (st.n + 1)) st
      exact ih (step env B thetaBase (obs (st.n + 1)) st).1 hlt' (by omega)
    | some t =>
      rw [run_some env B thetaBase obs k st t hr]
      simp [hr]

/-- The headline corollary: with the draw contract from Eq. 22
(`1 ≤ B ≤ B_max`), a fresh recursion is over within `B_max` passes. -/
theorem termination_within_bound (env : Env) (thetaBase : Int)
    (obs : Nat → PassObs) (B : Nat) (hB1 : 1 ≤ B) (hB2 : B ≤ env.bMax) :
    (run env B thetaBase obs B ⟨0, 0, 0⟩).2.isSome :=
  run_terminates env B thetaBase obs B ⟨0, 0, 0⟩ hB1 (by omega)

/-! ## Absorbing a constant shift

A constant carried in the criterion base and the same constant carried in
the per-pass `criterionShift` give the same run — this is what lets a
concrete delivery be read as a shift of the base. -/

theorem step_shift_absorb (env : Env) (B : Nat) (thetaBase c : Int) (o o' : PassObs)
    (st : RState) (hz : o'.zetaSum = o.zetaSum) (hm : o'.missing = o.missing)
    (hu : o'.urgency = o.urgency) (hc : o'.criterionShift = o.criterionShift + c) :
    step env B thetaBase o' st = step env B (thetaBase + c) o st := by
  simp only [step, termTest, hz, hm, hu, hc]
  rw [show thetaBase + (o.criterionShift + c) - o.urgency
        = thetaBase + c + o.criterionShift - o.urgency by ring]

theorem run_shift_absorb (env : Env) (B : Nat) (thetaBase c : Int) (o o' : Nat → PassObs)
    (hz : ∀ n, (o' n).zetaSum = (o n).zetaSum) (hm : ∀ n, (o' n).missing = (o n).missing)
    (hu : ∀ n, (o' n).urgency = (o n).urgency)
    (hc : ∀ n, (o' n).criterionShift = (o n).criterionShift + c) :
    ∀ fuel st, run env B thetaBase o' fuel st = run env B (thetaBase + c) o fuel st := by
  intro fuel
  induction fuel with
  | zero => intro st; rfl
  | succ fuel ih =>
      intro st
      have hstep := step_shift_absorb env B thetaBase c (o (st.n + 1)) (o' (st.n + 1)) st
        (hz (st.n + 1)) (hm (st.n + 1)) (hu (st.n + 1)) (hc (st.n + 1))
      simp only [run]
      rw [hstep]
      by_cases h : (step env B (thetaBase + c) (o (st.n + 1)) st).2.isSome
      · simp [h]
      · simp [h, ih]

end Cadence
