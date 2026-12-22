# Lane W12 — Round 10 primary-source ledger (CA spacetime primitives → QCA, quantum theory, special relativity)

Narrative novelty verdicts: `sources/round10_findings.md`. Claim rows: `sources/round10_claims.tsv`.

**Legend.** **Direct** = definition/theorem/statement read in the primary text (arXiv PDF extracted by this lane via PyMuPDF; selected sections inspected). **Abstract/metadata** = only the official abstract/metadata was fetched. **Reported** = bibliographic record (Crossref / doi.org CSL JSON / reference list of an inspected source) without full-text inspection; never used as sole evidence for an exact theorem number. **Inference** = this lane's audit judgement; novelty verdicts are search-based, not proofs of absence. **Conditional** = depends on an unverified hypothesis.

**Validation note (Round 10).** No automated `source_check` tool is in this worker's allowlist. Verification used direct HTTPS fetch of arXiv abs pages and PDFs (`requests` + PyMuPDF text extraction), arXiv search HTML, `doi.org` CSL-JSON content negotiation, Crossref bibliographic queries, and (until its daily budget ran out) the OpenAlex API. Fetch blockers this session: the arXiv export API (`export.arxiv.org/api/query`) rate-limited repeatedly; OpenAlex returned HTTP 429 "Insufficient budget" mid-session; Crossref intermittently returned HTTP 429; Semantic Scholar intermittently returned HTTP 429. Those failures were worked around by direct arXiv `/abs` + `/pdf` fetches and `doi.org` CSL JSON. Publisher full texts behind paywalls (Elsevier, APS, Springer, Science, Nature) were **not** fetched; those items are marked **Reported** unless an arXiv version was fetched. One guessed DOI for Friedan 1982 (`10.1007/BF01415014`) resolved to an unrelated book review and was discarded; the Friedan citation is carried as **Reported** from the reference list of R10-S43. Crossref metadata renders Karsten–Smit co-author "Smit" as "Smith"; the original author is J. Smit.

**Counts.** 96 Round-10 bibliography entries: 78 **Direct** (full arXiv PDF fetched and inspected) and 18 **Reported** (bibliographic metadata / reference list only: R10-S33–S41, S46, S59–S62, S69–S70, S75, S91). Round-8/Round-9 entries reused without re-fetch (additive-CA rank/Frobenius, CA coarse-graining): see `sources/round9_sources.md` and `sources/round8_sources.md`; they are not counted here.

---

## Topic 1 — Quantum cellular automata: axioms, structure theorems, index/classification

### R10-S01 — Schumacher, Werner, Reversible quantum cellular automata
- **Citation/version:** B. Schumacher, R. F. Werner, *Reversible quantum cellular automata*, arXiv:quant-ph/0405174v1 (20 May 2004, 20 pp.; no journal reference found).
- **URL:** https://arxiv.org/abs/quant-ph/0405174
- **Read:** Direct (full PDF).
- **Exact statements used:** defines a QCA as an infinite quantum lattice system with discrete-time dynamics whose time step commutes with lattice translations and has strictly finite propagation speed (abstract); main structure theorem (Theorem 6, "Main Theorem", Sec. "Main Theorem"): every QCA is structurally reversible, obtained by two blockwise unitary operations in a generalized Margolus partitioning scheme; hence the inverse of a nearest-neighbour QCA is again a nearest-neighbour QCA; constructions from unitaries commuting with translates, quantized reversible classical CA, Clifford transformations on finite Weyl systems; quantum random walks appear as the single-particle sector of a quantum lattice gas automaton with local particle-number conservation (abstract).
- **Hypotheses/scope/limits:** infinite lattice; translation invariance; strict finite propagation speed; structural reversibility. No continuum limit, no dispersion theorem, no Lorentz covariance, no cost tuple.

### R10-S02 — Arrighi, Nesme, Werner, Unitarity plus causality implies localizability
- **Citation/version:** P. Arrighi, V. Nesme, R. F. Werner, *Unitarity plus causality implies localizability*, J. Comput. Syst. Sci. **77**(2):372–378 (2011), DOI 10.1016/j.jcss.2010.05.004; arXiv:0711.3975v3.
- **URL:** https://arxiv.org/abs/0711.3975
- **Read:** Direct (full PDF).
- **Exact statements used:** causality defined operationally: information can only be transmitted at a bounded speed (at most one graph edge per iteration) (abstract, Sec. I); Proposition 1 (Dual causality); Proposition 2 (Inverse causality); Theorem 1 (Local representation): a unitary causal operator decomposes into a product of local operators; Corollary 1 (Circuit representation); Theorem 2 (n-dimensional QCA): the axiomatic QCA definition admits a block-structured operational QCA description, and block-structured QCAs are general instances of the axiomatic definition.
- **Hypotheses/scope/limits:** countable graph with a quantum system at each node, finite configurations / slice Hilbert space, discrete time, causal unitary global evolution. No spacetime lattice metric, no Lorentz boost, no continuum limit.

### R10-S03 — Gross, Nesme, Vogts, Werner, Index theory of one dimensional quantum walks and cellular automata
- **Citation/version:** D. Gross, V. Nesme, H. Vogts, R. F. Werner, *Index theory of one dimensional quantum walks and cellular automata*, Commun. Math. Phys. **310**:419–454 (2012), DOI 10.1007/s00220-012-1423-1; arXiv:0910.3675.
- **URL:** https://arxiv.org/abs/0910.3675
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: defines net information-flow index for 1D QWs and QCAs; index is a complete characterization of piecewise gluing (two systems can be glued iff equal index) and of connected components under continuous deformation; QW index integer-valued, QCA index positive rationals; index is a group homomorphism under composition; trivial index iff realizable by partitioned unitaries, prototypes of non-trivial index are shifts. Theorem 3 and Theorem 9 (main theorem in the text).
- **Hypotheses/scope/limits:** 1D, translation-invariant, local unitary dynamics; no higher-dimensional classification, no continuum limit, no Born rule.

### R10-S04 — Arrighi, Facchini, Forets, Discrete Lorentz covariance for quantum walks and quantum cellular automata
- **Citation/version:** P. Arrighi, S. Facchini, M. Forets, *Discrete Lorentz covariance for quantum walks and quantum cellular automata*, New J. Phys. **16**:093007 (2014), DOI 10.1088/1367-2630/16/9/093007; arXiv:1404.4499v1.
- **URL:** https://arxiv.org/abs/1404.4499
- **Read:** Direct (full PDF).
- **Exact statements used:**
  - Sec. I: states that restricting to integral Lorentz matrices leaves "no non-trivial integral Lorentz transforms in (1+1)-dimensions" (citing A. Schild, Phys. Rev. 73, 414 (1948)); the paper instead allows a global rescaling to represent all Lorentz transforms with rational velocity; the discrete Lorentz transform maps each lattice point to an α×β lightlike rectangular spacetime patch (Fig. 1).
  - Sec. III B: explicit discrete transform ψ′_+(r′,l′) = ψ_+(r′/α, ⌊l′/β⌋ε)/√β, ψ′_-(r′,l′) = ψ_-(⌊r′/α⌋ε, l′/β)/√α, patch values set by Eq. (9) with m′ = m/√(αβ); norm preserved (Sec. III C).
  - Sec. III D: Dirac QW is covariant only to first order in ε; the second-order mismatch cannot be fixed even allowing arbitrary encodings (proof in Appendix A, "First-order-only covariance of the Dirac QW").
  - Sec. III E: defines local velocity v(r,l)=(|ψ_+|²−|ψ_-|²)/||ψ||² and proves the transformed local velocity obeys v′=(v+u)/(1+vu) with u=(α−β)/(α+β) (special-relativistic velocity addition).
  - Sec. IV: formal discrete Lorentz transform L_{α,β} via isometries E_α and parameter function m′=f_{α,β}(m) with f_{α′α,β′β}=f_{α′,β′}∘f_{α,β} and (⊕_α E_α′)E_α = E_{α′α}; covariance written as commutation E C_m = C_{m′} E (Eqs. 16–17); diagrammatic circuit-equivalence rules; non-homogeneous Lorentz transforms between non-inertial frames.
  - Sec. V–VI and Conclusions: introduces the Clock QW and Clock QCA which are exactly discrete Lorentz covariant (Clock QCA wire state space dimension 3); Dirac QW is only first-order covariant; effective internal dimension of Clock QW is observer-dependent; Clock QW has no continuum limit unless sampled, its decoupled form has Klein-Gordon continuum limit.
- **Hypotheses/scope/limits:** 1+1D discrete spacetime, regular lattice, homogeneous QW/QCA, rational-velocity boosts with integer α, β (global rescaling allowed). Does not treat 3+1D, does not treat Born rule, does not treat fermion doubling.

### R10-S05 — Bisio, D'Ariano, Perinotti, Special relativity in a discrete quantum universe
- **Citation/version:** A. Bisio, G. M. D'Ariano, P. Perinotti, *Special relativity in a discrete quantum universe*, Phys. Rev. A **94**:042120 (2016), DOI 10.1103/PhysRevA.94.042120; arXiv:1503.01017v3.
- **URL:** https://arxiv.org/abs/1503.01017
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. I: reports that the objection that a discrete spacetime cannot be Lorentz invariant "was disproved for d = 3 space dimensions in Ref. [7]", but "the minimum admissible boost would be huge: 0.866 times the speed of light". (Its reference [7] is printed as "A. Schild, Phys. Rev. 74 (1947)"; the DOI-verified Schild paper is Phys. Rev. **73**:414–415 (1948), see R10-S69 — citation-year/volume discrepancy noted.) Sec. II: QCA with locality (finite propagation speed), reversibility (unitary QW), homogeneity (Cayley graph of a group), isotropy; Weyl QW on the BCC lattice with dispersion relation Eq. (8). Sec. II/III: notes "the discreteness also doubles the particles, which is the well known phenomenon of Fermion doubling [16]" (four species, two left- and two right-handed). Sec. V (Methods, "NONLINEAR LORENTZ TRANSFORMATIONS FOR THE WEYL QUANTUM WALK"): splits Brillouin zone into four regions B_i (Eqs. 15–17); analytic diffeomorphism D^(i) from each massless shell Σ_i to the null light cone Γ_0 (Eqs. 18–19); L_β^(i) = D^-1 L_β D is a well-defined nonlinear representation of the Lorentz group on each region (Eq. 20); Dirac QW (direct sum + off-diagonal mass) has symmetry group a nonlinear representation of de Sitter SO(1,4) with infinite cosmological constant, rest mass as extra coordinate; in small wave-vector regime the group collapses to the usual linear Lorentz group; boosts involve rest mass.
- **Hypotheses/scope/limits:** discrete quantum theory as linear QCA/Weyl walk on Cayley graph (BCC), small wave-vector continuum regime; Lorentz covariance treated as approximate/nonlinear at the lattice scale. No claim of exact finite-lattice Lorentz covariance; no theorem about rational/null-coordinate boosts on Z^2.

### R10-S06 — Bisio, D'Ariano, Perinotti, Quantum walks, Weyl equation and the Lorentz group
- **Citation/version:** A. Bisio, G. M. D'Ariano, P. Perinotti, *Quantum walks, Weyl equation and the Lorentz group*, Found. Phys. **47**(8):1065–1076 (2017), DOI 10.1007/s10701-017-0086-3; arXiv:1707.08455.
- **URL:** https://arxiv.org/abs/1707.08455
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract and Sec. 1 + classification sections: identifies inertial frames with constants of motion of the Weyl walk; characterizes the full symmetry group of the Weyl walk as a nonlinear realization of a group which is the semidirect product of the Poincaré group and the group of dilations (diffeomorphic dilations of the null mass shell by the Poincaré group); notes Dirac-walk symmetry group includes a nonlinear representation of the de Sitter group SO(1,4) (Sec. conclusion).
- **Hypotheses/scope/limits:** Weyl walk on Z^3 (BCC Cayley embedding), homogeneity and isotropy; exact symmetry group of the dynamics, nonlinear in (ω,k). No finite-lattice boost matrix algebra, no velocity-addition theorem.

### R10-S07 — Bibeau-Delisle, Bisio, D'Ariano, Perinotti, Tosini, Doubly-special relativity from quantum cellular automata
- **Citation/version:** A. Bibeau-Delisle, A. Bisio, G. M. D'Ariano, P. Perinotti, A. Tosini, *Doubly-special relativity from quantum cellular automata*, EPL **109**:50003 (2015), DOI 10.1209/0295-5075/109/50003; arXiv:1310.6760.
- **URL:** https://arxiv.org/abs/1310.6760
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract + Secs. 1–3: 1D automaton spawning Dirac evolution in the small wave-vector/mass limit; requiring invariance of dispersion relations for boosted observers gives a nonlinear representation of the Lorentz group on (ω,k) space with an additional invariant at k=π/2 (and invariant energy scale ω_inv=π/2); group velocity v:=∂_k ω(k) analyzed (Fig. 1: increased group velocity near invariant point); spacetime reconstructed from (ω,k) is intrinsically quantum and exhibits relative locality.
- **Hypotheses/scope/limits:** 1+1D Dirac QCA dispersion; DSR-style deformed Lorentz group on the Brillouin zone; no lattice-position null-coordinate boost, no exact linear boost on Z^2.

### R10-S08 — D'Ariano, Perinotti, Derivation of the Dirac equation from principles of information processing
- **Citation/version:** G. M. D'Ariano, P. Perinotti, *Derivation of the Dirac equation from principles of information processing*, Phys. Rev. A **90**:062106 (2014), DOI 10.1103/PhysRevA.90.062106; arXiv:1306.1934v2.
- **URL:** https://arxiv.org/abs/1306.1934
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: Dirac equation in 3 space dimensions emerges from the large-scale dynamics of the minimal nontrivial QCA satisfying unitarity, locality, homogeneity, and discrete isotropy, without using the relativity principle; Dirac equation recovered for small wave-vector and inertial mass; Lorentz covariance distorted in the ultra-relativistic limit; dispersive Schrödinger equation for narrow-band states. Text: requirements 1) linearity, 2) unitarity, 3) locality, 4) homogeneity, 5) isotropy (Sec. II); unique Cayley graph satisfying requirements is BCC lattice (Sec. II); unique way to couple Weyl automata into Dirac automaton; Hamiltonians H_W = (1/√d) α·k + O(|k|²) (Eq. 60), H_D = (n/√d) α·k + mβ + O(|k|²) (Eq. 62/63); fidelity comparison to Dirac equation has diagonal error operator Δ(k) of order O(k^4 + N^{-1}k^2) (Sec. "quantitative study"); group velocity v_k = ∇_k ω(k).
- **Hypotheses/scope/limits:** free field, homogeneous/isotropic QCA on BCC, small wave-vector/mass limit; distortion of Lorentz covariance explicitly acknowledged; no claim of exact lattice Lorentz symmetry.

### R10-S09 — Bisio, D'Ariano, Perinotti, Tosini, Free quantum field theory from quantum cellular automata
- **Citation/version:** A. Bisio, G. M. D'Ariano, P. Perinotti, A. Tosini, *Free quantum field theory from quantum cellular automata: derivation of Weyl, Dirac and Maxwell quantum cellular automata*, Found. Phys. **45**(10):1137–1152 (2015), DOI 10.1007/s10701-015-9934-1; arXiv:1601.04832.
- **URL:** https://arxiv.org/abs/1601.04832
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: principles linearity, unitarity, locality, homogeneity, isotropy, minimality of dimension; automata theory derived from these, no Lorentz covariance or mechanical notions assumed; on Abelian Cayley graphs (Z^d) the automata recover Weyl, Dirac and Maxwell dynamics in the relativistic (small wave-vector) limit. Text Sec. III: unique QCAs on Cayley graphs of Z^d for d=3,2,1 satisfying the requirements with minimal internal dimension s=2 for non-trivial evolution; unique local coupling of Weyl automata into Dirac automaton; dispersion expansions H_A(k) = H_W(k)+O(|k|²) and H_D(k)=γ^0γ·k+mγ^0+O(m²)+O(|k|²) (Eqs. 24, 28 etc.).
- **Hypotheses/scope/limits:** free fields; Abelian Cayley graph embedding; uniqueness under stated isotropy/minimality in small wave-vector limit. Not a derivation of Hilbert/Born structure or of exact lattice Lorentz covariance.

### R10-S10 — Bisio, D'Ariano, Perinotti, Tosini, Weyl, Dirac and Maxwell quantum cellular automata (analytical solutions)
- **Citation/version:** A. Bisio, G. M. D'Ariano, P. Perinotti, A. Tosini, *Weyl, Dirac and Maxwell Quantum Cellular Automata: analitical solutions and phenomenological predictions of the Quantum Cellular Automata Theory of Free Fields*, Found. Phys. **45**(10):1203–1221 (2015), DOI 10.1007/s10701-015-9927-0; arXiv:1601.04842.
- **URL:** https://arxiv.org/abs/1601.04842
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: reviews elementary Weyl automaton and composite Dirac/Maxwell automata; momentum-space dispersive differential equation for narrow-band wave-packet dynamics; position-space discrete path-integral approach; phenomenology of free-field automaton and visible discreteness effects; distorted dispersion relation leading to deformed Lorentz covariance and ideal-gas thermodynamics effects.
- **Hypotheses/scope/limits:** free fields; perturbative small-k/narrow-band analysis; path-integral representation is discrete; no interaction theorem, no Born rule derivation.

### R10-S11 — D'Ariano, Perinotti, Quantum cellular automata and free quantum field theory
- **Citation/version:** G. M. D'Ariano, P. Perinotti, *Quantum cellular automata and free quantum field theory*, Front. Phys. **12**(1):120301 (2017), DOI 10.1007/s11467-016-0616-z; arXiv:1608.02004.
- **URL:** https://arxiv.org/abs/1608.02004
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: from unitarity, homogeneity, locality, isotropy; graph of the QCA is the Cayley graph of a finitely presented group; in the Abelian/Euclidean case automata recover Weyl, Dirac, Maxwell dynamics in the relativistic limit; heuristic Planck-scale discreteness. Text (Sec. II): interaction assumptions listed as 1) unitarity, 2) linearity, 3) homogeneity, 4) locality, 5) isotropy; uniqueness results for minimal internal dimension s=2 on Z^3, Z^2, Z (Eqs. and Sec. "The QCA theory of free fields").
- **Hypotheses/scope/limits:** free fields; same derivation as R10-S09 with fuller group-theoretic framing; no interacting/nonlinear theorem.

### R10-S12 — Farrelly, A review of quantum cellular automata
- **Citation/version:** T. Farrelly, *A review of quantum cellular automata*, Quantum **4**:368 (2020), DOI 10.22331/q-2020-11-30-368; arXiv:1904.13318v2 (58 pp.).
- **URL:** https://arxiv.org/abs/1904.13318
- **Read:** Direct (full PDF).
- **Exact statements used:** survey of QCA definitions, structure results, index theory (incl. GNVW), classification (Freedman–Hastings, Haah), Clifford/stabilizer QCAs, matrix-product-unitary ↔ QCA correspondence and bond-dimension discussion (Secs. on tensor networks: bond dimension equivalent to QCA, finite-bond-dimension translational-invariant unitary), QCA continuum limits and QFT simulation (Sec. "Quantum cellular automata and quantum field theory"), explicit statement that fermion doubling is a roadblock to continuum QFT (Sec. 7/8), statement that fixed-lattice constructions break Lorentz symmetry and attempts to define discrete Lorentz symmetry recovering the Lorentz group at low momentum (Dirac/Weyl QCAs).
- **Hypotheses/scope/limits:** review; no new theorems. Useful as prior map of the entire QCA landscape.

### R10-S13 — Arrighi, An overview of quantum cellular automata
- **Citation/version:** P. Arrighi, *An overview of Quantum Cellular Automata*, arXiv:1904.12956v1 (2019, 23 pp.; no journal reference verified).
- **URL:** https://arxiv.org/abs/1904.12956
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: QCA as arrays of finite-dimensional quantum systems with unitary causal translation-invariant global step; overview of structure results, computability/universality, quantum simulation; Sec. 4.1 Dirac QCA (PQCA) and its continuum recovery; mentions Lorentz-covariance attempts (Arrighi–Facchini–Forets) and continuum limit caveats.
- **Hypotheses/scope/limits:** overview; no new theorem.

### R10-S14 — Freedman, Hastings, Classification of quantum cellular automata
- **Citation/version:** M. Freedman, M. B. Hastings, *Classification of quantum cellular automata*, Commun. Math. Phys. **376**:1171–1222 (2020), DOI 10.1007/s00220-020-03735-y; arXiv:1902.10285v3.
- **URL:** https://arxiv.org/abs/1902.10285
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: 1D index theory; dimensional-reduction classification in higher dimensions by first homology modulo torsion; in 2D an extension including torsion fully classifies QCA at least in absence of fermionic degrees of freedom; complete 1D/2D classification by index theory not expected in higher dimensions; Theorem 2.3: Q := QCA/fdqc is an abelian group; Theorem 2.4 four-term exact sequence; Theorems 2.1/2.2/2.1A–C dimensional reduction.
- **Hypotheses/scope/limits:** strictly local QCAs on manifolds/lattices; bosonic (no fermionic degrees in 2D classification); no Lorentz/continuum content.

---

## Topic 2 — Quantum walks → Dirac/Weyl dynamics, symmetries, path-sum representations

### R10-S15 — Strauch, Relativistic quantum walks
- **Citation/version:** F. W. Strauch, *Relativistic quantum walks*, Phys. Rev. A **73**:054302 (2006), DOI 10.1103/PhysRevA.73.054302; arXiv:quant-ph/0508096v3.
- **URL:** https://arxiv.org/abs/quant-ph/0508096
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: pursues relation between 1D Dirac equation and quantum walks; time evolution of probability density of a quantum walker initially localized on a lattice is directly analogous to relativistic wave-packet spreading; analytic wave-packet solutions connect discrete- and continuous-time quantum walks.
- **Hypotheses/scope/limits:** 1+1D, free particle, analytic wavepackets; no lattice Lorentz covariance, no doubling no-go.

### R10-S16 — Bracken, Ellinas, Smyrnakis, Free Dirac evolution as a quantum random walk
- **Citation/version:** A. J. Bracken, D. Ellinas, I. Smyrnakis, *Free-Dirac-particle evolution as a quantum random walk*, Phys. Rev. A **75**:022322 (2007), DOI 10.1103/PhysRevA.75.022322; arXiv:quant-ph/0605195.
- **URL:** https://arxiv.org/abs/quant-ph/0605195
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: any positive-energy state of a free Dirac particle initially highly localized evolves by spreading at speeds close to c; Dirac evolution approximated arbitrarily closely by a quantum random walk with coin=spin and walker=position; initially entangled localized spin-position states evolve to asymptotic two-horned distributions; two horns travel apart at close to the speed of light.
- **Hypotheses/scope/limits:** 1+1D free Dirac; asymptotic localized states; no lattice covariance theorem.

### R10-S17 — Chandrashekar, Banerjee, Srikanth, Relationship between quantum walk and relativistic quantum mechanics
- **Citation/version:** C. M. Chandrashekar, S. Banerjee, R. Srikanth, *Relationship Between Quantum Walk and Relativistic Quantum Mechanics*, Phys. Rev. A **81**:062340 (2010), DOI 10.1103/PhysRevA.81.062340; arXiv:1003.4656v2.
- **URL:** https://arxiv.org/abs/1003.4656
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: similarities of decoupled/coupled discrete-time quantum walk with Klein-Gordon and Dirac equations; coin as spinor degree of freedom; decoupled DTQW transformed to Schrödinger form; coin makes walk reversible and produces Dirac-like structure ("relativistic causal structure as a consequence of conservation of information" — authors' interpretation); uses Lieb-Robinson bound to discuss causal structure, maximum speed, finite spread; 2D walk model.
- **Hypotheses/scope/limits:** free walk on line/2D, continuum analogy; Lieb-Robinson as causality argument; no exact lattice Lorentz covariance.

### R10-S18 — Karski et al., Quantum walk in position space with single optically trapped atoms
- **Citation/version:** M. Karski, L. Förster, J.-M. Choi, A. Steffen, W. Alt, D. Meschede, A. Widera, *Quantum Walk in Position Space with Single Optically Trapped Atoms*, Science **325**:174 (2009), DOI 10.1126/science.1174436; arXiv:0907.1565.
- **URL:** https://arxiv.org/abs/0907.1565
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract + main text: experimental implementation of a quantum walk on the line with single neutral atoms using spin-dependent optical lattice; site-resolved fluorescence imaging/local tomography; spatial coherence demonstrated; quantum-to-classical transition observed; mentions QCA as application direction.
- **Hypotheses/scope/limits:** experiment; no continuum/relativity theorem.

### R10-S19 — Bialynicki-Birula, Dirac and Weyl equations on a lattice as quantum cellular automata
- **Citation/version:** I. Bialynicki-Birula, *Dirac and Weyl Equations on a Lattice as Quantum Cellular Automata*, Phys. Rev. D **49**:6920–6927 (1994), DOI 10.1103/PhysRevD.49.6920; arXiv:hep-th/9304070.
- **URL:** https://arxiv.org/abs/hep-th/9304070
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: a discretized time evolution of the Dirac-particle wave function on a cubic lattice is represented by a simple QCA where the updated value at a site depends only on nearest sites; evolution is unitary and preserves chiral symmetry; "Every local and unitary automaton on a cubic lattice, under some natural assumptions, leads in the continuum limit to the Weyl equation"; sum over histories evaluated and connected with path integrals and lattice fermion theories.
- **Hypotheses/scope/limits:** cubic lattice, nearest-site local unitary two-component automata, continuum limit; no exact lattice Lorentz covariance; no exact finite-volume doubling theorem.

### R10-S20 — Meyer, From quantum cellular automata to quantum lattice gases
- **Citation/version:** D. A. Meyer, *From quantum cellular automata to quantum lattice gases*, J. Stat. Phys. **85**:551–574 (1996), DOI 10.1007/BF02199356; arXiv:quant-ph/9604003.
- **URL:** https://arxiv.org/abs/quant-ph/9604003
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: proves there can be no nontrivial, homogeneous, local, unitary, scalar cellular automaton in one dimension; weakens homogeneity to partitioning cellular automata and finds a one-parameter family interpreted as a one-particle quantum automaton; reformulates as two-component CA and demonstrates it limits to the Dirac equation; defines quantum lattice gas for multiple interacting particles.
- **Hypotheses/scope/limits:** 1D, homogeneous/local unitary scalar CA impossibility; partitioning CA and two-component QW; no continuum rigor theorem beyond demonstrated limit.

### R10-S21 — Mlodinow, Brun, Discrete spacetime, quantum walks and relativistic wave equations
- **Citation/version:** L. Mlodinow, T. A. Brun, *Discrete spacetime, quantum walks and relativistic wave equations*, Phys. Rev. A **97**:042131 (2018), DOI 10.1103/PhysRevA.97.042131; arXiv:1802.03910v1.
- **URL:** https://arxiv.org/abs/1802.03910
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: 3D walk defined as product of three coined 1D walks with projection operators associated to forward/backward directions; requiring no preferred axis/direction (parity and axis-swapping rotation symmetry) forces the continuum limit to be fully Lorentz invariant; massive case necessitates antimatter / four-dimensional internal space; coin flip operation generated by parity on internal coin space, differences of projectors anticommute; leading correction to continuum and possibility of experimental distinction from Dirac equation.
- **Hypotheses/scope/limits:** 3D cubic lattice product walk, symmetry requirement; continuum limit; leading correction discussed, not exact remainder bound.

### R10-S22 — Di Molfetta, Brachet, Debbasch, Quantum walks in artificial electric and gravitational fields
- **Citation/version:** G. Di Molfetta, M. Brachet, F. Debbasch, *Quantum Walks in artificial electric and gravitational Fields*, Physica A **397**:157–168 (2014), DOI 10.1016/j.physa.2013.11.036; arXiv:1309.4923.
- **URL:** https://arxiv.org/abs/1309.4923
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: continuous limit of QWs on the line revisited; in all but one case the limit coincides with dynamics of a Dirac fermion coupled to artificial electric and/or relativistic gravitational fields; numerical simulations.
- **Hypotheses/scope/limits:** 1+1D QW continuum limit; no lattice covariance theorem.

### R10-S23 — Arnault, Di Molfetta, Brachet, Debbasch, Quantum walks and non-Abelian discrete gauge theory
- **Citation/version:** P. Arnault, G. Di Molfetta, M. Brachet, F. Debbasch, *Quantum walks and non-Abelian discrete gauge theory*, Phys. Rev. A **94**:012335 (2016), DOI 10.1103/PhysRevA.94.012335; arXiv:1605.01605.
- **URL:** https://arxiv.org/abs/1605.01605
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: family of DTQWs on the line with exact discrete U(N) gauge invariance; continuous limit coincides with Dirac fermion coupled to U(N) gauge fields in 2D spacetime when it exists; discrete curvature constructed.
- **Hypotheses/scope/limits:** 1+1D, U(N) gauge; continuum limit existence; no lattice Lorentz covariance.

### R10-S24 — Di Molfetta, Pérez, Quantum walks as simulators of neutrino oscillations in vacuum and matter
- **Citation/version:** G. Di Molfetta, A. Pérez, *Quantum walks as simulators of neutrino oscillations in a vacuum and matter*, New J. Phys. **18**:103038 (2016), DOI 10.1088/1367-2630/18/10/103038; arXiv:1607.00529.
- **URL:** https://arxiv.org/abs/1607.00529
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: simulation of Dirac neutrino oscillations using quantum walks in vacuum and matter; continuum limit reproduces coupled Dirac equations describing flavor oscillations; matter effects and MSW effect incorporated.
- **Hypotheses/scope/limits:** continuum limit; simulation/phenomenology, no lattice no-go.

### R10-S25 — Mallick, Chandrashekar, Dirac quantum cellular automaton from split-step quantum walk
- **Citation/version:** A. Mallick, C. M. Chandrashekar, *Dirac Quantum Cellular Automaton from Split-step Quantum Walk*, Sci. Rep. **6**:25779 (2016), DOI 10.1038/srep25779; arXiv:1509.08851.
- **URL:** https://arxiv.org/abs/1509.08851
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: starts from split-step DTQW uniquely defined for experimental implementation; recovers the DCA along with fine oscillations in position space; bridges Dirac Hamiltonian–DCA–QW; analyzes Zitterbewegung frequency and entanglement dependence on parameters.
- **Hypotheses/scope/limits:** free 1D Dirac; parameter mapping; no exact finite-lattice Lorentz or doubling classification.

### R10-S26 — D'Ariano, Mosco, Perinotti, Tosini, Discrete time Dirac quantum walk in 3+1 dimensions
- **Citation/version:** G. M. D'Ariano, N. Mosco, P. Perinotti, A. Tosini, *Discrete Time Dirac Quantum Walk in 3+1 Dimensions*, Entropy **18**:228 (2016), DOI 10.3390/e18060228; arXiv:1603.06442.
- **URL:** https://arxiv.org/abs/1603.06442
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract + Sec. 3–4: unique isotropic Weyl QWs in d=1,2,3 (citations to R10-S09); Dirac QW as direct sum/coupling; exact Fast Fourier implementation; group velocity v_k=∇_k ω_k; Proposition 1 (Dispersive differential equation): for any positive integer n, Eq. (39) writes |ψ(x,t)⟩ as e^{i(k′·x−ω_{k′}t)}|φ̃(x,t)⟩ up to the error terms −ε−γΣ^{n+1}t−O(Σ^{n+3})t (as printed), where |φ̃⟩ solves the dispersive PDE (Eq. 40) with derivatives of ω_k; fidelity bound (Eq. 47) yields |⟨ψ̃(t)|ψ(t)⟩| ≥ 1−ε−γΣ^{n+1}t−O(Σ^{n+3})t; second-order approximation; Zitterbewegung analytically derived.
- **Hypotheses/scope/limits:** free Dirac QW on Z^d (d=1,2,3), particle-states (narrow-band, smooth), finite n expansion. This is the closest explicit remainder/fidelity bound prior to any Round-10 "continuum dispersion remainder theorem".

### R10-S27 — D'Ariano, Mosco, Perinotti, Tosini, Path-sum solution of the Weyl quantum walk in 3+1 dimensions
- **Citation/version:** G. M. D'Ariano, N. Mosco, P. Perinotti, A. Tosini, *Path-sum solution of the Weyl Quantum Walk in 3+1 dimensions*, Phil. Trans. R. Soc. A **375**:20160394 (2017), DOI 10.1098/rsta.2016.0394; arXiv:1705.08552.
- **URL:** https://arxiv.org/abs/1705.08552
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract + Sec. 3: Weyl QW in 3+1D on Cayley graph of Z^3 (unique homogeneous+isotropic unitary evolution); analytical propagator in position representation as sum over admissible paths; binary encoding of paths; semigroup structure of walk transition matrices; Lemma 3.1–3.3, Proposition 3.1–3.2 count binary path strings; exact path-sum representation.
- **Hypotheses/scope/limits:** free 3+1D Weyl walk; exact propagator; no interaction, no lattice boost.

### R10-S28 — Arrighi, Nesme, Forets, The Dirac equation as a quantum walk: higher dimensions, observational convergence
- **Citation/version:** P. Arrighi, M. Forets, V. Nesme, *The Dirac equation as a quantum walk: higher dimensions, observational convergence*, J. Phys. A: Math. Theor. **47**:465302 (2014), DOI 10.1088/1751-8113/47/46/465302; arXiv:1307.3524.
- **URL:** https://arxiv.org/abs/1307.3524
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract + Sec. "Convergence": rederives Dirac QW in all dimensions (and for hyperbolic symmetric systems) following Succi–Benzi, Bialynicki-Birula, Meyer; proves that for any time t the model converges to the continuous Dirac solution at time t, with probability of observed discrepancy O(ε²) (ε discretization step); uses Lax theorem/stability+consistency.
- **Hypotheses/scope/limits:** free hyperbolic symmetric systems (Dirac/Weyl), all dimensions, all fixed t; convergence O(ε²); no lattice Lorentz covariance.

### R10-S29 — Manighalam, Kon, Continuum limits of the 1D discrete time quantum walk
- **Citation/version:** M. Manighalam, M. Kon, *Continuum Limits of the 1D Discrete Time Quantum Walk*, arXiv:1909.07531 (2019, 33 pp.; no journal reference verified).
- **URL:** https://arxiv.org/abs/1909.07531
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: formal framework for continuum limits of DTQW; two constructive theorems on which coins admit nontrivial continuum limits; continuous space limit of continuous time limit can only yield massless states obeying Dirac equation; continuous time limit identified with CTQW when coin allowed to vary through limit. Theorem III.1: coin admitting continuous space and time limit must homotopically approach a root of unity (and shift·coin product too). Theorem IV.1: coin parameter dependence conditions for finite continuous time limit (θ0=pπ, δ=−pπ/2 for odd p, n even) and resulting Hamiltonian H = −(θ1/4)(R_z(−2φ0)+S²R_z(2ψ0))σ_y. Theorem V.1: continuous space-time limit exists iff DTQW skips every m steps and coin has prescribed form.
- **Hypotheses/scope/limits:** 1D DTQW, homogeneous, coin may vary with Δt; constructive continuum-limit theorems; preprint, not peer-reviewed as verified.

### R10-S30 — Costa, Portugal, de Melo, Quantum walks via quantum cellular automata
- **Citation/version:** P. C. S. Costa, R. Portugal, F. de Melo, *Quantum Walks via Quantum Cellular Automata*, Quantum Inf. Process. **17**:229 (2018), DOI 10.1007/s11128-018-1983-x; arXiv:1803.02176.
- **URL:** https://arxiv.org/abs/1803.02176
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: introduces a partitioned model of QCA and shows it simulates, with the same effective Hilbert-space dimension, various quantum walk models; walk algorithms inherited by QCA; structure based on local qubit interactions.
- **Hypotheses/scope/limits:** simulation equivalence of QW and partitioned QCA; no continuum/Lorentz theorem.

### R10-S31 — Mlodinow, Brun, Quantum electrodynamics from quantum cellular automata, and the tension between symmetry, locality and positive energy
- **Citation/version:** L. Mlodinow, T. A. Brun, *Quantum Electrodynamics from Quantum Cellular Automata, and the Tension Between Symmetry, Locality and Positive Energy*, Entropy **27**(5):492 (2025), DOI 10.3390/e27050492; arXiv:2503.05998.
- **URL:** https://arxiv.org/abs/2503.05998
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: free QED is equivalent to continuous-space-and-time limit of Fermi and Bose lattice QCA theories derived from quantum random walks satisfying simple symmetry and unitarity conditions; defines Fermi and Bose theories using fermion internal space and a six-dimensional boson internal space, reduced to two helicity states by positive-energy restriction; time-reversal symmetry demands negative-energy solutions, creating tension with strong locality (unphysical cascade); 1D model shows finite-range interactions can exponentially suppress negative-energy production.
- **Hypotheses/scope/limits:** free QED/continuum limit of QCA; heuristic/phenomenological; no exact finite-lattice theorem; no Lorentz-exact lattice claim.

### R10-S32 — Mlodinow, Brun, Bounds on QCA lattice spacing from data on Lorentz violation
- **Citation/version:** L. Mlodinow, T. A. Brun, *Bounds on QCA Lattice Spacing from Data on Lorentz Violation*, Phys. Rev. D **112**:074513 (2025), DOI 10.1103/5w6s-jr1d; arXiv:2506.20136.
- **URL:** https://arxiv.org/abs/2506.20136
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: analyzes QCA corresponding to QED and shows it implies both a deviation from the speed of light and spatial anisotropies; uses experimental/astrophysical Lorentz-violation constraints to place upper bounds on the QCA lattice spacing; frames continuum QFT vs discrete QCA as fundamental.
- **Hypotheses/scope/limits:** phenomenological bounds based on QCA-QFT correspondence; not a proof of continuum Lorentz symmetry; no lattice boost algebra.

---

## Topic 3 — Fermion doubling and lattice no-go theorems

### R10-S33 — Nielsen, Ninomiya, A no-go theorem for regularizing chiral fermions
- **Citation/version:** H. B. Nielsen, M. Ninomiya, *A no-go theorem for regularizing chiral fermions*, Phys. Lett. B **105**(2–3):219–223 (1981), DOI 10.1016/0370-2693(81)91026-1.
- **URL:** https://doi.org/10.1016/0370-2693(81)91026-1
- **Read:** Reported (doi.org CSL metadata verified; original full text not fetched). Exact wording of the theorem quoted inside R10-S43 Sec. 6.2.1: "the appearance of equally many right- and left-handed species (types) of Weyl particles with given quantum numbers is an unavoidable consequence of a lattice theory under some mild assumptions."
- **Exact statements used:** statement of no-go as quoted in R10-S43 (attributed there to Ref. [23], p. 21); hypotheses per R10-S43: state space able to handle as many left-handed as right-handed fermions per site per quantum number, locality/hermiticity/translational invariance in the standard formulation.
- **Hypotheses/scope/limits:** lattice QFT, chiral fermions; original theorem numbering and exact hypotheses not re-inspected here; must be re-checked against the original before quoting precise hypotheses.

### R10-S34 — Nielsen, Ninomiya, Absence of neutrinos on a lattice (I)
- **Citation/version:** H. B. Nielsen, M. Ninomiya, *Absence of neutrinos on a lattice (I). Proof by homotopy theory*, Nucl. Phys. B **185**:20–40 (1981), DOI 10.1016/0550-3213(81)90361-8.
- **URL:** https://doi.org/10.1016/0550-3213(81)90361-8
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; cited by R10-S43 as one of the three 1981 NN articles; title/venue verified.
- **Hypotheses/scope/limits:** homotopy proof on lattice; not re-inspected.

### R10-S35 — Nielsen, Ninomiya, Absence of neutrinos on a lattice (II)
- **Citation/version:** H. B. Nielsen, M. Ninomiya, *Absence of neutrinos on a lattice (II). Intuitive topological proof*, Nucl. Phys. B **193**:173–194 (1981), DOI 10.1016/0550-3213(81)90524-1.
- **URL:** https://doi.org/10.1016/0550-3213(81)90524-1
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; cited by R10-S43 as the third NN article.
- **Hypotheses/scope/limits:** topological proof; not re-inspected.

### R10-S36 — Friedan, A proof of the Nielsen–Ninomiya theorem
- **Citation/version:** D. Friedan, *A proof of the Nielsen-Ninomiya theorem*, Commun. Math. Phys. **85**:481–490 (1982).
- **URL:** (no DOI verified; citation taken from R10-S43 reference [25])
- **Read:** Reported (reference list of R10-S43 only).
- **Exact statements used:** bibliographic record only; cited as a proof of NN theorem; not inspected.
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S37 — Kogut, Susskind, Hamiltonian formulation of Wilson's lattice gauge theories
- **Citation/version:** J. Kogut, L. Susskind, *Hamiltonian formulation of Wilson's lattice gauge theories*, Phys. Rev. D **11**:395–408 (1975), DOI 10.1103/PhysRevD.11.395.
- **URL:** https://doi.org/10.1103/PhysRevD.11.395
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; standard Hamiltonian lattice gauge theory reference (Kogut–Susskind fermion doubling context).
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S38 — Susskind, Lattice fermions
- **Citation/version:** L. Susskind, *Lattice fermions*, Phys. Rev. D **16**:3031–3039 (1977), DOI 10.1103/PhysRevD.16.3031.
- **URL:** https://doi.org/10.1103/PhysRevD.16.3031
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; standard staggered-fermion origin; not used as sole evidence for any theorem number.
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S39 — Wilson, Confinement of quarks
- **Citation/version:** K. G. Wilson, *Confinement of quarks*, Phys. Rev. D **10**:2445–2459 (1974), DOI 10.1103/PhysRevD.10.2445.
- **URL:** https://doi.org/10.1103/PhysRevD.10.2445
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; Wilson-fermion origin (cited by R10-S43 as chirality-breaking doubler-fixing method).
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S40 — Karsten, Smit, Lattice fermions: species doubling, chiral invariance and the triangle anomaly
- **Citation/version:** L. H. Karsten, J. Smit, *Lattice fermions: Species doubling, chiral invariance and the triangle anomaly*, Nucl. Phys. B **183**:103–140 (1981), DOI 10.1016/0550-3213(81)90549-6 (Crossref metadata renders co-author as "Smith").
- **URL:** https://doi.org/10.1016/0550-3213(81)90549-6
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; title establishes species-doubling/chiral-invariance/anomaly subject.
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S41 — Karsten, Lattice fermions in euclidean space-time
- **Citation/version:** L. H. Karsten, *Lattice fermions in euclidean space-time*, Phys. Lett. B **104**:315–319 (1981), DOI 10.1016/0370-2693(81)90133-7.
- **URL:** https://doi.org/10.1016/0370-2693(81)90133-7
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; Karsten no-go / species-doubling result reference.
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S42 — Jolly, Di Molfetta, Twisted quantum walks, generalised Dirac equation and fermion doubling
- **Citation/version:** N. Jolly, G. Di Molfetta, *Twisted quantum walks, generalised Dirac equation and Fermion doubling*, Eur. Phys. J. D (2023), DOI 10.1140/epjd/s10053-023-00659-9; arXiv:2212.13859.
- **URL:** https://arxiv.org/abs/2212.13859
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: introduces a family of twisted quantum walks whose continuous limit is a generalized Dirac operator with a dispersion term; the quadratic energy term acts as an effective mass, leading to a regularization of the fermion doubling problem.
- **Hypotheses/scope/limits:** 1+1D twisted walks (particle may move multiple sites per step); continuum limit regularization; no general QCA discrete-time theorem, no NN hypothesis audit.

### R10-S43 — Bakircioglu, Arnault, Arrighi, Fermion doubling in quantum cellular automata
- **Citation/version:** D. Bakircioglu, P. Arnault, P. Arrighi, *Fermion Doubling in Quantum Cellular Automata*, arXiv:2505.07900 (v1 May 2025; v2 Jan 2026; preprint before peer-reviewed submission per comments, 46 pp.).
- **URL:** https://arxiv.org/abs/2505.07900
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: rigorously extends FD analysis from real-time discrete-space continuous-time Hamiltonian LGTs to real-time discrete-space AND discrete-time QCAs; shows existence of FD issues in QCAs for Δ_t=Δ_x=ε≠0; applies a covering map on the Brillouin zone to provide a flavor-staggering-only fix that does not break chiral symmetry of the massless scheme; explains coexistence with Nielsen–Ninomiya and gives a neutrino-like QCA example. Sec. 6.2.1 quotes the original NN 1981 statement and distinguishes it from the "loosely formulated" version; Sec. 6.1.3 (per abstract/text reference) addresses preservation of massless chiral symmetry; Sec. 6.2.2 discusses left-handed neutrino / weak-interaction construction. Definition 1 (Sec. 6 covering map).
- **Hypotheses/scope/limits:** discrete-time/discrete-space QCA; flavor degrees introduced minimally; preprint (not peer-reviewed as of fetched version); no continuum Lorentz covariance claim.

### R10-S44 — Gupta, Short, The Dirac vacuum in discrete spacetime
- **Citation/version:** C. Gupta, A. J. Short, *The Dirac Vacuum in Discrete Spacetime*, Quantum **9**:1845 (2025), DOI 10.22331/q-2025-09-03-1845; arXiv:2412.03466.
- **URL:** https://arxiv.org/abs/2412.03466
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: introduces the Dirac sea in a QCA model of fermions in discrete spacetime approximating the Dirac equation in the continuum limit; filling "negative" energy states creates a new boundary between positive and negative energy states at which pair creation seems energetically favourable because of the modular nature of energy in discrete time models; suggests an amendment to pull states away from the boundary.
- **Hypotheses/scope/limits:** free Dirac QCA; modular energy/discrete-time vacuum issue; no lattice Lorentz theorem.

### R10-S45 — Gupta, Short, Fermion doubling in Dirac quantum walks
- **Citation/version:** C. Gupta, A. J. Short, *Fermion Doubling in Dirac Quantum Walks*, Phys. Rev. A **114**:012208 (2026), DOI 10.1103/kkz3-fthm; arXiv:2601.15885v3.
- **URL:** https://arxiv.org/abs/2601.15885
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. II + Tables I–II: conventional 1+1D Dirac walk has no doublers but pseudo-doublers at pδx=±π; conventional 3+1D Dirac walk has doublers at p⃗δx=(±π,±π,0) and permutations, pseudo-doublers at p⃗δx=(±π,0,0) and permutations and (∓π,∓π,∓π) (Table II prints p⃗δx=(±π,±π,±π)), and an additional low-energy solution at (∓π,∓π,∓π) with no good continuum limit. New family parametrized by θ∈(−π/2,π/2) with non-zero stay amplitude: for θ≠0 removes all doublers and pseudo-doublers, at the cost of two extraneous low-energy solutions at p⃗=±(q,q,q) with tan(qδx/2)=(cos θ+sin θ)^{-1}; continuum limit remains Dirac Hamiltonian; range of eigenvalues |Eδt|≤π−2θ+mc²δt in 1+1D and ≤3(π−2θ)+mc²δt in 3+1D.
- **Hypotheses/scope/limits:** 1+1D and 3+1D translation-invariant homogeneous unitary walks/QCAs, δx=cδt (conventional) vs cos θ δx=cδt (new family); exact dispersion analysis; counts quoted as locations in the Brillouin zone (antipodal identification not assumed).

---

## Topic 4 — Born rule, quantum foundations, measurement redundancy, real vs complex

### R10-S46 — Gleason, Measures on the closed subspaces of a Hilbert space
- **Citation/version:** A. M. Gleason, *Measures on the Closed Subspaces of a Hilbert Space*, Indiana Univ. Math. J. **6**:885–893 (1957), DOI 10.1512/iumj.1957.6.56050.
- **URL:** https://doi.org/10.1512/iumj.1957.6.56050
- **Read:** Reported (doi.org CSL metadata verified; original full text not fetched). Theorem statement read in R10-S57 Theorem 1 and §2.2: any frame function on the projective measurements PVM_d for d≥3 has the form f(e)=Tr(ρe) for a density operator ρ; for d=2 projective measurements do not intertwine, so frame functions can assign probabilities freely to non-orthogonal projections and non-trace-rule frame functions exist (e.g., R10-S57 Eq. (28)).
- **Exact statements used:** as restated in R10-S57 (Theorem 1; §2.2 dimension-two discussion).
- **Hypotheses/scope/limits:** Hilbert space dimension ≥3 (failures at d=2); finitely additive probability measure on projections. Original numbering not re-inspected.

### R10-S47 — Hardy, Quantum theory from five reasonable axioms
- **Citation/version:** L. Hardy, *Quantum Theory From Five Reasonable Axioms*, arXiv:quant-ph/0101012v4 (2001, 34 pp.; no journal reference verified).
- **URL:** https://arxiv.org/abs/quant-ph/0101012
- **Read:** Direct (full PDF).
- **Exact statements used:** Axiom 1 Probabilities (relative frequencies tend to a value); Axiom 2 Simplicity (K determined by N, minimum consistent with axioms); Axiom 3 Subspaces; Axiom 4 Composite systems (N=N_A N_B, K=K_A K_B); Axiom 5 Continuity (continuous reversible transformation between any two pure states); dropping Axiom 5 (or "continuous") yields classical probability theory with K=N instead of quantum K=N²; derivations of K=N^r and D=D^T discussed; trace formula and complex numbers "explained".
- **Hypotheses/scope/limits:** operational/probabilistic framework; finite N; no notion of spacetime/locality; no QCA connection.

### R10-S48 — Zurek, Environment-assisted invariance, entanglement, and probabilities in quantum physics
- **Citation/version:** W. H. Zurek, *Environment-Assisted Invariance, Entanglement, and Probabilities in Quantum Physics*, Phys. Rev. Lett. **90**:120404 (2003), DOI 10.1103/PhysRevLett.90.120404; arXiv:quant-ph/0211037.
- **URL:** https://arxiv.org/abs/quant-ph/0211037
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: introduces environment-assisted invariance (envariance), a symmetry related to causality exhibited by correlated quantum states; uses it to understand the nature of ignorance and origin of probabilities.
- **Hypotheses/scope/limits:** open quantum system + environment; envariance symmetry; no rigorous measure-theoretic derivation in this Letter (expanded in R10-S49).

### R10-S49 — Zurek, Probabilities from entanglement, Born's rule from envariance
- **Citation/version:** W. H. Zurek, *Probabilities from Entanglement, Born's Rule from Envariance*, Phys. Rev. A **71**:052105 (2005), DOI 10.1103/PhysRevA.71.052105; arXiv:quant-ph/0405161.
- **URL:** https://arxiv.org/abs/quant-ph/0405161
- **Read:** Direct (full PDF).
- **Exact statements used:** Lemma 1 (unitary transformation with Schmidt-state swaps), Lemma 2 (envariant unitaries affect only phases), Lemma 3 (Schmidt decomposition structure), Lemma 4 (partial swaps); Theorem 1 (envariance of Bell-like perfectly entangled states gives complete ignorance for either member), Theorem 2 (probabilities of Schmidt states of S proportional to |ψ_k|² after envariance); compares to Laplace indifference and von Mises relative frequency; discusses einselection.
- **Hypotheses/scope/limits:** composite system + environment, perfect entanglement symmetry; uses envariance assumptions; derivation of Born rule for Schmidt states; contested in literature but standard reference.

### R10-S50 — Dürr, Goldstein, Zanghì, Quantum equilibrium and the origin of absolute uncertainty
- **Citation/version:** D. Dürr, S. Goldstein, N. Zanghì, *Quantum Equilibrium and the Origin of Absolute Uncertainty*, J. Stat. Phys. **67**:843–907 (1992), DOI 10.1007/BF01049004; arXiv:quant-ph/0308039 (posted 2003; note: the 1992 paper has three authors — no Tumulka; the four-author DGZ-T paper is R10-S51).
- **URL:** https://arxiv.org/abs/quant-ph/0308039
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: quantum formalism as arising from Bohmian mechanics; deterministic Bohmian evolution yields appearance of randomness given by ρ=|ψ|²; effective wave function of a subsystem. Sec. 4: defines quantum equilibrium distribution ρ=|ψ|² and the quantum equilibrium hypothesis; Sec. 4–6, 13–14: equivariance of ρ=|ψ|² under Bohmian dynamics; typicality of quantum equilibrium; absolute uncertainty in agreement with Heisenberg (Sec. 11).
- **Hypotheses/scope/limits:** Bohmian mechanics (nonrelativistic), quantum equilibrium hypothesis; no QCA/spacetime discreteness; no Born-rule derivation from Hilbert structure alone.

### R10-S51 — Dürr, Goldstein, Tumulka, Zanghì, On the role of density matrices in Bohmian mechanics
- **Citation/version:** D. Dürr, S. Goldstein, R. Tumulka, N. Zanghì, *On the Role of Density Matrices in Bohmian Mechanics*, Found. Phys. **35**(3):449–467 (2005) (journal reference from arXiv abs page; DOI not independently verified); arXiv:quant-ph/0311127.
- **URL:** https://arxiv.org/abs/quant-ph/0311127
- **Read:** Direct (abstract; full PDF fetched).
- **Exact statements used:** abstract: distinguishes density matrices for statistical mixtures and reduced density matrices; points out a third role, the "conditional density matrix" conditional on the environment configuration, definable precisely in Bohmian mechanics; contrast with orthodox QM vagueness.
- **Hypotheses/scope/limits:** Bohmian mechanics; interpretation of density matrices; no derivation of Born rule from QCA.

### R10-S52 — Masanes, Galley, Müller, The measurement postulates of quantum mechanics are operationally redundant
- **Citation/version:** L. Masanes, T. D. Galley, M. P. Müller, *The measurement postulates of quantum mechanics are operationally redundant*, Nat. Commun. **10**:1361 (2019), DOI 10.1038/s41467-019-09348-x; arXiv:1811.11060v2.
- **URL:** https://arxiv.org/abs/1811.11060
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: mathematical structure of quantum measurements, Born-rule probabilities and state-update rule are deduced from "unitary quantum mechanics" plus the assumption that ensembles on finite-dimensional Hilbert spaces are characterised by finitely many parameters; operational approach; subsystem partition is observer choice. Main text: Postulates (states, transformations, composite systems, measurement, post-measurement state-update); Assumption (possibility of state estimation): each finite-dimensional system C^d has a finite list of outcomes f^1,...,f^k∈F_d determining values of any other OPF on any ensemble; Theorem (measurement): the only measurement postulate satisfying possibility of state estimation has f(φ)=⟨φ|F|φ⟩ and (f⋆g)(ψ)=⟨ψ|F⊗G|ψ⟩; Appendix E proves state-update rule; Sec. III A gives a non-quantum measurement postulate violating associativity (toy theory).
- **Hypotheses/scope/limits:** finite-dimensional Hilbert spaces, operational postulates, finite parameter characterisation of ensembles, state-estimation assumption; explicitly not assumption-free; contested by R10-S53.

### R10-S53 — Kent, The measurement postulates of quantum mechanics are not redundant
- **Citation/version:** A. Kent, *The measurement postulates of quantum mechanics are not redundant*, Quantum **9**:1749 (2025), DOI 10.22331/q-2025-05-20-1749; arXiv:2307.06191v3.
- **URL:** https://arxiv.org/abs/2307.06191
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: refutes Masanes–Galley–Müller conclusion by explicit examples of non-quantum measurement and state-update rules satisfying all their assumptions; argues "possibility of state estimation" is neither necessary nor sufficient for sensible state estimation; their "theory-independent" characterization assumes properties excluding plausible alternatives; quantum mechanics not an island in theory-space.
- **Hypotheses/scope/limits:** post-quantum measurement devices; interpretation of state estimation; critique of R10-S52 assumptions; no QCA content.

### R10-S54 — Masanes, Galley, Müller, Response to "The measurement postulates of quantum mechanics are not redundant"
- **Citation/version:** L. Masanes, T. D. Galley, M. P. Müller, *Response to "The measurement postulates of quantum mechanics are not redundant"*, Quantum **9**:1592 (2025), DOI 10.22331/q-2025-01-14-1592; arXiv:2309.01650.
- **URL:** https://arxiv.org/abs/2309.01650
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: Kent's alternatives contain pure states (states of maximal knowledge) which are not rays of Hilbert space, contradicting the pure-state postulate; and they violate finite-dimensionality of mixed states; either separately invalidates the refutation; clarifies assumptions of R10-S52.
- **Hypotheses/scope/limits:** depends on adopting R10-S52's postulates (including pure-state postulate and finite-dimensional mixed states); no QCA content.

### R10-S55 — Renou, Trillo, Weilenmann, Le, Tavakoli, Gisin, Acín, Navascués, Quantum theory based on real numbers can be experimentally falsified
- **Citation/version:** M.-O. Renou, D. Trillo, M. Weilenmann, T. P. Le, A. Tavakoli, N. Gisin, A. Acín, M. Navascués, *Quantum theory based on real numbers can be experimentally falsified*, Nature **600**:625–629 (2021), DOI 10.1038/s41586-021-04160-4; arXiv:2101.10873v2.
- **URL:** https://arxiv.org/abs/2101.10873
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: shows real and complex quantum theory make different predictions in network scenarios with independent states and measurements, giving a Bell-like experiment whose success would disprove real quantum theory. Main text: entanglement-swapping network scenario; defines Bell-type functional T; Theorem 2 (no exact real representation of the network correlation below an error threshold; critical error ε_c≈7.18×10^-5); Theorem 3 (upper bound T≲7.66 for real quantum systems) and SDP-based numerical solution; Appendix C discusses real vs complex predictions and non-experimental arguments.
- **Hypotheses/scope/limits:** network scenarios with independent sources and measurements, finite-dimensional real quantum theory; not a single-system theorem (single-system real representation always possible); does not concern QCA.

### R10-S56 — Chiribella, D'Ariano, Perinotti, Informational derivation of quantum theory
- **Citation/version:** G. Chiribella, G. M. D'Ariano, P. Perinotti, *Informational derivation of quantum theory*, Phys. Rev. A **84**:012311 (2011), DOI 10.1103/PhysRevA.84.012311; arXiv:1011.6451v3.
- **URL:** https://arxiv.org/abs/1011.6451
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: five axioms — causality, perfect distinguishability, ideal compression, local distinguishability, pure conditioning — define a standard class of theories; a single postulate (purification) singles out quantum theory; derives main structures (mixed states as convex combinations of perfectly distinguishable pure states) without Hilbert-space framework.
- **Hypotheses/scope/limits:** operational/informational framework; no spacetime/QCA; probability theory assumed at operational level.

### R10-S57 — Wright, Weigert, A Gleason-type theorem for qubits based on mixtures of projective measurements
- **Citation/version:** V. J. Wright, S. Weigert, *A Gleason-type theorem for qubits based on mixtures of projective measurements*, J. Phys. A: Math. Theor. **52**:055301 (2019), DOI 10.1088/1751-8121/aaf93d; arXiv:1808.08091.
- **URL:** https://arxiv.org/abs/1808.08091
- **Read:** Direct (full PDF).
- **Exact statements used:** Theorem 1 (Gleason): any frame function respecting PVM_d, d≥3, has f(e)=Tr(ρe). Theorem 2 (Busch): any frame function respecting POM_d, d≥2, has f(e)=Tr(ρe). §2.2: in dimension two projective measurements do not intertwine, so frame functions can assign probabilities freely to non-orthogonal projections, giving non-trace-rule frame functions (e.g., Eq. (28)). Theorem 3 (Projective-simulable measurements): any frame function respecting PSM_d, d≥2, has f(e)=Tr(ρe). §3.3/§4: minimal measurement sets; 2PVM_2 and 2POM_2 are insufficient; smallest known measurement set entailing a Gleason-type theorem for a qubit is 3PSM′_2 (Eq. 31) with inclusions (32).
- **Hypotheses/scope/limits:** consistent probability assignment to projective-simulable measurements respecting classical mixtures; finite dimension; no spacetime/dynamics.

### R10-S58 — Sassoli de Bianchi, Why qubits are exceptional in Gleason's theorem: a Bloch-space perspective
- **Citation/version:** M. Sassoli de Bianchi, *Why qubits are exceptional in Gleason's theorem: a Bloch-space perspective*, arXiv:2603.07745 (2026, 10 pp.).
- **URL:** https://arxiv.org/abs/2603.07745
- **Read:** Direct (abstract + intro; full PDF fetched).
- **Exact statements used:** abstract: replacing linear dependence of Born expression on Bloch scalar product with real function f, infinitely many continuous non-Born assignments satisfy normalization for every projective measurement for qubits; in dimension >3 geometry of measurement simplex imposes extra relations leading to Cauchy-type functional equation; with boundedness forces f linear; complementary geometric illustration of why d=2 freedom disappears in higher dimensions.
- **Hypotheses/scope/limits:** restricted class of Bloch scalar-product probability assignments; boundedness; illustrative, preprint.

### R10-S59 — Zeilinger, A foundational principle for quantum mechanics
- **Citation/version:** A. Zeilinger, *A Foundational Principle for Quantum Mechanics*, Found. Phys. **29**:631–643 (1999), DOI 10.1023/A:1018820410908.
- **URL:** https://doi.org/10.1023/A:1018820410908
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; prior operational/informational principle reference (quantum information as foundation).
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S60 — Caves, Fuchs, Schack, Quantum probabilities as Bayesian probabilities
- **Citation/version:** C. M. Caves, C. A. Fuchs, R. Schack, *Quantum probabilities as Bayesian probabilities*, Phys. Rev. A **65**:022305 (2002), DOI 10.1103/PhysRevA.65.022305.
- **URL:** https://doi.org/10.1103/PhysRevA.65.022305
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; Bayesian/operational view of quantum probabilities (prior reference for "probability rules from operational assumptions").
- **Hypotheses/scope/limits:** not re-inspected.

---

## Topic 5 — Causal sets, discrete spacetime, discrete Lorentz invariance obstructions

### R10-S61 — Bombelli, Lee, Meyer, Sorkin, Space-time as a causal set
- **Citation/version:** L. Bombelli, J. Lee, D. Meyer, R. D. Sorkin, *Space-time as a causal set*, Phys. Rev. Lett. **59**:521 (1987), DOI 10.1103/PhysRevLett.59.521.
- **URL:** https://doi.org/10.1103/PhysRevLett.59.521
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; foundational causal-set proposal; technical causal-set statements in this lane come from R10-S63/S67/S68 which were inspected.
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S62 — Malament, The class of continuous timelike curves determines the topology of spacetime
- **Citation/version:** D. B. Malament, *The class of continuous timelike curves determines the topology of spacetime*, J. Math. Phys. **18**:1399–1404 (1977), DOI 10.1063/1.523436.
- **URL:** https://doi.org/10.1063/1.523436
- **Read:** Reported (doi.org CSL metadata verified; original not fetched). Statement read as HKMM Theorem 1 in R10-S67: a chronological bijection between two d-dim future/past-distinguishing spacetimes (d>2) implies conformal isometry.
- **Exact statements used:** as restated in R10-S67 Theorem 1 (HKMM).
- **Hypotheses/scope/limits:** d>2, future- and past-distinguishing spacetimes; original numbering not re-inspected.

### R10-S63 — Bombelli, Henson, Sorkin, Discreteness without symmetry breaking: a theorem
- **Citation/version:** L. Bombelli, J. Henson, R. D. Sorkin, *Discreteness without symmetry breaking: a theorem*, Mod. Phys. Lett. A **24**:2579–2587 (2009), DOI 10.1142/S0217732309031958; arXiv:gr-qc/0605006v1.
- **URL:** https://arxiv.org/abs/gr-qc/0605006
- **Read:** Direct (full PDF).
- **Exact statements used:** Theorem 1: in dimensions n>1 there exists no measurable equivariant map D: Ω→H (sprinklings to future unit hyperboloid H), D∘Λ=Λ∘D for all Lorentz Λ∈L_0; proof uses non-compactness of H and invariance of the induced measure μ_D. Corollaries: no partially defined equivariant measurable map to directions; no finite-valency graph can be equivariantly associated to a sprinkling; no preferred frame; no Lorentz-breaking modified dispersion from sprinklings; result holds for Lorentz or Poincaré group; a countably infinite equivariant set of directions is not excluded; measurability requirement weak.
- **Hypotheses/scope/limits:** Poisson sprinklings into Minkowski space; measurable equivariant maps; d>1. Not a theorem about deterministic lattices or QCA.

### R10-S64 — Dowker, Causal sets and the deep structure of spacetime
- **Citation/version:** F. Dowker, *Causal Sets and the Deep Structure of Spacetime*, in *100 Years of Relativity — Space-time Structure: Einstein and Beyond* (A. Ashtekar, ed.), World Scientific (2005), DOI 10.1142/9789812700988_0016; arXiv:gr-qc/0508109.
- **URL:** https://arxiv.org/abs/gr-qc/0508109
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: causal set approach embodies causality and discreteness; explores foundational/conceptual issues (order as fundamental, discrete Lorentzian character).
- **Hypotheses/scope/limits:** conceptual review; no new theorems.

### R10-S65 — Dowker, Henson, Sorkin, Quantum gravity phenomenology, Lorentz invariance and discreteness
- **Citation/version:** F. Dowker, J. Henson, R. D. Sorkin, *Quantum Gravity Phenomenology, Lorentz Invariance and Discreteness*, Mod. Phys. Lett. A **19**:1829–1840 (2004), arXiv:gr-qc/0311055.
- **URL:** https://arxiv.org/abs/gr-qc/0311055
- **Read:** Direct (abstract; full PDF fetched).
- **Exact statements used:** abstract: contrary to what is often stated, fundamental spacetime discreteness need not contradict Lorentz invariance; causal set discreteness is locally Lorentz invariant; phenomenological model of massive particles propagating in Minkowski spacetime from a causal set with Lorentz-invariant diffusion in phase space.
- **Hypotheses/scope/limits:** causal-set sprinkling; phenomenological model; no QCA.

### R10-S66 — Rideout, Sorkin, A classical sequential growth dynamics for causal sets
- **Citation/version:** D. P. Rideout, R. D. Sorkin, *A Classical Sequential Growth Dynamics for Causal Sets*, Phys. Rev. D **61**:024002 (2000), DOI 10.1103/PhysRevD.61.024002; arXiv:gr-qc/9904062.
- **URL:** https://arxiv.org/abs/gr-qc/9904062
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: from causality conditions and a discrete form of general covariance derives a very general family of classically stochastic sequential growth dynamics for causal sets; expressible as state models for Ising spins on relations.
- **Hypotheses/scope/limits:** classical stochastic causal-set growth; discrete general covariance; no quantum/continuum.

### R10-S67 — Surya, The causal set approach to quantum gravity
- **Citation/version:** S. Surya, *The causal set approach to quantum gravity*, Living Rev. Relativ. **22**:5 (2019), DOI 10.1007/s41114-019-0023-1; arXiv:1903.11544v2 (78 pp.).
- **URL:** https://arxiv.org/abs/1903.11544
- **Read:** Direct (full PDF).
- **Exact statements used:** Theorem 1 (Hawking–King–McCarthy–Malament): a chronological bijection between two d-dimensional future/past-distinguishing spacetimes is a conformal isometry for d>2; paragraph on causal structure containing dimension information (Parrikar–Surya 2011). Sec. 3.2 "Discreteness without Lorentz breaking": Euclidean vs Lorentzian sprinkling contrast; Theorem 2 (BHS 2009) no equivariant measurable direction map D: C(M^d,ρ_c)→H with D∘Λ=Λ∘D for Λ∈SO(n−1,1); countably infinite set caveat; local Lorentz invariance as CST prediction, with experimental bounds (Liberati–Mattingly 2016). Fig. 5: regular lightcone lattice not boost-invariant; a boost can empty an Alexandrov interval that had n=7 lattice points.
- **Hypotheses/scope/limits:** causal sets via Poisson sprinkling; locally finite posets; review.

### R10-S68 — Dowker, Sorkin, Symmetry-breaking and zero-one laws
- **Citation/version:** F. Dowker, R. D. Sorkin, *Symmetry-breaking and zero-one laws*, Class. Quantum Grav. **37**:155007 (2020), DOI 10.1088/1361-6382/ab81cd; arXiv:1909.06070.
- **URL:** https://arxiv.org/abs/1909.06070
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: further evidence that causal-set discreteness cannot break Poincaré invariance; proves a Poisson sprinkling of Minkowski spacetime cannot endow spacetime with distinguished spatial/temporal orientation, distinguished lattice of spacetime points, or distinguished lattice of timelike directions (reflection, translation, Lorentz invariance breaking respectively); proof from first principles of the zero-one law. Main theorem (Sec. "A zero-one law and its proof"): if the invariance group H of an event A contains at least one non-zero spacetime translation, then A is deterministic (µ(A)=0 or 1). Sec. "A sprinkling cannot prefer a 'lattice' of timelike directions": notes the set of Lorentz transformations leaving invariant the integer lattice Z^4 in M^4 (citing Schild, Canad. J. Math. 1:29–47 (1949), and Saravani–Aslanbeigi); Appendix replies to Kent's critique (ref. [11]: A. Kent, "Are There Testable Discrete Poincaré Invariant Physical Theories?").
- **Hypotheses/scope/limits:** Poisson sprinklings into M^n; measurable events; global/quasilocal theorems; no claim about deterministic lattices or QCA dispersion.

### R10-S69 — Schild, Discrete space-time and integral Lorentz transformations
- **Citation/version:** A. Schild, *Discrete Space-Time and Integral Lorentz Transformations*, Phys. Rev. **73**:414–415 (1948), DOI 10.1103/PhysRev.73.414.
- **URL:** https://doi.org/10.1103/PhysRev.73.414
- **Read:** Reported (doi.org CSL metadata verified; original not fetched). Cited by R10-S04 for "no non-trivial integral Lorentz transforms in (1+1)-dimensions"; related result used by R10-S05/S68 for d=3/3+1 integral Lorentz transformations.
- **Exact statements used:** bibliographic record and second-hand attributions in R10-S04/S05/S68.
- **Hypotheses/scope/limits:** not re-inspected; the precise 1+1D vs 3+1D statements are taken from the citing sources and flagged as second-hand.

### R10-S70 — Schild, Discrete space-time and integral Lorentz transformations (Canadian J. Math.)
- **Citation/version:** A. Schild, *Discrete space-time and integral Lorentz transformations*, Canad. J. Math. **1**:29–47 (1949) (as cited in R10-S68 ref. [6]; DOI not verified).
- **URL:** (no verified URL)
- **Read:** Reported (reference list of R10-S68 only).
- **Exact statements used:** bibliographic record only; cited for existence of a discrete subgroup of the Lorentz group leaving Z^4 invariant.
- **Hypotheses/scope/limits:** not re-inspected.

### R10-S71 — Grimmer, A discrete analog of general covariance — Part 1
- **Citation/version:** D. Grimmer, *A Discrete Analog of General Covariance — Part 1: Could the world be fundamentally set on a lattice?*, arXiv:2204.02276v2 (2022, 50 pp.; no journal reference verified).
- **URL:** https://arxiv.org/abs/2204.02276
- **Read:** Direct (abstract + inspected sections).
- **Exact statements used:** abstract + intro: develops a discrete analog of general covariance; discrete spacetime theories can have continuous translation and rotation symmetries exactly; the same theory can be given many lattice structures or none; lattice structure is like a coordinate system (representational artifact), so the world cannot be "fundamentally set on a square lattice"; examples with hidden continuous translation/rotation symmetries.
- **Hypotheses/scope/limits:** conceptual/formal analysis of lattice-representable theories; preprint; no QCA or continuum-limit theorem.

### R10-S72 — Grimmer, A discrete analog of general covariance — Part 2
- **Citation/version:** D. Grimmer, *A Discrete Analog of General Covariance — Part 2: Despite what you've heard, a perfectly Lorentzian lattice theory*, arXiv:2205.07701v2 (2022, 46 pp.; no journal reference verified).
- **URL:** https://arxiv.org/abs/2205.07701
- **Read:** Direct (abstract + inspected sections).
- **Exact statements used:** abstract + intro: extends Part 1 to the Lorentzian setting; argues no theory on a fixed spacetime lattice is Lorentz invariant is a problem of representational capacity, not physics; defines a perfectly Lorentzian lattice(-representable) theory; analogous to using Cartesian coordinates for rotationally invariant states/dynamics.
- **Hypotheses/scope/limits:** conceptual/formal; preprint; does not give a finite-lattice discrete Lorentz transformation on Z^2.

### R10-S73 — Saravani, Aslanbeigi, On the causal set-continuum correspondence
- **Citation/version:** M. Saravani, S. Aslanbeigi, *On the Causal Set-Continuum Correspondence*, arXiv:1403.6429 (2014; no journal reference verified).
- **URL:** https://arxiv.org/abs/1403.6429
- **Read:** Direct (abstract; full PDF fetched).
- **Exact statements used:** abstract: theorem that the number-volume correspondence, if required to hold even for arbitrarily small regions, is best realized via Poisson sprinkling; family of Lorentzian lattices in 1+1D Minkowski space provide better number-volume correspondence for large volumes than Poisson sprinkling; argues this does not persist in higher dimensions; conjectures Poisson sprinkling best in 3+1D for macroscopically large regions.
- **Hypotheses/scope/limits:** causal-set/lattice correspondence; 1+1D and conjectural 3+1D; no QCA.

### R10-S74 — 't Hooft, The cellular automaton interpretation of quantum mechanics
- **Citation/version:** G. 't Hooft, *The Cellular Automaton Interpretation of Quantum Mechanics*, Fundamental Theories of Physics **185**, Springer (2016), DOI 10.1007/978-3-319-41285-6; arXiv:1405.1548.
- **URL:** https://arxiv.org/abs/1405.1548
- **Read:** Direct (abstract; full PDF fetched, book-scale).
- **Exact statements used:** abstract: proposes classical deterministic cellular automaton ontology underlying quantum mechanics; quantum mechanics viewed as a tool; discusses Bell's theorem, superdeterminism, collapse, measurement problem, arrow of time.
- **Hypotheses/scope/limits:** interpretive/programmatic book; no rigorous finite-lattice Lorentz/Poincaré theorem; not peer-reviewed derivation of continuum QFT.

### R10-S75 — Kent, Are there testable discrete Poincaré invariant physical theories?
- **Citation/version:** A. Kent, *Are There Testable Discrete Poincaré Invariant Physical Theories?* (as cited in R10-S68 ref. [11]; publication details not verified).
- **URL:** (no verified URL)
- **Read:** Reported (reference list of R10-S68 only; discussed in R10-S68 Appendix).
- **Exact statements used:** bibliographic/title-level only; represents a published critique of the BHS/Dowker–Sorkin interpretation of discrete Poincaré invariance.
- **Hypotheses/scope/limits:** not re-inspected.

---

## Topic 6 — Stabilizer/Clifford QCA, tensor networks, MPO and area laws

### R10-S76 — Gottesman, Stabilizer codes and quantum error correction
- **Citation/version:** D. Gottesman, *Stabilizer Codes and Quantum Error Correction*, Ph.D. thesis, Caltech (1997), arXiv:quant-ph/9705052.
- **URL:** https://arxiv.org/abs/quant-ph/9705052
- **Read:** Direct (full PDF; 114 pp. thesis).
- **Exact statements used:** stabilizer formalism and group-theoretical structure of stabilizer codes; Sec. 3.4 ("binary vector spaces"): writes a stabilizer as a pair of (n−k)×n binary matrices, commutation condition via binary dot product (lines 1707–1785); Pauli group binary vectors (Sec. 2/3).
- **Hypotheses/scope/limits:** finite n-qubit systems; stabilizer/QEC setting; no translation-invariant thermodynamic limit or QCA theorem (covered by R10-S81/S83).

### R10-S77 — Gottesman, The Heisenberg representation of quantum computers
- **Citation/version:** D. Gottesman, *The Heisenberg Representation of Quantum Computers*, arXiv:quant-ph/9807006 (1998; LAUR-98-2848).
- **URL:** https://arxiv.org/abs/quant-ph/9807006
- **Read:** Direct (full PDF).
- **Exact statements used:** defines Pauli group P and its normalizer N(P) = Clifford group (Sec. "Basics of the Heisenberg representation", line 166); describes evolution of 2n single-qubit operators and representation of each element of P by 2n+1 bits (lines 156, 983); Theorem 1 is Knill's theorem (universality with Clifford + certain gates); stabilized states/operations.
- **Hypotheses/scope/limits:** n-qubit circuits; Heisenberg picture; no translation-invariant QCA classification.

### R10-S78 — Aaronson, Gottesman, Improved simulation of stabilizer circuits
- **Citation/version:** S. Aaronson, D. Gottesman, *Improved Simulation of Stabilizer Circuits*, Phys. Rev. A **70**:052328 (2004), DOI 10.1103/PhysRevA.70.052328; arXiv:quant-ph/0406196.
- **URL:** https://arxiv.org/abs/quant-ph/0406196
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: improved Gottesman–Knill simulation via tableau algorithm, CHP; stabilizer-circuit simulation complete for ⊕L (Theorem 4); canonical form theorem: any unitary stabilizer circuit has an equivalent circuit in canonical form (Theorem 8); Theorem 1 characterizes stabilizer circuits/state evolution; algorithms for inner product and canonical forms.
- **Hypotheses/scope/limits:** n-qubit stabilizer circuits, finite size; no QCA or geometry.

### R10-S79 — Bravyi, Fattal, Gottesman, GHZ extraction yield for multipartite stabilizer states
- **Citation/version:** S. Bravyi, D. Fattal, D. Gottesman, *GHZ extraction yield for multipartite stabilizer states*, J. Math. Phys. **47**:062106 (2006), DOI 10.1063/1.2203431; arXiv:quant-ph/0504208.
- **URL:** https://arxiv.org/abs/quant-ph/0504208
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: any three-party stabilizer state (each party holding several qubits) can be converted by local unitaries into singlets, GHZ states, and local one-qubit states; numbers of singlets and GHZs determined by dimensions of subgroups of stabilizer group S; maximal number of m-partite GHZ states by local unitaries; undecomposable four-party stabilizer state example with >1 qubit per party. Theorems 1–5 (Theorem 1 LCU equivalence to normal form; Theorem 2 stabilizer-state conversion criterion; Theorem 3 normal form; Theorem 4 GHZ yield; Theorem 5 three-party); Corollaries 1–2.
- **Hypotheses/scope/limits:** multipartite finite stabilizer states; local Clifford/unitary conversion; no QCA dynamics.

### R10-S80 — Schlingemann, Werner, Quantum error-correcting codes associated with graphs
- **Citation/version:** D. Schlingemann, R. F. Werner, *Quantum error-correcting codes associated with graphs*, Phys. Rev. A **65**:012308 (2001), DOI 10.1103/PhysRevA.65.012308; arXiv:quant-ph/0012111.
- **URL:** https://arxiv.org/abs/quant-ph/0012111
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: construction of QEC codes from a graph and a finite abelian group; necessary and sufficient graph conditions for correcting a given number of errors; examples (fivefold codes, codes saturating singleton bound, tenfold code detecting 3 errors).
- **Hypotheses/scope/limits:** graph-state/stabilizer codes finite size; no QCA dynamics.

### R10-S81 — Schlingemann, Vogts, Werner, On the structure of Clifford quantum cellular automata
- **Citation/version:** D.-M. Schlingemann, H. Vogts, R. F. Werner, *On the structure of Clifford quantum cellular automata*, J. Math. Phys. **49**:112104 (2008), DOI 10.1063/1.3005565; arXiv:0804.4447.
- **URL:** https://arxiv.org/abs/0804.4447
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: Clifford QCA maps tensor products of (discrete) Weyl/Pauli operators to tensor products, hence is induced by a symplectic cellular automaton in phase space; Theorem 2.2: Clifford QCA T has an associated translationally invariant linear symplectic transformation t ("symplectic cellular automaton") and phase function ϑ; Proposition 2.3 (symplectic CA iff preserves Laurent-polynomial symplectic form σ̂); Theorem 3.4: t∈M_2(P_s) is symplectic CA iff reflection invariant up to a lattice shift; Corollary 3.5 group of centered symplectic CA; Theorem 3.9 (phase space vector/refl. invariance/creation of stabilizer states); Theorem 3.11: centered symplectic CA group SL(2,R) generated by elementary symplectic CAs; Theorem 4.2 periodic boundaries; abstract additionally: all 1D Clifford QCAs generated by a few elementary operations; every uniquely determined translationally invariant 1D stabilizer state can be prepared from a product state by one Clifford QCA timestep; correspondence holds for periodic boundary conditions too.
- **Hypotheses/scope/limits:** translation-invariant Clifford QCA on Z^s (1D/2D and periodic), finite odd/prime/even local Weyl systems (p general with caveats in text); no non-Clifford QCA, no continuum limit.

### R10-S82 — Schlingemann, Remarks on the structure of Clifford quantum cellular automata
- **Citation/version:** D.-M. Schlingemann, *Remarks on the Structure of Clifford Quantum Cellular Automata*, Open Syst. Inf. Dyn. **16**:269–279 (2009), DOI 10.1142/S1230161209000207; arXiv:0812.0714.
- **URL:** https://arxiv.org/abs/0812.0714
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: Clifford QCA induced by symplectic CA in phase space; all local rules up to global shift must be reflection invariant w.r.t. origin; 1D Clifford QCAs generated by a few elementary operations.
- **Hypotheses/scope/limits:** conference proceedings summary of R10-S81; same scope.

### R10-S83 — Haah, Clifford quantum cellular automata: trivial group in 2D and Witt group in 3D
- **Citation/version:** J. Haah, *Clifford quantum cellular automata: Trivial group in 2D and Witt group in 3D*, J. Math. Phys. **62**:092202 (2021), DOI 10.1063/5.0022185; arXiv:1907.02075.
- **URL:** https://arxiv.org/abs/1907.02075
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: TI Clifford QCAs on D-dimensional uniform lattices of prime p-dimensional qudits; associates antihermitian forms of unit determinant over Laurent polynomial rings with lattice boundaries; form determines QCA up to Clifford circuits and shifts; every 2D TI Clifford QCA is trivial; fourth power of any TI Clifford QCA trivial; explicit nontrivial D=3 TI Clifford QCAs; Witt group of F_p a subgroup of C(D=3,p); §/Theorem I.2 states classification statements; Appendix revisits Freedman–Hastings 2D QCA theorem.
- **Hypotheses/scope/limits:** translation-invariant Clifford QCA, prime local dimension p; D=1,2,3; no fermionic or non-Clifford case.

### R10-S84 — Cirac, Pérez-García, Schuch, Verstraete, Matrix product unitaries: structure, symmetries, and topological invariants
- **Citation/version:** J. I. Cirac, D. Pérez-García, N. Schuch, F. Verstraete, *Matrix product unitaries: structure, symmetries, and topological invariants*, J. Stat. Mech. (2017) 083105, DOI 10.1088/1742-5468/aa7e55; arXiv:1703.09188v2.
- **URL:** https://arxiv.org/abs/1703.09188
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: structure theory of Matrix Product Unitaries (MPUs); proves all MPUs have a strict causal cone, making them QCAs; canonical form (Theorem III.10, Fundamental Theorem of MPU) relating different MPU representations through local gauge; Index Theorem (Theorem IV.6) giving precise conditions for adiabatic connectivity, alternative derivation to GNVW; symmetries classification; Theorem III.8 equivalence characterization.
- **Hypotheses/scope/limits:** 1D MPU/QCA finite bond dimension, translation invariance; no higher-dimensional/continuum content.

### R10-S85 — Cirac, Pérez-García, Schuch, Verstraete, Matrix product states and projected entangled pair states: concepts, symmetries, theorems
- **Citation/version:** J. I. Cirac, D. Pérez-García, N. Schuch, F. Verstraete, *Matrix product states and projected entangled pair states: Concepts, symmetries, theorems*, Rev. Mod. Phys. **93**:045003 (2021), DOI 10.1103/RevModPhys.93.045003; arXiv:2011.12127.
- **URL:** https://arxiv.org/abs/2011.12127
- **Read:** Direct (full PDF; review).
- **Exact statements used:** abstract + Sec. IV: Fundamental Theorem of Matrix Product Vectors (Theorem IV.4, proportional/equal cases), Fundamental Theorems for PEPS (Theorem IV.9 for normal PEPS), parent Hamiltonians and gap statements (Theorems IV.12–IV.21), canonical forms/gauge freedom; area law section and bond-dimension discussion; tensor-network real-space RG flows.
- **Hypotheses/scope/limits:** 1D MPS and 2D PEPS mathematical results; no QCA dynamics beyond tensor-network unitaries; no continuum/Poincaré content.

### R10-S86 — Wolf, Verstraete, Hastings, Cirac, Area laws in quantum systems: mutual information and correlations
- **Citation/version:** M. M. Wolf, F. Verstraete, M. B. Hastings, J. I. Cirac, *Area laws in quantum systems: mutual information and correlations*, Phys. Rev. Lett. **100**:070502 (2008), DOI 10.1103/PhysRevLett.100.070502; arXiv:0704.3906.
- **URL:** https://arxiv.org/abs/0704.3906
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract + Sec. I: information contained in part of a system in thermal equilibrium obeys an area law; maximal information per unit area depends classically only on number of degrees of freedom, may diverge as 1/T in quantum systems; area law implied by finite correlation length when measured by mutual information; rigorous relation between area laws and correlations; all mixed PEPS obey area law; strict 1D area law implies exact finitely correlated state representation.
- **Hypotheses/scope/limits:** lattice spin systems; mutual information/correlations; finite temperature and ground/mixed states; no QCA dynamics.

### R10-S87 — Hastings, An area law for one dimensional quantum systems
- **Citation/version:** M. B. Hastings, *An Area Law for One Dimensional Quantum Systems*, J. Stat. Mech. (2007) P08024, DOI 10.1088/1742-5468/2007/08/P08024; arXiv:0705.2024.
- **URL:** https://arxiv.org/abs/0705.2024
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: proves an area law for entanglement entropy in gapped 1D quantum systems; bound grows rapidly (exponentially) with correlation length; gap/local interaction assumptions; implies Rényi-entropy bound for α<1 and MPS approximation; Lieb–Robinson bound used (Sec. II); Lemma 1 (gap/LR-based bound).
- **Hypotheses/scope/limits:** 1D gapped local Hamiltonian, finite-range bounded-strength interactions; not for critical/gapped-less systems; no QCA.

### R10-S88 — Schuch, Wolf, Verstraete, Cirac, Entropy scaling and simulability by matrix product states
- **Citation/version:** N. Schuch, M. M. Wolf, F. Verstraete, J. I. Cirac, *Entropy Scaling and Simulability by Matrix Product States*, Phys. Rev. Lett. **100**:030504 (2008), DOI 10.1103/PhysRevLett.100.030504; arXiv:0705.0292.
- **URL:** https://arxiv.org/abs/0705.0292
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract + Table I: clarifies relation between scaling of block entropies and efficient MPS simulability for von Neumann and Rényi entropies; even states obeying strict area law for von Neumann entropy are not necessarily approximable by MPS; applies to time evolution of translational-invariant systems.
- **Hypotheses/scope/limits:** 1D MPS approximation; entropy scaling; no QCA.

### R10-S89 — Verstraete, Wolf, Pérez-García, Cirac, Criticality, the area law, and the computational power of PEPS
- **Citation/version:** F. Verstraete, M. M. Wolf, D. Pérez-García, J. I. Cirac, *Criticality, the Area Law, and the Computational Power of Projected Entangled Pair States*, Phys. Rev. Lett. **96**:220601 (2006), DOI 10.1103/PhysRevLett.96.220601; arXiv:quant-ph/0601075.
- **URL:** https://arxiv.org/abs/quant-ph/0601075
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: PEPS representation induces entanglement-based hierarchy; lowest levels include critical, topological and RVB states; coherent versions of thermal states of any local 2D classical spin model correspond to PEPS that are ground states of local 2D quantum Hamiltonians; strict area-law scaling with power-law correlations; PEPS in cluster-state class can be computational resources for NP-hard problems.
- **Hypotheses/scope/limits:** 2D PEPS; no QCA dynamics.

### R10-S90 — Eisert, Cramer, Plenio, Area laws for the entanglement entropy — a review
- **Citation/version:** J. Eisert, M. Cramer, M. B. Plenio, *Area laws for the entanglement entropy — a review*, Rev. Mod. Phys. **82**:277 (2010), DOI 10.1103/RevModPhys.82.277; arXiv:0808.3773.
- **URL:** https://arxiv.org/abs/0808.3773
- **Read:** Direct (full PDF; review).
- **Exact statements used:** abstract + Sec. I–V: area laws in lattice models, black holes, quantum information; rigorous results in 1D and higher dimensions; bosonic vs fermionic differences; area laws related to velocity of information propagation (Lieb–Robinson); disordered/non-equilibrium/classical correlations/topological entanglement; quantitative connection to efficient numerical simulation (MPS, PEPS, entanglement renormalization); logarithmic corrections for critical fermions.
- **Hypotheses/scope/limits:** review; no QCA-specific theorem.

### R10-S91 — Lieb, Robinson, The finite group velocity of quantum spin systems
- **Citation/version:** E. H. Lieb, D. W. Robinson, *The finite group velocity of quantum spin systems*, Commun. Math. Phys. **28**:251–257 (1972), DOI 10.1007/BF01645779.
- **URL:** https://doi.org/10.1007/BF01645779
- **Read:** Reported (doi.org CSL metadata verified; original not fetched).
- **Exact statements used:** bibliographic record only; standard finite-propagation-speed bound cited by R10-S87 and used in R10-S17 (Chandrashekar et al.) as causality bound.
- **Hypotheses/scope/limits:** not re-inspected here; finite-range lattice spin interactions with bounded operator norms.

---

## Topic 7 — Continuum limits of QCA/QW, coarse-graining, tensor-network RG

### R10-S92 — Osborne, Continuum limits of quantum lattice systems
- **Citation/version:** T. J. Osborne, *Continuum Limits of Quantum Lattice Systems*, arXiv:1901.06124 (2019; no journal reference verified).
- **URL:** https://arxiv.org/abs/1901.06124
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: general procedure giving effective continuous descriptions of quantum lattice systems in terms of quantum fields; Hamiltonian setting; applies to distinguishable spins, bosons, fermions; works for arbitrary variational tensor-network states and produces computable non-Gaussian field states; extends mean-field fluctuation formalism of Hepp–Lieb to tensor-network states (MPS, PEPS) and continuous counterparts.
- **Hypotheses/scope/limits:** general framework/procedure; not a Lorentz-covariance or QCA-specific theorem; preprint.

### R10-S93 — Duranthon, Di Molfetta, Coarse-grained quantum cellular automata
- **Citation/version:** O. Duranthon, G. Di Molfetta, *Coarse-grained quantum cellular automata*, Phys. Rev. A **103**:032224 (2021), DOI 10.1103/PhysRevA.103.032224; arXiv:2011.04287.
- **URL:** https://arxiv.org/abs/2011.04287
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: coarse-grains color-blind QCAs following Goldilocks rules; (i) space-time grouping into cells of size N; (ii) project cell states onto borders; (iii) describe dynamics by border states ("signals"); (iv) construct coarse-grained dynamics for different N; discrete analog of Stokes law; in spacetime limit automaton converges to Dirac free Hamiltonian.
- **Hypotheses/scope/limits:** specific color-blind Goldilocks QCA family; projection onto borders; no general continuum-Lorentz theorem.

### R10-S94 — Vidal, Entanglement renormalization
- **Citation/version:** G. Vidal, *Entanglement Renormalization*, Phys. Rev. Lett. **99**:220405 (2007), DOI 10.1103/PhysRevLett.99.220405; arXiv:cond-mat/0512165.
- **URL:** https://arxiv.org/abs/cond-mat/0512165
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: real-space RG scheme on D-dimensional lattices; coarse-graining reduces entanglement of a block before truncation; 1D critical ground-state simulations with bounded effective site dimension; logarithmic computational effort; entanglement organized in layers at length scales.
- **Hypotheses/scope/limits:** lattice quantum systems, MERA ansatz; no QCA dynamics.

### R10-S95 — Levin, Nave, Tensor renormalization group approach to 2D classical lattice models
- **Citation/version:** M. Levin, C. P. Nave, *Tensor Renormalization Group Approach to Two-Dimensional Classical Lattice Models*, Phys. Rev. Lett. **99**:120601 (2007), DOI 10.1103/PhysRevLett.99.120601; arXiv:cond-mat/0611687.
- **URL:** https://arxiv.org/abs/cond-mat/0611687
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: simple real-space RG technique for 2D classical lattice models based on quantum entanglement/tensor network; demonstrates method on triangular-lattice Ising model.
- **Hypotheses/scope/limits:** 2D classical tensor networks; no QCA/quantum dynamics.

### R10-S96 — Evenbly, Vidal, Tensor network renormalization
- **Citation/version:** G. Evenbly, G. Vidal, *Tensor Network Renormalization*, Phys. Rev. Lett. **115**:180405 (2015), DOI 10.1103/PhysRevLett.115.180405; arXiv:1412.0732.
- **URL:** https://arxiv.org/abs/1412.0732
- **Read:** Direct (full PDF).
- **Exact statements used:** abstract: coarse-graining transformation for tensor networks; insertion of optimized unitary/isometric tensors (disentanglers and isometries); removes short-range entanglement at each step; recovers scale invariance at criticality; proper RG flow with correct fixed-point structure; demonstrated on 2D classical Ising model; bond-dimension scaling comparison with TRG.
- **Hypotheses/scope/limits:** tensor-network states/partition functions; numerical (bond-dimension truncation); no QCA/Lorentz continuum limit.
