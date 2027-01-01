import Mathlib

/-!
# Round-2 Lane-C Lean instantiation: finite extinction obstruction for the
symmetric self-maintenance model

Orientation (AGENTS.md / DIRECTION.md).  The Round-2 central question is:

> Under what conditions can an organization maintain and develop the causal
> fabric necessary for its own continued existence?

This file instantiates the load-bearing finite persistence/extinction obstruction
of Round-2 Program A (A1/A2) for the concrete Lane-C symmetric self-maintenance
model.  The state/rule table below matches the finite model of
`experiments/spontaneous_organization/lanes/c_self_maintenance/c_world.py` and
the independent specification
`experiments/spontaneous_organization/round2/a_persistence_and_extinction/extinction_model.py`;
A1's exact Python cross-check reports 0 mismatches on 396,576 + 31,104 + 8,208
state-action pairs for K4, ring C4 and path P4 at n=4, L=2.

Generic finite uniform-enabled survival machinery is mirrored from the
concurrent `Round2Central.lean` because the mandated direct `lean <file>`
invocation does not add sibling directories to `LEAN_PATH`, so
`import Round2Central` is unavailable without extra path flags.  The step index
in `survival` is a declared event-selection measure (number of uniform enabled
event selections), not a primitively supplied global clock.  No metric, lattice,
topology, physical/quantum/gravity lift or agency claim is assumed.

## Generic finite uniform-enabled extinction obstruction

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

Generic results: `survival_nonneg`, `survival_le_one`, `survival_rank_bound`,
`survival_contract`, `finite_extinction_block_bound`,
`finite_extinction_absorption_limit`, and `uniform_enabled_block_bound`.

## Lane-C model (`M(n,m,L,ends)`)

`LaneCState n m L` has `n` node activity bits in `Fin 2` (`1` active) and `m`
potential-pair edge registers in `Fin (L+1)` with supplied endpoints
`ends : Fin m → Fin n × Fin n`.  `LaneCAct n m` has the one-site-write events
`decayNode`, `decayEdge`, `grow` (XOR-boundary creation), `conduct` in both
directions, and `renew`.  `laneCRank s` is the number of active nodes plus the
sum of edge lifetimes.

Lane-C results:
* `laneC_decayNode_rank`, `laneC_decayEdge_rank`: every enabled decay event
  lowers rank by exactly 1.
* `laneC_grow_rank`, `laneC_conduct_rank`, `laneC_renew_rank` and
  `laneC_constructive_rank`: every enabled constructive event strictly raises
  rank (for `L > 0`).
* `laneC_zero_absorbing`, `laneC_rank_eq_zero_iff`,
  `laneC_zero_state_of_rank_zero`, `laneC_deadlock_iff_rank_zero`: rank zero
  is exactly the unique all-inactive/all-zero deadlock state.
* `laneC_rank_bound`: `rank s ≤ n + L*m`; `laneC_rank_maxState` shows this
  bound is attained at the all-active/max-lifetime state.
* `laneC_enabled_card_le_sharp`: at most `n + 2*m` events are enabled at any
  state (the coarser action-count bound `laneC_enabled_card_le` is `n + 5*m`).
  `laneC_progress_fraction` therefore supplies the uniform progress fraction
  `q = 1/(n + 2*m)`.
* `laneC_all_decay_path` and `laneC_rank_eq_min_enabled_extinction_length`:
  there is a canonical all-decay enabled word of length `rank s` to the zero
  state, and every enabled word reaching the zero state has length at least
  `rank s`; hence rank equals the minimal enabled extinction distance.
* `laneC_survival_rank_bound`, `laneC_finite_extinction_block_bound`,
  `laneC_finite_extinction_absorption_limit`: explicit rank/block survival
  bounds and almost-sure extinction under uniform enabled selection.
* `witness_positive_survival_and_block`: nonvacuous concrete witness
  (`n=2, m=1, L=2`, pair `(0,1)`) with a rank-1 seed state, two enabled events,
  exact one-step survival `1/2`, and the instantiated block bound.

All proofs are checked by Lean's kernel; no placeholder proofs, evaluation
shortcuts, unsound declarations, or custom axioms are used.  `#print axioms`
below reports only the standard Mathlib axioms `propext`, `Classical.choice`,
and `Quot.sound`.
-/

set_option linter.unusedSectionVars false
set_option linter.unusedSimpArgs false
set_option linter.unnecessarySeqFocus false
set_option linter.unusedTactic false

namespace SpontaneousOrganization.Round2LaneC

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

/-! ## Lane-C symmetric self-maintenance model

Finite model `M(n,m,L,ends)` with `n` nodes (`Fin n`), `m` potential pairs
(`Fin m`), edge lifetimes in `0..L`, and endpoints `ends : Fin m → Fin n × Fin n`.
State stores node activity bits `Fin 2` and edge lifetimes `Fin (L+1)`.
Events are one-site writes: node decay, edge decay, XOR-boundary `grow`,
`conduct` in both directions, and `renew`. -/

abbrev LaneCEnds (n m : Nat) := Fin m → Fin n × Fin n

structure LaneCState (n m L : Nat) where
  nodes : Fin n → Fin 2
  edges : Fin m → Fin (L + 1)
deriving DecidableEq, Fintype

inductive LaneCAct (n m : Nat) where
  | decayNode (i : Fin n)
  | decayEdge (p : Fin m)
  | grow (p : Fin m)
  | conduct (p : Fin m) (dir : Bool)
  | renew (p : Fin m)
deriving DecidableEq, Fintype

namespace LaneCAct

/-- Encode the five constructors into a canonical sum-of-finite-types form. -/
def toSum {n m : Nat} : LaneCAct n m → (Fin n ⊕ (Fin m × Fin 5))
  | .decayNode i => Sum.inl i
  | .decayEdge p => Sum.inr (p, 0)
  | .grow p => Sum.inr (p, 1)
  | .conduct p false => Sum.inr (p, 2)
  | .conduct p true => Sum.inr (p, 3)
  | .renew p => Sum.inr (p, 4)

def ofSum {n m : Nat} : (Fin n ⊕ (Fin m × Fin 5)) → LaneCAct n m
  | Sum.inl i => .decayNode i
  | Sum.inr (p, k) =>
      if k = 0 then .decayEdge p
      else if k = 1 then .grow p
      else if k = 2 then .conduct p false
      else if k = 3 then .conduct p true
      else .renew p

def equivSum (n m : Nat) : LaneCAct n m ≃ (Fin n ⊕ (Fin m × Fin 5)) where
  toFun := toSum
  invFun := ofSum
  left_inv := by
    intro a
    cases a with
    | decayNode i => simp [toSum, ofSum]
    | decayEdge p => simp [toSum, ofSum]
    | grow p => simp [toSum, ofSum]
    | conduct p dir => cases dir <;> simp [toSum, ofSum]
    | renew p => simp [toSum, ofSum]
  right_inv := by
    intro b
    rcases b with i | ⟨p, k⟩
    · simp [toSum, ofSum]
    · fin_cases k <;> simp [toSum, ofSum]

end LaneCAct

lemma laneCAct_card (n m : Nat) :
    Fintype.card (LaneCAct n m) = n + 5 * m := by
  rw [Fintype.card_congr (LaneCAct.equivSum n m)]
  simp [Fintype.card_sum, Fintype.card_prod]
  ring

def laneCEndsSource {n m : Nat} (ends : LaneCEnds n m) (p : Fin m) (dir : Bool) : Fin n :=
  if dir then (ends p).2 else (ends p).1

def laneCEndsTarget {n m : Nat} (ends : LaneCEnds n m) (p : Fin m) (dir : Bool) : Fin n :=
  if dir then (ends p).1 else (ends p).2

def laneCSetNode {n m L : Nat} (s : LaneCState n m L) (i : Fin n) (b : Fin 2) :
    LaneCState n m L :=
  { s with nodes := Function.update s.nodes i b }

def laneCSetEdge {n m L : Nat} (s : LaneCState n m L) (p : Fin m) (e : Fin (L + 1)) :
    LaneCState n m L :=
  { s with edges := Function.update s.edges p e }

def laneCNodeSum {n m L : Nat} (s : LaneCState n m L) : Nat :=
  ∑ i : Fin n, (s.nodes i).val

def laneCEdgeSum {n m L : Nat} (s : LaneCState n m L) : Nat :=
  ∑ p : Fin m, (s.edges p).val

def laneCRank {n m L : Nat} (s : LaneCState n m L) : Nat :=
  laneCNodeSum s + laneCEdgeSum s

def laneCZeroState (n m L : Nat) : LaneCState n m L where
  nodes := fun _ => 0
  edges := fun _ => 0

def laneCEnabled {n m L : Nat} (ends : LaneCEnds n m) (s : LaneCState n m L) :
    LaneCAct n m → Bool
  | .decayNode i => decide (s.nodes i ≠ 0)
  | .decayEdge p => decide (0 < (s.edges p).val)
  | .grow p => decide ((s.edges p).val = 0 ∧ s.nodes (ends p).1 ≠ s.nodes (ends p).2)
  | .conduct p dir => decide (s.nodes (laneCEndsSource ends p dir) = 1 ∧
      s.nodes (laneCEndsTarget ends p dir) = 0 ∧ 0 < (s.edges p).val)
  | .renew p => decide (s.nodes (ends p).1 = 1 ∧ s.nodes (ends p).2 = 1 ∧
      0 < (s.edges p).val ∧ (s.edges p).val < L)

def laneCStep {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L) (s : LaneCState n m L) :
    LaneCAct n m → LaneCState n m L
  | .decayNode i =>
      if laneCEnabled ends s (.decayNode i) then laneCSetNode s i 0 else s
  | .decayEdge p =>
      if laneCEnabled ends s (.decayEdge p) then
        laneCSetEdge s p ⟨(s.edges p).val - 1, by have := (s.edges p).isLt; omega⟩
      else s
  | .grow p =>
      if laneCEnabled ends s (.grow p) then
        laneCSetEdge s p ⟨1, by omega⟩
      else s
  | .conduct p dir =>
      if laneCEnabled ends s (.conduct p dir) then
        laneCSetNode s (laneCEndsTarget ends p dir) 1
      else s
  | .renew p =>
      if laneCEnabled ends s (.renew p) then
        laneCSetEdge s p ⟨L, Nat.lt_succ_self L⟩
      else s

/-! ### Sum-update arithmetic -/

lemma sum_update_nat {α : Type} [Fintype α] [DecidableEq α]
    (f : α → Nat) (a : α) (v : Nat) :
    (∑ x, Function.update f a v x) + f a = (∑ x, f x) + v := by
  classical
  have h1 : (∑ x, Function.update f a v x) =
      v + ∑ x ∈ (Finset.univ.erase a), f x := by
    rw [← Finset.add_sum_erase Finset.univ (Function.update f a v) (Finset.mem_univ a)]
    have hup : Function.update f a v a = v := by simp
    rw [hup]
    congr 1
    apply Finset.sum_congr rfl
    intro x hx
    have hxa : x ≠ a := (Finset.mem_erase.mp hx).1
    simp [Function.update, hxa]
  have h2 : (∑ x, f x) = f a + ∑ x ∈ (Finset.univ.erase a), f x :=
    (Finset.add_sum_erase Finset.univ f (Finset.mem_univ a)).symm
  rw [h1, h2]
  omega

lemma laneCNodeSum_setNode {n m L : Nat} (s : LaneCState n m L) (i : Fin n) (b : Fin 2) :
    laneCNodeSum (laneCSetNode s i b) + (s.nodes i).val = laneCNodeSum s + b.val := by
  classical
  unfold laneCNodeSum laneCSetNode
  have hfun : (fun x : Fin n => (Function.update s.nodes i b x).val) =
      Function.update (fun x : Fin n => (s.nodes x).val) i b.val := by
    funext x
    by_cases hx : x = i <;> simp [Function.update, hx]
  rw [hfun]
  exact sum_update_nat (fun x : Fin n => (s.nodes x).val) i b.val

lemma laneCEdgeSum_setEdge {n m L : Nat} (s : LaneCState n m L) (p : Fin m) (e : Fin (L + 1)) :
    laneCEdgeSum (laneCSetEdge s p e) + (s.edges p).val = laneCEdgeSum s + e.val := by
  classical
  unfold laneCEdgeSum laneCSetEdge
  have hfun : (fun x : Fin m => (Function.update s.edges p e x).val) =
      Function.update (fun x : Fin m => (s.edges x).val) p e.val := by
    funext x
    by_cases hx : x = p <;> simp [Function.update, hx]
  rw [hfun]
  exact sum_update_nat (fun x : Fin m => (s.edges x).val) p e.val

lemma laneCRank_setNode_add {n m L : Nat} (s : LaneCState n m L) (i : Fin n) (b : Fin 2) :
    laneCRank (laneCSetNode s i b) + (s.nodes i).val = laneCRank s + b.val := by
  have h := laneCNodeSum_setNode s i b
  have he : laneCEdgeSum (laneCSetNode s i b) = laneCEdgeSum s := rfl
  unfold laneCRank
  rw [he]
  omega

lemma laneCRank_setEdge_add {n m L : Nat} (s : LaneCState n m L) (p : Fin m) (e : Fin (L + 1)) :
    laneCRank (laneCSetEdge s p e) + (s.edges p).val = laneCRank s + e.val := by
  have h := laneCEdgeSum_setEdge s p e
  have hn : laneCNodeSum (laneCSetEdge s p e) = laneCNodeSum s := rfl
  unfold laneCRank
  rw [hn]
  omega

/-! ### Step simplification lemmas -/

lemma laneCStep_decayNode {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (i : Fin n)
    (h : laneCEnabled ends s (.decayNode i) = true) :
    laneCStep ends hL s (.decayNode i) = laneCSetNode s i 0 := by
  simp [laneCStep, h]

lemma laneCStep_decayEdge {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m)
    (h : laneCEnabled ends s (.decayEdge p) = true) :
    laneCStep ends hL s (.decayEdge p) =
      laneCSetEdge s p ⟨(s.edges p).val - 1, by have := (s.edges p).isLt; omega⟩ := by
  simp [laneCStep, h]

lemma laneCStep_grow {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m)
    (h : laneCEnabled ends s (.grow p) = true) :
    laneCStep ends hL s (.grow p) = laneCSetEdge s p ⟨1, by omega⟩ := by
  simp [laneCStep, h]

lemma laneCStep_conduct {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m) (dir : Bool)
    (h : laneCEnabled ends s (.conduct p dir) = true) :
    laneCStep ends hL s (.conduct p dir) =
      laneCSetNode s (laneCEndsTarget ends p dir) 1 := by
  simp [laneCStep, h]

lemma laneCStep_renew {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m)
    (h : laneCEnabled ends s (.renew p) = true) :
    laneCStep ends hL s (.renew p) = laneCSetEdge s p ⟨L, Nat.lt_succ_self L⟩ := by
  simp [laneCStep, h]

/-! ### Enabled-condition extraction -/

lemma laneCEnabled_decayNode_iff {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (i : Fin n) :
    laneCEnabled ends s (.decayNode i) = true ↔ s.nodes i ≠ 0 := by
  simp [laneCEnabled]

lemma laneCEnabled_decayEdge_iff {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (p : Fin m) :
    laneCEnabled ends s (.decayEdge p) = true ↔ 0 < (s.edges p).val := by
  simp [laneCEnabled]

lemma laneCEnabled_grow_iff {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (p : Fin m) :
    laneCEnabled ends s (.grow p) = true ↔
      (s.edges p).val = 0 ∧ s.nodes (ends p).1 ≠ s.nodes (ends p).2 := by
  simp [laneCEnabled]

lemma laneCEnabled_conduct_iff {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (p : Fin m) (dir : Bool) :
    laneCEnabled ends s (.conduct p dir) = true ↔
      s.nodes (laneCEndsSource ends p dir) = 1 ∧
        s.nodes (laneCEndsTarget ends p dir) = 0 ∧ 0 < (s.edges p).val := by
  simp [laneCEnabled]

lemma laneCEnabled_renew_iff {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (p : Fin m) :
    laneCEnabled ends s (.renew p) = true ↔
      s.nodes (ends p).1 = 1 ∧ s.nodes (ends p).2 = 1 ∧
        0 < (s.edges p).val ∧ (s.edges p).val < L := by
  simp [laneCEnabled]

lemma laneC_node_val_one_of_ne_zero {n m L : Nat} (s : LaneCState n m L) (i : Fin n)
    (h : s.nodes i ≠ 0) : (s.nodes i).val = 1 := by
  have hlt := (s.nodes i).isLt
  have hval : (s.nodes i).val ≠ 0 := by
    intro h0
    apply h
    exact Fin.ext (by simpa using h0)
  omega

lemma laneC_node_eq_one_of_val {n m L : Nat} (s : LaneCState n m L) (i : Fin n)
    (h : (s.nodes i).val = 1) : s.nodes i = 1 := by
  exact Fin.ext (by simpa using h)

/-! ### Rank change per enabled event -/

lemma laneC_decayNode_rank {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (i : Fin n)
    (h : laneCEnabled ends s (.decayNode i) = true) :
    laneCRank (laneCStep ends hL s (.decayNode i)) + 1 = laneCRank s := by
  rw [laneCStep_decayNode ends hL s i h]
  have hv : (s.nodes i).val = 1 :=
    laneC_node_val_one_of_ne_zero s i ((laneCEnabled_decayNode_iff ends s i).mp h)
  have hrank := laneCRank_setNode_add s i 0
  simp at hrank
  omega

lemma laneC_decayEdge_rank {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m)
    (h : laneCEnabled ends s (.decayEdge p) = true) :
    laneCRank (laneCStep ends hL s (.decayEdge p)) + 1 = laneCRank s := by
  rw [laneCStep_decayEdge ends hL s p h]
  have hv : 0 < (s.edges p).val := (laneCEnabled_decayEdge_iff ends s p).mp h
  have hrank := laneCRank_setEdge_add s p
    ⟨(s.edges p).val - 1, by have := (s.edges p).isLt; omega⟩
  simp at hrank
  omega

lemma laneC_grow_rank {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m)
    (h : laneCEnabled ends s (.grow p) = true) :
    laneCRank (laneCStep ends hL s (.grow p)) = laneCRank s + 1 := by
  rw [laneCStep_grow ends hL s p h]
  have hv : (s.edges p).val = 0 := ((laneCEnabled_grow_iff ends s p).mp h).1
  have hrank := laneCRank_setEdge_add s p ⟨1, by omega⟩
  simp at hrank
  omega

lemma laneC_conduct_rank {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m) (dir : Bool)
    (h : laneCEnabled ends s (.conduct p dir) = true) :
    laneCRank (laneCStep ends hL s (.conduct p dir)) = laneCRank s + 1 := by
  rw [laneCStep_conduct ends hL s p dir h]
  have hcond := (laneCEnabled_conduct_iff ends s p dir).mp h
  have htgt : (s.nodes (laneCEndsTarget ends p dir)).val = 0 := by
    rw [hcond.2.1]
    rfl
  have hrank := laneCRank_setNode_add s (laneCEndsTarget ends p dir) 1
  simp at hrank
  omega

lemma laneC_renew_rank {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m)
    (h : laneCEnabled ends s (.renew p) = true) :
    laneCRank s < laneCRank (laneCStep ends hL s (.renew p)) := by
  rw [laneCStep_renew ends hL s p h]
  have hcond := (laneCEnabled_renew_iff ends s p).mp h
  have hrank := laneCRank_setEdge_add s p ⟨L, Nat.lt_succ_self L⟩
  simp at hrank
  omega

def laneCIsDecay {n m : Nat} : LaneCAct n m → Bool
  | .decayNode _ => true
  | .decayEdge _ => true
  | .grow _ => false
  | .conduct _ _ => false
  | .renew _ => false

lemma laneC_constructive_rank {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (a : LaneCAct n m)
    (h : laneCEnabled ends s a = true) (hd : laneCIsDecay a = false) :
    laneCRank s < laneCRank (laneCStep ends hL s a) := by
  cases a with
  | decayNode i => simp [laneCIsDecay] at hd
  | decayEdge p => simp [laneCIsDecay] at hd
  | grow p =>
      rw [laneC_grow_rank ends hL s p h]
      omega
  | conduct p dir =>
      rw [laneC_conduct_rank ends hL s p dir h]
      omega
  | renew p => exact laneC_renew_rank ends hL s p h

/-! ### Zero state, deadlock, rank bound -/

lemma laneC_rank_eq_zero_iff {n m L : Nat} (s : LaneCState n m L) :
    laneCRank s = 0 ↔ (∀ i, s.nodes i = 0) ∧ (∀ p, (s.edges p).val = 0) := by
  constructor
  · intro hs
    have hnode : laneCNodeSum s = 0 := by
      unfold laneCRank at hs
      omega
    have hedge : laneCEdgeSum s = 0 := by
      unfold laneCRank at hs
      omega
    constructor
    · intro i
      have hle : (s.nodes i).val ≤ laneCNodeSum s := by
        unfold laneCNodeSum
        exact Finset.single_le_sum (f := fun j : Fin n => (s.nodes j).val)
          (fun j _ => Nat.zero_le _) (Finset.mem_univ i)
      apply Fin.ext
      have hvi : (s.nodes i).val = 0 := by omega
      simpa using hvi
    · intro p
      have hle : (s.edges p).val ≤ laneCEdgeSum s := by
        unfold laneCEdgeSum
        exact Finset.single_le_sum (f := fun q : Fin m => (s.edges q).val)
          (fun q _ => Nat.zero_le _) (Finset.mem_univ p)
      omega
  · intro h
    rcases h with ⟨hnode, hedge⟩
    have hnode0 : laneCNodeSum s = 0 := by
      unfold laneCNodeSum
      apply Finset.sum_eq_zero
      intro i _
      rw [hnode i]
      rfl
    have hedge0 : laneCEdgeSum s = 0 := by
      unfold laneCEdgeSum
      apply Finset.sum_eq_zero
      intro p _
      exact hedge p
    unfold laneCRank
    rw [hnode0, hedge0]

lemma laneC_zero_rank {n m L : Nat} : laneCRank (laneCZeroState n m L) = 0 := by
  rw [laneC_rank_eq_zero_iff]
  constructor
  · intro i; rfl
  · intro p; rfl

lemma laneC_zero_state_of_rank_zero {n m L : Nat} {s : LaneCState n m L}
    (hs : laneCRank s = 0) : s = laneCZeroState n m L := by
  obtain ⟨hnode, hedge⟩ := (laneC_rank_eq_zero_iff s).mp hs
  cases s with
  | mk nodes edges =>
      congr
      · funext i
        exact hnode i
      · funext p
        exact Fin.ext (by simpa using hedge p)

lemma laneC_zero_absorbing {n m L : Nat} (ends : LaneCEnds n m) :
    AbsorbingExtinctionClass (laneCEnabled ends) (fun s : LaneCState n m L => laneCRank s) := by
  intro s hs a
  obtain ⟨hnode, hedge⟩ := (laneC_rank_eq_zero_iff s).mp hs
  cases a with
  | decayNode i =>
      have hne : s.nodes i = 0 := hnode i
      simp [laneCEnabled, hne]
  | decayEdge p =>
      have h0 : (s.edges p).val = 0 := hedge p
      simp [laneCEnabled, h0]
  | grow p =>
      have h1 : s.nodes (ends p).1 = 0 := hnode (ends p).1
      have h2 : s.nodes (ends p).2 = 0 := hnode (ends p).2
      have he : (s.edges p).val = 0 := hedge p
      simp [laneCEnabled, h1, h2, he]
  | conduct p dir =>
      cases dir <;>
        simp [laneCEnabled, laneCEndsSource, laneCEndsTarget, hnode, hedge]
  | renew p =>
      have he : (s.edges p).val = 0 := hedge p
      simp [laneCEnabled, he]

lemma laneC_rank_bound {n m L : Nat} (s : LaneCState n m L) :
    laneCRank s ≤ n + L * m := by
  have hnode : laneCNodeSum s ≤ n := by
    calc
      laneCNodeSum s = ∑ i : Fin n, (s.nodes i).val := rfl
      _ ≤ ∑ _i : Fin n, (1 : Nat) := by
        apply Finset.sum_le_sum
        intro i _
        have := (s.nodes i).isLt
        omega
      _ = n := by simp
  have hedge : laneCEdgeSum s ≤ L * m := by
    calc
      laneCEdgeSum s = ∑ p : Fin m, (s.edges p).val := rfl
      _ ≤ ∑ _p : Fin m, L := by
        apply Finset.sum_le_sum
        intro p _
        have := (s.edges p).isLt
        omega
      _ = m * L := by simp
      _ = L * m := by ring
  unfold laneCRank
  omega

lemma exists_pos_of_sum_pos {α : Type} [Fintype α] (f : α → Nat)
    (h : 0 < ∑ x, f x) : ∃ x, 0 < f x := by
  by_contra hnone
  push Not at hnone
  have hzero : ∑ x, f x = 0 := by
    apply Finset.sum_eq_zero
    intro x _
    have := hnone x
    omega
  omega

lemma laneC_exists_enabled_decay {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (hs : 0 < laneCRank s) :
    (∃ i : Fin n, laneCEnabled ends s (.decayNode i) = true) ∨
      (∃ p : Fin m, laneCEnabled ends s (.decayEdge p) = true) := by
  have hrank : 0 < laneCNodeSum s + laneCEdgeSum s := hs
  by_cases hnode : 0 < laneCNodeSum s
  · left
    obtain ⟨i, hi⟩ := exists_pos_of_sum_pos (fun j : Fin n => (s.nodes j).val) hnode
    refine ⟨i, ?_⟩
    rw [laneCEnabled_decayNode_iff]
    intro hz
    have hval0 : (s.nodes i).val = 0 := by rw [hz]; rfl
    omega
  · right
    have hnode0 : laneCNodeSum s = 0 := by omega
    have hedge : 0 < laneCEdgeSum s := by omega
    obtain ⟨p, hp⟩ := exists_pos_of_sum_pos (fun q : Fin m => (s.edges q).val) hedge
    refine ⟨p, ?_⟩
    rw [laneCEnabled_decayEdge_iff]
    exact hp

lemma laneC_enabled_nonempty {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (hs : 0 < laneCRank s) :
    (enabledFinset (laneCEnabled ends) s).Nonempty := by
  rcases laneC_exists_enabled_decay ends s hs with ⟨i, hi⟩ | ⟨p, hp⟩
  · refine ⟨.decayNode i, ?_⟩
    simp [enabledFinset, hi]
  · refine ⟨.decayEdge p, ?_⟩
    simp [enabledFinset, hp]

lemma laneC_decayNode_progress {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (i : Fin n)
    (h : laneCEnabled ends s (.decayNode i) = true) :
    laneCRank (laneCStep ends hL s (.decayNode i)) < laneCRank s := by
  have := laneC_decayNode_rank ends hL s i h
  omega

lemma laneC_decayEdge_progress {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (p : Fin m)
    (h : laneCEnabled ends s (.decayEdge p) = true) :
    laneCRank (laneCStep ends hL s (.decayEdge p)) < laneCRank s := by
  have := laneC_decayEdge_rank ends hL s p h
  omega

lemma laneC_progress_nonempty {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (hs : 0 < laneCRank s) :
    (progressFinset (laneCStep ends hL) (laneCEnabled ends) laneCRank s).Nonempty := by
  rcases laneC_exists_enabled_decay ends s hs with ⟨i, hi⟩ | ⟨p, hp⟩
  · refine ⟨.decayNode i, ?_⟩
    simp [progressFinset, enabledFinset, hi,
      laneC_decayNode_progress ends hL s i hi]
  · refine ⟨.decayEdge p, ?_⟩
    simp [progressFinset, enabledFinset, hp,
      laneC_decayEdge_progress ends hL s p hp]

lemma laneC_deadlock_iff_rank_zero {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) :
    (∀ a, laneCEnabled ends s a = false) ↔ laneCRank s = 0 := by
  constructor
  · intro h
    by_contra hne
    have hpos : 0 < laneCRank s := Nat.pos_of_ne_zero hne
    rcases laneC_exists_enabled_decay ends s hpos with ⟨i, hi⟩ | ⟨p, hp⟩
    · have hfalse := h (.decayNode i)
      rw [hi] at hfalse
      contradiction
    · have hfalse := h (.decayEdge p)
      rw [hp] at hfalse
      contradiction
  · intro h a
    exact laneC_zero_absorbing ends s h a

lemma laneC_rank_zero_iff_eq_zeroState {n m L : Nat} (s : LaneCState n m L) :
    laneCRank s = 0 ↔ s = laneCZeroState n m L := by
  constructor
  · exact laneC_zero_state_of_rank_zero
  · intro h
    rw [h]
    exact laneC_zero_rank

def laneCMaxState (n m L : Nat) : LaneCState n m L where
  nodes := fun _ => 1
  edges := fun _ => ⟨L, Nat.lt_succ_self L⟩

lemma laneC_rank_maxState (n m L : Nat) :
    laneCRank (laneCMaxState n m L) = n + L * m := by
  simp [laneCRank, laneCNodeSum, laneCEdgeSum, laneCMaxState, mul_comm]

lemma fin2_eq_zero_or_one (b : Fin 2) : b = 0 ∨ b = 1 := by
  by_cases hb : b.val = 0
  · left; exact Fin.ext (by simpa using hb)
  · right; exact Fin.ext (by omega)

def laneCPairActions {n m : Nat} (p : Fin m) : Finset (LaneCAct n m) :=
  {(.decayEdge p), .grow p, .conduct p false, .conduct p true, .renew p}

lemma laneC_pair_enabled_count_le_two {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (p : Fin m) :
    ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card ≤ 2 := by
  classical
  rcases fin2_eq_zero_or_one (s.nodes (ends p).1) with hu | hu <;>
  rcases fin2_eq_zero_or_one (s.nodes (ends p).2) with hv | hv
  · -- nodes 0,0
    by_cases he : (s.edges p).val = 0
    · have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆ ∅ := by
        intro a ha
        rw [Finset.mem_filter] at ha
        obtain ⟨hbase, hen⟩ := ha
        simp [laneCPairActions] at hbase
        rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
          simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
            laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
            laneCEndsSource, laneCEndsTarget, he, hu, hv]
      exact le_trans (Finset.card_le_card hsub) (by simp)
    · have hpos : 0 < (s.edges p).val := Nat.pos_of_ne_zero he
      have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆
          {(.decayEdge p : LaneCAct n m)} := by
        intro a ha
        rw [Finset.mem_filter] at ha
        obtain ⟨hbase, hen⟩ := ha
        simp [laneCPairActions] at hbase
        rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
          simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
            laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
            laneCEndsSource, laneCEndsTarget, he, hpos, hu, hv]
      calc
        ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card
            ≤ ({(.decayEdge p : LaneCAct n m)} : Finset (LaneCAct n m)).card :=
              Finset.card_le_card hsub
        _ ≤ 2 := by simp
  · -- nodes 0,1
    by_cases he : (s.edges p).val = 0
    · have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆
          {(.grow p : LaneCAct n m)} := by
        intro a ha
        rw [Finset.mem_filter] at ha
        obtain ⟨hbase, hen⟩ := ha
        simp [laneCPairActions] at hbase
        rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
          simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
            laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
            laneCEndsSource, laneCEndsTarget, he, hu, hv]
      calc
        ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card
            ≤ ({(.grow p : LaneCAct n m)} : Finset (LaneCAct n m)).card :=
              Finset.card_le_card hsub
        _ ≤ 2 := by simp
    · have hpos : 0 < (s.edges p).val := Nat.pos_of_ne_zero he
      have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆
          {(.decayEdge p : LaneCAct n m), .conduct p true} := by
        intro a ha
        rw [Finset.mem_filter] at ha
        obtain ⟨hbase, hen⟩ := ha
        simp [laneCPairActions] at hbase
        rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
          simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
            laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
            laneCEndsSource, laneCEndsTarget, he, hpos, hu, hv]
      calc
        ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card
            ≤ ({(.decayEdge p : LaneCAct n m), .conduct p true} : Finset (LaneCAct n m)).card :=
              Finset.card_le_card hsub
        _ ≤ 2 := Finset.card_le_two
  · -- nodes 1,0
    by_cases he : (s.edges p).val = 0
    · have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆
          {(.grow p : LaneCAct n m)} := by
        intro a ha
        rw [Finset.mem_filter] at ha
        obtain ⟨hbase, hen⟩ := ha
        simp [laneCPairActions] at hbase
        rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
          simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
            laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
            laneCEndsSource, laneCEndsTarget, he, hu, hv]
      calc
        ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card
            ≤ ({(.grow p : LaneCAct n m)} : Finset (LaneCAct n m)).card :=
              Finset.card_le_card hsub
        _ ≤ 2 := by simp
    · have hpos : 0 < (s.edges p).val := Nat.pos_of_ne_zero he
      have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆
          {(.decayEdge p : LaneCAct n m), .conduct p false} := by
        intro a ha
        rw [Finset.mem_filter] at ha
        obtain ⟨hbase, hen⟩ := ha
        simp [laneCPairActions] at hbase
        rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
          simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
            laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
            laneCEndsSource, laneCEndsTarget, he, hpos, hu, hv]
      calc
        ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card
            ≤ ({(.decayEdge p : LaneCAct n m), .conduct p false} : Finset (LaneCAct n m)).card :=
              Finset.card_le_card hsub
        _ ≤ 2 := Finset.card_le_two
  · -- nodes 1,1
    by_cases he : (s.edges p).val = 0
    · have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆ ∅ := by
        intro a ha
        rw [Finset.mem_filter] at ha
        obtain ⟨hbase, hen⟩ := ha
        simp [laneCPairActions] at hbase
        rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
          simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
            laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
            laneCEndsSource, laneCEndsTarget, he, hu, hv]
      exact le_trans (Finset.card_le_card hsub) (by simp)
    · have hpos : 0 < (s.edges p).val := Nat.pos_of_ne_zero he
      by_cases hlt : (s.edges p).val < L
      · have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆
            {(.decayEdge p : LaneCAct n m), .renew p} := by
          intro a ha
          rw [Finset.mem_filter] at ha
          obtain ⟨hbase, hen⟩ := ha
          simp [laneCPairActions] at hbase
          rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
            simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
              laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
              laneCEndsSource, laneCEndsTarget, he, hpos, hlt, hu, hv]
        calc
          ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card
              ≤ ({(.decayEdge p : LaneCAct n m), .renew p} : Finset (LaneCAct n m)).card :=
                Finset.card_le_card hsub
          _ ≤ 2 := Finset.card_le_two
      · have hsub : (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) ⊆
            {(.decayEdge p : LaneCAct n m)} := by
          intro a ha
          rw [Finset.mem_filter] at ha
          obtain ⟨hbase, hen⟩ := ha
          simp [laneCPairActions] at hbase
          rcases hbase with rfl | rfl | rfl | rfl | rfl <;>
            simp_all [laneCEnabled_decayEdge_iff, laneCEnabled_grow_iff,
              laneCEnabled_conduct_iff, laneCEnabled_renew_iff,
              laneCEndsSource, laneCEndsTarget, he, hpos, hlt, hu, hv]
          omega
        calc
          ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card
              ≤ ({(.decayEdge p : LaneCAct n m)} : Finset (LaneCAct n m)).card :=
                Finset.card_le_card hsub
          _ ≤ 2 := by simp

def laneCActGroup {n m : Nat} : LaneCAct n m → Fin n ⊕ Fin m
  | .decayNode i => Sum.inl i
  | .decayEdge p => Sum.inr p
  | .grow p => Sum.inr p
  | .conduct p _ => Sum.inr p
  | .renew p => Sum.inr p

def laneCGroupBound {n m : Nat} : Fin n ⊕ Fin m → Nat
  | Sum.inl _ => 1
  | Sum.inr _ => 2

lemma laneC_enabled_card_le_sharp {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) :
    (enabledFinset (laneCEnabled ends) s).card ≤ n + 2 * m := by
  classical
  let E : Finset (LaneCAct n m) := enabledFinset (laneCEnabled ends) s
  have hsum : E.card =
      ∑ g : Fin n ⊕ Fin m, (E.filter (fun a => laneCActGroup a = g)).card := by
    rw [Finset.card_eq_sum_card_fiberwise (f := laneCActGroup) (s := E)
      (t := Finset.univ) (fun a _ => Finset.mem_univ _)]
  have hpoint : ∀ g : Fin n ⊕ Fin m,
      (E.filter (fun a => laneCActGroup a = g)).card ≤ laneCGroupBound g := by
    intro g
    cases g with
    | inl i =>
        simp only [laneCGroupBound]
        have hsub : E.filter (fun a => laneCActGroup a = Sum.inl i) ⊆
            {(.decayNode i : LaneCAct n m)} := by
          intro a ha
          rw [Finset.mem_filter] at ha
          obtain ⟨_, hg⟩ := ha
          simp only [Finset.mem_singleton]
          cases a with
          | decayNode j =>
              simp only [laneCActGroup, Sum.inl.injEq] at hg
              rw [hg]
          | decayEdge p => simp [laneCActGroup] at hg
          | grow p => simp [laneCActGroup] at hg
          | conduct p dir => simp [laneCActGroup] at hg
          | renew p => simp [laneCActGroup] at hg
        calc
          (E.filter (fun a => laneCActGroup a = Sum.inl i)).card
              ≤ ({(.decayNode i : LaneCAct n m)} : Finset (LaneCAct n m)).card :=
                Finset.card_le_card hsub
          _ ≤ 1 := by simp
    | inr p =>
        simp only [laneCGroupBound]
        have hsub : E.filter (fun a => laneCActGroup a = Sum.inr p) ⊆
            (laneCPairActions p).filter (fun a => laneCEnabled ends s a = true) := by
          intro a ha
          rw [Finset.mem_filter] at ha
          obtain ⟨haE, hg⟩ := ha
          have haEn : laneCEnabled ends s a = true := (Finset.mem_filter.mp haE).2
          rw [Finset.mem_filter]
          constructor
          · cases a with
            | decayNode i => simp [laneCActGroup] at hg
            | decayEdge q =>
                simp only [laneCActGroup, Sum.inr.injEq] at hg
                subst hg
                simp [laneCPairActions]
            | grow q =>
                simp only [laneCActGroup, Sum.inr.injEq] at hg
                subst hg
                simp [laneCPairActions]
            | conduct q dir =>
                simp only [laneCActGroup, Sum.inr.injEq] at hg
                subst hg
                simp [laneCPairActions]
            | renew q =>
                simp only [laneCActGroup, Sum.inr.injEq] at hg
                subst hg
                simp [laneCPairActions]
          · exact haEn
        calc
          (E.filter (fun a => laneCActGroup a = Sum.inr p)).card
              ≤ ((laneCPairActions p).filter (fun a => laneCEnabled ends s a = true)).card :=
                Finset.card_le_card hsub
          _ ≤ 2 := laneC_pair_enabled_count_le_two ends s p
  calc
    E.card = ∑ g : Fin n ⊕ Fin m, (E.filter (fun a => laneCActGroup a = g)).card := hsum
    _ ≤ ∑ g : Fin n ⊕ Fin m, laneCGroupBound g :=
        Finset.sum_le_sum (fun g _ => hpoint g)
    _ = n + 2 * m := by
        rw [Fintype.sum_sum_type]
        simp [laneCGroupBound]
        omega

lemma laneC_enabled_card_le {n m L : Nat} (ends : LaneCEnds n m) (s : LaneCState n m L) :
    (enabledFinset (laneCEnabled ends) s).card ≤ n + 5 * m := by
  calc
    (enabledFinset (laneCEnabled ends) s).card
        ≤ (Finset.univ : Finset (LaneCAct n m)).card :=
          Finset.card_le_card (Finset.subset_univ _)
    _ = Fintype.card (LaneCAct n m) := by rw [Finset.card_univ]
    _ = n + 5 * m := laneCAct_card n m

lemma laneC_enabled_count_bound {n m L : Nat} (ends : LaneCEnds n m) :
    EnabledCountBound (laneCEnabled (L := L) ends) (n + 2 * m) := by
  intro s
  exact laneC_enabled_card_le_sharp (L := L) ends s

lemma laneC_progress_fraction {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (hn : 0 < n) (s : LaneCState n m L) (hs : 0 < laneCRank s) :
    (1 / ((n + 2 * m : Nat) : ℚ)) *
        ((enabledFinset (laneCEnabled ends) s).card : ℚ) ≤
      ((progressFinset (laneCStep ends hL) (laneCEnabled ends) laneCRank s).card : ℚ) := by
  have hMpos : 0 < n + 2 * m := by omega
  have hMq : (0 : ℚ) < ((n + 2 * m : Nat) : ℚ) := by exact_mod_cast hMpos
  have hFpos : 0 < (enabledFinset (laneCEnabled ends) s).card :=
    Finset.card_pos.mpr (laneC_enabled_nonempty ends s hs)
  have hPpos : 0 < (progressFinset (laneCStep ends hL) (laneCEnabled ends) laneCRank s).card :=
    Finset.card_pos.mpr (laneC_progress_nonempty ends hL s hs)
  have hFle : ((enabledFinset (laneCEnabled ends) s).card : ℚ) ≤
      ((n + 2 * m : Nat) : ℚ) := by
    exact_mod_cast laneC_enabled_card_le_sharp ends s
  have h1 : (1 / ((n + 2 * m : Nat) : ℚ)) *
      ((enabledFinset (laneCEnabled ends) s).card : ℚ) ≤ 1 := by
    rw [one_div_mul_eq_div, div_le_one hMq]
    exact hFle
  have hPge : (1 : ℚ) ≤
      ((progressFinset (laneCStep ends hL) (laneCEnabled ends) laneCRank s).card : ℚ) := by
    exact_mod_cast hPpos
  linarith

/-! ### Enabled enabled-word semantics and exact rank distance -/

def laneCRunEnabled {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L) :
    List (LaneCAct n m) → LaneCState n m L → Option (LaneCState n m L)
  | [], s => some s
  | a :: w, s =>
      if laneCEnabled ends s a then
        laneCRunEnabled ends hL w (laneCStep ends hL s a)
      else none

lemma laneC_exists_enabled_decay_action {n m L : Nat} (ends : LaneCEnds n m)
    (s : LaneCState n m L) (hs : 0 < laneCRank s) :
    ∃ a : LaneCAct n m, laneCEnabled ends s a = true ∧ laneCIsDecay a = true := by
  rcases laneC_exists_enabled_decay ends s hs with ⟨i, hi⟩ | ⟨p, hp⟩
  · exact ⟨.decayNode i, hi, rfl⟩
  · exact ⟨.decayEdge p, hp, rfl⟩

lemma laneC_enabled_decay_action_rank {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (a : LaneCAct n m)
    (h : laneCEnabled ends s a = true) (hd : laneCIsDecay a = true) :
    laneCRank (laneCStep ends hL s a) + 1 = laneCRank s := by
  cases a <;> simp [laneCIsDecay] at hd
  · exact laneC_decayNode_rank ends hL s _ h
  · exact laneC_decayEdge_rank ends hL s _ h

lemma laneC_enabled_decay_action_progress {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (a : LaneCAct n m)
    (h : laneCEnabled ends s a = true) (hd : laneCIsDecay a = true) :
    laneCRank (laneCStep ends hL s a) < laneCRank s := by
  have := laneC_enabled_decay_action_rank ends hL s a h hd
  omega

lemma laneC_step_rank_drop_le_one {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L)
    (s : LaneCState n m L) (a : LaneCAct n m)
    (h : laneCEnabled ends s a = true) :
    laneCRank s ≤ laneCRank (laneCStep ends hL s a) + 1 := by
  cases a with
  | decayNode i => have := laneC_decayNode_rank ends hL s i h; omega
  | decayEdge p => have := laneC_decayEdge_rank ends hL s p h; omega
  | grow p => have := laneC_grow_rank ends hL s p h; omega
  | conduct p dir => have := laneC_conduct_rank ends hL s p dir h; omega
  | renew p => have := laneC_renew_rank ends hL s p h; omega

lemma laneC_runEnabled_rank_le {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L) :
    ∀ (w : List (LaneCAct n m)) (s t : LaneCState n m L),
      laneCRunEnabled ends hL w s = some t →
        laneCRank s ≤ laneCRank t + w.length := by
  intro w
  induction w with
  | nil =>
      intro s t h
      simp only [laneCRunEnabled, Option.some.injEq] at h
      subst h
      omega
  | cons a w ih =>
      intro s t h
      by_cases ha : laneCEnabled ends s a = true
      · simp only [laneCRunEnabled, ite_eq_left ha] at h
        have hrec := ih (laneCStep ends hL s a) t h
        have hstep := laneC_step_rank_drop_le_one ends hL s a ha
        simp only [List.length_cons]
        omega
      · have hfalse : laneCEnabled ends s a = false := by
          cases hv : laneCEnabled ends s a
          · rfl
          · exact absurd hv ha
        simp [laneCRunEnabled, hfalse] at h

lemma laneC_all_decay_path {n m L : Nat} (ends : LaneCEnds n m) (hL : 0 < L) :
    ∀ s : LaneCState n m L,
      ∃ w : List (LaneCAct n m),
        laneCRunEnabled ends hL w s = some (laneCZeroState n m L) ∧
        w.length = laneCRank s ∧
        (∀ a ∈ w, laneCIsDecay a = true) := by
  intro s
  let P : Nat → Prop := fun r =>
    ∀ t : LaneCState n m L, laneCRank t = r →
      ∃ w : List (LaneCAct n m),
        laneCRunEnabled ends hL w t = some (laneCZeroState n m L) ∧
        w.length = laneCRank t ∧
        (∀ a ∈ w, laneCIsDecay a = true)
  have hP : ∀ r, P r := by
    intro r
    induction r using Nat.strong_induction_on with
    | _ r ih =>
        intro t ht
        by_cases h0 : laneCRank t = 0
        · have htz : t = laneCZeroState n m L := laneC_zero_state_of_rank_zero h0
          refine ⟨[], ?_, ?_, ?_⟩
          · rw [htz]; rfl
          · simp [h0]
          · intro a ha; simp at ha
        · have hpos : 0 < laneCRank t := Nat.pos_of_ne_zero h0
          obtain ⟨a, ha, hd⟩ := laneC_exists_enabled_decay_action ends t hpos
          have hlt : laneCRank (laneCStep ends hL t a) < laneCRank t :=
            laneC_enabled_decay_action_progress ends hL t a ha hd
          have hlt' : laneCRank (laneCStep ends hL t a) < r := by omega
          have hrec := ih (laneCRank (laneCStep ends hL t a)) hlt'
            (laneCStep ends hL t a) rfl
          obtain ⟨w, hrun, hlen, hdec⟩ := hrec
          refine ⟨a :: w, ?_, ?_, ?_⟩
          · simp [laneCRunEnabled, ha, hrun]
          · simp only [List.length_cons, hlen]
            have hrank := laneC_enabled_decay_action_rank ends hL t a ha hd
            omega
          · intro b hb
            simp only [List.mem_cons] at hb
            rcases hb with rfl | hb'
            · exact hd
            · exact hdec b hb'
  exact (hP (laneCRank s)) s rfl

theorem laneC_rank_eq_min_enabled_extinction_length
    (n m L : Nat) (hL : 0 < L) (ends : LaneCEnds n m) (s : LaneCState n m L) :
    (∃ w : List (LaneCAct n m),
        laneCRunEnabled ends hL w s = some (laneCZeroState n m L) ∧
        w.length = laneCRank s ∧ (∀ a ∈ w, laneCIsDecay a = true)) ∧
      (∀ w : List (LaneCAct n m),
        laneCRunEnabled ends hL w s = some (laneCZeroState n m L) →
          laneCRank s ≤ w.length) := by
  constructor
  · exact laneC_all_decay_path ends hL s
  · intro w hw
    have h := laneC_runEnabled_rank_le ends hL w s (laneCZeroState n m L) hw
    simpa [laneC_zero_rank] using h

/-! ### Main Lane-C instantiation theorems -/

theorem laneC_survival_rank_bound
    (n m L : Nat) (hL : 0 < L) (hn : 0 < n)
    (ends : LaneCEnds n m) (r steps : Nat) (s : LaneCState n m L)
    (hs : laneCRank s ≤ r) :
    survival (laneCStep ends hL) (laneCEnabled ends) laneCRank (steps + r) s ≤
      1 - (1 / ((n + 2 * m : Nat) : ℚ)) ^ r := by
  exact survival_rank_bound (laneCStep ends hL) (laneCEnabled ends) laneCRank
    (laneC_enabled_nonempty ends) (1 / ((n + 2 * m : Nat) : ℚ))
    (by positivity) (by
      have hMpos : 0 < n + 2 * m := by omega
      have hMq : (0 : ℚ) < ((n + 2 * m : Nat) : ℚ) := by exact_mod_cast hMpos
      rw [div_le_iff₀ hMq]
      have h : (1 : ℚ) ≤ ((n + 2 * m : Nat) : ℚ) := by exact_mod_cast hMpos
      simpa using h)
    (laneC_progress_fraction ends hL hn) r steps s hs

theorem laneC_finite_extinction_block_bound
    (n m L : Nat) (hL : 0 < L) (hn : 0 < n)
    (ends : LaneCEnds n m) (k : Nat) (s : LaneCState n m L) :
    survival (laneCStep ends hL) (laneCEnabled ends) laneCRank
        (k * (n + L * m)) s ≤
      (1 - (1 / ((n + 2 * m : Nat) : ℚ)) ^ (n + L * m)) ^ k := by
  exact uniform_enabled_block_bound (laneCStep ends hL) (laneCEnabled ends) laneCRank
    (laneC_zero_absorbing ends) (laneC_enabled_nonempty ends)
    (n + 2 * m) (by omega) (laneC_enabled_count_bound ends)
    (laneC_progress_nonempty ends hL) (n + L * m) (laneC_rank_bound) k s

theorem laneC_finite_extinction_absorption_limit
    (n m L : Nat) (hL : 0 < L) (hn : 0 < n)
    (ends : LaneCEnds n m) (s : LaneCState n m L) :
    ∀ ε : ℚ, 0 < ε → ∃ K : Nat, ∀ k ≥ K,
      survival (laneCStep ends hL) (laneCEnabled ends) laneCRank
          (k * (n + L * m)) s < ε := by
  have hMpos : 0 < n + 2 * m := by omega
  have hMq : (0 : ℚ) < ((n + 2 * m : Nat) : ℚ) := by exact_mod_cast hMpos
  have hq0 : (0 : ℚ) ≤ 1 / ((n + 2 * m : Nat) : ℚ) := by positivity
  have hqpos : (0 : ℚ) < 1 / ((n + 2 * m : Nat) : ℚ) := by positivity
  have hq1 : (1 / ((n + 2 * m : Nat) : ℚ)) ≤ 1 := by
    rw [div_le_iff₀ hMq]
    have h : (1 : ℚ) ≤ ((n + 2 * m : Nat) : ℚ) := by exact_mod_cast hMpos
    simpa using h
  exact finite_extinction_absorption_limit (laneCStep ends hL) (laneCEnabled ends) laneCRank
    (laneC_zero_absorbing ends) (laneC_enabled_nonempty ends)
    (1 / ((n + 2 * m : Nat) : ℚ)) hq0 hqpos hq1
    (laneC_progress_fraction ends hL hn) (n + L * m) (laneC_rank_bound) s

/-! ### Nonvacuous concrete witness: n=2, m=1, L=2 pair (0,1) -/

def witnessEnds : LaneCEnds 2 1 := fun _ => (0, 1)

def witnessSeedState : LaneCState 2 1 2 where
  nodes := fun i => if i = 0 then 1 else 0
  edges := fun _ => 0

def witnessMaxState : LaneCState 2 1 2 where
  nodes := fun _ => 1
  edges := fun _ => 2

lemma witness_rank_seed : laneCRank witnessSeedState = 1 := by
  decide

lemma witness_rank_max : laneCRank witnessMaxState = 4 := by
  decide

lemma witness_rank_bound_slack :
    laneCRank witnessSeedState ≤ 2 + 2 * 1 ∧
      laneCRank witnessMaxState = 2 + 2 * 1 := by
  constructor <;> decide

lemma witness_decay_grow_enabled :
    laneCEnabled witnessEnds witnessSeedState (.decayNode 0) = true ∧
      laneCEnabled witnessEnds witnessSeedState (.grow 0) = true := by
  decide

lemma witness_enabledFinset_eq :
    enabledFinset (laneCEnabled witnessEnds) witnessSeedState =
      {(.decayNode 0 : LaneCAct 2 1), .grow 0} := by
  ext a
  cases a with
  | decayNode i =>
      fin_cases i <;> simp [enabledFinset, laneCEnabled, witnessSeedState, witnessEnds]
  | decayEdge p =>
      fin_cases p <;> simp [enabledFinset, laneCEnabled, witnessSeedState, witnessEnds]
  | grow p =>
      fin_cases p <;> simp [enabledFinset, laneCEnabled, witnessSeedState, witnessEnds]
  | conduct p dir =>
      fin_cases p <;> cases dir <;>
        simp [enabledFinset, laneCEnabled, witnessSeedState, witnessEnds,
          laneCEndsSource, laneCEndsTarget]
  | renew p =>
      fin_cases p <;> simp [enabledFinset, laneCEnabled, witnessSeedState, witnessEnds]

lemma witness_enabled_count_two :
    (enabledFinset (laneCEnabled witnessEnds) witnessSeedState).card = 2 := by
  rw [witness_enabledFinset_eq]
  decide

lemma witness_survival_zero_one :
    survival (laneCStep witnessEnds (by omega : 0 < 2)) (laneCEnabled witnessEnds)
        laneCRank 0 witnessSeedState = 1 ∧
      survival (laneCStep witnessEnds (by omega : 0 < 2)) (laneCEnabled witnessEnds)
        laneCRank 1 witnessSeedState = 1 / 2 := by
  constructor
  · simp [survival, witness_rank_seed]
  · rw [survival, witness_enabledFinset_eq]
    have hv : laneCRank witnessSeedState ≠ 0 := by decide
    rw [ite_eq_right hv]
    simp [Finset.sum_pair, witness_enabledFinset_eq]
    -- compute the two successor survival-0 values
    have hdec : laneCRank (laneCStep witnessEnds (by omega : 0 < 2)
        witnessSeedState (.decayNode 0)) = 0 := by
      simp [laneCStep, laneCEnabled, witnessSeedState, witnessEnds,
        laneCRank, laneCNodeSum, laneCEdgeSum, laneCSetNode, Function.update]
    have hgrow : laneCRank (laneCStep witnessEnds (by omega : 0 < 2)
        witnessSeedState (.grow 0)) ≠ 0 := by
      simp [laneCStep, laneCEnabled, witnessSeedState, witnessEnds,
        laneCRank, laneCNodeSum, laneCEdgeSum, laneCSetEdge, Function.update]
    simp [survival, hdec, hgrow]

theorem witness_positive_survival_and_block :
    survival (laneCStep witnessEnds (by omega : 0 < 2)) (laneCEnabled witnessEnds)
        laneCRank 0 witnessSeedState = 1 ∧
      survival (laneCStep witnessEnds (by omega : 0 < 2)) (laneCEnabled witnessEnds)
        laneCRank 1 witnessSeedState = 1 / 2 ∧
      survival (laneCStep witnessEnds (by omega : 0 < 2)) (laneCEnabled witnessEnds)
        laneCRank (1 * (2 + 2 * 1)) witnessSeedState ≤
        (1 - (1 / ((2 + 2 * 1 : Nat) : ℚ)) ^ (2 + 2 * 1)) ^ 1 := by
  refine ⟨witness_survival_zero_one.1, witness_survival_zero_one.2, ?_⟩
  simpa using laneC_finite_extinction_block_bound 2 1 2 (by omega) (by omega)
    witnessEnds 1 witnessSeedState

end SpontaneousOrganization.Round2LaneC

#print axioms SpontaneousOrganization.Round2LaneC.survival_rank_bound
#print axioms SpontaneousOrganization.Round2LaneC.uniform_enabled_block_bound
#print axioms SpontaneousOrganization.Round2LaneC.laneC_decayNode_rank
#print axioms SpontaneousOrganization.Round2LaneC.laneC_decayEdge_rank
#print axioms SpontaneousOrganization.Round2LaneC.laneC_grow_rank
#print axioms SpontaneousOrganization.Round2LaneC.laneC_conduct_rank
#print axioms SpontaneousOrganization.Round2LaneC.laneC_renew_rank
#print axioms SpontaneousOrganization.Round2LaneC.laneC_constructive_rank
#print axioms SpontaneousOrganization.Round2LaneC.laneC_zero_absorbing
#print axioms SpontaneousOrganization.Round2LaneC.laneC_rank_bound
#print axioms SpontaneousOrganization.Round2LaneC.laneC_deadlock_iff_rank_zero
#print axioms SpontaneousOrganization.Round2LaneC.laneC_rank_maxState
#print axioms SpontaneousOrganization.Round2LaneC.laneC_rank_eq_min_enabled_extinction_length
#print axioms SpontaneousOrganization.Round2LaneC.laneC_finite_extinction_block_bound
#print axioms SpontaneousOrganization.Round2LaneC.laneC_finite_extinction_absorption_limit
#print axioms SpontaneousOrganization.Round2LaneC.witness_positive_survival_and_block
