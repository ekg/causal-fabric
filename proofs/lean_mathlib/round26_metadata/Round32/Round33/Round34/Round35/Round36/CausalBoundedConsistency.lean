import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Round-36 bounded-consistency pruning over reusable operational decisions

The abstract decision type `D`, value type `V`, partial assignment
`D → Option V`, size/support, subassignment, extension and viability predicate
model the Round-36 width-1/2 filter.  The hypothesis `hgen` is the operational
correspondence property: every partial restriction of a genuine lossless
assignment is viable (it fixes compatible decisions, so the compatible
over-approximation contains all genuine box-reaching paths). -/

namespace NecessaryOrganizationMathlib
namespace Round36
namespace BoundedConsistency

variable {D V : Type*} [Fintype D] [DecidableEq D] [Fintype V] [DecidableEq V]

abbrev Partial (D V : Type*) := D → Option V
def support (a : Partial D V) : Finset D := Finset.univ.filter (fun d => (a d).isSome)
def size (a : Partial D V) : Nat := (support a).card
def emptyAssign : Partial D V := fun _ => none
def Agrees (f : D → V) (a : Partial D V) : Prop := ∀ d v, a d = some v → f d = v
def Subassign (b a : Partial D V) : Prop := ∀ d, b d = none ∨ b d = a d
def ext (a : Partial D V) (d : D) (v : V) : Partial D V := Function.update a d (some v)
def Allowed (k : Nat) (a : Partial D V) : Prop := size a ≤ k

def Closed (Viable : Partial D V → Prop) (k : Nat) (S : Set (Partial D V)) : Prop :=
  (∀ a ∈ S, Allowed k a) ∧
  (∀ a ∈ S, Viable a) ∧
  (∀ a ∈ S, ∀ b, b ≠ a → Subassign b a → b ∈ S) ∧
  (∀ a ∈ S, size a < k → ∀ d, a d = none → ∃ v, ext a d v ∈ S)

def Accept (Viable : Partial D V → Prop) (BaseOK : Prop) (k : Nat) : Prop :=
  BaseOK ∧ ∃ S : Set (Partial D V), Closed Viable k S ∧ emptyAssign ∈ S

def Accept0 (BaseOK : Prop) : Prop := BaseOK

def AllPartial (k : Nat) : Set (Partial D V) := {a | Allowed k a}

def Prune (Viable : Partial D V → Prop) (k : Nat) (S : Set (Partial D V)) : Set (Partial D V) :=
  {a | a ∈ S ∧ Allowed k a ∧ Viable a ∧
       (∀ b, b ≠ a → Subassign b a → b ∈ S) ∧
       (size a < k → ∀ d, a d = none → ∃ v, ext a d v ∈ S)}

def Iter (Viable : Partial D V → Prop) (k : Nat) : Nat → Set (Partial D V)
  | 0 => AllPartial k
  | n + 1 => Prune Viable k (Iter Viable k n)

private lemma support_ext (a : Partial D V) (d : D) (v : V) :
    support (ext a d v) = insert d (support a) := by
  ext x
  by_cases hx : x = d
  · subst hx
    simp [support, ext, Function.update]
  · simp [support, ext, Function.update, hx]

private lemma none_not_mem_support (a : Partial D V) (d : D) (h : a d = none) :
    d ∉ support a := by
  simp [support, h]

private lemma size_ext_of_none (a : Partial D V) (d : D) (v : V) (h : a d = none) :
    size (ext a d v) = size a + 1 := by
  unfold size
  rw [support_ext]
  exact Finset.card_insert_of_notMem (none_not_mem_support a d h)

private lemma support_subassign_subset {b a : Partial D V} (h : Subassign b a) :
    support b ⊆ support a := by
  intro x hx
  have hx' : (b x).isSome = true := by simpa [support] using hx
  rw [support]
  simp only [Finset.mem_filter, Finset.mem_univ, true_and]
  cases hbx : b x with
  | none => rw [hbx] at hx'; simp at hx'
  | some val =>
      have hax : a x = some val := by
        rcases h x with hnone | heq
        · rw [hnone] at hbx; cases hbx
        · simpa [heq] using hbx
      rw [hax]; rfl

private lemma size_subassign_le {b a : Partial D V} (h : Subassign b a) :
    size b ≤ size a := by
  unfold size
  exact Finset.card_le_card (support_subassign_subset h)

private lemma agrees_subassign {f : D → V} {a b : Partial D V}
    (hagrees : Agrees f a) (hsub : Subassign b a) : Agrees f b := by
  intro d v hbv
  rcases hsub d with hnone | heq
  · simp [hnone] at hbv
  · exact hagrees d v (by simpa [heq] using hbv)

private lemma agrees_ext {f : D → V} {a : Partial D V} (hagrees : Agrees f a)
    (d : D) : Agrees f (ext a d (f d)) := by
  intro x y hxy
  by_cases hx : x = d
  · subst hx
    simp [ext, Function.update] at hxy
    exact hxy
  · simp [ext, Function.update, hx] at hxy
    exact hagrees x y hxy

private lemma agrees_empty (f : D → V) : Agrees f emptyAssign := by
  intro d v h
  simp [emptyAssign] at h

private lemma size_empty : size (emptyAssign : Partial D V) = 0 := by
  unfold emptyAssign size support
  simp

private lemma closed_subset_iterate (Viable : Partial D V → Prop) (k : Nat)
    (S : Set (Partial D V)) (hS : Closed Viable k S) :
    ∀ n : Nat, S ⊆ Iter Viable k n := by
  intro n
  induction n with
  | zero =>
      intro a ha
      exact hS.1 a ha
  | succ n ih =>
      intro a ha
      have haS : a ∈ S := ha
      have haIter : a ∈ Iter Viable k n := ih haS
      have hAllowed : Allowed k a := hS.1 a haS
      have hViable : Viable a := hS.2.1 a haS
      have hSub : ∀ b, b ≠ a → Subassign b a → b ∈ Iter Viable k n := by
        intro b hne hsub
        exact ih (hS.2.2.1 a haS b hne hsub)
      have hExt : size a < k → ∀ d, a d = none → ∃ v, ext a d v ∈ Iter Viable k n := by
        intro hlt d hnone
        obtain ⟨v, hv⟩ := hS.2.2.2 a haS hlt d hnone
        exact ⟨v, ih hv⟩
      exact ⟨haIter, hAllowed, hViable, hSub, hExt⟩

theorem genuine_restrictions_closed (Viable : Partial D V → Prop) (f : D → V)
    (hgen : ∀ a, Agrees f a → Viable a) (k : Nat) :
    Closed Viable k {a | Agrees f a ∧ size a ≤ k} := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro a ha
    exact ha.2
  · intro a ha
    exact hgen a ha.1
  · intro a ha b hne hsub
    exact ⟨agrees_subassign ha.1 hsub,
           le_trans (size_subassign_le hsub) ha.2⟩
  · intro a ha hlt d hnone
    refine ⟨f d, ?_⟩
    refine ⟨agrees_ext ha.1 d, ?_⟩
    rw [size_ext_of_none a d (f d) hnone]
    exact Nat.succ_le_of_lt hlt

theorem genuine_survives_all_pruning (Viable : Partial D V → Prop) (f : D → V)
    (hgen : ∀ a, Agrees f a → Viable a) (k : Nat) (a : Partial D V)
    (hagree : Agrees f a) (hsize : size a ≤ k) :
    ∀ n : Nat, a ∈ Iter Viable k n := by
  have hS : Closed Viable k {x | Agrees f x ∧ size x ≤ k} :=
    genuine_restrictions_closed Viable f hgen k
  intro n
  exact closed_subset_iterate Viable k _ hS n ⟨hagree, hsize⟩

theorem genuine_accepts_width (Viable : Partial D V → Prop) (f : D → V)
    (hgen : ∀ a, Agrees f a → Viable a) (BaseOK : Prop) (k : Nat)
    (hbase : BaseOK) : Accept Viable BaseOK k := by
  refine ⟨hbase, {a | Agrees f a ∧ size a ≤ k}, ?_, ?_⟩
  · exact genuine_restrictions_closed Viable f hgen k
  · refine ⟨agrees_empty f, ?_⟩
    rw [size_empty]
    exact Nat.zero_le k

theorem accept_two_implies_one (Viable : Partial D V → Prop) (BaseOK : Prop)
    (h2 : Accept Viable BaseOK 2) : Accept Viable BaseOK 1 := by
  obtain ⟨hbase, S, hS, hempty⟩ := h2
  let S1 : Set (Partial D V) := {a | a ∈ S ∧ size a ≤ 1}
  refine ⟨hbase, S1, ?_, ?_⟩
  · refine ⟨?_, ?_, ?_, ?_⟩
    · intro a ha
      exact ha.2
    · intro a ha
      exact hS.2.1 a ha.1
    · intro a ha b hne hsub
      exact ⟨hS.2.2.1 a ha.1 b hne hsub,
             le_trans (size_subassign_le hsub) ha.2⟩
    · intro a ha hlt d hnone
      have hlt2 : size a < 2 := Nat.lt_succ_of_lt hlt
      obtain ⟨v, hv⟩ := hS.2.2.2 a ha.1 hlt2 d hnone
      have hsize0 : size a = 0 := Nat.lt_one_iff.mp hlt
      refine ⟨v, hv, ?_⟩
      rw [size_ext_of_none a d v hnone, hsize0]
  · refine ⟨hempty, ?_⟩
    rw [size_empty]
    exact Nat.zero_le 1

theorem accept_one_implies_zero (Viable : Partial D V → Prop) (BaseOK : Prop)
    (h1 : Accept Viable BaseOK 1) : Accept0 BaseOK := by
  exact h1.1


/-! ## Concrete residual/support semantics for genuine lossless realizations -/

section ConcreteSemantics

variable {R A S0 S1 : Type*}
  [Fintype R] [DecidableEq R] [Fintype A] [DecidableEq A]
  [Fintype S0] [DecidableEq S0] [Fintype S1] [DecidableEq S1]

abbrev DType (S0 S1 A : Type*) := (S0 × A) ⊕ (S1 × A)
abbrev VType (S0 S1 : Type*) := S0 ⊕ S1

def Aproj (X : S0 → Finset R) (q : R) : Finset S0 :=
  Finset.univ.filter (fun s => q ∈ X s)
def Bproj (Y : S1 → Finset R) (q : R) : Finset S1 :=
  Finset.univ.filter (fun t => q ∈ Y t)
def boxAt (X : S0 → Finset R) (Y : S1 → Finset R) (q : R) : Finset (S0 × S1) :=
  Aproj X q ×ˢ Bproj Y q

def AllowedVal (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1) :
    DType S0 S1 A → VType S0 S1 → Prop
  | Sum.inl (s, a), Sum.inl s' => s' ∈ allow0 s a
  | Sum.inr (t, a), Sum.inr t' => t' ∈ allow1 t a
  | _, _ => False

def FixedCompat (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (d : DType S0 S1 A) (v : VType S0 S1) : Prop :=
  AllowedVal allow0 allow1 d v ∧ (alpha d = none ∨ alpha d = some v)

def AllowedFull (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1) : Prop :=
  (∀ s a, g0 s a ∈ allow0 s a) ∧ (∀ t a, g1 t a ∈ allow1 t a)

def fullDecision (g0 : S0 → A → S0) (g1 : S1 → A → S1) :
    DType S0 S1 A → VType S0 S1
  | Sum.inl (s, a) => Sum.inl (g0 s a)
  | Sum.inr (t, a) => Sum.inr (g1 t a)

inductive GenuineReach (nextR : R → A → R) (en : R → A → Prop)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1)
    (q0 : R) (s0 : S0) (t0 : S1) : R × S0 × S1 → Prop
  | init (hq0 : q0 ∈ X s0 ∧ q0 ∈ Y t0) :
      GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q0, s0, t0)
  | step {q s t a} :
      GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) →
      en q a →
      nextR q a ∈ X (g0 s a) →
      nextR q a ∈ Y (g1 t a) →
      GenuineReach nextR en X Y g0 g1 q0 s0 t0 (nextR q a, g0 s a, g1 t a)

inductive CompatReach (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1)) : R × S0 × S1 → Prop
  | init (hq0 : q0 ∈ X s0 ∧ q0 ∈ Y t0) :
      CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha (q0, s0, t0)
  | step {q s t a s' t'} :
      CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha (q, s, t) →
      en q a →
      FixedCompat allow0 allow1 alpha (Sum.inl (s, a)) (Sum.inl s') →
      FixedCompat allow0 allow1 alpha (Sum.inr (t, a)) (Sum.inr t') →
      nextR q a ∈ X s' →
      nextR q a ∈ Y t' →
      CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha (nextR q a, s', t')

def ConcreteViable (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1)) : Prop :=
  (∀ q s t, q ∈ X s → q ∈ Y t →
    CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha (q, s, t)) ∧
  (∀ q s t a, q ∈ X s → q ∈ Y t →
    CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha (q, s, t) → en q a →
    ∃ s' t', FixedCompat allow0 allow1 alpha (Sum.inl (s, a)) (Sum.inl s') ∧
      FixedCompat allow0 allow1 alpha (Sum.inr (t, a)) (Sum.inr t') ∧
      nextR q a ∈ X s' ∧ nextR q a ∈ Y t')

private lemma fixedCompat_of_agrees
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1)
    (hallow : AllowedFull allow0 allow1 g0 g1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hagree : Agrees (fullDecision g0 g1) alpha) (d : DType S0 S1 A) :
    FixedCompat allow0 allow1 alpha d (fullDecision g0 g1 d) := by
  refine ⟨?_, ?_⟩
  · cases d with
    | inl sa =>
        rcases sa with ⟨s, a⟩
        exact hallow.1 s a
    | inr ta =>
        rcases ta with ⟨t, a⟩
        exact hallow.2 t a
  · cases hd : alpha d with
    | none => exact Or.inl rfl
    | some v => exact Or.inr (congrArg some (hagree d v hd).symm)

theorem genuineReach_subset_compat
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1) (q0 : R) (s0 : S0) (t0 : S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hallow : AllowedFull allow0 allow1 g0 g1)
    (hagree : Agrees (fullDecision g0 g1) alpha)
    {c : R × S0 × S1}
    (h : GenuineReach nextR en X Y g0 g1 q0 s0 t0 c) :
    CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha c := by
  induction h with
  | init hq0 => exact CompatReach.init hq0
  | step hcell hen hx hy ih =>
      exact CompatReach.step ih hen
        (fixedCompat_of_agrees allow0 allow1 g0 g1 hallow alpha hagree (Sum.inl (_, _)))
        (fixedCompat_of_agrees allow0 allow1 g0 g1 hallow alpha hagree (Sum.inr (_, _)))
        hx hy

theorem genuine_lossless_viable
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1) (q0 : R) (s0 : S0) (t0 : S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (E : R → Finset (S0 × S1))
    (hallow : AllowedFull allow0 allow1 g0 g1)
    (hE : ∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t))
    (hbox : ∀ q, E q = boxAt X Y q)
    (hclosed : ∀ q s t a, GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) →
      en q a → nextR q a ∈ X (g0 s a) ∧ nextR q a ∈ Y (g1 t a))
    (hagree : Agrees (fullDecision g0 g1) alpha) :
    ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0 alpha := by
  have hgen_of_req : ∀ q s t, q ∈ X s → q ∈ Y t →
      GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) := by
    intro q s t hqX hqY
    have hs : s ∈ Aproj X q := by simp [Aproj, hqX]
    have ht : t ∈ Bproj Y q := by simp [Bproj, hqY]
    have hmem : (s, t) ∈ boxAt X Y q := Finset.mem_product.mpr ⟨hs, ht⟩
    have hmemE : (s, t) ∈ E q := by rw [hbox q]; exact hmem
    exact (hE q s t).mp hmemE
  constructor
  · intro q s t hqX hqY
    exact genuineReach_subset_compat nextR en allow0 allow1 X Y g0 g1 q0 s0 t0 alpha
      hallow hagree (hgen_of_req q s t hqX hqY)
  · intro q s t a hqX hqY _ hen
    have hgen := hgen_of_req q s t hqX hqY
    have hcls := hclosed q s t a hgen hen
    refine ⟨g0 s a, g1 t a, ?_, ?_, hcls.1, hcls.2⟩
    · exact fixedCompat_of_agrees allow0 allow1 g0 g1 hallow alpha hagree (Sum.inl (s, a))
    · exact fixedCompat_of_agrees allow0 allow1 g0 g1 hallow alpha hagree (Sum.inr (t, a))

theorem genuine_lossless_restrictions_closed
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1) (q0 : R) (s0 : S0) (t0 : S1)
    (E : R → Finset (S0 × S1))
    (hallow : AllowedFull allow0 allow1 g0 g1)
    (hE : ∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t))
    (hbox : ∀ q, E q = boxAt X Y q)
    (hclosed : ∀ q s t a, GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) →
      en q a → nextR q a ∈ X (g0 s a) ∧ nextR q a ∈ Y (g1 t a))
    (k : Nat) :
    Closed (ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0) k
      {a | Agrees (fullDecision g0 g1) a ∧ size a ≤ k} := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro a ha
    exact ha.2
  · intro a ha
    exact genuine_lossless_viable nextR en allow0 allow1 X Y g0 g1 q0 s0 t0 a E
      hallow hE hbox hclosed ha.1
  · intro a ha b hne hsub
    exact ⟨agrees_subassign ha.1 hsub,
           le_trans (size_subassign_le hsub) ha.2⟩
  · intro a ha hlt d hnone
    refine ⟨fullDecision g0 g1 d, ?_⟩
    refine ⟨agrees_ext ha.1 d, ?_⟩
    rw [size_ext_of_none a d (fullDecision g0 g1 d) hnone]
    exact Nat.succ_le_of_lt hlt

theorem genuine_lossless_survives_all_pruning
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1) (q0 : R) (s0 : S0) (t0 : S1)
    (E : R → Finset (S0 × S1))
    (hallow : AllowedFull allow0 allow1 g0 g1)
    (hE : ∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t))
    (hbox : ∀ q, E q = boxAt X Y q)
    (hclosed : ∀ q s t a, GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) →
      en q a → nextR q a ∈ X (g0 s a) ∧ nextR q a ∈ Y (g1 t a))
    (k : Nat) (a : Partial (DType S0 S1 A) (VType S0 S1))
    (hagree : Agrees (fullDecision g0 g1) a) (hsize : size a ≤ k) :
    ∀ n : Nat, a ∈ Iter (ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0) k n := by
  have hS := genuine_lossless_restrictions_closed nextR en allow0 allow1 X Y g0 g1
    q0 s0 t0 E hallow hE hbox hclosed k
  intro n
  exact closed_subset_iterate _ k _ hS n ⟨hagree, hsize⟩

theorem genuine_lossless_accepts_width
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1) (q0 : R) (s0 : S0) (t0 : S1)
    (E : R → Finset (S0 × S1))
    (hallow : AllowedFull allow0 allow1 g0 g1)
    (hE : ∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t))
    (hbox : ∀ q, E q = boxAt X Y q)
    (hclosed : ∀ q s t a, GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) →
      en q a → nextR q a ∈ X (g0 s a) ∧ nextR q a ∈ Y (g1 t a))
    (BaseOK : Prop) (hbase : BaseOK) (k : Nat) :
    Accept (ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0) BaseOK k := by
  refine ⟨hbase, {a | Agrees (fullDecision g0 g1) a ∧ size a ≤ k}, ?_, ?_⟩
  · exact genuine_lossless_restrictions_closed nextR en allow0 allow1 X Y g0 g1
      q0 s0 t0 E hallow hE hbox hclosed k
  · refine ⟨agrees_empty (fullDecision g0 g1), ?_⟩
    rw [size_empty]
    exact Nat.zero_le k

end ConcreteSemantics

end BoundedConsistency
end Round36
end NecessaryOrganizationMathlib

#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_restrictions_closed
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_survives_all_pruning
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_accepts_width
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.accept_two_implies_one
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.accept_one_implies_zero
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuineReach_subset_compat
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_lossless_viable
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_lossless_restrictions_closed
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_lossless_survives_all_pruning
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_lossless_accepts_width
