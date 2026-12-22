/-!
# Round 7B finite SLP certificates

This file formalizes a narrow, Mathlib-free slice of the Round 6
grammar-compressed query bound (Round-6 claims `R6QB-01`/`R6QB-02`), using
only Lean 4 core.

## Model

A one-dimensional straight-line program (SLP) is a finite DAG with `g` nodes
numbered `0, ..., g-1` in creation order.  Each node record carries its stored
expansion length `len` and a kind:

* `atom b`: a terminal bit `b` (well-formedness requires `len = 1`);
* `cat l r`: a binary concatenation of two earlier nodes `l, r < i`
  (well-formedness requires `len = len(l) + len(r)`).

The root is node `g - 1`.  `expandFuel` evaluates the SLP by bounded
recursion on the node index (fuel `g` suffices for every well-formed node).
`queryFuel` descends from the root using the stored child lengths and returns
`(bit, visited)` where `visited` counts every node record inspected,
including the terminal leaf.

## Formalized statements

* `SLP.expand_length_le`: every well-formed `g`-node SLP has expansion length
  `<= 2^(g-1)`.
* `SLP.query_result`: every valid point query returns the actual expanded bit
  and inspects at most `g` node records.
* `slp_expansion_query_bound`: bundled form of the two bounds above.
* `chainSLP_expansion_query_tight`: the self-concatenation chain with `g`
  nodes has expansion length exactly `2^(g-1)`, and every point query inspects
  exactly `g` nodes (matching the tightness construction of Round 6).

## Scope

This is the 1-D binary-concatenation SLP model with hash-consed nodes and the
declared node-inspection query unit.  It does not formalize the 2-D grammar,
the pointer-model lower bound over all query algorithms, balancing, or any CA
specific dynamic; those remain prose/citation or exact Python verification in
the Round 6 lane.
-/

namespace ContextualProofs
namespace Round7B

/-! ## SLP nodes and well-formedness -/

/-- The kind of an SLP node: a terminal bit or a binary concatenation of two
earlier node indices. -/
inductive SNodeKind (g : Nat) where
  | atom : Bool → SNodeKind g
  | cat : Fin g → Fin g → SNodeKind g

/-- An SLP node record with its declared expansion length metadata. -/
structure SNode (g : Nat) where
  len : Nat
  kind : SNodeKind g

/-- Well-formedness: atom nodes have length one, cat nodes reference earlier
nodes and have length equal to the sum of the child lengths. -/
def WellFormed {g : Nat} (nodes : Fin g → SNode g) : Prop :=
  (∀ (i : Fin g) (b : Bool), (nodes i).kind = SNodeKind.atom b → (nodes i).len = 1) ∧
  (∀ (i l r : Fin g), (nodes i).kind = SNodeKind.cat l r →
      l < i ∧ r < i ∧ (nodes i).len = (nodes l).len + (nodes r).len)

/-- A finite well-formed SLP with `g >= 1` nodes. -/
structure SLP where
  g : Nat
  pos : 0 < g
  nodes : Fin g → SNode g
  wf : WellFormed nodes

theorem SLP.root_val (S : SLP) : (S.g - 1) < S.g := by
  have h := S.pos
  omega

/-- The root is the last node in creation order. -/
def SLP.root (S : SLP) : Fin S.g := ⟨S.g - 1, S.root_val⟩

/-! ## Expansion and its length bound -/

/-- Expand node `i` using `f` units of fuel.  For a well-formed SLP, any
`f > i.val` is enough; the root uses `f = g`. -/
def expandFuel {g : Nat} (nodes : Fin g → SNode g) : Nat → Fin g → List Bool
  | 0, _ => []
  | f + 1, i =>
      match (nodes i).kind with
      | SNodeKind.atom b => [b]
      | SNodeKind.cat l r => expandFuel nodes f l ++ expandFuel nodes f r

/-- Expansion of the root of an SLP. -/
def SLP.expand (S : SLP) : List Bool :=
  expandFuel S.nodes S.g S.root

theorem expandFuel_atom {g : Nat} (nodes : Fin g → SNode g) (f : Nat) (i : Fin g)
    (b : Bool) (h : (nodes i).kind = SNodeKind.atom b) :
    expandFuel nodes (f + 1) i = [b] := by
  simp [expandFuel, h]

theorem expandFuel_cat {g : Nat} (nodes : Fin g → SNode g) (f : Nat) (i l r : Fin g)
    (h : (nodes i).kind = SNodeKind.cat l r) :
    expandFuel nodes (f + 1) i = expandFuel nodes f l ++ expandFuel nodes f r := by
  simp [expandFuel, h]

/-- `2^n` is twice `2^(n-1)` for positive `n` (the binary-concatenation
step used in both the length bound and the doubling chain). -/
theorem two_pow_eq_add_prev {n : Nat} (hn : 0 < n) :
    2 ^ n = 2 ^ (n - 1) + 2 ^ (n - 1) := by
  have hsucc : (n - 1).succ = n := by omega
  rw [← Nat.mul_two (2 ^ (n - 1)), ← Nat.pow_succ, hsucc]

/-- If two exponents are strictly below `c`, the sum of their powers of two
is at most `2^c`. -/
theorem pow_add_le_pow_of_lt {a b c : Nat} (ha : a < c) (hb : b < c) :
    2 ^ a + 2 ^ b ≤ 2 ^ c := by
  have hcpos : 0 < c := by omega
  have ha' : a ≤ c - 1 := by omega
  have hb' : b ≤ c - 1 := by omega
  have h1 : 2 ^ a ≤ 2 ^ (c - 1) := Nat.pow_le_pow_right (by decide) ha'
  have h2 : 2 ^ b ≤ 2 ^ (c - 1) := Nat.pow_le_pow_right (by decide) hb'
  have hsum : 2 ^ (c - 1) + 2 ^ (c - 1) = 2 ^ c := (two_pow_eq_add_prev hcpos).symm
  exact Nat.le_trans (Nat.add_le_add h1 h2) (Nat.le_of_eq hsum)

/-- For any node with enough fuel, the computed expansion length equals the
stored metadata length. -/
theorem expandFuel_length_eq_len {g : Nat} (nodes : Fin g → SNode g)
    (hwf : WellFormed nodes) :
    ∀ (f : Nat) (i : Fin g), i.val < f →
      (expandFuel nodes f i).length = (nodes i).len := by
  intro f
  induction f with
  | zero =>
      intro i hi
      omega
  | succ f ih =>
      intro i hi
      cases hkind : (nodes i).kind with
      | atom b =>
          rw [expandFuel_atom nodes f i b hkind]
          exact (hwf.1 i b hkind).symm
      | cat l r =>
          have hcat := hwf.2 i l r hkind
          have hl : l.val < f := by
            have hli : l.val < i.val := Fin.lt_def.mp hcat.1
            omega
          have hr : r.val < f := by
            have hri : r.val < i.val := Fin.lt_def.mp hcat.2.1
            omega
          rw [expandFuel_cat nodes f i l r hkind, List.length_append,
            ih l hl, ih r hr, hcat.2.2]

/-- Inductive node-index bound: the expansion of node `i` has length at most
`2^i.val`. -/
theorem expandFuel_length_le_pow {g : Nat} (nodes : Fin g → SNode g)
    (hwf : WellFormed nodes) :
    ∀ (f : Nat) (i : Fin g), i.val < f →
      (expandFuel nodes f i).length ≤ 2 ^ i.val := by
  intro f
  induction f with
  | zero =>
      intro i hi
      omega
  | succ f ih =>
      intro i hi
      cases hkind : (nodes i).kind with
      | atom b =>
          rw [expandFuel_atom nodes f i b hkind]
          exact Nat.one_le_two_pow
      | cat l r =>
          have hcat := hwf.2 i l r hkind
          have hl : l.val < f := by
            have hli : l.val < i.val := Fin.lt_def.mp hcat.1
            omega
          have hr : r.val < f := by
            have hri : r.val < i.val := Fin.lt_def.mp hcat.2.1
            omega
          rw [expandFuel_cat nodes f i l r hkind, List.length_append]
          have hl_le := ih l hl
          have hr_le := ih r hr
          have hpow : 2 ^ l.val + 2 ^ r.val ≤ 2 ^ i.val := by
            apply pow_add_le_pow_of_lt
            · exact Fin.lt_def.mp hcat.1
            · exact Fin.lt_def.mp hcat.2.1
          exact Nat.le_trans (Nat.add_le_add hl_le hr_le) hpow

/-- **Expansion bound.**  A well-formed `g`-node SLP has expansion length at
most `2^(g-1)` (the tight doubling-chain size). -/
theorem SLP.expand_length_le (S : SLP) :
    S.expand.length ≤ 2 ^ (S.g - 1) := by
  have hroot_lt : S.root.val < S.g := by
    change S.g - 1 < S.g
    exact S.root_val
  have h := expandFuel_length_le_pow S.nodes S.wf S.g S.root hroot_lt
  have hroot_eq : S.root.val = S.g - 1 := rfl
  simpa [SLP.expand, hroot_eq] using h

/-! ## Point queries -/

/-- Descend from node `i` to `pos` using the stored child lengths; return the
terminal bit and the number of inspected node records (including the leaf). -/
def queryFuel {g : Nat} (nodes : Fin g → SNode g) : Nat → Fin g → Nat → Option (Bool × Nat)
  | 0, _, _ => none
  | f + 1, i, pos =>
      match (nodes i).kind with
      | SNodeKind.atom b => if pos = 0 then some (b, 1) else none
      | SNodeKind.cat l r =>
          if pos < (nodes l).len then
            match queryFuel nodes f l pos with
            | some (bit, visits) => some (bit, visits + 1)
            | none => none
          else
            if pos - (nodes l).len < (nodes r).len then
              match queryFuel nodes f r (pos - (nodes l).len) with
              | some (bit, visits) => some (bit, visits + 1)
              | none => none
            else none

/-- Point query on an SLP. -/
def SLP.query (S : SLP) (pos : Nat) : Option (Bool × Nat) :=
  queryFuel S.nodes S.g S.root pos

/-- A successful query inspects at most the available fuel; for the root with
`f = g` this yields the `g`-node inspection bound. -/
theorem queryFuel_visits_le {g : Nat} (nodes : Fin g → SNode g) :
    ∀ (f : Nat) (i : Fin g) (pos : Nat) (bit : Bool) (visits : Nat),
      queryFuel nodes f i pos = some (bit, visits) → visits ≤ f := by
  intro f
  induction f with
  | zero =>
      intro i pos bit visits h
      simp [queryFuel] at h
  | succ f ih =>
      intro i pos bit visits h
      cases hkind : (nodes i).kind with
      | atom b =>
          simp [queryFuel, hkind] at h
          rcases h with ⟨_, hv⟩
          omega
      | cat l r =>
          rw [queryFuel] at h
          simp only [hkind] at h
          by_cases hleft : pos < (nodes l).len
          · rw [ite_eq_left hleft] at h
            cases hq : queryFuel nodes f l pos with
            | none =>
                rw [hq] at h
                cases h
            | some p =>
                rcases p with ⟨bit', visits'⟩
                rw [hq] at h
                have hp := Option.some.inj h
                rcases hp with ⟨hbit, hvis⟩
                have := ih l pos bit visits' hq
                omega
          · rw [ite_eq_right hleft] at h
            by_cases hright : pos - (nodes l).len < (nodes r).len
            · rw [ite_eq_left hright] at h
              cases hq : queryFuel nodes f r (pos - (nodes l).len) with
              | none =>
                  rw [hq] at h
                  cases h
              | some p =>
                  rcases p with ⟨bit', visits'⟩
                  rw [hq] at h
                  have hp := Option.some.inj h
                  rcases hp with ⟨hbit, hvis⟩
                  have := ih r (pos - (nodes l).len) bit visits' hq
                  omega
            · rw [ite_eq_right hright] at h
              cases h

/-- Query correctness: on a well-formed SLP, a query within the stored length
returns the actual expanded bit. -/
theorem queryFuel_correct {g : Nat} (nodes : Fin g → SNode g) (hwf : WellFormed nodes) :
    ∀ (f : Nat) (i : Fin g), i.val < f → ∀ (pos : Nat), pos < (nodes i).len →
      ∃ (bit : Bool) (visits : Nat),
        queryFuel nodes f i pos = some (bit, visits) ∧
        (expandFuel nodes f i)[pos]? = some bit := by
  intro f
  induction f with
  | zero =>
      intro i hi
      omega
  | succ f ih =>
      intro i hi pos hpos
      cases hkind : (nodes i).kind with
      | atom b =>
          have hlen : (nodes i).len = 1 := hwf.1 i b hkind
          have hpos0 : pos = 0 := by omega
          subst hpos0
          refine ⟨b, 1, ?_, ?_⟩
          · simp [queryFuel, hkind]
          · rw [expandFuel_atom nodes f i b hkind]
            simp
      | cat l r =>
          have hcat := hwf.2 i l r hkind
          have hli : l.val < i.val := Fin.lt_def.mp hcat.1
          have hri : r.val < i.val := Fin.lt_def.mp hcat.2.1
          have hl_f : l.val < f := by omega
          have hr_f : r.val < f := by omega
          have hl_len : (nodes l).len = (expandFuel nodes f l).length :=
            (expandFuel_length_eq_len nodes hwf f l hl_f).symm
          by_cases hleft : pos < (nodes l).len
          · rcases ih l hl_f pos hleft with ⟨bit, visits, hq, hbit⟩
            refine ⟨bit, visits + 1, ?_, ?_⟩
            · simp [queryFuel, hkind, hleft, hq]
            · rw [expandFuel_cat nodes f i l r hkind]
              rw [List.getElem?_append_left (hl_len ▸ hleft)]
              exact hbit
          · have hge : (nodes l).len ≤ pos := Nat.le_of_not_lt hleft
            have hpos' : pos - (nodes l).len < (nodes r).len := by omega
            rcases ih r hr_f (pos - (nodes l).len) hpos' with ⟨bit, visits, hq, hbit⟩
            refine ⟨bit, visits + 1, ?_, ?_⟩
            · simp [queryFuel, hkind, hleft, hpos', hq]
            · rw [expandFuel_cat nodes f i l r hkind]
              rw [List.getElem?_append_right (hl_len ▸ hge)]
              rw [← hl_len]
              exact hbit

/-- **Query bound and correctness.**  Every valid point query of an `g`-node
SLP returns the actual expanded bit and inspects at most `g` node records. -/
theorem SLP.query_result (S : SLP) (pos : Nat) (hpos : pos < S.expand.length) :
    ∃ (visits : Nat),
      S.query pos = some (S.expand[pos], visits) ∧ visits ≤ S.g := by
  have hroot_lt : S.root.val < S.g := by
    change S.g - 1 < S.g
    exact S.root_val
  have hlen_root : (S.nodes S.root).len = S.expand.length :=
    (expandFuel_length_eq_len S.nodes S.wf S.g S.root hroot_lt).symm
  have hpos_nodes : pos < (S.nodes S.root).len := by
    rw [hlen_root]
    exact hpos
  rcases queryFuel_correct S.nodes S.wf S.g S.root hroot_lt pos hpos_nodes with
    ⟨bit, visits, hq, hbit⟩
  have hget : S.expand[pos]? = some (S.expand[pos]) := List.getElem?_eq_getElem hpos
  have hbit' : S.expand[pos]? = some bit := by simpa [SLP.expand] using hbit
  rw [hget] at hbit'
  have hbit_eq : bit = S.expand[pos] := (Option.some.inj hbit').symm
  subst hbit_eq
  refine ⟨visits, ?_, ?_⟩
  · simpa [SLP.query] using hq
  · exact queryFuel_visits_le S.nodes S.g S.root pos (S.expand[pos]) visits
      (by simpa [SLP.query] using hq)

/-- Bundled Round-7B SLP expansion/query bound. -/
theorem slp_expansion_query_bound (S : SLP) :
    S.expand.length ≤ 2 ^ (S.g - 1) ∧
    (∀ (pos : Nat) (hpos : pos < S.expand.length),
      ∃ (visits : Nat),
        S.query pos = some (S.expand[pos], visits) ∧ visits ≤ S.g) :=
  ⟨S.expand_length_le, fun pos hpos => S.query_result pos hpos⟩

/-! ## Tightness: the self-concatenation chain -/

/-- The predecessor node index used by the doubling chain.  It is meaningful
for positive indices; at index `0` it is unused by the chain construction. -/
def chainPrev {g : Nat} (i : Fin g) : Fin g :=
  ⟨i.val - 1, by have := i.isLt; omega⟩

theorem chainPrev_val {g : Nat} (i : Fin g) :
    (chainPrev i).val = i.val - 1 := rfl

theorem chainPrev_lt {g : Nat} (i : Fin g) (h : i.val ≠ 0) :
    chainPrev i < i := by
  have hi_pos : 0 < i.val := Nat.pos_of_ne_zero h
  change (chainPrev i).val < i.val
  rw [chainPrev_val]
  omega

/-- Node map for the self-concatenation chain: node 0 is the terminal `b`,
and node `i` for `i > 0` concatenates node `i - 1` with itself. -/
def chainNodes (b : Bool) (g : Nat) : Fin g → SNode g := fun i =>
  if i.val = 0 then
    { len := 2 ^ i.val, kind := SNodeKind.atom b }
  else
    { len := 2 ^ i.val, kind := SNodeKind.cat (chainPrev i) (chainPrev i) }

theorem chainNodes_len (b : Bool) (g : Nat) (i : Fin g) :
    (chainNodes b g i).len = 2 ^ i.val := by
  unfold chainNodes
  split <;> rfl

theorem chain_wellFormed (b : Bool) (g : Nat) : WellFormed (chainNodes b g) := by
  constructor
  · intro i b' h
    by_cases h0 : i.val = 0
    · simp [chainNodes, h0]
    · simp [chainNodes, h0] at h
  · intro i l r h
    by_cases h0 : i.val = 0
    · simp [chainNodes, h0] at h
    · have hi_pos : 0 < i.val := Nat.pos_of_ne_zero h0
      have hkind' : SNodeKind.cat (chainPrev i) (chainPrev i) = SNodeKind.cat l r := by
        simpa [chainNodes, h0] using h
      injection hkind' with hl hr
      subst hl
      subst hr
      have hprev_lt : chainPrev i < i := chainPrev_lt i h0
      refine ⟨hprev_lt, hprev_lt, ?_⟩
      simp only [chainNodes_len, chainPrev_val]
      exact two_pow_eq_add_prev hi_pos

/-- The `g`-node self-concatenation chain SLP. -/
def chainSLP (b : Bool) (g : Nat) (hg : 0 < g) : SLP where
  g := g
  pos := hg
  nodes := chainNodes b g
  wf := chain_wellFormed b g

theorem chainSLP_root_lt (b : Bool) (g : Nat) (hg : 0 < g) :
    (chainSLP b g hg).root.val < g := by
  change g - 1 < g
  have := hg
  omega

theorem expandFuel_chainNodes (b : Bool) (g : Nat) :
    ∀ (f : Nat) (i : Fin g), i.val < f →
      expandFuel (chainNodes b g) f i = List.replicate (2 ^ i.val) b := by
  intro f
  induction f with
  | zero =>
      intro i hi
      omega
  | succ f ih =>
      intro i hi
      by_cases h0 : i.val = 0
      · have hkind : (chainNodes b g i).kind = SNodeKind.atom b := by
          simp [chainNodes, h0]
        rw [expandFuel_atom (chainNodes b g) f i b hkind]
        simp [h0]
      · have hkind : (chainNodes b g i).kind =
            SNodeKind.cat (chainPrev i) (chainPrev i) := by
          simp [chainNodes, h0]
        rw [expandFuel_cat (chainNodes b g) f i _ _ hkind]
        have hprev_lt_i := chainPrev_lt i h0
        have hprev_lt_f : (chainPrev i).val < f := by
          have := Fin.lt_def.mp hprev_lt_i
          omega
        rw [ih (chainPrev i) hprev_lt_f]
        have hi_pos : 0 < i.val := Nat.pos_of_ne_zero h0
        have hsum : 2 ^ (chainPrev i).val + 2 ^ (chainPrev i).val = 2 ^ i.val := by
          rw [chainPrev_val]
          exact (two_pow_eq_add_prev hi_pos).symm
        rw [List.replicate_append_replicate, hsum]

theorem chainSLP_expand_replicate (b : Bool) (g : Nat) (hg : 0 < g) :
    (chainSLP b g hg).expand = List.replicate (2 ^ (g - 1)) b := by
  change expandFuel (chainNodes b g) g (chainSLP b g hg).root
    = List.replicate (2 ^ (g - 1)) b
  have hroot_lt := chainSLP_root_lt b g hg
  have hroot_eq : (chainSLP b g hg).root.val = g - 1 := rfl
  rw [expandFuel_chainNodes b g g (chainSLP b g hg).root hroot_lt, hroot_eq]

theorem chainSLP_expand_length (b : Bool) (g : Nat) (hg : 0 < g) :
    (chainSLP b g hg).expand.length = 2 ^ (g - 1) := by
  rw [chainSLP_expand_replicate]
  simp

/-- Every query on a doubling-chain node `i` returns `b` and inspects exactly
`i.val + 1` node records. -/
theorem queryFuel_chainNodes_exact (b : Bool) (g : Nat) :
    ∀ (f : Nat) (i : Fin g), i.val < f → ∀ (pos : Nat), pos < (chainNodes b g i).len →
      ∃ (visits : Nat),
        queryFuel (chainNodes b g) f i pos = some (b, visits) ∧
        visits = i.val + 1 := by
  intro f
  induction f with
  | zero =>
      intro i hi
      omega
  | succ f ih =>
      intro i hi pos hpos
      by_cases h0 : i.val = 0
      · have hkind : (chainNodes b g i).kind = SNodeKind.atom b := by
          simp [chainNodes, h0]
        have hlen : (chainNodes b g i).len = 1 := by
          simp [chainNodes, h0]
        have hpos0 : pos = 0 := by omega
        subst hpos0
        refine ⟨1, ?_, ?_⟩
        · simp [queryFuel, hkind]
        · omega
      · have hkind : (chainNodes b g i).kind =
            SNodeKind.cat (chainPrev i) (chainPrev i) := by
          simp [chainNodes, h0]
        have hprev_lt_i : chainPrev i < i := chainPrev_lt i h0
        have hprev_lt_f : (chainPrev i).val < f := by
          have := Fin.lt_def.mp hprev_lt_i
          omega
        have hi_pos : 0 < i.val := Nat.pos_of_ne_zero h0
        have hlen_eq : (chainNodes b g i).len =
            (chainNodes b g (chainPrev i)).len +
            (chainNodes b g (chainPrev i)).len := by
          simp only [chainNodes_len, chainPrev_val]
          exact two_pow_eq_add_prev hi_pos
        by_cases hleft : pos < (chainNodes b g (chainPrev i)).len
        · rcases ih (chainPrev i) hprev_lt_f pos hleft with ⟨visits, hq, hvis⟩
          refine ⟨visits + 1, ?_, ?_⟩
          · simp [queryFuel, hkind, hleft, hq]
          · rw [hvis, chainPrev_val]
            omega
        · have hge : (chainNodes b g (chainPrev i)).len ≤ pos :=
            Nat.le_of_not_lt hleft
          have hpos' : pos - (chainNodes b g (chainPrev i)).len
              < (chainNodes b g (chainPrev i)).len := by
            omega
          rcases ih (chainPrev i) hprev_lt_f
            (pos - (chainNodes b g (chainPrev i)).len) hpos' with
            ⟨visits, hq, hvis⟩
          refine ⟨visits + 1, ?_, ?_⟩
          · simp [queryFuel, hkind, hleft, hpos', hq]
          · rw [hvis, chainPrev_val]
            omega

/-- A valid query on the `g`-node doubling chain returns the actual expanded
bit with exactly `g` node inspections. -/
theorem chainSLP_query_exact (b : Bool) (g : Nat) (hg : 0 < g)
    (pos : Nat) (hpos : pos < (chainSLP b g hg).expand.length) :
    ∃ (visits : Nat),
      (chainSLP b g hg).query pos = some ((chainSLP b g hg).expand[pos], visits) ∧
      visits = g := by
  have hroot_lt := chainSLP_root_lt b g hg
  have hroot_eq : (chainSLP b g hg).root.val = g - 1 := rfl
  have hlen_root : (chainNodes b g (chainSLP b g hg).root).len =
      (chainSLP b g hg).expand.length := by
    change (chainNodes b g (chainSLP b g hg).root).len =
      (expandFuel (chainNodes b g) g (chainSLP b g hg).root).length
    simp only [expandFuel_length_eq_len (chainNodes b g) (chain_wellFormed b g)
      g (chainSLP b g hg).root hroot_lt]
  have hpos_nodes : pos < (chainNodes b g (chainSLP b g hg).root).len := by
    rw [hlen_root]
    exact hpos
  rcases queryFuel_chainNodes_exact b g g (chainSLP b g hg).root hroot_lt
    pos hpos_nodes with ⟨visits, hq, hvis⟩
  have hqchain : (chainSLP b g hg).query pos = some (b, g) := by
    have hvis' : visits = g := by
      rw [hvis, hroot_eq]
      omega
    change queryFuel (chainNodes b g) g (chainSLP b g hg).root pos = some (b, g)
    rw [hq, hvis']
  rcases SLP.query_result (chainSLP b g hg) pos hpos with ⟨v, hqr, _⟩
  have hqr' := hqr
  rw [hqchain] at hqr'
  have hp := Option.some.inj hqr'
  have hb : b = (chainSLP b g hg).expand[pos] := by
    simpa using congrArg Prod.fst hp
  refine ⟨g, ?_, rfl⟩
  rw [hqchain]
  exact congrArg (fun x => some (x, g)) hb

/-- **Tightness.**  The `g`-node doubling chain expands to `2^(g-1)` copies
of the terminal bit, and every valid point query inspects exactly `g` nodes. -/
theorem chainSLP_expansion_query_tight (b : Bool) (g : Nat) (hg : 0 < g) :
    (chainSLP b g hg).expand.length = 2 ^ (g - 1) ∧
    (∀ (pos : Nat) (hpos : pos < (chainSLP b g hg).expand.length),
      ∃ (visits : Nat),
        (chainSLP b g hg).query pos =
          some ((chainSLP b g hg).expand[pos], visits) ∧
        visits = g) :=
  ⟨chainSLP_expand_length b g hg, fun pos hpos =>
    chainSLP_query_exact b g hg pos hpos⟩

/-- Concrete `g = 9` instance: 9 nodes expand to 256 cells and every valid
query inspects 9 nodes; corresponds to the `g = 9, N = 256` Round-6 row. -/
theorem chainSLP_example_g9 :
    (chainSLP false 9 (by decide)).expand.length = 256 ∧
    (∀ (pos : Nat) (hpos : pos < (chainSLP false 9 (by decide)).expand.length),
      ∃ (visits : Nat),
        (chainSLP false 9 (by decide)).query pos =
          some ((chainSLP false 9 (by decide)).expand[pos], visits) ∧
        visits = 9) := by
  have h := chainSLP_expansion_query_tight false 9 (by decide)
  refine ⟨?_, h.2⟩
  simpa using h.1

end Round7B
end ContextualProofs
