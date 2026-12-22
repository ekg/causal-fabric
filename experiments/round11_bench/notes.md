# Round-11 lane `bench` — deterministic exact finite ECA benchmark

Owner: `round11-bench`. Round: `11`.
Files: `experiments/round11_bench/`, `tests/test_round11_bench.py`.

Every number in `data/results.json` is produced by exact integer / Boolean
enumeration and deterministic LCG observation ensembles. **No floating point
is used anywhere.** All results are finite, bounded by the caps recorded in
`results.json["caps"]`, and are supporting evidence only; they never establish
asymptotic, completeness or continuum claims.

Reproduce (repository root):

```bash
python3 -m experiments.round11_bench.run_all
python3 -m pytest -q tests/test_round11_bench.py
python3 tools/verify_manifests.py
```

---

## 1. Conventions (definitional, `proved`)

* **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`.
* **Ring:** cell `i` is bit `i` of an integer, cell `0` leftmost, synchronous
  radius-one update with neighbours `i-1, i+1 mod n`;
  `shift_s(w)[i] = w[(i - s) mod n]` (pattern moves right for `s > 0`).
* **Open line:** zero-padded outside the stored width. A declared window
  horizon `T` needs initial padding covering the backward cone of radius `T`.
* **Pure-shift background:** word `w` of minimal spatial period `p <= p_max`
  with `F_R(w) = shift_s(w)`; temporal period `L = p / gcd(p, s)` (`L = 1`
  when `s = 0`). Phase formula: `F_R^t(w)[i] = w[(i - s*t) mod p]`.
* **Block-shift background:** `F_R^q(w) = shift_d(w)` with minimal `q >= 1`
  and `d mod p`; block phase formula `B_{t+q} = shift_d(B_t)`. This captures
  the Round-9 Rule-54 ether `0001` (`q = 2, d = 2`, temporal cycle length 4,
  `0001 -> 1011 -> 0100 -> 1110 -> 0001`), which is **not** a `q = 1`
  pure-shift background. Kinds recorded: `fixed_point`, `pure_shift`,
  `block_shift`, `temporal_cycle`.
* **Defect / object certificate:** relative to declared background trajectory
  `B_t`, `D_t = X_t XOR B_t`. A declared object certificate has `(t0, q, d)`
  with `D_{t+q} = shift_d(D_t)` for all checked `t`, nonempty `D_t`, cyclic
  span `<= span_max`, and moving window `W_t = [a_t, a_t + w - 1]` with a
  periodic integer schedule of block `q` and total displacement `d` per block.
  `spacetime_rigid` is the stronger property `X_{t+q} = shift_d(X_t)`; it is
  recorded separately. On a pure-shift background `q = 1` it coincides with
  `d - s q == 0 mod p` (`phase_locked`).
* **Velocities:** `velocity_lab = d/q`; `velocity_ether_frame =
  (d - (q/block_q)*block_d)/q` when `block_q | q`, otherwise `null` (the
  background pattern is not a spatial translate over `q` lab steps), and
  `phase_locked` iff the ether residue is `0 mod p`.
* **Block transducer:** sheared frame `Y_k[j] = X_{kq}[a_0 + d k + j]`,
  state = window word (`w` bits), input = `2q` exterior causal-cone bits
  (`n_L = max(0, q-d)`, `n_R = max(0, q+d)`), transition
  `delta(x,u) = shrink_row(u_L + x + u_R, rule, q)`, output = boundary layers
  when `w >= 2q` else edge ports. Quotient = exact Moore partition refinement
  over all `2^w` states and all `2^(2q)` inputs.
* **Collisions:** two rigid defect patches placed on a common background phase
  with positions aligned modulo the background period `p`, separated by a
  declared arc gap. Exact interaction is detected by the superposition identity
  `X_probe(t) = X_A(t) XOR X_B(t) XOR B_t` (isolated single-defect reference
  trajectories); the first violating time is the exact first interaction time.
  Trailing components are clustered with declared gap threshold and matched
  against the background's full species table by shape cycle and `q`-step
  displacement.

---

## 2. Declared caps

All caps live in `bench.py` (`CENSUS_CAPS`, `BLOCK_SHIFT_CAPS`,
`OBSERVATION_CAPS`, `OBJECT_SCAN_CAPS`, `CERTIFICATE_CAPS`, `TRANSDUCER_CAPS`,
`COLLISION_CAPS`, `HOLDOUT_CAPS`, `FAILURE_CAPS`) and are copied into
`results.json["caps"]`.

Panel: `[110, 54, 184, 30, 45, 22, 90, 0, 255]`.

* census `p_max = 14`;
* block-shift census `p_max = 4`;
* observation fit: ring 56, horizon 80, window `[40, 80)`, 4 trials, LCG seed
  20240917, stride 7919, weak-margin threshold `1/100`;
* object scan: backgrounds = observation-selected pure-shift background per
  rule + all block-shift census backgrounds with `p <= 4`; ring width
  `>= 96` and period multiple of `p`; `seed_len_max = 6`, `horizon = 30`,
  `span_max = 14`, `q_max = 12`, `min_rigid_checks = 10`;
* certificate: exhaustive offset scan for `q <= 3`, offset bound 16; canonical
  balanced schedule otherwise;
* transducer build: `q <= 3`, `w <= 8`; independent exhaustive table check for
  `2^w * 2^(2q) <= 8192`; quotient distinguishing-word holdout up to 64 class
  pairs per rule (sampled with declared stride when more pairs exist);
* collision probes: top 4 backgrounds per rule by velocity diversity/species
  count, top 2 species per background (velocity-diverse), arc gaps `[10, 20]`,
  ring width `>= 280`, horizon 48, classification tail 8, component gap 6;
* held-out species direct simulation: first 2 species per background; padding
  threshold: first species per background;
* failure controls: Rule-90 ring 64 seed 32 horizon 15; wrap ring 16 seed 8
  horizon 12; naive weight q_max 4; reduced caps horizon 2, `q_max = 2`,
  `seed_len_max = 4`, `min_rigid_checks = 3` (strict) vs `1` (permissive).

---

## 3. What is computed (exact evidence)

### 3.1 Background censuses (`proved`, bounded)

* Pure-shift census (`rules.census_backgrounds`), panel `p <= 14`:
  **397 candidates**, **61,166 checks, 0 failures**.
  Per rule (candidates, fixed points, shift backgrounds):
  110 (5,1,4), 54 (6,1,5), 184 (353,2,351), 30 (5,2,3), 45 (5,1,4),
  22 (7,2,5), 90 (14,2,12), 0 (1,1,0), 255 (1,1,0).
  Includes the Rule-110 ether `00010011011111` (`p=14, s=10, signed_s=-4,
  L=7`) and Rule-184 background `01` (`p=2, s=1, L=2`).
* Block-shift census (`bench.block_shift_census`), panel `p <= 4`:
  **232 checks, 0 failures**; kinds per rule include Rule-54 `0001`
  (`block_q=2, block_d=2`, temporal cycle 4) and Rule-54 `0011`
  (`q=1,d=2`), Rule-30 `0001` (`q=2,d=3`), Rule-45 temporal cycles.
* Minimal-period filtering is exact: the p=4 embedding `1010` of the p=2 word
  `10` has minimal period 2 and is excluded from the p=4 census.

### 3.2 Observation-based primary selection (`proved` for declared caps)

Deterministic LCG ensemble fit on the declared observation ring/window.
Selected pure-shift backgrounds:
110 `00010011011111` (p14,s10,L7, margin 187/1120), 54 `00010111` (p8,s5,L8,
margin 23/4480, **weak**), 184 `01` (p2,s1,L2, margin 47/1120), 30
`00001111010011` (p14,s5,L14, margin 39/4480, **weak**), 45 `00010111`
(p8,s6,L4), 22 `0` (p1,s0,L1), 90 `00011010110111` (p14,s5,L14, margin
1/1120, **weak**), 0 `0`, 255 `1`.
Weak-margin rules `[54, 30, 90]` are recorded as an aliasing/insufficient-cap
anomaly: on these rules the observation fit does not distinguish the top
candidate from the runner-up by a comfortable margin under the declared
ensemble.

### 3.3 Defect-window scans (`proved`, bounded caps)

33 declared backgrounds; **15,120 seeds tested, 2,802 accepted as rigid
defects, 697 seeds with empty defect at horizon, 0 scan failures**.
**204 species** discovered. Rules with species under caps: **45, 54, 110,
184**. Rules with **zero** species under all scanned backgrounds:
`[0, 22, 30, 90, 255]` (a bounded negative result, not a nonexistence claim).

Highlights: Rule-110 ether discovers the `q=3, d=2` glider (spacetime-rigid,
velocity_lab `2/3`, window width 7, exact minimum) and a `q=7, d=0`
spacetime-rigid bound state (width 15); Rule-54 `0001` discovers
background-relative moving defects `q=1, d = ±1` (10 species) and `q=4, d=0`
states; Rule-184 backgrounds discover `q=1` particles (`d=±1`); Rule-45 fixed
background `001` discovers one `q=12, d=12` rigid pattern. 18 of 204 species
are background-relative rigid but not spacetime-rigid (Rule-54 block-shift
backgrounds and Rule-54 pure-shift background with `d != s`); this is
recorded, not hidden.

### 3.4 Moving-window certificates (`proved`)

All 204 species certificates: **41,082 checks, 0 invariant failures**
(defect containment in the moving window, bounded minimal window-word period,
background trajectory phase, and `X_{t+q} = shift_d X_t` for the 186
spacetime-rigid species). For the 18 non-spacetime-rigid species the expected
ring-shift mismatches (463) are recorded separately as
`certificate_ring_shift_expected_mismatches_total`. Widths range 1–15; width
methods: `single_phase_exact` (`q=1`), `exhaustive_offset_scan` (`q<=3`), and
`canonical_balanced_schedule` (a declared upper bound for `q>3`).

### 3.5 Boundary transducers and quotients (`proved`)

147 transducers built under `q <= 3, w <= 8`:
**86,180 quotient-refinement consistency checks, 0 failures**;
**8,488 direct-trajectory block transition/readout checks, 0 failures**;
**58,704 exhaustive independent tuple-shrink table checks, 0 failures**;
quotient distinguishing-word holdout 142 class pairs (exhaustive when
`qstates*(qstates-1)/2 <= 64`, otherwise deterministic stride-127 sampling on
Rule-110 128-class quotients), **0 failures**. Output mode is `layers` when
`w >= 2q`, else `edges`; cost vectors record state count, alphabet size,
transition entries, build rule-evaluations, quotient states, `state_bits`,
input/output bits per block and per lab step.

### 3.6 Collision probes (`proved`, bounded)

56 probes, 56 `ok`, 3,248 checks, 0 failures; **8 collisions detected**:
* Rule-54 `0001`/`0111` head-on `q=1,d=1` vs `q=1,d=-1`: 4 probes,
  exact annihilation (`D_T = 0`, superposition identity broken at `t = 5, 6,
  10, 11`);
* Rule-184 background `01` head-on `q=1,d=1` vs `q=1,d=-1`: 2 probes,
  exact annihilation (`t = 6, 11`);
* Rule-110 ether `q=3,d=2` (`v=2/3`) vs `q=7,d=0`: 2 probes, interaction at
  `t = 21` and `t = 42`; outgoing component is **unclassified** against the
  declared species table (recorded anomaly; likely a composite/transient
  outside the bounded seed caps).
49 probes are `classified` (all trailing components matched to a species),
6 `annihilated`, 1 `ambiguous_time_varying_components` (Rule-45). No
collision probe hit the ring seam.

### 3.7 Held-out independent direct simulation (`independently reproduced`)

* Species holdout: independent tuple-based `rule_output` ring simulation on
  the first 2 species per background: **3,491 checks, 0 failures**.
* External baseline vectors: **138 checks, 0 failures**:
  Rule-110 ether `00010011011111` (`p14, s=10, signed_s=-4, L=7`, matches
  Round-9 values, word SHA-256
  `3f5e5a5f98ac0abdd6cce0f53f338c24003e6126a49b3abc3cf07adfd9025479`),
  Rule-54 `0001` temporal cycle `['0001','1011','0100','1110']` with
  `F^2 = shift_2` and not `q=1` pure shift, Rule-184 `10` (`s=1, L=2`).
* Random-row negative control: 216 deterministic LCG rows across the panel;
  census membership coincides exactly with the direct pure-shift definition:
  **459 checks, 0 failures** (27 random rows genuinely were pure-shift).

### 3.8 Failure cases, negative controls, aliasing

* **Rule-90 light cone:** single seed on the zero fixed point, ring 64,
  horizon 15: cyclic defect spans are exactly `1, 3, 5, ..., 31`;
  `first_span_exceeds_cap_time = 7` for `span_max = 14`; no localization
  certificate accepted; tuple direct simulation matches all 16 rows.
* **Wrapped ring vs padded line:** Rule-90 ring 16, seed cell 8, horizon 12:
  first ring-vs-open-line difference at `t = 8`, ring cell 0 (the seam);
  cells at distance `> t` from the seam agree in all 56 checked cases.
* **Padding threshold:** 13 holdout species windows: sufficient padding `T`
  reproduces the moving ring window on all 722 checks (0 failures); padding 1
  differs in **all 13** cases (first difference as early as `t = 2`).
* **Naive rigidity false positives:** the weight-only naive check (periodic
  defect weight under some `q <= 4` with no shape/position check) accepts
  **15** non-rigid seeds; witness: `seed_word = 1100` on Rule-110 ether with
  weight sequence `2,2,2,...` but span sequence `4,6,8,10,...` growing past
  the cap. Adding the span bound yields 0 naive false positives on this panel.
* **Cap-induced object vanishing / short-horizon false positives:** on the
  Rule-110 ether background, reduced cap `horizon=2, q_max=2` with
  `min_rigid_checks=1` produces 2 spurious species (`(q=2,d=0)` and
  `(q=2,d=1)`), while the strict reduced cap `min_rigid_checks=3` produces 0
  species; full caps produce 5 species. This documents both cap sensitivity
  and the necessity of `min_rigid_checks`.
* **Aliasing:** minimal-period alias rejected; 14 temporal-period alias groups
  (e.g. Rule-184 many words with the same `L`); 4 velocity alias groups with
  multiple distinct species per lab velocity (e.g. Rule-184 many shapes at
  `velocity_lab = 1`); 41 cross-background species aliases (same
  `species_sha256` discovered on different backgrounds, e.g. Rule-54 `0001`
  and `0111`, Rule-110 ether and `0111`); narrow-window leakage: all 13
  holdout species leak exterior defect cells at every width `w' < w`.
* **Collision anomalies:** 2 unclassified outgoing probes (Rule-110 ether),
  1 ambiguous component-count probe (Rule-45), 6 exact annihilations.

---

## 4. Limitations and honest scope

* Every count is bounded by the declared caps; changing `p_max`, seed caps,
  horizon, span, `q_max` or `min_rigid_checks` changes candidate and species
  counts (explicitly witnessed above).
* Observation-based primary background selection is an exact finite scoring
  rule on a deterministic LCG ensemble, not a physical dominance theorem;
  weak-margin selections (54, 30, 90) are flagged.
* Collision probes are small two-defect probes only; they are not a complete
  collision catalogue (that is the collision-catalogue lane). Outgoing
  classification is only against species under the declared seed caps.
* Non-spacetime-rigid background-relative objects are accepted as objects with
  an explicit flag, matching the Round-9 Rule-54 block-shift convention;
  window-word period can differ from defect period `q` and is recorded
  bounded-horizon.
* No asymptotic, completeness, universality, thermodynamic or continuum claim
  is made.

## 5. Next step

Feed the exact cost vectors (candidate counts, species counts, widths,
transducer sizes, interface bits, operation counts) and the failure/aliasing
witnesses into the Round-11 collision-catalogue, conservation and simulator
lanes as cross-checks; extend collision probes to declared multi-object
seeds and a wider species table when the collision-catalogue lane lands.
