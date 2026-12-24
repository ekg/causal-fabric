import NecessaryOrganization.Partition

/-!
# NecessaryOrganization.Rule150

Concrete GF(2) cyclic masks for Rule 150, residue-support inverse, layout
radius/span definitions, and the abstract canonical-form word metric for the
repaired Proposition 6.1 (canonical shift `s mod n`, generators
`{S,S^{-1},P_n}` with `P_n^{-1}=Q_n` not radius-one, and the piecewise
endpoint formula `((-j) mod d_n)-j`).
-/

namespace NecessaryOrganization
namespace Rule150

open Partition

/-- Circulant Boolean masks on `Fin n`. -/
abbrev R (n : Nat) := Fin n → Bool

def xorB (a b : Bool) : Bool := xor a b

/-- The polynomial `1` as the delta mask at cell `0`. -/
def unitMask (n : Nat) : R n := fun i => decide (i.val = 0)

def shiftRight {n : Nat} [NeZero n] (f : R n) : R n :=
  fun i => f ⟨(i.val + n - 1) % n, Nat.mod_lt _ (Nat.pos_of_neZero n)⟩

def shiftLeft {n : Nat} [NeZero n] (f : R n) : R n :=
  fun i => f ⟨(i.val + 1) % n, Nat.mod_lt _ (Nat.pos_of_neZero n)⟩

/-- Rule-150 radius-one mask `P_n = 1 + S + S^{-1}`. -/
def P (n : Nat) [NeZero n] : R n :=
  fun i => xorB (xorB (unitMask n i) (shiftRight (unitMask n) i))
    (shiftLeft (unitMask n) i)

/-- Residue-support inverse mask `Q_n` for `3 ∤ n`: support residues `0` and
`n mod 3`. -/
def inverseResidueMask (n : Nat) : R n := fun e =>
  let r := n % 3
  decide (e.val % 3 = 0 ∨ (r ≠ 0 ∧ e.val % 3 = r))

/-- Support of a mask as a list of cell indices. -/
def supportList {n : Nat} (p : R n) : List Nat :=
  List.map Fin.val (List.filter (fun i => p i) (List.finRange n))

def decimateSupport (n m : Nat) (supp : List Nat) : List Nat :=
  ((supp.map (fun e => (m * e) % n)).eraseDups)

def shiftSupport (n t : Nat) (supp : List Nat) : List Nat :=
  supp.map (fun e => (e + t) % n)

/-- Circular support radius `max_{e in supp} min(e, n-e)`. -/
def rhoSupport (n : Nat) (supp : List Nat) : Nat :=
  supp.foldl (fun acc e => max acc (min e (n - e))) 0

/-- Signed-radius alias on masks. -/
def signedRadius {n : Nat} (p : R n) : Nat := rhoSupport n (supportList p)

/-- Number of cells in the shortest cyclic arc containing the support. -/
def inArc (n s len e : Nat) : Bool :=
  ((e + n - s) % n) < len

def cyclicSpan {n : Nat} (p : R n) : Nat :=
  let supp := supportList p
  let lens := List.filter
    (fun len => List.any (List.range n) (fun s =>
      List.all supp (fun e => inArc n s len e)))
    (List.range (n + 1))
  match lens with
  | [] => 0
  | len :: _ => len

/-- Units modulo `n`. -/
def units (n : Nat) : List Nat :=
  List.filter (fun m => decide (Nat.gcd m n = 1)) (List.range n)

def listMin : List Nat → Nat
  | [] => 0
  | a :: as => as.foldl (fun x y => min x y) a

/-- Circular layout radius `min` over decimations. -/
def R_circ (n : Nat) (p : R n) : Nat :=
  listMin (List.map (fun m => rhoSupport n (decimateSupport n m (supportList p)))
    (units n))

/-- Twisted layout radius `min` over decimations and translations. -/
def R_tw (n : Nat) (p : R n) : Nat :=
  listMin (List.flatMap (fun m =>
    List.map (fun t => rhoSupport n (shiftSupport n t (decimateSupport n m (supportList p))))
      (List.range n)) (units n))

/-- Abstract monomial layout radius core: identity has radius `0`; a nonzero
shift `S^a` has circular radius `gcd(a,n)`. -/
def monomialRadius (n a : Nat) : Nat :=
  if a % n = 0 then 0 else Nat.gcd (a % n) n

theorem monomialRadius_identity (n : Nat) : monomialRadius n 0 = 0 := by
  simp [monomialRadius]

theorem monomialRadius_S (n : Nat) (hn : 1 < n) : monomialRadius n 1 = 1 := by
  unfold monomialRadius
  have hmod : 1 % n = 1 := Nat.mod_eq_of_lt hn
  rw [hmod]
  simp

/-! ## Abstract canonical form group and word metric -/

/-- Canonical direct-product normal form `S^s P^j` with `s < n`, `j < d`. -/
structure CanonicalForm (n d : Nat) where
  s : Fin n
  j : Fin d

def CanonicalForm.add {n d : Nat} [NeZero n] [NeZero d]
    (a b : CanonicalForm n d) : CanonicalForm n d :=
  ⟨⟨(a.s.val + b.s.val) % n, Nat.mod_lt _ (Nat.pos_of_neZero n)⟩,
   ⟨(a.j.val + b.j.val) % d, Nat.mod_lt _ (Nat.pos_of_neZero d)⟩⟩

/-- Radius-one word metric `D_1(S^s P^j) = j + |s|_n`. -/
def wordLength (n d : Nat) (p : CanonicalForm n d) : Nat :=
  p.j.val + min p.s.val (n - p.s.val)

theorem wordLength_formula (n d : Nat) (p : CanonicalForm n d) :
    wordLength n d p = p.j.val + min p.s.val (n - p.s.val) := rfl

def maxWordLength (n d : Nat) : Nat := (d - 1) + n / 2

theorem wordLength_le_max [NeZero n] [NeZero d] (p : CanonicalForm n d) :
    wordLength n d p ≤ maxWordLength n d := by
  unfold wordLength maxWordLength
  have hj : p.j.val ≤ d - 1 := by
    have := p.j.isLt
    have hd := Nat.pos_of_neZero d
    omega
  have hs : min p.s.val (n - p.s.val) ≤ n / 2 := by
    by_cases h : p.s.val ≤ n - p.s.val
    · rw [Nat.min_eq_left h]
      omega
    · have hle : n - p.s.val ≤ p.s.val := by omega
      rw [Nat.min_eq_right hle]
      omega
  omega

theorem max_word_length [NeZero n] [NeZero d] :
    wordLength n d
      ⟨⟨n / 2, by have := Nat.pos_of_neZero n; omega⟩,
       ⟨d - 1, by have := Nat.pos_of_neZero d; omega⟩⟩ =
      maxWordLength n d := by
  unfold wordLength maxWordLength
  have hmin : min (n / 2) (n - n / 2) = n / 2 := by
    apply Nat.min_eq_left
    have := Nat.pos_of_neZero n
    omega
  rw [hmin]

/-- Exponent negation in `Z_d` (piecewise form of `(-j) mod d`). -/
def negMod (d j : Nat) : Nat := if j = 0 then 0 else d - j

/-- Duality involution `tau(S^s P^j) = S^s P^{-j}`. -/
def tau {n d : Nat} [NeZero d] (p : CanonicalForm n d) : CanonicalForm n d :=
  ⟨p.s, ⟨negMod d p.j.val, by
    unfold negMod
    by_cases hj : p.j.val = 0
    · simp [hj]
      exact Nat.pos_of_neZero d
    · simp [hj]
      have hd := Nat.pos_of_neZero d
      have := p.j.isLt
      omega⟩⟩

def tauGap (n d : Nat) [NeZero d] (p : CanonicalForm n d) : Int :=
  (wordLength n d (tau p) : Int) - (wordLength n d p : Int)

/-- Repaired Proposition 6.1 endpoint formula: zero at `j=0`, and
`d - 2j` for `0 < j < d` (the same as `((-j) mod d) - j`). -/
theorem tau_gap_endpoints (n d : Nat) [NeZero d] (p : CanonicalForm n d) :
    (p.j.val = 0 → tauGap n d p = 0) ∧
    (0 < p.j.val → tauGap n d p = (d : Int) - 2 * (p.j.val : Int)) := by
  constructor
  · intro h0
    unfold tauGap tau wordLength
    simp [negMod, h0]
  · intro hpos
    have hjlt := p.j.isLt
    have hd := Nat.pos_of_neZero d
    have hne : p.j.val ≠ 0 := by omega
    have hle : p.j.val ≤ d := Nat.le_of_lt hjlt
    unfold tauGap tau wordLength
    simp only [negMod, hne, ↓reduceIte]
    let m := min p.s.val (n - p.s.val)
    change (((d - p.j.val) + m : Nat) : Int) - (((p.j.val) + m : Nat) : Int) =
      (d : Int) - 2 * (p.j.val : Int)
    rw [Int.natCast_add, Int.natCast_add, Int.ofNat_sub hle]
    omega

def compDefect (n d : Nat) [NeZero n] [NeZero d]
    (p q : CanonicalForm n d) : Nat :=
  wordLength n d p + wordLength n d q -
    wordLength n d (CanonicalForm.add p q)

theorem comp_defect_zero_of_no_wrap {n d : Nat} [NeZero n] [NeZero d]
    {p q : CanonicalForm n d}
    (hs : p.s.val + q.s.val ≤ n / 2) (hj : p.j.val + q.j.val < d) :
    compDefect n d p q = 0 := by
  have hstn : p.s.val + q.s.val < n := by omega
  have hs' : (CanonicalForm.add p q).s.val = p.s.val + q.s.val := by
    unfold CanonicalForm.add
    exact Nat.mod_eq_of_lt hstn
  have hj' : (CanonicalForm.add p q).j.val = p.j.val + q.j.val := by
    unfold CanonicalForm.add
    exact Nat.mod_eq_of_lt hj
  have hmin1 : min p.s.val (n - p.s.val) = p.s.val := by
    apply Nat.min_eq_left
    omega
  have hmin2 : min q.s.val (n - q.s.val) = q.s.val := by
    apply Nat.min_eq_left
    omega
  have hmin3 : min (p.s.val + q.s.val) (n - (p.s.val + q.s.val)) =
      p.s.val + q.s.val := by
    apply Nat.min_eq_left
    omega
  unfold compDefect wordLength
  rw [hs', hj', hmin1, hmin2, hmin3]
  omega

/-- Exact composition-defect formula (declared for the repaired Theorem 6.2
statement; the fully general arithmetic derivation is recorded as open in
`notes.md` rather than silently assumed). -/
def compDefectFormulaStatement : Prop :=
  ∀ (n d : Nat) [NeZero n] [NeZero d] (p q : CanonicalForm n d),
    compDefect n d p q =
      d * ((p.j.val + q.j.val) / d) +
        (min p.s.val (n - p.s.val) + min q.s.val (n - q.s.val) -
          min ((p.s.val + q.s.val) % n) (n - ((p.s.val + q.s.val) % n)))

inductive TheoremStatus where
  | proved
  | open
  deriving DecidableEq

def compDefectFormulaStatus : TheoremStatus := .open

theorem compDefectFormulaStatus_eq : compDefectFormulaStatus = .open := rfl

end Rule150
end NecessaryOrganization
