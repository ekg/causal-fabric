import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Round-37 arbitrary-width consistency over reusable operational decisions

Self-contained Round-37 Lean file: it preserves the Round-36 generic/concrete
pruning framework and adds arbitrary-width nesting (`accept_arbitrary_width_nesting`),
the width-|D| total-assignment characterization (`accept_card_iff_exists_total_viable`),
and the constructive full-width => genuine-lossless implication
(`total_viable_implies_genuine_lossless`, `full_width_accept_iff_exists_total_covering`,
`full_width_accept_implies_genuine_lossless`).  The abstract `D,V` model applies
to active-key benchmark decisions; the concrete section uses DType = all
state-action slots with allow0/allow1 domain parameters and no hgen (hgen appears
only in generic abstraction and is derived for ConcreteViableFull).  Unused
benchmark slots are accounted separately. -/

namespace NecessaryOrganizationMathlib
namespace Round37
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


private lemma subassign_trans {a b c : Partial D V}
    (hab : Subassign b a) (hbc : Subassign c b) : Subassign c a := by
  intro d
  rcases hbc d with hnone | hcb
  · exact Or.inl hnone
  · rcases hab d with hnone | hba
    · exact Or.inl (hcb.trans hnone)
    · exact Or.inr (hcb.trans hba)

theorem accept_arbitrary_width_nesting (Viable : Partial D V → Prop) (BaseOK : Prop)
    {k1 k2 : Nat} (hle : k1 ≤ k2) (h2 : Accept Viable BaseOK k2) :
    Accept Viable BaseOK k1 := by
  obtain ⟨hbase, S, hS, hempty⟩ := h2
  let S1 : Set (Partial D V) := {a | a ∈ S ∧ size a ≤ k1}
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
      have hlt2 : size a < k2 := lt_of_lt_of_le hlt hle
      obtain ⟨v, hv⟩ := hS.2.2.2 a ha.1 hlt2 d hnone
      refine ⟨v, hv, ?_⟩
      rw [size_ext_of_none a d v hnone]
      exact Nat.succ_le_of_lt hlt
  · refine ⟨hempty, ?_⟩
    rw [size_empty]
    exact Nat.zero_le k1

def Total (a : Partial D V) : Prop := ∀ d, ∃ v, a d = some v

def ViableDownward (Viable : Partial D V → Prop) : Prop :=
  ∀ a b, Subassign b a → Viable a → Viable b

private lemma exists_total_of_closed_univ (Viable : Partial D V → Prop)
    (hS : Closed Viable (Fintype.card D) S) {a : Partial D V} (ha : a ∈ S) :
    ∃ b ∈ S, Total b := by
  classical
  let missing := fun (x : Partial D V) => Finset.univ.filter (fun d => x d = none)
  have main : ∀ m, ∀ x, (missing x).card = m → x ∈ S → ∃ b ∈ S, Total b := by
    intro m
    induction m with
    | zero =>
        intro x hcard hxS
        refine ⟨x, hxS, ?_⟩
        intro d
        cases hd : x d with
        | some v => exact ⟨v, rfl⟩
        | none =>
            have hmem : d ∈ missing x := by simp [missing, hd]
            have hpos : 0 < (missing x).card := Finset.card_pos.mpr ⟨d, hmem⟩
            rw [hcard] at hpos
            exact absurd hpos (Nat.lt_irrefl 0)
    | succ m ih =>
        intro x hcard hxS
        have hpos : 0 < (missing x).card := by rw [hcard]; exact Nat.succ_pos m
        obtain ⟨d, hdmem⟩ := Finset.card_pos.mp hpos
        have hnone : x d = none := by simpa [missing] using hdmem
        have hlt : size x < Fintype.card D := by
          have hssub : support x ⊂ Finset.univ := by
            refine Finset.ssubset_iff_subset_ne.mpr ⟨Finset.subset_univ _, ?_⟩
            intro hEq
            have hdmem' : d ∈ support x := by
              rw [hEq]; exact Finset.mem_univ d
            simp [support, hnone] at hdmem'
          have hcardlt := Finset.card_lt_card hssub
          simpa [size, Finset.card_univ] using hcardlt
        obtain ⟨v, hvS⟩ := hS.2.2.2 x hxS hlt d hnone
        have hcard' : (missing (ext x d v)).card = m := by
          have hfilt : missing (ext x d v) = (missing x).erase d := by
            ext y
            by_cases hy : y = d
            · subst hy; simp [missing, ext, Function.update]
            · simp [missing, ext, Function.update, hy]
          rw [hfilt, Finset.card_erase_of_mem hdmem, hcard]
          omega
        exact ih (ext x d v) hcard' hvS
  exact main (missing a).card a rfl ha

theorem accept_card_iff_exists_total_viable (Viable : Partial D V → Prop) (BaseOK : Prop)
    (hmono : ViableDownward Viable) :
    Accept Viable BaseOK (Fintype.card D) ↔ BaseOK ∧ ∃ a : Partial D V, Total a ∧ Viable a := by
  constructor
  · intro h
    obtain ⟨hbase, S, hS, hempty⟩ := h
    obtain ⟨b, hbS, htotal⟩ := exists_total_of_closed_univ Viable hS hempty
    exact ⟨hbase, b, htotal, hS.2.1 b hbS⟩
  · intro h
    obtain ⟨hbase, a, htotal, haviable⟩ := h
    let S : Set (Partial D V) := {b | Subassign b a ∧ size b ≤ Fintype.card D}
    refine ⟨hbase, S, ?_, ?_⟩
    · refine ⟨?_, ?_, ?_, ?_⟩
      · intro b hb
        exact hb.2
      · intro b hb
        exact hmono a b hb.1 haviable
      · intro b hb c hne hsub
        exact ⟨subassign_trans hb.1 hsub, le_trans (size_subassign_le hsub) hb.2⟩
      · intro b hb hlt d hnone
        obtain ⟨v, hv⟩ := htotal d
        refine ⟨v, ?_⟩
        refine ⟨?_, ?_⟩
        · intro x
          by_cases hx : x = d
          · subst hx
            simp [ext, Function.update, hv]
          · have hsub_bx := hb.1 x
            simpa [ext, Function.update, hx] using hsub_bx
        · rw [size_ext_of_none b d v hnone]
          exact Nat.succ_le_of_lt hlt
    · refine ⟨?_, ?_⟩
      · intro x; simp [Subassign, emptyAssign]
      · rw [size_empty]
        exact Nat.zero_le _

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


def AllowedPartial (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1)) : Prop :=
  ∀ d v, alpha d = some v → AllowedVal allow0 allow1 d v

def ConcreteViableFull (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1)) : Prop :=
  ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0 alpha ∧
  AllowedPartial allow0 allow1 alpha

private lemma fixedCompat_subassign
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    {beta alpha : Partial (DType S0 S1 A) (VType S0 S1)}
    (hsub : Subassign beta alpha) {d : DType S0 S1 A} {v : VType S0 S1}
    (h : FixedCompat allow0 allow1 alpha d v) :
    FixedCompat allow0 allow1 beta d v := by
  rcases h with ⟨hall, hfix⟩
  refine ⟨hall, ?_⟩
  rcases hfix with hnone | hsome
  · rcases hsub d with hbn | heq
    · exact Or.inl hbn
    · exact Or.inl (heq.trans hnone)
  · rcases hsub d with hbn | heq
    · exact Or.inl hbn
    · exact Or.inr (heq.trans hsome)

private lemma compatReach_subassign
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    {beta alpha : Partial (DType S0 S1 A) (VType S0 S1)}
    (hsub : Subassign beta alpha) {c : R × S0 × S1}
    (h : CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha c) :
    CompatReach nextR en allow0 allow1 X Y q0 s0 t0 beta c := by
  induction h with
  | init hq0 => exact CompatReach.init hq0
  | step hcell hen hf0 hf1 hx hy ih =>
      exact CompatReach.step ih hen
        (fixedCompat_subassign allow0 allow1 hsub hf0)
        (fixedCompat_subassign allow0 allow1 hsub hf1) hx hy

private lemma concreteViable_downward
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    {beta alpha : Partial (DType S0 S1 A) (VType S0 S1)}
    (h : ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0 alpha)
    (hsub : Subassign beta alpha) :
    ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0 beta := by
  constructor
  · intro q s t hqX hqY
    exact compatReach_subassign nextR en allow0 allow1 X Y q0 s0 t0 hsub
      (h.1 q s t hqX hqY)
  · intro q s t a hqX hqY _ hen
    obtain ⟨s', t', hf0, hf1, hx, hy⟩ :=
      h.2 q s t a hqX hqY (h.1 q s t hqX hqY) hen
    exact ⟨s', t', fixedCompat_subassign allow0 allow1 hsub hf0,
           fixedCompat_subassign allow0 allow1 hsub hf1, hx, hy⟩

private lemma allowedPartial_subassign
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    {beta alpha : Partial (DType S0 S1 A) (VType S0 S1)}
    (h : AllowedPartial allow0 allow1 alpha) (hsub : Subassign beta alpha) :
    AllowedPartial allow0 allow1 beta := by
  intro d v hbv
  rcases hsub d with hbn | heq
  · simp [hbn] at hbv
  · exact h d v (by simpa [heq] using hbv)

private lemma concreteFullViable_downward
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    {beta alpha : Partial (DType S0 S1 A) (VType S0 S1)}
    (h : ConcreteViableFull nextR en allow0 allow1 X Y q0 s0 t0 alpha)
    (hsub : Subassign beta alpha) :
    ConcreteViableFull nextR en allow0 allow1 X Y q0 s0 t0 beta := by
  exact ⟨concreteViable_downward nextR en allow0 allow1 X Y q0 s0 t0 h.1 hsub,
         allowedPartial_subassign allow0 allow1 h.2 hsub⟩

private lemma total_value0
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha)
    (s : S0) (a : A) :
    ∃ s', alpha (Sum.inl (s, a)) = some (Sum.inl s') := by
  obtain ⟨v, hv⟩ := hTotal (Sum.inl (s, a))
  rcases v with s' | t'
  · exact ⟨s', hv⟩
  · have hall := hAllowed (Sum.inl (s, a)) (Sum.inr t') hv
    simp [AllowedVal] at hall

private lemma total_value1
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha)
    (t : S1) (a : A) :
    ∃ t', alpha (Sum.inr (t, a)) = some (Sum.inr t') := by
  obtain ⟨v, hv⟩ := hTotal (Sum.inr (t, a))
  rcases v with s' | t'
  · have hall := hAllowed (Sum.inr (t, a)) (Sum.inl s') hv
    simp [AllowedVal] at hall
  · exact ⟨t', hv⟩

noncomputable def extractG0
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha)
    (s : S0) (a : A) : S0 :=
  Classical.choose (total_value0 allow0 allow1 alpha hTotal hAllowed s a)

private lemma extractG0_spec
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha)
    (s : S0) (a : A) :
    alpha (Sum.inl (s, a)) = some (Sum.inl (extractG0 allow0 allow1 alpha hTotal hAllowed s a)) :=
  Classical.choose_spec (total_value0 allow0 allow1 alpha hTotal hAllowed s a)

noncomputable def extractG1
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha)
    (t : S1) (a : A) : S1 :=
  Classical.choose (total_value1 allow0 allow1 alpha hTotal hAllowed t a)

private lemma extractG1_spec
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha)
    (t : S1) (a : A) :
    alpha (Sum.inr (t, a)) = some (Sum.inr (extractG1 allow0 allow1 alpha hTotal hAllowed t a)) :=
  Classical.choose_spec (total_value1 allow0 allow1 alpha hTotal hAllowed t a)

private lemma alpha_eq_fullDecision
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha) :
    ∀ d, alpha d = some (fullDecision
      (extractG0 allow0 allow1 alpha hTotal hAllowed)
      (extractG1 allow0 allow1 alpha hTotal hAllowed) d) := by
  intro d
  cases d with
  | inl sa =>
      rcases sa with ⟨s, a⟩
      exact extractG0_spec allow0 allow1 alpha hTotal hAllowed s a
  | inr ta =>
      rcases ta with ⟨t, a⟩
      exact extractG1_spec allow0 allow1 alpha hTotal hAllowed t a

private lemma agrees_extracted
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha) :
    Agrees (fullDecision
      (extractG0 allow0 allow1 alpha hTotal hAllowed)
      (extractG1 allow0 allow1 alpha hTotal hAllowed)) alpha := by
  intro d v hdv
  have hfull := alpha_eq_fullDecision allow0 allow1 alpha hTotal hAllowed d
  have hsome : some v = some (fullDecision
      (extractG0 allow0 allow1 alpha hTotal hAllowed)
      (extractG1 allow0 allow1 alpha hTotal hAllowed) d) := hdv.symm.trans hfull
  exact (Option.some.inj hsome).symm

private lemma allowedFull_extracted
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha) :
    AllowedFull allow0 allow1
      (extractG0 allow0 allow1 alpha hTotal hAllowed)
      (extractG1 allow0 allow1 alpha hTotal hAllowed) := by
  constructor
  · intro s a
    have h := hAllowed (Sum.inl (s, a)) (Sum.inl (extractG0 allow0 allow1 alpha hTotal hAllowed s a))
      (alpha_eq_fullDecision allow0 allow1 alpha hTotal hAllowed (Sum.inl (s, a)))
    simpa [AllowedVal, fullDecision] using h
  · intro t a
    have h := hAllowed (Sum.inr (t, a)) (Sum.inr (extractG1 allow0 allow1 alpha hTotal hAllowed t a))
      (alpha_eq_fullDecision allow0 allow1 alpha hTotal hAllowed (Sum.inr (t, a)))
    simpa [AllowedVal, fullDecision] using h

private lemma genuineReach_support
    (nextR : R → A → R) (en : R → A → Prop)
    (X : S0 → Finset R) (Y : S1 → Finset R)
    (g0 : S0 → A → S0) (g1 : S1 → A → S1)
    (q0 : R) (s0 : S0) (t0 : S1) {c : R × S0 × S1}
    (h : GenuineReach nextR en X Y g0 g1 q0 s0 t0 c) :
    c.1 ∈ X c.2.1 ∧ c.1 ∈ Y c.2.2 := by
  induction h with
  | init hq0 => exact hq0
  | step hcell hen hx hy ih => exact ⟨hx, hy⟩

private lemma compatReach_subset_genuine_of_total
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha)
    {c : R × S0 × S1}
    (h : CompatReach nextR en allow0 allow1 X Y q0 s0 t0 alpha c) :
    GenuineReach nextR en X Y
      (extractG0 allow0 allow1 alpha hTotal hAllowed)
      (extractG1 allow0 allow1 alpha hTotal hAllowed) q0 s0 t0 c := by
  induction h with
  | init hq0 => exact GenuineReach.init hq0
  | @step q s t a s' t' hcell hen hf0 hf1 hx hy ih =>
      have hfull0 := alpha_eq_fullDecision allow0 allow1 alpha hTotal hAllowed (Sum.inl (s, a))
      have hfull1 := alpha_eq_fullDecision allow0 allow1 alpha hTotal hAllowed (Sum.inr (t, a))
      have hs' : s' = extractG0 allow0 allow1 alpha hTotal hAllowed s a := by
        rcases hf0 with ⟨_, hfix⟩
        rcases hfix with hnone | hsome
        · rw [hnone] at hfull0; cases hfull0
        · have hsome' : alpha (Sum.inl (s, a)) = some (Sum.inl s') := hsome
          have hEq : Sum.inl s' = (Sum.inl (extractG0 allow0 allow1 alpha hTotal hAllowed s a) : VType S0 S1) :=
            Option.some.inj (hsome'.symm.trans hfull0)
          cases hEq
          rfl
      have ht' : t' = extractG1 allow0 allow1 alpha hTotal hAllowed t a := by
        rcases hf1 with ⟨_, hfix⟩
        rcases hfix with hnone | hsome
        · rw [hnone] at hfull1; cases hfull1
        · have hsome' : alpha (Sum.inr (t, a)) = some (Sum.inr t') := hsome
          have hEq : Sum.inr t' = (Sum.inr (extractG1 allow0 allow1 alpha hTotal hAllowed t a) : VType S0 S1) :=
            Option.some.inj (hsome'.symm.trans hfull1)
          cases hEq
          rfl
      have hx' : nextR q a ∈ X (extractG0 allow0 allow1 alpha hTotal hAllowed s a) := by
        simpa [hs'] using hx
      have hy' : nextR q a ∈ Y (extractG1 allow0 allow1 alpha hTotal hAllowed t a) := by
        simpa [ht'] using hy
      rw [hs', ht']
      exact GenuineReach.step ih hen hx' hy'

theorem total_viable_implies_genuine_lossless
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    (alpha : Partial (DType S0 S1 A) (VType S0 S1))
    (hTotal : Total alpha) (hAllowed : AllowedPartial allow0 allow1 alpha)
    (hviable : ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0 alpha) :
    ∃ (g0 : S0 → A → S0) (g1 : S1 → A → S1) (E : R → Finset (S0 × S1)),
      AllowedFull allow0 allow1 g0 g1 ∧
      (∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t)) ∧
      (∀ q, E q = boxAt X Y q) ∧
      (∀ q s t a, GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) → en q a →
        nextR q a ∈ X (g0 s a) ∧ nextR q a ∈ Y (g1 t a)) := by
  classical
  let g0 := extractG0 allow0 allow1 alpha hTotal hAllowed
  let g1 := extractG1 allow0 allow1 alpha hTotal hAllowed
  let E : R → Finset (S0 × S1) :=
    fun q => Finset.univ.filter (fun p => GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, p.1, p.2))
  have hE : ∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) := by
    intro q s t; simp [E]
  refine ⟨g0, g1, E, allowedFull_extracted allow0 allow1 alpha hTotal hAllowed, hE, ?_, ?_⟩
  · intro q
    ext p
    rcases p with ⟨s, t⟩
    constructor
    · intro hp
      have hgen : GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) := (hE q s t).mp hp
      have hsup := genuineReach_support nextR en X Y g0 g1 q0 s0 t0 hgen
      have hs : s ∈ Aproj X q := by simp [Aproj, hsup.1]
      have ht : t ∈ Bproj Y q := by simp [Bproj, hsup.2]
      exact Finset.mem_product.mpr ⟨hs, ht⟩
    · intro hp
      have hs : s ∈ Aproj X q := (Finset.mem_product.mp hp).1
      have ht : t ∈ Bproj Y q := (Finset.mem_product.mp hp).2
      have hqX : q ∈ X s := by simpa [Aproj] using hs
      have hqY : q ∈ Y t := by simpa [Bproj] using ht
      have hcomp := hviable.1 q s t hqX hqY
      have hgen := compatReach_subset_genuine_of_total nextR en allow0 allow1 X Y q0 s0 t0
        alpha hTotal hAllowed hcomp
      exact (hE q s t).mpr hgen
  · intro q s t a hg hen
    have hsup := genuineReach_support nextR en X Y g0 g1 q0 s0 t0 hg
    have hcomp := hviable.1 q s t hsup.1 hsup.2
    obtain ⟨s', t', hf0, hf1, hx, hy⟩ := hviable.2 q s t a hsup.1 hsup.2 hcomp hen
    have hfull0 := alpha_eq_fullDecision allow0 allow1 alpha hTotal hAllowed (Sum.inl (s, a))
    have hfull1 := alpha_eq_fullDecision allow0 allow1 alpha hTotal hAllowed (Sum.inr (t, a))
    have hs' : s' = g0 s a := by
      rcases hf0 with ⟨_, hfix⟩
      rcases hfix with hnone | hsome
      · rw [hnone] at hfull0; cases hfull0
      · have hsome' : alpha (Sum.inl (s, a)) = some (Sum.inl s') := hsome
        have hEq : Sum.inl s' = (Sum.inl (g0 s a) : VType S0 S1) := by
          simpa [fullDecision, g0] using Option.some.inj (hsome'.symm.trans hfull0)
        cases hEq
        rfl
    have ht' : t' = g1 t a := by
      rcases hf1 with ⟨_, hfix⟩
      rcases hfix with hnone | hsome
      · rw [hnone] at hfull1; cases hfull1
      · have hsome' : alpha (Sum.inr (t, a)) = some (Sum.inr t') := hsome
        have hEq : Sum.inr t' = (Sum.inr (g1 t a) : VType S0 S1) := by
          simpa [fullDecision, g1] using Option.some.inj (hsome'.symm.trans hfull1)
        cases hEq
        rfl
    have hx' : nextR q a ∈ X (g0 s a) := by simpa [hs'] using hx
    have hy' : nextR q a ∈ Y (g1 t a) := by simpa [ht'] using hy
    exact ⟨hx', hy'⟩

theorem full_width_accept_iff_exists_total_covering
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    (BaseOK : Prop) :
    Accept (ConcreteViableFull nextR en allow0 allow1 X Y q0 s0 t0) BaseOK
        (Fintype.card (DType S0 S1 A)) ↔
      BaseOK ∧ ∃ alpha : Partial (DType S0 S1 A) (VType S0 S1),
        Total alpha ∧ AllowedPartial allow0 allow1 alpha ∧
        ConcreteViable nextR en allow0 allow1 X Y q0 s0 t0 alpha := by
  have hmono : ViableDownward (ConcreteViableFull nextR en allow0 allow1 X Y q0 s0 t0) := by
    intro a b hsub h
    exact concreteFullViable_downward nextR en allow0 allow1 X Y q0 s0 t0 h hsub
  rw [accept_card_iff_exists_total_viable _ BaseOK hmono]
  constructor
  · rintro ⟨hb, a, ht, hfull⟩
    exact ⟨hb, a, ht, hfull.2, hfull.1⟩
  · rintro ⟨hb, a, ht, ha, hv⟩
    exact ⟨hb, a, ht, ⟨hv, ha⟩⟩

theorem full_width_accept_implies_genuine_lossless
    (nextR : R → A → R) (en : R → A → Prop)
    (allow0 : S0 → A → Finset S0) (allow1 : S1 → A → Finset S1)
    (X : S0 → Finset R) (Y : S1 → Finset R) (q0 : R) (s0 : S0) (t0 : S1)
    (BaseOK : Prop)
    (haccept : Accept (ConcreteViableFull nextR en allow0 allow1 X Y q0 s0 t0) BaseOK
        (Fintype.card (DType S0 S1 A))) :
    BaseOK ∧ ∃ (g0 : S0 → A → S0) (g1 : S1 → A → S1) (E : R → Finset (S0 × S1)),
      AllowedFull allow0 allow1 g0 g1 ∧
      (∀ q s t, (s, t) ∈ E q ↔ GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t)) ∧
      (∀ q, E q = boxAt X Y q) ∧
      (∀ q s t a, GenuineReach nextR en X Y g0 g1 q0 s0 t0 (q, s, t) → en q a →
        nextR q a ∈ X (g0 s a) ∧ nextR q a ∈ Y (g1 t a)) := by
  obtain ⟨hbase, alpha, htotal, hallowed, hviable⟩ :=
    (full_width_accept_iff_exists_total_covering nextR en allow0 allow1 X Y q0 s0 t0 BaseOK).mp haccept
  obtain ⟨g0, g1, E, haf, hE, hbox, hclosed⟩ :=
    total_viable_implies_genuine_lossless nextR en allow0 allow1 X Y q0 s0 t0
      alpha htotal hallowed hviable
  exact ⟨hbase, g0, g1, E, haf, hE, hbox, hclosed⟩

end ConcreteSemantics

end BoundedConsistency
end Round37
end NecessaryOrganizationMathlib

#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.genuine_restrictions_closed
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.genuine_survives_all_pruning
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.genuine_accepts_width
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.accept_two_implies_one
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.accept_one_implies_zero
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.genuineReach_subset_compat
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.genuine_lossless_viable
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.genuine_lossless_restrictions_closed
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.genuine_lossless_survives_all_pruning
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.genuine_lossless_accepts_width
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.accept_arbitrary_width_nesting
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.accept_card_iff_exists_total_viable
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.total_viable_implies_genuine_lossless
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.full_width_accept_iff_exists_total_covering
#print axioms NecessaryOrganizationMathlib.Round37.BoundedConsistency.full_width_accept_implies_genuine_lossless
