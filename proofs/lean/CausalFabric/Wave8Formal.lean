import Mathlib

/-!
# Wave-7 finite core: exact reachable supports and observation fibers

Orientation (DIRECTION.md, W8-I): which distinctions must an admissible
realization retain, and when do composition or observation lose them?
We specialize W7-D to two all-shared components, full masks and constant
outputs. Exact supports, coverage, functional charts and containment closure
remain explicit. W7-B uses arbitrary budget subfibers and observation maps.
Synchronous action pairing is supplied; it is not a primitive physical clock.
No geometric or sustained-generativity conclusion follows from these cores.
-/

namespace CausalFabric.Wave8Formal

namespace Tensor

/-- All actions are enabled. Disabled actions/output variation are outside
this declared specialization of W7-D. -/
structure System (Q A : Type*) where
  initial : Q
  step : Q → A → Q

namespace System

variable {Q A P B : Type*}

inductive Reach (S : System Q A) : Q → Prop
  | initial : Reach S S.initial
  | step {q a} : Reach S q → Reach S (S.step q a)

def tensor (S : System Q A) (T : System P B) : System (Q × P) (A × B) where
  initial := (S.initial, T.initial)
  step q a := (S.step q.1 a.1, T.step q.2 a.2)

theorem reach_map (S : System Q A) (T : System P A) (f : Q → P)
    (hi : f S.initial = T.initial)
    (hs : ∀ q a, f (S.step q a) = T.step (f q) a)
    {q} (h : S.Reach q) : T.Reach (f q) := by
  induction h with
  | initial => simpa only [hi] using (Reach.initial (S := T))
  | @step q a _ ih => simpa only [hs] using (Reach.step (a := a) ih)

theorem reach_tensor_projects (S : System Q A) (T : System P B)
    {q} (h : (S.tensor T).Reach q) : S.Reach q.1 ∧ T.Reach q.2 := by
  induction h with
  | initial => exact ⟨Reach.initial, Reach.initial⟩
  | step _ ih => exact ⟨Reach.step ih.1, Reach.step ih.2⟩

/-- Every pair of individually reachable states is jointly reachable. The
other inclusion always holds by `reach_tensor_projects`. -/
def ExactlySynchronized (S : System Q A) (T : System P B) : Prop :=
  ∀ q p, S.Reach q → T.Reach p → (S.tensor T).Reach (q, p)

theorem reach_tensor_iff (S : System Q A) (T : System P B)
    (h : S.ExactlySynchronized T) (q p) :
    (S.tensor T).Reach (q, p) ↔ S.Reach q ∧ T.Reach p :=
  ⟨S.reach_tensor_projects T, fun hp => h q p hp.1 hp.2⟩

/-- Stutters are identities on the actual state spaces being composed. -/
theorem synchronized_of_stutters (S : System Q A) (T : System P B)
    (e : A) (f : B) (he : ∀ q, S.step q e = q)
    (hf : ∀ p, T.step p f = p) : S.ExactlySynchronized T := by
  intro q p hq hp
  have left : (S.tensor T).Reach (q, T.initial) := by
    induction hq with
    | initial => exact Reach.initial
    | @step x a _ ih =>
      simpa only [tensor, hf] using (Reach.step (a := (a, f)) ih)
  induction hp with
  | initial => exact left
  | @step y b _ ih =>
    simpa only [tensor, he] using (Reach.step (a := (e, b)) ih)

end System

variable {Q A P B L R L' R' : Type*}

/-- Data for a two-component functional chart. The chart outside reachable
tuples has no operational meaning; the laws below concern reachable tuples. -/
structure Layout (S : System Q A) (L R : Type*) where
  initialL : L
  initialR : R
  stepL : L → A → L
  stepR : R → A → R
  supportL : L → Set Q
  supportR : R → Set Q
  chart : L × R → Q

namespace Layout

def machine {S : System Q A} (W : Layout S L R) : System (L × R) A where
  initial := (W.initialL, W.initialR)
  step t a := (W.stepL t.1 a, W.stepR t.2 a)

/-- Strict W7-D semantics in the full-mask/constant-output specialization.
Readiness and output constancy are automatic here; no exact-projection or
containment condition has been dropped. -/
structure Strict {S : System Q A} (W : Layout S L R) : Prop where
  nonemptyL : ∀ l, (W.supportL l).Nonempty
  nonemptyR : ∀ r, (W.supportR r).Nonempty
  distinctL : Function.Injective W.supportL
  distinctR : Function.Injective W.supportR
  coverL : ∀ q, ∃ l, q ∈ W.supportL l
  coverR : ∀ q, ∃ r, q ∈ W.supportR r
  closedL : ∀ l a q, q ∈ W.supportL l → S.step q a ∈ W.supportL (W.stepL l a)
  closedR : ∀ r a q, q ∈ W.supportR r → S.step q a ∈ W.supportR (W.stepR r a)
  initial : W.chart W.machine.initial = S.initial
  refine_step : ∀ t, W.machine.Reach t → ∀ a,
    W.chart (W.machine.step t a) = S.step (W.chart t) a
  exactL : ∀ l q, q ∈ W.supportL l ↔
    ∃ r, W.machine.Reach (l, r) ∧ W.chart (l, r) = q
  exactR : ∀ r q, q ∈ W.supportR r ↔
    ∃ l, W.machine.Reach (l, r) ∧ W.chart (l, r) = q

def Lossless {S : System Q A} (W : Layout S L R) : Prop :=
  ∀ l r q, (q ∈ W.supportL l ∧ q ∈ W.supportR r) ↔
    W.machine.Reach (l, r) ∧ W.chart (l, r) = q

theorem Strict.chart_reachable {S : System Q A} {W : Layout S L R}
    (hW : W.Strict) {t} (h : W.machine.Reach t) : S.Reach (W.chart t) := by
  induction h with
  | initial => rw [hW.initial]; exact System.Reach.initial
  | @step t a ht ih => rw [hW.refine_step t ht a]; exact System.Reach.step ih

/-- Exact projection plus support coverage rules out inaccessible residuals. -/
theorem Strict.all_residuals_reachable {S : System Q A} {W : Layout S L R}
    (hW : W.Strict) (q : Q) : S.Reach q := by
  obtain ⟨l, hl⟩ := hW.coverL q
  obtain ⟨r, hr, hq⟩ := (hW.exactL l q).mp hl
  rw [← hq]
  exact hW.chart_reachable hr

def product {S : System Q A} {T : System P B}
    (W : Layout S L R) (V : Layout T L' R') :
    Layout (S.tensor T) (L × L') (R × R') where
  initialL := (W.initialL, V.initialL)
  initialR := (W.initialR, V.initialR)
  stepL l a := (W.stepL l.1 a.1, V.stepL l.2 a.2)
  stepR r a := (W.stepR r.1 a.1, V.stepR r.2 a.2)
  supportL l := W.supportL l.1 ×ˢ V.supportL l.2
  supportR r := W.supportR r.1 ×ˢ V.supportR r.2
  chart t := (W.chart (t.1.1, t.2.1), V.chart (t.1.2, t.2.2))

theorem product_reach_iff {S : System Q A} {T : System P B}
    (W : Layout S L R) (V : Layout T L' R') (l : L × L') (r : R × R') :
    (W.product V).machine.Reach (l, r) ↔
    (W.machine.tensor V.machine).Reach ((l.1, r.1), (l.2, r.2)) := by
  constructor
  · exact System.reach_map (W.product V).machine (W.machine.tensor V.machine)
      (fun t => ((t.1.1, t.2.1), (t.1.2, t.2.2)))
      rfl (fun _ _ => rfl)
  · exact System.reach_map (W.machine.tensor V.machine) (W.product V).machine
      (fun t => ((t.1.1, t.2.1), (t.1.2, t.2.2)))
      rfl (fun _ _ => rfl)

theorem product_reach_of_sync {S : System Q A} {T : System P B}
    (W : Layout S L R) (V : Layout T L' R')
    (hs : W.machine.ExactlySynchronized V.machine) (l : L × L') (r : R × R') :
    (W.product V).machine.Reach (l, r) ↔
    W.machine.Reach (l.1, r.1) ∧ V.machine.Reach (l.2, r.2) := by
  rw [product_reach_iff, System.reach_tensor_iff _ _ hs]

/-- W7-D Proposition 3 for full masks and constant outputs. Synchronization
is required of the chosen local realizations, not just of the specifications. -/
theorem product_strict {S : System Q A} {T : System P B}
    {W : Layout S L R} {V : Layout T L' R'}
    (hW : W.Strict) (hV : V.Strict)
    (hs : W.machine.ExactlySynchronized V.machine) : (W.product V).Strict where
  nonemptyL l := (hW.nonemptyL l.1).prod (hV.nonemptyL l.2)
  nonemptyR r := (hW.nonemptyR r.1).prod (hV.nonemptyR r.2)
  distinctL := by
    intro l k heq
    have h := (Set.prod_eq_prod_iff_of_nonempty
      ((hW.nonemptyL l.1).prod (hV.nonemptyL l.2))).mp heq
    exact Prod.ext (hW.distinctL h.1) (hV.distinctL h.2)
  distinctR := by
    intro r k heq
    have h := (Set.prod_eq_prod_iff_of_nonempty
      ((hW.nonemptyR r.1).prod (hV.nonemptyR r.2))).mp heq
    exact Prod.ext (hW.distinctR h.1) (hV.distinctR h.2)
  coverL q := by
    obtain ⟨l, hl⟩ := hW.coverL q.1
    obtain ⟨k, hk⟩ := hV.coverL q.2
    exact ⟨(l, k), hl, hk⟩
  coverR q := by
    obtain ⟨r, hr⟩ := hW.coverR q.1
    obtain ⟨k, hk⟩ := hV.coverR q.2
    exact ⟨(r, k), hr, hk⟩
  closedL l a q h := ⟨hW.closedL l.1 a.1 q.1 h.1, hV.closedL l.2 a.2 q.2 h.2⟩
  closedR r a q h := ⟨hW.closedR r.1 a.1 q.1 h.1, hV.closedR r.2 a.2 q.2 h.2⟩
  initial := Prod.ext hW.initial hV.initial
  refine_step t ht a := by
    have hp := (product_reach_of_sync W V hs t.1 t.2).mp ht
    exact Prod.ext (hW.refine_step _ hp.1 a.1) (hV.refine_step _ hp.2 a.2)
  exactL l q := by
    change (q.1 ∈ W.supportL l.1 ∧ q.2 ∈ V.supportL l.2) ↔
      ∃ r : R × R', (W.product V).machine.Reach (l, r) ∧
        (W.chart (l.1, r.1), V.chart (l.2, r.2)) = q
    simp only [product_reach_of_sync W V hs]
    constructor
    · rintro ⟨h₁, h₂⟩
      obtain ⟨r, hr, hq⟩ := (hW.exactL _ _).mp h₁
      obtain ⟨r', hr', hq'⟩ := (hV.exactL _ _).mp h₂
      exact ⟨(r, r'), ⟨hr, hr'⟩, Prod.ext hq hq'⟩
    · rintro ⟨r, ⟨hr, hr'⟩, heq⟩
      exact ⟨(hW.exactL _ _).mpr ⟨r.1, hr, congrArg Prod.fst heq⟩,
        (hV.exactL _ _).mpr ⟨r.2, hr', congrArg Prod.snd heq⟩⟩
  exactR r q := by
    change (q.1 ∈ W.supportR r.1 ∧ q.2 ∈ V.supportR r.2) ↔
      ∃ l : L × L', (W.product V).machine.Reach (l, r) ∧
        (W.chart (l.1, r.1), V.chart (l.2, r.2)) = q
    simp only [product_reach_of_sync W V hs]
    constructor
    · rintro ⟨h₁, h₂⟩
      obtain ⟨l, hl, hq⟩ := (hW.exactR _ _).mp h₁
      obtain ⟨l', hl', hq'⟩ := (hV.exactR _ _).mp h₂
      exact ⟨(l, l'), ⟨hl, hl'⟩, Prod.ext hq hq'⟩
    · rintro ⟨l, ⟨hl, hl'⟩, heq⟩
      exact ⟨(hW.exactR _ _).mpr ⟨l.1, hl, congrArg Prod.fst heq⟩,
        (hV.exactR _ _).mpr ⟨l.2, hl', congrArg Prod.snd heq⟩⟩

theorem product_lossless {S : System Q A} {T : System P B}
    {W : Layout S L R} {V : Layout T L' R'}
    (hW : W.Lossless) (hV : V.Lossless)
    (hs : W.machine.ExactlySynchronized V.machine) : (W.product V).Lossless := by
  intro l r q
  change ((q.1 ∈ W.supportL l.1 ∧ q.2 ∈ V.supportL l.2) ∧
    (q.1 ∈ W.supportR r.1 ∧ q.2 ∈ V.supportR r.2)) ↔
    (W.product V).machine.Reach (l, r) ∧
      (W.chart (l.1, r.1), V.chart (l.2, r.2)) = q
  rw [product_reach_of_sync W V hs]
  constructor
  · rintro ⟨⟨h₁, h₂⟩, ⟨h₃, h₄⟩⟩
    have hw := (hW _ _ _).mp ⟨h₁, h₃⟩
    have hv := (hV _ _ _).mp ⟨h₂, h₄⟩
    exact ⟨⟨hw.1, hv.1⟩, Prod.ext hw.2 hv.2⟩
  · rintro ⟨⟨hr, hr'⟩, heq⟩
    have hw := (hW _ _ _).mpr ⟨hr, congrArg Prod.fst heq⟩
    have hv := (hV _ _ _).mpr ⟨hr', congrArg Prod.snd heq⟩
    exact ⟨⟨hw.1, hv.1⟩, ⟨hw.2, hv.2⟩⟩

theorem profile_bounds (n₀ n₁ m₀ m₁ : ℕ) :
    max (n₀ * m₀) (n₁ * m₁) ≤ max n₀ n₁ * max m₀ m₁ ∧
    n₀ * m₀ + n₁ * m₁ ≤ (n₀ + n₁) * (m₀ + m₁) := by
  constructor
  · exact max_le (Nat.mul_le_mul (le_max_left _ _) (le_max_left _ _))
      (Nat.mul_le_mul (le_max_right _ _) (le_max_right _ _))
  · nlinarith

theorem product_profile [Fintype L] [Fintype R] [Fintype L'] [Fintype R'] :
    Fintype.card (L × L') = Fintype.card L * Fintype.card L' ∧
    Fintype.card (R × R') = Fintype.card R * Fintype.card R' := by
  simp

/-- Canonical singleton supports, used only when all residuals are reachable. -/
def canonical (S : System Q A) : Layout S Q Q where
  initialL := S.initial
  initialR := S.initial
  stepL := S.step
  stepR := S.step
  supportL q := {q}
  supportR q := {q}
  chart := Prod.fst

theorem canonical_reach_iff (S : System Q A) (l r : Q) :
    (canonical S).machine.Reach (l, r) ↔ l = r ∧ S.Reach l := by
  constructor
  · have h : ∀ t, (canonical S).machine.Reach t → t.1 = t.2 ∧ S.Reach t.1 := by
      intro t ht
      induction ht with
      | initial => exact ⟨rfl, System.Reach.initial⟩
      | @step t a _ ih =>
        exact ⟨congrArg (fun q => S.step q a) ih.1, System.Reach.step ih.2⟩
    exact h _
  · rintro ⟨rfl, hl⟩
    exact System.reach_map S (canonical S).machine (fun q => (q, q))
      rfl (fun _ _ => rfl) hl

theorem canonical_strict (S : System Q A) (hS : ∀ q, S.Reach q) :
    (canonical S).Strict where
  nonemptyL _ := Set.singleton_nonempty _
  nonemptyR _ := Set.singleton_nonempty _
  distinctL := Set.singleton_injective
  distinctR := Set.singleton_injective
  coverL q := ⟨q, rfl⟩
  coverR q := ⟨q, rfl⟩
  closedL _ _ _ h := congrArg (fun q => S.step q _) h
  closedR _ _ _ h := congrArg (fun q => S.step q _) h
  initial := rfl
  refine_step _ _ _ := rfl
  exactL l q := by
    change q = l ↔ ∃ r, (canonical S).machine.Reach (l, r) ∧ l = q
    simp only [canonical_reach_iff, hS, and_true]
    simp [eq_comm]
  exactR r q := by
    change q = r ↔ ∃ l, (canonical S).machine.Reach (l, r) ∧ l = q
    simp only [canonical_reach_iff, hS, and_true]
    simp [eq_comm]

theorem canonical_lossless (S : System Q A) (hS : ∀ q, S.Reach q) :
    (canonical S).Lossless := by
  intro l r q
  change (q = l ∧ q = r) ↔ (canonical S).machine.Reach (l, r) ∧ l = q
  simp only [canonical_reach_iff, hS, and_true]
  constructor
  · rintro ⟨h₁, h₂⟩; exact ⟨h₁.symm.trans h₂, h₁.symm⟩
  · rintro ⟨h₁, h₂⟩; exact ⟨h₂.symm, h₂.symm.trans h₁⟩

end Layout

def collapse : System Bool Unit where
  initial := false
  step _ _ := true

theorem collapse_reachable (q : Bool) : collapse.Reach q := by
  cases q with
  | false => exact System.Reach.initial
  | true => exact System.Reach.step (a := ()) System.Reach.initial

theorem collapse_tensor_reach_iff (q : Bool × Bool) :
    (collapse.tensor collapse).Reach q ↔ q.1 = q.2 := by
  constructor
  · intro h
    induction h with
    | initial => rfl
    | step => rfl
  · rcases q with ⟨x, y⟩
    intro h
    cases h
    cases x with
    | false => exact System.Reach.initial
    | true => exact System.Reach.step (a := ((), ())) System.Reach.initial

/-- The full residual square has two inaccessible cross residuals. -/
theorem collapse_tensor_empty_fiber (W : Layout (collapse.tensor collapse) L R) :
    ¬ W.Strict := by
  intro h
  have hbad := (collapse_tensor_reach_iff (false, true)).mp
    (h.all_residuals_reachable (false, true))
  cases hbad

def singletonLayout : Layout collapse Bool Bool where
  initialL := false
  initialR := false
  stepL _ _ := true
  stepR _ _ := true
  supportL b := {b}
  supportR b := {b}
  chart := Prod.fst

theorem singleton_reach_iff (l r : Bool) :
    singletonLayout.machine.Reach (l, r) ↔ l = r := by
  constructor
  · intro h
    have hd : ∀ t, singletonLayout.machine.Reach t → t.1 = t.2 := by
      intro t ht
      induction ht with
      | initial => rfl
      | step => rfl
    exact hd _ h
  · intro h
    cases h
    cases l with
    | false => exact System.Reach.initial
    | true => exact System.Reach.step (a := ()) System.Reach.initial

theorem singleton_strict : singletonLayout.Strict where
  nonemptyL _ := Set.singleton_nonempty _
  nonemptyR _ := Set.singleton_nonempty _
  distinctL := Set.singleton_injective
  distinctR := Set.singleton_injective
  coverL q := ⟨q, rfl⟩
  coverR q := ⟨q, rfl⟩
  closedL _ _ _ _ := rfl
  closedR _ _ _ _ := rfl
  initial := rfl
  refine_step _ _ _ := rfl
  exactL l q := by
    change q = l ↔ ∃ r, singletonLayout.machine.Reach (l, r) ∧ l = q
    simp only [singleton_reach_iff]
    simp [eq_comm]
  exactR r q := by
    change q = r ↔ ∃ l, singletonLayout.machine.Reach (l, r) ∧ l = q
    simp only [singleton_reach_iff]
    simp [eq_comm]

theorem singleton_lossless : singletonLayout.Lossless := by
  intro l r q
  change (q = l ∧ q = r) ↔ singletonLayout.machine.Reach (l, r) ∧ l = q
  rw [singleton_reach_iff]
  constructor
  · rintro ⟨h₁, h₂⟩; exact ⟨h₁.symm.trans h₂, h₁.symm⟩
  · rintro ⟨h₁, h₂⟩; exact ⟨h₂.symm, h₂.symm.trans h₁⟩

/-- Nonempty factors are insufficient for synchronous product realizability. -/
theorem tensor_counterexample :
    singletonLayout.Strict ∧ singletonLayout.Lossless ∧
    (∀ q, collapse.Reach q) ∧
    ¬ collapse.ExactlySynchronized collapse ∧
    (∀ (W : Layout (collapse.tensor collapse) L R), ¬ W.Strict) := by
  refine ⟨singleton_strict, singleton_lossless, collapse_reachable, ?_,
    collapse_tensor_empty_fiber⟩
  intro hs
  have h := (collapse_tensor_reach_iff (false, true)).mp
    (hs false true (collapse_reachable false) (collapse_reachable true))
  cases h

/-- Add an implemented identity action (false) to the collapse example. -/
def stutteringCollapse : System Bool Bool where
  initial := false
  step q a := q || a

theorem stuttering_reachable (q : Bool) : stutteringCollapse.Reach q := by
  cases q with
  | false => exact System.Reach.initial
  | true => exact System.Reach.step (a := true) System.Reach.initial

def stutteringLayout := Layout.canonical stutteringCollapse

theorem stuttering_synchronized :
    stutteringLayout.machine.ExactlySynchronized stutteringLayout.machine := by
  apply System.synchronized_of_stutters _ _ false false
  · intro q; cases q; simp [stutteringLayout, Layout.canonical, Layout.machine, stutteringCollapse]
  · intro q; cases q; simp [stutteringLayout, Layout.canonical, Layout.machine, stutteringCollapse]

/-- The conditional tensor theorem has a finite nontrivial positive instance:
both factors have two residuals, the product has four, including the cross pair. -/
theorem synchronized_product_witness :
    stutteringLayout.Strict ∧ stutteringLayout.Lossless ∧
    (stutteringLayout.product stutteringLayout).Strict ∧
    (stutteringLayout.product stutteringLayout).Lossless ∧
    (stutteringCollapse.tensor stutteringCollapse).Reach (false, true) := by
  have h := Layout.canonical_strict stutteringCollapse stuttering_reachable
  have hl := Layout.canonical_lossless stutteringCollapse stuttering_reachable
  refine ⟨h, hl, Layout.product_strict h h stuttering_synchronized,
    Layout.product_lossless hl hl stuttering_synchronized, ?_⟩
  exact System.Reach.step (a := (false, true)) System.Reach.initial

end Tensor

namespace Fibers

variable {X O V : Type*}

/-- `F` is an already declared task/budget subfiber. Forcing includes
nonemptiness, so an obstruction cannot force every functional vacuously. -/
def Forced (F : Set X) (G : X → V) : Prop :=
  F.Nonempty ∧ ∀ x ∈ F, ∀ y ∈ F, G x = G y

def Recoverable (F : Set X) (obs : X → O) (G : X → V) : Prop :=
  ∀ x ∈ F, ∀ y ∈ F, obs x = obs y → G x = G y

def Factors (F : Set X) (obs : X → O) (G : X → V) : Prop :=
  ∃ g : O → V, ∀ x ∈ F, g (obs x) = G x

/-- Recoverability is exactly observation factorization on a nonempty fiber.
Values away from `obs '' F` are chosen arbitrarily from one fiber member. -/
theorem recoverable_iff_factors (F : Set X) (obs : X → O) (G : X → V)
    (hF : F.Nonempty) : Recoverable F obs G ↔ Factors F obs G := by
  classical
  constructor
  · intro h
    obtain ⟨x₀, hx₀⟩ := hF
    let g : O → V := fun o =>
      if ho : ∃ x, x ∈ F ∧ obs x = o then G (Classical.choose ho) else G x₀
    refine ⟨g, ?_⟩
    intro x hx
    have ho : ∃ y, y ∈ F ∧ obs y = obs x := ⟨x, hx, rfl⟩
    simp only [g, dite_eq_left ho]
    exact h _ (Classical.choose_spec ho).1 x hx (Classical.choose_spec ho).2
  · rintro ⟨g, hg⟩ x hx y hy heq
    rw [← hg x hx, ← hg y hy, heq]

theorem forced_recoverable {F : Set X} {obs : X → O} {G : X → V}
    (h : Forced F G) : Recoverable F obs G :=
  fun x hx y hy _ => h.2 x hx y hy

/-- W7-B Theorem 1.1: the observation factor must also be constant over the
observed profiles. Recoverability alone is insufficient for a task fiber. -/
theorem forcing_decomposition (F : Set X) (obs : X → O) (G : X → V)
    (hF : F.Nonempty) : Forced F G ↔
    ∃ g : O → V, (∀ x ∈ F, g (obs x) = G x) ∧
      ∀ o ∈ obs '' F, ∀ p ∈ obs '' F, g o = g p := by
  constructor
  · intro h
    obtain ⟨g, hg⟩ := (recoverable_iff_factors F obs G hF).mp (forced_recoverable h)
    refine ⟨g, hg, ?_⟩
    rintro o ⟨x, hx, rfl⟩ p ⟨y, hy, rfl⟩
    rw [hg x hx, hg y hy]
    exact h.2 x hx y hy
  · rintro ⟨g, hg, hc⟩
    refine ⟨hF, ?_⟩
    intro x hx y hy
    rw [← hg x hx, ← hg y hy]
    exact hc _ ⟨x, hx, rfl⟩ _ ⟨y, hy, rfl⟩

theorem exact_observation_forcing_iff (F : Set X) (obs : X → O) (G : X → V)
    (hF : F.Nonempty) (hc : ∀ x ∈ F, ∀ y ∈ F, obs x = obs y) :
    Forced F G ↔ Recoverable F obs G := by
  refine ⟨forced_recoverable, fun h => ⟨hF, ?_⟩⟩
  intro x hx y hy
  exact h x hx y hy (hc x hx y hy)

/-- W7-B Proposition 1.2: arbitrary predicates can select any attained value. -/
theorem selection_triviality (G : X → V) (x : X) :
    Forced {y | G y = G x} G :=
  ⟨⟨x, rfl⟩, fun _ hx _ hy => hx.trans hy.symm⟩

/-- Observation-defined tasks are saturated only inside the declared budget. -/
def ObservationClosed (budget F : Set X) (obs : X → O) : Prop :=
  ∀ x ∈ F, ∀ y ∈ budget, obs y = obs x → y ∈ F

theorem nonforcing_of_indistinguishable {budget F : Set X} {obs : X → O}
    {G : X → V} (hF : ObservationClosed budget F obs)
    {x y} (hx : x ∈ F) (hy : y ∈ budget) (ho : obs y = obs x)
    (hg : G x ≠ G y) : ¬ Forced F G := by
  intro h
  exact hg (h.2 x hx y (hF x hx y hy ho))

/-- A global selection may distinguish observations that a local task cannot. -/
theorem selection_not_observation_closed {obs : X → O} {G : X → V}
    {x y} (ho : obs y = obs x) (hg : G x ≠ G y) :
    ¬ ObservationClosed Set.univ {z | G z = G x} obs := by
  intro h
  exact hg (h x rfl y (Set.mem_univ y) ho).symm

theorem recoverable_not_forced_witness :
    Recoverable (Set.univ : Set Bool) id id ∧
    ¬ Forced (Set.univ : Set Bool) id := by
  refine ⟨fun _ _ _ _ h => h, ?_⟩
  intro h
  have heq := h.2 false (Set.mem_univ _) true (Set.mem_univ _)
  cases heq

theorem empty_not_forced (G : X → V) : ¬ Forced ∅ G := by
  rintro ⟨⟨x, hx⟩, _⟩
  exact hx

namespace Views

/-- Portless recursive views: labels at depth zero, then a root label and
the multiset of neighbors' views. Backtracking walks are retained. -/
def View : ℕ → Type
  | 0 => Bool
  | n + 1 => Bool × Multiset (View n)

def rootedView {U : Type*} (neighbors : U → Finset U) (color : U → Bool) :
    (n : ℕ) → U → View n
  | 0, v => color v
  | n + 1, v => (color v, (neighbors v).val.map (rootedView neighbors color n))

def regularView (d : ℕ) (c : Bool) : (n : ℕ) → View n
  | 0 => c
  | n + 1 => (c, Multiset.replicate d (regularView d c n))

theorem uniform_regular_views {U : Type*} (neighbors : U → Finset U)
    (d : ℕ) (hd : ∀ v, (neighbors v).card = d) (c : Bool) (n : ℕ) (v : U) :
    rootedView neighbors (fun _ => c) n v = regularView d c n := by
  induction n generalizing v with
  | zero => rfl
  | succ n ih =>
    change (c, (neighbors v).val.map (rootedView neighbors (fun _ => c) n)) =
      (c, Multiset.replicate d (regularView d c n))
    have hf : rootedView neighbors (fun _ => c) n = fun _ => regularView d c n :=
      funext ih
    rw [hf, Multiset.map_const']
    exact congrArg (fun k => (c, Multiset.replicate k (regularView d c n))) (hd v)

/-- Deduplicated views intentionally omit the number of vertices. -/
def viewSet {U : Type*} (neighbors : U → Finset U) (c : Bool) (n : ℕ) : Set (View n) :=
  Set.range (rootedView neighbors (fun _ => c) n)

theorem regular_viewSet {U : Type*} [Nonempty U] (neighbors : U → Finset U)
    (d : ℕ) (hd : ∀ v, (neighbors v).card = d) (c : Bool) (n : ℕ) :
    viewSet neighbors c n = {regularView d c n} := by
  unfold viewSet
  simp only [funext (uniform_regular_views neighbors d hd c n)]
  exact Set.range_const

def triangle : Fin 3 → Finset (Fin 3) := ![{1, 2}, {0, 2}, {0, 1}]
def hexagon : Fin 6 → Finset (Fin 6) := ![{1, 5}, {0, 2}, {1, 3}, {2, 4}, {3, 5}, {0, 4}]

theorem cycle_degrees : (∀ v, (triangle v).card = 2) ∧
    (∀ v, (hexagon v).card = 2) := by decide

theorem cycle_simple_symmetric :
    (∀ v, v ∉ triangle v) ∧ (∀ v w, v ∈ triangle w ↔ w ∈ triangle v) ∧
    (∀ v, v ∉ hexagon v) ∧ (∀ v w, v ∈ hexagon w ↔ w ∈ hexagon v) := by decide

theorem cycle_views_equal (n : ℕ) (c : Bool) :
    viewSet triangle c n = viewSet hexagon c n := by
  rw [regular_viewSet triangle 2 cycle_degrees.1,
    regular_viewSet hexagon 2 cycle_degrees.2]

/-- False selects C3, true selects C6; both lie in this declared budget. -/
def observation (n : ℕ) (b : Bool) : Set (View n) :=
  if b then viewSet hexagon false n else viewSet triangle false n

def vertexCount (b : Bool) : ℕ := if b then 6 else 3

theorem cycle_task_nonforcing (n : ℕ) (task : Set (View n) → Prop)
    (h : task (observation n false)) :
    ¬ Forced {b | task (observation n b)} vertexCount := by
  have heq : observation n true = observation n false := by
    simpa only [observation, Bool.false_eq_true, ↓reduceIte] using
      (cycle_views_equal n false).symm
  have hc : ObservationClosed Set.univ {b | task (observation n b)} (observation n) := by
    intro x hx y _ hobs
    change task (observation n y)
    rwa [hobs]
  exact nonforcing_of_indistinguishable hc h (Set.mem_univ _) heq (by decide)

/-- All-depth equality is a proof, not an inference from a finite scan. -/
theorem view_local_witness (n : ℕ) :
    observation n false = observation n true ∧
    vertexCount false ≠ vertexCount true ∧
    ¬ Recoverable (Set.univ : Set Bool) (observation n) vertexCount ∧
    ¬ Forced (Set.univ : Set Bool) vertexCount := by
  have ho : observation n false = observation n true := cycle_views_equal n false
  have hg : vertexCount false ≠ vertexCount true := by decide
  refine ⟨ho, hg, ?_, ?_⟩
  · intro h; exact hg (h false (Set.mem_univ _) true (Set.mem_univ _) ho)
  · intro h; exact hg (h.2 false (Set.mem_univ _) true (Set.mem_univ _))

end Views

end Fibers

end CausalFabric.Wave8Formal
