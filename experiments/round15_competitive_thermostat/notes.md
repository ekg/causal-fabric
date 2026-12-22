# Round-15 lane `competitive-thermostat` — competitive endogenous-thermostat probe

Owner: `round15-competitive-thermostat`. Round: `15`.
Owned paths: `experiments/round15_competitive_thermostat/`,
`tests/test_round15_competitive_thermostat.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round15_competitive_thermostat.run_all    # ~4 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round15_competitive_thermostat.py
```

**Evidence type:** exact integer/Boolean finite-state arithmetic and SHA-256
over deterministic ASCII. No floating point, no random sampling, no sibling-lane
imports. Prior committed JSON is parsed only as read-only provenance with
SHA-256. Every scan is bounded by the declared caps in `run_all.CAPS` and never
proves asymptotic or unbounded claims.

Labels: **proved** = exact finite enumeration/certificate under declared caps;
**independently reproduced** = fresh comparison to a committed prior value;
**refuted** = exact finite witness against a declared claim. No biological
agency, actual-life, physical-thermostat/hardware, physical-constant,
completed-theory-of-regulation, or absolute "first thermostat in the universe"
claim is made. "Organization", "thermostat", "homeostasis", "repair", "uptake",
"refusal", and "regulation" are operational terms under the declared finite
definitions and caps.

## 1. Mandatory conventions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` (`R = 54` primary).
- **Ring:** cell `i` is bit `i`, cell `0` leftmost; ring neighbours
  `i-1, i+1 mod N`. Open blocks are zero-padded by declaration.
- **Rule-54 general temporal-cycle background** (declared extension to the
  pure-shift convention): `B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111`,
  spatial period `p=4`, temporal period `L=4`, `B_t[i] = B_(t mod 4)[i mod 4]`.
  This background is **not pure-shift**: `F_54(1000) = 1101` is not a spatial
  rotation of `1000`, so raw/signed `s` are `null`. Defect readout
  `D_t = X_t XOR B_t`; components are maximal cyclic contiguous runs of `D_t`.
- **Rule-54 resources:** free one-component two-cell defects
  `M_t(m) = ((1-t+4m),(2-t+4m)) mod N`,
  `P_t(m) = ((2+t+4m),(3+t+4m)) mod N`; safe anchor margin `8`; cycle key is the
  sorted tuple of minimal integer rotations of all cycle rows (translation and
  time-origin quotient; reflection is not quotiented).
- **Declared non-ECA construct (clearly separated from the ECA part):** 4 states
  `{0 background, S=1 structure, M=2 left-moving resource, P=3 right-moving
  resource}`, radius 3 (7-cell neighbourhood), local rule `construct_decide`
  total on `4^7 = 16384` windows; all-zero background `p=1,s=0,L=1`. Target
  set-point class = exactly one cyclic `S`-run of length 3 and zero resource
  cells; organization-intact readout = one `S`-run of length 3 ignoring
  environmental resources. The rule-table SHA-256 is recorded in
  `data/results.json["construct"]["primitive_checks"]["rule_table"]`.
- **Exactness:** exact integer/Boolean arithmetic, finite-state enumeration,
  SHA-256 over deterministic ASCII, deterministic schedules, explicit finite
  caps.

## 2. Rule-54 baseline: unconditional uptake and bounded obstruction

The lane independently re-implements the Round-14 baseline and extends it to
`A_2..A_20` on ring `N=80` (22 named classes incl. `M`, `P`, `BG`). All 19
`A_n` keys are distinct; `A_2..A_12` row/key SHA-256 values match the committed
Round-14 provenance for **11/11** orders (`A4` rows
`ae0636d7...389d47`, key `c9f37e71...7ac6b9`). Background checks 4/4, period
checks 4/4, `F(1000)=1101`, `pure_shift_applicable=false`; ANF stepper
verification against the naive rule covers 8 rules × widths 1..4 = **240 checks,
0 failures**; resource-injection formula verification is **48 checks, 0
failures**.

### 2.1 Internal-state-conditioned uptake/refusal: negative result

For every `n = 2..12`, all 4 cycle phases, both species `M`/`P`, and every safe
anchor of the current row (margin 8), injecting one free resource into `A_n`
and classifying with cap 6000 gives:

| quantity | value |
|---|---:|
| exact trials | 1122 |
| growth to `A_(n+1)` | 1122 |
| same-order refusal | **0** |
| failures | 0 |

Outcome label census: `A3:122, A4:118, A5:114, A6:110, A7:106, A8:102, A9:98,
A10:94, A11:90, A12:86, A13:82`.

Thus within `n<=12`, `N=80`, every phase and every safe anchor, safe resource
uptake is **unconditional on internal phase/order**: there is no state in which
`A_n` refuses a safe resource, and every accepted resource increases the order
by one.

### 2.2 Fixed laboratory channel repeated supply: overgrowth obstruction

A fixed external schedule supplies one resource per round at a fixed laboratory
cell pair (`M` cells `(33,34)`, `P` cells `(42,43)` on `N=80`), waiting only for
the deterministic residue alignment of the declared injection formula and never
adapting the anchor to the organization's current state. Starting from `A4`,
the resulting class sequences are:

- `M` channel: `A5, A6, A7, A8, A9, A10, A11, A12, A13, A14`
- `P` channel: `A5, A6, A7, A8, A9, A10, A11, A12, A13, A14`

Both sequences are strictly increasing (10/10 rounds), with `0` same-order or
refusal events. There is no set-point brake: the organization grows monotonically
until the declared round cap.

### 2.3 Damage restoration: only partial and phase-dependent

For `A4` phase 0, deleting any of the 4 defect components gives `A3`; supplying
one safe `M`/`P` resource restores exact `A4` in **118/118** safe trials (0
failures). Across phases the repair counts are phase-dependent: phase 0
`118/118`, phase 1 `58/115`, phase 2 `118/118`, phase 3 `58/115`.

Domain-interior single-cell flips of `A4` phase 0 (cells `1,3,5,7`, background
cells inside the 8-cell support of the shifted-background domain) give
`OTHER` cycles (period 80 with component counts `[3,...]`, period 4 with
component counts `[18..22]`, or period 80 with `[4,...]`); none is repaired to
`A4` by one safe M/P resource (`0/115` successful resource repairs). These
negative results are preserved.

### 2.4 Bounded scan over localized period-4 organizations: zero refusals

Declared finite seed space: all `2^12 = 4096` defect masks in the first 12 cells
of `B_0` on `N=80`, plus the single-domain seed family `(b,k)` labels
`b,k in 0..3` excluding `(0,0)` and widths `1..16`; period-4 localized cycles
with defect span `<= 20` cells; all 4 phases, both species, every safe anchor
(margin 8); injection cycle cap 6000.

Results: **24 candidate cycle classes** (7 `A_n` family, 17 other localized
period-4 organizations), **2541 safe injections**:

| outcome | count |
|---|---:|
| `GROWTH` (max defects or max components increases) | 2485 |
| `OTHER_NON_GROWTH` (different class, no larger maximum) | 56 |
| `REFUSAL_SAME` (returns to the exact candidate class) | **0** |
| `CAP` (unresolved at cap 6000) | 0 |

This is an explicit bounded obstruction: in the declared Rule-54 seed space, a
safe free resource is never refused while preserving the candidate class; it
either grows the organization or transforms it into a different class. Together
with §2.1–2.2 this **refutes** the claim that the Rule-54 `A_n` family (under the
declared safe-anchor resource convention and caps) is an endogenous thermostat
satisfying internal-state-conditioned uptake/refusal and overgrowth resistance.

### 2.5 Negative controls

Rule 0 collapse (to 0), Rule 255 collapse (to all-ones), Rule 204 identity, and
Rule 184 particle-number conservation each pass **126/126** exact checks on ring
widths `1..6` (all `2^1+...+2^6` states). Rule-184 conservation shows why a
conservative rule cannot implement annihilation/refusal of excess resource
particles while preserving structure: resource count cannot decrease without
destroying structure cells.

## 3. Declared construct: an exact endogenous thermostat witness

This section is conditional on the **declared non-ECA construct** in §1. It is
not claimed to be an Elementary Cellular Automaton and not claimed for Rule 54.

### 3.1 Local rule and primitive checks

`construct_decide` is a total local function on the center state plus the six
radius-3 neighbours (all 4 states). Brief summary of its local rules:
structure `S` survives if another `S` lies within distance 2; an overgrown left
boundary (`0` left, `S,S,S` right) sheds one cell; a `0` cell with `S` on both
immediate sides and at most 2 `S` in the whole 7-window fills a hole; `M`/`P`
move ballistically by ±1; a resource adjacent to a contiguous `S` run of length
`>= 3` is annihilated (refusal), while adjacent to a run `< 3` it becomes `S`
(repair); opposite resources annihilate. No global program or lattice stepping
outside the local rule is used.

Exact rule-table census: 16384 entries, output counts `0:8015, 1:4785,
2:1792, 3:1792`, SHA-256
`3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c`.

Primitive checks: all-zero background fixed on rings `16,24,32,40` (4/4);
target state stable for 20 steps on all 4 rings (4/4); free `M`/`P` ballistic motion
at all 24 sites for 12 steps = **576 checks, 0 failures**; translation covariance
`step(shift_k(x)) = shift_k(step(x))` over 5 sample states × 5 shifts = **25
checks, 0 failures**.

### 3.2 Property 1 — internal-state-conditioned uptake/refusal

Primary ring `N=24`, block start `8`, fixed external action: inject one `P` at
site `2` at `t=0`, horizon 30. The same external injection is applied to
different internal states:

| internal state | final target? | S count | max S-run | outcome |
|---|---:|---:|---:|---|
| intact `SSS` | true | 3 -> 3 | 3 | `REFUSAL_OR_STABLE_AT_SETPOINT` (resource consumed) |
| boundary-deleted `SS` | true | 2 -> 3 | 3 | `RESTORED_TO_SETPOINT` (resource consumed, steps to org intact 7) |
| interior-deleted `S.S` | true | 2 -> 3 | 3 | `RESTORED_TO_SETPOINT` (autonomous 1-step hole fill; ambient P consumed later) |
| overgrown `SSSS` | true | 4 -> 3 | 4 | `SHED_TO_SETPOINT` (1-step shed) |
| isolated single `S` | false | 1 -> 0 | 1 | `NOT_RESTORED` (bounded obstruction) |

Outcome census over the full 7 states × 3 actions table:
`REFUSAL_OR_STABLE_AT_SETPOINT:3, RESTORED_TO_SETPOINT:7, SHED_TO_SETPOINT:6,
NOT_RESTORED:5`. The key comparison `intact` vs `boundary_deleted` under the
identical external injection has `internal_state_conditioned = true`: uptake
repairs the damaged state while the intact set-point state refuses the resource
without growing. Full trajectory words are stored for the key witnesses;
trajectory SHA-256 values are in `witness_summary`.

### 3.3 Property 2 — autonomous damage restoration

| damage | no supply | ambient P | ambient M |
|---|---|---|---|
| boundary left delete | not restored | restored (7 steps) | restored (3 steps) |
| boundary right delete | not restored | restored (6 steps) | restored (4 steps) |
| interior middle delete `S.S` | **autonomous 1-step** | autonomous 1-step | autonomous 1-step |
| overgrowth left add | shed to 3 in 1 step | shed (1 step) | shed (1 step) |
| overgrowth right add | shed to 3 in 1 step | shed (1 step) | shed (1 step) |
| stray `S` far in background | autonomous 1-step cleanup | autonomous 1-step | autonomous 1-step |
| double delete adjacent (leaves one `S`) | not restored | not restored | not restored |

Translation aggregate over all 24 block starts: autonomous interior restoration
**24/24**; boundary restoration with ambient `P` **48/48**; boundary restoration
with ambient `M` **48/48**; **0 failures**. The double-delete case is preserved
as an explicit bounded repair-basin obstruction.

### 3.4 Property 3 — overgrowth resistance under excess resources

- Batched excess `P` and `M` for `k in {1,2,4,8}` (sites defined by declared
  formulas, horizon `2N+30`): all `8/8` protocols end at the exact target class,
  with max `S`-run `3` over the trajectory and `0` resources left (0 failures).
- Mixed `M`+`P` batch (`k=3` each): max `S`-run `3`, exact target, 0 resources
  left (`overgrowth_resisted=true`).
- Continuous channel excess supply for 160 steps (deterministic inject-into-empty
  schedule at 4 channels, alternating species): 160 injections, max `S`-run `3`,
  final organization intact. Environmental resources may remain in transit at
  the final step (4 cells), but structure remains exactly length 3.
- Overgrowth do-add block lengths 4..8: all shed to length 3 in exactly
  `L-3` steps (1,2,3,4,5).
- Ring scaling `N in {16,24,32,40}` with excess `P` batch `k=4`: all exact
  target, max run 3, 0 resources left; target size `3` is independent of ring
  size (not a ring-capacity artifact).

### 3.5 Property 4 — persistence under sustained deterministic fluctuations

- **Combined mixed-supply + periodic-damage schedule** (`T=240`): 12/12
  checkpoints organization-intact; 83 resource injections; 6 damage events,
  6/6 recoveries; final organization intact; max `S`-run `4`, with a one-step
  shed back to 3 (simultaneous opposite-species attachment to a damaged length-2
  block can transiently create length 4; first witness at step 116: `...P...SSSS.............` -> next CA step `....P...SSS.............`, max run 3). Trajectory SHA-256
  `e27174981f87...64a5a18`.
- **Alternating supply schedule** (`T=200`, P every 3 steps and M every 4 steps
  at fixed sites): 10/10 checkpoints intact, 117 injections, max `S`-run `3`,
  final organization intact. Trajectory SHA-256 `3ae11a94befe...2f5dc0ed`.
- **Periodic boundary damage + ambient repair** (12 rounds): 12/12 rounds
  restored to target; recovery steps `[7,6,6,5,5,4,4,3,3,2,2,1]`; total 48
  steps / 1152 cell-steps; final exact target.
- **Ring scaling persistence** (`N=16,24,32,40`, P supply every 5 steps for 40
  steps): organization intact on all 4 rings.
- Background phase of the construct is trivial (`p=1,s=0,L=1`); the declared
  gauge group is ring translation and time origin. Gauge translation covariance
  is exact (25/25 checks).

### 3.6 Causal intervention separation

`data/results.json["construct"]["causal_intervention_separation"]` records 9
exact rows separating:

- `internal_do`: delete boundary cell (damaged length-2 persists without
  resource), delete interior cell (autonomous hole fill), overgrown add
  (shedding) — 3 rows, `external_writes_after_initial=0`, endogenous dynamics;
- `external_resource_supply`: `P` on intact (refused/annihilated) vs `P` on
  boundary-damaged (taken up, repaired) — 2 rows, endogenous dynamics;
- `external_forcing` / `external_actuator`: external script writes the missing
  `S` cell (restores target but classified exogenous, `endogenous_dynamics =
  false`); external actuator clears resource cells (exogenous);
- `readout_gauge`: same state with an environmental resource is
  organization-intact under structure readout but not target under full state
  readout; `background_gauge`: translation covariance.

Every main witness trajectory uses an initial `do`/injection only; subsequent
updates are pure CA steps (`external_writes_after_initial = 0`).

### 3.7 Minimality / structural diagnostic within the declared construct family

Ablation battery (`full` passes all 5 property probes; 5 = refusal intact,
boundary repair, autonomous hole fill, shedding overgrowth, excess resistance):

| variant | passed | targeted failures |
|---|---:|---|
| `full` | 5/5 | none |
| `no_refusal` | 3/5 | `refusal_intact_P=false`, `excess_supply_resistance=false` |
| `no_repair` | 4/5 | `repair_boundary_P=false` |
| `no_hole_fill` | 4/5 | `autonomous_interior_hole_fill=false` |
| `no_shedding` | 4/5 | `shedding_overgrowth=false` |
| `radius2` | 2/5 | `refusal_intact_P=false`, `shedding_overgrowth=false`, `excess_supply_resistance=false` |

At radius 2 the local window at a `P` resource adjacent to intact `SSS` and to
damaged `SS` is identical (`[0,0,0,3,1,1,0]`), so the declared architecture
cannot distinguish refusal from repair at radius 2; the radius-3 window differs
at offset `+3`. The `P`-only subautomaton restricted to states `{0,S,P}` is
closed: across 120 steps of `P`-only supply, the number of `M` cells is `0`.
Three distinct state roles (background, structure, resource) are required; the
full two-species construct uses 4 states. This is a bounded diagnostic within
the declared family, not a global minimality theorem for all CA.

## 4. Internal checks, limitations, and next step

`data/results.json["checks"]` contains **30 exact Boolean checks; 0 failures**
(background/stepper/catalog/prior match/resource formula, unconditional uptake,
fixed channel, component/interior damage, localized scan, negative controls,
construct rule table/primitives/properties 1–4/intervention/minimality/radius/
state closure). Deterministic re-run gives the identical results SHA-256.

**Limitations / open risks**

- All Rule-54 statements are bounded by `N=80`, catalog order `<=20`, the
  declared seed window 12/domain widths 16, span `<=20`, cycle cap 6000, and
  safe-anchor margin 8. The localized scan is finite; 0 refusals does not prove
  non-existence for all organizations, larger spans, larger rings, or other
  backgrounds.
- The positive thermostat witness is a **declared non-ECA construct**, not an
  ECA. Its set-point length 3 and radius-3 local rule are explicitly declared
  and are an engineered finite-state controller; no claim is made that an ECA
  or Rule 54 implements it. The construct has a trivial all-zero background; no
  non-trivial background phase fluctuations were tested.
- Resource supply timing/placement in the construct tests is an external
  deterministic schedule (environmental forcing); the endogenous claim is about
  the organization's response (refusal/repair/shedding) once a resource arrives,
  not about controlling the environment.
- Repair basin is bounded: a double deletion leaving one `S` is not restored;
  the Rule-54 component repair is phase-dependent and interior damage is not
  restored.
- Bounded combined-schedule transients can reach `S`-run 4 before one-step
  shedding; this is reported rather than hidden.
- No biological agency/actual-life/physical-thermostat/absolute-first-thermostat
  claim is made; no asymptotic or universal impossibility theorem is claimed.

**Next step (open):** test whether the same local-rule mechanisms can be
embedded in an ECA or in a declared nearest-neighbor construct with fewer states
or smaller radius, and search Rule-110/Rule-184 particle ontologies for a
resource-refusal organization; also test long-horizon induction certificates for
the declared construct beyond the finite schedules here.
