# Lane 6 — Round 3 structured source ledger

Round-3 source and novelty audit for contextual computational complexity \(C(R\mid E)\).
Snapshot: searches run for this lane; arXiv versions are named explicitly; publisher pages/DOIs were used where the full text was not retrieved. Labels:

- **Read primary** — full text/PDF/HTML read or targeted passages inspected in the fetched text.
- **Abstract/metadata** — abstract, snippet, or bibliographic record read; theorem number not verified in the full text.
- **Secondary** — independent exposition or textbook chapter, not the primary text.
- **Formalization scope** — what was found about Lean/Mathlib/other proof-assistant coverage. “None found” is a search result, not a proof of non-existence.

The claim ledger is `sources/round3_claims.tsv`; the narrative findings are `sources/round3_findings.md`.

---

## Version and correction-status summary

| ID | Source | Version read | Published / identifier | Corrections, caveats, theorem-number status |
|---|---|---|---|---|
| R3-S1 | Moore, *Gedanken-experiments on sequential machines* | CMU scan of Automata Studies chapter (read primary) | In Automata Studies (AM-34), Princeton UP, 1956, pp. 129–153; DOI 10.2307/2964500 | No erratum found. Theorem 4 requires strong connectivity; Theorem 5 reduced form iff pairwise distinguishable. |
| R3-S2 | Myhill 1957; Nerode 1958 | Metadata + standard statement | Myhill, WADC TR 57-624 (1957); Nerode, Proc. AMS 9(4):541–544 (1958), DOI 10.1090/S0002-9939-1958-0135681-9 | No erratum found. Nerode’s minimality result is Lemma 2, not “Theorem 1”; standard DFA formulation is later textbook presentation. |
| R3-S3 | Paull & Unger 1959 | Metadata + secondary textbook/slides | IRE Trans. Electronic Computers EC-8(3):356–367 (1959), DOI 10.1109/TEC.1959.5222697 | Original PDF not retrieved; theorem statement corroborated in De Micheli chapter and multiple secondary sources. No erratum found. |
| R3-S4 | Pfleeger 1973; Garey–Johnson 1979 | Abstract/metadata + Garey–Johnson problem AL7 | IEEE Trans. Computers C-22(12):1099–1102 (1973), DOI 10.1109/T-C.1973.223655; Garey–Johnson, *Computers and Intractability* (1979), A10.1 AL7 | No erratum found. NP-hardness of incompletely specified state reduction. |
| R3-S5 | Valmari & Lehtinen 2008 | arXiv:0802.2826v1 (read primary) | STACS 2008, pp. 645–656; DOI 10.4230/LIPIcs.STACS.2008.1328 | No erratum found. Lemma 2.3 says the minimal PT-DFA is unique up to isomorphism (except the empty-language form); some summaries saying “not unique” are superseded by the primary text. |
| R3-S6 | de Alfaro & Henzinger 2001 | FSE 2001 PDF (read primary; OCR garbled) | ESEC/FSE 2001, pp. 109–120; DOI 10.1145/503209.503226 | No erratum found. Theorem 3 (refinement preorder) and Theorem 5 (PTIME-complete) confirmed by snippets; compositional refinement is Theorem 4 (numbering inferred from sequence because PDF OCR is corrupted). |
| R3-S7 | Vogler & Lüttgen 2020; Chilton–Jönsson–Kwiatkowska 2014 | Abstract/snippets | Acta Informatica (2020), DOI 10.1007/s00236-020-00369-4; Theoret. Comput. Sci. 549 (2014), DOI 10.1016/j.tcs.2014.07.018 | Later literature says classical alternating-simulation refinement is not compositional for all interface automata (input-determinism/side conditions matter); a weaker trace-based substitutive preorder is offered. Recorded as a limitation of R3-S6, not an erratum. |
| R3-S8 | Ashby 1956, 1958 | 1958 PDF read primary; 1956 passage via search/PDF | *An Introduction to Cybernetics* (1956), Ch. 11, §11/5; “Requisite variety and its implications for the control of complex systems,” *Cybernetica* 1(2):83–99 (1958) | No erratum found. Law is an inequality/capacity bound, not a minimum-realization theorem. |
| R3-S9 | Conant & Ashby 1970 | Primary PDF read | *Int. J. Systems Sci.* 1(2):89–97 (1970), DOI 10.1080/00207727008920220 | No formal erratum. Baez (2016) and MathOverflow critique note unclear hypotheses/proof and mismatch between slogan and proved mapping. |
| R3-S10 | Francis & Wonham 1976 | Abstract/metadata | *Automatica* 12(5):457–465 (1976), DOI 10.1016/0005-1098(76)90006-6 | No erratum found; exact theorem numbering not verified. Internal-model principle in robust linear regulation. |
| R3-S11 | Shalizi & Crutchfield 2001; Crutchfield & Young 1989 | arXiv:cond-mat/9907176v2 PDF read primary | *J. Stat. Phys.* 104:817–879 (2001), DOI 10.1023/A:1010388907793; PRL 63:105–108 (1989), DOI 10.1103/PhysRevLett.63.105 | No erratum found. Theorems 1–4 minimize statistical complexity \(C_\mu=H[R]\), not number of states. |
| R3-S12 | Beckers & Halpern 2019 | PDF read primary | AAAI-19, pp. 2678–2685; arXiv:1812.03789 | No erratum found. Definitions 3.1, 3.5, 3.7, 3.12–3.17; Theorems 3.8–3.9. Abstraction relation, no state-count cost. |
| R3-S13 | Hoel, Albantakis & Tononi 2013 | Abstract/PMC read | *PNAS* 110(49):19790–19795 (2013), DOI 10.1073/pnas.1314922110 | No erratum found. Effective information and causal emergence, not minimal realization. |
| R3-S14 | Bishop & Atmanspacher 2006; Atmanspacher & beim Graben 2009 | Abstract/snippets | *Found. Phys.* 36(12):1753–1777 (2006), DOI 10.1007/s10701-006-9082-8; *Scholarpedia* 4(3):7997 (2009), DOI 10.4249/scholarpedia.7997 | No erratum found. Conceptual necessary/sufficient-conditions framework, not a quantitative complexity. |
| R3-S15 | Kalman 1963 | Duke PDF read primary | *J. SIAM Control Ser. A* 1(2):152–192 (1963), DOI 10.1137/0301010 | No erratum found. Theorems 5, 7, 8. Kalman 1963 does **not** use the word “Hankel.” |
| R3-S16 | Ho & Kalman 1966; Tether 1970; Kalman 1971 | Tether PDF read primary; others metadata/snippets | Ho–Kalman, *Regelungstechnik* 14(12):545–548 (1966), DOI 10.1524/auto.1966.14.112.545; Tether, IEEE TAC AC-15(4):427–436 (1970); Kalman, in *Aspects of Network and System Theory* (1971), pp. 385–407 | No erratum found. Ho–Kalman exact theorem number not verified. Tether Theorem 1 and Kalman 1971 Main Theorem 9.7: minimal partial realization dimension \(n_0\), not simply one finite Hankel-block rank. |
| R3-S17 | Willems & Mitter 1971; standard linear-systems notes | Abstract/metadata + standard derivation | IEEE TAC 16(6):582–595 (1971); MIT 6.241J notes and other lecture notes | No erratum found. Restricted-input minimal order = rank of restricted Hankel/\(R_U/(R_U\cap N_U)\); standard consequence, not a named theorem in the sources read. |
| R3-S18 | Christandl, Vrana & Zuiddam (universal points) | arXiv:1709.07851v3 HTML read primary | STOC 2018; *J. Amer. Math. Soc.* 36(1):31–79 (2023), DOI 10.1090/jams/996 | No erratum found. Restriction preorder and asymptotic restriction in §1.1; Theorem 1.1 spectral theorem. |
| R3-S19 | Cui–Freedman–Sattath–Stong–Vazirani 2016; Hastings 2016 | Lane-4 audit + abstracts | *J. Math. Phys.* 57, 062206 (2016), DOI 10.1063/1.4954231; *Comm. Math. Phys.* (2016), DOI 10.1007/s00220-016-2791-8 | No erratum found. QMF/QMC Theorems 1.1, 3.8; cut bound not exact in general. |
| R3-S20 | Bar-Yossef–Birk–Jayram–Kol 2006/2011; minrank hardness | Abstract/snippets, PDF snippets | FOCS 2006, pp. 197–206; IEEE TIT 57(3):1479–1494 (2011), DOI 10.1109/TIT.2010.2103753 | No erratum found. Theorem 5 (FOCS) for linear index-code minrank; minrank NP-hard in later work (STACS 2023; Allerton 2022). |
| R3-S21 | Ahlswede 2000; Li–Yeung–Cai 2003; Koetter–Médard 2003; Effros–El Rouayheb–Langberg 2015 | Metadata/abstracts; lane-4 audit | IEEE TIT 46(4):1200–1216; IEEE TIT 49(2):371–381; IEEE/ACM Trans. Networking 11(5):782–795; IEEE TIT 61(5):2478–2487 (2015), DOI 10.1109/TIT.2015.2414926 | No erratum found. Multicast min-cut exact; linear codes suffice; network coding = index coding (linear and nonlinear feasibility). |
| R3-S22 | Israeli & Goldenfeld 2006 | arXiv:nlin/0508033v1 PDF read primary | *Phys. Rev. E* 73, 026203 (2006), DOI 10.1103/PhysRevE.73.026203 | No erratum found. Exact criterion Eq. (5); 240/256 ECA coarse-grained; infinite translation-invariant lattice, no open boundary. |
| R3-S23 | Goles–Meunier–Rapaport–Theyssier 2011; Ollinger 2009; Delorme–Mazoyer–Ollinger–Theyssier 2011 | arXiv:0912.1777v4 PDF read primary; others abstracts | *Theoret. Comput. Sci.* 412(1–2):2–21 (2011), DOI 10.1016/j.tcs.2010.10.005; arXiv:0906.3213; TCS 412(30):3866–3880 (2011), DOI 10.1016/j.tcs.2011.02.023 | No erratum found. Intrinsic universality, rescaling/sub-automaton; linear/expansive/reversible not intrinsically universal (Corollary 3). |
| R3-S24 | Merbis & Bakker 2024 | Lane-4 audit + arXiv:2406.04895v1 | ICCS 2024, LNCS 14832, pp. 33–47, DOI 10.1007/978-3-031-63749-0_3 | No erratum found. Empirical middle-bond MPO operator entanglement for 88 ECA, open boundary; not a contextual quotient. |
| R3-S25 | Kemeny & Snell 1976; Larsen & Skou 1991 | Kemeny–Snell chapter PDF read primary; Larsen–Skou abstract/metadata | *Finite Markov Chains*, Ch. 6 §6.3, Def. 6.3.1, Thm. 6.3.2; *Inf. Comput.* 94(1):1–28 (1991), DOI 10.1016/0890-5401(91)90030-6 | No erratum found. Strong lumpability condition; probabilistic bisimulation for transition systems. |
| R3-S26 | Su & Wonham 2004; Flordal et al. 2007; Cai–Zhang–Wonham 2015 | Abstract/snippets | DEDS 14(1):31–53 (2004); DEDS 17(4):475–504 (2007), DOI 10.1007/s10626-007-0018-z; IEEE TAC 60(3):659–670 (2015) | No erratum found. Su–Wonham Thm 3.1 NP-complete, Cor. 3.1 minimum-state supervisor NP-hard; relative observability Def. 1; supervision equivalence WODES 2006 Def. 14. |
| R3-S27 | Phrase-collision sources | Snippets/metadata | ZigZag Trie arXiv:2609.19914 (preprint 2026); Guo et al. arXiv:2106.03982; MDPI *Electronics* 15(15):3420 (2026); OpenAlex keyword; Li–Vitányi 4th ed. (2019) | “Contextual complexity” is used for string context pairs, emergent-language context variability, dialogue context, management/traffic context; \(C(x\mid y)\) is conditional Kolmogorov complexity. Not \(C(R\mid E)\) as realization cost. |
| R3-S28 | Preoteasa & Tripakis 2016; feedback in interface theories | Abstract/snippets | arXiv:1510.06379; Chilton et al. 2014 TCS; synchronous relational interfaces literature | Feedback composition in interface theories is delicate: behavior may be non-unique/nonconstructive even in deterministic systems; interface automata composition is asynchronous parallel, not feedback. |
| R3-S29 | Mathlib / CSLib formalization | Documentation pages | Mathlib.Computability.MyhillNerode; CSLib frontier minimal DFA page | Mathlib proves finite-left-quotient characterization of regularity and constructs `toDFA`; full minimal-DFA uniqueness is reported in CSLib, not verified here. No Lean formalization found for contextual quotient, interface automata, causal states, Ashby/Conant–Ashby, Kalman partial realization, index coding, CA coarse-graining. |
| R3-S30 | CA extras: partition/QCA coarse-graining, boundary control, observability | Abstracts/metadata | Costa–de Melo arXiv:1905.10391 / JCA 15(4) (2020); Duranthon–Di Molfetta PRA 103, 032224 (2021); arXiv:1606.05122; Plénet et al. 2022 DOI 10.1080/00207721.2022.2064556 | No erratum found. Relevant baselines for open/boundary CA, not contextual quotient theorems. |
| R3-S31 | OpenAI calibration caveat | Lane-4 audit | OpenAI MM nine-fourths repo; lane4 findings | Conditional on unverified lower bound; any Round-3 use of \(9/4\) or tripod contact inherits the lane-4 caveat. |

---

## A. Classical automata minimization and restricted/don’t-care behavior

### R3-S1. Moore (1956) — Gedanken-experiments
- **Citation:** E. F. Moore, “Gedanken-experiments on sequential machines,” in C. E. Shannon and J. McCarthy (eds.), *Automata Studies* (Annals of Mathematics Studies 34), Princeton University Press, 1956, pp. 129–153; DOI 10.2307/2964500.
- **URL:** https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf
- **Read:** primary PDF (CMU scan; article page numbers 129–153).
- **Model/field:** finite deterministic Moore machine: finite states \(q_i\), finite input alphabet, finite output alphabet; output is a function of present state; synchronous discrete time.
- **Definitions:** simple experiment (single input/output sequence), multiple experiment (several copies, different sequences); two states indistinguishable iff every experiment gives the same outcome; distinguishable otherwise; machine indistinguishable if no experiment distinguishes.
- **Theorems:** Theorem 1 (machine with pairwise distinguishable states but no single simple experiment determines initial state); Theorem 2 (any finite-length multiple experiment can be fooled by another machine); Theorem 3 (strongly connected S + T indistinguishable by simple experiments ⇒ for every state of S there is a state of T indistinguishable from it); **Theorem 4** (the class of machines indistinguishable from a strongly connected S by simple experiments has a unique-up-to-isomorphism member with a minimal number of states, the reduced form; it is strongly connected and has pairwise distinguishable states); Theorem 5 (strongly connected S is in reduced form iff every pair of states is distinguishable).
- **Hypotheses:** Theorem 4 explicitly requires S **strongly connected**. For a general machine one first restricts to the reachable part/service; uniqueness of the minimal quotient is for the strongly connected/reachable case.
- **Relevance:** exact ancestor of the finite-state contextual quotient when the environment tests all input sequences. The “environment” is the experimenter; there is no arbitrary environment machine or interface.
- **Corrections/status:** no erratum found. OCR of the scan sometimes renders “Theorem 4” as “Theorem hi/k”; the statement was verified from the PDF snippet and independent search.
- **Formalization scope:** Mathlib’s `MyhillNerode` covers the DFA/left-quotient analogue; Moore-machine reduction itself is not found in Mathlib. CSLib reports a minimal-DFA theorem.

### R3-S2. Myhill (1957) / Nerode (1958) — residual equivalence
- **Citation:** J. R. Myhill, *Finite Automata and the Representation of Events*, WADC Technical Report 57-624 (1957); A. Nerode, “Linear automaton transformations,” *Proc. Amer. Math. Soc.* 9(4):541–544 (1958), DOI 10.1090/S0002-9939-1958-0135681-9.
- **Read:** metadata + standard formulation.
- **Statement:** \(x\equiv_L y\iff \forall z,\ xz\in L\Leftrightarrow yz\in L\); \(L\) is regular iff the right congruence has finite index; the minimal DFA has one state per class.
- **Hypothesis/nuance:** Nerode’s 1958 paper states the state-minimality idea as **Lemma 2**, not as the modern language theorem; the modern DFA statement is textbook packaging.
- **Relevance:** any finite-state contextual quotient defined by “same residual behavior on allowed traces” is a relative form of this equivalence; monotonicity under adding tests is immediate. That makes the finite-state core of Round 3 a repackaging unless environment coupling, non-congruence, or cost/bridge questions add content.
- **Formalization scope:** `Mathlib.Computability.MyhillNerode` formalizes left quotients, `Language.toDFA`, `Language.accepts_toDFA`, and `Language.isRegular_iff_finite_range_leftQuotient`. It does not, by itself, state full minimal-DFA uniqueness; CSLib reports that separately.

### R3-S3. Paull & Unger (1959) — incompletely specified Mealy machines
- **Citation:** M. C. Paull and S. H. Unger, “Minimizing the number of states in incompletely specified sequential switching functions,” *IRE Trans. Electronic Computers* EC-8(3):356–367 (1959), DOI 10.1109/TEC.1959.5222697.
- **Read:** metadata/abstract + De Micheli chapter (secondary) + multiple corroborating summaries; original PDF not retrieved.
- **Statement (as reported):** For an incompletely specified Mealy machine (some transitions and/or outputs unspecified), compatible states are states whose specified behavior can be merged without conflict (outputs agree where both specified; implied successor pairs compatible). The minimum number of states is the size of a **minimum closed cover by compatible state sets**. A cover can overlap; maximal compatibles need not be optimal; compatibility is not transitive; the minimum is not unique.
- **Field:** finite incompletely specified deterministic sequential machines; “don't-care” entries are freely fillable.
- **Relevance:** This is the classical case where the context makes some observations/inputs irrelevant. It directly contradicts a naive “minimal contextual quotient is a unique partition quotient” theorem. A quotient of R may not be optimal; arbitrary replacement is a cover/partial realization.
- **Corrections/status:** no erratum found. De Micheli chapter states “compatibility is not an equivalency relation; minimum finite-state machine is not unique; implication relations make problem intractable.”

### R3-S4. Pfleeger (1973) / Garey–Johnson (1979) — hardness
- **Citation:** C. P. Pfleeger, “State reduction in incompletely specified finite-state machines,” *IEEE Trans. Computers* C-22(12):1099–1102 (1973), DOI 10.1109/T-C.1973.223655; M. R. Garey and D. S. Johnson, *Computers and Intractability: A Guide to the Theory of NP-Completeness* (W. H. Freeman, 1979), problem AL7 “Reduction of incompletely specified automata.”
- **Read:** abstract/metadata + Garey–Johnson problem snippet.
- **Statement:** deciding whether an incompletely specified deterministic finite-state machine can be reduced to \(k\) states is NP-complete/NP-hard; exact minimization is intractable.
- **Relevance:** any finite-horizon/don’t-care contextual minimization problem in Round 3 that does not have a congruence structure is likely NP-hard, so exact atlas results must be small-case or special-family.
- **Formalization scope:** none found.

### R3-S5. Valmari & Lehtinen (2008) — partial-transition DFAs
- **Citation:** A. Valmari and P. Lehtinen, “Efficient minimization of DFAs with partial transition functions,” STACS 2008, pp. 645–656, DOI 10.4230/LIPIcs.STACS.2008.1328; arXiv:0802.2826v1.
- **Read:** primary PDF.
- **Field/model:** PT-DFA = deterministic finite automaton whose transition relation is a partial function; alphabet \(\Sigma\), final states \(F\); missing transition \(\delta(q,a)=\bot\).
- **Results:** abstract algorithm (Fig. 1); Lemma 2.1 (states split only if languages differ); Lemma 2.2 (partition consistent with transitions); **Lemma 2.3** (result accepts same language; every PT-DFA accepting the language has at least as many states and transitions; if it has the same number of states it is isomorphic with D′ ignoring Σ, or is the one-state empty-language form); Theorem 4.1 (implementation computes same partition); \(O(m\lg n)\) time, \(O(m+n+\alpha)\) memory.
- **Hypotheses/nuance:** partial transitions ≠ don't-care outputs: missing transitions are “reject/undefined”, not freely chosen behavior. The minimal PT-DFA is unique up to isomorphism except the empty-language edge case. An earlier search summary claiming non-uniqueness is wrong for this model.
- **Relevance:** one classical answer to “inputs not accepted in some states,” but not to a language of allowed environment traces that is not a partial-transition DFA.
- **Formalization scope:** none found.

### R3-S6. de Alfaro & Henzinger (2001) — interface automata
- **Citation:** L. de Alfaro and T. A. Henzinger, “Interface automata,” ESEC/FSE 2001, pp. 109–120, DOI 10.1145/503209.503226.
- **URL:** https://luca.dealfaro.com/papers/01/FSE01.pdf ; https://www.cs.wpi.edu/~heineman/html/teaching_/CS562/p109-de_alfaro.pdf
- **Read:** FSE 2001 PDF (OCR/font encoding partly garbled; definitions readable) + search snippets confirming theorem numbers.
- **Model:** labeled transition system with states, at most one initial state, disjoint sets of input, output, internal actions; not necessarily input-enabled; illegal inputs express environment assumptions; optimistic composition \(P\parallel Q\) prunes states from which the environment cannot avoid illegal states; refinement is alternating simulation with contravariant input/output typing.
- **Definitions/numbers:** Definition 1 (interface automaton), Def. 2 (execution fragment), Def. 3 (composable), Def. 4 (product), Def. 5 (illegal states), Def. 6 (environment), Def. 7 (legal environment), Def. 8 (compatibility), Def. 9 (compatible states), Def. 10 (composition). The paper’s theorem numbering (confirmed by search snippets for Theorems 3 and 5; compositional theorem inferred as Theorem 4): Theorem 1 composition associative; Theorem 2 linear-time compatibility/composition; **Theorem 3 refinement is a preorder**; **Theorem 5 checking refinement is PTIME-complete**; compositional refinement theorem with input-alphabet side condition; single-threaded composition theorems.
- **What it does not do:** it does not define a minimum-state contextual realization or a state-count \(C(R\mid E)\); refinement is a preorder, not a minimal quotient theorem.
- **Later limits/contradictions:** R3-S7 reports that classical alternating-simulation refinement is not compositional for all interface automata / is too strong without input determinism; a weaker trace-based substitutive preorder is proposed. So even the interface-compositionality prior is not unconditional.
- **Formalization scope:** no Lean formalization found.

### R3-S7. Interface-automata critiques / trace-based preorder
- **Citation:** W. Vogler and G. Lüttgen, “A linear-time branching-time perspective on interface automata,” *Acta Informatica* (2020), DOI 10.1007/s00236-020-00369-4; C. Chilton, B. Jönsson, M. Z. Kwiatkowska, “An algebraic theory of interface automata,” *Theoret. Comput. Sci.* 549 (2014), DOI 10.1016/j.tcs.2014.07.018.
- **Read:** abstract/snippets.
- **Claims (as reported):** interface automata are limited to safety; alternating simulation is conceptually more complex than trace containment; the later input-deterministic definition is too strong for substitutivity; a trace-based linear-time refinement is the weakest preorder preserving substitutivity; Vogler–Lüttgen recommend the coarser IA-refinement preorder for future work.
- **Relevance:** any Round-3 claim that “refinement/compositionality is settled by interface automata” needs the input-determinism/side conditions and this later correction.

---

## B. Cybernetics: requisite variety and the good regulator

### R3-S8. Ashby (1956, 1958) — requisite variety
- **Citation:** W. R. Ashby, *An Introduction to Cybernetics*, Chapman & Hall (1956), Ch. 11, §11/5; “Requisite variety and its implications for the control of complex systems,” *Cybernetica* 1(2):83–99 (1958).
- **URL:** https://pespmc1.vub.ac.be/books/AshbyReqVar.pdf ; https://ashby.info/Ashby-Introduction-to-Cybernetics.pdf
- **Read:** 1958 primary PDF; 1956 passages via PDF/search.
- **Model:** set D of disturbances, set R of responses, outcome matrix \(D\times R\to Z\); goal subset of outcomes; regulator R; variety = number of distinguishable elements, measured logarithmically in bits.
- **Results:** Law of requisite variety: minimal outcome variety \(V_o\ge V_d-V_r\) (logarithmic varieties); entropy version, with \(H_d(R)\) conditional entropy (R constant case): \(H(E)\ge H(D)+H_d(R)-H(R)\) (Eq. (2)); if \(H_d(R)=0\), reducing \(H(E)\) demands at least equal increase in \(H(R)\).
- **Hypotheses/nuance:** set-theoretic/entropy inequalities; no assumption of determinism of R beyond mapping; no minimal-realization or state-count theorem.
- **Relevance:** the phrase “contextual complexity” in cybernetics is closest to “variety of relevant disturbances/conditions” (contextual complexity = variety of environmental conditions). This is a **capacity inequality**, not \(C(R\mid E)\).
- **Formalization scope:** none found.

### R3-S9. Conant & Ashby (1970) — good regulator theorem
- **Citation:** R. C. Conant and W. R. Ashby, “Every good regulator of a system must be a model of that system,” *Int. J. Systems Sci.* 1(2):89–97 (1970), DOI 10.1080/00207727008920220; received 3 June 1970.
- **URL:** https://pespmc1.vub.ac.be/books/Conant_Ashby.pdf
- **Read:** primary PDF.
- **Model:** finite sets R, S, Z and mapping \(\psi:R\times S\to Z\); outcome entropy \(H(Z)=-\sum_z p(z)\log p(z)\); \(p(S)\) fixed; regulator behavior specified by conditional distributions \(p(R\mid S)\); “optimal” means minimal \(H(Z)\).
- **Theorem (unnumbered):** “The simplest optimal regulator R of a reguland S produces events R which are related to the events S by a mapping \(h:S\to R\).” Proof uses a lemma: for each \(s_j\), the set of \(r_i\) with positive conditional probability maps under \(\psi\) to a single \(z_k\); then choose one \(r_i\) for each \(s_j\), yielding a deterministic \(p(R\mid S)=\{0,1\}\), i.e., a function.
- **Hypotheses actually used in proof:** finite sets; \(p(S)\) exists and fixed; unique \(p(Z)\) for optimal distributions (assumed “without essential loss”); no distribution D appears in the proof.
- **What it does not prove:** not a minimum-state realization theorem; the mapping \(h\) need not be injective or an isomorphism; “model” in the theorem is only “regulator events are a mapping of system events”; no causal-state or predictive-optimality claim; no state-count lower bound.
- **Critique/contradiction:** Baez (2016) notes the theorem statement omits assumptions introduced in the proof and that the “good outcomes” set and disturbance D are not clearly connected to the statement; MathOverflow threads debate rigor. Treat the slogan (“every good regulator is a model”) as a heuristic, not a theorem of minimal realization.
- **Formalization scope:** none found.

### R3-S10. Francis & Wonham (1976) — internal model principle
- **Citation:** B. A. Francis and W. M. Wonham, “The internal model principle of control theory,” *Automatica* 12(5):457–465 (1976), DOI 10.1016/0005-1098(76)90006-6.
- **Read:** abstract/metadata.
- **Claims:** finite-dimensional LTI plant, deterministic exogenous reference/disturbance signals; a compensator achieving closed-loop stability and output regulation robustly to small parameter variations must use feedback of the regulated output and contain a suitably reduplicated internal model of the exogenous signal dynamics.
- **Relevance:** a genuine context-dependent realization requirement in linear robust control: the context (class of exogenous signals) forces model content in the controller. But the theorem is about robust regulation/structure, not minimum state count; it does not supply \(C(R\mid E)\) as a scalar.
- **Theorem number/status:** exact theorem number not verified; no erratum found.
- **Formalization scope:** none found.

---

## C. Computational mechanics, causal states, causal abstraction, effective states

### R3-S11. Shalizi & Crutchfield (2001) — causal states and statistical complexity
- **Citation:** C. R. Shalizi and J. P. Crutchfield, “Computational mechanics: pattern and prediction, structure and simplicity,” *J. Stat. Phys.* 104:817–879 (2001), DOI 10.1023/A:1010388907793; arXiv:cond-mat/9907176v2 (19 Jun 2000); earlier C. R. Crutchfield and K. Young, “Inferring statistical complexity,” PRL 63:105–108 (1989), DOI 10.1103/PhysRevLett.63.105.
- **Read:** arXiv v2 PDF primary.
- **Model/hypotheses:** stationary stochastic process with a finite-history/semi-infinite past and future; finite-entropy assumptions for the main theorems (extensions in App. F); causal states \(\epsilon(\leftarrow s)=\{\leftarrow s': P(\to S=\to s\mid \leftarrow S=\leftarrow s)=P(\to S=\to s\mid \leftarrow S=\leftarrow s')\ \forall \to s\}\).
- **Definitions/theorems:** Definition 4: statistical complexity of a state class \(C_\mu(R)=H[R]\); Definition 5: causal states; Definition 11: prescient rivals \(\hat R\) (same conditional future entropy for all L: \(H[\to S_L\mid \hat R]=H[\to S_L\mid S]\)); Definition 12 statistical complexity. **Theorem 1** (maximally prescient: \(H[\to S_L\mid R]\ge H[\to S_L\mid S]\) for all L); **Theorem 2** (minimal: for all prescient rivals \(\hat R\), \(C_\mu(\hat R)\ge C_\mu(S)\)); **Theorem 3** (unique: if equality then invertible relabeling a.e.); Theorem 4 (minimally stochastic).
- **Critical nuance:** the minimization is of **state entropy** \(H[R]\), not number of states. A rival with fewer states but higher state entropy could in principle exist; the theorem does not bound state count. Also the equivalence is relative to the *full future distribution* of the process, not to an arbitrary external environment machine.
- **Relevance:** for deterministic finite-horizon full-observation processes, this reduces to the Myhill–Nerode/backward-signature quotient; this is the closest computational-mechanics ancestor of \(C(R\mid E)\), but not the same object.
- **Formalization scope:** none found.

### R3-S12. Beckers & Halpern (2019) — causal abstraction
- **Citation:** S. Beckers and J. Y. Halpern, “Abstracting causal models,” AAAI-19, pp. 2678–2685; arXiv:1812.03789.
- **Read:** primary PDF.
- **Definitions/theorems:** causal model \(M=(S,F,I)\) with signature \((U,V,R)\), allowed interventions \(I\), context \(\vec u\); exact \((\tau,\omega)\)-transformation (Def. 3.1); uniform transformation (Def. 3.5); Proposition 3.6; compatible \(\tau'\) (Def. 3.7); Theorem 3.8 (equivalence of uniform transformation and existence of compatible \(\tau_U\)); Theorem 3.9 (closure under composition); \(\omega_\tau\) (Def. 3.12); \(\tau\)-abstraction (Def. 3.13); strong \(\tau\)-abstraction (Def. 3.14); constructive \(\tau\)-abstraction (Def. 3.17).
- **Field/scope:** recursive (acyclic) deterministic causal models, probabilistic models; interventions; high-level model must be surjective image of low-level; interventions allowed can be restricted by \(\tau\).
- **Relevance:** the `strong` vs `weak` allowed-intervention distinction is a precise conceptual prior for “behavior only needs to match in context E.” But there is no cost/minimality/state-count notion; abstraction maps are model-level, not machine quotients.
- **Formalization scope:** none found.

### R3-S13. Hoel, Albantakis & Tononi (2013) — effective information / causal emergence
- **Citation:** E. P. Hoel, L. Albantakis, G. Tononi, “Quantifying causal emergence shows that macro can beat micro,” *PNAS* 110(49):19790–19795 (2013), DOI 10.1073/pnas.1314922110.
- **Read:** abstract/PMC snippets.
- **Claims:** effective information (EI) measures how strongly a mechanism constrains past/future under interventions; a coarse-grained macro model can have higher EI than the micro model (causal emergence). This is not a minimum realization cost; EI favors determinism and selectivity, and macro can beat micro in information, not in state-count minimality.
- **“Effective state” usage:** informal macrostate that is causally useful; no unique formal definition. Shalizi’s thesis also uses “effective state” for predictive equivalence classes.
- **Critiques in literature:** causal emergence has been criticized for averaging/intervention assumptions (e.g., Dewhurst 2020); not central to this audit.
- **Formalization scope:** none found.

### R3-S14. Bishop & Atmanspacher (2006); Atmanspacher & beim Graben (2009) — contextual emergence
- **Citation:** R. C. Bishop and H. Atmanspacher, “Contextual emergence in the description of properties,” *Foundations of Physics* 36(12):1753–1777 (2006), DOI 10.1007/s10701-006-9082-8; H. Atmanspacher and P. beim Graben, “Contextual emergence,” *Scholarpedia* 4(3):7997 (2009), DOI 10.4249/scholarpedia.7997.
- **Read:** abstract/snippets.
- **Definition (reported):** lower-level descriptions provide **necessary but not sufficient** conditions for higher-level properties; a contingent context (e.g., stability conditions, partitions) supplies sufficiency; examples include molecular structure/chirality and temperature/thermal equilibrium.
- **Relevance:** conceptual phrase collision/ancestor: “contextual emergence” is not a quantitative complexity or minimal realization; it has no state count, interface, or cost unit. It should not be cited as prior art for \(C(R\mid E)\) beyond the general idea that context is needed to select a coarse description.
- **Formalization scope:** none found.

---

## D. Linear realization, model reduction, exogenous inputs

### R3-S15. Kalman (1963) — minimal realization theorem
- **Citation:** R. E. Kalman, “Mathematical description of linear dynamical systems,” *J. SIAM Control Ser. A* 1(2):152–192 (1963), DOI 10.1137/0301010.
- **URL:** https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JSIAM-1963.pdf
- **Read:** primary PDF (41 pp.).
- **Model:** finite-dimensional continuous-time LTI system \(\dot x=F(t)x+G(t)u\), \(y=H(t)x\); impulse-response matrix \(S(t,\tau)\); realization; algebraic equivalence.
- **Theorems:** Theorem 1 (realizability iff \(S(t,\tau)=P(t)Q(\tau)\)); Theorem 2 (periodic/analytic impulse response has irreducible realizations of same dimension \(n\), algebraically equivalent); Theorem 3 (stationary case strictly equivalent); **Theorem 5** (canonical structure theorem: state decomposes into A controllable-unobservable, B controllable-observable, C uncontrollable-unobservable, D uncontrollable-observable); **Theorem 7** (impulse response depends only on Part B; any two completely controllable/observable realizations algebraically equivalent; realization irreducible iff completely controllable and completely observable at all times); **Theorem 8** (main result: impulse response identifies Part B alone; this part has the smallest dimension among all realizations; unique up to algebraic equivalence).
- **Important nuance:** Kalman 1963 does not phrase the result in terms of a Hankel matrix (word “Hankel” does not occur in the text). The Hankel-rank statement is from Ho–Kalman (1966) / Tether (1970).
- **Formalization scope:** none found.

### R3-S16. Ho & Kalman (1966), Tether (1970), Kalman (1971) — Hankel rank and partial realization
- **Citations:** B. L. Ho and R. E. Kalman, “Effective construction of linear state-variable models from input/output functions,” *Regelungstechnik* 14(12):545–548 (1966), DOI 10.1524/auto.1966.14.112.545, NTRS 19670049337; A. J. Tether, “Construction of minimal linear state-variable models from finite input-output data,” *IEEE Trans. Automatic Control* AC-15(4):427–436 (1970); R. E. Kalman, “On minimal partial realizations of a linear input/output map,” in *Aspects of Network and System Theory* (1971), pp. 385–407, NTRS 19710063493.
- **Read:** Tether 1970 PDF primary; Ho–Kalman and Kalman 1971 metadata/snippets.
- **Infinite-sequence results (Tether Prop. 2–3):** for Markov parameters \(Y_i\), form block Hankel \(H_{N',N}\); finite-dimensional realization exists iff ranks stabilize \(pH_{N',N}=pH_{N'+i,N+j}=n_0\) for all \(i,j\); then minimal dimension \(n_0=pH_{N',N}\). Ho–Kalman gives the construction; exact theorem number not verified.
- **Finite-sequence/minimal partial realization:** Tether Defs. 6–7: partial realization of order \(N_0\) matches first \(N_0\) Markov parameters; minimal partial realization minimizes dimension. **Tether Theorem 1:** the minimal dimension is \(n(N_0)\), the lower bound obtained from the incomplete Hankel array (sum of rank increments), not simply the rank of a single finite Hankel block; a minimal extension exists; \(N(N_0),N'(N_0)\) are invariants; minimal extensions can be non-unique unless the stabilization/realizability condition holds. **Kalman 1971 Main Theorem 9.7** (as reported): every minimal realization of a finite partial sequence has dimension \(n_0(A_r)\); uniqueness when \(r\ge\lambda'(A_r)+\lambda''(A_r)\), otherwise multiple minimal realizations possible.
- **Relevance to Round 3:** finite-horizon linear contextual rank is the minimal partial realization problem when only finitely many input/output data are exposed. The unrestricted minimum-rank replacement \(S\) is trivial; the state-space/partial-realization version is classical and can be non-unique.
- **Formalization scope:** none found.

### R3-S17. Restricted input subspace and restricted Hankel rank
- **Citations:** J. C. Willems and S. K. Mitter, “Controllability, observability, pole allocation, and state reconstruction,” *IEEE Trans. Automatic Control* 16(6):582–595 (1971); standard linear-systems lecture notes (MIT 6.241J Lecture 21; TU/e/Leuven notes) for the restricted-input formula.
- **Read:** metadata + standard derivations.
- **Formula:** for realization \((A,B,C,D)\), minimum order for zero-initial-state behavior from allowed input subspace \(U_0\): replace \(B\) by \(B_R=B R\) where columns of \(R\) span \(U_0\); reachable \(\mathcal R_R=\mathrm{span}\{B_R,AB_R,\ldots\}\); unobservable \(\mathcal N_R=\mathcal R_R\cap\bigcap_k\ker(CA^k)\); minimal order \(=\dim(\mathcal R_R/\mathcal N_R)=\operatorname{rank} H_R\), where \(H_R\) is the block Hankel matrix of \(CA^{k-1}B_R\). Caveat from notes: if arbitrary initial states must also be represented, inaccessible states may still affect output.
- **Relevance:** the exact linear analogue of \(C(R\mid E)\) for input restriction and output observation is classical reachability/observability/Hankel rank. The “contextual rank” \(r(T\mid U,W)=\operatorname{rank}(W T|_U)\) is the finite static special case; an unrestricted replacement attains it, but a state-space realization or sparsity-constrained replacement may not.
- **Formalization scope:** none found.

---

## E. Tensor restriction, network coding, index coding

### R3-S18. Christandl, Vrana & Zuiddam (2017/2023) — asymptotic restriction
- **Citation:** M. Christandl, P. Vrana, J. Zuiddam, “Universal points in the asymptotic spectrum of tensors,” STOC 2018; *J. Amer. Math. Soc.* 36(1):31–79 (2023), DOI 10.1090/jams/996; arXiv:1709.07851v3.
- **Read:** arXiv HTML v3.
- **Definitions:** \(f\ge g\) (f restricts to g) if \(g=f\circ(A_1,\ldots,A_k)\) for linear maps \(A_i\); asymptotic restriction \(f\gtrsim g\) if \(f^{\otimes n+a(n)}\ge g^{\otimes n}\) for some \(a(n)=o(n)\); restriction and asymptotic restriction are preorders; equivalence/isomorphism; direct sum/tensor product; spectral points are maps monotone under restriction, multiplicative under tensor product, additive under direct sum, normalized on \(\langle n\rangle\); Theorem 1.1 (Strassen spectral theorem); universal spectral points = quantum functionals.
- **Relevance:** the mathematically standard preimage/restriction order for tensors. “Contextual tensor cost” with a linear environment contraction is a restriction-monotone optimization in a declared preimage class; the general asymptotic theory is already in place. Exact minimum rank in a preimage class is a different (usually hard) question.
- **Formalization scope:** none found.

### R3-S19. Quantum max-flow/min-cut (QMF/QMC)
- **Citations:** S. Cui, M. Freedman, O. Sattath, R. Stong, U. Vazirani, “Quantum max-flow/min-cut,” *J. Math. Phys.* 57, 062206 (2016), DOI 10.1063/1.4954231; arXiv:1508.04644v3; M. B. Hastings, “Quantum max-flow/min-cut,” *Comm. Math. Phys.* (2016), DOI 10.1007/s00220-016-2791-8; arXiv:1603.03717v1.
- **Read:** lane-4 audit (abstracts/theorems).
- **Statements:** QMF ≤ QMC always; equality if all edge capacities are powers of a common integer (Theorem 3.8); explicit networks with strict QMF < QMC; ratio tends to 1 as edge dimension grows.
- **Relevance:** tensor-network cut bounds are not generally exact; therefore a “contextual tensor/restriction cost” defined by a boundary cut or min-cut cannot be assumed to equal a minimum replacement rank. QMF/QMC optimizes over vertex tensors, not a fixed tensor constrained by an external environment map.
- **Formalization scope:** none found.

### R3-S20. Index coding and minrank
- **Citations:** Z. Bar-Yossef, Y. Birk, T. S. Jayram, T. Kol, “Index coding with side information,” FOCS 2006, pp. 197–206; *IEEE Trans. Information Theory* 57(3):1479–1494 (2011), DOI 10.1109/TIT.2010.2103753; minrank hardness: “Improved NP-Hardness of Approximation for Orthogonality Dimension and Minrank,” STACS 2023, LIPIcs 254, DOI 10.4230/LIPIcs.STACS.2023.20; “Hardness of Linear Index Coding on Perturbed Instances,” Allerton 2022.
- **Read:** abstract/snippets.
- **Statement:** side-information graph \(G\); a matrix \(M\) fits \(G\) if \(M_{ii}=1\) and \(M_{ij}=0\) whenever receiver \(i\) does not know \(x_j\); \(\operatorname{minrk}_{\mathbb F}(G)=\min\{\operatorname{rank}_{\mathbb F} M:M\text{ fits }G\}\). Theorem 5 (FOCS): minimum length of a scalar binary linear index code \(=\operatorname{minrk}_2(G)\). This is exact for linear codes; nonlinear codes can be shorter (the paper does not claim linear optimality for all G). Computing minrank is NP-hard (later work).
- **Relevance:** the closest prior for “minimum rank subject to context/side-information”: a minimum-rank matrix completion with prescribed entries. It is conceptually the same *shape* as a linear contextual rank but with entrywise zeros rather than a subspace projection; it is hard.
- **Formalization scope:** none found.

### R3-S21. Network coding and index coding equivalence
- **Citations:** R. Ahlswede, N. Cai, S.-Y. R. Li, R. W. Yeung, “Network information flow,” *IEEE Trans. Information Theory* 46(4):1200–1216 (2000), DOI 10.1109/18.850663; S.-Y. R. Li, R. W. Yeung, N. Cai, “Linear network coding,” *IEEE Trans. Information Theory* 49(2):371–381 (2003), DOI 10.1109/TIT.2002.807285; R. Koetter and M. Médard, “An algebraic approach to network coding,” *IEEE/ACM Trans. Networking* 11(5):782–795 (2003); M. Effros, S. El Rouayheb, M. Langberg, “An equivalence between network coding and index coding,” *IEEE Trans. Information Theory* 61(5):2478–2487 (2015), DOI 10.1109/TIT.2015.2414926; arXiv:1211.6660.
- **Read:** metadata/abstracts + lane-4 audit.
- **Statements:** single-source multicast network coding achieves min-cut rate; linear network codes suffice; algebraic framework; network coding and index coding are equivalent in feasibility (linear and nonlinear). Index coding with side information has min-cut not sufficient.
- **Relevance:** shows that in networks with receiver side information, a cut/min-cut bound is not exact; the optimal broadcast rate depends on context structure (minrank). This is a strong precedent that “context” can change minimal resource and that simple cut invariants fail.
- **Formalization scope:** none found.

---

## F. Cellular-automata coarse-graining, open systems, embeddings

### R3-S22. Israeli & Goldenfeld (2006) — exact CA coarse-graining
- **Citation:** N. Israeli and N. Goldenfeld, “Coarse-graining of cellular automata, emergence, and the predictability of complex systems,” *Phys. Rev. E* 73, 026203 (2006), DOI 10.1103/PhysRevE.73.026203; arXiv:nlin/0508033v1.
- **Read:** primary arXiv PDF.
- **Model:** 1D nearest-neighbor CA on an infinite translation-invariant lattice; supercell size N; projection \(P:\{S_A\}^N\to\{S_B\}\); supercell CA \(A^N\); requirement \(P\cdot f_A^T\cdot a(0)=f_B\cdot P\cdot a(0)\) for every initial condition (Eq. (1)); time scale \(T\); explicit criterion \(f_B[P(x_1),P(x_2),P(x_3)]=P(f_{A^N}[x_1,x_2,x_3])\) (Eq. (3)) and single-valuedness (Eq. (4)); matrix form \(P A^N=B P_3\) (Eq. (5)).
- **Results:** 240/256 elementary rules exact-coarse-grained with small supercells; 16 failures (rules 30,45,106,154 and symmetries); Rule 110 coarse-grained to a 63-color CA; discussion of relevant/irrelevant degrees of freedom.
- **Limits:** homogeneous/infinite lattice; no open boundary/environment machine; projection is not a minimal state quotient of a finite transducer; no causal cost.
- **Formalization scope:** none found.

### R3-S23. Goles–Meunier–Rapaport–Theyssier (2011) and CA embeddings
- **Citations:** E. Goles, P.-E. Meunier, I. Rapaport, G. Theyssier, “Communication complexity and intrinsic universality in cellular automata,” *Theoret. Comput. Sci.* 412(1–2):2–21 (2011), DOI 10.1016/j.tcs.2010.10.005; arXiv:0912.1777v4; N. Ollinger, “Intrinsically universal cellular automata,” arXiv:0906.3213; M. Delorme, J. Mazoyer, N. Ollinger, G. Theyssier, “Bulking I: an abstract theory of bulking,” *Theoret. Comput. Sci.* 412(30):3866–3880 (2011), DOI 10.1016/j.tcs.2011.02.023.
- **Read:** Goles primary arXiv PDF; others abstracts.
- **Definitions (Goles):** CA \(F\) sub-automaton of \(G\) if injective \(\iota\) with \(\iota\circ F=G\circ\iota\); \(F\) simulates \(G\) if a rescaling of \(G\) is a sub-automaton of a rescaling of \(F\), with rescaling parameters packing \(m\), iteration \(t\), shift \(z\); Definition 6 intrinsic universality; reversible universality.
- **Results:** **Corollary 2**: intrinsically universal CA has maximal communication complexity for Prediction, Invasion, Cycle problems; **Corollary 3**: intrinsically universal CA cannot be expansive, linear, or reversible; concrete rules 218, 94, 33 are not intrinsically universal; linear rules 90/102/170 are excluded by Corollary 3.
- **Relevance:** “open/embedded” CA behavior is studied as simulation/embedding, not as a contextual minimal quotient; no environment-dependent state count.
- **Formalization scope:** none found.

### R3-S24. Merbis & Bakker (2024) — MPO operator entanglement
- **Citation:** F. Merbis and M. Bakker, “Operator entanglement growth quantifies complexity of cellular automata,” ICCS 2024, LNCS 14832, pp. 33–47, DOI 10.1007/978-3-031-63749-0_3; arXiv:2406.04895v1.
- **Read:** lane-4 audit (Eq. (5), Secs. 2–3).
- **Definition:** middle-bond operator entanglement \(S_{L/2}(t)=-\sum_i s_i^2\log_2(s_i^2)\) of the one-step transition matrix MPO, open boundary, singular-value spectrum; empirical for 88 unique ECA; bond-dimension cutoff ~1000; maximal growth \(S(t)=2t\) when uniform and bond dimension \(4^t\).
- **Relevance:** a strong cut-based empirical baseline for CA; not a contextual quotient and not a theorem. Do not equate its “complexity” with \(C(R\mid E)\).
- **Formalization scope:** none found.

### R3-S25. Extra CA/boundary baselines
- **Citations:** P. C. S. Costa and F. de Melo, “Coarse graining of partitioned cellular automata,” arXiv:1905.10391; *J. Cellular Automata* 15(4):305–331 (2020); O. Duranthon and G. Di Molfetta, “Coarse-grained quantum cellular automata,” *Phys. Rev. A* 103, 032224 (2021), arXiv:2011.04287; “Toward a boundary regional control problem for Boolean cellular automata,” arXiv:1606.05122; J. Plénet, S. El Yacoubi, C. Raïevsky, L. Lefèvre, “Observability of cellular automata,” *Int. J. Systems Science* 53(14):2901–2917 (2022), DOI 10.1080/00207721.2022.2064556 (metadata only).
- **Relevance:** open/boundary CA control and observability exist, but no source found that computes a contextual minimal quotient for CA under environment families.

---

## G. Compositional/minimization connections in discrete-event systems

### R3-S26. Supervisor reduction, supervision equivalence, relative observability
- **Citations:** R. Su and W. M. Wonham, “Supervisor reduction for discrete-event systems,” *Discrete Event Dynamic Systems* 14(1):31–53 (2004); H. Flordal, R. Malik, M. Fabian, K. Åkesson, “Compositional synthesis of maximally permissive supervisors using supervision equivalence,” *Discrete Event Dynamic Systems* 17(4):475–504 (2007), DOI 10.1007/s10626-007-0018-z; H. Flordal and R. Malik, “Supervision equivalence,” WODES 2006, pp. 155–160, DOI 10.1109/WODES.2006.1678424; K. Cai, R. Zhang, W. M. Wonham, “Relative observability of discrete-event systems and its supremal sublanguages,” *IEEE Trans. Automatic Control* 60(3):659–670 (2015).
- **Read:** abstract/snippets.
- **Claims:** Su–Wonham control cover: groups of supervisor states with compatible control decisions and successor compatibility; cover (not necessarily partition) suffices and is necessary for reduction; **Theorem 3.1** decision problem NP-complete, **Corollary 3.1** minimum-state supervisor NP-hard. Flordal et al.: supervision equivalence is preserved under arbitrary composition; compositional synthesis preserves maximally permissive controllable nonblocking supervisor. Cai–Zhang–Wonham **Definition 1** relative observability: \(K\subseteq C\subseteq L_m(G)\), for all \(s,s'\) with \(P(s)=P(s')\), one-step continuation and marked membership conditions; relative observability is closed under unions, stronger than observability, weaker than normality.
- **Relevance:** the recognized prior art for “minimal realization/quotient under partial observation and an ambient context C”: cover-based, not partition-based, and NP-hard for exact minimum. It is a direct ancestor of the Round-3 finite-state contextual quotient under observation restriction.
- **Formalization scope:** none found.

---

## H. Phrase collisions and formalization status

### R3-S27. Phrase/notation collisions
- **`contextual computational complexity` / `C(R|E)`**: no standard formal definition or prior minimum-realization quantity found by targeted searches. The exact phrase “contextual computational complexity” appears only in generic “context of computational complexity” discussions and “complexity of contextual reasoning” (multi-context systems), not as a realization cost.
- **`contextual complexity`**: used in unrelated fields, e.g.:
  - string algorithms: \(CC(P,T)=\sum_{q\ge1}|\mathcal C_T(P,q)|\) counts distinct context pairs (ZigZag Trie, arXiv:2609.19914, preprint 2026);
  - emergent-language expressivity (Guo et al., arXiv:2106.03982);
  - dialogue (MDPI *Electronics* 15(15):3420, 2026);
  - organization/management/traffic environmental complexity; cybernetics “variety of relevant conditions.”
- **`C(x|y)`**: standard notation for conditional Kolmogorov complexity (Li & Vitányi, *An Introduction to Kolmogorov Complexity and Its Applications*, 4th ed., 2019). Using \(C(R\mid E)\) risks collision with this.
- **`contextual equivalence`**: in process algebra, \(P\simeq_{\rm ctx}Q\) iff all process contexts preserve observations (Milner/CCS, barbed congruence); unrelated to a minimum realization.
- **`contextual tensor` / `contextual rank`**: ML recommender/attention uses “contextual tensor/ranking” (e.g., Tensor Product Attention; contextual recommender systems), not tensor restriction rank.
- **`feedback equivalence`**: in control theory, coordinate change + feedback law; not a finite-state machine contextual quotient.
- **`contextual emergence`**: Bishop–Atmanspacher conceptual interlevel relation (R3-S14), not a complexity measure.

### R3-S29. Formalization status
- **Mathlib:** `Mathlib.Computability.MyhillNerode` defines `Language.leftQuotient`, `Language.toDFA`, `Language.accepts_toDFA`, and proves `Language.isRegular_iff_finite_range_leftQuotient`. It formalizes the finite-left-quotient characterization of regularity, not a separate minimal-DFA uniqueness theorem.
- **CSLib frontier:** reports a minimal deterministic automaton / syntactic monoid development; not inspected or checked in this lane.
- **No formalization found** for: finite-state contextual quotient with environment machine, monotonicity under environment refinement, composition/feedback inequalities, interface automata, causal-state minimality, Ashby/Conant–Ashby, Paull–Unger, Kalman partial realization, QMF/QMC, index coding minrank, CA exact coarse-graining, or intrinsic universality. Lane 8’s Lean work would therefore be new formalization, not a translation of an existing Lean library.

### R3-S28. Feedback in interface/component theories
- **Citations:** V. Preoteasa and S. Tripakis, “Towards compositional feedback in non-deterministic and non-input-receptive systems,” arXiv:1510.06379; Chilton et al. (2014) TCS; synchronous relational interface literature.
- **Claims:** interface automata use asynchronous parallel composition with input/output synchronization, not feedback; feedback composition in relational/actor interfaces can have non-unique or nonconstructive behavior even for deterministic systems; feedback is a separate semantic construction.
- **Relevance:** a naive “feedback inequality” for \(C(R\mid E)\) must specify closed-loop semantics, existence/uniqueness of solutions, and causality/delay; prior interface theories show this is not free.

---

## I. Calibration caveat carried from lane 4

- Any Round-3 claim using the Rule 90/Rule 102 matrix-multiplication gap, the \(9t/4\) rate, or the tripod \(8/3\) contact inherits the lane-4 audit: the upper bound \(9/4\) is independently exposited, the matching lower bound and tripod contact are an unverified preprint claim; the calibration pair differ by an output block shift \(S^t\) on grouped parties and the static gap is the matrix multiplication exponent in disguise.
- See `sources/lane4_findings.md` F10–F15, F21–F22 and `sources/lane4_sources.md` S8–S9 for exact quotes and URLs.

---

## J. Source ledger: kept vs rejected/deprioritized

**Kept (core):**
- Moore 1956 — exact classical theorem and strong-connectivity hypothesis.
- Paull & Unger 1959; Pfleeger 1973; Garey–Johnson 1979 — don’t-care cover, non-uniqueness, NP-hardness.
- Valmari & Lehtinen 2008 — partial-transition DFA; uniqueness nuance.
- de Alfaro & Henzinger 2001 — interface automata and environment assumptions; plus later critiques.
- Ashby 1956/1958; Conant & Ashby 1970 — requisite variety and good-regulator theorem with exact limits.
- Shalizi & Crutchfield 2001 — causal states theorems (entropy not state count).
- Beckers & Halpern 2019; Hoel et al. 2013; Bishop & Atmanspacher 2006 — causal abstraction/effective information/contextual emergence.
- Kalman 1963; Ho–Kalman 1966; Tether 1970; Kalman 1971; Willems–Mitter 1971 — minimal realization, restricted-input/Hankel rank, minimal partial realization.
- Francis & Wonham 1976 — internal model principle (robust context-dependent model content).
- CVZ 2017/2023; Cui et al. 2016; Hastings 2016 — tensor restriction and QMF/QMC.
- Bar-Yossef et al. 2006/2011; Effros et al. 2015 — index coding/minrank and network-coding equivalence.
- Israeli & Goldenfeld 2006; Goles et al. 2011; Ollinger 2009; Delorme et al. 2011 — CA coarse-graining/embeddings/universality.
- Merbis & Bakker 2024 — MPO cut baseline.
- Kemeny & Snell 1976; Larsen & Skou 1991 — exact lumpability/probabilistic bisimulation.
- Su & Wonham 2004; Flordal et al. 2007; Cai–Zhang–Wonham 2015 — supervision equivalence/relative observability.
- Mathlib/CSLib formalization pages.

**Rejected/deprioritized:**
- SEO/aggregator summaries of automata minimization; secondary textbook slides used only to corroborate Paull–Unger/De Micheli when the original was unavailable.
- Generic “contextual complexity” management/dialogue/traffic pages: used only as phrase-collision evidence, not as technical prior.
- ML “contextual tensor/ranking” pages: phrase collision only.
- OpenAI calibration material: already audited in lane 4; not re-audited here.
- Quantum “rank of contextuality” (arXiv:2205.10307): a minimum-resource analogy but not \(C(R\mid E)\); not used as technical prior.
- CA boundary-control and quantum CA coarse-graining papers: kept as context for open/boundary CA, not as realizing \(C(R\mid E)\).

## K. Source limitations

- Original Paull–Unger 1959 PDF was not retrieved; the theorem is stated from De Micheli’s chapter and corroborating secondary sources.
- Pfleeger 1973, Ho–Kalman 1966, Kalman 1971, Francis–Wonham 1976, Su–Wonham 2004, Flordal et al. 2007, Cai–Zhang–Wonham 2015, and Bar-Yossef journal version were read via abstracts/snippets, not full text. Exact theorem numbers are marked as reported/unverified where applicable.
- de Alfaro–Henzinger FSE PDF OCR is corrupted; theorem numbers 3 and 5 were confirmed from snippets, Theorem 4 numbering is inferred from sequence.
- Mathlib/CSLib formalization status is based on documentation/search, not a proof-assistant run.
- Absence of a source is not proof of non-existence; searches used OpenAI/Exa web search and targeted source checks, not an exhaustive bibliographic database.
