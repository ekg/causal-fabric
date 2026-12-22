# Round-13 lane `bench` — deterministic exact reference-free benchmark

Owner: `round13-bench`. Round: `13`.
Files owned: `experiments/round13_bench/`, `tests/test_round13_bench.py`.

Every number in `data/results.json` is produced by exact integer / Boolean
enumeration, exact rational arithmetic (`fractions.Fraction`) and SHA-256
hashing. **No floating point is used anywhere in this lane.** Every result is
finite and bounded by the caps recorded in `results.json["caps"]`; nothing in
this lane establishes an asymptotic, completeness, closure-completeness,
physical or continuum claim.

Reproduce from the repository root (quick, exact):

```bash
python3 -m experiments.round13_bench.run_all
python3 -m pytest -q tests/test_round13_bench.py
```

## 1. Canonical conventions (definitional, `proved`)

* **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* **Ring:** cell `i` is bit `i`, cell `0` leftmost; neighbours
  `i-1, i+1 mod N`; `shift_s(w)[i] = w[(i - s) mod N]` (pattern moves right
  for `s > 0`).
* **Pure-shift background:** minimal spatial period word `w` of period `p`
  with `F_R(w) = shift_s(w)`; temporal period `L = p/gcd(p,s)` (`L=1` if
  `s=0`).  Only `q = 1` pure-shift backgrounds are admitted by this lane;
  block-shift temporal cycles are handled only as a declared failure case
  (Sec. 6).
* **Vacuum phase track:** pair `(B, phi)` with `phi in Z_p` and time-`t`
  pattern `P_{B,phi}(t)[i] = w[(i - s*t - phi) mod p]` on a ring of width
  `N` (a multiple of every declared family period).
* **Declared background family (per rule):** all census pure-shift
  backgrounds with `p <= 4`, plus the observation-selected non-uniform
  primary background when its period is `> 4`.  All tracks of all families
  are treated on equal footing by the reference-free segmenter; the
  observation-selected background is used only as the declared reference of
  the reference-biased baseline.
* **`Lmin` (per rule):** maximum period among the rule's declared family
  backgrounds.  The minimal-period uniqueness lemma (instantiated in Sec. 6)
  is: two phase tracks of one background of period `p` agree on an arc of
  length `>= p` only if their phases coincide modulo `p`.
* **Valid matching run:** maximal cyclic contiguous arc on which the row
  equals a track, of length `>= Lmin`.
* **Support / left-context resolution:** `S_t[i]` is the set of tracks with a
  valid matching run covering cell `i`; `R_t[i]` is the intersection of
  `S_t[i-k]` for `k = 0..Lmin-1`.  Cell `i` is **resolved** to a track iff
  `|R_t[i]| = 1`; otherwise it is **unresolved** (empty or ambiguous).
* **Reference-free phase-domain segmentation:** maximal cyclic runs of cells
  resolved to the same track are phase-domain segments; maximal cyclic runs
  of unresolved cells are interface zones.  Each interface zone is delimited
  by its nearest resolved tracks `tau_L` and `tau_R` and is recorded as a
  morphism `tau_L -> tau_R`.  If both tracks belong to the same background
  class the charge is `Q = (phi_R - phi_L) mod p`; otherwise the charge is
  undefined and the morphism is `cross_background`.  A same-track gap is
  `same_phase_gap` with charge `0`.
* **Closure:** track-level morphisms compose when target equals source:
  `P_{n+1} = P_n union {b o a : a,b in P_n composable}`.  Per background,
  charge-level closure iterates `C_{n+1} = C_n union {a+b mod p}`.
* **Admissible configuration / compressed costs:** for a grammar alphabet
  `A` of tracks and phase-change edge set `E`, an admissible configuration is
  a cyclic decomposition with a marked boundary at cell 0 into `K >= 1`
  segments of lengths `>= Lmin` summing to `N`, labelled by tracks with
  consecutive transitions in `E` (`K=1` admits any single track).  Exact
  decomposition counts are computed by integer matrix-trace DP:
  `K=1: |A|`; `K>=2: C(N-K*Lmin+K-1, K-1) * trace(E^K)`.
  The grammar bit cost is a **declared constructive encoding**
  (`header + alphabet + 2*|E|*ceil_log2(|A|+1)`); it is not claimed minimal
  and is not an entropy lower bound.  `sequence_graph_nodes = |A|*Lmin`,
  `sequence_graph_edges = |A|*(Lmin-1) + |E| + |A|`.
* **Gauge/equivalence:** ring translation by `delta` maps segment starts
  `st -> st+delta mod N`, phases `phi -> phi+delta mod p`, and leaves charges
  invariant; a spatial rotation of a background word representative maps
  `phi -> phi+rho`; a time-origin shift by `tau` maps `phi -> phi+s*tau mod p`.
  Reflection is **not** used (Round 11 refuted Rule-110 left-right symmetry).

## 2. Declared finite caps (all copied into `results.json["caps"]`)

* Panel: `[110, 54, 184, 30, 45, 22, 90, 0, 255]`; census `p_max = 14`;
  family `p_family_max = 4`.
* Ring width per rule: smallest multiple of the family period lcm that is
  `>= 32` and at least 4 periods; `Lmin` = max family period.  Resulting
  `(N, Lmin)`: 110:(112,14), 54:(32,8), 184:(48,4), 30:(56,14),
  45:(96,8), 22:(32,4), 90:(168,14), 0:(32,1), 255:(32,1).
* Observation fit (reference-biased baseline): ring 56, horizon 80, window
  `[40,80)`, 4 trials, LCG seed 20240917, trial stride 7919, weak margin
  `1/100`.
* Seed ensemble per rule: structured interval phase shifts for every
  non-uniform family background (deltas `{1, p//2, p-1}` filtered to
  `1..p-1`, interval length `min(N//2, 2*Lmin)`, horizon 4); short block flips
  of lengths `1..3` on every background (horizon 3); 2 LCG rows (seed
  20250313, stride 7919, horizon 2).
* Rule-110 long witness: ring 1120, interval `[281,302)`, inserted phase
  delta `8` (`= -6 mod 14` under the opposite phase-sign convention of the
  brief's "shifted by 6"), horizon 420, sample times `0,84,168,252,336,420`.
* Closure iteration cap 16; max track morphisms 4096; decomposition
  enumeration cap 4096.
* Gauge caps: translations `[1,3,7]`, phase-word rotations `[1,-2,3]`,
  time shifts `[1,2,3]`.
* Failure caps: ambiguity/`Lmin` witness on Rule-110 ether ring 112,
  interval `[28,56)`, delta 8, `Lmin in [1,2,4,7,14,28,40,56,84,112]`;
  no-background rules `[0,255]` ring 32; block-shift Rule-54 `0001` ring 32.

## 3. Background census and observation-selected primary references

Exact enumeration `p <= 14` gives **397 canonical pure-shift candidates** and
**61,166 direct checks with 0 failures**.  Per-rule candidate counts:
110:5, 54:6, 184:353, 30:5, 45:5, 22:7, 90:14, 0:1, 255:1.  Rule-110 ether
`00010011011111` is recovered exactly with `(p,s,signed_s,L) = (14,10,-4,7)`;
Rule-184 `01` with `(p,s,L)=(2,1,2)`.

Observation-fit selection (declared LCG ensemble, exact rational agreement)
selects `110:00010011011111, 54:00010111, 184:01, 30:00001111010011,
45:00010111, 22:0, 90:00011010110111, 0:0, 255:1`, with weak margins
(`< 1/100`) flagged for rules `[30, 54, 90]`.

Declared families contain **27 backgrounds / 108 tracks** in total; every
family background is a census candidate, every ring width is a multiple of
every family period, and every rule's `Lmin` equals its maximum family
period.

## 4. Segmentation, gauge invariance and seed-ensemble cost vectors

Across the declared seed ensemble: **142 seed trajectories, 593 ring rows
(593 segmentation samples)**, producing **2,462 phase-domain segments** and
**935 interface morphisms**, with 30,855 resolved cells, 11,729 unresolved
cells (2,664 ambiguous), and **41 collision events** (exact interface-count
decreases between consecutive times).  All 593 samples are bounded by the
declared caps.

Per-rule cost-vector table (exact integers; `None` = distinct-word
enumeration skipped because exact decomposition count exceeded the 4096 cap):

| rule | N | Lmin | tracks | base morph | closure | rounds | new/round | elem edges | seq nodes | seq edges | grammar bits | decomp total | distinct words | closure edges | closure decomp | nullity GF2 | rank GF2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 110 | 112 | 14 | 19 | 14 | 36 | 1 | [22] | 14 | 266 | 280 | 278 | 27343837 | None | 26 | 601231633 | 19 | 7 |
| 54 | 32 | 8 | 13 | 24 | 121 | 3 | [45, 36, 16] | 24 | 104 | 128 | 292 | 1089 | 619 | 110 | 56443 | 100 | 10 |
| 184 | 48 | 4 | 18 | 91 | 256 | 2 | [155, 10] | 91 | 72 | 163 | 1040 | 4472322600761 | None | 240 | 28318260795080418 | 225 | 15 |
| 30 | 56 | 14 | 17 | 8 | 20 | 1 | [12] | 8 | 238 | 246 | 205 | 269 | 173 | 14 | 3389 | 10 | 4 |
| 45 | 96 | 8 | 14 | 35 | 169 | 2 | [83, 51] | 35 | 112 | 147 | 387 | 2977620873384 | None | 156 | 220247063844082562 | 144 | 12 |
| 22 | 32 | 4 | 7 | 38 | 49 | 1 | [11] | 38 | 28 | 66 | 283 | 72108639 | None | 42 | 135971521 | 36 | 6 |
| 90 | 168 | 14 | 18 | 12 | 49 | 2 | [21, 16] | 12 | 252 | 264 | 253 | 569706677142 | None | 42 | 14636702361386928 | 36 | 6 |
| 0 | 32 | 1 | 1 | 0 | 0 | 0 | [] | 0 | 1 | 1 | 18 | 1 | 1 | 0 | 1 | 0 | 0 |
| 255 | 32 | 1 | 1 | 0 | 0 | 0 | [] | 0 | 1 | 1 | 18 | 1 | 1 | 0 | 1 | 0 | 0 |

Seed/collision counts per rule `(seeds, rows, segments, interfaces, collisions)`:
110:(17,72,99,60,0), 54:(17,72,109,72,1), 184:(34,145,1714,448,13),
30:(15,62,76,40,0), 45:(18,77,129,98,9), 22:(15,62,185,165,17),
90:(16,67,88,52,1), 0:(5,18,31,0,0), 255:(5,18,31,0,0).

Gauge-invariance checks: **1,284 checks, 0 failures** across ring
translations, phase-word relabelings and time-origin shifts on declared
example trajectories.  Independent tuple/string brute-force segmentation
reproduces all **108 held-out checks with 0 failures**.  Full-ring
canonicalisation is exact (6 checks, 0 failures): a pure background row
segments as one segment `[0,N)` and rotating by `delta` changes the phase
label to `delta mod p`.

## 5. Rule-110 shifted-ether witness (independently reproduced)

Exact instance: Rule-110 ether `00010011011111` (`p=14, s=10, L=7`) on ring
1120, interval `[281,302)` replaced by the same ether at phase `8 = -6 mod 14`
(brief convention: "shifted by 6").  Exact simulation over 420 steps and
segmentation at the declared sample times reproduces:

* differing-cell counts against the single phase-0 reference:
  **`[11, 67, 123, 179, 235, 291]`** at `t = 0,84,168,252,336,420`;
* reference-free segmentation: exactly **2 segments / 2 interfaces** at all
  samples, interface-zone cells `[23]*6` (gap lengths `[10,13]`), 0 ambiguous
  cells;
* interface charges **`[6, 8]`** with sum `6+8 = 0 mod 14`; left interface
  (phase `0 -> 8`) charge `8`, right interface (phase `8 -> 0`) charge `6`;
* interface starts: left `[281,239,197,155,113,71]` (exact velocity
  **`-1/2`**), right `[303,359,415,471,527,583]` (exact velocity **`2/3`**);
* charge closure of the witness charges `{6,8}` in `Z_14`: closure
  `[0,2,4,6,8,10,12]` (size **7**), growth rounds 2, new species
  `[3,2]`, subgroup formula `14/gcd(14,6,8)=7` independently verified;
* independent tuple-based simulation agrees at all 6 sample times
  (12 checks, 0 failures); total witness checks 54, 0 failures.

## 6. Closure iterations and charge bookkeeping

Track-level composition closure reaches a finite fixed point within the
declared iteration cap for every rule (0 failures): sizes/rounds/new-species
are the table in Sec. 4.  Monotonicity (`P_n` subset `P_{n+1}`), idempotence
(`P o P` subset `P`) and charge additivity on composable triples are checked
exactly (closure checks 9,833, 0 failures; ring charge checks 343, 0 failures;
spanning-forest potential consistency 0 failures).

Charge closure per non-uniform background is exact and equals the subgroup
formula `p/gcd(p, generators)` everywhere (all `subgroup_formula_verified`):

* Rule-110 ether `p=14`: seed-observed charges `[1,6,7,8,13]` -> full
  `Z_14` (size 14, rounds 2, new `[5,4]`); witness-only `{6,8}` -> even
  subgroup size 7 (Sec. 5); `0111 p=4`: `[1,2,3]` -> size 4, rounds 1.
* Rule-54 `p=8`: `[1,4,7]` -> size 8; `p=4`: `[1,2,3]` -> size 4.
* Rule-30 `p=14`: `[1,7,13]` -> size 14; `p=2`: `[1]` -> size 2.
* Rule-45 `p=8`: `[1,2,4,6,7]` -> size 8; both `p=3` backgrounds ->
  size 3.  Rule-22 `p=4` -> size 4, `p=2` -> size 2.
* Rule-90 `p=14` -> size 14, `p=3` -> size 3.
* Rule-184: all 448 observed morphisms in the declared `p<=4` family are
  `cross_background` (charge undefined), so all five non-uniform charge
  closures are empty.  This is recorded as exact bounded behavior of the
  declared family, not as a claim about other families.

## 7. Compressed admissible-configuration representation costs

* Exact decomposition DP is validated against an independent brute-force
  enumerator on a declared synthetic grammar `A=3`, cycle edges, `N=6`,
  `Lmin=2` (6 = 6 configs, 0 failures).
* When the exact decomposition count is `<= 4096`, distinct ring words are
  enumerated exactly; e.g. Rule 54 elementary grammar has 1,089
  decompositions -> **619 distinct words** (grammar 292 bits vs 19,808 bits
  for storing all words explicitly); Rule 30 has 269 -> **173 distinct
  words** (205 bits vs 9,688 bits); Rule 0 has 1 -> 1 word (18 bits vs 32
  bits).  The drop from decompositions to distinct words is exact aliasing:
  distinct phase/segment assignments can produce the same ring word because
  adjacent phase patterns agree on boundary cells.
* Larger exact counts (e.g. Rule 110 elementary 27,343,837; Rule 184
  4,472,322,600,761) are exact integer counts with word enumeration
  explicitly skipped by the declared cap, not estimates.

## 8. Nullspace dimensions and cycle conservation

For the closure phase-change morphism graph (`A` vertices, `|E|` edges) the
GF(2) vertex-edge incidence rank and nullity are computed exactly by bitwise
Gaussian elimination and independently checked against the undirected
cycle-space formula `nullity = |E| - |A| + components` (all
`formula_verified`; 852 checks, 0 failures).  Selected dimensions:
Rule 110 `rank 7, nullity 19` (19 vertices, 26 edges, 12 components);
Rule 184 `rank 15, nullity 225` (18 vertices, 240 edges, 3 components);
Rule 54 `rank 10, nullity 100`; Rule 0/255 `rank 0, nullity 0`.
Per-background edge charges are potential differences; spanning-forest
potential consistency and closure triple additivity have 0 failures.

## 9. Reference-free vs reference-biased metrics on declared bias witnesses

1. **Long Rule-110 witness:** reference-biased single-phase defect cells grow
   `11 -> 291`, while the reference-free descriptor stays at 2 segments,
   2 interfaces, 23 interface-zone cells, charges `{6,8}` at all six samples.
2. **Pure phase-shift full-ring rows:** 43 declared `(background, delta)`
   rows.  Every row has positive reference-biased defect cells (`>0`) while
   the reference-free interface count is `0`.  **33/43** are exactly one
   full-ring segment with the shifted phase and 0 unresolved cells; the
   remaining **10/43** are Rule-184 `p=3`/`p=4` rows where the declared
   `p<=4` family contains overlapping backgrounds, causing 32/48 (or 24/48)
   ambiguous cells and 16 (or 12) length-1 segments with only same-phase
   gaps (still 0 phase interfaces).  This is a declared aliasing limit of the
   family, not hidden: those rows are reported in `bias_comparison`.
3. **Seed ensemble (Rule-110 example):** declared primary reference `ether
   phase 0` yields 2,594 defect cells over 72 rows, 42 rows with defects but
   zero reference-free phase interfaces; full per-rule aggregates are in
   `bias_comparison.seed_ensemble`.

## 10. Failure / aliasing cases

* **`Lmin` / phase-label ambiguity (Rule-110 ether ring 112, interval
  `[28,56)` phase 8):**
  `Lmin in {1,2}`: all 112 cells ambiguous, 0 segments (phase labels
  unresolvable); `Lmin=4`: 18 ambiguous cells, 92 resolved, **11 spurious
  segments** with phases `[0,2,8,12]` and charges `[2,2]`; `Lmin=7,14,28`:
  truthful 2 segments (`[0,8]`, charges `[6,8]`), 0 ambiguous; `Lmin=40,56,84`:
  phase-8 domain no longer resolved (1 segment phase 0); `Lmin=112`:
  unsegmented.  Pure-row `Lmin=1,2` is also fully ambiguous.  Exact
  minimal-period uniqueness instantiation: across all `p`-period backgrounds
  and nonzero deltas, the maximum cyclic agreement run between `w` and
  `shift_delta(w)` is **4 < 14** (13 checks, 0 failures), so `Lmin >= p`
  guarantees per-background phase uniqueness.
* **No-background rules 0 and 255:** one uniform background, one track, no
  phase transitions possible.  Rule 0 all-zero -> 1 segment; all-one ->
  unsegmented; single-one row -> one same-phase gap (charge 0).  Rule 255
  symmetric.  (4 checks, 0 failures.)
* **Rule-54 `0001` block-shift anomaly:** `F(0001)=1011` is not a cyclic shift
  of `0001`; `F^2(0001)=0100=shift_2(0001)`; the 4-cycle is
  `[0001,1011,0100,1110]`; it is absent from the pure-shift census, and a
  ring row generated by `0001` is **unsegmented** (0 resolved cells) under
  the declared pure-shift family.  (3 checks, 0 failures.)
* **Full-ring canonicalisation:** exact (6 checks, 0 failures) as in Sec. 4.

## 11. Data-only external comparison and hashes

After computing all results independently, `run_all` reads the committed
Round-11 JSON files **as data only** (never as an input) and records their
SHA-256 hashes:

* `experiments/round11_vacuum_discovery/data/results.json`
  `b78c5886cd406b77b55ecd32362f843a560fbaaebdd159335e6d9b706f041dc4`:
  Rule-110 ether `p=14, s=10, L=7` matches.
* `experiments/round11_bench/data/results.json`
  `94a6fbe3131dc9203ee03e350f6aa54f3a6a78bed86e27f3ba3b03ed4ad8824b`:
  Rule-110 pure-shift candidate count `5` matches; all 9 observation-selected
  background words match our selection.

3 comparisons, 0 failures.  `manifest.json` records `results_sha256` and
`source_sha256` for every owned source/notes/claims/test file; hashes are
computed from final committed bytes.

## 12. Limitations and non-claims

* All statements are bounded by the declared panel, caps, rings, horizons,
  seed ensemble and family construction; none is asymptotic or
  closure-completeness.
* The pure-shift family excludes block-shift temporal cycles by declaration;
  Rule-54 `0001` is reported as a failure case, not silently dropped.
* The declared grammar bit cost is a constructive encoding used for
  comparison, not a minimal description length, entropy, or complexity
  lower bound.
* Reference-free segmentation depends on the declared `Lmin` and family:
  the ambiguity table proves the dependence explicitly.
* The long witness is a single declared instance; matching the user-verified
  counts is exact reproduction, not a proof about all shifted domains.
* Rule-184's declared family is heavily aliased across overlapping small
  backgrounds; exact counts record that aliasing rather than resolving it.

## 13. Next step

Integrate this benchmark harness as the A9 acceptance suite for the merged
reference-free formalism, discovery, closure and charge lanes: feed each
merged lane's declared definitions/witnesses into the same exact invariants
(gauge, charge additivity, closure monotonicity, compressed-cost and
aliasing checks) and treat any mismatch in exact counts as a reconciliation
item.
