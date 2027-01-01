import Mathlib

/-!
# Round 2 central Lean formalization: finite extinction obstruction

Orientation (AGENTS.md / DIRECTION.md).  The Round-2 central question is:

> Under what conditions can an organization maintain and develop the causal
> fabric necessary for its own continued existence?

This file formalizes the load-bearing finite persistence/extinction obstruction
identified in Round-2 Program A (A1/A2).  It does not assume a primitive
global clock, metric, lattice or topology.  The step index in `survival` is a
declared event-selection measure (the number of uniform enabled event
selections), not a physical time coordinate.

## Operational model

A finite uniform-enabled extinction process consists of:
* a finite state type `S` and finite action/event type `A`;
* a deterministic transition `step : S → A → S`;
* a Boolean enabledness predicate `enabled : S → A → Bool`;
* an integer rank `rank : S → Nat` whose zero set `{s | rank s = 0}` is the
  declared extinction class.

`enabledFinset enabled s` is the finite set of enabled events at `s`.
`progressFinset step enabled rank s` is the subset of enabled events that
strictly lower `rank`.  `survival step enabled rank n s` is the probability,
under uniform selection among enabled events, that the process has not yet
hit `rank = 0` after `n` selections.  At rank zero it is `0`; at positive rank
it is the enabled-event average of the `n`-step survival of successor states.

## Main results

* `survival_nonneg`, `survival_le_one`: elementary probability bounds.
* `survival_rank_bound`: for every `r`, every state with `rank s ≤ r` has
  `survival (n + r) s ≤ 1 - q ^ r` whenever at least a `q` fraction of
  enabled events are rank-decreasing.  No global rank bound is needed here.
* `finite_extinction_block_bound`: if ranks are bounded by `D`, then
  `survival (k * D) s ≤ (1 - q ^ D) ^ k` for every `k`.
* `finite_extinction_absorption_limit`: if `0 < q`, then for every `ε > 0`
  there is `K` such that for all `k ≥ K`, `survival (k * D) s < ε`; hence
  finite uniform-enabled extinction occurs asymptotically with probability
  one from every state.
* `uniform_enabled_block_bound`: the operational corollary in terms of an
  enabled-count bound `M`, giving `q = 1 / M`.
* `witness_survival_exact`: a concrete two-state chain (live/dead, one decay
  and one hold event) instantiating all hypotheses with `D = 1`, `q = 1/2`,
  and exact survival `(1/2)^n`.  This establishes nonvacuity and tightness of
  the block bound for that witness.
* `stuck_survival_forever`: a concrete boundary witness showing that
  without the progress hypothesis the same rank setup can have survival
  identically `1`.

All proofs are checked by Lean's kernel; no placeholder proofs, evaluation
shortcuts, unsound declarations, or custom axioms are used.
-/

set_option linter.unusedSectionVars false

namespace SpontaneousOrganization.Round2Central

open Finset

section Definitions

variable {S A : Type} [Fintype S] [Fintype A]

/-- Finite set of enabled events at a state. -/
def enabledFinset (enabled : S → A → Bool) (s : S) : Finset A :=
  Finset.univ.filter (fun a => enabled s a = true)

/-- Enabled events that strictly decrease the declared integer rank. -/
def progressFinset (step : S → A → S) (enabled : S → A → Bool)
    (rank : S → Nat) (s : S) : Finset A :=
  (enabledFinset enabled s).filter (fun a => rank (step s a) < rank s)

/-- Survival probability after `n` uniform enabled-event selections: the
probability that `rank = 0` has not been reached yet.  `n` counts declared
event selections, not a supplied global clock. -/
def survival (step : S → A → S) (enabled : S → A → Bool)
    (rank : S → Nat) : Nat → S → ℚ
  | 0, s => if rank s = 0 then (0 : ℚ) else 1
  | n + 1, s =>
      if rank s = 0 then (0 : ℚ)
      else
        (1 / ((enabledFinset enabled s).card : ℚ)) *
          ∑ a ∈ enabledFinset enabled s, survival step enabled rank n (step s a)

/-- Operational absorption hypothesis: every state in the declared extinction
class `rank = 0` is a deadlock (no enabled event).  This makes `rank = 0` an
irreversible extinction class of the underlying event system. -/
def AbsorbingExtinctionClass (enabled : S → A → Bool) (rank : S → Nat) : Prop :=
  ∀ s, rank s = 0 → ∀ a, enabled s a = false

/-- A state has at least as many enabled events as the enabled-count bound. -/
def EnabledCountBound (enabled : S → A → Bool) (M : Nat) : Prop :=
  ∀ s, (enabledFinset enabled s).card ≤ M

/-- Operational content of the absorption hypothesis: a rank-zero extinction
state has no enabled event at all. -/
lemma extinction_class_deadlock
    (enabled : S → A → Bool) (rank : S → Nat)
    (hAbsorb : AbsorbingExtinctionClass enabled rank)
    {s : S} (hs : rank s = 0) :
    enabledFinset enabled s = ∅ := by
  ext a
  simp [enabledFinset, hAbsorb s hs a]

end Definitions

section BasicSurvivalFacts

variable {S A : Type} [Fintype S] [Fintype A]

lemma survival_zero_of_rank_zero
    (step : S → A → S) (enabled : S → A → Bool) (rank : S → Nat)
    {s : S} (h0 : rank s = 0) : ∀ n, survival step enabled rank n s = 0 := by
  intro n
  cases n with
  | zero => simp [survival, h0]
  | succ n => simp [survival, h0]

lemma survival_nonneg
    (step : S → A → S) (enabled : S → A → Bool) (rank : S → Nat) :
    ∀ n s, 0 ≤ survival step enabled rank n s := by
  intro n
  induction n with
  | zero =>
      intro s
      by_cases h : rank s = 0
      · simp [survival, h]
      · simp [survival, h]
  | succ n ih =>
      intro s
      by_cases h : rank s = 0
      · simp [survival, h]
      · simp only [survival, ite_eq_right h]
        apply mul_nonneg
        · positivity
        · exact Finset.sum_nonneg (fun a _ => ih (step s a))

lemma survival_le_one
    (step : S → A → S) (enabled : S → A → Bool) (rank : S → Nat)
    (hEnabled : ∀ s, 0 < rank s → (enabledFinset enabled s).Nonempty) :
    ∀ n s, survival step enabled rank n s ≤ 1 := by
  intro n
  induction n with
  | zero =>
      intro s
      by_cases h : rank s = 0
      · simp [survival, h]
      · simp [survival, h]
  | succ n ih =>
      intro s
      by_cases h : rank s = 0
      · simp [survival, h]
      · have hpos : 0 < rank s := Nat.pos_of_ne_zero h
        have hne : (enabledFinset enabled s).Nonempty := hEnabled s hpos
        have hcardpos : 0 < (enabledFinset enabled s).card := Finset.card_pos.mpr hne
        have hcardposQ : (0 : ℚ) < ((enabledFinset enabled s).card : ℚ) := by
          exact_mod_cast hcardpos
        have hsum :
            ∑ a ∈ enabledFinset enabled s,
                survival step enabled rank n (step s a) ≤
              ((enabledFinset enabled s).card : ℚ) := by
          calc
            ∑ a ∈ enabledFinset enabled s,
                survival step enabled rank n (step s a)
                ≤ ∑ _a ∈ enabledFinset enabled s, (1 : ℚ) := by
                  apply Finset.sum_le_sum
                  intro a _
                  exact ih (step s a)
            _ = ((enabledFinset enabled s).card : ℚ) := by
                  rw [Finset.sum_const, nsmul_eq_mul, mul_one]
        simp only [survival, ite_eq_right h]
        calc
          (1 / ((enabledFinset enabled s).card : ℚ)) *
              ∑ a ∈ enabledFinset enabled s,
                survival step enabled rank n (step s a)
              ≤ (1 / ((enabledFinset enabled s).card : ℚ)) *
                  ((enabledFinset enabled s).card : ℚ) := by
                apply mul_le_mul_of_nonneg_left hsum
                positivity
          _ = 1 := by
                rw [one_div_mul_eq_div, div_self (ne_of_gt hcardposQ)]

end BasicSurvivalFacts

section RankBound

variable {S A : Type} [Fintype S] [Fintype A]

/-- Rank-stratified survival bound.  If at least a `q` fraction of enabled
events strictly decrease the rank, then from any state of rank at most `r`,
survival after `n + r` selections is at most `1 - q ^ r`.  This is the
one-block estimate; it does not require a global rank bound because
non-progress successors are only bounded by the trivial survival bound `1`. -/
theorem survival_rank_bound
    (step : S → A → S) (enabled : S → A → Bool) (rank : S → Nat)
    (hEnabled : ∀ s, 0 < rank s → (enabledFinset enabled s).Nonempty)
    (q : ℚ) (hq0 : 0 ≤ q) (hq1 : q ≤ 1)
    (hq : ∀ s, 0 < rank s →
      q * ((enabledFinset enabled s).card : ℚ) ≤
        ((progressFinset step enabled rank s).card : ℚ)) :
    ∀ (r n : Nat) (s : S), rank s ≤ r →
      survival step enabled rank (n + r) s ≤ 1 - q ^ r := by
  intro r
  induction r with
  | zero =>
      intro n s hs
      have h0 : rank s = 0 := Nat.le_zero.mp hs
      have hz := survival_zero_of_rank_zero step enabled rank h0 n
      simpa using hz.le
  | succ r ih =>
      intro n s hs
      by_cases h0 : rank s = 0
      · have hz : survival step enabled rank (n + (r + 1)) s = 0 :=
          survival_zero_of_rank_zero step enabled rank h0 (n + (r + 1))
        rw [hz]
        have hpow : q ^ (r + 1) ≤ 1 := pow_le_one₀ hq0 hq1
        linarith
      · have hpos : 0 < rank s := Nat.pos_of_ne_zero h0
        have hFne : (enabledFinset enabled s).Nonempty := hEnabled s hpos
        have hFpos : 0 < (enabledFinset enabled s).card := Finset.card_pos.mpr hFne
        have hFposQ : (0 : ℚ) < ((enabledFinset enabled s).card : ℚ) := by
          exact_mod_cast hFpos
        have hn : n + (r + 1) = (n + r) + 1 := by omega
        rw [hn]
        simp only [survival, ite_eq_right h0]
        let F : Finset A := enabledFinset enabled s
        let P : Finset A := progressFinset step enabled rank s
        let p : A → Prop := fun a => rank (step s a) < rank s
        let f : A → ℚ := fun a => survival step enabled rank (n + r) (step s a)
        change (1 / (F.card : ℚ)) * (∑ a ∈ F, f a) ≤ 1 - q ^ (r + 1)
        have hPdef : P = F.filter p := rfl
        have hsplit : ∑ a ∈ F, f a =
            ∑ a ∈ F.filter p, f a + ∑ a ∈ F.filter (fun a => ¬ p a), f a :=
          (Finset.sum_filter_add_sum_filter_not (s := F) (p := p) (f := f)).symm
        have hPsum :
            ∑ a ∈ F.filter p, f a ≤ (P.card : ℚ) * (1 - q ^ r) := by
          have hb : ∀ a ∈ F.filter p, f a ≤ 1 - q ^ r := by
            intro a ha
            have hp : p a := (Finset.mem_filter.mp ha).2
            have hlt : rank (step s a) < rank s := hp
            have hle : rank (step s a) ≤ r := by omega
            exact ih n (step s a) hle
          calc
            ∑ a ∈ F.filter p, f a ≤ ∑ _a ∈ F.filter p, (1 - q ^ r) :=
              Finset.sum_le_sum hb
            _ = (P.card : ℚ) * (1 - q ^ r) := by
              rw [hPdef, Finset.sum_const, nsmul_eq_mul]
        have hNPsum :
            ∑ a ∈ F.filter (fun a => ¬ p a), f a ≤
              (F.card : ℚ) - (P.card : ℚ) := by
          calc
            ∑ a ∈ F.filter (fun a => ¬ p a), f a
                ≤ ∑ _a ∈ F.filter (fun a => ¬ p a), (1 : ℚ) := by
                  apply Finset.sum_le_sum
                  intro a _
                  exact survival_le_one step enabled rank hEnabled (n + r) (step s a)
            _ = ((F.filter (fun a => ¬ p a)).card : ℚ) := by
                  rw [Finset.sum_const, nsmul_eq_mul, mul_one]
            _ = (F.card : ℚ) - (P.card : ℚ) := by
                  have hcard :
                      (F.filter (fun a => ¬ p a)).card = F.card - P.card := by
                    have h := Finset.card_filter_add_card_filter_not (s := F) p
                    rw [← hPdef] at h
                    omega
                  rw [hcard]
                  have hPle : P.card ≤ F.card := by
                    rw [hPdef]
                    exact Finset.card_le_card (Finset.filter_subset p F)
                  rw [Nat.cast_sub hPle]
        have hTotal :
            ∑ a ∈ F, f a ≤ (F.card : ℚ) - (P.card : ℚ) * q ^ r := by
          calc
            ∑ a ∈ F, f a
                = ∑ a ∈ F.filter p, f a +
                    ∑ a ∈ F.filter (fun a => ¬ p a), f a := hsplit
            _ ≤ (P.card : ℚ) * (1 - q ^ r) +
                  ((F.card : ℚ) - (P.card : ℚ)) :=
                add_le_add hPsum hNPsum
            _ = (F.card : ℚ) - (P.card : ℚ) * q ^ r := by ring
        have hAvg :
            (1 / (F.card : ℚ)) * (∑ a ∈ F, f a) ≤ 1 - q * q ^ r := by
          have h1 :
              (1 / (F.card : ℚ)) * (∑ a ∈ F, f a) ≤
                (1 / (F.card : ℚ)) *
                  ((F.card : ℚ) - (P.card : ℚ) * q ^ r) := by
            apply mul_le_mul_of_nonneg_left hTotal
            positivity
          have h2 :
              (1 / (F.card : ℚ)) * ((F.card : ℚ) - (P.card : ℚ) * q ^ r) =
                1 - ((P.card : ℚ) / (F.card : ℚ)) * q ^ r := by
            have hFneQ : (F.card : ℚ) ≠ 0 := ne_of_gt hFposQ
            field_simp [hFneQ]
          have hpq : q ≤ (P.card : ℚ) / (F.card : ℚ) := by
            rw [le_div_iff₀ hFposQ]
            exact hq s hpos
          have hqr : 0 ≤ q ^ r := pow_nonneg hq0 r
          have h3 : q * q ^ r ≤ ((P.card : ℚ) / (F.card : ℚ)) * q ^ r :=
            mul_le_mul_of_nonneg_right hpq hqr
          have h4 : 1 - ((P.card : ℚ) / (F.card : ℚ)) * q ^ r ≤ 1 - q * q ^ r := by
            linarith
          calc
            (1 / (F.card : ℚ)) * (∑ a ∈ F, f a)
                ≤ (1 / (F.card : ℚ)) *
                    ((F.card : ℚ) - (P.card : ℚ) * q ^ r) := h1
            _ = 1 - ((P.card : ℚ) / (F.card : ℚ)) * q ^ r := h2
            _ ≤ 1 - q * q ^ r := h4
        rw [pow_succ']
        exact hAvg

end RankBound

section BlockAndAbsorption

variable {S A : Type} [Fintype S] [Fintype A]

/-- One-block contraction: if `m`-step survival is bounded by `C` from every
state, then `(n + m)`-step survival is at most `C` times `n`-step survival.
The rank-zero case is handled by the definition of `survival`. -/
lemma survival_contract
    (step : S → A → S) (enabled : S → A → Bool) (rank : S → Nat)
    (hEnabled : ∀ s, 0 < rank s → (enabledFinset enabled s).Nonempty)
    (m : Nat) (C : ℚ)
    (hCbound : ∀ x, survival step enabled rank m x ≤ C) :
    ∀ (n : Nat) (s : S),
      survival step enabled rank (n + m) s ≤
        C * survival step enabled rank n s := by
  intro n
  induction n with
  | zero =>
      intro s
      by_cases h0 : rank s = 0
      · have hz := survival_zero_of_rank_zero step enabled rank h0 m
        rw [Nat.zero_add, hz]
        simp [survival, h0]
      · have h := hCbound s
        simpa [survival, h0] using h
  | succ n ih =>
      intro s
      by_cases h0 : rank s = 0
      · have hz1 := survival_zero_of_rank_zero step enabled rank h0 ((n + 1) + m)
        have hz2 := survival_zero_of_rank_zero step enabled rank h0 (n + 1)
        rw [hz1, hz2]
        simp
      · have hpos : 0 < rank s := Nat.pos_of_ne_zero h0
        have hFne : (enabledFinset enabled s).Nonempty := hEnabled s hpos
        have hFpos : 0 < (enabledFinset enabled s).card := Finset.card_pos.mpr hFne
        have hn : (n + 1) + m = (n + m) + 1 := by omega
        rw [hn]
        simp only [survival, ite_eq_right h0]
        have hsum :
            ∑ a ∈ enabledFinset enabled s,
                survival step enabled rank (n + m) (step s a) ≤
              ∑ a ∈ enabledFinset enabled s,
                C * survival step enabled rank n (step s a) := by
          apply Finset.sum_le_sum
          intro a _
          exact ih (step s a)
        calc
          (1 / ((enabledFinset enabled s).card : ℚ)) *
              ∑ a ∈ enabledFinset enabled s,
                survival step enabled rank (n + m) (step s a)
              ≤ (1 / ((enabledFinset enabled s).card : ℚ)) *
                  ∑ a ∈ enabledFinset enabled s,
                    C * survival step enabled rank n (step s a) := by
                apply mul_le_mul_of_nonneg_left hsum
                positivity
          _ = C * ((1 / ((enabledFinset enabled s).card : ℚ)) *
                  ∑ a ∈ enabledFinset enabled s,
                    survival step enabled rank n (step s a)) := by
                rw [← Finset.mul_sum]
                ring

/-- Round-2 finite extinction obstruction, block form: if ranks are bounded by
`D` and at least a `q` fraction of enabled events lower the rank, then
`k` blocks of `D` selections each yield survival at most `(1 - q^D)^k`.
`hAbsorb` certifies that the declared rank-zero extinction class is an
irreversible deadlock of the event system. -/
theorem finite_extinction_block_bound
    (step : S → A → S) (enabled : S → A → Bool) (rank : S → Nat)
    (_hAbsorb : AbsorbingExtinctionClass enabled rank)
    (hEnabled : ∀ s, 0 < rank s → (enabledFinset enabled s).Nonempty)
    (q : ℚ) (hq0 : 0 ≤ q) (hq1 : q ≤ 1)
    (hq : ∀ s, 0 < rank s →
      q * ((enabledFinset enabled s).card : ℚ) ≤
        ((progressFinset step enabled rank s).card : ℚ))
    (D : Nat) (hRankBound : ∀ s, rank s ≤ D) :
    ∀ (k : Nat) (s : S),
      survival step enabled rank (k * D) s ≤ (1 - q ^ D) ^ k := by
  let C : ℚ := 1 - q ^ D
  have hC0 : 0 ≤ C := by
    have : q ^ D ≤ 1 := pow_le_one₀ hq0 hq1
    unfold C
    linarith
  have hCbound : ∀ x, survival step enabled rank D x ≤ C := by
    intro x
    by_cases h0 : rank x = 0
    · have hz := survival_zero_of_rank_zero step enabled rank h0 D
      unfold C
      rw [hz]
      linarith [pow_le_one₀ hq0 hq1 (n := D)]
    · have hle : rank x ≤ D := hRankBound x
      have hb := survival_rank_bound step enabled rank hEnabled q hq0 hq1 hq D 0 x hle
      simpa [C, Nat.zero_add] using hb
  intro k
  induction k with
  | zero =>
      intro s
      have h := survival_le_one step enabled rank hEnabled 0 s
      simpa using h
  | succ k ih =>
      intro s
      have hcontract := survival_contract step enabled rank hEnabled D C hCbound (k * D) s
      have hmul : C * survival step enabled rank (k * D) s ≤ C * C ^ k := by
        apply mul_le_mul_of_nonneg_left (ih s) hC0
      have hstep :
          survival step enabled rank ((k + 1) * D) s ≤ C * survival step enabled rank (k * D) s := by
        have harg : (k + 1) * D = k * D + D := by
          rw [Nat.succ_mul]
        rw [harg]
        exact hcontract
      calc
        survival step enabled rank ((k + 1) * D) s
            ≤ C * survival step enabled rank (k * D) s := hstep
        _ ≤ C * C ^ k := hmul
        _ = C ^ (k + 1) := by rw [pow_succ']

/-- Round-2 finite extinction obstruction, absorption form: under the same
hypotheses with `0 < q`, uniform enabled selection reaches the extinction
class asymptotically with probability one from every state. -/
theorem finite_extinction_absorption_limit
    (step : S → A → S) (enabled : S → A → Bool) (rank : S → Nat)
    (hAbsorb : AbsorbingExtinctionClass enabled rank)
    (hEnabled : ∀ s, 0 < rank s → (enabledFinset enabled s).Nonempty)
    (q : ℚ) (hq0 : 0 ≤ q) (hqpos : 0 < q) (hq1 : q ≤ 1)
    (hq : ∀ s, 0 < rank s →
      q * ((enabledFinset enabled s).card : ℚ) ≤
        ((progressFinset step enabled rank s).card : ℚ))
    (D : Nat) (hRankBound : ∀ s, rank s ≤ D) (s : S) :
    ∀ ε : ℚ, 0 < ε →
      ∃ K : Nat, ∀ k ≥ K,
        survival step enabled rank (k * D) s < ε := by
  intro ε hε
  let C : ℚ := 1 - q ^ D
  have hC0 : 0 ≤ C := by
    have : q ^ D ≤ 1 := pow_le_one₀ hq0 hq1
    unfold C
    linarith
  have hC1 : C < 1 := by
    have hqD : 0 < q ^ D := pow_pos hqpos D
    unfold C
    linarith
  obtain ⟨K, hK⟩ := exists_pow_lt_of_lt_one hε hC1
  refine ⟨K, ?_⟩
  intro k hk
  have hblock := finite_extinction_block_bound step enabled rank hAbsorb hEnabled
    q hq0 hq1 hq D hRankBound k s
  have hpowle : C ^ k ≤ C ^ K := by
    have hkEq : k = K + (k - K) := by omega
    rw [hkEq, pow_add]
    have htail : C ^ (k - K) ≤ 1 := pow_le_one₀ hC0 hC1.le
    have hCK : 0 ≤ C ^ K := pow_nonneg hC0 K
    calc
      C ^ K * C ^ (k - K) ≤ C ^ K * 1 :=
        mul_le_mul_of_nonneg_left htail hCK
      _ = C ^ K := mul_one _
  have hlt : C ^ k < ε := lt_of_le_of_lt hpowle hK
  simpa [C] using lt_of_le_of_lt hblock hlt

/-- Uniform enabled-event corollary in terms of an enabled-count bound `M`:
if every positive-rank state has at least one enabled rank-decreasing event and
at most `M` enabled events, then `q = 1 / M` is admissible and
`survival (k * D) s ≤ (1 - (1 / M) ^ D) ^ k`. -/
theorem uniform_enabled_block_bound
    (step : S → A → S) (enabled : S → A → Bool) (rank : S → Nat)
    (hAbsorb : AbsorbingExtinctionClass enabled rank)
    (hEnabled : ∀ s, 0 < rank s → (enabledFinset enabled s).Nonempty)
    (M : Nat) (hMpos : 0 < M) (hMbound : EnabledCountBound enabled M)
    (hProgress : ∀ s, 0 < rank s → (progressFinset step enabled rank s).Nonempty)
    (D : Nat) (hRankBound : ∀ s, rank s ≤ D) :
    ∀ (k : Nat) (s : S),
      survival step enabled rank (k * D) s ≤
        (1 - (1 / (M : ℚ)) ^ D) ^ k := by
  have hMq : (0 : ℚ) < (M : ℚ) := by exact_mod_cast hMpos
  have hq0 : (0 : ℚ) ≤ 1 / (M : ℚ) := by positivity
  have hq1 : (1 / (M : ℚ)) ≤ 1 := by
    rw [div_le_iff₀ hMq]
    have hMge : (1 : ℚ) ≤ (M : ℚ) := by exact_mod_cast hMpos
    simpa using hMge
  have hq : ∀ s, 0 < rank s →
      (1 / (M : ℚ)) * ((enabledFinset enabled s).card : ℚ) ≤
        ((progressFinset step enabled rank s).card : ℚ) := by
    intro s hs
    have hFpos : 0 < (enabledFinset enabled s).card := by
      have hne : (enabledFinset enabled s).Nonempty := hEnabled s hs
      exact Finset.card_pos.mpr hne
    have hPpos : 0 < (progressFinset step enabled rank s).card :=
      Finset.card_pos.mpr (hProgress s hs)
    have hFle : ((enabledFinset enabled s).card : ℚ) ≤ (M : ℚ) := by
      exact_mod_cast hMbound s
    have h1 : (1 / (M : ℚ)) * ((enabledFinset enabled s).card : ℚ) ≤ 1 := by
      rw [one_div_mul_eq_div, div_le_one hMq]
      exact hFle
    have hPge : (1 : ℚ) ≤ ((progressFinset step enabled rank s).card : ℚ) := by
      exact_mod_cast hPpos
    linarith
  exact finite_extinction_block_bound step enabled rank hAbsorb hEnabled
    (1 / (M : ℚ)) hq0 hq1 hq D hRankBound

end BlockAndAbsorption

section PositiveWitness

/-! ## Concrete positive witness

State `true` is live (rank `1`), state `false` is the dead extinction state
(rank `0`).  At live, two events are uniformly enabled: `true` decays to dead
and `false` holds live.  Thus at each selection there is an exact `1/2`
probability of extinction and an exact `1/2` probability of survival, so
`survival n true = (1/2)^n`. -/

def witnessRank : Bool → Nat
  | true => 1
  | false => 0

def witnessStep : Bool → Bool → Bool
  | _, true => false
  | s, false => s

def witnessEnabled : Bool → Bool → Bool
  | s, _ => s

lemma witness_rank_bound : ∀ s : Bool, witnessRank s ≤ 1 := by
  intro s
  cases s <;> simp [witnessRank]

lemma witness_absorbing : AbsorbingExtinctionClass witnessEnabled witnessRank := by
  intro s hs a
  cases s <;> simp [witnessRank] at hs ⊢
  simp [witnessEnabled]

lemma witness_enabled_nonempty :
    ∀ s : Bool, 0 < witnessRank s →
      (enabledFinset witnessEnabled s).Nonempty := by
  intro s hs
  cases s
  · simp [witnessRank] at hs
  · refine ⟨true, ?_⟩
    simp [enabledFinset, witnessEnabled]

lemma witness_enabled_card_two :
    (enabledFinset witnessEnabled true).card = 2 := by
  decide

lemma witness_progress_card_one :
    (progressFinset witnessStep witnessEnabled witnessRank true).card = 1 := by
  decide

lemma witness_progress_fraction :
    ∀ s : Bool, 0 < witnessRank s →
      (1 / 2 : ℚ) * ((enabledFinset witnessEnabled s).card : ℚ) ≤
        ((progressFinset witnessStep witnessEnabled witnessRank s).card : ℚ) := by
  intro s hs
  cases s
  · simp [witnessRank] at hs
  · rw [witness_enabled_card_two, witness_progress_card_one]
    norm_num

lemma witness_dead_survival_zero (n : Nat) :
    survival witnessStep witnessEnabled witnessRank n false = 0 :=
  survival_zero_of_rank_zero witnessStep witnessEnabled witnessRank rfl n

/-- Exact survival for the positive two-state witness. -/
theorem witness_survival_exact (n : Nat) :
    survival witnessStep witnessEnabled witnessRank n true = (1 / 2 : ℚ) ^ n := by
  induction n with
  | zero =>
      simp [survival, witnessRank]
  | succ n ih =>
      have hF : enabledFinset witnessEnabled true = Finset.univ := by
        ext a
        simp [enabledFinset, witnessEnabled]
      simp only [survival, ite_eq_right (by decide : witnessRank true ≠ 0)]
      rw [hF]
      have hsum :
          ∑ a ∈ (Finset.univ : Finset Bool),
              survival witnessStep witnessEnabled witnessRank n (witnessStep true a) =
            survival witnessStep witnessEnabled witnessRank n true := by
        have huniv : (Finset.univ : Finset Bool) = {false, true} := by decide
        rw [huniv, Finset.sum_pair (by decide : (false : Bool) ≠ true)]
        simp [witnessStep, witness_dead_survival_zero]
      rw [hsum]
      have hunivcard : (Finset.univ : Finset Bool).card = 2 := by decide
      rw [hunivcard]
      rw [ih]
      norm_num [pow_succ']

/-- The positive witness instantiates the Round-2 finite extinction block bound
with `D = 1`, `q = 1/2`, and attains equality `(1/2)^k`. -/
theorem witness_block_bound_tight (k : Nat) :
    survival witnessStep witnessEnabled witnessRank (k * 1) true ≤
      (1 - (1 / 2 : ℚ) ^ 1) ^ k := by
  have h := finite_extinction_block_bound witnessStep witnessEnabled witnessRank
    witness_absorbing witness_enabled_nonempty (1 / 2 : ℚ)
    (by norm_num) (by norm_num) witness_progress_fraction 1 witness_rank_bound k true
  simpa using h

/-- Exact survival from the live state at time zero and one selection: the
witness has positive initial survival and non-immediate extinction. -/
theorem witness_positive_survival :
    survival witnessStep witnessEnabled witnessRank 0 true = 1 ∧
      survival witnessStep witnessEnabled witnessRank 1 true = 1 / 2 := by
  constructor
  · simp [survival, witnessRank]
  · simpa using witness_survival_exact 1

/-! ## Boundary witness: no progress implies survival forever

The same two states and rank, but every enabled event holds the live state
fixed.  The progress fraction is zero, so the progress hypothesis of the
extinction theorem fails, and survival is identically `1`.  This shows the
progress/accessibility hypothesis is not redundant. -/

def stuckStep : Bool → Bool → Bool
  | s, _ => s

def stuckEnabled : Bool → Bool → Bool
  | s, _ => s

theorem stuck_survival_forever (n : Nat) :
    survival stuckStep stuckEnabled witnessRank n true = 1 := by
  induction n with
  | zero => simp [survival, witnessRank]
  | succ n ih =>
      have hF : enabledFinset stuckEnabled true = Finset.univ := by
        ext a
        simp [enabledFinset, stuckEnabled]
      simp only [survival, ite_eq_right (by decide : witnessRank true ≠ 0)]
      rw [hF]
      have hsum :
          ∑ a ∈ (Finset.univ : Finset Bool),
              survival stuckStep stuckEnabled witnessRank n (stuckStep true a) =
            (2 : ℚ) := by
        have huniv : (Finset.univ : Finset Bool) = {false, true} := by decide
        rw [huniv, Finset.sum_pair (by decide : (false : Bool) ≠ true)]
        simp [stuckStep, ih]
        norm_num
      rw [hsum]
      have hcard : (Finset.univ : Finset Bool).card = 2 := by decide
      rw [hcard]
      norm_num

end PositiveWitness

end SpontaneousOrganization.Round2Central

#print axioms SpontaneousOrganization.Round2Central.extinction_class_deadlock
#print axioms SpontaneousOrganization.Round2Central.survival_nonneg
#print axioms SpontaneousOrganization.Round2Central.survival_le_one
#print axioms SpontaneousOrganization.Round2Central.survival_rank_bound
#print axioms SpontaneousOrganization.Round2Central.survival_contract
#print axioms SpontaneousOrganization.Round2Central.finite_extinction_block_bound
#print axioms SpontaneousOrganization.Round2Central.finite_extinction_absorption_limit
#print axioms SpontaneousOrganization.Round2Central.uniform_enabled_block_bound
#print axioms SpontaneousOrganization.Round2Central.witness_survival_exact
#print axioms SpontaneousOrganization.Round2Central.witness_block_bound_tight
#print axioms SpontaneousOrganization.Round2Central.witness_positive_survival
#print axioms SpontaneousOrganization.Round2Central.stuck_survival_forever
