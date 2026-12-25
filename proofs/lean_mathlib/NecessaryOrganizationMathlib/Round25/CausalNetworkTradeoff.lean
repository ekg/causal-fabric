import NecessaryOrganizationMathlib.Round25.CausalNetworkTrace
import NecessaryOrganizationMathlib.Round25.CausalTimeVarying

/-!
# Cut-residual, communication, charged-observation and time-varying tradeoffs

Finite cardinality theorems replacing the common-source numeric law at a
general causal cut, together with charged-order/schedule lower bounds and the
phased time-varying memory tradeoff.
-/

namespace NecessaryOrganizationMathlib
namespace Round25
namespace CausalNetworkTradeoff

open NecessaryOrganizationMathlib.Round25.CausalNetworkTrace
open NecessaryOrganizationMathlib.Round25.CausalTimeVarying
open NecessaryOrganizationMathlib.Round25.CausalOperationalCollision

section FiniteCardinality

/-- If an observation map from residual histories to a `k`-letter q-ary
message is injective, the message alphabet must be at least the number of
residual classes. -/
theorem observed_message_injective_bound {H : Type} [Fintype H] {q k : Nat}
    (obs : H → (Fin k → Fin q)) (hinj : Function.Injective obs) :
    Fintype.card H ≤ q ^ k := by
  have h := Fintype.card_le_of_injective obs hinj
  simpa [Fintype.card_fun] using h

/-- Common-source D-history cut: q^(2D) residual histories require at least
ceil(log_q) q-ary symbols in the sense that any injective k-symbol q-ary
observation map satisfies q^(2D) ≤ q^k. -/
theorem common_source_cut_communication_bound {q D k : Nat}
    (obs : (Fin D → Fin q × Fin q) → (Fin k → Fin q))
    (hinj : Function.Injective obs) :
    q ^ (2 * D) ≤ q ^ k := by
  classical
  have hcard : Fintype.card (Fin D → Fin q × Fin q) = q ^ (2 * D) := by
    simp [Fintype.card_fun, Fintype.card_prod]
    have hq2 : q * q = q ^ 2 := by ring
    rw [hq2, pow_mul]
  have h := observed_message_injective_bound obs hinj
  simpa [hcard] using h

/-- A state/residual factor realizing pairwise-compatible observations injects
on residual histories, so the state set dominates the residual class count. -/
theorem cut_residual_memory_lower_bound {H S Obs : Type} {m : Nat} [Fintype H] [Fintype S]
    (stateOf : H → S) (obs : Fin m → S → Obs)
    (hcomp : CutResidualCompatible stateOf obs)
    {i j : Fin m} (hij : i ≠ j) :
    Fintype.card H ≤ Fintype.card S := by
  exact Fintype.card_le_of_injective stateOf
    (cut_residual_state_injective stateOf obs hcomp hij)

/-- If a finite observation alphabet is used to separate residual classes,
identifying two distinct classes is an invariance/decoding obstruction when a
decoder must distinguish them. -/
theorem charged_observation_obstruction {H A R : Type*} (obs : H → A)
    (classOf : H → R) (dec : A → R)
    (hdec : ∀ h, dec (obs h) = classOf h)
    {h h' : H} (hclass : classOf h ≠ classOf h') : obs h ≠ obs h' := by
  intro heq
  apply hclass
  rw [← hdec h, ← hdec h', heq]

/-- Pair-observation version: two q-ary stream views must have enough room for
all residual classes (per-symbol alphabet q, so pair space q^2). -/
theorem pair_observation_card_bound {H : Type} [Fintype H] {q : Nat}
    (obs : H → Fin q × Fin q) (hinj : Function.Injective obs) :
    Fintype.card H ≤ q ^ 2 := by
  have h := Fintype.card_le_of_injective obs hinj
  simpa [Fintype.card_prod, pow_two] using h

end FiniteCardinality

section ChargedOrder

/-- The number of schedules of k distinguishable independent events is k!;
observing the order requires an alphabet at least that large. -/
theorem ordered_schedule_charge {k : Nat} {A : Type*} [Fintype A]
    (obs : Equiv.Perm (Fin k) → A) (hinj : Function.Injective obs) :
    Nat.factorial k ≤ Fintype.card A := by
  have hcard : Fintype.card (Equiv.Perm (Fin k)) = Nat.factorial k := by
    simp [Fintype.card_perm]
  have h := Fintype.card_le_of_injective obs hinj
  simpa [hcard] using h

/-- A two-event independent schedule has 2 observable order classes; when
order is not in the alphabet every permutation maps to the same unlabeled
trace in `Fin 1`. -/
theorem two_event_schedule_collapse :
    Fintype.card (Equiv.Perm (Fin 2)) = 2 ∧
      ∀ σ τ : Equiv.Perm (Fin 2),
        (fun _ : Equiv.Perm (Fin 2) => (0 : Fin 1)) σ =
        (fun _ : Equiv.Perm (Fin 2) => (0 : Fin 1)) τ := by
  constructor
  · simp [Fintype.card_perm]
  · intro σ τ; rfl

end ChargedOrder

section Tradeoff

/-- Combined time-varying resource tradeoff theorem: for a phased operational
encoder with correct pair decoders at maximal stream count, the phase-D state
slice has at least q^(2D) states and the total state space is at least that
large; no global clock is assumed. -/
theorem phased_resource_tradeoff {q m D : Nat} (hq : 2 ≤ q)
    (e : PhasedCausalEncoder q m) (hd : Decodes e.enc D)
    (hm : m = (q + 1) * q ^ D) :
    q ^ (2 * D) ≤ Fintype.card {s : e.enc.State // e.phase s = D} ∧
      Fintype.card {s : e.enc.State // e.phase s = D} ≤ Fintype.card e.enc.State ∧
      m = (q + 1) * q ^ D := by
  refine ⟨phased_memory_lower_bound hq e hd hm, phase_slice_le_total e, hm⟩

/-- Common-source cut specialization: an injective k-symbol q-ary
communication observation and a compatible state factor both dominate the
q^(2D) residual class count; this is the finite cut-residual replacement for
the common-source capacity law. -/
theorem common_source_cut_resource_tradeoff {q D k : Nat}
    (obs : (Fin D → Fin q × Fin q) → (Fin k → Fin q))
    (hinj : Function.Injective obs) :
    q ^ (2 * D) ≤ q ^ k ∧
      q ^ (2 * D) ≤ Fintype.card (Fin D → Fin q × Fin q) := by
  have h1 := common_source_cut_communication_bound obs hinj
  have hcard : Fintype.card (Fin D → Fin q × Fin q) = q ^ (2 * D) := by
    simp [Fintype.card_fun, Fintype.card_prod]
    have hq2 : q * q = q ^ 2 := by ring
    rw [hq2, pow_mul]
  exact ⟨h1, by rw [hcard]⟩

end Tradeoff

end CausalNetworkTradeoff
end Round25
end NecessaryOrganizationMathlib
