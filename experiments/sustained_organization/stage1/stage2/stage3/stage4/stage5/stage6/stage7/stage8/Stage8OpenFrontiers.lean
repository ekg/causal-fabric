import Init
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000
set_option linter.unusedVariables false
namespace NecessaryOrganization.Stage8

def sumN : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n+1, f => f 0 + sumN n (fun i => f (i+1))
theorem sumN_add (n : Nat) : ∀ (f g : Nat → Nat), sumN n (fun i => f i + g i) = sumN n f + sumN n g := by
  induction n with
  | zero => intro f g; simp [sumN]
  | succ n ih =>
    intro f g
    simp only [sumN]
    rw [ih (fun i => f (i+1)) (fun i => g (i+1))]
    simp [Nat.add_assoc, Nat.add_left_comm]
theorem sumN_mul_left (n : Nat) : ∀ (c : Nat) (f : Nat → Nat), sumN n (fun i => c * f i) = c * sumN n f := by
  induction n with
  | zero => intro c f; simp [sumN]
  | succ n ih =>
    intro c f
    simp only [sumN]
    rw [ih c (fun i => f (i+1)), Nat.left_distrib]
theorem sumN_mul_right (n : Nat) : ∀ (c : Nat) (f : Nat → Nat), sumN n (fun i => f i * c) = sumN n f * c := by
  induction n with
  | zero => intro c f; simp [sumN]
  | succ n ih =>
    intro c f
    simp only [sumN]
    rw [ih c (fun i => f (i+1)), Nat.right_distrib]
def prodN : Nat → (Nat → Nat) → Nat
  | 0, _ => 1
  | n+1, f => f 0 * prodN n (fun i => f (i+1))
theorem prodN_dvd_member (N : Nat) : ∀ (i : Nat), i < N → ∀ (f : Nat → Nat), f i ∣ prodN N f := by
  induction N with
  | zero => intro i hi f; exact absurd hi (Nat.not_lt_zero i)
  | succ n ih =>
    intro i hi f
    cases i with
    | zero => exact Nat.dvd_mul_right (f 0) (prodN n (fun i => f (i+1)))
    | succ k =>
      have hk : k < n := Nat.lt_of_succ_lt_succ hi
      have h1 : f (k+1) ∣ prodN n (fun j => f (j+1)) := by
        simpa using ih k hk (fun j => f (j+1))
      exact Nat.dvd_trans h1 (Nat.dvd_mul_left (prodN n (fun j => f (j+1))) (f 0))
def rowSum (N : Nat) (W : Nat → Nat → Nat) (i : Nat) : Nat := sumN N (fun j => W i j)
def prodRowSums (N : Nat) (W : Nat → Nat → Nat) : Nat := prodN N (fun i => rowSum N W i)
def scaleW (N : Nat) (W : Nat → Nat → Nat) (L i j : Nat) : Nat := W i j * (L / rowSum N W i)
theorem rowSum_scaleW_eq (N : Nat) (W : Nat → Nat → Nat) (i : Nat)
    (hdiv : rowSum N W i ∣ prodRowSums N W) :
    rowSum N (scaleW N W (prodRowSums N W)) i = prodRowSums N W := by
  let L := prodRowSums N W
  let S := rowSum N W i
  have hmul : sumN N (fun j => scaleW N W L i j) = sumN N (fun j => (L / S) * W i j) := by
    apply congrArg (sumN N); funext j; simp [scaleW, S, Nat.mul_comm]
  have hS : (L / S) * S = L := by
    rw [Nat.mul_comm]; exact Nat.mul_div_cancel' hdiv
  have : sumN N (fun j => scaleW N W L i j) = L := by
    rw [hmul, sumN_mul_left]
    simpa [S, rowSum] using hS
  simpa [rowSum, L] using this
theorem scaleW_cross (N : Nat) (W : Nat → Nat → Nat) (i j : Nat)
    (hdiv : rowSum N W i ∣ prodRowSums N W) :
    scaleW N W (prodRowSums N W) i j * rowSum N W i = W i j * prodRowSums N W := by
  unfold scaleW
  have hS : (prodRowSums N W / rowSum N W i) * rowSum N W i = prodRowSums N W := by
    rw [Nat.mul_comm]; exact Nat.mul_div_cancel' hdiv
  rw [Nat.mul_assoc, hS]
theorem stage8_nat_scaling (N : Nat) (W : Nat → Nat → Nat) :
    (∀ i, i < N → rowSum N W i ∣ prodRowSums N W) ∧
    (∀ i, i < N → rowSum N (scaleW N W (prodRowSums N W)) i = prodRowSums N W) ∧
    (∀ i j, i < N → j < N → scaleW N W (prodRowSums N W) i j * rowSum N W i = W i j * prodRowSums N W) := by
  have hdiv : ∀ i, i < N → rowSum N W i ∣ prodRowSums N W := fun i hi => prodN_dvd_member N i hi (fun k => rowSum N W k)
  exact ⟨hdiv, fun i hi => rowSum_scaleW_eq N W i (hdiv i hi), fun i j hi hj => scaleW_cross N W i j (hdiv i hi)⟩

def prodN2 (N : Nat) (den : Nat → Nat → Nat) : Nat := prodN N (fun i => prodN N (fun j => den i j))
theorem prodN2_dvd (N : Nat) (den : Nat → Nat → Nat) :
    ∀ (i j : Nat), i < N → j < N → den i j ∣ prodN2 N den := by
  intro i j hi hj
  have h1 : den i j ∣ prodN N (fun l => den i l) := prodN_dvd_member N j hj (fun l => den i l)
  have h2 : prodN N (fun l => den i l) ∣ prodN2 N den := prodN_dvd_member N i hi (fun k => prodN N (fun l => den k l))
  exact Nat.dvd_trans h1 h2
def clearW (N : Nat) (num den : Nat → Nat → Nat) (D i j : Nat) : Nat := num i j * (D / den i j)
theorem clearW_cross (N : Nat) (num den : Nat → Nat → Nat) (D i j : Nat)
    (hdiv : den i j ∣ D) : clearW N num den D i j * den i j = num i j * D := by
  unfold clearW
  rw [Nat.mul_assoc]
  have h : D / den i j * den i j = D := by
    rw [Nat.mul_comm]; exact Nat.mul_div_cancel' hdiv
  rw [h]
theorem stage8_rational_clearing_and_scaling (N : Nat) (num den : Nat → Nat → Nat)
    (hden : ∀ i j, i < N → j < N → 0 < den i j) :
    let D := prodN2 N den
    let W := clearW N num den D
    let L := prodRowSums N W
    (∀ i j, i < N → j < N → den i j ∣ D ∧ clearW N num den D i j * den i j = num i j * D) ∧
    (∀ i, i < N → rowSum N W i ∣ L) ∧
    (∀ i, i < N → rowSum N (scaleW N W L) i = L) ∧
    (∀ i j, i < N → j < N → scaleW N W L i j * den i j * rowSum N W i = num i j * D * L) := by
  intro D W L
  have hdiv2 : ∀ i j, i < N → j < N → den i j ∣ D := fun i j hi hj => prodN2_dvd N den i j hi hj
  have hclear : ∀ i j, i < N → j < N → clearW N num den D i j * den i j = num i j * D :=
    fun i j hi hj => clearW_cross N num den D i j (hdiv2 i j hi hj)
  refine ⟨fun i j hi hj => ⟨hdiv2 i j hi hj, hclear i j hi hj⟩, ?_, ?_, ?_⟩
  · have hs := stage8_nat_scaling N W
    intro i hi; exact hs.1 i hi
  · intro i hi
    have hs := stage8_nat_scaling N W
    exact hs.2.1 i hi
  · intro i j hi hj
    have hs := stage8_nat_scaling N W
    have hz := hs.2.2 i j hi hj
    have hc := hclear i j hi hj
    calc scaleW N W L i j * den i j * rowSum N W i
        = (scaleW N W L i j * rowSum N W i) * den i j := by
          rw [Nat.mul_assoc, Nat.mul_comm (den i j) (rowSum N W i), ← Nat.mul_assoc]
      _ = (W i j * L) * den i j := by rw [hz]
      _ = (W i j * den i j) * L := by
          rw [Nat.mul_assoc, Nat.mul_comm (L) (den i j), ← Nat.mul_assoc]
      _ = (num i j * D) * L := by rw [hc]

def hitW (D L : Nat) (W : Nat → Nat → Nat) (V : Nat → Bool) : Nat → Nat → Nat
  | 0, s => if V s then 1 else 0
  | n+1, s => if V s then L^(n+1) else sumN D (fun v => W s v * hitW D L W V n v)
def missW (D L : Nat) (W : Nat → Nat → Nat) (V : Nat → Bool) : Nat → Nat → Nat
  | 0, s => if V s then 0 else 1
  | n+1, s => if V s then 0 else sumN D (fun v => W s v * missW D L W V n v)
theorem hit_miss_complement (D L : Nat) (W : Nat → Nat → Nat) (V : Nat → Bool)
    (hrow : ∀ s, sumN D (fun v => W s v) = L) :
    ∀ n s, hitW D L W V n s + missW D L W V n s = L^n := by
  intro n
  induction n with
  | zero =>
    intro s
    by_cases h : V s <;> simp [hitW, missW, h, Nat.pow_zero]
  | succ n ih =>
    intro s
    by_cases h : V s
    · simp [hitW, missW, h, Nat.pow_succ]
    · simp only [hitW, missW, Bool.not_eq_true'] at h ⊢
      -- V s false; step sums
      simp only [hitW, missW, if_neg h]
      have h1 : sumN D (fun v => W s v * hitW D L W V n v) + sumN D (fun v => W s v * missW D L W V n v)
          = sumN D (fun v => W s v * (hitW D L W V n v + missW D L W V n v)) := by
        rw [← sumN_add]
        apply congrArg (sumN D)
        funext v; rw [Nat.left_distrib]
      rw [h1]
      have h2 : (fun v => W s v * (hitW D L W V n v + missW D L W V n v)) = (fun v => W s v * L^n) := by
        funext v; rw [ih v]
      rw [h2]
      have h3 : (fun v => W s v * L^n) = (fun v => L^n * W s v) := by funext v; rw [Nat.mul_comm]
      rw [h3, sumN_mul_left, hrow s, Nat.pow_succ, Nat.mul_comm]


-- Complete topology flip table derived from raw 8-rule table
def ruleEval8 (r : Nat) (s p : Bool) : Bool :=
  match r with
  |0 => false |1 => true |2 => s |3 => !s |4 => p |5 => xor s p |6 => s && p |7 => s || p |_ => false
def flipRule8 (r : Nat) (self totalParity : Bool) : Bool :=
  (ruleEval8 r self (xor totalParity self)) != self
def flipTableOf8 (r : Nat) : List Bool :=
  [flipRule8 r false false, flipRule8 r false true, flipRule8 r true false, flipRule8 r true true]
def allDistinct8 (l : List (List Bool)) : Bool :=
  match l with
  | [] => true
  | x::xs => (!xs.contains x) && allDistinct8 xs
theorem stage8_flip_function_table_distinct :
    ((List.range 8).map flipTableOf8).length = 8 ∧
    allDistinct8 ((List.range 8).map flipTableOf8) = true := by decide
-- parametric complete-topology flip characterization for arbitrary k
abbrev BV8 (k : Nat) := Fin k → Bool
def bitParity8 (k : Nat) (x : BV8 k) : Bool :=
  (List.finRange k).foldl (fun acc i => xor acc (x i)) false
def flipVec8 (k : Nat) (i : Fin k) (x : BV8 k) : BV8 k :=
  fun j => if j = i then !(x j) else x j
def completeStep8 (k : Nat) (rules : Fin k → Nat) (i : Fin k) (x : BV8 k) : BV8 k :=
  if flipRule8 (rules i) (x i) (bitParity8 k x) then flipVec8 k i x else x
def completeRel8 (k : Nat) (rules : Fin k → Nat) (S : Fin k → Bool) (x y : BV8 k) : Prop :=
  (y = x ∧ ∃ i, S i = true ∧ flipRule8 (rules i) (x i) (bitParity8 k x) = false) ∨
  (∃ i, S i = true ∧ flipRule8 (rules i) (x i) (bitParity8 k x) = true ∧ y = flipVec8 k i x)
theorem completeStep8_eq_flip (k : Nat) (rules : Fin k → Nat) (i : Fin k) (x : BV8 k) :
    completeStep8 k rules i x =
      (if flipRule8 (rules i) (x i) (bitParity8 k x) then flipVec8 k i x else x) := rfl
theorem stage8_complete_topology_flip_characterization (k : Nat) (rules : Fin k → Nat)
    (S : Fin k → Bool) (x y : BV8 k) :
    (∃ i, S i = true ∧ y = completeStep8 k rules i x) ↔ completeRel8 k rules S x y := by
  constructor
  · rintro ⟨i, hiS, hy⟩
    by_cases hf : flipRule8 (rules i) (x i) (bitParity8 k x) = true
    · right
      refine ⟨i, hiS, hf, ?_⟩
      rw [completeStep8_eq_flip, if_pos hf] at hy
      exact hy
    · have hf' : flipRule8 (rules i) (x i) (bitParity8 k x) = false := by
        cases h : flipRule8 (rules i) (x i) (bitParity8 k x) <;> simp_all
      left
      refine ⟨?_, i, hiS, hf'⟩
      rw [completeStep8_eq_flip, if_neg (by simp [hf'])] at hy
      exact hy
  · rintro (⟨hyx, i, hiS, hf⟩ | ⟨i, hiS, hf, hflip⟩)
    · refine ⟨i, hiS, ?_⟩
      rw [hyx, completeStep8_eq_flip]
      simp [hf]
    · refine ⟨i, hiS, ?_⟩
      rw [hflip, completeStep8_eq_flip, if_pos hf]
theorem flipVec8_ne (k : Nat) (i : Fin k) (x : BV8 k) : flipVec8 k i x ≠ x := by
  intro h
  have hi := congrFun h i
  simp [flipVec8] at hi
theorem flipVec8_eq_iff (k : Nat) (i j : Fin k) (x : BV8 k) :
    flipVec8 k i x = flipVec8 k j x ↔ i = j := by
  constructor
  · intro h
    by_cases hij : i = j
    · exact hij
    · have hval := congrFun h i
      simp [flipVec8, hij] at hval
  · intro h; subst h; rfl
theorem completeRel8_at_flip (k : Nat) (rules : Fin k → Nat) (S : Fin k → Bool) (x : BV8 k) (i : Fin k) :
    completeRel8 k rules S x (flipVec8 k i x) ↔
      (S i = true ∧ flipRule8 (rules i) (x i) (bitParity8 k x) = true) := by
  constructor
  · rintro (⟨h, _⟩ | ⟨j, hj, hf, hflip⟩)
    · exact absurd h (flipVec8_ne k i x)
    · have hji : i = j := (flipVec8_eq_iff k i j x).mp hflip
      subst hji
      exact ⟨hj, hf⟩
  · rintro ⟨hi, hf⟩
    right; exact ⟨i, hi, hf, rfl⟩
theorem completeRel8_flip_invariant (k : Nat) (rules : Fin k → Nat) (S : Fin k → Bool)
    (x x' : BV8 k) (i : Fin k) (hb : x i = x' i) (hp : bitParity8 k x = bitParity8 k x') :
    completeRel8 k rules S x (flipVec8 k i x) ↔
      completeRel8 k rules S x' (flipVec8 k i x') := by
  rw [completeRel8_at_flip, completeRel8_at_flip, hb, hp]
-- ring async relation actual simulator for arbitrary k (bounded checks)
def bit8 (s i : Nat) : Bool := (((s >>> i) &&& 1) == 1)
def ringNb8 (k i : Nat) : List Nat :=
  if k == 2 then [1-i] else
    let a := (i + k - 1) % k; let b := (i+1) % k
    if a == b then [a] else if a < b then [a,b] else [b,a]
def completeNb8 (k i : Nat) : List Nat := (List.range k).filter (fun j => j != i)
def parBits8 (s : Nat) : List Nat → Bool
  | [] => false
  | j::js => xor (bit8 s j) (parBits8 s js)
def setBitAt8 (k s i : Nat) (bit : Bool) : Nat :=
  let mask := ((1 <<< k) - 1) - (1 <<< i)
  if bit then (s &&& mask) ||| (1 <<< i) else s &&& mask
def rowWithNb8 (nb : Nat → List Nat) (rules S : List Nat) (k s : Nat) : Nat :=
  (List.range k).foldl (fun mask i =>
    if S.getD i 0 == 1 then
      let bit := ruleEval8 (rules.getD i 0) (bit8 s i) (parBits8 s (nb i))
      mask ||| (1 <<< setBitAt8 k s i bit)
    else mask) 0
def asyncRowsRing8 (k : Nat) (rules S : List Nat) : List Nat :=
  (List.range (1 <<< k)).map (fun s => rowWithNb8 (fun i => ringNb8 k i) rules S k s)
def asyncRowsComplete8 (k : Nat) (rules S : List Nat) : List Nat :=
  (List.range (1 <<< k)).map (fun s => rowWithNb8 (fun i => completeNb8 k i) rules S k s)
def sepRows8 : List Nat := [1,2,9,8,16,32,192,160,768,512,1280,2048,12288,8192,16384,40960]
theorem stage8_ring_separator_rows_derived :
    asyncRowsRing8 4 [7,6,0,0] [1,1,0,0] = sepRows8 := by decide
def selfLoops8 (N : Nat) : List Nat := (List.range N).map (fun s => 1 <<< s)
theorem stage8_infinite_family_actual_async_rows :
    asyncRowsRing8 2 [2,2] [1,1] = selfLoops8 4 ∧
    asyncRowsRing8 3 [2,2,2] [1,1,1] = selfLoops8 8 ∧
    asyncRowsRing8 4 [2,2,2,2] [1,1,1,1] = selfLoops8 16 ∧
    asyncRowsRing8 2 [0,0] [1,1] = [1,3,5,6] := by decide
def hasEdgeBit8 (rows : List Nat) (s t : Nat) : Bool :=
  (((rows.getD s 0 >>> t) &&& 1) == 1)
theorem stage8_separator_complete_invariant_violation :
    hasEdgeBit8 sepRows8 0 1 = false ∧ hasEdgeBit8 sepRows8 6 7 = true := by decide
def vecOfNat4 (s : Nat) : BV8 4 := fun i => (((s >>> i.val) &&& 1) == 1)
def rel4Bool8 (rows : List Nat) (s t : Nat) : Bool := ((rows.getD s 0 >>> t) &&& 1) == 1
def rel4Prop (rows : List Nat) (s t : Nat) : Prop := rel4Bool8 rows s t = true
def completeGenerated4 (rows : List Nat) : Prop :=
  ∃ rules : Fin 4 → Nat, ∃ S : Fin 4 → Bool,
    ∀ s t : Nat, s < 16 → t < 16 →
      (rel4Prop rows s t ↔ completeRel8 4 rules S (vecOfNat4 s) (vecOfNat4 t))
theorem stage8_separator_not_complete_generated : ¬ completeGenerated4 sepRows8 := by
  rintro ⟨rules, S, heq⟩
  have h0b : rel4Bool8 sepRows8 0 1 = false := by decide
  have h6b : rel4Bool8 sepRows8 6 7 = true := by decide
  have h0 : ¬ rel4Prop sepRows8 0 1 := by unfold rel4Prop; rw [h0b]; simp
  have h6 : rel4Prop sepRows8 6 7 := by unfold rel4Prop; rw [h6b]
  have hc0 : ¬ completeRel8 4 rules S (vecOfNat4 0) (vecOfNat4 1) := by
    intro h; exact h0 ((heq 0 1 (by decide) (by decide)).mpr h)
  have hc6 : completeRel8 4 rules S (vecOfNat4 6) (vecOfNat4 7) :=
    (heq 6 7 (by decide) (by decide)).mp h6
  have fin4 : ∀ j : Fin 4, j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 := by decide
  have hv0 : vecOfNat4 0 = (fun _ : Fin 4 => false) := by
    funext j; rcases fin4 j with h|h|h|h <;> subst h <;> rfl
  have hv6 : vecOfNat4 6 = (fun j : Fin 4 => if j.val = 1 ∨ j.val = 2 then true else false) := by
    funext j; rcases fin4 j with h|h|h|h <;> subst h <;> rfl
  have hv1 : vecOfNat4 1 = flipVec8 4 0 (vecOfNat4 0) := by
    funext j; rcases fin4 j with h|h|h|h <;> subst h <;> rfl
  have hv7 : vecOfNat4 7 = flipVec8 4 0 (vecOfNat4 6) := by
    funext j; rcases fin4 j with h|h|h|h <;> subst h <;> rfl
  have hb : (vecOfNat4 0) (0 : Fin 4) = (vecOfNat4 6) (0 : Fin 4) := by decide
  have hp : bitParity8 4 (vecOfNat4 0) = bitParity8 4 (vecOfNat4 6) := by decide
  have hinv := completeRel8_flip_invariant 4 rules S (vecOfNat4 0) (vecOfNat4 6) 0 hb hp
  rw [← hv1, ← hv7] at hinv
  exact hc0 (hinv.mpr hc6)
-- nondeterministic subset criterion (concrete encoding plus general closed-invariant criterion)
def nfaTrans8 (code : Nat) (act s : Nat) : Nat := ((code >>> (4*act + 2*s)) &&& 3)
def nfaOut8 (outcode : Nat) (s : Nat) : Nat := ((outcode >>> s) &&& 1)
def outMask8 (outcode : Nat) (S : Nat) : Nat :=
  (if (S &&& 1) == 1 then (1 <<< nfaOut8 outcode 0) else 0) |||
  (if (S &&& 2) == 2 then (1 <<< nfaOut8 outcode 1) else 0)
def subsetStep8 (code act S : Nat) : Nat :=
  (if (S &&& 1) == 1 then nfaTrans8 code act 0 else 0) |||
  (if (S &&& 2) == 2 then nfaTrans8 code act 1 else 0)
theorem stage8_nondeterministic_subset_bound_witness :
    subsetStep8 0 0 1 = 0 ∧ subsetStep8 0 1 1 = 0 ∧
    outMask8 1 1 = 2 ∧ outMask8 2 1 = 1 := by decide
-- general closed invariant criterion for trace equivalence of finite-state machines
def memNat8 (x : Nat) (l : List Nat) : Bool := l.any (fun y => y == x)
def memPair8 (q : Nat × Nat) (l : List (Nat × Nat)) : Bool :=
  l.any (fun p => (p.1 == q.1) && (p.2 == q.2))
def closedInv8 (outA outB : Nat → Nat) (stepA stepB : Nat → Nat → Nat)
    (alph : List Nat) (L : List (Nat × Nat)) : Bool :=
  L.all (fun p => (outA p.1 == outB p.2) &&
    alph.all (fun a => memPair8 (stepA a p.1, stepB a p.2) L))
theorem memNat8_sound (x : Nat) (l : List Nat) (h : memNat8 x l = true) : x ∈ l := by
  induction l with
  | nil => simp [memNat8] at h
  | cons y ys ih =>
    simp [memNat8, List.any, Bool.or_eq_true] at h
    rcases h with hxy | hys
    · have hxy' : x = y := hxy.symm
      rw [hxy']; simp
    · exact List.mem_cons.mpr (Or.inr hys)
theorem memPair8_sound (q : Nat × Nat) (l : List (Nat × Nat))
    (h : memPair8 q l = true) : q ∈ l := by
  induction l with
  | nil => simp [memPair8] at h
  | cons p ps ih =>
    simp [memPair8, List.any, Bool.and_eq_true, Bool.or_eq_true] at h
    rcases h with hp | hps
    · rcases hp with ⟨h1, h2⟩
      have hq : q = p := by
        apply Prod.ext
        · exact h1.symm
        · exact h2.symm
      rw [hq]; simp
    · exact List.mem_cons.mpr (Or.inr hps)
theorem list_all_bool {α : Type} (l : List α) (f : α → Bool) (h : l.all f = true) :
    ∀ x ∈ l, f x = true := by
  induction l with
  | nil => intro x hx; cases hx
  | cons y ys ih =>
    intro x hx
    simp only [List.all, Bool.and_eq_true] at h
    rcases h with ⟨hy, hys⟩
    rcases List.mem_cons.mp hx with hxy | hmem
    · rw [hxy]; exact hy
    · exact ih hys x hmem
theorem stage8_closed_invariant_equivalence_sound
    (outA outB : Nat → Nat) (stepA stepB : Nat → Nat → Nat)
    (alph : List Nat) (L : List (Nat × Nat)) (S T : Nat)
    (hclosed : closedInv8 outA outB stepA stepB alph L = true)
    (hinit : (S, T) ∈ L) :
    ∀ (word : List Nat), (∀ a ∈ word, a ∈ alph) →
      outA (List.foldl (fun p a => (stepA a p.1, stepB a p.2)) (S, T) word).1 =
      outB (List.foldl (fun p a => (stepA a p.1, stepB a p.2)) (S, T) word).2 := by
  intro word
  induction word generalizing S T with
  | nil =>
    intro _
    have hp := list_all_bool L _ hclosed (S,T) hinit
    have hp1 : (outA S == outB T) = true := by
      have h' := hp; simp only [Bool.and_eq_true] at h'; exact h'.1
    exact beq_iff_eq.mp hp1
  | cons a w ih =>
    intro ha
    have hpa : a ∈ alph := ha a (by simp)
    have hp := list_all_bool L _ hclosed (S,T) hinit
    have hp2 : (alph.all (fun a => memPair8 (stepA a S, stepB a T) L)) = true := by
      have h' := hp; simp only [Bool.and_eq_true] at h'; exact h'.2
    have hst : memPair8 (stepA a S, stepB a T) L = true :=
      list_all_bool alph _ hp2 a hpa
    have hstep : (stepA a S, stepB a T) ∈ L := memPair8_sound _ _ hst
    have hrest := ih (stepA a S) (stepB a T) hstep (fun b hb => ha b (by simp [hb]))
    simpa [List.foldl] using hrest
-- repeating query actual n12 machine traces and Hamming derivation
def dA8 (s a : Nat) : Nat :=
  match s,a with
  |0,0=>1|0,1=>2|1,0=>0|1,1=>2|2,0=>3|2,1=>1|3,0=>4|3,1=>4
  |4,0=>5|4,1=>6|5,0=>6|5,1=>7|6,0=>7|6,1=>8|7,0=>8|7,1=>9
  |8,0=>9|8,1=>10|9,0=>10|9,1=>11|10,0=>11|10,1=>4|11,0=>4|11,1=>5|_,_=>0
def dB8 (s a : Nat) : Nat :=
  match s,a with
  |0,0=>1|0,1=>2|1,0=>0|1,1=>2|2,0=>3|2,1=>1|3,0=>5|3,1=>4
  |4,0=>5|4,1=>6|5,0=>6|5,1=>7|6,0=>7|6,1=>8|7,0=>8|7,1=>9
  |8,0=>9|8,1=>10|9,0=>10|9,1=>11|10,0=>11|10,1=>4|11,0=>4|11,1=>5|_,_=>0
def out12_8 (s : Nat) : Nat :=
  if s==2 || s==4 || s==5 then 1 else 0
def traceGo8 (step : Nat → Nat → Nat) (s : Nat) : List Nat → List Nat
  | [] => [out12_8 s]
  | a::as => out12_8 s :: traceGo8 step (step s a) as
def traceM8 (step : Nat → Nat → Nat) (w : List Nat) : List Nat := traceGo8 step 0 w
def repeatWord8 (pre cyc : List Nat) : Nat → List Nat
  | 0 => pre
  | t+1 => repeatWord8 pre cyc t ++ cyc
def hammingList8 : List Nat → List Nat → Nat
  | [], _ => 0
  | _, [] => 0
  | a::as, b::bs => (if a==b then 0 else 1) + hammingList8 as bs
theorem stage8_repeating_query_actual_trace_derivation :
    hammingList8 (traceM8 dA8 (repeatWord8 [1,0,0] [0,0,1,1,1] 1))
                (traceM8 dB8 (repeatWord8 [1,0,0] [0,0,1,1,1] 1)) = 1 ∧
    hammingList8 (traceM8 dA8 (repeatWord8 [1,0,0] [0,0,1,1,1] 3))
                (traceM8 dB8 (repeatWord8 [1,0,0] [0,0,1,1,1] 3)) = 3 ∧
    hammingList8 (traceM8 dA8 (repeatWord8 [1,0,0] [0,0,1,1,1] 5))
                (traceM8 dB8 (repeatWord8 [1,0,0] [0,0,1,1,1] 5)) = 5 := by decide
-- Bayes error formula and chain derived for odd t=1,3,5,7,9,11
def binom8 : Nat → Nat → Nat
  | _,0 => 1
  | 0,_+1 => 0
  | n+1,k+1 => binom8 n k + binom8 n (k+1)
def pow3_8 : Nat → Nat
  | 0 => 1
  | n+1 => 3 * pow3_8 n
def baySum8 (t : Nat) : Nat → Nat → Nat → Nat
  | 0, k, acc => acc
  | f+1, k, acc => baySum8 t f (k+1) (acc + binom8 t k * pow3_8 (min k (t-k)))
def bayNumDen8 (t : Nat) : Nat × Nat := (baySum8 t (t+1) 0 0, 2 * (4^t))
def fracEq8 (a b : Nat×Nat) : Bool := a.1*b.2 == b.1*a.2
def fracLt8 (a b : Nat×Nat) : Bool := a.1*b.2 < b.1*a.2
def errChain8 : List (Nat × Nat) := [bayNumDen8 1,bayNumDen8 3,bayNumDen8 5,bayNumDen8 7,bayNumDen8 9,bayNumDen8 11]
theorem stage8_repeating_query_error_chain_derived :
    (errChain8.zip errChain8.tail).all (fun q => fracLt8 q.2 q.1) = true ∧
    fracEq8 (bayNumDen8 1) (1,4) ∧ fracEq8 (bayNumDen8 3) (5,32) ∧
    fracEq8 (bayNumDen8 5) (53,512) ∧ fracEq8 (bayNumDen8 7) (289,4096) ∧
    fracEq8 (bayNumDen8 9) (6413,131072) ∧ fracEq8 (bayNumDen8 11) (35995,1048576) := by decide
-- stochastic gadget actual path simulator and exact rational trace weights
def fracAdd8 (a b : Nat×Nat) : Nat×Nat := (a.1*b.2 + b.1*a.2, a.2*b.2)
def fracSubAbs8 (a b : Nat×Nat) : Nat×Nat :=
  let d := a.1*b.2; let e := b.1*a.2
  if d>=e then (d-e, a.2*b.2) else (e-d, a.2*b.2)
def trans8 (mach act s : Nat) : List (Nat×Nat) :=
  if s==0 then
    if act==0 then [(1,1)]
    else if act==1 then
      if mach==0 then [(1,1),(2,1)] else [(1,3),(2,1)]
    else if mach==0 then [(2,1)] else [(1,1)]
  else [(s,1)]
def rowDen8 (tr : List (Nat×Nat)) : Nat := tr.foldl (fun a p => a+p.2) 0
def avail8 (pol s a : Nat) : Bool :=
  if s==0 then
    if pol==0 then a==0 else if pol==1 then a<=1 else true
  else true
def stepPaths8 (pol mach a : Nat) (paths : List (Nat×List Nat×Nat×Nat)) : List (Nat×List Nat×Nat×Nat) :=
  paths.flatMap (fun e =>
    let s := e.1; let tr := e.2.1; let n := e.2.2.1; let d := e.2.2.2
    if !(avail8 pol s a) then [(s, tr++[2], n, d)]
    else
      let ts := trans8 mach a s; let den := rowDen8 ts
      ts.map (fun p => (p.1, tr++[out12_8 p.1], n*p.2, d*den)))
def simWord8 (pol mach : Nat) (word : List Nat) : List (Nat×List Nat×Nat×Nat) :=
  match word with
  | [] => [(0,[out12_8 0],1,1)]
  | a::rest =>
    let p1 := stepPaths8 pol mach a [(0,[out12_8 0],1,1)]
    rest.foldl (fun ps b => stepPaths8 pol mach b ps) p1
def weightFold8 (xs : List (Nat×List Nat×Nat×Nat)) (trace : List Nat) (acc : Nat×Nat) : Nat×Nat :=
  match xs with
  | [] => acc
  | e::es =>
    let tr := e.2.1; let pr := (e.2.2.1, e.2.2.2)
    if tr == trace then weightFold8 es trace (fracAdd8 acc pr) else weightFold8 es trace acc
def weightOf8 (pol mach : Nat) (word trace : List Nat) : Nat×Nat :=
  weightFold8 (simWord8 pol mach word) trace (0,1)
theorem stage8_stochastic_gadget_exact_trace_weights :
    weightOf8 0 0 [1] [0,2] = (1,1) ∧
    weightOf8 1 0 [1] [0,2] = (0,1) ∧ weightOf8 1 1 [1] [0,2] = (0,1) ∧
    fracEq8 (weightOf8 1 0 [1] [0,0]) (1,2) ∧ fracEq8 (weightOf8 1 0 [1] [0,1]) (1,2) ∧
    fracEq8 (weightOf8 1 1 [1] [0,0]) (3,4) ∧ fracEq8 (weightOf8 1 1 [1] [0,1]) (1,4) ∧
    weightOf8 2 0 [2] [0,1] = (1,1) ∧ weightOf8 2 1 [2] [0,0] = (1,1) ∧
    weightOf8 1 0 [2] [0,2] = (1,1) ∧ weightOf8 1 1 [2] [0,2] = (1,1) := by decide
theorem stage8_stochastic_gadget_probability_and_support :
    (fracAdd8 (fracSubAbs8 (1,2) (3,4)) (fracSubAbs8 (1,2) (1,4))) = (32,64) ∧
    fracEq8 (32,64) (1,2) ∧
    (simWord8 1 0 [1]).length = 2 ∧ (simWord8 1 1 [1]).length = 2 ∧
    (simWord8 2 0 [2]).map (fun e => e.2.1) = [[0,1]] ∧
    (simWord8 2 1 [2]).map (fun e => e.2.1) = [[0,0]] := by decide
-- general finite-horizon exact-rational Bellman DP for arbitrary horizon/loss
def minList8 : List Nat → Nat
  | [] => 0
  | x::xs => xs.foldl min x
theorem foldl_min_le (l : List Nat) (a x : Nat) (h : x = a ∨ x ∈ l) : l.foldl min a ≤ x := by
  induction l generalizing a x with
  | nil =>
    rcases h with h | h
    · rw [h]; simp
    · cases h
  | cons y ys ih =>
    rw [List.foldl]
    rcases h with h | h
    · rw [h]
      have h1 : ys.foldl min (min a y) ≤ min a y := ih (min a y) (min a y) (Or.inl rfl)
      exact Nat.le_trans h1 (Nat.min_le_left a y)
    · rcases List.mem_cons.mp h with hxy | hys
      · rw [hxy]
        have h1 : ys.foldl min (min a y) ≤ min a y := ih (min a y) (min a y) (Or.inl rfl)
        exact Nat.le_trans h1 (Nat.min_le_right a y)
      · exact ih (min a y) x (Or.inr hys)
theorem foldl_min_mem2 (l : List Nat) : ∀ (a : Nat), l.foldl min a ∈ a :: l := by
  induction l with
  | nil => intro a; simp
  | cons y ys ih =>
    intro a
    rw [List.foldl]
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
theorem minList8_mem (l : List Nat) (h : l ≠ []) : ∃ x ∈ l, minList8 l = x := by
  cases l with
  | nil => contradiction
  | cons y ys => exact ⟨ys.foldl min y, foldl_min_mem2 ys y, rfl⟩
theorem minList8_le (l : List Nat) (x : Nat) (hx : x ∈ l) : minList8 l ≤ x := by
  cases l with
  | nil => cases hx
  | cons y ys =>
    rcases List.mem_cons.mp hx with hxy | hys
    · rw [hxy]; exact foldl_min_le ys y y (Or.inl rfl)
    · exact foldl_min_le ys y x (Or.inr hys)
-- arbitrary finite action sets indexed by state, Nat scaled costs, arbitrary terminal stopCost and horizon
def BellmanV8 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) : Nat → Nat → Nat
  | 0, s => stopCost s
  | h+1, s =>
    minList8 ((stopCost s * D^(h+1)) ::
      (actions s).map (fun a =>
        a.1 * D^(h+1) +
        a.2.foldl (fun acc p => acc + p.1 * BellmanV8 D stopCost actions h p.2) 0))
def BellmanOpts8 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) : Nat → Nat → List Nat
  | 0, s => [stopCost s]
  | h+1, s =>
    (stopCost s * D^(h+1)) ::
      (actions s).map (fun a =>
        a.1 * D^(h+1) +
        a.2.foldl (fun acc p => acc + p.1 * BellmanV8 D stopCost actions h p.2) 0)
theorem BellmanV8_eq_min (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    ∀ H s, BellmanV8 D stopCost actions H s = minList8 (BellmanOpts8 D stopCost actions H s) := by
  intro H s
  cases H with
  | zero => rfl
  | succ h => rfl
theorem stage8_bellman_general_optimality (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    ∀ H s, BellmanV8 D stopCost actions H s ∈ BellmanOpts8 D stopCost actions H s ∧
      ∀ x ∈ BellmanOpts8 D stopCost actions H s,
        BellmanV8 D stopCost actions H s ≤ x := by
  intro H s
  have hmem := minList8_mem (BellmanOpts8 D stopCost actions H s) (by
    cases H with
    | zero => simp [BellmanOpts8]
    | succ h => simp [BellmanOpts8])
  constructor
  · rw [BellmanV8_eq_min]
    rw [hmem.choose_spec.2]
    exact hmem.choose_spec.1
  · intro x hx
    rw [BellmanV8_eq_min]
    exact minList8_le _ x hx
def runSubset8 (code : Nat) (word : List Nat) (S : Nat) : Nat :=
  word.foldl (fun S a => subsetStep8 code a S) S
def wordsLenLe1_8 : List (List Nat) := [[], [0], [1]]
theorem stage8_nondeterministic_subset_equal_witness :
    closedInv8 (outMask8 0) (outMask8 2) (fun a S => subsetStep8 85 a S)
      (fun a S => subsetStep8 85 a S) [0,1] [(1,1)] = true := by decide
theorem stage8_nondeterministic_subset_equal_all_words :
    ∀ word : List Nat, (∀ a ∈ word, a = 0 ∨ a = 1) →
      outMask8 0 (runSubset8 85 word 1) = outMask8 2 (runSubset8 85 word 1) := by
  intro word h
  have hclosed : closedInv8 (outMask8 0) (outMask8 2) (fun a S => subsetStep8 85 a S)
      (fun a S => subsetStep8 85 a S) [0,1] [(1,1)] = true := by decide
  have hsound := stage8_closed_invariant_equivalence_sound (outMask8 0) (outMask8 2)
    (fun a S => subsetStep8 85 a S) (fun a S => subsetStep8 85 a S) [0,1] [(1,1)] 1 1
    hclosed (by simp)
  have hmem : ∀ a ∈ word, a ∈ [0,1] := by
    intro a ha
    rcases h a ha with h0 | h1
    · simp [h0]
    · simp [h1]
  have hres := hsound word hmem
  have hfold : ∀ (word : List Nat) (S : Nat),
      List.foldl (fun p a => (subsetStep8 85 a p.1, subsetStep8 85 a p.2)) (S, S) word =
      (runSubset8 85 word S, runSubset8 85 word S) := by
    intro word
    induction word with
    | nil => intro S; rfl
    | cons a w ih =>
      intro S
      simp only [List.foldl, runSubset8]
      exact ih (subsetStep8 85 a S)
  have hf := hfold word 1
  rw [hf] at hres
  exact hres
theorem stage8_nondeterministic_subset_product_bound_witness :
    (wordsLenLe1_8.all (fun w =>
      outMask8 2 (runSubset8 101 w 1) == outMask8 2 (runSubset8 165 w 1))) = true ∧
    outMask8 2 (runSubset8 101 [1,1] 1) ≠ outMask8 2 (runSubset8 165 [1,1] 1) := by decide
theorem stage8_repair_availability_witness :
    avail8 0 0 1 = false ∧ avail8 1 0 1 = true ∧
    avail8 1 0 2 = false ∧ avail8 2 0 2 = true ∧
    avail8 0 0 0 = true ∧ avail8 1 0 0 = true ∧ avail8 2 0 0 = true := by decide

-- policy-level Bellman optimality: every valid policy tree has scaled cost at least BellmanV8
def getOpt8 {α : Type} : List α → Nat → Option α
  | [], _ => none
  | x::xs, 0 => some x
  | x::xs, n+1 => getOpt8 xs n
mutual
def evalBranches8 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat)))
    (choice : Nat → Nat → Option Nat) : Nat → List (Nat × Nat) → Option Nat
  | _, [] => some 0
  | H, (w,t)::rest =>
    match evalPol8 D stopCost actions choice H t,
          evalBranches8 D stopCost actions choice H rest with
    | some c, some cs => some (w * c + cs)
    | _, _ => none
def evalPol8 (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat)))
    (choice : Nat → Nat → Option Nat) : Nat → Nat → Option Nat
  | 0, s => some (stopCost s)
  | H+1, s =>
    match choice (H+1) s with
    | none => some (stopCost s * D^(H+1))
    | some idx =>
      match getOpt8 (actions s) idx with
      | none => none
      | some a =>
        match evalBranches8 D stopCost actions choice H a.2 with
        | some c => some (a.1 * D^(H+1) + c)
        | none => none
end
theorem getOpt8_mem {α : Type} (l : List α) :
    ∀ (idx : Nat) (a : α), getOpt8 l idx = some a → a ∈ l := by
  induction l with
  | nil => intro idx a h; simp [getOpt8] at h
  | cons x xs ih =>
    intro idx a h
    cases idx with
    | zero =>
      simp [getOpt8] at h
      subst h
      exact List.mem_cons.mpr (Or.inl rfl)
    | succ n =>
      simp [getOpt8] at h
      exact List.mem_cons.mpr (Or.inr (ih n a h))
theorem foldl_branch_add8 (branches : List (Nat × Nat)) (fv : Nat → Nat) (acc : Nat) :
    branches.foldl (fun acc p => acc + p.1 * fv p.2) acc =
      acc + branches.foldl (fun acc p => acc + p.1 * fv p.2) 0 := by
  induction branches generalizing acc with
  | nil => rfl
  | cons b bs ih =>
    simp only [List.foldl, Nat.zero_add]
    rw [ih (acc + b.1 * fv b.2), ih (b.1 * fv b.2)]
    exact Nat.add_assoc acc (b.1 * fv b.2) _
theorem evalPol8_lower_bound (D : Nat) (stopCost : Nat → Nat)
    (actions : Nat → List (Nat × List (Nat × Nat))) :
    ∀ H s choice c, evalPol8 D stopCost actions choice H s = some c →
      BellmanV8 D stopCost actions H s ≤ c := by
  intro H
  induction H with
  | zero =>
    intro s choice c h
    simp only [evalPol8, Option.some.injEq] at h
    subst h
    exact Nat.le_refl _
  | succ h ih =>
    intro s choice c hc
    have hbranch : ∀ branches csum,
        evalBranches8 D stopCost actions choice h branches = some csum →
        branches.foldl (fun acc p => acc + p.1 * BellmanV8 D stopCost actions h p.2) 0 ≤ csum := by
      intro branches
      induction branches with
      | nil =>
        intro csum hb
        simp [evalBranches8] at hb
        subst hb
        simp
      | cons b bs ihb =>
        intro csum hb
        unfold evalBranches8 at hb
        cases h1 : evalPol8 D stopCost actions choice h b.2 with
        | none => simp [h1] at hb
        | some cb =>
          cases h2 : evalBranches8 D stopCost actions choice h bs with
          | none => simp [h1, h2] at hb
          | some cs =>
            simp only [h1, h2, Option.some.injEq] at hb
            have hcb : BellmanV8 D stopCost actions h b.2 ≤ cb := ih b.2 choice cb h1
            have hcs := ihb cs h2
            have hmul : b.1 * BellmanV8 D stopCost actions h b.2 ≤ b.1 * cb :=
              Nat.mul_le_mul_left b.1 hcb
            have hadd := Nat.add_le_add hmul hcs
            rw [hb] at hadd
            simp only [List.foldl, Nat.zero_add]
            rw [foldl_branch_add8 bs (fun t => BellmanV8 D stopCost actions h t)
              (b.1 * BellmanV8 D stopCost actions h b.2)]
            exact hadd
    cases hchoice : choice (h+1) s with
    | none =>
      simp only [evalPol8, hchoice, Option.some.injEq] at hc
      subst hc
      unfold BellmanV8
      exact minList8_le _ _ (by simp)
    | some idx =>
      simp only [evalPol8, hchoice] at hc
      cases ha : getOpt8 (actions s) idx with
      | none => simp [ha] at hc
      | some a =>
        simp only [ha] at hc
        cases hbr : evalBranches8 D stopCost actions choice h a.2 with
        | none => simp [hbr] at hc
        | some csum =>
          simp only [hbr, Option.some.injEq] at hc
          subst hc
          have hmem_action : a ∈ actions s := getOpt8_mem (actions s) idx a ha
          have hmem_opts : (a.1 * D^(h+1) +
              a.2.foldl (fun acc p => acc + p.1 * BellmanV8 D stopCost actions h p.2) 0) ∈
              ((stopCost s * D^(h+1)) ::
                (actions s).map (fun a => a.1 * D^(h+1) +
                  a.2.foldl (fun acc p => acc + p.1 * BellmanV8 D stopCost actions h p.2) 0)) := by
            simp only [List.mem_cons, List.mem_map]
            exact Or.inr ⟨a, hmem_action, rfl⟩
          have hmin := minList8_le _ _ hmem_opts
          have hbrle := hbranch a.2 csum hbr
          have hoptle : a.1 * D^(h+1) +
              a.2.foldl (fun acc p => acc + p.1 * BellmanV8 D stopCost actions h p.2) 0
              ≤ a.1 * D^(h+1) + csum := Nat.add_le_add_left hbrle _
          have hgoal : BellmanV8 D stopCost actions (h+1) s =
              minList8 ((stopCost s * D^(h+1)) ::
                (actions s).map (fun a => a.1 * D^(h+1) +
                  a.2.foldl (fun acc p => acc + p.1 * BellmanV8 D stopCost actions h p.2) 0)) := rfl
          rw [hgoal]
          exact Nat.le_trans hmin hoptle

end NecessaryOrganization.Stage8
#print axioms NecessaryOrganization.Stage8.stage8_nat_scaling
#print axioms NecessaryOrganization.Stage8.stage8_rational_clearing_and_scaling
#print axioms NecessaryOrganization.Stage8.hit_miss_complement
#print axioms NecessaryOrganization.Stage8.stage8_flip_function_table_distinct
#print axioms NecessaryOrganization.Stage8.stage8_complete_topology_flip_characterization
#print axioms NecessaryOrganization.Stage8.stage8_separator_not_complete_generated
#print axioms NecessaryOrganization.Stage8.stage8_ring_separator_rows_derived
#print axioms NecessaryOrganization.Stage8.stage8_infinite_family_actual_async_rows
#print axioms NecessaryOrganization.Stage8.stage8_repeating_query_actual_trace_derivation
#print axioms NecessaryOrganization.Stage8.stage8_repeating_query_error_chain_derived
#print axioms NecessaryOrganization.Stage8.stage8_stochastic_gadget_exact_trace_weights
#print axioms NecessaryOrganization.Stage8.stage8_stochastic_gadget_probability_and_support
#print axioms NecessaryOrganization.Stage8.stage8_nondeterministic_subset_bound_witness
#print axioms NecessaryOrganization.Stage8.stage8_closed_invariant_equivalence_sound
#print axioms NecessaryOrganization.Stage8.stage8_bellman_general_optimality
#print axioms NecessaryOrganization.Stage8.stage8_nondeterministic_subset_equal_all_words
#print axioms NecessaryOrganization.Stage8.stage8_nondeterministic_subset_product_bound_witness
#print axioms NecessaryOrganization.Stage8.stage8_repair_availability_witness
#print axioms NecessaryOrganization.Stage8.evalPol8_lower_bound
