# Lane W9 — Round 9 primary-source ledger (emergent structure / CRG on boundary transducers)

Narrative ledger and novelty verdicts: `sources/round9_findings.md`. Claim rows: `sources/round9_claims.tsv`.

**Legend.** **Direct** = statement/definition/theorem read in the extracted primary text (PDF/HTML/XML fetched by this lane). **Abstract/metadata** = only the official abstract/metadata was fetched (full text blocked or out of reach). **Reported** = bibliographic record (Crossref/OpenAlex) or explicit statement inside an inspected source, without inspecting the primary text. **Inference** = this lane's audit judgement. **Conditional** = depends on an unverified hypothesis.

**Validation note (Round 9).** No automated `source_check` tool was available in this worker's tool allowlist; verification used direct HTTP fetch (`curl`) of arXiv PDFs, open-access PDFs, PMC HTML/XML, Crossref/OpenAlex metadata, followed by manual reading of the extracted text. Fetch failures/blockers this round: Cloudflare/paywall HTML pages for Elsevier/ScienceDirect, MIT Press, PNAS/OUP direct PDF, Springer chapter PDF, HAL `document` endpoints, AMS, IOP, JPSJ, and some university repositories. Those items are marked **Reported** or **Abstract/metadata**, never **Direct**. One downloaded file (`wolfram1984.pdf`) turned out to be a different Complex Systems article (Jakubowski 1996) because of a guessed URL; it is not used as a Wolfram 1984 source. The `arXiv` export API rate-limited during this session; search/listing used `arxiv.org/search` HTML and Crossref/OpenAlex instead.

**Round-8 material reused without re-fetch (not counted in the Round-9 source count):** R8A-S01 Martin–Odlyzko–Wolfram 1984; R8A-S02 Allouche–von Haeseler–Peitgen–Petersen–Skordev 1997; R8A-S03 Rowland–Yassawi 2020; R8A-S08 CSLib Hankel/Fliess Lean docs; R8B-S01 Neary–Woods 2006; R8B-S03 Cook 2009; R8B-S04 Lindgren–Nordahl 1990; R8B-S06 Ollinger 2009; R8B-S08 Martínez et al. 2016. Consult `sources/round8_sources.md` for exact statements and verification status. Where this file says "reused R8", the claim is carried as Round-8 context, not re-audited here.

---

## Topic 1 — CA renormalization / coarse-graining and computational RG

### R9-S01 — Israeli, Goldenfeld, Coarse-graining of cellular automata, emergence, and the predictability of complex systems
- **Citation/version:** N. Israeli, N. Goldenfeld, *Coarse-graining of cellular automata, emergence, and the predictability of complex systems*, Phys. Rev. E **73**(2):026203 (2006), DOI 10.1103/PhysRevE.73.026203; arXiv:nlin/0508033v1 (24 Aug 2005, 18 pp.).
- **URL:** https://arxiv.org/abs/nlin/0508033 ; https://arxiv.org/pdf/nlin/0508033
- **Read:** Direct (full PDF).
- **Exact statements used:**
  - Sec. III: coarse-graining defined as a real-space renormalization scheme: supercell projection `P : {S_A}^N -> {S_B}`, `b_k = P(a_{Nk},...,a_{Nk+N-1})`, irreversible `P`.
  - Eq. (1): commutation/exactness condition `P · f_A^T · a(0) = f_B · P · a(0)` for every initial condition `a(0)`; Eq. (2) repeated application `P · f_A^{T t} · a(0) = f_B^t · P · a(0)`.
  - Sec. III ("Coarse-graining procedure"): supercell CA `A_N` runs `A` for `N` steps; time scale `T=N`; projection single-valuedness Eq. (4) `P(f_{A_N}[x1,x2,x3]) = P(f_{A_N}[y1,y2,y3])` whenever `P(x_i)=P(y_i)`; matrix equation Eq. (5) `P · A_N = B · P_3`.
  - Sec. IV–V: many elementary CA are coarse-grainable in space and time; "coarse-grainability of local processes"; Sec. VI summary claims the RG flows induce a partial hierarchy of ECA rules and report a scaling law; authors claim universal/undecidable CA can be predictable at a coarse-grained level.
- **Hypotheses/scope/limits:** 1D nearest-neighbour CA; exact deterministic commutation; spatial supercells + stroboscopic time `T=N`; no probabilistic/mixed-future coarse-graining; no minimal behavioural quotient, no state-count/cost tuple, no finite-horizon boundary transducer, no moving/Galilean frame. The "predictability" claim is about the coarse-grained rule, not about exact microstate prediction or state-cost lower bounds.

### R9-S02 — Edlund, Nilsson Jacobi, Renormalization of cellular automata and self-similarity
- **Citation/version:** E. Edlund, M. Nilsson Jacobi, *Renormalization of Cellular Automata and Self-Similarity*, J. Stat. Phys. **139**(6):972–984 (2010; online 28 Apr 2010), DOI 10.1007/s10955-010-9974-z; arXiv:1108.3982v1 (19 Aug 2011).
- **URL:** https://arxiv.org/abs/1108.3982 ; https://arxiv.org/pdf/1108.3982
- **Read:** Direct (full PDF).
- **Exact statements used:**
  - Sec. 2.1 matrix formulation of CA; Sec. 2.2 coarse-graining of PCA: block alphabet `S^N`, block dynamics `Q`, projection matrix `Π`; commuting diagram Eq. (4); exact existence condition Eq. (5) `Π · Q⋄ = P̃⋄ · (Π ⊗ Π)` (and square-lattice analogue); pseudoinverse solution Eq. (6).
  - Sec. 2.3 renormalization of PCA: Eqs. (7)–(10) define `R_N(P)` using products of transfer matrices and weighted pseudoinverse; "exact coarse-graining" restrictions may be only approximately fulfilled.
  - Sec. 3.3 deterministic fixed points: reproduces the 21 fixed points of the Israeli–Goldenfeld diagram; rules 60, 90, 102, 150 (and 0↔1 symmetries) are critical; Jacobian of the RG transformation at these points has all allowed directions with `|λ_i|>1`, hence unstable under any finite noise; Fig. 3 illustrates rule 60 fractal destroyed by 0.4% perturbation.
  - Sec. 3.4: only non-deterministic fixed points found are directed percolation (Domany–Kinzel on diamond lattice; three on square lattice).
  - Sec. 4 Summary: deterministic self-similar CA "do not define any interesting universality classes"; the only non-trivial universality class among two-state 1D nearest-neighbour PCA is directed percolation (authors note this is not a definite proof; limited deterministic projections).
- **Hypotheses/scope/limits:** probabilistic CA on square/diamond lattices; algebraic RG; approximate solutions via pseudoinverse/stationary weights. No minimal realization, no state-count cost, no moving frames, no finite-horizon transducer.

### R9-S03 — Song, Grochow, An improved algorithm for coarse-graining cellular automata
- **Citation/version:** Y. Song, J. A. Grochow, *An Improved Algorithm for Coarse-Graining Cellular Automata*, arXiv:2012.12153v1 (22 Dec 2020, 8 pp.; no journal reference found).
- **URL:** https://arxiv.org/abs/2012.12153 ; https://arxiv.org/pdf/2012.12153
- **Read:** Direct (full PDF).
- **Exact statements used:** fundamental coarse-graining equation Eq. (1) `P(f_A^N(x1,x2,x3)) = f_B(P(x1),P(x2),P(x3))` for all `x_i ∈ S_A^N`; previous brute-force search doubly exponential in `N`; backtracking search (Algorithm) with symmetry reduction is complete; exhaustive search up to supercell size `N=7`; reports 56 new coarse-grainings at larger supercells (26 up to symmetry), all at `N=5` or `6`; no new pairs at `N=7`; raises the mathematical question of proving completeness/NEXP-completeness.
- **Hypotheses/scope/limits:** ECA (1D, 2-state, nearest-neighbour); deterministic exact coarse-graining between rules; computational search, not a cost/state-count theorem; no transducer minimization, no frame changes.

### R9-S04 — Bagnoli, Rechtman, Phase transitions of cellular automata
- **Citation/version:** F. Bagnoli, R. Rechtman, *Phase Transitions of Cellular Automata*, in *Probabilistic Cellular Automata* (P.-Y. Louis, F. R. Nardi, eds.), Emergence, Complexity and Computation **27**, Springer (2018), pp. 215–236, DOI 10.1007/978-3-319-65558-1_15; arXiv:1409.4284v1 (15 Sep 2014).
- **URL:** https://arxiv.org/abs/1409.4284
- **Read:** Direct (PDF; abstract/intro and section structure inspected).
- **Exact statements used:** review of phase transitions in CA: density transitions, damage spreading, dilution of deterministic rules, asynchronism-induced transitions, synchronization, chaotic transitions, topology effects; improved mean-field techniques and phenomenological renormalization group approach.
- **Relevance:** shows the "renormalization group / criticality / universality" reading of CA is established prior art, but in a statistical-mechanical phase-transition sense, not a boundary-transducer state-cost CRG.

### R9-S05 — Costa, de Melo, Coarse graining of partitioned cellular automata
- **Citation/version:** P. C. S. Costa, F. de Melo, *Coarse Graining of Partitioned Cellular Automata*, arXiv:1905.10391v1 (24 May 2019, rev. 5 May 2022); OpenAlex records journal version J. Cellular Automata **15**:305–311 (journal metadata not independently fetched).
- **URL:** https://arxiv.org/abs/1905.10391
- **Read:** Direct (PDF; abstract, definitions and coarse-graining sections).
- **Exact statements used:** Definition 1 (partitioned CA); local coarse-graining construction (Sec. on "The coarse graining procedure"); spatial and temporal coarse-graining of partitioned CAs; several examples where a deterministic PCA coarse-grains to a stochastic effective dynamics; lost information related to particle number in lattice-gas examples.
- **Relevance/limits:** prior for local coarse-graining yielding stochastic macro-dynamics; no minimal state count or boundary transducer, no cost tuple.

### R9-S06 — Duranthon, Di Molfetta, Coarse-grained quantum cellular automata
- **Citation/version:** O. Duranthon, G. Di Molfetta, *Coarse-grained quantum cellular automata*, Phys. Rev. A **103**(3):032224 (2021), DOI 10.1103/PhysRevA.103.032224; arXiv:2011.04287v4 (9 Nov 2020; rev. 1 Apr 2021).
- **URL:** https://arxiv.org/abs/2011.04287
- **Read:** Direct (PDF; abstract/introduction/procedure).
- **Exact statements used:** procedure groups spacetime cells of size `N`; projects cell states onto borders; describes overall dynamics by border states called "signals"; constructs coarse-grained dynamics for different `N`.
- **Relevance/limits:** adjacent prior for keeping boundary ("border"/signal) degrees of freedom under coarse-graining; quantum (CPTP) setting; no behavioural quotient/minimality/cost theorem.

---

## Topic 2 — minimal transducers, behavioural realization, Myhill–Nerode/causal states in CA spacetime

### R9-S07 — Shalizi, Crutchfield, Computational mechanics: pattern and prediction, structure and simplicity
- **Citation/version:** C. R. Shalizi, J. P. Crutchfield, *Computational Mechanics: Pattern and Prediction, Structure and Simplicity*, J. Stat. Phys. **104**(3–4):817–879 (2001), DOI 10.1023/A:1010388907793; arXiv:cond-mat/9907176v2 (19 Jun 2000).
- **URL:** https://arxiv.org/abs/cond-mat/9907176
- **Read:** Direct (full PDF).
- **Exact statements used:** causal states defined by equality of conditional future distributions (`ε(←s)` Eq. (16)/(17)); statistical complexity `C_μ = H[S]`; **Theorem 1** causal states are maximally prescient; **Theorem 2** causal states are minimal (`C_μ(R̂) ≥ C_μ(S)` for all prescient rivals); **Theorem 3** uniqueness up to invertible map (a.e.); **Theorem 4** ε-machines are minimally stochastic; **Theorem 5** bounds of excess; Lemmas 1–8 (incl. refinement lemma). Definitions of effective states and prescient rivals require probabilistic stationary processes.
- **Hypotheses/scope/limits:** stochastic time-series processes; asymptotic future distributions; minimality in statistical complexity (`H[states]`), not in bit-cost of a deterministic finite-horizon boundary transducer; no CA spacetime regions; no moving frame; no composition-minimization cost theorem.

### R9-S08 — Shalizi, Causal architecture, complexity and self-organization in time series and cellular automata (PhD thesis)
- **Citation/version:** C. R. Shalizi, *Causal Architecture, Complexity and Self-Organization in Time Series and Cellular Automata*, PhD thesis, University of Wisconsin–Madison (May 2001), 140+ pp.
- **URL:** http://csc.ucdavis.edu/~cmg/compmech/pubs/CRS-thesis.pdf
- **Read:** Direct (full PDF).
- **Exact statements used (chapter/section/theorem numbers from TOC and text):**
  - Ch. 9: Def. 31 particle (set of finite-width wedges `α_j` with `Φ(Λα_jΛ') = Λα_{(j+1) mod p}Λ'`); Def. 32 intrinsic periodicity `P(α)`; Def. 33 structural complexity `C(α)`; Sec. 9.2.2 "Domain Transducer View of Particle Phases" (wedges mapped 1-1 to transducer-state sequences Eq. (9.5)); Sec. 9.4–9.5: Lemma 22/26, Theorem 17 Hordijk's Rule; Sec. 9.5.4 ECA 110 (Λ0: `T=1`, `S=14`; β `P=15,d=4`; κ `P=42,d=14`; bound 3; exactly 3 interactions).
  - Ch. 10 "Spatio-temporal Computational Mechanics": Def. 34 global causal state; Def. 35 local effective state; Lemma 27 Old Country Lemma (spatial); Def. 36 local prescience; Def. 41 local causal state on past light cones; Lemma 29 conditional independence; **Theorem 18** prescience, **Theorem 19** minimality, **Theorem 20** uniqueness of local causal states; Lemma 31 Patch Composition Lemma and **Theorem 23** Global Composition Theorem; Lemma 32–35 determinism/path independence of transitions; Def. 42 causal parents, **Theorem 24** temporal Markov property; Conjecture 2 local causal states form a Markov random field; Def. 43 domain (submachine strongly connected in spatial directions), Def. 44 defect, Def. 45 d-brane, Def. 46 particle (defect machine strongly connected in time, bounded spatial extent); Conjecture 3 domain/particle emergence; Sec. 10.6.1 ECA 54 (8 local causal states, depth 2), Sec. 10.6.2 ECA 110 (31 causal states at depth 3; Λ0 s=14/p=7, 14-state chain).
  - Ch. 11: Def. 49 Emergent Process (derived process with greater predictive efficiency), Def. 50 Intrinsic Emergence; Sec. 11.2.2 "Emergent Structures Are Sub-Machines of the ε-Machine" (domains and particles as ε-machine sub-machines/filters); Ch. 11.4 "Things That Are Not Yet Theorems".
- **Hypotheses/scope/limits:** probabilistic stationary spatiotemporal processes; infinite light-cone limits; prescience/minimality in entropy, not exact deterministic finite-horizon quotient state counts; reconstruction is statistical (consistent/PAC under finite-depth sufficiency hypotheses, Sec. 10.4.5); no cost tuple; no explicitly moving coordinate frame (`x→x−vt`) or Galilean transform.

### R9-S09 — Crutchfield, Hanson, Turbulent pattern bases for cellular automata
- **Citation/version:** J. P. Crutchfield, J. E. Hanson, *Turbulent pattern bases for cellular automata*, Physica D **69**(3–4):279–301 (1993), DOI 10.1016/0167-2789(93)90092-F; SFI Technical Report 93-03-010.
- **URL:** DOI; PDF via CiteSeerX (10.1.1.48.3602).
- **Read:** Direct (full PDF).
- **Exact statements used:** regular domains defined as temporally invariant, spatially homogeneous regular languages; **Proposition** (Sec. 3.1) domains `Λ0, Λ1` are regular domains (computer proof via FME operator); domain transducer filter constructed (Fig. 4); **Appendix B** filter construction procedure "guarantees that the resulting transducer is minimal—i.e., that there is no transducer having fewer states that implements the same filtration task", and "can be fully automated"; Sec. 3.2 pattern quantifiers (topological entropy via eigenvalue, metric entropy/complexity).
- **Hypotheses/scope/limits:** spatial 1D filter on a regular domain/wall classification task; minimality relative to that filtration task, not minimal boundary transducer of a spacetime region or minimal behaviour of all boundary-observable futures; no moving-region cost.

### R9-S10 — Hanson, Crutchfield, Computational mechanics of cellular automata: an example
- **Citation/version:** J. E. Hanson, J. P. Crutchfield, *Computational mechanics of cellular automata: An example*, Physica D **103**(1–4):169–189 (1997), DOI 10.1016/S0167-2789(96)00259-X; SFI Working Paper 95-10-095.
- **URL:** DOI; PDF via CiteSeerX (10.1.1.48.8487).
- **Read:** Direct (full PDF).
- **Exact statements used:** ECA rule 54; **Proposition** (Sec. 4.1) regular language `Λ54` is a period-2 temporal domain; Sec. 4.1 introduces the **space-time machine (path automaton)**, a finite state machine scanning CA spacetime via spacelike or timelike moves (alphabet `{0_s,0_t,1_s,1_t}`); Sec. 4.2 domain filter; Sec. 4.3 **Lemma** invertibility of domain filter outside defect-free strings, **Proposition** deterministic equation of motion `Φ̂54(z_t)` Eq. (4) via machine composition; Sec. 5.1 fundamental particles `α, β, γ±`; Sec. 5.2 Table 1 fundamental interactions; Sec. 5.3 statistics/completeness of particle catalog (notes not provably complete).
- **Hypotheses/scope/limits:** ECA 54; hand-constructed causal-mechanics machines; no automatic discovery of domains (filter is built from discovered domain); no minimal state cost for finite spacetime region; no moving-region optimization.

### R9-S11 — Hordijk, Shalizi, Crutchfield, Upper bound on the products of particle interactions in cellular automata
- **Citation/version:** W. Hordijk, C. R. Shalizi, J. P. Crutchfield, *Upper bound on the products of particle interactions in cellular automata*, Physica D **154**(3–4):240–258 (2001), DOI 10.1016/S0167-2789(01)00252-4; arXiv:nlin/0008038v3 (31 Jan 2001).
- **URL:** https://arxiv.org/abs/nlin/0008038
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. IV Def. 1 particle, Def. 2 intrinsic periodicity, Def. 3 structural complexity; Sec. VI **Theorem 1** (Hordijk's Rule) `n_{αβ} ≤ P(α)P(β)Δv / (T(Λ_i) S(Λ_i))` Eq. (20); Lemmas 1–9; Sec. VII.D ECA 110: β (`P=15,d=4`), κ (`P=42,d=14`), bound 3, exactly 3 products; notes ECA 110 particle catalog not provably complete; bound tight in checked examples.
- **Hypotheses/scope/limits:** periodic domains, temporally periodic particles; upper bound on distinct interaction products; no minimal boundary transducer or cost/state count for moving regions; no general automatic algorithm.

### R9-S12 — McTague, Crutchfield, Automated pattern detection—an algorithm for constructing optimally synchronizing multi-regular language filters
- **Citation/version:** C. S. McTague, J. P. Crutchfield, *Automated Pattern Detection—An Algorithm for Constructing Optimally Synchronizing Multi-Regular Language Filters*, Theoretical Computer Science **359**(1–3):306–328 (2006), DOI 10.1016/j.tcs.2006.05.002; arXiv:cs/0410017v1 (7 Oct 2004; SFI WP 04-09-027).
- **URL:** https://arxiv.org/abs/cs/0410017
- **Read:** Direct (full PDF).
- **Exact statements used:** multi-regular language filtering problem; **Algorithm 1** stack-based exact method (Prop. 1 correctness; Prop. 3 worst-case), **Algorithm 2** transducer approximation (Prop. 4/5), **Algorithm 3** computes coarsest compatible refinements `Γ'(s)` and **Prop. 6** termination/coarsest; **Lemma 2** canonical injection; synchronizing/minimal filter construction; applied to CA domains.
- **Hypotheses/scope/limits:** 1D spatial stream segmentation into regular languages; minimal synchronizing multi-regular filter; not a behavioural quotient of a spacetime region's boundary transducer; no finite-horizon cost theorem.

### R9-S13 — Shalizi, Haslinger, Rouquier, Klinkner, Moore, Automatic filters for the detection of coherent structure in spatiotemporal systems
- **Citation/version:** C. R. Shalizi, R. Haslinger, J.-B. Rouquier, K. L. Klinkner, C. Moore, *Automatic filters for the detection of coherent structure in spatiotemporal systems*, Phys. Rev. E **73**(3):036104 (2006), DOI 10.1103/PhysRevE.73.036104; arXiv:nlin/0508001v1 (29 Jul 2005).
- **URL:** https://arxiv.org/abs/nlin/0508001
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. II local sensitivity filter (discrete Lyapunov; perturbation of autonomous objects); Sec. III local statistical complexity filter based on local causal states (`C(→r,t)`), Sec. III.B reconstruction algorithm (pseudo-code Fig. 7); Sec. IV applications to ECA 110, 54, 22, 146: particles stand out on clean backgrounds without hand-crafted filters; rule 110/54 have different backgrounds and particles; correlation of sensitivity vs complexity fields for rule 110 is 0.014; depth 2 often sufficient, depth 3 used; rule 41 needed past depth 5; Sec. V conclusions.
- **Hypotheses/scope/limits:** empirical/statistical automatic filter for ECA/cyclic CA; no exact minimal transducer, no state-cost theorem, no proof of global optimality.

### R9-S14 — Rupe, Crutchfield, Local causal states and discrete coherent structures
- **Citation/version:** A. Rupe, J. P. Crutchfield, *Local causal states and discrete coherent structures*, Chaos **28**(7):075312 (2018), DOI 10.1063/1.5021130; arXiv:1801.00515v1 (1 Jan 2018).
- **URL:** https://arxiv.org/abs/1801.00515
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. III.A: local causal state field `S=ε(x)`; **Definition** of pure domain field via temporal shift `σ_p(S_Λ)=S_Λ` (Eq. 10) and spatial shifts `σ_{s_n}(S_Λ)=S_Λ` (Eq. 11); domain submachine and spacetime machine (automaton) of local causal states; Sec. III.B **Definition** of coherent structure `Γ` as a contiguous non-domain region with (1) spatial locality and (2) Lagrangian temporal persistence within depth-1 future lightcone; semantic filters using `S=ε(x)` or DPID filter `T=τ(x)`; Sec. IV.A ECA explicit vs hidden symmetry domains (ECA 110 s=14, p=7; ECA 22 hidden); DPID comparison; Sec. IV coherent structures in ECA.
- **Hypotheses/scope/limits:** behaviour-driven, probabilistic/heuristic local causal-state reconstruction; domains/coherent structures as symmetry/deviation; no state-count cost minimization, no exact deterministic finite-horizon quotient, no moving-region speed optimization, no natural-boundary minimization theorem.

### R9-S15 — Rupe, Crutchfield, Spacetime symmetries, invariant sets, and additive subdynamics of cellular automata
- **Citation/version:** A. Rupe, J. P. Crutchfield, *Spacetime Symmetries, Invariant Sets, and Additive Subdynamics of Cellular Automata*, arXiv:1812.11597v1 (30 Dec 2018).
- **URL:** https://arxiv.org/abs/1812.11597
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. III **Def. 1** domain as set of irreducible sofic shift spaces with factor-map temporal invariance; **Def. 2** pure domain field via spacetime symmetry translations; **Lemma 1** explicit symmetry domain configuration periodic orbit; Sec. IV **Def. 3/4** `φ_β`-linearization and `L`-restriction; **Theorem 1** every nonzero linear CA is a factor map from full shift to itself; **Theorem 2** lookup table restricted to explicit symmetry domain linearizes to identity at integer multiples of temporal period; Conjecture 1 domain correspondence; Conjecture 2 nonadditive CA sofic; **Sec. IV.A.1 "Causal asymmetry of Rule 60"**: standard lightcones yield multiple local causal states and no obvious symmetry for rule 60, whereas skewed half-lightcones adapted to the left-only dependence `a60=(1,1,0)` yield a single local causal state.
- **Hypotheses/scope/limits:** CA domains/symmetries/additive subdynamics; local causal states are behaviour-driven; no minimal transmitter cost; the Rule 60 result is a direct prior witness that lightcone/frame shape changes the causal-state decomposition.

### R9-S16 — Rupe, Crutchfield, Spacetime autoencoders using local causal states
- **Citation/version:** A. Rupe, J. P. Crutchfield, *Spacetime Autoencoders Using Local Causal States*, arXiv:2010.05451v1 (12 Oct 2020), 7 pp.
- **URL:** https://arxiv.org/abs/2010.05451
- **Read:** Direct (full PDF).
- **Exact statements used:** local causal states as latent fields; stochastic decoding/`ε^{-1}` back to observable fields; Markov shielding/Markovian latent dynamics; forecasting experiments (e.g., Fig. forecast at T=199); framing as spacetime autoencoder.
- **Hypotheses/scope/limits:** data-driven/statistical forecasting; no exact minimization/cost theorem; no discrete moving-region transducer.

---

## Topic 3 — gliders/particles/solitons: catalogs and automatic discovery/detection

### R9-S17 — Wuensche, Classifying cellular automata automatically: finding gliders, filtering, and relating space-time patterns, attractor basins, and the Z parameter
- **Citation/version:** A. Wuensche, *Classifying Cellular Automata Automatically: Finding Gliders, Filtering, and Relating Space-Time Patterns, Attractor Basins, and the Z Parameter*, Complexity **4**(3):47–66 (1999; received Jan 1998, accepted Aug 1998), DOI 10.1002/(SICI)1099-0526(199901/02)4:3<47::AID-CPLX9>3.0.CO;2-V.
- **URL:** DOI; PDF via CiteSeerX (10.1.1.45.118) and brainmaps.org/pdf/ca1.pdf.
- **Read:** Direct (full PDF).
- **Exact statements used:** automatic classification of CA rules by variance of input-entropy over time; identifies rules supporting interacting gliders and related complex dynamics; automatic filtering of CA space-time patterns to show gliders/emergent configurations; DDLab software; correlation with attractor-basin in-degree distribution and Z parameter; 1D CA; defines glider attributes (velocity 0..r per time-step, temporal period, width, phase).
- **Relevance/limits:** automatic glider discovery/filtering is prior art; classification is heuristic/statistical, not an exact minimal boundary transducer.

### R9-S18 — Seck-Tuoh-Mora, Medina-Marin, Hernández-Romero, Martínez, Mean-field analysis with random perturbations to detect gliders in cellular automata
- **Citation/version:** J. C. Seck-Tuoh-Mora, J. Medina-Marin, N. Hernández-Romero, G. J. Martínez, *Mean-Field Analysis with Random Perturbations to Detect Gliders in Cellular Automata*, Mathematics **11**(20):4319 (2023), DOI 10.3390/math11204319.
- **URL:** https://doi.org/10.3390/math11204319 ; https://www.mdpi.com/2227-7390/11/20/4319/pdf
- **Read:** Direct (full PDF).
- **Exact statements used:** modifies mean-field approximation with random perturbations of the local rule; detects CAs capable of gliders in periodic background *without running evolutions*; tested on ECA and 4–9 state CAs; Fig. 6 lists ECA detected; periodic background condition; no transducer/cost claim.
- **Relevance/limits:** prior art for automatic glider/non-trivial CA detection via rule-analysis; does not construct a minimal moving-region transducer or certify exact gliders.

### R9-S19 — Cook, Universality in elementary cellular automata
- **Citation/version:** M. Cook, *Universality in Elementary Cellular Automata*, Complex Systems **15**(1):1–40 (2004), DOI 10.25088/ComplexSystems.15.1.1.
- **URL:** https://content.wolfram.com/sites/13/2023/02/15-1-1.pdf
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. 2.3 glider systems; Sec. 3 "The Gliders of Rule 110": ether is periodic lattice with horizontal period 14; Fig. 4 shows "all of the known gliders in Rule 110" (A, A_n, B, B̄_n, B̂_n, C_1–C_3, D_1–D_2, E_n, Ē, F, G_n, H, glider gun); Fig. 5 periods/widths `(t,x)` and `(ΔA,ΔB)` velocities; glider width mod 14 and conserved offset; "Gliders are named by the same letter iff they have the same slope"; note many gliders rare/not arising naturally.
- **Hypotheses/scope/limits:** hand-discovered/complete-for-known catalog; not an automatic discovery algorithm, not a minimal transducer, not a cost/lower-bound theorem. (Universality scope was already audited in Round 8.)

### R9-S20 — Martínez, McIntosh, Seck-Tuoh-Mora, Chapa Vergara, Determining a regular language by glider-based structures called phases fi_1 in Rule 110
- **Citation/version:** G. J. Martínez, H. V. McIntosh, J. C. Seck-Tuoh-Mora, S. V. Chapa Vergara, *Determining a regular language by glider-based structures called phases fi_1 in Rule 110*, arXiv:0706.3348v1 (22 Jun 2007); header states accepted for special issue of Journal of Cellular Automata; OpenAlex records JCA **3**(3):231–270 (2008) (journal metadata not independently fetched).
- **URL:** https://arxiv.org/abs/0706.3348
- **Read:** Direct (full PDF).
- **Exact statements used:** represents Rule 110 initial conditions by a finite subset of regular expressions extracted from de Bruijn diagrams and tiles; glider phases `fi_1`; coding via phases; no minimal-state/cost claims.
- **Relevance/limits:** prior for systematic/automated glider-based regular-language coding in Rule 110; no minimal boundary transducer or cost.

### R9-S21 — Martínez, Adamatzky, Chen, Chua, On soliton collisions between localizations in complex ECA: rules 54 and 110 and beyond
- **Citation/version:** G. J. Martínez, A. Adamatzky, F. Chen, L. Chua, *On Soliton Collisions between Localizations in Complex Elementary Cellular Automata: Rules 54 and 110 and Beyond*, Complex Systems **21**(2):117–142 (2012), DOI 10.25088/ComplexSystems.21.2.117; arXiv:1301.6258v1 (26 Jan 2013).
- **URL:** https://arxiv.org/abs/1301.6258
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. 3.1 solitons in ECA Rule 110; Sec. 3.2 solitons in ECA Rule 54; Sec. 3.3 ECA with memory; Sec. 3.4 computing with CA solitons; collision-based localizations.
- **Relevance/limits:** prior for soliton/glider collision catalogs in Rules 54/110; no minimal transducer/cost.

### R9-S22 — Martínez, Adamatzky, McIntosh, Complete characterization of structure of rule 54
- **Citation/version:** G. J. Martínez, A. Adamatzky, H. V. McIntosh, *Complete Characterization of Structure of Rule 54*, Complex Systems **23**(3):259–293 (2014), DOI 10.25088/ComplexSystems.23.3.259; arXiv:1410.3096v1 (12 Oct 2014).
- **URL:** https://arxiv.org/abs/1410.3096
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. 3.1 tiles in Rule 54; Sec. 3.2 gliders in Rule 54; Sec. 3.3 De Bruijn diagram; Sec. 3.4 scalar diagram/Garden of Eden; **Sec. 3.4.2 "An Abstract Machine for Rule 54"** (subset diagram recognizes regular language of Rule 54, automata-theoretic recognition); Sec. 4 cycle diagrams/attractors; Sec. 5 encodings of gliders in regular expressions (`#1(#2,pi)` Eq. (8)), Table 5 periodic structures; Sec. 5.1–5.5 self-organisation/unlimited growth/holes/memory/computing potential.
- **Relevance/limits:** prior for Rule 54 particle/glider catalog and automaton/regular-language representations; no minimal boundary transducer/cost.

### R9-S23 — Redeker, Gliders and ether in Rule 54
- **Citation/version:** M. Redeker, *Gliders and Ether in Rule 54*, in AUTOMATA 2010 (N. Fatès, J. Kari, T. Worsch, eds.), pp. 299–308; arXiv:1007.2920v1 (17 Jul 2010).
- **URL:** https://arxiv.org/abs/1007.2920
- **Read:** Direct (full PDF).
- **Exact statements used:** "flexible time" formalism; Sec. 2 local interactions/rule 54/situations/reactions; Sec. 3 triangles/reaction system; Sec. 4 ether and gliders; algebraic formulas characterizing ether/gliders; no transducer/cost.
- **Relevance/limits:** prior for glider/ether characterization in Rule 54 and alternative (flexible-time) slicing of spacetime.

### R9-S24 — Redeker, A language for particle interactions in Rule 54 and other cellular automata
- **Citation/version:** M. Redeker, *A Language for Particle Interactions in Rule 54 and Other Cellular Automata*, Complex Systems **26**(1):39–70 (2017), DOI 10.25088/ComplexSystems.26.1.39; arXiv:1012.0158v3 (v1 1 Dec 2010).
- **URL:** https://arxiv.org/abs/1012.0158
- **Read:** Direct (full PDF).
- **Exact statements used:** formalism for particles on periodic background applicable to all 1D CA; **Theorem 1 (Particle Collisions):** for particles of types `(m,n)` and `(m',n')` with `p` left of `p'`, approach iff `nm'>mn'`, recede iff `nm'<mn'`, otherwise keep distance; if they collide there are `nm'` possible interactions; four most common Rule 54 particles; all two-particle collisions; no other particles arise under stated assumptions (two particles); stable/created classification.
- **Hypotheses/scope/limits:** periodic background; two-particle collisions; algebraic particle interaction language; no minimal boundary transducer/cost.

### R9-S25 — Redeker, Flexible time and ether in one-dimensional cellular automata (PhD thesis)
- **Citation/version:** M. Redeker, *Flexible Time and Ether in One-dimensional Cellular Automata*, PhD thesis, University of the West of England, Bristol (December 2013); arXiv:1403.0193v1 (2 Mar 2014).
- **URL:** https://arxiv.org/abs/1403.0193
- **Read:** Direct (full PDF; TOC + Ch. 1–4 relevant parts).
- **Exact statements used:** "Flexible Time" unifies finite sets of cells at different times into objects; "achronal situations" as alternative to a global simultaneous time slice, motivated by finite speed of light/relativity and Zuse/Gosper spacetime schemes; Def. 3.10 closure; Ch. 2 labels computational mechanics (Crutchfield–Hanson) and grouping/supercells (Delorme–Mazoyer–Ollinger–Theyssier) as prior approaches; Sec. on Rule 54 ether formation partial proof (fragment arises with probability 1).
- **Relevance/limits:** prior for non-standard time slicings/frames in 1D CA; not a Galilean moving-frame theorem, not a cost/transducer minimization.

### R9-S26 — Redeker, Adamatzky, Martínez, Expressiveness of elementary cellular automata
- **Citation/version:** M. Redeker, A. Adamatzky, G. J. Martínez, *Expressiveness of Elementary Cellular Automata*, Int. J. Mod. Phys. C **24**(3):1350010 (2013), DOI 10.1142/S0129183113500101; arXiv:1212.2846v1 (12 Dec 2012).
- **URL:** https://arxiv.org/abs/1212.2846
- **Read:** Direct (full PDF; abstract/intro/definitions).
- **Exact statements used:** expressiveness parameter of 1D CA; phenomenological classification (types P, P2, etc.) roughly analogous but not identical to Wolfram classes; notes Rule 54 belongs to Wolfram class 4 but has a different type in their scheme; classification depends on chosen criteria.
- **Relevance/limits:** prior evidence that CA classes are criterion-dependent (classification non-invariance), but not a frame/cost witness.

### R9-S27 — Pivato, Defect particle kinematics in one-dimensional cellular automata
- **Citation/version:** M. Pivato, *Defect particle kinematics in one-dimensional cellular automata*, Theoretical Computer Science **377**(1–3):205–228 (2007), DOI 10.1016/j.tcs.2007.03.014; arXiv:math/0506417v2 (14 Feb 2007).
- **URL:** https://arxiv.org/abs/math/0506417
- **Read:** Direct (full PDF).
- **Exact statements used:** defect defined relative to a `Φ`-invariant subshift; **Theorem 2.1** defect dynamics decomposes according to a finite dynamical system `(X,ξ)`; **Theorem 3.3** motion includes deterministic/generalized random-walk regimes; **Corollary 3.6**; **Prop. 4.1/4.2** encodings allow complex motion emulating Turing machines/pushdown automata; consequence: some questions about defect behavior are formally undecidable; Lemma 1.1 velocity bounds.
- **Hypotheses/scope/limits:** 1D CA defects/particles relative to invariant subshifts; kinematics classification; not a minimal transducer of a moving region, not a cost/minimization criterion; does show moving objects can encode computation.

### R9-S28 — Pivato, Spectral domain boundaries in cellular automata
- **Citation/version:** M. Pivato, *Spectral domain boundaries in cellular automata*, Fundamenta Informaticae **78**(3):417–447 (2007) (OpenAlex biblio; PDF header says LXXVII (2007) 1–31); arXiv:math/0507091v2 (22 Feb 2007).
- **URL:** https://arxiv.org/abs/math/0507091
- **Read:** Direct (full PDF).
- **Exact statements used:** defects relative to `Φ`-invariant subshifts; Prop. 1.2/1.6, Cor. 1.7; Prop. 2.1/2.3; Lemma 3.1 (spectral characterizations `λ`); Theorem 3.3 rational dislocations; Prop. 3.5/Theorem 3.6 persistence; **Example 3.4(b) ECA#54** (α, β, γ± dislocations), **Example 3.4(c) ECA#184** (domain/boundary spectra), and ECA#110 example nearby; ECA#62 and ECA#54 examples.
- **Relevance/limits:** prior for defect/domain-boundary objects in Rule 184/54/110 and spectral/kinematic treatment; no minimal transducer/cost.

### R9-S29 — Delacourt, Pivato, Emergent defect dynamics in two-dimensional cellular automata
- **Citation/version:** M. Delacourt, M. Pivato, *Emergent Defect Dynamics in Two-Dimensional Cellular Automata*, J. Cellular Automata **4**:111–124 (2009) (OpenAlex biblio).
- **URL:** http://euclid.trentu.ca/pivato/Research/defect3.pdf
- **Read:** Direct (full PDF).
- **Exact statements used:** definition of emergent defect dynamics (EDD: generic initial conditions coalesce into homogeneous domains separated by moving defects); automated search for 2D CA with EDD; statistical signature/filter procedure steps 1–6; found many 2D examples (and proportion results).
- **Relevance/limits:** prior automated discovery of domain-defect/particle structure (in 2D); not minimal transducer or cost.

### R9-S30 — Evans, Rajewsky, Speer, Exact solution of a cellular automaton for traffic
- **Citation/version:** M. R. Evans, N. Rajewsky, E. R. Speer, *Exact Solution of a Cellular Automaton for Traffic*, J. Stat. Phys. **95**(1–2):45–96 (1999), DOI 10.1023/A:1004521326456; arXiv:cond-mat/9810306v1 (22 Oct 1998).
- **URL:** https://arxiv.org/abs/cond-mat/9810306
- **Read:** Direct (full PDF).
- **Exact statements used:** probabilistic parallel-update ASEP (`vmax=1` Nagel–Schreckenberg); **p=1 equivalent to Rule 184**; particle–hole pairs, matrix-product stationary state, correlation/current exact results.
- **Relevance/limits:** exact prior for Rule 184 as traffic particle system; no minimal transducer or object-boundary cost.

### R9-S31 — Awazu, Cellular automaton Rule184++C. A simple model for the complex dynamics of various particles flow
- **Citation/version:** A. Awazu, *Cellular Automaton Rule184++C. A Simple Model for the Complex Dynamics of Various Particles Flow*, Physics Letters A **261**(5–6):309–315 (1999), DOI 10.1016/S0375-9601(99)00639-8; arXiv:comp-gas/9902002v1 (25 Feb 1999).
- **URL:** https://arxiv.org/abs/comp-gas/9902002
- **Read:** Direct (full PDF).
- **Exact statements used:** Rule184++C meta-model; 16 types of particles (C code via function `F`); all particles `C=15` gives CA Rule 184; periodic boundary; free-jam and other phase transitions; two particle types can freeze.
- **Relevance/limits:** prior for particle-based classification/extension of Rule 184; no transducer/cost.

### R9-S32 — Fukś, Boccara, Generalized deterministic traffic rules
- **Citation/version:** H. Fukś, N. Boccara, *Generalized Deterministic Traffic Rules*, Int. J. Mod. Phys. C **9**(1):1–12 (1998), DOI 10.1142/S0129183198000029; arXiv:adap-org/9705003v1 (14 May 1997).
- **URL:** https://arxiv.org/abs/adap-org/9705003
- **Read:** Direct (full PDF).
- **Exact statements used:** family of deterministic traffic rules generalizing Rule 184, parametrized by speed limit `m` and aggressiveness `k`; `R_{1,1}` is Rule 184; compares conservative/aggressive strategies; fundamental diagrams; limitations.
- **Relevance/limits:** prior for Rule 184 as a particle-car model family; no transducer/cost.

### R9-S33 — Nagel, Schreckenberg, A cellular automaton model for freeway traffic
- **Citation/version:** K. Nagel, M. Schreckenberg, *A cellular automaton model for freeway traffic*, J. Phys. I France **2**(12):2221–2229 (1992), DOI 10.1051/jp1:1992277.
- **URL:** https://doi.org/10.1051/jp1:1992277
- **Read:** Abstract/metadata (publisher PDF blocked; abstract via OpenAlex/Crossref).
- **Exact statements used:** stochastic discrete automaton model for freeway traffic; Monte-Carlo shows transition from laminar flow to start-stop waves with density; special cases analytically solvable. `vmax=1` deterministic case is Rule 184 (relation stated in R9-S30, not here).
- **Relevance/limits:** origin of the traffic CA family; abstract only, not inspected further.

### R9-S34 — Takahashi, Satsuma, A soliton cellular automaton
- **Citation/version:** D. Takahashi, J. Satsuma, *A Soliton Cellular Automaton*, J. Phys. Soc. Japan **59**(10):3514–3519 (1990), DOI 10.1143/JPSJ.59.3514.
- **URL:** https://doi.org/10.1143/JPSJ.59.3514
- **Read:** Abstract/metadata (publisher PDF blocked; abstract via OpenAlex/Crossref).
- **Exact statements used:** filter-automata-type CA; all states consist of solitary waves; solitary waves interact preserving identities; infinitely many conserved quantities; "one of the simplest soliton systems".
- **Relevance/limits:** canonical soliton CA prior; no transducer/cost; abstract only (full text not inspected).

---

## Topic 4 — scale/frame transformations and universality classes in CA

### R9-S35 — Delorme, Mazoyer, Ollinger, Theyssier, Bulking I: an abstract theory of bulking
- **Citation/version:** M. Delorme, J. Mazoyer, N. Ollinger, G. Theyssier, *Bulking I: An Abstract Theory of Bulking*, Theoretical Computer Science **412**(30):3866–3880 (2011), DOI 10.1016/j.tcs.2011.02.023.
- **URL:** DOI; HAL record https://hal.science/hal-00451732 (document endpoint blocked).
- **Read:** Reported (Crossref metadata; definitions cited by Bulking II, e.g., Definition 8/14 of [8], `bulking` axioms (B4),(B5), `PCS` transforms, `Definition 14`).
- **Exact statements used:** abstract theory of bulking (quasi-orders on CA via space-time rescaling); definitions/axioms referenced by R9-S36; full statement not independently inspected.

### R9-S36 — Delorme, Mazoyer, Ollinger, Theyssier, Bulking II: classifications of cellular automata
- **Citation/version:** M. Delorme, J. Mazoyer, N. Ollinger, G. Theyssier, *Bulking II: Classifications of Cellular Automata*, Theoretical Computer Science **412**(30):3881–3905 (2011), DOI 10.1016/j.tcs.2011.02.024; arXiv:1001.5471v2 (24 Sep 2010).
- **URL:** https://arxiv.org/abs/1001.5471
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. 1.1: `P̃CS` transforms `α = <m,τ,T,s>` (`m` spatial group size, `τ=±1` reflection, `T` time scaling, `s` spatial shift); `A[n]` grouped instance `<n,1,n,0>`; Sec. 2: Def. 2.1–2.3 (`≼_i`, `≼_s`, `≼_m` injective/surjective/mixed simulation); Theorem 2.1 relations from subautomaton/quotient; Theorem 2.2 quasi-orders; Lemma 2.1; Theorem 2.3; Theorem 2.4 `≼_i` and `≼_s` incomparable; Sec. 3–6 classifications (least complexity, chains, universal CA Theorems 5.1–5.5, limit products).
- **Hypotheses/scope/limits:** formal space-time rescaling quasi-orders/classifications of 1D CA; not a minimal boundary-transducer cost, not a Galilean shear `x→x−vt` (only integer spatial shift, reflection, spatial/time block scaling).

### R9-S37 — Goles, Meunier, Rapaport, Theyssier, Communication complexity and intrinsic universality in cellular automata
- **Citation/version:** E. Goles, P.-E. Meunier, I. Rapaport, G. Theyssier, *Communication complexity and intrinsic universality in cellular automata*, Theoretical Computer Science **412**(1–2):2–21 (2011), DOI 10.1016/j.tcs.2010.10.005; arXiv:0912.1777v4 (16 Sep 2010).
- **URL:** https://arxiv.org/abs/0912.1777
- **Read:** Direct (full PDF).
- **Exact statements used:** **Corollary 2** necessary conditions for intrinsic universality (`CC(Invu)`, `CC(Pred)`, `CC(Cycle_k)` in `Ω(n)`); **Corollary 3** intrinsically universal CA cannot be expansive, linear, or reversible; Rule 218 and Rule 94 not IU (Cor. 4/5); communication complexity framework.
- **Relevance/limits:** prior negative/structural result about universality classes; no frame/cost CRG; no boundary transducer.

### R9-S38 — Theyssier, The mirage of universality in cellular automata
- **Citation/version:** G. Theyssier, *The Mirage of Universality in Cellular Automata*, in *Emergence, Complexity and Computation* (2022), pp. 57–70, DOI 10.1007/978-3-030-92551-2_5; arXiv:2112.01090v1 (2 Dec 2021).
- **URL:** https://arxiv.org/abs/2112.01090
- **Read:** Direct (full PDF).
- **Exact statements used:** defines cell-wise simulation `F ⊳ G` (restriction/projection) and block rescaling `F<m,t> = B_m F^t B_m^{-1}`; `F ≤ G` and strong simulation; intrinsic universality; warns "no universal way of being computationally universal"; transient vs repeatable circuit-embedding modes; examples where simple-looking CA hide strong universality.
- **Relevance/limits:** prior for block space-time rescaling/universality caveat; no exact CRG cost; no Galilean frame.

### R9-S39 — Epperlein, Classification of elementary cellular automata up to topological conjugacy
- **Citation/version:** J. Epperlein, *Classification of Elementary Cellular Automata up to Topological Conjugacy*, Lecture Notes in Computer Science (2015), pp. 99–112, DOI 10.1007/978-3-662-47221-7_8.
- **URL:** https://doi.org/10.1007/978-3-662-47221-7_8
- **Read:** Reported (Crossref/OpenAlex metadata; chapter PDF blocked).
- **Exact statements used:** title/venue and classification result; superseded for exact theorem statements by the author's 2017 thesis (R9-S40), which is directly read.

### R9-S40 — Epperlein, Topological conjugacies between cellular automata (PhD thesis)
- **Citation/version:** J. Epperlein, *Topological Conjugacies Between Cellular Automata*, PhD dissertation, TU Dresden (submitted 3 Feb 2017, defended 21 Apr 2017); Qucosa PDF.
- **URL:** https://tud.qucosa.de/api/qucosa%3A30704/attachment/ATT-0/
- **Read:** Direct (full PDF).
- **Exact statements used:** 256 ECA with alphabet `{0,1}` and radius one fall into 88 equivalence classes up to spatial symmetry and alphabet permutations; **83 topological conjugacy classes** for two-sided ECA (Introduction/Ch. 6/Ch. 8 conclusion); Rule 90 and Rule 150 conjugate but every conjugacy uses infinitely many local rules (Theorem 6.3 context; Ch. 6); definition of conjugacy on all tori; proof via derivative algebras (Ch. 4/5); Open Problems Ch. 8.
- **Hypotheses/scope/limits:** two-sided full shift over binary alphabet; topological conjugacy (not finite-horizon boundary transducer cost); no moving-frame cost.

### R9-S41 — Kari, Jalonen, On the conjugacy problem of cellular automata
- **Citation/version:** J. Kari, J. Jalonen, *On the conjugacy problem of cellular automata*, Information and Computation **274**:104531 (2020), DOI 10.1016/j.ic.2020.104531; arXiv:1906.00796v1 (31 May 2019).
- **URL:** https://arxiv.org/abs/1906.00796
- **Read:** Direct (full PDF).
- **Exact statements used:** Theorem 1 nilpotency undecidable for 1D one-sided CA with spreading state and radius 1; **Theorem 2** recursive inseparability of (i) pairs with strictly higher entropy and (ii) strongly conjugate pairs of zero topological entropy; **Corollary 1** undecidable whether two given 1D CA are (strongly) conjugate, whether `F` is a (strong) factor/subsystem of `G` (one- and two-sided); Theorem 3 conjugacy decidable for periodic CA.
- **Relevance/limits:** prior negative results for CA classification/conjugacy; no cost/frame CRG theorem.

### R9-S42 — Vispoel, Daly, Baetens, Progress, gaps and obstacles in the classification of cellular automata
- **Citation/version:** M. Vispoel, A. J. Daly, J. M. Baetens, *Progress, gaps and obstacles in the classification of cellular automata*, Physica D **432**:133074 (2022), DOI 10.1016/j.physd.2021.133074.
- **URL:** https://biblio.ugent.be/publication/8740550/file/8740551.pdf
- **Read:** Direct (full PDF).
- **Exact statements used:** Sec. 3.1 Wolfram's four behavioral classes W1–W4; classification is qualitative; Culik–Yu undecidability of formal classification schemes; Sec. 3.2 variations (Li–Packard three classes: periodic, chaotic, complex); mentions Wuensche's automatic glider classification [4]; review of local/global parameters; warns any CA classification ultimately undecidable/threshold-dependent.
- **Relevance/limits:** prior review confirming classification/universality class literature; no boundary transducer/cost; no frame change.

### R9-S43 — Li, Packard, The structure of the elementary cellular automata rule space
- **Citation/version:** W. Li, N. H. Packard, *The Structure of the Elementary Cellular Automata Rule Space*, Complex Systems **4**(3):281–297 (1990).
- **URL:** CiteSeerX 10.1.1.15.1354 (PDF; text extraction degraded/spaced).
- **Read:** Direct (abstract/method extracted; wording partly garbled in extraction).
- **Exact statements used:** studies structure of ECA rule space; intra/inter-class connection probabilities; mean-field descriptions cluster into three classes (nonlinear, linear, inversely linear) according to "hot bits"; rules grouped by mean-field descriptions.
- **Relevance/limits:** prior rule-space classification; no transducer/cost/frame.

### R9-S44 — Wolfram, Universality and complexity in cellular automata
- **Citation/version:** S. Wolfram, *Universality and complexity in cellular automata*, Physica D **10**(1–2):1–35 (1984), DOI 10.1016/0167-2789(84)90245-8.
- **URL:** https://doi.org/10.1016/0167-2789(84)90245-8
- **Read:** Reported (not fetched; PDF mirror attempt retrieved a different article; four-class description read in R9-S42 §3.1 and mentioned in R9-S25/R9-S40).
- **Exact statements used:** four qualitative behavioral classes (class 1 homogeneous limit points, class 2 stable/periodic structures, class 3 chaotic, class 4 complex/localized structures) as attributed by R9-S42; original definitions/hypotheses not independently verified. Use only as historical attribution, not for exact theorem numbers.

### R9-S45 — Arrighi, Facchini, Forets, Discrete Lorentz covariance for quantum walks and quantum cellular automata
  - **Citation/version:** P. Arrighi, S. Facchini, M. Forets, *Discrete Lorentz covariance for Quantum Walks and Quantum Cellular Automata*, New J. Phys. **16**:093007 (2014), DOI 10.1088/1367-2630/16/9/093007; arXiv:1404.4499v1 (18 Apr 2014).
  - **URL:** https://arxiv.org/abs/1404.4499
  - **Read:** Direct (PDF; abstract/introduction inspected).
  - **Exact statements used:** formalizes discrete Lorentz transforms/covariance for QW/QCA in (1+1)D; diagrammatic local circuit equivalence rules; Dirac QW first-order-only covariance; Clock QW and Clock QCA exactly discrete Lorentz covariant; allows non-homogeneous Lorentz transforms between non-inertial frames; keywords: Lorentz boosts, observer equivalence.
  - **Relevance/limits:** adjacent prior for discrete spacetime frame changes (quantum, not classical CA); no cost/minimization theorem, no classical Rule 110/184.

---

## Topic 5 — causal emergence, natural subsystem boundaries, computational objects

### R9-S46 — Hoel, Albantakis, Tononi, Quantifying causal emergence shows that macro can beat micro
- **Citation/version:** E. P. Hoel, L. Albantakis, G. Tononi, *Quantifying causal emergence shows that macro can beat micro*, PNAS **110**(49):19790–19795 (2013), DOI 10.1073/pnas.1314922110; PMC3856819.
- **URL:** https://pmc.ncbi.nlm.nih.gov/articles/PMC3856819/
- **Read:** Direct (PMC HTML full text fetched; PDF blocked).
- **Exact statements used:** effective information `EI` based on mutual information between all possible causes and effects, dependent on state-space size/selectivity/determinism/degeneracy; coarse-grained macro levels `S_M` supervenient on micro `S_m`; causal emergence defined as `CE = EI(S_M) − EI(S_m)` (maximum over coarse-grainings; `CE>0` means macro beats micro); simple simulated systems incl. neural-like systems; no CA-specific analysis and no minimal transducer/state-bit cost.
- **Hypotheses/scope/limits:** finite discrete state-transition systems; causal model/TPM; coarse-graining is arbitrary/supervenient; no boundary transducer; no frame change.

### R9-S47 — Hoel, Albantakis, Marshall, Tononi, Can the macro beat the micro? Integrated information across spatiotemporal scales
- **Citation/version:** E. P. Hoel, L. Albantakis, W. Marshall, G. Tononi, *Can the macro beat the micro? Integrated information across spatiotemporal scales*, Neuroscience of Consciousness **2016**(1):niw012 (2016), DOI 10.1093/nc/niw012; PMC6367968.
- **URL:** https://pmc.ncbi.nlm.nih.gov/articles/PMC6367968/
- **Read:** Abstract/metadata (PMC XML abstract fetched; full text not available in fetched XML).
- **Exact statements used:** abstract: goes beyond EI to integrated information from the system's intrinsic perspective, adding composition (parts), state-dependency, integration, exclusion; argues macro level can have stronger causal power than micro; no CA experiment or transducer cost in abstract.

### R9-S48 — Rosas, Mediano, Jensen, Seth, Barrett, Carhart-Harris, et al., Reconciling emergences
- **Citation/version:** F. E. Rosas, P. A. M. Mediano, H. J. Jensen, A. K. Seth, A. B. Barrett, R. L. Carhart-Harris, et al., *Reconciling emergences: An information-theoretic approach to identify causal emergence in multivariate data*, PLoS Comput Biol **16**(12):e1008289 (2020), DOI 10.1371/journal.pcbi.1008289; PMC7833221.
- **URL:** https://pmc.ncbi.nlm.nih.gov/articles/PMC7833221/
- **Read:** Direct (PMC XML full text).
- **Exact statements used:** **Def. 1** supervenient feature (`V^t − X^t − X^{t''}` Markov for all `t''≠t`); **Def. 2** causal emergence of order `k` (`Un^(k)(V;X'|X)>0`); **Theorem 1** existence of causally emergent feature of order `k` iff `Syn^(k)(X^t;X^{t'})>0`; **Corollary 1** bound on unique information; **Def. 3** downward causation, **Theorem 2**; **Def. 4** causal decoupling, **Theorem 3**; Proposition 1 practical criteria; Proposition 2 auto-correlated k-synergistic; applications: Conway's Game of Life and Reynolds boids; particle dynamics in GoL may be emergent and causally decoupled; no CA transducer state-count/cost, no natural boundary minimization.
- **Hypotheses/scope/limits:** multivariate time series/information decomposition (ΦID); observational/Granger causality options; no moving frame; no finite-horizon boundary transducer.

### R9-S49 — Barnett, Seth, Dynamical independence
- **Citation/version:** L. Barnett, A. K. Seth, *Dynamical independence: Discovering emergent macroscopic processes in complex dynamical systems*, Phys. Rev. E **108**(1):014304 (2023), DOI 10.1103/PhysRevE.108.014304; arXiv:2106.06511v1 (9 Aug 2021).
- **URL:** https://arxiv.org/abs/2106.06511
- **Read:** Direct (full PDF).
- **Exact statements used:** emergence notion for coarse-grained macroscopic variables; dynamical dependence via transfer entropy `T_t(X→Y|E)` (Eq. (2.5) in text) and dynamical independence condition Eq. (2.4); transformation-invariant Shannon information measure; coarse-graining `Y` as projection of `X=Y×U`; transitivity; emergence portrait/optimization; **Sec. 4.1** deterministic discrete-time dynamics (explicitly mentions cellular automata, Eq. (4.1)–(4.2)); linear state-space computation in time/frequency domains; applications to neural data; CA included as application domain but no CA experiment/theorem or boundary-transducer cost.
- **Hypotheses/scope/limits:** stochastic/deterministic dynamical systems; coarse-grained observations; no exact finite-horizon deterministic minimal transducer, no moving-region frame, no combinatorial boundary cost.

### R9-S50 — Varley, Causal emergence in discrete and continuous dynamical systems
- **Citation/version:** T. F. Varley, *Causal Emergence in Discrete and Continuous Dynamical Systems*, arXiv:2003.13075v1 (29 Mar 2020), 18 pp.; manuscript/preprint (no journal DOI found in OpenAlex; code github.com/thosvarley/causal_emergence).
- **URL:** https://arxiv.org/abs/2003.13075
- **Read:** Direct (full PDF).
- **Exact statements used:** applies causal-emergence analysis to two foundational systems: 88 unique ECA and Rössler system; ECA state-transition graphs for cell counts 5–12 (text says "eight state-transition graphs ... size five cells (32-vertex) to 12 cells (4096-vertex)"; figures refer to "all 7 scales" — flagged discrepancy); renormalization via spectral-clustering macro-nodes (Griebenow et al. 2019); rules collapsing to single point across scales: `{8,15,45,51,170,204}`; approx. 43% rules CE on average, 49% reduction; no obvious relation between Wolfram class and CE; of 17 class 3/4 rules ~30% CE, 70% reduction; Rule 90 mean CE 1.05, Rules 30/60 reduction 0.89/0.94, Rule 110 reduction 0.94; top five `{1,4,2,72,12}` (1.95 to 1.34); macro determinism grows with size while macro degeneracy roughly constant; no boundary-transducer/moving-region analysis; "renormalization" is graph coarse-graining, not spatial/temporal block CRG.
- **Relevance/limits:** closest prior for "causal emergence across scales in ECA"; directly constrains any novelty claim that causal-emergence/renormalization on ECA is new; does not compute exact minimal boundary transducer state counts or H1–H5 cost regimes; negative/no relation to Wolfram class must be cited.

### R9-S51 — Balduzzi, Detecting emergent processes in cellular automata with excess information
- **Citation/version:** D. Balduzzi, *Detecting emergent processes in cellular automata with excess information*, ECAL 2011, MIT Press (2011), DOI 10.7551/978-0-262-29714-1-ch013; arXiv:1105.0158v1 (1 May 2011).
- **URL:** https://arxiv.org/abs/1105.0158
- **Read:** Direct (full PDF).
- **Exact statements used:** **Definition (coarse-graining):** arbitrary partition of occasions into ground `G`, channel `C`, units `U_1...U_N`, ground output `s_G`; five-step coarse-graining algorithm; effective information; **Definition (emergence)** with conditions E1/E2 based on excess information relative to subgrains; applications: Conway's Game of Life glider as emergent process, Hopfield networks; notes excess information is measure of good coarse-graining; no minimal transducer/state-count cost, no CA block CRG.
- **Relevance/limits:** prior "natural boundary/good coarse-graining" criterion via excess information in CA (Game of Life glider); not a boundary-transducer cost theorem.

### R9-S52 — Kirchhoff, Parr, Palacios, Friston, Kiverstein, The Markov blankets of life
- **Citation/version:** M. Kirchhoff, T. Parr, E. Palacios, K. Friston, J. Kiverstein, *The Markov blankets of life: autonomy, active inference and the free energy principle*, J. R. Soc. Interface **15**(138):20170792 (2018), DOI 10.1098/rsif.2017.0792; PMC5805980.
- **URL:** https://pmc.ncbi.nlm.nih.gov/articles/PMC5805980/
- **Read:** Direct (PMC XML full text).
- **Exact statements used:** a Markov blanket defines boundaries of a system in a statistical sense; partitions a system into internal states, external states, and blanket states (active and sensory); nested/ensemble Markov blankets; autonomous systems as nested Markov blankets; no formal minimization/cost theorem, no CA.
- **Relevance/limits:** prior "natural boundary" concept in probabilistic/Bayesian terms; not a computational boundary transducer cost criterion.

### R9-S53 — Bruineberg, Dołęga, Dewhurst, Baltieri, The Emperor's New Markov Blankets
- **Citation/version:** J. Bruineberg, K. Dołęga, J. Dewhurst, M. Baltieri, *The Emperor's New Markov Blankets*, Behavioral and Brain Sciences **45**:e183 (2022; online 2021), DOI 10.1017/S0140525X21002351.
- **URL:** https://doi.org/10.1017/S0140525X21002351
- **Read:** Abstract/metadata (PDF blocked; abstract via OpenAlex).
- **Exact statements used:** critiques application of Markov blankets beyond standard Bayesian network usage; traces development; claims conceptual problems with using Markov blankets to demarcate boundaries of mind/life; no alternative formal cost criterion.
- **Relevance/limits:** cautionary prior for natural-boundary claims; not a computational cost theorem.

### R9-S54 — Beer, The cognitive domain of a glider in the Game of Life
- **Citation/version:** R. D. Beer, *The Cognitive Domain of a Glider in the Game of Life*, Artificial Life **20**(2):183–206 (2014), DOI 10.1162/ARTL_a_00125.
- **URL:** https://doi.org/10.1162/ARTL_a_00125
- **Read:** Abstract/metadata (PDF blocked; abstract via OpenAlex).
- **Exact statements used:** applies Maturana–Varela biology of cognition/autopoiesis to a glider in Conway's Game of Life; partitions perturbations into destructive/nondestructive; maps cognitive domain; structural coupling; glider as autonomous/agent-like unit.
- **Relevance/limits:** prior "computational object/agent" interpretation of a CA glider; qualitative/autopoietic, not a minimal transducer/cost theorem.

### R9-S55 — Griebenow, Klein, Hoel, Finding the right scale of a network: efficient identification of causal emergence through spectral clustering
- **Citation/version:** R. Griebenow, B. Klein, E. Hoel, *Finding the Right Scale of a Network: Efficient Identification of Causal Emergence through Spectral Clustering*, arXiv:1908.07565v1 (20 Aug 2019; PDF dated 18 Feb 2022).
- **URL:** https://arxiv.org/abs/1908.07565
- **Read:** Direct (PDF; abstract/introduction/method).
- **Exact statements used:** network renormalization/macro-nodes; spectral-clustering method to identify scale maximizing EI/CE; preferential-attachment networks; basis of Varley's renormalization algorithm (R9-S50).
- **Relevance/limits:** prior coarse-graining/scale-selection algorithm; not CA boundary transducer/cost.

### R9-S56 — Davis, Gravagne, Jackson, Marks, Ramos, Controllability, observability, realizability, and stability of dynamic linear systems
- **Citation/version:** J. M. Davis, I. A. Gravagne, B. J. Jackson, R. J. Marks II, A. A. Ramos, *Controllability, Observability, Realizability, and Stability of Dynamic Linear Systems*, Electronic Journal of Differential Equations **2009**(37):1–32 (2009), arXiv:0901.3764v2 (3 Mar 2009).
- **URL:** https://arxiv.org/abs/0901.3764
- **Read:** Direct (full PDF).
- **Exact statements used:** **Theorem 3.4 (Observability Rank Condition)** for general time scale: linear system observable on `[t0,tf]` if for some `tc`, the stacked matrix `L_0(tc),...,L_q(tc)` (with `L_j` derivatives of `C(t)Φ_A(t,s)`) has rank `n`; **Theorem 3.5 (Kalman Observability Rank Condition)**: time-invariant system observable iff `[C; CA; ...; CA^{n-1}]` has rank `n`; text attributes the rank condition to R. E. Kalman (1960) for `T=R` and `T=Z`.
- **Relevance/limits:** establishes the additive observability-rank formula's core as a direct specialization of standard linear-systems observability rank; no CA/block-transducer application, no finite-horizon cost tuple.

### R9-S57 — Nerode, Linear automaton transformations (reported)
- **Citation/version:** A. Nerode, *Linear Automaton Transformations*, Proceedings of the American Mathematical Society **9**(4):541–544 (1958), DOI 10.1090/S0002-9939-1958-0135681-9.
- **URL:** https://doi.org/10.1090/S0002-9939-1958-0135681-9
- **Read:** Reported (Crossref metadata; full text not fetched; standard Myhill–Nerode theorem background).
- **Exact statements used:** classical finite-automaton quotient by right congruence; a minimal DFA/behavioral quotient is unique up to isomorphism. Not independently re-derived here.

### R9-S58 — Holzer, Rauch, Descriptional complexity of products of finite automata (reported)
- **Citation/version:** M. Holzer, C. H. Rauch, *More on the Descriptional Complexity of Products of Finite Automata*, Int. J. Found. Comput. Sci. (2024), DOI 10.1142/S0129054124420048; conference version LNCS (2021), DOI 10.1007/978-3-030-93489-7_7; related cascade-product state-complexity papers (2021–2024).
- **URL:** DOI records.
- **Read:** Reported (Crossref/OpenAlex metadata; full text not fetched).
- **Exact statements used:** state complexity of direct/cascade products of finite automata, ranges of complexities; supports that "product construction then quotient" is standard automata-theoretic baseline. No CA-specific result inspected.

---

### R9-S59 — Buča, Klobas, Prosen, Rule 54: exactly solvable model of nonequilibrium statistical mechanics
- **Citation/version:** B. Buča, K. Klobas, T. Prosen, *Rule 54: Exactly solvable model of nonequilibrium statistical mechanics*, J. Stat. Mech. (2021) 074001, DOI 10.1088/1742-5468/ac096b; arXiv:2103.16543v2 (2 Jun 2021; 70 pp.).
- **URL:** https://arxiv.org/abs/2103.16543
- **Read:** Direct (full PDF fetched; abstract and section structure inspected).
- **Exact statements used:** review of classical Rule 54 reversible CA and quantum extensions; exact microscopic nonequilibrium dynamics, matrix-product steady states, decay modes, large deviations, hydrodynamic description; existence of solitons/quasiparticles in an exactly solvable CA. No minimal transducer/cost, no boundary-transducer minimization.
- **Relevance/limits:** prior for exact solvability/soliton/particle structure of Rule 54; supports the prior-art claim that Rule 54 particle/collision structure is well studied.

---

## Cross-cutting notes / gaps

1. **Terminology.** The exact phrase "computational renormalization group" was not found as an established term in Crossref/OpenAlex searches; CA "renormalization group", "coarse-graining", "bulking", "grouping", "spacetime rescaling", "causal emergence/reduction", and "local causal states" are the established terms. Treat "CRG" as Round-9 terminology, not a prior-named theory.
2. **Frame terminology.** Classical CA literature has shifts (`σ`), reflections, block/time rescaling (Bulking), spacetime symmetries/shift spaces (Rupe–Crutchfield), flexible-time slicings (Redeker), and conjugacies (Epperlein/Kari–Jalonen); no primary source was found for a zero-cost Galilean shear `x→x−vt` frame change in classical CA. Adjacent quantum literature (Arrighi et al. 2014) formalizes discrete Lorentz boosts for QCA, and lattice-gas/lattice-Boltzmann "Galilean invariance" is hydrodynamic, not a CA spacetime frame theorem.
3. **Minimality notions differ.** Causal-state minimality (Shalizi–Crutchfield 2001; Shalizi 2001) is asymptotic/entropic (`H[states]`); domain-filter minimality (Crutchfield–Hanson 1993) is relative to a hand-specified regular-language filtration; Myhill–Nerode/observability rank minimality is exact deterministic finite-horizon state count. Do not conflate these three as one "minimal transducer" result.
4. **Automatic discovery is prior.** Wuensche 1999 (input-entropy variance + filtering), Shalizi et al. 2006 (local sensitivity/local statistical complexity + reconstruction), McTague–Crutchfield 2006 (multi-regular automatic filters), Seck-Tuoh-Mora et al. 2023 (mean-field random-perturbation glider detection), and Rupe–Crutchfield 2018/2020 (local causal states) are all prior automatic/constructive detection frameworks. Round-9 "constructive glider discovery" must be positioned as exact minimal cost/certificate work, not as first automated detection.
5. **Causal emergence on ECA is prior (preprint).** Varley (2020) applies CE-style renormalization to all 88 (symmetry-reduced) ECA across cell sizes 5–12 and reports *no clear relation to Wolfram class* and *causal reduction for Rule 110* (0.94); its renormalization is spectral clustering of the state-transition graph, not spatial/temporal block CRG or boundary transducers. Any Round-9 claim must distinguish the coarse-graining operation and the cost measure, and should cite Varley's negative results.
6. **Universality/classification is prior and partly undecidable.** Wolfram's four classes (reported), Li–Packard mean-field classes, Epperlein's 83 topological conjugacy classes (88 up to symmetry/alphabet), Kari–Jalonen undecidability, Bulking quasi-orders, and Theyssier's universality caveats all constrain any Round-9 "universality class" claim. A finite scan cannot establish an asymptotic class.
7. **Fetch/reporting gaps.** Not directly inspected: Wolfram 1984 (R9-S44), Bulking I (R9-S35), Epperlein 2015 chapter (R9-S39), Nerode 1958 (R9-S57), Holzer–Rauch (R9-S58), Nagel–Schreckenberg 1992 (R9-S33), Takahashi–Satsuma 1990 (R9-S34), Beer 2014 (R9-S54), Bruineberg et al. 2022 (R9-S53), Hoel et al. 2016 full text (R9-S47), Li–Packard text extraction degraded (R9-S43). All are marked accordingly and not used as sole evidence for exact theorem/section claims.
8. **Source count.** 59 Round-9 bibliography entries (R9-S01–R9-S59): direct full-text/HTML/XML reads 49 (R9-S43 has degraded text extraction; R9-S45 inspected at abstract/introduction level; R9-S59 abstract/section structure only); abstract/metadata only 5 (R9-S33, R9-S34, R9-S47, R9-S53, R9-S54); reported/metadata only 5 (R9-S35, R9-S39, R9-S44, R9-S57, R9-S58). Round-8 entries reused: 9 listed above, not counted.
