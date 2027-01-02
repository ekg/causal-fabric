# M6 — Visual Story: Computation as Spacetime (Wave 3)

*Wave-3 deliverable, visual/interactive explanatory story. Strict 20-minute timebox. Only this note and the
prototype directory `experiments/computation_as_spacetime/wave3/visual_story/` were created; no other file was
modified; no commit.*

## Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended,
   *generative* computation, and which features of our descriptions are intrinsic to the fabric versus artifacts
   of a presentation? This stage translates the Wave-1/Wave-2 conceptual corrections into an accessible visual
   narrative: complete fabric (no deletion, no global clock), time as presentation, objects as
   background-relative patterns, local consistency vs global worlds, observers as kernels, and what is *not*
   forced.
2. **Alternatives, competing formulations, assumptions held open.** (i) Classical-definite layered carrier
   `(E, C, local interfaces, observer/intervention semantics)`; (ii) obstruction-first presheaf/process ontology
   with possibly empty global section and indefinite order; (iii) composition-first algebras; (iv) supplied CA
   spacetime as declared laboratory specialization. The story deliberately uses only finite, classical-definite
   specializations and labels them as such; it does not assert a single-primitive framework.
3. **What would count as advance / boundary / failure.** Advance for this stage: the program's actual claims
   become inspectable and correctly qualified for a non-specialist, with every drawn finite assertion re-checked.
   Boundary: figures make clear where an assertion is finite, background-relative, weakly verified, or
   cost-model-relative. Failure: presenting pictures, coordinates, or the parity CSP as theorems, physical
   claims, or novelty; hiding the open generativity/geometry/quantum gaps.
4. **How the stage avoids mistaking proxy progress.** Progress is not counted in figures, pages, or tests. The
   story is judged by whether each scene isolates a real distinction with exact data and an explicit
   qualification. No new theorem is claimed; the Ledger scene separates ESTABLISHED / BOUNDARY / OPEN.
5. **What remains unresolved and how findings should redirect.** Nothing in this stage changes the research
   priorities. The story surfaces, for a broad audience, the three gaps the syntheses identify: no non-vacuous
   fabric-intrinsic generativity predicate (CG/UA admit the preprogrammed tower W7), no emergent
   geometry/dimension/curvature, and no quantum/indefinite-order bridge. Wave 3 should keep those marked open and
   execute the falsification program.

## Sources read (this pass)

- `DIRECTION.md` (in full); `COMPUTATION_AS_SPACETIME_PROGRAM.md` (in full); `WAVE3_BRIEF.md` (in full).
- `notes/computation_as_spacetime/wave1/SYNTHESIS_WAVE1.md`; `notes/computation_as_spacetime/wave2/SYNTHESIS_WAVE2.md`;
  `notes/computation_as_spacetime/wave2/INDEPENDENT_SYNTHESIS_WAVE2.md` (all in full).
- `notes/computation_as_spacetime/wave2/L7_visualizations.md`; `experiments/computation_as_spacetime/wave2/L7_visualizations/README.md`;
  `experiments/computation_as_spacetime/wave2/README.md` (lab index, exact core, exact witnesses).
- Data cross-checks from committed artifacts: `wave2/L6_observer/results.json` (`c3_c6_covering_pair`),
  `wave2/L4_compatibility/results.json` (`parity_triangle` headline), `wave2/L1_ca_spacetime/results.json`
  (`effective_dependence` fields), `notes/computation_as_spacetime/wave2/T1_generativity_predicate.md`
  (Defs. 1–8, witnesses W0–W7, Theorem 1 statement), and L7's generator definitions.
- No new external primary source was fetched this pass. External claims carried into the story are the ones
  already source-checked in the Wave-2 records: Abramsky–Brandenburger (2011, arXiv:1102.0264) abstract-only via
  L7 (sheaf-theoretic reading only, no quantum claim); Cowen (1998) and Hughes et al. (2024) verified in the
  Wave-2 synthesis; Krebs–Verbitsky (arXiv:1407.3175) abstract-level in the independent Wave-2 synthesis and
  Lemma 2.7 checked in L6/L8. Nothing here promotes those to new claims.

## The story (accessible narrative)

**Title: "Computation as Spacetime — a visual story".** Five scenes, each a self-contained tab in the prototype.

1. **The complete fabric.** A computation can be described as a set of *events* and a dependency order between
   them, with no clock and no grid in the data. We simulate a tiny rule (elementary cellular automaton rule 80)
   on a 13-cell line for 9 layers and keep *every* event — 117 of them, joined by 296 dependency links. Nothing
   is deleted when later events stop using it. A persistent two-cell pattern (a "glider", object D) can be picked
   out using only the order and the labels: background = the most common label (0); D = the one maximal
   comparability-connected component of the 18 non-background events. Clicking an event shows its causal past
   (blue, 0) and causal future (orange, 0) — two events are causally related only if a directed chain joins them,
   not merely if they are drawn nearby. The axes and row numbers can be hidden: they are presentation. Honest
   qualification: D is background-relative, not a background-free identity theorem; the on-page layout is still a
   presentation.
2. **One fabric, two presents.** The same 117 events and 296 links admit two different "simultaneous slice"
   assignments. F1 (standard, `T_h(x,t)=t`) gives 9 slices of 13 events each. F2 (tilted, `S(x,t)=2t+x` with the
   two boundary singletons merged) gives 27 slices of sizes 2–7. Switching the slicing recolours events but
   changes no link. Both are verified order-preserving linked antichain foliations, distinct partitions, each
   refining to a linear extension. The lesson: a "row snapshot" is a view, not the world.
3. **Local order, no global world.** The parity triangle (`x⊕y=1` on every edge) is locally and pairwise
   satisfiable but has no global assignment (0 of 8); the square has exactly 2 (of 16: 0101 and 1010).
   Clicking variables toggles values and updates satisfied edges. Exact counts: triangle — 8 assignments, each
   edge 4/8, each pair 2/8, all 0/8, XOR around cycle `0 = 1`; square — 16 assignments, each edge 8/16, each
   pair 4/16, all 2/16, XOR `0 = 0`. Qualification: an exact XOR constraint network only; not a
   quantum-contextuality model and no physical claim.
4. **Covering twins.** An observer at a node of C3 (triangle) or C6 (hexagon) receives passive rooted views
   that are identical at every depth (canonical view code at depth 2: `((())(()))` for both; depths 0–8 checked
   here, all-depth equality analytic for cycles per L6). Yet the networks differ in size (3 vs 6), girth (3 vs 6),
   bipartiteness (no vs yes), and an active clockwise return probe takes 3 vs 6 steps. So "intrinsic to the
   network" does not imply "recoverable from inside"; recoverability is defined by the observation and
   intervention scheme. Qualification: undirected port-labelled graph specialization; a bare acyclic causal poset
   has no nontrivial connected covers; L6 also shows a fibre-symmetric edge cut does not distinguish them while
   a single-lift edge cut does.
5. **Established vs speculative ledger.** Plain badges separate what is established on exact finite objects /
   in a named class (ESTABLISHED), conditional negative boundary results (BOUNDARY), and not established (OPEN).
   Includes a non-specialist glossary.

## Figures — text specs and exact data needed

All figures are rendered from data computed at page load and independently re-derived by `test_story.py`.
Shared data: rule 80 truth table `110,100 → 1` else 0; width `W=13`, layers `T=9`, seed cells `x=2,3` at `t=0`;
events `(x,t)` with `0≤x<13`, `0≤t<9`; covers `(x,t)→(x+dx,t+1)` for `dx∈{-1,0,1}` when in bounds.

**Fig 1 — Complete fabric and object D.**
- Exact data: `|E| = 117`; `|covers| = 296`; labels: 99 zeros, 18 ones; background label 0; defect `D` = 18
  events = `{(2+t,t),(3+t,t) : 0≤t≤8}`; 1 comparability component; poset width `2`; chain height `9`;
  per-layer covers `37` (`2 + 3·11 + 2`) × 8 layers = 296.
- Spec: horizontal axis `x=0..12` (presentation), vertical `t=0..8`; events at `(x,t)`; thin lines for covers;
  circles for events (dark = label 1, light = label 0); dashed amber rings on D; optional axes/rows overlay;
  click event → causal past/future highlight and counts.
- Variants for other layouts: same data can be drawn intrinsic-only (no axes, any order-respecting placement)
  or as a full bipartite cover graph.

**Fig 2 — One fabric, two foliations.**
- Exact data: F1 `T_h(x,t)=t`: 9 slices, each 13 events; F2 `S(x,t)=2t+x` with raw keys `0,1` merged and
  `27,28` merged: 27 slices, `min size 2`, `max size 7`; F2 slice 0 = `{(0,0),(1,0)}`, slice 26 =
  `{(11,8),(12,8)}`; both: `order_preserving = antichain = linked = linear_extension = true`; partitions distinct.
- Spec: two panels or one toggleable panel; identical edges; colour by slice index (redundant numeric legend);
  annotate slice count and fibre size range; state weak (linked) foliation, not Bleybel temporal axiom (iv).

**Fig 3 — Local-to-global obstruction (parity triangle vs square).**
- Exact data: triangle `n=3`, edges `(0,1,1),(1,2,1),(2,0,1)`: total 8; per-edge `[4,4,4]`; per-pair `[2,2,2]`;
  global `0`; cycle XOR `1`. Square `n=4`, edges `(0,1,1),(1,2,1),(2,3,1),(3,0,1)`: total 16; per-edge
  `[8,8,8,8]`; per-pair `[4,4,4,4,4,4]`; global `2`; solutions `0101`, `1010`; cycle XOR `0`.
- Spec: draw triangle/square with variable nodes; edge solid green if satisfied, dashed red if not; table of
  exhaustive counts; buttons for assignments; note "XOR CSP only, not quantum contextuality".

**Fig 4 — Covering twins C3 vs C6.**
- Exact data: C3 `n=3`; C6 `n=6`; canonical non-backtracking rooted view code depth 2 `((())(()))` for both;
  equal for all depths `0..8`; `C3_active_return_time = 3`, `C6_active_return_time = 6`; girth `3` vs `6`;
  bipartite `false` vs `true`. Cross-checked against `L6_observer/results.json`
  `graph_fabric.c3_c6_covering_pair`.
- Spec: two small cycle drawings with root node 0 highlighted; depth slider `h=0..4`; monospace view code for
  each; status "views identical: YES"; return-probe button showing 3 vs 6.

**Fig 5 — Layers of dependence (static; specified, not drawn in prototype).**
- Exact data from `L1_ca_spacetime/results.json` (`effective_dependence`):
  Rule 90 syntactic support `[true,false,true]`, realized direct single-step effective fractions `[1.0,0.0,1.0]`
  (counts `[2440,0,2440]`), multi-step perturbation transitivity-violation fraction `0.632452`; Rule 110
  support `[true,true,true]`, direct fractions `[0.339344,0.741803,0.803689]` (counts `[828,1810,1961]`),
  transitivity-violation fraction `0.48473`; Life 9-slot support all true, centre direct fraction `0.227865`
  vs neighbours `0.3815–0.3906`, transitivity-violation `0.52587`; block CNOT transitivity-violation `0.496042`;
  Rule 90 and Rule 110 share the identical causal-template edge set (`7320` edges).
- Spec: three columns (syntactic / direct effective / multi-step realized); show support bars and a
  non-transitivity arrow diagram; caption "order alone does not encode the rule; effective ≠ syntactic ≠ realized".

**Fig 6 — What is not forced (static; specified).**
- Data: centralized collapse (unbounded state/arity → one-event realization); same parity/equality behaviour on
  chain, tree, grid, expander; separated vs serialized equality (frontier capacity vs width-1 chain); bounded
  interface generic Boolean function sample cost `N = Ω(2^n/n)`; depth ≥ `⌈log_b n⌉`; frontier
  `∑_{∂A} b_v ≥ CC^→(f)`; doubling-metric bound `t ≥ ½(n/M)^{1/d}` (all class-indexed, from T2/H1–H3).
- Spec: side-by-side chain/tree/grid/expander for one task, and a "cost currency" panel showing each bound's
  named budget; caption "no unconditional geometry; the currency matters".

**Fig 7 — Generativity ladder and boundary (static; specified).**
- Exact data: T1 separation witnesses W0–W7 with predicate columns P, D, U, SR, CG, UA, OED^O (T1 §3 table).
  W7 preprogrammed tower: CG ✓, UA ✓, OED^O false; W5 ramified tower: CG ✓, UA ✓; W6 conflict-branch
  antichain: CG ✓, UA false; W0 2-cycle: P only. T1 Theorem 1: `|T| ≤ 2^{N_m²}`, `N_m = 1+q+…+q^m`, so no
  progressive constructional chain longer than `2^{N_m²}` under bounded interface `m` and alphabet `q`.
- Spec: 8×7 grid with ✓/– marks; highlight W7 as the sharp internal boundary; panel explaining that CG/UA
  admit W7 and OED^O is observer-relative; statement "Theorem 1 is a finite cardinality result, not a theorem
  about sustained organization".

**Fig 8 — Established vs speculative ledger.**
- Text/table figure; content is Scene 5 of `index.html`; see next section.

## What is established vs speculative (explicit ledger used in the story)

| Item | Status | Basis |
|---|---|---|
| Complete fabric with all events; 117 events / 296 covers; object D (18, width 2, height 9) | ESTABLISHED (finite, background-relative object) | Rule 80 simulation; L7; `test_story.py` |
| Two distinct linked antichain foliations F1 (9×13) and F2 (27, sizes 2–7) of one fabric | ESTABLISHED (finite; weak foliation only) | L2, L7; `test_story.py` |
| Parity triangle 0 global, square 2 global; pairwise consistent | ESTABLISHED (finite XOR CSP; not quantum) | L4, L7, L8; `test_story.py` |
| C3/C6 identical passive views, active return 3 vs 6, size/girth/bipartite differ | ESTABLISHED (graph specialization; L6 all-depth analytic) | L6, L8 |
| Syntactic ≠ effective ≠ realized dependence; influence non-transitive; causal template rule-independent | ESTABLISHED (finite CA fixtures, sampled Life) | T6, L1 |
| Finite computation does not force geometry; centralized collapse; resource-indexed bounds | BOUNDARY (named classes/budgets) | T2, H1–H3 |
| Bounded interface ⇒ progressive chain length ≤ 2^{N_m²}; CG/UA impossible in that regime | BOUNDARY (cardinality; finite result) | T1 Thm 1 |
| Object identity background-relative; no canonical decomposition | BOUNDARY | B1, B3, L3 |
| CG/UA satisfied by preprogrammed tower W7; OED^O observer-relative; predicate not solved | BOUNDARY/OPEN | T1; Wave-2 synthesis §1.3, §2.3 |
| Observer architecture-indexed; C3/C6 not a causal-poset covering theorem | BOUNDARY | T5, L6 |
| Cost models not one currency; dimension dictionary missing | BOUNDARY | T2, Wave-2 synthesis §2.4 |
| Quantum/contextual/indefinite-order fork unresolved | OPEN (three independent axes) | T4, J4 |
| Emergent geometry/dimension/curvature/Lorentz; physical lifts | OPEN / SPECULATIVE | Wave-1/Wave-2 syntheses |
| Fabric-intrinsic non-vacuous generativity; generativity without global order | OPEN | T1, T4 |
| Wave-2 falsification program executed | NOT DONE (design only) | FALSIFICATION_PROGRAM_WAVE2; synthesis |

## Interactive prototype

Location: `experiments/computation_as_spacetime/wave3/visual_story/`.

- `index.html` — single-file, self-contained (inline CSS/JS/SVG; no network, external scripts, fonts, images,
  or links; the only `http` string is the required SVG namespace, stripped in tests). Five tabbed scenes with:
  - Scene 1: canvas of the fabric; toggles for presentation overlay and object highlight; click any event to
    highlight causal past/future with counts; keyboard activation (Enter/Space); `aria-live` status.
  - Scene 2: F1/F2 slicing toggle; slice-index colouring; click an event for its slice; verification facts
    computed live.
  - Scene 3: parity triangle/square; click variables to toggle; exhaustive count table; preset buttons.
  - Scene 4: C3/C6 drawings; depth slider; canonical view codes and equality computed live; return-probe button.
  - Scene 5: ledger with `<details>` sections and glossary; `<noscript>` text fallback.
- `test_story.py` — 10 stdlib `unittest` tests: independent Python recomputation of every number; cross-check
  against L4/L6 `results.json`; glider motion; HTML self-containment; Node-core invocation.
- `test_core.mjs` — extracts the exact STORY core from `index.html`, asserts all headline values, syntax-checks
  the full inline script, and executes the DOM wiring against a minimal stub to exercise button/depth handlers.
- `README.md` — usage, scope, evidence labels, accessibility notes.

## Validation (observed)

```bash
python3 -m unittest experiments/computation_as_spacetime/wave3/visual_story/test_story.py -v
# Ran 10 tests ... OK

node experiments/computation_as_spacetime/wave3/visual_story/test_core.mjs
# prints {"ok": true, ...} with events 117, covers 296, defect width 2 / height 9,
# f1 slices 9, f2 slices 27, triangle 0, square ["1010","0101"], c3Return 3, c6Return 6
```

Independent Python verification (`test_story.py`) confirms: 117 events, 296 covers, 99/18 labels, 18 defect
events, 1 component, width 2, height 9; F1 9×13; F2 27 slices sizes 2–7; all foliation checks true; distinct
partitions; triangle 0/8 (per-edge 4, per-pair 2); square 2/16 (per-edge 8, per-pair 4, solutions 0101/1010);
C3/C6 views equal depths 0–8, depth-2 code `((())(()))`, return times 3/6; L6 and L4 cross-checks pass; HTML
self-contained; Node core + interaction stub pass.

## Residual risks and limitations

- Figures 5–7 are text specs only in this prototype (not interactive); their numbers are quoted from committed
  Wave-2 artifacts and were not re-derived independently in this pass (L1 results were inspected; T1 Theorem 1
  was read directly; H1–H3/T2 numbers come via the syntheses and were not re-verified against those notes).
- The prototype's object D is deliberately background-relative; do not read it as a background-free object
  criterion. The layout on screen is a presentation, stated in the page.
- `test_core.mjs` runs the DOM wiring against a stub, not a real browser; rendering/visual layout and CSS were
  not exercised by an automated browser test. It checks logic and interaction handlers only.
- External literature claims carried into the page are limited to the already-recorded Wave-2 source checks;
  no new primary-source fetch was performed in this timebox. The parity network is not a contextuality model.
- Scene 4 uses the undirected graph specialization C3/C6 from L6; it is not a theorem about general causal
  fabrics or acyclic conflict fabrics.
- No novelty is claimed for rule 80, gliders, foliations, parity obstructions, covering twins, or the
  pedagogical framing.
