import NecessaryOrganizationMathlib.Round25.CadenceVendor.Recursion
import NecessaryOrganizationMathlib.Round25.CadenceVendor.Bound
import NecessaryOrganizationMathlib.Round25.CadenceVendor.Chain

/-!
# The interrogation

Five experiments, each a machine-checked probe of the spec's guarantees.
The method throughout: **weaken one definitional clause and watch which
theorem dies** — the clause that kills the theorem is the clause that
carries the weight.

| # | Question | Probe | Result |
|---|---|---|---|
| 1 | What carries `termination_within_bound`? | run with the `B ≤ B_max` clip dropped | the recursion overruns `B_max` (Exp 1) |
| 2 | What carries the ratchet's bound? | deadline targets pinned above the cap | the ratchet jumps past `μ*` in one step (Exp 2) |
| 3 | Can a deadline be the retirement valve? | targets that never fall below the location | `μ_B` never descends; only the stall opens the valve (Exp 3) |
| 4 | What carries `integrator_mono`? | separability contract dropped | the integrator falls (Exp 4) |
| 5 | Is the chain-closure claim true as stated? | oscillating vs silent-partner peak streams | false as stated; true under monotonicity (Exp 5) |

Every experiment is a `theorem`: the negative results are witnessed by
concrete executions, the positive ones by the guarantees they re-derive.
-/

namespace Cadence

/-! ## Experiment 1 — what carries `termination_within_bound`?

The guarantee says every recursion ends within `B_max` passes.  Its
proof uses only the draw contract `1 ≤ B ≤ B_max`.  Here is the world
that shows the clip is the whole story: a node that receives **no
evidence at all** — separability zero, urgency zero, no missing
arrivals.  Stall is starved (the rise never exceeds `θ_rise`... it never
falls below it either: with `θ_rise = 0` no pass ever counts as low),
resolution is starved (the integrator never leaves 0, below `θ_min`),
deferral is starved (no channel goes missing).  The recursion then runs
exactly to its drawn bound, whatever that bound is. -/

section Experiment1

/-- The zero-evidence world: no separability arrives, urgency is zero,
no channel goes missing. -/
def zeroObs : Nat → PassObs := fun _ => ⟨0, 0, false, 0⟩

/-- In the zero-evidence world a single pass fires nothing before the
bound. -/
theorem zero_step_none (env : Env) (B : Nat) (hkS : 1 ≤ env.kS)
    (hθm : 0 < env.thetaMin) (htr : env.thetaRise = 0) (n : Nat) (hB : n + 1 < B) :
    (step env B 1 (zeroObs (n + 1)) ⟨n, 0, 0⟩).2 = none := by
  by_cases h1 : (if (zeroObs (n+1)).zetaSum < env.thetaRise
      then (⟨n, 0, 0⟩ : RState).riseLow + 1 else 0) ≥ env.kS
  · simp [zeroObs, htr] at h1; omega
  by_cases h2 : (⟨n, 0, 0⟩ : RState).I + (zeroObs (n+1)).zetaSum
      ≥ max env.thetaMin (1 - (zeroObs (n+1)).urgency)
  · simp [zeroObs] at h2
  have hkS' : env.kS ≠ 0 := by omega
  have hB' : ¬ (B ≤ n + 1) := by omega
  simp [step, zeroObs, htr, hkS', hB', termTest]

/-- In the zero-evidence world a recursion fires nothing before its
drawn bound. -/
theorem zero_run_none (env : Env) (B : Nat) (hkS : 1 ≤ env.kS)
    (hθm : 0 < env.thetaMin) (htr : env.thetaRise = 0) :
    ∀ k n, n + k < B → (run env B 1 zeroObs k ⟨n, 0, 0⟩).2 = none := by
  intro k
  induction k with
  | zero => intro n _; rfl
  | succ k ih =>
    intro n hn
    have hB : n + 1 < B := by omega
    have hst : (step env B 1 (zeroObs (n + 1)) ⟨n, 0, 0⟩).1 = ⟨n + 1, 0, 0⟩ := by
      simp [step, zeroObs, htr]
    rw [run_none env B 1 zeroObs k ⟨n, 0, 0⟩
      (zero_step_none env B hkS hθm htr n hB), hst]
    exact ih (n+1) (by omega)

/-- A one-pass run leaves exactly the state the pass produced. -/
theorem run_one_state (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs)
    (st : RState) :
    (run env B thetaBase obs 1 st).1 = (step env B thetaBase (obs (st.n + 1)) st).1 := by
  cases hr : (step env B thetaBase (obs (st.n + 1)) st).2 with
  | none => rw [run_none env B thetaBase obs 0 st hr]; rfl
  | some t => rw [run_some env B thetaBase obs 0 st t hr]

/-- In the zero-evidence world the recursion's pass count simply tracks
the passes spent: after `k` passes it stands at pass `n + k`. -/
theorem zero_run_state (env : Env) (B : Nat) (hkS : 1 ≤ env.kS)
    (hθm : 0 < env.thetaMin) (htr : env.thetaRise = 0) :
    ∀ k n, n + k ≤ B → (run env B 1 zeroObs k ⟨n, 0, 0⟩).1 = ⟨n + k, 0, 0⟩ := by
  intro k
  induction k with
  | zero => intro n _; rfl
  | succ k ih =>
    intro n hn
    by_cases hlt : n + 1 < B
    · have hst : (step env B 1 (zeroObs (n + 1)) ⟨n, 0, 0⟩).1 = ⟨n + 1, 0, 0⟩ := by
        simp [step, zeroObs, htr]
      rw [run_none env B 1 zeroObs k ⟨n, 0, 0⟩
        (zero_step_none env B hkS hθm htr n hlt), hst]
      have h1 := ih (n+1) (by omega)
      have hE : n + 1 + k = n + (k + 1) := by omega
      rw [h1, hE]
    · have hk0 : k = 0 := by omega
      subst hk0
      rw [run_one_state env B 1 zeroObs ⟨n, 0, 0⟩]
      simp [step, zeroObs, htr]

/-- **The clip is the whole story.**  Drop the draw contract's
`B ≤ B_max` and hand the node `B = B_max + 1`: it runs `B_max + 1`
passes — past the guarantee's bound.  Nothing else in the recursion
stops it. -/
theorem unclipped_bound_overruns (env : Env) (hkS : 1 ≤ env.kS)
    (hθm : 0 < env.thetaMin) (htr : env.thetaRise = 0) :
    (run env (env.bMax + 1) 1 zeroObs (env.bMax + 1) ⟨0, 0, 0⟩).1.n
      = env.bMax + 1 := by
  have h := zero_run_state env (env.bMax + 1) hkS hθm htr (env.bMax + 1) 0 (by omega)
  rw [h]; simp

/-- **With the clip, the node spends its whole budget and no more.**
Drawn `B = B_max`, the same node runs exactly `B_max` passes — the
guarantee is tight, not slack. -/
theorem at_cap_uses_full_budget (env : Env) (hkS : 1 ≤ env.kS)
    (hθm : 0 < env.thetaMin) (htr : env.thetaRise = 0) :
    (run env env.bMax 1 zeroObs env.bMax ⟨0, 0, 0⟩).1.n = env.bMax := by
  have h := zero_run_state env env.bMax hkS hθm htr env.bMax 0 (by omega)
  rw [h]; simp

end Experiment1

/-! ## Experiment 2 — what carries the ratchet's bound?

`ddlSeq_le_cap` needs its targets held under the cap `μ*`.  Here is the
world with the cap dropped: deadline targets pinned one unit above `μ*`.
With `η = scale` the Eq. 23 contraction is exact — one deadline lands
the location on the target, past the cap. -/

section Experiment2

/-- With `η = scale` the Eq. 23 step is exact: it lands on the target. -/
theorem pullTo_exact {mu target : Int} : pullTo 1 1 mu target = target := by
  simp [pullTo]

/-- **Drop the cap, and one deadline is enough.**  With targets pinned at
`μ* + 1`, a single deadline moves the bound location past `μ*`. -/
theorem uncapped_ratchet_passes (mu0 cap : Int) (h : mu0 ≤ cap) :
    cap < ddlSeq 1 1 mu0 (fun _ => cap + 1) 1 := by
  have h1 : ddlSeq 1 1 mu0 (fun _ => cap + 1) 1 = cap + 1 := by
    simp [ddlSeq, pullTo_exact]
  omega

/-- The controlled side: with targets held at or under the cap, the
ratchet never passes it (`ddlSeq_le_cap`). -/
theorem capped_ratchet_holds {eta scale : Int} (het : 0 ≤ eta) (hle : eta ≤ scale)
    (hs : 0 < scale) (mu0 cap : Int) (h0 : mu0 ≤ cap) :
    ∀ j, ddlSeq eta scale mu0 (fun _ => cap) j ≤ cap :=
  ddlSeq_le_cap het hle hs mu0 cap (fun _ => cap) h0 (fun _ => le_refl _)

end Experiment2

/-! ## Experiment 3 — can a deadline be the retirement valve?

The cascade's lesson is that a retirement valve must exist and fire.
Among the Eq. 23 branches this model formalizes, exactly one descends
(stall).  This experiment shows the deadline branch *cannot* serve as
one: if the deadline targets never fall below the current location,
the bound location never descends. -/

section Experiment3

/-- **Deadlines never lower the bound.**  Under sustained deadlines whose
targets never fall below the location, `μ_B` is nondecreasing: the DDL
branch cannot be the retirement valve. -/
theorem ddl_never_descends {eta scale : Int} (het : 0 ≤ eta) (hs : 0 < scale)
    (mu0 : Int) (t : Nat → Int) (h : ∀ j, ddlSeq eta scale mu0 t j ≤ t j) :
    ∀ j, ddlSeq eta scale mu0 t j ≤ ddlSeq eta scale mu0 t (j+1) := by
  intro j
  induction j with
  | zero => exact pullTo_up het hs (h 0)
  | succ j ih => exact pullTo_up het hs (h (j+1))

/-- The contrast: the stall branch, aimed below the current location,
does lower it (`stall_pulls_down`).  Among the branches this module
models, the valve is the stall, and only the stall. -/
theorem stall_is_the_modeled_valve {eta scale : Int} (het : 0 ≤ eta) (hs : 0 < scale)
    (mu stallLoc : Int) (h : stallLoc ≤ mu) :
    pullTo eta scale mu stallLoc ≤ mu := stall_pulls_down het hs mu stallLoc h

end Experiment3

/-! ## Experiment 4 — what carries `integrator_mono`?

The integrator's monotonicity within a recursion rests on exactly one
contract: separability is nonnegative (Eq. 9).  Drop it and the
integrator falls. -/

section Experiment4

/-- **Drop separability ≥ 0, and the integrator falls.**  One pass with
`ς = −1` takes the integrator from 0 to −1; `integrator_mono` is
unprovable without the contract. -/
theorem dropping_separability_lets_the_integrator_fall (env : Env) (B : Nat)
    (thetaBase : Int) :
    (step env B thetaBase ⟨-1, 0, false, 0⟩ ⟨0, 0, 0⟩).1.I = -1 := by
  simp [step]

/-- The controlled side: with the contract, the integrator is monotone
(`integrator_mono`). -/
theorem separability_carries_monotonicity (env : Env) (B : Nat) (thetaBase : Int)
    (st : RState) :
    (step env B thetaBase ⟨0, 0, false, 0⟩ st).1.I ≥ st.I :=
  integrator_mono env B thetaBase ⟨0, 0, false, 0⟩ st (by decide)

end Experiment4

/-! ## Experiment 5 — is the chain-closure claim true as stated?

Element 5 argues every deferral chain closes because the peaks are
bounded.  Two machines decide it:

1. **The oscillating stream** — peaks alternating `P0, P0+θ, P0, P0+θ…`,
   every other attempt rising by exactly `θ_rise` and resetting the low
   counter.  Bounded, and the stall never fires.
2. **The silent-partner stream** — peaks constant at `P0`, every attempt
   re-reading the same evidence.  Every increment is low, the counter
   climbs, and the stall fires at exactly `K_s` attempts. -/

section Experiment5

/-- The oscillating stream stays inside a band of width `θ_rise`. -/
theorem osc_bounded (P0 thetaRise : Int) (hθ : 0 ≤ thetaRise) :
    ∀ c, osc P0 thetaRise c ≤ P0 + thetaRise := by
  intro c
  have hpar : c % 2 = 0 ∨ c % 2 = 1 := by omega
  rcases hpar with he | ho
  · rw [osc_even he]; omega
  · rw [osc_odd ho]

/-- **The literal rule fails**: the bounded oscillating stream never
fires the stall (`osc_never_fires`, `K_s = 2`). -/
theorem oscillating_stream_never_closes (P0 thetaRise : Int) (hθ : 0 < thetaRise) :
    (∀ c, osc P0 thetaRise c ≤ P0 + thetaRise) ∧
    ∀ fuel, (chainRun thetaRise 2 (osc P0 thetaRise) fuel ⟨0, P0, 0⟩).2 = false :=
  ⟨osc_bounded P0 thetaRise (by omega), osc_never_fires P0 thetaRise hθ⟩

/-- **The silent-partner stream closes**: with peaks constant at `P0` —
each attempt re-reading the same evidence — every increment is low and
the stall fires at exactly `K_s` attempts. -/
theorem silent_partner_stream_closes (thetaRise : Int) (kS : Nat) (P0 : Int)
    (hθ : 0 < thetaRise) (hkS : 1 ≤ kS) :
    (chainRun thetaRise kS (fun _ => P0) kS ⟨1, P0, 0⟩).2 = true := by
  refine all_low_fires thetaRise kS (fun _ => P0) kS ⟨1, P0, 0⟩ rfl hkS (by omega) ?_
  intro t _
  omega

/-- And the general monotone case: a bounded *monotone* peak stream
closes within `((P_max − P_0) / θ_rise + 1) · K_s` attempts
(`chain_closes`).  The silent definitional clause is monotonicity of
successive attempts — "each attempt re-reads the same evidence" — which
the spec's prose assumes but never states. -/
theorem monotone_stream_closes (thetaRise : Int) (kS : Nat) (P : Nat → Int)
    (hmono : ∀ i j, i ≤ j → P i ≤ P j) (hbnd : ∀ a, P a ≤ Pmax)
    (hθ : 0 < thetaRise) (hkS : 1 ≤ kS) (st0 : CState) (hprev0 : st0.prev = P (st0.c - 1)) :
    (chainRun thetaRise kS P C st0).2 = false →
      ((C / kS : Nat) : Int) * thetaRise ≤ Pmax - st0.prev :=
  chain_closes thetaRise kS P hmono hbnd hθ hkS st0 hprev0

end Experiment5

end Cadence
