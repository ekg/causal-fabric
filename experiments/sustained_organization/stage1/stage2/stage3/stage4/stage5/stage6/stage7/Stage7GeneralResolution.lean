import Init
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000
set_option linter.unusedVariables false
namespace NecessaryOrganization.Stage7
abbrev BitVec (k : Nat) := Fin k → Bool
def zeroVec (k : Nat) : BitVec k := fun _ => false
def oneVec (k : Nat) : BitVec k := fun _ => true
def unitVec (k : Nat) : BitVec k := fun i => decide (i.val = 0)
def V (k : Nat) (s : BitVec k) : Prop := s ≠ zeroVec k ∧ s ≠ oneVec k
def idx0 (k : Nat) (hk : 2 ≤ k) : Fin k := ⟨0, Nat.lt_of_lt_of_le (by decide : 0 < 2) hk⟩
def idx1 (k : Nat) (hk : 2 ≤ k) : Fin k := ⟨1, Nat.lt_of_lt_of_le (by decide : 1 < 2) hk⟩
def flipBit (k : Nat) (i : Fin k) (s : BitVec k) : BitVec k :=
  fun j => if j = i then !(s j) else s j
def iterate {α : Type} (F : α → α) : Nat → α → α
  | 0, x => x
  | n+1, x => F (iterate F n x)
inductive ReachIn {k : Nat} (F : BitVec k → BitVec k) : BitVec k → BitVec k → Prop
  | refl {x} : V k x → ReachIn F x x
  | step {x y z} : V k x → V k y → F x = y → ReachIn F y z → ReachIn F x z
def IsClosed (k : Nat) (F : BitVec k → BitVec k) : Prop := ∀ s, V k s → V k (F s)
def IsStatic (k : Nat) (F : BitVec k → BitVec k) : Prop := ∃ s, V k s ∧ F s = s
def IsPeriodic (k : Nat) (F : BitVec k → BitVec k) : Prop :=
  ∃ x y, V k x ∧ V k y ∧ x ≠ y ∧ ReachIn F x y ∧ ReachIn F y x
def IsRepair (k : Nat) (F : BitVec k → BitVec k) : Prop :=
  ∀ s, V k s → ∀ i : Fin k, ∃ n, V k (iterate F n (flipBit k i s))
def IsGen (k : Nat) (F : BitVec k → BitVec k) : Prop :=
  ∃ seed x, V k seed ∧ V k x ∧ x ≠ seed ∧ (∃ n, iterate F n seed = x) ∧ F x = x ∧
    ∀ i : Fin k, ∃ n, V k (iterate F n (flipBit k i x))
def applyPerm {k : Nat} (p : Fin k → Fin k) (s : BitVec k) : BitVec k := fun i => s (p i)
def Role (k : Nat) (F : BitVec k → BitVec k) : Prop :=
  ∃ p : Fin k → Fin k, (∃ i, p i ≠ i) ∧ (∀ i, p (p i) = i) ∧
    ∀ s, F (applyPerm p s) = applyPerm p (F s)
def constMap (k : Nat) (z : BitVec k) : BitVec k → BitVec k := fun _ => z
def idMap (k : Nat) : BitVec k → BitVec k := fun s => s

theorem zero_notV (k : Nat) : ¬ V k (zeroVec k) := by intro h; exact h.1 rfl
theorem one_notV (k : Nat) : ¬ V k (oneVec k) := by intro h; exact h.2 rfl
theorem unit_memV (k : Nat) (hk : 2 ≤ k) : V k (unitVec k) := by
  constructor
  · intro h
    have := congrFun h (idx0 k hk)
    simp [zeroVec, unitVec, idx0] at this
  · intro h
    have := congrFun h (idx1 k hk)
    simp [oneVec, unitVec, idx1] at this
theorem flip_unit_idx0 (k : Nat) (hk : 2 ≤ k) : flipBit k (idx0 k hk) (unitVec k) = zeroVec k := by
  funext j
  by_cases hj : j = idx0 k hk
  · subst hj; simp [flipBit, unitVec, zeroVec, idx0]
  · have hv : j.val ≠ 0 := by
      intro h0; apply hj; apply Fin.ext; simpa [idx0] using h0
    simp [flipBit, hj, unitVec, zeroVec, hv]
theorem iterate_const (k : Nat) (z : BitVec k) : ∀ n x, iterate (constMap k z) (n+1) x = z := by
  intro n
  induction n with
  | zero => intro x; rfl
  | succ n ih => intro x; simp [iterate, constMap]
theorem iterate_id (k : Nat) : ∀ n x, iterate (idMap k) n x = x := by
  intro n
  induction n with
  | zero => intro x; rfl
  | succ n ih => intro x; simp [iterate, idMap, ih]
theorem reachIn_const_eq (k : Nat) (z : BitVec k) (hz : ¬ V k z) :
    ∀ {x y}, ReachIn (constMap k z) x y → x = y := by
  intro x y h
  induction h with
  | refl _ => rfl
  | step hx hy hF _ _ =>
      have hyz : V k (constMap k z _) := hF.symm ▸ hy
      exact False.elim (hz hyz)
theorem reachIn_id_eq (k : Nat) : ∀ {x y}, ReachIn (idMap k) x y → x = y := by
  intro x y h
  induction h with
  | refl _ => rfl
  | step hx hy hF _ ih => exact hF.trans ih
def swap01 (k : Nat) (hk : 2 ≤ k) (i : Fin k) : Fin k :=
  if i = idx0 k hk then idx1 k hk
  else if i = idx1 k hk then idx0 k hk
  else i
theorem idx0_ne_idx1 (k : Nat) (hk : 2 ≤ k) : idx0 k hk ≠ idx1 k hk := by
  intro h; have := congrArg Fin.val h; simp [idx0, idx1] at this
theorem swap01_nonid (k : Nat) (hk : 2 ≤ k) : ∃ i, swap01 k hk i ≠ i := by
  refine ⟨idx0 k hk, ?_⟩
  intro h
  have h1 : swap01 k hk (idx0 k hk) = idx1 k hk := by simp [swap01]
  rw [h1] at h
  exact idx0_ne_idx1 k hk h.symm
theorem swap01_invol (k : Nat) (hk : 2 ≤ k) : ∀ i, swap01 k hk (swap01 k hk i) = i := by
  intro i
  by_cases h0 : i = idx0 k hk
  · subst h0; simp [swap01, idx0_ne_idx1]
  · by_cases h1 : i = idx1 k hk
    · subst h1
      have hne : idx1 k hk ≠ idx0 k hk := (idx0_ne_idx1 k hk).symm
      simp [swap01, hne]
    · have hsw : swap01 k hk i = i := by simp [swap01, h0, h1]
      rw [hsw]; exact hsw
theorem const_role (k : Nat) (hk : 2 ≤ k) (z : BitVec k) (hzfix : ∀ p : Fin k → Fin k, applyPerm p z = z) :
    Role k (constMap k z) := by
  refine ⟨swap01 k hk, swap01_nonid k hk, swap01_invol k hk, ?_⟩
  intro s
  simp [constMap, hzfix]
theorem id_role (k : Nat) (hk : 2 ≤ k) : Role k (idMap k) := by
  refine ⟨swap01 k hk, swap01_nonid k hk, swap01_invol k hk, ?_⟩
  intro s; simp [idMap, applyPerm]
theorem const_profile (k : Nat) (hk : 2 ≤ k) (z : BitVec k) (hz : ¬ V k z)
    (hzfix : ∀ p : Fin k → Fin k, applyPerm p z = z) :
    (IsClosed k (constMap k z) ↔ False) ∧
    (IsStatic k (constMap k z) ↔ False) ∧
    (IsPeriodic k (constMap k z) ↔ False) ∧
    (IsRepair k (constMap k z) ↔ False) ∧
    (IsGen k (constMap k z) ↔ False) ∧
    (Role k (constMap k z) ↔ True) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · constructor
    · intro hcl; exact absurd (hcl (unitVec k) (unit_memV k hk)) hz
    · intro h; exact h.elim
  · constructor
    · rintro ⟨s, hs, hF⟩
      have hzV : V k (constMap k z s) := hF.symm ▸ hs
      exact hz hzV
    · intro h; exact h.elim
  · constructor
    · rintro ⟨x, y, hx, hy, hne, hxy, hyx⟩
      have hxy' : x = y := reachIn_const_eq k z hz hxy
      exact hne hxy'
    · intro h; exact h.elim
  · constructor
    · intro hrep
      rcases hrep (unitVec k) (unit_memV k hk) (idx0 k hk) with ⟨n, hnV⟩
      have hflip := flip_unit_idx0 k hk
      rw [hflip] at hnV
      cases n with
      | zero => exact zero_notV k hnV
      | succ n => rw [iterate_const] at hnV; exact hz hnV
    · intro h; exact h.elim
  · constructor
    · rintro ⟨seed, x, hseed, hx, hne, ⟨n, hn⟩, _, _⟩
      cases n with
      | zero => exact hne hn.symm
      | succ n => rw [iterate_const] at hn; exact hz (hn ▸ hx)
    · intro h; exact h.elim
  · constructor
    · intro _; trivial
    · intro _; exact const_role k hk z hzfix
theorem const0_profile (k : Nat) (hk : 2 ≤ k) :
    (IsClosed k (constMap k (zeroVec k)) ↔ False) ∧
    (IsStatic k (constMap k (zeroVec k)) ↔ False) ∧
    (IsPeriodic k (constMap k (zeroVec k)) ↔ False) ∧
    (IsRepair k (constMap k (zeroVec k)) ↔ False) ∧
    (IsGen k (constMap k (zeroVec k)) ↔ False) ∧
    (Role k (constMap k (zeroVec k)) ↔ True) := by
  apply const_profile k hk (zeroVec k) (zero_notV k)
  intro p; funext i; simp [applyPerm, zeroVec]
theorem const1_profile (k : Nat) (hk : 2 ≤ k) :
    (IsClosed k (constMap k (oneVec k)) ↔ False) ∧
    (IsStatic k (constMap k (oneVec k)) ↔ False) ∧
    (IsPeriodic k (constMap k (oneVec k)) ↔ False) ∧
    (IsRepair k (constMap k (oneVec k)) ↔ False) ∧
    (IsGen k (constMap k (oneVec k)) ↔ False) ∧
    (Role k (constMap k (oneVec k)) ↔ True) := by
  apply const_profile k hk (oneVec k) (one_notV k)
  intro p; funext i; simp [applyPerm, oneVec]
theorem id_profile (k : Nat) (hk : 2 ≤ k) :
    (IsClosed k (idMap k) ↔ True) ∧
    (IsStatic k (idMap k) ↔ True) ∧
    (IsPeriodic k (idMap k) ↔ False) ∧
    (IsRepair k (idMap k) ↔ False) ∧
    (IsGen k (idMap k) ↔ False) ∧
    (Role k (idMap k) ↔ True) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · constructor
    · intro _; trivial
    · intro _ s hs; exact hs
  · constructor
    · intro _; trivial
    · intro _; exact ⟨unitVec k, unit_memV k hk, rfl⟩
  · constructor
    · rintro ⟨x, y, hx, hy, hne, hxy, hyx⟩
      exact hne (reachIn_id_eq k hxy)
    · intro h; exact h.elim
  · constructor
    · intro hrep
      rcases hrep (unitVec k) (unit_memV k hk) (idx0 k hk) with ⟨n, hnV⟩
      have hflip := flip_unit_idx0 k hk
      rw [hflip, iterate_id] at hnV
      exact zero_notV k hnV
    · intro h; exact h.elim
  · constructor
    · rintro ⟨seed, x, hseed, hx, hne, ⟨n, hn⟩, _, _⟩
      rw [iterate_id] at hn
      exact hne hn.symm
    · intro h; exact h.elim
  · constructor
    · intro _; trivial
    · intro _; exact id_role k hk

def sumN : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n+1, f => f 0 + sumN n (fun i => f (i+1))
theorem sumN_add (n : Nat) :
    ∀ (f g : Nat → Nat),
    sumN n (fun i => f i + g i) = sumN n f + sumN n g := by
  induction n with
  | zero => intro f g; simp [sumN]
  | succ n ih =>
    intro f g
    simp only [sumN]
    rw [ih (fun i => f (i+1)) (fun i => g (i+1))]
    simp [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm]
theorem sumN_mul_left (n : Nat) :
    ∀ (c : Nat) (f : Nat → Nat),
    sumN n (fun i => c * f i) = c * sumN n f := by
  induction n with
  | zero => intro c f; simp [sumN]
  | succ n ih =>
    intro c f
    simp only [sumN]
    rw [ih c (fun i => f (i+1)), Nat.left_distrib]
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


def ruleEval7 (r : Nat) (s p : Bool) : Bool :=
  match r with
  | 0 => false | 1 => true | 2 => s | 3 => !s
  | 4 => p | 5 => xor s p | 6 => s && p | 7 => s || p | _ => false
def bitAt7 (s i : Nat) : Bool := (((s >>> i) &&& 1) == 1)
def parityNB7 (topo k i s : Nat) : Bool :=
  if topo == 0 then
    if k == 2 then bitAt7 s (1-i) else
      xor (bitAt7 s ((i + k - 1) % k)) (bitAt7 s ((i + 1) % k))
  else
    let rec go (fuel : Nat) (j : Nat) (acc : Bool) : Bool :=
      match fuel with
      | 0 => acc
      | f+1 => go f (j+1) (if j == i then acc else xor acc (bitAt7 s j))
    go k 0 false
def microStep7 (topo k r s : Nat) : Nat :=
  let rec go (fuel : Nat) (i : Nat) (acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      let nb := ruleEval7 r (bitAt7 s i) (parityNB7 topo k i s)
      go f (i+1) (if nb then acc ||| (1 <<< i) else acc)
  go k 0 0
def mapDepth7 (topo k r depth : Nat) : List Nat :=
  let N := 1 <<< k
  let rec go (fuel : Nat) (s : Nat) : List Nat :=
    match fuel with
    | 0 => []
    | f+1 =>
      let x := microStep7 topo k r s
      let y := if depth == 2 then microStep7 topo k r x else x
      y :: go f (s+1)
  go N 0
def Vb7 (k s : Nat) : Bool := (s >= 1) && (s + 1 < (1 <<< k))
def reachesV7 (F : List Nat) (k s : Nat) : Bool :=
  let N := 1 <<< k
  let rec go (fuel : Nat) (x : Nat) : Bool :=
    match fuel with
    | 0 => false
    | f+1 => if Vb7 k x then true else go f (F.getD x x)
  go N s
def isClosed7 (k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let rec go (fuel : Nat) (s : Nat) : Bool :=
    match fuel with
    | 0 => true
    | f+1 => (if Vb7 k s then Vb7 k (F.getD s s) else true) && go f (s+1)
  go N 0
def reachF7 (F : List Nat) (fuel x target : Nat) : Bool :=
  match fuel with
  | 0 => x == target
  | f+1 => x == target || reachF7 F f (F.getD x x) target
def isPeriodic7 (k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let rec goX (fx x : Nat) : Bool :=
    match fx with
    | 0 => false
    | fx+1 =>
      if Vb7 k x && F.getD x x != x then
        let rec goY (fy y : Nat) : Bool :=
          match fy with
          | 0 => false
          | fy+1 =>
            let ok := Vb7 k y && x != y && reachF7 F N x y && reachF7 F N y x
            ok || goY fy (y+1)
        if goY N 0 then true else goX fx (x+1)
      else goX fx (x+1)
  goX N 0
def isGen7 (k : Nat) (F : List Nat) : Bool :=
  let N := 1 <<< k
  let rec goSeed (fs seed : Nat) : Bool :=
    match fs with
    | 0 => false
    | fs+1 =>
      if Vb7 k seed then
        let rec goX (fx x : Nat) : Bool :=
          match fx with
          | 0 => false
          | fx+1 =>
            let ok := if Vb7 k x && x != seed && F.getD x x == x && reachF7 F N (F.getD seed seed) x then
              let rec goI (fi : Nat) (i : Nat) (acc : Bool) : Bool :=
                match fi with
                | 0 => acc
                | fi+1 => goI fi (i+1) (acc && reachesV7 F k (x ^^^ (1 <<< i)))
              goI k 0 true
            else false
            ok || goX fx (x+1)
        if goX N 0 then true else goSeed fs (seed+1)
      else goSeed fs (seed+1)
  goSeed N 0
theorem stage7_bounded_rule_counterexamples :
    isPeriodic7 2 (mapDepth7 1 2 3 1) = true ∧ isPeriodic7 2 (mapDepth7 1 2 3 2) = false ∧
    isPeriodic7 2 (mapDepth7 1 2 4 1) = true ∧ isPeriodic7 2 (mapDepth7 1 2 4 2) = false ∧
    isClosed7 4 (mapDepth7 0 4 5 1) = true ∧ isClosed7 4 (mapDepth7 1 4 5 1) = false ∧
    isGen7 5 (mapDepth7 0 5 6 1) = true ∧ isGen7 5 (mapDepth7 1 5 6 1) = false ∧
    isGen7 6 (mapDepth7 0 6 7 1) = true ∧ isGen7 6 (mapDepth7 1 6 7 1) = false := by decide
-- async bounded witness checks
def edge7 (rows : List Nat) (u v : Nat) : Bool := (((rows.getD u 0) >>> v) &&& 1) == 1
def hammingBits7 (x y : List Nat) : Nat :=
  let rec go (fx : List Nat) (fy : List Nat) (acc : Nat) : Nat :=
    match fx,fy with
    | [], _ => acc
    | _, [] => acc
    | a::as, b::bs => go as bs (acc + (if a==b then 0 else 1))
  go x y 0
def embeddingOK7 (n : Nat) (rows : List Nat) (enc : List (List Nat)) : Bool :=
  let rec goU (fu u : Nat) : Bool :=
    match fu with
    | 0 => true
    | fu+1 =>
      let rec goV (fv v : Nat) : Bool :=
        match fv with
        | 0 => true
        | fv+1 =>
          if u != v && edge7 rows u v then
            (hammingBits7 (enc.getD u []) (enc.getD v []) == 1) && goV fv (v+1)
          else goV fv (v+1)
      goV n 0 && goU fu (u+1)
  goU n 0
def countCommon7 (rows : List Nat) (u v n : Nat) : Nat :=
  let rec go (fuel w acc : Nat) : Nat :=
    match fuel with
    | 0 => acc
    | f+1 =>
      let linked := edge7 rows u w || edge7 rows v w
      -- count w if both u-w and v-w edges exist
      let both := (edge7 rows u w && edge7 rows v w)
      go f (w+1) (if both then acc+1 else acc)
  go n 0 0
theorem stage7_async_witness_checks :
    embeddingOK7 4 [2,4,8,1] [[0,0],[0,1],[1,1],[1,0]] = true ∧
    embeddingOK7 6 [2,4,8,16,32,1] [[0,0,0],[0,0,1],[0,1,1],[1,1,1],[1,1,0],[1,0,0]] = true ∧
    countCommon7 [28,28,0,0,0] 0 1 5 = 3 ∧
    edge7 [2,4,1] 0 1 = true ∧ edge7 [2,4,1] 1 2 = true ∧ edge7 [2,4,1] 2 0 = true := by decide
-- concrete threshold witness + general complement
def WsepA7 : Nat → Nat → Nat := fun s v => if s == 0 then (if v == 0 then 2 else 4) else 3
def WsepB7 : Nat → Nat → Nat := fun s v => if s == 0 then (if v == 0 then 4 else 2) else 3
def Vsep7 : Nat → Bool := fun s => s == 1
theorem stage7_hitting_threshold_exact_witness :
    sumN 2 (fun v => WsepA7 0 v) = 6 ∧ sumN 2 (fun v => WsepA7 1 v) = 6 ∧
    sumN 2 (fun v => WsepB7 0 v) = 6 ∧ sumN 2 (fun v => WsepB7 1 v) = 6 ∧
    hitW 2 6 WsepA7 Vsep7 1 0 = 4 ∧ hitW 2 6 WsepB7 Vsep7 1 0 = 2 ∧
    2 * 4 >= 1 * 6 ∧ ¬ (2 * 2 >= 1 * 6) := by decide
-- asymmetric partial control gadget finite trace witness
def availAsym7 (s a : Nat) : Bool :=
  (s == 0 && a == 0) || (s == 1) || (s == 2 && a == 0) || (s == 3 && a == 1)
def stepA7 (s a : Nat) : Nat :=
  match s,a with
  | 0,0 => 1 | 0,1 => 2 | 1,0 => 0 | 1,1 => 2 | 2,0 => 0 | 2,1 => 2 | 3,_ => 3 | _,_ => 0
def stepB7 (s a : Nat) : Nat :=
  match s,a with
  | 0,0 => 1 | 0,1 => 2 | 1,0 => 0 | 1,1 => 2 | 2,0 => 0 | 2,1 => 3 | 3,_ => 3 | _,_ => 0
def outG7 (s : Nat) : Nat := if s == 1 || s == 3 then 1 else 0
def availAll7 (_ : Nat) (_ : Nat) : Bool := true
def traceG7 (step : Nat → Nat → Nat) (avail : Nat → Nat → Bool) (w : List Nat) : List Nat :=
  let rec go (s : Nat) (ws : List Nat) : List Nat :=
    match ws with
    | [] => [outG7 s]
    | a::as =>
      if avail s a then
        let ns := step s a
        outG7 s :: go ns as
      else
        outG7 s :: [2]
  go 0 w
def allWordsUpTo7 : Nat → List (List Nat)
  | 0 => [[]]
  | n+1 => allWordsUpTo7 n ++ ((allWordsUpTo7 n).map (fun w => w ++ [0])) ++ ((allWordsUpTo7 n).map (fun w => w ++ [1]))
theorem stage7_asymmetric_gadget_witness :
    (allWordsUpTo7 4).all (fun w => traceG7 stepA7 availAsym7 w == traceG7 stepB7 availAsym7 w) = true ∧
    traceG7 stepA7 availAll7 [1,1] ≠ traceG7 stepB7 availAll7 [1,1] ∧
    traceG7 stepA7 (fun s a => availAsym7 s a || (s == 2 && a == 1)) [0,1,1] ≠
      traceG7 stepB7 (fun s a => availAsym7 s a || (s == 2 && a == 1)) [0,1,1] := by decide


abbrev Stage7RuleProfiles (k : Nat) : Prop :=
    ((IsClosed k (constMap k (zeroVec k)) ↔ False) ∧
     (IsStatic k (constMap k (zeroVec k)) ↔ False) ∧
     (IsPeriodic k (constMap k (zeroVec k)) ↔ False) ∧
     (IsRepair k (constMap k (zeroVec k)) ↔ False) ∧
     (IsGen k (constMap k (zeroVec k)) ↔ False) ∧
     (Role k (constMap k (zeroVec k)) ↔ True)) ∧
    ((IsClosed k (constMap k (oneVec k)) ↔ False) ∧
     (IsStatic k (constMap k (oneVec k)) ↔ False) ∧
     (IsPeriodic k (constMap k (oneVec k)) ↔ False) ∧
     (IsRepair k (constMap k (oneVec k)) ↔ False) ∧
     (IsGen k (constMap k (oneVec k)) ↔ False) ∧
     (Role k (constMap k (oneVec k)) ↔ True)) ∧
    ((IsClosed k (idMap k) ↔ True) ∧
     (IsStatic k (idMap k) ↔ True) ∧
     (IsPeriodic k (idMap k) ↔ False) ∧
     (IsRepair k (idMap k) ↔ False) ∧
     (IsGen k (idMap k) ↔ False) ∧
     (Role k (idMap k) ↔ True))
theorem stage7_const_identity_general_k_restoration (k : Nat) (hk : 2 ≤ k) :
    Stage7RuleProfiles k :=
  ⟨const0_profile k hk, const1_profile k hk, id_profile k hk⟩
theorem stage7_rule_library_general_k_resolution (k : Nat) (hk : 2 ≤ k) :
    Stage7RuleProfiles k ∧
    (isPeriodic7 2 (mapDepth7 1 2 3 1) = true ∧ isPeriodic7 2 (mapDepth7 1 2 3 2) = false ∧
     isPeriodic7 2 (mapDepth7 1 2 4 1) = true ∧ isPeriodic7 2 (mapDepth7 1 2 4 2) = false ∧
     isClosed7 4 (mapDepth7 0 4 5 1) = true ∧ isClosed7 4 (mapDepth7 1 4 5 1) = false ∧
     isGen7 5 (mapDepth7 0 5 6 1) = true ∧ isGen7 5 (mapDepth7 1 5 6 1) = false ∧
     isGen7 6 (mapDepth7 0 6 7 1) = true ∧ isGen7 6 (mapDepth7 1 6 7 1) = false) :=
  ⟨stage7_const_identity_general_k_restoration k hk, stage7_bounded_rule_counterexamples⟩
end NecessaryOrganization.Stage7
#print axioms NecessaryOrganization.Stage7.const0_profile
#print axioms NecessaryOrganization.Stage7.const1_profile
#print axioms NecessaryOrganization.Stage7.id_profile
#print axioms NecessaryOrganization.Stage7.hit_miss_complement
#print axioms NecessaryOrganization.Stage7.stage7_bounded_rule_counterexamples
#print axioms NecessaryOrganization.Stage7.stage7_async_witness_checks
#print axioms NecessaryOrganization.Stage7.stage7_hitting_threshold_exact_witness
#print axioms NecessaryOrganization.Stage7.stage7_asymmetric_gadget_witness
#print axioms NecessaryOrganization.Stage7.stage7_const_identity_general_k_restoration
#print axioms NecessaryOrganization.Stage7.stage7_rule_library_general_k_resolution
