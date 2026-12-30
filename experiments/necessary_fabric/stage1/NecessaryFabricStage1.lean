/-!
  Necessary Fabric Stage 1 — load-bearing operational definitions and theorems.

  This file formalizes the finite local-event semantics used by the Python
  operational layer:
  * `LocalEvent n Q` reads a listed set of sites and writes exactly one site;
  * `applyEvent` / `runLocal` are exact finite local-event words (no global clock);
  * `output` is the observable trace (initial projection, intermediate
    projections, and a terminal disabled marker) of a finite word;
  * `BehEq` and `Distinguishable` compare behaviors by all finite words;
  * `Restores` says a common repair word restores behavior after damage;
  * `RestoresState` says a common repair word restores the exact state after
    damage (the condition checked by the Python finite witness search).

  Two retention theorems are proved:
  * `recovery_preserves_distinct_damaged_states`: subset-`S` behavioral version;
  * `state_repair_preserves_distinct_damaged_states`: subset-`S` exact-state
    version matching the Python `_find_universal_repair` witness condition.

  Both are pure Lean with no imports.  The exact-state theorem is the literal
  operational-witness correspondence; the behavioral theorem is a stronger
  observational statement over arbitrary finite local-event words.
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

/-- Observable trace of a finite local-event word: initial observation,
    observations after every successful event, and a terminal `none` marker
    when an event is disabled.  This corresponds to the Python
    `core.observation_trace` behavior (final-state observation is the last
    `some` entry; disabled attempts are represented by `none`). -/
def outputTrace {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x : LocalState n Q) : List (LocalEvent n Q) → List (Option Obs)
  | [] => [some (obs x)]
  | e :: es =>
      match applyEvent x e with
      | none => [none]
      | some y => some (obs y) :: outputTrace obs y es

/-- Shorthand used by the theorems: observable behavior trace of a word. -/
def output {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x : LocalState n Q) (word : List (LocalEvent n Q)) : List (Option Obs) :=
  outputTrace obs x word

/-- Two states are behaviorally equivalent if every finite local-event word
    produces the same observable trace. -/
def BehEq {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x y : LocalState n Q) : Prop :=
  ∀ word : List (LocalEvent n Q), output obs x word = output obs y word

/-- Two states are behaviorally distinguishable if some finite word separates
    their observable traces. -/
def Distinguishable {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x y : LocalState n Q) : Prop :=
  ∃ word : List (LocalEvent n Q), output obs x word ≠ output obs y word

/-- A common repair word restores `s` in the behavioral sense after deterministic
    damage: some reached state is behaviorally equivalent to `s`. -/
def Restores {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (repair : List (LocalEvent n Q)) (s : LocalState n Q) : Prop :=
  ∃ mid : LocalState n Q,
    runLocal (damage s) repair = some mid ∧ BehEq obs mid s

/-- Exact-state restoration condition used by the Python finite witness search:
    applying the common repair word to the damaged state returns the original
    state exactly. -/
def RestoresState {n : Nat} {Q : Type} (damage : LocalState n Q → LocalState n Q)
    (repair : List (LocalEvent n Q)) (s : LocalState n Q) : Prop :=
  runLocal (damage s) repair = some s

/-- Behavioral retention injection theorem on a declared subset `S`: if one
    common repair word restores behavior for every state in `S` after damage,
    then damage preserves pairwise behavioral distinctions on `S`. -/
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

/-- Exact-state retention injection theorem on a declared subset `S`: if one
    common repair word returns every damaged state in `S` exactly to itself,
    then damage cannot collapse two behaviorally distinguishable states in `S`.
    This is the literal Lean counterpart of the Python finite witness condition
    `run_actions(damage(s), common_repair_word) == s`. -/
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

/-- Operational correspondence corollary: behavioral restoration identifies a
    reached state whose empty-continuation trace equals the undamaged trace. -/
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

end NecessaryFabric.Stage1
