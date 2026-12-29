import Mathlib

open Classical
set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Sustained Organization Stage 3: bounded-class tradeoff frontiers and general non-identifiability -/

namespace NecessaryOrganization
namespace Stage3

structure Res where
  components : Nat
  memory_bits : Nat
  communication_degree : Nat
  causal_depth : Nat
  shared_organization : Nat
deriving DecidableEq, Repr

def leRes (r s : Res) : Prop :=
  r.components ≤ s.components ∧ r.memory_bits ≤ s.memory_bits ∧
  r.communication_degree ≤ s.communication_degree ∧ r.causal_depth ≤ s.causal_depth ∧
  r.shared_organization ≤ s.shared_organization

lemma leRes_refl (r : Res) : leRes r r := by
  unfold leRes; omega

lemma leRes_trans {a b c : Res} (h1 : leRes a b) (h2 : leRes b c) : leRes a c := by
  unfold leRes at *; omega

lemma leRes_antisymm {a b : Res} (h1 : leRes a b) (h2 : leRes b a) : a = b := by
  rcases a with ⟨a1, a2, a3, a4, a5⟩
  rcases b with ⟨b1, b2, b3, b4, b5⟩
  unfold leRes at h1 h2
  simp at h1 h2
  rcases h1 with ⟨h1a, h1b, h1c, h1d, h1e⟩
  rcases h2 with ⟨h2a, h2b, h2c, h2d, h2e⟩
  have e1 : a1 = b1 := Nat.le_antisymm h1a h2a
  have e2 : a2 = b2 := Nat.le_antisymm h1b h2b
  have e3 : a3 = b3 := Nat.le_antisymm h1c h2c
  have e4 : a4 = b4 := Nat.le_antisymm h1d h2d
  have e5 : a5 = b5 := Nat.le_antisymm h1e h2e
  simp [e1, e2, e3, e4, e5]

def rank (r : Res) : Nat :=
  r.components + r.memory_bits + r.communication_degree + r.causal_depth + r.shared_organization

lemma rank_lt_of_le_ne {a b : Res} (h : leRes a b) (hne : a ≠ b) : rank a < rank b := by
  rcases a with ⟨a1, a2, a3, a4, a5⟩
  rcases b with ⟨b1, b2, b3, b4, b5⟩
  change a1 + a2 + a3 + a4 + a5 < b1 + b2 + b3 + b4 + b5
  unfold leRes at h
  simp at h
  rcases h with ⟨h1, h2, h3, h4, h5⟩
  have hsome : a1 < b1 ∨ a2 < b2 ∨ a3 < b3 ∨ a4 < b4 ∨ a5 < b5 := by
    by_contra hno
    have hge1 : b1 ≤ a1 := by
      by_contra hc; exact hno (Or.inl (by omega))
    have hge2 : b2 ≤ a2 := by
      by_contra hc; exact hno (Or.inr (Or.inl (by omega)))
    have hge3 : b3 ≤ a3 := by
      by_contra hc; exact hno (Or.inr (Or.inr (Or.inl (by omega))))
    have hge4 : b4 ≤ a4 := by
      by_contra hc; exact hno (Or.inr (Or.inr (Or.inr (Or.inl (by omega)))))
    have hge5 : b5 ≤ a5 := by
      by_contra hc; exact hno (Or.inr (Or.inr (Or.inr (Or.inr (by omega)))))
    apply hne
    have e1 := Nat.le_antisymm h1 hge1
    have e2 := Nat.le_antisymm h2 hge2
    have e3 := Nat.le_antisymm h3 hge3
    have e4 := Nat.le_antisymm h4 hge4
    have e5 := Nat.le_antisymm h5 hge5
    simp [e1, e2, e3, e4, e5]
  rcases hsome with hlt | hlt | hlt | hlt | hlt <;> omega

/-- A Pareto-minimal satisfying resource point: satisfying, in the bounded class, and no
strictly smaller satisfying point in the class. -/
def ParetoMinimal (P : Finset Res) (prop : Res → Prop) (r : Res) : Prop :=
  r ∈ P ∧ prop r ∧ ∀ s ∈ P, prop s → leRes s r → leRes r s

lemma paretoMinimal_iff_no_strict_smaller (P : Finset Res) (prop : Res → Prop) (r : Res) :
    ParetoMinimal P prop r ↔ r ∈ P ∧ prop r ∧ ∀ s ∈ P, prop s → leRes s r → s = r := by
  unfold ParetoMinimal
  constructor
  · intro h
    refine ⟨h.1, h.2.1, ?_⟩
    intro s hs hps hle
    exact leRes_antisymm hle (h.2.2 s hs hps hle)
  · intro h
    refine ⟨h.1, h.2.1, ?_⟩
    intro s hs hps hle
    have hsr : s = r := h.2.2 s hs hps hle
    rw [hsr]
    exact leRes_refl r

lemma exists_paretoMinimal_below (P : Finset Res) (prop : Res → Prop) :
    ∀ s : Res, s ∈ P → prop s → ∃ r : Res, r ∈ P ∧ prop r ∧ leRes r s ∧ ParetoMinimal P prop r := by
  have aux : ∀ n : Nat, ∀ s : Res, rank s = n → s ∈ P → prop s →
      ∃ r : Res, r ∈ P ∧ prop r ∧ leRes r s ∧ ParetoMinimal P prop r := by
    intro n
    induction n using Nat.strong_induction_on with
    | ind n ih =>
      intro s hrank hs hps
      by_cases hsmall : ∃ t : Res, t ∈ P ∧ prop t ∧ leRes t s ∧ t ≠ s
      · rcases hsmall with ⟨t, htP, htprop, htle, htne⟩
        have hlt : rank t < n := by
          have := rank_lt_of_le_ne htle htne
          simpa [hrank] using this
        rcases ih (rank t) hlt t rfl htP htprop with ⟨r, hrP, hrprop, hrle_t, hmin⟩
        exact ⟨r, hrP, hrprop, leRes_trans hrle_t htle, hmin⟩
      · refine ⟨s, hs, hps, leRes_refl s, ?_⟩
        refine ⟨hs, hps, ?_⟩
        intro t htP htprop htle
        by_cases hts : t = s
        · rw [hts]; exact leRes_refl s
        · exact False.elim (hsmall ⟨t, htP, htprop, htle, hts⟩)
  intro s hs hps
  exact aux (rank s) s rfl hs hps

/-- A componentwise lower bound on all satisfying points in the bounded class. -/
def LowerBound (P : Finset Res) (prop : Res → Prop) (L : Res) : Prop :=
  ∀ r ∈ P, prop r → leRes L r

/-- A lower bound tested only on Pareto-minimal points. -/
def FrontierLowerBound (P : Finset Res) (prop : Res → Prop) (L : Res) : Prop :=
  ∀ r ∈ P, prop r → ParetoMinimal P prop r → leRes L r

/-- Characterization linking resource lower bounds to the Pareto frontier: for every
finite bounded class, a componentwise resource lower bound for all satisfying points is
equivalent to a lower bound on every Pareto-minimal satisfying point. -/
theorem frontier_lower_bound_characterization (P : Finset Res) (prop : Res → Prop) (L : Res) :
    LowerBound P prop L ↔ FrontierLowerBound P prop L := by
  constructor
  · intro h r hr hp _; exact h r hr hp
  · intro h s hs hp
    rcases exists_paretoMinimal_below P prop s hs hp with ⟨r, hrP, hrprop, hrle, hmin⟩
    exact leRes_trans (h r hrP hrprop hmin) hrle

/-- Finite bounded-class entries: each (resource point, property holds) pair. -/
def PresentAt (E : Finset (Res × Bool)) (r : Res) : Prop :=
  ∃ b : Bool, (r, b) ∈ E

def NecessaryAt (E : Finset (Res × Bool)) (r : Res) : Prop :=
  PresentAt E r ∧ ∀ b : Bool, (r, b) ∈ E → b = true

def SufficientAt (E : Finset (Res × Bool)) (r : Res) : Prop :=
  ∃ b : Bool, (r, b) ∈ E ∧ b = true

def UpwardSufficientAt (E : Finset (Res × Bool)) (r : Res) : Prop :=
  ∀ s : Res, leRes r s → ∀ b : Bool, (s, b) ∈ E → b = true

lemma necessaryAt_iff_no_failing (E : Finset (Res × Bool)) (r : Res) :
    NecessaryAt E r ↔ PresentAt E r ∧ ¬ ∃ b : Bool, (r, b) ∈ E ∧ b = false := by
  unfold NecessaryAt
  constructor
  · intro h
    refine ⟨h.1, ?_⟩
    intro hf
    rcases hf with ⟨b, hb, hbf⟩
    have := h.2 b hb
    rw [hbf] at this
    exact Bool.noConfusion this
  · intro h
    refine ⟨h.1, ?_⟩
    intro b hb
    cases b
    · exact False.elim (h.2 ⟨false, hb, rfl⟩)
    · rfl

lemma upwardSufficient_iff_no_failing_above (E : Finset (Res × Bool)) (r : Res) :
    UpwardSufficientAt E r ↔ ∀ s : Res, leRes r s → ∀ b : Bool, (s, b) ∈ E → b ≠ false := by
  unfold UpwardSufficientAt
  constructor
  · intro h s hs b hb
    have := h s hs b hb
    rw [this]
    decide
  · intro h s hs b hb
    have := h s hs b hb
    cases b
    · exact False.elim (this rfl)
    · rfl

lemma upwardSufficient_implies_sufficient (E : Finset (Res × Bool)) (r : Res)
    (h : UpwardSufficientAt E r) (hp : PresentAt E r) : SufficientAt E r := by
  rcases hp with ⟨b, hb⟩
  exact ⟨b, hb, h r (leRes_refl r) b hb⟩

/-- Concrete bounded-class demo with two incomparable Pareto-minimal points. -/
def rA : Res := ⟨1, 2, 0, 1, 0⟩
def rB : Res := ⟨2, 2, 1, 1, 0⟩
def rC : Res := ⟨1, 4, 0, 1, 0⟩
def rD : Res := ⟨2, 4, 1, 2, 0⟩
def rE : Res := ⟨1, 2, 1, 2, 0⟩
def demoPoints : Finset Res := {rA, rB, rC, rD, rE}
def demoProp (r : Res) : Prop := r.memory_bits ≥ 2 ∧ r.communication_degree ≥ 1 ∧ r.causal_depth ≥ 1

lemma demo_mem_iff (s : Res) :
    s ∈ demoPoints ↔ s = rA ∨ s = rB ∨ s = rC ∨ s = rD ∨ s = rE := by
  simp [demoPoints]

lemma demo_pareto_frontier_has_two_incomparable_points :
    ParetoMinimal demoPoints demoProp rB ∧ ParetoMinimal demoPoints demoProp rE ∧
    ¬ ParetoMinimal demoPoints demoProp rD ∧ rB ≠ rE ∧ ¬ leRes rB rE ∧ ¬ leRes rE rB := by
  have hA_fail : ¬ demoProp rA := by simp [demoProp, rA]
  have hC_fail : ¬ demoProp rC := by simp [demoProp, rC]
  have hB_prop : demoProp rB := by simp [demoProp, rB]
  have hD_prop : demoProp rD := by simp [demoProp, rD]
  have hE_prop : demoProp rE := by simp [demoProp, rE]
  have hB_mem : rB ∈ demoPoints := by simp [demoPoints]
  have hD_mem : rD ∈ demoPoints := by simp [demoPoints]
  have hE_mem : rE ∈ demoPoints := by simp [demoPoints]
  have hminB : ∀ s ∈ demoPoints, demoProp s → leRes s rB → leRes rB s := by
    intro s hs hps hle
    rw [demo_mem_iff] at hs
    rcases hs with rfl | rfl | rfl | rfl | rfl
    · exact False.elim (hA_fail hps)
    · exact leRes_refl rB
    · exact False.elim (hC_fail hps)
    · unfold leRes at hle ⊢; simp [rB, rD] at hle ⊢
    · unfold leRes at hle ⊢; simp [rB, rE] at hle ⊢
  have hminE : ∀ s ∈ demoPoints, demoProp s → leRes s rE → leRes rE s := by
    intro s hs hps hle
    rw [demo_mem_iff] at hs
    rcases hs with rfl | rfl | rfl | rfl | rfl
    · exact False.elim (hA_fail hps)
    · unfold leRes at hle ⊢; simp [rB, rE] at hle ⊢
    · exact False.elim (hC_fail hps)
    · unfold leRes at hle ⊢; simp [rD, rE] at hle ⊢
    · exact leRes_refl rE
  have hD_not : ¬ ParetoMinimal demoPoints demoProp rD := by
    intro h
    have hle : leRes rB rD := by unfold leRes; simp [rB, rD]
    have hle2 : leRes rD rB := h.2.2 rB hB_mem hB_prop hle
    have hEq : rB = rD := leRes_antisymm hle hle2
    simp [rD, rB] at hEq
  refine ⟨⟨hB_mem, hB_prop, hminB⟩, ⟨hE_mem, hE_prop, hminE⟩, hD_not, ?_, ?_, ?_⟩
  · simp [rB, rE]
  · unfold leRes; simp [rB, rE]
  · unfold leRes; simp [rE, rB]

lemma demo_lower_bound_rA : LowerBound demoPoints demoProp rA := by
  intro s hs hp
  rw [demo_mem_iff] at hs
  rcases hs with rfl | rfl | rfl | rfl | rfl
  · exact leRes_refl rA
  · unfold leRes; simp [rA, rB]
  · exact False.elim (by simp [demoProp, rC] at hp)
  · unfold leRes; simp [rA, rD]
  · unfold leRes; simp [rA, rE]

lemma demo_rB_not_lower_bound : ¬ LowerBound demoPoints demoProp rB := by
  intro h
  have hple : demoProp rE := by simp [demoProp, rE]
  have hmem : rE ∈ demoPoints := by simp [demoPoints]
  have hle := h rE hmem hple
  unfold leRes at hle
  simp [rB, rE] at hle

lemma demo_frontier_lower_bound_equivalence :
    LowerBound demoPoints demoProp rA ↔ FrontierLowerBound demoPoints demoProp rA :=
  frontier_lower_bound_characterization demoPoints demoProp rA

def demoClass : Finset (Res × Bool) :=
  {(rA, true), (rA, false), (rB, true), (rE, false)}

lemma demo_classification :
    NecessaryAt demoClass rB ∧ SufficientAt demoClass rB ∧
    ¬ NecessaryAt demoClass rA ∧ SufficientAt demoClass rA ∧
    ¬ SufficientAt demoClass rE ∧ ¬ NecessaryAt demoClass rE := by
  unfold NecessaryAt SufficientAt PresentAt
  decide

/-- General Moore machine over finite state space of size n. -/
structure Machine (n : Nat) where
  start : Fin n
  step : Fin n → Bool → Fin n
  out : Fin n → Bool

def run {n : Nat} (M : Machine n) : Fin n → List Bool → Fin n
  | s, [] => s
  | s, a :: w => run M (M.step s a) w

def runState {n : Nat} (M : Machine n) (w : List Bool) : Fin n :=
  run M M.start w

def trace {n : Nat} (M : Machine n) (s : Fin n) : List Bool → List Bool
  | [] => [M.out s]
  | a :: w => M.out s :: trace M (M.step s a) w

def TraceAgreeUpTo {n1 n2 : Nat} (M1 : Machine n1) (M2 : Machine n2) (k : Nat) : Prop :=
  ∀ w : List Bool, w.length ≤ k → trace M1 M1.start w = trace M2 M2.start w

/-- Transcript produced by a deterministic adaptive query strategy with budget b.
The strategy sees the list of previously asked query words and may stop by returning none. -/
def transcriptN {n : Nat} (M : Machine n) (strat : List (List Bool) → Option (List Bool)) :
    Nat → List (List Bool × List Bool)
  | 0 => []
  | b + 1 =>
    let hist := transcriptN M strat b
    match strat (hist.map Prod.fst) with
    | none => hist
    | some q => hist ++ [(q, trace M M.start q)]

/-- General non-identifiability theorem: if two machines agree on every word of length at
most k, then every deterministic adaptive strategy that only asks words of length at most
k and uses any finite budget obtains exactly the same transcript on both machines. -/
theorem adaptive_query_nonidentifiability {n1 n2 : Nat} (M1 : Machine n1) (M2 : Machine n2)
    (k : Nat) (h : TraceAgreeUpTo M1 M2 k)
    (strat : List (List Bool) → Option (List Bool))
    (hstrat : ∀ hist q, strat hist = some q → q.length ≤ k) :
    ∀ b : Nat, transcriptN M1 strat b = transcriptN M2 strat b := by
  intro b
  induction b with
  | zero => rfl
  | succ b ih =>
    unfold transcriptN
    rw [ih]
    cases hs : strat ((transcriptN M2 strat b).map Prod.fst) with
    | none => simp [hs]
    | some q =>
      have hq : q.length ≤ k := hstrat _ q hs
      have ht : trace M1 M1.start q = trace M2 M2.start q := h q hq
      simp [hs, ht]

/-- Concrete toggle machine with 2 reachable states. -/
def w1 : Machine 2 :=
  { start := 0,
    step := fun s _ => if s = 0 then 1 else 0,
    out := fun s => if s = 1 then true else false }

/-- Same toggle behavior on states 0 and 1, plus an unreachable absorbing state 2. -/
def w2 : Machine 3 :=
  { start := 0,
    step := fun s _ => if s = 0 then 1 else if s = 1 then 0 else 2,
    out := fun s => if s = 1 then true else false }

lemma w1_step0 (a : Bool) : w1.step 0 a = 1 := by simp [w1]
lemma w1_step1 (a : Bool) : w1.step 1 a = 0 := by simp [w1]
lemma w1_out0 : w1.out 0 = false := by simp [w1]
lemma w1_out1 : w1.out 1 = true := by simp [w1]
lemma w2_step0 (a : Bool) : w2.step 0 a = 1 := by simp [w2]
lemma w2_step1 (a : Bool) : w2.step 1 a = 0 := by simp [w2]
lemma w2_out0 : w2.out 0 = false := by simp [w2]
lemma w2_out1 : w2.out 1 = true := by simp [w2]

lemma w_traces_equal_all_words (w : List Bool) :
    trace w1 (0 : Fin 2) w = trace w2 (0 : Fin 3) w ∧
    trace w1 (1 : Fin 2) w = trace w2 (1 : Fin 3) w := by
  induction w with
  | nil => simp [trace, w1, w2]
  | cons a rest ih =>
    simp only [trace]
    constructor
    · rw [w1_out0, w2_out0, w1_step0, w2_step0]
      exact congrArg (fun t => false :: t) ih.2
    · rw [w1_out1, w2_out1, w1_step1, w2_step1]
      exact congrArg (fun t => true :: t) ih.1

lemma w2_step_never_two (s : Fin 3) (hs : s ≠ 2) (a : Bool) : w2.step s a ≠ 2 := by
  fin_cases s <;> simp [w2] at hs ⊢

lemma w2_run_never_two (s : Fin 3) (hs : s ≠ 2) (w : List Bool) : run w2 s w ≠ 2 := by
  induction w generalizing s with
  | nil => simpa [run] using hs
  | cons a rest ih =>
    exact ih (w2.step s a) (w2_step_never_two s hs a)

theorem concrete_nonidentifiability :
    (∀ w : List Bool, trace w2 w2.start w = trace w1 w1.start w) ∧
    TraceAgreeUpTo w1 w2 6 ∧
    Fintype.card (Fin 2) ≠ Fintype.card (Fin 3) ∧
    (∀ w : List Bool, runState w2 w ≠ (2 : Fin 3)) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro w
    simpa [w1, w2] using (w_traces_equal_all_words w).1.symm
  · intro w _
    simpa [w1, w2] using (w_traces_equal_all_words w).1
  · decide
  · intro w
    exact w2_run_never_two 0 (by decide) w

theorem concrete_adaptive_transcript_equality
    (strat : List (List Bool) → Option (List Bool))
    (hstrat : ∀ hist q, strat hist = some q → q.length ≤ 6) (b : Nat) :
    transcriptN w1 strat b = transcriptN w2 strat b :=
  adaptive_query_nonidentifiability w1 w2 6 (fun w _ => by simpa [w1, w2] using (w_traces_equal_all_words w).1) strat hstrat b

end Stage3
end NecessaryOrganization

#print axioms NecessaryOrganization.Stage3.leRes_antisymm
#print axioms NecessaryOrganization.Stage3.rank_lt_of_le_ne
#print axioms NecessaryOrganization.Stage3.paretoMinimal_iff_no_strict_smaller
#print axioms NecessaryOrganization.Stage3.exists_paretoMinimal_below
#print axioms NecessaryOrganization.Stage3.frontier_lower_bound_characterization
#print axioms NecessaryOrganization.Stage3.necessaryAt_iff_no_failing
#print axioms NecessaryOrganization.Stage3.upwardSufficient_iff_no_failing_above
#print axioms NecessaryOrganization.Stage3.upwardSufficient_implies_sufficient
#print axioms NecessaryOrganization.Stage3.demo_pareto_frontier_has_two_incomparable_points
#print axioms NecessaryOrganization.Stage3.demo_frontier_lower_bound_equivalence
#print axioms NecessaryOrganization.Stage3.demo_classification
#print axioms NecessaryOrganization.Stage3.adaptive_query_nonidentifiability
#print axioms NecessaryOrganization.Stage3.concrete_nonidentifiability
#print axioms NecessaryOrganization.Stage3.concrete_adaptive_transcript_equality
