import NecessaryOrganizationMathlib.Round25.CadenceVendor.Basic

/-!
# The terminal bound distribution: the ratchet, formally

Eq. 23 moves `μ_B` — the location of the distribution the terminal bound
is drawn from — in opposite directions on the two trouble terminations:

- **DDL** with `I < θ_c`: `μ_B ← μ_B + η_B (ln(B + n_ext) − μ_B)` —
  the bound having fallen where the evidence had not yet arrived.
- **STL**: `μ_B ← μ_B − η_B (μ_B − ln n_stall)` — the passes after
  progress ceased having yielded nothing.

Both are contractions toward a target.  This module proves the
structural facts the Bureaucratization Cascade is about:

1. Under sustained deadlines, `μ_B` rises monotonically and never passes
   the saturation cap `μ* = ln(B_max + n_ext)` — the ratchet saturates
   rather than escapes.
2. Once `μ_B` enters the saturated region `ln B_max ≤ μ_B ≤ μ*`,
   sustained deadlines keep the location there.  The step from the
   pinned *location* to the *draws* is closed in
   `Cadence/Refinement/Saturation.lean` (R13): Eq. 22's clip saturates
   (`clipBound_saturates`), and the log-normal's median-at-`exp(μ_B)`
   property — the named interface `RawSource.median`, realized tightly
   by `twoPointSource` — yields the burden-before-death signature in
   its honest form, an expected drawn bound `≥ B_max/2`.  ("Every
   recursion runs `B_max` passes" is false for any symmetric draw; "at
   least half of them do" is `burden_from_source`, C43.)
3. Each of Eq. 23's five branches is this same contraction toward
   its own target (`pullTo_direction_by_target`): DDL toward
   `μ* = ln(B + n_ext)`, DEF re-entry toward `ln(n + n_ext)`, STL
   toward `ln n_stall`, an early RSL toward `ln n`, a DEF lapse toward
   `ln n`.  A branch's direction is its target's sign relative to the
   location, not a property of the branch: the three short branches
   descend while the location stands above their targets, and a
   re-entry closing at a short pass descends as well.  In the DDL/STL
   subsystem, sustained deadlines with no stalls drive the location
   toward the deadline target; in the full Eq. 23 system the other
   downward branches (early RSL, DEF lapse, a short re-entry) pull it
   back as well.
-/

namespace Cadence

/-- One Eq. 23 step, in fixed point: pull `mu` toward `target` by the
fraction `eta/scale`.  The DDL branch is `pullTo η_B μ_B (ln(B + n_ext))`;
the STL branch is the same contraction written from the other side:
`pullTo η_B μ_B (ln n_stall)`. -/
def pullTo (eta scale : Int) (mu target : Int) : Int :=
  mu + (eta * (target - mu)) / scale

section PullTo
variable {eta scale mu target : Int}

/-- While at or below the target, the step moves up (non-strictly:
fixed-point truncation can make a small gap move zero units). -/
theorem pullTo_up (het : 0 ≤ eta) (hs : 0 < scale) (h : mu ≤ target) :
    mu ≤ pullTo eta scale mu target := by
  have hp : 0 ≤ eta * (target - mu) := mul_nonneg het (by linarith)
  have hdiv : 0 ≤ (eta * (target - mu)) / scale := Int.ediv_nonneg hp (by linarith)
  simp only [pullTo]; omega

/-- While at or below the target, the step never overshoots it. -/
theorem pullTo_cap (hle : eta ≤ scale) (hs : 0 < scale) (h : mu ≤ target) :
    pullTo eta scale mu target ≤ target := by
  have hd : 0 ≤ target - mu := by linarith
  have hprod : eta * (target - mu) ≤ scale * (target - mu) := by nlinarith [hd]
  have key : (eta * (target - mu)) / scale ≤ target - mu :=
    Int.ediv_le_of_le_mul hs (by linarith)
  simp only [pullTo]; omega

/-- While at or above the target, the step moves down (non-strictly). -/
theorem pullTo_down (het : 0 ≤ eta) (hs : 0 < scale) (h : target ≤ mu) :
    pullTo eta scale mu target ≤ mu := by
  have hd : eta * (target - mu) ≤ 0 := by nlinarith [het]
  have key : (eta * (target - mu)) / scale ≤ 0 :=
    Int.ediv_le_of_le_mul hs (by linarith)
  simp only [pullTo]; omega

/-- While at or above the target, the step never undershoots it. -/
theorem pullTo_floor (hle : eta ≤ scale) (hs : 0 < scale) (h : target ≤ mu) :
    target ≤ pullTo eta scale mu target := by
  have hd : target - mu ≤ 0 := by linarith
  have hprod : scale * (target - mu) ≤ eta * (target - mu) := by nlinarith [hd]
  have hcancel : (scale * (target - mu)) / scale = target - mu := by
    exact Int.ediv_eq_of_eq_mul_right (by linarith) rfl
  have hle2 : (scale * (target - mu)) / scale ≤ (eta * (target - mu)) / scale :=
    Int.ediv_le_ediv hs hprod
  simp only [pullTo]; omega

/-- The step always moves toward the target, never past it. -/
theorem pullTo_between (het : 0 ≤ eta) (hle : eta ≤ scale) (hs : 0 < scale) :
    min mu target ≤ pullTo eta scale mu target ∧
    pullTo eta scale mu target ≤ max mu target := by
  rcases le_total mu target with h | h
  · exact ⟨le_trans (min_le_left _ _) (pullTo_up het hs h),
      le_trans (pullTo_cap hle hs h) (le_max_right _ _)⟩
  · exact ⟨le_trans (min_le_right _ _) (pullTo_floor hle hs h),
      le_trans (pullTo_down het hs h) (le_max_left _ _)⟩

/-- `pullTo` is monotone in its target: a higher target never moves the
location lower.  This is what makes modulation a *steer*. -/
theorem pullTo_mono_target (het : 0 ≤ eta) (hs : 0 < scale) (mu : Int)
    {t₁ t₂ : Int} (h : t₁ ≤ t₂) :
    pullTo eta scale mu t₁ ≤ pullTo eta scale mu t₂ := by
  unfold pullTo
  have hdiv := Int.ediv_le_ediv hs
    (mul_le_mul_of_nonneg_left (by omega : t₁ - mu ≤ t₂ - mu) het)
  linarith

end PullTo

/-! ### The ratchet -/

/-- The Eq. 23 DDL trajectory: `μ_{j+1}` pulls toward the deadline
target `t j`. -/
def ddlSeq (eta scale mu0 : Int) (t : Nat → Int) : Nat → Int
  | 0 => mu0
  | j+1 => pullTo eta scale (ddlSeq eta scale mu0 t j) (t j)

/-- **The ratchet is capped.**  Under sustained deadlines whose targets
never exceed the cap `μ*`, the bound location never passes `μ*`.  (In a
realization without a representable maximum this hypothesis is absent
and the ratchet is unbounded; with `B ≤ B_max` the cap is
`ln(B_max + n_ext)`.) -/
theorem ddlSeq_le_cap {eta scale : Int} (het : 0 ≤ eta) (hle : eta ≤ scale) (hs : 0 < scale)
    (mu0 cap : Int) (t : Nat → Int) (h0 : mu0 ≤ cap) (hT : ∀ j, t j ≤ cap) :
    ∀ j, ddlSeq eta scale mu0 t j ≤ cap := by
  have hstep : ∀ j, ddlSeq eta scale mu0 t (j+1) ≤ max (ddlSeq eta scale mu0 t j) (t j) :=
    fun j => (pullTo_between het hle hs).2
  intro j
  induction j with
  | zero => exact h0
  | succ j ih => exact le_trans (hstep j) (max_le ih (hT j))

/-- **The ratchet climbs.**  With the deadline target held at the cap —
the situation once `B` has saturated at `B_max`, where the target is
`ln(B_max + n_ext)` — the bound location is nondecreasing. -/
theorem ddlSeq_mono_const {eta scale : Int} (het : 0 ≤ eta) (hle : eta ≤ scale) (hs : 0 < scale)
    (mu0 cap : Int) (h0 : mu0 ≤ cap) :
    ∀ j, ddlSeq eta scale mu0 (fun _ => cap) j ≤
         ddlSeq eta scale mu0 (fun _ => cap) (j+1) := by
  have hcap : ∀ j, ddlSeq eta scale mu0 (fun _ => cap) j ≤ cap :=
    ddlSeq_le_cap het hle hs mu0 cap (fun _ => cap) h0 (fun _ => le_refl _)
  intro j
  exact pullTo_up (by linarith) hs (hcap j)

/-- **Saturation persists.**  Once the bound location has entered the
saturated regime `ln B_max ≤ μ_B ≤ μ*`, sustained deadlines (constant
target) pin it there: it never leaves.  This is persistence of the
location `μ_B`, not a statement about the draws. -/
theorem saturation_persistent {eta scale : Int} (het : 0 ≤ eta) (hle : eta ≤ scale) (hs : 0 < scale)
    (capBD cap : Int) (hcc : capBD ≤ cap) (mu0 : Int)
    (h0 : capBD ≤ mu0) (h0' : mu0 ≤ cap) :
    ∀ j, capBD ≤ ddlSeq eta scale mu0 (fun _ => cap) j ∧
          ddlSeq eta scale mu0 (fun _ => cap) j ≤ cap := by
  have hcap : ∀ j, ddlSeq eta scale mu0 (fun _ => cap) j ≤ cap :=
    ddlSeq_le_cap het hle hs mu0 cap (fun _ => cap) h0' (fun _ => le_refl _)
  have hmono : ∀ j, ddlSeq eta scale mu0 (fun _ => cap) j ≤
                  ddlSeq eta scale mu0 (fun _ => cap) (j+1) :=
    ddlSeq_mono_const het hle hs mu0 cap h0'
  intro j
  induction j with
  | zero => exact ⟨h0, h0'⟩
  | succ j ih => exact ⟨le_trans ih.1 (hmono j), hcap (j+1)⟩

/-- **The modeled valve.**  The Eq. 23 stall branch is the same
contraction toward `ln n_stall`: if the bound location stands above
the pass at which the rise died, a stall moves it toward that shorter
bound.  In the DDL/STL subsystem, STL is the downward valve opposing
sustained deadline pressure.  In the full Eq. 23 system modeled below,
early RSL, DEF lapse, and a sufficiently short DEF re-entry also move
the location downward. -/
theorem stall_pulls_down {eta scale : Int} (het : 0 ≤ eta) (hs : 0 < scale)
    (mu stallLoc : Int) (h : stallLoc ≤ mu) :
    pullTo eta scale mu stallLoc ≤ mu := pullTo_down het hs h

/-! ## The five branches of Eq. 23

Each branch of Eq. 23 moves `μ_B` toward its own target by the same
contraction:

* DDL toward `μ* = ln(B + n_ext)`;
* DEF re-entry toward `ln(n + n_ext)`;
* STL toward `ln n_stall`;
* an early RSL (`n < B(1 − φ)`) toward `ln n`;
* a DEF lapse toward `ln n`.

No branch has a fixed direction: `pullTo_direction_by_target` decides
each by its target relative to the location. -/

/-- **Strict descent is decided by the gap.**  A branch whose target
lies at least `scale / eta` below the location moves the location
strictly down.  A smaller gap moves zero units — the fixed-point
truncation deadband `pullTo_up`'s docstring notes. -/
theorem pullTo_descends_of_gap {eta scale mu target : Int} (het : 0 ≤ eta)
    (hs : 0 < scale) (h : scale ≤ eta * (mu - target)) :
    pullTo eta scale mu target < mu := by
  have hneg : eta * (target - mu) = -(eta * (mu - target)) := by ring
  have key : (eta * (target - mu)) / scale ≤ -1 :=
    Int.ediv_le_of_le_mul hs (by omega)
  simp only [pullTo]
  omega

/-- **Every branch's direction is its target's sign.**  Up while the
target stands at or above the location (possibly with zero movement —
the truncation deadband), down while below, and strictly down once the
gap reaches `scale / eta`.  (`pullTo_between` separately records that
a step never passes the target it aims at.)  Applied to Eq. 23: DDL and
DEF re-entry pull up only while their targets sit high — a re-entry
closing at a short pass `n` pulls the location *toward
`ln(n + n_ext)`*, down — and the three short branches (STL, early RSL,
lapse) pull down while the location stands above them. -/
theorem pullTo_direction_by_target {eta scale mu target : Int} (het : 0 ≤ eta)
    (hs : 0 < scale) :
    (mu ≤ target → mu ≤ pullTo eta scale mu target) ∧
    (target ≤ mu → pullTo eta scale mu target ≤ mu) ∧
    (scale ≤ eta * (mu - target) → pullTo eta scale mu target < mu) :=
  ⟨fun h => pullTo_up het hs h, fun h => pullTo_down het hs h,
    fun h => pullTo_descends_of_gap het hs h⟩

/-- The early-RSL branch: a resolution well inside the drawn bound
(`n < B(1 − φ)`) pulls the location toward `ln n`, the pass at which
the node resolved. -/
theorem rsl_early_pulls_down {eta scale mu n : Int} (het : 0 ≤ eta) (hs : 0 < scale)
    (h : n ≤ mu) : pullTo eta scale mu n ≤ mu := pullTo_down het hs h

/-- The DEF-lapse branch: a hold that closes by lapse pulls the
location toward `ln n`, the pass at which it lapsed. -/
theorem def_lapse_pulls_down {eta scale mu n : Int} (het : 0 ≤ eta) (hs : 0 < scale)
    (h : n ≤ mu) : pullTo eta scale mu n ≤ mu := pullTo_down het hs h

/-- The DEF-re-entry branch pulls toward `ln(n + n_ext)`, the re-entry
pass count plus the installed extension: up while that target stands
above the location. -/
theorem def_reentry_pulls_up {eta scale mu t : Int} (het : 0 ≤ eta) (hs : 0 < scale)
    (h : mu ≤ t) : mu ≤ pullTo eta scale mu t := pullTo_up het hs h

/-- ...and down when it does not: a re-entry closing at a short pass
`n` pulls the location *down* toward `ln(n + n_ext)`.  A branch's
direction is its target, not its name. -/
theorem def_reentry_pulls_down_of_gap {eta scale mu t : Int} (het : 0 ≤ eta)
    (hs : 0 < scale) (h : scale ≤ eta * (mu - t)) :
    pullTo eta scale mu t < mu := pullTo_descends_of_gap het hs h

/-- The DDL branch pulls toward `μ* = ln(B + n_ext)`, the cap: up
while the location sits below the cap. -/
theorem ddl_pulls_up {eta scale mu t : Int} (het : 0 ≤ eta) (hs : 0 < scale)
    (h : mu ≤ t) : mu ≤ pullTo eta scale mu t := pullTo_up het hs h

end Cadence
