# Lane D — Emergent Geometry Team 1: Findings

Unblinded single-worker lane (generator = measurement = evaluator); provisional
under protocol §1.  Governing documents read in full: `AGENTS.md`,
`DIRECTION.md`, `SPONTANEOUS_ORGANIZATION_PROGRAM.md`,
`notes/spontaneous_organization/orientation.md`, plus the shared
`notes/spontaneous_organization/protocol.md`.  Pre-registration:
`prereg.json` (sha256 in `manifest.json`), with one post-hoc amendment
`prereg_amendment_01.json` (discovered Q4/torus isomorphism, n=20 supplement,
typo/measure clarifications, all-goal-state redundancy sensitivity, role
labelling).  All artifacts are additive under this lane directory and the
program note.  No frozen prior file was edited.

## 0. Orientation record (AGENTS.md requirement)

1. **Conceptual question.** From `DIRECTION.md`: what does sustained
   organization require of a causal fabric, and what causal geometry does it
   generate in return, without a supplied clock, metric, lattice or dimension?
   This lane asks the restricted operational question: *what geometry can be
   inferred from matched-budget self-maintenance behavior and interventions, and
   what fails to be inferable?*
2. **Alternatives, competing formulations, assumptions.** (a) Self-maintenance
   success (reachability, repair) may be topology-invariant and therefore
   uninformative about geometry; (b) operational geometry may be recoverable
   from horizon growth, cut/isoperimetry and redundancy profiles; (c) low
   diameter may be mistaken for low dimension if only one scalar is used;
   (d) external embeddings (2D torus vs 4D cube) may be operationally
   indistinguishable when graphs are isomorphic; (e) supplied potential
   connectivity may overstate realized causal horizons when enabling states are
   absent.  Assumptions: finite deterministic asynchronous local events,
   one-site writes, event-count budget, declared potential adjacency as an
   explicitly labelled pre-supplied specialization, exact integer computation.
3. **Advance / boundary / failure.** Advance: an exact matched-budget profile
   map showing that self-maintenance success and local damage resilience are
   fully topology-invariant across 13 finite worlds, whereas intervention
   profiles (ball growth, exact isoperimetry, connectivity, goal multiplicity,
   producer redundancy) separate ordered-lattice-like from non-geometric
   low-diameter worlds — while a degree+diameter matched ordered pair
   (cube_Q4/torus vs circulant) differs and a 2D/4D representation pair is
   isomorphic.  Boundary/counterexamples: star/complete/expander/tree success
   without low-dimensional order; Q4/torus representation equivalence; n=16
   partial reversal of the expander-boundary claim; scalar log-log fit failure;
   rule-degree threshold boundary; single-raw inertness; triple-scaffold
   extinction.  Failure modes avoided: claiming geometry from success,
   equating diameter with dimension, using declared labels as observables,
   single-scalar dimension.
4. **Avoiding count/checklist progress.** Theorem/test/SVG/tamper counts are
   verification scaffolding.  The substantive result is the separation:
   matched-budget self-maintenance is invariant, and operational geometry is a
   vector of intervention responses with explicit non-identifiability
   boundaries, not a success indicator or scalar.
5. **Unresolved / redirection.** No generated connectivity (all adjacency
   supplied); no stochastic/continuous/asymptotic world; no typicality or fair
   schedule distribution; no independent blinded replication; finite sizes
   n<=64; no physical/quantum/gravity lift.  The finite-size reversal and
   Q4/torus equivalence redirect toward (i) generated-adjacency versions where
   geometry must arise from commitments, and (ii) asymptotic families with
   exact expansion bounds rather than finite extrapolation.

## 1. Model and operational definitions

**World.** Finite sites S, |S|=n, values 0=VACANT, 1=RAW, 2=SCAFFOLD, 3=ROLE.
Declared potential adjacency G gives read sets (supplied specialization;
labelled in `prereg.json`).  Per site four uniform events: `nucleate_i`
(reads all neighbours; VACANT with ≥τ=2 RAW → SCAFFOLD), `grow_i` (VACANT/RAW
with any SCAFFOLD → SCAFFOLD), `role_i` (VACANT/RAW with any SCAFFOLD/ROLE →
ROLE), `disrupt_i` (always → VACANT).  No clock, round, metric or coordinate is
used.  A history is a word of events; cost = number of events.  Goal:
scaffold ≥3 and role ≥2.  Matched finite budget: n matched, 4n event types,
alphabet 4, 2 raw monomers, same goal, formation budget B=5; single repair
budget 1; double repair budget 2.

**Behavioural influence graph `E_beh` (not declared labels).**  Direct
influence `i → j` iff some event writing j reads i and changing i's read value
alone (all other reads and old value fixed) changes the rule output, treating
disabled as a distinct output.  Computed by exhaustive local input enumeration
(cache per rule signature; independently recomputed for every event on n=6).
On all 13 finite worlds, `E_beh` equals the undirected declared adjacency and
is symmetric (`C5`).  All geometry metrics below are computed on `E_beh` only.
Causal distance `d_op(i,j)` = directed path length in `E_beh`; horizon
`H_i(k) = {j : d_op(i,j) ≤ k}`.  This is a dependency-chain depth, not elapsed
global time.

**Secondary operational measures.**
- *Goal-state multiplicity*: number of distinct goal states reachable within
  the matched 5-event budget from the canonical preparation.
- *Producer redundancy*: for each site of a 5-site goal core, number of
  organised neighbours whose lone value enables a 1-event repair (all other
  reads/old set to the local disruption value).  Reported for the canonical
  core and as a distribution over **all** budget-5 goal states (witness-
  independent sensitivity).
- *Environment ablation*: apply actual `disrupt` events to all sites outside
  the core and restrict writes to the core; recompute minimum repair cost.
- *Exact isoperimetry*: for n≤20 enumerate all subsets (or all m-subsets for
  n=64, m=4); report minimum vertex boundary and minimum edge boundary.
- *Transport/cut*: exact global edge connectivity λ (Stoer–Wagner for n=64 or
  cut enumeration for n≤16), vertex connectivity κ (n≤16), balls, diameter.
  Note: because each event writes one site, any history writing all n sites
  requires ≥n−1 events in *every* topology; sequential broadcast event count is
  therefore topology-invariant.  Transport is measured as channel/cut capacity
  and horizon volume, not sequential write count.

## 2. Headline 1 — matched-budget self-maintenance is topology-invariant

Exact BFS on the full 4^n finite state space for all 13 worlds (n=6 and n=8:
path, cycle, grid, star, complete, K3,3, cube_Q3, Wagner M8).  Every world:
- reaches the goal in **exactly 5 events** from the canonical two-raw
  preparation (`C1`); every valid raw pair sharing a common neighbour admits a
  5-event witness (`valid_pairs` = 4/15 path6, 6/15 cycle6, 6/15 grid2x3,
  10/15 star6, 15/15 complete6, 6/15 K3,3; 6/28 path8, 8/28 cycle8, 10/28
  grid2x4, 21/28 star8, 28/28 complete8, 12/28 cube_Q3, 16/28 Wagner M8; all
  valid pairs succeeded);
- **single raw monomer is inert** on every topology: all n single-raw initials
  have zero enabled non-disrupt actions and goal unreachable within budget 5
  (`C2`).  A connected or complete potential influence graph yields an empty
  realised organised horizon from one raw monomer;
- removal prefix `nucleate_c, disrupt_c` (2 events) returns exactly to initial;
  remaining goal min is 5, total min **7**, matched budget 5 fails (`C3`);
- **single-site damage**: all 5 core disruptions repair in exactly 1 event;
  **double-site damage**: all 10 core pairs repair in exactly 2 events;
  **environment-ablated** single repairs all still cost 1 and ablated double
  repairs all still ≤2 (`C4`).  All values identical across all 13 topologies;
- **triple-scaffold damage** (disrupt all 3 scaffold sites): goal unreachable
  on all 13 topologies (roles remain, no scaffold source, no raw pair) — a
  matched extinction world;
- **relabeling invariance** (`C10`): on path6, star6, grid2x4 and cube_Q3, a
  site permutation plus nontrivial state bijection `(0→3, 1→2, 2→1, 3→0)` with
  transformed rules and goal preserves formation min, goal-state count,
  all-goal-state producer-sum distribution, single/double repair costs,
  diameter, ball profiles and isoperimetry profiles (10/10 checks per topology,
  all true).

**Consequence.** "Does it self-maintain?" — existence, prevention, removal,
single/double repair, environment-ablated repair — cannot infer geometry in
this rule family.  Star6/8 (diameter 2), complete6/8 (diameter 1) and ordered
paths/grids all have the same self-maintenance profile.  Geometry is
underdetermined by success/resilience alone.

| world | n | diam | λ | κ | goal states ≤5 | producer_sum over all goal states |
|---|---:|---:|---:|---:|---:|---|
| path6 | 6 | 5 | 1 | 1 | 3 | {6:1, 7:2} |
| cycle6 | 6 | 3 | 2 | 2 | 9 | {6:3, 7:6} |
| grid2x3 | 6 | 3 | 2 | 2 | 21 | {6:1, 7:12, 8:8} |
| star6 | 6 | 2 | 1 | 1 | 30 | {6:30} |
| complete6 | 6 | 1 | 5 | 5 | 60 | {14:60} |
| K3,3 | 6 | 2 | 3 | 3 | 57 | {6:3, 8:18, 9:36} |
| path8 | 8 | 7 | 1 | 1 | 3 | {6:1, 7:2} |
| cycle8 | 8 | 4 | 2 | 2 | 9 | {6:3, 7:6} |
| grid2x4 | 8 | 4 | 2 | 2 | 54 | {6:14, 7:27, 8:13} |
| star8 | 8 | 2 | 1 | 1 | 210 | {6:210} |
| complete8 | 8 | 1 | 7 | 7 | 560 | {14:560} |
| cube_Q3 | 8 | 3 | 3 | 3 | 164 | {4:2, 5:8, 6:22, 7:84, 8:48} |
| Wagner M8 | 8 | 2 | 3 | 3 | 84 | {6:21, 7:30, 8:33} |

All 13 have formation min 5, single repair 1, double repair 2, ablated single
1, ablated double 2, triple-scaffold unreachable.  Yet accessible goal-state
multiplicity varies from 3 to 560 and producer redundancy from 6 (star) to 14
(complete): *behavioural capacity under the same budget* differs even where
*minimum-cost self-maintenance* does not.  This is a second operational axis:
matched budget reaching a goal once vs how many organised realisations and
local repair channels are accessible.

## 3. Headline 2 — intervention profiles separate ordered from non-geometric low-diameter worlds, but not by any single scalar

### 3.1 n=16 exact subset isoperimetry (all subsets m=1..8)

| world | E | diam | λ | κ | balls mean k=1,2,3 | min boundary (V,E) m=4 | m=8 |
|---|---:|---:|---:|---:|---|---|---|
| path16 | 15 | 15 | 1 | 1 | 2.875, 4.625, 6.25 | (1,1) | (1,1) |
| cycle16 | 16 | 8 | 2 | 2 | 3,5,7 | (2,2) | (2,2) |
| grid4x4 | 24 | 6 | 2 | 2 | 4, 8.25, 12.25 | (4,4) | (4,4) |
| torus4x4 | 32 | 4 | 4 | 4 | 5,11,15 | (7,8) | (6,8) |
| cube_Q4 | 32 | 4 | 4 | 4 | 5,11,15 | (7,8) | (6,8) |
| circulant16(1,2) | 32 | 4 | 4 | 4 | 5,9,13 | (4,6) | (4,6) |
| expander16 3-reg | 24 | 4 | 3 | 3 | 4,9,15 | (4,4) | (4,6) |
| star16 | 15 | 2 | 1 | 1 | 2.875, 16 | (1,4) | (1,8) |
| complete16 | 120 | 1 | 15 | 15 | 16 | (12,48) | (8,64) |
| binary_tree16 | 15 | 7 | 1 | 1 | 2.875, 5.375, 8.125 | (1,1) | (1,1) |

- **cube_Q4 and torus4x4 are the same graph** (explicit Gray-code bijection
  `(r,c) ↦ (Gray(r),Gray(c))`; `C4 □ C4 ≅ K2^4 = Q4`), so all operational
  measures coincide.  This is a *representation-equivalence null*: external
  "2D torus" vs "4D cube" labels are not operationally recoverable.  The
  pre-registered C8 expectation of difference is refuted and recorded.
- Post-hoc successor C8b: `circulant16(1,2)` matches cube_Q4/torus in n, 4-regular
  degree (32 edges), diameter 4, λ=κ=4, yet differs operationally: balls
  (5,9,13) vs (5,11,15) at k=2,3; m=8 min boundary (V,E) (4,6) vs (6,8).
  Degree + diameter + connectivity do not determine growth/boundary.
- **Partial reversal (C7).** At n=16, expander16 m=8 min edge boundary is 6:
  above grid4x4's 4, but *below* torus/Q4's 8.  The pre-registered claim
  "expander exceeds grid and torus" fails.  Supplementary n=20 exact
  enumeration: grid4x5 m=10 edge 5, expander20 m=10 edge 6, torus4x5 m=10 edge
  10 — expander above grid but still below torus.  Asymptotic linear expansion
  is cited (Hoory–Linial–Wigderson Def. 2.1, Thm. 2.4, p. 452, 454) and not
  claimed from these finite sizes.
- **Boundary size alone is insufficient.** path16 and star16 both achieve min
  vertex boundary 1 for m=8; star16 boundary is the single hub, and
  λ=κ=1.  path16 also λ=κ=1 but linear horizon growth and diameter 15 vs star
  2.  complete16 has boundary 8/64 at m=8 (linear `n-m`), no small separated
  core.  A stable boundary must be reported jointly with channel/cut capacity
  and horizon growth, not as a scalar.
- At n=8 the degree-matched 3-regular pair cube_Q3 vs Wagner M8 has identical
  isoperimetry profiles for all m=1..4 (e.g. m=4 min boundary 3/4 for both)
  yet different diameters (3 vs 2) and ball k=2 means (7 vs 8).  Horizon and
  isoperimetry carry distinct information.

### 3.2 n=64 growth, cuts, exact m=4 boundary, and the failure of a scalar fit

| world | diam | λ | exact m=4 (V,E) | mean balls k=1,2,3 | descriptive slope k=1..3 (R²) |
|---|---:|---:|---|---|---|
| path64 | 63 | 1 | (1,1) | 2.969, 4.906, 6.813 | 0.986 (0.999995) |
| cycle64 | 32 | 2 | (2,2) | 3, 5, 7 | 1.000 (1.0) |
| grid8x8 | 14 | 2 | (4,4) | 4.5, 10.5625, 18.3125 | 1.455 (0.999994) |
| torus8x8 | 8 | 4 | (8,8) | 5, 13, 25 | 1.626 (0.999595) |
| cube_Q6 | 6 | 6 | (15,16) | 7, 22, 42 | 1.756 (0.999446) |
| expander64 3-reg | 7 | 3 | (4,4) | 4, 9.84375, 21.125 | 1.714 (0.994869) |
| binary_tree64 | 11 | 1 | (1,1) | 2.969, 5.844, 9.531 | 1.331 (0.999632) |
| star64 | 2 | 1 | (1,4) | 2.969, 64 | suppressed (saturated k=2) |
| complete64 | 1 | 63 | (60,240) | 64 | suppressed (saturated k=1) |

- **Diameter is not dimension.** star64 diameter 2 and complete64 diameter 1
  saturate by depth 2 / depth 1.  cube_Q6 has diameter 6 < torus8x8 diameter
  8 yet strictly larger mean ball sizes at k=1,2,3 (7>5, 22>13, 42>25) and
  strictly larger exact m=4 min boundary (15,16) than torus (8,8): low
  diameter can coexist with high-dimensional lattice-like volume, not with
  low-dimensional order.  Conversely binary_tree64 has diameter 11 (low-ish
  log n) and an exponential-like root ball, but λ=1: no redundant transport or
  cyclic repair channels.
- **A scalar log-log fit over k=1..3 is not a dimension.** It returns 1.45 for
  2D grid8x8, 1.76 for 6-cube Q6 and 1.71 for expander64 (R²>0.99), i.e. a
  narrow, offset-sensitive fit compresses very different worlds into similar
  numbers.  This agrees qualitatively with the scale-dependent ID caution of
  Macocco et al. (2024) (no clear plateau for non-geometric networks;
  high sensitivity to extra links).  Exact ball profiles and complementary
  cut/isoperimetry measures are retained; no scalar "dimension" is asserted.
- **Expander vs lattice at finite n.** Exact m=4 boundary for expander64 is
  (4,4), equal to grid8x8's (4,4), not yet separating them; asymptotic
  expansion separates families only as n grows (Hoory et al.).  We record this
  as a finite-size boundary, not a failed structural distinction: the
  operational signature is a vector (diameter, ball profile, isoperimetry
  profile, λ/κ, goal multiplicity, redundancy), not any one coordinate.

## 4. Negative worlds and counterexamples (all exact)

1. **Single-raw inertness despite connected potential adjacency**: all n
   single-raw initials in all 13 finite worlds enable zero non-disrupt events
   (`C2`); potential influence diameter is not a realised causal horizon.
2. **Matched formation/repair success on star/complete/expander/tree**:
   min 5, single 1, double 2, ablated repairs 1/2; low diameter or high
   connectivity does not imply ordered geometry.
3. **Star: minimal boundary 1, cut capacity 1**: star16 m=8 leaf subset min
   vertex boundary 1, edge boundary 8; κ=λ=1.  Boundary scalar alone would
   misclassify it as extremely "stable".
4. **Complete: no internal/external boundary**: complete16 m=8 min boundary
   (8,64) = `n−m` vertices, `(n−m)m` edges; every core touches every external
   site.
5. **Q4/torus representation equivalence**: distinct external dimensional
   labels (2D torus, 4D cube) give identical operational profiles; no
   operational dimension recovery without additional structure.
6. **Rule–degree boundary**: path6 τ=3 has max scaffold 0 and goal unreachable
   although path is ordered; grid2x3 (three raw neighbours around a vacant
   site), star8 (three raw leaves) and complete6 (three raws) all reach goal
   in 5 with τ=3.  Geometry alone does not guarantee nucleation.
7. **No-grow boundary**: path6 no-grow has max scaffold 1, max role 6
   (roles can propagate) yet goal unreachable: structure count alone can look
   "active" while the enabling scaffold class cannot accumulate.
8. **Direct-raw boundary**: path6 direct_raw from one raw has first role in 1
   event with no scaffold, but goal unreachable (scaffold still impossible):
   scaffold necessity for role onset is rule-conditioned.
9. **τ=1 boundary**: path6 τ=1 single raw reaches goal in 5; threshold alone
   changes prevention/inertness without changing geometry.
10. **Extinction**: triple-scaffold damage leaves roles only and is
    unreachable on all 13 finite worlds; no raw pair remains to renucleate.
11. **Expander finite reversal**: n=16 expander m=8 edge boundary 6 < torus/Q4
    8 (and n=20 expander 6 < torus4x5 10); finite-size isoperimetry may order
    a low-degree expander below a higher-degree torus even though asymptotically
    expanders have linear expansion.

## 5. Sensitivity, invariance, controls and protocol deviations

- **Relabeling**: site permutation + state bijection invariance verified on
  path6, star6, grid2x4, cube_Q3 (all 10 checks each; `C10`).  Damage was
  applied through actual `disrupt` events and core membership through the
  transformed state values to keep operational definitions label-invariant.
- **Witness sensitivity**: canonical-core producer counts depend on the chosen
  optimal goal state (e.g. grid2x4 canonical sum 6 vs distribution 6–8).  We
  therefore report the distribution over **all** budget-5 goal states; all
  goal states at budget 5 have exactly 3 scaffold + 2 role sites (five events
  can organize at most five sites), so the distribution is well-defined and
  exhaustive at n=6/8.
- **Metric definition**: vertex vs edge boundary, connectivity λ/κ, horizon
  ball volume and exact profiles are reported separately; no single one is
  privileged.  Horizon cutoff sensitivity is visible in full profiles:
  star/complete saturate at small k, cube/torus ordering at k=1..4 can reverse
  if only asymptotic slope or diameter is used.
- **Rule variants**: τ∈{1,2,3}, allow_grow false, role_scaffold_only,
  direct_raw; all exact outcomes in §4 and `data/results.json`.
- **Matched controls**: same n, 4n event types, alphabet, raw count, goal,
  event budget; explicit degree-matched pairs cube_Q3 vs Wagner M8 (n=8,
  3-regular) and cube_Q4/torus vs circulant16(1,2) (n=16, 4-regular, 32
  edges, diameter 4, λ=4).
- **Protocol deviations (declared):** (i) unblinded single worker; no
  independent generator/measurement/evaluator separation — provisional;
  (ii) no random-rule ensemble, no probabilistic trial distribution, no
  do-nothing/endless-noise/P_t planner worlds beyond the deterministic
  negative worlds listed; (iii) no generated-connectivity implementation (all
  potential adjacency supplied and labelled); (iv) no Lean formalization in
  this lane; (v) n=20 families and C8b are post-hoc supplementary (amendment
  A01).

## 6. Literature positioning (details and exact locations in `sources.md`)

Established ingredients: expander edge expansion/Cheeger and O(log n)
diameter (Hoory–Linial–Wigderson, Def. 2.1 p. 452, Thm. 2.4 p. 454, p. 455);
grid isoperimetry (Bollobás–Leader 1991, abstract); causal-set ordering-
fraction estimators and fluctuation/non-manifold-like caveats (Surya 2019,
§4.1 pp. 27–29); local causality/lightcones (Rupe–Crutchfield 2018, Eqs.
(1)–(3) pp. 4–5); local views/topology-recognition limits (Linial 1992 p. 194,
Thms 2.1/2.2/3.1; Yamashita–Kameda 1996 Defs. 1–2, Lemma 3; Krebs–Verbitsky
2015 abstract p. 3, Lemma 2.6 p. 8); autopoietic boundary production (Varela–
Maturana–Uribe 1974 pp. 188, 191–193); operational individuality and boundary
titration (Krakauer et al. 2014 pp. 8–9, 13–14); degree-preserving null
rewiring (Maslov–Sneppen 2002 pp. 2–3); multi-scale network intrinsic
dimension and its instability (Macocco–Mira–Laio 2024 Methods and Discussion);
finite-valency obstruction (Bombelli–Henson–Sorkin 2006 Thm 1 p. 4).

Rediscovered standard facts: Q4 ≅ C4□C4 = torus4x4; star boundary 1 with
cut 1; complete boundary n−m; hypercube low diameter with high-dimensional
balls/isoperimetry.  Lane-specific finite results (matched-budget invariance
map, exact n=16/20 isoperimetry, n=64 profiles, Q4 null and circulant
successor, scalar-fit failure illustration) are new artifacts but no priority
claim is made.  No physical/quantum/gravity interpretation is claimed; the
Bombelli–Henson–Sorkin theorem is cited only as a boundary on physical lifts.

## 7. What remains unresolved / next objectives

- **Generated connectivity / organization-generated geometry**: all results use
  supplied potential adjacency.  The actual program question asks what
  geometry organization generates; a successor must remove supplied adjacency
  and let commitments/links be created, maintained and decayed, then test
  whether any of these operational profile distinctions survive.
- **Typicality and schedule dependence**: our finite budgets report exact
  existential minima and all-goal-state multiplicities, not typical dynamics
  or fair-schedule robustness.  Rarity/typicality under uniform enabled events
  or stochastic local rules is a separate lane/next step.
- **Asymptotic expansion and dimension separation**: finite n<=64 cannot settle
  linear vs sublinear isoperimetry; need asymptotic families with exact lower
  bounds or provable explicit expanders and exact/hierarchical coarse-
  graining, plus proof that any operational dimension estimator is consistent
  in a declared family and admits non-identifiability counterexamples.
- **Independent blinding and replication**: required for claims beyond
  provisional; the lane is unblinded.
- **Lean**: formalize load-bearing operational definitions (behavioral
  influence, invariance under relabeling, matched-budget min-cost lower bound,
  Q4/torus isomorphism or ball/iso profile invariance) in a successor if
  driven by program needs.

## 8. Reproduction

From `experiments/spontaneous_organization/lanes/d_geometry/`:
- `python3 run_study.py` → `data/results.json` (about 28 s; exact BFS +
  enumeration).
- `python3 verify_study.py` → `data/verification.json` (13 independent checks,
  8/8 tamper probes caught).
- `python3 -m pytest -q test_dgeom_contract.py` → 11 passed.
- `python3 visualize_profiles.py && python3 visualize_profiles.py --check` →
  3 accessible SVGs + metadata, `ok: true`.
