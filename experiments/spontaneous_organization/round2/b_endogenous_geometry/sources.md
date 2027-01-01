# B3 literature and prior-art evidence record

Access date for all URLs below: 2027-01-01. This suite is a finite exact
local-event formalization; the sources below motivate terminology and
qualification of the layer separation. No priority/novelty claim is made, and
no physical/quantum/gravity interpretation is drawn from these sources.

## External primary sources read

### 1. Pearl (2010), surgical interventions and observational nonidentifiability

- **Bibliography.** Judea Pearl, “The Foundations of Causal Inference,”
  Technical Report R-355, Cognitive Systems Laboratory, UCLA, August 2010
  (forthcoming, *Sociological Methodology*).
- **URL.** https://ftp.cs.ucla.edu/pub/stat_ser/r355.pdf
- **Read (primary text, PDF extraction).** §2.1 pp. 4–5 (association vs
  causation demarcation); §3.4 p. 29–30, Definition 6 and eq. (29) p. 30
  (“surgical” counterfactual/submodel definition); §4.3 p. 36
  (nonidentifiability by two parameterizations agreeing in `P` and disagreeing
  in `Q`).
- **Exact statements used.**
  - p. 5: “An associational concept is any relationship that can be defined in
    terms of a joint distribution of observed variables, and a causal concept
    is any relationship that cannot be defined from the distribution alone.”
  - Definition 6 (p. 29–30): counterfactual `Y_x(u)` is the solution for `Y`
    in the “surgically modified” submodel `M_x` replacing equation(s) of `X`
    by `X = x`; eq. (29) `Y_x(u) ≜ Y_{M_x}(u)`.
  - p. 36: “the construction of two parameterization of `M`, agreeing in `P`
    and disagreeing in `Q`, is sufficient to rule out identifiability.”
- **Relation to B3.** Defines the interventionist contrast used in layer L3
  (`G_eff`: vary declared signal sites while holding all other sites fixed and
  run the same local-event schedule) and motivates layer separation L3 vs L4:
  a causal influence quantity need not be recoverable from observational traces
  alone. Our worlds are deterministic local-event systems, not probabilistic
  SEMs; we do not import Pearl's d-separation/identification theorems.

### 2. Yamashita & Kameda (1996), anonymous-network views and symmetricity

- **Bibliography.** Masafumi Yamashita and Tsunehiko Kameda, “Computing on
  Anonymous Networks, Part I: Characterizing the Solvable Cases,” *IEEE
  Transactions on Parallel and Distributed Systems* 7(1):69–89, 1996.
  DOI: 10.1109/71.481599.
- **URL.** https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf
- **Read (primary text, PDF extraction).** Sections 1–3, 4 partial, 5–6
  theorem statements; specifically Definition 1 (view, p. 6), Definition 2
  (symmetricity, p. 9), Lemma 3 (p. 10, due to Norris), Theorem 13
  (pp. 28–29), FIND-TOPOLOGY problem (p. 3).
- **Exact statements used.**
  - Definition 1 (p. 6): the view `T^f(v)` is the infinite labeled rooted tree
    of all infinite walks from `v` under local port labeling `f`.
  - Definition 2 (p. 9): `σ(G) = max{s_f | f a local edge labeling}` where
    `s_f = n/|T_f|`; symmetricity measures worst-case multiplicity of similar
    views.
  - Lemma 3 (p. 10): `T(u) ≡ T(v)` iff truncated views `T^{n-1}(u)` and
    `T^{n-1}(v)` are similar.
  - Theorem 13 (pp. 28–29): `D_topology(ELECT-LEADER) ∪ S ⊂
    D_size(FIND-TOPOLOGY)`; `D_topology(ELECT-EDGE)` and
    `D_size(FIND-TOPOLOGY)` are incomparable. In particular topology
    recognition can fail under exact size information even for some graphs.
- **Relation to B3.** Provides the canonical distributed-observability analogy
  for L4: exact product-BFS trace equivalence is a deterministic finite
  analogue of view equivalence under a declared observation interface.
  Symmetricity/topology-recognition failure supports reporting observer
  equivalence classes and nonidentifiability witnesses rather than assuming
  supplied topology is recoverable. Our suite does not use anonymous ports,
  asynchronous messages or symmetricity; CE4–CE6 are finite local-event
  counterexamples, not a reproduction of their theorems.

### 3. Krebs & Verbitsky (2015), covering indistinguishability and observation depth

- **Bibliography.** Andreas Krebs and Oleg Verbitsky, “Universal covers, color
  refinement, and two-variable counting logic: Lower bounds for the depth,”
  arXiv:1407.3175v2 (2015), 25 pages.
- **URL.** https://arxiv.org/abs/1407.3175 (HTML:
  https://arxiv.org/html/1407.3175v2)
- **Read (primary text, arXiv HTML).** §1 Introduction and §2.1–2.2
  definitions/Lemmas 2.1–2.5; main theorem statement from abstract/§1.
- **Exact statements used.**
  - §1: two processors are indistinguishable up to time `t` if truncated
    universal covers `U_x^t(G) ≅ U_y^t(H)`; Angluin observed that if `H` covers
    `G` then `G` and `H` are indistinguishable in that model, so a recognizable
    class must be closed under coverings.
  - Main result: `T(n) = (2 − o(1))n` (Theorem 3.2 lower bound; upper bound
    `< 2n`); color refinement needs `(1 − o(1))n` rounds and `(2 − o(1))n` on
    disjoint unions.
- **Relation to B3.** Supports the caution that observer-recoverable geometry
  can be strictly coarser than supplied/realized topology and that finite
  observation depth may be insufficient. Our exact product BFS is a
  deterministic local-event analogue, and CE6 exhibits an exact finite depth-1
  vs depth-2 boundary; we make no universal/asymptotic depth claim and cite
  theirs as the general lower-bound context, not as a theorem about our
  worlds.

### 4. Knuth & Bahreyni (2014), influence posets and observer-chain quantification

- **Bibliography.** Kevin H. Knuth and Newshaw Bahreyni, “A potential
  foundation for emergent space-time,” *Journal of Mathematical Physics* 55,
  112501 (2014). DOI: 10.1063/1.4899081; arXiv:1209.0881v3.
- **URL.** https://arxiv.org/abs/1209.0881 (HTML:
  https://arxiv.org/html/1209.0881v3)
- **Read (primary text, arXiv HTML).** Abstract, §I–§IV.1, §II–§III and
  §IV.1–IV.2 passages; not all later sections.
- **Exact statements used.**
  - §II: influence defines a binary ordering relation; the ordering relation is
    postulated reflexive, antisymmetric, transitive, yielding a poset of
    events.
  - §IV.1: chain projection maps poset elements to pairs `(Px, \bar P x)` on a
    distinguished chain; “Such quantification results in a set of
    chain-based coordinates that are dependent on the particular chain used for
    quantification.”
- **Relation to B3.** Motivates treating observer-recoverable geometry as
  quantification relative to a declared observer chain/protocol, and separating
  causal order from any metric/coordinate representation. No metric, Minkowski
  or physical spacetime derivation is used or claimed here.

### 5. Rideout & Wallden (2009), timelike vs spacelike recovery from causal order

- **Bibliography.** David Rideout and Petros Wallden, “Spacelike distance from
  discrete causal order,” *Classical and Quantum Gravity* 26 (2009) 155013.
  DOI: 10.1088/0264-9381/26/15/155013; arXiv:0810.1768v3.
- **URL.** https://arxiv.org/abs/0810.1768 (HTML:
  https://arxiv.org/html/0810.1768v3)
- **Read (primary text, arXiv HTML).** Abstract, §I.1–I.2, §II.1–II.2 and
  definitions of causal set/link/faithful embedding; numerical sections not
  used.
- **Exact statements used.**
  - §II.1: timelike distance on a causal set is defined via the longest chain
    (number of links) and is intrinsic to the causal order.
  - §II.2: “naive spatial distance” from common past/future fails for causal
    sets faithfully embeddable in Minkowski `d > 2`; spacelike distance is
    difficult to extract from causal order, and a new proposal is needed.
- **Relation to B3.** Supplies a cautionary analogue: a causal order/effective
  causal relation does not automatically determine every geometric notion an
  observer might want. It is cited only for that distinction; we make no causal
  set, sprinkling, manifold or metric claim.

## Internal repository lineage (not external prior art)

- `DIRECTION.md` separates supplied, recoverable, intrinsic, necessary,
  emergent and representation-invariant geometry; L1–L4 refine the supplied/
  realized-active/effective-causal/observer-recoverable axis only. Intrinsic
  necessity, asymptotic emergence and physical lifts are outside this suite.
- `manuscript_necessary_fabric.md` §4.3 and §6 record direct-vs-relay
  observer/realization behavior and adaptive topology-register networks; B3
  extends those motifs into explicit four-layer definitions, minimal
  intervention hyperedges, schedule-protocol variants, recovery profiles and
  exact counterexample witnesses. `notes/necessary_fabric/stage1/` and
  `experiments/spontaneous_organization/lanes/d_geometry/` are the relevant
  internal comparison points; no frozen prior artifact was modified.

## Qualification

These sources were read as primary text in the portions listed (not
comprehensive full-text reviews of every proof). Search-result snippets were
used only as leads; statements above were checked against fetched primary
abstracts/HTML/PDF extracts. No priority claim is made for the four-layer
formalization or any counterexample.
