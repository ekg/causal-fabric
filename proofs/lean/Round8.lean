import Contextual
import Round7

/-!
# Round-8 partial-observation / feedback contextual-realization core

This file formalizes a narrow, Mathlib-free core of the Round-8 Track-C
theorem for time-invariant interaction/interface regions with partial
observation and output feedback, on top of `Contextual.lean` and
`Round7.lean` (Lean 4.37.1 core only).

## Model

* `ObsMachine n I L` is a time-invariant deterministic Mealy interface with
  `n` states, input alphabet `I`, and per-step observation output
  `out : Fin n → I → Option L`.  There is no layer index or hidden global
  clock: `step` and `out` are functions of `(state, input)` only.
* An observation output `some l` is a specified observed label `l`; `none` is
  the declared free / don't-care (`DC`) symbol of the partial-observation
  schedule.  A machine run `M.run x w` is the list of `Option L` symbols along
  input word `w`.
* `SpecMatches target repl` is the declared partial-observation validity
  relation: every position where the source specifies `some l` must be matched
  by `some l` in the replacement; positions where the source is `none` impose
  no constraint.  `SpecCompatible p q` says two partial residual rows have no
  conflicting specified labels.
* `FeedbackStrategy I L := List (Option L) → I` maps the (reverse
  chronological) observed output history to the next input.  `closedLoop M F h
  x` is the resulting length-`h` observed trace of the deterministic feedback
  loop (well-defined because every transition is total).
* A finite-horizon context `E : Context I` is the declared list of admissible
  input words.  `obsResidualEq M E x y` is literal equality of observation-symbol
  runs on all words in `E.words`.

## Formalized statements

* Observed residual quotient (`obsQuotientMachine`, `obsQuotientMachine_realizes`)
  and the exact lower bound `obs_contextual_minimum_state_count` for arbitrary
  literal replacements on any suffix-closed context from a transition-closed
  state set.
* `totalObserved_specRealizes_iff_obsRealizes` and
  `totalObserved_minimum_state_count`: if the source observation is total on
  the context (no `none` symbols), partial-spec replacement and literal
  observed replacement coincide, so the quotient is exact for arbitrary
  partial-observation replacements too.
* Partial-observation strict gap (`hiddenWitness_quotient_gap`,
  `hiddenWitness_bitGap`): a two-state machine with a hidden/free output step
  has literal residual class count `2` (1 bit) but a one-state `SpecRealizes`
  replacement (0 bits).
* Incompatible states cannot share a replacement state
  (`incompatible_need_two`), the conflicting witness has exact spec minimum
  two states (`conflictWitness_exactMin`), and compatibility is not transitive
  (`compatChain_not_transitive`), matching the classical Paull–Unger/Pfleeger
  closed-cover obstruction.
* Feedback invariance (`feedback_residual_invariance`,
  `obsEqAll_iff_feedbackAll`, `feedback_window_iff_obsResidualEq`): for
  deterministic time-invariant observed machines, equality under every
  adaptive history-dependent feedback strategy is exactly equality on all
  fixed input words.  Feedback/adaptivity adds no distinguishing power beyond
  open-loop observed residuals.
* Clock/interface persistent-bit corollaries use `Round7.ceilLog2`
  (`interfaceBits_one`, `interfaceBits_two`, `interfaceBits_mono`); the model
  itself has no free layer clock.

## Scope

The quotient/realization core is for the literal residual relation with a
finite suffix-closed word context.  The partial-spec relation's general minimum
state count is the minimum clique cover of the incompatibility graph, which is
not formalized here; only the total-observation collapse, the finite strict-gap
witness, the incompatible-pair lower bound, and non-transitivity are proved.
The feedback strategy observes the full `Option L` symbol history; delayed
feedback, blocking/quiescence, nondeterministic regions, and runtime costs are
outside this file.  The abstract definitions are generic in `L`; concrete
witnesses use `L = Bool`.  No Mathlib, no `sorry`, no `admit`.
-/

namespace ContextualProofs
namespace Round8

/-! ## Time-invariant partially observed machines -/

/-- A time-invariant deterministic Mealy interface with observed output
alphabet `Option L`: `some l` is a specified observation, `none` is the free /
don't-care (`DC`) symbol. -/
structure ObsMachine (n : Nat) (I L : Type) where
  step : Fin n → I → Fin n
  out : Fin n → I → Option L

namespace ObsMachine

/-- Observed run on an input word. -/
def run {n : Nat} {I L : Type} (M : ObsMachine n I L) (x : Fin n) :
    List I → List (Option L)
  | [] => []
  | a :: w => M.out x a :: run M (M.step x a) w

@[simp] theorem run_nil {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (x : Fin n) : M.run x [] = [] := rfl

@[simp] theorem run_cons {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (x : Fin n) (a : I) (w : List I) :
    M.run x (a :: w) = M.out x a :: M.run (M.step x a) w := rfl

theorem run_length {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (x : Fin n) (w : List I) : (M.run x w).length = w.length := by
  induction w generalizing x with
  | nil => rfl
  | cons a w ih => simp [run, ih]

end ObsMachine

/-! ## Partial observation and compatibility -/

/-- Partial-observation validity: every position where the source specifies
`some l` must be matched by `some l` in the replacement; `none` is free. -/
def SpecMatches {L : Type} : List (Option L) → List (Option L) → Prop
  | [], _ => True
  | some l :: t, some l' :: r => l = l' ∧ SpecMatches t r
  | none :: t, _ :: r => SpecMatches t r
  | _, _ => False

theorem specMatches_getElem? {L : Type} :
    ∀ {p r : List (Option L)}, SpecMatches p r →
      ∀ (i : Nat) (l : L), p[i]? = some (some l) → r[i]? = some (some l) := by
  intro p
  induction p with
  | nil =>
      intro r h i l hp
      simp at hp
  | cons a pt ih =>
      intro r h i l hp
      cases r with
      | nil =>
          cases a with
          | none => simp [SpecMatches] at h
          | some l' => simp [SpecMatches] at h
      | cons b rt =>
          cases a with
          | none =>
              simp only [SpecMatches] at h
              cases i with
              | zero => simp at hp
              | succ i' =>
                  simp only [List.getElem?_cons_succ] at hp ⊢
                  exact ih h i' l hp
          | some l' =>
              cases b with
              | none => simp [SpecMatches] at h
              | some l'' =>
                  simp only [SpecMatches] at h
                  rcases h with ⟨heq, htail⟩
                  cases i with
                  | zero =>
                      simp only [List.getElem?_cons_zero, Option.some.injEq] at hp ⊢
                      have hl : l' = l := by simpa using hp
                      rw [← heq, hl]
                  | succ i' =>
                      simp only [List.getElem?_cons_succ] at hp ⊢
                      exact ih htail i' l hp

/-- Two partial residual rows are compatible when they never specify different
labels at the same position. -/
def SpecCompatible {L : Type} (p q : List (Option L)) : Prop :=
  ∀ (i : Nat) (l₁ l₂ : L),
    p[i]? = some (some l₁) → q[i]? = some (some l₂) → l₁ = l₂

theorem specCompatible_refl {L : Type} (p : List (Option L)) :
    SpecCompatible p p :=
  fun i l₁ l₂ h₁ h₂ => by
    rw [h₁] at h₂
    exact Option.some.inj (Option.some.inj h₂)

theorem specCompatible_symm {L : Type} {p q : List (Option L)}
    (h : SpecCompatible p q) : SpecCompatible q p :=
  fun i l₁ l₂ hp hq => (h i l₂ l₁ hq hp).symm

theorem specCompatible_of_common_specMatches {L : Type}
    {p q r : List (Option L)} (hp : SpecMatches p r) (hq : SpecMatches q r) :
    SpecCompatible p q :=
  fun i l₁ l₂ h1 h2 =>
    have hr1 := specMatches_getElem? hp i l₁ h1
    have hr2 := specMatches_getElem? hq i l₂ h2
    Option.some.inj (Option.some.inj (hr1.symm.trans hr2))

/-- A list of observation symbols has no free (`none`) step. -/
def AllSpecified {L : Type} : List (Option L) → Prop
  | [] => True
  | some _ :: t => AllSpecified t
  | none :: _ => False

/-- Partial-observation realization of a source machine by an arbitrary
replacement with the same observation alphabet, under `SpecMatches`. -/
def SpecRealizes {n : Nat} {I L : Type} (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (m : Nat) (M' : ObsMachine m I L) : Prop :=
  ∀ x ∈ S, ∃ y : Fin m, ∀ w ∈ E.words,
    SpecMatches (M.run x w) (M'.run y w)

/-- The source observation on the context is total: no trajectory step is
free (`none`). -/
def TotalObservedOn {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (E : Context I) (S : List (Fin n)) : Prop :=
  ∀ x ∈ S, ∀ w ∈ E.words, AllSpecified (M.run x w)

@[simp] theorem specMatches_nil_left {L : Type} (q : List (Option L)) :
    SpecMatches [] q := trivial

@[simp] theorem specMatches_some_some {L : Type} (l l' : L)
    (t r : List (Option L)) :
    SpecMatches (some l :: t) (some l' :: r) ↔ l = l' ∧ SpecMatches t r :=
  Iff.rfl

/-! ## Feedback strategies and closed loop -/

/-- An adaptive feedback strategy maps the reverse-chronological observed output
history to the next input symbol. -/
abbrev FeedbackStrategy (I L : Type) := List (Option L) → I

/-- Run the deterministic feedback loop for `h` steps from state `x` with a
given reverse-chronological output history. -/
def closedLoopAux {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (F : FeedbackStrategy I L) : Nat → Fin n → List (Option L) → List (Option L)
  | 0, _, _ => []
  | h + 1, x, hist =>
      let a := F hist
      let y := M.out x a
      y :: closedLoopAux M F h (M.step x a) (y :: hist)

/-- Closed-loop observed trace of horizon `h` from state `x` with empty
history. -/
def closedLoop {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (F : FeedbackStrategy I L) (h : Nat) (x : Fin n) : List (Option L) :=
  closedLoopAux M F h x []

theorem closedLoopAux_length {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (F : FeedbackStrategy I L) (h : Nat) (x : Fin n)
    (hist : List (Option L)) :
    (closedLoopAux M F h x hist).length = h := by
  induction h generalizing x hist with
  | zero => rfl
  | succ h ih => simp [closedLoopAux, ih]

theorem closedLoop_length {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (F : FeedbackStrategy I L) (h : Nat) (x : Fin n) :
    (closedLoop M F h x).length = h :=
  closedLoopAux_length M F h x []

@[simp] theorem closedLoopAux_succ {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (F : FeedbackStrategy I L) (h : Nat)
    (x : Fin n) (hist : List (Option L)) :
    closedLoopAux M F (h + 1) x hist =
      M.out x (F hist) :: closedLoopAux M F h (M.step x (F hist))
        (M.out x (F hist) :: hist) := rfl

/-! ## Feedback invariance of observed residual equivalence -/

/-- Bounded observed equality on all fixed input words of length at most `h`. -/
def ObsEqBounded {n : Nat} {I L : Type} (M : ObsMachine n I L) (x y : Fin n)
    (h : Nat) : Prop :=
  ∀ w : List I, w.length ≤ h → M.run x w = M.run y w

/-- Exact-length observed equality on all fixed input words of length `h`. -/
def ObsEqLen {n : Nat} {I L : Type} (M : ObsMachine n I L) (x y : Fin n)
    (h : Nat) : Prop :=
  ∀ w : List I, w.length = h → M.run x w = M.run y w

theorem obsRun_step_eq {n : Nat} {I L : Type} (M : ObsMachine n I L)
    {x y : Fin n} {h : Nat} (hbeh : ObsEqBounded M x y (h + 1)) (a : I) :
    ObsEqBounded M (M.step x a) (M.step y a) h := by
  intro w hw
  have hcons := hbeh (a :: w) (by simp; omega)
  simp only [ObsMachine.run_cons] at hcons
  exact (List.cons.injEq _ _ _ _).mp hcons |>.2

theorem obsRun_head_eq {n : Nat} {I L : Type} (M : ObsMachine n I L)
    {x y : Fin n} {h : Nat} (hbeh : ObsEqBounded M x y (h + 1)) (a : I) :
    M.out x a = M.out y a := by
  have hcons := hbeh [a] (by simp)
  simp only [ObsMachine.run_cons, ObsMachine.run_nil] at hcons
  exact (List.cons.injEq _ _ _ _).mp hcons |>.1

/-- A fixed input word is realized by a constant feedback strategy that reads
its symbol at the current history length (falling back to `d` after the end). -/
def constStrategy {I L : Type} (w : List I) (d : I) : FeedbackStrategy I L :=
  fun hist => (w[hist.length]?).getD d

theorem closedLoopAux_constStrategy {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (w : List I) (d : I) :
    ∀ (h : Nat) (x : Fin n) (hist : List (Option L)),
      hist.length + h ≤ w.length →
      closedLoopAux M (constStrategy w d) h x hist =
        M.run x ((w.drop hist.length).take h) := by
  intro h
  induction h with
  | zero =>
      intro x hist _
      rfl
  | succ h ih =>
      intro x hist hlen
      have ht : hist.length < w.length := by omega
      have hget : w[hist.length]? = some w[hist.length] :=
        List.getElem?_eq_getElem ht
      have hF : constStrategy w d hist = w[hist.length] := by
        simp [constStrategy, hget]
      have hdrop : w.drop hist.length =
          w[hist.length] :: w.drop (hist.length + 1) :=
        List.drop_eq_getElem_cons ht
      have htake : (w.drop hist.length).take (h + 1) =
          w[hist.length] :: (w.drop (hist.length + 1)).take h := by
        rw [hdrop, List.take_cons (Nat.succ_pos h)]
        simp
      rw [closedLoopAux_succ, hF, htake, ObsMachine.run_cons]
      congr 1
      have hlen' : (M.out x (w[hist.length]) :: hist).length + h
          ≤ w.length := by
        simp only [List.length_cons]
        omega
      have hih := ih (M.step x (w[hist.length]))
        (M.out x (w[hist.length]) :: hist) hlen'
      simpa [List.length_cons] using hih

theorem closedLoop_constStrategy_eq_run {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (x : Fin n) (w : List I) (d : I) :
    closedLoop M (constStrategy w d) w.length x = M.run x w := by
  unfold closedLoop
  have h := closedLoopAux_constStrategy M w d w.length x [] (by simp)
  simpa using h

/-- Forward direction: open-loop observed equality on words of length at most
`h` makes every adaptive feedback strategy agree at horizon `h`. -/
theorem closedLoopAux_eq_of_obsEqBounded {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (F : FeedbackStrategy I L) {x y : Fin n}
    {h : Nat} (hbeh : ObsEqBounded M x y h) (hist : List (Option L)) :
    closedLoopAux M F h x hist = closedLoopAux M F h y hist := by
  induction h generalizing x y hist with
  | zero => rfl
  | succ h ih =>
      have hhead := obsRun_head_eq M hbeh (F hist)
      have hstep := obsRun_step_eq M hbeh (F hist)
      rw [closedLoopAux_succ, closedLoopAux_succ, hhead]
      congr 1
      exact ih hstep (M.out y (F hist) :: hist)

theorem closedLoop_eq_of_obsEqBounded {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (F : FeedbackStrategy I L) {x y : Fin n}
    {h : Nat} (hbeh : ObsEqBounded M x y h) :
    closedLoop M F h x = closedLoop M F h y :=
  closedLoopAux_eq_of_obsEqBounded M F hbeh []

/-- Backward direction: feedback equality at horizon `h` for every strategy
implies exact observed equality on all fixed words of length `h`. -/
theorem obsEqLen_of_feedbackEq {n : Nat} {I L : Type} (M : ObsMachine n I L)
    {x y : Fin n} {h : Nat} (d : I)
    (hfb : ∀ F : FeedbackStrategy I L,
      closedLoop M F h x = closedLoop M F h y) :
    ObsEqLen M x y h := by
  intro w hw
  have hconv := hfb (constStrategy w d)
  rw [← hw] at hconv
  rw [closedLoop_constStrategy_eq_run M x w d,
      closedLoop_constStrategy_eq_run M y w d] at hconv
  exact hconv

/-- Feedback invariance: for a time-invariant deterministic observed machine,
agreement under every adaptive history-dependent feedback strategy up to horizon
`h` is exactly open-loop observed equality on all fixed input words of length
at most `h`.  Adaptivity adds no distinguishing power. -/
theorem feedback_residual_invariance {n : Nat} {I L : Type}
    (M : ObsMachine n I L) {x y : Fin n} {h : Nat} (d : I) :
    ObsEqBounded M x y h ↔
      ∀ k ≤ h, ∀ F : FeedbackStrategy I L,
        closedLoop M F k x = closedLoop M F k y := by
  constructor
  · intro hbeh k hk F
    apply closedLoop_eq_of_obsEqBounded M F
    intro w hw
    exact hbeh w (Nat.le_trans hw hk)
  · intro hfb w hw
    have hfbk : ∀ F : FeedbackStrategy I L,
        closedLoop M F w.length x = closedLoop M F w.length y :=
      fun F => hfb w.length hw F
    exact obsEqLen_of_feedbackEq M d hfbk w rfl

/-- Unbounded feedback invariance: all fixed-word observed equality is exactly
equality under every finite-horizon adaptive feedback strategy. -/
theorem obsEqAll_iff_feedbackAll {n : Nat} {I L : Type}
    (M : ObsMachine n I L) {x y : Fin n} (d : I) :
    (∀ w : List I, M.run x w = M.run y w) ↔
      ∀ (h : Nat) (F : FeedbackStrategy I L),
        closedLoop M F h x = closedLoop M F h y := by
  constructor
  · intro hbeh h F
    apply closedLoop_eq_of_obsEqBounded M F
    intro w _
    exact hbeh w
  · intro hfb w
    have hfbk : ∀ k ≤ w.length, ∀ F : FeedbackStrategy I L,
        closedLoop M F k x = closedLoop M F k y :=
      fun k _ F => hfb k F
    have hb := (feedback_residual_invariance M d).mpr hfbk
    exact hb w (Nat.le_refl _)

/-! ## Observed residual equivalence on a finite context -/

/-- Literal observed behavior of state `x` on the context words. -/
def obsBehavior {n : Nat} {I L : Type} (M : ObsMachine n I L) (E : Context I)
    (x : Fin n) : List (List (Option L)) :=
  E.words.map (fun w => M.run x w)

/-- Literal observed residual equivalence on the context. -/
def obsResidualEq {n : Nat} {I L : Type} (M : ObsMachine n I L) (E : Context I)
    (x y : Fin n) : Prop :=
  obsBehavior M E x = obsBehavior M E y

theorem obsResidualEq_iff_words {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (E : Context I) (x y : Fin n) :
    obsResidualEq M E x y ↔ ∀ w ∈ E.words, M.run x w = M.run y w := by
  unfold obsResidualEq obsBehavior
  exact List.map_inj_left

theorem obsResidualEq_refl {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (E : Context I) (x : Fin n) : obsResidualEq M E x x := rfl

theorem obsResidualEq_symm {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (E : Context I) {x y : Fin n} (h : obsResidualEq M E x y) :
    obsResidualEq M E y x := h.symm

theorem obsResidualEq_trans {n : Nat} {I L : Type} (M : ObsMachine n I L)
    (E : Context I) {x y z : Fin n} (hxy : obsResidualEq M E x y)
    (hyz : obsResidualEq M E y z) : obsResidualEq M E x z := hxy.trans hyz

/-- Feedback residual equivalence on a context that exactly covers the words of
length at most `h` equals literal observed residual equivalence on that
context.  This links the open-loop quotient relation to adaptive feedback. -/
theorem feedback_window_iff_obsResidualEq {n : Nat} {I L : Type}
    (M : ObsMachine n I L) {x y : Fin n} {h : Nat} (d : I) (E : Context I)
    (hE : ∀ w : List I, w.length ≤ h ↔ w ∈ E.words) :
    obsResidualEq M E x y ↔
      ∀ k ≤ h, ∀ F : FeedbackStrategy I L,
        closedLoop M F k x = closedLoop M F k y := by
  constructor
  · intro hres
    apply (feedback_residual_invariance M d).mp
    intro w hw
    exact (obsResidualEq_iff_words M E x y).mp hres w ((hE w).mp hw)
  · intro hfb
    rw [obsResidualEq_iff_words]
    intro w hw
    have hb := (feedback_residual_invariance M d).mpr hfb
    exact hb w ((hE w).mpr hw)

/-! ## Basic matching lemmas -/

theorem specMatches_of_eq {L : Type} {p q : List (Option L)} (h : p = q) :
    SpecMatches p q := by
  subst h
  induction p with
  | nil => trivial
  | cons a t ih =>
      cases a with
      | none =>
          cases t with
          | nil => simp [SpecMatches]
          | cons b t' => exact ih
      | some l =>
          cases t with
          | nil => simp [SpecMatches]
          | cons b t' => exact ⟨rfl, ih⟩

theorem specMatches_eq_of_allSpecified {L : Type} :
    ∀ {p r : List (Option L)}, p.length = r.length →
      AllSpecified p → SpecMatches p r → p = r := by
  intro p
  induction p with
  | nil =>
      intro r hlen _ _
      have hr : r = [] := List.eq_nil_of_length_eq_zero hlen.symm
      rw [hr]
  | cons a pt ih =>
      intro r hlen htot hm
      cases a with
      | none => exact False.elim htot
      | some l =>
          cases r with
          | nil => simp at hlen
          | cons b rt =>
              cases b with
              | none => simp [SpecMatches] at hm
              | some l' =>
                  simp only [SpecMatches] at hm
                  rcases hm with ⟨heq, htail⟩
                  have hlen' : pt.length = rt.length := by
                    simp only [List.length_cons] at hlen
                    omega
                  have htot' : AllSpecified pt := htot
                  have hpt := ih hlen' htot' htail
                  subst hpt
                  rw [heq]

/-- Literal observed realization by an arbitrary replacement with the same
observation alphabet `L`. -/
def ObsRealizes {n : Nat} {I L : Type} (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (m : Nat) (M' : ObsMachine m I L) : Prop :=
  ∀ x ∈ S, ∃ y : Fin m, ∀ w ∈ E.words, M'.run y w = M.run x w

theorem specRealizes_of_obsRealizes {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (E : Context I) (S : List (Fin n)) (m : Nat)
    (M' : ObsMachine m I L) (h : ObsRealizes M E S m M') :
    SpecRealizes M E S m M' := by
  intro x hx
  rcases h x hx with ⟨y, hy⟩
  exact ⟨y, fun w hw => specMatches_of_eq (hy w hw).symm⟩

theorem obsRealizes_of_specRealizes_of_total {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (E : Context I) (S : List (Fin n)) (m : Nat)
    (M' : ObsMachine m I L) (htot : TotalObservedOn M E S)
    (hspec : SpecRealizes M E S m M') :
    ObsRealizes M E S m M' := by
  intro x hx
  rcases hspec x hx with ⟨y, hy⟩
  refine ⟨y, ?_⟩
  intro w hw
  have hall := htot x hx w hw
  have hm := hy w hw
  have hlen : (M.run x w).length = (M'.run y w).length := by
    rw [ObsMachine.run_length, ObsMachine.run_length]
  have heq := specMatches_eq_of_allSpecified hlen hall hm
  exact heq.symm

theorem totalObserved_specRealizes_iff_obsRealizes {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (E : Context I) (S : List (Fin n)) (m : Nat)
    (M' : ObsMachine m I L) (htot : TotalObservedOn M E S) :
    SpecRealizes M E S m M' ↔ ObsRealizes M E S m M' :=
  ⟨obsRealizes_of_specRealizes_of_total M E S m M' htot,
   specRealizes_of_obsRealizes M E S m M'⟩

/-! ## Observed residual quotient and realization theorem -/

section Quotient

variable {n : Nat} {I L : Type} [BEq L] [LawfulBEq L]

/-- Distinct literal observed residual classes on the state list `S`. -/
def obsClasses (M : ObsMachine n I L) (E : Context I) (S : List (Fin n)) :
    List (List (List (Option L))) :=
  (S.map (fun x => obsBehavior M E x)).eraseDups

abbrev obsClassCount (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) : Nat :=
  (obsClasses M E S).length

theorem obsClasses_nodup (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) : (obsClasses M E S).Nodup :=
  list_nodup_eraseDups _

theorem obsBehavior_mem_classes (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) {x : Fin n} (hx : x ∈ S) :
    obsBehavior M E x ∈ obsClasses M E S := by
  rw [obsClasses, List.mem_eraseDups]
  exact List.mem_map.mpr ⟨x, hx, rfl⟩

theorem obsClasses_subset_map (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) :
    obsClasses M E S ⊆ S.map (fun x => obsBehavior M E x) :=
  fun _ hb => List.mem_eraseDups.mp hb

theorem exists_state_of_mem_obsClasses (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) {b : List (List (Option L))} (hb : b ∈ obsClasses M E S) :
    ∃ x : Fin n, x ∈ S ∧ obsBehavior M E x = b := by
  rw [obsClasses, List.mem_eraseDups] at hb
  exact List.mem_map.mp hb

noncomputable def obsClassRep (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (i : Fin (obsClassCount M E S)) : Fin n :=
  Classical.choose (exists_state_of_mem_obsClasses M E S
    (List.get_mem (obsClasses M E S) i))

theorem obsClassRep_mem (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (i : Fin (obsClassCount M E S)) :
    obsClassRep M E S i ∈ S :=
  (Classical.choose_spec (exists_state_of_mem_obsClasses M E S
    (List.get_mem (obsClasses M E S) i))).1

theorem obsClassRep_behavior (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (i : Fin (obsClassCount M E S)) :
    obsBehavior M E (obsClassRep M E S i) = (obsClasses M E S).get i :=
  (Classical.choose_spec (exists_state_of_mem_obsClasses M E S
    (List.get_mem (obsClasses M E S) i))).2

theorem exists_obsClass_index (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) {x : Fin n} (hx : x ∈ S) :
    ∃ i : Fin (obsClassCount M E S),
      obsBehavior M E x = (obsClasses M E S).get i := by
  have hmem : obsBehavior M E x ∈ obsClasses M E S :=
    obsBehavior_mem_classes M E S hx
  rcases List.mem_iff_get.mp hmem with ⟨i, hi⟩
  exact ⟨i, hi.symm⟩

noncomputable def obsClassOf (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (x : Fin n) (hx : x ∈ S) : Fin (obsClassCount M E S) :=
  Classical.choose (exists_obsClass_index M E S hx)

theorem obsClassOf_spec (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (x : Fin n) (hx : x ∈ S) :
    obsBehavior M E x = (obsClasses M E S).get (obsClassOf M E S x hx) :=
  Classical.choose_spec (exists_obsClass_index M E S hx)

theorem obsClassOf_classRep (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (j : Fin (obsClassCount M E S)) :
    obsClassOf M E S (obsClassRep M E S j) (obsClassRep_mem M E S j) = j := by
  have hspec := obsClassOf_spec M E S (obsClassRep M E S j)
    (obsClassRep_mem M E S j)
  have hrep := obsClassRep_behavior M E S j
  have hget : (obsClasses M E S).get
        (obsClassOf M E S (obsClassRep M E S j) (obsClassRep_mem M E S j))
      = (obsClasses M E S).get j := by
    rw [← hspec, hrep]
  have hval : (obsClassOf M E S (obsClassRep M E S j)
      (obsClassRep_mem M E S j)).val = j.val := by
    rw [List.get_eq_getElem, List.get_eq_getElem] at hget
    exact (List.Nodup.getElem_inj (obsClasses_nodup M E S)).mp hget
  exact Fin.ext hval

theorem obsClassCount_le_stateCount (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) : obsClassCount M E S ≤ S.length := by
  have h := List.Nodup.length_le_of_subset (obsClasses_nodup M E S)
    (obsClasses_subset_map M E S)
  rw [List.length_map] at h
  exact h

theorem obsClassCount_pos_of_mem (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) {x : Fin n} (hx : x ∈ S) :
    0 < obsClassCount M E S := by
  have hmem := obsBehavior_mem_classes M E S hx
  exact List.length_pos_of_mem hmem

/-- Transition closure of the declared state list `S`. -/
def ObsTransitionClosed (M : ObsMachine n I L) (S : List (Fin n)) : Prop :=
  ∀ x ∈ S, ∀ a : I, M.step x a ∈ S

theorem obs_quotient_step_exists (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (hSclosed : ObsTransitionClosed M S)
    (hEsuf : E.SuffixClosed) (i : Fin (obsClassCount M E S)) (a : I) :
    ∃ j : Fin (obsClassCount M E S),
      ∀ w : List I, a :: w ∈ E.words →
        M.run (obsClassRep M E S j) w
          = M.run (M.step (obsClassRep M E S i) a) w := by
  have hz : M.step (obsClassRep M E S i) a ∈ S :=
    hSclosed (obsClassRep M E S i) (obsClassRep_mem M E S i) a
  rcases exists_obsClass_index M E S hz with ⟨j, hj⟩
  refine ⟨j, ?_⟩
  intro w hw
  have hwE : w ∈ E.words := hEsuf a w hw
  have hbeh : obsBehavior M E (M.step (obsClassRep M E S i) a)
      = obsBehavior M E (obsClassRep M E S j) := by
    rw [hj, ← obsClassRep_behavior M E S j]
  have heq := (obsResidualEq_iff_words M E
    (M.step (obsClassRep M E S i) a) (obsClassRep M E S j)).mp hbeh w hwE
  exact heq.symm

noncomputable def obsQuotientMachine (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (hSclosed : ObsTransitionClosed M S)
    (hEsuf : E.SuffixClosed) :
    ObsMachine (obsClassCount M E S) I L where
  step i a := Classical.choose
    (obs_quotient_step_exists M E S hSclosed hEsuf i a)
  out i a := M.out (obsClassRep M E S i) a

theorem obsQuotientMachine_realizes (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (hSclosed : ObsTransitionClosed M S)
    (hEsuf : E.SuffixClosed) :
    ObsRealizes M E S (obsClassCount M E S)
      (obsQuotientMachine M E S hSclosed hEsuf) := by
  let Q := obsQuotientMachine M E S hSclosed hEsuf
  have hrun : ∀ (w : List I) (x : Fin n) (i : Fin (obsClassCount M E S)),
      x ∈ S → obsBehavior M E x = (obsClasses M E S).get i →
      w ∈ E.words → Q.run i w = M.run x w := by
    intro w
    induction w with
    | nil =>
      intro x i _ _ _
      rfl
    | cons a ws ih =>
      intro x i hx hbeh hw
      have hwtail : ws ∈ E.words := hEsuf a ws hw
      have hrep : obsBehavior M E (obsClassRep M E S i)
          = (obsClasses M E S).get i :=
        obsClassRep_behavior M E S i
      have hxrep : obsBehavior M E x
          = obsBehavior M E (obsClassRep M E S i) := by
        rw [hbeh, hrep]
      have hrunx := (obsResidualEq_iff_words M E x
        (obsClassRep M E S i)).mp hxrep (a :: ws) hw
      have hcons := (List.cons.injEq _ _ _ _).mp hrunx
      have hout : M.out x a = M.out (obsClassRep M E S i) a := hcons.1
      have htail : M.run (M.step x a) ws
          = M.run (M.step (obsClassRep M E S i) a) ws := hcons.2
      let j : Fin (obsClassCount M E S) := Q.step i a
      have hj_spec : M.run (obsClassRep M E S j) ws
          = M.run (M.step (obsClassRep M E S i) a) ws :=
        Classical.choose_spec (obs_quotient_step_exists M E S hSclosed
          hEsuf i a) ws hw
      have ihj := ih (obsClassRep M E S j) j (obsClassRep_mem M E S j)
        (obsClassRep_behavior M E S j) hwtail
      change Q.out i a :: Q.run (Q.step i a) ws
        = M.out x a :: M.run (M.step x a) ws
      have houtQ : Q.out i a = M.out x a := by
        change M.out (obsClassRep M E S i) a = M.out x a
        exact hout.symm
      rw [houtQ]
      congr 1
      calc
        Q.run (Q.step i a) ws = Q.run j ws := rfl
        _ = M.run (obsClassRep M E S j) ws := ihj
        _ = M.run (M.step (obsClassRep M E S i) a) ws := hj_spec
        _ = M.run (M.step x a) ws := htail.symm
  intro x hx
  refine ⟨obsClassOf M E S x hx, ?_⟩
  have hbeh : obsBehavior M E x
      = (obsClasses M E S).get (obsClassOf M E S x hx) :=
    obsClassOf_spec M E S x hx
  intro w hw
  exact hrun w x (obsClassOf M E S x hx) hx hbeh hw

theorem obs_realization_lower_bound (M : ObsMachine n I L) (E : Context I)
    (S : List (Fin n)) (m : Nat) (M' : ObsMachine m I L)
    (hreal : ObsRealizes M E S m M') :
    obsClassCount M E S ≤ m := by
  let k := obsClassCount M E S
  let f : Fin k → Fin m := fun i =>
    Classical.choose (hreal (obsClassRep M E S i) (obsClassRep_mem M E S i))
  have hf_spec : ∀ i : Fin k, ∀ w ∈ E.words,
      M'.run (f i) w = M.run (obsClassRep M E S i) w := fun i =>
    Classical.choose_spec (hreal (obsClassRep M E S i)
      (obsClassRep_mem M E S i))
  have hinj : Function.Injective f := by
    intro i j hij
    have hbeh : obsBehavior M E (obsClassRep M E S i)
        = obsBehavior M E (obsClassRep M E S j) := by
      unfold obsBehavior
      apply List.map_congr_left
      intro w hw
      calc
        M.run (obsClassRep M E S i) w = M'.run (f i) w :=
          (hf_spec i w hw).symm
        _ = M'.run (f j) w := by rw [hij]
        _ = M.run (obsClassRep M E S j) w := hf_spec j w hw
    have hget : (obsClasses M E S).get i = (obsClasses M E S).get j := by
      rw [← obsClassRep_behavior M E S i, ← obsClassRep_behavior M E S j]
      exact hbeh
    have hval : i.val = j.val := by
      rw [List.get_eq_getElem, List.get_eq_getElem] at hget
      exact (List.Nodup.getElem_inj (obsClasses_nodup M E S)).mp hget
    exact Fin.ext hval
  exact fin_injective_le f hinj

/-- Finite-horizon observed quotient theorem: the literal residual class count
is attained by `obsQuotientMachine` and is a lower bound for every arbitrary
literal replacement on a suffix-closed context from a transition-closed state
list. -/
theorem obs_contextual_minimum_state_count (M : ObsMachine n I L)
    (E : Context I) (S : List (Fin n)) (hSclosed : ObsTransitionClosed M S)
    (hEsuf : E.SuffixClosed) :
    (∃ Q : ObsMachine (obsClassCount M E S) I L,
        ObsRealizes M E S (obsClassCount M E S) Q) ∧
      ∀ (m : Nat) (M' : ObsMachine m I L),
        ObsRealizes M E S m M' → obsClassCount M E S ≤ m :=
  ⟨⟨obsQuotientMachine M E S hSclosed hEsuf,
      obsQuotientMachine_realizes M E S hSclosed hEsuf⟩,
   fun _ _ h => obs_realization_lower_bound M E S _ _ h⟩

theorem obsQuotientMachine_specRealizes (M : ObsMachine n I L)
    (E : Context I) (S : List (Fin n)) (hSclosed : ObsTransitionClosed M S)
    (hEsuf : E.SuffixClosed) :
    SpecRealizes M E S (obsClassCount M E S)
      (obsQuotientMachine M E S hSclosed hEsuf) :=
  specRealizes_of_obsRealizes M E S (obsClassCount M E S)
    (obsQuotientMachine M E S hSclosed hEsuf)
    (obsQuotientMachine_realizes M E S hSclosed hEsuf)

/-- Total-observation collapse: when the source has no free (`none`) observed
steps on the context, the literal quotient class count is exact for arbitrary
partial-observation replacements under `SpecMatches`. -/
theorem totalObserved_minimum_state_count (M : ObsMachine n I L)
    (E : Context I) (S : List (Fin n)) (hSclosed : ObsTransitionClosed M S)
    (hEsuf : E.SuffixClosed) (htot : TotalObservedOn M E S) :
    (∃ Q : ObsMachine (obsClassCount M E S) I L,
        SpecRealizes M E S (obsClassCount M E S) Q) ∧
      ∀ (m : Nat) (M' : ObsMachine m I L),
        SpecRealizes M E S m M' → obsClassCount M E S ≤ m := by
  constructor
  · exact ⟨obsQuotientMachine M E S hSclosed hEsuf,
      obsQuotientMachine_specRealizes M E S hSclosed hEsuf⟩
  · intro m M' hspec
    have hobs : ObsRealizes M E S m M' :=
      (totalObserved_specRealizes_iff_obsRealizes M E S m M' htot).mp hspec
    exact obs_realization_lower_bound M E S m M' hobs

end Quotient

/-! ## Partial-observation witnesses and cost separation -/

/-- Persistent interface bits under the declared time-invariant accounting:
`ceil (log2 m)` for `m` states; the model carries no free layer clock. -/
def interfaceBits (m : Nat) : Nat := Round7.ceilLog2 m

theorem interfaceBits_mono {a b : Nat} (ha : 0 < a) (h : a ≤ b) :
    interfaceBits a ≤ interfaceBits b :=
  Round7.ceilLog2_mono ha h

theorem interfaceBits_one : interfaceBits 1 = 0 := Round7.ceilLog2_one

theorem interfaceBits_two : interfaceBits 2 = 1 := Round7.ceilLog2_two

def state0 : Fin 2 := ⟨0, by decide⟩

def state1 : Fin 2 := ⟨1, by decide⟩

def twoStates : List (Fin 2) := [state0, state1]

/-- One-step context `{ε, ()}`; suffix-closed and contains the single input word. -/
def oneStepContext : Context Unit := { words := [[], [()]] }

theorem oneStepContext_suffixClosed : oneStepContext.SuffixClosed := by
  intro a w hw
  cases a
  simp only [oneStepContext, List.mem_cons, List.mem_nil_iff, or_false] at hw ⊢
  rcases hw with h | h
  · cases h
  · injection h with _ hw'
    subst hw'
    simp

/-- Hidden-output witness: state 0 outputs the free symbol `none`, state 1
outputs `some true`; both self-loop. -/
def hiddenMachine : ObsMachine 2 Unit Bool where
  step x _ := x
  out x _ := if x.val = 0 then none else some true

theorem twoStates_transitionClosed_hidden :
    ObsTransitionClosed hiddenMachine twoStates := by
  intro x hx a
  simp [twoStates, state0, state1] at hx ⊢
  rcases hx with rfl | rfl <;> simp [hiddenMachine]

/-- A one-state replacement emitting `some true` at the only step. -/
def hiddenReplacement : ObsMachine 1 Unit Bool where
  step _ _ := ⟨0, by decide⟩
  out _ _ := some true

theorem hiddenWitness_classCount :
    obsClassCount hiddenMachine oneStepContext twoStates = 2 := by
  decide

theorem hiddenWitness_specRealizes :
    SpecRealizes hiddenMachine oneStepContext twoStates 1 hiddenReplacement := by
  intro x hx
  refine ⟨⟨0, by decide⟩, ?_⟩
  intro w hw
  simp only [twoStates, List.mem_cons, List.mem_nil_iff, or_false] at hx
  simp only [oneStepContext, List.mem_cons, List.mem_nil_iff, or_false] at hw
  rcases hx with rfl | rfl <;>
    (rcases hw with rfl | rfl <;>
      simp [hiddenMachine, hiddenReplacement, ObsMachine.run, SpecMatches, state0, state1])

/-- Strict partial-observation gap: the literal residual quotient has two
classes (1 bit), but a one-state partial-spec replacement (0 bits) realizes the
same one-step observed specification. -/
theorem hiddenWitness_quotient_gap :
    obsClassCount hiddenMachine oneStepContext twoStates = 2 ∧
      SpecRealizes hiddenMachine oneStepContext twoStates 1 hiddenReplacement :=
  ⟨hiddenWitness_classCount, hiddenWitness_specRealizes⟩

theorem hiddenWitness_bitGap :
    interfaceBits (obsClassCount hiddenMachine oneStepContext twoStates) = 1 ∧
      interfaceBits 1 = 0 :=
  ⟨by rw [hiddenWitness_classCount]; exact interfaceBits_two, interfaceBits_one⟩

/-! ## Incompatible states and non-transitive compatibility -/

theorem not_specCompatible_singletons {L : Type} {a b : L} (h : a ≠ b) :
    ¬ SpecCompatible [some a] [some b] := by
  intro hc
  exact h (hc 0 a b (by simp) (by simp))

theorem specCompatible_some_none {L : Type} (a : L) :
    SpecCompatible [some a] [none] := by
  intro i l₁ l₂ h1 h2
  cases i with
  | zero => simp at h2
  | succ i' => simp at h2

theorem specCompatible_none_some {L : Type} (b : L) :
    SpecCompatible [none] [some b] := by
  intro i l₁ l₂ h1 h2
  cases i with
  | zero => simp at h1
  | succ i' => simp at h1

/-- If two source states conflict on some context word, no replacement can map
them to the same state; in particular at least two replacement states are
needed. -/
theorem incompatible_need_two {n : Nat} {I L : Type}
    (M : ObsMachine n I L) (E : Context I) (S : List (Fin n))
    {x y : Fin n} (hx : x ∈ S) (hy : y ∈ S) {w : List I}
    (hw : w ∈ E.words)
    (hconf : ¬ SpecCompatible (M.run x w) (M.run y w))
    {m : Nat} (M' : ObsMachine m I L)
    (hreal : SpecRealizes M E S m M') : 2 ≤ m := by
  rcases Nat.lt_or_ge m 2 with hlt | hge
  · have hm : m = 0 ∨ m = 1 := by omega
    rcases hm with rfl | rfl
    · rcases hreal x hx with ⟨yx, _⟩
      exact absurd yx.isLt (by omega)
    · rcases hreal x hx with ⟨yx, hyx⟩
      rcases hreal y hy with ⟨yy, hyy⟩
      have hxy : yx = yy := Fin.ext (by omega)
      subst hxy
      exact False.elim (hconf (specCompatible_of_common_specMatches
        (hyx w hw) (hyy w hw)))
  · exact hge

/-- Conflicting-output witness: state 0 observed `some false`, state 1 observed
`some true`; both self-loop. -/
def conflictMachine : ObsMachine 2 Unit Bool where
  step x _ := x
  out x _ := if x.val = 0 then some false else some true

theorem conflictWitness_classCount :
    obsClassCount conflictMachine oneStepContext twoStates = 2 := by
  decide

theorem conflictWitness_conflict :
    ¬ SpecCompatible (conflictMachine.run state0 [()])
        (conflictMachine.run state1 [()]) := by
  have h := not_specCompatible_singletons (L := Bool) (a := false) (b := true)
    (by decide)
  simpa [conflictMachine, ObsMachine.run, state0, state1] using h

theorem conflictWitness_no_oneState (M' : ObsMachine 1 Unit Bool) :
    ¬ SpecRealizes conflictMachine oneStepContext twoStates 1 M' := by
  intro hreal
  have hneed := incompatible_need_two conflictMachine oneStepContext twoStates
    (x := state0) (y := state1)
    (by simp [twoStates, state0, state1]) (by simp [twoStates, state0, state1])
    (w := [()]) (by simp [oneStepContext])
    conflictWitness_conflict M' hreal
  omega

theorem conflictWitness_specRealizes_two :
    SpecRealizes conflictMachine oneStepContext twoStates 2 conflictMachine := by
  intro x hx
  refine ⟨x, ?_⟩
  intro w hw
  exact specMatches_of_eq rfl

/-- Exact spec-minimum for the conflicting witness: two states are achievable
and one is impossible. -/
theorem conflictWitness_exactMin :
    (∃ M' : ObsMachine 2 Unit Bool,
        SpecRealizes conflictMachine oneStepContext twoStates 2 M') ∧
      (∀ M' : ObsMachine 1 Unit Bool,
        ¬ SpecRealizes conflictMachine oneStepContext twoStates 1 M') :=
  ⟨⟨conflictMachine, conflictWitness_specRealizes_two⟩,
   conflictWitness_no_oneState⟩

/-- Three-state compatibility chain: `some false` is compatible with the free
`none` row, `none` is compatible with `some true`, but `some false` and
`some true` conflict. -/
def compatChainMachine : ObsMachine 3 Unit Bool where
  step x _ := x
  out x _ :=
    if x.val = 0 then some false
    else if x.val = 1 then none
    else some true

theorem compatChain_not_transitive :
    ∃ (M : ObsMachine 3 Unit Bool) (x y z : Fin 3) (w : List Unit),
      SpecCompatible (M.run x w) (M.run y w) ∧
      SpecCompatible (M.run y w) (M.run z w) ∧
      ¬ SpecCompatible (M.run x w) (M.run z w) := by
  refine ⟨compatChainMachine, ⟨0, by decide⟩, ⟨1, by decide⟩, ⟨2, by decide⟩,
    [()], ?_, ?_, ?_⟩
  · simpa [compatChainMachine, ObsMachine.run] using
      (specCompatible_some_none (L := Bool) false)
  · simpa [compatChainMachine, ObsMachine.run] using
      (specCompatible_none_some (L := Bool) true)
  · have h := not_specCompatible_singletons (L := Bool) (a := false) (b := true)
      (by decide)
    simpa [compatChainMachine, ObsMachine.run] using h

end Round8
end ContextualProofs
