# B1 literature and prior-art evidence record

Access date for all URLs below: 2027-01-01.  B1 is a finite exact local-event
study of fixed versus adaptively maintained connectivity under matched memory,
formation, maintenance and communication budgets.  The sources below motivate
the problem and qualify the claims; no priority or novelty claim is made and no
physical, quantum, gravitational, curvature, dimension or agency claim is drawn.

Search queries used included: `Gross D'Lima Blasius 2006 Epidemic dynamics on an
adaptive network PDF equation threshold`; `Gross Blasius 2008 Adaptive
coevolutionary networks a review PDF`; `Imase Waxman 1991 Dynamic Steiner tree
problem SIAM Journal Discrete Mathematics`; `online network design recourse
cost maintaining connectivity dynamic Steiner tree`; `adaptive network link
rewiring cost maintenance persistence model`; `dynamic graph connectivity
recourse cost spanning tree lower bound`.  Search-result snippets were leads
only; primary text was fetched and read in the portions listed below.

## 1. Gross, Dommar D'Lima & Blasius (2006): adaptive rewiring and epidemic thresholds

- **Bibliography.** Thilo Gross, Carlos J. Dommar D'Lima, Bernd Blasius,
  “Epidemic dynamics on an adaptive network,” *Physical Review Letters* 96
  (2006) 208701, DOI 10.1103/PhysRevLett.96.208701; arXiv:q-bio/0512037v2
  (30 May 2006), 4 pages.
- **URL read.** https://arxiv.org/pdf/q-bio/0512037 (full 4-page PDF read).
- **Exact locators / statements.**
  - p. 1 abstract: networks with adaptive topology depending on node state;
    rewiring susceptibles away from infected gives assortative degree
    correlation, oscillations, hysteresis and first-order transitions.
  - p. 1 model: N nodes, K bidirectional links (constant); infection
    probability p per SI-link; recovery r; susceptible breaks SI-link and
    forms new link to random susceptible with probability w; double/self
    connections disallowed.
  - p. 1 Eq. (1): invasion threshold
    `p* = w / (<k>(1 - exp(-w/r)))`, reducing to `p* = r/<k>` at w=0 and
    `p* ~ w/<k>` for w >> r.  (Mean degree `<k> = 2K/N`.)
  - pp. 2-3: without local dynamics, rewiring separates infected and
    susceptible clusters; with dynamics the network forms loosely connected
    clusters, broadened degree distributions and positive degree correlation.
  - p. 3: apart from the invasion threshold, a lower saddle-node threshold
    appears; between them healthy and endemic states are bistable (hysteresis);
    p. 3-4 report Hopf/limit-cycle regimes.
- **Relation to B1.** Establishes that state-dependent topology adaptation can
  change invasion/persistence thresholds and produce bistability, and motivates
  asking when adaptive links help or hurt.  Its number of nodes and links is
  held constant and rewiring is not charged a memory, formation or maintenance
  budget; the pair-approximation/ODE analysis is mean-field, not an exact finite
  costed local-event comparison.  B1 does not reproduce or transfer those
  bifurcation results; n=4 exact worlds have no such asymptotic claim.

## 2. Gross & Blasius (2008): coevolutionary networks review

- **Bibliography.** Thilo Gross, Bernd Blasius, “Adaptive coevolutionary
  networks: a review,” *Journal of the Royal Society Interface* 5(20):259-271
  (2008), DOI 10.1098/rsif.2007.1229; PMC2405905.
- **URL read.** https://pmc.ncbi.nlm.nih.gov/articles/PMC2405905/ (abstract,
  §1, §2 and §3 read; later sections not read).
- **Exact locators / statements.**
  - Abstract: adaptive networks combine topological evolution with node
    dynamics; common themes include “complex dynamics and robust topological
    self-organization based on simple local rules.”
  - §1: adaptive/coevolutionary networks exhibit a feedback loop between state
    and topology (figure 1); claims that genuine adaptive-network effects
    cannot be observed in non-adaptive networks.
  - §2: road-network example; mentions engineering literature on *network
    creation games* (Scholz & Greiner 2007) as related; notes high load can
    cause link/node failures and, on longer timescales, installation of
    additional connections.
  - §3 (from review): adaptive Boolean threshold networks can self-organize
    towards critical connectivity under local rewiring; the review summarizes
    simulations of Bornholdt & Rohlf rather than proving a general theorem.
- **Relation to B1.** Supplies terminology (adaptive/coevolutionary network;
  topology-state feedback) and the general expectation that local topology
  rules can robustly self-organize.  It does not provide a matched-cost finite
  comparison of fixed versus self-built connectivity, nor a rootless/no-
  privileged-site theorem; those are the gaps B1 addresses only in its declared
  n=4 finite class.

## 3. Blin, Potop-Butucaru & Rovedakis (2009): distributed dynamic Steiner tree maintenance

- **Bibliography.** Lélia Blin, Maria Gradinariu Potop-Butucaru, Stéphane
  Rovedakis, “A Superstabilizing log(n)-Approximation Algorithm for Dynamic
  Steiner Trees,” arXiv:0902.3528v1 [cs.DC] (20 Feb 2009), 17 pages.
- **URL read.** https://arxiv.org/pdf/0902.3528 (pp. 1-10 read via extraction;
  remaining proof pages not read).
- **Exact locators / statements.**
  - p. 1 abstract: fully dynamic distributed algorithm maintaining an
    approximate Steiner tree connecting a Steiner group; cost at most
    `log |S|` times optimum; tolerates dynamism of members and network;
    self-stabilizing and superstabilizing (keeps service during
    restabilization for unaffected members).
  - p. 2 (§1): motivation that “the maintenance of long links reduces the
    network perennial” in MANET/sensor settings; cites Imase & Waxman [IW91]
    centralized online arrivals with `log |S|` approximation.
  - p. 3-4 (§2 and §3): model is asynchronous message-passing on a connected
    undirected weighted network; a Steiner tree is a connected acyclic
    subgraph spanning S; legitimacy predicate and superstabilizing passage
    predicate defined.
  - p. 4: explicitly “we assume a special node that acts as the root of the
    Steiner tree. To this end, we assume an underlying overlay that elects a
    leader within the Steiner group. ... implementation of a leader oracle is
    beyond the scope of the current work.”
- **Relation to B1.** Prior art that maintaining and restructuring connectivity
  is a real distributed problem with a cost/reconfiguration tradeoff, and an
  explicit example of a dynamic-topology construction that assumes a root or
  leader oracle.  B1 instead imposes rootlessness/no privileged site (adaptive
  rules are S4-equivariant with S4-invariant initial state; fixed worlds are
  vertex-transitive) and studies exact n=4 matched-cost local-event dynamics;
  we do not claim an approximation ratio or a distributed algorithm.

## 4. Gu, Gupta & Kumar (2013): adaptation budget versus cost in online Steiner trees

- **Bibliography.** Albert Gu, Anupam Gupta, Amit Kumar, “The Power of
  Deferral: Maintaining a Constant-Competitive Steiner Tree Online,”
  arXiv:1307.3757v2 [cs.DS] (22 Oct 2013), 28 pages; extended abstract STOC
  2013. (arXiv comments record STOC 2013; SIAM journal page
  https://epubs.siam.org/doi/10.1137/140955276 located by search but not
  fetched.)
- **URL read.** https://arxiv.org/pdf/1307.3757 (pp. 1-8, introduction and
  early technical sections read; later proofs not read).
- **Exact locators / statements.**
  - p. 1 abstract: online Steiner tree with one new point per step; only one
    edge may be added, but one existing edge may be swapped; main result a
    primal-dual single-swap constant-competitive algorithm.
  - p. 1 §1: no-recourse greedy is `O(log n)`-competitive and this is tight
    (`[IW91, AA93]`); with recourse, Imase & Waxman gave a 2-competitive tree
    with at most `O(n^{3/2})` swaps over n arrivals (`O(n^{1/2})` amortized).
  - p. 2 Theorem 1.1 (Constant Budget Algorithm): one edge swap per arrival
    maintains a spanning tree of cost at most a constant times optimal; a
    `2^{O(1/δ)}`-approximate tree can be maintained with one swap per `1/δ`
    rounds (Theorem 4.6 cited).
  - p. 2 Theorem 1.2 (Tight Amortized Budget Algorithm): `B_{1+ε}` makes at
    most `n log_{1+ε} 4 ≤ 2n/ε` swaps over n arrivals, asymptotically tight
    against known `Ω(n/ε)` lower bound [Ver12].
- **Relation to B1.** Provides rigorous prior art for the tradeoff between
  allowing topology changes (adaptation budget) and solution cost.  B1's
  formation/maintenance costs play an analogous role in a tiny finite
  local-event world; the online Steiner tree is a metric, rooted/arrival-order
  problem with global edge swaps, so its theorems do not transfer to B1.

## 5. Imase & Waxman (1991): primary full text not retrieved

- **Bibliography.** Makoto Imase, Bernard M. Waxman, “Dynamic Steiner Tree
  Problem,” *SIAM Journal on Discrete Mathematics* 4(3):369-384 (August 1991),
  DOI 10.1137/0404033.
- **Access.** SIAM page and documents-delivered/scienceopen pages returned 403
  or lacked accessible full text; only metadata and abstract-level search
  descriptions were obtained.  Statements credited to [IW91] above were read
  as secondary descriptions in Gu et al (2013) pp. 1-2 and Blin et al (2009)
  p. 2, and are flagged secondary.  Key reported results: online Steiner tree
  without rearrangement has `Θ(log n)` competitive ratio; with rearrangement
  a 2-competitive algorithm with amortized `O(√n)` swaps; departure variant
  with weaker competitiveness.
- **Relation to B1.** Context for fixed-topology versus reconfigurable-
  topology costs; not load-bearing for any B1 exact value.

## 6. Linker & Remenik (2020): dynamic edges can help or hurt survival

- **Bibliography.** Amitai Linker, Daniel Remenik, “The contact process with
  dynamic edges on Z,” *Electronic Journal of Probability* 25 (2020), paper
  no. 80, 21 pages, DOI 10.1214/20-EJP480; arXiv:1905.02641v3.
- **URL read.** https://arxiv.org/html/1905.02641v3/ (abstract, §1, §2.1,
  §2.2 main results Theorems 2.3-2.8, §2.3, §3.1-3.3 read; later proofs not
  read).
- **Exact locators / statements.**
  - §2.1: contact process with dynamic edges (CPDE) on Z; each edge opens at
    rate `vp` and closes at rate `v(1-p)`; infection rate `λ n_{t,x}`, recovery
    rate 1; `λ_0(v,p)` critical infection rate for survival.
  - §1: “increasing v implies both opening and closing edges at a quicker pace,
    and it is not at all clear which of the two effects has a stronger impact
    on λ_0.”
  - §2.2 Theorem 2.3: for `p∈(0,1]`, `lim_{v→∞} λ_0(v,p) = λ_c/p`, where
    `λ_c = λ_0(0,1)` is the standard contact-process critical parameter.
  - Theorem 2.4: for `p∈[0,1)`, `lim_{v→0} λ_0(v,p)=∞`; for each `λ>0` and
    `p<1`, small enough v makes the infection die out; extinction time
    bounded by `β_0 log(|η_0|)+β_1`.
  - Theorem 2.5: for every `v>0`, small p gives immunity (`λ_0=∞`);
    Theorem 2.6/Corollary 2.7: a threshold `p_1` separates small-v immunity
    from survival for all `v>0` when `p>p_1`.
  - §2.3 Theorem 2.8: all §2.2 results except Theorem 2.4 hold on general
    infinite vertex-transitive regular graphs (replacing `λ_c` by `λ̄_G`).
- **Relation to B1.** Direct prior art for the qualitative point that dynamic
  connectivity can help survival at high speeds and hurt at low speeds, with
  rigorous thresholds.  Their edges are state-independent and evolve on an
  infinite vertex-transitive graph with no finite memory/formation/maintenance
  cost accounting; B1 instead compares finite exact costed fixed vs adaptive
  link worlds with an explicit rootlessness restriction and shows both help and
  hurt regimes in accessibility, repair, round cost and lifetime.  No B1
  asymptotic theorem is claimed.

## 7. Internal prior source record (not re-read here)

- `notes/spontaneous_organization/round2/B3_supplied_realized_effective_observer_geometry.md`
  and `experiments/spontaneous_organization/round2/b_endogenous_geometry/sources.md`
  record primary reads of Yamashita & Kameda (1996) on anonymous-network views
  and symmetricity, and Krebs & Verbitsky (2015) on covering indistinguishability
  and color-refinement depth.  Those are internal prior evidence for the
  rootless/anonymous analogue and observer-relative geometry; B1 did not re-read
  those primaries and uses only its explicit finite vertex-transitivity /
  S4-equivariance definitions.
- Internal lineage: `DIRECTION.md` (supplied/recoverable/intrinsic/necessary/
  emergent/representation-invariant distinctions; compare fixed geometry vs
  adapting geometry); `AUTONOMOUS_ORGANIZATION_AGENDA.md`; Round-2 orientation
  Program B; B2 note §7 and B3 note §5 (both explicitly leave endogenous
  costed links and matched-cost fixed-vs-adaptive comparison open).  B1
  supplies one finite exact prototype in that declared gap and does not claim
  to settle any general/asymptotic question.

## 8. Qualification

These sources were read as primary text only in the portions listed (not
comprehensive full-text reviews of every proof).  Imase & Waxman (1991) full
text was inaccessible and is cited only as secondary/metadata context.  No
priority or novelty claim is made for any definition, identity, exact finite
number or counterexample in B1.  B1 makes no physical, quantum, gravitational,
curvature, dimension, agency or evolutionary-selection claim.
