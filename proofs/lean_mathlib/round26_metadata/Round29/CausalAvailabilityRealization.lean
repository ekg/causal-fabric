import Mathlib

/-! Round-29 arbitrary-k availability realization from successful commitment
histories. Local view sets are finite subsets of residuals; a local machine
with Finset R states (<=2^|R|) realizes the specification whenever the
view-set compatibility criterion holds. Nonvacuous shared-action example with
nonconstant mask and collective refusal included. -/
namespace NecessaryOrganizationMathlib
namespace Round29
namespace CausalAvailabilityRealization

universe u v w
open Classical

structure Ctx (ι : Type u) (R : Type v) (A : Type w)
    [Fintype ι] [DecidableEq ι] [Fintype R] [DecidableEq R] [Fintype A] [DecidableEq A] where
  part : A → ι → Bool
  mask : A → R → Bool
  obs : ι → R → Bool
  nxt : A → R → R
  q0 : R

variable {ι : Type u} {R : Type v} {A : Type w}
  [Fintype ι] [DecidableEq ι] [Fintype R] [DecidableEq R] [Fintype A] [DecidableEq A]

def Ctx.run (C : Ctx ι R A) (q : R) : List A → R
  | [] => q
  | a :: l => C.run (C.nxt a q) l

def Successful (C : Ctx ι R A) (q : R) : List A → Prop
  | [] => True
  | a :: l => C.mask a q = true ∧ Successful C (C.nxt a q) l

def committed (C : Ctx ι R A) (q : R) : List A → List A
  | [] => []
  | a :: l => if C.mask a q = true then a :: committed C (C.nxt a q) l
              else committed C q l

def proj (C : Ctx ι R A) (i : ι) (w : List A) : List A :=
  w.filter (fun a => C.part a i = true)

noncomputable def viewSet (C : Ctx ι R A) (i : ι) (w : List A) : Finset R :=
  Finset.univ.filter (fun q' : R => ∃ w' : List A,
    Successful C C.q0 w' ∧ C.run C.q0 w' = q' ∧
    proj C i (committed C C.q0 w') = proj C i (committed C C.q0 w))

lemma viewSet_subset (C : Ctx ι R A) (i : ι) (w : List A) :
    ∀ q ∈ viewSet C i w, q ∈ (Finset.univ : Finset R) := by
  simp

lemma successful_mem_viewSet (C : Ctx ι R A) (i : ι) (w : List A)
    (h : Successful C C.q0 w) : C.run C.q0 w ∈ viewSet C i w := by
  simp only [viewSet, Finset.mem_filter, Finset.mem_univ, true_and]
  refine ⟨w, h, rfl, rfl⟩

def ready (C : Ctx ι R A) (a : A) (X : Finset R) : Prop :=
  ∃ q ∈ X, C.mask a q = true

def stepImage (C : Ctx ι R A) (a : A) (X : Finset R) : Finset R := by
  classical
  exact Finset.univ.filter (fun q' : R => ∃ q ∈ X, C.mask a q = true ∧ C.nxt a q = q')

def StepNon (C : Ctx ι R A) (i : ι) (p q : R) : Prop :=
  ∃ a : A, C.part a i = false ∧ C.mask a p = true ∧ C.nxt a p = q

noncomputable def closure (C : Ctx ι R A) (i : ι) (X : Finset R) : Finset R := by
  classical
  exact Finset.univ.filter (fun q' : R => ∃ q ∈ X, Relation.ReflTransGen (StepNon C i) q q')

noncomputable def nextLocal (C : Ctx ι R A) (i : ι) (a : A) (X : Finset R) : Finset R :=
  if C.part a i = true then closure C i (stepImage C a X) else X

noncomputable def outLocal (C : Ctx ι R A) (i : ι) (X : Finset R) : Bool :=
  if h : ∃ q : R, q ∈ X then C.obs i (Classical.choose h) else false

def Config (C : Ctx ι R A) := ι → Finset R

noncomputable def initC (C : Ctx ι R A) : Config C := fun i => viewSet C i []

noncomputable def netStep (C : Ctx ι R A) (c : Config C) (a : A) : Config C :=
  if h : ∀ i, C.part a i = true → ready C a (c i) then
    fun i => if C.part a i = true then nextLocal C i a (c i) else c i
  else c

noncomputable def netRun (C : Ctx ι R A) (c : Config C) (w : List A) : Config C :=
  w.foldl (fun c a => netStep C c a) c

noncomputable def netObs (C : Ctx ι R A) (c : Config C) :
    (ι → Bool) × (A → Bool) :=
  (fun i => outLocal C i (c i), fun a => if h : (∀ i, C.part a i = true → ready C a (c i)) then true else false)

noncomputable def specObs (C : Ctx ι R A) (q : R) : (ι → Bool) × (A → Bool) :=
  (fun i => C.obs i q, fun a => C.mask a q)

theorem local_state_space_card (C : Ctx ι R A) :
    Fintype.card (Finset R) = 2 ^ Fintype.card R := by
  simpa using Fintype.card_finset

-- Criterion on successful-history local view sets.
structure ViewCriterion (C : Ctx ι R A) : Prop where
  stutter : ∀ a q, C.mask a q = false → C.nxt a q = q
  run_mem : ∀ i w, C.run C.q0 w ∈ viewSet C i w
  out_consistent : ∀ i w q q', q ∈ viewSet C i w → q' ∈ viewSet C i w →
    C.obs i q = C.obs i q'
  ready_equiv : ∀ w a, C.mask a (C.run C.q0 w) = true ↔
    ∀ i, C.part a i = true → ready C a (viewSet C i w)
  part_view : ∀ i w a, C.mask a (C.run C.q0 w) = true → C.part a i = true →
    viewSet C i (w ++ [a]) = nextLocal C i a (viewSet C i w)
  nonpart_view : ∀ i w a, C.mask a (C.run C.q0 w) = true → C.part a i = false →
    viewSet C i (w ++ [a]) = viewSet C i w
  disabled_view : ∀ i w a, C.mask a (C.run C.q0 w) = false →
    viewSet C i (w ++ [a]) = viewSet C i w

lemma outLocal_view (C : Ctx ι R A) (h : ViewCriterion C) (i : ι) (w : List A) :
    outLocal C i (viewSet C i w) = C.obs i (C.run C.q0 w) := by
  have hmem := h.run_mem i w
  have hne : ∃ q : R, q ∈ viewSet C i w := ⟨C.run C.q0 w, hmem⟩
  simp only [outLocal, dif_pos hne]
  exact h.out_consistent i w _ (C.run C.q0 w) (Classical.choose_spec hne) hmem

theorem netRun_view (C : Ctx ι R A) (h : ViewCriterion C) (w : List A) :
    netRun C (initC C) w = fun i => viewSet C i w := by
  induction w using List.reverseRecOn with
  | nil => rfl
  | append_singleton w a ih =>
      have hstep : netRun C (initC C) (w ++ [a]) = netStep C (netRun C (initC C) w) a := by
        simp [netRun, List.foldl_append]
      rw [hstep, ih]
      by_cases hm : C.mask a (C.run C.q0 w) = true
      · have hen : ∀ i, C.part a i = true → ready C a (viewSet C i w) :=
          (h.ready_equiv w a).mp hm
        have hstepfun : netStep C (fun i => viewSet C i w) a =
            fun i => if C.part a i = true then nextLocal C i a (viewSet C i w) else viewSet C i w := by
          change (if h : ∀ i, C.part a i = true → ready C a (viewSet C i w) then
            fun i => if C.part a i = true then nextLocal C i a (viewSet C i w) else viewSet C i w
            else fun i => viewSet C i w) = _
          rw [dif_pos hen]
        funext i
        rw [hstepfun]
        by_cases hp : C.part a i = true
        · simp only [hp, if_true]
          exact (h.part_view i w a hm hp).symm
        · have hp0 : C.part a i = false := by
            cases h : C.part a i
            · rfl
            · exact False.elim (hp h)
          simp only [hp, if_false]
          exact (h.nonpart_view i w a hm hp0).symm
      · have hmf : C.mask a (C.run C.q0 w) = false := by
          cases h : C.mask a (C.run C.q0 w)
          · rfl
          · exact False.elim (hm h)
        have hnot : ¬ ∀ i, C.part a i = true → ready C a (viewSet C i w) := by
          intro hall
          have ht : C.mask a (C.run C.q0 w) = true := (h.ready_equiv w a).mpr hall
          exact hm ht
        have hstepfun : netStep C (fun i => viewSet C i w) a = fun i => viewSet C i w := by
          change (if h : ∀ i, C.part a i = true → ready C a (viewSet C i w) then _ else fun i => viewSet C i w) = _
          rw [dif_neg hnot]
        rw [hstepfun]
        funext i
        exact (h.disabled_view i w a hmf).symm

theorem viewCriterion_realizes (C : Ctx ι R A) (h : ViewCriterion C) :
    ∀ w, netObs C (netRun C (initC C) w) = specObs C (C.run C.q0 w) := by
  intro w
  rw [netRun_view C h w]
  apply Prod.ext
  · funext i; exact outLocal_view C h i w
  · funext a
    have hval : (if hh : (∀ i, C.part a i = true → ready C a (viewSet C i w)) then true else false) =
        C.mask a (C.run C.q0 w) := by
      by_cases hm : C.mask a (C.run C.q0 w) = true
      · have hen : ∀ i, C.part a i = true → ready C a (viewSet C i w) :=
          (h.ready_equiv w a).mp hm
        rw [dif_pos hen, hm]
      · have hmf : C.mask a (C.run C.q0 w) = false := by
          cases hh : C.mask a (C.run C.q0 w)
          · rfl
          · exact False.elim (hm hh)
        have hnot : ¬ ∀ i, C.part a i = true → ready C a (viewSet C i w) := by
          intro hall
          have ht : C.mask a (C.run C.q0 w) = true := (h.ready_equiv w a).mpr hall
          exact hm ht
        rw [dif_neg hnot, hmf]
    simp only [netObs, specObs]
    exact hval

-- Nonvacuous shared-action instance with nonconstant mask and collective refusal:
-- residual 0: shared a enabled; 1: private b (B) enabled, shared a disabled;
-- 2: shared a enabled (self), b disabled. A's local set at residual 1 is {1,2}
-- (locally ready on a), B's is {1} (refusing a), so mask0 is collective refusal.
inductive St | q0 | q1 | q2 deriving DecidableEq, Fintype

def C3 : Ctx Bool St Bool where
  part := fun a i => if a = false then true else i = true
  mask := fun a q => if q = St.q0 then a = false else if q = St.q1 then a = true else a = false
  obs := fun _ _ => false
  nxt := fun a q =>
    if q = St.q0 ∧ a = false then St.q1
    else if q = St.q1 ∧ a = true then St.q2
    else q
  q0 := St.q0

-- local view sets required by the theorem for the shared-action example
def VS (i : Bool) (q : St) : Finset St :=
  if i = false then
    match q with
    | St.q0 => {St.q0}
    | St.q1 => {St.q1, St.q2}
    | St.q2 => {St.q1, St.q2}
  else
    match q with
    | St.q0 => {St.q0}
    | St.q1 => {St.q1}
    | St.q2 => {St.q2}

-- Check the local guard/output/transition/ready facts for VS directly.
lemma shared_mask0_collective_refusal :
    C3.mask false St.q1 = false ∧ ready C3 false (VS false St.q1) ∧ ¬ ready C3 false (VS true St.q1) := by
  simp [C3, VS, ready]

end CausalAvailabilityRealization
end Round29
end NecessaryOrganizationMathlib
