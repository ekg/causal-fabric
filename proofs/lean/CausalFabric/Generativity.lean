import Mathlib

/-!
# Generativity: finite capacity, reflective construction, and their obstruction

Lean companion to the Wave-1 reports A4 (rewriting foundations: finite-state
collapse, period-2 cycle, pure duplication), I1 (self-reproduction as a
fixed-point relation), I2 (finite-fabric and causal-volume bounds), and I3
(finite-stage reflective accumulation, Construction D).

The file contains four elementary, non-vacuous formal cores:

1. `FiniteCapacitySystem`: deterministic dynamics on a finite state space.
   `exists_repeat` gives the sharp causal-depth bound (the first repeated state
   occurs within `card State` steps); `eventually_periodic` gives an eventual
   positive period; `not_orbit_injective` and `no_infinite_novelty` state that
   unbounded non-repeating generation is impossible.
2. `unbounded_nonrepeating_requires_infinite_state`: the conditional separation
   between finite-capacity sterility and genuinely new states.
3. `ReflectiveChain`: a finite-stage construction chain carrying a designated
   model embedding of the whole previous stage plus a fresh element outside its
   image.  `unbounded_card`, `embedFromZero_succ_fresh`, and `total_infinite`
   prove unbounded stage depth and an infinite total state space.
   `finReflectiveChain` is an explicit witness with stage `n` of cardinality
   `n + 1`.  `no_finite_capacity_reflective_chain` blocks embedding such a tower
   into finite capacity.
4. Concrete witnesses: `transientStep` is a finite deterministic system with a
   genuine transient followed by an exact period-2 cycle, and `Nat.succ` gives
   an infinite injective orbit (pure unbounded generation without the reflective
   model structure).  The duplication chain `DupStage n = Fin n × Bool` has
   unbounded cardinality but, for `n ≥ 2`, admits no proper single-module model
   of the whole previous stage (`dupChain_no_single_module_model`).

No `sorry`, no extra axioms, no global clock or supplied coordinates are used.
-/

namespace CausalFabric.Generativity

open Function

/-! ## 1. Finite-capacity deterministic transition systems -/

/-- A deterministic transition system whose state space is finite.  Capacity is
just `Fintype.card State`; `step` is the only dynamics and is iterated without
any separately supplied clock. -/
structure FiniteCapacitySystem where
  State : Type
  fintype : Fintype State
  step : State → State

attribute [instance] FiniteCapacitySystem.fintype

namespace FiniteCapacitySystem

variable (M : FiniteCapacitySystem)

/-- The orbit of `s` under `M.step`. -/
def orbit (s : M.State) : ℕ → M.State := fun n => M.step^[n] s

/-- **Bounded-causal-depth obstruction.**  In a finite-capacity deterministic
system, the orbit of any state repeats within `card State` steps.  This is the
elementary pigeonhole bound behind A4 Proposition 3: there is no unbounded
non-repeating generation. -/
theorem exists_repeat (s : M.State) :
    ∃ i j : ℕ, i < j ∧ j ≤ Fintype.card M.State ∧ M.step^[i] s = M.step^[j] s := by
  let N := Fintype.card M.State
  let g : Fin (N + 1) → M.State := fun k => M.step^[k.val] s
  have hcard : Fintype.card M.State < Fintype.card (Fin (N + 1)) := by
    simp [N]
  obtain ⟨i, j, hij, hEq⟩ := Fintype.exists_ne_map_eq_of_card_lt g hcard
  have hval : i.val ≠ j.val := by
    intro h
    exact hij (Fin.ext h)
  rcases lt_or_gt_of_ne hval with hlt | hgt
  · refine ⟨i.val, j.val, hlt, ?_, ?_⟩
    · have := j.isLt; omega
    · simpa [g] using hEq
  · refine ⟨j.val, i.val, hgt, ?_, ?_⟩
    · have := i.isLt; omega
    · simpa [g] using hEq.symm

/-- **Eventual periodicity.**  Every deterministic orbit on a finite state space
has a positive eventual period.  The transient `μ` and period `ν` are explicit
functions of the repeated pair. -/
theorem eventually_periodic (s : M.State) :
    ∃ μ ν : ℕ, 0 < ν ∧ ∀ n : ℕ, μ ≤ n → M.step^[n + ν] s = M.step^[n] s := by
  obtain ⟨i, j, hij, _hjN, hEq⟩ := M.exists_repeat s
  refine ⟨i, j - i, by omega, ?_⟩
  have hrep : M.step^[i] s = M.step^[i + (j - i)] s := by
    have hsum : i + (j - i) = j := by omega
    rw [hsum]
    exact hEq
  intro n hn
  obtain ⟨t, rfl⟩ : ∃ t : ℕ, n = i + t := ⟨n - i, by omega⟩
  calc
    M.step^[(i + t) + (j - i)] s
        = M.step^[t + (i + (j - i))] s := by
            congr 1; omega
    _ = M.step^[t] (M.step^[i + (j - i)] s) := by
            rw [Function.iterate_add_apply]
    _ = M.step^[t] (M.step^[i] s) := by
            rw [← hrep]
    _ = M.step^[t + i] s := by
            rw [Function.iterate_add_apply]
    _ = M.step^[i + t] s := by
            congr 1; omega

/-- No orbit in a finite-capacity system is injective: an injective orbit would
enumerate infinitely many pairwise distinct states inside a finite type. -/
theorem not_orbit_injective (s : M.State) :
    ¬ Function.Injective (fun n : ℕ => M.step^[n] s) := by
  intro hinj
  obtain ⟨μ, ν, hν, hper⟩ := M.eventually_periodic s
  have heq : M.step^[μ] s = M.step^[μ + ν] s := (hper μ le_rfl).symm
  have hnum : μ = μ + ν := hinj heq
  omega

/-- Version for an arbitrary sequence satisfying the deterministic recurrence:
such a sequence cannot be injective on a finite-capacity system. -/
theorem no_infinite_novelty (s₀ : M.State) (x : ℕ → M.State)
    (hx0 : x 0 = s₀) (hstep : ∀ n, x (n + 1) = M.step (x n)) :
    ¬ Function.Injective x := by
  have hx : ∀ n, x n = M.step^[n] s₀ := by
    intro n
    induction n with
    | zero => simpa using hx0
    | succ n ih =>
        rw [hstep n, ih, Function.iterate_succ_apply']
  intro hinj
  apply M.not_orbit_injective s₀
  intro m n hmn
  apply hinj
  rw [hx m, hx n]
  simpa using hmn

end FiniteCapacitySystem

/-- **Conditional separation.**  If a deterministic orbit is injective (no state
ever repeats), the state space must be infinite.  Contrapositively, finite
capacity forces eventual periodicity, so unbounded non-repeating generation is
sterile: it cannot occur in a finite-capacity system. -/
theorem unbounded_nonrepeating_requires_infinite_state
    {α : Type*} (step : α → α) (s₀ : α)
    (h : Function.Injective (fun n : ℕ => step^[n] s₀)) : Infinite α :=
  Infinite.of_injective (fun n : ℕ => step^[n] s₀) h

/-! ## 2. A finite-state witness: transient followed by an exact 2-cycle -/

/-- A four-state deterministic system `0 ↦ 1 ↦ 2 ↔ 3`.  It has a genuine
transient of length 2 and a period-2 cycle; not every finite orbit is a fixed
point, so the finite-capacity theorem is non-vacuous. -/
def transientStep : Fin 4 → Fin 4 := ![1, 2, 3, 2]

theorem transientStep_witness :
    transientStep 0 = 1 ∧ transientStep 1 = 2 ∧
    transientStep 2 = 3 ∧ transientStep 3 = 2 ∧
    transientStep^[2] 0 = 2 ∧ transientStep^[3] 0 = 3 ∧
    transientStep^[4] 0 = 2 := by
  decide

/-- The witness actually repeats with period two from step two. -/
theorem transientStep_period_two :
    ∀ n : ℕ, 2 ≤ n → transientStep^[n + 2] 0 = transientStep^[n] 0 := by
  have h2 : transientStep^[2] 0 = 2 := transientStep_witness.2.2.2.2.1
  have h4 : transientStep^[4] 0 = 2 := transientStep_witness.2.2.2.2.2.2
  intro n hn
  obtain ⟨t, rfl⟩ : ∃ t : ℕ, n = 2 + t := ⟨n - 2, by omega⟩
  calc
    transientStep^[(2 + t) + 2] 0 = transientStep^[t + 4] 0 := by
      congr 1; omega
    _ = transientStep^[t] (transientStep^[4] 0) := by
      rw [Function.iterate_add_apply]
    _ = transientStep^[t] (transientStep^[2] 0) := by
      rw [h4, h2]
    _ = transientStep^[t + 2] 0 := by
      rw [Function.iterate_add_apply]
    _ = transientStep^[2 + t] 0 := by
      congr 1; omega

/-- Sharpness of the bounded-depth bound is witnessed by the transient orbit:
the first repeat occurs at indices `2 < 4`. -/
theorem transientStep_first_repeat :
    ∃ i j : ℕ, i < j ∧ j ≤ Fintype.card (Fin 4) ∧
      transientStep^[i] 0 = transientStep^[j] 0 := by
  refine ⟨2, 4, by decide, by decide, ?_⟩
  rw [transientStep_witness.2.2.2.2.1, transientStep_witness.2.2.2.2.2.2]

/-! ## 3. Finite-stage reflective/construction chains -/

/-- A finite-stage reflective or construction chain: every stage is a finite
type, and every successor carries a designated injective model of the whole
previous stage together with a fresh element outside the model image.  This is
the elementary content of I3's reflective accumulation (Construction D): the
designated model relation is part of the structure, not generic substructure. -/
structure ReflectiveChain where
  Stage : ℕ → Type
  fintypeStage : ∀ n, Fintype (Stage n)
  model : ∀ n, Stage n ↪ Stage (n + 1)
  fresh : ∀ n, ∃ y : Stage (n + 1), ∀ x : Stage n, model n x ≠ y

namespace ReflectiveChain

/-- Cardinality of stage `n`, using the designated finite structure. -/
def card (C : ReflectiveChain) (n : ℕ) : ℕ :=
  @Fintype.card (C.Stage n) (C.fintypeStage n)

/-- Each construction step strictly increases finite stage cardinality. -/
theorem card_strict (C : ReflectiveChain) (n : ℕ) :
    C.card n < C.card (n + 1) := by
  letI h₀ : Fintype (C.Stage n) := C.fintypeStage n
  letI h₁ : Fintype (C.Stage (n + 1)) := C.fintypeStage (n + 1)
  change @Fintype.card (C.Stage n) h₀ < @Fintype.card (C.Stage (n + 1)) h₁
  obtain ⟨y, hy⟩ := C.fresh n
  have hnot : y ∉ Set.range (C.model n) := by
    rintro ⟨x, hx⟩
    exact hy x hx
  exact Fintype.card_lt_of_injective_of_notMem (C.model n) (C.model n).injective hnot

/-- Stage cardinalities grow at least linearly in the stage index. -/
theorem card_lower_bound (C : ReflectiveChain) (n : ℕ) :
    n + C.card 0 ≤ C.card n := by
  induction n with
  | zero => simp
  | succ n ih =>
      have hs := C.card_strict n
      omega

/-- Consequently, finite stage cardinalities are unbounded: for every bound `b`
some stage has more than `b` elements, hence unbounded construction depth/size. -/
theorem unbounded_card (C : ReflectiveChain) (b : ℕ) :
    ∃ n : ℕ, b < C.card n := by
  refine ⟨b + 1, ?_⟩
  have h := C.card_lower_bound (b + 1)
  omega

/-- The designated embedded copy of the initial stage in stage `n`. -/
def embedFromZero (C : ReflectiveChain) : (n : ℕ) → C.Stage 0 ↪ C.Stage n
  | 0 => Function.Embedding.refl (C.Stage 0)
  | n + 1 => (C.embedFromZero n).trans (C.model n)

/-- Every successor stage properly extends the embedded initial stage: the
fresh witness lies outside the image of the composed designated model. -/
theorem embedFromZero_succ_fresh (C : ReflectiveChain) (n : ℕ) :
    ∃ y : C.Stage (n + 1), y ∉ Set.range (C.embedFromZero (n + 1)) := by
  obtain ⟨y, hy⟩ := C.fresh n
  refine ⟨y, ?_⟩
  rintro ⟨x, hx⟩
  have hx' : C.model n (C.embedFromZero n x) = y := by
    simpa [embedFromZero] using hx
  exact hy (C.embedFromZero n x) hx'

/-- The disjoint union of all finite stages is the total state space of the
tower. -/
abbrev Total (C : ReflectiveChain) := Σ n : ℕ, C.Stage n

/-- An infinite reflective tower has an infinite total state space. -/
theorem total_infinite (C : ReflectiveChain) : Infinite C.Total := by
  classical
  refine Infinite.of_injective
    (fun n : ℕ => (⟨n + 1, Classical.choose (C.fresh n)⟩ : C.Total)) ?_
  intro m n h
  have h' : m + 1 = n + 1 := congrArg Sigma.fst h
  omega

end ReflectiveChain

/-- Explicit non-vacuous witness: stage `n` is `Fin (n + 1)`, the designated
model is `Fin.castSucc`, and the fresh element is `Fin.last`. -/
def finReflectiveChain : ReflectiveChain where
  Stage := fun n => Fin (n + 1)
  fintypeStage := fun n => inferInstance
  model := fun n => Fin.castSuccEmb
  fresh := by
    intro n
    refine ⟨Fin.last (n + 1), ?_⟩
    intro x hx
    have hx' : x.castSucc = Fin.last (n + 1) := by
      simpa [Fin.castSuccEmb_apply] using hx
    exact Fin.castSucc_ne_last x hx'

/-- The witness has exactly `n + 1` elements at stage `n`. -/
theorem finReflectiveChain_card (n : ℕ) :
    finReflectiveChain.card n = n + 1 := by
  unfold ReflectiveChain.card finReflectiveChain
  exact Fintype.card_fin (n + 1)

/-- Thus the explicit finite-stage witness realizes unbounded stage depth and
cardinality, with an infinite total state space. -/
theorem finReflectiveChain_unbounded_depth (b : ℕ) :
    ∃ n : ℕ, b ≤ finReflectiveChain.card n := by
  refine ⟨b, ?_⟩
  rw [finReflectiveChain_card]
  omega

theorem finReflectiveChain_total_infinite :
    Infinite finReflectiveChain.Total :=
  ReflectiveChain.total_infinite finReflectiveChain

/-- **Finite-capacity obstruction to reflective construction.**  No finite-state
host can supply stages for an unbounded reflective chain: some stage already has
more elements than the host, so no embedding into the host state space exists. -/
theorem no_finite_capacity_reflective_chain
    (C : ReflectiveChain) (M : FiniteCapacitySystem)
    (h : ∀ n : ℕ, Nonempty (C.Stage n ↪ M.State)) : False := by
  obtain ⟨n, hn⟩ := C.unbounded_card (Fintype.card M.State)
  obtain ⟨e⟩ := h n
  letI : Fintype (C.Stage n) := C.fintypeStage n
  have hle : Fintype.card (C.Stage n) ≤ Fintype.card M.State :=
    Fintype.card_le_of_embedding e
  have hle' : C.card n ≤ Fintype.card M.State := by
    simpa [ReflectiveChain.card] using hle
  omega

/-! ## 4. Pure duplication without whole-stage models -/

/-- Stage `n` of a pure duplication chain: `n` disjoint copies of a fixed
two-element template `Bool`.  It has unbounded cardinality and infinite total
state space, but no nesting of whole-stage models. -/
abbrev DupStage (n : ℕ) : Type := Fin n × Bool

/-- A *single-module* model of the previous stage would place the whole of
`DupStage n` inside one copy of the template at some index `i` of stage `n + 1`.
For `n ≥ 2` this is impossible by cardinality (the previous stage has `2n`
elements, one module has `2`), even though arbitrary injections between stages
exist.  Thus pure duplication is not a reflective construction chain. -/
theorem dupChain_no_single_module_model
    (n : ℕ) (hn : 2 ≤ n) (i : Fin (n + 1)) (e : DupStage n ↪ DupStage (n + 1))
    (himage : ∀ x : DupStage n, (e x).1 = i) : False := by
  have hinj_bool : Function.Injective (fun x : DupStage n => (e x).2) := by
    intro x y hxy
    apply e.injective
    apply Prod.ext
    · rw [himage x, himage y]
    · exact hxy
  have hle : Fintype.card (DupStage n) ≤ Fintype.card Bool :=
    Fintype.card_le_of_injective (fun x : DupStage n => (e x).2) hinj_bool
  simp [Fintype.card_prod] at hle
  omega

/-- Pure unbounded generation exists on an infinite space: the successor orbit
on `ℕ` is injective, so no state repeats, but it carries no reflective model
structure.  This witnesses sharpness of the finite-capacity obstruction. -/
theorem natSucc_orbit_injective :
    Function.Injective (fun n : ℕ => Nat.succ^[n] 0) := by
  have h : ∀ n : ℕ, Nat.succ^[n] 0 = n := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih =>
        rw [Function.iterate_succ_apply', ih]
  intro m n hmn
  simpa [h] using hmn

/-- Applying the conditional theorem to the successor orbit produces `Infinite ℕ`,
showing the hypothesis is satisfiable and the separation is not vacuous. -/
theorem natSucc_infinite :
    Infinite ℕ :=
  unbounded_nonrepeating_requires_infinite_state Nat.succ 0 natSucc_orbit_injective

#print axioms FiniteCapacitySystem.exists_repeat
#print axioms FiniteCapacitySystem.eventually_periodic
#print axioms FiniteCapacitySystem.not_orbit_injective
#print axioms FiniteCapacitySystem.no_infinite_novelty
#print axioms unbounded_nonrepeating_requires_infinite_state
#print axioms transientStep_witness
#print axioms transientStep_period_two
#print axioms ReflectiveChain.card_strict
#print axioms ReflectiveChain.unbounded_card
#print axioms ReflectiveChain.total_infinite
#print axioms finReflectiveChain_unbounded_depth
#print axioms finReflectiveChain_total_infinite
#print axioms no_finite_capacity_reflective_chain
#print axioms dupChain_no_single_module_model
#print axioms natSucc_orbit_injective
#print axioms natSucc_infinite

end CausalFabric.Generativity
