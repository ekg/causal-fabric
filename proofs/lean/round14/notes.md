# Round-14 lane B5 (`lean-org`) — Lean organizational closure, self-maintenance, repair and reproduction core

File: `proofs/lean/Round14.lean` (namespace `ContextualProofs.Round14`).
Checker: `tests/test_round14_lean.py`.
Dependency: `Contextual.lean` import only (Lean 4.37.1 core, no Mathlib, no
`sorry`, no `admit`).  The lane owns only `proofs/lean/Round14.lean`,
`proofs/lean/round14/` and `tests/test_round14_lean.py`; `proofs/lean/lakefile.toml`
is not edited, so the checker builds `Contextual` and compiles with
`lake env lean Round14.lean`.

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every claim in this lane is a
kernel-checked Lean theorem over exact Boolean/integer/finite-list types; no
floating-point, numerical-scan or asymptotic evidence is used.

## 0. Objective and short answer

Provide a Mathlib-free Lean 4.37.1 core for Round-14 organizational-closure
lemmas keeping three closure notions separate:

1. **algebraic closure**: finite inflationary species-set closure operators on
   `Fin n → Bool`, with monotone/inflationary iteration, fixed-point
   characterization, cardinality bounds, finite stabilization and a generic
   strict-growth obstruction;
2. **dynamical realizability**: explicit finite models separating a realization
   predicate from algebraic fixed points in both directions (realized not
   closed, closed not realized, both consistent, predicates not equivalent);
3. **organizational closure / self-maintenance**: declared finite predicates
   `Persistent`, `Recovers` and `Maintains := Persistent ∧ Recovers`, logical
   implication/monotonicity theorems, absorbing/closed-set characterization,
   and a finite countermodel in which a persistent realized trajectory is not
   maintained under a declared perturbation.

Additional blocks formalize finite perturbation/repair reachability and
obstructions (region-preserving repair cannot change cells outside the declared
region; a repair obstruction when the damage cardinality exceeds the declared
region), translation/phase gauge equivariance of finite Boolean words,
reproduction/copying/heredity composition and multiplicity/non-viability
lemmas, and canonical local-table/ECA agreement for Rule 54.

The file contains **40 public theorem declarations** (the exact inventory
probed by `tests/test_round14_lean.py`), **27 private auxiliary theorems** and
**3 private definitions** (`allEqList`, `setEqBool_eq_true_iff`-supporting
helpers), all checked by the compiler and not part of the public claim
inventory.  No declaration uses `sorry` or `admit`; every public theorem
depends only on `propext`, `Classical.choice`, `Quot.sound` (or no axioms),
never on `sorryAx`.

## 1. Models and encodings (explicit)

* **Finite state universes.** `SpeciesSet n := Fin n → Bool`; `leSet S T` is
  pointwise implication `S i = true → T i = true`; `cardSet S` is
  `List.countP (fun i => S i) (List.finRange n)`.  All statements are exact
  finite Boolean/integer arithmetic on declared finite universes.  No
  infinite-state, asymptotic or unbounded claim is made.
* **Iteration.** `iterateMap F k x` is `Nat` recursion with
  `iterateMap F 0 x = x` and `iterateMap F (k+1) x = F (iterateMap F k x)`.
* **Closure operator.** `Inflationary Phi := ∀ S, leSet S (Phi S)` and
  `Monotone Phi := ∀ S T, leSet S T → leSet (Phi S) (Phi T)`.
* **Algebraic/realization finite model.** `algStep2 S` keeps every present
  species `S i` and adds species `1` whenever species `0` is present
  (`S i || (decide (i = 1) && S 0)`).  `algClosed2 S` is the exact Boolean
  equality `setEqBool (algStep2 S) S`; `realized2 S := S 0` is the declared
  realization predicate.  Concrete states use `fun i => decide (i = 0)`,
  `fun i => decide (i = 1)` and `fun _ => true`.
* **Self-maintenance.** For any type `α` and declared predicates
  `P : α → Bool`, `step pert : α → α`, `Persistent P step x :=
  ∀ t, P (iterateMap step t x) = true`; `Recovers P step pert x :=
  ∃ t, P (iterateMap step t (pert x)) = true`; `Maintains P step pert x :=
  Persistent P step x ∧ Recovers P step pert x`; `ClosedUnder step P :=
  ∀ x, P x = true → P (step x) = true`.
* **Maintenance countermodel.** State space `Fin 2`; `stateP s := decide
  (s = 0)`, `stateStep s := s`, `statePert s := if s = 0 then 1 else s`.
  State `0` has a persistent trajectory; perturbing `0` sends it to state `1`
  from which `stateP` is never recovered.
* **Reachability and repair.** `Reachable step x y := ∃ k,
  iterateMap step k x = y`.  A declared repairable region `A : SpeciesSet n`
  restricts a step map by `PreservesOutside A step := ∀ w i, A i = false →
  step w i = w i`.  `diffSet x y i := x i != y i` is the exact damage support.
  The key obstruction lemmas are that a region-preserving trajectory can only
  change cells inside `A`, and that `cardSet (diffSet x y) ≤ cardSet A` along
  any such trajectory; consequently any mismatch outside `A` or any damage
  cardinality strictly exceeding `cardSet A` blocks exact repair.
* **Translation/phase gauge.** `rotateWord s w i := w (i + s)` on cyclic
  Boolean words `Fin p → Bool` (`[NeZero p]`), with `Fin p` addition modulo
  `p`.  `rotateWord_comp`, `rotateWord_inv` and the equivariance
  `diffSet (rotateWord s x) (rotateWord s y) = rotateWord s (diffSet x y)` give
  gauge invariance of existence of a damaged site.
* **Reproduction/heredity.** A finite population is a `List (Nat × G)` of
  `(position, genotype)` individuals.  `OccursAt pop p g := (p, g) ∈ pop`;
  `SeparatedCopies pop g d` requires `p < q`, `p + d ≤ q` and `g` occurring at
  both positions; `duplicateAt pop p d g` prepends copies at `p` and `p + d`;
  `copyCount` is the exact number of entries with genotype `g` (`DecidableEq G`).
  `Hereditary mutate gens g h := iterateMap mutate gens g = h`;
  `ViableLineage V mutate g d := ∀ k ≤ d, V (iterateMap mutate k g) = true`.
* **ECA/local table.** `ecaBit R l c h := Nat.testBit R (4*l + 2*c + h)` uses
  the canonical rule convention; `ecaStep R` and `tableStep T` act on
  `Int → Bool`.  `rule54Table l c h := if c then (!l && !h) else (l || h)` is
  the declared Rule-54 table, checked exhaustively against `ecaBit 54` on all
  eight neighbourhoods.

## 2. Theorem inventory (exact count: 40 public)

**Finite closure, cardinality and growth (9):**
`iterateMap_monotone`, `closure_iterate_prefix`, `closure_iterate_step`,
`closure_fixed_iff_no_new`, `cardSet_le_universe`, `new_species_card_lt`,
`finite_closure_fixed`, `strict_growth_ge`, `no_strict_growth_under_cap`.

**Finite separation of algebraic closure and realization (6):**
`algStep2_inflationary`, `algStep2_monotone`, `realized_not_algClosed`,
`algClosed_not_realized`, `algClosed_and_realized_consistent`,
`algClosed_not_equivalent_realized`.

**Self-maintenance predicates and absorbing sets (7):**
`maintenance_requires_persistence`, `maintenance_requires_recovery`,
`closedUnder_implies_persistent`, `persistent_all_iff_closedUnder`,
`closedUnder_iff_iterate`, `maintains_mono`, `realized_not_maintains`.

**Perturbation/repair reachability and obstructions (5):**
`reachable_trans`, `reachable_iterate`, `preservesOutside_iterate`,
`repair_obstruction_outside_region`, `repair_obstruction_card_exceed`.

**Translation/phase gauge on finite words (4):**
`rotateWord_comp`, `rotateWord_inv`, `diffSet_rotateWord`,
`damage_free_rotate_invariant`.

**Reproduction, copying, heredity and non-viability (6):**
`duplicate_has_separated_copies`, `duplicate_copyCount_ge_two`,
`heredity_comp`, `heredity_injective_of_injective`, `viable_lineage_comp`,
`nonviable_obstruction`.

**Local-table/ECA soundness for Rule 54 (3):**
`rule54Table_matches_ecaBit`, `tableStep_agrees_ecaStep`,
`tableEvolve_agrees_eca`.

Private helper theorems (27, checked by the compiler, not public claims) supply
list-count monotonicity, finite round cardinality bounds, `iterateMap` fixed
point/additivity facts, pointwise equality extraction, Fin-addition lemmas,
rotation bijectivity, repair difference-subset/cardinality facts and the
`algClosed2` equivalence.  They appear as `private theorem` declarations and
are excluded from the public inventory parser.

## 3. Main formalized results and proof structure

### 3.1 Closure operators: iteration, fixed points, cardinality, growth

* `closure_iterate_prefix`: by induction on `k`, using inflationarity at each
  step, `S ≤ Phi^k(S)`.
* `closure_iterate_step`: immediate from inflationarity applied at
  `iterateMap Phi k S`.
* `closure_fixed_iff_no_new`: inflationarity implies that a fixed point has no
  `S i = false ∧ Phi S i = true` witness; conversely, absence of such a
  witness plus inflationarity forces pointwise equality by case analysis on
  `S i`.
* `cardSet_le_universe`: list-count bound `countP p l ≤ l.length` applied to
  `List.finRange n` and `List.length_finRange`.
* `new_species_card_lt`: a new witness `i < n` with `S i = false` and
  `Phi S i = true` gives a strict `List.countP` increase by the private
  witness-count lemma `countP_lt_of_le_of_witness`.
* `finite_closure_fixed`: an inflationary closure operator on an `n`-species
  universe reaches a fixed point by round `n`; if some round changes, exact
  cardinality grows strictly each round (`new_species_rounds_card_bound`,
  private) and exceeds `n` after `n + 1` rounds, contradicting
  `cardSet_le_universe`.
* `iterateMap_monotone`: monotone operator comparison propagates through
  iterates by induction on `k`.
* `strict_growth_ge` / `no_strict_growth_under_cap`: a strictly increasing
  natural rank satisfies `r 0 + k ≤ r k`; no finite cap `W` can bound such a
  rank for all rounds.

### 3.2 Algebraic closure versus dynamical realization

The concrete operator `algStep2` is proved inflationary and monotone (so it is
a genuine finite closure operator).  The realization predicate `realized2`
checks species `0`.

* `realized_not_algClosed`: `S = {0}` satisfies `realized2 S = true` but
  `algStep2 S = {0,1} ≠ S`, so `algClosed2 S = false`.
* `algClosed_not_realized`: `S = {1}` is an algebraic fixed point
  (`algStep2 S = S`) but `realized2 S = false`.
* `algClosed_and_realized_consistent`: `S = {0,1}` satisfies both, so the two
  predicates are not disjoint.
* `algClosed_not_equivalent_realized`: combining a separating witness with the
  universal equivalence assumption yields a Boolean contradiction.

These are exact finite models, not a statement that algebraic closure and
realization are semantically unrelated in every CA universe.

### 3.3 Self-maintenance, logical relations and absorbing sets

* `maintenance_requires_persistence` and `maintenance_requires_recovery` are
  the two projections of the declared conjunction.
* `closedUnder_implies_persistent`: induction on horizon `t` using closure at
  each step.
* `persistent_all_iff_closedUnder` and `closedUnder_iff_iterate`: two
  characterizations of absorbing/closed sets, proved from the one-step
  implication and the iterate induction.
* `maintains_mono`: if `P` implies `Q` pointwise, persistence and recovery for
  `P` imply persistence and recovery for `Q`.
* `realized_not_maintains`: in the explicit two-state model, the unperturbed
  trajectory from state `0` is persistent (indeed fixed), but the declared
  perturbation maps `0` to `1` from which no finite horizon recovers
  `stateP`; hence maintenance does not follow from persistence/realization
  alone.

### 3.4 Perturbation/repair reachability and obstruction

* `reachable_trans`: uses the private composition lemma
  `iterateMap_add : iterateMap F (a+b) x = iterateMap F b (iterateMap F a x)`.
* `reachable_iterate`: every finite iterate is reachable at its declared
  horizon `k`.
* `preservesOutside_iterate`: steps that fix cells outside `A` fix those cells
  at every iterate, by induction on `k`.
* `repair_obstruction_outside_region`: if `x` and `y` differ at a cell with
  `A i = false`, no finite sequence of region-preserving steps maps `x` to `y`.
* `repair_obstruction_card_exceed`: the private difference-subset lemma gives
  `cardSet (diffSet x y) ≤ cardSet A` along any region-preserving trajectory;
  if `cardSet A < cardSet (diffSet x y)`, exact repair is impossible.

### 3.5 Translation/phase gauge on finite cyclic words

* `rotateWord_comp`: rotations add modulo `p` (`fin_add_assoc`).
* `rotateWord_inv`: inverse rotation `-s` restores the word.
* `diffSet_rotateWord`: damage support is rotation-equivariant.
* `damage_free_rotate_invariant`: rotating both configurations by `s`
  preserves existence of a damaged site, using the private bijectivity
  lemmas `rotateWord_injective`/`rotateWord_surjective`.

### 3.6 Reproduction, copying, heredity and non-viability

* `duplicate_has_separated_copies`: `duplicateAt pop p d g` places copies at
  `p` and `p + d`; for `0 < d` these satisfy `p < p + d` and `p + d ≤ p + d`.
* `duplicate_copyCount_ge_two`: the two prepended matching entries give exact
  copy multiplicity at least two.
* `heredity_comp`: heredity over `d1` steps followed by `d2` steps equals
  heredity over `d1 + d2` steps, using `iterateMap_add`.
* `heredity_injective_of_injective`: an injective mutation map preserves
  lineage distinctions at every generation count by induction.
* `viable_lineage_comp` and `nonviable_obstruction`: viable lineages compose
  over consecutive depths; a non-viable state at declared depth `d` refutes the
  existence of a viable lineage of depth `d` from `g`.

### 3.7 Local-table/ECA soundness (Rule 54)

* `rule54Table_matches_ecaBit`: exhaustive case split over the eight Boolean
  neighbourhoods and `decide`.
* `tableStep_agrees_ecaStep`: entrywise matching with `ecaBit R` implies
  one-step global agreement for every `u : Int → Bool`.
* `tableEvolve_agrees_eca`: induction on declared horizon `t` gives trajectory
  agreement between the local-table evolution and the canonical ECA evolution.

## 4. Exact evidence and verification

* `cd proofs/lean && lake env lean Round14.lean` exits 0 with no errors.
* `python3 -m pytest -q tests/test_round14_lean.py` reports **3 passed**
  (build, no-Mathlib/no-sorry source check, theorem-inventory + `#print axioms`
  probe).  The test discovers exactly 40 public theorem names, probes every
  name with `#check @name`, and verifies every public theorem's `#print axioms`
  output contains no `sorryAx` and only allowed axioms
  (`propext`, `Classical.choice`, `Quot.sound`).
* No `sorry` or `admit` occurs outside module documentation comments; no
  Mathlib or Std import is present; `import Contextual` is the sole import.
* All proofs are exact Boolean/integer/list arithmetic; no numerical scan,
  tolerance sweep or floating point is used.

## 5. Limitations and scope boundaries

* The Lean core certifies only the declared finite definitions and formal
  statements.  It does not prove that a concrete CA spacetime realizes a
  self-maintaining organization, nor that the finite models match any specific
  ECA rule dynamics beyond entrywise local-table agreement.
* `algStep2`/`realized2` are deliberately small separation models; they prove
  non-implication of the declared predicates, not a universal separation of all
  algebraic and dynamical closure notions.
* Repair obstructions are stated for declared region-preserving step maps and
  exact Boolean damage support; no claim is made about stochastic repair,
  resource consumption, or physical energy.
* Reproduction/heredity results are finite-list and finite-generation
  composition lemmas; "copy", "offspring", "viable" and "hereditary" are
  operational declarations under the finite model, with no biological-agency
  or actual-life claim.
* Only Rule 54 is entrywise certified in this lane; the generic table-ECA
  theorem is conditional on entrywise matching and covers the infinite
  `Int`-indexed line, not finite rings or multi-state alphabets.
* The check is a kernel proof certificate; bounded finite scans in sibling
  lanes never establish unbounded/asymptotic claims and are not used here.

## 6. Next step

Use these theorems as the formal kernel for Stage-C reconciliation: check that
the operational predicates in `experiments/round14_*` match the declared Lean
definitions (especially `Maintains`, `PreservesOutside`, `SeparatedCopies`,
`ViableLineage`) and add only integration-level prose or manifest hooks if
needed; do not edit `lakefile.toml` in this lane.
