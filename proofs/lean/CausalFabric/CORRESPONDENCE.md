# CausalFabric — Operational Correspondence Record

*Wave-2 Computation-as-Spacetime Lean formal core, `proofs/lean/CausalFabric/`.*

**Governing documents read in full:** `DIRECTION.md`,
`COMPUTATION_AS_SPACETIME_PROGRAM.md`,
`notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md`, and every file in
`proofs/lean/CausalFabric/`. Representative Wave-2 theory notes and laboratory
artifacts consulted: `T1_generativity_predicate.md`,
`T2_resource_forcing_geometry.md`, `T5_observer_bootstrapping.md`,
`T6_effective_dependence_intervention.md`, `T7_infinite_locally_finite.md`,
`T10_composition_first_axioms.md`, `ALT_FRAMEWORK_B.md`;
`experiments/computation_as_spacetime/wave2/{lab_core.py,test_lab_core.py}` and
the `L1`–`L8` directories (READMEs, scripts, and `results.json` summaries).

**Evidence labels in this record.**

- **[L]** Lean-kernel-checked declaration in the named module.
- **[W]** Explicit finite witness inside Lean (checked by `decide`, `simp`, or
  a small proof in the module).
- **[E]** Executable laboratory artifact or note witness *outside* Lean; it is
  cited for operational correspondence, not mechanically extracted from Lean.
- **[N]** Informal note/prose statement only; not formalized.

**Verification snapshot (authoritative gate re-run for this record).** From the
repository root:

```bash
python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py \
  --json-out /tmp/cf_verify_correspondence.json
```

`generated_utc = 2027-01-01T23:32:57Z`; exit code `0`, `passed = true`.
Modules compiled in dependency order: `Compatibility`, `Config`, `Generativity`,
`Observers`, `Resources`, `TimePresentation`, `Integration`. Static scan: 7
files, 0 forbidden hits, 0 advisory hits. Compilation: all 7 modules rc 0, 0
errors, 0 `sorry` warnings. Integration: pass. `Lean.collectAxioms` audit:
`checked=557`, `theorems=316`, `violations=0`. Explicit `#print axioms` probe:
218 requested, 218 observed, 0 missing, 0 violations. Standard axioms only:
`propext`, `Classical.choice`, `Quot.sound`. This matches the machine-readable
snapshot in `README.md` (apart from timestamp) and supersedes no source edits.

**Reading guide.** This document maps each module's load-bearing definitions and
theorems to (i) its operational definition/model, (ii) an executable lab
artifact or finite witness where one exists, (iii) assumptions/scope, (iv) a
nonvacuity witness, and (v) correspondence gaps. "Nonvacuity" means the
hypotheses are demonstrably satisfiable; where the witness is not inside Lean,
that is stated explicitly. No novelty claim is made for standard order-theoretic
or pigeonhole facts.

---

## 0. Cross-module correspondence gaps (read first)

1. **No single formal carrier matches the Wave-2 possibility fabric of T1.**
   T1's fabric is a stable labelled event structure
   `(E, Con, ⊢, λ)` with consistency, enabling, and labels [N]. The Lean modules
   use four separate carriers: `Config.Fabric` (finite hereditary configuration
   families), `Compatibility.ConstraintFamily` (extensional local relations),
   `Observers.Fabric` (finite partial order), and `Resources.LocalSystem`
   (finite graded deterministic Boolean DAG). No Lean theorem relates these
   carriers to each other.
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
   `necessity_clauses` and `configuration_local_order` are not formalized.
4. **Generativity is not the full T1 predicate.** `Generativity.lean` proves
   finite-state pigeonhole/periodicity and a cardinality obstruction for
   *designated* reflective chains. It does **not** formalize T1's operational
   type equivalence, intervention-sensitive strict constructional extension
   (`⊏`), constructional generativity (`CG`), unbounded accumulation (`UA`),
   self-reproduction (`SR`), the W0–W7 separation table, or observer-relative
   open-ended development. The reflective `model` and `fresh` maps are
   supplied by the structure, not derived from local rules or operational
   novelty.
5. **Resources is Boolean, deterministic, and graded; its docstring witnesses
   are not Lean definitions.** `Resources.lean`'s module docstring advertises
   nonvacuous witnesses ("fan-in-2 parity tree on 4 inputs attaining 4=2^2; a
   star realization ...; a serialized-input equality chain"). Those are **not**
   defined or proved in `Resources.lean`; they live in T2/T6 and the lab. The
   Lean file has no concrete `LocalSystem` witness at all.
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
9. **No physical/geometric conclusion is formalized.** None of the seven
   modules assumes or derives a metric, dimension, Lorentzian structure,
   quantum structure, gravity, or a continuum limit. Any such reading requires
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
  conditions) and `configuration_local_order` are not in Lean. The lab keeps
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
  of the triple, but **not** L8's `no_poset_plus_binary_conflict_reproduces_family`
  or `prime_event_structure_model_search`; those are external oracle checks.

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
  two-source Boolean rule; no concrete `LocalSystem` instance is declared in
  `Resources.lean`. [N, hand-checked; no in-module named witness]
- **Correspondence gaps.** No theorem asserts existence of compatible
  valuations. `Essential` is language-level comparison of compatible
  valuations, not a formal intervention semantics (mechanism replacement,
  clamping, or probe); syntactic dependency, effective influence, and realized
  correlation from T6/L1 are not formalized as separate layers. General finite
  local alphabets are not covered (Boolean only). The L1 result that effective
  dependence is background-dependent and need not be transitive has no Lean
  counterpart.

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
  attains the recurrence. The docstring's "fan-in-2 parity tree on 4 inputs
  attaining 4 = 2^2" is **not** a Lean declaration; it is an external T2/L1
  witness. [N]
- **Correspondence gaps.** Lean proves the upper bound, not an explicit depth
  lower bound `d ≥ log_b n` as a named theorem; no concrete tree or star
  witness; no statement about topology/dimension. The nonvacuous fan-in/star
  examples in the module docstring are prose only and should not be cited as
  Lean results.

### 4.3 Down-set boundary and separated-frontier capacity

- **Load-bearing results.** `downSet`, `boundary`, `mem_boundary`,
  `ancestor_mem_of_downSet`, `sourceCone_subset_of_downSet`,
  `boundary_separates`, `boundary_card_lower`. [L]
- **Operational meaning.** If `A` is a finite down-set and `o ∉ A`, compatible
  valuations that agree on all sources outside `A` and on every outgoing
  boundary event of `A` agree at `o`. If additionally `ι` is a family of
  `2^n` input states agreeing on sources outside `A` whose outputs at `o` are
  pairwise distinct, then `n ≤ |boundary A|` (equivalently
  `|ι| ≤ 2^{|∂A|}`): the boundary has at least `n` Boolean events. [L]
- **Executable lab / witness.** `L1` anonymized spacetime fabrics and causal
  templates; T2 Theorem 3.2 `[H]` (one-way communication/frontier capacity bound
  with arbitrary bit-capacity `b_v`, equality attaining `n`); T6 `[N]`. [E/N]
- **Assumptions / scope.** `A` finite down-set; `o ∉ A`; `ι` Fintype with
  `Fintype.card ι = 2^n`; `hout` sources outside `A`; outputs at `o` pairwise
  distinct; compatible valuations exist; Boolean values; boundary counted as
  number of events (one bit each). [L]
- **Nonvacuity.** A two-event system `s → o` with `A = {s}`, `o ∉ A`, rule
  copying the source, and `Fin 2` inputs gives boundary `{s}`, `n = 1 ≤ 1`;
  satisfiable. [N, hand-checked; no named in-module witness]
- **Correspondence gaps.** No formal one-way communication complexity, no
  equality-function instance, no serialized-input counterexample, no general
  bit-capacity `∑ b_v`, and no tightness theorem. The docstring's star and
  serialized-equality witnesses are **not** in Lean. Boundary is only the
  outgoing boundary of a down-set; no other cut/separator notion or
  non-deterministic/conflict case.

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
  type-count bound `2^{N_m^2}` is not formalized. Finite-capacity collapse is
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
  formalized here. `ReflectiveChain` has no requirement that stages or models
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

**Role.** `Integration.lean` is an aggregate import root (`Compatibility`,
`Config`, `Generativity`, `Observers`, `Resources`, `TimePresentation`) and an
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
- **Nonvacuity.** At the recorded run: 557 constants checked, 316 theorems,
  0 violations; 218 public theorem `#print axioms` probes, 218 observed, 0
  missing, 0 violations; 7 modules compile with 0 errors and 0 `sorry` warnings.
  [verified]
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
| `lab_core.py`, `test_lab_core.py` | Stdlib finite possibility fabrics; rooted/hereditary regimes; forcing preorder/quotient; conflict; `necessity_clauses`; config-local order; linear extensions; observer projection; canonical JSON; exhaustive 3-token checks; hereditary degeneracy test | `Config.lean` (forcing/quotient/ternary); partly `Compatibility`/`Observers` concepts | Lab keeps non-hereditary families; Lean `Fabric` is hereditary only; config-local order/necessity clauses not in Lean; exhaustive test is external |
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
| `Resources.lean` | **No concrete `LocalSystem` witness in module.** Hypotheses satisfiable by trivial one-source system; no named fan-in tree/star/serialized equality | `L1` anonymized CA fabrics; `L5` effective arity; T2 cone/frontier theorems and examples; `L8` benchmark families |
| `Generativity.lean` | `transientStep` (transient + exact period-2); `finReflectiveChain` (`Fin (n+1)`); `natSucc_orbit_injective`; `natSucc_infinite`; `DupStage` single-module obstruction (`n≥2`) | `L8` eventual periodicity instances; `L5` period-2/duplication/noise controls; `L3` ether/glider/noise controls; T1 W0–W7 schemas |
| `TimePresentation.lean` | `TwoAntichain` (two extensions disagree); `DiamondPoset` (`rank_coverPreserving`, `rank_unique`, `rank_fiber_left_right`, `retiming_example`) | `L2` exact enumerations of 6 finite posets, 3 strict layerings on diamond, 1 cover-preserving, retiming; `L5` arrow target |
| `Integration.lean` | Verifier run: 7 modules, 557 constants, 316 theorems, 218 axiom probes, 0 violations | Python verifier + external L8 oracle; no semantic correspondence check |

---

## 10. Residual risks and bottom line

- **Overclaim risk.** `README.md`'s prose table is broader than the Lean
  declarations in two places: (a) `Resources.lean` docstring/README mention
  parity-tree, star, and serialized-equality witnesses that are not in Lean;
  (b) `Generativity.lean` formalizes deterministic finite-state and
  designated-model cardinality obstructions, not T1's constructional
  generativity predicate. This record narrows those claims; the corrected
  `README.md` row for `Resources.lean` removes the false implication that those
  witnesses are Lean results.
- **Carrier fragmentation risk.** The four Lean carriers
  (`Config.Fabric`, `ConstraintFamily`, `Observers.Fabric`, `LocalSystem`) are
  not related by Lean theorems. Cross-module claims in the Wave-2 program must
  not be read as a single formal theory.
- **Definitional locality risk.** `Observers.causal_horizon_locality` and
  `record_eq_of_boundary_view_iso` are consequences of `recordAt`'s definition
  and `Architecture.respects_iso`; they do not establish locality of an
  arbitrary physical readout.
- **Lab linkage risk.** External lab results remain independently checked
  (L4 `independent_check.py`; L8 `all_checks_passed`; L2 tests; etc.) but are
  not extracted into Lean. The verifier proves compilation and standard axioms,
  not correspondence.
- **What is solid.** Every listed Lean result compiles under
  `leanprover/lean4:v4.37.1` with Mathlib and uses only standard axioms, with
  no `sorry`/`admit`/`native_decide`/`unsafe`/custom `axiom`, and all public
  theorems pass the `#print axioms` probe. The finite witnesses in `Config`,
  `Compatibility`, `Observers`, `Generativity`, and `TimePresentation` are
  genuine in-Lean nonvacuity checks.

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
