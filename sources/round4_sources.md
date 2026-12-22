# Lane 9 — Round 4 structured source ledger

Round-4 source and novelty audit for contextual complexity \(C(R\mid E)\). This ledger records exact versions, theorem/definition numbers, hypotheses, URLs, correction status, reading depth and formalization scope. The narrative is `sources/round4_findings.md`; claim rows are `sources/round4_claims.tsv`.

Labels:
- **Read primary** — full text/PDF or targeted primary passages inspected in fetched text.
- **Abstract/metadata** — abstract, snippet or bibliographic record read; theorem numbering not verified.
- **Secondary** — independent exposition, lecture notes or textbook, not primary.
- **Reported** — statement accepted from an inspected source that explicitly cites the original.
- **Formalization scope** — what was found about Lean/Isabelle/Mathlib/CSLib coverage. “None found” is a search result, not a proof of non-existence.

---

## Version and correction-status summary (compact)

| ID | Source | Version/identifier read | Reading depth | Corrections/caveats |
|---|---|---|---|---|
| R4-S1 | Paull & Unger 1959 | IRE Trans. EC-8(3):356–367; DOI 10.1109/TEC.1959.5222697 | Abstract/metadata + restatement in R4-S2 | Original PDF not retrieved; exact original theorem numbers unverified. |
| R4-S2 | Abel & Reineke 2015 (MeMin) | ICCAD 2015, pp. 94–101; DOI 10.1109/ICCAD.2015.7372555; `iccad15.pdf` | Read primary | No erratum found; Theorem 1 restates Paull–Unger. Initial-state convention note. |
| R4-S3 | Pfleeger 1973 | IEEE Trans. Computers C-22(12):1099–1102; DOI 10.1109/T-C.1973.223655 | Abstract/metadata + GJ AL7 | Full text not read; fixed-\(k\ge6\) detail from search/GJ snippet, unverified. |
| R4-S4 | Garey & Johnson 1979 | Computers and Intractability, problem AL7 | Reported/snippet | Standard NP-completeness reference; no theorem number (problem code AL7). |
| R4-S5 | Reusch & Merzenich 1986 | Acta Informatica 22(6):663–678; DOI 10.1007/BF00263650 | Abstract/snippets | Full text not retrieved; claims about multiple minimal-realization definitions are reported, not verified. |
| R4-S6 | Rho et al. 1994 | IEEE TCAD 13(2):167–177 | Abstract/first page | Exact/heuristic algorithms; theorem numbering not inspected. |
| R4-S7 | Valmari & Lehtinen 2008 | arXiv:0802.2826v1; STACS 2008 | Read primary (Round 3) | Lemma 2.3: unique minimal PT-DFA; missing transition = undefined/reject, not don't-care. |
| R4-S8 | Su & Wonham 2004; Flordal et al. 2007; Cai–Zhang–Wonham 2015 | DEDS 14(1):31–53; DEDS 17(4):475–504; IEEE TAC 60(3):659–670 | Abstract/snippets (Round 3) | Control cover NP-complete Cor. 3.1; relative observability Def. 1. |
| R4-S9 | Ghica & Al-Zobaidi 2012 | EPTCS 104:83–98; DOI 10.4204/EPTCS.104.8; arXiv:1212.3878v1 | Read primary PDF | No erratum found. Def. 4 simulation non-transitive; order-dependent reduction (Sec. 7). |
| R4-S10 | Graf, Steffen & Lüttgen 1996 | Formal Aspects of Computing 8:1–28; FAC1996long.pdf | Read primary PDF | No erratum found. Theorems 4.1/4.2 verified; interface specs may be wrong (safe but incomplete). |
| R4-S11 | Bustan & Grumberg 2001 | FMICS 2001, pp. 163–178; FMICS01-modular.pdf | Read primary PDF | No erratum found. Parallel composition, not feedback; Lemma 1 correctness. |
| R4-S12 | de Alfaro & Henzinger 2001 | ESEC/FSE 2001, pp. 109–120; DOI 10.1145/503209.503226; FSE01.pdf | Read primary (OCR poor) + snippets | Theorem 3 preorder, Theorem 5 PTIME-complete confirmed; Theorem 4 numbering inferred. Later critiques R4-S12b. |
| R4-S12b | Chilton et al. 2014; Bujtor–Vogler 2015; Vogler–Lüttgen 2020 | TCS 549; TCS 597:18–39; Acta Inf. (2020) | Abstracts/snippets | Classical alternating-simulation refinement is not unconditionally compositional; error-pruning/input-determinism matter. |
| R4-S13 | Tripakis, Lickly, Henzinger & Lee 2011 | ACM TOPLAS 33(4), Art. 14, pp. 14:1–14:41; DOI 10.1145/1985342.1985345 | Read primary PDF | No erratum found. Defs. 11–12, 14; Thms. 4–7, 15 verified; feedback only for Moore interfaces. |
| R4-S14 | Preoteasa & Tripakis 2016 | arXiv:1510.06379v3 (27 Apr 2016) | Read primary HTML/PDF | No erratum found. Thms. 5–9, 14–15; Isabelle formalization `rcrs.cs.aalto.fi`. Journal version not checked. |
| R4-S15 | Reissig, Weber & Rungger 2017 | IEEE TAC 62(4):1781–1796; DOI 10.1109/TAC.2016.2593947; arXiv:1503.03715v3 | Read primary PDF | v3 corrected Def. VIII.2; Def. III.3, V.2; Props. III.4, V.3; Thms. V.4, V.5, VI.3, VII.2 verified. |
| R4-S16 | Berry 2002 | The Constructive Semantics of Pure Esterel, draft book v3 (16 Dec 2002), Collège de France | Targeted snippets | No full read; constructive vs classical unique-solution distinction from pp. 13, 107. |
| R4-S17 | Moore 1956; Nerode 1958 | Moore, Automata Studies, pp. 129–153; Nerode, Proc. AMS 9(4):541–544 | Read primary/standard (Round 3) | Moore Thms. 4–5; strong connectivity hypothesis; Nerode Lemma 2. |
| R4-S18 | Kalman 1963 | J. SIAM Control Ser. A 1(2):152–192; DOI 10.1137/0301010 | Read primary (Round 3) | Thms. 5, 7, 8; no “Hankel” in text. |
| R4-S19 | Kalman CIME lectures | Lectures on Controllability and Observability, CIME 1968; NTRS 19700032148 | Read primary excerpt | Theorem D + Corollaries 1–2 verified; partial-realization chapter not fully inspected. |
| R4-S20 | Ho & Kalman 1966; Tether 1970; Kalman 1971 | Ho–Kalman Regelungstechnik 14(12):545–548; Tether IEEE TAC AC-15(4):427–436; Kalman 1971 NTRS 19710063493 | Tether read primary; others metadata/reported | Tether Props. 2–4, Defs. 6–7, Thm 1 verified; Kalman 1971 Main Thm 9.7 Round-3 reported, not re-verified. |
| R4-S21 | Håstad 1990 | J. Algorithms 11(4):644–654; DOI 10.1016/0196-6774(90)90014-6 | Read primary PDF | Theorem 1; Lemmas 2–5; NP-complete finite fields, NP-hard rationals. |
| R4-S22 | Peeters 1996 | Combinatorica 16(3):417–431 | Reported only | Cited in R4-S23/S24: minrank \(\le3\) NP-hard every field; GF(2) rank-3 matrix completion NP-hard. Not read directly. |
| R4-S23 | Ganian, Kanj, Ordyniak & Szeider 2018 | ICML 2018, PMLR 80 | Read primary PDF | p-RMC/RMC, p-DRMC/DRMC; FPT/XP table (Thms. 2, 6; Cors. 3, 4, 7); hardness cited to Peeters. |
| R4-S24 | Chawin & Haviv 2023 | STACS 2023, LIPIcs 254, Art. 20, pp. 20:1–20:14; DOI 10.4230/LIPIcs.STACS.2023.20 | Read primary PDF | Defs. 3, 5, 6; Props. 7, 10; Thms. 1–2; minrank constant-factor inapproximability. |
| R4-S25 | Bar-Yossef et al. 2011; Effros et al. 2015 | IEEE TIT 57(3):1479–1494; IEEE TIT 61(5):2478–2487 | Round 3 reported | minrank = linear index-code length; network/index coding equivalence. |
| R4-S26 | CVZ 2017/2023; Cui et al. 2016; Hastings 2016 | arXiv:1709.07851v3; JMP 57, 062206; CMP 2016 | Round 3 audit | Restriction/asymptotic rank; QMF/QMC cut bounds not exact. |
| R4-S27 | Dür–Vidal–Cirac 2000; CSLib WState | PRA 62, 062314; arXiv:quant-ph/0005115; CSLib WState docs | Abstract + CSLib page | W-state tensor rank 3 vs flattening rank 2; CSLib proves rank 3/border rank 2 in Lean. |
| R4-S28 | Rosebrugh, Sabadini & Walters | “Minimal realization in bicategories of automata,” MSCS | Abstract | Minimal realization in monoidal bicategories with feedback; extends classical results; not contextual cost. |
| R4-S29 | Streaming memory notes; sliding-window caveat | Columbia CSTheory2025 StreamingCC1-Draft; arXiv:1702.04376 | Lecture notes/abstract | Standard Myhill–Nerode/pigeonhole bound; sliding windows differ. |
| R4-S30 | Dey, Balachandran & Chatterjee 2021 | Automatica 131 (2021) 109758 | Abstract | NP-complete for observability index \(\le k>2\); poly for \(k=2\); theorem numbers not extracted. |
| R4-S31 | Cheng, Zhang, Al & Xia 2024/2025 | arXiv:2408.09938v1; IEEE TCNS 12(2) (2025) | Abstract | NP-hard; hard to approximate within \((1-o(1))\log n\); theorem numbers not extracted. |
| R4-S32 | Zhang, Fernando & Darouach 2023/2025 | arXiv:2307.08923v3; IEEE TAC DOI 10.1109/TAC.2024.3462558 | Abstract | NP-hard functional observability/SFO sensor placement; supermodular greedy. |
| R4-S33 | Rissanen 1978; Grünwald MDL tutorial | Automatica 14(5):465–471; DOI 10.1016/0005-1098(78)90005-5; Grünwald tutorial | Metadata/snippets | Two-part MDL \(L(M)+L(D\mid M)\); state count ≠ description length. |
| R4-S34 | Formalization scope | Mathlib MyhillNerode; CSLib minimal DFA; CSLib WState; Preoteasa Isabelle | Documentation | No prior Lean formalization found for contextual quotient/environment interface, FRR, Paull–Unger, Kalman partial realization. |

---

## A. Partial-observation / don't-care Mealy automata and closed covers

### R4-S1. Paull & Unger (1959)
- **Citation:** M. C. Paull and S. H. Unger, “Minimizing the number of states in incompletely specified sequential switching functions,” *IRE Trans. Electronic Computers* EC-8(3):356–367, Sept. 1959. DOI 10.1109/TEC.1959.5222697.
- **Read:** original PDF not retrieved; the theorem is restated as Theorem 1 in Abel–Reineke (R4-S2) and corroborated by De Micheli/secondary sources and search snippets.
- **Statement (as restated in R4-S2, Theorem 1):** For an incompletely specified Mealy machine \(M=(I,O,Q,q_r,\delta,\lambda)\), a compatibility class \(C\subseteq Q\) is a set of pairwise compatible states; \(Succ(C,a)=\{\delta(q,a):q\in C,\delta(q,a)\neq\varphi\}\); a set \(S=\{C_1,\ldots,C_n\}\) of compatibility classes is closed if for every \(C_j\) and input \(a\) there is \(C_k\) with \(Succ(C_j,a)\subseteq C_k\), and covers if every state is in some \(C_j\). A closed set of minimum cardinality yields a covering machine with the minimum number of states. The classes may overlap; \(S\) need not be a partition.
- **Hypotheses:** finite incomplete deterministic Mealy machine; unspecified outputs/next states are don't-care; covering semantics by output subsumption on applicable input sequences.
- **Corrections/status:** no erratum found; original theorem numbering unverified.
- **Formalization scope:** none found.

### R4-S2. Abel & Reineke (2015) — MeMin
- **Citation:** A. Abel and J. Reineke, “MeMin: SAT-based exact minimization of incompletely specified Mealy machines,” ICCAD 2015, pp. 94–101. DOI 10.1109/ICCAD.2015.7372555. URL: https://embedded.cs.uni-saarland.de/publications/iccad15.pdf
- **Read:** primary PDF.
- **Definitions/theorems:** Definition 1 (Mealy machine with \(\delta:(Q,I)\to Q\cup\{\varphi\}\), \(\lambda:(Q,I)\to O\cup\{\epsilon\}\), initial state \(q_r\in Q\cup\{\bot\}\)); cover \(M'\) subsumes \(M\)'s specified outputs on all applicable input sequences; Theorem 1 (from Paull–Unger): minimum closed set of compatibility classes gives minimal covering machine; classes may overlap; no canonical minimal machine; Problem statement: minimize number of states of a covering machine.
- **Key notes:** (i) initial-state conventions in prior literature have been inconsistent (designated initial vs any state initial), which can affect minimization when states are unreachable from the initial state; (ii) minimising completely specified Mealy machines is efficient, incompletely specified is NP-complete (citing Pfleeger [5]); (iii) the standard approach enumerates compatibles and solves a covering problem (Paull–Unger; Grasselli–Luccio); MeMin instead gives a SAT-based exact method with a partial-solution lower bound; benchmark-tested.
- **Hypotheses:** finite incomplete deterministic Mealy machine; don't-care semantics; cover may coincide with unspecified entries.
- **Corrections/status:** no erratum found.
- **Formalization scope:** none found.

### R4-S3. Pfleeger (1973)
- **Citation:** C. P. Pfleeger, “State reduction in incompletely specified finite-state machines,” *IEEE Trans. Computers* C-22(12):1099–1102, Dec. 1973. DOI 10.1109/T-C.1973.223655.
- **Read:** abstract/metadata + Garey–Johnson AL7. Full PDF not read.
- **Statement (reported):** deciding whether an incompletely specified deterministic finite-state machine can be reduced to \(k\) states is NP-complete; reduction from graph 3-colorability; search/GJ snippet reports the result holds even for fixed \(k\ge 6\) (not independently full-text verified).
- **Relevance:** exact reduction of ISFSMs is NP-complete; fully specified DFA/Mealy minimization is polynomial.
- **Formalization scope:** none found.

### R4-S4. Garey & Johnson (1979), AL7
- **Citation:** M. R. Garey and D. S. Johnson, *Computers and Intractability: A Guide to the Theory of NP-Completeness* (W. H. Freeman, 1979), problem AL7 “Reduction of incompletely specified automata.”
- **URL:** http://yalma.fime.uanl.mx/~roger/ftp/DeadOptSociety/papers_Metaheuristics/books/1979%20NP%20Completeness%20Garey-Johnson.pdf (Round 3 copy).
- **Read:** reported/snippet (Round 3 and source_check).
- **Relevance:** standard NP-completeness entry.

### R4-S5. Reusch & Merzenich (1986)
- **Citation:** B. Reusch and W. Merzenich, “Minimal coverings for incompletely specified sequential machines,” *Acta Informatica* 22(6):663–678 (1986). DOI 10.1007/BF00263650.
- **Read:** abstract/snippets only; full text not retrievable.
- **Reported content:** the literature treats minimal realization for incompletely specified machines in different ways; solutions depend on the precise definition of “minimal realization” (e.g., behavior as a partial input-output function vs a covering realization); finding a minimal covering is NP-complete.
- **Relevance:** directly warns that “minimum closed cover” is one objective among several and that the objective must be declared.
- **Corrections/status:** no erratum found.

### R4-S6. Rho, Hachtel, Somenzi & Jacoby (1994)
- **Citation:** J.-K. Rho, G. D. Hachtel, F. Somenzi and R. M. Jacoby, “Exact and heuristic algorithms for the minimization of incompletely specified state machines,” *IEEE Trans. Computer-Aided Design* 13(2):167–177, Feb. 1994. URL: https://web.cecs.pdx.edu/~mperkows/CLASS_573/Asynchr_Febr_2007/00259940.pdf
- **Read:** abstract/first page.
- **Content:** exact and heuristic state-minimization algorithms; benchmark comparisons; exact minimization feasible for a large class of practical examples.
- **Relevance:** practical exact methods exist despite NP-completeness; no worst-case polynomial algorithm.

### R4-S7. Valmari & Lehtinen (2008)
- **Citation:** A. Valmari and P. Lehtinen, “Efficient minimization of DFAs with partial transition functions,” STACS 2008, pp. 645–656; arXiv:0802.2826v1.
- **Read:** primary PDF (Round 3).
- **Content:** PT-DFA missing transition means undefined/reject; Lemma 2.3 says minimal PT-DFA unique up to isomorphism (except empty-language case); \(O(m\log n)\) algorithm (Theorem 4.1).
- **Relevance:** distinguishes partial transition from don't-care cover; does not support arbitrary environment-trace restriction.

### R4-S8. Supervisor reduction / relative observability
- **Citations:** R. Su and W. M. Wonham, *DEDS* 14(1):31–53 (2004); H. Flordal et al., *DEDS* 17(4):475–504 (2007); K. Cai, R. Zhang, W. M. Wonham, *IEEE TAC* 60(3):659–670 (2015).
- **Read:** abstract/snippets (Round 3).
- **Content:** control covers (compatible state groups) for partial-observation supervisor reduction; Theorem 3.1 NP-complete, Corollary 3.1 minimum-state supervisor NP-hard; supervision equivalence compositional; relative observability defined relative to ambient language \(C\) (Def. 1).
- **Relevance:** another established cover/relative-context minimization family; distinct from total-congruence quotient.

---

## B. Contextual/relative equivalence and environment-relative minimization

### R4-S9. Ghica & Al-Zobaidi (2012) — coherent minimization
- **Citation:** D. R. Ghica and Z. Al-Zobaidi, “Coherent minimisation: Towards efficient tamper-proof compilation,” *EPTCS* 104 (ICE 2012), pp. 83–98. DOI 10.4204/EPTCS.104.8; arXiv:1212.3878v1. URL: https://arxiv.org/abs/1212.3878
- **Read:** primary PDF.
- **Definitions:** Def. 1 transducer (finite states, rounds \(V\subseteq A\), trace set); Def. 2 intersection; Def. 3 coherent equivalence under protocol \(P\): \(T\equiv_P^A T'\) iff \(T\cap P\equiv_A T'\cap P\); Def. 4 coherent state simulation; Def. 5 coherent state equivalence; Def. 6 quotienting.
- **Theorems:** Theorem 1 Soundness: if \(s'\approx_P^T s''\) then \(T\equiv_P^A T/(s',s'')\); Theorem 2 soundness of composition; Theorem 3 Compositionality: if \(T\equiv_P^{A+B}T'\) then \(T;T''\equiv_{P;P'}^{A+C}T';T''\).
- **Hypotheses/caveats:** finite traces; protocol restricts environment interactions; trivial protocol = all interactions recovers conventional bisimulation; empty protocol makes all states equivalent; the simulation relation of Def. 4 is “in general not transitive” (authors, Sec. 7), so the reduction order can change the result; no claim of a canonical minimum; symbolic extension discussed informally.
- **Relevance:** direct prior for environment-restricted equivalence and compositionality; shows quotient-of-\(R\) canonicality can fail under restricted interaction.
- **Formalization scope:** none found.

### R4-S10. Graf, Steffen & Lüttgen (1996) — interface specifications
- **Citation:** S. Graf, B. Steffen and G. Lüttgen, “Compositional minimisation of finite state systems using interface specifications,” *Formal Aspects of Computing* 8:1–28 (1996). URL: https://www.swt-bamberg.de/luettgen/publications/pdf/FAC1996long.pdf
- **Read:** primary PDF.
- **Definitions/results:** extended transition systems with undefinedness predicate; semantic equivalence \(\simeq_d\) (Def. 2.9); specification preorder \(\sqsubseteq\) (Def. 2.10); Proposition 2.11 (\(\simeq_d\) refines both); Proposition 2.12 (compositionality of parallel composition and hiding); Lemma 2.13 (preorder implies language inclusion; equivalence implies language equality); interface specifications (Def. 2.14) are totally defined processes without \(\tau\)-transitions whose language is a superset of the exact interface behavior; Theorem 3.5 (language labeling); RM-Method: Theorem 4.1 correctness (always produces processes smaller in preorder, independent of spec correctness), Theorem 4.2 completeness (if all interface specs are correct, intermediate processes are \(\simeq_d\)-equivalent to the global system), Corollary 4.3 total definedness; final transition system minimized.
- **Hypotheses/caveats:** interface specs can be wrong (safe but may prevent verification); correctness/completeness statements are for finite-state CCS-like systems; not a minimum-state cost with interface/table accounting.
- **Relevance:** context-constrained minimal global behavior is prior art; the environment context is a loose trace superset.
- **Formalization scope:** none found.

### R4-S11. Bustan & Grumberg (2001) — modular minimization
- **Citation:** D. Bustan and O. Grumberg, “Modular minimization of deterministic finite-state machines,” FMICS 2001, pp. 163–178. URL: https://orna.cswp.cs.technion.ac.il/wp-content/uploads/sites/72/2022/12/FMICS01-modular.pdf
- **Read:** primary PDF.
- **Content:** deterministic Moore FSMs; composition only if outputs disjoint; bisimulation/language equivalence coincide on deterministic systems; Def. 3.4 quotient FSM; Prop. 3.1 quotient minimized; Lemma 1: modular algorithm produces \(M_d\) bisimulation-equivalent to \(M\) w.r.t. \(O_2\cup O_3\) (correctness); component reduction relative to the outputs of its environment; final \(M_d\) minimized.
- **Caveats:** parallel composition with output/input connection, not feedback; no arbitrary allowed-interaction remapping or table cost.
- **Relevance:** minimization of a component relative to its environment is prior art.
- **Formalization scope:** none found.

### R4-S12. Interface automata and later critiques
- **Citations:** L. de Alfaro and T. A. Henzinger, “Interface automata,” ESEC/FSE 2001, pp. 109–120, DOI 10.1145/503209.503226, URL https://luca.dealfaro.com/papers/01/FSE01.pdf; C. Chilton, B. Jönsson, M. Z. Kwiatkowska, *TCS* 549 (2014), DOI 10.1016/j.tcs.2014.07.018; F. Bujtor and W. Vogler, “Error-pruning in interface automata,” *TCS* 597:18–39 (2015), DOI 10.1016/j.tcs.2015.06.047; W. Vogler and G. Lüttgen, *Acta Informatica* (2020), DOI 10.1007/s00236-020-00369-4.
- **Read:** de Alfaro–Henzinger FSE PDF (OCR corrupted) + snippets; later items abstracts/snippets.
- **Content:** interface automata have input/output/internal actions, not necessarily input-enabled; illegal inputs encode environment assumptions; composition is optimistic parallel composition with pruning of states from which the environment cannot avoid an illegal state; refinement is alternating simulation, a preorder (Theorem 3), checking is PTIME-complete (Theorem 5); compositional refinement requires a side condition on shared/input alphabets (Theorem 4 numbering inferred; later “Interface-Based Design” snippet gives \(\operatorname{shared}(F',G)\subseteq\operatorname{shared}(F,G)\) and \((A_I^{F'}\setminus A_I^F)\cap A_O^G=\varnothing\)).
- **Later corrections:** Chilton et al. (2014) and Vogler–Lüttgen (2020) report classical alternating-simulation refinement is not compositional for all interface automata / too strong without input determinism; Bujtor–Vogler (2015) study error-pruning and the coarsest precongruences; differences in error semantics. No minimum-state contextual realization theorem.
- **Relevance:** interface environment assumptions and refinement preorders are prior art; feedback is not the interface-automata composition operator.

### R4-S13. Tripakis, Lickly, Henzinger & Lee (2011)
- **Citation:** S. Tripakis, B. Lickly, T. A. Henzinger and E. A. Lee, “A theory of synchronous relational interfaces,” *ACM TOPLAS* 33(4), Article 14, pp. 14:1–14:41 (July 2011). DOI 10.1145/1985342.1985345. URL: https://www.khoury.northeastern.edu/~stavros/papers/acm-toplas.pdf
- **Read:** primary PDF.
- **Definitions/results:** interfaces = \((X,Y,f)\) with contracts over synchronous rounds; Definition 11 Moore w.r.t. input \(x\): contract does not depend on current value of \(x\) (may depend on past values via state); Definition 12 feedback \(\kappa=(y,x)\) valid only if \(I\) Moore w.r.t. \(x\), \(\kappa(I)=(X\setminus\{x\},Y\cup\{x\},f_\kappa)\), \(f_\kappa(s)=f(s)\land(x=y)\); Theorem 4 commutativity of feedback; Theorem 5 commutativity of connection/feedback; Theorem 6 preservation of Mooreness; Theorem 7 feedback preserves well-formedness; Example 9 feedback does not preserve well-formability; Section 7 hiding requires independence; Definition 14 environments and pluggability (one side must be Moore; closed-loop well-formed); Theorem 15 refinement essentially equivalent to substitutability.
- **Hypotheses/caveats:** synchronous rounds; stateful contracts; finite-state algorithms; feedback only Moore; causal diagrams require every dependency cycle to pass through a Moore input.
- **Relevance:** well-defined feedback and substitutability prior art; no minimal state-count theorem or interface-table accounting.
- **Formalization scope:** none found in Lean; later Preoteasa–Tripakis use Isabelle for related feedback theory (R4-S14).

---

## C. Compositional feedback and well-definedness

### R4-S14. Preoteasa & Tripakis (2016)
- **Citation:** V. Preoteasa and S. Tripakis, “Towards compositional feedback in non-deterministic and non-input-receptive systems,” arXiv:1510.06379v3 (27 Apr 2016). URL: https://arxiv.org/abs/1510.06379
- **Read:** primary HTML/PDF.
- **Content:** relations with fail (\(\bullet\)) and unknown (\(\bot\)); Definition 2 instantaneous feedback \(\mathsf{InstFeedback}.R\) via tree/fixed-point iteration; Definition 4 cross product; Theorems: 5 (for total monotonic functions on a flat CPO, instantaneous feedback equals least fixpoint \(u=\mu(f.x), y=g.x.u\)), 6 (instantaneous feedback preserves refinement), 7 (serial composition = feedback of cross product under totality/\(\neg R'.\bot.\bullet\)), 8 (associativity of instantaneous feedback under `mono`, `mono_fail`, `indep1`, `indep2`), 9 (wp of feedback equals feedback of wp), 11–13 (iteration operators preserve refinement/closed forms), 14 (AddDelay and DelayFeedback preserve refinement), 15 (unit-delay feedback agrees with symbolic-transition-system property-transformer semantics).
- **Hypotheses/caveats:** non-deterministic and non-input-receptive; instantaneous feedback for stateless systems uses fixpoint over unknown; stateful feedback uses unit delay; associativity is conditional; compatibility/well-definedness can fail (examples produce `Fail`).
- **Formalization scope:** all results formalized in Isabelle (paper states code at http://rcrs.cs.aalto.fi).
- **Relevance:** strongest prior for compositional feedback with refinement; does not address minimum-state contextual cost.

### R4-S15. Reissig, Weber & Rungger (2017)
- **Citation:** G. Reissig, A. Weber and M. Rungger, “Feedback refinement relations for the synthesis of symbolic controllers,” *IEEE Trans. Automatic Control* 62(4):1781–1796 (2017), DOI 10.1109/TAC.2016.2593947; arXiv:1503.03715v3 (2 Jan 2017).
- **Read:** primary PDF.
- **Definitions/theorems:** systems with internal variables; Definition III.3 feedback composability: \(S_2\) Moore, \(Y_2\subseteq U_1\), \(Y_1\subseteq U_2\), condition (Z) (if \(F_2(x_2,v_2)=\emptyset\) then \(F_1(x_1,v_1)=\emptyset\)); Proposition III.4 closed loop is autonomous Moore and solutions correspond; Definition V.1 behavior (finite and infinite signals with non-continuability); Definition V.2 feedback refinement relation: strict \(Q\subseteq X_1\times X_2\), \(U_{S_2}(x_2)\subseteq U_{S_1}(x_1)\) and \(u\in U_{S_2}(x_2)\Rightarrow Q(F_1(x_1,u))\subseteq F_2(x_2,u)\); Proposition V.3 reflexive/transitive; Theorem V.4 behavioral inclusion and controller composability; Theorem V.5 necessity of FRR for all controllers; Theorem VI.3 controller refinement; Theorem VII.2 canonical abstraction under condition (C).
- **Hypotheses/caveats:** set-valued dynamics; Moore second component + condition (Z) for feedback; \(U_2\subseteq U_1\); condition (C) for canonicity; no state-count minimization or interface table accounting.
- **Relevance:** well-defined compositional feedback and necessary/sufficient refinement relation; direct prior for any “feedback invariance” theorem.
- **Formalization scope:** none found.

### R4-S16. Berry (2002) — constructive semantics
- **Citation:** G. Berry, *The Constructive Semantics of Pure Esterel*, draft book version 3 (16 Dec 2002), Collège de France. URL: https://www.college-de-france.fr/media/gerard-berry/UPL1145408506344059076_Berry_EsterelConstructiveBook.pdf
- **Read:** targeted snippets (pp. 13, 107) from search; not full read.
- **Reported content:** instantaneous feedback can have no solution (non-reactive), multiple solutions (nondeterministic), or a unique classical solution that is not constructively discoverable; constructive semantics accepts a reaction when signal information propagation determines all signals, giving deterministic unique reactions; some feedbacks with unique classical solutions are rejected.
- **Relevance:** shows “unique fixed point” is weaker than “well-defined constructive feedback”; supports Round-4 need for explicit feedback semantics.
- **Formalization scope:** none found in Lean; constructive semantics is the basis of Esterel compilers.

---

## D. Finite-horizon response realization / minimal partial realization

### R4-S17. Moore (1956) and Nerode (1958)
- **Citations:** E. F. Moore, “Gedanken-experiments on sequential machines,” in *Automata Studies*, Princeton UP, 1956, pp. 129–153; DOI 10.2307/2964500. URL: https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf. A. Nerode, “Linear automaton transformations,” *Proc. AMS* 9(4):541–544 (1958), DOI 10.1090/S0002-9939-1958-0135681-9.
- **Read:** Moore primary (Round 3); Nerode standard/metadata.
- **Content:** Moore Theorems 4–5 (unique reduced form for strongly connected machines; reduced iff pairwise distinguishable); Nerode Lemma 2 (residual classes / minimality); modern Myhill–Nerode packaging later.
- **Relevance:** classical response-equality collapse for fully specified deterministic behavior; finite-horizon \(k\)-equivalence is the bounded-depth version of this partition refinement (standard).
- **Formalization scope:** Mathlib `Computability.MyhillNerode` formalizes left quotients/regularity characterization; not full contextual quotient.

### R4-S18. Kalman (1963)
- **Citation:** R. E. Kalman, “Mathematical description of linear dynamical systems,” *J. SIAM Control Ser. A* 1(2):152–192 (1963), DOI 10.1137/0301010. URL: https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JSIAM-1963.pdf
- **Read:** primary (Round 3).
- **Content:** Theorems 7–8: irreducible realization iff completely controllable and completely observable; impulse response identifies the controllable/observable part, smallest dimension, unique up to algebraic equivalence. Does not use “Hankel.”
- **Relevance:** linear response-equality collapse and minimality.

### R4-S19. Kalman CIME lectures (NTRS 19700032148)
- **Citation:** R. E. Kalman, *Lectures on Controllability and Observability*, CIME Seminar, Bologna, July 1968; NTRS 19700032148. URL: https://ntrs.nasa.gov/api/citations/19700032148/downloads/19700032148.pdf
- **Read:** primary excerpt (first ~100 pages extracted).
- **Content verified:** Theorem D (uniqueness of minimal realization): for an impulse-response matrix \(W\), there is a realization that realizes \(W\), has minimal dimension, is completely controllable and completely observable, and is uniquely determined modulo basis by (a)+(b) or (a)+(c); Corollaries 1–2 extend to constant systems/transfer matrices; proof history attribution to Kalman 1963 [Theorems 7 and 8], Ho–Kalman 1966; table of contents includes “Theory of partial realizations” (Chapter 9).
- **Caveat:** this is not the 1971 “On minimal partial realizations” chapter; partial-realization theorem numbering/n0 in this document was not extracted by search for “9.7”/“minimal partial” (likely OCR/layout issue). Use R4-S20 for Tether’s verified partial-realization theorem.

### R4-S20. Ho & Kalman (1966), Tether (1970), Kalman (1971)
- **Citations:** B. L. Ho and R. E. Kalman, “Effective construction of linear state-variable models from input/output functions,” *Regelungstechnik* 14(12):545–548 (1966), DOI 10.1524/auto.1966.14.112.545; A. J. Tether, “Construction of minimal linear state-variable models from finite input-output data,” *IEEE TAC* AC-15(4):427–436 (1970), URL https://people.duke.edu/~hpgavin/SystemID/References/Tether-IEEE-TAC-1970.pdf; R. E. Kalman, “On minimal partial realizations of a linear input/output map,” in *Aspects of Network and System Theory* (1971), pp. 385–407, NTRS 19710063493, URL https://ntrs.nasa.gov/citations/19710063493.
- **Read:** Tether primary PDF; Ho–Kalman metadata/snippets; Kalman 1971 Round-3 reported.
- **Tether verified:** Definition 3 equivalent iff same Markov parameters; Definition 4 generalized Hankel matrix; Proposition 2 existence iff \(\rho H_{N',N}=\rho H_{N'+i,N+j}=n_0\) for all \(i,j\ge0\); Proposition 3 minimal dimension \(n_0=\rho H_{N',N}\); Proposition 4 two minimal systems equivalent iff \(F_1=TF_2T^{-1}, G_1=TG_2, H_1=H_2T^{-1}\); Definitions 6–7 partial realization/minimal partial realization; Lemma 1 existence of partial realization; Lemma 2–4; **Theorem 1**: \(n(N_0)\) is minimal dimension; \(N(N_0),N'(N_0)\) smallest integers for realizability criterion simultaneously for all minimal extensions; minimal extension of order \(P(N_0)=N(N_0)+N'(N_0)\) exists but is in general not unique; every extension fixed up to \(P(N_0)\) is uniquely determined thereafter. Uniqueness/realizability criterion in Sec. X: exist positive \(N',N\) with \(N'+N=N_0\) and \(\rho H_{N',N}=\rho H_{N'+1,N}=\rho H_{N',N+1}\).
- **Kalman 1971 reported:** Main Theorem 9.7: every minimal realization of finite partial sequence \(A_r\) has dimension \(n_0(A_r)\); unique if \(r\ge\lambda'(A_r)+\lambda''(A_r)\), otherwise multiple minimal realizations correspond to admissible extensions (Round 3; also search snippet from NTRS/lecture version, not full-text re-verified here).
- **Caveat:** secondary summaries often give “rank of a single Hankel block” and miss the incomplete-array \(n_0\)/uniqueness condition.

---

## E. Constrained tensor rank, minrank and matrix completion

### R4-S21. Håstad (1990)
- **Citation:** J. Håstad, “Tensor rank is NP-complete,” *Journal of Algorithms* 11(4):644–654 (Dec. 1990), DOI 10.1016/0196-6774(90)90014-6. URL: https://www.cs.cornell.edu/courses/cs6241/2019sp/readings/Hastad-1990-rank.pdf
- **Read:** primary PDF.
- **Content:** Theorem 1: computing the rank of a three-dimensional tensor over any finite field is NP-complete; over the rationals NP-hard; proof reduces 3SAT to tensor rank (Lemmas 2–5). Tensor rank = minimal number of rank-one tensors summing to T; rank of a 3-tensor is connected to bilinear-complexity/number of multiplications.
- **Relevance:** if a constrained contextual-rank class can encode arbitrary 3-tensors (e.g., identity environment/observation), exact minimization is NP-hard; no simple rank formula can be general unless P=NP.

### R4-S22. Peeters (1996)
- **Citation:** R. Peeters, “Orthogonal representations over finite fields and the chromatic number of graphs,” *Combinatorica* 16(3):417–431 (1996).
- **Read:** reported only (Ganian et al. 2018 Sec. 1; Chawin–Haviv 2023 Secs. 1–2).
- **Reported content:** low-rank matrix completion is NP-hard even over GF(2) with target rank 3; minrank \(\le3\) is NP-hard over every field; equivalent to orthogonal bi-representations / graph orthogonality dimension (Chawin–Haviv Proposition 7 and surrounding text).
- **Relevance:** block/sparse constrained contextual rank subsumes matrix completion/minrank hardness.

### R4-S23. Ganian, Kanj, Ordyniak & Szeider (2018)
- **Citation:** R. Ganian, I. Kanj, S. Ordyniak and S. Szeider, “Parameterized algorithms for the matrix completion problem,” ICML 2018, PMLR 80. URL: https://proceedings.mlr.press/v80/ganian18a/ganian18a.pdf
- **Read:** primary PDF.
- **Content:** Bounded Rank Matrix Completion \(p\)-RMC over GF(p) and RMC over an input domain; minimize rank / distinct rows of a partial matrix. Known NP-hard even GF(2) rank 3 (Peeters 1996) and 2-RMC NP-hard even t=3; 2-DRMC NP-hard (Thm 14). Parameterizations row/col/comb; Table 1: p-RMC FPT in row/col (Thm 2, Cor 3), randomized FPT in comb (Thm 6); RMC XP in row/col (Cor 4), randomized XP in comb (Cor 7); DRMC FPT row (Thm 12), paraNP col/comb (Thm 13). Algorithms via signatures and quadratic systems over fields.
- **Relevance:** worst-case rank-minimization under partial data is hard, but bounded-domain instances with few missing-entry-covering rows/columns are FPT; a constrained contextual rank problem cannot expect a general formula, but structural parameters can help.

### R4-S24. Chawin & Haviv (2023)
- **Citation:** D. Chawin and I. Haviv, “Improved NP-hardness of approximation for orthogonality dimension and minrank,” STACS 2023, LIPIcs 254, Article 20, pp. 20:1–20:14. DOI 10.4230/LIPIcs.STACS.2023.20. URL: https://drops.dagstuhl.de/storage/00lipics/lipics-vol254-stacs2023/LIPIcs.STACS.2023.20/LIPIcs.STACS.2023.20.pdf
- **Read:** primary PDF.
- **Definitions/results:** Definition 3 orthogonality dimension \(\xi_F(G)\); Definition 5 minrank \(\mathrm{minrk}_F(G)=\min\{\mathrm{rank}_F(M): M_{ii}\ne0, M_{ij}=0 \text{ for } (i,j)\notin E\}\); Definition 6 orthogonal bi-representations; Proposition 7 (Peeters): minrank = minimum dimension of orthogonal bi-representation; Proposition 10 (Bar-Yossef et al.): minimum length of linear index code = minrank; Theorem 1 reals gap \(k\) vs \(2^{(1-o(1))k/2}\); Theorem 2 finite fields: both orthogonality dimension and minrank NP-hard to approximate within any constant factor; Peeters NP-hard \(\mathrm{minrk}\le3\); \(\mathrm{minrk}\le2\) for undirected graphs iff complement bipartite (poly).
- **Relevance:** constrained rank/minrank minimization is not only NP-hard but inapproximable within constant factors in general; exact claims need restrictions.

### R4-S25. Index coding and network coding
- **Citations:** Z. Bar-Yossef, Y. Birk, T. S. Jayram and T. Kol, “Index coding with side information,” *IEEE TIT* 57(3):1479–1494 (2011), DOI 10.1109/TIT.2010.2103753 (FOCS 2006); M. Effros, S. El Rouayheb and M. Langberg, “An equivalence between network coding and index coding,” *IEEE TIT* 61(5):2478–2487 (2015), DOI 10.1109/TIT.2015.2414926.
- **Read:** Round 3 reported.
- **Content:** linear index-code optimum equals minrank; network coding with side information has min-cut not sufficient; network/index coding equivalence.
- **Relevance:** established context-dependent minimum-rank with side information; hardness and cut-insufficiency precedent.

### R4-S26. Tensor restriction and QMF/QMC
- **Citations:** M. Christandl, P. Vrana and J. Zuiddam, arXiv:1709.07851v3 / *JAMS* 36(1):31–79 (2023), DOI 10.1090/jams/996; S. Cui et al., *J. Math. Phys.* 57, 062206 (2016), arXiv:1508.04644v3; M. B. Hastings, *Comm. Math. Phys.* (2016), arXiv:1603.03717v1.
- **Read:** Round 3/lane-4 audit.
- **Content:** restriction \(f\ge g\) and asymptotic restriction preorder; spectral points monotone; QMF \(\le\) QMC, equality not general, ratio tends to 1 with large edge dimensions.
- **Relevance:** tense/network cut bounds cannot be assumed exact; tensor preimage/rank objective is harder than flattening rank.

### R4-S27. W-state and tensor rank vs flattening
- **Citations:** W. Dür, G. Vidal and J. I. Cirac, “Three qubits can be entangled in two inequivalent ways,” *Phys. Rev. A* 62, 062314 (2000), arXiv:quant-ph/0005115; CSLib WState documentation, https://www.cslib.io/cslib-frontier/CslibFrontier/Foundations/LinearAlgebra/Tensor/WState.html
- **Read:** Dür–Vidal–Cirac abstract/context; CSLib page read.
- **Content:** W state \(\sum e_i\otimes e_j\otimes e_k\) over three distinct positions; GHZ and W are SLOCC-inequivalent; W tensor rank 3 while every one-vs-two flattening rank 2; border rank 2. CSLib formalizes `Rank 3 (wState K)` and `GeometricBorderRankLE 2` for every field K, citing Bürgisser–Clausen–Shokrollahi §15.4.
- **Relevance:** minimal strict example for constrained tensor rank > flattening rank; also a formalized example available in CSLib.

### R4-S28. Bicategories of automata (nearby categorical minimal realization)
- **Citation:** R. Rosebrugh, N. Sabadini and R. F. C. Walters, “Minimal realization in bicategories of automata,” *Mathematical Structures in Computer Science* (abstract read; issue metadata not verified). URL: https://www.cambridge.org/core/journals/mathematical-structures-in-computer-science/article/abs/minimal-realization-in-bicategories-of-automata/F9A3DE8632CE27AE4E09E72E59C1E888
- **Read:** abstract.
- **Content:** studies reachability, minimization and minimal realization in monoidal bicategories with feedback; automata as 1-cells; defines behaviour categories and proves minimal realization theorems extending classical results; serial composition via (co)lax (co)monads.
- **Relevance:** general categorical extension of minimal realization; not an environment-indexed contextual cost. Supports the view that “same behavior ⇒ minimal realization” is a general classical phenomenon.

---

## F. Operational baselines and interface accounting

### R4-S29. Streaming memory
- **Sources:** Columbia CS Theory 2025 streaming notes, https://www.cs.columbia.edu/~toni/Courses/CSTheory2025/Notes/StreamingCC1-Draft.pdf (lecture notes); “Automata theory on sliding windows,” arXiv:1702.04376 (caveat).
- **Read:** lecture notes/snippets.
- **Content:** deterministic one-pass streaming recognition of a regular language requires memory configurations separating all Myhill–Nerode classes; minimal DFA with \(k\) states gives upper \(\lceil\log_2 k\rceil\) bits and lower bound by distinguishable residual configurations (standard). Sliding-window recognition can require larger/length-dependent memory; not the same baseline.
- **Relevance:** streaming memory lower bound is classical Myhill–Nerode/pigeonhole; no new contextual invariant needed for the baseline.

### R4-S30. Dey, Balachandran & Chatterjee (2021)
- **Citation:** P. Dey, N. Balachandran and D. Chatterjee, “Complexity of constrained sensor placement problems for optimal observability,” *Automatica* 131 (2021) 109758. URL: https://www.sciencedirect.com/science/article/pii/S0005109821002788
- **Read:** abstract (ScienceDirect page/search).
- **Reported content:** for discrete-time linear systems with partial state observations, minimizing sensors to keep structural observability index \(\le k\) is NP-complete for fixed \(k>2\); an \(O(d^3\log d)\) algorithm for \(k=2\); linear-time solvable for directed-tree systems with self-loops; selecting a fixed number of outputs to maximize observable states is NP-hard.
- **Theorem numbers:** not extracted.
- **Relevance:** sensor placement is an established hard combinatorial problem; no prior contextual CA sensor panel with interface accounting found.

### R4-S31. Cheng, Zhang, Al & Xia (2024/2025)
- **Citation:** R. Cheng, Y. Zhang, A. MD Al and Y. Xia, “Minimal sensor placement for generic state and unknown input observability,” arXiv:2408.09938v1 (19 Aug 2024); *IEEE Trans. Control of Network Systems* 12(2) (June 2025).
- **Read:** abstract.
- **Reported content:** structured LTI system, only zero/nonzero pattern known; refined necessary/sufficient conditions via Dulmage–Mendelsohn decomposition; minimum dedicated sensors for generic state and unknown-input observability is NP-hard and hard to approximate within \((1-o(1))\log n\) (n = state dimension); polynomial upper/lower bounds; two-stage approximation.
- **Theorem numbers:** not extracted.
- **Relevance:** another sensor-placement NP-hardness/inapproximability baseline.

### R4-S32. Zhang, Fernando & Darouach (2023/2025)
- **Citation:** Y. Zhang, T. Fernando and M. Darouach, “Functional observability, structural functional observability and optimal sensor placement,” arXiv:2307.08923v3; *IEEE Trans. Automatic Control* (2025), DOI 10.1109/TAC.2024.3462558.
- **Read:** abstract.
- **Reported content:** functional observability/detectability/SFO characterizations; minimal sensor placement for functional observability/SFO is NP-hard; supermodular set functions yield greedy approximation guarantees; unconstrained closed-form solution on diagonalizable state matrices; polynomial-time verifiable case for structural target controllability.
- **Theorem numbers:** not extracted.
- **Relevance:** confirms sensor-placement hardness across observability notions; supports using exact small sweeps rather than claiming polynomial optimality.

### R4-S33. Rissanen (1978) and MDL
- **Citations:** J. Rissanen, “Modeling by shortest data description,” *Automatica* 14(5):465–471 (1978), DOI 10.1016/0005-1098(78)90005-5; P. D. Grünwald, “Minimum description length tutorial” (2005), URL https://ndl.ethernet.edu.et/bitstream/123456789/49701/1/Peter%20D.%20Grunwald_2005.pdf (also MIT Press 2007 book).
- **Read:** metadata/snippets.
- **Content:** two-part MDL selects model minimizing \(L(M)+L(D\mid M)\), where model description length includes structure and parameters; a state-count minimum need not minimize total description length.
- **Relevance:** interface/encoder/environment tables are model bits; persistent state count alone is not total stored/description cost.

---

## G. Formalization scope

### R4-S34. Proof-assistant coverage found
- **Lean/Mathlib:** https://leanprover-community.github.io/mathlib4_docs/Mathlib/Computability/MyhillNerode.html — left quotients, `Language.toDFA`, regularity characterization; not a contextual quotient with an environment/interface.
- **CSLib:** minimal DFA/syntactic monoid page (Round 3) and `Cslib.Tensor.wState` page (read this lane) — W-state rank 3 and border rank 2 formally verified over every field.
- **Isabelle:** Preoteasa–Tripakis (R4-S14) state all paper results formalized in Isabelle, code at http://rcrs.cs.aalto.fi (not inspected/compiled in this lane).
- **Internal Round-3 Lean:** `report_round3.md` reports `proofs/lean/Contextual.lean` formalizing finite residual equivalence/quotient realization/lower bound under suffix/transition closure, refinement monotonicity, and linear rank factorization; 60 theorem names check with no `sorryAx`. Not re-inspected in this lane.
- **Not found:** Lean/Isabelle formalization of a contextual quotient with an explicit environment machine/interface and quotient-vs-arbitrary replacement; Paull–Unger minimum closed cover; interface automata/FRR compositionality; Kalman partial realization; minrank/matrix-completion hardness; CA coarse-graining/intrinsic universality. “Not found” is search-based.

---

## H. Contradictions, limitations and missing evidence

1. **Definition dependence of incomplete-machine minimization** (R4-S5 vs R4-S2): minimum closed cover vs partial input-output function vs covering realization; no single canonical minimal machine. Any use must define objective and semantics.
2. **Non-transitivity/order dependence** (R4-S9): coherent state simulation is not transitive; quotient order can change result; no canonical minimum.
3. **Interface automata compositionality dispute** (R4-S12b vs R4-S12): side-conditioned theorem vs later counterexamples/weaker trace preorder; input determinism/error-pruning assumptions matter.
4. **Feedback fixed points vs constructiveness** (R4-S13/S14 vs R4-S16): Moore/delay restrictions and fail/unknown fixpoints; unique classical solution may be non-constructive. Deterministic components do not guarantee unique feedback.
5. **Minimal partial realization uniqueness** (R4-S20): \(n_0\) may be achieved by multiple non-equivalent realizations; rank stabilization/\(r\ge\lambda'+\lambda''\) needed for uniqueness; secondary summaries conflate.
6. **Cut/flattening rank vs constrained rank** (R4-S21–S27): W-state flattening rank 2 vs tensor rank 3; QMF/QMC strict cut gaps; cut prices cannot determine constrained minimum.
7. **State count vs description length** (R4-S33 and Round-3 operational benchmark): MDL total is model+data; smaller FSM may need larger interface/encoder tables; Round-3 full-state table storage won 256/256 retained-state sweeps.
8. **Missing originals/full texts:** Paull–Unger 1959 original; Pfleeger 1973 full text; Reusch–Merzenich 1986 full text; Kalman 1971 Main Theorem 9.7 full text; de Alfaro–Henzinger theorem numbering (OCR); sensor-placement theorem numbers; Ho–Kalman theorem number.
9. **Search-based absence:** no prior exact \(C(R\mid E)\)/interface-indexed collapse/CA atlas/accounting result found; unindexed theses/reports may exist (e.g., Al-Zobaidi 2014 thesis).

---

## I. Kept vs rejected/deprioritized

**Kept (core):**
- R4-S1–S6: Paull–Unger/Abel–Reineke/Pfleeger/GJ/Reusch–Merzenich/Rho et al. — don't-care cover and NP-hardness.
- R4-S9–S11: Ghica–Al-Zobaidi, Graf–Steffen–Lüttgen, Bustan–Grumberg — environment-relative equivalence/minimization and compositional context.
- R4-S12–S16: de Alfaro–Henzinger + critiques, Tripakis et al., Preoteasa–Tripakis, Reissig–Weber–Rungger, Berry — interface/feedback well-definedness and refinement.
- R4-S17–S20: Moore/Nerode/Kalman/Tether/Kalman 1971 — classical collapse and minimal partial realization.
- R4-S21–S27: Håstad, Peeters, Ganian et al., Chawin–Haviv, index coding, CVZ/QMF-QMC, W-state/CSLib — constrained tensor rank hardness and strictness.
- R4-S29–S33: streaming notes, sensor-placement papers, Rissanen/Grünwald — operational baselines and MDL accounting.

**Rejected/deprioritized:**
- Approximate DFA minimization modulo edit distance (Michaliszyn–Otop, MFCS 2025; LIPIcs 345.77) — PSpace-complete/Σ2P for relaxed language equality; not exact contextual minimization.
- “A contextual transducer model of AI projects with persistent state” (Springer, 2026) — phrase collision/irrelevant.
- Generic DFA-minimization tutorials, SEO/aggregator pages — discovery/corroboration only.
- Hardware FSM state-encoding textbooks (e.g., Kaeslin) — practical context for interface/encoding cost; not formal prior.
- OpenAI nine-fourths/tripod calibration — not re-audited; Round-4 uses inherit Round-3/lane-4 caveat.
- “Rank of contextuality” and ML “contextual tensor/ranking” — unrelated phrase collisions.
- Low-rank matrix-completion algorithms/tutorials beyond hardness — not needed for the exact constrained-rank scope.

---

## J. Formalization/verification limitations

- No Lean/Isabelle proof-assistant run was performed in this lane.
- `source_check` calls for Paull–Unger/Pfleeger, Håstad/Peeters, and feedback well-definedness returned “unclear (confidence 0.30)” because automated semantic support assessment was unavailable; the returned passages were manually inspected against the primary texts read in this lane. This is a validation-tool limitation, not a contradiction.
- Several theorem numbers (Kalman 1971 9.7, sensor-placement theorems, Ho–Kalman) remain reported/unverified and are flagged as such in `sources/round4_claims.tsv`.
