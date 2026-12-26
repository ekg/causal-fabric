import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Round-32 certified counterexample to minimal-profile factorization.

Concrete availability specification and network supplied by the external
reviewer, checked from operational transition/output/mask/refinement
definitions by finite kernel reduction (`decide`).
-/

namespace NecessaryOrganizationMathlib
namespace Round32
namespace Counterexample

def masks : List Nat := [126, 62, 62, 94, 94, 30, 31]
def out0 : List Nat := [1, 0, 0, 1, 1, 0, 0]
def out1 : List Nat := [1, 1, 1, 0, 0, 0, 0]
def stepTable : List (List Nat) :=
  [[0,1,2,3,4,0,0],
   [1,1,1,5,6,0,1],
   [2,2,2,5,5,2,2],
   [3,5,5,3,3,3,3],
   [4,6,5,4,4,4,0],
   [5,5,5,5,5,5,5],
   [6,6,6,6,6,6,6]]
def localOut0Net : List Nat := [1,0,0]
def localOut1Net : List Nat := [1,0,0]
def table0 : List (List Nat) :=
  [[9,9,2],[2,1,2],[1,1,2],[0,1,2],[0,1,2],[0,1,0],[0,9,9]]
def table1 : List (List Nat) :=
  [[9,9,2],[0,1,2],[0,1,2],[1,1,2],[2,1,2],[0,9,9],[0,1,0]]
def rhoTable : List (List Nat) := [[0,3,4],[2,5,5],[1,5,6]]

def nats : Nat → List Nat
  | 0 => []
  | n + 1 => nats n ++ [n]

def nth {α : Type} (d : α) : List α → Nat → α
  | [], _ => d
  | x :: _, 0 => x
  | _ :: xs, n + 1 => nth d xs n

def getN (xs : List Nat) (i : Nat) : Nat := nth 0 xs i
def getL (xs : List (List Nat)) (i : Nat) : List Nat := nth [] xs i
def bitAt (X q : Nat) : Bool := (X / 2 ^ q) % 2 == 1
def enabledSpec (q a : Nat) : Bool := bitAt (getN masks q) a
def stepSpec (q a : Nat) : Nat := getN (getL stepTable q) a
def outComp (c q : Nat) : Nat := if c = 0 then getN out0 q else getN out1 q

def subset (X Y : Nat) : Bool :=
  (nats 7).all (fun q => !bitAt X q || bitAt Y q)

def outputConstant (c X : Nat) : Bool :=
  match (nats 7).filter (fun q => bitAt X q) with
  | [] => false
  | q :: qs => qs.all (fun r => outComp c q == outComp c r)

def powersOfTwo (xs : List Nat) : Nat :=
  xs.eraseDups.foldl (fun acc q => acc + 2 ^ q) 0

def stepImage (X a : Nat) : Nat :=
  powersOfTwo (((nats 7).filter (fun q => bitAt X q && enabledSpec q a)
    |>.map (fun q => stepSpec q a)))

def candidate (c X : Nat) : Bool :=
  X > 0 && X < 128 && outputConstant c X

def allCands (c : Nat) : List Nat :=
  (nats 128).filter (fun X => candidate c X)

def validFamily (c : Nat) (F : List Nat) : Bool :=
  let distinct := F.eraseDups.length == F.length
  let cands := F.all (candidate c)
  let cover := powersOfTwo (F.flatMap (fun X =>
    (nats 7).filter (fun q => bitAt X q))) == 127
  let initOK := match F with | [] => false | X :: _ => bitAt X 0
  let transOK := F.all (fun X => (nats 7).all (fun a =>
    let Y := stepImage X a
    Y == 0 || F.any (fun Z => subset Y Z)))
  distinct && cands && cover && initOK && transOK

def combinations {α : Type} : Nat → List α → List (List α)
  | 0, _ => [[]]
  | _ + 1, [] => []
  | n + 1, x :: xs => (combinations n xs).map (fun t => x :: t) ++ combinations (n + 1) xs

def optionsOfSize (c n : Nat) : List (List Nat) :=
  let C := allCands c
  let idxs := nats C.length
  idxs.flatMap (fun ci =>
    if bitAt (getN C ci) 0 then
      let restIdx := idxs.filter (fun j => j != ci)
      let built := (combinations (n - 1) restIdx).map (fun js =>
        getN C ci :: js.map (fun j => getN C j))
      built.filter (validFamily c)
    else [])

def expectedOpts0 : List (List Nat) := [[25,36,98],[25,98,100]]
def expectedOpts1 : List (List Nat) := [[7,40,112],[7,104,112]]

theorem no_small_comp0 :
    (optionsOfSize 0 1).isEmpty = true ∧ (optionsOfSize 0 2).isEmpty = true := by
  decide

theorem no_small_comp1 :
    (optionsOfSize 1 1).isEmpty = true ∧ (optionsOfSize 1 2).isEmpty = true := by
  decide

theorem marginal_options_exact :
    optionsOfSize 0 3 = expectedOpts0 ∧ optionsOfSize 1 3 = expectedOpts1 := by
  decide

def gcPair (F0 F1 : List Nat) : Bool :=
  (nats 7).all (fun a =>
    F0.all (fun X => F1.all (fun Y =>
      let inter := powersOfTwo ((nats 7).filter (fun q => bitAt X q && bitAt Y q))
      if inter == 0 then true else
        let readyX : Bool := (nats 7).any (fun q => bitAt X q && enabledSpec q a)
        let readyY : Bool := (nats 7).any (fun q => bitAt Y q && enabledSpec q a)
        (nats 7).all (fun q =>
          !bitAt inter q || (enabledSpec q a == (readyX && readyY))))))

theorem no_gc_at_marginal_minima :
    (expectedOpts0.flatMap (fun F0 => expectedOpts1.map (fun F1 => gcPair F0 F1))).all (fun b => b = false) = true := by
  decide

def netEnabled (i j a : Nat) : Bool :=
  (getN (getL table0 a) i != 9) && (getN (getL table1 a) j != 9)
def netStep (i j a : Nat) : Nat × Nat :=
  if netEnabled i j a then
    (getN (getL table0 a) i, getN (getL table1 a) j)
  else (i, j)
def rho (i j : Nat) : Nat := getN (getL rhoTable i) j

def netCorrect : Bool :=
  (nats 3).all (fun i => (nats 3).all (fun j =>
    let r := rho i j
    (getN localOut0Net i == getN out0 r) &&
    (getN localOut1Net j == getN out1 r) &&
    (nats 7).all (fun a =>
      (netEnabled i j a == enabledSpec r a) &&
      (let p := netStep i j a
       rho p.1 p.2 == stepSpec r a))))

theorem network_realizes_spec : netCorrect = true := by decide

def reachIter : Nat → List (Nat × Nat) → List (Nat × Nat)
  | 0, S => S
  | n + 1, S =>
      let next := ((S.flatMap (fun p => (nats 7).map (fun a => netStep p.1 p.2 a))).filter (fun p => !S.contains p)).eraseDups
      reachIter n (S ++ next)
def reachablePairs : List (Nat × Nat) := reachIter 9 [(0,0)]

theorem all_nine_reachable :
    reachablePairs.length = 9 ∧
      (nats 3).all (fun i => (nats 3).all (fun j => reachablePairs.contains (i,j))) = true := by
  decide

theorem complete_separation :
    (optionsOfSize 0 1).isEmpty = true ∧ (optionsOfSize 0 2).isEmpty = true ∧
    (optionsOfSize 1 1).isEmpty = true ∧ (optionsOfSize 1 2).isEmpty = true ∧
    optionsOfSize 0 3 = expectedOpts0 ∧ optionsOfSize 1 3 = expectedOpts1 ∧
    (expectedOpts0.flatMap (fun F0 => expectedOpts1.map (fun F1 => gcPair F0 F1))).all (fun b => b = false) = true ∧
    netCorrect = true ∧ reachablePairs.length = 9 := by
  decide

end Counterexample
end Round32
end NecessaryOrganizationMathlib

#print axioms NecessaryOrganizationMathlib.Round32.Counterexample.complete_separation
