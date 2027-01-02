# R9 — Unified Causal-Fabric Lab Explorer (Wave 4)

Single-file, offline, accessible explorer over exact finite Wave-2/3/4
causal-fabric results, with a Python-stdlib generator and independent checks.
Orientation: [`DIRECTION.md`](../../../../DIRECTION.md),
[`COMPUTATION_AS_SPACETIME_PROGRAM.md`](../../../../COMPUTATION_AS_SPACETIME_PROGRAM.md),
[`WAVE4_BRIEF.md`](../../../../notes/computation_as_spacetime/wave4/WAVE4_BRIEF.md).
Companion note: [`notes/computation_as_spacetime/wave4/R9_lab_explorer.md`](../../../../notes/computation_as_spacetime/wave4/R9_lab_explorer.md).

## Files

- `template.html` — self-contained HTML/CSS/JS/SVG shell; inline `lab-data`
  JSON placeholder, pure `lab-core` script, DOM wiring `lab-app` script.
- `generate_explorer.py` — stdlib-only deterministic generator. Reads six
  committed `results.json` files, hashes them, independently recomputes the
  Rule-80 fabric and parity/K4 counts, asserts key exact values, and writes
  `index.html`.
- `index.html` — committed artifact (generated; open directly in a browser, no
  server or network required).
- `test_explorer.py` — stdlib `unittest` suite: freshness, determinism, source
  hashes, self-containment scan, accessibility structure, exact headline
  values, Node invocation.
- `test_core.mjs` — Node built-ins-only check of embedded data, pure core
  functions, and parse-only check of the DOM script.

## Covered explorations (exact finite data)

| Panel | Waves / sources | Exact content |
|---|---|---|
| 1 · CA spacetime | Wave 2 L7 fixture recomputed; Wave 2 L1 results | Rule-80 open fabric: 117 events, 296 covers, 99 zero / 18 one, one modal-label defect component D of 18 events with width 2, height 9. Five L1 anonymized families table; Rule 90/110 identical 7320-cover template vs different state-colored signatures; radius-4 vs Life local in-degree 9 ambiguity. |
| 2 · Foliations | Wave 2 L2 results; L7 fixture recomputed | Diamond sync (3 slices, 1 simultaneous pair) vs sequential (4 slices) clocking with the same causal order and 2 linear extensions; N-poset strict layering vs unique cover-preserving foliation; spurious paired object on two chains; F1 (9×13) vs F2 (27 slices, sizes 2–7) on the Rule-80 fabric. |
| 3 · Generativity & controls | Wave 3 R1 results | 480 fabrics = 12 families × 40 seeds, horizons {4,6,8,10,12}; composite accepts positives 40/40 each, all 8 sterile controls 0/40, boundary NEG-TOWER 40/40. Verdicts H-GEN-F supported, H-GEN-D refuted, H-GEN-O refuted; S1–S12 scalar table (only S8 survives controls + gadget inflation, Δ=0.0); preserved metadata blinding failure BA 0.9938; honest misses. |
| 4 · Conflict / contextuality | Wave 2 L4 results; independent enumeration | Parity triangle x⊕y=0, y⊕z=0, x⊕z=1: each edge 4/8, each pair 2/8, global 0/8, GF(2) rank 2<3, cycle sign −1, strong 2-consistent not 3. K4 3-coloring: 0/81 proper, strong 3-consistent not 4, 4-critical, 6 proper 3-colorings after any edge deletion. Positive controls: XOR square 2/16; join tree 24 sections; even-parity tensor real rank 2 vs Boolean rank 4. |
| 5 · Covering twins / observer | Wave 2 L6 results; Wave 3 R6 results | C3 vs C6 passive rooted views equal at tested depths 0–14 (depth-2 code `((())(()))`); active marked-token return probe 3 vs 6; single-lift cut distinguishes at depth 3; fibre-symmetric cut stays equal. R6 2-/3-sheet conflict covers: 8/12 events, 11/16 configurations, 2/3 maximal events, 16/48 conflict pairs, identical rooted past views, no single global history, oriented-conflict caveat preserved. |
| 6 · Evidence ledger | derived | Claim/status/calibration ledger and SHA-256 hashes of the six embedded source JSON files. |

Presentation choices (grids, coordinates, colors, slice keys, sheet drawings)
are explicitly labelled as presentation; they are not data or intrinsic
structure claims.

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

Six ARIA tab/tabpanel controls with arrow/Home/End keyboard navigation,
`aria-selected`, focusable SVG event nodes with Enter/Space activation and
text status (`aria-live`), explicit text legends, tables alongside every
figure (color is never the only encoding), `<noscript>` summary, skip link,
visible focus styling, and reduced-motion media query. The self-containment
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
