import NecessaryOrganizationMathlib.Round25.CadenceVendor.Basic

/-!
# Deferral chains: closure, and what the spec's argument actually needs

Element 5 states: "Across a chain of deferrals naming one channel the
peaks P_c are recorded, and stall is tested on the succession of peaks
by the same rule as on the rise.  The peaks are bounded above by B_max
times the admitted count, and a bounded succession cannot rise by
θ_rise in every window of K_s attempts, so every chain closes."

Formalizing this surfaces two things the prose glosses over:

1. **Read literally, the rule does not close every bounded chain.**
   "The same rule as on the rise" is the pass-level rule: consecutive
   attempts whose peak increment `ΔP_c < θ_rise` for `K_s` consecutive
   attempts fire the stall.  A bounded peak succession can evade it
   forever by oscillating — every other attempt rising by exactly
   `θ_rise`, resetting the low counter, while the peaks stay inside a
   two-attempt band.  We construct this counterexample and prove it
   never fires.

2. **With monotone peaks — the silent-partner case the spec is actually
   describing, where each attempt re-reads the same evidence — closure
   holds with an explicit bound.**  Each block of `K_s` attempts must
   contain an increment of at least `θ_rise`, and a bounded monotone
   succession runs out of room: after `C` attempts,
   `(C / K_s) · θ_rise ≤ P_max − P_0`.

So the spec's guarantee is true under the condition it implicitly
assumes and false as literally stated — a finding, not a defect of the
exercise: this is the kind of gap enablement review exists to find.
-/

namespace Cadence

/-- One deferral-chain attempt: the chain holds the previous peak and a
count of consecutive attempts whose peak increment fell below `θ_rise`.
STL fires at `K_s` consecutive low increments — the pass-level stall
rule applied to the attempt succession. -/
structure CState where
  /-- Attempts completed so far. -/
  c : Nat
  /-- Peak of the previous attempt. -/
  prev : Int
  /-- Consecutive attempts with `ΔP_c < θ_rise`. -/
  lowRuns : Nat

/-- One attempt of the chain controller. -/
def chainStep (thetaRise : Int) (kS : Nat) (P : Int) (st : CState) :
    CState × Bool :=
  (⟨st.c + 1, P, if P - st.prev < thetaRise then st.lowRuns + 1 else 0⟩,
   kS ≤ (if P - st.prev < thetaRise then st.lowRuns + 1 else 0))

/-- The state update of one chain attempt. -/
def chainStep_state (thetaRise : Int) (kS : Nat) (P : Int) (st : CState) :
    (chainStep thetaRise kS P st).1 = ⟨st.c + 1, P,
      if P - st.prev < thetaRise then st.lowRuns + 1 else 0⟩ := rfl

/-- Run the chain over a peak stream `P : Nat → Int` with a fuel bound. -/
def chainRun (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    Nat → CState → CState × Bool
  | 0, st => (st, false)
  | k+1, st =>
    if (chainStep thetaRise kS (P st.c) st).2 then
      chainStep thetaRise kS (P st.c) st
    else
      chainRun thetaRise kS P k (chainStep thetaRise kS (P st.c) st).1

/-- Unfold lemma: when the attempt did not fire, the run continues. -/
theorem chainRun_none (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (k : Nat) (st : CState)
    (h : (chainStep thetaRise kS (P st.c) st).2 = false) :
    chainRun thetaRise kS P (k+1) st =
      chainRun thetaRise kS P k (chainStep thetaRise kS (P st.c) st).1 := by
  simp only [chainRun, h]; simp

/-- Unfold lemma: when the attempt fired, the run stops there. -/
theorem chainRun_some (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (k : Nat) (st : CState)
    (h : (chainStep thetaRise kS (P st.c) st).2 = true) :
    chainRun thetaRise kS P (k+1) st = chainStep thetaRise kS (P st.c) st := by
  simp only [chainRun, h]; simp

/-! ## One-attempt facts -/

/-- A low attempt increments the counter and does not fire (below `K_s`). -/
theorem step_low (thetaRise : Int) (kS : Nat) (P : Int) (st : CState)
    (hΔ : P - st.prev < thetaRise) (hlt : st.lowRuns + 1 < kS) :
    (chainStep thetaRise kS P st).1 = ⟨st.c + 1, P, st.lowRuns + 1⟩ ∧
    (chainStep thetaRise kS P st).2 = false := by
  constructor
  · rw [chainStep_state, if_pos hΔ]
  · have h2 : (chainStep thetaRise kS P st).2
        = decide (kS ≤ (if P - st.prev < thetaRise then st.lowRuns + 1 else 0)) := rfl
    rw [h2, if_pos hΔ]
    exact decide_eq_false_iff_not.mpr (by omega)

/-- A not-low attempt resets the counter and does not fire (K_s ≥ 1). -/
theorem step_notlow (thetaRise : Int) (kS : Nat) (P : Int) (st : CState)
    (hΔ : ¬ (P - st.prev < thetaRise)) (hkS : 1 ≤ kS) :
    (chainStep thetaRise kS P st).1 = ⟨st.c + 1, P, 0⟩ ∧
    (chainStep thetaRise kS P st).2 = false := by
  constructor
  · rw [chainStep_state, if_neg hΔ]
  · have h2 : (chainStep thetaRise kS P st).2
        = decide (kS ≤ (if P - st.prev < thetaRise then st.lowRuns + 1 else 0)) := rfl
    rw [h2, if_neg hΔ]
    exact decide_eq_false_iff_not.mpr (by omega)

/-! ## Shape, prefix, and composition -/

/-- If a longer run does not fire, no shorter prefix fires either. -/
theorem chainRun_prefix (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    ∀ m n st, m ≤ n → (chainRun thetaRise kS P n st).2 = false →
      (chainRun thetaRise kS P m st).2 = false := by
  intro m n st hmn h
  induction n generalizing st m with
  | zero =>
    have hm0 : m = 0 := by omega
    subst hm0
    exact h
  | succ n ih =>
    by_cases hc : (chainStep thetaRise kS (P st.c) st).2 = true
    · simp only [chainRun, if_pos hc] at h
      simp [hc] at h
    · simp only [chainRun, if_neg hc] at h
      cases m with
      | zero => rfl
      | succ m' =>
        by_cases hc2 : (chainStep thetaRise kS (P st.c) st).2 = true
        · simp only [chainRun, if_pos hc2]
          exact absurd hc2 hc
        · simp only [chainRun, if_neg hc2]
          rcases Nat.lt_or_ge m' n with hlt | hge
          · exact ih _ (chainStep thetaRise kS (P st.c) st).1 (by omega) h
          · have hmn' : m' = n := by omega
            subst hmn'
            exact h

/-- While surviving, the chain's state is fully determined by the
stream: after `m` attempts, `c = st.c + m` and `prev = P (st.c + m − 1)`. -/
theorem chainRun_shape (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    ∀ m st, st.prev = P (st.c - 1) → (chainRun thetaRise kS P m st).2 = false →
      (chainRun thetaRise kS P m st).1.c = st.c + m ∧
      (chainRun thetaRise kS P m st).1.prev = P ((st.c + m) - 1) := by
  intro m
  induction m with
  | zero => intro st hp _; simp only [chainRun, Nat.add_zero]; exact ⟨trivial, hp⟩
  | succ k ih =>
    intro st hp h
    by_cases hc : (chainStep thetaRise kS (P st.c) st).2 = true
    · simp only [chainRun, if_pos hc] at h
      simp [hc] at h
    · simp only [chainRun, if_neg hc] at h ⊢
      have hp' : (chainStep thetaRise kS (P st.c) st).1.prev
          = P ((chainStep thetaRise kS (P st.c) st).1.c - 1) := by
        have e1 : (chainStep thetaRise kS (P st.c) st).1.c = st.c + 1 := rfl
        have e2 : (chainStep thetaRise kS (P st.c) st).1.prev = P st.c := rfl
        rw [e2, e1]; simp
      obtain ⟨hc1, hp1⟩ := ih _ hp' h
      have e1 : (chainStep thetaRise kS (P st.c) st).1.c = st.c + 1 := rfl
      refine ⟨by omega, ?_⟩
      rw [hp1, e1]
      congr 1
      omega

/-- Composing runs: if the first `a` attempts did not fire, a run of
`a + b` attempts continues from where the first left off. -/
theorem chainRun_add_survived (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    ∀ a b st, (chainRun thetaRise kS P a st).2 = false →
      chainRun thetaRise kS P (a + b) st =
        chainRun thetaRise kS P b (chainRun thetaRise kS P a st).1 := by
  intro a
  induction a with
  | zero => intro b st _; simp [chainRun, Nat.zero_add]
  | succ a ih =>
    intro b st h
    by_cases hc : (chainStep thetaRise kS (P st.c) st).2 = true
    · simp only [chainRun, if_pos hc] at h
      simp [hc] at h
    · have hEq : a + 1 + b = (a + b) + 1 := by omega
      rw [hEq]
      simp only [chainRun, if_neg hc] at h ⊢
      exact ih _ _ h

/-! ## Closure with monotone bounded peaks -/

/-- If every one of the next `m` attempts has a low increment, the
counter grows by one each attempt, and the stall fires once it reaches
`K_s`. -/
theorem all_low_fires (thetaRise : Int) (kS : Nat) (P : Nat → Int) :
    ∀ m st, st.prev = P (st.c - 1) → 1 ≤ m → st.lowRuns + m ≥ kS →
      (∀ t, t < m → P (st.c + t) - P (st.c + t - 1) < thetaRise) →
      (chainRun thetaRise kS P m st).2 = true := by
  intro m
  induction m with
  | zero => intro st _ hm _; simp [chainRun]; omega
  | succ k ih =>
    intro st hprev hm hcount hlow
    have hdelta : P st.c - st.prev < thetaRise := by
      have h0 := hlow 0 (by omega)
      simp only [Nat.add_zero] at h0
      rwa [← hprev] at h0
    have hst1 : (chainStep thetaRise kS (P st.c) st).1.c = st.c + 1 := rfl
    have hst2 : (chainStep thetaRise kS (P st.c) st).1.prev = P st.c := rfl
    have hst3 : (chainStep thetaRise kS (P st.c) st).1.lowRuns = st.lowRuns + 1 := by
      show (if P st.c - st.prev < thetaRise then st.lowRuns + 1 else 0) = st.lowRuns + 1
      rw [if_pos hdelta]
    by_cases hf : (chainStep thetaRise kS (P st.c) st).2 = true
    · rw [chainRun_some thetaRise kS P k st hf]
      exact hf
    · cases Nat.eq_zero_or_pos k with
      | inl hk0 =>
        subst hk0
        exfalso
        exact absurd (by
          show decide (kS ≤ (if P st.c - st.prev < thetaRise then st.lowRuns + 1 else 0)) = true
          rw [if_pos hdelta]
          exact decide_eq_true (by omega)) hf
      | inr hk1 =>
        rw [chainRun_none thetaRise kS P k st
          (by cases hh : (chainStep thetaRise kS (P st.c) st).2 with
              | true => exact absurd hh hf
              | false => rfl)]
        refine ih _ ?_ hk1 (by omega) ?_
        · rw [hst2, hst1, Nat.add_sub_cancel]
        · intro t ht
          rw [hst1]
          have heq1 : st.c + 1 + t = st.c + (t + 1) := by omega
          rw [heq1]
          exact hlow (t+1) (by omega)

/-- A surviving block of `K_s` attempts must contain an increment of at
least `θ_rise`. -/
theorem survived_block_has_rise (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (st : CState) (hprev : st.prev = P (st.c - 1)) (hkS : 1 ≤ kS)
    (h : (chainRun thetaRise kS P kS st).2 = false) :
    ∃ t, t < kS ∧ P (st.c + t) - P (st.c + t - 1) ≥ thetaRise := by
  by_contra hcon
  exfalso
  have hlow : ∀ t, t < kS → P (st.c + t) - P (st.c + t - 1) < thetaRise := by
    intro t ht
    by_contra hge
    exact hcon ⟨t, ht, by linarith⟩
  have hcon' := all_low_fires thetaRise kS P kS st hprev hkS (by omega) hlow
  rw [hcon'] at h
  exact Bool.noConfusion h

/-- **The block lifts the previous peak.**  Surviving `K_s` attempts
forces the peak to rise by at least `θ_rise` over the block, for a
monotone stream. -/
theorem block_lifts (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (hmono : ∀ i j, i ≤ j → P i ≤ P j)
    (st : CState) (hprev : st.prev = P (st.c - 1)) (hkS : 1 ≤ kS)
    (h : (chainRun thetaRise kS P kS st).2 = false) :
    st.prev + thetaRise ≤ (chainRun thetaRise kS P kS st).1.prev := by
  obtain ⟨t, ht, hrise⟩ := survived_block_has_rise thetaRise kS P st hprev hkS h
  have hshape := (chainRun_shape thetaRise kS P kS st hprev h).2
  have h1 : P (st.c + t) ≤ P (st.c + kS - 1) := hmono _ _ (by omega)
  have h2 : P (st.c + t - 1) ≤ P (st.c + t) := hmono _ _ (by omega)
  have h3 : P (st.c - 1) ≤ P (st.c + t - 1) := hmono _ _ (by omega)
  have h4 : st.prev + thetaRise ≤ P (st.c + t) := by omega
  omega

/-- **Chain closure.**  For a monotone peak stream bounded above by
`P_max`, a deferral chain that has not closed by the stall cannot have
run far: after `C` attempts, the peak has risen by at least
`(C / K_s) · θ_rise` above its starting value, so
`(C / K_s) · θ_rise ≤ P_max − P_0`.  Equivalently, the chain must close
within about `((P_max − P_0) / θ_rise + 1) · K_s` attempts. -/
theorem chain_closes (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (hmono : ∀ i j, i ≤ j → P i ≤ P j) (hbnd : ∀ a, P a ≤ Pmax)
    (hθ : 0 < thetaRise) (hkS : 1 ≤ kS) (st0 : CState) (hprev0 : st0.prev = P (st0.c - 1)) :
    (chainRun thetaRise kS P C st0).2 = false →
      ((C / kS : Nat) : Int) * thetaRise ≤ Pmax - st0.prev := by
  intro hC
  -- pumping: after j blocks of kS attempts, prev ≥ st0.prev + j·θ
  have pump : ∀ j : Nat, (chainRun thetaRise kS P (j * kS) st0).2 = false →
      st0.prev + (j : Int) * thetaRise ≤
      (chainRun thetaRise kS P (j * kS) st0).1.prev := by
    intro j
    induction j with
    | zero =>
      intro _
      rw [Nat.zero_mul, Nat.cast_zero, zero_mul, add_zero]
      exact le_refl _
    | succ j ih =>
      intro hsurv'
      have hsurv : (chainRun thetaRise kS P (j * kS) st0).2 = false :=
        chainRun_prefix _ _ _ _ _ _ (by rw [Nat.succ_mul]; omega) hsurv'
      have hcomp := chainRun_add_survived thetaRise kS P (j * kS) kS st0 hsurv
      have hst := (chainRun_shape thetaRise kS P (j * kS) st0 hprev0 hsurv)
      have hk : (chainRun thetaRise kS P kS
          (chainRun thetaRise kS P (j * kS) st0).1).2 = false := by
        have h1 : (j + 1) * kS = j * kS + kS := by rw [Nat.succ_mul]
        rw [h1] at hsurv'
        rw [← hcomp]
        exact hsurv'
      have hprev' : (chainRun thetaRise kS P (j * kS) st0).1.prev
          = P ((chainRun thetaRise kS P (j * kS) st0).1.c - 1) := by
        rw [hst.2, hst.1]
      have hstep := block_lifts thetaRise kS P hmono
        (chainRun thetaRise kS P (j * kS) st0).1 hprev' hkS hk
      have hEq : (j+1) * kS = j * kS + kS := by rw [Nat.succ_mul]
      have hcast : (((j+1 : ℕ) : Int)) * thetaRise = (j : Int) * thetaRise + thetaRise := by
        push_cast; ring
      rw [hEq, hcomp, hcast]
      linarith [ih hsurv]
  have hjk : C / kS * kS ≤ C := Nat.div_mul_le_self C kS
  have hsurv : (chainRun thetaRise kS P (C / kS * kS) st0).2 = false :=
    chainRun_prefix _ _ _ _ _ _ hjk hC
  have hp := pump (C / kS) hsurv
  have hshape := (chainRun_shape thetaRise kS P (C / kS * kS) st0 hprev0 hsurv).2
  rw [hshape] at hp
  have hb : P (st0.c + C / kS * kS - 1) ≤ Pmax := hbnd _
  omega

/-! ## The oscillation counterexample -/

/-- The oscillating peak stream: `P0, P0+θ, P0, P0+θ, …` -/
def osc (P0 thetaRise : Int) : Nat → Int
  | c => P0 + thetaRise * (if c % 2 = 0 then (0:Int) else 1)

theorem osc_even {P0 thetaRise : Int} {c : Nat} (h : c % 2 = 0) :
    osc P0 thetaRise c = P0 := by simp [osc, h]

theorem osc_odd {P0 thetaRise : Int} {c : Nat} (h : c % 2 = 1) :
    osc P0 thetaRise c = P0 + thetaRise := by simp [osc, h]

/-- **Counterexample.**  Under the literal rule with `K_s = 2`, the
oscillating stream stays bounded (`≤ P0 + θ_rise`) and never fires the
stall, no matter how many attempts run.  The counter rises by exactly
`θ_rise` every other attempt, resetting the low counter before it can
reach 2. -/
theorem osc_never_fires (P0 thetaRise : Int) (hθ : 0 < thetaRise) :
    ∀ fuel, (chainRun thetaRise 2 (osc P0 thetaRise) fuel ⟨0, P0, 0⟩).2 = false := by
  -- Invariant: state ⟨c, osc (c−1), c % 2⟩ persists and never fires.
  have key : ∀ fuel st, st.prev = osc P0 thetaRise (st.c - 1) →
      st.lowRuns = st.c % 2 →
      (chainRun thetaRise 2 (osc P0 thetaRise) fuel st).2 = false ∧
      (chainRun thetaRise 2 (osc P0 thetaRise) fuel st).1.prev =
        osc P0 thetaRise ((chainRun thetaRise 2 (osc P0 thetaRise) fuel st).1.c - 1) ∧
      (chainRun thetaRise 2 (osc P0 thetaRise) fuel st).1.lowRuns =
        (chainRun thetaRise 2 (osc P0 thetaRise) fuel st).1.c % 2 := by
    intro fuel
    induction fuel with
    | zero => intro st hprev hlow; exact ⟨rfl, hprev, hlow⟩
    | succ k ih =>
      intro st hprev hlow
      have hpar : st.c % 2 = 0 ∨ st.c % 2 = 1 := by omega
      rcases hpar with he | ho
      · -- st.c even: Δ ≤ 0 < θ ⇒ low attempt; low' = st.lowRuns + 1 = 1
        have hosc1 : osc P0 thetaRise st.c = P0 := osc_even he
        have hΔ : osc P0 thetaRise st.c - st.prev < thetaRise := by
          rcases Nat.eq_zero_or_pos st.c with hc0 | hcpos
          · have hzm : st.c - 1 = 0 := by omega
            have hosc2 : osc P0 thetaRise (st.c - 1) = P0 := by
              rw [hzm]; exact osc_even (by norm_num)
            rw [hprev, hosc1, hosc2]; linarith
          · have h1 : (st.c - 1) % 2 = 1 := by omega
            have hosc2 : osc P0 thetaRise (st.c - 1) = P0 + thetaRise := osc_odd h1
            rw [hprev, hosc1, hosc2]; linarith
        have hlt : st.lowRuns + 1 < 2 := by omega
        rw [chainRun_none thetaRise 2 (osc P0 thetaRise) k st
          (step_low thetaRise 2 (osc P0 thetaRise st.c) st hΔ hlt).2]
        refine ih _ ?_ ?_
        · rw [(step_low thetaRise 2 (osc P0 thetaRise st.c) st hΔ hlt).1]
          show osc P0 thetaRise st.c = osc P0 thetaRise (st.c + 1 - 1)
          first | (congr 1; omega) | rfl
        · rw [(step_low thetaRise 2 (osc P0 thetaRise st.c) st hΔ hlt).1]
          simp only [CState.c]
          omega
      · -- st.c odd: Δ = θ ⊀ θ ⇒ not-low attempt; low' = 0
        have h1 : (st.c - 1) % 2 = 0 := by omega
        have hosc1 : osc P0 thetaRise st.c = P0 + thetaRise := osc_odd ho
        have hosc2 : osc P0 thetaRise (st.c - 1) = P0 := osc_even h1
        have hΔ : ¬ (osc P0 thetaRise st.c - st.prev < thetaRise) := by
          rw [hprev, hosc1, hosc2]; linarith
        rw [chainRun_none thetaRise 2 (osc P0 thetaRise) k st
          (step_notlow thetaRise 2 (osc P0 thetaRise st.c) st hΔ (by norm_num : (2:Nat) ≥ 1)).2]
        refine ih _ ?_ ?_
        · rw [(step_notlow thetaRise 2 (osc P0 thetaRise st.c) st hΔ (by norm_num : (2:Nat) ≥ 1)).1]
          show osc P0 thetaRise st.c = osc P0 thetaRise (st.c + 1 - 1)
          first | (congr 1; omega) | rfl
        · rw [(step_notlow thetaRise 2 (osc P0 thetaRise st.c) st hΔ (by norm_num : (2:Nat) ≥ 1)).1]
          simp only [CState.c]
          omega
  intro fuel
  exact (key fuel ⟨0, P0, 0⟩ (by simp [osc]) (by norm_num)).1

