# R9 — Unified Lab Explorer (Wave 4)

## Orientation record (per `DIRECTION.md` / `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** The program asks which
   organizational properties are required for sustained, generative computation
   and how operational distinctions, causal realization and mathematical
   representation should be separated. R9 addresses the charter's requirement
   for a *visually intelligible laboratory* with blinded/independent
   verification: it makes exact finite Wave-2/3 constructions explorable in one
   offline interactive artifact without turning them into physical claims.
2. **Alternatives, competing formulations, assumptions.** (i) One unified
   explorer over previously separate lanes vs a new experiment; (ii) exact
   committed JSON data and recomputed finite witnesses vs illustrative sketches;
   (iii) presentation coordinates/colors vs intrinsic causal structure. The
   explorer displays five finite constructions: Rule-80 complete fabric and
   foliations (Waves 2 L7/L2), five L1 anonymized CA families (Wave 2 L1), the
   Wave-3 R1 generativity falsification suite with scalar/control outcomes,
   Wave-2 L4 parity/K4 local-to-global obstructions, and Wave-2 L6 C3/C6 observer
   views plus Wave-3 R6 covering-fabric twins.
3. **What counts as advance / boundary / failure.** *Advance:* a reproducible,
   accessible comparative view of exact finite separations across waves, with
   source hashes and independent recomputation of the Rule-80 and parity/K4
   counts. *Boundary:* every panel states its finite parameters, calibration
   limits, honest misses and non-claims. *Failure:* displaying a finite window
   as an infinite theorem, omitting a control, hiding the R1 blinding failure
   or NEG-TOWER acceptance, or equating presentation coordinates/colors with
   intrinsic geometry.
4. **Avoiding proxy progress.** The deliverable is not counted as a new
   theorem, Lean proof or numerical certificate. Its value is legibility and
   adversarial inspectability: exact values are embedded and asserted by
   tests, the no-JS summary repeats headline values, and tests reject external
   resources while checking deterministic regeneration.
5. **Unresolved / redirect.** R5 (contextual boundary) remains absent in Wave 3
   and is not fabricated here; the explorer's conflict panel uses executed L4
   finite relations only. Encoding-free generativity, emergent geometry, a
   classical/quantum bridge and independent primary-source re-verification
   remain open. No new physical interpretation is offered.

## What was built

`experiments/computation_as_spacetime/wave4/R9_explorer/`:

- `template.html` — inline CSS/JS/SVG shell with six ARIA tabs, focusable SVG
  events, live text status, keyboard navigation, tables and `<noscript>`.
- `generate_explorer.py` — Python stdlib-only generator; reads six committed
  Wave-2/3 `results.json` files, records their SHA-256, independently computes
  the Rule-80 fabric (117 events, 296 covers, 99/18 labels, defect D=18,
  width 2, height 9, F1 9×13, F2 27 slices of 2–7) and parity/K4 counts, and
  writes a single self-contained `index.html`.
- `index.html` — generated artifact (no CDN, no external URL except the SVG
  namespace literal).
- `test_explorer.py`, `test_core.mjs` — stdlib unittest + Node core checks
  (freshness, determinism, data equality, hashes, self-containment,
  accessibility structure, exact values; Node parse-checks the DOM script).
- `README.md` — usage, panel map, commands, accessibility and scope limits.

## Exact evidence displayed

- **CA spacetime (W2 L7 + L1).** Rule-80 open box width 13 × 9: 117 events,
  296 covers; modal background 0 (99 zeros, 18 ones); one defect component of
  18 events, width 2, height 9; F1 = 9 slices × 13, F2 = 27 slices sizes 2–7;
  both linked foliations and linear extensions. L1: five families with exact
  n_events/height/dimension estimates/shells/overlap/arrow; Rule 90 vs 110
  identical 7320-cover template and causal-only WL hash but different state
  hashes; radius-4 1D vs Life both in-degree 9 with dimension estimates 1.0843
  vs 2.0; bounded depth-6 diamonds equal for widths 101 and 61.
- **Foliations (W2 L2).** Diamond sync (3 slices, 1 simultaneous pair) vs
  sequential (4 slices, 0), same causal order and 2 linear extensions;
  retiming reparameterises the same foliation; N-poset strict layering
  `[x]|[a,b]|[y]` is not cover-preserving and hides cover x→y, unique
  cover-preserving foliation `[b,x]|[a,y]`; two-chain spurious synchronous
  paired object; example invariants and foliation counts.
- **Generativity (W3 R1).** 480 fabrics (12 families × 40 seeds), horizons
  {4,6,8,10,12}; composite accepts all 3 positives 40/40, all 8 sterile
  controls 0/40, boundary NEG-TOWER 40/40; BA=1.0, Wilson lower 0.9913;
  verdicts H-GEN-F supported, H-GEN-D refuted, H-GEN-O refuted; scalars S1–S12
  with only S8 surviving controls+gadget (S6 separates but Δ=1.0442; S8 Δ=0.0),
  which accepts the tower and is not a generativity certificate; metadata
  blinding BA=0.9938 rejected (>0.60); honest misses listed verbatim.
- **Conflict/contextuality (W2 L4).** Parity triangle: each edge 4/8, each
  pair 2/8, global 0/8; GF(2) coefficient rank 2 vs augmented 3; cycle sign −1;
  strong 2-consistent not 3. K4: 0/81 proper 3-colorings, 6 after any edge
  deletion, 4-critical, strong 3-consistent not 4. Controls: square XOR 2/16
  (0101, 1010), join tree 24 sections (DP matches brute force, separator 2),
  even-parity tensor real rank 2 vs Boolean rank 4 with closure loss 4.
- **Observer / covering twins (W2 L6 + W3 R6).** C3/C6 passive rooted views
  equal at all tested depths 0–14, depth-2 code `((())(()))`; active
  marked-token return probe 3 vs 6; single-lift cut distinguishes at depth 3;
  fibre-symmetric cut remains equal through depth 8; 2-/3-sheet covers have
  8/12 events, 11/16 configurations, 2/3 maximal events, 16/48 conflict pairs,
  identical rooted past views, twisted view map rejected, no single history;
  oriented-conflict `conflict_hereditary=false` caveat preserved.

## Validation commands

```bash
python3 experiments/computation_as_spacetime/wave4/R9_explorer/generate_explorer.py
python3 -m unittest discover -s experiments/computation_as_spacetime/wave4/R9_explorer -p 'test_*.py' -v
node experiments/computation_as_spacetime/wave4/R9_explorer/test_core.mjs
```

## Residual risks and non-claims

- Rule-80 drawing coordinates and hue slice colors are presentation; no
  background-free object identity, Bleybel temporal axiom (iv), continuum
  limit or physical geometry is claimed.
- R1's H-GEN-O refutation is a finite-window adaptation artifact, blinding
  acceptance failed, and NEG-TOWER is accepted; the explorer preserves these
  rather than presenting generativity as solved.
- No R5 data exists in Wave 3; none is fabricated. L4 contains additional
  objects (e.g. Round-32 corner witness) not all surfaced in the UI.
- The explorer is a viewing/integration artifact, not a new theorem or novelty
  claim; primary sources remain in the lane outputs and notes. No other
  repository files were modified; no commit was made.
