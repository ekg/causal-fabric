# C1 — Adversarial vacuity and counterexamples for persistence / generativity / necessity

Independent lane, Stage 1. Scope: adversarial audit only; no repository scan, no code changes; this file is the sole output.
Evidence labels used below: **proved by construction** (explicit finite system / exact GF(2) calculation), **conjectural** (not yet formalized), **needs-decision** (depends on an unapproved convention).

## 0. Target definitions under attack

`context.md` does not state clause-level definitions of the three terms. To make the attack testable I use the natural first-pass candidates implied by the brief; these are attack targets, not attributed proposals. Any eventual definition must survive CF1–CF8 and FT1–FT10.

Let a finite spacetime region be a transducer `T: I -> O` with a declared port grouping (for the three-cell ring, parties A/B/C group `(x_i, y_i)`, local dimension 4), a declared free-operation class, and a declared observer interface. Let `f` be a candidate feature/subsystem, and let `q: O -> Y` be an independent task observable with baseline `T_0` (same free operations, `f` removed or replaced).

- **D_P (persistence, naive):** `P_f(T) = 1` iff `f` is reproduced/retained over a window `W` under `T`, e.g. `I(f_t ; f_{t+Δ})` or retained rank above threshold for all `t in W`.
- **D_G (generativity, naive):** `G_f(T) = 1` iff the future repertoire of `T` exceeds a reference, e.g. entropy of reachable future states or number of distinctions increases relative to `T_0`.
- **D_N (necessity, naive):** `N_f(T) = 1` iff removing/perturbing `f` changes `q`, above threshold; or `T` without `f` no longer contains `f`.

These are deliberately naive. The attacks below are definition-agnostic where possible: any replacement definition should be checked for the same routes.

## 1. Degeneracy routes

- **V1 trivial witness:** scoring a constant feature, whole-state copy, or duplicate port.
- **V2 tautology:** defining the quantity so that it is true by construction (e.g. `N` tests "is `f` absent after removing `f`"; `G` tests "does any future differ").
- **V3 hidden clock/lattice:** fixed time step `Δ`, fixed spatial frame, or period aliasing makes motion look like memory.
- **V4 single-scalar gaming:** one score `S = αP + βG + γN` (or a sum of mutual informations) is maximized by noise, constants, or retained bits.
- **V5 centralization/serialization:** a hub holding all state, or a serial wire, inflates all three without distributed structure.
- **V6 observation-interface artifact:** port bundling, separate vs joint past/future access, delay, coarse-graining, or entropy-vs-tensor evidence creates the effect.
- **V7 frame/gauge:** free output translations/reflections or local invertible maps change the label without a declared cost.
- **V8 boundary degeneration:** disconnected product systems, identity channels, or no-input oscillators satisfy the definitions while having no operational use.

## 2. Counterexample families CF1–CF8

### CF1 — Trivial-witness persistence and generativity
**Construction.** Three-cell ring with constant feature `f = 0` at every time, and separately the feature "entire joint state". Under a "probability of unchanged value" reading of D_P, `f=0` has persistence 1; under a "whole-state copy" reading, every deterministic closed system is persistent. For D_G, inject an independent fair coin or an external clock; reachable-future entropy increases without any interaction with the region.
**Why it fools.** D_P and D_G have no non-triviality/ownership condition (feature must carry information, and that information must be produced or sustained by the region).
**Required repair.** Exclude constant, duplicated, and externally resampled witnesses; report trivial witnesses separately, never as positive evidence.

### CF2 — Tautological necessity and generativity
**Construction.** Define `N_f` by removing `f` from the output and observing that `f` is gone; define `G_f` by "some future state differs from the present"; define `P_f` as stationarity of the full joint distribution. Then every autonomous system satisfies `P+`; any non-fixed-point satisfies `G+`; every output coordinate satisfies `N+`.
**Why it fools.** The predicates are restatements of their own evaluation procedure, not independent operational claims.
**Required repair.** `N_f` must reference an external task `q` and a fixed baseline `T_0`; `G_f` must be bounded by a non-generative reference (identity/shift/noise) and must not count a clock. Label any definition that collapses to a tautology as refuted.

### CF3 — Hidden clock/lattice and period aliasing (exact GF(2) facts)
**Construction.** Three-cell ring, rules from `context.md`: Rule 90 `y_i = x_{i-1} XOR x_{i+1}`, Rule 102 `y_i = x_i XOR x_{i+1}`, Rule 170 `y_i = x_{i+1}`. Let `M` be the update matrix over GF(2).
- Rule 90 on the three-ring has `M = [[0,1,1],[1,0,1],[1,1,0]]` and `M^2 = M` (proved: `M` projects onto the even-parity subspace and is the identity there). Every initial state is a fixed point after one step.
- Rule 170 has `M = S`, `S^3 = I`; a single `1` orbits with period 3, so a fixed site sees a period-3 signal and a co-moving frame sees a constant pattern.
- Rule 102 has `M = I + S`; `M` kills constants and maps everything to even parity; on the 2-dimensional even-parity image, `M^3 = I` (period 3).
**Why it fools.** A D_P evaluated only at `t >= 1` crowns Rule 90 as maximally persistent while hiding one-shot parity erasure; sampling Rule 170/102 with period 3 turns motion into apparent memory; a lab-frame vs moving-frame choice flips persistence. Scaled tests `t = 2^k` alias against period 3 (`2^k mod 3` alternates 2,1).
**Required repair.** Specify frame, sampling clock, window start, and time-quotient; report fixed-lab, best-moving, and worst frames; treat clock/period as explicit cost or gauge, never as memory.

### CF4 — Single-scalar gaming and baseline dominance
**Construction.** Take two designs with equal scalar `S`: (a) an identity wire plus a disconnected persistent bit, and (b) a distributed 3-way XOR dependence. Or add an independent constant block (inflates persistence counts) or a noise source (inflates generativity); or simply retain all `w` bits (inflates necessity/cost). The context baselines already bound the legitimate targets: exact minimal contiguous MPO bond dimensions for a fixed open-chain ordering are flattening ranks; the exact causal-state quotient with free clock/layer transitions has worst-case persistent bit cost `ceil(log2(max class count))`, to be compared with retaining all `w` bits, linear observability rank, ordinary time-cut rank, and query caching.
**Why it fools.** Any thresholded scalar can be moved by a disconnected or trivial component; a scalar that is algebraically determined by a flattening rank or a baseline cannot be an independent predictor.
**Required repair.** Report a profile, not one scalar; require pairwise counterexample pairs with equal `S` and different optimal task cost; stop benchmarking an invariant once it is proved algebraically determined by a baseline.

### CF5 — Centralization and serialization
**Construction.** `w`-bit shift register realized as (i) `w` parallel wires, (ii) one serial wire with a clock and `w` time slots, (iii) one centralized hub holding all state feeding pass-through peripherals. All have the same information dependence. If `P/G/N` are computed on the whole region or on "any port", the hub makes persistence and necessity look high; if computed per port, the distributed version looks weaker even though no communication or structural advantage exists. A central scheduler can also make every peripheral port appear necessary.
**Why it fools.** No port-partition price, no wiring/clock cost, and no distinction between storage location and distributed coupling.
**Required repair.** Require invariance under serialization up to explicitly priced clock/time, and under moving storage up to explicitly priced wiring; a hub does not create sustained organization merely by holding state. Compare with grouped traces charged once per `context.md`.

### CF6 — Observation-interface and bundling artifacts
**Construction.** Party grouping `(x_i, y_i)` local dimension 4 vs separate past/future ports; joint vs separate observer access; sampling delay equal to one shift (Rule 170); coarse time bins turning period 3 into period 1. Parity/XOR of two independent bits has zero marginal mutual information with either input and one bit jointly: a marginal observer reports no structure, a joint observer reports maximal structure. Separately, classical probability/entropy profiles can mimic support-level correlations without the corresponding tensor amplitudes; entropy evidence cannot be promoted to a tensor-rank claim without a bridge proof.
**Why it fools.** The "effect" lives in the interface or in the wrong evidence regime, not in the region.
**Required repair.** Fix port grouping and observer access in every claim; enumerate all cuts; state whether grouped traces are charged once; keep static tensor conversion, nearest-neighbor causal realization, separate past/future access, and classical-vs-tensor evidence strictly separate (`context.md` allowed-operation separation).

### CF7 — Frame/gauge and free output translation
**Construction.** Rule 170 on the three-ring: in the fixed lab frame a `1` moves; in a co-moving frame the pattern is constant. If output translations are free of cost, a moving pattern can be relabeled into a persistent one at zero cost; if charged under a nearest-neighbor causal model, the same translation has an explicit wiring cost. Local invertible transformations on parties also change support/sparsity while preserving flattening ranks.
**Why it fools.** A definition based on fixed coordinates, support, or sparsity is gauge-dependent; an unquantified frame makes "persistence" ill-defined.
**Required repair.** State the free-operation class for every claim; compute fixed lab, best moving, and worst frame; compare static local-conversion cost (output translation zero) against charged nearest-neighbor wiring; do not assign a price from a wire picture without the model.

### CF8 — Boundary degeneration: identity, oscillator, disconnected product
**Construction.** Four sentinels: (a) identity wire `y = x` (maximal necessity for reproducing output, zero generativity, no genuinely dynamic persistence); (b) constant output `y = 0` (persistence trivial, generativity zero, necessity zero); (c) autonomous Rule 170 oscillator with no task-relevant input (generative repertoire appears positive, operational necessity for prediction/control is zero); (d) disconnected product of two independent blocks (no cross-block dependence, yet each block may have high internal `P` and `G`). Also note that free output translation can identify (a) with a shift within the declared quotient, so the archetypes must be compared under the same convention.
**Why it fools.** Each concept can be satisfied by a degenerate archetype; if two distinct archetypes share all three labels, the triple is vacuous.
**Required repair.** Publish the archetype-by-label separation matrix; require `N` relative to an external task, `G` relative to a non-generative reference, `P` after excluding constants and whole-state copies; forbid reporting internal activity as use.

## 3. Falsification tests FT1–FT10

Each test must state the convention (task, ports, frame, free operations, evidence type) before running. A single failed test refutes the corresponding universal definition claim; a fit at small size does not establish an exponent.

- **FT1 (CF1) trivial-witness exclusion.** Evaluate on the three-cell ring with `f = 0`, a duplicated port, and whole-state-as-feature. Pass iff all are excluded from positive evidence or explicitly reported false/trivial. Fail iff any yields a positive score.
- **FT2 (CF2/CF8) archetype separation.** Run the four sentinels in CF8 plus one-shot Rule 90. Pass iff the `(P,G,N)` signature matrix distinguishes identity, constant, autonomous oscillator, disconnected product, and parity-projection rule. Fail iff two archetypes have identical rows, or Rule 90 is labeled persistent without noting `M^2 = M`.
- **FT3 (CF3/CF7) clock, lattice, and frame invariance.** Run Rules 90/102/170 on the three-ring under fixed lab frame, co-moving translation, reflection, sampling period 1 vs 3, and `t = 2^k` start. Pass iff the label is invariant under declared gauges or the change is explicitly priced. Fail iff persistence/generativity/necessity changes from frame or sampling alone without accounting.
- **FT4 (CF6) port-bundling and cut test.** Compare `(x_i,y_i)` parties of local dimension 4 against separate past/future ports; enumerate all cuts. Pass iff multipartite claims are not identical to a single-cut flattening rank and do not flip under regrouping; grouped traces are charged once. Fail iff the invariant is cut-trivial or regrouping alone creates the claim.
- **FT5 (CF4) exact baseline dominance.** For a fixed open-chain ordering compute exact minimal contiguous MPO bond dimensions / flattening ranks; for causal-state tasks compare with `ceil(log2(max class count))`, all-`w`-bit retention, linear observability rank, time-cut rank, and query caching. Pass iff the candidate beats or complements the baseline on the same task. Fail iff it is algebraically determined by a baseline or never beats it.
- **FT6 (CF4/CF6) message-count bridge.** On a small Alice/Bob one-message apex-prediction instance, compute the exact message count as the number of distinct truth-table rows. Pass iff any tensor-derived bridge implies at least that many messages and all causal assumptions are explicit. Fail iff the bridge implies fewer messages or hides a causal assumption.
- **FT7 (CF4) scalar-gaming perturbation.** Construct pairs with equal scalar `S` but different optimal task cost (identity wire + dummy persistent bit vs distributed XOR; add/remove a disconnected constant block). Pass iff the definition rejects scalar equivalence and is not monotone under adding a disconnected constant block. Fail iff `S` ranks a known-bad ordering as better or cannot separate the pair.
- **FT8 (CF5) centralization/serialization.** Compare `w` parallel wires vs one serial wire with clock vs one `w`-bit hub. Pass iff informational dependence gives the same intrinsic labels up to explicitly priced time/wiring. Fail iff centralization or serialization increases `P/G/N` for free.
- **FT9 (CF6) observer-interface sweep.** Vary joint vs separate past/future access, sampling delay, coarse-graining, grouped-trace charging, and classical-entropy vs tensor-amplitude evidence. Pass iff observer-dependent effects are labeled interface artifacts or priced, and cross-regime claims carry a bridge proof. Fail iff an intrinsic claim flips under interface change alone or entropy-profile evidence is promoted to tensor rank.
- **FT10 (CF3/CF4) scaling and certificate discipline.** At `t = 2^k`, `N = 3t`, require exact integer rational or modular rank evidence (modular lower-bounds rational rank), or numerical SVD with a tolerance sweep, and normalize graph tensors by `2^(-N/2)` only for entropies. Label every claim proved / independently reproduced / numerically supported / conjectural / refuted. Pass iff the certificate is explicit and frame/block alignment is reported. Fail iff an exponent is claimed from small-size fit, a counterexample is suppressed, normalization is misapplied, or "complexity" is ranked by a vague scalar.

## 4. Findings

1. **Proved by construction.** Rule 90 on the three-cell ring is idempotent (`M^2 = M`); Rule 170 has period 3 (`S^3 = I`); Rule 102 kills constants and has period 3 on its 2-dimensional even-parity image (`M^3 = I` there). These exact facts already generate false positives for naive persistence/generativity.
2. **Vacuity is easy.** Every naive definition in Section 0 has a trivial witness (CF1), a tautology reading (CF2), or a degenerate archetype (CF8). None is admissible as stated.
3. **No single scalar.** A scalar score is gameable by a disconnected constant block or a noise seed, and cannot encode the three distinct concepts; the context's flatness-rank and causal-state baselines already dominate any scalar that is algebraically determined by them.
4. **Interface and frame are not optional.** Port bundling, separate/joint past-future access, sampling clock, and free vs charged output translation can each create or erase the label. Claims must fix these or price them.
5. **Centralization is an unblocked exploit.** Moving storage to one hub or serializing a bus can raise persistence/necessity without adding distributed structure; no candidate definition currently blocks this route (needs-decision on the coupling price).

## 5. Surprises

- Rule 90 — the nontrivial local XOR rule — is maximally "persistent" after one step on the ring of three cells because it is a projection, not a memory. A naive persistence metric can crown the most memoryless nontrivial rule.
- Rule 170's motion on a period-3 ring can be removed by a co-moving frame at zero cost when output translations are free; the first open target (an extensive gap surviving frame optimization) is therefore directly exposed to a frame artifact unless both zero-cost and charged-wiring conventions are reported.
- Generativity is maximized by an autonomous oscillator that has zero operational necessity for prediction; "more future variety" is not "use".
- The `t = 2^k` scaling protocol can alias with the period-3 clock (`2^k mod 3` alternates), so block alignment is a live confound, not a formality.

## 6. Open questions

1. Where are the exact proposed clauses for persistence, generativity, and necessity? Only `context.md` was supplied and no scan was permitted; this lane attacks the natural candidates in Section 0. Parent should map CF1–CF8/FT1–FT10 to the actual clauses.
2. What is the approved coupling price for centralization/serialization (CF5) and frame translation (CF7)? Both are currently needs-decision.
3. Is necessity `N` always defined relative to an external task `q`, and which task is used for the first open target? Without this, CF2 cannot be closed.
4. Can one prove a no-go: any invariant determined by cut flattening ranks or entropy profiles is fooled by CF4/CF6/CF8? Conjectural; needs formalization.
5. Must the three concepts be invariant under all local invertible party transformations, or only under the declared static free operations? Physical causal claims need separate pricing under `context.md` allowed-operation separation.
6. How should the scaled protocol avoid period-3 aliasing and block-alignment artifacts while keeping exact/modular certificates practical?
