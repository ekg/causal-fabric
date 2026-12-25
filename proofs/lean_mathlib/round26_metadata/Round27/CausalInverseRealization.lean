import Mathlib

/-!
# Round-27 inverse realization: residual quotient, exact prediction and minimality

A finite deterministic causal transducer has no clock or global time.  Its
observable behavior is the trace on finite input words in the declared local
order.  Residual equivalence identifies states with identical future traces.
We construct the quotient realization, prove exact trace preservation and
prediction, and prove the reachable-residual minimal-state bound against every
other deterministic realization.  Nonvacuous 3-state examples with a
duplicated residual state are included for both Mealy and Moore presentation.

Caveat (adversarial Round-27 audit): uniqueness holds for the canonical
residual quotient and up to isomorphism carrying initial state; not all minimal
realizations are fixed-state isomorphic to a fixed labeled presentation.
-/
namespace NecessaryOrganizationMathlib
namespace Round27
namespace CausalInverseRealization

universe u v w

structure Transducer (α : Type u) (β : Type v) where
  State : Type w
  instFintype : Fintype State
  instDecEq : DecidableEq State
  init : State
  step : State → α → State
  out : State → α → β

attribute [instance] Transducer.instFintype Transducer.instDecEq

namespace Transducer

variable {α : Type u} {β : Type v} (M : Transducer α β)

def run (s : M.State) : List α → M.State
  | [] => s
  | a :: w => run (M.step s a) w

def trace (s : M.State) : List α → List β
  | [] => []
  | a :: w => M.out s a :: trace (M.step s a) w

@[simp] lemma run_nil (s : M.State) : M.run s [] = s := rfl
@[simp] lemma run_cons (s : M.State) (a : α) (w : List α) :
    M.run s (a :: w) = M.run (M.step s a) w := rfl
@[simp] lemma trace_nil (s : M.State) : M.trace s [] = [] := rfl
@[simp] lemma trace_cons (s : M.State) (a : α) (w : List α) :
    M.trace s (a :: w) = M.out s a :: M.trace (M.step s a) w := rfl

theorem run_append (s : M.State) (u v : List α) :
    M.run s (u ++ v) = M.run (M.run s u) v := by
  induction u generalizing s with
  | nil => simp
  | cons a u ih => simp [run, ih]

theorem trace_append (s : M.State) (u v : List α) :
    M.trace s (u ++ v) = M.trace s u ++ M.trace (M.run s u) v := by
  induction u generalizing s with
  | nil => simp
  | cons a u ih => simp [trace, run, ih]

def ResidualEquiv (s t : M.State) : Prop :=
  ∀ w : List α, M.trace s w = M.trace t w

lemma residualEquiv_refl (s : M.State) : M.ResidualEquiv s s := by
  intro w; rfl

lemma residualEquiv_symm {s t : M.State} (h : M.ResidualEquiv s t) :
    M.ResidualEquiv t s := fun w => (h w).symm

lemma residualEquiv_trans {s t r : M.State} (h1 : M.ResidualEquiv s t)
    (h2 : M.ResidualEquiv t r) : M.ResidualEquiv s r :=
  fun w => (h1 w).trans (h2 w)

def residualSetoid : Setoid M.State where
  r := M.ResidualEquiv
  iseqv := ⟨M.residualEquiv_refl, fun h => M.residualEquiv_symm h,
    fun h1 h2 => M.residualEquiv_trans h1 h2⟩

abbrev Quot : Type w := Quotient M.residualSetoid

lemma residual_step {s t : M.State} (h : M.ResidualEquiv s t) (a : α) :
    M.ResidualEquiv (M.step s a) (M.step t a) := by
  intro w
  have h2 := congrArg List.tail (h (a :: w))
  simpa [trace] using h2

lemma residual_out {s t : M.State} (h : M.ResidualEquiv s t) (a : α) :
    M.out s a = M.out t a := by
  have h2 := h [a]
  exact List.cons.inj h2 |>.1

noncomputable def quotStep (a : α) : M.Quot → M.Quot :=
  Quotient.map (fun s => M.step s a) (fun s t h => M.residual_step h a)

noncomputable def quotOut : M.Quot → α → β :=
  Quotient.lift (fun s => fun a => M.out s a)
    (fun s t h => funext (fun a => M.residual_out h a))

@[simp] lemma quotStep_mk (s : M.State) (a : α) :
    M.quotStep a ⟦s⟧ = ⟦M.step s a⟧ := rfl

@[simp] lemma quotOut_mk (s : M.State) (a : α) :
    M.quotOut ⟦s⟧ a = M.out s a := rfl

noncomputable instance quotFinite : Finite M.Quot :=
  Finite.of_surjective (Quotient.mk M.residualSetoid) Quotient.mk_surjective

noncomputable def quotFintype : Fintype M.Quot := Fintype.ofFinite _

noncomputable def quotientTransducer : Transducer α β where
  State := M.Quot
  instFintype := M.quotFintype
  instDecEq := Classical.decEq _
  init := ⟦M.init⟧
  step := fun q a => M.quotStep a q
  out := M.quotOut

lemma quotient_trace_mk (s : M.State) (w : List α) :
    (M.quotientTransducer).trace ⟦s⟧ w = M.trace s w := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih =>
      simp only [trace, quotientTransducer, quotOut_mk, quotStep_mk]
      exact congrArg (List.cons (M.out s a)) (ih (M.step s a))

theorem residualEquiv_iff_quotient_eq (s t : M.State) :
    M.ResidualEquiv s t ↔ (⟦s⟧ : M.Quot) = ⟦t⟧ :=
  ⟨fun h => Quotient.sound (s := M.residualSetoid) h,
   fun h => Quotient.exact (s := M.residualSetoid) h⟩

theorem exact_prediction (s t : M.State) :
    M.ResidualEquiv s t ↔
      ∀ w : List α, (M.quotientTransducer).trace ⟦s⟧ w =
        (M.quotientTransducer).trace ⟦t⟧ w := by
  rw [residualEquiv_iff_quotient_eq]
  constructor
  · intro h w; rw [h]
  · intro h
    apply Quotient.sound
    intro w
    have hw := h w
    rwa [quotient_trace_mk, quotient_trace_mk] at hw

theorem quotient_init_trace (w : List α) :
    (M.quotientTransducer).trace ⟦M.init⟧ w = M.trace M.init w :=
  M.quotient_trace_mk M.init w

theorem quotient_observable {q r : M.Quot}
    (h : (M.quotientTransducer).ResidualEquiv q r) : q = r := by
  induction q using Quotient.ind with
  | _ s =>
    induction r using Quotient.ind with
    | _ t =>
      apply Quotient.sound
      intro w
      have hw := h w
      rw [quotient_trace_mk, quotient_trace_mk] at hw
      exact hw

def TracePreserving {N : Transducer α β} (f : M.State → N.State) : Prop :=
  ∀ (s : M.State) (w : List α), N.trace (f s) w = M.trace s w

section Factor
variable {N : Transducer α β} (f : M.State → N.State)

lemma residual_map_of_tracePreserving (hfp : M.TracePreserving f)
    {s t : M.State} (h : M.ResidualEquiv s t) :
    N.ResidualEquiv (f s) (f t) := by
  intro w
  rw [hfp s w, hfp t w]
  exact h w

noncomputable def factorMap (hfp : M.TracePreserving f) : M.Quot → N.Quot :=
  Quotient.map f (fun s t h => M.residual_map_of_tracePreserving f hfp h)

@[simp] lemma factorMap_mk (hfp : M.TracePreserving f) (s : M.State) :
    M.factorMap f hfp ⟦s⟧ = ⟦f s⟧ := rfl

lemma factorMap_injective (hfp : M.TracePreserving f) :
    Function.Injective (M.factorMap f hfp) := by
  intro q r
  induction q using Quotient.ind with
  | _ s =>
    induction r using Quotient.ind with
    | _ t =>
      intro heq
      apply Quotient.sound
      have hN : N.ResidualEquiv (f s) (f t) := Quotient.exact heq
      intro w
      rw [← hfp s w, ← hfp t w]
      exact hN w

lemma factorMap_surjective (hfp : M.TracePreserving f)
    (hf : Function.Surjective f) :
    Function.Surjective (M.factorMap f hfp) := by
  intro q
  obtain ⟨t, rfl⟩ := Quotient.mk_surjective q
  obtain ⟨s, rfl⟩ := hf t
  exact ⟨⟦s⟧, by simp⟩

theorem card_quotient_le_of_tracePreserving (hfp : M.TracePreserving f) :
    @Fintype.card M.Quot M.quotFintype ≤ @Fintype.card N.State N.instFintype := by
  letI : Fintype M.Quot := M.quotFintype
  letI : Fintype N.Quot := N.quotFintype
  calc
    Fintype.card M.Quot ≤ Fintype.card N.Quot :=
      Fintype.card_le_of_injective _ (M.factorMap_injective f hfp)
    _ ≤ Fintype.card N.State :=
      Fintype.card_le_of_surjective _ Quotient.mk_surjective

lemma factorMap_bijective (hfp : M.TracePreserving f) (hf : Function.Surjective f) :
    Function.Bijective (M.factorMap f hfp) :=
  ⟨M.factorMap_injective f hfp, M.factorMap_surjective f hfp hf⟩

lemma card_quotient_eq_of_surjective (hfp : M.TracePreserving f)
    (hf : Function.Surjective f) :
    @Fintype.card M.Quot M.quotFintype = @Fintype.card N.Quot N.quotFintype := by
  letI : Fintype M.Quot := M.quotFintype
  letI : Fintype N.Quot := N.quotFintype
  exact Fintype.card_congr (Equiv.ofBijective (M.factorMap f hfp)
    (M.factorMap_bijective f hfp hf))

end Factor

def Bisimulation (R : M.State → M.State → Prop) : Prop :=
  ∀ ⦃s t : M.State⦄, R s t → ∀ a : α,
    M.out s a = M.out t a ∧ R (M.step s a) (M.step t a)

lemma residualEquiv_of_bisimulation {R : M.State → M.State → Prop}
    (hR : M.Bisimulation R) {s t : M.State} (h : R s t) : M.ResidualEquiv s t := by
  intro w
  induction w generalizing s t with
  | nil => rfl
  | cons a w ih =>
      obtain ⟨hout, hstep⟩ := hR h a
      simp only [trace, hout, ih hstep]


variable {α : Type u} {β : Type v} (M : Transducer α β)

def Reach : Type w := {s : M.State // ∃ w : List α, M.run M.init w = s}

noncomputable instance reachFinite : Finite M.Reach :=
  Finite.of_injective (fun s : M.Reach => s.val) (fun a b h => Subtype.ext h)

noncomputable def reachFintype : Fintype M.Reach := Fintype.ofFinite _

def reachStep (s : M.Reach) (a : α) : M.Reach :=
  ⟨M.step s.val a, by
    obtain ⟨w, hw⟩ := s.2
    exact ⟨w ++ [a], by rw [run_append, hw]; simp⟩⟩

noncomputable def reachTransducer : Transducer α β where
  State := M.Reach
  instFintype := M.reachFintype
  instDecEq := Classical.decEq _
  init := ⟨M.init, ⟨[], rfl⟩⟩
  step := M.reachStep
  out := fun s a => M.out s.val a

lemma reachTransducer_trace (s : M.Reach) (w : List α) :
    M.reachTransducer.trace s w = M.trace s.val w := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih =>
      simp only [trace, reachTransducer]
      exact congrArg (List.cons (M.out s.val a)) (ih (M.reachStep s a))

noncomputable def reachMap {N : Transducer α β}
    (hbeh : ∀ w, N.trace N.init w = M.trace M.init w) (s : M.Reach) : N.Quot :=
  Quotient.mk N.residualSetoid (N.run N.init (Classical.choose s.2))

lemma reachMap_tracePreserving {N : Transducer α β}
    (hbeh : ∀ w, N.trace N.init w = M.trace M.init w) :
    (M.reachTransducer).TracePreserving (N := N.quotientTransducer)
      (M.reachMap (N := N) hbeh) := by
  intro s w
  let w0 : List α := Classical.choose s.2
  have hw0 : M.run M.init w0 = s.val := Classical.choose_spec s.2
  have hfull : N.trace N.init w0 ++ N.trace (N.run N.init w0) w =
      M.trace M.init w0 ++ M.trace (M.run M.init w0) w := by
    rw [← N.trace_append, ← M.trace_append, hbeh (w0 ++ w)]
  have hlen : (N.trace N.init w0).length = (M.trace M.init w0).length := by
    rw [hbeh w0]
  have hsuffix : N.trace (N.run N.init w0) w = M.trace (M.run M.init w0) w :=
    (List.append_inj hfull hlen).2
  calc
    (N.quotientTransducer).trace (M.reachMap (N := N) hbeh s) w
        = (N.quotientTransducer).trace ⟦N.run N.init w0⟧ w := rfl
    _ = N.trace (N.run N.init w0) w := N.quotient_trace_mk (N.run N.init w0) w
    _ = M.trace (M.run M.init w0) w := hsuffix
    _ = M.trace s.val w := by rw [hw0]
    _ = M.reachTransducer.trace s w := (M.reachTransducer_trace s w).symm

theorem reachable_quotient_minimal {N : Transducer α β}
    (hbeh : ∀ w, N.trace N.init w = M.trace M.init w) :
    @Fintype.card (M.reachTransducer).Quot (M.reachTransducer).quotFintype
      ≤ @Fintype.card N.State N.instFintype := by
  letI : Fintype (M.reachTransducer).Quot := (M.reachTransducer).quotFintype
  letI : Fintype N.Quot := N.quotFintype
  letI : Fintype N.State := N.instFintype
  have hfp : (M.reachTransducer).TracePreserving (N := N.quotientTransducer)
      (M.reachMap (N := N) hbeh) := M.reachMap_tracePreserving (N := N) hbeh
  have h1 : Fintype.card (M.reachTransducer).Quot ≤
      Fintype.card (N.quotientTransducer).State :=
    Transducer.card_quotient_le_of_tracePreserving
      (M := M.reachTransducer) (N := N.quotientTransducer)
      (f := M.reachMap (N := N) hbeh) hfp
  calc
    Fintype.card (M.reachTransducer).Quot
        ≤ Fintype.card (N.quotientTransducer).State := h1
    _ = Fintype.card N.Quot := rfl
    _ ≤ Fintype.card N.State :=
          Fintype.card_le_of_surjective (Quotient.mk N.residualSetoid) Quotient.mk_surjective


end Transducer

-- Nonvacuous example: change detector with a duplicate memory state.
namespace MealyExample

open Transducer

def prevBit : Fin 3 → Bool
  | 0 => false
  | 1 => true
  | 2 => true

def step3 (s : Fin 3) (a : Bool) : Fin 3 :=
  if a then (if s = 1 then 2 else 1) else 0

def out3 (s : Fin 3) (a : Bool) : Bool :=
  (a == prevBit s)

def M : Transducer Bool Bool where
  State := Fin 3
  instFintype := inferInstance
  instDecEq := inferInstance
  init := 0
  step := step3
  out := out3

def q : Fin 3 → Fin 2
  | 0 => 0
  | 1 => 1
  | 2 => 1

lemma q_bisim : M.Bisimulation (fun s t => q s = q t) := by
  intro s t h a
  constructor
  · cases a <;> fin_cases s <;> fin_cases t <;> simp_all [M, q, out3, prevBit]
  · cases a <;> fin_cases s <;> fin_cases t <;> simp_all [M, q, step3]

lemma one_two_residual : M.ResidualEquiv (⟨1, by decide⟩ : Fin 3) (⟨2, by decide⟩ : Fin 3) :=
  M.residualEquiv_of_bisimulation q_bisim (by decide)

lemma zero_one_not_residual :
    ¬ M.ResidualEquiv (⟨0, by decide⟩ : Fin 3) (⟨1, by decide⟩ : Fin 3) := by
  intro h
  have h0 := h [false]
  simp [trace, M, out3, prevBit] at h0

lemma card_quotient_le : @Fintype.card M.Quot M.quotFintype ≤ 3 := by
  letI : Fintype M.Quot := M.quotFintype
  calc
    Fintype.card M.Quot ≤ Fintype.card M.State :=
      Fintype.card_le_of_surjective (Quotient.mk M.residualSetoid) Quotient.mk_surjective
    _ = 3 := by change Fintype.card (Fin 3) = 3; simp

end MealyExample

namespace Moore

structure MooreTransducer (α : Type u) (β : Type v) where
  State : Type w
  instFintype : Fintype State
  instDecEq : DecidableEq State
  init : State
  step : State → α → State
  out : State → β

attribute [instance] MooreTransducer.instFintype MooreTransducer.instDecEq

namespace MooreTransducer

variable {α : Type u} {β : Type v} (M : MooreTransducer α β)

def run (s : M.State) : List α → M.State
  | [] => s
  | a :: w => run (M.step s a) w

def trace (s : M.State) : List α → List β
  | [] => [M.out s]
  | a :: w => M.out s :: trace (M.step s a) w

@[simp] lemma run_nil (s : M.State) : M.run s [] = s := rfl
@[simp] lemma run_cons (s : M.State) (a : α) (w : List α) :
    M.run s (a :: w) = M.run (M.step s a) w := rfl
@[simp] lemma trace_nil (s : M.State) : M.trace s [] = [M.out s] := rfl
@[simp] lemma trace_cons (s : M.State) (a : α) (w : List α) :
    M.trace s (a :: w) = M.out s :: M.trace (M.step s a) w := rfl

def ResidualEquiv (s t : M.State) : Prop :=
  ∀ w : List α, M.trace s w = M.trace t w

lemma residualEquiv_refl (s : M.State) : M.ResidualEquiv s s := fun w => rfl
lemma residualEquiv_symm {s t : M.State} (h : M.ResidualEquiv s t) : M.ResidualEquiv t s :=
  fun w => (h w).symm
lemma residualEquiv_trans {s t r : M.State} (h1 : M.ResidualEquiv s t)
    (h2 : M.ResidualEquiv t r) : M.ResidualEquiv s r :=
  fun w => (h1 w).trans (h2 w)

def residualSetoid : Setoid M.State where
  r := M.ResidualEquiv
  iseqv := ⟨M.residualEquiv_refl, fun h => M.residualEquiv_symm h,
    fun h1 h2 => M.residualEquiv_trans h1 h2⟩

abbrev Quot : Type w := Quotient M.residualSetoid

lemma residual_step {s t : M.State} (h : M.ResidualEquiv s t) (a : α) :
    M.ResidualEquiv (M.step s a) (M.step t a) := by
  intro w
  have h2 := congrArg List.tail (h (a :: w))
  simpa [trace] using h2

lemma residual_out {s t : M.State} (h : M.ResidualEquiv s t) : M.out s = M.out t := by
  have h2 := h []
  exact List.cons.inj h2 |>.1

noncomputable def quotStep (a : α) : M.Quot → M.Quot :=
  Quotient.map (fun s => M.step s a) (fun s t h => M.residual_step h a)

noncomputable def quotOut : M.Quot → β :=
  Quotient.lift M.out (fun s t h => M.residual_out h)

@[simp] lemma quotStep_mk (s : M.State) (a : α) :
    M.quotStep a ⟦s⟧ = ⟦M.step s a⟧ := rfl
@[simp] lemma quotOut_mk (s : M.State) : M.quotOut ⟦s⟧ = M.out s := rfl

noncomputable instance quotFinite : Finite M.Quot :=
  Finite.of_surjective (Quotient.mk M.residualSetoid) Quotient.mk_surjective

noncomputable def quotFintype : Fintype M.Quot := Fintype.ofFinite _

noncomputable def quotientTransducer : MooreTransducer α β where
  State := M.Quot
  instFintype := M.quotFintype
  instDecEq := Classical.decEq _
  init := ⟦M.init⟧
  step := fun q a => M.quotStep a q
  out := M.quotOut

lemma quotient_trace_mk (s : M.State) (w : List α) :
    (M.quotientTransducer).trace ⟦s⟧ w = M.trace s w := by
  induction w generalizing s with
  | nil => simp [quotientTransducer, quotOut_mk]
  | cons a w ih =>
      simp only [trace, quotientTransducer, quotOut_mk, quotStep_mk]
      exact congrArg (List.cons (M.out s)) (ih (M.step s a))

theorem residualEquiv_iff_quotient_eq (s t : M.State) :
    M.ResidualEquiv s t ↔ (⟦s⟧ : M.Quot) = ⟦t⟧ :=
  ⟨fun h => Quotient.sound (s := M.residualSetoid) h,
   fun h => Quotient.exact (s := M.residualSetoid) h⟩

theorem exact_prediction (s t : M.State) :
    M.ResidualEquiv s t ↔
      ∀ w : List α, (M.quotientTransducer).trace ⟦s⟧ w =
        (M.quotientTransducer).trace ⟦t⟧ w := by
  rw [residualEquiv_iff_quotient_eq]
  constructor
  · intro h w; rw [h]
  · intro h
    apply Quotient.sound
    intro w
    have hw := h w
    rwa [quotient_trace_mk, quotient_trace_mk] at hw

def Bisimulation (R : M.State → M.State → Prop) : Prop :=
  ∀ ⦃s t : M.State⦄, R s t → M.out s = M.out t ∧
    ∀ a : α, R (M.step s a) (M.step t a)

lemma residualEquiv_of_bisimulation {R : M.State → M.State → Prop}
    (hR : M.Bisimulation R) {s t : M.State} (h : R s t) : M.ResidualEquiv s t := by
  intro w
  induction w generalizing s t with
  | nil =>
      obtain ⟨hout, _⟩ := hR h
      simp [trace, hout]
  | cons a w ih =>
      obtain ⟨hout, hstep⟩ := hR h
      simp only [trace, hout, ih (hstep a)]

end MooreTransducer

end Moore

-- Moore nonvacuous example: previous-bit Moore machine with a duplicate state.
namespace MooreExample

open Moore.MooreTransducer

def prevBit : Fin 3 → Bool
  | 0 => false
  | 1 => true
  | 2 => true

def step3 (s : Fin 3) (a : Bool) : Fin 3 :=
  if a then (if s = 1 then 2 else 1) else 0

def MM : Moore.MooreTransducer Bool Bool where
  State := Fin 3
  instFintype := inferInstance
  instDecEq := inferInstance
  init := 0
  step := step3
  out := prevBit

def q : Fin 3 → Fin 2
  | 0 => 0
  | 1 => 1
  | 2 => 1

lemma q_bisim : MM.Bisimulation (fun s t => q s = q t) := by
  intro s t h
  constructor
  · fin_cases s <;> fin_cases t <;> simp_all [MM, q, prevBit]
  · intro a
    cases a <;> fin_cases s <;> fin_cases t <;> simp_all [MM, q, step3]

lemma one_two_residual :
    MM.ResidualEquiv (⟨1, by decide⟩ : Fin 3) (⟨2, by decide⟩ : Fin 3) :=
  MM.residualEquiv_of_bisimulation q_bisim (by decide)

lemma two_one_residual :
    MM.ResidualEquiv (⟨2, by decide⟩ : Fin 3) (⟨1, by decide⟩ : Fin 3) :=
  MM.residualEquiv_symm one_two_residual

lemma zero_one_not_residual :
    ¬ MM.ResidualEquiv (⟨0, by decide⟩ : Fin 3) (⟨1, by decide⟩ : Fin 3) := by
  intro h
  have h0 := h []
  simp [trace, MM, prevBit] at h0

-- Every state is residual-equivalent to state 0 or state 1.
lemma every_state_eq_zero_or_one_residual (s : Fin 3) :
    MM.ResidualEquiv s (⟨0, by decide⟩ : Fin 3) ∨
      MM.ResidualEquiv s (⟨1, by decide⟩ : Fin 3) := by
  fin_cases s
  · exact Or.inl (MM.residualEquiv_refl _)
  · exact Or.inr (MM.residualEquiv_refl _)
  · exact Or.inr two_one_residual

noncomputable def cls0 : MM.Quot := ⟦(⟨0, by decide⟩ : Fin 3)⟧
noncomputable def cls1 : MM.Quot := ⟦(⟨1, by decide⟩ : Fin 3)⟧

lemma card_quotient_le_two : @Fintype.card MM.Quot MM.quotFintype ≤ 2 := by
  letI : Fintype MM.Quot := MM.quotFintype
  let f : Fin 2 → MM.Quot := fun i => if i.val = 0 then cls0 else cls1
  have hf : Function.Surjective f := by
    intro q
    induction q using Quotient.ind with
    | _ s =>
      rcases every_state_eq_zero_or_one_residual s with h | h
      · refine ⟨0, ?_⟩
        have hf0 : f 0 = cls0 := by simp [f, cls0]
        rw [hf0]
        exact (Quotient.sound (s := MM.residualSetoid) h).symm
      · refine ⟨1, ?_⟩
        have hf1 : f 1 = cls1 := by simp [f, cls1]
        rw [hf1]
        exact (Quotient.sound (s := MM.residualSetoid) h).symm
  have hle := Fintype.card_le_of_surjective f hf
  simpa using hle

lemma card_quotient_ge_two : 2 ≤ @Fintype.card MM.Quot MM.quotFintype := by
  letI : Fintype MM.Quot := MM.quotFintype
  let g : Fin 2 → MM.Quot := fun i => if i.val = 0 then cls0 else cls1
  have hne : cls0 ≠ cls1 := by
    intro heq
    exact zero_one_not_residual (Quotient.exact (s := MM.residualSetoid) heq)
  have hg : Function.Injective g := by
    intro i j hij
    have hi : i = 0 ∨ i = 1 := by fin_cases i <;> simp
    have hj : j = 0 ∨ j = 1 := by fin_cases j <;> simp
    rcases hi with rfl | rfl <;> rcases hj with rfl | rfl
    · rfl
    · exfalso
      apply hne
      have h0 : g 0 = cls0 := by simp [g, cls0]
      have h1 : g 1 = cls1 := by simp [g, cls1]
      rw [h0, h1] at hij
      exact hij
    · exfalso
      apply hne
      have h0 : g 0 = cls0 := by simp [g, cls0]
      have h1 : g 1 = cls1 := by simp [g, cls1]
      rw [h0, h1] at hij
      exact hij.symm
    · rfl
  have hle := Fintype.card_le_of_injective g hg
  simpa using hle

lemma card_quotient_eq_two : @Fintype.card MM.Quot MM.quotFintype = 2 := by
  have h1 := card_quotient_le_two
  have h2 := card_quotient_ge_two
  omega

end MooreExample

end CausalInverseRealization
end Round27
end NecessaryOrganizationMathlib
