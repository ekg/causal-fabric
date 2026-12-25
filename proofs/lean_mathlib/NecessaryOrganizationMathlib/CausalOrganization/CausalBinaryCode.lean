import Mathlib

/-!
# Explicit binary SJ11 13/5 assignment: disjointness check

The assignment has 11 messages, 5 bits per message and 13 broadcast positions.
Each receiver's desired positions must be disjoint from every interference
message's positions; this finite condition is checked by kernel reduction.
The algebraic rate 13/5 combines with `Round23Linear.linear_separation_lower`.
-/

namespace NecessaryOrganizationMathlib
namespace CausalBinaryCode

/-- 1-based broadcast positions for messages 1..11. -/
def pos : Nat → List Nat
  | 1 => [3,5,9,10,13]
  | 2 => [1,3,6,9,10]
  | 3 => [1,2,3,4,5]
  | 4 => [1,2,6,7,8]
  | 5 => [2,4,7,11,12]
  | 6 => [7,8,11,12,13]
  | 7 => [6,7,8,11,12]
  | 8 => [4,5,11,12,13]
  | 9 => [9,10,11,12,13]
  | 10 => [6,8,9,10,13]
  | 11 => [3,4,5,9,10]
  | _ => []

/-- 1-based interference sets for SJ11. -/
def intf : Nat → List Nat
  | 1 => [4,5]
  | 2 => [5]
  | 3 => []
  | 4 => []
  | 5 => [2]
  | 6 => [2,3]
  | 7 => [1,3]
  | 8 => [2,4]
  | 9 => [3,4]
  | 10 => [3,5]
  | 11 => [4,6]
  | _ => []

def disjoint (p q : List Nat) : Bool := p.all (fun x => !q.contains x)

def receiverOK (i : Nat) : Bool :=
  (intf i).all (fun j => disjoint (pos i) (pos j))

theorem binary_assignment_disjoint :
    (List.range 11).all (fun k => receiverOK (k + 1)) = true := by
  decide

theorem positions_lengths :
    (List.range 11).all (fun k => (pos (k + 1)).length == 5) = true := by
  decide

namespace DecoderIdentityCheck

def nthNat : List Nat → Nat → Nat
  | [], _ => 0
  | x :: _, 0 => x
  | _ :: xs, n + 1 => nthNat xs n

def entriesEqual (i j b c : Nat) : Bool :=
  nthNat (pos (i + 1)) b == nthNat (pos (j + 1)) c

def identityOK (k : Nat) : Bool :=
  (List.range 5).all (fun b =>
    (List.range 5).all (fun c => entriesEqual k k b c == (b == c)))

def killOK (k : Nat) : Bool :=
  (intf (k + 1)).all (fun j =>
    (List.range 5).all (fun b =>
      (List.range 5).all (fun c => !entriesEqual k (j - 1) b c)))

theorem binary_decoder_identities :
    (List.range 11).all (fun k => identityOK k && killOK k) = true := by
  decide

end DecoderIdentityCheck
end CausalBinaryCode
end NecessaryOrganizationMathlib
