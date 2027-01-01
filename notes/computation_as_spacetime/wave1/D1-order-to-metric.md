# D1 — From Causal Order to Duration, Distance, Conformal Structure, Volume and Interval Growth

*Independent angle (Program D1), wave 1. Scope: primary-source survey and boundary analysis; no prior internal dialectic notes consulted.*

## 0. Orientation

**Question from `DIRECTION.md`.** If computation is an extended, generative structure of causal relationships rather than a pattern evolving in an external time, what geometric structure does causal order itself force, and what must be added or assumed? The operative question is not "can a metric be put on a poset?" but "which of duration, distance, conformal geometry, volume and interval growth are intrinsic to causal order, which are recoverable only under extra hypotheses, and which are representation-dependent?"

**Competing accounts.** (A) *Order-first reconstruction*: a sufficiently regular causal order determines conformal geometry, and a volume/number measure supplies the missing scale (HKMM/Malament; causal-set "order + number"). (B) *Underdetermination*: causal order fixes at most a conformal class; scale, volume, duration, spacelike distance and dimension require independent structure; in discrete and low-dimensional settings even conformal rigidity can fail. (C) *Representational*: metric geometry is one useful presentation of a causal fabric, not an invariant forced by the order.

**Criteria of progress.** A conceptual advance here would be a sharp dichotomy: exactly which operational properties of a causal fabric are forced by its order, and which are not; a boundary result or counterexample is equally valuable. Counting theorems or fitting dimension estimators is not progress unless it changes this dichotomy.

**Avoiding checklist drift.** The target is not to enumerate reconstruction algorithms; it is to identify the assumptions that convert a causal order into a spacetime and to show where those assumptions are substantive. What remains unresolved: whether a discrete causal order has a unique continuum geometry (the causal-set Hauptvermutung is open), and whether any of these reconstructions is intrinsic to computation rather than an extra imposed metric.

## 1. Setting and definitions

### 1.1 Continuum causal order

Let $(M,g)$ be a temporally oriented Lorentzian spacetime. For $p,q\in M$, write $p\ll q$ if there is a smooth future-directed timelike curve from $p$ to $q$, and $p<q$ if there is a smooth future-directed causal curve from $p$ to $q$ (Malament 2012, pp. 132–134). A **causal isomorphism** between $(M,g)$ and $(M',g')$ is a bijection $\phi$ preserving this order. Conditions on the order are needed for reconstruction:

- **Future/past distinguishing**: $I^+(p)=I^+(q)\Rightarrow p=q$ and $I^-(p)=I^-(q)\Rightarrow p=q$, where $I^\pm(p)$ are the chronological future/past (Malament 2012, p. 134). Strong causality implies both; neither distinguishability condition implies the other.
- **Strong causality**: no future-directed timelike curve leaves an arbitrarily small neighborhood and returns. In strongly causal spacetimes, the Alexandrov intervals $I^+(q)\cap I^-(r)$ form a basis for the manifold topology (Malament 2012, p. 134 n. 9).

### 1.2 Discrete causal order (causal set)

A **causal set** is a set $C$ with an order $\prec$ that is (i) acyclic, (ii) transitive, and (iii) **locally finite**: $|[x,y]|<\infty$ for all $x,y\in C$, where $[x,y]=\{z\in C:x\prec z\prec y\}$ (Surya 2019, §3, p. 12; Rideout & Wallden 2009, p. 2). Local finiteness is the discreteness axiom; acyclicity and transitivity make $(C,\prec)$ a poset. A **link** is an irreducible relation $x\prec y$ with no $z$ strictly between (Rideout & Wallden 2009, p. 2).

Crucially, the order alone carries no density, dimension, scale or volume. Those enter through a **faithful embedding** $\Phi:C\hookrightarrow (M,g)$: order-preserving, and Poisson-distributed with respect to the spacetime volume measure at density $\rho_c$, so that for a region of volume $V$,
$$P(n)=\frac{(\rho_c V)^n}{n!}e^{-\rho_c V},\qquad \langle n\rangle=\rho_cV,$$
with corrections only below the discreteness scale (Surya 2019, pp. 14–16; Rideout & Wallden 2009, p. 3). This is an explicit additional assumption, not a theorem about posets.

## 2. What causal order does determine (with assumptions)

### 2.1 Conformal structure: the HKMM/Malament route

**HKMM theorem (as used by Malament).** For a strongly causal spacetime, the group of homeomorphisms of the path topology equals the group of conformal diffeomorphisms of the standard topology (Hawking, King & McCarthy 1976, *J. Math. Phys.* 17, 174–181, theorem 5; reported in Malament 2012, p. 134). A continuous causal isomorphism is therefore smooth and preserves the metric up to a conformal factor.

**Malament's reconstruction theorem.** Let $(M,g)$ and $(M',g')$ be temporally oriented, future- and past-distinguishing spacetimes, and let $\phi:M\to M'$ be a $\ll$-causal isomorphism. Then $\phi$ is a diffeomorphism and $\phi^*(g')$ is conformally equivalent to $g$ (Malament 2012, **Prop. 2.2.4**, p. 134; the original result is Malament 1977, *J. Math. Phys.* 18, 1399–1404). Proof route: (i) distinguishing plus the order yields a homeomorphism of the manifold topology (Malament 1977); (ii) HKM theorem 5 upgrades a continuous causal isomorphism to a conformal diffeomorphism.

**What is left undetermined: the conformal factor.** If $g'_{ab}=\Omega^2 g_{ab}$ with smooth positive $\Omega$, then $g$ and $g'$ have exactly the same causal order (Malament 2012, pp. 122, 133). Adding the volume element fixes the scale: HKMM is summarized in CST as
$$\text{Causal Structure}+\text{Volume Element}=\text{Lorentzian Geometry}$$
(Surya 2019, pp. 11–13; in $d=4$ this is the "missing $1/10$th" of the metric). Concretely, a conformal class plus a volume form determines $g$ uniquely: fixing $\varepsilon=\sqrt{|g|}\,d^dx$ fixes $\Omega$ by $\Omega^d\sqrt{|g|}=\varepsilon$. Equivalently, specifying lengths of all timelike curves fixes the conformal factor: if $g'=\Omega^2g$ and $\int_\gamma\sqrt{g'}=\int_\gamma\sqrt{g}$ for every smooth timelike curve $\gamma$, then $\Omega\equiv1$ (Malament 2012, **Prop. 2.3.1**, p. 137).

**What is *not* determined even with conformal structure.** Conformal equivalence preserves null geodesics up to parameterization, but not timelike geodesics or geodesics in general (Malament 2012, **Prop. 2.1.2**, p. 125). Thus a conformal class alone does not determine projective/affine structure, proper-time distances, or a canonical spacelike distance. A metric, or independently a length/volume measure, is required.

### 2.2 Rigidity, temporal orientation, and dimension

- **Minkowski rigidity.** For 4-dimensional Minkowski spacetime, any bijection preserving the causal partial order is generated by an orthochronous Lorentz transformation, a translation, and a dilation (Zeeman 1964, *J. Math. Phys.* 5, 490–493, Theorem). No linearity or continuity is assumed. This is the flat-spacetime core of conformal-order rigidity.
- **Dimension matters.** Malament's Prop. 2.1.1 (equivalence of agreement on timelike/null/causal/spacelike vectors with conformal equivalence, Malament 2012, p. 122) has a caveat at $n=2$: three of the four conditions (timelike, causal, spacelike) remain equivalent to conformal equivalence, but two metrics can agree on null vectors without being conformally equivalent—e.g. a $90^\circ$ rotation sends null vectors to null vectors while sending timelike to spacelike (Malament 2012, p. 124). So null-cone data alone do not determine the conformal class in $1+1$ dimensions; temporal orientation/timelike data are doing work.
- **$1+1$ non-rigidity.** Zeeman's Remark 2 and Example: if space is 1-dimensional, the causality group is much larger than the inhomogeneous Lorentz-plus-dilations group. In null coordinates $y_0=x_0-x_1,\ y_1=x_0+x_1$, the map
  $$(y_0,y_1)\mapsto (f_0(y_0), f_1(y_1))$$
  for arbitrary orientation-preserving homeomorphisms $f_0,f_1$ is a causal automorphism, generally nonlinear and non-smooth (Zeeman 1964, p. 491). Thus causal order in $1+1$ admits an infinite-dimensional family of reparameterizations and does not rigidly determine differentiable conformal geometry. More generally, causal automorphisms need only be homeomorphisms, not smooth conformal maps (cf. arXiv:1305.0962).

### 2.3 Counterexamples when distinguishing/topological hypotheses fail

- **Failure of future/past distinguishing.** Malament's 2D rolled-up cylinder example: $g_{ab}=d(at)\,d(bx)-\sinh^2 t\,d(ax)\,d(bx)$ on $x\sim x+2$, with two closed half-lines $x=0$ and $x=1$, $t\ge0$, excised. It is future-distinguishing but not past-distinguishing ($I^-(p)=I^-(q)$ on the circle $C=\{t=0\}$). A bijection fixing the lower half and reversing the two upper slabs preserves $\ll$ but is discontinuous along $C$ (Malament 2012, p. 135, Fig. 2.2.2). Hence causal isomorphism does not imply conformal isometry without past distinguishing.
- **Causal degeneracy.** A spacetime with $p\ll q$ for all $p,q$ is "causally degenerate"; any bijection between two such spacetimes is a causal isomorphism. Gödel spacetime ($\mathbb{R}^4$ underlying manifold) and a rolled-up Minkowski spacetime ($S^1\times\mathbb{R}^3$) are both causally degenerate, so the order does not even determine the manifold topology (Malament 2012, p. 133). Order alone can collapse to a trivial relation.
- **Generic finite posets are not geometries.** Local finiteness is weak. Almost all $n$-element posets are the three-layered Kleitman–Rothschild posets, highly non-manifoldlike, with count growing as $\sim 2^{n^2/4}$ (Kleitman & Rothschild 1975; reviewed in Surya 2019, p. 20; Surya 2019, p. 13 notes that CST's sample space includes causal sets with no continuum counterpart). Thus local finiteness does not imply manifoldlikeness, interval growth, or geometric dimension.

## 3. Duration and distance from order alone

### 3.1 Timelike duration: chain length and interval volume

For related $x\prec y$ in a causal set, the standard order-theoretic proxy for proper time is
$$d(x,y):=\text{number of links }L\text{ in a longest chain from }x\text{ to }y$$
(Rideout & Wallden 2009, p. 4). This is intrinsic to the poset (no embedding needed), but its interpretation is statistical: if $C$ faithfully embeds into $d$-dimensional Minkowski space at density $\rho$, then
$$L(\rho V)^{-1/d}\to m_d\qquad(\rho V\to\infty),$$
where $V$ is the volume of the Alexandrov interval and $m_d$ depends on dimension; $m_2=2$ and $1.77\le m_d\le2.62$ for the other dimensions quoted (Brightwell & Gregory 1991, *Phys. Rev. Lett.* 66, 260–263; Rideout & Wallden 2009, eq. (2.1), pp. 4–5). In $d=2$ the variance of $L$ grows as $N^{1/3}$ (Rideout & Wallden 2009, p. 4, citing Baik–Deift–Johansson 1999).

Alternatively, **volume distance** uses interval cardinality:
$$V_{xy}=\eta(d)\,\ell_{xy}^{\,d},\qquad N\approx \rho V_{xy}$$
for a dimension-dependent constant $\eta(d)$ and proper-time separation $\ell_{xy}$ (Rideout & Wallden 2009, eq. (2.2), p. 4). This converts interval count to proper time, but explicitly requires dimension $d$, density $\rho$, and a homogeneous/manifoldlike regime; Rideout & Wallden (p. 5) note it is "not clear how to make use of such a definition in the context of an inhomogeneous spacetime."

**Limits.** For an arbitrary poset there is no canonical duration: different maximal chains can have different lengths unless the poset is graded, and no chain length is forced by the order. Even in faithful sprinklings, both prescriptions are statistical (Poisson fluctuations, $\sqrt N$), depend on $d$ and $\rho$, and presuppose a continuum approximation. Proper time in the continuum is defined by the metric; causal order alone leaves $\Omega$ free.

### 3.2 Spacelike distance: a negative result and a heuristic repair

There is no direct analogue of a chain for spacelike-separated events. The **naive spatial distance** between unrelated $x,y$ is
$$d_{\rm ns}(x,y)=\min_{w\prec x,y;\; z\succ x,y} d(w,z),$$
the minimum timelike distance from common past to common future. In Minkowski spacetime this equals the spacelike distance in $1+1$ dimensions, but it **fails for $d>2$**: there are infinitely many "continuum minimizing pairs," and one can find intervals $[w_i,z_i]$ with arbitrarily small overlap containing only $x$ and $y$, driving the minimum to a trivial value (Rideout & Wallden 2009, pp. 5–6). This is a clean counterexample to "order determines distance" in higher dimensions.

Rideout & Wallden propose averaging over **2-links** (elements linked to both $x$ and $y$, lying near intersections of light cones): select future 2-links, find the past partner minimizing timelike distance, and average. Numerical tests in $M^3$ reproduce continuum spacelike distances and define "s-links" as nearest spacelike neighbors (Rideout & Wallden 2009, §V, pp. 23–28). They emphasize this is numerical evidence, not a theorem, and note that in curved spacetime the concept of spacelike distance between two points "is not unambiguously defined"; only lengths of spacelike curves are well defined (Rideout & Wallden 2009, p. 5 n. 6 and p. 28). Their n-link diagnostics (in $d$ dimensions, $n$-links exist for $n\le d-1$ and generally not for $n\ge d$) are proposed as dimension/manifoldlikeness indicators, again partly conjectural (Rideout & Wallden 2009, §IV and §VII, pp. 15–23, 28–29).

## 4. Volume, interval growth, and dimension

Given a faithful embedding, interval cardinality estimates volume: $N=|I(x,y)|\sim\rho_c V(I(x,y))$ (Surya 2019, p. 15; Rideout & Wallden 2009, p. 4). This is how discrete order supplies the volume element absent from the continuum causal order. Growth of intervals with causal extent then gives dimension estimates:

- In $d$-dimensional Minkowski spacetime, the Alexandrov interval between timelike-separated endpoints has volume $V\propto \ell^d$ (Rideout & Wallden 2009, eq. (2.2)); hence $N(\ell)\propto \rho\eta(d)\ell^d$, so the growth exponent estimates $d$.
- **Myrheim–Meyer estimator**: within a large interval, compare the fraction of related pairs among all pairs to the dimension-dependent expectation for a sprinkled Minkowski interval, then invert (Myrheim 1978, CERN preprint TH.2538; Surya 2019, §4, pp. 27–31).
- **Chain abundance estimators**: count expected $k$-element chains $C_k$; ratios have dimension-dependent forms (Surya 2019, pp. 28–31). Other dimension estimators use ordering fractions and interval statistics.

**Assumptions and limits.** These are statistical estimators for large, approximately continuum-like intervals; finite-size effects, curvature, and boundaries affect them, and they are complementary diagnostics rather than exact invariants (Surya 2019, pp. 27–31). For a generic locally finite poset, intervals can have arbitrary finite cardinalities unrelated to any consistent power-law growth; no manifold dimension need exist. The growth exponent is a property of an embedding/distribution, not of the order alone.

**Non-uniqueness and the Hauptvermutung.** Even with a faithful embedding, the map from causal set to continuum geometry is not known to be unique. The **Hauptvermutung of causal set theory** conjectures: $C$ can be faithfully embedded at density $\rho_c$ into two distinct spacetimes $(M,g)$ and $(M',g')$ iff they are approximately isometric (differ only below scale $\rho_c^{-1}$) (Surya 2019, §3.1, pp. 18–19; Rideout & Wallden 2009, p. 3). This is an open conjecture, not a theorem. Thus, at present, discrete order plus a sprinkling hypothesis gives at best a statistical, approximate, dimension- and density-dependent reconstruction; non-uniqueness is neither established nor excluded at macroscopic scales.

## 5. Synthesis for the central question

1. **What causal order forces (under hypotheses).** For temporally oriented, future- and past-distinguishing spacetimes of dimension $>2$, causal order determines the conformal class (null geometry up to positive factor) and the null geodesics; strongly causal order with distinguishability recovers the manifold topology. This is the HKMM/Malament and Alexandrov–Zeeman rigidity content.
2. **What it never forces.** The conformal factor/scale is free: $g$ and $\Omega^2g$ share the same causal order. Therefore duration (proper time), spacelike distance, volume measure, and curvature scale are not determined by order. A volume element or clock/length measure is a *further axiom*; in causal sets the number–volume correspondence plays that role. Moreover, conformal structure does not fix timelike geodesics or projective structure (Prop. 2.1.2), so even a metric scale does not automatically supply a canonical spacelike distance in curved spacetime; one needs curve lengths/geodesics.
3. **Where order fails even conformal reconstruction.** Without future/past distinguishing, causal order can fail to determine topology (causal degeneracy; rolled-up Gödel/Minkowski examples) or can admit discontinuous causal isomorphisms (Malament's cylinder). In $1+1$ dimensions, causal automorphisms are infinite-dimensional and non-smooth (Zeeman), and null-cone data alone do not fix conformal class without timelike/temporal information. In discrete posets, local finiteness alone yields generic non-manifoldlike posets; interval growth, volume, dimension, and manifoldlikeness are extra hypotheses.
4. **Consequence for a computational fabric.** If a causal fabric is to support coherent, extended, generative computation, causal order supplies at most a conformal/light-cone structure. Duration, spatial distance, volume, dimension, and interval growth require additional structure (a volume/number measure, a length scale, or a manifoldlike Poisson embedding). This is a boundary result: "order + number" is the minimal known package for Lorentzian geometry, and *number/volume itself is not intrinsic to order*. Whether such a package is forced by computational generativity remains open; the order-to-metric route does not by itself derive it from computation.

## 6. References and source notes

- **Malament, D. B. (1977).** "The class of continuous timelike curves determines the topology of spacetime." *Journal of Mathematical Physics* 18(7), 1399–1404. DOI: 10.1063/1.523436. *(Original theorem; proof route and exact statement read via Malament 2012, Prop. 2.2.4 and its citations.)*
- **Hawking, S. W., King, A. R., & McCarthy, P. J. (1976).** "A new topology for curved space–time which incorporates the causal, differential, and conformal structures." *Journal of Mathematical Physics* 17(2), 174–181. DOI: 10.1063/1.522874. URL: https://authors.library.caltech.edu/records/6apqj-ep466 (abstract and theorem 5 as cited in Malament 2012, p. 134).
- **Zeeman, E. C. (1964).** "Causality implies the Lorentz group." *Journal of Mathematical Physics* 5(4), 490–493. DOI: 10.1063/1.1704140. URL: https://www.math.tecnico.ulisboa.pt/~jnatar/nonarxivpapers/Zeeman1964.pdf. *(Read in full: Theorem, Remark 2, 2D Example on p. 491.)*
- **Malament, D. B. (2012).** *Topics in the Foundations of General Relativity and Newtonian Gravitation Theory.* University of Chicago Press. Relevant: Prop. 2.1.1 p. 122; dimension caveat p. 124; Prop. 2.1.2 p. 125; causal degeneracy p. 133; Prop. 2.2.4 p. 134; counterexample p. 135; Prop. 2.3.1 p. 137. URL: https://sites.socsci.uci.edu/~dmalamen/bio/GR.pdf.
- **Rideout, D., & Wallden, P. (2009).** "Spacelike distance from discrete causal order." *Classical and Quantum Gravity* 26, 155013. arXiv:0810.1768v3. URL: https://arxiv.org/abs/0810.1768. *(Read in full: causal set definitions p. 2; faithful embedding p. 3; timelike/longest-chain and volume distances pp. 4–5; naive spacelike failure pp. 5–6; n-links and 2-link distance pp. 15–28; curved-spacetime caveats p. 28.)*
- **Surya, S. (2019).** "The causal set approach to quantum gravity." *Living Reviews in Relativity* 22, 5 (arXiv:1903.11544v2). URL: https://arxiv.org/abs/1903.11544. *(Read: §3 definition and faithful embedding pp. 11–16; Hauptvermutung pp. 18–19; generic KR posets p. 20; dimension estimators pp. 27–31.)*
- **Brightwell, G., & Gregory, R. (1991).** "The structure of random discrete spacetime." *Physical Review Letters* 66, 260–263. *(Longest-chain asymptotics and constants, as reported in Rideout & Wallden 2009, eq. (2.1) and p. 4.)*
- **Myrheim, J. (1978).** "Statistical geometry." CERN preprint TH.2538-CERN. *(Earliest causal-set reconstruction proposals; cited in Rideout & Wallden 2009 and Surya 2019.)*
- **Kleitman, D. J., & Rothschild, B. L. (1975).** "Asymptotic enumeration of partial orders on a finite set." *Transactions of the American Mathematical Society* 205, 205–220. *(KR poset dominance; cited via Surya 2019, p. 20.)*
- **Two-dimensional Minkowski causal automorphisms:** arXiv:1305.0962, "Two-dimensional Minkowski causal automorphisms and conformal maps" (search lead; supports the distinction between homeomorphic causal maps and smooth conformal maps in $1+1$).

### Evidence labels and limits

- **Primary source read directly:** Zeeman 1964 (full text); Rideout & Wallden 2009 (full text); Surya 2019 (relevant sections); Malament 2012 (relevant chapter 2 pages).
- **Primary result located but not read in original:** Malament 1977 (blocked by HTTP 403; statement/proof route read from Malament 2012, Prop. 2.2.4, and secondary review); HKM 1976 theorem 5 (scanned PDF without text; theorem statement read from Malament 2012, p. 134, and HKM abstract). Brightwell & Gregory 1991 and Myrheim 1978 are cited via Rideout & Wallden and Surya, not independently read in full.
- **No new theorem** is claimed. The report's contribution is the synthesis and the classification of assumptions/counterexamples. The phrase "interval density" is not used as a technical named theorem in the sources read; it is treated operationally as the interval-cardinality/volume correspondence, which requires faithful Poisson embedding (number–volume) plus manifoldlikeness, not local finiteness alone.
- **Residual gaps:** the causal-set Hauptvermutung is open; the exact status of uniqueness of continuum approximation in curved and inhomogeneous spacetimes is unresolved; n-link/manifoldlikeness diagnostics are partly conjectural; and the report does not establish whether any of the additional geometric structure is *necessary* for generativity in the sense of `DIRECTION.md`.
