/-!
  Necessary Fabric Stage 4 — bounded-counter observation-depth theorem.

  The bounded counter W_m has one local site with value 0..m, one action that
  increments until m, and an observer reading `at_bound := (value == m)`.
  For any finite observation-depth bound B, W_{B+1} and W_{B+2} have identical
  observation traces for all action words of length <= B; a word of length
  B+1 separates them.  Hence no uniform finite observation depth identifies
  arbitrary unbounded counter bounds without extra assumptions.
-/

namespace NecessaryFabric.Stage4

def cstep (m s : Nat) : Nat := if s < m then s + 1 else s

def crun (m : Nat) : Nat → List Unit → Nat
  | s, [] => s
  | s, _ :: w => crun m (cstep m s) w

theorem crun_add (m s : Nat) (w : List Unit) (hs : s ≤ m) :
    crun m s w = min (s + w.length) m := by
  induction w generalizing s with
  | nil =>
      simp [crun, Nat.min_eq_left hs]
  | cons x w ih =>
      unfold crun
      by_cases hlt : s < m
      · have hstep : cstep m s = s + 1 := by simp [cstep, hlt]
        rw [hstep]
        have hs1 : s + 1 ≤ m := by omega
        have h1 := ih (s + 1) hs1
        -- h1 : crun m (s+1) w = min ((s+1)+w.length) m
        rw [h1]
        have hlen : (s + 1) + w.length = s + (w.length + 1) := by omega
        rw [hlen]
        have hlen2 : s + (x :: w).length = s + (w.length + 1) := by simp
        rw [hlen2]
      · have heq : s = m := by omega
        subst heq
        have hstep : cstep s s = s := by simp [cstep]
        rw [hstep]
        have h1 := ih s (Nat.le_refl s)
        rw [h1]
        have hlen2 : s + (x :: w).length = s + (w.length + 1) := by simp
        rw [hlen2]
        have hle : s ≤ s + (w.length + 1) := by omega
        simp

theorem crun_zero_eq_min (m : Nat) (w : List Unit) :
    crun m 0 w = min w.length m := by
  have h := crun_add m 0 w (Nat.zero_le m)
  simpa [Nat.zero_add] using h

def atBound (m s : Nat) : Bool := s == m

theorem bounded_counter_no_uniform_finite_depth (B : Nat) :
    ∃ m : Nat, B < m ∧
      ∀ w : List Unit, w.length ≤ B →
        atBound m (crun m 0 w) = atBound (m + 1) (crun (m + 1) 0 w) := by
  refine ⟨B + 1, by omega, ?_⟩
  intro w hw
  rw [crun_zero_eq_min, crun_zero_eq_min]
  have h1 : min w.length (B + 1) = w.length := by omega
  have h2 : min w.length (B + 2) = w.length := by omega
  rw [h1, h2]
  unfold atBound
  have hn1 : w.length ≠ B + 1 := by omega
  have hn2 : w.length ≠ B + 1 + 1 := by omega
  rw [beq_false_of_ne hn1, beq_false_of_ne hn2]

theorem bounded_counter_separating_word (m : Nat) :
    atBound m (crun m 0 (List.replicate m ())) = true ∧
    atBound (m + 1) (crun (m + 1) 0 (List.replicate m ())) = false := by
  rw [crun_zero_eq_min, crun_zero_eq_min, List.length_replicate, Nat.min_self]
  unfold atBound
  constructor
  · simp
  · rw [Nat.min_eq_left (Nat.le_succ m)]
    exact beq_false_of_ne (Nat.ne_of_lt (Nat.lt_succ_self m))

end NecessaryFabric.Stage4
