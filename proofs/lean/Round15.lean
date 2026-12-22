import Contextual

/-!
# Round-15 Lean core: endogenous homeostatic regulation, requisite variety and feedback minimality

Mathlib-free Lean 4.37.1 core for Round-15 lemmas on endogenous homeostatic
regulation in classical finite-state processes.  The file keeps four notions
separate:

* **finite control / endogenous sensor conditioning** - a sensor map and an
  action map factor through the sensor exactly when equal readings imply equal
  actions; a constant sensor forces constant action, and an explicit two-state
  countermodel separates exogenous disturbance-conditioned control from
  memoryless endogenous sensor-conditioned control;
* **requisite variety / regulator cardinality** - finite pigeonhole bounds on
  injective maps `Fin m → Fin n`, exact necessary and sufficient cardinality
  conditions for a finite regulator realizing an injective required-action
  map, a Boolean-readout obstruction, and a canonical regulator witness;
* **feedback, memory and finite-horizon restoration** - memoryless control is
  an exact special case of one-memory-state control, closed target predicates
  give persistence along memory-loop projections, reachability composes, and
  finite-horizon recovery composes with absorbing targets;
* **overgrowth resistance, fluctuation persistence, local tables and finite
  closure** - excess-supply obstruction when no refusal action preserves the
  target, persistence under arbitrary disturbance sequences, a finite-rank
  no-unbounded-growth obstruction, a set-point rank bound, entrywise Rule-54
  local-table / ECA agreement, finite Boolean closure operators with a
  fixed-point bound, and a two-state countermodel separating persistence from
  declared maintenance.

Canonical conventions (as in `ROUND15_BRIEF.md`):

* ECA rule bit: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` for left, centre
  and right neighbourhood bits `(l,c,h)`; `R in 0..255`.
* Finite state spaces are `Fin n`, `Fin n → Bool`, or exact finite products
  and lists; all statements are exact Boolean/integer arithmetic.  No
  floating point, no Mathlib, no `sorry`, no `admit`.
* "Regulation", "homeostasis", "thermostat", "requisite variety", "repair"
  and "feedback" are operational finite definitions in this file; no
  biological-agency, actual-life, physical-thermostat or absolute claim is
  made.
-/

namespace ContextualProofs
namespace Round15

/-! ## Generic iteration, sensor conditioning and invariant targets -/

/-- `k`-fold iteration of a self-map. -/
def iterateMap {α : Type} (F : α → α) : Nat → α → α
  | 0, x => x
  | k + 1, x => F (iterateMap F k x)

/-- A declared Boolean target/set-point predicate is closed under `step` when
every target state steps to a target state. -/
def ClosedUnder {α : Type} (step : α → α) (P : α → Bool) : Prop :=
  ∀ x : α, P x = true → P (step x) = true

/-- An action map factors through a declared sensor exactly when it depends on
the state only through the sensor reading. -/
def FactorsThrough {α β γ : Type} (act : α → γ) (sensor : α → β) : Prop :=
  ∃ g : β → γ, ∀ x : α, act x = g (sensor x)

/-- A unique safe action at a state under a fixed disturbance: it preserves the
target and every action that preserves the target equals it. -/
def UniqueSafe {X D U : Type} (step : X → D → U → X) (target : X → Bool)
    (x : X) (d : D) (u : U) : Prop :=
  target (step x d u) = true ∧
    ∀ v : U, target (step x d v) = true → v = u

/-- A sensor-conditioned memoryless action is endogenous: it depends only on
the declared sensor reading, never directly on the disturbance input. -/
theorem factorsThrough_iff_eq_on_fibers {α β γ : Type} [Inhabited α]
    (act : α → γ) (sensor : α → β) :
    FactorsThrough act sensor ↔
      ∀ x y : α, sensor x = sensor y → act x = act y := by
  constructor
  · rintro ⟨g, hg⟩ x y hxy
    rw [hg x, hg y, hxy]
  · intro h
    classical
    refine ⟨fun b =>
      if hb : ∃ x : α, sensor x = b then act (Classical.choose hb)
      else act (default : α), ?_⟩
    intro x
    have hx : ∃ y : α, sensor y = sensor x := ⟨x, rfl⟩
    simp only [hx, dite_eq_left]
    exact (h (Classical.choose hx) x (Classical.choose_spec hx)).symm

/-- A constant sensor carries no distinction, so any sensor-conditioned action
is constant on the state space. -/
theorem constant_sensor_implies_constant_action {α β γ : Type} (act : α → γ)
    (sensor : α → β) (hconst : ∀ x y : α, sensor x = sensor y)
    (hact : FactorsThrough act sensor) :
    ∀ x y : α, act x = act y := by
  obtain ⟨g, hg⟩ := hact
  intro x y
  rw [hg x, hg y, hconst x y]

/-- A closed/absorbing target predicate supports persistence at every finite
horizon. -/
theorem closedUnder_implies_persistent {α : Type} (step : α → α) (P : α → Bool)
    (hclosed : ClosedUnder step P) (x : α) (hx : P x = true) :
    ∀ t : Nat, P (iterateMap step t x) = true := by
  intro t
  induction t with
  | zero => exact hx
  | succ k ih =>
      simp only [iterateMap]
      exact hclosed _ ih

/-- A predicate is closed under a step map exactly when every target state is
persistent through all iterates. -/
theorem persistent_all_iff_closedUnder {α : Type} (step : α → α) (P : α → Bool) :
    (∀ x : α, P x = true → ∀ t : Nat, P (iterateMap step t x) = true) ↔
      ClosedUnder step P := by
  constructor
  · intro h x hx
    have h1 := h x hx 1
    simpa [iterateMap] using h1
  · intro hclosed x hx t
    exact closedUnder_implies_persistent step P hclosed x hx t

/-- Intersections of closed target predicates are closed. -/
theorem closedUnder_intersection {α : Type} (step : α → α) (P Q : α → Bool)
    (hP : ClosedUnder step P) (hQ : ClosedUnder step Q) :
    ClosedUnder step (fun x => P x && Q x) := by
  intro x hx
  simp only [Bool.and_eq_true] at hx ⊢
  exact ⟨hP x hx.1, hQ x hx.2⟩

/-- A fixed target state is persistent under every declared horizon. -/
theorem fixed_point_implies_persistent {α : Type} (step : α → α) (P : α → Bool)
    (x : α) (hx : P x = true) (hfix : step x = x) :
    ∀ t : Nat, P (iterateMap step t x) = true := by
  intro t
  have hiter : iterateMap step t x = x := by
    induction t with
    | zero => rfl
    | succ k ih =>
        simp only [iterateMap]
        rw [ih, hfix]
  rw [hiter]
  exact hx

/-- No-distinction sensor collapse: if two target states have the same sensor
reading and each has a unique safe action under the same disturbance, and those
unique actions differ, then no sensor-conditioned memoryless controller can
preserve the target at both states. -/
theorem unique_safe_no_distinction_obstruction {X D U B : Type}
    (step : X → D → U → X) (target : X → Bool) (sensor : X → B)
    (x y : X) (d : D) (u v : U)
    (hx : target x = true) (hy : target y = true)
    (hs : sensor x = sensor y)
    (hu : UniqueSafe step target x d u) (hv : UniqueSafe step target y d v)
    (hne : u ≠ v) :
    ¬ ∃ g : B → U,
        ∀ z : X, target z = true →
          target (step z d (g (sensor z))) = true := by
  rintro ⟨g, hg⟩
  have hgx : target (step x d (g (sensor x))) = true := hg x hx
  have hgy : target (step y d (g (sensor y))) = true := hg y hy
  have hgu : g (sensor x) = u := hu.2 (g (sensor x)) hgx
  have hgv : g (sensor y) = v := hv.2 (g (sensor y)) hgy
  have huv : u = v := by
    rw [← hgu, ← hgv, hs]
  exact hne huv

/-- Explicit two-state separation of exogenous disturbance-conditioned control
from memoryless endogenous sensor-conditioned control.  On state `0` the action
must equal the disturbance `d`, so an exogenous controller `act d = d` preserves
the target but no single action works for both disturbances. -/
def sepStep (x : Fin 2) (d : Fin 2) (u : Fin 2) : Fin 2 :=
  if x = 0 then (if u = d then 0 else 1) else x

/-- In the two-state model, exogenous action `act d = d` preserves target state
`0` for both disturbances, while no constant action does. -/
theorem endogenous_exogenous_separation :
    (∃ act : Fin 2 → Fin 2, ∀ d : Fin 2, sepStep (0 : Fin 2) d (act d) = 0) ∧
    (∀ u : Fin 2, ∃ d : Fin 2, sepStep (0 : Fin 2) d u ≠ 0) := by
  constructor
  · exact ⟨fun d => d, by decide⟩
  · decide

/-- Consequently, for any sensor and any sensor-conditioned action map, some
disturbance defeats target preservation from state `0` in the two-state model. -/
theorem no_endogenous_memoryless_from_target (sensor : Fin 2 → Bool)
    (g : Bool → Fin 2) :
    ∃ d : Fin 2, sepStep (0 : Fin 2) d (g (sensor 0)) ≠ 0 := by
  have h : ∀ u : Fin 2, ∃ d : Fin 2, sepStep (0 : Fin 2) d u ≠ 0 := by decide
  exact h (g (sensor 0))

/-! ## Finite requisite variety, pigeonhole and good-regulator bounds -/

/-- A function is injective (distinction-preserving). -/
def Injective {α β : Type} (f : α → β) : Prop :=
  ∀ a b : α, f a = f b → a = b

/-- `skipFin k` embeds `Fin n` into `Fin (n+1)` omitting `k`. -/
private def skipFin {n : Nat} (k : Fin (n+1)) : Fin n → Fin (n+1) :=
  fun j => if h : j.val < k.val then ⟨j.val, by omega⟩ else ⟨j.val + 1, by omega⟩

/-- `unskipFin k` inverts `skipFin k` on arguments distinct from `k`. -/
private def unskipFin {n : Nat} (k : Fin (n+1)) (x : Fin (n+1))
    (hx : x ≠ k) : Fin n :=
  if h : x.val < k.val then ⟨x.val, by omega⟩ else ⟨x.val - 1, by omega⟩

private theorem skipFin_unskipFin {n : Nat} (k : Fin (n+1)) (x : Fin (n+1))
    (hx : x ≠ k) : skipFin k (unskipFin k x hx) = x := by
  have hval : x.val ≠ k.val := by
    intro h
    exact hx (Fin.ext h)
  by_cases h : x.val < k.val
  · have hu : unskipFin k x hx = ⟨x.val, by omega⟩ := by
      unfold unskipFin; simp [h]
    rw [hu]
    unfold skipFin
    simp [h]
  · have hgt : k.val < x.val := by omega
    have hu : unskipFin k x hx = ⟨x.val - 1, by omega⟩ := by
      unfold unskipFin; simp [h]
    rw [hu]
    unfold skipFin
    have h1 : ¬ x.val - 1 < k.val := by omega
    simp [h1]
    apply Fin.ext
    simp
    omega

/-- Finite pigeonhole: an injective map `Fin m → Fin n` forces `m ≤ n`. -/
theorem finInjective_le : ∀ {m n : Nat} (f : Fin m → Fin n),
    Injective f → m ≤ n := by
  intro m
  induction m with
  | zero => intro n f _; omega
  | succ m ih =>
      intro n f hinj
      cases n with
      | zero =>
          exact absurd (f 0).isLt (by omega)
      | succ n =>
          let k := f 0
          let g : Fin m → Fin n := fun i =>
            unskipFin k (f i.succ) (by
              intro h
              have := hinj i.succ 0 h
              exact Fin.succ_ne_zero i (by
                apply Fin.ext
                exact congrArg Fin.val this))
          have hg : Injective g := by
            intro a b hab
            have ha : f a.succ ≠ k := by
              intro h
              have hh := hinj a.succ 0 h
              exact Fin.succ_ne_zero a
                (by apply Fin.ext; exact congrArg Fin.val hh)
            have hb : f b.succ ≠ k := by
              intro h
              have hh := hinj b.succ 0 h
              exact Fin.succ_ne_zero b
                (by apply Fin.ext; exact congrArg Fin.val hh)
            have hff : f a.succ = f b.succ := by
              have h1 := skipFin_unskipFin k (f a.succ) ha
              have h2 := skipFin_unskipFin k (f b.succ) hb
              unfold g at hab
              rw [← h1, ← h2, hab]
            exact Fin.succ_inj.mp (hinj a.succ b.succ hff)
          have hle := ih g hg
          omega

/-- Composition of injective finite maps preserves injectivity and the
cardinality chain `a ≤ c`. -/
theorem finInjective_comp {a b c : Nat} (f : Fin a → Fin b)
    (g : Fin b → Fin c) (hf : Injective f) (hg : Injective g) :
    Injective (fun x => g (f x)) ∧ a ≤ c := by
  have hcomp : Injective (fun x => g (f x)) :=
    fun x y h => hf x y (hg (f x) (f y) h)
  exact ⟨hcomp, finInjective_le (fun x => g (f x)) hcomp⟩

/-- A finite regulator realizing an injective required-action map must have a
sensor that separates all disturbance classes. -/
theorem injective_sensor_of_injective_required {nD nC nU : Nat}
    (req : Fin nD → Fin nU) (sensor : Fin nD → Fin nC)
    (lambda : Fin nC → Fin nU) (hreq : Injective req)
    (hreal : ∀ d : Fin nD, lambda (sensor d) = req d) :
    Injective sensor := by
  intro a b h
  apply hreq a b
  rw [← hreal a, ← hreal b, h]

/-- Requisite action variety: an injective required-action map on `nD`
disturbances forces `nD ≤ nU` distinct actions. -/
theorem requisite_action_variety {nD nU : Nat} (req : Fin nD → Fin nU)
    (hreq : Injective req) : nD ≤ nU :=
  finInjective_le req hreq

/-- Requisite internal variety: any finite regulator realizing an injective
required-action map has at least `nD` internal sensor states. -/
theorem requisite_internal_variety {nD nC nU : Nat}
    (req : Fin nD → Fin nU) (sensor : Fin nD → Fin nC)
    (lambda : Fin nC → Fin nU) (hreq : Injective req)
    (hreal : ∀ d : Fin nD, lambda (sensor d) = req d) :
    nD ≤ nC :=
  finInjective_le sensor
    (injective_sensor_of_injective_required req sensor lambda hreq hreal)

/-- Boolean-readout obstruction: when more than two distinct actions are
required, a Boolean (`Fin 2`) sensor alphabet suffices for no realization. -/
theorem bool_sensor_obstruction {nD nU : Nat} (req : Fin nD → Fin nU)
    (hreq : Injective req) (hgt : 2 < nD) :
    ¬ ∃ (sensor : Fin nD → Fin 2) (lambda : Fin 2 → Fin nU),
        ∀ d : Fin nD, lambda (sensor d) = req d := by
  rintro ⟨sensor, lambda, hreal⟩
  have hinj := injective_sensor_of_injective_required req sensor lambda hreq hreal
  have hle := finInjective_le sensor hinj
  omega

/-- A finite disturbance-response table `T` with a unique admissible action
`req d` for every disturbance `d`. -/
def UniqueAdmissible {nD nU : Nat} (T : Fin nD → Fin nU → Bool)
    (req : Fin nD → Fin nU) : Prop :=
  ∀ d u, T d u = true ↔ u = req d

/-- A policy is valid when it selects an admissible action at every
disturbance. -/
def ValidPolicy {nD nU : Nat} (T : Fin nD → Fin nU → Bool)
    (f : Fin nD → Fin nU) : Prop :=
  ∀ d : Fin nD, T d (f d) = true

/-- Under unique admissibility of an injective required-action map, every valid
policy is injective. -/
theorem valid_policy_injective_of_unique_safe {nD nU : Nat}
    (T : Fin nD → Fin nU → Bool) (req : Fin nD → Fin nU)
    (hT : UniqueAdmissible T req) (hreq : Injective req) :
    ∀ f : Fin nD → Fin nU, ValidPolicy T f → Injective f := by
  intro f hf a b hab
  have ha : f a = req a := (hT a (f a)).mp (hf a)
  have hb : f b = req b := (hT b (f b)).mp (hf b)
  apply hreq a b
  rw [← ha, ← hb, hab]

/-- Any valid policy under unique admissibility uses at least `nD` distinct
actions, i.e. `nD ≤ nU`. -/
theorem valid_policy_variety_bound {nD nU : Nat}
    (T : Fin nD → Fin nU → Bool) (req : Fin nD → Fin nU)
    (hT : UniqueAdmissible T req) (hreq : Injective req)
    (f : Fin nD → Fin nU) (hf : ValidPolicy T f) :
    nD ≤ nU :=
  finInjective_le f (valid_policy_injective_of_unique_safe T req hT hreq f hf)

/-- No universal action obstruction: if every action is inadmissible at some
disturbance, no constant action is valid at all disturbances. -/
theorem no_universal_action_obstruction {nD nU : Nat}
    (T : Fin nD → Fin nU → Bool)
    (h : ∀ u : Fin nU, ∃ d : Fin nD, T d u = false) :
    ¬ ∃ u : Fin nU, ∀ d : Fin nD, T d u = true := by
  rintro ⟨u, hu⟩
  obtain ⟨d, hd⟩ := h u
  rw [hu d] at hd
  exact absurd hd (by decide)

/-- A regulator `(sensor, lambda)` realizes the required-action map `req` when
`lambda (sensor d) = req d` for every disturbance. -/
def RealizedByRegulator {nD nC nU : Nat} (req : Fin nD → Fin nU)
    (sensor : Fin nD → Fin nC) (lambda : Fin nC → Fin nU) : Prop :=
  ∀ d : Fin nD, lambda (sensor d) = req d

/-- Canonical regulator sufficiency: every required-action map is realized by
the identity-style regulator with sensor `req` and identity output. -/
theorem canonical_regulator_exists {nD nU : Nat} (req : Fin nD → Fin nU) :
    ∃ (sensor : Fin nD → Fin nU) (lambda : Fin nU → Fin nU),
      RealizedByRegulator req sensor lambda :=
  ⟨req, fun u => u, fun _ => rfl⟩

/-- Sensor merge obstruction: if a sensor merges two disturbances whose
required actions differ, no output map can realize the required-action map. -/
theorem sensor_merge_obstruction {nD nC nU : Nat}
    (req : Fin nD → Fin nU) (sensor : Fin nD → Fin nC)
    (hmerge : ∃ i j : Fin nD, i ≠ j ∧ sensor i = sensor j)
    (hreq : Injective req) :
    ¬ ∃ lambda : Fin nC → Fin nU, RealizedByRegulator req sensor lambda := by
  rintro ⟨lambda, hreal⟩
  obtain ⟨i, j, hij, hs⟩ := hmerge
  apply hij
  apply hreq i j
  rw [← hreal i, ← hreal j, hs]

/-! ## Feedback, memory and finite-horizon restoration -/

/-- Closed loop of a finite memory controller with plant step `step`, memory
update `mu` and output `lam` under a fixed disturbance `d`. -/
def memoryLoop {M X D U : Type} (step : X → D → U → X)
    (mu : M → X → M) (lam : M → X → U) (d : D) : M × X → M × X :=
  fun s => (mu s.1 s.2, step s.2 d (lam s.1 s.2))

/-- Every memoryless controller is exactly realized by a controller with a
memory type sharing the initial memory `m` and identity memory update: the
plant projection of the memory-loop trajectory equals the memoryless
trajectory at every horizon. -/
theorem memoryless_embeds_memory {M X D U : Type} (step : X → D → U → X)
    (act : X → U) (d : D) (m : M) (x : X) :
    ∀ t : Nat,
      (iterateMap (memoryLoop step (fun m _ => m) (fun _ x => act x) d)
        t (m, x)).2 =
        iterateMap (fun z => step z d (act z)) t x := by
  intro t
  induction t with
  | zero => rfl
  | succ k ih =>
      simp only [iterateMap, memoryLoop]
      rw [ih]

/-- Unit-memory minimality: a controller with a one-element memory type is
equivalent to a memoryless action at every horizon. -/
theorem unit_memory_is_memoryless {X D U : Type} (step : X → D → U → X)
    (mu : Unit → X → Unit) (lam : Unit → X → U) (d : D) (x : X) :
    ∃ act : X → U, ∀ t : Nat,
      (iterateMap (memoryLoop step mu lam d) t ((), x)).2 =
        iterateMap (fun z => step z d (act z)) t x := by
  refine ⟨fun z => lam () z, ?_⟩
  intro t
  induction t with
  | zero => rfl
  | succ k ih =>
      have h1 : (iterateMap (memoryLoop step mu lam d) k ((), x)).1 = (() : Unit) := by
        cases (iterateMap (memoryLoop step mu lam d) k ((), x)).1
        rfl
      simp only [iterateMap, memoryLoop]
      rw [h1, ih]

/-- A memory feedback loop whose target predicate is preserved by every
available controller action at every state is persistent along the plant
projection of the loop. -/
theorem memory_loop_target_closed_implies_persistent {M X D U : Type}
    (step : X → D → U → X) (mu : M → X → M) (lam : M → X → U)
    (P : X → Bool) (d : D)
    (hclosed : ∀ (m : M) (x : X), P x = true →
      P (step x d (lam m x)) = true)
    (m : M) (x : X) (hx : P x = true) :
    ∀ t : Nat,
      P (iterateMap (memoryLoop step mu lam d) t (m, x)).2 = true := by
  intro t
  induction t with
  | zero => exact hx
  | succ k ih =>
      simp only [iterateMap, memoryLoop]
      exact hclosed _ _ ih

/-- Reachability under a declared step map. -/
def Reachable {α : Type} (step : α → α) (x y : α) : Prop :=
  ∃ k : Nat, iterateMap step k x = y

private theorem iterateMap_add {α : Type} (F : α → α) (a b : Nat) (x : α) :
    iterateMap F (a + b) x = iterateMap F b (iterateMap F a x) := by
  induction b with
  | zero => simp [iterateMap]
  | succ b ih =>
      rw [Nat.add_succ]
      simp only [iterateMap]
      rw [ih]

/-- Reachability is transitive. -/
theorem reachable_trans {α : Type} {step : α → α} {x y z : α}
    (hxy : Reachable step x y) (hyz : Reachable step y z) :
    Reachable step x z := by
  obtain ⟨k1, hk1⟩ := hxy
  obtain ⟨k2, hk2⟩ := hyz
  refine ⟨k1 + k2, ?_⟩
  rw [iterateMap_add, hk1, hk2]

/-- Every finite iterate of a step map is reachable at its declared horizon. -/
theorem reachable_iterate {α : Type} (step : α → α) (x : α) (k : Nat) :
    Reachable step x (iterateMap step k x) := ⟨k, rfl⟩

/-- Finite-horizon recovery: some horizon `t ≤ H` reaches the target. -/
def RecoversWithin {α : Type} (step : α → α) (P : α → Bool)
    (H : Nat) (x : α) : Prop :=
  ∃ t : Nat, t ≤ H ∧ P (iterateMap step t x) = true

/-- An absorbing target predicate, once reached at horizon `H`, persists at
every later horizon `t ≥ H`. -/
theorem absorbing_recovery_persistent {α : Type} (step : α → α) (P : α → Bool)
    (hclosed : ClosedUnder step P) (x : α) (H : Nat)
    (hH : P (iterateMap step H x) = true) :
    ∀ t : Nat, H ≤ t → P (iterateMap step t x) = true := by
  intro t ht
  have hdecomp : t = H + (t - H) := by omega
  rw [hdecomp, iterateMap_add]
  exact closedUnder_implies_persistent step P hclosed
    (iterateMap step H x) hH (t - H)

/-- Finite-horizon recovery implies reachability of some target state. -/
theorem recoversWithin_implies_reachable {α : Type} (step : α → α)
    (P : α → Bool) (H : Nat) (x : α)
    (h : RecoversWithin step P H x) :
    ∃ y : α, P y = true ∧ Reachable step x y := by
  obtain ⟨t, _, ht⟩ := h
  exact ⟨iterateMap step t x, ht, reachable_iterate step x t⟩

/-- Recovery within a horizon is monotone in the declared horizon cap. -/
theorem recoversWithin_mono_horizon {α : Type} (step : α → α) (P : α → Bool)
    {H1 H2 : Nat} (hH : H1 ≤ H2) (x : α)
    (h : RecoversWithin step P H1 x) :
    RecoversWithin step P H2 x := by
  obtain ⟨t, ht, hP⟩ := h
  exact ⟨t, Nat.le_trans ht hH, hP⟩

/-- Damage/repair horizon composition: reaching a state from which the target
is recovered within `H` steps yields recovery within `k + H` steps from the
original state. -/
theorem damage_repair_horizon_add {α : Type} (step : α → α) (P : α → Bool)
    (x : α) (k H : Nat)
    (h : RecoversWithin step P H (iterateMap step k x)) :
    RecoversWithin step P (k + H) x := by
  obtain ⟨t, ht, hP⟩ := h
  refine ⟨k + t, by omega, ?_⟩
  rw [iterateMap_add]
  exact hP

/-! ## Overgrowth resistance, fluctuation persistence, rank bounds and local tables -/

/-- Overgrowth obstruction: if excess supply destroys the target from every
target state under every available action, then no state-to-action policy can
keep the target closed under excess supply. -/
theorem excess_no_refusal_obstruction {X D U : Type} (step : X → D → U → X)
    (target : X → Bool) (excess : D)
    (hkill : ∀ y : X, target y = true → ∀ u : U,
      target (step y excess u) = false)
    (x : X) (hx : target x = true) :
    ¬ ∃ act : X → U,
        ClosedUnder (fun y => step y excess (act y)) target := by
  rintro ⟨act, hclosed⟩
  have h1 := hclosed x hx
  have h2 := hkill x hx (act x)
  rw [h2] at h1
  exact absurd h1 (by decide)

/-- Overgrowth resistance sufficiency: a refusal action preserving the target
under excess supply yields persistence at every horizon under excess supply. -/
theorem excess_refusal_persistent {X D U : Type} (step : X → D → U → X)
    (target : X → Bool) (excess : D) (refuse : X → U)
    (h : ∀ x : X, target x = true →
      target (step x excess (refuse x)) = true)
    (x : X) (hx : target x = true) :
    ∀ t : Nat,
      target (iterateMap (fun y => step y excess (refuse y)) t x) = true :=
  closedUnder_implies_persistent (fun y => step y excess (refuse y))
    target h x hx

/-- Forward run of a state under an arbitrary disturbance sequence `seq`, with
`seq t` applied at step `t`. -/
def runSeq {α D : Type} (step : α → D → α) (seq : Nat → D) : Nat → α → α
  | 0, x => x
  | t + 1, x => step (runSeq step seq t x) (seq t)

/-- Fluctuation persistence: if the target predicate is preserved by every
disturbance at every target state, then it holds at every finite horizon under
an arbitrary disturbance sequence. -/
theorem fluctuation_persistent {α D : Type} (step : α → D → α)
    (P : α → Bool)
    (h : ∀ x d, P x = true → P (step x d) = true)
    (seq : Nat → D) (x : α) (hx : P x = true) :
    ∀ t : Nat, P (runSeq step seq t x) = true := by
  intro t
  induction t with
  | zero => exact hx
  | succ k ih =>
      simp only [runSeq]
      exact h _ (seq k) ih

private theorem strict_growth_ge (r : Nat → Nat) (h : ∀ k, r k < r (k + 1)) :
    ∀ k, r 0 + k ≤ r k := by
  intro k
  induction k with
  | zero => omega
  | succ k ih =>
      have hk := h k
      omega

/-- Finite-rank obstruction: no strictly increasing natural rank can remain
below a finite overgrowth cap `W` at all horizons. -/
theorem finite_rank_no_unbounded_growth (W : Nat) (r : Nat → Nat)
    (h : ∀ k, r k < r (k + 1)) :
    ¬ (∀ k, r k ≤ W) := by
  intro hcap
  have hge := strict_growth_ge r h (W + 1)
  have hc := hcap (W + 1)
  omega

/-- Set-point rank bound: along a closed target trajectory where the declared
rank is nonincreasing on target states, the rank never exceeds its initial
value. -/
theorem closed_target_rank_bound {α : Type} (step : α → α) (P : α → Bool)
    (rank : α → Nat) (hclosed : ClosedUnder step P)
    (hmono : ∀ x : α, P x = true → rank (step x) ≤ rank x)
    (x : α) (hx : P x = true) :
    ∀ t : Nat,
      P (iterateMap step t x) = true ∧
        rank (iterateMap step t x) ≤ rank x := by
  intro t
  induction t with
  | zero => exact ⟨hx, Nat.le_refl _⟩
  | succ k ih =>
      refine ⟨hclosed _ ih.1, ?_⟩
      exact Nat.le_trans (hmono _ ih.1) ih.2

/-- Composition of two closed steps is closed. -/
theorem composition_closed {α : Type} (f g : α → α) (P : α → Bool)
    (hf : ClosedUnder f P) (hg : ClosedUnder g P) :
    ClosedUnder (fun x => g (f x)) P := by
  intro x hx
  exact hg _ (hf x hx)

/-- Canonical ECA local rule bit `(R >> (4*l + 2*c + h)) & 1`. -/
def ecaBit (R : Nat) (l c h : Bool) : Bool :=
  Nat.testBit R (4 * (if l then 1 else 0) + 2 * (if c then 1 else 0)
    + (if h then 1 else 0))

/-- One synchronous radius-one ECA update on an `Int`-indexed line. -/
def ecaStep (R : Nat) (u : Int → Bool) : Int → Bool :=
  fun i => ecaBit R (u (i + (-1))) (u i) (u (i + 1))

/-- A declared radius-one local Boolean table. -/
def LocalTable : Type := Bool → Bool → Bool → Bool

/-- The global step induced by a declared local table. -/
def tableStep (T : LocalTable) (u : Int → Bool) : Int → Bool :=
  fun i => T (u (i + (-1))) (u i) (u (i + 1))

/-- Declared Rule-54 local table: for centre `1` output `(not l and not h)`,
for centre `0` output `(l or h)`. -/
def rule54Table : LocalTable :=
  fun l c h => if c then (!l && !h) else (l || h)

/-- The declared Rule-54 table agrees entrywise with `ecaBit 54`
(8-entry exhaustive kernel check). -/
theorem rule54Table_matches_ecaBit (l c h : Bool) :
    rule54Table l c h = ecaBit 54 l c h := by
  cases l <;> cases c <;> cases h <;> decide

/-- A local table that agrees entrywise with `ecaBit R` induces the same
one-step global map as `ecaStep R`. -/
theorem tableStep_agrees_ecaStep (T : LocalTable) (R : Nat)
    (hmatch : ∀ l c h : Bool, T l c h = ecaBit R l c h)
    (u : Int → Bool) : tableStep T u = ecaStep R u := by
  funext i
  unfold tableStep ecaStep
  exact hmatch _ _ _

/-- Agreement of a declared local table with `ecaBit R` implies agreement of
the table trajectory and the ECA trajectory at every declared horizon. -/
theorem tableEvolve_agrees_eca (T : LocalTable) (R : Nat)
    (hmatch : ∀ l c h : Bool, T l c h = ecaBit R l c h)
    (t : Nat) (u : Int → Bool) :
    iterateMap (tableStep T) t u = iterateMap (ecaStep R) t u := by
  induction t with
  | zero => rfl
  | succ k ih =>
      simp only [iterateMap]
      rw [ih, tableStep_agrees_ecaStep T R hmatch]

/-! ## Finite Boolean closure operators and declared maintenance -/

/-- Finite Boolean species sets over an `n`-species universe. -/
abbrev SpeciesSet (n : Nat) := Fin n → Bool

/-- Pointwise inclusion of finite Boolean sets. -/
def leSet {n : Nat} (S T : SpeciesSet n) : Prop :=
  ∀ i : Fin n, S i = true → T i = true

/-- Cardinality of a finite Boolean set: number of present species. -/
def cardSet {n : Nat} (S : SpeciesSet n) : Nat :=
  List.countP (fun i : Fin n => S i) (List.finRange n)

/-- A finite closure operator is inflationary when it retains every present
species. -/
def Inflationary {n : Nat} (Phi : SpeciesSet n → SpeciesSet n) : Prop :=
  ∀ S : SpeciesSet n, leSet S (Phi S)

private theorem countP_le_length {α : Type} (p : α → Bool) :
    ∀ l : List α, List.countP p l ≤ l.length
  | [] => by simp
  | a :: l => by
      simp only [List.countP_cons, List.length_cons]
      have ih := countP_le_length p l
      cases p a <;> simp <;> omega

private theorem countP_mono {α : Type} (l : List α) (p q : α → Bool)
    (hle : ∀ x, x ∈ l → p x = true → q x = true) :
    List.countP p l ≤ List.countP q l := by
  induction l with
  | nil => simp
  | cons a rest ih =>
      have ih' := ih (fun y hy => hle y (by simp [hy]))
      have ha : p a = true → q a = true := fun hp => hle a (by simp) hp
      simp only [List.countP_cons]
      cases hpa : p a with
      | false => cases q a <;> simp <;> omega
      | true => have hqa := ha hpa; simp [hqa]; omega

private theorem countP_lt_of_le_of_witness {α : Type} (l : List α)
    (p q : α → Bool)
    (hle : ∀ x, x ∈ l → p x = true → q x = true)
    (hw : ∃ x, x ∈ l ∧ p x = false ∧ q x = true) :
    List.countP p l < List.countP q l := by
  induction l with
  | nil => obtain ⟨x, hx, _⟩ := hw; simp at hx
  | cons a rest ih =>
      obtain ⟨x, hx, hpx, hqx⟩ := hw
      rcases List.mem_cons.mp hx with rfl | hxrest
      · have hmono := countP_mono rest p q
          (fun y hy => hle y (by simp [hy]))
        simp only [List.countP_cons, hpx, hqx]
        simp
        omega
      · have ih' := ih (fun y hy => hle y (by simp [hy]))
          ⟨x, hxrest, hpx, hqx⟩
        have ha : p a = true → q a = true := fun hp => hle a (by simp) hp
        simp only [List.countP_cons]
        cases hpa : p a with
        | false => cases q a <;> simp <;> omega
        | true => have hqa := ha hpa; simp [hqa]; omega

/-- An inflationary closure operator retains the initial set through every
closure round: `S ⊆ Phi^k(S)` for every `k`. -/
theorem closure_iterate_prefix {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    ∀ k, leSet S (iterateMap Phi k S) := by
  intro k
  induction k with
  | zero => intro i hi; exact hi
  | succ k ih =>
      intro i hi
      exact hinfl (iterateMap Phi k S) i (ih i hi)

/-- Consecutive closure rounds grow monotonically: `Phi^k(S) ⊆ Phi^{k+1}(S)`. -/
theorem closure_iterate_step {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) (k : Nat) :
    leSet (iterateMap Phi k S) (iterateMap Phi (k + 1) S) := by
  intro i hi
  exact hinfl (iterateMap Phi k S) i hi

/-- An inflationary closure operator is at a fixed point exactly when it adds
no genuinely new species. -/
theorem closure_fixed_iff_no_new {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    Phi S = S ↔ ¬ ∃ i : Fin n, S i = false ∧ Phi S i = true := by
  constructor
  · rintro h ⟨i, hS, hPhi⟩
    rw [h] at hPhi
    rw [hS] at hPhi
    exact absurd hPhi (by decide)
  · intro hno
    funext i
    cases hSi : S i with
    | true =>
        have hPhi : Phi S i = true := hinfl S i hSi
        exact hPhi
    | false =>
        cases hPhi : Phi S i with
        | false => rfl
        | true => exact absurd ⟨i, hSi, hPhi⟩ hno

private theorem cardSet_le_universe {n : Nat} (S : SpeciesSet n) :
    cardSet S ≤ n := by
  unfold cardSet
  have h := countP_le_length (fun i : Fin n => S i) (List.finRange n)
  rw [List.length_finRange] at h
  exact h

private theorem new_species_card_lt {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) (hne : Phi S ≠ S) :
    cardSet S < cardSet (Phi S) := by
  have hnot : ¬ ¬ ∃ i : Fin n, S i = false ∧ Phi S i = true := by
    rw [← closure_fixed_iff_no_new hinfl S]
    exact hne
  have hex : ∃ i : Fin n, S i = false ∧ Phi S i = true :=
    Classical.byContradiction hnot
  obtain ⟨i, hSi, hPhi⟩ := hex
  unfold cardSet
  apply countP_lt_of_le_of_witness (List.finRange n)
    (fun j : Fin n => S j) (fun j : Fin n => Phi S j)
  · intro j _ hj
    exact hinfl S j hj
  · exact ⟨i, List.mem_finRange i, hSi, hPhi⟩

private theorem new_species_rounds_card_bound {n : Nat}
    {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    ∀ m, (∀ j, j < m → Phi (iterateMap Phi j S) ≠ iterateMap Phi j S) →
      cardSet S + m ≤ cardSet (iterateMap Phi m S) := by
  intro m
  induction m with
  | zero =>
      intro _
      simp [iterateMap]
  | succ m ih =>
      intro h
      have hprev := ih (fun j hj => h j (Nat.lt_succ_of_lt hj))
      have hne := h m (Nat.lt_succ_self m)
      have hlt := new_species_card_lt hinfl (iterateMap Phi m S) hne
      have hstep : iterateMap Phi (m + 1) S = Phi (iterateMap Phi m S) := rfl
      rw [hstep]
      omega

private theorem new_species_rounds_le {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) (m : Nat)
    (h : ∀ j, j < m → Phi (iterateMap Phi j S) ≠ iterateMap Phi j S) :
    m ≤ n := by
  have h1 := new_species_rounds_card_bound hinfl S m h
  have h2 := cardSet_le_universe (iterateMap Phi m S)
  omega

private theorem iterateMap_fixed_of_fixed_below {α : Type} (F : α → α) (S : α)
    {j n : Nat} (hjn : j ≤ n)
    (hfix : F (iterateMap F j S) = iterateMap F j S) :
    F (iterateMap F n S) = iterateMap F n S := by
  have hdecomp : n = j + (n - j) := by omega
  rw [hdecomp]
  have hiter : iterateMap F (j + (n - j)) S = iterateMap F j S := by
    induction (n - j) with
    | zero => simp
    | succ d ih =>
        rw [Nat.add_succ]
        simp only [iterateMap]
        rw [ih, hfix]
  rw [hiter]
  exact hfix

/-- Finite closure fixed point: an inflationary closure operator on an
`n`-species Boolean universe reaches a fixed point by round `n`. -/
theorem finite_closure_fixed {n : Nat} {Phi : SpeciesSet n → SpeciesSet n}
    (hinfl : Inflationary Phi) (S : SpeciesSet n) :
    Phi (iterateMap Phi n S) = iterateMap Phi n S := by
  by_cases hfix : Phi (iterateMap Phi n S) = iterateMap Phi n S
  · exact hfix
  · exfalso
    have hall : ∀ j, j < n + 1 → Phi (iterateMap Phi j S) ≠ iterateMap Phi j S := by
      intro j hj
      by_cases hjn : j = n
      · subst j; exact hfix
      · by_cases hjeq : Phi (iterateMap Phi j S) = iterateMap Phi j S
        · have hle : j ≤ n := by omega
          have hfixn := iterateMap_fixed_of_fixed_below Phi S hle hjeq
          exact absurd hfixn hfix
        · exact hjeq
    have hbound := new_species_rounds_le hinfl S (n + 1) hall
    omega

/-- Persistence: the declared target predicate holds at every finite horizon
along the unperturbed trajectory from `x`. -/
def Persistent {α : Type} (P : α → Bool) (step : α → α) (x : α) : Prop :=
  ∀ t : Nat, P (iterateMap step t x) = true

/-- Recovery: after the declared perturbation `pert`, some finite horizon
reaches a state satisfying the target predicate. -/
def Recovers {α : Type} (P : α → Bool) (step pert : α → α) (x : α) : Prop :=
  ∃ t : Nat, P (iterateMap step t (pert x)) = true

/-- Declared maintenance is persistence together with recovery from the
declared perturbation. -/
def Maintains {α : Type} (P : α → Bool) (step pert : α → α) (x : α) : Prop :=
  Persistent P step x ∧ Recovers P step pert x

/-- Declared maintenance is equivalent to the conjunction of persistence and
recovery; this is the formal separation of the two required conditions. -/
theorem maintains_iff_persistent_and_recovery {α : Type} (P : α → Bool)
    (step pert : α → α) (x : α) :
    Maintains P step pert x ↔ Persistent P step x ∧ Recovers P step pert x :=
  Iff.rfl

/-- Concrete two-state finite countermodel: state `0` is the target, `stateStep`
is the identity, and `statePert` maps `0` to `1`, from which the target is never
recovered. -/
def stateP : Fin 2 → Bool := fun s => decide (s = 0)

/-- Identity evolution on the two-state countermodel. -/
def stateStep : Fin 2 → Fin 2 := fun s => s

/-- Perturbation mapping state `0` to state `1` and fixing state `1`. -/
def statePert : Fin 2 → Fin 2 := fun s => if s = 0 then 1 else s

private theorem iterateMap_of_id {α : Type} (step : α → α)
    (hid : ∀ x : α, step x = x) (t : Nat) (x : α) :
    iterateMap step t x = x := by
  induction t with
  | zero => rfl
  | succ k ih =>
      simp only [iterateMap]
      rw [hid (iterateMap step k x), ih]

/-- Persistence does not imply declared maintenance: in the two-state model,
state `0` has a persistent trajectory, but the declared perturbation sends it
to state `1` from which the target predicate is never recovered. -/
theorem persistence_not_maintains_countermodel :
    Persistent stateP stateStep 0 ∧ ¬ Maintains stateP stateStep statePert 0 := by
  constructor
  · intro t
    have h : iterateMap stateStep t (0 : Fin 2) = 0 :=
      iterateMap_of_id stateStep (fun _ => rfl) t 0
    simp [stateP, h]
  · intro hm
    obtain ⟨t, ht⟩ := hm.2
    have h0 : statePert (0 : Fin 2) = 1 := by decide
    have hiter : iterateMap stateStep t (1 : Fin 2) = 1 :=
      iterateMap_of_id stateStep (fun _ => rfl) t 1
    rw [h0, hiter] at ht
    simp [stateP] at ht

end Round15
end ContextualProofs
