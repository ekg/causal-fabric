# Round-13 lane A6 — intrinsic identifiability and composition

Lane owner: `round13-intrinsic-identifiability`. Owned files:
`experiments/round13_intrinsic_id/` and `tests/test_round13_intrinsic_id.py`.

All evidence in this lane is **exact integer / Boolean arithmetic over bounded,
explicitly declared finite presentations and caps**. There is no floating
point, no random sampling and no wall-clock dependence. Labels: **proved**
(exact argument plus exact finite checks inside the declared caps),
**refuted** (explicit finite counterexample to a stated naive claim),
**conjectural** (marked, no asymptotic claim). Bounded scans never imply
asymptotic claims.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round13_intrinsic_id.run_all
python3 -m pytest -q tests/test_round13_intrinsic_id.py
```

- `core.py` — ECA/ring primitives, rule-derived orbit enumeration, reflection
  symmetry test, gauge canonicalization, influence derivatives, block-frame
  transducer and Moore quotient (Round-9/11 descriptor).
- `segmentation.py` — reference-free placement library, maximal consistent
  domains, priority segmentation into exclusive/overlap/gap regions, oriented
  interface charges.
- `criteria.py` — gauge reports, intrinsic boundary criteria (influence cuts,
  chain partition transfer), local causal walls, decomposition witnesses,
  common-substring distinguishability, pangenome template graph / recurrent
  configuration graph costs and privileged-vs-full instance cost comparison.
- `experiments.py` — named experiments `e1`..`e6` and `build_results()`.
- `run_all.py` — deterministic driver writing `data/results.json` and
  `manifest.json` (hashes of results and all owned sources, notes, claims,
  test).
- `notes.md`, `claims.tsv`, `tests/test_round13_intrinsic_id.py`.

## 1. Model and conventions

- **Rule:** `f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`.
- **Ring:** cell `i` is bit `i` of an integer, cell `0` leftmost; neighbours
  `i-1, i+1 mod N`; `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right
  for `s > 0`). Open chains in the partition experiment are zero-padded.
- **Background orbit:** a temporal cycle of `F_R` on the `p`-ring whose words
  all have minimal spatial period exactly `p`; `L` is the temporal cycle
  length; a shift orbit has `F_R(w) = shift_s(w)` and `L = p/gcd(p,s)`; a
  general cycle stores its ordered `word_cycle` and `shift_s = None`.
  Library caps for the panel: `p_max = 14`, `l_max = 14`; controls use
  `p_max = l_max = 8`.
- **Gauge group `G_R`:** spatial translation, temporal phase, background
  phase; left-right reflection **only when `f_R(l,c,h) = f_R(h,c,l)` for all
  triples** (exact check). Rule 54, 90, 204, 0, 255, 51 are reflection
  symmetric; Rules 110, 184, 30, 170 are not (finite 3-cell witnesses in
  `e1`).
- **Placement of an orbit:** for a shift orbit a placement is
  `rho_abs mod p` with prediction
  `B_t[i] = base_word[(i - rho_abs - s*t) mod p]` (constant `rho_abs` in lab
  time for a fixed domain); for a general cycle it is `(idx_abs, rho_abs)`
  with `B_t[i] = word_cycle[(idx_abs+t) mod L][(i - rho_abs) mod p]`.
  `rho_abs`, `idx_abs`, the absolute lab time origin and the ring origin are
  gauge coordinates; only relative placements and rational kinematics are
  invariant.
- **Caps (`results.json["caps"]`):** `p_max = 14`, `l_max = 14`,
  `min_domain = 16` (`8` for Rule 184 because `N = 24`), shift-ether
  `N = 1120`, `T = 428`, window gauge `h = 8`, chain partition `N = 5`,
  `T = 3`, causal depths `{0,1}`, recurrence caps `q_cap = 8`, `d_cap = 4`,
  `min_recurrence_checks = 2`.

## 2. Definitions: intrinsic (gauge-invariant) criteria

### 2.1 Effective objects / domains and interfaces (`D1`)

Given a declared rule `R`, orbit library `O_R` within the caps, a finite
observation `X_0..X_T` on the `N`-ring, a time slice `t0`, a validation
horizon `h >= 0` and a minimum domain length `min_domain`:

1. For each placement `q = (O, pl)` let `A_q` be the set of sites `i` with
   `X_{t0+k}[i] = B^q_{t0+k}[i]` for all `0 <= k <= h` (the **support**).
   Placements with identical predicted `N`-ring rows over the window form one
   **prediction class**; every placement in it is recorded as an
   **explanation** (the exact observational-indistinguishability set on the
   declared footprint).
2. A **candidate phase domain** is a maximal circular run of support of length
   `>= min_domain`.
3. **Priority segmentation (declared parsimony convention):** order prediction
   classes by decreasing maximum candidate length (tie: class id). A class is
   **kept** if, after removing sites claimed by higher-priority classes, it
   still owns a circular run of length `>= min_domain`; kept classes claim all
   sites of their candidate domains. Sites covered by exactly one kept class
   are **exclusive phase regions**; sites covered by several are **overlap
   regions** (exact boundary-location ambiguity); sites covered by none are
   **gap/interface regions**.
4. A **phase interface** between consecutive exclusive regions `L` (left, lower
   cell index orientation) and `R` (right) is the interval between them
   together with the relative placement of their explanations. When both
   regions share a shift orbit,

       Q(L -- R) = phi_R - phi_L = (rho_L - rho_R) mod p

   in the phase coordinate `phi_q(i) = (i - rho) mod p`. `Q` is invariant
   under spatial translation and temporal phase; under reflection (only a
   declared symmetry) it flips sign. Around the ring the oriented charges
   telescope to `0 mod p`. For a general temporal cycle the relative placement
   is reported as `(delta_idx mod L, delta_rho mod p)`; no scalar `Q` is
   claimed.

The priority order is an explicit **declaration**, not a dynamical
consequence: all candidate domains and explanations are retained in the
certificate; changing the prior (e.g. smallest period first, or raw coverage)
changes which template is called vacuum (Section 5, W2).

### 2.2 Subsystem boundaries (`D2`)

- **Dynamical influence cut.** For ring cut `cut` between cells `cut` and
  `cut+1`, the update of cell `cut` depends on the across-cut neighbour iff
  `f(x[cut-1],x[cut],0) XOR f(x[cut-1],x[cut],1) = 1`; the update of cell
  `cut+1` depends on cell `cut` iff
  `f(0,x[cut+1],x[cut+2]) XOR f(1,x[cut+1],x[cut+2]) = 1`. A cut is a
  **zero-influence cut at time `t`** iff both dependencies are `0` for the
  observed local neighbourhood. It is a **universal zero-influence cut** iff
  both identities hold for all local neighbourhoods. Exact classification of
  all 256 rules: only `{0, 51, 204, 255}` (centre-only rules) admit a
  universal zero-influence cut.
- **Partition port-width certificate.** On an open chain `N = 5`, horizon
  `T = 3`, all `2^5` initial rows (zero padding) and all 16 contiguous
  partitions: a block prediction with **port width `b`** uses its own cells
  plus the observed exterior `b` cells on each side at every step. `b = 1`
  gives exact reproduction (0 mismatches) for every partition of every
  radius-one rule; `b = 0` (zero outside the block) gives positive mismatch
  for every nontrivial partition of Rules 110, 54, 184, 30, and zero only for
  the undivided one-block partition.

### 2.3 Composition / decomposability (`D3`)

- **Interface decomposability.** An interface `A --p--> B` is **elementary
  within the caps** if the segmentation at the declared slice has no
  intermediate exclusive phase domain of length `>= min_domain` between two
  interfaces whose composition reproduces the same relative placement; it is
  **composite / factored** if such an intermediate domain exists. For a
  separation/annihilation classification, a composite is **bound** iff the
  interface worldlines admit the same exact rigid recurrence `(q,d)` with
  bounded relative separation; **separating** if their exact velocities
  differ; **annihilating** if the interfaces meet and the trajectory becomes a
  single vacuum trajectory at an exact computed time.
- **Trajectory decomposition (composition not determined by trajectory).** A
  presentation is **decomposable in two ways** if two distinct sets of rigid
  templates (with exact `(q,d)` recurrences) both reproduce every observed
  row with zero mismatch. The trajectory alone then does not determine the
  grouping into elementary/composite objects.
- **Additive control.** For a GF(2)-linear rule (Rule 90) the superposition
  `F^t(s_a XOR s_b) = F^t(s_a) XOR F^t(s_b)` holds exactly; composition is
  determined by the linear generator, unlike the ambiguous nonlinear case.

### 2.4 Equivalence across representations (`D4`)

Two declarations are equivalent when related by `G_R`, with the background
phase absorbed by a placement `(rho_abs, idx_abs)` and the declared
readout/window gauge explicitly charged. `canonical_row_gauge` and
`canonical_trajectory_gauge` canonicalize under translation (and reflection
only for reflection-symmetric rules). The exact orbit/temporal invariance
check on the Rule-110 ether (`N = 14`) gives one canonical hash over all
`14` translations x `7` temporal phases = `98` combinations.

Positive recovery algorithms with exact finite certificates: orbit
enumeration; placement matching with explanation sets; priority segmentation
and charge extraction; influence-cut / partition-transfer tests; rigid
interval recurrence search; common cyclic substring lower bound on the
distinguishing footprint; exact template-graph and recurrent-configuration
graph encodings.

## 3. Exact results: gauge group, library and classification

- Background orbits (`p <= 14, L <= 14`): Rule 110 `12` (5 shift), Rule 54
  `25` (6), Rule 184 `353` (353), Rule 30 `7` (5). (Controls at
  `p <= 8, L <= 8` in `results.json`.)
- Reflection symmetry: Rule 54, 90, 204, 0, 255, 51 symmetric; Rule 110, 184,
  30, 170 not symmetric. First 3-cell mismatch witnesses are recorded for
  asymmetric rules (e.g. Rule 110 flips the local triple ordering).
- Universal zero-influence cut rules over all 256 ECA rules: `{0, 51, 204,
  255}` exactly (centre-only rules). No panel rule (110, 54, 184, 30) has a
  universal subsystem cut.
- Ether translation/temporal phase gauge check: `98` combinations collapse to
  `1` canonical trajectory hash (exact invariance).

## 4. Exact results: reference-free segmentation on the panel

### 4.1 Canonical shifted-ether witness (Rule 110, `N = 1120`)

`[281,302)` replaced by the ether shifted by `8` (i.e. `B[i] =
ether[(i+6) mod 14]`, phase displacement `6`). Reference-biased defect counts
against the unshifted ether at `t = 0, 84, 168, 252, 336, 420` are exactly
`[11, 67, 123, 179, 235, 291]` (reproducing the Round-11 user-verified
witness), growing linearly while the true structure is two moving interfaces.

Reference-free segmentation at `h = 0`, `min_domain = 16`, `t0 = 0`:

| region | placement | length |
|---|---|---:|
| exclusive inner | `p14_L7_00010011011111:s9` | 19 (`[281..299]`) |
| exclusive outer | `p14_L7_00010011011111:s1` | 1098 (`[303..280]`) |
| overlap | both placements | 3 (`[300..302]`) |
| gap | none | 0 |

Interfaces and charges: `Q = 8` (inner -> outer) and `Q = 6` (outer ->
inner), `8 + 6 = 14 = 0 mod 14`. At `t0 = 84`: inner length 117, outer 1000,
overlap 3, same charges and closure. At `t0 = 420`: inner 509, outer 608,
overlap 3.

Window-horizon gauge (`h = 8`, `t0 = 0`): the two domains are still `s9`
(len 21) and `s1` (len 1091), but the boundary ambiguity appears as two gap
regions of length 4 each instead of a 3-site overlap; the charges are again
`{8, 6}` summing to `0 mod 14`. Hence the *gap/overlap split and cut
location are representation-dependent*, while the orbit labels, relative
placement charges and rational kinematics are invariant.

Interface kinematics over all 429 observed rows (`h = 0` filtered support for
the two placements):

- left exclusive boundary: exact minimal rigid recurrence `(q, d) = (4, -2)`,
  velocity `-1/2`, `0` mismatches over 425 checks; right exclusive boundary:
  `(q, d) = (3, 2)`, velocity `+2/3`, `0` mismatches over 426 checks.
- intermediate domain length grows from `19` to `117` to `509` at
  `t = 0, 84, 420`, growth rate `7/6 = 2/3 + 1/2` per step.
- overlap length histogram over 429 slices: `{1:36, 2:72, 3:107, 4:107,
  5:71, 6:36}`; gap width is always `0`. The exact cut cannot be pinned
  finer than the overlap interval (and the left boundary needs the coarser
  clock `q = 4` to be exactly rigid).

**Composition verdict:** two opposite-charge interfaces bounding an
intermediate phase domain: factored/composite, **separating** (velocities
`-1/2 != 2/3`), not a bound state.

### 4.2 Panel segmentation summary

| presentation | rule | `N` | `T` | reference-free structure (h=0) | reference-biased max defect |
|---|---:|---:|---:|---|---:|
| `shift_ether` | 110 | 1120 | 428 | 2 same-orbit phase domains, overlap 3, charges `{8,6}` | grows 11 -> 291 |
| `r110_glider_a` | 110 | 280 | 30 | ether domain + gap widths `4,5,7` periodic | 5 |
| `r110_stationary` | 110 | 280 | 30 | ether domain + gap widths `6,7,8,9,11,12,11,13,14` period 7 | 10 |
| `r54_glider` | 54 | 88 | 20 | ether domain (2 identical placements) + gap width 2 | 2 |
| `r184_car` | 184 | 24 | 12 | all-zero domain + gap width 1 at `t <= 9`; p13/p14 template alias at `t >= 10` | 1 |
| `r30_spread` | 30 | 84 | 24 | all-zero domain + growing gap `1,3,5,...,49` | 28 |

Exact finite-ring alias (`r184_car`): on `N = 24`, `p_max = 14`, the single
moving car at `t = 12` is matched on `24/24` sites at `h = 0` by truncated
`p13`/`p14` one-1 templates (gap `0`), on `23/24` at `h = 2` (gap `1`), and
on `22/24` at `h = 3` (gap `2`); the all-zero `p1` vacuum with a 1-site
defect is a competing explanation with smaller period but larger raw gap.
Neither template is forced by the trajectory alone (Section 5, W2).

### 4.3 Elementary vs composite excitations

- `r110_glider_a`, `r110_stationary`, `r54_glider`: a single dominant
  template with one connected gap/interface; no intermediate exclusive phase
  domain of length `>= min_domain` at the declared slices -> **elementary
  single-interface excitation within the caps**. `r54_glider` has an exact
  **placement-gauge redundancy**: two general-cycle placements `c0:r3` and
  `c2:r1` predict identical ring rows over the whole trajectory (the ether
  orbit has shift return `F^2(0001) = shift_2(0001)`), so the placement is
  only identifiable as an equivalence class.
- `shift_ether`: **composite** two-interface excitation with intermediate
  phase domain, separating.
- Unstable composite: the same ring with `[281,302)` replaced by ether shifted
  by `6` has diff sequence `[14,14,12,13,12,10,10,11,8,8,8,7,6,6,4,5,4,2,
  2,3,0]` vs the unshifted ether and is **identical to the pure ether for all
  `t >= 20`**: the two interfaces approach and annihilate at exact time
  `t = 20`. It is a transient composite, not a bound state.
- `r30_spread`: no localized gap; the gap grows `1,3,5,...,49` (`2t+1`); no
  rigid recurrence in the caps. Negative control (no object).

## 5. No-go and identifiability limits (exact finite witnesses)

**W1 — alternative background, same trajectory.** For the same presentation,
  the max-defect selection rule and an alternative rule-derived background
  give different verdicts: `r110_glider_a` ether `max_defect = 5` (next family
  member `107`) vs all-zero `max_defect = 163`; `r184_car` all-zero
  `max_defect = 1` vs all-one `23`. Background choice is an input declaration,
  not a consequence of the trajectory.

**W2 — finite template alias (orbit label not identifiable from a bounded
  domain).** On `N = 24`, `p_max = 14`, the `r184_car` single-car row at
  `t = 12` is reproduced on the whole ring by a truncated `p14` one-1 moving
  template (`h = 0`; also `p13`), with `gap 0`; the `p1` all-zero vacuum plus
  1-site defect also fits. Increasing the persistence horizon does not remove
  the competing template (`h=1` gap 0 `p14`; `h=2` gap 1 `p14`; `h=3` gap 2
  `p14`). A parsimony prior (or `N > 2*p_max`) is required to call `p1` the
  vacuum.

**W3 — indistinguishable templates.** The maximum common cyclic spatial
  substring between distinct orbit templates in the library (exact, all
  pairs) is: Rule 110 `12` (between `p=12` and `p=14` orbits), Rule 54 `13`,
  Rule 184 `13` (`p=13` and `p=14` one-1 orbits), Rule 30 `7`. Any finite
  domain shorter than the minimum distinguishing footprint cannot identify
  which template it belongs to.

**W4 — boundary overlap / cut gauge.** In `shift_ether`, the cut location and
  the overlap/gap split depend on the declared horizon (`h = 0`: overlap 3,
  no gap; `h = 8`: two gaps of 4, no overlap), while the charges `{8, 6}` and
  their sum `0 mod 14` are invariant. The exclusive-boundary recurrence clock
  differs (`q=4` left, `q=3` right) even though the rational velocities are
  `-1/2` and `2/3`.

**W5 — composition not determined by the trajectory.** Rule 184 on
  `N = 8`, initial word `101`: both (A) one composite width-3 template
  `101` with `(q,d) = (1,1)` and (B) two elementary width-1 cars at cells
  `0,2` with `(q,d) = (1,1)` reproduce every row with `0` mismatches
  (`both_exact = true`). Rule 90 additive control: superposition mismatches
  `0` (linear rule; composition determined by the linear generator).

**W6 — plain reference-free causal walls do not localize objects (refuted).**
  Exact adjacent-site label-change counts at `k = 0` (`t=0` / latest):
  `r110_glider_a 122/280` (t=30), `r110_stationary 120/118` (t=30),
  `r54_glider 44/44` (t=20), `r184_car 2/2` (t=12), `r30_spread 2/22`
  (t=24). At `k = 1` they saturate (`240/280`, `240/236`, `88/88`, `4/4`,
  `6/45`). A background-dependent residual is required, and Round-11 C2
  already proved that residual is not a boundary operator for `k >= 1`.

**W7 — subsystem boundary location is gauge; only port width is intrinsic.**
  For Rules 110, 54, 184, 30 on `N = 5`, `T = 3`: with port width `b = 1`
  all `16/16` contiguous partitions reproduce the open-chain evolution with
  `0` mismatches; with `b = 0` only the undivided partition has `0` mismatch
  (max mismatch `134, 286, 160, 211` for the four rules). Since none of these
  rules is centre-only, no universal zero-influence cut exists; conditional
  observed zero-influence pairs are data-dependent:
  `shift_ether 4949/34720` (capped `t<=30`), `r110_glider_a 1200/8680`,
  `r110_stationary 1223/8680`, `r54_glider 421/1848`, `r184_car 13/312`
  (`t=0..12`), `r30_spread 0/2100`, `r90_seed 0/288`.

**W8 — gauge coordinates are not identifiable.** Absolute ring origin,
  absolute background phase/temporal origin, and (where allowed by symmetry)
  reflection sign are gauge; the exact Rule-110 ether check collapses `98`
  translation x temporal combinations to one canonical hash; the Rule-54
  ether has two exactly equivalent placements; the Rule-184 single-car row
  has multiple templates (W2).

## 5.1 What is invariant vs representation-dependent

**Invariant (under `G_R` and verified exactly):** rule-derived orbit classes
modulo translation/temporal phase (and reflection only if rule-symmetric);
placement-consistent domain structure modulo absolute gauge; relative
placement / phase-displacement charge `Q mod p` between same-orbit shift
domains (up to sign under reflection symmetry); oriented charge closure
`sum Q = 0 mod p` around the ring; rational interface velocities `(q,d)` and
rigid recurrences; the equality class of gap widths with Round-11 C1 hull
widths on the steady parts; additive superposition for Rule 90; port width
`b = 1` for radius-one rules.

**Representation-dependent (explicit witnesses):** which rule-derived
background is "the" vacuum (W1, W2); the orbit/period label of a finite
domain shorter than the distinguishing footprint (W3); the exact boundary cut
and the gap-versus-overlap split (W4); grouping into elementary/composite
objects when two rigid decompositions fit (W5); whether a subsystem cut
exists at a particular observed time (W7); the absolute anchor, background
phase and reflection sign (W8).

## 6. Pangenome-style compressed admissible-configuration representation

**Template graph.** Vertices are rule-derived orbit templates; dynamics edges
(temporal next step) are rule-determined (zero extra bits); morphism edges
are observed interface descriptors charged `2*ceil(log2|V|) + 1 + charge
bits`, deduplicated. Declared node cost: `p` base-word bits + `ceil(log2
(p+1))` + `ceil(log2(L+1))` + 1 shift flag + `ceil(log2 p)` shift bits for
shift orbits, or `(L-1)*p` extra cycle-word bits for general cycles. Exact
costs on the panel (`p_max=l_max=14`):

| rule | nodes | node dictionary bits | observed morphism edges | total graph bits |
|---|---:|---:|---:|---:|
| 110 | 12 | 758 | 2 (charges 6, 8) | 784 |
| 54 | 25 | 1344 | 0 | 1344 |
| 184 | 353 | 8706 | 0 | 8706 |
| 30 | 7 | 151 | 0 | 151 |

**Recurrent-configuration graph.** Vertices are distinct canonical ring-row
gauge classes observed on the rule's panel presentations; edges are
deterministic rule transitions; encoding = node dictionary (`n` bits per
node) + `ceil(log2|V|)` bits per time step, compared with raw spacetime
`n*(T+1)` bits:

| rule | presentations | nodes | encoding bits | raw spacetime bits | gain |
|---|---|---:|---:|---:|---:|
| 110 | glider + stationary | 12 | 3600 | 17360 | 13760 |
| 54 | r54_glider | 2 | 196 | 1848 | 1652 |
| 184 | r184_car | 1 | 37 | 336 | 299 |
| 30 | r30_spread | 25 | 2220 | 2100 | -120 |
| 90 | r90_seed | 9 | 320 | 288 | -32 |

Compression is positive when gauge classes recur (Rules 110, 54, 184) and
negative on tiny chaotic/additive panels where dictionary overhead exceeds
the raw cells; no universal compression claim is made.

**Reference-free bias (privileged vs full library instance encoding).** An
instance is encoded as template reference + placement + length + start bits
per exclusive domain plus 1 raw bit per overlap/gap site. Privileged encoding
uses only one declared placement (the max-defect background trajectory) and
encodes every other phase/defect site raw:

| instance | full-library bits | privileged bits | winner |
|---|---:|---:|---|
| `shift_ether` t0=0 | 71 | 56 | privileged (inner domain 19 raw sites < template descriptor) |
| `shift_ether` t0=420 | 71 | 546 | full library (inner domain 509 sites) |
| `r110_glider_a` t0=0 | 38 | 38 | tie |

The privileged encoding has a smaller dictionary but pays raw bits
proportional to the extent of every other phase/defect; it also cannot name
the second placement, so it cannot expose the charge `6`/`8` or the
composite/interface structure at all. The full rule-derived library costs a
bounded dictionary (`758` bits for Rule 110) shared across all panel
presentations and yields the reference-free morphism/charge graph.

## 7. Intrinsic boundary criteria vs Round-11 C1/C2/C3

- **Positive comparison with C1.** Our reference-free gap widths (segmentation
  with no privileged background) equal the Round-11 C1 main-component hull
  widths exactly on: `r110_glider_a` steady part `t >= 3` (`28/28` times),
  `r110_stationary` (`31/31`), `r54_glider` (`21/21`), `r184_car` clean prefix
  `t = 0..9` (`10/10`, alias at `t >= 10`), `r30_spread` (`25/25`). Our rigid
  recurrences equal Round-11 C1 `(q,d)`: glider `(3,2)`, stationary `(7,0)`,
  Rule 54 `(1,1)`, Rule 184 `(1,1)` on the clean prefix. The comparison uses
  the committed Round-11 `results.json` (`results_sha256 e59794a8...`,
  recorded in `e4`).
- **C2 / plain walls.** Independent computation of plain background-free
  causal-state walls reproduces the saturation/negative result (W6). The
  reference-free segmentation supplies what plain walls lack: domains carry
  placements, so interfaces carry charges/morphism labels without a
  privileged reference.
- **C3 / partition collapse.** The open-chain partition transfer certificate
  (W7) independently recovers the Round-11 collapse: boundary location is
  free gauge (`b = 1` exact for all 16 partitions), and port-free `b = 0`
  mismatches only vanish for the undivided partition, confirming that the
  declared additive objective is vacuous at zero interface cost and collapses
  at positive cost. The block-frame transducer descriptor is reimplemented
  with exact Round-11 agreement (Rule 184 moving `(1,1)` and static `(1,0)`
  edge-readout profiles both `(q=2,state_bits=1,clock_bits=0,in=2,out=1,
  entries=8,program=10)`, cost-profile collision retained).

## 8. Honest synthesis

**Strongest defensible claim (proved, bounded exact).** Reference-free
phase-domain segmentation from the rule-derived orbit library recovers
coexisting vacuum phases, relative placement charges, interface kinematics
and elementary/composite excitation structure on Rules 110, 54, 184 and the
Rule-30 negative control, using only the rule and observed spacetime inside
declared caps. It succeeds where a reference-biased defect detector fails
(the shifted-ether witness: growing defect `11 -> 291` vs two moving
interfaces with invariant charges `{6,8}`, sum `0 mod 14`, velocities
`-1/2` and `2/3` aggregated over a 3-site overlap gauge), and it reproduces
Round-11 C1 hull widths and rigidities exactly on the steady/clean parts.

**What is refuted.** (a) A background-free plain causal-wall criterion
localizes objects (saturated, W6). (b) A port-free subsystem boundary exists
in non-centre-only rules, or its location is intrinsic (W7). (c) Orbit
labels/templates, boundary cuts, or object groupings are identifiable from a
bounded trajectory alone without a declared parsimony/parsimony prior or
large-enough `N > 2*p_max` (W1-W5). (d) A composite two-interface phase bubble
is necessarily a bound state: the same construction is separating (`shift 8`)
or annihilating (`shift 6`, `t = 20`) depending on orientation.

**Conjectural / open.** Whether a parameter-free parsimony principle selects
the "right" template on finite rings (`N <= 2*p_max`) without a declared
prior is open; the sharpest obstruction is the Rule-184 truncated-template
alias (W2). All scans are bounded (`p <= 14`, `N <= 1120`, `T <= 428`, chain
`N = 5, T = 3`); no asymptotic or universality claim is made.

## 9. Limitations and open risks

- All results are exact but bounded to the declared caps; Rule 184 has 353
  orbits at `p <= 14`, and the finite-ring alias on `N = 24` is a direct
  consequence of `N < 2*p_max` and `p_max` being large relative to `N`.
- Priority segmentation uses a declared tie-break (longest candidate first,
  then class id). This is a parsimony convention, not derived from the rule;
  all candidate domains and explanations remain in the certificates so a
  reviewer can re-rank them.
- Reference-free segmentation uses only single-time (`h = 0`) or declared
  finite-horizon (`h = 8`) agreement; the `h = 0` slice is what exactly
  matches Round-11 C1 hull widths, while `h > 0` intentionally merges swept
  cells into gaps and is reported separately as a horizon gauge.
- Charge `Q` is defined for same-orbit shift-orbit interfaces; Rule-54
  general-cycle interfaces are reported as relative `(delta_idx, delta_rho)`
  and no scalar mod-`p` charge is claimed.
- Primary-source novelty and literature positioning are owned by the
  Round-13 source-audit lane; this lane makes no novelty claim.
