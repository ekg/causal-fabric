# Lane D — Prior-art and primary-source ledger

All external sources below were retrieved on 2026-12-31 via `web_search` and
`fetch_content` and read from the fetched primary text (PDF extraction page
markers retained).  Search snippets were used only as leads.  No claim below
rests on a snippet alone.

## Primary sources read

### 1. Expander boundaries, Cheeger inequality, logarithmic diameter
- **Citation.** Shlomo Hoory, Nathan Linial, Avi Wigderson, "Expander Graphs
  and Their Applications," *Bulletin of the American Mathematical Society*
  43(4):439–561 (October 2006), DOI 10.1090/S0273-0979-06-01126-8.
- **URL read.** https://www.cs.huji.ac.il/~nati/PAPERS/expander_survey.pdf
  (also https://www.math.ias.edu/~avi/PUBLICATIONS/ABSTRACT/hlw06ab.pdf for
  metadata).
- **Exact locations.**
  - Definition 2.1 (edge boundary `∂S`, edge expansion ratio
    `h(G)=min_{|S|<=n/2}|∂S|/|S|`) and Definition 2.2 (expander family),
    §2.1, p. 452.
  - Theorem 2.4 (discrete Cheeger inequalities
    `(d-λ2)/2 <= h(G) <= sqrt(2d(d-λ2))`), §2.3, p. 454; restated as
    Theorem 4.11 with Definition 4.10, §4.5, p. 474.
  - Diameter consequence: expander `(n,d,α)` graph has diameter `O(log n)`
    via ball growth `|B(x,r+1)| >= (1+ε)|B(x,r)|` while `|B(x,r)| <= n/2`,
    §2.4, p. 455.
- **How used.** Grounds our interpretation of boundary/isoperimetry as an
  operational geometry observable (Definition 2.1) and the fact that
  bounded-degree expanders have `O(log n)` diameter while retaining linear edge
  expansion.  We cite the asymptotic theorem; we do **not** claim asymptotic
  expansion from our finite n<=20 enumeration.  Our finite data show a partial
  reversal at n=16 (expander16 m=8 edge boundary 6 < torus/Q4 8), recorded as a
  boundary of finite-size inference.

### 2. Causal-set dimension estimators and finite-order limitations
- **Citation.** Sumati Surya, "The causal set approach to quantum gravity,"
  *Living Reviews in Relativity* (2019), arXiv:1903.11544v2,
  DOI 10.1007/s41114-019-0023-1.
- **URL read.** https://arxiv.org/pdf/1903.11544 (78 pp.).
- **Exact locations.**
  - §4.1 "Spacetime dimension estimators," pp. 27–29.
  - Ordering fraction `r = 2R/(n(n-1))`, Eq. (14), p. 27.
  - Myrheim–Meyer expectation
    `⟨R⟩/⟨n⟩^2 = Γ(d+1)Γ(d/2)/(4Γ(3d/2)) ≡ f0(d)`, Eqs. (17)–(18), p. 28.
  - Explicit caveat that fluctuations in `⟨R⟩` are large, the right dimension
    cannot be obtained from a single realisation but requires ensemble
    averaging, and an order invariant agreeing with a dimension value does not
    imply the causal set is manifold-like, p. 28.  k-chain estimators Eq. (19),
    p. 29.
- **How used.** Supports the discipline that no single order/dimension scalar
  is "the" geometry and that finite-sample estimators need declared regimes and
  caveats.  Our lane is not a causal-set sprinkling study and makes no
  Lorentzian/continuum claim; we only transfer the caution about scalar
  dimension estimators and non-manifold-like orders to finite operational
  ball-growth profiles.

### 3. Operational individuality, informational closure and boundary titration
- **Citation.** David Krakauer, Nils Bertschinger, Eckehard Olbrich, Nihat Ay,
  Jessica C. Flack, "The Information Theory of Individuality,"
  arXiv:1412.2447v1 [q-bio.PE], 8 Dec 2014; later version *Theory in
  Biosciences* 139:209–223 (2020), DOI 10.1007/s12064-020-00313-7.
- **URL read.** https://web.ics.purdue.edu/~drkelly/KrakaueretalInformationTheoryIndividuality2014.pdf
  (17 pp. PDF, arXiv v1).
- **Exact locations.**
  - Informational closure `nC = I(S_{n+1}; E_n | S_n)` and sufficiency,
    pp. 8–9; autonomy/closure identities p. 9.
  - Boundary titration procedure: "By incrementally titrating the
    system/environment boundary (inclusion and exclusion criteria) we expand
    the individual to be the largest set of processes which upon further
    addition is no better at predicting its future than the previous largest
    set," p. 13.
  - Robustness/self-preservation requirement ("mechanisms that monitor internal
    states and ensure that deviations are minimized"), p. 14.
- **How used.** Informs our operational internal/external separation measures:
  external-site ablation plus write restriction to the core, and reporting the
  external-read and ablation sensitivity of repairs.  Their measure is
  informational/ensemble-based; ours is exact deterministic intervention cost
  in finite event worlds.  We do not claim our proxy equals their
  mutual-information individuality measure.

### 4. Behavior-driven local causal states and lightcones
- **Citation.** Adam Rupe, James P. Crutchfield, "Local Causal States and
  Discrete Coherent Structures," arXiv:1801.00515v1 [cond-mat.stat-mech],
  1 Jan 2018.
- **URL read.** https://arxiv.org/pdf/1801.00515 (27 pp.).
- **Exact locations.**
  - Past/future lightcone random-variable definitions `L^-(r,t)` and
    `L^+(r,t)` with finite propagation speed `c`, Eqs. (1)–(2), pp. 4–5.
  - Local causal equivalence `ℓ^-_i ~ε ℓ^-_j ⇔ Pr(L^+|ℓ^-_i)=Pr(L^+|ℓ^-_j)`,
    Eq. (3), p. 5.
- **How used.** Neighboring-field precedent for behavior-driven causal
  horizons extracted from local predictability rather than supplied
  coordinates.  Their cellular-automaton setting assumes a regular lattice
  `L = Z^d` and global time slices; our lane deliberately avoids these and
  defines horizon depth by dependency chains in event read/write semantics.
  Their framework motivates the horizon measure; it does not underwrite any
  claim about our finite rule family.

### 5. Autopoiesis: organization, boundary and self-maintenance
- **Citation.** Francisco G. Varela, Humberto R. Maturana, Ricardo Uribe,
  "Autopoiesis: The Organization of Living Systems, Its Characterization and a
  Model," *BioSystems* 5(4):187–196 (May 1974), DOI
  10.1016/0303-2647(74)90031-8.
- **URL read.** https://homepages.math.uic.edu/~kauffman/MUV.pdf (10 pp.;
  PII 0303-2647(74)90031-8).
- **Exact locations.**
  - Autopoietic organization defined as a network of productions of components
    that recursively participate in the same network and realize it as a unity
    in space, p. 188 (PDF p. 2, §3).
  - "The necessary feature is the presence of a boundary which is produced by
    a dynamics such that the boundary creates the conditions required for this
    dynamics," pp. 191–192 (PDF pp. 5–6).
  - Six-point determination key, including step 4 (boundary components through
    preferential neighbourhood relations) and step 5 (boundary produced by
    interactions of components), pp. 192–193 (PDF pp. 6–7).
- **How used.** Conceptual precedent that boundary and internal production are
  mutually constitutive and that a unity's organization is not a static
  spatial arrangement.  Our lane contains no physical/biological claim; the
  chain rule uses a much weaker formal local-event surrogate.  The 1974 model
  itself is a two-dimensional grid with random motion/decay; our worlds are
  finite asynchronous event systems with supplied potential adjacency.

### 6. Locality in distributed graph algorithms
- **Citation.** Nathan Linial, "Locality in Distributed Graph Algorithms,"
  *SIAM Journal on Computing* 21(1):193–201 (February 1992), DOI
  10.1137/0221015.
- **URL read.** https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf
  (9 pp.).
- **Exact locations.**
  - Model: each node collects data from distance `t` in `t` time units; "It is
    clear that the present model allows us to compute every function of G in
    time O(diameter(G)). After this amount of time every processor obtains
    complete knowledge of both G and ID," p. 194.
  - Theorem 2.1 (MIS on an n-cycle requires `(1/2)(log* n - 1)` time; coloring
    cycle also), p. 195.
  - Theorem 2.2 (2-coloring a labeled `2n`-cycle requires at least `n-1`
    units), p. 196.
  - Theorem 3.1 (coloring d-regular tree of radius r in time `<= 2r/3` needs
    at least `Ω(sqrt d)` colors), p. 198.
  - Neighborhood graph construction `N_t(G)`, Proposition 2.3, p. 197.
- **How used.** Supports the general locality principle that local views of
  depth `t` cannot see beyond the radius-`t` neighborhood, and that diameter
  is the radius at which a node can learn the whole graph.  We use this as
  context for causal-horizon definitions; our measure is dependency-chain depth
  in an event semantic system without a synchronous round clock, so the
  synchronous lower bounds are not imported as theorems.

### 7. Anonymous networks, views and topology recognition
- **Citation.** Masafumi Yamashita, Tsunehiko Kameda, "Computing on Anonymous
  Networks, Part I: Characterizing the Solvable Cases," *IEEE Transactions on
  Parallel and Distributed Systems* 7(1):69–89 (1996).
- **URL read.** https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf
  (43 pp. manuscript version).
- **Exact locations.**
  - Network model: asynchronous anonymous processors, no local clocks, p. 5.
  - Definition 1 (view as infinite labeled rooted tree of walks), p. 6;
    Lemma 3: views are equal iff truncated views at depth `n-1` are equal,
    p. 10.
  - Definition 2 (symmetricity), p. 9; topology-recognition solvability
    characterized by symmetricity and 1-/2-factors (abstract, p. 1).
- **How used.** Prior-art boundary for "operational local indistinguishability
  of graph topologies": anonymous local views can identify only up to
  covering-equivalent structures and worst-case symmetric views.  This is
  directly relevant to our Q4/torus representation-equivalence finding and to
  the general warning that supplied labels need not be recoverable from local
  behavior.  Our finite-event semantics is more restrictive than their model
  (uniform deterministic local rules, one-site writes, no message passing or
  IDs), so no direct transfer of their solvability classification is claimed.

### 8. Universal covers, color refinement and local indistinguishability depth
- **Citation.** Andreas Krebs, Oleg Verbitsky, "Universal Covers, Color
  Refinement, and Two-Variable Counting Logic: Lower Bounds for the Depth,"
  LICS 2015, pp. 689–700; arXiv:1407.3175v2, DOI 10.1109/LICS.2015.69.
- **URL read.** https://arxiv.org/pdf/1407.3175.pdf (25 pp.).
- **Exact locations.**
  - Abstract: minimum truncation depth `T(n) = (2 - o(1)) n`; construction
    `T(n) >= 2n - 16 sqrt(n)`, p. 3.
  - Lemma 2.6: truncated universal-cover isomorphism at depth `i` equals
    equality of color-refinement colors `C_i`, p. 8; Lemma 2.7 upper bound
    `2n-1`, p. 9.
  - Cover-indistinguishability discussion (Angluin): if `H` covers `G`, the
    two graphs are indistinguishable in anonymous local computation, p. 2.
- **How used.** Context for the information limit of bounded-depth local views
  and for why operational indistinguishability is the right benchmark rather
  than external labels.  Our lane's Q4/torus equivalence is a full graph
  isomorphism, a stronger and simpler case than covering equivalence; we do
  not claim their depth bound as a theorem about our event semantics.

### 9. Degree-preserving rewiring as a matched-constraint null model
- **Citation.** Sergei Maslov, Kim Sneppen, "Specificity and stability in
  topology of protein networks," *Science* 296(5569):910–913 (3 May 2002),
  DOI 10.1126/science.1065103; arXiv:cond-mat/0205380v1.
- **URL read.** https://arxiv.org/pdf/cond-mat/0205380 (17 pp.).
- **Exact locations.**
  - Null-model rewiring "all proteins have exactly the same connectivity as in
    the original one, while the choice of their interaction partners is
    totally random," p. 2.
  - Directed rewiring algorithm preserving in- and out-degree, p. 3.
  - Interpretation of anti-correlations as localizing perturbation effects,
    pp. 6–7.
- **How used.** Methodological precedent for controlled null comparisons that
  hold a constraint fixed while changing partner choice.  Our lane's
  matched-budget and degree-matched pairs (cube_Q3 vs Wagner M8 at n=8, 3
  regular; cube_Q4 vs circulant16(1,2) at n=16, 4 regular) follow the same
  principle: a difference cannot be attributed to site count, degree, edge
  count or diameter when those are matched.  We did not implement Maslov–
  Sneppen degree-preserving random ensembles; this is a declared deviation and
  a residual gap.

### 10. Edge-isoperimetric inequality for the grid
- **Citation.** Béla Bollobás, Imre Leader, "Edge-isoperimetric inequalities
  in the grid," *Combinatorica* 11:299–314 (1991), DOI 10.1007/BF01275667.
- **URL read.** https://digitalcommons.memphis.edu/facpubs/4558/ (abstract and
  publication metadata; full text not retrieved).
- **Exact location.** Abstract: for `A ⊂ [k]^n`, if `k n / 4 <= |A| <= 3 k n /
  4` then there are at least `k n - 1` edges between `A` and its complement;
  best possible; extremal sets do not form a nested family.
- **How used.** Establishes that grid edge isoperimetry is a nontrivial
  function of side length and subset size (not a generic "low boundary"
  property); our exact n=16/n=64 finite profiles are for small fixed grids and
  should not be mistaken for the asymptotic theorem.  Only abstract read; no
  theorem number or proof-level detail is claimed.

### 11. Multi-scale intrinsic dimension of unweighted networks
- **Citation.** Ilaria Macocco, Aldo Mira, Alessandro Laio, "Intrinsic
  dimension as a multi-scale summary statistics in network modeling,"
  *Scientific Reports* 14, article 17756 (2024), DOI
  10.1038/s41598-024-68113-3.
- **URL read.** https://www.nature.com/articles/s41598-024-68113-3 (HTML full
  text, Methods).
- **Exact locations.**
  - Methods "Estimating the ID of a graph": discrete I3D estimator based on
    counts within two integer radii `R1`, `R2>R1`, Eq. (3); scale-dependent
    `ID` signature.
  - Discussion: for geometric networks the ID tends to a plateau as scale
    grows; for non-geometric networks "the ID curve is typically a complex
    function of the scale, exhibiting no clear plateau"; "it is easy to change
    it almost entirely by adding even a single extra link."
- **How used.** Supports our empirical caution that a ball-growth/dimension
  estimate on finite non-geometric networks is scale- and perturbation-
  sensitive and cannot be treated as a single scalar geometry label.  Our
  descriptive log-log fits over k=1..3 are not their I3D likelihood estimator;
  we cite the conceptual caution, not a numerical comparison.

### 12. Discreteness without Lorentz symmetry breaking (neighboring-field boundary)
- **Citation.** Luca Bombelli, Joe Henson, Rafael D. Sorkin, "Discreteness
  without symmetry breaking: a theorem," *Modern Physics Letters A* 24:2579–
  2587 (2009), arXiv:gr-qc/0605006v1 (2006), DOI
  10.1142/S0217732309031958.
- **URL read.** https://arxiv.org/pdf/gr-qc/0605006 (7 pp.).
- **Exact locations.**
  - Theorem 1: no measurable equivariant map from Poisson sprinklings of
    Minkowski space to directions, p. 4.
  - Finite-valency corollary: no finite-valency graph can be associated to a
    sprinkling consistently with Lorentz invariance, p. 3 and p. 5.
- **How used.** Background boundary on physical lifts: our declared graph
  families are finite supplied potential adjacencies, not claimed emergent
  Lorentzian geometry.  The theorem motivates the program's warning not to
  equate a graph structure with physical spacetime; it is not used as a
  premise in any finite lane result.

## Search queries used (leads only; all load-bearing claims read in primary text)
- Expander survey, edge expansion, Cheeger, diameter.
- Causal set dimension estimators / ordering fraction review.
- Information theory of individuality, boundary, self-maintenance.
- Local causal states and discrete coherent structures.
- Varela–Maturana–Uribe autopoiesis boundary.
- Linial locality distributed graph algorithms; Yamashita–Kameda anonymous
  networks; Krebs–Verbitsky universal covers/color refinement.
- Degree-preserving randomization null models.
- Grid edge-isoperimetric inequality.
- Multi-scale intrinsic dimension of networks, ball growth.
- Causal horizon/causal cone operational definitions (arrived at Rupe–
  Crutchfield lightcones; no physical horizon claim).

## Established / rediscovered / new (no priority claim)
- **Established (external):** expander edge expansion/Cheeger and `O(log n)`
  diameter (Hoory–Linial–Wigderson); grid isoperimetric inequality
  (Bollobás–Leader); causal-set dimension estimators and their fluctuations
  (Myrheim, Meyer, via Surya); local causal states/lightcones
  (Rupe–Crutchfield); anonymous local views/topology recognition limits
  (Linial; Yamashita–Kameda; Krebs–Verbitsky); autopoietic boundary
  production (Varela–Maturana–Uribe); informational closure/boundary
  titration (Krakauer et al.); degree-preserving rewiring null models
  (Maslov–Sneppen); scale-dependent network intrinsic dimension and its
  instability (Macocco et al.); finite-valency obstruction (Bombelli–Henson–
  Sorkin).
- **Rediscovered standard facts in this lane (not novel):** `Q4 ≅ C4 □ C4 =
  torus4x4`; star has vertex boundary 1 for leaf subsets but connectivity 1;
  complete graph has boundary `n-m`; hypercube has diameter `log2 n` but
  higher-dimensional ball/isoperimetry; expander diameter `O(log n)`.
- **Lane-specific exact finite results (no priority claim):** the matched
  budget profile map at n=6/8 showing topology-invariance of formation,
  prevention, removal, single/double/triple damage and environment-ablated
  repair; exact goal-state multiplicity and producer-sum distributions;
  exact n=16/n=20 subset isoperimetry and n=64 ball/cut/m=4 profiles; the
  partial reversal at n=16 (`expander16 m8 edge boundary 6 < torus/Q4 8`);
  the representation-equivalence null (Q4/torus) and successor contrast
  (circulant16(1,2)); the demonstration that descriptive k=1..3 log-log
  slopes misestimate grid/torus/hypercube growth.  These are finite
  certificates and a synthesis map, not claims of literature novelty.
