import NecessaryOrganization.Interface

/-!
# NecessaryOrganization.Graph

Finite Boolean graphs, the 3-coloring characterization by the three balanced
binary partitions of a four-element set, and the exact collision bound.
-/

namespace NecessaryOrganization
namespace Graph

open Partition
open Network (sumList productList)

/-- A finite directed graph structure on `Fin m` (reflexivity/symmetry are not
assumed; callers may impose them). -/
structure Graph (m : Nat) where
  adj : Fin m → Fin m → Bool

def Adj {m : Nat} (G : Graph m) (i j : Fin m) : Prop := G.adj i j = true

/-- Proper `k`-coloring. -/
def Colorable {m : Nat} (k : Nat) (G : Graph m) : Prop :=
  ∃ c : Fin m → Fin k, ∀ i j : Fin m, G.adj i j = true → c i ≠ c j

/-- Proper 3-coloring. -/
def ThreeColorable {m : Nat} (G : Graph m) : Prop := Colorable 3 G

/-- Complete graph on `Fin m`. -/
def completeGraph (m : Nat) : Graph m :=
  ⟨fun i j => decide (i ≠ j)⟩

/-! ## The three balanced binary partitions of `Fin 4` -/

def match0 : Part 4 := fun i => match i.val with | 0 => 0 | 1 => 0 | _ => 1
def match1 : Part 4 := fun i => match i.val with | 0 => 0 | 1 => 1 | 2 => 0 | _ => 1
def match2 : Part 4 := fun i => match i.val with | 0 => 0 | 1 => 1 | 2 => 1 | _ => 0

def matchingPartition : Fin 3 → Part 4
  | 0 => match0
  | 1 => match1
  | 2 => match2

/-- An injective common refinement (meet equals the discrete partition). -/
def MeetDiscrete {n : Nat} (p q : Part n) : Prop :=
  Refines (meet p q) (discrete n)

theorem meetDiscrete_symm {n : Nat} {p q : Part n} (h : MeetDiscrete p q) :
    MeetDiscrete q p :=
  refines_trans (meet_comm q p).1 h

/-- Binary-cap feasibility: each vertex receives one of the three balanced
binary partitions, and adjacent vertices have injective common refinement. -/
def BinaryCapFeasible {m : Nat} (G : Graph m) : Prop :=
  ∃ p : Fin m → Part 4,
    (∀ v, p v = match0 ∨ p v = match1 ∨ p v = match2) ∧
    (∀ u v, G.adj u v = true → MeetDiscrete (p u) (p v))

/-- The color label read off a binary partition. -/
def matchingColor (q : Part 4) : Fin 3 :=
  if q ⟨0, by decide⟩ = q ⟨1, by decide⟩ then 0
  else if q ⟨0, by decide⟩ = q ⟨2, by decide⟩ then 1
  else if q ⟨0, by decide⟩ = q ⟨3, by decide⟩ then 2
  else 0

private theorem matchingPartition_member (k : Fin 3) :
    matchingPartition k = match0 ∨ matchingPartition k = match1 ∨
      matchingPartition k = match2 := by
  match k with
  | ⟨0, _⟩ => exact Or.inl rfl
  | ⟨1, _⟩ => exact Or.inr (Or.inl rfl)
  | ⟨2, _⟩ => exact Or.inr (Or.inr rfl)

private theorem matchingColor_matchingPartition (k : Fin 3) :
    matchingColor (matchingPartition k) = k := by
  match k with
  | ⟨0, _⟩ => rfl
  | ⟨1, _⟩ => rfl
  | ⟨2, _⟩ => rfl

private theorem matching_meet_discrete_of_ne (a b : Fin 3) (h : a ≠ b) :
    MeetDiscrete (matchingPartition a) (matchingPartition b) := by
  revert a b
  unfold MeetDiscrete Refines meet normalizeNat
  decide

private theorem matching_meet_self_not_discrete (a : Fin 3) :
    ¬ MeetDiscrete (matchingPartition a) (matchingPartition a) := by
  revert a
  unfold MeetDiscrete Refines meet normalizeNat
  decide

private theorem matching_meet_discrete_color_ne (a b : Fin 3)
    (hd : MeetDiscrete (matchingPartition a) (matchingPartition b)) :
    matchingColor (matchingPartition a) ≠ matchingColor (matchingPartition b) := by
  by_cases hab : a = b
  · subst hab
    exact absurd hd (matching_meet_self_not_discrete a)
  · rw [matchingColor_matchingPartition a, matchingColor_matchingPartition b]
    exact hab

theorem threeColorable_iff_binaryCap {m : Nat} (G : Graph m) :
    ThreeColorable G ↔ BinaryCapFeasible G := by
  constructor
  · intro h
    rcases h with ⟨c, hc⟩
    refine ⟨fun v => matchingPartition (c v), ?_, ?_⟩
    · intro v
      exact matchingPartition_member (c v)
    · intro u v hadj
      have hne : c u ≠ c v := hc u v hadj
      exact matching_meet_discrete_of_ne (c u) (c v) hne
  · intro h
    rcases h with ⟨p, hmem, hdisc⟩
    let c : Fin m → Fin 3 := fun v => matchingColor (p v)
    refine ⟨c, ?_⟩
    intro u v hadj
    have hpq : MeetDiscrete (p u) (p v) := hdisc u v hadj
    rcases hmem u with hu | hu | hu <;> rcases hmem v with hv | hv | hv
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 0 0 hpq
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 0 1 hpq
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 0 2 hpq
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 1 0 hpq
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 1 1 hpq
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 1 2 hpq
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 2 0 hpq
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 2 1 hpq
    · rw [hu, hv] at hpq
      change matchingColor (p u) ≠ matchingColor (p v)
      rw [hu, hv]
      exact matching_meet_discrete_color_ne 2 2 hpq

/-! ## Collision sets and exact minimum collision table on four inputs -/

/-- Unordered input pairs of `Fin 4` (six pairs). -/
def pairs4 : List (Fin 4 × Fin 4) :=
  [((0 : Fin 4), (1 : Fin 4)), ((0 : Fin 4), (2 : Fin 4)),
   ((0 : Fin 4), (3 : Fin 4)), ((1 : Fin 4), (2 : Fin 4)),
   ((1 : Fin 4), (3 : Fin 4)), ((2 : Fin 4), (3 : Fin 4))]

/-- Number of unordered input pairs identified by a partition of `Fin 4`. -/
def collisionCount4 (p : Part 4) : Nat :=
  (List.filter (fun ij => decide (p ij.1 = p ij.2)) pairs4).length

/-- Minimum number of identified pairs for a partition of `Fin 4` with `q`
classes. -/
def minCollisions4 : Nat → Nat
  | 1 => 6
  | 2 => 2
  | 3 => 1
  | _ => 0

/-- Every partition of four points with `q` classes has at least
`minCollisions4 q` identified unordered pairs. -/
private theorem collision_min_check : ∀ a b c d : Fin 4,
    minCollisions4 (classCount (fun i => match (i : Fin 4).val with
      | 0 => a | 1 => b | 2 => c | _ => d)) ≤
    collisionCount4 (fun i => match (i : Fin 4).val with
      | 0 => a | 1 => b | 2 => c | _ => d) := by
  decide

private theorem etaPart4 (p : Part 4) :
    p = (fun i : Fin 4 => match i.val with
      | 0 => p ⟨0, by decide⟩ | 1 => p ⟨1, by decide⟩
      | 2 => p ⟨2, by decide⟩ | _ => p ⟨3, by decide⟩) := by
  funext i
  match i with
  | ⟨0, _⟩ => rfl
  | ⟨1, _⟩ => rfl
  | ⟨2, _⟩ => rfl
  | ⟨3, _⟩ => rfl

theorem collisionCount4_ge_minCollisions4 (p : Part 4) :
    minCollisions4 (classCount p) ≤ collisionCount4 p := by
  rw [etaPart4 p]
  exact collision_min_check (p ⟨0, by decide⟩) (p ⟨1, by decide⟩)
    (p ⟨2, by decide⟩) (p ⟨3, by decide⟩)

theorem minCollisions4_convex :
    (minCollisions4 2 : Nat) * 2 ≤ minCollisions4 1 + minCollisions4 3 ∧
    (minCollisions4 3 : Nat) * 2 ≤ minCollisions4 2 + minCollisions4 4 := by
  decide

private theorem q_sq_pow_check :
    ∀ q : Fin 4, ((q.val + 1) * (q.val + 1)) * 2 ^ minCollisions4 (q.val + 1) ≥ 16 := by
  decide

theorem q_sq_mul_two_pow_minCollisions4 (q : Nat) (hq1 : 1 ≤ q) (hq4 : q ≤ 4) :
    q * q * 2 ^ minCollisions4 q ≥ 16 := by
  have hq : q - 1 + 1 = q := by omega
  have h := q_sq_pow_check ⟨q - 1, by omega⟩
  simpa [hq] using h


/-! ## Exact collision set counting and independence bounds -/

private theorem sumList_map_add {α : Type} (l : List α) (f g : α → Nat) :
    sumList (l.map (fun x => f x + g x)) = sumList (l.map f) + sumList (l.map g) := by
  induction l with
  | nil => simp [sumList]
  | cons a as ih =>
    simp [sumList, ih, Nat.add_assoc, Nat.add_left_comm, Nat.add_comm]

private theorem length_filter_eq_sum_indicators {α : Type} (l : List α) (b : α → Bool) :
    (List.filter b l).length =
      sumList (l.map (fun x => if b x = true then 1 else 0)) := by
  induction l with
  | nil => simp [sumList]
  | cons x xs ih =>
    by_cases hx : b x = true
    · rw [List.filter_cons_of_pos hx]
      simp [sumList, hx, ih, Nat.add_comm]
    · have hxf : b x = false := by cases h : b x <;> simp_all
      rw [List.filter_cons_of_neg (by simp [hxf])]
      simp [sumList, hxf, ih]

private theorem length_filter_cons {α : Type} (b : α → Bool) (x : α) (xs : List α) :
    (List.filter b (x :: xs)).length =
      (List.filter b xs).length + (if b x = true then 1 else 0) := by
  by_cases hx : b x = true
  · rw [List.filter_cons_of_pos hx]
    simp [hx]
  · have hxf : b x = false := by cases h : b x <;> simp_all
    rw [List.filter_cons_of_neg (by simp [hxf])]
    simp [hxf]

private theorem nodup_filter {α : Type} (p : α → Bool) {l : List α}
    (h : l.Nodup) : (List.filter p l).Nodup := by
  induction l with
  | nil => simp
  | cons a as ih =>
    have h' := List.nodup_cons.mp h
    by_cases ha : p a = true
    · rw [List.filter_cons_of_pos ha, List.nodup_cons]
      constructor
      · intro hmem
        exact h'.1 (List.mem_filter.mp hmem).1
      · exact ih h'.2
    · have haf : ¬ p a = true := ha
      rw [List.filter_cons_of_neg haf]
      exact ih h'.2

private theorem sumList_le_length_of_le_one {l : List Nat}
    (h : ∀ x ∈ l, x ≤ 1) : sumList l ≤ l.length := by
  induction l with
  | nil => simp [sumList]
  | cons a as ih =>
    simp only [sumList, List.length_cons]
    have ha : a ≤ 1 := h a (by simp)
    have has : ∀ x ∈ as, x ≤ 1 := fun x hx => h x (by simp [hx])
    have := ih has
    omega

private theorem sumList_le_length_mul {l : List Nat} {α : Nat}
    (h : ∀ x ∈ l, x ≤ α) : sumList l ≤ l.length * α := by
  induction l with
  | nil => simp [sumList]
  | cons a as ih =>
    simp only [sumList, List.length_cons]
    have ha : a ≤ α := h a (by simp)
    have has : ∀ x ∈ as, x ≤ α := fun x hx => h x (by simp [hx])
    have ih' := ih has
    rw [Nat.succ_mul, Nat.add_comm]
    omega

private theorem sumList_map_le {α : Type} {l : List α} {f g : α → Nat}
    (h : ∀ x ∈ l, f x ≤ g x) :
    sumList (List.map f l) ≤ sumList (List.map g l) := by
  induction l with
  | nil => simp [sumList]
  | cons a as ih =>
    simp only [List.map_cons, sumList]
    have ha : f a ≤ g a := h a (by simp)
    have has : ∀ x ∈ as, f x ≤ g x := fun x hx => h x (by simp [hx])
    have := ih has
    omega

private theorem sumList_map_zero {α : Type} (l : List α) :
    sumList (List.map (fun _ : α => 0) l) = 0 := by
  induction l with
  | nil => simp [sumList]
  | cons a as ih =>
    simp [sumList, ih]

private theorem filter_length_le_one_of_pairwise {m : Nat} {p : Fin m → Part 4}
    (hpair : ∀ i j : Fin m, i ≠ j → Refines (meet (p i) (p j)) (discrete 4))
    {a b : Fin 4} (hab : a ≠ b) :
    (List.filter (fun i => decide (p i a = p i b)) (List.finRange m)).length ≤ 1 := by
  cases hf : (List.filter (fun i => decide (p i a = p i b)) (List.finRange m)) with
  | nil => simp
  | cons i rest =>
    cases rest with
    | nil => simp
    | cons j more =>
      have hnod : (i :: j :: more).Nodup := by
        rw [← hf]
        exact nodup_filter _ (List.nodup_finRange m)
      have hij : i ≠ j := by
        intro heq
        subst heq
        have hmem : i ∈ (i :: i :: more) := by simp
        have h1 := (List.nodup_cons.mp hnod).1
        have hmem' : i ∈ (i :: more) := by simp
        exact h1 hmem'
      have hi_in : i ∈ List.filter (fun k => decide (p k a = p k b)) (List.finRange m) := by
        rw [hf]; simp
      have hj_in : j ∈ List.filter (fun k => decide (p k a = p k b)) (List.finRange m) := by
        rw [hf]; simp
      have hi : p i a = p i b := by
        have h := (List.mem_filter.mp hi_in).2
        simpa using h
      have hj : p j a = p j b := by
        have h := (List.mem_filter.mp hj_in).2
        simpa using h
      have hmeet : (meet (p i) (p j)) a = (meet (p i) (p j)) b := by
        apply (normalizeNat_kernel_iff (fun x => (p i x, p j x)) a b).mpr
        exact Prod.ext hi hj
      have hdisc := hpair i j hij a b hmeet
      have : a = b := by simpa [discrete] using hdisc
      exact absurd this hab

private theorem collision_double_count (p : Fin m → Part 4) :
    sumList (List.map (fun i => collisionCount4 (p i)) (List.finRange m)) =
      sumList (pairs4.map (fun ij =>
        (List.filter (fun i => decide (p i ij.1 = p i ij.2)) (List.finRange m)).length)) := by
  induction (List.finRange m) with
  | nil =>
    simp only [List.map_nil, sumList, List.filter_nil, List.length_nil]
    exact (sumList_map_zero pairs4).symm
  | cons x xs ih =>
    -- rewrite the right side using length_filter_cons for each pair
    have hR : sumList (pairs4.map (fun ij =>
        (List.filter (fun i => decide (p i ij.1 = p i ij.2)) (x :: xs)).length)) =
        sumList (pairs4.map (fun ij =>
          (List.filter (fun i => decide (p i ij.1 = p i ij.2)) xs).length)) +
        sumList (pairs4.map (fun ij =>
          if (decide (p x ij.1 = p x ij.2)) = true then 1 else 0)) := by
      rw [← sumList_map_add (pairs4)
        (fun ij => (List.filter (fun i => decide (p i ij.1 = p i ij.2)) xs).length)
        (fun ij => if (decide (p x ij.1 = p x ij.2)) = true then 1 else 0)]
      congr 1
      apply List.map_congr_left
      intro ij _
      exact length_filter_cons (fun i => decide (p i ij.1 = p i ij.2)) x xs
    simp only [List.map_cons, sumList]
    rw [hR]
    have hcol : collisionCount4 (p x) =
        sumList (pairs4.map (fun ij =>
          if (decide (p x ij.1 = p x ij.2)) = true then 1 else 0)) := by
      unfold collisionCount4
      exact length_filter_eq_sum_indicators pairs4 (fun ij => decide (p x ij.1 = p x ij.2))
    rw [hcol]
    have ih' := ih
    rw [← ih']
    simp [Nat.add_assoc, Nat.add_comm, Nat.add_left_comm]

private theorem pairs4_distinct_bool :
    pairs4.all (fun ij => decide (ij.1 ≠ ij.2)) = true := by decide

private theorem pairs4_distinct {ij : Fin 4 × Fin 4} (h : ij ∈ pairs4) : ij.1 ≠ ij.2 := by
  have hall := List.all_eq_true.mp pairs4_distinct_bool ij h
  simpa using hall

private theorem pairs4_length : pairs4.length = 6 := by decide

theorem collisionSet_independent {m : Nat} (G : Graph m) (p : Fin m → Part 4)
    (hadj : ∀ i j : Fin m, G.adj i j = true → MeetDiscrete (p i) (p j))
    {a b : Fin 4} (hab : a ≠ b) :
    ∀ i j : Fin m,
      decide (p i a = p i b) = true → decide (p j a = p j b) = true →
      G.adj i j = false := by
  intro i j hi hj
  cases h : G.adj i j with
  | false => rfl
  | true =>
    exfalso
    have hmi : p i a = p i b := by simpa using hi
    have hmj : p j a = p j b := by simpa using hj
    have hmeet : (meet (p i) (p j)) a = (meet (p i) (p j)) b := by
      apply (normalizeNat_kernel_iff (fun x => (p i x, p j x)) a b).mpr
      exact Prod.ext hmi hmj
    have hdisc := hadj i j h a b hmeet
    have : a = b := by simpa [discrete] using hdisc
    exact hab this

/-- Graph-independent-set bound on the size of an independent set. -/
def IndependenceBound {m : Nat} (G : Graph m) (α : Nat) : Prop :=
  ∀ f : Fin m → Bool,
    (∀ i j : Fin m, f i = true → f j = true → G.adj i j = false) →
    (List.filter (fun i => f i) (List.finRange m)).length ≤ α

theorem collision_bound_of_indBound {m : Nat} (G : Graph m) (α : Nat)
    (hα : IndependenceBound G α) (p : Fin m → Part 4)
    (hadj : ∀ i j : Fin m, G.adj i j = true → MeetDiscrete (p i) (p j)) :
    sumList (List.map (fun i => collisionCount4 (p i)) (List.finRange m)) ≤ 6 * α := by
  rw [collision_double_count p]
  have hterms : ∀ ij ∈ pairs4.map (fun ij =>
      (List.filter (fun i => decide (p i ij.1 = p i ij.2)) (List.finRange m)).length),
      True := by
    intro _ _; trivial
  have hbound : ∀ ij ∈ pairs4,
      (List.filter (fun i => decide (p i ij.1 = p i ij.2)) (List.finRange m)).length ≤ α := by
    intro ij hij
    have hdist : ij.1 ≠ ij.2 := pairs4_distinct hij
    apply hα (fun i => decide (p i ij.1 = p i ij.2))
    intro i j hi hj
    exact collisionSet_independent G p hadj hdist i j hi hj
  have hsum := sumList_le_length_mul
    (l := pairs4.map (fun ij =>
      (List.filter (fun i => decide (p i ij.1 = p i ij.2)) (List.finRange m)).length))
    (α := α) (by
      intro x hx
      rcases List.mem_map.mp hx with ⟨ij, hij, rfl⟩
      exact hbound ij hij)
  rw [List.length_map, pairs4_length] at hsum
  exact hsum

theorem collision_bound_pairwise {m : Nat} (p : Fin m → Part 4)
    (hpair : ∀ i j : Fin m, i ≠ j → Refines (meet (p i) (p j)) (discrete 4)) :
    sumList (List.map (fun i => collisionCount4 (p i)) (List.finRange m)) ≤ 6 := by
  rw [collision_double_count p]
  have hterm : ∀ x ∈ pairs4.map (fun ij =>
      (List.filter (fun i => decide (p i ij.1 = p i ij.2)) (List.finRange m)).length),
      x ≤ 1 := by
    intro x hx
    rcases List.mem_map.mp hx with ⟨ij, hij, rfl⟩
    exact filter_length_le_one_of_pairwise hpair (pairs4_distinct hij)
  have hsum := sumList_le_length_of_le_one hterm
  rw [List.length_map, pairs4_length] at hsum
  exact hsum

theorem collisionSum_minCollisions4_le {m : Nat} (p : Fin m → Part 4)
    (hpair : ∀ i j : Fin m, i ≠ j → Refines (meet (p i) (p j)) (discrete 4)) :
    sumList (List.map (fun i => minCollisions4 (classCount (p i))) (List.finRange m)) ≤ 6 := by
  have hmono := sumList_map_le
    (l := List.finRange m)
    (f := fun i => minCollisions4 (classCount (p i)))
    (g := fun i => collisionCount4 (p i))
    (by
      intro x _
      exact collisionCount4_ge_minCollisions4 (p x))
  have hbd := collision_bound_pairwise p hpair
  omega

end Graph
end NecessaryOrganization
