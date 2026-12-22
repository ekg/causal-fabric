import Contextual

/-!
# Round-7 clock-free/interface core certificates

This file formalizes a narrow, Mathlib-free core of the Round-7 clock-free /
explicit-clock interface model on top of `Contextual.lean`.

## Scope

* A `LayeredSchedule T Q I` is a finite-horizon time-indexed family of
  one-step transducers sharing a declared per-layer state capacity `Q` and a
  single initial state.  The layer index `t : Fin T` is the free-clock /
  Round-3–6 schedule index.  Its free-clock persistent state cost is
  `ceilLog2 Q` bits.
* `unfoldMachine` is the time-indexed unfolding of an ordinary time-invariant
  `Machine m I`; `unfoldMachine_realizes` proves that it realizes the same
  behavior as the original machine on every input trace of length `≤ T`.
* `phaseMachine` carries the phase in the time-invariant state using
  `T * Q` states (`Fin T × Fin Q` encoded as `Fin (T * Q)`), and
  `phaseMachine_realizes` proves exact behavior recovery for every input
  trace of length `≤ T`.  Thus the explicit state-carried clock costs
  `ceilLog2 (T * Q)` bits.
* `clockPortMachine` instead exposes the phase through an explicit interface
  clock port with alphabet `Fin T × I`, while keeping only `Q` states;
  `clockPortMachine_run` proves exact output recovery on phase-labelled event
  streams.  Its total state-plus-clock-label cost is
  `ceilLog2 Q + ceilLog2 T` bits, bounded below by the state-carried cost via
  `phaseCarryBits_le_clockPortBits`.  There is no free global phase.
* `chainSchedule T` and `chainMachine T` give the transient chain witness:
  every free-clock layer is a singleton (`freeClockBits = 0`), every
  time-invariant realization needs at least `T` states, and `chainMachine`
  attains `T` states, so the exact minimal time-invariant bit cost is
  `ceilLog2 T`.  `chainSchedule_clockCost_separation` states the resulting
  separation and recovery identities.

No claim is made about the full Round-6 residual-quotient minimization or
about non-uniform layer widths here: `Q` is a declared per-layer capacity, and
`T * Q` is the explicit phase-tagging upper bound.  All definitions are
explicit; no Mathlib, no `sorryAx`.
-/

namespace ContextualProofs

namespace Round7

/-! ## Bit cost of a finite state space -/

/-- Number of bits to encode `n` states: `ceil (log2 n)` with `0` for `n ≤ 1`. -/
def ceilLog2 (n : Nat) : Nat :=
  if n ≤ 1 then 0 else Nat.log2 (n - 1) + 1

theorem ceilLog2_zero : ceilLog2 0 = 0 := by
  unfold ceilLog2
  simp

theorem ceilLog2_one : ceilLog2 1 = 0 := by
  unfold ceilLog2
  simp

theorem ceilLog2_le_iff {n k : Nat} (hn : 0 < n) :
    ceilLog2 n ≤ k ↔ n ≤ 2 ^ k := by
  unfold ceilLog2
  by_cases h1 : n ≤ 1
  · have hn1 : n = 1 := Nat.le_antisymm h1 hn
    subst hn1
    rw [ite_eq_left (Nat.le_refl 1)]
    have hpow : 1 ≤ 2 ^ k := Nat.one_le_two_pow
    simp [hpow]
  · have hn2 : 2 ≤ n := by omega
    rw [ite_eq_right h1]
    have hn0 : n - 1 ≠ 0 := by omega
    have hlog := Nat.log2_lt (n := n - 1) (k := k) hn0
    have hpow : 0 < 2 ^ k := Nat.two_pow_pos k
    have hstep : Nat.log2 (n - 1) + 1 ≤ k ↔ Nat.log2 (n - 1) < k := by omega
    have hsub : n - 1 < 2 ^ k ↔ n ≤ 2 ^ k := by omega
    exact hstep.trans (hlog.trans hsub)

theorem ceilLog2_mono {n m : Nat} (hn : 0 < n) (h : n ≤ m) :
    ceilLog2 n ≤ ceilLog2 m := by
  have hm : 0 < m := Nat.lt_of_lt_of_le hn h
  have hpow : m ≤ 2 ^ ceilLog2 m := (ceilLog2_le_iff hm).mp (Nat.le_refl _)
  exact (ceilLog2_le_iff hn).mpr (Nat.le_trans h hpow)

theorem ceilLog2_mul_le {T Q : Nat} (hT : 0 < T) (hQ : 0 < Q) :
    ceilLog2 (T * Q) ≤ ceilLog2 T + ceilLog2 Q := by
  have hTle : T ≤ 2 ^ ceilLog2 T := (ceilLog2_le_iff hT).mp (Nat.le_refl _)
  have hQle : Q ≤ 2 ^ ceilLog2 Q := (ceilLog2_le_iff hQ).mp (Nat.le_refl _)
  have hmul : T * Q ≤ 2 ^ ceilLog2 T * 2 ^ ceilLog2 Q :=
    Nat.mul_le_mul hTle hQle
  have hpow : 2 ^ ceilLog2 T * 2 ^ ceilLog2 Q
      = 2 ^ (ceilLog2 T + ceilLog2 Q) := by
    rw [Nat.pow_add]
  have hpos : 0 < T * Q := Nat.mul_pos hT hQ
  exact (ceilLog2_le_iff hpos).mpr (by rwa [hpow] at hmul)

theorem ceilLog2_two : ceilLog2 2 = 1 := by
  unfold ceilLog2
  rw [ite_eq_right (by decide)]
  rw [Nat.log2_def]
  rw [ite_eq_right (by decide)]

/-! ## Time-indexed layered schedules -/

/-- A uniform-width finite-horizon layered transducer.  Layer `t : Fin T` has
state space `Fin Q`; `step` and `out` may depend on the phase `t`. -/
structure LayeredSchedule (T Q : Nat) (I : Type) where
  init : Fin Q
  step : Fin T → Fin Q → I → Fin Q
  out : Fin T → Fin Q → I → Bool

namespace LayeredSchedule

/-- The schedule state space is nonempty whenever it has an initial state. -/
theorem pos_Q {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I) : 0 < Q :=
  Nat.lt_of_le_of_lt (Nat.zero_le L.init.val) L.init.isLt

/-- Run the layer-indexed schedule for `w.length` steps starting at phase `t`.
Once the phase reaches `T`, the schedule emits no further outputs. -/
def run {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I) (t : Nat)
    (x : Fin Q) : List I → List Bool
  | [] => []
  | a :: w =>
      if h : t < T then
        L.out ⟨t, h⟩ x a :: run L (t + 1) (L.step ⟨t, h⟩ x a) w
      else []

theorem run_nil {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I)
    (t : Nat) (x : Fin Q) : L.run t x [] = [] := rfl

theorem run_cons {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I)
    (t : Nat) (x : Fin Q) (a : I) (w : List I) :
    L.run t x (a :: w) =
      if h : t < T then
        L.out ⟨t, h⟩ x a :: L.run (t + 1) (L.step ⟨t, h⟩ x a) w
      else [] := rfl

end LayeredSchedule

/-- Cost of the free-clock/layer-specific schedule when each layer has
capacity `Q`; no phase information is stored in the persistent state. -/
def freeClockBits {T Q : Nat} {I : Type} (_L : LayeredSchedule T Q I) : Nat :=
  ceilLog2 Q

/-- Number of states in the state-carried-phase time-invariant machine. -/
def phaseCarryStates {T Q : Nat} {I : Type} (_L : LayeredSchedule T Q I) : Nat :=
  T * Q

/-- State cost of carrying the phase in the time-invariant machine state. -/
def phaseCarryBits {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I) : Nat :=
  ceilLog2 (phaseCarryStates L)

/-- Total bits of the explicit-clock-interface realization: `Q` state bits
plus `ceilLog2 T` bits of phase label in the clock port. -/
def clockPortBits {T Q : Nat} {I : Type} (_L : LayeredSchedule T Q I) : Nat :=
  ceilLog2 Q + ceilLog2 T

/-- A time-invariant Mealy machine with a chosen initial state realizes the
layered schedule at horizon `T` when it matches the schedule on every input
word of length at most `T`. -/
def RealizesSchedule {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I)
    (m : Nat) (M : Machine m I) (y0 : Fin m) : Prop :=
  ∀ w : List I, w.length ≤ T → M.run y0 w = L.run 0 L.init w

/-! ## Time-indexed unfolding of a time-invariant machine -/

/-- The time-indexed unfolding of a time-invariant machine: every layer has
the same state space and the same transition/output functions. -/
def unfoldMachine {m : Nat} {I : Type} (M : Machine m I) (y0 : Fin m)
    (T : Nat) : LayeredSchedule T m I where
  init := y0
  step _ x a := M.step x a
  out _ x a := M.out x a

theorem unfoldMachine_run {m : Nat} {I : Type} (M : Machine m I) (y0 : Fin m)
    (T : Nat) :
    ∀ (t : Nat) (x : Fin m) (w : List I), t + w.length ≤ T →
      (unfoldMachine M y0 T).run t x w = M.run x w := by
  intro t x w
  induction w generalizing t x with
  | nil => intro _; rfl
  | cons a w' ih =>
      intro hlen
      have htT : t < T := by
        simp only [List.length_cons] at hlen
        omega
      rw [LayeredSchedule.run_cons, dite_eq_left htT]
      simp only [Machine.run]
      congr 1
      exact ih (t + 1) (M.step x a) (by
        simp only [List.length_cons] at hlen
        omega)

theorem unfoldMachine_realizes {m : Nat} {I : Type} (M : Machine m I)
    (y0 : Fin m) (T : Nat) :
    RealizesSchedule (unfoldMachine M y0 T) m M y0 := by
  intro w hw
  have h := unfoldMachine_run M y0 T 0 y0 w (by simpa using hw)
  exact h.symm

/-! ## State-carried phase: `Fin T × Fin Q` encoded in `Fin (T * Q)` -/

def encodePair {T Q : Nat} (t : Fin T) (q : Fin Q) : Fin (T * Q) :=
  ⟨t.val * Q + q.val, by
    have h1 : t.val * Q + q.val < t.val * Q + Q :=
      Nat.add_lt_add_left q.isLt (t.val * Q)
    have h2 : t.val * Q + Q = (t.val + 1) * Q := by
      rw [Nat.add_mul, Nat.one_mul]
    have h3 : (t.val + 1) * Q ≤ T * Q := Nat.mul_le_mul_right Q t.isLt
    have h12 : t.val * Q + q.val < (t.val + 1) * Q := by
      rw [← h2]
      exact h1
    exact Nat.lt_of_lt_of_le h12 h3
  ⟩

def decodePhase {T Q : Nat} (_hQ : 0 < Q) (i : Fin (T * Q)) : Fin T :=
  ⟨i.val / Q, by
    have hi : i.val < T * Q := i.isLt
    have hi' : i.val < Q * T := by
      rw [Nat.mul_comm Q T]
      exact hi
    exact Nat.div_lt_of_lt_mul (n := Q) (k := T) hi'
  ⟩

def decodeLocal {T Q : Nat} (hQ : 0 < Q) (i : Fin (T * Q)) : Fin Q :=
  ⟨i.val % Q, Nat.mod_lt i.val hQ⟩

theorem decodePhase_encodePair {T Q : Nat} (hQ : 0 < Q) (t : Fin T)
    (q : Fin Q) : decodePhase hQ (encodePair t q) = t := by
  apply Fin.ext
  change (t.val * Q + q.val) / Q = t.val
  rw [Nat.mul_comm t.val Q, Nat.mul_add_div hQ, Nat.div_eq_of_lt q.isLt,
    Nat.add_zero]

theorem decodeLocal_encodePair {T Q : Nat} (hQ : 0 < Q) (t : Fin T)
    (q : Fin Q) : decodeLocal hQ (encodePair t q) = q := by
  apply Fin.ext
  change (t.val * Q + q.val) % Q = q.val
  rw [Nat.mul_comm t.val Q, Nat.mul_add_mod, Nat.mod_eq_of_lt q.isLt]

/-- Time-invariant machine carrying the phase in its state. -/
def phaseMachine {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I) :
    Machine (T * Q) I where
  step i a :=
    let t := decodePhase L.pos_Q i
    let x := decodeLocal L.pos_Q i
    if h : t.val + 1 < T then
      encodePair ⟨t.val + 1, h⟩ (L.step t x a)
    else
      encodePair t x
  out i a :=
    let t := decodePhase L.pos_Q i
    let x := decodeLocal L.pos_Q i
    L.out t x a

theorem phaseMachine_out {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I)
    (t : Fin T) (x : Fin Q) (a : I) :
    (phaseMachine L).out (encodePair t x) a = L.out t x a := by
  simp [phaseMachine, decodePhase_encodePair, decodeLocal_encodePair]

theorem phaseMachine_step {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I)
    (t : Fin T) (x : Fin Q) (a : I) :
    (phaseMachine L).step (encodePair t x) a =
      if h : t.val + 1 < T then
        encodePair ⟨t.val + 1, h⟩ (L.step t x a)
      else
        encodePair t x := by
  simp [phaseMachine, decodePhase_encodePair, decodeLocal_encodePair]

theorem phaseMachine_run {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I) :
    ∀ (t : Nat) (ht : t < T) (x : Fin Q) (w : List I),
      w.length ≤ T - t →
      (phaseMachine L).run (encodePair ⟨t, ht⟩ x) w = L.run t x w := by
  intro t ht x w
  induction w generalizing t x with
  | nil => intro _; rfl
  | cons a w' ih =>
      intro hlen
      simp only [Machine.run]
      rw [phaseMachine_out L ⟨t, ht⟩ x a]
      rw [LayeredSchedule.run_cons, dite_eq_left ht]
      congr 1
      rw [phaseMachine_step L ⟨t, ht⟩ x a]
      by_cases hnext : t + 1 < T
      · rw [dite_eq_left hnext]
        exact ih (t + 1) hnext (L.step ⟨t, ht⟩ x a) (by
          simp only [List.length_cons] at hlen
          omega)
      · rw [dite_eq_right hnext]
        have hwlen : w'.length = 0 := by
          simp only [List.length_cons] at hlen
          omega
        have hw' : w' = [] := List.eq_nil_of_length_eq_zero hwlen
        subst hw'
        rfl

theorem phaseMachine_realizes {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (hT : 0 < T) :
    RealizesSchedule L (T * Q) (phaseMachine L)
      (encodePair ⟨0, hT⟩ L.init) := by
  intro w hw
  exact phaseMachine_run L 0 hT L.init w (by simpa using hw)

/-- State-carried-phase achievability with `T * Q` states. -/
theorem phaseCarry_achievable {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (hT : 0 < T) :
    ∃ (M : Machine (T * Q) I) (y0 : Fin (T * Q)),
      RealizesSchedule L (T * Q) M y0 :=
  ⟨phaseMachine L, encodePair ⟨0, hT⟩ L.init, phaseMachine_realizes L hT⟩

/-! ## Explicit clock port: phase supplied by the interface -/

/-- Time-invariant machine with an explicit clock port: the input event
carries both the phase and the data symbol, while the persistent state only
has `Q` values. -/
def clockPortMachine {T Q : Nat} {I : Type} (L : LayeredSchedule T Q I) :
    Machine Q (Fin T × I) where
  step x p := L.step p.1 x p.2
  out x p := L.out p.1 x p.2

/-- Tag each data event at position `t` with phase `t`; events beyond the
declared horizon are dropped (matching the truncated schedule run). -/
def phasedInputs (T : Nat) {I : Type} : Nat → List I → List (Fin T × I)
  | _, [] => []
  | t, a :: w =>
      if h : t < T then
        (⟨t, h⟩, a) :: phasedInputs T (t + 1) w
      else []

theorem phasedInputs_cons (T : Nat) {I : Type} (t : Nat) (a : I)
    (w : List I) :
    phasedInputs T t (a :: w) =
      if h : t < T then
        (⟨t, h⟩, a) :: phasedInputs T (t + 1) w
      else [] := rfl

theorem clockPortMachine_run {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) :
    ∀ (t : Nat) (x : Fin Q) (w : List I),
      (clockPortMachine L).run x (phasedInputs T t w) = L.run t x w := by
  intro t x w
  induction w generalizing t x with
  | nil => rfl
  | cons a w' ih =>
      by_cases h : t < T
      · rw [phasedInputs_cons, dite_eq_left h]
        simp only [Machine.run, clockPortMachine]
        rw [LayeredSchedule.run_cons, dite_eq_left h]
        congr 1
        exact ih (t + 1) (L.step ⟨t, h⟩ x a)
      · rw [phasedInputs_cons, dite_eq_right h]
        rw [LayeredSchedule.run_cons, dite_eq_right h]
        rfl

/-- Recovery of layered behavior through an explicit interface clock port
with `Q` persistent states. -/
theorem clockPortMachine_realizes {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (w : List I) :
    (clockPortMachine L).run L.init (phasedInputs T 0 w)
      = L.run 0 L.init w :=
  clockPortMachine_run L 0 L.init w

/-! ## Clock-cost inequalities -/

theorem freeClockBits_le_phaseCarryBits {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (hT : 0 < T) :
    freeClockBits L ≤ phaseCarryBits L := by
  unfold freeClockBits phaseCarryBits phaseCarryStates
  apply ceilLog2_mono L.pos_Q
  rw [Nat.mul_comm]
  exact Nat.le_mul_of_pos_right Q hT

theorem phaseCarryBits_le_clockPortBits {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (hT : 0 < T) :
    phaseCarryBits L ≤ clockPortBits L := by
  unfold phaseCarryBits phaseCarryStates clockPortBits
  have h := ceilLog2_mul_le hT L.pos_Q
  rw [Nat.add_comm] at h
  exact h

/-! ## Transient chain witness: tight `ceilLog2 T` clock/phase cost -/

/-- Output bit at time `k` for horizon `T`: `true` only at the final step. -/
def chainBit (T : Nat) (k : Nat) : Bool := decide (k + 1 = T)

/-- Free-clock schedule of the transient chain: one state per phase, output
`false` until the final phase and `true` at phase `T-1`. -/
def chainSchedule (T : Nat) : LayeredSchedule T 1 Unit where
  init := ⟨0, Nat.zero_lt_one⟩
  step _ _ _ := ⟨0, Nat.zero_lt_one⟩
  out t _ _ := chainBit T t.val

theorem chainSchedule_run_from (T : Nat) :
    ∀ (k t : Nat) (x : Fin 1), t + k ≤ T →
      (chainSchedule T).run t x (List.replicate k ()) =
        (List.range k).map (fun i => chainBit T (t + i)) := by
  intro k
  induction k with
  | zero =>
      intro t x _
      rfl
  | succ k ih =>
      intro t x htk
      have htT : t < T := by omega
      rw [List.replicate_succ, LayeredSchedule.run_cons, dite_eq_left htT]
      rw [ih (t + 1) ((chainSchedule T).step ⟨t, htT⟩ x ()) (by omega)]
      rw [List.range_succ_eq_map, List.map_cons, List.map_map]
      apply congrArg (List.cons (chainBit T t))
      apply List.map_congr_left
      intro i _
      unfold chainBit
      have hidx : (t + 1 + i) + 1 = t + (Nat.succ i) + 1 := by omega
      rw [hidx]
      rfl

theorem chainSchedule_run_replicate (T k : Nat) (hk : k ≤ T) :
    (chainSchedule T).run 0 (chainSchedule T).init (List.replicate k ()) =
      (List.range k).map (chainBit T) := by
  have h := chainSchedule_run_from T k 0 (chainSchedule T).init (by omega)
  simpa using h

/-- Forward iteration of a Mealy machine on a fixed input symbol. -/
def stepN {n : Nat} {I : Type} (M : Machine n I) (a : I) :
    Nat → Fin n → Fin n
  | 0, x => x
  | k + 1, x => M.step (stepN M a k x) a

theorem stepN_add {n : Nat} {I : Type} (M : Machine n I) (a : I)
    (p q : Nat) (x : Fin n) :
    stepN M a (p + q) x = stepN M a q (stepN M a p x) := by
  induction q generalizing x with
  | zero => rfl
  | succ q ih =>
      change M.step (stepN M a (p + q) x) a
        = M.step (stepN M a q (stepN M a p x)) a
      rw [ih x]

theorem stepN_succ_shift {n : Nat} {I : Type} (M : Machine n I) (a : I)
    (k : Nat) (x : Fin n) :
    stepN M a (k + 1) x = stepN M a k (M.step x a) := by
  induction k generalizing x with
  | zero => rfl
  | succ k ih =>
      change M.step (stepN M a (k + 1) x) a
        = M.step (stepN M a k (M.step x a)) a
      rw [ih x]

theorem run_replicate_eq_map {n : Nat} {I : Type} (M : Machine n I)
    (a : I) (x : Fin n) (k : Nat) :
    M.run x (List.replicate k a) =
      (List.range k).map (fun i => M.out (stepN M a i x) a) := by
  induction k generalizing x with
  | zero => rfl
  | succ k ih =>
      rw [List.replicate_succ]
      simp only [Machine.run]
      rw [ih (M.step x a)]
      rw [List.range_succ_eq_map, List.map_cons, List.map_map]
      apply congrArg (List.cons (M.out x a))
      apply List.map_congr_left
      intro i _
      change M.out (stepN M a i (M.step x a)) a
        = M.out (stepN M a (i + 1) x) a
      rw [stepN_succ_shift M a i x]

/-- Concrete time-invariant chain machine: `T` states with a transient
output `0` and a final output `1`. -/
def chainInit (T : Nat) (hT : 0 < T) : Fin T := ⟨0, hT⟩

def chainMachine (T : Nat) : Machine T Unit where
  step x _ := if h : x.val + 1 < T then ⟨x.val + 1, h⟩ else x
  out x _ := decide (x.val + 1 = T)

theorem chainMachine_stepN (T : Nat) (hT : 0 < T) :
    ∀ (k : Nat) (hk : k < T),
      stepN (chainMachine T) () k (chainInit T hT) = ⟨k, hk⟩ := by
  intro k
  induction k with
  | zero =>
      intro hk
      apply Fin.ext
      rfl
  | succ k ih =>
      intro hk
      have hk' : k < T := by omega
      change (chainMachine T).step
        (stepN (chainMachine T) () k (chainInit T hT)) () = ⟨k + 1, hk⟩
      rw [ih hk']
      simp only [chainMachine]
      rw [dite_eq_left hk]

theorem chainMachine_run_replicate (T : Nat) (hT : 0 < T) (k : Nat)
    (hk : k ≤ T) :
    (chainMachine T).run (chainInit T hT) (List.replicate k ()) =
      (List.range k).map (chainBit T) := by
  rw [run_replicate_eq_map]
  apply List.map_congr_left
  intro i hi
  have hiT : i < T := Nat.lt_of_lt_of_le (List.mem_range.mp hi) hk
  have hstate := chainMachine_stepN T hT i hiT
  unfold chainBit
  rw [hstate]
  simp [chainMachine]

theorem list_unit_eq_replicate : ∀ (w : List Unit),
    w = List.replicate w.length () := by
  intro w
  induction w with
  | nil => rfl
  | cons a ws ih =>
      cases a
      change () :: ws = List.replicate (ws.length + 1) ()
      rw [List.replicate_succ]
      exact congrArg (List.cons ()) ih

theorem chainMachine_realizes_chainSchedule (T : Nat) (hT : 0 < T) :
    RealizesSchedule (chainSchedule T) T (chainMachine T)
      (chainInit T hT) := by
  intro w hw
  have hwrep : w = List.replicate w.length () := list_unit_eq_replicate w
  rw [hwrep]
  rw [chainMachine_run_replicate T hT w.length hw]
  rw [chainSchedule_run_replicate T w.length hw]

/-- Lower bound: any time-invariant machine producing the chain trace
`0^{T-1}1` has at least `T` states. -/
theorem chain_lower_bound (T : Nat) (hT : 0 < T) {m : Nat}
    (M : Machine m Unit) (y0 : Fin m)
    (hbeh : M.run y0 (List.replicate T ())
      = (List.range T).map (chainBit T)) :
    T ≤ m := by
  have hpoint : ∀ (k : Nat) (hk : k < T),
      M.out (stepN M () k y0) () = chainBit T k := by
    intro k hk
    have hmap : (List.range T).map (fun i => M.out (stepN M () i y0) ())
        = (List.range T).map (chainBit T) := by
      rw [← run_replicate_eq_map M () y0 T, hbeh]
    exact (List.map_inj_left.mp hmap) k (List.mem_range.mpr hk)
  let f : Fin T → Fin m := fun k => stepN M () k.val y0
  have hinj : Function.Injective f := by
    intro a b hab
    by_cases hne : a = b
    · exact hne
    · exfalso
      have hvalne : a.val ≠ b.val := fun h => hne (Fin.ext h)
      have distinct : ∀ {u v : Fin T}, u.val < v.val →
          stepN M () u.val y0 = stepN M () v.val y0 → False := by
        intro u v huv huvEq
        let r := T - 1 - v.val
        have hvr : v.val + r = T - 1 := by omega
        have hstep : stepN M () (u.val + r) y0 = stepN M () (v.val + r) y0 := by
          have h := congrArg (stepN M () r) huvEq
          rw [← stepN_add M () u.val r y0, ← stepN_add M () v.val r y0] at h
          exact h
        have hout := congrArg (fun z : Fin m => M.out z ()) hstep
        have hu : u.val + r < T := by omega
        have hv : T - 1 < T := by omega
        have hpu := hpoint (u.val + r) hu
        have hpv := hpoint (T - 1) hv
        rw [hvr] at hout
        rw [hpu, hpv] at hout
        have hfalse : chainBit T (u.val + r) = false := by
          unfold chainBit
          exact decide_eq_false (by omega)
        have htrue : chainBit T (T - 1) = true := by
          unfold chainBit
          exact decide_eq_true (by omega)
        rw [hfalse, htrue] at hout
        cases hout
      rcases Nat.lt_or_gt_of_ne hvalne with hlt | hgt
      · exact distinct hlt hab
      · exact distinct hgt hab.symm
  exact fin_injective_le f hinj

/-! ## Minimal time-invariant state and bit cost -/

def TimeInvariantAchievable {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (m : Nat) : Prop :=
  ∃ (M : Machine m I) (y0 : Fin m), RealizesSchedule L m M y0

def MinimalTimeInvariantStates {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (m : Nat) : Prop :=
  TimeInvariantAchievable L m ∧
    ∀ m' : Nat, TimeInvariantAchievable L m' → m ≤ m'

def TimeInvariantBitsAchievable {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (b : Nat) : Prop :=
  ∃ m : Nat, TimeInvariantAchievable L m ∧ b = ceilLog2 m

def MinimalTimeInvariantBits {T Q : Nat} {I : Type}
    (L : LayeredSchedule T Q I) (b : Nat) : Prop :=
  TimeInvariantBitsAchievable L b ∧
    ∀ b' : Nat, TimeInvariantBitsAchievable L b' → b ≤ b'

theorem chainSchedule_minimalStates (T : Nat) (hT : 0 < T) :
    MinimalTimeInvariantStates (chainSchedule T) T := by
  constructor
  · exact ⟨chainMachine T, chainInit T hT,
      chainMachine_realizes_chainSchedule T hT⟩
  · intro m hm
    rcases hm with ⟨M, y0, hreal⟩
    have hrun := hreal (List.replicate T ()) (by simp)
    have hbeh : M.run y0 (List.replicate T ())
        = (List.range T).map (chainBit T) := by
      calc
        M.run y0 (List.replicate T ())
            = (chainSchedule T).run 0 (chainSchedule T).init
                (List.replicate T ()) := hrun
        _ = (List.range T).map (chainBit T) :=
              chainSchedule_run_replicate T T (Nat.le_refl T)
    exact chain_lower_bound T hT M y0 hbeh

theorem chainSchedule_minimalBits (T : Nat) (hT : 0 < T) :
    MinimalTimeInvariantBits (chainSchedule T) (ceilLog2 T) := by
  constructor
  · exact ⟨T, ⟨chainMachine T, chainInit T hT,
      chainMachine_realizes_chainSchedule T hT⟩, rfl⟩
  · intro b hb
    rcases hb with ⟨m, hm, rfl⟩
    exact ceilLog2_mono hT ((chainSchedule_minimalStates T hT).2 m hm)

theorem chainSchedule_freeClockBits (T : Nat) :
    freeClockBits (chainSchedule T) = 0 := by
  unfold freeClockBits
  change ceilLog2 1 = 0
  exact ceilLog2_one

theorem chainSchedule_phaseCarryBits (T : Nat) :
    phaseCarryBits (chainSchedule T) = ceilLog2 T := by
  unfold phaseCarryBits phaseCarryStates
  change ceilLog2 (T * 1) = ceilLog2 T
  rw [Nat.mul_one]

theorem chainSchedule_clockPortBits (T : Nat) :
    clockPortBits (chainSchedule T) = ceilLog2 T := by
  unfold clockPortBits
  change ceilLog2 1 + ceilLog2 T = ceilLog2 T
  rw [ceilLog2_one, Nat.zero_add]

/-- Clock-cost separation on the transient chain: the free-clock schedule
costs `0` bits, the state-carried phase machine and the explicit clock port
both cost exactly `ceilLog2 T` bits, and `T` states are minimal for any
time-invariant realization. -/
theorem chainSchedule_clockCost_separation (T : Nat) (hT : 0 < T) :
    freeClockBits (chainSchedule T) = 0 ∧
    MinimalTimeInvariantStates (chainSchedule T) T ∧
    MinimalTimeInvariantBits (chainSchedule T) (ceilLog2 T) ∧
    phaseCarryBits (chainSchedule T) = ceilLog2 T ∧
    clockPortBits (chainSchedule T) = ceilLog2 T :=
  ⟨chainSchedule_freeClockBits T,
   chainSchedule_minimalStates T hT,
   chainSchedule_minimalBits T hT,
   chainSchedule_phaseCarryBits T,
   chainSchedule_clockPortBits T⟩

/-- Two-phase concrete witness (`T = 2`): free-clock cost `0` bits versus
minimal time-invariant / explicit-clock cost `1` bit. -/
theorem twoPhase_clockCost_separation :
    freeClockBits (chainSchedule 2) = 0 ∧
    MinimalTimeInvariantStates (chainSchedule 2) 2 ∧
    MinimalTimeInvariantBits (chainSchedule 2) 1 ∧
    phaseCarryBits (chainSchedule 2) = 1 ∧
    clockPortBits (chainSchedule 2) = 1 := by
  have hT : 0 < 2 := by decide
  have hbits : ceilLog2 2 = 1 := ceilLog2_two
  have h := chainSchedule_clockCost_separation 2 hT
  simp only [hbits] at h
  exact h

end Round7

end ContextualProofs
