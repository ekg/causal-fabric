# Unexpected Foundations: Six Unconventional Mathematical Approaches to the Necessary Spacetime of Computation

**Lane:** inaugural cycle — "unexpected approaches" (fresh-perspective investigator).
**Inputs read:** `NECESSARY_SPACETIME_PROGRAM.md` and the central question / foundational commitments in `manuscript_necessary_spacetime.md`. Nothing else. Per instructions, no prior causal-fabric rounds, no other inaugural memos, no inherited internal theory were consulted. This memo is therefore written as if the central question were posed for the first time. Where the brief itself summarizes prior corpus results, that summary is cited as *brief-reported*, not independently audited.
**Status of this document:** proposal memo. Definitions are offered for adoption; no computational results or proofs are claimed here. Speculation is explicitly labeled.
**File scope:** this file only; no other file was edited.

---

## 0. What "standard" means, and what an unconventional foundation must attack

The central question — *what properties of spacetime can be deduced from the computations that must occur within it?* — already has a standard family of answers in the literature, and each member of that family smuggles in geometry through the same two moves:

1. **Supply a primitive relational substrate** (a causal order in causal set theory; a hypergraph in the Wolfram model; a lattice and update rule in cellular automata; a tensor network in tensor-geometry approaches), then
2. **Define geometry as an asymptotic statistic of that substrate** (graph distance as metric, growth exponent as dimension, sprinkling density as volume).

This is construction-first, not necessity-first. The substrate is posited, and its arbitrary features can leak into the "derived" geometry. The foundational commitments of this program (no primitive global clock, no background lattice/metric/dimension/foliation, hidden coordination must be exposed) forbid move (1) in its naive form — so an unconventional foundation should make *necessity, obstruction, or optimality* — not construction — the source of every geometric token.

A second, quieter standard assumption deserves attack: **time is a line**. Nearly every formalism represents "when" as a single linear parameter (an index, a tick, a coordinate). The commitments say time is accumulated irreversible dependency. Six proposals below each either derive the line from something else, or replace it with a field, a measure, a charge, or a growth exponent.

Citations below mark exactly what is established literature, what would be independent rediscovery if developed, and what is a genuinely new formulation. All URLs were retrieved and checked during this investigation (see §10).

---

## 1. Approach A — Tropical causal action: lightcones as tie loci, time rate as a min-plus eigenvalue

**Origin field:** tropical / idempotent mathematics, max-plus algebra of discrete-event systems.

**Established prior art.** Maslov dequantization: the map $a \oplus_h b = h\log(e^{a/h} + e^{b/h})$ converges, as $h \to 0^+$, to the max-plus operation $\max(a,b)$, so max-plus algebra is a "classical limit" of ordinary arithmetic (Litvinov, in the EMS activity report https://ems.press/content/serial-article-files/46143; Maragos, Charisopoulos & Theodosis, *Tropical Geometry and Machine Learning*, https://doi.org/10.1109/jproc.2021.306.238, 2021). Max-plus spectral theory: for a matrix $A$ over $(\mathbb{R} \cup \{-\infty\}, \max, +)$, the eigenvalue of $A \otimes x = \lambda \otimes x$ equals the maximum mean weight of a circuit of the precedence digraph, the circuits attaining it are *critical circuits*, and the eigenvalue is the long-run cycle time of the discrete-event system (Baccelli, Cohen, Olsder & Quadrat, *Synchronization and Linearity*, https://www.rocq.inria.fr/metalau/cohen/SED/book-online.html; overview: https://encyclopediaofmath.org/wiki/Discrete_event_system). Tropical geometry ties algebraic varieties to combinatorial bend loci (Viro's "log-glasses", cf. https://doi.org/10.1109/jproc.2021.306.238).

**Fresh definitions (proposed, for the program to adopt or attack).**

- Let a computation's **dependency digraph** $G=(V,E,w)$ have integer edge weights $w(e) \ge 0$ counting consumed irreversible resources (transmissions, state commitments). This must be behavior-derived, not stipulated (see audit).
- The **tropical action** of an execution path $\pi = e_1 e_2 \cdots e_k$ is $S(\pi) = \sum_i w(e_i)$, and the *cost-to-realize* from event $u$ to event $v$ is the min-plus matrix power: $d_\oplus(u,v) = (A^{\oplus \, k})_{uv} := \min_{\pi: u \leadsto v} S(\pi)$ over paths of any length.
- **Tropical lightcone** $\mathcal{L}(u)$ of an event $u$: the *bend locus* — the set of $v$ such that two or more distinct optimal paths $u \leadsto v$ exist with equal minimal action, i.e., the tropical hypersurface of the "action polynomial" $f_u(x) = \bigoplus_{\pi: u \leadsto v} x^{S(\pi)}$ read tropically. Points strictly inside one optimal strategy's basin are *not* structurally distinguished; only ties are.
- **Rate of time** $\rho(G)$: the min-plus (or max-plus, dual) eigenvalue = critical circuit mean. For acyclic dependency structures this is undefined — no periodic regime, no intrinsic rate — which is itself a *prediction*: only computations with feedback loops possess an endogenous clock rate.
- **Emergent dimension**: the dimension of the Newton polytope of the behavior's action polynomial (integer exponent vectors; all arithmetic exact).

**Why it might overturn standard assumptions.** In this picture the lightcone is not a primitive of geometry: it is the locus where *alternative optimal schedules tie*. Spacetime structure appears exactly where a universe cannot decide, cheaply, how to realize the behavior — geometry as decision-theoretic indecomposability. The rate of time is an eigenvalue, i.e., a derived spectral invariant of feedback, not a stipulated tick; systems without cycles have no common time rate, making "no global clock" a *theorem-shaped target* rather than a commitment. If this works, "space" is what remains after all one-sided optimal strategy basins are collapsed.

**Concrete finite tests (exact, executable in the lab).**

- T1: for all dependency digraphs with $|V| \le 8$ and integer weights in $\{0,1,2\}$, compute min-plus powers exactly (integer arithmetic) and enumerate optimal paths; classify pairs $(u,v)$ by number of optimal paths. *Hypothesis (speculation, falsifiable):* two events in the same realization can be separated by a communication constraint iff they lie on a tie locus or opposite sides of one.
- T2: run Karp's maximum-cycle-mean algorithm (exact rationals) on weighted dependency digraphs of small machines with feedback; test whether $\rho$ predicts the steady-state throughput of independently executed realizations (prediction-before-reveal protocol: predict $\rho$ from behavior description, then measure executions).
- T3: compute Newton polytopes of small behavior polynomials with integer exponents; test whether polytope dimension correlates with the minimal number of components of any lossless realization (brief-reported prior corpus has such realization data, unverified here).

**Risks and hidden assumptions (audit).**

- *Hidden clock:* edge weights are costs in a common unit. If "action" is not derived from observable resource consumption, a unit of time is smuggled in through the weights. The approach must *define* $w$ from behavior, or it re-installs the global clock it claims to remove.
- Additivity of cost along paths is a synchronization discipline (resources consumed serially); concurrent consumption may need a *superadditive* refinement, and tropical geometry then breaks.
- Dequantization discards phases: any interference-like computational behavior is invisible in this model.
- Known-math risk: much of this is assembled from established max-plus/tropical machinery; the *lightcone-as-tie-locus* reading is the genuinely new formulation, and it might collapse to shortest-path metrics (then the approach is rediscovery of weighted-causal-set distance, not a new foundation).

---

## 2. Approach B — Scheduling cohomology: the hidden global clock is a cohomology class

**Origin field:** sheaf-theoretic contextuality in quantum foundations; presheaf models of concurrency.

**Established prior art.** Abramsky–Brandenburger recast contextuality/nonlocality as failure of local sections to glue to a global section of an event sheaf (*The sheaf-theoretic structure of non-locality and contextuality*, https://iopscience.iop.org/article/10.1088/1367-2630/13/11/113036). Abramsky, Mansfield & Barbosa (*The Cohomology of Non-Locality and Contextuality*, arXiv:1111.3620, https://arxiv.org/abs/1111.3620) built a Čech-cohomological obstruction: a supported local section determines a class in relative Čech cohomology; nonzero class certifies contextuality. **Documented caveat:** the obstruction is a *sufficient witness, not a complete test* — some contextual models have zero obstruction (stated in that paper). Presheaf/category models of concurrency (Winskel and others) are established separately.

**Fresh definitions (proposed).**

- For a dependency poset $P$ (events, order = irreversible dependency), a **context** is a maximal antichain $A \subseteq P$: a maximal set of pairwise non-dependent events, i.e., a candidate spacelike slice. Let $\mathcal{A}(P)$ be the antichain cover.
- The **timing sheaf** $\mathcal{T}$: over each context $A$, the group (for exactness: a finite-field vector space, or $\mathbb{Z}^A$) of *admissible local timing assignments* — functions $A \to$ (commensurable resource offsets) consistent with all pairwise dependencies *within the downsets generated by $A$*; restriction maps forget events.
- A behavior is **locally schedulable** if every context has a nonempty admissible timing assignment, and **globally clock-free-schedulable** if these local assignments glue to a global section over all of $\mathcal{A}(P)$.
- The **clock charge** $[\kappa] \in \check{H}^1(\mathcal{A}(P); \mathcal{T})$ is the Čech class of a system of local assignments. $[\kappa] = 0$ iff a clock-free scheduler can be assembled from local data alone; $[\kappa] \neq 0$ quantifies coordination that *must* be supplied as an extra physical resource.

**Why it might overturn standard assumptions.** The standard move treats synchronization as an implementation detail to be declared or apologized for. Here it becomes a *measurable topological charge*: impossibility results ("this behavior cannot be realized without a shared clock / shared memory / a coordinator") become cohomological computations with exact finite coefficients, and the commitment "no primitive global clock" acquires teeth — it becomes the derived statement *the clock charge of the behavior vanishes*. It also cleanly separates the six notions the brief demands be distinguished (causal order, logical dependence, physical communication, observation, synchronization, representation) as different sheaf assignments over the same antichain base.

**Concrete finite tests (exact, executable).**

- T1: enumerate dependency posets with $|P| \le 6$; build the antichain cover; compute $\check{H}^1$ over $\mathbb{F}_2$ and $\mathbb{F}_3$ by exact linear algebra. *Hypothesis:* $H^1 \neq 0$ occurs exactly for behaviors whose realizations provably need shared coordination state (test against known small distributed machines).
- T2: perturbation experiment — add one communication edge and one dependency edge; measure how the class changes. *Falsifiable prediction:* adding physical communication can kill a class; adding only logical dependency cannot.
- T3: completeness census — because the witness is known incomplete in the quantum setting (documented above), exhaustively find the smallest behavior with $H^1 = 0$ that still requires global coordination; a complete invariant for this scheduling problem would be a genuine mathematical advance beyond the contextuality literature.

**Risks and hidden assumptions (audit).**

- *Cover dependence:* Čech cohomology depends on the cover; $\mathcal{A}(P)$ (all maximal antichains) is canonical, but the proof that it computes the limit (true Čech = sheaf cohomology for paracompact bases) has no automatic finite analog — a real technical gap.
- The sheaf assignment $\mathcal{T}$ must be behavior-derived; if admissible timings are stipulated by hand, the class is manufactured, not discovered.
- Abelian coefficients may miss obstructions that live in nonabelian scheduling symmetries (pointers: nonabelian cohomology, Giraud/gerbes).
- *Hidden geometry:* choosing antichains as "contexts" presumes an order-theoretic notion of spacelike — that is fair (it is derived from dependency), but the *group structure* of timings is an additive resource convention, again a soft clock.

---

## 3. Approach C — Thermographic time: combinatorial-game temperature as an endogenous clock rate

**Origin field:** combinatorial game theory (CGT).

**Established prior art.** Conway's *On Numbers and Games* and Berlekamp–Conway–Guy's *Winning Ways* develop thermographs: two "walls" rising from the number line that close together as the tax (cost of moving) increases and meet where the position stops being contested; the temperature of a position is its urgency (Berlekamp, *Temperatures of Combinatorial Games*, https://math.berkeley.edu/~berlek/pubs/temperatures-combinatorial-games.pdf; accessible exposition: https://www.combinatorial-game-theory.com/essays/reading-a-thermograph/). Rigorous modern foundations: Bando, Ken, Morikawa et al., *Foundations of Temperature Theory*, arXiv:2009.02876, https://arxiv.org/abs/2009.02876. Exact/algorithmic computation: Zhang & Müller, *TDS+*, AAAI 2015, https://doi.org/10.1609/aaai.v29i1.9363. **Adjacent recent preprint (unreviewed, 0 citations at retrieval):** Rosa, *The Conway Machine: A Game-Valued Model of Computation*, Zenodo, published 2026-04-23, https://doi.org/10.5281/zenodo.19707690 — a Turing-machine-like model whose tape cells hold combinatorial games and which branches on Conway's outcome classes. That is *not* the proposal below (no temperature-as-time reading there), but the lane must track it for overlaps.

**Fresh definitions (proposed).**

- Model a distributed computation as a **disjunctive sum** $G = G^{(1)} + \cdots + G^{(m)}$ of component games: component $i$'s local irreversible actions are its moves; Left = the component's own progress; Right = the environment's counter-moves (adversarial scheduling). Well-foundedness (termination) is required — see risks.
- **Urgency field**: $\theta(i) = t(G^{(i)})$, the CGT temperature of component $i$ (a dyadic rational, computable exactly).
- **Endogenous clock-rate hypothesis (speculative, the core bet):** absent any external tick, the relative rate at which a universe *must* process component $i$ is proportional to $\theta(i)$. Components with temperature $0$ or infinitesimal ("cold" positions) are **freely reschedulable**: their interleaving cannot affect observable behavior.
- **Causal obligation = zugzwang**: a component whose every option worsens its outcome is *obligated* — the analog of timelike stress; **derived simultaneity**: two components at thermographic equilibrium (equal residual temperature after cooling by common $\tau$) are as close to "simultaneous" as any clock-free universe can say.
- **Accumulated time**: the mast height / mean value drift of a cooled component measures irreversible progress, giving "amount of time that has passed for that component" with no global clock at all.

**Why it might overturn standard assumptions.** Time stops being a line and becomes a *field* (urgency per component), with a scalar global time emerging only at thermograph equilibrium. The standard assumption "all sites share a clock rate, and scheduling is free" is replaced by a derived, heterogeneous rate structure with a natural notion of which events any universe — even a minimally resourced one — would order robustly. If correct, it is the first quantitative answer to "where does the rate of time come from?" that needs no physics beyond game structure.

**Concrete finite tests (exact, executable).**

- T1: encode small distributed computations (token-sliding races, bounded producer–consumer with a forced-move structure) as sums of explicit component games; compute exact thermographs (all values are dyadic rationals — exact arithmetic).
- T2: *blinded scheduling experiment:* simulate clock-free greedy schedulers (always fire the move of maximal thermographic urgency, temperature-discovery style) on sums; predict completion orders from thermographs *before* running; compare against uniform-rate and random baselines. Success metric: rank correlation of predicted vs. observed event order.
- T3: *falsification test of the reschedulability claim:* for every component pair with temperature 0, enumerate all interleavings and check observable-behavior invariance; a single counterexample kills the hypothesis and is a discovery under program rules.
- T4: check the **composition law**: measure $t(G^{(i)} + H)$ vs $t(G^{(i)})$ — temperature of a sum is *not* in general the max of component temperatures; quantify how far a global "temperature field" survives composition (this is the approach's weakest joint; attack it early).

**Risks and hidden assumptions (audit).**

- CGT requires well-founded games: nonterminating computations are outside the standard theory (transfinite or loopy-game variants exist but are less developed). The approach may only see terminating universes — a serious scope restriction the program must state plainly.
- The two-player convention is artificial for $m$ components; many-player CGT exists but the clean temperature theory is two-player. The Left/Right mapping above must be validated, not stipulated.
- "Urgency = rate of time" is an identification hypothesis, not a theorem; it could fail empirically (T2) while CGT remains true.
- *Hidden clock:* CGT cooling parameter $\tau$ (the "tax") is a global exchange rate between value and time — the very thing a clock-free theory must not import for free. Candidate discharge: derive $\tau$ from a resource account (e.g., energy per action), or prove predictions are $\tau$-invariant over a range.

---

## 4. Approach D — The scheduler continuum: spacetime as the measure algebra of admissible timings (order polytopes)

**Origin field:** polyhedral combinatorics of posets.

**Established prior art.** For an $n$-element poset $P$, Stanley's order polytope $\mathcal{O}(P) = \{x \in [0,1]^P : x_i \le x_j \text{ whenever } i \le_P j\}$ satisfies $\mathrm{Vol}(\mathcal{O}(P)) = e(P)/n!$ where $e(P)$ = number of linear extensions (Stanley, *Two Poset Polytopes*, 1986, https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Stanley/stanley.posetpolytopes.pdf; summary: https://mathworld.wolfram.com/OrderPolytope.html). Counting linear extensions is #P-complete (Brightwell & Winkler, *Counting Linear Extensions*, Order 8 (1991) 225–242, https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/BrightwellGraham/brightwelllinext.pdf).

**Fresh definitions (proposed).**

- Given a behavior and its derived dependency poset $P$, define the **physical time ensemble** to be $\mathcal{O}(P)$ with the uniform (Lebesgue, i.e., rational-volume) measure. A point of $\mathcal{O}(P)$ is one admissible assignment of real "moments" to events consistent with all irreversible dependencies — a full foliation of the computation.
- **Intrinsic time** of event $v$: $\tau(v) = \mathbb{E}[x_v]$ under the uniform measure = the mean position of $v$ in a uniformly random linear extension (a rational number exactly computable for small $n$ by enumeration).
- **Temporal indeterminacy**: $\sigma^2(v) = \mathrm{Var}[x_v]$; **spacelikeness** of $(u,v)$: positive covariance $\mathrm{Cov}(x_u, x_v)$ — two events rise and fall together across *all possible universes*.
- **Hidden foliation**: the standard error of choosing *one* execution trace — the polytope point — and calling it "the" time of the computation. The theory's first law: *a computation is not a point in time but a measure on admissible times.*
- **Temporal resolution cost**: since $e(P)$ is #P-complete to count, exactly localizing an event's intrinsic time is computationally hard; hardness of temporal localization is proposed as an information-theoretic principle of clock-free universes.

**Why it might overturn standard assumptions.** Every standard formalism picks a schedule (an interleaving, a foliation, a tick sequence) and attributes structure to it. The ensemble-first inversion attributes structure only to what is common to *all* admissible timings, with the whole measure — not any single line — as the primitive object. "Time" becomes a probability object whose statistics (means, covariances, the exact rational volume $e(P)/n!$) are physical observables of the behavior, and the #P-completeness of $e(P)$ becomes a *physical law candidate*: temporal localization is intrinsically expensive. It also gives a fresh handle on the brief's inverse problem: universes (realizations) that induce the same dependency poset are *measure-equivalent*; those that induce different posets with equal static descriptions (a brief-reported prior phenomenon in the corpus, unverified here) should differ measurably in $e(P)$, $\tau$, or $\sigma^2$.

**Concrete finite tests (exact, executable).**

- T1: for all dependency posets with $n \le 8$: compute $e(P)$ exactly (integer enumeration), verify $\mathrm{Vol} = e(P)/n!$ as exact rationals (independent check of Stanley's formula inside our own lab), and tabulate $\tau(v), \sigma^2(v), \mathrm{Cov}$ as exact rationals.
- T2: *discriminator test:* take pairs of behaviors with identical static description but different realization requirements (the brief reports such pairs exist in the prior corpus — independent re-verification required); test whether intrinsic-time statistics separate them.
- T3: compositionality: verify $\mathcal{O}(P \sqcup Q) = \mathcal{O}(P) \times \mathcal{O}(Q)$ and quantify how sequential composition (ordinal sum) collapses covariance — a derived "causal connection" purely from ensemble geometry.

**Risks and hidden assumptions (audit).**

- *Hidden clock, the big one:* the uniform measure on linear extensions is a *choice* — a democratic prior over schedulers. It has no resource justification unless one is derived (e.g., max-entropy subject to stated resource constraints). The approach must either derive the measure or carry it as a declared specialization.
- #P-hardness caps scale; the exact lab is limited to $n \lesssim 10$–12 with naive enumeration (memoization helps; still fine for the inaugural lab).
- The dependency poset itself must be *derived from behavior*; if it is observed rather than inferred, the inverse problem is trivialized. Identifiability of $P$ is a standing risk for every order-based approach here.
- Ensemble-first view may be too weak to state impossibility results (measures are forgiving); it complements rather than replaces obstruction-based approaches (B).

---

## 5. Approach E — Space as matroid rank: representability as matter, minimal rank as the necessary dimension

**Origin fields:** matroid theory; information inequalities and network coding.

**Established prior art.** Matroid rank functions and entropy functions share the same shape (normalized rank: submodular, monotone, grounded); representable matroids obey further constraints, notably the Ingleton inequality; network-coding results connect matroid representability to the existence of vector-linear codes: Dougherty–Freiling–Zeger, *Networks, Matroids, and Non-Shannon Information Inequalities* (used the Vámos matroid to show Shannon-type inequalities alone miss capacity bounds), and matroid-to-network constructions where "network has a vector-linear solution over field $k$ iff the associated matroid has a corresponding multilinear representation over $k$" (overview at https://eceweb1.rutgers.edu/~csi/docs/MatroidalNet.pdf; DFZ paper: https://www.researchgate.net/publication/3086359_Networks_Matroids_and_Non-Shannon_Information_Inequalities; representable-polymatroid inequalities: https://arxiv.org/abs/0907.5030). Standard reference for matroid theory: Oxley's *Matroid Theory* (book, not re-verified here).

**Fresh definitions (proposed).**

- For a behavior $B$ over components $C = \{1, \dots, m\}$, define its **dependency polymatroid** $r: 2^C \to \mathbb{Z}_{\ge 0}$ by $r(S)$ = the minimal irreversible-resource cost (e.g., committed state bits, transmissions) that any realization must supply so that the components in $S$ can be jointly reconstructed/executed. (When only the joint/ marginal feasibility structure is known, take $r$ from the behavior's admissibility minors.) Submodularity must be *tested*, not assumed (see risks).
- A **universe of type $\mathbb{k}$** for $B$ is a representable polymatroid over field $\mathbb{k}$: vectors $v_1, \dots, v_m$ with $r(S) = \dim\,\mathrm{span}\{v_i : i \in S\}$ that factorizes $B$'s dependency polymatroid.
- **Necessary spatial dimension** of $B$ over $\mathbb{k}$: $\dim_{\mathbb{k}}(B) := \min \dim(\mathrm{span}\{v_1, \dots, v_m\})$ over all type-$\mathbb{k}$ universes, $+\infty$ if none exists.
- **Matter** = the field of representation. Two universes over different fields realizing the same behavior are *chemically different, behaviorally identical* worlds.
- **Geometric impossibility theorem** (the target class): a behavior $B$ such that $r$ violates Ingleton, or matches no representable matroid (non-Pappus / Vámos patterns), has *no linear spatial realization at all* — the analog, for computational spacetime, of "no manifold admits this metric."

**Why it might overturn standard assumptions.** Space stops being a container (lattice, manifold, graph) and becomes the *minimal linear structure in which a behavior's dependency polymatroid factors*. Dimension is then not topological but algebraic-minimal; changing the field of representation — a single discrete parameter — becomes the analog of changing the matter content of the universe; and the deep zoo of non-representability theory (Ingleton violations, non-Pappus, Vámos, non-Shannon inequalities) turns into a taxonomy of *impossible computational universes*. If productive, this would place information inequalities (Ingleton, Zhang–Yeung) in a new role: not peripheral entropy bookkeeping, but *laws of geometry* for behavior-bearing universes.

**Concrete finite tests (exact, executable).**

- T1: enumerate small machines (2–3 components, $\le 4$ local states); compute dependency polymatroids exactly (integer linear algebra / exact feasibility enumeration); test submodularity; flag any exchange-axiom failure (such a failure is a discovery and forces the polymatroid version).
- T2: exact representability census over $\mathbb{F}_2, \mathbb{F}_3, \mathbb{Q}$ for all polymatroids of small rank; search for behaviors representable over one field and not another. *Falsifiable claim:* such behaviors exist at small size; finding the smallest one is a concrete, replayable discovery with an exact certificate.
- T3: Ingleton-violation census: find the smallest behavior whose $r$ violates Ingleton; predicted consequence: no vector-linear spatial realization, hence any realization must be nonlinear (group-network-coded) — test by exhaustive nonlinear realization search for small sizes.

**Risks and hidden assumptions (audit).**

- Submodularity of $r$ is a *hypothesis about behaviors*; real dependency structures may violate it (the brief reports a prior counterexample to a related marginal-support factorization claim in the corpus — unverified here — so submodularity failures are plausible and would be discoveries, not noise).
- Linear representability is a strong modeling commitment; representable matroids are measure-zero among matroids, so *most* behaviors likely have no linear universe — the approach's success may hinge on the nonlinear (group-representable) generalization, which is thinner theory.
- Risk of rediscovery: without the computational-spacetime reading, T1–T3 collapse toward known network-coding territory (DFZ, matroidal networks). The new content must be the *dimension-as-minimal-representable-rank* and *matter-as-field* formulations.
- *Hidden geometry:* assigning each component one vector presumes components are the right "sites"; a behavior with no natural component decomposition needs a different interface.

---

## 6. Approach F — Dimension from commutators: growth degree of the admissible-move monoid

**Origin fields:** geometric group theory; sub-Riemannian geometry.

**Established prior art.** Bass–Guivarc'h formula: for a finitely generated nilpotent group $G$ with lower central series ranks $r_i = \mathrm{rank}_\mathbb{Z}(\gamma_i(G)/\gamma_{i+1}(G))$, ball growth satisfies $|B_G(n)| \asymp n^{D(G)}$ with **growth degree** $D(G) = \sum_i i \, r_i$ — e.g., the integer Heisenberg group has $r_1 = 2, r_2 = 1$, hence $D = 4$ although it is generated by two elements; $D$ is also called the *homogeneous dimension* (survey: https://people.cs.uchicago.edu/~laci/handbook/handbookchapter27.pdf#page=30; textbook notes: https://www.math.ucdavis.edu/~kapovich/EPR/ggt.pdf#page=531). Gromov's theorem: polynomial growth ↔ virtually nilpotent. The continuous analog is Carnot–Carathéodory (sub-Riemannian) geometry, where distance is infimum length of *admissible* curves only.

**Fresh definitions (proposed).**

- Fix a configuration set $X$ and a set $S$ of **admissible local moves** (the physical primitives a universe supplies: local state changes, point-to-point sends). The **move monoid** $M = \langle S \rangle$ acts partially on $X$.
- **Cost-to-happen** $d(a,b) := \min\{|w| : w \in S^*,\, a \cdot w = b\}$ (exact BFS; $\infty$ if unreachable). This is a discrete Carnot–Carathéodory distance: motion is only through admissible primitives.
- **Emergent dimension** of a universe = growth degree of balls in $(M, S)$: $\dim(M) := \deg$ of $|B_M(n)|$ (polynomial → that degree; exponential → "expansion universe", no spatial asymptotics).
- **Commutator directions:** elements of $\gamma_2 = [M, M]$ reachable only as commutators $s t s^{-1} t^{-1}$ are *directions that exist only through interaction* — each independent commutator layer at level $i$ contributes weight $i$ to dimension (Bass–Guivarc'h). The proposal's core bet: **effective spatial dimension of a computational universe is created by the depth and width of its interaction (commutator) structure, and jumps by integers when a new interaction pattern becomes available.**

**Why it might overturn standard assumptions.** Dimension is standardly primitive (lattice rank) or topological; here it is *dynamical-arithmetical*: an exponent of reachability under exactly the primitives the universe admits. This gives a mechanical, quantitative account of why interacting systems have more "room" than their parts: the Heisenberg computation on two generators lives in dimension 4, and the extra dimensions are precisely the commutators. It also makes testable predictions about *communication primitives*: adding one new primitive either leaves the growth degree unchanged (no new space) or jumps it by an integer (a new spatial dimension appears) — a combinatorial analog of phase transition in dimension, with no geometry ever supplied.

**Concrete finite tests (exact, executable).**

- T1: **exact Heisenberg benchmark:** compute ball sizes in the Heisenberg group over $\mathbb{F}_p$ (or the integral Heisenberg group with bounded exponents) by BFS with exact integer counting for small $n$; verify growth $\asymp n^4$ and the absence of $n^2$ behavior — an in-lab verification of Bass–Guivarc'h at small scale, with exact certificates.
- T2: monoid census: for small machines, build the move monoid Cayley graph exactly; classify growth (polynomial degree via rational growth series fitting on exact integer data; exponential via counting); compare behaviors that differ only in one communication primitive; test the integer-jump hypothesis.
- T3: universality probe: find the smallest machine whose move monoid is (i) virtually nilpotent (flat spatial universe), (ii) non-nilpotent polynomial-growth-free (exponential — expansion universe); compare their realization-cost profiles on identical behaviors.

**Risks and hidden assumptions (audit).**

- *Hidden clock, again:* unit word length presumes all primitives cost one tick — a uniform clock in disguise. Discharge: derive word cost from resource consumption, or treat cost as a vector and study multi-parameter growth (which breaks the single-dimension story — possibly the honest outcome).
- Bass–Guivarc'h applies to *nilpotent groups*; move monoids of real machines are rarely groups or nilpotent, so the formula is a guide, not a theorem, for monoids (monoid growth theory is much wilder).
- Growth degree is asymptotic; small systems never reach the regime — the exact lab must operate at scales where asymptotics are not yet valid, so claims must be carefully scaled.
- Generators acting on $X$ vs. abstract monoid: if two distinct words act identically on $X$, the *effective* growth (on $X$) can differ from the monoid's own growth; both notions must be tracked separately.

---

## 7. Further sparks (one-paragraph sketches for future lanes)

- **Hodge-decomposed time (temporal curl as irreversibility debt).** Treat each local dependency judgment "$u$ before $v$" as a pairwise comparison; flows decompose orthogonally into a gradient part (a globally consistent time) and a divergence-free curl part. Established tool: combinatorial Hodge theory / HodgeRank (Jiang, Lim, Yao & Ye, *Statistical Ranking and Combinatorial Hodge Theory*, https://doi.org/10.1007/s10107-010-0419-x, arXiv:0811.1067). Fresh application: *curl energy of a behavior's dependency flow = the amount of local temporal inconsistency any realization must spend resources to resolve.* Finite test: exact rational Hodge decomposition on dependency digraphs of small machines; correlate curl energy with extra synchronization cost across realizations. Hidden assumption: the symmetric Laplacian on an undirected scaffold, which quietly symmetrizes causality.
- **Ultrametricity as the signature of memory vs. space.** Established: ultrametric (strong-triangle) topology of spin-glass state space (Mézard, Parisi, Sourlas et al., *Nature of the Spin-Glass Phase*, PRL 52, 1156 (1984), https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.52.1156; p-adic physics survey: Dragovich et al., arXiv:1705.04758, https://arxiv.org/pdf/1705.04758). Fresh hypothesis: *storage-driven organization is necessarily ultrametric (tree of indirections); communication-driven organization is Archimedean; a diagnostic that separates the two in an unlabeled dependency structure separates memory from space.* Finite test: exact strong-triangle-inequality verification on dependency distances of small machines; clustering-tree extraction; tolerance-parameter sensitivity (ultrametricity is fragile — the tolerance is itself a hidden scale).
- **Poset dimension as the number of clocks an observer must carry.** Established: Dushnik–Miller order dimension (minimum number of linear orders intersecting to $P$). Fresh reading: $\dim(P)$ = the number of *independent macroscopic temporal axes* any embedded observer of a behavior with dependency poset $P$ must reconcile — a derived, exactly computable candidate for "how many time directions a universe has." Finite test: compute $\dim(P)$ for small dependency posets; compare with realization synchronization structure.
- **Epistemic spacetime.** Established: coordinated-attack-type results (common knowledge unattainable under unreliable communication) in the epistemic-logic literature. Fresh reading: define distance between sites as indistinguishability-chain length in an embedded observer's Kripke model; simultaneity ↔ common knowledge; then *spatial and temporal structure are both shadows of the knowledge modality.* Finite test: small multi-agent systems, exact epistemic-model enumeration, correlation of induced metrics with communication costs.

---

## 8. Cross-cutting synthesis

**What the six approaches share.** (i) *Necessity-first*: every geometric token (lightcone, clock rate, dimension, field of simultaneity) is defined as an invariant, obstruction, optimality locus, or ensemble statistic — never as supplied structure. (ii) *Finitely checkable*: all six admit exact small-system experiments in integer/rational/finite-field arithmetic, consistent with the program's laboratory standards. (iii) *Self-auditing*: each names its own hidden clock (cost units, uniform measure, cooling tax, word cost) — a discipline the program should adopt as a standing requirement: **every proposed foundation must ship with a hidden-clock audit.**

**Discriminators between approaches (which experiment decides what).** If behavior-relevant geometry is an *optimality phenomenon*, Approach A's tie loci predict realization constraints and Approach F's growth jumps track communication primitives. If it is an *obstruction phenomenon*, Approach B's classes and Approach E's non-representability certificates will be the load-bearing results. If it is an *ensemble phenomenon*, Approach D's statistics will separate behaviors that A/B/E treat as equivalent. Approach C is orthogonal: it predicts *rates and robust ordering*, which none of the others even attempts. The six are not competitors so much as probes of different facets; the program's generator/inference and blinded-prediction protocols (per the brief) can adjudicate them empirically.

**Contrast with the standard approaches.** Causal set theory posits the causal order plus discreteness and recovers geometry in a continuum limit (Bombelli–Lee–Meyer–Sorkin; Sorkin, *Causal Sets: Discrete Gravity*, arXiv:gr-qc/0309009, https://arxiv.org/abs/gr-qc/0309009; Surya review, https://link.springer.com/article/10.1007/s41114-019-0023-1). The Wolfram model posits a rewriting rule on a hypergraph and defines distance by shortest hyperpaths and dimension by growth (technical introduction: https://www.wolframphysics.org/technical-introduction/potential-relation-to-physics/the-structure-of-space/; Gorard, arXiv:2004.14810). Both are construction-first; all six proposals here are necessity-first and, crucially, none of them requires positing the substrate *and then* recovering geometry from it — the substrate itself is constrained (or reconstructed) by the behavior that must be realized in it. Any of the six, if it matures, would make a large fraction of the standard literature's assumptions (primitive order, supplied tick, unit costs, canonical schedule) into *derived or refuted* statements.

**What "necessary spacetime" would look like under each (one line each).** A: the tie locus of optimal dependency strategies; B: the zero-locus of the clock charge; C: the urgency field and its equilibrium; D: the covariance geometry of the scheduler ensemble; E: the minimal representable polymatroid of dependency; F: the growth-degree of the admissible-move monoid. None of these six objects is a manifold, a lattice, a metric space, or a foliation — which is precisely the point.

---

## Stage record

## Findings

- Six unconventional necessity-first foundations were formulated with formal definitions, overturn rationales, exact finite experiments, hidden-clock audits, and verified prior-art pointers: (A) tropical lightcones as optimal-strategy tie loci with min-plus eigenvalue time-rates; (B) Čech-cohomological clock charges on antichain contexts; (C) CGT temperature as an endogenous clock-rate field with zugzwang as causal obligation; (D) order-polytope time ensembles with #P-hard temporal localization; (E) matroid/polymatroid representability as matter and minimal representable rank as necessary dimension; (F) Bass–Guivarc'h growth degree of admissible-move monoids as emergent dimension. Four further sparks recorded (§7).
- Prior art was checked against primary sources with URLs; established components are separated from fresh formulations in every section. Notable adjacencies found and recorded: Abramsky–Mansfield cohomological contextuality (including its documented incompleteness), the Rosa 2026 "Conway Machine" preprint (unreviewed; distinct from but adjacent to Approach C), Brightwell–Winkler #P-completeness, the DFZ/Chan–Yeung matroidal-network results, the Bass–Guivarc'h formula (Heisenberg degree 4), Stanley's order-polytope volume formula.
- A cross-cutting discipline is proposed for program adoption: every foundation proposal must ship a **hidden-clock audit** naming where its time unit, cost unit, measure, or simultaneity convention enters.

## Surprises

- Several of the strongest candidate invariants already exist in outside fields with *no one having read them physically*: temperature (CGT) is an urgency field that no one seems to have used as a clock rate; the #P-completeness of counting linear extensions reads, physically, as an intrinsic cost of temporal localization; the Bass–Guivarc'h weighting $\sum i\,r_i$ reads as "dimension created by interaction depth." The novelty of this lane is mostly in the *physical reading* of established mathematics, which is exactly where an "unexpected foundations" lane should live.
- The hidden clock reappears in *every* approach in a different costume (cost units, cooling tax, uniform measure, word cost, timing-group structure). The recurring failure mode of clock-free theorizing is not assuming a clock but assuming a *common unit*. This is the sharpest single lesson of the memo.
- The mainline programs (causal sets, Wolfram model) supply geometry through the substrate they posit, which the foundational commitments here forbid; this gives the program a clean dialectical position against the standard literature, rather than mere incremental variation on it.

## Open questions

- Can any approach *derive* its cost/action units from observable behavior (discharging its own hidden clock)? This is the load-bearing open problem; T-level experiments above are all downstream of it.
- Is the Čech clock charge complete for scheduling obstructions over canonical antichain covers, or does a zero-class/no-coordination gap exist at small size (analog of the documented contextuality-witness gap)?
- Does a behavior exist, at computable small size, whose dependency polymatroid is representable over one field but not another (Approach E, T2)? Does one exist that violates Ingleton (E, T3)?
- Does CGT temperature predict clock-free scheduling order in blinded experiments (C, T2), and is the temperature of a sum controllably related to component temperatures (C, T4)?
- Do growth degrees of move monoids jump by integers exactly when communication primitives are added (F, T2), and does the monoid case retain any Bass–Guivarc'h-type structure at all?
- Do the ensemble statistics of Approach D separate behaviors with identical static descriptions but different causal requirements (D, T2)? If yes, which of the other five approaches explains *why*?

---

## 10. Sources consulted (retrieved and checked during this investigation)

1. Jiang, Lim, Yao & Ye, *Statistical Ranking and Combinatorial Hodge Theory* — https://doi.org/10.1007/s10107-010-0419-x ; preprint arXiv:0811.1067, https://arxiv.org/abs/0811.1067
2. Litvinov, Maslov dequantization context — https://ems.press/content/serial-article-files/46143
3. Maragos, Charisopoulos & Theodosis, *Tropical Geometry and Machine Learning* (Proc. IEEE 2021) — https://doi.org/10.1109/jproc.2021.306.238
4. Joswig & Schröter, *Parametric Shortest-Path Algorithms via Tropical Geometry* (Math. OR 2022) — https://pubsonline.informs.org/doi/10.1287/moor.2021.1199
5. Baccelli, Cohen, Olsder & Quadrat, *Synchronization and Linearity* (book online) — https://www.rocq.inria.fr/metalau/cohen/SED/book-online.html
6. *Discrete event system*, Encyclopedia of Mathematics (max-plus eigenvalue = critical circuit mean) — https://encyclopediaofmath.org/wiki/Discrete_event_system
7. Stanley, *Two Poset Polytopes* (1986) — https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Stanley/stanley.posetpolytopes.pdf
8. Brightwell & Winkler, *Counting Linear Extensions*, Order 8 (1991) 225–242 — https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/BrightwellGraham/brightwelllinext.pdf
9. *Order Polytope*, MathWorld — https://mathworld.wolfram.com/OrderPolytope.html
10. Berlekamp, *Temperatures of Combinatorial Games* — https://math.berkeley.edu/~berlek/pubs/temperatures-combinatorial-games.pdf
11. Bando, Ken, Morikawa et al., *Foundations of Temperature Theory* — arXiv:2009.02876, https://arxiv.org/abs/2009.02876
12. Zhang & Müller, *TDS+*, AAAI 2015 — https://doi.org/10.1609/aaai.v29i1.9363
13. Rosa, *The Conway Machine: A Game-Valued Model of Computation*, Zenodo preprint (2026-04-23, unreviewed) — https://doi.org/10.5281/zenodo.19707690
14. Abramsky et al., *The sheaf-theoretic structure of non-locality and contextuality* — https://iopscience.iop.org/article/10.1088/1367-2630/13/11/113036
15. Abramsky, Mansfield & Barbosa, *The Cohomology of Non-Locality and Contextuality* — arXiv:1111.3620, https://arxiv.org/abs/1111.3620
16. Dougherty–Freiling–Zeger / matroidal network constructions overview — https://eceweb1.rutgers.edu/~csi/docs/MatroidalNet.pdf ; DFZ paper — https://www.researchgate.net/publication/3086359_Networks_Matroids_and_Non-Shannon_Information_Inequalities
17. *Existence of new inequalities for representable polymatroids* — arXiv:0907.5030, https://arxiv.org/abs/0907.5030
18. Geometric group theory survey (Bass–Guivarc'h formula, growth) — https://people.cs.uchicago.edu/~laci/handbook/handbookchapter27.pdf ; also https://www.math.ucdavis.edu/~kapovich/EPR/ggt.pdf
19. Mézard, Parisi, Sourlas, Toulouse & Virasoro, *Nature of the Spin-Glass Phase*, PRL 52, 1156 (1984) — https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.52.1156
20. Dragovich, Khrennikov, Kozyrev et al., *$p$-Adic Mathematical Physics: The First 30 Years* — https://arxiv.org/pdf/1705.04758
21. Sorkin, *Causal Sets: Discrete Gravity* — arXiv:gr-qc/0309009, https://arxiv.org/abs/gr-qc/0309009
22. Surya, *The causal set approach to quantum gravity* (Living Reviews) — https://link.springer.com/article/10.1007/s41114-019-0023-1
23. Wolfram Physics Project technical introduction (structure of space, dimension characterizations) — https://www.wolframphysics.org/technical-introduction/potential-relation-to-physics/the-structure-of-space/ ; Gorard, arXiv:2004.14810, https://arxiv.org/abs/2004.14810

*All classifications of established vs. fresh are as of this memo's writing; the Rosa preprint in particular is unreviewed and adjacent rather than overlapping, but must be re-checked if Approach C is developed.*
