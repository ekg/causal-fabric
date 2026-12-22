# Round-14 lane A3 `panel-org` — bounded organization classification across an ECA panel

Owner: `round14-panel-org`. Round: `14`.
Owned paths: `experiments/round14_panel_org/`, `tests/test_round14_panel_org.py`.

**Evidence type:** exact finite Boolean / integer enumeration and SHA-256 over
deterministic ASCII serializations; **no floating point**, no wall-clock or
unordered-iteration dependence.  Every classification below is bounded by the
declared caps in `core.CAPS` and never establishes an asymptotic, unbounded,
completeness, physical or biological claim.  Prior lanes' committed JSON files
are parsed as read-only data with SHA-256 provenance; **no sibling-lane code is
imported** (fresh stdlib implementation).

Reproduce from repository root:

```bash
python3 -m experiments.round14_panel_org.run_all
python3 -m pytest -q tests/test_round14_panel_org.py
```

`run_all` takes about 21 s and writes only this lane's `data/results.json` and
`manifest.json`.

Owned files:

- `experiments/round14_panel_org/core.py` — exact ECA ring/shift primitives,
  pure-shift background census and selection policy, bounded rigid-defect
  species scan and canonicalization, exact alignment extraction, template
  verification, declared algebraic defect-word closure, bounded pair-probe
  dynamic closure, operational maintenance tests and the explicit
  classification map.
- `experiments/round14_panel_org/run_all.py` — deterministic panel driver,
  structural lemmas, cap/gauge witnesses, counterexamples, prior-data
  comparison, checks/counts, `data/results.json` and `manifest.json` writer.
- `experiments/round14_panel_org/notes.md`, `claims.tsv`.
- `tests/test_round14_panel_org.py`.

---

## 1. Conventions, panel, declared caps

* **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* **Ring:** cell `i` is bit `i` of the integer row, cell `0` leftmost;
  `ring_step(x)[i] = f_R(x[i-1], x[i], x[i+1])` with indices mod `N`.
* **Shift:** `shift_s(w)[i] = w[(i-s) mod N]`; patterns move right for `s > 0`.
* **Background:** periodic word of minimal spatial period `p` with
  `F_R(B_0) = shift_s(B_0)`; temporal cycle words
  `B_t = shift_{s*t}(B_0)`, temporal period `L = p/gcd(p,s)`; report raw
  `shift_s` and signed `signed_shift = s` if `2s <= p` else `s-p`.
* **Defect:** `D_t = X_t XOR B_t` relative to the declared background phase.
* **Word convention:** `word_to_int` maps word character `i` to cell `i`
  (cell 0 leftmost); canonical background rotation is the lexicographically
  minimal word-string rotation, matching Round-11/12 word convention.

**Panel (13 rules):** `[110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102]`.
`30,45,22,90,60,102` are controls/negative controls; `170,204` are rigid affine
controls; `0,255` are trivial vacuity controls; `110` is the primary chaotic
ether; `54` the solitary-wave ether; `184` particle/hole traffic.

**Declared caps (`core.CAPS`, copied verbatim into `data/results.json["caps"]`):**

| block | caps |
|---|---|
| `background` | `p_max=14`, `backgrounds_scan_max=8`, order ascending `(p, canonical_word)`, pure-shift only |
| `species_scan` | `ring_width_min=128`, `seed_len_max=4`, `horizon=24`, `q_max=8`, `min_checks=6`, `span_max=14`, `t0_max=12` |
| `algebraic` | `word_len_max=4`, `elementary_len_max=2`, `max_rounds=4` |
| `dynamic_closure` | `ring_width_min=128`, `pair_separation=18`, `pair_horizon=24`, `pair_margin=20`, `q_max=8`, `min_checks=5`, `width_max=16`, `max_rounds=2`, `max_pairs_per_round=200` |
| `organization` | `ring_width_min=128`, `horizon=30`, `recovery_horizon=20`, `recruit_horizon=20`, `perturbation_radius=1`, `resource_distances=[2,3,4,5]`, `reproduction_horizon=30` |

**Background selection policy.** Enumerate **all** pure-shift background orbits
with minimal spatial period `p <= 14` by exact `F_R` cycle check; canonicalize
spatially and deduplicate; scan at most the first `8` orbits in ascending
`(p, canonical_word)` order; select the primary background maximizing
`(velocity_class_count, species_count, -p, lexicographically smaller canonical
word)`.  This recovers the Rule-110 `p=14` ether, the Rule-184 alternating
background, and the Rule-54 `p=8` pure-shift background; it deliberately omits
general temporal-cycle backgrounds (witnessed in §6) and uniform high-period
candidates for rigid controls `170/204`.

**Pure-shift census totals:** across the 13 panel rules `5,481` canonical
pure-shift orbits (`425,958` ring states enumerated), `21` orbits scanned,
`936` seeds tested, `162` seeds accepted, `28` final spatial species, and `868`
template verification checks with `0` failures.

---

## 2. Operational definitions (machine-readable summary in `results.json["definitions"]`)

### 2.1 Algebraic closure (species/reaction vocabulary, no spatial claim)

* **Elementary word:** a defect word `w` of length `1..2` (at least one `1`)
  that is **rule-active** for at least one background offset `a in 0..p-1`:
  one exact ring step from the phase-0 background with `w` flipped in at `a`
  produces a non-zero defect row relative to the exact next background row.
* **Declared algebraic operator:**
  `P_{n+1} = P_n U {a+b : a,b in P_n, len(a)+len(b) <= word_len_max}`
  (concatenation grammar over defect words; products exceeding the width cap
  are counted as `width_cap_escape_products` and not inserted).
* **Statuses:** `vacuous` (empty vocabulary), `fixed_point_at_width_cap`
  (`P_{n+1}=P_n` before `max_rounds`), `capped_round_limit` (round cap hit).
  A width-capped fixed point is **not** a global closure certificate (§5).

### 2.2 Spatial/dynamical realization

* **Rigid species:** a bounded ring seed scan over lengths `1..seed_len_max`,
  offsets `0..p-1` and all seed bit patterns; a trajectory is accepted when
  `D_{t+q} = shift_d(D_t)` holds for at least `min_checks` consecutive times
  with `q <= q_max`, defect span `<= span_max`, and prelude `t0 <= t0_max`.
  Canonical representative: `(rule, background sha, q, d, reduced velocity,
  shape cycle, anchor-step cycle, minimal periodic window width, readout)` with
  the temporal cycle rotated to its lexicographically minimal rotation; spatial
  translation and background rotation are quotiented out.  Default equivalence
  **does not** declare reflection (reflection is a declared gauge witness §6).
* **Alignment:** an exact placement `(species_phase, anchor_residue mod p)` is
  valid iff placing `shapes[phase]` at that residue on the phase-0 background
  evolves for the verification horizon exactly as the canonical cycle.
* **Template verification:** each discovered species is replayed from its first
  valid alignment on the declared ring for 30 steps; `868` checks, `0`
  failures; `0` species have zero valid alignments.

### 2.3 Dynamic closure (bounded pair probes)

Ordered species pairs with strictly different lab velocities
(`d_a/q_a > d_b/q_b`); one declared alignment per species and separation `18`
on ring width multiple of `p`; simulate `pair_horizon=24` and classify:
`annihilation` (empty final defect row), `non_colliding` (multiple separated
clusters each matching a known species), `resolved_known` (tail rigid cycle
canonicalizes to a known species), `emergent_resolved` (new canonical species),
`foreign` (persistent product exceeds `q`/`width` caps), `unresolved`
(no resolved rigid outcome within caps).  `max_rounds=2`; no new species and no
foreign at a round is a round fixed point; modalities are
`degenerate_empty_domain`, `strong_closure`, `weak_closure_unresolved`,
`non_closure_foreign`, `capped_open`.

### 2.4 Organizational maintenance tests (operational, Stage-A caps)

The organization witness is the set of realized species on the primary
background; a deterministic primary species (smallest width, then `q`, then
`id`) is used for probes:

1. **Persistence:** exact template replay for `horizon=30`.
2. **Perturbation/recovery:** flip each single cell in the primary support hull
   plus radius `1`; recover iff some row within `recovery_horizon=20` matches
   the primary species at a valid alignment.
3. **Deletion/repair:** flip each occupied defect cell back to the background;
   same recovery criterion.
4. **Resource recruitment:** inject an exogenous single-cell defect at declared
   distances `[2,3,4,5]` left and right; recruited iff the final row matches the
   primary species exactly (resource consumed, organization maintained).
5. **Reproduction/duplication:** count disjoint copies of the primary support
   shape in every defect row up to `reproduction_horizon=30`; `max_copies >= 2`
   passes duplication.  **Heritable variation is explicitly not tested** in this
   lane (Stage-B lane B2 scope).

Category precedence (`core.classify_rule_record`):

1. `vacuous`: algebraic elementary vocabulary empty **and** zero spatial species.
2. `algebraic_only`: algebraic vocabulary non-empty but zero spatial species.
3. `organizationally_self_maintaining_candidate`: spatial species exist, no
   foreign/unresolved/capped-open dynamic outcome, and **all five** declared
   maintenance criteria pass.
4. `unresolved_non_closure`: spatial species exist and dynamic closure has
   unresolved/foreign/capped-open outcomes, or algebraic closure hit the round cap.
5. `dynamically_closed_no_maintenance`: spatial species exist and dynamic
   closure is strong/weak/degenerate without foreign/unresolved products, but
   the maintenance criteria fail.

---

## 3. Exact panel summary table (`data/results.json["panel_results"]`)

| rule | role | primary background `(p,L,s,signed,word)` | spatial species | algebraic final | dynamic modality (outcomes) | maintenance criteria | category |
|---:|---|---|---:|---:|---|---|---|
| 110 | primary chaotic ether | `(14,7,10,-4,00010011011111)` | 2 | 17 | `weak_closure_unresolved` (1 unresolved / 1 pair) | persistence only | `unresolved_non_closure` |
| 54 | solitary-wave ether | `(8,8,5,-3,00010111)` | 4 | 17 | `degenerate_empty_domain` (0 pairs) | persistence only | `dynamically_closed_no_maintenance` |
| 184 | particle/hole traffic | `(2,2,1,1,01)` | 6 | 17 | `strong_closure` (5 annihilation, 4 resolved_known) | persistence only | `dynamically_closed_no_maintenance` |
| 30 | chaotic control | `(1,1,0,0,0)` | 0 | 17 | `degenerate_empty_domain` | none | `algebraic_only` |
| 45 | chaotic control | `(3,1,0,0,001)` | 0 | 17 | `degenerate_empty_domain` | none | `algebraic_only` |
| 22 | chaotic control | `(1,1,0,0,0)` | 0 | 17 | `degenerate_empty_domain` | none | `algebraic_only` |
| 90 | additive spreading control | `(1,1,0,0,0)` | 0 | 17 | `degenerate_empty_domain` | none | `algebraic_only` |
| 0 | trivial zero control | `(1,1,0,0,0)` | 0 | 0 | `degenerate_empty_domain` | none | `vacuous` |
| 255 | trivial one control | `(1,1,0,0,1)` | 0 | 0 | `degenerate_empty_domain` | none | `vacuous` |
| 170 | primitive shift control | `(1,1,0,0,0)` | 8 | 17 | `degenerate_empty_domain` | persistence only | `dynamically_closed_no_maintenance` |
| 204 | primitive identity control | `(1,1,0,0,0)` | 8 | 17 | `degenerate_empty_domain` | persistence only | `dynamically_closed_no_maintenance` |
| 60 | additive spreading control | `(1,1,0,0,0)` | 0 | 17 | `degenerate_empty_domain` | none | `algebraic_only` |
| 102 | additive spreading control | `(1,1,0,0,0)` | 0 | 17 | `degenerate_empty_domain` | none | `algebraic_only` |

Category counts: `vacuous: 2` (`0,255`), `algebraic_only: 6`
(`30,45,22,90,60,102`), `dynamically_closed_no_maintenance: 4`
(`54,184,170,204`), `unresolved_non_closure: 1` (`110`),
`organizationally_self_maintaining_candidate: 0`.

Maintenance totals: `22` perturbation trials, `10` deletion trials, `40`
resource-recruitment trials, `5` summed maximum duplicate copies; **no panel
rule passes all five declared candidate criteria** within caps.

---

## 4. Structural lemmas (exact proofs/bounded scope)

### L1 — Rule 0 and Rule 255 exhaustive vacuity (`proved` over declared caps)

* `F_0(l,c,h) = 0` for every local input, so `ring_step(x,0,n) = 0` for every
  `x` and every ring width.  Its only pure-shift background is the all-zero
  fixed point: for any configuration with a defect, one step removes the
  defect (the next row is the exact next background row), so no persistent
  localized species and no rule-active defect word exists.
* `F_255(l,c,h) = 1` for every local input, so `ring_step(x,255,n) = 2^n-1` for
  every `x`; the only pure-shift background is the all-one fixed point and
  every defect is filled in one step.
* Exact exhaustive checks over all ring states for widths `1..8`: `510` checks
  per rule (`1,020` total), `0` failures.  Our bounded scans confirm `0` spatial
  species, `0` active algebraic words, and category `vacuous`.
* Bounded scope: the one-step collapses are proved for all ring widths; the
  classification is also checked only within the declared background/species/
  algebraic caps (it agrees with the unbounded one-step argument).

### L2 — Algebraic grammar insensitivity across nontrivial panel rules (`proved` for the declared grammar)

* For all `10` nontrivial panel rules (`110,54,184,30,45,22,90,170,204,60,102`)
  the declared elementary set contains exactly the `4` words of length `1..2`
  with at least one `1` (`1`, `01`, `10`, `11`; exact list in
  `data/results.json`), and the width-capped closure reaches the same `17`-word
  fixed point in `1` round with width-cap escape products (`4`-letter and
  longer products, counted exactly).  Rules `0,255` have `0` elementary words.
* Consequence: the declared syntactic algebraic closure **alone** does not
  determine the spatial or organizational category (see CE9 and claim 14);
  the separation comes from spatial realization and dynamics.  This is a
  property of the declared concatenation grammar, not a claim about all
  algebraic closure notions.

### L3 — Affine rules and structural identities (`proved`/exhaustive)

* Exact affine detection over all `8` local inputs: affine rules
  `{0,60,90,102,170,204,255}`; nonlinear rules `{110,54,184,30,45,22}`.
* Superposition identity `F_R(x XOR y XOR b) = F_R(x) XOR F_R(y) XOR F_R(b)`
  on all `4`-cell ring triples: `28,672` checks, `0` failures for affine rules;
  explicit first witness triple recorded for every nonlinear rule.
* Exact identities on all ring states widths `1..8` (`510` checks each, `0`
  failures): `F_170(x) = shift_{-1}(x)`; `F_204(x) = x`;
  `F_90(x) = shift_{-1}(x) XOR shift_{+1}(x)`.  Consequently Rule 170 has
  only `q=1,d=-1` species (one velocity class), Rule 204 only `q=1,d=0`
  species (one velocity class), and Rule 90 expands single defects in a light
  cone so no rigid localized species appears within caps.  Affine status does
  not determine the category: `90,60,102` are `algebraic_only`, `170,204` are
  `dynamically_closed_no_maintenance`, `0,255` are `vacuous`.

### L4 — Rule 184 particle/hole structural lemma (`proved`/exhaustive + bounded scan)

* `bit_count(F_184(x)) = bit_count(x)` on all ring states widths `1..8`
  (`510` checks, `0` failures); signed background charge relative to the
  alternating `01` background conserved on widths `2,4,6`, horizon `4`
  (`336` checks, `0` failures).
* Bounded scan on `01` discovers `6` exact species: `2` primitive width-1
  movers (`q=1,d=±1`) and `4` decomposable width-3 composites (`q=1,d=±1`);
  dynamic pair closure gives `strong_closure` with `5` annihilation and `4`
  resolved-known outcomes; classification `dynamically_closed_no_maintenance`.
* Maintenance: persistence verified, but `0/3` single-cell perturbation
  recoveries, `0/1` deletion repairs, `0/8` resource recruitments, max `1`
  duplicate copy; all candidate criteria except persistence fail.  Prior
  Round-12 parameter multiset matches exactly (`6/6`: `(q,d,width)`).

### L5 — Rule 110 ether, prior relation and maintenance failure (`proved` within caps)

* Primary ether `00010011011111` (`p=14,L=7,shift_s=10,signed=-4`) recovered
  from the rule alone; `2` exact species with parameters `(q=3,d=2,width=7)`
  and `(q=7,d=0,width=14)`, matching the Round-12 primary parameter multiset
  exactly (`2/2`).
* The declared approaching domain has one probed pair (our single-alignment
  probe) and it is `unresolved` -> `weak_closure_unresolved`; classification
  `unresolved_non_closure`.  This is qualitatively the bounded counterpart of
  Round-11's `210/544` unresolved Rule-110 collision entries and Round-12's
  `21` unresolved approaching keys with `weak_closure` (prior JSON parsed as
  data; exact rows in `prior_comparison`).
* Maintenance: persistence verified (`31` checks, `0` failures); `0/9`
  perturbation recoveries, `0/5` deletion repairs, `0/8` resource recruitments,
  max `1` duplicate copy.  A realized glider is **not** an organizationally
  self-maintaining candidate under these operational criteria.

### L6 — Rule 54 pure-shift vs general-cycle relation and reflection (`proved` within caps)

* On the declared pure-shift primary `00010111` (`p=8,L=8,s=5,signed=-3`):
  `4` spatial species (widths `2,6,10,14`, all `q=1,d=+1`), one velocity class
  -> `degenerate_empty_domain`, classification
  `dynamically_closed_no_maintenance`.
* On the explicit general temporal cycle `0001 -> 1011 -> 0100 -> 1110`
  (`p=4,L=4`, not pure-shift): `5` exact species with parameter multiset
  `{(1,-1,2),(1,-1,6),(1,1,2),(1,1,6),(4,0,4)}` matching Round-12 Rule-54
  primary parameters exactly (`5/5`); dynamic closure probes `8` ordered
  approaching pairs: `2` annihilation, `2` resolved_known, `4` unresolved,
  `weak_closure_unresolved` -> `unresolved_non_closure`.
* Reflection: Rule 54 is reflection-symmetric (`reflected_rule(54)=54`; Rule
  110 reflects to `124 != 110`, so reflection is not declared for Rule 110).
  On the `0001` cycle the `5` species merge to `3` reflection classes (two
  mirror pairs merged) if reflection is declared.  Default equivalence keeps
  reflection off to preserve directional kinematics.

---

## 5. Cap/background/equivalence witnesses (`data/results.json["cap_and_gauge_witnesses"]`)

1. **`rule110_q_max_4`:** lowering scan `q_max` `8 -> 4` keeps only the
   `q=3,d=2,width=7` moving species, excludes the `q=7` stationary species,
   empties the approaching domain, and flips the category
   `unresolved_non_closure -> dynamically_closed_no_maintenance`.
2. **`rule110_background_zero`:** on the uniform `0` background the same scan
   finds `0` species and category `algebraic_only` (algebraic vocabulary still
   `17` words); on the `p=14` ether it is `unresolved_non_closure`.
3. **`rule54_background_family_general_cycle`:** pure-shift primary
   (`4` species, degenerate closed) vs general cycle `0001` (`5` species,
   `weak_closure_unresolved`) flips the category
   `dynamically_closed_no_maintenance -> unresolved_non_closure`.
4. **`rule54_general_cycle_seed_len_max_2`:** lowering seed length `4 -> 2` on
   the `0001` cycle leaves `2` species and `strong_closure` -> category
   `dynamically_closed_no_maintenance` (verdict flips); `seed_len_max=3` gives
   `3` species with `2` unresolved -> `unresolved_non_closure` (species-cap
   witness).
5. **`rule54_reflection_equivalence_general_cycle`:** `5` species -> `3`
   reflection classes; merged pairs
   `{R54-1d2bd34a71b0, R54-4617893c65f6}` and
   `{R54-c0bd2f83d360, R54-d6e90ea6763e}` (exact IDs in results).
6. **`rule54_pure_shift_seed_len_max_2`:** species count drops `4 -> 1` under
   the pure-shift primary while the category stays
   `dynamically_closed_no_maintenance` (species-cap witness, no verdict flip).
7. **Algebraic width-cap truncation:** all `10` nontrivial rules have
   `width_cap_escape_products_total > 0`; their algebraic fixed point is
   relative to `word_len_max=4`, not a global closure certificate.

---

## 6. Counterexamples separating closure kinds (`data/results.json["counterexamples"]`)

* **CE1 (`30`):** algebraic vocabulary non-empty (`4` elementary active words,
  `17`-word width-capped fixed point) but `0` spatially realized species ->
  `algebraic_only`.
* **CE2 (`110`):** two exact localized species realized and template-verified,
  yet all maintenance criteria except persistence fail -> dynamical
  realization without organizational self-maintenance.
* **CE3 (`184`):** strongly closed realized particle/hole vocabulary (`9/9`
  pair outcomes resolved) but `0` perturbation recoveries / recruitments ->
  persistence without repair/recruitment.
* **CE4:** Rule 110 background gauge: `algebraic_only` on background `0` vs
  `unresolved_non_closure` on ether.
* **CE5:** Rule 54 background-family gauge: pure-shift degenerate closed vs
  general-cycle `2 ann / 2 resolved / 4 unresolved`.
* **CE6:** Rule 54 reflection gauge: `5` species -> `3` reflection classes.
* **CE7:** Rule 110 `q_max` cap: verdict flip (see §5).
* **CE8:** algebraic width-cap truncation: all nontrivial algebraic fixed
  points are cap-relative.
* **CE9:** affine status does not determine the category; nonlinear rules also
  split across three categories.

---

## 7. Prior committed data parsed as read-only evidence (hashes in results)

| key | path | sha256 | bytes |
|---|---|---|---:|
| `round12_panel_closure` | `experiments/round12_panel_closure/data/results.json` | `bb5753fb985794c154404104efd3227b8aa0977666ec1d0c5cf2e293acd009f6` | 436,586 |
| `round12_closure_model` | `experiments/round12_closure_model/data/results.json` | `69961d93000549f50bb2910dc4fc14e50f2df69bd497e66e4dec90de9b6888bb` | 74,303 |
| `round13_closure_chemistry` | `experiments/round13_closure_chemistry/data/results.json` | `9a68b88c09d4c6becc900b27fac5b82084e9367d31af1807f2f8d8e35183376c` | 2,137,043 |
| `round11_rule110_catalog` | `experiments/round11_rule110_catalog/data/results.json` | `703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891` | 233,379 |
| `round11_collisions` | `experiments/round11_collisions/data/results.json` | `4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf` | 2,709,104 |

Exact prior comparison (`results.json["prior_comparison"]`): 13 row joins with
Round-12 panel closure verdicts/outcome counts and Round-13 closure-chemistry
classes; species-parameter multiset matches for Rules `110` (`2/2`), `184`
(`6/6`) and Rule `54` general-cycle (`5/5`).  Differences from prior lanes are
declared convention differences, not contradictions:

* Our panel primary background policy is **pure-shift only**; Round-12 used
  general temporal-cycle backgrounds, so Rules `45,22` get different
  backgrounds (`0` species here vs bounded discoveries in Round-12); Rules
  `110,184` match prior background word/period/shift exactly.  Rule `54`
  pure-shift primary `00010111` matches Round-13's selected pure-shift
  background, while the `0001` cycle is reported as an explicit gauge witness.
* Our dynamic closure probes one declared alignment per approaching pair, not
  all phase/alignment pairs; prior Round-12/13 counts use wider domains.
* Round-13 reported Rules `30,45,22,90,0,255` as vacuous (zero elementary
  species); here `0,255` are `vacuous` and `30,45,22,90,60,102` are
  `algebraic_only` because our declared algebraic grammar is a separate
  syntactic layer that is non-empty even when spatial realization is empty.

---

## 8. Exact checks summary (`results.json["checks_summary"]`) and counts

* `fast_ring_step` vs naive ring update over panel rules, widths `1..5`:
  `806` checks, `0` failures; shift convention check passes.
* Template verification: `868` checks, `0` failures; `0` species with zero
  valid alignments; `0` patch-consistency failures.
* Trivial vacuity Rule 0/255: `1,020` checks, `0` failures.
* Affine superposition (`n=4`): `28,672` checks, `0` failures.
* Exact identities (widths `1..8`): Rule 170 shift, Rule 204 identity, Rule 90
  left-XOR-right, Rule 184 particle number: `510` checks each, `0` failures;
  Rule 184 signed charge: `336` checks, `0` failures.
* Census/scan totals: `5,481` pure-shift orbits, `425,958` ring states,
  `936` seeds tested, `162` accepted, `28` final spatial species, `10` dynamic
  pair probes (`1` unresolved, `0` foreign), `9` counterexamples, `13` prior
  comparison rows.

---

## 9. Limitations and next step

* Bounded caps only: no asymptotic, completeness, unbounded-hierarchy, or
  universal organizational claim.  Every category and witness is relative to
  the declared panel, pure-shift background policy, caps and equivalence
  relation; cap/background/reflection witnesses explicitly flip verdicts.
* The algebraic closure is a declared syntactic concatenation grammar over
  local rule-active defect words; it is rule-insensitive across the nontrivial
  panel and is not a chemical or physical reaction prediction.
* Dynamic closure probes only one declared alignment per approaching pair; it
  is a conservative bounded probe, not an exhaustive alignment table.
* Maintenance tests use one deterministic primary species per organization and
  single-cell perturbation/resource caps; heritable variation is explicitly
  not tested (Stage-B lane B2 scope).  No panel rule meets all candidate
  criteria within caps; the empty candidate set is a bounded negative result.
* No biological-agency, actual-life, physical-constant or completed-theory
  claim is made.

**Next step (Stage B/C):** use this panel table and the nine counterexamples as
the regression fixture for perturbation/repair/recruitment (B1),
reproduction/heredity (B2), sustained-organization (B3), cybernetic criteria
(B4) and adversarial replication (C1/C2).  In particular, test whether Rule-54
general-cycle and Rule-110 ether organizations gain any declared repair or
recruitment capability under larger caps, extend maintenance probes to multiple
species/alignments and heritable variation, and re-audit the pure-shift-only
background policy against a declared general-cycle family.
