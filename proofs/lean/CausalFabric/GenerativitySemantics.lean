import Mathlib

/-!
# Generativity semantics: actual-history, existential, and conflict-robust

Finite cores for Wave-5 generativity semantics.  A `BranchSystem` is a finitely
branching rooted transition structure labelled by operational types (here `ℕ`
labels; no type encoding is assumed).  We distinguish:

* `ExistentialGen`: some infinite branch is progressive;
* `ConflictRobustGen`: every reachable node can continue and every infinite
  branch is progressive;
* `AllFinitePathsProgressive`: every finite path from the root has pairwise
  distinct labels (a finite-prefix condition).

The main theorems show that `AllFinitePathsProgressive` together with
reachable seriality is exactly conflict-robust generativity, that in a
deterministic serial system existential and conflict-robust semantics coincide,
and that the uniform binary tree is an existential escape that is not
conflict-robust.  Non-vacuous witnesses include an infinite ray (all three
semantics hold) and a finite two-state deterministic cycle (none does).
-/

namespace CausalFabric.GenerativitySemantics

open Function

/-- A finitely branching rooted transition system with operational-type labels. -/
structure BranchSystem (State : Type) [DecidableEq State] where
  root : State
  label : State → ℕ
  next : State → Finset State

namespace BranchSystem

variable {State : Type} [DecidableEq State] (S : BranchSystem State)

/-- A finite path of `n` transitions, i.e. `n+1` nodes, starting at a given
node.  We use `Fin (n+1)` so that the endpoint is `Fin.last n`. -/
def FinPathFrom (n : ℕ) (x : Fin (n + 1) → State) : Prop :=
  ∀ i : Fin n, x i.succ ∈ S.next (x i.castSucc)

/-- A finite path from the root. -/
def FinPath (n : ℕ) (x : Fin (n + 1) → State) : Prop :=
  x 0 = S.root ∧ S.FinPathFrom n x

/-- Labels on a finite path are pairwise distinct. -/
def ProgressiveFin (n : ℕ) (x : Fin (n + 1) → State) : Prop :=
  ∀ i j : Fin (n + 1), i < j → S.label (x i) ≠ S.label (x j)

/-- Infinite path from the root. -/
def IsInfinitePath (x : ℕ → State) : Prop :=
  x 0 = S.root ∧ ∀ n, x (n + 1) ∈ S.next (x n)

/-- Labels along an infinite history are pairwise distinct. -/
def Progressive (x : ℕ → State) : Prop :=
  ∀ m n, m < n → S.label (x m) ≠ S.label (x n)

/-- Existential generativity: some infinite branch is progressive. -/
def ExistentialGen : Prop :=
  ∃ x, S.IsInfinitePath x ∧ S.Progressive x

/-- A specified actual history is progressive. -/
def ActualGen (x : ℕ → State) : Prop :=
  S.IsInfinitePath x ∧ S.Progressive x

/-- A state is reachable if it is the endpoint of some finite path from the
root. -/
def Reachable (a : State) : Prop :=
  ∃ (n : ℕ) (x : Fin (n + 1) → State), S.FinPath n x ∧ x (Fin.last n) = a

/-- Every reachable node has at least one successor: there are no finite
maximal branches. -/
def ReachableSerial : Prop :=
  ∀ a, S.Reachable a → (S.next a).Nonempty

/-- Conflict-robust / actual-branch generativity: every maximal branch is
infinite and progressive. -/
def ConflictRobustGen : Prop :=
  S.ReachableSerial ∧ ∀ x, S.IsInfinitePath x → S.Progressive x

/-- Finite-prefix condition: every finite path from the root has pairwise
distinct type labels. -/
def AllFinitePathsProgressive : Prop :=
  ∀ (n : ℕ) (x : Fin (n + 1) → State), S.FinPath n x → S.ProgressiveFin n x

/-- Finite-level existential condition: for every finite depth there exists
some progressive finite path of that depth.  This is the finite-level shadow of
existential generativity; it is weaker than the all-finite-paths condition. -/
def FiniteLevelExistential : Prop :=
  ∀ n : ℕ, ∃ x : Fin (n + 1) → State, S.FinPath n x ∧ S.ProgressiveFin n x

/-- The prefix of an infinite path of `n` transitions. -/
def pathPrefix (x : ℕ → State) (n : ℕ) : Fin (n + 1) → State :=
  fun i => x i.val

theorem prefix_isFinPath {x : ℕ → State} (hx : S.IsInfinitePath x) (n : ℕ) :
    S.FinPath n (pathPrefix x n) := by
  constructor
  · simpa [pathPrefix] using hx.1
  · intro i
    exact hx.2 i.val

/-- Existential generativity implies arbitrarily long progressive finite
prefixes (a finite-level consequence, not a finite certificate). -/
theorem finiteLevel_of_existentialGen (h : S.ExistentialGen) :
    S.FiniteLevelExistential := by
  obtain ⟨x, hx, hp⟩ := h
  intro n
  refine ⟨pathPrefix x n, S.prefix_isFinPath hx n, ?_⟩
  intro i j hij
  have hval : i.val < j.val := hij
  exact hp i.val j.val hval

theorem progressive_of_progressiveFin {n : ℕ} {x : Fin (n + 1) → State}
    (h : S.ProgressiveFin n x) {m : ℕ} (hm : m < n) :
    S.label (x ⟨m, by omega⟩) ≠ S.label (x ⟨m + 1, by omega⟩) := by
  exact h ⟨m, by omega⟩ ⟨m + 1, by omega⟩ (by simp)

/-- Sufficiency of the finite-prefix condition.  If every reachable node can
continue and every finite path is progressive, then every infinite branch is
progressive (and no finite branch is maximal). -/
theorem conflictRobust_of_allFinitePathsProgressive
    (hser : S.ReachableSerial) (hfin : S.AllFinitePathsProgressive) :
    S.ConflictRobustGen := by
  refine ⟨hser, ?_⟩
  intro x hx
  intro m n hmn
  let N := n
  have hfinN := hfin N (pathPrefix x N) (S.prefix_isFinPath hx N)
  have hmN : m < N + 1 := by omega
  have hnN : n < N + 1 := by omega
  have hlt : (⟨m, hmN⟩ : Fin (N + 1)) < ⟨n, hnN⟩ := by
    simp [Fin.lt_def, hmn]
  have hne := hfinN ⟨m, hmN⟩ ⟨n, hnN⟩ hlt
  simpa [pathPrefix] using hne

/-- Extend a finite path by one successor of its endpoint. -/
theorem finPath_extend_last {m : ℕ} {z : Fin (m + 1) → State}
    (hz : S.FinPath m z) {b : State}
    (hb : b ∈ S.next (z (Fin.last m))) :
    S.FinPath (m + 1) (Fin.snoc (fun i : Fin (m + 1) => z i) b) := by
  constructor
  · have h0 : (0 : Fin (m + 2)) = (0 : Fin (m + 1)).castSucc := rfl
    rw [h0, Fin.snoc_castSucc]
    exact hz.1
  · intro i
    refine Fin.lastCases ?_ ?_ i
    · have hlast : (Fin.last m).succ = Fin.last (m + 1) := rfl
      have hcast : (Fin.last m).castSucc = (Fin.last m : Fin (m + 1)).castSucc := rfl
      rw [hlast, hcast, Fin.snoc_last, Fin.snoc_castSucc]
      exact hb
    · intro j
      have hsucc : (j.castSucc : Fin (m + 1)).succ = (j.succ : Fin (m + 1)).castSucc := rfl
      rw [hsucc, Fin.snoc_castSucc, Fin.snoc_castSucc]
      exact hz.2 j

/-- Reachability is preserved by one successor step. -/
theorem reachable_step {a b : State} (ha : S.Reachable a)
    (hb : b ∈ S.next a) : S.Reachable b := by
  obtain ⟨m, z, hz, hlast⟩ := ha
  refine ⟨m + 1, Fin.snoc (fun i : Fin (m + 1) => z i) b, ?_, ?_⟩
  · apply S.finPath_extend_last hz
    simpa [hlast] using hb
  · simp [Fin.snoc_last]

/-- A chosen infinite tail from the end of a finite path, carrying its
reachability proof. -/
noncomputable def reachableTail (hser : S.ReachableSerial) {m : ℕ}
    {z : Fin (m + 1) → State} (hz : S.FinPath m z) :
    ℕ → {a : State // S.Reachable a}
  | 0 => ⟨z (Fin.last m), ⟨m, z, hz, rfl⟩⟩
  | k + 1 =>
      let p := reachableTail hser hz k
      let b := Classical.choose (hser p.1 p.2)
      ⟨b, S.reachable_step p.2 (Classical.choose_spec (hser p.1 p.2))⟩

/-- Glue a finite path to the chosen infinite tail. -/
noncomputable def infiniteExtension (hser : S.ReachableSerial) {m : ℕ}
    {z : Fin (m + 1) → State} (hz : S.FinPath m z) : ℕ → State :=
  fun k => if hk : k ≤ m then z ⟨k, Nat.lt_succ_of_le hk⟩
           else (S.reachableTail hser hz (k - m)).1

theorem infiniteExtension_prefix (hser : S.ReachableSerial) {m : ℕ}
    {z : Fin (m + 1) → State} (hz : S.FinPath m z) :
    ∀ i : Fin (m + 1), S.infiniteExtension hser hz i.val = z i := by
  intro i
  have hi : i.val ≤ m := Nat.lt_succ_iff.mp i.isLt
  simp [infiniteExtension, hi]

theorem infiniteExtension_isInfinitePath (hser : S.ReachableSerial) {m : ℕ}
    {z : Fin (m + 1) → State} (hz : S.FinPath m z) :
    S.IsInfinitePath (S.infiniteExtension hser hz) := by
  constructor
  · have h := S.infiniteExtension_prefix hser hz 0
    simpa [hz.1] using h
  · intro n
    by_cases hn : n < m
    · have hstep := hz.2 ⟨n, hn⟩
      have h1 : n ≤ m := le_of_lt hn
      have h2 : n + 1 ≤ m := Nat.succ_le_of_lt hn
      simp only [infiniteExtension, dif_pos h1, dif_pos h2]
      simpa [Fin.succ_mk, Fin.castSucc_mk] using hstep
    · have hnm : n = m ∨ m < n := by omega
      by_cases heq : n = m
      · subst n
        simp only [infiniteExtension, dif_pos (le_refl m), dif_neg (by omega : ¬ m + 1 ≤ m)]
        change ((S.reachableTail hser hz ((m + 1) - m)).1) ∈ S.next (z ⟨m, by omega⟩)
        have hsub : (m + 1) - m = 1 := by omega
        rw [hsub]
        simp only [reachableTail]
        exact Classical.choose_spec (hser (z (Fin.last m)) ⟨m, z, hz, rfl⟩)
      · have hgt : m < n := by omega
        have h1 : ¬ n ≤ m := by omega
        have h2 : ¬ n + 1 ≤ m := by omega
        simp only [infiniteExtension, dif_neg h1, dif_neg h2]
        have hsub : (n + 1) - m = (n - m) + 1 := by omega
        rw [hsub]
        change (S.reachableTail hser hz ((n - m) + 1)).1 ∈
          S.next (S.reachableTail hser hz (n - m)).1
        simp only [reachableTail]
        exact Classical.choose_spec (hser (S.reachableTail hser hz (n - m)).1
          (S.reachableTail hser hz (n - m)).2)

/-- Necessity of the finite-prefix condition: conflict-robust generativity
forces every finite path to have pairwise distinct labels. -/
theorem allFinitePathsProgressive_of_conflictRobust
    (hc : S.ConflictRobustGen) : S.AllFinitePathsProgressive := by
  intro n x hx
  intro i j hij
  let y := S.infiniteExtension hc.1 hx
  have hy : S.IsInfinitePath y := S.infiniteExtension_isInfinitePath hc.1 hx
  have hpi : y i.val = x i := S.infiniteExtension_prefix hc.1 hx i
  have hpj : y j.val = x j := S.infiniteExtension_prefix hc.1 hx j
  have hprog := hc.2 y hy i.val j.val hij
  simpa [hpi, hpj] using hprog

/-- **Exact finite condition.**  Under reachable seriality, conflict-robust
generativity is equivalent to the finite-prefix condition: every finite path
from the root has pairwise distinct labels. -/
theorem conflictRobust_iff_allFinitePathsProgressive
    (hser : S.ReachableSerial) :
    S.ConflictRobustGen ↔ S.AllFinitePathsProgressive := by
  constructor
  · exact S.allFinitePathsProgressive_of_conflictRobust
  · intro hfin
    exact S.conflictRobust_of_allFinitePathsProgressive hser hfin

end BranchSystem

/-! ## Deterministic semantics -/

namespace BranchSystem

variable {State : Type} [DecidableEq State] (S : BranchSystem State)

/-- Determinism: at most one successor per state. -/
def Deterministic : Prop :=
  ∀ a, (S.next a).card ≤ 1

/-- Every state has a successor. -/
def Serial : Prop :=
  ∀ a, (S.next a).Nonempty

theorem reachableSerial_of_serial (h : S.Serial) : S.ReachableSerial :=
  fun a _ => h a

/-- In a deterministic system, two infinite paths from the root are equal. -/
theorem deterministic_unique_infinitePath (hdet : S.Deterministic)
    {x y : ℕ → State} (hx : S.IsInfinitePath x) (hy : S.IsInfinitePath y) :
    x = y := by
  funext n
  induction n with
  | zero => simpa [BranchSystem.IsInfinitePath] using hx.1.trans hy.1.symm
  | succ n ih =>
      have hmemx : x (n + 1) ∈ S.next (x n) := hx.2 n
      have hmemy : y (n + 1) ∈ S.next (y n) := hy.2 n
      rw [← ih] at hmemy
      have hsub : ({x (n + 1), y (n + 1)} : Finset State) ⊆ S.next (x n) := by
        intro z hz
        simp only [Finset.mem_insert, Finset.mem_singleton] at hz
        rcases hz with rfl | rfl
        · exact hmemx
        · exact hmemy
      have hcard : ({x (n + 1), y (n + 1)} : Finset State).card ≤ 1 :=
        le_trans (Finset.card_le_card hsub) (hdet (x n))
      by_contra hne
      have h2 : ({x (n + 1), y (n + 1)} : Finset State).card = 2 :=
        Finset.card_pair hne
      omega

/-- In a deterministic serial system, existential generativity and the
actual-branch/conflict-robust semantics coincide. -/
theorem deterministic_existential_iff_conflictRobust
    (hdet : S.Deterministic) (hser : S.Serial) :
    S.ExistentialGen ↔ S.ConflictRobustGen := by
  constructor
  · rintro ⟨x, hx, hprog⟩
    refine ⟨S.reachableSerial_of_serial hser, ?_⟩
    intro y hy
    have hyx : y = x := S.deterministic_unique_infinitePath hdet hy hx
    simpa [hyx] using hprog
  · intro hc
    obtain ⟨hser', huniv⟩ := hc
    -- choose the unique successor along an orbit from the root
    let step : State → State := fun a => Classical.choose (hser a)
    have hstep : ∀ a, step a ∈ S.next a := fun a => Classical.choose_spec (hser a)
    let x : ℕ → State := fun n => step^[n] S.root
    have hx : S.IsInfinitePath x := by
      constructor
      · simp [x]
      · intro n
        simpa [x, Function.iterate_succ_apply'] using hstep (step^[n] S.root)
    exact ⟨x, hx, huniv x hx⟩

end BranchSystem

/-! ## Concrete non-vacuous witnesses -/

/-- The infinite ray: state `n` has label `n` and unique successor `n+1`. -/
def raySystem : BranchSystem ℕ where
  root := 0
  label := id
  next := fun n => {n + 1}

theorem ray_reachable (a : ℕ) : raySystem.Reachable a := by
  refine ⟨a, fun i => i.val, ?_, ?_⟩
  · constructor
    · simp [raySystem]
    · intro i
      exact Finset.mem_singleton_self (i.val + 1)
  · rfl

theorem ray_reachableSerial : raySystem.ReachableSerial := by
  intro a _
  exact ⟨a + 1, by simp [raySystem]⟩

theorem ray_conflictRobust : raySystem.ConflictRobustGen := by
  refine ⟨?_, ?_⟩
  · intro a _
    refine ⟨a + 1, ?_⟩
    simp [raySystem]
  · intro x hx
    have hxid : ∀ n, x n = n := by
      intro n
      induction n with
      | zero => simpa [BranchSystem.IsInfinitePath, raySystem] using hx.1
      | succ n ih =>
          have hm := hx.2 n
          simp [raySystem, ih, Finset.mem_singleton] at hm
          exact hm
    intro m n hmn
    simp [raySystem, hxid m, hxid n]
    omega

theorem ray_allFinitePathsProgressive : raySystem.AllFinitePathsProgressive :=
  (raySystem.conflictRobust_iff_allFinitePathsProgressive ray_reachableSerial).mp
    ray_conflictRobust

theorem ray_actual_progressive : raySystem.ActualGen (fun n => n) := by
  constructor
  · constructor
    · simp [raySystem]
    · intro n
      simp [raySystem, Finset.mem_singleton]
  · intro m n hmn
    simp [raySystem]
    omega

/-- The uniform binary tree: nodes are finite bit strings, each node has two
children obtained by appending `false` or `true`; the type label is the number
of `true` bits. -/
def bitValue : Bool → ℕ
  | false => 0
  | true => 1

def bitCount : List Bool → ℕ
  | [] => 0
  | b :: bs => bitValue b + bitCount bs

def ones : ℕ → List Bool
  | 0 => []
  | n + 1 => ones n ++ [true]

def zeros : ℕ → List Bool
  | 0 => []
  | n + 1 => zeros n ++ [false]

theorem bitCount_append_single (l : List Bool) (b : Bool) :
    bitCount (l ++ [b]) = bitCount l + bitValue b := by
  induction l with
  | nil => simp [bitCount]
  | cons a l ih =>
      simp [bitCount, ih, Nat.add_assoc]

theorem bitCount_ones (n : ℕ) : bitCount (ones n) = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
      simp [ones, bitCount_append_single, ih, bitValue]

theorem bitCount_zeros (n : ℕ) : bitCount (zeros n) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih =>
      simp [zeros, bitCount_append_single, ih, bitValue]

def binaryTree : BranchSystem (List Bool) where
  root := []
  label := bitCount
  next := fun w => {w ++ [false], w ++ [true]}

theorem binaryTree_branching (w : List Bool) : (binaryTree.next w).card = 2 := by
  simp [binaryTree]

theorem binaryTree_not_deterministic : ¬ binaryTree.Deterministic := by
  intro hdet
  have h2 : (binaryTree.next []).card = 2 := binaryTree_branching []
  have h1 : (binaryTree.next []).card ≤ 1 := hdet []
  omega

theorem ones_path : binaryTree.IsInfinitePath (fun n => ones n) := by
  constructor
  · rfl
  · intro n
    simp [binaryTree, ones, Finset.mem_insert, Finset.mem_singleton]

theorem ones_progressive : binaryTree.Progressive (fun n => ones n) := by
  intro m n hmn
  simp [binaryTree, bitCount_ones]
  omega

theorem zeros_path : binaryTree.IsInfinitePath (fun n => zeros n) := by
  constructor
  · rfl
  · intro n
    simp [binaryTree, zeros, Finset.mem_insert, Finset.mem_singleton]

theorem zeros_not_progressive : ¬ binaryTree.Progressive (fun n => zeros n) := by
  intro hp
  have h := hp 0 1 (by decide)
  simp [binaryTree, zeros, bitCount, bitValue] at h

/-- **Binary-tree existential escape.**  The uniform finitely branching binary
tree has an infinite progressive branch (`ones`), but not every branch is
progressive (`zeros`); hence existential generativity holds while
conflict-robust generativity fails. -/
theorem binaryTree_existential_escape :
    binaryTree.ExistentialGen ∧ ¬ binaryTree.ConflictRobustGen := by
  constructor
  · exact ⟨fun n => ones n, ones_path, ones_progressive⟩
  · intro hc
    exact zeros_not_progressive (hc.2 (fun n => zeros n) zeros_path)

/-- The finite-prefix condition already fails on the zero branch at length 1. -/
theorem binaryTree_finitePrefix_fails :
    ¬ binaryTree.AllFinitePathsProgressive := by
  intro h
  let p : Fin 2 → List Bool := fun i => if i = 0 then [] else [false]
  have hpath : binaryTree.FinPath 1 p := by
    constructor
    · simp [p, binaryTree]
    · intro i
      fin_cases i
      simp [p, binaryTree, Finset.mem_insert, Finset.mem_singleton]
  have hp := h 1 p hpath
  have hlt : (0 : Fin 2) < (1 : Fin 2) := by decide
  have hne := hp 0 1 hlt
  simp [binaryTree, bitCount, p, bitValue] at hne

/-- The binary tree satisfies the finite-level existential condition for every
depth (use the all-ones prefixes), while failing the all-finite-paths condition.
This is the exact finite-level separation between existential and
conflict-robust semantics. -/
theorem binaryTree_finiteLevel_but_not_allPaths :
    binaryTree.FiniteLevelExistential ∧ ¬ binaryTree.AllFinitePathsProgressive := by
  constructor
  · intro n
    refine ⟨BranchSystem.pathPrefix (fun k => ones k) n, ?_, ?_⟩
    · exact binaryTree.prefix_isFinPath ones_path n
    · intro i j hij
      have hval : i.val < j.val := hij
      simp [BranchSystem.pathPrefix, binaryTree, bitCount_ones]
      omega
  · exact binaryTree_finitePrefix_fails

/-- A finite deterministic two-state cycle: labels `0` and `1` alternate. -/
def cycleSystem : BranchSystem Bool where
  root := false
  label := fun b => if b then 1 else 0
  next := fun b => {!b}

theorem cycle_deterministic : cycleSystem.Deterministic := by
  intro a
  cases a <;> simp [cycleSystem]

theorem cycle_serial : cycleSystem.Serial := by
  intro a
  cases a <;> simp [cycleSystem]

theorem cycle_not_existential : ¬ cycleSystem.ExistentialGen := by
  intro h
  obtain ⟨x, hx, hprog⟩ := h
  have h0 : x 0 = false := by simpa [BranchSystem.IsInfinitePath, cycleSystem] using hx.1
  have h1 : x 1 = true := by
    have hm := hx.2 0
    simpa [cycleSystem, h0, Finset.mem_singleton] using hm
  have h2 : x 2 = false := by
    have hm := hx.2 1
    simpa [cycleSystem, h1, Finset.mem_singleton] using hm
  have hne := hprog 0 2 (by decide)
  simp [cycleSystem, h0, h2] at hne

/-- A finite deterministic serial system with an infinite orbit that is not
progressive: existential generativity fails while determinism holds. -/
theorem cycle_finite_deterministic_witness :
    cycleSystem.Deterministic ∧ cycleSystem.Serial ∧ ¬ cycleSystem.ExistentialGen :=
  ⟨cycle_deterministic, cycle_serial, cycle_not_existential⟩

end CausalFabric.GenerativitySemantics

#print axioms CausalFabric.GenerativitySemantics.BranchSystem.conflictRobust_of_allFinitePathsProgressive
#print axioms CausalFabric.GenerativitySemantics.BranchSystem.deterministic_existential_iff_conflictRobust
#print axioms CausalFabric.GenerativitySemantics.ray_conflictRobust
#print axioms CausalFabric.GenerativitySemantics.binaryTree_existential_escape
#print axioms CausalFabric.GenerativitySemantics.binaryTree_finitePrefix_fails
#print axioms CausalFabric.GenerativitySemantics.cycle_not_existential

#print axioms CausalFabric.GenerativitySemantics.BranchSystem.conflictRobust_iff_allFinitePathsProgressive
#print axioms CausalFabric.GenerativitySemantics.BranchSystem.finiteLevel_of_existentialGen
#print axioms CausalFabric.GenerativitySemantics.ray_allFinitePathsProgressive
#print axioms CausalFabric.GenerativitySemantics.binaryTree_finiteLevel_but_not_allPaths

#print axioms CausalFabric.GenerativitySemantics.binaryTree_branching
#print axioms CausalFabric.GenerativitySemantics.binaryTree_not_deterministic
#print axioms CausalFabric.GenerativitySemantics.cycle_finite_deterministic_witness
