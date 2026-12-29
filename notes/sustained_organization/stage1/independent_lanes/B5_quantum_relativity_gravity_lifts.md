# B5 — Scoped lifts: causal order/relativity, operational quantum reconstruction, information-based gravity

**Status:** Stage 1 independent-lane memo. Scope: mathematical interfaces and required extra axioms only. No physical spacetime, Lorentzian geometry, quantum formalism, or Einstein equation is derived here or by the program's current finite objects.

**Labels:** `[lit-proved]` published theorem under stated assumptions; `[lit-conjecture]` stated conjecture/program assumption; `[interface]` exact statement of what must be added to connect a finite operational object to a physical one; `[control]` classical or non-quantum comparison; `[failure]` counterexample or failed analogy.

## 0. What is on the table (context.md + DIRECTION.md)

- Program objects: finite boundary transducers; multipartite dependence tensors over C (amplitudes) or GF(2) (Boolean dynamics); local invertible maps; flattening/border ranks and price inequalities; causal-state quotients with free clock/layer transitions; observer classes with persistent-bit cost `ceil(log2(max class count))`.
- These are finite cost and distinguishability invariants under specified free operations. They are not a metric, Lorentzian causal structure, stress-energy tensor, Hilbert-space representation, or entropy-area law.
- **Hard guardrail:** every paragraph below states *what additional structure a lift requires*, never that a lift has been achieved. DIRECTION.md explicitly forbids equating graph connectivity changes with physical curvature.
- Evidence discipline (`context.md`): exact rational, modular, or numerical SVD claims stay separated; no tuned calibration is a physical result.

## 1. Lift A — Causal order and relativistic causal structure

### 1.1 Scoped mathematical interface

- Shared primitive: a partial order / DAG / dependency relation on events or cells (program: rule dependency graph, causal-state transition graph quotiented; relativity: causal order `≼`).
- Relativistic causal order adds: (a) a set of events with an antisymmetric, transitive, locally finite partial order (causal-set kinematics, Surya 1903.11544 `[lit-proved]` as axioms); (b) order-preserving re-identification across descriptions (no privileged foliation); (c) a volume measure via counting only under Poisson sprinkling; (d) continuum manifoldlikeness — intervals are Alexandrov intervals of a Lorentzian manifold (Malament-type reconstruction `[lit-proved]` in the continuum, `[interface]` at finite scale).
- Program dependency graphs lack (a)–(d) unless added: rule edges are static, not event-level; quotient classes are not events; a finite DAG has no a priori volume element; no Lorentz group acts on it.
- The causal-state quotient is an *operational* equivalence; to speak of causal order it must be promoted to an event poset with an explicit interpolation/continuum limit. That promotion is an axiom, not a theorem.

### 1.2 Exact extra axioms needed (inventory, not assumed here)

1. Event-level primitive ontology: events as elements of a set `C` with order `≼`.
2. Causal-set axioms: locally finite partial order, no cycles.
3. Faithful embeddability / manifoldlikeness, or a continuum limit with Lorentzian metric signature.
4. Lorentz-invariant sprinkling/measure: `[lit-proved]` Bombelli–Henson–Sorkin (gr-qc/0605006) — no intrinsic finite-valency graph on a Poisson sprinkling respects Lorentz symmetry (obstruction theorem).
5. Intrinsic distance prescription: Rideout–Wallden (0810.1768) construct spacelike distance from discrete causal order `[lit-proved]` for their classes, `[interface]` for arbitrary posets.
6. Dimension extraction from order/interval scaling (Myrheim-type) — assumes the order came from a manifold.
7. Local Lorentzian geometry and Einstein dynamics require further thermodynamic/semiclassical input (§3).

### 1.3 Classical controls

- `[control]` Total order / global clock (synchronous CA: rules 90, 102, 170 on the ring): all events comparable; 1+0-D causal structure; shows temporal order alone gives no Lorentz symmetry.
- `[control]` Fixed spatial lattice with nearest-neighbor dependency and global time step: a genuine partial order after block encoding, but a preferred foliation and lattice frame; explicitly breaks boost invariance.
- `[control]` Acyclic circuit/DAG: causal order without manifoldlikeness.
- Survives generalisation: dependency order, bounded-propagation reachability, quotient-based observational equivalence. Does not survive: Lorentz boosts, invariant interval, dimension.

### 1.4 Counterexamples / failed analogies

- `[failure]` Graph/shortest-path distance is not proper time or interval. Longest-chain link counts on a discrete causal set are dominated by shortcuts and converge to proper time only after continuum/random-sprinkling averaging; naive DAG metrics are frame- and bundling-dependent.
- `[failure]` Poset/transitive reduction erases dynamical information: the same Hasse diagram can arise from sequential or concurrent processes with different causal-state quotients; quotient cost is not in the poset.
- `[failure]` Nearest-neighbor CA with a fixed time slice has a preferred frame; imposing boost covariance after the fact forces nonlocal/finer-than-light updates, so the lattice is not a Lorentz-invariant substrate.
- `[failure]` BHS obstruction kills literal finite-degree regular lattices as Lorentz-covariant discrete spacetimes without an added scale/foliation.
- `[interface]` Quantum CA / free QFT (D'Ariano–Perinotti 1608.02004): unitarity, homogeneity, locality, isotropy on a *presupplied* quantum system yield relativistic free-field dispersion; they presuppose the quantum arena and do not derive causal order from operational requirements.
- `[interface]` Influence theory (Knuth–Bahreyni 1209.0881; Knuth–Walsh 1803.09618): events relative to observer chains yield relativistic interval structure under coordination and valuation assumptions; those assumptions are the extra axioms.

## 2. Lift B — Operational reconstruction of quantum theory

### 2.1 Scoped mathematical interface

- Shared primitives: systems, preparations/states, measurements/effects, transformations, sequential and parallel composition, tests, distinguishability. Reconstruction asks which axioms make the resulting GPT equal complex quantum theory.
- Program-side, tensor amplitudes over C are one representation convention; the calibration also runs GF(2) Boolean dynamics and classical probability profiles. Complex amplitudes are currently an input (`context.md`), not an output of organizational requirements.
- Interfaces with the program: distinguishability under limited access (observability lane), composition/substitution (composition lane), fixed vs non-fixed causal order (Hardy gr-qc/0608043 `[interface]`), bipartite resource constraints (information causality).

### 2.2 Exact extra axioms in the main reconstructions

- Chiribella–D'Ariano–Perinotti (1011.6451) six postulates: causality; perfect distinguishability; ideal compression; atomicity of composition; purification; pure sharp effects. `[lit-proved]` within their operational framework these characterize quantum theory. Purification is the distinguishing principle; classical probability fails it.
- Masanes–Müller alternative axioms: bounded capacity of systems; spectral decomposition of states; transitive reversible transformations on pure states; continuous local composition; local tomography (variant). `[lit-proved]` under their assumptions; continuity/dimensionality inputs are not organizational axioms.
- Hardy (gr-qc/0608043): operational compression without fixed background time (probabilistic theories with non-fixed causal structure). `[interface]` — a framework showing the cost of dropping fixed order, not a derivation of quantum theory or gravity.
- Pawłowski et al. (0905.2292): information causality is a resource inequality; `[lit-proved]` it excludes PR-box correlations in the bipartite information-reversal game. `[interface]` It does not by itself single out the full quantum set; source-audit lane should verify which post-quantum GPTs satisfy it.
- No-fixed-causal-order route: process matrices / quantum switch add indefinite causal order as a new primitive; the program's free clock/layer transitions are an analogous free operation but do not constitute indefinite causality (`[interface]`).

### 2.3 Classical controls and non-quantum alternatives

- `[control]` Classical probability simplex: satisfies causality; purification fails (`[lit-proved]`).
- `[control]` Real / quaternionic quantum theory: local tomography plus purification/continuous-reversible-transformation-type axioms discriminate complex (Hardy-type axiomatizations `[lit-proved]` conditionally).
- `[control]` Boxworld / PR box: no-signaling but violates information causality; post-quantum control showing no-signaling is insufficient.
- `[control]` Deterministic GF(2) ring rules (90/102/170): purely classical controls for dependency and quotient metrics; cannot instantiate superposition or purification.
- `[control]` GPTs with higher-order interference beyond quantum: operational consistency does not exclude them without further axioms.

### 2.4 Counterexamples / failed analogies

- `[failure]` "Composition + interventions alone gives quantum theory" is false: composition and causality admit classical and boxworld GPTs; purification is a genuinely extra postulate.
- `[failure]` "No-signaling + bounded information gives quantum": false for known post-quantum no-signaling GPTs; resource principles bound particular correlation sets, not the whole formalism.
- `[failure]` "Unitary reversible dynamics on a finite lattice reproduces relativistic QFT": QCA results assume homogeneity/isotropy/locality/quantum system; without them a lattice breaks Lorentz and discrete QCA dispersion deviates at lattice scale.
- `[failure]` "Purity/linear structure follows from operational composition": no — classical composition also has pure states; sharpness/purification is needed to exclude classical.
- `[interface]` Continuity/dimensionality: many finite GPTs satisfy finite operational postulates; selecting complex Hilbert structure requires continuity or tomographic-locality-type axioms not reducible to pure organizational primitives.

## 3. Lift C — Information-based gravity

### 3.1 Scoped mathematical interface

- Gravity derivations take: (a) spacetime causal structure with local Rindler horizons; (b) an entropy functional of regions (usually area law `S = ηA` or entanglement entropy); (c) a temperature (Unruh `T = ϰ/2π` or entanglement-equilibrium variation); (d) Clausius/first law `δQ = T dS`; (e) conservation `∇^a T_ab = 0`; (f) semiclassical matter QFT.
- Output: Einstein equation `G_ab + Λ g_ab = 8πG T_ab` as an equation of state — `[lit-proved]` Jacobson (gr-qc/9504004) in the local Rindler/equilibrium approximation; `[lit-proved]` Jacobson (1505.04753) under entanglement-equilibrium assumptions for small causal diamonds in a QFT vacuum (with higher-curvature caveats).
- Program-side, finite-region transducers, causal-state quotients, and communication-cost functionals are information-theoretic quantities; they could at most play the role of entropy functional (b), and currently have no area law, no Unruh temperature, no stress-energy tensor.

### 3.2 Exact extra axioms

1. Continuum Lorentzian metric (or manifoldlikeness limit) with local Rindler horizons — not supplied by any finite graph/poset.
2. Entropy-area proportionality `S = ηA` (or a specified entanglement entropy functional), plus species/UV cutoff for `η`; the area law is an input.
3. Local equilibrium in a specified state (e.g., vacuum) so `δQ = T dS` holds without non-equilibrium shear/viscosity terms; `[interface]` Eling–Guedens–Jacobson (2006) show non-equilibrium corrections appear beyond leading order.
4. Unruh temperature / equivalence principle (universal coupling, local Lorentz).
5. Semiclassical Einstein relation, energy positivity, and a definition of local energy flux `T_ab`.
6. Causal-set version (Benincasa–Dowker 1001.2725): Poisson sprinkling with a nonlocality scale and a discrete d'Alembertian; the Einstein–Hilbert action density converges under sprinkling/continuum limit `[lit-proved]` in their stated sense; generic posets do not.
7. Holographic/entanglement routes (Ryu–Takayanagi, Bousso bound): AdS/CFT or large-N, conformal boundary, quantum extremal-surface machinery — far stronger `[interface]`; the Bousso bound remains partly conjectural `[lit-conjecture]`.

### 3.3 Classical controls

- `[control]` Continuum/hydrostatic equations of state: entropy and energy balance give an equation of state once a geometric arena is supplied; they do not produce the arena.
- `[control]` Classical black-hole thermodynamics (Bekenstein–Hawking): area entropy is an input relation, not obtained from an arbitrary network's information cost.
- `[control]` Flat-space small causal diamond: Jacobson's 2015 setup is flat-space QFT vacuum entanglement equilibrium; curved dynamics still needs the Einstein relation added.
- `[control]` Finite graph/CA: no horizon entropy; changing graph connectivity alters combinatorial distances and possibly information cost, but this is NOT curvature.

### 3.4 Counterexamples / failed analogies

- `[failure]` "Graph connectivity change = curvature": rejected by DIRECTION.md; curvature needs metric, connection, and stress-energy response, none present in the program's finite invariants.
- `[failure]` Entropic/Verlinde-type emergent gravity: derives Newton/Einstein-like relations only after postulating a holographic screen, equipartition/temperature, and entropy-area; circular unless area law and screen ontology pre-exist; `[lit-conjecture/failure as derivation]` does not yield full general relativity or pass all empirical limits.
- `[failure]` "Area law follows from information conservation": residual-bit cost `ceil(log2(max class count))` on an internal quotient is an entanglement-like measure of a finite system, not a geometric boundary area; no holographic scaling is forced by program definitions.
- `[interface]` Generic poset: the Benincasa–Dowker d'Alembertian equals the continuum one only if the order arises from a Poisson sprinkling of a manifold; otherwise the Einstein–Hilbert sum approximates no action.
- `[failure]` "Random graph/Quantum Graphity dynamics gives geometry from persistence": quantum graphity (0801.0861) chooses a graph Hamiltonian by hand; emergent locality is regime-dependent, not derived from persistence/generativity.

## 4. Cross-interface structural comparison

- Common shape: finite operational structure (order, system composition, information functional) plus an explicit *scaling/continuum* or *symmetry* axiom yields a physics-like description. In every case the physical ingredient enters as an extra axiom; no current theorem derives it from organizational persistence alone.
- Shared notion with the program: observer equivalence under admissible access (observability lane; Hardy's operational compression; causal-set reconstruction up to order-isomorphism). Free clock/layer transitions resemble quotienting schedules, and worst-case persistent bit cost resembles internal memory entropy — but neither is von Neumann entropy of a field nor horizon entropy.
- Transferable without physical lift: (i) lower bounds on distinction preservation under replacement/repair, valid without spacetime or Hilbert space (DIRECTION.md cutting direction 5); (ii) quotient-cost bounds for observer access, meaningful classically.
- Transfer fails: any claim about metric, boost invariance, stress-energy, or necessity of complex amplitudes requires adding one of the extra axioms above, which are independent of sustained-organization constraints as currently formalized.

## 5. Link to DIRECTION.md bibliography

| Source | Interface | Load-bearing extra axioms | What it does *not* give |
|---|---|---|---|
| Chiribella–D'Ariano–Perinotti 1011.6451 | Quantum reconstruction | causality, perfect distinguishability, ideal compression, atomicity, purification, pure sharp effects | organizational derivation; spacetime; postulates are inputs |
| D'Ariano 1012.2597; D'Ariano–Perinotti 1608.02004 | Quantum CA/QFT | quantum systems, unitarity, homogeneity, locality, isotropy | does not derive quantum arena or causal order |
| Knuth–Bahreyni 1209.0881; Knuth–Walsh 1803.09618 | Causal order/relativity | observer chains, coordination, valuation assumptions | Lorentzian geometry from finite dependency alone |
| Müller–Masanes 1206.0630 | Quantum + dimension | spatial directions, reversible interactions, continuous/local composition | premise not derived from persistence |
| Hardy gr-qc/0608043 | Non-fixed causal structure | operational compression, no fixed background time | derivation of quantum theory or gravity |
| Pawłowski et al. 0905.2292 | Quantum reconstruction / resource | information causality bound | full quantum formalism uniquely |
| LeMaitre–Perche 2611.03596 | Spacetime emergence | supplied 1+1 Minkowski, coordinates without metric, external analysis | derived geometry (supplied testbed) |
| Wolfram Institute | Computational foundations | rewriting systems, bounded observers | physical spacetime |
| Linial; Thompson; Yamashita–Kameda; Krebs–Verbitsky | Distributed/computational limits | explicit computational models | physical lift; resource theorems only |
| Surya 1903.11544; Rideout–Wallden 0810.1768; Bombelli–Henson–Sorkin gr-qc/0605006 | Causal sets/relativity | locally finite poset, sprinkling, manifoldlikeness, finite-valency obstruction | dynamics from order alone |
| Konopka–Markopoulou–Severini 0801.0861 | Dynamical graphs | chosen graph Hamiltonian, regime assumptions | geometry from persistence |
| Jacobson gr-qc/9504004, 1505.04753; Benincasa–Dowker 1001.2725 | Information-based gravity | area/entropy law, equilibrium, Unruh T, semiclassical QFT, Poisson sprinkling | universal application to arbitrary information functionals |
| Rupe–Crutchfield 1801.00515; Krakauer et al. 1412.2447 | Behavior/individuality | epistemic/statistical local causal states | physical geometry |
| Smolin hep-th/0407213, hep-th/0612185 | Selection cosmology | reproduction/variation/retention mechanism | viability/generativity lift |

## 6. Findings

1. `F1 [lit-proved/interface]` All three lifts are conditional derivations: each takes an operational primitive plus explicit scaling/symmetry/thermodynamic axioms. None derives its physical target from composition/organization alone.
2. `F2 [interface]` Program invariants (dependency DAG, tensor rank/price, quotient bit cost) match the pre-axiom syntax but not the semantics of: event poset + manifold limit (relativity); purification + continuity/local tomography (quantum); area entropy + equilibrium + metric (gravity).
3. `F3 [lit-proved]` BHS obstruction: no finite-valency intrinsic graph in a Poisson sprinkling is Lorentz-invariant; any lattice/CA/transducer Lorentz claim needs an added scale/foliation or abandons literal graph ontology.
4. `F4 [lit-proved]` Information causality excludes PR-box correlations but is not a full reconstruction; purification-type postulates remain necessary, and classical/box-world controls fail them.
5. `F5 [failure]` Graph connectivity changes, residual-bit counts, and class counts are not curvature, horizon entropy, or stress-energy; equating them is a category error unless the missing axioms are explicitly postulated.

## 7. Surprises

- `S1` The cleanest shared interface is not geometry but **quotients by an observer's admissible operations**: causal-state quotients, operational compression (Hardy), observer-relative influence (Knuth) all reduce to equivalence under partial access.
- `S2` Purification is the most organization-like extra axiom (irreversibility/composition), yet still does not force complex amplitudes or continuity; the reconstruction gap is wider than usually presented.
- `S3` In gravity the equilibrium assumption does the heavy lifting: Jacobson's results are equations of state under Rindler/entanglement equilibrium, not dynamical derivations and not non-equilibrium. DIRECTION.md's "geometry adapting to local activity" would need an explicit non-equilibrium analogue that standard derivations exclude.
- `S4` The BHS obstruction is a sharp guardrail for any future emergent-Lorentz claim from CA or transducer worlds.

## 8. Open questions

- `O1` Can worst-case persistent-bit cost of a causal-state quotient be characterized as an entropy-like functional satisfying a first law under layer transitions without importing a metric? For which exact transition classes? Compare with, do not equate to, entanglement entropy.
- `O2` Is there a finite axiomatic class of observer operations (fixed access, free layer changes) whose causal quotient recovers a unique event partial order, and what extra condition makes it locally finite/manifoldlike?
- `O3` Lift A positive target: can a transducer family produce an order admitting an intrinsic spacelike distance (Rideout–Wallden conditions) and Myrheim-type dimension scaling? Deliverable is exact conditions, not a Lorentz claim.
- `O4` Lift B: which limited-access/no-signaling-like propagation constraint on transducers yields an information-causality-type resource inequality, and does the GF(2) ring atlas give a classical control showing the bound is not automatic?
- `O5` Lift C: can an area-like scaling law be tested as an *extra postulate* on transducer-boundary information functionals, with a counterexample class of graphs/transducers where it fails? Classical and CA controls mandatory.
- `O6` Minimal extra-axiom set forcing complex (not real) amplitudes from composition + limited access, and exactly where continuity/local tomography enters (cross-check with source audit lane).

**Guardrail restated:** F1, F5 and the axiom inventories forbid presenting anything in this memo as a derived physical spacetime, quantum gravity, or Lorentzian geometry. This memo records interfaces and their costs only.
