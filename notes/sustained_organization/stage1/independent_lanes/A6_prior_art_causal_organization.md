# A6 — Prior art: sustained causal organization

Stage 1, independent lane A6. Survey bearing on: *when does a finite spacetime region sustain a
causal/dependency organization, what fixes it, and what does maintaining it cost?*

## Method and confidence discipline

- No `web_search` in this lane's allowlist. Every bibliographic detail below (year, volume, pages,
  exact title) is **unverified** and carried in the Verification debt ledger. Only high-confidence
  canonical sources appear; recent arXiv-only items are flagged as "claim in dispute".
- Where A6 and lane 4 (`sources/`) disagree, lane 4's audited record wins. Nothing here substitutes
  for the source audit.

## 1. Adaptive regulation and requisite variety (Ashby)

- Ashby, *An Introduction to Cybernetics* (1956) and *Design for a Brain* (1960): essential
  variables, ultrastability, the homeostat — the oldest formal vocabulary for a system holding its
  own organization against disturbance.
- Law of Requisite Variety: a regulator must command at least as much variety as the disturbance it
  absorbs. A counting inequality between *varieties*; not a price on a boundary transducer, and not
  a statement about multipartite dependence inside the regulator.
- Conant & Ashby (1970), "Every good regulator of a system must be a model of that system": a good
  regulator is a homomorphic image of the regulated system. Established for its stated regulation
  set-up, and **the strongest existing statement of "sustaining organization implies retained
  structure"**. Qualitative only.
- Consequence: the lane "maintenance requires retained structure" is already occupied. A new
  invariant must be strictly more specific (a multipartite split; a price under named free
  operations) or it is a re-description.

## 2. Autopoiesis, autocatalytic sets, chemical organization

- Maturana & Varela (1972/1980) *Autopoiesis and Cognition*; Varela, Maturana & Uribe (1974),
  *BioSystems* — the autopoiesis model in a (3,2) integer-space automaton, operational and
  reproduced. Eigen (1971) — hypercycles. Kauffman (1986) — autocatalytic sets of proteins.
- Hordijk & Steel (2004) — RAF sets (reflexively autocatalytic, food-generated): the first
  *decidable combinatorial* definition of a self-sustaining set (catalytically closed and
  food-generated). Established as a graph criterion with an algorithm; biological richness contested.
- Dittrich & Speroni di Fenizio (2007), *Bull. Math. Biol.* — chemical organisation theory:
  organizations are reaction sets that are simultaneously **closed** (no reaction produces outside
  the set) and **self-sustaining** (every member has a producer inside). The closest pre-existing
  formal ancestor of "sustained organization" in this repo.
- Structural observation: both RAF and chemical organizations are **subscriptions over a fixed
  reaction hypergraph**. No boundary-port/transducer object, no free-operation class, no price.

## 3. Self-maintenance, closure, persistence (Rosen; organization theory; CRNT)

- Rosen (1958; *Life Itself*, 1991) — (M,R) systems, **closure to efficient causation**. The core
  claim of relational biology; not universally accepted as formalizable, and the *realizability
  problem* is open and in dispute.
- Mossio, Saborido & Moreno (2009) — organizational account of functions; Montévil & Mossio (2015)
  — **biological organisation as closure of constraints**. A *constraint*-based (not reaction-based)
  closure notion; the most general contemporary formal-philosophical statement of self-maintenance.
- Chemical reaction network theory supplies the quantitative version: when does a mass-action ODE
  keep every species positive forever? Feinberg's deficiency theory; persistence/permanence work
  (Anderson; Craciun, Nazarov, Pantea 2013) proves persistence for restricted classes and leaves
  the general Persistence Conjecture open in stated generality.
- Viability theory (Aubin) and barrier certificates (Prajna & Jadbabaie 2004): self-maintenance =
  invariance of a set under the dynamics. **The strongest existing machine-checkable notion of
  "this organization persists"**, and the baseline our persistence claims must beat or match.
- Di Paolo (2005) — adaptivity vs. autopoiesis: a system can hold its organization *and* regulate
  its own boundary conditions. Bears on the past/future observer-access separation.

## 4. Causal discovery (and causal emergence)

- Spirtes, Glymour & Scheines (2000): d-separation, Markov equivalence, FCI with latent confounders
  (MAGs/PAGs). Pearl (2009): do-calculus, identifiability. Chickering (2002): optimal DAG
  identification / GES.
- Established: under (semi-)Markovian i.i.d. sampling the observational equivalence class is a
  well-defined combinatorial object; interventions shrink it to interventional Markov equivalence
  classes (Hauser & Bühlmann 2012), and a minimal set of interventions can identify the DAG
  (Eberhardt & Scheines 2007).
- Absent: causal discovery samples across replicates, not the sustained organization of one region.
  No free-operation price, and its assumptions (acyclicity, faithfulness, i.i.d. rows, no selection)
  are exactly what a self-maintaining region violates.
- Causal emergence: Hoel, Albantakis & Tononi (2013), *PNAS* — coarse-graining can beat
  fine-graining under effective information (EI). **Disputed**: Dewhurst (2021), *Thought*, argues
  EI-based causal emergence is not a measure of causality; Rosas et al. (2024, arXiv) offers a
  computational-emergence alternative. Treat as a claim in dispute.
- Novelty caution: our "multipartite dependence matters when every cut looks identical" sits next to
  causal-emergence's "coarse-graining can beat fine-graining". The differentiator must be
  *cut-invariance* (all cuts equal) plus a *price*, not the partition move itself.

## 5. Distributed self-stabilization and repair

- Dijkstra (1974), *CACM* — self-stabilizing ring: from *any* initial state, finite steps reach a
  legitimate set of states. Schneider (1993), *ACM Computing Surveys* — closure + convergence,
  silent stabilization, complexity measures. Dolev (2000), *Self-Stabilization* (MIT Press).
  Gouda & Multari (1991) — stabilizing communication protocols. Angluin, Fischer & Jiang
  (2006/2008) — self-stabilizing population protocols.
- Fault tolerance: Pease, Shostak & Lamport (1980); Lamport, Shostak & Pease (1982) — Byzantine
  agreement and `3f+1` thresholds. The canonical *quantitative* price for maintaining global
  consistency under local adversarial corruption, and a natural comparator for any cost number.
- Self-reproduction and repair: von Neumann (1966, ed. Burks), *Theory of Self-Reproducing
  Automata* — universal constructor + blueprint. Embryonics / self-healing surveys (Ortega &
  Tyrrell; Ghosh et al. 2007) apply automata-style repair to hardware.
- Key gap: self-stabilization is a liveness/safety property over state sequences on a *fixed*
  interaction graph. It bounds steps, messages, or states — **not the structure of the dependency
  relation across a boundary**, which is our object.

## 6. Causal sets and the spacetime-ordering tradition

- Bombelli, Lee, Meyer & Sorkin (1987), *PRL* — spacetime as a locally finite partial order.
  Malament (1977), *J. Math. Phys.* — in the continuum, chronological structure determines the
  conformal geometry up to a conformal factor: causality is already most of the geometry.
- **Sharpest novelty caution in this survey**: "the causal dependency structure of a region" is not
  a new object. What can be new is a *scaling / free-operation / price* structure over a discrete
  causal order, not the order itself.
- Causal-set-to-manifold reconstruction (the "Hauptvermutung") is a **known open problem**; cite as
  open, do not lean on it. Sorkin's causal-set dynamics / transitive-percolation-style models:
  author-level confidence only (verification debt).

## 7. Operational quantum reconstruction and resource theories

- Hardy (2001); Chiribella, D'Ariano & Perinotti (2011); Masanes & Müller (2011) — quantum theory
  from operational axioms. Barrett (2007) — generalized probabilistic theories. Established: the
  GPT/OPT framework is a legitimate reconstruction; individual axioms are contested in detail but
  standard in the field.
- Coecke, Fritz & Spekkens (2016), *Information and Computation* — the canonical resource-theory
  template: specify free operations, define the monotone/price, prove a conversion impossibility.
- **This is where our separation discipline has its prior art.** "Allowed-operation separation" and
  "a price inequality obstructs conversions" is exactly that template. An obstruction is not a
  physical energy cost unless thermodynamics is imposed — Brandão, Horodecki, Ng, Oppenheim &
  Wehner (2015), *PNAS*, second laws of quantum thermodynamics, is the cautionary example.
- Absent: no resource theory for the *sustained causal organization of a spacetime region*. Existing
  resource theories are over states of a fixed composite system, not over boundary transducers whose
  organization must hold over time.

## 8. Information individuality and boundaries

- Krakauer, Bertschinger, Olbrich, Flack & Ay (2020), *Theory in Biosciences* — information theory
  of individuality: an individual is a set of components whose dynamics maintains a distinguishable,
  persistent information structure, decomposed into self-maintaining subset and environment. Closest
  prior art in an information-theoretic idiom. Simon (1962) — near-decomposability as the structural
  reason complex systems consist of persistent subassemblies.
- Markov blankets (Kirchhoff, Parr, Palacios, Friston & Kiverstein 2018) — a conditional-independence
  criterion for a system's boundary. **Critique**: Bruineberg, Dolega, Dewhurst & Baltieri (2022),
  *BBS*, "The Emperor's New Markov Blankets" — blanket individuation is largely a modelling choice.
- Gap: individuality and blankets instantiate the same boundary/party picture we use. Our "forget
  interior, keep the boundary relation" framing is *close* to prior art; cite it, do not claim it.

## 9. Universality

- Turing (1936/37); von Neumann (1966) universal constructor; Cook (2004), *Complex Systems* — Rule
  110 universal. Wolfram (2002) "class 4" — heuristic, not an established classification. Ollinger
  (2008) survey; Siegelmann & Sontag (1995) — rational-weight RNNs Turing-complete.
- Relevance: universality is the danger condition. If sustained organizations form a universal
  class, *no* invariant can separate them on computability grounds; only a resource/price invariant
  can. State this as a limitation, not a hypothesis.

## What is established vs. open

| Area | Established | Open / disputed |
|---|---|---|
| Requisite variety / good regulator | Variety counting; homomorphism under its own conditions | Necessity for real physical regulators |
| Autocatalytic / chemical organization | RAF and organization closure decidably definable | Biological richness; link to a *boundary* |
| Closure to efficient causation | Definitional framework | Realizability problem |
| CRNT persistence | Persistence for restricted network classes | General persistence/permanence |
| Viability / barrier certificates | Set-invariance certificates sound | — (baseline to beat) |
| Causal discovery / emergence | Markov equivalence; intervention identifiability; EI formalization | Applicability to one region; whether EI measures causality |
| Self-stabilization | Convergence from arbitrary state; 3f+1 thresholds | Cost of maintaining *structure*, not state legitimacy |
| Causal sets | Malament's theorem; discrete poset framework | Hauptvermutung open |
| Operational reconstruction | GPT/OPT framework; resource template | No resource theory for region organization |
| Individuality / blankets | Information decomposition; blanket criterion | Blanket individuation critiqued |
| Universality | Rule 110, universal constructors | Whether our org class is universal |

## Novelty caution (honest assessment)

1. **"Causal structure of a region" is old.** Malament (1977) and causal sets own it.
2. **"Maintenance implies retained structure" is old.** Conant & Ashby (1970), Rosen's closure, and
   Krakauer et al. (2020) each state a version. Cite; do not claim as a finding.
3. **"Price under free operations" is old.** Coecke, Fritz & Spekkens (2016) is the template. Our
   contribution can only be that a *specific* invariant is not determined by the standard baselines
   (flattening rank / MPO bond dimension, causal-state class count, observability rank, truth-table
   row count) and that its obstruction is not one of those baselines in disguise. `context.md`'s
   stop-rule for algebraically determined metrics is non-optional here.
4. **The narrow opening that survives.** A *boundary-transducer* invariant not determined by cut-wise
   dependence structure, plus a price inequality under a *named* causal/wiring free-operation class,
   plus a decision task (sensor placement, partition retention, simulator partitioning) where it
   beats an inexpensive baseline. That conjunction has no clear single ancestor here.
5. **Multipartite dependence itself is not novel.** Multipartite entanglement and multipartite
   mutual-information literatures are deep and are **verification debt for lanes 2/3**; a novelty
   claim framed as "multipartite dependence matters" is at real risk.

## Findings

- Closest formal ancestors of "sustained organization": **chemical organization theory** (closure +
  self-sustaining) and **viability/barrier certificates**. Neither has a boundary transducer, a
  free-operation class, or a price inequality.
- Closest information-theoretic ancestor: **information individuality** (Krakauer et al. 2020), which
  is explicitly boundary-shaped — overlap risk is high and must be managed by citation.
- Closest template for our *method*: the resource-theory template (Coecke-Fritz-Spekkens), not
  cybernetics or causal discovery. Universality is a hard ceiling on any purely structural invariant.

## Surprises

- Conant & Ashby's good-regulator theorem is a *structural* theorem, far closer to our "organization
  implies retained structure" framing than the cybernetics literature usually gets credit for.
- The strongest existing *quantitative* price for sustaining global organization under local
  adversarial damage is the Byzantine `3f+1` threshold — not step counts in self-stabilization, and
  nothing in autopoiesis.
- Self-stabilization's *closure + convergence* pair is nearly the shape of a "sustained organization"
  property, yet the field is silent on the *structure* of the dependency relation across a boundary.
  Cleanest gap found.
- Malament's theorem is a genuine threat to novelty and is almost never mentioned in the
  self-organization literature.

## Open questions

1. Is there a published notion of *closure* on a boundary-transducer object (rather than a reaction
   set or a constraint set)? If so it may subsume our target.
2. Does the multipartite-dependence literature already contain a cut-invariant quantity matching our
   candidate? Lanes 2/3 should check before any novelty claim.
3. Where do Markov blankets / information individuality draw the line between modelling choice and
   intrinsic boundary, and does our boundary step inherit Bruineberg et al.'s critique?
4. Which price is the honest comparison class: self-stabilization step/message cost, Byzantine
   threshold, or a resource monotone? The survey suggests self-stabilization step count.
5. Does universality of the dynamics class make any price invariant vacuous, or can a price survive
   universality the way resource monotones survive universal computation?

## Verification debt ledger

- **All** bibliographic metadata here is unverified (no `web_search`): years, volumes, pages, exact
  titles, and attributed statements must be checked by lane 4 before entering a proof or report.
- High-risk items cited from memory: Coecke, Fritz & Spekkens (2016) venue/pages; Brandão et al.
  (2015) pages; Anderson (2011) / Craciun, Nazarov, Pantea (2013) exact class statements (do **not**
  quote a persistence claim unverified); Malament (1977) exact scope of the theorem; Angluin,
  Fischer & Jiang venue/year; Ollinger (2008) venue; Kirchhoff et al. (2018) and Bruineberg et al.
  (2022) details; Hoel, Albantakis & Tononi (2013) EI definition (revised in later papers — quote
  only with a version marker); Krakauer et al. (2020) exact individuality criterion.
- Deliberately omitted (could not state at high confidence): primary references for
  "polycomputing"/"causal structure of computation" claims; exact status detail of the causal-set
  Hauptvermutung; quantitative self-repair bounds from embryonics.
