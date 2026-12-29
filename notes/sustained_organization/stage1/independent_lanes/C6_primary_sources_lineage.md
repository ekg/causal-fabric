# C6 — Primary sources and lineage review plan

Stage 1 independent lane, source-by-source audit plan for `DIRECTION.md`.
Status: **plan and verification-debt ledger only**. No web tool is available in this lane, so every bibliographic identifier, theorem statement, assumption list, and scope judgment below is a *pending check* against the primary source. Do not promote a row to "verified" without recording source version, access date, and a page/section/equation locator.

## Review protocol

1. For each source, separate: (a) operational or mathematical premises; (b) central result; (c) model class and hidden assumptions; (d) known counterexamples or restricted regimes; (e) what can and cannot transfer to the sustained-organization question.
2. Treat abstract/introduction claims as secondary until checked against definitions and theorem statements. Exact theorem numbers, inequality forms, and model conventions are deliberately omitted where unverified.
3. Record a claim only if it bears on necessity, realization, distinguishability, persistence, or the scope of a cost model. Otherwise record it as context.
4. For every row mark `debt` or `verified`. Cross-check any source used to justify a lower bound or collapse against the project's required evidence labels.
5. Do not infer a universal claim from one reconstruction, one lattice model, or one asymptotic regime.

## Source-by-source plan

### S01 — Chiribella, D'Ariano, Perinotti (1011.6451) [debt]
- **Locators to verify:** arXiv version and journal version; exact postulate count and wording; purification statement.
- **Claims to verify:** six informational postulates; which operational primitives are assumed (states, effects, composition, tests); whether purification is an independent postulate and what it excludes; how classical and quantum theories are separated inside the framework; finite-dimensional or general local-dimension assumptions.
- **Scope cautions:** a reconstruction identifies sufficient axioms for the quantum formalism within a chosen compositional framework; it does not show those axioms are necessary from sustained organization, nor that only quantum mechanics satisfies them.
- **Program link:** candidate source for whether composition, intervention, reversibility, and limited access could replace reconstruction postulates.

### S02 — D'Ariano (1012.2597), D'Ariano–Perinotti QCA (1608.02004), local measurement QCA (2610.26587) [debt]
- **Locators to verify:** author spelling variants, all three identifiers, and whether the third work and its year are correct.
- **Claims to verify:** exact role of unitarity, homogeneity, locality, isotropy; definition of the QCA model; derivation of free QFT/relativistic dispersion and continuum limit; whether a preferred lattice or clock is retained; local measurement claims and assumptions.
- **Scope cautions:** lattice QCA is a computational precedent, not a proof that spacetime is a QCA; free-field reconstruction assumes substantial structure and a continuum/scaling regime; check whether Lorentz covariance is emergent or imposed.
- **Program link:** closest precedent for deriving effective relativistic kinematics from causal/computational primitives; audit circularity for no-global-clock proposals.

### S03 — Knuth–Bahreyni (1209.0881), Knuth–Walsh (1803.09618) [debt]
- **Locators to verify:** both titles, author order, and exact influence-theory definitions.
- **Claims to verify:** observer chains and event posets; how influence is quantified; coordination and valuation assumptions; whether relativistic interval structure is derived or reconstructed from a chosen chain geometry; stochastic versus deterministic formulation.
- **Scope cautions:** relativistic interval may be encoded by assumptions about observer chains and valuations; do not read this as deriving Lorentzian geometry solely from causal dependence. Check whether post-quantum or classical controls are discussed.
- **Program link:** observer-relative causal order and whether invariant interval structure can be recovered from relationally defined events.

### S04 — Müller–Masanes (1206.0630) [debt]
- **Locators to verify:** title, author accents/order, and journal version.
- **Claims to verify:** premises linking spatial directions to reversible interactions; role of homogeneity, isotropy, transitivity, continuity, local state space, and information capacity; exact derivation of three spatial dimensions and the qubit; finite versus continuous-dimensional assumptions.
- **Scope cautions:** result applies inside a specific operational setting with strong symmetry/reversibility premises; finite discrete worlds may lack the transitivity or local group structure used. It identifies a connection, not a necessary condition on computational worlds.
- **Program link:** test which premises could be replaced by sustained-interaction requirements and which require extra geometry.

### S05 — Hardy (gr-qc/0608043) [debt]
- **Locators to verify:** exact title and “operational compression” terminology.
- **Claims to verify:** definition of probabilistic theory without fixed background time; how causal structure is compressed operationally; whether compression maps causal networks to circuits, matrices, or a generalized formalism; constraints on interventions and probabilities.
- **Scope cautions:** framework generality is not a dynamical theory; check whether a fixed ordering, global time, or background spacetime is smuggled into the operational description. Distinguish representing causal structure from generating it.
- **Program link:** candidate formalism for observer-relative operational descriptions without shared time.

### S06 — Pawłowski et al. (0905.2292) [debt]
- **Locators to verify:** full author list, journal version, and exact information-causality inequality.
- **Claims to verify:** resource scenario (sender/receiver, communication, guess target); independent inputs or shared randomness; exact bound and no-signaling assumptions; separation from classical and post-quantum correlations; relation to Tsirelson-type bounds.
- **Scope cautions:** one bipartite inequality constrains correlations under stated conditions; it does not establish the full quantum formalism, nor by itself select quantum theory from all operational models. Check finite-shot and device-independent status.
- **Program link:** model case for a resource constraint that excludes worlds; compare with any proposed sustained-organization constraint.

### S07 — Causal sets: Surya (1903.11544), Rideout–Wallden (0810.1768), Bombelli–Henson–Sorkin (gr-qc/0605006) [debt]
- **Locators to verify:** review version, all titles, and journal references.
- **Claims to verify:** partial order and local finiteness definitions; causal-set spacelike distance construction; BHS “discreteness without symmetry breaking” theorem and exact graph/valency/sprinkling hypotheses; Poisson-sprinkling assumptions; obstruction to intrinsic finite-valency Lorentz-invariant graphs; continuum-approximation conditions.
- **Scope cautions:** causal sets usually assume a supplied causal order or sprinkling notion; the BHS obstruction rules out specific intrinsic finite-valency structures, not every discrete approach. Check what finite-valency means and whether a non-intrinsic graph is allowed.
- **Program link:** direct boundary condition for nearest-neighbor causal models and claims about emergent Lorentz symmetry; must be reconciled with any price/wiring model.

### S08 — Benincasa–Dowker (1001.2725) [debt]
- **Locators to verify:** exact title and definition of scalar curvature estimator.
- **Claims to verify:** interval-abundance construction of scalar curvature in causal sets; nonlocal/semiclassical character; required continuum, curvature-scale, and ensemble assumptions; relation to Einstein–Hilbert action and fluctuations.
- **Scope cautions:** this is a continuum-limit bridge, not an observable curvature of an arbitrary finite causal set. “BD” in DIRECTION denotes this source, not a separate causal-set program.
- **Program link:** concrete test case for when a geometric observable is reconstructible from causal order.

### S09 — Jacobson (gr-qc/9504004; 1505.04753) [debt]
- **Locators to verify:** exact titles and published versions.
- **Claims to verify:** thermodynamic derivation assumptions (horizon entropy, Unruh temperature, equilibrium/local Rindler, semiclassical limit); entanglement-equilibrium version (small ball, vacuum entanglement, First Law, CFT/degrees of freedom); how the Einstein equation follows and what is assumed about UV entropy/area law.
- **Scope cautions:** conditional bridge from entropy/thermodynamics to gravitational equations under continuum and semiclassical premises; not a lower bound on computation, not a derivation of gravity from organization, and not evidence of a unique response law. Check whether fluctuations or nonlinearities are addressed.
- **Program link:** benchmark for “geometry responds to organization” claims; separate fixed, adaptive, and inferred geometry.

### S10 — Konopka–Markopoulou–Severini, quantum graphity (0801.0861) [debt]
- **Locators to verify:** author list, model variant, and exact Hamiltonian/ground-state claims.
- **Claims to verify:** dynamical graph degrees of freedom; high-energy and low-energy phases; meaning of locality/geometry emergence; energy or Hamiltonian assumptions; whether Lorentz invariance and dimensional structure are derived; classical vs quantum model.
- **Scope cautions:** a particular graph-energy model with a specified state space; its ground state or phase transition is not selected by persistence. Do not import graphity's geometric phase as support for a persistence criterion.
- **Program link:** contrast between dynamical-graph models and organization-driven requirements; test whether persistence could constrain graph dynamics.

### S11 — Krakauer et al., individuality (1412.2447) [debt]
- **Locators to verify:** full author list and formal definitions.
- **Claims to verify:** operational notion of individuality; information-theoretic quantities used for persistence/autonomy; role of propagation, temporal/structured information, and interaction with environment; whether open-system or Markov assumptions are required; what examples are analyzed.
- **Scope cautions:** informational individuality is a framework for comparing systems, not a theorem that functional persistence requires a particular bearer; check assumptions about causal structure and measurement. Do not equate individuality with sustained generativity.
- **Program link:** operational definitions of boundary and identity under replacement; compare with the program's residual-behavior and causal-quotient language.

### S12 — Rupe–Crutchfield (1801.00515) [debt]
- **Locators to verify:** exact title and definitions of local causal states.
- **Claims to verify:** local causal states as domains/coherent structures; light-cone construction; relation to epsilon-machines and causal-state equivalence; process assumptions (stationarity, finite alphabet, probabilistic dynamics, computational identifiability); examples and approximations.
- **Scope cautions:** inferred structure depends on coarse-graining, process ensemble, and representation; causal states are statistical equivalence classes, not physical particles by default. Check whether the method can distinguish genuinely different futures or only prediction-equivalent statistics.
- **Program link:** behavior-based discovery of persistent structures; connect to the required cost baseline (causal-state quotient and transition storage).

### S13 — Distributed-topology limits: Linial (1992), Thompson (1980), Yamashita–Kameda (anonymous networks), Krebs–Verbitsky (1407.3175) [debt]
- **Locators to verify:** exact bibliographic details and proofs for each model.
- **Claims to verify:** Linial's LOCAL-model locality lower bounds and radius; Thompson's VLSI area-time model; Yamashita–Kameda view equivalence and impossibility of topology recognition in anonymous networks; Krebs–Verbitsky relation between universal covers, color refinement, and two-variable counting logic; port numbering, synchrony, message-size, and randomization assumptions.
- **Scope cautions:** these are distinct models with different resources; lower bounds do not transfer freely between them. Universal-cover indistinguishability can explain observational equivalence without proving physical identity. Check exact class of graphs and termination assumptions.
- **Program link:** strongest formal contact with the port-bundling objection and observer-limited topology reconstruction; compare with tensor/matroid quotient claims.

### S14 — Smolin (hep-th/0407213; hep-th/0612185) [debt]
- **Locators to verify:** exact titles, version dates, and argument structure.
- **Claims to verify:** cosmological natural selection proposal, mechanism for reproduction/variation/retention, claimed parameter selection, and the status of the second paper's critical response.
- **Scope cautions:** a specific evolutionary proposal, not a viability criterion; requires a population and reproduction mechanism that DIRECTION explicitly does not assume. Do not present it as evidence for excluding worlds without selection. Distinguish logical exclusion, generativity, and selection.
- **Program link:** direct counterfoil for separating selection from necessary structural constraints.

### S15 — Additional bibliography: LeMaitre–Perche (2611.03596), Wolfram Institute [debt]
- **Locators to verify:** author names, arXiv identifier/year, and Wolfram Institute page scope.
- **Claims to verify:** supplied 1+1-dimensional Minkowski setting; agent receives coordinates but not metric; how learned predictions yield geometry; external analysis assumptions. For Wolfram: rewriting-system model, causal invariance, bounded observers, and what is claimed about computation and physics.
- **Scope cautions:** verify recency/peer-review status and distinguish operational reconstruction from metaphor; coordinate access may hide supplied geometry, and causal invariance is a model property, not a result about observers.
- **Program link:** coordinate-free observer comparisons and bounded-observer computational foundations.

## Findings

- The bibliography mixes at least four non-interchangeable roles: operational reconstructions of quantum theory (S01, S06), computational/lattice derivations of spacetime kinematics (S02–S05), discrete causal geometry and gravitational bridges (S07–S10), and observer/topology identification limits (S11–S13); S14 is a selection proposal and S15 is complementary context.
- No listed source establishes sustained generativity or persistence as an axiom. Every "necessity" claim is relative to an explicit model class or premise set, so transfer arguments must name exactly which premise is replaced.
- S13 is the most direct mathematical precedent for the port-bundling objection: view/universal-cover equivalence can make different topologies observationally identical under stated local models. Any collapse theorem in the program should be compared with these results before claiming novelty.
- S07's finite-valency symmetry-breaking obstruction and S13's locality lower bounds impose independent checks on nearest-neighbor causal/wiring models; they should be audited jointly before using a graph-based price or dimension claim.
- S09 and S08 are conditional continuum/semiclassical bridges, not lower bounds on organization; they can inform what a geometric response law would require, but not supply one.

## Surprises to investigate

- Several reconstructions may already presuppose homogeneity, isotropy, reversible composition, or a continuum limit that the sustained-organization program wants to derive; circularity must be checked source by source.
- The Müller–Masanes link between dimension and quantum structure may depend on continuous symmetry/transitivity assumptions that fail for finite anonymous or asynchronous worlds.
- Causal-state and individuality methods may identify persistence relative to an externally chosen process ensemble, raising observer-dependence concerns analogous to the program's coordinate-free observer question.
- Recent online items (notably the third QCA measurement paper and the learning-agent spacetime paper) need version control; identifier validity and peer-review status are unverified.

## Open questions

- Which assumptions in S01/S06 are plausibly consequences of sustained interaction, and which must remain independent postulates or be replaced by operational constraints?
- Can view equivalence (S13) be stated for the program's boundary-transducer equivalence, and does it settle the port-bundling objection or only relabel it?
- What exactly is the class of finite causal/wiring models compatible with S07's Lorentz-symmetry obstruction, and does imposing sustained organization narrow or widen it?
- Which source-provided conditions are sufficient for a geometry to be intrinsically recoverable rather than externally supplied or representation-dependent?
- What evidence would count as a non-circular derivation of a geometry/response law from organization, rather than a fit to a chosen continuum or semiclassical regime?

## Verification-debt register

All rows S01–S15: **bibliographic metadata, exact definitions, and theorem/scope checks pending**. No web access was used. Before final acceptance, a reviewer should record source version/access date, verify every quoted premise and bound, and mark each row verified or refuted. Unresolved identifiers have the highest priority.
