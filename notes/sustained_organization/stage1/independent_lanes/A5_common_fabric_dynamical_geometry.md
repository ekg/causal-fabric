# A5 — Common causal fabric and dynamical geometry (Stage 1, independent lane)

Status: **design + provisional analysis**. Nothing in this lane has been executed yet; every quantitative statement below is derived by hand from the calibration conventions in `context.md` and is labeled accordingly. No new metric is proposed as an independent predictor.

## 1. Question

Take the canonical object: a finite region of spacetime as a transducer, boundary ports retained, interior forgotten. Persistent computation patterns are then *invariants of the transducer relation* under a declared class of free operations (support of the dependency, a conserved parity, a stabilizer normal form, a minimal causal-state quotient), not pictures of wires.

This lane asks: when a transducer persists a pattern, does it thereby impose a **common causal environment** — a structure shared by all subsystems or tasks that use that region — and can that environment legitimately be called **geometry**? The three canonical questions stay separate and are answered in that order: which dependency structure is present, what any realization must pay, and whether the answer changes a concrete decision (partitioning a simulator, retaining state, placing a sensor).

## 2. Vocabulary fixed for this lane

One spelling per concept, used throughout:

- **fabric**: a finite region with boundary ports, represented only by its transducer relation.
- **persistent pattern**: an invariant of that relation across the declared free operations.
- **operational distance** `d_op(i, j)`: minimal cost, in a *declared* cost model, to realize an influence from port `i` to port `j`. Never reported without the cost model named.
- **accessibility** `A(i -> j)`: whether `d_op(i, j)` is finite at fixed finite time `t`.
- **boundary profile** `b(k)`: exact minimal contiguous MPO bond dimension across the `k`-th cut of a fixed ordering; the canonical non-decorative baseline from `context.md`.
- **bundle**: how coordinates are grouped into parties (contiguous blocks of `t` cells; party-local `(x_i, y_i)`; striped blocks).

Cost models, which must never be conflated (allowed-operation separation):

- **C1** — static tensor conversion under arbitrary invertible local maps, output translation zero cost. This is not a causal model and need not respect time.
- **C2** — nearest-neighbor causal realization: wiring/translation has an explicit price per layer per edge.
- **C3** — observer access separately to past and future, with a clock/layer transition that is free.

## 3. Fixed, adaptive, and inferred geometry

Three distinct hypotheses, kept apart because they make different falsifiable predictions:

**Fixed (laboratory frame).** One cost model and one bundle are declared before any measurement; `d_op` is then task-independent. Falsifiable: the same ordering of ports must serve every task. This is the default in C2 with a fixed ordering and zero-cost simplification forbidden.

**Adaptive.** The organization may change under control: a moving frame, an aperture that shifts, rewiring bought at a stated price per edge per step. Frame choice becomes an *operational decision*, so the honest output is a triple — fixed frame, best moving frame, worst frame — plus a task for which the choice matters. An adaptive geometry that is never charged is C1 in disguise and must be reported as bookkeeping, not physics.

**Inferred.** Reconstructed from observed dynamics or correlations. Two non-identifiabilities must be declared up front: (i) *gauge* — invertible local relabeling leaves the transducer relation unchanged and moves any reconstructed `d_op`; (ii) *bundle* — regrouping ports changes accessibility without changing the relation. Inferred geometry that is not reproducible under an independent access pattern is likely an artifact of the observer, not a property of the fabric.

## 4. Response of operational distance to added and deleted structures

Proposed response profile for a change `Δ` to the carrier (add or delete a dependency edge, a cell, a layer):

- **monotonicity of cost.** *Proved (trivial):* in any monotone cost model where added structure is free to use, adding `Δ` weakly decreases `d_op` for every pair, and deleting it weakly increases `d_op`. Strictness is *not* implied and is the empirical content.
- **what actually moves.** Four responses must be reported separately: (a) pairwise `d_op`; (b) the reachability set `A`; (c) the boundary profile `b(k)`; (d) the worst-case persistent bit cost `ceil(log2(max class count))` of the exact causal-state quotient with free clock/layer transitions. A change that moves (a) while leaving (c) and (d) fixed did not improve any of the canonical baselines.
- **re-encoding is not transport.** When a cell is deleted, a persistent bit may be re-encoded inside the survivors at zero transport cost under C3. That is not the fabric "carrying" the pattern across the gap. Any deletion response must say which of the two occurred.
- **cut quantity is not a graph cut.** The cost across a partition is a max-flow-style quantity on the *dependency*, and flattening ranks bound it from below. Ordinary graph connectivity does not bound it.

## 5. Geometric versus low-diameter non-geometric carriers

Two families, same number of dependency edges, both finite and exactly analyzable:

- **geometric**: ring or chain, `d_op ~ r`, ball growth polynomial in `r`, cut size grows as the boundary `r^(D-1)`, low-order MPO descriptions available.
- **low-diameter non-geometric**: cycle plus one hub, or an expander, `d_op = O(log N)`, every cut large, no boundary-to-volume separation, no local MPO scheme helps.

The decision-relevant contrast is not "distance versus no distance". It is: **a low-diameter carrier can host a persistent pattern whose own internal dependency graph is geometric.** Carrier geometry and pattern geometry are different objects and must be named separately. A scalar diameter does not detect this difference; the boundary profile `b(k)` and the causal-state quotient do.

Consequence for interpretation: if a hub lowers every `d_op` to `<= 2` while raising every contiguous `b(k)`, then "better connected" and "operationally better for the partition task" point in opposite directions. `d_op` alone is therefore insufficient as a geometry proxy: it is compatible with geometric and expander carriers alike and does not distinguish *closer* from *more entangled*.

## 6. Why diverse systems might share geometry

Two competing mechanisms, and a test that separates them:

- **task-implied (convergent).** *Conjectural:* if two realizations compute the same transducer relation under the same C2 price, then lower bounds that depend only on that relation — tensor rank across a cut, minimal bond dimension — force the same boundary profile, hence the same geometry-like constraint. Geometry would then be a property of the task, not of the substrate.
- **observer-implied (skeptical).** *Conjectural, and the strongest objection:* if the bundle is chosen once and never varied, shared geometry may be an artifact of the access interface. If every geometry statement changes when the bundle changes, "common geometry" is a convention.

Deciding test: hold the transducer relation fixed, vary the bundle, and keep only statements that are bundle-invariant. The central bet of the project is precisely that the multipartite (non-product) part of the relation survives this variation while the pairwise part does not; "common geometry" is likely to be the weak, pairwise part.

Note also that *common geometry* and *common causal environment* are not the same claim. A shared cost model is cheap and may suffice for shared geometry. A shared causal environment should require the fabric relation to be non-product — two subsystems whose joint transducer does not factor. Conjecture: the latter, not the former, is what a persistent pattern needs.

## 7. Warning: connectivity change is not physical curvature

Do not equate graph-connectivity changes with curvature. Reasons, in order of forcefulness:

1. **Curvature is second order and metric-dependent.** It presumes a metric plus an ability to compare directions (parallel transport). Adding one edge is a first-order change in an adjacency presentation and can produce discontinuous jumps in `d_op`. A quantity that jumps under a single-edge change is not curvature.
2. **Presentation dependence is not ruled out.** Subdividing an edge, inserting a degree-2 gadget, or applying an invertible local relabeling can mimic a "connection change" while leaving the transducer relation untouched. Any claimed geometric invariant must first survive a declared transformation class — otherwise it is a statement about a chosen drawing.
3. **Coarse-graining is chosen, not measured.** Graph-analytic curvature proxies are reweightings of degree and adjacency. Under the project rule that a metric algebraically determined by a baseline must not be benchmarked as an independent predictor, such a proxy must be reported as a derived baseline, not as a new invariant.
4. **The honest term is "accessibility change".** Report `ΔA` and `Δd_op` against a named cost model and bundle; call it curvature only if a metric, a transport, and a scale-relative comparison all exist. For a finite fabric with an explicit wiring price, they generally do not.

## 8. Concrete finite experiments

All are exact (integer rational or GF(2) enumeration) at the stated sizes; modular ranks give lower bounds on rational rank; no numerical SVD claim is made without a tolerance sweep, and no SVD is offered as a certificate.

- **E1 — accessibility is not distance (exact, GF(2)).** Ring of `N = 3t` cells, `t = 2^k` (`t in {1, 2, 4}`), evolve `t` steps, rules 90 / 102 / 170, three contiguous blocks of `t` cells. Perturb one cell and record the exact `t`-step dependency. One-sided rules 102 and 170 give a directed light cone with `d_op = |i - j|` inside the cone. Rule 90 gives a connected dependency graph yet parity-gated influence: opposite-parity pairs are unreachable at finite `t` under the pure rule. This is a finite counterexample to "connected dependency graph implies causal accessibility".
- **E2 — add and delete structure (exact, tiny).** Add one priced long-range coupling to the ring; then delete one cell (open chain). For each change report (a) `d_op`, (b) `A`, (c) `b(k)`, (d) `ceil(log2(max class count))` of the exact causal-state quotient with free clock/layer transitions, alongside retaining all `w` bits, linear observability rank, ordinary time-cut rank, and query caching. Count transition storage and runtime separately.
- **E3 — bundle sensitivity (the decisive negative control).** Recompute E1 and E2 under three bundles: contiguous blocks of `t` cells, party-local `(x_i, y_i)`, striped blocks. Keep only bundle-invariant statements.
- **E4 — frame choice with an operational task.** Same dependency, output translation free (C1) versus charged in C2. Report fixed laboratory frame, best moving frame, worst frame, and a task (moving aperture for sensor placement; simulator partitioning with a declared block order) where one choice is correct. Without the task, the comparison is decorative and must be dropped.
- **E5 — geometric versus low-diameter, equal edge count.** `N = 3t` ring versus cycle-plus-hub with an equal number of dependency edges. Predictions to test: hub gives `d_op <= 2` pairwise yet strictly larger `b(k)` at every contiguous cut; ring preserves cut-locality. Enumerate for `t <= 4`.
- **E6 — deletion response of a persistent bit.** Distinguish zero-transport re-encoding inside survivors (C3, free clock/layer transitions) from actual transport. If the bit can be re-encoded at zero cost, the deletion changed no invariant and only changed a presentation.

## 9. Findings (provisional, labeled)

- *Proved (trivial):* monotonicity of a monotone cost model under added or deleted free structure; strictness is not implied.
- *Proved (exact enumeration, small sizes):* under rule 90 at finite `t`, the dependency graph is connected while accessibility splits into parity sectors. Accessibility is therefore strictly stronger information than connectivity.
- *Proved:* carrier geometry and pattern geometry are distinct objects; no scalar diameter determines the boundary profile.
- *Conjectural:* lower bounds on boundary size that depend only on the transducer relation are the strongest available geometry-like constraints, and they are bundle-sensitive unless the port structure is fixed and stated.
- *Conjectural / warning:* `d_op` alone cannot serve as a geometry or curvature proxy in the stated cost models.
- *Negative result, recorded as such:* in the one-sided rules 102 and 170 a perfectly well-defined directed distance exists with no plausible curvature content; nothing is gained by dressing it geometrically.

## 10. Surprises

- In the *more symmetric* two-sided rule 90, the natural distance and the natural reachability disagree, while the less symmetric one-sided rules have reachability exactly matching distance. The naive picture where symmetry implies geometric structure is inverted by this finite case.
- Adding a hub is a monotone graph-level improvement that can be a strict operational loss for the contiguous-cut partition task. Improvement is not preserved across the two levels.
- Deleting a structure need not change any invariant at all, because the pattern re-encodes. The tempting "distance grew, so the fabric is now more curved/constrained" reading is often a presentation effect.

## 11. Open questions

1. Does a bundle-invariant, task-independent operational geometry exist at all, or is every geometry relative to a declared access and cost model? Sharp form: exhibit one transducer relation and two bundles under which every `d_op` ordering *reverses*. That single counterexample would settle the strongest objection at Stage 1.
2. Is "common geometry" strictly weaker than "common causal environment"? Test: a product relation over a shared cost model should give shared geometry with no shared causal environment.
3. Can a low-diameter non-geometric carrier produce an *extensive* gap in the sense of the first open target (no decomposition into repeated bounded-size triples)? If yes, geometry is not the organizing principle; if no, low diameter deserves an explicit price.
4. Does any graph-derived geometric quantity survive when compared against the flattening-rank baseline? If it is algebraically determined by those ranks, it is not an independent predictor and must be demoted.

## 12. Lane discipline

Exact versus numerical evidence is always stated. No rule is ranked by a vague scalar called complexity. Parameterizations by `omega`, exact/border/asymptotic rank, and cost-model labels (C1/C2/C3) are never merged. This file is a design plus provisional analysis: no experiment above has been run in this lane, and every quantitative claim here is hand-derived from the conventions in `context.md` and should be re-derived independently before being cited.
