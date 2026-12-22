# Lane source-audit — Round 14 primary-source ledger (self-maintaining organizations in CA spacetime, closure kinds, perturbation/repair/recruitment, reproduction/heredity, cybernetics, CA individuals/agency, intrinsic/gauge identifiability)

Narrative synthesis, candidate verdicts and open gaps: `sources/round14_findings.md`. Claim rows: `sources/round14_claims.tsv`.

**Legend.** **Direct** = definition/statement/theorem/quote read in the primary text fetched by this lane (arXiv PDF, open-access publisher PDF, OpenLibrary/HAL/PMC full text, or archive.org OCR text where noted). **Abstract/metadata** = only an official abstract, table of contents, and/or bibliographic metadata was fetched; full text was not inspected (abstract-only and metadata-only entries are itemised in the entry). **Reported** = bibliographic record, or a statement quoted inside another inspected source, without inspecting the primary text. **Researcher inference** = this lane's audit judgement (novelty verdicts are search-based and not proofs of absence).

**Counts.** **54 new Round-14 ledger entries** (`R14-S01`..`R14-S54`): **23 Direct**, **29 Abstract/metadata** (16 with an abstract inspected, 13 metadata/TOC only), **2 Reported** (`R14-S01`, `R14-S43`). `R14-S12` is a Round-14 direct-read upgrade of the Round-13 `R13-S21` entry (same work, Dittrich & Speroni di Fenizio 2007; counted once as a Round-14 entry). Prior audited entries reused without re-fetch (Round-9/11/12/13) are listed at the end and are **not** counted in the 54.

**Validation note.** No automated `source_check` tool and no `web_search`/`fetch_content` tool were available in this worker's allowlist. Verification used direct HTTPS `curl`/Python fetches: arXiv PDFs (PyMuPDF 1.27.2.3 text extraction), MDPI open-access PDF, Frontiers open-access PDF, InTech open-access PDF, `ashby.info` full-text PDF of Ashby 1956, Europe PMC `fullTextXML` REST endpoints, PubMed E-utilities `efetch` abstracts, Crossref `works` API, OpenAlex `works` API, Semantic Scholar Graph API, arXiv `export.arxiv.org` API, OpenLibrary `search.json`, archive.org `advancedsearch`/`metadata`, and publisher landing pages. **Blockers/rate limits this round:** OpenAlex returned HTTP 429 after a burst of search queries; Semantic Scholar returned HTTP 429 after a burst; HAL (`hal.science`, `shs.hal.science`) returned an Anubis anti-bot challenge HTML ("Making sure you're not a bot!"); MIT Press OA monograph PDF returned HTTP 403; Springer article/chapter pages returned a 3,038-byte challenge HTML; `philpapers.org` PDF returned HTTP 403; Biodiversity Heritage Library `itempdf` returned HTTP 403; Royal Society `doi/pdf` returned HTTP 403; PMC web PDF endpoints returned a 1,817-byte "Preparing to download"/challenge HTML (two old PMC records also returned HTTP 500 from Europe PMC `fullTextXML`); Universidad de Chile repository landing pages returned HTTP 200 but PDF bitstreams returned an Anubis challenge HTML; archive.org's Maturana & Varela 1980 copy is `access-restricted-item=true`; `figshare.com` returned HTTP 202 with an empty body; CiteSeerX returned HTTP 429; `scholar.archive.org` returned a session-verification page; general web-search engines were not available. These items are marked Abstract/metadata or Reported and are never sole evidence for an exact theorem number; absence claims are search-based.

**Convention note.** Round-14 conventions (ECA rule `f_R(l,c,h)=(R>>(4*l+2*c+h))&1`, ring/line bit indexing, background/ether phase and velocity reporting, caps/provenance, closure-kind labels) are defined in `ROUND14_BRIEF.md` and `context.md`; this ledger records what primary sources state and do not state. Where a source uses a different setting (λ-calculus chemistry, CRS/stoichiometric reaction networks, 2D Lenia/neural CA, protocell consumer–resource chemostats, continuous-time particle systems, hardware CA), it is recorded.

---

## Topic 1 — Autopoiesis, autonomy, organizational closure

### R14-S01 — Maturana, Varela, Autopoiesis and Cognition: The Realization of the Living
- **Citation/version:** H. R. Maturana, F. J. Varela, *Autopoiesis and Cognition: The Realization of the Living*, Boston Studies in the Philosophy of Science **42**, D. Reidel, Dordrecht/Boston (1980), DOI 10.1007/978-94-009-8947-4; archive.org item `autopoiesiscogni0042matu` (1980, xxx+141 pp., bibliography pp. 139–140).
- **URL:** https://doi.org/10.1007/978-94-009-8947-4 ; https://archive.org/details/autopoiesiscogni0042matu
- **Read:** Reported (Crossref/OpenAlex/OpenLibrary/archive.org metadata inspected; archive.org copy is `access-restricted-item=true` (lending), so no OCR/full text; Springer chapter page returned a challenge HTML). The p. 78 definition is quoted inside `R14-S50` (Direct, Battle 2024 arXiv:2401.07969, citing [8, p. 78]).
- **Exact statements used:** quoted definition (via `R14-S50`): "An autopoietic machine is a machine organized (defined as a unity) as a network of processes of production (transformation and destruction) of components." `R14-S50` also reports the two-component reading: (1) organizational closure (network of processes of production) and (2) structural closure (homeostatically maintained boundary). No theorem number attributed to the 1980 book itself.
- **Hypotheses/scope/limits:** philosophical/theoretical biology; definitional/programmatic, not a finite CA theorem; full text not inspected this round.
- **Round-14 relevance:** canonical prior for autopoiesis, organizational closure and self-production as a unity; any Round-14 "organizational closure/self-maintenance" definition must be positioned against this and against `R14-S06`–`R14-S09`.

### R14-S02 — Varela, Maturana, Uribe, Autopoiesis: the organization of living systems, its characterization and a model
- **Citation/version:** F. G. Varela, H. R. Maturana, R. Uribe, *Autopoiesis: the organization of living systems, its characterization and a model*, BioSystems **5**(4):187–196 (1974), DOI 10.1016/0303-2647(74)90031-8; PMID 4407425.
- **URL:** https://doi.org/10.1016/0303-2647(74)90031-8 ; OA location reported by OpenAlex: http://repositorio.uchile.cl/handle/2250/160309
- **Read:** Abstract/metadata (Crossref/OpenAlex/PubMed records; no abstract in PubMed; repository landing page fetched HTTP 200 but the PDF bitstream returned an Anubis anti-bot challenge HTML). The model (Varela's tesselation/CA model of autopoiesis: substrate/catalyst/link particles on a rectangular grid; pair of substrate particles transformed into a link by a catalyst; links bond with obtuse bond-angle constraint to close a boundary around the catalyst) is described in `R14-S50` (Direct) and `R14-S51`.
- **Exact statements used:** bibliographic metadata only from the 1974 paper; model details are quoted from `R14-S50` §3 ("Cellular Automaton, or tesselation model, described by Francisco Varela ... to explain the process of autopoiesis in concrete terms"), which reimplements Varela's original algorithm on a rectangular grid and mentions earlier FORTRAN code and McMullin's SCL/SWARM reimplementation.
- **Hypotheses/scope/limits:** 2D grid/particle model; not an ECA-panel pipeline; not a finite-cap closure certificate; full 1974 text not inspected.
- **Round-14 relevance:** strong prior that a concrete CA/tesselation model of autopoietic organizational closure + boundary repair already exists (substrate uptake, catalyst, link boundary, decay and re-bonding); Round-14 must distinguish an ECA rule-derived auto-discovery pipeline from Varela's hand-designed autopoiesis model.

### R14-S03 — Varela, Principles of Biological Autonomy (1979; new annotated OA edition 2025)
- **Citation/version:** F. J. Varela, *Principles of Biological Autonomy*, North-Holland, New York (1979); new annotated edition: MIT Press (2025), DOI 10.7551/mitpress/14875.001.0001, edited/annotated by E. Di Paolo and E. Thompson.
- **URL:** https://doi.org/10.7551/mitpress/14875.001.0001 (OA monograph PDF URL reported by OpenAlex: https://direct.mit.edu/books/oa-monograph-pdf/2523219/book_9780262381833.pdf)
- **Read:** Abstract/metadata (OpenAlex abstract of the 2025 edition and OpenLibrary records OL4083348W/OL42399087W inspected; the MIT Press OA PDF returned HTTP 403 and the `.bin` fetch returned an anti-bot/JS HTML page). No full text inspected.
- **Exact statements used:** publisher abstract (2025 edition): the 1979 classic "putting forth a novel theory of how living systems produce and maintain themselves"; introduces "the key concept of autonomy derived as an elaboration of the idea of autopoiesis (the self-production and self-distinction) of living organisms"; covers systems theory, neuroscience, perception, immune networks, participatory epistemology. No theorem number attributed.
- **Hypotheses/scope/limits:** theoretical biology monograph; abstract only this round.
- **Round-14 relevance:** canonical prior for autonomy as elaboration of autopoiesis; Round-14 agency/autonomy/identity claims must be operational and must not re-announce autonomy/autopoiesis as new.

### R14-S04 — Di Paolo, Autopoiesis, Adaptivity, Teleology, Agency
- **Citation/version:** E. A. Di Paolo, *Autopoiesis, Adaptivity, Teleology, Agency*, Phenomenology and the Cognitive Sciences **4**(4):429–452 (2005), DOI 10.1007/s11097-005-9002-y.
- **URL:** https://doi.org/10.1007/s11097-005-9002-y
- **Read:** Abstract/metadata (Crossref/OpenAlex/Semantic Scholar records; publisher abstract elided by Springer in APIs; Springer page returned a challenge HTML; CiteSeerX record returned HTTP 429; OpenAlex lists a figshare record that returned HTTP 202 empty). **Abstract itself not inspected.**
- **Exact statements used:** title/venue/pages only; no exact definition attributed. (Secondary pointers: `R14-S09` and `R14-S51` treat adaptivity/agency/autopoiesis as a conceptual cluster; do not attribute specific sentences to Di Paolo 2005 without reading it.)
- **Hypotheses/scope/limits:** philosophy of biology/cognitive science; not inspected this round.
- **Round-14 relevance:** named prior for autopoiesis–adaptivity–teleology–agency; a central reading gap for any Round-14 "agency/adaptivity" operational criterion. Recorded as metadata-level only.

### R14-S05 — Di Paolo, Extended Life
- **Citation/version:** E. Di Paolo, *Extended Life*, Topoi **28**(1):9–21 (2008/2009; online 2008), DOI 10.1007/s11245-008-9042-3.
- **URL:** https://doi.org/10.1007/s11245-008-9042-3
- **Read:** Abstract/metadata (Crossref/OpenAlex records; abstract elided; publisher page challenge; CiteSeerX 429). **Abstract itself not inspected.**
- **Exact statements used:** title/venue/pages only; no exact statement attributed.
- **Hypotheses/scope/limits:** philosophy; not inspected.
- **Round-14 relevance:** prior context for extended/embodied autonomy (autopoiesis and environment coupling); constrains novelty of "organization + environment/resource coupling" framings. Open verification gap.

### R14-S06 — Ruiz-Mirazo, Moreno, Basic Autonomy as a Fundamental Step in the Synthesis of Life
- **Citation/version:** K. Ruiz-Mirazo, A. Moreno, *Basic Autonomy as a Fundamental Step in the Synthesis of Life*, Artificial Life **10**(3):235–259 (2004), DOI 10.1162/1064546041255584; PMID 15245626.
- **URL:** https://doi.org/10.1162/1064546041255584
- **Read:** Abstract/metadata (OpenAlex abstract inspected; full text closed; PubMed record inspected).
- **Exact statements used (abstract):** "In the search for the primary roots of autonomy (a pivotal concept in Varela's comprehensive understanding of living beings), the theory of autopoiesis provided an explicit criterion to define minimal life in universal terms, and was taken as a guideline in the research program for the artificial synthesis of biological systems"; the authors "offer an alternative way of conceiving the most basic forms of autonomy", giving "a bottom-up account of the origins of 'self-production' (or self-construction, as we propose to call it), pointing out which are the minimal material and energetic requirements for the constitution of basic autonomous systems", and argue autopoietic theory "was formulated in highly abstract terms".
- **Hypotheses/scope/limits:** conceptual/programmatic; no finite CA construction or exact theorem.
- **Round-14 relevance:** prior for minimal/basic autonomy, self-construction vs autopoiesis abstraction critique, and material/energetic (resource) requirements; directly constrains novelty of "self-maintenance/autonomy" criteria and resource-uptake framing.

### R14-S07 — Moreno, Mossio, Biological Autonomy: A Philosophical and Theoretical Enquiry
- **Citation/version:** A. Moreno, M. Mossio, *Biological Autonomy: A Philosophical and Theoretical Enquiry*, History, Philosophy and Theory of the Life Sciences **12**, Springer (2015), DOI 10.1007/978-94-017-9837-2.
- **URL:** https://doi.org/10.1007/978-94-017-9837-2 ; OA (HAL) reported URL https://hal.science/hal-01151449v1/file/Book_Autonomy_web.pdf
- **Read:** Abstract/metadata (OpenAlex/Semantic Scholar book record inspected: table of contents "Life as autonomy; I. Constraints and organisational closure; II. Biological emergence and inter-levels causation; III. Teleology, normativity, and functionality; IV. Agency; V. Evolution: the historical dimension of autonomy; VI. Organisms and levels of autonomy; VII. Cognition; VIII. Opening conclusions"; HAL full-text PDF returned an Anubis anti-bot challenge).
- **Exact statements used:** table-of-contents topics only; no theorem or exact definition attributed from full text. Companion paper `R14-S08` abstract inspected.
- **Hypotheses/scope/limits:** philosophy of biology monograph; full text not inspected.
- **Round-14 relevance:** strong prior that organizational closure, emergence, teleology/normativity, agency, evolution/history and levels of autonomy are systematically treated; Round-14 must define operational tests and exact certificates, not claim these concepts.

### R14-S08 — Mossio, Saborido, Moreno, An Organizational Account of Biological Functions
- **Citation/version:** M. Mossio, C. Saborido, A. Moreno, *An Organizational Account of Biological Functions*, The British Journal for the Philosophy of Science **60**(4):813–841 (2009), DOI 10.1093/bjps/axp036.
- **URL:** https://doi.org/10.1093/bjps/axp036 ; OA (HAL) reported URL https://shs.hal.science/halshs-00792047/document
- **Read:** Abstract/metadata (OpenAlex/Semantic Scholar abstract inspected; HAL PDF returned Anubis anti-bot challenge).
- **Exact statements used (abstract):** "we develop an organizational account that defines biological functions as causal relations subject to closure in living systems, interpreted as the most typical example of organizationally closed and differentiated self-maintaining systems"; the account grounds teleology/normativity "in the current organization of a system"; sections include "4. Biological Self-maintenance 4.1 Closure, teleology, and normativity 4.2 Organizational differentiation".
- **Hypotheses/scope/limits:** philosophy of biology; no finite CA construction; full text not inspected.
- **Round-14 relevance:** prior for "closure + self-maintenance + organizational differentiation" and normativity; an operational CA criterion must show what exact finite certificate it adds.

### R14-S09 — Ruiz-Mirazo, Shirt-Ediss, Escribano-Cabeza, Moreno, The Construction of Biological 'Inter-Identity' ...
- **Citation/version:** K. Ruiz-Mirazo, B. Shirt-Ediss, M. Escribano-Cabeza, A. Moreno, *The Construction of Biological 'Inter-Identity' as the Outcome of a Complex Process of Protocell Development in Prebiotic Evolution*, Frontiers in Physiology **11**:530 (26 May 2020), DOI 10.3389/fphys.2020.00530.
- **URL:** https://doi.org/10.3389/fphys.2020.00530 ; PDF https://www.frontiersin.org/articles/10.3389/fphys.2020.00530/pdf
- **Read:** Direct (full 15-page open-access PDF, text extracted).
- **Exact statements used:**
  - Abstract: identity used both (i) as "token-identity: identity as permanence or endurance over time" distinguishing "a system as a particular material entity that is conserved as such in a given environment" and (ii) as "type-identity: identity as an equivalence relationship"; biological systems are "a highly complex and dynamic, far-from-equilibrium organization of very diverse molecular components and transformation processes ... that maintain themselves in constant interaction with their corresponding environments, including other systems of similar nature"; living entities depend on "a naturalized von Neumann constructor architecture" subsuming "a history of ecological and evolutionary interactions".
  - Keywords: origins of life, prebiotic systems chemistry, reproducing protocells, pre-Darwinian evolution, minimal autonomy, ecopoiesis.
  - Text discusses dissipative structures (Bénard convection, B-Z waves) as stationary macroscopic states whose identity depends on interaction with environment; token/type identity; protocell fission/reproduction and resource availability.
- **Hypotheses/scope/limits:** hypothesis-and-theory article; protocell/origin-of-life setting; no finite CA code, exact theorem, or explicit caps.
- **Round-14 relevance:** strong prior for separating token vs type identity (a gauge/equivalence/representation issue), and for environment-coupled self-maintenance, protocell reproduction, and "naturalized von Neumann" framing; constrains novelty of "intrinsic identity/gauge" claims.

### R14-S10 — Moreno, Ruiz-Mirazo, The problem of the emergence of functional diversity in prebiotic evolution
- **Citation/version:** A. Moreno, K. Ruiz-Mirazo, *The problem of the emergence of functional diversity in prebiotic evolution*, Biology & Philosophy **24**(5):585–605 (2009), DOI 10.1007/s10539-009-9178-6.
- **URL:** https://doi.org/10.1007/s10539-009-9178-6
- **Read:** Abstract/metadata (Crossref/OpenAlex metadata; abstract elided; full text closed). **Abstract not inspected.**
- **Exact statements used:** title/venue/pages only.
- **Hypotheses/scope/limits:** philosophy of biology; not inspected.
- **Round-14 relevance:** prior context for functional diversity/novelty in prebiotic evolution; caution against claiming functional-diversity emergence as new.

### R14-S11 — Ruiz-Mirazo, Moreno, Autonomy in evolution: from minimal to complex life
- **Citation/version:** K. Ruiz-Mirazo, A. Moreno, *Autonomy in evolution: from minimal to complex life*, Synthese **185**(1):21–52 (2012; online 2011), DOI 10.1007/s11229-011-9874-z.
- **URL:** https://doi.org/10.1007/s11229-011-9874-z
- **Read:** Abstract/metadata (Crossref/OpenAlex metadata; abstract elided; full text closed). **Abstract not inspected.**
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** philosophy of biology; not inspected.
- **Round-14 relevance:** prior for the minimal-to-complex autonomy hierarchy; constrains "levels of organization/autonomy" novelty claims.

---

## Topic 2 — Chemical organizations, RAF/CRS, chemotons, autocatalytic resource use

### R14-S12 — Dittrich, Speroni di Fenizio, Chemical Organization Theory (direct-read upgrade of R13-S21)
- **Citation/version:** P. Dittrich, P. Speroni di Fenizio, *Chemical Organization Theory: towards a theory of constructive dynamical systems*, arXiv:q-bio/0501016v1 (12 Jan 2005, 20 pp.); journal version *Chemical Organisation Theory*, Bulletin of Mathematical Biology **69**(4):1199–1231 (2007), DOI 10.1007/s11538-006-9130-8. (Round-13 `R13-S21` was Abstract/metadata; this is a Round-14 direct read of the arXiv version; same work.)
- **URL:** https://arxiv.org/abs/q-bio/0501016 ; https://doi.org/10.1007/s11538-006-9130-8
- **Read:** Direct (full 20-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: "a chemical organization [is] a closed and mass-maintaining set of components"; theory maps a reaction network to a set of organizations and connects dynamics in state space to movement in the set of organizations.
  - Input/output handled by adding reaction rules `∅→a` (inflow) and `a→∅` (outflow/decay) to `R` (§ "Input and Output").
  - **Definition 2** (closed set): `C ⊆ M` is closed if for all reactions `(A→B) ∈ R` with `A ∈ PM(C)`, `B ∈ PM(C)`. **Definition 3**: `GCL(S)` is the smallest closed set containing `S`. Closed sets form a lattice.
  - **Definition 4** (self-maintaining): every molecule `s ∈ S` used up within `S` is also produced within `S`. **Definition 5**: a semi-organization is a closed and self-maintaining set.
  - **Definition 6** (mass-maintaining): for stoichiometric matrix `M` (m×n) and flux vector `v ∈ R^n`, all reactions with reactants in `PM(C)` have `v > 0`, all others `v = 0`, and `Mv ≥ 0` on `C`. **Definition 7**: a set `O ⊆ M` that is closed and mass-maintaining is called an **organization**. **Lemma 1**: every organization is a semi-organization.
  - Example 1: 4 molecules, 8 rules; 16 possible sets; "9 closed sets, 8 self-maintaining sets, 7 mass-maintaining sets, and 7 semi-organizations, 6 of which are organizations".
  - **Theorem 1**: for `ẋ = Mv(x) = f(x)`, if `x'` is a fixed point `f(x')=0` and `φ` maps states to molecule sets (Def. 13), then `φ(x')` is an organization; corollary: "a fixed point is an instance of a closed set, a self-maintaining set, and of a semi-organization"; an organization need not possess a fixed point.
- **Hypotheses/scope/limits:** finite algebraic chemistry `⟨M,R⟩` with stoichiometric flux cone; no spatial lattice, no CA rule, no dynamics-realizability test on a spacetime configuration, no repair/perturbation experiment, no reproduction/heredity.
- **Round-14 relevance:** the strongest formal prior for algebraic closure + self-maintaining/mass-maintaining organizations; Round-14's "algebraic closure" (`P_{n+1}=P_n ∪ Products`) and "organizational closure" must state their exact relation/difference from `GCL`, self-maintaining, semi-organization, mass-maintaining and organization, and cannot claim these terms as new.

### R14-S13 — Hordijk, Steel, Autocatalytic Networks at the Basis of Life's Origin and Organization
- **Citation/version:** W. Hordijk, M. Steel, *Autocatalytic Networks at the Basis of Life's Origin and Organization*, Life **8**(4):62 (2018), DOI 10.3390/life8040062; PMCID PMC6315399.
- **URL:** https://doi.org/10.3390/life8040062 ; https://www.mdpi.com/2075-1729/8/4/62/pdf ; https://pmc.ncbi.nlm.nih.gov/articles/PMC6315399/
- **Read:** Direct (full 12-page MDPI open-access PDF and Europe PMC fullTextXML, text extracted).
- **Exact statements used:**
  - §2 compares five formal minimal-life models: hypercycles (Eigen & Schuster), chemotons (Gánti, "three chemically coupled subsystems: (1) an autocatalytic metabolism, (2) a genetic system, and (3) a membrane"), autopoietic systems (Maturana & Varela), `(M,R)` systems (Rosen), collectively autocatalytic sets (Kauffman). "Autopoietic systems [10] and (M,R) systems [11] are both abstract models of living systems focusing on functional closure. In other words, such systems produce their own components in such a way as to maintain their own internal (network) structure through which these components are produced. However, these models were formulated without any specific chemical basis."
  - §4 RAF definition: a (sub)set `R` of reactions is RAF if (1) **Reflexively Autocatalytic (RA)**: each `r ∈ R` is catalyzed by at least one molecule type either a product of `R` or present in the food set `F`; (2) **F-generated (F)**: all reactants in reactions in `R` can be created from `F` using reactions only from `R`. "The food set F is a subset of molecule types that can be assumed to be available in the environment."
  - §5: CRS = molecule types + food set + reactions + catalysis; if a RAF subset exists there is "a unique maximal one" (maxRAF) found by a polynomial-time algorithm; subRAFs form a poset; minimal elements are irreducible RAFs (irrRAFs); closed RAF: any reaction whose reactants and catalysts are available from within the subRAF is included; "Closed RAFs are closely connected to 'organizations' in chemical organization theory"; a 9-reaction maxRAF contains 305 subRAFs and 6 irrRAFs.
- **Hypotheses/scope/limits:** finite CRS/RAF combinatorial formalism; no CA lattice, no spacetime realization, no perturbation/repair/reproduction-with-variation experiment; "autocatalytic sets are a necessary (although not sufficient) condition for life-like behavior".
- **Round-14 relevance:** canonical prior for closure/self-maintenance/hierarchy in reaction networks and for the food-set/environment concept (resource recruitment); Round-14 must compare against RAF/closed-RAF/COT and cannot present closure-lattice or hierarchy concepts as new.

### R14-S14 — Hordijk, Steel, Chasing the tail: The emergence of autocatalytic networks
- **Citation/version:** W. Hordijk, M. Steel, *Chasing the tail: The emergence of autocatalytic networks*, BioSystems **152**:1–10 (2017), DOI 10.1016/j.biosystems.2016.12.002; PMID 28027958.
- **URL:** https://doi.org/10.1016/j.biosystems.2016.12.002
- **Read:** Abstract/metadata (PubMed abstract inspected; full text closed).
- **Exact statements used (abstract):** living systems "sustain a biochemistry in which all reactions are coordinated by catalysts, and all reactants (along with the catalysts) are either produced by the system itself or are available from the environment"; reviews the autocatalytic-network hypothesis from Kauffman through RAF theory and experiments; concludes with future-work suggestions.
- **Hypotheses/scope/limits:** review; no new theorem or CA construction.
- **Round-14 relevance:** review-level prior confirming RAF/autocatalytic network framework and environment-supplied reactants.

### R14-S15 — Loutchko, An algebraic characterization of self-generating chemical reaction networks using semigroup models
- **Citation/version:** D. Loutchko, *An algebraic characterization of self-generating chemical reaction networks using semigroup models*, Journal of Mathematical Biology **86**(5) (2023), DOI 10.1007/s00285-023-01899-4; arXiv:2207.05335v1 (12 Jul 2022, 33 pp.).
- **URL:** https://arxiv.org/abs/2207.05335 ; https://doi.org/10.1007/s00285-023-01899-4
- **Read:** Direct (full 33-page arXiv PDF, text extracted).
- **Exact statements used:**
  - CRS datum: finite chemicals `X`, reactions `R`, catalysis `C ⊂ X×R`, food set `F ⊂ X`; RAF = each chemical can be generated from `F` by catalyzed reactions; `X_F = X \ F`.
  - Semigroup models `S_R = ⟨φ_r⟩`, `S = ⟨φ_x⟩` with composition `∘` (subsequent functionality) and idempotent addition `+` (simultaneous application), `φ_x = Σ_{(x,r)∈C} φ_r`.
  - **Theorem 4.1**: a CRS is RAF iff `Φ_{X_F}(∅) = X_F` for the maximal function. **Corollary 4.2**, **Proposition 4.3** (`X'_F = Φ_{X'_F}(∅)` is sufficient for RAF).
  - Generative dynamics `Y ↦ Φ_Y(∅)`; **Theorem 4.8**: the maximal RAF set of chemicals is the fixed point reached from initial condition `X_F`; **Proposition 4.6**, **Lemma 4.7**, **Corollary 4.9** (nilpotent semigroup ⇒ no nontrivial self-generating set).
  - **Definition 4.11**: the functional closure of a RAF set `X'_F` is the fixed point `X'^*g_F` of the generative dynamics; `X'_F` is functionally closed iff `Φ_{X'_F}(∅)=X'_F`. **Lemma 4.12**: unique minimal functionally closed RAF containing `X'_F`.
  - **Theorem 4.14**: the lattice of functionally closed RAF sets is given by `N := ⋃_{i=0}^{|X_F|} N_i` built from the reduced generative dynamics `Y ↦ Y ∩ Φ_Y(∅)`; illustrative example with three functionally closed sets and multiple minimal functionally closed sets containing `{d}`.
  - **Theorem 3.7** (semigroup elements represented by decorated rooted trees), **Lemma 3.12** (condition (F) for a chemical `x ∈ X_F`).
- **Hypotheses/scope/limits:** finite CRS with catalysis and food set; algebraic/combinatorial, not spatial CA; no spacetime realization or organizational-closure/repair test.
- **Round-14 relevance:** very strong prior for *algebraic closure as a generative fixed point*, the closure operator, and the lattice of closed self-generating sets; Round-14's algebraic closure iteration/classification must position against `Φ_Y(∅)` dynamics and Theorem 4.14 or risk relabeling.

### R14-S16 — Gánti, Organization of chemical reactions into dividing and metabolizing units: the chemotons
- **Citation/version:** T. Gánti, *Organization of chemical reactions into dividing and metabolizing units: the chemotons*, BioSystems **7**(1):15–21 (1975), DOI 10.1016/0303-2647(75)90038-6; PMID 1156666.
- **URL:** https://doi.org/10.1016/0303-2647(75)90038-6
- **Read:** Abstract/metadata (Crossref/OpenAlex/PubMed metadata; PubMed record has no abstract; full text closed).
- **Exact statements used:** title/venue/pages only; chemoton described via `R14-S13` (three coupled subsystems: autocatalytic metabolism, genetic system, membrane) and `R14-S25` (Gánti's three subsystems listed as metabolic, self-replicating genetic, self-organizing membrane). No theorem attributed.
- **Hypotheses/scope/limits:** early theoretical model; not inspected directly.
- **Round-14 relevance:** canonical prior for a minimal self-reproducing metabolizing unit with boundary and genetic subsystem; constrains claims about "self-maintaining organization + reproduction + boundary".

### R14-S17 — Gánti, The Principles of Life
- **Citation/version:** T. Gánti, *The Principles of Life*, Oxford University Press (2003), DOI 10.1093/acprof:oso/9780198507260.001.0001 (eds. E. Szathmáry, J. Griesemer).
- **URL:** https://doi.org/10.1093/acprof:oso/9780198507260.001.0001
- **Read:** Abstract/metadata (OpenAlex abstract and OpenLibrary OL13615922W/OL12050166W metadata; full text closed).
- **Exact statements used (abstract):** "Based on the author's theory of fluid (chemical) automata, this book proves that all living systems are basically program-controlled, self-reproducing fluid automata, and that such automata behave as living systems. The simplest such construction — the chemoton — behaves as living, and all living systems have chemoton-type organization. This means that the chemoton model is the minimum model of life."
- **Hypotheses/scope/limits:** theoretical biology book; fluid automata not CA spacetime; no exact theorem number/formal definition inspected.
- **Round-14 relevance:** prior for "fluid automaton"/chemoton self-reproduction and chemical automata; constrains CA-automaton-of-life novelty claims.

### R14-S18 — Giri, Jain, The Origin of Large Molecules in Primordial Autocatalytic Reaction Networks
- **Citation/version:** V. Giri, S. Jain, *The Origin of Large Molecules in Primordial Autocatalytic Reaction Networks*, PLoS ONE **7**(1):e29546 (2012), DOI 10.1371/journal.pone.0029546; arXiv:1110.3618v1 (17 Oct 2011, 49 pp.).
- **URL:** https://arxiv.org/abs/1110.3618 ; https://doi.org/10.1371/journal.pone.0029546
- **Read:** Direct (full 49-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: autocatalytic sets (ACSs) in a stylized prebiotically plausible chemistry; large molecules produced by coalescence of smaller ones, with "the smallest molecules, the 'food set', being buffered"; some reactions catalyzed by molecules within the chemistry; "ACSs, if present in the catalytic network, can focus the resources of the system into a sparse set of molecules. ACSs can produce a bistability in the population dynamics".
- **Hypotheses/scope/limits:** population-dynamics ODE/stochastic model of chemistry; not spatial CA; buffered food set = exogenous resource supply.
- **Round-14 relevance:** prior for resource supply (buffered food set) and resource focusing by autocatalytic closure; supports the objection that "resource recruitment" can be recoded as a buffered food set / inflow.

### R14-S19 — Müller, Széliová, Zanghellini, Elementary vectors and autocatalytic sets for resource allocation in next-generation models of cellular growth
- **Citation/version:** S. Müller, D. Széliová, J. Zanghellini, *Elementary vectors and autocatalytic sets for resource allocation in next-generation models of cellular growth*, PLoS Computational Biology **18**(2):e1009843 (2022), DOI 10.1371/journal.pcbi.1009843; PMCID PMC8853647.
- **URL:** https://doi.org/10.1371/journal.pcbi.1009843
- **Read:** Abstract/metadata (OpenAlex abstract inspected; full text not fetched).
- **Exact statements used (abstract):** introduces elementary growth modes (EGMs) and elementary growth vectors (EGVs) for next-generation metabolic models with explicit synthesis reactions for macromolecules; elementary flux modes (EFMs) and biomass reaction dependence discussed; "autocatalytic sets" appear in title; EGMs "generate the growth cone", EGVs "generate a growth polyhedron and depend also on growth rate".
- **Hypotheses/scope/limits:** metabolic-network linear/convex cone models; resource allocation in cellular growth, not CA.
- **Round-14 relevance:** prior that resource allocation coupled to autocatalytic network models is studied; object-level CA "resource recruitment" must not be presented as a new general concept, only a finite CA operationalization.

### R14-S20 — Epstein, Axtell, Growing Artificial Societies (Sugarscape)
- **Citation/version:** J. M. Epstein, R. Axtell, *Growing Artificial Societies: Social Science from the Bottom Up*, MIT Press/Brookings (1996), DOI 10.7551/mitpress/3374.001.0001.
- **URL:** https://doi.org/10.7551/mitpress/3374.001.0001
- **Read:** Abstract/metadata (OpenAlex abstract inspected; full text closed).
- **Exact statements used (abstract):** Sugarscape agent-based simulation; abstract states fundamental collective behaviors such as group formation, cultural transmission, combat and trade "emerge" from individual agents following a few simple rules; resource/environment details not inspected.
- **Hypotheses/scope/limits:** agent-based social simulation on a grid; not a self-maintaining chemical organization; resource harvesting/trade is agent-level, not organizational closure.
- **Round-14 relevance:** prior example of resource-harvesting grid agents; limits novelty claims for "resource uptake from environment" only as a generic CA/grid mechanism, while not being an organizational-closure model.

---

## Topic 3 — Self-reproduction, heredity, variation, protocells

### R14-S21 — Szathmáry, The origin of replicators and reproducers
- **Citation/version:** E. Szathmáry, *The origin of replicators and reproducers*, Philosophical Transactions of the Royal Society B **361**(1474):1761–1776 (2006), DOI 10.1098/rstb.2006.1912; PMCID PMC1664675; PMID 17008217.
- **URL:** https://doi.org/10.1098/rstb.2006.1912
- **Read:** Abstract/metadata (PubMed abstract inspected; PMC web PDF returned a challenge HTML; Europe PMC `fullTextXML` returned HTTP 500).
- **Exact statements used (abstract):** "Infrabiological systems are built of two coupled autocatalytic systems, in contrast to minimal living systems that must comprise at least a metabolic subsystem, a hereditary subsystem and a boundary, serving respective functions"; lipid-world scenario discussed; experimentally produced chemical replicators grow parabolically due to product inhibition; chromatographized replicator model predicts selection for higher replication rate on surfaces; ribozyme error threshold; stochastic corrector model for genes in reproducing vesicles.
- **Hypotheses/scope/limits:** origin-of-life review/model; not CA; no theorem numbers.
- **Round-14 relevance:** strong prior for the minimal-living-system triad (metabolism, heredity, boundary) and reproduction/heredity/selection; directly constrains "reproduction with heritable variation" novelty and the separation of replication vs reproduction.

### R14-S22 — Szabó, Scheuring, Czárán, Szathmáry, In silico simulations reveal that replicators with limited dispersal evolve towards higher efficiency and fidelity
- **Citation/version:** P. Szabó, I. Scheuring, T. Czárán, E. Szathmáry, *In silico simulations reveal that replicators with limited dispersal evolve towards higher efficiency and fidelity*, Nature **420**(6913):340–343 (2002), DOI 10.1038/nature01187; PMID 12447445.
- **URL:** https://doi.org/10.1038/nature01187
- **Read:** Abstract/metadata (PubMed abstract inspected; full text closed).
- **Exact statements used (abstract):** "A cellular automaton simulation reveals that copying fidelity, replicase speed and template efficiency all increase with evolution, despite the presence of molecular parasites, essentially because of reciprocal altruism ('within-species mutualism') on the [prebiotic mineral] surface".
- **Hypotheses/scope/limits:** CA simulation of replicator dynamics on a surface; no organizational-closure/self-maintenance test, no repairing organization; abstract only.
- **Round-14 relevance:** prior for CA simulation of replicators with heredity/variation and selection (efficiency/fidelity evolution); constrains novelty of "reproduction with heritable variation in CA".

### R14-S23 — Mavelli, Ruiz-Mirazo, Stochastic simulations of minimal self-reproducing cellular systems
- **Citation/version:** F. Mavelli, K. Ruiz-Mirazo, *Stochastic simulations of minimal self-reproducing cellular systems*, Philosophical Transactions of the Royal Society B **362**(1486):1789–1802 (2007), DOI 10.1098/rstb.2007.2071; PMCID PMC2515193; PMID 17510021.
- **URL:** https://doi.org/10.1098/rstb.2007.2071
- **Read:** Abstract/metadata (PubMed abstract inspected; PMC web PDF returned a challenge HTML; Europe PMC `fullTextXML` returned HTTP 500; publisher PDF HTTP 403).
- **Exact statements used (abstract):** stochastic simulations of chemical reaction networks in dynamic cellular compartments; realistic assumptions including "thermodynamic equilibrium/non-equilibrium, variable volume-to-surface relationship, osmotic pressure, solute diffusion across the membrane due to concentration gradients, buffering effect"; platform designed to analyse how a single protometabolic cell "could maintain itself, grow or divide" and how a collection of cells could "evolve" through mutual interactions in a common environment.
- **Hypotheses/scope/limits:** stochastic simulation in compartments (not CA lattice); abstract only.
- **Round-14 relevance:** strong prior for self-maintaining/self-reproducing minimal cells with solute uptake/diffusion and population interaction; constrains resource uptake and reproduction novelty.

### R14-S24 — Babajanyan, Wolf, Khachatryan, Allahverdyan, Lopez-Garcia, Koonin, Coevolution of reproducers and replicators at the origin of life and the conditions for the origin of genomes
- **Citation/version:** S. G. Babajanyan, Y. I. Wolf, A. Khachatryan, A. Allahverdyan, P. Lopez-Garcia, E. V. Koonin, *Coevolution of reproducers and replicators at the origin of life and the conditions for the origin of genomes*, PNAS **120**(14):e2301522120 (2023), DOI 10.1073/pnas.2301522120; PMCID PMC10083607.
- **URL:** https://doi.org/10.1073/pnas.2301522120 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10083607/
- **Read:** Direct (Europe PMC fullTextXML, text extracted).
- **Exact statements used:**
  - Abstract: "There are two fundamentally distinct but inextricably linked types of biological evolutionary units, reproducers and replicators. Reproducers are cells and organelles that reproduce via various forms of division and maintain the physical continuity of compartments and their content. Replicators are genetic elements (GE), including genomes of cellular organisms and various autonomous elements, that both cooperate with reproducers and rely on the latter for replication."
  - Significance/scenario: cells evolved via symbiosis between protocells with protometabolic reaction networks that could divide and were subject to selection but lacked genomes, and primordial genetic elements; mathematical modeling identifies conditions under which GE-carrying protocells outcompete GE-less ones; replicators split into mutualists and parasites; requires coordination of GE birth-death with protocell division; random high-variance division advantageous early.
- **Hypotheses/scope/limits:** population-dynamical model of protocells/genetic elements; not CA; no spatial lattice.
- **Round-14 relevance:** strong prior separating reproduction of a compartment/organization (reproducer) from replication of a template (replicator); any Round-14 "reproduction with heritable variation" criterion must separate copying/replication from self-construction/division.

### R14-S25 — Ono, Ikegami, Selection of Catalysts through Cellular Reproduction
- **Citation/version:** N. Ono, T. Ikegami, *Selection of Catalysts through Cellular Reproduction*, arXiv:nlin/0209037v1 (19 Sep 2002, 8 pp.).
- **URL:** https://arxiv.org/abs/nlin/0209037
- **Read:** Direct (full 8-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: series of simulations show "a proto cell spontaneously emerges from a chemical soup by acquiring membrane structures"; in 2D space "the emergence of proto cells is followed by the reproduction of cells"; "Catalytic chemicals have different catalytic activity in generating membrane chemicals"; "cells with higher activity of membrane production evolve through cellular selection".
  - Introduction cites Gánti's three components: "(1) metabolic molecules, (2) self-replicating molecules that inherit genetic information and (3) a self-organizing membrane"; describes a Lattice-Gas-like model with discrete stochastic dynamics, autocatalytic and membrane particles, producing membrane particles from a resource; "self-replicating proto-cell emerges from random initial configuration".
- **Hypotheses/scope/limits:** lattice-gas-like particle simulation; not deterministic ECA; no exact organizational-closure theorem; abstract/intro/results read.
- **Round-14 relevance:** prior for emergent self-maintaining/self-reproducing proto-cells in a lattice-gas CA-like model with membrane production and resource consumption; limits novelty of "self-maintaining organization + reproduction" emergence from random configurations.

### R14-S26 — Jain, Reimers, Nichele, Self-Replicating Neural Cellular Automata: Quantifying Emergent Phenotypic and Genotypic Diversity in an Open-Ended Substrate
- **Citation/version:** S. Jain, F. S. Reimers, S. Nichele, *Self-Replicating Neural Cellular Automata: Quantifying Emergent Phenotypic and Genotypic Diversity in an Open-Ended Substrate*, Journal of Imaging **12**(10):496 (2026), DOI 10.3390/jimaging12100496; arXiv:2609.19902v1 (17 Sep 2026, 35 pp.).
- **URL:** https://arxiv.org/abs/2609.19902 ; https://doi.org/10.3390/jimaging12100496
- **Read:** Direct (full 35-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: every pixel of a two-channel CA grid carries a tiny neural network (agent) sensing its Moore neighborhood; "a cell persists only by self-replication: a living neighbor is cloned and its weights are mutated by a uniform perturbation, so that phenotype (cell state) is driven entirely by genotype (network weights)"; across "a five-fold sweep of 1680 small runs and 24 long (1000-generation, 200 × 200) runs", the substrate is "persistent and self-maintaining in 20 of the 24 long configurations" and shows a phenotype–genotype diversity trade-off; raising phenotypic diversity collapses genotypic diversity and vice versa.
  - Keywords: neural cellular automata, artificial life, emergent diversity, self-replication, open-endedness, lineage tracking.
- **Hypotheses/scope/limits:** neural CA (learned/parameterized substrate), not deterministic ECA rule panel; no exact closure theorem or finite certificate for organizational closure; preprint/arXiv + journal DOI verified via Crossref.
- **Round-14 relevance:** prior for CA self-replication with mutation (heritable variation) and self-maintenance persistence counts in CA; directly constrains claims of "reproduction with heritable variation" and "self-maintaining" novelty in CA, while differing in substrate (neural CA vs ECA rule).

### R14-S27 — Shirt-Ediss, Ferrero-Fernández, De Martino, Bich, Moreno, Ruiz-Mirazo, Modelling the prebiotic origins of regulation and agency in evolving protocell ecologies
- **Citation/version:** B. Shirt-Ediss, A. Ferrero-Fernández, D. De Martino, L. Bich, A. Moreno, K. Ruiz-Mirazo, *Modelling the prebiotic origins of regulation and agency in evolving protocell ecologies*, Philosophical Transactions of the Royal Society B **380**(1936):20240287 (2025), DOI 10.1098/rstb.2024.0287; bioRxiv 2024.11.20.624505; PMCID PMC12489503.
- **URL:** https://doi.org/10.1098/rstb.2024.0287 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC12489503/
- **Read:** Direct (Europe PMC fullTextXML, 70 KB text extracted).
- **Exact statements used:**
  - Abstract: "How and why did natural systems develop the first mechanisms of regulation? How could they turn into adaptive agents ...? A novel simulation platform, Araudia, ... in a prebiotic scenario where metabolically diverse protocells are allowed to modify their dynamic behaviour in response to changes in their boundary conditions (e.g. nutrient concentrations in the medium) and/or in the activity of other protocells, including cross-feeding relationships. ... we extend 'consumer–resource models' to a stochastic evolutionary framework in which novelty appears bottom-up ... and a short-term memory may also come forth".
  - Keywords: prebiotic systems evolution, minimal metabolism, ecopoiesis, regulation, adaptive agency, consumer-resource models (CRMs).
  - Text: protocells run in a "well stirred constant-volume chemostat with varying nutrient inputs"; each protocell has metabolism and "import-processing enzyme" for nutrients; "Protocell populations also excrete chemicals as metabolic by-products, which enables cross-feeding"; platform built as elaboration of microbial consumer–resource models; goal to explore emergence/evolutionary development of "minimal autonomous agency".
- **Hypotheses/scope/limits:** stochastic consumer–resource/chemostat ODE-like simulation; not spatial CA; "agency" is operationalized as regulation/adaptive response; no exact CA closure theorem.
- **Round-14 relevance:** very strong prior for environmental resource uptake (nutrient imports), cross-feeding/exchange, regulation, adaptive agency and protocell ecology; Round-14 "resource recruitment" and "cybernetic agency" tests must explicitly differ (e.g., exact ECA rule-derived finite certificates), not merely rename CRMs/regulation.

---

## Topic 4 — Homeostasis, robustness, damage response, repair/self-healing (CA and CA-hardware)

### R14-S28 — Ashby, Principles of the Self-Organizing Dynamic System
- **Citation/version:** W. R. Ashby, *Principles of the Self-Organizing Dynamic System*, The Journal of General Psychology **37**(2):125–128 (1947), DOI 10.1080/00221309.1947.9918144; PMID 20270223.
- **URL:** https://doi.org/10.1080/00221309.1947.9918144
- **Read:** Abstract/metadata (Crossref/OpenAlex/PubMed record; PubMed has bibliographic record only; full text closed).
- **Exact statements used:** title/venue/pages only. The self-organizing/homeostat/ultrastability vocabulary is inspected directly in Ashby 1956 (`R14-S29`).
- **Hypotheses/scope/limits:** 4-page early cybernetics note; not inspected.
- **Round-14 relevance:** canonical source (title alone) for "self-organizing dynamic system"; constrains novelty of self-organization terminology. Full text reading gap.

### R14-S29 — Ashby, An Introduction to Cybernetics
- **Citation/version:** W. R. Ashby, *An Introduction to Cybernetics*, Chapman & Hall, London / John Wiley & Sons, New York (1956); Biodiversity Heritage Library bibliographic DOI 10.5962/bhl.title.5851; full-text PDF at `ashby.info`.
- **URL:** https://ashby.info/Ashby-Introduction-to-Cybernetics.pdf ; https://doi.org/10.5962/bhl.title.5851
- **Read:** Direct (full 156-page PDF, text extracted; `philpapers.org` copy returned HTTP 403; Biodiversity Heritage Library `itempdf/26977` returned HTTP 403; the `ashby.info` PDF fetched HTTP 200).
- **Exact statements used:**
  - Ch. 10 ("Regulation in biological systems"): survival/stability formulation; "The states M1, …, Mk, that correspond to the living organism are then those states in which certain essential variables are kept within assigned ('physiological') limits." Diagram `D → F → E` with `E` essential variables, `D` disturbance/dangers, `F` interpolated regulator (shell, brain, etc.).
  - §10/6 "Regulation blocks the flow of variety": permissible set `η ⊂ E`; §11/7 **Law of Requisite Variety**: with logarithmic varieties `V_O ≥ V_D − V_R`; "only variety in R can force down the variety due to D; variety can destroy variety."
  - Ch. 5 (§5/14) "The homeostat": part `A` (four-variable system with needles) coupled to part `B` with relay + four stepping-switches (`2 × 25^4 = 781250` states); B vetoes all equilibria of A except those with needles centred; whole system runs to equilibrium.
  - Ch. 12/22 illustrates "ultrastable" systems via a game analogy in which each player's parameters behave as step-functions that change value when dissatisfied with the payoff.
- **Hypotheses/scope/limits:** general cybernetics/regulation formalism; not CA; homeostasis here is regulation of essential variables, not a spacetime repair experiment.
- **Round-14 relevance:** foundational prior for essential variables, homeostasis/regulation, stability/survival, homeostat, ultrastability, requisite variety; any Round-14 "cybernetic closure criterion" or "homeostasis" test must be positioned against these exact notions.

### R14-S30 — Gács, Reliable Cellular Automata with Self-Organization
- **Citation/version:** P. Gács, *Reliable Cellular Automata with Self-Organization*, Journal of Statistical Physics **103**(1–2):45–267 (2001), DOI 10.1023/a:1004823720305; arXiv:math/0003117v2 (25 Jan 2024 printing, 231 pp.; original 2000).
- **URL:** https://arxiv.org/abs/math/0003117 ; https://doi.org/10.1023/a:1004823720305
- **Read:** Direct (full 231-page arXiv PDF, text extracted; abstract, Contents, §2.5, §3.1–3.2, remarks read).
- **Exact statements used:**
  - Abstract: "The cells of [a second] automaton are also organized in blocks, simulating even more reliably a third automaton, etc. Since all this (a possibly infinite hierarchy) is organized in 'software', it must be under repair all the time from damage caused by errors. A large part of the problem is essentially self-stabilization recovering from a mess of arbitrary size and content. The present paper constructs an asynchronous one-dimensional fault-tolerant cellular automaton, with the further feature of 'self-organization'. The latter means that unless a large amount of input information must be given, the initial configuration can be chosen homogeneous."
  - **Definition 2.19** (random perturbation / `ε`-perturbation of a deterministic system): trajectory distributions bounded by `μ(⋂_{j=1}^k {η(x_{i_j},t) ≠ Tr(η,x_{i_j},t-1)} | A_{t-1}) ≤ ε^k`; presented as an adversarial perturbation model. **Def. 2.20** continuous-time version.
  - **Definition 3.1** (remembering a field) and "self-organizing way": initial configurations `ξ_s` can be made homogeneous.
  - **Theorem 3.1**: for any constant `c1 > 1` there is a 1D probabilistic transition matrix that remembers a field in a self-organizing way; `f(t) = t^{-c1}`; finite size `N`: forgetting probability bounded by `ε^{h_0(N,c2)}`, `h_0(N,c) = c(log N)^{1/2}` (Eq. 3.2). **Theorem 3.2** continuous-time version; **Theorem 3.3** remembering a long string; **Theorem 3.4** reliable computation in dim 1 with slowdown factor `h_1(t,c) = c(log t)^{1/2} log log t` (Eq. 3.4).
  - **Remark 3.7**: initialization via `Init` avoids an infinite hierarchy in the initial configuration, "leaving this to self-organization".
- **Hypotheses/scope/limits:** probabilistic/asynchronous 1D and 2D CA, infinite space (finite-space relaxation time grows almost exponentially in size); this is fault-tolerance/error-correction under a declared ε-perturbation model; no biological organization, no reproduction, no ECA panel.
- **Round-14 relevance:** strongest prior for *damage repair, self-stabilization from arbitrary-size damage, hierarchical self-organization and fault tolerance in CA*; any Round-14 perturbation/repair criterion must state how it differs (e.g., deterministic ECA + finite exact caps + declared organizational closure rather than probabilistic error correction), and must not claim "repair/self-stabilization/self-organization in CA" as new.

### R14-S31 — Gershenson, Fernández, Complexity and Information: Measuring Emergence, Self-organization, and Homeostasis at Multiple Scales
- **Citation/version:** C. Gershenson, N. Fernández, *Complexity and Information: Measuring Emergence, Self-organization, and Homeostasis at Multiple Scales*, arXiv:1205.2026v2 (10 Aug 2012, 42 pp.; also published in *Complexity*/*Advances in Complex Systems* — version inspected is arXiv v2, 27 Nov 2024 printing).
- **URL:** https://arxiv.org/abs/1205.2026
- **Read:** Direct (full 42-page arXiv PDF, text extracted; abstract, §§2–3, experiments/discussion read).
- **Exact statements used:**
  - Abstract: information-theoretic measures of complexity, emergence, self-organization and homeostasis; "In a simplified version of the measures ... emergence becomes the opposite of self-organization, while complexity represents their balance. Homeostasis can be seen as a measure of the stability of the system." Experiments on random Boolean networks and elementary cellular automata at multiple scales.
  - Definitions: emergence `E = I_out/I_in` (Eq. 2; simplified `E = I_out` when `I_in = 1`, Eq. 3); self-organization `S = I_in - I_out` (Eq. 4; simplified `S = 1 - I_out = 1 - E` when `I_in = 1`, Eq. 5); complexity `C = E·S` (Eq. 6) and simplified `C = a·I_out(1-I_out)` (Eq. 7); normalized Hamming distance `d(A,B)` (Eq. 8); homeostasis `H = 1 - d(I_in,I_out)` (Eq. 9).
  - Multi-scale measures: group `b` bits into base `2^b`, normalized `I_b = I/b` (Eq. 10); ECA experiments include rules 0, 1, 110, 30; notes Rule 110 class IV yields complex dynamics; class I rules tend to steady state (maximum self-organization); chaotic rules minimal self-organization; discussion relates high `H` to stability/Lyapunov exponents.
- **Hypotheses/scope/limits:** finite observed strings/RBN/ECA; measures are relative to declared scale/observation and are not closure/organizational-maintenance criteria; no spatial repair experiment, no exact certificate.
- **Round-14 relevance:** prior for information-theoretic homeostasis/self-organization/emergence measures on ECA; directly constrains any Round-14 scalar "homeostasis" or "self-organization" metric as an independent predictor (risk of being algebraically determined by entropy/Hamming baseline).

### R14-S32 — Bagnoli, Rechtman, Ruffo, Damage spreading and Lyapunov exponents in cellular automata
- **Citation/version:** F. Bagnoli, R. Rechtman, S. Ruffo, *Damage spreading and Lyapunov exponents in cellular automata*, Physics Letters A **172**(1–2):34–38 (1992), DOI 10.1016/0375-9601(92)90185-o; arXiv:cond-mat/9811159v1 (11 Nov 1998, 8 pp.; "appeared (with modifications)" in Phys. Lett. A 172 34 (1992)).
- **URL:** https://arxiv.org/abs/cond-mat/9811159 ; https://doi.org/10.1016/0375-9601(92)90185-O
- **Read:** Direct (full 8-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: "Using the concept of the Boolean derivative we study damage spreading for one dimensional elementary cellular automata and define their maximal Lyapunov exponent. A random matrix approximation describes quite well the behavior of 'chaotic' rules and predicts a directed percolation-type phase transition. After the introduction of a small noise elementary cellular automata reveal the same type of transition."
  - Introduction: damage spreading = distance between two configurations under the same dynamics; positive MLE and chaos; "The MLE is roughly defined as the rate of the exponential divergence of the distance between two initially close trajectories"; Boolean derivative/Jacobian; ECA classes reported: constant `F'` rules (0, 15, 60, 90, 150, 204; `λ = log 3µ` with `µ = 0, 1/3, 2/3, 1`), homogeneous-mapping class 1 rules (8, 32, 40, 136; `λ = -∞`, `µ = 0`), chaotic class 3 rules with nonconstant `F'` (18, 22, 30, 41, 45, 106, 110, 122, 126, 146; `µ > p_c`, `λ > 0`, damage spreads), and class 1/2 examples with noise (λ = -∞ list: 0, 8, 32, 40, 128, 136, 160, 168 and 1, 3, 5, 7, 11, 13, 14, 19, 23, 43, 50, 72, 77, 104, 142, 178, 200, 232); computations on `L=256,512`, `5000 ≤ T ≤ 15000`.
  - Conclusion: positive Lyapunov exponent; introduction of small noise produces collapse to `λ = 0` and directed percolation phase transition.
- **Hypotheses/scope/limits:** ECA damage spreading/statistical mechanics; *not* self-maintenance or restoration of a designated organization, and damage is generic perturbation rather than targeted single-cell damage repair.
- **Round-14 relevance:** canonical prior for damage spreading in ECA; Round-14 "single-cell/region damage, autonomous restoration vs decay" must distinguish repair of a declared organization from generic damage spreading/chaos measures (Lyapunov exponent/Hamming distance).

### R14-S33 — Martin, Damage spreading and μ-sensitivity on cellular automata
- **Citation/version:** B. Martin, *Damage spreading and μ-sensitivity on cellular automata*, Ergodic Theory and Dynamical Systems **27**(2):545–565 (2007), DOI 10.1017/S0143385706000782.
- **URL:** https://doi.org/10.1017/S0143385706000782
- **Read:** Abstract/metadata (OpenAlex abstract inspected; full text closed).
- **Exact statements used (abstract):** "We show relations between new notions on cellular automata based on probabilistic dynamics: almost everywhere sensitivity to initial conditions for Besicovitch pseudo-distance, damage spreading (which measures the information (or damage) propagation), and the destruction of the initial configuration information. Through natural examples, we illustrate the relations between these formal definitions."
- **Hypotheses/scope/limits:** probabilistic/measure-theoretic CA; abstract only; no organizational closure.
- **Round-14 relevance:** prior formal relations between damage spreading and sensitivity; reinforces that damage-spreading vocabulary is established and must not be conflated with organizational repair.

### R14-S34 — Mange, Sipper, Stauffer, Tempesti, Toward self-repairing and self-replicating hardware: the Embryonics approach
- **Citation/version:** D. Mange, M. Sipper, A. Stauffer, G. Tempesti, *Toward self-repairing and self-replicating hardware: the Embryonics approach*, Proceedings of the Second NASA/DoD Workshop on Evolvable Hardware, pp. 205–214 (2000), DOI 10.1109/EH.2000.869358.
- **URL:** https://doi.org/10.1109/EH.2000.869358
- **Read:** Abstract/metadata (OpenAlex abstract inspected; full text closed).
- **Exact statements used (abstract):** Embryonics (embryonic electronics) aims at "highly robust integrated circuits, endowed with properties usually associated with the living world: self-repair (cicatrization) and self-replication"; four hierarchical levels: molecule (multiplexer-based element), cell (processor + memory), organism (application-specific multiprocessor system), and organism replication; the conclusion lists challenges including implementing von Neumann's original specifications and realizing robust integrated circuits.
- **Hypotheses/scope/limits:** bio-inspired hardware/cellular architecture, not ECA rule space; abstract only.
- **Round-14 relevance:** prior for self-repair and self-replication in cellular hardware with hierarchy; constrains "cellular self-repair/repair by redundancy" novelty claims.

### R14-S35 — Huw Jones, McWilliam, Purvis, Design of Self-Assembling, Self-Repairing 3D Irregular Cellular Automata
- **Citation/version:** D. Huw Jones, R. McWilliam, A. Purvis, *Design of Self-Assembling, Self-Repairing 3D Irregular Cellular Automata*, in *Cellular Automata — Innovative Modelling for Science and Engineering*, InTech (2011), DOI 10.5772/16184.
- **URL:** https://www.intechopen.com/citation-pdf-url/15021 ; https://doi.org/10.5772/16184
- **Read:** Direct (full 24-page open-access PDF, text extracted).
- **Exact statements used:**
  - Introduction: aims to apply morphogenesis/self-assembly strategies to self-assembling robotics; "we introduce our cellular automata model for morphogenesis and determine the necessary conditions for its robust self-assembly and self-assembly to a pre-defined shape. Finally we demonstrate it co-ordinating the self-assembly of a 55,000 cell virtual robot."
  - Discusses biological self-repair examples (liver, salamander, ascidian); Turing reaction-diffusion morphogenesis; existing self-assembling techniques; CA model convergence criteria; "replacement of damaged" cells; self-assembly from an origin cell; 55,000-cell virtual robot assembly took 30 seconds on a 3.2 GHz Intel Xeon.
- **Hypotheses/scope/limits:** 3D irregular CA for robotics/morphogenesis; designed shape, not ECA organization/closure; no reproduction with heritable variation, no exact closure theorem.
- **Round-14 relevance:** prior for self-assembling/self-repairing CA in an engineering setting; constrains "CA repair/self-assembly" novelty but differs from rule-space ECA organization.

### R14-S36 — Suzuki, Ikegami, Adaptability and Homeostasis in the Game of Life interacting with the evolved Cellular Automata
- **Citation/version:** K. Suzuki, T. Ikegami, *Adaptability and Homeostasis in the Game of Life interacting with the evolved Cellular Automata*, International Journal of Natural Computing Research **1**(3) (2010), DOI 10.4018/jncr.2010070103; arXiv:2405.05797v1 (9 May 2024 upload, 24 pp.; text inspected is the arXiv version).
- **URL:** https://arxiv.org/abs/2405.05797 ; https://doi.org/10.4018/jncr.2010070103
- **Read:** Direct (full 24-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: "we study the emergence of homeostasis in a two-layer system of the Game of Life, in which the Game of Life in the first layer couples with another system of cellular automata in the second layer. Homeostasis is defined here as a space-time dynamic that regulates the number of cells in state-1 in the Game of Life layer. A genetic algorithm is used to evolve the rules of the second layer to control the pattern of the Game of Life. We discovered that there are two antagonistic attractors that control the numbers of cells in state-1 in the first layer. The homeostasis sustained by these attractors are compared with the homeostatic dynamics observed in Daisy World."
  - Text: discusses Cannon/Wiener homeostasis; self-organization aspect of homeostasis; a "Genome layer" inspired by Taylor's work; goal to see how homeostasis emerges in an unstable world; evolves CA sets for stabilization/memorization.
- **Hypotheses/scope/limits:** 2-layer GoL + evolved CA; homeostasis is a population/cell-count regulation metric; no organizational closure/repair/reproduction certificate; GA search not exact.
- **Round-14 relevance:** prior for homeostasis (regulated cell-count dynamic) in CA via evolved rules; constrains any Round-14 "homeostasis/adaptive regulation" novelty, and provides a baseline scalar (cell count) that must not be duplicated decoratively.

### R14-S37 — Grasso, Bongard, Selection for short-term empowerment accelerates the evolution of homeostatic neural cellular automata
- **Citation/version:** C. Grasso, J. Bongard, *Selection for short-term empowerment accelerates the evolution of homeostatic neural cellular automata*, Proceedings of GECCO 2023, DOI 10.1145/3583131.3590469; arXiv:2305.15220v2 (24 May 2023, 9 pp.).
- **URL:** https://arxiv.org/abs/2305.15220 ; https://doi.org/10.1145/3583131.3590469
- **Read:** Direct (full 9-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: empowerment = "domain independent, information-theoretic metric"; previously used as fitness for NCAs capable of homeostasis; empowerment defined as "maximum time-lagged mutual information between agents' actions and future sensations" extended to a distributed sensorimotor NCA; shorter time delays improve discovery of homeostatic NCAs over selection for homeostasis only; short-term empowered NCA "are more stable and are capable of generalizing better to unseen homeostatic challenges".
- **Hypotheses/scope/limits:** neural CA + evolutionary search; not deterministic ECA; no exact closure theorem.
- **Round-14 relevance:** prior for homeostatic NCA and information-theoretic agency/empowerment objective; constrains "sensorimotor agency" and "homeostasis" discovery novelty in CA.

### R14-S38 — Masumori, Sato, Ikegami, Structured Fluctuations and the Information Dynamics of Self-Maintenance in Growing Neural Cellular Automata
- **Citation/version:** A. Masumori, H. Sato, T. Ikegami, *Structured Fluctuations and the Information Dynamics of Self-Maintenance in Growing Neural Cellular Automata*, Entropy **28**(8):893 (2026), DOI 10.3390/e28080893; arXiv:2607.12403v1 (14 Jul 2026, 31 pp.).
- **URL:** https://arxiv.org/abs/2607.12403 ; https://doi.org/10.3390/e28080893
- **Read:** Direct (full 31-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: "Growing Neural Cellular Automata (GNCA) are capable of robust self-maintenance and self-repair, yet the internal dynamical mechanisms that support these capabilities remain poorly understood"; analyses internal fluctuations via update-rate sweeps, spatial correlations, dimensionality reduction, "localized damage experiments, transfer entropy vector field estimation, and partial information decomposition"; internal fluctuations are spatially structured, coupled to an attracting collective state, and contribute to damage recovery; damage induces a global latent-state deviation followed by gradual re-convergence; "corrective inward flow near the damage site coexists with outward perturbation propagation at greater distances"; suppressing distributed small-magnitude updates outside a permissive radius impairs recovery.
  - Text: GNCA trained with "periodic damage" by applying random circular masks; regeneration after localized damage within approximately 50 steps; Figures/training details (10,000 epochs, Adam, lr 2e-3).
- **Hypotheses/scope/limits:** trained neural CA (continuous/learned); perturbation experiments are empirical; no exact deterministic ECA closure certificate; arXiv + Entropy DOI verified.
- **Round-14 relevance:** strong recent prior for self-maintenance/self-repair/perturbation-damage recovery in CA (neural); Round-14 exact single-cell/region perturbation tests in ECA must be distinguished by deterministic exactness/caps and closure-kind separation, not by "damage recovery in CA" as a concept.

### R14-S39 — Catrina, Plajer, Băicoianu, Texture Regenerating and Grafting Using Genome-Driven Neural Cellular Automata
- **Citation/version:** M.-M. Catrina, I. C. Plajer, A. Băicoianu, *Texture Regenerating and Grafting Using Genome-Driven Neural Cellular Automata*, arXiv:2605.13630v1 (13 May 2026, 7 pp.; preprint; no journal DOI located).
- **URL:** https://arxiv.org/abs/2605.13630
- **Read:** Direct (full 7-page arXiv PDF, text extracted).
- **Exact statements used:** Abstract: introduces a training methodology enabling "robust self-regeneration of textures in damaged regions"; "This inherent healing mechanism ... extends beyond traditional computer graphics applications, highlighting the fundamental self-organizing properties of NCAs"; grafting technique combines distinct textures via initialization of the NCA's genome channels; "dynamic texture composition and self-repair in autonomous systems".
- **Hypotheses/scope/limits:** neural CA for texture synthesis/regeneration; preprint; no deterministic rule/closure certificate.
- **Round-14 relevance:** prior for damage-triggered regeneration in genome-driven NCA; reinforces that "self-repair/regeneration in CA" is already an active applied literature.

### R14-S40 — Weston, Lee, Cellular Automata Based Binary Arithmetic for use on Self Repairing, Fault Tolerant Hardware
- **Citation/version:** J. Weston, P. Lee, *Cellular Automata Based Binary Arithmetic for use on Self Repairing, Fault Tolerant Hardware*, Second NASA/ESA Conference on Adaptive Hardware and Systems (AHS 2007), pp. 732–739, DOI 10.1109/AHS.2007.38.
- **URL:** https://doi.org/10.1109/AHS.2007.38
- **Read:** Abstract/metadata (OpenAlex abstract inspected; Kent repository record; full text not fetched).
- **Exact statements used (abstract):** a CA-based multiplier following a CA-based binary-tree adder; model to be transferred onto cellular hardware; "fault tolerance in hardware ... of significance" for nano-computing/evolvable hardware.
- **Hypotheses/scope/limits:** CA arithmetic/fault-tolerant hardware; abstract only.
- **Round-14 relevance:** prior for CA-based fault-tolerant hardware; minor but confirms "self-repair/fault tolerance in CA hardware" is established.

---

## Topic 5 — Cybernetics and relational biology (von Foerster, Pask, Beer, Rosen)

### R14-S41 — von Foerster, On Self-Organizing Systems and Their Environments
- **Citation/version:** H. von Foerster, *On Self-Organizing Systems and Their Environments*, in M. C. Yovits, S. Cameron (eds.), *Self-Organizing Systems*, Pergamon, London (1960), pp. 31–50; reprinted as ch. 1 of *Understanding Understanding: Essays on Cybernetics and Cognition*, Springer (2003), pp. 1–19, DOI 10.1007/0-387-21722-3_1.
- **URL:** https://doi.org/10.1007/0-387-21722-3_1
- **Read:** Abstract/metadata (Crossref/OpenAlex metadata; Springer chapter page returned a challenge HTML; original 1960 proceedings identified via OpenLibrary OL11810758W). **Full text not inspected.**
- **Exact statements used:** title/venue/pages only; no exact quote attributed. (Related reprint context: `R13-S49` von Foerster 2003 second-order cybernetics chapter is also metadata-only.)
- **Hypotheses/scope/limits:** classical cybernetics; not inspected this round.
- **Round-14 relevance:** canonical prior for the very phrase "self-organizing systems and their environments" (organization–environment coupling); reading gap.

### R14-S42 — Pask, An Approach to Cybernetics
- **Citation/version:** G. Pask, *An Approach to Cybernetics*, Hutchinson, London (1961); OpenLibrary work OL5653831W/OL18505613W.
- **URL:** https://openlibrary.org/works/OL5653831W
- **Read:** Abstract/metadata (OpenLibrary metadata only; no full text; no Crossref DOI).
- **Exact statements used:** title/author/year only.
- **Hypotheses/scope/limits:** early cybernetics monograph; not inspected.
- **Round-14 relevance:** named prior for cybernetics (Pask); no exact statements used. Reading gap.

### R14-S43 — Pask, von Foerster, A predictive model for self-organizing systems
- **Citation/version:** G. Pask, H. von Foerster, *A predictive model for self-organizing systems* (1960), cited in the literature as appearing in the proceedings of the 1959 Interdisciplinary Conference on Self-Organizing Systems (Chicago), published as M. C. Yovits, S. Cameron (eds.), *Self-Organizing Systems*, Pergamon (1960); OpenLibrary work OL11810758W for the proceedings.
- **URL:** no verified direct URL for the paper itself; proceedings metadata https://openlibrary.org/works/OL11810758W
- **Read:** Reported (bibliographic pointer only; the paper/volume could not be located/fetched in this session; the title is commonly cited in cybernetics literature). No exact statement attributed.
- **Hypotheses/scope/limits:** bibliographic record unverified beyond secondary citations; do not cite for exact definitions/theorems.
- **Round-14 relevance:** records the Pask–von Foerster self-organizing-systems prior as unverified; flags an open verification action rather than serving as evidence.

### R14-S44 — Beer, Brain of the Firm / The Heart of Enterprise / Diagnosing the System for Organizations (VSM series)
- **Citation/version:** S. Beer, *Brain of the Firm*, Allen Lane/Penguin, London (1972); *The Heart of Enterprise*, Wiley, Chichester (1979); *Diagnosing the System for Organizations*, Wiley, Chichester (1985); OpenLibrary works OL3054939W, OL3054931W, OL3054930W. (Companion CA paper: R. D. Beer 2014, *The Cognitive Domain of a Glider in the Game of Life*, Artificial Life 20(2):183–206, DOI 10.1162/ARTL_a_00125 = reused `R9-S54`, abstract/metadata.)
- **URL:** https://openlibrary.org/works/OL3054939W ; https://openlibrary.org/works/OL3054931W ; https://openlibrary.org/works/OL3054930W
- **Read:** Abstract/metadata (OpenLibrary metadata only for the VSM books; no full text; Beer 2014 is reused from `R9-S54` at abstract/metadata level).
- **Exact statements used:** titles/venues/years only for the VSM books; from `R9-S54`: applies Maturana–Varela biology of cognition/autopoiesis to a Game-of-Life glider, partitions perturbations into destructive/nondestructive, maps cognitive domain/structural coupling.
- **Hypotheses/scope/limits:** management cybernetics (Viable System Model) monographs; Beer 2014 is a qualitative CA analysis; neither inspected as full text this round.
- **Round-14 relevance:** prior for cybernetic organization/viability and (via R9-S54) autopoietic reading of a CA glider; constrains "cybernetic criteria for CA organization" novelty as terminology/concept, while exact finite criteria may remain open.

### R14-S45 — Rosen, A relational theory of biological systems (1958) and Life Itself (1991)
- **Citation/version:** R. Rosen, *A relational theory of biological systems*, The Bulletin of Mathematical Biophysics **20**(3):245–260 (1958), DOI 10.1007/BF02478302; R. Rosen, *Life Itself: A Comprehensive Inquiry into the Nature, Origin, and Fabrication of Life*, Columbia University Press (1991), OpenLibrary OL7941375W/OL4614816W.
- **URL:** https://doi.org/10.1007/BF02478302 ; https://openlibrary.org/works/OL7941375W
- **Read:** Abstract/metadata (Crossref/OpenAlex metadata for the 1958 paper; full text closed; OpenLibrary metadata for the 1991 book; full text not fetched). The `(M,R)` program and "closure to efficient causation" are described in `R14-S13` (Direct), `R14-S46` (Direct abstract via PubMed), `R14-S47` and `R14-S48`.
- **Exact statements used:** bibliographic metadata only; no exact definition/theorem attributed to Rosen's own texts this round.
- **Hypotheses/scope/limits:** relational biology; not inspected directly.
- **Round-14 relevance:** canonical prior for metabolism–repair `(M,R)` systems and closure to efficient causation; any Round-14 organizational-closure theorem must engage this (via `R14-S46`/`R14-S47`/`R14-S13` until full text is read).

### R14-S46 — Letelier, Soto-Andrade, Guíñez Abarzúa, Cornish-Bowden, Luz Cárdenas, Organizational invariance and metabolic closure: analysis in terms of (M,R) systems
- **Citation/version:** J.-C. Letelier, J. Soto-Andrade, F. Guíñez Abarzúa, A. Cornish-Bowden, M. Luz Cárdenas, *Organizational invariance and metabolic closure: analysis in terms of (M,R) systems*, Journal of Theoretical Biology **238**(4):949–961 (2006), DOI 10.1016/j.jtbi.2005.07.007; PMID 16122760.
- **URL:** https://doi.org/10.1016/j.jtbi.2005.07.007
- **Read:** Abstract/metadata (PubMed abstract inspected; full text closed; uchile repository PDF returned an Anubis anti-bot challenge).
- **Exact statements used (abstract):** analyses Rosen's `(M,R)` systems; "we clarify the algebraic formulation of (M,R) systems in terms of mappings and sets of mappings, which is grounded in the metaphor of metabolism as a mathematical mapping. We define Rosen's central result as the mathematical expression in which metabolism appears as a mapping f that is the solution to a fixed-point functional equation. Crucially, our analysis reveals the nature of the mapping, and shows that to have a solution the set of admissible functions representing a metabolism must be drastically smaller than Rosen's own analysis suggested that it needed to be. For the first time, we provide a mathematical example of an (M,R) system with organizational invariance, and we analyse a minimal (three-step) autocatalytic set in the context of (M,R) systems. ... we show how one might generate self-referential objects f with f(f)=f".
- **Hypotheses/scope/limits:** formal/algebraic analysis of Rosen; no CA; abstract only.
- **Round-14 relevance:** strong prior that organizational invariance/metabolic closure is captured by a fixed-point functional equation and is linked to a minimal three-step autocatalytic set; directly constrains Round-14 fixed-point closure/self-maintenance theorems (cf. Dittrich & Speroni Theorem 1, Loutchko Theorem 4.8).

### R14-S47 — Cárdenas, Letelier, Gutierrez, Cornish-Bowden, Soto-Andrade, Closure to efficient causation, computability and artificial life
- **Citation/version:** M. L. Cárdenas, J.-C. Letelier, C. Gutierrez, A. Cornish-Bowden, J. Soto-Andrade, *Closure to efficient causation, computability and artificial life*, Journal of Theoretical Biology **263**(1):79–92 (2010), DOI 10.1016/j.jtbi.2009.11.010; PMID 19962389 (erratum J Theor Biol 274(1):186, 2011).
- **URL:** https://doi.org/10.1016/j.jtbi.2009.11.010
- **Read:** Abstract/metadata (PubMed abstract inspected; full text closed; HAL PDF returned an Anubis challenge).
- **Exact statements used (abstract):** "The major insight in Robert Rosen's view of a living organism as an (M,R)-system was the realization that an organism must be 'closed to efficient causation,' which means that the catalysts needed for its operation must be generated internally"; examines mathematical arguments and clarifies conditions for closure; notes Rosen's corollary that an organism is not a mechanism and cannot have simulable models.
- **Hypotheses/scope/limits:** relational biology/mathematical critique; abstract only; no CA.
- **Round-14 relevance:** prior for closure to efficient causation (catalysts produced internally) as a distinct closure notion from mass closure; any Round-14 "organizational closure" criterion must state its relation to this and whether the CA instance is a mechanism.

### R14-S48 — Cornish-Bowden, Cárdenas, Letelier, Soto-Andrade, Beyond reductionism: Metabolic circularity as a guiding vision for a real biology of systems
- **Citation/version:** A. Cornish-Bowden, M. L. Cárdenas, J.-C. Letelier, J. Soto-Andrade, *Beyond reductionism: Metabolic circularity as a guiding vision for a real biology of systems*, Proteomics **7**(6):839–845 (2007), DOI 10.1002/pmic.200600431; PMID 17370262.
- **URL:** https://doi.org/10.1002/pmic.200600431
- **Read:** Abstract/metadata (OpenAlex abstract inspected; full text closed).
- **Exact statements used (abstract):** argues the missing idea in molecular biology is "metabolic circularity, most evident from the obvious but commonly ignored fact that proteins are not given from outside but are products of metabolism, and thus metabolites"; notes the conventional proteome/metabolome distinction is conceptually artificial in this light; discusses Rosen's metabolism-replacement systems.
- **Hypotheses/scope/limits:** conceptual review; no CA.
- **Round-14 relevance:** prior for metabolic circularity/autocatalytic closure of catalysts; complements `R14-S46`/`R14-S47`.

---

## Topic 6 — CA individuals, emergence, agency, intrinsic/gauge identifiability

### R14-S49 — Krakauer, Bertschinger, Olbrich, Flack, Ay, The information theory of individuality
- **Citation/version:** D. Krakauer, N. Bertschinger, E. Olbrich, J. C. Flack, N. Ay, *The information theory of individuality*, Theory in Biosciences **139**(2):209–223 (2020), DOI 10.1007/s12064-020-00313-7; PMCID PMC7244620; arXiv:1412.2447v1 (8 Dec 2014, 17 pp.).
- **URL:** https://arxiv.org/abs/1412.2447 ; https://doi.org/10.1007/s12064-020-00313-7
- **Read:** Direct (full 17-page arXiv PDF, text extracted; Europe PMC XML also available; OpenAlex reports Springer OA and PMC copies).
- **Exact statements used:**
  - Abstract: "we propose that individuals are aggregates that preserve a measure of temporal integrity, i.e., 'propagate' information from their past into their futures. We formalize this idea using information theory and graphical models. This mathematical formulation yields three principled and distinct forms of individuality—an organismal, a colonial, and a driven form"; extends individuals to "adaptive aggregations in systems that are multi-scale, highly distributed, and do not necessarily have physical boundaries such as cell walls".
  - Formal setup: system/environment partition `(S_n, E_n)`; measures `I(S_n,E_n; S_{n+1})`; decomposition `I(S_{n+1};S_n)+I(S_{n+1};E_n|S_n)` (genomic determination; autonomy `A^* = I(S_{n+1};S_n)`; non-closure `nC = I(S_{n+1};E_n|S_n)`; informational closure when `nC → 0`); alternative `A` (environmental determination); relation `A^* + nC = A + I(S_{n+1};E_n)`; non-trivial informational closure `A^* - A = NTIC`.
  - "Informational closure implies sufficiency": `nC = I(S_{n+1};E_n|S_n) = 0 ⇒ I(S_{n+1}; S_{n-1}|S_n) = 0`; longer histories generalize `A_k`, `A^*`, `nC`.
  - Algorithmic identification of individual boundaries: expand candidate system set by `ΔS`, compute `nC`, `nC'`, and autonomy; if expanding does not increase autonomy / decrease non-closure, environmental variables were needlessly incorporated.
- **Hypotheses/scope/limits:** discrete stochastic dynamical systems/Markovian decompositions; measures depend on chosen system/environment partition, coarse-graining, time lag and observation; three "forms" are qualitative labels; not a CA-specific closure theorem; no exact finite ECA certificates.
- **Round-14 relevance:** strongest prior for *information-theoretic intrinsic/explicit individual boundary identification*, informational closure and sufficiency; any Round-14 "intrinsic identifiability / gauge / readout" criterion must be compared with `A^*`, `nC`, `NTIC`, sufficiency and the boundary-expansion algorithm, and must address that all these measures are partition/representation-relative.

### R14-S50 — Battle, Simulated Autopoiesis in Liquid Automata
- **Citation/version:** S. Battle, *Simulated Autopoiesis in Liquid Automata*, arXiv:2401.07969v1 (15 Jan 2024, 12 pp.; a related ISAL 2024 paper *Autopoiesis in RealLife Euclidean Automata* has DOI 10.1162/isal_a_00723).
- **URL:** https://arxiv.org/abs/2401.07969
- **Read:** Direct (full 12-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: Liquid Automata; "This simulation is based on an earlier Cellular Automaton described by Francisco Varela"; particle simulation with collision transformation rules, no fixed grid/time-step.
  - Quotes Maturana & Varela definition: "An autopoietic machine is a machine organized (defined as a unity) as a network of processes of production (transformation and destruction) of components." [8, p. 78]; lists two key components: (1) organizational closure (network of production processes) and (2) structural closure (homeostatically maintained boundary dividing self from non-self).
  - §2 definition: Liquid Automaton `L = (W,P,B,J,R)`; types `P = {K,S,L}` (catalyst, substrate, link); rules: catalyst + pair of substrate → link (composition), concatenation of links to form boundary, decay of links back to substrate; "there is no fixed grid"; "The simulation is based on just three rules ... based on an earlier cellular automaton devised by Varela".
  - §3 history: Varela's tesselation/CA model (rectangular grid; catalyst `*`, substrate circles, link squared circles; bonds drawn between cell pairs; only obtuse bond angles allowed; boundary closes around catalyst; links decay and re-bond); McMullin SCL/SWARM reimplementation; GoL/autopoiesis reading (blinker/glider as organisationally closed cyclic transformations; abstract boundary = contingent neighbourhood, with "no power to contain the form and protect it from external disruption").
  - "Autopoiesis is intriguing because reproduction is not seen as an essential quality of life. Hence, this minimal model is not concerned with the production of new catalysts, or autocatalysis."
- **Hypotheses/scope/limits:** 2D particle/continuous physics simulation + Varela's grid CA; no exact discrete closure theorem, no finite caps/hashes, no ECA-panel classification; "zombie" structures without catalyst "lack the organisation necessary to repair themselves".
- **Round-14 relevance:** direct prior that Varela's CA/tesselation model already realizes organizational closure + boundary formation + decay/repair (a "self-maintaining" boundary around a catalyst), and that autopoiesis does not require reproduction; constrains novelty of "self-maintaining organization in CA spacetime".

### R14-S51 — Hamon, Etcheverry, Chan, Moulin-Frier, Oudeyer, Discovering sensorimotor agency in cellular automata using diversity search
- **Citation/version:** G. Hamon, M. Etcheverry, B. W.-C. Chan, C. Moulin-Frier, P.-Y. Oudeyer, *Discovering sensorimotor agency in cellular automata using diversity search*, Science Advances (2025), DOI 10.1126/sciadv.adp0834; arXiv:2402.10236v1 (14 Feb 2024, 24 pp.).
- **URL:** https://arxiv.org/abs/2402.10236 ; https://doi.org/10.1126/sciadv.adp0834
- **Read:** Direct (full 24-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: "In cellular automata (CA), a key open-question has been whether it is possible to find environment rules that self-organize robust 'individuals' from an initial state with no prior existence of things like 'bodies', 'brain', 'perception' or 'action'. In this paper, we leverage ... diversity search, curriculum learning and gradient descent, to automate the search of such 'individuals', i.e. localized structures that move around with the ability to react in a coherent manner to external obstacles and maintain their integrity, hence primitive forms of sensorimotor agency."
  - Claims: "approach enables to find systematically environmental conditions in CA leading to self-organization of such basic forms of agency"; discovered agents have "surprisingly robust capabilities to move, maintain their body integrity and navigate among various obstacles"; "strong generalization abilities, with robustness to changes of scale, random updates or perturbations from the environment not seen during training"; frames as "automated scientific discovery".
- **Hypotheses/scope/limits:** differentiable neural CA (Lenia-like/continuous) with ML search, not deterministic ECA; no exact closure-kind theorem or finite certificate; agent discovery is optimization-based, not rule-only exhaustive enumeration.
- **Round-14 relevance:** very strong prior for *automatic search for individuals/agents in CA* that maintain integrity and react to perturbations; a Round-14 "automatic discovery of self-maintaining organizations in ECA spacetime" must distinguish deterministic rule-derived exact discovery/certificates from optimization-based neural-CA agent discovery, and cannot claim "automated discovery of robust individuals in CA" as new.

### R14-S52 — Davis, Non-Platonic Autopoiesis of a Cellular Automaton Glider in Asymptotic Lenia
- **Citation/version:** Q. T. Davis, *Non-Platonic Autopoiesis of a Cellular Automaton Glider in Asymptotic Lenia*, ALIFE 2024, DOI 10.1162/isal_a_00786; arXiv:2407.21086v1 (30 Jul 2024, 4 pp.).
- **URL:** https://arxiv.org/abs/2407.21086 ; https://doi.org/10.1162/isal_a_00786
- **Read:** Direct (full 4-page arXiv PDF, text extracted).
- **Exact statements used:**
  - Abstract: patterns in Lenia/ALenia "maintain a cohesive, self-organizing morphology, i.e. they exemplify autopoiesis, the self-organization principle of a network of components and processes maintaining themselves"; shows an ALenia glider "that depends on a certain simulation coarseness for autopoietic competence: when simulated with too fine spatial or temporal resolution the glider no longer maintains its morphology or dynamics"; discusses instability maps.
  - Introduction: "autopoiesis (Varela et al., 1974)" and "beer, 2004, 2015" framework for life-like properties of CA; non-Platonic autopoiesis = simulation discretization participates in self-organization.
- **Hypotheses/scope/limits:** continuous Lenia-like CA; 4-page ALIFE paper; defines autopoietic competence informally/anecdotally (glider persistence under step-size/coarseness); no exact closure theorem or finite caps; preview/arXiv.
- **Round-14 relevance:** prior that CA gliders/Lenia patterns are already analyzed as autopoietic and that "autopoietic competence" can depend on representation/discretization (gauge/representation sensitivity); constrains novelty of representation-dependent autopoiesis/organization claims.

### R14-S53 — Plantec, Hamon, Etcheverry, Chan, Oudeyer, Moulin-Frier, Flow-Lenia: Emergent evolutionary dynamics in mass conservative continuous cellular automata
- **Citation/version:** E. Plantec, G. Hamon, M. Etcheverry, B. W.-C. Chan, P.-Y. Oudeyer, C. Moulin-Frier, *Flow-Lenia: Emergent Evolutionary Dynamics in Mass Conservative Continuous Cellular Automata*, Artificial Life (2025), DOI 10.1162/artl_a_00471; arXiv:2506.08569v1 (10 Jun 2025, 27 pp.; accepted manuscript).
- **URL:** https://arxiv.org/abs/2506.08569 ; https://doi.org/10.1162/artl_a_00471
- **Read:** Direct (full 27-page arXiv PDF, text extracted; abstract/introduction read).
- **Exact statements used:** Abstract: "Central to the artificial life endeavour is the creation of artificial systems spontaneously generating properties found in the living world such as autopoiesis, self-replication, evolution and open-endedness. While numerous models and paradigms have been proposed, cellular automata (CA) have taken a very important place in the field notably as they enable the study of phenomenons like self-reproduction and autopoiesis." Proposes Flow-Lenia, a mass-conservative extension of Lenia, generating spatially localized patterns (SLPs) with complex behaviors; parameters optimized to generate creatures showing behaviors of interest.
- **Hypotheses/scope/limits:** continuous mass-conservative CA; preprint/accepted manuscript; no exact closure/reproduction theorem or finite caps.
- **Round-14 relevance:** prior for autopoiesis/self-replication/evolution in CA substrates (continuous); confirms that "evolution/self-reproduction/autopoiesis in CA" is prior and active.

### R14-S54 — Crutchfield, The calculi of emergence: computation, dynamics and induction
- **Citation/version:** J. P. Crutchfield, *The calculi of emergence: computation, dynamics and induction*, Physica D **75**(1–3):11–54 (1994), DOI 10.1016/0167-2789(94)90273-9.
- **URL:** https://doi.org/10.1016/0167-2789(94)90273-9
- **Read:** Abstract/metadata (Crossref/OpenAlex metadata; full text closed; CiteSeerX records list copies; not fetched). Prior computational-mechanics sources inspected directly in earlier rounds (reused `R9-S07`–`R9-S16`, `R9-S11`, `R11-S39`).
- **Exact statements used:** title/venue/pages only; no exact theorem/definition attributed. (For inspected definitions of causal states/particles/domains, use reused `R9-S07`–`R9-S16`.)
- **Hypotheses/scope/limits:** computational mechanics review/framework; not inspected this round.
- **Round-14 relevance:** classic prior for emergence/computation in dynamical systems; broad "emergence" claims are prior.

---

## Reused prior audited entries (not counted in the 54 new entries)

These were audited in earlier rounds and are relied on here without re-fetch; consult the named ledger for exact quotes/theorem numbers and verification status.

- **Computational mechanics / causal states / local causal states / domains / particles / automatic filters:** `R9-S07` Shalizi–Crutchfield 2001 (Direct; causal-state minimality/uniqueness Thms 1–4); `R9-S08` Shalizi 2001 thesis (Direct; particle Def. 31, intrinsic periodicity Def. 32, structural complexity Def. 33, domain-transducer view §9.2.2, local causal state Def. 41/Thms 18–20/Lemma 31/Thm 23, Defs. 43–46, ECA 54/110); `R9-S09` Crutchfield–Hanson 1993 (Direct; regular domains, minimal domain filter App. B); `R9-S10` Hanson–Crutchfield 1997 (Direct; ECA 54 particles, spacetime machine); `R9-S11` Hordijk–Shalizi–Crutchfield 2001 (Direct; Defs. 1–3, Theorem 1 Hordijk's Rule, ECA 110 bound 3); `R9-S12` McTague–Crutchfield 2006; `R9-S13` Shalizi et al. 2006; `R9-S14`/`R9-S15`/`R9-S16` Rupe–Crutchfield 2018/2018b/2020 (Direct; local causal states, pure domain fields, coherent structures, invariant sets/additive subdynamics, Rule 60 lightcone dependence); `R11-S39` Rupe et al. 2023; `R9-S17` Wuensche 1999; `R9-S18`/`R11-S30` Seck et al. 2023/2020.
- **Defects/domain boundaries/symbolic dynamics:** `R9-S27` Pivato 2007 TCS; `R9-S28` Pivato 2007 Fund. Inf.; `R9-S29` Delacourt–Pivato 2009; `R13-S07` Pivato 2007 ETDS (Direct; defect invariants/cohomology/cocycles, "chemistry" question, Theorems 2.8/2.15/3.7/4.10–4.11).
- **Rule-110/54/184/BBS particles/collisions/charges:** `R9-S19` Cook 2004; `R8B-S03` Cook 2009; `R11-S02` Wolfram 2002 NKS (Direct; p. 525 elementary particles); `R11-S01` Wolfram 1984; `R9-S20`–`R9-S22` Martínez et al.; `R11-S07`/`R11-S08`/`R11-S29` Martínez et al.; `R11-S10`/`R13-S09` Sausedo-Solorio 2010 (abstract only); `R9-S23`/`R9-S24`/`R9-S25` Redeker 2010/2017/2013 (Redeker 2017 Theorem 1); `R9-S30`/`R9-S31`/`R9-S32` Rule-184; `R9-S59`, `R11-S12`–`R11-S22` Rule-54/BBS exact charges/scattering; `R11-S40`–`R11-S53` additive conservation; `R8A-S01` Martin–Odlyzko–Wolfram 1984.
- **Closure/chemistry/algorithmic chemistry:** `R13-S10` Fontana 1992 (Reported); `R13-S11` Fontana & Buss 1994 PNAS (Abstract; hypercycles, self-maintaining organizations, higher-order organizations); `R13-S12` Fontana & Buss 1994 BMB; `R13-S13` Fontana–Wagner–Buss 1993; `R13-S14` Fontana–Schuster 1987; `R13-S15` Kauffman 1986; `R13-S16` Hordijk & Steel 2004 (definitions via later papers); `R13-S17` Hordijk & Steel 2015 boundaries; `R13-S18` Hordijk–Steel–Dittrich 2018 NJP (Direct; CRS/closure/RAF/closed RAF/CAF/COT); `R13-S19` Hordijk 2023 (Direct; concise CRS/closure/RAF definitions); `R13-S20` Hordijk–Steel–Kauffman 2022 (Direct; Theorem 1 TAP model); `R13-S21` Dittrich–Speroni di Fenizio 2007 (Abstract/metadata; now upgraded by `R14-S12`); `R13-S22` Feinberg 2019 CRNT (metadata); `R13-S23`/`R13-S24` Păun/Rozenberg membrane systems.
- **Self-reproduction/hierarchy:** `R13-S25` von Neumann/Burks 1966 (Direct OCR; universal constructor, description-copying); `R13-S26` Langton 1984; `R13-S27` Codd 1968; `R13-S28` Sayama–Nehaniv 2024 (Direct; Moore/Langton/von Neumann criteria, evoloops); `R13-S29` Yang 2024 (Direct; binary 2D CA multi-scale hierarchical self-replication, periods 143/1556); `R13-S30` Doubrovinski 2026 (Direct preprint; Definition 7 self-reproduction S1–S4, Prop. 10, Props 12–14, Conj. 1, Thm 5; copying vs self-construction); `R13-S31` Sayama 2000; `R13-S32` Sayama 2004 (Abstract; self-protection/diversity); `R13-S33` Oros–Nehaniv 2007; `R13-S34` Nehaniv 2002; `R13-S35` Hudcová–Mikolov 2021 (distinct ECA emulation preorder).
- **CA RG / coarse-graining / causal emergence:** `R9-S01` Israeli–Goldenfeld 2006; `R9-S02` Edlund–Nilsson Jacobi 2010; `R9-S03` Song–Grochow 2020; `R9-S35`/`R9-S36` Bulking I/II; `R11-S36` Trezzini et al. 2025; `R9-S46` Hoel et al. 2013 (Direct; `CE = EI(macro)-EI(micro)`); `R9-S47` Hoel et al. 2016; `R9-S48` Rosas et al. 2020; `R9-S49` Barnett–Seth 2023 (deterministic CA §4.1); `R9-S50` Varley 2020 (ECA spectral-clustering CE; Rule 110 causal reduction 0.94); `R9-S51` Balduzzi 2011 (excess information, GoL glider); `R9-S55` Griebenow et al. 2019; `R11-S38` Zhang et al. 2025; `R9-S52`/`R9-S53` Markov blankets; `R11-S35` Riedel–Zenil 2018 (distinct causal decomposition).
- **Cybernetics / observability / composition:** `R9-S54` Beer 2014 (Abstract/metadata; glider cognitive domain, autopoiesis, structural coupling); `R9-S56` Davis et al. 2009 (observability rank Thm 3.4, Kalman Thm 3.5); `R9-S57` Nerode 1958; `R9-S58` Holzer–Rauch; `R13-S48` Chepin 2021; `R13-S49` von Foerster 2003 second-order cybernetics.
- **Compression / simulation / complexity baselines:** `R5-S22`/`R5-S24`–`R5-S28`, `R5B-S1`/`R5B-S4`/`R5B-S5`, `R7-S18`; `R5-S32` HashLife; `R5-S33` Natal–al-saadi 2025; `R8B-S01` Neary–Woods 2006 Theorem 1; `R11-S03`, `R11-S05`, `R11-S06`, `R11-S64`–`R11-S67`; `R11-S34` Arrighi–Costes–Maignan 2026 (Thms 4.1/5.1); `R11-S62`/`R11-S63` Toffoli–Margolus; `R13-S42`–`R13-S47` discrete-event/asynchronous CA.
- **Selected reused Round-12/13 short reads:** `R13-S01`–`R13-S04` EvCA papers; `R13-S06` Steiglitz et al. 1988; `R13-S36`–`R13-S41` pangenome/de Bruijn/SLP/2D SLP; `R13-S50` Formenti–Kůrka; `R13-S51` Baas–Helvik; `R13-S52` Krawczyk 2015.

---

## Cross-cutting search/fetch notes

1. **Fetch/search channels used:** `curl`/Python HTTPS GETs of arXiv PDFs (PyMuPDF text extraction), MDPI and Frontiers and InTech open-access PDFs, `ashby.info` PDF, Europe PMC `fullTextXML` REST, PubMed E-utilities `efetch`, Crossref `works` API, OpenAlex `works` API (DOI lookup and search), Semantic Scholar Graph API (DOI/search), arXiv export API (`export.arxiv.org/api/query`), OpenLibrary `search.json`, archive.org `advancedsearch`/`metadata`, and direct HTML landing pages (Universidad de Chile repository, Springer article pages, figshare, CiteSeerX, HAL).
2. **HTTP statuses observed (summary):** 200 for arXiv API/PDFs, MDPI PDF, Frontiers PDF, InTech PDF, `ashby.info` PDF, Europe PMC fullTextXML (for `PMC6315399`, `PMC12489503`, `PMC10083607`, `PMC7244620`), PubMed efetch, Crossref works, OpenAlex DOI lookup (later search 429), Semantic Scholar DOI lookup (later search 429), OpenLibrary, archive.org metadata/advancedsearch, uchile landing pages; 403 for MIT Press OA monograph PDF, `philpapers.org` PDF, Biodiversity Heritage Library `itempdf`, Royal Society `doi/pdf`; 429 for OpenAlex search burst, Semantic Scholar search burst, CiteSeerX; 500 from Europe PMC fullTextXML for `PMC2515193` and `PMC1664675`; 202 (empty) from figshare; 404 for one guessed Semantic Scholar DOI (`10.1007/BF02478302`); 403/challenge HTML from Springer article/chapter pages (3,038 bytes), PMC web PDF endpoints (1,817 bytes "Preparing to download"), HAL/`shs.hal.science` (Anubis anti-bot), uchile PDF bitstreams (Anubis anti-bot), `scholar.archive.org` session verification, and MIT Press helper pages. `archive.org` item `autopoiesiscogni0042matu` metadata reports `access-restricted-item=true`.
3. **Unconditional full-text gaps (items to re-fetch if access improves):** `R14-S01` Maturana & Varela 1980 (lending-restricted); `R14-S02` Varela et al. 1974 (repository Anubis block); `R14-S03` Varela 1979/2025 (MIT Press 403); `R14-S04` Di Paolo 2005 and `R14-S05` Di Paolo 2008 (Springer abstract elided/blocked); `R14-S07` Moreno & Mossio 2015 and `R14-S08` Mossio et al. 2009 (HAL Anubis block; abstract inspected for S08); `R14-S10`/`R14-S11` Moreno/Ruiz-Mirazo papers; `R14-S23` Mavelli & Ruiz-Mirazo 2007 (abstract only); `R14-S31` Gershenson & Fernández (Direct arXiv version; journal version not compared); `R14-S41` von Foerster 1960/2003; `R14-S42` Pask 1961; `R14-S43` Pask & von Foerster 1960 (unlocated); `R14-S44` Beer VSM books; `R14-S45` Rosen 1958/1991; `R14-S54` Crutchfield 1994.
4. **Search-based absence statements (not proofs):** no inspected source states the Round-14 composite programme verbatim (three-way separation of algebraic, dynamical and organizational closure in ECA spacetime + automatic bounded discovery from rule/background alone + perturbation/repair/recruitment/reproduction operational tests + exact Lean/panel certificates). No inspected source gives an ECA rule-derived exhaustive self-maintaining-organization discovery/certificate pipeline over a declared ECA panel with the same closure-kind separation. Search-based absence only; non-indexed theses, books, conference notes, or software could exist.
5. **Unverified pointer noted:** the lane brief's "Earnshaw" CA-individuals/emergence pointer could not be matched to a relevant CA/emergence publication in Crossref/OpenAlex queries this session (only unrelated medical/other records). Treat that pointer as unverified; use `R9-S07`–`R9-S16`, `R9-S46`–`R9-S51`, `R14-S49`–`R14-S53` for individuals/emergence/agency priors.
6. **Terminology collisions to keep distinct in Round 14:** (i) *algebraic closure* (Dittrich–Speroni closed set/self-maintaining/mass-maintaining organization; Loutchko generative fixed point/functional closure; RAF/food-generation); (ii) *dynamical closure* (spacetime realizability of a reaction/trajectory on a finite lattice; Gács fault-tolerant CA; damage spreading); (iii) *organizational closure / self-maintenance* (Maturana–Varela autopoiesis; Mossio–Moreno closure + self-maintenance; Rosen closure to efficient causation; software self-maintenance in GNCA/NCA literature; Dittrich–Speroni "organization" includes mass-maintenance); (iv) *homeostasis* (Ashby essential variables/ultrastability; Gershenson–Fernández `H=1-d`; Suzuki–Ikegami regulated cell count; Grasso–Bongard homeostatic NCA); (v) *repair* (Gács self-stabilization/error correction under ε-perturbation; Bagnoli damage spreading; Embryonics cicatrization; Huw et al. CA self-assembly repair; Masumori GNCA damage recovery; Catrina NCA regeneration); (vi) *recruitment* (RAF food set F; inflow `∅→a`; buffered food set in ACS; protocell nutrient import/cross-feeding; Sugarscape resource harvesting); (vii) *reproduction* (von Neumann/Codd/Langton/Sayama criteria; Szathmáry reproduction vs replication; Babajanyan reproducers vs replicators; Doubrovinski copying vs self-construction; Jain NCA clone-and-mutate); (viii) *individual/agency* (Shalizi local causal state; Krakauer informational individual; Hamon sensorimotor agent; Beer autopoietic glider; Ruiz-Mirazo token/type identity; Gershenson emergence measures); (ix) *gauge/representation* (causal-state minimality; domain/phase gauge; representation/scale-dependent information measures; non-Platonic autopoiesis discretization dependence).
