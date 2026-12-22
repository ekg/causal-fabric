# Round-13 lane A7 (`lean-refdom`) — Lean reference-free domains/morphisms/closure core

File: `proofs/lean/Round13.lean` (namespace `ContextualProofs.Round13`).
Checker: `tests/test_round13_lean.py`.
Dependency: `Contextual.lean` import only (Lean 4.37.1 core, no Mathlib, no
`sorry`, no `admit`).

Status labels: **proved**, **independently reproduced**, **numerically
supported**, **conjectural**, **refuted**.  Every claim recorded here is a
kernel-checked Lean theorem over exact Boolean/integer/finite-list types; no
floating-point, numerical-scan or asymptotic evidence is used.

## 0. Objective and short answer

Provide a Mathlib-free Lean 4.37.1 core for Round-13 reference-free lemmas:
finite-ring phase-domain segmentation and interface counts, phase-origin gauge
invariance, phase morphisms with exact integer charge `Q(A -> B) = φ_B - φ_A`,
composition/charge laws and closed-loop telescoping conservation, a finite
closure operator with an explicit fixed-point bound and a bounded-width growth
obstruction, charge-preserving rewrite-grammar soundness, local-table/ECA
horizon agreement, a constructive separation between reference-biased defect
support and domain-interface count, and a finite non-identifiability witness.

The file contains **35 public theorem declarations** (the exact inventory
probed by `tests/test_round13_lean.py`) plus **8 private auxiliary theorems**
and one private helper definition (`SupportedUpTo`), all checked by the
compiler and not part of the public claim inventory.  No declaration uses
`sorry` or `admit`; every public theorem uses only `propext`,
`Classical.choice`, `Quot.sound` (or no axioms), never `sorryAx`.

Main formalized results:

1. **Finite-ring segmentation, interfaces and gauge.** On a declared ring of
   length `n` with integer phase labels `c : Nat → Int`, an interface is an
   edge `i -> (i+1) mod n` whose two phase labels differ
   (`isInterface`), counted by `interfaceCount`; `defectCount n c φ` counts
   sites whose label differs from a reference phase `φ`.  A global phase-origin
   change `shiftPhase s c i = c i + s` preserves every interface
   (`isInterface_shiftPhase`), leaves `interfaceCount` invariant
   (`interfaceCount_shiftPhase`), and leaves `defectCount` invariant when the
   reference phase is shifted by the same `s` (`defectCount_shiftPhase`).
   `interfaceCount n c ≤ n` (`interfaceCount_le_length`) and cyclically
   rotating a two-block decomposition of the domain list preserves the number
   of segments (`segmentList_length_rotate`).
2. **Charge algebra and closed-loop conservation.** `sumInt` is the exact
   integer list sum.  Cyclically rotating a split `xs ++ ys` of an interface
   charge list preserves the total charge (`chargeSum_rotate`).  The cyclic
   consecutive differences `cycLinks` of any nonempty segment-phase list sum to
   zero (`cycLinks_sum_zero`), and the linear links `chainLinks` telescope from
   `a` to `b` (`chainLinks_telescope`), so a closed chain telescopes to zero
   (`closedChain_charge_zero`).  For endpoint morphisms `PhaseMorph` with
   `morphCharge m = m.dst - m.src`, identity has charge `0`
   (`morphCharge_id`), composition adds charge
   (`morphCharge_comp`), simultaneous endpoint phase shift preserves charge
   (`morphCharge_phaseShift`), composition is associative
   (`morphComp_assoc`), and the identity is a left and right unit
   (`morphComp_id_left`, `morphComp_id_right`).
3. **Finite closure operator and growth obstruction.** `countTrue n x` counts
   true entries among `0, ..., n-1`; it is congruence-invariant
   (`countTrue_congr`), bounded by `n` (`countTrue_le_length`), monotone under
   pointwise implication (`countTrue_mono`), and strictly increases under a
   strict pointwise inclusion with a witness (`countTrue_strict_of_witness`).
   `iterateMap` is `k`-fold iteration, monotone when the step map is monotone
   (`iterateMap_monotone`).  For any inflationary map (monotonicity is included
   as a hypothesis in `closure_iterate_fixed`) that preserves configurations
   supported in `[0, n)`, iteration stabilises by step `n`:
   `F (iterateMap F n x) = iterateMap F n x` (`closure_iterate_fixed`).
   Strictly increasing natural rank satisfies `r 0 + k ≤ r k`
   (`strict_growth_ge`), so a strictly growing rank cannot stay below any
   finite cap `W` forever (`no_strict_growth_under_cap`), a finite
   pigeonhole/closure obstruction.
4. **Rewrite grammar and local-table soundness.** For a declared finite list of
   rewrite rules on symbol lists, total symbol charge is additive over
   concatenation (`listCharge_append`).  If every rule is charge-balanced then
   one context rewrite step preserves charge (`rewriteStep_preserves_charge`),
   every finite reflexive-transitive rewrite chain preserves charge
   (`rewriteStar_preserves_charge`), and every trajectory whose steps are
   declared charge-balanced rewrites preserves charge at every horizon
   (`rewriteHorizon_preserves_charge`).  A declared 8-entry Rule-102 local
   table `(l,c,h) ↦ c XOR h` matches the canonical ECA bit convention
   (`rule102Table_matches_ecaBit`); entrywise table agreement with `ecaBit R`
   gives one-step agreement (`tableStep_agrees_ecaStep`), horizon agreement for
   all `t` (`tableEvolve_agrees_eca`), and the concrete Rule-102 trajectory
   agreement (`rule102Evolve_agrees_eca`).
5. **Reference-biased defect versus domain interface.** The two-domain
   configuration `twoDomain a` on a ring of length `a + b` (phase `0` on
   `0..a-1`, phase `6` on `a..a+b-1`) has reference-relative defect count
   exactly `b` (`defectCount_twoDomain`) and exactly `2` interface edges
   (`interfaceCount_twoDomain`) when `a > 0` and `b > 0`.  Consequently for
   every `b > 0` there is a configuration with defect count `b` and interface
   count `2` (`defect_grows_interface_bounded`): reference-biased defect
   support grows with domain size while the reference-free interface boundary
   stays bounded.
6. **Gauge non-identifiability witness.** The finite descriptor
   `segmentObservation` records segment count, nonzero cyclic-link count and
   the cyclic link-charge list.  The distinct segment lists `[0, 6]` and
   `[5, 11]` have identical observations (`phaseOrigin_not_identifiable`),
   because they differ only by a global phase-origin shift; absolute phase
   origin is not identifiable from this finite descriptor.

## 1. Models and encodings (explicit)

* **ECA convention.** `ecaBit R l c h = Nat.testBit R (4*l + 2*c + h)` with
  Boolean bits encoded as `0`/`1` integers; `ecaStep R u i =
  ecaBit R (u (i + (-1))) (u i) (u (i + 1))` on the infinite `Int`-indexed
  line.  The finite ring lemmas do not use `ecaStep`; they use explicit
  `Nat`-indexed rings with labels `Nat → Int`.
* **Finite ring / phase labels.** `interfaceCount n c` and `defectCount n c φ`
  count over `List.range n`, i.e. exactly indices `0, ..., n-1`; ring
  neighbour wrap-around is `(i + 1) % n`.  No assertion is made for `n = 0`
  beyond the vacuous list count; the two-domain theorem assumes `a > 0`,
  `b > 0`.
* **Phase shift.** `shiftPhase s c i = c i + s` is an integer phase-origin
  gauge, not a spatial translation.  Spatial translation is represented only
  at the level of cyclic rotations of declared segment/charge lists
  (`segmentList_length_rotate`, `chargeSum_rotate`).
* **Morphisms and charge.** `PhaseMorph` has fields `src dst : Int`;
  composition `m1.comp m2 h` requires `h : m1.dst = m2.src` and records
  `(m1.src, m2.dst)`; charge is exact integer `dst - src`, not modular
  arithmetic.  Closed-loop conservation is stated as equality of first/last
  endpoints in a list; modular charge reduces to `mod p` outside this core.
* **Closure universe.** Configurations are `Nat → Bool` supported in
  `[0, n)` (`SupportedUpTo n x := ∀ i, x i = true → i < n`).  `iterateMap F k`
  is `Nat` recursion; `countTrue n` is a finite count on the first `n` indices.
  `closure_iterate_fixed` includes the monotonicity hypothesis `_hmono` as
  part of the closure-operator signature; the proof only needs inflationarity,
  support preservation and finite counting, and separate monotonicity of
  iterates is `iterateMap_monotone`.
* **Rewrite grammar.** `RewriteRule Sym` is a pair of finite lists `lhs rhs`;
  `RewriteStep rules xs ys` is context replacement (`xs = pre ++ r.lhs ++ suf`
  and `ys = pre ++ r.rhs ++ suf`) for a rule `r ∈ rules`; charge is exact
  integer list sum.  No canonical reduction order or confluence claim is made.
* **Local tables.** `LocalTable := Bool → Bool → Bool → Bool`; `tableStep T` is
  the radius-one global map on an `Int`-indexed line; `rule102Table` is the
  declared 8-entry table `(l,c,h) ↦ c XOR h`.
* **Two-domain reference.** `twoDomain a i = if i < a then 0 else 6` on the
  ring `a + b`; the reference phase is `0`.  `6` is an arbitrary declared
  nonzero second phase; no claim about ether velocities or CA dynamics is
  made by this static counting lemma.
* **Segment observation.** `cycLinks` lists cyclic consecutive differences of
  a nonempty phase list including the closing edge; `segmentObservation`
  records `(length, nonzero-link-count, link-list)`.

## 2. Theorem inventory (exact count: 35 public)

Finite-ring segmentation/interface/gauge (5):
`isInterface_shiftPhase`, `interfaceCount_shiftPhase`,
`interfaceCount_le_length`, `defectCount_shiftPhase`,
`segmentList_length_rotate`.

Charge algebra and morphisms (10):
`chargeSum_rotate`, `cycLinks_sum_zero`, `morphCharge_id`,
`morphCharge_comp`, `morphCharge_phaseShift`, `morphComp_assoc`,
`morphComp_id_left`, `morphComp_id_right`, `chainLinks_telescope`,
`closedChain_charge_zero`.

Finite closure operator and growth obstruction (8):
`countTrue_congr`, `countTrue_le_length`, `countTrue_mono`,
`countTrue_strict_of_witness`, `iterateMap_monotone`, `closure_iterate_fixed`,
`strict_growth_ge`, `no_strict_growth_under_cap`.

Rewrite soundness and local-table/ECA agreement (8):
`listCharge_append`, `rewriteStep_preserves_charge`,
`rewriteStar_preserves_charge`, `rewriteHorizon_preserves_charge`,
`rule102Table_matches_ecaBit`, `tableStep_agrees_ecaStep`,
`tableEvolve_agrees_eca`, `rule102Evolve_agrees_eca`.

Reference-biased defect versus domain interface (3):
`defectCount_twoDomain`, `interfaceCount_twoDomain`,
`defect_grows_interface_bounded`.

Gauge non-identifiability (1):
`phaseOrigin_not_identifiable`.

The 8 private compiler-checked helpers are:
`sumInt_append`, `sumInt_cycLinksAux`, `iterateMap_supported`,
`closure_step_count_lt`, `iterate_closed_or_count_ge`, `countP_range_ge`,
`countP_range_single`, `countP_range_two`, plus the private helper definition
`SupportedUpTo`.  They are not public claims and are not probed by name; the
compiler checks their proofs for `sorryAx` freedom.  The exact public list is
discovered by `tests/test_round13_lean.py`, which asserts the exact count
`35`, probes every public theorem with `#check @name`, and verifies that all
public theorems use only `propext`, `Classical.choice`, and `Quot.sound` (or
no axioms), never `sorryAx`.

## 3. Exact evidence and reproduction

From the repository root:

```sh
cd proofs/lean && lake build Contextual && lake env lean Round13.lean
cd ../.. && python3 -m pytest -q tests/test_round13_lean.py
```

Current verification (this worktree):

* `lake env lean Round13.lean` exits `0` with no errors and no warnings.
* `python3 -m pytest -q tests/test_round13_lean.py` reports `3 passed`.
* The probe reports all 35 public theorem names via `#check` and `#print
  axioms`; no output contains `sorryAx`; all axiom reports are within
  `{propext, Classical.choice, Quot.sound}`.

No floating-point or numerical evidence is used anywhere in this lane.

## 4. Scope caveats and strongest objections

* **Static finite-ring counting, not CA spacetime dynamics.**  The interface
  and defect counts are defined on arbitrary declared phase-label functions on
  a finite ring; no theorem asserts that a segmentation arises from an actual
  ECA orbit, that interfaces move at a declared velocity, or that a phase
  boundary is dynamically stable.  The two-domain separation is a static
  constructive instance, not a Rule-110 ether witness.
* **Phase labels are exact integers, not modular residues.**  Closed-loop
  charge conservation is equality of integer endpoint differences; reduction
  modulo a declared period `p` and charge equivalence classes `Z/pZ` are not
  formalized.  The period-14 Rule-110 example of the brief is not encoded here.
* **`closure_iterate_fixed` is inflationarity plus finiteness.**  The
  monotonicity hypothesis is present in the closure-operator signature but the
  fixed-point bound proof does not use it (it only uses inflationarity, support
  preservation and strict finite count growth); monotonicity of iterates is
  proved separately by `iterateMap_monotone`.  The theorem gives a bound `n`
  in the declared window size, not a tighter rank/width bound and not a
  statement about arbitrary infinite ambient sets.
* **Growth obstruction is rank-sequence generic.**  `no_strict_growth_under_cap`
  is a finite pigeonhole statement about any strictly increasing sequence
  `r : Nat → Nat`; it does not by itself construct a closure chemistry
  hierarchy or prove that some CA vocabulary actually grows strictly at every
  round.  Instantiation to concrete chemistry lanes remains separate.
* **Rewrite soundness is purely syntactic over declared tables.**  The theorem
  assumes every rule is charge-balanced (`hbal`); it does not discover rules
  from CA dynamics, prove that the declared grammar is complete for any rule,
  or address confluence, termination, or overlapping rewrites.
* **Local-table agreement covers only declared Rule-102 and generic matching
  tables.**  `rule102Table_matches_ecaBit` is an exhaustive 8-entry kernel
  check for Rule 102; `tableStep_agrees_ecaStep`/`tableEvolve_agrees_eca` are
  conditional on entrywise agreement with `ecaBit R` and use the infinite
  `Int` line, not a finite ring or a multi-state/multi-radius CA.  No other ECA
  rule table is certified here.
* **Two-domain separation does not claim unboundedness for every reference.**
  `defect_grows_interface_bounded` constructs, for each `b > 0`, a ring of
  length `1 + b` where defect count relative to phase `0` is `b` and interface
  count is `2`.  It is a constructive static witness family, not a universal
  statement that every reference-biased detector fails or that interfaces are
  always asymptotically smaller.
* **Non-identifiability witness is a finite concrete instance.**  The evidence
  for `phaseOrigin_not_identifiable` is an exhaustive `decide` check on two
  concrete two-element segment lists; it does not classify all possible
  alternative segmentations or prove global nilpotence of observations.
* **No physical, continuum, quantum, agency or biological claims.**  The core
  is exact finite combinatorics/algebra for the reference-free formalism; no
  emergent-particle discovery, physical velocity, completed theory or
  biological-boundary claim is made.

## 5. Relation to prior rounds and next step

This lane reuses the Round-10/11 Mathlib-free Lean conventions (direct compile
via `lake env lean`, theorem discovery by source scan, `#check`/`#print axioms`
probe, no Lake target edit) and the canonical ECA bit convention.  The
interface/defect counting lemmas are the finite-ring combinatorial part of the
Round-13 reference-free formalism; the morphism charge algebra and closed-loop
telescoping formalize the phase-displacement charge bookkeeping; the closure
fixed-point/growth-obstruction theorems and rewrite/table agreement supply
kernel-checked cores for the closure-chemistry and domain-simulator lanes.

Recommended next step for integration: add a `Round13` Lake target once the
coordinator approves, and instantiate the generic morphism/rewrite/table
theorems with the merged Stage-A Rule-110 ether/phase-interface witnesses and
Stage-B domain-aware simulator certificates (including the period-14 modular
charge example).
