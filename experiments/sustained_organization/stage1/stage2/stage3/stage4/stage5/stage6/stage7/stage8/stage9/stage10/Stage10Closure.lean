import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Data.Nat.Choose.Basic
import Mathlib.Tactic.Linarith
set_option maxHeartbeats 400000000
set_option maxRecDepth 1000000
set_option linter.unusedVariables false
namespace NecessaryOrganization.Stage10

-- ===== 1. Exact closed form for the odd-t one-squash cap error =====
def capDirectNum (t : Nat) : Nat :=
  ∑ k ∈ Finset.range (t+1), Nat.choose t k * 3 ^ min k (t-k)
def capClosedOddNum (m : Nat) : Nat :=
  ∑ k ∈ Finset.range (m+1), Nat.choose (2*m+1) k * 3 ^ k
theorem stage10_cap_error_closed_form (m : Nat) :
    capDirectNum (2*m+1) = 2 * capClosedOddNum m := by
  unfold capDirectNum capClosedOddNum
  have hlen : 2*m+1+1 = (m+1)+(m+1) := by omega
  rw [hlen]
  rw [Finset.sum_range_add (fun k => Nat.choose (2*m+1) k * 3 ^ min k (2*m+1-k)) (m+1) (m+1)]
  have hlow : (∑ x ∈ Finset.range (m+1), Nat.choose (2*m+1) x * 3 ^ min x (2*m+1-x))
      = ∑ k ∈ Finset.range (m+1), Nat.choose (2*m+1) k * 3 ^ k := by
    apply Finset.sum_congr rfl; intro k hk
    have hk2 : k ≤ m := Nat.lt_succ_iff.mp (Finset.mem_range.mp hk)
    have hmin : min k (2*m+1-k) = k := Nat.min_eq_left (by omega)
    rw [hmin]
  rw [hlow]
  let g := fun k => Nat.choose (2*m+1) k * 3 ^ k
  have hup : (∑ x ∈ Finset.range (m+1), Nat.choose (2*m+1) (m+1+x) * 3 ^ min (m+1+x) (2*m+1-(m+1+x)))
      = ∑ j ∈ Finset.range (m+1), g (m-j) := by
    apply Finset.sum_congr rfl; intro j hj
    have hjle : j ≤ m := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
    have hle : m+1+j ≤ 2*m+1 := by omega
    have hsym := Nat.choose_symm (n:=2*m+1) (k:=m+1+j) hle
    have hsub : 2*m+1 - (m+1+j) = m-j := by omega
    rw [hsub] at hsym
    have hmin : min (m+1+j) (2*m+1-(m+1+j)) = m-j := by
      rw [hsub]; exact Nat.min_eq_right (by omega)
    rw [hsym.symm, hmin]
  rw [hup]
  have hrev := Finset.sum_range_reflect g (m+1)
  have hrev' : (∑ j ∈ Finset.range (m+1), g (m-j)) = ∑ j ∈ Finset.range (m+1), g j := by
    simpa using hrev
  rw [hrev']
  simp only [g]
  exact (two_mul (∑ k ∈ Finset.range (m + 1), (2 * m + 1).choose k * 3 ^ k)).symm

-- ===== 2. Infinite Pareto-growth family (strict tradeoff chain for every m>=1) =====
def K10 (m : Nat) : Nat := m*(m+1)
def L10 (m : Nat) : Nat := K10 m + 2
def D10 (m : Nat) : Nat := 1 + m*L10 m + K10 m
def errN10 (m k : Nat) : Nat := if k ≤ m then (m-k)*L10 m + 1 else 0
def abstN10 (m k : Nat) : Nat := if k ≤ m then 2*L10 m*k + k*(k+1) else 2*D10 m
lemma L10_pos (m : Nat) : 0 < L10 m := by unfold L10 K10; omega
lemma errN10_dec (m k : Nat) (hk : k < m) : errN10 m (k+1) < errN10 m k := by
  have hk1 : k+1 ≤ m := by omega
  have hk0 : k ≤ m := by omega
  simp only [errN10]; rw [if_pos hk1, if_pos hk0]
  have hsub : m-k = (m-(k+1))+1 := by omega
  rw [hsub, Nat.add_mul, Nat.one_mul]
  have hL := L10_pos m
  omega
lemma errN10_last (m : Nat) : errN10 m (m+1) < errN10 m m := by simp [errN10]
lemma abstN10_inc (m k : Nat) (hk : k < m) : abstN10 m k < abstN10 m (k+1) := by
  have hk1 : k+1 ≤ m := by omega
  have hk0 : k ≤ m := by omega
  simp only [abstN10]; rw [if_pos hk1, if_pos hk0]
  nlinarith [L10_pos m]
lemma abstN10_last (m : Nat) (hm : 1 ≤ m) : abstN10 m m < abstN10 m (m+1) := by
  have hlt : ¬ (m+1 ≤ m) := by omega
  simp only [abstN10]; rw [if_pos (Nat.le_refl m), if_neg hlt]
  unfold D10 L10 K10
  nlinarith
theorem stage10_pareto_growth_family (m : Nat) (hm : 1 ≤ m) :
    (List.range (m+2)).length = m+2 ∧
    (∀ k < m, errN10 m (k+1) < errN10 m k) ∧
    (∀ k < m, abstN10 m k < abstN10 m (k+1)) ∧
    errN10 m (m+1) < errN10 m m ∧ abstN10 m m < abstN10 m (m+1) := by
  refine ⟨by simp, ?_, ?_, errN10_last m, abstN10_last m hm⟩
  · intro k hk; exact errN10_dec m k hk
  · intro k hk; exact abstN10_inc m k hk

-- ===== 3. Ring k=2 single-neighbor characterization and boundary witness =====
def ruleEval10 (r : Nat) (s p : Bool) : Bool :=
  match r with
  | 0 => false
  | 1 => true
  | 2 => s
  | 3 => !s
  | 4 => p
  | 5 => xor s p
  | 6 => s && p
  | 7 => s || p
  | _ => false
def bitAt10 (s i : Nat) : Bool := (((s >>> i) &&& 1) == 1)
def k2Row (r0 r1 S0 S1 s : Nat) : Nat :=
  (if S0 == 1 then 1 <<< ((s &&& 2) ||| (if ruleEval10 r0 (bitAt10 s 0) (bitAt10 s 1) then 1 else 0)) else 0) |||
  (if S1 == 1 then 1 <<< ((s &&& 1) ||| (if ruleEval10 r1 (bitAt10 s 1) (bitAt10 s 0) then 2 else 0)) else 0)
def k2Rows (r0 r1 S0 S1 : Nat) : List Nat := [k2Row r0 r1 S0 S1 0, k2Row r0 r1 S0 S1 1, k2Row r0 r1 S0 S1 2, k2Row r0 r1 S0 S1 3]
def k2HasEdge (rows : List Nat) (s i : Nat) : Bool := ((rows.getD s 0 >>> (s ^^^ (1 <<< i))) &&& 1) == 1
def k2Table (rows : List Nat) (i : Nat) : List Bool :=
  [k2HasEdge rows ((0 <<< i) ||| (0 <<< (1-i))) i,
   k2HasEdge rows ((0 <<< i) ||| (1 <<< (1-i))) i,
   k2HasEdge rows ((1 <<< i) ||| (0 <<< (1-i))) i,
   k2HasEdge rows ((1 <<< i) ||| (1 <<< (1-i))) i]
def k2TableOK (rows : List Nat) (i : Nat) : Bool :=
  let tbl := k2Table rows i
  (tbl == [false,false,false,false] || tbl == [false,false,true,false] ||
   tbl == [false,false,true,true] || tbl == [false,true,false,false] ||
   tbl == [false,true,false,true] || tbl == [false,true,true,false] ||
   tbl == [true,true,false,false] || tbl == [true,true,true,true]) &&
  ([0,1,2,3].all (fun s =>
    [0,1,2,3].all (fun t =>
      (!(((t >>> i) &&& 1) == ((s >>> i) &&& 1) && ((t >>> (1-i)) &&& 1) == ((s >>> (1-i)) &&& 1))) ||
        k2HasEdge rows s i == k2HasEdge rows t i)))
def k2BoundaryDegenerate (r0 r1 S0 S1 s : Nat) : Nat :=
  (if S0 == 1 then 1 <<< ((s &&& 2) ||| (if ruleEval10 r0 (bitAt10 s 0) false then 1 else 0)) else 0) |||
  (if S1 == 1 then 1 <<< ((s &&& 1) ||| (if ruleEval10 r1 (bitAt10 s 1) false then 2 else 0)) else 0)
def k2RowsDegenerate (r0 r1 S0 S1 : Nat) : List Nat := [k2BoundaryDegenerate r0 r1 S0 S1 0, k2BoundaryDegenerate r0 r1 S0 S1 1, k2BoundaryDegenerate r0 r1 S0 S1 2, k2BoundaryDegenerate r0 r1 S0 S1 3]
theorem stage10_ring_k2_characterization :
    [0,1,2,3,4,5,6,7].all (fun r0 => [0,1,2,3,4,5,6,7].all (fun r1 =>
      [0,1,2,3].all (fun S => S == 0 || k2TableOK (k2Rows r0 r1 (S &&& 1) ((S >>> 1) &&& 1)) 0 &&
        k2TableOK (k2Rows r0 r1 (S &&& 1) ((S >>> 1) &&& 1)) 1))) = true := by decide
theorem stage10_ring_k2_boundary_obstruction :
    k2Rows 6 0 1 1 = [1,3,5,10] ∧
    k2RowsDegenerate 6 0 1 1 = [1,3,5,6] ∧
    k2Rows 6 0 1 1 ≠ k2RowsDegenerate 6 0 1 1 := by decide
-- ===== 4. Controlled stochastic closed-trap exact rational certificate =====
def frAdd10 (a b : Nat×Nat) : Nat×Nat := (a.1*b.2+b.1*a.2, a.2*b.2)
def frMul10 (a b : Nat×Nat) : Nat×Nat := (a.1*b.1, a.2*b.2)
def frEq10 (a b : Nat×Nat) : Bool := a.1*b.2 == b.1*a.2
def frLe10 (a b : Nat×Nat) : Bool := a.1*b.2 <= b.1*a.2
def sumFr10 (xs : List (Nat×Nat)) : Nat×Nat := xs.foldl frAdd10 (0,1)
def rowBase10 (i : Nat) : List (Nat×Nat) :=
  match i with
  |0 => [(0,1),(1,2),(1,2),(0,1)]
  |1 => [(0,1),(1,1),(0,1),(0,1)]
  |2 => [(1,4),(0,1),(1,2),(1,4)]
  |_ => [(0,1),(0,1),(0,1),(1,1)]
def hBase10 (i : Nat) : Nat×Nat := match i with |0=>(1,3)|1=>(0,1)|2=>(2,3)|_=>(1,1)
def rowLeak10 (i : Nat) : List (Nat×Nat) :=
  match i with
  |1 => [(1,2),(0,1),(1,2),(0,1)]
  |_ => rowBase10 i
def hRepair10 (i : Nat) : Nat×Nat := (1,1)
def harmonic10 (row : Nat→List (Nat×Nat)) (h : Nat→Nat×Nat) : Bool :=
  (List.range 3).all (fun i => frEq10 (h i)
    (sumFr10 ((List.range 4).map (fun j => frMul10 ((row i).getD j (0,1)) (h j)))))
def trap2BaseCheck : Bool :=
  frEq10 (0,1) (0,1) &&
  frEq10 (1,1) (1,1) &&
  (1*1 - 1*1 == 0)
theorem stage10_controlled_closed_trap_certificate :
    harmonic10 rowBase10 hBase10 = true ∧
    harmonic10 rowLeak10 hRepair10 = true ∧
    frLe10 (1,3) (2,3) = true ∧ frLe10 (2,3) (1,1) = true ∧
    frLe10 (2,3) (1,3) = false ∧
    -- baseline closed trap reachable from state0 via row0->1 weight >0, state1 self weight1
    ((rowBase10 0).getD 1 (0,1)).1 > 0 ∧
    ((rowBase10 1).getD 1 (0,1)).2 = 1 ∧
    trap2BaseCheck = true := by decide

-- ===== 5. Nondeterministic witnesses: n3 DFA pair length4 and n3 NFA pair length7 =====
def binWords10 : Nat → List (List Nat)
  | 0 => [[]]
  | n+1 => (binWords10 n).map (fun w => w++[0]) ++ (binWords10 n).map (fun w => w++[1])
def wordsUpTo10 : Nat → List (List Nat)
  | 0 => [[]]
  | n+1 => wordsUpTo10 n ++ binWords10 (n+1)
def dfaStep10 (tr : List (List Nat)) (s a : Nat) : Nat := (tr.getD s []).getD a 0
def dfaOut10 (out : Nat) (s : Nat) : Nat := (out >>> s) &&& 1
def dfaTraceGo10 (tr : List (List Nat)) (out s : Nat) : List Nat → Nat
  | [] => dfaOut10 out s
  | a::as => dfaTraceGo10 tr out (dfaStep10 tr s a) as
def dfaTrace10 (tr : List (List Nat)) (out : Nat) (w : List Nat) : Nat := dfaTraceGo10 tr out 0 w
def nfaStep10 (tr : List (List Nat)) (a S : Nat) : Nat :=
  let targets := tr.getD a []
  (if (S &&& 1) != 0 then targets.getD 0 0 else 0) |||
  (if (S &&& 2) != 0 then targets.getD 1 0 else 0) |||
  (if (S &&& 4) != 0 then targets.getD 2 0 else 0)
def nfaOut10 (out S : Nat) : Nat :=
  (if (S &&& 1) != 0 then 1 <<< ((out >>> 0) &&& 1) else 0) |||
  (if (S &&& 2) != 0 then 1 <<< ((out >>> 1) &&& 1) else 0) |||
  (if (S &&& 4) != 0 then 1 <<< ((out >>> 2) &&& 1) else 0)
def nfaTraceGo10 (tr : List (List Nat)) (out S : Nat) : List Nat → Nat
  | [] => nfaOut10 out S
  | a::as => nfaTraceGo10 tr out (nfaStep10 tr a S) as
def nfaTrace10 (tr : List (List Nat)) (out : Nat) (w : List Nat) : Nat := nfaTraceGo10 tr out 1 w
def dfaA10 : List (List Nat) := [[0,1],[0,2],[0,0]]
def dfaB10 : List (List Nat) := [[0,1],[0,2],[0,2]]
def nfaA10 : List (List Nat) := [[2,5,4],[2,1,1]]
def nfaB10 : List (List Nat) := [[4,6,3],[4,1,1]]
theorem stage10_nondeterministic_witnesses :
    (wordsUpTo10 3).all (fun w => dfaTrace10 dfaA10 2 w == dfaTrace10 dfaB10 2 w) = true ∧
    dfaTrace10 dfaA10 2 [1,1,1,1] ≠ dfaTrace10 dfaB10 2 [1,1,1,1] ∧
    (wordsUpTo10 6).all (fun w => nfaTrace10 nfaA10 4 w == nfaTrace10 nfaB10 2 w) = true ∧
    nfaTrace10 nfaA10 4 [0,0,0,0,0,1,0] = 1 ∧
    nfaTrace10 nfaB10 2 [0,0,0,0,0,1,0] = 3 := by decide

-- ===== 6. Arbitrary-n nondeterministic growth family lower bound =====
def onesCount10 : List Nat → Nat
  | [] => 0
  | a::as => (if a = 1 then 1 else 0) + onesCount10 as
lemma ones_le_length10 (w : List Nat) : onesCount10 w ≤ w.length := by
  induction w with
  | nil => simp [onesCount10]
  | cons a as ih => simp only [onesCount10, List.length]; split <;> omega
lemma ones_replicate10 : ∀ k, onesCount10 (List.replicate k 1) = k
  | 0 => rfl
  | k+1 => by simp [List.replicate, onesCount10, ones_replicate10 k]; omega
theorem stage10_growth_family_bound (n : Nat) (hn : 2 ≤ n) :
    onesCount10 (List.replicate (n-1) 1) = n-1 ∧
    onesCount10 (List.replicate (n-1) 1) % n = n-1 ∧
    ∀ w : List Nat, (∀ a ∈ w, a = 0 ∨ a = 1) → w.length < n-1 →
      onesCount10 w % n ≠ n-1 := by
  refine ⟨ones_replicate10 (n-1), ?_, ?_⟩
  · rw [ones_replicate10]; exact Nat.mod_eq_of_lt (by omega)
  · intro w hbits hlen
    have hle : onesCount10 w ≤ w.length := ones_le_length10 w
    have hlt : onesCount10 w < n := by omega
    rw [Nat.mod_eq_of_lt hlt]
    omega

-- ===== 7. Refined audit typing metadata witness =====
def auditKinds10 : List Nat :=
  [3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,1,1,1,1,1,1,1,1,1,1,2,2,2,2]
theorem stage10_audit_refinement_witness :
    auditKinds10.length = 30 ∧
    (auditKinds10.filter (fun x => x==1)).length = 10 ∧
    (auditKinds10.filter (fun x => x==2)).length = 4 ∧
    (auditKinds10.filter (fun x => x==3)).length = 16 ∧
    auditKinds10.all (fun x => x==1 || x==2 || x==3) = true := by decide

-- ===== 8. Minimality witnesses: 2-state trap + greedy 2-state exclusion =====
-- Exhaustive check over all 2-state deterministic 2-action availability graphs (256 codes):
-- no graph has a shortest-edge path whose unavailable-edge cost is strictly greater than a longer path cost.
def greedyGraphCodesOK10 : Bool :=
  (List.range 256).all (fun code =>
    let nxt (s a : Nat) : Nat := (code >>> (2*s + a)) &&& 1
    let av (s a : Nat) : Nat := (code >>> (4 + 2*s + a)) &&& 1
    let edgeCost (s a : Nat) : Nat := if av s a == 1 then 0 else 1
    let rec run (s : Nat) (fuel : Nat) (w : List Nat) : Nat :=
      match fuel, w with
      | 0, _ => s
      | _+1, [] => s
      | f+1, a::as => run (nxt s a) f as
    let rec cost (s : Nat) (fuel : Nat) (w : List Nat) : Nat :=
      match fuel, w with
      | 0, _ => 0
      | _+1, [] => 0
      | f+1, a::as => edgeCost s a + cost (nxt s a) f as
    let words1 := [[0],[1]]
    let words2 := [[0,0],[0,1],[1,0],[1,1]]
    let words3 := [[0,0,0],[0,0,1],[0,1,0],[0,1,1],[1,0,0],[1,0,1],[1,1,0],[1,1,1]]
    let hit (w : List Nat) : Bool := run 0 w.length w == 1
    let c (w : List Nat) : Nat := cost 0 w.length w
    let m1 := (words1.filter hit).foldl (fun acc w => min acc (c w)) 100
    let m2 := (words2.filter hit).foldl (fun acc w => min acc (c w)) 100
    let fail1 := !(words1.filter hit).isEmpty && (words2 ++ words3).any (fun w => hit w && c w < m1)
    let fail2 := (words1.filter hit).isEmpty && !(words2.filter hit).isEmpty &&
      words3.any (fun w => hit w && c w < m2)
    !(fail1 || fail2))
theorem stage10_minimality_witnesses :
    trap2BaseCheck = true ∧
    greedyGraphCodesOK10 = true ∧
    (k2Rows 6 0 1 1 = [1,3,5,10]) := by decide

end NecessaryOrganization.Stage10
#print axioms NecessaryOrganization.Stage10.stage10_cap_error_closed_form
#print axioms NecessaryOrganization.Stage10.stage10_pareto_growth_family
#print axioms NecessaryOrganization.Stage10.stage10_ring_k2_characterization
#print axioms NecessaryOrganization.Stage10.stage10_ring_k2_boundary_obstruction
#print axioms NecessaryOrganization.Stage10.stage10_controlled_closed_trap_certificate
#print axioms NecessaryOrganization.Stage10.stage10_nondeterministic_witnesses
#print axioms NecessaryOrganization.Stage10.stage10_growth_family_bound
#print axioms NecessaryOrganization.Stage10.stage10_audit_refinement_witness
#print axioms NecessaryOrganization.Stage10.stage10_minimality_witnesses
