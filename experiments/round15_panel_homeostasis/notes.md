# Round-15 lane A3 `panel-homeostasis` — ECA panel homeostasis classification and controls

Owner: `round15-panel-homeostasis`. Round: `15`.
Owned paths: `experiments/round15_panel_homeostasis/`, `tests/test_round15_panel_homeostasis.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round15_panel_homeostasis.run_all   # ~25 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round15_panel_homeostasis.py
```

**Evidence type:** exact finite Boolean / integer / finite-set enumeration and
SHA-256 over deterministic ASCII. No floating point, no random sampling, no
wall-clock or unordered-iteration dependence, and no sibling-lane imports.
Prior committed JSON files are parsed only as read-only provenance with
SHA-256 recorded in `data/results.json["prior_provenance"]`. Every scan is
bounded by the declared caps in `core.CAPS` and never establishes
asymptotic, unbounded, completeness, biological-agency or physical claims.
Labels: **proved** = exact finite enumeration / algebraic identity under the
declared scope; **independently reproduced** = fresh comparison to committed
prior values; **refuted** = exact finite witness against a declared claim.
"Organization", "homeostasis", "repair", "uptake", "regulation", "persistent"
and "endogenous" are operational terms under the declared finite definitions
and caps. No biological-agency, actual-life, physical-thermostat/hardware,
physical-constant, completed-theory-of-regulation, or absolute "first
thermostat in the universe" claim is made.

---

## 1. Declared panel, backgrounds and caps

**Panel (15 rules):** `110, 54, 184, 30, 45, 22, 90, 0, 255` (required
minimum) plus controls `170, 204, 60, 102, 232, 8`.
`110` chaotic ether, `54` solitary-wave ether, `184` particle/hole traffic,
`30/45/22` chaotic controls, `90/60/102` additive spreading controls,
`0/255` trivial collapse controls, `170` primitive shift, `204` primitive
identity, `232` majority repair control, `8` nonlinear nilpotent control.

**Canonical conventions.**

* ECA rule `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* Ring: cell `i` is bit `i`, cell `0` leftmost; ring neighbours `i-1, i+1 mod N`.
* Shift: `shift_int(x,s,n)[i] = x[(i-s) mod n]` (patterns move right for `s>0`).
* Pure-shift background: minimal spatial period `p`, exact `F_R(B_0) =
  shift_s(B_0)`, temporal cycle `B_t = shift_{s*t}(B_0)`, temporal period
  `L = p/gcd(p,s)`; report raw `shift_s` and `signed_shift = s` if `2s <= p`
  else `s-p`.
* General temporal-cycle background (declared separately for Rule 54):
  `1000 -> 1101 -> 0010 -> 0111`, `p=4`, `L=4`, `pure_shift=false`, raw/signed
  `s = null` (`F_54(1000)=1101` is not a spatial rotation of `1000`).
* Defect readout: `D_t = X_t XOR B_t` relative to the declared background
  phase. Components are maximal cyclic contiguous defect runs.
* Target class of a construct: the cycle of canonical defect support shapes
  modulo spatial translation and cycle phase (reflection **not** declared by
  default). Target membership is verified with an exact `lookahead = 2` shape
  and anchor-step continuation check.
* Gauge: spatial translation and temporal origin/cycle phase are quotiented;
  reflection is kept as an explicit gauge witness only.

**Declared caps (`core.CAPS`, copied verbatim into `results.json["caps"]`).**

| block | caps |
|---|---|
| `background` | `p_max=14`, `backgrounds_scan_max=8`, ascending `(p, canonical_word)`, pure-shift only |
| `species_scan` | `ring_width_min=128`, `seed_len_max=4`, `horizon=24`, `q_max=8`, `min_checks=6`, `span_max=14`, `t0_max=12` |
| `organization` | `ring_width_min=128`, `horizon=30`, `match_lookahead=2`, `recovery_horizon=40`, `injection_horizon=40`, `max_phases_tested=4`, `resource_gaps=[2,3]`, `resource_sides=["right","left"]`, `excess_block_len=3`, `delocalized_span_cap=28`, `external_restoration_gap=2`, `fluctuation_rounds=3`, `fluctuation_stride=8`, `fluctuation_gap=2`, `fluctuation_separation=4` |
| `general_cycle_rule54` | `ring_width=80`, words `1000/1101/0010/0111`, `p=4`, `L=4`, `safe_anchor_margin=8`, `catalog_order_max=12`, `cycle_detection_cap=6000`, `max_growth_order=8`, `overgrowth_extra_resources=2` |

**Pure-shift background selection policy.** Enumerate all pure-shift orbits
with minimal spatial period `p <= 14` by exact `F_R` cycle check;
canonicalize spatially and deduplicate; scan at most the first `8` orbits in
ascending `(p, canonical_word)` order; select the primary background
maximising `(velocity_class_count, species_count, -p, lexicographically
smaller canonical word)` (same policy as Round-14 panel-org). The declared
Rule-54 general temporal cycle is evaluated separately and never silently
mixed into the pure-shift primary choice.

**Census totals (exact):** `491,490` ring states enumerated across the 15
rules, `5,660` pure-shift orbits, `79` orbits scanned, `1,118` seeds tested,
`318` seeds accepted, `41` final spatial species, `42` panel constructs
(41 species + 1 included background point for Rule 110), plus the separately
declared Rule-54 general-cycle `A4` construct.

---

## 2. Operational homeostasis criteria and category logic

For each construct (localized rigid species or the empty-defect background
point) we evaluate:

* `persistent` — exact target-class membership at every time `0..30` (all
  checks pass).
* `autonomous_restoration` — a declared intrinsic damage `do()` (flip/delete
  defect cells inside the target hull; no external injection or actuator)
  returns to the target class within `recovery_horizon=40`.
* `state_conditioned_uptake` — the same declared external resource injection
  (single-cell defect at a fixed relative gap) yields both target-preserving
  refusal and non-target outcomes across the tested internal phases.
* `overgrowth_resistance` — a declared excess supply (contiguous 3-cell defect
  block, or two simultaneous safe M/P resources for Rule-54 `A_n`) is
  refused/absorbed so every tested phase remains in the target class.
* `fluctuation_persistence` — every round of a deterministic sustained
  disturbance schedule (single-cell flips at separated cells, `rounds=3`,
  `stride=8`, no corrective actuator) returns to the target class within its
  window.

`classify_construct` (`core.py`) is an exact deterministic decision:

1. `endogenous_homeostatic_candidate` iff all five criteria hold.
2. else if not `persistent`: `unresolved/non_closure` when cap-unresolved
   outcomes occurred, otherwise `non_regulating`.
3. else if `external_restoration_witness` or `external_growth_witness`:
   `externally_controlled_only`.
4. else if cap-unresolved outcomes occurred: `unresolved/non_closure`.
5. else `persistent_only`.

Rules `0, 255, 8` have a structural collapse override to `non_regulating`
(exhaustive vacuity/nilpotence lemmas, §4). Rule-level aggregation takes the
highest category under `endogenous (4) > externally_controlled (3) >
unresolved/non_closure (2) > persistent_only (1) > non_regulating (0)`.

**Intervention semantics (kept separate).** Intrinsic damage is a `do()` on
internal cells with no external schedule. External resource injection places a
defect cell/pair or Rule-54 `M/P` from an outside script; this is externally
imposed forcing, not an internal actuator. Background/readout changes are
declared gauges. No hidden global program or lattice stepping outside the rule
is used.

**Synthetic category-logic checks** (`results.json["category_logic_synthetic_examples"]`,
`17` cases): all five category labels, vacuous override, category priority,
and four near-miss negative controls where exactly one necessary criterion is
removed (each blocks `endogenous_homeostatic_candidate`). All `17/17` pass.

---

## 3. Exact panel summary table (`data/results.json["panel_results"]`)

| rule | role | primary background `(kind,p,L,s,signed,word)` | species | included constructs | bg-point raw/included | category | cap-unresolved |
|---:|---|---|---:|---:|---:|---|---:|
| 110 | primary chaotic ether | `(pure_shift,14,7,10,-4,00010011011111)` | 2 | 2+1 | true/true | `unresolved/non_closure` | 56 |
| 54 | solitary-wave ether | `(pure_shift,8,8,5,-3,00010111)` | 4 | 4 | false/false | `persistent_only` | 0 |
| 184 | particle/hole traffic | `(pure_shift,2,2,1,1,01)` | 6 | 6 | false/false | `persistent_only` | 0 |
| 30 | chaotic control | `(pure_shift,1,1,0,0,0)` | 0 | 0 | false/false | `non_regulating` | 0 |
| 45 | chaotic control | `(pure_shift,3,1,0,0,001)` | 0 | 0 | false/false | `non_regulating` | 0 |
| 22 | chaotic control | `(pure_shift,1,1,0,0,0)` | 0 | 0 | false/false | `non_regulating` | 0 |
| 90 | additive spreading control | `(pure_shift,1,1,0,0,0)` | 0 | 0 | false/false | `non_regulating` | 0 |
| 0 | trivial zero vacuous | `(pure_shift,1,1,0,0,0)` | 0 | 0 | true/false (collapse override) | `non_regulating` | 0 |
| 255 | trivial one vacuous | `(pure_shift,1,1,0,1,1)` | 0 | 0 | true/false (collapse override) | `non_regulating` | 0 |
| 170 | primitive shift | `(pure_shift,1,1,0,0,0)` | 8 | 8 | false/false | `persistent_only` | 0 |
| 204 | primitive identity | `(pure_shift,1,1,0,0,0)` | 8 | 8 | false/false | `persistent_only` | 0 |
| 60 | additive spreading control | `(pure_shift,1,1,0,0,0)` | 0 | 0 | false/false | `non_regulating` | 0 |
| 102 | additive spreading control | `(pure_shift,1,1,0,0,0)` | 0 | 0 | false/false | `non_regulating` | 0 |
| 232 | majority repair control | `(pure_shift,6,1,0,0,000011)` | 13 | 13 | false/false | `persistent_only` | 0 |
| 8 | nonlinear control | `(pure_shift,1,1,0,0,0)` | 0 | 0 | true/false (nilpotent override) | `non_regulating` | 0 |

**Panel rule category counts (15 primary pure-shift rules):**
`non_regulating: 9` (`30,45,22,90,0,255,60,102,8`),
`persistent_only: 5` (`54,184,170,204,232`),
`unresolved/non_closure: 1` (`110`),
`externally_controlled_only: 0`,
`endogenous_homeostatic_candidate: 0`.

**Construct category counts including the separately declared Rule-54
general-cycle `A4`:** `persistent_only: 39`, `unresolved/non_closure: 3`,
`externally_controlled_only: 1` (`A4`), `endogenous_homeostatic_candidate: 0`.

**Honest bounded negative:** `0` endogenous homeostatic candidates on the
declared pure-shift ECA panel and `0` across the declared general-cycle
constructs evaluated. The single declared general-cycle organization (`A4`) is
`externally_controlled_only`, not endogenous. This is a bounded finite result
under the declared definitions/caps, not a universal impossibility theorem.

---

## 4. Structural lemmas and obstructions (exact proofs / bounded scope)

### L1 — Rules 0/255 vacuity and Rule 8 nilpotence (`proved`)

* `F_0(l,c,h)=0` and `F_255(l,c,h)=1` for all inputs. On the unique uniform
  fixed-point background any defect vanishes in one step; no nonzero defect
  orbit, internal-state variety or regulation exists. Exhaustive ring states
  widths `1..8`: `510` checks per rule (`1,020` total), `0` failures.
* Rule 8: `f_8(l,c,h) = (1-l)*c*h`; output 1 requires local pattern `0,1,1`.
  Then `F_8(x)_i=1` and `F_8(x)_{i+1}=1` would require `x_i=1` and `x_i=0`,
  contradiction; hence `F_8(x)` has no adjacent 1s and `F_8(F_8(x))=0` for
  every ring width. Exhaustive check widths `1..8`: `510` checks, `0`
  failures; adjacency checks `510`, `0` failures. Background-point absorption
  is trivial collapse, so Rules `0,255,8` get the structural `non_regulating`
  override.

### L2 — Rule 184 conservation obstruction (`proved`)

Exact local identity `f_184(l,c,h) = l*(1-c) + c*h` (disjoint integer terms;
`8/8` local checks). Summing around any ring:
`sum_i f_184 = sum_i x_{i-1}(1-x_i) + sum_i x_i x_{i+1}
= sum_i x_i(1-x_{i+1}) + sum_i x_i x_{i+1} = sum_i x_i`.
Hence the number of 1-cells is **exactly invariant for every ring width and
state**. Exhaustive ring states widths `1..8`: `510` checks, `0` failures.
Any damage `do()` that flips a defect cell changes popcount, while a declared
target translate has the undamaged popcount, so exact target restoration is
impossible; likewise an excess-defect supply changes popcount and cannot be
removed/refused back. Rule 184 therefore cannot satisfy autonomous damage
restoration or overgrowth resistance by any CA trajectory, independent of
caps. Panel category: `persistent_only` (6 species; `0` restoration/refusal).

### L3 — Rule 90 linear spreading (`proved` identity / bounded check)

Affine representation `F_90(x) = shift_{-1}(x) XOR shift_{+1}(x)` (no constant
or centre term). Exhaustive ring states widths `1..8`: `510` checks, `0`
failures. On the zero-padded open line (width `160`, seed cell `80`), the GF(2)
polynomial `(z^{-1}+z)^t` gives support size `2^{popcount_2(t)}` and span
`2t+1` by Lucas' theorem; `33` exact checks `t=0..32`, `0` failures (examples:
`t=0: (1,1)`, `t=1: (2,3)`, `t=2: (2,5)`, `t=4: (2,9)`, `t=8: (2,17)`,
`t=16: (2,33)`, `t=32: (2,65)`). No localized persistent species appears in
the declared caps; category `non_regulating`.

### L4 — Rules 170/204 rigid identities (`proved`)

`F_170(x) = shift_{-1}(x)` and `F_204(x) = x` exactly on all ring states
widths `1..8` (`510` checks each, `0` failures). Defects are only rigidly
translated or fixed; no creation, deletion, restoration, refusal or overgrowth
regulation is possible. Discovered species: Rule 170 `8` species all `q=1,
d=-1`; Rule 204 `8` species all `q=1, d=0`. Both `persistent_only`.

### L5 — Rule 54 pure-shift vs general-cycle organization

* Pure-shift primary `00010111` (`p=8,L=8,s=5,signed=-3`): `4` species
  (`q=1,d=+1`, widths `2,6,10,14`), all constructs `persistent_only`
  (`0` cap-unresolved; no state-conditioned uptake, overgrowth or fluctuation
  recovery within caps).
* Declared general temporal 4-cycle `1000 -> 1101 -> 0010 -> 0111` (`p=4,
  L=4`, pure-shift `s=null`): exact `A_2..A_12` catalog reproduced
  independently from Round-14 `competitive-hunt` (`73` comparison checks, `0`
  failures), including the `A4` witness: period `4`, component counts
  `[4,4,4,4]`, defect counts `[4,5,4,5]`,
  `cycle_rows_sha256 = ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47`,
  `cycle_key_sha256 = c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9`.
  Direct persistence `31/31` checks, `0` failures.
  * Growth `A_n + safe M/P -> A_{n+1}` for `n=2..11`: **`255/255`** exact
    trials succeed, `0` failures.
  * Component damage at `A4` phase 0: all four single-component deletions
    evolve autonomously to `A3` (`4/4`); external safe `M` or `P` injection
    restores exact `A4` in **`118/118`** safe trials (`0` failures).
  * Overgrowth: two simultaneous safe `M` resources and two safe `P`
    resources both grow `A4 -> A6` (period `4`); one `M` + one `P` yields
    `A4`. Overgrowth resistance **fails**.
  * State-conditioned uptake restricted to safe anchors: every externally
    computed safe anchor is accepted to `A5` at every one of the four
    internal phases (`14/14`,`14/14`,`15/14`,`14/14` M; `15/15`,`14/14`,
    `14/14`,`14/14` P), so safe-anchor uptake is unconditional
    (`state_conditioned_uptake=false`). Phase-dependent outcomes occur only
    at unsafe placements (e.g. anchor `m=2`, M: phase 0 `A3`, phase 1
    `OTHER`, phase 2 `OTHER`, phase 3 `OTHER`), which an external schedule
    avoids by construction.
  * Sustained single-cell disturbance schedule (flips at cells `[0,2,4]`,
    rounds windows `[0,7],[8,15],[16,23]`): `0/3` rounds recover
    (`fluctuation_persistence=false`).
  * `A4` construct category: **`externally_controlled_only`** — persistence
    plus external resource restoration/growth witnesses, no autonomous
    restoration, no overgrowth resistance, no fluctuation persistence, no
    safe-anchor internal-state-conditioned uptake.
* Background-family witness: pure-shift `persistent_only` vs general-cycle
  `externally_controlled_only` flips category.

### L6 — Rule 110 ether, gliders and bounded non-closure

Primary ether `00010011011111` (`p=14,L=7,s=10,signed=-4`) recovers two
species with parameters `(q=3,d=2,width=7)` and `(q=7,d=0,width=14)`
(matching Round-12/14 parameter multisets). Homeostatic evaluations produce
cap-unresolved outcomes (`16` and `4` for the two species; `36` for the
ether background point), and the declared two-species interface probe
(placed at anchors `70` and `120` on ring `140`, horizon `60`) is
`unresolved_or_spreading` (`found_rigid_cycle=null`, max defect span `97`,
`initial_row_sha256=4af2a073788ffbb03b150a60e113f0ac31319bc51423a8e2211c17ccdd144c1f`).
Panel category `unresolved/non_closure`. On background `0` (or background
scan cap `1`, which selects `0`) the same rule yields `0` species and
category `non_regulating` — a real background/cap category flip.

### L7 — Rule 232 majority repair vs overgrowth (`proved` bounded)

On uniform background `0` and `1` (pure-shift `p=1`): every isolated
single-cell defect repairs in one step (`autonomous_restoration=true`);
separated single-cell flips in the stated fluctuation schedule recover
(`3/3` rounds, first recovery `t=1`, `9`, `17`); a 3-cell excess defect block
is stable (`other_localized_cycle`), so `overgrowth_resistance=false`;
injection of single cells is absorbed (`target`) with no state-conditioned
variation (`state_conditioned_uptake=false`). Category `persistent_only`.
On the primary pure-shift background `000011` (`p=6`), all `13` species are
`persistent_only`.

---

## 5. Cap / background / readout / reflection / gauge witnesses

`data/results.json["cap_background_readout_reflection_gauge_witnesses"]`
records `8` exact witnesses (`5` flip categories, `2` reflection gauge
count/symmetry witnesses, `1` positive gauge invariance):

1. `cap_background_scan_max_rule110`: `backgrounds_scan_max 8 -> 1` selects
   background `0`, species `2 -> 0`, category flips
   `unresolved/non_closure -> non_regulating`.
2. `background_rule54_pure_shift_vs_general_cycle`: category flips
   `persistent_only -> externally_controlled_only`.
3. `background_rule110_zero_vs_ether`: category flips
   `unresolved/non_closure -> non_regulating` (`species 2 -> 0`).
4. `readout_rule54_fixed_phase_misalignment`: using fixed `B_0` instead of
   declared `B_t` changes A4 defect counts from `[4,5,4,5]` (spans
   `[7,8,7,8]`, `4/4` localized) to `[4,43,36,75]` (spans `[7,78,71,78]`,
   only `1/4` within `span_max=14`), hence `0` species and category flips
   `externally_controlled_only -> non_regulating`.
5. `reflection_rule54_general_cycle_species`: declaring reflection merges
   orientation-distinct species classes `5 -> 3` (`merged pairs` recorded);
   does **not** change the declared rule category and is not in the default
   gauge.
6. `reflection_rule_symmetry`: Rule 54 reflects to `54` (symmetric); Rule 110
   reflects to `124 != 110` (reflection not declared for Rule 110).
7. `cap_cycle_detection_2_A4`: lowering `cycle_detection_cap 6000 -> 2`
   classifies the A4 row as `CAP`, category flips
   `externally_controlled_only -> unresolved/non_closure`.
8. `gauge_translation_temporal_origin`: `84/84` checks (`80` spatial
   translations + `4` cycle-phase rotations) preserve the A4 cycle key and
   category.

---

## 6. Prior provenance and comparison (read-only, SHA-256)

| key | path | sha256 | bytes |
|---|---|---|---:|
| `round14_competitive_hunt_results` | `experiments/round14_competitive_hunt/data/results.json` | `23d1395c21d6d1669a2e4b20460c04d82cafa370b74f0af4cb93ab571a769afb` | 138,990 |
| `round14_panel_org_results` | `experiments/round14_panel_org/data/results.json` | `d35c09c2414cd69cc06b5a1902a1f81caf765277d2df80d0dbb287b71c02eec9` | 251,713 |

**Independent reproduction of Round-14 `competitive-hunt`** (`73` exact
comparison checks, `0` failures): `A4` period/component/defect counts and both
hashes; all `A2..A12` order hashes/counts; growth totals `255/255`; all four
`A4` phase-0 component deletion and safe-anchor repair counts (`118/118`).

**Comparison with Round-14 `panel-org`** (`results.json["prior_comparison"]`):
primary backgrounds and species counts agree for the shared panel rules where
the policies coincide (`110,54,184,30,45,22,90,0,255,170,204,60,102`); the
categories differ because Round-14 classified algebraic/dynamical/organizational
closure maintenance while Round-15 classifies homeostatic-regulation criteria
under new definitions. Rule `232` and Rule `8` were not in the Round-14
panel-org primary panel. These are declared definition/policy differences, not
contradictions; no prior code was imported.

---

## 7. Exact checks summary, bounded counts, limitations, next step

* `checks_summary`: **`7,724` exact checks across `102` items, `0` failed
  items**. Includes stepper `930`; Rule 0/255 vacuity `1,020`; Rule 8
  nilpotence `1,020`; Rule 184 local/ring `518`; Rule 90 ring/open-line
  `543`; Rule 170/204 identities `1,020`; per-rule background cycle and
  persistence checks; species and category-logic checks; category-logic
  synthetic `19`; growth `255`; repair `118`; prior reproduction `73`;
  witness and interface-probe checks.
* Bounded counts: `15` panel rules; `491,490` enumerated ring states;
  `5,660` pure-shift orbits; `79` scanned; `1,118` seeds tested; `318`
  accepted; `41` species; `42` panel constructs + declared A4; rule
  categories `{non_regulating:9, persistent_only:5, unresolved/non_closure:1}`;
  construct categories incl. declared A4 `{persistent_only:39,
  unresolved/non_closure:3, externally_controlled_only:1,
  endogenous_homeostatic_candidate:0}`.
* **Limitations:** every category, species scan and homeostatic criterion is
  relative to the declared caps, backgrounds, readout, gauge and intervention
  semantics; cap/background/readout witnesses explicitly flip verdicts.
  Bounded scans never prove asymptotic/unbounded claims. Generic panel
  resources are single-cell defects at declared gaps; Rule-54 general-cycle
  `A_n` uses the declared `M/P` two-cell resources and safe-anchor margin.
  The empty endogenous-candidate set is a bounded negative, not a universal
  impossibility theorem for arbitrary CA organizations or other backgrounds.
  Reflection is not in the default gauge; temporal-cycle backgrounds other
  than the declared Rule-54 cycle are not exhaustively enumerated.
* **Next step (Stage B):** derive exact local sensor/actuator/memory mechanisms
  for the declared candidates; test sustained long-horizon homeostasis and
  requisite-variety conditions; adversarially audit background/readout/cap
  sensitivity and the endogenous-vs-exogenous labels.
