# Round-11 lane A6 (`lean-particles`) — Lean particle/background/simulator core

File: `proofs/lean/Round11.lean` (namespace `ContextualProofs.Round11`).
Checker: `tests/test_round11_lean.py`.
Dependency: `Contextual.lean` import only (Lean 4.37.1 core, no Mathlib, no
`sorry`, no `admit`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every claim recorded here is a
kernel-checked Lean theorem over exact Boolean/integer/rational types; no
floating-point, SVD, numerical-scan or asymptotic evidence is used.

## 0. Objective and short answer

Provide a Mathlib-free Lean 4.37.1 core for Round-11 lemmas about ECA
backgrounds/ethers, defect (particle) support propagation, exact conservation
and collision-charge laws, event-driven simulator refinement and
translation/gauge covariance.  The file contains **35 public theorem
declarations** (the exact inventory probed by `tests/test_round11_lean.py`)
plus **19 private auxiliary lemmas** checked by the compiler and not part of
the public claim inventory.  No declaration uses `sorry` or `admit`; every
public theorem depends only on `propext`, `Classical.choice`, `Quot.sound`
(or on no axioms at all), never `sorryAx`.

Main formalized results:

1. **Canonical ECA identities and translation equivariance.** Using the
   brief's rule convention `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`,
   Rule 170 is `y_i = x_{i+1}` (`ecaStep_rule170`), Rule 90 is
   `y_i = x_{i-1} XOR x_{i+1}` (`ecaStep_rule90`), and Rule 184 is the
   traffic rule `y_i = (x_i ∧ x_{i+1}) ∨ (x_{i-1} ∧ ¬x_i)`
   (`ecaStep_rule184`).  Every ECA rule commutes with spatial shifts
   (`ecaStep_shiftState`), i.e. the local rule is spacetime-translation
   equivariant.
2. **Finite-support defect propagation (1D and 2D).** A radius-one Boolean
   map `F` is `LocallyDetermined1` when its output at `i` depends only on
   inputs at `i-1,i,i+1`; every ECA rule is such a map
   (`ecaStep_locallyDetermined1`).  Defects relative to a background satisfy
   `D_{t+1} ⊆ dilate1(D_t)` (`defectSupport_step_subset`), hence `D_t` lies
   in the radius-`t` cone of `D_0` (`defectSupport_evolve_subset_cone1`).
   The 2D L-infinity/Moore version is proved for `LocallyDetermined2` maps
   (`defectSupport2_step_subset`, `defectSupport2_evolve_subset_boxCone`),
   with the 5-cell cross-parity rule `parityCross2` witnessing non-vacuity
   (`parityCross2_locallyDetermined2`).
3. **Moving-window object certificate for the Rule-184 vacuum particle.** The
   all-empty line is a fixed point of Rule 184
   (`ecaStep_rule184_zeroBackground`); an isolated particle `singleAt k` is
   mapped to `singleAt (k+1)` (`ecaStep184_single`), so after `t` steps it is
   `singleAt (k+t)` (`singleParticle_evolve`) and its defect support relative
   to the vacuum is *exactly* the width-one moving window `[k+t, k+t]`
   travelling at velocity `+1` (`singleParticle_movingWindow`).  An initially
   bounded defect set stays in the light-cone expanded interval
   `[a-t, a+w-1+t]` (`defectSupport_evolve_subset_expandingWindow`).
4. **Background phase formula and temporal period.** For a shift-equivariant
   `F` with `F w = shiftState s w` (where `shiftState s w i = w (i - s)`),
   induction gives `F^t w = shiftState (t*s) w` (`evolve_shiftState`).
   For a word with spatial period `p` (`Periodic p w`), the gcd formula
   `L = p / gcd(p,s)` is a temporal period (`evolve_period_gcd`); more
   generally `p ∣ s*T` implies `evolve F T w = w` (`evolve_period_of_dvd`),
   and every such `T` is a multiple of `L` (`gcd_period_dvd_of_period`).
   For Rule 170, `F^t u i = u (i+t)` (`rule170_evolve`) and every
   `p`-periodic configuration has temporal period dividing `p`
   (`rule170_temporal_period`).
5. **Exact conservation and collision-charge laws.** Rule 184 preserves the
   particle count on the declared 3-cell and 4-cell rings, checked
   exhaustively by kernel reduction over all `2^3` and `2^4` states
   (`ring3_conserves`, `ring4_conserves`).  The abstract particle-count
   simulator reproduces the microscopic count at every horizon on the 4-cell
   ring (`count4_iterate_invariant`).  A declared 4-species symmetric
   collision catalogue conserves an exact integer charge for every incoming
   pair (`collide_conserves_charge`), so every one-step event-driven
   collision replacement preserves the total list charge
   (`stepPair_preserves_charge`) and so does every iteration
   (`stepPair_iterate_preserves_charge`).  A matched negative result proves
   raw particle number is *not* conserved by the catalogue
   (`collide_particle_number_not_conserved`, witness `alpha+alpha → gamma`).
6. **Generic simulator refinement and rational motion composition.** If an
   observation map commutes with one microscopic step and one abstract
   simulator step, it commutes with every horizon
   (`runs_of_step_commute`); simulators compose additively
   (`evolveState_add`).  Rational velocity/phase composition
   `Motion.comp` is associative (`motion_comp_assoc`) and commutative
   (`motion_comp_comm`) over exact `Rat`.
7. **Gauge / intrinsic-boundary covariance.** Shifting the configuration
   shifts the window readout by the same amount
   (`windowWord_shiftState`), and simultaneously shifting state and
   background shifts the defect support by the same amount
   (`defectSupport_shiftState`).

## 1. Models and encodings (explicit)

* **ECA convention.** `ecaBit R l c h = Nat.testBit R (4*l + 2*c + h)` with
  Boolean bits encoded as `0`/`1` integers; `ecaStep R u i =
  ecaBit R (u (i + (-1))) (u i) (u (i + 1))` on the infinite `Int`-indexed
  line.  No periodic/ring boundary is used for `ecaStep`; the finite rings
  below are separate declared finite models.
* **Spatial shift.** `shiftState s u i = u (i - s)`: a pattern moves right by
  `s > 0`.  `ShiftEquivariant F` means `F (shiftState s u) = shiftState s (F u)`
  for all `s : Int`, `u`.
* **Support and defects.** `defectSupport u v i := u i ≠ v i`,
  `dilate1 S y := ∃ x, S x ∧ |y-x| ≤ 1`, `cone1 t S y := ∃ x, S x ∧ |y-x| ≤ t`.
  In 2D, `defectSupport2`, `boxDilate` and `boxCone` use the Moore
  neighbourhood metric `max(|q₁-p₁|, |q₂-p₂|) ≤ 1` / `≤ t`.
  `LocallyDetermined1 F` requires output equality from agreement at
  `i-1, i, i+1`; `LocallyDetermined2 F` requires output equality from
  agreement on the whole Moore ball of radius one.
* **Windows.** `InMovingWindow a v width t i := a + v*t ≤ i ∧
  i ≤ a + v*t + width - 1`.  `windowWord u a j = u (a + j)` is the
  semi-infinite window readout starting at `a`; `singleAt k i = if i = k
  then true else false` is an isolated particle.
* **Periodicity.** `Periodic p u := ∀ i : Int, u (i + p) = u i` with `p : Nat`.
* **Finite rings for Rule 184.** States are explicit Boolean tuples
  `(a,b,c)` and `(a,b,c,d)` with cyclic neighbours evaluated through
  `ecaBit 184`; `count3`/`count4` sum the occupied cells.
* **Collision catalogue.** `Species` is the finite inductive type
  `{alpha, beta, gamma, delta}` with integer charges
  `(1, 1, 2, 0)`.  `collide : Species → Species → List Species` is the
  declared symmetric table listed in the source.  `listCharge` is the sum of
  charges of a species list; `stepPair table` replaces the leading pair by
  `table a b ++ rest` (a final unpaired species is carried along).
* **Simulator iteration / motions.** `evolveState F t x` is `F` iterated
  `t : Nat` times.  `Motion` has `vel phase : Rat` and `Motion.comp` adds
  both coordinates with exact `Rat` arithmetic.

## 2. Theorem inventory (exact count: 35 public)

Canonical ECA identities and equivariance (4):
`ecaStep_rule170`, `ecaStep_rule90`, `ecaStep_rule184`, `ecaStep_shiftState`.

1D/2D defect propagation (6):
`ecaStep_locallyDetermined1`, `defectSupport_step_subset`,
`defectSupport_evolve_subset_cone1`, `parityCross2_locallyDetermined2`,
`defectSupport2_step_subset`, `defectSupport2_evolve_subset_boxCone`.

Moving windows and Rule-184 vacuum particle (5):
`defectSupport_evolve_subset_expandingWindow`, `ecaStep184_single`,
`ecaStep_rule184_zeroBackground`, `singleParticle_evolve`,
`singleParticle_movingWindow`.

Background phase formula and temporal period (7):
`evolve_shiftState`, `Periodic.shiftState_mul`, `evolve_period_of_dvd`,
`evolve_period_gcd`, `gcd_period_dvd_of_period`, `rule170_evolve`,
`rule170_temporal_period`.

Conservation and collision charge laws (7):
`ring3_conserves`, `ring4_conserves`, `collide_conserves_charge`,
`collide_particle_number_not_conserved`, `stepPair_preserves_charge`,
`stepPair_iterate_preserves_charge`, `count4_iterate_invariant`.

Simulator refinement and rational motion (4):
`evolveState_add`, `runs_of_step_commute`, `motion_comp_assoc`,
`motion_comp_comm`.

Gauge / window covariance (2):
`windowWord_shiftState`, `defectSupport_shiftState`.

The 19 private compiler-checked helpers are:
`ecaBit_rule170`, `ecaBit_rule90`, `ecaBit_rule184`, `boxDist_self`,
`boxDist_left`, `boxDist_right`, `boxDist_down`, `boxDist_up`,
`singleAt_step_aux`, `mul_div_swap_of_eq`, `rule170_shiftState`,
`listCharge_append`, `evolveState_id`, `ring4_step_commute`,
`dilate1_cone1_subset`, `boxDilate_boxCone_subset`, `shiftState_comp`,
`Periodic.sub_mul`, `motion_position_add`.  They are not public claims and are
not probed by name; the compiler checks their proofs for `sorryAx` freedom.

The exact public list is discovered by `tests/test_round11_lean.py`; the test
asserts the exact count `35`, probes every public theorem with `#check @name`,
and verifies that all public theorems use only `propext`, `Classical.choice`,
and `Quot.sound` (or no axioms), never `sorryAx`.

## 3. Exact evidence and reproduction

From the repository root:

```sh
cd proofs/lean && lake build Contextual && lake env lean Round11.lean
cd ../.. && python3 -m pytest -q tests/test_round11_lean.py
```

Current verification (this worktree):

* `lake env lean Round11.lean` exits `0` with no errors and no warnings.
* `python3 -m pytest -q tests/test_round11_lean.py` reports `3 passed`.
* The probe reports all 35 public theorem names via `#check` and `#print
  axioms`; no output contains `sorryAx`; all axioms are within
  `{propext, Classical.choice, Quot.sound}` (three public theorems depend on no
  axioms (`collide_conserves_charge`,
  `collide_particle_number_not_conserved`, `runs_of_step_commute`); three
  depend on `propext` only: `stepPair_preserves_charge`,
  `stepPair_iterate_preserves_charge`, `defectSupport_shiftState`).

No floating-point or numerical evidence is used anywhere in this lane.

## 4. Scope caveats and strongest objections

* **Finite-width moving windows are not implied by the generic cone bound.**
  `defectSupport_evolve_subset_expandingWindow` is the honest automatic
  consequence of locality: an initial defect in `[a, a+w-1]` can only be in
  `[a-t, a+w-1+t]` after `t` steps.  It does *not* by itself prove that a
  fixed-width moving window `[a+vt, a+vt+w-1]` contains the defect at all
  times; that requires the actual rule's cancellation/no-leak behaviour.
  `singleParticle_movingWindow` therefore proves the exact fixed-width
  certificate directly for the declared Rule-184 single-particle case, and
  does not claim a general moving-window theorem.  A general
  moving-window capitalised theorem would need an explicit no-leak hypothesis
  or a finite certified trajectory check per object.
* **Support propagation is defect-set containment, not full CA trajectories.**
  The cone lemmas only assert containment of disagreement sets between two
  evolutions started from states that agree on the background.  They do not
  assert that the background itself is periodic, that defects stay bounded,
  or that any particle survives; survival and exact windows are separate
  declared theorems.
* **Ring conservation is finite-exhaustive, not general-N.**
  `ring3_conserves` and `ring4_conserves` are kernel-checked over all states
  of the declared 3-cell and 4-cell rings (`decide`); no theorem is proved for
  arbitrary ring length `N`.  The proof is an exhaustive finite check, not a
  telescoping/flow proof; general-N conservation on a cyclic ring with
  reindexing machinery is left open.  The general statement in the brief
  ("Rule-184 particle count invariant") is therefore only claimed for these
  declared finite models.
* **Collision catalogue is a declared finite table, not discovered data.**
  `collide` is a declared 4-species symmetric catalogue used to formalize
  charge conservation/composition and the naive-particle-number
  counterexample; it is not claimed to be a collision table discovered from
  Rule 110.  `collide_conserves_charge` is a genuine exhaustive 16-entry
  kernel check of that table; `stepPair_preserves_charge` is conditional on
  the pairwise charge hypothesis, so it applies to any table satisfying it.
* **Simulator refinement is generic/commutation, not a collision-automaton
  correctness proof for Rule 110.**  `runs_of_step_commute` is the generic
  observation-step commutation lemma; its only concrete instantiations here
  are the 4-cell ring particle count and (via `rule170_evolve` /
  `singleParticle_evolve`) rigid-shift and single-particle ballistic
  reproduction.  No theorem covers arbitrary multi-particle collisions,
  unresolved multi-body events, or Rule-110 glider scattering; those belong
  to the Round-11 simulator/collision lanes.
* **Background phase formula assumes shift-equivariance and a declared
  one-step shift.**  `evolve_shiftState` requires the explicit hypothesis
  `F w = shiftState s w` and `ShiftEquivariant F` (verified for every ECA
  rule).  `evolve_period_gcd` proves `L = p / gcd(p,s)` is a temporal period;
  `gcd_period_dvd_of_period` states the divisor property only for `T` with
  `p ∣ s*T`.  Minimality of the spatial period `p` is not formalized, so we
  do not claim that *every* temporal period is a multiple of `L`.
* **Finite alphabet is Boolean.**  Backgrounds/defects are `Int → Bool` (or
  `Int × Int → Bool`); no multi-state alphabet, no asymmetric radius >1, no
  ring topology for `ecaStep`, and no 2D specific declared rule identity
  beyond `parityCross2` local-determination non-vacuity.
* **Rational motions are an algebraic model.**  `Motion`/`motion_comp_*` are
  exact rational associativity/commutativity facts for a velocity/phase
  composition model; they are not a physical velocity-addition or
  relativistic claim (no quantum/SR/field-theory claims).
* **No physical/continuum claims.**  No claim of a finished physical theory,
  physical constants, agency, biological boundaries, or emergent-particle
  discovery is made here.

## 5. Relation to prior rounds and next step

This lane reuses the Round-10 Mathlib-free Lean conventions (direct compile
via `lake env lean`, theorem discovery by source scan, `#check`/`#print
axioms` probe, no Lake target edit) and the Round-11 canonical ECA/background/
window conventions.  The support-propagation section is the Boolean-state
counterpart of Round-10's mask support cones; the background gcd formula
formalizes the Round-11 ether phase rule; the conservation section supplies
kernel-checked finite certificates for Rule-184 particle count and declared
collision charge conservation; the simulator section supplies the generic
observation-commutation refinement lemma that Round-11 simulator lanes can
instantiate once collision automata are certified.

Recommended next step for integration: add a `Round11` Lake target once the
coordinator approves, extend the finite-ring conservation from `decide` checks
to a general-N cyclic telescoping proof, and instantiate
`runs_of_step_commute` with the certified Rule-110 collision/scattering
automaton from the Stage-B simulator lane.
