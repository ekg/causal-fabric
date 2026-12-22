# Round-14 lane B3 — `sustained-org`: sustained self-maintaining organization long-horizon certificate

Owner: `round14-sustained-org`. Round: `14`. Lane directory:
`experiments/round14_sustained_org/`. Owned files:

- `experiments/round14_sustained_org/__init__.py`
- `experiments/round14_sustained_org/core.py`
- `experiments/round14_sustained_org/run_all.py`
- `experiments/round14_sustained_org/notes.md` (this file)
- `experiments/round14_sustained_org/claims.tsv`
- `experiments/round14_sustained_org/data/results.json` (generated)
- `experiments/round14_sustained_org/manifest.json` (generated)
- `tests/test_round14_sustained_org.py`

Reproduce from the repository root (about 6 seconds for `run_all`):

```bash
python3 -m experiments.round14_sustained_org.run_all
python3 -m pytest -q tests/test_round14_sustained_org.py
```

**Evidence type:** exact integer / Boolean / finite-set arithmetic and SHA-256
over deterministic ASCII JSON. No floating point, random sampling, wall-clock
dependence, or sibling-lane code imports. Prior committed artifacts are parsed
as read-only data with recorded SHA-256. Status labels: `proved`,
`independently reproduced`, `numerically supported`, `conjectural`, `refuted`.
All searches carry explicit finite caps; bounded scans never prove asymptotic
or unbounded claims. No biological-agency, actual-life, physical-constant,
completed-theory, quantum or relativistic claim is made. "Organization",
"self-maintenance", "repair" and "recovery" are operational terms under the
declared finite definitions and caps.

## 1. Canonical conventions (definitional)

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`; here `R = 54`.
- **Ring/line:** cell `i` is bit `i` of a Python integer, cell 0 leftmost;
  ring neighbours `i-1, i+1 mod N`; open lines use declared boundary padding
  bits at positions `-1` and `n`.
- **Shift:** `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right for
  `s > 0`); `shift_sh(row)[i] = row[(i - sh) mod N]`.
- **Background/ether:** `w = 00010111` has minimal spatial period `p = 8`
  with `F_54(w) = shift_5(w) = shift_{-3}(w)`; raw shift `s = 5`, signed
  representative `s = -3`, temporal period `L = p / gcd(p, s) = 8`. Phase `r in
  Z_8` pattern `phase_r[i] = w[(i - r) mod 8]`, and
  `F_54^t(phase_r) = phase_{r + s t mod 8}`.
- **Interface:** a sharp phase wall at cut `c` has unique phase `phi_L` on the
  left and `phi_R != phi_L` on the right; charge `Q = (phi_R - phi_L) mod p`.
  Both declared species have zero-width shape:
  `I1 = (charge 1, q 3, e -1)` (lab velocity `-1/3`) and
  `I4 = (charge 4, q 2, e +2)` (lab velocity `+1`).
- **Row at a perturbation time:** if a declared perturbation event is scheduled
  at time `t`, the row `Y_t` is the **post-perturbation** row
  `X_t XOR e_cell`; subsequent rows evolve by radius-one ring updates. This
  convention is used consistently in direct evolution and event-driven
  prediction.

## 2. Declared organization `O` and maintenance criterion

**Universe / configuration.** Rule 54 on ring `N = 320 = 40 p`, background
`00010111` (`p=8`, `s_raw=5`, `s_signed=-3`, `L=8`). Five sharp walls:
four `I1` and one `I4`, at initial cuts `[40, 96, 152, 208, 248]` with domain
phases `[0,1,2,3,4]` starting at those cuts (cell 0 lies in the wrap domain
phase 4). Total charge `4*1 + 4 = 8 = 0 mod 8`. Initial row SHA-256:
`8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6`.

**Organization / structures and reactions.** The organization is the
five-interface cycle with reaction vocabulary `{I1, I4}` and the single
certified elastic collision `I4 + I1 -> I1 + I4` (2 -> 2 pass-through, charge
`5 -> 5 mod 8`). In every 250-step recurrence block there are exactly **four**
collisions at onsets `[42, 87, 132, 163]`, positions `x* = [82, 124, 166, 194]`,
each with a 5-step interaction window `[onset, onset+4]` and free evolution
resuming at `onset+5`. The species-set algebraic closure of `{I1, I4}` under
the declared reaction is `{I1, I4}` (fixed point, no new species); this is
recorded as a separate algebraic fact from dynamical realizability and
organizational maintenance.

**Organization class `C` (declared equivalence/observation).** Full-ring
observation window; equivalence is uniform spatial translation
(translation gauge) with the cycle time phase tracked:
`C = {shift_s(X_u) : u in 0..249, s in 0..319}` where `X_u` are the 250
direct unperturbed rows of one block. `C` has **80,000 distinct rows** and
**250 distinct canonical translation classes** (minimum over all 320
rotations); it includes the four collision windows.

**Perturbation and maintenance criterion (declared).** A perturbation event is
a single-cell flip at a declared block phase `p`:
`Y_p = X_p XOR e_cell`. The row is *damaged/transient* at times
`p .. p + Delta - 1` because it lies **outside `C`** and differs from the
unperturbed baseline. Recovery is *exact same-time*: at time `p + Delta` the row
equals the unperturbed baseline row `X_{p+Delta}` exactly (same time, same
shift) and remains equal until the next perturbation. The declared maintenance
criterion is:

1. pre-perturbation row is in `C` and equals the unperturbed baseline;
2. transient rows leave `C` (non-vacuous damage);
3. exact same-time baseline recovery within `Delta <= 3`;
4. component inventory restored: at recovery phases the row decodes to the
   declared 5 walls `{I1: 4, I4: 1}`;
5. recurrent internal interactions continue: the four collisions per 250-step
   block remain unchanged;
6. the schedule repeats for a declared horizon `T = 100000` with `T_verify =
   2500`.

This is an operational, finite-cap criterion. It is **not** a claim of robust
self-maintenance against arbitrary damage; the obstruction against arbitrary
single-cell/regional damage is certified separately in §5.

## 3. Certified repeated perturbation protocol

In every 250-step block (`b >= 0`) four single-cell perturbations are applied at
base-block phases/cells, translated by the recurrence shift `238*b mod 320`:

| module | block phase `p` | base cell `c` | delay `Delta` | I4 cut at `p` | cell offset | transient mask offsets (d=0..Delta-1) |
|---|---:|---:|---:|---:|---:|---|
| `P0` | 0 | 39 | 2 | 40 | -1 | `[0]`, `[-1,0,1]` |
| `P50` | 50 | 87 | 3 | 87 | 0 | `[0]`, `[0]`, `[-1,0,1]` |
| `P100` | 100 | 133 | 2 | 134 | -1 | `[0]`, `[-1,0,1]` |
| `P190` | 190 | 217 | 2 | 218 | -1 | `[0]`, `[-1,0,1]` |

All transient masks are confined to patch radius **1** around the flipped cell
(`outside_patch_bits = 0`); all transient rows are **outside `C`**; at
`d = Delta` the row equals the baseline exactly. The perturbation phases are
disjoint from the collision windows (`overlap = []`), and the minimum gap
between consecutive perturbation events is `50 > 3`. Recovery phases are
`[2, 53, 102, 192]`; direct decoding of the recovered rows gives walls with
component counts `{I1: 4, I4: 1}` and the recovered rows equal the free-row
kinematic prediction. All perturbations sit within `<= 1` cell of the moving
`I4` wall cut (the I4 alignment-slack neighbourhood); no perturbation touches the
four `I1` wall interiors.

**Shift-covariant block inducement (proved induction).** For the base block,
direct simulation verifies that the lookup-composed prediction matches all 250
rows (`mismatches = 0`), and at block end the perturbed trajectory recovers to
`X_250 = shift_238(X_0)`. Because a radius-one CA commutes with spatial shifts,
the next block's translated perturbation schedule is the shift of the base
schedule, so the post-perturbation block-start states satisfy
`Y_{250(b+1)} = shift_238(Y_{250b})`; induction yields for the perturbed
trajectory

    Y_{t+250} = shift_238(Y_t)   for all t >= 0.

Direct verification checks this on the directly evolved perturbed prefix at
every `t = 0..2250`: **2,251 checks, 0 failures**. In particular
`Y_250 = shift_238(Y_0)` (row hash equality; tampered shift `237` differs in
156 cells and is rejected).

## 4. Long-horizon certificate and exact evidence

**Unperturbed certificate (independently reproduced).**
- Free single-interface kinematics on line `N = 512`, cap `t = 0..180`: I1
  valid residues `{0,1,2,3,5,6,7}` with
  `V = {0:(0,0,-1),1:(3,2,2),2:(3,2,2),3:(3,2,2),5:(5,5,5),6:(8,8,7),7:(8,8,7)}`
  (1,267 checks, 0 failures); I4 valid residues `{0,1,3,4,5,7}` with center
  `c0+t` always an exact cut (1,086 checks, 0 failures); total **2,353 checks,
  0 failures**.
- Certified pair-collision lookup `I4+I1 -> I1+I4` at `r* = 4`: 5-step window,
  25-bit patch at offsets `-12..+12`; trace strings and scattering
  (`I4 position -3`, `I1 time offset -4`, displacement `+4/3`) match committed
  Round-12 values exactly; outgoing free-interface checks `3/3`, 0 failures.
- Event solver (arithmetic only, no lattice rows) gives base onsets
  `[42, 87, 132, 163]`, positions `[82, 124, 166, 194]`; next-block first event
  at `t_onset = 292`, `x* = 0 = 82 + 238 mod 320`. Matches prior committed
  values.
- Unperturbed base block: 250/250 rows match direct ring CA (0 mismatches;
  direct/predicted series SHA-256 equal). Unperturbed prefix through
  `T_verify = 2500`: 2,501/2,501 rows match (0 mismatches). Direct recurrence
  checks `t = 0..2250`: 2,251 checks, 0 failures. `X_250` SHA-256
  `9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b`
  matches committed Round-12 values. Direct unperturbed spot rows at
  `25000, 50000, 75000, 100000` match prediction and prior committed spot
  row hashes.

**Perturbed protocol certificate.**
- Base block `t = 0..249` (perturbations at phases 0, 50, 100, 190): 250/250
  rows match direct perturbed ring evolution (0 mismatches; series hashes
  equal).
- Direct perturbed prefix `t = 0..2500`: **2,501/2,501 rows match event-driven
  prediction (0 mismatches)**. Of these, 91 rows are transient/damaged: all 91
  are outside `C` and differ from the unperturbed baseline; the other 2,410
  rows equal the unperturbed baseline and lie in `C`. Events in prefix: 41
  (including the boundary event at `t = 2500`); 40 are fully recovered inside
  the prefix.
- Perturbed recurrence: 2,251 checks, 0 failures (see §3).
- Horizon `T = 100000`: protocol schedule contains **1,600 perturbation events
  in `[0, 100000)`** (4 per 250-step block × 400 blocks) plus 1 boundary event
  at `t = 100000` (1,601 inclusive). All 1,600 events in `[0, 100000)` recover
  within `Delta <= 3` before the next perturbation and before `T` (last event at
  `t = 99940`, `P190`, recovers by `99942`). The collision schedule remains
  unchanged: **1,600 collisions in `[0, 100000)`**.
- Direct horizon spot checks (after direct evolution to `T = 100000`, 12 spot
  rows across three phase classes): perturbation-phase spots
  `[25000, 50000, 75000, 100000]` match prediction and are outside `C` (damaged
  at the instant of perturbation); free-phase spots
  `[25010, 50010, 75010, 99960]` match prediction and equal the unperturbed
  horizon rows and lie in `C`; collision-phase spots
  `[25042, 50087, 75132, 99913]` match prediction and equal the unperturbed
  horizon rows and lie in `C`. **12/12 match, 0 mismatches.**
- Prediction path: `0` lattice steps. It uses certified free-interface
  kinematics, the certified 25-bit pair lookup, the certified radius-1
  perturbation masks, and the recurrence shift. The test suite monkeypatches
  both `ring_step` and `line_step` to raise and still runs the prediction path
  at representative times through `T = 100000`.

**Maintenance verdict (declared criterion).** `repeated_maintenance_verdict =
true`: exact baseline recovery after every one of the 1,600 declared events in
the horizon, non-vacuous damage (transient rows outside `C`), component
inventory `{I1:4, I4:1}` restored at recovery, and 4 recurrent collisions per
block continued for all 400 blocks. This is an operational repeated-alignment-
slack-defect-erasure result, not robust arbitrary-damage repair.

## 5. Exact bounded perturbation scans and certified obstruction

**Phase-0 single-cell scan (all 320 cells, direct horizon 2500; independently
reproduces Stage-A committed result).** Exactly **3/320** flips restore:
cell 39 at `t = 2` (exact same-time, baseline cycle time 2, shift 0), cell 41
at `t = 4` (exact same-time, baseline time 4, shift 0), and cell 43 at `t = 1`
(gauge rejoin to cycle state `(u=4, s=1)`, time offset `+3`, not exact
same-time baseline; differs from baseline at `t=1` by 2 cells). Counts:
restored 3, dynamic 3, exact 2, gauge 1, initial gauge 0, non-restored 317,
`i1_wall_adjacent_restorations = 0` (0 cells within 3 of any I1 wall cut
96/152/208/248).

**Exhaustive phase × cell scan (250 phases × 320 cells = 80,000 single-cell
perturbations, declared delay cap 8).** Counts: `initial_gauge = 16`
(already in `C` at `d=0`, not damage), `exact_same_time = 428`, `gauge = 222`,
`no_reentry_within_cap = 79,334`; total 80,000. Exactly 222 phases have at
least one exact same-time restoration; the 28 phases without exact restoration
are the four collision-neighbourhood bands `[39..45]`, `[84..90]`,
`[129..135]`, `[160..166]`. Exact delays are only `{2,3,4,5}`, each occurring
107 times. Deterministic outcome digest:
`dac3e226c8cd118f5cc1a8eda503c09c6d8c91ba370e59c55dfa1f30ba7cc652`.

**Declared region scan (18 cases: starts `[38,39,40,41,42,80,120,200,300]` ×
lengths `[2,3]`, horizon 1000; independently reproduces Stage-A committed
result).** Restored 3/18: `(39,3)` gauge rejoin at `t=5` to `(u=2, s=319)`
(time offset `-3`); `(41,2)` is an initial gauge-equivalent cycle state at
`t=0` `(u=3, s=1)` (not dynamic repair); `(42,2)` exact same-time at `t=4` to
`(u=4, s=0)`. Dynamic restored 2 (1 exact, 1 gauge), initial gauge 1,
non-restored 15.

**Negative controls and obstruction.** Out-of-basin single-cell damage at cells
`[100, 40, 96, 152, 208, 248]` diverges from the baseline at `t = 1` (mismatch
cells `2, 3, 2, 2, 2, 1` respectively) and **never re-enters `C` through the
direct horizon `T = 100000`** (0 re-entry steps for every control). Wrong
transient cache controls: using delay 1 for `P0` at `t=1` gives 3 mismatch cells;
using cell 88 instead of 87 for `P50` at `t=50` gives 2 mismatch cells; the
gauge-rejoin cell 43 is in `C` at `t=1` but differs from the exact baseline by
2 cells, so it is excluded from the exact repeated protocol; tampering the
recurrence shift `238 -> 237` differs in 156 cells and is rejected.

**Certified obstruction (bounded).** The claim "the Rule-54 p=8 five-interface
organization is robustly self-maintaining against arbitrary single-cell damage"
is **refuted** by the exact phase-0 scan (317/320 failures; 0 I1-wall-adjacent
restorations), the exhaustive 80,000 perturbation scan (`79,334` no re-entry
within the declared delay cap 8; only 428 exact same-time restorations), the
18-region scan (15/18 failures), and the out-of-basin controls (no class
re-entry through `T = 100000`). The positive repeated-maintenance protocol is
honestly confined to the declared four-module I4 alignment-slack perturbation
schedule; it is defect erasure/restoration to the exact baseline row, not
robust component regeneration.

## 6. Cost accounting (coordinates kept separate)

- Hypothetical direct full-horizon evolution: `N*T = 320*100000 = 32,000,000`
  cell-steps.
- Direct verification actually used (separate coordinates, not equated to
  prediction work): unperturbed base block 80,000; unperturbed prefix 800,320;
  unperturbed horizon spot evolution 32,000,000; perturbed base block 80,000;
  perturbed prefix 800,320; perturbed horizon spot evolution 32,000,000;
  negative-control direct evolution (6 cells × 100,000 steps × 320 cells)
  192,000,000 cell-steps.
- Event-driven prediction path over `[0, T]`: **0** predictor lattice steps;
  **1,600** collision lookups (8,000 collision-window patch rows) in `[0, T)`;
  **1,600** perturbation events in `[0, T)` (1,601 inclusive of the boundary
  event at `T`); **3,601** perturbation patch applications over `[0, T]`
  (9 transient phases per block × 400 blocks + row at `T`); **2,000**
  interface-block advances (5 walls × 400 blocks); **400** recurrence shifts;
  1 collision lookup table entry; 4 perturbation transient modules.
- No wall-clock speedup claim is made; cell-steps and event operations are
  distinct coordinates.

## 7. Exact checks, provenance and reproducibility

`data/results.json` contains **80 exact checks, 0 failures**
(`checks.all_passed = true`), covering: prior-provenance presence; kinematics,
pair lookup, events and unperturbed base/prefix/recurrence/spot reproduction;
organization class size/canonical classes; every perturbation module transient
class/patch/recovery property; transient/collision disjointness; component
counts and free-row recovery; perturbed base/prefix/recurrence/horizon spots
and class membership statistics; maintenance verdict; all three perturbation
scans; negative controls; cost counts. `manifest.json` records
`results_file = "data/results.json"`, `results_sha256`, `results_bytes`, the
command, test command, caps in `parameters`, and repo-relative `source_sha256`
for `__init__.py`, `core.py`, `run_all.py`, `notes.md`, `claims.tsv` and
`tests/test_round14_sustained_org.py`. Deterministic re-run writes an identical
`data/results.json` (same SHA-256), and the test suite recomputes
`build_results()` and asserts byte equality with the committed JSON.

**Prior committed artifacts parsed as data (read-only; no sibling imports):**

| path | bytes | SHA-256 |
|---|---:|---|
| `experiments/round12_cycle/data/results.json` | 10,709 | `753b9a906e32d17504824cbb03f76856357e787da0705205cc3cee28ce2e2983` |
| `experiments/round12_sustained/data/results.json` | 53,781 | `5f6b3656bc9dce16f1482a75a678198d26f0684a230a6097781adb2634741cee` |
| `experiments/round14_org_formalism/data/results.json` | 282,298 | `edaf863b784c7882c29d16301b796f6dc95d8cca66166deea81d500d809b27ba` |
| `experiments/round14_org_discovery/data/results.json` | 1,074,445 | `40b794eec22c738baaf4f1acb8478551e3b570ec7a7a65058e2e35f78ff8cef8` |
| `experiments/round14_panel_org/data/results.json` | 251,713 | `d35c09c2414cd69cc06b5a1902a1f81caf765277d2df80d0dbb287b71c02eec9` |
| `experiments/round14_bench/data/results.json` | 1,199,029 | `8b643ade2c956e3d2352237729cda76a07f14dc8bca6df87a98f0cda748f4aed` |
| `experiments/round14_competitive_org/data/results.json` | 79,064 | `6a30a34454435345f4255617487938903426d60022b34f654f01466003e8808a` |

Cross-lane agreement is asserted where applicable: the Round-12 initial row,
`X_250` and horizon spot hashes, kinematics table, pair lookup trace,
scattering and event schedule are independently reproduced; the Stage-A
`competitive-org` phase-0 single-cell and 18-region restoration counts and
restored-cell list are independently reproduced.

## 8. Limitations and next step

- All results are bounded by the declared finite caps (`N=320`, background
  `00010111`, period 250, shift 238, `T_verify=2500`, `T=100000`, delay cap 8,
  region horizon 1000, line caps 512/256, kinematics cap 180). Bounded scans do
  not prove unbounded non-existence or asymptotic universality.
- The positive sustained maintenance is fragile/alignment-slack: transient
  single-cell defects within radius 1 of the moving `I4` wall are erased in
  `Delta <= 3` steps; robust arbitrary single-cell or region damage is
  explicitly refuted within the declared caps. The routine does not establish
  regeneration of destroyed `I1` walls or recruitment/reproduction.
- Gauge rejoins (e.g. cell 43 at phase 0, region `(39,3)`) return to `C` with a
  different time phase/spatial shift but are not exact same-time baseline
  recoveries and are excluded from the exact shift-covariant block protocol.
- The 16 `initial_gauge` single-cell rows in the exhaustive phase-cell scan are
  already in `C` at `d = 0` (near collision windows); they are counted
  separately and are not dynamic repairs.
- No biological-agency, actual-life, physical-constant or completed-theory
  claim is made; "organization", "self-maintenance" and "recovery" are
  operational terms under the declared finite definitions and caps.

**Next step (open target):** find a Rule-54/panel organization with a certified
domain-interior perturbation-restoration basin (not just I4 alignment slack)
and a self-contained count-increasing reaction, or prove an obstruction under a
wider declared reaction vocabulary/background family; the repeated-perturbation
protocol could also be combined with Round-14 Stage-B recruitment/reproduction
lanes once those are merged.
