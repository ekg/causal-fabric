# Round-11 lane A5 — intrinsic boundaries and identifiability limits

Lane owner: `round11-intrinsic-boundaries`. Owned files:
`experiments/round11_intrinsic_boundaries/` and
`tests/test_round11_intrinsic_boundaries.py`.

All evidence in this lane is **exact integer / Boolean / `Fraction` arithmetic
over bounded, explicitly declared finite presentations and caps**. There is no
floating point, no random sampling, and no wall-clock dependence anywhere.

Status labels: **proved** (explicit argument plus exact finite checks inside the
declared caps), **refuted** (explicit finite counterexample to a stated naive
claim), **conjectural** (clearly marked, no asymptotic claim). Bounded scans are
never reported as asymptotic theorems.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round11_intrinsic_boundaries.run_all
python3 -m pytest -q tests/test_round11_intrinsic_boundaries.py
```

- `core.py` — ECA/ring primitives, rule-derived periodic-background
  enumeration, exact basin sizes, background selection table, circular hulls,
  spacetime defect components, exact Moore minimization, economy profiles,
  block-time moving-frame boundary transducers (`shrink_block`,
  `block_frame_transducer`).
- `criteria.py` — the three candidate intrinsic criteria `C1`, `C2`, `C3`
  (`symmetry_defect_report`, `causal_state_report`,
  `objective_minimizers`, `objective_weight_regions`,
  `static_partition_objective`).
- `experiments.py` — the five declared presentations and the named experiments
  `e1`..`e8`.
- `run_all.py` — deterministic driver writing `data/results.json` and
  `manifest.json` (SHA-256 of results, all owned sources, notes, claims, test).
- `data/results.json` — all exact numbers quoted below (~278 KB).
- `notes.md`, `claims.tsv`, `tests/test_round11_intrinsic_boundaries.py`.

`run_all` takes about 10 s on the development machine and writes nothing
outside this lane.

## 1. Model and conventions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`.
- **Ring:** cell `i` is bit `i` of an integer, cell `0` leftmost, synchronous
  radius-one update with neighbours `i-1, i+1 mod N`.
  `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right by `s > 0`).
- **Periodic background (rule-derived):** a temporal cycle of `F_R` on the
  `p`-ring whose words all have minimal spatial period exactly `p`, with
  `p <= 14` and cycle length `L <= 14`. Recorded as
  `(p, L, shift_s, base_word, word_cycle)`; `shift_s` is the shift with
  `F_R(w) = shift_s(w)` when the cycle is a spatial-shift orbit and `None`
  otherwise (the Rule-54 ether `0001` is a general 4-cycle, not a shift orbit).
  Orbits are deduplicated by the canonical rotation of the least word. For a
  shift orbit the temporal cycle visits `L = p/gcd(p,s)` of the `p` rotations
  (e.g. the 7 even shifts of the ether); the *shift closure* of the cycle used
  for basin accounting is the full set of `p` rotations.
- **Background family on a presentation ring `N`:** the admissible orbits are
  those with `p | N`, together with **every** placement `ring_shift in 0..p-1`
  and **every** temporal phase `temporal_phase in 0..L-1`
  (`B_t = shift_{ring_shift}(tile(word_cycle[(temporal_phase+t) mod L]))`).
  Placement and temporal phase are explicitly part of the family because they
  are gauge parameters of the background (Section 6).
- **Declared background selection rule** (uses only the rule, the enumerated
  family, the declared initial row and the horizon): minimise the exact maximum
  defect size `max_t |X_t XOR B_t|` over the horizon; ties break on
  `(p, base_word, ring_shift, temporal_phase)`. No background word is hardcoded
  anywhere; the initial rows of the presentations are declared initial
  conditions, not backgrounds.
- **Defect support:** `D_t = {i : X_t[i] != B_t[i]}` (exact XOR).
- **Moving window (block frame):** `(w, q, d)` with `|d| <= q`; the window at
  block time `k` covers `[a + d*k, a + d*k + w - 1]`. The exact causal
  interface over `q` steps is `2q` bits: `q - d` cells on the left
  (offsets `d-q .. -1`) and `q + d` on the right (offsets `w .. w+d+q-1`).
  The transducer state is the window word, the transition is `q` exact rule
  steps on the `(w + 2q)`-bit block keeping the central `w` cells, and the
  readout is one of `word` (`w` bits), `edge` (1 port for `w = 1`, 2 ports
  otherwise), `leading` (rightmost bit) or `trailing` (leftmost bit).
- **Economy profile** (Round-9 object-theory D2 convention, no scalar total):
  `(q_states, state_bits = ceil(log2 q), clock_bits = ceil(log2 q_block),
  input_bits_per_step, output_bits_per_step, transition_entries = q*2^in,
  program_bits = entries*state_bits + q*out_bits)`.
- **Caps** (`results.json["caps"]`): `background_p_max = background_l_max = 14`;
  C1 `width_cap = 16`, `q_cap = 8`, `d_cap = 4`, `min_checks = 2`; C2 depths
  `0, 1, 2` with full past-word quotients computed when `4k+1 <= 9`;
  C3 `width_cap = 8`, machine entries `2^w * 2^(2q) <= 262144`, rational
  `gamma` grid `{0, 1/2, 1, 3/2, 2, 3}`, `beta` grid `{0, 1}`; static partition
  objective `N = 5`, `horizon = 3`, `beta in {0, 1/2, 1}`.

## 2. The three candidate intrinsic criteria

### C1 — symmetry-defect criterion (no window shape assumed)

Given a declared presentation `(R, N, X_0, T)` and the selected background
trajectory `B_t`:

1. `D_t = {i : X_t[i] != B_t[i]}` — the exact breaking of the
   spacetime-translation symmetry `X_t = shift_{s t}(w)` of the background.
2. **Defect support:** the sites of `D_t`.
3. **Spacetime defect components:** connected components of
   `{(t, i) : i in D_t}` under causal adjacency `(t,i) ~ (t+1,j)` iff
   `|i - j| <= 1 mod N`.
4. **Intrinsic object boundary at time `t`:** the minimal *circular* arcs
   containing the component's sites at time `t` (`circular_hull`); the arc
   **width** is the intrinsic boundary size, the arc **endpoints** are the
   intrinsic boundaries. Ties (two or more equally long complement gaps) are
   recorded, not resolved (Section 7, W5).
5. **Rigidity:** a component is *eventually rigid* iff there are
   `q <= q_cap`, `|d| <= min(d_cap, q)` and an onset `t0` with
   `S_{t+q} = shift_d(S_t)` for all `t in [t0, t_hi - q]` and at least
   `min_checks` verified steps; the search takes the smallest `q`, then the
   smallest `|d|`, then the smallest onset. *Localized* iff every hull width is
   at most `width_cap` (plus the same test on the steady part).
6. **Intrinsic constant window:** align the steady supports into the comoving
   frame (`s -> s - d*k`); the per-phase widths `w_r` and anchors `a_r` give the
   minimal constant-width window `w = max_r w_r` with anchor `min_r a_r`.
7. **Frames:** lab velocity `d/q`; for a shift background also the ether-frame
   residue `(d - s*q) mod p` (phase-locked iff `0`).

### C2 — causal-state / domain-partition criterion

Depth `k >= 0`, site `(i, t)` with `t + k <= T`, declared presentation
`(R, N, X_0, T)`:

- **declared sufficient past:** the `(4k+1)`-bit row word `X_t[i-2k .. i+2k]`;
- **declared future readout:** the `(2k+1)`-bit word `X_{t+k}[i-k .. i+k]`;
- **local causal state:** the equivalence class of the past word under its
  future readout (class label = the future readout word; the class is the
  fibre of the exact map `shrink(., k)` over the full past-word space when
  `4k+1 <= 9`);
- **domain partition** at time `t`: partition of sites by causal state; a
  **domain wall** at cut `c` is a pair of adjacent sites with different causal
  states; with a background, the **causal-state defect** is
  `{i : class(i,t) != class_bg(i,t)}` and the **residual wall** set is the
  symmetric difference of the object and background wall sets.

### C3 — declared objective minimization

- **Object boundary family:** all frames `(q, d)` in a declared list, widths
  `w <= 8`, anchors in a declared range, readout in a declared set. Declared
  objective (never collapsed to a single scalar claim, all weights declared):
  `J(F; beta, gamma) = state_bits(F) + beta * input_bits_per_step(F)
  + gamma * max_leak(F)`, where `max_leak` is the declared leak: for each block
  phase `r`, translate the defect cells at all lab times `t = r + k q` by
  `-d*k` into the window frame and count those outside `[a, a+w-1]`; take the
  max over phases.
- **Subsystem boundary family (static, Round-9 combined cost):** open chain of
  `N = 5` cells with zero padding, all `2^5` initial rows, contiguous
  partitions `P` into `k` blocks; block `w` has state `x in {0,1}^w`, inputs
  `(u_L, u_R)`, readout = edge pair, and exact `horizon`-step behavioral class
  count `q_T(w)`; declared
  `J(P; beta) = sum_blocks ceil(log2 q_T(w_i)) + beta * 2 * (k - 1)`.

## 3. Exact results: background families and presentations

Background families (`p <= 14, L <= 14`, exact functional-graph cycle
decomposition per `p`-ring):

| rule | orbits | shift orbits |
|---|---:|---:|
| 110 | 12 | 5 |
| 54 | 25 | 6 |
| 184 | 353 | 353 |
| 30 | 7 | 5 |

Discovered backgrounds and selected background per presentation:

| presentation | rule | `N` | `T` | admissible orbits | selected `(p, L, shift_s, ring_shift, temporal_phase)` | `max_defect` | phase ties |
|---|---:|---:|---:|---:|---|---:|---:|
| `r110_glider_a` | 110 | 280 | 30 | 7 | `(14, 7, 10, 1, 0)` ether | 5 | 7 |
| `r110_stationary` | 110 | 280 | 30 | 7 | `(14, 7, 10, 1, 0)` ether | 10 | 7 |
| `r54_glider` | 54 | 88 | 20 | 10 | `(4, 4, None, 1, 2)` `0001`-cycle | 2 | 1 |
| `r184_car` | 184 | 24 | 12 | 71 | `(1, 1, 0, 0, 0)` all-zero | 1 | 1 |
| `r30_spread` | 30 | 84 | 24 | 6 | `(1, 1, 0, 0, 0)` all-zero | 28 | 1 |

The discovered canonical ether base word is `00100110111110`, a rotation of
the Round-9 ether `00010011011111` (same orbit, `p = 14`, `L = 7`,
`shift_s = 10`). Selection margins are wide: `r110_glider_a` ether `max_defect
= 5` versus `107` for the next family member (`p = 4`); `r54_glider` `2`
versus `20`; `r184_car` `1` versus `1` for the `p = 12` one-sparse orbit
(tie broken lexicographically, and the defect is identical).

Exact basin sizes on each background's own `p`-ring (shift closure of the
temporal cycle): Rule-110 ether `8442 / 16384` (this independently reproduces
Round-9's reported `8442/16384`), Rule-54 ether `8 / 16`, Rule-184 all-zero
`1 / 2`, Rule-30 all-zero `2 / 2` (state `1` flows into `0` under Rule 30),
Rule-30 alternating fixed point `2 / 4`. Basin sizes on different `p`-rings
are not comparable, which is why they are reported as evidence only and the
selection rule is the exact max-defect rule.

## 4. Exact results: C1 on the five presentations

| presentation | components | main component `time range` | rigid `(q, d)` | onset / checks | phase widths | constant window | lab velocity | ether residue |
|---|---:|---|---|---:|---|---:|---|---:|
| `r110_glider_a` | 2 | `[0,30]`, 107 cells | `(3, 2)` | 3 / 25 | `{0:4, 1:5, 2:7}` | 7 (anchors `152,151,150`) | `2/3` | `0` (phase-locked) |
| `r110_stationary` | 1 | `[0,30]`, 215 cells | `(7, 0)` | 2 / 22 | `{13,14,8,9,11,12,11}` | 14 | `0/7` | `0` (phase-locked) |
| `r54_glider` | 1 | `[0,20]`, 42 cells | `(1, 1)` | 0 / 20 | `{0:2}` | 2 (anchor `1`) | `1/1` | `1` |
| `r184_car` | 1 | `[0,12]`, 13 cells | `(1, 1)` | 0 / 12 | `{0:1}` | 1 (anchor `0`) | `1/1` | `0` |
| `r30_spread` | 1 | `[0,24]`, 352 cells | none | — | — | — | — | — |

Notes.

- **Intrinsic hull boundary is phase-dependent.** For `r110_glider_a` the
  minimal hull width is `4, 5, 7` across the three block phases, so the C1
  boundary is *not* a constant-width object; the minimal constant-width window
  is `7`, determined by the widest phase. Round-9's declared species spans
  `[4, 5, 7]` are reproduced exactly (same multiset for
  `r110_stationary`).
- **`r110_glider_a` has two components**: a transient component at `t = 0..2`
  (6 cells, not rigid) and the steady glider (`onset = 3`). The transient is
  split off by the causal-adjacency decomposition, not by a window shape.
- **Negative control (`r30_spread`).** With the rule-derived background `0`,
  the single-seed defect spreads with hull widths `1, 3, 5, ..., 49` (width
  `2t+1` up to horizon 24); no component is localized (`width_cap = 16`) and
  none is rigid. With the alternating background the defect also spreads.
  Hence the C1 criterion reports "no object" for Rule 30 inside the caps; the
  background-deviation criterion alone is not an object detector on a chaotic
  presentation.
- **Ether-frame content.** `(q, d)` is the gauge-invariant object content.
  For the Rule-110 glider `(d - s q) mod p = (2 - 30) mod 14 = 0`, i.e. the
  defect pattern is phase-locked to the discovered ether; for `r54_glider`
  the residue is `1 mod 4` (the Rule-54 ether has no spatial shift, so the
  glider genuinely moves through the background words).

## 5. Exact results: C2 on the five presentations

**Theorem (C2 dilation identity; proved and exactly verified).** For depth
`k >= 0` and `k <= t <= T-k`,
`cs_defect_k(t) = {i : class_k(i,t) != class_k^bg(i,t)} = D_{t+k} + [-k, k]`
(the `k`-dilation of the defect support at time `t + k`). Reason: the class
label is the future readout `X_{t+k}[i-k .. i+k]`, which differs from the
background readout iff that window meets `D_{t+k}`. Exact check:
`dilation_identity_mismatches = 0` for all five presentations and all
`k in {0, 1, 2}` (15 exact checks).

**Proposition (residual walls; proved and exactly verified).**
(i) At `k = 0` the causal state is the single bit `X_t[i]`, so the residual
wall set equals the boundary cut set of the defect support,
`{c : (c in D_t) != (c+1 in D_t)}`: exact, `0` mismatches on all five
presentations.
(ii) At `k >= 1` the residual wall set is *not* the boundary of the dilated
defect (multi-bit labels: XOR of indicators differs from indicator of XOR).
Exact mismatch counts at `k = 1, 2`:
`r110_glider_a 30/29`, `r110_stationary 30/29`, `r54_glider 20/19`,
`r184_car 12/11`, `r30_spread 24/23`.

**Negative result (plain domain walls without a background reference).** In a
periodic medium the plain domain-wall field is saturated and selects nothing:

| presentation | plain walls at `t=0` (background) | plain walls at `t=0` (object) | residual walls at `k=1`, `t=0` |
|---|---:|---:|---:|
| `r110_glider_a` | 120 / 280 | 122 / 280 | 0 |
| `r110_stationary` | 120 / 280 | 120 / 280 | 4 |
| `r54_glider` | 44 / 88 | 44 / 88 | 0 |
| `r184_car` | 0 / 24 | 2 / 24 | 4 |
| `r30_spread` | 0 / 84 | 2 / 84 | 6 |

At `k >= 2` the wall field is `280/280` (`r110_glider_a`) and `88/88`
(`r54_glider`): the criterion has no localizing power on a periodic background
unless the background wall field is subtracted. On the *uniform* Rule-184
background the background wall field is empty, which is why the plain
domain-wall criterion coincides with the defect boundary there.

**Causal states are strictly coarser than the past word** (exact fibres of the
past-word map, `4k+1 <= 9`):

| rule | `k=1`: 32 pasts | `max fiber` | `k=2`: 512 pasts | `max fiber` |
|---|---:|---:|---:|---:|
| 110 | 8 classes | 9 | 31 classes | 38 |
| 54 | 8 classes | 7 | 29 classes | 53 |
| 184 | 8 classes | 7 | 28 classes | 76 |
| 30 | 8 classes | 4 | 32 classes | 16 |

## 6. Exact results: C3 declared objective minimization

### 6.1 Object-window objective (word readout)

`gamma` grid exact `Fraction`s, `beta = 0`:

| presentation | `gamma = 0` | `gamma = 1/2` | `gamma = 1` | `gamma = 3/2` | `gamma = 2` | `gamma = 3` |
|---|---|---|---|---|---|---|
| `r54_glider` | `w=1`, leaks `{1,2,21,22}`, 12 minimisers | `w=1`, leak 1, 3 minimisers (`J=3/2`) | `w in {1,2}`, leaks `{0,1}`, 4 minimisers (`J=2`) | `w=2`, leak 0, unique | `w=2`, leak 0, unique | `w=2`, leak 0, unique |
| `r184_car` | `w=1`, leaks `{0,1,12,13}`, 10 minimisers | `w=1`, leak 0, unique | `w=1`, leak 0, unique | `w=1`, leak 0, unique | `w=1`, leak 0, unique | `w=1`, leak 0, unique |
| `r110_glider_a` | `w=1`, leaks `{4,5,15,16,22,23}`, 45 minimisers | `w=1`, leak 4, 8 minimisers | `w in {1,2,3}`, leaks `{2,3,4}`, 11 minimisers | `w=3`, leak 2, unique | `w in {3,5,7}`, leaks `{0,1,2}`, 3 minimisers | `w=7`, anchor 150, leak 0, **unique** |

- The **weight threshold is exact**: for `r54_glider`, `w=1` (state_bits 1,
  leak 1) has `J = 1 + gamma` and `w=2` (state_bits 2, leak 0) has `J = 2`;
  they tie at `gamma = 1`, `w=1` wins for `gamma < 1`, `w=2` for `gamma > 1`.
  For `r110_glider_a` the selected width grows monotonically in `gamma`
  (`1 -> 3 -> 7`), ending at the leak-0 C1 constant window.
- For `r184_car` the objective-minimising boundary is the **defect support**
  `w = 1` (unique for every `gamma >= 1/2`); Round-9's declared
  causal-precondition window `w = 2` is *never* selected by `J` because it pays
  `state_bits = 2`. The C1 hull width and the C3 boundary therefore agree
  exactly for Rule 184.
- For `r110_glider_a`, `gamma = 3` selects the unique leak-0 frame
  `(q=3, d=2, w=7, anchor=150)` — exactly the C1 intrinsic constant window
  width 7 with the smallest anchor. `beta = 1` keeps this unique (the coarser
  clock frame `(6, 4)` would tie at `beta = 0` for the widths where it is
  admissible; see 6.3).
- `(state_bits, max_leak)` Pareto frontier for `r110_glider_a`
  (word readout): `(1,4), (2,3), (3,2), (5,1), (7,0)` in
  `(w, state_bits, leak)`; the leak-0 point is unique. `108` exact rational
  `gamma` breakpoints at `beta = 0`.
- `gamma = 0` makes the objective state-cost only: the minimisers are
  width-1 windows that cover almost none of the defect (leak up to 23), i.e.
  a cost-only criterion selects a boundary that is *not* the object.

### 6.2 Static subsystem-boundary objective (N = 5, horizon 3)

Exact `q_T(w)`: rules 110, 54, 30 give `2^w` for `w = 1..5`
(`2, 4, 8, 16, 32`); rule 184 gives `2, 4, 8, 15, 27` (non-powers of two).
`state_bits(w) = w` for all four rules; **0 subadditivity failures** over all
16 partitions per rule (`64` profiles).

- `beta = 0`: all `16 / 16` partitions tie at `state_bits = 5`
  (`15` nontrivial minimisers) — the interface is free and every partition is
  a gauge-equivalent optimum.
- `beta in {1/2, 1}`: the unique minimiser is the undivided region `[5]` for
  all four rules (`0` nontrivial optima): the additive combined boundary cost
  collapses (Round-9 P5 reproduced on the lane rules).
- Hence this declared subsystem-boundary objective is *vacuous* both at
  `beta = 0` (everything ties) and at `beta > 0` (no cut).

### 6.3 Readout-encoding dependence (C3 degeneracy)

The readout is a declared observation port, and it changes the selected
boundary. `r54_glider`, intrinsic frame `(1,1)`, `anchors {0,1}`, widths
`1..4`: with the `leading`-bit readout `state_bits = 1` for **every** width
`1..4` (8 entries each), so at `gamma >= 1/2` all of `w = 2, 3, 4`
(`leading`) tie with `w = 1` (leak 1) and with `w=2, 3, 4` leak 0: the width is
**not identifiable** under that readout. With the full `word` readout
`state_bits = w` and the `gamma = 1` threshold selects `w = 2` (Section 6.1).
Same pattern for `r184_car`: `leading` readout gives `state_bits = 1` for
`w = 1..4`, so at `gamma = 0` and `gamma = 2` there are 7 minimisers
(`(1, word/edge/leading/trailing, 0)` and `(2/3/4, leading, 0)`).

## 7. Gauge symmetries and identifiability limits

### 7.1 Exact gauge symmetries of the declared cost profile / criterion

1. **Translation gauge (proved exact check).** Jointly shifting the
   presentation and the frame anchor by `s in {0, 3, 7, 14, 28}` on the
   280-ring: the defect supports are exact shifts of each other, all hull
   width sequences are equal, and the transducer profile SHA-256 is identical
   (`5a181bbf...`). The absolute anchor is not identifiable.
2. **Background-phase gauge (proved exact check).** Of the `14 * 7 = 98`
   placements of the ether orbit, **7** attain the minimal `max_defect = 5`:
   `(ring_shift, temporal_phase) in {(1,0), (3,4), (5,1), (7,5), (9,2),
   (11,6), (13,3)}`. All seven produce the *identical* defect-size sequence
   `3,3,5,3,3,5,...` and hull-width sequence `4,5,7,4,5,7,...`. The absolute
   background phase is a 7-fold gauge degeneracy; only the relative residue
   `(d - s q) mod p` (here `0`) is invariant.
3. **Frame-clock gauge.** Same velocity, coarser block time:
   `r110`, `(q, d) = (3, 2)` versus `(6, 4)` at the same width have equal
   `state_bits` (`2` vs `2` for `w = 2`; `3` vs `3` for `w = 3`) and equal
   leak, but `transition_entries` `256` vs `16384` (`w = 2`) and program bits
   `520` vs `32776`. The objective `J` with `beta = 0` cannot see the clock
   granularity; `beta > 0` separates it (`input_bits_per_step` `6` vs `12`).
4. **Reflection gauge.** Replacing `d -> -d` at `w = 2, q = 1` leaves the
   profile *identical* for all four rules with the `word` or `edge` readout
   (including the asymmetric rules 184, 54, 110): the economy profile cannot
   identify the direction of motion. With `leading`/`trailing` readouts the
   reflection is detected for the asymmetric rules (`q_states` `2` vs `4`) and
   stays invisible for the reflection-symmetric Rule 90 (`2` vs `2`).

### 7.2 Finite identifiability witnesses

- **W1 — window width / anchor bundling (Rule 184 car).** Every width
  `w in {1, 2, 3, 4}` admits an anchor with `leak = 0` (width 1 needs anchor
  `0`; widths `>= 2` admit anchors `-1` and `0`). Width-2 anchors `-1` and
  `0` have identical profiles (`q = 4`, 16 entries, `program_bits = 40`) and
  identical `leak = 0`. Hence neither behaviour nor cost identifies the window
  width or its offset; `w = 1` is retained only by the cost minimum and
  `w = 2` only by the Round-9 causal-precondition convention.
- **W2 — background dependence of the C1 verdict.** Same presentation
  `r110_glider_a` with the rule-derived all-zero background: `max_defect =
  163`, `20` components, no localized rigid component (best component max hull
  width `277`). With the selected ether background the same row yields a
  localized rigid `(q, d) = (3, 2)` object. Same for `r184_car` with the
  rule-derived all-one background: `max_defect = 23`, one component, best hull
  width `23`, verdict "no object". The background is an *input* selected by a
  declared rule, not a consequence of the object criterion.
- **W3 — objective-weight dependence.** Section 6.1: the Rule-54 boundary is
  `w = 1` for `gamma < 1` and `w = 2` for `gamma > 1` (exact tie at
  `gamma = 1`). For `r110_glider_a` the selected width is `1` (`gamma <= 1/2`),
  `3` (`gamma = 3/2`), `{3,5,7}` (`gamma = 2`) and `7` (`gamma = 3`).
- **W4 — cost-profile collision.** Rule 184 `w = 1`, `edge` readout, moving
  `(q, d) = (1, 1)` and static `(q, d) = (1, 0)` have the *identical* profile
  `(q=2, state_bits=1, clock_bits=0, in=2, out=1, entries=8, program=10)`,
  while `max_leak` is `0` versus `12`. The cost profile alone cannot separate
  the moving object from the transient static region (Round-9 OT-14, here with
  the explicit leak separation).
- **W5 — hull non-uniqueness.** `sites = {0, 3}` on `N = 6`: two maximal
  complement gaps of length 2, so two minimal arcs `[0, 4]` and `[3, 4]`
  (`tie = true`). For `{0, 2}` the hull `[0, 3]` is unique. Hence the global
  circular hull does not decompose a multi-object configuration; the causal
  component decomposition does (two components of one cell each for two cars).
- **W6 — causal depth ambiguity.** Section 5: `cs_defect_k` is the `k`-dilation
  of `D_{t+k}`; at `k = 0` the boundary is the defect hull boundary, at
  `k >= 1` it is smeared by `+-k` cells and the residual-wall set is not the
  dilated boundary (exact mismatch counts).
- **W7 — readout-encoding dependence.** Section 6.3: with the `leading`-bit
  readout `state_bits = 1` for all widths, so the width is unidentifiable; the
  `word` readout restores identifiability of the width via `state_bits = w`.
- **W8 — causal-state blindness.** For every rule and `k in {1, 2}` the fibre
  of the background past word contains distinct past words (defects) with the
  same causal state. E.g. Rule 184, `k = 1`: the past word `00010`
  (`past_word = 8`, a car one site ahead of the centre) maps to the future
  readout `000`, identical to the empty background. A depth-`k` causal state
  cannot see such defects; the past word is not recoverable from the causal
  state.

### 7.3 What an intrinsic criterion can and cannot identify

**Can identify** (invariant under the declared gauges and verified exactly):

- the defect support relative to a *specified* background trajectory, the
  spacetime defect component decomposition, and the causal-state class field;
- the rigidity data `(q, d)` of a localized component, its phase-resolved
  intrinsic hull widths, the minimal constant-width window containing it, and
  the ether-frame residue `(d - s q) mod p`;
- the set of objective minimisers for a *declared* objective with exact
  rational thresholds, and the Pareto frontier in `(state_bits, leak)`.

**Cannot identify** from behaviour/cost alone (explicit witnesses):

- the absolute anchor (translation gauge, W1/7.1-1);
- the background phase (7-fold degeneracy, 7.1-2);
- the window width and offset within the leak-0 family (W1);
- the direction of motion from the economy profile with `word`/`edge` readout
  (7.1-4);
- the object-vs-collection decomposition from the global hull (W5);
- the boundary without a declared weight `gamma` (W3) or declared readout
  (W7);
- which background is "the" background (W2);
- defects inside the causal-state fibre (W8) and defects at distances inside
  the causal depth `k` (W6).

## 8. Honest synthesis

**Strongest defensible claim (proved, bounded exact).** Given a declared ECA
rule, a declared finite ring presentation and the rule-derived background
family with the declared max-defect selection rule, the C1 symmetry-defect
criterion constructs object boundaries without assuming any window shape: it
returns the defect support components, their minimal circular hulls, an exact
rigid-translation certificate `(q, d)` and the minimal constant-width
containing window, and on Rules 110, 54 and 184 it reproduces the Round-9
discovered objects exactly (`(3,2)`, `(7,0)`, `(1,1)`, `(1,1)`), while on the
Rule-30 control it reports no localized object. The C2 causal-state criterion
is *exactly* the `k`-dilated defect support (proved identity, 0 mismatches)
and at `k = 0` its residual walls equal the C1 hull boundary cut set; without a
background reference, domain walls are saturated on any non-uniform background
and localize nothing. The C3 objective yields the C1 window at high leak weight
(`gamma = 3` for `r110_glider_a`, unique leak-0 minimiser; exact threshold
`gamma = 1` for `r54_glider`) but a width-1 non-covering window at
`gamma = 0`; the static partition objective is vacuous at `beta = 0` (all 16
partitions tie) and collapses at `beta > 0` (unique no-cut optimum).

**What is refuted.** (a) That the additive combined boundary cost selects
nontrivial subsystem boundaries (all four rules, `N = 5, T = 3`).
(b) That a background-free domain-wall criterion selects object boundaries in
a periodic medium (saturated wall fields, residual walls vanish at `k >= 1`).
(c) That the declared economy profile identifies the frame speed, the clock
granularity, the direction of motion (`word`/`edge` readout), or the window
width/offset (W1, W4, 7.1-3/4, W7).
(d) That the causal-state quotient preserves the past word or the defect
support (fibre witnesses W8, dilation `k`-ambiguity W6).

**Remaining open problem (no asymptotic claim).** Deriving intrinsic object
boundaries *without* a declared background family, a declared observation
readout, a declared objective weight and a declared causal depth. Every
criterion tested here depends on at least one of those declarations, and the
explicit witnesses show that changing the declaration changes the selected
boundary. The sharpest surviving obstruction is W2 (the same spacetime row
yields "object" or "no object" depending on which rule-derived background is
declared) and W1/W7 (leak-0 defect containment is shared by a family of
widths, and the readout can collapse the state cost so that all widths tie).
Whether a background-free, readout-free, weight-free criterion exists — and
what exactly it would have to identify — is left open. Bounded scans at
`p <= 14`, `N in {24, 84, 88, 280}`, `T <= 30`, widths `<= 8` and depths
`<= 2` are evidence inside the declared caps, not a general theorem.

## 9. Limitations and open risks

- All scans are exact but bounded: `p <= 14`, `L <= 14`, five declared
  presentations, `T <= 30`, C1 caps `(16, 8, 4)`, C2 depths `0..2`,
  C3 widths `<= 8` and machine entries `<= 262144` (`q <= 6`), static
  `N = 5, T = 3`. No exponent, asymptotic, or universality claim is made.
- The C2 causal-state definition uses a declared *sufficient past*
  `X_t[i-2k..i+2k]` and a declared *future readout* `X_{t+k}[i-k..i+k]`; this
  is one exact operationalization of "local causal state". Another declared
  past/readout pair (e.g. the light-cone boundary word, or a block readout)
  gives a different quotient; the dilation identity is proved for *this*
  pair, and the qualitative conclusion (causal depth smears the boundary by
  `k` and merges pasts) is what we claim.
- `gamma` and `beta` are declared weights; the exact thresholds depend on the
  declared objective `J = state_bits + beta*input_bits + gamma*leak`. Other
  weights (e.g. charging `program_bits` or `transition_entries` directly, or a
  different leak norm) give different optima; the lane reports the exact
  thresholds and the Pareto frontier rather than a single winner.
- The block-time frame represents a rational velocity `d/q` only at block
  times; the leak is defined with phase alignment (declared), so a width-4
  block-time window can have `leak = 0` for the `r110_glider_a` object while
  the *all-lab-time* constant window needs width 7. Both numbers are reported
  (C3 leak, C1 constant window) and not conflated.
- The background enumeration is exact on the `p`-ring; basin sizes are computed
  only on each background's own `p`-ring (reported as evidence), so no claim of
  dominance beyond the declared max-defect selection rule is made.
- Rules 90, 204, 170 appear only as controls (reflection gauge, 7.1-4); the
  lane's positive experiments are Rules 110, 54, 184 and the Rule-30 negative
  control, as assigned.
- Primary-source novelty audit is owned by the Round-11 source-audit lane; this
  note makes no literature novelty claim.

## 10. Reusable API names for sibling lanes

- `core.py`: `eca_bit`, `ring_step`, `ring_word`, `word_to_int`, `shift_int`,
  `shift_word`, `min_spatial_period`, `canonical_rotation`, `bit_positions`,
  `enumerate_background_orbits`, `orbit_basin_size`, `tile_background`,
  `background_rows`, `background_selection_table`, `defect_masks`,
  `trajectory`, `circular_hull`, `spacetime_components`, `ceil_log2`,
  `moore_quotient`, `economy_profile`, `shrink_block`, `frame_external_offsets`,
  `block_frame_transducer`, `state_readout`, `readout_bits`.
- `criteria.py`: `symmetry_defect_report`, `causal_state_report`,
  `frame_leak`, `objective_value`, `objective_minimizers`,
  `pareto_minimal`, `objective_weight_regions`, `static_partition_objective`,
  `block_horizon_classes`.

## 11. Claim summary

Machine-readable ledger: `experiments/round11_intrinsic_boundaries/claims.tsv`
(IDs `IB-01`..`IB-16`; integration prefixes with the lane owner
`round11-intrinsic-boundaries`).


### Addendum (integration erratum, from sim-intrinsic `ADV-11`)

- The W2 background-dependence table additionally contains a third row not previously
  highlighted: `r184_car` under the alternating word `10` has `max_defect = 11`, one
  component, best hull width 21, and still no localized rigid object under `width_cap = 16`.
- The C3 skip note for `r110_stationary` was inaccurate as originally written; the
  declared machine entries at `q=7` are `2^w * 2^14` in `{32768, 65536, 131072, 262144}`
  for `w=1..4` (all `<=` the cap `262144`). The skip is a declared candidate-budget choice,
  not forced by the machine-entry cap.
