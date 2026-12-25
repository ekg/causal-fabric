import NecessaryOrganizationMathlib.Round25.CadenceVendor.Recursion
import NecessaryOrganizationMathlib.Round25.CadenceVendor.Bound
import NecessaryOrganizationMathlib.Round25.CadenceVendor.Chain
import NecessaryOrganizationMathlib.Round25.CadenceVendor.Interrogation

/-!
# The falsification suite

Ten adversarial tests, each tied to one sentence or equation of the specification
and one machine-checked property.  The suite exists to falsify
architectural claims, not to beautify them.  Numbering follows the
falsification plan:

- **F1** Deferral-chain closure (Element 5, peak-stall rule).
- **F2** No-authority modulation (Between-Scope Traffic, Eq. 25).
- **F3** The deadline/stall race (Eq. 23).
- **F4** Burden-leading-failure (the observables Fable's third question asks for).
- **F5** Decorrelation (Element 5, "variation in the bound is the one remedy").
- **F6** Recruitment scaling (Configuration by Selection, Table 3 note).

Each test is a theorem.  Negative results are witnessed by concrete
executions; positive results re-derive the guarantee they stress.  The
linear-evidence world (`linObs`) is the shared instrument: separability
`s` arrives every pass, so the integrator climbs `s` per pass and the
resolution condition `I ≥ θ_c` becomes an explicit pass count.
-/

namespace Cadence

/-! ## Infrastructure: the linear-evidence world -/

/-- The linear-evidence world: separability `s` arrives every pass,
urgency zero, nothing missing. -/
def linObs (s : Int) : Nat → PassObs := fun _ => ⟨s, 0, false, 0⟩

/-- The pass-count bridge for the linear world: one pass of
separability is one unit of integrator, so a criterion met at pass
`n+1` is starved at pass `n`. -/
theorem lin_starve (s : Int) (n : Nat) (M : Int) (hs : 0 < s)
    (hRSL : s * ((n + 1 : Nat) : Int) < M)
    (h2 : s * ((n : Nat) : Int) + s ≥ M) : False := by
  have hE : s * ((n + 1 : Nat) : Int) = s * ((n : Nat) : Int) + s := by
    rw [Nat.cast_add, Nat.cast_one, Int.mul_add, Int.mul_one]
  exact (Int.not_le).mpr (hE.symm.trans_lt hRSL) h2

theorem lin_step_state (env : Env) (B : Nat) (thetaBase : Int) (s : Int) (n : Nat)
    (htr : env.thetaRise = 0) (hs : 0 < s) :
    (step env B thetaBase (linObs s (n+1)) ⟨n, s * ((n : Nat) : Int), 0⟩).1
      = ⟨n+1, s * ((n + 1 : Nat) : Int), 0⟩ := by
  have hz : ¬ ((linObs s (n+1)).zetaSum < env.thetaRise) := by
    simp only [linObs, htr, Int.not_lt]; omega
  show (⟨(⟨n, s * ((n : Nat) : Int), 0⟩ : RState).n + 1,
      (⟨n, s * ((n : Nat) : Int), 0⟩ : RState).I + (linObs s (n+1)).zetaSum,
      if (linObs s (n+1)).zetaSum < env.thetaRise
        then (⟨n, s * ((n : Nat) : Int), 0⟩ : RState).riseLow + 1 else 0⟩ : RState)
    = ⟨n+1, s * ((n + 1 : Nat) : Int), 0⟩
  rw [if_neg hz]
  have hI : (⟨n, s * ((n : Nat) : Int), 0⟩ : RState).I + (linObs s (n+1)).zetaSum
      = s * ((n + 1 : Nat) : Int) := by
    simp only [linObs]
    rw [Nat.cast_add, Nat.cast_one, Int.mul_add, Int.mul_one]
  rw [hI]

theorem lin_step_none (env : Env) (B : Nat) (thetaBase : Int) (s : Int) (n : Nat)
    (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0) (hs : 0 < s) (hB : n + 1 < B)
    (hRSL : s * ((n + 1 : Nat) : Int) < max env.thetaMin thetaBase) :
    (step env B thetaBase (linObs s (n+1)) ⟨n, s * ((n : Nat) : Int), 0⟩).2 = none := by
  have hz : ¬ (s < 0) := by omega
  by_cases h1 : (if s < 0 then (⟨n, s*n, 0⟩ : RState).riseLow + 1 else 0) ≥ env.kS
  · rw [if_neg hz] at h1
    omega
  by_cases h2 : (⟨n, s*n, 0⟩ : RState).I + (linObs s (n+1)).zetaSum
      ≥ max env.thetaMin (thetaBase + (linObs s (n+1)).criterionShift - (linObs s (n+1)).urgency)
  · simp only [linObs, add_zero, sub_zero] at h2
    exact (lin_starve s n (max env.thetaMin thetaBase) hs hRSL h2).elim
  have hE : s * ((n + 1 : Nat) : Int) = s * ((n : Nat) : Int) + s := by
    rw [Nat.cast_add, Nat.cast_one, Int.mul_add, Int.mul_one]
  have hkS' : env.kS ≠ 0 := by omega
  have hB' : ¬ (B ≤ n + 1) := by omega
  have hRSL' : ¬ ((⟨n, s*n, 0⟩ : RState).I + (linObs s (n+1)).zetaSum
      ≥ max env.thetaMin (thetaBase + (linObs s (n+1)).criterionShift - (linObs s (n+1)).urgency)) := by
    simp only [linObs, add_zero, sub_zero]
    exact (Int.not_le).mpr (hE.symm.trans_lt hRSL)
  simp [step, linObs, htr, hs, hz, hkS', hB', hRSL', termTest]; omega


/-- **The linear-run lemma**: with separability `s` per pass, a run of
fuel `k` from the state at pass `n` fires nothing as long as every pass
up to `n+k` is starved and the bound is not met. -/
theorem lin_run_none (env : Env) (B : Nat) (thetaBase : Int) (s : Int)
    (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0) (hs : 0 < s) :
    ∀ k n, n + k < B →
      (∀ m, m ≤ n + k → s * ((m : Nat) : Int) < max env.thetaMin thetaBase) →
      (run env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩).2 = none := by
  intro k
  induction k with
  | zero => intro n _ _; rfl
  | succ k ih =>
    intro n hn hc
    have hB : n + 1 < B := by omega
    have hRSL : s * ((n + 1 : Nat) : Int) < max env.thetaMin thetaBase :=
      hc (n+1) (by omega)
    have hst := lin_step_state env B thetaBase s n htr hs
    rw [run_none env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩
      (lin_step_none env B thetaBase s n hkS htr hs hB hRSL), hst]
    exact ih (n+1) (by omega) (fun m hm => hc m (by omega))

theorem lin_run_state_of_none (env : Env) (B : Nat) (thetaBase : Int) (s : Int)
    (htr : env.thetaRise = 0) (hs : 0 < s) :
    ∀ k n, (run env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩).2 = none →
      (run env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩).1
        = ⟨n + k, s * ((n + k : Nat) : Int), 0⟩ := by
  intro k
  induction k with
  | zero => intro n _; rfl
  | succ k ih =>
    intro n h
    cases hr : (step env B thetaBase (linObs s (n+1))
        ⟨n, s * ((n : Nat) : Int), 0⟩).2 with
    | none =>
      rw [run_none env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩ hr] at h ⊢
      have hst := lin_step_state env B thetaBase s n htr hs
      rw [hst] at h ⊢
      have h1 := ih (n+1) h
      rw [show ((n + 1 : Nat) + k : Nat) = n + (k + 1) from by omega] at h1
      exact h1
    | some t =>
      rw [run_some env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩ t hr] at h
      simp [hr] at h

/-! ## F2 — no-authority modulation (Eq. 25)

The spec's invariant: broad-to-fine modulation shifts the receiver's
criterion, precedence, and bound distribution *within the receiver's own
ranges*, and carries no authority.  Three tests give the invariant its
exact formal content. -/

/-- **F2a — the floor is modulation-invariant.**  Eq. 25 shifts `θ_base`
by `λ_θ · e₆₂₀` floored at `θ_min`: no modulation input, however hostile,
can push the receiver's criterion below its own floor. -/
theorem F2a_modulation_floored (env : Env) (thetaBase shift u : Int) :
    max env.thetaMin (thetaBase + shift - u) ≥ env.thetaMin :=
  by simpa using theta_c_ge_min env (thetaBase + shift) ⟨0, u, false, 0⟩

/-- **F2b — modulation cannot block.**  Under *any* modulation shift the
recursion still terminates within `B_max` passes: the DDL test consults
the drawn bound, not the criterion.  Commitment is the receiver's own
act; a sender can change when and how easily, never whether. -/
theorem F2b_modulation_cannot_block (env : Env) (thetaBase : Int) (obs : Nat → PassObs)
    (shift : Int) (B : Nat) (hB1 : 1 ≤ B) (hB2 : B ≤ env.bMax) :
    (run env B (thetaBase + shift) obs B ⟨0, 0, 0⟩).2.isSome :=
  termination_within_bound env (thetaBase + shift) obs B hB1 hB2

/-! ## F4 — burden-leading-failure

The observables Fable's third question asks for: passes per commitment
and work per resolution, logged in the observer domain while the node
keeps its own pass-count clock.  The witness: a hostile modulation shift
(`λ_θ · e₆₂₀ = 10`) turns a one-pass resolution into deadlines at the
bound — every recursion still commits, none ever resolves. -/

/-- A pass that meets the criterion resolves.  The evidence at pass
`n+1` is `s · (n+1)`; if that clears the (shifted) criterion, the pass
commits a resolution. -/
theorem lin_step_rsl (env : Env) (B : Nat) (thetaBase : Int) (s : Int) (n : Nat)
    (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0) (hs : 0 < s)
    (hge : s * ((n + 1 : Nat) : Int) ≥ max env.thetaMin thetaBase) :
    (step env B thetaBase (linObs s (n+1)) ⟨n, s * ((n : Nat) : Int), 0⟩).2
      = some .RSL := by
  have hz0 : ¬ ((linObs s (n+1)).zetaSum < env.thetaRise) := by
    simp only [linObs, htr, Int.not_lt]; omega
  have hE : s * ((n + 1 : Nat) : Int) = s * ((n : Nat) : Int) + s := by
    rw [Nat.cast_add, Nat.cast_one, Int.mul_add, Int.mul_one]
  have hRSL' : (⟨n, s * ((n : Nat) : Int), 0⟩ : RState).I + (linObs s (n+1)).zetaSum
      ≥ max env.thetaMin (thetaBase + (linObs s (n+1)).criterionShift - (linObs s (n+1)).urgency) := by
    simp only [linObs, add_zero, sub_zero]
    omega
  rw [step, termTest, if_neg hz0,
      if_neg (show ¬ ((0 : Nat) ≥ env.kS) by omega), if_pos hRSL']

/-- A starved pass at the bound commits a deadline. -/
theorem lin_step_ddl (env : Env) (B : Nat) (thetaBase : Int) (s : Int) (n : Nat)
    (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0) (hs : 0 < s)
    (hge : B ≤ n + 1) (hRSL : s * ((n + 1 : Nat) : Int) < max env.thetaMin thetaBase) :
    (step env B thetaBase (linObs s (n+1)) ⟨n, s * ((n : Nat) : Int), 0⟩).2
      = some .DDL := by
  have hz0 : ¬ ((linObs s (n+1)).zetaSum < env.thetaRise) := by
    simp only [linObs, htr, Int.not_lt]; omega
  have hE : s * ((n + 1 : Nat) : Int) = s * ((n : Nat) : Int) + s := by
    rw [Nat.cast_add, Nat.cast_one, Int.mul_add, Int.mul_one]
  have hRSL' : ¬ ((⟨n, s * ((n : Nat) : Int), 0⟩ : RState).I + (linObs s (n+1)).zetaSum
      ≥ max env.thetaMin (thetaBase + (linObs s (n+1)).criterionShift - (linObs s (n+1)).urgency)) := by
    simp only [linObs, add_zero, sub_zero]
    exact (Int.not_le).mpr (hE.symm.trans_lt hRSL)
  rw [step, termTest, if_neg hz0,
      if_neg (show ¬ ((0 : Nat) ≥ env.kS) by omega), if_neg hRSL',
      if_pos (show (⟨n, s * ((n : Nat) : Int), 0⟩ : RState).n + 1 ≥ B by simp; omega)]

/-- A fully starved recursion: every pass raises the integrator by `s`
and none of them meets the criterion, so the pass count simply walks to
the drawn bound and the last pass commits a deadline. -/
theorem lin_run_ddl_aux (env : Env) (B : Nat) (thetaBase : Int) (s : Int)
    (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0) (hs : 0 < s)
    (hstarve : ∀ m, m ≤ B → s * ((m : Nat) : Int) < max env.thetaMin thetaBase)
    (hB : 1 ≤ B) :
    ∀ k n, n + k = B → n < B →
      (run env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩).2 = some .DDL ∧
      (run env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩).1.n = B := by
  intro k
  induction k with
  | zero => intro n hn hlt; omega
  | succ k ih =>
    intro n hn hlt
    by_cases hlast : k = 0
    · subst hlast
      have hRSLn : s * ((n + 1 : Nat) : Int) < max env.thetaMin thetaBase :=
        hstarve (n+1) (by omega)
      have hr := lin_step_ddl env B thetaBase s n hkS htr hs (by omega) hRSLn
      rw [run_some env B thetaBase (linObs s) 0 ⟨n, s * ((n : Nat) : Int), 0⟩ .DDL hr]
      refine ⟨hr, ?_⟩
      simp only [step]
      omega
    · have hRSLn : s * ((n + 1 : Nat) : Int) < max env.thetaMin thetaBase :=
        hstarve (n+1) (by omega)
      have hltB : n + 1 < B := by omega
      have hnone := lin_step_none env B thetaBase s n hkS htr hs hltB hRSLn
      have hst := lin_step_state env B thetaBase s n htr hs
      rw [run_none env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩ hnone, hst]
      exact ih (n+1) (by omega) (by omega)

/-- The zero-shift world resolves at the first pass: one pass of
evidence meets the criterion. -/
theorem F4_unmodulated_resolves (env : Env) (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0)
    (hθm : env.thetaMin ≤ 1) :
    (run env 5 1 (linObs 1) 1 ⟨0, 0, 0⟩).2 = some .RSL := by
  have hc : max env.thetaMin 1 = 1 := by omega
  have hge : 1 * ((0 + 1 : Nat) : Int) ≥ max env.thetaMin 1 := by
    rw [hc]; omega
  have hr := lin_step_rsl env 5 1 1 0 hkS htr (by omega) hge
  show (run env 5 1 (linObs 1) (0 + 1) ⟨0, 1 * ((0 : Nat) : Int), 0⟩).2 = some .RSL
  rw [run_some env 5 1 (linObs 1) 0 ⟨0, 1 * ((0 : Nat) : Int), 0⟩ .RSL hr]
  exact hr

/-- **The shifted world never resolves**: with the criterion pushed to
11, the evidence (one unit per pass) never meets it within the bound —
every recursion commits a deadline at exactly 5 passes.  Passes per
commitment = 5, resolution rate = 0, completion = 100%: the
burden-before-death signature, logged entirely in the observer domain. -/
theorem F4_modulated_all_deadlines (env : Env) (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0)
    (hθm : env.thetaMin ≤ 11) :
    (run env 5 11 (linObs 1) 5 ⟨0, 0, 0⟩).2 = some .DDL ∧
    (run env 5 11 (linObs 1) 5 ⟨0, 0, 0⟩).1.n = 5 := by
  have hstarve : ∀ m, m ≤ 5 → 1 * ((m : Nat) : Int) < max env.thetaMin 11 := by
    intro m hm; omega
  exact lin_run_ddl_aux env 5 11 1 hkS htr (by omega) hstarve (by omega)
    5 0 (by omega) (by omega)

/-! ## F5 — decorrelation (Element 5)

"Two nodes of similar realization holding the same fixed bound and
meeting similar inputs would commit at the same pass and keep doing so…
Variation in the bound is the one remedy that acts at the cause."  The
suite proves the deterministic core: equal realized bounds commit
deadlines in lockstep, at the drawn bound itself (`run_ddl_pass`), so
distinct draws decorrelate deadline commitments in *any* world
(`F5c`), and the equal-bound pairs are exactly `N` of `N·N`, one in
`N` (`F5d`).  The draw law itself is the named median interface of
`Refinement.Saturation` (R13/C16), outside this deterministic module. -/

/-- **F5a — fixed equal bounds lockstep.**  Two copies of one node, same
world, same drawn bound: both stand at pass `B`.  With fixed bounds the
commitment pass *is* the bound. -/
theorem F5a_lockstep (env : Env) (hkS : 1 ≤ env.kS) (hθm : 0 < env.thetaMin)
    (htr : env.thetaRise = 0) :
    (run env env.bMax 1 zeroObs env.bMax ⟨0, 0, 0⟩).1.n = env.bMax ∧
    (run env env.bMax 1 zeroObs env.bMax ⟨0, 0, 0⟩).1.n = env.bMax :=
  ⟨at_cap_uses_full_budget env hkS hθm htr, at_cap_uses_full_budget env hkS hθm htr⟩

/-- **F5b — distinct fixed bounds fire at distinct passes.**  Assignment
decorrelates. -/
theorem F5b_decorrelate (env : Env) (hkS : 1 ≤ env.kS) (hθm : 0 < env.thetaMin)
    (htr : env.thetaRise = 0) (B1 B2 : Nat) (hne : B1 ≠ B2) :
    (run env B1 1 zeroObs B1 ⟨0, 0, 0⟩).1.n ≠
    (run env B2 1 zeroObs B2 ⟨0, 0, 0⟩).1.n := by
  have hA := zero_run_state env B1 hkS hθm htr B1 0 (by omega)
  have hB := zero_run_state env B2 hkS hθm htr B2 0 (by omega)
  rw [hA, hB]
  simp only
  omega

/-- A step before the bound never commits a deadline: the DDL test
reads the pass count, and below the bound it does not apply. -/
theorem step_ddl_ne_of_lt (env : Env) (B : Nat) (thetaBase : Int) (o : PassObs)
    (st : RState) (hB : st.n + 1 < B) :
    (step env B thetaBase o st).2 ≠ some .DDL := by
  have hB' : ¬ (B ≤ st.n + 1) := by omega
  by_cases h1 : (if o.zetaSum < env.thetaRise then st.riseLow + 1 else 0) ≥ env.kS
  · simp [step, termTest, h1]
  · by_cases h2 : st.I + o.zetaSum ≥ max env.thetaMin (thetaBase + o.criterionShift - o.urgency)
    · simp [step, termTest, h1, h2]
    · by_cases hDEF : (o.missing && (st.I + o.zetaSum < max env.thetaMin (thetaBase + o.criterionShift - o.urgency)))
      · simp [step, termTest, h1, h2, hDEF, hB']
      · simp [step, termTest, h1, h2, hDEF, hB']

/-- **A deadline commits at the drawn bound, exactly, in any world.**
Not only in the zero-evidence world: whenever a recursion ends by
deadline it ends at pass `B`, whatever the arrivals did — the passes
march one at a time and the deadline test is the first that reads the
bound. -/
theorem run_ddl_pass (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs) :
    ∀ k st, st.n < B → (run env B thetaBase obs k st).2 = some .DDL →
      (run env B thetaBase obs k st).1.n = B := by
  intro k
  induction k with
  | zero => intro st _ h; simp [run] at h
  | succ k ih =>
    intro st hlt h
    cases hr : (step env B thetaBase (obs (st.n + 1)) st).2 with
    | none =>
      rw [run_none env B thetaBase obs k st hr] at h ⊢
      have hlt' : (step env B thetaBase (obs (st.n + 1)) st).1.n < B := by
        show st.n + 1 < B
        by_contra hge
        have hfired : (step env B thetaBase (obs (st.n + 1)) st).2.isSome :=
          step_fires_by_bound env B thetaBase (obs (st.n + 1)) st (by omega)
        rw [hr] at hfired
        simp at hfired
      exact ih _ hlt' h
    | some t =>
      cases t with
      | STL =>
        rw [run_some env B thetaBase obs k st .STL hr] at h
        rw [hr] at h
        simp at h
      | RSL =>
        rw [run_some env B thetaBase obs k st .RSL hr] at h
        rw [hr] at h
        simp at h
      | DEF =>
        rw [run_some env B thetaBase obs k st .DEF hr] at h
        rw [hr] at h
        simp at h
      | DDL =>
        rw [run_some env B thetaBase obs k st .DDL hr]
        show st.n + 1 = B
        by_contra hne
        exact (step_ddl_ne_of_lt env B thetaBase (obs (st.n + 1)) st (by omega)) hr

/-- **F5c — distinct bounds decorrelate deadline commitments in any
world.**  Two nodes of like realization meeting like arrivals, both
running to their drawn bounds, commit at distinct passes whenever the
draws differ — not only in the zero-evidence world. -/
theorem F5c_deadline_decorrelate (env : Env) (thetaBase : Int) (obs : Nat → PassObs)
    (B1 B2 : Nat) (hb1 : 1 ≤ B1) (hb2 : 1 ≤ B2) (hne : B1 ≠ B2)
    (h1 : (run env B1 thetaBase obs B1 ⟨0, 0, 0⟩).2 = some .DDL)
    (h2 : (run env B2 thetaBase obs B2 ⟨0, 0, 0⟩).2 = some .DDL) :
    (run env B1 thetaBase obs B1 ⟨0, 0, 0⟩).1.n ≠
    (run env B2 thetaBase obs B2 ⟨0, 0, 0⟩).1.n := by
  have a := run_ddl_pass env B1 thetaBase obs B1 ⟨0, 0, 0⟩
    (by show (0 : Nat) < B1; omega) h1
  have b := run_ddl_pass env B2 thetaBase obs B2 ⟨0, 0, 0⟩
    (by show (0 : Nat) < B2; omega) h2
  rw [a, b]
  omega

/-- **F5d — the lockstep measure.**  Over the `N` possible drawn bounds,
the pairs whose commitments can lockstep at the deadline are exactly
the equal-bound pairs: `N` of `N · N`, one in `N`.  Under any draw law,
a like-realized pair's deadline lockstep is bounded by the collision
probability of the draw; the law itself is the named R13/C16 interface
(`Probability.DrawLaw`, `Refinement.Saturation`), outside this module. -/
theorem F5d_lockstep_fraction (N : Nat) :
    (Finset.univ.filter (fun p : Fin N × Fin N => p.1 = p.2)).card = N ∧
    (Finset.univ : Finset (Fin N × Fin N)).card = N * N := by
  constructor
  · have hdiag : (Finset.univ.filter (fun p : Fin N × Fin N => p.1 = p.2))
        = Finset.image (fun i : Fin N => (i, i)) Finset.univ := by
      ext p
      constructor
      · intro h
        simp only [Finset.mem_filter, Finset.mem_univ] at h
        obtain ⟨_, h2⟩ := h
        simp only [Finset.mem_image]
        refine ⟨p.1, Finset.mem_univ _, ?_⟩
        exact Prod.ext rfl h2
      · intro hmem
        simp only [Finset.mem_image] at hmem
        obtain ⟨i, -, hi⟩ := hmem
        rw [← hi]
        simp [Finset.mem_filter, Finset.mem_univ]
    rw [hdiag]
    have himg : (Finset.image (fun i : Fin N => (i, i)) Finset.univ).card
        = (Finset.univ : Finset (Fin N)).card :=
      Finset.card_image_of_injOn (by
        intro a _ b _ h
        simp only [Prod.mk.injEq] at h
        omega)
    rw [himg, Finset.card_univ, Fintype.card_fin]
  · simp [Fintype.card_prod]

/-! ## F6 — recruitment scaling (Configuration by Selection, Table 3)

"A sensor whose output is a k-th power carries relative noise k times;
recovering the same separability by pooling needs k² the couplings."
The linear instrument separates the two worlds: `k` *independent*
sources deliver `k` units of separability per pass; `k` *correlated*
sources deliver one shared departure — the same per-pass separability
as a single source, and `k` times the pass budget. -/

/-- A run that resolves at pass `M`: every earlier pass starved, pass
`M` meets the criterion. -/
theorem lin_run_rsl_aux (env : Env) (B : Nat) (thetaBase : Int) (s : Int)
    (M : Nat) (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0) (hs : 0 < s)
    (hmeet : s * ((M : Nat) : Int) ≥ max env.thetaMin thetaBase)
    (hstarve : ∀ m, m < M → s * ((m : Nat) : Int) < max env.thetaMin thetaBase)
    (hM : 1 ≤ M) (hMB : M ≤ B) :
    ∀ k n, n + k = M → n < M →
      (run env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩).2 = some .RSL ∧
      (run env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩).1.n = M := by
  intro k
  induction k with
  | zero => intro n hn hlt; omega
  | succ k ih =>
    intro n hn hlt
    by_cases hlast : k = 0
    · subst hlast
      have hge : s * ((n + 1 : Nat) : Int) ≥ max env.thetaMin thetaBase := by
        rw [show (n + 1 : Nat) = M from by omega]; exact hmeet
      have hr := lin_step_rsl env B thetaBase s n hkS htr hs hge
      rw [run_some env B thetaBase (linObs s) 0 ⟨n, s * ((n : Nat) : Int), 0⟩ .RSL hr]
      refine ⟨hr, ?_⟩
      simp only [step]
      omega
    · have hRSLn : s * ((n + 1 : Nat) : Int) < max env.thetaMin thetaBase :=
        hstarve (n+1) (by omega)
      have hltB : n + 1 < B := by omega
      have hnone := lin_step_none env B thetaBase s n hkS htr hs hltB hRSLn
      have hst := lin_step_state env B thetaBase s n htr hs
      rw [run_none env B thetaBase (linObs s) k ⟨n, s * ((n : Nat) : Int), 0⟩ hnone, hst]
      exact ih (n+1) (by omega) (by omega)

/-- **F6a — aggregate separability `k` resolves in one pass.**  With
per-pass separability `k` (the instrument `linObs k`), a criterion of
`k` is met at the first pass.  This is the consequence of an
aggregation assumption, not a derivation of it: the instrument fixes
the per-pass separability and says nothing about how many sources
produced it or whether they were independent. -/
theorem F6a_aggregate_k_one_pass (env : Env) (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0)
    (hθm : env.thetaMin ≤ 3) (k : Nat) (hk : 3 ≤ k) :
    (run env (k+1) ((k : Int)) (linObs ((k : Int))) 1 ⟨0, 0, 0⟩).2 = some .RSL := by
  have hge : ((k : Int)) * ((0 + 1 : Nat) : Int) ≥ max env.thetaMin ((k : Int)) := by omega
  have hr := lin_step_rsl env (k+1) ((k : Int)) ((k : Int)) 0 hkS htr (by omega) hge
  show (run env (k+1) ((k : Int)) (linObs ((k : Int))) (0 + 1)
      ⟨0, ((k : Int)) * ((0 : Nat) : Int), 0⟩).2 = some .RSL
  rw [run_some env (k+1) ((k : Int)) (linObs ((k : Int))) 0
      ⟨0, ((k : Int)) * ((0 : Nat) : Int), 0⟩ .RSL hr]
  exact hr

/-- **F6b — aggregate separability `1` takes `k` passes.**  With
per-pass separability `1` (the instrument `linObs 1`), a criterion of
`k` takes exactly `k` passes.  As in F6a this is the consequence of an
aggregation assumption; the instrument does not formalize a pooling
law.  The gap between the two instruments is what a pooling law would
have to explain. -/
theorem F6b_aggregate_1_k_passes (env : Env) (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0)
    (hθm : env.thetaMin ≤ 3) (k : Nat) (hk : 3 ≤ k) :
    (run env (k+1) k (linObs 1) k ⟨0, 0, 0⟩).2 = some .RSL ∧
    (run env (k+1) k (linObs 1) k ⟨0, 0, 0⟩).1.n = k := by
  have hmeet : 1 * ((k : Nat) : Int) ≥ max env.thetaMin k := by omega
  have hstarve : ∀ m, m < k → 1 * ((m : Nat) : Int) < max env.thetaMin k := by
    intro m hm; omega
  exact lin_run_rsl_aux env (k+1) k 1 k hkS htr (by omega) hmeet hstarve
    (by omega) (by omega) k 0 (by omega) (by omega)

/-! ## F3 — the deadline/stall race (Eq. 23)

Eq. 23 pulls the bound location through several branches; this suite
models the two trouble branches: deadlines pull the location up toward
`μ* = ln(B_max + n_ext)`, the stall pulls it down toward
`ln n_stall`.  (This suite models the two trouble branches only; the
full Eq. 23's other downward branches are modeled in `Cadence/Bound.lean`.)
Under the half-step contraction (`η = scale/2`), one deadline followed
by one stall is a two-step cycle whose drift is computable — and whose
unrounded fixed point is *not* the deadline target. -/

/-- The half-step form of the Eq. 23 contraction: one branch moves the
bound location halfway to its target. -/
def mid (x y : Int) : Int := (x + y) / 2

/-- **F3a — one stall per deadline holds the location.**  The two-step
cycle (deadline aimed at `μ*`, then stall aimed at `S`) does not
descend from `μ` whenever `3μ + 3 ≤ μ* + 2S`.  Solving for equality in
real arithmetic, the cycle's unrounded fixed point is `(μ* + 2S)/3` —
one third of the way from the stall target to the deadline target, not
at `μ*`; the integer theorem is the no-descent condition above. -/
theorem F3a_cycle_no_descend (mu mustar S : Int) (h : 3 * mu + 3 ≤ mustar + 2 * S) :
    mid (mid mu mustar) S ≥ mu := by
  unfold mid
  omega

/-- **F3b — the unrounded fixed point sits at most at the midpoint.**
With the stall target at or below the deadline target,
`(μ* + 2S)/3 ≤ (μ* + S)/2`:
even at parity the valve is strong per firing.  Burden ratchets need
the stall to fire *rarely* or its own target to move — exactly the
cascade's mechanism (the valve fired only after the needle closed). -/
theorem F3b_fixed_point_below_mid (mustar S : Int) (hS : 0 ≤ S) (hle : S ≤ mustar) :
    (mustar + 2 * S) / 3 ≤ (mustar + S) / 2 := by
  omega

/-! ## F1 — the deferral-chain repair (Element 5)

Experiment 5 falsified the literal peak-stall rule: the bounded
oscillating stream `osc` evades it forever (`osc_never_fires`).  The
repair: test the stall on the rise of the *running maximum* of the
peaks instead of the last peak.  The running maximum is monotone by
construction, so the repaired rule needs no monotonicity premise on
the stream, closes under arbitrary bounded oscillation, and keeps the
closure bound of `chain_closes`. -/

/-- The repaired chain state: `rmax` is the running maximum of the
peaks seen so far. -/
structure CStateM where
  /-- Attempts completed so far. -/
  c : Nat
  /-- Running maximum of the peaks. -/
  rmax : Int
  /-- Consecutive attempts whose running maximum rose `< θ_rise`. -/
  lowRuns : Nat

/-- One attempt of the repaired controller. -/
def chainStepM (thetaRise : Int) (kS : Nat) (P : Int) (st : CStateM) :
    CStateM × Bool :=
  (⟨st.c + 1, max st.rmax P,
     if max st.rmax P - st.rmax < thetaRise then st.lowRuns + 1 else 0⟩,
   kS ≤ (if max st.rmax P - st.rmax < thetaRise then st.lowRuns + 1 else 0))

def chainRunM (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    Nat → CStateM → CStateM × Bool
  | 0, st => (st, false)
  | k+1, st =>
    if (chainStepM thetaRise kS (P st.c) st).2 then
      chainStepM thetaRise kS (P st.c) st
    else
      chainRunM thetaRise kS P k (chainStepM thetaRise kS (P st.c) st).1

theorem chainRunM_none (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (k : Nat) (st : CStateM)
    (h : (chainStepM thetaRise kS (P st.c) st).2 = false) :
    chainRunM thetaRise kS P (k+1) st =
      chainRunM thetaRise kS P k (chainStepM thetaRise kS (P st.c) st).1 := by
  simp only [chainRunM, h]; simp

theorem chainRunM_some (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (k : Nat) (st : CStateM)
    (h : (chainStepM thetaRise kS (P st.c) st).2 = true) :
    chainRunM thetaRise kS P (k+1) st = chainStepM thetaRise kS (P st.c) st := by
  simp only [chainRunM, h]; simp

theorem chainRunM_prefix (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    ∀ m n st, m ≤ n → (chainRunM thetaRise kS P n st).2 = false →
      (chainRunM thetaRise kS P m st).2 = false := by
  intro m n st hmn h
  induction n generalizing st m with
  | zero =>
    have hm0 : m = 0 := by omega
    subst hm0
    exact h
  | succ n ih =>
    by_cases hc : (chainStepM thetaRise kS (P st.c) st).2 = true
    · simp only [chainRunM, if_pos hc] at h
      simp [hc] at h
    · simp only [chainRunM, if_neg hc] at h
      cases m with
      | zero => rfl
      | succ m' =>
        by_cases hc2 : (chainStepM thetaRise kS (P st.c) st).2 = true
        · simp only [chainRunM, if_pos hc2]
          exact absurd hc2 hc
        · simp only [chainRunM, if_neg hc2]
          rcases Nat.lt_or_ge m' n with hlt | hge
          · exact ih _ (chainStepM thetaRise kS (P st.c) st).1 (by omega) h
          · have hmn' : m' = n := by omega
            subst hmn'
            exact h

theorem chainRunM_add_survived (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    ∀ a b st, (chainRunM thetaRise kS P a st).2 = false →
      chainRunM thetaRise kS P (a + b) st =
        chainRunM thetaRise kS P b (chainRunM thetaRise kS P a st).1 := by
  intro a
  induction a with
  | zero => intro b st _; simp [chainRunM, Nat.zero_add]
  | succ a ih =>
    intro b st h
    by_cases hc : (chainStepM thetaRise kS (P st.c) st).2 = true
    · simp only [chainRunM, if_pos hc] at h
      simp [hc] at h
    · have hEq : a + 1 + b = (a + b) + 1 := by omega
      rw [hEq]
      simp only [chainRunM, if_neg hc] at h ⊢
      exact ih _ _ h

/-- **The running maximum never falls** — monotone by construction,
exactly what the last-peak rule lacked. -/
theorem chainRunM_rmax_mono (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    ∀ m st, st.rmax ≤ (chainRunM thetaRise kS P m st).1.rmax := by
  intro m
  induction m with
  | zero => intro st; rfl
  | succ k ih =>
    intro st
    by_cases hc : (chainStepM thetaRise kS (P st.c) st).2 = true
    · rw [chainRunM_some thetaRise kS P k st hc]
      show st.rmax ≤ max st.rmax (P st.c)
      exact le_max_left _ _
    · rw [chainRunM_none thetaRise kS P k st
        (by cases hh : (chainStepM thetaRise kS (P st.c) st).2 with
            | true => exact absurd hh hc
            | false => rfl)]
      exact (le_max_left st.rmax (P st.c)).trans (ih _)

theorem chainRunM_rmax_bounded (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (Pmax : Int) (hbnd : ∀ a, P a ≤ Pmax) :
    ∀ m st, st.rmax ≤ Pmax → (chainRunM thetaRise kS P m st).1.rmax ≤ Pmax := by
  intro m
  induction m with
  | zero => intro st h; exact h
  | succ k ih =>
    intro st h
    have hPc : P st.c ≤ Pmax := hbnd st.c
    by_cases hc : (chainStepM thetaRise kS (P st.c) st).2 = true
    · rw [chainRunM_some thetaRise kS P k st hc]
      show max st.rmax (P st.c) ≤ Pmax
      omega
    · rw [chainRunM_none thetaRise kS P k st
        (by cases hh : (chainStepM thetaRise kS (P st.c) st).2 with
            | true => exact absurd hh hc
            | false => rfl)]
      refine ih _ ?_
      show max st.rmax (P st.c) ≤ Pmax
      omega

/-- **The block-lift, with the monotonicity premise dropped.**  If a
window of `m ≥ kS − lowRuns` attempts survives, the running maximum
rose by at least `θ_rise` within it: some attempt was not low, and a
not-low attempt raises the running maximum by `≥ θ_rise`.  The
literal rule needed `block_lifts` a monotone *stream*; the repair gets
the same conclusion from the state alone. -/
theorem survived_lifts (thetaRise : Int) (kS : Nat) (P : Nat → Int) (hθ : 0 < thetaRise) :
    ∀ m st, 1 ≤ kS → st.lowRuns + m ≥ kS → 1 ≤ m →
      (chainRunM thetaRise kS P m st).2 = false →
      st.rmax + thetaRise ≤ (chainRunM thetaRise kS P m st).1.rmax := by
  intro m
  induction m with
  | zero => intro st _ _ hm _; omega
  | succ k ih =>
    intro st hkS hcount hm1 hsurv
    by_cases hc : (chainStepM thetaRise kS (P st.c) st).2 = true
    · simp only [chainRunM, if_pos hc] at hsurv
      simp [hc] at hsurv
    · by_cases hlow : max st.rmax (P st.c) - st.rmax < thetaRise
      · have hst2 : (chainStepM thetaRise kS (P st.c) st).1.rmax
            = max st.rmax (P st.c) := rfl
        have hst3 : (chainStepM thetaRise kS (P st.c) st).1.lowRuns
            = st.lowRuns + 1 := by
          show (if max st.rmax (P st.c) - st.rmax < thetaRise
              then st.lowRuns + 1 else 0) = st.lowRuns + 1
          rw [if_pos hlow]
        rw [chainRunM_none thetaRise kS P k st
          (by cases hh : (chainStepM thetaRise kS (P st.c) st).2 with
              | true => exact absurd hh hc
              | false => rfl)] at hsurv ⊢
        cases Nat.eq_zero_or_pos k with
        | inl hk0 =>
          subst hk0
          exfalso
          exact absurd (by
            show decide (kS ≤ (if max st.rmax (P st.c) - st.rmax < thetaRise
                then st.lowRuns + 1 else 0)) = true
            rw [if_pos hlow]
            exact decide_eq_true (by omega)) hc
        | inr hk1 =>
          have hrec := ih _ hkS (by rw [hst3]; omega) hk1 hsurv
          have hge : st.rmax ≤ (chainStepM thetaRise kS (P st.c) st).1.rmax := by
            rw [hst2]; exact le_max_left _ _
          omega
      · have hjump : st.rmax + thetaRise ≤ max st.rmax (P st.c) := by omega
        rw [chainRunM_none thetaRise kS P k st
          (by cases hh : (chainStepM thetaRise kS (P st.c) st).2 with
              | true => exact absurd hh hc
              | false => rfl)] at hsurv ⊢
        have hmono := chainRunM_rmax_mono thetaRise kS P k
          (chainStepM thetaRise kS (P st.c) st).1
        have hst2 : (chainStepM thetaRise kS (P st.c) st).1.rmax
            = max st.rmax (P st.c) := rfl
        omega

/-- **The pumping lemma.**  Each block of `K_s` surviving attempts
lifts the running maximum by at least `θ_rise`; `j` blocks lift it by
`j · θ_rise`. -/
theorem chainRunM_pumping (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (hθ : 0 < thetaRise) (hkS : 1 ≤ kS) :
    ∀ j st, (chainRunM thetaRise kS P (j * kS) st).2 = false →
      st.rmax + ((j : Nat) : Int) * thetaRise
        ≤ (chainRunM thetaRise kS P (j * kS) st).1.rmax := by
  intro j
  induction j with
  | zero =>
    intro st _
    rw [Nat.zero_mul]
    show st.rmax + ((0 : Nat) : Int) * thetaRise ≤ st.rmax
    omega
  | succ j ih =>
    intro st hsurv
    have hle : j * kS ≤ (j + 1) * kS := by rw [Nat.succ_mul]; omega
    have hpre : (chainRunM thetaRise kS P (j * kS) st).2 = false :=
      chainRunM_prefix thetaRise kS P _ ((j + 1) * kS) st hle hsurv
    have hpump := ih st hpre
    rw [Nat.succ_mul] at hsurv ⊢
    have hcomp := chainRunM_add_survived thetaRise kS P (j * kS) kS st hpre
    rw [hcomp] at hsurv ⊢
    have hlift := survived_lifts thetaRise kS P hθ kS
      (chainRunM thetaRise kS P (j * kS) st).1 hkS (by omega) (by omega) hsurv
    have hcast : ((j + 1 : Nat) : Int) * thetaRise
        = ((j : Nat) : Int) * thetaRise + thetaRise := by
      push_cast
      ring
    rw [hcast]
    omega

/-- **F1c — the repaired rule closes under arbitrary bounded
oscillation.**  With peaks bounded by `P_max`, a chain that has not
closed by attempt `C` has lifted its running maximum by
`(C / K_s) · θ_rise` above its start — so `(C / K_s) · θ_rise ≤
P_max − rmax₀`, and the chain must close within about
`((P_max − rmax₀) / θ_rise + 1) · K_s` attempts.  No monotonicity
premise: `chain_closes`'s silent clause is gone. -/
theorem F1c_repaired_closes (thetaRise : Int) (kS : Nat) (P : Nat → Int) (Pmax : Int)
    (hθ : 0 < thetaRise) (hkS : 1 ≤ kS) (hbnd : ∀ a, P a ≤ Pmax)
    (C : Nat) (st0 : CStateM) (h0 : st0.rmax ≤ Pmax) :
    (chainRunM thetaRise kS P C st0).2 = false →
      ((C / kS : Nat) : Int) * thetaRise ≤ Pmax - st0.rmax := by
  intro h
  have hpre : (chainRunM thetaRise kS P ((C / kS) * kS) st0).2 = false :=
    chainRunM_prefix thetaRise kS P _ C st0 (Nat.div_mul_le_self C kS) h
  have hpump := chainRunM_pumping thetaRise kS P hθ hkS (C / kS) st0 hpre
  have hbound := chainRunM_rmax_bounded thetaRise kS P Pmax hbnd ((C / kS) * kS) st0 h0
  omega

/-- **F1d — the closure with the spec's own bound.**  The per-pass cap
`ζ ≤ |A|` (Eq. 9's `[0,1)` separability, Eq. 20's `ω ≤ 1`) bounds every
attempt's peak by `B_max · |A|` (`attempt_peak_le`) — the adopted revision's
"bounded above by `B_max` times the admitted count" — and `F1c` then
closes every chain within
`((B_max·|A| − P̂_0)/θ_rise + 1) · K_s` attempts.  The peak-stream
hypothesis below is exactly what `attempt_peak_le` discharges when each
attempt's peak is the final integrator of a recursion under the cap. -/
theorem F1d_closes_with_peak_cap (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (bMax nA : Nat) (hθ : 0 < thetaRise) (hkS : 1 ≤ kS)
    (C : Nat) (st0 : CStateM)
    (hP : ∀ a, P a ≤ ((bMax * nA : Nat) : Int))
    (h0 : st0.rmax ≤ ((bMax * nA : Nat) : Int)) :
    (chainRunM thetaRise kS P C st0).2 = false →
      ((C / kS : Nat) : Int) * thetaRise
        ≤ ((bMax * nA : Nat) : Int) - st0.rmax :=
  fun h => F1c_repaired_closes thetaRise kS P _ hθ hkS hP C st0 h0 h

/-- **The spec's pseudocode and the repaired controller are the same
rule.**  The adopted revision's DEF branch tests the low condition as
`I − h.rmax < θ_rise`; `chainStepM` tests
`max h.rmax I − h.rmax < θ_rise`.  With `θ_rise > 0` the two
conditions are equivalent (when `I ≤ h.rmax` both hold, since the
running maximum then does not move), so the adopted pseudocode and the
machine-checked repair coincide. -/
theorem rmax_rise_iff (thetaRise : Int) (r P : Int) (hθ : 0 < thetaRise) :
    (max r P - r < thetaRise) ↔ (P - r < thetaRise) := by
  omega

/-- **F1b — the repaired rule closes the counterexample.**  The
oscillating stream `osc` — bounded, and fatal to the literal rule —
drives the repaired controller's running maximum to `P0 + θ_rise` in
one attempt and then holds it constant; every subsequent rise is zero,
the low counter climbs once per attempt, and the stall fires within
`K_s + 2` attempts. -/
theorem F1b_repaired_fires_osc (thetaRise : Int) (kS : Nat) (P0 : Int)
    (hθ : 0 < thetaRise) (hkS : 2 ≤ kS) :
    (chainRunM thetaRise kS (osc P0 thetaRise) (kS + 2) ⟨0, P0, 0⟩).2 = true := by
  have hinv : ∀ i, 2 + i ≤ kS + 1 →
      (chainRunM thetaRise kS (osc P0 thetaRise) (2 + i) ⟨0, P0, 0⟩).1
        = ⟨2 + i, P0 + thetaRise, i⟩ ∧
      (chainRunM thetaRise kS (osc P0 thetaRise) (2 + i) ⟨0, P0, 0⟩).2 = false := by
    intro i
    induction i with
    | zero =>
      intro _
      have e0 : (chainStepM thetaRise kS (osc P0 thetaRise 0) ⟨0, P0, 0⟩).1
          = ⟨1, P0, 1⟩ := by
        show (⟨1, max P0 (osc P0 thetaRise 0),
            if max P0 (osc P0 thetaRise 0) - P0 < thetaRise then 0 + 1 else 0⟩
            : CStateM) = ⟨1, P0, 1⟩
        rw [osc_even (by omega : (0 : Nat) % 2 = 0),
            max_self, sub_self, if_pos hθ]
      have h0 : (chainStepM thetaRise kS (osc P0 thetaRise 0) ⟨0, P0, 0⟩).2
          = false := by
        show decide (kS ≤ (if max P0 (osc P0 thetaRise 0) - P0 < thetaRise
            then 0 + 1 else 0)) = false
        rw [osc_even (by omega : (0 : Nat) % 2 = 0),
            max_self, sub_self, if_pos hθ]
        exact decide_eq_false_iff_not.mpr (by omega)
      have e1 : (chainStepM thetaRise kS (osc P0 thetaRise 1) ⟨1, P0, 1⟩).1
          = ⟨2, P0 + thetaRise, 0⟩ := by
        show (⟨2, max P0 (osc P0 thetaRise 1),
            if max P0 (osc P0 thetaRise 1) - P0 < thetaRise then 1 + 1 else 0⟩
            : CStateM) = ⟨2, P0 + thetaRise, 0⟩
        rw [osc_odd (by omega : (1 : Nat) % 2 = 1),
            max_eq_right (by omega : P0 ≤ P0 + thetaRise),
            if_neg (by omega : ¬ ((P0 + thetaRise) - P0 < thetaRise))]
      have h1 : (chainStepM thetaRise kS (osc P0 thetaRise 1) ⟨1, P0, 1⟩).2
          = false := by
        show decide (kS ≤ (if max P0 (osc P0 thetaRise 1) - P0 < thetaRise
            then 1 + 1 else 0)) = false
        rw [osc_odd (by omega : (1 : Nat) % 2 = 1),
            max_eq_right (by omega : P0 ≤ P0 + thetaRise),
            if_neg (by omega : ¬ ((P0 + thetaRise) - P0 < thetaRise))]
        exact decide_eq_false_iff_not.mpr (by omega)
      constructor
      · show (chainRunM thetaRise kS (osc P0 thetaRise) 2 ⟨0, P0, 0⟩).1
          = ⟨2, P0 + thetaRise, 0⟩
        rw [chainRunM_none thetaRise kS (osc P0 thetaRise) 1 ⟨0, P0, 0⟩ h0, e0,
            chainRunM_none thetaRise kS (osc P0 thetaRise) 0 ⟨1, P0, 1⟩ h1, e1]
        rfl
      · show (chainRunM thetaRise kS (osc P0 thetaRise) 2 ⟨0, P0, 0⟩).2 = false
        rw [chainRunM_none thetaRise kS (osc P0 thetaRise) 1 ⟨0, P0, 0⟩ h0, e0,
            chainRunM_none thetaRise kS (osc P0 thetaRise) 0 ⟨1, P0, 1⟩ h1, e1]
        rfl
    | succ i ih =>
      intro hcap
      obtain ⟨hstate, hfalse⟩ := ih (by omega)
      have eP : max (P0 + thetaRise) (osc P0 thetaRise (2 + i)) = P0 + thetaRise :=
        max_eq_left (osc_bounded P0 thetaRise (by omega) (2 + i))
      have hstep : (chainStepM thetaRise kS (osc P0 thetaRise (2 + i))
          ⟨2 + i, P0 + thetaRise, i⟩).1
          = ⟨2 + i + 1, P0 + thetaRise, i + 1⟩ := by
        show (⟨2 + i + 1, max (P0 + thetaRise) (osc P0 thetaRise (2 + i)),
            if max (P0 + thetaRise) (osc P0 thetaRise (2 + i))
                - (P0 + thetaRise) < thetaRise then i + 1 else 0⟩
            : CStateM) = ⟨2 + i + 1, P0 + thetaRise, i + 1⟩
        rw [eP, if_pos (by omega)]
      have hbool : (chainStepM thetaRise kS (osc P0 thetaRise (2 + i))
          ⟨2 + i, P0 + thetaRise, i⟩).2 = false := by
        show decide (kS ≤ (if max (P0 + thetaRise) (osc P0 thetaRise (2 + i))
              - (P0 + thetaRise) < thetaRise then i + 1 else 0)) = false
        rw [eP, if_pos (by omega)]
        exact decide_eq_false_iff_not.mpr (by omega)
      constructor
      · show (chainRunM thetaRise kS (osc P0 thetaRise) (2 + i + 1) ⟨0, P0, 0⟩).1
          = ⟨2 + i + 1, P0 + thetaRise, i + 1⟩
        rw [chainRunM_add_survived thetaRise kS (osc P0 thetaRise) (2 + i) 1
            ⟨0, P0, 0⟩ hfalse, hstate,
            chainRunM_none thetaRise kS (osc P0 thetaRise) 0
            ⟨2 + i, P0 + thetaRise, i⟩ hbool, hstep]
        rfl
      · show (chainRunM thetaRise kS (osc P0 thetaRise) (2 + i + 1) ⟨0, P0, 0⟩).2
          = false
        rw [chainRunM_add_survived thetaRise kS (osc P0 thetaRise) (2 + i) 1
            ⟨0, P0, 0⟩ hfalse, hstate,
            chainRunM_none thetaRise kS (osc P0 thetaRise) 0
            ⟨2 + i, P0 + thetaRise, i⟩ hbool, hstep]
        rfl
  have hfuel : 2 + (kS - 1) = kS + 1 := by omega
  have hpair := hinv (kS - 1) (by omega)
  rw [hfuel] at hpair
  obtain ⟨hstate, hfalse⟩ := hpair
  have eP : max (P0 + thetaRise) (osc P0 thetaRise (kS + 1)) = P0 + thetaRise :=
    max_eq_left (osc_bounded P0 thetaRise (by omega) (kS + 1))
  have hbool : (chainStepM thetaRise kS (osc P0 thetaRise (kS + 1))
      ⟨kS + 1, P0 + thetaRise, kS - 1⟩).2 = true := by
    show decide (kS ≤ (if max (P0 + thetaRise) (osc P0 thetaRise (kS + 1))
          - (P0 + thetaRise) < thetaRise then (kS - 1) + 1 else 0)) = true
    rw [eP, if_pos (by omega)]
    exact decide_eq_true (by omega)
  have hcomp := chainRunM_add_survived thetaRise kS (osc P0 thetaRise) (kS + 1) 1
    ⟨0, P0, 0⟩ hfalse
  show (chainRunM thetaRise kS (osc P0 thetaRise) (kS + 1 + 1) ⟨0, P0, 0⟩).2 = true
  rw [hcomp, hstate, chainRunM_some thetaRise kS (osc P0 thetaRise) 0
      ⟨kS + 1, P0 + thetaRise, kS - 1⟩ hbool]
  exact hbool

end Cadence
