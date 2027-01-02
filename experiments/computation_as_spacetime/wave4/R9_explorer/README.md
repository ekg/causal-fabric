# R9 — Unified Causal-Fabric Lab Explorer (Wave 4)

Single-file, offline, accessible explorer over exact finite Wave-2/3/4/5
causal-fabric results, with a Python-stdlib generator and independent checks.
Orientation: [`DIRECTION.md`](../../../../DIRECTION.md),
[`COMPUTATION_AS_SPACETIME_PROGRAM.md`](../../../../COMPUTATION_AS_SPACETIME_PROGRAM.md),
[`WAVE4_BRIEF.md`](../../../../notes/computation_as_spacetime/wave4/WAVE4_BRIEF.md).
Companion note: [`notes/computation_as_spacetime/wave4/R9_lab_explorer.md`](../../../../notes/computation_as_spacetime/wave4/R9_lab_explorer.md).

## Files

- `template.html` — self-contained HTML/CSS/JS/SVG shell; inline `lab-data`
  JSON placeholder, pure `lab-core` script, DOM wiring `lab-app` script.
- `generate_explorer.py` — stdlib-only deterministic generator. Reads ten
  committed `results.json` files (Wave 2 L1/L2/L4/L6, Wave 3 R1/R3/R6, Wave 4
  R8, Wave 5 R12/R14), hashes the nine deterministic sources byte-for-byte
  and `wave2_L1` by a stable canonical JSON core digest (excluding volatile
  `runtime_seconds`/`generated_utc`), independently recomputes the Rule-80
  fabric, parity/K4 counts, star-of-corners E_m invariants and hidden-copy
  allocations, parity-tensor ranks, and the exact R3/R14 graph carriers and
  metrics, asserts key exact values, and writes `index.html`.
- `index.html` — committed artifact (generated; open directly in a browser, no
  server or network required).
- `test_explorer.py` — stdlib `unittest` suite: freshness, determinism, source
  hashes (including canonical-core digest for volatile `wave2_L1`),
  self-containment scan, accessibility structure, exact headline values, Node
  invocation.
- `test_core.mjs` — Node built-ins-only check of embedded data, pure core
  functions (including star allocations/nerve, parity tensor ranks, BFS balls
  and live doubling), and initialisation of the DOM script against a stub.

## Covered explorations (exact finite data)

| Panel | Waves / sources | Exact content |
|---|---|---|
| 1 · CA spacetime | Wave 2 L7 fixture recomputed; Wave 2 L1 results | Rule-80 open fabric: 117 events, 296 covers, 99 zero / 18 one, one modal-label defect component D of 18 events with width 2, height 9. Five L1 anonymized families table; Rule 90/110 identical 7320-cover template vs different state-colored signatures; radius-4 vs Life local in-degree 9 ambiguity. |
| 2 · Foliations | Wave 2 L2 results; L7 fixture recomputed | Diamond sync (3 slices, 1 simultaneous pair) vs sequential (4 slices) clocking with the same causal order and 2 linear extensions; N-poset strict layering vs unique cover-preserving foliation; spurious paired object on two chains; F1 (9×13) vs F2 (27 slices, sizes 2–7) on the Rule-80 fabric. |
| 3 · Generativity & controls | Wave 3 R1 results | 480 fabrics = 12 families × 40 seeds, horizons {4,6,8,10,12}; composite accepts positives 40/40 each, all 8 sterile controls 0/40, boundary NEG-TOWER 40/40. Verdicts H-GEN-F supported, H-GEN-D refuted, H-GEN-O refuted; S1–S12 scalar table (only S8 survives controls + gadget inflation, Δ=0.0); preserved metadata blinding failure BA 0.9938; honest misses. |
| 4 · Conflict / contextuality | Wave 2 L4 results; independent enumeration | Parity triangle x⊕y=0, y⊕z=0, x⊕z=1: each edge 4/8, each pair 2/8, global 0/8, GF(2) rank 2<3, cycle sign −1, strong 2-consistent not 3. K4 3-coloring: 0/81 proper, strong 3-consistent not 4, 4-critical, 6 proper 3-colorings after any edge deletion. Positive controls: XOR square 2/16; join tree 24 sections; even-parity tensor real rank 2 vs Boolean rank 4. |
| 5 · Covering twins / observer | Wave 2 L6 results; Wave 3 R6 results | C3 vs C6 passive rooted views equal at tested depths 0–14 (depth-2 code `((())(()))`); active marked-token return probe 3 vs 6; single-lift cut distinguishes at depth 3; fibre-symmetric cut stays equal. R6 2-/3-sheet conflict covers: 8/12 events, 11/16 configurations, 2/3 maximal events, 16/48 conflict pairs, identical rooted past views, no single global history, oriented-conflict caveat preserved. |
| 6 · Evidence ledger | derived | Claim/status/calibration ledger and SHA-256 hashes of the ten embedded source JSON files (`wave2_L1` by canonical core digest excluding volatile `runtime_seconds`/`generated_utc`; other nine raw-file digests). |
| 7 · Tensor factorization | Wave-4 T8/R8; Wave-5 R12 cross-check; Wave-2 L4 parity tensor | **Star-of-corners E_m**, m=2..5: |E_m|=7,10,13,16; recomputed beta=2,3,4,5; bp=3,4,5,6; unstratified L1=2,6,12,20. Unrestricted Q=m peak/total = 3/6,4/8,5/10,6/12, chart-wise L1=m−1, full-simplex nerve c=1, H1=0. Lossless hidden-copy allocation (r,s), rs≥m: chart-wise L1=0, discrete nerve c=m, H1=0; min peak m+⌈√m⌉ = 4,5,6,8; min total 2m+min_r(r+⌈m/r⌉) = 7,10,12,15; premiums computed exactly for every valid (r,s). Interactive copy-state matrix with printed chart ids (no colour-only encoding), all valid allocations table, chart fibres/loss, observed box multiplicity, parity tensor real rank 2 vs Boolean rank 4 (flatten lower bound + explicit rank-2 decomposition; 4 singleton Boolean boxes). Cross-checks R8 single corner (closure 4, loss 1, ord 2, missing [2,2]) and parity E_3 beta/loss; R12 operational anchor (R=3/R=4 exhaustive zero premium; preserved Round-34 peak 3→6, total 6→9, premiums 3/3; fixed-R bound). β/bp/L1/premium labelled relative to declared two-component factorization and static charted-refinement class (not R12 operational class). |
| 8 · Reconstructed geometry | R14 main_carriers/independent_checks; R3 main_families/exact_small_controls; T13-C | Six exact N=36 R14 carriers (torus 6×6, degree-preserving rewired torus, cycle, path, heap binary tree, random 4-regular); adjacency lists for the torus/cycle/path/tree are identical to R3. Generator recomputes degree sequence, diameter/radius/mean distance, full BFS ball/shell growth, R14 doubling r1/r2 bounds, β=2/3 balanced separators, frontier, and asserts R14/R3 cross-checks. Repair pass (max heal 3, 0 failures), code min distance 4, effective dependence (1 local slot vs syntactic cone-r3 mean 6.5–31.5) and accumulation capacities (2/6/6/3/2/2) shown. Interactive carrier selector, ball-centre select and radius slider 0..diameter highlight B(c,R) on grid/cycle/path/tree layouts or adjacency matrix (presentation only), updating exact ball/shell/frontier and live packing-lower/greedy-upper doubling bounds. Same degree sequence 4^36 torus vs rewired: diameter 6 vs 5, ball-r2 mean 13.0 vs 15.7222, doubling-r1 greedy max 4 vs 7, separator [4,8] both. R3 anonymous-observer reconstruction shown for exact shared graphs (path/cycle/tree F1 1.0, torus 0.6667; classes 1d_ordered/tree/2d_grid) and R3 reference table for R3 seed instances; C4×C4=Q4 boundary miss (predicted low_diameter, F1 0.5714) preserved. Supplied carrier/metric explicitly separated from reconstructed/behavioral data. |

Presentation choices (grids, coordinates, colors, slice keys, sheet drawings)
are explicitly labelled as presentation; they are not data or intrinsic
structure claims.

## Validation status (2027-01-02)

- Regenerated `index.html`: 219,319 bytes, SHA-256
  `cde4fa3c0405e5fa0cce924536658603278e9c577586b8d65c706821c246ad7b`.
- `python3 -m unittest discover -s experiments/computation_as_spacetime/wave4/R9_explorer -p 'test_*.py' -v`:
  **12 tests OK**.
- `node experiments/computation_as_spacetime/wave4/R9_explorer/test_core.mjs`:
  **421 exact checks passed**.
- Fresh-L1 stability: rerunning Wave-2 L1 changed only `runtime_seconds` and
  `generated_utc` (full-file SHA-256 `bcd44ba5…` → `e282ede2…`); the embedded
  canonical core digest stayed `6fd41594…`. The same 12 Python tests and Node
  check passed without regenerating `index.html`, and a fresh generator run to
  a separate directory was byte-identical to the committed index.

## Commands

From the repository root:

```bash
python3 experiments/computation_as_spacetime/wave4/R9_explorer/generate_explorer.py
python3 -m unittest discover -s experiments/computation_as_spacetime/wave4/R9_explorer -p 'test_*.py' -v
node experiments/computation_as_spacetime/wave4/R9_explorer/test_core.mjs
```

Generator accepts `--outdir DIR` (default: script directory). No network access
or third-party packages are used anywhere.

## Accessibility and self-containment

Eight ARIA tab/tabpanel controls with arrow/Home/End keyboard navigation,
`aria-selected`, focusable SVG event/vertex nodes with Enter/Space activation
and text status (`aria-live`), explicit text legends and table alternatives
alongside every figure (colour is never the only encoding; the tensor matrix
prints covering chart ids in each cell), `<noscript>` summary, skip link,
visible focus styling, and reduced-motion media query. New controls: tensor m
and mode/r/s selects/buttons plus ball centre/radius controls with live readout
updates. The self-containment
test rejects external scripts/styles/fonts/images/URLs; the only `http`
literal is the SVG namespace. No external resources or cookies are used.

## Scope limits

- This is an exact finite laboratory viewer; no infinite/asymptotic theorem,
  continuum limit, physical spacetime, relativity, curvature, quantum-gravity,
  quantum-measurement or agency claim is made or implied.
- Rule-80 coordinates, event row/column order and F2 slice keys are supplied
  presentation for drawing; F1/F2 are checked order-preserving, antichain and
  adjacent-linked, but the Bleybel temporal axiom (iv) is not claimed.
- L1 dimension estimates are finite-`H` shell-growth exponents; local in-degree
  is not dimension; 1-WL hashes are incomplete invariants.
- R1 is a finite-window suite; H-GEN-O refutation is a finite-window
  adaptation artifact, metadata blinding failed, and NEG-TOWER is accepted.
- Parity/K4 relations are finite XOR/coloring constraints, not a general sheaf
  cohomology or quantum-contextuality theorem; the Round-32 corner witness and
  other L4 objects are in the source JSON but not all visualized here.
- R6 covering twins are exact finite combinatorial covers plus symbolic
  certificates; stored conflict relation is oriented.
- No novelty is claimed for any construction; primary sources and prior-wave
  notes are in the source JSON files and companion records.
- Star-of-corners E_m is an exact finite static two-component relation in the
  declared charted-refinement class (T8 Theorem 3); it is not a dynamical or
  operational transition/mask theorem. R12 exhaustive R=3/R=4 operational
  boxes all have zero premium; only the preserved Round-34 certified witness
  has positive operational premium 3/3, and fixed-R premium is bounded by R−1.
  β, bp, L1 and premium change under a different declared factorization.
- Geometry carriers are supplied finite graphs and their supplied graph metrics;
  R3 observer reconstruction and R14 behavioral/repair status are separate
  layers. The R14 random/rewired carriers are different exact seed instances
  from R3 random_4reg_36_r0 / rewired_grid_36_r0; the R3 table preserves those
  exact R3 values and the R3 torus-vs-rewired same-degree comparison. N=36
  doubling values are greedy cover upper bounds and order-dependent greedy
  packing lower bounds (exact only on the N=16 controls); torus/random/rewired
  separators are [4, upper-bound] intervals, not exact optima. No continuum,
  asymptotic dimension, curvature, quantum-gravity or agency claim is made.
- R14 uses the corrected T13-C rule (blank with no bit neighbour stays blank);
  its exact P4 heal trace reaches all-1 only at t=3. The correction and trace
  are displayed in the geometry panel.
- Source integrity scope: `wave2_L1`'s `results.json` contains volatile
  `runtime_seconds`/`generated_utc`, so R9 hashes its canonical JSON core
  excluding those two fields; rerunning L1 does not invalidate the committed
  index. Any change to L1's canonical content still requires regeneration.
  The other nine sources are hashed byte-for-byte.
