# Necessary Spacetime of Computation — Inaugural Foundational Framework (working synthesis)

*Working conceptual synthesis for dialectic stage 1. Conjectures and distinctions here are provisional and must be checked against the independent memos, exact laboratories, prior art, and adversarial audits in `notes/nstc_inaugural/`.*

## 1. What is being inverted?

We take as primary an observable operational behavior: the outcomes of declared interaction protocols with a system, including action availability, responses, event order/multiplicity when explicitly observed, and refusal/silence when observable. We seek the class of finite causal architectures that can realize it under explicit physical resources. There is no primitive global clock; an architecture consists of local operational units with local commitment/pass ordering and declared interactions. Time, locality, and geometry are derived only after specifying an architecture and an observer protocol.

Three layers must not be conflated:

1. **Behavioral layer:** observationally distinguishable response histories under a declared family of observer protocols.
2. **Causal-realization layer:** local operational states and transitions, event occurrence/commitment, partial-order dependencies, communication/synchronization resources, and exact local commitment order.
3. **Geometric-representation layer:** candidate distance, neighborhood, dimension, curvature or boundary structures *derived* from causal/informational requirements, or supplied only as an explicitly named specialization.

An inverse result at layer 1→2 has explanatory force only after layer 2→3 assumptions are declared; otherwise arbitrary geometries can be smuggled in.

## 2. Operational causal universe (COU): candidate core object

A finite **operational causal universe** can be represented by:

- a finite set of local components `C`;
- per component `c`, a finite local state set `S_c`, an initial state, and local *pass* or event transitions indexed by an alphabet of local actions/commitments;
- a causal dependency mechanism: each event has a finite set of prior events on which it is locally or communication-dependent; events that are not causally ordered are concurrent;
- a declared observation interface/protocol selecting which events, local observations, outcomes, message arrivals, silence or multiplicities an observer can access.

A **run** is a maximal down-set / history of causally consistent event occurrences; an observer sees only its protocol trace. Concurrency is real: two events with no causal path may occur in either order, and swapping them must not create factually different dependency structure. A supplied synchronous update rule, global tick, spatial lattice or fixed topology is a *specialization* obtained by adding explicit synchronization/placement assumptions, and must be declared as such.

Key derived notions to make precise (candidate definitions to compare across teams):

- **Causal order** `e < e'`; **local depth/proper time** as chain length or local pass count, not a global coordinate.
- **Direct influence/neighborhood** from communication or local sequential coupling; **signal distance** as short causal path carrying influence; **horizon** of an observer/event as events not reachable by any causal influence relation.
- **Causal architecture equivalence:** behavioral equivalence under a declared observer protocol family; architecture isomorphism; interchangeability classes; minimal and Pareto resource profiles.
- **Resource profile:** local state counts/bits, causal depth, concurrency width, communication events/bits/addresses, synchronization events, initialization/shared-memory assumptions, observer interaction cost.
- **Identifiability:** a causal/geometric property is identifiable under a protocol family iff it is constant on every pair of admissible realizations with the same observable behavior; otherwise exhibit an indistinguishable pair and characterize additional observations needed.

## 3. Working conjectures to test and potentially refute

These are not claimed theorems; they are inaugural hypotheses for independent proof/refutation teams.

- **C1 (Residual congruence / minimal realization) — scoped correction (post-review):** this holds in the classical sequential deterministic total-behavior frame; across component architectures it is false (see `approaches/inverse_realization.md` and the Bruschi–Pighizzini–Sabadini witness line). The general statement must be read as a scoped hypothesis, not a universal claim. Original wording follows: Under finite local operational descriptions with declared observation protocols, observational equivalence is a congruence and there is a canonical minimal deterministic causal realization up to initial-state-preserving isomorphism. Any additional hidden structure is either behaviorally redundant or forced by resource/realization constraints.
- **C2 (Emergent time without a clock):** Foundational behavior determines only a causal partial order plus local commitment counts. Any total-time ordering or simultaneity relation is observer/protocol relative unless additional synchronization assumptions are declared; concurrency-indistinguishable runs cannot support a clock-independent serial order.
- **C3 (Geometry needs locality hypotheses):** Without a declared locality/neighborhood/resource metric axiom, arbitrary metric/topological embeddings are possible; conversely, for families with explicitly bounded causal degree, finite local state and bounded communication, observed behavior can force lower bounds on causal depth, communication dimension, separator/growth parameters, or local-state counts. Which intrinsic dimension notion is recoverable depends on the admissible observation protocol.
- **C4 (Organization-information tradeoff):** Conditional correlations in realization fibers can substitute for local memory, communication, or causal depth; exact lossless reconstruction—requiring every realized residual fiber to equal the Cartesian product of its marginals—can force a quantitatively larger resource profile. The Round-34 correlation-elimination premium is a finite instance; a general resource-exchange characterization remains open.
- **C5 (Observation hierarchy/non-identifiability):** No single bounded observer protocol identifies all causal architecture properties in general. There are exact interchangeability families; characterize minimal additional observations (event causality, multiplicity, address labels, local clocks, controlled interventions) needed to resolve each ambiguity class.
- **C6 (Cellular automata after forgetting coordinates):** For small finite CA universes, restricted observers cannot distinguish all rule/geometry/update mechanisms; equivalence classes depend on what trajectory, local-patch, causal-order, or boundary information is retained. Reconstructing a spatial lattice or synchronous tick from behavior alone requires extra symmetry/regularity assumptions; asynchronous/reversible/nonlinear/universal examples must be tested separately.

## 4. Inaugural laboratory and formalization agenda

1. **Exact causal-observation enumeration:** finite causal operational systems; enumerate observable signatures under multiple protocol families; exact minimal realizations, equivalence classes, non-identifiability pairs.
2. **Blinded generator/observer experiments:** independent generator produces small universes under declared assumptions; restricted observer reconstructs invariants or reports ambiguity; exact success/confusion tables and added-observation requirements.
3. **Cellular-automata coordinate-forgetting experiments:** small exact rules/trajectories under restricted observations; identify reconstructed vs non-identifiable geometry/update structure; distinguish synchronous-tick specialization from causal event structure.
4. **Observer clock/horizon experiments:** local-pass/event partial orders; operational clocks, horizons, relative causal depth; exact observer-relative vs invariant quantities.
5. **Lean core:** formalize the residual/minimal-realization theorem for the chosen finite operational model, plus a no-global-clock/partial-order observation theorem and/or explicit non-identifiability witness; verify no vacuity, no forbidden axioms, and intended statement correspondence.
6. **Prior-art and adversarial review:** automata/residual theory, causal inference/contextuality, distributed synthesis/partial orders, tensor/algebra/entropy, CA/emergent spacetime analogies; independent critiques of hidden geometry/clock/observer assumptions and novelty claims.

## 5. What would count as genuine inaugural progress?

- Multiple genuinely different foundational definitions and at least one precise equivalence/translation between them.
- Exact finite examples showing what is and is not recoverable from behavior, including non-identifiability and/or counterexamples to natural conjectures.
- A Lean-checked foundational theorem or certified obstruction, not merely prose.
- Honest separation of established literature, rediscovery, new formulations, experimental evidence, and speculation.
- A living manuscript that states the strongest findings and their limits, plus explicit next-stage directions and failed/abandoned lanes.
