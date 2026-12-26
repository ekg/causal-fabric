import Mathlib

/-! # Round-31 scratch: canonical view-set exact-support theorem.

Load-bearing Round-31 general claim formalized here:

* `exactSupport_viewSet`: in the canonical view-set local machine of a finite
  deterministic availability specification (Round-29 `viewSet`), every
  *reachable* canonical local state `X` has **exact support equal to itself**:
  the set of residuals attained at reachable configurations whose `i`-th
  component is `X` is exactly `X`.
* `exactSupport_self_iff`: the full characterisation, including dead states
  (`exactSupport C i X = X` iff `X` is a reachable view set or `X = ∅`).
* `exactSupport_injOn_range`: distinct reachable canonical view sets have
  distinct exact supports, i.e. the canonical view-set machine carries **no
  duplicate-support states** (the hypothesis of Round-30 Theorem 4).

The theorem needs no hypothesis beyond disabled-stuttering of the specification
(`Ctx.stutter`); it is unrestricted in the finite component count `ι`, the
residual set `R` and the action set `A`.

Supporting audit corollaries (`singleConfiguration_collapse`,
`singleConfiguration_mask_constant`) record what a realization with at most one
reachable local state per component forces, which qualifies the Round-30 §3.1
`m_i = 1` closed-form corollary.
-/

namespace NecessaryOrganizationMathlib
namespace Round31
namespace CanonicalViewSupport

universe u v w

open Classical

/-- Finite deterministic availability specification in Round-29/30 normal form:
participant predicate `part`, enabled mask `mask`, outputs `obs`, total
residual update `nxt` and initial residual `q0`, with disabled actions
stuttering. -/
structure Ctx (ι : Type u) (R : Type v) (A : Type w)
    [Fintype ι] [DecidableEq ι] [Fintype R] [DecidableEq R] [Fintype A]
    [DecidableEq A] where
  part : A → ι → Bool
  mask : A → R → Bool
  obs : ι → R → Bool
  nxt : A → R → R
  q0 : R
  stutter : ∀ a q, mask a q = false → nxt a q = q

variable {ι : Type u} {R : Type v} {A : Type w}
  [Fintype ι] [DecidableEq ι] [Fintype R] [DecidableEq R] [Fintype A]
  [DecidableEq A]

/-! ## Residual runs, successful words, committed sequences (Round-29 names) -/

/-- Residual after executing a word. -/
def Ctx.run (C : Ctx ι R A) (q : R) : List A → R
  | [] => q
  | a :: l => Ctx.run C (C.nxt a q) l

/-- A word is successful from `q` when every action is enabled at its prefix
residual. -/
def Successful (C : Ctx ι R A) (q : R) : List A → Prop
  | [] => True
  | a :: l => C.mask a q = true ∧ Successful C (C.nxt a q) l

/-- Successful commitment sequence of a word from `q`. -/
def committed (C : Ctx ι R A) (q : R) : List A → List A
  | [] => []
  | a :: l => if C.mask a q = true then a :: committed C (C.nxt a q) l
              else committed C q l

/-- Projection of a word onto the actions involving component `i`. -/
def proj (C : Ctx ι R A) (i : ι) (f : List A) : List A :=
  f.filter (fun a => C.part a i = true)

/-- Round-29 compatible residual set: residuals reachable by successful words
whose committed sequence has the same `i`-projection as `f`. -/
noncomputable def viewSet (C : Ctx ι R A) (i : ι) (f : List A) : Finset R :=
  Finset.univ.filter (fun q' : R => ∃ g : List A,
    Successful C C.q0 g ∧ C.run C.q0 g = q' ∧
    proj C i (committed C C.q0 g) = proj C i (committed C C.q0 f))

/-! ## Committed-sequence bookkeeping -/

@[simp] lemma Ctx.run_nil (C : Ctx ι R A) (q : R) : C.run q [] = q := rfl

@[simp] lemma Ctx.run_cons (C : Ctx ι R A) (q : R) (a : A) (l : List A) :
    C.run q (a :: l) = C.run (C.nxt a q) l := rfl

@[simp] lemma committed_nil (C : Ctx ι R A) (q : R) : committed C q [] = [] := rfl

private lemma committed_cons_of_mask (C : Ctx ι R A) {q : R} {a : A} {l : List A}
    (h : C.mask a q = true) :
    committed C q (a :: l) = a :: committed C (C.nxt a q) l := by
  simp [committed, h]

private lemma committed_cons_of_not_mask (C : Ctx ι R A) {q : R} {a : A} {l : List A}
    (h : C.mask a q = false) :
    committed C q (a :: l) = committed C q l := by
  simp [committed, h]

lemma successful_committed (C : Ctx ι R A) (q : R) :
    ∀ f : List A, Successful C q (committed C q f) := by
  intro f
  induction f generalizing q with
  | nil => trivial
  | cons a l ih =>
      by_cases h : C.mask a q = true
      · rw [committed_cons_of_mask C h]
        exact ⟨h, ih (C.nxt a q)⟩
      · have hf : C.mask a q = false := by
          cases hm : C.mask a q <;> simp_all
        rw [committed_cons_of_not_mask C hf]
        exact ih q

lemma successful_cons (C : Ctx ι R A) {q : R} {a : A} {l : List A}
    (h : C.mask a q = true) (hs : Successful C (C.nxt a q) l) :
    Successful C q (a :: l) := ⟨h, hs⟩

lemma committed_of_successful (C : Ctx ι R A) {q : R} {f : List A}
    (h : Successful C q f) : committed C q f = f := by
  induction f generalizing q with
  | nil => rfl
  | cons a l ih =>
      obtain ⟨hm, hs⟩ := h
      rw [committed_cons_of_mask C hm]
      rw [ih hs]

lemma committed_committed (C : Ctx ι R A) (q : R) (f : List A) :
    committed C q (committed C q f) = committed C q f :=
  committed_of_successful C (successful_committed C q f)

lemma run_committed (C : Ctx ι R A) (q : R) :
    ∀ f : List A, C.run q (committed C q f) = C.run q f := by
  intro f
  induction f generalizing q with
  | nil => rfl
  | cons a l ih =>
      by_cases h : C.mask a q = true
      · rw [committed_cons_of_mask C h]
        show C.run (C.nxt a q) (committed C (C.nxt a q) l) = C.run (C.nxt a q) l
        exact ih (C.nxt a q)
      · have hf : C.mask a q = false := by
          cases hm : C.mask a q <;> simp_all
        have hst : C.nxt a q = q := C.stutter a q hf
        rw [committed_cons_of_not_mask C hf]
        show C.run q (committed C q l) = C.run (C.nxt a q) l
        rw [hst]
        exact ih q

/-! ## View-set facts needed for exactness -/

/-- The plain residual reached by `f` always lies in its own view set
(discharges the `run_mem` field of Round-29's criterion). -/
lemma run_mem_viewSet (C : Ctx ι R A) (i : ι) (f : List A) :
    C.run C.q0 f ∈ viewSet C i f := by
  classical
  simp only [viewSet, Finset.mem_filter, Finset.mem_univ, true_and]
  refine ⟨committed C C.q0 f, successful_committed C C.q0 f, run_committed C C.q0 f, ?_⟩
  rw [committed_committed C C.q0 f]

lemma viewSet_nonempty (C : Ctx ι R A) (i : ι) (f : List A) :
    (viewSet C i f).Nonempty :=
  ⟨C.run C.q0 f, run_mem_viewSet C i f⟩

/-- The view set depends on the word only through the `i`-projection of its
committed sequence. -/
lemma viewSet_eq_of_proj_eq (C : Ctx ι R A) (i : ι) {f f' : List A}
    (h : proj C i (committed C C.q0 f') = proj C i (committed C C.q0 f)) :
    viewSet C i f' = viewSet C i f := by
  classical
  simp [viewSet, h]

/-! ## Exact support of a canonical view-set local state

Reachable local states of the canonical view-set machine for component `i` are
exactly the view sets `viewSet C i f` (Round-29 `netRun_view`). `exactSupport`
collects the residuals attained at reachable configurations whose `i`-th
component is the given canonical state. -/

noncomputable def exactSupport (C : Ctx ι R A) (i : ι) (X : Finset R) : Finset R :=
  Finset.univ.filter (fun q : R =>
    ∃ f : List A, viewSet C i f = X ∧ C.run C.q0 f = q)

lemma mem_exactSupport_iff (C : Ctx ι R A) (i : ι) (X : Finset R) (q : R) :
    q ∈ exactSupport C i X ↔
      ∃ f : List A, viewSet C i f = X ∧ C.run C.q0 f = q := by
  classical
  simp [exactSupport]

/-- **Main Round-31 theorem.** Every reachable canonical view-set local state
has exact support equal to itself. -/
theorem exactSupport_viewSet (C : Ctx ι R A) (i : ι) (f : List A) :
    exactSupport C i (viewSet C i f) = viewSet C i f := by
  classical
  ext q
  rw [mem_exactSupport_iff]
  constructor
  · rintro ⟨f', hf', hq⟩
    have hmem : C.run C.q0 f' ∈ viewSet C i f' := run_mem_viewSet C i f'
    rw [hf', hq] at hmem
    exact hmem
  · intro hq
    simp only [viewSet, Finset.mem_filter, Finset.mem_univ, true_and] at hq
    obtain ⟨f', -, hrun, hproj⟩ := hq
    exact ⟨f', viewSet_eq_of_proj_eq C i hproj, hrun⟩

/-- Canonical local states that are not reachable view sets are dead: they
occur in no reachable configuration, hence have empty exact support. -/
theorem exactSupport_eq_empty_of_not_reachable (C : Ctx ι R A) (i : ι)
    {X : Finset R} (hX : ¬ ∃ f : List A, viewSet C i f = X) :
    exactSupport C i X = ∅ := by
  classical
  ext q
  simp only [Finset.notMem_empty, iff_false]
  intro hq
  rw [mem_exactSupport_iff] at hq
  obtain ⟨f, hf, -⟩ := hq
  exact hX ⟨f, hf⟩

/-- Full characterisation: `exactSupport C i X = X` holds exactly for reachable
view sets and for the empty state. -/
theorem exactSupport_self_iff (C : Ctx ι R A) (i : ι) (X : Finset R) :
    exactSupport C i X = X ↔ (∃ f : List A, viewSet C i f = X) ∨ X = ∅ := by
  classical
  constructor
  · intro h
    by_cases hX : ∃ f : List A, viewSet C i f = X
    · exact Or.inl hX
    · exact Or.inr (by rw [← h]; exact exactSupport_eq_empty_of_not_reachable C i hX)
  · rintro (⟨f, rfl⟩ | hX)
    · exact exactSupport_viewSet C i f
    · rw [hX]
      exact exactSupport_eq_empty_of_not_reachable C i (by
        rintro ⟨f, hf⟩
        exact (viewSet_nonempty C i f).ne_empty hf)

/-- **Duplicate-support elimination corollary.** Two reachable canonical
view-set states with the same exact support are equal: the canonical view-set
machine has no duplicate-support local states. -/
theorem exactSupport_injOn_range (C : Ctx ι R A) (i : ι) {X Y : Finset R}
    (hX : ∃ f : List A, viewSet C i f = X) (hY : ∃ f : List A, viewSet C i f = Y)
    (h : exactSupport C i X = exactSupport C i Y) : X = Y := by
  obtain ⟨fX, rfl⟩ := hX
  obtain ⟨fY, rfl⟩ := hY
  rw [exactSupport_viewSet, exactSupport_viewSet] at h
  exact h

/-! ## Nonvacuous instance (Round-29 collective-refusal context `C3`)

Two components `Bool` (`false` = A, `true` = B), shared action `false`
involving both, private-to-B action `true`; residuals `q0`, `q1`, `q2`.
Component B participates in every action, so its view sets are singletons,
while component A has the two-element view set `{q1, q2}`. -/

inductive St | q0 | q1 | q2 deriving DecidableEq, Fintype

def C3 : Ctx Bool St Bool where
  part := fun a i => if a = false then true else i = true
  mask := fun a q =>
    if q = St.q0 then a = false else if q = St.q1 then a = true else a = false
  obs := fun _ _ => false
  nxt := fun a q =>
    if q = St.q0 ∧ a = false then St.q1
    else if q = St.q1 ∧ a = true then St.q2
    else q
  q0 := St.q0
  stutter := by intro a q h; cases a <;> cases q <;> simp_all

@[simp] lemma C3_nxt_false_q0 : C3.nxt false C3.q0 = St.q1 := by decide
@[simp] lemma C3_nxt_true_q1 : C3.nxt true St.q1 = St.q2 := by decide
@[simp] lemma C3_nxt_false_q2 : C3.nxt false St.q2 = St.q2 := by decide
@[simp] lemma C3_not_mask_false_q1 : C3.mask false St.q1 = false := by decide
@[simp] lemma C3_not_mask_true_q0 : C3.mask true C3.q0 = false := by decide
@[simp] lemma C3_not_mask_true_q2 : C3.mask true St.q2 = false := by decide
@[simp] lemma C3_mask_false_q0 : C3.mask false C3.q0 = true := by decide
@[simp] lemma C3_mask_true_q1 : C3.mask true St.q1 = true := by decide
@[simp] lemma C3_mask_false_q2 : C3.mask false St.q2 = true := by decide

lemma C3_succ_false : Successful C3 C3.q0 [false] :=
  successful_cons C3 C3_mask_false_q0 trivial

lemma C3_succ_false_true : Successful C3 C3.q0 [false, true] := by
  refine successful_cons C3 C3_mask_false_q0 ?_
  rw [C3_nxt_false_q0]
  exact successful_cons C3 C3_mask_true_q1 trivial

lemma C3_succ_false_true_false : Successful C3 C3.q0 [false, true, false] := by
  refine successful_cons C3 C3_mask_false_q0 ?_
  rw [C3_nxt_false_q0]
  refine successful_cons C3 C3_mask_true_q1 ?_
  rw [C3_nxt_true_q1]
  exact successful_cons C3 C3_mask_false_q2 trivial

/-- Committed successful words of `C3` are `[]`, `[false]`, or
`false :: true :: replicate n false`. -/
lemma committed_C3_form :
    ∀ f : List Bool,
      (∃ n : ℕ, committed C3 St.q2 f = List.replicate n false) ∧
      (committed C3 St.q1 f = [] ∨
        ∃ n : ℕ, committed C3 St.q1 f = true :: List.replicate n false) ∧
      (committed C3 C3.q0 f = [] ∨ committed C3 C3.q0 f = [false] ∨
        ∃ n : ℕ, committed C3 C3.q0 f = false :: true :: List.replicate n false) := by
  intro f
  induction f with
  | nil => exact ⟨⟨0, rfl⟩, Or.inl rfl, Or.inl rfl⟩
  | cons a l ih =>
      obtain ⟨h2, h1, h0⟩ := ih
      cases a
      · -- action `false` (shared: enabled at q0 and q2, disabled at q1)
        have hq2 : committed C3 St.q2 (false :: l) = false :: committed C3 St.q2 l := by
          rw [committed_cons_of_mask C3 (by decide)]; simp
        have hq1 : committed C3 St.q1 (false :: l) = committed C3 St.q1 l :=
          committed_cons_of_not_mask C3 (by decide)
        have hq0 : committed C3 C3.q0 (false :: l) = false :: committed C3 St.q1 l := by
          rw [committed_cons_of_mask C3 (by decide)]; simp
        refine ⟨?_, ?_, ?_⟩
        · obtain ⟨n, hn⟩ := h2
          exact ⟨n + 1, by rw [hq2, hn, List.replicate_succ]⟩
        · rcases h1 with h1 | ⟨n, hn⟩
          · exact Or.inl (by rw [hq1, h1])
          · exact Or.inr ⟨n, by rw [hq1, hn]⟩
        · rcases h1 with h1 | ⟨n, hn⟩
          · exact Or.inr (Or.inl (by rw [hq0, h1]))
          · exact Or.inr (Or.inr ⟨n, by rw [hq0, hn]⟩)
      · -- action `true` (private to B: enabled only at q1)
        have hq2 : committed C3 St.q2 (true :: l) = committed C3 St.q2 l :=
          committed_cons_of_not_mask C3 (by decide)
        have hq1 : committed C3 St.q1 (true :: l) = true :: committed C3 St.q2 l := by
          rw [committed_cons_of_mask C3 (by decide)]; simp
        have hq0 : committed C3 C3.q0 (true :: l) = committed C3 C3.q0 l :=
          committed_cons_of_not_mask C3 (by decide)
        refine ⟨?_, ?_, ?_⟩
        · obtain ⟨n, hn⟩ := h2
          exact ⟨n, by rw [hq2, hn]⟩
        · obtain ⟨n, hn⟩ := h2
          exact Or.inr ⟨n, by rw [hq1, hn]⟩
        · rcases h0 with h0 | h0 | ⟨n, hn⟩
          · exact Or.inl (by rw [hq0, h0])
          · exact Or.inr (Or.inl (by rw [hq0, h0]))
          · exact Or.inr (Or.inr ⟨n, by rw [hq0, hn]⟩)

lemma proj_C3_true (f : List Bool) : proj C3 true f = f := by
  simp [proj, C3]

lemma proj_C3_false_cons_false (l : List Bool) :
    proj C3 false (false :: l) = false :: proj C3 false l := by
  simp [proj, C3]

lemma proj_C3_false_cons_true (l : List Bool) :
    proj C3 false (true :: l) = proj C3 false l := by
  simp [proj, C3]

lemma proj_C3_false_replicate (n : ℕ) :
    proj C3 false (List.replicate n false) = List.replicate n false := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.replicate_succ, proj_C3_false_cons_false, ih]

lemma proj_C3_false_form (n : ℕ) :
    proj C3 false (false :: true :: List.replicate n false) =
      false :: List.replicate n false := by
  rw [proj_C3_false_cons_false, proj_C3_false_cons_true, proj_C3_false_replicate]

lemma run_C3_replicate_false (n : ℕ) :
    C3.run St.q2 (List.replicate n false) = St.q2 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.replicate_succ, Ctx.run_cons]; simpa using ih

/-- Every word of `C3` is of one of three types, with its reached residual and
its component-A projection. -/
lemma run_C3_word_class (g : List Bool) :
    (committed C3 C3.q0 g = [] ∧ C3.run C3.q0 g = St.q0 ∧
        proj C3 false (committed C3 C3.q0 g) = []) ∨
    (committed C3 C3.q0 g = [false] ∧ C3.run C3.q0 g = St.q1 ∧
        proj C3 false (committed C3 C3.q0 g) = [false]) ∨
    (∃ n : ℕ, committed C3 C3.q0 g = false :: true :: List.replicate n false ∧
        C3.run C3.q0 g = St.q2 ∧
        proj C3 false (committed C3 C3.q0 g) = false :: List.replicate n false) := by
  have hrun : C3.run C3.q0 g = C3.run C3.q0 (committed C3 C3.q0 g) :=
    (run_committed C3 C3.q0 g).symm
  rcases (committed_C3_form g).2.2 with h | h | ⟨n, hn⟩
  · refine Or.inl ⟨h, ?_, by rw [h]; decide⟩
    rw [hrun, h]
    simp [C3]
  · refine Or.inr (Or.inl ⟨h, ?_, by rw [h]; decide⟩)
    rw [hrun, h]
    decide
  · refine Or.inr (Or.inr ⟨n, hn, ?_, ?_⟩)
    · rw [hrun, hn]
      show C3.run (C3.nxt false C3.q0) (true :: List.replicate n false) = St.q2
      simp only [C3_nxt_false_q0]
      show C3.run (C3.nxt true St.q1) (List.replicate n false) = St.q2
      simp only [C3_nxt_true_q1]
      exact run_C3_replicate_false n
    · rw [hn]
      exact proj_C3_false_form n

/-- Component B participates in every action, so its view set is the singleton
of the reached residual. -/
lemma viewSet_C3_true (f : List Bool) :
    viewSet C3 true f = {C3.run C3.q0 f} := by
  classical
  ext q
  simp only [viewSet, Finset.mem_filter, Finset.mem_univ, true_and,
    Finset.mem_singleton]
  constructor
  · rintro ⟨g, -, hrun, hproj⟩
    rw [proj_C3_true, proj_C3_true] at hproj
    rw [← hrun, ← run_committed C3 C3.q0 g, hproj, run_committed C3 C3.q0 f]
  · intro hq
    refine ⟨committed C3 C3.q0 f, successful_committed C3 C3.q0 f, ?_, ?_⟩
    · rw [hq, run_committed C3 C3.q0 f]
    · simp [committed_committed, proj_C3_true]

/-- Component A's view sets at three representative words. -/
lemma viewSet_C3_A_nil : viewSet C3 false [] = {St.q0} := by
  classical
  have hf : proj C3 false (committed C3 C3.q0 ([] : List Bool)) = [] := by decide
  ext q
  simp only [viewSet, Finset.mem_filter, Finset.mem_univ, true_and,
    Finset.mem_singleton, hf]
  constructor
  · rintro ⟨g, -, hrun, hproj⟩
    rcases run_C3_word_class g with ⟨-, hr, hp⟩ | ⟨-, hr, hp⟩ | ⟨n, -, hr, hp⟩
    · rw [← hrun, hr]
    · rw [hp] at hproj; simp at hproj
    · rw [hp] at hproj; simp at hproj
  · rintro rfl
    exact ⟨[], trivial, rfl, by decide⟩

lemma viewSet_C3_A_shared : viewSet C3 false [false] = {St.q1, St.q2} := by
  classical
  have hf : proj C3 false (committed C3 C3.q0 ([false] : List Bool)) = [false] := by decide
  ext q
  simp only [viewSet, Finset.mem_filter, Finset.mem_univ, true_and,
    Finset.mem_insert, Finset.mem_singleton, hf]
  constructor
  · rintro ⟨g, -, hrun, hproj⟩
    rcases run_C3_word_class g with ⟨-, hr, hp⟩ | ⟨-, hr, hp⟩ | ⟨n, -, hr, hp⟩
    · rw [hp] at hproj; simp at hproj
    · left; rw [← hrun, hr]
    · right; rw [← hrun, hr]
  · rintro (rfl | rfl)
    · exact ⟨[false], C3_succ_false, by decide, by decide⟩
    · exact ⟨[false, true], C3_succ_false_true, by decide, by decide⟩

lemma viewSet_C3_A_end : viewSet C3 false [false, true, false] = {St.q2} := by
  classical
  have hf : proj C3 false (committed C3 C3.q0 ([false, true, false] : List Bool)) =
      [false, false] := by decide
  ext q
  simp only [viewSet, Finset.mem_filter, Finset.mem_univ, true_and,
    Finset.mem_singleton, hf]
  constructor
  · rintro ⟨g, -, hrun, hproj⟩
    rcases run_C3_word_class g with ⟨-, hr, hp⟩ | ⟨-, hr, hp⟩ | ⟨n, -, hr, hp⟩
    · rw [hp] at hproj; simp at hproj
    · rw [hp] at hproj; simp at hproj
    · rw [← hrun, hr]
  · rintro rfl
    exact ⟨[false, true, false], C3_succ_false_true_false, by decide, by decide⟩

/-- Component B's view sets at the same words (all singletons). -/
lemma viewSet_C3_B_nil : viewSet C3 true [] = {St.q0} := by
  rw [viewSet_C3_true]; decide

lemma viewSet_C3_B_shared : viewSet C3 true [false] = {St.q1} := by
  rw [viewSet_C3_true]; decide

lemma viewSet_C3_B_end : viewSet C3 true [false, true, false] = {St.q2} := by
  rw [viewSet_C3_true]; decide

/-- **Nonvacuity witness.** On `C3` the exact-support theorem yields genuine
multi-element supports and distinct supports for distinct view sets: component
A's reachable view sets `{q0}`, `{q1, q2}`, `{q2}` are three distinct exact
supports, one of them of cardinality two. -/
theorem C3_exactSupport_nontrivial :
    exactSupport C3 false {St.q0} = {St.q0} ∧
    exactSupport C3 false {St.q1, St.q2} = {St.q1, St.q2} ∧
    exactSupport C3 false {St.q2} = {St.q2} ∧
    exactSupport C3 true {St.q1} = {St.q1} ∧
    exactSupport C3 false {St.q0} ≠ exactSupport C3 false {St.q1, St.q2} ∧
    exactSupport C3 false {St.q1, St.q2} ≠ exactSupport C3 false {St.q2} ∧
    ({St.q1, St.q2} : Finset St).card = 2 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [← viewSet_C3_A_nil]; exact exactSupport_viewSet C3 false []
  · rw [← viewSet_C3_A_shared]; exact exactSupport_viewSet C3 false [false]
  · rw [← viewSet_C3_A_end]; exact exactSupport_viewSet C3 false [false, true, false]
  · rw [← viewSet_C3_B_shared]; exact exactSupport_viewSet C3 true [false]
  · intro h
    rw [← viewSet_C3_A_nil, ← viewSet_C3_A_shared] at h
    have hEq := exactSupport_injOn_range C3 false ⟨[], rfl⟩ ⟨[false], rfl⟩ h
    rw [viewSet_C3_A_nil, viewSet_C3_A_shared] at hEq
    exact absurd hEq (by decide)
  · intro h
    rw [← viewSet_C3_A_shared, ← viewSet_C3_A_end] at h
    have hEq := exactSupport_injOn_range C3 false ⟨[false], rfl⟩
      ⟨[false, true, false], rfl⟩ h
    rw [viewSet_C3_A_shared, viewSet_C3_A_end] at hEq
    exact absurd hEq (by decide)
  · decide

/-! ## Audit corollaries: single reachable local state per component

These record what the Round-30 exact-support cover forces when every component
has at most one reachable local state; they are the honest general-`k` content
of the Round-30 §3.1 `m_i = 1` closed-form corollary, and they are stated for an
abstract reachable configuration set and residual map, so they instantiate
Round-30's `Network` with `reach := {c | N.Reach c}` and `ρ` the refinement. -/

omit [Fintype ι] [DecidableEq ι] [Fintype R] [DecidableEq R] in
/-- With at most one reachable joint configuration, the exact-support cover
`R ⊆ ρ(reach)` forces a singleton residual set. -/
theorem singleConfiguration_collapse
    {S : ι → Type} (reach : Set (∀ i : ι, S i)) (ρ : (∀ i : ι, S i) → R)
    (hcover : ∀ q : R, ∃ c, c ∈ reach ∧ ρ c = q)
    (hsingle : ∀ c c' : ∀ i : ι, S i, c ∈ reach → c' ∈ reach → c = c')
    (q q' : R) : q = q' := by
  obtain ⟨c, hc, rfl⟩ := hcover q
  obtain ⟨c', hc', rfl⟩ := hcover q'
  rw [hsingle c c' hc hc']

omit [Fintype ι] [DecidableEq ι] [Fintype R] [DecidableEq R] in
/-- Contrapositive form: two distinct covered residuals require two distinct
reachable joint configurations, hence at least one component carries at least
two reachable local states. In particular, no availability specification with
two distinct covered residuals admits a realization in which every component
has a single reachable local state (the Round-30 §3.1 `m_i = 1` profile). -/
theorem two_residuals_force_two_configurations
    {S : ι → Type} (reach : Set (∀ i : ι, S i)) (ρ : (∀ i : ι, S i) → R)
    {q q' : R} (hne : q ≠ q')
    (hq : ∃ c, c ∈ reach ∧ ρ c = q) (hq' : ∃ c', c' ∈ reach ∧ ρ c' = q') :
    ∃ c c', c ∈ reach ∧ c' ∈ reach ∧ c ≠ c' := by
  obtain ⟨c, hc, rfl⟩ := hq
  obtain ⟨c', hc', rfl⟩ := hq'
  refine ⟨c, c', hc, hc', ?_⟩
  rintro rfl
  exact hne rfl

/-- **Round-31 dead-state/Pareto dominance theorem.** For any finite down-set
comparison in a partial order, if every element of `F28` is dominated by some
element of `F30 ⊆ F28`, then the componentwise-minimal (Pareto) elements of
`F28` and `F30` coincide.  This is the load-bearing order-theoretic content of
the Round-28/Round-30 dead-state convention reconciliation. -/
theorem pareto_frontier_eq_of_dominated_subset
    {α : Type*} [PartialOrder α] (F30 F28 : Finset α)
    (hsub : F30 ⊆ F28)
    (hdom : ∀ p ∈ F28, ∃ q ∈ F30, q ≤ p) (p : α) :
    (p ∈ F28 ∧ ∀ q ∈ F28, q ≤ p → q = p) ↔
      (p ∈ F30 ∧ ∀ q ∈ F30, q ≤ p → q = p) := by
  constructor
  · rintro ⟨hp28, hmin28⟩
    obtain ⟨q, hq30, hqp⟩ := hdom p hp28
    have hq_eq_p : q = p := hmin28 q (hsub hq30) hqp
    refine ⟨hq_eq_p ▸ hq30, ?_⟩
    intro r hr30 hrle
    exact hmin28 r (hsub hr30) hrle
  · rintro ⟨hp30, hmin30⟩
    refine ⟨hsub hp30, ?_⟩
    intro r hr28 hrle
    obtain ⟨q, hq30, hqr⟩ := hdom r hr28
    have hq_eq_p : q = p := hmin30 q hq30 (le_trans hqr hrle)
    have hpr : p ≤ r := by simpa [hq_eq_p] using hqr
    exact le_antisymm hrle hpr

/-- **Candidate-support cardinal bound (Theorem 3).** The ambient local
support space is all subsets of the finite residual set `R`; its cardinal is
exactly `2 ^ |R|`, hence any local candidate-support family has at most
`2^|R|` elements.  This is the Lean-checked cardinal load-bearing statement
for the Round-31 complexity bounds. -/
theorem candidate_support_card_bound (R : Type*) [Fintype R] [DecidableEq R] :
    Fintype.card (Finset R) = 2 ^ Fintype.card R := by
  exact Fintype.card_finset

/-- **m_i = 1 mask-constancy corollary.** If a realization has at most one
reachable joint configuration and covers every residual, then every action mask
is constant across all residuals (the abstract content of the Round-30 §3.1
`m_i = 1` corollary). -/
theorem singleConfiguration_mask_constant
    {S : ι → Type} (reach : Set (∀ i : ι, S i)) (ρ : (∀ i : ι, S i) → R)
    (hcover : ∀ q : R, ∃ c, c ∈ reach ∧ ρ c = q)
    (hsingle : ∀ c c' : ∀ i : ι, S i, c ∈ reach → c' ∈ reach → c = c')
    (mask : A → R → Bool) (a : A) (q q' : R) : mask a q = mask a q' := by
  have h : q = q' := singleConfiguration_collapse reach ρ hcover hsingle q q'
  rw [h]

/-- Conjunctive participation readiness for a two-component support family pair. -/
def enabledPair (C : Ctx Bool R A) (X Y : Finset R) (a : A) : Prop :=
  (C.part a false = true → ∃ q ∈ X, C.mask a q = true) ∧
  (C.part a true = true → ∃ q ∈ Y, C.mask a q = true)

/-- Data for the k=2 product construction: two finite support families,
initial supports, per-action target functions, and the local validity/guard
correlation hypotheses used in Round-31 Theorem 1. -/
structure Fam2 (C : Ctx Bool R A) where
  F0 : Finset (Finset R)
  F1 : Finset (Finset R)
  X0 : Finset R
  X1 : Finset R
  hX0 : X0 ∈ F0
  hX1 : X1 ∈ F1
  hq0_false : C.q0 ∈ X0
  hq0_true : C.q0 ∈ X1
  tau0 : Finset R → A → Finset R
  tau1 : Finset R → A → Finset R
  htau0 : ∀ X ∈ F0, ∀ a, tau0 X a ∈ F0
  htau1 : ∀ X ∈ F1, ∀ a, tau1 X a ∈ F1
  hstep0 : ∀ X ∈ F0, ∀ a q, q ∈ X → C.part a false = true →
    C.mask a q = true → C.nxt a q ∈ tau0 X a
  hstep1 : ∀ Y ∈ F1, ∀ a q, q ∈ Y → C.part a true = true →
    C.mask a q = true → C.nxt a q ∈ tau1 Y a
  hnon0 : ∀ X ∈ F0, ∀ a q, q ∈ X → C.part a false = false →
    C.mask a q = true → C.nxt a q ∈ X
  hnon1 : ∀ Y ∈ F1, ∀ a q, q ∈ Y → C.part a true = false →
    C.mask a q = true → C.nxt a q ∈ Y
  hgc : ∀ (a : A) (X : Finset R), X ∈ F0 → ∀ (Y : Finset R), Y ∈ F1 →
    ∀ (q : R), q ∈ X → q ∈ Y →
    (C.mask a q = true ↔ enabledPair C X Y a)

/-- One deterministic product transition on support pairs (stuttering when
some participant is not ready). -/
noncomputable def nextPair (C : Ctx Bool R A) (F : Fam2 C)
    (p : Finset R × Finset R) (a : A) : Finset R × Finset R :=
  if enabledPair C p.1 p.2 a then
    (if C.part a false = true then F.tau0 p.1 a else p.1,
     if C.part a true = true then F.tau1 p.2 a else p.2)
  else p

/-- Run a word in the product support-pair machine. -/
noncomputable def runPair (C : Ctx Bool R A) (F : Fam2 C) :
    Finset R × Finset R → List A → Finset R × Finset R
  | p, [] => p
  | p, a :: l => runPair C F (nextPair C F p a) l

/-- One deterministic product step preserves membership in both declared
support families. -/
lemma nextPair_mem (C : Ctx Bool R A) (F : Fam2 C) (p : Finset R × Finset R)
    (h1 : p.1 ∈ F.F0) (h2 : p.2 ∈ F.F1) (a : A) :
    (nextPair C F p a).1 ∈ F.F0 ∧ (nextPair C F p a).2 ∈ F.F1 := by
  unfold nextPair
  by_cases h : enabledPair C p.1 p.2 a
  · simp only [h, if_true]
    constructor
    · by_cases hp : C.part a false = true
      · simp [hp, F.htau0 p.1 h1 a]
      · simp [hp, h1]
    · by_cases hp : C.part a true = true
      · simp [hp, F.htau1 p.2 h2 a]
      · simp [hp, h2]
  · simp [h, h1, h2]

/-- Both components of every reachable product pair remain in their declared
support families. -/
lemma runPair_mem_from (C : Ctx Bool R A) (F : Fam2 C) :
    ∀ (w : List A) (p : Finset R × Finset R), p.1 ∈ F.F0 → p.2 ∈ F.F1 →
      (runPair C F p w).1 ∈ F.F0 ∧ (runPair C F p w).2 ∈ F.F1 := by
  intro w
  induction w with
  | nil => intro p h1 h2; exact ⟨h1, h2⟩
  | cons a w ih =>
      intro p h1 h2
      simp only [runPair]
      exact ih (nextPair C F p a) (nextPair_mem C F p h1 h2 a).1
        (nextPair_mem C F p h1 h2 a).2

lemma runPair_mem (C : Ctx Bool R A) (F : Fam2 C) (w : List A) :
    (runPair C F (F.X0, F.X1) w).1 ∈ F.F0 ∧
      (runPair C F (F.X0, F.X1) w).2 ∈ F.F1 := by
  exact runPair_mem_from C F w (F.X0, F.X1) F.hX0 F.hX1

/-- **Round-31 guard-correlation/product mask theorem (Theorem 1 core).**
If two local support families satisfy all-pair guard correlation, then along
every reachable product support pair the specification's observable mask is
exactly conjunctive participant readiness.  This is the load-bearing
product-construction mask-equivalence step behind Theorem 1's sufficiency
proof (the residual refinement/uniqueness step is handled separately in the
exact decision criterion). -/
theorem gc_product_mask_correct (C : Ctx Bool R A) (F : Fam2 C)
    (w : List A) (a : A) (q : R)
    (hq0 : q ∈ (runPair C F (F.X0, F.X1) w).1)
    (hq1 : q ∈ (runPair C F (F.X0, F.X1) w).2) :
    (C.mask a q = true ↔ enabledPair C
      (runPair C F (F.X0, F.X1) w).1
      (runPair C F (F.X0, F.X1) w).2 a) := by
  have hmem := runPair_mem C F w
  exact F.hgc a _ hmem.1 _ hmem.2 q hq0 hq1

end CanonicalViewSupport
end Round31
end NecessaryOrganizationMathlib

#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.exactSupport_viewSet
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.exactSupport_self_iff
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.exactSupport_injOn_range
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.C3_exactSupport_nontrivial
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.singleConfiguration_collapse
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.two_residuals_force_two_configurations
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.pareto_frontier_eq_of_dominated_subset
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.candidate_support_card_bound
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.singleConfiguration_mask_constant
#print axioms NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.gc_product_mask_correct
