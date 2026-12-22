import Contextual

/-!
# Round-5 finite certificates

This file adds narrow, Mathlib-free Round-5 certificates on top of
`Contextual.lean`:

1. **Boundary-process monotonicity.**  A finite deterministic boundary process
   `BoundaryProcess k I` is a finite-state generator of allowed finite input
   traces.  For a Mealy `Machine n I` and declared state list `S`, states are
   equivalent when they produce identical outputs on every trace accepted by
   the process.  The number of residual classes on `S` is defined by explicit
   representative selection (`classReps`) and proved monotone under process
   language inclusion.  Every machine realizing the process behaviour from `S`
   has at least `classCount` states, and when minimal realizing costs exist,
   restricting the allowed trace language cannot increase that minimum.

2. **Amortized shared-program accounting.**  `SharedCost` records one-off
   program bits and per-copy state/interface bits.  Exact Nat identities give
   monotonicity in the copy count `n` and the exact crossover inequality at
   which paying for the shared program beats paying for every independent
   instance.

3. **Repeated-block SLP/DAG size identity.**  `DupSLP` is a tiny straight-line
   program with explicit *dup* sharing.  A `d`-step doubling program has
   `d + 1` rules and expands to the repeated block of length `2^d`.

The finite-state boundary-process semantics is a language semantics: no claim
is made that the residual class count is attained as a quotient machine for
arbitrary infinite-horizon processes (suffix-closure and transition-closure
hypotheses are handled in `Contextual.lean` for finite trace lists).  The
amortized part is an exact accounting identity, not an algorithmic separation.
The SLP part is a pure repeated-block list/graph size identity; it does not
model transducer interface cost or query runtime.
-/

namespace ContextualProofs

namespace Round5

/-! ## Boundary processes and semantic residual classes -/

/-- A finite deterministic boundary process: starting from `start`, a word is
an allowed boundary trace when it finishes in an `accept` state. -/
structure BoundaryProcess (k : Nat) (I : Type) where
  start : Fin k
  step : Fin k → I → Fin k
  accept : Fin k → Bool

namespace BoundaryProcess

def runFrom {k : Nat} {I : Type} (E : BoundaryProcess k I) : Fin k → List I → Fin k
  | s, [] => s
  | s, a :: w => E.runFrom (E.step s a) w

def run {k : Nat} {I : Type} (E : BoundaryProcess k I) (w : List I) : Fin k :=
  E.runFrom E.start w

def Accepts {k : Nat} {I : Type} (E : BoundaryProcess k I) (w : List I) : Prop :=
  E.accept (E.run w) = true

end BoundaryProcess

/-- Process `E₁` allows no more traces than `E₂`. -/
def ProcessRefines {k₁ k₂ : Nat} {I : Type}
    (E₁ : BoundaryProcess k₁ I) (E₂ : BoundaryProcess k₂ I) : Prop :=
  ∀ w : List I, E₁.Accepts w → E₂.Accepts w

/-- Semantic residual equivalence under a boundary process: two states have the
same output trace on every allowed boundary trace. -/
def ResidualEq {n k : Nat} {I : Type} (M : Machine n I) (E : BoundaryProcess k I)
    (x y : Fin n) : Prop :=
  ∀ w : List I, E.Accepts w → M.run x w = M.run y w

theorem residualEq_refl {n k : Nat} {I : Type} (M : Machine n I)
    (E : BoundaryProcess k I) (x : Fin n) :
    ResidualEq M E x x :=
  fun _ _ => rfl

theorem residualEq_symm {n k : Nat} {I : Type} (M : Machine n I)
    (E : BoundaryProcess k I) {x y : Fin n} (h : ResidualEq M E x y) :
    ResidualEq M E y x :=
  fun w hw => (h w hw).symm

theorem residualEq_trans {n k : Nat} {I : Type} (M : Machine n I)
    (E : BoundaryProcess k I) {x y z : Fin n}
    (hxy : ResidualEq M E x y) (hyz : ResidualEq M E y z) :
    ResidualEq M E x z :=
  fun w hw => (hxy w hw).trans (hyz w hw)

theorem residualEquivalence {n k : Nat} {I : Type} (M : Machine n I)
    (E : BoundaryProcess k I) : Equivalence (ResidualEq M E) :=
  { refl := residualEq_refl M E
    symm := fun h => residualEq_symm M E h
    trans := fun h₁ h₂ => residualEq_trans M E h₁ h₂ }

section ClassicalScope
open Classical
/-- Explicit finite representative selection for a relation on a list.  An
element is dropped when it is related to an already-selected representative of
the tail.  For an equivalence relation this yields one representative per
class intersecting the list. -/
noncomputable def classReps {α : Type} (R : α → α → Prop) : List α → List α
  | [] => []
  | x :: xs =>
      let reps := classReps R xs
      if ∃ r ∈ reps, R r x then reps else x :: reps

theorem classReps_cons {α : Type} (R : α → α → Prop) (x : α) (xs : List α) :
    classReps R (x :: xs) =
      (if ∃ r ∈ classReps R xs, R r x then classReps R xs else x :: classReps R xs) :=
  rfl
end ClassicalScope

noncomputable def classCount {α : Type} (R : α → α → Prop) (S : List α) : Nat :=
  (classReps R S).length

theorem classReps_subset {α : Type} (R : α → α → Prop) :
    ∀ (l : List α), classReps R l ⊆ l := by
  intro l
  induction l with
  | nil =>
      intro x hx
      exact absurd hx List.not_mem_nil
  | cons a as ih =>
      intro x hx
      rw [classReps_cons] at hx
      by_cases hcov : ∃ r ∈ classReps R as, R r a
      · rw [ite_eq_left hcov] at hx
        exact List.mem_cons_of_mem a (ih hx)
      · rw [ite_eq_right hcov] at hx
        rcases List.mem_cons.mp hx with rfl | hx
        · exact List.mem_cons_self
        · exact List.mem_cons_of_mem a (ih hx)

theorem classReps_covers {α : Type} {R : α → α → Prop} (hrefl : ∀ x, R x x) :
    ∀ (l : List α) (x : α), x ∈ l →
      ∃ r ∈ classReps R l, R r x := by
  intro l
  induction l with
  | nil =>
      intro x hx
      exact absurd hx List.not_mem_nil
  | cons a as ih =>
      intro x hx
      rw [classReps_cons]
      by_cases hcov : ∃ r ∈ classReps R as, R r a
      · rw [ite_eq_left hcov]
        rcases List.mem_cons.mp hx with rfl | hmem
        · exact hcov
        · exact ih x hmem
      · rw [ite_eq_right hcov]
        rcases List.mem_cons.mp hx with rfl | hmem
        · exact ⟨x, List.mem_cons_self, hrefl x⟩
        · rcases ih x hmem with ⟨r, hr, hR⟩
          exact ⟨r, List.mem_cons_of_mem a hr, hR⟩

theorem classReps_pairwise {α : Type} (R : α → α → Prop)
    (hsymm : ∀ {x y}, R x y → R y x) :
    ∀ l : List α, List.Pairwise (fun x y => ¬ R x y) (classReps R l) := by
  intro l
  induction l with
  | nil =>
      simp [classReps]
  | cons a as ih =>
      rw [classReps_cons]
      by_cases hcov : ∃ r ∈ classReps R as, R r a
      · rw [ite_eq_left hcov]
        exact ih
      · rw [ite_eq_right hcov]
        refine List.Pairwise.cons ?_ ih
        intro r hr hRar
        exact hcov ⟨r, hr, hsymm hRar⟩

theorem classReps_nodup {α : Type} {R : α → α → Prop}
    (hrefl : ∀ x, R x x) (hsymm : ∀ {x y}, R x y → R y x)
    (l : List α) : (classReps R l).Nodup := by
  have hpw := classReps_pairwise R hsymm l
  exact List.Pairwise.imp (fun {a b} h hEq => by
    subst hEq
    exact h (hrefl a)) hpw

theorem classReps_pairwise_get {α : Type} {R : α → α → Prop}
    (hEq : Equivalence R) (l : List α)
    {i j : Fin (classReps R l).length} (hij : i ≠ j) :
    ¬ R ((classReps R l).get i) ((classReps R l).get j) := by
  have hpw := List.pairwise_iff_getElem.mp (classReps_pairwise R (fun h => hEq.symm h) l)
  have hval : i.val ≠ j.val := fun h => hij (Fin.ext h)
  rcases Nat.lt_or_gt_of_ne hval with hlt | hgt
  · have hnot := hpw i.val j.val i.isLt j.isLt hlt
    intro hR
    rw [List.get_eq_getElem, List.get_eq_getElem] at hR
    exact hnot hR
  · have hnot := hpw j.val i.val j.isLt i.isLt hgt
    intro hR
    have hsymm := hEq.symm hR
    rw [List.get_eq_getElem, List.get_eq_getElem] at hsymm
    exact hnot hsymm

theorem classCount_le_length {α : Type} {R : α → α → Prop}
    (hrefl : ∀ x, R x x) (hsymm : ∀ {x y}, R x y → R y x) (S : List α) :
    classCount R S ≤ S.length := by
  have hnodup := classReps_nodup hrefl hsymm S
  have hsub := classReps_subset R S
  exact List.Nodup.length_le_of_subset hnodup hsub

theorem classCount_pos_of_mem {α : Type} {R : α → α → Prop}
    (hrefl : ∀ x, R x x) {S : List α} {x : α} (hx : x ∈ S) :
    0 < classCount R S := by
  rcases classReps_covers hrefl S x hx with ⟨r, hr, _⟩
  exact List.length_pos_of_mem hr

theorem classCount_le_one_of_all_related {α : Type} {R : α → α → Prop}
    (hEq : Equivalence R) (S : List α)
    (hrel : ∀ x ∈ S, ∀ y ∈ S, R x y) :
    classCount R S ≤ 1 := by
  by_cases hlen : classCount R S ≤ 1
  · exact hlen
  · exfalso
    have hgt : 1 < classCount R S := Nat.lt_of_not_ge hlen
    let reps := classReps R S
    have hrep : 1 < reps.length := hgt
    let i : Fin reps.length := ⟨0, by omega⟩
    let j : Fin reps.length := ⟨1, by omega⟩
    have hij : i ≠ j := by
      intro h
      have hv := congrArg Fin.val h
      simp [i, j] at hv
    have hmem_i : reps.get i ∈ S := classReps_subset R S (List.get_mem reps i)
    have hmem_j : reps.get j ∈ S := classReps_subset R S (List.get_mem reps j)
    exact classReps_pairwise_get hEq S hij (hrel _ hmem_i _ hmem_j)

theorem classCount_ge_two_of_not_related {α : Type} {R : α → α → Prop}
    (hEq : Equivalence R) {S : List α} {x y : α}
    (hx : x ∈ S) (hy : y ∈ S) (hxy : ¬ R x y) :
    2 ≤ classCount R S := by
  rcases classReps_covers hEq.refl S x hx with ⟨rx, hrx, hRrx⟩
  rcases classReps_covers hEq.refl S y hy with ⟨ry, hry, hRry⟩
  have hne : rx ≠ ry := by
    intro heq
    apply hxy
    have hRrx_y : R rx y := by
      rw [heq]
      exact hRry
    exact hEq.trans (hEq.symm hRrx) hRrx_y
  rcases List.mem_iff_get.mp hrx with ⟨i, hi⟩
  rcases List.mem_iff_get.mp hry with ⟨j, hj⟩
  have hneidx : i ≠ j := by
    intro hij
    apply hne
    rw [← hi, ← hj, hij]
  have hval : i.val ≠ j.val := fun h => hneidx (Fin.ext h)
  have hiLt := i.isLt
  have hjLt := j.isLt
  change 2 ≤ (classReps R S).length
  rcases Nat.lt_or_gt_of_ne hval with hlt | hgt
  · omega
  · omega

/-- Refinement monotonicity for explicit representative class counts.  If every
`R₂`-related pair is already `R₁`-related, `R₁` has no more classes than `R₂`. -/
theorem classCount_mono_of_imp {α : Type} {R₁ R₂ : α → α → Prop}
    (hEq₁ : Equivalence R₁) (hEq₂ : Equivalence R₂)
    (himp : ∀ x y, R₂ x y → R₁ x y) (S : List α) :
    classCount R₁ S ≤ classCount R₂ S := by
  let reps₁ := classReps R₁ S
  let reps₂ := classReps R₂ S
  have hex : ∀ i : Fin reps₁.length,
      ∃ j : Fin reps₂.length, R₂ (reps₂.get j) (reps₁.get i) := by
    intro i
    have hmemS : reps₁.get i ∈ S :=
      classReps_subset R₁ S (List.get_mem reps₁ i)
    rcases classReps_covers hEq₂.refl S (reps₁.get i) hmemS with ⟨r, hr, hR⟩
    rcases List.mem_iff_get.mp hr with ⟨j, hj⟩
    exact ⟨j, hj ▸ hR⟩
  let f : Fin reps₁.length → Fin reps₂.length := fun i => Classical.choose (hex i)
  have hf : ∀ i : Fin reps₁.length, R₂ (reps₂.get (f i)) (reps₁.get i) :=
    fun i => Classical.choose_spec (hex i)
  have hinj : Function.Injective f := by
    intro i j hij
    by_cases hne : i = j
    · exact hne
    · exfalso
      have hR₁ : R₁ (reps₁.get i) (reps₁.get j) := by
        apply himp
        apply hEq₂.trans
        · exact hEq₂.symm (hf i)
        · rw [hij]
          exact hf j
      exact classReps_pairwise_get hEq₁ S hne hR₁
  exact fin_injective_le f hinj

theorem residualEq_mono_of_processRefines {n k₁ k₂ : Nat} {I : Type}
    (M : Machine n I) {E₁ : BoundaryProcess k₁ I} {E₂ : BoundaryProcess k₂ I}
    (hsub : ProcessRefines E₁ E₂) {x y : Fin n}
    (h : ResidualEq M E₂ x y) : ResidualEq M E₁ x y :=
  fun w hw => h w (hsub w hw)

/-- Boundary-process monotonicity of the residual class count. -/
theorem classCount_mono_of_processRefines {n k₁ k₂ : Nat} {I : Type}
    (M : Machine n I) {E₁ : BoundaryProcess k₁ I} {E₂ : BoundaryProcess k₂ I}
    (hsub : ProcessRefines E₁ E₂) (S : List (Fin n)) :
    classCount (ResidualEq M E₁) S ≤ classCount (ResidualEq M E₂) S :=
  classCount_mono_of_imp (residualEquivalence M E₁) (residualEquivalence M E₂)
    (fun _ _ h => residualEq_mono_of_processRefines M hsub h) S

/-- Realizability of process behaviour from the declared state list `S`. -/
def Realizes {n k : Nat} {I : Type} (M : Machine n I) (E : BoundaryProcess k I)
    (S : List (Fin n)) (m : Nat) (M' : Machine m I) : Prop :=
  ∀ x ∈ S, ∃ y : Fin m, ∀ w : List I, E.Accepts w → M'.run y w = M.run x w

theorem realization_lower_bound {n k m : Nat} {I : Type}
    (M : Machine n I) (E : BoundaryProcess k I) (S : List (Fin n))
    (M' : Machine m I) (hreal : Realizes M E S m M') :
    classCount (ResidualEq M E) S ≤ m := by
  let R := ResidualEq M E
  let reps := classReps R S
  have hEq := residualEquivalence M E
  have hex : ∀ i : Fin reps.length, ∃ y : Fin m, ∀ w : List I,
      E.Accepts w → M'.run y w = M.run (reps.get i) w := by
    intro i
    have hmemS : reps.get i ∈ S :=
      classReps_subset R S (List.get_mem reps i)
    exact hreal (reps.get i) hmemS
  let f : Fin reps.length → Fin m := fun i => Classical.choose (hex i)
  have hf : ∀ i : Fin reps.length, ∀ w : List I,
      E.Accepts w → M'.run (f i) w = M.run (reps.get i) w :=
    fun i => Classical.choose_spec (hex i)
  have hinj : Function.Injective f := by
    intro i j hij
    by_cases hne : i = j
    · exact hne
    · exfalso
      have hR : R (reps.get i) (reps.get j) := by
        intro w hw
        have hi := hf i w hw
        have hj := hf j w hw
        rw [← hi, hij, hj]
      exact classReps_pairwise_get hEq S hne hR
  exact fin_injective_le f hinj

/-- Achievability of process behaviour with `m` states. -/
def Achievable {n k : Nat} {I : Type} (M : Machine n I) (E : BoundaryProcess k I)
    (S : List (Fin n)) (m : Nat) : Prop :=
  ∃ M' : Machine m I, Realizes M E S m M'

/-- Minimal state count realizing process behaviour from `S`. -/
def MinimalCost {n k : Nat} {I : Type} (M : Machine n I) (E : BoundaryProcess k I)
    (S : List (Fin n)) (m : Nat) : Prop :=
  Achievable M E S m ∧ ∀ m' : Nat, Achievable M E S m' → m ≤ m'

theorem realizes_mono_of_processRefines {n k₁ k₂ m : Nat} {I : Type}
    (M : Machine n I) {E₁ : BoundaryProcess k₁ I} {E₂ : BoundaryProcess k₂ I}
    (hsub : ProcessRefines E₁ E₂) {S : List (Fin n)} {M' : Machine m I}
    (h : Realizes M E₂ S m M') : Realizes M E₁ S m M' := by
  intro x hx
  rcases h x hx with ⟨y, hy⟩
  exact ⟨y, fun w hw => hy w (hsub w hw)⟩

/-- If minimal costs exist under both processes, restricting the allowed trace
language (`E₁` refines `E₂`) cannot increase the minimal realization cost. -/
theorem minimalCost_mono_of_processRefines {n k₁ k₂ : Nat} {I : Type}
    (M : Machine n I) {E₁ : BoundaryProcess k₁ I} {E₂ : BoundaryProcess k₂ I}
    (hsub : ProcessRefines E₁ E₂) {S : List (Fin n)} {m₁ m₂ : Nat}
    (h₁ : MinimalCost M E₁ S m₁) (h₂ : MinimalCost M E₂ S m₂) :
    m₁ ≤ m₂ := by
  apply h₁.2 m₂
  rcases h₂.1 with ⟨M', hM'⟩
  exact ⟨M', realizes_mono_of_processRefines M hsub hM'⟩

/-- `S` has no elements when the realization cost is zero. -/
theorem not_achievable_zero {n k : Nat} {I : Type} (M : Machine n I)
    (E : BoundaryProcess k I) (S : List (Fin n)) (hS : S ≠ []) :
    ¬ Achievable M E S 0 := by
  rintro ⟨M', hreal⟩
  cases S with
  | nil => exact hS rfl
  | cons x xs =>
      rcases hreal x List.mem_cons_self with ⟨y, _⟩
      exact Fin.elim0 y

/-! ## Concrete correlated-boundary witness: same per-time alphabets, different cost -/

/-- Every symbol of the word is `false`. -/
def AllFalse (w : List Bool) : Prop := ∀ b ∈ w, b = false

/-- Every symbol of the word is `true`. -/
def AllTrue (w : List Bool) : Prop := ∀ b ∈ w, b = true

def bp0 : Fin 4 := ⟨0, by decide⟩
def bp1 : Fin 4 := ⟨1, by decide⟩
def bp2 : Fin 4 := ⟨2, by decide⟩
def bp3 : Fin 4 := ⟨3, by decide⟩

/-- Boundary process accepting exactly the all-`false` and all-`true` streams
(including the empty stream).  Its per-time alphabet at every position is still
`{false, true}` because both constant streams are allowed at every length. -/
def corrConstantProcess : BoundaryProcess 4 Bool where
  start := bp0
  step s a :=
    if s = bp0 then (if a then bp2 else bp1)
    else if s = bp1 then (if a then bp3 else bp1)
    else if s = bp2 then (if a then bp2 else bp3)
    else bp3
  accept s := decide (s ≠ bp3)

theorem corr_step0_false : corrConstantProcess.step bp0 false = bp1 := by decide
theorem corr_step0_true : corrConstantProcess.step bp0 true = bp2 := by decide
theorem corr_step1_false : corrConstantProcess.step bp1 false = bp1 := by decide
theorem corr_step1_true : corrConstantProcess.step bp1 true = bp3 := by decide
theorem corr_step2_false : corrConstantProcess.step bp2 false = bp3 := by decide
theorem corr_step2_true : corrConstantProcess.step bp2 true = bp2 := by decide
theorem corr_step3 : ∀ a, corrConstantProcess.step bp3 a = bp3 := by
  intro a
  cases a <;> decide

theorem corr_runFrom_three : ∀ w, corrConstantProcess.runFrom bp3 w = bp3 := by
  intro w
  induction w with
  | nil => rfl
  | cons a ws ih =>
      change corrConstantProcess.runFrom (corrConstantProcess.step bp3 a) ws = bp3
      rw [corr_step3 a]
      exact ih

theorem corr_accept_one_iff : ∀ w,
    corrConstantProcess.accept (corrConstantProcess.runFrom bp1 w) = true ↔ AllFalse w := by
  intro w
  induction w with
  | nil =>
      constructor
      · intro _ b hb
        cases hb
      · intro _
        decide
  | cons a ws ih =>
      cases a with
      | false =>
          change corrConstantProcess.accept
            (corrConstantProcess.runFrom (corrConstantProcess.step bp1 false) ws) = true ↔
            AllFalse (false :: ws)
          rw [corr_step1_false]
          rw [ih]
          simp [AllFalse]
      | true =>
          change corrConstantProcess.accept
            (corrConstantProcess.runFrom (corrConstantProcess.step bp1 true) ws) = true ↔
            AllFalse (true :: ws)
          rw [corr_step1_true]
          rw [corr_runFrom_three]
          simp [AllFalse, corrConstantProcess, bp3]

theorem corr_accept_two_iff : ∀ w,
    corrConstantProcess.accept (corrConstantProcess.runFrom bp2 w) = true ↔ AllTrue w := by
  intro w
  induction w with
  | nil =>
      constructor
      · intro _ b hb
        cases hb
      · intro _
        decide
  | cons a ws ih =>
      cases a with
      | false =>
          change corrConstantProcess.accept
            (corrConstantProcess.runFrom (corrConstantProcess.step bp2 false) ws) = true ↔
            AllTrue (false :: ws)
          rw [corr_step2_false]
          rw [corr_runFrom_three]
          simp [AllTrue, corrConstantProcess, bp3]
      | true =>
          change corrConstantProcess.accept
            (corrConstantProcess.runFrom (corrConstantProcess.step bp2 true) ws) = true ↔
            AllTrue (true :: ws)
          rw [corr_step2_true]
          rw [ih]
          simp [AllTrue]

theorem corr_accepts_iff : ∀ w,
    corrConstantProcess.Accepts w ↔ AllFalse w ∨ AllTrue w := by
  intro w
  induction w with
  | nil =>
      constructor
      · intro _
        exact Or.inl (fun b hb => by cases hb)
      · intro _
        unfold BoundaryProcess.Accepts BoundaryProcess.run
        decide
  | cons a ws ih =>
      unfold BoundaryProcess.Accepts BoundaryProcess.run
      cases a with
      | false =>
          change corrConstantProcess.accept
            (corrConstantProcess.runFrom (corrConstantProcess.step bp0 false) ws) = true ↔
            (AllFalse (false :: ws) ∨ AllTrue (false :: ws))
          rw [corr_step0_false]
          rw [corr_accept_one_iff]
          simp [AllFalse, AllTrue]
      | true =>
          change corrConstantProcess.accept
            (corrConstantProcess.runFrom (corrConstantProcess.step bp0 true) ws) = true ↔
            (AllFalse (true :: ws) ∨ AllTrue (true :: ws))
          rw [corr_step0_true]
          rw [corr_accept_two_iff]
          simp [AllFalse, AllTrue]

/-- The alphabet-abstraction process: every finite trace is allowed. -/
def unrestrictedProcess (I : Type) : BoundaryProcess 1 I where
  start := ⟨0, by decide⟩
  step _ _ := ⟨0, by decide⟩
  accept _ := true

theorem unrestrictedProcess_accepts {I : Type} (w : List I) :
    (unrestrictedProcess I).Accepts w := by
  induction w with
  | nil => rfl
  | cons a ws ih => exact ih


/-- Concrete three-state Mealy machine witnessing that constant-stream
correlation lowers residual and realization cost.  States `w0` and `w1` agree
on all-`false` and all-`true` streams but differ on the mixed word
`[false, true]`; state `w2` is the helper reached from `w0` after `false`. -/
def w0 : Fin 3 := ⟨0, by decide⟩
def w1 : Fin 3 := ⟨1, by decide⟩
def w2 : Fin 3 := ⟨2, by decide⟩

def witnessMachine : Machine 3 Bool where
  step x a :=
    if x = w0 then (if a then w0 else w2)
    else if x = w1 then w1
    else w2
  out x a := decide (x = w2) && a

def witnessStates : List (Fin 3) := [w0, w1]
def witnessStatesAll : List (Fin 3) := [w0, w1, w2]

/-- Two-state replacement for the constant-stream process.  State 0 outputs
`false` forever; state 1 copies its input symbol and stays put. -/
def corrSmallMachine : Machine 2 Bool where
  step x _ := x
  out x a := decide (x = (⟨1, by decide⟩ : Fin 2)) && a

theorem witness_run_one : ∀ w,
    witnessMachine.run w1 w = w.map (fun _ => false) := by
  intro w
  induction w with
  | nil => rfl
  | cons a ws ih =>
      change witnessMachine.out w1 a :: witnessMachine.run (witnessMachine.step w1 a) ws
        = false :: ws.map (fun _ => false)
      have hout : witnessMachine.out w1 a = false := by cases a <;> decide
      have hstep : witnessMachine.step w1 a = w1 := by cases a <;> decide
      rw [hout, hstep, ih]

theorem witness_run_two_allFalse : ∀ w, AllFalse w →
    witnessMachine.run w2 w = w.map (fun _ => false) := by
  intro w hw
  induction w with
  | nil => rfl
  | cons a ws ih =>
      have ha : a = false := hw a List.mem_cons_self
      have htail : AllFalse ws := fun b hb => hw b (List.mem_cons_of_mem a hb)
      subst ha
      change witnessMachine.out w2 false ::
        witnessMachine.run (witnessMachine.step w2 false) ws
        = false :: ws.map (fun _ => false)
      have hout : witnessMachine.out w2 false = false := by decide
      have hstep : witnessMachine.step w2 false = w2 := by decide
      rw [hout, hstep, ih htail]

theorem witness_run_two_allTrue : ∀ w, AllTrue w → witnessMachine.run w2 w = w := by
  intro w hw
  induction w with
  | nil => rfl
  | cons a ws ih =>
      have ha : a = true := hw a List.mem_cons_self
      have htail : AllTrue ws := fun b hb => hw b (List.mem_cons_of_mem a hb)
      subst ha
      change witnessMachine.out w2 true ::
        witnessMachine.run (witnessMachine.step w2 true) ws = true :: ws
      have hout : witnessMachine.out w2 true = true := by decide
      have hstep : witnessMachine.step w2 true = w2 := by decide
      rw [hout, hstep, ih htail]

theorem map_false_eq_self : ∀ w : List Bool, AllFalse w → w.map (fun _ => false) = w := by
  intro w hw
  induction w with
  | nil => rfl
  | cons a ws ih =>
      have ha : a = false := hw a List.mem_cons_self
      have htail : AllFalse ws := fun b hb => hw b (List.mem_cons_of_mem a hb)
      subst ha
      change false :: ws.map (fun _ => false) = false :: ws
      rw [ih htail]

theorem witness_run_two_const : ∀ w, (AllFalse w ∨ AllTrue w) →
    witnessMachine.run w2 w = w := by
  intro w hw
  rcases hw with hf | ht
  · rw [witness_run_two_allFalse w hf, map_false_eq_self w hf]
  · exact witness_run_two_allTrue w ht

theorem witness_run_zero_const : ∀ w, (AllFalse w ∨ AllTrue w) →
    witnessMachine.run w0 w = w.map (fun _ => false) := by
  intro w hw
  induction w with
  | nil => rfl
  | cons a ws ih =>
      rcases hw with hf | ht
      · have ha : a = false := hf a List.mem_cons_self
        subst ha
        change witnessMachine.out w0 false ::
          witnessMachine.run (witnessMachine.step w0 false) ws
          = false :: ws.map (fun _ => false)
        have hout : witnessMachine.out w0 false = false := by decide
        have hstep : witnessMachine.step w0 false = w2 := by decide
        rw [hout, hstep]
        have hfalse : AllFalse ws := fun b hb => hf b (List.mem_cons_of_mem false hb)
        rw [witness_run_two_allFalse ws hfalse]
      · have ha : a = true := ht a List.mem_cons_self
        subst ha
        change witnessMachine.out w0 true ::
          witnessMachine.run (witnessMachine.step w0 true) ws
          = false :: ws.map (fun _ => false)
        have hout : witnessMachine.out w0 true = false := by decide
        have hstep : witnessMachine.step w0 true = w0 := by decide
        rw [hout, hstep]
        have htrue : AllTrue ws := fun b hb => ht b (List.mem_cons_of_mem true hb)
        rw [ih (Or.inr htrue)]

theorem witness_run_const_eq (w : List Bool) (h : AllFalse w ∨ AllTrue w) :
    witnessMachine.run w0 w = witnessMachine.run w1 w := by
  rw [witness_run_zero_const w h, witness_run_one w]

theorem witness_corr_equiv :
    ResidualEq witnessMachine corrConstantProcess w0 w1 := by
  intro w hw
  exact witness_run_const_eq w ((corr_accepts_iff w).mp hw)

theorem witness_run_mixed :
    witnessMachine.run w0 [false, true] = [false, true] := by decide

theorem witness_run_mixed_one :
    witnessMachine.run w1 [false, true] = [false, false] := by decide

theorem witness_run_true_zero :
    witnessMachine.run w0 [true] = [false] := by decide

theorem witness_run_true_one :
    witnessMachine.run w1 [true] = [false] := by decide

theorem witness_run_true_two :
    witnessMachine.run w2 [true] = [true] := by decide

theorem witness_not_residualEq_unrestricted :
    ¬ ResidualEq witnessMachine (unrestrictedProcess Bool) w0 w1 := by
  intro h
  have heq := h [false, true] (unrestrictedProcess_accepts [false, true])
  rw [witness_run_mixed, witness_run_mixed_one] at heq
  cases heq

theorem witness_not_residualEq_unrestricted_02 :
    ¬ ResidualEq witnessMachine (unrestrictedProcess Bool) w0 w2 := by
  intro h
  have heq := h [true] (unrestrictedProcess_accepts [true])
  rw [witness_run_true_zero, witness_run_true_two] at heq
  cases heq

theorem witness_not_residualEq_unrestricted_12 :
    ¬ ResidualEq witnessMachine (unrestrictedProcess Bool) w1 w2 := by
  intro h
  have heq := h [true] (unrestrictedProcess_accepts [true])
  rw [witness_run_true_one, witness_run_true_two] at heq
  cases heq

theorem witness_classCount_corr :
    classCount (ResidualEq witnessMachine corrConstantProcess) witnessStates = 1 := by
  have hEq := residualEquivalence witnessMachine corrConstantProcess
  have hmem0 : w0 ∈ witnessStates := by simp [witnessStates]
  have hpos : 0 < classCount (ResidualEq witnessMachine corrConstantProcess) witnessStates :=
    classCount_pos_of_mem hEq.refl hmem0
  have hle : classCount (ResidualEq witnessMachine corrConstantProcess) witnessStates ≤ 1 := by
    apply classCount_le_one_of_all_related hEq witnessStates
    intro x hx y hy
    simp [witnessStates] at hx hy
    rcases hx with rfl | rfl <;> rcases hy with rfl | rfl
    · exact residualEq_refl witnessMachine corrConstantProcess w0
    · exact witness_corr_equiv
    · exact residualEq_symm witnessMachine corrConstantProcess witness_corr_equiv
    · exact residualEq_refl witnessMachine corrConstantProcess w1
  exact Nat.le_antisymm hle (Nat.succ_le_of_lt hpos)

theorem witness_classCount_unrestricted :
    classCount (ResidualEq witnessMachine (unrestrictedProcess Bool)) witnessStates = 2 := by
  have hEq := residualEquivalence witnessMachine (unrestrictedProcess Bool)
  have hmem0 : w0 ∈ witnessStates := by simp [witnessStates]
  have hmem1 : w1 ∈ witnessStates := by simp [witnessStates]
  have hge : 2 ≤ classCount (ResidualEq witnessMachine (unrestrictedProcess Bool)) witnessStates :=
    classCount_ge_two_of_not_related hEq hmem0 hmem1 witness_not_residualEq_unrestricted
  have hle : classCount (ResidualEq witnessMachine (unrestrictedProcess Bool)) witnessStates ≤ 2 := by
    have h := classCount_le_length hEq.refl (fun h => hEq.symm h) witnessStates
    simpa [witnessStates] using h
  exact Nat.le_antisymm hle hge

theorem classCount_ge_three_of_not_related {α : Type} {R : α → α → Prop}
    (hEq : Equivalence R) {S : List α} {x0 x1 x2 : α}
    (h0 : x0 ∈ S) (h1 : x1 ∈ S) (h2 : x2 ∈ S)
    (h01 : ¬ R x0 x1) (h02 : ¬ R x0 x2) (h12 : ¬ R x1 x2) :
    3 ≤ classCount R S := by
  rcases classReps_covers hEq.refl S x0 h0 with ⟨r0, hr0, hR0⟩
  rcases classReps_covers hEq.refl S x1 h1 with ⟨r1, hr1, hR1⟩
  rcases classReps_covers hEq.refl S x2 h2 with ⟨r2, hr2, hR2⟩
  have hne01 : r0 ≠ r1 := by
    intro heq
    apply h01
    have hR0' : R r0 x1 := by
      rw [heq]
      exact hR1
    exact hEq.trans (hEq.symm hR0) hR0'
  have hne02 : r0 ≠ r2 := by
    intro heq
    apply h02
    have hR0' : R r0 x2 := by
      rw [heq]
      exact hR2
    exact hEq.trans (hEq.symm hR0) hR0'
  have hne12 : r1 ≠ r2 := by
    intro heq
    apply h12
    have hR1' : R r1 x2 := by
      rw [heq]
      exact hR2
    exact hEq.trans (hEq.symm hR1) hR1'
  have hnodup : [r0, r1, r2].Nodup := by
    simp [List.nodup_cons, hne01, hne02, hne12]
  have hsub : [r0, r1, r2] ⊆ classReps R S := by
    intro x hx
    simp at hx
    rcases hx with rfl | rfl | rfl
    · exact hr0
    · exact hr1
    · exact hr2
  have hlen := List.Nodup.length_le_of_subset hnodup hsub
  change 3 ≤ (classReps R S).length
  simpa using hlen

theorem witness_classCount_unrestricted_all :
    classCount (ResidualEq witnessMachine (unrestrictedProcess Bool)) witnessStatesAll = 3 := by
  have hEq := residualEquivalence witnessMachine (unrestrictedProcess Bool)
  have hmem0 : w0 ∈ witnessStatesAll := by simp [witnessStatesAll]
  have hmem1 : w1 ∈ witnessStatesAll := by simp [witnessStatesAll]
  have hmem2 : w2 ∈ witnessStatesAll := by simp [witnessStatesAll]
  have hge : 3 ≤ classCount (ResidualEq witnessMachine (unrestrictedProcess Bool)) witnessStatesAll :=
    classCount_ge_three_of_not_related hEq hmem0 hmem1 hmem2
      witness_not_residualEq_unrestricted
      witness_not_residualEq_unrestricted_02
      witness_not_residualEq_unrestricted_12
  have hle : classCount (ResidualEq witnessMachine (unrestrictedProcess Bool)) witnessStatesAll ≤ 3 := by
    have h := classCount_le_length hEq.refl (fun h => hEq.symm h) witnessStatesAll
    simpa [witnessStatesAll] using h
  exact Nat.le_antisymm hle hge

theorem corrSmall_run_zero : ∀ w,
    corrSmallMachine.run (⟨0, by decide⟩ : Fin 2) w = w.map (fun _ => false) := by
  intro w
  induction w with
  | nil => rfl
  | cons a ws ih =>
      change corrSmallMachine.out (⟨0, by decide⟩ : Fin 2) a ::
        corrSmallMachine.run (corrSmallMachine.step (⟨0, by decide⟩ : Fin 2) a) ws
        = false :: ws.map (fun _ => false)
      have hstep : corrSmallMachine.step (⟨0, by decide⟩ : Fin 2) a =
          (⟨0, by decide⟩ : Fin 2) := rfl
      have hout : corrSmallMachine.out (⟨0, by decide⟩ : Fin 2) a = false := by
        cases a <;> decide
      rw [hout, hstep, ih]

theorem corrSmall_run_one : ∀ w,
    corrSmallMachine.run (⟨1, by decide⟩ : Fin 2) w = w := by
  intro w
  induction w with
  | nil => rfl
  | cons a ws ih =>
      change corrSmallMachine.out (⟨1, by decide⟩ : Fin 2) a ::
        corrSmallMachine.run (corrSmallMachine.step (⟨1, by decide⟩ : Fin 2) a) ws
        = a :: ws
      have hstep : corrSmallMachine.step (⟨1, by decide⟩ : Fin 2) a =
          (⟨1, by decide⟩ : Fin 2) := rfl
      have hout : corrSmallMachine.out (⟨1, by decide⟩ : Fin 2) a = a := by
        cases a <;> decide
      rw [hout, hstep, ih]

theorem witness_realizes_all_corr_two :
    Realizes witnessMachine corrConstantProcess witnessStatesAll 2 corrSmallMachine := by
  intro x hx
  simp [witnessStatesAll] at hx
  rcases hx with rfl | rfl | rfl
  · refine ⟨⟨0, by decide⟩, ?_⟩
    intro w hw
    rw [corrSmall_run_zero w]
    exact (witness_run_zero_const w ((corr_accepts_iff w).mp hw)).symm
  · refine ⟨⟨0, by decide⟩, ?_⟩
    intro w hw
    rw [corrSmall_run_zero w]
    exact (witness_run_one w).symm
  · refine ⟨⟨1, by decide⟩, ?_⟩
    intro w hw
    rw [corrSmall_run_one w]
    exact (witness_run_two_const w ((corr_accepts_iff w).mp hw)).symm

theorem witness_realizes_all_unrestricted_three :
    Realizes witnessMachine (unrestrictedProcess Bool) witnessStatesAll 3 witnessMachine := by
  intro x hx
  exact ⟨x, fun _ _ => rfl⟩

theorem witness_minimalCost_all_corr_two :
    MinimalCost witnessMachine corrConstantProcess witnessStatesAll 2 := by
  constructor
  · exact ⟨corrSmallMachine, witness_realizes_all_corr_two⟩
  · intro m hAch
    rcases hAch with ⟨M', hreal⟩
    have hEq := residualEquivalence witnessMachine corrConstantProcess
    have hmem0 : w0 ∈ witnessStatesAll := by simp [witnessStatesAll]
    have hmem2 : w2 ∈ witnessStatesAll := by simp [witnessStatesAll]
    have h02 : ¬ ResidualEq witnessMachine corrConstantProcess w0 w2 := by
      intro h
      have hacc : corrConstantProcess.Accepts [true] := by
        rw [corr_accepts_iff]
        refine Or.inr ?_
        intro b hb
        simp at hb
        rcases hb with rfl
        rfl
      have heq := h [true] hacc
      rw [witness_run_true_zero, witness_run_true_two] at heq
      cases heq
    have hge := classCount_ge_two_of_not_related hEq hmem0 hmem2 h02
    have hlb := realization_lower_bound witnessMachine corrConstantProcess
      witnessStatesAll M' hreal
    omega

theorem witness_minimalCost_all_unrestricted_three :
    MinimalCost witnessMachine (unrestrictedProcess Bool) witnessStatesAll 3 := by
  constructor
  · exact ⟨witnessMachine, witness_realizes_all_unrestricted_three⟩
  · intro m hAch
    rcases hAch with ⟨M', hreal⟩
    have hlb := realization_lower_bound witnessMachine (unrestrictedProcess Bool)
      witnessStatesAll M' hreal
    rw [witness_classCount_unrestricted_all] at hlb
    exact hlb

/-- Symbol `a` appears at position `i` in some trace accepted by `E`. -/
def AlphabetAt {k : Nat} (E : BoundaryProcess k Bool) (i : Nat) (a : Bool) : Prop :=
  ∃ w : List Bool, E.Accepts w ∧ ∃ h : i < w.length, w.get ⟨i, h⟩ = a

theorem allFalse_replicate_false : ∀ n, AllFalse (List.replicate n false) := by
  intro n
  induction n with
  | zero => intro b hb; cases hb
  | succ n ih =>
      intro b hb
      simp at hb
      exact hb

theorem allTrue_replicate_true : ∀ n, AllTrue (List.replicate n true) := by
  intro n
  induction n with
  | zero => intro b hb; cases hb
  | succ n ih =>
      intro b hb
      simp at hb
      exact hb

theorem same_perTime_alphabet (i : Nat) (a : Bool) :
    AlphabetAt corrConstantProcess i a ↔ AlphabetAt (unrestrictedProcess Bool) i a := by
  constructor
  · rintro ⟨w, hw, hlen, hget⟩
    exact ⟨w, unrestrictedProcess_accepts w, hlen, hget⟩
  · intro _
    refine ⟨List.replicate (i + 1) a, ?_, ?_, ?_⟩
    · rw [corr_accepts_iff]
      cases a with
      | false => exact Or.inl (allFalse_replicate_false (i + 1))
      | true => exact Or.inr (allTrue_replicate_true (i + 1))
    · simp
    · simp

theorem corr_refines_unrestricted :
    ProcessRefines corrConstantProcess (unrestrictedProcess Bool) :=
  fun w _ => unrestrictedProcess_accepts w

/-- Same per-time boundary alphabets at every position, different residual
class counts on the two initial states `w0, w1`. -/
theorem sameAlphabet_different_classCount :
    (∀ (i : Nat) (a : Bool),
      AlphabetAt corrConstantProcess i a ↔ AlphabetAt (unrestrictedProcess Bool) i a) ∧
    classCount (ResidualEq witnessMachine corrConstantProcess) witnessStates = 1 ∧
    classCount (ResidualEq witnessMachine (unrestrictedProcess Bool)) witnessStates = 2 :=
  ⟨same_perTime_alphabet, witness_classCount_corr, witness_classCount_unrestricted⟩

/-- Same per-time boundary alphabets at every position, different exact
minimal realization costs on `witnessStatesAll`. -/
theorem sameAlphabet_different_minimalCost :
    (∀ (i : Nat) (a : Bool),
      AlphabetAt corrConstantProcess i a ↔ AlphabetAt (unrestrictedProcess Bool) i a) ∧
    MinimalCost witnessMachine corrConstantProcess witnessStatesAll 2 ∧
    MinimalCost witnessMachine (unrestrictedProcess Bool) witnessStatesAll 3 :=
  ⟨same_perTime_alphabet, witness_minimalCost_all_corr_two,
    witness_minimalCost_all_unrestricted_three⟩

/-! ## Amortized shared-program accounting -/

/-- Cost accounting in bits: `programBits` is paid once for the shared
program; `stateBits` and `interfaceBits` (shared encoder/decoder and interface
tables charged per copy) are paid per instance. -/
structure SharedCost where
  programBits : Nat
  stateBits : Nat
  interfaceBits : Nat

def SharedCost.perInstance (c : SharedCost) : Nat :=
  c.stateBits + c.interfaceBits

def SharedCost.total (c : SharedCost) (n : Nat) : Nat :=
  c.programBits + n * c.perInstance

theorem SharedCost.total_mono (c : SharedCost) {n₁ n₂ : Nat} (h : n₁ ≤ n₂) :
    c.total n₁ ≤ c.total n₂ := by
  unfold total perInstance
  have hmul : n₁ * (c.stateBits + c.interfaceBits)
      ≤ n₂ * (c.stateBits + c.interfaceBits) :=
    Nat.mul_le_mul_right _ h
  omega

/-- Exact crossover criterion: a shared program is no more expensive than an
independent per-instance cost `n * I` exactly when the one-off program cost is
at most `n` times the per-copy saving `I - S`. -/
theorem shared_le_independent_iff {P S I n : Nat} (hSI : S ≤ I) :
    P + n * S ≤ n * I ↔ P ≤ n * (I - S) := by
  have hmul : n * S ≤ n * I := Nat.mul_le_mul_left n hSI
  rw [Nat.mul_sub_left_distrib]
  exact (Nat.le_sub_iff_add_le hmul).symm

/-- Ceiling threshold `ceil(P / (I - S))` for the shared-program crossover. -/
def crossoverThreshold (P S I : Nat) : Nat :=
  (P + (I - S) - 1) / (I - S)

/-- Exact minimal copy threshold for the crossover when per-copy saving is
positive: the shared program is at most as expensive as `n` independent
instances exactly for `n ≥ crossoverThreshold P S I`. -/
theorem crossover_threshold_iff {P S I : Nat} (hSI : S ≤ I) (hd : S < I) :
    ∀ n : Nat, P + n * S ≤ n * I ↔ crossoverThreshold P S I ≤ n := by
  intro n
  have hdpos : 0 < I - S := Nat.sub_pos_of_lt hd
  rw [shared_le_independent_iff hSI]
  have hdiv := Nat.div_le_iff_le_mul (k := I - S) (x := P + (I - S) - 1) (y := n) hdpos
  have hsub : P + (I - S) - 1 ≤ n * (I - S) + (I - S) - 1 ↔
      P ≤ n * (I - S) := by omega
  rw [crossoverThreshold]
  exact (hdiv.trans hsub).symm

/-- Shared-cost wrapper: compare the `SharedCost` model against an independent
per-instance cost `I` when the per-copy shared cost is at most `I`. -/
theorem sharedCost_total_le_independent_iff (c : SharedCost) (I n : Nat)
    (hSI : c.perInstance ≤ I) :
    c.total n ≤ n * I ↔ c.programBits ≤ n * (I - c.perInstance) := by
  unfold SharedCost.total
  exact shared_le_independent_iff hSI

/-- Exact crossover threshold in `SharedCost` terms. -/
theorem sharedCost_pays_off_threshold (c : SharedCost) (I n : Nat)
    (hSI : c.perInstance ≤ I) (hd : c.perInstance < I) :
    c.total n ≤ n * I ↔ crossoverThreshold c.programBits c.perInstance I ≤ n := by
  unfold SharedCost.total
  exact crossover_threshold_iff hSI hd n

theorem crossoverThreshold_example : crossoverThreshold 100 2 10 = 13 := by decide

theorem crossover_example_below : ¬ (100 + 12 * 2 ≤ 12 * 10) := by decide

theorem crossover_example_at : 100 + 13 * 2 ≤ 13 * 10 := by decide

/-! ## Repeated-block SLP/DAG size bound -/

/-- Straight-line program fragment with explicit sharing: an atom or a `dup`
node that reuses the already-compiled subprogram twice. -/
inductive DupSLP (α : Type) where
  | atom : α → DupSLP α
  | dup : DupSLP α → DupSLP α

namespace DupSLP

def expand {α : Type} : DupSLP α → List α
  | atom a => [a]
  | dup p =>
      let xs := expand p
      xs ++ xs

/-- Number of `dup` steps (DAG depth / shared rule chain length - 1). -/
def depth {α : Type} : DupSLP α → Nat
  | atom _ => 0
  | dup p => 1 + depth p

/-- Number of grammar/SLP productions: one atom rule plus one `dup` rule per
sharing step. -/
def ruleCount {α : Type} (p : DupSLP α) : Nat := depth p + 1

/-- Doubling chain with `d` sharing steps around one atom. -/
def doubling {α : Type} (a : α) : Nat → DupSLP α
  | 0 => atom a
  | d + 1 => dup (doubling a d)

theorem dup_expand {α : Type} (p : DupSLP α) :
    (dup p).expand = p.expand ++ p.expand := rfl

theorem dup_depth {α : Type} (p : DupSLP α) :
    (dup p).depth = p.depth + 1 := by
  change 1 + p.depth = p.depth + 1
  omega

theorem expand_length {α : Type} (p : DupSLP α) :
    p.expand.length = 2 ^ p.depth := by
  induction p with
  | atom a => rfl
  | dup p ih =>
      change (p.expand ++ p.expand).length = 2 ^ (1 + p.depth)
      have hpow : 1 + p.depth = p.depth + 1 := by omega
      rw [List.length_append, ih, hpow, Nat.pow_succ, Nat.mul_two]

theorem doubling_depth {α : Type} (a : α) :
    ∀ d : Nat, (doubling a d).depth = d := by
  intro d
  induction d with
  | zero => rfl
  | succ d ih =>
      change 1 + (doubling a d).depth = d + 1
      rw [ih]
      omega

theorem doubling_size {α : Type} (a : α) (d : Nat) :
    (doubling a d).ruleCount = d + 1 := by
  unfold ruleCount
  rw [doubling_depth]

theorem doubling_length {α : Type} (a : α) (d : Nat) :
    (doubling a d).expand.length = 2 ^ d := by
  rw [expand_length, doubling_depth]

theorem doubling_expand_replicate {α : Type} (a : α) :
    ∀ d : Nat, (doubling a d).expand = List.replicate (2 ^ d) a := by
  intro d
  induction d with
  | zero => rfl
  | succ d ih =>
      change (doubling a d).expand ++ (doubling a d).expand
        = List.replicate (2 ^ (d + 1)) a
      rw [ih, List.replicate_append_replicate]
      congr 1
      rw [Nat.pow_succ, Nat.mul_two]

theorem doubling_compression_example :
    (doubling () 8).ruleCount = 9 ∧ (doubling () 8).expand.length = 256 := by
  constructor
  · rw [doubling_size]
  · rw [doubling_length]

end DupSLP

end Round5

end ContextualProofs
