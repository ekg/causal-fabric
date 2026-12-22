# Lane A7 — Round 11 primary-source ledger (automatic particle physics from classical CA rules)

Narrative ledger, candidate verdicts and open gaps: `sources/round11_findings.md`. Claim rows: `sources/round11_claims.tsv`.

**Legend.** **Direct** = statement/definition/theorem/quote read in the primary text fetched by this lane (arXiv PDF, open-access PDF, OSTI page, or the author's online NKS pages). **Abstract/metadata** = only the official abstract (Crossref/OSTI) or bibliographic metadata was fetched; full text not inspected. **Reported** = bibliographic record only, or a statement quoted inside another inspected source. **Researcher inference** = this lane's audit judgement (novelty verdicts are search-based, not proofs of absence).

**Counts.** 67 new Round-11 bibliography entries: **33 Direct**, **3 Abstract/metadata** (`R11-S10`, `R11-S16`, `R11-S28`), **31 Reported**. Earlier-round entries reused without re-fetch are listed in the closing section and are **not** counted. Wolfram 1984 (`R11-S01`) is a new direct inspection that upgrades the Round-9 `R9-S44` reported entry; Wolfram 2002 (`R11-S02`) is new and direct. All other Round-8/9/10 entries reused here keep their prior read status.

**Validation note.** No automated `source_check` tool was available in this worker's allowlist. Verification used direct HTTPS fetch (`curl`) of arXiv PDFs (PyMuPDF text extraction), DMTCS PDF, Complex Systems PDF, wolframscience.com HTML pages, OSTI bibliographic pages, Crossref DOI/abstract metadata, and Semantic Scholar metadata. Fetch/search blockers this round: the arXiv export API and arXiv search HTML intermittently returned HTTP 429/400 after burst queries (arXiv search eventually returned 400 Bad Request for all queries for a period); OpenAlex returned HTTP 429 ("free daily budget exhausted"); ScienceDirect/Springer/World Scientific/IOP full texts were paywalled and were not fetched. Paywalled/proceedings items are **Reported** or **Abstract/metadata** and are never used as sole evidence for a theorem number. One book DOI guessed for Zuse 1969 resolved to an unrelated title and was discarded; the Crossref-verified DOI `10.1007/978-3-663-02723-2` is used instead.

**Convention note.** Rule/ether/velocity conventions in this ledger are not redefined here; Round-11 conventions are in `ROUND11_BRIEF.md` and `context.md`. "Rule 110/54/184" always refers to the standard ECA rule numbers. Where a primary source uses a different boundary condition (periodic ring, bi-infinite line, quiescent background), that condition is recorded.

---

## Topic 1 — Rule-110 universality, ethers, glider catalogs, and Rule-54/Rule-184/BBS particle structure

### R11-S01 — Wolfram, Universality and complexity in cellular automata
- **Citation/version:** S. Wolfram, *Universality and complexity in cellular automata*, Physica D **10**(1–2):1–35 (1984), DOI 10.1016/0167-2789(84)90245-8.
- **URL:** https://content.wolfram.com/sw-publications/2020/07/universality-complexity-cellular-automata.pdf
- **Read:** Direct (50 MB PDF fetched, 37 pages, text extracted with PyMuPDF; OCR spelling degraded in places).
- **Exact statements used:**
  - Abstract: "Evidence is presented that all one-dimensional cellular automata fall into four distinct universality classes. … The fourth class is probably capable of universal computation, so that properties of its infinite time behaviour are undecidable."
  - §1 and §"Class 4 cellular automata" (pp. 30–31): four qualitative classes (limit points, limit cycles, chaotic attractors, complex/universal); Fig. 13 and Table III show "persistent structures" and "propagating structures" in the code-20 (`k=2, r=2`) class-4 automaton; reflections of these propagating structures allow any cycle length.
  - p. 25: in class-3 systems, '"defects" consisting of small groups of sites may exist, and may execute approximate random walks, until annihilating, usually in pairs.'
  - No theorem numbers; the paper is empirical/qualitative and pre-dates Cook's Rule-110 universality proof (does not identify Rule 110 as universal).
- **Hypotheses/scope/limits:** one-dimensional CA, synchronous radius-1/2 rules, finite alphabet; universality claim is conjectural in 1984; class assignment empirical. No exact glider catalog, no ether word, no boundary transducer, no conserved particle charge.
- **Round-11 relevance:** prior for the four-class picture, "defects", and persistent/propagating localized structures in class-4 CA; not prior for Rule-110 ether/glider catalog or automated discovery.

### R11-S02 — Wolfram, A New Kind of Science (online edition pages)
- **Citation/version:** S. Wolfram, *A New Kind of Science*, Wolfram Media (2002); online edition pages fetched: p. 281, 458, 486, 497, 516, 525, 675, 690.
- **URLs:** https://www.wolframscience.com/nks/p675--the-rule-110-cellular-automaton/ ; https://www.wolframscience.com/nks/p690--the-significance-of-universality-in-rule-110/ ; https://www.wolframscience.com/nks/p525--elementary-particles/ ; https://www.wolframscience.com/nks/p458--conserved-quantities-and-continuum-phenomena/ ; https://www.wolframscience.com/nks/p281--structures-in-class-4-systems/ ; https://www.wolframscience.com/nks/p497--the-sequencing-of-events-in-the-universe/ ; https://www.wolframscience.com/nks/p486--time-and-causal-networks/ ; https://www.wolframscience.com/nks/p516--space-time-and-relativity/
- **Read:** Direct (the eight HTML pages were fetched and the body text inspected).
- **Exact statements used:**
  - p. 690: "knowing that a system like rule 110 is universal"; Rule 110 is a 256-rule (one of the very simplest) universal CA; §"The Rule 110 Cellular Automaton" starts p. 675.
  - p. 525 ("Elementary Particles"): typical particle-like localized structures in class-4 CA; "An immediate possibility … is that such particles are analogs of the localized structures that we saw earlier in this book in systems like the class 4 cellular automata"; such particles would "emerge as structures formed from more basic elements".
  - p. 458 ("Conserved Quantities and Continuum Phenomena"): most rules do not conserve quantities; among the 2-color nearest-neighbor ECA the only total-black-cell-conserving rules are "fairly trivial ones shown in the pictures".
  - p. 281: class-4 persistent/moving structures; moves systematically and repeats with period 9 in code 20.
  - p. 497/486: sequencing of events/causal networks; no built-in global clock is required; mobile automata/substitution systems as event models.
  - p. 516: causal-network slicing and possible evolution histories.
- **Hypotheses/scope/limits:** programmatic/book exposition, not theorem-numbered; no automated enumeration, no exact certificates. The "particles as localized class-4 structures" passage is an expressed possibility, not a derivation.
- **Round-11 relevance:** prior for the general picture "elementary particles = persistent localized structures of CA", for Rule-110 universality, for the non-genericity of ECA conserved quantities, and for event/causal-network views; a broad "emergent particle physics from CA" framing is not novel.

### R11-S03 — Wolfram, Undecidability and intractability in theoretical physics
- **Citation/version:** S. Wolfram, *Undecidability and intractability in theoretical physics*, Phys. Rev. Lett. **54**(8):735–738 (1985), DOI 10.1103/PhysRevLett.54.735.
- **Read:** Reported (Crossref metadata only; not fetched).
- **Exact statements used:** title/venue only. Used only as a historical pointer to undecidability/intractability claims for CA-like systems; no theorem number attributed.
- **Hypotheses/scope/limits:** reported only; cannot be sole evidence.

### R11-S04 — Li, Nordahl, Transient behavior of cellular automaton rule 110
- **Citation/version:** W. Li, M. G. Nordahl, *Transient behavior of cellular automaton rule 110*, Phys. Lett. A **166**(5–6):335–339 (1992), DOI 10.1016/0375-9601(92)90718-2.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only; early study of Rule-110 transients. No exact statement attributed.

### R11-S05 — Ninagawa, Martínez, Complexity analysis in cyclic tag system emulated by Rule 110
- **Citation/version:** S. Ninagawa, G. J. Martínez, *Complexity Analysis in Cyclic Tag System Emulated by Rule 110*, arXiv:1307.7951v1 (30 Jul 2013), 7 pp.
- **URL:** https://arxiv.org/abs/1307.7951
- **Read:** Direct (full arXiv PDF).
- **Exact statements used:** Abstract: Rule 110 supports universal computation by emulating cyclic tag systems; Lempel–Ziv complexity of configurations computed during the emulation shows a stepwise decline caused by transformation of table data to moving data and elimination of table data by a rejector. Sec. 2 restates Cook's Rule-110 emulation of cyclic tag systems; no theorem.
- **Hypotheses/scope/limits:** heuristic LZ complexity measure; no exact glider/ether certificate, no cost or reproduction theorem.
- **Round-11 relevance:** prior for Rule-110 cyclic-tag emulation and configuration-complexity observations; does not supply an automated particle interaction simulator.

### R11-S06 — Hughes, Is Wolfram and Cook's (2,5) Turing machine really universal?
- **Citation/version:** D. J. D. Hughes, *Is Wolfram and Cook's (2,5) Turing machine really universal?*, arXiv:1208.6342v1 (31 Aug 2012), 13+ pp. (title page dated Nov 2007).
- **URL:** https://arxiv.org/abs/1208.6342
- **Read:** Direct (full arXiv PDF; abstract, Sec. 1 claim list, Sec. 4.3–4.4, Theorem 1).
- **Exact statements used:** Abstract: the Wolfram/Cook (2,5) Turing-machine universality argument has a critical gap; the paper "bridges the gap", claiming what appears to be the first proof. Sec. 1 collects the passages from Wolfram p. 707/p. 1119 and Cook p. 3–4; Sec. 4.4 states **Theorem 1 (Causal Future Emulation)** constructing the wrap/stem/seed encoding and proving the Rule-110 causal future equals the emulated TM causal future for the stated initial forms.
- **Hypotheses/scope/limits:** preprint, not peer-reviewed as verified; concerns the specific (2,5) TM reduction via Rule 110 and causal-future emulation, not Rule-110 glider catalogs or ether enumeration.
- **Round-11 relevance:** caution for any claim that "Rule-110 universality is routine/fully formalized"; the exact reduction has documented subtleties. Does not pre-empt an exact glider scattering certificate.

### R11-S07 — Martínez, McIntosh, Seck Tuoh Mora, Production of gliders by collisions in Rule 110
- **Citation/version:** G. J. Martínez, H. V. McIntosh, J. C. Seck Tuoh Mora, *Production of Gliders by Collisions in Rule 110*, in *Advances in Artificial Life* (Lecture Notes in Computer Science), Springer, pp. 175–182 (2003), DOI 10.1007/978-3-540-39432-7_19.
- **Read:** Reported (Crossref metadata only; no abstract in Crossref).
- **Exact statements used:** title/venue only: prior existence of Rule-110 collision-produced glider constructions.
- **Round-11 relevance:** Rule-110 collision catalogues and collision-based constructions are prior (metadata-level; corroborated by R9-S20/R9-S21 full reads).

### R11-S08 — Martínez, Adamatzky, McIntosh, Phenomenology of glider collisions in Rule 54 and associated logical gates
- **Citation/version:** G. J. Martínez, A. Adamatzky, H. V. McIntosh, *Phenomenology of glider collisions in cellular automaton Rule 54 and associated logical gates*, Chaos, Solitons & Fractals **28**(1):100–111 (2006), DOI 10.1016/j.chaos.2005.05.013.
- **Read:** Reported (Crossref/Semantic Scholar metadata; abstract empty).
- **Exact statements used:** title/venue only: Rule-54 glider collision phenomenology and logical gates.
- **Round-11 relevance:** Rule-54 collision classification and gate construction are prior; no minimal transducer or event-driven simulator claim can be based on "new collision catalog" alone.

### R11-S09 — Seck-Tuoh-Mora, Martínez, Hernández-Romero, Medina-Marín, Elementary cellular automaton Rule 110 explained as a block substitution system
- **Citation/version:** J. C. Seck-Tuoh-Mora, G. J. Martínez, N. Hernández-Romero, J. Medina-Marín, *Elementary cellular automaton Rule 110 explained as a block substitution system*, Computing **88**:193–205 (2010), DOI 10.1007/s00607-010-0096-x.
- **Read:** Reported (Crossref/Semantic Scholar metadata; abstract empty).
- **Exact statements used:** title/venue only: block-substitution interpretation of Rule 110.
- **Round-11 relevance:** prior for block/substitution descriptions of Rule-110 dynamics; not an exact moving-window transducer or particle simulator.

### R11-S10 — Sausedo-Solorio, Conservation features in binary collisions for Rule 110 cellular automaton
- **Citation/version:** J. M. Sausedo-Solorio, *Conservation Features in Binary Collisions for Rule 110 Cellular Automaton*, Int. J. Mod. Phys. C **21**(7):931–942 (2010), DOI 10.1142/S0129183110015579.
- **Read:** Abstract/metadata (full Crossref abstract inspected; full text paywalled/not fetched).
- **Exact statements used (abstract):** "A specific value associated with each glider and an algebraic equation that describes the collision between two gliders were found. … the total sum of the associated values corresponding to colliding gliders equals the sum of the values of the gliders which are products of the collision. … even without carrying out the temporal evolution for a collision, it can be determined if a possible combination of resulting gliders accomplishes the equation for that collision." Proposes an analogy with energy conservation in physical particle collisions.
- **Hypotheses/scope/limits:** binary glider collisions in Rule 110; abstract only, exact values/equation not inspected; whether the equation is proved for all phase/separations or empirically fitted is not determined from the abstract.
- **Round-11 relevance:** **strongest prior** for Rule-110 glider-charge conservation and collision-product filtering. Any Round-11 "infer conserved quantities from Rule-110 collision table" claim must cite this and state exactly what is new (e.g. exact rational linear algebra, exhaustive finite table, microscopic proof, counterexamples).

### R11-S11 — Martínez, Gliders in one-dimensional cellular automata
- **Citation/version:** G. J. Martínez, *Gliders in One-Dimensional Cellular Automata*, in *Designing Beauty: The Art of Cellular Automata* (Emergence, Complexity and Computation), Springer, pp. 167–172 (2016), DOI 10.1007/978-3-319-27270-2_29.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: review/treatment of 1D CA gliders.
- **Round-11 relevance:** prior survey context for glider catalogs; no theorem numbers claimed.

### R11-S12 — Klobas, Prosen, On two reversible cellular automata with two particle species
- **Citation/version:** K. Klobas, T. Prosen, *On two reversible cellular automata with two particle species*, J. Phys. A: Math. Theor. **55**(9):094003 (2022), DOI 10.1088/1751-8121/ac3ebc; arXiv:2109.01644v2 (19 Nov 2021).
- **URL:** https://arxiv.org/abs/2109.01644
- **Read:** Direct (full arXiv PDF inspected: abstract, intro, definitions, conserved-charge sections; journal metadata via Crossref).
- **Exact statements used:** Abstract: pair of time-reversible 3-state models (vacancy + two particle flavours); with one species they reproduce Rule 54 RCA; C/P/T symmetries; "closed-form expressions for three local conserved charges" and matrix-product grand-canonical Gibbs states identical for both models; one model empirically shows a sequence of local conserved charges for each support size >2 (hinting at integrability); the other has exactly three local charges, with a sound velocity mismatch left open. Table 1 reports local conserved-quantity counts.
- **Hypotheses/scope/limits:** 1+1D reversible CA with two species; charges local; hydrodynamic predictions numerical; not classical Rule-110.
- **Round-11 relevance:** prior for multi-species particles on a periodic background and exact local conserved charges; rules out "first conserved-charge derivation for multi-species CA particle models" as novel.

### R11-S13 — Prosen, Reversible cellular automata as integrable interactions round-a-face
- **Citation/version:** T. Prosen, *Reversible Cellular Automata as Integrable Interactions Round-a-Face: Deterministic, Stochastic, and Quantized*, arXiv:2106.01292v2 (3 Jun 2021), 6+ pp.
- **URL:** https://arxiv.org/abs/2106.01292
- **Read:** Direct (full arXiv PDF: abstract, main construction, discussion).
- **Exact statements used:** Abstract: a family of reversible deterministic CA including rules 54 and 201 corresponds to integrable Floquet circuit models with local interactions round-a-face; explicit transfer matrix and conservation law/involutivity properties; "deformed rule 54 model generically possesses no other local conserved quantities besides the net soliton current." Text notes rule 54 as strongly interacting integrable model with solitonic excitations and constant scattering shifts; rule 201 3-state.
- **Hypotheses/scope/limits:** deformed/quantized family; conserved quantities in specified family; no glider discovery algorithm or Rule-110 result.
- **Round-11 relevance:** prior for mapping deterministic CA to integrable models, soliton-current conservation, and absence of extra local charges in deformed Rule 54.

### R11-S14 — Prosen, On two non-ergodic reversible cellular automata, one classical, the other quantum
- **Citation/version:** T. Prosen, *On Two Non-Ergodic Reversible Cellular Automata, One Classical, the Other Quantum*, Entropy **25**(5):739 (2023), DOI 10.3390/e25050739; arXiv:2304.01130v1 (3 Apr 2023).
- **URL:** https://arxiv.org/abs/2304.01130
- **Read:** Direct (full arXiv PDF: abstract, intro, conserved-charge/glider sections).
- **Exact statements used:** Abstract: first model is deterministic reversible CA with two species of quasiparticles (stable massless matter particles velocity ±1 and unstable zero-velocity field particles); "two distinct continuity equations for three conserved charges"; first two charges/currents support 3 sites (lattice analogue of energy–momentum tensor), additional conserved charge/current with support 9 sites implies non-ergodicity and possible integrability; second model is quantum/stochastic deformation with infinite local conserved operators ("glider operators"). Text calls glider operators particular quantum conservation laws.
- **Hypotheses/scope/limits:** specific 1+1D models; glider operators in quantum deformation; not Rule 110.
- **Round-11 relevance:** prior for "glider operators"/particle continuity equations and conserved charge support analysis; "glider automaton" terminology has prior usage.

### R11-S15 — Prosen, Local and quasilocal conservation laws of three-state IRF cellular automata and their quantum deformations
- **Citation/version:** T. Prosen, *Local and quasilocal conservation laws of three-state IRF cellular automata and their quantum deformations*, arXiv:2608.13080v1 (13 Aug 2026), 30+ pp. Note: paper states "Research in this work has been assisted by generative AI."
- **URL:** https://arxiv.org/abs/2608.13080
- **Read:** Direct (full arXiv PDF: abstract and intro inspected).
- **Exact statements used:** Abstract: two reversible 3-state interaction-round-a-face CA (species-preserving and species-flipping); they share a one-parameter family of quasi-local conservation laws with auxiliary dimension 3; every regular member is the first centered logarithmic derivative of an analytic auxiliary-dimension-2 family through the identity observable; on the closed span with three elementary local charges the only nonzero Euler velocities are ±√(3/23), a rigorous lower bound on maximal Euler speed in any larger conserved sector; species-flipping agrees with extrapolated 0.361; species-preserving admits an infinite tower of strictly local charges; quantum deformation yields scar candidates/quasi-local quasimodes/Mazur bounds.
- **Hypotheses/scope/limits:** preprint (v1, 2026; AI-assisted; not peer-reviewed in this audit); specific 3-state IRF rules; no Rule 110.
- **Round-11 relevance:** recent prior for rigorous conserved-charge towers and Euler-speed bounds in 3-state CA; further constrains novelty of "automatic conserved-law inference" for soliton CA.

### R11-S16 — Paletta, Prosen, On the integrability structure of the deformed rule-54 reversible cellular automaton
- **Citation/version:** C. Paletta, T. Prosen, *On the integrability structure of the deformed rule-54 reversible cellular automaton*, J. Phys. A: Math. Theor. **59**(34):345201 (2026), DOI 10.1088/1751-8121/ae925e.
- **Read:** Abstract/metadata (full Crossref abstract; full text not fetched).
- **Exact statements used (abstract):** quantum deformation of RCA54 as interaction-round-a-face brickwork circuit; shortest-range nontrivial conserved charge commuting with evolution has density on 6 consecutive sites; range-6 Lax operator; infinite tower of commuting charges from higher-order logarithmic derivatives; stochastic deformation with open boundaries, non-equilibrium steady state via staggered patch matrix ansatz; proposes empirical "digit complexity" criterion for integrability/solvability detection.
- **Hypotheses/scope/limits:** abstract only; deformed RCA54; no particle catalog/Rule 110.
- **Round-11 relevance:** prior for automated/empirical detection criteria for integrability/conserved charges and exact minimal support of a conserved charge.

### R11-S17 — Lopez-Piqueres, Gopalakrishnan, Vasseur, Integrability breaking in the Rule 54 cellular automaton
- **Citation/version:** J. Lopez-Piqueres, S. Gopalakrishnan, R. Vasseur, *Integrability breaking in the Rule 54 cellular automaton*, arXiv:2203.05426v2 (10 Apr 2022).
- **URL:** https://arxiv.org/abs/2203.05426
- **Read:** Direct (full arXiv PDF: abstract, intro).
- **Exact statements used:** Abstract: Rule 54 is "one of the simplest interacting integrable models featuring two species of quasiparticles (solitons)"; introduces integrability-breaking perturbation allowing solitons to backscatter; studies onset of thermalization/diffusive hydrodynamics and perturbative tracer diffusion.
- **Hypotheses/scope/limits:** perturbed Rule 54; hydrodynamic/statistical analysis.
- **Round-11 relevance:** prior that Rule 54 particle species/solitons and integrability breaking are established.

### R11-S18 — Krajnik, Klobas, Bertini, Prosen, Fluctuations of stochastic charged cellular automata
- **Citation/version:** Ž. Krajnik, K. Klobas, B. Bertini, T. Prosen, *Fluctuations of stochastic charged cellular automata*, J. Stat. Mech. (2025) 053209, DOI 10.1088/1742-5468/add513; arXiv:2502.02509v3 (7 May 2025).
- **URL:** https://arxiv.org/abs/2502.02509
- **Read:** Direct (full arXiv PDF: abstract, contents; selected intro).
- **Exact statements used:** Abstract: exact full counting statistics of a CA with freely propagating vacancies and charged particles stochastically scattered/transmitted upon collision, identified as a colored stochastic six-vertex model with one inert color; typical charge-current fluctuations interpolate between charged single-file and Gaussian limits.
- **Hypotheses/scope/limits:** stochastic charged CA; conserved charge fluctuations; no deterministic Rule 110.
- **Round-11 relevance:** prior for charged particles/charge-current conservation and collision scattering in CA; "charge" is standard in CA particle literature.

### R11-S19 — Inoue, Kuniba, Takagi, Integrable structure of box-ball systems
- **Citation/version:** R. Inoue, A. Kuniba, T. Takagi, *Integrable structure of box-ball systems: crystal, Bethe ansatz, ultradiscretization and tropical geometry*, arXiv:1109.5349v4 (7 Feb 2012), 73+ pp.
- **URL:** https://arxiv.org/abs/1109.5349
- **Read:** Direct (full arXiv PDF: abstract, intro, definitions of solitons, Props 2.5, 2.10, 2.13, 2.16, scattering-rule sections).
- **Exact statements used:** BBS intro: solitons of amplitude l travel at speed l; collision `3+1 → 1+3` with phase shift; **Prop. 2.10** [17, Lemma 4.1]: a single soliton amplitude l travels at speed min(l,k) under time evolution T_k; `E_l` are conserved quantities, and `m_l = (E_l − E_{l−1})/l` are conserved numbers of amplitude-l solitons; **Prop. 2.13** [17, Th.4.6]: any two-soliton collision asymptotically breaks up into two solitons, with internal labels exchanged and explicit phase shift δ; **Prop. 2.16** [16, Th.3.1]: P-symbol conserved; factorization of scattering (Yang–Baxter commutativity).
- **Hypotheses/scope/limits:** box-ball system on 1D lattice; integrable crystal/Bethe-ansatz structure; not ECA 110/54/184.
- **Round-11 relevance:** canonical prior for exact soliton scattering, phase shifts, conserved soliton numbers and scattering factorization in a soliton CA; any general "collision automaton + conserved charges" claim must cite this.

### R11-S20 — Takagi, Inverse scattering method for a soliton cellular automaton
- **Citation/version:** T. Takagi, *Inverse scattering method for a soliton cellular automaton*, arXiv:math-ph/0406038v1 (18 Jun 2004); published as Nucl. Phys. B (2005), DOI 10.1016/j.nuclphysb.2004.11.047.
- **URL:** https://arxiv.org/abs/math-ph/0406038
- **Read:** Direct (full arXiv PDF: abstract, intro).
- **Exact statements used:** Abstract/intro: a set of action-angle variables for the box-ball system is obtained, identified with the rigged configuration (Bethe ansatz); treated as scattering data; gives a bijection between automaton states and rigged configurations, proving the rigged configuration plays the role of action-angle variables; time evolution linear in action-angle variables.
- **Hypotheses/scope/limits:** BBS; combinatorial integrability; no ECA.
- **Round-11 relevance:** prior for exact action-angle/charge coordinates and linearization of soliton CA dynamics.

### R11-S21 — Ercolani, Ramalheira-Tsu, A path-counting analysis of phase shifts in box-ball systems
- **Citation/version:** N. M. Ercolani, J. Ramalheira-Tsu, *A Path-Counting Analysis of Phase Shifts in Box-Ball Systems*, SIGMA **18**(2022), 063, 42 pp., DOI 10.3842/SIGMA.2022.063; arXiv:2106.07129v4 (25 Aug 2022).
- **URL:** https://arxiv.org/abs/2106.07129
- **Read:** Direct (full arXiv PDF: abstract, intro, main theorem statements).
- **Exact statements used:** Abstract: gives a statement and proof of a formula describing phase shifts of solitons in the box-ball system, via Gessel–Viennot–Lindström path counting and tropicalization from discrete-time Toda. Main result **Theorem 7.8**: for BBS asymptotic block sizes μ1<…<μn, the phase shift of the μi-block from −t to t (t large) is `Φ̂_i = Σ_{j<i} 2μ_j − Σ_{j>i} 2μ_i` (proof via Lemma 7.6 total phase shift zero, etc.).
- **Hypotheses/scope/limits:** BBS soliton asymptotic blocks; exact formula; not ECA 110/54.
- **Round-11 relevance:** prior for exact closed-form phase shifts in a soliton CA; relevant to any claim of "automatic phase-shift discovery" for a general CA.

### R11-S22 — Takagi, Analysis of a particle antiparticle description of a soliton cellular automaton
- **Citation/version:** T. Takagi, *Analysis of a particle antiparticle description of a soliton cellular automaton*, J. Math. Phys. **47**(2):022701 (2006), DOI 10.1063/1.2161390.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: particle-antiparticle description of a soliton CA.
- **Round-11 relevance:** prior that particle/antiparticle terminology is established in soliton CA; no exact details attributed.

---

## Topic 2 — Automatic glider/particle discovery, filtering, and generative glider semantics

### R11-S23 — Wuensche, Finding gliders in cellular automata
- **Citation/version:** A. Wuensche, *Finding Gliders in Cellular Automata*, in *Collision-Based Computing*, Springer, pp. 381–410 (2002), DOI 10.1007/978-1-4471-0129-1_13.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only. (Wuensche 1999 full-text automatic glider finding is reused as `R9-S17`.)
- **Round-11 relevance:** additional prior book-chapter treatment of finding gliders automatically.

### R11-S24 — Sapin, Gliders and glider guns discovery in cellular automata
- **Citation/version:** E. Sapin, *Gliders and Glider Guns Discovery in Cellular Automata*, in *Game of Life Cellular Automata*, Springer, pp. 135–165 (2010), DOI 10.1007/978-1-84996-217-9_9.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: automated discovery of gliders and glider guns in 2D CA.
- **Round-11 relevance:** prior for automatic glider discovery (2D Game-of-Life setting); not exact 1D moving-window transducers.

### R11-S25 — Sapin, Bull, Adamatzky, A genetic approach to search for glider guns in cellular automata
- **Citation/version:** E. Sapin, L. Bull, A. Adamatzky, *A Genetic approach to search for glider guns in cellular automata*, IEEE Congress on Evolutionary Computation (CEC 2007), pp. 2456–2462, DOI 10.1109/CEC.2007.4424779.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: evolutionary search for glider guns.
- **Round-11 relevance:** prior for search-based discovery of glider structures.

### R11-S26 — Lohn, Reggia, Automatic discovery of self-replicating structures in cellular automata
- **Citation/version:** J. D. Lohn, J. A. Reggia, *Automatic discovery of self-replicating structures in cellular automata*, IEEE Trans. Evol. Comput. **1**(3):165–178 (1997), DOI 10.1109/4235.661547.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: automatic (evolutionary) discovery of self-replicating CA structures.
- **Round-11 relevance:** prior for automated discovery of persistent CA structures via search.

### R11-S27 — Letourneau, Particle structures in elementary cellular automaton Rule 146
- **Citation/version:** P.-J. Letourneau, *Particle Structures in Elementary Cellular Automaton Rule 146*, Complex Systems **19**(2):143–156 (2010), DOI 10.25088/ComplexSystems.19.2.143.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: particle structure analysis in ECA 146.
- **Round-11 relevance:** prior for particle structures beyond Rules 110/54/184; supports "general bounded object discovery across rules" prior context.

### R11-S28 — Jen, Das, Beasley, Particles and patterns in cellular automata
- **Citation/version:** E. Jen, R. Das, C. E. Beasley, *Particles and Patterns in Cellular Automata*, Los Alamos National Laboratory final LDRD technical report (3 Jun 1999), DOI 10.2172/763243; OSTI ID 763243.
- **URL:** https://www.osti.gov/biblio/763243
- **Read:** Abstract/metadata (OSTI page abstract inspected; report full text not fetched).
- **Exact statements used (abstract):** objective was "to develop tools for studying particle interactions in a class of dynamical systems characterized by discreteness, determinism, local interaction, and an inherently parallel form of evolution"; developed "a rule-table mathematics that enables one to custom-design CA rule tables to generate patterns of specified types, or to perform specified computational tasks".
- **Hypotheses/scope/limits:** report abstract only; no theorem numbers; particle-interaction tooling in CA is stated as goal/results.
- **Round-11 relevance:** prior for particle-interaction tooling and rule-table inverse design for patterns.

### R11-S29 — Martínez, Adamatzky, Chen, Chen, Seck Tuoh Mora, Simple networks on complex cellular automata: from de Bruijn diagrams to jump-graphs
- **Citation/version:** G. J. Martínez, A. Adamatzky, B. Chen, F. Chen, J. C. S. T. Mora, *Simple networks on complex cellular automata: From de Bruijn diagrams to jump-graphs*, chapter in *Swarm Dynamics as a Complex Network* (Springer), ch. 12, pp. 241–264 (2017); arXiv:1802.01763v1 (6 Feb 2018).
- **URL:** https://arxiv.org/abs/1802.01763
- **Read:** Direct (full arXiv PDF: abstract, intro, Rule 54/110 sections partially inspected).
- **Exact statements used:** Abstract: overviews networks characterising CA dynamics: de Bruijn diagrams, subsystem diagrams, basins of attraction, jump-graphs; particular attention to networks determined by travelling self-localisations (gliders); applies to Rule 54 and Rule 110. Text: Wolfram classes; Rule 54 mobile localizations and collisions; "Some of the mobile localisation collisions were used to demonstrate logical universality of the rule in [15]."
- **Hypotheses/scope/limits:** review of graph/network representations and case studies; no exact minimal boundary transducer/cost or dynamic runtime bound.
- **Round-11 relevance:** prior for systematic de Bruijn/network-based glider and periodic-background analysis of Rules 54/110.

### R11-S30 — Seck-Tuoh-Mora, Hernández-Romero, Medina-Marín, Martínez, Barragan-Vite, Random expansion method for the generation of complex cellular automata
- **Citation/version:** J. C. Seck-Tuoh-Mora, N. Hernández-Romero, J. Medina-Marín, G. J. Martínez, I. Barragan-Vite, *Random Expansion Method for the Generation of Complex Cellular Automata*, arXiv:2009.09515v1 (20 Sep 2020), 20+ pp.
- **URL:** https://arxiv.org/abs/2009.09515
- **Read:** Direct (full arXiv PDF: abstract, intro).
- **Exact statements used:** Abstract: complex CA with gliders on periodic backgrounds are frequently found by exhaustive search or meticulous rule construction; this study specifies a CA at random and extends it to a higher number of states so the original automaton acts as a periodic background and additional states define gliders; uses mean-field approximations/local entropy and a genetic algorithm; generates automata with hundreds of states.
- **Hypotheses/scope/limits:** heuristic/evolutionary rule construction; no exact certificates or optimality; periodic background assumed.
- **Round-11 relevance:** prior for automatic/random generation of glider-bearing rules with periodic backgrounds; not exhaustive rule-derived background enumeration.

### R11-S31 — Cisneros, Sivic, Mikolov, Visualizing computation in large-scale cellular automata
- **Citation/version:** H. Cisneros, J. Sivic, T. Mikolov, *Visualizing computation in large-scale cellular automata*, arXiv:2104.01008v1 (1 Apr 2021).
- **URL:** https://arxiv.org/abs/2104.01008
- **Read:** Direct (full arXiv PDF: abstract, intro).
- **Exact statements used:** Abstract: methods for coarse-graining CA based on frequency analysis of cell states, clustering and autoencoders; facilitate discovery of large-scale structure formation and complexity analysis; "emphasize interesting behaviors in elementary cellular automata while filtering out background patterns"; reduce large 2D automata to smaller sizes and identify rules interesting at multiple scales.
- **Hypotheses/scope/limits:** ML/empirical coarse-graining; not exact deterministic transducer or particle certificate.
- **Round-11 relevance:** prior for automated background-filtering/coarse-graining to expose structures in ECA.

### R11-S32 — Fisman, Izsak, Atomic gliders and cellular automata as language generators
- **Citation/version:** D. Fisman, N. Izsak, *Atomic Gliders and Cellular Automata as Language Generators (Extended Version)*, arXiv:2511.12656v1 (16 Nov 2025), 30+ pp.
- **URL:** https://arxiv.org/abs/2511.12656
- **Read:** Direct (full arXiv PDF: abstract, intro, Definitions 1, 13, 14 and glider semantics sections).
- **Exact statements used:** Abstract: formalize CA-expressible languages from regular initial configurations; propose a glider-based generative semantics; "we define a glider as a one-cell entity carrying a symbol in a certain velocity under well defined interaction semantics." Definition 13: for CA with radius r, `g(σ,i)` is a glider if a fixed word/context propagates; Definition 14 persistent glider; glider velocity i∈[−r,r], symbol σ; glider-expressible languages form a strict subclass of CA-expressible languages; expressiveness results include non-regular and non-context-free languages.
- **Hypotheses/scope/limits:** their "atomic glider" is a distinct notion from composite Rule-110 glider shapes (a one-cell carrier with velocity derived from local rule); bi-infinite grid, deterministic synchronous 1D CA, arbitrary finite alphabet/radius; not periodic-background ether gliders.
- **Round-11 relevance:** prior for formal glider semantics (symbol, velocity, interaction behavior) and glider-based automata/language theory; caution about terminology overlap with chemical "glider automaton".

### R11-S33 — Kopra, Glider automata on all transitive sofic shifts
- **Citation/version:** J. Kopra, *Glider automata on all transitive sofic shifts*, arXiv:2002.05964v1 (14 Feb 2020), 20+ pp.
- **URL:** https://arxiv.org/abs/2002.05964
- **Read:** Direct (full arXiv PDF: abstract, intro, Theorem 4.1 reference).
- **Exact statements used:** Abstract: for any infinite transitive sofic shift X constructs a reversible cellular automaton (automorphism of the shift X) that breaks any given finite point into a finite collection of gliders travelling in opposing directions; proves sensitivity in all directions; finitary Ryan's theorem. Theorem 4.1 constructs the "diffusive glider CA" `G_X`; generalizes prior construction for mixing SFTs; example binary full shift with maps P1–P3 diffusing 0-finite configurations into fleets of 1s/11s.
- **Hypotheses/scope/limits:** symbolic dynamics/sofic shifts; reversible CA; glider = travelling finite blocks, not necessarily periodic-background particles; no collision catalog/cost.
- **Round-11 relevance:** prior use of "glider automaton" and formal glider-diffusion construction; the phrase is not available as new terminology.

---

## Topic 3 — Particle automata, spacetime machines, asynchronous/event-driven simulation and coarse-grained particle dynamics

### R11-S34 — Arrighi, Costes, Maignan, Causal graph rewriting
- **Citation/version:** P. Arrighi, M. Costes, L. Maignan, *Causal graph rewriting*, arXiv:2609.25188v1 (21 Sep 2026), 30+ pp.
- **URL:** https://arxiv.org/abs/2609.25188
- **Read:** Direct (full arXiv PDF: abstract, intro, Examples 2.4–2.5, Theorems 4.1, 5.1, definitions).
- **Exact statements used:** Abstract: local rules applied on directed acyclic graphs asynchronously; oriented edges are computational dependencies and locality constraints; examples include a particle system and a time-dilation example; proves locality of sequential compositions (any local rule is `∗`-local and `∗`-extensive); "we also formalise and prove the simulation of any one-dimensional cellular automaton." Theorem 4.1: simulation of synchronous cellular automata in causal graph rewriting; Theorem 5.1: `∗`-locality and `∗`-extensivity; Examples 2.4/2.5 give asynchronous left/right-moving particle rules on a 1D chain; space-time diagram fig. 2.
- **Hypotheses/scope/limits:** graph-rewriting model, asynchronous event structures; examples illustrative; no claim of a Rule-110 glider collision simulator or reproduction theorem. Preprint (2026).
- **Round-11 relevance:** closest inspected prior for asynchronous/event-driven particle dynamics with dependencies and locality; does not supply a collision automaton or a Rule-110 long-horizon certificate.

### R11-S35 — Riedel, Zenil, Rule primality, minimal generating sets, Turing-universality and causal decomposition in ECA
- **Citation/version:** J. Riedel, H. Zenil, *Rule Primality, Minimal Generating Sets, Turing-Universality and Causal Decomposition in Elementary Cellular Automata*, arXiv:1802.08769v1 (24 Feb 2018), 15+ pp.
- **URL:** https://arxiv.org/abs/1802.08769
- **Read:** Direct (full arXiv PDF: abstract, definitions, Theorem 1, causal decomposition figures).
- **Exact statements used:** Rule composition `C = A∘B` by temporal composition of local functions; Definition 1 minimally causally separable; Definition 2 N-prime and Definition 3 N-composite; Theorem 1: `rule 110 = rule 51 ∘ rule 118 = (rule 170 ∘ rule 15) ∘ rule 118`; claims Boolean compositions 51∘118 and 170∘15∘118 emulate Rule 110 and are Turing-universal coupled systems; reports search-based minimal prime generating sets (38 prime rules candidate); causal decomposition of a complex non-ECA CA `15∘154∘170∘45`; ECA rulespace not closed under composition.
- **Hypotheses/scope/limits:** Boolean/time composition of rules; sampling/bootstrapping search (SAT equivalence checking), not exhaustive proof of minimality; "causal decomposition" here means composition of local rules, not boundary transducers/coarse-graining of spacetime.
- **Round-11 relevance:** prior for rule-level causal composition/decomposition and prime-rule generating sets of ECA (including Rule 110); terminology caution.

### R11-S36 — Trezzini, Bisio, Perinotti, Renormalisation of quantum cellular automata
- **Citation/version:** L. S. Trezzini, A. Bisio, P. Perinotti, *Renormalisation of quantum cellular automata*, Quantum **9**:1756 (2025), DOI 10.22331/q-2025-05-28-1756; arXiv:2407.12652v3 (14 Oct 2026), 33 pp.
- **URL:** https://arxiv.org/abs/2407.12652
- **Read:** Direct (full arXiv PDF: abstract, intro, definitions of wrapping/renormalisable QCA, Lemma 4/5, Proposition 6).
- **Exact statements used:** Abstract: coarse-graining of QCA on hypercubic lattices by grouping neighbouring cells into tiles and selecting a subspace per tile, such that multiple evolution steps on the subspace act as one step of a new QCA whose cells are the subspaces; derives necessary and sufficient condition for renormalisability; exhaustively solves 1D qubit size-2 tiling flow and identifies fixed points. Definition 8 renormalisable QCA; Proposition 6 size-2 renormalisation criterion.
- **Hypotheses/scope/limits:** quantum CA; tiling/subspace projection; not classical particle/glider coarse-graining.
- **Round-11 relevance:** shows CA renormalisation/coarse-graining (including a necessity/sufficiency criterion) extends to QCA; prior context for any "renormalization of CA" novelty.

### R11-S37 — Jain, Nichele, Frequency-histogram coarse graining in elementary cellular automata and 2D CA
- **Citation/version:** S. Jain, S. Nichele, *Frequency-Histogram Coarse Graining in Elementary Cellular Automata and 2D CA*, arXiv:2507.18674v1 (submitted 24 Jul 2025), DOI 10.5617/nmi.10458; the PDF header states Nordic Machine Intelligence **10**:1–96 (2023) and prints a placeholder DOI string (`10.2478/nmi-some-doi`), so the header-year/DOI metadata are inconsistent with the arXiv record.
- **URL:** https://arxiv.org/abs/2507.18674
- **Read:** Direct (full arXiv PDF: abstract, intro, method, selected results).
- **Exact statements used:** Abstract: systematic dimensionality reduction for 1D and 2D CA via coarse-graining macrostates into smaller blocks using frequency histograms; explores all 88 unique ECA rules with different filtering levels; discusses implications for emergent complexity/ALife. Text says 88 unique ECA rules and a dataset of all 88 rules.
- **Hypotheses/scope/limits:** heuristic coarse-graining/dimensionality reduction; not exact commutation or behavioral quotient; arXiv/journal-version mismatch noted.
- **Round-11 relevance:** prior for applying coarse-graining/background filtering across the full 88 ECA rule space.

### R11-S38 — Zhang, Tao, Leong, Yang, Yuan, Dynamical reversibility and a new theory of causal emergence based on SVD
- **Citation/version:** J. Zhang, R. Tao, K. H. Leong, M. Yang, B. Yuan, *Dynamical Reversibility and A New Theory of Causal Emergence based on SVD*, arXiv:2402.15054v6 (11 Mar 2025), 20+ pp.
- **URL:** https://arxiv.org/abs/2402.15054
- **Read:** Direct (full arXiv PDF: abstract, definitions, Propositions 1–4, Theorem 1, supplementary pointers).
- **Exact statements used:** Abstract: causal emergence (CE) with effective information (EI) depends on coarse-graining; introduces approximate dynamical reversibility and an SVD-based CE framework; CE quantified as potential efficiency increase for dynamical reversibility/information transmission; claims equivalence between SVD and EI maximization frameworks; numerical examples from Boolean networks, cellular automata, complex networks. Text: Definition 1 dynamical reversibility iff TPM is a permutation; Proposition 1; Theorem 1 upper bound on EI in terms of singular values; CE definitions 3/4.
- **Hypotheses/scope/limits:** Markov-chain/TPM framework; CA examples are stochastic/derived, not deterministic particle systems; no exact minimal transducer cost.
- **Round-11 relevance:** prior for coarse-graining-independent causal-emergence quantification on CA; constrains any "intrinsic boundary/emergence" novelty claim.

### R11-S39 — Rupe, Kashinath, Kumar, Crutchfield, Unsupervised discovery of extreme weather events using universal representations of emergent organization
- **Citation/version:** A. Rupe, K. Kashinath, N. Kumar, J. P. Crutchfield, *Unsupervised Discovery of Extreme Weather Events Using Universal Representations of Emergent Organization*, arXiv:2304.12586v2 (28 Sep 2023).
- **URL:** https://arxiv.org/abs/2304.12586
- **Read:** Direct (full arXiv PDF: abstract, intro).
- **Exact statements used:** Abstract: building blocks are spacetime lightcones embodying information propagation; predictive equivalence classes of lightcones—local causal states—capture organized behaviors/coherent structures; unsupervised physics-informed ML discovers coherent structures in turbulence and climate; identifies vortices, hurricanes, atmospheric rivers and novel structures. Extends prior local-causal-state framework (R9-S14/S16) to real data.
- **Hypotheses/scope/limits:** applied data-driven discovery; not CA particle collision catalog or exact finite state count.
- **Round-11 relevance:** shows local-causal-state structure discovery is an established framework and operational at scale; "automatic coherent-structure discovery" is prior.

---

## Topic 4 — Conserved quantities, invariants and Noether-like analyses in CA

### R11-S40 — Boykett, Towards a Noether-like conservation law theorem for one dimensional reversible cellular automata
- **Citation/version:** T. Boykett, *Towards a Noether–like conservation law theorem for one dimensional reversible cellular automata*, arXiv:nlin/0312003v1 (1 Dec 2003), 10+ pp.
- **URL:** https://arxiv.org/abs/nlin/0312003
- **Read:** Direct (full arXiv PDF: abstract, definitions of RCA/semicentral bigroupoids, Lemmas 3–12, Theorem 13, Conjecture 14, conclusion).
- **Exact statements used:** Abstract: evidence/results suggesting a Noether-like theorem for conservation laws in 1D RCA; connection to maximal congruences rather than automorphisms of local dynamics; takes Takesue–Hattori additive conservation laws; in reversible automata, conservation laws correspond to null spaces of structured matrices; class of conservation laws from maximal congruences of index 2; in all examples investigated this is all conservation laws; conjectures equality. Theorem 13: if `φ: A→{0,1}` is a conservation law, then φ is a morphism of A onto a semicentral bigroupoid of order 2. Conjecture 14: one-to-one correspondence between basis of nontrivial conservation laws and maximal congruences with factor size 2.
- **Hypotheses/scope/limits:** binary radius-1/2 reversible CA (semicentral bigroupoids); exhaustive low-order tests; conjecture only; non-reversible/general CA not covered.
- **Round-11 relevance:** prior for algebraic/automated computation of conservation laws in 1D reversible CA and Noether-like correspondence; constrains novelty of "conserved-law inference" in Rule 54/184-type reversible CA.

### R11-S41 — Capobianco, Toffoli, Can anything from Noether's theorem be salvaged for discrete dynamical systems?
- **Citation/version:** S. Capobianco, T. Toffoli, *Can anything from Noether's theorem be salvaged for discrete dynamical systems?*, arXiv:1103.4785v2 (2 Apr 2011), 6+ pp.
- **URL:** https://arxiv.org/abs/1103.4785
- **Read:** Direct (full arXiv PDF: abstract, intro, energy-conservation development, conclusions).
- **Exact statements used:** Abstract: takes Ising spin model with ferromagnetic and antiferromagnetic bonds as testbed; shows why energy acts as generator of dynamics and is conserved when dynamics is time-invariant. Conclusions: certain aspects of Noether's theorem apply beyond analytical mechanics; discreteness requirement can be dropped; "some form of second-order discipline seems to remain essential" for symmetry to produce a conservation law.
- **Hypotheses/scope/limits:** discrete Ising spin dynamics; energy generated by local look-up; not general CA conservation-law inference.
- **Round-11 relevance:** prior for Noether-like analysis in discrete systems; supports caution that a CA "Noether theorem" is not a new idea.

### R11-S42 — Fukś, Probabilistic cellular automata with conserved quantities
- **Citation/version:** H. Fukś, *Probabilistic cellular automata with conserved quantities*, arXiv:nlin/0305051v1 (27 May 2003); published in Nonlinearity **17**(1) (2004), DOI 10.1088/0951-7715/17/1/010.
- **URL:** https://arxiv.org/abs/nlin/0305051
- **Read:** Direct (full arXiv PDF: abstract, intro, Propositions 1–4, current-conservation section).
- **Exact statements used:** Abstract: extends conservation laws to probabilistic CA; local function for conservative PCA satisfies conditions analogous to deterministic CA; conservation condition written as current conservation law; for deterministic nearest-neighbor CA the current can be computed exactly. Prop. 1: PCA rule conservative iff sum of local expectations equals sum of states for all configurations; Prop. 2: number-conserving rule iff `f(x1…xn)=x1 + Σ_{k=1}^{n−1}[f(0^k,x2,…,x_{n−k+1})−f(0^k,x1,…,x_{n−k})]`; Prop. 4: current divergence form `f(x1…xn)−x_{c1+1}=J(x1…x_{n−1})−J(x2…x_n)`, discrete analogue of `∂ρ/∂t=−∂j/∂x`.
- **Hypotheses/scope/limits:** Bernoulli/product-measure expectation conservation; 1D finite-range binary PCA; not particle charge inference from collision tables.
- **Round-11 relevance:** prior for current conservation laws and exact local conservation conditions in CA; base for "conserved-law inference" prior.

### R11-S43 — Pivato, Conservation laws in cellular automata
- **Citation/version:** M. Pivato, *Conservation Laws in Cellular Automata*, Nonlinearity **15**(6):1781–1793 (2002), DOI 10.1088/0951-7715/15/6/305; arXiv:math/0111014v2 (28 Aug 2002).
- **URL:** https://arxiv.org/abs/math/0111014
- **Read:** Direct (full arXiv PDF: abstract, Proposition 3, Theorem 6, Proposition 9, Corollary 10, Propositions 11–12).
- **Exact statements used:** Abstract: characterizes additive conservation laws φ (sum over cells constant) in several ways with theoretical consequences and practical tests, and provides a method for constructing all 1D CA exhibiting a given conservation law. **Prop. 3**: φ conserved iff for all finite `a,c` differing in one site, `Σφ F(c) − Σφ F(a) = φ(c)−φ(a)`. **Theorem 6**: nonnegative φ conserved iff for all a, finite W, `Σφ(a)|_{int[W]} ≤ Σφ(a′)|_W ≤ Σφ(a)|_{cl[W]}`. **Prop. 9**: equivalence of conservation with vanishing expected time derivative under every shift-invariant measure on periodic/torus configurations (5 equivalent conditions, finite linear system). **Cor. 10**: sum rule over all `A^B` blocks. **Prop. 11**: every `Z`-CA with an `N`-valued conserved φ has a particle displacement representation (PDR) via flux function; **Prop. 12** gives local flux/current properties.
- **Hypotheses/scope/limits:** additive/summable conservation laws; discrete abelian group; finite-support or periodic; real/integer conserved quantities; not non-additive invariants, not particle collision charge inference directly.
- **Round-11 relevance:** **strongest prior** for exact finite tests, linear-equation checks, and systematic construction of CA with a given additive conservation law. Round-11 "infer conserved quantities from collision table" must state what it adds beyond Pivato's finite linear tests and Sausedo-Solorio's Rule-110 charge.

### R11-S44 — Kari, Taati, Conservation laws and invariant measures in surjective cellular automata
- **Citation/version:** J. Kari, S. Taati, *Conservation Laws and Invariant Measures in Surjective Cellular Automata*, DMTCS Proc. AP (AUTOMATA 2011), pp. 113–122 (2012), DOI 10.46298/dmtcs.2968.
- **URL:** https://dmtcs.episciences.org/2968/pdf
- **Read:** Direct (full DMTCS PDF: abstract, Theorems 1–3, Corollary 4).
- **Exact statements used:** **Theorem 1**: for 1D surjective CA over `S={s1…sn}` and positive `p_i` summing to 1, the Bernoulli measure π(si)=p_i is invariant iff Φ conserves additive quantity `μ(si)=−log p_i`. **Theorem 2**: in any dimension, for surjective CA and additive quantity μ on finite interaction window W, Φ conserves μ iff Φ maps the set of translation-invariant Gibbs measures `Gσ(μ)` onto itself (equivalently some element maps into it; proof to appear in [KT]). **Theorem 3** ([FKTar]): strongly transitive CA has no non-trivial additive conserved quantities. **Corollary 4**: for strongly transitive CA, uniform Bernoulli measure is the only translation-invariant Gibbs measure invariant under Φ.
- **Hypotheses/scope/limits:** surjective CA; additive quantities with finite interaction window; Gibbs/Bernoulli/Markov measures; no explicit particle collision table or Rule 110.
- **Round-11 relevance:** prior linking additive conserved quantities to invariant measures and ruling out nontrivial additive laws for strongly transitive CA; relevant negative constraint for conserved-law inference.

### R11-S45 — Hattori, Takesue, Additive conserved quantities in discrete-time lattice dynamical systems
- **Citation/version:** T. Hattori, S. Takesue, *Additive conserved quantities in discrete-time lattice dynamical systems*, Physica D **49**(3):295–322 (1991), DOI 10.1016/0167-2789(91)90150-8.
- **Read:** Reported (Crossref metadata only; content used only as quoted in R11-S40, R11-S42, R11-S44).
- **Exact statements used:** Reported via Boykett (`R11-S40`): Hattori–Takesue equation for additive conservation laws in 1D CA and null-space matrix method; via Fukś (`R11-S42`): conditions for existence of additive conserved quantities and a table of additive invariants for Wolfram's elementary CA rules. No theorem number attributed.
- **Round-11 relevance:** canonical prior for additive invariants and their exact linear characterization in CA; strongly pre-empts "new general method to find additive CA invariants".

### R11-S46 — Formenti, Kari, Taati, On the hierarchy of conservation laws in a cellular automaton
- **Citation/version:** E. Formenti, J. Kari, S. Taati, *On the hierarchy of conservation laws in a cellular automaton*, Natural Computing **10**:1275–1294 (2010/2011), DOI 10.1007/s11047-010-9222-0.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only; referenced by R11-S44 as `[FKTar]` for Theorem 3 (strongly transitive CA has only trivial additive conservation laws). No theorem number attributed beyond that quoted reference.
- **Round-11 relevance:** prior for hierarchy/limits of conservation laws in CA.

### R11-S47 — Imai, Martin, Simulations between triangular and hexagonal number-conserving cellular automata
- **Citation/version:** K. Imai, B. Martin, *Simulations between triangular and hexagonal number-conserving cellular automata*, arXiv:0809.0355v1 (2 Sep 2008), 12 pp.
- **URL:** https://arxiv.org/abs/0809.0355
- **Read:** Direct (full arXiv PDF: abstract, definitions, necessary flow-decomposition conditions).
- **Exact statements used:** Abstract: number-conserving CA (states integers, sum of all cells constant) as modelization of physical mass/energy conservation; gives necessary condition for triangular/hexagonal CA to be number-conserving: local transition function expressed as sum of arity-two flow functions; uses flow functions to construct simulations between hexagonal and triangular NCCA. Intro cites Boccara et al. on circular configurations and Durand et al. on 2D boundaries.
- **Hypotheses/scope/limits:** 2D triangular/hexagonal lattice, rotation/permutation symmetry; local flow decomposition; not 1D Rule 110/54.
- **Round-11 relevance:** prior for exact flow/current decomposition and number conservation in 2D CA.

### R11-S48 — Kohyama, Cellular automata with particle conservation
- **Citation/version:** T. Kohyama, *Cellular Automata with Particle Conservation*, Prog. Theor. Phys. **81**(1):47–59 (1989), DOI 10.1143/PTP.81.47.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: CA with particle conservation.
- **Round-11 relevance:** early prior for particle-conserving CA; not used for exact claims.

### R11-S49 — Takesue, Nonequilibrium phase transition of elementary cellular automata with a single conserved quantity
- **Citation/version:** S. Takesue, *Nonequilibrium Phase Transition of Elementary Cellular Automata with a Single Conserved Quantity*, in *Cellular Automata — Simplicity Behind Complexity*, InTech (2011), DOI 10.5772/15768.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only.
- **Round-11 relevance:** prior for ECA with a single conserved quantity and phase transitions; not used for exact claims.

### R11-S50 — Taati, Conservation laws in cellular automata
- **Citation/version:** S. Taati, *Conservation Laws in Cellular Automata*, in *Handbook of Natural Computing*, Springer, pp. 259–286 (2012), DOI 10.1007/978-3-540-92910-9_8.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: handbook survey of conservation laws in CA.
- **Round-11 relevance:** confirms conservation-law theory for CA is an established survey-level topic.

### R11-S51 — Boccara, Fukś, Cellular automaton rules conserving the number of active sites
- **Citation/version:** N. Boccara, H. Fukś, *Cellular automaton rules conserving the number of active sites*, J. Phys. A: Math. Gen. **31**(28):6007–6018 (1998), DOI 10.1088/0305-4470/31/28/014.
- **Read:** Reported (Crossref metadata only; cited in R11-S44).
- **Exact statements used:** title/venue only: characterization of number/active-site-conserving 1D CA.
- **Round-11 relevance:** classic prior for exact 1D number-conservation conditions.

### R11-S52 — Boccara, Fukś, Motion representation of one-dimensional cellular automaton rules
- **Citation/version:** N. Boccara, H. Fukś, *Motion Representation of One-Dimensional Cellular Automaton Rules*, Int. J. Mod. Phys. C **17**(11):1605–1611 (2006), DOI 10.1142/S0129183106010029.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: motion/displacement representation of 1D CA and its relation to conservation.
- **Round-11 relevance:** prior to any "particle displacement representation" novelty; pairs with Pivato Prop. 11.

### R11-S53 — Boccara, Eventually number-conserving cellular automata
- **Citation/version:** N. Boccara, *Eventually Number-Conserving Cellular Automata*, Int. J. Mod. Phys. C **18**(1):35–42 (2007), DOI 10.1142/S0129183107010310.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only.
- **Round-11 relevance:** prior for number conservation after transients; context for conserved-law inference caveats.

---

## Topic 5 — Emergent particle physics from CA, CA continuum/field-theory analogies, discrete spacetime and computational irreducibility

### R11-S54 — Wetterich, Fermion picture for cellular automata
- **Citation/version:** C. Wetterich, *Fermion picture for cellular automata*, arXiv:2203.14081v2 (7 Dec 2022), 71 pp. (submitted 26 Mar 2022; arXiv abs page lists no journal reference). Crossref also lists a same-author paper *Fermionic quantum field theories as probabilistic cellular automata*, Phys. Rev. D **105**(7):074502 (2022), DOI 10.1103/PhysRevD.105.074502; whether that is the journal version of this arXiv preprint was not verified, so they are not conflated here.
- **URL:** https://arxiv.org/abs/2203.14081
- **Read:** Direct (full arXiv PDF: abstract, table of contents, intro/outline).
- **Exact statements used:** Abstract: many CA admit a fermionic particle interpretation; reversible automata on space-lattices with local updating can be described by a partition function/Grassmann functional integral for interacting fermions; large classes of automata equivalent to discretized fermionic QFTs with interactions, including 2D relativistic Thirring/Gross–Neveu models, abelian/non-abelian continuous symmetries, local gauge symmetries, spinor gravity; probabilistic CA described by quantum formalism/wave functions/density matrices; continuum limit for a quantum particle in a potential in 1D performed explicitly. Sections: "Fermion picture for updating", "Local updatings", "Symmetries", "Alternation of propagation and scattering", "Cellular automata for local gauge theories", "Discrete spinor gravity".
- **Hypotheses/scope/limits:** probabilistic fermionic CA with Grassmann integral representation; continuum limit requires probabilistic description and smoothness; not deterministic ECA particle discovery.
- **Round-11 relevance:** strong prior for "emergent particle physics / fermionic QFT from CA". Any claim that deriving effective particles/QFT from CA is new would be refuted; Round 11 must stay at exact finite classical CA particle-automaton/certificate level.

### R11-S55 — Wetterich, Cellular automaton for spinor gravity in four dimensions
- **Citation/version:** C. Wetterich, *Cellular automaton for spinor gravity in four dimensions*, arXiv:2211.09002v2 (28 Apr 2023); published in J. Phys.: Conf. Ser. **2533**:012016 (2023), DOI 10.1088/1742-6596/2533/1/012016.
- **URL:** https://arxiv.org/abs/2211.09002
- **Read:** Direct (full arXiv PDF: abstract, intro, Eq. (1)–(2)).
- **Exact statements used:** Abstract: certain fermionic QFTs equivalent to probabilistic cellular automata with fermionic occupation bits; constructs 4D discrete spinor gravity automaton; local Lorentz symmetry exact on the discrete level and diffeomorphism symmetry emerges in the naive continuum limit; coarse graining of probabilistic information yields many configurations with probabilities; discrete one-to-one updating fails on coarse-grained level. Eq. (1)–(2): unique-jump evolution operator with one 1 per row/column.
- **Hypotheses/scope/limits:** probabilistic QFT-equivalent automaton; continuum limit naive/probabilistic; not classical deterministic ECA.
- **Round-11 relevance:** prior for discrete Lorentz symmetry and emergent diffeomorphism in CA/QFT analogies; not a Rule-110 or particle-automaton result.

### R11-S56 — Topa, Fermionic quantum field theories as probabilistic cellular automata in three dimensions
- **Citation/version:** P. S. Topa, *Fermionic quantum field theories as probabilistic cellular automata in three dimensions*, arXiv:2609.14749v1 (13 Sep 2026), preprint (independent researcher; no journal reference found).
- **URL:** https://arxiv.org/abs/2609.14749
- **Read:** Direct (full arXiv PDF: abstract and opening).
- **Exact statements used (abstract):** constructs a layered 3D automaton ("coincube") whose conversion blocks form the real quaternion representation of `Cl(0,3)`, controlled by binary environment fields ("fresh tape"); claims exact unitary step operator, single-carrier excitation is a Weyl fermion with isotropic leading cone, exact media-mediated interaction law, and charted obstructions; postselected amplitudes positivity left open.
- **Hypotheses/scope/limits:** preprint; independent; claims not independently verified/reproduced; no peer review; not classical deterministic ECA.
- **Round-11 relevance:** additional prior showing "emergent Weyl fermion/field theory from CA" is an active, claimed result; do not claim new emergent-physics framework.

### R11-S57 — Vichniac, Simulating physics with cellular automata
- **Citation/version:** G. Y. Vichniac, *Simulating physics with cellular automata*, Physica D **10**(1–2):96–116 (1984), DOI 10.1016/0167-2789(84)90253-7.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: classic CA simulation of physics.
- **Round-11 relevance:** historical prior for CA as physics models.

### R11-S58 — Margolus, Physics-like models of computation
- **Citation/version:** N. Margolus, *Physics-like models of computation*, Physica D **10**(1–2):81–95 (1984), DOI 10.1016/0167-2789(84)90252-5.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: reversible/block physics-like CA models.
- **Round-11 relevance:** historical prior for physics-like CA and block computation.

### R11-S59 — Frisch, Hasslacher, Pomeau, Lattice-gas automata for the Navier-Stokes equation
- **Citation/version:** U. Frisch, B. Hasslacher, Y. Pomeau, *Lattice-Gas Automata for the Navier-Stokes Equation*, Phys. Rev. Lett. **56**(14):1505–1508 (1986), DOI 10.1103/PhysRevLett.56.1505.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: lattice-gas CA reproducing Navier–Stokes hydrodynamics.
- **Round-11 relevance:** canonical prior for emergent continuum laws from CA.

### R11-S60 — Fredkin, An informational process based on reversible universal cellular automata
- **Citation/version:** E. Fredkin, *An informational process based on reversible universal cellular automata*, Physica D **45**(1–3):254–270 (1990), DOI 10.1016/0167-2789(90)90186-S.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: digital-mechanics/reversible universal CA programme.
- **Round-11 relevance:** historical prior for digital physics narratives.

### R11-S61 — Zuse, Rechnender Raum
- **Citation/version:** K. Zuse, *Rechnender Raum*, Friedrich Vieweg & Sohn (1969), DOI 10.1007/978-3-663-02723-2; English translation *Calculating Space (Rechnender Raum)*, in *A Computable Universe*, World Scientific (2012), DOI 10.1142/9789814374309_0036.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: earliest computing-space/CA physics proposal.
- **Round-11 relevance:** historical prior for discrete/computational spacetime.

### R11-S62 — Toffoli, Margolus, Invertible cellular automata: a review
- **Citation/version:** T. Toffoli, N. H. Margolus, *Invertible cellular automata: A review*, Physica D **45**(1–3):229–253 (1990), DOI 10.1016/0167-2789(90)90185-R.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: reversible CA review (block/partitioned rules, simulation).
- **Round-11 relevance:** prior for reversible/block CA simulation and information-lossless dynamics.

### R11-S63 — Toffoli, Margolus, Cellular Automata Machines
- **Citation/version:** T. Toffoli, N. Margolus, *Cellular Automata Machines: A New Environment for Modeling*, MIT Press (1987), DOI 10.7551/mitpress/1763.001.0001.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: classic CA modeling/simulation environment (incl. Margolus neighbourhood).
- **Round-11 relevance:** prior for CA programming/simulation environments and block updates.

### R11-S64 — Moore, Unpredictability and undecidability in dynamical systems
- **Citation/version:** C. Moore, *Unpredictability and undecidability in dynamical systems*, Phys. Rev. Lett. **64**(20):2354–2357 (1990), DOI 10.1103/PhysRevLett.64.2354.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: undecidability/unpredictability in generalized shifts/CA.
- **Round-11 relevance:** prior for computational irreducibility/undecidability constraints on long-horizon prediction.

### R11-S65 — Moore, Generalized shifts: unpredictability and undecidability in dynamical systems
- **Citation/version:** C. Moore, *Generalized shifts: unpredictability and undecidability in dynamical systems*, Nonlinearity **4**(2):199–230 (1991), DOI 10.1088/0951-7715/4/2/002.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only.
- **Round-11 relevance:** same as R11-S64; prior for undecidability/unpredictability.

### R11-S66 — Israeli, Goldenfeld, Computational irreducibility and the predictability of complex physical systems
- **Citation/version:** N. Israeli, N. Goldenfeld, *Computational Irreducibility and the Predictability of Complex Physical Systems*, Phys. Rev. Lett. **92**(7):074105 (2004), DOI 10.1103/PhysRevLett.92.074105.
- **Read:** Reported (Crossref metadata only; the authors' 2006 PRE full text is reused as R9-S01).
- **Exact statements used:** title/venue only; the 2006 companion (`R9-S01`) defines exact coarse-graining `P A^N = B P_3` and claims predictable coarse-grained behavior even for computationally irreducible micro dynamics.
- **Round-11 relevance:** prior for the claim that coarse-grained/large-scale behavior can be predictable even when micro prediction is irreducible; constrains long-horizon prediction claims.

### R11-S67 — Gorard, The Slowdown Theorem: a lower bound for computational irreducibility in physical systems
- **Citation/version:** J. Gorard, *The Slowdown Theorem: A Lower Bound for Computational Irreducibility in Physical Systems*, Complex Systems **27**(2):177–186 (2018), DOI 10.25088/ComplexSystems.27.2.177.
- **Read:** Reported (Crossref metadata only).
- **Exact statements used:** title/venue only: claimed lower bound for computational irreducibility.
- **Round-11 relevance:** prior context for long-horizon prediction limits; not used as sole evidence for any theorem.

---

## Reused prior audited entries (not counted in the 67 new entries)

These were audited in earlier rounds and are relied on here without re-fetch; consult the named ledger for exact quotes/theorem numbers and verification status.

- **Rule-110 universality/ether/glider catalog:** `R9-S19` Cook 2004 (Direct; ether p=14, temporal period 7; "all of the known gliders" Fig. 4; periods/widths/slopes Fig. 5; glider system; no numbered theorem); `R8B-S03` Cook 2009 (Direct; concrete cyclic-tag/TM compilation with periodic left/right words); `R9-S20` Martínez et al. 2007 (Direct; glider phases `fi_1`/de Bruijn regular language); `R8B-S08` Martínez et al. 2016 (Direct; Rule-110 collider on rings); `R8B-S01` Neary–Woods 2006 (Direct; **Theorem 1**: Rule-110 prediction is logspace-complete for P with `t` unary, bounded initial configuration).
- **Rule-54 particles/ethers/collisions:** `R9-S22` Martínez et al. 2014 (Direct; tiles, gliders, de Bruijn/subset diagram, §3.4.2 abstract machine, regular-expression encodings); `R9-S23` Redeker 2010 (Direct; gliders and ether in Rule 54); `R9-S24` Redeker 2017 (Direct; particle interaction language, **Theorem 1 (Particle Collisions)**: relative motion iff `nm' ≷ mn'`, `nm'` possible interactions); `R9-S25` Redeker 2013 (Direct; flexible-time/achronal slicings); `R9-S59` Buča–Klobas–Prosen 2021 (Direct abstract/sections; Rule 54 exactly solvable review with solitons/quasiparticles); `R9-S21` Martínez et al. 2012 (Direct; soliton collisions Rules 54/110).
- **Rule-184/traffic particles:** `R9-S30` Evans–Rajewsky–Speer 1999 (Direct; `p=1` ASEP = Rule 184); `R9-S31` Awazu 1999 (Direct; Rule184++C, 16 particle types); `R9-S32` Fukś–Boccara 1998 (Direct; generalized deterministic traffic rules, `R_{1,1}`=Rule 184); `R9-S33` Nagel–Schreckenberg 1992 (Abstract/metadata); `R9-S34` Takahashi–Satsuma 1990 (Abstract/metadata; soliton CA, infinitely many conserved quantities).
- **Computational mechanics/local causal states/automatic filters:** `R9-S07` Shalizi–Crutchfield 2001 (Direct; causal-state minimality/uniqueness Thms 1–4); `R9-S08` Shalizi 2001 thesis (Direct; Ch. 9 Def. 31 particle, Def. 33 structural complexity, §9.2.2 domain-transducer view; Ch. 10 Def. 41 local causal state, Thms 18–20, ECA 54/110); `R9-S09` Crutchfield–Hanson 1993 (Direct; regular domains, minimal domain filter App. B); `R9-S10` Hanson–Crutchfield 1997 (Direct; ECA 54 particles α,β,γ±, space-time machine/path automaton §4.1, Table 1 interactions); `R9-S11` Hordijk–Shalizi–Crutchfield 2001 (Direct; particle/intrinsic periodicity/structural complexity Defs 1–3, **Theorem 1** Hordijk's Rule, ECA 110 β/κ bound 3); `R9-S12` McTague–Crutchfield 2006 (Direct; automated multi-regular filters, coarsest compatible refinement); `R9-S13` Shalizi et al. 2006 (Direct; local sensitivity/local statistical complexity filters and causal-state reconstruction on ECA 110/54); `R9-S14` Rupe–Crutchfield 2018 (Direct; local causal states, pure domain fields, coherent structures); `R9-S15` Rupe–Crutchfield 2018b (Direct; invariant sets, additive subdynamics, lightcone-shape dependence); `R9-S16` Rupe–Crutchfield 2020 (Direct; spacetime autoencoders).
- **Automatic glider detection/filtering:** `R9-S17` Wuensche 1999 (Direct; input-entropy variance classification, DDLab glider filtering); `R9-S18` Seck-Tuoh-Mora et al. 2023 (Direct; mean-field random-perturbation glider detection without evolution); `R9-S29` Delacourt–Pivato 2009 (Direct; automated 2D defect-dynamics search).
- **Defects/domain boundaries:** `R9-S27` Pivato 2007 (Direct; defect particle kinematics, Thms 2.1, 3.3, Cor. 3.6, Props 4.1/4.2, undecidability consequences); `R9-S28` Pivato 2005 (Direct; spectral domain boundaries, ECA 54/110/184 examples).
- **CA renormalization/coarse-graining:** `R9-S01` Israeli–Goldenfeld 2006 (Direct; Eq. (5) `P A_N = B P_3`, exact commutation; 240/256 ECA); `R9-S02` Edlund–Nilsson Jacobi 2010 (Direct; PCA RG, Eq. (5), 21 fixed points, instability under noise); `R9-S03` Song–Grochow 2020 (Direct; complete backtracking, 56 new coarse-grainings, N≤7); `R9-S05` Costa–de Melo 2019 (Direct; coarse-graining partitioned CA to stochastic macro); `R9-S35`/`R9-S36` Bulking I/II (Bulking II Direct; `P̃CS` transforms `<m,τ,T,s>`, quasi-orders; no moving shear); `R9-S38` Theyssier 2022 (Direct; simulation/universality caveats); `R9-S40` Epperlein 2017 (Direct; 83 topological conjugacy classes of ECA); `R9-S41` Kari–Jalonen 2020 (Direct; conjugacy undecidability); `R9-S42` Vispoel et al. 2022 (Direct; CA classification review).
- **Causal emergence and macro-selection:** `R9-S46` Hoel et al. 2013 (Direct; EI/CE); `R9-S47` Hoel et al. 2016 (Abstract/metadata); `R9-S48` Rosas et al. 2020 (Direct; unique information, downward causation, causal decoupling); `R9-S49` Barnett–Seth 2023 (Direct; dynamical independence via transfer entropy; deterministic CA §4.1); `R9-S50` Varley 2020 (Direct preprint; spectral-clustering CE across ECA scales, Rule 110 causal reduction 0.94, no clear Wolfram-class relation); `R9-S51` Balduzzi 2011 (Direct; excess information, Game-of-Life glider); `R9-S55` Griebenow et al. 2019 (Direct; spectral clustering for CE).
- **Additive CA algebra and complexity:** `R8A-S01` Martin–Odlyzko–Wolfram 1984 (Direct; dipolynomial/Frobenius analysis on rings, Theorems 3.1–4.8); `R8B-S04` Lindgren–Nordahl 1990 (Direct; universal q-ary CA with periodic background; binary radius-1 impossible from quiescent seed; Rule 110 requires periodic background).
- **Simulation baselines:** `R5-S32` Gosper 1984 (Reported; HashLife memoized quadtree); `R5-S33` Natal–Al-saadi 2025 (Direct abstract; self-composition simulation, `O(n²/log n)` time / `O(n²(log n)³)` space vs `O(n²)` naïve).
- **Quantum/field analogies and discrete spacetime:** `R10-S04` Arrighi–Facchini–Forets 2014 (Direct; discrete Lorentz covariance for QW/QCA, rational boosts, 1+1D integral obstruction); `R10-S74` 't Hooft 2016 (Reported; CA interpretation of QM); `R10-S62`–`R10-S75` causal sets/discrete Lorentz (Malament, Bombelli–Henson–Sorkin, Dowker–Sorkin, Surya, Schild, Grimmer; mixed direct/reported as recorded in Round 10); `R10-S19`/`R10-S20` Bialynicki-Birula/Meyer (Direct; QCA→Weyl/Dirac); `R10-S08`–`R10-S11` D'Ariano/Bisio QCA derivations (Direct).
- **Rule 54 space-like dynamics:** `sources/lane4_sources.md` entry for Klobas–Prosen 2020, *Space-like dynamics in a reversible cellular automaton*, SciPost Phys. Core **2**:010, DOI 10.21468/SciPostPhysCore.2.2.010; arXiv:2004.01671 (not in the Round-9/10 ledgers).
- **Classical cites for conservation/long-horizon (reported via R9-S42 etc.):** Culik–Yu 1988 undecidability of CA classification schemes (quoted in `R9-S42` §3.1; see also `R9-S41` for conjugacy undecidability); Wolfram 1984 is now re-read directly as `R11-S01`.

---

## Cross-cutting search/fetch notes

1. **Search channels used:** Crossref works/DOI queries (title/author/abstract), Semantic Scholar metadata, OSTI biblio page, arXiv HTML/API queries (intermittently rate-limited), `curl` of arXiv PDFs, `content.wolfram.com` PDFs, `wolframscience.com/nks` HTML. OpenAlex budget was exhausted mid-session; arXiv search HTML/API returned 429 then 400 after burst queries (marked in findings).
2. **Queries with no relevant returns** (search-based absence, not proof): `"event-driven" AND "cellular automata"` (no CA particle event-driven simulator found), `"particle automaton"` (arXiv all-fields: 0 hits at one check), `"Rule 110" AND "invariant"` (no direct invariant paper), `"vacuum enumeration cellular automata"`, `"Rule 54 conserved charge soliton"`, `"glider simulator"`. Absence claims in findings are explicitly labelled search-based.
3. **Paywalls/blockers:** Elsevier/ScienceDirect, Springer chapters, World Scientific DOI pages, IOPscience, InTech chapters, APS abstracts were not full-text fetched; metadata/abstract only. `R11-S10` (Sausedo-Solorio) is the only critical prior for Rule-110 glider charge and is abstract-level; obtaining the full text is the top verification gap.
4. **Preprints/AI-assisted notes:** `R11-S15` (Prosen 2026) states generative-AI assistance; `R11-S16` (Paletta–Prosen 2026) and `R11-S56` (Topa 2026) are preprints/very recent; `R11-S37` has a placeholder DOI in its PDF header and a 2023/2025 version mismatch; `R11-S06` (Hughes 2012) is a preprint. These are marked and never sole basis for an uncontested theorem claim.
