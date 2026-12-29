# B3 — Residual state: minimal realizations, memory lower bounds, communication tradeoffs

Stage 1 independent lane, no repo scan performed. All finite computations below were done by hand over GF(2) and are labelled accordingly; they have not been script-reproduced yet. Links to prior repo lanes are links to the named seams in `context.md`, **not** theorem transfers; I did not inspect those directories (strict no-scan constraint of this run).

## 1. Operational residual behavior / state

Fix a finite transducer cut with boundary input record `h` (past) and future boundary record `o`. Define the passive future behavior `beh(h)` as the function from admissible future boundary continuations (interventions on the input ports) to boundary output records.

- **Residual equivalence (Nerode):** `h ~ h'` iff `beh(h) = beh(h')` on every admissible continuation. Classes = residual states; quotient = minimal deterministic realization.
- **Distinguishability history pair:** `(h, h')` plus a continuation `z` separating them. A *distinguishing set* for a class is a set of histories pairwise separated by some continuation.
- **Residual state vs physical state:** the state at a cut is the equivalence class of past boundary histories; it is not the interior configuration, and may be smaller or larger depending on which boundary ports the observer accesses.

Baseline from `context.md` (keep as a baseline, do not reify): with free clock/layer transitions the exact causal-state quotient has worst-case persistent bit cost `ceil(log2(max class count))`; compare raw `w`-bit state, linear observability rank, ordinary time-cut rank, query caching, and count transition storage and runtime separately.

## 2. Exact finite witness models (3-cell ring, GF(2))

Ring of 3 cells, `x ∈ GF(2)^3`, one layer `y = F(x)`, then repeat with state `x ← y`. Treat `y` as the observed boundary output; `M` is the GF(2) matrix of `F`. Write `S` for cyclic shift `(Sx)_i = x_{i+1}`, `E = {even-parity vectors}` (4 elements), `J` all-ones.

| Rule | `F` | `M` | `rank M` | `ker M` | residual classes | quotient dynamics on classes |
|---|---|---|---|---|---|---|
| 170 | `y_i = x_{i+1}` | `S`, `S^3=I` | 3 | `{000}` | 8 | `C3`: fixed `000,111`; cycles `100→010→001→100` and `110→101→011→110` |
| 90 | `y_i = x_{i-1}+x_{i+1}` | `J+I` (all off-diagonal) | 2 | `{000,111}` | 4 | idempotent (`M^2=M`, `M|_E = id`): output constant after first step |
| 102 | `y_i = x_i+x_{i+1}` | `I+S` | 2 | `{000,111}` | 4 | `M^4=M`, `M|_E` is 3-cycle `110→011→101→110`, `000` fixed |

Checks (direct GF(2), on the 3-ring): `(J+I)^2 = J^2+I = J+I` since `J^2=3J=J (mod 2)`; `(I+S)^4 = S+I`, and on `E`, `Sw+S^2w=w`; `S^3=I`. For all three rules `ker M^k = ker M` for every `k ≥ 1`, so `beh(x)=beh(x')` iff `Mx = Mx'` iff `x-x' ∈ ker M`. Hence the residual classes are exactly the cosets of `ker M`, and the class count is `2^{rank M}`.

Consequences (exact, same 3-cell ring):
- Rule 90: from any `x`, the observed sequence is `(Mx, Mx, Mx, ...)`; e.g. `001 → 110,110,...`. Classes `{000,111}, {001,110}, {010,101}, {100,011}`.
- Rule 102: from `x=001` the sequence is `011,101,110,011,...`; classes `{000,111}, {001,110}, {010,101}, {100,011}` — same partition as rule 90 (both have `ker M = {000,111}`) but different quotient dynamics.
- Rule 170: `y_0` determines `x` and all future outputs; all 8 states pairwise distinguishable.

## 3. Minimal realizations and quotients

- **Counting/minimality:** a deterministic residual realization with `S` states can separate at most `S` residual classes, so `|S| ≥ K`, `b ≥ ceil(log2 K)`, `K` = number of residual classes. Achieved by listing the `K` classes and taking induced transitions: minimal realization = Nerode quotient, unique up to isomorphism for fixed input/output alphabet.
- **Linear case:** for linear dynamics `x_{k+1}=M x_k` and linear readout, the residual quotient is `GF(2)^3 / ker O` with observability stack `O = [M; M^2; ...]`; here `rank O = rank M` and minimal linear dimension = `rank M`, which equals `log2 K` (classes are a vector space). Values: 2, 2, 3 bits for rules 90, 102, 170 vs 3 bits raw state. So raw state is non-minimal for 90 and 102.
- **No gap for linear systems:** when residual classes form a coset space of a subspace, `ceil(log2 K)` and linear observability rank coincide; the counting bound is algebraically determined by the linear baseline. Per `context.md`, do not benchmark it as an independent predictor in the linear regime.
- **Quotient uniqueness caveat:** uniqueness is only for the deterministic autonomous behavior at the cut. Different cuts (past vs future, layer before vs after output) and different free clock conventions can yield different quotients; check each seam separately.

## 4. Distinguishability histories and data processing (rule 90 witness)

Let the observer's access `A` range over port sets at a cut. Refinement statement (proved by direct check): if access `A'` is a function of access `A`, then `≡_{A'} ⊇ ≡_A`, so every protocol restricted to `A'` factors through a coarsening of the `A` partition; extra observed ports can only separate more classes, never merge.

| Observer access (rule 90, 3-ring) | observed data | # residual classes | class representatives |
|---|---|---|---|
| one future output cell only (`y_0` at cell 0) | 1 bit `x_1+x_2` (constant in time) | 2 | `{010,100,110,000}` / complement |
| all future output cells (`y = Mx`) | 2 bits, `Mx ∈ E` | 4 | cosets of `{000,111}` |
| current `x` and `y` (paired ports) | 3 bits | 8 | singletons |

This is the exact 2 < 4 < 8 refinement chain for one rule, one ring, one cut. It makes the observer-access convention decisive: the same rule has residual cost 1, 2, or 3 bits depending on which ports the task exposes. Exact `x`-pairing access makes the residual state coincide with raw state.

## 5. Memory lower bounds and communication tradeoffs

- **Memory lower bound (worst-case, exact, deterministic):** at a cut, two histories in different residual classes must be represented by different protocol states, so `b ≥ ceil(log2 K)`. Caveats: worst-case over histories, exact (no error), no side channel/recomputation from retained boundary records; if the boundary record is retained, the bound applies to total stored information, not to a designated "memory" location. `context.md` separately requires comparing ordinary time-cut rank and raw-state retention.
- **Transition storage / clocking (rule 90 vs 102):** persistent class count is 4 for both. Rule 90's quotient map is the identity (no transition table beyond a constant; transient length 1). Rule 102's quotient map is a 3-cycle on `E\{0}` plus fixed `000`; in a fixed lab frame it needs either a 3-phase clock or phase stored, while with free layer/clock transitions the map itself is free. So worst-case bit cost alone does not order the two rules; count transition storage and runtime separately.
- **One-message communication (exact):** Alice holds `x`, Bob must predict the truth table of the future behavior restricted to his query set `Q`. Minimum number of messages = number of distinct restricted rows `x ↦ beh(x)|_Q` (`context.md` baseline). For the 3-ring with output-only access:

| Bob's query set `Q` | rule 90 | rule 102 | rule 170 |
|---|---|---|---|
| full next layer `y_0` (or full future, since `y_0` determines it) | 4 | 4 | 8 |
| parity of `y_0` (`Σ_i y_i`) | 1 (constant 0) | 1 (constant 0) | 2 |
| single coordinate `(y_0)_0` | 2 | 2 | 2 |

  Full-future row count equals the residual class count `K` (4,4,8), so the one-message lower bound matches the memory lower bound in this model. Restricted queries give strictly smaller counts (parity: 1 or 2; one coordinate: 2), showing that neither `log2 K` nor flattening rank bounds communication for a fixed task unless `Q` separates the classes.
- **Adaptive vs one-message:** not tested here. An interactive protocol with `k` bits can beat the `log2 K_Q` counting bound only by changing the communication model (multiple rounds, side information); this is Open question O4.

## 6. Counterexamples and non-transfer traps

1. **Raw state ≠ residual state:** rules 90 and 102 on the 3-ring have 8 physical states but 4 residual classes; retaining 3 bits is wasteful by the exact counting bound.
2. **Flattening / time-cut rank ≠ residual memory:** the 1-layer graph tensor `Σ_x |x>_A |F(x)>_B` has flattening rank 8 for every rule (inputs distinct on `A`), while output-only residual memory is 4,4,8. Time-cut rank is the raw-state count for paired access; it must not be used as a lower bound on observer-restricted residual state, nor vice versa.
3. **Linear vs nonlinear residual quotient (constructed toy counterexample):** state `x ∈ GF(2)^2` with identity dynamics and scalar output predicate `q(x) = [x = 00]`. Residual classes = 2 (1 bit), exactly realizable deterministically. No linear-dynamics/linear-readout realization emits `q`: any row `c` has `c·00 = 0 ≠ q(00)`, and any affine row with offset `1` would need `c·(10) = c·(01) = 0` hence `c·(11) = 0 ≠ 1`. So a nonlinear output predicate can separate counting minimality from linear observability rank. This is a constructed 2-bit witness, not a ring rule; it flags that the linear equivalence (`log2 K = rank O`) must not be transferred to nonlinear tasks or tensor models.
4. **Task does not separate classes:** rule 90 with query "parity of `y_0`" needs 1 message, not 4; reporting `log2 K` as a communication lower bound without checking `Q` is wrong.
5. **Same class count, different resources:** rules 90 and 102 have identical partition `{000,111}` cosets yet different quotient maps (identity vs `C3`); class count alone is not a full cost profile.
6. **No individual two-cell shortcut (rule 90):** no pair of raw coordinates determines `Mx ∈ E`; two states differing by a weight-1 vector are in different classes, so representing the 2-bit residual state requires a grouped/parity-like trace (e.g. `(x_0+x_1, x_0+x_2)`), not a subset of two cells. Ties to the `context.md` instruction to compare individual spacetime observations with grouped traces charged once.

## 7. Links to prior repo theory (conceptual only, no transfer assumed)

- **Causal-state quotient (`experiments/transducer/`):** both objects partition histories and count classes for persistent-state cost. Transfer to check first: same input/output alphabet, same clock/layer-transition convention, and whether the transducer lane's "free clock" makes the rule-102 `C3` phase free. Do not assume their class-count bounds automatically apply to the output-only access used here.
- **Observability/control (`experiments/observability/`):** linear observability rank is the `rank M` column above; the correspondence `rank O = log2 K` is exact only for linear readout and coset classes (Section 6.3 gives the failure mode). Their grouped sensor/actuator baseline maps to the parity-cell/grouped-trace comparison in Section 6.6.
- **Tensor geometry / bond dimension (`experiments/geometry/`, `experiments/reference/`):** exact minimal contiguous MPO bond dimensions are flattening ranks; Section 6.2 shows they count raw states under paired access and are a different invariant from observer-restricted residual classes. Any bridge must fix observer access and prove a row-space correspondence, not cite rank monotonicity.
- **Matroid/partition invariants (`experiments/matroids/`):** the data-processing fact is monotonicity in the refinement order on partitions of histories; this is analogous to rank monotonicity for partitions/matroids but the ground sets differ (histories vs coordinates), so no theorem is imported. Check definitions side by side before claiming any identity between residual-partition counts and matroid invariants.
- **Composition (`experiments/composition/`):** quotient realization is canonical under serial composition; check whether residual classes compose multiplicatively or whether cuts need joint distinguishability before reusing replacement claims.
- **Frames/wiring (`experiments/frames/`):** Section 5's fixed-frame vs free-clock distinction is exactly the frame/wiring separation; the `C3` phase of rule 102 is a concrete small instance to hand to that lane.

## Findings

- **F1 (proved by hand, GF(2), 3-ring):** under output-only access, residual classes = cosets of `ker M`, so `K = 2^{rank M}`; rule 170: `K=8`, 3 bits; rules 90 and 102: `K=4`, 2 bits. Raw state is 3 bits for all three.
- **F2 (proved by hand):** the observer-access refinement chain for rule 90 is exactly 2 < 4 < 8 classes for (single future cell) < (all future outputs) < (`x` and `y` paired).
- **F3 (proved by hand):** worst-case persistent bit bound `ceil(log2 K)` is tight for deterministic realization on these models; transition storage differs between rule 90 (identity quotient) and rule 102 (`C3` quotient) despite equal `K`.
- **F4 (proved by hand):** one-message count = distinct restricted truth-table rows; equals `K` for full-future queries and drops to 1 or 2 for parity or single-coordinate queries.

## Surprises

- Same partition (`{000,111}` cosets) for rules 90 and 102, but idempotent vs order-3 quotient: residual class count hides transition/clock cost.
- For rule 90, `y_t` is constant for `t ≥ 1` on the 3-ring; the entire future is a single 2-bit output value, not a time series. This is a finite-size artifact of the 3-ring (`M^2=M`), not a general rule-90 statement.
- No subset of 2 raw cells represents the rule-90 residual state; a grouped trace is required.
- Restricted tasks can need exponentially fewer messages than the number of residual classes; class count is a worst-case bound for separating queries only.

## Open questions

- **O1:** For `t>1`, `N=3t` scaled rules, does residual dimension stay `rank` of the observability stack, and is it `t` or `O(t)`? Hand computation on the 3-ring cannot extrapolate; needs `experiments/ring_atlas/` or a small GF(2) script.
- **O2:** Do distinct residual states under different cut partitions realize the central bet (multipartite dependence invisible to every cut)? For the 3-ring, all cuts of the 3-party grouping `(x_i,y_i)` should be checked for equal class counts with different joint structure.
- **O3:** Exact relation, if any, between residual partition of histories and partition-matroid/weak-log-rank-type invariants in `experiments/matroids/`; require shared definitions and a checkable map before any transfer.
- **O4:** Adaptive vs one-message communication on the 3-cell ring: can 2 rounds beat `log2 K_Q` for parity/single-coordinate queries? Solve small instances exactly before any general claim.
- **O5:** Free clock/layer transitions vs fixed lab frame for the rule-102 `C3` quotient: quantify bits saved if phase is free, and check consistency with the `experiments/transducer/` baseline convention.
- **O6:** Past vs future residual asymmetry (context separates observer access to past and future): on the 3-ring the left/right kernels coincide (`rank M = rank M^T`), so any asymmetry needs a larger ring or non-symmetric partition.

## Label summary

- Proved (by hand, exact GF(2) on the 3-cell ring): F1–F4, Sections 2–4 finite tables, Section 6 items 1, 2, 4, 5, 6.
- Constructed toy counterexample (not a ring rule): Section 6 item 3.
- Conjectural / to check: O1–O6 and all cross-lane links in Section 7.
- No numerical SVD or modular computations were performed in this lane.
