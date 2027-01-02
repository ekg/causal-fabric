# T9 — Wave-5 update on Wave-4 unresolved primary sources

*Wave 5, task T9 follow-up. Timeboxed verification pass, 2 January 2027 (UTC). Inputs read: `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/wave5/WAVE5_BRIEF.md`; `notes/computation_as_spacetime/wave4/T9_verified_primary_sources.md` §0/§9; `notes/computation_as_spacetime/wave3/T9_literature_verification_ledger.md`; `notes/computation_as_spacetime/wave2/BIBLIOGRAPHY_GAPS.md` (relevant rows). Only this file was written; no commit.*

## 0. Evidence status of this pass

Labels:

| Label | Meaning |
|---|---|
| **P** | Primary full text fetched and the named theorem/definition/page was inspected in the version named. |
| **P−** | Primary full text fetched, but only selected sections/pages were inspected, or the scan is not text-extractable. |
| **M** | Metadata / abstract / publisher record only; no primary full text read this pass. |
| **U** | Not verified in this pass; do not cite a page/theorem as checked. |

All URLs accessed **2 January 2027**. Where journal and arXiv/author pagination differ, both are named; no journal page map is invented.

### 0.1 Summary of closures and remaining gaps

- **Resolved this pass:** Malament 1977 *Noûs* (full text, Propositions 1–3); von Neumann/Burks archive full text and page map (TOC + selected passages); Atserias–Kolaitis three-work/version mapping and theorem locators (arXiv full texts); OCB published supplementary material (no Appendices B/E/F); vGP "forcing-order theorem" (absent from vGP; no occurrence of "forcing" in the 2009 full text); YK96 author-manuscript vs PDF pagination; BV01 author-PDF theorem pages; BHS author-PDF pages.
- **Partially resolved / full text inaccessible this pass:** Malament 1977 *J. Math. Phys.* (metadata + abstract only); HKM 1976 (metadata + abstract; Caltech PDF image-only); Squier 1987 and SOK 1994 (metadata only; Elsevier full text inaccessible); vGP journal per-theorem page map (journal PDF inaccessible); BHS journal internal page map (journal PDF inaccessible); YK96 journal per-theorem page map (IEEE full text inaccessible); BV01 LNCS printed page map (author PDF lacks printed LNCS numbers).
- **Important correction:** local notes sometimes label the Atserias–Kolaitis γ-acyclicity paper "ICDT 2025". It is **ICDT 2026** (LIPIcs vol. 365, article 16). Also, Atserias–Kolaitis 2020 Theorem 5 is on **p. 35**, not p. 34.

---

## 1. Malament 1977 — two distinct papers

### 1.1 Malament, "The class of continuous timelike curves determines the topology of spacetime" — **M**

- **Citation:** D. B. Malament, "The class of continuous timelike curves determines the topology of spacetime", *Journal of Mathematical Physics* **18**(7) (1977) 1399–1404. DOI: `10.1063/1.523436`.
- **URLs:** AIP abstract `https://pubs.aip.org/aip/jmp/article-abstract/18/7/1399/460709/The-class-of-continuous-timelike-curves-determines`; INIS record `https://inis.iaea.org/records/kpfgz-r1w29`; author vita record `https://sites.socsci.uci.edu/~dmalamen/bio/vita.html` (links only to AIP).
- **Access status:** Metadata + abstract verified. Full text paywalled / not accessed. The author vita lists only the AIP link.
- **Verified content (abstract only):** the title assertion is proved, with two corollaries: (i) the topology of every past- and future-distinguishing spacetime is determined by its causal structure; (ii) in every spacetime the path topology of Hawking, King and McCarthy codes topological, differential, and conformal structures.
- **Not verified:** original numbering/pages of the theorem or corollaries; exact hypotheses in the 1977 paper. Do not cite a 1977 page/theorem number from this pass. The standard "order determines conformal geometry" statement still bottoms out here or in a secondary source read (e.g. Malament's 2006 survey; Surya 2019), not in a newly read 1977 original.

### 1.2 Malament, "Causal theories of time and the conventionality of simultaneity" — **P**

- **Citation:** D. B. Malament, "Causal theories of time and the conventionality of simultaneity", *Noûs* **11**(3), Symposium on Space and Time (Sep. 1977) 293–300. JSTOR stable URL: `https://www.jstor.org/stable/2214766`. DOI not independently verified; omit unless checked.
- **URL read:** `https://lps.elte.hu/gomori/reduction/readings/malament1977.pdf` (9 pp., JSTOR scan; journal pp. 293–300).
- **Verified locators:**
  - **Proposition 1, p. 296**: `Sim_O` is explicitly first-order definable from `K` and membership in `O` (orthogonality relative to `O`); part (ii) attributes definability of `Orth` from `K` to Robb.
  - **Proposition 2, pp. 297–298**: if `S` is a two-place relation on `R^4` that is (i) implicitly definable from `K` and `O`, (ii) an equivalence relation, and (iii) nontrivial (some `p ∈ O`, `q ∉ O` with `S(p,q)`), then `S` is either `Sim_O` or the universal relation. Proof on p. 298.
  - **Proposition 3, p. 299**: under implicit definability from `K` alone, equivalence, and nontriviality, `S` must be the universal relation.
- **Scope note:** this is Minkowski causal connectibility in `R^4` and inertial line `O`; it is not the general Lorentzian order→conformal theorem (that is §1.1).

---

## 2. Hawking–King–McCarthy 1976 — **M** (metadata + abstract; PDF image-only)

- **Citation:** S. W. Hawking, A. R. King, P. J. McCarthy, "A new topology for curved space–time which incorporates the causal, differential, and conformal structures", *Journal of Mathematical Physics* **17**(2) (1976) 174–181. DOI: `10.1063/1.522874`.
- **URLs:** Caltech record `https://authors.library.caltech.edu/records/6apqj-ep466`; Caltech PDF `https://authors.library.caltech.edu/records/6apqj-ep466/files/HAWjmp76.pdf?download=1`; AIP abstract `https://pubs.aip.org/aip/jmp/article-abstract/17/2/174/224641/A-new-topology-for-curved-space-time-which`; OSTI `https://www.osti.gov/biblio/4057748`.
- **Access status:** Caltech record open and metadata/abstract verified. The 8-page PDF is an image-only AIP scan; text extraction yielded only download/copyright footers. Full text not readable in this pass.
- **Verified content (abstract):** proposes a new topology for strongly causal spacetimes which, unlike the manifold topology, determines the causal, differential, and conformal structures.
- **Not verified:** "Theorem 5" and its page; earlier references to Theorem 5 come via Malament 2012/Surya, not this pass. Do not cite a 1976 theorem/page as primary-verified here.

---

## 3. Squier 1987 and Squier–Otto–Kobayashi 1994 — **M** (metadata only)

### 3.1 Squier 1987

- **Citation:** C. C. Squier, "Word problems and a homological finiteness condition for monoids", *Journal of Pure and Applied Algebra* **49**(1–2) (1987) 201–217. DOI: `10.1016/0022-4049(87)90129-0`.
- **URLs/records:** ScienceOpen `https://www.scienceopen.com/document?vid=5af69fd7-07d4-4719-8fa7-abbdeb7760fa`; MaRDI `https://portal.mardi4nfdi.de/wiki/Word_problems_and_a_homological_finiteness_condition_for_monoids`; Elsevier DOI above (ScienceDirect returned HTTP 403).
- **Access status:** Metadata only. Full text not accessed. No free author PDF found.
- **Not verified:** S_k/S_1 statements, "Thm 4.1", left-FP3/FDT theorem statements. Wave-2's route via Guiraud–Malbos (arXiv:1402.2587; DOI `10.1017/S0960129516000220`) remains secondary and was not re-read in this pass.

### 3.2 Squier–Otto–Kobayashi 1994

- **Citation:** C. C. Squier, F. Otto, Y. Kobayashi, "A finiteness condition for rewriting systems", *Theoretical Computer Science* **131**(2) (1994) 271–294. DOI: `10.1016/0304-3975(94)90175-9`.
- **URLs/records:** ACM DL `https://dl.acm.org/doi/10.1016/0304-3975%2894%2990175-9`; MathSciNet MR1288942; Elsevier DOI above (ScienceDirect returned HTTP 403).
- **Access status:** Metadata verified (vol. 131, no. 2, pp. 271–294, 12 Sep 1994). Full text not accessed.
- **Not verified:** FDT/critical-branching-basis theorem statements; do not upgrade.

---

## 4. von Neumann, *Theory of Self-Reproducing Automata* (ed. Burks, 1966) — **P−**

- **Citation:** J. von Neumann, *Theory of Self-Reproducing Automata*, edited and completed by A. W. Burks, University of Illinois Press, Urbana/London, 1966, xix + 388 pp.; bibliography pp. 297–302.
- **URLs:** Archive.org details `https://archive.org/details/theoryofselfrepr00vonn_0`; archive OCR full text `https://archive.org/stream/theoryofselfrepr00vonn_0/theoryofselfrepr00vonn_0_djvu.txt`; MIT-hosted page scan `https://fab.cba.mit.edu/classes/862.16/notes/computation/vonNeumann-1966.pdf`; ACM book record `https://dl.acm.org/doi/book/10.5555/1102024`.
- **Access status:** Archive.org OCR full text is readable (**P−**). The MIT PDF is 204 page images and yielded no text in this pass. TOC and selected passages were read in the archive OCR.
- **Verified page map (book TOC):** Part II §1.6 at p. 118; §1.6.1.2 pp. 118–119; §1.6.2.3 p. 121; §1.6.3.1 p. 122; §1.6.3.2 p. 123; §5.2 p. 271; §5.2.1 p. 271; §5.2.3 p. 279; §5.3.1 p. 286; §5.3.2 p. 294. Editor's Introduction: Part II starts p. 91; Part I Fifth Lecture p. 74.
- **Passages directly inspected:**
  - pp. 118–119 (§1.6.1.1–1.6.1.2): universal primary automaton `A`, copier `B` that explores description `L` and builds a copy `L'`, controller `C` coordinating `A` and `B`; types `E`/`EF`.
  - pp. 271–272 (§5.2, §5.2.1): "The Universal Constructor CU + (MC + L)"; primary automaton consists of constructing unit `CU` plus tape unit `MC + L`; coded data `x_i, y_i, α, β, X_{ij}` on `L`; `CU` reads via `MC`, builds constructing arm, constructs secondary, supplies starting stimulus, withdraws arm.
- **Not directly inspected:** p. 121 (§1.6.2.3) and pp. 286/294 passages; their section/page numbers are confirmed from the primary TOC only. Earlier evidence-status conflict is resolved in this sense: the archive OCR is accessible; the MIT scan is image-only; I2's section-level locators are consistent with the TOC, but p.121 quote-level claims still need a direct read before quotation.

---

## 5. Atserias–Kolaitis — version map (all arXiv full texts **P**)

The "three papers / shared theorem numbers" conflict is resolved by naming the version:

| Shorthand | Work and version read | Publication metadata | Verified locators (arXiv pagination) |
|---|---|---|---|
| **AK20** | A. Atserias, P. G. Kolaitis, "Consistency, Acyclicity, and Positive Semirings", `arXiv:2009.09488v1` [cs.DB], 20 Sep 2020, 39 pp. | A 2023 book chapter with title "Acyclicity, consistency, and positive semirings" is cited as [AK23] in AK23 (pp. 623–668, Springer); not read. | Theorem 2 p. 24 (BFMY 12-condition recap, spans pp. 24–25). **Theorem 3 p. 27**: for positive semiring `K`, `H` acyclic ⇔ local-to-global consistency property for `K`-relations. Generalized Tseitin construction in proof at pp. 29–30. **Theorem 4 p. 33**: seven equivalences (acyclic; conformal+chordal; running intersection; join tree; Graham; Vorob'ev regular; local-to-global for `K`-relations). **Theorem 5 p. 35** (not p. 34): Vorob'ev Thm 4.2 recap (Vorob'ev regular ⇔ local-to-global for probability distributions). |
| **AK23** | A. Atserias, P. G. Kolaitis, "Consistency of Relations over Monoids", `arXiv:2312.02023v1` [cs.DB], 4 Dec 2023, 52 pp. | *J. ACM* **72**(3), Article 18, 47 pp. (2025), DOI `10.1145/3721855` (published 14 May 2025); preliminary version *Proc. ACM Manag. Data* **2**(2):107 (2024). Journal PDF not read. | Theorem 1 p. 8 (BFMY recap). **Theorem 2 p. 9**: acyclicity necessary for local-to-global for any positive commutative monoid `K`. **Proposition 1 p. 14**: `P_3` fails local-to-global for `N_2`-relations (counterexample continues p. 15). **Theorem 3 p. 18**: equivalence of (1) transportation property, (2) inner consistency, (3) every acyclic hypergraph local-to-global, (4) `P_3` local-to-global. **Theorem 4 p. 48**: acyclic ⇔ local-to-global up to free cover ⇔ up to some cover. |
| **AK25γ** | A. Atserias, P. G. Kolaitis, "Gamma Acyclicity, Annotated Relations, and Consistency Witness Functions", `arXiv:2509.19621v1` [cs.DB], 23 Sep 2025, 23 pp. | **ICDT 2026**, LIPIcs vol. 365, Article 16, DOI `10.4230/LIPIcs.ICDT.2026.16`; Dagstuhl PDF not read. (Not ICDT 2025.) | §4 p. 7. Theorem 1 p. 9 (BFMY recap). Theorem 2 p. 10 (acyclicity necessary + non-sufficiency examples; recap of [2]). **Theorem 7 p. 15**: if every connected sequential c-join-expression over `H` is monotone on `K`, then `H` is γ-acyclic. **Theorem 8 p. 17**: if `K` has transportation property and `H` is γ-acyclic, every connected sequential c-join-expression is strongly monotone. **Corollary 2 p. 19**: γ-acyclic ⇔ strongly monotone ⇔ monotone. **Theorem 9 p. 19**: transportation property ⇔ every acyclic hypergraph strongly monotone ⇔ monotone ⇔ `P_3` monotone. |
| **AK25w** | A. Atserias, P. G. Kolaitis, "Consistency witnesses for annotated relations", *SIGMOD Record* **54**(2) (2025) 7–17. | Metadata from reference [3] of AK25γ; **not read**. | Do not cite theorem/page. |

**Local-note corrections:**
1. AK20 Theorem 5 is **p. 35**, not p. 34.
2. AK25γ is **ICDT 2026**, not ICDT 2025; and its Theorems 1–2 are recaps of BFMY and AK23, not new AK25γ results.
3. "2023 JACM" in local shorthand is the 2023 arXiv version, published in JACM in 2025 (and PACMMOD in 2024). Theorem numbers above are from `arXiv:2312.02023v1`; journal numbering was not checked.

---

## 6. Yamashita–Kameda 1996 (YK96) — author manuscript **P**, journal **M**

- **Citation:** M. Yamashita, T. Kameda, "Computing on Anonymous Networks, Part I: Characterizing the Solvable Cases", *IEEE Transactions on Parallel and Distributed Systems* **7**(1) (1996) 69–89. DOI: `10.1109/71.481599`.
- **URL read:** `https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf` (43 PDF pp.; title page says "To appear in IEEE Trans. Parallel and Distributed Computing, February, 1996"). Journal PDF not accessed (IEEE Xplore paywalled; metadata via IEEE/ACM DL).
- **Pagination resolution:** the title page is PDF p. 1 and unnumbered; the manuscript footer is one less than the PDF page (`PDF p. N = ms footer p. N−1`). Reports citing p. 13, p. 26, p. 34 are using manuscript footer pages; reports citing PDF p. 6/10/11/35 are using PDF pages. Journal page map (69–89) is **not** verified.
- **Verified locators (PDF page / manuscript footer page):**
  - Definition 1 (view): PDF p. 7 / ms p. 6.
  - Lemma 3 (Norris: depth `n−1` suffices): PDF p. 11 / ms p. 10.
  - Lemma 5 (view sufficiency / pseudo-synchronous normalization): PDF p. 12 / ms p. 11.
  - Theorem 1 (`σ(G)=1` ⇔ ELECT-LEADER under topology): PDF p. 14 / ms p. 13.
  - Theorem 6 (tree iff every quotient tree except at most one self-loop): PDF p. 22 / ms p. 21.
  - Theorem 8 (minimum realization size `M|W|`): PDF p. 26 / ms p. 25.
  - Theorem 9 (tree iff all realizations of `G/f` isomorphic): PDF p. 26 / ms p. 25.
  - Theorem 16 (`D_upbound` tree characterizations): PDF p. 31 / ms p. 30.
  - Theorem 22 (finite common covering ⇔ isomorphic universal coverings): PDF p. 35 / ms p. 34.
  - Theorem 23 (sufficient condition for FIND-TOPOLOGY under known size): PDF p. 36 / ms p. 35.
- **Not verified:** journal page number for any theorem; whether journal theorem numbering is identical (author version is presumably close, but not checked against IEEE PDF).

---

## 7. Boldi–Vigna 2001 (BV01) — author PDF **P**, LNCS pages inferred

- **Citation:** P. Boldi, S. Vigna, "An Effective Characterization of Computability in Anonymous Networks", DISC 2001, LNCS **2180**, Springer, pp. 33–47. DOI: `10.1007/3-540-45414-4_3`.
- **URL read:** `https://vigna.di.unimi.it/ftp/papers/Effective.pdf` (15 pp.).
- **Verified locators (author PDF pages):**
  - Definition 1 (graph fibration): p. 6.
  - Lifting Lemma (Lemma 1): p. 8; Figure 5 (two networks with common base): p. 8.
  - Theorem 1 (minimum base, attributed to [BV02]): p. 9.
  - Theorem 2 (finite truncation bound, [BV02]): p. 10.
  - Theorem 3 (sync/async characterization): p. 11.
  - Theorem 4 (interleaved characterization): p. 12.
- **LNCS page issue:** author PDF has 15 pages, equal to the 15-page LNCS range 33–47, but contains no printed LNCS page numbers. An offset of +32 (PDF p. 1 = LNCS p. 33; e.g. Def. 1 PDF p. 6 = LNCS p. 38) is arithmetically consistent but **inferred, not directly verified**. Do not present LNCS per-theorem pages as primary-verified; use author PDF pages with version label, or fetch Springer PDF.
- **BV02:** P. Boldi, S. Vigna, "Fibrations of graphs", *Discrete Mathematics* **243** (2002) 21–66; cited in BV01, original not read.

---

## 8. Oreshkov–Costa–Brukner 2012 (OCB) — published article + supplementary **P**

- **Citation:** O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal order", *Nature Communications* **3**:1092 (2012). DOI: `10.1038/ncomms2076`.
- **URLs read:** published article `https://www.nature.com/articles/ncomms2076`; Supplementary Information PDF `https://static-content.springer.com/esm/art%3A10.1038%2Fncomms2076/MediaObjects/41467_2012_BFncomms2076_MOESM1163_ESM.pdf` (7 pp.); arXiv v3 `https://arxiv.org/pdf/1105.4464` (13 pp.).
- **Resolved appendices:**
  - Published article main text has **no "Appendix" headings**; it points to **Supplementary Methods** (link `#MOESM1163`).
  - Supplementary PDF headings: "Supplementary Figures" p. 1 (Figure S1); **"Supplementary Methods"** beginning p. 2, with "Formal derivation of the causal inequality" p. 2, "Characterization of process matrices" pp. 2–5, "Casual order in the classical limit" pp. 5–7; "Supplementary References" p. 7.
  - There are **no published Appendices B/E/F**. Those labels should not be cited. arXiv v3 has only Appendix A p. 6, which corresponds to the supplementary "Formal derivation of the causal inequality" p. 2. The classical-limit claim is in Supplementary Methods pp. 5–7 (not an Appendix F).
- **Note:** published article uses article number 1092 and equation numbers, not journal page numbers. arXiv v3 page locators from Wave-4 T9 remain valid for the arXiv version.

---

## 9. van Glabbeek–Plotkin 2009 (vGP) — arXiv/internal page map **P**, journal page map **U**

- **Citation:** R. J. van Glabbeek, G. D. Plotkin, "Configuration structures, event structures and Petri nets", *Theoretical Computer Science* **410**(41) (2009) 4111–4159. DOI: `10.1016/j.tcs.2009.06.014`.
- **Versions read:** `arXiv:0912.4023v1` (20 Dec 2009, 47 pp.) `https://arxiv.org/pdf/0912.4023`. Edinburgh Research Explorer peer-reviewed PDF (48 pp. including cover; internal pp. 1–47) was read in Wave 4 and is consistent with arXiv numbering; not refetched.
- **Journal access:** ScienceDirect returned HTTP 403; journal PDF not accessed. Journal range 4111–4159 is 49 pages vs 47 arXiv pages, so no internal→journal page offset is asserted. **Journal per-theorem page map remains unresolved (U).**
- **Verified internal page map (arXiv v1):** Theorem 2 p. 4 (bijection `E`/`L` up to `L`-equivalence); Theorem 5 p. 29; Theorem 6 p. 30; Theorem 8 p. 34; Theorem 9 p. 35; Example 19 p. 36; Corollaries 14–17 p. 36; Corollary 19 p. 40; Corollary 21 p. 41.
- **Forcing-order claim resolved:** a case-insensitive full-text search of `arXiv:0912.4023v1` for `forcing` returned **0 occurrences**. There is **no vGP forcing-order theorem**. The closest vGP construction is Definition 1.6 with **Theorem 2 p. 4**: `X ⊢ Y` iff `X∩Y=∅` and `X∪Y∈C`, giving a bijective correspondence between configuration structures and pure event structures up to `L`-equivalence. J1's "forcing-order theorem (Thm 3.3)" must not be attributed to vGP; cite it as the project's own re-derivation (if reused) and contrast with vGP Theorem 2/§1.3.

---

## 10. Bombelli–Henson–Sorkin 2009 (BHS) — author 2009 PDF **P**, journal internal pages **U**

- **Citation:** L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry breaking: a theorem", *Modern Physics Letters A* **24**(32) (2009) 2579–2587. DOI: `10.1142/S0217732309031958`.
- **URLs:** author 2009 PDF `https://perimeterinstitute.ca/personal/rsorkin/some.papers/121.sprinkling.pdf` (7 pp., dated May 30, 2009); arXiv `https://arxiv.org/pdf/gr-qc/0605006` (2006, 7 pp., not refetched this pass); INSPIRE `https://inspirehep.net/literature/715616`.
- **Access status:** 2009 author PDF full text read (**P**). Journal PDF not accessed; **journal internal page numbers are not verified (U)**.
- **Verified author-PDF locators (pp. 1–7 of author PDF):**
  - Abstract p. 1: no equivariant measurable map from sprinklings to directions; finite-valency graph consequence stated.
  - **Theorem 1 p. 4**: for `n>1` there is no measurable `D: Ω → H` with `D∘Λ = Λ∘D` for all `Λ ∈ L₀`; proof pp. 4–5 (pushforward probability measure on non-compact hyperboloid).
  - Extensions list p. 5 (partially defined maps, global timelike/spacelike directions, no finite direction set/frame, no preferred location).
  - Finite-valency graph: prose consequence in abstract p. 1, §1 p. 3 ("no finite valency graph can be associated to a sprinkling ... consistently with Lorentz invariance"), and conclusion p. 6. **No numbered Corollary.**
  - Scope caveats p. 5: countably infinite direction sets *can* be equivariantly associated; causal set not excluded; p. 6: boundary or curvature can supply directional information; theorem applies to full `M^n` sprinklings.
- **Journal pages 2579–2587:** metadata verified; no mapping to internal pp. 1–7 asserted. Use author-PDF page numbers with explicit label "2009 author PDF".

---

## 11. Citation guardrails after this pass

1. Distinguish **Malament 1977 JMP** (`10.1063/1.523436`, full text not read: metadata/abstract only) from **Malament 1977 Noûs** (read in full; Prop. 1 p. 296, Prop. 2 pp. 297–298, Prop. 3 p. 299). Do not attach the Noûs proposition numbers to the JMP paper or vice versa.
2. Do not cite HKM 1976 "Theorem 5" as primary-verified; only metadata/abstract were read.
3. Do not cite Squier 1987/SOK 1994 theorem numbers as primary-verified; only metadata verified. Use secondary provenance via Guiraud–Malbos if needed, labelled secondary.
4. von Neumann/Burks: archive OCR is readable; use TOC-confirmed page numbers; p.121/286/294 passages still need direct inspection before quoting. Cite MIT scan only as image source.
5. Atserias–Kolaitis: always name the version (`AK20 arXiv:2009.09488v1`, `AK23 arXiv:2312.02023v1`, `AK25γ arXiv:2509.19621v1` / ICDT 2026, `AK25w SIGMOD Rec.`). Correct AK20 Thm 5 to p. 35 and AK25γ venue to ICDT 2026.
6. YK96: specify "author PDF p. N / ms footer p. N−1" or "author manuscript"; journal pages 69–89 not mapped. BV01: author PDF pages only; LNCS per-theorem pages inferred.
7. OCB: cite article equations + Supplementary Methods pp. 2–7; no Appendices B/E/F exist in published version. arXiv Appendix A p. 6 corresponds to Supplementary Methods p. 2.
8. vGP: no forcing-order theorem; use Theorem 2 p. 4 for the `E(C)`/`L(E)` correspondence. Journal page map still U.
9. BHS: author 2009 PDF pp. 1–7 verified; journal internal pages U; no numbered corollary.

---

## 12. Residual risks

- Journal PDFs for HKM, Malament JMP, Squier/SOK, vGP, BHS, YK96, BV01 and the Atserias–Kolaitis published versions were not accessed; any journal page/theorem mapping remains unverified.
- HKM Caltech PDF and MIT von Neumann PDF are image-only; page-level claim verification relies on archive OCR or remains open.
- The Atserias–Kolaitis SIGMOD Record paper (`AK25w`) was not read; do not attribute theorem numbers to it.
- The OCB supplementary PDF has a typo heading "Casual order in the classical limit" (p. 5); transcribe as printed or paraphrase.
