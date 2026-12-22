# Round-14 lane `competitive-hunt` — Rule-54 general-cycle oscillator organization with resource-recruited component repair

Owner: `round14-competitive-hunt`. Round: `14`.
Owned paths: `experiments/round14_competitive_hunt/`, `tests/test_round14_competitive_hunt.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round14_competitive_hunt.run_all   # ~11 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round14_competitive_hunt.py
```

**Evidence type:** exact integer / Boolean arithmetic, finite-state enumeration,
and SHA-256 over deterministic ASCII. No floating point, no random sampling, no
cross-lane code imports, and no sibling-lane imports. Prior committed JSON files
are parsed only as read-only data with SHA-256 provenance. Every bounded scan is
reported with its declared caps and never proves asymptotic or unbounded claims.
Labels: **proved** = exact finite enumeration/certificate; **independently
reproduced** = fresh comparison to a committed prior value; **refuted** = exact
finite witness against a declared claim. No biological-agency, actual-life,
physical-constant, or completed-theory claim is made; "organization", "repair",
"recruitment", "reproduction", and "viability" are operational terms under the
declared finite definitions and caps.

## 1. Conventions and the declared background

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` (`R = 54` primary).
- **Ring/line:** cell `i` is bit `i`, cell `0` leftmost; ring neighbours
  `i-1, i+1 mod N`; left/right boundary padding is zero on open lines.
- **Shift:** `shift_k(row)[i] = row[(i-k) mod N]`; patterns move right for
  `k > 0`.
- **General temporal-cycle background (declared extension to the pure-shift
  convention):** `B_0 = 1000`, `B_1 = 1101`, `B_2 = 0010`, `B_3 = 0111`, with
  spatial period `p = 4`, temporal period `L = 4`, and `B_t[i] = B_{t mod 4}[i
  mod 4]`. This background is **not** a pure-shift background: `F_54(1000) =
  1101`, which is not a spatial rotation of `1000`; therefore no raw `s in 0..p-1`
  or signed representative exists (reported as `null` / not applicable). The
  exact pure-shift convention is retained for controls; this lane declares and
  reports the general temporal cycle explicitly as a gauge/background family
  extension. Phase labels `(b,k)` denote the t=0 row `shift_k(B_b)` repeated by
  absolute cell index.
- **Defect/component readout:** `D_t = X_t XOR B_t`; components are maximal
  cyclic contiguous runs of `D_t`. A defect set spans only `O(n)` cells for the
  localized oscillator family below, while the rest of the ring is one long
  background gap.
- **Gauge/equivalence:** trajectory equivalence under spatial translation and
  temporal origin (cycle phase / background phase); reflection is **not**
  quotiented (Rule 54 is reflection-symmetric, but M and P resources are
  orientation-distinct, so keeping orientation is useful and declared).
  A cycle key is the sorted tuple of minimal integer rotations of its rows; the
  key is invariant under translation and time phase.
- **Organization class `A_n` (`n >= 2`):** a localized stationary period-4
  oscillator with exactly `n` defect components (4 distinct spatial classes),
  no long-gap splitting into separate objects, and exact periodic recurrence.
  Even orders use the aligned domain seed `label (0,2)` of length `2n` cells;
  odd orders are obtained from `A_{n-1}` by one safe M uptake. All safe anchors
  for odd construction give the same class (65 exact checks, 0 failures).
- **Free resources M/P:** one-component two-cell defects moving at velocity
  `-1` (M) or `+1` (P). At absolute time `t` and anchor `m in Z_{N/4}`:
  `M_t(m) = ((1-t+4m) mod N, (2-t+4m) mod N)` and
  `P_t(m) = ((2+t+4m) mod N, (3+t+4m) mod N)`.
  An anchor `m` is **safe** for a row iff both resource cells are at cyclic
  distance `>= 8` from every defect cell of the row.
- **Perturbation/recovery:** a perturbed trajectory recovers to the target
  `A_n` class iff its exact cycle key equals the unperturbed `A_n` key within
  the declared cycle-detection cap `6000` steps (return to the equivalence
  class, modulo declared gauge).
- **Closure notions:** `A_n` is a dynamically realized periodic organization
  (exact cycle). Algebraic reaction/species closure is not asserted as a
  separate construction here; the resource-update rule is an exact trajectory
  statement, not an algebraic closure claim. Recruitment and repair are tested
  by direct CA evolution.

## 2. Exact core algorithms and certificates

1. **Bitwise ANF stepper** for arbitrary ECA rule `R` and ring width `N`,
   verified against a naive local rule on rules `[54,110,184,30,90,0,255]`,
   widths `1..5`, all states: **434 checks, 0 failures**.
2. **Background verification** on `N=80`: `F(B_t)=B_{t+1}` for `t=0..3`
   (4 checks), `B_{t+4}=B_t` (4 checks), minimal spatial period 4, and
   `pure_shift_applicable=false`. Current results: all pass.
3. **Cycle detection and canonical classes:** deterministic functional-graph
   traversal with cap `6000`; canonical row rotation; sorted set of canonical
   rows as the cycle key; SHA-256 over cycle rows and keys.
4. **Resource-injection verification:** exact injected cell formula matches the
   reference M/P defect trajectories for `t=0..3` and all `N/4=20` anchors at
   `t=0` with the injected background: **48 checks, 0 failures**.
5. **Catalog construction:** `A_2..A_12` on `N=80` (11 named oscillator classes),
   plus reference `M`, `P`, `BG`: **14 named classes**; odd-order anchor
   invariance **65 checks, 0 failures**.
6. **Catalog exact records (N=80; SHA-256 prefixes shown for readability; full
   values are in `data/results.json`):**

| order | start t | period | spatial classes | component counts | defect counts | cycle rows SHA-256 | cycle key SHA-256 |
|---:|---:|---:|---:|---|---|---|---|
| A2 | 0 | 4 | 4 | [2,2,2,2] | [2,3,2,3] | `c4594dc9b26c55f7...` | `9025ad9efadae104...` |
| A3 | 9 | 4 | 4 | [3,3,3,3] | [5,3,3,3] | `63a5263e0a77ba6f...` | `002348d59bbce567...` |
| A4 | 0 | 4 | 4 | [4,4,4,4] | [4,5,4,5] | `ae0636d7eb8879e6...` | `c9f37e71ba67815d...` |
| A5 | 9 | 4 | 4 | [5,5,5,5] | [7,5,5,5] | `899f6b9ec42d9feb...` | `4274b58d3a4e51f6...` |
| A6 | 0 | 4 | 4 | [6,6,6,6] | [6,7,6,7] | `f0afd93b20b171a4...` | `0c0f820f02e935dc...` |
| A7 | 9 | 4 | 4 | [7,7,7,7] | [9,7,7,7] | `9ac7325804ea34d6...` | `0fffd19b6ad60392...` |
| A8 | 0 | 4 | 4 | [8,8,8,8] | [8,9,8,9] | `678b4bcaad42b1a0...` | `ea31dd0399b8f94e...` |
| A9 | 9 | 4 | 4 | [9,9,9,9] | [11,9,9,9] | `ae7f616d6d5fa129...` | `bd630df4d9ba8398...` |
| A10 | 0 | 4 | 4 | [10,10,10,10] | [10,11,10,11] | `25426eaa4dd4bbcf...` | `ba1d8c996fe66a86...` |
| A11 | 9 | 4 | 4 | [11,11,11,11] | [13,11,11,11] | `9c327cf8a864fe33...` | `6d80f8ee9850ecd9...` |
| A12 | 0 | 4 | 4 | [12,12,12,12] | [12,13,12,13] | `e9c2d15b4c0f2c93...` | `55570e10ef869807...` |

All 11 classes are distinct; all have period 4 and 4 distinct spatial classes.

## 3. Positive result: `A4` organization and resource-recruited repair

**`A4` witness on `N=80`** (exact cycle rows in `data/results.json`;
`cycle_rows_sha256 = ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47`,
`cycle_key_sha256 = c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9`):
period 4, 4 components constant, defect counts `[4,5,4,5]`, cycle start `t=0`.
Direct recurrence checks `8/8`, `640` cell comparisons, 0 failures. The four
cycle rows are included in `organization_witness_A4.cycle_rows`.

**Component damage and exact repair.** At phase 0 the defect components are
the four separated cells `[0]`, `[2]`, `[4]`, `[6]`. Flipping any one:

- alone: canonical outcome `A3` (loss of one component) for all 4 components;
- with one safe M resource: `15, 14, 14, 15` safe anchors respectively,
  **all succeed** (`58/58`) to exact `A4`;
- with one safe P resource: `15, 15, 15, 15` safe anchors,
  **all succeed** (`60/60`) to exact `A4`.
Total: **118/118 safe resource-repair trials restore exact `A4`**. The resource
is consumed: the final cycle class is exactly `A4`, not `A4 + particle` and not
a larger oscillator.

**Phase-dependent component damage (honest boundary):**

- `A4` phase 0 and phase 2: every component is repairable by any safe M/P
  anchor (100%);
- `A4` phase 1: component `[79,0]` and `[4]` -> `A3` (repairable `15/15` and
  `14/14`); component `[2]` -> `M` (not repaired, `0/14` M and `0/14` P);
  component `[6]` -> `OTHER` (not repaired, `0/15` M and `0/14` P);
- `A4` phase 3: component `[6,7]` and `[2]` -> `A3` (repairable); component
  `[0]` -> `OTHER` and `[4]` -> `P` (not repairable by one safe resource).
Thus repair is real but **phase-dependent**, not universal across all damage
representatives; this is preserved as an explicit obstruction.

**Resource uptake growth (recruitment).** For every `n=2..11` and every safe M
or P anchor on intact `A_n`: 255/255 exact trials reach `A_{n+1}` (`0` failures).
Counts by order (M, P safe anchors, all successful):

| n -> n+1 | M safe anchors | P safe anchors |
|---:|---:|---:|
| 2->3 | 15 | 16 |
| 3->4 | 14 | 14 |
| 4->5 | 14 | 15 |
| 5->6 | 13 | 13 |
| 6->7 | 13 | 14 |
| 7->8 | 12 | 12 |
| 8->9 | 12 | 13 |
| 9->10 | 11 | 11 |
| 10->11 | 11 | 12 |
| 11->12 | 10 | 10 |

This is an exact resource-driven growth/recruitment chain `A_n + R -> A_{n+1}`:
one free one-component resource is absorbed into one contiguous oscillator,
raising component count by one. It is not a separated-offspring reproduction
event (Section 6).

**Repeated damage-repair maintenance protocol.** Starting from `A4` cycle phase
0, each round (i) waits to a repairable phase, (ii) flips the first defect
component, (iii) injects a safe resource at the first safe anchor, (iv) evolves
until the exact `A4` canonical class is re-entered, and repeats 4 rounds.

- **All-M protocol:** 4/4 rounds completed; recovery steps `[9, 61, 9, 65]`;
  total evolution steps `155` (`3` wait + `144` recovery + `8` tail), cell-step
  cost `12400`; damage events 4, damage cells flipped 4, resource uptake events
  4, resource cells flipped 8, resources consumed 4; every round ends with
  component count 4; tail persistence `8/8`; trajectory SHA-256
  `0260c475aa8d457ec04c46c202e1b9f5a098abb88ec3991b7775a0d5613d4c9b`.
- **Alternating M,P,M,P protocol:** 4/4 rounds completed; recovery steps
  `[9, 65, 7, 65]`; total steps `157`, cell-step cost `12560`; same event/cell
  totals; every round ends with component count 4; tail persistence `8/8`;
  trajectory SHA-256
  `161b5344aa533fcbad0539770341e375e535978ab0b5069224faeab611c4eb13`.

Both protocols certify repeated renewal of the exact target class with
resource consumption and separated cost coordinates.

**Ring-size scaling.** On `N in {40, 80, 120}` (`A4`): period 4, component
counts `[4,4,4,4]`, defect counts `[4,5,4,5]`; safe resource uptake `A4 -> A5`
is `4/4` M and `5/5` P (`N=40`), `14/14` and `15/15` (`N=80`), `24/24` and
`25/25` (`N=120`); component damage to `A3` and exact repair to `A4` is 100% of
safe anchors for all four components at every ring size. This is bounded
scaling evidence, not an asymptotic claim.

## 4. Perturbation coverage and region/component obstructions

**Single-cell flip maps (all `N=80` cells, no resource, exact classification):**

- `A4` phase 0: `A4` 33 (autonomous target persistence), `A3` 4 (all four
  defect cells; resource-repairable), `A5` 4, `A6` 30, `A7` 1, `OTHER` 8
  (`OTHER(p=80,k=2,dc=8-8,cc=4-4)` etc.). Thus not every single-cell flip
  returns to the exact target class; 33/80 do autonomously, 4/80 are component
  damage repairable by one resource, and the rest move to other localized or
  other classes.
- `A6` phase 0: `A6` 33, `A5` 4 (edge component damage), `A7` 4, `A8` 28,
  `A3` 1, `A9` 1, `OTHER` 9. Interior components `[4]`, `[6]` of `A6` are
  autonomously retained (`A6`), while edge components need one safe resource.
- `A2` phase 0: flipping either component destroys the oscillator (`BG`);
  one safe M/P resource leaves only a free `M`/`P`, never `A2` (`0/16` and
  `0/16` for each component). `A3` phase 0: component `[2]` leads to `BG` and
  is not repairable by one safe resource (`0/14` M, `0/14` P), while components
  `[79,0]` and `[4,5]` lead to `A2` and are repairable to `A3` (`15/15`).
  These are explicit bounded counterexamples to universal one-resource repair.

**Region-damage table (`A4` phase 0, all 80 starts per length):**

| length | autonomous target | repairable by ≥1 safe anchor | all-safe M cases | all-safe P cases | all-safe either species | family persistence (alone) | not recovered any |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0 | 29 | 7 | 6 | 10 | 38 | 51 |
| 3 | 16 | 1 | 0 | 0 | 0 | 17 | 63 |
| 4 | 0 | 0 | 0 | 0 | 0 | 31 | 80 |

Thus single-cell/component damage at phase 0 is robustly repairable with one
resource (118/118 safe trials), small region damage is partially repairable
(29/80 for length 2; 16/80 autonomous and 1/80 resource for length 3), and
length-4 region damage has an explicit bounded obstruction (`0/80` exact target
recovery). Counts are exact for the declared phase, ring, and caps.

## 5. Records and event/cost accounting

- All evolution is direct exact CA simulation; no event-driven shortcut is used.
- Costs are reported separately: ring width `N`, number of calls/trials, number
  of damage events, cells flipped, resource uptake events, resource cells
  flipped, wait/recovery steps, total evolution steps, and cell-step cost.
- For the sustained protocols, resource consumption equals the number of
  damage events (`4`), and every recovery ends with component count `4`.
- Cycle/row SHA-256 hashes are recorded for the catalog, the `A4` witness, the
  sustained protocols, and the prior provenance inputs.

## 6. Reproduction with heritable variation: bounded obstruction

Declared operational reproduction predicate: a parent trajectory must produce
at least two spatially separated viable offspring belonging to the declared
viable class (stationary `A_m` family, or explicitly declared viable class),
with a heritable mark change inherited by a later viable descendant. Mere
growth or duplication without separation nor heredity does not count.

Exact bounded search (`N=80`, cap `6000`, split gap `8`):

- 480 pre-existing `A4` trials: all 80 single-cell flips × {no resource, first
  safe M, first safe P} plus all 80 length-2 region flips × the same resource
  choices;
- 40 background-plus-resource trials (all `N/4` safe formula anchors for M and
  P injected into pure background);
- 31 trial outcomes have ≥2 long defect-free gaps (`>=8` cells), but every such
  cycle is class `OTHER` with period `32` or `80` (moving/chaotic classes), and
  **0** have period `4` or a declared `A_m`/`M`/`P`/`BG` class;
- `separated_stationary_period4_count = 0`,
  `separated_declared_A_family_count = 0`,
  `viable_offspring_with_heritable_variation_found = false`.

Growth `A_n + M/P -> A_{n+1}` is a single contiguous oscillator growth event;
it is reported separately as recruitment/growth, not reproduction. The
bounded obstruction is consistent with the declared caps only; it is not a
universal impossibility theorem for all CA organizations.

## 7. Negative controls and bounded competitive panel screen

**Exact controls:**

- Rule 0 / Rule 255 collapse: all states widths `1..6`, 126 checks each, 0
  failures (trivial vacuity controls).
- Rule 204 identity: 126 checks widths `1..6`, 0 failures; 21 static localized
  seed candidates in the panel screen are period-1 identity artifacts and are
  explicitly excluded from dynamic organizations.
- Rule 184 particle-number conservation: 126 checks widths `1..6`, 0 failures;
  single-cell flips change particle number and cannot return to the same ring
  class.
- Rule 30 spreading cone on a width-160 zero-padded line: 31 checks
  (`span = 2t+1`), 0 failures.
- Rule 90 additive Lucas count on width-90 line: 33 checks
  (`popcount = 2^{popcount_2(t)}`), 0 failures.
- Rule 54 trivial homogeneous baselines: all-zero fixed point (period 1, not in
  `A` catalog); pure background cycle period 4 with 0 defect components and
  class `BG`, excluded by the organization predicate (`>=2` components and
  localized period-4 dynamics).

**Bounded panel screen** (11 rules, exact deterministic seeds, ring
`n = p * max(1, 40 // p)`, horizon cap 300, phase patterns cap 8, segment
lengths `{4,8}`, start `0`; pure-shift primitive backgrounds `p<=8` cap 8 plus
general `p=4` cycles cap 4 plus declared named backgrounds):

| rule | backgrounds | seeds | cycles | cap no-cycle | dynamic localized candidates | static identity candidates |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 22 | 5 | 32 | 22 | 10 | 0 | 0 |
| 30 | 4 | 24 | 0 | 24 | 0 | 0 |
| 45 | 4 | 24 | 0 | 24 | 0 | 0 |
| 54 | 5 | 48 | 40 | 8 | **2** | 0 |
| 90 | 6 | 48 | 20 | 28 | 0 | 0 |
| 110 | 4 | 34 | 27 | 7 | 0 | 0 |
| 184 | 9 | 32 | 32 | 0 | 0 | 0 |
| 170 | 8 | 28 | 28 | 0 | 0 | 0 |
| 204 | 8 | 28 | 28 | 0 | 0 | **21** (period-1 identity) |
| 255 | 1 | 0 | 0 | 0 | 0 | 0 |

The two Rule-54 dynamic candidates are on the **general temporal `p=4` cycle**
with background `1000`, phase `0010`, segment lengths `4` and `8` on `N=40`,
corresponding to `A2` and `A4` (period 4, components 2 and 4, defect ranges
2-3 and 4-5, minimum long gap 36 and 32). No pure-shift background seed in the
panel screen produced a dynamic localized candidate; this is a bounded screen
result, not a non-existence theorem.

## 8. Prior committed data parsed as read-only provenance

| path | SHA-256 | bytes |
|---|---|---:|
| `experiments/round14_competitive_org/data/results.json` | `6a30a34454435345f4255617487938903426d60022b34f654f01466003e8808a` | 79064 |
| `experiments/round13_closure_chemistry/data/results.json` | `9a68b88c09d4c6becc900b27fac5b82084e9367d31af1807f2f8d8e35183376c` | 2137043 |
| `experiments/round12_cycle/data/results.json` | `753b9a906e32d17504824cbb03f76856357e787da0705205cc3cee28ce2e2983` | 10709 |

Extracted comparison fields (full in `data/results.json["prior_provenance"]`):
Stage-A `competitive-org` on the Rule-54 **pure-shift `p=8`** background (`ring
N=320`, `5` interfaces, periods/shifts `250->252->254` / `238->240->242`)
reports `3/320` single-cell restorations (2 exact dynamic, 1 gauge dynamic,
`317/320` non-restored) and weak slack repair; our **general temporal `p=4`**
organization reports phase-0 component damage repaired in `118/118` safe
resource trials and repeated 4-round maintenance. The background family and
organization class differ, so this is a convention/background difference, not
a contradiction. Round-13 Rule-54 registry (pure-shift `p=8`, `s=5`,
`signed=-3`, `11` species) and Round-12 cycle witness (`N=320`, period `250`,
shift `238`, `2251` recurrence checks) are recorded for provenance; no prior
code was imported.

## 9. Internal checks and limitations

`data/results.json["checks"]` contains **21 exact Boolean checks; 0 failures**:
background/not-pure-shift, stepper verification, catalog/order counts, named
class count, resource-injection verification, odd-order anchor invariance, A4
persistence and component/period properties, growth all-safe success, A4
phase-0 component repair, both sustained protocols, reproduction obstruction,
Rule 0/204/184/30/90/255 controls, and the panel only-Rule-54 candidate check.

**Limitations / open risks**

- All classifications and counts are bounded by declared caps, ring widths,
  background family (general temporal cycle), safe-anchor margin 8, and cycle
  cap 6000. No asymptotic, unbounded, or universal nonexistence claim is made.
- The `A_n` family is defined by canonical cycle classes; odd-order definitions
  use one deterministic safe uptake from `A_{n-1}`. Anchor invariance was
  checked for odd orders `3,5,7,9,11` (all safe anchors gave one key); larger
  orders and other backgrounds remain outside the caps.
- Repair is phase-dependent: not every component of every phase of every
  `A_n` is repairable with one resource; `A2` and middle `A3` components have
  explicit bounded obstructions; length-4 region damage is not repaired. These
  negative results are preserved, not hidden.
- The 31 separated multi-gap trajectories are class `OTHER` (moving/chaotic
  periods 32/80), not stationary `A_family` offspring; no heritable-mark
  lineage was found. Reproduction with heritable variation remains a negative
  result within these bounds, not a theorem of impossibility.
- The panel screen is a bounded seed/background scan; zero hits on other rules
  do not prove absence of organizations outside its caps.
- No biological-agency, actual-life, physical-constant, or completed-theory
  claim is made.

**Next step (open, conjectural):** test whether a multi-resource supply and a
wider phase-damage protocol can lift the phase-dependent component-repair
obstructions and whether separated `OTHER` multi-gap states can be stabilized
into two viable `A_m` descendants with an inherited mark; also test the
general-cycle background family beyond `p=4` within declared caps.
