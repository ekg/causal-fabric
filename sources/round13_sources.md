# Lane A8 — Round 13 primary-source ledger (reference-free domains/morphisms, closure/chemistry/hierarchy, identifiability, computation/cybernetics)

Narrative ledger, candidate verdicts and open gaps: `sources/round13_findings.md`. Claim rows: `sources/round13_claims.tsv`.

**Legend.** **Direct** = definition/statement/theorem/quote read in the primary text fetched by this lane (arXiv PDF, open PDF/OSTI preprint, archive.org OCR text, or publisher HTML/abstract body where noted). **Abstract/metadata** = only the official abstract (Crossref/PMC/publisher page) or bibliographic metadata was fetched; full text was not inspected. **Reported** = bibliographic record, or a statement quoted inside another inspected source, without inspecting the primary text. **Researcher inference** = this lane's audit judgement (novelty verdicts are search-based and not proofs of absence).

**Counts.** 52 new Round-13 ledger entries (51 distinct works plus one Round-13 fetch-attempt update): **11 Direct**, **39 Abstract/metadata**, **2 Reported** (`R13-S05`, `R13-S10`). Earlier-round entries reused without re-fetch are listed at the end and are not counted. `R13-S09` is a Round-13 full-text fetch-attempt update of the Round-11 `R11-S10` Sausedo-Solorio entry (the same work, not a second distinct bibliography work; it is counted once as a Round-13 fetch-attempt entry).

**Validation note.** No automated `source_check` tool was available in this worker's allowlist. Verification used direct HTTPS `curl`/Python fetches of arXiv PDFs (PyMuPDF text extraction), OSTI accepted-manuscript PDF, open-access publisher PDFs (IOP New J. Phys., MDPI Life), archive.org OCR text for the von Neumann/Burks book, PMC HTML abstracts, OpenLibrary/archive.org metadata, Crossref bibliographic/abstract records, Unpaywall OA-location checks, and arXiv API queries. Blockers/failures this round: OpenAlex returned HTTP 429 ("free daily budget used up"); Semantic Scholar API returned HTTP 429 (search and paper endpoints); arXiv API worked; arXiv search worked. Cloudflare/paywall/challenge pages blocked ScienceDirect PDFs, Springer PDFs, MIT Press, Deep Blue (Langton), CSHL (Paten), Annual Reviews (Eizenga), bioRxiv (Garrison & Guarracino), PMC scanned-PDF download (Fontana & Buss 1994 PNAS), ResearchGate, and the archive.org lending copy of *Artificial Life II* (restricted; OCR text unavailable). Scholarpedia returned 502. General web-search engines were unusable from this environment (redirect/consent/verification pages); discovery relied on Crossref/arXiv/Unpaywall/archive.org APIs and prior round ledgers.

**Convention note.** Round-13 conventions (ECA rule `f_R(l,c,h)=(R>>(4l+2c+h))&1`, ring/line bit indexing, phase/time-origin classes, gauge/equivalence, charge `Q(p)=phi_right-phi_left mod p`) are defined in `ROUND13_BRIEF.md` and `context.md`; this ledger only records what primary sources state and do not state. Where a source uses a different convention (periodic ring, bi-infinite line, quiescent background, 2D lattice, continuous-time DES), it is recorded.

---

## Topic 1 — Computational mechanics, domains, particles, emergent structures, defect invariants

### R13-S01 — Hordijk, Crutchfield, Mitchell, Mechanisms of emergent computation in cellular automata
- **Citation/version:** W. Hordijk, J. P. Crutchfield, M. Mitchell, *Mechanisms of Emergent Computation in Cellular Automata*, in Parallel Problem Solving from Nature — PPSN V, Lecture Notes in Computer Science **1498**, Springer, pp. 613–622 (1998), DOI 10.1007/BFb0056903. (Author order appears as `Hordijk, Mitchell, Crutchfield` in the reference list of `R9-S11` arXiv:nlin/0008038v3 [38]; Crossref metadata gives `Hordijk, Crutchfield, Mitchell`. Both are recorded.)
- **URL:** https://doi.org/10.1007/BFb0056903
- **Read:** Abstract/metadata (Crossref record; no abstract in Crossref; bibliographic confirmation also via reference [38] of `R9-S11`).
- **Exact statements used:** title/venue/pages only; prior work on emergent computation and particle-level mechanisms in evolved CA. No theorem number attributed.
- **Hypotheses/scope/limits:** PPSN proceedings paper; no full-text inspection this round; exact claims/numbers not used.
- **Round-13 relevance:** prior for particle-level/emergent-computation framing in CA (EvCA programme) and "domain/particle interaction" mechanisms.

### R13-S02 — Das, Mitchell, Crutchfield, A genetic algorithm discovers particle-based computation in cellular automata
- **Citation/version:** R. Das, M. Mitchell, J. P. Crutchfield, *A Genetic Algorithm Discovers Particle-Based Computation in Cellular Automata*, in Parallel Problem Solving from Nature — PPSN III, Lecture Notes in Computer Science **866**, Springer, pp. 344–353 (1994), DOI 10.1007/3-540-58484-6_278.
- **URL:** https://doi.org/10.1007/3-540-58484-6_278
- **Read:** Abstract/metadata (Crossref; bibliographic confirmation via reference [37] of `R9-S11`).
- **Exact statements used:** title/venue/pages only: evolved CA use particle-like/localized structures for a computational task. No theorem number attributed.
- **Hypotheses/scope/limits:** 1D CA evolution experiments; not fetched; no exact definition/quantity attributed.
- **Round-13 relevance:** prior for "particles as carriers of emergent CA computation" and automated discovery of particle-based computation.

### R13-S03 — Mitchell, Crutchfield, Hraber, Evolving cellular automata to perform computations: mechanisms and impediments
- **Citation/version:** M. Mitchell, J. P. Crutchfield, P. T. Hraber, *Evolving cellular automata to perform computations: mechanisms and impediments*, Physica D **75**(1–3):361–391 (1994), DOI 10.1016/0167-2789(94)90293-3.
- **URL:** https://doi.org/10.1016/0167-2789(94)90293-3
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only: evolved CA, mechanisms and impediments. No theorem/quantity attributed.
- **Hypotheses/scope/limits:** density-classification/evolved CA setting; not inspected.
- **Round-13 relevance:** prior context for particle-based/emergent computation programme (EvCA).

### R13-S04 — Hordijk, The EvCA project: A brief history
- **Citation/version:** W. Hordijk, *The EvCA project: A brief history*, Complexity **18**(5):15–19 (2013), DOI 10.1002/cplx.21445.
- **URL:** https://doi.org/10.1002/cplx.21445
- **Read:** Abstract/metadata (Crossref abstract inspected: brief history of Evolving Cellular Automata project; genetic algorithm used to evolve CA for nontrivial computational tasks; question how evolution produces computation).
- **Exact statements used:** abstract only, plus title/venue. No theorem numbers.
- **Hypotheses/scope/limits:** historical review; full text not fetched.
- **Round-13 relevance:** prior record that EvCA particle/domain analyses and emergent-computation programme are long-established.

### R13-S05 — Hordijk, Crutchfield, Mitchell, Evolving cellular automata with genetic algorithms: A review of recent work (1996 review; bibliographic status unverified)
- **Citation/version:** cited in the Round-13 lane brief as W. Hordijk, J. P. Crutchfield, M. Mitchell (1996), "Evolving cellular automata with genetic algorithms: A review of recent work", Proceedings of the First International Conference on Evolutionary Computation (1996). A 2001 Hordijk–Crutchfield–Mitchell paper titled "Particle-level models of CA computation" was searched for and **not found** in Crossref/arXiv title or author queries; the verified 2001 paper is Hordijk, Shalizi, Crutchfield (`R9-S11`), and the verified 1998 paper is `R13-S01`.
- **URL:** none verified.
- **Read:** Reported (bibliographic pointer supplied by the lane brief; not independently located in Crossref/arXiv/DBLP attempts; DBLP API was unreachable from this environment). No exact statement attributed.
- **Exact statements used:** none; recorded as a search/bibliographic caution, not as evidence for any theorem.
- **Hypotheses/scope/limits:** bibliographic uncertainty; do not cite this entry for exact statements.
- **Round-13 relevance:** clarifies the EvCA prior chain (Das et al. 1994; Hordijk et al. 1998; Hordijk–Shalizi–Crutchfield 2001) and flags a possible title/year conflation in the brief.

### R13-S06 — Steiglitz, Kamal, Watson, Embedding computation in one-dimensional automata by phase coding solitons
- **Citation/version:** K. Steiglitz, I. Kamal, A. Watson, *Embedding computation in one-dimensional automata by phase coding solitons*, IEEE Transactions on Computers **37**(2):138–144 (1988), DOI 10.1109/12.2143.
- **URL:** https://doi.org/10.1109/12.2143
- **Read:** Abstract/metadata (Crossref record only; cited as reference [33] in `R9-S11` arXiv:nlin/0008038v3).
- **Exact statements used:** title/venue only: computing in 1D CA by phase-coding solitons. No theorem/quantity attributed.
- **Hypotheses/scope/limits:** 1D soliton CA computation; not fetched; no exact phase formula attributed.
- **Round-13 relevance:** prior for encoding information in the *phase* of solitons in 1D CA; constrains novelty of "phase-displacement charge" and phase-coded objects.

### R13-S07 — Pivato, Algebraic invariants for crystallographic defects in cellular automata
- **Citation/version:** M. Pivato, *Algebraic invariants for crystallographic defects in cellular automata*, Ergodic Theory and Dynamical Systems **27**(1):199–240 (2007; received 10 Aug 2005, accepted 29 Jun 2006), DOI 10.1017/S0143385706000599; arXiv:math/0507167v2 (22 Feb 2007).
- **URL:** https://arxiv.org/abs/math/0507167 ; https://doi.org/10.1017/S0143385706000599
- **Read:** Direct (full arXiv PDF, 40 pp., text extracted).
- **Exact statements used:**
  - Abstract: CA is a continuous σ-commuting self-map Φ of `A^{Z^D}`; a Φ-invariant subshift is closed (`Φ,σ`)-invariant; if `a` is A-admissible everywhere except a small region called a **defect**, defects persist and often propagate like "particles" that coalesce or annihilate; the paper constructs **algebraic invariants** for defects using cocycles of multidimensional subshifts and higher-dimensional (co)homology/homotopy groups generalizing Conway–Lagarias tiling groups and the Geller–Propp fundamental group.
  - Introduction explicitly lists open questions: (1) why defects persist, "are there 'topological' constraints imposed by the structure of the underlying domain, which make defects indestructible?"; (2) "When defects collide, they often coalesce into a new type of defect, or mutually annihilate. Is there a 'chemistry' governing these defect collisions?"; (3) can algebraic invariants reflect (a) topological constraints and (b) defect chemistry. Keywords include "defect, kink, domain boundary".
  - §1 defines defect field `F_a: Z^D -> N ∪ {∞}`, defect set `D(a)`, defect codimension, "essential" vs "removable"/"persistent" defects; **Proposition 1.4**: if `Φ:A->A` is bijective, any essential defect is Φ-persistent.
  - Main results stated: **Theorem 2.8** constructs residue homomorphism `Res_a: H^1_dy(A,G) × π_1(G_∞,ω) -> G`; nontrivial residue implies essential codimension-two defect (and abelian case is a group homomorphism); **Theorem 2.15** sharp `G`-gaps are essential and persistent under surjective `Φ*` on `H^1_dy(A,G)`; **Theorem 3.7** and **Corollary 3.8** generalize to projective codimension-(k+1) defects via tiling/homotopy invariants; **Theorems 4.10/4.11** treat SFT/invariant cases.
  - Examples: codimension-two defect in a 2D "Ice" SFT with residue 8 (Example 2.9(a)); three component defects whose separate residues sum to zero on a loop enclosing all three (Example 2.9(b)); necessary/sufficient caveat: trivial residue does not imply removable (Example 2.9(c)); 2D "Pth" SFT and domino/polyomino tilings; mentions codimension-three "pole" defects.
- **Hypotheses/scope/limits:** general `Z^D` symbolic dynamics/CA, finite alphabet, Φ-invariant subshift `A`; defects are defined relative to a declared invariant subshift; invariants are (co)homological/cocycle, not an ECA phase-displacement formula; no Rule-110 computation; no finite-cap enumeration of particles. Several groups are inverse/direct limits with no explicit computations (paper's own open question).
- **Round-13 relevance:** very strong prior for defect invariants, defect "chemistry", topological constraints/persistence, domain boundaries/kinks, and phase/residue analogies; any Round-13 "topological charge" or "defect chemistry" claim must be positioned against this paper and show what its phase-displacement charge adds (e.g., exact finite ECA phase-domain compatibility, mod-p endpoint condition, or a counterexample/obstruction).

### R13-S08 — Jin, Chen, Symbolic dynamics of glider guns for some one-dimensional cellular automata
- **Citation/version:** W. Jin, F. Chen, *Symbolic dynamics of glider guns for some one-dimensional cellular automata*, Nonlinear Dynamics **86**(2):941–952 (2016), DOI 10.1007/s11071-016-2935-6.
- **URL:** https://doi.org/10.1007/s11071-016-2935-6
- **Read:** Abstract/metadata (Crossref metadata only; no abstract).
- **Exact statements used:** title/venue only: symbolic dynamics of glider guns in 1D CA. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched; no exact definitions/numbers used.
- **Round-13 relevance:** prior for glider-gun/particle symbolic-dynamics analysis; constrains novelty of glider-gun or particle-symbolic representations.

---

## Topic 2 — Sausedo-Solorio full-text attempt; Rule-110 glider charge prior

### R13-S09 — Sausedo-Solorio (2010) full-text fetch attempt (update to R11-S10)
- **Citation/version:** J. M. Sausedo-Solorio, *Conservation Features in Binary Collisions for Rule 110 Cellular Automaton*, International Journal of Modern Physics C **21**(7):931–942 (2010), DOI 10.1142/S0129183110015579. (First recorded as `R11-S10`, Abstract/metadata.)
- **URL:** https://doi.org/10.1142/S0129183110015579
- **Read:** Abstract/metadata only. **Full text not obtained again in Round 13.**
- **Fetch attempts recorded (all failed):** Crossref metadata (title/venue/author, link to publisher PDF); Unpaywall (`is_oa=false`, no repository copy); Semantic Scholar (`openAccessPdf.status=CLOSED`); OpenAlex (`is_oa=false`, `oa_status=closed`, repository copy false); publisher PDF endpoint (Cloudflare challenge "Just a moment..."); CiteSeerX record `10.1.1.964.6907` (redirect/HTML wrapper; Wayback Machine returned no archived snapshot); ResearchGate page ("Temporarily Unavailable"); Crossref author search (no open version; later works by the author are unrelated).
- **Exact statements used:** only the Crossref/PMC-style abstract recorded in `R11-S10`: each Rule-110 glider has an associated value and binary glider collisions obey an algebraic equation in which the sum of colliding gliders' values equals the sum of the product gliders' values, allowing filtering of possible products without evolving the collision. **The exact per-glider values, the exact collision equation, the phases/separations covered, and whether the equation is proved or empirically fitted remain unverified.**
- **Hypotheses/scope/limits:** abstract-level prior only; full text is closed access and was not obtained through any available channel.
- **Round-13 relevance:** critical prior for any "phase-displacement charge", glider value/conservation, or collision-product filtering claim. Round 13 must not claim agreement or disagreement with the exact values/equation, and must cite this as an unresolved verification gap.

---

## Topic 3 — Fontana algorithmic chemistry, artificial-life self-reproduction, chemical reaction networks, membrane systems

### R13-S10 — Fontana, Algorithmic chemistry (Artificial Life II chapter, 1992)
- **Citation/version:** W. Fontana, chapter in C. G. Langton, C. Taylor, J. D. Farmer, S. Rasmussen (eds.), *Artificial Life II*, SFI Studies in the Sciences of Complexity, Vol. X, Addison-Wesley, Reading, MA, pp. 159–210 (1992); chapter title commonly cited as *Algorithmic chemistry*. Pages/venue are confirmed in the reference list of `R13-S18` (Hordijk, Steel, Dittrich 2018: "Fontana W 1992 Artificial Life II ed C G Langton et al (Reading, MA: Addison-Wesley) pp 159–210"); the book is recorded at archive.org item `artificiallifeii0010arti` (Workshop held Feb 1990, published 1992). The chapter title itself was not independently verified against a publisher/archive TOC this round (archive copy lending-restricted).
- **URL:** no open full-text URL; https://archive.org/details/artificiallifeii0010arti (lending-restricted; OCR text not downloadable)
- **Read:** Reported (bibliographic citation verified via `R13-S18` reference list and archive.org/OpenLibrary metadata; **full text not fetched**: archive.org copy is lending-restricted, no OA copy found via Crossref/Unpaywall/arXiv/archive full-text search). A 1991 version/"Emergent organization in dynamical systems" title was searched for and **not independently located**; treat 1992 as the verified publication and do not attribute exact equations/theorems.
- **Exact statements used:** pages/venue and (per brief/common citation) chapter title, plus the fact that `R13-S18` cites Fontana 1992 and Fontana & Buss 1994 as the origin of chemical organization theory. No exact definition/equation attributed.
- **Hypotheses/scope/limits:** primary text not inspected; algorithmic-chemistry/λ-calculus details must be cited via `R13-S11`/`R13-S12` (abstracts) or obtained later.
- **Round-13 relevance:** the canonical prior for algorithmic chemistry / functional self-organization in an artificial chemistry; pre-empts novelty for iterated chemistry/closure, generative organization and self-maintaining organizations in abstract reaction systems. Exact FF-chemistry definitions remain a reading gap.

### R13-S11 — Fontana, Buss, What would be conserved if "the tape were played twice"?
- **Citation/version:** W. Fontana, L. W. Buss, *What would be conserved if "the tape were played twice"?*, Proceedings of the National Academy of Sciences **91**(2):757–761 (18 Jan 1994), DOI 10.1073/pnas.91.2.757; PMCID PMC43028.
- **URL:** https://pmc.ncbi.nlm.nih.gov/articles/PMC43028/ ; https://doi.org/10.1073/pnas.91.2.757
- **Read:** Abstract/metadata (PMC HTML abstract and Crossref abstract inspected; PMC scanned PDF blocked by reCAPTCHA; publisher PDF blocked).
- **Exact statements used:** Abstract: "We develop an abstract chemistry, implemented in a lambda-calculus-based modeling platform, and argue that the following features are generic to this particular abstraction of chemistry; hence, they would be expected to reappear if 'the tape were run twice': (i) hypercycles of self-reproducing objects arise; (ii) if self-replication is inhibited, self-maintaining organizations arise; and (iii) self-maintaining organizations, once established, can combine into higher-order self-maintaining organizations."
- **Hypotheses/scope/limits:** abstract-level; λ-calculus artificial chemistry; no exact definitions/theorems/parameters inspected; "higher-order" and "self-maintaining" are informal in abstract.
- **Round-13 relevance:** strong prior for abstract chemistry with self-reproducing objects, self-maintaining organizations, and higher-order organization (closure/chemistry/hierarchy); any Round-13 "iterated closure" or "hierarchical organization" classification must cite it and show a new exact certificate/obstruction.

### R13-S12 — Fontana, Buss, "The arrival of the fittest": Toward a theory of biological organization
- **Citation/version:** W. Fontana, L. W. Buss, *"The arrival of the fittest": Toward a theory of biological organization*, Bulletin of Mathematical Biology **56**(1):1–64 (1994), DOI 10.1016/S0092-8240(05)80205-8 (also DOI 10.1007/BF02458289).
- **URL:** https://doi.org/10.1016/S0092-8240(05)80205-8
- **Read:** Abstract/metadata (Crossref record; no abstract available; cited as `Fontana and Buss 1994` in `R13-S18`).
- **Exact statements used:** title/venue/pages only; `R13-S18` cites it together with Fontana 1992 as the source of chemical organization theory ideas. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched; no exact definitions attributed.
- **Round-13 relevance:** prior for organizational/closure theory of biological organization and chemistry; complements `R13-S11`.

### R13-S13 — Fontana, Wagner, Buss, Beyond Digital Naturalism
- **Citation/version:** W. Fontana, G. Wagner, L. W. Buss, *Beyond Digital Naturalism*, Artificial Life **1**(1–2):211–227 (1993), DOI 10.1162/artl.1993.1.1_2.211.
- **URL:** https://doi.org/10.1162/artl.1993.1.1_2.211
- **Read:** Abstract/metadata (Crossref abstract inspected: success of ALife depends on solving conceptual problems of biology; biology as science of transformation of organizations; biology lacks a theory of organization).
- **Exact statements used:** abstract only, plus title/venue. No theorem numbers.
- **Hypotheses/scope/limits:** position paper; not fetched.
- **Round-13 relevance:** prior framing of artificial-life organization/chemistry and organizational transformation; caution against claiming a new "theory of organization".

### R13-S14 — Fontana, Schuster, A computer model of evolutionary optimization
- **Citation/version:** W. Fontana, P. Schuster, *A computer model of evolutionary optimization*, Biophysical Chemistry **26**(2–3):123–147 (1987), DOI 10.1016/0301-4622(87)80017-0.
- **URL:** https://doi.org/10.1016/0301-4622(87)80017-0
- **Read:** Abstract/metadata (Crossref metadata; no abstract in Crossref; not fetched).
- **Exact statements used:** title/venue only. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** early algorithmic chemistry/evolutionary-optimization prior by Fontana & Schuster; context for Fontana's chemistry programme.

### R13-S15 — Kauffman, Autocatalytic sets of proteins
- **Citation/version:** S. A. Kauffman, *Autocatalytic sets of proteins*, Journal of Theoretical Biology **119**(1):1–24 (1986), DOI 10.1016/S0022-5193(86)80047-9.
- **URL:** https://doi.org/10.1016/S0022-5193(86)80047-9
- **Read:** Abstract/metadata (Crossref metadata; not fetched; cited in `R13-S19` reference list as origin of autocatalytic-set concept).
- **Exact statements used:** title/venue only: autocatalytic sets/collectively autocatalytic protein sets. No theorem/quantity attributed.
- **Hypotheses/scope/limits:** not fetched; no exact probabilistic threshold attributed.
- **Round-13 relevance:** foundational prior for autocatalytic closure and self-sustaining reaction sets.

### R13-S16 — Hordijk, Steel, Detecting autocatalytic, self-sustaining sets in chemical reaction systems
- **Citation/version:** W. Hordijk, M. Steel, *Detecting autocatalytic, self-sustaining sets in chemical reaction systems*, Journal of Theoretical Biology **227**(4):451–461 (2004), DOI 10.1016/j.jtbi.2003.11.020.
- **URL:** https://doi.org/10.1016/j.jtbi.2003.11.020
- **Read:** Abstract/metadata (Crossref record; no abstract in Crossref; Unpaywall points to a Canterbury repository bitstream that returned HTTP 403; definitions/algorithm used only as restated in `R13-S18`/`R13-S19`).
- **Exact statements used:** title/venue and restatement in `R13-S18`: formal RAF definitions and a polynomial-time RAF algorithm returning the unique maximal RAF (maxRAF), irreducible RAFs (irrRAFs). No theorem number attributed.
- **Hypotheses/scope/limits:** chemical reaction systems with food set and catalysis; not fetched directly.
- **Round-13 relevance:** prior formal closure/self-sustaining-set algorithm and irreducible-set notion (elementary vs composite/irreducible species).

### R13-S17 — Hordijk, Steel, Autocatalytic sets and boundaries
- **Citation/version:** W. Hordijk, M. Steel, *Autocatalytic sets and boundaries*, Journal of Systems Chemistry **6**:1 (2015), DOI 10.1186/s13322-014-0006-2.
- **URL:** https://doi.org/10.1186/s13322-014-0006-2
- **Read:** Abstract/metadata (Crossref metadata only; Springer/BMC PDF endpoint returned a challenge page).
- **Exact statements used:** title/venue only: autocatalytic sets and boundaries. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior connecting autocatalytic closure/self-sustaining sets to "boundaries" (relevant to domain vs environment/boundary claims).

### R13-S18 — Hordijk, Steel, Dittrich, Autocatalytic sets and chemical organizations: modeling self-sustaining reaction networks at the origin of life
- **Citation/version:** W. Hordijk, M. Steel, P. Dittrich, *Autocatalytic sets and chemical organizations: modeling self-sustaining reaction networks at the origin of life*, New Journal of Physics **20**:015011 (2018), DOI 10.1088/1367-2630/aa9fcd.
- **URL:** https://iopscience.iop.org/article/10.1088/1367-2630/aa9fcd ; https://doi.org/10.1088/1367-2630/aa9fcd
- **Read:** Direct (full open-access PDF, 14 pp., text extracted).
- **Exact statements used:**
  - Abstract: two formalisms for self-sustaining reaction networks — RAF theory (collectively autocatalytic sets) and chemical organization theory (COT); "we show that so-called closed RAFs are chemical organizations, but that the converse is not necessarily true"; "introduce and apply a procedure to show how chemical organizations can be used to find all closed RAFs within any chemical reaction system".
  - §2 definitions: given molecules `X`, reactions `R'`, closure `cl_{R'}(X')` = molecules obtainable in arbitrarily many steps from `X'` using `R'`; RAF = subset of reactions that is (i) reflexively autocatalytic and (ii) F-generated; polynomial RAF algorithm returns unique maximal RAF (maxRAF); subRAFs and irreducible RAFs (irrRAFs).
  - §2.2: closed RAF satisfies additional closure property (CP): contains each reaction whose reactants and at least one catalyst are generated by another reaction in `R'` or in food set; "each reaction that can happen indeed will happen"; closure of RAF well-defined; maxRAF always closed and unique maximal closed RAF; "the union of closed RAFs need not be a closed RAF"; closed RAF determined by participating molecule subset; CAF = constructively autocatalytic and F-generated.
  - §2.3: COT "Following ideas by Fontana and Buss (Fontana 1992, Fontana and Buss 1994), COT has been developed to study the hierarchical structure ... and dynamics ... of artificial chemistries..."; COT does not require explicit catalysis or food set; objects are sets of molecule types; reaction network as pair `(X,R)`; catalysis can be encoded by adding catalyst to both sides.
  - Results: closed RAFs are chemical organizations (relative to maxRAF); counterexample shows not all chemical organizations are closed RAFs (may not be F-generated); procedure to enumerate all closed subRAFs; mentions hierarchical subRAFs/irrRAFs; up to ~30 closed subRAFs in a bit-string polymer model up to length six; open questions on polynomial-time decision for strict closed RAF subset.
  - Reference list exact: `Fontana W 1992 Artificial Life II ed C G Langton et al (Reading, MA: Addison-Wesley) pp 159–210`; `Fontana W and Buss L W 1994 Bull. Math. Biol. 56 1–64`.
- **Hypotheses/scope/limits:** finite chemical reaction systems with food set/catalysis; RAF and COT definitions are relative to a declared reaction network/food set; results about closure relations and enumeration, not CA particle interactions; enumeration quickly intractable; no ECA or spacetime domains.
- **Round-13 relevance:** direct prior for formal closure (`cl`), closed/self-maintaining organizations, irreducible species, and hierarchy (subRAF/irrRAF); any Round-13 `P_{n+1}=P_n ∪ Products(P_n,P_n)` closure classification is close to closed-RAF/chemical-organization closure and must state the distinguishing exact finite certificate/obstruction. Also shows "closure" vs "species hierarchy" is prior.

### R13-S19 — Hordijk, A concise and formal definition of RAF sets and the RAF algorithm
- **Citation/version:** W. Hordijk, *A Concise and Formal Definition of RAF Sets and the RAF Algorithm*, arXiv:2303.01809v1 (3 Mar 2023), 6 pp.
- **URL:** https://arxiv.org/abs/2303.01809
- **Read:** Direct (full arXiv PDF, 6 pp., text extracted).
- **Exact statements used:**
  - Defines a chemical reaction system as tuple `Q = {X, R, C, F}`: molecule types `X`, reactions `R` (ordered pair `r=(A,B)` of multisets), catalysis assignments `C ⊆ X × R`, food set `F ⊂ X`.
  - Defines closure `cl_{R'}(X')` as the unique minimal `W` containing `X'` and satisfying `A ⊆ X' ∪ W => B ⊆ W` for every `r=(A,B) ∈ R'`; informally all molecules constructible by repeated application of reactions.
  - Defines RAF subset `R' ⊆ R` (reactions each catalyzed by a molecule produced by `R'` or in food set; all reactants F-generated via `R'`); states an efficient RAF algorithm that returns the unique maximal RAF (maxRAF) or empty if none; abstract says the note is a concise/complete reference, not new theory.
- **Hypotheses/scope/limits:** finite CRS; formal restatement; no CA; no theorem numbers beyond definitions/algorithm.
- **Round-13 relevance:** authoritative direct definition of closure/RAF/RAF algorithm to cite in novelty comparison; confirms closure formalism is prior and unambiguous.

### R13-S20 — Hordijk, Steel, Kauffman, Autocatalytic sets arising in a combinatorial model of chemical evolution
- **Citation/version:** W. Hordijk, M. Steel, S. Kauffman, *Autocatalytic Sets Arising in a Combinatorial Model of Chemical Evolution*, Life **12**(11):1703 (26 Oct 2022), DOI 10.3390/life12111703.
- **URL:** https://www.mdpi.com/2075-1729/12/11/1703 ; https://doi.org/10.3390/life12111703
- **Read:** Direct (full open-access PDF, 10 pp., text extracted).
- **Exact statements used:**
  - Abstract: combinatorial innovation with random catalysis assignments (TAP model); theoretical results and simulations on when/how autocatalytic sets arise; self-sustaining collective of molecules.
  - Main theorem (Theorem 1) for the TAP + catalysis model; proof via Markovian random walk `M_t` of molecule-set size (monotone nondecreasing); theoretical predictions compared with simulations; discussion of probability of RAF existence with random catalysis, redundancy, average `M_t=1250` example; large number of RAF sets; open problem on verification of theoretical results; references Kauffman's autocatalytic-set and related models.
- **Hypotheses/scope/limits:** random combinatorial model (TAP with random catalysis), probabilistic theorem; not deterministic CA; no particle-level dynamics.
- **Round-13 relevance:** prior for probabilistic emergence of autocatalytic/closed sets and "species/molecule count" growth; constrains novelty of finite-grammar/combinatorial chemistry classifications and probabilistic closure thresholds.

### R13-S21 — Dittrich, Speroni di Fenizio, Chemical Organisation Theory
- **Citation/version:** P. Dittrich, P. Speroni di Fenizio, *Chemical Organisation Theory*, Bulletin of Mathematical Biology **69**(4):1199–1231 (2007), DOI 10.1007/s11538-006-9130-8. (A related 2007 chapter "Chemical Organisation Theory" in *Cell Engineering* has DOI 10.1007/1-4020-5252-9_11.)
- **URL:** https://doi.org/10.1007/s11538-006-9130-8
- **Read:** Abstract/metadata (Crossref metadata; Springer PDF returned a challenge; summarized via `R13-S18` §2.3).
- **Exact statements used:** title/venue and restatement in `R13-S18`: COT formal framework for closed and self-maintaining reaction networks; developed following ideas of Fontana and Buss (1992, 1994); generalized to arbitrary reaction networks; objects are sets of molecule types; no explicit catalysis/food set required; catalysis encoded as catalyst on both sides. No theorem number attributed.
- **Hypotheses/scope/limits:** not fetched directly.
- **Round-13 relevance:** prior formal definition of chemical organizations (closed + self-maintaining) and organizational closure; the most direct prior for "closure/chemistry" classifications.

### R13-S22 — Feinberg, Foundations of Chemical Reaction Network Theory
- **Citation/version:** M. Feinberg, *Foundations of Chemical Reaction Network Theory*, Applied Mathematical Sciences **202**, Springer (2019), DOI 10.1007/978-3-030-03858-8.
- **URL:** https://doi.org/10.1007/978-3-030-03858-8
- **Read:** Abstract/metadata (Crossref book metadata; no full text; Springer paywalled).
- **Exact statements used:** title/venue only: chemical reaction network theory (CRNT) foundations. No theorem/quantity attributed.
- **Hypotheses/scope/limits:** not fetched; no exact CRNT theorems attributed.
- **Round-13 relevance:** canonical prior framework for reaction-network structure/deficiency/steady states; cited only as CRNT prior context for "chemistry" analogies, not as a source for CA claims.

### R13-S23 — Păun, Membrane Computing (Scholarpedia)
- **Citation/version:** G. Păun, *Membrane Computing*, Scholarpedia **5**(1):9259 (2010), DOI 10.4249/scholarpedia.9259.
- **URL:** https://doi.org/10.4249/scholarpedia.9259 ; http://www.scholarpedia.org/article/Membrane_computing
- **Read:** Abstract/metadata (Crossref metadata; Scholarpedia endpoints returned 502 Bad Gateway; not fetched).
- **Exact statements used:** title/venue only: membrane computing/P systems. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched; no exact P-system definition attributed.
- **Round-13 relevance:** prior for hierarchical/compartimental membrane systems (objects inside membranes, rewriting/communication), a prior for multi-level/nested structure and grammar-like chemistry.

### R13-S24 — Păun, Rozenberg, A guide to membrane computing
- **Citation/version:** G. Păun, G. Rozenberg, *A guide to membrane computing*, Theoretical Computer Science **287**(1):73–100 (2002), DOI 10.1016/S0304-3975(02)00136-6.
- **URL:** https://doi.org/10.1016/S0304-3975(02)00136-6
- **Read:** Abstract/metadata (Crossref metadata; ScienceDirect PDF/OA link returned HTTP 403 challenge; not fetched).
- **Exact statements used:** title/venue only: guide to membrane computing. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for P systems/membrane hierarchies and grammar-based computation; constrains claims of novel hierarchical closure/grammar systems.

### R13-S25 — von Neumann (ed. Burks), Theory of Self-Reproducing Automata
- **Citation/version:** J. von Neumann, *Theory of Self-Reproducing Automata*, edited and completed by A. W. Burks, University of Illinois Press, Urbana and London (1966); Library of Congress Catalog Card No. 63-7246. OCR full text from Internet Archive item `theoryofselfrepr00vonn_0`.
- **URL:** https://archive.org/details/theoryofselfrepr00vonn_0
- **Read:** Direct (archive.org OCR full text, ~981 KB; front matter, contents, Editor's Introduction, and Part I chapters/headings inspected; OCR noisy but readable).
- **Exact statements used:**
  - Front matter: title, editor/completer Arthur W. Burks, University of Illinois Press 1966; contents list Editor's Introduction (including "Von Neumann's Theory of Automata", "Natural and Artificial Automata", "Mathematics of Automata Theory") and Part I/Part II (including "Self-Reproduction — Question (D)", "Copying: use of descriptions vs. originals", "Single-action vs. sequential self-reproduction", "Self-reproducing automata", "Problems of Hierarchy and Evolution", "The Theory of Automata: Construction, Reproduction, Homunculus").
  - Editor's introduction uses "Theory of Self-Reproducing Automata" as the general title; discusses logical theory of automata, kinematic model, natural/artificial automata, hierarchy/evolution problems; states the two problems of automata theory include reliability and self-reproduction, with reliability limiting complexity.
  - Von Neumann's construction is a universal constructor + description-copying scheme: a description `dX` and machine `A` builds `X`; `B` copies description; `D = A+B` reproduces `(X,dX)` and hence `(D,dD)` (Restated explicitly in `R13-S30` §1, which summarizes the same construction and cites this book).
  - Text includes explicit discussion of "copying: use of descriptions vs. originals" and "single-action vs. sequential self-reproduction" (table of contents headings); exact page-level arguments were not transcribed.
- **Hypotheses/scope/limits:** historical foundational book (Part I is the general theory manuscript; Part II the kinematic self-reproduction model; edited/completed posthumously); OCR extraction; exact theorem/page statements not claimed beyond headings/editor introduction and the standard restatement in `R13-S30`.
- **Round-13 relevance:** canonical prior for universal constructor, description/code vs machine, self-reproduction, and hierarchy/evolution of automata; any Round-13 self-constructing/reproducing-object theorem must be positioned against it and against `R13-S30` (which formalizes copying vs self-construction).

### R13-S26 — Langton, Self-reproduction in cellular automata
- **Citation/version:** C. G. Langton, *Self-reproduction in cellular automata*, Physica D **10**(1–2):135–144 (1984), DOI 10.1016/0167-2789(84)90256-2.
- **URL:** https://doi.org/10.1016/0167-2789(84)90256-2 ; Unpaywall-submitted version at https://hdl.handle.net/2027.42/24968 (Deep Blue returned Cloudflare challenge)
- **Read:** Abstract/metadata (Crossref/Unpaywall; full PDF blocked at Deep Blue; Langton's criterion quoted in `R13-S28` §2.5 Direct).
- **Exact statements used:** title/venue/pages; Langton's Criterion for Non-trivial Self-Reproduction as quoted in `R13-S28`: "To produce an offspring via self-reproduction, a system must blindly copy instructions to the offspring (genome), and these instructions must be executed to generate a phenotype." Also `R13-S28` records Langton's 1984 loop as the first artificial non-trivial implemented self-replicating system and third generation after von Neumann and Codd.
- **Hypotheses/scope/limits:** 2D CA loop model; full text not fetched; exact rules/state count (8-state, 86-cell initial loop per `R13-S29`/`R13-S28`) attributed via reviews, not the primary text.
- **Round-13 relevance:** prior for self-replicating loops, genome/phenotype criterion, and CA self-reproduction; constrains any "self-reproduction in CA" novelty claim.

### R13-S27 — Codd, A self-reproducing universal computer-constructor
- **Citation/version:** E. F. Codd, *A Self-Reproducing Universal Computer-Constructor*, in *Cellular Automata*, Academic Press, pp. 81–105 (1968), DOI 10.1016/B978-1-4832-0014-9.50010-8.
- **URL:** https://doi.org/10.1016/B978-1-4832-0014-9.50010-8
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue/pages only; cited in `R13-S28` as simplified von Neumann self-reproduction prior.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for universal computer-constructor and simplified self-reproducing CA (as noted in evoloops review).

### R13-S28 — Sayama, Nehaniv, Self-reproduction and evolution in cellular automata: 25 years after evoloops
- **Citation/version:** H. Sayama, C. L. Nehaniv, *Self-Reproduction and Evolution in Cellular Automata: 25 Years after Evoloops*, arXiv:2402.03961v2 (8 Jun 2024), 21 pp.
- **URL:** https://arxiv.org/abs/2402.03961
- **Read:** Direct (full arXiv PDF, 21 pp., text extracted).
- **Exact statements used:**
  - Abstract: review of 25 years of CA self-reproduction/evolution since evoloops (evolutionary variant of Langton's loops); open-ended evolution and self-reproduction.
  - §2.1 Moore's Criterion for Self-Replication: configuration `C` in infinite cellular space surrounded by quiescent cells; for all `N>=1` there exists time `t_N` at which at least `N` copies of `C` exist (as restated in review; cites Moore 1962).
  - §2.2 non-triviality: crystals/snowflakes, spreading activation, modulo-prime CA replicate trivially (replication is a property of the "physics" not an individual's constitution); prions as borderline trivial self-replication.
  - §2.3 self-replication vs self-reproduction; §2.5 Langton's Criterion (quote above); §2.6 Von Neumann's Criterion (explicitly cites `Theory of Self-Reproducing Automata`, p. 86): "A self-reproducer must have capacity for inheritable mutation in addition to the ability to replicate itself." Review states Langton's loop satisfies Langton's but not von Neumann's criterion; both recognize evoloop.
  - §2.4 von Neumann's problem: vN-I (how a mechanistic system produces something as or more complex than itself) and vN-II (Darwinian evolution); von Neumann's two mechanisms (Mech. 1/2; one based on description executed + copied).
  - §3.1: Darwinian axioms (Heredity, Variability, Differing Fitness, Finite Lifetime, Finite Space and Resources) plus Self-Reproduction and Intrinsic Fitness; history: Langton loops → Sayama SDSR/self-protection → evoloops (9-state 2D CA with von Neumann 5-cell neighborhood; structural dissolution; collisions induce inheritable genomic variation; no global fitness function); Nehaniv asynchronous CA; Sayama self-protection; Salzberg & Sayama genetic sequencing; Salzberg et al. hostile environments; Oros & Nehaniv sexyloop (2007) and inheritable sex (2009); shape-encoding/Morita–Imai reversible CA; later 2010s developments and open problems.
  - §4 open challenges (vN-II, open-ended evolution, rigorous definitions, etc.).
- **Hypotheses/scope/limits:** review, not theorem-proving; covers 2D constructed-state CA mostly; definitions are the review's formulation of prior criteria; no ECA Rule-110 or phase-domain formalism; no cost/asymptotic theorem.
- **Round-13 relevance:** authoritative direct source for self-reproduction definitions/criteria (Moore, Langton, von Neumann), non-triviality, hierarchical/evoloop history; directly constrains Round-13 self-reproduction/cybernetics claims. Shows "self-reproduction" and "self-maintenance" are prior and definition-sensitive.

### R13-S29 — Yang, Emergence of self-replicating hierarchical structures in a binary cellular automaton
- **Citation/version:** B. Yang, *Emergence of Self-Replicating Hierarchical Structures in a Binary Cellular Automaton*, Artificial Life **31**(1):96–105 (2024), DOI 10.1162/artl_a_00449; arXiv:2305.19504v1 (31 May 2023).
- **URL:** https://arxiv.org/abs/2305.19504 ; https://doi.org/10.1162/artl_a_00449
- **Read:** Direct (full arXiv PDF, 12 pp., text extracted).
- **Exact statements used:**
  - Abstract: novel transition rule "Outlier" for binary CA (2D Moore neighborhood; text says the rule observes rotational symmetry but lacks mirror symmetry) yields self-replicating structures across two spatial and temporal scales from sparse random initial conditions; lower-level shape-shifting clusters follow transient attractor, generating new clusters that periodically self-duplicate; sparse clusters coalesce into larger formations that also self-replicate and form boundaries of expanding complex at larger scale.
  - Introduction: von Neumann 29-state automaton, Langton 8-state 86-cell loop; prior constructed self-replicating CAs have multi-state cells and assigned roles; emergent self-replication in binary CA requires clusters as building blocks.
  - Results: basic clusters `c2` period 143 steps; seed trajectory `As`; formations self-replicate every 1556 steps; 256x256 periodic grid, density experiments; three phases (empty, semi-chaotic, replication at formation level); "complex" at largest scale with boundary of replicating formations and semi-chaotic debris interior; boundaries between formations lack a clear definition; building-block discussion.
- **Hypotheses/scope/limits:** 2D binary CA with a specific evolved rule ("Outlier"); empirical/automated rule search; 256x256 periodic grids; transient attractor (eventually runs out of space/collides); hierarchical scales visually/periodically identified, no exact formal definition of hierarchy/decomposability; not ECA Rule 110.
- **Round-13 relevance:** direct prior for hierarchical/multi-scale emergent self-replicating structures in a binary CA; strong prior against claiming "hierarchical organization" or "self-replicating hierarchy" novelty in CA; gives concrete periods/scales but not phase-domain morphism formalism.

### R13-S30 — Doubrovinski, Copying versus self-construction in cellular automata: an algorithmic-information approach to self-reproduction
- **Citation/version:** K. Doubrovinski, *Copying versus self-construction in cellular automata: an algorithmic-information approach to self-reproduction*, arXiv:2611.31293v1 (20 Nov 2026), 41 pp. (preprint; not peer-reviewed).
- **URL:** https://arxiv.org/abs/2611.31293
- **Read:** Direct (full arXiv PDF, 41 pp., text extracted; main definitions/results inspected).
- **Exact statements used:**
  - Abstract: distinguishes an object that reproduces itself from one merely copied by its environment; copies identified by algorithmic information shared with parent; code and machine identified by perturbations (code changes inherited; machine changes not, because offspring machine rebuilt from code); object is a self-reproducer if it proliferates, admits such a decomposition, machine decodable from code, and removing machine stops code from being copied; definition uses counts/interventions/upper bounds on information; excludes trivial "infection" dynamics and rules that copy every pattern; reduces inclusion of von Neumann/Burks construction to explicit hypotheses; measures self-reproduction by shortest proof length that machinery can stand in for object's machine; lower bounds decidable and immune to search; abstract model shows both ingredients necessary; no criterion from observed run alone distinguishes machine built from description vs copied; conditional Kolmogorov complexity only effective determination notion up to log terms; weak dependence theorems.
  - §3: Definition 7 (Self-reproduction) `(c,k)`-self-reproducer conditions: (S1) proliferation, (S2) heritability decomposition, (S3) genotype determines phenotype `K(machine | <phi,A,gamma>) <= c`, (S4) agency: after removing machine, code does not proliferate. Proposition 10 exclusions (infection automaton; rules copying every pattern). Propositions 12/13 necessity of interventions and information relative to law; Proposition 14/conjecture 1 reduction to von Neumann–Burks; Theorem 5 characterization of determination; Remark 7 limitations (Chaitin incompleteness/unbounded conditional complexity/search), Remark 8 certified measure avoids search.
  - §1 summarizes von Neumann–Burks construction: `(A,dX)->X`, `(B,dX)->dX`, `D=A+B`, `(D,dD)` self-reproduction; excludes trivial `(B,dX)->dX` as not self-reproduction.
- **Hypotheses/scope/limits:** preprint (non-peer-reviewed); 1D/2D CA formal model with algorithmic information/complexity and declared formal theory; "machine/code" decomposition defined via perturbations; reduction to von Neumann–Burks conditional on explicit hypotheses (Proposition 14/Conjecture 1); no exact finite ECA classification; essential undecidability/Chaitin limitations for lower bounds.
- **Round-13 relevance:** very strong recent prior for formalizing "code vs machine", self-reproduction vs copying, and certified amount of self-reproduction; directly bears on Round-13 "self-constructing/reproducing objects" and cybernetics-level claims. Any Round-13 definition must engage Definition 7 and Propositions 10–14/Conjecture 1, and must not claim novelty for algorithmic-information-based self-reproduction unless it adds a genuinely different exact finite certificate or obstruction.

### R13-S31 — Sayama, Self-replicating worms that increase structural complexity through gene transmission
- **Citation/version:** H. Sayama, *Self-Replicating Worms That Increase Structural Complexity through Gene Transmission*, in Artificial Life VII, MIT Press, pp. 21–30 (2000), DOI 10.7551/mitpress/1432.003.0005.
- **URL:** https://doi.org/10.7551/mitpress/1432.003.0005
- **Read:** Abstract/metadata (Crossref metadata; MIT Press page Cloudflare; described in `R13-S28` §3.1).
- **Exact statements used:** title/venue and description via `R13-S28` (self-replicating worms; structural complexity through gene transmission; structurally dissolvable variants of Langton's loop freeing resources for generations). No theorem attributed.
- **Hypotheses/scope/limits:** not fetched; exact definitions not attributed.
- **Round-13 relevance:** prior for self-replication with increasing structural complexity; constrains hierarchy/complexity growth claims.

### R13-S32 — Sayama, Self-protection and diversity in self-replicating cellular automata
- **Citation/version:** H. Sayama, *Self-Protection and Diversity in Self-Replicating Cellular Automata*, Artificial Life **10**(1):83–98 (2004), DOI 10.1162/106454604322875922.
- **URL:** https://doi.org/10.1162/106454604322875922
- **Read:** Abstract/metadata (Crossref abstract inspected: introduces self-protection capability in artificial evolutionary systems; three mechanisms considered; aims to maintain diversity; described in `R13-S28` §3.1).
- **Exact statements used:** abstract/title; no theorem attributed.
- **Hypotheses/scope/limits:** 2D self-replicating CA models; not fetched.
- **Round-13 relevance:** prior for robustness/diversity of self-replicating objects and species diversity; constrains "chemistry/species diversity" novelty.

### R13-S33 — Oros, Nehaniv, Sexyloop: Self-reproduction, evolution and sex in cellular automata
- **Citation/version:** N. Oros, C. L. Nehaniv, *Sexyloop: Self-Reproduction, Evolution and Sex in Cellular Automata*, 2007 IEEE Symposium on Artificial Life, pp. 130–138 (2007), DOI 10.1109/ALIFE.2007.367788.
- **URL:** https://doi.org/10.1109/ALIFE.2007.367788
- **Read:** Abstract/metadata (Crossref metadata; described in `R13-S28` §3.1: loops exchange genetic information on collision; later inheritable sex capability).
- **Exact statements used:** title/venue and description via `R13-S28`; no theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for recombination/sex in CA self-replicators; another prior on compositional/reproductive objects.

### R13-S34 — Nehaniv, Self-reproduction in asynchronous cellular automata
- **Citation/version:** C. L. Nehaniv, *Self-reproduction in asynchronous cellular automata*, Proceedings of the 2002 NASA/DoD Conference on Evolvable Hardware, pp. 201–209 (2002), DOI 10.1109/EH.2002.1029886.
- **URL:** https://doi.org/10.1109/EH.2002.1029886
- **Read:** Abstract/metadata (Crossref metadata; described in `R13-S28` §3.1: expanded evoloop/self-reproduction to asynchronous updating and showed evolution can occur without synchronous updating).
- **Exact statements used:** title/venue and description via `R13-S28`; no theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for asynchronous CA self-reproduction (relevant to event-driven/asynchronous simulator claims).

### R13-S35 — Hudcová, Mikolov, Computational hierarchy of elementary cellular automata
- **Citation/version:** B. Hudcová, T. Mikolov, *Computational Hierarchy of Elementary Cellular Automata*, The 2021 Conference on Artificial Life (ALIFE 2021), DOI 10.1162/isal_a_00447; arXiv:2108.00415v1 (1 Aug 2021), 8 pp.
- **URL:** https://arxiv.org/abs/2108.00415
- **Read:** Direct (full arXiv PDF, 8 pp., text extracted).
- **Exact statements used:**
  - Abstract: study ability of automata to emulate one another; compute graph of which ECA can be emulated by which; certain chaotic automata cannot emulate any automata non-trivially; use emulation notion to suggest a definition of chaos; not about particle hierarchy.
  - Definition 5 (ECA Emulation): `ca1=(2,f)` can be emulated by `ca2=(2,g)` with supercell size `k` if ... (formal block/space-time emulation condition); relation is a preorder; trivial emulation `<=_1`; emulation hierarchy computed for supercell sizes 2..11; interpretation as subalgebras; emulations of simple/linear rules.
- **Hypotheses/scope/limits:** ECA (2-state radius-1) emulation/block-simulation relation; supercell sizes 2–11 (finite cap); hierarchy is a preorder on rules, not a hierarchy of composite particle species/objects; no spacetime domain/morphism formalism.
- **Round-13 relevance:** important terminology collision: "computational hierarchy" of ECA is an emulation preorder among rules (prior), distinct from any "particle/composite-object hierarchy"; the graph/hierarchy word is not new; prior for computational hierarchy and chaos definition.

---

## Topic 4 — Reference-free discovery, compressed/succinct representations (pangenome, SLP, de Bruijn)

### R13-S36 — Li, Feng, Chu, The design and construction of reference pangenome graphs with minigraph
- **Citation/version:** H. Li, X. Feng, C. Chu, *The design and construction of reference pangenome graphs with minigraph*, Genome Biology **21**:265 (16 Oct 2020), DOI 10.1186/s13059-020-02168-z; arXiv:2003.06079v1 (12 Mar 2020), 12 pp.
- **URL:** https://arxiv.org/abs/2003.06079 ; https://doi.org/10.1186/s13059-020-02168-z
- **Read:** Direct (full arXiv PDF, 12 pp., text extracted).
- **Exact statements used:**
  - Abstract: graph-based data model and formats to represent multiple genomes while preserving linear-reference coordinates; minigraph constructs pangenome graph, compactly encodes structural variants missing from reference.
  - Model: sequence graph `G(V,E)` is a **bidirected graph**; each vertex `v` associated with a DNA sequence; each edge `e` has two directions (one per endpoint) giving four edge types (forward-forward, reverse-forward, forward-reverse, reverse-reverse); directions dictate sequence spelling along a walk/path; overlap, string and de Bruijn graphs can all be formulated as sequence graphs.
  - GFA grammar: `<GFA> <- (<segment>|<link>)+`; segment `S segId segSeq`; link `L segId [+-] segId [+-] cigar`; segment coordinate system `(segId, segOffset)` native but sensitive to graph transformations; rGFA tags SN/SO/SR (stable sequence name, offset, rank; rank 0 on linear reference, >0 non-reference); reference bias motivation (linear reference excludes variation).
- **Hypotheses/scope/limits:** genomics sequence graphs (DNA strings); graph model/formats; not CA/spacetime; "admissible configurations" are not discussed; pangenome graph is a labeled bidirected graph representation of multiple sequences.
- **Round-13 relevance:** primary source for the pangenome/sequence-graph analogy in the brief. Shows that a reference-free compressed graph representation of multiple sequences/paths is prior; a Round-13 "pangenome-style sequence-graph / admissible-configuration graph" for CA spacetime can only be an adaptation, and its graph/cost formalism should be compared with bidirected sequence graphs/de Bruijn graphs and SLP/DAG compression baselines.

### R13-S37 — Paten, Novak, Eizenga, Garrison, Genome graphs and the evolution of genome inference
- **Citation/version:** B. Paten, A. M. Novak, J. M. Eizenga, E. Garrison, *Genome graphs and the evolution of genome inference*, Genome Research **27**(5):665–676 (2017), DOI 10.1101/gr.214155.116.
- **URL:** https://doi.org/10.1101/gr.214155.116 ; bioRxiv preprint https://doi.org/10.1101/101816
- **Read:** Abstract/metadata (Crossref abstract inspected: human reference excludes variation, introduces reference bias; genome graphs reduce bias; discusses graph-based inference; PDF blocked by Cloudflare).
- **Exact statements used:** abstract only, plus title/venue; no theorem attributed.
- **Hypotheses/scope/limits:** not fetched; genomics perspective.
- **Round-13 relevance:** prior for reference bias and graph-based reference-free/multi-sequence representation; supports the "reference-biased vs reference-free" framing but shows the bias critique itself is prior in genomics.

### R13-S38 — Garrison et al., Variation graph toolkit improves read mapping by representing genetic variation in the reference
- **Citation/version:** E. Garrison, J. Sirén, A. M. Novak, G. Hickey, J. M. Eizenga, et al., *Variation graph toolkit improves read mapping by representing genetic variation in the reference*, Nature Biotechnology **36**(9):875–879 (2018), DOI 10.1038/nbt.4227.
- **URL:** https://doi.org/10.1038/nbt.4227
- **Read:** Abstract/metadata (Crossref metadata; not fetched; supplement/preprint bioRxiv 234856 not fetched).
- **Exact statements used:** title/venue only: variation graph toolkit; genetic variation in reference improves read mapping. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for variation graphs as compressed multi-path sequence representations; constrains novelty of sequence-graph representations.

### R13-S39 — Eizenga et al., Pangenome Graphs
- **Citation/version:** J. M. Eizenga, A. M. Novak, J. A. Sibbesen, S. Heumos, A. Ghaffaari, et al., *Pangenome Graphs*, Annual Review of Genomics and Human Genetics **21**:139–162 (2020), DOI 10.1146/annurev-genom-120219-080406.
- **URL:** https://doi.org/10.1146/annurev-genom-120219-080406
- **Read:** Abstract/metadata (Crossref abstract inspected: low-cost assembly enabled haplotype-resolved pangenomes; methods to address sequence and variation in large collections; PDF blocked by Cloudflare).
- **Exact statements used:** abstract only, plus title/venue; no theorem attributed.
- **Hypotheses/scope/limits:** review; not fetched.
- **Round-13 relevance:** review prior for pangenome graphs, variation graph methods and compressed multi-genome representation.

### R13-S40 — Garrison, Guarracino, Unbiased pangenome graphs
- **Citation/version:** E. Garrison, A. Guarracino, *Unbiased pangenome graphs*, Bioinformatics **39**(1):btac743 (2022/2023), DOI 10.1093/bioinformatics/btac743; bioRxiv 2022.02.14.480413.
- **URL:** https://doi.org/10.1093/bioinformatics/btac743
- **Read:** Abstract/metadata (Crossref abstract inspected: pangenome variation graphs model mutual alignment of DNA sequence collections; pairwise alignments imply variation graph; scalable construction; bioRxiv PDF returned 429/challenge).
- **Exact statements used:** abstract only, plus title/venue; no theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for variation graph construction and unbiased pangenome representation.

### R13-S41 — Sutner, Linear cellular automata and de Bruijn automata
- **Citation/version:** K. Sutner, *Linear Cellular Automata and de Bruijn Automata*, in *Cellular Automata* (M. Delorme, J. Mazoyer, eds.), Kluwer/Springer, pp. 303–319 (1999), DOI 10.1007/978-94-015-9153-9_12.
- **URL:** https://doi.org/10.1007/978-94-015-9153-9_12
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only: de Bruijn automata for linear CA. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched; no exact graph construction attributed.
- **Round-13 relevance:** prior for de Bruijn graphs/automata as representations of admissible local configurations/words for CA; close prior to "admissible-configuration graph". Also see `R11-S29` (Martínez et al. 2018 de Bruijn/subsystem/jump-graph networks).

### R13-S42 — Nutaro, Stump, Shukla, Discrete event cellular automata: a new approach to cellular automata for computational material science
- **Citation/version:** J. Nutaro, B. Stump, P. Shukla, *Discrete event cellular automata: A new approach to cellular automata for computational material science*, Computational Materials Science **219**:111990 (2023), DOI 10.1016/j.commatsci.2022.111990; accepted-manuscript PDF via OSTI https://www.osti.gov/servlets/purl/1995713 (preprint dated 10 Aug 2023).
- **URL:** https://www.osti.gov/servlets/purl/1995713 ; https://doi.org/10.1016/j.commatsci.2022.111990
- **Read:** Direct (full 22-page OSTI accepted-manuscript PDF, text extracted).
- **Exact statements used:**
  - Title/highlights/abstract: discrete event simulation as alternative to discrete time for CA models of grain growth; speedup in execution time "up to an order of magnitude"; elimination of numerical errors from overshooting grain capture events and from approximating a Poisson process by a Bernoulli process; speedup model explains outcomes.
  - §1: develops discrete-event realizations of (i) Raabe probabilistic CA and (ii) de-centered square model of grain growth; time-stepped simulation needs a time step; large step increases error/simultaneous capture events; discrete-event simulation realizes Poisson process limit and eliminates simultaneous capture errors; compares execution times for step size small enough to eliminate simultaneous captures.
  - §2: discrete event models based on Discrete Event System Specification (DEVS); each cell has time advance `ta(q)` and next change time; cell informs neighbors of changes; trivial time-to-discrete-event transformation exists but efficiency requires modeling; activity tracking/speedup mechanisms discussed.
  - Caveats: speedup depends on model and step size; the event-driven method still simulates probabilistic/asynchronous grain-growth models; not deterministic ECA; no domain/phase/morphism vocabulary; no formal reproduction theorem.
- **Hypotheses/scope/limits:** probabilistic/asynchronous CA for materials science; discrete-event (DEVS-style) simulation; no Rule 110/ECA; no spacetime domain/interface-aware events; no exact cost tuple for table/clock/encoder.
- **Round-13 relevance:** strong direct prior for discrete-event CA simulation and speedup/accuracy claims; constrains novelty of "domain-aware event-driven simulator". Round 13 must distinguish its domain/morphism/phase-interface-based events and exact reproduction theorem from generic discrete-event CA simulation.

---

## Topic 5 — Computation across scales, simulation/asynchrony and cybernetics context

### R13-S43 — Wainer, Cellular modeling with Cell-DEVS: A discrete-event cellular automata formalism
- **Citation/version:** G. A. Wainer, *Cellular Modeling with Cell-DEVS: A Discrete-Event Cellular Automata Formalism*, in *Cellular Automata* (A. Adamatzky, ed.), Lecture Notes in Computer Science, Springer, pp. 6–15 (2014), DOI 10.1007/978-3-319-11520-7_2.
- **URL:** https://doi.org/10.1007/978-3-319-11520-7_2
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only: Cell-DEVS discrete-event CA formalism. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for formal discrete-event CA (Cell-DEVS); reinforces that event-driven CA formalisms are established.

### R13-S44 — Gronewold, Sonnenschein, Event-based modelling of ecological systems with asynchronous cellular automata
- **Citation/version:** A. Gronewold, M. Sonnenschein, *Event-based modelling of ecological systems with asynchronous cellular automata*, Ecological Modelling **108**(1–3):37–52 (1998), DOI 10.1016/S0304-3800(98)00017-9.
- **URL:** https://doi.org/10.1016/S0304-3800(98)00017-9
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only: event-based modelling with asynchronous CA. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for event-based/asynchronous CA modeling (ecological), showing the general idea is old.

### R13-S45 — Pighizzini, Asynchronous automata versus asynchronous cellular automata
- **Citation/version:** G. Pighizzini, *Asynchronous automata versus asynchronous cellular automata*, Theoretical Computer Science **132**(1–2):179–207 (1994), DOI 10.1016/0304-3975(94)90232-1.
- **URL:** https://doi.org/10.1016/0304-3975(94)90232-1
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior formal comparison of asynchronous automata and asynchronous CA.

### R13-S46 — Fatès, Asynchronous cellular automata
- **Citation/version:** N. Fatès, *Asynchronous Cellular Automata*, in *Cellular Automata* (Encyclopedia of Complexity and Systems Science), Springer, pp. 73–92 (2018), DOI 10.1007/978-1-4939-8700-9_671.
- **URL:** https://doi.org/10.1007/978-1-4939-8700-9_671
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior survey/encyclopedia entry on asynchronous CA.

### R13-S47 — Schönfisch, de Roos, Synchronous and asynchronous updating in cellular automata
- **Citation/version:** B. Schönfisch, A. de Roos, *Synchronous and Asynchronous Updating in Cellular Automata*, in *Cellular Automata: Research Towards Industry*, Springer, pp. 42–46 (1998), DOI 10.1007/978-1-4471-1281-5_5.
- **URL:** https://doi.org/10.1007/978-1-4471-1281-5_5
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior comparison of synchronous vs asynchronous CA updating (relevant to event ordering/clock models).

### R13-S48 — Chepin, Robotics: From first-order cybernetics to third-order cybernetics
- **Citation/version:** E. Chepin, *Robotics: From first-order cybernetics to third-order cybernetics*, Procedia Computer Science **190**:130–136 (2021), DOI 10.1016/j.procs.2021.06.016.
- **URL:** https://doi.org/10.1016/j.procs.2021.06.016
- **Read:** Abstract/metadata (Crossref metadata; ScienceDirect OA PDF returned HTTP 403 challenge; no abstract in Crossref).
- **Exact statements used:** title/venue only: first-order to third-order cybernetics in robotics. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched. Note: the exact phrase "level-III cybernetics" was not found in Crossref/arXiv/prior ledgers; "third-order cybernetics" exists as a general cybernetics term (this entry + `R13-S49`), and must not be conflated with a formal CA sensing/regulation/self-maintenance/self-reproduction hierarchy.
- **Round-13 relevance:** terminology context for cybernetics "levels"; warns against presenting a new "level-III cybernetics" scale as established terminology without definition; Round-13 cybernetics claims should use explicit sensing/regulation/self-maintenance/self-reproduction definitions and cite `R9-S54`/`R13-S11`/`R13-S28`/`R13-S30`.

### R13-S49 — von Foerster, Ethics and second-order cybernetics
- **Citation/version:** H. von Foerster, *Ethics and Second-Order Cybernetics*, in *Understanding Understanding: Essays on Cybernetics and Cognition*, Springer, pp. 287–304 (2003), DOI 10.1007/0-387-21722-3_14.
- **URL:** https://doi.org/10.1007/0-387-21722-3_14
- **Read:** Abstract/metadata (Crossref metadata; Springer PDF not fetched).
- **Exact statements used:** title/venue only: second-order cybernetics (observer/recursion context). No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior for second-order/observer cybernetics; reminds that "cybernetics" levels are broad and often informal; any Round-13 "cybernetics reach" claim must be a precise formal construction/obstruction, not a borrowed level label.

### R13-S50 — Formenti, Kůrka, Subshift attractors of cellular automata
- **Citation/version:** E. Formenti, P. Kůrka, *Subshift attractors of cellular automata*, Nonlinearity **20**(1):105–117 (2006/2007), DOI 10.1088/0951-7715/20/1/007.
- **URL:** https://doi.org/10.1088/0951-7715/20/1/007
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only: subshift attractors of CA. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** prior symbolic-dynamics theory of subshift attractors (relevant to admissible configurations/attractors and reference-free invariant subshifts; complements Pivato's Φ-invariant subshift framework).

### R13-S51 — Baas, Helvik, Higher order cellular automata
- **Citation/version:** N. A. Baas, T. Helvik, *Higher Order Cellular Automata*, Advances in Complex Systems **8**(2–3):169–192 (2005), DOI 10.1142/S0219525905000403.
- **URL:** https://doi.org/10.1142/S0219525905000403
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched.
- **Round-13 relevance:** terminology collision: "higher-order cellular automata" in this literature means CA with higher-order/local-state memory or hierarchical rule structure, not a hierarchy of composite particle species; do not conflate.

### R13-S52 — Krawczyk, New aspects of symmetry of elementary cellular automata
- **Citation/version:** M. J. Krawczyk, *New aspects of symmetry of elementary cellular automata*, Chaos, Solitons & Fractals **78**:86–94 (2015), DOI 10.1016/j.chaos.2015.07.012.
- **URL:** https://doi.org/10.1016/j.chaos.2015.07.012
- **Read:** Abstract/metadata (Crossref metadata; not fetched).
- **Exact statements used:** title/venue only: symmetry aspects of ECA. No theorem attributed.
- **Hypotheses/scope/limits:** not fetched; no exact symmetry group attributed.
- **Round-13 relevance:** prior context for ECA symmetry/gauge questions; reinforces that declared symmetry groups (e.g., reflection/symmetry classes) must be stated explicitly. Round 11 already refuted left-right reflection symmetry for Rule 110 based on its rule table; do not assume reflection as a free gauge without declaration.

---

## Reused prior audited entries (not counted in the 52 new entries)

These were audited in earlier rounds and are relied on here without re-fetch; consult the named ledger for exact quotes/theorem numbers and verification status.

- **Computational mechanics / local causal states / domains / particles / automatic filters:** `R9-S07` Shalizi–Crutchfield 2001 (Direct; causal-state minimality/uniqueness Thms 1–4); `R9-S08` Shalizi 2001 thesis (Direct; Ch. 9 Def. 31 particle, Def. 32 intrinsic periodicity, Def. 33 structural complexity, §9.2.2 domain-transducer view, Thm 17 Hordijk's Rule, ECA 110 `T=1,S=14`; Ch. 10 Def. 41 local causal state, Thms 18–20, Lemma 31 Patch Composition, Thm 23 global composition, Defs. 43–46 domain/defect/d-brane/particle, ECA 54 8 states depth 2, ECA 110 31 states depth 3); `R9-S09` Crutchfield–Hanson 1993 (Direct; regular domains, minimal domain filter App. B); `R9-S10` Hanson–Crutchfield 1997 (Direct; ECA 54 particles `α,β,γ±`, space-time machine/path automaton §4.1, Table 1 interactions); `R9-S11` Hordijk–Shalizi–Crutchfield 2001 (Direct; Defs. 1–3 particle/intrinsic periodicity/structural complexity; **Theorem 1 Hordijk's Rule** `n_{αβ} ≤ P(α)P(β)Δv / (T(Λ_i)S(Λ_i))` Eq. (20); ECA 110 β/κ bound 3; catalog not provably complete); `R9-S12` McTague–Crutchfield 2006 (Direct; automated multi-regular filters, coarsest compatible refinement); `R9-S13` Shalizi et al. 2006 (Direct; local sensitivity/local statistical complexity filters, causal-state reconstruction on ECA 110/54/22/146); `R9-S14` Rupe–Crutchfield 2018 (Direct; local causal states, pure domain fields via temporal/spatial shifts, coherent structures); `R9-S15` Rupe–Crutchfield 2018b (Direct; invariant sets, additive subdynamics, Rule 60 lightcone-shape dependence); `R9-S16` Rupe–Crutchfield 2020 (Direct; spacetime autoencoders); `R11-S39` Rupe et al. 2023 (Direct; local causal states for weather/turbulence); `R9-S17` Wuensche 1999 (Direct; input-entropy variance + glider filtering); `R9-S18` Seck-Tuoh-Mora et al. 2023 (Direct; mean-field random-perturbation glider detection); `R11-S23` Wuensche 2002 (metadata); `R11-S24` Sapin 2010 / `R11-S25` Sapin–Bull–Adamatzky 2007 / `R11-S26` Lohn–Reggia 1997 / `R11-S27` Letourneau 2010 (metadata); `R11-S30` Seck et al. 2020 (Direct); `R11-S31` Cisneros et al. 2021 (metadata); `R11-S37` Jain–Nichele 2024/2025 (Direct/abstract).
- **Defects / domain boundaries / symbolic dynamics:** `R9-S27` Pivato 2007 TCS (Direct; defect defined relative to `Φ`-invariant subshift; Theorem 2.1 decomposition; Theorem 3.3 motion regimes; Prop. 4.1/4.2 undecidability); `R9-S28` Pivato 2007 Fundamenta Informaticae / arXiv:math/0507091v2 (Direct; spectral domain boundaries; rational dislocations; ECA 54/110/184 examples); `R9-S29` Delacourt–Pivato 2009 (Direct; emergent defect dynamics 2D automated search); `R11-S29` Martínez et al. 2018 (Direct; de Bruijn diagrams, subsystem diagrams, jump-graphs).
- **Rule-110 / Rule-54 / Rule-184 / BBS particles, collisions, charges, solitons:** `R9-S19` Cook 2004 (Direct; Rule-110 ether p=14/temporal 7; "all of the known gliders" Figs. 4–5; periods/widths/slopes; glider system; no numbered theorem); `R8B-S03` Cook 2009 (Direct); `R11-S02` Wolfram NKS 2002 online pages (Direct; Rule-110 universality; p. 525 elementary particles; pp. 458/486/497); `R11-S01` Wolfram 1984 (Direct; four classes/defects); `R9-S20` Martínez et al. 2007 (Direct; glider phases `fi_1`/de Bruijn regular language); `R9-S21` Martínez et al. 2012 (Direct; soliton collisions Rules 54/110); `R9-S22` Martínez et al. 2014 (Direct; Rule-54 tiles/gliders/de Bruijn/subset diagrams/abstract machine); `R11-S07` Martínez et al. 2003 (metadata); `R11-S08` Martínez et al. 2006 (metadata); `R11-S09` Seck et al. 2010 (metadata); `R11-S10` Sausedo-Solorio 2010 (Abstract/metadata; see `R13-S09` update); `R11-S11` Martínez 2016 (metadata); `R11-S05` Ninagawa–Martínez 2013 (Direct; LZ complexity during Rule-110 cyclic-tag emulation); `R9-S23` Redeker 2010 (Direct; gliders/ether Rule 54); `R9-S24` Redeker 2017 (Direct; particle interaction language, **Theorem 1 Particle Collisions** `nm' ≷ mn'`, `nm'` interactions); `R9-S25` Redeker 2013 (Direct; flexible time/achronal slicings, closure Def. 3.10); `R9-S30` Evans–Rajewsky–Speer 1999 (Direct; `p=1` ASEP = Rule 184); `R9-S31` Awazu 1999 (Direct; Rule184++C 16 particle types); `R9-S32` Fukś–Boccara 1998 (Direct; generalized deterministic traffic rules); `R9-S33` Nagel–Schreckenberg 1992 (metadata); `R9-S34` Takahashi–Satsuma 1990 (abstract/metadata; soliton CA, infinitely many conserved quantities); `R9-S59` Buča–Klobas–Prosen 2021 (Direct; Rule-54 exact solvability review); `R11-S12` Klobas–Prosen 2022 (Direct; two-species reversible CA, three local conserved charges); `R11-S13` Prosen 2021 (Direct); `R11-S14` Prosen 2023 (Direct; 3-site energy-momentum + 9-site charge); `R11-S15` Prosen 2026 (Direct preprint, AI-assisted; quasilocal towers, Euler-speed bounds); `R11-S16` Paletta–Prosen 2026 (abstract; 6-site charge/tower, preprint); `R11-S17` Lopez-Piqueres et al. 2022 (Direct); `R11-S18` Krajnik et al. 2025 (Direct); `R11-S19` Inoue–Kuniba–Takagi 2012 (Direct; Prop. 2.10 speed `min(l,k)`, conserved `m_l=(E_l-E_{l-1})/l`, Prop. 2.13 two-soliton collision/phase shift, Prop. 2.16 factorized scattering); `R11-S20` Takagi 2004 (abstract/intro; action-angle/rigged configurations); `R11-S21` Ercolani–Ramalheira-Tsu 2022 (Direct; **Theorem 7.8** BBS phase-shift formula); `R11-S22` Takagi 2006 (metadata); `R11-S32` Fisman–Izsak 2025 (Direct; atomic gliders Defs. 13–14, distinct from composite gliders); `R11-S33` Kopra 2020 (Direct; glider automata Theorem 4.1, distinct); `R11-S34` Arrighi–Costes–Maignan 2026 (Direct; causal graph rewriting, Examples 2.4–2.5 asynchronous particle systems, Theorem 4.1 any 1D CA simulated, Theorem 5.1 locality of sequential composition).
- **Conserved quantities / additive CA algebra:** `R11-S40` Boykett 2003 (Direct; Thm 13/Conj 14); `R11-S41` Capobianco–Toffoli 2011 (Direct); `R11-S42` Fukś 2003 (Direct; Props 1–4); `R11-S43` Pivato 2002 (Direct; Prop. 3, Thm 6, Prop. 9, Cor. 10, Props 11–12); `R11-S44` Kari–Taati 2011 (Direct; Thms 1–3, Cor. 4); `R11-S45` Hattori–Takesue 1991 (reported); `R11-S46` Formenti–Kari–Taati 2010 (reported); `R11-S47`–`R11-S53` (metadata/direct as recorded); `R8A-S01` Martin–Odlyzko–Wolfram 1984 (Direct; ring/Frobenius algebra); `R8B-S04` Lindgren–Nordahl 1990 (Direct; periodic-background universality caveats).
- **CA renormalization / coarse-graining / causal emergence:** `R9-S01` Israeli–Goldenfeld 2006 (Direct; Eq. (5) `P A_N = B P_3`, 240/256 ECA); `R9-S02` Edlund–Nilsson Jacobi 2010 (Direct; PCA RG, 21 fixed points, noise instability); `R9-S03` Song–Grochow 2020 (Direct; complete backtracking coarse-graining to `N=7`, 56 new pairs); `R9-S05` Costa–de Melo 2019 (Direct; partitioned CA to stochastic macro); `R9-S35`/`R9-S36` Bulking I/II (Bulking II Direct; space-time rescaling quasi-orders); `R11-S36` Trezzini–Bisio–Perinotti 2025 (Direct; QCA renormalisability condition); `R9-S46` Hoel et al. 2013 (Direct; `CE=EI(macro)-EI(micro)`); `R9-S47` Hoel et al. 2016 (abstract); `R9-S48` Rosas et al. 2020 (Direct); `R9-S49` Barnett–Seth 2023 (Direct; deterministic CA §4.1); `R9-S50` Varley 2020 (Direct preprint; spectral-clustering CE across ECA; Rule 110 causal reduction 0.94, no clear Wolfram-class relation); `R9-S51` Balduzzi 2011 (Direct; excess information, GoL glider); `R9-S52` Kirchhoff et al. 2018 / `R9-S53` Bruineberg et al. 2022 (Markov blankets); `R9-S55` Griebenow et al. 2019 (Direct); `R11-S38` Zhang et al. 2025 (Direct; SVD-based CE); `R11-S35` Riedel–Zenil 2018 (Direct; "causal decomposition" = temporal rule composition, distinct); `R9-S37` Goles et al. 2013 / `R9-S38` Theyssier 2022 / `R9-S41` Kari–Jalonen 2020 / `R9-S42` Vispoel et al. 2022 (simulation/classification caveats); `R9-S39`/`R9-S40` Epperlein (topological conjugacy classes).
- **Observability / realization / composition / cybernetics context:** `R9-S56` Davis et al. 2009 (Direct; finite-horizon observability rank Thm 3.4, Kalman rank Thm 3.5); `R9-S57` Nerode 1958 (reported; Myhill–Nerode); `R9-S58` Holzer–Rauch (reported; product automata); `R9-S54` Beer 2014 (Direct; cognitive domain of a GoL glider, autopoiesis/structural coupling; qualitative).
- **Compression / SLP / graphs:** `R5-S22` Lohrey 2012 SLP survey (reported/search-level); `R5-S24` Ganardi–Jeż–Lohrey balancing SLPs (Direct abstract); `R5-S25` Charikar et al. 2005 smallest grammar (Direct; Thm 1 hardness ratio `<8569/8568`, approximation bounds); `R5-S26` Bille et al. 2015 random access (reported/abstract); `R5-S27` Maneth–Peternek grammar-based graph compression (Direct abstract; SL-HR reachability `O(|G|)`, regular path queries `O(|G||α|)`); `R5-S28` tree grammar compression (reported); `R5B-S1` Charikar et al. (primary; Thms 1/2, 10–13); `R5B-S2` Hucke–Lohrey–Reh (abstract); `R5B-S4` Bille et al. (primary; Thms 1.1–1.3, SLP vs minimal DAG separation p. 515); `R5B-S5` Carfagna et al. 2024/2025 2D SLPs (primary postprint; Def. 4, Props 3–9, 2D SLP NP-complete, δ/γ/g incomparability); `R7-S18` Markey–Schnoebelen SLP matching (Direct/abstract); `R7-S11`/`R8B-S01` Neary–Woods 2006 (Direct; **Theorem 1** Rule-110 prediction logspace-complete for P with unary `t`, bounded initial configuration); `R7-S10` additive closed forms; `R8A-S08` CSLib/Fliess; `R5B-S6` empirical CA compression context (snippet only, not used for theorem).
- **Simulation baselines / complexity / CA-physics framing:** `R5-S32` Gosper 1984 HashLife (reported); `R5-S33` Natal–Al-saadi 2025 (Direct abstract; self-composition `O(n²/log n)` time, `O(n²(log n)³)` space vs `O(n²)` naive); `R11-S03` Wolfram 1985 (reported); `R11-S64`/`R11-S65` Moore 1990/1991 (reported); `R11-S66` Israeli–Goldenfeld 2004 (reported); `R11-S67` Gorard 2018 (reported); `R11-S06` Hughes 2012 (Direct; (2,5) TM universality gap, Theorem 1 causal future emulation); `R11-S62`/`R11-S63` Toffoli–Margolus (reported); `R11-S54`/`R11-S55` Wetterich 2022/2023 (Direct QFT-from-CA); `R11-S56` Topa 2026 (abstract/preprint); `R11-S57`–`R11-S61` Vichniac/Margolus/Frisch–Hasslacher–Pomeau/Fredkin/Zuse (metadata); `R10-S74` 't Hooft 2016 (reported; CA interpretation of QM); `R10-S62`–`R10-S75` causal sets/discrete Lorentz (as recorded in Round 10).

---

## Cross-cutting search/fetch notes

1. **Fetch/search channels used:** direct Python/curl HTTPS fetches of arXiv PDFs (text via PyMuPDF), OSTI accepted-manuscript PDF, open-access IOP/MDPI PDFs, PMC HTML abstract, archive.org OCR text, Crossref `works` API (bibliographic/abstract queries and author queries), Unpaywall OA-location API, arXiv API (`export.arxiv.org/api/query`), archive.org metadata/advancedsearch, OpenLibrary work metadata, and DBLP/OpenAlex/Semantic Scholar attempts.
2. **Blockers/rate limits:** OpenAlex HTTP 429 (daily budget exhausted for this IP); Semantic Scholar API HTTP 429; DBLP API unreachable/non-JSON; Scholarpedia 502; Cloudflare/challenges on ScienceDirect, Springer, MIT Press, Deep Blue, CSHL, Annual Reviews, bioRxiv, ResearchGate, PMC scanned PDF; archive.org *Artificial Life II* lending-restricted; Google/Bing/DuckDuckGo/Brave/Mojeek general searches unusable (redirect/consent/human-verification). These limit completeness and are recorded as search-based absences, never proofs.
3. **Unconditional full-text gaps:** `R13-S09` Sausedo-Solorio 2010 (exact glider values/collision equation still unverified); `R13-S10` Fontana 1992 AL2 chapter (title/pages verified indirectly; no full text); `R13-S05` Hordijk et al. 1996 review (unverified bibliographic record); `R13-S11` Fontana & Buss 1994 PNAS (abstract only); `R13-S26` Langton 1984 (abstract/criterion via review only); `R13-S16` Hordijk & Steel 2004 (definitions via later papers); `R13-S21` Dittrich & Speroni di Fenizio 2007 (via `R13-S18`); `R13-S22` Feinberg 2019 (metadata only). CRNT/Schuster reaction-network primary texts were not separately fetched; Feinberg 2019 (metadata) plus Dittrich/Hordijk organization papers (Direct/via `R13-S18`) are the CRNT prior evidence in this ledger. Sapin/Lohn/Reggia glider-gun/self-replicator search priors are reused from `R11-S24`–`R11-S26` (metadata) and not re-fetched.
4. **Search-based absence statements (not proofs):** no inspected source states the Round-13 composite programme verbatim; no inspected source defines vacuum phases/phase domains/morphisms `A --p--> B`/phase-displacement charge `Q(p)=φ_right-φ_left mod p` for ECA; no inspected source gives the exact Rule-110 ring-1120 shifted-6 interface witness/reclassification; no inspected source gives a reference-free multi-vacuum compressed admissible-configuration graph with declared cost for CA; no inspected source gives the exact iterated closure five-way classification on ECA particle vocabulary; no inspected source gives exact intrinsic identifiability/composition/decomposability criteria with gauge/no-go witnesses in this setting; no inspected source states a domain/morphism-aware event-driven CA simulator with a formal reproduction theorem; no inspected source uses "level-III cybernetics" as a formal CA/cybernetics hierarchy term.
5. **Terminology collisions to keep distinct:** (i) "particle" in computational mechanics/CA glider literature vs Rule-54/BBS integrable quasiparticles vs lattice-gas/PCA; (ii) "domain" in regular-language/CA causal-mechanics vs domain in physics phase transitions; (iii) "charge" as microscopic additive invariant vs table-relative/glider value vs phase-displacement vs algebraic-topological defect residue (`R13-S07`); (iv) "closure" as RAF/chemical-organization closure vs topological closure vs operative closure; (v) "hierarchy" as EvCA/emulation preorder (`R13-S35`), chemical subRAF/irrRAF hierarchy (`R13-S18`), self-replicating scale hierarchy (`R13-S29`), and "higher order CA" (`R13-S51`); (vi) "self-reproduction" as Moore replication vs Langton criterion vs von Neumann criterion (`R13-S28`) vs formal code/machine decomposition (`R13-S30`); (vii) "cybernetics" levels (first/second/third-order) vs formal sensing/regulation/self-maintenance/self-reproduction properties; (viii) "causal decomposition" (Riedel–Zenil temporal rule composition) vs causal states vs morphism composition; (ix) "pangenome sequence graph" (bidirected DNA graph) vs CA admissible-configuration graph vs de Bruijn/subsystem/jump-graphs.
