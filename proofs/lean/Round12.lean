import Contextual

/-!
# Round-12 Lean core: finite closure iteration, canonicalization, obstruction and simulator soundness

Mathlib-free Lean 4.37.1 core for Round-12 lemmas supporting the iterated
closure of an emergent particle ontology: a finite species universe with a
closure operator `Phi`, finite-iteration cardinality bounds and stabilization,
cyclic rotation/phase canonicalization with a deterministic binary code,
strict growth obstruction against a finite width cap, local-table/ECA
agreement for all horizons, observation-step commutation, collision-table
weight conservation under composition, and injective provenance keys.

Canonical conventions (as in `ROUND12_BRIEF.md`):

* ECA rule bit: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` for left, centre
  and right neighbourhood bits `(l,c,h)`; `R in 0..255`.
* Line/ring convention: sites are `Int` on the infinite line; declared finite
  species sets use `Fin n`; cyclic phases use `Fin p` with addition modulo `p`.
* Spatial shift/rotation: `rotatePhase s w i = w (i + s)` on `Fin p`.
* Window/word canonicalization: the declared canonical representative of a
  cyclic phase word is a rotation minimizing the exact binary code
  `phaseCode`; the code is injective on `Fin p → Bool`.
* Collision table: a total function `Species → Species → List Species`
  with exact integer species weights; one collision step replaces a declared
  pair inside a fixed prefix/suffix context.

No Mathlib, no `sorry`, no `admit`.
-/

namespace ContextualProofs
namespace Round12

/-! ## Finite iteration and the finite species-universe closure operator -/

/-- `k`-fold iteration of a self-map. -/
def iterateMap {α : Type} (F : α → α) : Nat → α → α
  | 0, x => x
  | k + 1, x => F (iterateMap F k x)

/-- Finite species sets over an `n`-species universe. -/
abbrev SpeciesSet (n : Nat) := Fin n → Bool

/-- Species-set inclusion (pointwise implication). -/
def leSet {n : Nat} (S T : SpeciesSet n) : Prop :=
  ∀ i, S i = true → T i = true

/-- Cardinality of a finite species set: number of present species. -/
def cardSet {n : Nat} (S : SpeciesSet n) : Nat :=
  List.countP (fun i => S i) (List.finRange n)

/-- A closure operator is inflationary when it retains every present species. -/
def Inflationary {n : Nat} (Phi : SpeciesSet n → SpeciesSet n) : Prop :=
  ∀ S, leSet S (Phi S)

/-- A closure operator is monotone under species-set inclusion. -/
def Monotone {n : Nat} (Phi : SpeciesSet n → SpeciesSet n) : Prop :=
  ∀ S T, leSet S T → leSet (Phi S) (Phi T)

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

/-- Inflationarity retains the initial species set through every closure
round: `S ⊆ Phi^k(S)` for every `k`. -/
theorem closure_iterate_prefix {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    ∀ k, leSet S (iterateMap Phi k S) := by
  intro k
  induction k with
  | zero => intro i hi; exact hi
  | succ k ih =>
      intro i hi
      exact hinfl (iterateMap Phi k S) i (ih i hi)

/-- Consecutive closure rounds grow monotonically: `Phi^k(S) ⊆ Phi^{k+1}(S)`. -/
theorem closure_iterate_step {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) (k : Nat) :
    leSet (iterateMap Phi k S) (iterateMap Phi (k + 1) S) := by
  intro i hi
  exact hinfl (iterateMap Phi k S) i hi

/-- Pointwise operator comparison propagates through all iterates when the
comparison target operator is monotone. -/
theorem closure_iterate_operator_monotone {n : Nat}
    {Phi Psi : SpeciesSet n → SpeciesSet n}
    (hPsi : Monotone Psi)
    (hle : ∀ S, leSet (Phi S) (Psi S)) (S : SpeciesSet n) :
    ∀ k, leSet (iterateMap Phi k S) (iterateMap Psi k S) := by
  intro k
  induction k with
  | zero => exact leSet_refl S
  | succ k ih =>
      have h1 : leSet (Phi (iterateMap Phi k S)) (Psi (iterateMap Phi k S)) := hle _
      have h2 : leSet (Psi (iterateMap Phi k S)) (Psi (iterateMap Psi k S)) := hPsi _ _ ih
      exact leSet_trans h1 h2

/-- An inflationary closure operator is at a fixed point exactly when it adds
no genuinely new species. -/
theorem closure_no_new_iff_fixed {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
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
  have h := countP_le_length (fun i => S i) (List.finRange n)
  rw [List.length_finRange] at h
  exact h

/-- A genuinely new species strictly increases the species-set cardinality. -/
theorem new_species_card_lt {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) (hne : Phi S ≠ S) :
    cardSet S < cardSet (Phi S) := by
  have hnot : ¬ ¬ ∃ i : Fin n, S i = false ∧ Phi S i = true := by
    rw [← closure_no_new_iff_fixed hinfl S]
    exact hne
  have hex : ∃ i : Fin n, S i = false ∧ Phi S i = true := Classical.byContradiction hnot
  obtain ⟨i, hSi, hPhi⟩ := hex
  unfold cardSet
  apply countP_lt_of_le_of_witness (List.finRange n) (fun j => S j) (fun j => Phi S j)
  · intro j _ hj
    exact hinfl S j hj
  · exact ⟨i, List.mem_finRange i, hSi, hPhi⟩

/-- If every closure round `j < m` changes the species set, cardinality grows
at least one per round: `card(S) + m ≤ card(Phi^m(S))`. -/
theorem new_species_rounds_card_bound {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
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

/-- A closure chain that changes its species set in every round `j < m`
cannot have more than `n` rounds in an `n`-species universe. -/
theorem new_species_rounds_le {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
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

/-! ## Cyclic phase canonicalization and deterministic word coding -/

/-- Exact binary code of a cyclic phase word on `Fin p`. -/
def phaseCode : {p : Nat} → (Fin p → Bool) → Nat
  | 0, _ => 0
  | _ + 1, w => (if w 0 then 1 else 0) + 2 * phaseCode (fun i => w i.succ)

/-- The exact binary code is injective on all cyclic words of a fixed length
`p` (deterministic finite shape ID). -/
theorem phaseCode_injective : ∀ {p : Nat} {u v : Fin p → Bool},
    phaseCode u = phaseCode v → u = v := by
  intro p
  induction p with
  | zero =>
      intro u v _
      funext i
      exact Fin.elim0 i
  | succ p ih =>
      intro u v h
      have hhead : u 0 = v 0 := by
        simp only [phaseCode] at h
        cases hu : u 0 <;> cases hv : v 0 <;> simp [hu, hv] at h ⊢ <;> omega
      have htailcode : phaseCode (fun i => u i.succ) = phaseCode (fun i => v i.succ) := by
        simp only [phaseCode] at h
        cases hu : u 0 <;> cases hv : v 0 <;> simp [hu, hv] at h ⊢ <;> omega
      have htail := ih htailcode
      funext i
      refine Fin.cases ?_ ?_ i
      · exact hhead
      · intro j
        exact congrFun htail j

/-- Spatial rotation of a cyclic phase word by `s` positions. -/
def rotatePhase {p : Nat} (s : Fin p) (w : Fin p → Bool) : Fin p → Bool :=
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

/-- Rotation by the identity phase shift fixes every cyclic word. -/
theorem rotatePhase_zero {p : Nat} [NeZero p] (w : Fin p → Bool) :
    rotatePhase 0 w = w := by
  funext i
  simp [rotatePhase]

/-- Rotation composition is addition of phase shifts modulo `p`. -/
theorem rotatePhase_comp {p : Nat} [NeZero p] (a b : Fin p) (w : Fin p → Bool) :
    rotatePhase a (rotatePhase b w) = rotatePhase (a + b) w := by
  funext i
  simp only [rotatePhase]
  rw [fin_add_assoc]

/-- Every rotation has an inverse rotation modulo `p`. -/
theorem rotatePhase_inv {p : Nat} [NeZero p] (a : Fin p) (w : Fin p → Bool) :
    rotatePhase (-a) (rotatePhase a w) = w := by
  rw [rotatePhase_comp, fin_neg_add_self, rotatePhase_zero]

/-- The finite list of all rotations of a cyclic phase word. -/
def orbitWords (p : Nat) [NeZero p] (w : Fin p → Bool) : List (Fin p → Bool) :=
  (List.finRange p).map (fun s => rotatePhase s w)

private theorem mem_orbitWords_iff {p : Nat} [NeZero p] (w v : Fin p → Bool) :
    v ∈ orbitWords p w ↔ ∃ s : Fin p, rotatePhase s w = v := by
  simp only [orbitWords, List.mem_map]
  constructor
  · rintro ⟨s, _, hs⟩; exact ⟨s, hs⟩
  · rintro ⟨s, hs⟩; exact ⟨s, List.mem_finRange s, hs⟩

/-- A cyclic word belongs to its own rotation orbit. -/
theorem mem_orbitWords_self {p : Nat} [NeZero p] (w : Fin p → Bool) :
    w ∈ orbitWords p w := by
  rw [mem_orbitWords_iff]
  exact ⟨0, rotatePhase_zero w⟩

private theorem orbitWords_rot_mem_iff {p : Nat} [NeZero p]
    (a : Fin p) (w v : Fin p → Bool) :
    v ∈ orbitWords p (rotatePhase a w) ↔ v ∈ orbitWords p w := by
  rw [mem_orbitWords_iff, mem_orbitWords_iff]
  constructor
  · rintro ⟨s, hs⟩
    refine ⟨s + a, ?_⟩
    rw [← rotatePhase_comp, hs]
  · rintro ⟨t, ht⟩
    refine ⟨t + (-a), ?_⟩
    rw [rotatePhase_comp, fin_add_assoc, fin_neg_add_self, Fin.add_zero, ht]

private theorem exists_min_on_list {α : Type} (l : List α) (f : α → Nat) :
    l ≠ [] → ∃ a, a ∈ l ∧ ∀ b, b ∈ l → f a ≤ f b := by
  induction l with
  | nil => intro h; exact absurd rfl h
  | cons x xs ih =>
      intro _
      by_cases hxs : xs = []
      · subst hxs
        exact ⟨x, by simp, fun b hb => by
          rcases List.mem_cons.mp hb with hbx | hnil
          · rw [hbx]; exact Nat.le_refl _
          · simp at hnil⟩
      · obtain ⟨a, ha, hmin⟩ := ih hxs
        by_cases hle : f x ≤ f a
        · refine ⟨x, by simp, fun b hb => ?_⟩
          rcases List.mem_cons.mp hb with hbx | hbxs
          · rw [hbx]; exact Nat.le_refl _
          · exact Nat.le_trans hle (hmin b hbxs)
        · refine ⟨a, by simp [ha], fun b hb => ?_⟩
          rcases List.mem_cons.mp hb with hbx | hbxs
          · rw [hbx]; omega
          · exact hmin b hbxs

/-- A canonical representative is a rotation attaining the minimal exact code
in the rotation orbit. -/
def IsCodeMin {p : Nat} [NeZero p] (w c : Fin p → Bool) : Prop :=
  c ∈ orbitWords p w ∧
    ∀ v, v ∈ orbitWords p w → phaseCode c ≤ phaseCode v

private theorem exists_codeMin {p : Nat} [NeZero p] (w : Fin p → Bool) :
    ∃ c, IsCodeMin w c := by
  have hne : orbitWords p w ≠ [] := by
    intro h
    have hmem := mem_orbitWords_self w
    rw [h] at hmem
    simp at hmem
  obtain ⟨a, ha, hmin⟩ := exists_min_on_list (orbitWords p w) phaseCode hne
  exact ⟨a, ha, hmin⟩

/-- Deterministic canonical representative: the code-minimal rotation of a
cyclic phase word. -/
noncomputable def canonicalWord {p : Nat} [NeZero p] (w : Fin p → Bool) : Fin p → Bool :=
  Classical.choose (exists_codeMin w)

/-- The canonical representative lies in the rotation orbit of the word. -/
theorem canonicalWord_mem_orbit {p : Nat} [NeZero p] (w : Fin p → Bool) :
    canonicalWord w ∈ orbitWords p w :=
  (Classical.choose_spec (exists_codeMin w)).1

/-- The canonical representative minimizes the exact code over the orbit. -/
theorem canonicalWord_min {p : Nat} [NeZero p] (w v : Fin p → Bool)
    (hv : v ∈ orbitWords p w) :
    phaseCode (canonicalWord w) ≤ phaseCode v :=
  (Classical.choose_spec (exists_codeMin w)).2 v hv

/-- Canonicalization invariance: rotating a cyclic word by any phase shift does
not change its canonical representative. -/
theorem canonicalWord_rot_invariant {p : Nat} [NeZero p] (a : Fin p) (w : Fin p → Bool) :
    canonicalWord (rotatePhase a w) = canonicalWord w := by
  have hmem1 : canonicalWord (rotatePhase a w) ∈ orbitWords p w := by
    rw [← orbitWords_rot_mem_iff]
    exact canonicalWord_mem_orbit (rotatePhase a w)
  have hmem2 : canonicalWord w ∈ orbitWords p (rotatePhase a w) := by
    rw [orbitWords_rot_mem_iff]
    exact canonicalWord_mem_orbit w
  have hle1 : phaseCode (canonicalWord (rotatePhase a w)) ≤ phaseCode (canonicalWord w) :=
    canonicalWord_min (rotatePhase a w) (canonicalWord w) hmem2
  have hle2 : phaseCode (canonicalWord w) ≤ phaseCode (canonicalWord (rotatePhase a w)) :=
    canonicalWord_min w (canonicalWord (rotatePhase a w)) hmem1
  have heq : phaseCode (canonicalWord (rotatePhase a w)) = phaseCode (canonicalWord w) :=
    Nat.le_antisymm hle1 hle2
  exact phaseCode_injective heq

/-! ## Strict growth obstruction against a finite width cap -/

/-- Strictly increasing natural widths grow at least linearly. -/
theorem strict_growth_ge (r : Nat → Nat) (h : ∀ k, r k < r (k + 1)) :
    ∀ k, r 0 + k ≤ r k := by
  intro k
  induction k with
  | zero => omega
  | succ k ih =>
      have hk := h k
      omega

/-- No strictly increasing width sequence stays below a finite cap forever. -/
theorem no_strict_growth_under_cap (W : Nat) (r : Nat → Nat)
    (h : ∀ k, r k < r (k + 1)) : ¬ (∀ k, r k ≤ W) := by
  intro hcap
  have hge := strict_growth_ge r h (W + 1)
  have hc := hcap (W + 1)
  omega

/-- Strict growth necessarily escapes any declared finite width cap. -/
theorem growth_escapes_width_cap (W : Nat) (r : Nat → Nat)
    (h : ∀ k, r k < r (k + 1)) : ∃ k, W < r k := by
  apply Classical.byContradiction
  intro hno
  have hcap : ∀ k, r k ≤ W := by
    intro k
    apply Classical.byContradiction
    intro hgt
    exact hno ⟨k, by omega⟩
  exact no_strict_growth_under_cap W r h hcap

/-- Growth obstruction for iterated closure widths: if every closure round
produces a species strictly wider than the current width, no declared finite
width cap `W` contains all rounds. -/
theorem width_iterate_escapes_cap (step : Nat → Nat)
    (h : ∀ w, w < step w) (W : Nat) (w₀ : Nat) :
    ∃ m : Nat, W < iterateMap step m w₀ := by
  let r : Nat → Nat := fun k => iterateMap step k w₀
  have hstrict : ∀ k, r k < r (k + 1) := by
    intro k
    have hk := h (iterateMap step k w₀)
    exact hk
  obtain ⟨m, hm⟩ := growth_escapes_width_cap W r hstrict
  exact ⟨m, hm⟩

/-! ## Local-table/ECA agreement and simulator commutation -/

/-- Canonical ECA local rule bit `(R >> (4*l + 2*c + h)) & 1`. -/
def ecaBit (R : Nat) (l c h : Bool) : Bool :=
  Nat.testBit R (4 * (if l then 1 else 0) + 2 * (if c then 1 else 0)
    + (if h then 1 else 0))

/-- One synchronous radius-one ECA update on an `Int`-indexed line. -/
def ecaStep (R : Nat) (u : Int → Bool) : Int → Bool :=
  fun i => ecaBit R (u (i + (-1))) (u i) (u (i + 1))

/-- Declared total Boolean table for Rule 110: `(c XOR h) OR (c AND NOT l)`. -/
def rule110Table (l c h : Bool) : Bool :=
  (c ^^ h) || (c && !l)

/-- Entrywise check: the declared total Rule-110 table equals the canonical
ECA bit for all eight neighbourhoods. -/
theorem rule110Table_matches_ecaBit :
    ∀ l c h : Bool, rule110Table l c h = ecaBit 110 l c h := by
  intro l c h
  cases l <;> cases c <;> cases h <;> decide

/-- One global step induced by an arbitrary local Boolean table. -/
def tableStep (T : Bool → Bool → Bool → Bool) (u : Int → Bool) : Int → Bool :=
  fun i => T (u (i + (-1))) (u i) (u (i + 1))

/-- A total local table matching the canonical ECA bit entrywise induces the
same one-step global map as `ecaStep R`. -/
theorem tableStep_agrees_ecaStep {R : Nat} {T : Bool → Bool → Bool → Bool}
    (hT : ∀ l c h : Bool, T l c h = ecaBit R l c h) (u : Int → Bool) :
    tableStep T u = ecaStep R u := by
  funext i
  simp only [tableStep, ecaStep]
  rw [hT]

/-- Table-induced evolution agrees with the canonical ECA evolution at every
horizon. -/
theorem tableEvolve_agrees_eca {R : Nat} {T : Bool → Bool → Bool → Bool}
    (hT : ∀ l c h : Bool, T l c h = ecaBit R l c h) (u : Int → Bool) :
    ∀ t : Nat, iterateMap (tableStep T) t u = iterateMap (ecaStep R) t u := by
  intro t
  induction t with
  | zero => rfl
  | succ t ih =>
      simp only [iterateMap]
      rw [ih]
      exact tableStep_agrees_ecaStep hT _

/-- Concrete all-horizon agreement for the declared Rule-110 table. -/
theorem rule110Evolve_agrees_eca (u : Int → Bool) :
    ∀ t : Nat, iterateMap (tableStep rule110Table) t u = iterateMap (ecaStep 110) t u :=
  tableEvolve_agrees_eca rule110Table_matches_ecaBit u

/-- Simulator soundness induction: if an observation map commutes with one
microscopic step and one abstract step, it commutes at every horizon. -/
theorem run_commute {Micro Obs : Type} (microStep : Micro → Micro)
    (abstractStep : Obs → Obs) (obs : Micro → Obs)
    (hstep : ∀ x, obs (microStep x) = abstractStep (obs x))
    (x : Micro) :
    ∀ t : Nat, obs (iterateMap microStep t x) = iterateMap abstractStep t (obs x) := by
  intro t
  induction t with
  | zero => rfl
  | succ t ih =>
      simp only [iterateMap]
      rw [hstep, ih]

/-! ## Collision-table weight conservation and provenance keys -/

/-- Declared finite species alphabet for the collision-table core. -/
inductive Species
  | x | y | z | w
  deriving DecidableEq, Repr

/-- Exact integer weight of each declared species. -/
def weight : Species → Int
  | .x => 1
  | .y => 1
  | .z => 2
  | .w => 0

/-- Declared total symmetric collision table on the species alphabet. -/
def collisionTable : Species → Species → List Species
  | .x, .x => [.z]
  | .x, .y => [.x, .y]
  | .x, .z => [.y, .z]
  | .x, .w => [.x, .w]
  | .y, .x => [.x, .y]
  | .y, .y => [.z]
  | .y, .z => [.x, .z]
  | .y, .w => [.y, .w]
  | .z, .x => [.y, .z]
  | .z, .y => [.x, .z]
  | .z, .z => [.z, .z]
  | .z, .w => [.z, .w]
  | .w, .x => [.x, .w]
  | .w, .y => [.y, .w]
  | .w, .z => [.z, .w]
  | .w, .w => [.w, .w]

/-- Sum of exact integer species weights over a finite list. -/
def listWeight (wt : Species → Int) : List Species → Int
  | [] => 0
  | s :: ss => wt s + listWeight wt ss

/-- Total weight is additive over concatenation of species lists. -/
theorem listWeight_append (wt : Species → Int) (l₁ l₂ : List Species) :
    listWeight wt (l₁ ++ l₂) = listWeight wt l₁ + listWeight wt l₂ := by
  induction l₁ with
  | nil => simp [listWeight]
  | cons s ss ih =>
      simp only [List.cons_append, listWeight, ih]
      omega

/-- Exhaustive 16-entry check: the declared collision table conserves exact
integer weight pairwise. -/
theorem collisionTable_conserves_weight :
    ∀ a b : Species, listWeight weight (collisionTable a b) = weight a + weight b := by
  intro a b
  cases a <;> cases b <;> decide

/-- Matched negative control: the declared collision table does not conserve
raw species count (`x + x -> z` merges two particles into one). -/
theorem collisionTable_not_count_conserved :
    ∃ a b : Species, (collisionTable a b).length ≠ ([a, b] : List Species).length :=
  ⟨Species.x, Species.x, by decide⟩

/-- A single context collision step replaces a declared pair by its table
output inside a fixed prefix/suffix context. -/
def CollisionStep (table : Species → Species → List Species)
    (xs ys : List Species) : Prop :=
  ∃ (pre suf : List Species) (a b : Species),
    xs = pre ++ [a, b] ++ suf ∧ ys = pre ++ table a b ++ suf

private theorem listWeight_pair (wt : Species → Int) (a b : Species) :
    listWeight wt [a, b] = wt a + wt b := by
  simp [listWeight]

/-- If every table entry is weight-balanced pairwise, every context collision
step preserves the total list weight. -/
theorem collisionStep_preserves_weight {table : Species → Species → List Species}
    (wt : Species → Int)
    (hbal : ∀ a b : Species, listWeight wt (table a b) = wt a + wt b)
    {xs ys : List Species} (h : CollisionStep table xs ys) :
    listWeight wt xs = listWeight wt ys := by
  obtain ⟨pre, suf, a, b, hx, hy⟩ := h
  subst hx
  subst hy
  rw [listWeight_append, listWeight_append, listWeight_append, listWeight_append]
  rw [listWeight_pair, hbal]

/-- Reflexive-transitive closure of the declared context collision relation. -/
inductive CollisionStar (table : Species → Species → List Species) :
    List Species → List Species → Prop
  | refl (xs : List Species) : CollisionStar table xs xs
  | tail {xs ys zs : List Species} : CollisionStar table xs ys →
      CollisionStep table ys zs → CollisionStar table xs zs

/-- Any finite chain of weight-balanced collision steps preserves total
weight. -/
theorem collisionStar_preserves_weight {table : Species → Species → List Species}
    (wt : Species → Int)
    (hbal : ∀ a b : Species, listWeight wt (table a b) = wt a + wt b)
    {xs ys : List Species} (h : CollisionStar table xs ys) :
    listWeight wt xs = listWeight wt ys := by
  induction h with
  | refl => rfl
  | tail _ hstep ih =>
      rw [ih, collisionStep_preserves_weight wt hbal hstep]

/-- Horizon form: a collision trajectory whose every step is weight-balanced
has the same total weight at every horizon. -/
theorem collisionHorizon_preserves_weight {table : Species → Species → List Species}
    (wt : Species → Int)
    (hbal : ∀ a b : Species, listWeight wt (table a b) = wt a + wt b)
    (seq : Nat → List Species)
    (hstep : ∀ k, CollisionStep table (seq k) (seq (k + 1)))
    (h : Nat) : listWeight wt (seq 0) = listWeight wt (seq h) := by
  induction h with
  | zero => rfl
  | succ h ih =>
      rw [ih, collisionStep_preserves_weight wt hbal (hstep h)]

/-- Declared finite provenance key encoding `(round, collision index, output
index)` in base `B`. -/
def provenanceKey (B round idx out : Nat) : Nat :=
  (round * B + idx) * B + out

private theorem provenance_mod_out (B round idx out : Nat) :
    provenanceKey B round idx out % B = out % B := by
  unfold provenanceKey
  rw [Nat.mul_comm ((round * B + idx)) B]
  rw [Nat.mul_add_mod]

private theorem provenance_keydiv_mod_idx (B r i : Nat) :
    (r * B + i) % B = i % B := by
  rw [Nat.add_comm, Nat.mul_comm r B]
  rw [Nat.add_mul_mod_self_left]

/-- Deterministic provenance key injectivity on declared bounded components:
for `0 ≤ round, idx, out < B`, equal keys imply equal provenance triples. -/
theorem provenanceKey_injective {B r1 i1 o1 r2 i2 o2 : Nat}
    (hr1 : r1 < B) (hi1 : i1 < B) (ho1 : o1 < B)
    (hr2 : r2 < B) (hi2 : i2 < B) (ho2 : o2 < B)
    (h : provenanceKey B r1 i1 o1 = provenanceKey B r2 i2 o2) :
    r1 = r2 ∧ i1 = i2 ∧ o1 = o2 := by
  have hBpos : 0 < B := Nat.lt_of_le_of_lt (Nat.zero_le r1) hr1
  have _hBpos2 : 0 < B := Nat.lt_of_le_of_lt (Nat.zero_le r2) hr2
  have ho : o1 = o2 := by
    have hmod := congrArg (fun x => x % B) h
    rw [provenance_mod_out, provenance_mod_out] at hmod
    rw [Nat.mod_eq_of_lt ho1, Nat.mod_eq_of_lt ho2] at hmod
    exact hmod
  have hkeydiv : r1 * B + i1 = r2 * B + i2 := by
    have hcancel : (r1 * B + i1) * B + o2 = (r2 * B + i2) * B + o2 := by
      unfold provenanceKey at h
      rw [ho] at h
      exact h
    have h' : (r1 * B + i1) * B = (r2 * B + i2) * B :=
      Nat.add_right_cancel hcancel
    exact Nat.mul_right_cancel hBpos h'
  have hi : i1 = i2 := by
    have hmod := congrArg (fun x => x % B) hkeydiv
    rw [provenance_keydiv_mod_idx, provenance_keydiv_mod_idx] at hmod
    rw [Nat.mod_eq_of_lt hi1, Nat.mod_eq_of_lt hi2] at hmod
    exact hmod
  have hr : r1 = r2 := by
    rw [hi] at hkeydiv
    have h' : r1 * B = r2 * B := Nat.add_right_cancel hkeydiv
    exact Nat.mul_right_cancel hBpos h'
  exact ⟨hr, hi, ho⟩

end Round12
end ContextualProofs
