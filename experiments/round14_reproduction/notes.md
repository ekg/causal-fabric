# Round-14 lane B2 — `reproduction` (reproduction with heritable variation)

Owner: `round14-reproduction`. Round: `14`. Lane: `round14_reproduction`.

Owned files:

- `experiments/round14_reproduction/__init__.py`
- `experiments/round14_reproduction/core.py` — exact ECA primitives, template
  occurrence/exact-copy decomposition, mutation relation, panel/ring/all-256
  scans, conservation checks, reproduction-criteria evaluator, declared
  11-state self-construction CA construct, readout-aliasing witnesses.
- `experiments/round14_reproduction/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`.
- `experiments/round14_reproduction/notes.md` (this file)
- `experiments/round14_reproduction/claims.tsv`
- `tests/test_round14_reproduction.py`

Reproduce from repository root:

```bash
python3 -m experiments.round14_reproduction.run_all
python3 -m pytest -q tests/test_round14_reproduction.py
```

**Evidence type:** exact integer / Boolean / finite-set arithmetic and SHA-256
over deterministic ASCII JSON; direct microscopic CA simulation; no floating
point, RNG, wall clock or unordered-iteration dependence. **Status labels:**
`proved`, `independently reproduced`, `numerically supported`, `conjectural`,
`refuted`. Every search declares finite caps; bounded scans never prove
unbounded or asymptotic claims. No biological-agency, actual-life,
physical-constant or completed-theory claim is made; "reproduction",
"offspring", "viable", "heritable variation" and "self-construction" are
operational terms under the declared finite definitions and caps.

## 0. Canonical conventions

- ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- Line: cell `i` is bit `i`, cell 0 leftmost; outside cells `-1` and `n` carry
  the declared zero background bit. Ring: neighbours `(i-1) mod N`,
  `(i+1) mod N`.
- Shift: `shift_s(w)[i] = w[(i-s) mod n]` (pattern moves right for `s > 0`).
- Template: canonical support word (first and last symbol `1`, internal zeros
  significant) of span at most `TEMPLATE_MAX_SPAN = 4`; the declared vocabulary
  is `{"1","11","101","111","1001","1011","1101","1111"}` (8 templates).
- **Copy:** an *isolated* occurrence of a template word `w` flanked by
  background 0 on both sides. **Separated copies:** supports disjoint with at
  least `GAP_MIN = 1` background cell between them. **Exact copy
  configuration:** support equals the disjoint union of separated isolated
  copies of a single template and nothing else (no undeclared debris).
- Declared 11-state radius-1 self-construction CA construct (not an ECA) on an
  open width-24 line with blank (0) boundary: states
  `blank, material, A0, A1, B_fresh, B0_spent, B1_spent, B_tx0, B_tx1, P0, P1`.

## 1. Operational criteria (exact, bounded)

All predicates are decided by direct exact simulation inside the declared caps
(panel 13 rules, 8 templates, open line `n=48`, seed anchor 24, horizon 14,
ring `n=16`, construct `n=24`, horizon 20). The criteria are:

1. **SINGLE_PARENT** — at `t = 0` the configuration is exactly one isolated
   parent copy of template `T` on the zero background (one object pair
   `[A_p, B_fresh]` plus declared environmental `MAT` cells for the construct).
2. **COPY (duplication / copying)** — the trajectory reaches an exact copy
   configuration of the same template type with `k >= 2` copies (construct CA:
   at least one completed offspring object and `>= 2` coexisting fresh objects).
3. **Generation wave / generation count** — an exact-copy event `(t,k)` that
   sets a new record maximum over earlier events starting from `k = 1` at
   `t = 0`. `generation_count` is the number of record-maximum waves with
   `k >= 2`. `COPY` plus record waves is *duplication/copying*; our separate
   **self-construction** class additionally requires offspring assembly from
   environmental material monomers (below).
4. **OFFSPRING_VIABLE** — every assessed offspring copy is viable:
   - ECA: the offspring template type is itself copy-competent (a single
     isolated copy reaches an exact duplication within the horizon) and the
     variant run shows at least one further reproduction wave. Persistence
     viability (`isolated occurrence present at every step t=1..p_min`,
     `p_min=1`) is reported separately; e.g. Rule 90 `11` is reproductively
     viable but fails isolated persistence at `t=1` (`1111`).
   - Construct CA: the offspring shell is fresh at birth (it can emit pointers
     and keeps cycling fresh/transmission states) and constructs a further
     generation in the same exact trace; a spent shell is non-viable.
5. **Mutation relation** — declared single-cell toggle on the template support:
   remove an occupied cell, or add/toggle one offset in `[-1, span]`, then
   canonicalize by translation (trim to first/last 1); result differs from
   parent and span `<= 4`. This yields **24 directed edges** on the 8 templates.
6. **Observable trait** — declared exact readout `phi(T) in {word, span,
   popcount}` evaluated from the copy bits. A variation counts only when
   `phi(T) != phi(T')`, measured on copies, not inferred from noise.
7. **VARIATION_INTRODUCED** — allowed mutation `T -> T'` with `phi(T) != phi(T')`.
8. **VARIATION_INHERITED** — the variant run from a single `T'` copy reaches
   `>= 2` exact-copy **record-maximum waves** of `T'` within the horizon (i.e.
   at least one further reproduction step beyond the first multi-copy wave),
   and all examined offspring copies measure `phi(T')`.
9. **REPRODUCE_HV (reproduction with heritable variation)** —
   `SINGLE_PARENT and COPY and OFFSPRING_VIABLE and VARIATION_INTRODUCED and
   VARIATION_INHERITED`, all inside caps with exact direct simulation. In the
   construct CA, `SELF_CONSTRUCTION_CLASS` and `MULTIPLE_VIABLE_COPIES` are
   additionally required.
10. **COPY_ONLY** — `COPY and SINGLE_PARENT and not VARIATION_INTRODUCED`:
    pure duplication/copying without heritable variation.
11. **Copying class vs self-construction class** —
    - *copying class*: offspring pattern is realized by CA propagation of the
      template on the declared background (additive/splitting/copying ECA); no
      separate environmental material species is consumed.
    - *self-construction class*: offspring object is assembled from declared
      environmental material monomers (2 `MAT` cells per child here), verified
      by exact provenance tags showing offspring cells derive from material
      cells rather than parent cells, with exact monomer consumption counted.
12. **Cost coordinates** (separate, no scalar complexity ranking): stored
    configurations/rows and trajectory hashes, line/ring cell-steps (`n*steps`),
    template-occurrence scan cells, mutation-edge evaluations, offspring/copy
    checks, material monomers consumed, generations.

## 2. Algorithms and exact searches

- **Template/line scan** (`scan_panel_templates`): 13 rules × 8 templates = 104
  runs, each 14 steps on `n=48` (seed anchor 24; light cone `10..41` strictly
  inside window). At each step: isolated occurrences of the template and exact
  copy decomposition (`exact_decomposition_line`). `light_cone_inside_window`
  and `single_parent_at_t0` are recorded for every pair.
- **Mutation scan** (`scan_mutation_edges`): 13 rules × 24 declared edges = 312
  edge evaluations, both lineages simulated exactly with cached template
  analyses (104 cached runs).
- **All-256 scan** (`scan_all256_single_cell`): every ECA rule, single-cell
  template `1` on `n=32`, anchor 16, horizon 14; reports both one-step
  duplicating rules and any exact-copy event inside the horizon.
- **Small-ring scan** (`scan_ring_panel`): 13 × 8 × 16 translations = 1664 runs
  on ring `n=16`, horizon 14; exact cyclic decomposition by bounded
  backtracking (`node_cap=200000`, recorded `nodes_max`); checks translation
  invariance of event sequences.
- **Conservation checks** (`check_rule_mass_conservation`): exhaustive ring
  enumeration for `N = 1..10` (2046 states per rule) for Rules 170, 204, 184,
  plus exact local-table identities.
- **Construct CA** (`construct_witness`): direct 11-state evolution plus a
  declared provenance-tag morphism (`construct_colored_evolve`) checked to
  project onto the base state trajectory at every step.
- **Internal checks:** 87 exact checks in `run_all.build_results()`
  (`checks.all_passed = true`).

## 3. Results, lemmas and bounded obstructions

### 3.1 ECA template copying table (exact, bounded caps)

Copy-competent templates per rule within the caps (29/104 (rule,template) pairs):

| rule | copy-competent templates | record-maximum waves |
|---|---|---|
| 90 | all 8 | `11`: `(2,2),(6,4),(14,8)`; e.g. `101`,`111` same; span-4 templates `(4,2),(12,4)` |
| 60, 102 | all 8 | `11`,`111`: `(4,2),(12,4)`; `1`: `(2,2),(6,4),(14,8)` |
| 54, 22 | `1`, `111` | `1`: Rule 54 linear `(2,2),(4,3),...,(14,8)`; Rule 22 `(2,2),(6,4),(14,8)` |
| 30 | `11` only | `(2,2)` single wave; `1111` ring-only artifact (see below) |
| 110, 184, 45, 0, 255, 170, 204 | none | bounded zero-copy |

- **Rule 90 exact doubling (proved, finite).** `F = S + S^{-1}` over GF(2);
  repeated squaring gives `F^{2^k} = S^{2^k} + S^{-2^k}`. For a template of
  span `<= 3`, the product expansion at `t = 2^{m+1}-2` gives `2^m` translates
  with pairwise spacing 4 (gap 1), hence exact copies: `t=2,6,14` yields
  `k=2,4,8`. Exact rows (trimmed): `t=0 "11"`, `t=2 "110011"`, `t=6
  "11001100110011"`, `t=14 "110011001100110011001100110011"`. The exact copy
  count sequence for template `1` is non-monotone (`t=1..14`:
  2,2,4,2,4,4,8,2,4,4,8,4,8,8) and for template `11` exact events occur at
  even times `t=2,4,6,8,10,12,14` with counts `2,2,4,2,4,4,8`, because additive
  descendants annihilate by XOR when they overlap; this is reported, not hidden.
- **Rule 60 / 102 exact copying (proved, finite).** `F = I + S` (or `S^{-1}+I`);
  `F^{2^k} = I + S^{2^k}` gives 2 copies at `t=4,8`, and `F^{12}=I+S^4+S^8+S^{12}`
  gives 4 copies at `t=12` for span `<= 3`. No mutation edge has more than 13
  heritable edges because span-4 variants reach only one multi-copy wave inside
  the horizon.
- **Rule 54 / 22 splitting (proved, finite).** A single `1` grows an exact
  isolated-copy array: Rule 54 gives exactly `k+1` copies of `1` at even times
  `t = 2k` (spacing 4) and `k+1` copies of `111` at odd times. Rule 22 has the
  same early waves followed by fractal cancellation. There is **no allowed
  single-cell mutation edge between copy-competent templates** (copy-competent
  set `{1,111}`; neighbours of `1` are `{11}`, of `111` are `{101,11,1111}`,
  none copy-competent), so no per-cell mutation heritable variation exists in
  these rules within caps. Temporal alternation `1 <-> 111` is type
  oscillation, not heritable variation.
- **Rule 30 (bounded).** `11` is copy-competent by a single exact wave at
  `t=2` (`"110011"`, 2 copies); later rows contain debris (`t=4` is not an
  exact decomposition). Single-cell `1` never exact-duplicates within the
  horizon. No allowed mutation neighbour of `11` is copy-competent, so no
  heritable variation. A naive isolated-single-`1` readout would alias chaotic
  debris as copies; the exact-copy criterion rejects that.
- **Rules 0 / 255 (vacuity).** Rule 0 absorbs any row to all-zero in one step;
  Rule 255 absorbs to all-ones in one step (on `n=16` seed `0000000010000000`
  -> `0000000000000000` / `1111111111111111`). Neither has any copy-competent
  template or isolated copy on the zero background.

### 3.2 Conservation obstruction (proved on rings all N; exact check N <= 10)

For Rules 170 (pure shift), 204 (identity) and 184 (`f(l,c,r) = r if c==1 else
l`), the number of ones is conserved on rings. For Rule 184, with a cyclic word
the counts of `10` and `01` boundaries coincide, so
`ones(F(x)) = #(c=1,r=1) + #(l=1,c=0) = ones(x)`. Any template copy has at
least `m >= 1` ones, so a single copy has `m` ones and `>= 2` copies require
`>= 2m > m`: **no trajectory on a ring (or inside a boundary-free light cone)
can reach `>= 2` exact copies of a nonempty template from one copy.** Exact
check: 2046 rings states for each of 170/204/184, 0 violations; local identities
verified (`local_identity_184/170/204 = true`). The panel scan agreeing with
zero copy-competent templates for these rules is consistent, not the proof.

### 3.3 All-256 single-cell scan and prior cross-check

- One-step duplication rules: exactly 16
  `[18,26,50,58,82,90,114,122,146,154,178,186,210,218,242,250]`, matching the
  committed Round-13 scan (`matches_lane_one_step_scan = true`).
- Any exact single-cell duplication within `H=14`: 56 rules; `>= 2` exact-copy
  waves: 46 rules (bounded coverage only; does not imply sustained viability).

### 3.4 Bounded copying-class heritable-variation construction (ECA Rule 90)

Declared mutation: `11 -> 111` (single-cell addition, span `2 -> 3`, popcount
`2 -> 3`). Both lineages are simulated exactly; trajectory SHA-256:
parent `11` `0a0aca79088ec266d628163f79c61d08f77ded79e1adc00617a92de3b665f29e`,
variant `111` `273e67bef00a4bb4bbfcd768cc8f16c2c573c67c3cf01275748e6352ffabfcc8`.
Both reach exact record waves `(2,2),(6,4),(14,8)`; variant offspring copies
checked across waves = `2+4+8 = 14`. Criteria vector:
`SINGLE_PARENT=true, COPY=true, OFFSPRING_VIABLE=true, VARIATION_INTRODUCED=true,
VARIATION_INHERITED=true, REPRODUCE_HV=true, COPY_ONLY=false,
generation_count=3`, classification
`reproduce_with_heritable_variation_copying_class`.

**Explicit scope:** this is copying-class only and bounded. The mutation is
declared and applied to the template before evolution (exogenous, not
endogenously generated by the organization); Rule 90 linearity makes all 8
templates copy-competent so there is no differential viability/selection; no
sum-of-ones conservation holds (the rule is non-conservative); in-situ mutation
of one copy inside a multi-copy wave produces XOR interference
(`readout_aliasing.eca_in_situ_mutation`, where the mutated row does not
decompose as copies of a single template), so mutation-on-template with
translation-gauge continuation is a declared protocol (exact translation
commutation verified in 900 interior checks, 0 failures), not a physical claim.

### 3.5 Declared self-construction CA construct (bounded witness, non-ECA)

11-state radius-1 CA, `n=24`, horizon 20, material pairs at `(6,7),(11,12),(16,17)`.
Object = fresh builder `[A_p, B_fresh]`; `B_fresh` transcribes program `p` from
`A_p`, emits pointer `P_p` and returns to `B_fresh`; `P_p` moves right, waits at
`MAT`, converts two consecutive `MAT` monomers into a child `[A_p, B_fresh]`
(first monomer -> core, second -> fresh shell) and dissolves.

- Base program 0: births at `t=7,13,19`, anchors `6,11,16`, all program 0,
  fresh shells; 6 `MAT` cells consumed, exactly 2 per offspring; up to 3 fresh
  objects coexist; provenance tags of all offspring core and shell cells are
  `1` (material-origin) while parent residue tags are `0`;
  `REPRODUCE_HV=false, COPY_ONLY=true`.
- Program 1 (single-cell mutation `A0 -> A1`, Hamming distance 1 at position 0):
  births at `t=7,13,19`, anchors `6,11,16`, all program 1; `VARIATION_INHERITED=true`,
  `REPRODUCE_HV=true`, classification
  `reproduce_with_heritable_variation_self_construction_class`, 3 generations.
- Negative `inherit_off`: births all program 0 -> variation introduced but not
  inherited (`REPRODUCE_HV=false`).
- Negative `sterile_child`: one birth with spent shell `B0_spent`, no further
  generation -> offspring non-viable (`REPRODUCE_HV=false`).
- Negative `no_material` / `single_material`: 0 births; single monomer stalls
  pointers (`max_concurrent_fresh_objects=1`).
- Rows hashes: base0
  `327192a6587f7975d0f59af3ba93c5a12e05f7be088b2f76d329c72d1f31b7d1`;
  program1 `440e474faa91b4cb8938c4e54ef790ef223b82f2524825b001c08ff0f2dfd6a5`.

This is a declared non-ECA construct within caps; it is not an ECA result and
not an actual-life or biological-agency claim.

### 3.6 Negative controls and readout/gauge aliasing

- Pure duplication without variation: Rule 90 `11` no mutation (`COPY_ONLY=true`),
  Rule 30 `11` (`COPY_ONLY=true`).
- Non-viable offspring: Rule 54 `1 -> 11` (allowed mutation; `11` is not
  copy-competent, `REPRODUCE_HV=false`); Rule 30 `11 -> 1` (same).
- Non-allowed multi-cell change: Rule 54 `1 -> 111` (`mutation_allowed=false`).
- Mutation not transmitted / type transduction: Rule 54 parent `11` produces at
  `t=1` exactly two copies of type `1` (`"1001"`), not type `11`; parent type is
  not copy-competent (`variation_inherited=false`).
- Rules 0/255 vacuity (above).
- Readout aliasing:
  1. Rule 255 coarse popcount counts 16 "copies" versus 0 isolated copies.
  2. Rule 90 `11` at `t=1`: 3 overlapping `11` substrings versus 0 isolated
     copies (exact duplication only at `t=2`).
  3. Observation window `[24,48)` sees 1 of 2 Rule-90 copies at `t=1`
     (false negative versus full window).
  4. Trait readout: `101 -> 111` keeps span 3 (span readout misses variation)
     while word/popcount readouts detect it (`REPRODUCE_HV=true`).
  5. Ring-size cap: Rule 90 `1` on ring `n=16` wraps and cancels to all-zero at
     `t=8` (copy counts `2,2,4,2,4,4,8,0,...`), whereas the line keeps copies at
     the same horizon; Rule 22 also reaches all-zero at `t=8`; Rule 30 `1111`
     has a ring-only exact 2-copy event at `t=12`.
  6. In-situ mutation of one copy inside a multi-copy additive wave produces
     XOR interference (mutated rows `"111011"`, `"11010111"`, `"1110001011"`;
     no single-template exact decomposition at steps 0-2).

## 4. Cost accounting (separate coordinates)

- Template/line scan: 104 runs, 1456 steps, 69,888 cell-steps, 149,760
  occurrence-scan positions.
- Mutation scan: 24 declared edges/rule, 312 edge evaluations, 104 cached runs,
  69,888 line cell-steps.
- All-256 single-cell scan: 256 rules × 2 passes, 3840 steps, 122,880 cell-steps.
- Ring scan: 1664 runs, 23,296 steps, 372,736 cell-steps.
- Conservation: 3 × 2046 = 6138 ring states checked.
- Construct: 6 stored trajectories × 20 steps = 120 steps, 2880 cell-steps;
  6 colored provenance replays for stored witnesses; 20 material monomers
  consumed across stored trajectories (base0 6, program1 6, inherit_off 6,
  sterile 2); offspring checks: 28 ECA copy checks in central witnesses and 10
  construct births across stored traces.
- No floating point, no scalar complexity score; configurations, cell-steps,
  checks and resources are reported separately.

## 5. Provenance (parsed as data; SHA-256)

Stage-A results (read-only data, hashes recorded in `results.json`):

| path | bytes | SHA-256 |
|---|---|---|
| `experiments/round14_bench/data/results.json` | 1199029 | `8b643ade2c956e3d2352237729cda76a07f14dc8bca6df87a98f0cda748f4aed` |
| `experiments/round14_competitive_org/data/results.json` | 79064 | `6a30a34454435345f4255617487938903426d60022b34f654f01466003e8808a` |
| `experiments/round14_org_discovery/data/results.json` | 1074445 | `40b794eec22c738baaf4f1acb8478551e3b570ec7a7a65058e2e35f78ff8cef8` |
| `experiments/round14_org_formalism/data/results.json` | 282298 | `edaf863b784c7882c29d16301b796f6dc95d8cca66166deea81d500d809b27ba` |
| `experiments/round14_panel_org/data/results.json` | 251713 | `d35c09c2414cd69cc06b5a1902a1f81caf765277d2df80d0dbb287b71c02eec9` |

Prior committed artifacts (data only):

| path | bytes | SHA-256 |
|---|---|---|
| `experiments/round12_cybernetic/data/results.json` | 146653 | `4178777ae0002ca48043eaaa8862a8cb185e6ff45ab059a6fc79af6895521593` |
| `experiments/round13_closure_theory/data/results.json` | 48471 | `a05fd6dc6289457087aa2f3c02044f8095e0ab8ab3a4ae34ab936cf342b327d9` |

Consistency checks (all true/recorded): lane panel equals Stage-A panel-org
panel `[110,54,184,30,45,22,90,0,255,170,204,60,102]`; A1 `REPRODUCE` axiom
requires heritable variation; Stage-A `competitive-org` reports
`self_produced_heritable_variation_found=false` and `two_copy_organization_found=false`;
A3 vacuous rules `[0,255]`; Round-13 one-step 16-rule duplication scan matches
this lane's independent all-256 scan.

## 6. Limitations

- All results bounded by declared caps; no unbounded/asymptotic claims.
- Rule-90 heritable variation is copying-class with exogenous mutation, no
  differential viability/selection and non-conservative mass.
- In-situ mutation in additive CA causes XOR interference; isolated-copy /
  template mutation and translation-gauge continuation are declared protocols,
  not claimed physically free.
- The 11-state construct is a declared non-ECA bounded witness, not an ECA
  theorem and not an actual-life claim.
- Zero-background reads for Rules 110/45 are not their working ether backgrounds
  (Rule 110 period-14 ether lies outside this lane's background caps; earlier
  rounds cover it).
- Ring `n=16` shows wrap/cap artifacts reported separately from line results.
- Template vocabulary, mutation relation, separation gap, trait readout and
  observation window are declared gauges; aliasing witnesses show verdict
  sensitivity.

## 7. Next step

Expose the exact predicate/cost/gauge schema to Stage-C adversarial replication
and the parent report, keeping copying-class (Rules 90/60/102), splitting-class
(Rules 54/22), isolated-block (Rule 30), conservation-obstructed (Rules
184/170/204), vacuous (0/255) and declared self-construction (11-state
construct) clearly separated. No unbounded ECA self-reproduction claim is
warranted by these bounded scans.
