# T8 — Factorization Invariants under Bounded Interfaces: an Infinite Lossless-Premium Family, Box-Nerve Obstruction, and Cover/Partition Separation

*Wave-4 Theory lane T8. Read in full: `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/wave4/WAVE4_BRIEF.md`, Wave-3 `T7_factorization_invariants.md`, Wave-2 `T9_compatibility_geometry.md`. Timeboxed pass (18 min). One file written; no commit.*

## 0. Orientation record

1. **Conceptual question.** `DIRECTION.md` asks which global structures are compatible with given local computational relationships and whether any boundary/invariant survives re-description. T7 left open: (a) an infinite family of operational specs with unbounded minimal-resource lossless premium, (b) an exact lower/upper obstruction for it, (c) whether H¹ refines join loss. This note supplies an exact infinite *charted-refinement* family with unbounded premium, an exact nerve/cover/partition obstruction theory, and sharp separations from T3 conflict order, prime multiplicity and Čech H¹.
2. **Alternatives/assumptions.** Premium could be (i) zero in every natural cost model, (ii) finite only for static incidence, (iii) genuinely unbounded in a refinement model; H¹ could (a) refine join loss or (b) be blind except for cycles. Assumptions: finite two-component relations \(E\subseteq S_1\times S_2\), functional chartings \(\rho:R\to Q\), role duplication permitted only where stated. No clock, metric, geometry or dynamics assumed.
3. **Advance/boundary/failure.** Advance: exact overlap–nerve identity and component count criterion (§1.2), exact cover-vs-partition threshold for lossless charting (§1.3), an infinite family \(E_m\) with exact join loss and unbounded minimal-resource lossless premium (Theorem 3), and an exact separation from T3 invariants/H¹ (§1.5). Boundary: the family lives in the *static charted-refinement class*; lifting to Round-34 deterministic all-shared-action transition specs remains open (§2). Failure: reading the premium as a dynamical, causal or geometric resource.
4. **No proxy progress.** The deliverable is an exact theorem plus a proved obstruction and a sharp family, not a count of searched layouts.
5. **Unresolved.** Operational transition lift; exact Pareto curve for general \(Q\); non-functional/partial-participation cases.

---

## 1. Exact definitions and theorems

### 1.1 Charted functional realizations and join loss

Let \(E\subseteq S_1\times S_2\) be nonempty finite and \(\rho:E\to Q\) surjective a **functional charting**; \(E_q:=\rho^{-1}(q)\), \(A_q:=\pi_1(E_q)\), \(B_q:=\pi_2(E_q)\). Define boxes \(\mathbf B_q:=A_q\times B_q\), \(R:=E\), \(U:=\bigcup_q \mathbf B_q\), \(\mathrm{mult}(x):=|\{q:x\in \mathbf B_q\}|\), and the **box-nerve** \(N(\rho)\): vertices \(Q\), simplex \(\sigma\subseteq Q\) iff \(\bigcap_{q\in\sigma}\mathbf B_q\ne\varnothing\). Let \(c(N)\) be the number of connected components of the 1-skeleton. Losslessness is T7/T9's \(E_q=A_q\times B_q\) for all \(q\).

**Theorem 1 (overlap–nerve identity and inequality).**
\[
L_1^{\mathrm{cov}}(E)=\sum_{q\in Q}\bigl(|A_q||B_q|-|E_q|\bigr)=\sum_{x\in U}\bigl(\mathrm{mult}(x)-1\bigr)+|U\setminus R|
=\sum_{q}|A_q||B_q|-|R|.
\]
Consequently
\[
\boxed{\ L_1^{\mathrm{cov}}(E)\ \ge\ |Q|-c(N)+|U\setminus R|,\ }
\]
and **\((\rho\text{ is lossless})\iff |U\setminus R|=0\ \text{and}\ c(N)=|Q|\)** (boxes pairwise disjoint and union equal to \(R\)).

*Proof.* \(J_1(E_q)=A_q\times B_q\) and \(E_q\) partition \(R\), giving the first and last equalities. Reordering boxes along a spanning forest of the 1-skeleton, each new box in a component meets the earlier union in at least one point (its tree parent's box), so the overlap excess \(\sum_x(\mathrm{mult}(x)-1)\) is at least \(|Q|-c(N)\); adding \(|U\setminus R|\) gives the bound. Equality in the bound holds iff every added box meets the previous union in exactly one point. Losslessness is \(E_q=\mathbf B_q\) for all \(q\), equivalent to \(U=R\) and \(\mathbf B_q\cap\mathbf B_{q'}=\varnothing\) for \(q\ne q'\). ∎

**Corollary 1 (homological reading).** (i) \(H^1(N;\mathbb Z)\ne0\) implies \(N\) has a cyclic component, hence \(c(N)\le |Q|-2\), hence \(L_1^{\mathrm{cov}}\ge2\): nonzero \(H^1\) is a **sufficient but far from necessary** certificate of join loss. (ii) \(H^1=0\) does not imply losslessness, and \(c(N)=|Q|\) does not imply it either; the exact topological datum is \(c(N)\), jointly with the unreachable defect \(|U\setminus R|\), not \(H^1\). (iii) For \(k=2\) component covers the Čech \(H^1\) of T7 Prop. 3 is identically zero, while the present \(N(\rho)\) is a cover of \(U\) by the \(Q\) boxes and can be a full simplex (contractible) with \(L_1>0\) (§1.4).

**Three exact witnesses.**
- *Cyclic nerve:* \(C_1=\{a_1,a_2\}\times\{b_1,b_2\}\), \(C_2=\{a_2,a_3\}\times\{b_2,b_3\}\), \(C_3=\{a_3,a_1\}\times\{b_3,b_1\}\). Pairwise intersections are \(\{ (a_2,b_2)\},\{(a_3,b_3)\},\{(a_1,b_1)\}\); triple intersection empty. \(N\) is a 3-cycle, \(H^1=\mathbb Z\), \(c(N)=1\), \(U\) is the full \(3\times3\) product (\(|U|=9\)), \(L_1=12-9=3\ge 3-1=2\). Here the *unstratified* relation is a box (\(L_1(U)=0\)) while chart-wise loss is 3.
- *Acyclic overlap:* \(D_1=\{a_1,a_2\}\times\{b_1,b_2\}\), \(D_2=\{a_2,a_3\}\times\{b_2,b_3\}\). \(N\) is an edge, \(H^1=0\), \(c=1\), \(L_1=8-7=1\), with equality in Theorem 1. This is the \(m=2\) member of §1.4.
- *Disjoint boxes, unreachable support pair:* \(E_1=\{(a_1,b_1)\}\), \(A_1=\{a_1,a_2\},B_1=\{b_1\}\); \(E_2=\{(a_2,b_2)\}\), \(A_2=\{a_2\},B_2=\{b_2\}\). \(\mathbf B_1\cap\mathbf B_2=\varnothing\), \(c(N)=2=|Q|\), \(H^1=0\), yet \((a_2,b_1)\in U\setminus R\); \(L_1=|U\setminus R|=1\). Losslessness fails by (L2) of T7 Lemma 2.

### 1.2 Biclique cover vs biclique partition; exact lossless-chart thresholds

For \(E\subseteq S_1\times S_2\):
- \(\beta(E):=\) minimum number of boxes \(A\times B\subseteq E\) whose union is \(E\) (biclique cover number / Boolean rank; T9/T7's box-cover number);
- \(\mathrm{bp}(E):=\) minimum number of pairwise disjoint boxes \(\subseteq E\) whose union is \(E\) (biclique partition number).

Both are invariant under row/column bijections, component swap and arbitrary re-charting; both depend on the declared two-component factorization. Always \(\beta(E)\le\mathrm{bp}(E)\).

**Theorem 2 (thresholds).**
1. *(Free role duplication.)* The minimum number of charts \(Q\) of a lossless functional realization of observable relation \(E\), where observed roles may be duplicated into hidden copies, is exactly \(\beta(E)\). Moreover, from a \(\beta\)-box cover \(\{A_q\times B_q\}\) one obtains a lossless realization with \(Q=\beta(E)\) charts by taking copy sets \(S_1'=\{(s,q):s\in A_q\}\), \(S_2'=\{(t,q):t\in B_q\}\), boxes \(\{(s,q):s\in A_q\}\times\{(t,q):t\in B_q\}\) (pairwise disjoint), projecting copies to observed roles. Conversely, projecting the disjoint boxes of any lossless realization yields a box cover of \(E\) of size \(|Q|\).
2. *(Fixed role alphabet, no duplication.)* A lossless functional charting of \(E\) with \(Q\) charts exists iff \(E\) is a disjoint union of \(Q\) boxes; the minimum such \(Q\) is \(\mathrm{bp}(E)\).
3. *(Bounded-arity class.)* For parity \(E_n\) and the T7 interface class \(\mathcal I(A,K)\), \(\beta_{\mathcal I}(E_n)=\mathrm{bp}_{\mathcal I}(E_n)=2^{\lceil n/A\rceil-1}\to\infty\): on every \(m\)-block presentation the maximal boxes are the \(2^{m-1}\) parity-profile boxes and partition the relation, so cover and partition numbers coincide there; on general relations they separate strictly (Theorem 3). Thus the T7 parity invariant is simultaneously an exact lossless-chart threshold.

### 1.3 The star-of-corners family \(E_m\): exact invariants and unbounded lossless premium

For \(m\ge1\) let \(S_1=S_2=\{a_0,a_1,\dots,a_m\}\) (copy labels suppressed) and
\[
E_m\ :=\ \{(a_0,a_0)\}\ \cup\ \bigcup_{i=1}^{m}\{(a_0,a_i),(a_i,a_0),(a_i,a_i)\}.
\]
Thus \(|E_m|=3m+1\), each block \(i\) is a \(2\times2\) corner \(B_i\setminus\{(a_0,a_0)\}\) with
\[
B_i:=\{a_0,a_i\}\times\{a_0,a_i\}.
\]

**Theorem 3 (star-of-corners).** For every \(m\ge1\):
1. \(\beta(E_m)=m\), with \(\mathrm{bp}(E_m)=m+1\).
2. The unique \(m\)-box cover of \(E_m\) is \(\{B_1,\dots,B_m\}\); these boxes pairwise intersect exactly in the center \(c=(a_0,a_0)\), and the box-nerve \(N\) is the full \((m-1)\)-simplex: \(H^1(N)=0\), \(c(N)=1\).
3. Unstratified \(\operatorname{ord}(E_m)=2\) and \(L_1(E_m)=(m+1)^2-(3m+1)=m(m-1)\to\infty\). For the minimal \(m\)-chart corner realization (one corner per chart, center assigned to chart 1), \(\operatorname{ord}=2\), \(L_1^{\mathrm{cov}}=m-1\), and the unreachable center pair has support-intersection multiplicity \(m\), realizing equality in Theorem 1.
4. *(Premium.)* In the static charted-refinement class — observable \(E_m\), fixed chart count \(Q=m\), state duplication permitted, cost = peak local alphabet \(\max(|S_1'|,|S_2'|)\) or total \(|S_1'|+|S_2'|\) — the least unrestricted profile is \((m+1,m+1)\) (peak \(m+1\), total \(2m+2\)), while every lossless realization at \(Q=m\) has
\[
|S_1'|\ge m+r,\quad |S_2'|\ge m+s,\quad rs\ge m,\qquad r,s\in\mathbb Z_{\ge1},
\]
and the bounds are attained by assigning charts to distinct pairs \((r_i,s_i)\in[r]\times[s]\) with \(A'_i=\{a_0^{(r_i)},a_i\}\), \(B'_i=\{b_0^{(s_i)},a_i\}\). Hence
\[
\boxed{\ \min_{\text{lossless},\,Q=m}\max(|S_1'|,|S_2'|)=m+\lceil\sqrt m\rceil,\qquad
\min_{\text{lossless},\,Q=m}(|S_1'|+|S_2'|)=2m+\min_{r\ge1}\bigl(r+\lceil m/r\rceil\bigr).\ }
\]
Therefore the minimal-resource lossless peak premium is \(\lceil\sqrt m\rceil-1\to\infty\) (total-state premium \(\min_r(r+\lceil m/r\rceil)-2\sim 2\sqrt m-2\)), while at \(Q\ge m+1\) the premium collapses to \(0\) (the row partition \(\{a_0\}\times\{a_0,\dots,a_m\}\), \(\{a_i\}\times\{a_0,a_i\}\) gives \(m+1\) disjoint boxes at peak \(m+1\)). The exact static Pareto frontier is two points: \((Q=m,\ \text{peak }m+\lceil\sqrt m\rceil)\) and \((Q\ge m+1,\ \text{peak }m+1)\).

*Proof.* (1) The diagonal pairs \((a_i,a_i)\), \(1\le i\le m\), form a fooling set: for \(i\ne j\), \((a_i,a_j)\notin E_m\), so no box inside \(E_m\) contains two of them; hence \(\beta\ge m\). The boxes \(B_1,\dots,B_m\) cover \(E_m\), so \(\beta=m\). The row partition above gives \(\mathrm{bp}\le m+1\); \(\mathrm{bp}=m\) would be an \(m\)-box cover, hence the unique cover \(B_i\), but the \(B_i\) all contain \(c\) and are not pairwise disjoint, so \(\mathrm{bp}\ge m+1\). (2) In any \(m\)-cover each box contains exactly one diagonal. The pair \((a_0,a_i)\) cannot lie in the box containing diagonal \(j\ne i\), since that box would also contain \((a_j,a_i)\notin E_m\); hence it lies in the box of diagonal \(i\), which likewise contains \((a_i,a_0)\), \(c\), and therefore equals \(B_i\). All intersections \(B_i\cap B_j=\{c\}\); any finite intersection of the \(B_i\) contains \(c\), so the nerve is a full simplex. (3) For two coordinates \(J_2=E\) always; \(J_1(E_m)=S_1\times S_2\) because both projections are full, so \(\operatorname{ord}=2\) and \(L_1=m(m-1)\). Chart-wise loss \(=\sum_q(|A_q||B_q|-|E_q|)=0+(m-1)\cdot1=m-1\); pair \(c\) is in every box (support intersection multiplicity \(m\)) and in exactly one fiber, so Theorem 1 gives \(c(N)=1\), \(|Q|-c(N)=m-1\). (4) Any realization of \(E_m\) projects onto both observed alphabets, so \(|S_1'|,|S_2'|\ge m+1\), attained with identity roles and the \(m\)-corner charting. Any lossless realization with \(Q=m=\beta(E_m)\) projects to an \(m\)-box cover, hence by (2) its boxes project onto \(B_1,\dots,B_m\) in some order. Box \(i\) contains lifts of \(c\) and of \((a_i,a_i)\); write its center copy pair as \((\sigma_i(a_0),\tau_i(a_0))\). Since the lifted boxes are pairwise disjoint, the \(m\) ordered pairs \((\sigma_i(a_0),\tau_i(a_0))\) are distinct, so \(rs\ge m\) where \(r,s\) are the numbers of distinct copies of \(a_0\) on the two sides. Each row \(a_i\) and column \(a_i\), \(1\le i\le m\), requires a distinct observed copy, giving |S_1'|\ge m+r, \(|S_2'|\ge m+s\) (at least one copy each of the \(m\) unique roles plus the center copies). Minimizing \(\max(r,s)\) subject to \(rs\ge m\) gives \(r=s=\lceil\sqrt m\rceil\) (and \(r+s\) is minimized by \(r=\lceil\sqrt m\rceil\) or \(\lfloor\sqrt m\rfloor\) with \(s=\lceil m/r\rceil\)). Achievability: distinct index pairs \((r_i,s_i)\) exist because \(rs\ge m\); set \(A'_i=\{a_0^{(r_i)},a_i\}\), \(B'_i=\{a_0^{(s_i)},a_i\}\); the boxes are pairwise disjoint since their \(a_0\)-copy pairs differ, project onto \(B_i\), are rectangles, and their union projects onto \(E_m\). ∎

**Remarks.** For \(m=2\), \(E_2\) is the 7-point union of two overlapping \(2\times2\) boxes discovered independently above; Theorem 3 gives \(\beta=2<\mathrm{bp}=3\), \(L_1(E_2)=2\), chart-wise loss \(1\), and a \(+1\) peak premium, with the exact \(\beta=2<\mathrm{bp}=3\) separation. The family has unbounded join loss and unbounded *minimal-resource* lossless premium in a precisely declared static refinement model. The role-preserving counting lower bound \(rs\ge m\) is exactly T7 §2.4's conditional \(pq\ge r\) applied to center multiplicity \(r=m\), here proved *unconditional* within the declared class because the observable fixes \(E_m\) and the chart count is minimal.

**Verification.** A Python brute-force enumeration of all boxes contained in \(E_m\) and exact set-cover / disjoint-partition dynamic programs gives for \(m=2,3,4\): \(|E_m|=7,10,13\); \(\beta(E_m)=2,3,4\); \(\mathrm{bp}(E_m)=3,4,5\); \(L_1(E_m)=2,6,12=m(m-1)\). This confirms Theorem 3(1)–(3) for those cases; the general proof is by hand.

### 1.4 What the family does to H¹, conflict order, prime multiplicity

- **H¹:** For every \(m\), the box-nerve of the unique minimal cover is a full simplex; \(H^1(N)=0\), \(c(N)=1\). Thus unbounded join loss and unbounded lossless premium coexist with trivial \(H^1\), whereas a 3-cycle nerve has \(H^1=\mathbb Z\) and \(L_1=3\). H¹ is not a refinement of join loss; the exact general inequality \(L_1^{\mathrm{cov}}\ge |Q|-c(N)+|U\setminus R|\) shows join loss is controlled by component count/cardinality (overlap multiplicity), not cohomology.
- **T3 conflict order:** \(E_m\subseteq S_1\times S_2\) has two coordinates; its literal configuration family is a simplicial complex on occurring literals. Since \(E_m\) is not a full product (for \(m\ge2\), \((a_i,a_j)\notin E_m\) for \(i\ne j\ge1\)), the minimal non-face \(\{(a_i),(a_j)\}\) has size 2, so \(\rho(K(E_m))=2\) for all \(m\), while \(L_1(E_m)=m(m-1)\) and the premium \(\lceil\sqrt m\rceil-1\) are unbounded.
- **T3 prime multiplicity:** \(\pi_1(E_m)=S_1,\pi_2(E_m)=S_2\); every occurring literal is already a singleton configuration, so \(p(e)=1\) for all literals, for all \(m\).

Thus conflict order, prime multiplicity and H¹ are all constant/trivial across \(E_m\) while join loss and lossless premium diverge. None tracks the compatibility obstruction.

---

## 2. Status of the operational Round-34 premium and exact obstruction

1. **What is proved.** An exact infinite family (Theorem 3) of two-component *observable relations* with a fixed minimal chart count \(Q=\beta(E_m)\) and an exactly computed unbounded minimal-resource lossless premium, in the static charted-refinement class where hidden state/role duplication is permitted and observable role projections are fixed. The exact cost trade-off is: \(Q=m\) forces peak \(m+\lceil\sqrt m\rceil\); allowing \(Q=m+1=\mathrm{bp}(E_m)\) gives peak \(m+1\) (zero premium).
2. **What is *not* claimed.** This is not yet a family of Round-34-type deterministic all-shared-action *transition/output* specs. In that operational class the observable is the transition/mask/output table, not the full relation \(E_m\), so a minimal-profile realization is free to alter the reachable incidence (as the certified Round-34 \((6,3)\) witness altered 9 reachable pairs to 8). The star family's obstruction is unconditional only when the observable pins the relation \(E_m\) and the chart count \(m\).
3. **Exact lift condition (open).** A transition spec on the two local state sets \(\{0,\dots,m\}\) must (i) at any realization of peak \(\le m+1\) force the chart fibers to be the corners \(E_m\setminus\{c\}\) up to the center, so that the unique \(m\)-cover \(B_i\) is forced and no incidence change is available, and (ii) admit a lossless realization at peak \(m+\lceil\sqrt m\rceil\) (or at \(Q=m+1\), peak \(m+1\)). Whether deterministic shared-action tables can pin (i) while preserving the observable behavior needed for (ii) is the remaining Wave-4 computational question. What is now proved is a *lower/upper obstruction*: any operational family whose minimal-profile incidence forces the star of corners has premium at least \(\lceil\sqrt m\rceil-1\), and the only ways a finite positive premium can exist are the static refinement regime above or a hidden-residual-state regime where charts are not observable; in the strict observable-incidence class the premium is \(0\) or \(+\infty\) (Theorem 2: fixed-role losslessness exists iff \(E\) is a disjoint union of boxes, requiring \(Q\ge\mathrm{bp}(E)\), while free chart refinement to singletons gives zero alphabet premium).

---

## 3. Evidence ledger

**Primary sources fetched/read in this pass (with exact locators):**
- R. Fagin (1977), *Multivalued Dependencies and a New Normal Form for Relational Databases*, ACM TODS 2(3):262–278, https://www.comp.nus.edu.sg/~lingtw/papers/fagin.pdf — fetched and read: **Theorem 1, p. 266** ("\(X\twoheadrightarrow Y\) holds for \(R(X,Y,Z)\) iff \(R\) is the join of its projections \(R_1(X,Y)\) and \(R_2(X,Z)\)"); **Proposition 3, p. 271** (tuple exchange: \((x,y,z),(x,y',z')\in R\Rightarrow (x,y',z),(x,y,z')\in R\)); multiway join dependency stated p. 267 as a consequence of Theorem 1 (generalized MVD \(X\twoheadrightarrow Y_1|\cdots|Y_k\) defined p. 266). This grounds T7's losslessness/MVD interpretation used in §1.1–1.2.
- D. J. Siewert (1994), *Biclique Covers and Partitions of Bipartite Graphs and Digraphs and Related Matrix Ranks of \(\{0,1\}\)-Matrices*, Univ. of Colorado Denver, https://digital.auraria.edu/downloads/99apd-h1h73/AA00002382_00001.pdf — fetched and read: **biclique cover number bc(G)** and **biclique partition number bp(G)** definitions, printed p. 4 (PDF p. 13); strict example \(bc(D)=2<bp(D)=3\) printed p. 5 (PDF p. 14); general comparison \(b(A)\le r_+(A)\), printed p. 14 (PDF p. 23). Terminology: bc = Boolean rank/box cover \(\beta\); bp = disjoint rectangle partition. The 7-point matrix \(E_2\) and the family \(E_m\) are verified here by independent enumeration, not taken from the thesis.
- Web searches (leads/corroboration): "biclique partition number biclique cover number Boolean rank strict separation matrix example"; "lossless join decomposition multivalued dependency Fagin 1977 tuple exchange join dependency theorem"; "Čech nerve cover H^1 box cover multiplicity overlap contextuality sheaf". Fagin and Siewert results above are from fetched primary PDFs, not snippets. Standard Čech/nerve definitions (nerve of a cover: a \(q\)-simplex is a tuple of cover elements with nonempty intersection) were corroborated from search results on Abramsky–Mansfield–Barbosa/Abramsky contextuality (e.g. arXiv:1102.0264 and arXiv:1502.03097); the nerve facts used in Theorem 1 are elementary and self-verified.

**Prior internal evidence used:** T7 Theorem A/Lemmas 1–2/Prop. 3; T9 §1.2 (E5), §3 (MVD/join separation); the Round-32/33/34 certificate numbers are cited only qualitatively (9→8 incidence change), as in T7.

**Derived in this pass [D]:** Theorem 1 and Corollary 1; Theorem 2; the family \(E_m\) and Theorem 3; the exact identity \(L_1^{\mathrm{cov}}=\sum_x(\mathrm{mult}(x)-1)+|U\setminus R|\); the \(m\)-family separation of \(\beta,\mathrm{bp},L_1,\rho,p,H^1\); the cost-model trichotomy (zero/infinite/finite-positive regimes).

**Novelty.** No novelty claimed for Bernoulli/Boolean rank, biclique cover/partition, MVD join theory, or Čech nerves. Candidate contributions: the exact overlap–nerve identity and \(c(N)\) criterion; packaging \(\beta\) as the free-duplication lossless-chart threshold and bp as the fixed-role threshold; the star-of-corners family with exact unbounded premium and exact Pareto frontier; the separation showing conflict order, prime multiplicity and H¹ are blind to it.

**Residual risks.**
- The unbounded-premium theorem is for the static charted-refinement class, not the Round-34 operational transition-table class; the lift condition is stated but not constructed. Do not cite it as a resolution of Round-34.
- \(\beta\)/bp and the premium are relative to the two-component factorization; merging components makes every relation a box. No absolute invariant is claimed.
- No physical/geometric/dynamical/generativity reading is asserted; the family is a static compatibility obstruction.
