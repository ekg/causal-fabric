import NecessaryOrganizationMathlib.Round25.CausalOperationalGeneral
import NecessaryOrganizationMathlib.CausalOrganization.CausalDelay

/-!
# Operational collision probabilities for finite causal encoders

All averages below are exact finite cardinal averages. Source words are
uniform and independent; no stochastic assumption is made about the encoder.
`outWord_list` identifies the typed output words with the existing `outList`.

The recurrence splits pairs according to their first source symbols. Pair
decoding bounds the off-diagonal contribution by `1 - 1/q²`; finite
Cauchy–Schwarz applied to the last output symbol bounds the diagonal
contribution by `avg_x C(step s x)/q`. A maximizing state closes the recurrence
on the finite state space, proving `stream_bound`.

At equality, the sum-of-squares minimum forces uniform fibers, while equality
in the off-diagonal estimate forces exactly one colliding stream for every
pair with different first source symbols. These derived properties discharge
`SaturatedD` in the existing all-delay history-injection theorem.
`operational_bounds_of_decoders` packages both conclusions using only correct
pair-word endpoint decoders, with no collision or saturation hypotheses.
-/

namespace NecessaryOrganizationMathlib.Round25.CausalOperationalCollision

open CausalOperational CausalOperationalGeneral
open NecessaryOrganizationMathlib.CausalDelay (avgE)
open scoped BigOperators

noncomputable section

attribute [local instance] Classical.propDecidable

section FiniteAverages

variable {A B T : Type*} [Fintype A] [Fintype B] [Fintype T]

theorem avg_congr {f g : A → ℝ} (h : ∀ a, f a = g a) : avgE f = avgE g := by
  simp only [avgE, h]

theorem avg_mono {f g : A → ℝ} (h : ∀ a, f a ≤ g a) : avgE f ≤ avgE g := by
  exact div_le_div_of_nonneg_right (Finset.sum_le_sum fun a _ => h a) (by positivity)

@[simp] theorem avg_const [Nonempty A] (c : ℝ) : avgE (fun _ : A => c) = c := by
  have hn : (Fintype.card A : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  simp [avgE, hn]

theorem avg_add (f g : A → ℝ) : avgE (fun a => f a + g a) = avgE f + avgE g := by
  simp [avgE, Finset.sum_add_distrib, add_div]

theorem avg_mul (c : ℝ) (f : A → ℝ) : avgE (fun a => c * f a) = c * avgE f := by
  simp [avgE, ← Finset.mul_sum, mul_div_assoc]

theorem avg_sum (f : B → A → ℝ) : avgE (fun a => ∑ b, f b a) = ∑ b, avgE (f b) := by
  simp only [avgE, Finset.sum_div]
  exact Finset.sum_comm

theorem avg_comm (f : A → B → ℝ) :
    avgE (fun a => avgE (f a)) = avgE (fun b => avgE (fun a => f a b)) := by
  simp only [avgE, ← Finset.sum_div, div_div]
  rw [Finset.sum_comm, mul_comm]

theorem avg_prod (f : A × B → ℝ) :
    avgE f = avgE (fun a => avgE (fun b => f (a, b))) := by
  simp [avgE, Fintype.sum_prod_type, Fintype.card_prod, ← Finset.sum_div, div_div, mul_comm]

theorem avg_equiv (e : A ≃ B) (f : B → ℝ) : avgE (fun a => f (e a)) = avgE f := by
  simp only [avgE, e.sum_comp, Fintype.card_congr e]

theorem avg_eq_iff [Nonempty A] {f g : A → ℝ} (h : ∀ a, f a ≤ g a) :
    avgE f = avgE g ↔ ∀ a, f a = g a := by
  have hn : (Fintype.card A : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  simp only [avgE, div_left_inj₀ hn]
  simpa using (Finset.sum_eq_sum_iff_of_le (s := Finset.univ) (fun a _ => h a))

theorem avg_avg_eq_const [Nonempty A] [Nonempty B] (f : A → B → ℝ) (c : ℝ)
    (h : ∀ a b, f a b ≤ c) (he : avgE (fun a => avgE (f a)) = c) :
    ∀ a b, f a b = c := by
  have ha (a : A) : avgE (f a) ≤ c := CausalDelay.avgE_le (h a)
  have he' : avgE (fun a => avgE (f a)) = avgE (fun _ : A => c) := by simpa using he
  intro a b
  have hb := (avg_eq_iff ha).mp he' a
  have hb' : avgE (f a) = avgE (fun _ : B => c) := by simpa using hb
  exact (avg_eq_iff (h a)).mp hb' b

/-- Indicator of an equality, valued in the reals. -/
def hit (a b : B) : ℝ := if a = b then 1 else 0

omit [Fintype B] in
@[simp] theorem hit_self (b : B) : hit b b = 1 := by simp [hit]

omit [Fintype B] in
theorem hit_nonneg (a b : B) : 0 ≤ hit a b := by unfold hit; split <;> norm_num
omit [Fintype B] in
theorem hit_le_one (a b : B) : hit a b ≤ 1 := by unfold hit; split <;> norm_num

/-- Exact relative cardinality of an output fiber. -/
def mass (f : A → B) (b : B) : ℝ := avgE (fun a => hit (f a) b)

omit [Fintype B] in
theorem mass_card (f : A → B) (b : B) :
    mass f b = ((Finset.univ.filter (fun a => f a = b)).card : ℝ) / Fintype.card A := by
  classical
  simp [mass, avgE, hit, Finset.sum_boole]

omit [Fintype B] in
theorem mass_nonneg (f : A → B) (b : B) : 0 ≤ mass f b := by
  unfold mass avgE
  exact div_nonneg (Finset.sum_nonneg fun a _ => hit_nonneg _ _) (by positivity)

theorem mass_sum [Nonempty A] (f : A → B) : ∑ b, mass f b = 1 := by
  classical
  unfold mass
  rw [← avg_sum]
  simp [hit, avg_const]

/-- Collision probability of two independent uniform inputs. -/
def collision (f : A → B) : ℝ := avgE (fun a => avgE (fun a' => hit (f a) (f a')))

-- Collision probabilities are normalized exact finite pair counts.
omit [Fintype B] in
theorem collision_card (f : A → B) : collision f =
    ((Finset.univ.filter (fun p : A × A => f p.1 = f p.2)).card : ℝ) /
      (Fintype.card A : ℝ) ^ 2 := by
  calc
    collision f = avgE (fun p : A × A => hit (f p.1) (f p.2)) := by rw [avg_prod]; rfl
    _ = _ := by simp [avgE, hit, Finset.sum_boole, Fintype.card_prod, pow_two]

omit [Fintype B] in
theorem collision_nonneg (f : A → B) : 0 ≤ collision f := by
  unfold collision avgE
  exact div_nonneg (Finset.sum_nonneg fun a _ =>
    div_nonneg (Finset.sum_nonneg fun a' _ => hit_nonneg _ _) (by positivity)) (by positivity)

omit [Fintype B] in
theorem collision_le_one [Nonempty A] (f : A → B) : collision f ≤ 1 := by
  calc
    collision f ≤ avgE (fun _ : A => avgE (fun _ : A => (1 : ℝ))) :=
      avg_mono fun a => avg_mono fun a' => hit_le_one _ _
    _ = 1 := by simp

theorem collision_eq_sum_mass_sq (f : A → B) : collision f = ∑ b, mass f b ^ 2 := by
  classical
  have hi (a a' : A) : hit (f a) (f a') = ∑ b, hit (f a) b * hit (f a') b := by
    by_cases h : f a = f a' <;> simp [hit, h]
  unfold collision
  simp_rw [hi, avg_sum, avg_mul]
  apply Finset.sum_congr rfl
  intro b _
  change avgE (fun a => hit (f a) b * mass f b) = mass f b ^ 2
  simp_rw [mul_comm _ (mass f b), avg_mul]
  simp [mass, pow_two]

theorem collision_lower [Nonempty A] [Nonempty B] (f : A → B) :
    1 / (Fintype.card B : ℝ) ≤ collision f := by
  have hb : (0 : ℝ) < Fintype.card B := by exact_mod_cast Fintype.card_pos
  have h := Finset.sum_mul_sq_le_sq_mul_sq (R := ℝ) Finset.univ
    (mass f) (fun _ : B => 1)
  simp only [mul_one, mass_sum, one_pow, Finset.sum_const, Finset.card_univ,
    nsmul_eq_mul, mul_one, ← collision_eq_sum_mass_sq] at h
  exact (div_le_iff₀ hb).2 h

theorem collision_eq_lower_iff [Nonempty A] [Nonempty B] (f : A → B) :
    collision f = 1 / (Fintype.card B : ℝ) ↔
      ∀ b, mass f b = 1 / (Fintype.card B : ℝ) := by
  have hb : (Fintype.card B : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  have hv : (∑ b, (mass f b - 1 / (Fintype.card B : ℝ)) ^ 2) =
      collision f - 1 / (Fintype.card B : ℝ) := by
    simp_rw [sub_sq]
    rw [Finset.sum_add_distrib, Finset.sum_sub_distrib]
    simp only [← collision_eq_sum_mass_sq, ← Finset.sum_mul, ← Finset.mul_sum,
      mass_sum, mul_one, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    field_simp
    ring
  constructor
  · intro h b
    have hz : ∑ b, (mass f b - 1 / (Fintype.card B : ℝ)) ^ 2 = 0 := by rw [hv, h]; ring
    have ht := (Finset.sum_eq_zero_iff_of_nonneg (fun b _ => sq_nonneg
      (mass f b - 1 / (Fintype.card B : ℝ)))).mp hz b (Finset.mem_univ b)
    nlinarith [sq_nonneg (mass f b - 1 / (Fintype.card B : ℝ))]
  · intro h
    rw [collision_eq_sum_mass_sq]
    simp only [h, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    field_simp

omit [Fintype B] in
theorem collision_equiv (e : T ≃ A) (f : A → B) :
    collision (fun t => f (e t)) = collision f := by
  unfold collision
  rw [← avg_equiv e]
  apply avg_congr
  intro a
  exact avg_equiv e (fun a' => hit (f (e a)) (f a'))

omit [Fintype B] [Fintype T] in
theorem collision_injective_post (f : A → B) (g : B → T) (hg : Function.Injective g) :
    collision (fun a => g (f a)) = collision f := by
  simp only [collision, hit, hg.eq_iff]

omit [Fintype B] in
theorem collision_ignore [Nonempty T] (f : A → B) :
    collision (fun p : T × A => f p.2) = collision f := by
  simp [collision, avg_prod, avg_const]

theorem avg_diagonal [DecidableEq A] [Nonempty A] (f : A → ℝ) :
    avgE (fun x => avgE (fun y => if x = y then f x else 1)) =
      1 - 1 / (Fintype.card A : ℝ) + avgE f / Fintype.card A := by
  classical
  have hn : (Fintype.card A : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  have hi (x y : A) : (if x = y then f x else (1 : ℝ)) =
      1 + if x = y then f x - 1 else 0 := by split <;> ring
  simp_rw [hi, avg_add, avg_const]
  simp only [avgE, Finset.sum_ite_eq, Finset.mem_univ, ite_true, ← Finset.sum_div,
    Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
  field_simp
  ring

/-- Splitting a fiber into `card T` parts costs at most that factor. -/
theorem collision_prefix (f : A → B × T) :
    collision (fun a => (f a).1) ≤ (Fintype.card T : ℝ) * collision f := by
  classical
  have hm (b : B) : mass (fun a => (f a).1) b = ∑ t : T, mass f (b, t) := by
    unfold mass
    rw [← avg_sum]
    apply avg_congr
    intro a
    by_cases h : (f a).1 = b <;> simp [hit, Prod.ext_iff, h]
  rw [collision_eq_sum_mass_sq, collision_eq_sum_mass_sq, Fintype.sum_prod_type]
  simp_rw [hm, Finset.mul_sum]
  apply Finset.sum_le_sum
  intro b _
  have h := Finset.sum_mul_sq_le_sq_mul_sq (R := ℝ) Finset.univ
    (fun t => mass f (b, t)) (fun _ => 1)
  simpa [mul_comm, Finset.mul_sum] using h

end FiniteAverages

abbrev Word (A : Type*) (n : ℕ) := Fin n → A
abbrev Source (q : ℕ) := Fin q × Fin q

variable {q m : ℕ}

/-- The operational output, with its length in the type. -/
def outWord (enc : CausalEncoder q m) (s : enc.State) (i : Fin m) :
    {n : ℕ} → Word (Source q) n → Word (Fin q) n
  | 0, _ => Fin.elim0
  | _n + 1, u => Fin.cons (enc.out i s (u 0))
      (outWord enc (enc.step s (u 0)) i (Fin.tail u))

theorem outWord_list (enc : CausalEncoder q m) (s : enc.State) (i : Fin m)
    {n : ℕ} (u : Word (Source q) n) :
    List.ofFn (outWord enc s i u) = outList enc s i (List.ofFn u) := by
  induction n generalizing s with
  | zero => simp [outWord]
  | succ n ih =>
    rw [outWord, List.ofFn_cons, ih, List.ofFn_succ]
    rfl

@[simp] theorem outWord_cons (enc : CausalEncoder q m) (s : enc.State) (i : Fin m)
    {n : ℕ} (x : Source q) (u : Word (Source q) n) :
    outWord enc s i (Fin.cons x u) =
      Fin.cons (enc.out i s x) (outWord enc (enc.step s x) i u) := by
  simp [outWord]

theorem ofFn_snoc {A : Type*} {n : ℕ} (u : Word A n) (x : A) :
    List.ofFn (Fin.snoc u x) = List.ofFn u ++ [x] := by
  rw [List.ofFn_succ']
  simp

theorem outWord_snoc (enc : CausalEncoder q m) (s : enc.State) (i : Fin m)
    {n : ℕ} (u : Word (Source q) n) (x : Source q) :
    outWord enc s i (Fin.snoc u x) =
      Fin.snoc (outWord enc s i u) (enc.out i (applyList enc s (List.ofFn u)) x) := by
  apply List.ofFn_inj.mp
  rw [outWord_list, ofFn_snoc, outList_append, ofFn_snoc, outWord_list]
  simp

theorem avg_cons {A : Type*} [Fintype A] {n : ℕ} (f : Word A (n + 1) → ℝ) :
    avgE f = avgE (fun x => avgE (fun u => f (Fin.cons x u))) := by
  rw [← avg_equiv (Fin.consEquiv (fun _ : Fin (n + 1) => A)), avg_prod]
  rfl

theorem avg_snoc {A : Type*} [Fintype A] {n : ℕ} (f : Word A (n + 1) → ℝ) :
    avgE f = avgE (fun u => avgE (fun x => f (Fin.snoc u x))) := by
  rw [← avg_equiv (Fin.snocEquiv (fun _ : Fin (n + 1) => A)), avg_prod, avg_comm]
  rfl

/-- An endpoint decoder returns the first source symbol from two output words. -/
def PairWordDecoder (enc : CausalEncoder q m) (D : ℕ) (s : enc.State)
    (i j : Fin m) : Prop :=
  ∃ dec : Word (Fin q) (D + 1) × Word (Fin q) (D + 1) → Source q,
    ∀ u : Word (Source q) (D + 1), dec (outWord enc s i u, outWord enc s j u) = u 0

/-- Constancy of the first source symbol on each pair-output fiber. -/
def PairWordInjective (enc : CausalEncoder q m) (D : ℕ) (s : enc.State)
    (i j : Fin m) : Prop :=
  ∀ u v : Word (Source q) (D + 1),
    outWord enc s i u = outWord enc s i v →
    outWord enc s j u = outWord enc s j v → u 0 = v 0

theorem pairWordDecoder_iff (hq : 0 < q) (enc : CausalEncoder q m) (D : ℕ)
    (s : enc.State) (i j : Fin m) :
    PairWordDecoder enc D s i j ↔ PairWordInjective enc D s i j := by
  classical
  constructor
  · rintro ⟨dec, hd⟩ u v hi hj
    rw [← hd u, ← hd v, hi, hj]
  · intro h
    let z : Source q := (⟨0, hq⟩, ⟨0, hq⟩)
    let dec := fun p : Word (Fin q) (D + 1) × Word (Fin q) (D + 1) =>
      if hp : ∃ u, (outWord enc s i u, outWord enc s j u) = p
      then (Classical.choose hp) 0 else z
    refine ⟨dec, fun u => ?_⟩
    have hp : ∃ v, (outWord enc s i v, outWord enc s j v) =
        (outWord enc s i u, outWord enc s j u) := ⟨u, rfl⟩
    simp only [dec, dite_eq_left hp]
    exact h _ _ (congrArg Prod.fst (Classical.choose_spec hp))
      (congrArg Prod.snd (Classical.choose_spec hp))

theorem pairDecodable_iff (enc : CausalEncoder q m) (D : ℕ)
    (s : enc.State) (i j : Fin m) :
    PairDecodableD enc D s i j ↔ PairWordInjective enc D s i j := by
  constructor
  · intro h u v hi hj
    apply h (u 0) (v 0) (List.ofFn (Fin.tail u)) (List.ofFn (Fin.tail v))
      List.length_ofFn List.length_ofFn
    · have hh := congrArg List.ofFn hi
      rw [outWord_list, outWord_list, List.ofFn_succ (f := u), List.ofFn_succ (f := v)] at hh
      exact hh
    · have hh := congrArg List.ofFn hj
      rw [outWord_list, outWord_list, List.ofFn_succ (f := u), List.ofFn_succ (f := v)] at hh
      exact hh
  · intro h x y ta tb hta htb hi hj
    let a : Word (Source q) D := fun k => ta.get (Fin.cast hta.symm k)
    let b : Word (Source q) D := fun k => tb.get (Fin.cast htb.symm k)
    have rep (l : List (Source q)) {n : ℕ} (hl : l.length = n) :
        List.ofFn (fun k : Fin n => l.get (Fin.cast hl.symm k)) = l := by
      subst n
      exact List.ofFn_get l
    have ha : List.ofFn a = ta := rep ta hta
    have hb : List.ofFn b = tb := rep tb htb
    have heq (k : Fin m) (hk : outList enc s k (x :: ta) = outList enc s k (y :: tb)) :
        outWord enc s k (Fin.cons x a) = outWord enc s k (Fin.cons y b) := by
      apply List.ofFn_inj.mp
      simpa [outWord_list, List.ofFn_cons, ha, hb] using hk
    simpa using h (Fin.cons x a) (Fin.cons y b) (heq i hi) (heq j hj)

/-- At delay zero the endpoint condition is ordinary injectivity of the two outputs. -/
theorem pairWordDecoder_zero_iff (hq : 0 < q) (enc : CausalEncoder q m)
    (s : enc.State) (i j : Fin m) :
    PairWordDecoder enc 0 s i j ↔
      Function.Injective (fun x : Source q => (enc.out i s x, enc.out j s x)) := by
  rw [pairWordDecoder_iff hq]
  constructor
  · intro h x y he
    have h1 : enc.out i s x = enc.out i s y := congrArg Prod.fst he
    have h2 : enc.out j s x = enc.out j s y := congrArg Prod.snd he
    apply h (fun _ => x) (fun _ => y)
    · funext t
      fin_cases t
      simpa [outWord] using h1
    · funext t
      fin_cases t
      simpa [outWord] using h2
  · intro h u v hi hj
    apply h
    exact Prod.ext (by simpa [outWord] using congrFun hi 0)
      (by simpa [outWord] using congrFun hj 0)

/-- Pair decoding at every state; this is the sole decoding assumption. -/
def Decodes (enc : CausalEncoder q m) (D : ℕ) : Prop :=
  ∀ s : enc.State, ∀ i j : Fin m, i ≠ j → PairDecodableD enc D s i j

theorem decodes_iff_pairWordDecoders (hq : 0 < q) (enc : CausalEncoder q m) (D : ℕ) :
    Decodes enc D ↔ ∀ s : enc.State, ∀ i j : Fin m, i ≠ j → PairWordDecoder enc D s i j := by
  unfold Decodes
  simp only [pairWordDecoder_iff hq, pairDecodable_iff]

/-- Exact collision probability of stream `i` over `n` source symbols. -/
def C_i (enc : CausalEncoder q m) (n : ℕ) (s : enc.State) (i : Fin m) : ℝ :=
  collision (outWord enc s i (n := n))

/-- Sum of the stream collision probabilities. -/
def C (enc : CausalEncoder q m) (n : ℕ) (s : enc.State) : ℝ := ∑ i, C_i enc n s i

theorem C_lower (hq : 0 < q) (enc : CausalEncoder q m) (n : ℕ) (s : enc.State) :
    (m : ℝ) / (q : ℝ) ^ n ≤ C enc n s := by
  let : NeZero q := ⟨by omega⟩
  calc
    (m : ℝ) / (q : ℝ) ^ n = ∑ _i : Fin m, 1 / (q : ℝ) ^ n := by simp [div_eq_mul_inv]
    _ ≤ C enc n s := Finset.sum_le_sum fun i _ => by
      simpa [C_i, Fintype.card_fun] using collision_lower (outWord enc s i (n := n))

theorem C_bound (hq : 0 < q) (enc : CausalEncoder q m) (n : ℕ) (s : enc.State) :
    C enc n s ≤ m := by
  let : NeZero q := ⟨by omega⟩
  calc
    C enc n s ≤ ∑ _i : Fin m, (1 : ℝ) :=
      Finset.sum_le_sum fun i _ => collision_le_one _
    _ = m := by simp

/-- Prefix splitting: appending one q-ary output reduces collisions by at most q. -/
theorem C_i_prefix (hq : 0 < q) (enc : CausalEncoder q m) (n : ℕ)
    (s : enc.State) (i : Fin m) : C_i enc n s i ≤ (q : ℝ) * C_i enc (n + 1) s i := by
  let : NeZero q := ⟨by omega⟩
  let f : Source q × Word (Source q) n → Word (Fin q) n × Fin q := fun p =>
    (outWord enc s i p.2, enc.out i (applyList enc s (List.ofFn p.2)) p.1)
  have hl : collision (fun p => (f p).1) = C_i enc n s i := collision_ignore _
  have hr : collision f = C_i enc (n + 1) s i := by
    let e : Word (Fin q) n × Fin q ≃ Word (Fin q) (n + 1) :=
      (Equiv.prodComm _ _).trans (Fin.snocEquiv (fun _ => Fin q))
    calc
      collision f = collision (fun p => e (f p)) :=
        (collision_injective_post f e e.injective).symm
      _ = collision (fun p : Source q × Word (Source q) n => outWord enc s i (Fin.snoc p.2 p.1)) := by
        congr 1
        funext p
        exact (outWord_snoc enc s i p.2 p.1).symm
      _ = _ := collision_equiv (Fin.snocEquiv (fun _ => Source q)) _
  simpa only [hl, hr, Fintype.card_fin] using collision_prefix f

theorem C_prefix (hq : 0 < q) (enc : CausalEncoder q m) (n : ℕ) (s : enc.State) :
    C enc n s ≤ (q : ℝ) * C enc (n + 1) s := by
  simpa only [C, Finset.mul_sum] using
    Finset.sum_le_sum (s := Finset.univ) (fun i _ => C_i_prefix hq enc n s i)

/-- The integer-valued number of streams colliding on a particular pair. -/
def K (enc : CausalEncoder q m) (s : enc.State) {n : ℕ}
    (u v : Word (Source q) n) : ℝ := ∑ i, hit (outWord enc s i u) (outWord enc s i v)

theorem K_card (enc : CausalEncoder q m) (s : enc.State) {n : ℕ}
    (u v : Word (Source q) n) : K enc s u v =
      ((Finset.univ.filter (fun i : Fin m => outWord enc s i u = outWord enc s i v)).card : ℝ) := by
  calc
    K enc s u v = ∑ i : Fin m, if outWord enc s i u = outWord enc s i v then (1 : ℝ) else 0 := by
      apply Finset.sum_congr rfl
      intro i _
      by_cases h : outWord enc s i u = outWord enc s i v <;> simp [hit, h]
    _ = _ := Finset.sum_boole _ _

theorem C_eq_avg_K (enc : CausalEncoder q m) (n : ℕ) (s : enc.State) :
    C enc n s = avgE (fun u => avgE (fun v => K enc s (n := n) u v)) := by
  simp only [C, C_i, collision, K, avg_sum]

theorem K_same (enc : CausalEncoder q m) (s : enc.State) {n : ℕ}
    (x : Source q) (u v : Word (Source q) n) :
    K enc s (Fin.cons x u) (Fin.cons x v) = K enc (enc.step s x) u v := by
  unfold K
  apply Finset.sum_congr rfl
  intro i _
  by_cases h : outWord enc (enc.step s x) i u = outWord enc (enc.step s x) i v
  <;> simp [outWord_cons, hit, Fin.cons_inj, h]

theorem K_le_one {enc : CausalEncoder q m} {D : ℕ} (hd : Decodes enc D)
    (s : enc.State) (u v : Word (Source q) (D + 1)) (hne : u 0 ≠ v 0) :
    K enc s u v ≤ 1 := by
  classical
  have hc : (Finset.univ.filter (fun i : Fin m => outWord enc s i u = outWord enc s i v)).card ≤ 1 := by
    apply Finset.card_le_one.mpr
    intro i hi j hj
    by_contra hij
    exact hne ((pairDecodable_iff enc D s i j).mp (hd s i j hij) u v
      (Finset.mem_filter.mp hi).2 (Finset.mem_filter.mp hj).2)
  rw [K_card]
  exact_mod_cast hc

theorem C_split (enc : CausalEncoder q m) (D : ℕ) (s : enc.State) :
    C enc (D + 1) s = avgE (fun x => avgE (fun y =>
      avgE (fun u : Word (Source q) D => avgE (fun v : Word (Source q) D =>
        K enc s (Fin.cons x u) (Fin.cons y v))))) := by
  rw [C_eq_avg_K, avg_cons]
  apply avg_congr
  intro x
  simp_rw [avg_cons (fun v => K enc s (Fin.cons x _) v)]
  exact avg_comm _

/-- Pointwise version of the first-symbol split, before averaging over x and y. -/
theorem tail_collision_le (hq : 0 < q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (s : enc.State) (x y : Source q) :
    avgE (fun u : Word (Source q) D => avgE (fun v : Word (Source q) D =>
      K enc s (Fin.cons x u) (Fin.cons y v))) ≤
      if x = y then C enc D (enc.step s x) else 1 := by
  let : NeZero q := ⟨by omega⟩
  by_cases h : x = y
  · subst y
    simp only [ite_true, K_same, ← C_eq_avg_K]
    exact le_rfl
  · rw [ite_eq_right h]
    calc
      _ ≤ avgE (fun _u : Word (Source q) D => avgE (fun _v : Word (Source q) D => (1 : ℝ))) :=
        avg_mono fun u => avg_mono fun v => K_le_one hd s _ _ (by simpa using h)
      _ = 1 := by simp

theorem C_first_split_bound (hq : 0 < q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (s : enc.State) :
    C enc (D + 1) s ≤ 1 - 1 / (q : ℝ) ^ 2 +
      avgE (fun x : Source q => C enc D (enc.step s x)) / (q : ℝ) ^ 2 := by
  let : NeZero q := ⟨by omega⟩
  calc
    C enc (D + 1) s ≤ avgE (fun x => avgE (fun y : Source q =>
        if x = y then C enc D (enc.step s x) else 1)) := by
      rw [C_split]
      exact avg_mono fun x => avg_mono (tail_collision_le hq hd s x)
    _ = _ := by
      simpa [Source, Fintype.card_prod, pow_two] using
        avg_diagonal (fun x : Source q => C enc D (enc.step s x))

/-- Operationally derived finite-average collision recurrence. -/
theorem collision_recurrence (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (s : enc.State) :
    C enc (D + 1) s ≤ 1 - ((q : ℝ)⁻¹) ^ 2 + (q : ℝ)⁻¹ *
      avgE (fun x : Source q => C enc (D + 1) (enc.step s x)) := by
  have hqp : 0 < q := by omega
  have hqr : (0 : ℝ) < q := by exact_mod_cast hqp
  have hp := avg_mono (fun x : Source q => C_prefix hqp enc D (enc.step s x))
  rw [avg_mul] at hp
  have hb := C_first_split_bound hqp hd s
  have he : (q : ℝ) * avgE (fun x : Source q => C enc (D + 1) (enc.step s x)) /
      (q : ℝ) ^ 2 = (q : ℝ)⁻¹ * avgE (fun x : Source q => C enc (D + 1) (enc.step s x)) := by
    field_simp
  have ht := div_le_div_of_nonneg_right hp (sq_nonneg (q : ℝ))
  rw [he] at ht
  simpa [one_div, inv_pow] using le_trans hb (add_le_add_right ht _)

/-- The same recurrence after any finite operational history. -/
theorem collision_recurrence_history (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (s : enc.State) (h : List (Source q)) :
    C enc (D + 1) (applyList enc s h) ≤ 1 - ((q : ℝ)⁻¹) ^ 2 + (q : ℝ)⁻¹ *
      avgE (fun x : Source q => C enc (D + 1) (applyList enc s (h ++ [x]))) := by
  simpa [applyList_append] using collision_recurrence hq hd (applyList enc s h)

/-- On a finite state space the recurrence can be closed at a maximizing state. -/
theorem collision_fixed_bound (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (s : enc.State) : C enc (D + 1) s ≤ ((q : ℝ) + 1) / q := by
  classical
  let : NeZero q := ⟨by omega⟩
  have hqr : (1 : ℝ) < q := by exact_mod_cast (show 1 < q by omega)
  have hqpos : (0 : ℝ) < q := by linarith
  obtain ⟨t, _, ht⟩ := Finset.exists_max_image Finset.univ (C enc (D + 1))
    (show (Finset.univ : Finset enc.State).Nonempty from ⟨enc.init, Finset.mem_univ _⟩)
  have ha : avgE (fun x : Source q => C enc (D + 1) (enc.step t x)) ≤ C enc (D + 1) t :=
    CausalDelay.avgE_le (fun x => ht _ (Finset.mem_univ _))
  have hm := mul_le_mul_of_nonneg_left ha (le_of_lt (inv_pos.mpr hqpos))
  have hr := collision_recurrence hq hd t
  have hc : 0 < 1 - (q : ℝ)⁻¹ := by
    have hi : (q : ℝ)⁻¹ < 1 := (inv_lt_one₀ hqpos).mpr hqr
    linarith
  have he : (1 - (q : ℝ)⁻¹) * (((q : ℝ) + 1) / q) = 1 - ((q : ℝ)⁻¹) ^ 2 := by
    field_simp
    ring
  have hb : C enc (D + 1) t ≤ ((q : ℝ) + 1) / q := by nlinarith
  exact le_trans (ht s (Finset.mem_univ _)) hb

/-- The stream bound, with all collision hypotheses derived from the encoder. -/
theorem stream_bound (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) : m ≤ (q + 1) * q ^ D := by
  have hqpos : (0 : ℝ) < q := by exact_mod_cast (show 0 < q by omega)
  have hqne : (q : ℝ) ≠ 0 := ne_of_gt hqpos
  have hl := C_lower (show 0 < q by omega) enc (D + 1) enc.init
  have hu := collision_fixed_bound hq hd enc.init
  have h := (div_le_iff₀ (pow_pos hqpos (D + 1))).mp (le_trans hl hu)
  have he : (((q : ℝ) + 1) / q) * (q : ℝ) ^ (D + 1) = ((q : ℝ) + 1) * (q : ℝ) ^ D := by
    rw [pow_succ]
    field_simp
  rw [he] at h
  exact_mod_cast h

theorem saturated_ratio (hq : 0 < q) {D : ℕ} (hm : m = (q + 1) * q ^ D) :
    (m : ℝ) / (q : ℝ) ^ (D + 1) = ((q : ℝ) + 1) / q := by
  have hn : (q : ℝ) ≠ 0 := by exact_mod_cast (Nat.ne_of_gt hq)
  rw [hm]
  push_cast
  rw [pow_succ]
  field_simp

theorem collision_saturated (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) (s : enc.State) :
    C enc (D + 1) s = ((q : ℝ) + 1) / q := by
  apply le_antisymm (collision_fixed_bound hq hd s)
  rw [← saturated_ratio (show 0 < q by omega) hm]
  exact C_lower (by omega) enc _ s

/-- At stream saturation every individual stream attains the collision minimum. -/
theorem stream_collision_saturated (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) (s : enc.State) (i : Fin m) :
    C_i enc (D + 1) s i = 1 / (q : ℝ) ^ (D + 1) := by
  let : NeZero q := ⟨by omega⟩
  have hl (j : Fin m) : 1 / (q : ℝ) ^ (D + 1) ≤ C_i enc (D + 1) s j := by
    simpa [C_i, Fintype.card_fun] using collision_lower (outWord enc s j (n := D + 1))
  have he : (∑ _j : Fin m, 1 / (q : ℝ) ^ (D + 1)) = ∑ j, C_i enc (D + 1) s j := by
    change _ = C enc (D + 1) s
    rw [collision_saturated hq hd hm s, ← saturated_ratio (show 0 < q by omega) hm]
    simp [div_eq_mul_inv]
  exact ((Finset.sum_eq_sum_iff_of_le (fun j _ => hl j)).mp he i (Finset.mem_univ _)).symm

/-- Uniform length-(D+1) output words, expressed as exact equal fiber cardinalities. -/
theorem saturated_uniform_fibers (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) (s : enc.State)
    (i : Fin m) (w : Word (Fin q) (D + 1)) :
    (Finset.univ.filter (fun u : Word (Source q) (D + 1) => outWord enc s i u = w)).card =
      q ^ (D + 1) := by
  classical
  let : NeZero q := ⟨by omega⟩
  have hc : collision (outWord enc s i (n := D + 1)) =
      1 / (Fintype.card (Word (Fin q) (D + 1)) : ℝ) := by
    simpa [C_i, Fintype.card_fun] using stream_collision_saturated hq hd hm s i
  have hu := (collision_eq_lower_iff _).mp hc w
  rw [mass_card] at hu
  simp only [Word, Source, Fintype.card_fun, Fintype.card_prod, Fintype.card_fin,
    Nat.cast_pow, Nat.cast_mul, mul_pow] at hu
  have hp : (0 : ℝ) < (q : ℝ) ^ (D + 1) := by positivity
  have hn : (q : ℝ) ≠ 0 := by positivity
  field_simp at hu
  have he : ((Finset.univ.filter (fun u : Word (Source q) (D + 1) =>
      outWord enc s i u = w)).card : ℝ) = (q : ℝ) ^ (D + 1) := by nlinarith
  exact_mod_cast he

/-- The uniform-fiber conclusion stated entirely using the existing `outList`. -/
theorem saturated_uniform_outList (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) (s : enc.State)
    (i : Fin m) (w : Word (Fin q) (D + 1)) :
    (Finset.univ.filter (fun u : Word (Source q) (D + 1) =>
      outList enc s i (List.ofFn u) = List.ofFn w)).card = q ^ (D + 1) := by
  have he : (Finset.univ.filter (fun u : Word (Source q) (D + 1) =>
      outList enc s i (List.ofFn u) = List.ofFn w)) =
      Finset.univ.filter (fun u => outWord enc s i u = w) := by
    ext u
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, ← outWord_list, List.ofFn_inj]
  rw [he]
  exact saturated_uniform_fibers hq hd hm s i w

theorem saturated_output_surjective (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) (s : enc.State) : SurjOutAt enc s := by
  intro i d
  let w : Word (Fin q) (D + 1) := fun _ => d
  have hc := saturated_uniform_fibers hq hd hm s i w
  have hp : 0 < (Finset.univ.filter (fun u : Word (Source q) (D + 1) =>
      outWord enc s i u = w)).card := by rw [hc]; exact pow_pos (by omega) _
  obtain ⟨u, hu⟩ := Finset.card_pos.mp hp
  have he := congrFun (Finset.mem_filter.mp hu).2 (0 : Fin (D + 1))
  exact ⟨u 0, by simpa [outWord, w] using he⟩

/-- Equality in the averaged split forces every off-diagonal collision count to be one. -/
theorem saturated_K_eq_one (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) (s : enc.State)
    (x y : Source q) (hne : x ≠ y) (u v : Word (Source q) D) :
    K enc s (Fin.cons x u) (Fin.cons y v) = 1 := by
  let : NeZero q := ⟨by omega⟩
  have hqp : 0 < q := by omega
  have hqr : (0 : ℝ) < q := by exact_mod_cast hqp
  let F : Source q → Source q → ℝ := fun a b =>
    avgE (fun t : Word (Source q) D => avgE (fun t' : Word (Source q) D =>
      K enc s (Fin.cons a t) (Fin.cons b t')))
  let G : Source q → Source q → ℝ := fun a b =>
    if a = b then C enc D (enc.step s a) else 1
  have hFG (a b : Source q) : F a b ≤ G a b := tail_collision_le hqp hd s a b
  have hpre (a : Source q) : C enc D (enc.step s a) ≤ (q : ℝ) + 1 := by
    have h := C_prefix hqp enc D (enc.step s a)
    rw [collision_saturated hq hd hm] at h
    have he : (q : ℝ) * (((q : ℝ) + 1) / q) = (q : ℝ) + 1 := by field_simp
    rwa [he] at h
  have hG : avgE (fun a => avgE (G a)) ≤ ((q : ℝ) + 1) / q := by
    have he : avgE (fun a => avgE (G a)) =
        1 - 1 / (q : ℝ) ^ 2 + avgE (fun a => C enc D (enc.step s a)) / (q : ℝ) ^ 2 := by
      simpa [G, Source, Fintype.card_prod, pow_two] using
        avg_diagonal (fun a : Source q => C enc D (enc.step s a))
    rw [he]
    have ha := CausalDelay.avgE_le hpre
    have hb := div_le_div_of_nonneg_right ha (sq_nonneg (q : ℝ))
    have hid : 1 - 1 / (q : ℝ) ^ 2 + ((q : ℝ) + 1) / (q : ℝ) ^ 2 =
        ((q : ℝ) + 1) / q := by field_simp; ring
    linarith
  have hF : avgE (fun a => avgE (F a)) = ((q : ℝ) + 1) / q :=
    (C_split enc D s).symm.trans (collision_saturated hq hd hm s)
  have he : avgE (fun a => avgE (F a)) = avgE (fun a => avgE (G a)) := by
    apply le_antisymm (avg_mono fun a => avg_mono (hFG a))
    rw [hF]
    exact hG
  have hex := (avg_eq_iff (fun a => avg_mono (hFG a))).mp he x
  have hexy := (avg_eq_iff (hFG x)).mp hex y
  have hmean : F x y = 1 := by simpa [G, hne] using hexy
  exact avg_avg_eq_const _ 1
    (fun t t' => K_le_one hd s _ _ (by simpa using hne)) hmean u v

theorem saturated_exact_one_words (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) (s : enc.State)
    (x y : Source q) (hne : x ≠ y) (u v : Word (Source q) D) :
    ∃! i : Fin m, outWord enc s i (Fin.cons x u) = outWord enc s i (Fin.cons y v) := by
  have hk := saturated_K_eq_one hq hd hm s x y hne u v
  rw [K_card] at hk
  have hc : (Finset.univ.filter (fun i : Fin m =>
      outWord enc s i (Fin.cons x u) = outWord enc s i (Fin.cons y v))).card = 1 := by exact_mod_cast hk
  obtain ⟨i, hi⟩ := Finset.card_eq_one.mp hc
  refine ⟨i, ?_, ?_⟩
  · have hh : i ∈ Finset.univ.filter (fun j : Fin m =>
        outWord enc s j (Fin.cons x u) = outWord enc s j (Fin.cons y v)) := by rw [hi]; simp
    exact (Finset.mem_filter.mp hh).2
  · intro j hj
    have hh : j ∈ Finset.univ.filter (fun k : Fin m =>
        outWord enc s k (Fin.cons x u) = outWord enc s k (Fin.cons y v)) :=
      Finset.mem_filter.mpr ⟨Finset.mem_univ _, hj⟩
    rw [hi] at hh
    exact Finset.mem_singleton.mp hh

theorem saturated_exact_one (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) (s : enc.State) : ExactOneD enc D s := by
  intro x y hne ta tb hta htb
  let u : Word (Source q) D := fun k => ta.get (Fin.cast hta.symm k)
  let v : Word (Source q) D := fun k => tb.get (Fin.cast htb.symm k)
  have rep (l : List (Source q)) {n : ℕ} (hl : l.length = n) :
      List.ofFn (fun k : Fin n => l.get (Fin.cast hl.symm k)) = l := by
    subst n
    exact List.ofFn_get l
  have hu : List.ofFn u = ta := rep ta hta
  have hv : List.ofFn v = tb := rep tb htb
  have he (i : Fin m) : outWord enc s i (Fin.cons x u) = outWord enc s i (Fin.cons y v) ↔
      outList enc s i (x :: ta) = outList enc s i (y :: tb) := by
    rw [← List.ofFn_inj, outWord_list, outWord_list, List.ofFn_cons, List.ofFn_cons, hu, hv]
  obtain ⟨i, hi, huniq⟩ := saturated_exact_one_words hq hd hm s x y hne u v
  exact ⟨i, (he i).mp hi, fun j hj => huniq j ((he j).mpr hj)⟩

/-- Saturation is a theorem of pair decoding and maximal stream count. -/
theorem saturation_of_stream_equality (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) : SaturatedD enc D :=
  fun s => ⟨saturated_output_surjective hq hd hm s, saturated_exact_one hq hd hm s⟩

/-- All-delay operational memory bound.  No saturation property is assumed. -/
theorem operational_memory_lower_bound (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D) :
    q ^ (2 * D) ≤ Fintype.card enc.State :=
  memory_lower_bound_general hq enc (saturation_of_stream_equality hq hd hm)

/-- Both bounds directly from the existence of correct operational endpoint decoders. -/
theorem operational_bounds_of_decoders (hq : 2 ≤ q) {enc : CausalEncoder q m} {D : ℕ}
    (hdec : ∀ s : enc.State, ∀ i j : Fin m, i ≠ j → PairWordDecoder enc D s i j) :
    m ≤ (q + 1) * q ^ D ∧
      (m = (q + 1) * q ^ D → q ^ (2 * D) ≤ Fintype.card enc.State) := by
  have hd : Decodes enc D := (decodes_iff_pairWordDecoders (by omega) enc D).mpr hdec
  exact ⟨stream_bound hq hd, fun hm => operational_memory_lower_bound hq hd hm⟩

end
end NecessaryOrganizationMathlib.Round25.CausalOperationalCollision
