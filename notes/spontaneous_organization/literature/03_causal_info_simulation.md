# 03 — Causal sets, intrinsic simulation, AIT, operational reconstructions, causal order / observer theory

*Literature note for the Spontaneous, Self-Maintaining Organization program.
Compiled 2026-12-31 from primary sources (arXiv and publisher PDFs/HTML).
Theorem, definition, postulate and page labels are included so the claims
below can be re-checked without re-running the search.*

**No physical-lift claim.** Nothing in this note is evidence that our program
has derived spacetime, Lorentzian geometry, quantum theory, or gravity. The
causal-set, causal-graph, quantum-reconstruction and observer-theory results
reviewed here are conditional theorems or frameworks with explicit extra
axioms. Where a "physical" interpretation is mentioned, it is reported as the
source's interpretation, not as a result of this program.

**Status labels used throughout.**

- **Established** — a proved theorem/definition, or a stated axiom/framework,
  in a cited primary source, under the source's hypotheses.
- **Rediscovery (program)** — an established external result that our program
  may independently re-derive or use as a calibration check; it is *not* a new
  contribution and must be reported as prior art.
- **New / not located** — no primary source for this exact claim was located in
  this review. This is a candidate contribution or research target, not an
  established result; the absence of a located source is not a proof of
  novelty.
- **Open** — the source itself states the question is unresolved, or later
  work is not claimed.
- **Unclaimed (physical lift)** — requires additional axioms and is explicitly
  not asserted here.

---

## 0. At-a-glance status ledger

| Cluster | Established core (primary source) | Rediscovery risk for this program | Not established / open |
|---|---|---|---|
| Causal sets | Locally finite poset kinematics; Malament conformal determination; Poisson sprinkling; Bombelli–Henson–Sorkin (BHS) no preferred frame / no finite-valency graph; order-invariant reconstruction | Causal order as primitive without a global clock/lattice; "order determines conformal geometry up to scale" | Full Hauptvermutung; dynamics selecting manifold-like causal sets over Kleitman–Rothschild posets; generally valid spacelike distance; that our fabrics are causal sets |
| Intrinsic simulation | CA/AN/CGD block-embedding and rescaling definitions; intrinsic universality vs Turing universality; undecidability; anonymous-network views / universal covers / fibrations; locality lower bounds | Observational equivalence = same view/cover/fibration; simulation must be relative to declared encoding and time/space rescaling | Strong universality is impossible for polynomial ball growth (Theorem 18); intrinsic universality of Rule 110 (open); general theory for endogenous, non-bounded-degree, event-driven fabrics |
| AIT / computational mechanics | Uncomputability of \(K\); Chaitin incompleteness; logical-depth slow growth; causal states / statistical complexity; effective complexity; algorithmic Markov condition (AMC) | "K cannot increase under computable closed evolution"; "predictive equivalence is not causal structure"; complexity measures are observer-/model-relative | A general theorem that spontaneous organization raises a canonical complexity measure; computable/decidable AMC; unbounded logical-depth increase |
| Operational quantum/gravity reconstructions | Hardy, CDP, Masanes–Müller, causaloid, QCA, information causality; conditional derivations of quantum/free-field structure from operational axioms | Classical theories satisfy most axioms; the load-bearing axiom is explicit and extra | Quantum theory from self-maintenance/computation alone; gravity from causaloid; interacting QCA; d = 3 from organization |
| Causal order / observers | Process-matrix causal nonseparability; time-delocalized realizations; observer-chain quantifications; learning-agent reconstruction in supplied Minkowski | "Causal order is not assumed"; observer as record-processing chain; geometry recovered from operational records | Physical indefinite causal order from nonseparability alone; general causaloid GR; spacetime derived without supplied background task/grid |
| This program's synthesis | — | Cross-cluster use of the above | Seven-level organization hierarchy; scheduler-information theorem; self-maintaining fabric; cumulative organization; geometric necessity from persistence; any physical lift |

---

## 1. Causal sets

### 1.1 Established definitions and results

1. **Causal set.** A causal set is a locally finite partially ordered set
   (Surya 2019, §3; Bombelli–Lee–Meyer–Sorkin 1987). The order represents
   proto-causality; local finiteness is an intrinsic discreteness condition
   (finite order intervals have finite cardinality); the cardinality of an
   order interval mimics spacetime volume in the continuum approximation.
   (This summarizes Surya 2019, §1 and §3.)
   *Assumptions:* the poset structure is supplied at the fundamental level;
   continuum correspondence is statistical (a Poisson sprinkling at density
   \(\rho_c\)). *Implication for us:* a causal order can be primitive without a
   spatial lattice or global clock, but "causal set" is already a specific
   mathematical structure (a locally finite poset) — it is not derived from
   an operational organization condition. *Caveat:* most causal sets are not
   manifold-like (Surya 2019, §1); the framework does not say typical posets
   produce geometry.

2. **Causal structure fixes conformal geometry (Malament 1977).** For a
   future- and past-distinguishing spacetime, a bijection preserving the
   chronological relation in both directions is a smooth conformal isometry;
   hence causal structure determines topology, differentiable structure and
   metric up to a positive conformal factor (Malament 1977, *J. Math. Phys.*
   18, 1399–1404; stated in Surya 2019, §1, p. 3). *Assumptions:* Lorentzian
   manifold, distinguishing conditions, smoothness. *Implication:* even in the
   continuum, causal order alone does not fix scale; any claim that causal
   order yields a full metric must supply a conformal factor or a scale.
   *Counterexample boundary:* the theorem does not apply to non-distinguishing
   or non-manifold orders; causal sets generalize the order but not the
   manifold hypotheses.

3. **Poisson sprinkling and Lorentz-invariant discreteness (BHS theorem).**
   BHS (2009, *Mod. Phys. Lett. A* 24, 2579–2587; arXiv:gr-qc/0605006)
   prove: in \(n>1\) Minkowski dimensions, there is **no measurable equivariant
   map from Poisson sprinklings to unit future-timelike directions** (Theorem
   1, p. 4). Equivariance means the rule commutes with the connected Lorentz
   group; measurability is a weak regularity assumption. Corollaries (p. 5):
   no preferred timelike/spacelike direction locally or globally; no preferred
   frame; no preferred location; **no finite-valency graph can be associated
   equivariantly to a sprinkling** (p. 5: a finite-valency graph construction
   would have to select finitely many directions/neighbours at a point, which
   the preceding no-finite-direction result forbids). *Assumptions:* full
   Minkowski space, Poisson process at fixed density, exact Lorentz invariance
   of the discrete/continuum map.
   *Implication:* this is a sharp established obstruction to a
   Lorentz-invariant discrete fabric that is a finite-valency graph and
   respects number = volume. The obstruction is a *theorem*, not a conjecture.
   *Counterexamples/caveats:* (i) the authors state the results apply strictly
   to full Minkowski space; in finite regions boundary information can in
   principle pick out preferred directions (p. 6); (ii) a countably infinite set
   of directions *can* be equivariantly associated (e.g. directions to all
   sprinkled future points), which is why causal sets themselves survive the
   no-go (p. 5); (iii) the no-go is conditional on the Poisson statistical
   correspondence — it is not a theorem that every conceivable Lorentz-invariant
   discrete structure is impossible.

4. **Geometric reconstruction from order invariants.** Surya 2019 (§4, pp.
   25–45) reviews order invariants whose ensemble expectations limit to
   continuum invariants: Myrheim–Meyer dimension estimator from the ordering
   fraction, longest-chain timelike distance, discrete d'Alembertian,
   Benincasa–Dowker curvature/action, homology from nerve complexes. These
   establish *observable-dependent* ("O-Hauptvermutung") correspondences, not
   the full uniqueness of the continuum approximation. *Assumptions:* manifold-
   like causal sets drawn from a sprinkling ensemble; large-\(\rho_c\) limit;
   ensemble averaging where fluctuations are large. *Implication:* recovering
   geometry from order is a nontrivial reconstruction program with explicit
   invariants, not an automatic consequence of having a poset.

### 1.2 Counterexamples and open boundaries

- **Hauptvermutung is open.** The conjecture that a faithfully embeddable
  causal set at density \(\rho_c\) determines the approximating spacetime up
  to approximate isometry (Surya 2019, §3.1, p. 18) has no full proof in the
  review; only specific \(O\)-Hauptvermutungen are proved. This is a direct
  caution against claiming uniqueness of geometric reconstruction from a
  causal order.
- **Kleitman–Rothschild (KR) posets dominate entropically.** In the sample
  space of past-finite causal sets, KR posets are highly non-manifold-like and
  "static", with only three "moments of time"; a dynamics must suppress their
  overwhelming entropic presence to recover a continuum-like phase (Surya
  2019, pp. 4–5; §6.1). This is an explicit counterexample to "typical causal
  order produces geometry".
- **Naive spacelike distance fails.** In \(d>2\), the Brightwell–Gregory
  minimisation over common-past/common-future pairs is ill-behaved: because
  infinitely many pairs minimise the continuum proper time, the discrete
  minimisation almost surely returns \(2\) (Surya 2019, §4.3, p. 32). The
  Rideout–Wallden (2009) 2-link distance averages over pairs linked to both
  points; numerical evidence in \(M^3\) shows it stabilises but *overestimates*
  continuum spatial distance, and it is only a predistance (Surya 2019,
  pp. 32–33: these distance functions do not satisfy the triangle inequality).
  So "distance from causal order" is not canonical and can fail badly without
  extra structure.
- **Timelike distance is also ensemble-statistical.** Longest-chain length
  limits to proper time only in expectation with dimension-dependent constants
  and large finite-\(\rho_c\) fluctuations (Surya 2019, p. 32; Brightwell–
  Gregory 1991). Single-realisation geometry is not guaranteed.

### 1.3 Status and program implications

- **Established:** the poset kinematics, Malament's conformal theorem, BHS
  Theorem 1 and its finite-valency corollary, and the existence of order
  invariants with continuum expectations.
- **Rediscovery (program):** if our program arrives at "local order plus no
  global clock" or at "the same causal order can support inequivalent
  continuum scales", those are established (Malament; causal sets) and must be
  labelled as prior art. Our program's own fabrics are not assumed to be
  locally finite posets; if we use a poset, that is an explicit specialization.
- **New / not located:** a theorem linking the seven organization levels, or
  self-maintenance, to manifold-likeness of a causal set. We found no such
  result. The path-6 10/80 schedule result is internal to this program, not
  causal-set literature.
- **Unclaimed physical lift:** none of BHS or Malament shows that our
  self-maintaining organizations generate physical spacetime. BHS is a no-go
  for a class of Lorentz-invariant discrete structures, not a construction of
  our universe.

---

## 2. Intrinsic simulation, observational equivalence, and adaptive graphs

### 2.1 Cellular automata and automata networks

- **Turing universality \(\ne\) intrinsic universality.** Ollinger (2009,
  EPTCS 1, 199–204) defines intrinsic simulation via rescalings and a
  subautomaton relation: an injective map \(\phi\) with
  \(\phi\circ G_A = G_B\circ\phi\), plus packing/rescaling of space and time;
  intrinsic universality is simulation of every CA under such a rescaling
  (Definition 1, p. 201). He notes that intrinsic universality implies Turing
  universality but not conversely (p. 200), that intrinsic universality is
  undecidable (Theorem 3, p. 201), and that Rule 110's intrinsic universality
  is open (Open Problem 8, p. 202). Two bulking quasi-orders (injective and
  mixed) are defined and their maximal classes coincide in all known cases,
  with equality open (Open Problem 2, p. 201; Ollinger 2009). *Implication:*
  "computationally universal" and "able to simulate the same universe up to
  rescaling" are different claims; a program claiming representation
  invariance must declare the relevant bulking/simulation relation.
- **Local symmetries do not prevent universality.** Boyer and Theyssier (2009,
  STACS 2009, LIPIcs 3, 195–206) show that intrinsic universality has
  asymptotic density 1 in several symmetry-restricted families of CA
  (including outer-totalistic families containing Game of Life), with both
  increasing states and increasing neighbourhood; universality remains
  undecidable in some families. *Implication:* symmetry of the local rule is
  not by itself an obstruction to universality; conversely, universality
  does not require a specifically engineered non-symmetric rule.
- **Automata-network families (precise definition).** Ríos-Wilson and Theyssier
  (2022, arXiv:2209.09527) define a block embedding (Definition 5) and
  *intrinsic simulation between families* (Definition 7): the simulator is
  produced by a DLOGSPACE machine from the target's representation, with
  explicit time rescaling \(T(n)\) and space rescaling \(S(n)\).
  *Universal* means simulation of all circuit-representable families with
  polynomial \(T,S\); *strongly universal* means simulation of all
  bounded-degree families with constant \(T\) and linear \(S\) (Definition 13).
  Established boundary results:
  - Theorems 10 and 11: non-universal families can be hard for one dynamical
    prediction/reachability problem while easy for another, and conversely;
    so problem hardness does not imply intrinsic universality.
  - Theorem 17: an intrinsically universal CA can simulate arbitrary
    bounded-degree networks with \(O(n\log n)\) time and space overhead.
  - Theorem 18: **no family with polynomial ball growth is strongly
    universal** (constant time, linear space). This is a formal geometric
    obstruction in a specified finite automata-network model: a low-dimensional
    grid family has polynomial ball growth, while bounded-degree expanders do
    not.
  *Implication:* the contrast in the program between geometric low-dimensional
  networks and non-geometric low-diameter networks has a formal analogue:
  strong universality is obstructed by slow ball growth, but universality with
  polynomial overhead is not. *Caveat:* this is a theorem about finite
  automata networks with bounded degree and circuit representations, not about
  our endogenous event systems; do not generalize the exact obstruction
  without checking the model.

### 2.2 Causal graph dynamics (closest established formalism for adaptive causal graphs)

- **Arrighi and Dowek (2012/2013)** define *causal graph dynamics* (CGD) as
  graph transformations generated by a local rule, with bounded speed of
  information propagation on a time-varying bounded-degree graph and a
  generalized translation-invariance/homogeneity condition (arXiv:1202.1098;
  *Inf. Comput.* 223 (2013) 78–93). They prove stability under composition and
  radius-one restriction, a continuity characterization in the finite case,
  and (in the finite case) stability under inversion; the dynamics are
  deterministic in that paper.
  The paper explicitly leaves probabilistic and quantum versions, and a
  relaxation of one definition condition, as open (arXiv:1202.1098, final
  section). *Implication:* there is already a rigorous theory of homogeneous,
  causality-respecting, topology-changing local dynamics — close prior art for
  Lane A/C. It assumes bounded degree and a uniform local rule; it does not
  supply a spontaneous symmetry-breaking or decay/maintenance mechanism.
- **Martiel and Martin (2013, 2016)** develop intrinsic universality for CGD.
  In the 2016 paper (arXiv:1602.01352), intrinsic simulation of a localizable
  dynamics \(F_2\) by \(F_1\) is defined by a continuous, shift-invariant,
  bounded, injective, locally computable encoding \(E\) and a constant delay
  \(\delta\) with \(E\circ F_2 = F_1^\delta\circ E\) (Definition 3). They
  distinguish hereditary, construction and intrinsic universality; prove a
  hereditary universal CGD exists (Theorem 1), undecidability of a state
  occurrence problem (Theorem 2), and uniformity of the family of universal
  local rules (Theorem 3). The 2013 paper (EPTCS 128, 137–149) proves a
  parameterized intrinsic-universality theorem (Theorem 2.2), with a
  zero-delay construction for its particular encoding. *Assumptions:*
  generalized Cayley graphs, finite labels, bounded degree, connected graphs,
  homogeneous local rule. *Implication:* "same dynamics up to intrinsic
  simulation" is already definable for topology-changing causal graphs; our
  program should either use a comparable definition or state exactly which
  assumption (e.g. bounded degree, locality radius, homogeneity) fails in our
  model.

### 2.3 Anonymous networks: views, universal covers, fibrations

- **Views are the operational equivalence class of an anonymous node.**
  Yamashita and Kameda (1996, *IEEE TPDS* 7(1), 69–89; SFU preprint
  \texttt{anonyPt1.pdf}) define the *view* \(T^f(v)\) of a node \(v\) as the
  infinite, port-labelled, rooted unfolding tree of the network (Definition
  1). Deterministic algorithms running
  identically on anonymous processors cannot distinguish nodes with equivalent
  views; this yields exact characterizations:
  - With topology (equivalently exact size) known, leader election is solvable
    iff the graph's *symmetricity* \(\sigma(G)=1\) (Theorem 1); under no
    network-attribute information or only an upper bound, the only solvable
    networks for all four problems are trees (preprint p. 4).
  - With an upper bound on network size, each processor can construct the
    quotient graph \(G/f\) induced by the local edge labeling (Theorem 10),
    but topology recognition is not always possible.
  - Two graphs have a finite common covering iff they have isomorphic
    universal coverings (Theorem 22; cited via [2,23] in that paper).
    Hence same-size nonisomorphic graphs with the same universal cover can be
    observationally indistinguishable to anonymous deterministic algorithms.
  *Page numbers vary between the SFU preprint and the published version;
  theorem numbers above are from the preprint.* For the full model, fairness/
  activation variants and page-level audit of these and related results, see
  the companion note `02_distributed_systems_nonequilibrium.md` §1.
  *Assumptions:* anonymous processors with the same initial state, port
  numbering/local edge labels, reliable network, deterministic algorithm, and
  a stated amount of network-attribute information (none, upper bound, exact
  size, or topology). *Implication:* this is the cleanest established example
  of "same operational view, different realization" — exactly the distinction
  our program needs between observable behavior, causal realization and
  representation.
- **Fibrations generalize coverings to directed/broadcast networks.**
  Boldi and Vigna (2002, *Discrete Math.* 243, 21–66; corrected PDF 2026)
  define a graph fibration \(\varphi:G\to B\) as a morphism with the unique
  incoming-lift property (Definition 2.1, p. 5): locally an isomorphism of
  in-neighbourhoods. Theorem 2.1 (p. 6) equates epimorphic fibrations with
  equivalence relations satisfying the local in-isomorphism property; every
  node \(x\) has a universal total graph \(\tilde G^x\) (an in-tree of finite
  paths ending at \(x\); Theorem 3.2, p. 13). Nodes in one fibre cannot be
  distinguished by the corresponding anonymous computation. Theorem 4.2 (p.
  17) says fibration-prime graphs with the same universal total graphs are
  isomorphic, but this fails for non-prime graphs: all nonempty \(d\)-regular
  graphs are minimally fibred over a bouquet with \(d\) loops, so nonisomorphic
  graphs can have the same minimum base (p. 3). *Implication:* observational
  equivalence (same view/universal total graph/minimum base) is strictly
  weaker than isomorphism; any "same universe up to intrinsic simulation" or
  "representation-invariant geometry" claim must state which probes/observers
  are available, because the equivalence relation changes with them.
- **Locality lower bounds.** Linial (1992, *SIAM J. Comput.* 21(1), 193–201)
  proves that in a \(t\)-round distributed model each node sees only the
  radius-\(t\) neighbourhood; e.g. 3-colouring an \(n\)-cycle needs
  \(\Omega(\log^* n)\) rounds. *Implication:* there are sharp, model-relative
  limits on what local observers can recover; "a bounded observer cannot see
  global geometry in bounded time" is established in this model, but the
  constants and even the possibility depend on port numbering, IDs and the
  class of graphs.

### 2.4 Counterexamples and status

- **Non-universal but hard:** Ríos-Wilson–Theyssier Theorems 10–11 (see
  §2.1) refute any inference from hardness of one prediction problem to
  intrinsic universality.
- **Geometry limits strong universality:** polynomial ball growth forbids
  *strong* universality (Theorem 18); low-dimensional geometric networks are
  therefore not "just as good" as bounded-degree networks under constant
  time/linear space. This is a boundary result, not evidence that dimension is
  fundamental.
- **Observational equivalence is not isomorphism:** same universal cover /
  same minimum base / same view can hold for nonisomorphic graphs
  (Yamashita–Kameda Theorem 22; Boldi–Vigna p. 3). Conversely, isomorphism is
  sufficient but not necessary for behavioral equivalence.
- **Rule 110 and undecidability:** intrinsic universality is undecidable
  (Ollinger Theorem 3), and Turing universality does not settle intrinsic
  universality (Open Problem 8). Any claim that a specific local rule is
  intrinsically universal needs a simulation construction, not Turing
  completeness alone.
- **Status:** Established (all theorems above in their models). Rediscovery
  risk for our program: using views/universal covers/fibrations to define
  "same observable behavior" is prior art. New / not located: a general
  intrinsic-simulation/observational-equivalence theory for event-driven
  fabrics with endogenous activation, decay and no supplied bounded-degree
  interaction graph. Open: equality of injective and mixed bulking for CA;
  intrinsic universality of Rule 110; probabilistic/quantum CGD.

---

## 3. Algorithmic information theory and computational mechanics

### 3.1 Kolmogorov complexity \(K\), uncomputability, incompleteness

- **Definition and invariance.** \(K(x)\) is the length of a shortest program
  (on a universal machine) that prints \(x\) and halts, defined up to an
  additive constant independent of \(x\) (Grünwald–Vitányi 2007, §2; Li–
  Vitányi 2019). *Assumption:* an effective universal description language and
  unlimited computation; the invariance is asymptotic and only up to \(O(1)\).
- **Uncomputability.** \(K\) is not recursive; it is only upper
  semicomputable, and one cannot in general tell when the current upper bound
  is exact (Grünwald–Vitányi 2007, §2.2 property 3). *Implication:* \(K\)
  cannot serve as an operational meter for organization, scheduler
  information, or "amount of structure".
- **Monotonicity under computable evolution.** For any total computable
  transformation \(f\), \(K(f(x)) \le K(x)+O(1)\) (immediate from the
  definition: prepend the fixed program for \(f\)). Hence a closed deterministic
  computable dynamics cannot increase the Kolmogorov complexity of the *whole*
  state by more than a fixed constant from a fixed initial condition.
  Apparent growth must come from an unrecorded input/environment, from
  randomness supplied to the dynamics, or from measuring a subsystem or
  coarse-graining with a description that is not a program for the whole.
- **Chaitin incompleteness.** Chaitin (1974, *IEEE Trans. Inf. Theory* 20(1),
  10–15) proves an information-theoretic incompleteness theorem (Theorem 2):
  for a sound formal system with axiom string \(a\), a proposition
  \(I(s)\ge n\) can be proved only if \(n \le |a| + c\), where \(|a|\) is the
  length of the axiom string and \(c\) depends only on the proof system;
  Theorem 1 gives the elementary bounds on \(I(s)\) and the count of
  low-complexity strings. *Implication:* no fixed
  formal system can certify arbitrarily high specific complexity lower
  bounds; "we proved that this observed configuration is complex" has a
  formal ceiling unless the system/axioms grow or one uses relative/model-
  specific arguments.

### 3.2 Logical depth and self-organization

- **Definition.** Bennett (1988, in *The Universal Turing Machine: A
  Half-Century Survey*, pp. 227–257) defines the depth at significance \(s\)
  of a string \(x\) as the least runtime \(T(p)\) over programs \(p\) within
  \(s\) bits of the shortest program for \(x\) (Definition 1). Intuition: depth
  measures the computation/causal history embodied in an object, unlike
  \(K\), which is low for a crystal and high for random noise. *Assumption:*
  a standard universal machine and a significance parameter; depth is
  machine-independent up to reasonable factors.
- **Slow Growth Law.** Bennett's Theorem 1 proves that a random program
  generated by coin tossing has probability less than \(2^{-(s_2-s_1)+O(1)}\)
  of transforming a string into an output of \(s_2\)-significant depth larger
  than its \(s_1\)-significant depth plus the program runtime plus \(O(1)\);
  fast deterministic processes cannot rapidly create deep objects, and fast
  probabilistic processes only rarely. *Implication:* if our program measures
  "organized" by logical depth, quick local rules are constrained: sustained
  organization at increasing depth requires either slow processes, many steps,
  or improbable fluctuations relative to the depth gain.
- **Bennett's own application to self-organization.** The paper explicitly
  asks under what conditions statistical-mechanical systems can undergo
  unbounded increase of depth in infinite space and time. It notes a
  conflict: fluctuations must break translational symmetry to nucleate
  structure, but must be suppressed inside computations; irreversible noisy
  systems can correct errors and escape the Gibbs phase rule's restriction on
  reversible systems, while microscopic reversibility severely limits
  error-correction (pp. 27–28). The unbounded-increase question is left open.
  *Implication:* the program's "spontaneous organization" is precisely the
  kind of problem Bennett framed as open; it is not already solved by AIT.
  *Caveat:* the paper assumes a version of the physical Church–Turing thesis.

### 3.3 Effective complexity and the structure function

- Gell-Mann and Lloyd (1996, *Complexity* 2(1), 44–52) define *effective
  complexity* as the length of a compact description of an entity's
  regularities, and *total information* as effective complexity plus a term
  for its random aspects. *Assumption:* one must specify which regularities
  are counted; the value is not a single parameter-free scalar.
- Relatedly, the Kolmogorov structure function separates a structural (model)
  part from a random part; the "meaningful" description is the simplest model
  whose two-part description is not larger than \(K(x)\) (Grünwald–Vitányi
  2007, §6). *Implication:* if our program uses effective complexity or
  "organization measures", it must also specify the coarse-graining/model
  class; otherwise the measure is not invariant and can be gamed by adding
  irrelevant structure. This is a measure-definition caution, not a theorem
  about spontaneous organization.

### 3.4 Computational mechanics: causal states and statistical complexity

- Shalizi and Crutchfield (2001, *J. Stat. Phys.* 104, 816–879; arXiv:
  cond-mat/9907176) define the *causal states* of a stochastic process as
  equivalence classes of pasts with the same conditional distribution of
  futures (Definition 5). They prove: causal states are maximally prescient
  (Theorem 1); minimal statistical complexity \(C_\mu = H[S]\) among prescient
  rivals (Theorem 2); unique up to measure-zero equivalence (Theorem 3); and
  define the statistical complexity of a process (Definition 12). The
  \(\varepsilon\)-machine is deterministic and minimal for prediction.
  *Assumptions explicitly listed by the authors (Limitations, pp. 18–19):*
  exact joint probabilities for sequence blocks of all lengths, discrete
  values, discrete time, pure time series (no spatial extent), stationarity,
  and prediction only from the past. *Implication:* causal states are
  predictive equivalence classes, not ontic causal structure; \(C_\mu\)
  depends on the process measure and stationarity, so it cannot be silently
  applied to a single finite nonstationary trajectory. For our program,
  statistical complexity is a useful behavior-based observer tool but needs
  a specified process/measure and does not by itself certify causal
  realization. The spatial ("local causal states") extension is a later,
  heuristic/behavioral analysis (Rupe–Crutchfield 2018, *Chaos* 28, 075312;
  arXiv:1801.00515), not a theorem that coherent structures are necessary.

### 3.5 Algorithmic Markov condition (AMC)

- Janzing and Schölkopf (2008 arXiv:0804.3678; 2010 *IEEE Trans. Inf.
  Theory* 56(10), 5168–5194) replace conditional stochastic independence in
  the causal Markov condition by vanishing conditional algorithmic mutual
  information. Their Postulate 5 states \(x_j \perp\!\!\!\perp nd_j \mid pa^*_j\)
  for a DAG, where \(pa^*_j\) is the optimal joint compression of parent
  strings; the relation is defined with an unspecified "\(\approx 0\)"
  cutoff. *Assumptions:* algorithmic independence of mechanisms relative to
  background information (§2.3); causality represented by a DAG; a sound
  inference rule requires a faithfulness-like assumption (Postulate 3). The
  authors stress that \(K\) is an uncomputable idealization and that one can
  neither prove dependence nor independence by finding a compressor alone;
  they propose decidable modifications using symmetry constraints or
  resource-bounded complexity (§4). They also caution (§2.3 fn. 4) that
  quantum systems can transmit non-bit information and that Bell-inequality
  violations make some classical causal-inference rules fail. *Implication:*
  AMC is a *postulate and heuristic idealization*, not a theorem of AIT;
  applying it to our universes requires an explicit model of mechanisms,
  background information and a decidable proxy. A causal direction inferred
  from compression is at best evidence under these assumptions.

### 3.6 Counterexamples, boundaries and status

- **High \(K\) is not organization and low \(K\) is not organization:** random
  strings have maximal \(K\) but no structure; periodic strings have low \(K\)
  but no generative depth. \(K\) alone cannot define either "organized" or
  "self-maintaining".
- **Uncomputability/undecidability:** \(K\) is uncomputable; Chaitin limits
  formal certification; algorithmic independence is undecidable; AMC cutoffs
  are unspecified. Any operational test must be a specified computable
  proxy with error/assumption accounting.
- **No general self-organization theorem:** we located no primary AIT theorem
  that "spontaneous organization" follows from, or forces, an increase of a
  canonical complexity measure. Bennett's logical depth paper states the
  unbounded-depth question as open, not solved.
- **Status:** Established: invariance/uncomputability, Chaitin Theorems 1–2,
  Bennett Definition 1 and Slow Growth Theorem 1, Shalizi–Crutchfield
  Theorems 1–3 under their assumptions, the AMC postulates as postulates.
  Rediscovery risk: "closed computable dynamics cannot create unbounded \(K\)";
  "causal states are predictive, not causal"; "complexity needs a model".
  New / not located: an AIT-based necessary condition for sustained
  organization that is both computable and representation-invariant.

---

## 4. Operational quantum/gravity reconstructions

All results in this section are **conditional reconstructions** from explicit
operational axioms. None derives quantum theory or gravity from sustained
organization, self-maintenance, or intrinsic simulation. Classical probability
theory (CPT) is repeatedly a counterexample showing which axioms are doing the
work.

### 4.1 Hardy (2001): five reasonable axioms

Hardy (arXiv:quant-ph/0101012v4) states five axioms. Here \(N\) is the
maximum number of perfectly distinguishable states of a system and \(K\) is
the number of probabilities needed to specify a state:
1. **Probabilities:** stable limiting relative frequencies.
2. **Simplicity:** for each \(N\), \(K=K(N)\) takes the minimum value consistent
   with the axioms.
3. **Subspaces:** a system restricted to an \(M\)-dimensional subspace behaves
   as an \(M\)-dimensional system.
4. **Composite systems:** \(N=N_A N_B\) and \(K=K_A K_B\).
5. **Continuity:** a continuous reversible transformation between any two pure
   states.

The first four are consistent with both quantum theory and classical
probability theory; Axiom 5 (or even the word "continuous") rules out classical
theory (abstract; §Axioms). Axiom 2 is a selection/simplicity postulate, not a
dynamical law. *Implication:* "continuity/reversibility of pure-state
transformations" is load-bearing; without it, the same operational framework
yields classical theory. Our program cannot take quantum structure as forced
by composition or probabilities alone.

### 4.2 Chiribella–D'Ariano–Perinotti (2011): purification

CDP (arXiv:1011.6451; *Phys. Rev. A* 84, 012311) use five axioms — **causality**
(probability of preparations independent of later observation-test; no
signalling from the future), **perfect distinguishability**, **ideal
compression**, **local distinguishability** (bipartite states distinguished by
product experiments/local tomography), and **pure conditioning** — plus
**Postulate 1 (Purification)**: every state has a purification, and for a
fixed purifying system any two purifications are connected by a reversible
transformation on the purifying system. They derive the quantum formalism.

Key qualifications in the paper itself:
- All five axioms are satisfied by classical information theory; **purification
  is what singles out quantum theory** within the class (abstract; conclusion).
- The causality axiom is essential to their derivation; without it the
  ordinary density-matrix normalization/trace formalism is inadequate, and
  they call relaxing causality a radical generalization relevant to quantum
  gravity (conclusion; they cite Hardy's causaloid).
- Relaxing local distinguishability opens alternatives such as real Hilbert
  space quantum theory; 2-local tomography is another weakening (conclusion).
*Implication:* operational composition + causality + distinguishability do not
by themselves yield quantum theory; purification (an "ignorance about a part
is compatible with maximal knowledge of the whole" postulate) is an extra
structural principle. If our program wants quantum structure as a consequence
of organization, it must either derive purification or explain why it is
forced.

### 4.3 Masanes–Müller (2011) and Müller–Masanes (2013)

- Masanes and Müller (arXiv:1004.1483; *New J. Phys.* 13, 063001) state five
  requirements: (1) **Finiteness** (finite dimension for capacity 2);
  (2) **Local tomography**; (3) **Equivalence of subspaces**; (4) **Symmetry**
  (for any two pure states there is a reversible transformation mapping one
  to the other); (5) **All measurements allowed** (all effects on \(S_2\) are
  possible measurement outcomes). They characterize all theories satisfying
  these as **CPT and quantum theory only**; *continuity* of the reversible
  group is an optional strengthening (invoked by Hardy) that rules out CPT.
  Requirement 5 can be replaced by 5' (every non-completely-mixed state is
  perfectly distinguishable from some other state) (Lemma 9). *Implication:*
  the axioms are explicit and each can be relaxed to post-quantum GPTs; the
  derivation does not assume or derive a causal/network dynamics.
- Müller and Masanes (arXiv:1206.0630; *New J. Phys.* 15, 053040) prove that
  if physics takes place in \(d\) spatial dimensions, some events are
  probabilistic (not assuming quantum theory), and there are systems carrying
  "minimal amounts of direction information" interacting by continuous
  reversible time evolution, then \(d=3\) and two-qubit quantum theory
  (including entanglement and unitary evolution) are uniquely determined, and
  observers can infer local spatial geometry from probability measurements
  (abstract). *Implication:* this is the closest established link between
  spatial dimension and quantum structure, but it *assumes* \(d\) spatial
  dimensions, direction-carrying systems, probabilities, and continuous
  reversible evolution. It is not a derivation of dimension from computation
  or organization. It is a model for what a genuine "geometry from
  operational postulates" theorem looks like.

### 4.4 Hardy's causaloid framework (2005/2006)

- Hardy (arXiv:gr-qc/0509120, 2005; arXiv:gr-qc/0608043; *J. Phys. A* 40,
  3081, 2007) develops a probability calculus for theories with non-fixed
  causal structure. The 2006 paper applies three levels of "physical
  compression": local probabilities in a region; composite-region compression
  by a matrix; compression of those matrices into a new object, the
  **causaloid**. The causaloid encodes the predictive content of the theory
  without a background time or fixed causal structure; the framework can
  represent both classical probability theory and quantum theory.
- *Qualifications in the sources:* the 2005 paper explicitly says "we do not
  give a causaloid formulation for general relativity though we speculate that
  this is possible", and frames the work as a research program (abstract).
  The 2006 paper is a framework, not a quantum-gravity theory. *Implication:*
  "no fixed causal structure" is an established framework-level option, but
  the hard part (a dynamical causaloid obeying GR-like laws) is open. No
  physical-lift claim.

### 4.5 Quantum cellular automata and information causality

- **D'Ariano (2010, arXiv:1012.2597)** reviews an information-theoretic
  program deriving space-time/relativistic covariance and the Dirac equation
  from quantum information processing, and mentions quantum gravity as a
  possible future route (abstract). **D'Ariano and Perinotti (2017,
  *Front. Phys.* 12, 120301; arXiv:1608.02004)** derive free quantum field
  theory from a countable set of quantum systems whose interaction network
  satisfies *unitarity, homogeneity, locality, and isotropy*; in the general
  case the QCA graph is the Cayley graph of a finitely presented group, and
  Euclidean emergent space corresponds to an Abelian group; Weyl, Dirac and
  Maxwell dynamics arise in the relativistic limit. The discreteness scale is
  a heuristic (Planck scale), and non-linear/interacting QCA is left as a
  perspective (abstract). *Implication:* a computational/CA foundation of free
  relativistic fields is an established research line, but it assumes a QCA
  graph/locality/unitarity structure and does not derive interaction or
  gravity. The graph is supplied, not generated by self-maintenance.
- **Information causality (Pawłowski et al. 2009, *Nature* 461, 1101–1104;
  arXiv:0905.2292)** states that the information Bob can gain about Alice's
  data using local resources plus \(m\) classical bits is bounded by \(m\);
  \(m=0\) reduces to no-signalling. It is respected by classical and quantum
  physics and violated by all no-signalling correlations stronger than the
  strongest quantum correlations (abstract). *Implication:* a resource-
  theoretic principle can exclude post-quantum correlations without
  reconstructing quantum theory; conversely, no-signalling plus information
  causality does not establish the full quantum formalism. It is a useful
  control for our program's comparisons of classical/probabilistic/quantum
  operational models.

### 4.6 Learning-agent reconstruction in supplied Minkowski spacetime

LeMaitre and Perche (2026, arXiv:2611.03596) train a model-based RL agent to
maximise quantum mutual information between two Unruh–DeWitt detectors in a
real massless scalar field in (3+1)-dimensional Minkowski spacetime (two
spatial directions held fixed), with one detector fixed and the second moved
on a two-dimensional grid of smearing centres \((x,t)\); the agent is not
given the metric or causal structure (pp. 1–2). The learned planner's
representation is post-processed with a lightcone mask and a quadratic fit,
with conformal freedom fixed by \(g_{xx}=1\), giving \(g_{tt}\simeq -0.99988\),
\(g_{tx}\simeq 7.79\times 10^{-8}\), null slopes \(\simeq\pm0.99994\)
(pp. 7, 15).

Explicit qualifications in the paper:
- The agent "does not carry the actual metric tensor object in its memory";
  the metric is extracted with external tools (lightcone masking, conformal
  gauge fixing); the authors call this "unsatisfactory compared to the larger
  vision" (p. 15).
- The recovery of (1+1)-dimensional Minkowski causal structure "is not in and
  of itself surprising, since the causal structure is known analytically and
  is already reflected in the known field correlations from which the detector
  data are generated" (p. 15).
- Quantum mutual information contains both causally mediated and state-
  dependent/spacelike correlations, not just signalling; extensions to 3+1
  dimensions and curved spacetimes, and coordinate-change robustness tests,
  are needed (pp. 15–16).
*Implication:* this is an operational reconstruction of a conformal metric
*inside a supplied Minkowski task and grid*, not a derivation of spacetime
from nothing. It is a useful proof of principle for "geometry recovered from
an observer's predictive memory", but its own authors say the conformal-metric
readout is external and the (1+1) result is unsurprising. No physical-lift
claim.

### 4.7 Counterexamples/status summary

- **Classical controls:** CPT satisfies CDP's five axioms; Hardy's first four;
  and Masanes–Müller's five requirements leave both CPT and QT (their optional
  continuity strengthening removes CPT). So "quantum" is not forced by
  probability, composition or causality alone.
- **Load-bearing extra axioms:** purification (CDP), continuity (Hardy;
  strengthening in Masanes–Müller), local tomography/symmetry/all measurements
  (Masanes–Müller), minimal direction information and continuous reversible
  evolution (Müller–Masanes), unitarity/homogeneity/locality/isotropy on a
  supplied Cayley graph (D'Ariano–Perinotti), third-level compression
  (causaloid).
- **Unrealized lifts:** causaloid GR formulation is explicitly not provided;
  interacting QCA is open; Müller–Masanes assumes \(d\) rather than deriving
  it; LeMaitre–Perche uses supplied Minkowski and external readout.
- **Status:** Established: the conditional derivations and their axiom lists;
  the classical and post-quantum controls. Rediscovery risk: "classical
  theory satisfies most quantum axioms"; "continuity/purification does the
  work"; "causal order plus composition does not fix quantum theory". New /
  not located: a derivation of any of these axioms from sustained organization
  or intrinsic simulation. Unclaimed: quantum/gravity physical lifts.

---

## 5. Causal order and observer theory

### 5.1 Process matrices and causal nonseparability (OCB)

Oreshkov, Costa and Brukner (2012, *Nat. Commun.* 3, 1092;
arXiv:1105.4464) define a process matrix \(W\) on local input/output systems
by non-negative probabilities for all local CP maps and normalization (Eqs.
(4)–(5), p. 4). They assume quantum theory locally in closed laboratories, but
no global causal order. A process is **causally separable** if
\(W=qW^{B\prec A}+(1-q)W^{A\prec B}\) (Eq. (6), p. 4) — a mixture of definite
orders. They exhibit a causally nonseparable \(W\) violating a causal
inequality: a definite causal order gives success probability \(\le 3/4\),
while their process achieves \((2+\sqrt2)/4>3/4\) (pp. 1–4). They further
claim that in a classical limit causal order always arises (abstract).
*Assumptions/qualifications:* the framework is operational, about
correlations among local laboratories; a causally nonseparable matrix is not
by itself evidence that nature realizes indefinite causal order. The paper is
a framework plus a mathematical example, not a physical no-go theorem.

### 5.2 Time-delocalized realizations and the interpretation gap

- Oreshkov (2019, *Quantum* 3, 206; arXiv:1801.07594) notes that the
  interpretation of experiments as realizations of indefinite causal
  structure rather than simulations "has remained controversial" (abstract).
  He shows that inputs/outputs of operations in such processes are generally
  nontrivial subsystems of Hilbert spaces associated with systems at different
  times ("time-delocalized subsystems"); with respect to those subsystems the
  process is a circuit with a causal cycle. A class of isometric processes,
  including the quantum switch, admits a physical realization on such
  subsystems; the subsystem structure is in principle experimentally testable
  (abstract). This is a theoretical implementation class, not a claim that
  every abstract process matrix is physically realizable.
- Wechs, Abbott and Branciard (2023, *Nat. Commun.* 14, 1471;
  arXiv:2201.11832) show that realizations on time-delocalized subsystems
  exist for all unitary extensions of tripartite processes, including
  processes that violate causal inequalities (device-independently witnessing
  incompatibility with definite causal order), and discuss what the violation
  means; they argue it is meaningful for absence of definite causal order
  *between the variables of interest* (abstract). *Implication:* the
  mathematical nonseparability and the physical realization question are
  distinct; both definite-spacetime simulations of some protocol statistics
  and time-delocalized realizations of some processes exist. A claim of
  "physical indefinite causal order" requires specifying the operational
  variables and the implementation, not just a nonseparable matrix.
- Branciard (2016, *Sci. Rep.* 6, 26018; arXiv:1603.00043) reviews witnesses
  of causal nonseparability and the quantum switch as a physical example; this
  is within the operational process-matrix framework and inherits its
  assumptions.

### 5.3 Observer chains and influence theory

- Knuth and Bahreyni (2014, *J. Math. Phys.* 55, 112501;
  arXiv:1209.0881) start from a causally ordered set of events and an embedded
  observer (a chain of events); by consistently quantifying events relative to
  observer chains they derive the Minkowski metric and Lorentz transformations.
  They say the result suggests spacetime need not be physical but can emerge
  as the unique way an observer consistently quantifies events (abstract).
  *Assumptions (verified in the paper):* a poset of events satisfying
  reflexivity, antisymmetry and transitivity (pp. 2–3); a distinguished finite
  chain as observer, with a monotonic valuation and isotonic interval
  valuation (pp. 2–4); chain projection (forward and backward projections,
  which not all poset elements possess; p. 5 and Fig. 2); coordinated/
  linearly-related observer chains that consistently quantify mutually
  quantifiable intervals (pp. 7, 16); and the derivation assumes flat Minkowski
  structure, with the authors explicitly noting that the critical conditions
  are coordinated and linearly-related chains and that "it could very well be
  that there are posets where strict coordination is not possible" (final
  section). They hypothesize that disruption of coordination might be a
  discrete curvature; gravity itself is only a hypothesis, not derived (final
  section). *Implication:* this is a conditional reconstruction of flat
  Minkowski kinematics from observer-relative quantification; it assumes an
  event order, selected observer chains, and coordination conditions, not a
  computational self-maintenance mechanism.
- Knuth and Walsh (2019, *Ann. Phys.* 531, 1800091; arXiv:1803.09618) present
  influence theory: particles influence one another in a discrete directed
  fashion, yielding a partially ordered set of influence events; observers are
  modelled as particle/observer chains that quantify influence events; they
  develop kinematics and dynamics (abstract). *Implication:* the observer is
  an internal record-processing chain, not an external meta-observer; this is
  a useful formal stance for our project's separation of
  generator/observer/evaluator. It is a framework/program with postulates, not
  a theorem that our event systems produce Minkowski geometry.

### 5.4 Rewriting systems, discrete observers and computation

The Wolfram Institute "Causality, Observers & Computation" project page
(accessed 2026-12-31) describes hypergraph rewrite systems, causal structure of
rewriting, discrete observers (in analogy with relativistic observers),
multiway systems, and a list of open questions: discrete analogues of
classical mechanics, whether rewriting rules yield Galilean relativity,
whether entanglement is local rewriting ambiguity, whether Einstein equations
arise as large-cardinality limits, etc. *Qualification:* this is a project
vision/overview, not a peer-reviewed theorem; it explicitly lists the central
questions as open. *Implication:* it is relevant prior programmatic context for
"computation-first" foundations, but cannot be cited as evidence for a
physical lift.

### 5.5 Counterexamples and status

- **Nonseparability \(\ne\) indefinite physical order:** OCB's own classical
  limit restores causal order; Oreshkov 2019 and Wechs et al. 2023 show
  time-delocalized realizations in standard quantum theory; Branciard 2016
  frames witnesses as operational. The interpretation/implementation gap
  (Oreshkov 2019; Wechs et al. 2023) means that a causal-inequality violation
  is evidence relative to a protocol and its assumptions, not a
  device-independent proof of ontic indefinite order.
- **Observer-chain reconstruction is conditional:** Knuth–Bahreyni derives
  flat Minkowski structure from an assumed event order, chosen observer
  chains, a quantification/projection scheme, and coordinated/linearly-related
  chains; the authors note strict coordination may fail for some posets and
  treat disruption (and gravity) only as a hypothesis. It does not derive
  those conditions from computation or self-maintenance.
- **Learning-agent reconstruction is conditional:** LeMaitre–Perche supplies
  Minkowski spacetime, the detector/field model, the grid, the reward, and an
  external lightcone/conformal readout; the (1+1) result is known and
  unsurprising by the authors' own statement.
- **Status:** Established: process-matrix definitions, causal nonseparability,
  the causal inequality example, time-delocalized realization results,
  observer-chain conditional derivations (as framework results). Rediscovery
  risk: "do not assume a global causal order"; "observers are chains/records";
  "geometry is recovered from operational records, not assumed". New / not
  located: an operational theory in which sustained self-maintaining
  organization forces a specific causal order or observer structure. Unclaimed:
  physical indefinite causal order, quantum gravity, or spacetime from our
  fabrics.

---

## 6. Cross-cutting conclusions for Spontaneous Organization

### 6.1 Established constraints and tools worth importing

1. **Operational equivalence must be model-relative.** Views/universal covers
   (Yamashita–Kameda), fibrations (Boldi–Vigna), and intrinsic simulation
   (Ollinger; Ríos-Wilson–Theyssier; Martiel–Martin) all define equivalence
   relative to an explicit observer/probe class and an explicit encoding/
   rescaling. A claim of "same organization" or "same geometry up to
   representation" must specify that class. Same view/cover/minimum base does
   not imply isomorphism.
2. **Simulation needs a declared relation.** Block embedding + time/space
   rescaling + effective construction (automata networks), or a continuous
   shift-invariant injective locally computable encoding + delay (CGD), are
   concrete models. Turing universality is weaker than intrinsic universality
   (Ollinger), and hardness of one problem does not imply universality
   (Ríos-Wilson–Theyssier).
3. **Geometry can obstruct strong universality.** Polynomial ball growth
   forbids strong universality in the finite bounded-degree network model
   (Theorem 18). This is a formal reason to compare geometric low-dimensional
   and non-geometric low-diameter fabrics rather than equating fast global
   communication with dimension.
4. **Causal order fixes at most conformal geometry, and Lorentz-invariant
   discreteness with number=volume forbids finite-valency equivariant graphs.**
   Malament 1977 and BHS Theorem 1 are strong established constraints in their
   settings. They are conditional on Lorentzian manifold/full Minkowski and
   Poisson assumptions; they do not establish that our universes are
   Lorentzian.
5. **AIT forbids naive complexity-growth claims.** \(K\) is uncomputable;
   Chaitin incompleteness limits formal lower bounds; computable deterministic
   closed evolution has \(K(f(x))\le K(x)+O(1)\); logical depth has a slow
   growth law; causal states/statistical complexity depend on a stationary
   process measure; AMC is a postulate with an unspecified cutoff. Any
   organization measure must be operational, model-relative and ideally
   computable/resource-bounded.
6. **Quantum reconstructions have explicit extra axioms.** CDP's five axioms
   are satisfied by classical theory; purification singles out quantum; Hardy
   needs continuity; Masanes–Müller need local tomography/symmetry/all
   measurements (with continuity to exclude CPT); Müller–Masanes assume \(d\)
   and minimal direction information; QCA derivations assume a supplied
   Cayley-graph locality structure and treat free fields; information causality
   is a resource constraint, not a full reconstruction. Therefore quantum
   structure is not a consequence of operational composition or causal order
   alone, and certainly not yet of self-maintenance.
7. **Causal order/observer theory is conditional and operational.** Process
   matrices define nonseparability without a global order; time-delocalized
   realizations show some can be implemented within standard quantum theory;
   observer chains recover Minkowski kinematics from extra quantification and
   coordinated-chain assumptions; learning-agent geometry is reconstructed
   with external readout in a supplied spacetime. No physical-lift claim.

### 6.2 What would be new (no primary source located in this review)

These are **candidate** contributions / program targets, not established
results and not claims of novelty:

- A seven-level implication/counterexample map (planner-achievable, legally
  reachable, typical endogenous, fair-schedule robust, self-maintaining,
  self-enabling, sustained unbounded cumulative development) for causal
  fabrics, with weakest extra conditions. No source located combines these
  levels.
- A theorem relating scheduler information / intervention cost / causal-
  equivalence classes to the organization produced; the path-6 10/80 schedule
  count is an internal experimental observation, not literature.
- A self-maintaining/decay-and-repair causal-fabric model with genuinely
  generated (not supplied) connectivity, and a closure/repair theorem.
- A representation-invariant operational measure of cumulative organization
  that is not a static site/event count and is not \(K\) or \(C_\mu\) alone.
- A necessity theorem connecting sustained organization to specific causal
  structure, geometry, or quantum-like operational postulates. None of the
  reviewed frameworks derives its postulates from self-maintenance.
- An intrinsic-simulation/observational-equivalence theory for event-driven,
  possibly unbounded-degree, endogenous-activation fabrics (the existing CGD
  and anonymous-network theorems assume bounded degree, local rules, or
  supplied port/graph structure).

### 6.3 Boundaries: what not to claim

- Do not identify our fabrics with causal sets, CGDs, anonymous graphs, or
  process matrices without checking their assumptions.
- Do not infer "geometry" from connectivity or low diameter. BHS obstructs a
  finite-valency, Lorentz-invariant, number=volume discrete structure in full
  Minkowski space; Ríos-Wilson–Theyssier Theorem 18 obstructs strong
  universality for polynomial ball growth. These are model-relative boundary
  results, not general prohibitions on geometric organization.
- Do not present \(K\), \(C_\mu\), effective complexity, or logical depth as a
  canonical scalar of organization without specifying the model/measure;
  \(K\) is uncomputable and deterministic closed computable evolution cannot
  create unbounded \(K\).
- Do not cite classical controls as evidence for quantum structure; do not
  cite nonseparable process matrices as physical indefinite causal order; do
  not cite causaloid, QCA, or observer-chain derivations as physical lifts.
- Do not call a result new without an explicit search of this literature; the
  items in §6.2 are "not located", not "proved absent".

---

## 7. Bibliography (primary sources used)

1. D. B. Malament, "The class of continuous timelike curves determines the
   topology of spacetime," *J. Math. Phys.* **18**(7), 1399–1404 (1977).
2. L. Bombelli, J.-H. Lee, D. Meyer, R. D. Sorkin, "Space-time as a causal
   set," *Phys. Rev. Lett.* **59**, 521 (1987).
3. L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry
   breaking: a theorem," *Mod. Phys. Lett. A* **24**, 2579–2587 (2009);
   arXiv:gr-qc/0605006. Theorem 1 p. 4; corollaries p. 5; caveats p. 6.
4. D. Rideout, P. Wallden, "Spacelike distance from discrete causal order,"
   *Class. Quantum Grav.* **26**(15), 155013 (2009); arXiv:0810.1768.
5. S. Surya, "The causal set approach to quantum gravity," *Living Rev.
   Relativ.* **22**, 5 (2019); arXiv:1903.11544; DOI
   10.1007/s41114-019-0023-1. Hauptvermutung §3.1 p. 18; BHS §3.2 p. 21;
   distances §4.3 pp. 31–33; KR posets pp. 4–5.
6. N. Ollinger, "Intrinsically universal cellular automata," *EPTCS* **1**,
   199–204 (2009); arXiv:0906.3213; DOI 10.4204/EPTCS.1.19. Definitions
   pp. 200–201; Theorem 3 p. 201; Open Problems 2, 8, pp. 201–202.
7. L. Boyer, G. Theyssier, "On local symmetries and universality in cellular
   automata," *STACS 2009*, LIPIcs **3**, 195–206; DOI
   10.4230/LIPIcs.STACS.2009.1836.
8. M. Ríos-Wilson, G. Theyssier, "Intrinsic simulations and universality in
   automata networks," arXiv:2209.09527v2 (2022). Definitions 5, 7, 13;
   Theorems 10, 11, 17, 18.
9. P. Arrighi, G. Dowek, "Causal graph dynamics," arXiv:1202.1098;
   *Inf. Comput.* **223**, 78–93 (2013).
10. S. Martiel, B. Martin, "Intrinsic universality of causal graph dynamics,"
    *EPTCS* **128**, 137–149 (2013); arXiv:1309.1272; Theorem 2.2.
11. S. Martiel, B. Martin, "Universality of causal graph dynamics,"
    arXiv:1602.01352 (2016). Definition 3; Theorems 1–3.
12. M. Yamashita, T. Kameda, "Computing on anonymous networks, Part I:
    characterizing the solvable cases," *IEEE Trans. Parallel Distrib. Syst.*
    **7**(1), 69–89 (1996). Definition 1; Theorem 1; Theorem 10; Theorem 22
    (pagination differs between preprint and published version).
13. P. Boldi, S. Vigna, "Fibrations of graphs," *Discrete Math.* **243**,
    21–66 (2002); corrected version (2026),
    https://vigna.di.unimi.it/ftp/papers/FibrationsOfGraphs.pdf. Definition
    2.1 p. 5; Theorem 2.1 p. 6; Theorem 3.2 p. 13; Theorem 4.2 p. 17;
    d-regular example p. 3.
14. N. Linial, "Locality in distributed graph algorithms," *SIAM J. Comput.*
    **21**(1), 193–201 (1992).
15. G. J. Chaitin, "Information-theoretic computational complexity," *IEEE
    Trans. Inf. Theory* **20**(1), 10–15 (1974). Theorems 1–2.
16. P. D. Grünwald, P. M. B. Vitányi, "Algorithmic information theory,"
    in *Handbook of the Philosophy of Science: Philosophy of Information*
    (2007); 37-page preprint at
    https://homepages.cwi.nl/~paulv/papers/handbooklogic07.pdf. §2.2
    (invariance, uncomputability); §6 (structure function). See also M. Li,
    P. Vitányi, *An Introduction to Kolmogorov Complexity and Its
    Applications*, 4th ed., Springer (2019).
17. C. H. Bennett, "Logical depth and physical complexity," in *The Universal
    Turing Machine: A Half-Century Survey*, ed. R. Herken, Oxford University
    Press (1988), pp. 227–257. Definition 1; Theorem 1 (Slow Growth Law);
    self-organization discussion pp. 27–28.
18. M. Gell-Mann, S. Lloyd, "Information measures, effective complexity, and
    total information," *Complexity* **2**(1), 44–52 (1996).
19. C. R. Shalizi, J. P. Crutchfield, "Computational mechanics: pattern and
    prediction, structure and simplicity," *J. Stat. Phys.* **104**, 816–879
    (2001); arXiv:cond-mat/9907176. Definition 5; Theorems 1–3; Definition
    12; limitations pp. 18–19.
20. A. Rupe, J. P. Crutchfield, "Local causal states and discrete coherent
    structures," *Chaos* **28**, 075312 (2018); arXiv:1801.00515 (behavioral,
    not a necessity theorem).
21. D. Janzing, B. Schölkopf, "Causal inference using the algorithmic Markov
    condition," arXiv:0804.3678; *IEEE Trans. Inf. Theory* **56**(10),
    5168–5194 (2010). Postulate 5; §2.3 fn. 4; §4.
22. L. Hardy, "Quantum theory from five reasonable axioms,"
    arXiv:quant-ph/0101012v4. Axioms 1–5.
23. G. Chiribella, G. M. D'Ariano, P. Perinotti, "Informational derivation of
    quantum theory," *Phys. Rev. A* **84**, 012311 (2011); arXiv:1011.6451.
    Axioms 1–5; Postulate 1; conclusion.
24. L. Masanes, M. P. Müller, "A derivation of quantum theory from physical
    requirements," *New J. Phys.* **13**, 063001 (2011); arXiv:1004.1483.
    Requirements 1–5, 5'; continuity strengthening.
25. M. P. Müller, L. Masanes, "Three-dimensionality of space and the quantum
    bit: an information-theoretic approach," *New J. Phys.* **15**, 053040
    (2013); arXiv:1206.0630.
26. L. Hardy, "Probability theories with dynamic causal structure: a new
    framework for quantum gravity," arXiv:gr-qc/0509120 (2005); "Towards
    quantum gravity: a framework for probabilistic theories with non-fixed
    causal structure," arXiv:gr-qc/0608043; *J. Phys. A* **40**, 3081 (2007).
27. G. M. D'Ariano, "Physics as quantum information processing,"
    arXiv:1012.2597 (2010). G. M. D'Ariano, P. Perinotti, "Quantum cellular
    automata and free quantum field theory," *Front. Phys.* **12**, 120301
    (2017); arXiv:1608.02004.
28. M. Pawłowski et al., "Information causality as a physical principle,"
    *Nature* **461**, 1101–1104 (2009); arXiv:0905.2292.
29. P. A. LeMaitre, T. R. Perche, "Spacetime emergence in the memory of a
    learning agent," arXiv:2611.03596 (2026). Setup pp. 1–2; reconstruction
    pp. 7, 15; limitations pp. 15–16.
30. O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal
    order," *Nat. Commun.* **3**, 1092 (2012); arXiv:1105.4464. Eqs. (4)–(6)
    p. 4; causal inequality pp. 1–4.
31. O. Oreshkov, "Time-delocalized quantum subsystems and operations: on the
    existence of processes with indefinite causal structure in quantum
    mechanics," *Quantum* **3**, 206 (2019); arXiv:1801.07594.
32. J. Wechs, A. A. Abbott, C. Branciard, "Existence of processes violating
    causal inequalities on time-delocalised subsystems," *Nat. Commun.*
    **14**, 1471 (2023); arXiv:2201.11832.
33. C. Branciard, "Witnesses of causal nonseparability: an introduction and a
    few case studies," *Sci. Rep.* **6**, 26018 (2016); arXiv:1603.00043.
34. K. H. Knuth, N. Bahreyni, "A potential foundation for emergent
    space-time," *J. Math. Phys.* **55**, 112501 (2014); arXiv:1209.0881.
35. K. H. Knuth, J. L. Walsh, "An introduction to influence theory: kinematics
    and dynamics," *Ann. Phys.* **531**, 1800091 (2019); arXiv:1803.09618.
36. Wolfram Institute, "Causality, Observers & Computation" project page,
    https://wolframinstitute.org/research/causality-observers-computation
    (accessed 2026-12-31; project vision, open problems, no theorem used).
37. G. Brightwell, R. Gregory, "The structure of random discrete spacetime,"
    *Phys. Rev. Lett.* **66**(3), 260–263 (1991); cited in Surya 2019, §4.3.
