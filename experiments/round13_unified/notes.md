# Round-13 lane B3 (`unified`) — unified reference-free closure/chemistry classification and cross-lane reconciliation

**Status labels used:** `proved`, `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`. Every claim in this lane is exact integer / Boolean /
rational (`fractions.Fraction`) arithmetic, exact graph transitive closure,
independent exact ECA ring recomputation, and SHA-256 over canonical
serializations. No floating point, sampling or RNG is used. Committed Stage-A
JSON files are parsed as data only; no Stage-A code is imported.

## 0. Reproduction and owned files

```bash
python3 -m experiments.round13_unified.run_all
python3 -m pytest -q tests/test_round13_unified.py
```

Owned files:

- `experiments/round13_unified/core.py` — exact ECA truth-table predicates
  (reflection, centre-only, quiescence, GF(2) ANF/affine/linear, degree), raw vs
  signed shift, phase conventions `phase_minus`/`phase_plus`, exact bitwise ring
  step, independent Rule-110 ring-1120 witness reconstruction, exact transitive
  closure of directed edge sets, minimal rigid recurrence and velocity helpers.
- `experiments/round13_unified/sources.py` — data-only loader for the seven
  merged Stage-A `results.json` files plus the Round-11 object-discovery and
  collision `results.json` files, recording path, byte count and SHA-256.
- `experiments/round13_unified/reconcile.py` — exact cross-lane reconciliation
  of Rule-110 primary ether, background selection, orbit censuses, phase/charge
  sign conventions, interface clocks/velocities, species labels and gauge groups.
- `experiments/round13_unified/classify.py` — recomputation of closure-chemistry
  metrics, unified per-rule classification records, four-criterion comparison
  matrix with exact agreement/divergence causes, and coarse comparison.
- `experiments/round13_unified/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json`; 409 exact boolean checks, 0 failed.
- `experiments/round13_unified/notes.md`, `claims.tsv`,
  `tests/test_round13_unified.py`.

## 1. Conventions and gauge (validated against Stage-A)

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring:** cell `i` is bit `i`, cell 0 leftmost; neighbours `i-1, i+1 mod N`.
- **Shift:** `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right for `s > 0`);
  raw `s in 0..p-1`, signed balanced representative in `(-p/2, p/2]`.
- **Phase conventions reconciled here (exact identity):**
  - `phase_minus` (closure_chemistry, bench, refdom_discovery):
    `row[i] = w[(i - s*t - phi) mod p]`.
  - `phase_plus` (topo_charges; equals the brief's displacement `delta`):
    `row[i] = w[(i - s*t + phi) mod p]`.
  - Hence `phi_minus = -phi_plus mod p`; the two conventions produce identical
    rows for every cell and time (checked over all 421 time slices of the
    ring-1120 witness, 0 failures).
- **Morphism charge:** `Q = phi_right - phi_left mod p` under either convention;
  switching the phase-label sign negates the charge list and swaps the left/right
  values of the two-interface witness. Intrinsic_id uses placement labels
  `rho = phi_minus + base_offset` (exterior `s1`, interior `s9`, offset cancels)
  and defines `Q = rho_L - rho_R mod p`, the negative of the brief's orientation;
  numerically its interface charges equal the `phase_plus` charges. The actual
  `rho_L - rho_R` definition is recorded explicitly in `results.json`.
- **Kinematics:** velocity is the reduced exact rational `d/q` (lab frame).
  Clocks `q` are per-lane representatives; a different clock with the same
  reduced rational is not a velocity disagreement.
- **Gauge equivalence:** spatial translation (`phi -> phi - d`), temporal-origin
  shift (`phi -> phi - s*T`) and background-phase rotation (`phi -> phi + a`);
  left-right reflection only for reflection-symmetric rules (Rules 54, 90, 204, 0,
  255, 51), never for 110, 184, 30, 170. Pure-shift phase group order is `p`
  with subgroup `H` order `gcd(p,s)` and temporal period `L = p/gcd(p,s)`;
  verified all checks (`results.json: reconciliation.gauge_groups`). The Round-11
  Rule-54 ether cycle `0001 -> 1011 -> 0100 -> 1110` is non-pure-shift with
  quotient order 8 (`Z_4 x Z_2`), recorded as a documented non-compatible group.

## 2. Stage-A input provenance

The lane parses and hashes these committed inputs (hashes recomputed at run time
and recorded in `results.json: provenance` and the manifest):

- `experiments/round13_refdom_formalism/data/results.json`
- `experiments/round13_refdom_discovery/data/results.json`
- `experiments/round13_closure_chemistry/data/results.json`
- `experiments/round13_closure_theory/data/results.json`
- `experiments/round13_topo_charges/data/results.json`
- `experiments/round13_intrinsic_id/data/results.json`
- `experiments/round13_bench/data/results.json`
- `experiments/round11_object_discovery/data/results.json` (coarse comparison)
- `experiments/round11_collisions/data/results.json` (Round-11 summary reconciliation)

The lane declares its own computation caps: Rule-110 ring 1120, interval
`[281,302)`, horizon 420, sample times `[0,84,168,252,336,420]`, phases
`phi_minus=8`, `phi_plus=6`; transitive-closure iteration cap 64. Inherited
Stage-A key caps are copied into `results.json: caps.stage_a_key_caps`.

## 3. Independent Rule-110 ring-1120 certificate (exact recomputation)

The lane reconstructs the row from both phase conventions and evolves Rule 110
for 421 time slices with exact bitwise ring arithmetic (`core.ring1120_independent_witness`):

- `phase_minus` construction: exterior `phi=0`, interval `[281,302)` set to
  `phi=8`; `phase_plus` construction: exterior `phi=0`, interval set to `phi=6`.
  The two initial rows are bit-identical; all 421 time-slice convention rows are
  identical (`convention_equal_checks=421`, failures 0).
- Exact row hashes match the committed topo-charges certificate:
  - initial `a343ca15062dcd31cfa1e5bac4824c19283db8664d85f97883b2be11dab8b023`
  - final `d8ea22917034709c509af980c6c338011f778d1e7f318b908d981c5f79d49382`
- Doubling/reference-biased defect counts at `t=0,84,168,252,336,420`:
  `11, 67, 123, 179, 235, 291` (exact match).
- Two-domain piecewise formula verified at every cell of every time slice:
  `a(t) = 281 - ceil(t/2)`, `b(t) = 303 + 2*floor(t/3) + offset[t mod 3]`
  with `offset=[0,-1,1]`; `piecewise_checks=421`, `piecewise_failures=0`.
- Exact boundary recurrences: left `a(t+2)-a(t) = -1` for all valid `t`
  (minimal rigid recurrence `q=2,d=-1`, average velocity `-1/2`); right
  `b(t+3)-b(t) = 2` (`q=3,d=2`, velocity `2/3`).
- Charge bookkeeping: `phase_minus` left `0->8` charge 8, right `8->0` charge 6;
  `phase_plus` left 6, right 8; both sum to `0 mod 14`, raw lift sum `14`
  (winding 1); balanced representatives `[-6,6]` and `[6,-6]`.

## 4. Unified reference-free classification taxonomy and panel summary

**Normalized unified class** is derived from the closure_chemistry
`closure_status` plus its observed finite-round flags and recomputed
species/round counts; the exact crosswalk to the lane label is recorded per
rule and checked (`class_crosswalk_agrees` true for all 12 panel rules):

| unified class | closure_chemistry status / lane class | meaning (bounded) |
|---|---|---|
| `vacuous` | `vacuous` / `vacuous` | 0 species discovered under caps |
| `ballistic_no_products_within_caps` | `no_approaching_products_within_caps` / `ballistic_no_approaching_products_within_caps` | elementary rigid species exist, 0 composite species, no approaching products registered |
| `weak_fixed_point_with_unresolved` | `weak_fixed_point` / `weak_fixed_point_with_unresolved` | final round adds 0 species but unresolved outcomes remain (not a strong closure certificate) |
| `open_combinatorial_chemistry_within_caps` | `capped_open` / `combinatorial_chemistry_within_caps` | 2+ productive rounds, self-constructing witnesses, product cap truncated final round |

Panel = 12 rules `[110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204]` (contains
all required 9). Exact summary (all metrics parsed/recomputed from Stage-A
records under their declared caps):

| rule | declared role | unified class | species (elem/comp) | grammar | round new counts / max widths | C2 | C3 verdict (short) | C4 base→closure (rounds) |
|---|---|---|---|---|---|---|---|---|
| 110 | required_primary_ether | `open_combinatorial_chemistry_within_caps` | 44 (19/25; 33 interface, 11 molecule) | 150 | [13,11,1] / [20,27,18] | partial round1 +3, 210 unresolved, 5 undeclared | objects/charges recovered; labels not identifiable | 14→36 (1) |
| 54 | required_ether_temporal_cycle | `weak_fixed_point_with_unresolved` | 11 (10/1; 4 interface, 7 molecule) | 14 | [1,0] / [9] | partial round1 +R54-N01, 0 undeclared | object recovered, two equivalent placements + readout alias | 24→121 (3) |
| 184 | required_shift_ether_rich | `ballistic_no_products_within_caps` | 61 (61/0; 25 interface, 36 molecule) | 61 | [] | alternating closed round0 annihilation only; zero no collisions | objects recovered; composition/template not identifiable | 91→256 (2) |
| 30 | required_chaotic | `vacuous` | 0 | 0 | [] | not evaluated | no localized rigid object in caps | 8→20 (1) |
| 45 | required_chaotic | `vacuous` | 0 | 0 | [] | not evaluated | not evaluated | 35→169 (2) |
| 22 | required_chaotic | `vacuous` | 0 | 0 | [] | not evaluated | not evaluated | 38→49 (1) |
| 90 | required_additive | `vacuous` | 0 | 0 | [] | not evaluated | additive superposition control | 12→49 (2) |
| 0 | negative_trivial_fixed_0 | `vacuous` | 0 | 0 | [] | not evaluated | centre-only universal zero-influence cut | 0→0 (0) |
| 255 | negative_trivial_fixed_1 | `vacuous` | 0 | 0 | [] | not evaluated | centre-only universal zero-influence cut | 0→0 (0) |
| 8 | negative_trivial_fixed_0 | `vacuous` | 0 | 0 | [] | not evaluated | not evaluated | not evaluated |
| 170 | control_all_primitive_shift | `ballistic_no_products_within_caps` | 16 (16/0; 14 interface, 2 molecule) | 16 | [] | not evaluated | orbit library + reflection only | not evaluated |
| 204 | control_all_primitive_fixed | `ballistic_no_products_within_caps` | 16 (16/0; 14 interface, 2 molecule) | 16 | [] | not evaluated | centre-only universal zero-influence cut | not evaluated |

**Exact recomputation of closure-chemistry records:** for all 12 rules the lane
recomputed species origin counts (elementary/composite), kind counts
(interface/molecule), total, per-round new-species counts and max new widths,
and interface/molecule charge and velocity sets from the committed species
registry; all 12 pass (`closure_chemistry_recomputed_exact_rules` = all 12).
For Rule 110 it additionally recomputed from the committed 1757-experiment
record: grammar size `19 + 131 = 150`, productive reaction rules 131, per-round
outcome counts (round 1: 2 annihilation,2 composite_bound,112 domain_interface,
62 emergent_known,88 unresolved; round 2: 5,2,242,162,1,179; round 3:
6,478,184,232), 4 self-constructing witnesses with 2 unique signatures, and
exact experiment-set SHA-256 values match the committed round summaries.

**Hierarchy/growth and charge highlights (bounded):**
- Rule 110: round new species `13,11,1` with widths `20,27,18` (widths not
  strictly increasing); three-body audit 60 experiments, 31 resolved, 4 novel
  witnesses; interface charges 1..13 and velocities `-1/2,-4/15,0/1,1/5,2/3`;
  table charge system rank 7/nullity 3, count+velocity nullity 0; topological
  species charge 0 on every localized table species; no microscopic additive or
  GF(2)-linear invariant in caps on rings 3..12 / supports 1..6.
- Rule 184: 61 elementary species (25 interfaces, 36 molecules); microscopic
  particle-number invariant `P(x)=sum_i x_i` conserved on rings (topo bridge);
  alternating table charge `[+1,-1]` matches the microscopic defect, distinct
  from interface phase charge (0 on localized same-phase particles).
- Rule 54: 1 composite species added in round 1, weak fixed point at round 2
  with unresolved=17 of 28 final-round outcomes (breakdown dominant); table
  charge count rank 3/nullity 1, mod-4 torsion (8 solutions vs Z_4 span size 4);
  no microscopic additive/linear bridge in caps.
- Controls 170/204: 16 elementary species each, 0 composite, no approaching
  products; Rule 204 species are static blocks under identity dynamics
  (intrinsic centre-only universal zero-influence cut), not dynamical objects.
- Vacuous rules 0,255,8,30,45,22,90: 0 species in reference-free closure
  discovery; 0 and 255 have empty domain-aware track closures; 8 is not in the
  bench or intrinsic panels and is tracked as not evaluated there.

## 5. Criteria comparison (exact agreement/divergence with causes)

Four criteria are compared per rule: **C1** reference-free closure
(closure_chemistry), **C2** Round-11 reference-biased closure
(closure_theory bridge), **C3** intrinsic identifiability (intrinsic_id), **C4**
domain-aware track closure (bench per-rule graphs, independently recomputed).
`criteria_comparison` records a verdict matrix plus 16 agreement entries and 12
divergence entries, each with exact causes. Key results:

- **C1 vs C2 (both evaluated on 110, 54, 184):**
  - 110: both indicate not closed under resolved products, with a declared scope
    difference — C1 is `capped_open` (product cap truncated, growing species over
    2+ rounds, 232 final-round unresolved/foreign outcomes, 44 species incl. 33
    interfaces) while C2 partial closure adds N01/N02/N03 in 1 round but still
    has 210 unresolved entries in 5 undeclared pairs (spans 29..111, median 80,
    all exceeding max P0 width 27) and 91 missing ordered pairs.
  - 54: divergence in final status/scope — C1 is `weak_fixed_point_with_unresolved`
    (round 1 adds 1, round 2 adds 0, unresolved remains; 11 species incl. 4
    interfaces), while C2's 10-entry table is fully resolved (8 emergent_resolved,
    2 annihilation), adds R54-N01 in 1 round with 0 undeclared pairs on 3 species.
  - 184: agreement on no productive composite synthesis despite different
    vocabularies — C1 has 61 elementary/0 composite species, C2 alternating table
    closed at round 0 with 2 annihilation entries and zero-background 1 species.
- **C1 vs C4 (all 9 bench rules):**
  - Rules 0/255 agree trivial (vacuous, empty closure).
  - Rules 30, 45, 22, 90 diverge: C1 vacuous (0 rigid localized species) while C4
    has finite nonzero closures `30: 8→20 (1 round)`, `45: 35→169 (2)`,
    `22: 38→49 (1)`, `90: 12→49 (2)`. Exact cause: C4 counts phase-change
    morphisms between tracks of the declared multi-background family (finite graph
    transitive closure), whereas C1 requires rigid localized species with
    approaching-product probes and finds none in caps.
  - Rules 110, 54, 184 diverge in closure status: C4 reach finite fixed points
    `14→36 (1)`, `24→121 (3)`, `91→256 (2)` because the track graph is finite
    (closure_theory T1.2 finite-universe bound), whereas C1 is not a strong
    global species-closure certificate (`capped_open`, `weak_fixed_point`, or
    ballistic no-products). Domain-aware finite closure does not imply
    reference-free species closure.
- **C1 vs C3:**
  - 110/54 agree objects exist and are recovered, and C3 adds exact identifiability
    limits (background declaration w1: max defect 5→163; w3 max common cyclic
    substring 12 (Rule 110) / 13 (54, 184); w4 boundary overlap/gap split horizon
    dependent while charges {8,6} invariant; Rule 54 two equivalent placements
    `c0:r3`, `c2:r1` and readout width collapse).
  - 184 diverges: C1 declares 61 elementary / 0 composite species, but C3 shows
    composition is not trajectory-identifiable — on ring 8, horizon 5, initial
    `101` admits both a single width-3 composite template and two width-1
    elementary cars with 0 mismatches (trajectory sha256
    `7768b1d86f50b8eef9d4df02155a12bf77e78bf7cdfe24e26b19938aab4ee68a`), plus
    truncated p13/p14 template alias on N=24 < 2*p_max. Exact cause:
    elementary/composite is relative to declared grammar/seed caps.
  - 204 diverges: C1 reports 16 rigid species (14 interfaces velocity 0/1, 2
    molecules), while C3 identifies Rule 204 as centre-only with universal
    zero-influence cut (identity dynamics); static blocks are not causal objects.
  - 30 agrees no localized object (gap grows 1→49 with no rigid recurrence; 0/2100
    zero-influence pairs); 90 agrees additive control (0 superposition mismatches);
    0/255 agree trivial; 170 evaluated separately (orbit library 71/71, reflection
    asymmetric); 45/22/8 not evaluated in C3.
- **C3 vs C4:** rules 30 and 90 diverge for the same declared-family cause as
  C1 vs C4 (no localized object / additive control yet nonzero track closure);
  rules 0, 255, 204 agree no dynamical chemistry; remaining both-evaluated rules
  are recorded as no-conflict separate evaluations.

## 6. Background, orbit, label and velocity reconciliation (exact)

- **Rule-110 primary ether across six sources + own recomputation:** exact word
  `00010011011111`, `p=14`, `s_raw=10`, `signed_s=-4`, `L=7` in
  closure_chemistry, bench, refdom_formalism, topo_charges, refdom_discovery
  witness, intrinsic_id orbit `p14_L7_00010011011111`, and own recomputation;
  all checks pass (`reconciliation.rule110_primary_ether`).
- **Background selection comparison (closure_chemistry p<=8 maximal-period rule
  vs bench LCG observation-fit rule):** exact agreement on 5 rules
  `[110, 54, 45, 0, 255]`; declared disagreement on 4 rules `[184, 30, 22, 90]`
  (e.g. 184 closure `00000001` p8 vs bench `01` p2; 30 closure `00111` p5 vs
  bench observation `00001111010011` p14; 22 closure `0001011` p7 vs bench
  selected all-zero `0`; 90 closure `0010111` p7 vs bench `00011010110111` p14);
  bench absent for `[8, 170, 204]`. Exact cause is the declared selection rule
  and p_max difference, not an arithmetic error. Intrinsic_id w1 independently
  shows background declaration changes defect verdicts (110 max defect 5→163 on
  all-zero alternative; 184 max defect 1→23 on all-one alternative). Bench
  declared families: rule 184 closure p8 background is not in bench p<=4 family;
  rule 110 and 54 closure backgrounds are in their declared family.
- **Orbit census comparison (refdom_discovery all recurrent classes vs
  intrinsic_id p<=p_max,L<=l_max orbits):** both evaluated for 7 panel rules;
  Rule 184 agrees exactly (353 = 353); rules 0, 255, 110, 30, 54, 90 differ
  because of declared caps/definitions (refdom phase_period_cap=128 includes
  general temporal cycles; intrinsic l_max=8 for controls or 14 for main rules).
  No silent count merging is done.
- **Species labels and morphisms:** canonical reconciliation is descriptor-based
  (kind, charge mod p, clock q, step e, reduced velocity, canonical shape), not
  ID-string based. closure_chemistry's 44 primary Rule-110 species map to
  Round-11 as 7 mapped molecules (exact `(q,e,shape)` equality; 6 table species
  plus emergent N03) and 4 unmapped Round-11 IDs (`R110-S01`, `R110-S02`,
  `R110-N01`, `R110-N02`); all 33 interfaces have no Round-11 counterpart,
  giving the 11-species Round-11 partition `7 + 4`. Topo table species order of
  10 matches closure_theory's bridge certificate. Bench track node labels and
  refdom_discovery phase/gap signatures are lane-local; cross-lane reconciliation
  uses the exact descriptors above.
- **Phase/velocity reconciliation:** all lanes report left interface velocity
  `-1/2` and right `2/3` exactly. Left charges are 8 in the `phase_minus`
  convention (closure_chemistry/bench/refdom_discovery), 6 in `phase_plus`
  (topo_charges), and 6 in intrinsic_id's `rho_L - rho_R` definition; all are
  related by the exact sign/offset relations above. Left clock is `q=2,d=-1` in
  topo's boundary formula vs `q=4,d=-2` in closure/intrinsic/refdom rigid
  interface cycles; both reduce to `-1/2`. Right clock is `q=3,d=2` everywhere.
  `q` in closure_chemistry species records is a clock period, not a charge.

## 7. Coarse comparison (exact predicates, no vague scalar)

- **Round-11 reference-biased particle existence** (primary rules
  `{106,110,184,54}`, negative rules `{22,30,45,90}`, not evaluated
  `{0,255,8,170,204}` in its panel): agrees on all 7 panel rules where both
  criteria are evaluated (3 primary with positive species, 4 negative with
  vacuous species), 0 disagreements, 5 not evaluated; Rule 106 is in Round-11's
  panel but outside the Stage-A unified panel and is recorded as such. This is
  agreement on existence only; Round-11's detector is reference-biased.
- **Exact algebraic predicates from truth tables** (own computation): for the 12
  panel rules, affine-over-GF(2) rules are `[0, 90, 170, 204, 255]`
  (linear `[0,90,170,204]`, constants 0/255 affine non-linear); non-affine are
  `[8, 22, 30, 45, 54, 110, 184]`; centre-only `[0, 204, 255]`;
  reflection-symmetric `[0, 22, 54, 90, 204, 255]`; non-quiescent `[45, 255]`
  (reflected inner rules recorded, e.g. 110→124, 184→226, 30→86, 170→240, 8→64).
  Exact counterexamples: affine rules span `vacuous` (0,90,255) and
  `ballistic_no_products_within_caps` (170,204); non-affine rules span open
  chemistry (110), weak fixed point (54), ballistic (184) and vacuous
  (8,22,30,45); centre-only rules are not chemistry. Coarse predicates therefore
  do not determine the classification.
- **Declared panel roles** (`required_chaotic`, `required_additive`, etc.) are
  priors from the Round-13 lane panels, not computed classes; reported with exact
  witnesses only.
- **Wolfram classes are not used:** no exact class table or certificate exists in
  the repository, so no unverified literature scalar is assigned. Any coarse
  notion used here carries an explicit exact definition/counterexample.

## 8. Negative controls and refutations

Exact negative controls (all pass, `negative_controls.checks`):
- Rules 0 and 255: vacuous species, empty track closure, centre-only universal
  zero-influence cut.
- Rule 8: vacuous, absent from bench and intrinsic panels, marked not evaluated
  rather than silently classified.
- Rules 170 and 204: 16 ballistic species each, 0 composite, not chemistry; 204
  is identity dynamics (static blocks, centre-only).
- Rule 90 additive control: linear GF(2) truth table, 0 superposition mismatches,
  vacuous species but 49 track-closure morphisms; divergence recorded, not
  conflated.
- Rules 30, 45, 22: chaotic controls with vacuous species and nonzero track
  closure; divergences recorded.
- Rule 54 weak fixed point is not a strong closure certificate (breakdown present
  and dominant in final round).
- Rule 184 composition-ambiguity witness refutes trajectory-identified
  elementary/composite labelling.
- Exact refutations recorded in `claims.tsv`: domain-aware finite fixed point does
  not imply reference-free species closure; affine/non-affine or centre-only
  algebra does not determine chemistry; elementary/composite labels are not
  trajectory-identifiable; primary background selection is not lane-independent;
  weak fixed point does not imply strong closure.

## 9. What finite bounded classification does and does not prove

**Does (inside declared caps):**
- Provides an exact, deterministic cross-lane classification of the 12-rule
  panel under four declared criteria, with recomputed species/grammar metrics,
  closure rounds, hierarchy/growth counts, charge/identifiability summary and
  exact witnesses/counterexamples.
- Independently reproduces the Rule-110 ring-1120 certificate (exact row hashes,
  diff counts, piecewise formula at all 421 slices, reduced interface velocities,
  charge multiset and winding), and independently reproduces the 9 bench
  domain-aware closure histories by exact transitive closure.
- Reconciles all cross-lane sign, shift, charge and label conventions with exact
  identities, and records every background/cap selection disagreement explicitly.

**Does not:**
- Re-run or enlarge Stage-A searches; all Stage-A metrics inherit their finite
  caps (e.g. closure_chemistry max 3 primary rounds/900 experiments per round,
  bench p_family_max=4, refdom_discovery vocab_cap=12/p_max=14, intrinsic
  l_max=8/14, Round-11 table 544 entries with 210 unresolved).
- Establish unbounded closure, unbounded hierarchy/asymptotic growth, completeness
  of a rewrite grammar, or absence of objects/species outside declared caps and
  panels. A finite graph-closure fixed point is not a global species-closure
  proof; `P_n == P_{n+1}` on an untruncated operator or an analytic theorem would
  be required (closure_theory T1.2/T2.3).
- Prove the primary background is intrinsic, or that an elementary/composite
  label is trajectory-identifiable without a declared grammar/prior.
- Make any quantum/SR/physics, agency/biology, completed-theory or machine
  learning complexity claim.

## 10. Open limitations and next step

- **Open limitations:** intrinsic_id does not cover rules 45, 22, 8; Round-11
  collision tables and closure_theory bridge cover only 110, 54, 184; bench
  domain closure excludes 8, 170, 204; the panel's primary backgrounds differ
  between lanes by declared selection rule; r184 composition remains ambiguous
  without a parsimony prior; Rule-110 species closure remains capped-open with
  232 final-round unresolved/foreign outcomes and 210 Round-11 unresolved entries.
- **Next step:** use this unified classification/reconciliation table as the
  fixed reference for Stage-C adversarial replication (`closure-adv`,
  `spec-adv`) and for the Round-13 integration report, checking in particular
  the declared phase-sign and clock conventions, the 184 composition ambiguity,
  and the C1-vs-C4 divergence causes.
