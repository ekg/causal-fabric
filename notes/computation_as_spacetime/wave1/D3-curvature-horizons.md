# D3 — Curvature, horizons, causal cones, symmetry, homogeneity and isotropy on a causal fabric

**Program lane:** D3 (intrinsic spacetime geometry). **Orientation record** (per `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md`): The question is which geometric predicates can be defined on a causal fabric without supplied geometry, which require additional data, and which, if any, are forced by coherent extended generative computation. Alternative readings considered: (i) geometry as supplied representation, (ii) geometry as recoverable invariant from an observer's access, (iii) geometry as intrinsic order-theoretic structure, (iv) geometry as an emergent/statistical continuum limit. Assumptions: a fabric is at minimum a set of events with a causal preorder/partial order; no manifold, metric, dimension, topology, clock, or lattice is assumed unless stated. A conceptual advance would be a sharp reconstruction/no-go hierarchy, not another count of theorems. A boundary result is a proof that a geometric predicate is not determined by order alone. A failure would be deriving curvature or Lorentzian structure from pure order without added scale/volume or continuity data. This report is deliberately negative on necessity: it records what is *not* forced and what added axioms are needed.

**Claim labels:** `[P]` primary-source statement (source read, with exact location given); `[D]` derived here or immediate mathematical consequence; `[I]` interpretation/assessment, not a theorem.

---

## 1. Minimal relational vocabulary

A causal fabric in the purely relational sense is a causal space in the sense of Kunzinger–Sämann ([P] Kunzinger & Sämann 2018, Def. 2.1): a set \(X\) with a preorder \(\le\) and a transitive relation \(\ll\;\subseteq\;\le\). In the discrete causal-set specialization one takes a locally finite partial order \((C,\preceq)\) ([P] Bombelli–Lee–Meyer–Sorkin 1987; [P] Dou & Sorkin 2003 §2; [P] Benincasa & Dowker 2010 §I). Nothing in Definition 2.1 assumes topology, dimension, metric, or a notion of speed.

Intrinsic order-theoretic constructions available with no extra data:

- futures and pasts \(J^+(x)=\{y:x\le y\}\), \(J^-(x)=\{y:y\le x\}\), and chronological futures/pasts \(I^\pm\) from \(\ll\);
- Alexandrov/order intervals \(I(x,y)=J^+(x)\cap J^-(y)\) (or \(I^+(x)\cap I^-(y)\) for \(\ll\));
- chains, maximal chains, causal depth (longest chain), and order dimension;
- in a locally finite poset, **links** \(x\prec y\) with \(I(x,y)=\{x,y\}\), i.e. cover relations. Local finiteness plus transitivity means the link relation generates the whole order ([P] Dou & Sorkin 2003 §2). The link graph is therefore a generating presentation of the order, not an additional geometric structure.

We distinguish throughout:

| Layer | Data | Example |
|---|---|---|
| supplied | coordinates, metric, dimension, frame, update schedule | external Minkowski grid |
| intrinsic | defined from \((C,\le)\) alone | \(J^\pm\), intervals, chains, order dimension, automorphism group |
| recoverable | defined from order plus a declared operational/statistical correspondence | Myrheim–Meyer dimension, BD curvature estimate, spacelike distance |
| emergent/statistical | limit of an ensemble or coarse-graining | Lorentz invariance of Poisson sprinklings |
| necessary | forced in every admissible realization of a behavior | not established for curvature/horizons/symmetry here |

---

## 2. Causal cones and signal propagation

### 2.1 Order cones are not light cones

For any \(x\), \(J^+(x)\) is an intrinsic **order cone** (causal reachability set). In a continuum Lorentzian spacetime, the *local* light cone is a tangent-space object, the boundary of the causal future of a point in a neighborhood; recovering it requires topology/differentiability and a cone structure. The chronology relation \(\ll\) is the interior of \(\le\) in a suitable distinguishing spacetime, but a general preorder need not have such an interior.

A pure order has **no finite-speed notion**. Reachability \(x\le y\) says only that some dependency chain runs from \(x\) to \(y\); it carries no cost, rate, or bound on the length of the chain. Calling \(J^+(x)\) a "signal cone" is therefore a category error unless one adds a propagation law or time-separation/resource datum. In particular, transitive reachability is monotone under adding relations; a speed limit is not.

The Lorentzian-length-space framework makes this added datum explicit ([P] Kunzinger & Sämann 2018):

- **Lorentzian pre-length space** (Def. 2.8): a causal space \((X,\ll,\le)\), a metric \(d\), and a lower semicontinuous \(\tau:X\times X\to[0,\infty]\) satisfying \(\tau(x,z)\ge \tau(x,y)+\tau(y,z)\) for \(x\le y\le z\), with \(\tau(x,y)=0\) if \(x\nleq y\) and \(\tau(x,y)>0\iff x\ll y\). The function \(\tau\) is the time-separation function and supplies the "cost"/duration missing from the order.
- Causal curves are locally Lipschitz curves with \(\tau(\gamma(t_1),\gamma(t_2))\ge L_\tau(\gamma|_{[t_1,t_2]})\), where \(L_\tau\) is defined via \(\tau\) ([P] KS 2018 §2.5). Thus a cone with finite propagation is already extra structure.
- **Lorentzian length space** (Def. 3.22): a locally causally closed, causally path-connected, localizable Lorentzian pre-length space, with intrinsic time separation \(\mathcal{T}(x,y)=\sup_\gamma L_\tau(\gamma)\) over future-directed causal curves from \(x\) to \(y\). Causally closed neighborhoods (Def. 3.4) are the minimal regularity device used to recover limit-curve and causality theorems.
- A **closed cone structure** on a differentiable manifold is an intermediate supply of local cones without a full Lorentzian metric; KS §5.2 treats it as a class of examples of Lorentzian length spaces.

**Conclusion [D]:** in the pure order, only order-cones and intervals exist. Local light cones, finite signal speed, and cone geometry are supplied or recovered structures; \(\tau\) (or an equivalent resource/time measure) is the minimal Lorentzian-type addition.

### 2.2 The discrete case: links, valency, and effective cones

In a causal set, links are the irreducible dependencies, but they are not a bounded-degree lattice neighborhood. In a Poisson sprinkling of \(n\)-dimensional Minkowski space with density \(\rho\), the nearest-neighbor hyperboloid has infinite spatial volume and hence infinitely many links in expectation; Bombelli–Henson–Sorkin prove:

> **Theorem 1** ([P] Bombelli, Henson & Sorkin 2009, §2): for \(n>1\) there is no measurable equivariant map from Poisson sprinklings \(\Omega\) to the unit future timelike hyperboloid \(\mathcal H\), i.e. no \(D:\Omega\to\mathcal H\) with \(D\circ\Lambda=\Lambda\circ D\) for all Lorentz transformations \(\Lambda\).
>
> Consequences ([P] ibid. §2): no equivariant preferred timelike or spacelike direction, no finite set of directions/reference frame, no preferred location, and **no finite-valency graph** can be associated to a sprinkling consistently with Lorentz invariance. A Poisson sprinkled set is "as homogeneous as it is isotropic" in the stated statistical/equivariant sense. The non-compactness of the Lorentz group is essential to the proof: an invariant probability measure on the hyperboloid is impossible, whereas a countably infinite set of directions (e.g. all sprinkled events in the future) is allowed.

Thus a naive "nearest-neighbor light cone" is not available in a Lorentz-invariant discrete fabric. Benincasa–Dowker's discrete operator instead uses **layers** \(L_i=\{y\prec x:n(x,y)=i-1\}\) where \(n(x,y)=|I(x,y)|-2\) ([P] Benincasa & Dowker 2010, eqs. (2)–(3)); these layers are nonlocal and approximate hyperboloids at proper-time depth of order the discreteness/nonlocality scale. Effective local cones are recovered only statistically/at a mesoscale, not as literal one-step adjacency.

### 2.3 Dimension as a recoverable, not intrinsic, geometric datum

For causal sets well approximated by sprinklings into \(\mathbb M^d\), the Myrheim–Meyer estimator uses the order interval and its cardinality: with \(N=|I|\) and \(R=\#\{(u,v)\,u\prec v\}\) the related-pair count, the ordering fraction \(R/\binom N2\) estimates a function of \(d\) ([P] Surya 2019 §4.1, eq. (18) and surrounding text; [P] Myrheim 1978; Meyer 1988 as cited there). This is an order-and-cardinality invariant, but its interpretation as spacetime dimension presupposes a manifold-like sprinkling correspondence and calibration \(\rho_c\). Without that correspondence it is merely a combinatorial statistic; no theorem forces a generic poset to yield an integer dimension.

Similarly, timelike distance can be sought from maximal-chain lengths, but spacelike distance is not directly encoded in the order: spacelike-related elements have no order relation, and one must borrow structure from common past/future; Rideout–Wallden propose a "2-link" construction and describe the difficulty explicitly ([P] Rideout & Wallden 2009, abstract and §1; [P] Surya 2019 §4.3). This is a sharp illustration that "distance" splits into order-recoverable and order-underdetermined components.

---

## 3. Curvature

### 3.1 Continuum: causal order fixes conformal structure, not scalar curvature

The central reconstruction theorem is the Hawking–King–McCarthy–Malament result. Exact statements read:

- **Hawking–King–McCarthy (1976):** for strongly causal spacetimes, existence of a chronological bijection is equivalent to the existence of a conformal isometry ([P] cited and summarized in Surya 2019 §2, p. 3 and KS 2018 §2.3; [P] bibliographic details HKM 1976, *J. Math. Phys.* 17(2), 174–181, DOI 10.1063/1.522874).
- **Malament (1977):** a chronological bijection between \(d\)-dimensional spacetimes that are both future and past distinguishing is a diffeomorphism preserving the metric up to a conformal factor for \(d>2\) ([P] Surya 2019, Theorem 2.1; [P] Malament 1977, *J. Math. Phys.* 18(7), 1399–1404, DOI 10.1063/1.523436; [P] Malament 2006 §3.3, Proposition 15 gives the same statement for relativistic spacetimes). Malament's own summary notes explicitly: "We know in advance that a causal isomorphism need not be a (full) isometry because conformally equivalent metrics \(g_{ab}\) and \(\Omega^2 g_{ab}\) on a manifold \(M\) determine the same relation \(\ll\). The best one can ask for is that it be a conformal isometry" ([P] Malament 2006 §3.3, footnote 65). The proposition fails if past or future distinguishingness alone is assumed ([P] ibid.).
- Adding clocks/proper times fixes the scale: if two conformally related metrics assign the same lengths to all timelike curves, then \(\Omega=1\) ([P] Malament 2006 Proposition 3; the caveat in footnote 18 is that a choice of units is built in). For strongly causal spacetimes, the time-separation function \(\tau\) completely determines the metric ([P] HKM 1976 as stated in KS 2018 §2.3, citing [MS08, Prop. 3.34] and [BEE96, Thm. 4.17]).

**Immediate no-go [D]:** no functional of the causal/chronological order alone can determine the scalar curvature \(R\), because the order is invariant under arbitrary smooth positive conformal rescalings \(\tilde g_{ab}=\Omega^2 g_{ab}\), while \(R\) is not. In \(n\) dimensions the standard conformal transformation is

\[
\tilde R=\Omega^{-2}\big[R-2(n-1)\Box\ln\Omega-(n-1)(n-2)(\nabla\ln\Omega)^2\big]
\]

([D], standard conformal transformation; e.g. Wald 1984 Appendix D, sign conventions as displayed). For \(n=4\) this is \(\tilde R=\Omega^{-2}[R-6\Box\ln\Omega-6(\nabla\ln\Omega)^2]\).

A clean physical counterexample [D]: on the common coordinate region \(\eta<0\), Minkowski \(ds^2=-d\eta^2+d\mathbf x^2\) and de Sitter in conformal coordinates \(ds^2=(H\eta)^{-2}(-d\eta^2+d\mathbf x^2)\) have exactly the same causal order (the conformal factor is positive), but \(R=0\) versus \(R=12H^2\). Therefore causal connectivity/order cannot distinguish flat from constant-curvature spacetime. In \(d>2\) the causal order does fix the conformal class and hence the conformally invariant mixed Weyl tensor ([P] Malament 2012, Proposition 1.9.7; [P] Malament 2006 Proposition 1); in \(d=2\) the Weyl tensor is absent/vanishing and local conformal structure carries no local curvature scalar. So the maximum order-only statement is: *Weyl/conformal class (for \(d>2\), under distinguishing hypotheses) is recoverable; Ricci/scalar curvature is not*.

### 3.2 Discrete causal sets: Benincasa–Dowker curvature is a continuum-limit estimator

Benincasa–Dowker define a one-parameter family of retarded operators on causal sets ([P] Benincasa & Dowker 2010, eqs. (2), (8)):

\[
B_k\phi(x)=\frac{4}{\sqrt 6\,l_k^2}\Big[-\phi(x)+\epsilon\sum_{y\prec x}f(n(x,y),\epsilon)\phi(y)\Big],
\quad \epsilon=(l/l_k)^4,
\]

with \(n(x,y)=|I(x,y)|-2\) and \(I(x,y)=\{z:y\preceq z\preceq x\}\). The sum involves the order and the **cardinalities** of intervals, not a local metric tensor. Their results [P]:

- for a sprinkling into 4D Minkowski space, the operator is Lorentz invariant but nonlocal and approximates \(\Box\) on fields varying slowly on the nonlocality scale \(l_k\) (mean; smearing controls fluctuations), eq. (5);
- for a sprinkling into a curved spacetime, the mean approximates \(\Box-\tfrac12 R\) as \(l_k\to 0\), provided the field varies slowly on \(l_k\) and the curvature radius \(r\gg l_k\) (eq. (12));
- the corresponding candidate action is an alternating sum of numbers of small order intervals: in 4D, \(\frac1\hbar S^{(4)}[C]=N-N_1+9N_2-16N_3+8N_4\), where \(N_i\) counts \((i+1)\)-element inclusive order intervals (eq. (14));
- the continuum limit is exact in an approximately flat region; general curved-spacetime convergence is nontrivial because of caustics, with numerical evidence supporting the Einstein–Hilbert limit (as reviewed in [P] Surya 2019 §4.5, eqs. (34)–(35)).

**Qualification [D]:** the BD scalar-curvature estimator is not an intrinsic local curvature of an arbitrary poset. It requires (i) a manifold-like sprinkling with density calibration, (ii) a chosen mesoscale \(l_k\) (or \(\epsilon\)), (iii) slow variation of fields and curvature radius much larger than \(l_k\), and (iv) ensemble averaging to control fluctuations. Applied to a generic combinatorial poset, the same formula is merely an alternating count of interval sizes. This is precisely a **recoverable** curvature, not a necessary or intrinsic one.

### 3.3 Graph curvature and "connectivity is not curvature"

Ollivier defines Ricci curvature of a Markov chain on a metric space by

\[
\kappa(x,y)=1-\frac{\mathcal T_1(m_x,m_y)}{d(x,y)},\qquad x\ne y,
\]

where \(\mathcal T_1\) is the \(L^1\) Wasserstein/transportation distance and \(m_x\) is the one-step random-walk measure ([P] Ollivier 2009, Definition 3; also Definitions 1–2). For Brownian motion/small-ball random walk on a Riemannian manifold it recovers \(\mathrm{Ric}(v,v)\) ([P] Ollivier 2009, Proposition 6 and Example 7), and it is positive or negative on various combinatorial spaces (e.g. \(\kappa=0\) for the simple random walk on \(\mathbb Z^N\), \(\kappa=1/N\) on the discrete cube, negative on non-elementary \(\delta\)-hyperbolic Cayley graphs; [P] Ollivier 2009, Examples 4, 8, 15).

This is a metric-measure/combinatorial invariant, not Lorentzian curvature:

- it requires a supplied metric \(d\) and a chosen random-walk kernel \(m\); changing either changes \(\kappa\);
- it is positive-definite/Riemannian in character, has no null cones, no Lorentzian signature, no Einstein dynamics, and no causal order;
- it is an **analogy** to Ricci curvature, useful for mixing/concentration, not a claim about spacetime curvature.

Concrete separations [D]:

1. **Same order, different curvature.** Minkowski and de Sitter in conformal coordinates (above) have identical causal relations/reachability and different scalar curvature.
2. **Different connectivity, same curvature.** Two disjoint flat Minkowski regions (or two copies of a flat causal diamond) have \(R=0\) in the bulk; adding one relation bridging an event of one to an event of the other makes the poset's Hasse/connectivity graph connected, while changing no local interval structure away from the bridge and no curvature claim. Connectivity is global; curvature (when defined) is local/differential.
3. **Presentation change is not order change.** Adding a comparability already implied by transitivity changes an edge drawing/generating set but not the partial order at all. Conversely, event subdivision (replacing an event by a chain) changes the link graph and interval counts while preserving a coarse-grained order; whether this is a representation change or physical depends on an added equivalence/coarse-graining, not on curvature.
4. **Fast global communication is not spatial dimension.** A star or complete graph has diameter \(2\) or \(1\) but no 2D/3D geometry; its small Ollivier curvature is a property of the chosen random walk. This realizes the program warning not to equate connectivity/diameter with dimension or curvature.

---

## 4. Horizons and observer-relative accessibility

### 4.1 Continuum causal horizons require asymptotic or geometric data

Jacobson–Parentani define a **causal horizon** as "the boundary of the past of any timelike curve \(\lambda\) of infinite proper length in the future direction"; more generally, the boundary of the past of any set of events is a causal horizon ([P] Jacobson & Parentani 2003, §2, p. 3). They note [P]:

- a black-hole event horizon is the boundary of the past of all of \(\mathcal I^+\), equivalently of any timelike curve going to future timelike infinity \(i^+\);
- an asymptotic de Sitter horizon is the boundary of the past of a point at \(\mathcal I^+\) and is observer-dependent; the same holds for asymptotic AdS and Rindler horizons;
- a Killing horizon requires a Killing flow; area theorems require the null energy condition plus future completeness/censorship and the Einstein equation; horizon thermodynamics/entropy is not defined from causal order alone.

Thus the physical "event horizon" is teleological/asymptotic: it needs infinity/conformal completion or a specified future-inextendible worldline. An "apparent horizon" needs null expansion (a metric and an affine parameter). A "Killing horizon" needs an isometry. None is intrinsic to an arbitrary causal fabric.

### 4.2 Order-theoretic relative horizons

In a causal fabric one can nevertheless define **relative causal horizons** from order alone. For \(S\subseteq C\):

- future accessibility region \(J^+(S)\);
- future edge boundary \(H_+(S)=\{x\notin J^+(S):\exists y\in J^+(S),\ y\prec x\text{ is a link}\}\), with past dual \(H_-(S)\);
- in a finite poset, any maximal antichain/cut is a spacelike separator; in the continuum under suitable topology, the analogous object is \(\partial J^+(S)\).

Because a complete causally ordered fabric retains every event regardless of access (program charter), these horizons describe **loss of accessibility for an embedded observer/subregion**, not deletion of events. They are trivially present in almost any non-total poset, so their existence alone carries no physical-horizon content.

A genuine discrete analogue of horizon area is the Dou–Sorkin link count: given a horizon \(H\) and a spacelike or null hypersurface \(\Sigma\), count links \(x\prec y\) with \(x\in J^-(\Sigma)\cap J^-(H)\), \(y\in J^+(\Sigma)\cap J^+(H)\), \(x\) maximal and \(y\) minimal ([P] Dou & Sorkin 2003, §2, eq. (4)). For antichains/black holes, the expected count in a faithful causal-set embedding is proportional to the horizon area in Planck units ([P] ibid., abstract and §2; [P] Surya 2019 §4.8). This is a **recoverable** area analogue: it depends on a faithful embedding, a choice of \(\Sigma\), and maximality/minimality conventions (Dou–Sorkin note the exact conventions are not sacred and the answer is insensitive to variations in the examples checked). It is not an event-horizon definition for a finite abstract poset.

---

## 5. Symmetry, invariance, homogeneity and isotropy

### 5.1 Three senses of symmetry must be separated

1. **Exact automorphism symmetry of a realization:** \(\mathrm{Aut}(C,\le)=\{\phi:C\to C\text{ bijective}:x\le y\iff\phi(x)\le\phi(y)\}\) (or preserving additional transition labels/resource structure). Invariance of a predicate under this group is intrinsic to the fabric.
2. **Equivariance/covariance of a construction or observer:** a map from fabrics (or sprinklings) to data commuting with a symmetry group. Bombelli–Henson–Sorkin's theorem is of this type: no equivariant map from a single sprinkling to a direction.
3. **Statistical/law-level symmetry:** the probability measure or generating law is invariant under a group, even though individual realizations are not. Poisson sprinkling in Minkowski space is Lorentz invariant in this sense ([P] BHS 2009 §1–2), while a typical individual sprinkling has no exact Lorentz automorphism.

Conflating these leads to false claims that a discrete fabric "breaks Lorentz invariance" because a particular poset has trivial automorphism group, or that a homogeneous law forces every state to be homogeneous.

### 5.2 Continuum reconstruction of symmetry from causal order

Zeeman's theorem gives the sharp Minkowski statement:

> **Theorem** ([P] Zeeman 1964, p. 490): the group of causal automorphisms of 4-dimensional Minkowski space (bijections preserving the causal partial order in both directions) is generated by the orthochronous Lorentz group, translations, and dilatations. Remark 2 ([P] p. 490): the result depends essentially on space having more than one dimension; in 1+1 dimensions the causality group is much larger and general causal automorphisms map axes to curved lines. Remark 5 ([P] p. 491): Euclidean topology is locally homogeneous whereas Minkowski causal structure is not; causal automorphisms are exactly the maps preserving the light-cone structure.

Therefore, even in flat spacetime, causal order alone determines the inhomogeneous Lorentz group only **up to scale** (dilatations are causal automorphisms but are not isometries). It does not fix the metric scale; adding proper time/τ fixes it. In curved distinguishing spacetimes, HKMM replaces exact isometries by conformal isometries; the isometry group can be strictly smaller than the causal automorphism/conformal group. Local Lorentz symmetry of tangent cones is a conformal statement unless a metric scale is added.

### 5.3 Discrete symmetry: statistical covariance, not exact homogeneity

BHS's theorem (above) shows that a Poisson sprinkling cannot select a preferred frame/direction/location equivariantly. But it does **not** assert that individual causal sets are exactly Lorentz homogeneous. Exact homogeneity of a locally finite poset is easy to achieve with non-Lorentzian fabrics: \(\mathbb Z^d\) with the product order is translation-homogeneous (transitive automorphism group) and locally finite, but anisotropic and not Lorentz-invariant; the rationals with their usual order are homogeneous and dense but 1-dimensional; finite antichains are homogeneous with trivial causal structure. Thus **homogeneity alone is weak** and does not imply isotropy or Lorentzian geometry.

Isotropy is even more demanding: it requires a local notion of "directions" on which a stabilizer group can act transitively. In pure order there are no directions; one needs a derived local cone/tangent structure, hence topology + cone field or metric (e.g. KS §5.2 closed cone structures), or an explicitly supplied isometry group. For a Lorentzian manifold, spatial homogeneity and isotropy plus the metric and field equations lead to FLRW cosmology; these are extra geometric/dynamical axioms, not consequences of causal order. Similarly, reconstructions of free quantum field theory from quantum cellular automata take **unitarity, homogeneity, locality, and isotropy** as explicit principles ([P] D'Ariano & Perinotti 2017, abstract); homogeneity and isotropy are premises, not derived from causal order.

For sustained generative computation, exact global symmetry is also in tension with the existence of localized persistent structures: objects, memory, and defects are inhomogeneities. A statistically homogeneous/isotropic law or ensemble is compatible with localized organization; exact point-transitive symmetry of a single fabric is generally not ([I], cf. `DIRECTION.md`).

---

## 6. Minimal axioms for Lorentzian/curved interpretations (layered)

The following ladder separates logically independent additions. Each line lists what must be supplied and what can then be recovered.

| Level | Additional datum | What follows | What does not follow |
|---|---|---|---|
| **L0** | causal space \((X,\ll,\le)\) (KS Def. 2.1) or locally finite poset \((C,\preceq)\) | order cones \(J^\pm\), intervals, links, chains, automorphisms | topology, dimension, metric, cones as manifolds, curvature |
| **L1** | future/past distinguishingness + identification of \(X\) with a smooth \(d\)-manifold (\(d>2\)) + chronological bijection | causal isomorphism ⇒ diffeomorphism and conformal isometry (Malament 1977; HKMM) | conformal factor/scale, scalar/Ricci curvature, affine connection |
| **L2** | time-separation \(\tau\) satisfying KS Def. 2.8, or proper-time lengths/volume measure | conformal factor fixed (Malament Prop. 3); for strongly causal spacetimes \(\tau\) determines the metric (HKM); causal curves and \(L_\tau\) | full cone regularity without localizability; curvature tensor |
| **L3** | causally closed neighborhoods (KS Def. 3.4), causal path connectedness, localizability | Lorentzian length space; intrinsic \(\mathcal T\) (KS Def. 3.22), limit curves, causal ladder | differentiability, curvature tensor |
| **L4a** | smooth \(C^2\) Lorentzian metric | Riemann/Ricci/Weyl tensors; Einstein equation can be imposed | Einstein equation itself; initial/boundary conditions |
| **L4b** | timelike/causal triangle-comparison axioms (KS Def. 4.7, 4.14; Beran–Kunzinger–Rott 2024) | synthetic curvature bounds; non-branching (KS Thm. 4.12); push-up; singularities | a full Riemann tensor; scale of curvature; Einstein dynamics |
| **L5** | discrete sprinkling/faithful embedding, density calibration, mesoscale \(l_k\), manifold-like/continuum approximation | interval cardinality ↔ volume; Myrheim–Meyer dimension; BD scalar estimator; link-area horizon count | intrinsic local curvature of an arbitrary poset; unique dynamics |
| **L6** | physical axioms: Einstein equation, energy conditions, asymptotic infinity/conformal completion, isometry group action | event/apparent/Killing horizons, area laws, FLRW homogeneity/isotropy, Lorentz symmetry as isometry | necessity from generativity |

**Discrete minimal package [D]:** if one wants a discrete Lorentzian interpretation, the minimal non-vacuous package appears to be: (1) a locally finite causal order; (2) a faithful-embedding/statistical correspondence to a Lorentzian manifold (which fixes volume via cardinality); (3) a declared nonlocality/mesoscale for continuum reconstruction; (4) an embedding dimension/continuum assumption to interpret interval-growth statistics. Without (2)–(4), only combinatorial invariants exist. For a continuum interpretation, (L1)–(L3) plus a \(C^2\) metric (L4a) or synthetic curvature bounds (L4b) are needed; no step supplies L6 automatically.

---

## 7. Assessment against the central question

**What D3 establishes [D]/[I]:**

1. **Causal order alone supports only a limited geometric vocabulary:** order cones, intervals, chains, links, automorphism group, order dimension. It does not define local light cones, finite signal speed, scalar curvature, event horizons, or isotropic directions.
2. **Curvature is not a property of connectivity.** Conformal rescalings preserve the entire causal order while changing \(R\); graph curvature (Ollivier) depends on a chosen metric and random walk and is a different, Riemannian/combinatorial notion. Conversely, connecting/disconnecting regions or changing graph diameter changes no local curvature. The statement "arbitrary changes to graph connectivity are not physical curvature" is therefore not merely cautionary: it follows from conformal invariance of causal order and from counterexamples such as Minkowski vs de Sitter conformal patches.
3. **Horizons split into relative accessibility boundaries and physical asymptotic horizons.** Only the former are order-theoretic; the latter require infinity, expansion, Killing fields, and/or field equations. In a complete causal fabric, an observer's horizon never deletes events; it records inaccessibility.
4. **Symmetry splits into exact automorphism, equivariance, and law-level statistics.** Zeeman shows order fixes the Lorentz group up to dilations in Minkowski; BHS shows discreteness can preserve Lorentz symmetry only statistically, not by a finite-valency local graph or an exact frame selection. Exact homogeneity is weak and compatible with non-Lorentzian \(\mathbb Z^d\) product orders; isotropy needs extra local/directional structure.
5. **Nothing here shows that curvature, horizons, or global homogeneity/isotropy are necessary for coherent extended generative computation.** They are optional/derived or observer-relative structures. What does look structurally basic—though this report only locates it—is a distinction between elementary dependency (links) and transitive reachability, plus some resource/cost or bounded-propagation structure that lets an observer distinguish local computation from instantaneous global influence. Whether sustained generativity forces bounded cones/fan-in (a causal-locality condition) is the key open question for other lanes; D3 gives no theorem that it forces Lorentzian geometry.

**What would count as progress/failure next:**

- *Advance:* prove a sharp dichotomy for a class of generative fabrics: either bounded local propagation emerges or there is a compactness/centralization obstruction; characterize when interval-growth statistics force a unique manifold-like dimension; find intrinsic order conditions under which the BD estimator is independent of the chosen mesoscale in a continuum limit.
- *Boundary:* exhibit further order-isomorphic pairs with inequivalent curvature/geometry; classify which conformal invariants (Weyl in \(d>2\), causal boundary structure) are recoverable from order; prove no finite poset can realize exact Lorentz symmetry without statistical extension.
- *Failure:* claiming that arbitrary graph connectivity changes are curvature, that event horizons are pure order notions, or that Lorentzian geometry follows from causal order without scale/continuity/sprinkling data.

**Unresolved [I]:** (a) minimal axioms under which a discrete poset has a canonical Lorentzian continuum limit; (b) whether any intrinsic curvature invariant exists for non-manifold-like causal sets beyond continuum-limit estimators; (c) whether causal horizons in finite fabrics can be characterized observer-invariantly; (d) whether "bounded causal cones" is forced by generativity or is an independent resource axiom; (e) how local Weyl/conformal structure behaves in \(d=2\) causal fabrics where no local curvature scalar exists.

---

## 8. Primary sources and evidence trail

1. **Malament, D. B. (1977).** "The class of continuous timelike curves determines the topology of spacetime." *Journal of Mathematical Physics* **18**(7), 1399–1404. DOI: 10.1063/1.523436. (Theorem statement and hypotheses as reported in Malament 2006, Prop. 15 and Surya 2019, Thm. 2.1; original paper not directly retrieved, cited explicitly through these primary-author/primary-review presentations.)
2. **Malament, D. B. (2006).** "Classical Relativity Theory." In *Handbook of the Philosophy of Science, Vol. 2: Philosophy of Physics*, Elsevier. Sections 2.1, 3.3; Proposition 1 (causal/timelike structure ⇔ conformal equivalence), Proposition 3 (same timelike lengths ⇒ Ω=1), Proposition 15 (distinguishing spacetimes: causal isomorphism ⇒ diffeo + conformal isometry, proof in Malament 1977), footnotes 18, 65. URL: https://sites.socsci.uci.edu/~dmalamen/bio/papers/GRSurvey.pdf
3. **Malament, D. B. (2012).** *Topics in the Foundations of General Relativity and Newtonian Gravitation Theory.* University of Chicago Press. Propositions 1.9.5, 1.9.7 (Weyl tensor conformally invariant; conformal equivalence), §1.9. URL: https://sites.socsci.uci.edu/~dmalamen/bio/GR.pdf
4. **Hawking, S. W., King, A. R., & McCarthy, P. J. (1976).** "A new topology for curved space-time which incorporates the causal, differential, and conformal structures." *Journal of Mathematical Physics* **17**(2), 174–181. DOI: 10.1063/1.522874. (Statement via Surya 2019 §2 and KS 2018 §2.3.)
5. **Zeeman, E. C. (1964).** "Causality implies the Lorentz group." *Journal of Mathematical Physics* **5**, 490–493. DOI: 10.1063/1.1704140. Theorem p. 490; Remarks 2 and 5. URL: https://www.math.tecnico.ulisboa.pt/~jnatar/nonarxivpapers/Zeeman1964.pdf
6. **Kunzinger, M., & Sämann, C. (2018).** "Lorentzian length spaces." *Annals of Global Analysis and Geometry* **54**(3), 399–447. arXiv:1711.08990. Definitions 2.1, 2.8, 3.4, 3.22; §4 curvature bounds; §5.2 closed cone structures. URL: https://arxiv.org/abs/1711.08990
7. **Beran, T., Kunzinger, M., & Rott, F. (2024).** "On curvature bounds in Lorentzian length spaces." *Journal of the London Mathematical Society* (2) **110**(2), e12971. arXiv:2309.12062. Abstract and equivalence of curvature-bound formulations. URL: https://arxiv.org/abs/2309.12062
8. **Surya, S. (2019).** "The causal set approach to quantum gravity." *Living Reviews in Relativity* **22**, 5. arXiv:1903.11544. §2 (HKMM Theorem 2.1), §4.1 (Myrheim–Meyer estimator), §4.3 (timelike/spacelike distance), §4.5 (BD action and eqs. (34)–(35)), §4.8 (horizon entropy). URL: https://arxiv.org/abs/1903.11544
9. **Benincasa, D. M. T., & Dowker, F. (2010).** "The scalar curvature of a causal set." *Physical Review Letters* **104**, 181301. arXiv:1001.2725. Causal-set definition and sprinkling; eqs. (2)–(3), (5), (8), (12), (14). URL: https://arxiv.org/abs/1001.2725
10. **Bombelli, L., Henson, J., & Sorkin, R. D. (2009).** "Discreteness without symmetry breaking: a theorem." *Modern Physics Letters A* **24**, 2579–2587. arXiv:gr-qc/0605006. Theorem 1 and consequences (1)–(5); no finite-valency graph. URL: https://arxiv.org/abs/gr-qc/0605006
11. **Dou, D., & Sorkin, R. D. (2003).** "Black hole entropy as causal links." *Foundations of Physics* **33**, 279–296. arXiv:gr-qc/0302009. §2 definition of causal set, links and faithful embedding; horizon link count eq. (4); independence of conventions noted in §3. URL: https://arxiv.org/abs/gr-qc/0302009
12. **Jacobson, T., & Parentani, R. (2003).** "Horizon entropy." *Foundations of Physics* **33**, 323–348. arXiv:gr-qc/0302099. §2 "Causal horizons" definition and classification (event, de Sitter, AdS, Rindler, Killing); §3 area theorem hypotheses. URL: https://arxiv.org/abs/gr-qc/0302099
13. **Ollivier, Y. (2009).** "Ricci curvature of Markov chains on metric spaces." *Journal of Functional Analysis* **256**(3), 810–864. arXiv:math/0701886. Definitions 1–3; Proposition 6 and Examples 4, 7, 8, 15. URL: https://arxiv.org/abs/math/0701886
14. **Rideout, D., & Wallden, P. (2009).** "Spacelike distance from discrete causal order." *Classical and Quantum Gravity* **26**, 155013. arXiv:0810.1768. Abstract and §§1–2 on the difficulty of spacelike distance and the 2-link construction. URL: https://arxiv.org/abs/0810.1768
15. **Bombelli, L., Lee, J., Meyer, D., & Sorkin, R. D. (1987).** "Space-time as a causal set." *Physical Review Letters* **59**(5), 521–524. DOI: 10.1103/PhysRevLett.59.521. (Definition of causal set as locally finite poset; cited via Surya 2019 and Dou–Sorkin 2003.)
16. **D'Ariano, G. M., & Perinotti, P. (2017).** "Quantum cellular automata and free quantum field theory." *Frontiers of Physics* **12**(1), 120301. arXiv:1608.02004. Abstract: unitarity, homogeneity, locality, and isotropy as explicit principles. URL: https://arxiv.org/abs/1608.02004
17. **Wald, R. M. (1984).** *General Relativity.* University of Chicago Press. Appendix D, conformal transformation of scalar curvature (standard formula used in §3.1; sign conventions as displayed).

**Validation note:** No files other than this report were edited; no commit was made. Web searches and primary HTML/PDF retrievals were performed with `web_search`/`fetch_content`/`get_search_content`; primary theorem statements and definitions above were checked against the retrieved texts. Remaining risk: Malament's 1977 original PDF was not directly retrieved; its theorem is quoted from Malament's own 2006 Proposition 15 and Surya's 2019 Theorem 2.1. The conformal transformation formula is standard and was checked against references but not re-derived from the original Wald text in this session.
