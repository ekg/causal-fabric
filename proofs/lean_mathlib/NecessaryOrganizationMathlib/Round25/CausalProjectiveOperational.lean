import NecessaryOrganizationMathlib.Round25.CausalOperationalCollision
import NecessaryOrganizationMathlib.CausalOrganization.CausalProjective

/-!
# Operational projective encoder over a finite field

Defines a genuine `CausalEncoder` instance whose state is the last `D` source
pairs over `F_q` and whose streams are the `(q+1)q^D` projective first/second
polynomial streams from `CausalProjective`.  We prove that this operational
encoder satisfies `Decodes` (pair decodability at every state), has exactly
`q^(2D)` states, and therefore attains the operational memory theorem equality.
-/

namespace NecessaryOrganizationMathlib
namespace Round25
namespace CausalProjectiveOperational

open NecessaryOrganizationMathlib.Round25.CausalOperational
open NecessaryOrganizationMathlib.Round25.CausalOperationalGeneral
open NecessaryOrganizationMathlib.Round25.CausalOperationalCollision
open NecessaryOrganizationMathlib.CausalProjective
open scoped BigOperators

universe u

variable {F : Type u} [Field F] [Fintype F] [DecidableEq F]

abbrev Q (F : Type u) [Fintype F] := Fintype.card F
abbrev Stream (F : Type u) [Field F] (D : Nat) :=
  firstClass (F := F) D ⊕ secondClass (F := F) D
abbrev State (F : Type u) [Fintype F] (D : Nat) :=
  Fin D → Fin (Q F) × Fin (Q F)

noncomputable def eF : Fin (Q F) ≃ F := (Fintype.equivFin F).symm

noncomputable def streamEquiv (D : Nat) :
    Fin (Fintype.card (Stream F D)) ≃ Stream F D :=
  (Fintype.equivFin (Stream F D)).symm

def shiftStep {D : Nat} (s : State F D) (x : Fin (Q F) × Fin (Q F)) : State F D :=
  fun t : Fin D =>
    if h : t.val + 1 < D then s ⟨t.val + 1, h⟩ else x

noncomputable def initialState (D : Nat) : State F D :=
  fun _ => (eF.symm 0, eF.symm 0)

/-- Projective stream output at the current source pair, given last-D history
state and current source pair. -/
noncomputable def outVal (D : Nat) (str : Stream F D) (s : State F D)
    (x : Fin (Q F) × Fin (Q F)) : F :=
  let A : F := eF x.1
  let B : F := eF x.2
  match str with
  | Sum.inl a =>
      A + a ⟨0, Nat.succ_pos D⟩ * B +
        ∑ j : Fin D,
          a ⟨j.val + 1, by omega⟩ *
            (eF (s ⟨D - 1 - j.val, by omega⟩).2)
  | Sum.inr b =>
      B + ∑ j : Fin D,
          b j * (eF (s ⟨D - 1 - j.val, by omega⟩).1)

noncomputable def output (D : Nat) (i : Fin (Fintype.card (Stream F D)))
    (s : State F D) (x : Fin (Q F) × Fin (Q F)) : Fin (Q F) :=
  eF.symm (outVal D (streamEquiv D i) s x)

noncomputable abbrev projectiveEncoder (D : Nat) :
    CausalEncoder (Q F) (Fintype.card (Stream F D)) where
  State := State F D
  instFintype := inferInstance
  instDecEq := inferInstance
  init := initialState D
  step := shiftStep
  out := fun i s x => eF.symm (outVal D (streamEquiv D i) s x)

theorem state_card (D : Nat) :
    Fintype.card (State F D) = (Q F) ^ (2 * D) := by
  simp [State, Q, Fintype.card_fun, Fintype.card_prod]
  have hq2 : Q F * Q F = (Q F) ^ 2 := by ring
  rw [hq2, pow_mul]

theorem stream_card (D : Nat) :
    Fintype.card (Stream F D) = (Q F + 1) * (Q F) ^ D := by
  simpa [Q] using causalProjective_card_eq_mul (F := F) D

/-- A sequence of source pairs indexed by natural time (used to describe the
operational state after a finite prefix). -/
noncomputable def stateEval (D : Nat) (s : State F D)
    (u : Nat → Fin (Q F) × Fin (Q F)) : Nat → State F D
  | 0 => s
  | t + 1 => shiftStep (stateEval D s u t) (u t)

theorem stateEval_succ (D : Nat) (s : State F D)
    (u : Nat → Fin (Q F) × Fin (Q F)) (t : Nat) :
    stateEval D s u (t + 1) = shiftStep (stateEval D s u t) (u t) := rfl

/-- Entrywise formula for the finite shift register state before commitment t:
old entries come from the initial state; newer entries come from the prefix. -/
theorem stateEval_entry (D : Nat) (s : State F D)
    (u : Nat → Fin (Q F) × Fin (Q F)) :
    ∀ (t : Nat) (r : Fin D),
      stateEval D s u t r =
        if h : r.val + t < D then s ⟨r.val + t, h⟩
        else u (r.val + t - D) := by
  intro t
  induction t with
  | zero =>
      intro r
      simp [stateEval]
  | succ t ih =>
      intro r
      rw [stateEval_succ]
      unfold shiftStep
      by_cases hstep : r.val + 1 < D
      · rw [dif_pos hstep]
        have h := ih ⟨r.val + 1, hstep⟩
        by_cases hlt : r.val + 1 + t < D
        · have htarget : r.val + (t + 1) < D := by omega
          rw [h]
          simp [hlt, htarget]
          congr 2
          omega
        · have htarget : ¬ r.val + (t + 1) < D := by omega
          rw [h]
          simp [hlt, htarget]
          congr 1
          omega
      · rw [dif_neg hstep]
        have htarget : ¬ r.val + (t + 1) < D := by omega
        simp [htarget]
        congr 1
        omega

theorem stateEval_shift (D : Nat) (s : State F D)
    (v : Nat → Fin (Q F) × Fin (Q F)) (k : Nat) :
    stateEval D s v (k + 1) =
      stateEval D (shiftStep s (v 0)) (fun r => v (r + 1)) k := by
  induction k generalizing s with
  | zero => rfl
  | succ k ih =>
      rw [stateEval_succ (D := D) (s := s) (u := v) (t := k + 1)]
      rw [stateEval_succ (D := D) (s := shiftStep s (v 0)) (u := fun r => v (r + 1)) (t := k)]
      rw [ih s]

/-- Extend a length-(D+1) word to a natural-time sequence by repeating its
last symbol after the horizon. -/
noncomputable def extWord {D : Nat} (u : Word (Source (Q F)) (D + 1)) :
    Nat → Fin (Q F) × Fin (Q F) :=
  fun t => if h : t < D + 1 then u ⟨t, h⟩ else u ⟨0, Nat.succ_pos D⟩

/-- Output at time t of the operational encoder is the projective formula
evaluated at the state after the previous t inputs. -/
theorem outWord_eval (D : Nat) (s : State F D)
    (i : Fin (Fintype.card (Stream F D)))
    (u : Word (Source (Q F)) (D + 1)) (t : Fin (D + 1)) :
    eF (outWord (projectiveEncoder (F := F) D) s i u t) =
      outVal D (streamEquiv D i) (stateEval D s (extWord u) t.val) (u t) := by
  have aux : ∀ (n : Nat) (s' : State F D) (u' : Word (Source (Q F)) n)
      (t : Fin n), ∀ (v : Nat → Fin (Q F) × Fin (Q F)),
        (∀ k : Fin n, v k.val = u' k) →
        eF (outWord (projectiveEncoder (F := F) D) s' i u' t) =
          outVal D (streamEquiv D i) (stateEval D s' v t.val) (u' t) := by
    intro n
    induction n with
    | zero => intro s' u' t; exact Fin.elim0 t
    | succ n ih =>
        intro s' u' t v hv
        refine Fin.cases ?_ ?_ t
        · change eF ((projectiveEncoder (F := F) D).out i s' (u' 0)) =
              outVal D (streamEquiv D i) (stateEval D s' v 0) (u' 0)
          simp [projectiveEncoder, output, stateEval]
        · intro k
          have hOut : outWord (projectiveEncoder (F := F) D) s' i
              (Fin.cons (u' 0) (Fin.tail u')) (Fin.succ k) =
              outWord (projectiveEncoder (F := F) D) (shiftStep s' (u' 0)) i
                (Fin.tail u') k := by
            rw [outWord_cons]
            rfl
          have hu : u' = Fin.cons (u' 0) (Fin.tail u') := by
            apply funext; intro j
            refine Fin.cases ?_ ?_ j
            · rfl
            · intro j'; rfl
          rw [hu, hOut]
          let v' : Nat → Fin (Q F) × Fin (Q F) := fun r => v (r + 1)
          have hv' : ∀ k : Fin n, v' k.val = Fin.tail u' k := by
            intro k
            have h := hv (Fin.succ k)
            simpa [v', Fin.tail] using h
          have hv0 : v 0 = u' 0 := by simpa using hv 0
          have hstate : stateEval D s' v (k.val + 1) =
              stateEval D (shiftStep s' (u' 0)) v' k.val := by
            have h := stateEval_shift D s' v k.val
            rw [hv0] at h
            exact h
          have hres := ih (shiftStep s' (u' 0)) (Fin.tail u') k v' hv'
          change eF (outWord (projectiveEncoder (F := F) D)
              (shiftStep s' (u' 0)) i (Fin.tail u') k) =
            outVal D (streamEquiv D i)
              (stateEval D s' v (k.val + 1)) (Fin.tail u' k)
          rw [hstate]
          exact hres
  refine aux (D + 1) s u t (extWord u) ?_
  intro k
  simp [extWord, k.isLt]

lemma stateEntryB (D : Nat) (s : State F D) (u : Word (Source (Q F)) (D + 1))
    (t : Fin (D + 1)) (j : Fin D) :
    eF (stateEval D s (extWord u) t.val ⟨D - 1 - j.val, by omega⟩).2 =
      if h : j.val < t.val then eF (u ⟨t.val - j.val - 1, by omega⟩).2
      else eF (s ⟨D - 1 - j.val + t.val, by omega⟩).2 := by
  have hd : (D - 1 - j.val) + t.val - D = t.val - j.val - 1 := by omega
  rw [stateEval_entry]
  by_cases hj : j.val < t.val
  · have hlt : ¬ (D - 1 - j.val) + t.val < D := by omega
    have hcond2 : t.val ≤ D + 1 + j.val := by omega
    rw [dif_neg hlt]
    simp [hj, extWord, hd, hcond2]
  · have hge : (D - 1 - j.val) + t.val < D := by omega
    rw [dif_pos hge]
    simp [hj]

lemma stateEntryA (D : Nat) (s : State F D) (u : Word (Source (Q F)) (D + 1))
    (t : Fin (D + 1)) (j : Fin D) :
    eF (stateEval D s (extWord u) t.val ⟨D - 1 - j.val, by omega⟩).1 =
      if h : j.val < t.val then eF (u ⟨t.val - j.val - 1, by omega⟩).1
      else eF (s ⟨D - 1 - j.val + t.val, by omega⟩).1 := by
  have hd : (D - 1 - j.val) + t.val - D = t.val - j.val - 1 := by omega
  rw [stateEval_entry]
  by_cases hj : j.val < t.val
  · have hlt : ¬ (D - 1 - j.val) + t.val < D := by omega
    have hcond2 : t.val ≤ D + 1 + j.val := by omega
    rw [dif_neg hlt]
    simp [hj, extWord, hd, hcond2]
  · have hge : (D - 1 - j.val) + t.val < D := by omega
    rw [dif_pos hge]
    simp [hj]

lemma first_diff (D : Nat) (a : Fin (D+1) → F) (s : State F D)
    (u v : Word (Source (Q F)) (D + 1)) (t : Fin (D + 1)) :
    outVal D (Sum.inl a) (stateEval D s (extWord u) t.val) (u t) -
      outVal D (Sum.inl a) (stateEval D s (extWord v) t.val) (v t) =
    (eF (u t).1 - eF (v t).1) +
      a ⟨0, Nat.succ_pos D⟩ * (eF (u t).2 - eF (v t).2) +
      ∑ j : Fin D,
        a ⟨j.val + 1, by omega⟩ *
          (if h : j.val < t.val then
            (eF (u ⟨t.val - j.val - 1, by omega⟩).2 -
             eF (v ⟨t.val - j.val - 1, by omega⟩).2) else 0) := by
  rw [outVal, outVal]
  simp only
  have hsumB : (∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        eF (stateEval D s (extWord u) t.val ⟨D - 1 - j.val, by omega⟩).2) =
      (∑ j : Fin D, if h : j.val < t.val then
        a ⟨j.val + 1, by omega⟩ * eF (u ⟨t.val - j.val - 1, by omega⟩).2
        else a ⟨j.val + 1, by omega⟩ * eF (s ⟨D - 1 - j.val + t.val, by omega⟩).2) := by
    apply Finset.sum_congr rfl; intro j _; rw [stateEntryB]; split_ifs <;> ring
  have hsumBv : (∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        eF (stateEval D s (extWord v) t.val ⟨D - 1 - j.val, by omega⟩).2) =
      (∑ j : Fin D, if h : j.val < t.val then
        a ⟨j.val + 1, by omega⟩ * eF (v ⟨t.val - j.val - 1, by omega⟩).2
        else a ⟨j.val + 1, by omega⟩ * eF (s ⟨D - 1 - j.val + t.val, by omega⟩).2) := by
    apply Finset.sum_congr rfl; intro j _; rw [stateEntryB]; split_ifs <;> ring
  rw [hsumB, hsumBv]
  -- compare branch terms and factor sums
  have hsumdiff : (∑ j : Fin D, (if h : j.val < t.val then
        a ⟨j.val + 1, by omega⟩ * eF (u ⟨t.val - j.val - 1, by omega⟩).2
        else a ⟨j.val + 1, by omega⟩ * eF (s ⟨D - 1 - j.val + t.val, by omega⟩).2)) -
      (∑ j : Fin D, (if h : j.val < t.val then
        a ⟨j.val + 1, by omega⟩ * eF (v ⟨t.val - j.val - 1, by omega⟩).2
        else a ⟨j.val + 1, by omega⟩ * eF (s ⟨D - 1 - j.val + t.val, by omega⟩).2)) =
      ∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        (if h : j.val < t.val then
          (eF (u ⟨t.val - j.val - 1, by omega⟩).2 -
           eF (v ⟨t.val - j.val - 1, by omega⟩).2) else 0) := by
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl; intro j _
    split_ifs <;> ring
  rw [← hsumdiff]
  ring


lemma second_diff (D : Nat) (b : Fin D → F) (s : State F D)
    (u v : Word (Source (Q F)) (D + 1)) (t : Fin (D + 1)) :
    outVal D (Sum.inr b) (stateEval D s (extWord u) t.val) (u t) -
      outVal D (Sum.inr b) (stateEval D s (extWord v) t.val) (v t) =
    (eF (u t).2 - eF (v t).2) +
      ∑ j : Fin D,
        b j *
          (if h : j.val < t.val then
            (eF (u ⟨t.val - j.val - 1, by omega⟩).1 -
             eF (v ⟨t.val - j.val - 1, by omega⟩).1) else 0) := by
  rw [outVal, outVal]
  simp only
  have hsumA : (∑ j : Fin D, b j *
        eF (stateEval D s (extWord u) t.val ⟨D - 1 - j.val, by omega⟩).1) =
      (∑ j : Fin D, if h : j.val < t.val then
        b j * eF (u ⟨t.val - j.val - 1, by omega⟩).1
        else b j * eF (s ⟨D - 1 - j.val + t.val, by omega⟩).1) := by
    apply Finset.sum_congr rfl; intro j _; rw [stateEntryA]; split_ifs <;> ring
  have hsumAv : (∑ j : Fin D, b j *
        eF (stateEval D s (extWord v) t.val ⟨D - 1 - j.val, by omega⟩).1) =
      (∑ j : Fin D, if h : j.val < t.val then
        b j * eF (v ⟨t.val - j.val - 1, by omega⟩).1
        else b j * eF (s ⟨D - 1 - j.val + t.val, by omega⟩).1) := by
    apply Finset.sum_congr rfl; intro j _; rw [stateEntryA]; split_ifs <;> ring
  rw [hsumA, hsumAv]
  have hsumdiff : (∑ j : Fin D, (if h : j.val < t.val then
        b j * eF (u ⟨t.val - j.val - 1, by omega⟩).1
        else b j * eF (s ⟨D - 1 - j.val + t.val, by omega⟩).1)) -
      (∑ j : Fin D, (if h : j.val < t.val then
        b j * eF (v ⟨t.val - j.val - 1, by omega⟩).1
        else b j * eF (s ⟨D - 1 - j.val + t.val, by omega⟩).1)) =
      ∑ j : Fin D, b j *
        (if h : j.val < t.val then
          (eF (u ⟨t.val - j.val - 1, by omega⟩).1 -
           eF (v ⟨t.val - j.val - 1, by omega⟩).1) else 0) := by
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl; intro j _
    split_ifs <;> ring
  rw [← hsumdiff]
  ring


lemma min_coeff_conv (D : Nat) (c : Fin (D+1) → F) (k : Fin (D+1))
    (hnz : c k ≠ 0) (hzero : ∀ n : Fin (D+1), n.val < k.val → c n = 0)
    (w : Nat → F) :
    c ⟨0, Nat.succ_pos D⟩ * w k.val +
      ∑ j : Fin D, c ⟨j.val + 1, by omega⟩ *
        (if h : j.val < k.val then w (k.val - j.val - 1) else 0)
      = c k * w 0 := by
  by_cases hk0 : k.val = 0
  · have hk : k = ⟨0, Nat.succ_pos D⟩ := Fin.ext hk0
    subst hk
    have hsum : (∑ j : Fin D, c ⟨j.val + 1, by omega⟩ *
        (if h : j.val < (⟨0, Nat.succ_pos D⟩ : Fin (D+1)).val then
          w ((⟨0, Nat.succ_pos D⟩ : Fin (D+1)).val - j.val - 1) else 0)) = 0 := by
      apply Finset.sum_eq_zero
      intro j _
      have hnot : ¬ j.val < 0 := by omega
      simp [hnot]
    rw [hsum]
    simp
  · have hkpos : 0 < k.val := Nat.pos_of_ne_zero hk0
    let j0 : Fin D := ⟨k.val - 1, by omega⟩
    have hc0 : c ⟨0, Nat.succ_pos D⟩ = 0 := hzero ⟨0, Nat.succ_pos D⟩ (by omega)
    have hcj0 : c ⟨j0.val + 1, by omega⟩ = c k := by
      congr 1
      apply Fin.ext
      dsimp [j0]
      omega
    have hj0val : j0.val = k.val - 1 := rfl
    have hj0lt : j0.val < k.val := by rw [hj0val]; omega
    have hidx : k.val - j0.val - 1 = 0 := by rw [hj0val]; omega
    have hterm : c ⟨j0.val + 1, by omega⟩ *
        (if h : j0.val < k.val then w (k.val - j0.val - 1) else 0)
        = c k * w 0 := by
      simp [hj0lt, hidx, hcj0]
    have hother : ∀ j ∈ (Finset.univ : Finset (Fin D)), j ≠ j0 →
        c ⟨j.val + 1, by omega⟩ *
        (if h : j.val < k.val then w (k.val - j.val - 1) else 0) = 0 := by
      intro j _ hne
      by_cases hjlt : j.val < k.val
      · have hneval : j.val + 1 ≠ k.val := by
          intro heq
          apply hne
          apply Fin.ext
          dsimp [j0]
          omega
        have hlt : j.val + 1 < k.val := by omega
        have hczero : c ⟨j.val + 1, by omega⟩ = 0 := hzero ⟨j.val + 1, by omega⟩ hlt
        simp [hjlt, hczero]
      · simp [hjlt]
    have hsum : (∑ j : Fin D, c ⟨j.val + 1, by omega⟩ *
        (if h : j.val < k.val then w (k.val - j.val - 1) else 0)) =
        c k * w 0 := by
      rw [Finset.sum_eq_single j0 hother (fun hmem => absurd (Finset.mem_univ j0) hmem)]
      exact hterm
    rw [hc0, zero_mul, zero_add]
    exact hsum

noncomputable def dB {D : Nat} (u v : Word (Source (Q F)) (D + 1)) (n : Nat) : F :=
  if h : n < D + 1 then eF (u ⟨n, h⟩).2 - eF (v ⟨n, h⟩).2 else 0

noncomputable def dA {D : Nat} (u v : Word (Source (Q F)) (D + 1)) (n : Nat) : F :=
  if h : n < D + 1 then eF (u ⟨n, h⟩).1 - eF (v ⟨n, h⟩).1 else 0

lemma dB_of_lt {D : Nat} (u v : Word (Source (Q F)) (D + 1)) {n : Nat} (h : n < D + 1) :
    dB u v n = eF (u ⟨n, h⟩).2 - eF (v ⟨n, h⟩).2 := by simp [dB, h]

lemma dA_of_lt {D : Nat} (u v : Word (Source (Q F)) (D + 1)) {n : Nat} (h : n < D + 1) :
    dA u v n = eF (u ⟨n, h⟩).1 - eF (v ⟨n, h⟩).1 := by simp [dA, h]

lemma first_diff_dB (D : Nat) (a : Fin (D+1) → F) (s : State F D)
    (u v : Word (Source (Q F)) (D + 1)) (t : Fin (D + 1)) :
    outVal D (Sum.inl a) (stateEval D s (extWord u) t.val) (u t) -
      outVal D (Sum.inl a) (stateEval D s (extWord v) t.val) (v t) =
    dA u v t.val + a ⟨0, Nat.succ_pos D⟩ * dB u v t.val +
      ∑ j : Fin D,
        a ⟨j.val + 1, by omega⟩ *
          (if h : j.val < t.val then dB u v (t.val - j.val - 1) else 0) := by
  rw [first_diff]
  have ht : t.val < D + 1 := t.isLt
  simp only [dA_of_lt u v ht, dB_of_lt u v ht]
  have hsum : (∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        (if h : j.val < t.val then
          (eF (u ⟨t.val - j.val - 1, by omega⟩).2 -
           eF (v ⟨t.val - j.val - 1, by omega⟩).2) else 0)) =
      ∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        (if h : j.val < t.val then dB u v (t.val - j.val - 1) else 0) := by
    apply Finset.sum_congr rfl
    intro j _
    by_cases hj : j.val < t.val
    · have hp : t.val - j.val - 1 < D + 1 := by omega
      simp [hj, dB_of_lt u v hp]
    · simp [hj]
  rw [hsum]

lemma second_diff_dA (D : Nat) (b : Fin D → F) (s : State F D)
    (u v : Word (Source (Q F)) (D + 1)) (t : Fin (D + 1)) :
    outVal D (Sum.inr b) (stateEval D s (extWord u) t.val) (u t) -
      outVal D (Sum.inr b) (stateEval D s (extWord v) t.val) (v t) =
    dB u v t.val +
      ∑ j : Fin D,
        b j *
          (if h : j.val < t.val then dA u v (t.val - j.val - 1) else 0) := by
  rw [second_diff]
  have ht : t.val < D + 1 := t.isLt
  simp only [dB_of_lt u v ht]
  have hsum : (∑ j : Fin D, b j *
        (if h : j.val < t.val then
          (eF (u ⟨t.val - j.val - 1, by omega⟩).1 -
           eF (v ⟨t.val - j.val - 1, by omega⟩).1) else 0)) =
      ∑ j : Fin D, b j *
        (if h : j.val < t.val then dA u v (t.val - j.val - 1) else 0) := by
    apply Finset.sum_congr rfl
    intro j _
    by_cases hj : j.val < t.val
    · have hp : t.val - j.val - 1 < D + 1 := by omega
      simp [hj, dA_of_lt u v hp]
    · simp [hj]
  rw [hsum]

lemma outVal_eq_of_outWord_eq (D : Nat) (s : State F D)
    (i : Fin (Fintype.card (Stream F D)))
    (u v : Word (Source (Q F)) (D + 1)) (t : Fin (D + 1))
    (h : outWord (projectiveEncoder (F := F) D) s i u t =
         outWord (projectiveEncoder (F := F) D) s i v t) :
    outVal D (streamEquiv D i) (stateEval D s (extWord u) t.val) (u t) =
      outVal D (streamEquiv D i) (stateEval D s (extWord v) t.val) (v t) := by
  have hu := outWord_eval (F := F) D s i u t
  have hv := outWord_eval (F := F) D s i v t
  calc
    outVal D (streamEquiv D i) (stateEval D s (extWord u) t.val) (u t)
        = eF (outWord (projectiveEncoder (F := F) D) s i u t) := hu.symm
    _ = eF (outWord (projectiveEncoder (F := F) D) s i v t) := by rw [h]
    _ = outVal D (streamEquiv D i) (stateEval D s (extWord v) t.val) (v t) := hv

lemma prod_eq_of_eF_sub_zero (p q : Source (Q F))
    (hA : eF p.1 - eF q.1 = 0) (hB : eF p.2 - eF q.2 = 0) : p = q := by
  apply Prod.ext
  · exact eF.injective (sub_eq_zero.mp hA)
  · exact eF.injective (sub_eq_zero.mp hB)

lemma min_coeff_second (D : Nat) (c : Fin D → F) (k : Fin D)
    (hnz : c k ≠ 0) (hzero : ∀ n : Fin D, n.val < k.val → c n = 0)
    (w : Nat → F) :
    ∑ j : Fin D, c j *
      (if h : j.val < k.val + 1 then w (k.val - j.val) else 0)
      = c k * w 0 := by
  rw [Finset.sum_eq_single k]
  · have hlt : k.val < k.val + 1 := by omega
    simp [hlt]
  · intro j _ hne
    by_cases hj : j.val < k.val + 1
    · have hlt : j.val < k.val := by
        have hneval : j.val ≠ k.val := by intro h; exact hne (Fin.ext h)
        omega
      have hcj : c j = 0 := hzero j hlt
      simp [hj, hcj]
    · simp [hj]
  · intro hmem; exact absurd (Finset.mem_univ k) hmem

lemma first_first_zero (D : Nat) (a a' : Fin (D+1) → F) (hneq : a ≠ a')
    (s : State F D) (u v : Word (Source (Q F)) (D + 1))
    (hE : ∀ t : Fin (D+1), outVal D (Sum.inl a) (stateEval D s (extWord u) t.val) (u t) =
      outVal D (Sum.inl a) (stateEval D s (extWord v) t.val) (v t))
    (hE' : ∀ t : Fin (D+1), outVal D (Sum.inl a') (stateEval D s (extWord u) t.val) (u t) =
      outVal D (Sum.inl a') (stateEval D s (extWord v) t.val) (v t)) :
    u ⟨0, Nat.succ_pos D⟩ = v ⟨0, Nat.succ_pos D⟩ := by
  let z : Fin (D+1) := ⟨0, Nat.succ_pos D⟩
  let c : Fin (D+1) → F := fun n => a n - a' n
  have hcne : c ≠ 0 := by
    intro hc
    apply hneq
    funext n
    exact sub_eq_zero.mp (congrFun hc n)
  let S : Finset (Fin (D+1)) := Finset.univ.filter (fun n => c n ≠ 0)
  have hS : S.Nonempty := by
    by_contra hS
    apply hcne
    funext n
    by_contra hn
    exact hS ⟨n, Finset.mem_filter.mpr ⟨Finset.mem_univ n, hn⟩⟩
  let k : Fin (D+1) := S.min' hS
  have hknz : c k ≠ 0 := (Finset.mem_filter.mp (Finset.min'_mem S hS)).2
  have hkzero : ∀ n : Fin (D+1), n.val < k.val → c n = 0 := by
    intro n hn
    by_contra hnz
    have hmem : n ∈ S := Finset.mem_filter.mpr ⟨Finset.mem_univ n, hnz⟩
    have hle : k ≤ n := Finset.min'_le S n hmem
    have hv : k.val ≤ n.val := hle
    omega
  have hA : dA u v k.val + a ⟨0, Nat.succ_pos D⟩ * dB u v k.val +
      ∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0) = 0 := by
    rw [← first_diff_dB D a s u v k]
    exact sub_eq_zero.mpr (hE k)
  have hA' : dA u v k.val + a' ⟨0, Nat.succ_pos D⟩ * dB u v k.val +
      ∑ j : Fin D, a' ⟨j.val + 1, by omega⟩ *
        (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0) = 0 := by
    rw [← first_diff_dB D a' s u v k]
    exact sub_eq_zero.mpr (hE' k)
  have hsumdiff :
      (∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0)) -
      (∑ j : Fin D, a' ⟨j.val + 1, by omega⟩ *
        (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0)) =
      ∑ j : Fin D, (a ⟨j.val + 1, by omega⟩ - a' ⟨j.val + 1, by omega⟩) *
        (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0) := by
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro j _
    by_cases hj : j.val < k.val <;> simp [hj] <;> ring
  have hcomb : (a ⟨0, Nat.succ_pos D⟩ - a' ⟨0, Nat.succ_pos D⟩) * dB u v k.val +
      ∑ j : Fin D, (a ⟨j.val + 1, by omega⟩ - a' ⟨j.val + 1, by omega⟩) *
        (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0) = 0 := by
    have h1 : (dA u v k.val + a ⟨0, Nat.succ_pos D⟩ * dB u v k.val +
          ∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
            (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0)) -
        (dA u v k.val + a' ⟨0, Nat.succ_pos D⟩ * dB u v k.val +
          ∑ j : Fin D, a' ⟨j.val + 1, by omega⟩ *
            (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0)) = 0 := by
      rw [hA, hA', sub_zero]
    have h2 : (dA u v k.val + a ⟨0, Nat.succ_pos D⟩ * dB u v k.val +
          ∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
            (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0)) -
        (dA u v k.val + a' ⟨0, Nat.succ_pos D⟩ * dB u v k.val +
          ∑ j : Fin D, a' ⟨j.val + 1, by omega⟩ *
            (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0)) =
        (a ⟨0, Nat.succ_pos D⟩ - a' ⟨0, Nat.succ_pos D⟩) * dB u v k.val +
        ((∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
            (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0)) -
         (∑ j : Fin D, a' ⟨j.val + 1, by omega⟩ *
            (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0))) := by ring
    rw [h2, hsumdiff] at h1
    exact h1
  have hcomb' : c ⟨0, Nat.succ_pos D⟩ * dB u v k.val +
      ∑ j : Fin D, c ⟨j.val + 1, by omega⟩ *
        (if h : j.val < k.val then dB u v (k.val - j.val - 1) else 0) = 0 := by
    simpa [c] using hcomb
  have hmin := min_coeff_conv D c k hknz hkzero (dB u v)
  have hprod : c k * dB u v 0 = 0 := by
    rw [← hmin]
    exact hcomb'
  have hdB0 : dB u v 0 = 0 := by
    rcases mul_eq_zero.mp hprod with h | h
    · exact absurd h hknz
    · exact h
  have hdB0' : eF (u z).2 - eF (v z).2 = 0 := by
    rw [← dB_of_lt (D := D) u v (n := 0) (Nat.succ_pos D)]
    exact hdB0
  have hA0 : dA u v z.val + a ⟨0, Nat.succ_pos D⟩ * dB u v z.val +
      ∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        (if h : j.val < z.val then dB u v (z.val - j.val - 1) else 0) = 0 := by
    rw [← first_diff_dB D a s u v z]
    exact sub_eq_zero.mpr (hE z)
  have hsumz : (∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
      (if h : j.val < z.val then dB u v (z.val - j.val - 1) else 0)) = 0 := by
    apply Finset.sum_eq_zero
    intro j _
    have hnot : ¬ j.val < z.val := by simp [z]
    simp [hnot]
  have hdA0 : dA u v z.val = 0 := by
    have h := hA0
    rw [hsumz] at h
    have hz : z.val = 0 := rfl
    rw [hz, hdB0] at h
    simpa using h
  have hdA0' : eF (u z).1 - eF (v z).1 = 0 := by
    rw [← dA_of_lt (D := D) u v (n := 0) (Nat.succ_pos D)]
    exact hdA0
  exact prod_eq_of_eF_sub_zero (u z) (v z) hdA0' hdB0'

lemma second_second_zero (D : Nat) (b b' : Fin D → F) (hneq : b ≠ b')
    (s : State F D) (u v : Word (Source (Q F)) (D + 1))
    (hE : ∀ t : Fin (D+1), outVal D (Sum.inr b) (stateEval D s (extWord u) t.val) (u t) =
      outVal D (Sum.inr b) (stateEval D s (extWord v) t.val) (v t))
    (hE' : ∀ t : Fin (D+1), outVal D (Sum.inr b') (stateEval D s (extWord u) t.val) (u t) =
      outVal D (Sum.inr b') (stateEval D s (extWord v) t.val) (v t)) :
    u ⟨0, Nat.succ_pos D⟩ = v ⟨0, Nat.succ_pos D⟩ := by
  let z : Fin (D+1) := ⟨0, Nat.succ_pos D⟩
  let c : Fin D → F := fun n => b n - b' n
  have hcne : c ≠ 0 := by
    intro hc
    apply hneq
    funext n
    exact sub_eq_zero.mp (congrFun hc n)
  let S : Finset (Fin D) := Finset.univ.filter (fun n => c n ≠ 0)
  have hS : S.Nonempty := by
    by_contra hS
    apply hcne
    funext n
    by_contra hn
    exact hS ⟨n, Finset.mem_filter.mpr ⟨Finset.mem_univ n, hn⟩⟩
  let k : Fin D := S.min' hS
  have hknz : c k ≠ 0 := (Finset.mem_filter.mp (Finset.min'_mem S hS)).2
  have hkzero : ∀ n : Fin D, n.val < k.val → c n = 0 := by
    intro n hn
    by_contra hnz
    have hmem : n ∈ S := Finset.mem_filter.mpr ⟨Finset.mem_univ n, hnz⟩
    have hle : k ≤ n := Finset.min'_le S n hmem
    have hv : k.val ≤ n.val := hle
    omega
  let t1 : Fin (D+1) := ⟨k.val + 1, by omega⟩
  have hB : dB u v t1.val +
      ∑ j : Fin D, b j *
        (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0) = 0 := by
    rw [← second_diff_dA D b s u v t1]
    exact sub_eq_zero.mpr (hE t1)
  have hB' : dB u v t1.val +
      ∑ j : Fin D, b' j *
        (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0) = 0 := by
    rw [← second_diff_dA D b' s u v t1]
    exact sub_eq_zero.mpr (hE' t1)
  have htv : t1.val = k.val + 1 := rfl
  have hsumdiff :
      (∑ j : Fin D, b j *
        (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0)) -
      (∑ j : Fin D, b' j *
        (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0)) =
      ∑ j : Fin D, (b j - b' j) *
        (if h : j.val < k.val + 1 then dA u v (k.val - j.val) else 0) := by
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro j _
    by_cases hj : j.val < k.val + 1
    · have hsub : k.val + 1 - j.val - 1 = k.val - j.val := by omega
      simp [htv, hj, hsub]
      ring
    · have hnot : ¬ j.val < t1.val := by rw [htv]; omega
      simp [htv, hj, hnot]
  have hcomb : ∑ j : Fin D, (b j - b' j) *
      (if h : j.val < k.val + 1 then dA u v (k.val - j.val) else 0) = 0 := by
    have h1 : (dB u v t1.val +
          ∑ j : Fin D, b j *
            (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0)) -
        (dB u v t1.val +
          ∑ j : Fin D, b' j *
            (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0)) = 0 := by
      rw [hB, hB', sub_zero]
    have h2 : (dB u v t1.val +
          ∑ j : Fin D, b j *
            (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0)) -
        (dB u v t1.val +
          ∑ j : Fin D, b' j *
            (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0)) =
        (∑ j : Fin D, b j *
          (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0)) -
        (∑ j : Fin D, b' j *
          (if h : j.val < t1.val then dA u v (t1.val - j.val - 1) else 0)) := by ring
    rw [h2, hsumdiff] at h1
    exact h1
  have hcomb' : ∑ j : Fin D, c j *
      (if h : j.val < k.val + 1 then dA u v (k.val - j.val) else 0) = 0 := by
    simpa [c] using hcomb
  have hmin := min_coeff_second D c k hknz hkzero (dA u v)
  have hprod : c k * dA u v 0 = 0 := by
    rw [← hmin]
    exact hcomb'
  have hdA0 : dA u v 0 = 0 := by
    rcases mul_eq_zero.mp hprod with h | h
    · exact absurd h hknz
    · exact h
  have hdA0' : eF (u z).1 - eF (v z).1 = 0 := by
    rw [← dA_of_lt (D := D) u v (n := 0) (Nat.succ_pos D)]
    exact hdA0
  have hB0 : dB u v z.val +
      ∑ j : Fin D, b j *
        (if h : j.val < z.val then dA u v (z.val - j.val - 1) else 0) = 0 := by
    rw [← second_diff_dA D b s u v z]
    exact sub_eq_zero.mpr (hE z)
  have hsumz : (∑ j : Fin D, b j *
      (if h : j.val < z.val then dA u v (z.val - j.val - 1) else 0)) = 0 := by
    apply Finset.sum_eq_zero
    intro j _
    have hnot : ¬ j.val < z.val := by simp [z]
    simp [hnot]
  have hdB0 : dB u v z.val = 0 := by
    have h := hB0
    rw [hsumz] at h
    simpa using h
  have hdB0' : eF (u z).2 - eF (v z).2 = 0 := by
    rw [← dB_of_lt (D := D) u v (n := 0) (Nat.succ_pos D)]
    exact hdB0
  exact prod_eq_of_eF_sub_zero (u z) (v z) hdA0' hdB0'

lemma cross_zero (D : Nat) (a : Fin (D+1) → F) (b : Fin D → F)
    (s : State F D) (u v : Word (Source (Q F)) (D + 1))
    (hEa : ∀ t : Fin (D+1), outVal D (Sum.inl a) (stateEval D s (extWord u) t.val) (u t) =
      outVal D (Sum.inl a) (stateEval D s (extWord v) t.val) (v t))
    (hEb : ∀ t : Fin (D+1), outVal D (Sum.inr b) (stateEval D s (extWord u) t.val) (u t) =
      outVal D (Sum.inr b) (stateEval D s (extWord v) t.val) (v t)) :
    u ⟨0, Nat.succ_pos D⟩ = v ⟨0, Nat.succ_pos D⟩ := by
  let z : Fin (D+1) := ⟨0, Nat.succ_pos D⟩
  have hB0 : dB u v z.val +
      ∑ j : Fin D, b j *
        (if h : j.val < z.val then dA u v (z.val - j.val - 1) else 0) = 0 := by
    rw [← second_diff_dA D b s u v z]
    exact sub_eq_zero.mpr (hEb z)
  have hsumz : (∑ j : Fin D, b j *
      (if h : j.val < z.val then dA u v (z.val - j.val - 1) else 0)) = 0 := by
    apply Finset.sum_eq_zero
    intro j _
    have hnot : ¬ j.val < z.val := by simp [z]
    simp [hnot]
  have hdB0 : dB u v z.val = 0 := by
    have h := hB0
    rw [hsumz] at h
    simpa using h
  have hA0 : dA u v z.val + a ⟨0, Nat.succ_pos D⟩ * dB u v z.val +
      ∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
        (if h : j.val < z.val then dB u v (z.val - j.val - 1) else 0) = 0 := by
    rw [← first_diff_dB D a s u v z]
    exact sub_eq_zero.mpr (hEa z)
  have hsumAz : (∑ j : Fin D, a ⟨j.val + 1, by omega⟩ *
      (if h : j.val < z.val then dB u v (z.val - j.val - 1) else 0)) = 0 := by
    apply Finset.sum_eq_zero
    intro j _
    have hnot : ¬ j.val < z.val := by simp [z]
    simp [hnot]
  have hdA0 : dA u v z.val = 0 := by
    have h := hA0
    rw [hsumAz, hdB0, mul_zero, add_zero] at h
    simpa using h
  have hdA0' : eF (u z).1 - eF (v z).1 = 0 := by
    rw [← dA_of_lt (D := D) u v (n := 0) (Nat.succ_pos D)]
    exact hdA0
  have hdB0' : eF (u z).2 - eF (v z).2 = 0 := by
    rw [← dB_of_lt (D := D) u v (n := 0) (Nat.succ_pos D)]
    exact hdB0
  exact prod_eq_of_eF_sub_zero (u z) (v z) hdA0' hdB0'

theorem projective_decodes (D : Nat) :
    Decodes (projectiveEncoder (F := F) D) D := by
  intro s i j hij
  rw [pairDecodable_iff]
  intro u v hi hj
  have hUi : ∀ t : Fin (D+1),
      outVal D (streamEquiv D i) (stateEval D s (extWord u) t.val) (u t) =
      outVal D (streamEquiv D i) (stateEval D s (extWord v) t.val) (v t) := by
    intro t
    exact outVal_eq_of_outWord_eq D s i u v t (congrFun hi t)
  have hUj : ∀ t : Fin (D+1),
      outVal D (streamEquiv D j) (stateEval D s (extWord u) t.val) (u t) =
      outVal D (streamEquiv D j) (stateEval D s (extWord v) t.val) (v t) := by
    intro t
    exact outVal_eq_of_outWord_eq D s j u v t (congrFun hj t)
  have hne_stream : streamEquiv D i ≠ streamEquiv D j := by
    intro h
    exact hij ((streamEquiv D).injective h)
  cases hsi : streamEquiv D i with
  | inl a =>
      cases hsj : streamEquiv D j with
      | inl a' =>
          have hneq : a ≠ a' := by
            intro h; apply hne_stream; rw [hsi, hsj, h]
          rw [hsi] at hUi
          rw [hsj] at hUj
          exact first_first_zero D a a' hneq s u v hUi hUj
      | inr b =>
          rw [hsi] at hUi
          rw [hsj] at hUj
          exact cross_zero D a b s u v hUi hUj
  | inr b =>
      cases hsj : streamEquiv D j with
      | inl a =>
          rw [hsi] at hUi
          rw [hsj] at hUj
          exact cross_zero D a b s u v hUj hUi
      | inr b' =>
          have hneq : b ≠ b' := by
            intro h; apply hne_stream; rw [hsi, hsj, h]
          rw [hsi] at hUi
          rw [hsj] at hUj
          exact second_second_zero D b b' hneq s u v hUi hUj


lemma field_card_two_le : 2 ≤ Q F := by
  classical
  have hpair : ({0, 1} : Finset F).card = 2 := by
    rw [Finset.card_pair]
    exact zero_ne_one
  have hle := Finset.card_le_univ ({0, 1} : Finset F)
  simpa [hpair, Q] using hle

/-- Every distinct projective stream pair at every state admits an operational
endpoint decoder, hence the constructed encoder satisfies `Decodes`. -/
theorem projective_pairWordDecoders (D : Nat) :
    ∀ s : (projectiveEncoder (F := F) D).State,
      ∀ i j : Fin (Fintype.card (Stream F D)), i ≠ j →
        PairWordDecoder (projectiveEncoder (F := F) D) D s i j := by
  have h0 : 0 < Q F := by have := field_card_two_le (F := F); omega
  exact (decodes_iff_pairWordDecoders h0 (projectiveEncoder (F := F) D) D).mp
    (projective_decodes (F := F) D)

/-- End-to-end operational construction theorem: the projective encoder has
exactly q^(2D) states, exactly (q+1)q^D streams, and kernel-checked operational
pair decoding; hence it attains the memory lower bound from the collision
theorem.  The inverse power-series identity for the same stream pair is stated
in the separate `projective_inverse_decoder_bridge` theorem. -/
theorem projective_end_to_end_memory_theorem (D : Nat) :
    (∀ s : (projectiveEncoder (F := F) D).State,
      ∀ i j : Fin (Fintype.card (Stream F D)), i ≠ j →
        PairWordDecoder (projectiveEncoder (F := F) D) D s i j) ∧
    Decodes (projectiveEncoder (F := F) D) D ∧
    Fintype.card (State F D) = (Q F) ^ (2 * D) ∧
    Fintype.card (Stream F D) = (Q F + 1) * (Q F) ^ D ∧
    (Q F) ^ (2 * D) ≤ Fintype.card (State F D) := by
  have hd := projective_decodes (F := F) D
  have hpair := projective_pairWordDecoders (F := F) D
  have hm := stream_card (F := F) D
  have hq := field_card_two_le (F := F)
  have hbounds := operational_bounds_of_decoders
    (enc := projectiveEncoder (F := F) D) (D := D) hq hpair
  have hmem := hbounds.2 hm
  exact ⟨hpair, hd, state_card D, hm, hmem⟩




/-- Bridge between the Round-24 algebraic inverse identity and the Round-25
operational endpoint decoder: for any distinct stream indices the inverse
identity holds for the corresponding projective streams and the operational
encoder has a pair decoder at every state. -/
theorem projective_inverse_decoder_bridge (D : Nat)
    (i j : Fin (Fintype.card (Stream F D))) (hij : i ≠ j) :
    (∃ k : Nat, k ≤ D ∧ ∃ u : PowerSeries F,
      PowerSeries.constantCoeff u ≠ 0 ∧
      detPS D (streamEquiv D i) (streamEquiv D j) =
        (PowerSeries.X : PowerSeries F) ^ k * u ∧
      ∃ C : Matrix (Fin 2) (Fin 2) (PowerSeries F),
        C * transferMat D (streamEquiv D i) (streamEquiv D j) =
          ((PowerSeries.X : PowerSeries F) ^ k) •
            (1 : Matrix (Fin 2) (Fin 2) (PowerSeries F))) ∧
    (∀ s : (projectiveEncoder (F := F) D).State,
      ∀ i' j' : Fin (Fintype.card (Stream F D)), i' ≠ j' →
        PairWordDecoder (projectiveEncoder (F := F) D) D s i' j') := by
  have hne : streamEquiv D i ≠ streamEquiv D j := by
    intro h
    exact hij ((streamEquiv D).injective h)
  exact ⟨causal_inverse_identity_general D (streamEquiv D i) (streamEquiv D j) hne,
    projective_pairWordDecoders (F := F) D⟩



/-- General equality rigidity: for any operational encoder with correct pair
decoders at maximal stream count and exactly `q^(2D)` states, the map from all
length-D source histories to states is bijective.  This is the all-D state-map
rigidity statement; it does not claim uniqueness of output/transition labels. -/
theorem equality_history_state_bijection {q m D : Nat} (hq : 2 ≤ q)
    (enc : CausalEncoder q m) (hd : Decodes enc D)
    (hm : m = (q + 1) * q ^ D)
    (hcard : Fintype.card enc.State = q ^ (2 * D)) :
    Function.Bijective (fun h : Fin D → Fin q × Fin q =>
      applyList enc enc.init (List.ofFn h)) := by
  classical
  have hs := saturation_of_stream_equality hq hd hm
  let f : (Fin D → Fin q × Fin q) → enc.State := fun h =>
    applyList enc enc.init (List.ofFn h)
  have hinj : Function.Injective f := by
    intro h h' heq
    have hlist := hist_injection_aux (enc := enc) (D := D) hq hs D le_rfl
      enc.init (List.ofFn h) (List.ofFn h')
      List.length_ofFn List.length_ofFn heq
    exact List.ofFn_inj.mp hlist
  have hcarddom : Fintype.card (Fin D → Fin q × Fin q) = q ^ (2 * D) := by
    simp [Fintype.card_fun, Fintype.card_prod]
    have hq2 : q * q = q ^ 2 := by ring
    rw [hq2, pow_mul]
  exact (Fintype.bijective_iff_injective_and_card f).mpr
    ⟨hinj, by rw [hcarddom, hcard]⟩

end CausalProjectiveOperational
end Round25
end NecessaryOrganizationMathlib
