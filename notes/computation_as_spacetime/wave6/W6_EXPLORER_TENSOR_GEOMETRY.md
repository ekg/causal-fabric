# W6 — Interactive R9 explorer extension: star-of-corners tensor factorization and reconstructed geometry

*Wave-6 lane: extend the existing standalone R9 explorer
(`experiments/computation_as_spacetime/wave4/R9_explorer/`) with two
interactive, self-contained offline panels while preserving all existing panels
and tests. No commit; no frozen prior file edited; no physical, quantum-gravity,
curvature, agency, selection or novelty claim.*

Evidence labels: **[E]** exact computation/experiment produced or recomputed in
this pass; **[I]** inherited exact committed internal result (read directly);
**[P]** primary external source read in this session; **[D]** definitional /
derived bookkeeping; **[O]** open or not checked.

## 0. Orientation record (required by `WAVE6_BRIEF.md`; cites `DIRECTION.md`)

1. **Conceptual question (from `DIRECTION.md`).** `DIRECTION.md` separates
   observable behaviour/interventions, causal realization, and geometric or
   other mathematical representation, and warns that supplied, recoverable,
   intrinsic, necessary and emergent structure are different questions; no
   primitive metric/dimension/graph topology is privileged, and low diameter is
   not spatial dimension. The assigned extension makes two previously static
   explorer topics genuinely interactive: (a) a *two-component factorization*
   obstruction (star-of-corners `E_m`, join loss, lossless hidden-copy premium)
   relative to a declared component split; and (b) *geometry* as supplied
   carrier/metric vs reconstructed observer/behavioural structure on exact
   finite carriers. The conceptual question is whether the observer can see,
   exactly, what is assumed (factorization, carrier, metric) versus what is
   reconstructed or obstructed, without turning a finite display into a
   physical/geometric claim.

2. **Alternatives, competing formulations, assumptions.**
   - *Tensor panel.* (i) `E_m` as a static two-component observable relation in
     the T8 charted-refinement class; (ii) the R12 operational deterministic
     all-shared-action transition/mask class, where the observable is the
     transition/mask/output table and minimal-profile realizations may alter
     the reachable incidence. These are not the same class (T8 §2; R12 scope).
     (iii) Hidden-copy centre splitting `(r,s)` with `rs ≥ m` is a different
     cost model from fixed-role disjoint box partition (`Q = m+1`). β, bp, L1
     and premium are relative to the declared two-component factorization;
     merging the two components makes any relation a single unary box.
   - *Parity tensor.* We use the **even-parity** 3-bit support
     `{000,011,101,110}` (`T = 1` iff `x⊕y⊕z = 0`). A web summary for the
     *odd-parity* convention reported real rank 3; that is a different tensor.
     Our even-parity rank-2 decomposition is checked symbolically/exactly in
     the generator.
   - *Geometry panel.* (i) Supplied carrier graph `G=(V,E)` and supplied graph
     metric (degree, diameter, BFS balls, shell growth, doubling bounds,
     separators, frontier); (ii) R3 anonymous-observer overlap reconstruction
     from causal templates (class, edge F1, graded rank); (iii) R14 behavioural
     status under one uniform rule (local effective dependence, repair, code,
     accumulation). These layers are displayed separately, never merged.
   - Two exact R3/R14 instances of random-4-regular and rewired-torus use
     different seeds/construction algorithms; the panel uses the six R14
     carriers and shows R3's own exact instances in a separate cross-check
     table. No graph is silently conflated.
   - Doubling conventions differ: R3's `R3` scale `R` covers radius-`R` balls
     by radius-`R/2` balls (R=1 is singleton cover); R14's scale `r` covers
     radius-`2r` balls by radius-`r` balls (so R14 `r=1` equals R3 `R=2`).
     Both are labelled in the panel/tables.
   - R14 uses the corrected T13-C rule (`blank` with no bit neighbour stays
     `blank`; T13-C literal rule sent it to `inert`); the exact P4 trace is
     displayed and asserted.

3. **What counts as advance / boundary / failure.**
   - *Advance:* a deterministic stdlib-only generator recomputes both panels
     from definitions and cross-checks every displayed value against R8/R12
     (tensor) and R3/R14 (geometry); the interactive controls (m, unrestricted
     vs lossless hidden-copy allocation `(r,s)`, ball centre and radius) update
     a matrix/graph or adjacency-matrix highlight, live exact readouts and text
     tables; pure lab-core functions are independently exercised in Node; ARIA
     tabs are now 8 with text alternatives and no external resources.
   - *Boundary:* the star-of-corners premium is unbounded only in the static
     charted-refinement class and only relative to the declared two-component
     factorization; R12 operational fixed-R bound and zero-premium exhaustive
     boxes remain visible as a contrast. Geometry metrics remain supplied
     graph metrics; R14 random/rewired carriers differ from R3's exact seeds;
     N=36 doubling/separator values are bounds, not exact optima.
   - *Failure:* would be hardcoded readouts not recomputable from definitions,
     controls not updating highlighting/readouts, colour-only encoding, ARIA
     tabs < 8, external resources, or any wording that presents `E_m` as an
     operational theorem or supplied metrics as reconstructible/forced.

4. **Avoiding proxy progress.** The deliverable is not the number of tabs,
   panels, tests or assertions. Progress here means: the exact static-vs-
   operational and supplied-vs-reconstructed distinctions are manipulable and
   inspectable, and their boundary statements are preserved in the generated
   artifact and tests. Exact enumeration and checks are evidence, not the
   conceptual result; no scalar proxy for geometry or generativity is added.

5. **Unresolved / redirection.**
   - **[O]** The R12 operational unbounded-premium lift (W6-A) is untouched:
     deterministic all-shared-action tables still have fixed-R premium ≤ R−1
     and zero premium on the exhaustive R=3/R=4 boxes; only the preserved
     Round-34 witness gives operational premium 3/3. The star-of-corners
     propeller remains a static charted-refinement result.
   - **[O]** Exact minimum doubling cover numbers for the N=36 carriers are not
     computed; the panel shows order-dependent greedy packing lower bounds and
     greedy cover upper bounds (equal, hence exact, only when they coincide).
   - **[O]** R3 and R14 exact random-regular / rewired carriers are different
     seed instances; no single graph matches both sets of committed metrics.
   - **[O]** Factorization beyond the declared two-component split (more than
     two components, non-functional/partial participation) is not visualised.
   - These findings do not refute the current objective; they make the boundary
     explicit for W6-A (operational lift) and W6-C (matched-carrier geometry).
     No physical/quantum-gravity/curvature/agency or novelty claim is made.

## 1. Definitions implemented

### 1.1 Panel 7 — star-of-corners `E_m` (T8 Theorem 3; **[I]** note read, **[E]** recomputed)

For `m ≥ 2`, `S1 = S2 = {a0,a1,…,a_m}` and
`E_m = {(a0,a0)} ∪ ⋃_{i=1..m} {(a0,a_i),(a_i,a0),(a_i,a_i)}`, so
`|E_m| = 3m+1`.

- **β(E_m)** = minimum number of boxes `A×B ⊆ E_m` whose union is `E_m`
  (biclique cover / Boolean rank). Recomputed by enumerating all boxes inside
  `E_m` and exact BFS over union masks.
- **bp(E_m)** = minimum number of pairwise-disjoint boxes `A×B ⊆ E_m`
  covering `E_m` (biclique partition). Recomputed by exact subset DP.
- **L1 unstratified** = `|J1(E_m)\E_m| = (m+1)² − |E_m| = m(m−1)`.
- **Chart-wise `L1^cov`** for a charting = `Σ_q (|A_q||B_q| − |fibre_q|)`.
  For the unrestricted `Q=m` corner charting, the centre `(a0,a0)` is owned by
  one chart and is in the box closure of all `m` corners, giving `L1^cov=m−1`.
- **Hidden-copy allocation `(r,s)`**: split the centre role `a0` into `r` copies
  on side 1 and `s` copies on side 2; chart `i` (role `a_i`) uses a distinct
  centre-copy pair `(r_i,s_i)`. If `rs ≥ m`, all `m` boxes are pairwise
  disjoint and `L1^cov=0`; profile is `(m+r, m+s)`, peak `m+max(r,s)`, total
  `2m+r+s`. Unrestricted baseline is `r=s=1`: peak `m+1`, total `2m+2`.
- **Premiums** against that baseline: peak `max(r,s)−1`, total `r+s−2`;
  minima over `r,s≥1, rs≥m`: peak `⌈√m⌉−1`, total
  `min_r(r+⌈m/r⌉)−2`. Allowing `Q=m+1` fixed-role disjoint boxes
  (`{a0}×{a0..a_m}` and `{a_i}×{a0,a_i}`) gives zero premium; the exact static
  Pareto frontier is `(Q=m, peak m+⌈√m⌉)` vs `(Q≥m+1, peak m+1)`.
- **Box-nerve**: vertices `Q`, simplex iff all constituent boxes intersect.
  For the minimal `m`-cover of `E_m`, all boxes contain the centre, so the
  nerve is the full `(m−1)`-simplex (`c=1`, `H1=0`). After valid hidden-copy
  splitting, boxes are disjoint, so the nerve is `m` isolated vertices
  (`c=m`, `H1=0`). `H1` over GF(2) is computed from boundary ranks `∂0`, `∂1`.
- **Parity tensor** (even-parity 3-bit support): exact real matrix flattening
  rank lower bound 2; explicit rank-2 real decomposition
  `T = ½(1,1)⊗(1,1)⊗(1,1) + ½(1,−1)⊗(1,−1)⊗(1,−1)` verified for all 8
  entries; Boolean rank = exact minimum 3D subcube cover = 4 (all contained
  boxes are singletons).
- **Cross-check anchors.** R8 single corner `E5={(1,1),(1,2),(2,1)}` on
  `{1,2}²`: box closure size 4, join loss 1, gluing order 2, missing `[2,2]`
  (matches R8 stored values). R8 parity `E_3` at `A=1`: β=4, unstratified join
  loss 4. R8 complete-availability premium sequence is a *different*
  incidence-splitting family (`m(⌈√m⌉−1)`), labelled as such. R12 operational
  anchors: exhaustive R=3/A=1 (`576` specs, `72` feasible, all premium 0, raw
  join loss 0, box-nerve H1=0), exhaustive R=4 grid/A=1 (`256`/`24`, all
  premium 0), preserved Round-34 witness (unrestricted peak/total 3/6,
  lossless 6/9, premiums 3/3; raw join loss 1; ρ=3; box-nerve H1=0), fixed-R
  theorem T4.

### 1.2 Panel 8 — exact finite carriers, supplied metric vs reconstruction

Six R14 `main_carriers` (N=36) exactly constructed and cross-checked:

| id | construction | source note |
|---|---|---|
| `torus_6x6` | 6×6 toroidal grid `C6×C6` | adjacency identical to R3 `grid_6x6_torus` |
| `rewired_torus_6x6` | R14 `rewire_regular(torus(6), swaps=72, seed=1440)` | R14 exact instance; same `4^36` degree sequence as torus |
| `cycle_36` | cycle `C36` | adjacency identical to R3 `cycle_36` |
| `path_36` | path `P36` | adjacency identical to R3 `path_36` |
| `binary_tree_heap_36` | complete array-heap binary tree | adjacency identical to R3 `tree_36` |
| `random_4regular_36` | R14 stub matching, `d=4, seed=1436` | R14 exact instance; R3 `random_4reg_36_r0` is a different seed |

Generator recomputes from each adjacency list: degree sequence, diameter,
radius, mean distance, eccentricities, BFS ball sizes at every radius and
shell sizes, R14 doubling bounds at scales `r=1,2` (cover each radius-`2r`
ball by radius-`r` balls; greedy upper + order-dependent greedy packing lower),
β=2/3 balanced separators (`max_k=3` exhaustive; BFS-ball upper bound if not
found), frontier at r=2, and asserts equality with R14 committed values (and
R3 growth/observer fields for identical graphs). Interactive radius `R`
(`0..diameter`) highlights `B(c,R)`; live doubling uses half-radius
`h=floor(R/2)` (`R=1` singleton cover exact; `R≥2` packing lower/greedy upper,
exact when equal). `R=2` and `R=4` live scales coincide with R14 `r1`/`r2`
per-centre bounds.

**Supplied vs reconstructed labels in UI:** supplied = carrier graph and graph
metric; reconstructed/behavioural = R3 anonymous-observer overlap graph and
R14 local effective dependence / repair / code / accumulation. R3 exact
independent instances (`random_4reg_36_r0`, `rewired_grid_36_r0`) are shown in
a separate R3 table. R3 boundary control `C4×C4 = Q4` (bijection true, edges
preserved true; observer predicts `low_diameter` not `2d_grid`; F1 0.571429)
is preserved; R14 T13-C correction and P4 heal trace are asserted and shown.

## 2. Exact results ([E], cross-checked to [I])

### 2.1 Panel 7 values

| m | \|E_m\| | β | bp | L1 unstrat | unrestricted Q=m L1^cov / peak / total | nerve c / H1 | lossless min peak / total | peak prem / total prem | valid allocs |
|---:|---:|---:|---:|---:|---|---:|---|---:|---:|
| 2 | 7 | 2 | 3 | 2 | 1 / 3 / 6 | 1 / 0 | 4 / 7 | 1 / 1 | 3 |
| 3 | 10 | 3 | 4 | 6 | 2 / 4 / 8 | 1 / 0 | 5 / 10 | 1 / 2 | 6 |
| 4 | 13 | 4 | 5 | 12 | 3 / 5 / 10 | 1 / 0 | 6 / 12 | 1 / 2 | 11 |
| 5 | 16 | 5 | 6 | 20 | 4 / 6 / 12 | 1 / 0 | 8 / 15 | 2 / 3 | 17 |

Every valid allocation (`rs ≥ m`) has `L1^cov=0`, `distinct centre pairs=m`,
nerve `c=m`, `H1=0`; all 17 valid m=5 allocations are in the embedded table.
Unrestricted `r=s=1` is detected as `rs=1 < m` (not lossless) and has nerve
full simplex `V=m`, `E=C(m,2)`, `T=C(m,3)`, `c=1`, `H1=0`. Invalid selection
example `m=5,r=1,s=2` (the only forced-invalid example in tests) gives
`distinct=2`, `L1^cov=3`, nerve `V=5,E=4,T=1,c=2,H1=0` — live feedback rather
than silently blocking the control.

Parity tensor: real rank 2, Boolean rank 4, flatten rank 2, 4 contained 3D
boxes, max box size 1, decomposition verified true. L4 stored ranks `2/4`
and R8 `E_3` β=4 match.

R8/R12 anchors asserted in generator: corner closure 4 / loss 1 / ord 2 /
missing `[2,2]`; parity join loss 4; R12 R=3 576/72 zero-premium distribution,
R=4 256/24 zero-premium distribution, witness raw join loss 1 / ρ=3 / nerve
H1=0 / 9 reachable pairs, Round-34 peak 3→6 and total 6→9 premiums 3/3.

### 2.2 Panel 8 values

| carrier | deg seq | diam / rad | ball r2 mean | R14 dbl r1 max/mean (packing max/mean) | R14 dbl r2 max/mean | sep β=2/3 | synt cone r3 mean | local eff | repair | accum blocks |
|---|---|---:|---:|---|---|---|---:|---:|---|---:|
| torus_6x6 | 4×36 | 6 / 6 | 13.0000 | 4 / 4.0 (3 / 2.9444) | 4 / 3.6667 | [4,8] | 23.0 | 1.0 | pass | 2 |
| rewired_torus_6x6 | 4×36 | 5 / 4 | 15.7222 | 7 / 4.4444 (4 / 3.2222) | 4 / 3.0278 | [4,8] | 31.5 | 1.0 | pass | 2 |
| cycle_36 | 2×36 | 18 / 18 | 5.0000 | 3 / 2.0278 (2 / 1.9722) | 3 / 2.0833 | exact 2 | 7.0 | 1.0 | pass | 6 |
| path_36 | 2×34,1×2 | 35 / 18 | 4.8333 | 2 / 1.9444 (2 / 1.9444) | 2 / 1.9444 | exact 1 | 6.5 | 1.0 | pass | 6 |
| binary_tree_heap_36 | 3×?,2×?,1×? | 9 / 5 | 5.7222 | 4 / 1.7778 (3 / 1.6667) | 5 / 1.9722 | exact 1 | 9.0 | 1.0 | pass | 3 |
| random_4regular_36 | 4×36 | 4 / 4 | 15.8889 | 6 / 4.3611 (4 / 3.2500) | 4 / 4.0000 | [4,9] | 29.0 | 1.0 | pass | 2 |

Exact tree degree sequence from data: `333333333333333322111111111111111111`
(16 threes, 2 twos, 18 ones). All six: repair pass, max heal 3, 0 failures,
n_deletion_sets 199/197/2386/2386/396/198; code pass, exact min distance 4;
effective local slots 1.0; accumulation capacity 2/2/6/6/3/2; supplied writes
persist; endogenous growth claimed false; conditional bounds pass. R14
`size_series` exact accumulation capacities for N=16/36/64 are shown in details
data (cycle 2→6→10, torus 1→2→4, heap tree 2→3→5, random 1→2→3, rewired
1→2→3).

Torus vs rewired same degree sequence `4^36`: diameter 6 vs 5; radius 6 vs 4;
ball r2 mean 13.0 vs 15.7222; doubling r1 greedy max 4 vs 7; separator [4,8]
both; frontier r2 vertex boundary mean 10.0 vs 16.22; syntactic cone r3 mean
23.0 vs 31.5; repair pass/pass; accumulation 2/2.

R3 exact cross-check (R3 graph instances, β=1/2 separator convention): path
`1d_ordered` F1 1.0; cycle `1d_ordered` 1.0; grid_6x6_torus `2d_grid` F1
0.666667 (precision 0.5, recall 1.0; 144 predicted vs 72 true edges); tree
`tree` F1 1.0; random_4reg_36_r0 `low_diameter` F1 0.911392 (86 vs 72);
rewired_grid_36_r0 `low_diameter` F1 0.86747 (94 vs 72). R3 torus diameter 6 vs
R3 rewired r0 diameter 5; R3 growth exponents 1.378512 vs 1.536053. R3 boundary
`C4×C4 = Q4`: bijection/edges preserved true; observer predicted
`low_diameter`, target `2d_grid`, F1 0.571429.

## 3. Evidence, commands, checks

### 3.1 Generator changes and independent assertions

`generate_explorer.py` now hashes 10 committed JSON sources (six prior plus
`wave3_R3`, `wave4_R8`, `wave5_R12`, `wave5_R14`); builds
`tensor_factorization` and `geometry`; asserts all values above from
definitions and cross-checks; bumps embedded schema to
`computation_as_spacetime_R9_explorer_v2` (ledger 8 rows). It remains stdlib
only and deterministic. Source hashing uses raw file bytes for the nine
deterministic sources and a stable canonical JSON core digest for `wave2_L1`
(excluding volatile `runtime_seconds`/`generated_utc`), so an L1 rerun does
not invalidate the committed explorer (see §3.4).

### 3.2 Validation commands run (exact)

From repository root:

```bash
python3 experiments/computation_as_spacetime/wave4/R9_explorer/generate_explorer.py
python3 -m unittest discover -s experiments/computation_as_spacetime/wave4/R9_explorer -p 'test_*.py' -v
node experiments/computation_as_spacetime/wave4/R9_explorer/test_core.mjs
```

Outputs in this pass:

- generator (post-verification fix, 2027-01-02): `wrote .../index.html
  (219319 bytes); CA events=117, families=12, star_m=[2, 3, 4, 5],
  carriers=6, sources=10`; SHA-256
  `cde4fa3c0405e5fa0cce924536658603278e9c577586b8d65c706821c246ad7b`.
  (Pre-fix output was 218,799 bytes with 11 unittest cases; the size grew by
  the source-hash scope metadata/caption.)
- Python unittest: **Ran 12 tests ... OK** (includes freshness/determinism,
  source hashes with canonical-core L1 check, volatile-field-invariance test,
  self-containment/no external resources, ARIA ≥8 tabs/panels, exact headline
  values for both new panels, and independent recomputation of star
  β/bp/premium/allocation and torus live ball/doubling).
- Node: **`test_core.mjs: 421 exact checks passed`** (includes pure-core
  `starBeta`/`starBp`/`starRelation`/`starAllocation`/`boxNerve`/`parityTensorRanks`/
  `allDistances`/`ballInfo`/`liveDoubling`, all embedded exact values, DOM stub
  initialization of panels 1–8, and invocation of wired DOM handlers for tensor
  m/mode/r/s changes and geometry carrier/radius/centre changes).

### 3.3 Primary-source evidence (`[P]`, fetched/read in this session)

- **R. Fagin (1977), “Multivalued Dependencies and a New Normal Form for
  Relational Databases,” ACM TODS 2(3):262–278**, PDF
  `https://www.comp.nus.edu.sg/~lingtw/papers/fagin.pdf` fetched: journal line
  p. 262; **Theorem 1 p. 266**: “`X↠Y` holds for the relation `R(X,Y,Z)` iff
  `R` is the join of its projections `R1(X,Y)` and `R2(X,Z)`”; proof on p. 266
  states tuple exchange “Whenever `(x,y,z)` and `(x,y',z')` are tuples of `R`,
  then so are `(x,y',z)` and `(x,y,z')`”; **Proposition 3 p. 271** states the
  same tuple-exchange characterization; generalized join dependence stated
  p. 267. Supports the MVD/join-loss reading; not claimed novel.
- **D. J. Siewert, University of Colorado at Denver dissertation, title page
  year 2000** (the prior T8 note lists 1994; the fetched primary title page
  says “2000”), *Biclique Covers and Partitions of Bipartite Graphs and
  Digraphs and Related Matrix Ranks of {0,1}-Matrices*, PDF
  `https://digital.auraria.edu/downloads/99apd-h1h73/AA00002382_00001.pdf`
  fetched: **biclique cover number `bc(G)` and biclique partition number
  `bp(G)` definitions, thesis p. 4 / PDF p. 13**; example digraph D covered by
  2 vs partitioned into 3 bicliques Figures 1.1–1.3, thesis pp. 5–6; Boolean
  rank definition thesis p. 6 / PDF p. 15; Lemma 1.2.1 (Boolean rank = `bc`)
  p. 7; Lemma 1.2.2 (nonnegative integer rank = `bp`) p. 9; basic inequalities
  p. 14. This grounds β/bp terminology; the `E_m` family itself is an internal
  T8 construction, not taken from the thesis.
- **A. Gupta, R. Krauthgamer, J. R. Lee (2003), “Bounded geometries, fractals,
  and low-distortion embeddings,” FOCS 2003**, PDF
  `https://cs.nyu.edu/~anupamg/papers/focs03b.pdf` fetched: p. 1 abstract
  defines “The doubling constant of a metric space `(X,d)` is the smallest
  value `λ` such that every ball in `X` can be covered by `λ` balls of half
  the radius. The doubling dimension of `X` is then defined as
  `dim(X)=log2 λ`”; alternatively diameter-2r formulation and equivalence up
  to factor 2 on p. 3 (Section 1.3). Grounds the doubling terminology used in
  R3/R14 and this panel; the finite greedy bounds are not claimed exact.

Additional searches (leads, not used as proof): “star of corners biclique cover
partition fooling set” found no standard term “star of corners,” only standard
fooling-set/biclique terminology (e.g. BU CS 591 lecture notes); “Boolean
tensor rank real tensor rank parity tensor” returned a summary for the
**odd-parity** 2×2×2 tensor with real rank 3 (different tensor from our
even-parity support); our even-parity rank 2 is proved by the explicit
decomposition in the generator and cross-checked against Wave-2 L4/R8 stored
values. No novelty is claimed for Boolean rank, biclique cover/partition, MVD
joins, doubling dimension or tensor rank.

### 3.4 Post-verification robustness fix: stable L1 source digest (2027-01-02)

`VERIFICATION_WAVE6.md` §4.3 found that R9 pinned the full-file SHA-256 of
`experiments/computation_as_spacetime/wave2/L1_ca_spacetime/results.json`,
which embeds volatile `runtime_seconds` and `generated_utc`; a required L1
rerun therefore invalidated three R9 freshness/source-hash tests even though
all canonical L1 content was unchanged. `generate_explorer.py` now computes
`wave2_L1`'s embedded source `sha256` as the canonical JSON core digest
(`json.dumps(sort_keys=True, separators=(',',':'), ensure_ascii=True)` over
top-level keys excluding `runtime_seconds` and `generated_utc`), records
`hash_scope: "canonical_core"` and `excluded_volatile_fields`, and keeps
raw-file digests for the other nine sources. `test_explorer.py` verifies this
scope and adds `test_l1_source_digest_ignores_volatile_fields`.

Fresh-L1 evidence: rerunning `L1_ca_spacetime/run_experiment.py` changed the
volatile fields (`runtime_seconds` 7.31 → 7.11; `generated_utc`
`2027-01-02T03:19:58Z` → `2027-01-02T03:41:25Z`) and the full-file hash
(`bcd44ba5783b7f36f8b55bcd0051bd2bfc267b8f02566e42e49dbe2c94c128a2` →
`e282ede2ad01371ca23eeebf9ffaccccd356bf71edc9c023fbc0c02219489e6d`), while
the canonical core digest stayed
`6fd41594237fbf55bdcb9ef6df87deb180feeb3266fae2b623e5178312aef1cd`.
All 12 Python tests and `test_core.mjs` (421 checks) passed again without
regenerating `index.html`; a fresh generator run to a temporary directory was
byte-identical to the committed `index.html` (219,319 bytes, SHA-256
`cde4fa3c0405e5fa0cce924536658603278e9c577586b8d65c706821c246ad7b`). All eight
panels/interactions remain present and tested.

## 4. Changed files

- `experiments/computation_as_spacetime/wave4/R9_explorer/generate_explorer.py`
- `experiments/computation_as_spacetime/wave4/R9_explorer/template.html`
- `experiments/computation_as_spacetime/wave4/R9_explorer/index.html`
  (regenerated deterministically; 219319 bytes, SHA-256
  `cde4fa3c0405e5fa0cce924536658603278e9c577586b8d65c706821c246ad7b`)
- `experiments/computation_as_spacetime/wave4/R9_explorer/test_explorer.py`
- `experiments/computation_as_spacetime/wave4/R9_explorer/test_core.mjs`
- `experiments/computation_as_spacetime/wave4/R9_explorer/README.md`
- `notes/computation_as_spacetime/wave6/W6_EXPLORER_TENSOR_GEOMETRY.md`
  (this note)

No staged files; no commit; no prior/frozen file edited.

## 5. Residual risks and qualifications

- **Class boundary:** `E_m` results are static charted-refinement results; the
  panel explicitly contrasts R12 operational class. Do not cite the panel as
  an operational unbounded premium.
- **Factorization relativity:** β/bp/L1/premium are for the declared
  two-component factorization; merging components trivializes them; more than
  two components / partial participation not covered.
- **Tensor convention:** parity tensor is even-parity support only; the
  odd-parity tensor is different (search summary real rank 3). Boolean tensor
  rank is computed for the 3D subcube cover definition, not a general
  higher-order Boolean rank theorem.
- **Geometry instance mismatch:** R14 random/rewired carriers differ from R3's
  `random_4reg_36_r0` / `rewired_grid_36_r0` (different seeds/algorithms); R3
  values are kept in a separate table and never attached to the R14 carriers.
- **Finite bounds:** N=36 doubling values are greedy upper and order-dependent
  greedy packing lower bounds (exact only if they coincide; exact on the N=16
  Q4 control in R14); torus/random/rewired separators are `[4, upper]`
  intervals, not exact optima; ball growth is finite `r ≤ diameter`; no
  asymptotic dimension or continuum claim.
- **Interactive invalid states:** tensor lossless mode permits selecting
  `(r,s)` with `rs<m`; status/readout explicitly marks it not lossless and the
  exact overlap loss is still computed; valid lossless allocations are listed
  separately with `rs≥m`.
- **Rule correction:** R14 corrects the literal T13-C rule; P4 heals at `t=3`
  only under the deferred-blank rule. The panel displays the correction/trace
  and does not claim the literal T13-C rule heals.
- **Presentation:** all coordinates, matrix orderings, colours, grid layouts
  and adjacency-matrix orderings are presentation only; no intrinsic geometry
  or physical claim is made.
- **Source-hash scope:** `wave2_L1` is embedded by canonical core digest
excluding only `runtime_seconds`/`generated_utc`; volatile L1 reruns no longer
invalidate R9, but any canonical L1 content change still requires
regenerating `index.html`. Other nine sources use raw-file hashes.
- **[O]** R12 operational lift, exact N=36 doubling optima, single unified
  R3/R14 seed instance, and general multi-component factorization remain open.
