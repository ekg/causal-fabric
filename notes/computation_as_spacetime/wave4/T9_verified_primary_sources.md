# T9 — Verified Primary Sources (Wave 4)

*Wave 4, task T9. Verification pass, 2 January 2027 (UTC). Inputs read: `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/wave4/WAVE4_BRIEF.md`; `notes/computation_as_spacetime/wave3/T9_literature_verification_ledger.md`; `notes/computation_as_spacetime/wave2/BIBLIOGRAPHY_GAPS.md`. Only this file was written; no commit.*

## 0. Evidence status of this pass

**This pass actually fetched and read the primary texts listed below** (arXiv PDFs, author/publisher PDFs, or journal PDFs), except where a row explicitly says metadata-only. Access date for all URLs: **2 January 2027**.

Labels used here:

| Label | Meaning in this ledger |
|---|---|
| **P** | Primary full text fetched in this pass; the named theorem/definition/page was inspected in that version. |
| **P−** | Primary full text fetched, but only abstract/introduction/selected sections inspected, or a formula was garbled in text extraction. |
| **M** | Metadata / abstract / publisher record only; no full primary read in this pass. |
| **U** | Not verified in this pass; do not cite a page/theorem number as checked. |

A "page" below means the pagination of the version named in that entry. Where journal and arXiv/preprint pagination differ, both are named; no mapping between them is invented.

### 0.1 Headline corrections and resolutions

1. **BFMY DOI conflict resolved.** `10.1145/322374.322380` is **not** BFMY; it is Brand & Zafiropulo, *On communicating finite-state machines*, JACM 30(2):323–342. The BFMY DOI is **`10.1145/2402.322389`**. BFMY Theorem 3.4 is stated on **p. 488**; p. 492 is inside its proof. The triangle counterexample is Figure 4 on **p. 485** (not p. 486).
2. **Winskel example conflict resolved.** The parallel switch is **Example 1.1.7, p. 328** (book pagination). Example 1.2.2 (p. 331) is the three-event stable structure used in Example 1.2.7; it is not the parallel switch.
3. **vGP 2009 numbering resolved for the version read.** `arXiv:0912.4023v1` (47 pp.) and the Edinburgh Research Explorer peer-reviewed version (48 pp. incl. cover; internal pp. 1–47) agree in theorem numbering and internal pages: **Theorem 2 p. 4** (representation), **Theorem 5 p. 29** (event-structure property packages), **Theorem 6 p. 30** (propositional theories), **Theorem 8 p. 34**, **Theorem 9 p. 35**, **Example 19 p. 36**, **Corollaries 14–17 p. 36**. Wave-2 §3.5's report that "Theorem 5 concerns propositional theories" was **wrong**: that is Theorem 6. Journal pagination (TCS 410(41):4111–4159) is metadata-verified only; internal p. N is not asserted to equal a journal page without checking.
4. **Abramsky–Brandenburger theorem split resolved.** **Theorem 8.1, pp. 23–24**: realization by a factorizable hidden-variable model ⇔ global section. **Proposition 6.4, p. 20**: maximal contextuality ⇔ associated CSP has no solution. **Proposition 3.1, p. 10**: global section ⇒ deterministic local/non-contextual hidden-variable model. **Proposition 7.1, p. 21** is the GCD necessary condition; **Theorem 7.3, p. 23** is a graph faithful orthogonal co-representation result, *not* a contextuality theorem.
5. **BHS scope/corollary corrected.** There is **no numbered "Corollary"** in either `gr-qc/0605006v1` (2006) or the 2009 version. The finite-valency-graph claim is stated as a prose corollary in the abstract and §1 (p. 3), and again in the 2006 §2.1/conclusion and the 2009 conclusion (p. 6). "Corollary p. 5" in the Wave-1 ledger conflates the 2006 item list (p. 5) with a numbered result. Published version is MPLA **24(32):2579–2587 (2009)**, not 24:1301.
6. **OCB appendix mismatch.** In `arXiv:1105.4464v3` the only appendix heading found is **Appendix A p. 6**; the "Appendices B/E/F" referenced in the Wave-1/3 ledger were **not** verified there. They may belong to the published Nature Communications version/supplementary material and must be fetched separately before citation.
7. **Cowen recorded externally and exactly.** R. Cowen, *A compactness theorem for infinite constraint satisfaction*, *Reports on Mathematical Logic* **32** (1998) 97–107, URL verified. Theorem 3.1/3.2 p. 99; Theorem 3.4 p. 100; Theorems 3.5–3.6 p. 101. Its wording is "the variables range over finite subsets of `D`" (not simply "finite domains"); CCT is equivalent over ZF to BPI.
8. **Krebs–Verbitsky LICS locator pinned.** LICS 2015 pp. **689–700**, DOI **`10.1109/LICS.2015.69`** (not 10.1109/LICS.2015.70). arXiv version read is `1407.3175v2`.

---

## 1. Event structures / configuration structures

### 1.1 Winskel, *Event structures* (1987) — **P**

- **Citation:** G. Winskel, "Event structures", in *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS 255, Springer, 1987, pp. 325–392. DOI: `10.1007/3-540-17906-2_31`. URL read: `https://www.cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf` (68 pp.; book page numbers printed).
- **Verified locators:**
  - Definition 1.1.1 (event structure `(E, Con, ⊢)`): **p. 326**.
  - Definition 1.1.2 (configuration: consistent + secured): **p. 327**.
  - Example 1.1.5 (nondeterminism/conflict): **p. 327**.
  - **Example 1.1.7 ("A parallel switch"): p. 328** — event `b` enabled by either of two initially open switches `0`, `1`; configurations include `{0,b}`, `{1,b}`, `{0,1,b}`.
  - Definition 1.2.1 (stability axiom): **p. 331**.
  - Theorem 1.2.3 (configurations of a stable event structure are closed under intersections of nonempty compatible subsets): **p. 332**.
  - Definition 1.2.5 (configuration-local causal order `≤_x`): **p. 332**; Proposition 1.2.6 **p. 332**.
  - Example 1.2.7 (two local orders `≤_x`, `≤_y` not restrictions of a global partial order; refers to Example 1.2.2): **p. 333**.
  - Theorem 1.2.8 (stable event structures ↔ stable families): **p. 333**.
  - Theorem 3.3.9 (unique occurrence-net unfolding and folding morphism): **p. 371**; Definition 3.3.10 **p. 371**; Example 3.3.11 **p. 372**.
- **Corrections:** Wave-1 A1's "Example 1.2.2" for the parallel switch is wrong → **Example 1.1.7, p. 328**. Example 1.2.2 (p. 331) is a distinct stable three-event example.

### 1.2 van Glabbeek & Plotkin, *Configuration structures, event structures and Petri nets* (2009) — **P**

- **Citation:** R. J. van Glabbeek, G. D. Plotkin, *Theoretical Computer Science* **410**(41) (2009) 4111–4159. DOI: `10.1016/j.tcs.2009.06.014`.
- **Versions read:** `arXiv:0912.4023v1` (20 Dec 2009, 47 pp.), URL `https://arxiv.org/pdf/0912.4023`; and the Edinburgh Research Explorer peer-reviewed version (48 pp. incl. cover), URL `https://www.pure.ed.ac.uk/ws/portalfiles/portal/17909815/Van_Glabbeek_Plotkin_2009_Configuration_Structures_Event_Structures_and_Petri_Nets.pdf`. Both have the same theorem numbers and internal page numbers; page numbers below are the internal/arXiv pages.
- **Verified locators:**
  - Definition 1.1 (set system / pure configuration structure): **p. 2**; Definition 1.3 (event structure with set enablings): **p. 3**; Definition 1.6 `E(C)`: **p. 4**.
  - **Theorem 2: p. 4** — for a configuration structure `C`, `E(C)` is pure and `L(E(C)) = C`; `E` and `L` give a bijective correspondence up to `L`-equivalence.
  - Definition 2.1 (step transition): **p. 10**.
  - Definition 4.1 (consistency/conflict; `#`): **p. 19**; Definition 4.2 (singular/conjunctive/locally conjunctive etc.): **p. 19**.
  - Definition 5.1 (consistent/finitely consistent/pairwise consistent): **p. 26**; Definition 5.4 (coincidence-free): **p. 30**.
  - Theorem 4: **p. 28**; **Theorem 5: p. 29** — `C` has a package of properties from Table 2 iff there is a (pure) event structure `E` with the corresponding properties and `L(E)=C`; **Theorem 6: p. 30** — propositional-theory counterpart (all formulae in the forms of Table 2 ⇒ `M(T)` has the corresponding property).
  - **Theorem 8: p. 34** (secure `E` ⇒ `S(E)` has Table 3 properties); **Theorem 9: p. 35** (hyperconnected `C` ↔ pure secure `E` with `S(E)=C`).
  - **Example 19 (Rensink): p. 36** — `E={a,b,c}`, `C={∅,{a},{b},{a,b},{a,c},{b,c}}`: rooted, finite, coincidence-free, closed under `⋂•`, coherent, but not closed under `⋃₂`; hence not an event structure of [35] by Corollary 16. Example 16 (packaging phenomenon): **p. 28**.
  - **Corollaries 14–17: p. 36**; **Corollary 19: p. 40**; **Corollary 21: p. 41**.
- **Corrections/status:** Wave-2 §3.5's claim that Theorem 5 concerns propositional theories is wrong (that is Theorem 6). Theorem 5 p. 29 is the event-structure package theorem. Journal page locators (4111–4159) were not read; use internal/arXiv pages or fetch the ScienceDirect version before citing journal pages. No "forcing-order theorem" named as such was found in the sections read; J1's Thm 3.3 should be re-checked against Theorem 2 / §4 rather than cited as a vGP theorem without a specific number.

---

## 2. Acyclic database schemes (BFMY)

### 2.1 Beeri, Fagin, Maier, Yannakakis (1983) — **P**

- **Citation:** C. Beeri, R. Fagin, D. Maier, M. Yannakakis, "On the desirability of acyclic database schemes", *Journal of the ACM* **30**(3) (1983) 479–513. **DOI: `10.1145/2402.322389`** (verified in ACM/IBM/HUJI metadata). URL read: `http://cse.unl.edu/~choueiry/Documents/Beeri-JACM-1983.pdf` (35 pp., journal pagination).
- **DOI correction:** `10.1145/322374.322380` is D. Brand and P. Zafiropulo, "On communicating finite-state machines", JACM 30(2):323–342 (different paper). Do not use it for BFMY.
- **Verified locators:**
  - **Condition 3.7 (pairwise consistent ⇒ globally consistent): p. 485**.
  - **Triangle counterexample: p. 485** — three relations in Figure 4 over attributes `AB`, `BC`, `AC`; pairwise consistent but not globally consistent (text immediately before Condition 3.7). The caption/label "Figure 4" is not captured in text extraction; the passage identifies it.
  - Condition 3.10 (running intersection property): **p. 487**.
  - **Theorem 3.4: stated p. 488**, listing **12 equivalent conditions**: (1) acyclic hypergraph; (2) closed-acyclic; (3) chordal, conformal; (4) Graham's algorithm succeeds; (5) join dependency `⋈R` equivalent to a set of MVDs; (6) equivalent to a conflict-free set of MVDs; (7) every pairwise consistent database over `R` is globally consistent; (8) every database over `R` has a full reducer; (9) `R` has a join tree; (10) running intersection property; (11) monotone join expression; (12) monotone sequential join expression. Proof continues **pp. 488–492**.
- **Corrections:** Old "Thm 3.4 p. 492" is a proof page, not the statement. Old "Fig. 4 p. 486" is wrong; the passage is p. 485.

---

## 3. Sheaf-theoretic contextuality

### 3.1 Abramsky & Brandenburger (2011) — **P**

- **Citation:** S. Abramsky, A. Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality", *New Journal of Physics* **13** (2011) 113036. DOI: `10.1088/1367-2630/13/11/113036`. Version read: `arXiv:1102.0264v7` (29 Nov 2011, 33 pp.), URL `https://arxiv.org/pdf/1102.0264`.
- **Verified locators:**
  - **Proposition 3.1, p. 10**: existence of a global section ⇒ local (or non-contextual) deterministic hidden-variable model.
  - **Proposition 6.3, p. 20**: strongly contextual ⇔ maximally contextual.
  - **Proposition 6.4, p. 20**: probabilistic model maximally contextual ⇔ its associated CSP has no solution (Bell-type: maximally non-local ⇔ no solution).
  - **Proposition 7.1, p. 21**: GCD necessary condition (`gcd{|M(m)|} | |M|`) for a global section.
  - **Theorem 7.3, p. 23**: graph with `(n−d)`-connected complement has a faithful orthogonal co-representation in `R^d`; unrelated to contextuality.
  - **Theorem 8.1, pp. 23–24**: equivalent: (i) `e` has a realization by a factorizable hidden-variable model; (ii) `e` has a global section.
  - Proposition 5.9 (negative-probability local HV ⇔ no-signalling): search hit; not needed here.
- **Correction:** Do not call Theorem 7.3 the contextuality theorem; the central equivalence is Theorem 8.1.

### 3.2 Abramsky, Mansfield & Barbosa (2012) — **P**

- **Citation:** S. Abramsky, S. Mansfield, R. S. Barbosa, "The cohomology of non-locality and contextuality", *EPTCS* **95** (2012) 1–14. DOI: `10.4204/EPTCS.95.1`. Version read: `arXiv:1111.3620` (14 pp.), URL `https://arxiv.org/pdf/1111.3620`.
- **Verified locators:**
  - Abstract **p. 1** and §1 **pp. 1–2**: the non-vanishing cohomological obstruction is a **sufficient but not necessary** condition for contextuality.
  - §3: Proposition 3.1 **p. 3** (`δ^{q+1}∘δ^q = 0`); Proposition 3.2 **p. 4** (compatible families ↔ `Ȟ⁰(U,F)`); Proposition 3.3 **p. 4** (relative cohomology).
  - §4: Proposition 4.1 **p. 5**; Proposition 4.2 **pp. 5–6** (vanishing of `γ(s₁)` ⇔ existence of a compatible family extending `s₁`); Proposition 4.3 **p. 6** (possibilistic extendability ⇒ vanishing; not strongly contextual ⇒ vanishing for some section).
  - **§5 Hardy false positive, p. 6**: `r₁=s₁`, `r₂=s₆+s₇−s₈`, `r₃=s₁₁`, `r₄=s₁₅` satisfies Proposition 4.2 conditions, so `γ(s₁)=0`, while `s₁` lies in no compatible family in the support; explicit false positive.
  - **§8 Limitations and Further Directions, pp. 12–13**: cohomological condition sufficient but not necessary; Hardy is contextual but not strongly contextual; a strongly contextual model with a false positive exists but lacks symmetry/connectedness; **Conjecture 8.1 p. 13** (under symmetry/connectedness assumptions the obstruction would be complete for strong contextuality — conjecture only).
- **Status:** P; caveat is load-bearing and verified verbatim in §8.

---

## 4. Discreteness without symmetry breaking (BHS)

### 4.1 Bombelli, Henson & Sorkin (2009 / arXiv 2006) — **P**

- **Citation:** L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry breaking: a theorem", *Modern Physics Letters A* **24**(32) (2009) 2579–2587. DOI: `10.1142/S0217732309031958`.
- **Versions read:** `arXiv:gr-qc/0605006v1` (1 May 2006, 7 pp.), URL `https://arxiv.org/pdf/gr-qc/0605006`; 2009 author PDF (7 pp.), URL `https://perimeterinstitute.ca/personal/rsorkin/some.papers/121.sprinkling.pdf`.
- **Verified locators (both versions):**
  - Abstract **p. 1**: no equivariant measurable map from sprinklings to spacetime directions (even locally); no way to associate a finite-valency graph to a sprinkling consistently with Lorentz invariance.
  - **Theorem 1, p. 4**: for dimensions `n > 1`, there exists no measurable equivariant map `D: Ω → H` (`D∘Λ = Λ∘D` for all `Λ ∈ L₀`), where `Ω` = locally finite subsets of `M^n`, `H` = unit future timelike hyperboloid, Poisson measure `μ` invariant under `L₀`. Proof pushes `μ` forward to a Lorentz-invariant probability measure on `H` and contradicts non-compactness via disjoint boosts.
  - Proof is local at the origin; extensions listed in 2006 version **p. 5** (no partially defined map on a nonzero-measure domain; no timelike/spacelike direction; no finite set of directions/frame; no preferred location).
  - **Finite-valency graph:** stated as a prose corollary in §1 **p. 3** and conclusion **p. 6** in the 2009 version (2006 version also §2.1 **p. 5–6**). **No numbered Corollary exists** in either read version.
- **Scope caveats (verbatim, 2006 p. 5 / 2009 §1):** countably infinite sets of directions *can* be equivariantly associated (e.g. directions to future sprinkled points); hence the theorem does not exclude associating a causal set; boundary or curvature can supply directional information (2009 conclusion p. 6). Do not overread as "no Lorentz-invariant discrete geometry."

---

## 5. Distributed locality and anonymous networks

### 5.1 Linial (1992) — **P**

- **Citation:** N. Linial, "Locality in distributed graph algorithms", *SIAM Journal on Computing* **21**(1) (1992) 193–201. DOI: `10.1137/0221015`. URL read: `https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf` (9 pp., journal pagination).
- **Verified locators:**
  - Model: **pp. 193–194**.
  - **Theorem 2.1, p. 195**: synchronous algorithm finding a maximal independent set in a labeled `n`-cycle takes at least `½(log* n − 1)` time; 3-coloring the `n`-cycle takes at least `½(log* n − 3)`; same bounds for randomized algorithms.
  - **Theorem 2.2, p. 196**: 2-coloring a labeled `2n`-cycle requires at least `n − 1` time.
  - **Proposition 2.3, p. 197**: neighborhood-graph properties (`χ(N_t(G))` = least colors for time-`t` distributed coloring; nonincreasing in `t`; etc.).
  - **Theorem 3.1, p. 198**: rooted `d`-regular tree of radius `r`, time `≤ r`, cannot be colored below the stated lower bound (extraction formula garbled; do not quote the exact expression without re-reading a clean PDF); holds for randomized algorithms.
  - **Theorem 4.2, p. 200**: labeled graph order `n`, max degree `Δ`, `O(Δ²)` colors in `O(log* n)` time.
- **Status:** P; page map matches the Wave-1 D2/H3 entries.

### 5.2 Krebs & Verbitsky (2015) — **P**

- **Citation:** A. Krebs, O. Verbitsky, "Universal covers, color refinement, and two-variable counting logic: Lower bounds for the depth", LICS 2015, pp. **689–700**, DOI `10.1109/LICS.2015.69` (verified via IEEE/Computer Society metadata). Version read: `arXiv:1407.3175v2` (29 Jan 2015, 25 pp.), URL `https://arxiv.org/pdf/1407.3175`.
- **Verified locators:**
  - Abstract **p. 1**: `T(n) = (2 − o(1))n`, answering Norris's question whether `T(n) ≤ n` negatively.
  - **Theorem 3.2, p. 11**: for each `n`, there are `n`-vertex graphs `G, H` whose universal covers `U, W` contain vertices `x, y` with `U^i_x ≅ W^i_y` for all `i ≤ 2n − 16√n`, while `U_x ≇ W_y`.
  - Proof computation **p. 12** (not p. 11): `r = 2n − 14t − 14 > 2n − 16√n`.
  - **Corollary 3.6, p. 16**: `n`-vertex disjoint `G, H` with `Stab(G ∪ H) = (2 − o(1))n`.
  - Relation to `n − 1`: §1/§2 discuss Norris's bound (p. 4 mentions `n − 1` in the port-numbered graph literature); the exact `T(n) ≤ n` question and negative answer are in abstract p. 1.
- **Status:** P; LICS pagination from metadata, arXiv pagination from full read.

---

## 6. Cowen constraint compactness

### 6.1 Cowen (1998) — **P**

- **Citation:** R. Cowen, "A compactness theorem for infinite constraint satisfaction", *Reports on Mathematical Logic* **32** (1998) 97–107. URL read: `https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf` (11 pp., journal pagination printed).
- **Verified locators:**
  - Abstract **p. 97**: CCT proved equivalent to BPI (Boolean Prime Ideal Theorem); restricted versions explored.
  - **Theorem 3.1 (CCT), p. 99**: for relations `R_i(x_{i1},…,x_{ik_i})` on `D`, "the variables range over finite subsets of `D`"; if every finite `W ⊂ I` is satisfiable, then the whole conjunction is satisfiable. **Theorem 3.2, p. 99** equivalent formulation.
  - **Theorem 3.4, p. 100**: BPI ⇒ CCT in ZF.
  - **Theorem 3.5, p. 101**: CCT ⇒ BPI in ZF even for (a) binary relations with 3 values or (b) ternary relations with 2 values.
  - **Theorem 3.6, p. 101**: binary 2-valued restriction is weaker than BPI in ZF (2-SAT).
- **Caveat:** Transcribe Cowen's literal wording ("variables range over finite subsets of `D`"); Wave-2 T7's gloss "finite domains" should not be attributed to Cowen unless the intended domain reading is stated. The ZF/BPI qualification is real and verified.

---

## 7. Indefinite causal order and classical non-causality

### 7.1 Oreshkov, Costa & Brukner (2012) — **P**

- **Citation:** O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal order", *Nature Communications* **3**:1092 (2012). DOI: `10.1038/ncomms2076`. Version read: `arXiv:1105.4464v3` (14 Feb 2013, 13 pp.), URL `https://arxiv.org/pdf/1105.4464`.
- **Verified locators:**
  - Task and causal inequality: eq. (1) **p. 2**; `p_succ ≤ 3/4` eq. (2) **p. 2** under assumptions CS (causal structure), FC (free choice), CL (closed laboratories), stated **p. 2**.
  - Process matrix conditions eqs. (4)–(5): **p. 4**; causally separable processes eq. (6): **p. 4**; eq. (3) `P = Tr[W(M⊗M)]`: **p. 3**.
  - Nonseparable process eq. (7): **p. 5**; `p_succ = (2+√2)/4 > 3/4` eq. (8): **p. 5**.
  - "Classical processes are causally separable": **p. 5** (bipartite classical limit).
  - **Appendix A, "Formal derivation of the causal inequality", p. 6**: causal structure = set of event locations equipped with a partial order (reflexive, transitive, antisymmetric; no causal loops).
- **Version conflict:** only Appendix A heading found in arXiv v3. Wave-1/T9 references to "Appendix B/E/F" and "classical processes p. 5/Appendix F" are **not verified** in this version. Fetch the published Nature Communications article/Supplementary before citing those appendices. The multipartite classical statement is *not* in this paper; use Baumeler–Wolf.

### 7.2 Baumeler & Wolf (2016) — **P**

- **Citation:** Ä. Baumeler, S. Wolf, "The space of logically consistent classical processes without causal order", *New Journal of Physics* **18** (2016) 013036. DOI: `10.1088/1367-2630/18/1/013036`. Version read: `arXiv:1507.01714v2` (15 Jan 2016, 14 pp.), URL `https://arxiv.org/pdf/1507.01714`.
- **Verified locators:**
  - Abstract/introduction **p. 1**: for three parties or more, the set of logically consistent classical processes without predefined causal order is larger than the set achievable in a predefined ordering; represented as a polytope.
  - Definition 3 (logical consistency): **p. 3**; **Theorem 1, p. 3** (environment must be a stochastic process `P_{I|O}`); **Corollary 1, p. 4**; **Theorem 2, p. 5** (total probability); **Theorem 3, p. 5** (non-negative probabilities); §II.D **p. 5** (classical limit equivalence).
- **Status:** P; supports Wave-3 T8's correction that for ≥3 parties a diagonal classical process can be noncausal.

---

## 8. Open-endedness / generativity definitions

### 8.1 Hughes et al. (2024) — **P** (position paper; definition, not theorem)

- **Citation:** E. Hughes, M. Dennis, J. Parker-Holder, F. Behbahani, A. Mavalankar, Y. Shi, T. Schaul, T. Rocktäschel, "Position: Open-Endedness is Essential for Artificial Superhuman Intelligence", *ICML 2024*, PMLR **235**:20597–20616; arXiv:2406.04268. URL read: `https://raw.githubusercontent.com/mlresearch/v235/main/assets/hughes24a/hughes24a.pdf` (20 pp.; PMLR page range verified via PMLR metadata).
- **Verified locators (PDF internal pages; proceedings pp. = 20596 + internal page):**
  - Position-paper status: **p. 1 abstract/introduction**.
  - **§2.1 Formal Definition, internal pp. 2–3** (= PMLR pp. 20598–20599): "From the perspective of an observer, a system is open-ended if and only if the sequence of artifacts it produces is both novel and learnable."
  - Novelty inequality (p. 3): `∀t, ∀T>t, ∃T′>T : E[ℓ(t,T′)] > E[ℓ(t,T)]`.
  - Learnability inequality (p. 3): `∀T, ∀t<T, ∀T>t′>t : E[ℓ(t′,T)] < E[ℓ(t,T)]`.
  - Observer/model/loss dependence and noisy-TV discussion: **p. 3**; observer types **p. 4**.
- **Qualification:** position paper; supplies an observer-relative definition, not an intrinsic fabric criterion or theorem. Do not cite as proving any generativity necessity claim.

### 8.2 Banzhaf et al. (2016) — **P**

- **Citation:** W. Banzhaf et al., "Defining and simulating open-ended novelty: requirements, guidelines, and challenges", *Theory in Biosciences* **135** (2016) 131–161. DOI: `10.1007/s12064-016-0229-7`. URL read: `https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf` (31 pp., journal pagination printed; PDF p. 1 = journal p. 131).
- **Verified locators:**
  - **p. 141**: "Open-endedness is the continual generation of novelty"; novelty/OE is relative to a model and meta-model; Type-0 variation.
  - **pp. 141–142**: Type-1 innovation (novelty that changes the model; begins p. 141, continues p. 142); **p. 142**: Type-2 emergence (novelty that changes the meta-model).
  - **p. 143**: "Open-ended system: a system with the ability to continually produce open-ended events"; "A continual production of novelty would require physical systems that are unbounded in space, time, and combinatorial possibilities."
  - **p. 144**: "one can conjecture that a finite discrete system cannot be theoretically open-ended" — **explicitly a conjecture**, not a theorem.

### 8.3 Adams, Zenil, Davies & Walker (2017) — **P** (arXiv version)

- **Citation:** A. Adams, H. Zenil, P. C. W. Davies, S. I. Walker, "Formal Definitions of Unbounded Evolution and Innovation Reveal Universal Mechanisms for Open-Ended Evolution in Dynamical Systems", *Scientific Reports* **7** (2017) 997. DOI: `10.1038/s41598-017-00810-8`. Version read: `arXiv:1607.01750v2` (6 Jul 2016, 37 pp.), URL `https://arxiv.org/pdf/1607.01750`.
- **Verified locators:**
  - **Definition 1 (Unbounded evolution, UE), p. 3**: system `U` decomposed into interacting subsystems `o` and `e`; exists recurrence time such that state- or rule-trajectory of `o` is non-repeating for `t_r > t_P` (Poincaré recurrence time of an equivalent isolated system).
  - **Definition 2 (Innovation, INN), p. 3**: exists recurrence time such that the state-trajectory is not contained in the set of all possible state trajectories of an equivalent isolated (non-perturbed) system.
  - Published 2017 version (Scientific Reports 7:997): definitions confirmed in metadata/search; use article number, not page numbers.
- **Status:** P for arXiv v2; published version metadata + definition text matched, not article-paginated.

---

## 9. Guardrails from this pass

1. Use the corrected DOIs: BFMY `10.1145/2402.322389`; KV `10.1109/LICS.2015.69`; Baumeler–Wolf `10.1088/1367-2630/18/1/013036`; BHS `10.1142/S0217732309031958`; AB `10.1088/1367-2630/13/11/113036`; AMB `10.4204/EPTCS.95.1`; OCB `10.1038/ncomms2076`; Linial `10.1137/0221015`; vGP `10.1016/j.tcs.2009.06.014`; Winskel `10.1007/3-540-17906-2_31`; Banzhaf `10.1007/s12064-016-0229-7`; Adams `10.1038/s41598-017-00810-8`.
2. Cite Winskel parallel switch as **Example 1.1.7 p. 328**, never Example 1.2.2.
3. Cite vGP Theorem 5 (p. 29) for event-structure property packages and Theorem 6 (p. 30) for propositional theories; cite arXiv v1/internal pages and label the version.
4. Cite BFMY Theorem 3.4 at **p. 488**, Condition 3.7 and Figure 4 at **p. 485**.
5. Cite AB **Theorem 8.1 pp. 23–24** for factorizable HV ⇔ global section; **Prop 6.4 p. 20** for maximal contextuality ⇔ CSP unsat; do not cite Theorem 7.3 for contextuality.
6. Cite AMB as **sufficient but not necessary**; Hardy false positive §5 p. 6; limitations §8 pp. 12–13.
7. Cite BHS Theorem 1 **p. 4**; describe finite-valency graph as an unnumbered prose corollary (2006 §1 p. 3, §2.1 pp. 5–6; 2009 §1 p. 3, conclusion p. 6), and preserve the authors' scope restrictions (full `M^n`, measurable equivariant, sprinklings only).
8. Cite Krebs–Verbitsky **Theorem 3.2 p. 11** with exact bound `2n − 16√n`; LICS pp. 689–700, DOI `10.1109/LICS.2015.69`.
9. Cite OCB only the verified arXiv v3 locations; do not cite Appendices B/E/F until the published version is read.
10. Cite Hughes et al. as a **position paper** and observer-relative definition; cite Banzhaf p. 144 as **conjecture**; cite Adams Definitions 1–2 as definitions only.
11. Unresolved/not verified in this pass (do **not** upgrade): Malament 1977; HKM 1976; Squier/SOK; von Neumann 1966; Atserias–Kolaitis versions; YK96/BV01 journal pagination; vGP journal page map; OCB published appendices; vGP "forcing-order theorem"; BHS journal internal page numbers.
