# Round-15 lane B2 `sustained-homeostasis` — sustained endogenous homeostatic organization long-horizon certificate

Owner: `round15-sustained-homeostasis`. Round: `15`. Lane directory:
`experiments/round15_sustained_homeostasis/`. Owned files:

- `experiments/round15_sustained_homeostasis/__init__.py`
- `experiments/round15_sustained_homeostasis/core.py`
- `experiments/round15_sustained_homeostasis/run_all.py`
- `experiments/round15_sustained_homeostasis/data/results.json` (generated)
- `experiments/round15_sustained_homeostasis/manifest.json` (generated)
- `experiments/round15_sustained_homeostasis/notes.md` (this file)
- `experiments/round15_sustained_homeostasis/claims.tsv`
- `tests/test_round15_sustained_homeostasis.py`

Reproduce from the repository root:

```bash
python3 -m experiments.round15_sustained_homeostasis.run_all   # ~10 s
python3 -m pytest -q tests/test_round15_sustained_homeostasis.py
```

**Evidence type:** exact integer / Boolean / finite-set arithmetic and SHA-256
over deterministic ASCII JSON. No floating point, no RNG, no wall-clock
dependence, no sibling-lane code imports. Prior committed JSON is parsed as
read-only data with recorded SHA-256. Every bounded scan carries its declared
caps and never proves asymptotic/unbounded claims.

**Status labels:** `proved`, `independently reproduced`, `numerically
supported`, `conjectural`, `refuted`. **Scope:** no biological-agency,
actual-life, physical-thermostat/hardware, physical-constant,
completed-theory-of-regulation or absolute "first thermostat in the universe"
claim is made. "Organization", "homeostasis", "repair", "uptake", "refusal",
"overgrowth" and "regulation" are operational terms under the declared finite
definitions and caps. The positive witness below is a **declared 4-state
radius-3 non-ECA construct**, not an Elementary Cellular Automaton and not
Rule 54.

## 1. Conventions and read-only provenance

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` (`R = 54`).
- **Rule-54 ring:** cell `i` is bit `i`, cell `0` leftmost, neighbours
  `i-1,i+1 mod N`.
- **Rule-54 background (declared general temporal cycle):**
  `B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111`, spatial period `p=4`,
  temporal period `L=4`, `B_t[i] = B_(t mod 4)[i mod 4]`. It is **not
  pure-shift**: `F_54(1000)=1101` is not a rotation of `1000`, so raw/signed
  `s = null`. Defect `D_t = X_t XOR B_t`; components are maximal cyclic
  contiguous runs; reflection is not quotiented.
- **Rule-54 resources:** free one-component two-cell defects
  `M_t(m)=((1-t+4m),(2-t+4m)) mod N`,
  `P_t(m)=((2+t+4m),(3+t+4m)) mod N`; safe anchor margin `8`; cycle key is the
  sorted set of minimal integer rotations of cycle rows (translation and
  time-origin gauge).
- **Construct ring:** cell `i` is base-4 digit `i`, cell `0` leftmost; radius
  `3`; states `0` background, `S=1` structure, `M=2` left-moving resource
  (velocity `-1`), `P=3` right-moving resource (velocity `+1`).
- **Construct background:** declared all-zero environment, spatial period
  `p=1`, raw/signed shift `s=0`, temporal period `L=1`; background-phase
  fluctuation is therefore vacuous (single declared phase).
- **Construct block start:** `b = n//3` (fixed laboratory frame), primary ring
  `n=24` (`b=8`), scaling rings `{16,24,32,40}`.
- **Gauge:** Rule-54 uses translation + temporal-origin/cycle-phase quotient
  (reflection not quotiented). The construct rule is translation-covariant
  (25/25 exact covariance checks); the set-point is declared at fixed `b` in
  the laboratory frame and a translated target/schedule has the same dynamics.

Prior committed artifacts parsed as read-only data (SHA-256 recomputed in
`results.json["prior_provenance"]["files"]`):

| path | bytes | SHA-256 |
|---|---:|---|
| `experiments/round15_rule54_thermostat/data/results.json` | 341,225 | `409d7b5ca3488bd3bc02e8b13d8c5ac26fd7a3fb3d7c987ba1b8200532d2845d` |
| `experiments/round15_rule54_thermostat/manifest.json` | 4,056 | `4702d79f92c71ecbcdc68649e77ec2792e6f3212c91456fa04fa7bfede924440` |
| `experiments/round15_competitive_thermostat/data/results.json` | 197,547 | `a603512ba6a36c14e3e9fd9b62067583063117660f94faef90f0ab6d8eaa7cc9` |
| `experiments/round15_competitive_thermostat/manifest.json` | 4,589 | `fc3cbf1c025611e20a815dd2cee3d01acdc542934ef7e0d28ba5e956920be4de` |
| `experiments/round14_competitive_hunt/data/results.json` | 138,990 | `23d1395c21d6d1669a2e4b20460c04d82cafa370b74f0af4cb93ab571a769afb` |

No prior file is modified. Round-12 `round12_cycle` / Round-14
`round14_sustained_org` / `round14_competitive_hunt` were read as context; the
Rule-54 `A_n` baseline is the starting family.

## 2. Rule-54 baseline: independent reproduction and sustained obstruction

All statements in this section are bounded to the declared Rule-54
general-cycle background, `N=80`, safe margin 8, and Stage-A caps (cycle cap
6000, region/component horizon 300, orders `<=20/38`). The lane's own core
reproduces the key committed values and extends them with an independent
exact simulation.

- **Background and stepper.** `F(B_t)=B_(t+1)` 4/4, `B_(t+4)=B_t` 4/4, minimal
  spatial period 4, `F(1000)=1101` not a rotation of `1000`
  (`pure_shift_applicable=false`, `pure_shift_s=null`, `signed_s=null`).
  ANF fast stepper vs naive local rule: 7 rules (`54,110,184,30,90,0,255`) x
  widths `1..5` all states = **434 checks, 0 failures** (matches committed
  `rule15_rule54_thermostat` 434).
- **A4 identity.** Domain seed `(0,2)` length `8` gives `A4`: rows SHA-256
  `ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47`, cycle-key
  SHA-256 `c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9`,
  component counts `[4,4,4,4]`, defect counts `[4,5,4,5]`, period 4, start 0 —
  exact match to the committed Stage-A and Round-14 values.
- **Safe uptake is unconditional.** On A4 across all 4 phases and both M/P,
  every safe anchor reaches the A5 raw orbit: **114/114 trials, 0 refusals**
  (per-phase/species counts `(14,15),(14,14),(15,14),(14,14)` match committed
  A4 rows). Committed cap-wide scans report 1040/1040 (`rule54-thermostat`) and
  1122/1122 (`competitive-thermostat`) growth with 0 same-order refusals and
  0 `REFUSAL_SAME` in 2541 localized safe injections.
- **Repeated safe supply has no set-point (overgrowth obstruction).** Exact
  independent reproduction of all three externally imposed repeated-supply
  trajectories (zero-cost declared gauge realignment between rounds):
  - M-only: 28 rounds, `A4 -> A32`, 224 evolution steps, 17,920 cell-steps,
    trajectory SHA-256
    `7fefd5661b411eecbee533513cab51623f562b329ff0dda3bf160e3d8b2cf488`;
  - P-only: 29 rounds, `A4 -> A33`, 987 steps, 78,960 cell-steps, SHA-256
    `20b3f4fb815ebabb25c4fd19ca814d53accddd2af071109d3308404f33444433`;
  - alternating M,P: 28 rounds, `A4 -> A32`, 588 steps, 47,040 cell-steps,
    SHA-256 `46ffbfe3dc978988f487921032174c46ea1083c4e05473502b80c07cac4b12af`.
  Growth stops only at the safe-anchor ring geometry (no safe anchor exists
  at order 32 for M / 33 for P), not at an internal set-point. Excess
  all-anchor supply escapes to `OTHER` long-period classes (periods 32/80/168)
  or a vacuum raw orbit (committed Stage-A).
- **Restoration is partial.** A4 phase-0 region flips restore
  `33/0/16/0/1/0/0/0` of 80 starts for lengths `1..8` (even lengths 2,4,6,7,8
  are explicit 0/80 obstructions); A5 single-component deletions restore only
  interior component index 2 in phases `0,1,2` (counts `1,1,1,0`, steps
  `4,3,2`, 0 boundary restorations). Both match committed Stage-A exactly.
- **Sustained Stage-A protocols are externally imposed.** Parsed committed
  `sustained_fluctuations`: every protocol has `externally_imposed_schedule =
  true`, `endogenous_feedback = false`; the all-M safe damage+resource schedule
  succeeds 4/4 only under scripted timing, while no-resource damage, on/off
  supply, always-on supply (grows `A4->A5`) and unsafe-anchor controls fail.
- **Bounded Rule-54 verdict (`refuted`).** The claim that the Rule-54 `A_n`
  general-cycle baseline implements sustained endogenous homeostasis
  (state-conditioned safe uptake/refusal, overgrowth resistance, autonomous
  sustained restoration) is refuted within the declared Stage-A caps. The
  nonlocal two-site damage-gated token witness from `rule54-thermostat`
  (`A6` phase 0/2, tokens `(2,12)`, `(8,78)`) is preserved as a partial
  state-conditioned response but is not localized, not order-gated, and not
  robust to excess supply. No absolute impossibility outside these caps is
  claimed.

## 3. Declared construct: independent reproduction

The construct is the declared non-ECA 4-state radius-3 CA used as the Stage-A
competitive witness (`round15_competitive_thermostat`); this lane reimplements
its exact local rule from scratch and verifies the committed identity:

- **Rule table:** total on `4^7 = 16384` neighbourhoods; output counts
  `{0:8015, 1:4785, 2:1792, 3:1792}`, table bytes `180224`, SHA-256
  `3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c` (exact
  committed match).
- **Primitive checks:** declared all-zero background `p=1, s=0, L=1` fixed on
  rings `16,24,32,40` (4/4); target state stable on all 4 rings (4/4); free
  M/P ballistic motion on N=24 all sites for 12 steps = **576 checks, 0
  failures**; translation covariance 5 states x 5 shifts = **25 checks, 0
  failures**; additional free-kinematics scaling across all rings
  `{16,24,32,40}` passes with 0 failures.

Local rule summary (the exact microscopic dynamics): `S` survives if another
`S` lies within distance 2; an overgrown left boundary (`0` left, `S,S,S`
right) sheds one cell; a `0` between two `S` with at most 2 `S` in the whole
7-window fills a hole; `M`/`P` move ballistically by `-1`/`+1`; a resource
adjacent to a contiguous `S` run of length `>=3` is annihilated (refusal),
while adjacent to a run `<3` it becomes `S` (repair); opposite resources
annihilate. There is no hidden global program or lattice stepping outside the
local rule.

## 4. Organization `O`, target/set-point class, readout, schedule and criterion

**Organization `O`:** the localized `S` block at fixed block start `b = n//3`
(primary `N=24`, `b=8`).

**Internal state/readout:** `internal_state_readout(X) = (s_count,
run_lengths, n_runs, max_s_run)` computed from `S` cells only, ignoring
environmental resource cells. Target/set-point class is
`T = {X : organization_intact(X) and resource_count(X) = 0}`, where
`organization_intact(X)` requires exactly one cyclic `S`-run of length 3
(resources ignored). Target word on N=24: `........SSS.............`
(SHA-256 of the base row `979930dec80fbc9a...`). Example internal states:
target `max_s_run=3`, left-boundary delete `max_s_run=2`, interior hole
`n_runs=2`, overgrowth add `max_s_run=4`.

**External disturbance/environment schedule (period `P = 50`):** declared
periodic schedule applied to the fixed laboratory frame; 9 events per block,
disjoint transient windows (33 active transient rows/block):

| id | phase | dur | damage writes (offset relative to `b`) | resource writes | kind |
|---|---:|---:|---|---|---|
| `overgrowth_add` | 0 | 1 | `(-1, S)` | — | structure perturbation |
| `hole_delete` | 2 | 1 | `(1, 0)` | — | structure perturbation |
| `boundary_left_delete_P_repair` | 4 | 3 | `(0, 0)` | `(-2, P)` | damage + resource |
| `refusal_probe_P` | 9 | 2 | — | `(-2, P)` | resource only |
| `refusal_probe_M` | 13 | 2 | — | `(4, M)` | resource only |
| `boundary_right_delete_M_repair` | 17 | 2 | `(2, 0)` | `(3, M)` | damage + resource |
| `long_transit_P_refusal` | 22 | 10 | — | `(-10, P)` | resource only |
| `excess_P_batch` | 35 | 6 | — | `(-4,-3,-2, P)` | excess batch |
| `excess_M_batch` | 42 | 6 | — | `(4,5,6, M)` | excess batch |

- **Resource on/off:** resource ON phases `{4,9,13,17,22,35,42}`, OFF phases
  all other phases of the 50-step block.
- **Resource type:** M/P only (6 P + 5 M = 11 resource particles per block;
  sequence `P, P, M, M, P, P, P, P, M, M, M`); no other resource species exists
  in the declared alphabet `{0,S,M,P}`.
- **Perturbation pulses:** 4 structure writes per block (overgrowth add, hole
  delete, boundary-left delete, boundary-right delete).
- **Background phase changes:** vacuous; the declared construct background is
  the single all-zero phase `p=1, s=0, L=1`. The Rule-54 baseline has the
  general temporal 4-cycle background and frame-relative defect readout
  recorded in Stage-A (not used as the construct background).
- **Resource relief functions:** `refusal_probe_P/M` and `long_transit_P_refusal`
  and the excess batches are refused without structure change; boundary
  deletes are repaired by the arriving resource via the local rule; hole delete
  fills autonomously in 1 step; overgrowth add sheds in 1 step.

**Operational maintenance criterion (declared):**
1. pre-event base row at every event phase equals the exact target `T`
   (checked 9/9 per base block);
2. non-vacuous disturbance: each event produces non-target transient rows
   (`33` active rows/block; target rows per block `17`);
3. exact return to the target class within the event duration and before the
   next event (9/9 events; recovery rows target);
4. component inventory restored (`S` count 3, zero resources) at recovery;
5. internal-state-conditioned response: the same resource is refused on an
   intact run of length 3 and repairs a run of length 2 (paired probes below);
6. overgrowth resistance under excess supply: continuous excess supply keeps
   `organization_intact` (max `S`-run 3); excess batches keep max run 3; the
   only max-run-4 rows are declared `overgrowth_add` transient rows, shed back
   in one step;
7. sustained persistence: exact period-50 recurrence `X_(t+50)=X_t` for all
   `t>=0`, direct prefix verified to `T_verify=2500`, full direct check and
   spot checks to `T=100000`;
8. scope/basin: bounded to the declared event classes/rings/caps; out-of-target
   deletions leaving `<=1` `S` cell are an explicit obstruction.

This is an operational, finite-cap criterion. The environment schedule
(resource arrival times and perturbation pulses) is an externally declared
periodic environment; the endogenous claim is that the construct's local rule
conditions uptake/refusal/repair/shedding on internal structure with no
external structural repair writes.

## 5. Algorithms: certified local lookup and event-driven predictor

**Event patch lookup.** `core.event_patch_lookup()` builds a 33-row control
table keyed by `(event_id, elapsed)` -> relative offset patch (offsets
`-14..+10` from `b`, cells differing from base target `S at 0,1,2`). It is
built once from the declared local radius-3 rule on the declared local patch
range with zero outer boundary (no ring/lattice stepping in the prediction
path). Certified against direct radius-3 ring evolution for the full 51-row
base block on each ring `{16,24,32,40}`: **4 rings x 51 rows = 204 row
comparisons, 0 mismatches**.

**Certified local kinematics / interaction lookup.**
- Free kinematics: `M` velocity `-1`, `P` velocity `+1` per CA step; verified
  on N=24 all sites x 2 species x 12 steps = 576/576 checks (0 failures) and
  across rings `{16,24,32,40}` (additional checks, 0 failures).
- 8-entry local interaction lookup (`P/M` x run length `1..4`): run length
  `>=3` -> output background (`refusal`), run length `<3` -> output `S`
  (`repair`), 8/8 expected outputs verified from `construct_decide` windows.
- The event patch table is consistent with these local facts: single-resource
  transients follow ballistic offsets (`P` at `-2 -> -1 -> gone` or
  `-10 -> ... -> -1 -> gone`; `M` at `+4 -> +3 -> gone`), batch entries encode
  the certified queue/refusal pattern (excess P/M batches keep `S` run 3 and
  all resources are annihilated).

**Event-driven prediction.** `core.predict_row(t, n, lookup)` computes
`r = t mod 50`; if `r` lies in an event window `[phase, phase+duration)` it
applies the corresponding certified patch to the base target at `b=n//3`,
otherwise it returns the base target. It performs **0 lattice steps** and
uses only the period reduction, base target state and certified patch lookup.
The induction argument is: the external schedule is exactly periodic with
period 50, the local rule is deterministic radius-3 and time-independent, and
the direct base block satisfies `X_50 = X_0` with every pre-event base state
equal to target; therefore `X_(t+50) = X_t` for all `t >= 0` (`proved`).

## 6. Long-horizon certificate and exact evidence

Primary ring `N=24` (`b=8`), period `P=50`, horizon `T=100000` (`2000` blocks),
direct prefix verification horizon `T_verify=2500` (`50` blocks).

- **Base block (direct vs prediction):** 51 rows 0..50 match exactly (0
  mismatches). Direct base-block rows SHA-256
  `006bb2c6efdd2e9e0aa4dc58b3b309b559770ff5b4eab743c097a37f97c6c920` equals
  the prediction SHA-256. `X_50 = X_0 = .......SSSS.............`; base target
  at phase 49 `........SSS.............`; all 9 pre-event base states equal the
  target; all 9 event transients return to target within their durations.
- **Direct prefix `t=0..2500`:** `2501/2501` rows match event-driven prediction
  (0 mismatches).
- **Full direct horizon `t=0..100000`:** `100001/100001` rows match
  prediction (0 mismatches); direct full-horizon rows SHA-256
  `bf84c0d335a3649c608366c034d865ba94dea09609f129eafb4df8deb35ca90a`.
- **Exact recurrence checks:** for `t = 0..99950`, `X_(t+50)=X_t`:
  **99,951 checks, 0 failures**.
- **Direct horizon spot checks (14/14 match, 0 mismatches):** times
  `[25000, 25002, 25005, 25010, 25014, 25018, 25028, 25040, 25045, 25049,
  50000, 75000, 99999, 100000]` cover every event class and free phases:
  - `25000/50000/75000/100000` phase 0 overgrowth: `.......SSSS.............`
    (target false, organization structurally overgrown transient);
  - `25002` phase 2 hole: `........S.S.............`;
  - `25005` phase 4+1 boundary-left repair: `.......P.SS.............`;
  - `25010` phase 9+1 P refusal: `.......PSSS.............`;
  - `25014` phase 13+1 M refusal: `........SSSM............`;
  - `25018` phase 17+1 boundary-right repair: `........SSM.............`;
  - `25028` phase 22+6 long P transit: `....P...SSS.............`;
  - `25040` phase 35+5 excess P batch: `.......PSSS.............`;
  - `25045` phase 42+3 excess M batch: `........SSSM.M..........`;
  - `25049/99999` free phase target: `........SSS.............` (target true).
- **Block boundaries:** all 2000 rows at phases 49 (`t=49+50b`) are target
  class (exact), 34,000 target rows in `0..100000` (17 per full block), 86,000
  organization-intact rows, max `S`-run 4 from declared overgrowth_add rows
  only (shed in 1 step).
- **Ring scaling:** direct prefix + base-block predictions match exactly on
  `N=16,24,32,40` (`prefix_mismatches=0`, `block_mismatches=0`, period-50
  return true on each; direct cell-steps 4,000/6,000/8,000/10,000 = 28,000).

## 7. Endogenous response, overgrowth resistance and negative controls

**Internal-state-conditioned uptake/repair (paired probes, N=24):**
- Intact target (`max_s_run=3`) + `P` at offset `-2`: refused; target restored
  in **2 steps**, resource consumed, final `S` count 3.
- Left-boundary-deleted state (`max_s_run=2`) + the same `P` at offset `-2`:
  repaired; target restored in **3 steps**, resource consumed.
- Intact target + `M` at offset `+4`: refused; target restored in **2 steps**.
- Right-boundary-deleted state (`max_s_run=2`) + `M` at offset `+3`: repaired;
  target restored in **2 steps**.
- `internal_state_conditioned = true`; exact trajectory words/hashes are in
  `results.json["long_horizon_certificate"]["internal_state_conditioned_probes"]`.

**Overgrowth resistance under excess resources:**
- Continuous deterministic 4-channel supply (offsets `-4(P), +5(M), -8(P),
  +9(M)` written only into background cells) with no structure perturbations,
  horizon `T=100000`: **organization intact on 100001/100001 rows**, max
  `S`-run 3, 0 target-class rows lost structurally; final row
  `PPPPP.P.SSSM.MMMMM......` (12 environmental resources in transit). This is
  an explicit control that excess resources are refused/annihilated while the
  set-point size remains 3.
- Main schedule excess P/M batches: 6+6 event rows/block keep max `S`-run 3;
  all batch resources annihilated/refused. Max `S`-run 4 occurs only on the
  declared `overgrowth_add` perturbation rows (shed back to 3 in one CA step).
- **Contrast:** Rule-54 baseline repeated safe supply grows `A4 -> A32/A33`
  with no set-point and excess all-anchor supply escapes (Section 2).

**Negative controls (`results.json["long_horizon_certificate"]["negative_controls"]`):**
1. **No-resource control** (same period-50 structure perturbation schedule, all
   resource injections disabled, direct horizon 100000): boundary damage
   persists (length-2 `S` state), then collapses; target rows **2/100001**
   (only the initial overgrowth/hole transient recoveries), **0/2000** block
   boundaries target, final `S` count 1; maintenance fails.
2. **External forced-actuator control** (boundary damage restored by declared
   external writes of missing `S` at phases 5 and 18, no resources): restores
   target on all free phases (`forced_schedule_restores_target=true`) but is
   **exogenous** (`endogenous_mechanism=false`), with **4,000 external actuator
   repair writes**; the main endogenous protocol has **0 external actuator
   repair writes**. This separates external structural forcing from
   resource-mediated endogenous repair.
3. **Out-of-target perturbation obstruction** (15 cases: deletions `(0,1)`,
   `(1,2)`, `(0,1,2)` leaving `<=1` `S`, under none / ambient `P` at `-2/-1` /
   ambient `M` at `+3/+4`, horizon 100): **0 target hits**, max `S` count 1,
   final `S` count 0 in every case. Any deletion leaving fewer than two `S`
   cells within distance 2 is not restored: a single `S` dies in at most one
   CA step and the local rule can create `S` only adjacent to an existing `S`
   run or by filling a hole between two `S` cells. This is an explicit bounded
   repair-basin obstruction (`refuted` universal arbitrary-damage claim).
4. **Background/gauge control:** declared all-zero background `p=1, s=0, L=1`;
   background-phase fluctuation is vacuous; translation covariance 25/25
   checks, 0 failures.

## 8. Cost accounting (coordinates kept strictly separate)

- **Event-driven prediction path:** **0 lattice steps**; over rows
  `t=0..100000`: 100,001 period reductions, **66,001 event patch lookups**,
  34,000 baseline-row constructions, 2,000 recurrence blocks; event starts
  `18,001` inclusive of the boundary event at `T=100000`; resource injections
  `22,000` in `[0,T)`; damage writes `8,000` in `[0,T)` (`8,001` inclusive at
  `T`).
- **Direct microscopic verification (separate coordinate):**
  - main full-horizon direct evolution: 100,000 lattice steps /
    **2,400,000 cell-steps** (N=24);
  - no-resource control direct horizon: 2,400,000 cell-steps;
  - external forced-actuator control direct horizon: 2,400,000 cell-steps;
  - excess continuous control direct horizon: 2,400,000 cell-steps;
  - ring-scaling direct 250-step prefixes: 28,000 cell-steps;
  - main prefix rows checked directly are a subset of the main full-horizon
    direct run (2,501 rows, 0 additional prediction path lattice steps).
- No wall-clock speedup claim is made; cell-steps and event/lookup operations
  are distinct coordinates.

## 9. Checks, reproducibility, limitations and next step

`data/results.json["checks"]` contains **33 exact Boolean checks; 0 failures**
(`checks.failed = 0`), covering prior-file hashes/provenance, Rule-54
background/stepper/A4 identity/uptake/overgrowth/region/A5-deletion/sustained
protocols, construct rule table/primitives, schedule/organization definitions,
certified local lookup/kinematics, base-block recurrence/induction, long-horizon
prefix/full/spot/recurrence/ring scaling, internal-state probes, excess
overgrowth resistance, all four negative controls, and separate cost
accounting. `manifest.json` records `results_file = "data/results.json"`,
`results_sha256`, `results_bytes`, the command/test command, lane, owner, round,
caps in `parameters`, and repo-relative `source_sha256` for `__init__.py`,
`core.py`, `run_all.py`, `notes.md`, `claims.tsv` and
`tests/test_round15_sustained_homeostasis.py`. Deterministic re-runs write an
identical `data/results.json` (same SHA-256).

**Limitations / open risks**

- All results are bounded by declared caps: construct primary `N=24`, scaling
  `{16,24,32,40}`, period-50 schedule, horizon `T=100000`, `T_verify=2500`,
  out-of-target horizon 100, local patch offsets `-14..+10`. Bounded scans do
  not prove properties of other schedules, rings, resource shapes or
  backgrounds.
- The positive witness is a **declared non-ECA 4-state radius-3 construct**;
  no claim is made that Rule 54 or any ECA implements it. The declared
  construct background is trivial all-zero, so non-trivial background-phase
  fluctuations are vacuous; resource species are only `M`/`P`.
- The external schedule (resource arrival and perturbation timing) is imposed
  by the environment; the endogenous claim concerns the construct's internal
  state-conditioned refusal/repair/shedding response, not control over when
  the environment supplies resources.
- The repair basin is bounded: out-of-target deletion leaving `<=1` `S` is an
  explicit non-restoration obstruction; only single-boundary deletion, interior
  hole and left-overgrowth perturbation classes were certified.
- Rule-54 statements are bounded to the declared Stage-A caps; the bounded
  `refuted` verdict is not a universal impossibility theorem for all CA rules,
  backgrounds or organizations.
- No biological-agency, actual-life, physical-thermostat/hardware,
  physical-constant, completed-theory-of-regulation or absolute
  "first thermostat in the universe" claim is made.

**Next step (conjectural):** test whether the same certified long-horizon
recurrence/induction and event-lookup method extends to a multi-organization
or composite construct with a moving/translated block (requiring a translation
shift in the recurrence relation), to non-trivial temporal-cycle backgrounds,
and to a bounded-state minimal-condition theorem connecting the required
internal-state variety (run length 2 vs 3) to the disturbance/repair classes.
