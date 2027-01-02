# CausalFabric — Operational Correspondence Record

*Current scope: all 25 modules through Wave 11, including `Bridge.lean` and `Wave7Formal.lean` through `Wave11Formal.lean`.*

The Wave-6 update read `DIRECTION.md`, the program charter and orientation,
`wave6/WAVE6_BRIEF.md`, every current Lean module, the verifier, and these
records. The detailed Wave-2 lab mappings below are retained from the original
correspondence review; no lab was rerun or JSON extracted in this stage.
See `notes/computation_as_spacetime/wave6/W6-I_formal_bridge.md` for orientation,
proof statements, the configuration-carrier obstruction, and commands.

Actual declaration names differ from file names: `Config.lean` defines
`CausalFabric.Fabric`, and `Resources.lean` defines `CausalFabric.LocalSystem`.
References to `Config.Fabric` / `Resources.LocalSystem` below are file-qualified
shorthand, not Lean namespaces.

**Evidence labels in this record.**

- **[L]** Lean-kernel-checked declaration in the named module.
- **[W]** Explicit finite witness inside Lean (checked by `decide`, `simp`, or
  a small proof in the module).
- **[E]** Executable laboratory artifact or note witness *outside* Lean; it is
  cited for operational correspondence, not mechanically extracted from Lean.
- **[N]** Informal note/prose statement only; not formalized.

**Current verification.** `TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json`.
The temporary and report directories are local to the worktree; see README setup.
Provenance caveat (post-audit, item 10): the preserved Wave-11 report
`experiments/computation_as_spacetime/wave11/W11_H_lean/cf_verify_w11.json`
(SHA-256 `cd2db05c406fb737c373129a2253394a148c2ade11318a8a1121628f5be11797`,
unchanged) embeds absolute compile-command/warning paths rooted at the W11-H
generation worktree `pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0`;
this is generation provenance only. An independent post-audit full-verifier
rerun in the integrated worktree (`VERIFICATION_WAVE11.md` §5) passed with
`passed=true`, `failures=[]`, 25/25 modules, 2411 audited constants, 1404
theorem constants, 1097/1097 public-theorem probes, 0 violations, allowed
axioms only `propext`, `Classical.choice`, `Quot.sound` (stable fields
identical; only `generated_utc` and compile-root provenance differ).

At `2027-01-02T16:06:06Z`: **PASS**, exit 0; 25/25 modules compile, 2411 constants audited (1404 theorem constants), 1097/1097 public-theorem axiom probes. Zero forbidden/advisory token hits, compile errors, proof-hole warnings, missing imports, dependency cycles, or axiom violations. Allowed axioms: `propext`, `Classical.choice`, `Quot.sound`.

Historical Wave-2 gate: 7 modules, 557 constants, 316 theorems, 218/218 probes,
zero violations (2027-01-01T23:32:57Z). That snapshot is superseded for current
coverage. The full current module inventory is in `README.md` and §11 below.

**Reading guide.** This document maps each module's load-bearing definitions and
theorems to (i) its operational definition/model, (ii) an executable lab
artifact or finite witness where one exists, (iii) assumptions/scope, (iv) a
nonvacuity witness, and (v) correspondence gaps. "Nonvacuity" means the
hypotheses are demonstrably satisfiable; where the witness is not inside Lean,
that is stated explicitly. No novelty claim is made for standard order-theoretic
or pigeonhole facts.

---

## 0. Cross-module correspondence gaps (read first)

1. **The graded Boolean specialization now has carrier bridges.**
   `Bridge.lean` constructs `toObserverFabric` (ancestry order),
   `toConstraintFamily` (local rules), `toCausalPresentation` (same parents),
   and `downsetConfStruct` (faithful rooted downsets). The hereditary
   `toConfigFabric` envelope is deliberately lossy: every subset is admitted
   and forcing becomes equality. `closedConfigFabric` gives exactly the
   downsets when all events are sources; a theorem proves this hypothesis
   necessary. This is not an equivalence of arbitrary conflict/labelled event
   structures and deterministic Boolean systems. [L]
2. **Heredity collapses global forcing.** In `Config.Fabric`, nonempty +
   downward-closed configs put `∅` in the family (`empty_mem`), and every
   occurring event has an admissible singleton (`singleton_mem_of_occurs`);
   therefore global forcing between occurring events is equality
   (`forcing_eq_of_occurs`). Non-trivial global forcing can hold only for
   non-occurring events (or non-hereditary families). The laboratory's
   non-hereditary disjunctive witness is deliberately outside this Lean
   carrier (`lab_core.py`, "Heredity boundary").
3. **Local/disjunctive causation is annotation, not derived order.** In
   `Config.lean`, `disjunctiveLocalDep` is an externally supplied predicate on
   configurations. It is not derived from configs, and the lab's
   `necessity_clauses` is not formalized there. Later `InfluenceConfig` and
   `ConflictStructures` do formalize derived configuration-local orders on
   separate non-hereditary carriers.
4. **Generativity is not the full T1 predicate.** `Generativity.lean` proves
   finite-state pigeonhole/periodicity and a cardinality obstruction for
   *designated* reflective chains. It does **not** formalize T1's operational
   type equivalence, intervention-sensitive strict constructional extension
   (`⊏`), constructional generativity (`CG`), unbounded accumulation (`UA`),
   self-reproduction (`SR`), the W0–W7 separation table, or observer-relative
   open-ended development. The reflective `model` and `fresh` maps are
   supplied by the structure, not derived from local rules or operational
   novelty.
5. **The old Boolean frontier had a vacuity limitation, now corrected.**
   `boundary_card_lower` asks one Boolean output to distinguish `2^n`
   scenarios; `single_output_injective_bits_le_one` proves that this forces
   `n ≤ 1`. The result was correct but could not support multi-bit claims.
   `boundary_card_lower_multi` uses finite output vectors, and
   `ResourceWitnesses.twoCopy_frontier_witness` checks every hypothesis at
   `n = 2` and equality in the boundary bound. This is a concrete
   `LocalSystem`, unlike the external parity-tree/star/serialized-equality
   examples mentioned in earlier prose. [L, W]
6. **Observer locality is definitional.** `Architecture.recordAt` is defined as
   `readout (restrict (access b))`; hence `causal_horizon_locality` is `rfl`.
   The theorem records the architecture signature ("no readout depends on
   events outside the induced accessible view") rather than deriving locality
   from a causal process. An arbitrary isomorphism-respecting function on the
   whole induced view is still allowed.
7. **Time is a supplied partial order.** `TimePresentation.lean` starts from an
   ambient `[PartialOrder α]`; it proves standard linear-extension/retiming
   facts about presentations of that supplied order. It does not derive causal
   order from computation or from `Config.Fabric`.
8. **Lab artifacts are independent, not mechanically linked to Lean.**
   `lab_core.py`, `L1`–`L8`, and the theory notes were run/checked in their own
   lanes. This record records conceptual correspondence by definition matching
   and shared finite witnesses; there is no proof-assistant link extracting
   lab JSON or notes into Lean, and no claim that every lab test is proved.
9. **No physical/geometric conclusion is formalized.** The carrier bridges and resource bound do not derive a metric, dimension,
   Lorentzian structure, gravity, or a continuum limit. The separate
   `QuantumObserverBoundary` module supplies a finite operator model; it does
   not derive quantum theory from the Boolean causal system. Any such reading requires
   additional axioms outside these files.

---

## 1. `Config.lean` — configuration structures, forcing, conflict

**Carrier and operational model.** A finite set `E` of event-occurrence tokens
and a family `configs : Set (Set E)` of admissible histories, nonempty and
hereditary (`C ∈ configs`, `D ⊆ C` ⇒ `D ∈ configs`). No order, clock, geometry,
dynamics, or labels are supplied. Derived notions: `Occurs` (membership in some
admitted configuration), `Forcing e f` (every admitted configuration containing
`f` contains `e`), `StrictForcing`, `ForcingEquiv` (mutual forcing), `Conflict`
(no admitted configuration contains both). Quotient `EventClass` by mutual
forcing with induced `classLe` / `eventClassPartialOrder`. [L]

### 1.1 Forcing preorder and quotient

- **Load-bearing results.** `empty_mem`, `forcing_refl`, `forcing_trans`,
  `config_lower` (each admitted configuration is a lower set for forcing),
  `occurs_of_forcing`, `singleton_mem_of_occurs`, `forcing_eq_of_occurs`,
  `forcing_iff_of_occurs`, `conflict_symm`, `conflict_self_iff`,
  `conflict_of_forcing_left`, `conflict_of_forcing_right`, `forcingSetoid`,
  `classLe`, `eventClassPartialOrder`, `classLe_antisymm`,
  `forcingEquiv_iff_eq_of_occurs`. [L]
- **Operational meaning.** Forcing is the global "every history containing `f`
  contains `e`" dependence; heredity makes every occurring event's singleton
  admissible, so among occurring events forcing collapses to equality. The
  quotient of the forcing preorder is a partial order (event classes under
  coincidence). [L]
- **Executable lab / witness.** `experiments/computation_as_spacetime/wave2/lab_core.py`
  (`forcing_relation`, `forcing_classes`, `forcing_quotient`,
  `necessity_clauses`, `configuration_local_order`), with
  `test_lab_core.py::test_exhaustive_invariants_over_all_rooted_covered_three_token_families`
  and `::test_hereditary_degeneracy_theorem_exhaustively`. [E] The independent
  oracle `L8_independent_oracle/results.json` reports `TC-01` over all 128
  rooted set systems on 3 events (forcing preorder, quotient partial order, and
  lower-set checks all passed) and hereditary counts `TC-02`. [E]
- **Assumptions / scope.** `E` finite; `configs` nonempty and hereditary; no
  assumption that every event occurs; no conflict primitive (conflict is
  derived); quotient is on all of `E`, including non-occurring events.
- **Nonvacuity.** `ternaryFabric` and `disjunctiveFabric` (below) are explicit
  finite `Fabric` instances; `forcing_refl`/`forcing_trans` hold on them, and
  `ternary_occurs`/`disjunctive_occurs` show occurring events exist. [W]
- **Correspondence gaps.** The lab's `necessity_clauses` (minimal disjunctive
  conditions) are not in this module. Later `InfluenceConfig` and
  `ConflictStructures` include configuration-local forcing on other carriers. The lab keeps
  non-hereditary rooted families; Lean `Fabric` enforces heredity, so only the
  degenerate global-forcing boundary is represented. Lab exhaustive checks are
  finite (3 tokens) and external; Lean has no exhaustive enumeration theorem.

### 1.2 Ternary conflict witness

- **Load-bearing results.** `ternaryFabric` (`configs = {C | C ≠ univ}`),
  `ternary_no_full_config`, `ternary_occurs`, `ternary_no_binary_conflict`,
  `ternary_witness`. [L, W]
- **Operational meaning.** All single events and all pairs are jointly
  admissible, but the full triple is not. Binary conflict is empty, so
  pairwise compatibility does not determine global admissibility; this is the
  finite ternary obstruction to representing the family by a poset plus binary
  conflict. [L]
- **Executable lab / witness.** `lab_core.py::witness_ternary_conflict` and
  `test_lab_core.py::test_ternary_conflict_witness`; `L8` `ternary_conflict`
  (records pairwise-compatible-but-jointly-inadmissible and related checks);
  `L4` parity obstruction is a separate constraint-family obstruction. [E]
- **Assumptions / scope.** `E = Fin 3`; hereditary family of all proper subsets.
  Conflict is derived from absence from all configurations.
- **Nonvacuity.** `ternary_occurs` proves every event occurs; `ternary_witness`
  bundles nonempty occurrence, empty binary conflict, and no full config. [W]
- **Correspondence gaps.** Lean proves emptiness of binary conflict and absence
  of the triple. The later `ConflictStructures.ternary_no_prime_model` proves
  the corresponding no-poset-plus-binary-conflict theorem on its own finite
  carrier; the exact L8 search remains an external oracle check.

### 1.3 Disjunctive local pattern witness

- **Load-bearing results.** `disjunctiveFabric` (`C ⊆ {0,2}` or `C ⊆ {1,2}`),
  `disjunctive_occurs`, `disjunctive_forcing_iff`,
  `disjunctive_no_strict_forcing`, `disjunctiveLocalDep`,
  `disjunctiveLocalDep_sound`, `disjunctive_local_pattern`,
  `disjunctive_witness`. [L, W]
- **Operational meaning.** Global forcing is discrete on all three occurring
  events, while configuration-local annotation records that in `{0,2}` event
  `0` (not `1`) locally enables `2`, and in `{1,2}` event `1` (not `0`) locally
  enables `2`. [L]
- **Executable lab / witness.** `lab_core.py::witness_disjunctive_causation`
  (`∅,{a},{b},{a,e},{b,e}`; `necessity_clauses(e) = (('a','b'),)`; local
  `a<e` in `{a,e}`, `b<e` in `{b,e}`), `test_lab_core.py::test_disjunctive_causation_witness`;
  `L8` `disjunctive_cause_3`. [E]
- **Assumptions / scope.** `E = Fin 3`; Lean family is hereditary and has 6
  configurations (it includes the singleton `{2}` required by heredity);
  `disjunctiveLocalDep` is a supplied predicate, not derived. [L]
- **Nonvacuity.** `disjunctive_occurs` for all `e`; `disjunctiveLocalDep_sound`
  places each annotated dependency inside an admitted configuration;
  `disjunctive_local_pattern` proves the cross-pattern negatives. [W]
- **Correspondence gaps.** Lab witness is non-hereditary and has 5
  configurations (no `{e}` singleton); Lean witness has 6 and cannot match it
  literally. Lean does not derive global `necessity_clauses(2) = {0,1}`, does
  not construct the local quotient poset, and does not formalize the
  configuration-local causal order. The README phrase "disjunctive local
  dependency vs discrete global forcing" should be read with this annotation
  caveat.

---

## 2. `Compatibility.lean` — local constraints, gluing, parity obstruction

**Carrier and operational model.** Variables `V` with `[DecidableEq V]`, total
assignments `V → α`; a `ConstraintFamily` gives each index `i : ι` a finite
scope `scope i : Finset V` and an extensional relation `Rel i : Set (V → α)`
satisfying `local_scope` (membership depends only on coordinates in `scope i`).
`Global x := ∀ i, x ∈ Rel i`; `NonemptyLocals`; `PairwiseConsistent` (equal
projections on every overlap `scope i ∩ scope j`); `CompatibleFamily` (local
membership plus pairwise agreement on overlaps). No global clock, order,
geometry, or dynamics. [L]

### 2.1 Positive gluing

- **Load-bearing results.** `glue_two`, `path_gluing_bool`,
  `glue_of_compatible`. [L]
- **Operational meaning.** `glue_two`: two nonempty local relations on scopes
  `s₀,s₁`, local to their scopes and with equal overlap projections, have a
  global section (two-bag tree/path gluing). `path_gluing_bool`: the Bool path
  instance `P(a,b)`, `Q(b,c)` with nonempty `P` and equal `b`-projections has a
  global triple. `glue_of_compatible`: pairwise-agreeing local sections
  covering all variables determine a global section. [L]
- **Executable lab / witness.** `L4_compatibility` positive control
  `join_tree_positive_control` (3-clique join tree `ABC`–`BCD`–`CDE`; 24 global
  sections; `join_tree_dp_matches_bruteforce = true`), checked by
  `independent_check.py` (65 claims), plus `L8` `chain_3_downsets` and
  `diamond_downsets_4` benchmark families. [E] `L4` parity/tensor checks are
  separate.
- **Assumptions / scope.** `V` need not be finite; scopes are finite finsets;
  `α` arbitrary; relations are extensional on total assignments with locality
  supplied; `glue_two` handles exactly two bags; `path_gluing_bool` is Bool and
  three variables. `glue_of_compatible` assumes a compatible family exists; it
  does not prove existence. Proofs use `Classical.choose` for the covering
  scope. [L]
- **Nonvacuity.** `glue_two` hypotheses are satisfiable (e.g. `R₀ = R₁ = univ`
  on any two scopes); `path_gluing_bool` by `P = Q = fun _ _ => True`. [N,
  hand-checked; no named in-module instance]. L4's join-tree control is an
  executable 3-bag positive instance. [E]
- **Correspondence gaps.** Despite comments referencing
  Beeri–Fagin–Maier–Yannakakis, there is **no general acyclicity/join-tree
  theorem** in Lean, only two bags and a Bool path. `glue_of_compatible` is the
  separation half only (compatible data ⇒ global section), not an existence
  theorem for compatible data. No sheaf/presheaf cohomology, infinite scopes, or
  general local relation on arbitrary finite alphabets is developed.

### 2.2 Parity-triangle obstruction

- **Load-bearing results.** `parityScope`, `parityRel`, `parity_local`,
  `parityFam`, `parity_nonempty`, `parity_no_global`,
  `parity_proj_singleton`, `parity_overlap_singleton`, `parity_pairwise`,
  `parity_triangle_witness`. [L, W]
- **Operational meaning.** On `Fin 3` over `Bool`, local relations are
  `x₀ = x₁`, `x₁ ≠ x₂`, `x₀ = x₂` on scopes `{0,1}`, `{1,2}`, `{0,2}`. Every
  local relation is nonempty; every prescribed value on a shared vertex extends
  to a local section; the scopes pairwise meet in one vertex; hence the family
  is pairwise projection-consistent; yet there is no global Boolean section
  (the three equations are inconsistent). [L]
- **Executable lab / witness.** `L4` `parity_triangle` (`x XOR y = 0`,
  `y XOR z = 0`, `x XOR z = 1`, `global_section_count = 0`,
  `pairwise_factor_consistency`), verified by `independent_check.py`; `L8`
  `parity_coloring` `xor_cycle`; `L7` `fig3_parity_obstruction.svg`. [E]
- **Assumptions / scope.** `V = Fin 3`, `α = Bool`, three binary equality/
  inequality constraints on one shared vertex per pair. Pairwise consistency is
  projection equality, and `parity_proj_singleton` checks full extension of any
  single shared coordinate. [L]
- **Nonvacuity.** `parity_nonempty` gives explicit local sections (`fun _ =>
  false` for equality relations; `if v = 2 then true else false` for
  inequality); `parity_proj_singleton` exhibits each extension;
  `parity_no_global` proves absence; `parity_triangle_witness` bundles the three
  properties. [W]
- **Correspondence gaps.** Only the three-variable parity triangle is
  formalized. `L4`'s K4 3-coloring, parity-fiber tensor ranks, and certified
  Round-32 corner witness are not in Lean; there is no general obstruction
  criterion or tensor-rank notion, and no presheaf/process empty-global-section
  construction beyond this finite constraint family. Also the docstring says
  "finite constraint family" but `ι` has no `[Fintype ι]`; finiteness is only
  via finite scopes.

---

## 3. `Observers.lean` — embedded observers, horizons, records, underdetermination

**Carrier and operational model.** A finite causal fabric: finite `Event` with
`DecidableEq` and a partial order `le`. An embedded `Observer` has `carrier`,
nonempty `boundary ⊆ carrier`, integration `∀ o ∈ carrier, ∃ b ∈ boundary, o ≤ b`,
`access : Event → Finset Event`, and `access_subset_past`. Derived:
`causalPast = past boundary`, `accessPast` (union of access sets), `viewAt b`
(induced subfabric on `access b`), `accessView`. An `Architecture Color` has
`readout : Fabric → Color` respecting `Fabric.Iso`; `recordAt` computes
`readout (viewAt b)`. [L]

### 3.1 Causal horizon and record locality

- **Load-bearing results.** `accessPast_subset_causalPast`,
  `access_subset_causalPast`, `outside_causalPast_not_mem_access`,
  `outside_causalPast_not_mem_accessPast`, `causal_horizon_locality`,
  `recordAt_eq_of_view_iso`, `record_eq_of_boundary_view_iso`. [L]
- **Operational meaning.** The accessed past lies in the causal past; events
  outside the causal horizon of a boundary event cannot appear in its access;
  an architecture's record at a boundary event depends only on the induced
  accessible view, so two boundary events with isomorphic views produce equal
  records regardless of the surrounding fabric. `record_eq_of_boundary_view_iso`
  extends the equality across a bijection of boundary events. [L]
- **Executable lab / witness.** `L6_observer/l6_observer_views.py`
  (`poset_fabric` access-limited views, `memory_and_record_capacity`,
  `intervention_vs_passive`, covering C3/C6 examples), `results.json`;
  `L5_blinded/observer.py`; `L8` covering views. [E]
- **Assumptions / scope.** Finite poset only; no conflict relation, event
  types, or configurations; `Architecture.readout` is arbitrary on `Fabric`
  subject to `respects_iso`; `recordAt` ignores its boundary-membership proof;
  `causal_horizon_locality` is definitional (`rfl`) and `viewAt` already
  restricts to `access b`. [L]
- **Nonvacuity.** `chainObserver`, `forkObserver`, and `tightObserver` are
  explicit observers on 3-event fabrics; `chain_fork_view_iso` proves
  `viewAt 1` of `chainObserver` and `forkObserver` are isomorphic. [W]
- **Correspondence gaps.** Locality is enforced by the signature of
  `recordAt`, not derived from a local readout process. No theorem shows a
  physical architecture cannot depend on anything else; in fact `readout` sees
  the entire induced view's isomorphism type. No active intervention, embedding
  of observer body, covering graph, or write/mark mechanism is formalized; L6's
  C3/C6 passive-vs-return-probe contrast and graph coverings are external.

### 3.2 Finite record capacity

- **Load-bearing results.** `finite_record_capacity`,
  `finite_record_pigeonhole`, `binary_record_three_scenarios_collide`. [L]
- **Operational meaning.** The image of a finite scenario set under a record
  map is bounded by the record alphabet; if the alphabet is smaller than the
  scenario set, two distinct scenarios collide; a binary record cannot separate
  three scenarios. [L]
- **Executable lab / witness.** `L6` `memory_and_record_capacity` records
  causal-horizon truncation classes and non-reconstructible feature witnesses
  (`h0`, `h1`, ...); `L5` `metrics` and `results.json`. [E]
- **Assumptions / scope.** Purely generic finite types; no `Observer` or
  `Fabric` appears in these statements. `finite_record_pigeonhole` assumes
  `Fintype.card Color < Fintype.card Scenario`. [L]
- **Nonvacuity.** `binary_record_three_scenarios_collide` is the explicit
  `Fin 3 → Bool` instance and is proved directly. [W]
- **Correspondence gaps.** No capacity bound is derived from the number of
  boundary events, access depth, or carrier size; no memory dynamics or
  read/write architecture is modeled. L6's depth-indexed partitions and finite
  memory classes are not formalized.

### 3.3 Existence vs accessibility vs intrinsic non-recoverability

- **Load-bearing results.** `chain3`, `fork3`, `chainObserver`, `forkObserver`,
  `tightObserver`, `event_exists_but_causally_inaccessible`,
  `causal_present_but_not_record_accessible`, `chain_fork_view_iso`,
  `chain3_fork3_same_local_record`, `chain3_total`, `fork3_not_total`,
  `chain3_not_iso_fork3`, `totality_intrinsic_but_not_recoverable`. [L, W]
- **Operational meaning.** In `chain3` (`0 < 1 < 2`), event `2` exists but is
  outside observer `{0,1}`'s causal past and access. In `fork3` (`0 < 1`,
  `0 < 2`), the same observer's accessible view at boundary `1` is the chain
  `0 < 1`, isomorphic to `chain3`'s view, although `chain3` and `fork3` are not
  isomorphic (totality is preserved under isomorphism). `tightObserver` reads
  only `{1}`, so event `0` is in the causal past but not in the accessed past.
  Thus totality is intrinsic (iso-invariant) but no iso-respecting architecture
  on this view can recover it: same local record on a total and a non-total
  fabric. [L]
- **Executable lab / witness.** `L6` `poset_fabric` `access_limited_example`
  (`DIAMOND@3|access_ab` vs `K3@2|full_access` same accessible view while full
  causal pasts differ), `intervention_vs_passive` (passive C3 vs C6
  indistinguishable; active return probe distinguishes), `L5` arrow
  identifiability. [E]
- **Assumptions / scope.** Only 3-event finite posets; chain and fork are
  non-isomorphic; the architecture record is restricted to the single boundary
  `{1}`. Event `2` is in the future of `chainObserver` (chain) and incomparable
  to `1` (fork), not in the past; so "outside" means outside access/causal
  past. [L]
- **Nonvacuity.** All witnesses are explicit finite types and are checked by
  `decide`/`simp`; `chain3_not_iso_fork3` is proved via `Total.of_iso`. [W]
- **Correspondence gaps.** G1's infinite-chain counterexample and full
  configuration/conflict structure are not formalized (declared in module
  docstring). No general theorem characterizes all non-recoverable intrinsic
  properties; "intrinsic but not recoverable" is witnessed for totality on one
  3-event pair. No observer dynamics, memory update, or active intervention
  (covering/return probe) is in Lean.

---

## 4. `Resources.lean` — influence, ancestry, cone and frontier bounds

**Carrier and operational model.** `LocalSystem`: finite `V` (with
`DecidableEq`), parent interface `parents : V → Finset V`, strict grading
`rank : V → ℕ` with `parents_rank` and `rank_source` (sources rank 0), and a
Boolean `rule : (v : V) → ((u : V) → u ∈ parents v → Bool) → Bool`. Sources
`parents v = ∅` carry externally supplied `x`; `Compatible x val` says sources
equal `x` and non-sources satisfy their local rule. `Ancestor` is reflexive-
transitive closure of `Step u v := u ∈ parents v`. `sourceCone v` is finite set
of source ancestors; `Essential v i` says some intervention changing only
source `i` (between compatible valuations) changes `val v`. `downSet`,
outgoing `boundary A`, `boundary_separates`, `boundary_card_lower`. No global
clock, lattice, metric, or topology; `rank` is a supplied well-founded grading.
[L]

### 4.1 Determinism, locality of influence, ancestry necessity

- **Load-bearing results.** `compatible_unique`, `compatible_agree_on_cone`,
  `influence_mem_ancestor`, `essential_mem_sourceCone`,
  `essentialSet_subset_sourceCone`, `card_essential_le_card_cone`. [L]
- **Operational meaning.** A source input determines at most one compatible
  valuation (uniqueness is conditional on existence). Values at `v` depend only
  on source inputs in `sourceCone v`. If two compatible valuations agree on all
  sources except `i` and differ at `v`, then `i` is a causal ancestor of `v`.
  Hence every essential source variable lies in `sourceCone v`, and
  `|essentialSet v| ≤ |sourceCone v|`. [L]
- **Executable lab / witness.** `L1_ca_spacetime` (`rule90`, `rule110`, `life`,
  `block_cnot`, `radius4_1d_template` fabrics; effective dependence via
  do-intervention and multi-step perturbation; `run_experiment.py`,
  `results.json`); `L5_blinded` `generator.py`/`evaluator.py` (effective arity =
  essential variables); `L8`; T2 Prop. 2.2 `[H]` and T6 intervention theory
  `[N]`. [E/N]
- **Assumptions / scope.** Finite graded acyclic deterministic Boolean
  systems; sources are exactly parentless events; both `Compatible` valuations
  are hypotheses; `Essential` is existential over such pairs; `i` is required
  to be a source. [L]
- **Nonvacuity.** Hypotheses are satisfiable by a one-source system or a
  two-source Boolean rule; the concrete `twoCopy` system now realizes all
  four source assignments (`twoCopy_compatible`). [W]
- **Correspondence gaps.** No theorem asserts existence of compatible
  valuations. `Essential` is language-level comparison of compatible
  valuations, not a formal intervention semantics (mechanism replacement,
  clamping, or probe); syntactic dependency, effective influence, and realized
  correlation from T6/L1 are not formalized as separate layers. General finite
  local alphabets are not covered (Boolean only). The L1 result that effective
  dependence is background-dependent and need not be transitive has no Lean
  counterpart in this module; `TimeAlgebra.rule90_effective_influence_not_transitive`
  gives a separate exact cancellation witness.

### 4.2 Bounded fan-in cone bound

- **Load-bearing results.** `sourceCone_eq_singleton`,
  `sourceCone_subset_biUnion_parents`, `card_sourceCone_le_pow`,
  `card_essential_le_pow`. [L]
- **Operational meaning.** With fan-in at most `b ≥ 1`, an event at rank `d`
  has at most `b^d` source ancestors; hence at most `b^d` essential source
  variables. [L]
- **Executable lab / witness.** `L1` `radius4_1d_template` and `rule90`/
  `rule110` anonymized fabrics; `L5` effective arity; T2 Theorem 3.1 `[H]`
  (cone bound and depth lower bound in a general finite-local-alphabet class);
  `L8` benchmark posets. [E/N]
- **Assumptions / scope.** `b ≥ 1`; `hfan : ∀ v, (parents v).card ≤ b`;
  `rank` strict grading with sources rank 0; `sourceCone` includes a source
  ancestor itself; `card_essential_le_pow` uses
  `essentialSet_subset_sourceCone`. [L]
- **Nonvacuity.** A single source at rank 0 gives `1 ≤ b^0 = 1`; a binary tree
  attains the recurrence. The historical "fan-in-2 parity tree on 4 inputs
  attaining 4 = 2^2" remains an external T2/L1 witness. The new `twoCopy`
  system has fan-in one and rank-one outputs. [N/W]
- **Correspondence gaps.** Lean proves the upper bound, not an explicit depth
  lower bound `d ≥ log_b n` as a named theorem; no topology/dimension claim.
  The separate `SustainedGeometry` module has finite tree/star cone witnesses;
  these are not the old Resources parity-tree or serialized-equality claims.

### 4.3 Down-set boundary and multi-output frontier capacity

- **Load-bearing results.** `boundary_separates`,
  `boundary_assignment_injective`, `boundary_card_lower_multi`, and the
  retained single-output `boundary_card_lower`. [L]
- **Statement.** Fix `A : Finset S.V` with `S.downSet A`, finite
  `O : Finset S.V` with every `o ∈ O` outside `A`, a finite scenario type `ι`,
  source assignments `x`, and compatible valuations `val`. Suppose all
  scenarios agree on sources outside `A`, and
  `q ↦ (fun o : O => val q o.val)` is injective. Then the boundary assignment
  map is injective, so `|ι| ≤ 2^|boundary A|`; if `|ι| = 2^n`, then
  `n ≤ |boundary A|`. The proof uses `boundary_separates` coordinate by
  coordinate and the cardinality of Boolean functions on the boundary. [L]
- **Vacuity correction.** The original single-output premise
  `Function.Injective (fun q => val q o)` has codomain `Bool`. It forces
  `|ι| ≤ 2`, hence `n ≤ 1`; `single_output_injective_bits_le_one` checks that
  conclusion in Lean. The original statement is preserved as the singleton
  output-set corollary, with its limitation stated explicitly. [L]
- **Concrete witness.** `ResourceWitnesses.twoCopy` has carrier `Fin 4`,
  sources `0,1`, outputs `2,3`, and copy edges `0 → 2`, `1 → 3`. Rank is
  `0,0,1,1`; `twoCopyCut = {0,1}`, `twoCopyOutputs = {2,3}`, and
  `twoCopyVal` encodes all four bit pairs. `twoCopy_frontier_witness` bundles
  closure, outside outputs, compatibility, outside-source agreement, vector
  injectivity, `|Fin 4| = 2^2`, the exact boundary `{0,1}`, and the attained
  bound `2 ≤ 2`. No outside sources exist in this witness, as permitted by
  the theorem and the requested example. [W]
- **Limits.** Boolean deterministic graded systems; supplied parent
  interfaces. No communication-complexity equality-function theorem,
  serialized-input counterexample, arbitrary per-event alphabet, or conflict
  semantics follows. External T2/T6 and L1 artifacts are not extracted. The
  frontier capacity is necessary for these operational distinctions, not a
  geometry or generativity theorem.

---

## 5. `Generativity.lean` — finite capacity, periodicity, reflective chains

**Carrier and operational model.** (i) `FiniteCapacitySystem`: `State : Type`
with `Fintype`, deterministic `step : State → State`, orbit `step^[n] s`.
(ii) `ReflectiveChain`: stages `Stage : ℕ → Type` with `Fintype (Stage n)`,
supplied injective `model n : Stage n ↪ Stage (n+1)`, and supplied fresh element
`∃ y : Stage (n+1), ∀ x, model n x ≠ y`; total `Σ n, Stage n`. (iii) `DupStage n
= Fin n × Bool`. No `CausalFabric`/event-structure primitive, no labels,
conflict, or local rules; `step^[n]` uses an iteration index for analysis.
[L]

### 5.1 Finite-capacity determinism and periodicity

- **Load-bearing results.** `exists_repeat`, `eventually_periodic`,
  `not_orbit_injective`, `no_infinite_novelty`. [L]
- **Operational meaning.** In a finite-state deterministic system, any orbit
  repeats within `card State` steps (`exists_repeat`); every orbit is eventually
  periodic with positive period (`eventually_periodic`); no orbit is injective
  (`not_orbit_injective`); any sequence satisfying the deterministic recurrence
  from `s₀` is non-injective (`no_infinite_novelty`). [L]
- **Executable lab / witness.** `L8` `eventual_periodicity` (instances and
  rule tables; `all_instances_passed = true`), `L5_blinded` controls (period-2,
  pure duplication, noise), `L3_objects_gliders` (periodic ether and noise
  controls), `L1` finite-torus CA. [E]
- **Assumptions / scope.** `State` finite; deterministic single successor; no
  nondeterminism, conflict, geometry, or observer. `exists_repeat` gives
  `i < j ≤ card State`; `eventually_periodic` gives `μ, ν` with `0 < ν` and
  `step^[n+ν] s = step^[n] s` for `n ≥ μ`. [L]
- **Nonvacuity.** `transientStep : Fin 4 → Fin 4 = ![1,2,3,2]` has genuine
  transient `0→1→2` then exact period-2 `2↔3`; `transientStep_witness`,
  `transientStep_period_two`, `transientStep_first_repeat` (first repeat at
  `2 < 4`) are proved by `decide`. [W]
- **Correspondence gaps.** `no_infinite_novelty` means non-injective state
  sequence, not T1's operational-type novelty or strict constructional
  generativity. No `Fabric`/configuration semantics, resource cost model,
  intervention, or conflict is present. T1 Theorem 1's finite bounded-interface
  type-count bound `2^{N_m^2}` is formalized separately in
  `GenerativityBounds.bounded_interface_chain_bound`. Finite-capacity collapse is
  a deterministic dynamical specialty, not a general causal-fabric theorem.

### 5.2 Infinite separation

- **Load-bearing results.** `unbounded_nonrepeating_requires_infinite_state`,
  `natSucc_orbit_injective`, `natSucc_infinite`. [L, W]
- **Operational meaning.** An injective deterministic orbit (no state ever
  repeats) forces an infinite state space; `Nat.succ` realizes this separation,
  so the conditional theorem is non-vacuous. [L]
- **Executable lab / witness.** No dedicated executable lab artifact; the
  witness is `Nat.succ` inside Lean. T7's infinite/locally finite note is
  adjacent background, not formalized here. [W/N]
- **Assumptions / scope.** Arbitrary type `α`, deterministic `step`, injective
  orbit; no reflective model, local finiteness, or causal structure. [L]
- **Nonvacuity.** `natSucc_orbit_injective` and `natSucc_infinite` are proved
  in-module. [W]
- **Correspondence gaps.** Only `Infinite` is concluded. No infinite causal
  fabric, locally finite poset, unbounded constructional chain, or T1 `CG`/`UA`
  predicate is proved; `Nat.succ` carries no operational type or module
  structure.

### 5.3 Reflective construction chains and finite-capacity obstruction

- **Load-bearing results.** `ReflectiveChain.card_strict`,
  `card_lower_bound`, `unbounded_card`, `embedFromZero_succ_fresh`,
  `total_infinite`, `no_finite_capacity_reflective_chain`; explicit witness
  `finReflectiveChain` (`Stage n = Fin (n+1)`, `Fin.castSuccEmb`,
  `Fin.last`), `finReflectiveChain_card`,
  `finReflectiveChain_unbounded_depth`, `finReflectiveChain_total_infinite`. [L, W]
- **Operational meaning.** Each finite stage carries a designated copy of the
  entire previous stage plus a fresh element, so stage cardinality strictly
  increases and is unbounded in stage index; the total state space is infinite;
  no finite-capacity host can receive all stages by embeddings. [L]
- **Executable lab / witness.** T1's W5 ramified extension tower and I3
  Construction D are conceptual sources [N]; no dedicated executable lab
  artifact matches `ReflectiveChain`. The in-module witness is
  `finReflectiveChain` above; `finReflectiveChain_card n = n+1` and
  `finReflectiveChain_total_infinite` are checked. [W]
- **Assumptions / scope.** `model` and `fresh` are **structure fields**, i.e.
  supplied, not derived from local rules or operational equivalence.
  `no_finite_capacity_reflective_chain` assumes `∀ n, Nonempty (Stage n ↪
  M.State)` and derives `False` from `unbounded_card`; `M.State` is finite. [L]
- **Nonvacuity.** `finReflectiveChain` satisfies the structure with `n+1`
  elements at stage `n`; `finReflectiveChain_unbounded_depth` and
  `finReflectiveChain_total_infinite` are explicit. [W]
- **Correspondence gaps.** `card_strict` is nearly immediate from the supplied
  `model` + `fresh` fields; this formalizes the counting obstruction of an
  embedding-plus-fresh-element tower, not T1's intervention-sensitive
  constructional extension or self-reproduction. No `CausalFabric` stage,
  operational type, rule, or local resource bound. T1 Theorem 2 (finite causal
  horizon bound `|D_O| ≤ 1+k+…+k^h`) is a different statement and is not
  formalized here; see the separate `GenerativityBounds.FiniteHorizon` core.
  `ReflectiveChain` has no requirement that stages or models
  be locally generated.

### 5.4 Pure duplication boundary and `Nat.succ`

- **Load-bearing results.** `DupStage`, `dupChain_no_single_module_model`. [L]
- **Operational meaning.** `DupStage n = Fin n × Bool` is a pure duplication
  chain with unbounded cardinality; for `n ≥ 2`, there is no embedding of the
  whole previous stage into a *single* module (constant first coordinate `i`)
  of the next stage, since one module has only 2 elements while `DupStage n`
  has `2n`. Arbitrary injections between stages may exist; this excludes only
  single-module containment. [L]
- **Executable lab / witness.** `L5_blinded` pure-duplication negative control;
  T1 W2 binary branching [N]. [E/N]
- **Assumptions / scope.** `n ≥ 2`; `i : Fin (n+1)`; `e : DupStage n ↪
  DupStage (n+1)` with `(e x).1 = i`; conclusion `False`. [L]
- **Nonvacuity.** The theorem's hypotheses are satisfiable in the `n = 2`
  boundary only if no such embedding exists—the theorem says they are
  impossible; the separation is witnessed by comparing `DupStage 2` (4 elements)
  with one Bool module (2 elements). [N, hand-checked; no named `Fin 2`
  instantiation]
- **Correspondence gaps.** No formal notion of "pure duplication predicate" or
  arbitrary inter-stage embedding; only the single-module exclusion is proved.

---

## 6. `TimePresentation.lean` — linear extensions, retiming, graded slices

**Carrier and operational model.** An ambient partial order `α` (`[PartialOrder
α]`) is supplied. `IsLinearExtension L` means `IsLinearOrder α L` and `L`
extends `≤`. `Incomparable x y := ¬ x ≤ y ∧ ¬ y ≤ x`. A temporal presentation
is `t : α → ℕ` with `x < y ⇒ t x < t y`; a retiming is strictly increasing
`f : ℕ → ℕ`. `IsCover` is `x < y` with no `z` strictly between. Finite witness
posets: `TwoAntichain` and `DiamondPoset`. [L]

### 6.1 Linear extensions as temporal presentations

- **Load-bearing results.** `IsLinearExtension`, `Incomparable`,
  `exists_linearExtension_of_not_le` (with private `addRel_isPartialOrder`),
  `le_iff_all_linearExtensions`, `lt_iff_all_linearExtensions`,
  `exists_linearExtensions_both_ways`,
  `incomparable_of_linearExtension_disagree`,
  `linearExtension_disagreement_incomparable`, `linearExtension_agree_of_le`,
  `linearExtension_eq_of_total`,
  `exists_disagreeing_linearExtensions_of_not_total`,
  `linearExtensions_are_presentations`,
  `comparable_iff_linearExtensions_agree`,
  `comparable_iff_all_linearExtensions`. [L]
- **Operational meaning.** The causal order equals the intersection of all
  total linear extensions: `x ≤ y ↔ ∀ L, IsLinearExtension L → L x y`; two
  extensions can disagree only on incomparable pairs, and every incomparable
  pair can be ordered either way; if the order is total all extensions agree.
  Thus a total temporal order is a gauge/presentation choice for concurrent
  pairs, not an intrinsic comparison. [L]
- **Executable lab / witness.** `L2_foliations/l2_foliations.py` and
  `tests/test_l2_foliations.py` enumerate linear extensions, strict layerings,
  cover-preserving layerings, ideals, and order-complex `β₀` on `diamond`,
  `n_poset`, `two_chains`, `v_poset`, `antichain2`, `single_event`, and check
  that every linear-extension family recovers the causal order by intersection;
  `results.json`. `L5` arrow identifiability, `L7` fig2 foliations. [E]
- **Assumptions / scope.** Ambient `[PartialOrder α]` supplied; proof of
  existence uses Mathlib `extend_partialOrder` (Szpilrajn's order-extension
  theorem) and classical choice; works for arbitrary partial orders, not only
  finite ones. No derivation of the partial order from computation. [L]
- **Nonvacuity.** `TwoAntichain` has `a_b_incomparable`,
  `linearExtensions_both_ways`, `linearExtensions_disagree`; `DiamondPoset` has
  `left_right_incomparable`, `linearExtensions_both_ways`. [W]
- **Correspondence gaps.** The "causal order" is an input assumption, not
  obtained from `Config.Fabric` or a process model. L2's strict layering
  enumeration counts (3 on diamond), simultaneous-pair counts, order-complex
  Betti numbers, subdivision invariance, and conflict-boundary example are not
  in Lean. The theorems are standard (Szpilrajn 1930; Stanley EC1 §3.1;
  Lamport 1978; Rideout–Sorkin 2000) and claim no novelty.

### 6.2 Retiming invariance

- **Load-bearing results.** `IsTemporalPresentation`, `IsStrictMonoNat`,
  `temporalPresentation_comp`, `comp_iff_of_strictMonoNat`,
  `retiming_invariant`, `temporalPresentation_iff_comp`,
  `incomparable_of_temporalPresentation_eq`,
  `incomparable_of_temporalPresentation_eq_ne`. [L]
- **Operational meaning.** Replacing a strict numerical clock `t : α → ℕ` by
  `f ∘ t` for any strictly increasing `f : ℕ → ℕ` leaves the induced temporal
  order unchanged (`(f ∘ t) x < (f ∘ t) y ↔ t x < t y`); events sharing a clock
  value are incomparable (distinct such events form an antichain slice). [L]
- **Executable lab / witness.** `L2` `results.json` `retiming` (`tau_sync` and
  `2*tau_sync+5` induce same foliation; `tau_seq` gives different slice count);
  `DiamondPoset.retiming_example` proves `(2n+3) ∘ rank` preserves `<`; `L5`
  arrow identifiability. [E, W]
- **Assumptions / scope.** `t` maps to `ℕ`; `f` must be strictly increasing
  (not merely monotone; no non-strict retiming is claimed); `t` is not required
  surjective or bounded; `incomparable_of_temporalPresentation_eq_ne` uses
  `x ≠ y`. [L]
- **Nonvacuity.** `DiamondPoset.retiming_example` is an explicit 4-event
  instance; `rank_fiber_left_right` shows `left` and `right` both rank 1 and
  incomparable. [W]
- **Correspondence gaps.** L2 enumerates all strict layerings and shows
  simultaneity is presentation-dependent (diamond has 3 strict layerings with
  simultaneous-pair counts in `{0,1}`), but Lean proves only retiming invariance
  and equal-slice incomparability; no enumeration or maximality theorem. No
  cover-preserving slicing theorem for general posets.

### 6.3 Diamond rank uniqueness / cover-preserving slicing

- **Load-bearing results.** `DiamondPoset.rank`, `left_right_incomparable`,
  `bot_cover_left`, `bot_cover_right`, `left_cover_top`, `right_cover_top`,
  `rank_strictMono`, `rank_temporalPresentation`, `rank_coverPreserving`,
  `rank_unique`, `rank_fiber_left_right`, `retiming_example`. [L, W]
- **Operational meaning.** On the four-event diamond (`bot < left, right <
  top`, `left ∥ right`), `rank` (`0,1,1,2`) is a strict temporal presentation
  and increases by exactly 1 on every cover; any `ρ` with `ρ bot = 0` and
  `ρ y = ρ x + 1` on every cover equals `rank`. Thus there is a unique
  normalized cover-preserving grading, whose fibers are antichains. [L]
- **Executable lab / witness.** `L2` `results.json` `diamond`: 4 events,
  2 linear extensions, 3 strict layerings, 1 cover-preserving layering; exact
  enumeration. [E]
- **Assumptions / scope.** Only `DiamondPoset` (4 elements); `ρ` normalized at
  `bot`; cover increments supplied; proof by finite cases (`decide`). [L]
- **Nonvacuity.** `rank_coverPreserving`, `rank_unique`, and
  `rank_fiber_left_right` are proved in-module; all four covers checked. [W]
- **Correspondence gaps.** The uniqueness result is a 4-element finite check,
  not a general graded-poset theorem; no theorem relates cover-preserving
  slicing to causal structure beyond this witness. L2's claim that
  cover-preserving layerings are a strict subset of strict layerings on several
  posets is external.

---

## 7. `Integration.lean` and `verify_causal_fabric_lean.py` — audit, no operational model

**Role.** `Integration.lean` imports all 24 other current modules and runs an
environment axiom audit. It iterates every constant declared in a module whose
name starts with `CausalFabric.`, calls `Lean.collectAxioms`, reports kind and
axioms, and flags axioms outside `{propext, Classical.choice, Quot.sound}`,
in-module `axiom` declarations, and non-generated `unsafe` constants. It logs
`AXIOM_AUDIT_STATUS`; it deliberately does not throw. The Python verifier is
authoritative: it strips comments/strings and statically scans for `sorry`,
`admit`, `native_decide`, `unsafe`, and custom `axiom`; topologically sorts
local imports; compiles each module in dependency order; checks
`Integration.lean` imports every module and passes its audit; runs an independent
audit driver over all built modules; and runs an explicit `#print axioms` probe
over every public theorem. [L/script]

- **Operational definition/model.** None; meta-level verification only.
- **Lab / finite witness.** The verifier itself is the executable artifact;
  `README.md` machine-readable snapshot; `L8_independent_oracle/run_all.py` and
  `test_lab_core.py` are ecosystem checks but are not called by the Lean
  verifier and do not check Lean correspondence.
- **Assumptions / scope.** Audit covers `CausalFabric.*` constants; allowed
  axioms are `propext`, `Classical.choice`, `Quot.sound`; compiler-generated
  `._impl`/`._boxed`/`._closed_` artifacts are excluded only from the `unsafe`
  flag (they remain in the axiom audit); the static scanner is lexical, not a
  Lean parser or macro expander, so kernel audit/probe cover macro-produced
  dependencies.
- **Verification coverage.** The current 25-module counts appear at the top
  of this record and in `README.md`; every public theorem discovered by the
  audit is probed. Coverage is not evidence of semantic nonvacuity: that is
  supplied separately by concrete witnesses. [verified]
- **Correspondence gaps.** The audit says nothing about whether Lean statements
  match lab artifacts or notes; it only checks compilation, forbidden tokens,
  and standard axioms. Admission of `Classical.choice` is standard for Mathlib
  (`extend_partialOrder`, `Classical.choose`), but means classical choice is
  used, not constructive. `Integration.lean` must be updated if modules are
  added (the verifier fails on `missing_imports`). `verify_causal_fabric_lean.py`
  does not run the Python lab tests or compare JSON results to Lean witnesses.

---

## 8. Executable laboratory artifact index (independent side)

All paths are relative to `experiments/computation_as_spacetime/wave2/` unless
noted. **None is invoked by the Lean verifier; all correspondence below is by
shared definitions and finite witnesses, not by mechanical proof extraction.**

| Artifact | Exact contents relevant to correspondence | Lean anchors | Limits / gaps |
|---|---|---|---|
| `lab_core.py`, `test_lab_core.py` | Stdlib finite possibility fabrics; rooted/hereditary regimes; forcing preorder/quotient; conflict; `necessity_clauses`; config-local order; linear extensions; observer projection; canonical JSON; exhaustive 3-token checks; hereditary degeneracy test | `Config.lean` (forcing/quotient/ternary); partly `Compatibility`/`Observers` concepts | Lab keeps non-hereditary families; Lean `Fabric` is hereditary only; config-local order is in later carriers; necessity clauses/exhaustive lab test remain external |
| `L1_ca_spacetime/` (`run_experiment.py`, `fabrics/*.json`, `results.json`) | Anonymous CA spacetime fabrics (Rule 90/110, Life, block CNOT, radius-4 template); causal template closure; syntactic vs effective dependence; reconstruction of rank/neighborhood/dimension | `Resources.lean` (ancestry/influence/cone concepts), `Observers` concepts | No Lean formalization of anonymized CA fabrics, do-intervention, syntactic-vs-effective layers, or reconstruction; only abstract local systems |
| `L2_foliations/` (`l2_foliations.py`, `results.json`, tests) | Exact posets (`diamond`, `n_poset`, `two_chains`, `v_poset`, `antichain2`, `single_event`); linear extensions, strict layerings, cover-preserving layerings, ideals, Betti `β₀`; retiming; subdivision; conflict boundary | `TimePresentation.lean` (linear extensions, retiming, `DiamondPoset` rank) | Lean has no enumeration counts, strict-layerings, Betti, subdivision, or conflict boundary; `rank_unique` only diamond |
| `L3_objects_gliders/` (`l3_objects_gliders.py`, `results.json`) | Complete finite Rule-110 spacetime; periodic ether/glider/collision/random/noise scenarios; five object criteria; ambiguity and scalar-proxy tables | `Generativity.lean` finite-state/periodicity concepts only | No Lean formalization of objects, gliders, criterion disagreement, or Rule 110; generativity module is not used |
| `L4_compatibility/` (`experiment.py`, `independent_check.py`, `results.json`) | Parity triangle (no global section), K4 3-coloring, acyclic join-tree positive control (24 sections), Round-32 corner witness, parity-fiber tensor ranks; 65 independent checks | `Compatibility.lean` (`parity_triangle_witness`, `glue_two`, `path_gluing_bool`, `glue_of_compatible`) | Lean covers only parity triangle and two-bag/path gluing; K4, tensor ranks, Round-32, and general join tree are external |
| `L5_blinded/` (`generator.py`, `observer.py`, `evaluator.py`, `PREREGISTRATION.md`, `REPORT.md`, `results.json`) | 92 blinded fabrics (CA, async rewriting, constraint propagation, period-2/duplication/noise controls); effective arity, object, dimension class, arrow class; pre-registration hash; negative controls | `Resources.lean` effective-arity/essential-variable idea; `Generativity.lean` period-2/duplication controls; `Observers` readout/indistinguishability idea | No Lean formalization of blinded pipeline, 92 fabrics, effective arity metric, arrow identifiability, or dimension; metrics are empirical |
| `L6_observer/` (`l6_observer_views.py`, `results.json`, tests) | Exact observer views on poset/tree/graph fabrics; causal horizon vs accessed past; finite memory/record capacity; C3/C6 covering pair; passive vs active return probe; 13-named-poset depth partition | `Observers.lean` (`causalPast`, `accessPast`, `causal_horizon_locality`, pigeonhole, chain/fork witnesses) | Lean has no graph coverings, C3/C6 pair, depth partitions, active probes, or intervention semantics |
| `L7_visualizations/` (`generate_visualizations.py`, outputs, tests) | Figures for CA glider fabric, foliations, parity obstruction | Illustrative only | No formal content; not a correspondence witness |
| `L8_independent_oracle/` (`core.py`, `run_all.py`, `results.json`) | Independent finite oracle: 10 benchmark families (empty, chain, diamond, grid, conflicting/coupled pairs, disjunctive, ternary, two-plus-two, VGP example 19); 128 rooted set systems; hereditary counts; forcing checks; linear extensions; parity coloring; eventual periodicity; covering views; 11 theorem checks all passed | Broad cross-check of `Config`, `Compatibility`, `TimePresentation`, `Generativity` concepts | External Python oracle; not mechanically connected to Lean; does not check Lean proofs or exact theorem correspondence |

---

## 9. Nonvacuity summary (what is checked where)

| Module | In-Lean nonvacuity witness | External nonvacuity witness (not Lean-checked) |
|---|---|---|
| `Config.lean` | `ternaryFabric` + `ternary_witness`; `disjunctiveFabric` + `disjunctive_witness`; both have all events occurring | `lab_core.py` witnesses; `L8` 128 rooted systems; `L8` ternary/disjunctive families |
| `Compatibility.lean` | `parity_triangle_witness` (local nonemptiness, pairwise consistency, no global section); `parity_proj_singleton` | `L4` join-tree positive control (24 sections), parity triangle (`global_section_count=0`), K4, Round-32; `L8` parity coloring |
| `Observers.lean` | `chain3`, `fork3`, `chainObserver`, `forkObserver`, `tightObserver`; `chain_fork_view_iso`; `chain3_not_iso_fork3`; `binary_record_three_scenarios_collide` | `L6` poset/graph views, C3/C6, memory capacity; `L5` object/arrow metrics |
| `Resources.lean` | `twoCopy_frontier_witness`: all multi-output hypotheses at `n=2`, exact two-event boundary, attained lower bound | `L1` anonymized CA fabrics; `L5` effective arity; T2 cone/frontier theorems and examples; `L8` benchmark families |
| `Generativity.lean` | `transientStep` (transient + exact period-2); `finReflectiveChain` (`Fin (n+1)`); `natSucc_orbit_injective`; `natSucc_infinite`; `DupStage` single-module obstruction (`n≥2`) | `L8` eventual periodicity instances; `L5` period-2/duplication/noise controls; `L3` ether/glider/noise controls; T1 W0–W7 schemas |
| `TimePresentation.lean` | `TwoAntichain` (two extensions disagree); `DiamondPoset` (`rank_coverPreserving`, `rank_unique`, `rank_fiber_left_right`, `retiming_example`) | `L2` exact enumerations of 6 finite posets, 3 strict layerings on diamond, 1 cover-preserving, retiming; `L5` arrow target |
| `Integration.lean` | Current gate covers all 25 modules; counts at top of record (coverage, not a nonvacuity witness) | Python verifier + external L8 oracle; no semantic correspondence check |
| `Wave7Formal.lean` | `forkFibration`, fibre counts, empty-anchor and missing-prefix boundaries; cofinal/jump completions and nonempty positive datum | W6-E §5 W1 and W6-B Theorem 5 are correspondence sources, not extracted lab data |
| `Wave8Formal.lean` | Strict/lossless collapse realization; impossible tensor; strict/lossless stuttering product; observable nonconstant Bool task; all-depth C3/C6 views | W7-D §4 and W7-B §§1–2 are correspondence sources, not extracted lab data |

---

## 10. Residual risks

- **Carrier scope.** `Bridge` connects the finite graded Boolean specialization,
  not arbitrary constraint families or conflict-bearing fabrics. Exact causal
  downsets cannot inhabit the arbitrary-subset-hereditary carrier unless all
  events are sources; the rooted alternative and the lossy envelope are named
  separately and kernel checked.
- **Observer locality.** The readout signature already enforces access-view
  locality and isomorphism invariance. The bridge supplies the ancestry order,
  not a physical readout implementation.
- **Supplied poset and rank.** `TimePresentation` still assumes a partial order;
  local-system ancestry comes from supplied parents and rank. Neither proves
  order reconstruction from raw observations.
- **Lab linkage.** No lab JSON extraction or automatic correspondence test is
  present. Compilation and axiom checks do not prove an external lab theorem.
- **Generativity.** The frontier and bridges address finite necessary resources
  and representation compatibility, not repair, reproduction, innovation, or
  sustained generativity by themselves.

## Wave-4 Lean integration note (2027-01-02T01:31:47Z)

`FactorizationInvariants.lean` was compile-repaired and is now imported by
`Integration.lean` together with the other Wave-4 modules
(`ConflictStructures`, `DynamicObstruction`, `GenerativityBounds`,
`QuantumObserverBoundary`, `RepairBounds`, `SustainedGeometry`) and all
earlier modules. **No theorem scope was simplified or removed:** all original
theorem statements in `FactorizationInvariants.lean` are retained. The repair
changed the `cardSet` helper definition to `Fintype.card` on the subtype and
added internal helper lemmas (`par_not`, `boxCoverNumber_spec`,
`boxCoverNumber_le_of_cover`); it did not weaken or restate any public
theorem.

The verified finite core includes the parity interface invariant
(`gluingOrder_evenRel`, `boxCoverNumber_evenRel`, `interfaceOrd_eq`,
`interfaceBeta_eq`), the four-site collapse (`absolute_invariant_collapses`),
an explicit in-Lean nonvacuity witness (`interface_2_2_nonvacuous`), the
charted lossless-join support-overlap characterization
(`lossless_iff_support_overlap`), and the E5 corner/marginal-blindness witness
(`corner_marginals_blind`,
`no_marginals_only_invariant_detects_losslessness`,
`corner_support_witness`). Limits: this is the finite parity/lossless-join
core only; no asymptotic or infinite minimal-resource lossless-premium family
is formalized, and no mechanical extraction from the external T7/T9 lab
artifacts is claimed. The Wave-4 verifier snapshot in `README.md` records
`checked=1425` constants, `theorems=819`, `#print axioms` 625/625, and zero
violations under standard axioms `{propext, Classical.choice, Quot.sound}`.


## 11. Current modules added after the original Wave-2 mapping

Together with §§1–7, this table covers all 25 current modules. These are module
scopes checked against Lean source; it does not certify the associated external
experiments or infer the same semantics across independent carriers.

| Module | Checked content / witness | Scope boundary |
|---|---|---|
| `InfluenceConfig` | Configuration-local influence/ancestry, mechanism replacement, disjunctive and indefinite-order witnesses | Supplied enabling/rank; distinct stable event-structure carrier |
| `ObstructionBoundary` | S2/odd-cycle obstruction, finite compactness, cofinal natural-number counterexample | Infinite-domain global failure is a separate specialization |
| `TimeAlgebra` | Linear extensions, additive essential support, Rule-90 cancellation, bit-capacity bound | Parallel-channel capacity witness assumes boundary signature injectivity |
| `ConflictStructures` | Rooted vs hereditary, local forcing, ternary no-prime-model, conflict proxies | Finite conflict families; now the faithful downset target in Bridge |
| `DynamicObstruction` | Branch/deadlock/non-gluing/repair separation; finite maximal extensions | Finite history predicates |
| `FactorizationInvariants` | Parity interfaces, lossless support overlap, corner blindness | Supplied finite interfaces; no general asymptotic premium theorem |
| `GenerativityBounds` | Interface/horizon bounds, finite conflict branches, towers, exact repair | Cardinality and designated model assumptions |
| `RepairBounds` | Record injection bound, attained identity model, repair/generativity separation | Exact restoration from a fixed finite record |
| `SustainedGeometry` | Cone-depth capacity, binary-tree equality, fan-in-three counterexample | Graph cone tradeoff; no physical curvature or dimension |
| `QuantumObserverBoundary` | Finite operator/table retraction, coherence loss, basis dependence, product failure | Supplied rational matrix layer; process-literature boundary prose is not proved |
| `GenerativitySemantics` | Seriality plus all progressive finite paths iff conflict-robust progress; ray/tree/cycle witnesses | Operational type labels supplied; no algorithmic innovation theorem |
| `OperationalFactorization` | Deterministic mask/reachability witness, exact chart/unstratified losses | Finite star/parity examples; no universal minimal-resource premium |
| `Bridge` | Maps and preservation/obstruction theorems below | Graded Boolean LocalSystem specialization |
| `Wave7Formal` | Anchored fibre invariance and missing-prefix witness; finite cofinal and positive-data obstructions (§12) | Declared finite set/path specialization; no labelled-poset bridge or topological closedness proof |
| `Wave8Formal` | Strict full-mask composition and observation-fiber boundaries (§13) | No partial masks, optimum costs, lab extraction, or general task-language classification |
| `Wave9Formal` | Repair-damage boundary and catalytic production closure/absorption (§14) | Exact restoration; non-consuming fixed-type rules; no general generativity or lab extraction |
| `Wave10Formal` | Finite-resource join/ceiling and repair/order boundary (§15) | Capability models, exact W3/W4; no Boolean clone census, recovery process or general generativity |
| `Wave11Formal` | Use–decay maintenance and survivor-only repair/role/presentation boundaries (§16) | Supplied rational update and interfaces; no local consumptive construction or generativity |

### 11.1 Exact Bridge mappings

All declarations except the concrete witness facts are under
`CausalFabric.LocalSystem`.

| Target / construction | Preservation theorem | Information omitted or boundary |
|---|---|---|
| `toObserverFabric` | `observer_le_eq_ancestor`; `ancestor_antisymm` from strict parent rank | Event carrier unchanged; no rule/value/readout retained |
| `downsetConfStruct` | `mem_downsetConfStruct`; `downset_forcing_iff_ancestor`; `downSet_iff_observer_lower` | Rooted finite downset family, not arbitrary-subset hereditary |
| `toConfigFabric` | `mem_toConfigFabric`; `toConfigFabric_forcing_iff_eq` | Hereditary envelope admits every subset and loses causal forcing |
| `closedConfigFabric` | `mem_closedConfigFabric`; `exists_downset_configFabric_iff_all_sources` | Exact downsets only in the edgeless case; required heredity is then valid |
| `toConstraintFamily` | `global_iff_ruleCompatible`; `compatible_iff_global_and_sources`; `global_iff_exists_compatible` | Scope is `insert v (parents v)`; source values unrestricted until supplied |
| `toCausalPresentation` | `causalPresentation_parents`; `mem_backCone_ancestor` | Same events/parents; forgets rules/rank; finite-depth cone membership implies ancestry |

`ResourceWitnesses.twoCopy_bridge_witness` proves a forward edge with no reverse
edge, a genuine closed history, non-heredity, all four global sections, and the
shared parent interface on the same `Fin 4` system.
`twoCopy_no_downset_configFabric` explicitly refutes the originally requested
unconditional hereditary-downset conversion. This is a boundary theorem, not
an unresolved Lean proof or a changed definition.

## 12. Wave-7 finite core of Wave-6 fibre invariance and cofinality

`Wave7Formal.lean` adds two requested W7-I cores. All names below are under
`CausalFabric.Wave7Formal`. The stage orientation, exact hypotheses, commands,
and limitations are recorded in
[W7-I_lean_wave6.md](../../../notes/computation_as_spacetime/wave7/W7-I_lean_wave6.md).
Earlier modules and laboratory artifacts are unchanged. No experimental JSON
is extracted, and the verifier does not validate informal correspondence.

### 12.1 Anchored configuration fibres — W6-E Theorem 1

**Carrier.** The existing finite rooted `ConflictStructures.ConfStruct`, with
no arbitrary-subset heredity. `Anchored.Fibration` supplies an event map,
injectivity on configurations, image preservation, configuration coverage,
restriction closure over admitted base subsets, and unique one-event extension
lifting from nonempty source configurations. The fibre contains source
configurations with the specified image. Restriction is the actual filter
`{x ∈ C | p(x) ∈ D}`. `Step` adds one new event with both configurations
admitted; `Path` is its reflexive-transitive closure. [L]

| Declarations | Proved content | Correspondence and limits |
|---|---|---|
| `Anchored.Fibration.image_restrict`, `decompose` | Exact image of restriction; decomposition over a one-event extension using configuration injectivity | W6-E Theorem 1's set calculations |
| `Anchored.Fibration.restriction_bijective_step`, `restriction_bijective_path`, `fiber_card_eq_of_path` | Actual restriction is bijective along any admitted finite extension path from a nonempty anchor; fibre cardinalities agree | Finite core of W6-E Theorem 1; no labelled-poset carrier or proof that every poset prefix admits a path |
| `Anchored.forkFibration`, `fork_fiber_counts`, `fork_event_fibers_differ`, `fork_restriction_bijective` | All hypotheses checked on source `∅,{0},{1},{0,2},{1,2}` over base `∅,{0},{0,1}`, map `0,1↦0; 2↦1`; configuration fibres `1,2,2`, event fibres `2,1` | Exact set-level W6-E §5 W1 nonvacuity [W] |
| `Anchored.empty_restriction_not_injective` | Two distinct singleton histories restrict to the empty history | Empty-anchor exclusion is necessary [W] |
| `Anchored.rooted_lifting_not_enough` | Source `∅,{0},{0,2},{1,3}`, map `0,1↦0; 2,3↦1`, has configuration injectivity, image preservation, coverage, and unique anchored event lifting, yet fibre sizes `1,2`; restriction of `{1,3}` to `{0}` is not admitted | New finite boundary: rootedness alone cannot supply PES prefix closure [W] |

**Gap.** For labelled poset configurations, prefix closure and the induced
local orders justify restriction, and a linear extension supplies the path.
Those arguments remain external. Requiring restriction for every admitted
subset is a declared stronger set-only specialization when inclusion is not
actual down-closed prefixhood. The result does not generalize A1–A4 to all
rooted set families; the explicit counterexample prevents that reading. There
is no formalized properness, history-surjectivity, least-base uniqueness,
event-surjectivity condition for unused events, observer recovery, or infinite
event fibration here.

### 12.2 Finite cofinal witnesses and positive data — W6-B

| Declarations | Proved content | Correspondence and limits |
|---|---|---|
| `Cofinality.finite_directed_has_top` | Every nonempty finite directed subset of any preorder has a member above all members | Finite directedness lemma used to delimit W6-B §2.1's witness format |
| `Cofinality.no_finite_proper_cofinal_family`, `no_finite_proper_cover` | A finite directed family of proper histories cannot cover every event; first theorem allows arbitrary carriers and infinite histories, second specializes to finite events/histories | No finite proper `CofScheme`; not the full countable equivalence or positive existence criteria |
| `Cofinality.full_cofAcc`, `jump_not_cofAcc` | Initial segments witness cofinal accumulation in `P(ℕ)`; `P(K) ∪ {ℕ}` for finite `K` has no strict cofinal sequence | Explicit positive and negative completions [W] |
| `Cofinality.no_finite_positive_certificate` | Every finite family of finite positive observations on `ℕ` has rooted completions on that same infinite carrier, both containing the top, with opposite `CofAcc` truth values | W6-B Definition 3.1/Theorem 5 positive-data obstruction, with a simpler jump completion; no closedness or infinitely-many-configurations claim |
| `Cofinality.positive_datum_witness` | Nonempty datum `{{0,1},{2}}` is realized by rooted `P({0,1,2}) ∪ {ℕ}` without cofinal accumulation | In-Lean witness; the datum itself need not be rooted [W] |

`CofAcc T` quantifies over one strict sequence of admitted histories covering
the entire natural-number carrier. It is not branch-relative generativity.
The witness index is an order on the sequence, not a physical global clock.
`Datum` has positive observations only; finite programs and global assumptions
are different inputs. The negative completion has finitely many configurations
on an infinite event carrier. Topological closedness, the specific disjoint-tail
construction, countable `CofAcc ↔ CofScheme`, FPA+PD/SC+PP, negative observations,
computability, randomness, ULRF compilation, and organized generativity remain
outside this formalization. These bounds concern what finite data establish,
not whether a system can sustain, repair, or reproduce organization.

## 13. Wave-8 finite core of Wave-7 composition and observation

All declarations in this section are in `CausalFabric.Wave8Formal` in
`Wave8Formal.lean`. The governing orientation is [DIRECTION.md](../../../DIRECTION.md):
distinguish observed behavior, admissible causal realization, and mathematical
representation. This addition tests two boundaries on necessary organization,
not a general account of sustained generativity. The lane record is
[W8-I_lean_wave7.md](../../../notes/computation_as_spacetime/wave8/W8-I_lean_wave7.md).

### 13.1 W7-D §4 — strict synchronous composition

**Carrier and exact correspondence.** `Tensor.System Q A` has an initial
residual and a total transition table. Every action is enabled; all outputs
are constant. `System.Reach` is the inductively generated finite-word
reachability relation. `Layout` supplies two local state spaces, initial
states, transitions, set-valued supports, and a functional chart. Its
`machine` generates exactly the reachable local tuples. `Layout.Strict`
requires both support families to be nonempty, distinct, and covering, local
containment closure, initial/refinement chart laws, and both exact-support
equalities. Nonempty supports under full masks have full ready sets, so the
all-shared guard and constant-output laws of W7-D are automatic in this
specialization. The chart is total for convenience; its value on unreachable
tuples has no operational meaning. [L]

| Declarations | Kernel-checked content | Correspondence / limits |
|---|---|---|
| `Tensor.Layout.Strict.chart_reachable`, `all_residuals_reachable` | Every reachable chart value follows a residual path; exact support coverage implies all residuals reachable | Load-bearing implication in W7-D's empty-fiber argument |
| `Tensor.collapse`, `singletonLayout`, `singleton_strict`, `singleton_lossless` | `Q=Bool`, `A=Unit`, initial false, every step true; singleton supports in each of two components form a strict lossless realization | Exact `(2,2)` witness for W7-D's `S`; no minimum-cost computation [W] |
| `Tensor.collapse_tensor_reach_iff`, `collapse_tensor_empty_fiber`, `tensor_counterexample` | Synchronous square reaches exactly equal Boolean pairs; no layout of that square is strict, for any local carrier types | The unpruned four-residual `S⊗S` has an empty realization fiber [W] |
| `Tensor.System.ExactlySynchronized`, `reach_tensor_iff` | Joint reachability equals Cartesian individual reachability under the named hypothesis | Applied to the actual chosen local machines, not merely to specifications |
| `Tensor.System.synchronized_of_stutters` | Identity actions on each composed state space imply exact synchronization | Explicitly implemented stutters; finite reachability induction supplies an action sequence |
| `Tensor.Layout.product_strict`, `product_lossless` | Rebracketed products of local states/supports preserve every strict law, and preserve losslessness, under synchronization | Full-mask/constant-output specialization of W7-D Proposition 3 |
| `Tensor.Layout.product_profile`, `profile_bounds` | Local-state cardinalities multiply; peak and sum obey the stated elementary upper bounds | No infimum, extended-natural cost, or optimal-witness submultiplicativity formalized |
| `Tensor.synchronized_product_witness` | Two-state factors with step `q OR a` and identity action false are strict/lossless; their product is strict/lossless and reaches a cross residual | Nontrivial positive finite instance of both product theorems [W] |

**Preserved boundary.** Synchronization is a hypothesis, not inferred from
individual reachability. The negative example has realizable factors and
unreachable cross residuals; the positive example adds identity transitions on
the actual local states. No residual pruning, replacement of exact supports by
upper approximations, or weakening of functional charts occurs. The generic
lemmas allow arbitrary carrier types; every stated counterexample and
nonvacuity instance is finite, and the cardinality corollary explicitly
requires `Fintype`.

**Gaps.** Partial masks, nonconstant outputs, proper-subset participation,
`k>2`, optimal costs/premia/asymptotics, and the metric-wise optimal-witness
corollary remain external. This is an independently defined strict carrier;
there is no proved conversion to `OperationalFactorization.DetMaskSpec`, whose
reachability relation also carries the residual, or to Python lab objects.
No numerical value `∞` is assigned to empty-fiber cost in Lean. Thus the
formal statement is the empty fiber and the conditional construction, not a
formal inequality comparing minima of arbitrary masked specifications.

### 13.2 W7-B §§1–2 — recoverability, forcing, and view-local tasks

**Carrier.** A set `F` is an already specified task/budget subfiber; `obs`
and `G` are arbitrary observation and target maps. `Fibers.Forced` includes
`F.Nonempty` and pairwise constancy of `G`. `Recoverable` is the kernel
condition on `F`; `Factors` is existence of an observation-to-value map
agreeing with `G` on `F`. A nonempty fiber supplies a default value outside
`obs '' F`; classical choice supplies representatives inside it. The budget
is explicit in `ObservationClosed budget F obs`. [L]

| Declarations | Kernel-checked content | Correspondence / limits |
|---|---|---|
| `Fibers.recoverable_iff_factors`, `forcing_decomposition` | Recoverability iff observation factorization; forcing iff a factor is constant across all observed profiles, on nonempty `F` | W7-B Theorem 1.1; generic set theorem |
| `Fibers.forced_recoverable`, `exact_observation_forcing_iff` | Forcing implies recoverability; converse when the observation is constant on the fiber | W7-B Theorem 1.1(ii–iii) |
| `Fibers.selection_triviality`, `selection_not_observation_closed` | Any attained value is forced by selecting its inverse image; selection separates an equal-observation/different-value pair and is then not observation-closed | Precise local-pair version of W7-B Proposition 1.2 |
| `Fibers.nonforcing_of_indistinguishable` | A task containing one member of a conflicting observational pair and closed under observations in the budget cannot force the functional | Both members must be admitted by the declared budget |
| `Fibers.recoverable_not_forced_witness`, `empty_not_forced` | On all Booleans, identity observation recovers identity but does not force it; an empty fiber never forces | Explicit nonvacuity and empty-fiber control [W] |
| `Fibers.Views.uniform_regular_views`, `regular_viewSet` | Every depth of a uniformly colored regular neighbor system has the same recursively defined view; the deduplicated view set is a singleton | Induction over all finite depths, not extrapolation from a finite enumeration |
| `Fibers.Views.cycle_degrees`, `cycle_simple_symmetric`, `cycle_views_equal` | Explicit C3/C6 tables are simple symmetric degree-two neighbor systems with equal view sets at all depths | Finite carrier witness; recursive views retain backtracking walks [W] |
| `Fibers.Views.cycle_task_nonforcing`, `view_local_witness` | Every task predicate on the shared view set that accepts C3 also accepts C6, so cannot force their vertex count; count is not recoverable from that view | Budget contains both sizes; no fixed-`N` assertion [W] |

**Gaps and precision.** The view is a recursively unfolded neighbor multiset
with a root color, not an induced metric ball or a formal graph-cover object.
No graph-fibration or topology library bridge is proved. Global collection
multiplicity and vertex count are deliberately absent from observation. The
explicit values `3` and `6` in `vertexCount` correspond to the carrier types
`Fin 3` and `Fin 6`; these are supplied examples, not emergent sizes. No
matched-size invariant, diameter/doubling/separator computation, general
anonymous protocol trajectory theorem, geometry-forcing classification, or
global task syntax is formalized. Nonrecoverability on an ambient class alone
does not imply nonforcing on every subfiber; the formal obstruction names the
specific pair and budget closure.

### 13.3 Scope and verification discipline

W7-G threshold/rule-C facts, W7-F spectator hardening and its no-go theorems,
and W7-A bounded-volume lassos were read as alternative targets but are not
part of this module. Their external claims are not certified by the expanded
Lean gate. Existing mathematical modules and the verifier are preserved;
`Integration.lean` imports the new module and adds 20 explicit axiom anchors.
All public theorems are additionally discovered/probed by the unchanged
verifier. Its coverage counts appear at the top of this record; they attest
the proof artifacts, not correspondence to laboratory JSON, geometry,
constructional dependence, or organized generativity.

## 14. Wave-9 finite core of Wave-8 repair and production

All declarations below belong to `CausalFabric.Wave9Formal` in
`Wave9Formal.lean`. The governing [DIRECTION.md](../../../DIRECTION.md)
question is which operational features support maintenance and construction,
and which are supplied by the observation/intervention model. The two carriers
remain distinct. Their common contribution is a boundary on inferring
organization from repair or closure alone. The full orientation, commands,
validation and residual gaps are in
[W9-I_lean_wave8.md](../../../notes/computation_as_spacetime/wave9/W9-I_lean_wave8.md).

### 14.1 W8-A Definition 2.5, corrected Lemma 2.6(b) and multi-block witness

**Carrier.** `Repair.erase D w` returns `none` on erased blocks and `some (w i)`
elsewhere. The supplied deterministic channel `ρ : (S → Option Q) → S → Q`
receives only this survivor. `Restores` requires `ρ (erase D w) = w` for every
valid word and admitted damage. This specializes W8-A to an injective observed
type, represented by the entire valid word; it is stronger than restoration
of an arbitrary many-to-one observation. `Dep W damage ρ i j` is exactly
survivor variation: `i` erased, `j` surviving, two valid words agreeing at
all other surviving coordinates, but different repaired values at `i`.
`CoordinateInjective` means each single-coordinate projection is injective
on the valid words. [L]

| Declarations | Kernel-checked content | Correspondence / limits |
|---|---|---|
| `Repair.no_dep_of_spare`, `no_dep_of_damage_card` | Another agreeing coordinate forbids dependence; sufficient bound `card(D)+1 < card(S)` | Mechanism of corrected W8-A Lemma 2.6(b); works for any deterministic channel, without needing restoration |
| `Repair.single_erasure_no_dep` | Coordinate injectivity, `card(S)≥3`, all `card(D)≤1` imply no edges | W8-A audit correction E1; does not extend to arbitrary multi-block damage |
| `Repair.singleDamage_iff_card`, `doubleDamage_iff_card` | Explicit damage lists equal all erasures of size at most one/two on `Fin 3` | The empty damage is present in both families [W] |
| `Repair.replica_coordinate_injective`, `replica_restores`, `replica_single_restores` | `000,111` are coordinate-injective and exactly repairable for both damage families | First available survivor is copied; no target input or hidden oracle [W] |
| `Repair.replica_single_no_dep`, `replica_multiblock_dep`, `replica_double_dep_iff`, `replica_boundary_witness` | Single erasures give no edges; double erasures give precisely `i≠j`, including `0` depending on `2`; valid words and damaging interventions are nonempty | Exact W8-A Lemma 2.6(b) counterexample / lab Part A [W] |

**Manual lab mapping.** `w8a_lab.py::audit_code` groups survivors by their
coordinates outside `D ∪ {j}` and tests the repaired `i` values; this is the
same quantification as `Dep`. Its two binary constant words correspond to
Lean's Boolean functions on `Fin 3`. On admitted survivors the explicit Lean
repair is the unique replica completion. Off-domain default behavior is
irrelevant. No Python-to-Lean extraction or equivalence theorem is asserted.

**Gaps.** The parity/replica four-type comparison, binary four-word parity-coset
rigidity, task-refinement and implementation preorders, staged tree/novelty
semantics, checksum padding and spectator no-go are not formalized. Dependence
remains relative to the declared block presentation and damage family.

### 14.2 W8-K Proposition 1 and Theorems 1–3

**Carrier.** A `Production.Reaction X` has finite `input` and `output` sets;
`Fabric X` is a set of reactions. `Closed`, `SelfProducing`, `SourceFree` and
`Organization` match W8-K §1.2. In particular, self-production requires a
nonempty reactant set contained in the candidate set. `Generated` is a finite
derivation tree. `closure_eq_intersection` proves that its carrier is exactly
the note's intersection of closed supersets, rather than assuming this bridge.
Rules add products and do not consume inputs; empty-output rules cause no
deletion. Generic closure lemmas allow arbitrary type universes and reaction
sets; saturation and cycle necessity explicitly require a finite universe. [L]

| Declarations | Kernel-checked content | Correspondence / limits |
|---|---|---|
| `Production.closure_eq_intersection`, `subset_closure`, `closure_mono`, `closure_idempotent`, `closed_iff_closure_eq` | Least-closed-superset semantics; extensive, monotone, idempotent closure | W8-K Proposition 1(1) [L] |
| `Production.absorption`, `organization_no_strict_expansion` | Every generated subset of a closed set is contained in it; no strict expansion of a closed organization | W8-K Theorem 3(1); valid even for infinite type universes [L] |
| `Production.closure_selfProducing`, `closure_organization` | Source-free closure preserves self-production and makes a nonempty seed an organization | W8-K Theorem 3(2); no claim for source-created types [L] |
| `Production.finite_stationary_round`, `finite_closure_reached` | A stationary round and exact closure occur by `Nat.card X` parallel expansions | W8-K Proposition 1(3)/Theorem 3(3); proof by cardinality growth, not an enumerated cap [L] |
| `Production.finite_selfProducing_cycle` | A nonempty self-producing set in a finite universe forces a nonempty closed dependency walk | W8-K Theorem 2(1). Acyclicity is irreflexivity of transitive closure; no separate simple-cycle extraction. Source-freeness of unused rules is unnecessary because self-production already excludes source producers [L] |
| `Production.cycle_not_sufficient_witness` | `a+b→a, b→∅` has a dependency self-loop and no organization | Exact W8-K Theorem 2(2) counterexample, with source-freeness checked [W] |
| `Production.closed_withLoops_iff`, `closure_withLoops`, `renewal_not_determined_by_closure` | Self-loop decoration preserves all closure observations; `a→∅` has no organization while adding `a→a` gives one | W8-K Theorem 1, exact one-type nonvacuity [L, W] |
| `Production.expansion_witness` | `a→a, a→b`: `{a}` self-produces and strictly expands to closed self-producing `{a,b}`, which is absorbing | W8-K Theorem 3(4); no uniqueness claim for organizations in this formal statement [W] |

**Manual lab mapping.** `cpf_lab.py` uses finite sets, subset enabling, union
of products, the same non-source self-production condition, and reactant-to-
product dependency edges. Its `closure_rounds` parallel update corresponds to
`expand`/`rounds`. `closure_eq_intersection` and `finite_closure_reached` supply
the mathematical bridge between the two closure definitions; there is no
mechanically checked link to the Python implementation or result tables.

**Gaps.** Arbitrary fair asynchronous schedules, the infinite acyclic
descending-producer example, interactive closure with sources, source masking,
spectator invariance, minimum construction bases and the bounded enumerations
remain external. No rule consumption, turnover, stoichiometry, conflict,
rate, new-type generation, semantic joint-construction operation or physical
interpretation is present. The parallel-round index is a proof device.

`Integration.lean` adds the import and 15 explicit axiom anchors. The unchanged
verifier additionally discovers and probes every public theorem. Older
mathematical modules, prior-wave research files, laboratory results and the
verifier are preserved. Verification counts attest these formal claims only.


## 15. Wave-10 finite core of Wave-9 construction and repair

All declarations here belong to `CausalFabric.Wave10Formal` in
`Wave10Formal.lean`. Following [DIRECTION.md](../../../DIRECTION.md), the
question is what composition and interventions require of organization, and
what an order representation loses. The full orientation, commands and limits
are in [W10-I_lean_wave9.md](../../../notes/computation_as_spacetime/wave10/W10-I_lean_wave9.md).
The two carriers remain separate; no equivalence between them is asserted.

### 15.1 W9-A Definition 2.1 and Lemmas 3.1–3.2 / Theorem 3.3

**Carrier.** `Semantics.System B` has `impl : Finset B → B → Prop`,
monotonicity, singleton identity, substitution through a finite intermediate
resource set, and a binary parallel operation with introduction and both
projections. These are explicit model hypotheses (structure fields), not new
logical axioms. `Dominates a b` means `impl {a} b`, matching W9-A's orientation
`a ⪰ b`. `Equivalent` is mutual dominance; `JointSep` and `JointDom` retain
incomparability and both single-resource exclusions. [L]

| Declarations | Kernel-checked content | Correspondence and limits |
|---|---|---|
| `System.join_collapse`, `jointDom_collapses` | Joint implementation plus dominance of both inputs gives equivalence to their parallel pair | W9-A Lemma 3.1; incomparability is not needed for collapse itself |
| `System.finite_ceiling` | Every nonempty finite resource set implements some behavior dominating all its implementable behaviors | W9-A Lemma 3.2(2); the top is constructed by finite induction using pairing, not postulated |
| `System.prior`, `staged_closed`, `staged_ceiling` | `prior P b (n+1) = P ∪ {b₀,…,bₙ}`; realizable base and successor clauses imply all stages are implementable from P and have one fixed implementable ceiling | W9-A Theorem 3.3 with corrected base condition; stage indices are proof bookkeeping |
| `System.escape_requires_failed_hypothesis` | A stage outside the initial closure contradicts the conjunction of base and step hypotheses | Corrected failure clause; no unconditional external-primitive inference |
| `capabilities`, `capabilities_dominates` | Resource behaviors are finite atom sets; implementation is containment in the union of supplied capabilities; all system hypotheses are proved | Explicit model, not the Boolean-circuit/oracle protocol model |
| `jointDom_nonvacuous`, `jointSep_not_jointDom` | Two Boolean atoms give dominance jointness; four atoms give non-separable jointness without dominance | Nonempty finite witnesses with distinct incomparable resources [W] |
| `exampleStage_from_primitives`, `staged_nonvacuous` | Two singleton primitives, strict initial expansion and all infinitely indexed stage premises satisfy the ceiling theorem on a finite carrier | Nonvacuity includes the actual induction hypotheses [W] |
| `missing_base_counterexample` | A constant external singleton has every successor realizable from predecessors while the base is outside the primitive closure | Explicit counterexample to deleting the base hypothesis [W] |

**Gaps.** Finitarity I5 is avoided by using finite resource sets throughout;
there is no extension of `impl` to arbitrary resource sets or proof of
`ℳ(ℳ(P))=ℳ(P)` in that language. No protocol syntax, HKR transfer, Boolean
clone enumeration, CAF consuming dynamics, advice semantics, or gadget/noise
reduction is formalized. A finite primitive set does not imply a finite
semantic closure or finite height. The finite capability model witnesses
consistency of the abstract assumptions; it is not a re-encoding of W9-A's
Boolean clone lab. No automatic extraction from that lab is claimed.

### 15.2 W9-J Theorem 3 and W3/W4 finite antimatroids

**Carrier.** `Feasible.Antimatroid F` requires an empty feasible set, binary
union closure, and single-element accessibility of each nonempty member.
`DeletionRobust F S` requires `S ∈ F` and feasibility after every single
delete. `Forces F x y` quantifies over feasible sets containing y. `Down R S`
is lower closure for a supplied relation R; `Represents R F` requires exact
equality of feasible sets and downsets, not merely inclusion. The witnesses
also prove that the full carrier belongs to F. [L]

| Declarations | Kernel-checked content | Correspondence and limits |
|---|---|---|
| `down_inter`, `represented_intersectionClosed` | Every binary-relation downset representation has intersection-closed feasible sets | Necessary half of W9-J Theorem 2, including relations beyond partial orders |
| `robust_down_no_strict_prerequisite`, `robust_down_primitive` | In a robust downset every prerequisite of y equals y; each surviving element's singleton is feasible | W9-J Theorem 3; the proof needs neither order laws nor antimatroid laws |
| `robust_dependency_no_representation` | A robust feasible set with a nonprimitive element refutes all binary-relation downset representations | Finite-support formulation of the repair/order obstruction |
| `w3_antimatroid`, `w3_full`, `w3_robust`, `w3_nonprimitive` | Exact seven-member family on Fin 3, full and deletion-robust, with `{2}` infeasible | W9-J W3; all hypotheses checked by kernel `decide` [W] |
| `w3_disjunctive`, `w3_forcing_identity`, `w3_no_representation` | Feasibility is exactly `2 ∈ S → 0 ∈ S ∨ 1 ∈ S`; forcing is equality; no relation represents it | Derived disjunction despite absence of distinct global forcing [W] |
| `w4_antimatroid`, `w4_full`, `w4_not_intersectionClosed`, `w4_no_representation` | Exact eight-member family on Fin 4 is full and non-poset | W9-J W4 counterexample [W] |
| `w4_robust_iff`, `w4_robust_all_primitive`, `repair_boundary_witness` | Only ∅ and `{0}` are robust in W4; they have only primitive elements | Non-poset feasibility alone does not guarantee robust dependency [W] |

**Manual correspondence.** `w3` and `w4` list exactly the sets in W9-J
§§2.2–2.3, with the same numerical labels as the lab. They are checked inside
Lean, not loaded from a bounded census. The W9-J phrase “every element is
individually constructible” in the W3 forcing-order paragraph cannot mean
singleton-feasible: `{2}` is explicitly infeasible. The proved statements keep
the correct distinction between occurrence, singleton feasibility and forcing.
The prior note is preserved.

**Gaps.** No general converse to the intersection-closure representation
criterion, antimatroid normal-form construction, multiset/support simulation,
valuation count, consuming history, or census theorem is included. Deletion
feasibility is not restoration, a repair algorithm or a time/resource guarantee.
The result excludes an exact fixed-order representation of these feasible
supports; it does not exclude an event unfolding with alternative occurrences.
No physical geometry or sustained-generativity conclusion follows.

`Integration.lean` imports the new module and adds 17 explicit axiom anchors.
The unchanged verifier independently discovers and audits all new declarations
and public theorem probes. Earlier mathematical modules and prior-wave
research artifacts are preserved.

## 16. Wave-11 maintenance and information-preserving repair

All declarations below are in `CausalFabric.Wave11Formal` in
`Wave11Formal.lean`. The governing [DIRECTION.md](../../../DIRECTION.md)
question concerns maintaining distinctions through use, decay and damage.
The orientation and exact validation record are in
[W11-H_lean_cores.md](../../../notes/computation_as_spacetime/wave11/W11-H_lean_cores.md).
These finite cores support W11's constructive direction by separating necessary
maintenance and repair information from insufficient scalar evidence. They do
not construct an open-ended local world.

### 16.1 W10-G E1, E2.1, E4 and E5

**Model.** `Maintenance.update δ η a u = (1-δ)*a + η*u` over exact rationals.
The finite-edge aggregate is independent of any graph representation.
`Diamond = ℚ × ℚ` records equal per-edge loads on each of two disjoint
length-two routes. `diamondStep` selects A iff `2α ≤ g+2β`; this is exactly
the route comparison after subtracting A's baseline cost, with ties to A.
`total (α,β) = 2α+2β` counts all four edges. `thresholdStep` describes a
mandatory link used iff `θ≤a`, or the equal-load specialization on the unique
two-link path. These are supplied synchronous specializations, not a derived
clock, local routing algorithm or geometry. [L]

| Declarations | Checked content | Correspondence and boundary |
|---|---|---|
| `Maintenance.update_invariant`, `capacity_box`, `trajectory_box` | `0≤a≤η/δ` preserved for `0<δ≤1`, `η≥0`, `0≤u≤1`; induction over every finite iterate | W10-G E1(i). Division-free form uses `δ*c=η`; arbitrary bounded usage, not necessarily a path |
| `Maintenance.aggregate_update`, `graded_full_decay`, `diamond_total` | Exact finite sum recurrence; at `δ=1`, total usage `ℓ` gives activity `ηℓ`; diamond recurrence has increment `2η` | E1(ii). Fixed usage sum is explicit; no route-existence premise is silently omitted |
| `Maintenance.full_decay_fixed_iff`, `full_decay_two_cycle` | For `η>0,g≥0,δ=1`, fixed point iff `2η≤g`; below it `(η,0)` and `(0,η)` form a distinct 2-cycle | E2.1(iii), including the equality/tie case; not all-δ classification |
| `Maintenance.phase_step`, `phase_total`, `phase_distinct`, `phase_nonnegative` | At `δ=1/2,η=1,g=0`, `(4/3,2/3)` and `(2/3,4/3)` exchange; both nonnegative, both total 4 | Exact E4 witness with each coordinate repeated twice on the four-edge carrier [W] |
| `Maintenance.no_strict_descent_on_cycle` | No real-valued function strictly decreases on both steps of that orbit | E4 obstruction, not a classification of non-strict Lyapunov functions |
| `Maintenance.inactive_stays_inactive`, `inactive_forever`, `zero_absorbing` | For `0≤δ≤1`, nonnegative activity strictly below threshold remains below it for every iterate; positive threshold makes zero absorbing | Scalar specialization of E5(i), no general disconnection theorem |
| `Maintenance.positive_fixed_iff` | For `δ>0,η>0`, a positive scalar fixed point exists iff `θ≤η/δ` | Exact mandatory-link E5 capacity criterion; no claim that all initial conditions reach it |
| `Maintenance.threshold_witness` | `3→5/2→9/4<5/2` then inactive forever at `δ=1/2,η=1,θ=5/2`; `a=2` fixed and zero absorbing at `θ=1` | Collapse, persistence and failure-to-recover controls [W] |

**Gaps and precision.** The graph-to-symmetric-pair identification is manual;
there is no Lean path library bridge or enumeration of general route candidates.
General E2, gradient telescoping/convergence E3, observer examples E6, arbitrary
graph disconnection, the all-parameter partial-decay 2-cycle formula and the
intermediate gap window are not proved. Rational activities specialize the
note's real model. The general E2.1(ii) prose assertion that the selected-route
cost is equal at both phases requires `g=0`: at a positive baseline gap the
cost difference is that gap. This module uses the stated `g=0` witness and
does not inherit the broader cost-equality wording. The prior note is preserved.

### 16.2 W10-J Theorems 1(3), 2 and 3(b)

**Model.** `Information.Repairable F damage target` requires a map from the
survivor type to an admissible member of `F` with the original target value.
The map sees only the survivor. There is no constraint on computation,
locality, cost, material availability or allowed reconstruction transitions.
`Input b` is `Fin b → Bool`, and `Role b` maps those inputs to a Boolean.
`Formula b` has variable, NOT, AND and OR constructors and a recursive
evaluation; it is a finite fan-in syntax, without a free-constant constructor.
`Presentation` is a fixed three-event chain with a supplied first value and
two COPY/NOT/constant rules. Its completion forgets those rules. [L]

| Declarations | Checked content | Correspondence and boundary |
|---|---|---|
| `Information.repairable_iff`, `no_repair_of_collision` | On nonempty `F`, admissible target-preserving repair exists iff equal survivors imply equal targets | W10-J Theorem 2. Classical representative choice; nonempty class supplies an off-image default |
| `Information.rule_erasure_boundary` | Two rule choices at a fixed false source cannot both be repaired after total rule erasure; retaining the choice permits repair | Abstract two-world COPY/NOT witness, not a rule-execution or repair protocol [W] |
| `Information.role_count`, `role_cap`, `formula_role_cap` | At most `2^(2^b)` binary role functions in any finite sample of event indices; same bound for evaluated formulas | Theorem 1(3) after deterministic factorization is supplied; no general well-founded-DAG existence/uniqueness proof |
| `Information.one_bit_role_sharp` | Variable, negation, contradiction and tautology have four distinct roles at `b=1` | Nonempty exact syntax/evaluation witness; no all-b basis completeness or minimum-depth census [W] |
| `Information.presentation_witness`, `support_not_determined_by_completion` | Completed chain `(false,true,false)` has supplied counts 1 and 3; no function of completed labels recovers supplied count for all presentations | Theorem 3(b), on the same fixed chain; no basis-relative minimum-source theorem [W] |

The role count is a bound on Boolean functions, not on all operational types
or algorithms. It permits initial semantic expansion within the cap. It says
nothing about infinite interfaces, stochastic outcomes or unbounded alphabets.
W10-J's unrestricted-support vacuity, law trilemma, full DAG determination and
probabilistic reading are not asserted by this module.

### 16.3 Shared nonvacuity and synthesis

`Information.aggregate_cannot_repair_phase` applies the general collision
theorem to the exact maintenance cycle: both distinct Boolean phase labels
leave survivor `total(phase b)=4`, so no uniform reconstruction can restore the
phase. `phaseRecord b` observes whether the first route load is below 1;
`phaseRecord_exact` and `phase_record_repairs` prove that this single bit
suffices. Thus the maintenance and repair cores meet on the same evaluated
orbit, with negative and positive record controls. [L, W]

This is a useful boundary for constructive worlds: report what survives
damage, not just an activity aggregate. The record is still a supplied
observation and the reconstruction map has no local implementation. There is
no theorem equating oscillation with generativity, and no comparison of
geometric and low-diameter carriers. W10-D/F were read but are not formalized
here. No laboratory results were rerun, extracted or silently rewritten.

`Integration.lean` adds the import and 19 explicit anchors; the unchanged
verifier independently discovers all public theorem probes and all constants.
Earlier mathematical modules and prior-wave research artifacts are unchanged.
The preserved `cf_verify_w11.json` report (SHA-256 `cd2db05c…be11797`,
unchanged) embeds generation-worktree absolute paths rooted at
`pi-worktree-dec16ac3-9e51-4c08-b0da-99c58a58ad9d-s0-0`; the post-audit
independent full-verifier rerun in the integrated worktree passed with 25/25
modules, 2411 constants, 1404 theorem constants, 1097/1097 probes, 0
violations, allowed axioms only `propext`/`Classical.choice`/`Quot.sound`.
