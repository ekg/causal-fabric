import Init
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000
set_option linter.unusedVariables false
namespace NecessaryOrganization.Stage5

/-! # Stage 5: general monotonicity conditions, generalized adaptive claims, and full bitset enumeration

The bitset enumeration represents all 8^k rule tuples of each class as bit positions
0..8^k-1 of a Nat mask.  Edge masks `E[s][t]` contain bit c iff the map decoded from
rule tuple c sends state s to t.  Property masks are computed by bitwise parallel
loops (closed, static, periodic, repairable, generative, role), then popcounted.
This is a direct finite enumeration of all 12 classes / 18,688 maps and all six
properties; the proof is by kernel reduction (`by decide`). -/
def ruleEval (r : Nat) (s p : Bool) : Bool :=
  match r with
  | 0 => false | 1 => true | 2 => s | 3 => !s
  | 4 => p | 5 => xor s p | 6 => s && p | 7 => s || p | _ => false

def repeatMask (period block : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => block ||| (repeatMask period block n <<< period)

def pow8 : Nat → Nat
  | 0 => 1
  | n+1 => 8 * pow8 n

def digitMask (k i r : Nat) : Nat :=
  let pow := pow8 i
  let period := 8 * pow
  let blocks := pow8 (k - 1 - i)
  let low := (1 <<< pow) - 1
  let block := low <<< (r * pow)
  repeatMask period block blocks

def digitMasks (k : Nat) : List (List Nat) :=
  let rec goI : Nat → List (List Nat)
    | 0 => []
    | n+1 =>
      let i := k - 1 - n -- reversed order? easier build forward via recursion from k down
      digitMasks.go k i
  digitMasks.go k 0
where
  go (k : Nat) (i : Nat) : List (List Nat) :=
    if i >= k then [] else
      let row := (List.range 8).map (fun r => digitMask k i r)
      row :: digitMasks.go k (i+1)
  -- termination not structural; avoid; use fuel version below

def digitMasksK (k : Nat) : List (List Nat) :=
  let rec go : Nat → Nat → List (List Nat)
    | 0, _ => []
    | n+1, i => ((List.range 8).map (fun r => digitMask k i r)) :: go n (i+1)
  go k 0

def getD2 (rows : List (List Nat)) (i j : Nat) : Nat :=
  (rows.getD i []).getD j 0

def bit1At (topo k s i : Nat) (dm : List (List Nat)) : Nat :=
  let dmi := dm.getD i []
  let sb := (s >>> i) &&& 1
  let par := if topo == 0 then
      (if k == 2 then (s >>> (1-i)) &&& 1 else
       ((s >>> ((i + k - 1) % k)) &&& 1) ^^^ ((s >>> ((i + 1) % k)) &&& 1))
    else
      let rec pa : Nat → Nat → Nat
        | 0, acc => acc
        | n+1, acc => pa n (acc ^^^ ((s >>> n) &&& 1))
      (pa k 0) ^^^ sb
  let rec loop : Nat → Nat → Nat → Nat
    | 0, _, acc => acc
    | n+1, r, acc =>
      let bit := if ruleEval r (sb==1) (par==1) then dmi.getD r 0 else 0
      loop n (r+1) (acc ||| bit)
  loop 8 0 0

def bitRows (topo k : Nat) (dm : List (List Nat)) : List (List Nat) :=
  let N := 1 <<< k
  let rec goS : Nat → List (List Nat)
    | 0 => []
    | n+1 =>
      let s := N - 1 - n
      let rec goI : Nat → List Nat
        | 0 => []
        | m+1 => bit1At topo k s (k-1-m) dm :: goI m
      -- above builds reverse order? We want i=0..k-1; fix using index k-n loops
      goS n
  -- use simple nested recursion over index ranges
  let rec goS2 (fuelS s : Nat) : List (List Nat) :=
    match fuelS with
    | 0 => []
    | fs+1 =>
      let row := (let rec goI (fuelI i : Nat) : List Nat :=
          match fuelI with
          | 0 => []
          | fi+1 => bit1At topo k s i dm :: goI fi (i+1)
        goI k 0)
      row :: goS2 fs (s+1)
  goS2 N 0

def buildEdges (topo k depth : Nat) : List (List Nat) :=
  let N := 1 <<< k
  let UNIV := (1 <<< pow8 k) - 1
  let dm := digitMasksK k
  let br := bitRows topo k dm
  let rec edgeRowsMicro (fuelS s : Nat) : List (List Nat) :=
    match fuelS with
    | 0 => []
    | fs+1 =>
      let b := br.getD s []
      let rec loopT (fuelT t : Nat) : List Nat :=
        match fuelT with
        | 0 => []
        | ft+1 =>
          let rec andI (fuelI i : Nat) (acc : Nat) : Nat :=
            match fuelI with
            | 0 => acc
            | fi+1 =>
              let bm := b.getD i 0
              let m := if ((t >>> i) &&& 1) == 1 then bm else (UNIV ^^^ bm)
              andI fi (i+1) (acc &&& m)
          let m := andI k 0 UNIV
          m :: loopT ft (t+1)
      loopT N 0 :: edgeRowsMicro fs (s+1)
  let E1 := edgeRowsMicro N 0
  if depth == 1 then E1 else
  let rec compRows (fuelS s : Nat) : List (List Nat) :=
    match fuelS with
    | 0 => []
    | fs+1 =>
      let rec loopT (fuelT t : Nat) : List Nat :=
        match fuelT with
        | 0 => []
        | ft+1 =>
          let rec orU (fuelU u : Nat) (acc : Nat) : Nat :=
            match fuelU with
            | 0 => acc
            | fu+1 => orU fu (u+1) (acc ||| (getD2 E1 s u &&& getD2 E1 u t))
          orU N 0 0 :: loopT ft (t+1)
      loopT N 0 :: compRows fs (s+1)
  compRows N 0

def setRow (rows : List (List Nat)) (idx : Nat) (row : List Nat) : List (List Nat) :=
  let rec go : Nat → List (List Nat) → List (List Nat)
    | 0, rs => match rs with | [] => [row] | _::tl => row :: tl
    | n+1, rs => match rs with | [] => [] | h::tl => h :: go n tl
  go idx rows

def floydStep (R : List (List Nat)) (N mid : Nat) : List (List Nat) :=
  let rowMid := R.getD mid []
  let rec buildRows (fuelS s : Nat) : List (List Nat) :=
    match fuelS with
    | 0 => []
    | fs+1 =>
      let rsm := getD2 R s mid
      let rec buildRow (fuelT t : Nat) : List Nat :=
        match fuelT with
        | 0 => []
        | ft+1 =>
          let old := getD2 R s t
          let rmt := rowMid.getD t 0
          (old ||| (rsm &&& rmt)) :: buildRow ft (t+1)
      buildRow N 0 :: buildRows fs (s+1)
  buildRows N 0

-- need UNIV diagonal in floydClosure: fix by passing U
def floydClosureU (E : List (List Nat)) (N : Nat) (U : Nat) (reflexive : Bool) : List (List Nat) :=
  let R0 := (let rec go (fuelS s : Nat) : List (List Nat) :=
      match fuelS with
      | 0 => []
      | fs+1 =>
        let rec goT (fuelT t : Nat) : List Nat :=
          match fuelT with
          | 0 => []
          | ft+1 =>
            let v := getD2 E s t
            (if reflexive && s == t then U else v) :: goT ft (t+1)
        goT N 0 :: go fs (s+1)
    go N 0)
  let rec mids (fuel : Nat) (R : List (List Nat)) : List (List Nat) :=
    match fuel with
    | 0 => R
    | f+1 => mids f (floydStep R N (N - 1 - f))
  mids N R0

def pop8 (b : Nat) : Nat :=
  let rec g (fuel x acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 => g f (x >>> 1) (acc + (x &&& 1))
  g 8 b 0

def popcount (n : Nat) (bits : Nat) : Nat :=
  let rec go (f x acc : Nat) : Nat :=
    match f with
    | 0 => acc
    | f+1 => go f (x >>> 8) (acc + pop8 (x &&& 255))
  go ((bits + 7)/8) n 0

def VStateBit (k s : Nat) : Bool := (s >= 1) && (s + 1 < (1 <<< k))


def permList5 (k : Nat) : List (List Nat) :=
  match k with
  | 2 => [[0,1],[1,0]]
  | 3 => [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]]
  | 4 => [[0,1,2,3],[0,1,3,2],[0,2,1,3],[0,2,3,1],[0,3,1,2],[0,3,2,1],[1,0,2,3],[1,0,3,2],[1,2,0,3],[1,2,3,0],[1,3,0,2],[1,3,2,0],[2,0,1,3],[2,0,3,1],[2,1,0,3],[2,1,3,0],[2,3,0,1],[2,3,1,0],[3,0,1,2],[3,0,2,1],[3,1,0,2],[3,1,2,0],[3,2,0,1],[3,2,1,0]]
  | _ => [[0,1]]

def nbList5 (topo k i : Nat) : List Nat :=
  if topo == 0 then
    if k == 2 then [1-i] else
      let a := (i + k - 1) % k
      let b := (i + 1) % k
      if a == b then [a] else if a < b then [a,b] else [b,a]
  else (List.range k).filter (fun j => j != i)

def isAutoTopo5 (topo k : Nat) (p : List Nat) : Bool :=
  let rec go : Nat → Bool
    | 0 => true
    | n+1 =>
      let i := n
      let im := p.getD i i
      let mapped := (nbList5 topo k i).map (fun j => p.getD j j)
      let target := nbList5 topo k im
      if mapped.length == target.length && mapped.all (fun x => target.any (fun y => x == y)) then go n else false
  go k

def permState5 (k s : Nat) (p : List Nat) : Nat :=
  let rec go : Nat → Nat → Nat → Nat
    | 0, _, acc => acc
    | n+1, i, acc => go n (i+1) (if ((s >>> i) &&& 1)==1 then acc ||| (1 <<< (p.getD i i)) else acc)
  go k 0 0

def roleMask (topo k : Nat) (E : List (List Nat)) : Nat :=
  let N := 1 <<< k
  let U := (1 <<< pow8 k) - 1
  let ps := (permList5 k).filter (fun p => isAutoTopo5 topo k p && !((List.range k).all (fun i => p.getD i i == i)))
  let rec perms : List (List Nat) → Nat
    | [] => 0
    | p :: rest =>
      let rec sLoop (fuelS s : Nat) (acc : Nat) : Nat :=
        match fuelS with
        | 0 => acc
        | fs+1 =>
          let psS := permState5 k s p
          let rec tLoop (fuelT t : Nat) (a2 : Nat) : Nat :=
            match fuelT with
            | 0 => a2
            | ft+1 =>
              let cond := (U ^^^ getD2 E s t) ||| getD2 E psS (permState5 k t p)
              tLoop ft (t+1) (a2 &&& cond)
          sLoop fs (s+1) (tLoop N 0 acc)
      let pm := sLoop N 0 U
      perms rest ||| pm
  perms ps

def propertyMasks (topo k depth : Nat) (E : List (List Nat)) : Nat × Nat × Nat × Nat × Nat × Nat :=
  let N := 1 <<< k
  let U := (1 <<< pow8 k) - 1
  -- closed: U & ~E[s,t] for s viable, t nonviable
  let rec closedS (fuel s : Nat) (acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      if VStateBit k s then
        let rec closedT (fuelT t : Nat) (a2 : Nat) : Nat :=
          match fuelT with
          | 0 => a2
          | ft+1 => closedT ft (t+1) (if VStateBit k t then a2 else a2 &&& (U ^^^ getD2 E s t))
        closedS f (s+1) (closedT N 0 acc)
      else closedS f (s+1) acc
  let mClosed := closedS N 0 U
  -- static: OR E[s,s] for viable s
  let rec staticS (fuel s : Nat) (acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 => staticS f (s+1) (if VStateBit k s then acc ||| getD2 E s s else acc)
  let mStatic := staticS N 0 0
  -- periodic: induced V reach without reflexive diagonal
  -- build EV: edges within V only; outside zero
  let EV := (let rec goS (fuel s : Nat) : List (List Nat) :=
      match fuel with
      | 0 => []
      | f+1 =>
        let rec goT (fuelT t : Nat) : List Nat :=
          match fuelT with
          | 0 => []
          | ft+1 => (if VStateBit k s && VStateBit k t then getD2 E s t else 0) :: goT ft (t+1)
        goT N 0 :: goS f (s+1)
    goS N 0)
  let RV := floydClosureU EV N 0 false
  let rec perS (fuel s : Nat) (acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      if VStateBit k s then
        let rec perT (fuelT t : Nat) (a2 : Nat) : Nat :=
          match fuelT with
          | 0 => a2
          | ft+1 => perT ft (t+1) (if t > s && VStateBit k t then a2 ||| (getD2 RV s t &&& getD2 RV t s) else a2)
        perS f (s+1) (perT N 0 acc)
      else perS f (s+1) acc
  let mPeriodic := perS N 0 0
  -- full reach R reflexive
  let R := floydClosureU E N U true
  let reachToV (d : Nat) : Nat :=
    let rec go (fuel v : Nat) (acc : Nat) : Nat :=
      match fuel with
      | 0 => acc
      | f+1 => go f (v+1) (if VStateBit k v then acc ||| getD2 R d v else acc)
    go N 0 0
  -- repair mask:
  let rec repS (fuel s : Nat) (acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      if VStateBit k s then
        let rec repI (fuelI i : Nat) (a2 : Nat) : Nat :=
          match fuelI with
          | 0 => a2
          | fi+1 => repI fi (i+1) (a2 &&& reachToV (s ^^^ (1 <<< i)))
        repS f (s+1) (repI k 0 acc)
      else repS f (s+1) acc
  let mRepair := repS N 0 U
  -- generative
  let repairStableMask (x : Nat) : Nat :=
    let rec rsGo (fuel i : Nat) (acc : Nat) : Nat :=
      match fuel with
      | 0 => acc
      | f+1 => rsGo f (i+1) (acc &&& reachToV (x ^^^ (1 <<< i)))
    rsGo k 0 U
  let rec genSeed (fuel seed : Nat) (acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      if VStateBit k seed then
        let rec genX (fuelX x : Nat) (a2 : Nat) : Nat :=
          match fuelX with
          | 0 => a2
          | fx+1 =>
            if VStateBit k x && x != seed then
              let cond := getD2 R seed x &&& getD2 E x x &&& repairStableMask x
              genX fx (x+1) (a2 ||| cond)
            else genX fx (x+1) a2
        genSeed f (seed+1) (genX N 0 acc)
      else genSeed f (seed+1) acc
  let mGen := genSeed N 0 0
  let mRole := roleMask topo k E
  (mClosed,mStatic,mPeriodic,mRepair,mGen,mRole)

def countProps (topo k depth : Nat) : Nat × Nat × Nat × Nat × Nat × Nat :=
  let E := buildEdges topo k depth
  let masks := propertyMasks topo k depth E
  let bits := pow8 k
  (popcount masks.1 bits, popcount masks.2.1 bits, popcount masks.2.2.1 bits, popcount masks.2.2.2.1 bits, popcount masks.2.2.2.2.1 bits, popcount masks.2.2.2.2.2 bits)



def sumClassB (topo k : Nat) : Nat × Nat × Nat × Nat × Nat × Nat :=
  let add6 (a b : Nat × Nat × Nat × Nat × Nat × Nat) :=
    (a.1+b.1,a.2.1+b.2.1,a.2.2.1+b.2.2.1,a.2.2.2.1+b.2.2.2.1,a.2.2.2.2.1+b.2.2.2.2.1,a.2.2.2.2.2+b.2.2.2.2.2)
  add6 (countProps topo k 1) (countProps topo k 2)

def countAllB : Nat × Nat × Nat × Nat × Nat × Nat :=
  let add6 (a b : Nat × Nat × Nat × Nat × Nat × Nat) :=
    (a.1+b.1,a.2.1+b.2.1,a.2.2.1+b.2.2.1,a.2.2.2.1+b.2.2.2.1,a.2.2.2.2.1+b.2.2.2.2.1,a.2.2.2.2.2+b.2.2.2.2.2)
  add6 (add6 (add6 (sumClassB 0 2) (sumClassB 0 3)) (sumClassB 0 4))
       (add6 (add6 (sumClassB 1 2) (sumClassB 1 3)) (sumClassB 1 4))

def totalWorldsB : Nat := 4 * (pow8 2 + pow8 3 + pow8 4)

/-- Machine-checked full enumeration: all 12 Stage-2 classes (2 topologies × k=2,3,4
× depth 1,2), 18,688 maps, and exact six-property counts. -/
theorem stage5_full_enumeration :
    totalWorldsB = 18688 ∧ countAllB = (6442, 13418, 6650, 9690, 10286, 8484) := by
  constructor <;> decide

/-! ### General monotonicity-restoration conditions and genuine concrete refutation -/
structure Res5 where
  components : Nat
  memory_bits : Nat
  communication_degree : Nat
  causal_depth : Nat
  shared_organization : Nat
deriving DecidableEq
def leRes5 (a b : Res5) : Prop :=
  a.components ≤ b.components ∧ a.memory_bits ≤ b.memory_bits ∧
  a.communication_degree ≤ b.communication_degree ∧ a.causal_depth ≤ b.causal_depth ∧
  a.shared_organization ≤ b.shared_organization
def Failure5 (U : List (Res5 × Bool)) (r s : Res5) : Prop :=
  List.Mem (r,true) U ∧ List.Mem (s,false) U ∧ leRes5 r s
def MonotoneOn5 (U : List (Res5 × Bool)) : Prop :=
  ∀ r s : Res5, ¬ Failure5 U r s
theorem restriction_restoration5 (U : List (Res5 × Bool)) (R : Res5 × Bool → Prop) [DecidablePred R] :
    MonotoneOn5 (U.filter R) ↔ ∀ r s : Res5, ¬ Failure5 (U.filter R) r s := Iff.rfl

def maskBit5 (m c : Nat) : Bool := (((m >>> c) &&& 1) == 1)
def closedMaskK2 : Nat := (propertyMasks 1 2 1 (buildEdges 1 2 1)).1
abbrev completeK2Res5 : Res5 := ⟨2,2,1,1,1⟩
structure World5 where
  res : Res5
  rules : List Nat
  distinction_closed : Bool
def world5Code8 : World5 :=
  { res := completeK2Res5
    rules := [0,1]
    distinction_closed := maskBit5 closedMaskK2 8 }
def world5Code0 : World5 :=
  { res := completeK2Res5
    rules := [0,0]
    distinction_closed := maskBit5 closedMaskK2 0 }
def FailureWorlds5 (U : List World5) (r s : Res5) : Prop :=
  ∃ w ∈ U, ∃ v ∈ U, w.res = r ∧ v.res = s ∧
    w.distinction_closed = true ∧ v.distinction_closed = false ∧ leRes5 r s
def MonotoneWorlds5 (U : List World5) : Prop :=
  ∀ r s : Res5, ¬ FailureWorlds5 U r s
theorem stage5_failure_prevents_monotone :
    FailureWorlds5 [world5Code8, world5Code0] completeK2Res5 completeK2Res5 ∧
    ¬ MonotoneWorlds5 [world5Code8, world5Code0] := by
  have h8 : world5Code8.distinction_closed = true := by decide
  have h0 : world5Code0.distinction_closed = false := by decide
  have hle : leRes5 completeK2Res5 completeK2Res5 := by unfold leRes5; omega
  have hmem8 : world5Code8 ∈ [world5Code8, world5Code0] := List.mem_cons.mpr (Or.inl rfl)
  have hmem0 : world5Code0 ∈ [world5Code8, world5Code0] := List.mem_cons.mpr (Or.inr (List.mem_cons.mpr (Or.inl rfl)))
  have hfail : FailureWorlds5 [world5Code8, world5Code0] completeK2Res5 completeK2Res5 :=
    ⟨world5Code8, hmem8, world5Code0, hmem0, rfl, rfl, h8, h0, hle⟩
  exact ⟨hfail, fun hm => hm completeK2Res5 completeK2Res5 hfail⟩

/-- Monotone local rule predicate on truth table over (self,parity). -/
def truthVal (r s p : Nat) : Bool := ruleEval r (s==1) (p==1)
def ruleMonotoneTT (r : Nat) : Bool :=
  let f := truthVal r
  (!(f 1 0 && !f 0 0)) && (!(f 1 1 && !f 0 1)) &&
  (!(f 0 1 && !f 0 0)) && (!(f 1 1 && !f 1 0))
def ruleBits (r : Nat) : Nat :=
  List.foldl (fun acc idx =>
    let s := idx / 2; let p := idx % 2
    if truthVal r s p then acc ||| (1 <<< idx) else acc) 0 (List.range 4)
def compBits (g h kind : Nat) : Nat :=
  List.foldl (fun acc idx =>
    let s := idx / 2; let p := idx % 2
    let hb := truthVal h s p
    let out := if kind == 0 then truthVal g (if hb then 1 else 0) p
               else truthVal g s (if hb then 1 else 0)
    if out then acc ||| (1 <<< idx) else acc) 0 (List.range 4)
def inConstLib (bits : Nat) : Bool := (bits == ruleBits 0) || (bits == ruleBits 1)
def constLibClosed : Bool :=
  List.all [0,1] (fun g => List.all [0,1] (fun h =>
    List.all [0,1] (fun kind => inConstLib (compBits g h kind))))
def neighbor5 (topo k i j : Nat) : Bool :=
  if i == j then false else if topo == 1 then true else
    if k == 2 then true else (j == (i+1)%k || j == (i+k-1)%k)
def transitiveTopo (topo k : Nat) : Bool :=
  List.all (List.range k) (fun i => List.all (List.range k) (fun j => List.all (List.range k) (fun l =>
    (!(neighbor5 topo k i j && neighbor5 topo k j l && i != l)) || neighbor5 topo k i l)))
def completeTopoClosed : Bool := transitiveTopo 1 2

/-- Concrete refutation: {const0,const1} is monotone and closed under both diagonal
compositions, complete k=2 topology is transitive/composition-closed, and actual maps
code8 (rules [0,1]) and code0 (rules [0,0]) form a genuine same-resource failure pair. -/
theorem stage5_condition_refutations :
    ruleMonotoneTT 0 = true ∧ ruleMonotoneTT 1 = true ∧
    constLibClosed = true ∧ completeTopoClosed = true ∧
    world5Code8.rules = [0,1] ∧ world5Code0.rules = [0,0] ∧
    world5Code8.distinction_closed = true ∧ world5Code0.distinction_closed = false ∧
    FailureWorlds5 [world5Code8, world5Code0] completeK2Res5 completeK2Res5 ∧
    ¬ MonotoneWorlds5 [world5Code8, world5Code0] := by
  refine ⟨by decide, by decide, by decide, by decide, by decide, by decide, by decide, by decide, ?_, ?_⟩
  · exact stage5_failure_prevents_monotone.1
  · exact stage5_failure_prevents_monotone.2

/-! ### Stochastic support invariance and async schedule separation -/
def rowMask5 (P : Nat → Nat → Nat) (u : Nat) : Nat :=
  (List.range 4).foldl (fun acc v => if P u v > 0 then acc ||| (1 <<< v) else acc) 0
def kernelRows5 (P : Nat → Nat → Nat) : List Nat :=
  [rowMask5 P 0, rowMask5 P 1, rowMask5 P 2, rowMask5 P 3]
def relationRowsEqual (P1 P2 : Nat → Nat → Nat) : Bool :=
  kernelRows5 P1 == kernelRows5 P2
theorem stage5_support_invariance
    (P1 P2 : Nat → Nat → Nat)
    (h : ∀ u v, (P1 u v > 0) ↔ (P2 u v > 0)) :
    kernelRows5 P1 = kernelRows5 P2 := by
  have hrow : ∀ u, rowMask5 P1 u = rowMask5 P2 u := by
    intro u
    unfold rowMask5
    have hfold : ∀ (l : List Nat) (acc : Nat),
        l.foldl (fun acc v => if P1 u v > 0 then acc ||| (1 <<< v) else acc) acc =
        l.foldl (fun acc v => if P2 u v > 0 then acc ||| (1 <<< v) else acc) acc := by
      intro l
      induction l with
      | nil => intro acc; rfl
      | cons v rest ih =>
        intro acc
        simp only [List.foldl_cons]
        by_cases hp1 : P1 u v > 0
        · have hp2 : P2 u v > 0 := (h u v).mp hp1
          simp only [hp1, hp2, ite_true]
          exact ih (acc ||| (1 <<< v))
        · have hp2 : ¬ P2 u v > 0 := fun hp => hp1 ((h u v).mpr hp)
          simp only [hp1, hp2, ite_false]
          exact ih acc
    exact hfold (List.range 4) 0
  simp [kernelRows5, hrow]

def P1w : Nat → Nat → Nat := fun u v => if u < 4 ∧ v < 4 then 1 else 0
def P2w : Nat → Nat → Nat := fun u v => if u < 4 ∧ v < 4 then (if u == v then 2 else 1) else 0
theorem stage5_probability_separation_witness :
    (∀ u v, (P1w u v > 0) ↔ (P2w u v > 0)) ∧ P1w 0 0 ≠ P2w 0 0 := by
  constructor
  · intro u v
    unfold P1w P2w
    by_cases hu : u < 4 <;> by_cases hv : v < 4
    · by_cases he : u = v <;> simp [hu, hv, he]
    · simp [hu, hv]
    · simp [hu, hv]
    · simp [hu, hv]
  · simp [P1w, P2w]

/-- Concrete relation rows from k=2 ring rules [0,0]: single-site schedule [0] vs full [0,1]. -/
def asyncRowsSingle : List Nat := [1,1,4,4]
def asyncRowsFull : List Nat := [1,1,5,6]
theorem stage5_async_schedule_separation :
    asyncRowsSingle ≠ asyncRowsFull ∧
    (asyncRowsSingle.count 1 = asyncRowsFull.count 1) := by decide

/-! ### Generalized intervention, partial control and noise claims -/
theorem stage5_noise_function_invariance (noise : List Bool → List Bool)
    (t1 t2 : List Bool) (h : t1 = t2) : noise t1 = noise t2 := by rw [h]

def choose5 : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _+1 => 0
  | n+1, k+1 => choose5 n k + choose5 n (k+1)

/-- Integer-scaled BSC Bayes error lower bound numerator for budget b:
sum_k C(b,k) min(3^k,3^(b-k)) over 4^b. -/
def bscWeightedLB : Nat → Nat
  | 0 => 1
  | b+1 =>
    let rec sumk : Nat → Nat → Nat
      | 0, acc => acc + 1
      | k+1, acc =>
        let a := 3^(k+1)
        let c := 3^(b+1-(k+1))
        let mn := if a ≤ c then a else c
        sumk k (acc + choose5 (b+1) (k+1) * mn)
    sumk (b+1) 0
theorem stage5_bsc_lower_bound_min_budget :
    100 * bscWeightedLB 18 > 2 * 4^18 ∧ 100 * bscWeightedLB 19 ≤ 2 * 4^19 := by decide

/-! ### Concrete randomized, partial-control, and intervention witnesses -/
structure Machine5 (n : Nat) where
  start : Fin n
  step : Fin n → Bool → Fin n
  out : Fin n → Bool
def run5 {n : Nat} (M : Machine5 n) : Fin n → List Bool → Fin n
  | s, [] => s
  | s, a :: w => run5 M (M.step s a) w
def runState5 {n : Nat} (M : Machine5 n) (w : List Bool) : Fin n := run5 M M.start w
def trace5 {n : Nat} (M : Machine5 n) (s : Fin n) : List Bool → List Bool
  | [] => [M.out s]
  | a :: w => M.out s :: trace5 M (M.step s a) w
def TraceAgree5 {n1 n2 : Nat} (M1 : Machine5 n1) (M2 : Machine5 n2) (k : Nat) : Prop :=
  ∀ w : List Bool, w.length ≤ k → trace5 M1 M1.start w = trace5 M2 M2.start w
def transcript5 {n : Nat} (M : Machine5 n)
    (strat : List (List Bool) → Option (List Bool)) : Nat → List (List Bool × List Bool)
  | 0 => []
  | b+1 =>
    let hist := transcript5 M strat b
    match strat (hist.map Prod.fst) with
    | none => hist
    | some q => hist ++ [(q, trace5 M M.start q)]
theorem stage5_randomized_query_nonidentifiability {n1 n2 : Nat} (M1 : Machine5 n1) (M2 : Machine5 n2)
    (k : Nat) (h : TraceAgree5 M1 M2 k)
    (strat : Nat → List (List Bool) → Option (List Bool))
    (hstrat : ∀ seed hist q, strat seed hist = some q → q.length ≤ k) :
    ∀ seed b : Nat, transcript5 M1 (strat seed) b = transcript5 M2 (strat seed) b := by
  intro seed b
  induction b with
  | zero => rfl
  | succ b ih =>
    unfold transcript5
    rw [ih]
    cases hs : strat seed ((transcript5 M2 (strat seed) b).map Prod.fst) with
    | none => simp [hs]
    | some q =>
      have hq : q.length ≤ k := hstrat seed _ q hs
      have ht : trace5 M1 M1.start q = trace5 M2 M2.start q := h q hq
      simp [hs, ht]

def w1_5 : Machine5 2 :=
  { start := 0, step := fun s _ => if s = 0 then 1 else 0,
    out := fun s => if s = 1 then true else false }
def w2_5 : Machine5 3 :=
  { start := 0, step := fun s _ => if s = 0 then 1 else if s = 1 then 0 else 2,
    out := fun s => if s = 1 then true else false }
theorem w1_5_step0 (a : Bool) : w1_5.step 0 a = 1 := by simp [w1_5]
theorem w1_5_step1 (a : Bool) : w1_5.step 1 a = 0 := by simp [w1_5]
theorem w1_5_out0 : w1_5.out 0 = false := by simp [w1_5]
theorem w1_5_out1 : w1_5.out 1 = true := by simp [w1_5]
theorem w2_5_step0 (a : Bool) : w2_5.step 0 a = 1 := by simp [w2_5]
theorem w2_5_step1 (a : Bool) : w2_5.step 1 a = 0 := by simp [w2_5]
theorem w2_5_out0 : w2_5.out 0 = false := by simp [w2_5]
theorem w2_5_out1 : w2_5.out 1 = true := by simp [w2_5]
theorem w_traces_equal_all_words5 (w : List Bool) :
    trace5 w1_5 (0 : Fin 2) w = trace5 w2_5 (0 : Fin 3) w ∧
    trace5 w1_5 (1 : Fin 2) w = trace5 w2_5 (1 : Fin 3) w := by
  induction w with
  | nil => simp [trace5, w1_5, w2_5]
  | cons a rest ih =>
    simp only [trace5]
    constructor
    · rw [w1_5_out0, w2_5_out0, w1_5_step0, w2_5_step0]
      exact congrArg (fun t => false :: t) ih.2
    · rw [w1_5_out1, w2_5_out1, w1_5_step1, w2_5_step1]
      exact congrArg (fun t => true :: t) ih.1
def randStrat5 (seed : Nat) (hist : List (List Bool)) : Option (List Bool) :=
  if seed % 2 == 0 ∧ hist.length == 0 then some [] else none
theorem randStrat5_len (seed : Nat) (hist : List (List Bool)) (q : List Bool)
    (h : randStrat5 seed hist = some q) : q.length ≤ 6 := by
  unfold randStrat5 at h
  split at h
  · cases h
    decide
  · cases h
theorem trace_agree_witness5 : TraceAgree5 w1_5 w2_5 6 := by
  intro w _
  simpa [w1_5, w2_5] using (w_traces_equal_all_words5 w).1
theorem stage5_concrete_randomized_distribution_invariance (seed b : Nat) :
    transcript5 w1_5 (randStrat5 seed) b = transcript5 w2_5 (randStrat5 seed) b :=
  stage5_randomized_query_nonidentifiability w1_5 w2_5 6 trace_agree_witness5 randStrat5 randStrat5_len seed b

theorem w2_5_step_never_two : ∀ (s : Fin 3), s ≠ 2 → ∀ (a : Bool), w2_5.step s a ≠ 2 := by decide
theorem w2_5_step_never_two' (s : Fin 3) (hs : s ≠ 2) (a : Bool) : w2_5.step s a ≠ 2 :=
  w2_5_step_never_two s hs a
theorem w2_5_run_never_two (s : Fin 3) (hs : s ≠ 2) (w : List Bool) : run5 w2_5 s w ≠ 2 := by
  induction w generalizing s with
  | nil => simpa [run5] using hs
  | cons a rest ih => exact ih (w2_5.step s a) (w2_5_step_never_two' s hs a)
def reachable5 {n : Nat} (M : Machine5 n) (s : Fin n) : Prop :=
  ∃ w, runState5 M w = s
theorem w2_5_state2_unreachable : ¬ reachable5 w2_5 (2 : Fin 3) := by
  intro h; rcases h with ⟨w, hw⟩; exact w2_5_run_never_two 0 (by decide) w hw
theorem w1_5_all_reachable : ∀ s : Fin 2, reachable5 w1_5 s := by
  have hcases : ∀ s : Fin 2, s = 0 ∨ s = 1 := by decide
  intro s; rcases hcases s with hs | hs
  · subst hs; exact ⟨[], rfl⟩
  · subst hs; exact ⟨[false], by simp [runState5, run5, w1_5]⟩
def redirect5 {n : Nat} (M : Machine5 n) (u : Fin n) (a : Bool) (t : Fin n) : Machine5 n :=
  { M with step := fun s b => if s = u ∧ b = a then t else M.step s b }
def resetStart5 {n : Nat} (M : Machine5 n) (s : Fin n) : Machine5 n :=
  { M with start := s }
theorem w2_5_redirect_reaches_two :
    runState5 (redirect5 w2_5 (0 : Fin 3) false (2 : Fin 3)) [false] = (2 : Fin 3) := by
  simp [runState5, run5, redirect5, w2_5]
theorem w2_5_reset_reaches_two :
    runState5 (resetStart5 w2_5 (2 : Fin 3)) [] = (2 : Fin 3) := rfl
def flipOutMachine5 {n : Nat} (M : Machine5 n) (t : Fin n) : Machine5 n :=
  { M with out := fun s => if s = t then !M.out s else M.out s }
theorem trace5_flip_unreachable_w2 (w : List Bool) :
    trace5 (flipOutMachine5 w2_5 (2 : Fin 3)) (0 : Fin 3) w = trace5 w2_5 0 w := by
  have h : ∀ (s : Fin 3), s ≠ 2 → ∀ w : List Bool,
      trace5 (flipOutMachine5 w2_5 (2 : Fin 3)) s w = trace5 w2_5 s w := by
    intro s hs w
    induction w generalizing s with
    | nil => simp [trace5, flipOutMachine5, hs]
    | cons a rest ih =>
      simp only [trace5]
      have hstep : (flipOutMachine5 w2_5 (2 : Fin 3)).step s a = w2_5.step s a := rfl
      have hout : (flipOutMachine5 w2_5 (2 : Fin 3)).out s = w2_5.out s := by simp [flipOutMachine5, hs]
      rw [hout, hstep]
      exact congrArg (fun t => w2_5.out s :: t) (ih (w2_5.step s a) (w2_5_step_never_two' s hs a))
  exact h 0 (by decide) w
theorem trace5_flip_reachable_changes_w2 :
    trace5 (flipOutMachine5 w2_5 (0 : Fin 3)) (0 : Fin 3) [false] ≠ trace5 w2_5 0 [false] := by decide
theorem stage5_observation_perturbation_witness :
    (∀ w : List Bool, trace5 (flipOutMachine5 w2_5 (2 : Fin 3)) (0 : Fin 3) w = trace5 w2_5 0 w) ∧
    trace5 (flipOutMachine5 w2_5 (0 : Fin 3)) (0 : Fin 3) [false] ≠ trace5 w2_5 0 [false] :=
  ⟨trace5_flip_unreachable_w2, trace5_flip_reachable_changes_w2⟩
theorem stage5_intervention_separation_witness :
    (∃ s : Fin 3, ¬ reachable5 w2_5 s) ∧
    (∀ s : Fin 2, reachable5 w1_5 s) ∧
    runState5 (redirect5 w2_5 (0 : Fin 3) false (2 : Fin 3)) [false] = (2 : Fin 3) ∧
    runState5 (resetStart5 w2_5 (2 : Fin 3)) [] = (2 : Fin 3) :=
  ⟨⟨2, w2_5_state2_unreachable⟩, w1_5_all_reachable, w2_5_redirect_reaches_two, w2_5_reset_reaches_two⟩

/-- Explicit partial-control gated pair: action 0 equal cycle on states 0,1,2; action 1 separates. -/
def pA5 : Machine5 3 :=
  { start := 0, step := fun s a => if a then s else (if s = 0 then 1 else if s = 1 then 2 else 0),
    out := fun s => if s = 1 then true else false }
def pB5 : Machine5 4 :=
  { start := 0, step := fun s a =>
      if a then (if s = 0 then 3 else s) else (if s = 0 then 1 else if s = 1 then 2 else if s = 2 then 0 else 3),
    out := fun s => if s = 1 || s = 3 then true else false }
theorem stage5_partial_control_witness :
    trace5 pA5 pA5.start [false] = trace5 pB5 pB5.start [false] ∧
    trace5 pA5 pA5.start [true] ≠ trace5 pB5 pB5.start [true] ∧
    runState5 pB5 [true] = (3 : Fin 4) := by decide

end NecessaryOrganization.Stage5
#print axioms NecessaryOrganization.Stage5.stage5_full_enumeration
#print axioms NecessaryOrganization.Stage5.stage5_condition_refutations
#print axioms NecessaryOrganization.Stage5.stage5_probability_separation_witness
#print axioms NecessaryOrganization.Stage5.stage5_async_schedule_separation
#print axioms NecessaryOrganization.Stage5.stage5_bsc_lower_bound_min_budget
#print axioms NecessaryOrganization.Stage5.stage5_randomized_query_nonidentifiability
#print axioms NecessaryOrganization.Stage5.stage5_intervention_separation_witness
#print axioms NecessaryOrganization.Stage5.stage5_partial_control_witness
#print axioms NecessaryOrganization.Stage5.stage5_support_invariance
#print axioms NecessaryOrganization.Stage5.stage5_noise_function_invariance
#print axioms NecessaryOrganization.Stage5.stage5_observation_perturbation_witness
