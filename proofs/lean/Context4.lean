import Contextual

/-!
# Round-4 finite response-equality collapse and quotient-not-optimal witness

This file continues the Round-3 `Contextual.lean` development with a narrow,
self-contained formalization of two statements for finite deterministic Mealy
machines without Mathlib:

1. **Response-equality collapse.**  A declared context fixes a finite list of
   allowed input traces and an observation map `Bool → Bool`.  The response
   table of a machine on a declared list of initial states is the finite list
   of observed output traces on those words.  Over any allowed class of
   replacement machines (a predicate only on machine size and machine), the
   minimal state count realizing a response table depends only on that table:
   equal response tables give equal minimal costs.  Under the Round-3 suffix
   and transition-closure hypotheses the exact minimum over *all* machines is
   the Round-3 residual class count.

2. **Quotient-not-optimal witness.**  A full Mealy quotient of the source
   machine preserves raw interface behaviour, including unobserved inputs or
   outputs.  A 2-state source machine and a 1-state non-quotient replacement
   have identical declared response tables over a constrained-input context (and
   over a constant-observation context), while every quotient of the source has
   at least 2 states.  Hence a quotient of the source need not be optimal, and
   quotient-of-source cost is not determined by the declared response table
   alone.

All definitions are explicit and the theorem hypotheses are stated in the
declarations.  No Mathlib, no `sorryAx`, and no ambient claims about tensor or
operational complexity are made here.
-/

namespace ContextualProofs

namespace Context4

/-- Finite type of positions in the declared allowed-trace list. -/
abbrev TraceIndex {I : Type} (E : Context I) := Fin E.words.length

/-- A finite response table: one row per declared initial state, each row a
list of observed output words indexed by `E.words`. -/
abbrev Response : Type := List (List (List Bool))

def idObs : Bool → Bool := fun b => b

def constFalseObs : Bool → Bool := fun _ => false

/-- Observed output words of `M` from state `x` on every declared word of
`E`, in the order of `E.words`. -/
def observedBehavior {n : Nat} {I : Type} (obs : Bool → Bool) (M : Machine n I)
    (E : Context I) (x : Fin n) : List (List Bool) :=
  E.words.map (fun w => (M.run x w).map obs)

/-- Finite response table of `M` from the declared initial-state list `S`. -/
def responseTable {n : Nat} {I : Type} (obs : Bool → Bool) (M : Machine n I)
    (E : Context I) (S : List (Fin n)) : Response :=
  S.map (fun x => observedBehavior obs M E x)

/-- `M'` realizes response table `R` when it has a list of states whose
observed behaviours on the declared trace list equal the rows of `R`. -/
def RealizesResponseTable {m : Nat} {I : Type} (obs : Bool → Bool) (E : Context I)
    (R : Response) (M' : Machine m I) : Prop :=
  ∃ init : List (Fin m),
    init.map (fun y => observedBehavior obs M' E y) = R

/-- An allowed replacement class is any predicate on finite machines of a
fixed interface, independent of the particular source machine. -/
def AllowedClass (I : Type) := ∀ (m : Nat), Machine m I → Prop

def AllMachines (I : Type) : AllowedClass I := fun _ _ => True

def Achievable {I : Type} (obs : Bool → Bool) (E : Context I)
    (P : AllowedClass I) (R : Response) (m : Nat) : Prop :=
  ∃ M' : Machine m I, P m M' ∧ RealizesResponseTable obs E R M'

def MinimalCost {I : Type} (obs : Bool → Bool) (E : Context I)
    (P : AllowedClass I) (R : Response) (m : Nat) : Prop :=
  Achievable obs E P R m ∧ ∀ m' : Nat, Achievable obs E P R m' → m ≤ m'

theorem minimalCost_unique {I : Type} {obs : Bool → Bool} {E : Context I}
    {P : AllowedClass I} {R : Response} {m₁ m₂ : Nat}
    (h₁ : MinimalCost obs E P R m₁) (h₂ : MinimalCost obs E P R m₂) :
    m₁ = m₂ :=
  Nat.le_antisymm (h₁.2 m₂ h₂.1) (h₂.2 m₁ h₁.1)

/-- Exact response-equality collapse: the minimal state count over any
response-defined allowed class is a function of the response table. -/
theorem collapse_minimalCost_of_sameResponse {I : Type} {obs : Bool → Bool}
    {E : Context I} {P : AllowedClass I} {R₁ R₂ : Response}
    (hR : R₁ = R₂) (m : Nat) :
    MinimalCost obs E P R₁ m ↔ MinimalCost obs E P R₂ m := by
  rw [hR]

/-- Machine-level form: two machines with the same declared response table
have the same minimal state count over any response-defined allowed class. -/
theorem collapse_minimalCost_of_machineResponse {I : Type} {obs : Bool → Bool}
    {E : Context I} {P : AllowedClass I}
    {n₁ n₂ : Nat} (M₁ : Machine n₁ I) (M₂ : Machine n₂ I)
    (S₁ : List (Fin n₁)) (S₂ : List (Fin n₂))
    (hresp : responseTable obs M₁ E S₁ = responseTable obs M₂ E S₂)
    {m₁ m₂ : Nat}
    (h₁ : MinimalCost obs E P (responseTable obs M₁ E S₁) m₁)
    (h₂ : MinimalCost obs E P (responseTable obs M₂ E S₂) m₂) :
    m₁ = m₂ := by
  have h₂' : MinimalCost obs E P (responseTable obs M₁ E S₁) m₂ := by
    rw [hresp]
    exact h₂
  exact minimalCost_unique h₁ h₂'

theorem collapse_minimalCost_iff_of_machineResponse {I : Type} {obs : Bool → Bool}
    {E : Context I} {P : AllowedClass I}
    {n₁ n₂ : Nat} (M₁ : Machine n₁ I) (M₂ : Machine n₂ I)
    (S₁ : List (Fin n₁)) (S₂ : List (Fin n₂))
    (hresp : responseTable obs M₁ E S₁ = responseTable obs M₂ E S₂)
    (m : Nat) :
    MinimalCost obs E P (responseTable obs M₁ E S₁) m ↔
      MinimalCost obs E P (responseTable obs M₂ E S₂) m :=
  collapse_minimalCost_of_sameResponse hresp m

theorem responseTable_realizes_self {n : Nat} {I : Type} {obs : Bool → Bool}
    (M : Machine n I) (E : Context I) (S : List (Fin n)) :
    RealizesResponseTable obs E (responseTable obs M E S) M :=
  ⟨S, rfl⟩

theorem responseTable_length {n : Nat} {I : Type} {obs : Bool → Bool}
    (M : Machine n I) (E : Context I) (S : List (Fin n)) :
    (responseTable obs M E S).length = S.length := by
  simp [responseTable]

theorem list_map_id_local {α : Type} (l : List α) :
    l.map (fun x => x) = l := by
  induction l with
  | nil => rfl
  | cons a as ih =>
      simp [ih]

theorem list_map_map_local {α β γ : Type} (l : List α) (f : α → β) (g : β → γ) :
    (l.map f).map g = l.map (fun a => g (f a)) := by
  induction l with
  | nil => rfl
  | cons a as ih =>
      simp [ih]

theorem observedBehavior_id {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (x : Fin n) :
    observedBehavior idObs M E x = E.behavior M x := by
  unfold observedBehavior Context.behavior
  apply List.map_congr_left
  intro w _
  exact list_map_id_local (M.run x w)

theorem run_eq_of_behavior_eq {m n : Nat} {I : Type} (M' : Machine m I)
    (M : Machine n I) (E : Context I) (y : Fin m) (x : Fin n)
    (h : E.behavior M' y = E.behavior M x) :
    ∀ w ∈ E.words, M'.run y w = M.run x w := by
  have hiff : E.behavior M' y = E.behavior M x ↔
      ∀ w ∈ E.words, M'.run y w = M.run x w := by
    unfold Context.behavior
    exact List.map_inj_left
  exact hiff.mp h

/-- If a replacement realizes a raw (`idObs`) response table, it realizes the
Round-3 state-indexed behaviour in the sense of `Context.Realizes`. -/
theorem realizes_of_responseTable_id {n m : Nat} {I : Type} (M : Machine n I)
    (E : Context I) (S : List (Fin n)) (M' : Machine m I)
    (h : RealizesResponseTable idObs E (responseTable idObs M E S) M') :
    E.Realizes M S m M' := by
  rcases h with ⟨init, hmap⟩
  intro x hx
  have hmem : observedBehavior idObs M E x
      ∈ init.map (fun y => observedBehavior idObs M' E y) := by
    rw [hmap]
    exact List.mem_map.mpr ⟨x, hx, rfl⟩
  rcases List.mem_map.mp hmem with ⟨y, _, hyx⟩
  refine ⟨y, ?_⟩
  have hbeh : E.behavior M' y = E.behavior M x := by
    rw [← observedBehavior_id M' E y, ← observedBehavior_id M E x]
    exact hyx
  exact run_eq_of_behavior_eq M' M E y x hbeh

/-- Conversely, a Round-3 realization yields a raw response-table
realization. -/
theorem responseTable_id_of_realizes {n m : Nat} {I : Type} (M : Machine n I)
    (E : Context I) (S : List (Fin n)) (M' : Machine m I)
    (h : E.Realizes M S m M') :
    RealizesResponseTable idObs E (responseTable idObs M E S) M' := by
  induction S with
  | nil => exact ⟨[], rfl⟩
  | cons x xs ih =>
      have hxmem : x ∈ x :: xs := by simp
      rcases h x hxmem with ⟨y, hy⟩
      have hrest : E.Realizes M xs m M' := by
        intro z hz
        exact h z (List.mem_cons_of_mem x hz)
      rcases ih hrest with ⟨init, hmap⟩
      refine ⟨y :: init, ?_⟩
      have hbeh : E.behavior M' y = E.behavior M x := by
        unfold Context.behavior
        apply List.map_congr_left
        intro w hw
        exact hy w hw
      have hrow : observedBehavior idObs M' E y =
          observedBehavior idObs M E x := by
        rw [observedBehavior_id M' E y, observedBehavior_id M E x]
        exact hbeh
      simp only [responseTable, List.map_cons]
      rw [hrow, hmap]
      rfl

/-- Exact finite-cardinality/quotient theorem in response-table form: under
Round-3 suffix-closure and transition-closure hypotheses, the minimum state
count of an arbitrary replacement realizing the raw response table is exactly
the Round-3 residual class count. -/
theorem exact_minimalCost_responseTable_id {n : Nat} {I : Type}
    (M : Machine n I) (E : Context I) (S : List (Fin n))
    (hS : Context.TransitionClosed M S) (hE : E.SuffixClosed) :
    MinimalCost idObs E (AllMachines I) (responseTable idObs M E S)
      (E.classCount M S) := by
  constructor
  · rcases E.contextual_minimum_state_count M S hS hE with ⟨⟨Q, hQ⟩, _⟩
    exact ⟨Q, trivial, responseTable_id_of_realizes M E S Q hQ⟩
  · intro m hAch
    rcases hAch with ⟨M', _, htab⟩
    exact E.realization_lower_bound M S m M'
      (realizes_of_responseTable_id M E S M' htab)

/-! ## Quotients of the source machine -/

/-- A full Mealy quotient of `M`: a surjective homomorphism preserving every
raw interface output and transition, including unobserved inputs/outputs. -/
structure QuotientWitness {n m : Nat} {I : Type} (M : Machine n I)
    (Q : Machine m I) where
  map : Fin n → Fin m
  surj : Function.Surjective map
  out_eq : ∀ (x : Fin n) (a : I), Q.out (map x) a = M.out x a
  step_eq : ∀ (x : Fin n) (a : I), map (M.step x a) = Q.step (map x) a

def QuotientAchievable {n : Nat} {I : Type} (M : Machine n I) (m : Nat) : Prop :=
  ∃ Q : Machine m I, Nonempty (QuotientWitness M Q)

def MinimalQuotientCost {n : Nat} {I : Type} (M : Machine n I) (m : Nat) : Prop :=
  QuotientAchievable M m ∧ ∀ m' : Nat, QuotientAchievable M m' → m ≤ m'

def quotientWitness_refl {n : Nat} {I : Type} (M : Machine n I) :
    QuotientWitness M M where
  map := fun x => x
  surj := fun y => ⟨y, rfl⟩
  out_eq := fun _ _ => rfl
  step_eq := fun _ _ => rfl

theorem quotientAchievable_self {n : Nat} {I : Type} (M : Machine n I) :
    QuotientAchievable M n :=
  ⟨M, ⟨quotientWitness_refl M⟩⟩

theorem quotientWitness_run_eq {n m : Nat} {I : Type} {M : Machine n I}
    {Q : Machine m I} (h : QuotientWitness M Q) (x : Fin n) (w : List I) :
    Q.run (h.map x) w = M.run x w := by
  induction w generalizing x with
  | nil => rfl
  | cons a ws ih =>
      simp only [Machine.run]
      rw [h.out_eq x a]
      congr 1
      rw [← h.step_eq x a]
      exact ih (M.step x a)

theorem observedBehavior_eq_of_run_eq {n m : Nat} {I : Type}
    (obs : Bool → Bool) {M : Machine n I} {Q : Machine m I}
    (x : Fin n) (y : Fin m) (E : Context I)
    (h : ∀ w : List I, Q.run y w = M.run x w) :
    observedBehavior obs Q E y = observedBehavior obs M E x := by
  unfold observedBehavior
  apply List.map_congr_left
  intro w _
  rw [h w]

theorem quotientWitness_realizesResponseTable {n m : Nat} {I : Type}
    (obs : Bool → Bool) {M : Machine n I} {Q : Machine m I}
    (h : QuotientWitness M Q) (E : Context I) (S : List (Fin n)) :
    RealizesResponseTable obs E (responseTable obs M E S) Q := by
  refine ⟨S.map h.map, ?_⟩
  unfold responseTable
  rw [list_map_map_local]
  apply List.map_congr_left
  intro x _
  exact observedBehavior_eq_of_run_eq obs x (h.map x) E (quotientWitness_run_eq h x)

/-! ## Explicit 2-state source and 1-state non-quotient replacement -/

def counterState0 : Fin 2 := ⟨0, by decide⟩

def counterState1 : Fin 2 := ⟨1, by decide⟩

def counterInitials : List (Fin 2) := [counterState1]

def counterSmallInitial : Fin 1 := ⟨0, by decide⟩

def counterSmallInitials : List (Fin 1) := [counterSmallInitial]

def counterContext : Context Bool where
  words := [[], [false], [false, false]]

def counterPartialContext : Context Bool where
  words := [[], [false], [true]]

/-- Source machine.  On allowed input `false`, both states behave identically;
on the unobserved input `true`, state 0 outputs `false` and state 1 outputs
`true`, so the full quotient keeps both states. -/
def counterMachine : Machine 2 Bool where
  step x a := match a with
    | true => x
    | false => counterState0
  out x a := match a with
    | true => x.val == 1
    | false => false

/-- One-state non-quotient replacement with constant output `false`. -/
def counterSmall : Machine 1 Bool where
  step _ _ := counterSmallInitial
  out _ _ := false

abbrev counterResponse : Response :=
  responseTable idObs counterMachine counterContext counterInitials

abbrev counterSmallResponse : Response :=
  responseTable idObs counterSmall counterContext counterSmallInitials

abbrev counterPartialResponse : Response :=
  responseTable constFalseObs counterMachine counterPartialContext counterInitials

abbrev counterSmallPartialResponse : Response :=
  responseTable constFalseObs counterSmall counterPartialContext counterSmallInitials

theorem counterResponse_eq : counterResponse = counterSmallResponse := by
  decide

theorem counterPartialResponse_eq :
    counterPartialResponse = counterSmallPartialResponse := by
  decide

theorem counterSmall_realizes :
    RealizesResponseTable idObs counterContext counterResponse counterSmall := by
  refine ⟨counterSmallInitials, ?_⟩
  change responseTable idObs counterSmall counterContext counterSmallInitials = counterResponse
  exact counterResponse_eq.symm

theorem counterSmall_partial_realizes :
    RealizesResponseTable constFalseObs counterPartialContext
      counterPartialResponse counterSmall := by
  refine ⟨counterSmallInitials, ?_⟩
  change responseTable constFalseObs counterSmall counterPartialContext counterSmallInitials =
    counterPartialResponse
  exact counterPartialResponse_eq.symm

theorem not_realizesResponseTable_zero {I : Type} (obs : Bool → Bool)
    (E : Context I) (R : Response) (hRlen : 0 < R.length)
    (M' : Machine 0 I) :
    ¬ RealizesResponseTable obs E R M' := by
  intro h
  rcases h with ⟨init, hmap⟩
  have hinit : init = [] := by
    cases init with
    | nil => rfl
    | cons x _ => exact Fin.elim0 x
  have hlen : R.length = 0 := by
    rw [← hmap, hinit]
    simp
  rw [hlen] at hRlen
  exact Nat.lt_irrefl 0 hRlen

theorem counterResponse_length_pos : 0 < counterResponse.length := by
  rw [counterResponse, responseTable_length]
  decide

theorem counter_zero_not_achievable :
    ¬ Achievable idObs counterContext (AllMachines Bool) counterResponse 0 := by
  rintro ⟨M', _, htab⟩
  exact not_realizesResponseTable_zero idObs counterContext counterResponse
    counterResponse_length_pos M' htab

/-- Exact minimum over all machines realizing the constrained-input response
is one state. -/
theorem counter_minimalCost_one :
    MinimalCost idObs counterContext (AllMachines Bool) counterResponse 1 := by
  constructor
  · exact ⟨counterSmall, trivial, counterSmall_realizes⟩
  · intro m hAch
    cases m with
    | zero => exact absurd hAch counter_zero_not_achievable
    | succ k => exact Nat.succ_le_succ (Nat.zero_le k)

theorem counterPartial_minimalCost_one :
    MinimalCost constFalseObs counterPartialContext (AllMachines Bool)
      counterPartialResponse 1 := by
  have hpos : 0 < counterPartialResponse.length := by
    rw [counterPartialResponse, responseTable_length]
    decide
  have hno0 : ¬ Achievable constFalseObs counterPartialContext (AllMachines Bool)
      counterPartialResponse 0 := by
    rintro ⟨M', _, htab⟩
    exact not_realizesResponseTable_zero constFalseObs counterPartialContext
      counterPartialResponse hpos M' htab
  constructor
  · exact ⟨counterSmall, trivial, counterSmall_partial_realizes⟩
  · intro m hAch
    cases m with
    | zero => exact absurd hAch hno0
    | succ k => exact Nat.succ_le_succ (Nat.zero_le k)

theorem counterQuotient_map_ne {m : Nat} (Q : Machine m Bool)
    (h : QuotientWitness counterMachine Q) :
    h.map counterState0 ≠ h.map counterState1 := by
  intro hEq
  have h0 : Q.out (h.map counterState0) true = false := by
    have ho := h.out_eq counterState0 true
    simpa [counterMachine, counterState0] using ho
  have h1 : Q.out (h.map counterState1) true = true := by
    have ho := h.out_eq counterState1 true
    simpa [counterMachine, counterState1] using ho
  rw [hEq] at h0
  rw [h0] at h1
  simp at h1

theorem counterQuotient_map_injective {m : Nat} (Q : Machine m Bool)
    (h : QuotientWitness counterMachine Q) :
    Function.Injective h.map := by
  intro x y hxy
  have hx : x.val = 0 ∨ x.val = 1 := by omega
  have hy : y.val = 0 ∨ y.val = 1 := by omega
  rcases hx with hx | hx <;> rcases hy with hy | hy
  · exact Fin.ext (by omega)
  · exfalso
    have hx' : x = counterState0 := Fin.ext hx
    have hy' : y = counterState1 := Fin.ext hy
    apply counterQuotient_map_ne Q h
    simpa [hx', hy'] using hxy
  · exfalso
    have hx' : x = counterState1 := Fin.ext hx
    have hy' : y = counterState0 := Fin.ext hy
    apply counterQuotient_map_ne Q h
    simpa [hx', hy'] using hxy.symm
  · exact Fin.ext (by omega)

theorem counterQuotient_min_two {m : Nat} (Q : Machine m Bool)
    (h : QuotientWitness counterMachine Q) : 2 ≤ m :=
  fin_injective_le h.map (counterQuotient_map_injective Q h)

theorem counterMachine_minimalQuotientCost_two :
    MinimalQuotientCost counterMachine 2 := by
  constructor
  · exact quotientAchievable_self counterMachine
  · intro m hAch
    rcases hAch with ⟨Q, ⟨hQ⟩⟩
    exact counterQuotient_min_two Q hQ

theorem counterSmall_minimalQuotientCost_one :
    MinimalQuotientCost counterSmall 1 := by
  constructor
  · exact quotientAchievable_self counterSmall
  · intro m hAch
    rcases hAch with ⟨Q, ⟨hQ⟩⟩
    cases m with
    | zero => exact Fin.elim0 (hQ.map counterSmallInitial)
    | succ k => exact Nat.succ_le_succ (Nat.zero_le k)

/-- Same declared response table, different minimum full-quotient cost. -/
theorem sameResponse_different_minimalQuotientCost :
    counterResponse = counterSmallResponse ∧
    MinimalQuotientCost counterMachine 2 ∧
    MinimalQuotientCost counterSmall 1 :=
  ⟨counterResponse_eq, counterMachine_minimalQuotientCost_two,
    counterSmall_minimalQuotientCost_one⟩

/-- Constrained-input/don't-care quotient-not-optimal witness. -/
theorem quotient_not_optimal :
    RealizesResponseTable idObs counterContext counterResponse counterSmall ∧
    (∀ {m : Nat} (Q : Machine m Bool), QuotientWitness counterMachine Q → 2 ≤ m) :=
  ⟨counterSmall_realizes, fun Q hQ => counterQuotient_min_two Q hQ⟩

/-- Constant-observation/partial-observation quotient-not-optimal witness. -/
theorem quotient_not_optimal_partialObservation :
    RealizesResponseTable constFalseObs counterPartialContext
      counterPartialResponse counterSmall ∧
    (∀ {m : Nat} (Q : Machine m Bool), QuotientWitness counterMachine Q → 2 ≤ m) :=
  ⟨counterSmall_partial_realizes, fun Q hQ => counterQuotient_min_two Q hQ⟩

/-- Exact arbitrary cost one versus full-quotient cost two on the same
response table. -/
theorem quotient_not_optimal_with_minimalCost :
    MinimalCost idObs counterContext (AllMachines Bool) counterResponse 1 ∧
    MinimalQuotientCost counterMachine 2 :=
  ⟨counter_minimalCost_one, counterMachine_minimalQuotientCost_two⟩

end Context4

end ContextualProofs
