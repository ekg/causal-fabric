import Mathlib

/-!
# Round-28 finite asynchronous distributed realization

Two-component finite asynchronous networks with local partial guarded
transitions, private/shared action participation masks, local state pairs and
an arbitrary observation protocol.  A disabled action is a total self-loop;
there is no global clock, simultaneous global update or scheduler state.

The main results are the sound-and-complete refinement-map criterion for
realizing a finite deterministic Moore specification, the cardinality
inequality showing that reachable global configurations may refine
specification residual classes (they need not be in bijection), and a
non-vacuous two-component parity-flip instance where the refinement map is
provably non-injective.
-/

namespace NecessaryOrganizationMathlib
namespace Round28
namespace CausalDistributedRealization

universe u v w

structure Spec (A : Type u) (O : Type v) (Q : Type w) [Fintype Q] [DecidableEq Q] where
  init : Q
  step : Q → A → Q
  obs : Q → O

namespace Spec

variable {A : Type u} {O : Type v} {Q : Type w} [Fintype Q] [DecidableEq Q]

def run (S : Spec A O Q) (q : Q) : List A → Q
  | [] => q
  | a :: l => run S (S.step q a) l

def postTrace (S : Spec A O Q) (q : Q) : List A → List O
  | [] => []
  | a :: l => S.obs (S.step q a) :: postTrace S (S.step q a) l

@[simp] lemma run_nil (S : Spec A O Q) (q : Q) : S.run q [] = q := rfl
@[simp] lemma run_cons (S : Spec A O Q) (q : Q) (a : A) (l : List A) :
    S.run q (a :: l) = S.run (S.step q a) l := rfl
@[simp] lemma postTrace_nil (S : Spec A O Q) (q : Q) : S.postTrace q [] = [] := rfl
@[simp] lemma postTrace_cons (S : Spec A O Q) (q : Q) (a : A) (l : List A) :
    S.postTrace q (a :: l) = S.obs (S.step q a) :: S.postTrace (S.step q a) l := rfl

theorem run_append (S : Spec A O Q) (q : Q) (u v : List A) :
    S.run q (u ++ v) = S.run (S.run q u) v := by
  induction u generalizing q with
  | nil => simp
  | cons a u ih => simp [run, ih]

theorem postTrace_append (S : Spec A O Q) (q : Q) (u v : List A) :
    S.postTrace q (u ++ v) = S.postTrace q u ++ S.postTrace (S.run q u) v := by
  induction u generalizing q with
  | nil => simp
  | cons a u ih => simp [postTrace, run, ih]

def ResidualEquiv (S : Spec A O Q) (q r : Q) : Prop :=
  S.obs q = S.obs r ∧ ∀ l : List A, S.postTrace q l = S.postTrace r l

lemma residualEquiv_refl (S : Spec A O Q) (q : Q) : S.ResidualEquiv q q :=
  ⟨rfl, fun _ => rfl⟩

lemma residualEquiv_symm (S : Spec A O Q) {q r : Q} (h : S.ResidualEquiv q r) :
    S.ResidualEquiv r q :=
  ⟨h.1.symm, fun l => (h.2 l).symm⟩

lemma residualEquiv_trans (S : Spec A O Q) {q r t : Q}
    (h1 : S.ResidualEquiv q r) (h2 : S.ResidualEquiv r t) : S.ResidualEquiv q t :=
  ⟨h1.1.trans h2.1, fun l => (h1.2 l).trans (h2.2 l)⟩

lemma residual_step (S : Spec A O Q) {q r : Q} (h : S.ResidualEquiv q r) (a : A) :
    S.ResidualEquiv (S.step q a) (S.step r a) := by
  constructor
  · have hh := h.2 [a]
    simp [postTrace] at hh
    exact hh
  · intro l
    have hh := h.2 (a :: l)
    simp [postTrace] at hh
    exact hh.2

lemma residual_out (S : Spec A O Q) {q r : Q} (h : S.ResidualEquiv q r) :
    S.obs q = S.obs r := h.1

def residualSetoid (S : Spec A O Q) : Setoid Q where
  r := S.ResidualEquiv
  iseqv := ⟨S.residualEquiv_refl, fun h => S.residualEquiv_symm h,
    fun h1 h2 => S.residualEquiv_trans h1 h2⟩

abbrev Quot (S : Spec A O Q) : Type w := Quotient S.residualSetoid

noncomputable def quotStep (S : Spec A O Q) (a : A) : S.Quot → S.Quot :=
  Quotient.map (fun q => S.step q a) (fun q r h => S.residual_step h a)

noncomputable def quotObs (S : Spec A O Q) : S.Quot → O :=
  Quotient.lift S.obs (fun q r h => S.residual_out h)

@[simp] lemma quotStep_mk (S : Spec A O Q) (q : Q) (a : A) :
    S.quotStep a ⟦q⟧ = ⟦S.step q a⟧ := rfl

@[simp] lemma quotObs_mk (S : Spec A O Q) (q : Q) : S.quotObs ⟦q⟧ = S.obs q := rfl

noncomputable instance quotFinite (S : Spec A O Q) : Finite S.Quot :=
  Finite.of_surjective (Quotient.mk S.residualSetoid) Quotient.mk_surjective

noncomputable def quotFintype (S : Spec A O Q) : Fintype S.Quot := Fintype.ofFinite _

noncomputable def quotRun (S : Spec A O Q) (q : S.Quot) : List A → S.Quot
  | [] => q
  | a :: l => quotRun S (S.quotStep a q) l

noncomputable def quotPostTrace (S : Spec A O Q) (q : S.Quot) : List A → List O
  | [] => []
  | a :: l => S.quotObs (S.quotStep a q) :: S.quotPostTrace (S.quotStep a q) l

lemma quotRun_mk (S : Spec A O Q) (q : Q) (l : List A) :
    S.quotRun ⟦q⟧ l = ⟦S.run q l⟧ := by
  induction l generalizing q with
  | nil => rfl
  | cons a l ih =>
      simp only [quotRun, quotStep_mk]
      simpa [run] using ih (S.step q a)

lemma quotPostTrace_mk (S : Spec A O Q) (q : Q) (l : List A) :
    S.quotPostTrace ⟦q⟧ l = S.postTrace q l := by
  induction l generalizing q with
  | nil => rfl
  | cons a l ih =>
      simp only [quotPostTrace, quotStep_mk, quotObs_mk]
      rw [show (⟦S.step q a⟧ : S.Quot) = ⟦S.step q a⟧ from rfl]
      rw [ih (S.step q a)]
      rfl

theorem residualEquiv_iff_quotient_eq (S : Spec A O Q) (q r : Q) :
    S.ResidualEquiv q r ↔ (⟦q⟧ : S.Quot) = ⟦r⟧ :=
  ⟨fun h => Quotient.sound (s := S.residualSetoid) h,
   fun h => Quotient.exact (s := S.residualSetoid) h⟩

end Spec

-- Two-component asynchronous network with arbitrary observation protocol function.

structure Network (A : Type u) (O : Type v) (S0 S1 : Type w)
    [Fintype S0] [DecidableEq S0] [Fintype S1] [DecidableEq S1] where
  part0 : A → Bool
  part1 : A → Bool
  nonempty : ∀ a : A, part0 a = true ∨ part1 a = true
  step0 : A → S0 → Option S0
  step1 : A → S1 → Option S1
  init0 : S0
  init1 : S1
  obsN : S0 × S1 → O

namespace Network

variable {A : Type u} {O : Type v} {S0 S1 : Type w}
  [Fintype S0] [DecidableEq S0] [Fintype S1] [DecidableEq S1]

def init (N : Network A O S0 S1) : S0 × S1 := (N.init0, N.init1)

def stepOpt0 (N : Network A O S0 S1) (a : A) (s : S0) : Option S0 :=
  if N.part0 a then N.step0 a s else some s

def stepOpt1 (N : Network A O S0 S1) (a : A) (s : S1) : Option S1 :=
  if N.part1 a then N.step1 a s else some s

def enabled (N : Network A O S0 S1) (c : S0 × S1) (a : A) : Prop :=
  (N.stepOpt0 a c.1).isSome ∧ (N.stepOpt1 a c.2).isSome

def fire (N : Network A O S0 S1) (c : S0 × S1) (a : A) : S0 × S1 :=
  match N.stepOpt0 a c.1, N.stepOpt1 a c.2 with
  | some s0, some s1 => (s0, s1)
  | _, _ => c

def run (N : Network A O S0 S1) (c : S0 × S1) : List A → S0 × S1
  | [] => c
  | a :: l => run N (N.fire c a) l

def postTrace (N : Network A O S0 S1) (c : S0 × S1) : List A → List O
  | [] => []
  | a :: l => N.obsN (N.fire c a) :: postTrace N (N.fire c a) l

@[simp] lemma run_nil (N : Network A O S0 S1) (c : S0 × S1) : N.run c [] = c := rfl
@[simp] lemma run_cons (N : Network A O S0 S1) (c : S0 × S1) (a : A) (l : List A) :
    N.run c (a :: l) = N.run (N.fire c a) l := rfl
@[simp] lemma postTrace_nil (N : Network A O S0 S1) (c : S0 × S1) :
    N.postTrace c [] = [] := rfl
@[simp] lemma postTrace_cons (N : Network A O S0 S1) (c : S0 × S1) (a : A) (l : List A) :
    N.postTrace c (a :: l) =
      N.obsN (N.fire c a) :: N.postTrace (N.fire c a) l := rfl

theorem run_append (N : Network A O S0 S1) (c : S0 × S1) (u v : List A) :
    N.run c (u ++ v) = N.run (N.run c u) v := by
  induction u generalizing c with
  | nil => simp
  | cons a u ih => simp [run, ih]

theorem postTrace_append (N : Network A O S0 S1) (c : S0 × S1) (u v : List A) :
    N.postTrace c (u ++ v) =
      N.postTrace c u ++ N.postTrace (N.run c u) v := by
  induction u generalizing c with
  | nil => simp
  | cons a u ih => simp [postTrace, run, ih]

def Reach (N : Network A O S0 S1) : Type w :=
  {c : S0 × S1 // ∃ l : List A, N.run N.init l = c}

noncomputable instance reachFinite (N : Network A O S0 S1) : Finite N.Reach :=
  Finite.of_injective (fun c : N.Reach => c.val) (fun _ _ h => Subtype.ext h)

noncomputable def reachFintype (N : Network A O S0 S1) : Fintype N.Reach :=
  Fintype.ofFinite _

noncomputable def reachInit (N : Network A O S0 S1) : N.Reach :=
  ⟨N.init, ⟨[], rfl⟩⟩

noncomputable def reachFire (N : Network A O S0 S1) (c : N.Reach) (a : A) : N.Reach :=
  ⟨N.fire c.val a, by
    obtain ⟨l, hl⟩ := c.2
    exact ⟨l ++ [a], by rw [N.run_append, hl]; rfl⟩⟩

noncomputable def reachRun (N : Network A O S0 S1) (l : List A) : N.Reach :=
  ⟨N.run N.init l, ⟨l, rfl⟩⟩

lemma reachFire_fst (N : Network A O S0 S1) (c : N.Reach) (a : A) :
    (N.reachFire c a).val = N.fire c.val a := rfl

noncomputable def reachRunFrom (N : Network A O S0 S1) (c : N.Reach) (l : List A) : N.Reach :=
  ⟨N.run c.val l, by
    obtain ⟨w, hw⟩ := c.2
    exact ⟨w ++ l, by rw [N.run_append, hw]⟩⟩

lemma reachRunFrom_nil (N : Network A O S0 S1) (c : N.Reach) :
    N.reachRunFrom c [] = c := Subtype.ext rfl

lemma reachRunFrom_cons (N : Network A O S0 S1) (c : N.Reach) (a : A) (l : List A) :
    N.reachRunFrom c (a :: l) = N.reachRunFrom (N.reachFire c a) l :=
  Subtype.ext rfl

end Network

-- Sound-and-complete refinement-map criterion.

def Realizes {A : Type u} {O : Type v} {Q : Type w} [Fintype Q] [DecidableEq Q]
    {S0 S1 : Type w'} [Fintype S0] [DecidableEq S0] [Fintype S1] [DecidableEq S1]
    (S : Spec A O Q) (N : Network A O S0 S1) : Prop :=
  (∀ l : List A, N.obsN (N.run N.init l) = S.obs (S.run S.init l)) ∧
  (∀ l : List A, N.postTrace N.init l = S.postTrace S.init l)

def IsRefinementMap {A : Type u} {O : Type v} {Q : Type w} [Fintype Q] [DecidableEq Q]
    {S0 S1 : Type w'} [Fintype S0] [DecidableEq S0] [Fintype S1] [DecidableEq S1]
    (S : Spec A O Q) (N : Network A O S0 S1) (ρ : N.Reach → S.Quot) : Prop :=
  ρ N.reachInit = ⟦S.init⟧ ∧
  (∀ c : N.Reach, N.obsN c.val = S.quotObs (ρ c)) ∧
  (∀ (c : N.Reach) (a : A), ρ (N.reachFire c a) = S.quotStep a (ρ c))

-- Helper types for refinement cardinality.

noncomputable def ReachClass {A : Type u} {O : Type v} {Q : Type w} [Fintype Q] [DecidableEq Q]
    (S : Spec A O Q) : Type w :=
  {q : S.Quot // ∃ l : List A, q = ⟦S.run S.init l⟧}

namespace RefinementProofs

variable {A : Type u} {O : Type v} {Q : Type w} [Fintype Q] [DecidableEq Q]
  {S0 S1 : Type w'} [Fintype S0] [DecidableEq S0] [Fintype S1] [DecidableEq S1]
  (S : Spec A O Q) (N : Network A O S0 S1)

lemma obs_step_of_refinement (ρ : N.Reach → S.Quot) (hρ : IsRefinementMap S N ρ)
    (c : N.Reach) (a : A) :
    N.obsN (N.fire c.val a) = S.quotObs (S.quotStep a (ρ c)) := by
  have hobs := hρ.2.1 (N.reachFire c a)
  have hstep := hρ.2.2 c a
  rw [hstep] at hobs
  simpa [Network.reachFire] using hobs

lemma postTrace_eq_of_refinement (ρ : N.Reach → S.Quot) (hρ : IsRefinementMap S N ρ)
    (c : N.Reach) (l : List A) :
    N.postTrace c.val l = S.quotPostTrace (ρ c) l := by
  induction l generalizing c with
  | nil => rfl
  | cons a l ih =>
      simp only [Network.postTrace_cons, Spec.quotPostTrace]
      rw [obs_step_of_refinement S N ρ hρ c a]
      have hfire : ρ (N.reachFire c a) = S.quotStep a (ρ c) := hρ.2.2 c a
      have hrec := ih (N.reachFire c a)
      have hrec' : N.postTrace (N.fire c.val a) l = S.quotPostTrace (S.quotStep a (ρ c)) l := by
        have hv := hrec
        rw [show (N.reachFire c a).val = N.fire c.val a from rfl, hfire] at hv
        exact hv
      exact congrArg (List.cons (S.quotObs (S.quotStep a (ρ c)))) hrec'

lemma run_class_from (ρ : N.Reach → S.Quot) (hρ : IsRefinementMap S N ρ)
    (c : N.Reach) (l : List A) :
    ρ (N.reachRunFrom c l) = S.quotRun (ρ c) l := by
  induction l generalizing c with
  | nil =>
      rw [N.reachRunFrom_nil]
      rfl
  | cons a l ih =>
      rw [N.reachRunFrom_cons]
      rw [ih (N.reachFire c a)]
      rw [hρ.2.2 c a]
      rfl

lemma run_class_eq (ρ : N.Reach → S.Quot) (hρ : IsRefinementMap S N ρ) (l : List A) :
    ρ (N.reachRun l) = S.quotRun ⟦S.init⟧ l := by
  have h := run_class_from S N ρ hρ N.reachInit l
  have hreq : N.reachRunFrom N.reachInit l = N.reachRun l := Subtype.ext rfl
  rw [hreq, hρ.1] at h
  exact h

lemma realizes_of_refinement (ρ : N.Reach → S.Quot) (hρ : IsRefinementMap S N ρ) :
    Realizes S N := by
  constructor
  · intro l
    have hobs := hρ.2.1 (N.reachRun l)
    rw [run_class_eq S N ρ hρ l] at hobs
    rw [S.quotRun_mk S.init l, S.quotObs_mk] at hobs
    simpa [Network.reachRun] using hobs
  · intro l
    have htr := postTrace_eq_of_refinement S N ρ hρ N.reachInit l
    rw [hρ.1] at htr
    rw [S.quotPostTrace_mk S.init l] at htr
    simpa [Network.reachInit, Network.init] using htr

-- Completeness: choose a reaching word for each reachable network configuration.

noncomputable def wordOf (c : N.Reach) : List A := Classical.choose c.2

lemma run_wordOf (N : Network A O S0 S1) (c : N.Reach) :
    N.run N.init (wordOf N c) = c.val := Classical.choose_spec c.2

lemma residual_of_same_run {u v : List A}
    (hreal : Realizes S N) (huv : N.run N.init u = N.run N.init v) :
    S.ResidualEquiv (S.run S.init u) (S.run S.init v) := by
  constructor
  · have hu := hreal.1 u
    have hv := hreal.1 v
    rw [huv] at hu
    exact hu.symm.trans hv
  · intro l
    have hu : N.postTrace N.init u ++ N.postTrace (N.run N.init u) l =
        N.postTrace N.init u ++ S.postTrace (S.run S.init u) l := by
      calc
        N.postTrace N.init u ++ N.postTrace (N.run N.init u) l
            = N.postTrace N.init (u ++ l) := (N.postTrace_append N.init u l).symm
        _ = S.postTrace S.init (u ++ l) := hreal.2 (u ++ l)
        _ = S.postTrace S.init u ++ S.postTrace (S.run S.init u) l :=
              S.postTrace_append S.init u l
        _ = N.postTrace N.init u ++ S.postTrace (S.run S.init u) l := by rw [hreal.2 u]
    have hv : N.postTrace N.init v ++ N.postTrace (N.run N.init v) l =
        N.postTrace N.init v ++ S.postTrace (S.run S.init v) l := by
      calc
        N.postTrace N.init v ++ N.postTrace (N.run N.init v) l
            = N.postTrace N.init (v ++ l) := (N.postTrace_append N.init v l).symm
        _ = S.postTrace S.init (v ++ l) := hreal.2 (v ++ l)
        _ = S.postTrace S.init v ++ S.postTrace (S.run S.init v) l :=
              S.postTrace_append S.init v l
        _ = N.postTrace N.init v ++ S.postTrace (S.run S.init v) l := by rw [hreal.2 v]
    have hsu := List.append_cancel_left hu
    have hsv := List.append_cancel_left hv
    rw [huv] at hsu
    exact hsu.symm.trans hsv

noncomputable def rhoOfRealizes (hreal : Realizes S N) : N.Reach → S.Quot :=
  fun c => Quotient.mk S.residualSetoid (S.run S.init (wordOf N c))

lemma refinementMap_of_realizes (hreal : Realizes S N) :
    IsRefinementMap S N (rhoOfRealizes S N hreal) := by
  constructor
  · -- initial
    have hw := run_wordOf N N.reachInit
    have hres := residual_of_same_run S N hreal (u := wordOf N N.reachInit) (v := [])
      (by simpa [Network.reachInit, Network.init] using hw)
    have hclass : (⟦S.run S.init (wordOf N N.reachInit)⟧ : S.Quot) = ⟦S.init⟧ := by
      apply Quotient.sound (s := S.residualSetoid)
      change S.ResidualEquiv (S.run S.init (wordOf N N.reachInit)) S.init
      simpa [Spec.run] using hres
    simpa [rhoOfRealizes, Network.reachInit] using hclass
  · constructor
    · -- observation
      intro c
      have hw := run_wordOf N c
      have hobs := hreal.1 (wordOf N c)
      rw [hw] at hobs
      simpa only [rhoOfRealizes, Spec.quotObs_mk] using hobs
    · -- action commutation
      intro c a
      let c' := N.reachFire c a
      let w' := wordOf N c'
      have hw' := run_wordOf N c'
      have hw := run_wordOf N c
      have hreach : N.run N.init (wordOf N c ++ [a]) = c'.val := by
        rw [N.run_append, hw]
        rfl
      have hres := residual_of_same_run S N hreal (u := w') (v := wordOf N c ++ [a])
        (by rw [hw', hreach])
      have hreseq : (⟦S.run S.init w'⟧ : S.Quot) = ⟦S.run S.init (wordOf N c ++ [a])⟧ :=
        Quotient.sound (s := S.residualSetoid) hres
      have hleft : rhoOfRealizes S N hreal c' = ⟦S.run S.init w'⟧ := rfl
      have hright : S.quotStep a (rhoOfRealizes S N hreal c) =
          ⟦S.step (S.run S.init (wordOf N c)) a⟧ := by
        simp [rhoOfRealizes, Spec.quotStep_mk]
      have hrunapp : S.run S.init (wordOf N c ++ [a]) =
          S.step (S.run S.init (wordOf N c)) a := by
        rw [S.run_append]
        rfl
      rw [hleft, hright]
      rw [← hrunapp]
      exact hreseq

-- Surjectivity onto reachable residual classes.

noncomputable def rhoReach (hreal : Realizes S N) : N.Reach → ReachClass S :=
  fun c => ⟨rhoOfRealizes S N hreal c, ⟨wordOf N c, rfl⟩⟩

lemma rhoReach_surjective (hreal : Realizes S N) :
    Function.Surjective (rhoReach S N hreal) := by
  intro qc
  obtain ⟨qcval, l, hl⟩ := qc
  let c : N.Reach := N.reachRun l
  refine ⟨c, ?_⟩
  apply Subtype.ext
  have hres := residual_of_same_run S N hreal (u := wordOf N c) (v := l) (by
    rw [run_wordOf]
    rfl)
  have hq : rhoOfRealizes S N hreal c = ⟦S.run S.init l⟧ := by
    exact Quotient.sound (s := S.residualSetoid) hres
  change rhoOfRealizes S N hreal c = qcval
  rw [hq]
  exact hl.symm

noncomputable instance reachClassFinite : Finite (ReachClass S) :=
  Finite.of_injective (fun q : ReachClass S => q.val) (fun _ _ h => Subtype.ext h)

noncomputable def reachClassFintype : Fintype (ReachClass S) := Fintype.ofFinite _

lemma card_reachClass_le_reach (hreal : Realizes S N) :
    @Fintype.card (ReachClass S) (reachClassFintype S) ≤
      @Fintype.card N.Reach (Network.reachFintype N) := by
  classical
  letI : Fintype (ReachClass S) := reachClassFintype S
  letI : Fintype N.Reach := Network.reachFintype N
  exact Fintype.card_le_of_surjective (rhoReach S N hreal) (rhoReach_surjective S N hreal)

lemma card_reach_le_product :
    @Fintype.card N.Reach (Network.reachFintype N) ≤
      (@Fintype.card S0 inferInstance) * (@Fintype.card S1 inferInstance) := by
  classical
  letI : Fintype N.Reach := Network.reachFintype N
  calc
    Fintype.card N.Reach ≤ Fintype.card (S0 × S1) :=
      Fintype.card_le_of_injective (fun c : N.Reach => c.val) (fun _ _ h => Subtype.ext h)
    _ = Fintype.card S0 * Fintype.card S1 := Fintype.card_prod S0 S1

end RefinementProofs

-- Non-vacuous two-component instance: private flip actions, parity observation.

namespace ParityInstance

def step0 : Bool → Bool → Option Bool
  | a, s => some (if a = false then !s else s)

def step1 : Bool → Bool → Option Bool
  | a, s => some (if a = true then !s else s)

def part0 : Bool → Bool := fun a => !a
def part1 : Bool → Bool := fun a => a

def obsParity : Bool × Bool → Bool := fun c => xor c.1 c.2

def N : Network Bool Bool Bool Bool where
  part0 := part0
  part1 := part1
  nonempty := by intro a; cases a <;> simp [part0, part1]
  step0 := step0
  step1 := step1
  init0 := false
  init1 := false
  obsN := obsParity

def S : Spec Bool Bool Bool where
  init := false
  step := fun q _ => !q
  obs := fun q => q

lemma N_fire_false (c : Bool × Bool) :
    N.fire c false = (!c.1, c.2) := by
  cases c with
  | mk b0 b1 => cases b0 <;> cases b1 <;> rfl

lemma N_fire_true (c : Bool × Bool) :
    N.fire c true = (c.1, !c.2) := by
  cases c with
  | mk b0 b1 => cases b0 <;> cases b1 <;> rfl

def rho : N.Reach → S.Quot :=
  fun c => Quotient.mk S.residualSetoid (xor c.val.1 c.val.2)

lemma rho_isRefinementMap : IsRefinementMap S N rho := by
  constructor
  · simp [rho, N, Network.reachInit, Network.init, S]
  · constructor
    · intro c
      rfl
    · intro c a
      cases a
      · have hq : xor (!c.val.1) c.val.2 =
            S.step (xor c.val.1 c.val.2) false := by
          cases c.val.1 <;> cases c.val.2 <;> rfl
        have hleft : rho (N.reachFire c false) = ⟦xor (!c.val.1) c.val.2⟧ := by
          simp [rho, Network.reachFire, N_fire_false]
        have hrc : rho c = ⟦xor c.val.1 c.val.2⟧ := rfl
        rw [hleft, hrc, S.quotStep_mk, hq]
      · have hq : xor c.val.1 (!c.val.2) =
            S.step (xor c.val.1 c.val.2) true := by
          cases c.val.1 <;> cases c.val.2 <;> rfl
        have hleft : rho (N.reachFire c true) = ⟦xor c.val.1 (!c.val.2)⟧ := by
          simp [rho, Network.reachFire, N_fire_true]
        have hrc : rho c = ⟦xor c.val.1 c.val.2⟧ := rfl
        rw [hleft, hrc, S.quotStep_mk, hq]

theorem N_realizes_S : Realizes S N :=
  RefinementProofs.realizes_of_refinement S N rho rho_isRefinementMap

lemma rho_not_injective : ¬ Function.Injective rho := by
  intro hinj
  let c1 : N.Reach := N.reachFire N.reachInit false
  let c2 : N.Reach := N.reachFire N.reachInit true
  have h1 : c1.val = (true, false) := by
    change N.fire (false, false) false = (true, false)
    rw [N_fire_false]
    rfl
  have h2 : c2.val = (false, true) := by
    change N.fire (false, false) true = (false, true)
    rw [N_fire_true]
    rfl
  have hrho : rho c1 = rho c2 := by
    simp [rho, h1, h2]
  have hne : c1 ≠ c2 := by
    intro h
    have hv := congrArg Subtype.val h
    rw [h1, h2] at hv
    cases hv
  exact hne (hinj hrho)

end ParityInstance

end CausalDistributedRealization
end Round28
end NecessaryOrganizationMathlib
