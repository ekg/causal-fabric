/-!
# Contextual finite-state complexity: Lean 4 certificates

This file formalizes a narrow, self-contained core of the Round-3 contextual
complexity programme without Mathlib.  All definitions are explicit and the
theorem hypotheses are stated in the declarations themselves.

## Scope of the finite-state part

A machine `Machine n I` is a finite deterministic Mealy machine with state
space `Fin n`, input type `I`, and Boolean output.  A context `Context I` is a
finite list of admissible environment input words (a finite-horizon trace
list; the horizon is the maximum word length and initial environment states
with the same trace are identified by this list).  The list `S : List (Fin n)`
is a declared finite set of machine states (for example a reachable or
initial-state set).  Residual equivalence `Context.residualEq M E x y` means
that the two states produce the same output word on every word in `E.words`.

The main finite-horizon result is `Context.contextual_minimum_state_count`:
if `E` is suffix-closed (`a :: w ∈ E.words → w ∈ E.words`) and `S` is closed
under transitions, then the residual class count `E.classCount M S` is the
exact minimum state count of a machine reproducing the E-behaviour of every
state in `S`.  Existence is given by the explicit quotient machine
`Context.quotientMachine`; minimality (`Context.realization_lower_bound`) needs
neither closure hypothesis and applies to any finite replacement machine with
a state realising each residual.  No reachability or determinism of a
quotient at an arbitrary finite word list is claimed without these hypotheses.

Monotonicity is provided both semantically (`BehaviorRefines`, kernel of `E₂`
contained in kernel of `E₁`) and syntactically (`Refines`, word-list subset):
`Context.classCount_mono_of_behaviorRefines` and
`Context.classCount_mono_of_refines`, together with the quotient-map
factorisation `Context.classQuotient_refinement_map`.

## Scope of the linear-context part

Matrices `Mat r c` are `Fin r → Fin c → Rat`.  `rankLE A d` means that `A`
factors through the coordinate space `Fin d` (the finite-dimensional
factorisation-rank model of matrix rank; no Gaussian-elimination equality is
claimed).  With `I : Mat n k`, `T : Mat w n`, `Q : Mat z w`, the contextual
map is `Q * T * I`.  The exact linear-context theorem
`contextual_min_factorization_iff` states that the admissible factorisation
dimensions for replacements `S` with `Q * S * I = Q * T * I` are exactly those
of `Q * T * I`.  The construction (`contextual_rank_attained`) assumes an
explicit retraction `P` of the allowed-input map `I` and an explicit section
`J` of the observation map `Q`; these split hypotheses are stated explicitly
and their existence from arbitrary injective/surjective linear maps is not
proved in this Mathlib-free file.  The lower bound
`contextual_rank_lower_bound` holds with no split hypotheses.

No assertion about tensor/SVD/entropic costs or prose outside these Lean
definitions is made here.
-/

namespace ContextualProofs

theorem list_nodup_eraseDups {α : Type} [BEq α] [LawfulBEq α] (l : List α) :
    l.eraseDups.Nodup := by
  have main : ∀ n : Nat, ∀ (xs : List α), xs.length = n → xs.eraseDups.Nodup := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro xs hlen
      cases xs with
      | nil => simp
      | cons a as =>
        rw [List.eraseDups_cons, List.nodup_cons]
        constructor
        · intro hmem
          rw [List.mem_eraseDups] at hmem
          rw [List.mem_filter] at hmem
          have hb : (!a == a) = true := hmem.2
          simp at hb
        · apply ih (as.filter (fun b => !b == a)).length
          · have hlt : as.length < n := by
              simp at hlen
              omega
            have hle : (as.filter (fun b => !b == a)).length ≤ as.length :=
              List.length_filter_le _ _
            omega
          · rfl
  exact main l.length l rfl

theorem fin_injective_le {k m : Nat} (f : Fin k → Fin m) (hinj : Function.Injective f) :
    k ≤ m := by
  have hnodup : ((List.finRange k).map f).Nodup := by
    apply List.Pairwise.map f ?_ (List.nodup_finRange k)
    intro a b hab hEq
    exact hab (hinj hEq)
  have hsub : ∀ x ∈ (List.finRange k).map f, x ∈ List.finRange m :=
    fun x _ => List.mem_finRange x
  have hle := List.Nodup.length_le_of_subset hnodup hsub
  rw [List.length_map, List.length_finRange, List.length_finRange] at hle
  exact hle

structure Machine (n : Nat) (I : Type) where
  step : Fin n → I → Fin n
  out : Fin n → I → Bool

def Machine.run {n : Nat} {I : Type} (M : Machine n I) (x : Fin n) : List I → List Bool
  | [] => []
  | a :: w => M.out x a :: M.run (M.step x a) w

structure Context (I : Type) where
  words : List (List I)

namespace Context

def behavior {n : Nat} {I : Type} (M : Machine n I) (E : Context I) (x : Fin n) :
    List (List Bool) :=
  E.words.map (fun w => M.run x w)

def residualEq {n : Nat} {I : Type} (M : Machine n I) (E : Context I) (x y : Fin n) :
    Prop :=
  E.behavior M x = E.behavior M y

theorem residualEq_iff_words {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (x y : Fin n) :
    E.residualEq M x y ↔ ∀ w ∈ E.words, M.run x w = M.run y w := by
  unfold residualEq behavior
  exact List.map_inj_left

theorem residualEq_refl {n : Nat} {I : Type} (M : Machine n I) (E : Context I) (x : Fin n) :
    E.residualEq M x x := rfl

theorem residualEq_symm {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    {x y : Fin n} (h : E.residualEq M x y) : E.residualEq M y x := h.symm

theorem residualEq_trans {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    {x y z : Fin n} (hxy : E.residualEq M x y) (hyz : E.residualEq M y z) :
    E.residualEq M x z := hxy.trans hyz

def classes {n : Nat} {I : Type} (M : Machine n I) (E : Context I) (S : List (Fin n)) :
    List (List (List Bool)) :=
  (S.map (fun x => E.behavior M x)).eraseDups

abbrev classCount {n : Nat} {I : Type} (M : Machine n I) (E : Context I) (S : List (Fin n)) :
    Nat :=
  (E.classes M S).length

theorem classes_nodup {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) : (E.classes M S).Nodup :=
  list_nodup_eraseDups _

theorem behavior_mem_classes {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) {x : Fin n} (hx : x ∈ S) :
    E.behavior M x ∈ E.classes M S := by
  rw [classes, List.mem_eraseDups]
  exact List.mem_map.mpr ⟨x, hx, rfl⟩

theorem classes_subset_map {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) :
    E.classes M S ⊆ S.map (fun x => E.behavior M x) := by
  intro b hb
  exact List.mem_eraseDups.mp hb

theorem exists_state_of_mem_classes {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) {b : List (List Bool)} (hb : b ∈ E.classes M S) :
    ∃ x : Fin n, x ∈ S ∧ E.behavior M x = b := by
  rw [classes, List.mem_eraseDups] at hb
  exact List.mem_map.mp hb

noncomputable def classRep {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (i : Fin (E.classCount M S)) : Fin n :=
  Classical.choose (E.exists_state_of_mem_classes M S (List.get_mem (E.classes M S) i))

theorem classRep_mem {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (i : Fin (E.classCount M S)) :
    E.classRep M S i ∈ S :=
  (Classical.choose_spec (E.exists_state_of_mem_classes M S
    (List.get_mem (E.classes M S) i))).1

theorem classRep_behavior {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (i : Fin (E.classCount M S)) :
    E.behavior M (E.classRep M S i) = (E.classes M S).get i :=
  (Classical.choose_spec (E.exists_state_of_mem_classes M S
    (List.get_mem (E.classes M S) i))).2

theorem exists_class_index {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) {x : Fin n} (hx : x ∈ S) :
    ∃ i : Fin (E.classCount M S), E.behavior M x = (E.classes M S).get i := by
  have hmem : E.behavior M x ∈ E.classes M S := E.behavior_mem_classes M S hx
  rcases List.mem_iff_get.mp hmem with ⟨i, hi⟩
  exact ⟨i, hi.symm⟩

noncomputable def classOf {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (x : Fin n) (hx : x ∈ S) : Fin (E.classCount M S) :=
  Classical.choose (E.exists_class_index M S hx)

theorem classOf_spec {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (x : Fin n) (hx : x ∈ S) :
    E.behavior M x = (E.classes M S).get (E.classOf M S x hx) :=
  Classical.choose_spec (E.exists_class_index M S hx)

theorem classOf_classRep {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (j : Fin (E.classCount M S)) :
    E.classOf M S (E.classRep M S j) (E.classRep_mem M S j) = j := by
  have hspec := E.classOf_spec M S (E.classRep M S j) (E.classRep_mem M S j)
  have hrep := E.classRep_behavior M S j
  have hget : (E.classes M S).get (E.classOf M S (E.classRep M S j) (E.classRep_mem M S j))
      = (E.classes M S).get j := by
    rw [← hspec, hrep]
  have hval : (E.classOf M S (E.classRep M S j) (E.classRep_mem M S j)).val = j.val := by
    rw [List.get_eq_getElem, List.get_eq_getElem] at hget
    exact (List.Nodup.getElem_inj (E.classes_nodup M S)).mp hget
  exact Fin.ext hval

theorem classCount_le_stateCount {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) : E.classCount M S ≤ S.length := by
  have h := List.Nodup.length_le_of_subset (E.classes_nodup M S) (E.classes_subset_map M S)
  rw [List.length_map] at h
  exact h

theorem classCount_pos_of_mem {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) {x : Fin n} (hx : x ∈ S) : 0 < E.classCount M S := by
  have hmem := E.behavior_mem_classes M S hx
  exact List.length_pos_of_mem hmem

end Context

namespace Context

def SuffixClosed {I : Type} (E : Context I) : Prop :=
  ∀ (a : I) (w : List I), a :: w ∈ E.words → w ∈ E.words

def TransitionClosed {n : Nat} {I : Type} (M : Machine n I) (S : List (Fin n)) : Prop :=
  ∀ x ∈ S, ∀ a : I, M.step x a ∈ S

def Realizes {n : Nat} {I : Type} (M : Machine n I) (E : Context I) (S : List (Fin n))
    (m : Nat) (M' : Machine m I) : Prop :=
  ∀ x ∈ S, ∃ y : Fin m, ∀ w ∈ E.words, M'.run y w = M.run x w

theorem realization_lower_bound {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (m : Nat) (M' : Machine m I) (hreal : E.Realizes M S m M') :
    E.classCount M S ≤ m := by
  let k := E.classCount M S
  let f : Fin k → Fin m := fun i =>
    Classical.choose (hreal (E.classRep M S i) (E.classRep_mem M S i))
  have hf_spec : ∀ i : Fin k, ∀ w ∈ E.words,
      M'.run (f i) w = M.run (E.classRep M S i) w := fun i =>
    Classical.choose_spec (hreal (E.classRep M S i) (E.classRep_mem M S i))
  have hinj : Function.Injective f := by
    intro i j hij
    have hbeh : E.behavior M (E.classRep M S i) = E.behavior M (E.classRep M S j) := by
      unfold behavior
      apply List.map_congr_left
      intro w hw
      calc
        M.run (E.classRep M S i) w = M'.run (f i) w := (hf_spec i w hw).symm
        _ = M'.run (f j) w := by rw [hij]
        _ = M.run (E.classRep M S j) w := hf_spec j w hw
    have hget : (E.classes M S).get i = (E.classes M S).get j := by
      rw [← E.classRep_behavior M S i, ← E.classRep_behavior M S j]
      exact hbeh
    have hval : i.val = j.val := by
      rw [List.get_eq_getElem, List.get_eq_getElem] at hget
      exact (List.Nodup.getElem_inj (E.classes_nodup M S)).mp hget
    exact Fin.ext hval
  exact fin_injective_le f hinj

end Context

namespace Context

theorem quotient_step_exists {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (hSclosed : TransitionClosed M S) (hEsuf : E.SuffixClosed)
    (i : Fin (E.classCount M S)) (a : I) :
    ∃ j : Fin (E.classCount M S),
      ∀ w : List I, a :: w ∈ E.words →
        M.run (E.classRep M S j) w = M.run (M.step (E.classRep M S i) a) w := by
  have hz : M.step (E.classRep M S i) a ∈ S :=
    hSclosed (E.classRep M S i) (E.classRep_mem M S i) a
  rcases E.exists_class_index M S hz with ⟨j, hj⟩
  refine ⟨j, ?_⟩
  intro w hw
  have hwE : w ∈ E.words := hEsuf a w hw
  have hbeh : E.behavior M (M.step (E.classRep M S i) a)
      = E.behavior M (E.classRep M S j) := by
    rw [hj, ← E.classRep_behavior M S j]
  have heq := (E.residualEq_iff_words M (M.step (E.classRep M S i) a)
    (E.classRep M S j)).mp hbeh w hwE
  exact heq.symm

noncomputable def quotientMachine {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (hSclosed : TransitionClosed M S) (hEsuf : E.SuffixClosed) :
    Machine (E.classCount M S) I where
  step i a := Classical.choose (E.quotient_step_exists M S hSclosed hEsuf i a)
  out i a := M.out (E.classRep M S i) a

theorem quotientMachine_realizes {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (hSclosed : TransitionClosed M S) (hEsuf : E.SuffixClosed) :
    E.Realizes M S (E.classCount M S) (E.quotientMachine M S hSclosed hEsuf) := by
  let Q := E.quotientMachine M S hSclosed hEsuf
  have hrun : ∀ (w : List I) (x : Fin n) (i : Fin (E.classCount M S)),
      x ∈ S → E.behavior M x = (E.classes M S).get i → w ∈ E.words →
      Q.run i w = M.run x w := by
    intro w
    induction w with
    | nil =>
      intro x i _ _ _
      rfl
    | cons a ws ih =>
      intro x i hx hbeh hw
      have hwtail : ws ∈ E.words := hEsuf a ws hw
      have hrep : E.behavior M (E.classRep M S i) = (E.classes M S).get i :=
        E.classRep_behavior M S i
      have hxrep : E.behavior M x = E.behavior M (E.classRep M S i) := by
        rw [hbeh, hrep]
      have hrunx := (E.residualEq_iff_words M x (E.classRep M S i)).mp hxrep (a :: ws) hw
      have hrunx' : M.out x a :: M.run (M.step x a) ws
          = M.out (E.classRep M S i) a :: M.run (M.step (E.classRep M S i) a) ws := hrunx
      have hcons := (List.cons.injEq _ _ _ _).mp hrunx'
      have hout : M.out x a = M.out (E.classRep M S i) a := hcons.1
      have htail : M.run (M.step x a) ws = M.run (M.step (E.classRep M S i) a) ws := hcons.2
      let j : Fin (E.classCount M S) := Q.step i a
      have hj_spec : M.run (E.classRep M S j) ws
          = M.run (M.step (E.classRep M S i) a) ws :=
        Classical.choose_spec (E.quotient_step_exists M S hSclosed hEsuf i a) ws hw
      have ihj := ih (E.classRep M S j) j (E.classRep_mem M S j)
        (E.classRep_behavior M S j) hwtail
      change Q.out i a :: Q.run (Q.step i a) ws
        = M.out x a :: M.run (M.step x a) ws
      have houtQ : Q.out i a = M.out x a := by
        change M.out (E.classRep M S i) a = M.out x a
        exact hout.symm
      rw [houtQ]
      congr 1
      calc
        Q.run (Q.step i a) ws = Q.run j ws := rfl
        _ = M.run (E.classRep M S j) ws := ihj
        _ = M.run (M.step (E.classRep M S i) a) ws := hj_spec
        _ = M.run (M.step x a) ws := htail.symm
  intro x hx
  refine ⟨E.classOf M S x hx, ?_⟩
  have hbeh : E.behavior M x = (E.classes M S).get (E.classOf M S x hx) :=
    E.classOf_spec M S x hx
  intro w hw
  exact hrun w x (E.classOf M S x hx) hx hbeh hw

end Context

namespace Context

def Refines {I : Type} (E₁ E₂ : Context I) : Prop :=
  ∀ w ∈ E₁.words, w ∈ E₂.words

def BehaviorRefines {n : Nat} {I : Type} (M : Machine n I) (E₁ E₂ : Context I) : Prop :=
  ∀ x y : Fin n, E₂.residualEq M x y → E₁.residualEq M x y

theorem residualEq_of_refines {n : Nat} {I : Type} (M : Machine n I) {E₁ E₂ : Context I}
    (hsub : E₁.Refines E₂) {x y : Fin n} (h : E₂.residualEq M x y) :
    E₁.residualEq M x y := by
  rw [residualEq_iff_words] at h ⊢
  intro w hw
  exact h w (hsub w hw)

theorem behaviorRefines_of_refines {n : Nat} {I : Type} (M : Machine n I) {E₁ E₂ : Context I}
    (hsub : E₁.Refines E₂) : E₁.BehaviorRefines M E₂ :=
  by
    intro x y h
    exact E₁.residualEq_of_refines M hsub h

/-- Semantic monotonicity: if every pair indistinguishable by `E₂` is already
indistinguishable by `E₁`, then the `E₁` quotient has no more classes than the
`E₂` quotient. -/
theorem classCount_mono_of_behaviorRefines {n : Nat} {I : Type} (M : Machine n I)
    (E₁ E₂ : Context I) (S : List (Fin n)) (himp : E₁.BehaviorRefines M E₂) :
    E₁.classCount M S ≤ E₂.classCount M S := by
  let k₁ := E₁.classCount M S
  let k₂ := E₂.classCount M S
  let f : Fin k₁ → Fin k₂ := fun i =>
    Classical.choose (E₂.exists_class_index M S (E₁.classRep_mem M S i))
  have hf_spec : ∀ i : Fin k₁,
      E₂.behavior M (E₁.classRep M S i) = (E₂.classes M S).get (f i) := fun i =>
    Classical.choose_spec (E₂.exists_class_index M S (E₁.classRep_mem M S i))
  have hinj : Function.Injective f := by
    intro i j hij
    have hbeh₂ : E₂.behavior M (E₁.classRep M S i) = E₂.behavior M (E₁.classRep M S j) := by
      rw [hf_spec i, hf_spec j, hij]
    have hres₁ : E₁.residualEq M (E₁.classRep M S i) (E₁.classRep M S j) :=
      himp _ _ hbeh₂
    have hbeh₁ : E₁.behavior M (E₁.classRep M S i) = E₁.behavior M (E₁.classRep M S j) := hres₁
    have hget : (E₁.classes M S).get i = (E₁.classes M S).get j := by
      rw [← E₁.classRep_behavior M S i, ← E₁.classRep_behavior M S j]
      exact hbeh₁
    have hval : i.val = j.val := by
      rw [List.get_eq_getElem, List.get_eq_getElem] at hget
      exact (List.Nodup.getElem_inj (E₁.classes_nodup M S)).mp hget
    exact Fin.ext hval
  exact fin_injective_le f hinj

/-- Syntactic monotonicity: if every allowed word of `E₁` is also allowed by
`E₂` (`E₁.Refines E₂`), then `E₁.classCount ≤ E₂.classCount`. -/
theorem classCount_mono_of_refines {n : Nat} {I : Type} (M : Machine n I)
    (E₁ E₂ : Context I) (S : List (Fin n)) (hsub : E₁.Refines E₂) :
    E₁.classCount M S ≤ E₂.classCount M S :=
  E₁.classCount_mono_of_behaviorRefines M E₂ S (E₁.behaviorRefines_of_refines M hsub)

end Context

namespace Context

/-- Quotient refinement: under semantic refinement every `E₁`-class is a union
of `E₂`-classes, giving a class map `hmap` with
`E₁.classOf x = hmap (E₂.classOf x)`. -/
theorem classQuotient_refinement_map {n : Nat} {I : Type} (M : Machine n I)
    (E₁ E₂ : Context I) (S : List (Fin n)) (himp : E₁.BehaviorRefines M E₂) :
    ∃ hmap : Fin (E₂.classCount M S) → Fin (E₁.classCount M S),
      (∀ (x : Fin n) (hx : x ∈ S),
        E₁.classOf M S x hx = hmap (E₂.classOf M S x hx)) ∧
      (∀ j : Fin (E₂.classCount M S),
        E₁.residualEq M (E₂.classRep M S j) (E₁.classRep M S (hmap j))) := by
  let hmap : Fin (E₂.classCount M S) → Fin (E₁.classCount M S) := fun j =>
    Classical.choose (E₁.exists_class_index M S (E₂.classRep_mem M S j))
  have hmap_spec : ∀ j : Fin (E₂.classCount M S),
      E₁.behavior M (E₂.classRep M S j) = (E₁.classes M S).get (hmap j) := fun j =>
    Classical.choose_spec (E₁.exists_class_index M S (E₂.classRep_mem M S j))
  refine ⟨hmap, ?_, ?_⟩
  · intro x hx
    let jx : Fin (E₂.classCount M S) := E₂.classOf M S x hx
    have hres₂ : E₂.residualEq M x (E₂.classRep M S jx) := by
      have hxbeh : E₂.behavior M x = (E₂.classes M S).get jx := E₂.classOf_spec M S x hx
      have hrep : E₂.behavior M (E₂.classRep M S jx) = (E₂.classes M S).get jx :=
        E₂.classRep_behavior M S jx
      exact hxbeh.trans hrep.symm
    have hres₁ : E₁.residualEq M x (E₂.classRep M S jx) := himp _ _ hres₂
    have hbeh₁ : E₁.behavior M x = (E₁.classes M S).get (hmap jx) := by
      rw [hres₁, hmap_spec jx]
    have hspec₁ : E₁.behavior M x = (E₁.classes M S).get (E₁.classOf M S x hx) :=
      E₁.classOf_spec M S x hx
    have hget : (E₁.classes M S).get (E₁.classOf M S x hx)
        = (E₁.classes M S).get (hmap jx) := hspec₁.symm.trans hbeh₁
    have hval : (E₁.classOf M S x hx).val = (hmap jx).val := by
      rw [List.get_eq_getElem, List.get_eq_getElem] at hget
      exact (List.Nodup.getElem_inj (E₁.classes_nodup M S)).mp hget
    exact Fin.ext hval
  · intro j
    have hspec : E₁.behavior M (E₂.classRep M S j)
        = (E₁.classes M S).get (hmap j) := hmap_spec j
    have hrep : E₁.behavior M (E₁.classRep M S (hmap j))
        = (E₁.classes M S).get (hmap j) := E₁.classRep_behavior M S (hmap j)
    exact hspec.trans hrep.symm

theorem classCount_eq_of_behaviorRefines_both {n : Nat} {I : Type} (M : Machine n I)
    (E₁ E₂ : Context I) (S : List (Fin n))
    (h₁ : E₁.BehaviorRefines M E₂) (h₂ : E₂.BehaviorRefines M E₁) :
    E₁.classCount M S = E₂.classCount M S :=
  Nat.le_antisymm (E₁.classCount_mono_of_behaviorRefines M E₂ S h₁)
    (E₂.classCount_mono_of_behaviorRefines M E₁ S h₂)

/-- Finite-horizon quotient cardinality and minimality.

If the allowed trace list `E` is suffix-closed and the declared state set `S`
is closed under transitions, the residual class count `E.classCount M S` is
attained by `E.quotientMachine` and is a lower bound for every finite
replacement machine realising the same E-behaviour from every state in `S`. -/
theorem contextual_minimum_state_count {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (hSclosed : TransitionClosed M S) (hEsuf : E.SuffixClosed) :
    (∃ Q : Machine (E.classCount M S) I, E.Realizes M S (E.classCount M S) Q) ∧
      ∀ (m : Nat) (M' : Machine m I), E.Realizes M S m M' → E.classCount M S ≤ m :=
  ⟨⟨E.quotientMachine M S hSclosed hEsuf, E.quotientMachine_realizes M S hSclosed hEsuf⟩,
   fun _ _ h => E.realization_lower_bound M S _ _ h⟩

theorem classCount_le_one_of_words_nil {n : Nat} {I : Type} (M : Machine n I) (E : Context I)
    (S : List (Fin n)) (h : E.words = []) : E.classCount M S ≤ 1 := by
  have hsub : E.classes M S ⊆ [[]] := by
    intro b hb
    rcases List.mem_map.mp (E.classes_subset_map M S hb) with ⟨x, hx, rfl⟩
    have hxbeh : E.behavior M x = [] := by
      simp [behavior, h]
    simp [hxbeh]
  have hlen := List.Nodup.length_le_of_subset (E.classes_nodup M S) hsub
  simpa using hlen

end Context

/-! ## Concrete finite-state sanity example -/

/-- Two states distinguished only by their output on the single-input trace `[()]`. -/
def exMachine : Machine 2 Unit where
  step _ _ := ⟨0, by decide⟩
  out x _ := x.val == 0

def exContext : Context Unit where
  words := [[], [()]]

def exStates : List (Fin 2) := [⟨0, by decide⟩, ⟨1, by decide⟩]

theorem exClasses : exContext.classCount exMachine exStates = 2 := by
  decide

theorem exSuffixClosed : exContext.SuffixClosed := by
  intro a w hw
  cases a
  simp [exContext] at hw ⊢
  exact Or.inl hw

theorem exTransitionClosed : Context.TransitionClosed exMachine exStates := by
  intro x hx a
  simp [exStates, exMachine]

/-- The abstract minimum-state theorem instantiated on the concrete two-state example. -/
theorem exMinimum : (∃ Q : Machine 2 Unit, exContext.Realizes exMachine exStates 2 Q) ∧
    ∀ (m : Nat) (M' : Machine m Unit),
      exContext.Realizes exMachine exStates m M' → 2 ≤ m := by
  have h := exContext.contextual_minimum_state_count exMachine exStates
    exTransitionClosed exSuffixClosed
  rw [exClasses] at h
  exact h

/-! ## Linear context: finite matrix factorisation rank -/

theorem list_sum_map_zero {α : Type} (l : List α) :
    (l.map (fun _ => (0 : Rat))).sum = 0 := by
  induction l with
  | nil => simp
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    exact Rat.zero_add 0

theorem list_sum_map_add {α : Type} (l : List α) (f g : α → Rat) :
    (l.map (fun a => f a + g a)).sum = (l.map f).sum + (l.map g).sum := by
  induction l with
  | nil => simp only [List.map_nil, List.sum_nil]; exact (Rat.zero_add 0).symm
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    grind

theorem list_sum_map_mul_right {α : Type} (l : List α) (f : α → Rat) (c : Rat) :
    (l.map (fun a => f a * c)).sum = (l.map f).sum * c := by
  induction l with
  | nil => simp
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    rw [Rat.add_mul]

theorem list_sum_map_mul_left {α : Type} (l : List α) (c : Rat) (f : α → Rat) :
    (l.map (fun a => c * f a)).sum = c * (l.map f).sum := by
  induction l with
  | nil => simp
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    rw [Rat.mul_add]

theorem list_sum_swap {α β : Type} (l₁ : List α) (l₂ : List β) (f : α → β → Rat) :
    (l₁.map (fun a => (l₂.map (fun b => f a b)).sum)).sum
      = (l₂.map (fun b => (l₁.map (fun a => f a b)).sum)).sum := by
  induction l₁ with
  | nil =>
    have h : (l₂.map (fun b => (([].map (fun a => f a b)).sum))).sum = 0 := by
      have : (fun b : β => ([].map (fun a : α => f a b)).sum) = (fun _ => (0 : Rat)) := by
        funext b; simp
      rw [this]
      exact list_sum_map_zero l₂
    rw [List.map_nil, List.sum_nil, h]
  | cons a as ih =>
    rw [List.map_cons, List.sum_cons]
    have hmap : l₂.map (fun b => ((a :: as).map (fun a' => f a' b)).sum)
        = l₂.map (fun b => f a b + (as.map (fun a' => f a' b)).sum) := by
      apply List.map_congr_left
      intro b _
      simp only [List.map_cons, List.sum_cons]
    have h : (l₂.map (fun b => ((a :: as).map (fun a' => f a' b)).sum)).sum
        = (l₂.map (fun b => f a b + (as.map (fun a' => f a' b)).sum)).sum := by
      rw [hmap]
    rw [h, list_sum_map_add, ih]
    try grind

def sumFin {n : Nat} (f : Fin n → Rat) : Rat :=
  (List.finRange n).map f |>.sum

theorem sumFin_add {n : Nat} (f g : Fin n → Rat) :
    sumFin (fun i => f i + g i) = sumFin f + sumFin g := by
  unfold sumFin
  exact list_sum_map_add (List.finRange n) f g

theorem sumFin_mul_right {n : Nat} (f : Fin n → Rat) (c : Rat) :
    sumFin (fun i => f i * c) = sumFin f * c := by
  unfold sumFin
  exact list_sum_map_mul_right (List.finRange n) f c

theorem sumFin_mul_left {n : Nat} (c : Rat) (f : Fin n → Rat) :
    sumFin (fun i => c * f i) = c * sumFin f := by
  unfold sumFin
  exact list_sum_map_mul_left (List.finRange n) c f

theorem sumFin_swap {m n : Nat} (f : Fin m → Fin n → Rat) :
    sumFin (fun j => sumFin (fun k => f j k))
      = sumFin (fun k => sumFin (fun j => f j k)) := by
  unfold sumFin
  exact list_sum_swap (List.finRange m) (List.finRange n) f

abbrev Mat (r c : Nat) := Fin r → Fin c → Rat

def Mat.comp {r m c : Nat} (A : Mat r m) (B : Mat m c) : Mat r c :=
  fun i k => sumFin (fun j : Fin m => A i j * B j k)

theorem Mat.comp_assoc {a b c d : Nat} (A : Mat a b) (B : Mat b c) (C : Mat c d) :
    Mat.comp (Mat.comp A B) C = Mat.comp A (Mat.comp B C) := by
  funext i l
  simp only [Mat.comp]
  have hL : (sumFin (fun k => sumFin (fun j => A i j * B j k) * C k l))
      = sumFin (fun k => sumFin (fun j => (A i j * B j k) * C k l)) := by
    apply congrArg sumFin
    funext k
    exact (sumFin_mul_right (fun j => A i j * B j k) (C k l)).symm
  have hR : (sumFin (fun j => A i j * sumFin (fun k => B j k * C k l)))
      = sumFin (fun j => sumFin (fun k => A i j * (B j k * C k l))) := by
    apply congrArg sumFin
    funext j
    exact (sumFin_mul_left (A i j) (fun k => B j k * C k l)).symm
  rw [hL, hR]
  calc
    sumFin (fun k => sumFin (fun j => (A i j * B j k) * C k l))
        = sumFin (fun k => sumFin (fun j => A i j * (B j k * C k l))) := by
          apply congrArg sumFin
          funext k
          apply congrArg sumFin
          funext j
          rw [Rat.mul_assoc]
    _ = sumFin (fun j => sumFin (fun k => A i j * (B j k * C k l))) :=
          sumFin_swap (fun k j => A i j * (B j k * C k l))

def Mat.id (n : Nat) : Mat n n :=
  fun i j => if i = j then (1 : Rat) else 0

theorem list_sum_map_delta {α : Type} [DecidableEq α] (l : List α) (hl : l.Nodup)
    (k : α) (hk : k ∈ l) (f : α → Rat) :
    (l.map (fun x => f x * (if x = k then (1 : Rat) else 0))).sum = f k := by
  induction l with
  | nil => cases hk
  | cons a as ih =>
    rw [List.nodup_cons] at hl
    have ha_mem : a ∉ as := hl.1
    have has_nodup : as.Nodup := hl.2
    have hk_cases : k = a ∨ k ∈ as := List.mem_cons.mp hk
    by_cases hak : a = k
    · subst hak
      have hmap : (as.map (fun x => f x * (if x = a then (1 : Rat) else 0)))
          = as.map (fun _ => (0 : Rat)) := by
        apply List.map_congr_left
        intro x hx
        have hxa : x ≠ a := fun h => ha_mem (h ▸ hx)
        simp [hxa]
      rw [List.map_cons, List.sum_cons, hmap, list_sum_map_zero, Rat.add_zero]
      simp
    · have hka : k ≠ a := Ne.symm hak
      have hkmem : k ∈ as := by
        rcases hk_cases with h | h
        · exact absurd h.symm hak
        · exact h
      rw [List.map_cons, List.sum_cons]
      simp only [hak, ↓reduceIte, Rat.mul_zero, Rat.zero_add]
      exact ih has_nodup hkmem

theorem sumFin_delta {n : Nat} (f : Fin n → Rat) (k : Fin n) :
    sumFin (fun j => f j * (if j = k then (1 : Rat) else 0)) = f k := by
  unfold sumFin
  exact list_sum_map_delta (List.finRange n) (List.nodup_finRange n) k (List.mem_finRange k) f

theorem Mat.comp_id_right {r c : Nat} (A : Mat r c) :
    Mat.comp A (Mat.id c) = A := by
  funext i k
  simp only [Mat.comp, Mat.id]
  exact sumFin_delta (fun j => A i j) k

theorem Mat.comp_id_left {r c : Nat} (A : Mat r c) :
    Mat.comp (Mat.id r) A = A := by
  funext i k
  simp only [Mat.comp, Mat.id]
  have hmap : (fun j : Fin r => (if i = j then (1 : Rat) else 0) * A j k)
      = (fun j : Fin r => A j k * (if j = i then (1 : Rat) else 0)) := by
    funext j
    by_cases hij : i = j
    · simp [hij]
    · have hji : j ≠ i := fun h => hij h.symm
      simp [hij, hji]
  rw [hmap]
  exact sumFin_delta (fun j => A j k) i

def rankLE {r c : Nat} (A : Mat r c) (d : Nat) : Prop :=
  ∃ (B : Mat r d) (C : Mat d c), A = Mat.comp B C

theorem rankLE_of_comp {r d c : Nat} (B : Mat r d) (C : Mat d c) :
    rankLE (Mat.comp B C) d :=
  ⟨B, C, rfl⟩

theorem rankLE_self {r c : Nat} (A : Mat r c) : rankLE A c :=
  ⟨A, Mat.id c, (Mat.comp_id_right A).symm⟩

theorem rankLE_rows {r c : Nat} (A : Mat r c) : rankLE A r :=
  ⟨Mat.id r, A, (Mat.comp_id_left A).symm⟩

theorem rankLE_comp_left {a b c : Nat} (A : Mat a b) (R : Mat c a) (d : Nat)
    (hA : rankLE A d) : rankLE (Mat.comp R A) d := by
  rcases hA with ⟨B, C, hBC⟩
  refine ⟨Mat.comp R B, C, ?_⟩
  rw [hBC, ← Mat.comp_assoc]

theorem rankLE_comp_right {a b c : Nat} (A : Mat a b) (P : Mat b c) (d : Nat)
    (hA : rankLE A d) : rankLE (Mat.comp A P) d := by
  rcases hA with ⟨B, C, hBC⟩
  refine ⟨B, Mat.comp C P, ?_⟩
  rw [hBC, Mat.comp_assoc]

theorem sumFin_fin_zero (f : Fin 0 → Rat) : sumFin f = 0 := by
  simp [sumFin]

theorem rankLE_zero_iff {r c : Nat} (A : Mat r c) :
    rankLE A 0 ↔ ∀ i j, A i j = 0 := by
  constructor
  · rintro ⟨B, C, hBC⟩ i j
    rw [hBC]
    simp [Mat.comp, sumFin_fin_zero]
  · intro hzero
    let B : Mat r 0 := fun i k => Fin.elim0 k
    let C : Mat 0 c := fun k j => Fin.elim0 k
    refine ⟨B, C, ?_⟩
    funext i j
    rw [hzero i j]
    simp [Mat.comp, sumFin_fin_zero]

/-- Contextual rank lower bound: observing `Q` and restricting to `I` cannot
increase factorisation rank, so every admissible replacement `S` has
factorisation rank at least that of `Q * T * I`. -/
theorem contextual_rank_lower_bound
    {w n k z : Nat} (T : Mat w n) (I : Mat n k) (Q : Mat z w)
    (S : Mat w n) (d : Nat) (hS : rankLE S d)
    (hctx : Mat.comp Q (Mat.comp S I) = Mat.comp Q (Mat.comp T I)) :
    rankLE (Mat.comp Q (Mat.comp T I)) d := by
  have hmono : rankLE (Mat.comp Q (Mat.comp S I)) d := rankLE_comp_left (Mat.comp S I) Q d (rankLE_comp_right S I d hS)
  rw [hctx] at hmono
  exact hmono

/-- Contextual rank attainment, assuming an explicit retraction `P` of `I` and
an explicit section `J` of `Q`: any factorisation of `Q * T * I` through `Fin d`
yields an admissible replacement `S` with `rankLE S d`. -/
theorem contextual_rank_attained
    {w n k z : Nat} (T : Mat w n) (I : Mat n k) (Q : Mat z w)
    (P : Mat k n) (hPI : Mat.comp P I = Mat.id k)
    (J : Mat w z) (hQJ : Mat.comp Q J = Mat.id z)
    (d : Nat) (hM : rankLE (Mat.comp Q (Mat.comp T I)) d) :
    ∃ S : Mat w n,
      Mat.comp Q (Mat.comp S I) = Mat.comp Q (Mat.comp T I) ∧ rankLE S d := by
  rcases hM with ⟨B, C, hBC⟩
  let S : Mat w n := Mat.comp (Mat.comp (Mat.comp J B) C) P
  have hSI : Mat.comp S I = Mat.comp (Mat.comp J B) C := by
    simp only [S]
    rw [Mat.comp_assoc (Mat.comp (Mat.comp J B) C) P I, hPI, Mat.comp_id_right]
  have hmain : Mat.comp Q (Mat.comp S I) = Mat.comp B C := by
    rw [hSI]
    rw [← Mat.comp_assoc Q (Mat.comp J B) C]
    rw [← Mat.comp_assoc Q J B, hQJ, Mat.comp_id_left]
  refine ⟨S, hmain.trans hBC.symm, ?_⟩
  refine ⟨Mat.comp J B, Mat.comp C P, ?_⟩
  simp only [S]
  exact Mat.comp_assoc (Mat.comp J B) C P

/-- Exact linear-context minimum-rank statement: the factorization dimensions
achievable by replacements preserving `Q * S * I = Q * T * I` are exactly the
factorization dimensions of `Q * T * I`. -/
theorem contextual_min_factorization_iff
    {w n k z : Nat} (T : Mat w n) (I : Mat n k) (Q : Mat z w)
    (P : Mat k n) (hPI : Mat.comp P I = Mat.id k)
    (J : Mat w z) (hQJ : Mat.comp Q J = Mat.id z) (d : Nat) :
    (∃ S : Mat w n,
        Mat.comp Q (Mat.comp S I) = Mat.comp Q (Mat.comp T I) ∧ rankLE S d)
      ↔ rankLE (Mat.comp Q (Mat.comp T I)) d := by
  constructor
  · rintro ⟨S, hctx, hS⟩
    exact contextual_rank_lower_bound T I Q S d hS hctx
  · intro hM
    exact contextual_rank_attained T I Q P hPI J hQJ d hM

def IsMinimalRank {r c : Nat} (A : Mat r c) (d : Nat) : Prop :=
  rankLE A d ∧ ∀ e, rankLE A e → d ≤ e

theorem contextual_min_rank_attained
    {w n k z : Nat} (T : Mat w n) (I : Mat n k) (Q : Mat z w)
    (P : Mat k n) (hPI : Mat.comp P I = Mat.id k)
    (J : Mat w z) (hQJ : Mat.comp Q J = Mat.id z)
    {r : Nat} (hmin : IsMinimalRank (Mat.comp Q (Mat.comp T I)) r) :
    ∃ S : Mat w n,
      Mat.comp Q (Mat.comp S I) = Mat.comp Q (Mat.comp T I) ∧
      IsMinimalRank S r := by
  rcases hmin with ⟨hM, hleast⟩
  rcases contextual_rank_attained T I Q P hPI J hQJ r hM with ⟨S, hctx, hSr⟩
  refine ⟨S, hctx, hSr, ?_⟩
  intro e hSe
  exact hleast e (contextual_rank_lower_bound T I Q S e hSe hctx)

/-- A concrete `1 × 1` matrix with factorisation rank exactly one. -/
def exMat11 : Mat 1 1 := fun _ _ => 1

theorem exMat11_min_rank_one : IsMinimalRank exMat11 1 := by
  constructor
  · exact rankLE_self exMat11
  · intro e he
    cases e with
    | zero =>
      have hz := (rankLE_zero_iff exMat11).mp he
      have h10 := hz 0 0
      simp [exMat11] at h10
    | succ e' => omega

end ContextualProofs
