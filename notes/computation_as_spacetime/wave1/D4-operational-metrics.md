# D4 — Operational metrics: distance, duration, neighborhood, and geometry from interventions

*Wave 1, Program D4. Independent angle; no prior internal dialectic or round notes consulted.*

## 0. Orientation record

- **Question (DIRECTION.md / COMPUTATION_AS_SPACETIME_PROGRAM.md).** What must a causal fabric possess for coherent, extended, generative computation — and what operational/observer-based notions of distance, duration, neighborhood and geometry can be built from interventions, communication, distinguishability and information flow, without supplying a metric, clock or foliation?
- **Competing formulations and assumptions.** Order-theoretic geometry (causal order alone, or order plus counting measure); combinatorial/communication geometry (graph distance, local views, universal covers); operational geometry (distinguishability and signalling protocols, coordinated observer chains); and non-fixed-order operational frameworks (causaloids, process matrices). I do not assume that "distance" is a metric, that "duration" is global, or that a single geometry is recoverable from operational data. Where I use an elementary interaction relation, that is a declared additional structure, not a supplied geometry.
- **What counts as progress, boundary, failure.** Progress: definitions of operational quantities, exact agreement/disagreement conditions, sharp non-identifiability results, transferable counterexamples. Boundary: conditions under which geometry is only conformal, only asymptotic, only observer-relative, or absent (no definite causal order). Failure: identifying an arbitrary graph metric with physical geometry, mistaking observer-accessible data for the complete fabric, or counting literature summaries as a result.
- **Avoiding proxy progress.** The §§3–5 material is load-bearing only where it states (i) conditions under which operational and order-theoretic quantities coincide and (ii) counterexamples when they do not. Literature theorems are labelled as such; formulations marked *Observation* are elementary consequences of the definitions and are not claimed as new theory.
- **Unresolved.** See §5.2. In particular, there is no general discrete analogue of the Malament–HKMM theorem, and generativity is not formalized here.

---

## 1. Operational primitives

### 1.1 An operational fabric

Use the following working structure; it is deliberately weaker than a manifold or graph, and assumes no global order or time.

**Definition 1.1 (Operational fabric, skeleton).** An operational fabric is \(\mathfrak{F}=(E,\{\mathcal{P}_x,\mathcal{M}_x\}_{x\in E},\mathcal{C})\) where \(E\) is a set of events, \(\mathcal{P}_x\) is a set of local procedures (preparations/interventions) at \(x\), \(\mathcal{M}_x\) is a set of local measurements at \(x\), and \(\mathcal{C}\) is a class of allowed joint protocols connecting local procedures at finitely many events and yielding outcome probabilities \(p(o\mid\text{protocol})\). One may additionally declare a set \(L\subseteq E\times E\) of elementary interactions and costs \(c:L\to\mathbb R_{\ge 0}\) when a notion of step is wanted.

**Definition 1.2 (Distinguishability).** For \(\pi,\pi'\in\mathcal{P}_x\),
\[
\Delta_x(\pi,\pi') \;:=\; \sup_{M\in\mathcal M_x,\,o}\bigl|p(o\mid \pi,M)-p(o\mid \pi',M)\bigr|.
\]
This is an operational discrimination profile in \([0,1]\). In quantum theory it is the trace distance \(D(\rho,\sigma)=\tfrac12\|\rho-\sigma\|_1\), with equal-prior minimum discrimination error \((1-D)/2\) and optimal success \((1+D)/2\) (Helstrom; Nielsen & Chuang §9.2.2). Notice that \(\Delta_x\) is a bounded *discrimination* quantity; it is not a length and does not by itself define a spatial metric.

**Definition 1.3 (Signalling).** Write \(x\rightsquigarrow y\) if there exist \(\pi,\pi'\in\mathcal P_x\) and a protocol with a measurement at \(y\) whose outcome statistics differ under \(\pi\) and \(\pi'\). Thus \(x\rightsquigarrow y\) means a distinguishable influence can be transmitted from \(x\) to \(y\). No transitivity is assumed in the primitive relation; take its transitive closure \(\rightsquigarrow^*\). Define
\[
x\preceq y \;:\Longleftrightarrow\; x\rightsquigarrow^* y .
\]
If mutual signalling is factored out, \(\preceq\) is a partial order unless the fabric contains signalling loops; causal loops appear as equivalence classes rather than an irreflexive order. This derives order from operational influence rather than postulating it (compare Oreshkov et al.'s operational definition of a causal structure, Appendix A: \(A\preceq B\) iff signalling from \(A\) to \(B\) is possible).

### 1.2 Four operational quantities

Given declared elementary interactions \(L\) with costs \(c\), define:

**(M1) Signalling distance (fastest route).**
\[
d_{\rm sig}(x,y):=\inf\Bigl\{\sum_{i=1}^{n}c(e_i)\;:\;x=x_0\xrightarrow{e_1}\cdots\xrightarrow{e_n}=y,\ e_i\in L\Bigr\},
\]
with \(d_{\rm sig}=\infty\) if no directed path exists. This is a directed shortest-path pseudometric; it satisfies the triangle inequality and need not be symmetric.

**(M2) Operational duration (longest distinguishable accumulation).** Call
\[
x=x_0\prec x_1\prec\cdots\prec x_n=y
\]
a *distinguishing chain* if each \(x_{i+1}\) can be produced from \(x_i\) by an allowed intervention (or elementary interaction) and there are local procedures at the \(x_i\) with \(\Delta_{x_i}>0\). Define
\[
T_{\rm op}(x,y):=\max\{n:\text{ a distinguishing chain of }n\text{ steps exists from }x\text{ to }y\}.
\]
Duration is a maximum; signalling distance is a minimum. This dual role is central.

**(M3) Operational neighborhoods.** For a radius \(r\ge 0\),
\[
N_r(x):=\{y:d_{\rm sig}(x,y)\le r\},\qquad
D(x,y):=\{z:x\rightsquigarrow^* z\ \text{and}\ z\rightsquigarrow^* y\}.
\]
\(N_r\) is the radius-\(r\) signalling ball; \(D(x,y)\) is the operational causal diamond (events that can be influenced from \(x\) and can influence \(y\)). The profile \(r\mapsto |N_r(x)|\) is an operational handle on dimension/locality, without supplying a graph.

**(M4) Information-flow quantity.** For a cut or pair \((A,B)\), let
\[
\kappa(A:B):=\sup\{\log_2 m:\ m \text{ pairwise perfectly distinguishable messages can be transmitted from }A\text{ to }B\}.
\]
This is a capacity profile, not a metric. In a serial relay it is bottlenecked by the smallest link capacity; in a network with parallel routes, single-commodity capacity is governed by a min-cut, not a path length. Hence information-flow geometry is generically non-additive; it reduces to an additive shortest-path metric only under homogeneous link capacities and a fixed per-hop cost.

**Remark 1.4 (Observer-relative quantities).** All four quantities are relative to the declared procedures, elementary interaction decomposition, and which events are operationally accessible. Changing \(L\) or the observer's access changes the geometry without changing the complete fabric. This is not a defect; it is the operational counterpart of the three-layer separation required in DIRECTION.md (behaviour/interventions, causal realization, geometric representation).

**Remark 1.5 (No novelty claim).** This vocabulary is a synthesis. Special cases appear in influence theory (Knuth & Bahreyni), causal operational frameworks (Hardy's causaloid), process matrices (Oreshkov et al.), operational theories of distinguishability (Chiribella et al.), and distributed-computing views (Yamashita & Kameda). The report's contribution is the explicit agreement/disagreement analysis.

---

## 2. Order-theoretic, combinatorial, and operational definitions in the literature

### 2.1 Causal order in the continuum: what order alone determines

The primary continuum result is the Hawking–King–McCarthy–Malament (HKMM) theorem.

- **Hawking, King & McCarthy (1976)** construct a path topology for strongly causal spacetimes that determines causal, differential and conformal structure (abstract, *J. Math. Phys.* 17:174–181).
- **Malament (1977)** proves the sharper statement; I verified the theorem statement and hypotheses in Malament's own survey (Proposition 15, p. 45) and in Surya's review (Theorem 1, p. 9). Let \((M,g)\), \((M',g')\) be temporally oriented spacetimes that are both future- and past-distinguishing, and let \(\phi:M\to M'\) be a causal isomorphism, i.e. \(p\ll q\iff \phi(p)\ll'\phi(q)\) for the chronological relation. Then \(\phi\) is a diffeomorphism and \(\phi^*g'\) is conformally equivalent to \(g\): \(\phi^*g'=\Omega^2 g\) for some smooth \(\Omega>0\). The formulations I saw state the conclusion for dimension \(d>2\) (Surya Thm 1); Levichev (1987) upgrades chronological to causal bijections (reported in Surya, p. 9). Malament's survey notes a counterexample showing the theorem fails if the initial restriction is weakened to only past distinguishability or only future distinguishability.
- **Why distinguishability is essential.** Malament's survey notes that without causality conditions a bijection preserving \(\ll\) can relate spacetimes with different manifold topology (e.g. causally degenerate spacetimes can be related by any bijection); future/past distinguishability is what makes the causal relation informative (survey pp. 44–45).
- **Scale/conformal factor.** (i) If \(g\) and \(\bar g=\Omega^2g\), they agree on which curves are timelike and on which curves are null geodesics up to reparametrization (Malament survey Proposition 1, pp. 5–6). (ii) If they agree on which timelike curves can be reparametrized as geodesics, then \(\Omega\) is constant (Proposition 2, p. 6). (iii) If they assign the same lengths to all timelike curves, then \(\Omega=1\) everywhere (Proposition 3, p. 8). Thus order fixes the conformal class; a representative metric needs at least a conformal factor (a length/volume calibration), and a free-fall/projective structure fixes it only up to a constant scale.
- **Dimension from order.** Parrikar & Surya (2011, *Class. Quantum Grav.* 28:155020; arXiv:1102.0936) show that for future- and past-distinguishing spacetimes the causal structure determines the manifold dimension, even in the cases where HKMM's \(n>2\) caveat applies; they construct a causal topology based on sequences of "chain-intervals" strictly finer than the Alexandrov topology.
- **Constraint on discrete realizations.** Bombelli, Henson & Sorkin (2009, *Mod. Phys. Lett. A* 24:2579–2587; arXiv:gr-qc/0605006; theorem stated as Theorem 2 in Surya, p. 22) prove that for Poisson sprinklings there is no equivariant measurable map from sprinklings to spacetime directions, even locally. Consequently no intrinsic finite-valency graph can be associated to a sprinkling consistently with Lorentz invariance. Finite-degree lattices are an extra assumption, not a consequence of causality.

**Assessment.** Order alone is a powerful but partial operational record: it fixes conformal geometry and dimension (under regularity), not scale, volume, proper time, or a canonical metric representative.

### 2.2 Causal sets: order plus cardinality, and its limits

A causal set is a locally finite partially ordered set (BLMS 1987; reviewed in Surya 2019). In the continuum approximation, order corresponds to causal order and interval cardinality to spacetime volume. The reconstruction program is much richer, and much more delicate, than order-alone.

**Timelike quantities.** Write \(R\) for the number of related pairs and \(n\) for cardinality. Myrheim (1978) introduced the ordering fraction
\[
r=\frac{2R}{n(n-1)},
\]
whose expectation for a faithful embedding into \(\mathbb M^d\) depends only on \(d\) (Surya p. 27; Meyer 1988 gives a closely related estimator). The longest-chain length \(l(x,y)\) scales as
\[
\lim_{\rho_c\to\infty}\frac{\langle l(x,x')\rangle}{(\rho_c V(x,x'))^{1/d}}=m_d,
\qquad 1.77\le m_d\le 2.62
\]
(Brightwell & Gregory 1991; Surya p. 32, eq. (22)). This is the discrete timelike distance. In a finite causal set one can instead use *volume distance*: count \(|[x,y]|\) and invert the known small-interval volume formula (Rideout & Wallden 2009, §II.1, eq. (2.2)). Rideout & Wallden note that volume distance is exact for finite regions and has smaller fluctuations, but is "more explicitly dependent upon dimension".

**Variability and calibration.** Surya (p. 32) stresses that at finite density the fluctuations of the longest chain are very large (Meyer 1988; Bachmat 2007), so the correspondence is meaningful only after averaging over an ensemble. Surya (p. 28) reports Abajian & Carlip (2018) simulations in which the Myrheim–Meyer estimator gives dimension 2 at small volumes even when \(d=3,4,5\), and disconnected intervals can drive it to \(\infty\). The estimator is not an intrinsic single-realization dimension.

**Spacelike quantities: a sequence of failures and patches.**
- Brightwell & Gregory (1991) defined a naive spatial distance \(d_s(p,q)=\min_{r\in J^+(p,q),\,s\in J^-(p,q)}\tau(r,s)\). In \(d>2\) there are infinitely many nearly minimizing pairs; in a causal set the minimum is then attained by pairs whose longest-chain estimate is drastically underestimated, so the naive distance collapses to the minimum possible value 2 (Surya p. 32; Rideout & Wallden §III.B).
- Rideout & Wallden (2009) introduce \(n\)-links (an element linked to \(n\) mutually unrelated elements; Definition 2, §IV), *generalized spatial distance* \(l_g\) (Definition 3) and *sphere-distance* \(l_s\) (Definition 8). In \(d\) dimensions they report: for \(n<d\) infinitely many \(n\)-links typically exist, for \(n>d\) typically none, and for \(n=d\) a finite/nonzero number; hence "the smallest \(n\) for which we find no \(n\)-links" is a heuristic dimension estimator (their §IV, pp. 15–16, 29). Their main proposal, the *2-link distance* (steps 1–5, §V.A), averages timelike distances selected by future 2-links; numerically it avoids the naive underestimation and slightly overestimates by the discreteness scale. They define spatial nearest neighbors ("s-links", Definition 9, §VI.A) and conjecture that their graph defines lengths of spatial curves in curved spacetimes (supporting evidence for the Hauptvermutung). This remains largely numerical and conjectural; they explicitly say sphere-distance relies on flat-space formula (4.2) and does not generalize easily to curved spacetime, and they list recovering the full metric as future work.
- Surya (p. 33) notes that both Brightwell–Gregory and Rideout–Wallden spatial distances are strictly **predistances**, not distances, because they fail the triangle inequality.
- Eichhorn, Surya & Versteegen (2019, *Class. Quantum Grav.* 36:105005; arXiv:1809.06192) instead construct a one-parameter ("mesoscale") family of spatial distance functions on a Cauchy hypersurface from causal order plus local volume element, and prove/verify that it approximates the continuum induced spatial distance when the mesoscale is much smaller than the extrinsic-curvature scale and much larger than the discreteness scale.

**Order does not imply geometry.** Surya (p. 20) recalls that finite posets are overwhelmingly Kleitman–Rothschild (KR) posets: three layers, height three, with \(\sim 2^{n^2/4}\) of them. KR posets are non-manifold-like. Thus a generic combinatorial order is not a discrete geometry; manifold-likeness is a strong additional constraint (and in causal-set dynamics must be selected rather than assumed).

### 2.3 Combinatorial and distributed definitions: neighborhoods, views, covers

A second family of operational notions comes from distributed computation.

- **Local rounds.** In Linial's synchronous model each processor knows its ID; in \(t\) time units it can collect data from nodes at graph distance at most \(t\), and "no further information can reach a processor by time \(t\)" (Linial 1992, pp. 194–195). Thus \(t\)-round operational data are exactly the radius-\(t\) labeled neighborhood (plus edges except those between two vertices both at distance exactly \(t\)). Linial's lower bounds use this locality: MIS/3-coloring on an \(n\)-cycle requires \(\Omega(\log^* n)\) time (Theorem 2.1, p. 195), and coloring the \(d\)-regular tree of radius \(r\) in time at most \(2r/3\) needs \(\Omega(\sqrt d)\) colors (Theorem 3.1, p. 198).
- **Anonymous networks and views.** Yamashita & Kameda (1996) model asynchronous anonymous processors with local port numbering. The *view* \(T_f(v)\) from a vertex is the infinite rooted edge-labeled tree of all walks (Definition 1, §3.1). They prove:
  - any distributed algorithm can be normalized so that in successive phases each processor sends only its truncated view \(T^p_f(v)\) (Lemma 5);
  - a processor can construct its depth-\(d\) view in \(d\) rounds (Lemma 4);
  - \(T(u)\equiv T(v)\) iff their depth-\((n-1)\) truncations agree (Norris's Lemma 3, p. 10);
  - two finite graphs have a finite common covering iff they have isomorphic universal coverings (Theorem 22, p. 34);
  - any two \(r\)-regular graphs have a finite common covering "since their universal coverings are isomorphic" (§7, p. 35).
  Consequently, non-isomorphic graphs with the same universal cover give identical truncated views at every depth; no anonymous protocol can distinguish them. Angluin (1980, Theorem 5.6, as cited by Yamashita & Kameda §7) showed graphs with a finite common covering are indistinguishable in her model. Adding a known size bound does not always make topology recognition solvable (Yamashita & Kameda show FIND-TOPOLOGY can be unsolvable under known size; their Theorem 23 gives only a sufficient condition for solvability).
- **Depth lower bound.** Krebs & Verbitsky (arXiv:1407.3175) answer Norris's question negatively: if \(T(n)\) is the depth needed to force isomorphism of rooted universal covers for graphs of at most \(n\) vertices, then \(T(n)=(2-o(1))n\). Their graphs also require \((1-o(1))n\) rounds for color refinement to stabilize and quantifier depth \((1-o(1))n\) in two-variable counting logic. Thus local operational indistinguishability can persist to linear depth.

**The lesson for operational geometry is exact.** In the anonymous/port-labeled model the complete operational data available at a vertex is its view; the full fabric (the graph) can be completely specified externally while the accessible data is compatible with a covering equivalence class of non-isomorphic geometries. This is the sharpest formal instance of the program's distinction between existence in the complete fabric and accessibility to an embedded observer.

### 2.4 Operational theories, observers, and non-fixed causal order

- **Operational distinguishability as an axiom.** Chiribella, D'Ariano & Perinotti (2011, *Phys. Rev. A* 84:012311) derive quantum theory from five informational axioms — causality, perfect distinguishability, ideal compression, local distinguishability, and pure conditioning — plus purification. Distinguishability is thus a primitive operational notion; spacetime geometry is not assumed. This is the appropriate general setting in which to state the discrimination profile \(\Delta_x\) of §1.
- **Dimension from operational assumptions.** Müller & Masanes (2013, *New J. Phys.* 15:053040; arXiv:1206.0630) prove, from assumptions about probabilistic events, systems carrying "minimal amounts of direction information", and continuous reversible evolution in \(d\) spatial dimensions, that \(d=3\) and local quantum theory on two qubits are forced; observers can infer local spatial geometry from probability measurements. This is a converse to my question: dimension is not read off from distinguishability alone; extra operational axioms about direction information and reversible interaction are needed.
- **Observer chains and emergent interval.** Knuth & Bahreyni (2014, *J. Math. Phys.* 55:112501; arXiv:1209.0881) take a poset of events and a distinguished observer chain. A monotone valuation on the chain yields interval lengths \(v(p_k)-v(p_j)\) (eq. (13)); consistency (associativity) forces additivity up to redegraduation. Chain projection quantifies poset elements by pairs of projections. For multiple *coordinated chains* (whose interval lengths agree mutually), an interval pair is defined; the interval scalar has the Minkowski form \(\Delta t^2-\Delta r^2\) (eqs. (112)–(114)), and transformations between linearly related pairs of chains reproduce Bondi \(k\)-calculus/Lorentz transformations (§VII). They stress that the derivation's critical conditions are coordinated chains and linearly related chains, that not every poset element needs to be quantifiable, and that their symmetry assumptions are insufficient to constrain the number of spatial dimensions: an \(N\)-chain construction yields \(N-1\) spatial dimensions.
- **Causal networks from event counting.** D'Ariano & Tosini (arXiv:1008.4805; arXiv:1109.0118, *Stud. Hist. Phil. Mod. Phys.* 44 (2013)) derive 1+1-dimensional Minkowski structure from a topologically homogeneous causal network with metric as pure event counting; the first paper says the derivation holds generally for one spatial dimension and extends to \(d>1\) only for special causal networks. The later paper constructs observer coordinates via an Einsteinian protocol, obtains digital Lorentz transformations, and notes an "in-principle indistinguishability between neighbouring events" leading to a coarse-grained network whose event thickness depends on the observer's clock. This is an operational reconstruction with explicit observer-dependent coarse-graining.
- **Predictive extraction from a supplied world.** LeMaitre & Perche (arXiv:2611.03596) train a model-based RL agent in supplied Minkowski spacetime to maximize quantum mutual information between localized probes without giving it the metric; the agent's planning model develops the null structure, and the authors reconstruct the causal structure with high accuracy. This is evidence that prediction/intervention tasks can recover causal/null structure; it does not prove uniqueness (the spacetime is supplied and the analysis is external), but it is a useful operational inference benchmark.
- **No fixed causal order.** Hardy (2007, *J. Phys. A* 40:3081; arXiv:gr-qc/0608043) develops an operational framework for probabilistic theories without a fixed causal structure via successive "physical compression"; the resulting *causaloid* encodes the theory's predictive content. Oreshkov, Costa & Brukner (2012, *Nature Communications* 3:1092; arXiv:1105.4464) introduce process matrices \(W\) obeying \(W\ge0\) and unit total probability for all local CPTP maps (eqs. (4)–(5)), without assuming a global order. *Causally separable* processes are mixtures of \(W^{A\npreceq B}\) and \(W^{B\npreceq A}\) (eq. (6)). They define a task whose success probability under any definite causal structure satisfies \(p_{\rm succ}\le 3/4\) (eq. (2)), and exhibit a quantum process achieving \((2+\sqrt2)/4>3/4\). Hence there are local-quantum operational correlations incompatible with any definite causal order (under their causal structure, free choice, and closed-laboratory assumptions). They also show that in a classical limit causal order always arises, and suggest spacetime order might emerge in a quantum-to-classical transition.

---

## 3. Agreement conditions

### 3.1 Compact comparison table

| Quantity | Order-theoretic / combinatorial | Operational / observer-based | Continuum target |
|---|---|---|---|
| Duration | length of longest chain (link count); volume distance from interval cardinality | maximum number of successive operationally distinguishable interventions along a clock chain; elapsed ticks of an internal clock | proper time along a timelike curve |
| Timelike extent | longest chain; volume of causal interval | \(\tau_{\rm op}\) (max distinguishing chain) or \(d_{\rm sig}\) if an interaction schedule supplies a time cost | Lorentzian proper-time distance |
| Spacelike distance | 2-link / sphere distance, s-link graph distance; naive distance fails for \(d>2\); predistance at finite scale | minimum number of signalling steps between operationally independent events; capacity/cut quantities | induced spatial geodesic distance |
| Neighborhood | Alexandrov interval \(I(x,y)=\{z:x\le z\le y\}\); principal ideals/filters; common cones | radius-\(r\) signalling ball \(N_r(x)\); operational causal diamond \(D(x,y)\) | causal diamond / light-cone neighborhood |
| Dimension | Myrheim–Meyer ordering fraction; Brightwell–Gregory longest-chain exponent; \(n\)-link threshold; poset (Dushnik–Miller) dimension is a different combinatorial invariant | number of independent direction resources (Müller–Masanes); topological homogeneity plus event counting (D'Ariano–Tosini) | manifold dimension |
| Global topology | order topology; nerve homology; universal cover | truncated views; anonymous view equivalence classes; known-size constraints | manifold topology |

### 3.2 Eight conditions for agreement

Let \(\mathcal C\) be a class of operational fabrics. Two definitions of a geometric quantity agree on \(\mathcal C\) only if the following conditions hold:

- **C1 (same carrier and access).** They quantify over the same event set and the same accessibility relation. Data available to an embedded observer may be strictly less than the complete fabric (universal-cover example); comparing an observer-relative definition with a fabric-level one is a category error.
- **C2 (same elementary steps/costs).** The generating relation must be fixed: transitive causal order vs covering relation vs declared elementary interactions vs port-labeled edges vs weighted edges. Without a generating relation, a comparable pair has no intrinsic step count. A partial order only fixes a preorder of causal reachability.
- **C3 (respect min/max duality).** Signalling distance is a minimum over paths; operational duration is a maximum over chains. They agree only under special conditions (in an interval whose saturated chains all have the same length, and with no shortcut elementary links). This is not an accident: proper time in Lorentzian geometry is also a maximum, while the fastest signal is a null zigzag of near-minimal proper time.
- **C4 (scale separation and averaging).** Order invariants match continuum invariants only in expectation or in a continuum limit; finite causal sets have large fluctuations, and induced spatial distances require a mesoscale \(\ell_{\rm disc}\ll\ell\ll\ell_K\) (Eichhorn et al. 2019). A single finite realization need not have a definite dimension or distance.
- **C5 (causality regularity).** Continuum order reconstruction (HKMM) requires future and past distinguishability (and \(d>2\) in HKMM; Parrikar–Surya recover dimension for FPD); without it causal order can be uninformative. Indefinite causal order (process matrices) lies outside the order-theoretic reconstruction framework entirely.
- **C6 (scale/conformal calibration).** Order fixes at best a conformal class. Fixing a representative metric requires proper-time lengths, a volume/counting measure, or projective (free-fall) structure (Malament 1977; Malament survey Props. 1–3; Müller 2026 Theorem 2; Madsen 2026).
- **C7 (symmetry/reference resources).** Cross-observer comparison needs shared port labels, IDs, landmarks, clocks, or coordinated chains. Without them, automorphisms and coverings produce observational equivalence classes (Yamashita–Kameda; Knuth–Bahreyni's coordination condition; Müller–Masanes' direction resources).
- **C8 (dimension/estimator calibration).** Volume distance explicitly requires \(d\); longest-chain constants \(m_d\) and ordering-fraction formulas are calibrated by dimension; several estimators coexist and disagree at finite scale. Dimension is part of the calibration, not free data.

### 3.3 Elementary finite-fabric proposition

The following records what the operational definitions reduce to on a finite elementary fabric; it is immediate from the definitions and makes the load-bearing assumptions explicit.

**Proposition 3.1 (Finite elementary fabrics).** Let \(\mathfrak F\) be an operational fabric with event set \(E\), declared elementary interactions \(L\) equal to the covering relation \(\prec_{\rm cov}\) of a partial order \(\le\), unit costs, and local distinguishability \(\Delta_x>0\) at every event; suppose no signalling is possible outside \(L\). Then for \(x\le y\):
1. \(x\le y\iff d_{\rm sig}(x,y)<\infty\), and \(d_{\rm sig}\) is the directed shortest-path distance in the Hasse diagram (hence a directed pseudometric satisfying the triangle inequality).
2. For a saturated chain \(x=x_0\prec_{\rm cov}\cdots\prec_{\rm cov}x_k=y\), each step is an allowed interaction; if every cover supports a detectable intervention, then \(T_{\rm op}(x,y)=\max\{k:x=x_0\prec_{\rm cov}\cdots\prec_{\rm cov}x_k=y\}\) and \(d_{\rm sig}(x,y)=\min\{k:x=x_0\prec_{\rm cov}\cdots\prec_{\rm cov}x_k=y\}\). Hence \(T_{\rm op}=d_{\rm sig}\) iff the interval \([x,y]\) is graded (all saturated chains have equal length).
3. \(N_r(x)=\{y:x\le y,\ d_{\rm sig}(x,y)\le r\}\) and \(D(x,y)=\{z:x\le z\le y\}\) (the order interval).
4. If the Hasse graph is undirected and unweighted and the full distance matrix \(d_{\rm sig}\) on \(E\times E\) is known, then the graph is uniquely determined, since its edge set is exactly \(\{\{x,y\}:d_{\rm sig}(x,y)=1\}\).

**Proof.** (1)–(3) are the definitions with paths in \(L={\prec_{\rm cov}}\). For (2), any directed path in the Hasse diagram is a saturated chain; shortest and longest such paths give the minimum and maximum. (4) In an unweighted graph, vertices at distance 1 are exactly adjacent pairs. \(\square\)

**Counterexamples to the assumptions.**
- *Drop C2 (non-graded interval).* Take \(a<b<d\) and \(a<c<e<d\), with no other relations except those forced. The interval \([a,d]\) has saturated chains of length 2 (\(a\!-\!b\!-\!d\)) and 3 (\(a\!-\!c\!-\!e\!-\!d\)). Then \(d_{\rm sig}(a,d)=2\) but \(T_{\rm op}(a,d)=3\). If an additional direct elementary interaction \(a\to d\) is allowed (a shortcut not a cover), then \(d_{\rm sig}(a,d)=1\) while \(T_{\rm op}=3\).
- *Drop C1 (partial access).* Suppose only a subset \(S\subseteq E\) of events are observable, and only the restriction of the distance matrix to \(S\) is known. Weighted realizations are not unique: a distance \(d(s,t)=2\) can be realized by one edge of weight 2 or two edges of weight 1 with an unobserved intermediate event. In unweighted graphs, adding unobserved leaves or subdividing unobserved regions can preserve all terminal distances.
- *Drop C7 (anonymity/symmetry).* In the port-labeled anonymous model, the operational view is only the universal cover (Proposition 3.2); concrete examples are port-labeled cycles \(C_n\) and \(C_m\) with consistent clockwise/counter-clockwise labels (same infinite labeled line), or two non-isomorphic \(r\)-regular graphs (Yamashita & Kameda §7).
- *Drop C5 (no distinguishing).* A causally degenerate spacetime has \(p\ll q\) for all \(p,q\); any bijection between two such spacetimes is a causal isomorphism, while the manifolds may have different topology (Malament survey p. 44).
- *Drop C6 (conformal scale).* On any FPD spacetime, \(g\) and \(\Omega^2 g\) for smooth \(\Omega>0\) have the same chronological relation and the same null geodesics, so identical order and signal-possibility data; proper times and interval volumes differ (Malament survey Prop 1 and fn. 65).

### 3.4 Operational equivalence of graphs: the exact hierarchy

**Proposition 3.2 (Observational equivalence of finite graphs).** For finite connected port-labeled graphs \(G,H\):
1. After \(t\) synchronous/anonymous rounds, the data available at a vertex is a truncation of its rooted view; any pseudo-synchronous anonymous protocol can be normalized to exchange only truncated views (Yamashita & Kameda Lemma 5; Linial's \(t\)-round locality, p. 194).
2. The unbounded-round view at \(v\) is the rooted universal cover \(U_v(G)\). If \(U_v(G)\cong U_w(H)\), no anonymous protocol distinguishes \((G,v)\) from \((H,w)\).
3. \(G,H\) have isomorphic universal covers iff they have a finite common covering (Yamashita & Kameda Theorem 22; Angluin Theorem 5.6 as cited there).
4. For an \(n\)-vertex graph, the depth-\((n-1)\) truncated view determines the full view (Norris's Lemma 3, Yamashita & Kameda p. 10); depth \((2-o(1))n\) is necessary in the worst case (Krebs & Verbitsky 2015).
5. Knowing the size \(n\) can break some equivalence (e.g. it lets a processor construct its depth-\((n-1)\) view), but does not guarantee topology recognition: Yamashita & Kameda show FIND-TOPOLOGY can be unsolvable under known size and give only a sufficient condition (Theorem 23).

**Consequence.** The complete fabric can be fully fixed while the operational data at an embedded observer is compatible with all graphs in a non-trivial covering class. "Same operational data, different geometry" is not a finite-resolution artifact here; it holds exactly even with infinite rounds and unbounded computation.

### 3.5 Continuum dictionary (literature synthesis)

**Proposition 3.3 (When order and operational data determine Lorentzian geometry).**
1. *Order \(\to\) conformal geometry.* If \((M,g)\) and \((M',g')\) are FPD and \(\phi\) is a causal isomorphism, then \(\phi^*g'=\Omega^2 g\) for some \(\Omega>0\) (Malament 1977; Malament survey Prop 15, p. 45; Surya Thm 1, p. 9). The order also determines the manifold dimension (Parrikar & Surya 2011).
2. *Order + lengths \(\to\) metric.* If in addition the two metrics assign the same lengths to all timelike curves, then \(\Omega=1\) (Malament survey Prop 3, p. 8). Thus operational proper-time (clock) data can remove the conformal factor.
3. *Order + projective structure \(\to\) metric up to constant.* If they agree which timelike curves are geodesics up to reparametrization, \(\Omega\) is constant (Prop 2, p. 6).
4. *Order + volume measure \(\to\) unique continuum geometry (countable dense case).* Müller (arXiv:2503.01719, Theorem 2) proves the "Countable Hauptvermutung": a Cauchy slab is uniquely determined by the causal order on an everywhere-dense sequence satisfying the volume law (interval counts divided by \(n\) converge to the volume of every order interval). The proof invokes Malament–HKMM. This is the sharpest positive continuum recovery statement I found.
5. *Finite approximate recovery requires extra conditions.* Madsen (arXiv:2607.05840) proves that well-conditioned embeddings of a causal set into two Lorentzian manifolds imply the interiors are \(\varepsilon\)-approximate isometric, with \(\varepsilon\to0\) in the high-density limit. Müller's Theorem 6 proves a Planck-scale-uniform finite version using the measured Gromov–Hausdorff-type metric \(d^\times\), with \(K>8s/\delta\) samples for accuracy \(\delta\).
6. *Finite order alone is insufficient.* Müller's Theorem 3 and Theorem 5 give exact counterexamples; see §4.2.

---

## 4. When multiple geometries are compatible with the same operational data

I classify the known mechanisms. They are not variations of one ambiguity: they occur at different layers and require different additional data to resolve.

### 4.1 Conformal/scale freedom (exact, continuum)

For FPD \((M,g)\), every smooth \(\Omega>0\) gives a distinct metric \(\Omega^2g\) with the same chronological relation \(\ll\), the same null geodesics up to reparametrization, and hence the same order-theoretic operational data. This is an infinite-dimensional family of geometries with identical order/signal-possibility data; only clock readings, volumes, or projective structure pick a representative (Malament survey Props. 1–3; fn. 65). In operational terms: interventions that only establish reachability cannot determine duration; a clock/volume standard is additional structure.

### 4.2 Finite-sample causal order statistics (exact negative results)

Müller (arXiv:2503.01719v4, 2026) formalizes a natural operational protocol: sample a uniformly chosen \(K\)-tuple of events and record its induced causal order, yielding a probability distribution \(C_K(X)\) over order relations (up to isomorphism), compared by total variation distance. Against the Lorentzian Gromov–Hausdorff distance \(d^-\) of Cauchy slabs he proves:

- **Theorem 3 (finite Hauptvermutung wrong for \(d^-\)).** For every \(K,\varepsilon\in(0,1/2),D>0\) and every volume-normalized Cauchy slab \(X\), there exists a Cauchy slab \(Y\) with the same boundaries, \(d^-(X,Y)>D\), yet \(\mathrm{TV}(C_K(X),C_K(Y))<\varepsilon\). The construction adjusts the conformal factor in a thin neighborhood of a timelike curve. Thus *any prescribed finite amount of causal-order sampling data* can fail to distinguish geometries that are arbitrarily far apart in the Lorentzian Gromov–Hausdorff metric.
- **Theorem 5 (finite vacuum Hauptvermutung wrong for \(d^-\)).** For flat normalized Lorentzian cylinders \(C(S)\) of timelike diameter \(S\), for every \(\varepsilon>0\) there is \(T\) such that for all \(S>T\) the probability of the isomorphism class \(R\) of *totally ordered* \(K\)-element orders exceeds \(\varepsilon\); yet \(d^-(C(S),C(U))\ge |S-U|\). Thus arbitrarily long flat vacuum cylinders allocate at least probability \(\varepsilon\) to the same uninformative total-order class, regardless of their timelike diameter.
- **Positive thresholds.** Theorem 2 (countable dense order+volume recovery) and Theorem 6 (Planck-scale-uniform finite recovery for \(d^\times\)), plus Madsen's well-conditioned embedding theorem, show exactly which extra volumetric/conditioning data restore approximate uniqueness.

This is the most directly relevant result for the central question: finite operational records of causal order — even statistically complete \(K\)-sample records — do not identify a geometry; one needs unbounded/volume-calibrated data or additional conditions.

### 4.3 Universal-cover ambiguity (exact, finite combinatorial)

In anonymous port-labeled networks the view is the universal cover (Proposition 3.2). Non-isomorphic graphs with isomorphic universal covers have identical operational data at every vertex for all rounds. Concrete families:
- two cycles \(C_n,C_m\) with consistent orientation port labels have the same infinite labeled line as universal cover;
- Yamashita & Kameda note any two \(r\)-regular graphs have isomorphic universal coverings (§7, p. 35).
Knowing the size can sometimes resolve the graph (e.g. a cycle of known length), but not always: FIND-TOPOLOGY can be unsolvable with known size (Yamashita & Kameda §4–5 and Theorem 23). This is a purely combinatorial analogue of "same local operational data, different global geometry".

### 4.4 Bounded-radius locality ambiguity (exact, resource-bounded)

With a fixed round budget \(t\), only radius-\(t\) labeled neighborhoods are accessible (Linial p. 194). Two graphs with girth \(>2t+1\) and the same degree are locally \(t\)-indistinguishable (all radius-\(t\) neighborhoods are trees); more generally, non-isomorphic graphs can have matching radius-\(t\) neighborhoods. Linial's lower bounds (Theorem 2.1 for cycles; Theorem 3.1 for trees) exploit precisely such local indistinguishability. This shows that even if the unbounded view might identify a graph, any fixed operational resource bound leaves a set of geometries compatible with the data.

### 4.5 Estimator and dimension ambiguity (finite causal sets)

Even with full access to a finite poset, different order-based geometric definitions do not agree:
- Myrheim–Meyer ordering fraction is an ensemble-level estimator; at finite size it fluctuates and at small volumes can read dimension 2 for \(d=3,4,5\) (Surya p. 28, reporting Abajian & Carlip 2018), while disconnected intervals can make it diverge.
- Longest-chain distance is calibrated by \(m_d\in[1.77,2.62]\) and requires ensemble averaging; volume distance requires \(d\) explicitly; \(n\)-link counting is a heuristic; the naive spacelike distance fails for \(d>2\); 2-link and induced distances agree only under scale separation; both naive 2-link/sphere distances fail the triangle inequality (Surya p. 33).
- Surya's "O-Hauptvermutung" (p. 26) makes the modest claim explicit: matching a given order invariant \(O\) to a manifold invariant \(G\) only rules out spacetimes with a different \(G\); it does not imply a unique spacetime.

Thus even the order-theoretic reconstruction program treats geometry as an asymptotic/ensemble invariant; a single finite fabric admits several incompatible estimator-based "effective geometries".

### 4.6 No definite causal order at all (operational boundary)

Oreshkov, Costa & Brukner show that within local quantum mechanics, a process matrix satisfying (4)–(5) can produce statistics violating the causal inequality \(p_{\rm succ}\le 3/4\) (their eq. (2)); a quantum process achieves \((2+\sqrt2)/4\). For these operational correlations there is no partial order of the local events satisfying their causal structure, free choice, and closed-laboratory assumptions. This is a stronger boundary than non-identifiability: the operational data are not compatible with *any* single order-theoretic geometry. Hardy's causaloid framework is the corresponding general operational framework without a fixed causal structure. Caveats: the result is conditional on local quantum theory and closed laboratories; the authors note that all classical theories admit a global causal order in their framework, and that a classical limit may produce definite order. Any program that defines the causal fabric as a single poset must decide whether to exclude such operational data or to generalize the fabric (e.g. to process matrices/causaloids/superpositions of orders).

### 4.7 Observational vs interventional equivalence of causal models (neighboring formalization)

At the variable-causal-model level, Verma & Pearl (UAI 1990, pp. 220–227) define two causal models to be equivalent "if there is no experiment which could distinguish one from the other". They prove (Theorem 1, p. 222) that two DAGs are equivalent iff they have the same links (skeleton) and the same uncoupled head-to-head nodes; Theorem 2 (p. 224) extends this to embedded models via a graphical "pattern". They also note (p. 225) that a probability distribution may exhibit spurious independencies fitting a non-equivalent DAG, so even full observational data only determine the model up to a Markov equivalence class unless faithfulness is assumed. Interventions can orient some undirected links, but interventional equivalence remains a nontrivial relation. This is a different mathematical object from an event fabric, but it is the cleanest formal illustration that "operational data" must always be specified together with the class of allowed experiments; operational equivalence classes are defined relative to that class.

### 4.8 Summary taxonomy

| Mechanism | Same operational data | Different geometry | Resolved by |
|---|---|---|---|
| Conformal gauge (4.1) | same \(\ll\), null geodesics | any \(\Omega^2 g\) | proper-time/volume/projective data |
| Finite order sampling (4.2) | TV-close/finite K-sample order distributions | \(d^-\)-far Cauchy slabs; flat cylinders of different diameter | dense volume-calibrated data; well-conditioned embeddings |
| Covering (4.3) | identical views/universal cover | non-isomorphic finite graphs | IDs, landmarks, size (+ not always sufficient) |
| Bounded rounds (4.4) | identical radius-\(t\) neighborhoods | graphs differing beyond radius \(t\) | more rounds/resources |
| Estimators (4.5) | same finite poset | different recovered dimension/spacelike distance | scale separation, ensemble, calibration |
| Indefinite order (4.6) | causally nonseparable process statistics | no compatible single partial order | not resolvable within order-only framework |
| Causal-model equivalence (4.7) | same observational distribution | multiple DAGs (Markov-equivalent; even non-equivalent under unfaithfulness) | interventions + faithfulness assumptions |

---

## 5. Implications for the central question

### 5.1 What operational analysis says a fabric must supply

1. **Non-trivial distinguishability and composable interventions.** If \(\Delta_x\equiv0\) everywhere, or if no allowed protocol can condition any future measurement on a local procedure, then all operational quantities are degenerate: no duration, memory, or information flow. This is nearly definitional, but it rules out "order-only" fabrics with no operational content as candidates for computation.
2. **Distinguishable causal depth (candidate necessity for sustained computation).** \(T_{\rm op}(x,y)\) requires chains of operationally distinct interventions. A fabric whose intervals have uniformly bounded distinguishable depth cannot support arbitrarily extended sequential computation or memory retention within a single region. Cardinality alone is not enough: KR posets have \(n\) events but only three layers, so "more events" does not mean "more operational time" (Surya p. 20). This suggests, as a candidate viability condition, unbounded distinguishable causal depth rather than mere infinitude or asymptotics. It is not yet a theorem about generative computation; making it one requires a formal definition of computational task and resource demands.
3. **Non-collapsed operational locality.** For "extended" computation and geometry, one wants a fabric whose interaction steps produce growing signalling balls \(N_r(x)\). If every event is within a bounded number of steps of every other, operational distance cannot carry extended geometry; fast global communication is not spatial dimension. The profile \((|N_r(x)|)_{r\ge 0}\) is a theory-independent diagnostic that can be computed for geometric networks and low-diameter networks alike (compare the DIRECTION requirement to compare them). This report does not claim a theorem linking ball growth to dimension; it identifies the operational observable that such a theorem would use.
4. **Coordination/shared structure.** Observer-relative metrics agree only under additional coordination conditions (Knuth–Bahreyni's coordinated chains; shared port labels/IDs/landmarks in distributed models; a common operational protocol). A fabric supporting a *coherent shared* computation may require enough overlap between observers' operational frames to establish such coordination; otherwise multiple observer-relative geometries remain compatible with local data.
5. **Geometry is extra structure or an asymptotic limit.** From pure order/signalling data one obtains at best a conformal class, a covering class, a finite-sample class, or an estimator-dependent approximation. Acquiring a definite metric/volume requires additional operational standards (clocks, counting/volume measures, well-conditioned sampling, projective structure). This is the central operational-metrics answer to the program's question: *operational geometry is not automatically supplied by causal order; it must be calibrated and may remain multiply realizable.*

### 5.2 Open questions

1. **Discrete Malament problem.** What are the weakest intrinsic conditions on a discrete operational fabric (local finiteness, interval finiteness, distinguishability, no-signalling-loop, volume regularity) under which a causal order plus an interval measure determines a unique approximate Lorentzian geometry? Müller's Theorem 2/6 and Madsen's well-conditioned embeddings are partial answers; a sharp discrete analogue of HKMM is missing.
2. **Deriving coordination.** Can Knuth–Bahreyni's "coordinated chains" be derived from more primitive operational conditions (e.g. overlap of interventions, shared memory, agreement on causal diamonds) rather than assumed? What is the minimal shared protocol forcing a common interval scalar? This is essential if emergent geometry is to be a consequence of sustained computation rather than an extra axiom.
3. **Generativity and operational depth.** Can "coherent, extended, generative computation" be formalized using \(T_{\rm op}\) and \(N_r\)? In particular: does generativity require unbounded distinguishable causal depth, and does it require non-collapsing operational distance (or can a low-diameter fabric be generative but non-geometric)? This would connect D4 to the persistence/generativity criteria of DIRECTION.md without smuggling in a global clock.
4. **Modal/bisimulation characterization.** Krebs & Verbitsky relate universal-cover equivalence to two-variable counting logic; Yamashita & Kameda characterize anonymous computability by views and symmetricity. Is there an operational modal logic that exactly captures observer-relative equivalence for finite resource bounds and arbitrary intervention classes? How does adding interventions (rather than passive message passing) change the equivalence classes?
5. **Causal order beyond partial orders.** If indefinite causal order is admissible (process matrices, causaloids), what operational definitions of neighborhood/duration replace \(D(x,y)\), \(N_r\) and \(T_{\rm op}\)? Can one define a geometry on a process matrix or a quantum causal model that reduces to HKMM in the definite-order limit? Is definite causal order a requirement for generative computation or an emergent/selected feature? This is speculative and is flagged as such.
6. **Selection of geometric fabrics.** Since finite orders are dominated by non-manifold-like KR posets, what condition selects manifold-like causal fabrics? Is there a relation between operational requirements of sustained computation (e.g. stable distinguishable depth, locality, repair) and manifold-likeness, or is geometry an independent postulate? DIRECTION.md asks for viability/exclusion, not an evolutionary mechanism; operational constraints on \(T_{\rm op}\) and \(N_r\) are candidates for such exclusions.

### 5.3 Qualifications and failure modes of this analysis

- All continuum agreement statements assume smooth Lorentzian spacetimes and (for HKMM) FPD; they are not theorems about arbitrary discrete operational fabrics.
- Rideout–Wallden's 2-link/sphere-distance and s-link proposals are numerical/conjectural, and their curved-spacetime extension is explicitly left open; I do not treat them as established theorems.
- Müller's negative finite results concern a specific operationalization (uniform \(K\)-sample order statistics and \(d^-\)); they do not say that *every* conceivable operational data set fails to identify geometry, and his positive Theorems 2/6 identify conditions under which identification succeeds.
- Process-matrix results are conditional on local quantum theory and closed laboratories; they are not a general no-go theorem for all causal fabrics.
- Knuth–Bahreyni's derivation has strong coordination/linearity assumptions and does not determine the number of spatial dimensions.
- This report's Definitions 1.1–1.3 and Propositions 3.1–3.2 are a working formalization, not a complete general theory; in particular I have not given a category-theoretic account of compositions of protocols, nor a formal definition of generative computation.

---

## 6. Primary-source ledger (exact citations, URLs, theorem/page locations)

Consultation levels: **[full]** = read the relevant full text in this session; **[abs]** = read the arXiv/journal abstract only; **[via]** = statement taken from a primary author's survey or a peer-reviewed review that cites the original; original not accessible here.

1. **D. B. Malament (1977).** "The class of continuous timelike curves determines the topology of spacetime." *J. Math. Phys.* 18(7):1399–1404. DOI 10.1063/1.523436. [via: theorem statement and hypotheses verified in Malament's own survey Prop. 15, p. 45, and Surya (2019) Theorem 1, p. 9; paywalled original not read.]
2. **D. B. Malament, "Classical Relativity Theory" (survey).** PDF at https://sites.socsci.uci.edu/~dmalamen/bio/papers/GRSurvey.pdf. [full] Proposition 1 (conformal equivalence; pp. 5–6), Proposition 2 (projective equivalence; p. 6), Proposition 3 (equal timelike lengths \(\Rightarrow\Omega=1\); p. 8), Proposition 15 (causal isomorphism \(\Rightarrow\) conformal isometry; p. 45), counterexample discussion (p. 44), footnote 65 (conformal freedom).
3. **S. W. Hawking, A. R. King & P. J. McCarthy (1976).** "A new topology for curved space–time which incorporates the causal, differential, and conformal structures." *J. Math. Phys.* 17(2):174–181. DOI 10.1063/1.522874. Caltech record https://authors.library.caltech.edu/records/6apqj-ep466. [abs]
4. **O. Parrikar & S. Surya (2011).** "Causal Topology in Future and Past Distinguishing Spacetimes." *Class. Quantum Grav.* 28:155020. arXiv:1102.0936. [abs] Claims: for FPD spacetimes causal structure determines manifold dimension; HKMM applies more generally than strong causality; causal topology strictly finer than Alexandrov.
5. **L. Bombelli, J. Henson & R. D. Sorkin (2009).** "Discreteness without symmetry breaking: a theorem." *Mod. Phys. Lett. A* 24:2579–2587. arXiv:gr-qc/0605006. [abs + via Surya Theorem 2, p. 22] No equivariant measurable direction map even locally; no intrinsic finite-valency graph consistent with Lorentz invariance.
6. **S. Surya (2019).** "The causal set approach to quantum gravity." *Living Rev. Relativ.* 22:1. DOI 10.1007/s41114-019-0023-1. arXiv:1903.11544. [full PDF sections] Theorem 1 (HKMM) p. 9; Theorem 2 (BHS) p. 22; Kleitman–Rothschild p. 20; §4.1 dimension estimators pp. 27–30 (Myrheim–Meyer ordering fraction eq. (14); fluctuations and Abajian–Carlip small-volume dimension 2 p. 28); §4.3 geodesic distance pp. 31–33 (longest chain; Brightwell–Gregory bounds eqs. (21)–(22); naive spacelike distance failure p. 32; Rideout–Wallden predistance p. 33; Eichhorn et al. induced distance p. 33); O-Hauptvermutung p. 26.
7. **D. P. Rideout & P. W. Wallden (2009).** "Spacelike distance from discrete causal order." *Class. Quantum Grav.* 26:155013. arXiv:0810.1768. [full] §II.1 volume distance eq. (2.2); §IV Definitions 1–8 (n-links, \(l_g\), \(l_s\)); §IV p. 15–16 dimension heuristic; §V.A 2-link distance steps 1–5; §VI.A Definition 9 (s-links); §VII conclusions p. 30 (Hauptvermutung statement; full geometry recovery future work); caveats on curvature pp. 29–30.
8. **G. Brightwell & R. Gregory (1991).** "The structure of random discrete space-time." *Phys. Rev. Lett.* 66:260–263. [via Surya pp. 31–32 and Rideout–Wallden] Longest-chain scaling and naive spacelike distance.
9. **A. Eichhorn, S. Surya & F. Versteegen (2019).** "Induced spatial geometry from causal structure." *Class. Quantum Grav.* 36:105005. arXiv:1809.06192. [abs] One-parameter mesoscale family from causal order + local volume element; approaches continuum induced distance for \(\ell_{\rm disc}\ll\ell\ll\ell_K\).
10. **O. Müller (2025/2026).** "On the Hauptvermutung of Causal Set Theory." arXiv:2503.01719v4. [full HTML] Theorem 1 (existence of volume-law sequences), Theorem 2 (countable Hauptvermutung true), Theorem 3 (finite Hauptvermutung wrong for \(d^-\); TV-close \(C_K\), \(d^->D\)), Theorem 4 (Planck-scale uniform subsequence), Theorem 5 (finite vacuum Hauptvermutung wrong for \(d^-\); flat cylinders), Theorem 6 (Planck-scale uniform Hauptvermutung true for \(d^\times\)).
11. **N. Madsen (2026).** "On the Uniqueness of Embeddings of Causal Sets." arXiv:2607.05840. [abs] Well-conditioned embeddings into two manifolds imply \(\varepsilon\)-approximate isometry; \(\varepsilon\to0\) at high density.
12. **M. Yamashita & T. Kameda (1996).** "Computing on anonymous networks, Part I: Characterizing the solvable cases." *IEEE Trans. Parallel Distrib. Syst.* 7(1):69–89 (preprint PDF at https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf). [full PDF] Definition 1 (view) §3.1; Lemma 3 (Norris) p. 10; Lemma 4; Lemma 5 (view normalization); Definition 2 (symmetricity); §7 and Theorem 22 p. 34 (common covering iff isomorphic universal coverings); r-regular remark p. 35; Theorem 23 (topology recognition sufficient condition); FIND-TOPOLOGY unsolvability under known size.
13. **D. Angluin (1980).** "Local and global properties in networks of processors." *Proc. 12th ACM STOC*, pp. 82–93. DOI 10.1145/800141.804655. [via Yamashita & Kameda §7, citing Theorem 5.6] Graphs with a finite common covering are indistinguishable.
14. **N. Linial (1992).** "Locality in distributed graph algorithms." *SIAM J. Comput.* 21(1):193–201. DOI 10.1137/0221015. [full] Model/locality p. 194; Theorem 2.1 p. 195 (MIS/3-coloring lower bound \( \frac12(\log^* n-3)\)); Theorem 3.1 p. 198 (tree coloring lower bound).
15. **A. Krebs & O. Verbitsky (2015).** "Universal covers, color refinement, and two-variable counting logic: Lower bounds for the depth." arXiv:1407.3175. [abs] \(T(n)=(2-o(1))n\); color refinement \((1-o(1))n\) rounds; 2-variable counting logic quantifier depth \((1-o(1))n\).
16. **K. H. Knuth & N. Bahreyni (2014).** "A potential foundation for emergent space-time." *J. Math. Phys.* 55:112501. arXiv:1209.0881. [full PDF] §III chain valuation and interval length eq. (13); §IV chain projection; §V coordinated chains; §VI interval pair; §VII Minkowski interval scalar and Lorentz pair transform (eqs. (112)–(114)); Conclusions pp. 21–23 (coordination and linearity are critical; spatial dimension unconstrained; \(N\)-chain construction gives \(N-1\) dimensions).
17. **G. M. D'Ariano & A. Tosini (2010, 2013).** "Space-time and special relativity from causal networks," arXiv:1008.4805; "Emergence of Space-Time from Topologically Homogeneous Causal Networks," arXiv:1109.0118 (publ. *Stud. Hist. Phil. Mod. Phys.* 44 (2013)). [abs] Metric as pure event counting; generally \(d=1\) spatial dimension, extends to \(d>1\) for special causal networks; Einsteinian protocol and observer-dependent coarse-graining in 1+1.
18. **M. P. Müller & L. Masanes (2013).** "Three-dimensionality of space and the quantum bit: an information-theoretic approach." *New J. Phys.* 15:053040. arXiv:1206.0630. [abs] Minimal direction information + continuous reversible evolution \(\Rightarrow d=3\) and two-qubit quantum theory; observers infer local spatial geometry from probabilities.
19. **O. Oreshkov, F. Costa & Č. Brukner (2012).** "Quantum correlations with no causal order." *Nature Communications* 3:1092. arXiv:1105.4464. [full relevant sections] Causal inequality \(p_{\rm succ}\le3/4\) (eq. (2)); quantum violation \((2+\sqrt2)/4\); process matrix conditions (4)–(5); causal separability (6); causal structure as partial order (Appendix A).
20. **L. Hardy (2007).** "Towards quantum gravity: a framework for probabilistic theories with non-fixed causal structure." *J. Phys. A* 40:3081. arXiv:gr-qc/0608043. [abs] Physical compression; causaloid; no fixed causal structure.
21. **G. Chiribella, G. M. D'Ariano & P. Perinotti (2011).** "Informational derivation of quantum theory." *Phys. Rev. A* 84:012311. arXiv:1011.6451. [abs] Five informational axioms plus purification; distinguishability primitive.
22. **T. S. Verma & J. Pearl (1990).** "Equivalence and synthesis of causal models." *Proc. 6th UAI*, pp. 220–227. arXiv:1304.1108. [full PDF] Equivalence definition (no distinguishing experiment, p. 220); Theorem 1 (DAG equivalence: same links and uncoupled head-to-head nodes, p. 222); Theorem 2 (embedded models, p. 224); spurious-independence caveat (p. 225).
23. **P. A. LeMaitre & T. R. Perche (2026).** "Spacetime Emergence in the Memory of a Learning Agent." arXiv:2611.03596. [abs] RL agent learns null structure of Minkowski spacetime in a supplied world from quantum mutual information; external reconstruction of causal structure.
24. **Helstrom (1976); Nielsen & Chuang (2000), §9.2.2.** Binary state discrimination and trace-distance operational meaning: equal-prior optimal success \((1+D)/2\), error \((1-D)/2\). [standard textbook statement verified in secondary sources; used only as the quantum specialization of Definition 1.2.]

*No claims of novelty are made for Definitions 1.1–1.3 or Propositions 3.1–3.2; they are an explicit working formalization for cross-comparison.*
