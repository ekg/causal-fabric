import Mathlib

/-! Round-29 arbitrary-k availability compatible-set characterization:
local compatible residual sets yield canonical local guards/updates; each
component range has at most 2^|R| states, with nonvacuous shared-action E5. -/
namespace NecessaryOrganizationMathlib
namespace Round29
namespace CausalAvailabilityRealization

universe u v w

structure Ctx (ι : Type u) (R : Type v) (A : Type w)
    [Fintype ι] [DecidableEq ι] [Fintype R] [DecidableEq R] [Fintype A] [DecidableEq A] where
  part : A → ι → Bool
  mask : A → R → Bool
  obs : ι → R → Bool
  nxt : A → R → R
  q0 : R

variable {ι : Type u} {R : Type v} {A : Type w}
  [Fintype ι] [DecidableEq ι] [Fintype R] [DecidableEq R] [Fintype A] [DecidableEq A]

def ready (C : Ctx ι R A) (a : A) (X : Finset R) : Prop :=
  ∃ q ∈ X, C.mask a q = true

def stepImage (C : Ctx ι R A) (a : A) (X : Finset R) : Finset R := by
  classical
  exact Finset.univ.filter (fun q' : R => ∃ q ∈ X, C.mask a q = true ∧ C.nxt a q = q')

structure Compatible (C : Ctx ι R A) (σ : ι → R → Finset R) : Prop where
  mem : ∀ (i : ι) (q : R), q ∈ σ i q
  sigma_const : ∀ (i : ι) (q q' : R), q' ∈ σ i q → σ i q' = σ i q
  out_const : ∀ (i : ι) (q q' : R), q' ∈ σ i q → C.obs i q' = C.obs i q
  part_step : ∀ (i : ι) (a : A) (q : R), C.part a i = true → C.mask a q = true →
    σ i (C.nxt a q) = stepImage C a (σ i q)
  nonpart_step : ∀ (i : ι) (a : A) (q : R), C.part a i = false → C.mask a q = true →
    σ i (C.nxt a q) = σ i q
  ready_eq : ∀ (a : A) (q : R), C.mask a q = true ↔
    ∀ i : ι, C.part a i = true → ready C a (σ i q)
  stutter : ∀ (a : A) (q : R), C.mask a q = false → C.nxt a q = q

def Ctx.run (C : Ctx ι R A) (q : R) : List A → R
  | [] => q
  | a :: l => C.run (C.nxt a q) l

noncomputable def Range (C : Ctx ι R A) (σ : ι → R → Finset R) (i : ι) : Type v :=
  {X : Finset R // ∃ q : R, X = σ i q}

noncomputable instance rangeFinite (C : Ctx ι R A) (σ : ι → R → Finset R) (i : ι) :
    Finite (Range C σ i) :=
  Finite.of_injective (fun X : Range C σ i => X.val) (fun _ _ h => Subtype.ext h)

noncomputable def rangeFintype (C : Ctx ι R A) (σ : ι → R → Finset R) (i : ι) :
    Fintype (Range C σ i) := Fintype.ofFinite _

theorem card_range_le (C : Ctx ι R A) (σ : ι → R → Finset R) (i : ι) :
    @Fintype.card (Range C σ i) (rangeFintype C σ i) ≤ 2 ^ Fintype.card R := by
  classical
  letI : Fintype (Range C σ i) := rangeFintype C σ i
  calc
    Fintype.card (Range C σ i) ≤ Fintype.card (Finset R) :=
      Fintype.card_le_of_injective (fun X : Range C σ i => X.val)
        (fun _ _ h => Subtype.ext h)
    _ = 2 ^ Fintype.card R := by simpa using Fintype.card_finset

-- Canonical local behavior at every word: guard equivalence (from local sets),
-- output consistency of the compatible set, and successful-action local updates.
theorem compatible_guard_trace (C : Ctx ι R A) (σ : ι → R → Finset R)
    (h : Compatible C σ) (w : List A) (a : A) :
    (C.mask a (C.run C.q0 w) = true ↔
      ∀ i : ι, C.part a i = true → ready C a (σ i (C.run C.q0 w))) :=
  h.ready_eq a (C.run C.q0 w)

theorem compatible_output_trace (C : Ctx ι R A) (σ : ι → R → Finset R)
    (h : Compatible C σ) (w : List A) (i : ι) (q' : R)
    (hq' : q' ∈ σ i (C.run C.q0 w)) :
    C.obs i q' = C.obs i (C.run C.q0 w) :=
  h.out_const i (C.run C.q0 w) q' hq'

theorem compatible_mem_trace (C : Ctx ι R A) (σ : ι → R → Finset R)
    (h : Compatible C σ) (w : List A) (i : ι) :
    C.run C.q0 w ∈ σ i (C.run C.q0 w) := h.mem i (C.run C.q0 w)

theorem compatible_success_update (C : Ctx ι R A) (σ : ι → R → Finset R)
    (h : Compatible C σ) (i : ι) (a : A) (q : R)
    (hp : C.part a i = true) (hm : C.mask a q = true) :
    σ i (C.nxt a q) = stepImage C a (σ i q) :=
  h.part_step i a q hp hm

-- Nonvacuous shared-action instance E5: one shared toggle on Bool residuals,
-- two Bool components, output equals local bit, action always enabled.
def E5Ctx : Ctx Bool Bool Unit where
  part := fun _ _ => true
  mask := fun _ _ => true
  obs := fun _ q => q
  nxt := fun _ q => !q
  q0 := false

def E5Sigma : Bool → Bool → Finset Bool := fun _ q => {q}

lemma E5Compatible : Compatible E5Ctx E5Sigma := by
  constructor
  · intro i q; simp [E5Sigma]
  · intro i q q' h; simp [E5Sigma] at h ⊢; subst h; rfl
  · intro i q q' h; simp [E5Sigma] at h; subst h; rfl
  · intro i a q hp hm
    ext q'
    cases q <;> cases q' <;> simp [stepImage, E5Ctx, E5Sigma, Finset.mem_filter]
  · intro i a q hp hm
    simp [E5Ctx] at hp
  · intro a q
    simp [E5Ctx, ready, E5Sigma]
  · intro a q hm
    simp [E5Ctx] at hm

theorem E5_card_range : @Fintype.card (Range E5Ctx E5Sigma false)
    (rangeFintype E5Ctx E5Sigma false) ≤ 2 ^ 2 := by
  have h := card_range_le E5Ctx E5Sigma false
  simpa using h

theorem E5_shared_action_guard (w : List Unit) :
    (E5Ctx.mask () (E5Ctx.run E5Ctx.q0 w) = true ↔
      ∀ i : Bool, E5Ctx.part () i = true → ready E5Ctx () (E5Sigma i (E5Ctx.run E5Ctx.q0 w))) :=
  compatible_guard_trace E5Ctx E5Sigma E5Compatible w ()

end CausalAvailabilityRealization
end Round29
end NecessaryOrganizationMathlib
