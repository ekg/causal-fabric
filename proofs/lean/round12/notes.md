# Round-12 lane A4 (`lean-closure`) — Lean closure iteration, canonicalization and obstruction core

File: `proofs/lean/Round12.lean` (namespace `ContextualProofs.Round12`).
Checker: `tests/test_round12_lean.py`.
Dependency: `Contextual.lean` import only (Lean 4.37.1 core, no Mathlib, no
`sorry`, no `admit`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every claim recorded here is a
kernel-checked Lean theorem over exact Boolean/integer/rational types; no
floating-point, SVD, numerical-scan or asymptotic evidence is used.

## 0. Objective and short answer

Provide a Mathlib-free Lean 4.37.1 core for Round-12 closure/iteration/
obstruction lemmas.  The file declares **33 public theorems** (the exact
inventory probed by `tests/test_round12_lean.py`) plus **19 private auxiliary
lemmas** checked by the compiler and not counted as public claims.  No
declaration uses `sorry` or `admit`; every public theorem depends only on
`propext`, `Classical.choice`, `Quot.sound` (or on no axioms), never
`sorryAx`.

Main formalized results:

1. **Finite species-universe closure operator.**  On the finite species
   universe `Fin n → Bool`, an inflationary `Phi` satisfies `S ⊆ Phi^k S` for
   every round (`closure_iterate_prefix`), consecutive rounds grow monotonically
   (`closure_iterate_step`), and pointwise operator domination propagates
   through iterates when the target operator is monotone
   (`closure_iterate_operator_monotone`).  An inflationary operator is at a
   fixed point exactly when it adds no genuinely new species
   (`closure_no_new_iff_fixed`); a non-fixed round strictly increases species
   count (`new_species_card_lt`), cardinality is bounded by the universe size
   `n` (`cardSet_le_universe`), so a chain that changes in every round `j < m`
   satisfies `card(S) + m ≤ card(Phi^m S)` (`new_species_rounds_card_bound`),
   `m ≤ n` (`new_species_rounds_le`), and iteration by round `n` is a fixed
   point (`finite_closure_fixed`).  This is an exact finite closure theorem,
   not an unbounded-hierarchy claim.
2. **Canonicalization invariance and deterministic finite word code.**  The
   exact binary code `phaseCode` is injective on cyclic words `Fin p → Bool`
   (`phaseCode_injective`).  Cyclic rotations `rotatePhase` form a group action
   (`rotatePhase_zero`, `rotatePhase_comp`, `rotatePhase_inv`) and the declared
   canonical word is the code-minimal rotation (`canonicalWord_mem_orbit`,
   `canonicalWord_min`), hence is invariant under every rotation
   (`canonicalWord_rot_invariant`).
3. **Growth obstruction under a finite width cap.**  Strictly increasing
   natural widths satisfy `r 0 + k ≤ r k` (`strict_growth_ge`), cannot stay
   below any finite cap `W` (`no_strict_growth_under_cap`,
   `growth_escapes_width_cap`), and any iterated strictly increasing width
   step escapes every declared cap (`width_iterate_escapes_cap`).  This is a
   finite-cap obstruction theorem, not an asymptotic growth proof for a CA.
4. **Local-table/ECA and simulator soundness.**  Under the canonical ECA bit
   convention, the declared total Rule-110 table equals `ecaBit 110` on all
   eight neighbourhoods (`rule110Table_matches_ecaBit`); any entrywise-matching
   total local table induces the same one-step global map as `ecaStep R`
   (`tableStep_agrees_ecaStep`), and by induction agrees at every horizon
   (`tableEvolve_agrees_eca`, and concretely `rule110Evolve_agrees_eca`).
   Generic simulator refinement follows from observation-step commutation
   (`run_commute`).
5. **Collision-table conservation composition and provenance.**  List weight is
   additive over concatenation (`listWeight_append`).  If every table entry is
   pairwise weight-balanced then every context collision step preserves total
   list weight (`collisionStep_preserves_weight`), every finite chain does
   (`collisionStar_preserves_weight`), and every horizon trajectory does
   (`collisionHorizon_preserves_weight`).  The declared 16-entry table is
   kernel-checked weight-conserving (`collisionTable_conserves_weight`) with a
   matched negative control for raw particle count
   (`collisionTable_not_count_conserved`, witness `x + x → z`).  The base-`B`
   provenance key encoding `(round, collision index, output index)` is
   injective on declared bounded components (`provenanceKey_injective`).

## 1. Models and encodings (explicit)

* **Finite species closure.**  `SpeciesSet n := Fin n → Bool`;
  `leSet S T := ∀ i, S i = true → T i = true`;
  `cardSet S := List.countP (fun i => S i) (List.finRange n)`;
  `Inflationary Phi := ∀ S, leSet S (Phi S)`;
  `Monotone Phi := ∀ S T, leSet S T → leSet (Phi S) (Phi T)`.
  `iterateMap F k` is `k`-fold iteration.  No particular `Phi` is imposed: the
  closure theorems are generic over any inflationary/monotone operator on the
  declared finite universe, with concrete `Phi` construction left to the
  Round-12 closure lanes.
* **Cyclic words and canonicalization.**  For `p > 0` (`[NeZero p]`), a cyclic
  phase word is `Fin p → Bool`; `rotatePhase s w i = w (i + s)` with `Fin p`
  addition modulo `p`.  `phaseCode` is the little-endian exact binary code
  defined by `phaseCode 0 = 0` and
  `phaseCode (p+1) w = bit(w 0) + 2 * phaseCode (tail w)`.  The rotation orbit
  is the finite list `orbitWords p w := (List.finRange p).map (rotatePhase · w)`;
  `IsCodeMin w c` says `c` is in the orbit and minimizes `phaseCode` over it.
  `canonicalWord` uses `Classical.choose` on the proved existence of an orbit
  minimum.
* **Growth obstruction.**  `r : Nat → Nat` is an abstract sequence of declared
  widths/ranks; strict growth is `∀ k, r k < r (k+1)`.  `width_iterate_escapes_cap`
  instantiates `r` as iteration of a strict width step `step`.  No CA rule is
  encoded in this section; the escape witness is a round index `m` with
  `W < r m`.
* **ECA and local tables.**  `ecaBit R l c h = Nat.testBit R (4*l + 2*c + h)`
  with `Bool`-encoded bits and the brief's canonical convention;
  `ecaStep R u i = ecaBit R (u (i-1)) (u i) (u (i+1))` on the infinite
  `Int`-indexed line.  A total local table is
  `T : Bool → Bool → Bool → Bool`; `tableStep T` is the corresponding global
  map.  `rule110Table l c h = (c ^^ h) || (c && !l)` is declared explicitly.
* **Collision table and weights.**  `Species := {x, y, z, w}` with exact
  integer weights `(1, 1, 2, 0)`; `collisionTable : Species → Species → List
  Species` is the declared total symmetric 16-entry table in the source;
  `listWeight wt` sums exact `Int` weights.  `CollisionStep table xs ys`
  replaces one declared pair `[a,b]` inside `pre ++ [a,b] ++ suf` by
  `table a b`; `CollisionStar` is its reflexive-transitive closure.
  `provenanceKey B round idx out := (round * B + idx) * B + out`.
* **Provenance and IDs.**  `phaseCode` acts as a deterministic ID on fixed
  cyclic word length `p`; `provenanceKey` is a deterministic base-`B` triple
  key.  No hash collision resistance beyond exact injectivity on the declared
  bounded finite encoding is claimed.

## 2. Theorem inventory (exact count: 33 public)

Finite closure operator (9):
`closure_iterate_prefix`, `closure_iterate_step`,
`closure_iterate_operator_monotone`, `closure_no_new_iff_fixed`,
`cardSet_le_universe`, `new_species_card_lt`,
`new_species_rounds_card_bound`, `new_species_rounds_le`,
`finite_closure_fixed`.

Cyclic canonicalization and deterministic code (8):
`phaseCode_injective`, `rotatePhase_zero`, `rotatePhase_comp`,
`rotatePhase_inv`, `mem_orbitWords_self`, `canonicalWord_mem_orbit`,
`canonicalWord_min`, `canonicalWord_rot_invariant`.

Strict width growth obstruction (4):
`strict_growth_ge`, `no_strict_growth_under_cap`,
`growth_escapes_width_cap`, `width_iterate_escapes_cap`.

Local-table/ECA and simulator soundness (5):
`rule110Table_matches_ecaBit`, `tableStep_agrees_ecaStep`,
`tableEvolve_agrees_eca`, `rule110Evolve_agrees_eca`, `run_commute`.

Collision conservation and provenance (7):
`listWeight_append`, `collisionTable_conserves_weight`,
`collisionTable_not_count_conserved`, `collisionStep_preserves_weight`,
`collisionStar_preserves_weight`, `collisionHorizon_preserves_weight`,
`provenanceKey_injective`.

The 19 private compiler-checked helpers are:
`countP_le_length`, `countP_mono`, `countP_lt_of_le_of_witness`,
`leSet_refl`, `leSet_trans`, `iterateMap_eq_of_fixed`,
`iterateMap_fixed_of_fixed_below`, `fin_add_comm`, `fin_add_assoc`,
`fin_neg_zero`, `fin_add_neg_self`, `fin_neg_add_self`,
`mem_orbitWords_iff`, `orbitWords_rot_mem_iff`, `exists_min_on_list`,
`exists_codeMin`, `listWeight_pair`, `provenance_mod_out`,
`provenance_keydiv_mod_idx`.  They are not public claims and are not probed by
name; the compiler checks their proofs for `sorryAx` freedom.

The exact public list is discovered by `tests/test_round12_lean.py`; the test
asserts the exact count `33`, probes every public theorem with `#check @name`,
and verifies that all public theorems use only `propext`, `Classical.choice`,
and `Quot.sound` (or no axioms), never `sorryAx`.

## 3. Exact evidence and reproduction

From the repository root:

```sh
cd proofs/lean && lake build Contextual && lake env lean Round12.lean
cd ../.. && python3 -m pytest -q tests/test_round12_lean.py
```

Current verification (this worktree):

* `lake env lean Round12.lean` exits `0` with no errors and no warnings.
* `python3 -m pytest -q tests/test_round12_lean.py` reports `3 passed`.
* The probe reports all 33 public theorem names via `#check` and `#print
  axioms`; no output contains `sorryAx`; all axioms are within
  `{propext, Classical.choice, Quot.sound}`.  Five public theorems depend on
  no axioms (`closure_iterate_prefix`, `closure_iterate_step`, `run_commute`,
  `collisionTable_conserves_weight`, `collisionTable_not_count_conserved`);
  `provenanceKey_injective` depends on `propext` only.

No floating-point or numerical evidence is used anywhere in this lane.

## 4. Scope caveats and strongest objections

* **Generic closure operator is not a discovered CA chemistry.**
  `finite_closure_fixed` and `new_species_rounds_le` apply to any inflationary
  map on `Fin n → Bool`; they do not construct the Round-12 `Phi` of a CA,
  prove that a concrete species language is closed, or assert strong/weak
  closure for Rule 110.  Conversely, a concrete closure lane with more than `n`
  rounds can only do so by leaving the declared finite universe or by being
  non-inflationary (dropping species).
* **The fixed-point bound `n` is universe-size-dependent.**  It is a finite
  species-cardinality bound, not a tight or rule-specific bound; in particular
  `finite_closure_fixed` does not say the fixed point is reached strictly
  before `n`.  Monotonicity of `Phi` is not needed for the fixed-point proof
  and is only used in the separate operator-comparison theorem.
* **Canonicalization is rotation-minimal code, not lexicographic minimal
  rotation or a hash.**  `phaseCode` is an exact binary code, injective on
  fixed-length cyclic words, so its minimum is a deterministic total-order
  choice over the finite rotation orbit.  No claim is made about collision
  resistance, canonical form across *different* lengths/backgrounds/rules, or
  reflection symmetry (Rule 110 is not reflection-symmetric; the model only
  uses cyclic rotations).
* **The growth obstruction is conditional on strict growth.**  `strict_growth_ge
  / no_strict_growth_under_cap / growth_escapes_width_cap` assume
  `∀ k, r k < r (k+1)`; they do not prove that any particular closure process
  has strictly increasing width.  Bounded scans of finite rounds never
  establish unbounded growth; this theorem only proves escape from a *declared
  finite cap* `W` for a sequence already assumed strictly increasing.  No
  unbounded-hierarchy theorem for a CA is claimed.
* **Rule-110 table soundness is a finite entrywise check plus generic
  induction.**  `rule110Table_matches_ecaBit` is an exhaustive eight-entry
  kernel check; `tableStep_agrees_ecaStep` and `tableEvolve_agrees_eca` are
  generic conditional lemmas over the infinite line.  They do not prove that
  the table is derived from any empirical collision search, nor do they cover
  ring boundaries, multi-state alphabets, radius greater than one, or
  unresolved Rule-110 multi-body collisions.  `run_commute` is a generic
  observation commutation lemma, not a correctness proof of a concrete
  collision automaton.
* **Collision conservation is syntactic/table-relative.**  `collisionTable` is
  a declared finite symmetric table with integer weights, not a table
  discovered from a CA.  `collisionTable_conserves_weight` is a kernel-checked
  16-entry finite check; the composition theorems are conditional on pairwise
  weight balance and cover only context-pair replacement.  No microscopic
  bridge to a CA conservation law, no global charge classification, and no
  claim that raw particle number is conserved are made; the matched negative
  control records that species count is *not* conserved.
* **No physical/continuum claims.**  No claim of quantum mechanics, special
  relativity, a completed physical theory, physical constants, agency or
  biological boundaries is made anywhere in this file.

## 5. Relation to prior rounds and next step

This lane follows the Round-11/13 Mathlib-free Lean conventions (import
`Contextual` only, direct compile via `lake env lean`, theorem discovery by
source scan, `#check`/`#print axioms` probe, no Lake target edit in the lane).
The finite closure operator and cardinality-stabilization section complements
Round-11's finite support/particle core and supplies a kernel-checked finite
closure bound for Round-12 closure-formalism lanes.  The canonicalization
section realizes rotation/phase-invariant canonical representatives for the
Round-12 species canonicalization convention.  The growth obstruction section
formalizes the finite-cap obstruction for strictly growing composite widths.
The table/ECA and collision-weight sections supply generic soundness lemmas
that can be instantiated once a concrete Round-12 collision table is certified.

Recommended next step for integration: add a `Round12` Lake target once the
coordinator approves, and instantiate `canonicalWord` / `run_commute` and
`collisionStep_preserves_weight` with the concrete Round-12 closure-iteration
data (species alphabet, discovered table, provenance graph) so the abstract
finite closure and conservation composition lemmas connect to measured rounds.
