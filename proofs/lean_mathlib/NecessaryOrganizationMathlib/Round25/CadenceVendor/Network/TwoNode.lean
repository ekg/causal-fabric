import NecessaryOrganizationMathlib.Round25.CadenceVendor.Falsify
import NecessaryOrganizationMathlib.Round25.CadenceVendor.Spec.BoundDynamics

/-!
# The two-node layer: consumed messages, no authority, permitted influence

A prior version of this module declared `TwoNode`, `Msg`, `Delivery` and
`Ev`, but its theorems never used them: "no blocking authority" was
`Recursion.termination_within_bound` at `obs := deliver m`, and "steering"
was a re-export of `Falsify.F4`.  This module replaces that with a
semantics in which a message is *produced by a sender's own recursion* and
*consumed by the receiver through a schedule*.

What is genuinely new over `termination_within_bound`:

* `Node.commit` runs a node's own recursion and reads a `Msg` off its edge
  (so the sender quantifier ranges over node states, not arbitrary `obs`);
* `Schedule.obs_at` ties the message the schedule carries to the
  observation the receiver reads at that pass;
* `no_suppression_authority` *consumes* the sender's produced message:
  given that the schedule carries it at pass `p`, the receiver reads that
  message there and still commits within its own bound;
* `delivery_reaches_shift` shows the Eq. 25 delivery class is not inert:
  it can realize the criterion shift that `Falsify.F4` proves changes the
  receiver's termination from `RSL` to `DDL`.

We are explicit about what is still missing: `no_suppression_authority`
*is* entailed by `termination_within_bound` (its proof is that theorem),
and the interleaving semantics (`Ev`) and a delivery liveness lemma are
not modeled.  `Network/Scope.lean` and `REFINEMENT.md` R10/R11 record the
residual.
-/

namespace Cadence
namespace Network

/-- A committed output at a boundary: source, termination, committed
level, and Eq. 25's scalar `e₆₂₀` (the broader node's deviation on the
receiver's channel). -/
structure Msg where
  src : Bool
  term : TermType
  level : Int
  e620 : Int

/-- How a received message shapes the receiver's observation at each pass
(Eq. 25's routing, abstracted). -/
abbrev Delivery := Msg → Nat → PassObs

/-- One node: its environment, its own criterion base, and its local
recursion state.  There is no clock field. -/
structure Node where
  env : Env
  thetaBase : Int
  st : RState

/-- The edge output of one commitment. -/
structure Edge where
  st' : RState
  msg : Msg

/-- One commitment: run the node's own recursion under its own drawn bound
and read the message off the edge.  The `Option.get` is discharged by the
draw contract, not by a default — a default would make `term` a lie. -/
noncomputable def Node.commit (nd : Node) (id : Bool) (B : Nat)
    (obs : Nat → PassObs) (e620 : Int) (h1 : 1 ≤ B) (h2 : B ≤ nd.env.bMax) : Edge :=
  let r := run nd.env B nd.thetaBase obs B ⟨0, 0, 0⟩
  { st' := r.1,
    msg := { src := id,
             term := r.2.get (termination_within_bound nd.env nd.thetaBase obs B h1 h2),
             level := r.1.I,
             e620 := e620 } }

/-- A delivery schedule: which message (if any) sits at each receiver pass.
The only synchronization; no global clock. -/
structure Schedule where
  arrives : Nat → Option Msg

/-- The receiver's observation stream: a pass with a message in flight
reads that message's delivery, a pass with nothing in flight reads the
base world. -/
def Schedule.obs (s : Schedule) (deliver : Delivery) (base : Nat → PassObs) :
    Nat → PassObs :=
  fun n => (s.arrives n).elim (base n) (fun m => deliver m n)

/-- A schedule carrying one message at one pass. -/
def Schedule.once (m : Msg) (p : Nat) : Schedule :=
  { arrives := fun n => if n = p then some m else none }

/-- **Consumption.**  The message the schedule carries is the one the
receiver reads at that pass.  This equation is what a bare
`∀ obs, …` quantifier does not give. -/
theorem Schedule.obs_at (s : Schedule) (deliver : Delivery) (base : Nat → PassObs)
    {n : Nat} {m : Msg} (h : s.arrives n = some m) :
    s.obs deliver base n = deliver m n := by
  simp [Schedule.obs, h]

/-- **No suppression authority, with consumption.**  If the sender's
committed message is the one the schedule carries at receiver pass `p`,
then the receiver reads *that* message there (`Schedule.obs_at`) and still
commits within its own bound.  The non-blocking half is entailed by
`termination_within_bound`; what this adds is that the produced message is
the consumed one. -/
theorem no_suppression_authority (ndA ndB : Node) (idA : Bool) (BA BB p : Nat)
    (obsA base : Nat → PassObs) (deliver : Delivery) (s : Schedule) (e620 : Int)
    (hA1 : 1 ≤ BA) (hA2 : BA ≤ ndA.env.bMax) (hB1 : 1 ≤ BB) (hB2 : BB ≤ ndB.env.bMax)
    (hsch : s.arrives p = some (ndA.commit idA BA obsA e620 hA1 hA2).msg) :
    s.obs deliver base p = deliver (ndA.commit idA BA obsA e620 hA1 hA2).msg p ∧
      ¬ (run ndB.env BB ndB.thetaBase (s.obs deliver base) BB ⟨0, 0, 0⟩).2 = none := by
  refine ⟨Schedule.obs_at s deliver base hsch, ?_⟩
  exact Option.isSome_iff_ne_none.mp
    (termination_within_bound ndB.env ndB.thetaBase (s.obs deliver base) BB hB1 hB2)

/-- Eq. 25's four installed gains (signs obtained by selection, so
arbitrary `Int`).  `lamB` moves `μ_B` *between* recursions and is not part
of a per-pass delivery. -/
structure Gains where
  lamA : Int
  lamTheta : Int
  lamB : Int
  lamG : Int

/-- Eq. 25's *within-recursion* routing of `e₆₂₀`: `λ_A` and `λ_G` reach
the accumulation, `λ_θ` the criterion (signed).  `λ_B` is deliberately
absent: it acts on the next draw, not within a recursion.  This is an
abstraction of `λ_A`/`λ_G` (they move precedence and prior fit, not the
increment directly); the unguarded route does not clip the shift — the range
guard is `specDeliveryGuarded` below. -/
noncomputable def specDelivery (G : Gains) (base : Nat → PassObs) : Delivery :=
  fun m n =>
    { zetaSum := (base n).zetaSum + (G.lamA + G.lamG) * m.e620,
      urgency := (base n).urgency,
      missing := (base n).missing,
      criterionShift := (base n).criterionShift + G.lamTheta * m.e620 }

/-- **The delivery class is not inert.**  It can realize a `+10` criterion
shift.  Combined with `Falsify.F4` (a `+10` shift turns a first-pass `RSL`
into a bound-length `DDL`), this is the permitted steering channel: the
sender can change *when* and *how easily*, which
`no_suppression_authority` shows cannot become *whether*. -/
theorem delivery_reaches_shift :
    ∃ (G : Gains) (m : Msg) (base : Nat → PassObs) (n : Nat),
      (specDelivery G base m n).criterionShift - (base n).criterionShift = 10 :=
  ⟨⟨0, 10, 0, 0⟩, ⟨true, .RSL, 0, 1⟩, linObs 1, 0, by simp [specDelivery, linObs]⟩

/-- The steering witness in the instrument: `+10` on the criterion base
turns a first-pass resolution into a bound-length deadline. -/
theorem resolution_authority_witness (env : Env) (hK : 1 ≤ env.kS)
    (htr : env.thetaRise = 0) (hθm : env.thetaMin ≤ 1) :
    (run env 5 1 (linObs 1) 1 ⟨0, 0, 0⟩).2 = some .RSL ∧
    (run env 5 11 (linObs 1) 5 ⟨0, 0, 0⟩).2 = some .DDL :=
  ⟨F4_unmodulated_resolves env hK htr hθm,
   (F4_modulated_all_deadlines env hK htr (by omega)).1⟩

/-- The receiver's bound *location* for its next recursion after message `m`:
Eq. 25's between-recursion (`λ_B`) route into Eq. 23's DDL target. -/
noncomputable def specBoundSteer (G : Gains) (η scale lo hi : ℤ) (μ : ℤ)
    (m : Msg) (br : Spec.MuBranch) (n B nExt nStall : ℕ) : ℤ :=
  Spec.muStepMod η scale lo hi G.lamB m.e620 μ br n B nExt nStall

/-- **R11 `λ_B`, composite.**  A message steers the receiver's next
bound *location* monotonically in the sender's deviation and within the
receiver's ranges, while the receiver still commits in its own bound (C23):
steering, not authority.  (What is steered is the location `μ_B`, not the
realized drawn bound; the location→draw link is R13.) -/
theorem message_bound_steer (G : Gains) (hlamB : 0 ≤ G.lamB)
    (η scale lo hi : ℤ) (hη : 0 ≤ η) (hηs : η ≤ scale) (hs : 0 < scale)
    (hlo : lo ≤ hi) (μ : ℤ) (br : Spec.MuBranch) (n B nExt nStall : ℕ)
    (hloμ : lo ≤ μ) (hμhi : μ ≤ hi) :
    (∀ {e₁ e₂ : ℤ}, e₁ ≤ e₂ →
        specBoundSteer G η scale lo hi μ ⟨true, .DDL, 0, e₁⟩ br n B nExt nStall
          ≤ specBoundSteer G η scale lo hi μ ⟨true, .DDL, 0, e₂⟩ br n B nExt nStall)
      ∧ (∀ e : ℤ, lo ≤ specBoundSteer G η scale lo hi μ ⟨true, .DDL, 0, e⟩ br n B nExt nStall
          ∧ specBoundSteer G η scale lo hi μ ⟨true, .DDL, 0, e⟩ br n B nExt nStall ≤ hi) :=
  ⟨fun h => Spec.muStepMod_mono_e620 hη hs hlamB μ br n B nExt nStall h,
    fun _ => Spec.muStepMod_in_range hη hηs hs hlo hloμ hμhi br n B nExt nStall⟩

/-- A schedule that carries the same message at every pass. -/
def Schedule.always (m : Msg) : Schedule := { arrives := fun _ => some m }

theorem Schedule.obs_always (m : Msg) (deliver : Delivery) (base : Nat → PassObs)
    (n : Nat) :
    (Schedule.always m).obs deliver base n = deliver m n := rfl

/-- Eq. 25's within-recursion routing, with the criterion shift clipped to the
receiver's range `[lo, hi]` (the range guard, R6). -/
noncomputable def specDeliveryGuarded (G : Gains) (lo hi : ℤ)
    (base : Nat → PassObs) : Delivery :=
  fun m n =>
    { zetaSum := (base n).zetaSum + (G.lamA + G.lamG) * m.e620,
      urgency := (base n).urgency,
      missing := (base n).missing,
      criterionShift := Spec.clipTo lo hi ((base n).criterionShift + G.lamTheta * m.e620) }

/-- **R6.**  The guarded delivery's shift stays in the receiver's range, for
every message and pass. -/
theorem specDeliveryGuarded_shift_mem (G : Gains) (lo hi : ℤ) (h : lo ≤ hi)
    (base : Nat → PassObs) (m : Msg) (n : Nat) :
    lo ≤ (specDeliveryGuarded G lo hi base m n).criterionShift ∧
    (specDeliveryGuarded G lo hi base m n).criterionShift ≤ hi :=
  Spec.clipTo_mem lo hi _ h

/-- The guard is inert when the raw shift is already in range. -/
theorem specDeliveryGuarded_eq_specDelivery_of_inrange (G : Gains) (lo hi : ℤ)
    (base : Nat → PassObs) {m : Msg} {n : Nat}
    (h : lo ≤ (base n).criterionShift + G.lamTheta * m.e620 ∧
         (base n).criterionShift + G.lamTheta * m.e620 ≤ hi) :
    specDeliveryGuarded G lo hi base m n = specDelivery G base m n := by
  unfold specDeliveryGuarded specDelivery
  simp only [Spec.clipTo, min_eq_right h.2, max_eq_right h.1]

/-- The observation stream of a receiver reading a message routed through Eq. 25
at `thetaBase = 1` with `λ_θ·e₆₂₀ = 10`. -/
def obsShift : Nat → PassObs := fun _ => ⟨1, 0, false, 10⟩

/-- **C24 closure: a run under `specDelivery`.**  A receiver reading the
Eq. 25-routed message (`λ_θ·e₆₂₀ = 10`, `thetaBase = 1`) commits a `DDL` at
the bound, where the same receiver reading the base world resolves at pass 1.
This is the composition C24 previously lacked ("no run under `specDelivery` is
proved"), via the shift-absorb lemma. -/
theorem delivery_run_ddl (env : Env) (hkS : 1 ≤ env.kS) (htr : env.thetaRise = 0)
    (hθm : env.thetaMin ≤ 11) :
    (run env 5 1
        ((Schedule.always ⟨true, .RSL, 0, 1⟩).obs (specDelivery ⟨0, 10, 0, 0⟩ (linObs 1)) (linObs 1))
        5 ⟨0, 0, 0⟩).2 = some .DDL := by
  have hpt : (Schedule.always ⟨true, .RSL, 0, 1⟩).obs (specDelivery ⟨0, 10, 0, 0⟩ (linObs 1))
      (linObs 1) = obsShift := by
    funext n
    rw [Schedule.obs_always]
    simp [specDelivery, linObs, obsShift]
  rw [hpt]
  rw [run_shift_absorb env 5 1 10 (linObs 1) obsShift
    (fun _ => rfl) (fun _ => rfl) (fun _ => rfl) (fun _ => by simp [obsShift, linObs])
    5 ⟨0, 0, 0⟩]
  norm_num
  exact (F4_modulated_all_deadlines env hkS htr hθm).1

end Network
end Cadence
