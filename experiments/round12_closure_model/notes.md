# Round-12 lane A1 — closure-model (exact formalism and reference implementation)

**Label:** scoping/model milestone; no closure theorem claim yet.
**Evidence type:** exact integer / boolean / rational (`Fraction`) arithmetic and SHA-256 over deterministic ASCII serializations; no floating point, no wall-clock or unordered iteration dependence.

Reproduce:

```bash
python3 -m experiments.round12_closure_model.run_all
python3 -m pytest -q tests/test_round12_closure_model.py
```

The driver writes `data/results.json` and `manifest.json` (SHA-256 of results and all owned source/notes/claims/test files).

## 1. Conventions and definitions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring:** cell `i` is bit `i`, cell `0` leftmost; `x'[i] = f(x[i-1], x[i], x[i+1])` mod `N`; `shift_s(w)[i] = w[(i-s) mod p]` (patterns move right for `s>0`).
- **Background orbit:** minimal temporal cycle `B_0, ..., B_{L-1}` of spatial words of minimal period `p` with `F_R(B_t) = B_{(t+1) mod L}`. Canonicalized under uniform spatial rotation and temporal origin rotation (lexicographically minimal word-cycle tuple). A pure-shift background satisfies `F_R(B_t) = shift_s(B_t)` for a single `s`, with `L = p/gcd(p,s)` (`L=1` for `s=0`). `background_orbit_sha256` identifies the orbit.
- **Defect / species trajectory:** `D_t = X_t XOR B_t` relative to a declared background phase. A rigid localized species has minimal temporal period `q`, integer displacement `d` with `D_{t+q} = shift_d(D_t)`, per-phase normalized support shapes `S_r` (smallest occupied cell mapped to `0`), and anchor steps `a_{r+1}-a_r` (with wrap) satisfying `sum(steps) = d`.
- **Declared species equivalence:** equality of the canonical representative
  `(rule, background_orbit, q, d, reduced_velocity, canonical_shape_cycle, canonical_anchor_steps, minimal_window_width, window_width_convention, readout, reflection_symmetry_allowed)`.
  Spatial translation (anchor choice), temporal phase shift and background-orbit phase/spatial rotation are always quotiented out. Temporal period is reduced to minimal period before canonical rotation. Left–right reflection is quotiented **only** when explicitly declared (`allow_reflection=True`) **and** `reflected_rule(R) == R`; declaring reflection on a non-symmetric rule raises `ValueError`. For Rule 110, `reflected_rule(110) = 124 != 110` (Round-11 refutation preserved). The default equivalence in this lane does **not** declare reflection even for symmetric rules, because that identifies opposite-velocity mirror partners (e.g. Rule-54 `R54-S01`/`R54-S03`) and destroys directional collision kinematics.
- **Minimal window width:** exact minimum over integer periodic window schedules equals the maximum per-phase support span (Round-11 periodic-schedule theorem); `window_width_convention = periodic_integer_schedule`. Balanced linear-schedule widths are also computable and match Round-11 (q=7 Rule-110 species periodic 14 vs balanced 15, etc.).
- **Canonical ID:** `R{rule}-{sha256(canonical_payload)[:prefix]}` with a deterministic collision-free prefix registry (`min_prefix=12`; if two distinct payloads collide at that prefix, the common prefix is extended until unique and the resolution is recorded). Full canonical SHA-256 is retained as provenance.

### 1.1 Canonicalization algorithm

1. Parse the background word cycle (or pure-shift orbit), validate exact rule evolution, minimal spatial period and minimal temporal period, and canonicalize under spatial rotation and temporal origin shift.
2. Normalize each support shape; reduce the temporal cycle to minimal period; rotate the `(shape cycle, anchor-step cycle)` pair to its lexicographically minimal cyclic rotation.
3. If reflection is declared and the rule is symmetric, reflect the background orbit and the cycle (`S_r -> sort(max(S_r)-o)`, `step'_r = -step_r - (max_{r+1}-max_r)` with cyclic max indices, `d'=-d`) and keep the smaller canonical payload.
4. Serialize the canonical payload deterministically; hash to the canonical SHA-256 and ID.

**Checked invariance (82 exact checks, 0 failures):** idempotence on all 23 canonicalized Round-11 species; cyclic temporal rotation invariance; anchor/spatial-translation/per-phase-anchor invariance via `normalize_trajectory_cycle`; background spatial/temporal rotation invariance; reflection rejection for Rule 110; reflection quotient allowed for symmetric Rule 90 only when declared; forced prefix-1 ID registry collision resolution extends to 3 hex characters with 23 unique IDs.

## 2. Language state `L` and update operator `Phi`

`L = (rule, backgrounds, species, alignments, reaction_table, conservation_basis, caps, provenance)`:

- `species`: canonical ID -> canonical representative (with `background_orbit`).
- `alignments`: canonical ID -> declared placements `(phase, anchor_residue)`; placement is metadata, not part of species identity.
- `reaction_table`: keyed by canonical reaction key:
  `{"arity": 2, "species_pair": [left, right], "alignment": {"left": {phase, anchor_residue}, "right": {phase, anchor_residue}}, "separation_scale": int, "horizon": int}`; explicitly declared arity-3 probes are also supported by the schema/operator (`arity: 3`).
- Outcome classes: `annihilation`, `resolved_known`, `non_colliding`, `emergent_resolved` (`outcome_subkind`: `known`/`new`), `unresolved`, `foreign` (carries an exact cap-escape witness). Emergent products carry exact persistence/localization certificates.
- `conservation_basis`: exact rational nullspace of `count_out - count_in = 0` over the declared resolved subtable only; unresolved/foreign/uncatalogued rows excluded and counted; no microscopic or physical conservation claim.
- `provenance`: species origins, first-discovery edges (participants -> producer collision token -> new product species), optional minimization removals, and verified DAG summary.

**`Phi` semantics (synchronous round):** canonicalize/deduplicate existing species; generate every declared collision key from the pre-round species set within caps (`pair_domain` policies: `all_ordered`, `approaching_only`, `declared_table_keys`; declared separation scales, horizon, `max_keys`, arity-3 probes); evaluate each key exactly; canonicalize emergent products, classify known/new or convert cap-exceeding persistent products to `foreign` with a witness; add genuinely new products within caps (when `retain_products=True`); optional iteration of composite minimization; recompute the conservation nullspace; record provenance edges/DAG. Rows involving newly discovered species enter the declared domain at the next application; `iterate_closure` repeats `Phi` to a stabilized round fixed point or explicit `max_rounds` cap. Exact cap fields are recorded in `data/results.json` and `manifest.json`.

**Provenance DAG:** only first-discovery edges are recorded, from pre-existing participant species and producer collision tokens to the newly discovered product; acyclicity is checked by Kahn topological sort. On the real Round-11 Rule-110 round there are 238 discovery edges, 247 DAG nodes, 714 edges, acyclic.

## 3. Round-11 committed-data reconciliation

Source files (SHA-256 recorded in `data/results.json`): `experiments/round11_rule110_catalog/data/results.json`, `experiments/round11_collisions/data/results.json`, `experiments/round11_conserved/data/results.json`.

All 23 distinct species whose shape/step/background records are committed (Rule 110 catalogue 12, Rule-110 collision species 8, Rule-110 collision emergent 3, Rule-54 3, Rule-184 alternating 2, Rule-184 zero 1) are canonicalized; shape cycles, widths and `sum(steps)=d` all match committed values (0 failures). Mapping rows keep both Round-11 IDs and the canonical ID.

**Mismatch reconciliation results (exact):**

- `catalogue S01 == collisions R110-S05` -> canonical `R110-d0db176d2662` (identical canonical payload).
- `collisions R110-S01` (`q=4, e=-2`, width 27) is absent from the Round-11 catalogue -> canonical `R110-792fdc74cbde`, `round11_catalog_id = null`.
- `collisions R110-S02` (`q=30, e=-8`, width 31) is also absent from the catalogue -> canonical `R110-3b48b3036369`.
- 6 Rule-110 matched pairs; 6 catalogue-only (`S02,S04,S06,S07,S11,S12`); 5 Rule-110 collision-only (the wide discovered species plus three emergent `N01..N03`); 6 Rule-54/184 collision-only species. Full table in `data/results.json: round11_reconciliation.mapping_table`.

## 4. Real-data exact checks (Round-11 Rule-110 table)

Input state `S0` = 7 committed table species (`R110-S01,S03..S08`); caps: approaching ordered pairs, scales `[0,1]`, horizon 220, ring periods 70, product caps `q_max=32, width_max=40`, residual caps as recorded. The committed-table evaluator reconstructs all 544 unique keys (0 duplicates).

- `Phi` is deterministic: repeated application yields identical `state_hash`; species inflation `S0 ⊆ Phi(S0)` holds (0 removed).
- New species discovered = exactly the three committed emergent species canonicalized (`R110-19f59f8ec126` N01 q=30,w=38; `R110-590cfe045843` N02 q=4,w=37; `R110-3d4e233537d7` N03 q=7,w=20).
- Outcome counts match committed exactly: annihilation 96, emergent_resolved 238, unresolved 210.
- Conservation basis on the 334 resolved rows: rank 7, nullity 3, exact rational nullspace. Committed Round-11 basis vectors (variable order mapped to canonical IDs) satisfy every resolved row (1002 checks, 0 failures) and span the same subspace (combined rank 3). Round-11 conserved lane reported 353 equations including 19 controls with the same rank 7 / nullity 3.
- Direct collision evaluator (own implementation of exact ring evolution, template matching, residual rigid-cycle search and canonicalization) exactly replays 4 committed entries: `R110-00001` (emergent N01), `R110-00113` (annihilation), `R110-00137` (unresolved), `R110-00179` (emergent N03). Outcome kind, outgoing known multiset, emergent canonical ID, collision onset time and initial anchors all match (4/4, 0 failures).

## 5. Closure modalities (declared bounded scope)

All flags are evaluated exactly within declared finite caps and reported in `data/results.json: synthetic_closure_cases`:

- `vacuous`: no persistent localized species in caps (also real bounded scans of Rules 0/255/90 find 0 species; Rule-184 zero background positive control rediscovers canonical `R184-9df527b92e6d`).
- `strong_closure`: non-empty `S`, full declared-domain coverage, every outcome resolved in `S`, no unresolved/foreign/uncatalogued outcomes.
- `weak_closure` / `round_fixed_point`: stabilized projection `Phi(L)=L` (no new species), unresolved outcomes permitted and reported.
- `hierarchy`: at least two consecutive growth rounds adding new canonical species with strictly increasing measured defect width; explicitly **bounded evidence only** (no unbounded hierarchy/exponent claim).
- `non_closure`: exact cap-escape/foreign witness (both an emergent product exceeding `width_max` converted to `foreign` and an explicit foreign witness are checked).
- Primary modality precedence: `vacuous > non_closure > hierarchy > strong_closure > weak_closure > undetermined_within_caps`.
- Deduplication of alias species and optional composite minimization work as declared; minimization is off by default so inflation holds.

**Finite observation scope:** every bounded scan, horizon, round cap and truth table is exact evidence only for the declared caps; it cannot prove asymptotic completeness, unbounded hierarchy or closure of an unbounded language.

## 6. Axiom / assumption census

`data/results.json: axiom_census` lists A1–A14 covering rule convention, ring/boundary geometry, background equivalence, defect definition, species equivalence, reflection restriction, canonical-ID provenance, language state, synchronous `Phi`, outcome classes, conservation scope, closure-modality scope, provenance DAG semantics and exact arithmetic.

## 7. Limitations and open risks

- No closure theorem claim: this lane is the formalism/reference-implementation milestone. Rule-110 closure iterations (A2) and the closure criterion (B3) consume this model.
- The reported Round-11 real-data `Phi` uses the committed collision table as evaluator (544 rows); direct simulation is used for 4 exact replays plus bounded vacuous controls, not full re-derivation of all 544 rows.
- Conservation basis is table-relative only; microscopic bridges are out of scope for this lane.
- Reflection is inactive by default even for symmetric rules to preserve directional kinematics; a downstream lane that wants reflection identification must explicitly declare `allow_reflection=True` and then handle orientation/chirality metadata.

## 8. Next step

Consume `core.canonicalize_species`, `language.LanguageState/phi/iterate_closure/evaluate_closure_modalities` in lane A2 (`rule110-closure`) and the panel audit (A3), using the canonical IDs and mapping table here as the shared species namespace; keep declared caps and exact labels attached to every closure verdict.
