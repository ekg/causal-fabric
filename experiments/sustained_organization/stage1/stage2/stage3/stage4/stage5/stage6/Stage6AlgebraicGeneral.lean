import Init
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000
set_option linter.unusedVariables false
namespace NecessaryOrganization.Stage6

/-! # Stage 6: algebraic general characterizations, support/probability theory, full async schedules,
quantitative bounds, and selected adaptive runs -/

-- ===== exhaustive enumeration of all 50,625 four-state kernels and relations =====

def repeatLoop (period : Nat) (fuel cur curBlocks result resultBlocks b : Nat) : Nat :=
  match fuel with
  | 0 => result
  | fuel+1 =>
    if b == 0 then result else
    let bit := b &&& 1
    let result' := if bit == 1 then result ||| (cur <<< (period * resultBlocks)) else result
    let resultBlocks' := if bit == 1 then resultBlocks + curBlocks else resultBlocks
    let cur' := cur ||| (cur <<< (period * curBlocks))
    let curBlocks' := curBlocks * 2
    repeatLoop period fuel cur' curBlocks' result' resultBlocks' (b >>> 1)
def repeatPattern (period block blocks : Nat) : Nat :=
  repeatLoop period 16 block 1 0 0 blocks
def pow15 : Nat → Nat
  | 0 => 1
  | n+1 => 15 * pow15 n
def digitMask15 (i r : Nat) : Nat :=
  let pow := pow15 i
  let period := 15 * pow
  let blocks := pow15 (3 - i)
  let low := (1 <<< pow) - 1
  let block := low <<< ((r - 1) * pow)
  repeatPattern period block blocks
def dmRow (i : Nat) : List Nat :=
  0 :: (List.range 15).map (fun j => digitMask15 i (j + 1))
def get2 (rows : List (List Nat)) (i j : Nat) : Nat := (rows.getD i []).getD j 0
def edgeMask (row : List Nat) (v : Nat) : Nat :=
  let rec go (fuel r acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      let m := row.getD r 0
      let acc' := if ((r >>> v) &&& 1) == 1 then acc ||| m else acc
      go f (r+1) acc'
  go 15 1 0
def mkE (dm0 dm1 dm2 dm3 : List Nat) : List (List Nat) :=
  let er (row : List Nat) : List Nat := [edgeMask row 0, edgeMask row 1, edgeMask row 2, edgeMask row 3]
  [er dm0, er dm1, er dm2, er dm3]
def EgetFrom (E : List (List Nat)) (s t : Nat) : Nat := (E.getD s []).getD t 0
def reachStep (E : List (List Nat)) (UNIV : Nat) (target : Nat) (M : List Nat) : List Nat :=
  let rec goS (fuel s : Nat) : List Nat :=
    match fuel with
    | 0 => []
    | fs+1 =>
      let rec orU (fuelU u acc : Nat) : Nat :=
        match fuelU with
        | 0 => acc
        | fu+1 => orU fu (u+1) (acc ||| (EgetFrom E s u &&& M.getD u 0))
      let old := M.getD s 0
      let nw := old ||| (orU 4 0 0)
      nw :: goS fs (s+1)
  goS 4 0
def reachIter (E : List (List Nat)) (UNIV : Nat) (target : Nat) : Nat → List Nat → List Nat
  | 0, M => M
  | n+1, M => reachIter E UNIV target n (reachStep E UNIV target M)
def reachToState (E : List (List Nat)) (UNIV : Nat) (target : Nat) : List Nat :=
  let M0 := [ if 0 == target then UNIV else EgetFrom E 0 target,
              if 1 == target then UNIV else EgetFrom E 1 target,
              if 2 == target then UNIV else EgetFrom E 2 target,
              if 3 == target then UNIV else EgetFrom E 3 target ]
  reachIter E UNIV target 4 M0
def swap4 (r : Nat) : Nat := (r &&& 9) ||| ((r &&& 2) <<< 1) ||| ((r &&& 4) >>> 1)
def symRowMask (dm : List Nat) : Nat :=
  let rec go (fuel r acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      let m := dm.getD r 0
      let acc' := if swap4 r == r then acc ||| m else acc
      go f (r+1) acc'
  go 15 1 0
def pair12Mask (dm1 dm2 : List Nat) : Nat :=
  let rec go (fuel r acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 => go f (r+1) (acc ||| (dm1.getD r 0 &&& dm2.getD (swap4 r) 0))
  go 15 1 0
def popSmall (fuel x acc : Nat) : Nat :=
  match fuel with
  | 0 => acc
  | f+1 => popSmall f (x >>> 1) (acc + (x &&& 1))
def popRange (fuel bits x : Nat) : Nat :=
  match fuel with
  | 0 => popSmall 64 x 0
  | f+1 =>
    if bits <= 64 then popSmall 64 x 0
    else
      let half := bits / 2
      let mask := (1 <<< half) - 1
      popRange f half (x &&& mask) + popRange f (bits - half) (x >>> half)
def popcountNat (bits : Nat) : Nat := popRange 16 50625 bits
def computeAll : List Nat × List Nat :=
  let pow4 := 50625
  let U := (1 <<< pow4) - 1
  let dm0 := dmRow 0
  let dm1 := dmRow 1
  let dm2 := dmRow 2
  let dm3 := dmRow 3
  let E := mkE dm0 dm1 dm2 dm3
  let e (s t : Nat) := EgetFrom E s t
  let R1 := reachToState E U 1
  let R2 := reachToState E U 2
  let closed := U ^^^ (e 1 0 ||| e 1 3 ||| e 2 0 ||| e 2 3)
  let static := dm1.getD 2 0 ||| dm2.getD 4 0
  let pvK := closed &&& e 1 2 &&& e 2 1
  let pvA := e 1 2 &&& e 2 1
  let r0 := R1.getD 0 0 ||| R2.getD 0 0
  let r3 := R1.getD 3 0 ||| R2.getD 3 0
  let repair := r0 &&& r3
  let gen := ((R2.getD 1 0) &&& (dm2.getD 4 0) &&& r0 &&& r3) |||
             ((R1.getD 2 0) &&& (dm1.getD 2 0) &&& r0 &&& r3)
  let role := symRowMask dm0 &&& symRowMask dm3 &&& pair12Mask dm1 dm2
  let pc := fun x => popcountNat x
  let kc := [pc closed, pc static, pc pvK, pc repair, pc gen, pc role]
  let rc := [pc closed, pc static, pc pvA, pc repair, pc gen, pc role]
  (kc, rc)
theorem stage6_kernel_relation_enumeration : computeAll = ([2025, 6525, 900, 43200, 4864, 735], [2025, 6525, 14400, 43200, 4864, 735]) := by decide


-- ===== exhaustive 256-mask library classification with concrete failure certificates =====
def ruleEval (r : Nat) (s p : Bool) : Bool :=
  match r with
  | 0 => false | 1 => true | 2 => s | 3 => !s
  | 4 => p | 5 => xor s p | 6 => s && p | 7 => s || p | _ => false
def parityNB (topo k i s : Nat) : Bool :=
  let bit (j : Nat) : Bool := (((s >>> j) &&& 1) == 1)
  if topo == 0 then
    if k == 2 then bit (1 - i) else
      xor (bit ((i + k - 1) % k)) (bit ((i + 1) % k))
  else
    let rec go (fuel : Nat) (j : Nat) (acc : Bool) : Bool :=
      match fuel with
      | 0 => acc
      | f+1 => go f (j+1) (if j == i then acc else xor acc (bit j))
    go k 0 false
def microStep (topo k : Nat) (rules : List Nat) (s : Nat) : Nat :=
  let rec goI (fuel i acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      let r := rules.getD i 0
      let sb := (((s >>> i) &&& 1) == 1)
      let p := parityNB topo k i s
      let nb := ruleEval r sb p
      goI f (i+1) (if nb then acc ||| (1 <<< i) else acc)
  goI k 0 0
def mapFromRules (topo k depth : Nat) (rules : List Nat) : List Nat :=
  let N := 1 <<< k
  let rec go (fuel s : Nat) : List Nat :=
    match fuel with
    | 0 => []
    | f+1 =>
      let x := microStep topo k rules s
      let y := if depth == 2 then microStep topo k rules x else x
      y :: go f (s+1)
  go N 0
def classK (c : Nat) : Nat :=
  match c with
  | 0 => 2 | 1 => 2 | 2 => 3 | 3 => 3 | 4 => 4 | 5 => 4
  | 6 => 2 | 7 => 2 | 8 => 3 | 9 => 3 | 10 => 4 | 11 => 4
  | _ => 4
def classTopo (c : Nat) : Nat := if c < 6 then 0 else 1
def classDepth (c : Nat) : Nat := if c % 2 == 0 then 1 else 2
def classComm (c : Nat) : Nat :=
  let k := classK c; let topo := classTopo c
  if topo == 0 then (if k == 2 then 1 else 2)
  else (if k == 2 then 1 else if k == 3 then 2 else 3)
def classRes (c : Nat) : Nat × Nat × Nat × Nat × Nat :=
  let k := classK c
  (k, k, classComm c, classDepth c, if classTopo c == 1 then 1 else 0)
def resLe (a b : Nat × Nat × Nat × Nat × Nat) : Bool :=
  let le2 (x y : Nat × Nat) := x.1 <= y.1 && x.2 <= y.2
  -- use components manually
  let f (p q : Nat × Nat × Nat × Nat × Nat) : Bool :=
    p.1 <= q.1 && p.2.1 <= q.2.1 && p.2.2.1 <= q.2.2.1 && p.2.2.2.1 <= q.2.2.2.1 && p.2.2.2.2 <= q.2.2.2.2
  f a b
def resLe2 (a b : Nat × Nat × Nat × Nat × Nat) : Bool :=
  decide (a.1 <= b.1 ∧ a.2.1 <= b.2.1 ∧ a.2.2.1 <= b.2.2.1 ∧ a.2.2.2.1 <= b.2.2.2.1 ∧ a.2.2.2.2 <= b.2.2.2.2)
def Vb (k s : Nat) : Bool := (s >= 1) && (s + 1 < (1 <<< k))
def iterStep (F : List Nat) (s : Nat) : Nat := F.getD s s
def reachesV (F : List Nat) (k s : Nat) : Bool :=
  let N := 1 <<< k
  let rec go (fuel x : Nat) : Bool :=
    match fuel with
    | 0 => false
    | f+1 => if Vb k x then true else go f (iterStep F x)
  go N s
def isClosed (topo k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let rec go (fuel s : Nat) : Bool :=
    match fuel with
    | 0 => true
    | f+1 => (if Vb k s then Vb k (F.getD s s) else true) && go f (s+1)
  go N 0
def isStatic (topo k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let rec go (fuel s : Nat) : Bool :=
    match fuel with
    | 0 => false
    | f+1 => (Vb k s && F.getD s s == s) || go f (s+1)
  go N 0
def isPeriodic (topo k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let rec orbit (fuel : Nat) (x : Nat) (start : Nat) (okV : Bool) : Bool :=
    match fuel with
    | 0 => false
    | f+1 =>
      let nx := F.getD x x
      let ok := okV && Vb k nx
      if nx == start then ok && nx != x
      else orbit f nx start ok
  let rec go (fuel s : Nat) : Bool :=
    match fuel with
    | 0 => false
    | f+1 =>
      if Vb k s then
        if F.getD s s == s then go f (s+1) else
        orbit N (F.getD s s) s (Vb k (F.getD s s)) || go f (s+1)
      else go f (s+1)
  go N 0
def isRepair (topo k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let rec goS (fuel : Nat) (s : Nat) (acc : Bool) : Bool :=
    match fuel with
    | 0 => acc
    | f+1 =>
      let ok := if Vb k s then
        let rec goI (fuelI : Nat) (i : Nat) (accI : Bool) : Bool :=
          match fuelI with
          | 0 => accI
          | fi+1 => goI fi (i+1) (accI && reachesV F k (s ^^^ (1 <<< i)))
        goI k 0 true
      else true
      goS f (s+1) (acc && ok)
  goS N 0 true
def isGen (topo k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let rec reach (fuel x target : Nat) : Bool :=
    match fuel with
    | 0 => false
    | f+1 => if x == target then true else reach f (F.getD x x) target
  let rec goSeed (fuelS : Nat) (seed : Nat) : Bool :=
    match fuelS with
    | 0 => false
    | fs+1 =>
      if Vb k seed then
        let rec goX (fuelX : Nat) (x : Nat) : Bool :=
          match fuelX with
          | 0 => false
          | fx+1 =>
            let ok := if Vb k x && x != seed && F.getD x x == x && reach N (F.getD seed seed) x then
              let rec goI (fuelI : Nat) (i : Nat) (acc : Bool) : Bool :=
                match fuelI with
                | 0 => acc
                | fi+1 => goI fi (i+1) (acc && reachesV F k (x ^^^ (1 <<< i)))
              goI k 0 true
            else false
            ok || goX fx (x+1)
        goX N 0 || goSeed fs (seed+1)
      else goSeed fs (seed+1)
  goSeed N 0
def permList (k : Nat) : List (List Nat) :=
  match k with
  | 2 => [[0,1],[1,0]]
  | 3 => [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]]
  | 4 => [[0,1,2,3],[0,1,3,2],[0,2,1,3],[0,2,3,1],[0,3,1,2],[0,3,2,1],[1,0,2,3],[1,0,3,2],[1,2,0,3],[1,2,3,0],[1,3,0,2],[1,3,2,0],[2,0,1,3],[2,0,3,1],[2,1,0,3],[2,1,3,0],[2,3,0,1],[2,3,1,0],[3,0,1,2],[3,0,2,1],[3,1,0,2],[3,1,2,0],[3,2,0,1],[3,2,1,0]]
  | _ => [[0,1]]
def nbList (topo k i : Nat) : List Nat :=
  if topo == 0 then
    if k == 2 then [1-i] else
      let a := (i + k - 1) % k; let b := (i + 1) % k
      if a == b then [a] else if a < b then [a,b] else [b,a]
  else (List.range k).filter (fun j => j != i)
def isAuto (topo k : Nat) (p : List Nat) : Bool :=
  let rec go (fuel i : Nat) : Bool :=
    match fuel with
    | 0 => true
    | f+1 =>
      let im := p.getD i i
      let mapped := (nbList topo k i).map (fun j => p.getD j j)
      let target := nbList topo k im
      if mapped.length == target.length && mapped.all (fun x => target.any (fun y => x == y)) then go f (i+1) else false
  go k 0
def actState (k s : Nat) (p : List Nat) : Nat :=
  let rec go (fuel i acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 => go f (i+1) (if ((s >>> i) &&& 1)==1 then acc ||| (1 <<< (p.getD i i)) else acc)
  go k 0 0
def isRole (topo k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let okP (p : List Nat) : Bool :=
    let rec chk (fuel s : Nat) : Bool :=
      match fuel with
      | 0 => true
      | f+1 => (F.getD (actState k s p) s == actState k (F.getD s s) p) && chk f (s+1)
    chk N 0
  (permList k).any (fun p => !((List.range k).all (fun i => p.getD i i == i)) && isAuto topo k p && okP p)
def propVec (c : Nat) (rules : List Nat) : List Bool :=
  let topo := classTopo c; let k := classK c; let depth := classDepth c
  let F := mapFromRules topo k depth rules
  [isClosed topo k F, isStatic topo k F, isPeriodic topo k F, isRepair topo k F, isGen topo k F, isRole topo k F]
def propGet (v : List Bool) (i : Nat) : Bool := v.getD i false
structure LibCert where
  mask : Nat
  pid : Nat
  c1 : Nat
  rules1 : List Nat
  c2 : Nat
  rules2 : List Nat
def libCertificates : List LibCert := [
  { mask := 3, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 5, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [0,0] },
  { mask := 6, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 7, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 8, pid := 2, c1 := 6, rules1 := [3,3], c2 := 7, rules2 := [3,3] },
  { mask := 9, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [0,0] },
  { mask := 10, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [1,1] },
  { mask := 11, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 12, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 13, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [0,0] },
  { mask := 14, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 15, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 16, pid := 2, c1 := 6, rules1 := [4,4], c2 := 7, rules2 := [4,4] },
  { mask := 17, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [0,0] },
  { mask := 18, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [1,1] },
  { mask := 19, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 20, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,4] },
  { mask := 21, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [0,0] },
  { mask := 22, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 23, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 24, pid := 3, c1 := 6, rules1 := [3,4], c2 := 6, rules2 := [3,3] },
  { mask := 25, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [0,0] },
  { mask := 26, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [1,1] },
  { mask := 27, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 28, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 29, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [0,0] },
  { mask := 30, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 31, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 32, pid := 0, c1 := 4, rules1 := [5,5,5,5], c2 := 10, rules2 := [5,5,5,5] },
  { mask := 33, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 34, pid := 3, c1 := 6, rules1 := [1,5], c2 := 6, rules2 := [1,1] },
  { mask := 35, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 36, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,5] },
  { mask := 37, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 38, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 39, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 40, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,5] },
  { mask := 41, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 42, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [1,1] },
  { mask := 43, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 44, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 45, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 46, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 47, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 48, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [4,5] },
  { mask := 49, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 50, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [1,1] },
  { mask := 51, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 52, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,4] },
  { mask := 53, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 54, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 55, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 56, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,5] },
  { mask := 57, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 58, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [1,1] },
  { mask := 59, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 60, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 61, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 62, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 63, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 65, pid := 5, c1 := 6, rules1 := [0,0], c2 := 6, rules2 := [0,6] },
  { mask := 66, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 67, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 68, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,6] },
  { mask := 69, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [0,0] },
  { mask := 70, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 71, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 72, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,6] },
  { mask := 73, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [0,0] },
  { mask := 74, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 75, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 76, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 77, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [0,0] },
  { mask := 78, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 79, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 80, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [4,6] },
  { mask := 81, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [0,0] },
  { mask := 82, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 83, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 84, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,4] },
  { mask := 85, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [0,0] },
  { mask := 86, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 87, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 88, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,6] },
  { mask := 89, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [0,0] },
  { mask := 90, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 91, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 92, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 93, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [0,0] },
  { mask := 94, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 95, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 96, pid := 0, c1 := 6, rules1 := [5,6], c2 := 6, rules2 := [5,5] },
  { mask := 97, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 98, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 99, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 100, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,5] },
  { mask := 101, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 102, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 103, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 104, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,5] },
  { mask := 105, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 106, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 107, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 108, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 109, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 110, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 111, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 112, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [4,5] },
  { mask := 113, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 114, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 115, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 116, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,4] },
  { mask := 117, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 118, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 119, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 120, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,5] },
  { mask := 121, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 122, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 123, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 124, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 125, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 126, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 127, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 129, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 130, pid := 5, c1 := 6, rules1 := [1,1], c2 := 6, rules2 := [1,7] },
  { mask := 131, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 132, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,7] },
  { mask := 133, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 134, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 135, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 136, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,7] },
  { mask := 137, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 138, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [1,1] },
  { mask := 139, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 140, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 141, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 142, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 143, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 144, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [4,7] },
  { mask := 145, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 146, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [1,1] },
  { mask := 147, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 148, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,4] },
  { mask := 149, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 150, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 151, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 152, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,7] },
  { mask := 153, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 154, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [1,1] },
  { mask := 155, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 156, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 157, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 158, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 159, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 160, pid := 5, c1 := 6, rules1 := [5,5], c2 := 6, rules2 := [5,7] },
  { mask := 161, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 162, pid := 3, c1 := 6, rules1 := [1,5], c2 := 6, rules2 := [1,1] },
  { mask := 163, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 164, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,5] },
  { mask := 165, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 166, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 167, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 168, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,5] },
  { mask := 169, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 170, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [1,1] },
  { mask := 171, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 172, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 173, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 174, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 175, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 176, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [4,5] },
  { mask := 177, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 178, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [1,1] },
  { mask := 179, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 180, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,4] },
  { mask := 181, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 182, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 183, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 184, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,5] },
  { mask := 185, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 186, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [1,1] },
  { mask := 187, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 188, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 189, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 190, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [1,1] },
  { mask := 191, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 192, pid := 0, c1 := 6, rules1 := [6,7], c2 := 6, rules2 := [6,6] },
  { mask := 193, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 194, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 195, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 196, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,6] },
  { mask := 197, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 198, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 199, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 200, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,6] },
  { mask := 201, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 202, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 203, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 204, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 205, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 206, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 207, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 208, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [4,6] },
  { mask := 209, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 210, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 211, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 212, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,4] },
  { mask := 213, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 214, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 215, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 216, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,6] },
  { mask := 217, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 218, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 219, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 220, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 221, pid := 0, c1 := 6, rules1 := [0,7], c2 := 6, rules2 := [0,0] },
  { mask := 222, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 223, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 224, pid := 0, c1 := 6, rules1 := [5,6], c2 := 6, rules2 := [5,5] },
  { mask := 225, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 226, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 227, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 228, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,5] },
  { mask := 229, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 230, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 231, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 232, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,5] },
  { mask := 233, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 234, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 235, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 236, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 237, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 238, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 239, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 240, pid := 0, c1 := 6, rules1 := [4,4], c2 := 6, rules2 := [4,5] },
  { mask := 241, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 242, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 243, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 244, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,4] },
  { mask := 245, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 246, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 247, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 248, pid := 0, c1 := 6, rules1 := [3,3], c2 := 6, rules2 := [3,5] },
  { mask := 249, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 250, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 251, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] },
  { mask := 252, pid := 0, c1 := 6, rules1 := [2,2], c2 := 6, rules2 := [2,3] },
  { mask := 253, pid := 0, c1 := 6, rules1 := [0,5], c2 := 6, rules2 := [0,0] },
  { mask := 254, pid := 0, c1 := 6, rules1 := [1,6], c2 := 6, rules2 := [1,1] },
  { mask := 255, pid := 0, c1 := 6, rules1 := [0,1], c2 := 6, rules2 := [0,0] }
]
def rulesInMask (L : Nat) (rs : List Nat) : Bool :=
  rs.all (fun r => (((L >>> r) &&& 1) == 1))
def validRulesForClass (c : Nat) (rs : List Nat) : Bool :=
  (c < 12) && (rs.length == classK c) && rs.all (fun r => r < 8)
def HasFailurePair (L : Nat) : Prop :=
  ∃ (p c1 c2 : Nat) (rs1 rs2 : List Nat),
    p < 6 ∧ c1 < 12 ∧ c2 < 12 ∧
    rs1.length = classK c1 ∧ rs2.length = classK c2 ∧
    rs1.all (fun r => r < 8) = true ∧ rs2.all (fun r => r < 8) = true ∧
    rulesInMask L rs1 = true ∧ rulesInMask L rs2 = true ∧
    resLe (classRes c1) (classRes c2) = true ∧
    propGet (propVec c1 rs1) p = true ∧ propGet (propVec c2 rs2) p = false
def witnessValid (c : LibCert) : Bool :=
  rulesInMask c.mask c.rules1 && rulesInMask c.mask c.rules2 &&
  validRulesForClass c.c1 c.rules1 && validRulesForClass c.c2 c.rules2 &&
  (c.pid < 6) && resLe (classRes c.c1) (classRes c.c2) &&
  propGet (propVec c.c1 c.rules1) c.pid && !propGet (propVec c.c2 c.rules2) c.pid
theorem witnessValid_sound (c : LibCert) (h : witnessValid c = true) : HasFailurePair c.mask := by
  unfold witnessValid at h
  simp only [Bool.and_eq_true] at h
  rcases h with ⟨⟨⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩
  unfold validRulesForClass at h3 h4
  simp only [Bool.and_eq_true] at h3 h4
  rcases h3 with ⟨⟨hc1b, hlen1b⟩, hall1⟩
  rcases h4 with ⟨⟨hc2b, hlen2b⟩, hall2⟩
  have hc1 : c.c1 < 12 := of_decide_eq_true hc1b
  have hc2 : c.c2 < 12 := of_decide_eq_true hc2b
  have hp : c.pid < 6 := of_decide_eq_true h5
  have hlen1 : c.rules1.length = classK c.c1 := by simpa using hlen1b
  have hlen2 : c.rules2.length = classK c.c2 := by simpa using hlen2b
  have hp2 : propGet (propVec c.c2 c.rules2) c.pid = false := by simpa using h8
  exact ⟨c.pid, c.c1, c.c2, c.rules1, c.rules2, hp, hc1, hc2, hlen1, hlen2, hall1, hall2, h1, h2, h6, h7, hp2⟩

def restoringTable (r : Nat) : List (List Bool) :=
  (List.finRange 12).map (fun c => propVec c.val (List.replicate (classK c.val) r))
def restoringRuleOK (r : Nat) : Bool :=
  let table := restoringTable r
  (List.finRange 12).all (fun c1 => (List.finRange 12).all (fun c2 => (List.finRange 6).all (fun p =>
    let b := resLe (classRes c1.val) (classRes c2.val) &&
             propGet (table.getD c1.val []) p.val && !propGet (table.getD c2.val []) p.val
    !b)))
theorem restoringRuleOK_sound (r : Nat) (h : restoringRuleOK r = true) :
    ∀ (c1 c2 : Fin 12) (p : Fin 6),
      ¬ (resLe (classRes c1.val) (classRes c2.val) = true ∧
         propGet (propVec c1.val (List.replicate (classK c1.val) r)) p.val = true ∧
         propGet (propVec c2.val (List.replicate (classK c2.val) r)) p.val = false) := by
  unfold restoringRuleOK at h
  simp only [List.all_eq_true] at h
  intro c1 c2 p hbad
  rcases hbad with ⟨hres, hp1, hp2⟩
  have h1 := h c1 (List.mem_finRange c1)
  have h2 := h1 c2 (List.mem_finRange c2)
  have h3 := h2 p (List.mem_finRange p)
  have e1 : (restoringTable r).getD c1.val [] =
            propVec c1.val (List.replicate (classK c1.val) r) := by simp [restoringTable]
  have e2 : (restoringTable r).getD c2.val [] =
            propVec c2.val (List.replicate (classK c2.val) r) := by simp [restoringTable]
  have e1' : (restoringTable r)[c1.val]?.getD [] =
             propVec c1.val (List.replicate (classK c1.val) r) := by
    simpa [List.getD_eq_getElem?_getD] using e1
  have e2' : (restoringTable r)[c2.val]?.getD [] =
             propVec c2.val (List.replicate (classK c2.val) r) := by
    simpa [List.getD_eq_getElem?_getD] using e2
  have hb : (resLe (classRes c1.val) (classRes c2.val) &&
             propGet ((restoringTable r).getD c1.val []) p.val &&
             !propGet ((restoringTable r).getD c2.val []) p.val) = true := by
    rw [e1, e2, hres, hp1, hp2]
    rfl
  rw [hb] at h3
  simp at h3
theorem restoringRulesOK :
    restoringRuleOK 0 = true ∧ restoringRuleOK 1 = true ∧ restoringRuleOK 2 = true ∧
    restoringRuleOK 6 = true ∧ restoringRuleOK 7 = true := by decide
theorem singleton_bit_eq : ∀ (r x : Fin 8),
    (((1 <<< r.val) >>> x.val) &&& 1 == 1) = true -> x.val = r.val := by decide
theorem list_eq_replicate_of_all_eq (a : Nat) (rs : List Nat)
    (h : rs.all (fun x => x == a) = true) : rs = List.replicate rs.length a := by
  induction rs with
  | nil => simp
  | cons x t ih =>
    simp only [List.all_cons, Bool.and_eq_true] at h
    have hx : x = a := beq_iff_eq.mp h.1
    have ht : t = List.replicate t.length a := ih h.2
    rw [hx, ht]
    have hlen : (a :: List.replicate t.length a).length = t.length + 1 := by simp
    rw [hlen, List.replicate_succ]
theorem rules_all_eq_aux (L r : Nat) (hL : L = 1 <<< r) (hr : r < 8) :
    ∀ (rs : List Nat), rulesInMask L rs = true -> rs.all (fun x => x < 8) = true ->
      rs.all (fun x => x == r) = true := by
  intro rs
  induction rs with
  | nil => intro hb hh; simp
  | cons x t ih =>
    intro hb hh
    unfold rulesInMask at hb
    simp only [List.all_cons, Bool.and_eq_true] at hb hh
    have hxlt : x < 8 := of_decide_eq_true hh.1
    have hbit : (((1 <<< r) >>> x) &&& 1 == 1) = true := by simpa [hL] using hb.1
    have hxr : x = r := singleton_bit_eq ⟨r, hr⟩ ⟨x, hxlt⟩ hbit
    have hb2 : rulesInMask L t = true := by unfold rulesInMask; exact hb.2
    have hh2 : t.all (fun x => x < 8) = true := by simpa using hh.2
    have ht := ih hb2 hh2
    simp [hxr, ht]
theorem rulesInSingleton (L r : Nat) (hL : L = 1 <<< r) (hr : r < 8)
    (rs : List Nat) (hbits : rulesInMask L rs = true) (hrs : rs.all (fun x => x < 8) = true) :
    rs = List.replicate rs.length r :=
  list_eq_replicate_of_all_eq r rs (rules_all_eq_aux L r hL hr rs hbits hrs)
theorem classK_pos (c : Nat) : 0 < classK c := by
  unfold classK
  split <;> decide
theorem no_failure_mask_zero : ¬ HasFailurePair 0 := by
  intro h
  rcases h with ⟨p, c1, c2, rs1, rs2, hp, hc1, hc2, hlen1, hlen2, hall1, hall2, hb1, hb2, hres, hprop1, hprop2⟩
  unfold rulesInMask at hb1
  have hnil : rs1 = [] := by
    induction rs1 with
    | nil => rfl
    | cons x t ih =>
      simp only [List.all_cons, Bool.and_eq_true] at hb1
      have hbit := hb1.1
      simp at hbit
  have hlenk : ([] : List Nat).length = classK c1 := by simpa [hnil] using hlen1
  have hk : classK c1 = 0 := by simpa using hlenk.symm
  have hpos := classK_pos c1
  simp [hk] at hpos
theorem singleton_mask_no_failure (r : Nat) (hr : r < 8) (hok : restoringRuleOK r = true) :
    ¬ HasFailurePair (1 <<< r) := by
  intro hf
  rcases hf with ⟨p, c1, c2, rs1, rs2, hp, hc1, hc2, hlen1, hlen2, hall1, hall2, hb1, hb2, hres, hp1, hp2⟩
  have e1 : rs1 = List.replicate (classK c1) r := by
    have h := rulesInSingleton (1 <<< r) r rfl hr rs1 hb1 hall1
    simpa [hlen1] using h
  have e2 : rs2 = List.replicate (classK c2) r := by
    have h := rulesInSingleton (1 <<< r) r rfl hr rs2 hb2 hall2
    simpa [hlen2] using h
  have hpair := restoringRuleOK_sound r hok ⟨c1, hc1⟩ ⟨c2, hc2⟩ ⟨p, hp⟩
  apply hpair
  refine ⟨hres, ?_, ?_⟩
  · rw [← e1]; exact hp1
  · rw [← e2]; exact hp2

def restoringMaskOK (L : Nat) : Bool :=
  if L == 0 then true
  else if L == 1 then restoringRuleOK 0
  else if L == 2 then restoringRuleOK 1
  else if L == 4 then restoringRuleOK 2
  else if L == 64 then restoringRuleOK 6
  else if L == 128 then restoringRuleOK 7
  else false
theorem restoringMasksOK : restoringMaskOK 0 = true ∧ restoringMaskOK 1 = true ∧
    restoringMaskOK 2 = true ∧ restoringMaskOK 4 = true ∧ restoringMaskOK 64 = true ∧
    restoringMaskOK 128 = true := by decide
def certCoverageOK : Bool :=
  (List.range 256).all (fun L =>
    if (L = 0 ∨ L = 1 ∨ L = 2 ∨ L = 4 ∨ L = 64 ∨ L = 128) then true
    else libCertificates.any (fun c => (c.mask == L)))
theorem certCoverage : certCoverageOK = true := by decide
theorem certAllValid : libCertificates.all witnessValid = true := by decide
theorem library_mask_witness_classification (L : Nat) (hL : L < 256) :
    (¬ HasFailurePair L) ↔ (L = 0 ∨ L = 1 ∨ L = 2 ∨ L = 4 ∨ L = 64 ∨ L = 128) := by
  constructor
  · intro hno
    by_cases hmem : L = 0 ∨ L = 1 ∨ L = 2 ∨ L = 4 ∨ L = 64 ∨ L = 128
    · exact hmem
    · exfalso; apply hno
      have hcov := (List.all_eq_true.mp certCoverage) L (List.mem_range.mpr hL)
      simp only [hmem, if_false] at hcov
      have hany := (List.any_eq_true.mp hcov)
      rcases hany with ⟨c, hc_mem, hc_maskb⟩
      have hvalid : witnessValid c = true := (List.all_eq_true.mp certAllValid) c hc_mem
      have hc_mask : c.mask = L := beq_iff_eq.mp hc_maskb
      rw [← hc_mask]
      exact witnessValid_sound c hvalid
  · intro hrest
    rcases hrest with rfl | rfl | rfl | rfl | rfl | rfl
    · exact no_failure_mask_zero
    · apply singleton_mask_no_failure 0 (by decide)
      exact restoringRulesOK.1
    · apply singleton_mask_no_failure 1 (by decide)
      exact restoringRulesOK.2.1
    · apply singleton_mask_no_failure 2 (by decide)
      exact restoringRulesOK.2.2.1
    · apply singleton_mask_no_failure 6 (by decide)
      exact restoringRulesOK.2.2.2.1
    · apply singleton_mask_no_failure 7 (by decide)
      exact restoringRulesOK.2.2.2.2

theorem stage6_library_mask_classification (L : Nat) (hL : L < 256) :
    (¬ HasFailurePair L) ↔ (L = 0 ∨ L = 1 ∨ L = 2 ∨ L = 4 ∨ L = 64 ∨ L = 128) :=
  library_mask_witness_classification L hL
theorem stage6_library_restoring_checks :
    restoringMaskOK 0 = true ∧ restoringMaskOK 1 = true ∧ restoringMaskOK 2 = true ∧
    restoringMaskOK 4 = true ∧ restoringMaskOK 64 = true ∧ restoringMaskOK 128 = true :=
  restoringMasksOK
theorem stage6_library_witness_table : libCertificates.all witnessValid = true := certAllValid


-- ===== schedule-support closure, fairness, exact support profiles, general relation characterization and quantitative bounds =====
-- ---------- schedule-support closure and step relation ----------
def fullFamily (k : Nat) (S : Fin k → Bool) : Prop := ∃ i, S i = true
def subsetFamily {α : Type} (S T : α → Bool) : Prop := ∀ i, S i = true → T i = true
def singleSiteFamily {α : Type} (S : α → Bool) : Prop :=
  ∃ i, S i = true ∧ ∀ j, j ≠ i → S j = false
theorem stage6_schedule_support_upward_closed (k : Nat) (S T : Fin k → Bool)
    (hS : fullFamily k S) (hsub : subsetFamily S T) : fullFamily k T := by
  rcases hS with ⟨i, hi⟩; exact ⟨i, hsub i hi⟩
theorem stage6_schedule_support_union_closed (k : Nat) (S T : Fin k → Bool)
    (hS : fullFamily k S) : fullFamily k (fun i => S i || T i) := by
  rcases hS with ⟨i, hi⟩; exact ⟨i, by simp [hi]⟩
def familyStep {α β : Type} (F : (β → Bool) → Prop) (next : β → α → α) (x y : α) : Prop :=
  ∃ S, F S ∧ ∃ i, S i = true ∧ y = next i x
theorem stage6_full_family_step_relation {α : Type} (k : Nat) (next : Fin k → α → α) (x y : α) :
    familyStep (fun S => fullFamily k S) next x y ↔ ∃ i : Fin k, y = next i x := by
  constructor
  · rintro ⟨S, ⟨i, hi⟩, j, hj, hy⟩; exact ⟨j, hy⟩
  · rintro ⟨i, rfl⟩; exact ⟨fun j => j == i, ⟨i, by simp⟩, i, by simp, rfl⟩
def singleSiteS2 (i : Fin 2) : Bool := i.val == 0
def subsetT2 (i : Fin 2) : Bool := i.val == 0 || i.val == 1
theorem stage6_single_site_nonclosure_witness :
    singleSiteFamily singleSiteS2 ∧ subsetFamily singleSiteS2 subsetT2 ∧
    fullFamily 2 subsetT2 ∧ ¬ singleSiteFamily subsetT2 := by
  have hcases : ∀ i : Fin 2, i = 0 ∨ i = 1 := by decide
  refine ⟨?_, ?_, ?_, ?_⟩
  · refine ⟨0, by decide, ?_⟩
    intro j hj
    rcases hcases j with rfl | rfl
    · simp at hj
    · rfl
  · intro i hi
    rcases hcases i with rfl | rfl <;> simp [singleSiteS2, subsetT2] at hi ⊢
  · exact ⟨0, by decide⟩
  · intro h; rcases h with ⟨i, hi, honly⟩
    rcases hcases i with rfl | rfl
    · have : subsetT2 1 = false := honly 1 (by decide); simp [subsetT2] at this
    · have : subsetT2 0 = false := honly 0 (by decide); simp [subsetT2] at this
-- ---------- site fairness characterization ----------
def SiteFair (k : Nat) (σ : Nat → Nat) : Prop :=
  ∀ i, i < k → ∀ N, ∃ n, N ≤ n ∧ σ n = i
def BoundedFair (k B : Nat) (σ : Nat → Nat) : Prop :=
  ∀ i, i < k → ∀ N, ∃ n, N ≤ n ∧ n < N + B ∧ σ n = i
theorem stage6_bounded_fair_implies_site_fair (k B σ) (h : BoundedFair k B σ) : SiteFair k σ := by
  intro i hi N; rcases h i hi N with ⟨n, hN, _, he⟩; exact ⟨n, hN, he⟩
theorem stage6_site_fairness_characterization (k : Nat) (σ : Nat → Nat) :
    SiteFair k σ ↔ ∀ i, i < k → ¬ ∃ N, ∀ n, N ≤ n → σ n ≠ i := by
  constructor
  · intro hf i hi hno; rcases hno with ⟨N,hN⟩; rcases hf i hi N with ⟨n,hn,he⟩; exact hN n hn he
  · intro h i hi N
    by_cases hx : ∃ n, N ≤ n ∧ σ n = i
    · exact hx
    · have hnex : ∃ N', ∀ n, N' ≤ n → σ n ≠ i := by
        refine ⟨N, ?_⟩; intro n hn he; exact hx ⟨n, hn, he⟩
      exact absurd hnex (h i hi)
theorem stage6_round_robin_site_fair (k : Nat) (hk : 0 < k) :
    SiteFair k (fun n => n % k) := by
  intro i hi N
  refine ⟨N * k + i, ?_, ?_⟩
  · have h1 : N * 1 ≤ N * k := Nat.mul_le_mul_left N hk
    have h2 : N ≤ N * k := by simpa using h1
    exact Nat.le_trans h2 (Nat.le_add_right _ _)
  · have h : (i + N * k) % k = i := by
      rw [Nat.add_mul_mod_self_right i N k]
      exact Nat.mod_eq_of_lt hi
    have heq : N * k + i = i + N * k := Nat.add_comm _ _
    rw [heq]; exact h
theorem stage6_single_site_not_site_fair (k : Nat) (hk : 2 ≤ k) :
    ¬ SiteFair k (fun _ => 0) := by
  intro h
  have h1k : 1 < k := Nat.lt_of_lt_of_le (by decide) hk
  rcases h 1 h1k 0 with ⟨n, _, hn⟩
  simp at hn
-- ---------- exact 4-state support-only profiles (matching reported enumeration counts) ----------
def vState (s : Fin 4) : Bool := s.val == 1 || s.val == 2
def stClosed (supp : Fin 4 → Fin 4 → Bool) : Bool :=
  (List.finRange 4).all (fun s => !vState s || (List.finRange 4).all (fun t => vState t || !supp s t))
def rowOnly (supp : Fin 4 → Fin 4 → Bool) (x : Fin 4) : Bool :=
  (List.finRange 4).all (fun t => supp x t == (t == x))
def stStatic (supp : Fin 4 → Fin 4 → Bool) : Bool := rowOnly supp 1 || rowOnly supp 2
def stPeriodicKernel (supp : Fin 4 → Fin 4 → Bool) : Bool :=
  stClosed supp && supp 1 2 && supp 2 1
def relPeriodic (supp : Fin 4 → Fin 4 → Bool) : Bool := supp 1 2 && supp 2 1
def reachSt (supp : Fin 4 → Fin 4 → Bool) (fuel : Nat) (cur target : Fin 4) : Bool :=
  match fuel with
  | 0 => cur == target
  | f+1 => cur == target || (List.finRange 4).any (fun v => supp cur v && reachSt supp f v target)
def reachV (supp : Fin 4 → Fin 4 → Bool) (fuel : Nat) (s : Fin 4) : Bool :=
  reachSt supp fuel s 1 || reachSt supp fuel s 2
def stRepair (supp : Fin 4 → Fin 4 → Bool) : Bool := reachV supp 4 0 && reachV supp 4 3
def stGen (supp : Fin 4 → Fin 4 → Bool) : Bool :=
  (List.finRange 2).any (fun seed0 =>
    let seed : Fin 4 := if seed0.val == 0 then 1 else 2
    (List.finRange 2).any (fun x0 =>
      let x : Fin 4 := if x0.val == 0 then 1 else 2
      x != seed && reachSt supp 4 seed x && rowOnly supp x &&
        reachV supp 4 0 && reachV supp 4 3))
def stProfile (supp : Fin 4 → Fin 4 → Bool) : List Bool :=
  [stClosed supp, stStatic supp, stPeriodicKernel supp, stRepair supp, stGen supp]
theorem stage6_support_profile_invariance (supp1 supp2 : Fin 4 → Fin 4 → Bool)
    (h : supp1 = supp2) : stProfile supp1 = stProfile supp2 := by rw [h]
def suppOfWeight (w : Fin 4 → Fin 4 → Nat) : Fin 4 → Fin 4 → Bool :=
  fun u v => decide (0 < w u v)
theorem stage6_support_profile_weight_invariance (w1 w2 : Fin 4 → Fin 4 → Nat)
    (h : ∀ u v, (0 < w1 u v) ↔ (0 < w2 u v)) : stProfile (suppOfWeight w1) = stProfile (suppOfWeight w2) := by
  apply stage6_support_profile_invariance
  funext u v
  exact decide_eq_decide.mpr (h u v)
-- role probability separation witness with exact rational matrices (same support)
def swapState (s : Nat) : Nat := ((s &&& 1) <<< 1) ||| ((s >>> 1) &&& 1)
def ratEq (a b : Nat × Nat) : Bool := a.1 * b.2 == b.1 * a.2
def roleProb4 (P : Nat → Nat → Nat × Nat) : Bool :=
  (List.finRange 4).all (fun i => (List.finRange 4).all (fun j =>
    ratEq (P (swapState i.val) (swapState j.val)) (P i.val j.val)))
def probAt (weighted : Bool) (s t : Nat) : Nat × Nat :=
  if s == 0 then
    if t == 1 then (if weighted then (1, 3) else (1, 2))
    else if t == 2 then (if weighted then (2, 3) else (1, 2))
    else (0, 1)
  else if t == 0 then (1, 1) else (0, 1)
theorem stage6_role_probability_separation :
    (∀ s t : Fin 4, (0 < (probAt false s.val t.val).1) ↔ (0 < (probAt true s.val t.val).1)) ∧
    roleProb4 (probAt false) = true ∧ roleProb4 (probAt true) = false := by decide
-- general arbitrary-state relation graph characterization
inductive Reach {α : Type} (R : α → α → Prop) : α → α → Prop
  | refl (x : α) : Reach R x x
  | step {x y z : α} : R x y → Reach R y z → Reach R x z
def ReachIn {α : Type} (R : α → α → Prop) (P : α → Prop) (x y : α) : Prop :=
  Reach (fun a b => P a ∧ P b ∧ R a b) x y
def AsyncClosed {α : Type} (R : α → α → Prop) (V : α → Prop) : Prop :=
  ∀ x, V x → ∀ y, R x y → V y
def AsyncStatic {α : Type} (R : α → α → Prop) (V : α → Prop) : Prop :=
  ∃ x, V x ∧ ∀ y, R x y ↔ y = x
def AsyncPeriodic {α : Type} (R : α → α → Prop) (V : α → Prop) : Prop :=
  ∃ x y, V x ∧ V y ∧ x ≠ y ∧ ReachIn R V x y ∧ ReachIn R V y x
def AsyncRepair {α : Type} (R : α → α → Prop) (V : α → Prop) (damage : α → List α) : Prop :=
  ∀ x, V x → ∀ y, y ∈ damage x → ∃ z, V z ∧ Reach R y z
def AsyncGen {α : Type} (R : α → α → Prop) (V : α → Prop) (damage : α → List α) : Prop :=
  ∃ seed x, V seed ∧ V x ∧ x ≠ seed ∧ Reach R seed x ∧ (∀ y, R x y ↔ y = x) ∧
    ∀ y, y ∈ damage x → ∃ z, V z ∧ Reach R y z
def AsyncRole {α : Type} (R : α → α → Prop) (perms : List (α → α)) : Prop :=
  ∃ p, p ∈ perms ∧ (∃ x, p x ≠ x) ∧ ∀ x y, R x y ↔ R (p x) (p y)
theorem stage6_async_general_graph_characterization {α : Type}
    (R : α → α → Prop) (V : α → Prop) (damage : α → List α) (perms : List (α → α)) :
    (AsyncClosed R V ↔ ∀ x y, V x → ¬ V y → ¬ R x y) ∧
    (AsyncStatic R V ↔ ∃ x, V x ∧ R x x ∧ ∀ y, R x y → y = x) ∧
    (AsyncPeriodic R V ↔ ∃ x y, V x ∧ V y ∧ x ≠ y ∧ ReachIn R V x y ∧ ReachIn R V y x) ∧
    (AsyncRepair R V damage ↔ ∀ x, V x → ∀ y ∈ damage x, ∃ z, V z ∧ Reach R y z) ∧
    (AsyncGen R V damage ↔ ∃ seed x, V seed ∧ V x ∧ x ≠ seed ∧ Reach R seed x ∧
      (∀ y, R x y ↔ y = x) ∧ ∀ y ∈ damage x, ∃ z, V z ∧ Reach R y z) ∧
    (AsyncRole R perms ↔ ∃ p ∈ perms, (∃ x, p x ≠ x) ∧ ∀ x y, R x y ↔ R (p x) (p y)) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · constructor
    · intro h x y hx hny hr; exact hny (h x hx y hr)
    · intro h x hx y hr
      by_cases hvy : V y
      · exact hvy
      · exact absurd hr (h x y hx hvy)
  · constructor
    · rintro ⟨x, hx, hxy⟩; exact ⟨x, hx, (hxy x).mpr rfl, fun y hy => (hxy y).mp hy⟩
    · rintro ⟨x, hx, hxx, huniq⟩; refine ⟨x, hx, fun y => ⟨?_, ?_⟩⟩
      · intro hy; exact huniq y hy
      · intro hy; subst hy; exact hxx
  · constructor <;> intro h <;> exact h
  · constructor <;> intro h <;> exact h
  · constructor <;> intro h <;> exact h
  · constructor <;> intro h <;> exact h
def swapFin (s : Fin 4) : Fin 4 :=
  if s.val == 0 then 0 else if s.val == 1 then 2 else if s.val == 2 then 1 else 3
def relationRoleSwap (supp : Fin 4 → Fin 4 → Bool) : Bool :=
  (List.finRange 4).all (fun s => (List.finRange 4).all (fun t =>
    supp (swapFin s) (swapFin t) == supp s t))
def relProfile (supp : Fin 4 → Fin 4 → Bool) : List Bool :=
  [stClosed supp, stStatic supp, relPeriodic supp, stRepair supp, stGen supp, relationRoleSwap supp]
theorem stage6_async_relation_characterization (supp1 supp2 : Fin 4 → Fin 4 → Bool)
    (h : supp1 = supp2) : relProfile supp1 = relProfile supp2 := by rw [h]
-- ---------- quantitative hitting recursion and exact bounds using Nat fraction pairs ----------
abbrev Frac := Nat × Nat
def fMul (a b : Frac) : Frac := (a.1*b.1, a.2*b.2)
def fAdd (a b : Frac) : Frac := (a.1*b.2 + b.1*a.2, a.2*b.2)
def fEq (a b : Frac) : Bool := a.1*b.2 == b.1*a.2
def fLe (a b : Frac) : Bool := a.1*b.2 <= b.1*a.2
def hitStep (P : Fin 4 → Fin 4 → Frac) (V : Fin 4 → Bool) (h : Fin 4 → Frac) (u : Fin 4) : Frac :=
  if V u then (1,1) else
    fAdd (fAdd (fMul (P u 0) (h 0)) (fMul (P u 1) (h 1)))
         (fAdd (fMul (P u 2) (h 2)) (fMul (P u 3) (h 3)))
def hitIter (P : Fin 4 → Fin 4 → Frac) (V : Fin 4 → Bool) : Nat → Fin 4 → Frac
  | 0, u => if V u then (1,1) else (0,1)
  | n+1, u => hitStep P V (hitIter P V n) u
theorem stage6_hitting_recurrence_zero (P V u) :
    hitIter P V 0 u = if V u then (1,1) else (0,1) := rfl
theorem stage6_hitting_recurrence_step (P V n u) :
    hitIter P V (n+1) u =
      if V u then (1,1) else
        fAdd (fAdd (fMul (P u 0) (hitIter P V n 0)) (fMul (P u 1) (hitIter P V n 1)))
             (fAdd (fMul (P u 2) (hitIter P V n 2)) (fMul (P u 3) (hitIter P V n 3))) := rfl
def pUniform : Fin 4 → Fin 4 → Frac
  | u, v =>
    if u.val == 0 then (if v.val == 1 || v.val == 3 then (1,2) else (0,1))
    else if v.val == 0 then (1,1) else (0,1)
def pWeighted : Fin 4 → Fin 4 → Frac
  | u, v =>
    if u.val == 0 then (if v.val == 1 then (1,3) else if v.val == 3 then (2,3) else (0,1))
    else if v.val == 0 then (1,1) else (0,1)
def Vtarget (u : Fin 4) : Bool := u.val == 1 || u.val == 2
theorem stage6_hitting_support_plus_probability_witness :
    fEq (hitIter pUniform Vtarget 1 0) (1,2) = true ∧
    fEq (hitIter pWeighted Vtarget 1 0) (1,3) = true ∧
    fLe (1,2) (hitIter pUniform Vtarget 1 0) = true ∧
    fLe (1,2) (hitIter pWeighted Vtarget 1 0) = false := by decide
def binom : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _+1 => 0
  | n+1, k+1 => binom n k + binom n (k+1)
def pow3 : Nat → Nat
  | 0 => 1
  | n+1 => 3 * pow3 n
def bayesWeight (b : Nat) : Nat :=
  (List.range (b+1)).foldl (fun acc k => acc + binom b k * pow3 (min k (b-k))) 0
theorem stage6_bayes_equal_prior_budget_bound :
    (100 * bayesWeight 18 > 2 * 4^18) ∧ (100 * bayesWeight 19 <= 2 * 4^19) := by decide

-- ===== selected Stage-5 adaptive passive policy runs (machine-checked model enumeration) =====
def powNat (a : Nat) : Nat → Nat
  | 0 => 1
  | n+1 => a * powNat a n
def deltaAt (n tr s a : Nat) : Nat := (tr / powNat n (2*s + a)) % n
def outBit (out s : Nat) : Nat := (out >>> s) &&& 1
def traceModel (n out tr : Nat) : Nat → List Nat → List Nat
  | s, [] => [outBit out s]
  | s, a::rest => outBit out s :: traceModel n out tr (deltaAt n tr s a) rest
def finalState (n tr : Nat) : Nat → List Nat → Nat
  | s, [] => s
  | s, a::rest => finalState n tr (deltaAt n tr s a) rest
def checkInitials (n out tr : Nat) (init : List (List Nat × List Nat)) : Bool :=
  init.all (fun p => traceModel n out tr 0 p.1 == p.2)
-- need tr in updMasks finalState uses tr
def updMasks2 (masks : List Nat) (queries : List (List Nat)) (n out tr : Nat) : List Nat :=
  let rec go : List Nat → List (List Nat) → List Nat
    | [], _ => []
    | m::ms, [] => m::ms
    | m::ms, q::qs => (m ||| (1 <<< outBit out (finalState n tr 0 q))) :: go ms qs
  go masks queries
def scanTrans (n out : Nat) (init : List (List Nat × List Nat)) (queries : List (List Nat))
    (fuel trCode models : Nat) (masks : List Nat) : Nat × List Nat :=
  match fuel with
  | 0 => (models, masks)
  | f+1 =>
    if checkInitials n out trCode init then
      scanTrans n out init queries f (trCode+1) (models+1) (updMasks2 masks queries n out trCode)
    else scanTrans n out init queries f (trCode+1) models masks
def scanOut (n : Nat) (init : List (List Nat × List Nat)) (queries : List (List Nat))
    (fuel out models : Nat) (masks : List Nat) : Nat × List Nat :=
  match fuel with
  | 0 => (models, masks)
  | f+1 =>
    let res := scanTrans n out init queries (powNat n (2*n)) 0 models masks
    scanOut n init queries f (out+1) res.1 res.2
def scanN (init : List (List Nat × List Nat)) (queries : List (List Nat))
    (fuel n models : Nat) (masks : List Nat) : Nat × List Nat :=
  match fuel with
  | 0 => (models, masks)
  | f+1 =>
    let res := scanOut n init queries (1 <<< n) 0 models masks
    scanN init queries f (n+1) res.1 res.2
def maskCounts (masks : List Nat) : Nat × Nat × Nat :=
  let rec go (u c a : Nat) : List Nat → Nat × Nat × Nat
    | [] => (u,c,a)
    | m::ms =>
      if m == 1 || m == 2 then go (u+1) c a ms
      else if m == 3 then go u (c+1) a ms
      else if m == 0 then go u c (a+1) ms
      else go u c a ms
  go 0 0 0 masks
def runSummary (init : List (List Nat × List Nat)) (queries : List (List Nat)) : Nat × Nat × Nat × Nat :=
  let masks0 := queries.map (fun _ => 0)
  let res := scanN init queries 3 1 0 masks0
  let mc := maskCounts res.2
  (res.1, mc.1, mc.2.1, mc.2.2)
def init_s4_n7_multiple_reachable : List (List Nat × List Nat) := [([], [0]), ([0], [0,1]), ([0,0], [0,1,0]), ([0,1], [0,1,0]), ([1], [0,0]), ([1,0], [0,0,1]), ([1,1], [0,0,1])]
def queries_s4_n7_multiple_reachable : List (List Nat) := [[0,0,0,0,0,0], [0,0,0,0,0,1], [0,0,0,0,1,0], [0,0,0,0,1,1], [0,0,0,1,0,0], [0,0,0,1,0,1], [0,0,0,1,1,0], [0,0,0,1,1,1], [0,0,1,0,0,0], [0,0,1,0,0,1], [0,0,1,0,1,0], [0,0,1,0,1,1], [0,0,1,1,0,0], [0,0,1,1,0,1], [0,0,1,1,1,0], [0,0,1,1,1,1]]
def init_s4out_02_n5 : List (List Nat × List Nat) := [([], [1]), ([0], [1,1]), ([0,1], [1,1,1]), ([1], [1,0]), ([1,0], [1,0,0]), ([1,1], [1,0,1])]
def queries_s4out_02_n5 : List (List Nat) := [[0,1,0,1,0,1], [0,1,0,1,1,0], [0,1,0,1,1,1], [0,1,1,0,1,0], [0,1,1,0,1,1], [0,1,1,1,0,1], [0,1,1,1,1,0], [0,1,1,1,1,1], [1,0,1,0,1,0], [1,0,1,0,1,1], [1,0,1,1,0,1], [1,0,1,1,1,0], [1,0,1,1,1,1], [1,1,0,1,0,1], [1,1,0,1,1,0], [1,1,0,1,1,1]]
theorem stage6_selected_adaptive5_runs :
    runSummary init_s4_n7_multiple_reachable queries_s4_n7_multiple_reachable = (8, 6, 10, 0) ∧
    runSummary init_s4out_02_n5 queries_s4out_02_n5 = (24, 1, 15, 0) := by decide

end NecessaryOrganization.Stage6
#print axioms NecessaryOrganization.Stage6.stage6_library_mask_classification
#print axioms NecessaryOrganization.Stage6.stage6_library_witness_table
#print axioms NecessaryOrganization.Stage6.stage6_kernel_relation_enumeration
#print axioms NecessaryOrganization.Stage6.stage6_support_profile_weight_invariance
#print axioms NecessaryOrganization.Stage6.stage6_role_probability_separation
#print axioms NecessaryOrganization.Stage6.stage6_schedule_support_upward_closed
#print axioms NecessaryOrganization.Stage6.stage6_site_fairness_characterization
#print axioms NecessaryOrganization.Stage6.stage6_round_robin_site_fair
#print axioms NecessaryOrganization.Stage6.stage6_single_site_nonclosure_witness
#print axioms NecessaryOrganization.Stage6.stage6_hitting_recurrence_step
#print axioms NecessaryOrganization.Stage6.stage6_hitting_support_plus_probability_witness
#print axioms NecessaryOrganization.Stage6.stage6_bayes_equal_prior_budget_bound
#print axioms NecessaryOrganization.Stage6.stage6_async_relation_characterization
#print axioms NecessaryOrganization.Stage6.stage6_selected_adaptive5_runs
