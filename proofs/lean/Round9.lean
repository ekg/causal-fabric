import Contextual
import Round7

/-!
# Round-9 boundary-transducer / quotient / composition / frame core

This file formalizes a narrow, Mathlib-free Lean 4.37.1 core for the Round-9
boundary-transducer programme, on top of `Contextual.lean` and `Round7.lean`.

## Model

* `Mealy n I O` is a time-invariant deterministic finite Mealy transducer
  with `n` states (`Fin n`), input alphabet `I`, and output alphabet `O`.
  There is no free layer index or global clock: `step` and `out` depend only
  on `(state, input)`.
* `BehEq M x y` is all-word behavioral equivalence of two states.
  `ResidualEq M E x y` is finite-horizon residual equivalence on the finite
  word context `E : Context I`; it is the equality of the lists of runs on
  `E.words`.
* `classes`, `classCount`, `classRep` and `classOf` are the residual classes
  on a declared state list `S : List (Fin n)`, computed exactly as an
  `eraseDups` list of finite-horizon behaviors.
* `quotientMachine` is the explicit residual quotient on `Fin (classCount)`;
  `Realizes` is replacement on the declared finite context.
* `productMachine` (parallel product, output `O1 × O2`) and `cascadeMachine`
  (serial composition with intermediate alphabet `Mid`) realize the product
  and cascade transducers on `Fin (n * m)` states encoded via
  `Round7.encodePair`.
* `stepsWord` and `wordMachine` give the time-shift and time-blocking
  decompositions.

## Formalized statements

* All-word behavioral equivalence is an equivalence relation and a congruence
  for `out` and `step` (`behEq_refl`, `behEq_symm`, `behEq_trans`,
  `behEq_equivalence`, `behEq_out`, `behEq_step`).
* For a suffix-closed finite context `E` and transition-closed state list
  `S`, the residual quotient `quotientMachine` realizes the source behavior
  from every state in `S` (`quotientMachine_run_classOf`,
  `quotientMachine_realizes`), and `classCount` is a lower bound for every
  replacement (`realization_lower_bound`, `behavioral_quotient_minimal`).
  Any realization with at least one class admits a surjection of its state set
  onto the quotient class set (`realization_quotient_surjection`).
* Any replacement realizing the source behavior agrees with the quotient on
  the context (`quotient_replacement_invariance`), and behavior-preserving
  relabeling preserves the residual class count
  (`quotient_classCount_behaviorMap`).
* Parallel product and serial cascade state spaces decompose componentwise
  (`product_run_zip`, `cascade_run`); the number of residual classes of a
  product is at most the product of the component residual class counts
  (`product_classCount_le_mul`), and the persistent bit cost
  `Round7.ceilLog2` is subadditive under composition
  (`composition_bits_subadditive`).
* Time-shift invariance: running through a prefix advances the state and
  decomposes runs (`run_append`), and finite-horizon equivalence descends to
  shifted states for the residual horizon (`timeShift_behavior_horizon`).
* Time blocking: stacking the outputs of a block machine and flattening
  recovers the unblocked run (`timeBlocking_outputStack`).
* Identifiability negative: two constant-output machines with different state
  counts are behaviorally identical from their initial states, and within the
  two-state machine two distinct states are behaviorally identical
  (`identifiability_negative`).

## Scope

Finite types `Fin n`, finite word contexts and deterministic total transducers
only. No Mathlib, no `sorry`, no `admit`. The quotient results are for the
literal finite-horizon residual relation; no probability, amplitude, or
asymptotic extrapolation is formalized here.
-/

namespace ContextualProofs
namespace Round9

/-! ## Generic finite Mealy transducers -/

/-- A time-invariant deterministic finite Mealy transducer with `n` states,
input alphabet `I` and output alphabet `O`. -/
structure Mealy (n : Nat) (I O : Type) where
  step : Fin n → I → Fin n
  out : Fin n → I → O

namespace Mealy

/-- Output trace produced by a run on an input word. -/
def run {n : Nat} {I O : Type} (M : Mealy n I O) (x : Fin n) :
    List I → List O
  | [] => []
  | a :: w => M.out x a :: run M (M.step x a) w

end Mealy

/-- All-word behavioral equivalence of states of a Mealy transducer. -/
def BehEq {n : Nat} {I O : Type} (M : Mealy n I O) (x y : Fin n) : Prop :=
  ∀ w : List I, M.run x w = M.run y w

theorem behEq_refl {n : Nat} {I O : Type} (M : Mealy n I O) (x : Fin n) :
    BehEq M x x :=
  fun _ => rfl

theorem behEq_symm {n : Nat} {I O : Type} (M : Mealy n I O) {x y : Fin n}
    (h : BehEq M x y) : BehEq M y x :=
  fun w => (h w).symm

theorem behEq_trans {n : Nat} {I O : Type} (M : Mealy n I O) {x y z : Fin n}
    (hxy : BehEq M x y) (hyz : BehEq M y z) : BehEq M x z :=
  fun w => (hxy w).trans (hyz w)

/-- Behavioral equivalence is an equivalence relation on states. -/
theorem behEq_equivalence {n : Nat} {I O : Type} (M : Mealy n I O) :
    Equivalence (BehEq M) :=
  ⟨behEq_refl M, fun h => behEq_symm M h,
   fun h₁ h₂ => behEq_trans M h₁ h₂⟩

theorem behEq_out {n : Nat} {I O : Type} (M : Mealy n I O) {x y : Fin n}
    (h : BehEq M x y) (a : I) : M.out x a = M.out y a := by
  have hc := h (a :: [])
  exact (List.cons.injEq _ _ _ _).mp hc |>.1

theorem behEq_step {n : Nat} {I O : Type} (M : Mealy n I O) {x y : Fin n}
    (h : BehEq M x y) (a : I) : BehEq M (M.step x a) (M.step y a) := by
  intro w
  have hc := h (a :: w)
  exact (List.cons.injEq _ _ _ _).mp hc |>.2

/-! ## Finite-horizon residual equivalence and the quotient -/

/-- Finite-horizon behavior of a state on the context word list `E.words`. -/
def behaviorOn {n : Nat} {I O : Type} (M : Mealy n I O) (E : Context I)
    (x : Fin n) : List (List O) :=
  E.words.map (fun w => M.run x w)

/-- Finite-horizon residual equivalence on `E`. -/
def ResidualEq {n : Nat} {I O : Type} (M : Mealy n I O) (E : Context I)
    (x y : Fin n) : Prop :=
  behaviorOn M E x = behaviorOn M E y

theorem residualEq_iff_words {n : Nat} {I O : Type} (M : Mealy n I O)
    (E : Context I) (x y : Fin n) :
    ResidualEq M E x y ↔ ∀ w ∈ E.words, M.run x w = M.run y w := by
  unfold ResidualEq behaviorOn
  exact List.map_inj_left

/-- Transition closure of a declared state list. -/
def TransitionClosed {n : Nat} {I O : Type} (M : Mealy n I O)
    (S : List (Fin n)) : Prop :=
  ∀ x ∈ S, ∀ a : I, M.step x a ∈ S

/-- Finite-horizon replacement of `M` on `E` from `S` by a machine with `m`
states. -/
def Realizes {n : Nat} {I O : Type} (M : Mealy n I O) (E : Context I)
    (S : List (Fin n)) (m : Nat) (M' : Mealy m I O) : Prop :=
  ∀ x ∈ S, ∃ y : Fin m, ∀ w ∈ E.words, M'.run y w = M.run x w

/-- Explicit-map version of `Realizes`: the state map `f` is part of the
replacement data. -/
def RealizesMap {n : Nat} {I O : Type} (M : Mealy n I O) (E : Context I)
    (S : List (Fin n)) (m : Nat) (M' : Mealy m I O) (f : Fin n → Fin m) :
    Prop :=
  ∀ x ∈ S, ∀ w ∈ E.words, M'.run (f x) w = M.run x w

/-- Distinct residual classes on `S` (deduplicated finite-horizon behaviors). -/
def classes {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n)) :
    List (List (List O)) :=
  (S.map (fun x => behaviorOn M E x)).eraseDups

/-- Number of distinct residual classes on `S`. -/
abbrev classCount {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n)) : Nat :=
  (classes M E S).length

theorem exists_state_of_mem_classes {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    {b : List (List O)} (hb : b ∈ classes M E S) :
    ∃ x : Fin n, x ∈ S ∧ behaviorOn M E x = b := by
  unfold classes at hb
  rw [List.mem_eraseDups] at hb
  exact List.mem_map.mp hb

/-- Representative source state for each residual class. -/
noncomputable def classRep {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    (i : Fin (classCount M E S)) : Fin n :=
  Classical.choose (exists_state_of_mem_classes M E S
    (List.get_mem (classes M E S) i))

theorem classRep_mem_behavior {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    (i : Fin (classCount M E S)) :
    classRep M E S i ∈ S ∧
      behaviorOn M E (classRep M E S i) = (classes M E S).get i :=
  Classical.choose_spec (exists_state_of_mem_classes M E S
    (List.get_mem (classes M E S) i))

theorem exists_class_index {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n)) {x : Fin n}
    (hx : x ∈ S) :
    ∃ i : Fin (classCount M E S),
      behaviorOn M E x = (classes M E S).get i := by
  have hmem : behaviorOn M E x ∈ classes M E S := by
    unfold classes
    rw [List.mem_eraseDups]
    exact List.mem_map.mpr ⟨x, hx, rfl⟩
  rcases List.mem_iff_get.mp hmem with ⟨i, hi⟩
  exact ⟨i, hi.symm⟩

/-- Residual class index of a state in `S`. -/
noncomputable def classOf {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    (x : Fin n) (hx : x ∈ S) : Fin (classCount M E S) :=
  Classical.choose (exists_class_index M E S hx)

theorem classOf_spec {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    (x : Fin n) (hx : x ∈ S) :
    behaviorOn M E x = (classes M E S).get (classOf M E S x hx) :=
  Classical.choose_spec (exists_class_index M E S hx)

theorem classCount_le_stateCount {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n)) :
    classCount M E S ≤ S.length := by
  have hnodup : (classes M E S).Nodup :=
    ContextualProofs.list_nodup_eraseDups (S.map (fun x => behaviorOn M E x))
  have hsub : classes M E S ⊆ S.map (fun x => behaviorOn M E x) := by
    intro b hb
    unfold classes at hb
    exact List.mem_eraseDups.mp hb
  have h := List.Nodup.length_le_of_subset hnodup hsub
  rw [List.length_map] at h
  exact h

theorem quotient_step_exists {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    (hSclosed : TransitionClosed M S) (hEsuf : E.SuffixClosed)
    (i : Fin (classCount M E S)) (a : I) :
    ∃ j : Fin (classCount M E S),
      ∀ w : List I, a :: w ∈ E.words →
        M.run (classRep M E S j) w
          = M.run (M.step (classRep M E S i) a) w := by
  have hrep := classRep_mem_behavior M E S i
  have hz : M.step (classRep M E S i) a ∈ S :=
    hSclosed (classRep M E S i) hrep.1 a
  rcases exists_class_index M E S hz with ⟨j, hj⟩
  refine ⟨j, ?_⟩
  intro w hw
  have hwE : w ∈ E.words := hEsuf a w hw
  have hbeh : behaviorOn M E (M.step (classRep M E S i) a)
      = behaviorOn M E (classRep M E S j) := by
    rw [hj, ← (classRep_mem_behavior M E S j).2]
  have heq := (residualEq_iff_words M E
    (M.step (classRep M E S i) a) (classRep M E S j)).mp hbeh w hwE
  exact heq.symm

/-- Explicit residual quotient machine on `Fin (classCount M E S)`. -/
noncomputable def quotientMachine {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    (hSclosed : TransitionClosed M S) (hEsuf : E.SuffixClosed) :
    Mealy (classCount M E S) I O where
  step i a := Classical.choose
    (quotient_step_exists M E S hSclosed hEsuf i a)
  out i a := M.out (classRep M E S i) a

theorem quotientMachine_run_classOf {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    (hSclosed : TransitionClosed M S) (hEsuf : E.SuffixClosed)
    (x : Fin n) (hx : x ∈ S) :
    ∀ (w : List I), w ∈ E.words →
      (quotientMachine M E S hSclosed hEsuf).run (classOf M E S x hx) w
        = M.run x w := by
  let Q := quotientMachine M E S hSclosed hEsuf
  have hrun : ∀ (w : List I) (x : Fin n) (i : Fin (classCount M E S)),
      x ∈ S → behaviorOn M E x = (classes M E S).get i →
      w ∈ E.words → Q.run i w = M.run x w := by
    intro w
    induction w with
    | nil =>
      intro x i _ _ _
      rfl
    | cons a ws ih =>
      intro x i hx hbeh hw
      have hwtail : ws ∈ E.words := hEsuf a ws hw
      have hrep : behaviorOn M E (classRep M E S i)
          = (classes M E S).get i :=
        (classRep_mem_behavior M E S i).2
      have hxrep : behaviorOn M E x
          = behaviorOn M E (classRep M E S i) := by
        rw [hbeh, hrep]
      have hrunx := (residualEq_iff_words M E x
        (classRep M E S i)).mp hxrep (a :: ws) hw
      have hcons := (List.cons.injEq _ _ _ _).mp hrunx
      have hout : M.out x a = M.out (classRep M E S i) a := hcons.1
      have htail : M.run (M.step x a) ws
          = M.run (M.step (classRep M E S i) a) ws := hcons.2
      let j : Fin (classCount M E S) := Q.step i a
      have hj_spec : M.run (classRep M E S j) ws
          = M.run (M.step (classRep M E S i) a) ws :=
        Classical.choose_spec (quotient_step_exists M E S hSclosed hEsuf i a) ws hw
      have ihj := ih (classRep M E S j) j
        (classRep_mem_behavior M E S j).1
        (classRep_mem_behavior M E S j).2 hwtail
      change Q.out i a :: Q.run (Q.step i a) ws
        = M.out x a :: M.run (M.step x a) ws
      have houtQ : Q.out i a = M.out x a := by
        change M.out (classRep M E S i) a = M.out x a
        exact hout.symm
      rw [houtQ]
      congr 1
      calc
        Q.run (Q.step i a) ws = Q.run j ws := rfl
        _ = M.run (classRep M E S j) ws := ihj
        _ = M.run (M.step (classRep M E S i) a) ws := hj_spec
        _ = M.run (M.step x a) ws := htail.symm
  intro w hw
  exact hrun w x (classOf M E S x hx) hx (classOf_spec M E S x hx) hw

theorem quotientMachine_realizes {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n))
    (hSclosed : TransitionClosed M S) (hEsuf : E.SuffixClosed) :
    Realizes M E S (classCount M E S)
      (quotientMachine M E S hSclosed hEsuf) := by
  intro x hx
  refine ⟨classOf M E S x hx, ?_⟩
  intro w hw
  exact quotientMachine_run_classOf M E S hSclosed hEsuf x hx w hw

theorem realization_lower_bound {n : Nat} {I O : Type} [BEq O] [LawfulBEq O]
    (M : Mealy n I O) (E : Context I) (S : List (Fin n)) (m : Nat)
    (M' : Mealy m I O) (hreal : Realizes M E S m M') :
    classCount M E S ≤ m := by
  let k := classCount M E S
  let f : Fin k → Fin m := fun i =>
    Classical.choose (hreal (classRep M E S i)
      (classRep_mem_behavior M E S i).1)
  have hf_spec : ∀ i : Fin k, ∀ w ∈ E.words,
      M'.run (f i) w = M.run (classRep M E S i) w := fun i =>
    Classical.choose_spec (hreal (classRep M E S i)
      (classRep_mem_behavior M E S i).1)
  have hinj : Function.Injective f := by
    intro i j hij
    have hbeh : behaviorOn M E (classRep M E S i)
        = behaviorOn M E (classRep M E S j) := by
      unfold behaviorOn
      apply List.map_congr_left
      intro w hw
      calc
        M.run (classRep M E S i) w = M'.run (f i) w := (hf_spec i w hw).symm
        _ = M'.run (f j) w := by rw [hij]
        _ = M.run (classRep M E S j) w := hf_spec j w hw
    have hget : (classes M E S).get i = (classes M E S).get j := by
      rw [← (classRep_mem_behavior M E S i).2,
          ← (classRep_mem_behavior M E S j).2]
      exact hbeh
    have hval : i.val = j.val := by
      rw [List.get_eq_getElem, List.get_eq_getElem] at hget
      exact (List.Nodup.getElem_inj
        (ContextualProofs.list_nodup_eraseDups
          (S.map (fun x => behaviorOn M E x)))).mp hget
    exact Fin.ext hval
  exact ContextualProofs.fin_injective_le f hinj

/-- Retraction of a realization onto the quotient class set: an injection
`f : Fin k → Fin m` (with `0 < k`) induces a surjection `Fin m → Fin k`. -/
noncomputable def retractionOnto {k m : Nat} (hk : 0 < k) (f : Fin k → Fin m)
    (j : Fin m) : Fin k :=
  if h : ∃ i, f i = j then Classical.choose h else ⟨0, hk⟩

theorem realization_quotient_surjection {n : Nat} {I O : Type}
    [BEq O] [LawfulBEq O] (M : Mealy n I O) (E : Context I)
    (S : List (Fin n)) (m : Nat) (M' : Mealy m I O)
    (hreal : Realizes M E S m M') (hk : 0 < classCount M E S) :
    ∃ g : Fin m → Fin (classCount M E S), Function.Surjective g := by
  let k := classCount M E S
  let f : Fin k → Fin m := fun i =>
    Classical.choose (hreal (classRep M E S i)
      (classRep_mem_behavior M E S i).1)
  have hf_spec : ∀ i : Fin k, ∀ w ∈ E.words,
      M'.run (f i) w = M.run (classRep M E S i) w := fun i =>
    Classical.choose_spec (hreal (classRep M E S i)
      (classRep_mem_behavior M E S i).1)
  have hinj : Function.Injective f := by
    intro i j hij
    have hbeh : behaviorOn M E (classRep M E S i)
        = behaviorOn M E (classRep M E S j) := by
      unfold behaviorOn
      apply List.map_congr_left
      intro w hw
      calc
        M.run (classRep M E S i) w = M'.run (f i) w := (hf_spec i w hw).symm
        _ = M'.run (f j) w := by rw [hij]
        _ = M.run (classRep M E S j) w := hf_spec j w hw
    have hget : (classes M E S).get i = (classes M E S).get j := by
      rw [← (classRep_mem_behavior M E S i).2,
          ← (classRep_mem_behavior M E S j).2]
      exact hbeh
    have hval : i.val = j.val := by
      rw [List.get_eq_getElem, List.get_eq_getElem] at hget
      exact (List.Nodup.getElem_inj
        (ContextualProofs.list_nodup_eraseDups
          (S.map (fun x => behaviorOn M E x)))).mp hget
    exact Fin.ext hval
  refine ⟨retractionOnto hk f, ?_⟩
  intro i
  refine ⟨f i, ?_⟩
  unfold retractionOnto
  have h : ∃ i', f i' = f i := ⟨i, rfl⟩
  rw [dite_eq_left h]
  exact hinj (Classical.choose_spec h)

/-- Myhill-Nerode quotient minimality: the residual class count is attained
by `quotientMachine` and is a lower bound for every replacement. -/
theorem behavioral_quotient_minimal {n : Nat} {I O : Type}
    [BEq O] [LawfulBEq O] (M : Mealy n I O) (E : Context I)
    (S : List (Fin n)) (hSclosed : TransitionClosed M S)
    (hEsuf : E.SuffixClosed) :
    (∃ Q : Mealy (classCount M E S) I O,
        Realizes M E S (classCount M E S) Q) ∧
      ∀ (m : Nat) (M' : Mealy m I O),
        Realizes M E S m M' → classCount M E S ≤ m :=
  ⟨⟨quotientMachine M E S hSclosed hEsuf,
      quotientMachine_realizes M E S hSclosed hEsuf⟩,
   fun _ _ h => realization_lower_bound M E S _ _ h⟩

/-- Replacement invariance: any explicit replacement realizing the source
behavior agrees with the quotient behavior on the context. -/
theorem quotient_replacement_invariance {n : Nat} {I O : Type}
    [BEq O] [LawfulBEq O] (M : Mealy n I O) (E : Context I)
    (S : List (Fin n)) (hSclosed : TransitionClosed M S)
    (hEsuf : E.SuffixClosed) (m : Nat) (M' : Mealy m I O)
    (f : Fin n → Fin m) (hreal : RealizesMap M E S m M' f) :
    ∀ (x : Fin n) (hx : x ∈ S) (w : List I), w ∈ E.words →
      M'.run (f x) w
        = (quotientMachine M E S hSclosed hEsuf).run
            (classOf M E S x hx) w := by
  intro x hx w hw
  rw [quotientMachine_run_classOf M E S hSclosed hEsuf x hx w hw]
  exact hreal x hx w hw

/-- Behavior-preserving relabeling invariance of the residual class count. -/
theorem quotient_classCount_behaviorMap {n m : Nat} {I O : Type}
    [BEq O] [LawfulBEq O] (M : Mealy n I O) (N : Mealy m I O)
    (E : Context I) (S : List (Fin n)) (f : Fin n → Fin m)
    (hbeh : ∀ x ∈ S, ∀ w ∈ E.words, N.run (f x) w = M.run x w) :
    classCount M E S = classCount N E (S.map f) := by
  have hlist : S.map (fun x => behaviorOn M E x)
      = (S.map f).map (fun y => behaviorOn N E y) := by
    rw [List.map_map]
    apply List.map_congr_left
    intro x hx
    unfold behaviorOn
    apply List.map_congr_left
    intro w hw
    exact (hbeh x hx w hw).symm
  unfold classCount classes
  rw [hlist]

/-! ## Product and cascade composition -/

/-- Componentwise pairing of two output lists. -/
def zipPairs {α β : Type} : List α → List β → List (α × β)
  | [], _ => []
  | _, [] => []
  | a :: as, b :: bs => (a, b) :: zipPairs as bs

/-- Parallel product of two transducers on the shared input alphabet.  The
state pair `(x, y)` is encoded as `x.val * m + y.val` in `Fin (n * m)`. -/
def productMachine {n m : Nat} {I O1 O2 : Type} (_hn : 0 < n) (hm : 0 < m)
    (M : Mealy n I O1) (N : Mealy m I O2) :
    Mealy (n * m) I (O1 × O2) where
  step q a :=
    let x : Fin n := Round7.decodePhase (T := n) (Q := m) hm q
    let y : Fin m := Round7.decodeLocal (T := n) (Q := m) hm q
    Round7.encodePair (M.step x a) (N.step y a)
  out q a :=
    let x : Fin n := Round7.decodePhase (T := n) (Q := m) hm q
    let y : Fin m := Round7.decodeLocal (T := n) (Q := m) hm q
    (M.out x a, N.out y a)

theorem product_run_zip {n m : Nat} {I O1 O2 : Type}
    (hn : 0 < n) (hm : 0 < m)
    (M : Mealy n I O1) (N : Mealy m I O2)
    (x : Fin n) (y : Fin m) (w : List I) :
    (productMachine hn hm M N).run (Round7.encodePair x y) w
      = zipPairs (M.run x w) (N.run y w) := by
  induction w generalizing x y with
  | nil => rfl
  | cons a ws ih =>
      have hout : (productMachine hn hm M N).out
            (Round7.encodePair x y) a = (M.out x a, N.out y a) := by
        simp [productMachine, Round7.decodePhase_encodePair,
          Round7.decodeLocal_encodePair]
      have hstep : (productMachine hn hm M N).step
            (Round7.encodePair x y) a
          = Round7.encodePair (M.step x a) (N.step y a) := by
        simp [productMachine, Round7.decodePhase_encodePair,
          Round7.decodeLocal_encodePair]
      simp only [Mealy.run, hout, hstep, zipPairs]
      rw [ih (M.step x a) (N.step y a)]

/-- Serial cascade: `A` outputs over `Mid`, then `B` consumes `Mid` and emits
over `O`.  The state pair `(state_A, state_B)` is encoded in `Fin (n * m)`. -/
def cascadeMachine {n m : Nat} {I Mid O : Type} (_hn : 0 < n) (hm : 0 < m)
    (A : Mealy n I Mid) (B : Mealy m Mid O) :
    Mealy (n * m) I O where
  step q a :=
    let x : Fin n := Round7.decodePhase (T := n) (Q := m) hm q
    let y : Fin m := Round7.decodeLocal (T := n) (Q := m) hm q
    let mid : Mid := A.out x a
    Round7.encodePair (A.step x a) (B.step y mid)
  out q a :=
    let x : Fin n := Round7.decodePhase (T := n) (Q := m) hm q
    let y : Fin m := Round7.decodeLocal (T := n) (Q := m) hm q
    B.out y (A.out x a)

theorem cascade_run {n m : Nat} {I Mid O : Type}
    (hn : 0 < n) (hm : 0 < m)
    (A : Mealy n I Mid) (B : Mealy m Mid O)
    (x : Fin n) (y : Fin m) (w : List I) :
    (cascadeMachine hn hm A B).run (Round7.encodePair x y) w
      = B.run y (A.run x w) := by
  induction w generalizing x y with
  | nil => rfl
  | cons a ws ih =>
      have hout : (cascadeMachine hn hm A B).out
            (Round7.encodePair x y) a = B.out y (A.out x a) := by
        simp [cascadeMachine, Round7.decodePhase_encodePair,
          Round7.decodeLocal_encodePair]
      have hstep : (cascadeMachine hn hm A B).step
            (Round7.encodePair x y) a
          = Round7.encodePair (A.step x a) (B.step y (A.out x a)) := by
        simp [cascadeMachine, Round7.decodePhase_encodePair,
          Round7.decodeLocal_encodePair]
      simp only [Mealy.run, hout, hstep]
      rw [ih (A.step x a) (B.step y (A.out x a))]

/-- State list of the parallel product from two declared state lists. -/
def productStateList {n m : Nat} (S1 : List (Fin n)) (S2 : List (Fin m)) :
    List (Fin (n * m)) :=
  S1.flatMap (fun x => S2.map (fun y => Round7.encodePair x y))

theorem product_component_class_exists {n m : Nat} {I O1 O2 : Type}
    [BEq O1] [LawfulBEq O1] [BEq O2] [LawfulBEq O2]
    (hn : 0 < n) (hm : 0 < m)
    (M : Mealy n I O1) (N : Mealy m I O2)
    (E : Context I) (S1 : List (Fin n)) (S2 : List (Fin m))
    (i : Fin (classCount (productMachine hn hm M N) E
      (productStateList S1 S2))) :
    ∃ (a : Fin (classCount M E S1)) (b : Fin (classCount N E S2)),
      behaviorOn (productMachine hn hm M N) E
          (classRep (productMachine hn hm M N) E
            (productStateList S1 S2) i)
        = behaviorOn (productMachine hn hm M N) E
            (Round7.encodePair (classRep M E S1 a) (classRep N E S2 b)) := by
  let P := productMachine hn hm M N
  let Sprod := productStateList S1 S2
  let q := classRep P E Sprod i
  have hmem : q ∈ Sprod := (classRep_mem_behavior P E Sprod i).1
  change q ∈ productStateList S1 S2 at hmem
  unfold productStateList at hmem
  rw [List.mem_flatMap] at hmem
  rcases hmem with ⟨x, hx, hmap⟩
  rcases List.mem_map.mp hmap with ⟨y, hy, hxy⟩
  let a : Fin (classCount M E S1) := classOf M E S1 x hx
  let b : Fin (classCount N E S2) := classOf N E S2 y hy
  have hMbeh : behaviorOn M E x = behaviorOn M E (classRep M E S1 a) := by
    calc
      behaviorOn M E x = (classes M E S1).get a := classOf_spec M E S1 x hx
      _ = behaviorOn M E (classRep M E S1 a) :=
            (classRep_mem_behavior M E S1 a).2.symm
  have hNbeh : behaviorOn N E y = behaviorOn N E (classRep N E S2 b) := by
    calc
      behaviorOn N E y = (classes N E S2).get b := classOf_spec N E S2 y hy
      _ = behaviorOn N E (classRep N E S2 b) :=
            (classRep_mem_behavior N E S2 b).2.symm
  have hprod : behaviorOn P E (Round7.encodePair x y)
      = behaviorOn P E
          (Round7.encodePair (classRep M E S1 a) (classRep N E S2 b)) := by
    unfold behaviorOn
    apply List.map_congr_left
    intro w hw
    rw [product_run_zip hn hm M N x y w,
        product_run_zip hn hm M N (classRep M E S1 a) (classRep N E S2 b) w]
    have hMrun : M.run x w = M.run (classRep M E S1 a) w :=
      (List.map_inj_left.mp hMbeh) w hw
    have hNrun : N.run y w = N.run (classRep N E S2 b) w :=
      (List.map_inj_left.mp hNbeh) w hw
    rw [hMrun, hNrun]
  refine ⟨a, b, ?_⟩
  change behaviorOn P E q = behaviorOn P E
    (Round7.encodePair (classRep M E S1 a) (classRep N E S2 b))
  rw [show q = Round7.encodePair x y from hxy.symm]
  exact hprod

/-- State-count submultiplicativity for parallel product: the number of
residual classes of the product is at most the product of the component
residual class counts. -/
theorem product_classCount_le_mul {n m : Nat} {I O1 O2 : Type}
    [BEq O1] [LawfulBEq O1] [BEq O2] [LawfulBEq O2]
    (hn : 0 < n) (hm : 0 < m)
    (M : Mealy n I O1) (N : Mealy m I O2)
    (E : Context I) (S1 : List (Fin n)) (S2 : List (Fin m)) :
    classCount (productMachine hn hm M N) E (productStateList S1 S2) ≤
      classCount M E S1 * classCount N E S2 := by
  let P := productMachine hn hm M N
  let Sprod := productStateList S1 S2
  let kP := classCount P E Sprod
  let k1 := classCount M E S1
  let k2 := classCount N E S2
  have hcoord : ∀ i : Fin kP,
      ∃ (a : Fin k1) (b : Fin k2),
        behaviorOn P E (classRep P E Sprod i)
          = behaviorOn P E
              (Round7.encodePair (classRep M E S1 a)
                (classRep N E S2 b)) := fun i =>
    product_component_class_exists hn hm M N E S1 S2 i
  let aOf : Fin kP → Fin k1 := fun i => Classical.choose (hcoord i)
  let bOf : Fin kP → Fin k2 := fun i =>
    Classical.choose (Classical.choose_spec (hcoord i))
  have hcoord_spec : ∀ i : Fin kP,
      behaviorOn P E (classRep P E Sprod i)
        = behaviorOn P E
            (Round7.encodePair (classRep M E S1 (aOf i))
              (classRep N E S2 (bOf i))) := fun i =>
    Classical.choose_spec (Classical.choose_spec (hcoord i))
  let f : Fin kP → Fin (k1 * k2) := fun i =>
    Round7.encodePair (aOf i) (bOf i)
  have hinj : Function.Injective f := by
    intro i j hij
    have hk2pos : 0 < k2 :=
      Nat.lt_of_le_of_lt (Nat.zero_le (bOf i).val) (bOf i).isLt
    have ha : aOf i = aOf j := by
      have h := congrArg
        (Round7.decodePhase (T := k1) (Q := k2) hk2pos) hij
      simpa [f, Round7.decodePhase_encodePair] using h
    have hb : bOf i = bOf j := by
      have h := congrArg
        (Round7.decodeLocal (T := k1) (Q := k2) hk2pos) hij
      simpa [f, Round7.decodeLocal_encodePair] using h
    have hbeh : behaviorOn P E (classRep P E Sprod i)
        = behaviorOn P E (classRep P E Sprod j) := by
      rw [hcoord_spec i, hcoord_spec j, ha, hb]
    have hget : (classes P E Sprod).get i = (classes P E Sprod).get j := by
      rw [← (classRep_mem_behavior P E Sprod i).2,
          ← (classRep_mem_behavior P E Sprod j).2]
      exact hbeh
    have hval : i.val = j.val := by
      rw [List.get_eq_getElem, List.get_eq_getElem] at hget
      exact (List.Nodup.getElem_inj
        (ContextualProofs.list_nodup_eraseDups
          (Sprod.map (fun q => behaviorOn P E q)))).mp hget
    exact Fin.ext hval
  exact ContextualProofs.fin_injective_le f hinj

/-- Persistent-bit subadditivity under state-space product/cascade: the
`Round7.ceilLog2` cost of `n * m` states is at most the sum of component
costs for nonempty component state spaces. -/
theorem composition_bits_subadditive {n m : Nat} (hn : 0 < n) (hm : 0 < m) :
    Round7.ceilLog2 (n * m) ≤ Round7.ceilLog2 n + Round7.ceilLog2 m :=
  Round7.ceilLog2_mul_le hn hm

/-! ## Time-shift invariance and time-blocking output stack -/

/-- State reached after consuming a word from a start state. -/
def stepsWord {n : Nat} {I O : Type} (M : Mealy n I O) (x : Fin n) :
    List I → Fin n
  | [] => x
  | a :: w => stepsWord M (M.step x a) w

theorem run_append {n : Nat} {I O : Type} (M : Mealy n I O) (x : Fin n)
    (pre suf : List I) :
    M.run x (pre ++ suf)
      = M.run x pre ++ M.run (stepsWord M x pre) suf := by
  induction pre generalizing x with
  | nil => rfl
  | cons a pre ih =>
      simp only [List.cons_append, Mealy.run]
      rw [ih (M.step x a)]
      rfl

/-- Finite-horizon equivalence of two states at horizon `h`. -/
def BehEqBounded {n : Nat} {I O : Type} (M : Mealy n I O) (x y : Fin n)
    (h : Nat) : Prop :=
  ∀ w : List I, w.length ≤ h → M.run x w = M.run y w

/-- Time-shift invariance: finite-horizon equivalence at horizon `h` descends
to the shifted states after any prefix of length at most `h`, with residual
horizon `h - pre.length`. -/
theorem timeShift_behavior_horizon {n : Nat} {I O : Type} (M : Mealy n I O)
    {x y : Fin n} {h : Nat} (hbeh : BehEqBounded M x y h)
    (pre : List I) (hlen : pre.length ≤ h) :
    BehEqBounded M (stepsWord M x pre) (stepsWord M y pre)
      (h - pre.length) := by
  intro suf hsuf
  have hfull_len : (pre ++ suf).length ≤ h := by
    simp only [List.length_append]
    omega
  have hfull : M.run x (pre ++ suf) = M.run y (pre ++ suf) :=
    hbeh (pre ++ suf) hfull_len
  rw [run_append, run_append] at hfull
  have hpre : M.run x pre = M.run y pre := hbeh pre hlen
  rw [hpre] at hfull
  exact List.append_cancel_left hfull

/-- Time-blocking transducer: a state transition consumes a whole input block
and emits the whole output stack of that block. -/
def wordMachine {n : Nat} {I O : Type} (M : Mealy n I O) :
    Mealy n (List I) (List O) where
  step x block := stepsWord M x block
  out x block := M.run x block

/-- Time-blocking output-stack relation: running the block machine on a list
of blocks and flattening the stacked outputs equals running the original
transducer on the concatenated input word. -/
theorem timeBlocking_outputStack {n : Nat} {I O : Type} (M : Mealy n I O)
    (x : Fin n) (blocks : List (List I)) :
    M.run x blocks.flatten
      = ((wordMachine M).run x blocks).flatten := by
  induction blocks generalizing x with
  | nil => rfl
  | cons b bs ih =>
      simp only [List.flatten_cons]
      rw [run_append]
      simp only [Mealy.run, wordMachine]
      rw [ih (stepsWord M x b)]
      rfl

/-! ## Identifiability negative witnesses -/

/-- Constant-output machine with `n` states, all self-looping and emitting
the fixed Boolean `b`. -/
def constantMachine (n : Nat) (b : Bool) : Mealy n Unit Bool where
  step x _ := x
  out _ _ := b

theorem constantMachine_run {n : Nat} (b : Bool) (x : Fin n)
    (w : List Unit) :
    (constantMachine n b).run x w = List.replicate w.length b := by
  induction w generalizing x with
  | nil => rfl
  | cons a ws ih =>
      change b :: (constantMachine n b).run x ws
        = b :: List.replicate ws.length b
      rw [ih x]

/-- Behavioral equality between initialized machines with possibly different
state counts. -/
def BehEqFrom {n m : Nat} {I O : Type} (M : Mealy n I O) (x : Fin n)
    (N : Mealy m I O) (y : Fin m) : Prop :=
  ∀ w : List I, M.run x w = N.run y w

/-- Identifiability negative: a one-state and a two-state machine are
behaviorally identical from their initial states, and the two-state machine
has two distinct internal states with identical behavior.  Internal state
count and state identity are therefore not identifiable from behavior alone. -/
theorem identifiability_negative :
    (∃ (x₁ : Fin 1) (x₂ : Fin 2),
        BehEqFrom (constantMachine 1 true) x₁
          (constantMachine 2 true) x₂) ∧
      (∃ (x y : Fin 2), x ≠ y ∧
        BehEq (constantMachine 2 true) x y) ∧
      (1 : Nat) ≠ 2 := by
  refine ⟨⟨⟨0, by decide⟩, ⟨0, by decide⟩, ?_⟩,
    ⟨⟨0, by decide⟩, ⟨1, by decide⟩, by decide, ?_⟩, by decide⟩
  · intro w
    rw [constantMachine_run, constantMachine_run]
  · intro w
    rw [constantMachine_run, constantMachine_run]

end Round9
end ContextualProofs
