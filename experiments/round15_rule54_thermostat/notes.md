# Round-15 lane `rule54-thermostat` — Rule-54 endogenous-regulation discovery (Stage A2)

Owner: `round15-rule54-thermostat`. Round: `15`.
Owned paths: `experiments/round15_rule54_thermostat/`,
`tests/test_round15_rule54_thermostat.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round15_rule54_thermostat.run_all   # ~8 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round15_rule54_thermostat.py
```

**Evidence type:** exact integer / Boolean arithmetic, finite-state enumeration
and SHA-256 over deterministic ASCII. No floating point, no random sampling, no
sibling-lane code imports. The Round-14 committed JSON is parsed only as
read-only data with SHA-256 provenance. Every bounded scan is reported with its
caps and never proves asymptotic/unbounded claims. Labels follow the Round-15
brief; no biological-agency, actual-life, physical-thermostat/hardware,
physical-constant, completed-theory or absolute "first thermostat" claim is
made. "Organization", "thermostat", "homeostasis", "repair", "uptake",
"refusal" and "regulation" are operational terms under the finite definitions
and caps below.

## 1. Conventions, frame and readout

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` (`R = 54`).
- **Ring:** cell `i` is bit `i`, cell 0 leftmost; neighbours `i-1, i+1 mod N`.
- **Background (general temporal cycle, declared extension to pure-shift):**
  `B_0 = 1000`, `B_1 = 1101`, `B_2 = 0010`, `B_3 = 0111`; spatial period
  `p = 4`, temporal period `L = 4`, `B_t[i] = B_{t mod 4}[i mod 4]`. This is
  **not** a pure-shift background: `F_54(1000) = 1101`, which is not a spatial
  rotation of `1000`; no raw `s in 0..p-1` or signed representative exists
  (`pure_shift_s = signed_s = null`).
- **Declared readout frame:** primary readout uses background phase `(0,0)` at
  absolute time origin `t = 0`: `D_t = X_t XOR B_t`; components are maximal
  cyclic contiguous runs of `D_t`. A background phase `(b,k)` is a declared
  frame parameter (`shift_k(B_{b+t})`); the raw CA trajectory `X_t` does not
  depend on it.
- **Organization class:** raw orbit `cycle_key` = sorted set of minimal integer
  rotations of the cycle rows (translation + temporal-reindex gauge, as in
  Round-14). Raw orbit keys alias `A_n` with `A_{N/2-n}` on ring `N` (Section 3);
  the declared-frame component counts break the alias. An `A_n` readout class
  additionally requires every cycle phase of the entered cycle to have exactly
  `n` defect components in frame `(0,0)`.
- **Absolute-time rule:** a cycle entered at absolute time `t_abs` must have its
  declared-frame signature evaluated with the background rows `B_{t_abs+j}`.
  Omitting the injection/transient absolute-time offset produces spurious
  frame-misalignment; our core passes `t_abs` explicitly everywhere.
- **Free resources M/P:** one-component two-cell defects moving at velocity
  `-1` (M) / `+1` (P). At absolute time `t` and anchor `m in Z_{N/4}`:
  `M_t(m) = ((1-t+4m), (2-t+4m)) mod N`, `P_t(m) = ((2+t+4m), (3+t+4m)) mod N`.
  An anchor is **safe** iff both resource cells have cyclic distance `>= 8`
  from every defect cell of the current row in frame `(0,0)`.
- **Declared extended tokens:** sets of flipped cells applied at a declared
  absolute time: contiguous tokens of length `L` at start `s` (`L <= 4`), and
  arbitrary two-cell tokens `(i,j)` (`C(80,2) = 3160`).
- **Recovery criteria (two exact levels):** `raw_orbit_restored` = first time
  `<= H` that the state lies in any spatial rotation of the target raw cycle
  orbit; `framed_aligned_restored` = the cycle entered at that hit has
  declared-frame component counts all equal to the target order. Tables report
  both.
- **Endogenous vs imposed:** all resource supplies, damage pulses and schedules
  in this lane are externally imposed. The CA rule implements no hidden
  controller. Endogenous regulation in the brief's sense would require the
  microscopic dynamics themselves to gate uptake/repair without an external
  moment-to-moment script; the verdict in Section 10 is bounded to the declared
  family/caps.

## 2. Own core, provenance and Round-14 identity reproduction

- Core is a standalone stdlib implementation (`core.py`): bitwise ANF stepper,
  background/defect/component/cycle machinery, framed classification, M/P
  resources, safe anchors, declared tokens, aligned `A_n` construction.
- Stepper verified against the naive local rule for rules
  `[54,110,184,30,90,0,255]`, widths `1..5`, all states: **434 checks, 0
  failures**.
- Background verified on `N=80`: `F(B_t)=B_{t+1}` (4 checks),
  `B_{t+4}=B_t` (4 checks), minimal spatial period 4, `pure_shift_applicable =
  false`.
- Prior provenance: `experiments/round14_competitive_hunt/data/results.json`
  SHA-256 `23d1395c21d6d1669a2e4b20460c04d82cafa370b74f0af4cb93ab571a769afb`
  (138,990 bytes), parsed as data only.
- Independently reproduced Round-14 catalog `A_2..A_12` on `N=80`: all 11
  cycle-row SHA-256, cycle-key SHA-256, `start_t`, periods and component/defect
  counts match the committed values exactly (e.g. `A4`: rows
  `ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47`, key
  `c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9`,
  components `[4,4,4,4]`, defects `[4,5,4,5]`). 14 named classes
  (`A_2..A_12` + `M`, `P`, `BG`) reproduced.
- Resource-injection identity: M/P reference trajectories for `t=0..3` and all
  20 anchors at `t=0`: **48 checks, 0 failures**.
- Growth chain `A_n + safe M/P -> A_{n+1}` for `n=2..11`: **255/255 exact
  checks**, 0 failures (independent re-derivation).

## 3. Extended family `A_2..A_38`, raw-orbit duality and frame audit

- Domain-seed representatives `label (0,2)` of length `2n` give aligned
  `A_n` on `N=80` for `n=2..38`: period 4, 4 spatial classes, component counts
  `[n,n,n,n]`, no anomalies.
- **Raw-orbit duality:** `A_n` and `A_{40-n}` have the *same* raw orbit key on
  `N=80` (18 alias pairs: `A2/A38`, `A3/A37`, ..., `A19/A21`). Declared-frame
  component counts separate them (`n` vs `40-n`). Domain seeds for 39 and 40
  both produce the wrapped 40-component cycle (same key SHA prefix
  `8d5f7502fc2f`, `start_t` 2 and 0); under a redeclared background phase
  `background_shift=2` the wrapped cycle has **0** components (it is a vacuum
  background-phase representative). This is why we do **not** minimize
  component counts over background phases for classification; minimizing
  trivializes extended trains.
- Background-phase frame scan for the aligned `A4` cycle shows readouts
  `[4,4,4,4]` at `(delta,shift)=(0,0)`, `[36,4,36,4]` at `(1,0)`,
  `[36,36,36,36]` at `(0,2)`, etc.: the declared frame matters. Advancing along
  the same raw trajectory (`delay_steps=0..7`) preserves the raw orbit key and
  the aligned `[4,4,4,4]` component counts at correct absolute times; the raw
  orbit is invariant, the background is an observer frame, not forcing.
- Safe-anchor capacity on `N=80` (aligned representations): safe anchors exist
  up to order **31** for M (1 anchor at order 31) and up to order **32** for P
  (1 anchor at order 32); from order 33 onward there are no safe anchors.
- Bounded scaling rings `N in {120,160,320}` (A4, A6, A4->A5): aligned
  components `[4,4,4,4]` / `[6,6,6,6]`; safe M anchors 24/34/74; first safe M
  growth reaches framed `A5` in 9 steps at every ring (bounded evidence only).

## 4. Uptake tables: unconditional safe uptake, state-dependent unsafe uptake

**Safe-anchor uptake across phase/order/species (orders 2..11, 4 phases, M/P,
all safe anchors):** 1040 trials; **1040/1040** match the target raw orbit
`A_{n+1}` *and* **1040/1040** have exact framed-aligned readout with `n+1`
components at every cycle phase. Thus within the declared safe channel, uptake
is **unconditional on oscillator phase, order and species**: the baseline
family has no internal-state-gated refusal or set-point (negative result for
Property 1 of the lane contract).

**All-anchor tables (orders 2..6, 4 phases, M/P, all 20 anchors each; 800
trials):** every safe anchor grows to `A_{n+1}`; unsafe anchors produce
state-dependent outcomes: growth, shrink (`A_{n-1}`/`A_{n-2}`), particle,
`BG`, or long-period `OTHER` classes (periods 32/80/168, etc.). Across the
fixed order/species anchor set, 35 anchors change outcome with phase
(`state_dependent_anchor_count = 35`), and 160 anchors change outcome with
order (`order_dependent_anchor_count = 160`). Witnesses (full in
`data/results.json`):
- `order=2, species=M, anchor=0`: phase 0/2 -> `OTHER(p=32,...)`, phase 1 ->
  `BG`, phase 3 -> `OTHER(p=32,...)`.
- `order=2, species=M, anchor=1`: phase 0/1 -> `A3`, phase 2 ->
  `OTHER(p=32,...)`, phase 3 -> `BG`.
- `order=4, species=M, phase=0`: safe 14 -> `A5`; unsafe 3 -> `A5`, 1 -> `A3`,
  2 -> `OTHER(p=80,...)`.
- fixed anchor 3, M, phase 0 across orders 2..6: `A3, A4, A5, A6, A7` (order
  tracking).

**Declared contiguous tokens on intact `A_4`/`A_6` (phases 0/2, lengths 1..3,
all 80 starts; sums to 80 per row):**
- `A4` phase 0 length 1: 33 `A4` (trivial background single-cell healing),
  4 `A3`, 4 `A5`, 30 `A6`, 1 `A7`, 8 `OTHER`/particle classes.
- `A4` phase 0 length 2: 35 `A5`, 3 `A3`, 1 `FRAME_SHIFTED(P...)`, 41
  `OTHER`/long-period classes.
- `A4` phase 0 length 3: 16 `A4`, 1 `A6`, 2 `P`, 61 `OTHER`/long-period
  classes.
- On pure background, length-1 tokens are `80/80 BG`; length-2 tokens give
  `M` 20, `P` 20, `OTHER(p=32)` 40; length-3 tokens give `BG` 20 and
  `FRAME_SHIFTED(A20;...)` 60. (All counts exact; `on_background_outcomes` in
  results.)

## 5. Constructive conditional-gating search: witnesses and obstructions

**Damage-gated two-cell tokens** (`C(80,2)=3160` pairs, orders 5 and 6,
phases 0 and 2, horizon 120). A token is damage-gated if intact `A_k + token`
returns to the framed `A_k` class (refusal) while a component-deleted `A_k` +
the same token returns to framed `A_k` (repair), with the damaged state not
autonomously restored alone.
- `A5` phase 0/2: **2 framed damage-gated pair witnesses per phase**, both
  **instant `t=0` gauge shifts** (`intact_hit_steps=0`): tokens `(0,10)` for
  component `[6]` and `(8,78)` for component `[2]` (damaged repair in 2 or 4
  steps). These are exact spatial rotations of `A5` at `t=0`, i.e. gauge-like,
  not a nonlocal resource absorption.
- `A6` phase 0/2: **4 framed damage-gated pair witnesses per phase**, including
  **non-gauge** witnesses:
  - token `(2,12)` with component `[8]` (`index 4`): intact `A6 + token` returns
    to framed `A6` in **2 steps**; damaged `A6` (delete `[8]`) + token returns
    to framed `A6` in **4 steps** (phase 0; phase 2: 4 and 4 steps);
  - token `(8,78)` with component `[2]` (`index 1`): intact return in **4
    steps**, damaged repair in **4 steps** (phase 0; phase 2: 2 and 4 steps).
  - gauge-shift extras `(0,12)`, `(10,78)` at `t=0`.
  These are genuine state-conditioned responses implemented by the CA
  dynamics: the same declared cell-flip token is absorbed/neutralized on the
  intact organization and repairs it when a specific interior component is
  missing. Caveat: the tokens are **nonlocal two-site operations** (cells at
  separation 10-12), supplied externally; they are declared token channels, not
  emergent free particles.

**Bounded obstructions to localized/order-gated tokens:**
- Contiguous tokens of lengths 1..4 at all 80 starts and localized window tokens
  (subsets of size 2/3 within 6 consecutive cells) for `A5`/`A6` phases 0/2:
  **0 raw-orbit-gated and 0 framed-gated tokens** (exhaustive within caps).
- Order-gated set-point tokens for target `A5`/`A6`/`A7` (refused by target,
  accepted from the order below to reach target): **0/3480 tokens** (all pairs
  + contiguous 1..4) at every target, both raw-orbit and framed criteria.
- Down-regulation tokens (neutral on `A_k`, shrink `A_{k+1}` back to `A_k`):
  **0/3480** at every target.
- Excess/overgrowth with the conditional tokens was not stable (repeated
  application breaks the target; see Section 7). No order set-point was found in
  the declared family/caps.

## 6. Autonomous damaged-structure restoration

**Component deletion (orders 2..12, all 4 cycle phases; 308 deletions):**
- **108/308** deletions are autonomously restored to the exact framed target
  class (`raw_orbit_restored = framed_aligned_restored = 108`), all in **2-4
  steps**, and **all 108 restored components are interior** (`2 <= index <=
  n-3`); **0 boundary components** (indices `0, 1, n-2, n-1`) are restored.
- Per order/phase restored counts (from results; `n_components` = order):
  - `A5`: phase 0/1/2 -> 1 each (index 2), phase 3 -> 0;
  - `A6`: phases 0,2 -> 2 each; phases 1,3 -> 1 each;
  - `A7`: phases 0,2 -> 3 each; phases 1,3 -> 2,1;
  - `A8`: phases 0,2 -> 4 each; phases 1,3 -> 2 each;
  - `A9`: phases 0,2 -> 5; phases 1,3 -> 3,2;
  - `A10`: 6,3,6,3; `A11`: 7,4,7,3; `A12`: 8,4,8,4; `A2..A4`: 0 (no interior
    component indices).
- Positive witness: `A5` phase 0, delete component `[4]` (index 2):
  damaged row SHA-256
  `291d0352604567dc0e5cacdc1caa9676fb54a78d493ba5fea119b9dca644a793`, recovery
  in **4 steps** to framed `A5`; phase 1 -> 3 steps; phase 2 -> 2 steps. `A6`
  phase 0, delete `[6]` (index 3): recovery in **2 steps**; delete `[4]`
  (index 2): 4 steps.
- Obstruction: deleting more than one component never restores:
  **multi-component consecutive deletion q>=2: 0 restorations** for
  `A4,A5,A6,A8` at phases 0/2 (q=1 matches the interior counts above).

**Single-cell flips (orders 4,6; all 4 phases; all 80 cells):**
- `A4` phase 0/2: 33 cells return to framed `A4` (all 33 background-cell
  flips; 0 defect-cell flips); phase 1/3: 17 cells return (all background).
- `A6` phase 0/2: 33 return (31 background + 2 interior defect cells `[4]`,`[6]`);
  phase 1/3: 17 (16 background + 1 interior defect cell).
- Background single-cell flips decay back in 2-4 steps; this is trivial
  single-bit healing, not structural restoration. Defect-cell restoration in
  `A6` is the interior-component phenomenon above.

**Region flips (A4, A6; phases 0,2; all 80 starts per length):**

| length | A4 ph0 | A4 ph2 | A6 ph0 | A6 ph2 | raw/framed equal? |
|---:|---:|---:|---:|---:|---|
| 1 | 33 | 33 | 33 | 33 | yes |
| 2 | 0 | 0 | 0 | 0 | yes |
| 3 | 16 | 16 | 15 | 15 | yes |
| 4 | 0 | 0 | 0 | 0 | yes |
| 5 | 1 | 1 | 1 | 1 | yes |
| 6 | 0 | 0 | 0 | 0 | yes |
| 7 | 0 | 0 | 0 | 0 | yes |
| 8 | 0 | 0 | 0 | 0 | yes |

Length-3 restorations are mostly background-only (15/16 for A4 and 14/15 for
A6 at phase 0) with one overlap witness; length-5 has exactly one overlap
witness per order/phase (A4 ph0 start 5; A6 ph0 start 9; 6 steps, framed
aligned). Lengths 2,4,6,7,8 are explicit bounded obstructions (0/80). Raw-orbit
and framed-aligned restoration counts coincide in every row.

## 7. Overgrowth under excess resources

- **Simultaneous safe resources:** injecting the first `q` safe anchors into
  aligned `A4` phase 0 grows to exact framed `A_{4+q}` for every `q=1..14` (M,
  14 anchors) and `q=1..15` (P, 15 anchors): all 29 prefix trials match the
  expected order exactly (linear growth, no refusal, no saturation until ring
  geometry).
- **Repeated safe supply (externally imposed, rounds use declared zero-cost
  gauge realignment to the aligned representative):**
  - M-only: 28 rounds, `A4 -> A32`, stops at order 32 because no safe M anchor
    exists; total evolution steps 224, cell-step cost 17,920, 28 resources
    consumed, trajectory SHA-256
    `7fefd5661b411eecbee533513cab51623f562b329ff0dda3bf160e3d8b2cf488`.
  - P-only: 29 rounds, `A4 -> A33`, stops at order 33; steps 987, cell-step
    cost 78,960, trajectory SHA-256
    `20b3f4fb815ebabb25c4fd19ca814d53accddd2af071109d3308404f33444433`.
  - Alternating M,P,..: 28 rounds, `A4 -> A32`; steps 588, cell-step cost
    47,040, trajectory SHA-256
    `46ffbfe3dc978988f487921032174c46ea1083c4e05473502b80c07cac4b12af`.
  No refusal/set-point: the organization keeps absorbing every safe resource
  until the safe-anchor geometry is exhausted.
- **Excess all-anchor supply at capacity/wrap (20 anchors × M/P, classification
  cap 2000):**
  - order 30: 1 safe M / 2 safe P; total anchors 20 each; outcome labels 16-17
    distinct including `A31` (4 anchors each species) and many `OTHER`
    (periods 4/32/80).
  - order 32: 0 safe M / 1 safe P; M outcomes include `A33` 3/20, `A31` 1,
    `CAP` 1, and 15 `OTHER`/`FRAME_SHIFTED`; periods `{4:8, 32:2, 80:9, CAP:1}`.
  - order 33: **0 safe anchors for both species**; each anchor trial yields
    `A34` 2/20 and 18/20 non-target classes, with period histogram
    `{168:1, 32:4, 4:10, 80:5}`.
  - order 38: **0 safe anchors**; no `A39` outcome; outcomes include `A37` 1,
    `FRAME_SHIFTED(P/BG)` and many `OTHER` (periods 4/32/80).
- **Full-ring saturation** (all 20 M anchors, 40 cells flipped, onto `A4`):
  outcome is `FRAME_SHIFTED(BG; p=4, cc=20-20, dc=40-40)` (raw orbit of the
  vacuum 4-cycle with a 20-component readout); all-P gives
  `OTHER(p=4, cc=20-20, dc=40-43)`.
- **Verdict (bounded):** within the declared family/caps, excess resources are
  never refused, decayed or saturated back to a declared target class; safe
  supply grows to the geometric safe-anchor limit (A32/A33) and excess
  all-anchor supply escapes to `OTHER`/long-period states (periods 32, 80, 168)
  or the vacuum raw orbit. The baseline has **no overgrowth resistance**.

## 8. Sustained environmental fluctuations (externally imposed schedules)

- **No-resource persistence:** aligned `A4` and `A6` stay in their raw target
  orbit over 320 steps: 320/320 checks, 0 failures, cell-step cost 25,600 each;
  final row SHA-256 `ec0cba498a...` (A4), `cbe81bcf01...` (A6).
- **Deterministic externally imposed damage/resource schedules** (4 rounds;
  aligned `A4`; per-round gauge realignment zero cost; horizon 320;
  `externally_imposed_schedule = true`, `endogenous_feedback = false`):
  - `all_M_safe_damage_each_round`: **4/4 rounds** restore framed `A4`
    (`all_rounds_raw_ok = all_rounds_framed_ok = true`), total recovery steps
    36, cell-step cost 2,880, trajectory SHA-256 `f2bcf6a473...`.
  - `alternating_MP_safe_damage_each_round`: **4/4 rounds** framed `A4`,
    recovery steps 148, cost 11,840, trajectory SHA-256 `1dd870ce69...`.
  - `on_off_M_alternating_rounds` (resource on even rounds, off on odd):
    round 0 succeeds (9 steps) and round 1 fails (bounded outcome `A3`), 1/4.
  - `no_resource_damage_each_round`: 0/4 (first round enters `A3`, bounded).
  - `unsafe_anchor_M_damage_each_round`: 0/4 (first round enters
    `OTHER(p=80,cc=3-3,...)`).
  - `resource_without_damage` (always-on safe M, 4 rounds): 0/4 target returns
    because the organization grows `A4 -> A5` on round 0 (no set-point; ties to
    Section 7).
- These protocols show that external scheduling can maintain the target class
  when damage and resource supply are timed by the script; they do not show
  endogenous regulation (the schedule is external; the organization has no
  internal moment-to-moment controller and accepts safe resources
  unconditionally).

## 9. Negative controls and orientation

- Rules 0/255 collapse: 126 checks each (widths 1..6, all states), 0 failures.
- Rule 204 identity: 126 checks, 0 failures.
- Rule 184 particle-number conservation: 126 checks, 0 failures.
- Rule 30 spreading cone (width 160, horizon 30): 31 checks, 0 failures.
- Rule 90 Lucas counts (width 90, horizon 32): 33 checks, 0 failures.
- Rule 54 homogeneous baselines: all-zero is fixed (period 1, not in catalog);
  pure background cycle period 4, 0 defect components, class `BG`, excluded
  from the organization predicate.
- Reflection not quotiented: `M` and `P` cycle keys differ;
  reflection `i -> -i mod N` maps the `M` key exactly to the `P` key; both M/P
  defect cells match the declared formula at `t=0` (`M`: cells `[1,2]`; `P`:
  cells `[2,3]`).

## 10. Bounded verdict, limitations and next step

**Bounded verdict (`proved` within declared rings/caps, never absolute):** the
Rule-54 general-cycle `A_n` oscillator family has **no endogenous homeostatic
regulation** in the operational senses tested:
1. safe resource uptake/refusal is unconditional on phase, order and species
   (1040/1040 exact target growth; no refusal or set-point);
2. autonomous structural restoration exists only for **interior component
   deletion** (108/308, interior only, 2-4 steps), not for boundary components,
   multi-component deletion, or even-length region damage (explicit
   obstructions); single-cell background healing is trivial;
3. there is **no overgrowth resistance**: excess resources grow the oscillator
   to the safe-anchor capacity and then escape to long-period states or the
   vacuum raw orbit;
4. persistence under deterministic fluctuations is achieved only with
   externally imposed damage/resource schedules (and fails when supply is
   turned off or supplied at unsafe anchors).

The only state-conditioned response constructed is a **nonlocal two-site
damage-gated repair token** (`A6` phase 0/2, tokens `(2,12)`, `(8,78)`), exact
and reproducible, but not localized, not order-gated, and not robust to excess
supply. No `A_n`/token witness in these caps qualifies as an endogenous
thermostat, and no absolute first-thermostat claim is made.

**Limitations:** all classifications/counts are bounded by ring sizes
`80` (and bounded scaling checks `120/160/320`), cycle cap 6000, recovery/token
horizon 120-320, safe margin 8, extended order 38, token families (all
2-cell + contiguous 1..4 + window span6 size2/3), and the declared background
phase `(0,0)`. Raw-orbit gauge aliases `A_n/A_{N/2-n}` and background-phase
readout dependence mean that any single-frame component count is not intrinsic;
we report both raw orbit and declared-frame readout everywhere. Bounded scans
never prove asymptotic or universal impossibility.

**Next step (conjectural):** search beyond the `A_n` domain-seed / cell-flip
token families (multi-domain composite organizations, longer-horizon or larger
rings, and moving-particle resource species with other shapes) for a localized
sensor/actuator loop; in particular test whether a localized multi-cell token
or a two-oscillator composite with a stable separation gap can realize the
damage-gated refusal without nonlocal cell flips.
