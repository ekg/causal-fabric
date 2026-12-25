import NecessaryOrganizationMathlib.Round25.CausalOperationalCollision
import NecessaryOrganizationMathlib.Round25.CausalOperationalGeneral

/-!
# Time-varying / nonstationary operational encoder memory bound

A time-varying (nonstationary) causal encoder is represented by an operational
encoder together with a derived local-phase coordinate `phase : State → Nat`
that starts at 0 and advances by one on every commitment.  Outputs and
transitions may depend on the full state, hence on phase; this captures
phase-dependent (time-indexed) maps using only a local pass count, with no
external clock.  At saturation and maximal stream count, the q^(2D) length-D
histories from the initial state inject into the phase-D state slice, proving
the per-time memory lower bound.
-/

namespace NecessaryOrganizationMathlib
namespace Round25
namespace CausalTimeVarying

open NecessaryOrganizationMathlib.Round25.CausalOperational
open NecessaryOrganizationMathlib.Round25.CausalOperationalGeneral
open NecessaryOrganizationMathlib.Round25.CausalOperationalCollision

universe u

/-- Operational encoder with a local derived phase (pass count) that advances
by one on each commitment.  The transition and output functions are fixed on
the state type but may depend on all state information, including phase. -/
structure PhasedCausalEncoder (q m : Nat) where
  enc : CausalEncoder.{u} q m
  phase : enc.State → Nat
  phase_init : phase enc.init = 0
  phase_step : ∀ (s : enc.State) (x : Fin q × Fin q),
    phase (enc.step s x) = phase s + 1

theorem phase_applyList {q m : Nat} (e : PhasedCausalEncoder q m)
    (s : e.enc.State) (l : List (Fin q × Fin q)) :
    e.phase (applyList e.enc s l) = e.phase s + l.length := by
  induction l generalizing s with
  | nil => simp [applyList]
  | cons x xs ih =>
      simp [applyList, e.phase_step, ih]
      omega

theorem phase_after_ofFn {q m D : Nat} (e : PhasedCausalEncoder q m)
    (h : Fin D → Fin q × Fin q) :
    e.phase (applyList e.enc e.enc.init (List.ofFn h)) = D := by
  rw [phase_applyList, e.phase_init, List.length_ofFn]
  simp

/-- Phase-slice state lower bound for time-varying encoders at saturation and
maximal stream count: no saturation hypothesis is assumed; it is derived from
the operational pair-decoder semantics by `saturation_of_stream_equality`. -/
theorem phased_memory_lower_bound {q m D : Nat} (hq : 2 ≤ q)
    (e : PhasedCausalEncoder q m) (hd : Decodes e.enc D)
    (hm : m = (q + 1) * q ^ D) :
    q ^ (2 * D) ≤ Fintype.card {s : e.enc.State // e.phase s = D} := by
  classical
  let f : (Fin D → Fin q × Fin q) → {s : e.enc.State // e.phase s = D} :=
    fun h => ⟨applyList e.enc e.enc.init (List.ofFn h), phase_after_ofFn e h⟩
  have hinj : Function.Injective f := by
    intro h h' hEq
    have hval : applyList e.enc e.enc.init (List.ofFn h) =
        applyList e.enc e.enc.init (List.ofFn h') := congrArg Subtype.val hEq
    have hs := saturation_of_stream_equality hq hd hm
    have hlist := hist_injection_aux (enc := e.enc) (D := D) hq hs D le_rfl
      e.enc.init (List.ofFn h) (List.ofFn h')
      List.length_ofFn List.length_ofFn hval
    exact List.ofFn_inj.mp hlist
  have hle := Fintype.card_le_of_injective f hinj
  have hcard : Fintype.card (Fin D → Fin q × Fin q) = q ^ (2 * D) := by
    simp [Fintype.card_fun, Fintype.card_prod]
    have hq2 : q * q = q ^ 2 := by ring
    rw [hq2, pow_mul]
  simpa [hcard] using hle

theorem phase_slice_le_total {q m D : Nat} (e : PhasedCausalEncoder q m) :
    Fintype.card {s : e.enc.State // e.phase s = D} ≤ Fintype.card e.enc.State := by
  classical
  have hinj : Function.Injective (fun s : {s : e.enc.State // e.phase s = D} => s.val) := by
    intro a b h; exact Subtype.ext h
  exact Fintype.card_le_of_injective _ hinj

/-- Literal time-sliced state semantics: a sequence of slice types `Slice t`
with transitions `Slice t → X → Slice (t+1)` and outputs
`Slice t → X → Fin q`.  `PhasedCausalEncoder` above is the finite-state
operational model used for the kernel theorem; an arbitrary infinite-slice
sigma embedding is described conceptually and not claimed as a formal
Fintype construction here. -/
structure TimeSliceEncoder (q m : Nat) where
  Slice : Nat → Type u
  instFintype : ∀ t, Fintype (Slice t)
  instDecEq : ∀ t, DecidableEq (Slice t)
  init : Slice 0
  step : ∀ t, Slice t → Fin q × Fin q → Slice (t + 1)
  out : ∀ (t : Nat), Fin m → Slice t → Fin q × Fin q → Fin q

attribute [instance] TimeSliceEncoder.instFintype TimeSliceEncoder.instDecEq

end CausalTimeVarying
end Round25
end NecessaryOrganizationMathlib
