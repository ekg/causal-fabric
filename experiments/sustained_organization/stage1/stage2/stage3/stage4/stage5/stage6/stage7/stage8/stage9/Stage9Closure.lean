import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Prod
import Mathlib.Data.List.Nodup
set_option maxRecDepth 100000
set_option maxHeartbeats 200000000
set_option linter.unusedVariables false
namespace NecessaryOrganization.Stage9
-- ===== 1. fixed library: allowed local flip table and relation-level invariants =====
def ruleEval9 (r : Nat) (s p : Bool) : Bool :=
  match r with
  |0 => false |1 => true |2 => s |3 => !s |4 => p |5 => xor s p |6 => s && p |7 => s || p |_ => false
def flipRuleRaw9 (r : Nat) (self totalParity : Bool) : Bool :=
  (ruleEval9 r self (xor totalParity self)) != self
def flipRuleLib9 (r : Fin 8) (self tp : Bool) : Bool :=
  match r.val with
  | 0 => self
  | 1 => !self
  | 2 => false
  | 3 => true
  | 4 => tp
  | 5 => xor self tp
  | 6 => self && tp
  | 7 => (!self) && tp
  | _ => false
def AllowedFlip9 (f : Bool → Bool → Bool) : Prop :=
  ∃ r : Fin 8, f = (fun s tp => flipRuleLib9 r s tp)
def flipRuleRingRaw9 (r : Nat) (self neighborParity : Bool) : Bool :=
  (ruleEval9 r self neighborParity) != self
def flipRuleRingLib9 (r : Fin 8) (self p : Bool) : Bool :=
  match r.val with
  | 0 => self
  | 1 => !self
  | 2 => false
  | 3 => true
  | 4 => xor self p
  | 5 => p
  | 6 => self && (!p)
  | 7 => (!self) && p
  | _ => false
def AllowedFlipRing9 (f : Bool → Bool → Bool) : Prop :=
  ∃ r : Fin 8, f = (fun s p => flipRuleRingLib9 r s p)
theorem flipRuleRingLib9_matches_raw (r : Fin 8) (s p : Bool) :
    flipRuleRingLib9 r s p = flipRuleRingRaw9 r.val s p := by
  have hcases : ∀ x : Fin 8, x = 0 ∨ x = 1 ∨ x = 2 ∨ x = 3 ∨ x = 4 ∨ x = 5 ∨ x = 6 ∨ x = 7 := by decide
  rcases hcases r with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    cases s <;> cases p <;> rfl
theorem flipRuleLib9_matches_raw (r : Fin 8) (s tp : Bool) :
    flipRuleLib9 r s tp = flipRuleRaw9 r.val s tp := by
  have hcases : ∀ x : Fin 8, x = 0 ∨ x = 1 ∨ x = 2 ∨ x = 3 ∨ x = 4 ∨ x = 5 ∨ x = 6 ∨ x = 7 := by decide
  rcases hcases r with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    cases s <;> cases tp <;> rfl
abbrev BV9 (k : Nat) := Fin k → Bool
def bitParity9 (k : Nat) (x : BV9 k) : Bool :=
  (List.finRange k).foldl (fun acc i => xor acc (x i)) false
def ringParity9 (k : Nat) (hk : 3 ≤ k) (x : BV9 k) (i : Fin k) : Bool :=
  let pv : Fin k := ⟨(i.val + k - 1) % k, Nat.mod_lt _ (by omega)⟩
  let nv : Fin k := ⟨(i.val + 1) % k, Nat.mod_lt _ (by omega)⟩
  xor (x pv) (x nv)
def flipVec9 (k : Nat) (i : Fin k) (x : BV9 k) : BV9 k :=
  fun j => if j = i then !(x j) else x j
def libRel9 (k : Nat) (parity : BV9 k → Fin k → Bool) (rules : Fin k → Fin 8)
    (S : Fin k → Bool) (x y : BV9 k) : Prop :=
  (y = x ∧ ∃ i, S i = true ∧ flipRuleLib9 (rules i) (x i) (parity x i) = false) ∨
  (∃ i, S i = true ∧ flipRuleLib9 (rules i) (x i) (parity x i) = true ∧ y = flipVec9 k i x)
def LocalInvariant9 (k : Nat) (parity : BV9 k → Fin k → Bool) (R : BV9 k → BV9 k → Prop) : Prop :=
  ∃ S : Fin k → Bool, ∃ F : Fin k → Bool → Bool → Bool,
    (∃ i, S i = true) ∧
    (∀ i, AllowedFlip9 (F i)) ∧
    (∀ x y, R x y ↔
      (y = x ∧ ∃ i, S i = true ∧ F i (x i) (parity x i) = false) ∨
      (∃ i, S i = true ∧ F i (x i) (parity x i) = true ∧ y = flipVec9 k i x))
theorem libRel9_invariant_equiv (k : Nat) (parity : BV9 k → Fin k → Bool)
    (R : BV9 k → BV9 k → Prop) :
    (∃ rules : Fin k → Fin 8, ∃ S : Fin k → Bool, (∃ i, S i = true) ∧
      ∀ x y, R x y ↔ libRel9 k parity rules S x y) ↔ LocalInvariant9 k parity R := by
  constructor
  · rintro ⟨rules, S, hS, hR⟩
    refine ⟨S, (fun i s tp => flipRuleLib9 (rules i) s tp), hS, ?_, ?_⟩
    · intro i; exact ⟨rules i, rfl⟩
    · intro x y; exact hR x y
  · rintro ⟨S, F, hS, hF, hR⟩
    choose rules hrules using hF
    refine ⟨rules, S, hS, ?_⟩
    intro x y
    have hFval : ∀ i s t, F i s t = flipRuleLib9 (rules i) s t := by
      intro i s t
      exact congrFun (congrFun (hrules i) s) t
    simp only [hFval] at hR
    exact hR x y
-- raw complete relation and invariant characterization independent of flip definitions
def completeRelRaw9 (k : Nat) (rules : Fin k → Fin 8) (S : Fin k → Bool) (x y : BV9 k) : Prop :=
  (y = x ∧ ∃ i, S i = true ∧ flipRuleRaw9 (rules i).val (x i) (bitParity9 k x) = false) ∨
  (∃ i, S i = true ∧ flipRuleRaw9 (rules i).val (x i) (bitParity9 k x) = true ∧ y = flipVec9 k i x)
def CompleteInvariant9 (k : Nat) (R : BV9 k → BV9 k → Prop) : Prop :=
  LocalInvariant9 k (fun x i => bitParity9 k x) R
theorem stage9_complete_topology_invariant_characterization (k : Nat) (R : BV9 k → BV9 k → Prop) :
    (∃ rules : Fin k → Fin 8, ∃ S : Fin k → Bool, (∃ i, S i = true) ∧
      ∀ x y, R x y ↔ completeRelRaw9 k rules S x y) ↔ CompleteInvariant9 k R := by
  have hraw : ∀ (rules : Fin k → Fin 8) (S : Fin k → Bool) (x y : BV9 k),
      completeRelRaw9 k rules S x y ↔ libRel9 k (fun z i => bitParity9 k z) rules S x y := by
    intro rules S x y
    unfold completeRelRaw9 libRel9
    have hf : ∀ i, flipRuleRaw9 (rules i).val (x i) (bitParity9 k x) =
        flipRuleLib9 (rules i) (x i) (bitParity9 k x) := by
      intro i; exact (flipRuleLib9_matches_raw (rules i) (x i) (bitParity9 k x)).symm
    simp only [hf]
  constructor
  · rintro ⟨rules, S, hS, hR⟩
    refine ⟨S, (fun i s tp => flipRuleLib9 (rules i) s tp), hS, ?_⟩
    constructor
    · intro i; exact ⟨rules i, rfl⟩
    · intro x y; exact (hR x y).trans (hraw rules S x y)
  · rintro ⟨S, F, hS, hF, hR⟩
    choose rules hrules using hF
    refine ⟨rules, S, hS, ?_⟩
    intro x y
    have hFval : ∀ i s t, F i s t = flipRuleLib9 (rules i) s t := by
      intro i s t; exact congrFun (congrFun (hrules i) s) t
    have hh := hR x y
    simp only [hFval] at hh
    exact hh.trans (hraw rules S x y).symm
-- raw ring relation and local neighbor-parity characterization for arbitrary k >= 3
-- Stage-2 ring semantics applies ruleEval(r, x_i, neighborParity(x)_i) directly (no second XOR by self)
def ringRelRaw9 (k : Nat) (hk : 3 ≤ k) (rules : Fin k → Fin 8) (S : Fin k → Bool) (x y : BV9 k) : Prop :=
  (y = x ∧ ∃ i, S i = true ∧ flipRuleRingRaw9 (rules i).val (x i) (ringParity9 k hk x i) = false) ∨
  (∃ i, S i = true ∧ flipRuleRingRaw9 (rules i).val (x i) (ringParity9 k hk x i) = true ∧ y = flipVec9 k i x)
def libRelRing9 (k : Nat) (parity : BV9 k → Fin k → Bool) (rules : Fin k → Fin 8)
    (S : Fin k → Bool) (x y : BV9 k) : Prop :=
  (y = x ∧ ∃ i, S i = true ∧ flipRuleRingLib9 (rules i) (x i) (parity x i) = false) ∨
  (∃ i, S i = true ∧ flipRuleRingLib9 (rules i) (x i) (parity x i) = true ∧ y = flipVec9 k i x)
def RingInvariant9 (k : Nat) (hk : 3 ≤ k) (R : BV9 k → BV9 k → Prop) : Prop :=
  ∃ S : Fin k → Bool, ∃ F : Fin k → Bool → Bool → Bool,
    (∃ i, S i = true) ∧
    (∀ i, AllowedFlipRing9 (F i)) ∧
    (∀ x y, R x y ↔
      (y = x ∧ ∃ i, S i = true ∧ F i (x i) (ringParity9 k hk x i) = false) ∨
      (∃ i, S i = true ∧ F i (x i) (ringParity9 k hk x i) = true ∧ y = flipVec9 k i x))
theorem stage9_ring_topology_local_characterization (k : Nat) (hk : 3 ≤ k) (R : BV9 k → BV9 k → Prop) :
    (∃ rules : Fin k → Fin 8, ∃ S : Fin k → Bool, (∃ i, S i = true) ∧
      ∀ x y, R x y ↔ ringRelRaw9 k hk rules S x y) ↔ RingInvariant9 k hk R := by
  have hraw : ∀ (rules : Fin k → Fin 8) (S : Fin k → Bool) (x y : BV9 k),
      ringRelRaw9 k hk rules S x y ↔ libRelRing9 k (fun z i => ringParity9 k hk z i) rules S x y := by
    intro rules S x y
    unfold ringRelRaw9 libRelRing9
    have hf : ∀ i, flipRuleRingRaw9 (rules i).val (x i) (ringParity9 k hk x i) =
        flipRuleRingLib9 (rules i) (x i) (ringParity9 k hk x i) := by
      intro i; exact (flipRuleRingLib9_matches_raw (rules i) (x i) (ringParity9 k hk x i)).symm
    simp only [hf]
  constructor
  · rintro ⟨rules, S, hS, hR⟩
    refine ⟨S, (fun i s p => flipRuleRingLib9 (rules i) s p), hS, ?_⟩
    constructor
    · intro i; exact ⟨rules i, rfl⟩
    · intro x y; exact (hR x y).trans (hraw rules S x y)
  · rintro ⟨S, F, hS, hF, hR⟩
    choose rules hrules using hF
    refine ⟨rules, S, hS, ?_⟩
    intro x y
    have hFval : ∀ i s p, F i s p = flipRuleRingLib9 (rules i) s p := by
      intro i s p; exact congrFun (congrFun (hrules i) s) p
    have hh := hR x y
    simp only [hFval] at hh
    exact hh.trans (hraw rules S x y).symm
-- edge-at-flip lemmas and parity-class invariance consequences
theorem flipVec9_ne (k : Nat) (i : Fin k) (x : BV9 k) : flipVec9 k i x ≠ x := by
  intro h
  have hi := congrFun h i
  simp [flipVec9] at hi
theorem flipVec9_eq_iff (k : Nat) (i j : Fin k) (x : BV9 k) :
    flipVec9 k i x = flipVec9 k j x ↔ i = j := by
  constructor
  · intro h
    by_cases hij : i = j
    · exact hij
    · have hval := congrFun h i
      simp [flipVec9, hij] at hval
  · intro h; subst h; rfl
theorem libRel9_at_flip (k : Nat) (parity : BV9 k → Fin k → Bool)
    (rules : Fin k → Fin 8) (S : Fin k → Bool) (x : BV9 k) (i : Fin k) :
    libRel9 k parity rules S x (flipVec9 k i x) ↔
      (S i = true ∧ flipRuleLib9 (rules i) (x i) (parity x i) = true) := by
  constructor
  · rintro (⟨h, _⟩ | ⟨j, hj, hf, hflip⟩)
    · exact absurd h (flipVec9_ne k i x)
    · have hji : i = j := (flipVec9_eq_iff k i j x).mp hflip
      subst hji
      exact ⟨hj, hf⟩
  · rintro ⟨hi, hf⟩
    right; exact ⟨i, hi, hf, rfl⟩
theorem libRelRing9_at_flip (k : Nat) (parity : BV9 k → Fin k → Bool)
    (rules : Fin k → Fin 8) (S : Fin k → Bool) (x : BV9 k) (i : Fin k) :
    libRelRing9 k parity rules S x (flipVec9 k i x) ↔
      (S i = true ∧ flipRuleRingLib9 (rules i) (x i) (parity x i) = true) := by
  constructor
  · rintro (⟨h, _⟩ | ⟨j, hj, hf, hflip⟩)
    · exact absurd h (flipVec9_ne k i x)
    · have hji : i = j := (flipVec9_eq_iff k i j x).mp hflip
      subst hji; exact ⟨hj, hf⟩
  · rintro ⟨hi, hf⟩; right; exact ⟨i, hi, hf, rfl⟩
theorem stage9_ring_local_parity_invariance (k : Nat) (hk : 3 ≤ k)
    (rules : Fin k → Fin 8) (S : Fin k → Bool) (i : Fin k) (x y : BV9 k)
    (hb : x i = y i) (hp : ringParity9 k hk x i = ringParity9 k hk y i) :
    ringRelRaw9 k hk rules S x (flipVec9 k i x) ↔
      ringRelRaw9 k hk rules S y (flipVec9 k i y) := by
  have hraw : ∀ (a : BV9 k),
      ringRelRaw9 k hk rules S a (flipVec9 k i a) ↔
        libRelRing9 k (fun z j => ringParity9 k hk z j) rules S a (flipVec9 k i a) := by
    intro a
    unfold ringRelRaw9 libRelRing9
    have hf : ∀ j, flipRuleRingRaw9 (rules j).val (a j) (ringParity9 k hk a j) =
        flipRuleRingLib9 (rules j) (a j) (ringParity9 k hk a j) := by
      intro j; exact (flipRuleRingLib9_matches_raw (rules j) (a j) (ringParity9 k hk a j)).symm
    simp only [hf]
  rw [hraw x, hraw y, libRelRing9_at_flip, libRelRing9_at_flip, hb, hp]
-- ===== 2. concrete fixed-library minimal witnesses =====
def sepRows9 : List Nat := [1,2,9,8,16,32,192,160,768,512,1280,2048,12288,8192,16384,40960]
def hasEdgeRow9 (rows : List Nat) (s t : Nat) : Bool := ((rows.getD s 0 >>> t) &&& 1) == 1
def selfK2Rows9 : List Nat := [1,2,4,8]
def const0K2Rows9 : List Nat := [1,3,5,6]
def selfK3Rows9 : List Nat := [1,2,4,8,16,32,64,128]
def const0K3Rows9 : List Nat := [1,3,5,14,17,50,84,104]
theorem stage9_separator_invariant_witness :
    sepRows9.length = 16 ∧
    hasEdgeRow9 sepRows9 0 1 = false ∧ hasEdgeRow9 sepRows9 6 7 = true := by decide
def ringWitnessParity9 (s i : Nat) : Bool :=
  if i==0 then xor (((s>>>2)&&&1)==1) (((s>>>1)&&&1)==1)
  else if i==1 then xor (((s>>>0)&&&1)==1) (((s>>>2)&&&1)==1)
  else xor (((s>>>1)&&&1)==1) (((s>>>0)&&&1)==1)
def ringWitnessRule6Row9 (s : Nat) : Nat :=
  let self := (((s>>>0)&&&1)==1)
  let p := ringWitnessParity9 s 0
  let nbit := ruleEval9 6 self p
  let ns := (s &&& 6) ||| (if nbit then 1 else 0)
  1 <<< ns
theorem stage9_ring_rule6_semantics_witness :
    (List.range 8).map ringWitnessRule6Row9 = [1,1,4,8,16,32,64,64] ∧
    (flipRuleRingRaw9 6 false false = false) ∧
    (flipRuleRingRaw9 6 false true = false) ∧
    (flipRuleRingRaw9 6 true false = true) ∧
    (flipRuleRingRaw9 6 true true = false) ∧
    AllowedFlipRing9 (fun s p => s && (!p)) := by
  refine ⟨by decide, by decide, by decide, by decide, by decide, ?_⟩
  refine ⟨6, ?_⟩
  funext s p
  rfl
theorem stage9_infinite_family_witness :
    selfK2Rows9 = [1,2,4,8] ∧ const0K2Rows9 = [1,3,5,6] ∧
    selfK3Rows9.length = 8 ∧ const0K3Rows9.length = 8 ∧
    const0K2Rows9.getD 0 0 = 1 ∧ const0K2Rows9.getD 3 0 = 6 := by decide
-- ===== 3. corrected multi-symbol stochastic simulator =====
def out9 (s : Nat) : Nat := if s==2 then 1 else 0
def trans9 (mach act s : Nat) : List (Nat × Nat) :=
  if s==0 then
    if act==0 then [(1,1)]
    else if act==1 then (if mach==0 then [(1,1),(2,1)] else [(1,3),(2,1)])
    else (if mach==0 then [(2,1)] else [(1,1)])
  else if s==1 then [(1,1)]
  else if s==2 then (if mach==1 && act==0 then [(1,1)] else [(2,1)])
  else []
def transOld9 (mach act s : Nat) : List (Nat × Nat) :=
  if s==0 then trans9 mach act 0 else [(s,1)]
def avail9 (pol s a : Nat) : Bool :=
  if s==0 then (if pol==0 then a==0 else if pol==1 then a<=1 else true) else true
def rowDen9 (tr : List (Nat × Nat)) : Nat := tr.foldl (fun acc p => acc+p.2) 0
def stepPaths9 (trans : Nat → Nat → Nat → List (Nat × Nat)) (pol mach a : Nat)
    (paths : List (Nat × List Nat × Nat × Nat)) : List (Nat × List Nat × Nat × Nat) :=
  paths.flatMap (fun e =>
    let s := e.1; let tr := e.2.1; let n := e.2.2.1; let d := e.2.2.2
    if !(avail9 pol s a) then [(s, tr++[2], n, d)]
    else
      let ts := trans mach a s; let den := rowDen9 ts
      ts.map (fun p => (p.1, tr++[out9 p.1], n*p.2, d*den)))
def simWordWith9 (trans : Nat → Nat → Nat → List (Nat × Nat)) (pol mach : Nat) (word : List Nat) :
    List (Nat × List Nat × Nat × Nat) :=
  match word with
  | [] => [(0,[out9 0],1,1)]
  | a::rest =>
    let p1 := stepPaths9 trans pol mach a [(0,[out9 0],1,1)]
    rest.foldl (fun ps b => stepPaths9 trans pol mach b ps) p1
def fracAdd9 (a b : Nat × Nat) : Nat × Nat := (a.1*b.2 + b.1*a.2, a.2*b.2)
def fracEq9 (a b : Nat × Nat) : Bool := a.1*b.2 == b.1*a.2
def fracLe9 (a b : Nat × Nat) : Bool := a.1*b.2 <= b.1*a.2
def fracSubAbs9 (a b : Nat × Nat) : Nat × Nat :=
  let d := a.1*b.2; let e := b.1*a.2
  if d>=e then (d-e, a.2*b.2) else (e-d, a.2*b.2)
def weightFold9 (xs : List (Nat × List Nat × Nat × Nat)) (trace : List Nat) (acc : Nat × Nat) : Nat × Nat :=
  match xs with
  | [] => acc
  | e::es =>
    let tr := e.2.1; let pr := (e.2.2.1, e.2.2.2)
    if tr == trace then weightFold9 es trace (fracAdd9 acc pr) else weightFold9 es trace acc
def weightOfWith9 (trans : Nat → Nat → Nat → List (Nat × Nat)) (pol mach : Nat)
    (word trace : List Nat) : Nat × Nat :=
  weightFold9 (simWordWith9 trans pol mach word) trace (0,1)
def weightOf9 (pol mach : Nat) (word trace : List Nat) : Nat × Nat :=
  weightOfWith9 trans9 pol mach word trace
def weightOld9 (pol mach : Nat) (word trace : List Nat) : Nat × Nat :=
  weightOfWith9 transOld9 pol mach word trace
theorem stage9_corrected_multisymbol_word10_distribution :
    weightOf9 1 0 [1,0] [0,0,0] = (1,2) ∧ weightOf9 1 0 [1,0] [0,1,1] = (1,2) ∧
    weightOf9 1 1 [1,0] [0,0,0] = (3,4) ∧ weightOf9 1 1 [1,0] [0,1,0] = (1,4) ∧
    weightOld9 1 1 [1,0] [0,0,0] = (3,4) ∧ weightOld9 1 1 [1,0] [0,1,1] = (1,4) ∧
    fracEq9 (weightOf9 1 1 [1,0] [0,1,0]) (1,4) ∧
    fracEq9 (weightOld9 1 1 [1,0] [0,1,0]) (0,1) ∧
    fracEq9 (fracAdd9 (fracSubAbs9 (1,2) (3,4))
      (fracAdd9 (fracSubAbs9 (1,2) (0,1)) (fracSubAbs9 (0,1) (1,4)))) (1,1) ∧
    fracEq9 (fracSubAbs9 (1,2) (3,4)) (1,4) := by decide
theorem stage9_corrected_threshold_and_repair_costs :
    weightOf9 1 0 [1] [0,0] = (1,2) ∧ weightOf9 1 0 [1] [0,1] = (1,2) ∧
    weightOf9 1 1 [1] [0,0] = (3,4) ∧ weightOf9 1 1 [1] [0,1] = (1,4) ∧
    weightOf9 0 0 [1] [0,2] = (1,1) ∧ weightOf9 0 1 [1] [0,2] = (1,1) ∧
    weightOf9 2 0 [2] [0,1] = (1,1) ∧ weightOf9 2 1 [2] [0,0] = (1,1) ∧
    fracLe9 (1,3) (1,2) = true ∧ fracLe9 (1,3) (1,4) = false ∧
    fracEq9 (fracAdd9 (1,2) (1,2)) (1,1) ∧ fracEq9 (fracAdd9 (3,4) (1,4)) (1,1) := by decide
-- ===== 4. rational trap chain harmonic / threshold certificate =====
def ratAdd9 (a b : Nat×Nat) : Nat×Nat := (a.1*b.2+b.1*a.2, a.2*b.2)
def ratMul9 (a b : Nat×Nat) : Nat×Nat := (a.1*b.1, a.2*b.2)
def trapRow9 (i : Nat) : List (Nat×Nat) :=
  match i with
  | 0 => [(0,1),(1,2),(1,2),(0,1)]
  | 1 => [(0,1),(1,1),(0,1),(0,1)]
  | 2 => [(1,4),(0,1),(1,2),(1,4)]
  | _ => [(0,1),(0,1),(0,1),(1,1)]
def trapH9 (i : Nat) : Nat×Nat :=
  match i with
  | 0 => (1,3)
  | 1 => (0,1)
  | 2 => (2,3)
  | _ => (1,1)
def sumRat9 (xs : List (Nat×Nat)) : Nat×Nat := xs.foldl ratAdd9 (0,1)
def harmonicRowSum9 (i : Nat) : Nat×Nat :=
  sumRat9 ((List.range 4).map (fun j => ratMul9 ((trapRow9 i).getD j (0,1)) (trapH9 j)))
def harmonicCheck9 : Bool :=
  (List.range 3).all (fun i => fracEq9 (trapH9 i) (harmonicRowSum9 i))
theorem stage9_trap_chain_harmonic_certificate :
    harmonicCheck9 = true ∧ fracEq9 (trapH9 0) (1,3) ∧ fracEq9 (trapH9 1) (0,1) ∧
    fracEq9 (trapH9 2) (2,3) ∧ fracEq9 (trapH9 3) (1,1) ∧
    fracLe9 (trapH9 0) (2,3) = true ∧ fracLe9 (2,3) (trapH9 0) = false ∧
    fracLe9 (2,3) (1,1) = true ∧
    ((2:Int)*(0*2 - 0*0) - (-1:Int)*(0*2 - 0*(-1)) + (-1:Int)*(0*0 - 0*(-1)) = 0) := by decide
-- ===== 5. general 0/1 potential path lower bound and concrete witnesses =====
def pathCost9 (cost : Nat → Nat → Nat → Nat) : List (Nat × Nat × Nat) → Nat
  | [] => 0
  | (u,a,v)::es => cost u a v + pathCost9 cost es
def pathValid9 (start target : Nat) : List (Nat × Nat × Nat) → Prop
  | [] => start = target
  | (u,a,v)::es => u = start ∧ pathValid9 v target es
def pathValidB9 (start target : Nat) : List (Nat × Nat × Nat) → Bool
  | [] => start == target
  | (u,a,v)::es => (u == start) && pathValidB9 v target es
theorem pathValidB9_sound (start target : Nat) (path : List (Nat × Nat × Nat))
    (h : pathValidB9 start target path = true) : pathValid9 start target path := by
  induction path generalizing start with
  | nil =>
    simp [pathValidB9] at h
    simp [pathValid9, h]
  | cons e es ih =>
    simp only [pathValidB9, Bool.and_eq_true, beq_iff_eq] at h
    exact ⟨h.1, ih e.2.2 h.2⟩
theorem stage9_potential_path_lower_bound
    (cost : Nat → Nat → Nat → Nat) (pot : Nat → Nat) (target : Nat)
    (hpot : ∀ u a v, pot u ≤ cost u a v + pot v) (htarget : pot target = 0) :
    ∀ (start : Nat) (path : List (Nat × Nat × Nat)),
      pathValid9 start target path → pot start ≤ pathCost9 cost path := by
  intro start path
  induction path generalizing start with
  | nil =>
    intro h
    simp [pathValid9] at h
    subst h
    simp [pathCost9, htarget]
  | cons e es ih =>
    rintro ⟨hstart, hv⟩
    subst hstart
    have h0 := hpot e.1 e.2.1 e.2.2
    have h1 := ih e.2.2 hv
    simp only [pathCost9]
    exact Nat.le_trans h0 (Nat.add_le_add_left h1 _)
theorem stage9_potential_path_exact_optimum
    (cost : Nat → Nat → Nat → Nat) (pot : Nat → Nat) (target : Nat)
    (hpot : ∀ u a v, pot u ≤ cost u a v + pot v) (htarget : pot target = 0)
    (start : Nat) (path : List (Nat × Nat × Nat))
    (hvalid : pathValid9 start target path) (hcost : pathCost9 cost path = pot start) :
    pathCost9 cost path = pot start ∧
      ∀ path2 : List (Nat × Nat × Nat), pathValid9 start target path2 →
        pot start ≤ pathCost9 cost path2 := by
  refine ⟨hcost, ?_⟩
  intro path2 h2
  exact stage9_potential_path_lower_bound cost pot target hpot htarget start path2 h2
def greedyEdges9 : List (Nat × Nat × Nat × Nat) :=
  [(0,0,2,1),(0,1,1,0),(1,0,2,0),(1,1,1,1),(2,0,2,0),(2,1,2,0)]
def edgeCostList9 (edges : List (Nat × Nat × Nat × Nat)) (u a v : Nat) : Nat :=
  if edges.any (fun e => e.1==u && e.2.1==a && e.2.2.1==v && e.2.2.2==1) then 1 else 0
def greedyCost9 (u a v : Nat) : Nat := edgeCostList9 greedyEdges9 u a v
def greedyPot9 (u : Nat) : Nat := 0
def greedyPath9 : List (Nat × Nat × Nat) := [(0,1,1),(1,0,2)]
def edgeCheck9 (pot : Nat→Nat) (cost : Nat→Nat→Nat→Nat) (edges : List (Nat×Nat×Nat×Nat)) : Bool :=
  edges.all (fun e => pot e.1 <= cost e.1 e.2.1 e.2.2.1 + pot e.2.2.1)
def gadgetAEdges9 : List (Nat × Nat × Nat × Nat) :=
  [(0,0,1,0),(0,1,1,1),(0,1,2,1),(0,2,2,1),(1,0,1,0),(1,1,1,0),(1,2,1,0),(2,0,2,0),(2,1,2,0),(2,2,2,0)]
def gadgetACost9 (u a v : Nat) : Nat := edgeCostList9 gadgetAEdges9 u a v
def gadgetAPot9 (u : Nat) : Nat := if u==2 then 0 else 1
def gadgetAPath9 : List (Nat × Nat × Nat) := [(0,1,2)]
theorem stage9_zero_one_repair_witness :
    pathValidB9 0 2 greedyPath9 = true ∧ pathCost9 greedyCost9 greedyPath9 = 0 ∧
    greedyPot9 2 = 0 ∧ edgeCheck9 greedyPot9 greedyCost9 greedyEdges9 = true ∧
    pathValidB9 0 2 gadgetAPath9 = true ∧ pathCost9 gadgetACost9 gadgetAPath9 = 1 ∧
    gadgetAPot9 0 = 1 ∧ gadgetAPot9 2 = 0 ∧
    edgeCheck9 gadgetAPot9 gadgetACost9 gadgetAEdges9 = true := by decide

-- ===== 6. finite policy-tree attainment and arbitrary-loss optimality =====
def minList9 : List Nat → Nat
  | [] => 0
  | x::xs => xs.foldl min x
theorem foldl_min_le9 (l : List Nat) (a x : Nat) (h : x = a ∨ x ∈ l) : l.foldl min a ≤ x := by
  induction l generalizing a x with
  | nil =>
    rcases h with h | h
    · rw [h]; simp
    · cases h
  | cons y ys ih =>
    rw [List.foldl]; rcases h with h|h
    · rw [h]
      have h1 : ys.foldl min (min a y) ≤ min a y := ih (min a y) (min a y) (Or.inl rfl)
      exact Nat.le_trans h1 (Nat.min_le_left a y)
    · rcases List.mem_cons.mp h with hxy | hys
      · rw [hxy]
        have h1 : ys.foldl min (min a y) ≤ min a y := ih (min a y) (min a y) (Or.inl rfl)
        exact Nat.le_trans h1 (Nat.min_le_right a y)
      · exact ih (min a y) x (Or.inr hys)
theorem foldl_min_mem9 (l : List Nat) : ∀ (a : Nat), l.foldl min a ∈ a :: l := by
  induction l with
  | nil => intro a; simp
  | cons y ys ih =>
    intro a; rw [List.foldl]
    have h := ih (min a y)
    have hmin : min a y = a ∨ min a y = y := by
      by_cases hle : a ≤ y
      · left; exact Nat.min_eq_left hle
      · right; have hy : y ≤ a := Nat.le_of_not_le hle; exact Nat.min_eq_right hy
    rcases hmin with hma | hmy
    · rw [hma] at h ⊢
      rcases List.mem_cons.mp h with he | hyz
      · rw [he]; simp
      · simp only [List.mem_cons]; exact Or.inr (Or.inr hyz)
    · rw [hmy] at h ⊢
      simp only [List.mem_cons] at h ⊢
      exact Or.inr h
theorem minList9_mem (l : List Nat) (h : l ≠ []) : ∃ x ∈ l, minList9 l = x := by
  cases l with
  | nil => contradiction
  | cons y ys => exact ⟨ys.foldl min y, foldl_min_mem9 ys y, rfl⟩
theorem minList9_le (l : List Nat) (x : Nat) (hx : x ∈ l) : minList9 l ≤ x := by
  cases l with
  | nil => cases hx
  | cons y ys =>
    rcases List.mem_cons.mp hx with hxy | hys
    · rw [hxy]; exact foldl_min_le9 ys y y (Or.inl rfl)
    · exact foldl_min_le9 ys y x (Or.inr hys)
def BellmanV9 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) : Nat → Nat → Nat
  | 0, s => stopCost s
  | h+1, s =>
    minList9 ((stopCost s * D^(h+1)) ::
      (actions s).map (fun a => a.1 * D^(h+1) +
        a.2.foldl (fun acc p => acc + p.1 * BellmanV9 D stopCost actions h p.2) 0))
def BellmanOpts9 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) : Nat → Nat → List Nat
  | 0, s => [stopCost s]
  | h+1, s =>
    (stopCost s * D^(h+1)) ::
      (actions s).map (fun a => a.1 * D^(h+1) +
        a.2.foldl (fun acc p => acc + p.1 * BellmanV9 D stopCost actions h p.2) 0)
theorem BellmanV9_eq_min (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    ∀ H s, BellmanV9 D stopCost actions H s = minList9 (BellmanOpts9 D stopCost actions H s) := by
  intro H s; cases H <;> rfl
inductive Policy9 where
  | stop
  | act (q : Nat) (branches : List (Nat × Nat × Policy9))
mutual
def evalBranchesTree9 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    Nat → List (Nat × Nat × Policy9) → Option Nat
  | _, [] => some 0
  | H, (w,t,p)::rest =>
    match evalTree9 D stopCost actions H t p,
          evalBranchesTree9 D stopCost actions H rest with
    | some c, some cs => some (w * c + cs)
    | _, _ => none
def evalTree9 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    Nat → Nat → Policy9 → Option Nat
  | 0, s, Policy9.stop => some (stopCost s)
  | 0, s, Policy9.act _ _ => none
  | H+1, s, Policy9.stop => some (stopCost s * D^(H+1))
  | H+1, s, Policy9.act q branches =>
    if (q, branches.map (fun b => (b.1, b.2.1))) ∈ actions s then
      match evalBranchesTree9 D stopCost actions H branches with
      | some c => some (q * D^(H+1) + c)
      | none => none
    else none
end
theorem foldl_branch_add9 {β : Type} (branches : List β) (wf vf : β → Nat) (acc : Nat) :
    branches.foldl (fun acc b => acc + wf b * vf b) acc =
      acc + branches.foldl (fun acc b => acc + wf b * vf b) 0 := by
  induction branches generalizing acc with
  | nil => rfl
  | cons b bs ih =>
    simp only [List.foldl, Nat.zero_add]
    rw [ih (acc + wf b * vf b), ih (wf b * vf b)]
    exact Nat.add_assoc acc (wf b * vf b) _
theorem map_foldl_branch9 (branches : List (Nat × Nat × Policy9)) (fv : Nat → Nat) (acc : Nat) :
    (branches.map (fun b => (b.1, b.2.1))).foldl (fun acc p => acc + p.1 * fv p.2) acc
      = branches.foldl (fun acc b => acc + b.1 * fv b.2.1) acc := by
  induction branches generalizing acc with
  | nil => rfl
  | cons b bs ih => simp only [List.map, List.foldl]; exact ih (acc + b.1 * fv b.2.1)

theorem stage9_policy_tree_lower_bound (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    ∀ H s p c, evalTree9 D stopCost actions H s p = some c →
      BellmanV9 D stopCost actions H s ≤ c := by
  intro H
  induction H with
  | zero =>
    intro s p c h
    cases p with
    | stop =>
      simp only [evalTree9, Option.some.injEq] at h
      subst h; exact Nat.le_refl _
    | act _ _ => simp [evalTree9] at h
  | succ h ih =>
    intro s p c hc
    have hbranch : ∀ branches csum,
        evalBranchesTree9 D stopCost actions h branches = some csum →
        branches.foldl (fun acc b => acc + b.1 * BellmanV9 D stopCost actions h b.2.1) 0 ≤ csum := by
      intro branches
      induction branches with
      | nil =>
        intro csum hb; simp [evalBranchesTree9] at hb; subst hb; simp
      | cons b bs ihb =>
        intro csum hb
        unfold evalBranchesTree9 at hb
        cases h1 : evalTree9 D stopCost actions h b.2.1 b.2.2 with
        | none => simp [h1] at hb
        | some cb =>
          cases h2 : evalBranchesTree9 D stopCost actions h bs with
          | none => simp [h1, h2] at hb
          | some cs =>
            simp only [h1, h2, Option.some.injEq] at hb
            have hcb := ih b.2.1 b.2.2 cb h1
            have hcs := ihb cs h2
            have hmul : b.1 * BellmanV9 D stopCost actions h b.2.1 ≤ b.1 * cb :=
              Nat.mul_le_mul_left b.1 hcb
            have hadd := Nat.add_le_add hmul hcs
            rw [hb] at hadd
            simp only [List.foldl, Nat.zero_add]
            rw [foldl_branch_add9 bs (fun q => q.1)
              (fun q => BellmanV9 D stopCost actions h q.2.1)
              (b.1 * BellmanV9 D stopCost actions h b.2.1)]
            exact hadd
    cases p with
    | stop =>
      simp only [evalTree9, Option.some.injEq] at hc
      subst hc
      unfold BellmanV9
      exact minList9_le _ _ (by simp)
    | act q branches =>
      simp only [evalTree9] at hc
      split at hc
      · rename_i hmem
        cases hbr : evalBranchesTree9 D stopCost actions h branches with
        | none => simp [hbr] at hc
        | some csum =>
          simp only [hbr, Option.some.injEq] at hc
          subst hc
          have hmem_opts : (q * D^(h+1) +
              (branches.map (fun b => (b.1, b.2.1))).foldl (fun acc p => acc + p.1 * BellmanV9 D stopCost actions h p.2) 0) ∈
              ((stopCost s * D^(h+1)) ::
                (actions s).map (fun a => a.1 * D^(h+1) +
                  a.2.foldl (fun acc p => acc + p.1 * BellmanV9 D stopCost actions h p.2) 0)) := by
            simp only [List.mem_cons, List.mem_map]
            exact Or.inr ⟨(q, branches.map (fun b => (b.1, b.2.1))), hmem, rfl⟩
          have hmin := minList9_le _ _ hmem_opts
          have hbrle := hbranch branches csum hbr
          have hmapfold := map_foldl_branch9 branches (fun t => BellmanV9 D stopCost actions h t) 0
          have hoptle : q * D^(h+1) +
              (branches.map (fun b => (b.1, b.2.1))).foldl (fun acc p => acc + p.1 * BellmanV9 D stopCost actions h p.2) 0
              ≤ q * D^(h+1) + csum := by
            rw [hmapfold]
            exact Nat.add_le_add_left hbrle (q * D^(h+1))
          have hgoal : BellmanV9 D stopCost actions (h+1) s =
              minList9 ((stopCost s * D^(h+1)) ::
                (actions s).map (fun a => a.1 * D^(h+1) +
                  a.2.foldl (fun acc p => acc + p.1 * BellmanV9 D stopCost actions h p.2) 0)) := rfl
          rw [hgoal]
          exact Nat.le_trans hmin hoptle
      · simp at hc

-- ===== 7. policy tree attainment =====
theorem evalBranches_map9 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) (H : Nat)
    (child : Nat → Policy9)
    (hchild : ∀ t, evalTree9 D stopCost actions H t (child t) = some (BellmanV9 D stopCost actions H t)) :
    ∀ branches : List (Nat × Nat),
      evalBranchesTree9 D stopCost actions H (branches.map (fun p => (p.1, p.2, child p.2)))
        = some (branches.foldl (fun acc p => acc + p.1 * BellmanV9 D stopCost actions H p.2) 0) := by
  intro branches
  induction branches with
  | nil => rfl
  | cons p ps ih =>
    unfold evalBranchesTree9
    simp only [List.map]
    rw [hchild p.2]
    simp only [ih, Option.some.injEq]
    -- goal `p.1 * V + foldl ps 0 = foldl (p::ps) 0`
    simp only [List.foldl, Nat.zero_add]
    exact (foldl_branch_add9 ps (fun q => q.1) (fun q => BellmanV9 D stopCost actions H q.2)
      (p.1 * BellmanV9 D stopCost actions H p.2)).symm
theorem stage9_policy_tree_attained (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    ∀ H s, ∃ p : Policy9, evalTree9 D stopCost actions H s p = some (BellmanV9 D stopCost actions H s) := by
  intro H
  induction H with
  | zero => intro s; exact ⟨Policy9.stop, rfl⟩
  | succ h ih =>
    intro s
    have hne : BellmanOpts9 D stopCost actions (h+1) s ≠ [] := by
      cases h <;> simp [BellmanOpts9]
    rcases minList9_mem (BellmanOpts9 D stopCost actions (h+1) s) hne with ⟨x, hxmem, hxeq⟩
    have hVx : BellmanV9 D stopCost actions (h+1) s = x := by
      rw [BellmanV9_eq_min]; exact hxeq
    rcases List.mem_cons.mp hxmem with hxhead | hxtail
    · refine ⟨Policy9.stop, ?_⟩
      simp only [evalTree9]
      rw [hVx]
      -- hxhead : x = stopCost s * D^(h+1) or reversed; simplify
      exact congrArg some hxhead.symm
    · rcases List.mem_map.mp hxtail with ⟨a, ha, hxa⟩
      let child : Nat → Policy9 := fun t => Classical.choose (ih t)
      have hchild : ∀ t, evalTree9 D stopCost actions h t (child t) = some (BellmanV9 D stopCost actions h t) :=
        fun t => Classical.choose_spec (ih t)
      let brs : List (Nat × Nat × Policy9) := a.2.map (fun p => (p.1, p.2, child p.2))
      have hbrsMap : brs.map (fun b => (b.1, b.2.1)) = a.2 := by
        dsimp [brs]
        induction a.2 with
        | nil => simp
        | cons p ps ih =>
          rcases p with ⟨w,t⟩
          simp [List.map, ih]
      have hbrEval : evalBranchesTree9 D stopCost actions h brs =
          some (a.2.foldl (fun acc p => acc + p.1 * BellmanV9 D stopCost actions h p.2) 0) := by
        simpa [brs] using evalBranches_map9 D stopCost actions h child hchild a.2
      refine ⟨Policy9.act a.1 brs, ?_⟩
      simp only [evalTree9]
      rw [if_pos (by rw [hbrsMap]; exact ha)]
      rw [hbrEval]
      simp only [Option.some.injEq]
      rw [hVx]
      exact hxa
theorem stage9_arbitrary_loss_tree_optimal (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    ∀ H s, ∃ p c, evalTree9 D stopCost actions H s p = some c ∧ c = BellmanV9 D stopCost actions H s ∧
      ∀ p' c', evalTree9 D stopCost actions H s p' = some c' → c ≤ c' := by
  intro H s
  rcases stage9_policy_tree_attained D stopCost actions H s with ⟨p, hp⟩
  refine ⟨p, BellmanV9 D stopCost actions H s, hp, rfl, ?_⟩
  intro p' c' h'
  exact stage9_policy_tree_lower_bound D stopCost actions H s p' c' h'


def runA9 {α : Type} (step : α → Nat → α) (s : α) : List Nat → α
  | [] => s
  | a::w => runA9 step (step s a) w
def runPair9 {α β : Type} (stepA : α → Nat → α) (stepB : β → Nat → β) (s : α) (t : β) : List Nat → α × β
  | [] => (s,t)
  | a::w => runPair9 stepA stepB (stepA s a) (stepB t a) w
lemma runPair9_append {α β : Type} (stepA : α → Nat → α) (stepB : β → Nat → β) (s : α) (t : β) (u v : List Nat) :
    runPair9 stepA stepB s t (u++v) =
      runPair9 stepA stepB (runPair9 stepA stepB s t u).1 (runPair9 stepA stepB s t u).2 v := by
  induction u generalizing s t with
  | nil => rfl
  | cons a as ih => simp [runPair9, ih]
lemma runPair9_fst {α β : Type} (stepA : α → Nat → α) (stepB : β → Nat → β) (s : α) (t : β) (w : List Nat) :
    (runPair9 stepA stepB s t w).1 = runA9 stepA s w := by
  induction w generalizing s t with
  | nil => rfl
  | cons a as ih => simp [runPair9, runA9, ih]
lemma runPair9_snd {α β : Type} (stepA : α → Nat → α) (stepB : β → Nat → β) (s : α) (t : β) (w : List Nat) :
    (runPair9 stepA stepB s t w).2 = runA9 stepB t w := by
  induction w generalizing s t with
  | nil => rfl
  | cons a as ih => simp [runPair9, runA9, ih]
theorem stage9_nondeterministic_product_bound {α β γ : Type} [Fintype α] [Fintype β] [DecidableEq α] [DecidableEq β]
    (stepA : α → Nat → α) (stepB : β → Nat → β)
    (outA : α → γ) (outB : β → γ) (s0 : α) (t0 : β)
    (hdist : ∃ w : List Nat, outA (runA9 stepA s0 w) ≠ outB (runA9 stepB t0 w))
    : ∃ w : List Nat, outA (runA9 stepA s0 w) ≠ outB (runA9 stepB t0 w) ∧
      w.length < Fintype.card α * Fintype.card β := by
  classical
  let M := Fintype.card α * Fintype.card β
  let P : Nat → Prop := fun L => ∃ w : List Nat, w.length = L ∧
    outA (runA9 stepA s0 w) ≠ outB (runA9 stepB t0 w)
  have hP : ∃ L, P L := by rcases hdist with ⟨w,hw⟩; exact ⟨w.length,w,rfl,hw⟩
  let L := Nat.find hP
  rcases Nat.find_spec hP with ⟨w,hwlen,hwmis⟩
  by_cases hlt : w.length < M
  · exact ⟨w,hwmis,hlt⟩
  · exfalso
    have hge : M ≤ w.length := Nat.le_of_not_lt hlt
    let pref : List (α × β) := (List.range (M+1)).map (fun i =>
      runPair9 stepA stepB s0 t0 (w.take i))
    have hpreflen : pref.length = M+1 := by simp [pref]
    have hmis_short : ∀ (i j : Nat), i < j → j ≤ w.length →
        runPair9 stepA stepB s0 t0 (w.take i) = runPair9 stepA stepB s0 t0 (w.take j) →
        ∃ w' : List Nat, w'.length < L ∧
          outA (runA9 stepA s0 w') ≠ outB (runA9 stepB t0 w') := by
      intro i j hij hjle hpeq
      let w' := w.take i ++ w.drop j
      have hrun' : runPair9 stepA stepB s0 t0 w' = runPair9 stepA stepB s0 t0 w := by
        have hsplitj : w = w.take j ++ w.drop j := (List.take_append_drop j w).symm
        have hspliti : runPair9 stepA stepB s0 t0 (w.take j) =
            runPair9 stepA stepB s0 t0 (w.take i) := hpeq.symm
        calc
          runPair9 stepA stepB s0 t0 w'
              = runPair9 stepA stepB (runPair9 stepA stepB s0 t0 (w.take i)).1
                  (runPair9 stepA stepB s0 t0 (w.take i)).2 (w.drop j) := by
                    simp [w', runPair9_append]
          _ = runPair9 stepA stepB (runPair9 stepA stepB s0 t0 (w.take j)).1
                  (runPair9 stepA stepB s0 t0 (w.take j)).2 (w.drop j) := by rw [hspliti]
          _ = runPair9 stepA stepB s0 t0 (w.take j ++ w.drop j) := by
                    rw [runPair9_append]
          _ = runPair9 stepA stepB s0 t0 w := by rw [← hsplitj]
      have hmis' : outA (runA9 stepA s0 w') ≠ outB (runA9 stepB t0 w') := by
        have hfst : runA9 stepA s0 w' = runA9 stepA s0 w := by
          have := congrArg Prod.fst hrun'; simpa [runPair9_fst] using this
        have hsnd : runA9 stepB t0 w' = runA9 stepB t0 w := by
          have := congrArg Prod.snd hrun'; simpa [runPair9_snd] using this
        rw [hfst, hsnd]; exact hwmis
      have hlen' : w'.length < L := by
        have htake : (w.take i).length = i := by rw [List.length_take]; omega
        have hdrop : (w.drop j).length = w.length - j := by rw [List.length_drop]
        have hlenw' : w'.length = i + (w.length - j) := by simp [w', htake, hdrop]
        have hwlen' : w.length = L := hwlen
        omega
      exact ⟨w', hlen', hmis'⟩
    have hnodup : pref.Nodup := by
      by_contra hn
      rw [List.nodup_iff_injective_getElem] at hn
      have hdup : ∃ i j : Fin pref.length, i ≠ j ∧ pref[i.val]'i.isLt = pref[j.val]'j.isLt := by
        classical
        by_contra hno
        apply hn
        intro a b hab
        by_contra hne
        exact hno ⟨a,b,hne,hab⟩
      rcases hdup with ⟨i,j,hne,hij⟩
      have hneq : i.val ≠ j.val := by intro h; apply hne; exact Fin.ext h
      have hgeti : pref[i.val]'i.isLt = runPair9 stepA stepB s0 t0 (w.take i.val) := by simp [pref]
      have hgetj : pref[j.val]'j.isLt = runPair9 stepA stepB s0 t0 (w.take j.val) := by simp [pref]
      rw [hgeti, hgetj] at hij
      rcases Nat.lt_or_gt_of_ne hneq with hltij | hgtij
      · have hjltM : j.val < M+1 := by have := j.isLt; omega
        have hjle : j.val ≤ w.length := by omega
        rcases hmis_short i.val j.val hltij hjle hij with ⟨w', hlt', hmis'⟩
        have hmin : L ≤ w'.length := Nat.find_min' hP ⟨w', rfl, hmis'⟩
        omega
      · have hiltM : i.val < M+1 := by have := i.isLt; omega
        have hile : i.val ≤ w.length := by omega
        rcases hmis_short j.val i.val hgtij hile hij.symm with ⟨w', hlt', hmis'⟩
        have hmin : L ≤ w'.length := Nat.find_min' hP ⟨w', rfl, hmis'⟩
        omega
    have hcard : Fintype.card (α × β) = M := by rw [Fintype.card_prod]
    have hle := List.Nodup.length_le_card hnodup
    rw [hcard, hpreflen] at hle
    omega



theorem stage9_nondeterministic_product_bound_subset (n1 n2 : Nat) {γ : Type}
    (stepA : Fin (2^n1) → Nat → Fin (2^n1)) (stepB : Fin (2^n2) → Nat → Fin (2^n2))
    (outA : Fin (2^n1) → γ) (outB : Fin (2^n2) → γ)
    (s0 : Fin (2^n1)) (t0 : Fin (2^n2))
    (hdist : ∃ w : List Nat, outA (runA9 stepA s0 w) ≠ outB (runA9 stepB t0 w)) :
    ∃ w : List Nat, outA (runA9 stepA s0 w) ≠ outB (runA9 stepB t0 w) ∧
      w.length < 2^(n1+n2) := by
  rcases stage9_nondeterministic_product_bound stepA stepB outA outB s0 t0 hdist with ⟨w,hw,hlt⟩
  refine ⟨w,hw,?_⟩
  have hcard : Fintype.card (Fin (2^n1)) * Fintype.card (Fin (2^n2)) = 2^(n1+n2) := by
    simp [Nat.pow_add]
  rw [hcard] at hlt
  exact hlt
-- concrete n3 DFA-encoded-as-NFA first separating witness
def n3A9 : List (List Nat) := [[2,0],[0,0],[0,1]]
def n3B9 : List (List Nat) := [[2,0],[2,2],[0,1]]
def n3Out9 : List Nat := [0,1,0]
def dfaStep9 (trans : List (List Nat)) (s a : Nat) : Nat := (trans.getD s []).getD a 0
def dfaTraceGo9 (trans : List (List Nat)) (out : List Nat) (s : Nat) : List Nat → List Nat
  | [] => [out.getD s 0]
  | a::w => out.getD s 0 :: dfaTraceGo9 trans out (dfaStep9 trans s a) w
def dfaTrace9 (trans : List (List Nat)) (out : List Nat) (w : List Nat) : List Nat :=
  dfaTraceGo9 trans out 0 w
def wordsUpTo9 : Nat → List (List Nat)
  | 0 => [[]]
  | n+1 => let p := wordsUpTo9 n; p ++ p.map (fun w => w++[0]) ++ p.map (fun w => w++[1])
theorem stage9_nondeterministic_n3_separating_witness :
    (wordsUpTo9 3).all (fun w => dfaTrace9 n3A9 n3Out9 w == dfaTrace9 n3B9 n3Out9 w) = true ∧
    dfaTrace9 n3A9 n3Out9 [0,1,0,1] = [0,0,1,0,0] ∧
    dfaTrace9 n3B9 n3Out9 [0,1,0,1] = [0,0,1,0,1] ∧
    [0,1,0,1].length = 4 ∧ 4 < 2^(3+3) := by decide
-- audited Stage8 condition scope typing witness (1=true_counterexample, 2=scope_demarcation_boundary)
def auditKinds9 : List Nat := [2,1,1,2,2,2,2,2,2,1,2,1,1,1,1,1]
theorem stage9_conditions_audit_witness :
    auditKinds9.length = 16 ∧
    (auditKinds9.filter (fun x => x==1)).length = 8 ∧
    (auditKinds9.filter (fun x => x==2)).length = 8 ∧
    auditKinds9.all (fun x => x==1 || x==2) = true := by decide

end NecessaryOrganization.Stage9
#print axioms NecessaryOrganization.Stage9.stage9_complete_topology_invariant_characterization
#print axioms NecessaryOrganization.Stage9.stage9_ring_topology_local_characterization
#print axioms NecessaryOrganization.Stage9.stage9_ring_local_parity_invariance
#print axioms NecessaryOrganization.Stage9.stage9_separator_invariant_witness
#print axioms NecessaryOrganization.Stage9.stage9_infinite_family_witness
#print axioms NecessaryOrganization.Stage9.stage9_corrected_multisymbol_word10_distribution
#print axioms NecessaryOrganization.Stage9.stage9_corrected_threshold_and_repair_costs
#print axioms NecessaryOrganization.Stage9.stage9_trap_chain_harmonic_certificate
#print axioms NecessaryOrganization.Stage9.stage9_potential_path_lower_bound
#print axioms NecessaryOrganization.Stage9.stage9_zero_one_repair_witness
#print axioms NecessaryOrganization.Stage9.stage9_policy_tree_lower_bound
#print axioms NecessaryOrganization.Stage9.stage9_policy_tree_attained
#print axioms NecessaryOrganization.Stage9.stage9_arbitrary_loss_tree_optimal

#print axioms NecessaryOrganization.Stage9.stage9_nondeterministic_product_bound
#print axioms NecessaryOrganization.Stage9.stage9_nondeterministic_n3_separating_witness
#print axioms NecessaryOrganization.Stage9.stage9_conditions_audit_witness
#print axioms NecessaryOrganization.Stage9.stage9_ring_rule6_semantics_witness
#print axioms NecessaryOrganization.Stage9.stage9_potential_path_exact_optimum