# L7 — Visually Intelligible Spacetime Fabric Fixtures

Wave-2 Computational Spacetime Laboratory artifacts for
`experiments/computation_as_spacetime/wave2/L7_visualizations/`.
They are exact finite constructions rendered as three self-contained SVG
figures. They are illustrative and verification fixtures, **not** general
theorems and not novelty claims.

## Files

- `generate_visualizations.py` — standalone, deterministic generator
  (Python 3 standard library only).
- `outputs/fig1_ca_glider_fabric.svg` — complete spacetime causal fabric of a
  small CA with one glider highlighted by an intrinsic (order + label) rule.
- `outputs/fig2_foliations.svg` — the same causal fabric under two different
  linked antichain foliations.
- `outputs/fig3_parity_obstruction.svg` — local-to-global compatibility
  obstruction in an XOR/parity constraint network (odd vs even cycle).
- `test_visualizations.py` — stdlib `unittest` checks for all finite claims,
  SVG self-containment, determinism, and freshness of committed outputs.
- `README.md` — this file.
- Companion note: `notes/computation_as_spacetime/wave2/L7_visualizations.md`.

No external JavaScript, CDN, fonts, images, or network access are used.
The SVGs contain only inline vector primitives and text.

## Commands

From the repository root:

```bash
python3 experiments/computation_as_spacetime/wave2/L7_visualizations/generate_visualizations.py
python3 -m unittest discover \
  -s experiments/computation_as_spacetime/wave2/L7_visualizations \
  -p 'test_*.py' -v
```

The generator accepts `--outdir DIR` (default: `outputs/` next to the script).

## Figure 1 — complete fabric and intrinsic glider

**Presentation.** ECA rule 80 (`110, 100 → 1`; all other neighborhoods → 0),
finite open-boundary spacetime with width `W = 13`, `T = 9`, seed cells
`x = 2, 3` at `t = 0`. The fabric is `F = (E, covers, λ)`:

- `E = {(x,t) : 0 ≤ x < 13, 0 ≤ t < 9}`, `|E| = 117`; every event is retained.
- Covers are `(x,t) → (x+dx, t+1)` for `dx ∈ {-1,0,1}` when both endpoints lie
  in `E`; there are 296 covers. The transitive closure is the causal order `≺`.
  (On this finite box, `(x,t) ≺ (x',t')` iff `t' > t` and
  `|x' − x| ≤ t' − t`; checked exhaustively.)
- `λ` is the simulated binary event label. The rule produces a rigid two-cell
  glider: at time `t` the live pair is `{(2+t,t), (3+t,t)}`.

**Intrinsic highlighting rule.** No event coordinates, object labels, slices,
or supplied templates enter detection. Detection uses only `(E, ≺, λ)`:

1. Background label = the modal event label (`0`; 99 zeros, 18 ones).
2. Defect support `D` = events whose label differs from background.
3. Object = maximal component of `D` under the undirected comparability graph.
   Here there is exactly one component, so the object is unique.

Detected: `|D| = 18`, poset width `width(D) = 2`, chain height
`height(D) = 9`, one component. The figure highlights `D`, its internal causal
covers, and a presentation-only worldtube band.

**Calibration of the claim.** This is a *background-relative* defect criterion
(modal label defines the vacuum; cf. B1 C3 in
`notes/computation_as_spacetime/wave1/B1-extended-objects.md`), not a
background-free identity theorem. It is invariant under opaque relabelling of
events and translation-equivariant for shifted seeds (both tested). The finite
open-boundary cut does not itself carry the translation symmetry; the infinite
extension carries the label-preserving translation `(x,t) ↦ (x+1,t+1)`.
Drawing axes and tick labels are presentation only.

## Figure 2 — two foliations of the same fabric

The same `E`, covers, labels, and object `D` as Figure 1. Two distinct
linked antichain foliations are shown:

| Foliation | Slice map | Slices | Fiber sizes |
|---|---|---|---|
| F1 standard | `T_h(x,t) = t` | 9 | 13 each |
| F2 tilted | `S(x,t) = 2t + x` with raw endpoint singleton keys `0,1` merged and `27,28` merged | 27 | 2–7 |

For both, the generator checks exhaustively:

- every event belongs to exactly one slice;
- `u ≺ v ⇒ slice(u) < slice(v)` (strictly order-preserving, so no backward
  comparisons);
- every fiber is an antichain;
- every pair of consecutive slices has a direct causal link, hence the slicing
  is linked in the weak Bleybel sense (axioms i–iii: cover, antichains, direct
  links); the temporal strengthening (axiom iv) is **not** claimed;
- the partitions are distinct;
- sorting events by `(slice, t, x)` gives a linear extension of `≺`.

Thus the two panels are two presentations of one intrinsic causal order;
slice assignment is presentation-dependent. Node fill encodes slice index only;
colored connectors on the right join events in the same (therefore incomparable)
slice and are not causal edges.

## Figure 3 — local-to-global obstruction

Exhaustive checks on binary XOR constraint networks (`x_i ⊕ x_j = 1` per edge):

- **Triangle** (`x⊕y=1`, `y⊕z=1`, `z⊕x=1`): 8 assignments total; each edge
  alone holds on 4/8; each pair of edges holds on 2/8; all three hold on 0/8.
  XORing the equations gives `0 = 1` (odd parity defect around the cycle).
- **Square** (`x⊕y=1`, `y⊕z=1`, `z⊕w=1`, `w⊕x=1`): 16 assignments total; each
  edge alone 8/16; each pair 4/16; all four hold on 2/16 — `(x,y,z,w) = 0101`
  and `1010` (even parity defect, globally consistent).

This is a minimal local-to-global compatibility obstruction: local and
pairwise sections need not glue to a global section. The sheaf-style reading
(local sections, global sections, parity obstructions) is checked against:
Abramsky, S. and Brandenburger, A. (2011), "The sheaf-theoretic structure of
non-locality and contextuality", *New Journal of Physics* 13, 113036,
arXiv:1102.0264v7 [quant-ph]; see `https://arxiv.org/abs/1102.0264` (abstract
read: contextuality/non-locality correspond to obstructions to global sections;
generalized parity proofs). Only the abstract was consulted; no technical
claim here depends on the full paper. **No quantum-measurement or physical
claim is made**; the figure is an exact finite XOR 1-dimensional constraint
network.

## Dependencies and self-containment

- Python 3 stdlib only: `argparse`, `colorsys`, `collections`, `itertools`,
  `pathlib`, `xml.sax.saxutils`; tests add `re`, `tempfile`, `unittest`,
  `xml.etree.ElementTree`.
- Deterministic: no randomness, timestamps, or environment-dependent output.
- Tests parse every SVG as XML and reject `<script`, `href`, `xlink:href`,
  `url(`, `@import`, `<image`, and any `http` occurrence outside the SVG
  namespace URI.

## Evidence labels, limitations, residual risks

- **Checked exactly (finite):** rule table and glider rows; event/covers counts
  and light-cone closure; detection uniqueness, width, height, connectivity;
  foliation axioms and linear extensions; parity counts and solutions; SVG
  validity, self-containment, determinism, committed-output freshness.
- **Not claimed:** background-free object identity, effective/interventional
  vs syntactic causal order, Bleybel temporal foliation axiom (iv), general
  sheaf theory, quantum contextuality, physical geometry/gravity, novelty of
  the constructions.
- **Limitations:** the finite open-boundary fabric is a declared
  specialization; the visual placement (axes, rows, slice colors) is
  presentation; object detection is background-relative by modal label;
  the parity triangle is only a minimal obstruction example.
