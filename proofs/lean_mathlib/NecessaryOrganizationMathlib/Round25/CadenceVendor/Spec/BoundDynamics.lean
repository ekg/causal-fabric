import NecessaryOrganizationMathlib.Round25.CadenceVendor.Bound
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.Order.Floor.Ring

/-!
# R7/R8: the urgency rule (Eq. 21) and the bound-update targets (Eq. 23)

`Recursion.PassObs.urgency` and `Bound.pullTo`'s target were *parameters*.
This module computes them from the equations:

* **R7** — Eq. 21's `u(n) = α / r_e(n)`, where `E` is the set of coupled
  nodes on open couplings whose predicted commitment interval is no
  shorter than `exp(μ_B)`, and `r_e = min_{j∈E}(μ_τ,j − passes since j's
  last commitment)`, floored at `1`, and `u = 0` when `E` is empty.
* **R8** — Eq. 23's five branch targets, as an explicit tag (since
  `TermType` does not separate DEF re-entry from DEF lapse), instantiating
  `Bound.pullTo_direction_by_target` branch by branch.

The integer model floors `ln ·` (`lnZ`), so "toward the target" means
"toward, possibly by zero" (the truncation deadband of `pullTo_up`).
-/

namespace Cadence
namespace Spec

/-! ## R7: Eq. 21's urgency -/

/-- The eligible set `E`: coupled nodes on open couplings whose predicted
commitment interval `μ_τ,j` is no shorter than `exp(μ_B)`, the node's own
bound location. -/
noncomputable def eligible {ι} (coupled : Finset ι) (openCoupling : ι → Prop)
    [DecidablePred openCoupling] (μB : ℤ) (μτ : ι → ℤ) : Finset ι :=
  coupled.filter (fun j => openCoupling j ∧ Real.exp (μB : ℝ) ≤ (μτ j : ℝ))

/-- `r_e`, floored at `1`.  `f j` is `μ_τ,j − passes since j's last
commitment`. -/
def rE {ι} (E : Finset ι) (f : ι → ℤ) : ℕ :=
  if h : E.Nonempty then max 1 (E.inf' h f).toNat else 1

/-- `r_e ≥ 1`: the eligible countdown never reaches zero. -/
theorem rE_ge_one {ι} (E : Finset ι) (f : ι → ℤ) : 1 ≤ rE E f := by
  unfold rE
  split
  · exact le_max_left _ _
  · exact le_refl 1

/-- Eq. 21's urgency `u(n) = α / r_e`, and `0` when `E` is empty.  (The
`if` is load-bearing: `r_e`'s own floor would otherwise make an empty `E`
yield `α`.) -/
def urgencyOf {ι} (α : ℕ) (E : Finset ι) (f : ι → ℤ) : ℤ :=
  if E.Nonempty then ((α / rE E f : ℕ) : ℤ) else 0

/-- **R7: the `UrgencyNonneg` contract is realized.**  Eq. 21's `u` is
nonnegative, so the criterion floor `max θ_min (θ_base − u)` holds. -/
theorem urgencyOf_nonneg {ι} (α : ℕ) (E : Finset ι) (f : ι → ℤ) :
    0 ≤ urgencyOf α E f := by
  unfold urgencyOf
  split
  · exact Int.natCast_nonneg _
  · exact le_refl 0

/-- Urgency is finite: `u ≤ α` (since `r_e ≥ 1`). -/
theorem urgencyOf_le_alpha {ι} (α : ℕ) (E : Finset ι) (f : ι → ℤ) :
    urgencyOf α E f ≤ (α : ℤ) := by
  unfold urgencyOf
  split
  · exact_mod_cast Nat.div_le_self α (rE E f)
  · exact Int.natCast_nonneg _

/-! ## R8: Eq. 23's five branch targets -/

/-- The recorded edge at which Eq. 23 is applied.  `riseLow` is the
consecutive-low-pass count at the edge (already in `RState`);
`defReentry` says which DEF exit fired (`TermType` alone cannot). -/
structure Edge where
  n : ℕ
  B : ℕ
  I : ℤ
  thetaC : ℤ
  riseLow : ℕ
  t : TermType
  defReentry : Bool

/-- Eq. 23's five branches. -/
inductive MuBranch where
  | rsl_early
  | ddl
  | stl
  | def_reentry
  | def_lapse

/-- `ln ·` on integers, floored (Mathlib has no `Int.log`). -/
noncomputable def lnZ (m : ℕ) : ℤ := ⌊Real.log (m : ℝ)⌋

/-- Eq. 23's five targets, literal: RSL-early and DEF-lapse toward
`ln n`; DDL toward `ln(B + n_ext)`; STL toward `ln n_stall`; DEF re-entry
toward `ln(n + n_ext)`. -/
noncomputable def muTarget (br : MuBranch) (n B nExt nStall : ℕ) : ℤ :=
  match br with
  | .rsl_early => lnZ n
  | .ddl => lnZ (B + nExt)
  | .stl => lnZ nStall
  | .def_reentry => lnZ (n + nExt)
  | .def_lapse => lnZ n

/-- `n_stall`: the pass at which the current low run began,
`n − (riseLow − 1)`. -/
def nStallOf (e : Edge) : ℕ := e.n - (e.riseLow - 1)

/-- Branch selection.  The DEF exit is disambiguated by `defReentry`. -/
noncomputable def branchOf (e : Edge) : MuBranch :=
  match e.t with
  | .RSL => .rsl_early
  | .DDL => .ddl
  | .STL => .stl
  | .DEF => if e.defReentry then .def_reentry else .def_lapse

/-- One Eq. 23 update of the bound location. -/
noncomputable def muStep (η scale : ℤ) (μ : ℤ) (br : MuBranch)
    (n B nExt nStall : ℕ) : ℤ :=
  pullTo η scale μ (muTarget br n B nExt nStall)

@[simp] theorem muTarget_rsl (n B nExt nStall : ℕ) :
    muTarget .rsl_early n B nExt nStall = lnZ n := rfl

@[simp] theorem muTarget_ddl (n B nExt nStall : ℕ) :
    muTarget .ddl n B nExt nStall = lnZ (B + nExt) := rfl

@[simp] theorem muTarget_stl (n B nExt nStall : ℕ) :
    muTarget .stl n B nExt nStall = lnZ nStall := rfl

@[simp] theorem muTarget_reentry (n B nExt nStall : ℕ) :
    muTarget .def_reentry n B nExt nStall = lnZ (n + nExt) := rfl

@[simp] theorem muTarget_lapse (n B nExt nStall : ℕ) :
    muTarget .def_lapse n B nExt nStall = lnZ n := rfl

/-- **R8.**  Every branch's step stays between the location and its own
target — the bracketing half of the contraction. -/
theorem muStep_between {η scale : ℤ} (hη : 0 ≤ η) (hηs : η ≤ scale)
    (hs : 0 < scale) (μ : ℤ) (br : MuBranch) (n B nExt nStall : ℕ) :
    min μ (muTarget br n B nExt nStall) ≤ muStep η scale μ br n B nExt nStall ∧
    muStep η scale μ br n B nExt nStall ≤ max μ (muTarget br n B nExt nStall) := by
  simpa only [muStep] using
    pullTo_between (eta := η) (scale := scale) (mu := μ)
      (target := muTarget br n B nExt nStall) hη hηs hs

/-- **R8.**  A branch's direction is its target's sign, instantiated at
Eq. 23's targets: this is `Bound.pullTo_direction_by_target` with the
target spelled out per branch. -/
theorem muStep_direction {η scale : ℤ} (hη : 0 ≤ η) (hs : 0 < scale)
    (μ : ℤ) (br : MuBranch) (n B nExt nStall : ℕ) :
    (μ ≤ muTarget br n B nExt nStall → μ ≤ muStep η scale μ br n B nExt nStall) ∧
    (muTarget br n B nExt nStall ≤ μ → muStep η scale μ br n B nExt nStall ≤ μ) ∧
    (scale ≤ η * (μ - muTarget br n B nExt nStall) →
      muStep η scale μ br n B nExt nStall < μ) := by
  simpa only [muStep] using
    pullTo_direction_by_target (eta := η) (scale := scale) (mu := μ)
      (target := muTarget br n B nExt nStall) hη hs

/-! ## R11: the between-recursion bound steer (`λ_B`) -/

/-- The receiver's representable range, as a clip of the modulated target. -/
def clipTo (lo hi t : ℤ) : ℤ := max lo (min hi t)

theorem clipTo_mem (lo hi t : ℤ) (h : lo ≤ hi) :
    lo ≤ clipTo lo hi t ∧ clipTo lo hi t ≤ hi := by
  unfold clipTo
  exact ⟨le_max_left _ _, max_le h (min_le_left _ _)⟩

theorem clipTo_mono (lo hi : ℤ) {t₁ t₂ : ℤ} (h : t₁ ≤ t₂) :
    clipTo lo hi t₁ ≤ clipTo lo hi t₂ := by
  unfold clipTo
  exact max_le_max le_rfl (min_le_min le_rfl h)

/-- Eq. 25's between-recursion route: `λ_B · e₆₂₀` shifts Eq. 23's DDL
target (the bound-setting branch).  Other branches are untouched — `λ_B`
acts between recursions, on the bound, not within one. -/
noncomputable def muTargetMod (lamB e620 : ℤ) (br : MuBranch)
    (n B nExt nStall : ℕ) : ℤ :=
  muTarget br n B nExt nStall +
    (match br with | .ddl => lamB * e620 | _ => 0)

theorem muTargetMod_mono (lamB : ℤ) (hlamB : 0 ≤ lamB) (br : MuBranch)
    (n B nExt nStall : ℕ) {e₁ e₂ : ℤ} (h : e₁ ≤ e₂) :
    muTargetMod lamB e₁ br n B nExt nStall ≤ muTargetMod lamB e₂ br n B nExt nStall := by
  cases br <;> unfold muTargetMod <;> simp only <;> try exact le_rfl
  have hm := mul_le_mul_of_nonneg_left h hlamB
  linarith

/-- One Eq. 23 location update under between-recursion modulation, with the
range guard realized as a clip. -/
noncomputable def muStepMod (η scale lo hi lamB e620 : ℤ) (μ : ℤ)
    (br : MuBranch) (n B nExt nStall : ℕ) : ℤ :=
  pullTo η scale μ (clipTo lo hi (muTargetMod lamB e620 br n B nExt nStall))

/-- **R11 `λ_B`, steering.**  For `λ_B ≥ 0`, a larger deviation never moves
the location lower. -/
theorem muStepMod_mono_e620 {η scale lo hi lamB : ℤ} (hη : 0 ≤ η) (hs : 0 < scale)
    (hlamB : 0 ≤ lamB) (μ : ℤ) (br : MuBranch) (n B nExt nStall : ℕ)
    {e₁ e₂ : ℤ} (h : e₁ ≤ e₂) :
    muStepMod η scale lo hi lamB e₁ μ br n B nExt nStall
      ≤ muStepMod η scale lo hi lamB e₂ μ br n B nExt nStall := by
  unfold muStepMod
  exact pullTo_mono_target hη hs μ
    (clipTo_mono lo hi (muTargetMod_mono lamB hlamB br n B nExt nStall h))

/-- **R11 `λ_B`, range guard realized.**  From a location in `[lo, hi]`, any
modulation keeps it there (`0 ≤ η ≤ scale`): the guard becomes a theorem on
this route. -/
theorem muStepMod_in_range {η scale lo hi lamB e620 μ : ℤ}
    (hη : 0 ≤ η) (hηs : η ≤ scale) (hs : 0 < scale) (hlo : lo ≤ hi)
    (hloμ : lo ≤ μ) (hμhi : μ ≤ hi) (br : MuBranch) (n B nExt nStall : ℕ) :
    lo ≤ muStepMod η scale lo hi lamB e620 μ br n B nExt nStall ∧
    muStepMod η scale lo hi lamB e620 μ br n B nExt nStall ≤ hi := by
  have hclip := clipTo_mem lo hi (muTargetMod lamB e620 br n B nExt nStall) hlo
  have hb := pullTo_between (eta := η) (scale := scale) (mu := μ)
    (target := clipTo lo hi (muTargetMod lamB e620 br n B nExt nStall)) hη hηs hs
  refine ⟨?_, ?_⟩
  · unfold muStepMod
    exact le_trans (le_min hloμ hclip.1) hb.1
  · unfold muStepMod
    exact le_trans hb.2 (max_le hμhi hclip.2)

/-- **R11 `λ_B`, non-inert.**  The channel is live: with the full-step
contraction (`η = scale`) and a DDL target, positive modulation raises the
location.  (`B = nExt = 0` makes the target `lnZ 0 = 0`, so the shift is
`e₆₂₀` exactly.) -/
theorem muStepMod_reaches_shift :
    ∃ μ : ℤ, muStepMod 1 1 0 10 1 1 μ MuBranch.ddl 0 0 0 0
      > muStepMod 1 1 0 10 1 0 μ MuBranch.ddl 0 0 0 0 :=
  ⟨0, by
    norm_num [muStepMod, clipTo, muTargetMod, muTarget, lnZ, pullTo]⟩

end Spec
end Cadence
