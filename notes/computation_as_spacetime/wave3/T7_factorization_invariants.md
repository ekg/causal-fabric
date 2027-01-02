# T7 — Factorization Invariants under Admissible Interfaces, the Lossless Premium, and Join Loss vs Sheaf/Conflict Obstructions

*Wave-3 Theory lane T7. Read in full: `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md`, Wave-2 `T9_compatibility_geometry.md`, `L4_compatibility_obstructions.md`, `AUDIT_WAVE2.md`, `T3_conflict_obstruction.md`, and Wave-1 `C4-round32-34-spacetime.md`; inspected the certified Round-32/33/34 JSON certificates. Timeboxed pass stopped by steering before any new web searches or new executable family was built. No other files edited; no commit.*

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what a causal fabric must possess for coherent, extended, generative computation, and which global structures are compatible with given local computational relationships. T9 located the exact compatibility layer but left open: (a) whether a non-trivial factorization invariant exists once an admissible interface class is declared, (b) whether the Round-34 lossless premium extends to an analytic/infinite family, (c) whether sheaf cohomology refines the join defect \(J_1\setminus E\). This note addresses only those three compatibility-layer questions.
2. **Alternative explanations / competing formulations / assumptions.** (a) Factorization invariants are always presentation artifacts (one-block partition trivializes everything); (b) bounded interface classes restore canonical, nontrivial invariants; (c) the lossless premium is an artifact of one finite spec, or is driven by a quantitatively analysable support-overlap obstruction; (d) join loss is a cohomological obstruction, or is an MVD/4NF obstruction orthogonal to cohomology and to T3's conflict order and prime multiplicity. Assumptions: finite site/state sets, declared component factorization and cover, Boolean/relational description algebra, and—only in §2—the Round-34 finite two-component all-shared-action functional class. No global clock, metric, dimension, or spacetime is assumed.
3. **Advance / boundary / failure.** Advance: an exact, unbounded interface-class invariant for parity (Thm A), an exact support-intersection characterization of losslessness and an identity expressing the chart-wise join loss as support-overlap multiplicity (§2.1), and an exact dictionary separating join defect from T3 conflict order and prime multiplicity (§3.2). Boundary: unbounded premium in the full operational Round-34 class is **not** established (only reduced to an exact support-overlap condition); no absolute factorization-independent invariant exists; cohomology is shown invisible to the join defect. Failure: reading the interface-class minimum as an intrinsic fabric law, or reading the support-overlap identity as a dynamical/generative result.
4. **Avoiding proxy progress.** The deliverables are structural identities and an exact invariant with a proof, not counts of witnesses. No generativity predicate, geometry, or spacetime conclusion is drawn from static compatibility data; a non-box fiber is not generativity.
5. **Unresolved / redirection.** Infinite operational spec families with unbounded lossless premium remain open; the honest reduction in §2.4 says what a construction must exhibit. The interface-class invariant is relative to a declared arity/state bound—no absolute invariant exists (§1.3).

---

## 1. Non-trivial factorization invariants under admissible interface classes

### 1.1 Definitions

Let \(E\subseteq \prod_{i=1}^{n} S_i\) be a finite relation (the canonical roles are the \(n\) coordinates; \(S_i\) finite). For a partition \(\pi=\{B_1,\dots,B_m\}\) of \([n]\), let
\[
E^{\pi}\subseteq \prod_{j=1}^{m} S_{B_j},\qquad S_{B_j}:=\textstyle\prod_{i\in B_j} S_i,
\]
be the image of \(E\) under the coordinate grouping, with \(\pi\)'s **arity** \(\max_j |B_j|\). This is the *projection* of \(E\); we do not permit spontaneous new tuples. Per-block value bijections and reordering of blocks are permitted recodings; they map boxes to boxes and preserve \(J_r,\operatorname{ord},\beta\).

An **admissible interface class** is a nonempty family \(\mathcal I\) of partitions closed under block permutation (and, when stated, under per-block value bijection). We use the arity/component class
\[
\mathcal I(A,K)=\{\pi:\ \text{all blocks have } |B_j|\le A,\quad \#\text{blocks}\le K\}.
\]
Define, for a relation \(E\) and a class \(\mathcal I\),
\[
\operatorname{ord}_{\mathcal I}(E):=\min_{\pi\in\mathcal I}\operatorname{ord}(E^\pi),\qquad
\beta_{\mathcal I}(E):=\min_{\pi\in\mathcal I}\beta(E^\pi),
\]
where \(J_r,\operatorname{ord},\beta\) are T9's \(r\)-wise closure, gluing order and box-cover number. If \(\mathcal I=\varnothing\), set both to \(+\infty^{1}\). These are canonical once \(\mathcal I\) is declared; they are invariant under permutation of the canonical roles induced by a class-preserving relabeling, and under per-block value bijections (because boxes, projections and closures transport bijectively). They are **not** invariant under arbitrary change of the canonical role set—that is why the class must be declared.

The unrestricted class \(\mathcal I_{\mathrm{all}}\) (all partitions) gives \(\operatorname{ord}_{\mathcal I_{\mathrm{all}}}(E)=\beta_{\mathcal I_{\mathrm{all}}}(E)=1\) for every nonempty \(E\): the one-block partition makes \(E^\pi=E\) a box. This reproduces and generalizes T9's trivialization observation; no absolute invariant exists.

### 1.2 Theorem A (exact parity interface invariants)

Let \(E_n=\{x\in\{0,1\}^n:\sum_i x_i\equiv0\pmod 2\}\), \(n\ge2\). Fix \(1\le A\le n\) and \(K\ge\lceil n/A\rceil\) (if \(K<\lceil n/A\rceil\), \(\mathcal I(A,K)\) is empty for this \(n\)). Then
\[
\boxed{\ \operatorname{ord}_{\mathcal I(A,K)}(E_n)=\left\lceil \frac{n}{A}\right\rceil,\qquad
\beta_{\mathcal I(A,K)}(E_n)=2^{\lceil n/A\rceil-1}.\ }
\]

**Proof.** Let \(\pi\in\mathcal I(A,K)\) have block sizes \(a_1,\dots,a_m\) with \(\sum_j a_j=n\), \(a_j\le A\), \(m\le K\).

*(i) Induced relation.* Identify each block value \(v_j\in\{0,1\}^{a_j}\) with its parity \(p(v_j):=\sum_{i\in B_j}v_{j,i}\bmod 2\). Then
\[
E_n^\pi=\{(v_1,\dots,v_m):\ \textstyle\sum_j p(v_j)\equiv0\pmod2\}.
\]
For \(m\ge2\) every block projection is full: given any \(v_j\) on block \(j\), some choice of the other blocks makes the total parity even. Hence in every block both parities occur, and each parity class has \(2^{a_j-1}\) values.

*(ii) Boxes inside \(E_n^\pi\).* Let \(B=V_1\times\cdots\times V_m\subseteq E_n^\pi\) be a box. If some \(V_j\) contains values of both parities, fix all other coordinates; then two tuples in \(B\) have both even and odd total parity, contradicting \(B\subseteq E_n^\pi\). Hence every \(V_j\) lies in a single parity class \(p_j\), with \(|V_j|\le 2^{a_j-1}\). Therefore \(|B|\le\prod_j 2^{a_j-1}=2^{n-m}\).

*(iii) Exact box cover.* Conversely, for any choice of parities \(p_1,\dots,p_{m-1}\in\{0,1\}\) and \(p_m:=\sum_{j<m}p_j\bmod2\), the product of the \(m\) full parity classes \(V_j=\{v:p(v)=p_j\}\) is a box inside \(E_n^\pi\) of size \(2^{n-m}\). These \(2^{m-1}\) boxes are disjoint and cover \(E_n^\pi\), which has size \(2^{n-1}\). By (ii) no box covering can use fewer than \(2^{n-1}/2^{n-m}=2^{m-1}\) boxes. Hence \(\beta(E_n^\pi)=2^{m-1}\).

*(iv) Gluing order.* For \(r<m\), any choice of values on \(r\) blocks extends to an even-parity tuple by choosing the values of the remaining \(m-r\ge1\) blocks with prescribed parities (possible because both parities occur in each block). Hence \(J_r(E_n^\pi)=\prod_j\{0,1\}^{a_j}\), so \(J_r(E_n^\pi)\ne E_n^\pi\); and \(J_m(E_n^\pi)=E_n^\pi\). Thus \(\operatorname{ord}(E_n^\pi)=m\).

*(v) Minimization.* Both \(2^{m-1}\) and \(m\) are increasing in \(m\), and \(m\) ranges over \([\lceil n/A\rceil,\min(n,K)]\) (every such \(m\) is attained by splitting blocks of size \(\le A\)). The minimum is at \(m=\lceil n/A\rceil\). ∎

**Consequences.**

- For every fixed arity bound \(A\), \(\operatorname{ord}_{\mathcal I(A,K)}(E_n)=\lceil n/A\rceil\to\infty\) and \(\beta_{\mathcal I(A,K)}(E_n)=2^{\lceil n/A\rceil-1}\to\infty\) as \(n\to\infty\). A **bounded-arity interface class has an unbounded, exactly computable invariant**, and it is not a presentation artifact: it is invariant under all admissible re-factorizations (by minimization) and all local bijections.
- A fixed **local-state bound** \(B\) (each block's value set of size \(\le B\)) restricts block size to \(A\le\lfloor\log_2 B\rfloor\) for \(E_n\) (since block projections are full), giving \(\beta_{\mathcal I}=2^{\lceil n/\lfloor\log_2 B\rfloor\rceil-1}\to\infty\). So bounded local state does not trivialize the invariant either.
- The bound is load-bearing: at \(A=n\) (or \(K=1\)) both invariants collapse to \(1\). The answer to T9 open problem (a) is therefore: **no absolute invariant, but a canonical, non-trivial, unbounded class-relative invariant exists and is sharp on parity.**
- The same computation covers the single-corner relation \(E_5=\{(1,1),(1,2),(2,1)\}\subseteq\{1,2\}^2\): for \(A=1\), \(\operatorname{ord}=2,\beta=2\); for \(A=2\), \(\operatorname{ord}=1,\beta=1\). Its class-relative value changes exactly at the arity bound that merges the two components, illustrating that the invariant measures the interaction of the relation with the declared interface, not "correlation" in the fabric.

**Literature/novelty note.** Boolean rank / rectangle covering number and its fooling-set lower bound are standard (definition and provenance recorded in T9 §5 and L4 §3; Kolda–Bader was a search-level lead there, not theorem-verified). The parity box-cover computation is elementary and self-verified here; no novelty is claimed for the box-cover formula itself. The candidate contribution is packaging \(\min_{\pi\in\mathcal I}\beta(E^\pi)\) as the invariant that survives bounded re-factorization and computing it exactly.

---

## 2. Losslessness, support intersection, and the Round-34 premium

### 2.1 Exact support-intersection characterization (two components)

Fix a finite **functional charted realization**: finite \(Q,S_1,S_2\), reachable set \(R\subseteq S_1\times S_2\), chart map \(\rho:R\to Q\) (functional refinement). Set
\[
E_q:=\rho^{-1}(q),\qquad A_q:=\pi_1(E_q),\qquad B_q:=\pi_2(E_q),\qquad
X_s:=\{q\in Q:s\in A_q\},\qquad Y_t:=\{q\in Q:t\in B_q\}.
\]
Call the realization **lossless** if \(E_q=J_1(E_q)=A_q\times B_q\) for every \(q\in Q\). (This is T9's lossless condition; operational transition/guard constraints are extra and only enter at the end.)

**Lemma 1 (join-loss/multiplicity identity).** For every \(q\),
\[
J_1(E_q)\setminus E_q=\{(s,t)\in A_q\times B_q:\ (s,t)\notin R\ \text{or}\ \rho(s,t)\ne q\}.
\]
Summing over \(q\),
\[
\boxed{\ L_1^{\mathrm{cov}}(E):=\sum_{q\in Q}|J_1(E_q)\setminus E_q|
=\sum_{(s,t)\notin R}|X_s\cap Y_t|+\sum_{(s,t)\in R}\bigl(|X_s\cap Y_t|-1\bigr).\ }
\]

*Proof.* \(s\in A_q,t\in B_q\iff q\in X_s\cap Y_t\iff (s,t)\in A_q\times B_q\). For \((s,t)\in R\), \(\rho(s,t)\in X_s\cap Y_t\) because \((s,t)\in E_{\rho(s,t)}\). The difference \(A_q\times B_q\setminus\rho^{-1}(q)\) consists of pairs in the support product not assigned to \(q\), giving the first display; exchanging the sums gives the boxed identity. ∎

**Lemma 2 (lossless iff singleton intersections).** A functional charted realization is lossless iff:
- (L1) \(|X_s\cap Y_t|\le1\) for all \(s\in S_1,t\in S_2\); and
- (L2) whenever \(X_s\cap Y_t\ne\varnothing\), \((s,t)\in R\) and \(\rho(s,t)\) is the unique element of \(X_s\cap Y_t\).

*Proof.* (⇒) If \(E_q=A_q\times B_q\): for \((s,t)\in E_q\), \(q\in X_s\cap Y_t\); if also \(q'\in X_s\cap Y_t\) then \(s\in A_{q'},t\in B_{q'}\), so \((s,t)\in A_{q'}\times B_{q'}=E_{q'}\), and functionality gives \(q'=q\). If \((s,t)\notin R\) and \(q\in X_s\cap Y_t\), then \((s,t)\in A_q\times B_q=E_q\), contradiction. (⇐) Given \(s\in A_q,t\in B_q\), (L2) and (L1) give \(X_s\cap Y_t=\{q\}\) and \((s,t)\in E_q\); hence \(A_q\times B_q\subseteq E_q\), and the reverse inclusion is trivial. ∎

**Corollary.** \(L_1^{\mathrm{cov}}(E)=0\iff\) lossless \(\iff\) (L1)+(L2). Thus the chart-wise join loss is exactly a **support-overlap multiplicity**: reachable pairs pay \(\mu(s,t):=|X_s\cap Y_t|-1\) per extra chart in their support intersection, and unreachable pairs pay the full intersection size.

**Consequences for the Round-34 lossless filter.** The certified `necessary_lossless_filter` checks: initial intersection exactly \(\{q_0\}\); every cross-support intersection \(X\cap Y\) has size \(\le1\); and all-pair guard correlation on singleton intersections. Lemmas 1–2 show this is precisely the incidence-level content of losslessness ((L1) forces intersections \(\le1\), (L2) says every nonempty intersection pair is reachable and hence, since boxes exhaust the fiber, all pairs in a fiber are reachable, so guard correlation is required on every nonempty intersection). The remaining gap between the filter and existence of a lossless realization is purely operational (transitions and exact support projection), tested by the complete transition search in Round 34.

### 2.2 Re-derivation of the certified Round-32 corner and the (3,3) exclusion

From `projection_certificate.json` / `synthesis_certificate.json`, the certified \((3,3)\) supports are
\[
X_0=\{0,3,4\},\ X_1=\{2,5\},\ X_2=\{1,5,6\};\qquad
Y_0=\{0,1,2\},\ Y_1=\{3,5\},\ Y_2=\{4,5,6\},
\]
with all \(9\) pairs reachable and \(\rho(2,2)=6\). Direct support intersections:
\[
X_2\cap Y_2=\{5,6\},\qquad X_i\cap Y_j=\{\rho(i,j)\}\ \text{for all other }(i,j).
\]
Hence \(\mu(2,2)=1\), all other reachable pairs have \(\mu=0\), and Lemma 1 gives \(L_1^{\mathrm{cov}}=1\) (matching \(|J_1^{\mathrm{cov}}(E)\setminus E|=1\)). Lemma 2 fails at \((2,2)\): losslessness requires \(|X_2\cap Y_2|\le1\). This is an **analytic** proof that the specific incidence displayed in the certificate is non-lossless, independent of any transition search. Combined with the certificate's finite local-option enumeration at profile (3,3) (2 options per component, 4 layouts, none passing the filter), the \((3,3)\) lossless exclusion follows from Lemma 2 without re-running the transition DFS; the exhaustive transition search remains needed only to exclude layouts that pass the filter.

### 2.3 What the (6,3)/(3,6) witness does (re-derived from the certificate)

Independent reachability replay of `witness_3_6` in `synthesis_certificate.json` (Python one-liner over the stored local tables; no new experiment) gives:

- `witness_3_6`: profile \((3,6)\), **8** reachable pairs \(\{(0,0),(0,3),(0,5),(1,2),(1,5),(2,1),(2,4),(2,5)\}\), all 6 states of the expanded component used; output-pair classes have sizes \(3,2,1,2\).
- `witness_6_3`: profile \((6,3)\), **8** reachable pairs \(\{(0,0),(1,0),(2,1),(3,2),(4,2),(5,0),(5,1),(5,2)\}\).
- `witness_7_7`: profile \((7,7)\), 7 reachable pairs (the diagonal).

So the lossless realization does **not** keep the 9-pair reachable set and split states; it changes the reachable incidence to 8 pairs over 7 residuals, with one 2-cell box fiber and six singleton fibers. This confirms C4/T9's warning: the premium is an operational-synthesis cost at fixed observable spec (masks, outputs, deterministic step), not a function of the base relation alone—and it explains why a purely incidence-theoretic state-splitting theorem cannot yield the premium without the operational spec.

### 2.4 Analytic/infinite-family extension: exact reduction and honest status

**Reduction.** For any finite two-component all-shared-action functional spec in the Round-34 class, let \(\mathcal R(S)\) be the set of its functional realizations. Then the least unrestricted peak is \(\min_{R\in\mathcal R(S)}\max_i |S_i(R)|\), and the least lossless peak is \(\min\{\max_i|S_i(R)|:R\in\mathcal R(S),\ (L1),(L2)\}\). A family \(S_m\) has unbounded lossless premium only if every minimal-profile realization of \(S_m\) violates (L1) or (L2) on a pair with intersection multiplicity or unreachable-intersection excess growing with \(m\), while every lossless realization must pay extra local states or alter the reachable incidence (as the Round-34 (6,3) witness alters 9 pairs to 8).

**What is proved here.**
1. The exact lower-bound quantity is supplied: for any realization, \(L_1^{\mathrm{cov}}\) is the support-overlap excess in Lemma 1, and losslessness is exactly (L1)+(L2). Thus if a spec is known to force \(L_1^{\mathrm{cov}}\ge \ell_m\) at every realization with at most \(B_m\) local states, and if each lossless realization must have intersection multiplicity \(\le1\), then any lossless realization must change the support system in at least one of the ways Lemma 2 forbids—which for the Round-34 spec provably happens.
2. The static obstruction is unbounded: parity \(E_n\) has \(L_1(E_n)=2^{n-1}\) and, under any fixed arity interface, \(\operatorname{ord}_{\mathcal I}=\lceil n/A\rceil\to\infty\) and \(\beta_{\mathcal I}=2^{\lceil n/A\rceil-1}\to\infty\) (Theorem A). This shows the "corner complexity" needed for an unbounded family is available at the relation level.
3. **Not established:** an actual infinite family of *operational all-shared-action specs* with a proved unbounded minimal-resource lossless premium. The obstacle is now exact: one must build specs whose transition/mask constraints (i) force a minimal-profile reachable support system with unbounded support-overlap excess, and (ii) simultaneously remain realizable at a bounded lossless profile once one component grows, without operational constraint acting as a ceiling. The Round-34 certificate provides only the \(m=1\) instance (+3 states), and C4's remark stands: diagonal/parity families have non-minimal profiles and do not establish a *minimal-resource* premium. No claim of an infinite family is made.

**Conditional quantitative bound (elementary).** Suppose a realization has a chart \(q\) whose support product has \(|A_q|=a\), \(|B_q|=b\ge2\), and a reachable pair \((s,t)\) with \(|X_s\cap Y_t|=r\ge2\). In any lossless re-realization that keeps the same role incidences for that chart (i.e. each of the \(r\) charts \(q'\in X_s\cap Y_t\) still contains copies of the roles of \(s,t\) in its two projections) and splits the roles into \(p\) copies of \(s\) and \(q\) copies of \(t\), then each copy pair can witness at most one chart in its intersection by (L1), while all \(r\) chart incidences must be witnessed; hence \(pq\ge r\) and the two roles occupy at least \(p+q\ge\lceil2\sqrt r\rceil\) local states (minimum of \(p+q\) subject to \(pq\ge r\)). For \(r=2\), at least 3 copies across the two roles, never 2. This bound is conditional: the Round-34 (6,3) witness shows the actual synthesis can instead reorganize the incidence, so role-preserving counting alone understates or misstates the operational premium.

---

## 3. Join loss vs sheaf cohomology and T3 conflict/prime invariants

### 3.1 Sheaf cohomology does not refine the join defect

T9 distinguished two rows: (1) empty global section (contextuality/unsatisfiability) and (2) nonempty global section not determined by lower-order marginals (join/MVD defect). For row 1, Abramsky–Brandenburger (2011, Thm 8.1, pp. 23–24) identify non-locality/contextuality with absence of a global section, and Abramsky–Mansfield–Barbosa (2012, Props 4.1–4.3 pp. 5–6, §8 p. 12) give a Čech \(H^1\) class \(\gamma(s_1)\) that is a **sufficient but not necessary** certificate (Hardy false positive, p. 6). For row 2 we can now be exact:

**Proposition 3 (cohomological invisibility of the join defect).** Let \(E_q\subseteq S_1\times S_2\) be a chart fiber, with the component cover \(\mathcal U=\{S_1,S_2\}\) of the discrete two-point base. The restriction presheaf of *marginal supports* has \(F(S_1)=\pi_1(E_q)\), \(F(S_2)=\pi_2(E_q)\), \(F(\varnothing)=\{\ast\}\). Its only jet is the product sheaf: the space of global sections is \(\pi_1(E_q)\times\pi_2(E_q)=J_1(E_q)\), and \(\check H^1(\mathcal U,F)=0\) because the nerve is a 2-simplex (the cover has empty overlap). Hence:
1. whenever the global sections of the actual relation \(E_q\) are nonempty, \(\check H^1(\mathcal U,F)=0\) **regardless** of any join defect; the cocycle class cannot see \(J_1(E_q)\setminus E_q\);
2. concretely, for \(E_5\) and for parity \(E_3\), \(\check H^1=0\) while \(L_1=1\) and \(L_1=4\) respectively;
3. conversely, an actual nonempty \(\check H^1\) for a nontrivial \emph{context} cover (needed for row 1) requires overlaps and a coefficient presheaf of local sections, and then nonzero is only a sound relaxation (AMB), not equivalent to the join defect.

*Proof.* The cover \(\{S_1,S_2\}\) has \(S_1\cap S_2=\varnothing\): there are no overlaps, so any 0-cochain is a global section, \(\delta^0\) is zero on sections, and \(H^1=0\). The sheaf condition computes \(F(S_1\cup S_2)=F(S_1)\times F(S_2)=J_1(E_q)\). The actual relation \(E_q\) is a *proper subsheaf constraint* (not all combinations glue to an actual section), which is not encoded by \(F\) at all. ∎

**Reading.** The join defect is an **MVD/4NF obstruction** (Fagin 1977, Thm 1 p. 266 and Prop. 3 p. 271, as verified in T9/C4), measured by \(L_r,\operatorname{ord},\beta\) and, via Lemma 1, by support-intersection multiplicity. It is not a sheaf-cohomology class over the component cover; any attempt to code it cohomologically must add a third constraint object whose cover has nontrivial nerve, making the class cover- and coefficient-relative exactly as in AMB. So the answer to T9 open problem (c) is negative for the natural cover: **cohomology does not refine \(J_1\setminus E\); the join-defect lattice and the contextuality \(H^1\) are different obstruction types.** (Caveat: the "actual relation as a sheaf constraint" could be represented as a cosheaf/parametrized family, but no canonical group-valued invariant is supplied by the data; the obstruction is the value \(L_1\) and the pair/multiway closure, not a cohomology group.)

### 3.2 Dictionary with T3 conflict order and prime multiplicity

Let \(E\subseteq\prod_{i=1}^k S_i\) and form the **literal configuration family** of T3: events are occurring literals \((i,s)\) with \(s\in\pi_i(E)\); configurations are all partial assignments that are restrictions of some tuple of \(E\) (the simplicial complex \(K(E)\) of the relation). Then:

**(a) Conflict order \(\rho(K(E))\)** (maximal size of a minimal non-face; T3's hereditary finite case, Def. §2 Prop. 3) equals the **maximal arity of a locally irreparable partial assignment**:
\[
\rho(K(E))=\max\bigl\{|A|:\ A\subseteq[k],\ \exists\, x\in J_{|A|-1}(\pi_A E)\setminus\pi_A E\bigr\},
\]
together with the binary conflicts between distinct values of the same coordinate (always minimal non-faces of size 2 when \(|\pi_i E|\ge2\)). In particular:
- For \(k=2\) and any \(E\) that is not a full product, \(\rho=2\): the missing corner is a binary conflict of two literals. The corner defect \(E_5\) and a full box with two values in each coordinate both have \(\rho=2\); **conflict order cannot distinguish a join defect from a box.** It is a property of the downward-closed configuration family, while the join defect \(J_1(E)\setminus E\) is a property of the relation *above* its projections.
- For \(k=3\), parity \(E_3\) has a minimal non-face of size 3 (the odd triples: every pair extends to an even tuple, the triple does not), so \(\rho(K(E_3))=3\); this matches \(\operatorname{ord}(E_3)=3\) but is not equivalent to it: \(E_5\times\{0,1\}\) has \(k=3\), \(\operatorname{ord}=3\) at level 1? (check: \(J_1(E_5\times\{0,1\})=J_1(E_5)\times\{0,1\}\) has 8 tuples vs 6, so \(J_1\ne E\), and \(J_2=E\) because pairwise projections of \(E_5\) are full and the third coordinate is free → \(\operatorname{ord}=2\)), while \(\rho=2\). So \(\rho\ge3\) detects a 3-way minimal obstruction, whereas \(J_1\setminus E\) can be nonzero with \(\rho=2\).

**(b) Prime multiplicity \(p(e)\)** (T3's \(\beta(e)\); renamed to avoid collision with the box-cover number \(\beta\)). For the literal configuration family of any \(E\) with **full singleton projections** (\(J_1(E)=\prod_i\pi_i(E)\)), each occurring literal \((i,s)\) is itself a configuration \(\{e\}\), which is the unique least configuration containing \(e\). Hence \(p(e)=1\) for all \(e\), **even when \(E\) has a nonempty join defect** (\(E_5\), parity \(E_k\)). Thus prime multiplicity is completely insensitive to \(J_1\setminus E\). Conversely T3's stable disjunctive-cause example (Winskel 1987 Ex. 1.2.2, pp. 331–332) has \(p(2)=2\) while its configuration family is not presented as a projection lattice, and it has no join-defect sense. The two invariants measure different things: one counts distinct minimal pasts of an event (causal-role branching); the other counts tuples admitted by all marginals but excluded by the joint relation (marginal non-determinacy).

**(c) Summary table.**

| Invariant | Lives on | Detects \(J_1\setminus E\)? | Detects ternary conflict? | Detects disjunctive prime branching? |
|---|---|---|---|---|
| join loss \(L_1\), \(\operatorname{ord}\), \(\beta_{\mathcal I}\) | relation + projection lattice | yes (definition) | via \(\operatorname{ord}\) on projections | no |
| support intersection \(\mu\) (Lemmas 1–2) | functional charted realization | yes (exact identity) | no | no |
| Čech \(H^1(\mathcal U,F)\) over component cover | marginal support presheaf | no (identically 0) | no | no |
| T3 conflict order \(\rho(K(E))\) | literal configuration family | only at arity \(\ge3\); always 2 for \(k=2\) | yes | no |
| T3 prime multiplicity \(p(e)\) | complete-prime structure | no | no | yes |

No scalar in the table is a complete invariant of the compatibility layer; that is the T3/T9 lesson preserved here.

---

## 4. Consequences for the central question and limits

1. **What survives bounded re-factorization.** A factorization invariant exists only relative to a declared interface class; with arity/state bounds it is canonical, computable and unbounded (Theorem A). It measures the irreducible global constraint's interaction with the admissible interface, not anything dynamical; without the bound it collapses to 1 (one block). This is a positive answer to T9's question (a) with the exact caveat that no absolute invariant is possible.
2. **Lossless premium.** The join loss is exactly support-overlap multiplicity (Lemma 1), and losslessness is exactly singleton support intersections plus reachability (Lemma 2). The Round-34 \(m=1\) premium is an operational-synthesis cost: the minimal \((3,3)\) support family has \(|X_2\cap Y_2|=2\) and is ruled out analytically; the lossless witnesses at \((6,3)/(3,6)\) have 8 reachable pairs over 7 residuals, not a state-split of the 9-pair base. An infinite operational family with unbounded *minimal-resource* premium is **not** constructed here; the exact reduction is stated in §2.4.
3. **Cohomology and conflict.** The join defect is invisible to component-cover Čech \(H^1\) (Prop. 3) and is not detected by T3's prime multiplicity; in two components it is always a binary conflict in the literal event structure, so conflict order cannot separate it from trivial binary conflicts. Genuine ternary conflict order is an arity-\(\ge3\) phenomenon distinct from Level-1 join loss.
4. **No spacetime claim.** None of these invariants forces a dimension, metric, causal orientation or generative process. A non-box fiber is static; a lossless premium is a synthesis cost of a separable presentation. The compatibility layer supplies only boundary conditions on any generative fabric.

**Open (precise).** Construct a family of operational all-shared-action specs \(S_m\) with: (i) minimal unrestricted profile \((b_1(m),b_2(m))\) bounded; (ii) every realization at that profile violates (L1) at a pair with support-intersection multiplicity growing in \(m\); (iii) a lossless realization exists only after one component grows unboundedly. By Lemma 2 and the Round-34 \((6,3)\) incidence change, conditions (ii)+(iii) require controlling both the support lattice and the transition/mask realization—precisely what the finite Round-34 certificate supplies for \(m=1\) and what a Wave-4 computation must search for.

---

## 5. Evidence ledger and validation

**Primary sources (verified in prior lane notes; not re-fetched in this pass because the timebox was stopped by steering before any new searches):**
- Fagin (1977), *Multivalued Dependencies and a New Normal Form for Relational Databases*, ACM TODS 2(3):262–278; PDF read in T9/L4: Thm 1 p. 266 (MVD iff join of projections), generalized multiway join pp. 266–267, 4NF p. 267/Thm 3 p. 268, Prop. 3 p. 271 (tuple exchange/corner). URL: https://www.comp.nus.edu.sg/~lingtw/papers/fagin.pdf.
- Abramsky–Brandenburger (2011), *The Sheaf-Theoretic Structure of Non-Locality and Contextuality*, NJP 13:113036, arXiv:1102.0264; Thm 8.1 pp. 23–24, §6 pp. 19–20 (as verified in C4/T3).
- Abramsky–Mansfield–Soares Barbosa (2012), *The Cohomology of Non-Locality and Contextuality*, EPTCS 95:1–14, doi:10.4204/EPTCS.95.1, arXiv:1111.3620; Props 4.1–4.2 p. 5, 4.3 p. 6, Hardy false positive p. 6, §8 p. 12 (as verified in T9).
- van Glabbeek–Plotkin (2009), *Configuration structures, event structures and Petri nets*, TCS 410(41):4111–4159, arXiv:0912.4023; Def. 5.2 p. 26, Prop. 5.1–5.2 pp. 27–28, Cor. 14–17 pp. 35–36, Ex. 19 p. 36, Ex. 20 p. 37 (as verified in T3).
- Winskel (1987), *Event structures*, LNCS 255:325–392; Ex. 1.2.2 pp. 331–332, Ex. 1.2.7 p. 333, Thm 1.3.3 p. 334, Thm 1.3.7 p. 335 (as verified in T3).
- Beeri–Fagin–Maier–Yannakakis (1983), JACM 30(3):479–513, Thm 3.4 pp. 488–489 / Fig. 4 p. 486 (as verified in C3/L4).
- Round-32/33/34 certified artifacts: `experiments/round26_round32/data/counterexample_certificate.json`; `experiments/round26_round32/round33/data/projection_certificate.json`; `experiments/round26_round32/round33/round34/data/synthesis_certificate.json`; `notes/round26_round32_round33_round34_manuscript.md` (numbers re-read from JSON in this pass).
- Boolean rank / rectangle covering number and fooling-set terminology: definition corroborated by search in T9; Kolda–Bader (SIAM Review 51(3):455–500) was a lead only there. No theorem imported.

**Derived in this pass (labeled [D]; self-verified by hand unless stated):**
- Theorem A (parity interface invariants, exact).
- Lemma 1 (join-loss/support-intersection identity), Lemma 2 (lossless characterization), Corollary \(L_1^{\mathrm{cov}}=0\iff\) lossless.
- Support-intersection re-derivation of Round-32 defect \(X_2\cap Y_2=\{5,6\}\), \(L_1^{\mathrm{cov}}=1\).
- Proposition 3 (cohomological invisibility on the component cover) and the dictionary table in §3.2.

**Validation commands actually run (read-only, no file changes):** a Python one-liner replayed reachability of `witness_3_6`, `witness_6_3`, `witness_7_7` from the stored local tables in `synthesis_certificate.json` and confirmed 8/8/7 reachable pairs; support-intersection and Lemma 1 calculations were checked by hand from the certified support masks and match the certificate's \(L_1^{\mathrm{cov}}=1\). No executable experiment, Lean, or web fetch was added.

**Novelty.** No claim of mathematical novelty for MVD/4NF, box cover/Boolean rank, sheaf cohomology, event structures, or the parity examples. Candidate contributions: (i) the class-relative interface invariant \(\min_{\pi\in\mathcal I}\beta(E^\pi)\) and Theorem A's exact parity value; (ii) Lemmas 1–2 and the exact support-overlap reading of the Round-34 lossless filter; (iii) the negative sheaf answer and the exact separations from T3's conflict order and prime multiplicity.

**Residual risks.**
- No external source was re-fetched in this pass; all literature provenance is inherited from Wave-1/2 notes where the primary PDFs were read. Theorem A, Lemmas 1–2 and Prop. 3 are elementary and self-verified, and do not depend on unverified external theorems.
- The infinite operational-family extension of the Round-34 premium is open; the conditional copy-count bound in §2.4 assumes role-preserving splitting and is not the operational premium.
- Theorem A's invariant is relative to a declared interface class; calling it "the" invariant without a declared class would be a mistake (the one-block partition trivializes it).
- No physical, geometric, dynamical or generativity interpretation is asserted.
