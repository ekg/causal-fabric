import Contextual

/-!
# Round-11 Lean core: particles, backgrounds, conservation and simulator refinement

Mathlib-free Lean 4.37.1 core for Round-11 lemmas on elementary cellular
automata (ECA), periodic backgrounds (ethers), defect (particle) support
propagation, exact particle conservation / collision charge laws and
event-driven simulator refinement.

Canonical conventions (as in `ROUND11_BRIEF.md`):

* ECA rule bit: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` for left, centre
  and right neighbourhood bits `(l,c,h)`; `R in 0..255`.
* Ring / line convention: sites are `Int` (or `Int × Int` in 2D); cell `i`
  has neighbours `i-1` and `i+1`.
* Background shift: `shiftState s w i = w (i - s)` (pattern moves right by
  `s > 0`), so a background with period `p` and `F(w) = shiftState s w`
  satisfies `F^t(w) = shiftState (t*s) w`.
* Moving window: `InMovingWindow a v width t i` is the interval
  `[a + v*t, a + v*t + width - 1]`.
* Defect support relative to a background: `defectSupport u v i := u i ≠ v i`.

No Mathlib, no `sorry`, no `admit`.
-/

namespace ContextualProofs
namespace Round11

/-! ## ECA local rule encoding and canonical rule identities -/

/-- Canonical ECA local rule bit: `(l, c, h)` are left, centre, right bits and
`R` is the rule number `0..255`. -/
def ecaBit (R : Nat) (l c h : Bool) : Bool :=
  Nat.testBit R (4 * (if l then 1 else 0) + 2 * (if c then 1 else 0)
    + (if h then 1 else 0))

/-- One synchronous radius-one ECA update of an infinite `Int`-indexed line. -/
def ecaStep (R : Nat) (u : Int → Bool) : Int → Bool :=
  fun i => ecaBit R (u (i + (-1))) (u i) (u (i + 1))

private theorem ecaBit_rule170 (l c h : Bool) : ecaBit 170 l c h = h := by
  cases l <;> cases c <;> cases h <;> decide

private theorem ecaBit_rule90 (l c h : Bool) :
    ecaBit 90 l c h = (l ^^ h) := by
  cases l <;> cases c <;> cases h <;> decide

private theorem ecaBit_rule184 (l c h : Bool) :
    ecaBit 184 l c h = ((c && h) || (l && !c)) := by
  cases l <;> cases c <;> cases h <;> decide

/-- Rule 170 on the infinite line is the pure field shift
`y_i = x_{i+1}`. -/
theorem ecaStep_rule170 (u : Int → Bool) (i : Int) :
    ecaStep 170 u i = u (i + 1) := by
  simp [ecaStep, ecaBit_rule170]

/-- Rule 90 on the infinite line is `y_i = x_{i-1} XOR x_{i+1}`. -/
theorem ecaStep_rule90 (u : Int → Bool) (i : Int) :
    ecaStep 90 u i = (u (i + (-1)) ^^ u (i + 1)) := by
  simp [ecaStep, ecaBit_rule90]

/-- Rule 184 on the infinite line is the traffic rule
`y_i = (x_i ∧ x_{i+1}) ∨ (x_{i-1} ∧ ¬x_i)`: a particle moves right iff the
site to its right is empty. -/
theorem ecaStep_rule184 (u : Int → Bool) (i : Int) :
    ecaStep 184 u i = ((u i && u (i + 1)) || (u (i + (-1)) && !u i)) := by
  simp [ecaStep, ecaBit_rule184]

/-- Spatial translation of a line configuration: pattern moves right by `s`
(`shiftState s w i = w (i - s)`). -/
def shiftState (s : Int) (u : Int → Bool) : Int → Bool :=
  fun i => u (i - s)

/-- Spacetime translation equivariance of every ECA rule: the local radius-one
rule commutes with spatial shifts. -/
theorem ecaStep_shiftState (R : Nat) (s : Int) (u : Int → Bool) :
    ecaStep R (shiftState s u) = shiftState s (ecaStep R u) := by
  funext i
  simp only [ecaStep, shiftState]
  have h1 : i + (-1) - s = i - s + (-1) := by omega
  have h2 : i + 1 - s = i - s + 1 := by omega
  rw [h1, h2]

/-! ## Defect support propagation for local Boolean CA -/

/-- Generic `t`-fold iteration of a self-map. -/
def evolveState {α : Type} (F : α → α) : Nat → α → α
  | 0, x => x
  | t + 1, x => F (evolveState F t x)


/-- A 1D Boolean global map is locally determined with radius one when the
output at `i` depends only on the input at `i-1`, `i`, `i+1`. -/
def LocallyDetermined1 (F : (Int → Bool) → (Int → Bool)) : Prop :=
  ∀ (u v : Int → Bool) (i : Int),
    u (i + (-1)) = v (i + (-1)) → u i = v i → u (i + 1) = v (i + 1) →
      F u i = F v i

/-- Every ECA rule is locally determined with radius one. -/
theorem ecaStep_locallyDetermined1 (R : Nat) :
    LocallyDetermined1 (ecaStep R) := by
  intro u v i h1 h2 h3
  simp only [ecaStep]
  rw [h1, h2, h3]

/-- Defect support of state `u` relative to background `v`. -/
def defectSupport (u v : Int → Bool) : Int → Prop :=
  fun i => u i ≠ v i

/-- One-step radius-one dilation of a support predicate. -/
def dilate1 (S : Int → Prop) : Int → Prop :=
  fun y => ∃ x : Int, S x ∧ (y - x).natAbs ≤ 1

/-- Forward radius-`t` cone of a support predicate. -/
def cone1 (t : Nat) (S : Int → Prop) : Int → Prop :=
  fun y => ∃ x : Int, S x ∧ (y - x).natAbs ≤ t

/-- A radius-one local step sends the radius-`t` cone into the radius-`t+1`
cone. -/
private theorem dilate1_cone1_subset {t : Nat} {S : Int → Prop} {y : Int}
    (hy : dilate1 (cone1 t S) y) : cone1 (t + 1) S y := by
  obtain ⟨x, ⟨z, hz, hzx⟩, hxy⟩ := hy
  refine ⟨z, hz, ?_⟩
  have htri : (y - z).natAbs ≤ (x - z).natAbs + (y - x).natAbs := by
    have h : y - z = (x - z) + (y - x) := by omega
    rw [h]
    exact Int.natAbs_add_le (x - z) (y - x)
  have hsum : (x - z).natAbs + (y - x).natAbs ≤ t + 1 := by omega
  exact Nat.le_trans htri hsum

/-- Defects after one locally determined step are contained in the radius-one
dilation of the defects before the step. -/
theorem defectSupport_step_subset {F : (Int → Bool) → (Int → Bool)}
    (hF : LocallyDetermined1 F) (u v : Int → Bool) {y : Int}
    (hy : defectSupport (F u) (F v) y) :
    dilate1 (defectSupport u v) y := by
  by_cases hd : dilate1 (defectSupport u v) y
  · exact hd
  · exfalso
    apply hy
    apply hF u v y
    · by_cases heq : u (y + (-1)) = v (y + (-1))
      · exact heq
      · exact absurd ⟨y + (-1), heq, by omega⟩ hd
    · by_cases heq : u y = v y
      · exact heq
      · exact absurd ⟨y, heq, by omega⟩ hd
    · by_cases heq : u (y + 1) = v (y + 1)
      · exact heq
      · exact absurd ⟨y + 1, heq, by omega⟩ hd

/-- `t`-step defect cone theorem on the integer line: defects after `t` steps
of a locally determined radius-one map lie in the radius-`t` forward cone of
the initial defects. -/
theorem defectSupport_evolve_subset_cone1 {F : (Int → Bool) → (Int → Bool)}
    (hF : LocallyDetermined1 F) (u v : Int → Bool) :
    ∀ (t : Nat) (y : Int),
      defectSupport (evolveState F t u) (evolveState F t v) y →
        cone1 t (defectSupport u v) y := by
  intro t
  induction t with
  | zero =>
      intro y hy
      exact ⟨y, hy, by simp⟩
  | succ t ih =>
      intro y hy
      have hstep := defectSupport_step_subset hF (evolveState F t u)
        (evolveState F t v) hy
      obtain ⟨x, hx, hxy⟩ := hstep
      exact dilate1_cone1_subset ⟨x, ih x hx, hxy⟩

/-! ## Defect support propagation in 2D (L-infinity / Moore neighbourhood) -/

/-- A 2D Boolean global map is locally determined with radius one when the
output at `p` depends only on inputs `q` with `max(|q₁-p₁|, |q₂-p₂|) ≤ 1`. -/
def LocallyDetermined2 (F : (Int × Int → Bool) → (Int × Int → Bool)) : Prop :=
  ∀ (u v : Int × Int → Bool) (p : Int × Int),
    (∀ q : Int × Int,
        Nat.max (q.1 - p.1).natAbs (q.2 - p.2).natAbs ≤ 1 → u q = v q) →
      F u p = F v p

/-- 2D defect support relative to a background. -/
def defectSupport2 (u v : Int × Int → Bool) : Int × Int → Prop :=
  fun p => u p ≠ v p

/-- One-step L-infinity (Moore) dilation of a 2D support predicate. -/
def boxDilate (S : Int × Int → Prop) : Int × Int → Prop :=
  fun y => ∃ x : Int × Int, S x ∧
    Nat.max (x.1 - y.1).natAbs (x.2 - y.2).natAbs ≤ 1

/-- Forward L-infinity radius-`t` cone of a 2D support predicate. -/
def boxCone (t : Nat) (S : Int × Int → Prop) : Int × Int → Prop :=
  fun y => ∃ x : Int × Int, S x ∧
    Nat.max (x.1 - y.1).natAbs (x.2 - y.2).natAbs ≤ t

/-- Rule 90-like parity of the five-cell von Neumann cross in 2D; it witnesses
non-vacuity of `LocallyDetermined2`. -/
def parityCross2 (u : Int × Int → Bool) (p : Int × Int) : Bool :=
  u p ^^ u (p.1 + (-1), p.2) ^^ u (p.1 + 1, p.2)
      ^^ u (p.1, p.2 + (-1)) ^^ u (p.1, p.2 + 1)

private theorem boxDist_self (p : Int × Int) :
    Nat.max (p.1 - p.1).natAbs (p.2 - p.2).natAbs ≤ 1 :=
  Nat.max_le.mpr ⟨by omega, by omega⟩

private theorem boxDist_left (p : Int × Int) :
    Nat.max ((p.1 + (-1)) - p.1).natAbs ((p.2) - p.2).natAbs ≤ 1 :=
  Nat.max_le.mpr ⟨by omega, by omega⟩

private theorem boxDist_right (p : Int × Int) :
    Nat.max ((p.1 + 1) - p.1).natAbs ((p.2) - p.2).natAbs ≤ 1 :=
  Nat.max_le.mpr ⟨by omega, by omega⟩

private theorem boxDist_down (p : Int × Int) :
    Nat.max ((p.1) - p.1).natAbs ((p.2 + (-1)) - p.2).natAbs ≤ 1 :=
  Nat.max_le.mpr ⟨by omega, by omega⟩

private theorem boxDist_up (p : Int × Int) :
    Nat.max ((p.1) - p.1).natAbs ((p.2 + 1) - p.2).natAbs ≤ 1 :=
  Nat.max_le.mpr ⟨by omega, by omega⟩

/-- The 2D cross-parity rule is locally determined with radius one. -/
theorem parityCross2_locallyDetermined2 : LocallyDetermined2 parityCross2 := by
  intro u v p h
  have h0 : u p = v p := h p (boxDist_self p)
  have hl : u (p.1 + (-1), p.2) = v (p.1 + (-1), p.2) :=
    h (p.1 + (-1), p.2) (boxDist_left p)
  have hr : u (p.1 + 1, p.2) = v (p.1 + 1, p.2) :=
    h (p.1 + 1, p.2) (boxDist_right p)
  have hd : u (p.1, p.2 + (-1)) = v (p.1, p.2 + (-1)) :=
    h (p.1, p.2 + (-1)) (boxDist_down p)
  have hu : u (p.1, p.2 + 1) = v (p.1, p.2 + 1) :=
    h (p.1, p.2 + 1) (boxDist_up p)
  simp only [parityCross2]
  rw [h0, hl, hr, hd, hu]

/-- One L-infinity local step sends a radius-`t` box cone into the radius-`t+1`
box cone. -/
private theorem boxDilate_boxCone_subset {t : Nat} {S : Int × Int → Prop}
    {y : Int × Int} (hy : boxDilate (boxCone t S) y) :
    boxCone (t + 1) S y := by
  obtain ⟨x, ⟨z, hz, hzx⟩, hxy⟩ := hy
  refine ⟨z, hz, Nat.max_le.mpr ⟨?_, ?_⟩⟩
  · have hyx : (x.1 - y.1).natAbs ≤ 1 :=
      Nat.le_trans (Nat.le_max_left _ _) hxy
    have hxz : (z.1 - x.1).natAbs ≤ t :=
      Nat.le_trans (Nat.le_max_left _ _) hzx
    have htri : (z.1 - y.1).natAbs ≤ (z.1 - x.1).natAbs + (x.1 - y.1).natAbs := by
      have h : z.1 - y.1 = (z.1 - x.1) + (x.1 - y.1) := by omega
      rw [h]
      exact Int.natAbs_add_le (z.1 - x.1) (x.1 - y.1)
    omega
  · have hyx : (x.2 - y.2).natAbs ≤ 1 :=
      Nat.le_trans (Nat.le_max_right _ _) hxy
    have hxz : (z.2 - x.2).natAbs ≤ t :=
      Nat.le_trans (Nat.le_max_right _ _) hzx
    have htri : (z.2 - y.2).natAbs ≤ (z.2 - x.2).natAbs + (x.2 - y.2).natAbs := by
      have h : z.2 - y.2 = (z.2 - x.2) + (x.2 - y.2) := by omega
      rw [h]
      exact Int.natAbs_add_le (z.2 - x.2) (x.2 - y.2)
    omega

/-- Defects after one locally determined 2D step lie in the L-infinity
dilation of the defects before the step. -/
theorem defectSupport2_step_subset {F : (Int × Int → Bool) → (Int × Int → Bool)}
    (hF : LocallyDetermined2 F) (u v : Int × Int → Bool) {y : Int × Int}
    (hy : defectSupport2 (F u) (F v) y) :
    boxDilate (defectSupport2 u v) y := by
  by_cases hd : boxDilate (defectSupport2 u v) y
  · exact hd
  · exfalso
    apply hy
    apply hF u v y
    intro q hq
    by_cases heq : u q = v q
    · exact heq
    · exact absurd ⟨q, heq, hq⟩ hd

/-- `t`-step defect cone theorem in 2D: defects after `t` steps of a locally
determined radius-one map lie in the L-infinity radius-`t` box cone of the
initial defects. -/
theorem defectSupport2_evolve_subset_boxCone
    {F : (Int × Int → Bool) → (Int × Int → Bool)} (hF : LocallyDetermined2 F)
    (u v : Int × Int → Bool) :
    ∀ (t : Nat) (y : Int × Int),
      defectSupport2 (evolveState F t u) (evolveState F t v) y →
        boxCone t (defectSupport2 u v) y := by
  intro t
  induction t with
  | zero =>
      intro y hy
      exact ⟨y, hy, by simp⟩
  | succ t ih =>
      intro y hy
      have hstep := defectSupport2_step_subset hF (evolveState F t u)
        (evolveState F t v) hy
      obtain ⟨x, hx, hxy⟩ := hstep
      exact boxDilate_boxCone_subset ⟨x, ih x hx, hxy⟩

/-! ## Moving windows and the Rule-184 vacuum particle -/

/-- Moving window `(a, v, width)` at time `t`:
`[a + v*t, a + v*t + width - 1]`. -/
def InMovingWindow (a v width t : Int) (i : Int) : Prop :=
  a + v * t ≤ i ∧ i ≤ a + v * t + width - 1

/-- A defect initially inside `[a, a+w-1]` stays inside the light-cone
expanded interval `[a-t, a+w-1+t]` after `t` radius-one local steps. -/
theorem defectSupport_evolve_subset_expandingWindow
    {F : (Int → Bool) → (Int → Bool)} (hF : LocallyDetermined1 F)
    {u v : Int → Bool} {a w : Int}
    (h0 : ∀ i : Int, defectSupport u v i → a ≤ i ∧ i ≤ a + w - 1)
    (t : Nat) (y : Int)
    (hy : defectSupport (evolveState F t u) (evolveState F t v) y) :
    a - (t : Int) ≤ y ∧ y ≤ a + w - 1 + (t : Int) := by
  obtain ⟨x, hx, hxy⟩ := defectSupport_evolve_subset_cone1 hF u v t y hy
  obtain ⟨hlo, hhi⟩ := h0 x hx
  constructor <;> omega

/-- A single particle at site `k` on the infinite line. -/
def singleAt (k : Int) : Int → Bool := fun i => if i = k then true else false

private theorem singleAt_step_aux (k i : Int) :
    ecaStep 184 (singleAt k) i = singleAt (k + 1) i := by
  rw [ecaStep_rule184]
  by_cases h2 : i = k + 1
  · have hc : singleAt k i = false := by
      have hne : i ≠ k := by omega
      simp [singleAt, hne]
    have hr : singleAt k (i + 1) = false := by
      have hne : i + 1 ≠ k := by omega
      simp [singleAt, hne]
    have hl : singleAt k (i + (-1)) = true := by
      have heq : i + (-1) = k := by omega
      simp [singleAt, heq]
    have hout : singleAt (k + 1) i = true := by simp [singleAt, h2]
    rw [hc, hr, hl, hout]
    simp
  · have hout : singleAt (k + 1) i = false := by simp [singleAt, h2]
    rw [hout]
    by_cases h1 : i = k
    · have hc : singleAt k i = true := by simp [singleAt, h1]
      have hr : singleAt k (i + 1) = false := by
        have hne : i + 1 ≠ k := by omega
        simp [singleAt, hne]
      have hl : singleAt k (i + (-1)) = false := by
        have hne : i + (-1) ≠ k := by omega
        simp [singleAt, hne]
      rw [hc, hr, hl]
      simp
    · have hc : singleAt k i = false := by simp [singleAt, h1]
      have hl : singleAt k (i + (-1)) = false := by
        have hne : i + (-1) ≠ k := by omega
        simp [singleAt, hne]
      rw [hc, hl]
      simp

/-- Rule 184 moves an isolated particle one site to the right. -/
theorem ecaStep184_single (k : Int) :
    ecaStep 184 (singleAt k) = singleAt (k + 1) := by
  funext i
  exact singleAt_step_aux k i

/-- The all-empty line is a fixed point of Rule 184 (the vacuum background). -/
theorem ecaStep_rule184_zeroBackground :
    ecaStep 184 (fun _ : Int => false) = fun _ : Int => false := by
  funext i
  rw [ecaStep_rule184]
  simp

/-- `t`-step evolution of an isolated Rule-184 particle: it moves ballistically
at velocity one. -/
theorem singleParticle_evolve (k : Int) (t : Nat) :
    evolveState (ecaStep 184) t (singleAt k) = singleAt (k + (t : Int)) := by
  induction t with
  | zero => simp [evolveState]
  | succ t ih =>
      show ecaStep 184 (evolveState (ecaStep 184) t (singleAt k))
        = singleAt (k + ((t + 1 : Nat) : Int))
      rw [ih, ecaStep184_single]
      congr 1
      rw [Int.natCast_succ]
      omega

/-- Moving-window object certificate for an isolated Rule-184 particle on the
vacuum: at every time `t`, the defect support relative to the vacuum is
exactly the width-one window `[k + t, k + t]` moving at velocity `+1`. -/
theorem singleParticle_movingWindow (k : Int) (t : Nat) (i : Int) :
    defectSupport (evolveState (ecaStep 184) t (singleAt k))
        (fun _ : Int => false) i
      ↔ InMovingWindow k 1 1 (t : Int) i := by
  rw [singleParticle_evolve k t]
  simp only [defectSupport, singleAt, InMovingWindow]
  constructor
  · intro h
    by_cases heq : i = k + (t : Int)
    · constructor <;> omega
    · simp [heq] at h
  · intro h
    have heq : i = k + (t : Int) := by
      obtain ⟨h1, h2⟩ := h
      omega
    simp [heq]


/-! ## Background phase formula for periodic ethers -/

/-- Spatial shift composition: shifting by `b` then by `a` is shifting by
`a + b` (rightward positive). -/
private theorem shiftState_comp (a b : Int) (u : Int → Bool) :
    shiftState a (shiftState b u) = shiftState (a + b) u := by
  funext i
  simp only [shiftState]
  congr 1
  omega

/-- A global map commutes with all spatial shifts. -/
def ShiftEquivariant (F : (Int → Bool) → (Int → Bool)) : Prop :=
  ∀ (s : Int) (u : Int → Bool), F (shiftState s u) = shiftState s (F u)

/-- Background phase formula: if a shift-equivariant map `F` satisfies
`F w = shiftState s w`, then `t` steps give `F^t w = shiftState (t*s) w`. -/
theorem evolve_shiftState {F : (Int → Bool) → (Int → Bool)}
    (hF : ShiftEquivariant F) (u : Int → Bool) (s : Int)
    (hstep : F u = shiftState s u) (t : Nat) :
    evolveState F t u = shiftState ((t : Int) * s) u := by
  induction t with
  | zero =>
      funext i
      simp [evolveState, shiftState]
  | succ t ih =>
      show F (evolveState F t u) = shiftState (((t + 1 : Nat) : Int) * s) u
      rw [ih, hF, hstep, shiftState_comp]
      congr 1
      rw [Int.natCast_succ, Int.add_mul, Int.one_mul]

/-- Spatial periodicity with period `p` on the infinite line. -/
def Periodic (p : Nat) (u : Int → Bool) : Prop :=
  ∀ i : Int, u (i + (p : Int)) = u i

/-- Periodicity gives invariance under negative multiples of the period. -/
private theorem Periodic.sub_mul {p : Nat} {u : Int → Bool} (hp : Periodic p u)
    (k : Nat) (i : Int) :
    u (i - (k : Int) * (p : Int)) = u i := by
  induction k generalizing i with
  | zero => simp
  | succ k ih =>
      have h := hp (i - ((k + 1 : Nat) : Int) * (p : Int))
      have hleft : i - ((k + 1 : Nat) : Int) * (p : Int) + (p : Int)
          = i - (k : Int) * (p : Int) := by
        rw [Int.natCast_succ, Int.add_mul, Int.one_mul]
        omega
      rw [hleft] at h
      rw [← h, ih i]

/-- A period-`p` word is invariant under shifting by any multiple `k*p`. -/
theorem Periodic.shiftState_mul {p : Nat} {u : Int → Bool} (hp : Periodic p u)
    (k : Nat) :
    shiftState ((k : Int) * (p : Int)) u = u := by
  funext i
  simp only [shiftState]
  exact hp.sub_mul k i

/-- If `p` divides `s*T`, then `T` is a temporal period of the background
trajectory `F^t w = shiftState (t*s) w`. -/
theorem evolve_period_of_dvd {F : (Int → Bool) → (Int → Bool)}
    (hF : ShiftEquivariant F) {w : Int → Bool} {s : Nat}
    (hstep : F w = shiftState (s : Int) w) {p T : Nat}
    (hp : Periodic p w) (hdvd : p ∣ s * T) :
    evolveState F T w = w := by
  rw [evolve_shiftState hF w (s : Int) hstep T]
  obtain ⟨k, hk⟩ := hdvd
  have hsT : (T : Int) * (s : Int) = (k : Int) * (p : Int) := by
    rw [← Int.natCast_mul, Nat.mul_comm T s, hk, Nat.mul_comm p k, Int.natCast_mul]
  rw [hsT]
  exact hp.shiftState_mul k

/-- Elementary swap identity used for the gcd period formula. -/
private theorem mul_div_swap_of_eq {a b g : Nat}
    (ha : a = g * (a / g)) (hb : b = g * (b / g)) :
    b * (a / g) = a * (b / g) := by
  have h1 : b * (a / g) = (g * (b / g)) * (a / g) :=
    congrArg (fun x => x * (a / g)) hb
  have h2 : (g * (b / g)) * (a / g) = g * ((b / g) * (a / g)) :=
    Nat.mul_assoc _ _ _
  have h3 : g * ((b / g) * (a / g)) = g * ((a / g) * (b / g)) :=
    congrArg (fun x => g * x) (Nat.mul_comm _ _)
  have h4 : g * ((a / g) * (b / g)) = (g * (a / g)) * (b / g) :=
    (Nat.mul_assoc _ _ _).symm
  have h5 : (g * (a / g)) * (b / g) = a * (b / g) :=
    congrArg (fun x => x * (b / g)) ha.symm
  exact h1.trans (h2.trans (h3.trans (h4.trans h5)))

/-- The gcd formula: `L = p / gcd(p,s)` is a temporal period of any
`p`-periodic background with `F(w) = shiftState s w`. -/
theorem evolve_period_gcd {F : (Int → Bool) → (Int → Bool)}
    (hF : ShiftEquivariant F) {w : Int → Bool} {s : Nat}
    (hstep : F w = shiftState (s : Int) w) {p : Nat}
    (hp : Periodic p w) :
    evolveState F (p / Nat.gcd p s) w = w := by
  apply evolve_period_of_dvd hF hstep hp
  by_cases hp0 : p = 0
  · subst hp0
    simp
  · have hg : 0 < Nat.gcd p s :=
      Nat.gcd_pos_of_pos_left s (Nat.pos_of_ne_zero hp0)
    have hpm : p = Nat.gcd p s * (p / Nat.gcd p s) :=
      (Nat.mul_div_cancel' (Nat.gcd_dvd_left p s)).symm
    have hsm : s = Nat.gcd p s * (s / Nat.gcd p s) :=
      (Nat.mul_div_cancel' (Nat.gcd_dvd_right p s)).symm
    exact ⟨s / Nat.gcd p s, mul_div_swap_of_eq hpm hsm⟩

/-- Leastness factor: any temporal period `T` whose shift `s*T` is a multiple
of the spatial period `p` is a multiple of `p / gcd(p,s)`. -/
theorem gcd_period_dvd_of_period {p s T : Nat} (hp : 0 < p)
    (hdvd : p ∣ s * T) :
    p / Nat.gcd p s ∣ T := by
  have hg : 0 < Nat.gcd p s := Nat.gcd_pos_of_pos_left s hp
  have hpm : p = Nat.gcd p s * (p / Nat.gcd p s) :=
    (Nat.mul_div_cancel' (Nat.gcd_dvd_left p s)).symm
  have hsm : s = Nat.gcd p s * (s / Nat.gcd p s) :=
    (Nat.mul_div_cancel' (Nat.gcd_dvd_right p s)).symm
  have h1 : Nat.gcd p s * (p / Nat.gcd p s)
      ∣ Nat.gcd p s * ((s / Nat.gcd p s) * T) := by
    rw [← Nat.mul_assoc, ← hsm, ← hpm]
    exact hdvd
  have h2 : p / Nat.gcd p s ∣ (s / Nat.gcd p s) * T :=
    Nat.dvd_of_mul_dvd_mul_left hg h1
  have hcop : Nat.Coprime (p / Nat.gcd p s) (s / Nat.gcd p s) :=
    Nat.coprime_div_gcd_div_gcd hg
  exact Nat.Coprime.dvd_of_dvd_mul_left hcop h2

private theorem rule170_shiftState (u : Int → Bool) :
    ecaStep 170 u = shiftState (-1) u := by
  funext i
  rw [ecaStep_rule170]
  simp only [shiftState]
  congr 1

/-- Rule 170 on the infinite line shifts every configuration right by one
site per step: `F^t u i = u (i + t)`. -/
theorem rule170_evolve (t : Nat) (u : Int → Bool) (i : Int) :
    evolveState (ecaStep 170) t u i = u (i + (t : Int)) := by
  have h := evolve_shiftState (fun s v => ecaStep_shiftState 170 s v) u (-1)
    (rule170_shiftState u) t
  rw [h]
  simp only [shiftState]
  congr 1
  omega

/-- Every spatially `p`-periodic configuration has temporal period dividing `p`
under Rule 170 (which is a pure shift). -/
theorem rule170_temporal_period {p : Nat} {u : Int → Bool} (hp : Periodic p u) :
    evolveState (ecaStep 170) p u = u := by
  funext i
  rw [rule170_evolve]
  exact hp i

/-! ## Rule-184 particle conservation and collision charge laws -/

/-- One synchronous Rule-184 ring update on 3 cells `(a, b, c)`. -/
def ringStep184_3 : Bool × Bool × Bool → Bool × Bool × Bool
  | (a, b, c) => (ecaBit 184 c a b, ecaBit 184 a b c, ecaBit 184 b c a)

/-- Number of occupied cells of a 3-cell ring state. -/
def count3 : Bool × Bool × Bool → Nat
  | (a, b, c) =>
      (if a then 1 else 0) + (if b then 1 else 0) + (if c then 1 else 0)

/-- Exhaustive finite check: Rule 184 conserves the particle count on the
declared 3-cell ring (all `2^3` states). -/
theorem ring3_conserves : ∀ (a b c : Bool),
    count3 (ringStep184_3 (a, b, c)) = count3 (a, b, c) := by
  decide

/-- One synchronous Rule-184 ring update on 4 cells `(a, b, c, d)`. -/
def ringStep184_4 : Bool × Bool × Bool × Bool → Bool × Bool × Bool × Bool
  | (a, b, c, d) =>
      (ecaBit 184 d a b, ecaBit 184 a b c, ecaBit 184 b c d, ecaBit 184 c d a)

/-- Number of occupied cells of a 4-cell ring state. -/
def count4 : Bool × Bool × Bool × Bool → Nat
  | (a, b, c, d) =>
      (if a then 1 else 0) + (if b then 1 else 0)
        + (if c then 1 else 0) + (if d then 1 else 0)

/-- Exhaustive finite check: Rule 184 conserves the particle count on the
declared 4-cell ring (all `2^4` states). -/
theorem ring4_conserves :
    ∀ (a b c d : Bool),
      count4 (ringStep184_4 (a, b, c, d)) = count4 (a, b, c, d) := by
  decide

/-- Declared particle species for the finite collision catalogue. -/
inductive Species
  | alpha
  | beta
  | gamma
  | delta
  deriving DecidableEq, Repr

/-- Integer charge weight of each declared species. -/
def speciesCharge : Species → Int
  | .alpha => 1
  | .beta => 1
  | .gamma => 2
  | .delta => 0

/-- Declared symmetric collision table: two incoming species map to a list of
outgoing species. -/
def collide : Species → Species → List Species
  | .alpha, .alpha => [.gamma]
  | .alpha, .beta => [.alpha, .beta]
  | .alpha, .gamma => [.beta, .gamma]
  | .alpha, .delta => [.alpha, .delta]
  | .beta, .alpha => [.alpha, .beta]
  | .beta, .beta => [.gamma]
  | .beta, .gamma => [.alpha, .gamma]
  | .beta, .delta => [.beta, .delta]
  | .gamma, .alpha => [.beta, .gamma]
  | .gamma, .beta => [.alpha, .gamma]
  | .gamma, .gamma => [.gamma, .gamma]
  | .gamma, .delta => [.gamma, .delta]
  | .delta, .alpha => [.alpha, .delta]
  | .delta, .beta => [.beta, .delta]
  | .delta, .gamma => [.gamma, .delta]
  | .delta, .delta => [.delta, .delta]

/-- Total charge of a list of species. -/
def listCharge (l : List Species) : Int := (l.map speciesCharge).sum

private theorem listCharge_append (l₁ l₂ : List Species) :
    listCharge (l₁ ++ l₂) = listCharge l₁ + listCharge l₂ := by
  simp [listCharge, List.map_append, List.sum_append]

/-- Exhaustive finite check of the catalogue: every pair of incoming species
has outgoing total charge equal to the sum of incoming charges. -/
theorem collide_conserves_charge :
    ∀ a b : Species,
      listCharge (collide a b) = speciesCharge a + speciesCharge b := by
  intro a b
  cases a <;> cases b <;> decide

/-- Number of species in a collision output list. -/
def listLength (l : List Species) : Nat := l.length

/-- Negative result for naive conservation: the catalogue contains a collision
(`alpha + alpha → gamma`) changing the raw particle number. -/
theorem collide_particle_number_not_conserved :
    ∃ a b : Species,
      listLength (collide a b) ≠ listLength [a, b] :=
  ⟨Species.alpha, Species.alpha, by decide⟩

/-- One event-driven collision step on a list of species: the leading pair is
replaced using the table (unpaired final species are carried along). -/
def stepPair (table : Species → Species → List Species) :
    List Species → List Species
  | [] => []
  | [a] => [a]
  | a :: b :: rest => table a b ++ rest

/-- Generic charge-invariance composition: if every table entry conserves
charge pairwise, then one event-driven collision step preserves the total
charge of any species list. -/
theorem stepPair_preserves_charge
    {table : Species → Species → List Species}
    (h : ∀ a b : Species,
      listCharge (table a b) = speciesCharge a + speciesCharge b) :
    ∀ l : List Species, listCharge (stepPair table l) = listCharge l := by
  intro l
  cases l with
  | nil => rfl
  | cons a rest =>
      cases rest with
      | nil => rfl
      | cons b tail =>
          show listCharge (table a b ++ tail) = listCharge (a :: b :: tail)
          rw [listCharge_append, h a b]
          simp only [listCharge, List.map_cons, List.sum_cons]
          rw [Int.add_assoc]

/-- Iterating the event-driven collision step preserves total charge for every
horizon. -/
theorem stepPair_iterate_preserves_charge
    {table : Species → Species → List Species}
    (h : ∀ a b : Species,
      listCharge (table a b) = speciesCharge a + speciesCharge b) :
    ∀ (t : Nat) (l : List Species),
      listCharge (evolveState (stepPair table) t l) = listCharge l := by
  intro t
  induction t with
  | zero => intro l; rfl
  | succ t ih =>
      intro l
      show listCharge (stepPair table (evolveState (stepPair table) t l))
        = listCharge l
      rw [stepPair_preserves_charge h, ih l]

/-! ## Simulator refinement and rational motion composition -/

/-- Iteration additivity: simulating `t₁ + t₂` steps equals simulating `t₂`
steps and then `t₁` steps. -/
theorem evolveState_add {α : Type} (F : α → α) (t₁ t₂ : Nat) (x : α) :
    evolveState F (t₁ + t₂) x = evolveState F t₁ (evolveState F t₂ x) := by
  induction t₁ with
  | zero => simp [evolveState]
  | succ t₁ ih =>
      have hstep : t₁ + 1 + t₂ = (t₁ + t₂) + 1 := by omega
      rw [hstep]
      show F (evolveState F (t₁ + t₂) x)
        = F (evolveState F t₁ (evolveState F t₂ x))
      rw [ih]

/-- Generic simulator refinement: if the observation map commutes with one
microscopic and one abstract simulator step, it commutes for every horizon. -/
theorem runs_of_step_commute {State Obs : Type} (obs : State → Obs)
    (micro : State → State) (sim : Obs → Obs)
    (h : ∀ s : State, obs (micro s) = sim (obs s)) :
    ∀ (t : Nat) (s : State),
      obs (evolveState micro t s) = evolveState sim t (obs s) := by
  intro t
  induction t with
  | zero => intro s; rfl
  | succ t ih =>
      intro s
      show obs (micro (evolveState micro t s))
        = sim (evolveState sim t (obs s))
      rw [h, ih s]

private theorem evolveState_id {α : Type} (t : Nat) (x : α) :
    evolveState (fun y : α => y) t x = x := by
  induction t with
  | zero => rfl
  | succ t ih => exact ih

private theorem ring4_step_commute (s : Bool × Bool × Bool × Bool) :
    count4 (ringStep184_4 s) = count4 s := by
  rcases s with ⟨a, b, c, d⟩
  exact ring4_conserves a b c d

/-- The abstract event-driven simulator that only tracks the Rule-184 particle
count reproduces the microscopic particle count at every horizon on the
declared 4-cell ring. -/
theorem count4_iterate_invariant (t : Nat) (s : Bool × Bool × Bool × Bool) :
    count4 (evolveState ringStep184_4 t s) = count4 s := by
  have h := runs_of_step_commute count4 ringStep184_4 (fun n : Nat => n)
    ring4_step_commute t s
  rw [h, evolveState_id]

/-- A rational ballistic motion datum: velocity and internal phase. -/
structure Motion where
  vel : Rat
  phase : Rat
  deriving DecidableEq, Repr

/-- Composition of two rational motions adds velocities and phases. -/
def Motion.comp (m₁ m₂ : Motion) : Motion :=
  ⟨m₁.vel + m₂.vel, m₁.phase + m₂.phase⟩

/-- Velocity/phase composition is associative. -/
theorem motion_comp_assoc (a b c : Motion) :
    Motion.comp (Motion.comp a b) c = Motion.comp a (Motion.comp b c) := by
  rcases a with ⟨va, pa⟩
  rcases b with ⟨vb, pb⟩
  rcases c with ⟨vc, pc⟩
  simp [Motion.comp, Rat.add_assoc]

/-- Velocity/phase composition is commutative. -/
theorem motion_comp_comm (a b : Motion) :
    Motion.comp a b = Motion.comp b a := by
  rcases a with ⟨va, pa⟩
  rcases b with ⟨vb, pb⟩
  simp [Motion.comp, Rat.add_comm]

/-- Ballistic position advance at rational velocity is additive in the
elapsed rational time. -/
private theorem motion_position_add (m : Motion) (t₁ t₂ : Rat) :
    m.vel * (t₁ + t₂) = m.vel * t₁ + m.vel * t₂ := by
  rw [Rat.mul_add]

/-! ## Window readout and gauge equivariance -/

/-- Readout of the semi-infinite window starting at `a`: the word
`j ↦ u (a + j)`. -/
def windowWord (u : Int → Bool) (a : Int) : Int → Bool :=
  fun j => u (a + j)

/-- Translating a configuration translates its window readout (gauge
covariance of window observations). -/
theorem windowWord_shiftState (s a : Int) (u : Int → Bool) :
    windowWord (shiftState s u) a = windowWord u (a - s) := by
  funext j
  simp only [windowWord, shiftState]
  congr 1
  omega

/-- Simultaneously translating a state and its background translates the
defect support (gauge covariance of the defect definition). -/
theorem defectSupport_shiftState (s : Int) (u v : Int → Bool) (i : Int) :
    defectSupport (shiftState s u) (shiftState s v) i
      ↔ defectSupport u v (i - s) := by
  simp [defectSupport, shiftState]

end Round11
end ContextualProofs
