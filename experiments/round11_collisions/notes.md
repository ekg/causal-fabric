# Round-11 lane A4 (`collision-catalog`) — exact pairwise and declared multi-object collision catalogue

**Status labels used:** `proved` (exact arithmetic plus structural argument or exhaustive
finite check inside the stated caps), `independently reproduced`, `numerically supported`,
`conjectural`, `refuted`.  Everything in this lane is exact integer / boolean / rational
arithmetic on finite rings plus SHA-256 over deterministic serializations.  There is no
floating point, no nondeterministic random sampling, and no wall-clock dependence.
Bounded scans and tables are exact for the declared finite caps and never imply asymptotic
classifications.

## 0. Reproduction and artifacts

```bash
python3 -m experiments.round11_collisions.run_all
python3 -m pytest -q tests/test_round11_collisions.py
```

Owned files:

- `experiments/round11_collisions/core.py` — ECA primitives, exact background-cycle
  census/selection, bounded excitation discovery, canonical species signatures, exact
  alignment validation and same-velocity decomposition filter.
- `experiments/round11_collisions/collisions.py` — exact two-object collision experiments,
  first-interaction onset detection, outgoing template matching + residual rigid-defect
  detection (including emergent species), collision tables, separation-scale consistency,
  negative controls, emergent/zero-background Rule-184 baseline, and bounded 3/4-body
  pairwise-composition tests.
- `experiments/round11_collisions/run_all.py` — deterministic driver writing
  `data/results.json` and `manifest.json` (SHA-256 of results, sources, notes, claims and
  test).
- `experiments/round11_collisions/notes.md`, `claims.tsv`,
  `tests/test_round11_collisions.py`.

`run_all` takes about 17 s on the development machine and writes only files in this lane.

## 1. Canonical conventions and definitions

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` (left, centre, right neighbourhood
  bits; `R in 0..255`).
- **Ring convention:** cell `i` is bit `i` of an integer, cell `0` leftmost, synchronous
  radius-one update with neighbours `i-1, i+1 mod N`.
  `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right by `s > 0`).
- **Background cycle:** periodic sequence `B_0,...,B_{L-1}` of spatial words of minimal
  spatial period `p` with `F_R(B_t) = B_{(t+1) mod L}`; rows use
  `B_t[i] = B_{t mod L}[i mod p]`.  A **pure-shift** background satisfies
  `F_R(B_0) = shift_s(B_0)` and `B_t = shift_{s t}(B_0)` with
  `L = p/gcd(p,s)`.
- **Defect:** `D_t = X_t XOR B_t` on the declared ring.
- **Rigid excitation (glider/soliton/particle):** there are `q >= 1`, `|e| <= q` and times
  `t0..T-q` such that `D_{t+q} = shift_e(D_t)` for every checked `t`, with `D_t` non-empty,
  strictly interior and span-bounded.  `e/q` is the **lab-frame** velocity; for pure-shift
  backgrounds the **ether-frame residue** is `(e - s*q) mod p` (always `0` in the
  collision-table species found under the declared caps).
- **Species signature (no hardcoded names/labels):** minimal `(q,e)` plus the canonical
  cyclic rotation of the normalized defect-support cycle (each phase normalized to its
  smallest occupied cell), per-phase anchor steps, defect sizes, `defect_width = max span
  over phases`, reduced velocity, and the exact alignment set
  `{(phase, anchor_residue mod p)}` that reproduces the cycle from time zero on `B_0`.
  Species IDs (`R110-S01`, ..., `R54-S01`, ..., `R184-...`) are assigned deterministically
  by sorting signatures; no Cook glider letter is assigned.
- **Alignment validation:** for every species and every `(phase, anchor_residue)` pair we
  start a ring from that phase/shape on `B_0` and check exact reproduction of the species
  cycle over `align_horizon = 40` time steps.  The accepted alignment set is exact for that
  declared horizon.
- **Collision experiment:** two excitations placed on a well-separated background ring
  using valid alignments; initial defect is the XOR of their templates.  The first
  interaction time is the first `t` where the actual defect differs from the exact XOR of
  the two independent free trajectories.  The configuration is then evolved directly
  (no event-driven shortcut) to horizon `T = 220`.
- **Outgoing detection:** at `T`, normalized species templates are matched against the
  defect support; a match requires exact equality in its bounding window expanded by
  `margin = 14` on both sides plus exact backward compatibility for `6` steps.  Residual
  defect cells are analysed over the last `90` steps: if they form a rigid defect they are
  reported as an **emergent species** with a full canonical signature, otherwise as an
  `unresolved` residual (with exact sizes/spans).  A collision outcome is therefore
  *annihilation* (defect empty), *emergent_resolved* (entire residual is a rigid species),
  *unresolved* (residual non-rigid or span growth), or, for controls, *non_colliding*
  (free evolution held for the entire horizon).
- **Accounting observables (declared; not claimed conserved):** species-count vectors,
  total defect cells at `t=0` and `T`, and sum of reduced velocities.  Particle number and
  defect-cell count visibly change in annihilation, creation and growth entries; these are
  exact counterexamples to naive conservation, not charges asserted by this lane.

## 2. Background discovery and species discovery

### 2.1 Rule 110 primary background

`enumerate_background_cycles(110, p_max=14, L_max=14)` enumerates every spatial word of
minimal period `p <= 14` that is periodic from `t=0` with minimal temporal period `L <= 14`,
canonicalizes cycles up to spatial rotation and temporal origin, and records pure-shift
vs general temporal cycles.  Exact result: **12 canonical cycles, 3,118 cycle checks, 0
failures**.  Selecting the pure-shift background (`s != 0`) of maximal minimal spatial
period gives uniquely

- `w = 00010011011111`, `p = 14`, `L = 7`, `F_R(w) = shift_10(w)`, `s = 10`;
- direct verification: `F^7(w) = w`, no smaller temporal period, minimal spatial period 14,
  phase formula `F^t(w)[i] = w[(i - 10 t) mod 14]` checked with 0 failures.

This is **independently reproduced** as a data-only comparison with committed Round-9 data:
the Round-9 ether word/p/s/L agree, and all 6 Round-9 discovered species signatures
`(q, d, canonical_shape_cycle)` occur **exactly** among our discovered species
(`all_round9_species_reproduced = true`).  Round-9 code is not imported.

### 2.2 Rule 110 species discovery (bounded, rule-only)

Two declared deterministic stages on the discovered ether ring (`p=14`):

1. **Exhaustive small seeds:** replace a contiguous block of length `L=1..6` at offsets
   `0..13` by every bit word except the background block (1,680 non-trivial seeds) on a
   280-cell ring (`p*20`), horizon 80, `t0_max=15`, `q_max=8`, `span_max=40`,
   `min_checks=20`.  Result: **6 species** with `(q,e)` = `(3,2)` (4 species, `defect_width`
   7, 12, 12, 16; minimal seed `0111`) and `(7,0)` (2 species, width 14).
2. **Deterministic LCG wider-seed scan:** 4,096 seeds of length `1..24` from the declared
   LCG parameters (`seed=777`, stride 1, bits seed 1000) on a 448-cell ring (`p*32`),
   horizon 120, `t0_max=20`, `q_max=30`, `span_max=50`, `min_checks=20`.  We retain only
   **new reduced-velocity classes** not present in stage 1, taking the minimal-width
   deterministic representative per class.  Result: **2 new velocity classes**:
   `q=4, e=-2` (lab velocity `-1/2`, width 27, witness seed length 23) and
   `q=30, e=-8` (lab velocity `-4/15`, width 31, witness seed length 18).

Total: **8 discovered Rule-110 species** (`R110-S01..S08`).  A same-velocity
decomposition filter (`decompose_species`) checks exact unions of smaller same-`(q,e,steps)`
species and removes none among the Rule-110 discoveries.  Every species has a valid
alignment set; ether-frame residue `(e - 10 q) mod 14 = 0` for all 8.

**Collision-table species cap:** `q <= 8` and `defect_width <= 30`, giving 7 species
(`R110-S01` plus `S03..S08`); the wide `q=30, e=-8` species (`S02`) is discovered and
recorded but excluded from table rows by the declared cap.  No exhaustive-of-all-Rule-110
claim is made.

### 2.3 Rule 54 and Rule 184 secondary backgrounds/species

- **Rule 54:** cycle census `p<=4, L<=4` gives 5 canonical cycles; selecting maximal
  minimal spatial period and then maximal temporal period gives the ether cycle
  `['0001','1011','0100','1110']` (`p=4, L=4`, not pure-shift), verified exactly.  Seed
  scan `L<=4`, ring `p*60`, horizon 60, `t0_max=10`, `q_max=8`, `min_checks=25`,
  `span_max=30` finds 5 candidates; same-velocity decomposition removes 2 composites
  `[0,1,4,5]`, leaving **3 primitive species**: left-moving `q=1,e=-1,w=2`,
  right-moving `q=1,e=+1,w=2`, and stationary `q=4,e=0,w=4` (shapes
  `[[0,1,3],[0,2],[0,2,3],[0,2]]`).
- **Rule 184 alternating-flow background:** select the pure-shift cycle of maximal `p`
  under `p_max=2`: `p=2, L=2, words=['01','10'], s=1`.  Seed scan `L<=4`, ring `p*80`,
  horizon 60, `t0_max=10`, `q_max=8`, `min_checks=25`, `span_max=30` finds 6 candidates;
  decomposition removes 4 multi-bit composites, leaving **2 primitive width-1 species**:
  `q=1,e=-1` (defect `'0'` in the alternating background) and `q=1,e=+1` (defect `'1'`).
- **Rule 184 zero-background single-car baseline:** cycle `['0']` (`p=1,L=1`); seed scan
  `L<=3`, ring 160, horizon 60 leaves **1 species** `q=1,e=+1,w=1` (single car).

## 3. Rule 110 collision table (primary)

Table species: 7 (`q<=8, width<=30`).  Rows enumerate every ordered pair with
`v_left > v_right` (approaching order), every pair of valid alignments (phases and anchor
residues), and both declared separation scales `0,1` (`separation = minimal congruent
delta >= defect_width_left + 14`, plus `scale * 14`).  Each row has an explicit `key`
(species pair, left/right phases and anchor residues, separation congruence mod `p`,
separation scale, `pair_period_lcm`) and records the exact initial separations/anchors,
collision onset, incoming/outgoing species/phases/anchors, velocity data, shift fields
(collision onset, post-collision horizon, incoming/outgoing anchor sums, final defect
centroid numerator/count, outgoing phase and anchor vectors), accounting observables, and
SHA-256 hashes of the initial row, final row, configuration spacetime and defect spacetime.

Exact counts:

- **544 collision entries** = 272 alignment pairs × 2 separation scales.
- Outcome kinds: **96 annihilation**, **238 emergent_resolved**, **210 unresolved**
  (exact growing/complex residual; exact final residual sizes/spans preserved), **0**
  resolved-to-known-only elastic collisions.
- **Separation-scale consistency:** all 272 alignment-pair groups agree on outcome kind,
  outgoing multiset and residual kind (272/272; 0 disagreements); for every group with
  collisions at both scales, the onset shift satisfies
  `(onset_1 - onset_0) * relative_velocity == separation_1 - separation_0` exactly
  (272/272 checks, 0 failures).
- **Observed absence:** within these caps no colliding pair produced only known incoming
  species; the naive hypothesis that pair collisions are elastic among the discovered
  known species is **refuted** by the 96 annihilation and 448 creation/unresolved entries.
- **Emergent species discovered from collision residuals (3):**

| emergent id | q | e | reduced velocity | defect width | valid alignments | persistence validation |
|---|---:|---:|---|---:|---:|---|
| `R110-N01` | 30 | -8 | `-4/15` | 38 | 30 | T=300 exact, all alignments |
| `R110-N02` | 4 | -2 | `-1/2` | 37 | 4 | T=300 exact, all alignments |
| `R110-N03` | 7 | 0 | `0/1` | 20 | 7 | T=300 exact, all alignments |

Each emergent species was re-validated independently: exact alignment search on the ether
and a single-object placement evolved for 300 steps reproduces the full canonical cycle at
every alignment.  These are distinct signatures from the seed-discovered species of the
same velocity classes (e.g., `R110-N01` width 38 vs seed-discovered `R110-S02` width 31).
Collisions are therefore both a creation and absorption mechanism inside the caps.

**Pairwise composition tests (bounded, 5 declared 3/4-body experiments):**

1. annihilation pair (`S05+S01`) + far spectator `S06` → pairwise prediction `{S06}`;
   direct `{S06}` (match).
2. two independent annihilation pairs (`S05+S01` and `S06+S01`) → pairwise prediction `{}`;
   direct `{}` (match).
3. emergent pair (`S03+S01`) + far spectator `S06` → pairwise prediction
   `{N01, S06}`; direct `{N01, S06}` with identical emergent signature `(q=30,e=-8,w=38)`
   (match).
4. sequence `S05, S06, S01` where `S06+S01` annihilate → pairwise prediction `{S05}`;
   direct `{S05}` (match).
5. `S05, S03, S01` with first pair `S05+S03` unresolved growth → **not captured by
   pairwise composition**; direct evolution yields a rigid emergent `q=7,e=0,w=46` species.
   This is preserved as an explicit non-pairwise/creation case and an obstruction to a
   closed pairwise table within the caps.

**Strict negative controls (19, all pass):** same-species pass-through for all 7 table
species; equal-velocity different-species pass-through for 7 pairs (`2/3` group and
stationary pair); 4 separating orderings; 1 approaching pair placed beyond the declared
horizon (scale 20).  Every control has `collision_detected = false`, free evolution held for
the whole horizon, outgoing multiset equal to the incoming multiset, and zero residual.

## 4. Secondary collision tables

- **Rule 54:** 3 species, all approaching alignment-pair combinations × scales `0,1` →
  **10 entries**: 2 annihilation (right-moving + left-moving head-on), 8 emergent
  `R54-N01` (`q=4,e=0,width=7`, shapes
  `[[0,1,3,5,6],[0,2,4],[0,2,4],[0,2,4]]`).  Scale consistency: all 5 groups agree.  6
  negative controls (same-species pass-through ×3 and separating orderings ×3) all
  non-colliding with zero residual.
- **Rule 184 alternating background:** 2 species, 1 approaching alignment pair × scales
  `0,1` → **2 entries**, both **annihilation** (head-on particle/hole cancel to the
  alternating background).  3 negative controls (same-species ×2 and separating ordering)
  all non-colliding.
- **Rule 184 zero background:** 1 car species `q=1,e=+1,w=1`; 1 same-species separated
  pass-through control non-colliding.  Adjacent two-car cluster witness: initial support
  `[-1,0]` relative to centre relaxes after one step to `[-1,1]` and then translates right
  as two separated cars (`supports [t-2,t]` for `t>=1`); exact spacetime hash recorded.

## 5. Exact caps and evidence type

All caps are recorded in `data/results.json["caps"]` and `manifest.json["parameters"]`:
Rule-110 background `p_max=14, L_max=14`; Rule-110 species small scan (`L<=6`, ring
280, horizon 80) and LCG scan (4,096 seeds, `L<=24`, ring 448, horizon 120); collision
table `q<=8`, `width<=30`, ring `p*70=980`, horizon 220, `margin=14`, separation scales
`[0,1]`; residual window 90, residual `q_max=30`, `min_checks=15`, `span_max=80`;
alignment horizon 40; composition ring `p*90`, horizon 300; Rule-54 and Rule-184 caps as
in `run_all.py` and `results.json`.

Evidence is exact integer/boolean/rational arithmetic plus SHA-256; no numerical SVD or
floating point is used.  The bounded tables are not asymptotic theorems.

## 6. Limitations and open risks

- **Bounded discovery:** the Rule-110 species list is bounded by small-seed caps plus a
  declared deterministic LCG sample; species requiring larger seeds or not hit by the LCG
  sample are missed (the `-4/15` seed species itself was hit at seed length 18, and the
  wide `q=30` species is excluded from table rows by the `q<=8` cap).  The three emergent
  species show that the seed-discovered list is not closed under collisions.
- **Outgoing residual classification:** residuals are classified as a single rigid
  emergent species only when the residual arrays pass the exact rigidity test; 210/544
  Rule-110 entries remain `unresolved` growing/complex residuals and are preserved, not
  forced into a particle interpretation.  Two unresolved outgoing objects with distinct
  velocities could be missed as a combined rigid species; this is an explicit detection
  limit.
- **Finite horizon/ring:** all collision outcomes are certified on the declared ring and
  horizon; no claim is made about later recurrences, wrap-around, or infinite-line limits.
  Collisions are generated on rings large enough that no excitation reaches a boundary in
  the checked horizon, but this is a finite statement.
- **Signature completeness:** species identity is exact under the declared canonical
  shape-cycle signature and alignment validation; different signatures with identical
  velocities are kept distinct (as required).  No claim is made that the signature is a
  complete invariant under all possible frame changes or representations.
- **Pairwise composition:** only 5 declared multi-object experiments are tested; 4 match
  pairwise table composition and 1 is explicitly not captured.  No general theorem about
  associativity or closure is claimed.
- **Rule 54/184 secondary tables:** bounded to the declared small seeds/rings/horizons;
  they are not exhaustive classifications and do not include every known Rule-54 soliton
  family or Rule-184 traffic regime.

## 7. Next step

Stage-B `conservation-laws` can consume `data/results.json` directly: the species count
vectors, defect-cell accounting and velocity sums are recorded per entry, and the exact
annihilation/creation/unresolved outcomes provide explicit counterexamples to naive
particle-number and defect-cell conservation.  Stage-B/C lanes should independently
replicate emergent species `R110-N01..N03` and test whether the unresolved growth entries
correspond to glider guns or multi-object composites at larger horizons.
