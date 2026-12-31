# Lane D — Evidence record

Run label: **unblinded_single_worker_provisional** (protocol §1 declared
deviation).  All new files are additive under
`experiments/spontaneous_organization/lanes/d_geometry/` and
`notes/spontaneous_organization/programs/D_emergent_geometry_team1.md`; no
frozen prior file was edited and nothing was staged or committed.

## Artifacts

- `prereg.json` — pre-run pre-registration (questions, world class, operational
  measures, C1–C10 contrasts, controls, negative examples, sensitivity,
  deviations).  Hash in `manifest.json`.
- `prereg_amendment_01.json` — post-hoc amendment A01: Q4/torus isomorphism
  (C8 refuted as null, successor C8b), C6 wording/binary_tree64 correction,
  n=20 supplementary isoperimetry, all-goal-state redundancy sensitivity,
  unblinded role declaration.  Original prereg fields retained unchanged.
- `dgeom_core.py` — exact finite asynchronous local-event semantics, exact BFS,
  reachable-state enumeration, behavioral influence graph by exhaustive local
  input enumeration.
- `dgeom_worlds.py` — declared graph families n=6, 8, 16, 20, 64 (path,
  cycle, grid, torus, star, complete, K3,3, cube Q3/Q4/Q6, Wagner M8,
  binary tree, random 3-regular expander16/64, expander20, circulant16(1,2));
  uniform rule builder; canonical two-raw preparation; goal witness.
- `dgeom_metrics.py` — exact ball/horizon profiles, exact isoperimetry over all
  subsets (n≤20) and all m=4 subsets (n=64), exact cut/connectivity
  (cut enumeration n≤16; Stoer–Wagner n=64; subset vertex cut n≤16),
  max vertex-disjoint boundary paths.
- `run_study.py` — generates `data/results.json` (schema
  `d_emergent_geometry_results_v1`).
- `data/results.json` — full exact results for 13 finite worlds, n=16, n=20,
  n=64 structural families, contrast blocks, relabeling invariance, rule
  variants, negative worlds and pre-registered contrast outcomes.
- `verify_study.py` — independent BFS and independent boundary enumeration
  (does not import `run_study`), Q4/torus explicit Gray-map check, 13 checks,
  8 in-memory tamper probes; writes `data/verification.json`.
- `data/verification.json` — 13/13 checks, 8/8 tamper probes caught,
  `passed=true`.
- `test_dgeom_contract.py` — 11 fast contract tests.
- `visualize_profiles.py`, `visualizations/horizon_growth_n64.svg`,
  `visualizations/boundary_profiles_n16.svg`,
  `visualizations/matched_budget_n8.svg`, `visualizations/metadata.json` —
  accessible SVGs (`role="img"`, `<title>`, `<desc>`, direct labels) and
  metadata with raw-results hash; `--check` passes.
- `sources.md` — primary-source ledger with exact URLs, theorem/definition
  numbers and page locations, established/rediscovered/new separation.
- `FINDINGS.md` — orientation record, full result tables, negative worlds,
  sensitivity, protocol deviations, unresolved directions.
- `claims.tsv` — 16 claims (`D-01`..`D-16`) in protocol columns.
- `dispositions.md` — dispositions of carried protocol items for this lane.
- `manifest.json` — file inventory with sha256, roles/leakage checklist,
  deviations, commands and exact result lines.
- `README.md` — short lane guide and reproduction.

## Commands and exact observed results

All commands run from
`experiments/spontaneous_organization/lanes/d_geometry/` unless noted.
The lane is unblinded; exact outputs are reproducible from the committed
artifacts.

1. `python3 run_study.py`
   - Output ended:
     `Wrote /home/erikg/causal-fabric/experiments/spontaneous_organization/lanes/d_geometry/data/results.json bytes 486805 in 27.805 s`
   - `data/results.json` sha256 at final run:
     `f0bce4c1bca0f17a4e5564947b2ad7ff2735841012e8d4a02383d81511c2ef63`.
2. `python3 verify_study.py`
   - `verification checks: 13 failed: 0`
   - `tamper probes caught: 8 / 8`
   - `passed: True`
   - `data/verification.json` sha256:
     `af60302daed5770fd608175670138e87d84a76e7490a9e60ba9244da41aaf276`.
3. From repository root:
   `python3 experiments/spontaneous_organization/lanes/d_geometry/verify_study.py | tail -4`
   - ended `tamper probes caught: 8 / 8` and `passed: True`.
4. `python3 -m pytest -q test_dgeom_contract.py` (lane dir)
   - `11 passed in 0.28s`.
   From repository root:
   `python3 -m pytest -q experiments/spontaneous_organization/lanes/d_geometry/test_dgeom_contract.py`
   - `11 passed in 0.39s`.
5. `python3 visualize_profiles.py && python3 visualize_profiles.py --check`
   - `{"ok": true, "checked": 3, "errors": []}`.
6. `git diff --cached --name-only` (repo root)
   - empty output; no staged files.  Pre-existing unstaged modifications
     outside this lane were present before work began and were not touched.

## Key exact numbers (all in `data/results.json`; see FINDINGS tables)

- **Finite matched-budget invariance (13 worlds, exact BFS):**
  - formation min = **5** on all 13; every valid raw pair (sharing a common
    neighbour) has a legal 5-event goal witness — valid/total pairs: path6
    4/15, cycle6 6/15, grid2x3 6/15, star6 10/15, complete6 15/15, K3_3 6/15;
    path8 6/28, cycle8 8/28, grid2x4 10/28, star8 21/28, complete8 28/28,
    cube_Q3 12/28, Wagner M8 16/28.
  - prevented single raw: all single-raw positions zero enabled non-disrupt
    actions, goal unreachable within 5, all 13 worlds.
  - removed prefix `nucleate_c, disrupt_c`: post = initial; remaining min 5;
    total **7**; matched budget 5 fails; all 13.
  - single damage: all 5 core sites min **1**; double damage: all 10 pairs min
    **2**; environment-ablated single min **1** and double min **2**; all 13.
  - triple-scaffold damage: unreachable (budget 8) all 13.
  - budget-5 goal-state counts: path6 3, cycle6 9, grid2x3 21, star6 30,
    complete6 60, K3_3 57; path8 3, cycle8 9, grid2x4 54, star8 210,
    complete8 560, cube_Q3 164, Wagner M8 84.
  - all-goal-state producer_sum histograms n=8: path8 {6:1,7:2}; cycle8
    {6:3,7:6}; grid2x4 {6:14,7:27,8:13}; star8 {6:210}; complete8 {14:560};
    cube_Q3 {4:2,5:8,6:22,7:84,8:48}; Wagner M8 {6:21,7:30,8:33}.
- **Behavioral influence:** exhaustive direct-influence graph equals declared
  bidirectional adjacency and is symmetric on all 13 finite worlds; n=6
  per-event exhaustive recomputation passed; `C5 passed`.
- **Relabeling:** path6, star6, grid2x4, cube_Q3 all 10/10 checks true under
  site permutation + state bijection (0↔3, 1↔2).
- **n=16 exact isoperimetry (min vertex/edge boundary at m=8):** path16 (1,1);
  cycle16 (2,2); grid4x4 (4,4); torus4x4 (6,8); cube_Q4 (6,8);
  circulant16(1,2) (4,6); expander16 (4,6); star16 (1,8); complete16 (8,64);
  binary_tree16 (1,1).  Diameters: path 15, cycle 8, grid 6, torus/Q4 4,
  circulant 4, expander16 4, star 2, complete 1, tree 7.  λ (=κ): 1, 2, 2, 4,
  4, 4, 3, 1, 15, 1.
- **C7 partial reversal:** expander16 m=8 min edge boundary **6** > grid4x4
  **4** but < torus4x4/Q4 **8**.  n=20 supplementary m=10 edge boundary:
  grid4x5 5, expander20 6, torus4x5 10.
- **C8 null:** cube_Q4 ≅ torus4x4 via explicit Gray-code bijection; all
  operational profiles identical.  **C8b:** circulant16(1,2) (n=16, 4-regular,
  32 edges, diam 4, λ=κ=4) vs cube_Q4/torus: balls 1,5,9,13,16 vs 1,5,11,15,16;
  m=8 min boundary (4,6) vs (6,8).
- **n=64 exact m=4 boundary (V,E), diameter, λ:** path (1,1)/63/1; cycle
  (2,2)/32/2; grid8x8 (4,4)/14/2; torus8x8 (8,8)/8/4; cube_Q6 (15,16)/6/6;
  expander64 (4,4)/7/3; binary_tree64 (1,1)/11/1; star64 (1,4)/2/1;
  complete64 (60,240)/1/63.
- **n=64 mean balls k=1,2,3:** path64 2.969,4.906,6.813; cycle64 3,5,7;
  grid8x8 4.5,10.5625,18.3125; torus8x8 5,13,25; cube_Q6 7,22,42;
  expander64 4,9.8438,21.125; binary_tree64 2.969,5.844,9.531; star64
  2.969,64; complete64 64.
- **Descriptive k=1..3 log-log slopes (R²):** path 0.9858 (0.999995), cycle
  1.0 (1.0), grid 1.4546 (0.999994), torus 1.626 (0.999595), cube_Q6 1.7556
  (0.999446), expander64 1.7139 (0.994869), binary_tree64 1.3309 (0.999632);
  star/complete suppressed as saturated.  Not a dimension estimator.
- **Rule variants:** path6 τ=1 single raw → goal 5; path6 τ=3 intact →
  unreachable, max scaffold 0; grid2x3 τ=3 3 raws → goal 5; star8 τ=3 3 raw
  leaves → goal 5; complete6 τ=3 3 raws → goal 5; path6 no-grow → unreachable,
  max scaffold 1, max role 6; path6 role_scaffold_only → goal 6; path6
  direct_raw single raw → first role 1, goal unreachable.

## Independent verification summary

`verify_study.py` checks (all PASS): all finite topologies present; formation
min 5 independently recomputed; single damage 1 and triple-scaffold extinction
independently recomputed; behavioral influence = declared on n=6 with
per-event exhaustive checks; relabeling flags; n=16 m=8 independent
isoperimetry for 7 topologies; Q4/torus explicit bijection and identical
profiles (boundary minima); n=64 m=4 independent boundary for cube_Q6 and
torus8x8 (635,376 subsets each); contrast outcomes match derived expectations;
star/complete saturation; cube_Q6 lower-diameter/larger-balls; finite
goal-state multiplicity.  Tamper probes: formation value edited, single repair
edited, n=16 boundary edited, Q4/torus diameter edited, n=64 m=4 boundary
edited, relabeling flag edited, contrast flag edited — all 8 caught including
baseline pass.

## Residual risks / honest limits

- Single-worker unblinded lane; no independent generator/measurement/evaluator
  separation; verification is within-lane independent code but same agent.
- All potential adjacency is supplied (declared specialization); no
  generated-connectivity result.
- Finite n≤64; exact isoperimetry only n≤20 all subsets and n=64 m=4;
  asymptotic expansion/order claims rely on cited theorems, not finite
  extrapolation.
- All structure is deterministic and event-budget-based; no stochastic rules,
  typicality, fair-schedule distribution, or infinite-horizon claims.
- Producer_sum is a local 1-event redundancy proxy; goal-state multiplicity is
  accessible multiplicity, not probability.
- n=20 and C8b are post-hoc (amendment A01); the Q4/torus null refutes the
  pre-registered C8 expectation honestly.
- No Lean formalization in this lane; no physical/quantum/gravity lift.
