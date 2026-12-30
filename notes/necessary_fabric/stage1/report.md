# Necessary Fabric Stage 1 Report — The Fabric of Sustained Generative Organization

Governing vision: [`DIRECTION.md`](../../../DIRECTION.md). Required orientation
record: [`orientation.md`](orientation.md). Status: Stage 1 finite operational
preliminaries complete; all physical/quantum/gravity/biological lifts remain
unclaimed. Exact numerical results below are from
`experiments/necessary_fabric/stage1/data/raw.json`; claim statuses are from
[`claims.tsv`](claims.tsv).

## 1. Orientation summary

`DIRECTION.md` asks what computation's existence requires of the world,
turned around from operational distinctions rather than a prior theory of
matter, space, time, or quantum mechanics. Stage 1 asks what a world's causal
fabric must support for sustained, generative organization, without assuming a
primitive global clock, foliation, spatial lattice, metric, dimension, fixed
graph topology, or physical substrate; which requirements are necessary across
an explicitly delimited class of realizations; which are contingent on
implementation, representation, or observer access; and what extra axioms a
geometric, quantum, or gravitational lift would require.

Alternative explanations kept live: organization as observer compression;
static persistence vs periodic repetition vs functional persistence vs
generativity; fast global communication in a low-diameter network mistaken for
geometric organization; fixed external geometry vs internal
organization-relative geometry; logical viability vs evolutionary selection.
Stage 1 treats finite deterministic local-event worlds as an explicit
specialization, not a primitive model of the universe. Counts of theorems,
Lean lines, tamper probes, and certificates are treated as verification
scaffolding, not as the measure of conceptual progress.

## 2. What was built

- **Operational core** (`experiments/necessary_fabric/stage1/core.py`): finite
  asynchronous local-event worlds; events read declared sites and write at most
  one site; finite event/protocol words; exact rational event-count costs;
  observation projections/traces; exact finite interface bisimulation;
  organizational profiles for closure, single-damage recoverability, repair
  cost, and expanded-role generativity. No global clock, foliation, spatial
  lattice, metric, dimension, or fixed graph topology is assumed.
- **Six independent lanes** (`lane_a.py`–`lane_f.py`), exact data artifacts
  (`data/raw.json`, `data/results.json`, `data/lab/...`), an independent
  stdlib-only verifier (`verifier.py`), and Lean formalization
  (`NecessaryFabricStage1.lean`).
- **Stage notes**: orientation, claims ledger (9 rows), theorem map (3 rows),
  lane notes, prior-art source review, status, assumptions, evidence record,
  discoveries.

## 3. Lane results (exact)

### Lane A — persistence, repair, closure, generativity

Five control profiles (ordered as in `raw.json` summary):

| Profile | `closed_internal` | `recoverable_from_each_single_damage` | `generative` | `max_repair_cost` | `new_structure_reachable` | `reachable_state_count` |
|---|---:|---:|---:|---:|---:|---:|
| `dying` | true | false | false | `"0"` | false | 1 |
| `static` | true | true | false | `"0"` | false | 1 |
| `noisy_non_generative` | true | true | false | `"0"` | false | 2 |
| `repair` | true | true | false | `"1"` | false | 1 |
| `reproductive_repair` | true | true | true | `"0"` | true | 3 |

`dying`: two sites, initial `(1, 1)`, damage events `die0`, `die1` unrecoverable.
`static`: two sites, `(1, 1)`, no declared damage events; vacuously recoverable
but generates nothing. `noisy_non_generative`: two sites, initial `(1, 0)`,
roles `[0]`, reachable `(1, 0)` and `(1, 1)`; site `1` toggles without new
organizational role. `repair`: two sites, `(1, 1)`, `damage0` and `damage1`
repaired at max cost `1` (`repair0`, `repair1`). `reproductive_repair`: three
sites, initial `(1, 0, 0)`, roles `[0]`, reachable `(1, 0, 0)`, `(1, 1, 0)`,
`(1, 1, 1)`; expanded witness `path = ["repair1"]` to `(1, 1, 0)`, expanded roles
`[0, 1]`, new roles `[1]`; expanded-role damage repairs record cost `"1"`
(`["repair1"]`) for `damage1` and cost `"0"` (`[]`) for `damage2`, while the
profile-level `max_repair_cost` for recovery to the organization predicate is
`"0"`.

**Boundary/counterexample (NF1-03, attack F1).** Static closure and noisy
two-state activity both fail expanded-role generativity; no single scalar
activity/state-count/persistence measure suffices for generativity in these
controls.

### Lane B — retention theorem, collapse boundary, observer equivalence

- **The conditional retention theorem** (`B_RETENTION_INJECTION`; Lean
  `recovery_preserves_distinct_damaged_states`): in a finite deterministic
  local-event world, if a single common repair action word `r` restores the
  behavior of every state in `S` after a fixed deterministic damage action `d`,
  then `d` is injective on `S`: behaviorally distinguishable states cannot
  collapse to the same damaged state. The theorem is formalized in pure Lean
  core with no Mathlib import; `#print axioms` reports no axioms for
  `recovery_preserves_distinct_damaged_states`, `state_repair_preserves_distinct_damaged_states`, and
  `repair_restores_empty_continuation` all with no axiom dependencies.
- **Positive witness:** states `(0, 0)` and `(1, 0)`; damage `scramble1` gives
  `(0, 0)` and `(1, 1)` (distinct); common repair `[clear1]` restores both
  originals. The exact common repair word up to length 3 is `["clear1"]`.
- **Collapse boundary:** damage `erase0` maps both `(0, 0)` and `(1, 0)` to
  `(0, 0)`; exhaustive search over all action words up to length 3 finds no
  common repair word (`universal_repair_word_up_to_length_3 = null`).
- **Finite enumeration:** 64 combinations (all unary-bit damage maps and
  length-2 repair maps): 4 universal-restore pairs, 0 universal restores with
  collapsed damage, implication holds (`implication_holds = true`).
- **Observer equivalence pair:** direct three-site realization with inert hidden
  site `h = 0` vs three-site relay realization through `h` are exactly bisimilar
  for read sites `{0, 2}` and actions `pulse`, `reset1`, `toggle` (relation size
  `6`), while `pulse` realization cost is `1` vs `2` local events and hidden
  state after `pulse` differs (`direct_h = 0`, `relay_h = 1`); reading `h`
  distinguishes them.
- **Policy scope boundary (NF1-04, attack F3):** with a hidden original-class
  label channel, the collapsed damaged state `(0, 0)` is repaired differently
  (`[]` for class `0`, `[set0]` for class `1`). The necessity is conditional on
  a common observer-accessible repair policy.

### Lane C — diverse worlds and blinded lab

Exact family signatures (`raw.json` `world_families`):

| Family | `source_max_distance` | `diameter` | `distinct_positive_distances` |
|---|---:|---:|---|
| `grid_3x3` | 4 | 4 | `[1, 2, 3, 4]` |
| `ring_8` | 4 | 4 | `[1, 2, 3, 4]` |
| `star_8` | 1 | 2 | `[1, 2]` |
| `complete_8` | 1 | 1 | `[1]` |

Generator writes 7 public training rows and 7 public query rows; hidden labels
are private. Observer reads only public training/queries, fits a depth-2
threshold tree, and commits `commitment.json` + `predictions.json` before
reveal. Learned tree: split `source_max_distance <= 3/2`; left branch split
`role_fraction <= 2/3` into leaves `negative_control` (left) and
`low_diameter_non_geometric` (right); right branch leaf `geometric_low_dim`.
Evaluator: 7 query worlds, 7 correct, accuracy `"1"`, `confident_wrong = []`,
`reveal_after_commitment = true`. Query set includes 3x3 grid, ring `n=5`,
path `n=5`, star `n=6`, complete `n=5`, dying control `n=4`, noisy control
`n=4`.

**Scope (NF1-07, attack F5):** finite-lab family-class prediction with disjoint
roles and held-out sizes; not a universal emergence/ontology theorem. Low
diameter is not spatial dimension or generativity (NF1-08, attack F2).

### Lane D — common fabric and dynamical geometry response

Matched 8-signal-site fabrics (nine local sites including one persistent flag site) with one persistent internal shortcut:

- **Geometric directed ring** (shortcut `0 -> 4`, flag site 8):
  - source-0 baseline `[0,1,2,3,4,5,6,7]`; with shortcut `[0,1,2,3,1,2,3,4]`;
  - source sum `28 -> 16` (delta `12`); pair `0->4` `4 -> 1` (delta `3`);
  - all-pairs sum `224 -> 194` (delta `30`); diameter `7 -> 7`;
  - distinct positive distances `[1,2,3,4,5,6,7]` both;
  - install preserves signals, removal restores baseline source-0 distances.
- **Low-diameter star** (hub `0`, leaves `1..7`, persistent shortcut `1 -> 2`):
  - hub source baseline and shortcut `[0,1,1,1,1,1,1,1]`, sum `7 -> 7` (delta `0`);
  - leaf-1 source baseline `[1,0,2,2,2,2,2,2]`, with shortcut
    `[1,0,1,2,2,2,2,2]`, sum `13 -> 12` (delta `1`); pair `1->2` `2 -> 1`;
  - all-pairs sum `98 -> 97`; diameter `2 -> 2`; distinct positive distances
    `[1, 2]` both.
- **Layer distinction:** fixed external observer reading only signal sites,
  excluding `short_forward`, is bisimilar between ring baseline and
  shortcut-installed state (relation size `24`); external fixed distance `0->4`
  is `4`, while internal organization-relative shortcut distance `0->4` is `1`.
  Star external fixed `1->2` is `2`, internal shortcut `1->2` is `1`.

**Scope (NF1-06, attack F6):** exact finite operational-distance experiment;
no physical curvature, Lorentzian dimension, universal metric field, or claim
that low diameter is spatial geometry.

### Lane E — conditional lifts and source scope

Five lifts are recorded with explicit extra axioms and `claimed_this_stage =
false` for each; `all_physical_claims_unclaimed = true`:

1. Lorentzian temporal order / relativity — axioms A1–A4; conditional interface
   only.
2. Shared geometry / common fabric — axioms B1–B3; controlled finite response
   only; shared universal geometry open.
3. Quantum information / operational reconstruction — axioms C1–C3; classical
   local-event control only; quantum structure neither assumed nor derived.
4. Gravity / reciprocal fabric response — axioms D1–D4; explicitly unclaimed;
   network connectivity response is not physical curvature.
5. Biological / engineered sustained organization — axioms E1–E2; operational
   transfer direction only; no evolutionary selection or empirical biological
   claim.

Source review (`prior_art/source_review.md`) fetched targeted arXiv
abstract/metadata pages for Chiribella–D'Ariano–Perinotti (1011.6451),
Müller–Masanes (1206.0630), Hardy (gr-qc/0608043), and Surya (1903.11544).
Full-text theorem/label reading is deferred and recorded as debt; no theorem
label, priority claim, or physical derivation is made. Other `DIRECTION.md`
references remain future reading/transfer directions.

### Lane F — adversarial synthesis

Six attacks preserved (`raw.json` `lane_f.attacks`):

- **F1** single-scalar sufficiency for generativity: `refuted`.
- **F2** low operational diameter identifies geometric order/generativity:
  `refuted_as_identification; finite boundary finding`.
- **F3** universal retention necessity without common accessible repair policy:
  `scope boundary established`.
- **F4** causal distance identifiable under every observer interface: `refuted
  for the declared hidden-relay interface`.
- **F5** resemblance/label leakage: `mitigated by disjoint roles and held-out
  sizes; no selection-for-universe claim`.
- **F6** one observer-independent supplied geometry: `refuted as a
  single-layer identification; preserved disagreement`.

Preserved disagreements: policy condition on Lane B retention; external vs
internal geometry in Lane D; finite-lab classification vs ontology in Lane C.
Anti-resemblance note: no world selected for resemblance to our universe;
geometric grids/rings and low-diameter star/complete fabrics both retained.

## 4. Claims reconciliation (exact `claims.tsv` statuses)

`notes/necessary_fabric/stage1/claims.tsv` has 9 claim rows:

| ID | Status | Evidence/provenance | Caveat/scope |
|---|---|---|---|
| NF1-01 | `theorem` | `core.py`; `lane_a.py`; verifier independent recomputation | Finite declared local-event worlds; infinite/asymptotic organization open |
| NF1-02 | `theorem` | `NecessaryFabricStage1.lean`; `lane_b.py`; verifier; 64-combination enumeration | Conditional on common observer-accessible repair policy; hidden-label repair evades (F3) |
| NF1-03 | `counterexample` | `lane_a.py` profiles; `lane_f` F1; verifier | Does not classify all possible organization measures |
| NF1-04 | `counterexample` | `lane_b.py`; `lane_f` F3; verifier brute force | Scope condition, not universal policy theorem |
| NF1-05 | `theorem` | `lane_b.py`; verifier independent product BFS | Other interfaces or cost measurements distinguish |
| NF1-06 | `theorem` | `lane_d.py`; verifier independent BFS/product bisimulation | Finite matched n=8 worlds; not physical curvature/dimension/universal geometry |
| NF1-07 | `theorem` | `lane_c.py`; `data/lab` files; verifier committed-tree replay | 7 query worlds, family-class prediction; not universal emergence/ontology |
| NF1-08 | `counterexample` | `lane_c.py`; `lane_d.py`; `lane_f` F2; verifier | Does not define all notions of geometry/dimension |
| NF1-09 | `open` | `lane_e.py`; `source_review.md` | All physical/quantum/gravity lifts require explicit extra axioms and remain unclaimed |

Totals: 5 `theorem`, 3 `counterexample`, 1 `open` (9 rows). No stale counts.

## 5. Verification

- `python3 experiments/necessary_fabric/stage1/verifier.py` -> `status: PASS`,
  `errors: []`, all 9 checks present, `tamper_probes: 45`,
  `tamper_failures: []`, 8 categories, minima `30` probes/`8` categories.
- Lean compile (`cd proofs/lean_mathlib && lake env lean
  ../../experiments/necessary_fabric/stage1/NecessaryFabricStage1.lean`) ->
  exit 0. `#print axioms` on a temporary copy: no axioms for
  `recovery_preserves_distinct_damaged_states`,
  `state_repair_preserves_distinct_damaged_states`, and
  `repair_restores_empty_continuation` all no axioms.
- No `axiom`, `sorry`, `admit`, `native_decide`, `unsafe`, or `import` in the
  Lean source (only a comment mentioning "no axioms").
- Data hashes in `data/results.json` checked by verifier (`data_hashes` check).

## 6. Scope, limitations, unresolved

- **No physical/quantum/gravity/biological claims.** Lane E's five lifts all
  have `claimed_this_stage = false`; network accessibility response is not
  physical curvature; low diameter is not dimension; viability is not
  evolutionary selection.
- **Finite deterministic specialization.** No infinite/asymptotic, stochastic,
  or genuinely adaptive-network theorem is proved; budgets/caps are declared.
- **Policy conditionality.** The retention theorem does not survive a hidden
  original-class label channel without that channel being declared; the scope
  boundary is preserved, not hidden.
- **Layer relativism.** External fixed geometry and internal
  organization-relative geometry disagree (`0->4`: `4` vs `1`) while the
  external bisimulation relation remains closed (size `24`).
- **Finite lab.** 7/7 accuracy is family-class evidence for the declared feature
  set and training worlds; the learned tree is not an ontology theorem.
- **Prior-art debt.** Full-text theorem/label reading of the cited interface
  sources is deferred; no priority claim is made.

Next directions are recorded in `NECESSARY_FABRIC_PROGRAM.md` and
`manuscript_necessary_fabric.md`: broader realization classes, policy/access
resources, cost-model comparisons, shared-fabric response laws, full-text
prior-art review, and conditional lifts only after explicit extra axioms.
