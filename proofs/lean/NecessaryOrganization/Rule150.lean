import NecessaryOrganization.Partition

/-!
# NecessaryOrganization.Rule150

Concrete GF(2) cyclic masks for Rule 150: ring multiplication and powers,
the residue-support inverse candidate `Q_n`, layout radius/span definitions,
and genuine finite inverse checks for `n = 5` and `n = 7`.  General all-`n`
unit-admissibility, the direct-product intersection statement, and the
word-metric/endpoint theorem over the actual ring are recorded as explicit
open propositions/status markers rather than proved from an abstract
normal-form assumption.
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

/-- Convolution multiplication in `GF(2)[S]/(S^n + 1)`. -/
def ringMul {n : Nat} [NeZero n] (a b : R n) : R n :=
  fun i => (List.finRange n).foldl
    (fun acc j =>
      xorB acc (if a j then
        b ⟨(i.val + n - j.val) % n, Nat.mod_lt _ (Nat.pos_of_neZero n)⟩
      else false))
    false

/-- Powers in the cyclic ring, with `a^0 = 1`. -/
def ringPow {n : Nat} [NeZero n] (a : R n) : Nat → R n
  | 0 => unitMask n
  | k + 1 => ringMul (ringPow a k) a

/-- Boolean equality of two masks over all cells. -/
def maskEqual {n : Nat} (a b : R n) : Bool :=
  List.all (List.finRange n) (fun i => decide (a i = b i))

theorem maskEqual_sound {n : Nat} {a b : R n} (h : maskEqual a b = true) :
    a = b := by
  funext i
  have hi := List.all_eq_true.mp h i (List.mem_finRange i)
  simpa using hi

/-- Closed-form inverse-support candidate
`Q_n = sum_{i=-floor((n-1)/3)}^{floor((n-1)/3)} a^{3i}` as a mask,
evaluated by a finite range fold. -/
def closedFormQ (n : Nat) : R n := fun e =>
  decide (e.val = 0) ||
    (List.range (((n - 1) / 3) + 1)).foldl
      (fun acc i =>
        if i = 0 then acc
        else acc ||
          (decide (e.val = (3 * i) % n) ||
            decide (e.val = n - (3 * i) % n)))
      false

/-- A mask is a unit in the cyclic ring if it has a multiplicative inverse. -/
def IsUnitMask {n : Nat} [NeZero n] (p : R n) : Prop :=
  ∃ q : R n, ringMul p q = unitMask n

/-- Genuine finite inverse checks over the actual ring definitions. -/
theorem p5_closedFormQ_mul :
    ringMul (P 5) (closedFormQ 5) = unitMask 5 :=
  maskEqual_sound (by decide)

theorem p7_closedFormQ_mul :
    ringMul (P 7) (closedFormQ 7) = unitMask 7 :=
  maskEqual_sound (by decide)

theorem p5_isUnit : IsUnitMask (P 5) :=
  ⟨closedFormQ 5, p5_closedFormQ_mul⟩

theorem p7_isUnit : IsUnitMask (P 7) :=
  ⟨closedFormQ 7, p7_closedFormQ_mul⟩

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

/-- Monomial layout radius core: identity has radius `0`; a nonzero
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

/-! ## Explicit open all-`n` statements over the actual ring -/

/-- Actual all-`n` unit criterion for Rule 150:
`P_n` is a unit in `GF(2)[S]/(S^n+1)` iff `3` does not divide `n`. -/
def UnitCriterionStatement : Prop :=
  ∀ (n : Nat) [NeZero n], IsUnitMask (P n) ↔ ¬ (3 ∣ n)

/-- Powers of the shift generator `S` and of `P_n` in the actual ring. -/
def ShiftPower (n : Nat) [NeZero n] (s : Nat) : R n :=
  ringPow (shiftRight (unitMask n)) s

def PPower (n : Nat) [NeZero n] (j : Nat) : R n :=
  ringPow (P n) j

/-- Actual direct-product intersection statement `<S> ∩ <P_n> = {1}` for
`3 ∤ n`, stated over ring powers. -/
def TrivialIntersectionStatement : Prop :=
  ∀ (n : Nat) [NeZero n], ¬ (3 ∣ n) → ∀ p : R n,
    (∃ s : Nat, p = ShiftPower n s) →
    (∃ j : Nat, p = PPower n j) →
    p = unitMask n

inductive TheoremStatus where
  | proved
  | open
  deriving DecidableEq

def unitCriterionStatus : TheoremStatus := .open
theorem unitCriterionStatus_eq : unitCriterionStatus = .open := rfl

def trivialIntersectionStatus : TheoremStatus := .open
theorem trivialIntersectionStatus_eq : trivialIntersectionStatus = .open := rfl

def compDefectFormulaStatus : TheoremStatus := .open
theorem compDefectFormulaStatus_eq : compDefectFormulaStatus = .open := rfl

end Rule150
end NecessaryOrganization
