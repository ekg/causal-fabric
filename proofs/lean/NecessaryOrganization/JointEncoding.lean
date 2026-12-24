import NecessaryOrganization.Partition
import NecessaryOrganization.Network
import NecessaryOrganization.Graph
import NecessaryOrganization.Gstar
import NecessaryOrganization.Gluing

/-!
# NecessaryOrganization.JointEncoding

Round-21 joint encoding, regularization taxonomy and shared-interface gluing.
Definitions internal to this module are self-contained over finite partitions
of `Fin (4^t)`; the weighted law is proved in certificate form from an
explicit primal half-integral cover and a weight-scaled fractional-matching
certificate.  The concrete `K4, t=2` GF(4) realization reuses `Gstar.k4T2_*`.
-/

namespace NecessaryOrganization
namespace JointEncoding

open Partition Network Graph Gstar Gluing

-- ---------------------------------------------------------------------------
-- Small generic list-sum helpers
-- ---------------------------------------------------------------------------

private theorem list_sum_map_le {α : Type} (l : List α) (f g : α → Nat)
    (h : ∀ x, f x ≤ g x) : (l.map f).sum ≤ (l.map g).sum := by
  induction l with
  | nil => simp
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons]
    exact Nat.add_le_add (h a) ih

private theorem list_sum_map_le_mem {α : Type} (l : List α) (f g : α → Nat)
    (h : ∀ x ∈ l, f x ≤ g x) : (l.map f).sum ≤ (l.map g).sum := by
  induction l with
  | nil => simp
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons]
    refine Nat.add_le_add (h a (by simp)) ?_
    exact ih (fun x hx => h x (by simp [hx]))

private theorem list_sum_map_add {α : Type} (l : List α) (f g : α → Nat) :
    (l.map (fun x => f x + g x)).sum = (l.map f).sum + (l.map g).sum := by
  induction l with
  | nil => rfl
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    omega

private theorem list_sum_map_mul_left {α : Type} (l : List α) (a : Nat) (f : α → Nat) :
    (l.map (fun x => a * f x)).sum = a * (l.map f).sum := by
  induction l with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons, ih, Nat.mul_add]

/-- Sum over vertices of a finite graph. -/
def sumV {m : Nat} (f : Fin m → Nat) : Nat := ((List.finRange m).map f).sum

private theorem sumV_congr {m : Nat} {f g : Fin m → Nat} (h : ∀ v, f v = g v) :
    sumV f = sumV g := by
  unfold sumV
  congr 1
  exact List.map_congr_left (fun v _ => h v)

private theorem sumV_le {m : Nat} {f g : Fin m → Nat} (h : ∀ v, f v ≤ g v) :
    sumV f ≤ sumV g :=
  list_sum_map_le (List.finRange m) f g h

private theorem sumV_mul_left {m : Nat} (a : Nat) (f : Fin m → Nat) :
    sumV (fun v => a * f v) = a * sumV f :=
  list_sum_map_mul_left (List.finRange m) a f

-- ---------------------------------------------------------------------------
-- Core Round-21 definitions
-- ---------------------------------------------------------------------------

def StateCount (t : Nat) : Nat := 4 ^ t

def JointPart (t : Nat) : Nat → Type
  | 0 => PUnit
  | n + 1 => Part n

-- Use `Part (4^t)` directly for t>=1; t=0 is treated separately in prose.
abbrev TPart (t : Nat) := Part (4 ^ t)

abbrev JointGraph (m : Nat) := List (Fin m × Fin m)

def JointFeasible {m : Nat} (G : JointGraph m) (t : Nat)
    (p : Fin m → TPart t) : Prop :=
  ∀ e ∈ G, MeetDiscrete (p e.1) (p e.2)

def weightedCeilCost {m : Nat} (w : Fin m → Nat) (t : Nat)
    (p : Fin m → TPart t) : Nat :=
  sumV (fun v => w v * ceilLog2 (classCount (p v)))

/-- Relational definition of the exact minimum weighted ceiling cost `C_t^w(G)`. -/
def CtValue {m : Nat} (G : JointGraph m) (w : Fin m → Nat) (t k : Nat) : Prop :=
  (∃ p, JointFeasible G t p ∧ weightedCeilCost w t p = k) ∧
  (∀ p, JointFeasible G t p → k ≤ weightedCeilCost w t p)

/-- Rational fractional vertex-cover predicate (definition of the LP domain). -/
def IsFractionalCover {m : Nat} (G : JointGraph m) (x : Fin m → Rat) : Prop :=
  (∀ v, (0 : Rat) ≤ x v) ∧
  (∀ e ∈ G, (1 : Rat) ≤ x e.1 + x e.2)

def weightedRatSum {m : Nat} (w : Fin m → Nat) (x : Fin m → Rat) : Rat :=
  ((List.finRange m).map (fun v => (w v : Rat) * x v)).sum

/-- Relational definition of the rational fractional vertex cover value `tau_f^w`. -/
def TauFValue {m : Nat} (G : JointGraph m) (w : Fin m → Nat) (τ : Rat) : Prop :=
  (∃ x, IsFractionalCover G x ∧ weightedRatSum w x = τ) ∧
  (∀ y, IsFractionalCover G y → τ ≤ weightedRatSum w y)

/-- Half-integral cover scaled by 2: `x2 v in {0,1,2}`; edge sums at least 2. -/
def HalfIntegralCover {m : Nat} (G : JointGraph m) (x2 : Fin m → Nat) : Prop :=
  (∀ v, x2 v ≤ 2) ∧ (∀ e ∈ G, 2 ≤ x2 e.1 + x2 e.2)

def halfCoverCost {m : Nat} (w : Fin m → Nat) (x2 : Fin m → Nat) : Nat :=
  sumV (fun v => w v * x2 v)

/-- Relational minimum of scaled half-integral cover cost. -/
def TauFHalfValue {m : Nat} (G : JointGraph m) (w : Fin m → Nat) (τ2 : Nat) : Prop :=
  (∃ x2, HalfIntegralCover G x2 ∧ halfCoverCost w x2 = τ2) ∧
  (∀ y2, HalfIntegralCover G y2 → τ2 ≤ halfCoverCost w y2)

/-- Projective-direction family certificate: `2^t+1` pairwise discrete
`2^t`-class partitions of `4^t` states. -/
structure ProjectiveFamily (t : Nat) where
  dir : Fin (2 ^ t + 1) → TPart t
  class_count : ∀ i, classCount (dir i) = 2 ^ t
  pairwise : ∀ i j, i ≠ j → MeetDiscrete (dir i) (dir j)

/-- Direction assignment for the half-integral support of a cover. -/
structure DirectionAssignment {m : Nat} (G : JointGraph m) (t : Nat)
    (x2 : Fin m → Nat) where
  part : Fin m → TPart t
  class_on_half : ∀ v, x2 v = 1 → classCount (part v) = 2 ^ t
  edge_on_half : ∀ e ∈ G, x2 e.1 = 1 → x2 e.2 = 1 → MeetDiscrete (part e.1) (part e.2)

-- ---------------------------------------------------------------------------
-- General edge/product lemmas
-- ---------------------------------------------------------------------------

private theorem eraseDups_length_of_nodup {α : Type} [BEq α] [LawfulBEq α] {l : List α}
    (h : l.Nodup) : l.eraseDups.length = l.length := by
  induction l with
  | nil => rfl
  | cons a as ih =>
    have hna : a ∉ as := (List.nodup_cons.mp h).1
    have hnod : as.Nodup := (List.nodup_cons.mp h).2
    rw [List.eraseDups_cons]
    have hfilt : as.filter (fun b => !b == a) = as := by
      apply List.filter_eq_self.mpr
      intro b hb
      have hne : b ≠ a := by intro hba; subst hba; exact hna hb
      have hbeq : (b == a) = false := by
        cases hh : (b == a)
        · rfl
        · exact absurd (LawfulBEq.eq_of_beq hh) hne
      simp [hbeq]
    rw [hfilt]
    simp only [List.length_cons]
    rw [ih hnod]

private theorem classCount_discrete_eq (n : Nat) : classCount (discrete n) = n := by
  unfold classCount values discrete
  rw [List.map_id]
  have h := eraseDups_length_of_nodup (List.nodup_finRange n)
  simpa using h

private theorem classCount_meet_ge_domain_of_meetDiscrete {n : Nat} {p q : Part n}
    (h : MeetDiscrete p q) : n ≤ classCount (meet p q) := by
  have hmono := classCount_mono_of_refines h
  rw [classCount_discrete_eq] at hmono
  exact hmono

theorem classCount_product_ge_of_meetDiscrete {n : Nat} {p q : Part n}
    (h : MeetDiscrete p q) : n ≤ classCount p * classCount q := by
  have h1 := classCount_meet_ge_domain_of_meetDiscrete h
  have h2 := classCount_meet_le_mul p q
  omega

theorem meetDiscrete_of_right_discrete {n : Nat} (p : Part n) :
    MeetDiscrete p (discrete n) := by
  unfold MeetDiscrete Refines meet normalizeNat
  intro x y h
  have hpair := (normalizeNat_kernel_iff (fun z => (p z, (discrete n) z)) x y).mp h
  exact congrArg Prod.snd hpair

theorem meetDiscrete_of_left_discrete {n : Nat} (p : Part n) :
    MeetDiscrete (discrete n) p := by
  unfold MeetDiscrete Refines meet normalizeNat
  intro x y h
  have hpair := (normalizeNat_kernel_iff (fun z => ((discrete n) z, p z)) x y).mp h
  exact congrArg Prod.fst hpair

private theorem ceilLog2_pow_two_eq (k : Nat) : ceilLog2 (2 ^ k) = k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    unfold ceilLog2
    have hpowpos : 0 < 2 ^ k := Nat.pow_pos (by decide : 0 < 2)
    have hge1 : 1 ≤ 2 ^ k := by omega
    have hgt : ¬ (2 ^ (k + 1) ≤ 1) := by
      rw [Nat.pow_succ]
      have h2 : 2 ≤ 2 * 2 ^ k := by
        have := Nat.mul_le_mul_left 2 hge1
        simpa using this
      omega
    rw [if_neg hgt]
    have hsubpos : 0 < 2 ^ (k+1) - 1 := by
      rw [Nat.pow_succ]
      have h2 : 2 ≤ 2 * 2 ^ k := by
        have := Nat.mul_le_mul_left 2 hge1
        simpa using this
      omega
    have hne : 2 ^ (k+1) - 1 ≠ 0 := by omega
    have hlog : Nat.log2 (2 ^ (k+1) - 1) = k := by
      rw [Nat.log2_eq_iff hne]
      constructor
      · rw [Nat.pow_succ]
        have := Nat.mul_le_mul_left 2 hge1
        omega
      · rw [Nat.pow_succ]
        have hpos := hpowpos
        omega
    omega

theorem edge_bits_lower_bound {t : Nat} {p q : Part (4 ^ t)}
    (h : MeetDiscrete p q) :
    2 * t ≤ ceilLog2 (classCount p) + ceilLog2 (classCount q) := by
  have hprod : 2 ^ (2 * t) ≤ classCount p * classCount q := by
    have hge := classCount_product_ge_of_meetDiscrete (n := 4 ^ t) h
    have hpow : 2 ^ (2 * t) = 4 ^ t := by
      rw [show (4 : Nat) = 2 ^ 2 by decide, Nat.pow_mul]
    rw [hpow]
    exact hge
  have hp : classCount p ≤ 2 ^ ceilLog2 (classCount p) := ceilLog2_spec _
  have hq : classCount q ≤ 2 ^ ceilLog2 (classCount q) := ceilLog2_spec _
  have hpq : classCount p * classCount q ≤
      2 ^ (ceilLog2 (classCount p) + ceilLog2 (classCount q)) := by
    calc
      classCount p * classCount q ≤
          2 ^ ceilLog2 (classCount p) * 2 ^ ceilLog2 (classCount q) :=
        Nat.mul_le_mul hp hq
      _ = 2 ^ (ceilLog2 (classCount p) + ceilLog2 (classCount q)) := by
        rw [← Nat.pow_add]
  have hle : 2 ^ (2 * t) ≤ 2 ^ (ceilLog2 (classCount p) + ceilLog2 (classCount q)) :=
    Nat.le_trans hprod hpq
  exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp hle

-- ---------------------------------------------------------------------------
-- Certificate-based weighted joint-encoding law
-- ---------------------------------------------------------------------------

structure DualCertificate {m : Nat} (G : JointGraph m) (w : Fin m → Nat)
    (x2 : Fin m → Nat) where
  D : Nat
  hD : 0 < D
  ys : List (Fin m × Fin m × Nat)
  hmem : ∀ y ∈ ys, (y.1, y.2.1) ∈ G
  load : Fin m → Nat
  hload : ∀ v, load v ≤ D * w v
  hswap : ∀ c : Fin m → Nat,
    sumV (fun v => c v * load v) =
      (ys.map (fun y => y.2.2 * (c y.1 + c y.2.1))).sum
  hbalance : 2 * (ys.map (fun y => y.2.2)).sum = D * halfCoverCost w x2

private theorem edge_weighted_sum_lower {m t : Nat} (G : JointGraph m)
    (p : Fin m → TPart t) (hfeas : JointFeasible G t p)
    (ys : List (Fin m × Fin m × Nat)) (hmem : ∀ y ∈ ys, (y.1, y.2.1) ∈ G) :
    2 * t * (ys.map (fun y => y.2.2)).sum ≤
      (ys.map (fun y => y.2.2 * (ceilLog2 (classCount (p y.1)) +
        ceilLog2 (classCount (p y.2.1))))).sum := by
  have hpt : ∀ y ∈ ys, 2 * t * y.2.2 ≤
      y.2.2 * (ceilLog2 (classCount (p y.1)) + ceilLog2 (classCount (p y.2.1))) := by
    intro y hy
    have hedge := edge_bits_lower_bound (t := t) (p := p y.1) (q := p y.2.1)
      (hfeas (y.1, y.2.1) (hmem y hy))
    have hcomm : y.2.2 * (2 * t) ≤ y.2.2 * (ceilLog2 (classCount (p y.1)) +
        ceilLog2 (classCount (p y.2.1))) := Nat.mul_le_mul_left y.2.2 hedge
    rw [Nat.mul_comm (2 * t) y.2.2]
    exact hcomm
  have hsum := list_sum_map_le_mem ys
    (fun y => 2 * t * y.2.2)
    (fun y => y.2.2 * (ceilLog2 (classCount (p y.1)) +
      ceilLog2 (classCount (p y.2.1)))) hpt
  have hlhs : (ys.map (fun y => 2 * t * y.2.2)).sum =
      2 * t * (ys.map (fun y => y.2.2)).sum :=
    list_sum_map_mul_left ys (2 * t) (fun y => y.2.2)
  rwa [hlhs] at hsum

theorem weighted_lower_bound_of_dual {m t : Nat} (G : JointGraph m)
    (w : Fin m → Nat) (x2 : Fin m → Nat)
    (hx2 : HalfIntegralCover G x2) (hcert : DualCertificate G w x2) :
    ∀ p, JointFeasible G t p → t * halfCoverCost w x2 ≤ weightedCeilCost w t p := by
  intro p hpf
  let c : Fin m → Nat := fun v => ceilLog2 (classCount (p v))
  have hedge := edge_weighted_sum_lower G p hpf hcert.ys hcert.hmem
  have hswap := hcert.hswap c
  have hle1 : (hcert.ys.map (fun y => y.2.2 * (c y.1 + c y.2.1))).sum ≤
      sumV (fun v => c v * (hcert.D * w v)) := by
    rw [← hswap]
    exact sumV_le (fun v => Nat.mul_le_mul_left (c v) (hcert.hload v))
  have hle2 : sumV (fun v => c v * (hcert.D * w v)) =
      hcert.D * weightedCeilCost w t p := by
    have hcongr : sumV (fun v => c v * (hcert.D * w v)) =
        sumV (fun v => hcert.D * (w v * c v)) := by
      apply sumV_congr
      intro v
      simp only [Nat.mul_comm, Nat.mul_left_comm, Nat.mul_assoc]
    rw [hcongr, sumV_mul_left]
    rfl
  have hcomb : 2 * t * (hcert.ys.map (fun y => y.2.2)).sum ≤
      hcert.D * weightedCeilCost w t p := by
    calc
      2 * t * (hcert.ys.map (fun y => y.2.2)).sum ≤
          (hcert.ys.map (fun y => y.2.2 * (c y.1 + c y.2.1))).sum := hedge
      _ ≤ sumV (fun v => c v * (hcert.D * w v)) := hle1
      _ = hcert.D * weightedCeilCost w t p := hle2
  have hmul : hcert.D * (t * halfCoverCost w x2) ≤
      hcert.D * weightedCeilCost w t p := by
    calc
      hcert.D * (t * halfCoverCost w x2) = 2 * t * (hcert.ys.map (fun y => y.2.2)).sum := by
        calc
          hcert.D * (t * halfCoverCost w x2) =
              t * (hcert.D * halfCoverCost w x2) := by ac_rfl
          _ = t * (2 * (hcert.ys.map (fun y => y.2.2)).sum) := by rw [hcert.hbalance]
          _ = 2 * t * (hcert.ys.map (fun y => y.2.2)).sum := by ac_rfl
      _ ≤ hcert.D * weightedCeilCost w t p := hcomb
  exact Nat.le_of_mul_le_mul_left hmul hcert.hD

private theorem classCount_top_eq (n : Nat) (hn : 0 < n) : classCount (top n) = 1 := by
  unfold top
  rw [classCount_normalizeNat]
  unfold classCount values
  have hval : (List.map (fun _ : Fin n => ()) (List.finRange n)) =
      List.replicate n () := by
    rw [List.map_const']
    simp [List.length_finRange]
  rw [hval]
  cases n with
  | zero => omega
  | succ k =>
    rw [List.replicate_succ, List.eraseDups_cons]
    simp

/-- Constructed partition realization from a half-integral cover and its
direction assignment: top on x2=0, assigned direction on x2=1, discrete on
x2=2. -/
def coverPartition {m t : Nat} (G : JointGraph m) (x2 : Fin m → Nat)
    (da : DirectionAssignment G t x2) (v : Fin m) : TPart t :=
  if x2 v = 0 then top (4 ^ t)
  else if x2 v = 1 then da.part v
  else discrete (4 ^ t)

theorem coverPartition_feasible {m t : Nat} (G : JointGraph m)
    (x2 : Fin m → Nat) (hx2 : HalfIntegralCover G x2)
    (da : DirectionAssignment G t x2) :
    JointFeasible G t (coverPartition G x2 da) := by
  intro e he
  have hcov := hx2.2 e he
  have hu2 := hx2.1 e.1
  have hv2 := hx2.1 e.2
  have hu_cases : x2 e.1 = 0 ∨ x2 e.1 = 1 ∨ x2 e.1 = 2 := by omega
  have hv_cases : x2 e.2 = 0 ∨ x2 e.2 = 1 ∨ x2 e.2 = 2 := by omega
  rcases hu_cases with hu | hu | hu <;> rcases hv_cases with hv | hv | hv
  · exfalso; omega
  · exfalso; omega
  · -- 0 + 2: top vs discrete
    simp [coverPartition, hu, hv]
    exact meetDiscrete_of_right_discrete (top (4^t))
  · exfalso; omega
  · -- 1 + 1: direction edge condition
    simp [coverPartition, hu, hv]
    exact da.edge_on_half e he hu hv
  · -- 1 + 2: discrete side
    simp [coverPartition, hu, hv]
    exact meetDiscrete_of_right_discrete (da.part e.1)
  · -- 2 + 0: discrete side
    simp [coverPartition, hu, hv]
    exact meetDiscrete_of_left_discrete (top (4^t))
  · -- 2 + 1: discrete side
    simp [coverPartition, hu, hv]
    exact meetDiscrete_of_left_discrete (da.part e.2)
  · -- 2 + 2: discrete side
    simp [coverPartition, hu, hv]
    exact meetDiscrete_of_left_discrete (discrete (4^t))

private theorem cover_vertex_bits {m t : Nat} (G : JointGraph m)
    (x2 : Fin m → Nat) (hx2 : HalfIntegralCover G x2)
    (da : DirectionAssignment G t x2) (v : Fin m) :
    ceilLog2 (classCount (coverPartition G x2 da v)) = t * x2 v := by
  have hv_le := hx2.1 v
  have hv_cases : x2 v = 0 ∨ x2 v = 1 ∨ x2 v = 2 := by omega
  rcases hv_cases with hv | hv | hv
  · have hc : classCount (top (4^t)) = 1 := classCount_top_eq (4^t) (Nat.pow_pos (by decide : 0 < 4))
    have hz : ceilLog2 1 = 0 := by decide
    simp [coverPartition, hv, hc, hz]
  · have hcl := da.class_on_half v hv
    simp [coverPartition, hv, hcl, ceilLog2_pow_two_eq]
  · have hdiscrete : classCount (discrete (4^t)) = 4^t := classCount_discrete_eq _
    have hpow : 4^t = 2^(2*t) := by
      rw [show (4 : Nat) = 2^2 by decide, Nat.pow_mul]
    have hnot0 : x2 v ≠ 0 := by omega
    have hnot1 : x2 v ≠ 1 := by omega
    simp only [coverPartition, hnot0, hnot1, ↓reduceIte]
    rw [hdiscrete, hpow, ceilLog2_pow_two_eq, hv]
    omega

theorem weightedCeilCost_coverPartition {m t : Nat} (G : JointGraph m)
    (w : Fin m → Nat) (x2 : Fin m → Nat)
    (hx2 : HalfIntegralCover G x2)
    (da : DirectionAssignment G t x2) :
    weightedCeilCost w t (coverPartition G x2 da) = t * halfCoverCost w x2 := by
  unfold weightedCeilCost halfCoverCost
  have hcongr : sumV (fun v => w v * ceilLog2 (classCount (coverPartition G x2 da v))) =
      sumV (fun v => t * (w v * x2 v)) := by
    apply sumV_congr
    intro v
    rw [cover_vertex_bits G x2 hx2 da v]
    ac_rfl
  rw [hcongr, sumV_mul_left]

theorem weighted_joint_encoding_law_certified {m t : Nat} (G : JointGraph m)
    (w : Fin m → Nat) (x2 : Fin m → Nat)
    (hx2 : HalfIntegralCover G x2)
    (da : DirectionAssignment G t x2)
    (hcert : DualCertificate G w x2) :
    CtValue G w t (t * halfCoverCost w x2) := by
  constructor
  · exact ⟨coverPartition G x2 da, coverPartition_feasible G x2 hx2 da,
      weightedCeilCost_coverPartition G w x2 hx2 da⟩
  · intro p hp
    exact weighted_lower_bound_of_dual G w x2 hx2 hcert p hp


-- ---------------------------------------------------------------------------
-- Clique threshold formalization
-- ---------------------------------------------------------------------------

/-- Recursive vertex sum in the `Fin.succ` order (matches `List.finRange`). -/
def sumFin : (m : Nat) → (Fin m → Nat) → Nat
  | 0, _ => 0
  | m + 1, f => f 0 + sumFin m (fun i => f i.succ)

private theorem sumFin_congr {m : Nat} {f g : Fin m → Nat} (h : ∀ i, f i = g i) :
    sumFin m f = sumFin m g := by
  induction m with
  | zero => rfl
  | succ m ih =>
    unfold sumFin
    rw [h 0, ih (fun i => h i.succ)]

private theorem sumFin_const (m a : Nat) : sumFin m (fun _ => a) = m * a := by
  induction m with
  | zero => simp [sumFin]
  | succ m ih =>
    unfold sumFin
    rw [ih, Nat.succ_mul]
    exact Nat.add_comm a (m * a)

private theorem sumFin_const_lower {m : Nat} {a : Nat} {f : Fin m → Nat}
    (h : ∀ i, a ≤ f i) : m * a ≤ sumFin m f := by
  induction m with
  | zero => simp [sumFin]
  | succ m ih =>
    unfold sumFin
    have h0 : a ≤ f 0 := h 0
    have hrest : m * a ≤ sumFin m (fun i => f i.succ) :=
      ih (fun i => h i.succ)
    calc
      (m + 1) * a = m * a + a := by rw [Nat.succ_mul]
      _ ≤ sumFin m (fun i => f i.succ) + f 0 := Nat.add_le_add hrest h0
      _ = f 0 + sumFin m (fun i => f i.succ) := Nat.add_comm _ _

private theorem sumV_eq_sumFin {m : Nat} (f : Fin m → Nat) : sumV f = sumFin m f := by
  induction m with
  | zero => rfl
  | succ m ih =>
    unfold sumV sumFin
    rw [List.finRange_succ, List.map_cons, List.sum_cons]
    have hmap : List.map f (List.map Fin.succ (List.finRange m)) =
        List.map (fun i : Fin m => f i.succ) (List.finRange m) := by
      rw [List.map_map]
      rfl
    rw [hmap]
    change f 0 + sumV (fun i : Fin m => f i.succ) =
      f 0 + sumFin m (fun i : Fin m => f i.succ)
    rw [ih]

private theorem sumFin_one (f : Fin 1 → Nat) : sumFin 1 f = f 0 := by
  unfold sumFin
  rfl

private theorem sumFin_two (c : Fin 2 → Nat) : sumFin 2 c = c 0 + c 1 := by
  unfold sumFin
  rw [sumFin_one]
  rfl

private theorem succ_zero_ne (m : Nat) (i : Fin m) : i.succ ≠ (0 : Fin (m+1)) := by
  intro h
  have hv : i.val + 1 = 0 := by
    have hh := congrArg Fin.val h
    simpa using hh
  omega

private theorem clique_sum_lower_two (t : Nat) (c : Fin 2 → Nat)
    (h : ∀ i j, i ≠ j → 2 * t ≤ c i + c j) : 2 * t ≤ sumFin 2 c := by
  have h01 := h 0 1 (by decide)
  rw [sumFin_two]
  exact h01

private theorem clique_sum_lower_aux (m t : Nat) (hm : 2 ≤ m) (c : Fin m → Nat)
    (h : ∀ i j, i ≠ j → 2 * t ≤ c i + c j) : m * t ≤ sumFin m c := by
  induction m with
  | zero => omega
  | succ m ih =>
    cases m with
    | zero => omega
    | succ k =>
      cases k with
      | zero => exact clique_sum_lower_two t c h
      | succ j =>
        have hm' : 2 ≤ j + 2 := by omega
        let rest : Fin (j+2) → Nat := fun i => c i.succ
        have hrest : ∀ i q : Fin (j+2), i ≠ q → 2*t ≤ rest i + rest q := by
          intro i q hij
          apply h
          intro heq
          apply hij
          exact Fin.succ_inj.mp heq
        let first : Nat := c 0
        have hsum : sumFin (j+3) c = first + sumFin (j+2) rest := rfl
        rw [hsum]
        by_cases hle : t ≤ first
        · have ihrest := ih hm' rest hrest
          have hgoal : (j+3)*t = (j+2)*t + t := by
            rw [show j+3 = (j+2)+1 by omega, Nat.succ_mul]
          rw [hgoal]
          have hcomb := Nat.add_le_add ihrest hle
          rwa [Nat.add_comm (sumFin (j+2) rest) first] at hcomb
        · have hlt : first < t := by omega
          have hconst : ∀ i : Fin (j+2), 2*t - first ≤ rest i := by
            intro i
            have hne : i.succ ≠ (0 : Fin (j+3)) := succ_zero_ne (j+2) i
            have hi := h i.succ 0 hne
            dsimp [rest, first] at *
            omega
          have hconstsum := sumFin_const_lower hconst
          have hge : t ≤ 2*t - first := by omega
          have hmul : (j+1) * t ≤ (j+1) * (2*t - first) :=
            Nat.mul_le_mul_left (j+1) hge
          have hleft : (j+2) * (2*t - first) =
              (2*t - first) + (j+1) * (2*t - first) := by
            rw [show j+2 = (j+1)+1 by omega, Nat.succ_mul]
            rw [Nat.add_comm]
          have hright : (j+3)*t = 2*t + (j+1)*t := by
            rw [show j+3 = (j+1)+2 by omega, Nat.add_mul]
            omega
          have hfin : (j+3)*t ≤ first + (j+2) * (2*t - first) := by
            rw [hright, hleft]
            -- first + ((2t-first) + (j+1)*(2t-first)) = 2t + ...
            have hsub : first + (2*t - first) = 2*t := by omega
            calc
              2*t + (j+1)*t ≤ 2*t + (j+1)*(2*t - first) :=
                Nat.add_le_add_left hmul (2*t)
              _ = first + ((2*t - first) + (j+1)*(2*t - first)) := by
                rw [← Nat.add_assoc, hsub]
          exact Nat.le_trans hfin (Nat.add_le_add_left hconstsum first)

/-- Clique feasibility in the pure partition model. -/
def CliqueFeasible (m : Nat) (t : Nat) (p : Fin m → TPart t) : Prop :=
  ∀ i j, i ≠ j → MeetDiscrete (p i) (p j)

/-- Exact minimum weighted (unweighted w=1) ceiling cost on the clique `K_m`. -/
def CliqueCtValue (m t k : Nat) : Prop :=
  (∃ p : Fin m → TPart t, CliqueFeasible m t p ∧ weightedCeilCost (fun _ => 1) t p = k) ∧
  (∀ p : Fin m → TPart t, CliqueFeasible m t p → k ≤ weightedCeilCost (fun _ => 1) t p)

theorem clique_lower_bound {m t : Nat} (hm : 2 ≤ m) (p : Fin m → TPart t)
    (hf : CliqueFeasible m t p) :
    m * t ≤ weightedCeilCost (fun _ => 1) t p := by
  let c : Fin m → Nat := fun v => ceilLog2 (classCount (p v))
  have hc : weightedCeilCost (fun _ => 1) t p = sumFin m c := by
    unfold weightedCeilCost c
    rw [sumV_eq_sumFin]
    apply sumFin_congr
    intro v
    simp
  rw [hc]
  exact clique_sum_lower_aux m t hm c
    (fun i j hij => edge_bits_lower_bound (t := t) (p := p i) (q := p j) (hf i j hij))

/-- Upper construction on cliques from a `ProjectiveFamily` certificate. -/
theorem clique_upper_of_projective_family {m t : Nat} (F : ProjectiveFamily t)
    (hm : 2 ≤ m) (hmle : m ≤ 2 ^ t + 1) :
    ∃ p : Fin m → TPart t, CliqueFeasible m t p ∧ weightedCeilCost (fun _ => 1) t p = m * t := by
  let emb : Fin m → Fin (2 ^ t + 1) := fun v =>
    ⟨v.val, Nat.lt_of_lt_of_le v.isLt hmle⟩
  let p : Fin m → TPart t := fun v => F.dir (emb v)
  have hemb_inj : ∀ i j : Fin m, emb i = emb j → i = j := by
    intro i j h
    apply Fin.ext
    exact congrArg (fun x : Fin (2 ^ t + 1) => x.val) h
  have hfeas : CliqueFeasible m t p := by
    intro i j hij
    apply F.pairwise
    intro heq
    exact hij (hemb_inj i j heq)
  have hcost : weightedCeilCost (fun _ => 1) t p = m * t := by
    unfold weightedCeilCost p
    rw [sumV_eq_sumFin]
    have hcongr : sumFin m (fun v => 1 * ceilLog2 (classCount (F.dir (emb v)))) =
        sumFin m (fun _ => t) := by
      apply sumFin_congr
      intro v
      rw [F.class_count (emb v), ceilLog2_pow_two_eq]
      simp
    rw [hcongr, sumFin_const]
  exact ⟨p, hfeas, hcost⟩

theorem clique_threshold_of_projective_family {m t : Nat} (F : ProjectiveFamily t)
    (hm : 2 ≤ m) (hmle : m ≤ 2 ^ t + 1) :
    CliqueCtValue m t (m * t) := by
  constructor
  · exact clique_upper_of_projective_family F hm hmle
  · intro p hf
    exact clique_lower_bound hm p hf

-- ---------------------------------------------------------------------------
-- Regularization taxonomy (constants allowed vs constants forbidden)
-- ---------------------------------------------------------------------------

def JointFeasibleNoConst {m : Nat} (G : JointGraph m) (t : Nat)
    (p : Fin m → TPart t) : Prop :=
  JointFeasible G t p ∧ ∀ v, 2 ≤ classCount (p v)

def CtValueNoConst {m : Nat} (G : JointGraph m) (w : Fin m → Nat) (t k : Nat) : Prop :=
  (∃ p, JointFeasibleNoConst G t p ∧ weightedCeilCost w t p = k) ∧
  (∀ p, JointFeasibleNoConst G t p → k ≤ weightedCeilCost w t p)

inductive OrganizationRegime where
  | constantsAllowed
  | constantsForbidden
  | productForm
  deriving DecidableEq

def star2Graph : JointGraph 3 := [(0, 1), (0, 2)]

private theorem ceilLog2_ge_one {n : Nat} (h : 2 ≤ n) : 1 ≤ ceilLog2 n := by
  unfold ceilLog2
  have hgt : ¬ n ≤ 1 := by omega
  rw [if_neg hgt]
  omega


-- ---------------------------------------------------------------------------
-- Concrete projective family at t=2 and regularization star certificates
-- ---------------------------------------------------------------------------

def projectiveFamily_two : ProjectiveFamily 2 where
  dir := Gstar.dirPart5
  class_count := Gstar.dirPart5_classCount
  pairwise := Gstar.dirPart5_meetDiscrete

theorem clique_threshold_two (m : Nat) (hm : 2 ≤ m) (hmle : m ≤ 5) :
    CliqueCtValue m 2 (m * 2) :=
  clique_threshold_of_projective_family projectiveFamily_two hm (by omega)

private theorem sumFin_three (c : Fin 3 → Nat) : sumFin 3 c = c 0 + c 1 + c 2 := by
  unfold sumFin
  rw [sumFin_two]
  have h1 : (0 : Fin 2).succ = (1 : Fin 3) := by apply Fin.ext; rfl
  have h2 : (1 : Fin 2).succ = (2 : Fin 3) := by apply Fin.ext; rfl
  change c 0 + (c (0 : Fin 2).succ + c (1 : Fin 2).succ) = c 0 + c 1 + c 2
  rw [h1, h2]
  ac_rfl

def allowedStarPart : Fin 3 → TPart 1 := fun v =>
  if v = 0 then discrete 4 else top 4

def forbiddenStarPart : Fin 3 → TPart 1 := fun v =>
  if v = 0 then match0 else match1

private theorem match0_match1 : MeetDiscrete match0 match1 := by
  unfold MeetDiscrete Refines meet normalizeNat match0 match1
  decide

private theorem classCount_match0_eq : classCount match0 = 2 := by
  unfold classCount values match0
  decide

private theorem classCount_match1_eq : classCount match1 = 2 := by
  unfold classCount values match1
  decide

private theorem star_allowed_feasible : JointFeasible star2Graph 1 allowedStarPart := by
  intro e he
  simp only [star2Graph, List.mem_cons, List.not_mem_nil, or_false] at he
  rcases he with rfl | rfl
  · change MeetDiscrete (discrete 4) (top 4)
    exact meetDiscrete_of_left_discrete (top 4)
  · change MeetDiscrete (discrete 4) (top 4)
    exact meetDiscrete_of_left_discrete (top 4)

private theorem star_allowed_cost :
    weightedCeilCost (fun _ => 1) 1 allowedStarPart = 2 := by
  unfold weightedCeilCost allowedStarPart sumV TPart
  decide

private theorem star_forbidden_feasible :
    JointFeasibleNoConst star2Graph 1 forbiddenStarPart := by
  constructor
  · intro e he
    simp only [star2Graph, List.mem_cons, List.not_mem_nil, or_false] at he
    rcases he with rfl | rfl
    · change MeetDiscrete match0 match1
      exact match0_match1
    · change MeetDiscrete match0 match1
      exact match0_match1
  · intro v
    unfold forbiddenStarPart
    by_cases h : v = 0
    · simp [h, classCount_match0_eq]
    · simp [h, classCount_match1_eq]

private theorem star_forbidden_cost :
    weightedCeilCost (fun _ => 1) 1 forbiddenStarPart = 3 := by
  unfold weightedCeilCost forbiddenStarPart sumV TPart
  decide

theorem star_constants_allowed_exact :
    CtValue star2Graph (fun _ => 1) 1 2 := by
  constructor
  · exact ⟨allowedStarPart, star_allowed_feasible, star_allowed_cost⟩
  · intro p hp
    let c : Fin 3 → Nat := fun v => ceilLog2 (classCount (p v))
    have hcost : weightedCeilCost (fun _ => 1) 1 p = sumFin 3 c := by
      unfold weightedCeilCost c
      rw [sumV_eq_sumFin]
      apply sumFin_congr
      intro v
      simp
    have hedge : 2 ≤ c 0 + c 1 :=
      edge_bits_lower_bound (t := 1) (p := p 0) (q := p 1)
        (hp (0, 1) (by simp [star2Graph]))
    rw [hcost, sumFin_three]
    omega

theorem star_constants_forbidden_exact :
    CtValueNoConst star2Graph (fun _ => 1) 1 3 := by
  constructor
  · exact ⟨forbiddenStarPart, star_forbidden_feasible, star_forbidden_cost⟩
  · intro p hp
    let c : Fin 3 → Nat := fun v => ceilLog2 (classCount (p v))
    have hcost : weightedCeilCost (fun _ => 1) 1 p = sumFin 3 c := by
      unfold weightedCeilCost c
      rw [sumV_eq_sumFin]
      apply sumFin_congr
      intro v
      simp
    have hge1 : ∀ v, 1 ≤ c v := by
      intro v
      exact ceilLog2_ge_one (hp.2 v)
    have hsum := sumFin_const_lower (m := 3) (a := 1) (f := c) hge1
    rw [hcost]
    omega

/-- Concrete regularization-type separation: constants allowed attains cost 2
on `K_{1,2}` while constants forbidden raises the exact optimum to 3. -/
theorem regularization_constants_gap :
    CtValue star2Graph (fun _ => 1) 1 2 ∧
      CtValueNoConst star2Graph (fun _ => 1) 1 3 :=
  ⟨star_constants_allowed_exact, star_constants_forbidden_exact⟩

end JointEncoding
end NecessaryOrganization
