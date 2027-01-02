import Mathlib

set_option maxHeartbeats 600000

/-!
# Factorization invariants under declared block interfaces

Formalizes three claims from Wave-3 T7 and Wave-2 T9 for the
Computation-as-Spacetime program.  No global clock, metric, geometry or
dynamics is assumed; every object is a finite relation or a finite interface.

1. **Parity interface invariant.**  For a finite nonempty block index type
   `σ`, the block-parity quotient `evenRel σ` has gluing order `|σ|` and
   box-cover number `2 ^ (|σ| - 1)`.  Uniform `m`-block interfaces of arity
   `a ≥ 1` on `m * a` sites have quotient exactly `evenRel (Fin m)`, so
   their declared `ord`/`β` are `m` and `2 ^ (m - 1)`.
2. **Absolute collapse.**  On the same four-site parity relation, the
   one-block interface has `(ord, β) = (1, 1)`, the two-block interface
   `(2, 2)`, and the four singleton blocks `(4, 8)`.  Thus an invariant
   minimized over all interfaces collapses to `1`, while a declared arity
   bound retains a nontrivial value.
3. **Lossless join / support overlap.**  For a functional two-component
   charted realization `(R, ρ)`, chart-wise losslessness is equivalent to
   support intersections being singleton and reachable with the realized
   chart.  The corner relation `E₅` (all pairs except `(1,1)`) has join loss
   `1`; the component-cover marginal datum `(π₁ E, π₂ E)` is identical to
   that of its box closure, so no marginal-only (component-cover) invariant
   can detect the join defect.
-/

open scoped BigOperators

namespace CausalFabric.FactorizationInvariants

/-! ## 0. Boolean parity in `ZMod 2` -/

/-- `par b = 1` for `true` and `0` for `false`, as an element of `ZMod 2`. -/
def par : Bool → ZMod 2
  | false => 0
  | true => 1

@[simp] lemma par_false : par false = 0 := rfl
@[simp] lemma par_true : par true = 1 := rfl

lemma par_injective : Function.Injective par := by
  intro a b h
  cases a <;> cases b <;> simp_all [par]

lemma zmod2_eq_zero_or_one (z : ZMod 2) : z = 0 ∨ z = 1 := by
  have h := ZMod.val_lt (n := 2) z
  have hz : (z.val : ZMod 2) = z := ZMod.natCast_zmod_val z
  have hv : z.val = 0 ∨ z.val = 1 := by omega
  rcases hv with h0 | h1
  · left; rw [← hz, h0]; simp
  · right; rw [← hz, h1]; simp

lemma zmod2_add_eq_zero_iff (a c : ZMod 2) : a + c = 0 ↔ a = c := by
  constructor
  · intro h
    have h2 : a = -c := eq_neg_of_add_eq_zero_left h
    rwa [ZMod.neg_eq_self_mod_two] at h2
  · intro h; rw [h]; exact CharTwo.add_self_eq_zero c

/-- Boolean representative of an element of `ZMod 2` (`1 ↦ true`, `0 ↦ false`). -/
def boolOfZmod (z : ZMod 2) : Bool := decide (z = 1)

lemma par_boolOfZmod (z : ZMod 2) : par (boolOfZmod z) = z := by
  rcases zmod2_eq_zero_or_one z with rfl | rfl <;> decide

/-- Total parity of a Boolean tuple over a finite index type. -/
def totalParity {σ : Type*} [Fintype σ] (y : σ → Bool) : ZMod 2 :=
  ∑ i, par (y i)

/-- The even-parity relation on `σ → Bool`. -/
def evenRel (σ : Type*) [Fintype σ] : Set (σ → Bool) :=
  {y | totalParity y = 0}

/-- Cardinality of a finite subset of a Boolean product (classical). -/
noncomputable def cardSet {σ : Type*} [Fintype σ] [DecidableEq σ]
    (G : Set (σ → Bool)) : ℕ := by
  classical
  exact Fintype.card {y : σ → Bool // y ∈ G}

lemma totalParity_update {σ : Type*} [Fintype σ] [DecidableEq σ]
    (y : σ → Bool) (i : σ) (b : Bool) :
    totalParity (Function.update y i b) =
      par b + ∑ j ∈ (Finset.univ : Finset σ) \ {i}, par (y j) := by
  unfold totalParity
  have hfun : (fun x => par (Function.update y i b x)) =
      Function.update (fun j => par (y j)) i (par b) := by
    funext x
    by_cases hx : x = i <;> simp [Function.update, hx]
  rw [hfun, Finset.sum_update_of_mem (Finset.mem_univ i) (fun j => par (y j)) (par b)]

lemma par_not (b : Bool) : par (!b) = par b + 1 := by
  cases b <;> decide

lemma totalParity_flip {σ : Type*} [Fintype σ] [DecidableEq σ]
    (y : σ → Bool) (i : σ) :
    totalParity (Function.update y i (!y i)) = totalParity y + 1 := by
  have h1 := totalParity_update y i (y i)
  have h2 := totalParity_update y i (!y i)
  have hupd : Function.update y i (y i) = y := by
    funext j
    by_cases hj : j = i <;> simp [Function.update, hj]
  rw [hupd] at h1
  rw [h2, par_not, h1]
  ring

lemma exists_odd {σ : Type*} [Fintype σ] [DecidableEq σ] [Nonempty σ] :
    ∃ y : σ → Bool, totalParity y ≠ 0 := by
  let i0 : σ := Classical.arbitrary σ
  refine ⟨Function.update (fun _ : σ => false) i0 true, ?_⟩
  rw [totalParity_update]
  simp [par]

/-! ## 1. Gluing order and box-cover number of `evenRel` -/

/-- Agreement on a set of coordinates. -/
def AgreeOn {σ : Type*} (A : Finset σ) (x y : σ → Bool) : Prop :=
  ∀ i ∈ A, x i = y i

/-- `r`-wise marginal closure: every `r`-coordinate restriction is realized. -/
def rClosure {σ : Type*} [Fintype σ] (G : Set (σ → Bool)) (r : ℕ) :
    Set (σ → Bool) :=
  {y | ∀ A : Finset σ, A.card = r → ∃ x ∈ G, AgreeOn A x y}

lemma rClosure_evenRel_of_lt {σ : Type*} [Fintype σ] [DecidableEq σ]
    [Nonempty σ] {r : ℕ} (hr : r < Fintype.card σ) :
    rClosure (evenRel σ) r = Set.univ := by
  ext y
  simp only [rClosure, evenRel, Set.mem_ofPred_eq, Set.mem_univ, iff_true]
  intro A hA
  have hlt : A.card < (Finset.univ : Finset σ).card := by
    simpa [Finset.card_univ, hA] using hr
  obtain ⟨j, -, hj⟩ := Finset.exists_mem_notMem_of_card_lt_card hlt
  by_cases h0 : totalParity y = 0
  · exact ⟨y, h0, fun i _ => rfl⟩
  · have h1 : totalParity y = 1 := (zmod2_eq_zero_or_one _).resolve_left h0
    refine ⟨Function.update y j (!y j), ?_, ?_⟩
    · rw [totalParity_flip, h1]; decide
    · intro i hi
      have hij : i ≠ j := fun h => hj (h ▸ hi)
      simp [Function.update, hij]

lemma rClosure_evenRel_card {σ : Type*} [Fintype σ] :
    rClosure (evenRel σ) (Fintype.card σ) = evenRel σ := by
  ext y
  constructor
  · intro hy
    obtain ⟨x, hx, hag⟩ := hy Finset.univ (by simp)
    have hxy : x = y := funext (fun i => hag i (Finset.mem_univ i))
    rwa [hxy] at hx
  · intro hy A hA
    exact ⟨y, hy, fun i _ => rfl⟩

lemma rClosure_card_eq {σ : Type*} [Fintype σ] (G : Set (σ → Bool)) :
    rClosure G (Fintype.card σ) = G := by
  ext y
  constructor
  · intro hy
    obtain ⟨x, hx, hag⟩ := hy Finset.univ (by simp)
    have hxy : x = y := funext (fun i => hag i (Finset.mem_univ i))
    rwa [hxy] at hx
  · intro hy A hA
    exact ⟨y, hy, fun i _ => rfl⟩

/-- The gluing order `ord(G)`: the least `r` for which `r`-wise marginals
determine `G`. -/
noncomputable def gluingOrder {σ : Type*} [Fintype σ] (G : Set (σ → Bool)) : ℕ := by
  classical
  exact Nat.find (p := fun r => rClosure G r = G) ⟨Fintype.card σ, rClosure_card_eq G⟩

theorem gluingOrder_evenRel {σ : Type*} [Fintype σ] [DecidableEq σ] [Nonempty σ] :
    gluingOrder (evenRel σ) = Fintype.card σ := by
  have hex : ∃ r, rClosure (evenRel σ) r = evenRel σ :=
    ⟨Fintype.card σ, rClosure_evenRel_card⟩
  apply le_antisymm
  · unfold gluingOrder
    exact Nat.find_min' hex (rClosure_evenRel_card (σ := σ))
  · by_contra h
    have hlt : gluingOrder (evenRel σ) < Fintype.card σ := Nat.lt_of_not_le h
    have hspec : rClosure (evenRel σ) (gluingOrder (evenRel σ)) = evenRel σ := by
      unfold gluingOrder
      exact Nat.find_spec hex
    rw [rClosure_evenRel_of_lt hlt] at hspec
    obtain ⟨y, hy⟩ := exists_odd (σ := σ)
    have hyuniv : y ∈ (Set.univ : Set (σ → Bool)) := Set.mem_univ y
    rw [hspec] at hyuniv
    exact hy hyuniv

/-- A Cartesian box in a Boolean product. -/
def IsBox {σ : Type*} (B : Set (σ → Bool)) : Prop :=
  ∃ V : σ → Set Bool, ∀ y, y ∈ B ↔ ∀ i, y i ∈ V i

lemma isBox_singleton {σ : Type*} (y : σ → Bool) : IsBox ({y} : Set (σ → Bool)) := by
  refine ⟨fun i => {y i}, ?_⟩
  intro z
  constructor
  · intro hz
    rw [Set.mem_singleton_iff] at hz
    subst hz
    intro i; simp
  · intro h
    rw [Set.mem_singleton_iff]
    funext i
    have hi := h i
    simpa using hi

lemma box_singleton_of_subset_evenRel {σ : Type*} [Fintype σ] [DecidableEq σ]
    {B : Set (σ → Bool)} (hB : IsBox B) (hsub : B ⊆ evenRel σ)
    {y : σ → Bool} (hy : y ∈ B) : B = {y} := by
  obtain ⟨V, hV⟩ := hB
  have hyV : ∀ i, y i ∈ V i := (hV y).mp hy
  have hyEven : totalParity y = 0 := hsub hy
  have hVsing : ∀ i, ∀ a, a ∈ V i → a = y i := by
    intro i a ha
    by_contra hne
    have ha' : a = !y i := by
      cases a <;> cases hyi : y i <;> simp_all
    let z : σ → Bool := Function.update y i a
    have hzB : z ∈ B := by
      rw [hV]
      intro k
      by_cases hk : k = i
      · subst hk; simpa [z, Function.update] using ha
      · simp [z, hk, hyV k]
    have hzNot : z ∉ evenRel σ := by
      intro hz
      have hflip : z = Function.update y i (!y i) := by
        simp [z, ha']
      have hpar : totalParity z = totalParity y + 1 := by
        rw [hflip, totalParity_flip]
      have hzEven : totalParity z = 0 := hz
      rw [hyEven] at hpar
      rw [hpar] at hzEven
      norm_num at hzEven
    exact hzNot (hsub hzB)
  ext z
  constructor
  · intro hz
    rw [Set.mem_singleton_iff]
    funext i
    exact hVsing i (z i) ((hV z).mp hz i)
  · intro hz
    rw [Set.mem_singleton_iff] at hz
    rw [hz]; exact hy

/-- The proposition that `F` is a finite box cover of `G` of cardinality `k`. -/
def IsBoxCover {σ : Type*} (G : Set (σ → Bool)) (F : Finset (Set (σ → Bool)))
    (k : ℕ) : Prop :=
  (∀ B ∈ F, IsBox B ∧ B ⊆ G) ∧
  (∀ y ∈ G, ∃ B ∈ F, y ∈ B) ∧ F.card = k

lemma boxCoverExists {σ : Type*} [Fintype σ] (G : Set (σ → Bool)) :
    ∃ k, ∃ F : Finset (Set (σ → Bool)), IsBoxCover G F k := by
  classical
  let F : Finset (Set (σ → Bool)) :=
    (Finset.univ : Finset {y : σ → Bool // y ∈ G}).image
      (fun y => ({y.1} : Set (σ → Bool)))
  refine ⟨F.card, F, ?_, ?_, rfl⟩
  · intro B hB
    rw [Finset.mem_image] at hB
    obtain ⟨y, -, rfl⟩ := hB
    exact ⟨isBox_singleton y.1, by
      intro z hz
      rw [Set.mem_singleton_iff] at hz
      rw [hz]; exact y.2⟩
  · intro y hy
    exact ⟨{y}, Finset.mem_image.mpr ⟨⟨y, hy⟩, Finset.mem_univ _, rfl⟩, by simp⟩

/-- Box-cover number `β(G)`: least cardinality of a finite cover of `G` by
Cartesian boxes contained in `G`. -/
noncomputable def boxCoverNumber {σ : Type*} [Fintype σ] (G : Set (σ → Bool)) : ℕ := by
  classical
  exact Nat.find (p := fun k => ∃ F : Finset (Set (σ → Bool)), IsBoxCover G F k)
    (boxCoverExists G)

lemma boxCoverNumber_spec {σ : Type*} [Fintype σ] (G : Set (σ → Bool)) :
    ∃ F : Finset (Set (σ → Bool)), IsBoxCover G F (boxCoverNumber G) := by
  classical
  unfold boxCoverNumber
  exact Nat.find_spec (boxCoverExists G)

lemma boxCoverNumber_le_of_cover {σ : Type*} [Fintype σ] (G : Set (σ → Bool))
    {k : ℕ} (h : ∃ F : Finset (Set (σ → Bool)), IsBoxCover G F k) :
    boxCoverNumber G ≤ k := by
  classical
  unfold boxCoverNumber
  exact Nat.find_min' (boxCoverExists G) h

lemma evenRel_box_singleton_card_le {σ : Type*} [Fintype σ] [DecidableEq σ]
    [Nonempty σ] {F : Finset (Set (σ → Bool))}
    (hF : ∀ B ∈ F, IsBox B ∧ B ⊆ evenRel σ)
    (hcov : ∀ y ∈ evenRel σ, ∃ B ∈ F, y ∈ B) :
    cardSet (evenRel σ) ≤ F.card := by
  classical
  let pick : {y : σ → Bool // y ∈ evenRel σ} → {B // B ∈ F} := fun y =>
    ⟨Classical.choose (hcov y.1 y.2),
      (Classical.choose_spec (hcov y.1 y.2)).1⟩
  have hpinj : Function.Injective pick := by
    intro y z h
    have hyB : y.1 ∈ (pick y).1 := (Classical.choose_spec (hcov y.1 y.2)).2
    have hBeq : (pick y).1 = {y.1} :=
      box_singleton_of_subset_evenRel (hF _ (pick y).2).1 (hF _ (pick y).2).2 hyB
    have hval : (pick z).1 = (pick y).1 := (congrArg Subtype.val h).symm
    have hzB : z.1 ∈ (pick y).1 := by
      have hzz : z.1 ∈ (pick z).1 := (Classical.choose_spec (hcov z.1 z.2)).2
      rwa [hval] at hzz
    have hzy : z.1 = y.1 := by
      rw [hBeq] at hzB
      exact Set.mem_singleton_iff.mp hzB
    exact Subtype.ext hzy.symm
  have hle := Fintype.card_le_of_injective pick hpinj
  rw [Fintype.card_coe] at hle
  unfold cardSet
  exact hle

lemma boxCoverNumber_le_card_evenRel {σ : Type*} [Fintype σ] [DecidableEq σ]
    [Nonempty σ] :
    boxCoverNumber (evenRel σ) ≤ cardSet (evenRel σ) := by
  classical
  let F : Finset (Set (σ → Bool)) :=
    (Finset.univ : Finset {y : σ → Bool // y ∈ evenRel σ}).image
      (fun y => ({y.1} : Set (σ → Bool)))
  have hFgood : ∀ B ∈ F, IsBox B ∧ B ⊆ evenRel σ := by
    intro B hB
    rw [Finset.mem_image] at hB
    obtain ⟨y, -, rfl⟩ := hB
    exact ⟨isBox_singleton y.1, by
      intro z hz
      rw [Set.mem_singleton_iff] at hz
      rw [hz]; exact y.2⟩
  have hcov : ∀ y ∈ evenRel σ, ∃ B ∈ F, y ∈ B := by
    intro y hy
    exact ⟨{y}, Finset.mem_image.mpr ⟨⟨y, hy⟩, Finset.mem_univ _, rfl⟩, by simp⟩
  have hcardF : F.card = cardSet (evenRel σ) := by
    have hinj : Function.Injective
        (fun y : {y : σ → Bool // y ∈ evenRel σ} => ({y.1} : Set (σ → Bool))) := by
      intro a b h
      have : a.1 = b.1 := by
        have := congrArg (fun s : Set (σ → Bool) => a.1 ∈ s) h
        simpa using this
      exact Subtype.ext this
    rw [cardSet, Finset.card_image_of_injective _ hinj]
    simp
  exact boxCoverNumber_le_of_cover (evenRel σ) ⟨F, hFgood, hcov, hcardF⟩

lemma le_boxCoverNumber_evenRel {σ : Type*} [Fintype σ] [DecidableEq σ]
    [Nonempty σ] :
    cardSet (evenRel σ) ≤ boxCoverNumber (evenRel σ) := by
  classical
  obtain ⟨F, hF, hcov, hcard⟩ := boxCoverNumber_spec (evenRel σ)
  have hle := evenRel_box_singleton_card_le (σ := σ) hF hcov
  rw [← hcard]
  exact hle

lemma cardSet_evenRel {σ : Type*} [Fintype σ] [DecidableEq σ] (hσ : 0 < Fintype.card σ) :
    cardSet (evenRel σ) = 2 ^ (Fintype.card σ - 1) := by
  classical
  have hn : Nonempty σ := Fintype.card_pos_iff.mp hσ
  let s : Set (σ → Bool) := evenRel σ
  let flipAt (i : σ) : (σ → Bool) → (σ → Bool) :=
    fun y => Function.update y i (!y i)
  let i0 : σ := Classical.arbitrary σ
  have hflip_even : ∀ y : σ → Bool, y ∈ s → flipAt i0 y ∉ s := by
    intro y hy hz
    have hpar : totalParity (flipAt i0 y) = totalParity y + 1 := totalParity_flip y i0
    have hy0 : totalParity y = 0 := hy
    have hz0 : totalParity (flipAt i0 y) = 0 := hz
    rw [hy0] at hpar
    rw [hpar] at hz0
    norm_num at hz0
  have hflip_odd : ∀ y : σ → Bool, y ∉ s → flipAt i0 y ∈ s := by
    intro y hy
    have hpar : totalParity (flipAt i0 y) = totalParity y + 1 := totalParity_flip y i0
    have hne : totalParity y ≠ 0 := hy
    have h1 : totalParity y = 1 := (zmod2_eq_zero_or_one _).resolve_left hne
    rw [h1] at hpar
    change totalParity (flipAt i0 y) = 0
    rw [hpar]; decide
  have hflip_invol : ∀ y : σ → Bool, flipAt i0 (flipAt i0 y) = y := by
    intro y
    funext j
    by_cases hj : j = i0
    · subst hj; simp [flipAt, Function.update]
    · simp [flipAt, Function.update, hj]
  let eEven : {y : σ → Bool // y ∈ s} ≃ {y : σ → Bool // y ∉ s} :=
    { toFun := fun y => ⟨flipAt i0 y.1, hflip_even y.1 y.2⟩
      invFun := fun y => ⟨flipAt i0 y.1, hflip_odd y.1 y.2⟩
      left_inv := fun y => Subtype.ext (hflip_invol y.1)
      right_inv := fun y => Subtype.ext (hflip_invol y.1) }
  have hcard_eq : Fintype.card {y : σ → Bool // y ∈ s} =
      Fintype.card {y : σ → Bool // y ∉ s} := Fintype.card_congr eEven
  have hsum : Fintype.card (σ → Bool) =
      Fintype.card {y : σ → Bool // y ∈ s} + Fintype.card {y : σ → Bool // y ∉ s} := by
    calc Fintype.card (σ → Bool)
        = Fintype.card ({y : σ → Bool // y ∈ s} ⊕ {y : σ → Bool // y ∉ s}) :=
          (Fintype.card_congr (Equiv.sumCompl (fun y : σ → Bool => y ∈ s))).symm
      _ = _ := Fintype.card_sum
  have htotal : Fintype.card (σ → Bool) = 2 ^ Fintype.card σ := by
    rw [Fintype.card_fun, Fintype.card_bool]
  have hEE : Fintype.card {y : σ → Bool // y ∈ s} + Fintype.card {y : σ → Bool // y ∈ s}
      = 2 ^ Fintype.card σ := by
    calc Fintype.card {y : σ → Bool // y ∈ s} + Fintype.card {y : σ → Bool // y ∈ s}
        = Fintype.card {y : σ → Bool // y ∈ s} + Fintype.card {y : σ → Bool // y ∉ s} := by
          rw [hcard_eq]
      _ = Fintype.card (σ → Bool) := hsum.symm
      _ = 2 ^ Fintype.card σ := htotal
  have hpow : 2 ^ Fintype.card σ = 2 * 2 ^ (Fintype.card σ - 1) := by
    conv_lhs => rw [← Nat.sub_add_cancel (show 1 ≤ Fintype.card σ by omega)]
    rw [pow_succ]
    ring
  have hE : Fintype.card {y : σ → Bool // y ∈ s} = 2 ^ (Fintype.card σ - 1) := by
    omega
  unfold cardSet
  simpa [s] using hE

theorem boxCoverNumber_evenRel {σ : Type*} [Fintype σ] [DecidableEq σ]
    (hσ : 0 < Fintype.card σ) :
    boxCoverNumber (evenRel σ) = 2 ^ (Fintype.card σ - 1) := by
  classical
  have hn : Nonempty σ := Fintype.card_pos_iff.mp hσ
  apply le_antisymm
  · rw [← cardSet_evenRel hσ]
    exact boxCoverNumber_le_card_evenRel
  · rw [← cardSet_evenRel hσ]
    exact le_boxCoverNumber_evenRel

/-! ## 2. Declared uniform block/arity interfaces and collapse -/

/-- Parity of one block `b` of an `m × a` site array. -/
def blockParity {m a : ℕ} (x : Fin m × Fin a → Bool) (b : Fin m) : Bool :=
  decide (∑ j : Fin a, par (x (b, j)) = 1)

lemma par_blockParity {m a : ℕ} (x : Fin m × Fin a → Bool) (b : Fin m) :
    par (blockParity x b) = ∑ j : Fin a, par (x (b, j)) := by
  unfold blockParity
  exact par_boolOfZmod _

/-- The block-parity quotient of the site-parity relation: a uniform interface
of `m` blocks each of arity `a`. -/
def interfaceRel (m a : ℕ) : Set (Fin m → Bool) :=
  {y | ∃ x ∈ evenRel (Fin m × Fin a), ∀ b : Fin m, y b = blockParity x b}

lemma interfaceRel_eq_evenRel {m a : ℕ} (ha : 1 ≤ a) :
    interfaceRel m a = evenRel (Fin m) := by
  ext y
  constructor
  · rintro ⟨x, hx, hyb⟩
    have hsum : totalParity y = totalParity x := by
      unfold totalParity
      calc (∑ b : Fin m, par (y b))
          = ∑ b : Fin m, par (blockParity x b) := by
            apply Finset.sum_congr rfl; intro b _; rw [hyb b]
        _ = ∑ b : Fin m, ∑ j : Fin a, par (x (b, j)) := by
            apply Finset.sum_congr rfl; intro b _; rw [par_blockParity]
        _ = ∑ p : Fin m × Fin a, par (x p) :=
            (Fintype.sum_prod_type (fun p : Fin m × Fin a => par (x p))).symm
    change totalParity y = 0
    rw [hsum]
    exact hx
  · intro hy
    let j0 : Fin a := ⟨0, ha⟩
    let x : Fin m × Fin a → Bool := fun p => if p.2 = j0 then y p.1 else false
    have hinner : ∀ b : Fin m,
        (∑ j : Fin a, par (x (b, j))) = par (y b) := by
      intro b
      have hsum : (∑ j : Fin a, par (x (b, j))) =
          ∑ j : Fin a, (if j = j0 then par (y b) else 0) := by
        apply Finset.sum_congr rfl
        intro j _
        by_cases hj : j = j0
        · simp [x, hj]
        · simp [x, hj]
      rw [hsum, Finset.sum_eq_single j0]
      · simp
      · intro j _ hj; simp [hj]
      · intro h; exfalso; exact h (Finset.mem_univ _)
    have hxEven : totalParity x = 0 := by
      unfold totalParity
      rw [Fintype.sum_prod_type]
      simp_rw [hinner]
      exact hy
    refine ⟨x, hxEven, ?_⟩
    intro b
    apply par_injective
    rw [par_blockParity]
    exact (hinner b).symm

/-- Declared `ord` of a uniform `m`-block arity-`a` interface. -/
noncomputable def interfaceOrd (m a : ℕ) : ℕ := gluingOrder (interfaceRel m a)

/-- Declared `β` of a uniform `m`-block arity-`a` interface. -/
noncomputable def interfaceBeta (m a : ℕ) : ℕ := boxCoverNumber (interfaceRel m a)

theorem interfaceOrd_eq {m a : ℕ} (hm : 0 < m) (ha : 1 ≤ a) :
    interfaceOrd m a = m := by
  classical
  have hn : Nonempty (Fin m) := ⟨⟨0, hm⟩⟩
  unfold interfaceOrd
  rw [interfaceRel_eq_evenRel ha, gluingOrder_evenRel]
  simp

theorem interfaceBeta_eq {m a : ℕ} (hm : 0 < m) (ha : 1 ≤ a) :
    interfaceBeta m a = 2 ^ (m - 1) := by
  classical
  unfold interfaceBeta
  rw [interfaceRel_eq_evenRel ha]
  have hβ := boxCoverNumber_evenRel (σ := Fin m) (by simpa using hm)
  simpa using hβ

/-- Same four sites `Fin 2 × Fin 2`: one block (arity 4) collapses the
invariant to `1`, the two-block (2 × 2) interface gives `(2, 2)`, and four
singleton blocks (arity 1) give `(4, 8)`. -/
theorem absolute_invariant_collapses :
    interfaceOrd 1 4 = 1 ∧ interfaceBeta 1 4 = 1 ∧
    interfaceOrd 2 2 = 2 ∧ interfaceBeta 2 2 = 2 ∧
    interfaceOrd 4 1 = 4 ∧ interfaceBeta 4 1 = 8 := by
  have h41 := interfaceBeta_eq (m := 1) (a := 4) (by decide) (by decide)
  have h22 := interfaceBeta_eq (m := 2) (a := 2) (by decide) (by decide)
  have h14 := interfaceBeta_eq (m := 4) (a := 1) (by decide) (by decide)
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · exact interfaceOrd_eq (by decide) (by decide)
  · simpa using h41
  · exact interfaceOrd_eq (by decide) (by decide)
  · simpa using h22
  · exact interfaceOrd_eq (by decide) (by decide)
  · simpa using h14

/-- Nonvacuity of a nontrivial interface witness: the two-block `2 × 2`
quotient contains both parity-even pairs and excludes an odd pair. -/
theorem interface_2_2_nonvacuous :
    (fun _ : Fin 2 => false) ∈ interfaceRel 2 2 ∧
    (fun _ : Fin 2 => true) ∈ interfaceRel 2 2 ∧
    (fun b : Fin 2 => if b = 0 then true else false) ∉ interfaceRel 2 2 := by
  rw [interfaceRel_eq_evenRel (by decide)]
  refine ⟨?_, ?_, ?_⟩
  · change totalParity (fun _ : Fin 2 => false) = 0
    decide
  · change totalParity (fun _ : Fin 2 => true) = 0
    decide
  · change totalParity (fun b : Fin 2 => if b = 0 then true else false) ≠ 0
    decide

/-! ## 3. Lossless join condition, support overlap, and invisibility -/

section Lossless

/-- First projection (support) of a binary relation. -/
def pi1 {S₁ S₂ : Type*} (E : Set (S₁ × S₂)) : Set S₁ := {s | ∃ t, (s, t) ∈ E}

/-- Second projection (support) of a binary relation. -/
def pi2 {S₁ S₂ : Type*} (E : Set (S₁ × S₂)) : Set S₂ := {t | ∃ s, (s, t) ∈ E}

/-- One-step join closure `J₁(E) = π₁(E) × π₂(E)`. -/
def boxClosure {S₁ S₂ : Type*} (E : Set (S₁ × S₂)) : Set (S₁ × S₂) :=
  {p | p.1 ∈ pi1 E ∧ p.2 ∈ pi2 E}

/-- A binary relation is lossless (box-separable) iff it equals its join closure. -/
def IsLossless {S₁ S₂ : Type*} (E : Set (S₁ × S₂)) : Prop := E = boxClosure E

/-- A charted functional realization: reachable pairs `R` and chart map `ρ`. -/
def chartFiber {S₁ S₂ Q : Type*} (R : Set (S₁ × S₂)) (ρ : S₁ × S₂ → Q) (q : Q) :
    Set (S₁ × S₂) :=
  {p | p ∈ R ∧ ρ p = q}

/-- Support of a chart on the first component. -/
def chartA {S₁ S₂ Q : Type*} (R : Set (S₁ × S₂)) (ρ : S₁ × S₂ → Q) (q : Q) :
    Set S₁ := pi1 (chartFiber R ρ q)

/-- Support of a chart on the second component. -/
def chartB {S₁ S₂ Q : Type*} (R : Set (S₁ × S₂)) (ρ : S₁ × S₂ → Q) (q : Q) :
    Set S₂ := pi2 (chartFiber R ρ q)

/-- Charts whose first-component support contains `s`. -/
def supportX {S₁ S₂ Q : Type*} (R : Set (S₁ × S₂)) (ρ : S₁ × S₂ → Q) (s : S₁) :
    Set Q := {q | s ∈ chartA R ρ q}

/-- Charts whose second-component support contains `t`. -/
def supportY {S₁ S₂ Q : Type*} (R : Set (S₁ × S₂)) (ρ : S₁ × S₂ → Q) (t : S₂) :
    Set Q := {q | t ∈ chartB R ρ q}

/-- Support-overlap condition: every nonempty intersection `X_s ∩ Y_t` is a
singleton, and its unique chart is the realized chart of `(s,t)`. -/
def SupportOverlapOK {S₁ S₂ Q : Type*} (R : Set (S₁ × S₂)) (ρ : S₁ × S₂ → Q) : Prop :=
  (∀ (s : S₁) (t : S₂) (q q' : Q),
      q ∈ supportX R ρ s ∩ supportY R ρ t →
      q' ∈ supportX R ρ s ∩ supportY R ρ t → q = q') ∧
  (∀ (s : S₁) (t : S₂) (q : Q),
      q ∈ supportX R ρ s ∩ supportY R ρ t → (s, t) ∈ R ∧ ρ (s, t) = q)

/-- Support-overlap characterization of chart-wise losslessness (T7 Lemma 2). -/
theorem lossless_iff_support_overlap {S₁ S₂ Q : Type*}
    (R : Set (S₁ × S₂)) (ρ : S₁ × S₂ → Q) :
    (∀ q : Q, IsLossless (chartFiber R ρ q)) ↔ SupportOverlapOK R ρ := by
  constructor
  · intro hloss
    constructor
    · intro s t q q' hq hq'
      have hqbox : (s, t) ∈ boxClosure (chartFiber R ρ q) := by
        refine ⟨?_, ?_⟩
        · rcases hq.1 with ⟨t', ht'⟩
          exact ⟨t', ht'⟩
        · rcases hq.2 with ⟨s', hs'⟩
          exact ⟨s', hs'⟩
      rw [← hloss q] at hqbox
      have hq'box : (s, t) ∈ boxClosure (chartFiber R ρ q') := by
        refine ⟨?_, ?_⟩
        · rcases hq'.1 with ⟨t', ht'⟩
          exact ⟨t', ht'⟩
        · rcases hq'.2 with ⟨s', hs'⟩
          exact ⟨s', hs'⟩
      rw [← hloss q'] at hq'box
      exact hqbox.2.symm.trans hq'box.2
    · intro s t q hq
      have hqbox : (s, t) ∈ boxClosure (chartFiber R ρ q) := by
        refine ⟨?_, ?_⟩
        · rcases hq.1 with ⟨t', ht'⟩
          exact ⟨t', ht'⟩
        · rcases hq.2 with ⟨s', hs'⟩
          exact ⟨s', hs'⟩
      rw [← hloss q] at hqbox
      exact ⟨hqbox.1, hqbox.2⟩
  · intro hOK q
    ext p
    constructor
    · intro hp
      have hpbox : p ∈ boxClosure (chartFiber R ρ q) := by
        refine ⟨?_, ?_⟩
        · refine ⟨p.2, ?_⟩
          simpa [chartFiber] using hp
        · refine ⟨p.1, ?_⟩
          simpa [chartFiber] using hp
      exact hpbox
    · intro hp
      have hq : q ∈ supportX R ρ p.1 ∩ supportY R ρ p.2 := ⟨hp.1, hp.2⟩
      have hres := hOK.2 p.1 p.2 q hq
      simpa [chartFiber] using hres

/-- The corner relation `E₅`: all pairs of `Fin 2 × Fin 2` except `(1,1)`. -/
def corner : Set (Fin 2 × Fin 2) := {p | p.1 = 0 ∨ p.2 = 0}

lemma pi1_corner : pi1 corner = Set.univ := by
  ext s
  constructor
  · intro _; trivial
  · intro _
    exact ⟨0, Or.inr rfl⟩

lemma pi2_corner : pi2 corner = Set.univ := by
  ext t
  constructor
  · intro _; trivial
  · intro _
    exact ⟨0, Or.inl rfl⟩

lemma boxClosure_corner : boxClosure corner = Set.univ := by
  ext p
  simp [boxClosure, pi1_corner, pi2_corner]

lemma boxClosure_univ_fin2 : boxClosure (Set.univ : Set (Fin 2 × Fin 2)) = Set.univ := by
  ext p
  constructor
  · intro _; trivial
  · intro _
    exact ⟨⟨0, trivial⟩, ⟨0, trivial⟩⟩

lemma corner_not_lossless : ¬ IsLossless corner := by
  intro h
  have hmem : (1, 1) ∈ boxClosure corner := by rw [boxClosure_corner]; trivial
  rw [← h] at hmem
  simp [corner] at hmem

/-- Join loss `L₁(E) = |J₁(E) \ E|` for finite relations. -/
noncomputable def joinLoss {S₁ S₂ : Type*} [Fintype S₁] [Fintype S₂]
    [DecidableEq S₁] [DecidableEq S₂] (E : Set (S₁ × S₂)) : ℕ := by
  classical
  exact ((Finset.univ : Finset (S₁ × S₂)).filter
    (fun p => p ∈ boxClosure E ∧ p ∉ E)).card

lemma corner_joinLoss : joinLoss corner = 1 := by
  classical
  unfold joinLoss
  have hfilter :
      ((Finset.univ : Finset (Fin 2 × Fin 2)).filter
        (fun p => p ∈ boxClosure corner ∧ p ∉ corner)) = {(1, 1)} := by
    ext p
    rcases p with ⟨a, b⟩
    fin_cases a <;> fin_cases b <;> simp [boxClosure, pi1, pi2, corner]
  rw [hfilter]
  simp

/-- A component-cover (marginal-only) invariant depends only on the two
component projections `(π₁ E, π₂ E)`; Čech `H¹` over the discrete two-component
cover is of this form. -/
def MarginalsOnly {S₁ S₂ : Type*} (P : Set (S₁ × S₂) → Prop) : Prop :=
  ∀ E F : Set (S₁ × S₂), pi1 E = pi1 F → pi2 E = pi2 F → (P E ↔ P F)

lemma isLossless_boxClosure_corner : IsLossless (boxClosure corner) := by
  unfold IsLossless
  rw [boxClosure_corner, boxClosure_univ_fin2]

/-- The component-cover marginal datum of `corner` equals that of its join
closure, although their join losses differ (`1` vs `0`). -/
theorem corner_marginals_blind :
    pi1 corner = pi1 (boxClosure corner) ∧
    pi2 corner = pi2 (boxClosure corner) ∧
    joinLoss (boxClosure corner) = 0 := by
  refine ⟨?_, ?_, ?_⟩
  · rw [boxClosure_corner, pi1_corner]
    ext s
    simp [pi1]
  · rw [boxClosure_corner, pi2_corner]
    ext t
    simp [pi2]
  · classical
    unfold joinLoss
    rw [boxClosure_corner, boxClosure_univ_fin2]
    simp

/-- No invariant computed only from the component-cover marginal supports can
detect the join loss / losslessness of chart fibers. -/
theorem no_marginals_only_invariant_detects_losslessness :
    ¬ ∃ P : Set (Fin 2 × Fin 2) → Prop,
      MarginalsOnly P ∧ (∀ E : Set (Fin 2 × Fin 2), P E ↔ IsLossless E) := by
  rintro ⟨P, hP, hiff⟩
  have hmarg1 : pi1 corner = pi1 (boxClosure corner) := corner_marginals_blind.1
  have hmarg2 : pi2 corner = pi2 (boxClosure corner) := corner_marginals_blind.2.1
  have hPiff : P corner ↔ P (boxClosure corner) := hP _ _ hmarg1 hmarg2
  have h1 : P corner ↔ IsLossless corner := hiff corner
  have h2 : P (boxClosure corner) ↔ IsLossless (boxClosure corner) :=
    hiff (boxClosure corner)
  have hPtrue : P corner := hPiff.mpr (h2.mpr isLossless_boxClosure_corner)
  exact corner_not_lossless (h1.mp hPtrue)

/-- Finite witness: `corner` is not lossless, its box closure is lossless,
their join losses are `1` and `0`, and their component marginals agree. -/
theorem corner_support_witness :
    ¬ IsLossless corner ∧ IsLossless (boxClosure corner) ∧ joinLoss corner = 1 ∧
    joinLoss (boxClosure corner) = 0 :=
  ⟨corner_not_lossless, isLossless_boxClosure_corner, corner_joinLoss,
    corner_marginals_blind.2.2⟩

end Lossless

end CausalFabric.FactorizationInvariants
