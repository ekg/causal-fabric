# Round-14 lane A1 — `org-formalism`

Owner: `round14-org-formalism`. Round: `14`. Lane: `round14_org_formalism`.

Owned files:

- `experiments/round14_org_formalism/__init__.py`
- `experiments/round14_org_formalism/core.py` — exact ECA/background primitives,
  language state + inflationary `Phi`, closure modalities, spacetime witness +
  direct evolution + hashes + event/interface certificate, exact reaction
  realization relation, organization schema and predicate evaluators,
  recruitment/reproduction schemas, finite truth-table checker, canonical
  JSON/hash helpers.
- `experiments/round14_org_formalism/cases.py` — synthetic exact closure,
  realization, organization, recruitment, reproduction and gauge cases.
- `experiments/round14_org_formalism/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`.
- `experiments/round14_org_formalism/notes.md` (this file)
- `experiments/round14_org_formalism/claims.tsv`
- `tests/test_round14_org_formalism.py`

Reproduce from repository root:

```bash
python3 -m experiments.round14_org_formalism.run_all
python3 -m pytest -q tests/test_round14_org_formalism.py
```

**Evidence type:** exact integer / Boolean / finite-set / multiset arithmetic and
SHA-256 over deterministic ASCII JSON. No floating point, RNG, wall clock or
unordered-iteration dependence. **Status labels:** `proved`,
`independently reproduced`, `numerically supported`, `conjectural`, `refuted`.
Every search has declared finite caps; bounded scans never establish unbounded
or asymptotic claims. No biological-agency, actual-life, physical-constant or
completed-theory claim is made. "Organization", "self-maintenance", "repair",
"recruitment" and "reproduction" are operational terms under the declared finite
definitions and caps.

## 0. Canonical conventions

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Ring: cell `i` is bit `i`, cell 0 leftmost, neighbours `(i-1) mod N`,
  `(i+1) mod N`.
- Line: cells `0..n-1`, outside cells carry declared background bits at
  positions `-1` and `n`; zero background gives zero padding.
- Shift: `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right for `s > 0`).
- Background: word `w` minimal period `p` with `F_R(w)=shift_s(w)`, temporal
  period `L=p/gcd(p,s)`, phase `phi in Z_p`, row
  `B_t[i] = w[(i - s*t - phi) mod p]`.
- Defect: `D_t = X_t XOR B_t` relative to the declared background phase.

## 1. Data model and exact definitions

### 1.1 Algebraic closure

A **language state** is

```
L = (species, registry, reaction_table, collision_arity, collision_mode,
     declared_keys, caps, round, provenance_edges)
```

where `species` is a finite map `id -> {width, ...}`, `registry` is the declared
finite species vocabulary (registered products must be in it to be added),
`reaction_table` maps a reactant multiset key tuple to an outcome spec
(product multiset, `unresolved`, or `foreign`), `collision_mode` is `all_keys`
(all ordered `arity`-tuples from current species) or `declared_keys`, and `caps`
declares `max_species_width`, `max_species`, `max_products_per_reaction`.

**Operator `Phi`** is synchronous and inflationary (`S ⊆ Phi(S)`), with explicit
phase trace in the order `discover -> collide -> extend -> realize -> minimize`:

1. **discover**: optional declared hook proposes registered candidates inside
   caps; rejections are recorded.
2. **collide**: all active probed keys (all reactants in current species) are
   classified into the declared outcome classes.
3. **extend**: products of resolved outcomes that are registered and within caps
   are added at the next state; outcome semantics are atomic — an outcome
   containing any foreign or cap-escaping product is excluded as a whole with an
   exact witness.
4. **realize**: default is identity/absent, so algebraic closure is *independent*
   of spatial realizability. A declared `realize_hook` rejecting a species makes
   that outcome `unresolved` with reason `realize_hook_rejected`.
5. **minimize**: canonical dedup only; default removes no species (inflation
   recorded as `inflationary_ok`).

**Declared outcome classes** (`OUTCOME_CLASSES`):

`annihilation` (empty product), `resolved_known` (all products already in S),
`non_colliding` (declared vocabulary class, not produced by the synthetic cases
here), `emergent_resolved` (new products inside vocabulary/caps), `unresolved`
(uncatalogued key, explicit unresolved spec, or realize-hook rejection),
`foreign` (product outside declared vocabulary), `cap_escape` (product exceeds
`max_species_width`, `max_species` budget or `max_products_per_reaction`).

**Closure modalities** are evaluated from the final round record only inside
declared caps and `max_rounds`:

- `round_fixed_point`: `Phi(L) = L` (one complete round adds no species);
- `weak_closure`: non-empty species, fixed point, no `foreign`/`cap_escape`
  outcome (unresolved permitted and reported);
- `strong_closure`: `weak_closure` and no `unresolved` outcome;
- `cap_escape`, `unresolved`, `foreign`: exact flags with witnesses;
- `hierarchy_bounded`: no fixed point within `max_rounds`;
- `non_closure = cap_escape or foreign`; `vacuous`: no species present.

Declared verdict precedence:
`vacuous > cap_escape_non_closure > foreign_non_closure > hierarchy_bounded >
strong_closure > weak_closure_unresolved > round_fixed_point_only`.

Finite caps/horizons are part of every statement: a bounded iteration never
proves unbounded hierarchy or asymptotic closure.

### 1.2 Dynamical closure

A **spacetime realization witness** is

```
W = (rule, geometry in {ring,line}, n, background{word,shift,phase},
     initial_word, horizon, observation_window, event_certificate?, hashes?)
```

`evolve_witness` directly evolves `initial_word` for `horizon` exact steps under
the declared rule/geometry/background boundary. It computes per-row SHA-256,
`initial_sha256`, `final_sha256`, and a `trajectory_sha256` over canonical JSON
`{rule, geometry, n, background, initial_word, horizon, rows}`. Defect positions
`D_t = X_t XOR B_t` are recorded at every time.

An optional **event/interface certificate** declares events and row checkpoints;
`verify_witness` requires every checkpoint to match direct evolution exactly and
requires checkpoints to cover `t=0` and `t=horizon`. A tampered witness is
detected by hash mismatch (exact negative check).

`observation_window` is `{mode:"full"}` or `{mode:"interval",lo,hi}`. Canonical
observations record `row_word`, `window_word`, `ones_in_window`, `defect_positions`
and counts; declared organization-class predicates include `ones_count_equals`,
`exact_row_equals`, `window_equals`, `at_most_defects`, `defect_set_equals`,
`always`, `never`.

**Exact relation between an abstract reaction and a realized configuration.**
Species embeddings are declared offset tuples relative to an anchor. A
realization record `(reaction, mapping, W)` verifies, exactly:

1. declared reactant placements (non-overlapping shape instances) reconstruct
   the witness initial defect mask exactly;
2. stored witness hashes verify (`initial`, `final`, `row`, `trajectory`);
3. at the declared horizon time and observation window, the observed defect mask
   is tiled exactly by declared species shapes (bounded backtracking with
   `max_solutions=100` cap) and the decoded product multiset equals the abstract
   reaction product multiset.

Thus `ALG` is a purely algebraic statement about `Phi`; `REAL` requires this
explicit exact realization relation.

### 1.3 Organizational closure / self-maintenance

An **organization** `O` is a declared record:

```
O = (id, structures, reactions, language, environment{resources,boundary},
     uptake_reactions, recruitment_requirements, organization_class,
     repair_target_class, perturbations, damages, reproduction_schema,
     caps, gauge, readout)
```

All lists are finite and declared. Operational predicates (evaluated exactly in
`core.py`, empty requirement sets are false rather than vacuously true):

- **`PERSIST`**: exact unperturbed witness hashes verify, observations cover
  `0..horizon`, and every observation is in `organization_class`.
- **`ALG`**: algebraic closure/self-generation of internal species/reactions:
  required structures present in final `Phi` species, fixed point with no
  `cap_escape`/`foreign`/`unresolved`, product-closed on active reaction table
  entries, and every required structure appears in the product of some internal
  reaction whose reactants are all in the final species set.
  *Caveat:* declared self-loop reactions count; this is a weak algebraic closure
  and is **not** a RAF/autocatalytic-strength claim.
- **`REAL`**: every required reaction has a verified exact realization record and
  every required structure is covered by a verified realization or structure
  witness.
- **`PERTURB_RECOVER`**: non-empty declared finite perturbation set; for each
  perturbation the witness initial word must equal base initial word XOR declared
  cells, hashes verify, the exact trajectory re-enters `organization_class`
  within `recover_T >= 1`, and remains in class through `recover_horizon`.
- **`REPAIR`**: non-empty declared finite damage set; for each damaged-component
  pattern the witness is verified as base XOR declared cells, `repair_target_class`
  is reached within `repair_T` and retained through `repair_horizon`. `REPAIR` is
  evaluated separately from `PERTURB_RECOVER`.
- **`RECRUIT`**: non-empty declared recruitment requirements; each requirement is
  satisfied by an exact declared environment-interface uptake reaction consuming
  at least one declared exogenous resource and net-producing the required
  component, with all species in the declared internal/environment vocabulary.
  Spatial realization is checked only when `require_realization=True`; uptake
  reactions are separate from the internal algebraic language.
- **`REPRODUCE`**: bounded exact trace with one viable parent at step 0, at least
  `min_viable_copies` viable copies with offspring lineage, an allowed heritable
  mark change from parent to child, and an observed later viable descendant
  inheriting the variant mark. Viability is exact (`alive` and required structure
  multiset present). Mere duplication or non-inherited variation fails.
- **`ORG_UNIT = ALG and REAL`**.
- **`MAINTAIN = PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR`**.
  `RECRUIT` and `REPRODUCE` are explicitly excluded from `MAINTAIN`.

All predicates are bounded by declared caps/witnesses. No biological-agency or
life claim is implied by `MAINTAIN`.

## 2. Truth-table logical relations

`core.build_truth_table` enumerates all `2^7 = 128` assignments of the seven base
predicates (`PERSIST`, `ALG`, `REAL`, `PERTURB_RECOVER`, `REPAIR`, `RECRUIT`,
`REPRODUCE`), derives `ORG_UNIT = ALG and REAL` and
`MAINTAIN = PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR`, and decides
all `9*8 = 72` ordered non-self implications: **8 valid implications, 64
non-implications with explicit countermodel assignments**.

The valid implications are exactly:

```
MAINTAIN    => {PERSIST, ALG, REAL, PERTURB_RECOVER, REPAIR, ORG_UNIT}
ORG_UNIT    => {ALG, REAL}
```

All other ordered pairs are refuted by explicit countermodels. A declared
headline ledger of 25 implications (19 invalid, 6 valid) additionally attaches a
**concrete synthetic case** to every invalid headline implication; coverage is
verified: `19/19` invalid headline implications have a case whose evaluated
predicate vector makes LHS true and RHS false (results field
`truth_table.headline_coverage`).

Headline invalid implications and concrete counterexample cases:

| implication (refuted) | concrete case(s) |
|---|---|
| `ALG => REAL` | `alg_only_rule0` (Rule 0, ALG true, REAL false) |
| `REAL => ALG` | `real_without_alg` (Rule 90 reaction + static `PAIR`, REAL true, ALG false) |
| `PERSIST => PERTURB_RECOVER` | `rule184_car` (ring 16, car persists; destructive/extra-car perturbations never return) |
| `PERSIST => REPAIR` | `rule184_car`, `ones_recover_no_repair` |
| `PERSIST => ALG` | `ones_persist_no_alg` (unresolved internal reaction table) |
| `PERTURB_RECOVER => REPAIR` | `ones_recover_no_repair` (single-hole perturbation recovers, pair-hole damage does not) |
| `REPAIR => PERTURB_RECOVER` | `ones_repair_no_recover` (single-hole damage repaired, pair-hole perturbation not) |
| `ALG and REAL => MAINTAIN` / `ORG_UNIT => MAINTAIN` | `rule184_car`, `ones_recover_no_repair`, `ones_repair_no_recover`, `rule90_duplication_org` |
| `PERSIST and ALG and REAL => MAINTAIN` | `rule184_car` |
| `MAINTAIN => REPRODUCE` / `MAINTAIN => RECRUIT` | `ones_baseline_single` |
| `RECRUIT => REAL` / `RECRUIT => ALG` / `RECRUIT => MAINTAIN` | `recruit_only_chemistry` |
| `REPRODUCE => MAINTAIN` / `REPRODUCE => PERSIST` / `REPRODUCE => RECRUIT` | `reproduction_with_variation_model` |
| `ALG => PERSIST` | `alg_only_rule0` |

Valid headline implications `MAINTAIN => {PERSIST,ALG,REAL,PERTURB_RECOVER,REPAIR}`,
`ALG and REAL => ORG_UNIT` are proved by the exhaustive truth table (and by the
definition of `MAINTAIN`).

## 3. Exact synthetic cases and evidence

### 3.1 Algebraic closure cases (`closure_cases`)

- `strong_closure`: initial `{a,b}`, round 1 discovers `c` via `(a,b)->c`, round
  2 fixed; final `{a,b,c}`; 2 rounds, 1 strict; modalities strong/weak/round
  fixed point all true; repeated run has identical species/state hashes;
  inflation holds every round.
- `weak_closure_unresolved`: `{a,b}` fixed point with 2 explicit unresolved
  outcomes; `weak_closure=true`, `strong_closure=false`,
  verdict `weak_closure_unresolved`.
- `cap_escape`: product width 3 exceeds declared cap 2; exact cap-escape witness
  recorded; verdict `cap_escape_non_closure`.
- `foreign`: product `q` outside declared registry; exact foreign witness;
  verdict `foreign_non_closure`.
- `hierarchy_bounded`: declared-key chain `s1 -> s2 -> s3 -> s4` run with
  `max_rounds=2`; orbit `[{s1},{s1,s2},{s1,s2,s3}]`; `hierarchy_bounded=true`,
  no fixed point; bounded evidence only.
- `vacuous`: empty species/table; verdict `vacuous`.
- `realize_hook_separation`: same state `{a}` with declared key `(a)->b`; default
  identity realize hook reaches `{a,b}` and `strong_closure`; explicit hook
  rejecting `b` yields `{a}` with outcome reason `realize_hook_rejected` and
  `weak_closure_unresolved`, showing algebraic closure is independent of
  realizability by default.
- Observed outcome classes in `closure_cases`: `annihilation` (empty product for
  `(c,c)` in the strong-closure table), `cap_escape`, `emergent_resolved`,
  `foreign`, `resolved_known`, `unresolved`. `non_colliding` is a declared
  vocabulary class not produced by these particular cases. All observed classes
  are declared vocabulary.

### 3.2 Dynamical witnesses and realization relation

- **Rule 90 duplication (line width 9, horizon 1):** rows
  `000010000 -> 000101000`; exact hashes
  initial `70c60b7fbac100ef5b2bd6380fe91dc98f33ec27f065dd4d667107a855977cdc`,
  final `9269f6ec95252dd4a6581f5d8dcc2d815b731e6c60e103946a4e4f5a410bb96e`,
  trajectory `00f0071bab2999b4b7d62868fc67c56ea36cde3c6bcfcc7384727e37711d41aa`.
  Event/interface checkpoints at `t=0,1` verify. Reaction `X -> 2X` with `X`
  shape `(0,)` decodes observed defects `{3,5}` to `["X","X"]` exactly
  (`realization.realized=true`). Tampering `initial_word` makes hash verification
  fail.
- **Rule 0 negative realization:** same initial row under Rule 0 evolves at
  `t=1` to the empty row; initial defect reconstruction matches but decoded
  product multiset is empty, so `X -> X` realization fails exactly
  (`realization.realized=false`). This is the `ALG => REAL` refutation: an
  abstract organization with closed/self-generating `X` is not spatially realized.
- **Rule 184 single car (ring 16, horizon 8):** exact event/interface
  checkpoints every step (`trajectory_sha256
  e23b20298f183ffef722d41dd464470c65a0458bc957bc45aedfb723a20edb85`), `CAR ->
  CAR` realization decodes one `CAR`; organization class `ones_count_equals(1)`.
- **Rule 232 homogeneous all-ones organization (ring 16, horizon 4):**
  background `"1"`, organization class `ones_count_equals(16)`; local realization
  witness for `(U,U)->(U,U)` on line width 5 row `00011` (stable under Rule 232);
  static `PAIR` structure shape `(0,1)` decoded at `{3,4}`.
  - Single hole (`0` + 15 ones): row one-counts `[15,16,16,16,16]` -> returns in
    `T=1` and stays in class; single-flip perturbation/damage both `true`.
  - Adjacent pair holes (`00` + 14 ones): one-counts `[14,14,14,14,14]` -> never
    returns; pair perturbation and pair damage both `false`.
  - `ones_baseline_single` vector: `PERSIST, ALG, REAL, PERTURB_RECOVER, REPAIR`
    true, `MAINTAIN=true`, `RECRUIT=false`, `REPRODUCE=false`.
  - `ones_recover_no_repair`: `PERTURB_RECOVER=true`, `REPAIR=false`.
  - `ones_repair_no_recover`: `REPAIR=true`, `PERTURB_RECOVER=false`.
  - `ones_persist_no_alg`: unresolved reaction table -> `PERSIST=true`,
    `ALG=false`.
- **Rule 184 car organization vector:** `PERSIST=true`, `ALG=true`, `REAL=true`,
  `ORG_UNIT=true`, `PERTURB_RECOVER=false`, `REPAIR=false`, `MAINTAIN=false`;
  destructive perturbation (flip car cell) and extra-car perturbation (add cell
  8) both conserve car number and never return to one-car class.

### 3.3 Recruitment cases

- Positive `recruit_only_chemistry`: organization structures `{X,Z}` with
  internal table `X -> X` (so `ALG=false` because `Z` is absent/unproduced),
  environment resource `R`, uptake reaction `R + X -> X + X`, requirement `X`
  from exogenous `R` with `require_realization=false`. Exact multiset accounting:
  `R` consumed `1 -> 0`, `X` net `1 -> 2`; `RECRUIT=true`; vector has
  `REAL=false`, `ALG=false`, `MAINTAIN=false`.
- Negative variants all false with recorded reasons:
  `resource_not_consumed` (`X -> X`), `component_not_produced` (`R+X -> Z`),
  `undeclared_species` (`Q+X -> X+X`), `realization_required_but_absent`
  (`require_realization=true` without valid record).

### 3.4 Reproduction / heritable variation cases

Exact finite copy-record trace checker (`max_steps=2`, `max_copies=4`,
`min_viable_copies=2`, required structure `X`, marks `m0/m1`, allowed variation
`m0 -> m1`):

- `with_heritable_variation`: `p0(m0)` -> `c1(m1)` -> `c1a(m1)`; `COPY=true`,
  variation introduced and inherited, `REPRODUCE=true`.
- `mere_duplication_no_variation`: identical marks, `COPY=true`,
  `REPRODUCE=false`.
- `variation_not_inherited`: `c1(m1)` -> `c1a(m0)`, variation introduced but not
  inherited, `REPRODUCE=false`.
- `nonviable_offspring`: missing required structure, `COPY=false`,
  `REPRODUCE=false`.
- Rule-90 CA duplication adapted to copies: one parent `p0(m0)` at `t=0`, two
  identical copies `c1,c2(m0)` at `t=1`: `COPY=true`, `REPRODUCE=false`. This is
  the explicit operational separation of mere duplication from reproduction with
  heritable variation.
- `reproduction_with_variation_model` predicate vector: `REPRODUCE=true`, all
  other base predicates false, `MAINTAIN=false`; `REPRODUCE => MAINTAIN` refuted.

### 3.5 Gauge/representation/identifiability witnesses

- **Translation gauge:** Rule-184 car ring-16 shift-5 vs shift-0 trajectories:
  8/8 exact step-commutation checks fail 0; normalized canonical-rotation
  trajectory hashes equal; raw hashes differ; one-counts equal.
- **Background phase gauge:** Rule-184 alternating `01`, `p=2,s=1`, phases 0/1:
  both backgrounds are pure-shift verified; phase-1 rows equal shift-1 of
  phase-0 rows at all 5 checked times; temporal period `L=2`.
- **Readout sensitivity:** same Rule-232 pair-holes trajectory (defect counts
  `[2,2,2,2,2]`): fine readout `exact_row_equals(all-ones)` gives
  `PERSIST=false`; coarse readout `at_most_defects(2)` gives `PERSIST=true`.
- **Observation-window sensitivity:** same Rule-184 car trajectory horizon 8:
  full ring one-count `1` all times -> `PERSIST=true`; window `[0,4)` loses the
  car at `t=4` -> `PERSIST=false`.
- **Species-representation relabeling:** bijective relabel `a,b,c -> sa,sb,sc`
  of strong-closure state: closure modalities, species counts, rounds and strict
  rounds invariant; raw state hashes differ.
- **Decomposition sensitivity:** same language `(A,B)->X`, `(X,X)->X`; declaring
  structure `X` atomic gives `ALG=true` (self-generated by `(A,B)`); declaring
  structures `A,B` gives `ALG=false` (neither is produced). Verdict changes with
  declared decomposition.

## 4. Exact evidence and counts

`data/results.json` records:

- 91 exact boolean checks, 0 failures (`checks.all_passed=true`),
  covering closure verdicts/witnesses/determinism, witness hashes/event
  certificates/tamper detection, realization relation positive/negative,
  organization predicate vectors, recruitment/reproduction negatives, gauge
  witnesses, truth-table coverage and prior-artifact provenance.
- 6 closure verdict cases, 7 declared outcome classes, 10 organization case
  predicate vectors.
- truth table: 128 models, 8 valid implications, 64 non-implications with
  countermodels, 25 headline ledger entries, 19 invalid headline implications all
  covered by at least one concrete synthetic case (19/19).
- Prior committed artifacts parsed as data only with recorded SHA-256 and
  vocabulary alignment checks:

| path | bytes | SHA-256 |
|---|---|---|
| `experiments/round12_closure_model/data/results.json` | 74303 | `69961d93000549f50bb2910dc4fc14e50f2df69bd497e66e4dec90de9b6888bb` |
| `experiments/round13_closure_theory/data/results.json` | 48471 | `a05fd6dc6289457087aa2f3c02044f8095e0ab8ab3a4ae34ab936cf342b327d9` |
| `experiments/round13_cybernetics/data/results.json` | 79921 | `8b1d683e34e578ebe706730feeb7e49f039bf62578f3b148a5db38d2fb27009c` |

Prior vocabulary alignment: Round-12 outcome classes normalized to
`annihilation, resolved_known, non_colliding, emergent_resolved (known/new),
unresolved, foreign` are a subset of this lane's declared outcome vocabulary
(which additionally declares `cap_escape`); Round-12 closure modalities
(`strong_closure`, `weak_closure/round_fixed_point`, `hierarchy`, `non_closure`,
`vacuous`) map onto declared modalities here; Round-13 cybernetics has
`level2_chemistry` and `level3_cybernetics`; Round-13 closure theory has
`conventions` and `reproduction`.

Deterministic re-run: `python3 -m experiments.round14_org_formalism.run_all`
writes `data/results.json` with `manifest.json` recording `results_sha256`,
`results_bytes`, and repo-relative `source_sha256` for all owned files; the test
suite recomputes `build_results()` and asserts equality with the committed JSON.

## 5. Axiom/assumption census and gauge/representation/identifiability statement

The full census (`A1`–`A20`) is in `data/results.json["axiom_census"]`. Summary:

- **Rule/geometry/background (A1–A4):** ECA convention, ring/line and boundary
  padding, pure-shift background phase formula, defect XOR and embeddings.
- **Algebraic language and `Phi` (A5–A9):** finite state, synchronous inflation,
  phase order, atomic outcome exclusion, outcome classes, finite modalities,
  realizability-independent default.
- **Dynamical witness/relation (A10–A11):** exact fields, direct evolution,
  hashes, event/interface certificate, exact initial reconstruction + tiling
  relation, declared anchor/decode caps.
- **Organization and predicates (A12–A18):** operational organization tuple,
  exact definitions of `PERSIST`, `PERTURB_RECOVER`, `REPAIR`, `RECRUIT`,
  `REPRODUCE`, `ALG`, `REAL`, `ORG_UNIT`, `MAINTAIN`; empty-set-false convention;
  no agency/life claim.
- **Gauge/exactness (A19–A20):** declared gauge/readout/window/decomposition and
  exact arithmetic/hashing.

**Gauge / representation / identifiability statement.** What is *intrinsic* in
this lane means invariant under the declared translation, temporal-shift,
background-phase and species-representation gauge actions (exact witnesses
recorded). Background/ether choice, caps, horizon, observation window, readout
equivalence, decomposition of structures into parts and perturbation/damage sets
are **declared**, not intrinsic: the same exact trajectory can satisfy or fail
`PERSIST` under different declared readouts (`Rule-232` pair-holes fine vs
coarse) or observation windows (`Rule-184` car full ring vs `[0,4)`), and the
same language can differ in `ALG` under different declared decomposition
(`X` atomic vs `A,B`). No readout-free, decomposition-free or representation-free
organizational structure is claimed. Negative/refuted implications are preserved
in the truth-table ledger and synthetic counterexamples.

## 6. Limitations and next step

Limitations:

- Scoping/formalism milestone: no CA closure theorem, no asymptotic/unbounded
  claim, no biological-agency/life/energy claim.
- All predicate truth is finite-cap evidence relative to declared organization
  records; caps are explicit and small.
- `ALG` self-generation admits declared self-loop reactions; stricter RAF or
  autocatalytic constraints are not claimed and must be declared separately by
  later lanes.
- `REAL` decoding assumes declared non-overlapping species embeddings and
  declared anchor/decode caps; overlapping/XOR superposed shapes are not decoded.
- `REPRODUCE` positive witness is a small finite copy-record trace with declared
  marks/viability, not a CA self-reproduction construction; Rule-90 CA duplication
  demonstrates `COPY` without heritable variation.
- `RECRUIT` positive witness is an exact abstract multiset uptake; spatial
  realization was not required in that case (`require_realization=false`).

Next step: Stage-B lanes can reuse `core.py` schemas/checkers for perturbation/
repair/recruitment, bounded reproduction/heredity, sustained organization and
panel-wide classification. Any CA-specific positive organization claim should
supply exact spacetime witnesses with declared caps, and any use of `MAINTAIN`
should keep `RECRUIT` and `REPRODUCE` separate and declare readout/gauge choices.
