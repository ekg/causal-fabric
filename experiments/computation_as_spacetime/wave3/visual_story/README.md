# Wave-3 M6 — Visual story prototype (Computation as Spacetime)

Self-contained interactive explainer for the Wave-3 visual-story deliverable.
Companion note: `notes/computation_as_spacetime/wave3/M6_visual_story.md`.

## Files

- `index.html` — single-file interactive story (inline CSS/JS/SVG, no network,
  no external scripts, fonts, images or links). Five scenes: complete fabric,
  two foliations, parity local-to-global obstruction, C3/C6 covering twins,
  established-vs-speculative ledger. Includes a `<noscript>` text fallback,
  described SVG figures, keyboard-focusable controls, and text status lines
  (colour is never the only encoding).
- `test_story.py` — independent Python (stdlib) verification of every finite
  number in the story, cross-checks against Wave-2 L4/L6 `results.json`,
  self-containment checks, and a Node invocation of `test_core.mjs`.
- `test_core.mjs` — extracts the exact computation core from `index.html`,
  asserts all headline values, syntax-checks the inline script, and runs the
  DOM wiring against a minimal stub to exercise tab/selection buttons.

## Run

From the repository root:

```bash
python3 -m unittest experiments/computation_as_spacetime/wave3/visual_story/test_story.py -v
node experiments/computation_as_spacetime/wave3/visual_story/test_core.mjs
```

Open `index.html` directly in a browser (no server or network needed).

## Scope and evidence labels

- **Exact finite checks:** rule-80 fabric (`117` events, `296` covers, `99`
  label-0 / `18` label-1, defect component `D` of `18` events, width `2`,
  height `9`); F1 (`9` slices × `13`) and F2 (`27` slices, sizes `2–7`) both
  order-preserving linked antichain foliations with linear extensions; parity
  triangle `0/8` global (each edge `4/8`, each pair `2/8`) vs square `2/16`
  (`0101`, `1010`; each edge `8/16`, each pair `4/16`); C3/C6 passive rooted
  views identical at depths `0–8`, active return times `3` vs `6`.
- **Presentation, not data:** layout, axes, row grid, colours, slice keys, and
  the coordinates shown on hover.
- **Not claimed:** background-free object identity (D is modal-label
  background-relative); quantum contextuality (the parity network is an exact
  XOR CSP only); emergent geometry, dimension, curvature, or any physical lift;
  general theorems; novelty. C3/C6 is an undirected graph specialization, not a
  general causal-fabric covering theorem.
- **Open:** non-vacuous fabric-intrinsic generativity predicate; emergent
  geometry; generativity without a global causal order; execution of the Wave-2
  falsification suite. See the Ledger scene and `M6_visual_story.md`.

## Accessibility notes

The page uses semantic headings, tab buttons with `aria-selected`, labelled
SVG `title`/`desc`, focusable SVG event/variable groups with Enter/Space
activation, `aria-live` status text, a text legend, and a no-JavaScript
summary. No motion or timing-dependent interaction is used.
