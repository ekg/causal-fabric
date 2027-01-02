import Mathlib

/-!
# Maintenance is not information-preserving repair

Finite cores of W10-G and W10-J, following DIRECTION.md. Rational activities,
the synchronous update, two length-two routes and thresholds are declared
specializations. Repair has only its declared survivor input. A conserved
aggregate need not retain the phase information needed for repair. Formula
roles and chain presentations separate information capacity from syntax.
No local consumptive construction, emergent geometry or generativity is claimed.
-/

namespace CausalFabric.Wave11Formal

namespace Maintenance

def update (δ η a u : ℚ) : ℚ := (1 - δ) * a + η * u

/-- W10-G E1(i), with capacity written without division. -/
theorem update_invariant {δ η c a u : ℚ}
    (_hδ : 0 ≤ δ) (hδ1 : δ ≤ 1) (hη : 0 ≤ η)
    (hc : δ * c = η) (ha : 0 ≤ a ∧ a ≤ c) (hu : 0 ≤ u ∧ u ≤ 1) :
    0 ≤ update δ η a u ∧ update δ η a u ≤ c := by
  constructor
  · exact add_nonneg (mul_nonneg (sub_nonneg.mpr hδ1) ha.1) (mul_nonneg hη hu.1)
  · have h₁ := mul_le_mul_of_nonneg_left ha.2 (sub_nonneg.mpr hδ1)
    have h₂ := mul_le_mul_of_nonneg_left hu.2 hη
    dsimp [update]
    nlinarith

theorem capacity_box {δ η a u : ℚ}
    (hδ : 0 < δ) (hδ1 : δ ≤ 1) (hη : 0 ≤ η)
    (ha : 0 ≤ a ∧ a ≤ η / δ) (hu : 0 ≤ u ∧ u ≤ 1) :
    0 ≤ update δ η a u ∧ update δ η a u ≤ η / δ := by
  apply update_invariant hδ.le hδ1 hη _ ha hu
  field_simp

/-- All finite iterates stay in the box for any bounded usage sequence. -/
theorem trajectory_box {δ η c : ℚ} (a u : ℕ → ℚ)
    (hδ : 0 ≤ δ) (hδ1 : δ ≤ 1) (hη : 0 ≤ η) (hc : δ * c = η)
    (hzero : 0 ≤ a 0 ∧ a 0 ≤ c)
    (huse : ∀ n, 0 ≤ u n ∧ u n ≤ 1)
    (hstep : ∀ n, a (n + 1) = update δ η (a n) (u n)) :
    ∀ n, 0 ≤ a n ∧ a n ≤ c := by
  intro n
  induction n with
  | zero => exact hzero
  | succ n ih => rw [hstep]; exact update_invariant hδ hδ1 hη hc ih (huse n)

/-- E1(ii): the route-independent scalar recurrence needs fixed total usage.
The equation itself holds without routing or nonnegativity assumptions. -/
theorem aggregate_update {E : Type*} [Fintype E] (a u : E → ℚ) (δ η : ℚ) :
    (∑ e, update δ η (a e) (u e)) =
      (1 - δ) * (∑ e, a e) + η * (∑ e, u e) := by
  simp only [update, Finset.sum_add_distrib, Finset.mul_sum]

theorem graded_full_decay {E : Type*} [Fintype E] (a u : E → ℚ) (η ℓ : ℚ)
    (hu : ∑ e, u e = ℓ) : (∑ e, update 1 η (a e) (u e)) = η * ℓ := by
  rw [aggregate_update, hu]
  ring

/-- Symmetric per-edge loads on two disjoint length-two routes. The baseline
cost of A cancels; g is the cost of B minus that of A. Ties select A. -/
abbrev Diamond := ℚ × ℚ

def diamondStep (δ η g : ℚ) (s : Diamond) : Diamond :=
  if 2 * s.1 ≤ g + 2 * s.2 then
    (update δ η s.1 1, update δ η s.2 0)
  else (update δ η s.1 0, update δ η s.2 1)

def total (s : Diamond) : ℚ := 2 * s.1 + 2 * s.2

theorem diamond_total (δ η g : ℚ) (s : Diamond) :
    total (diamondStep δ η g s) = (1 - δ) * total s + 2 * η := by
  unfold diamondStep
  split <;> simp only [total, update] <;> ring

/-- E2.1(iii), including the equality case of the declared tie break. -/
theorem full_decay_fixed_iff {η g : ℚ} (hη : 0 < η) (hg : 0 ≤ g) :
    (∃ s, diamondStep 1 η g s = s) ↔ 2 * η ≤ g := by
  constructor
  · rintro ⟨s, hs⟩
    unfold diamondStep at hs
    split_ifs at hs with h
    · have h₁ := congrArg Prod.fst hs
      have h₂ := congrArg Prod.snd hs
      simp only [update, sub_self, zero_mul, mul_one, mul_zero, zero_add] at h₁ h₂
      linarith
    · have h₁ := congrArg Prod.fst hs
      have h₂ := congrArg Prod.snd hs
      simp only [update, sub_self, zero_mul, mul_one, mul_zero, zero_add] at h₁ h₂
      linarith
  · intro h
    refine ⟨(η, 0), ?_⟩
    simp [diamondStep, update, h]

theorem full_decay_two_cycle {η g : ℚ} (hη : 0 < η) (hg : 0 ≤ g)
    (hgap : g < 2 * η) :
    diamondStep 1 η g (η, 0) = (0, η) ∧
    diamondStep 1 η g (0, η) = (η, 0) ∧
    (η, (0 : ℚ)) ≠ (0, η) := by
  have hA : ¬ 2 * η ≤ g := by linarith
  have hB : 0 ≤ g + 2 * η := by linarith
  refine ⟨?_, ?_, ?_⟩
  · simp [diamondStep, update, hA]
  · simp [diamondStep, update, hB]
  · intro h
    have := congrArg Prod.fst h
    dsimp at this
    linarith

def phase (b : Bool) : Diamond := if b then (2 / 3, 4 / 3) else (4 / 3, 2 / 3)

/-- The exact partial-decay orbit in W10-G E4. -/
theorem phase_step (b : Bool) : diamondStep (1 / 2) 1 0 (phase b) = phase (!b) := by
  cases b <;> norm_num [phase, diamondStep, update]

theorem phase_distinct : phase false ≠ phase true := by
  norm_num [phase]

theorem phase_total (b : Bool) : total (phase b) = 4 := by
  cases b <;> norm_num [phase, total]

theorem phase_nonnegative (b : Bool) : 0 ≤ (phase b).1 ∧ 0 ≤ (phase b).2 := by
  cases b <;> norm_num [phase]

/-- E4 strengthened to any real-valued strict descent measure on the orbit. -/
theorem no_strict_descent_on_cycle :
    ¬ ∃ V : Diamond → ℝ, ∀ b, V (diamondStep (1 / 2) 1 0 (phase b)) < V (phase b) := by
  rintro ⟨V, h⟩
  have h₀ := h false
  have h₁ := h true
  rw [phase_step] at h₀ h₁
  exact (lt_asymm h₀ h₁)

/-- Single mandatory link, or equal loads/thresholds on the unique two-link
path of E5: inactive links have no source of replenishment. -/
def thresholdStep (δ η θ a : ℚ) : ℚ :=
  update δ η a (if θ ≤ a then 1 else 0)

theorem inactive_stays_inactive {δ η θ a : ℚ}
    (hδ : 0 ≤ δ) (hδ1 : δ ≤ 1) (ha : 0 ≤ a) (hinactive : a < θ) :
    0 ≤ thresholdStep δ η θ a ∧ thresholdStep δ η θ a < θ := by
  have h : ¬ θ ≤ a := not_le.mpr hinactive
  simp only [thresholdStep, ite_eq_right h, update, mul_zero, add_zero]
  constructor
  · exact mul_nonneg (sub_nonneg.mpr hδ1) ha
  · have := mul_nonneg hδ ha
    nlinarith

theorem inactive_forever {δ η θ a : ℚ}
    (hδ : 0 ≤ δ) (hδ1 : δ ≤ 1) (ha : 0 ≤ a) (hinactive : a < θ) (n : ℕ) :
    0 ≤ (thresholdStep δ η θ)^[n] a ∧ (thresholdStep δ η θ)^[n] a < θ := by
  induction n with
  | zero => exact ⟨ha, hinactive⟩
  | succ n ih =>
    rw [Function.iterate_succ_apply']
    exact inactive_stays_inactive hδ hδ1 ih.1 ih.2

theorem zero_absorbing {δ η θ : ℚ} (hθ : 0 < θ) : thresholdStep δ η θ 0 = 0 := by
  simp [thresholdStep, update, not_le.mpr hθ]

/-- E5's capacity boundary for a strictly positive maintained fixed point.
At this scalar specialization necessity and sufficiency are exact. -/
theorem positive_fixed_iff {δ η θ : ℚ} (hδ : 0 < δ) (hη : 0 < η) :
    (∃ a, 0 < a ∧ thresholdStep δ η θ a = a) ↔ θ ≤ η / δ := by
  constructor
  · rintro ⟨a, ha, hfix⟩
    unfold thresholdStep at hfix
    split_ifs at hfix with hactive
    · dsimp [update] at hfix
      have hcap : a = η / δ := (eq_div_iff hδ.ne').mpr (by nlinarith)
      rwa [hcap] at hactive
    · dsimp [update] at hfix
      have := mul_pos hδ ha
      nlinarith
  · intro hcap
    refine ⟨η / δ, div_pos hη hδ, ?_⟩
    simp only [thresholdStep, ite_eq_left hcap, update, mul_one]
    field_simp
    ring

theorem threshold_witness :
    thresholdStep (1 / 2) 1 (5 / 2) 3 = 5 / 2 ∧
    thresholdStep (1 / 2) 1 (5 / 2) (5 / 2) = 9 / 4 ∧
    (∀ n, (thresholdStep (1 / 2) 1 (5 / 2))^[n] (9 / 4) < 5 / 2) ∧
    thresholdStep (1 / 2) 1 1 2 = 2 ∧ thresholdStep (1 / 2) 1 1 0 = 0 := by
  refine ⟨by norm_num [thresholdStep, update], by norm_num [thresholdStep, update],
    ?_, by norm_num [thresholdStep, update], by norm_num [thresholdStep, update]⟩
  intro n
  exact (inactive_forever (by norm_num) (by norm_num) (by norm_num) (by norm_num) n).2

end Maintenance

namespace Information

variable {X D T : Type*}

/-- A repair returns an admissible realization, not merely a target value.
There are no locality, algorithmic cost or reachability restrictions on it. -/
def Repairable (F : Set X) (damage : X → D) (target : X → T) : Prop :=
  ∃ repair : D → X, ∀ x ∈ F, repair (damage x) ∈ F ∧ target (repair (damage x)) = target x

/-- W10-J Theorem 2. Nonempty F supplies the off-image default; representative
choice proves existence, not a local implementation. -/
theorem repairable_iff (F : Set X) (damage : X → D) (target : X → T)
    (hne : F.Nonempty) : Repairable F damage target ↔
    ∀ x ∈ F, ∀ y ∈ F, damage x = damage y → target x = target y := by
  classical
  constructor
  · rintro ⟨repair, hr⟩ x hx y hy he
    rw [← (hr x hx).2, ← (hr y hy).2, he]
  · intro h
    obtain ⟨x₀, hx₀⟩ := hne
    let repair : D → X := fun d =>
      if hd : ∃ x ∈ F, damage x = d then Classical.choose hd else x₀
    refine ⟨repair, ?_⟩
    intro x hx
    have hd : ∃ y ∈ F, damage y = damage x := ⟨x, hx, rfl⟩
    simp only [repair, dite_eq_left hd]
    exact ⟨(Classical.choose_spec hd).1,
      h _ (Classical.choose_spec hd).1 x hx (Classical.choose_spec hd).2⟩

theorem no_repair_of_collision {F : Set X} {damage : X → D} {target : X → T}
    {x y : X} (hx : x ∈ F) (hy : y ∈ F) (hd : damage x = damage y)
    (ht : target x ≠ target y) : ¬ Repairable F damage target := by
  intro hr
  exact ht ((repairable_iff F damage target ⟨x, hx⟩).mp hr x hx y hy hd)

/-- Rule COPY vs NOT at a fixed false source: erasing the rule loses the
target bit. Keeping a record of the rule permits uniform reconstruction. -/
theorem rule_erasure_boundary :
    ¬ Repairable (Set.univ : Set Bool) (fun _ => false) id ∧
    Repairable (Set.univ : Set Bool) id id := by
  constructor
  · exact no_repair_of_collision (x := false) (y := true) (by trivial) (by trivial) rfl (by decide)
  · exact ⟨id, fun _ _ => ⟨Set.mem_univ _, rfl⟩⟩

/-- A conserved total erases the phase of an actual maintenance orbit. -/
theorem aggregate_cannot_repair_phase :
    ¬ Repairable (Set.univ : Set Bool) (fun b => Maintenance.total (Maintenance.phase b)) id := by
  apply no_repair_of_collision (x := false) (y := true) (by trivial) (by trivial)
  · rw [Maintenance.phase_total, Maintenance.phase_total]
  · decide

def phaseRecord (b : Bool) : Bool := decide ((Maintenance.phase b).1 < 1)

theorem phaseRecord_exact (b : Bool) : phaseRecord b = b := by
  cases b <;> norm_num [phaseRecord, Maintenance.phase]

/-- One observed threshold bit is enough to restore the phase, whereas the
aggregate is not. This is a reconstruction map, not endogenous self-repair. -/
theorem phase_record_repairs : Repairable (Set.univ : Set Bool) phaseRecord id := by
  refine ⟨id, fun b _ => ⟨Set.mem_univ _, ?_⟩⟩
  exact phaseRecord_exact b

abbrev Input (b : ℕ) := Fin b → Bool
abbrev Role (b : ℕ) := Input b → Bool

theorem role_count (b : ℕ) : Fintype.card (Role b) = 2 ^ (2 ^ b) := by
  simp [Role, Input]

/-- W10-J Theorem 1(3), for any supplied family of deterministic binary roles.
There is no limit on the number of event indices outside the finite sample. -/
theorem role_cap {E : Type*} (b : ℕ) (roles : E → Role b) (events : Finset E) :
    (events.image roles).card ≤ 2 ^ (2 ^ b) := by
  classical
  simpa [role_count] using (Finset.card_le_univ (events.image roles))

/-- Finite fan-in formulas provide an explicit operational specialization of
roles. The syntax has no free constants; b=0 has no terms. -/
inductive Formula (b : ℕ) where
  | var : Fin b → Formula b
  | neg : Formula b → Formula b
  | conj : Formula b → Formula b → Formula b
  | disj : Formula b → Formula b → Formula b
  deriving DecidableEq

def Formula.eval {b : ℕ} : Formula b → Role b
  | .var i => fun x => x i
  | .neg f => fun x => !(f.eval x)
  | .conj f g => fun x => f.eval x && g.eval x
  | .disj f g => fun x => f.eval x || g.eval x

theorem formula_role_cap {b : ℕ} (fs : Finset (Formula b)) :
    (fs.image Formula.eval).card ≤ 2 ^ (2 ^ b) := role_cap b Formula.eval fs

def fourFormulas : Finset (Formula 1) :=
  {.var 0, .neg (.var 0), .conj (.var 0) (.neg (.var 0)), .disj (.var 0) (.neg (.var 0))}

theorem one_bit_role_sharp : (fourFormulas.image Formula.eval).card = 2 ^ (2 ^ 1) := by
  decide

inductive Rule where
  | supplied : Bool → Rule
  | copy : Rule
  | neg : Rule
  deriving DecidableEq

def Rule.eval : Rule → Bool → Bool
  | .supplied b, _ => b
  | .copy, b => b
  | .neg, b => !b

def Rule.cost : Rule → ℕ
  | .supplied _ => 1
  | _ => 0

/-- The same declared three-event chain, with two possible presentations. -/
abbrev Presentation := Bool × Rule × Rule

def completed (p : Presentation) : Bool × Bool × Bool :=
  let x := p.2.1.eval p.1
  (p.1, x, p.2.2.eval x)

def supportCount (p : Presentation) : ℕ := 1 + p.2.1.cost + p.2.2.cost
def constructed : Presentation := (false, .neg, .neg)
def supplied : Presentation := (false, .supplied true, .supplied false)

theorem presentation_witness :
    completed constructed = (false, true, false) ∧
    completed supplied = completed constructed ∧
    supportCount constructed = 1 ∧ supportCount supplied = 3 := by decide

theorem support_not_determined_by_completion :
    ¬ ∃ count : (Bool × Bool × Bool) → ℕ, ∀ p, count (completed p) = supportCount p := by
  rintro ⟨count, h⟩
  have h₁ := h constructed
  have h₂ := h supplied
  rw [presentation_witness.2.1] at h₂
  rw [presentation_witness.2.2.1] at h₁
  rw [presentation_witness.2.2.2] at h₂
  omega

end Information

end CausalFabric.Wave11Formal
