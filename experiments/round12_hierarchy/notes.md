# Round-12 lane B4 — `hierarchy-growth` (composite/hierarchy structure across closure rounds)

Owner: `round12-hierarchy`. Round: `12`.
Owned files: `experiments/round12_hierarchy/`, `tests/test_round12_hierarchy.py`.

All results in `data/results.json` are exact Boolean / integer / rational
(`fractions.Fraction`) arithmetic and SHA-256 over deterministic ASCII
serializations. **No floating point is used.** Every search declares finite
caps; bounded finite-round evidence never proves unbounded hierarchy or
asymptotic closure. Committed Stage-A/Round-11 files are parsed as data with
recorded SHA-256; the lane reuses lane A1's canonical species namespace
(`experiments.round12_closure_model`) and implements its own composition DAGs,
composite decomposition checks, window-state metrics, growth metrics, cap and
equivalence sensitivity analysis, and re-ID counterexamples.

Reproduce from the repository root:

```bash
python3 -m experiments.round12_hierarchy.run_all
python3 -m pytest -q tests/test_round12_hierarchy.py
```

Note: Stage-A lanes `round12_rule110_closure` and `round12_panel_closure` were
not merged into this worktree. The lane therefore uses committed
`round12_closure_model` + `round12_bench` data and performs its own exact
bounded closure iterations for Rule 110 (second round) and Rules 54/184.

---

## 1. Conventions and definitions

* **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* **Ring:** cell `i` is bit `i`, cell `0` leftmost; `x'[i] = f(x[i-1],x[i],x[i+1]) mod N`;
  `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right for `s > 0`).
* **Background orbit / defect / species representative:** as in lane A1
  (`rule, background orbit, temporal period q, displacement d, canonical shape
  cycle, canonical anchor-step cycle, minimal periodic window width`). Spatial
  translation, temporal phase and background rotation are quotiented; reflection
  is quotiented only when declared AND the rule is reflection symmetric
  (`reflected_rule(110)=124 != 110`, `reflected_rule(54)=54`).
* **Composition event:** first-discovery or decomposition relation
  `participants -> event -> product` inside a declared closure round.
  Provenance DAG nodes are species IDs plus event nodes `K:<event_id>`;
  edges are `participant -> K:event -> product`. **Hierarchical depth** is the
  length of a longest composition chain measured in composition layers: roots
  have depth 0; a product has depth `1 + max(parent depths)` over all producer
  events. Acyclicity is checked by Kahn topological sort.
* **Composite decomposition (own exact check):** candidate `S` decomposes under
  same-kinematics shifted union if components `T, U` satisfy the same `rule`,
  `background_orbit`, `q`, `d`, `canonical_anchor_steps` as `S` and for every
  phase `r` the shifted supports `(T_r + off_a)` and `(U_r + off_b)` are
  disjoint with union `S_r` (one offset pair for the whole cycle). `rule` and
  `background_orbit` equality is mandatory; lane A1's
  `language.decomposable_species` omits them and produces exact false positives
  (see `H-ALIAS-01`). A **multi-component** scan extends this to disjoint unions
  of `k >= 2` shifted smaller same-kinematics components (declared caps:
  `max_components = 8`, `max_nodes = 20000`).
* **Window-word state cycle:** anchor-normalized window `[a_r, a_r + w - 1]`
  with `w = minimal_window_width`, anchor residue 0 at phase 0 relative to the
  canonical background orbit, anchor advancing by `canonical_anchor_steps`.
  Combined temporal period is `q * p / gcd(p, (d - s*q) mod p)` for pure-shift
  backgrounds and `lcm(q, L)` for block-shift backgrounds. Distinct window words
  and period match the committed Round-11 catalogue for all 12 catalogue species
  (literal words differ by the declared window anchor offset).
* **Conservation basis:** exact rational RREF nullspace of
  `count_out - count_in = 0` over the declared resolved reaction subtable only;
  unresolved/foreign/uncatalogued rows excluded and counted. Table-relative only;
  no microscopic/physical conservation claim.
* **Labels:** `proved` (exact finite statement within declared caps),
  `independently reproduced` (replayed committed claim), `numerically
  supported`, `conjectural`, `refuted`.

---

## 2. Provenance / composition DAGs (exact)

Composition DAGs are certified in `growth_metrics` / `composition` with exact
`dag_sha256`, acyclicity, roots, parent sets and depth per species.

### Rule 110 (committed round 1 + exact round-2 evaluation)

* **Round-0 conventions differ.**
  * Closure-model convention: roots = 7 committed table species
    (`R110-174fa…, 36c5…, 792f…, 7ccc…, 9bcc…, d0db…, fda1…`).
  * Wider Round-11 initial-scan convention: roots = 12 catalogue ∪ 8
    collision-scan species = **14 canonical species** (adds `R110-792f…` and
    `R110-3b48…` to the catalogue set; 6 catalogue/collision overlaps).
* **Round 1 (committed Φ):** 3 new emergent composite products from root pairs:
  * `R110-19f59f8ec126` (N01, `q=30, d=-8, w=38, cells_max=23`) from
    `36c5+792f` (56 committed keys);
  * `R110-590cfe045843` (N02, `q=4, d=-2, w=37, cells_max=21`) from
    `174f+792f` (56 keys);
  * `R110-3d4e233537d7` (N03, `q=7, d=0, w=20, cells_max=13`) from
    `d0db+174f`, `7ccc+174f`, `9bcc+174f` (126 keys).
* **Round 2 (our exact bounded evaluation):** the full approaching domain of the
  10-species round-1 state has **3,492 keys**: 544 root-root keys (verified
  key-for-key identical to the committed Round-11 table) plus **2,948 keys
  involving at least one round-1 emergent species**, evaluated directly with
  the exact radius-one ring evaluator (horizon 220, ring periods 70 → N=980,
  scales `[0,1]`, alignment list from committed records, `q_max=32`,
  `width_max=40`, `max_keys=4000`).
  * Raw direct outcomes: `unresolved 1888`, `emergent_resolved 874`,
    `annihilation 156`, `resolved_known 30` (sum 2948).
  * Cap-classified direct outcomes at `width_max=40`: 11 accepted new species,
    3 cap-exceeding (foreign) species / 116 keys.
  * Combined full round-2 outcomes at declared caps (3492 keys):
    `unresolved 2098`, `emergent_resolved 996`, `foreign 116`,
    `annihilation 252`, `resolved_known 30`. Unresolved fraction
    `2098/3492`.
  * 14 distinct canonical emergent species were found in the direct domain
    (11 accepted + 3 foreign); one of them, `R110-3b48b3036369` = Round-11
    collision species `R110-S02` (`q=30,d=-8,w=31`), is a root under the wider
    initial-scan convention and a round-2 discovery under the closure-model
    S0 convention (the remaining 13 are new canonical IDs absent from the
    Round-11 mapping).
  * Foreign species at `width_max=40`:
    `R110-06740003f525` (`q=4,d=-2,w=41`, 56 keys),
    `R110-f77de795a718` (`q=30,d=-8,w=41`, 30 keys),
    `R110-a999561ff799` (`q=30,d=-8,w=45`, 30 keys).
  * DAG (closure-model convention): **53 nodes, 87 edges, 7 roots, max depth
    2, acyclic**; wider initial-scan convention: **55 nodes, 75 edges, 14
    roots, max depth 2, acyclic**; `R110-3b48…` depth 0 vs 2 respectively.
* **Committed multi-body composition tests (Round-11, parsed as data):** 5 tests
  (arity 3/4); 4 pairwise-captured, 1 non-captured:
  `unresolved_pair_plus_third` with incoming `R110-S05,R110-S03,R110-S01` =
  canonical `d0db, 36c5, 792f` gives direct rigid emergent
  `q=7,e=0,w=46` (width 46 > round-2 relaxed max 45, > declared cap 40). It is a
  committed witness not canonicalized in this lane (no shapes in committed
  record) and lies outside the pairwise closure domain (`arity3_probes=[]`).

### Rule 54 (self-contained bounded iteration)

Full placement domain: for every species all `q*p` `(phase, anchor_residue)`
placements (`p=4`), approaching ordered pairs, scales `[0,1]`, horizon 220,
`q_max=32`, `width_max=40`, `max_keys=50000`. Primary trajectory uses pairwise
same-kinematics minimization after each round (own scan, no width-sum prefilter).

* Minimized trajectory, 4 rounds (288 / 544 / 800 / 2176 keys):
  * Round 1: emergent found `{w6-, w6+, N01 w7}`; width-6 clusters are exact
    unions of two width-2 solitons and removed (2); accepted
    `R54-2bc507f9e5c7` (`q=4,d=0,w=7`) — the canonical image of committed
    `R54-N01` (absent from lane A1's 23-species mapping).
  * Round 2: accepted `R54-fb683b83b5ad` (`q=4,d=0,w=8`); 2 width-6 clusters
    re-discovered and removed.
  * Round 3: accepted `R54-7519…` (`q=1,d=-1,w=26`), `R54-8296…`
    (`q=1,d=1,w=26`), `R54-7e1f…` (`q=4,d=0,w=11`); 8 decomposable clusters
    removed.
  * Round 4: accepted `R54-00b1…` (`q=4,d=0,w=15`), `R54-88f4…` (`w=19`),
    `R54-8ee3…` (`w=16`), `R54-c2cf…` (`w=12`); 20 decomposable clusters
    removed, including the width-26 movers (pairwise decomposition becomes
    possible only once intermediate width-10/14 clusters exist); **10
    cap-escaping keys** (q=1, widths 46–58 > 40).
  * DAG: **80 nodes, 138 edges, 3 roots, max depth 4, acyclic**.
* Unminimized 2-round branch: round 1 accepts 3 species (adds both width-6
  clusters), round 2 accepts 2 species (`w=8` and `w=11`; max new width 11 vs 8
  minimized), species count 8 vs 5; DAG 20 nodes, 36 edges, depth 2.

### Rule 184 (self-contained bounded iteration + committed composites)

* Alternating background (`p=2`): 2 width-1 roots, 8 collision keys
  (`annihilation 4`, `resolved_known 4`), 0 new species, DAG 2 nodes, depth 0.
  Round-11 committed seed scan removed 4 width-3 composite clusters.
* Zero background (`p=1`): 1 width-1 root, 0 collision keys, 0 new species,
  DAG 1 node, depth 0; 2 committed width-3/5 composite clusters removed.

---

## 3. Composite detection (exact)

* **Committed Round-11 decomposable removals (canonicalized here):**
  * Rule 54: `R54-163254ca09b1` (`q=1,d=-1,w=6`) and
    `R54-446eb0f09127` (`q=1,d=1,w=6`), each union of two width-2 solitons at
    offsets `(0,4)`; identical canonical IDs to the width-6 clusters our
    Rule-54 iteration re-discovers and removes each round.
  * Rule 184 alternating: 4 removed width-3 clusters map to canonical
    `R184-c2098…` / `R184-023e…` (shape `[0,1,2]`, three width-1 copies) and
    `R184-e6a4…` / `R184-7509…` (shape `[0,2]`, two width-1 copies).
  * Rule 184 zero: `R184-e3ca…` (two width-1 copies at offsets 0,2) and
    `R184-0ae3…` (additional width-1 component; multi-component scan decomposes
    it).
  * Own decomposition scan certifies all of these; retained width-1/2 roots and
    Rule-54 bound oscillators are not pairwise decomposable.
* **Multi-component gap (exact counterexample, `H-ALIAS-10`):** at Rule-54
  round 3 the retained width-26 movers `R54-7519…` and `R54-8296…` are **not**
  pairwise decomposable under the round-3 retained set (pairwise scan `{}`), but
  the multi-component scan decomposes each into **4 copies of a width-2
  soliton** (`17802…` / `8f61a…`). At round 4, once width-10/14 clusters appear
  in the found set, our pairwise scan removes both width-26 movers. Thus
  retained-species and width-growth verdicts depend on the minimization quotient
  and on round timing.
* **Cross-rule false positive (`H-ALIAS-01`):** lane A1's
  `language.decomposable_species` on the 23-species set reports
  `R54-17802…` and `R54-8f61a…` (width-2 Rule-54 movers) as unions of two
  width-1 **Rule-184** particles because it ignores rule/background identity.
  Our own scan returns `{}`.

---

## 4. Growth metrics (exact finite round data)

Definitions computed for every species: `q`, `d`, reduced velocity, minimal
window width / defect span, defect cells per phase (min/max/total/mean),
window-word state count and period, full window state space `q * 2^w`, committed
Round-11 boundary-transducer sizes where available (12 catalogue species only;
for emergent widths 20–45 full state-space enumeration is infeasible), new
species count, hierarchical depth, unresolved fraction, exact rational
conservation nullity.

### Rule 110 (`growth_metrics.rule110`)

| round | species | new | new width min–max | new depth | unresolved fraction | conservation nullity |
|---|---|---|---|---|---|---|
| 0 (S0=7 table) | 7 | – | – | 0 | n/a | n/a |
| 1 (committed, 544 keys) | 10 | 3 | 20–38 | 1 | 210/544 | 3 (rank 7/10 vars; 334 resolved rows) |
| 2 declared caps (3492 keys) | 21 | 11 | 24–37 | 2 | 2098/3492 | 0 (rank 21/21; 1278 equations; 116 foreign excluded) |
| 2 relaxed width cap (3492 keys) | 24 | 14 | 24–45 | 2 | 2098/3492 | 0 (rank 24/24; 1394 equations) |

Round-1 committed conservation: 334 resolved rows, 10 variables, rank 7,
nullity 3 (matches closure-model / Round-11 committed basis). Round-2
conservation: all exact nullity 0 (full column rank) both at declared caps and
relaxed cap; every resolved row verified against every basis vector (0 failures;
basis empty at nullity 0).

### Rule 54 minimized trajectory (`growth_metrics.rule54_minimized`)

| round | species after | keys | new accepted | new width max | new depth max | removed composites | unresolved fraction | conservation nullity (kept / all-found) |
|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 288 | 1 | 7 | 1 | 2 | 216/288 | 0 / 0 (rank 4/4; 72 eq all-found) |
| 2 | 5 | 544 | 1 | 8 | 2 | 2 | 416/544 | 0 / 0 |
| 3 | 8 | 800 | 3 | 26 | 3 | 8 | 606/800 | 0 / 0 |
| 4 | 10 | 2176 | 4 | 19 | 4 | 20 | 1743/2176 | 3 / 0 (round-4 kept basis verified 672 checks) |

Widths per round are max widths of accepted new species: `7, 8, 26, 19`
(strictly increasing for a 3-round streak; breaks at round 4 while depth
continues `1,2,3,4`). Unminimized branch: new counts `3, 2`; max widths `7, 11`.

### Rule 184 (`growth_metrics.rule184_*`)

Alternating: 2 roots, 1 round, 8 keys, 0 new, widths `{1}`; zero background:
1 root, 0 keys, 0 new, width `{1}`. No width/depth growth; bound composites are
exactly decomposable clusters removed by minimization.

### Cross-lane bench comparison (`bench_cross_lane`)

Committed Round-12 bench (own caps/canonicalization): Rule 110 weak closure
(2 species, widths `{7,14}`, 1 unresolved), Rule 54 strong closure (4 species,
widths `{2,6,10,14}`, background p=8 vs closure-model p=4), Rule 184 strong
closure (6 species, widths `{1,3}`). Bench dedup events: Rule 54 71, Rule 184
28; naive seed counting would inflate species counts. Bench exact cap-verdict
change on Rule 110: full caps → weak_closure (2 species, 1 unresolved);
`collision_horizon=16` → strong_closure (0 unresolved); `q_max=2` → vacuous
(0 species).

---

## 5. Growth verdicts (bounded labels)

* **Rule 110 — declared caps (`width_max=40`):** bounded **non-closure cap
  escape** (3 foreign species, 116 keys); accepted new widths `24–37` so the
  accepted max width does not increase (37 < 38), though hierarchical depth
  increases 1 → 2 and new-species count increases 3 → 11.
* **Rule 110 — relaxed width cap (≥45):** bounded **hierarchy** evidence:
  round-1 new max width 38 (depth 1) → round-2 new max width 45 (depth 2),
  strictly increasing, with no foreign outcomes. Unbounded hierarchy is **not**
  proved (finite rounds; 2098/3492 unresolved).
* **Rule 54 — minimized:** rounds 1–3: bounded hierarchy (strict width
  7 < 8 < 26 and depth 1 → 2 → 3, no cap escape). Through round 4: bounded
  **non-closure cap escape** (10 foreign keys, widths 46–58) while depth still
  strictly increases to 4 and width becomes non-monotone (26 → 19).
  Decomposable-cluster width growth is a re-ID artifact (removed each round);
  width-26 movers require multi-component detection at round 3.
* **Rule 184:** bounded **strong closure without growth** in both backgrounds.

No rule exhibits a proved unbounded hierarchy. Exact finite round data,
cap thresholds and obstruction witnesses are in `data/results.json`.

---

## 6. Negative / control analysis (caps, aliasing, re-ID)

* **Width-cap threshold maps (exact):**
  * Rule 110 round 1: cap `<20` accepts 0; `20–36` accepts 1 (`N03`, 112 keys
    foreign); `37` accepts 2; `≥38` accepts all 3.
  * Rule 110 round 2: cap `24 → 1/13` accepted/foreign species (83/791 keys);
    `27 → 2/12`; `31 → 4/10`; `33 → 5/9`; `34 → 8/6`; `37–40 → 11/3`
    (758/116 keys); `41–44 → 13/1` (844/30); `≥45 → 14/0` (874/0).
  * Rule 110 round 2 q-cap: `q_max=4` accepts 1 (818 foreign keys); `7`
    accepts 3 (609 foreign); `≥30` accepts 14.
  * Rule 54 round 4: 10 cap-escaping keys (all q=1, widths 46, 50, 54, 58;
    max width 58).
* **Equivalence sensitivity:**
  * Reflection: Rule 54 `allow_reflection=True` merges `R54-17802…` and
    `R54-8f61a…` into `R54-866334033162` (species count 3 → 2; velocities −1/+1
    collapse); Rule 110 rejects reflection (`reflected_rule=124 != 110`).
  * Coarse keys on the 14 round-2 Rule-110 species: `(q,d)` → 3 classes
    (11 collapsed), `(q,d,width)` → 9 classes (5 collapsed),
    `(q,d,width,cells)` → 12 classes (2 collapsed); on all 23 canonical species
    these give 7 / 14 / 16 classes. Example `(q,d,width)` merge:
    `R110-07aa…` and `R110-3b48…` both `(30,−8,31)` but distinct shapes/cells.
  * Temporal period doubling (`q→2q, d→2d`) and cyclic phase rotation
    canonicalize to the identical ID for `R110-d0db…` and `R110-19f5…`.
  * Alignment/key dedup: committed N01/N02/N03 have alignment counts 30/4/7 and
    discovered-in key counts 56/56/126 but canonicalize to 1 species each.
  * Round-0 boundary: `R110-3b48…` is a root of depth 0 under the wider
    initial-scan convention and a depth-2 round-2 discovery under S0; round-2
    new count is 11 accepted / 14 relaxed under S0 and 10 / 13 under the wider
    root convention.
  * Cross-lane namespace: bench Rule-110 IDs map by exact shape-cycle rotation
    to `R110-d0db…` and `R110-36c5…` (different IDs); naive union gives 19
    Rule-110 species vs 17 canonical. Bench Rule-184 IDs canonicalize exactly
    onto the 2 retained + 4 decomposable-removed closure IDs (naive union 9 vs
    canonical 7). Bench Rule-54 background p=8 gives 4 species widths
    `2,6,10,14`, whereas closure-model p=4 retains 3 species.
  * Minimization choice: Rule 54 minimized vs unminimized trajectories diverge
    after round 1 (unminimized finds width-11 bound state in round 2 that the
    minimized trajectory finds only at round 3; species 8 vs 5 at round 2).
* **Ten exact re-ID/aliasing counterexamples** are enumerated in
  `negative_controls.reid_aliasing_counterexamples` (`H-ALIAS-01` … `H-ALIAS-10`).

---

## 7. What is needed for an unbounded-hierarchy theorem

Finite declared rounds/caps cannot prove unbounded hierarchy. A proof needs:

1. a declared infinite family of canonical species `S_n` with computable
   width `w_n → ∞` and an explicit formation/embedding rule (or renorm/induction
   operator) producing `S_{n+1}` from earlier species;
2. a proof that the declared canonical equivalence does **not** identify `S_n`
   with smaller species, and that same-kinematics shifted-union minimization
   (pairwise and multi-component) does not remove `S_n`;
3. an exact inductive spacetime persistence/rigidity certificate for all `t`
   (not a finite-horizon residual certificate);
4. proof that every closure round adds a genuinely new canonical species with
   strictly increasing invariant, or an explicit infinite cap-escape family.

Observed obstructions: Rule-110 round-2 width-41/45 products exceed
`width_max=40`; Rule-54 width growth breaks at round 4 while depth continues;
multi-component minimization removes retained width-26 movers; Rule-184 has no
growth; bench caps switch Rule-110 between weak/strong/vacuous verdicts.

---

## 8. Labels, limitations, open risks

* **Proved (exact finite):** all counts, DAGs, decompositions, cap-threshold
  maps, conservation bases and negative witnesses in `data/results.json` under
  the declared caps and exact arithmetic.
* **Independently reproduced:** committed Round-11 producer pairs, widths and
  conservation basis; Rule-54 committed N01; bench ID mappings (by exact shape
  canonicalization); committed decomposable removals.
* **Conjectural / open:** unbounded hierarchy, eventual closure or non-closure
  beyond declared caps; no asymptotic/exponent claim.
* **Limitations:** direct round-2 evaluation uses the A1 evaluator with
  `residual_window=90, residual_q_max=30, residual_span_max=80`; products with
  larger period/span would be classified unresolved/foreign within caps.
  Rule-54/184 iterations use the full `(phase, anchor_residue)` placement domain
  (stronger than the committed alignment lists); Rule-110 round 2 uses the
  committed alignment lists and does not evaluate keys solely among roots again
  (exactly reused from the committed table). Boundary transducers are reported
  only for the 12 catalogue species; emergent widths make full state-space
  enumeration infeasible. Conservation is table-relative only.
* **Open risk:** Stage-A lanes A2/A3 were absent in this worktree; their later
  integration may yield additional closure rounds and should be reconciled
  against these canonical IDs, caps and verdicts.

## 9. Next step

Integrate with merged `rule110_closure` / `panel_closure` per-round species
tables if they add rounds beyond round 2; re-run `run_all` with reconciled caps
and check whether the Rule-110 relaxed-hierarchy streak (38 → 45) and the
Rule-54 depth streak (1 → 4) continue or hit a certified fixed point; attempt an
inductive persistence/width lower-bound argument for the Rule-110 `q=30,d=-8`
family or an explicit cap-escape sequence.
