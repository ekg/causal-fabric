import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Finset.Card

/-!
  Necessary Fabric Stage 1 — load-bearing operational definitions and theorems.

  Formalized operational semantics:
  * `LocalEvent n Q` reads a declared list of sites and writes exactly one site;
  * `applyEvent` / `runLocal` execute finite local-event words (no global clock);
  * `outputTrace` records the initial observation, the observation after every
    successful event, and a terminal disabled-event marker while retaining prior
    observations (matching Python `core.observation_trace` in structure);
  * `BehEq` / `Distinguishable` compare behaviors over all finite words;
  * `Restores` / `RestoresState` give behavioral and exact-state repair notions.

  Theorems proved:
  1. `recovery_preserves_distinct_damaged_states` — subset-S behavioral
     retention injection under a common repair word;
  2. `state_repair_preserves_distinct_damaged_states` — subset-S exact-state
     counterpart matching the Python finite witness condition;
  3. `repair_restores_empty_continuation` — operational correspondence;
  4. `generative_event_lower_bound` — any history accumulating `k` newly active
     roles in a local-event world (one-site writes) has at least `k` events;
  5. `generative_cost_lower_bound` — for any nonnegative per-event cost model
     with minimum cost `cmin`, accumulating `k` new active roles costs at least
     `k * cmin`.

  Mathlib is imported only for finite index sets/cardinalities used by the
  resource lower bound.  No custom axioms, `sorry`, `admit` or unsafe
  declarations are used.
-/

namespace NecessaryFabric.Stage1

/-- A local event over `n` sites with site values in `Q`. -/
structure LocalEvent (n : Nat) (Q : Type) where
  read : List (Fin n)
  write : Fin n
  /-- Given the values of the read sites in order and the old write-site value,
      return the new write-site value, or `none` if disabled. -/
  rule : List Q → Q → Option Q

/-- State of `n` sites, each carrying a value in `Q`. -/
abbrev LocalState (n : Nat) (Q : Type) := Fin n → Q

/-- Apply one local event: read only declared sites plus the write site; update
    only the write site. -/
def applyEvent {n : Nat} {Q : Type} (x : LocalState n Q) (e : LocalEvent n Q) :
    Option (LocalState n Q) :=
  match e.rule (e.read.map x) (x e.write) with
  | none => none
  | some q =>
      some (fun i => if i = e.write then q else x i)

/-- Execute a finite word of local events in order; `none` on the first
    disabled event.  A word is an asynchronous history, not a global tick. -/
def runLocal {n : Nat} {Q : Type} (x : LocalState n Q) :
    List (LocalEvent n Q) → Option (LocalState n Q)
  | [] => some x
  | e :: es =>
      match applyEvent x e with
      | none => none
      | some y => runLocal y es

/-- One entry of an observation trace: an observed projection after a
    successful event, or a disabled-event marker carrying the disabled event.
    The initial observation is prepended by `outputTrace`. -/
inductive TraceEntry (n : Nat) (Q : Type) (Obs : Type) where
  | obs : Obs → TraceEntry n Q Obs
  | disabled : LocalEvent n Q → TraceEntry n Q Obs

/-- Tail of the observation trace after the initial state: for every successful
    event, append the observation of the resulting state; on a disabled event,
    append a disabled marker and stop. -/
def outputTail {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x : LocalState n Q) : List (LocalEvent n Q) → List (TraceEntry n Q Obs)
  | [] => []
  | e :: es =>
      match applyEvent x e with
      | none => [TraceEntry.disabled e]
      | some y => TraceEntry.obs (obs y) :: outputTail obs y es

/-- Complete observable trace of a finite local-event word.  It records the
    initial observation, each successful-event observation, and a terminal
    disabled marker if an event is disabled, without duplicating the final
    observation or dropping earlier observations on disable. -/
def outputTrace {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x : LocalState n Q) (word : List (LocalEvent n Q)) : List (TraceEntry n Q Obs) :=
  TraceEntry.obs (obs x) :: outputTail obs x word

/-- Shorthand used by the behavioral definitions/theorems. -/
def output {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x : LocalState n Q) (word : List (LocalEvent n Q)) : List (TraceEntry n Q Obs) :=
  outputTrace obs x word

/-- Two states are behaviorally equivalent if every finite local-event word
    produces the same observation trace. -/
def BehEq {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x y : LocalState n Q) : Prop :=
  ∀ word : List (LocalEvent n Q), output obs x word = output obs y word

/-- Two states are behaviorally distinguishable if some finite word separates
    their observation traces. -/
def Distinguishable {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x y : LocalState n Q) : Prop :=
  ∃ word : List (LocalEvent n Q), output obs x word ≠ output obs y word

/-- Behavioral restoration: after the common repair word some reached state is
    behaviorally equivalent to the original state. -/
def Restores {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (repair : List (LocalEvent n Q)) (s : LocalState n Q) : Prop :=
  ∃ mid : LocalState n Q,
    runLocal (damage s) repair = some mid ∧ BehEq obs mid s

/-- Exact-state restoration condition matching the Python finite witness
    search: applying the common repair word returns the original state. -/
def RestoresState {n : Nat} {Q : Type} (damage : LocalState n Q → LocalState n Q)
    (repair : List (LocalEvent n Q)) (s : LocalState n Q) : Prop :=
  runLocal (damage s) repair = some s

/-- Behavioral retention injection on a declared subset `S`. -/
theorem recovery_preserves_distinct_damaged_states
    {n : Nat} {Q Obs : Type}
    (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (repair : List (LocalEvent n Q))
    (S : LocalState n Q → Prop)
    (hrestore : ∀ s : LocalState n Q, S s → Restores obs damage repair s)
    {s t : LocalState n Q}
    (hs : S s) (ht : S t)
    (hdist : Distinguishable obs s t) : damage s ≠ damage t := by
  intro hEq
  rcases hrestore s hs with ⟨midS, hrunS, hbehS⟩
  rcases hrestore t ht with ⟨midT, hrunT, hbehT⟩
  rw [hEq] at hrunS
  rw [hrunS] at hrunT
  injection hrunT with hmid
  subst hmid
  rcases hdist with ⟨w, hw⟩
  have hsame : output obs s w = output obs t w := (hbehS w).symm.trans (hbehT w)
  exact hw hsame

/-- Exact-state retention injection on a declared subset `S`. -/
theorem state_repair_preserves_distinct_damaged_states
    {n : Nat} {Q Obs : Type}
    (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (repair : List (LocalEvent n Q))
    (S : LocalState n Q → Prop)
    (hrestore : ∀ s : LocalState n Q, S s → RestoresState damage repair s)
    {s t : LocalState n Q}
    (hs : S s) (ht : S t)
    (hdist : Distinguishable obs s t) : damage s ≠ damage t := by
  intro hEq
  have hs' : runLocal (damage t) repair = some s := by
    rw [← hEq]
    exact hrestore s hs
  have ht' : runLocal (damage t) repair = some t := hrestore t ht
  rw [hs'] at ht'
  injection ht' with hst
  subst hst
  rcases hdist with ⟨w, hw⟩
  exact hw rfl

/-- Operational correspondence: behavioral restoration identifies a reached
    state whose empty-continuation trace equals the undamaged trace. -/
theorem repair_restores_empty_continuation
    {n : Nat} {Q Obs : Type}
    (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (repair : List (LocalEvent n Q))
    (s : LocalState n Q)
    (h : Restores obs damage repair s) :
    ∃ mid : LocalState n Q,
      runLocal (damage s) repair = some mid ∧
      output obs mid [] = output obs s [] := by
  rcases h with ⟨mid, hr, hb⟩
  exact ⟨mid, hr, hb []⟩

/-! ### Resource lower bounds for generative accumulation -/

/-- Sites whose value is marked active by a Boolean role predicate. -/
def activeSites {n : Nat} {Q : Type} (active : Q → Bool) (x : LocalState n Q) :
    Finset (Fin n) :=
  Finset.univ.filter (fun i => active (x i) = true)

/-- Number of active organizational roles in a state. -/
def activeCount {n : Nat} {Q : Type} (active : Q → Bool) (x : LocalState n Q) : Nat :=
  (activeSites active x).card

lemma applyEvent_eq_of_ne {n Q} (x : LocalState n Q) (e : LocalEvent n Q)
    (y : LocalState n Q) (h : applyEvent x e = some y) (i : Fin n)
    (hne : i ≠ e.write) : y i = x i := by
  unfold applyEvent at h
  split at h
  · simp at h
  · injection h with hy
    subst hy
    simp [hne]

lemma activeSites_applyEvent_subset {n Q} (active : Q → Bool) (x : LocalState n Q)
    (e : LocalEvent n Q) (y : LocalState n Q) (h : applyEvent x e = some y) :
    activeSites active y ⊆ insert e.write (activeSites active x) := by
  intro i hi
  by_cases hne : i = e.write
  · exact Finset.mem_insert.mpr (Or.inl hne)
  · apply Finset.mem_insert.mpr
    right
    simp only [activeSites, Finset.mem_filter, Finset.mem_univ, true_and] at hi ⊢
    have hval := applyEvent_eq_of_ne x e y h i hne
    simpa [hval] using hi

lemma applyEvent_activeCount_le {n Q} (active : Q → Bool) (x : LocalState n Q)
    (e : LocalEvent n Q) (y : LocalState n Q) (h : applyEvent x e = some y) :
    activeCount active y ≤ activeCount active x + 1 := by
  have hsub := activeSites_applyEvent_subset active x e y h
  have hcard : (activeSites active y).card ≤ (insert e.write (activeSites active x)).card :=
    Finset.card_le_card hsub
  have hins : (insert e.write (activeSites active x)).card ≤ (activeSites active x).card + 1 :=
    Finset.card_insert_le _ _
  exact le_trans hcard hins

lemma runLocal_activeCount_le {n Q} (active : Q → Bool) (x : LocalState n Q)
    (word : List (LocalEvent n Q)) (y : LocalState n Q)
    (h : runLocal x word = some y) :
    activeCount active y ≤ activeCount active x + word.length := by
  induction word generalizing x with
  | nil =>
      simp [runLocal] at h
      subst h
      simp
  | cons e es ih =>
      simp [runLocal] at h
      split at h
      · simp at h
      · rename_i x' hstep
        have h1 := applyEvent_activeCount_le active x e x' hstep
        have h2 := ih x' h
        calc activeCount active y ≤ activeCount active x' + es.length := h2
          _ ≤ (activeCount active x + 1) + es.length := Nat.add_le_add_right h1 _
          _ = activeCount active x + (es.length + 1) := by omega

/-- Generative accumulation lower bound: if a finite local-event word reaches a
    state with at least `k` more active organizational roles than the initial
    state, then the word has at least `k` local events (each event writes at
    most one site). -/
theorem generative_event_lower_bound
    {n Q} (active : Q → Bool) (s0 sT : LocalState n Q)
    (word : List (LocalEvent n Q)) (k : Nat)
    (hrun : runLocal s0 word = some sT)
    (hgoal : activeCount active s0 + k ≤ activeCount active sT) :
    k ≤ word.length := by
  have hbound := runLocal_activeCount_le active s0 word sT hrun
  omega

/-- Cost of a finite local-event word under an arbitrary natural-valued event
    cost model. -/
def wordCost {n Q} (cost : LocalEvent n Q → Nat) :
    List (LocalEvent n Q) → Nat
  | [] => 0
  | e :: es => cost e + wordCost cost es

lemma wordCost_lower_bound {n Q} (cost : LocalEvent n Q → Nat) (cmin : Nat)
    (hmin : ∀ e : LocalEvent n Q, cmin ≤ cost e) :
    ∀ word : List (LocalEvent n Q), cmin * word.length ≤ wordCost cost word
  | [] => by simp [wordCost]
  | e :: es => by
      have h1 : cmin ≤ cost e := hmin e
      have h2 : cmin * es.length ≤ wordCost cost es :=
        wordCost_lower_bound cost cmin hmin es
      calc cmin * (es.length + 1) = cmin * es.length + cmin := by
            rw [Nat.mul_add, Nat.mul_one]
        _ ≤ wordCost cost es + cost e := Nat.add_le_add h2 h1
        _ = cost e + wordCost cost es := Nat.add_comm _ _

/-- Weighted resource lower bound across cost models: accumulating `k` new
    active roles in a local-event world costs at least `k * cmin` under any
    nonnegative event cost model whose minimum event cost is `cmin`. -/
theorem generative_cost_lower_bound
    {n Q} (active : Q → Bool) (cost : LocalEvent n Q → Nat) (cmin : Nat)
    (hmin : ∀ e : LocalEvent n Q, cmin ≤ cost e)
    (s0 sT : LocalState n Q) (word : List (LocalEvent n Q)) (k : Nat)
    (hrun : runLocal s0 word = some sT)
    (hgoal : activeCount active s0 + k ≤ activeCount active sT) :
    k * cmin ≤ wordCost cost word := by
  have hk : k ≤ word.length :=
    generative_event_lower_bound active s0 sT word k hrun hgoal
  have hc : cmin * word.length ≤ wordCost cost word :=
    wordCost_lower_bound cost cmin hmin word
  have hkc : k * cmin ≤ word.length * cmin := Nat.mul_le_mul_right cmin hk
  have hcomm : word.length * cmin = cmin * word.length := Nat.mul_comm _ _
  rw [hcomm] at hkc
  exact le_trans hkc hc

end NecessaryFabric.Stage1
