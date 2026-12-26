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

end BoundedConsistency
end Round36
end NecessaryOrganizationMathlib

#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_restrictions_closed
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_survives_all_pruning
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.genuine_accepts_width
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.accept_two_implies_one
#print axioms NecessaryOrganizationMathlib.Round36.BoundedConsistency.accept_one_implies_zero
