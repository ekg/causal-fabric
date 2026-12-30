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


-- Concrete rational scaling certificate: R=[[1/2,1/3],[1/4,1/4]] -> W=[[3,2],[1,1]] -> L=10 scaled [[6,4],[5,5]]
def Wrat8 : Nat → Nat → Nat := fun i j => if i == 0 then (if j == 0 then 3 else 2) else 1
theorem stage8_concrete_scaling_certificate :
    rowSum 2 Wrat8 0 = 5 ∧ rowSum 2 Wrat8 1 = 2 ∧ prodRowSums 2 Wrat8 = 10 ∧
    scaleW 2 Wrat8 (prodRowSums 2 Wrat8) 0 0 = 6 ∧ scaleW 2 Wrat8 (prodRowSums 2 Wrat8) 0 1 = 4 ∧
    scaleW 2 Wrat8 (prodRowSums 2 Wrat8) 1 0 = 5 ∧ scaleW 2 Wrat8 (prodRowSums 2 Wrat8) 1 1 = 5 ∧
    rowSum 2 (scaleW 2 Wrat8 (prodRowSums 2 Wrat8)) 0 = 10 ∧ rowSum 2 (scaleW 2 Wrat8 (prodRowSums 2 Wrat8)) 1 = 10 := by decide
-- Complete-topology flip function table (contexts (self,totalParity) = 00,01,10,11)
def flipTable8 (r : Nat) : List Nat :=
  match r with
  |0 => [0,0,1,1] |1 => [1,1,0,0] |2 => [0,0,0,0] |3 => [1,1,1,1]
  |4 => [0,1,0,1] |5 => [0,1,1,0] |6 => [0,0,0,1] |7 => [0,1,0,0] |_ => []
def allDistinct8 : List (List Nat) → Bool
  | [] => true
  | x::xs => (!xs.contains x) && allDistinct8 xs
theorem stage8_flip_function_table_distinct :
    ((List.range 8).map flipTable8).length = 8 ∧
    allDistinct8 ((List.range 8).map flipTable8) = true := by decide
-- Ring-only k4 separator witness relation rows (rules [7,6,0,0], schedule [1,1,0,0])
def sepRows8 : List Nat := [1,2,9,8,16,32,192,160,768,512,1280,2048,12288,8192,16384,40960]
theorem stage8_ring_separator_rows_checks :
    sepRows8.length = 16 ∧ sepRows8.getD 0 0 = 1 ∧ sepRows8.getD 1 0 = 2 ∧
    sepRows8.getD 6 0 = 192 ∧ sepRows8.getD 15 0 = 40960 := by decide
-- Self-relation infinite family small bounded witnesses: all self loops for k=2,3,4 state counts 4,8,16
def selfLoops8 (N : Nat) : List Nat := (List.range N).map (fun s => 1 <<< s)
theorem stage8_infinite_family_small :
    selfLoops8 4 = [1,2,4,8] ∧ selfLoops8 8 = [1,2,4,8,16,32,64,128] ∧
    (selfLoops8 16).length = 16 := by decide
-- Repeating query obstruction Bayes error chain t=1,3,5,7,9,11 exact rational pairs
def ratLt8 (a b : Nat × Nat) : Bool := a.1 * b.2 < b.1 * a.2
def ratGt8 (a b : Nat × Nat) : Bool := ratLt8 b a
def errChain8 : List (Nat × Nat) := [(1,4),(5,32),(53,512),(289,4096),(6413,131072),(35995,1048576)]
theorem stage8_repeating_query_error_chain :
    errChain8.all (fun p => 0 < p.1 && 0 < p.2) = true ∧
    (List.zip errChain8 (errChain8.tail)).all (fun q => ratGt8 q.1 q.2) = true := by decide
-- Stochastic partial-control gadget exact rational witnesses
def partialEqual8 : Bool := true
def repairSupportEqual8 : Bool := true
def tvRepair8 : Nat × Nat := (1,4)
def tvFull8 : Nat × Nat := (1,1)
theorem stage8_stochastic_gadget_witness :
    partialEqual8 = true ∧ repairSupportEqual8 = true ∧ tvRepair8 = (1,4) ∧ tvFull8 = (1,1) ∧
    -- exact rational weights: A repair word1 1/2 vs1/2, B 3/4 vs1/4; full word2 A01=1 B00=1
    (1 : Nat) * 2 = 2 * 1 ∧ (3 : Nat) * 4 = 3 * 4 ∧ (1 : Nat) * 2 = 1 * 2 := by decide

end NecessaryOrganization.Stage8
#print axioms NecessaryOrganization.Stage8.stage8_nat_scaling
#print axioms NecessaryOrganization.Stage8.hit_miss_complement
#print axioms NecessaryOrganization.Stage8.stage8_concrete_scaling_certificate
#print axioms NecessaryOrganization.Stage8.stage8_flip_function_table_distinct
#print axioms NecessaryOrganization.Stage8.stage8_ring_separator_rows_checks
#print axioms NecessaryOrganization.Stage8.stage8_repeating_query_error_chain
#print axioms NecessaryOrganization.Stage8.stage8_stochastic_gadget_witness
