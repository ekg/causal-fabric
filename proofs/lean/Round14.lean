import Contextual

/-!
# Round-14 Lean core: organizational closure, self-maintenance, repair and reproduction

Mathlib-free Lean 4.37.1 core for Round-14 lemmas supporting the programme of
automatic discovery and exact certification of self-maintaining organizations
in classical cellular-automaton spacetime.  The file keeps three closure
notions explicitly separate:

* **algebraic closure** is a finite inflationary species-set closure operator
  `Phi : (Fin n → Bool) → (Fin n → Bool)` with finite cardinality bounds,
  fixed-point stabilization and a strict-growth obstruction;
* **dynamical realizability** is represented by explicit finite predicates and
  concrete finite countermodels, with implication and non-implication theorems
  separating algebraic fixed points from a realization predicate;
* **organizational closure / self-maintenance** is a declared finite predicate
  `Maintains P step pert x := Persistent P step x ∧ Recovers P step pert x`,
  with closure/absorbing-set characterization and a finite countermodel in
  which a realized persistent trajectory is not maintained under perturbation.

Additional formalized blocks cover finite perturbation/repair operators
(reachability, a repairable-region invariance obstruction and a cardinality
obstruction), translation/phase gauge equivariance of finite Boolean words,
reproduction/copying/heredity composition and non-viability obstructions, and
canonical local-table/ECA agreement for Rule 54.

Canonical conventions (as in `ROUND14_BRIEF.md`):

* ECA rule bit: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` for left, centre
  and right neighbourhood bits `(l,c,h)`; `R in 0..255`.
* Finite state spaces are `Fin n → Bool` (an `n`-species or `n`-cell Boolean
  universe) or exact finite lists; ring/line boundary conventions are declared
  per definition and no asymptotic or unbounded claim is made.
* All evidence in this file is exact Boolean/integer/list arithmetic; no
  floating point, no Mathlib, no `sorry`, no `admit`.
-/

namespace ContextualProofs
namespace Round14

/-! ## Finite closure operators: iterates, cardinality and growth bounds -/

/-- `k`-fold iteration of a self-map. -/
def iterateMap {α : Type} (F : α → α) : Nat → α → α
  | 0, x => x
  | k + 1, x => F (iterateMap F k x)

/-- Finite Boolean universes: species sets over a declared `n`-species universe. -/
abbrev SpeciesSet (n : Nat) := Fin n → Bool

/-- Species-set inclusion (pointwise implication). -/
def leSet {n : Nat} (S T : SpeciesSet n) : Prop :=
  ∀ i : Fin n, S i = true → T i = true

/-- Cardinality of a finite species set: number of present species. -/
def cardSet {n : Nat} (S : SpeciesSet n) : Nat :=
  List.countP (fun i : Fin n => S i) (List.finRange n)

/-- A closure operator is inflationary when it retains every present species. -/
def Inflationary {n : Nat} (Phi : SpeciesSet n → SpeciesSet n) : Prop :=
  ∀ S : SpeciesSet n, leSet S (Phi S)

/-- A closure operator is monotone under species-set inclusion. -/
def Monotone {n : Nat} (Phi : SpeciesSet n → SpeciesSet n) : Prop :=
  ∀ S T : SpeciesSet n, leSet S T → leSet (Phi S) (Phi T)

private theorem countP_le_length {α : Type} (p : α → Bool) :
    ∀ l : List α, List.countP p l ≤ l.length
  | [] => by simp
  | a :: l => by
      simp only [List.countP_cons, List.length_cons]
      have ih := countP_le_length p l
      cases p a <;> simp <;> omega

private theorem countP_mono {α : Type} (l : List α) (p q : α → Bool)
    (hle : ∀ x, x ∈ l → p x = true → q x = true) :
    List.countP p l ≤ List.countP q l := by
  induction l with
  | nil => simp
  | cons a rest ih =>
      have ih' := ih (fun y hy => hle y (by simp [hy]))
      have ha : p a = true → q a = true := fun hp => hle a (by simp) hp
      simp only [List.countP_cons]
      cases hpa : p a with
      | false => cases q a <;> simp <;> omega
      | true => have hqa := ha hpa; simp [hqa]; omega

private theorem countP_lt_of_le_of_witness {α : Type} (l : List α) (p q : α → Bool)
    (hle : ∀ x, x ∈ l → p x = true → q x = true)
    (hw : ∃ x, x ∈ l ∧ p x = false ∧ q x = true) :
    List.countP p l < List.countP q l := by
  induction l with
  | nil => obtain ⟨x, hx, _⟩ := hw; simp at hx
  | cons a rest ih =>
      obtain ⟨x, hx, hpx, hqx⟩ := hw
      rcases List.mem_cons.mp hx with rfl | hxrest
      · have hmono := countP_mono rest p q (fun y hy => hle y (by simp [hy]))
        simp only [List.countP_cons, hpx, hqx]
        simp
        omega
      · have ih' := ih (fun y hy => hle y (by simp [hy])) ⟨x, hxrest, hpx, hqx⟩
        have ha : p a = true → q a = true := fun hp => hle a (by simp) hp
        simp only [List.countP_cons]
        cases hpa : p a with
        | false => cases q a <;> simp <;> omega
        | true => have hqa := ha hpa; simp [hqa]; omega

private theorem leSet_refl {n : Nat} (S : SpeciesSet n) : leSet S S :=
  fun _ h => h

private theorem leSet_trans {n : Nat} {S T U : SpeciesSet n}
    (hST : leSet S T) (hTU : leSet T U) : leSet S U :=
  fun i hi => hTU i (hST i hi)

/-- Pointwise operator comparison propagates through all iterates when the
comparison target operator is monotone. -/
theorem iterateMap_monotone {n : Nat} {F : SpeciesSet n → SpeciesSet n}
    (hF : Monotone F) (S T : SpeciesSet n) (hST : leSet S T) :
    ∀ k, leSet (iterateMap F k S) (iterateMap F k T) := by
  intro k
  induction k with
  | zero => exact hST
  | succ k ih => exact hF _ _ ih

/-- Inflationarity retains the initial species set through every closure round:
`S ⊆ Phi^k(S)` for every `k`. -/
theorem closure_iterate_prefix {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    ∀ k, leSet S (iterateMap Phi k S) := by
  intro k
  induction k with
  | zero => intro i hi; exact hi
  | succ k ih =>
      intro i hi
      exact hinfl (iterateMap Phi k S) i (ih i hi)

/-- Consecutive closure rounds grow monotonically:
`Phi^k(S) ⊆ Phi^{k+1}(S)`. -/
theorem closure_iterate_step {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) (k : Nat) :
    leSet (iterateMap Phi k S) (iterateMap Phi (k + 1) S) := by
  intro i hi
  exact hinfl (iterateMap Phi k S) i hi

/-- An inflationary closure operator is at a fixed point exactly when it adds
no genuinely new species. -/
theorem closure_fixed_iff_no_new {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    Phi S = S ↔ ¬ ∃ i : Fin n, S i = false ∧ Phi S i = true := by
  constructor
  · rintro h ⟨i, hS, hPhi⟩
    rw [h] at hPhi
    rw [hS] at hPhi
    exact absurd hPhi (by decide)
  · intro hno
    funext i
    cases hSi : S i with
    | true =>
        have hPhi : Phi S i = true := hinfl S i hSi
        exact hPhi
    | false =>
        cases hPhi : Phi S i with
        | false => rfl
        | true =>
            exact absurd ⟨i, hSi, hPhi⟩ hno

/-- A species set contains at most `n` species in the `n`-species universe. -/
theorem cardSet_le_universe {n : Nat} (S : SpeciesSet n) : cardSet S ≤ n := by
  unfold cardSet
  have h := countP_le_length (fun i : Fin n => S i) (List.finRange n)
  rw [List.length_finRange] at h
  exact h

/-- A genuinely new species strictly increases the species-set cardinality. -/
theorem new_species_card_lt {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) (hne : Phi S ≠ S) :
    cardSet S < cardSet (Phi S) := by
  have hnot : ¬ ¬ ∃ i : Fin n, S i = false ∧ Phi S i = true := by
    rw [← closure_fixed_iff_no_new hinfl S]
    exact hne
  have hex : ∃ i : Fin n, S i = false ∧ Phi S i = true := Classical.byContradiction hnot
  obtain ⟨i, hSi, hPhi⟩ := hex
  unfold cardSet
  apply countP_lt_of_le_of_witness (List.finRange n) (fun j : Fin n => S j)
    (fun j : Fin n => Phi S j)
  · intro j _ hj
    exact hinfl S j hj
  · exact ⟨i, List.mem_finRange i, hSi, hPhi⟩

private theorem new_species_rounds_card_bound {n : Nat}
    {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    ∀ m, (∀ j, j < m → Phi (iterateMap Phi j S) ≠ iterateMap Phi j S) →
      cardSet S + m ≤ cardSet (iterateMap Phi m S) := by
  intro m
  induction m with
  | zero =>
      intro _
      simp [iterateMap]
  | succ m ih =>
      intro h
      have hprev := ih (fun j hj => h j (Nat.lt_succ_of_lt hj))
      have hne := h m (Nat.lt_succ_self m)
      have hlt := new_species_card_lt hinfl (iterateMap Phi m S) hne
      have hstep : iterateMap Phi (m + 1) S = Phi (iterateMap Phi m S) := rfl
      rw [hstep]
      omega

private theorem new_species_rounds_le {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) (m : Nat)
    (h : ∀ j, j < m → Phi (iterateMap Phi j S) ≠ iterateMap Phi j S) :
    m ≤ n := by
  have h1 := new_species_rounds_card_bound hinfl S m h
  have h2 := cardSet_le_universe (iterateMap Phi m S)
  omega

private theorem iterateMap_eq_of_fixed {α : Type} (F : α → α) {x : α}
    (h : F x = x) : ∀ d, iterateMap F d x = x := by
  intro d
  induction d with
  | zero => rfl
  | succ d ih =>
      simp only [iterateMap]
      rw [ih, h]

private theorem iterateMap_fixed_of_fixed_below {α : Type} (F : α → α) (S : α)
    {j n : Nat} (hjn : j ≤ n) (hfix : F (iterateMap F j S) = iterateMap F j S) :
    F (iterateMap F n S) = iterateMap F n S := by
  have hdecomp : n = j + (n - j) := by omega
  rw [hdecomp]
  have hiter : iterateMap F (j + (n - j)) S = iterateMap F j S := by
    induction (n - j) with
    | zero => simp
    | succ d ih =>
        rw [Nat.add_succ]
        simp only [iterateMap]
        rw [ih, hfix]
  rw [hiter]
  exact hfix

/-- Finite closure fixed point: an inflationary closure operator on an
`n`-species universe reaches a fixed point by round `n`. -/
theorem finite_closure_fixed {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    Phi (iterateMap Phi n S) = iterateMap Phi n S := by
  by_cases hfix : Phi (iterateMap Phi n S) = iterateMap Phi n S
  · exact hfix
  · exfalso
    have hall : ∀ j, j < n + 1 → Phi (iterateMap Phi j S) ≠ iterateMap Phi j S := by
      intro j hj
      by_cases hjn : j = n
      · subst j; exact hfix
      · by_cases hjeq : Phi (iterateMap Phi j S) = iterateMap Phi j S
        · have hle : j ≤ n := by omega
          have hfixn := iterateMap_fixed_of_fixed_below Phi S hle hjeq
          exact absurd hfixn hfix
        · exact hjeq
    have hbound := new_species_rounds_le hinfl S (n + 1) hall
    omega

/-- Strictly increasing natural rank grows at least linearly from its initial
value (`r k ≥ r 0 + k`). -/
theorem strict_growth_ge (r : Nat → Nat) (h : ∀ k, r k < r (k + 1)) :
    ∀ k, r 0 + k ≤ r k := by
  intro k
  induction k with
  | zero => omega
  | succ k ih =>
      have hk := h k
      omega

/-- Growth obstruction: a rank sequence that strictly grows at every round
cannot stay below any finite cap `W` forever. -/
theorem no_strict_growth_under_cap (W : Nat) (r : Nat → Nat)
    (h : ∀ k, r k < r (k + 1)) :
    ¬ (∀ k, r k ≤ W) := by
  intro hcap
  have hge := strict_growth_ge r h (W + 1)
  have hc := hcap (W + 1)
  omega

/-! ## Finite separation of algebraic closure and dynamical realization -/

/-- Pointwise Boolean equality over a finite list of indices. -/
private def allEqList {α : Type} (l : List α) (S T : α → Bool) : Bool :=
  match l with
  | [] => true
  | a :: rest => (S a == T a) && allEqList rest S T

private theorem allEqList_eq_true_iff {α : Type} (l : List α) (S T : α → Bool) :
    allEqList l S T = true ↔ ∀ a ∈ l, S a = T a := by
  induction l with
  | nil => simp [allEqList]
  | cons a rest ih =>
      simp only [allEqList, Bool.and_eq_true, beq_iff_eq, ih]
      constructor
      · rintro ⟨h1, h2⟩ b hb
        rcases List.mem_cons.mp hb with rfl | hbr
        · exact h1
        · exact h2 b hbr
      · intro h
        exact ⟨h a (by simp), fun b hb => h b (by simp [hb])⟩

/-- Exact Boolean equality of two finite species sets. -/
def setEqBool {n : Nat} (S T : SpeciesSet n) : Bool :=
  allEqList (List.finRange n) S T

/-- Boolean-set equality holds exactly when the two species sets agree
pointwise. -/
private theorem setEqBool_eq_true_iff {n : Nat} (S T : SpeciesSet n) :
    setEqBool S T = true ↔ S = T := by
  unfold setEqBool
  rw [allEqList_eq_true_iff]
  constructor
  · intro h
    funext i
    exact h i (List.mem_finRange i)
  · intro h i _
    exact congrFun h i

/-- Concrete finite algebraic closure operator on two species: species `1` is
produced whenever species `0` is present. -/
def algStep2 (S : SpeciesSet 2) : SpeciesSet 2 :=
  fun i => S i || (decide (i = 1) && S 0)

/-- The concrete two-species algebraic operator is inflationary. -/
theorem algStep2_inflationary : Inflationary algStep2 := by
  intro S i hi
  unfold algStep2
  simp [hi]

/-- The concrete two-species algebraic operator is monotone. -/
theorem algStep2_monotone : Monotone algStep2 := by
  intro S T hST i hi
  unfold algStep2 at hi ⊢
  simp only [Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq] at hi ⊢
  rcases hi with hSi | ⟨hi1, hS0⟩
  · exact Or.inl (hST i hSi)
  · exact Or.inr ⟨hi1, hST 0 hS0⟩

/-- Boolean predicate: `S` is an algebraic fixed point of `algStep2`. -/
def algClosed2 (S : SpeciesSet 2) : Bool := setEqBool (algStep2 S) S

/-- The algebraic fixed-point predicate agrees with operator fixedness. -/
private theorem algClosed2_iff (S : SpeciesSet 2) :
    algClosed2 S = true ↔ algStep2 S = S := by
  unfold algClosed2
  exact setEqBool_eq_true_iff _ _

/-- Concrete finite realization predicate: species `0` is spatially realized. -/
def realized2 (S : SpeciesSet 2) : Bool := S 0

/-- Realization does not imply algebraic closure: the finite model
`S = {0}` is realized (`realized2 S = true`) but `algStep2 S = {0,1} ≠ S`. -/
theorem realized_not_algClosed :
    ∃ S : SpeciesSet 2, realized2 S = true ∧ algClosed2 S = false := by
  refine ⟨fun i => decide (i = 0), ?_, ?_⟩
  · simp [realized2]
  · rw [Bool.eq_false_iff]
    intro h
    rw [algClosed2_iff] at h
    have h1 := congrFun h 1
    simp [algStep2] at h1

/-- Algebraic closure does not imply realization: the finite model
`S = {1}` is an algebraic fixed point but is not realized. -/
theorem algClosed_not_realized :
    ∃ S : SpeciesSet 2, algClosed2 S = true ∧ realized2 S = false := by
  refine ⟨fun i => decide (i = 1), ?_, ?_⟩
  · rw [algClosed2_iff]
    funext i
    unfold algStep2
    by_cases hi : i = 1
    · subst hi
      simp
    · have h0 : i = 0 := by
        have hlt := i.isLt
        have hne : i.val ≠ 1 := by
          intro hv
          exact hi (Fin.ext hv)
        omega
      subst h0
      simp [hi]
  · simp [realized2]

/-- Algebraic closure and realization are simultaneously consistent: the
finite model `S = {0,1}` is both algebraically closed and realized. -/
theorem algClosed_and_realized_consistent :
    ∃ S : SpeciesSet 2, algClosed2 S = true ∧ realized2 S = true := by
  refine ⟨fun _ => true, ?_, ?_⟩
  · rw [algClosed2_iff]
    funext i
    unfold algStep2
    simp
  · simp [realized2]

/-- Algebraic closure and realization are not equivalent predicates on the
declared finite model. -/
theorem algClosed_not_equivalent_realized :
    ¬ (∀ S : SpeciesSet 2, algClosed2 S = realized2 S) := by
  intro h
  obtain ⟨S, hR, hA⟩ := realized_not_algClosed
  have heq := h S
  rw [hR, hA] at heq
  exact absurd heq (by decide)

/-! ## Self-maintenance predicates, logical relations and absorbing sets -/

/-- Persistence: the declared predicate `P` holds at every horizon along the
unperturbed trajectory from `x`. -/
def Persistent {α : Type} (P : α → Bool) (step : α → α) (x : α) : Prop :=
  ∀ t : Nat, P (iterateMap step t x) = true

/-- Recovery: after the declared perturbation `pert`, some horizon reaches a
state satisfying `P`. -/
def Recovers {α : Type} (P : α → Bool) (step pert : α → α) (x : α) : Prop :=
  ∃ t : Nat, P (iterateMap step t (pert x)) = true

/-- Self-maintenance is the declared conjunction of persistence and recovery
from the declared perturbation. -/
def Maintains {α : Type} (P : α → Bool) (step pert : α → α) (x : α) : Prop :=
  Persistent P step x ∧ Recovers P step pert x

/-- A set/predicate `P` is closed (absorbing) under `step` when every `P`-state
steps to a `P`-state. -/
def ClosedUnder {α : Type} (step : α → α) (P : α → Bool) : Prop :=
  ∀ x : α, P x = true → P (step x) = true

private theorem iterateMap_of_id {α : Type} (step : α → α)
    (hid : ∀ x : α, step x = x) (t : Nat) (x : α) :
    iterateMap step t x = x := by
  induction t with
  | zero => rfl
  | succ k ih =>
      simp only [iterateMap]
      rw [hid (iterateMap step k x), ih]

/-- Self-maintenance requires persistence: `Maintains → Persistent`. -/
theorem maintenance_requires_persistence {α : Type} (P : α → Bool)
    (step pert : α → α) (x : α) (h : Maintains P step pert x) :
    Persistent P step x := h.1

/-- Self-maintenance requires recovery: `Maintains → Recovers`. -/
theorem maintenance_requires_recovery {α : Type} (P : α → Bool)
    (step pert : α → α) (x : α) (h : Maintains P step pert x) :
    Recovers P step pert x := h.2

/-- A closed/absorbing set supports persistence at every horizon. -/
theorem closedUnder_implies_persistent {α : Type} (step : α → α) (P : α → Bool)
    (hclosed : ClosedUnder step P) (x : α) (hx : P x = true) :
    Persistent P step x := by
  intro t
  induction t with
  | zero => exact hx
  | succ k ih =>
      simp only [iterateMap]
      exact hclosed _ ih

/-- `P` is closed under `step` iff every `P`-state is persistent. -/
theorem persistent_all_iff_closedUnder {α : Type} (step : α → α) (P : α → Bool) :
    (∀ x : α, P x = true → Persistent P step x) ↔ ClosedUnder step P := by
  constructor
  · intro h x hx
    have h1 := h x hx 1
    simpa [iterateMap] using h1
  · intro hclosed x hx
    exact closedUnder_implies_persistent step P hclosed x hx

/-- `P` is closed under `step` iff it is invariant under every iterate of
`step`. -/
theorem closedUnder_iff_iterate {α : Type} (step : α → α) (P : α → Bool) :
    ClosedUnder step P ↔
      ∀ (t : Nat) (x : α), P x = true → P (iterateMap step t x) = true := by
  constructor
  · intro hclosed t x hx
    exact closedUnder_implies_persistent step P hclosed x hx t
  · intro h x hx
    have h1 := h 1 x hx
    simpa [iterateMap] using h1

/-- Maintenance is monotone in the declared predicate `P`. -/
theorem maintains_mono {α : Type} (P Q : α → Bool) (step pert : α → α)
    (hPQ : ∀ x : α, P x = true → Q x = true) (x : α)
    (h : Maintains P step pert x) : Maintains Q step pert x := by
  obtain ⟨hper, hrec⟩ := h
  constructor
  · intro t
    exact hPQ _ (hper t)
  · obtain ⟨t, ht⟩ := hrec
    exact ⟨t, hPQ _ ht⟩

/-- Concrete finite countermodel predicates: state `0` satisfies `stateP`,
state `1` is the perturbed/dead state, and `stateStep` is the identity. -/
def stateP : Fin 2 → Bool := fun s => decide (s = 0)

/-- Identity evolution on the two-state finite countermodel. -/
def stateStep : Fin 2 → Fin 2 := fun s => s

/-- Perturbation maps state `0` to state `1` and fixes state `1`. -/
def statePert : Fin 2 → Fin 2 := fun s => if s = 0 then 1 else s

/-- Realizability of a persistent trajectory does not imply self-maintenance:
state `0` has a persistent trajectory, but the declared perturbation maps it
to state `1` from which `stateP` is never recovered. -/
theorem realized_not_maintains :
    Persistent stateP stateStep 0 ∧ ¬ Maintains stateP stateStep statePert 0 := by
  constructor
  · intro t
    have h : iterateMap stateStep t 0 = 0 :=
      iterateMap_of_id stateStep (fun _ => rfl) t 0
    simp [stateP, h]
  · intro h
    obtain ⟨t, ht⟩ := h.2
    have h0 : statePert (0 : Fin 2) = 1 := by decide
    have hiter : iterateMap stateStep t (1 : Fin 2) = 1 :=
      iterateMap_of_id stateStep (fun _ => rfl) t 1
    rw [h0, hiter] at ht
    simp [stateP] at ht

/-! ## Finite perturbation/repair reachability and obstruction lemmas -/

/-- Reachability under a declared finite step map. -/
def Reachable {α : Type} (step : α → α) (x y : α) : Prop :=
  ∃ k : Nat, iterateMap step k x = y

private theorem iterateMap_add {α : Type} (F : α → α) (a b : Nat) (x : α) :
    iterateMap F (a + b) x = iterateMap F b (iterateMap F a x) := by
  induction b with
  | zero => simp [iterateMap]
  | succ b ih =>
      rw [Nat.add_succ]
      simp only [iterateMap]
      rw [ih]

/-- Reachability is transitive. -/
theorem reachable_trans {α : Type} {step : α → α} {x y z : α}
    (hxy : Reachable step x y) (hyz : Reachable step y z) :
    Reachable step x z := by
  obtain ⟨k1, hk1⟩ := hxy
  obtain ⟨k2, hk2⟩ := hyz
  refine ⟨k1 + k2, ?_⟩
  rw [iterateMap_add, hk1, hk2]

/-- Every finite iterate of a step map is reachable from its starting state. -/
theorem reachable_iterate {α : Type} (step : α → α) (x : α) (k : Nat) :
    Reachable step x (iterateMap step k x) := ⟨k, rfl⟩

/-- A declared repairable region `A`: repair steps preserve every cell outside
`A` exactly. -/
def PreservesOutside {n : Nat} (A : SpeciesSet n)
    (step : SpeciesSet n → SpeciesSet n) : Prop :=
  ∀ (w : SpeciesSet n) (i : Fin n), A i = false → step w i = w i

/-- Damage/difference set between two finite configurations. -/
def diffSet {n : Nat} (x y : SpeciesSet n) : SpeciesSet n :=
  fun i => x i != y i

private theorem diffSet_eq_true_iff {n : Nat} (x y : SpeciesSet n) (i : Fin n) :
    diffSet x y i = true ↔ x i ≠ y i := by
  unfold diffSet
  cases x i <;> cases y i <;> simp

/-- Steps preserving cells outside `A` preserve them through every iterate. -/
theorem preservesOutside_iterate {n : Nat} {A : SpeciesSet n}
    {step : SpeciesSet n → SpeciesSet n} (hpres : PreservesOutside A step)
    (k : Nat) (w : SpeciesSet n) (i : Fin n) (hi : A i = false) :
    iterateMap step k w i = w i := by
  induction k with
  | zero => rfl
  | succ k ih =>
      simp only [iterateMap]
      rw [hpres _ i hi, ih]

private theorem repair_difference_subset_active {n : Nat} {A : SpeciesSet n}
    {step : SpeciesSet n → SpeciesSet n} (hpres : PreservesOutside A step)
    {x y : SpeciesSet n} {k : Nat} (hreach : iterateMap step k x = y)
    {i : Fin n} (hdiff : diffSet x y i = true) : A i = true := by
  cases hAi : A i with
  | true => rfl
  | false =>
      exfalso
      have hsame : iterateMap step k x i = x i :=
        preservesOutside_iterate hpres k x i hAi
      have hxy : x i ≠ y i := (diffSet_eq_true_iff x y i).mp hdiff
      rw [hreach] at hsame
      exact hxy hsame.symm

/-- Repair obstruction outside the declared region: if `x` and `y` differ at a
cell outside the repairable region `A`, no finite number of region-preserving
repair steps maps `x` to `y`. -/
theorem repair_obstruction_outside_region {n : Nat} {A : SpeciesSet n}
    {step : SpeciesSet n → SpeciesSet n} (hpres : PreservesOutside A step)
    {x y : SpeciesSet n} (h : ∃ i : Fin n, A i = false ∧ x i ≠ y i) :
    ¬ ∃ k : Nat, iterateMap step k x = y := by
  rintro ⟨k, hk⟩
  obtain ⟨i, hAi, hxy⟩ := h
  have hdiff : diffSet x y i = true := (diffSet_eq_true_iff x y i).mpr hxy
  have hact := repair_difference_subset_active hpres hk hdiff
  rw [hAi] at hact
  exact absurd hact (by decide)

private theorem cardSet_mono_of_imp {n : Nat} {S T : SpeciesSet n}
    (h : ∀ i : Fin n, S i = true → T i = true) : cardSet S ≤ cardSet T := by
  unfold cardSet
  exact countP_mono (List.finRange n) (fun i : Fin n => S i)
    (fun i : Fin n => T i) (fun x _ hx => h x hx)

private theorem repair_difference_card_le_active {n : Nat} {A : SpeciesSet n}
    {step : SpeciesSet n → SpeciesSet n} (hpres : PreservesOutside A step)
    {x y : SpeciesSet n} {k : Nat} (hreach : iterateMap step k x = y) :
    cardSet (diffSet x y) ≤ cardSet A := by
  apply cardSet_mono_of_imp
  intro i hi
  exact repair_difference_subset_active hpres hreach hi

/-- Cardinality repair obstruction: if the damage set has strictly larger
cardinality than the repairable region `A`, no finite region-preserving repair
trajectory maps `x` to `y`. -/
theorem repair_obstruction_card_exceed {n : Nat} {A : SpeciesSet n}
    {step : SpeciesSet n → SpeciesSet n} (hpres : PreservesOutside A step)
    {x y : SpeciesSet n} (h : cardSet A < cardSet (diffSet x y)) :
    ¬ ∃ k : Nat, iterateMap step k x = y := by
  rintro ⟨k, hk⟩
  have hle := repair_difference_card_le_active hpres hk
  omega

/-! ## Translation/phase gauge equivariance on finite cyclic words -/

/-- Spatial rotation of a cyclic Boolean word by `s` positions. -/
def rotateWord {p : Nat} (s : Fin p) (w : Fin p → Bool) : Fin p → Bool :=
  fun i => w (i + s)

private theorem fin_add_comm {p : Nat} [NeZero p] (a b : Fin p) : a + b = b + a := by
  apply Fin.ext
  simp [Fin.val_add, Nat.add_comm]

private theorem fin_add_assoc {p : Nat} [NeZero p] (a b c : Fin p) :
    (a + b) + c = a + (b + c) := by
  apply Fin.ext
  simp [Fin.val_add, Nat.add_assoc]

private theorem fin_neg_zero {p : Nat} [NeZero p] : (-(0 : Fin p)) = 0 := by
  apply Fin.ext
  simp [Fin.val_neg]

private theorem fin_add_neg_self {p : Nat} [NeZero p] (a : Fin p) : a + (-a) = 0 := by
  by_cases h : a = 0
  · subst h
    rw [fin_neg_zero]
    exact Fin.add_zero 0
  · apply Fin.ext
    have hval : a.val ≠ 0 := by
      intro hz
      exact h (Fin.ext hz)
    simp only [Fin.val_add, Fin.val_neg, h, ite_false, Fin.val_zero]
    have hlt := a.isLt
    have hsum : a.val + (p - a.val) = p := by omega
    rw [hsum, Nat.mod_self]

private theorem fin_neg_add_self {p : Nat} [NeZero p] (a : Fin p) : (-a) + a = 0 := by
  rw [fin_add_comm]
  exact fin_add_neg_self a

private theorem fin_add_sub_cancel {p : Nat} [NeZero p] (i s : Fin p) :
    (i + (-s)) + s = i := by
  rw [fin_add_assoc, fin_neg_add_self, Fin.add_zero]

private theorem rotateWord_zero {p : Nat} [NeZero p] (w : Fin p → Bool) :
    rotateWord 0 w = w := by
  funext i
  simp [rotateWord]

/-- Rotation composition is addition of phase shifts modulo `p`. -/
theorem rotateWord_comp {p : Nat} [NeZero p] (a b : Fin p) (w : Fin p → Bool) :
    rotateWord a (rotateWord b w) = rotateWord (a + b) w := by
  funext i
  simp only [rotateWord]
  rw [fin_add_assoc]

/-- Every rotation has an inverse rotation modulo `p`. -/
theorem rotateWord_inv {p : Nat} [NeZero p] (s : Fin p) (w : Fin p → Bool) :
    rotateWord (-s) (rotateWord s w) = w := by
  rw [rotateWord_comp, fin_neg_add_self, rotateWord_zero]

private theorem rotateWord_surjective {p : Nat} [NeZero p] (s : Fin p)
    (w : Fin p → Bool) : ∃ v : Fin p → Bool, rotateWord s v = w := by
  refine ⟨rotateWord (-s) w, ?_⟩
  rw [rotateWord_comp, fin_add_neg_self, rotateWord_zero]

private theorem rotateWord_injective {p : Nat} [NeZero p] (s : Fin p)
    {x y : Fin p → Bool} (h : rotateWord s x = rotateWord s y) : x = y := by
  have h' := congrArg (rotateWord (-s)) h
  rw [rotateWord_inv, rotateWord_inv] at h'
  exact h'

/-- The damage/difference support transforms equivariantly under the declared
translation gauge. -/
theorem diffSet_rotateWord {p : Nat} [NeZero p] (s : Fin p)
    (x y : Fin p → Bool) :
    diffSet (rotateWord s x) (rotateWord s y) = rotateWord s (diffSet x y) := by
  funext i
  simp [diffSet, rotateWord]

/-- Translation/phase gauge invariance of whether a damage/mismatch exists:
rotating both configurations by `s` preserves existence of a damaged site. -/
theorem damage_free_rotate_invariant {p : Nat} [NeZero p] (s : Fin p)
    (x y : Fin p → Bool) :
    (∃ i : Fin p, diffSet x y i = true) ↔
      ∃ i : Fin p, diffSet (rotateWord s x) (rotateWord s y) i = true := by
  constructor
  · rintro ⟨i, hi⟩
    refine ⟨i + (-s), ?_⟩
    have hsub : (i + (-s)) + s = i := fin_add_sub_cancel i s
    have h := congrFun (diffSet_rotateWord s x y) (i + (-s))
    rw [h]
    simp only [rotateWord]
    rw [hsub]
    exact hi
  · rintro ⟨j, hj⟩
    refine ⟨j + s, ?_⟩
    have h := congrFun (diffSet_rotateWord s x y) j
    rw [h] at hj
    simpa [rotateWord] using hj

/-! ## Reproduction, copying, heredity composition and non-viability -/

/-- A finite population of individuals located at natural positions. -/
def OccursAt {G : Type} (pop : List (Nat × G)) (p : Nat) (g : G) : Prop :=
  (p, g) ∈ pop

/-- At least two copies of genotype `g` separated by at least `d` positions. -/
def SeparatedCopies {G : Type} (pop : List (Nat × G)) (g : G) (d : Nat) : Prop :=
  ∃ p q : Nat, p < q ∧ p + d ≤ q ∧ OccursAt pop p g ∧ OccursAt pop q g

/-- Exact multiplicity of genotype `g` in a finite population. -/
def copyCount {G : Type} [DecidableEq G] (pop : List (Nat × G)) (g : G) : Nat :=
  List.countP (fun item : Nat × G => decide (item.2 = g)) pop

/-- Duplication step: append two copies of `g` at positions `p` and `p + d`. -/
def duplicateAt {G : Type} (pop : List (Nat × G)) (p d : Nat) (g : G) :
    List (Nat × G) :=
  (p, g) :: (p + d, g) :: pop

/-- Duplication yields at least two separated copies of the duplicated
genotype when the declared separation `d` is positive. -/
theorem duplicate_has_separated_copies {G : Type} (pop : List (Nat × G))
    (p d : Nat) (g : G) (hd : 0 < d) :
    SeparatedCopies (duplicateAt pop p d g) g d := by
  refine ⟨p, p + d, ?_, ?_, ?_, ?_⟩
  · omega
  · exact Nat.le_refl (p + d)
  · simp [OccursAt, duplicateAt]
  · simp [OccursAt, duplicateAt]

/-- Duplication yields copy multiplicity at least two for the duplicated
genotype. -/
theorem duplicate_copyCount_ge_two {G : Type} [DecidableEq G]
    (pop : List (Nat × G)) (p d : Nat) (g : G) :
    2 ≤ copyCount (duplicateAt pop p d g) g := by
  unfold copyCount duplicateAt
  simp

/-- Hereditary descent over `gens` declared mutation steps. -/
def Hereditary {G : Type} (mutate : G → G) (gens : Nat) (g h : G) : Prop :=
  iterateMap mutate gens g = h

/-- Heredity/mutation transmission composes: `d1` steps followed by `d2`
steps equal `d1 + d2` steps. -/
theorem heredity_comp {G : Type} {mutate : G → G} {g mid h : G} {d1 d2 : Nat}
    (h1 : Hereditary mutate d1 g mid) (h2 : Hereditary mutate d2 mid h) :
    Hereditary mutate (d1 + d2) g h := by
  unfold Hereditary at h1 h2 ⊢
  rw [iterateMap_add, h1, h2]

/-- An injective mutation map preserves distinctions between heritable
lineages at every generation count. -/
theorem heredity_injective_of_injective {G : Type} {mutate : G → G}
    (hmut : ∀ a b : G, mutate a = mutate b → a = b) :
    ∀ (t : Nat) (a b : G), iterateMap mutate t a = iterateMap mutate t b → a = b := by
  intro t
  induction t with
  | zero =>
      intro a b h
      exact h
  | succ t ih =>
      intro a b h
      simp only [iterateMap] at h
      exact ih a b (hmut _ _ h)

/-- A viable lineage: every generation up to the declared depth satisfies the
viability predicate `V`. -/
def ViableLineage {G : Type} (V : G → Bool) (mutate : G → G) (g : G) (d : Nat) : Prop :=
  ∀ k : Nat, k ≤ d → V (iterateMap mutate k g) = true

/-- Viable lineages compose across consecutive declared depths. -/
theorem viable_lineage_comp {G : Type} {V : G → Bool} {mutate : G → G} {g : G}
    {d1 d2 : Nat}
    (h1 : ViableLineage V mutate g d1)
    (h2 : ViableLineage V mutate (iterateMap mutate d1 g) d2) :
    ViableLineage V mutate g (d1 + d2) := by
  intro k hk
  by_cases hkd1 : k ≤ d1
  · exact h1 k hkd1
  · have hk2 : k - d1 ≤ d2 := by omega
    have hdecomp : k = d1 + (k - d1) := by omega
    have hh := h2 (k - d1) hk2
    rw [hdecomp, iterateMap_add]
    exact hh

/-- Non-viability obstruction: if the lineage at declared depth `d` is
non-viable, no viable lineage of depth `d` exists from `g`. -/
theorem nonviable_obstruction {G : Type} (V : G → Bool) (mutate : G → G) (g : G)
    (d : Nat) (hdead : V (iterateMap mutate d g) = false) :
    ¬ ViableLineage V mutate g d := by
  intro hline
  have ht := hline d (Nat.le_refl d)
  rw [hdead] at ht
  exact absurd ht (by decide)

/-! ## Canonical local-table / ECA soundness (Rule 54) -/

/-- Canonical ECA local rule bit `(R >> (4*l + 2*c + h)) & 1`. -/
def ecaBit (R : Nat) (l c h : Bool) : Bool :=
  Nat.testBit R (4 * (if l then 1 else 0) + 2 * (if c then 1 else 0)
    + (if h then 1 else 0))

/-- One synchronous radius-one ECA update on an `Int`-indexed line. -/
def ecaStep (R : Nat) (u : Int → Bool) : Int → Bool :=
  fun i => ecaBit R (u (i + (-1))) (u i) (u (i + 1))

/-- A declared radius-one local Boolean table. -/
def LocalTable : Type := Bool → Bool → Bool → Bool

/-- The global step induced by a declared local table. -/
def tableStep (T : LocalTable) (u : Int → Bool) : Int → Bool :=
  fun i => T (u (i + (-1))) (u i) (u (i + 1))

/-- Declared Rule-54 local table: for centre `1` output `(not l and not h)`,
for centre `0` output `(l or h)`. -/
def rule54Table : LocalTable :=
  fun l c h => if c then (!l && !h) else (l || h)

/-- The declared Rule-54 table agrees entrywise with `ecaBit 54`
(8-entry exhaustive kernel check). -/
theorem rule54Table_matches_ecaBit (l c h : Bool) :
    rule54Table l c h = ecaBit 54 l c h := by
  cases l <;> cases c <;> cases h <;> decide

/-- A local table that agrees entrywise with `ecaBit R` induces the same
one-step global map as `ecaStep R`. -/
theorem tableStep_agrees_ecaStep (T : LocalTable) (R : Nat)
    (hmatch : ∀ l c h : Bool, T l c h = ecaBit R l c h)
    (u : Int → Bool) : tableStep T u = ecaStep R u := by
  funext i
  unfold tableStep ecaStep
  exact hmatch _ _ _

/-- Agreement of a declared local table with `ecaBit R` implies agreement of
the table trajectory and the ECA trajectory at every declared horizon. -/
theorem tableEvolve_agrees_eca (T : LocalTable) (R : Nat)
    (hmatch : ∀ l c h : Bool, T l c h = ecaBit R l c h)
    (t : Nat) (u : Int → Bool) :
    iterateMap (tableStep T) t u = iterateMap (ecaStep R) t u := by
  induction t with
  | zero => rfl
  | succ k ih =>
      simp only [iterateMap]
      rw [ih, tableStep_agrees_ecaStep T R hmatch]

end Round14
end ContextualProofs
