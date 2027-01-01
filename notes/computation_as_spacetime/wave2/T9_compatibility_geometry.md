# T9 — Compatibility Geometry: Obstruction Invariants, Exact Separations, and the Round-32/34 Revisit

*Wave-2 Theory lane T9. Read in full: `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md`; inspected Wave-1 C1–C4 and the certified Round-32/33/34 artifacts. No other files edited; no commit.*

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what a causal fabric must possess for coherent, extended, generative computation, and conversely which global structures are compatible with given local computational relationships. This note addresses only the compatibility layer: when do local descriptions determine a global fabric, and when can they fail—by inconsistency, by ambiguity, or by irreversible loss of joint correlation?
2. **Alternative explanations / competing formulations / assumptions.** (a) Local-to-global consistency is trivial (acyclic/tree-like scopes); (b) genuine global constraints or obstructions (parity/contextuality) are real and can be resources; (c) global sections exist but are not reconstructible from lower-order marginals (join/MVD defect, the Round-32/34 case); (d) the apparent "correlation" is only a presentation artifact of a chosen factorization or value algebra. Assumptions: finite site sets, finite covers/charts, declared component factorization, and a declared description algebra (Boolean relations unless stated). No global clock, metric, dimension, or spacetime is assumed; the Round-32 step/guard tables are treated as coherence data, not as time.
3. **Advance / boundary / failure.** Advance: an explicit obstruction profile (r-wise marginal closure, gluing order, box-cover number, entropy and tensor ranks), exact finite separations among them, and a sharp separation of representation-relative factorization geometry from causal geometry. Boundary: parity families, the Round-32 corner fiber, the Round-34 budget gap, sheaf-cohomology incompleteness, non-polyhedral entropy, and non-identifiability of tensor decompositions. Failure: treating one invariant (entropy, tensor rank, cohomology, boxness) as a complete or intrinsic measure of a fabric, or reading factorization loss as causally/spatially significant.
4. **Avoiding proxy progress.** Counts of layouts, budgets or theorem equivalences are certificates, not measures of progress. The test used here is whether the conceptual distinction "local data determined vs global coherence exists" is made exact and transferable.
5. **Unresolved / redirection.** Static compatibility does not define generativity. The compatibility invariants here are at best boundary conditions on a generative fabric; no theorem in this note forces causal order, dimension, metric or curvature.

## 1. Objects and invariants (no spacetime assumed)

### 1.1 Compatibility incidence and its factorization

Let \(Q\) be a set of charts (global compatibility classes) and \(S_1,\dots,S_k\) finite sets of local roles. A **fabric incidence** is a relation
\[
E \subseteq Q \times S_1 \times \cdots \times S_k,\qquad
E_q := \{s : (q,s)\in E\}.
\]
The projection \(S = \prod_i S_i\) is the declared component factorization; \(k\) and the grouping of coordinates into components are part of the description, not derived from \(E\). In the **complete-fabric reading** (charter mandate; operator correction), \(Q\) is a cover of global compatibility classes and each \(E_q\) is the set of local-role tuples that are globally compatible in chart \(q\). A trajectory or state history is an observer-relative path through this structure, not the structure itself.

For \(1\le r\le k\), define the **\(r\)-wise marginal closure**
\[
J_r(E) := \{s\in \prod_i S_i : \forall A\subseteq[k],\ |A|=r,\ s|_A\in \pi_A(E)\},
\]
where \(\pi_A\) projects onto the coordinates in \(A\). Then
\[
E = J_k(E)\ \subseteq\ J_{k-1}(E)\ \subseteq\ \cdots\ \subseteq\ J_1(E),
\]
because increasing \(r\) adds constraints. Define
\[
L_r(E):=|J_r(E)\setminus E|,\qquad
\operatorname{ord}(E):=\min\{r : J_r(E)=E\}\le k,
\]
the **gluing loss** and **gluing order**, and the **box-cover number**
\[
\beta(E):=\min\{m : E\subseteq B_1\cup\cdots\cup B_m,\ B_j=A^j_1\times\cdots\times A^j_k\},
\]
the minimum number of Cartesian-product boxes inside \(E\) covering \(E\) (the Boolean rank / rectangle covering number of the indicator tensor; standard terminology, see §5 provenance). Clearly \(\beta(E)=1 \iff E=J_1(E)\).

For a chart-wise notion, apply the same definitions to each \(E_q\subseteq\prod_i S_i\); \(J_r^{\mathrm{cov}}(E):=\bigcup_q (\{q\}\times J_r(E_q))\) is the chart-wise closure, and \(J_1^{\mathrm{cov}}(E)\setminus E\) is the exact **local-marginal defect** of the cover.

Two further invariants are used only to show what they do *not* detect:

- **Entropy / polymatroid profile.** For the uniform distribution on a finite \(E\), \(h_E(A):=\log_2|\pi_A(E)|\) is an entropic polymatroid (Shannon cone). Total correlation is \(\mathrm{TC}(E):=\sum_i h_E(\{i\})-h_E([k])\).
- **Tensor ranks.** Embed \(E\subseteq\prod_i\{0,1\}\) as its indicator tensor \(T_E\in(\mathbb R^2)^{\otimes k}\) (or over \(\mathbb F_2\)). Write \(T_E\) for the tensor, \(R(T_E)\) for tensor rank, and \(\operatorname{rank}(T_E|_A)\) for the flattening rank across \(A\mid A^c\). The separator bound \(\operatorname{rank}(T_E|_A)\le \prod_{i\in A}|S_i|\) (C1 Prop. 3.2) is a capacity lower bound, not a join invariant.

### 1.2 Exact finite examples

**(E1) Parity family \(E_k=\{x\in\{0,1\}^k:\sum_i x_i\equiv 0\pmod 2\}\).** Verified by direct computation (k=2,3,4):
- \(|E_k|=2^{k-1}\);
- for every \(1\le r<k\), \(J_r(E_k)=\{0,1\}^k\), so \(L_r(E_k)=2^{k-1}\) and \(\operatorname{ord}(E_k)=k\);
- every box contained in \(E_k\) is a singleton (two distinct even tuples differ in at least two coordinates, so a box containing both also contains an odd tuple); hence \(\beta(E_k)=2^{k-1}\);
- \(\mathrm{TC}(E_k)=1\) bit for every \(k\ge 2\) (uniform matroid \(U_{k-1,k}\): \(h(A)=|A|\) for \(|A|<k\), \(h([k])=k-1\));
- over \(\mathbb R\), \(T_{E_k}=\frac12\big((e_0+e_1)^{\otimes k}+(e_0-e_1)^{\otimes k}\big)\) has \(R(T_{E_k})=2\) and flattening rank \(2\) across every nontrivial cut; over \(\mathbb F_2\), the indicator is the polynomial \(1+\sum_i x_i\), so \(R(T_{E_k})\le k+1\) and flattening rank is \(2\).

Thus parity_3 already separates tensor rank/flattening rank (\(2\)) from box-cover (\(\beta=4\)) and gluing order (\(\operatorname{ord}=3\)); parity_k shows that total correlation (\(1\) bit) is constant while \(\beta=2^{k-1}\) and \(\operatorname{ord}=k\) grow without bound. **No single entropy, mutual-information, tensor-rank or flattening invariant determines the join/box geometry.**

**(E2) Round-32 corner fiber \(E_5=\{(1,1),(1,2),(2,1)\}\subseteq\{1,2\}^2\).**
Direct computation: \(J_1(E_5)=\{1,2\}^2\), \(L_1(E_5)=1\), \(\operatorname{ord}(E_5)=2\), \(\beta(E_5)=2\), \(\mathrm{TC}(E_5)=2-\log_2 3=\log_2(4/3)\approx0.4150\) bits. The single missing tuple \((2,2)\) is a **corner defect**: \((1,2),(2,1)\in E_5\) but \((2,2)\notin E_5\). This is exactly failure of Fagin's tuple-exchange condition (Fagin 1977, Prop. 3, p. 271) with empty conditioning set; equivalently failure of the join dependency/MVD \(\varnothing\twoheadrightarrow S_1\) (ibid., Thm 1, p. 266). For a singleton fiber \(E_6=\{(2,2)\}\), \(J_1(E_6)=E_6\) and \(\beta=1\).

**(E3) Round-32 certified incidence, re-derived from `counterexample_certificate.json`.** \(Q=\{0,\dots,6\}\), \(S_1=S_2=\{0,1,2\}\), \(\rho\) with fibers
\[
E_0\!=\!\{(0,0)\},\ E_1\!=\!\{(2,0)\},\ E_2\!=\!\{(1,0)\},\ E_3\!=\!\{(0,1)\},\ E_4\!=\!\{(0,2)\},\ E_5\!=\!\{(1,1),(1,2),(2,1)\},\ E_6\!=\!\{(2,2)\}.
\]
The incidence has \(|E|=9\) points, one chart per local pair (functional \(\rho\)); all 9 pairs are reachable. Chart-wise closure satisfies \(|J_1^{\mathrm{cov}}(E)|=10\) with unique defect \(J_1^{\mathrm{cov}}(E)\setminus E=\{(5,2,2)\}\); the only non-singleton local-support intersection is at pair \((2,2)\), with local charts \(\{5,6\}\) while the realized chart is uniquely \(6\); and \(\sum_q\beta(E_q)=8<9=|E|\). This is the exact finite content of `gc_pairs=0` yet `joint_feasible=true` at marginal minima: the global incidence restricts \((2,2)\) to one chart, while projection-then-intersection of local supports over-approximates it by two.

**(E4) Round-34 lossless-memory separation (certified).** Within finite two-component all-shared-action functional realizations of the certified spec: unrestricted realizability iff \(b_1\ge3,\ b_2\ge3\) (minimum peak \(3\), total \(6\)); **lossless** realizability (every reachable fiber satisfies \(E_q=A_q\times B_q=J_1(E_q)\), plus exact operational reachability/guard/refinement) iff \((b_1\ge6\land b_2\ge3)\lor(b_1\ge3\land b_2\ge6)\) (minimum peak \(6\), total \(9\)). Exhaustive filtered search over all nine profiles in \(\{3,4,5\}^2\) checks \(133{,}956\) layouts and finds zero passing the necessary lossless filters; verified lossless witnesses exist at \((6,3)\) and \((3,6)\). Premium: \(+3\) states in one component (\(+1\) state bit, \(+21\) table entries, \(+84\) table bits; outputs/interfaces/internal channels/synchronization all unchanged at \(2/5/0/0\)). The invariant **nonzero gap** is robust within this declared class; its scalar size is metric-relative.

## 2. Obstruction taxonomy: five inequivalent failures of local determination

Conflating these produces false necessity claims.

| Failure mode | Exact condition | Finite witness | Not to be confused with |
|---|---|---|---|
| Inconsistency / contextuality | \(\Gamma=\varnothing\) (no global section) | equality/equality/inequality triangle; parity CSP; PR/GHZ models | non-box fiber with \(\Gamma\ne\varnothing\) |
| Non-reconstructibility (join defect) | \(\Gamma\ne\varnothing\) but \(J_r(E)\supsetneq E\) for some \(r<k\) | \(E_5\), parity \(E_k\), Round-32 incidence | emptiness/contextuality |
| Ambiguity of global extension | same local projections admit distinct global relations | \(AB,BC\) projections of \(\{0,1\}^3\) vs parity \(E_3\) | losslessness (a decomposition can be lossless and non-unique) |
| Local-description non-determinacy | distinct global realizations share the local description (e.g. same \(h_E\), same tensor rank/flattening) | parity \(E_k\): \(\mathrm{TC}=1\), rank \(2\); \(\operatorname{ord}=k,\ \beta=2^{k-1}\) | identifiability of the global relation |
| Factorization/representation non-identifiability | same global relation has inequivalent internal factorizations or coefficient-algebra realizations | Kruskal-nonunique tensors; Vámos vs non-Pappus; \(N_2\) vs Boolean relations | global-section existence |

The sheaf-theoretic criterion is exact only at the first row: Abramsky–Brandenburger characterize non-locality/contextuality as absence of a global section (Theorem 8.1 as verified in C4). The Čech class \(\gamma(s_1)\in\check H^1(\mathcal U,\bar F_{C_1})\) of Abramsky–Mansfield–Barbosa is cover- and coefficient-relative (\(\bar F\) built from the free abelian presheaf \(F_{\mathbb Z}S_e\)); nonvanishing is **sufficient but not necessary** for non-extendability (Props. 4.1–4.3 pp. 5–6; Hardy false positive p. 6; §8 p. 12). The Round-32 phenomenon is row 2, not row 1: global sections exist, but the section set is not determined by its one-component marginals.

## 3. Separation theorems: when local descriptions do/do not determine global fabric

1. **Join/MVD separation (binary and multiway).** For a fixed chart relation \(E\subseteq S_1\times S_2\), \(E=J_1(E)\) iff \(E\) is closed under Fagin's tuple exchange \((y,z),(y',z')\in E\Rightarrow (y',z),(y,z')\in E\) (Fagin 1977, Prop. 3 p. 271; Thm 1 p. 266). For \(k\) components, level-1 losslessness is the join dependency \([\varnothing S_1,\dots,\varnothing S_k]\) (generalized MVD notation, Fagin pp. 266–267). \(E_5\) and parity \(E_3\) violate it; a singleton or full product satisfies it.
2. **Acyclicity separation (Boolean relations).** Pairwise consistency implies global consistency for all Boolean relations over a schema iff the scope hypergraph is \(\alpha\)-acyclic (Beeri–Fagin–Maier–Yannakakis 1983, Thm 3.4, restated as Thm 1 p. 8 in Atserias–Kolaitis 2023). The 3-cycle is the smallest failure; acyclicity is schema-level and does not forbid particular cyclic coherent instances.
3. **Coefficient-algebra separation.** For any positive commutative monoid \(K\), acyclicity is necessary for local-to-global consistency (Atserias–Kolaitis 2023, Thm 2 p. 9); sufficiency holds iff \(K\) has the **transportation property**, equivalently inner consistency, equivalently the path \(P_3\) already has local-to-global consistency (Thm 3 p. 18). For the truncated monoid \(N_2=\{0,1,2\}\) with \(x\oplus y=\min(2,x+y)\), \(P_3\) fails (Example 13 p. 40; Example 14 for \(\mathbb R_1\)). So "local descriptions glue" is a property of the description algebra, not of locality alone.
4. **Bounded-width separation.** \(k\)-consistency solves every instance iff the core has treewidth \(\le k\) (Atserias–Bulatov–Dalmau 2007, Thms 1–2, p. 7, parity structure \(B(A)\) pp. 8–10 as reported in C3). Local consistency at bounded arity can be strictly weaker than global satisfiability.
5. **Dependence/entropy separation.** For discrete random variables, the almost-entropic cone \(\overline{\Gamma_n^*}\) is not polyhedral for \(n\ge4\): no finite set of linear information inequalities characterizes it (Matúš 2007; Chan–Grant 2008, Thm 1 and Implication 2). Vámos's rank function satisfies all Shannon/submodular inequalities but violates Zhang–Yeung and is not almost entropic (Matúš 2018 §3 p. 8, eqs. (5)–(6), as verified in C2); Ingleton's inequality holds only for field-representable classes (C2 §4); representability and almost-entropic classes have infinitely many excluded minors (C2 §2). Hence no finite local dependence/entropy axiom system determines the global realizability class.
6. **Tensor separation.** Separator flattening rank bounds the shared dimension across a cut (C1 Prop. 3.2), and on trees cut rank is tight (C1 Prop. 4.2); but beyond Kruskal's uniqueness condition tensor decompositions are non-identifiable (C1 §4), and the asymptotic spectrum of graph tensors is connected but not exhausted by flattening ranks (C1 Thm 5.3, Wigderson–Zuiddam 2025 Ch. 12). Parity \(E_3\) is an exact finite witness that low tensor/flattening rank does not imply join/box decomposition.
7. **Exact Round-32 separation.** All four marginal-minimum \((3,3)\) pairs fail all-pair guard correlation (`gc_pairs=0`), yet the certified \((3,3)\) incidence exists; moreover the reachable pair \((2,2)\) has support intersection \(\{5,6\}\) but realized chart \(6\). Retained Round-31 sufficiency does not reverse: marginal-minimum all-pair GC is sufficient but not necessary for joint realizability.
8. **Exact Round-34 separation.** Within the declared class, global coherence costs local budgets \((3,3)\), whereas **local-marginal determination of every chart** (\(E_q=J_1(E_q)\)) costs \((6,3)\) or \((3,6)\): a finite exhaustive separation of "a global fabric exists" from "the global fabric is determined by its one-component marginals." The gap is sound only relative to the declared operational class (two components, all-shared actions, functional refinement, deterministic tables, reachability).

## 4. Representation-relative factorization geometry vs causal geometry

| Item | Depends on | Invariant under | Not invariant under |
|---|---|---|---|
| Incidence relation \(E\) / fiber family \((E_q)\) | declared cover \(Q\), role sets, local tables | local role bijections, chart permutation, component permutation | cover refinement/coarsening, changing scope |
| \(J_r(E_q)\), \(L_r\), \(\operatorname{ord}\) | factorization into \(k\) components, level \(r\) | role relabeling, component permutation | merging/splitting components; merging all into one block makes every fiber a box and forces \(\operatorname{ord}=1\) |
| \(\beta(E_q)\) (box-cover number) | factorization and value domain | local relabeling, permutation | coarsening; \(\beta=1\) is achieved trivially by one block |
| Entropy/polymatroid \(h_E(A)\) | uniform measure, coordinate sets | relabeling/permutation preserving index set | changing factorization or distribution; cannot distinguish parity \(k\) gluing order |
| Tensor rank/flattening | field, leg bases, grouping | local basis changes in some cases | basis changes generally; parity rank \(2\) vs box \(2^{k-1}\) |
| Čech class \(\gamma(s)\) | cover and coefficient presheaf \(\bar F\) | refinement with Leray/acyclic hypotheses (limit intrinsic) | changing cover/coefficients; nonzero not necessary |
| Acyclicity degree / treewidth | chosen scope hypergraph | hypergraph isomorphism | recoding locality, cover change |
| Guard/step coherence tables | actions, local transition tables, chart labels | relabeling/permutation | not determined by \(E\): same incidence admits different oriented coherence data |
| Forcing/dependency order | oriented dependence or intervention semantics | order isomorphism | not supplied by symmetric compatibility; requires additional structure (C1 Def. 2.5; C3 §5) |

**Mathematical distinction.** Factorization geometry concerns *how a global relation projects onto a declared decomposition into local descriptions*: \(J_r\), \(\operatorname{ord}\), \(\beta\), entropy vectors, tensor flattening ranks, cohomology classes. Causal geometry concerns *directed dependence, transport, or forcing among events/roles*: reachability along action-labeled coherence edges, the forcing order induced by admissible histories, or a derived interval/separator structure on the complete fabric. The two are logically independent in the finite data examined here:

- The same symmetric incidence \(E\) has no intrinsic causal orientation (contraction/satisfaction is commutative; C1 §2.5). Round-32's deterministic `step` and guard masks are a **coherence datum**: they say how action-induced local role changes transport compatible tuples between charts; reading them as a global clock is a presentation choice, refuted by the operator's complete-fabric correction. An observer's trajectory is a path in this datum; the other charts and tuples remain in the fabric.
- Conversely, causal/transport data do not determine the join invariants: parity \(E_3\) can be realized with any of several action-labelled transports while keeping \(\operatorname{ord}=3,\ \beta=4\); the Round-32 incidence \(E\) is compatible with the certified transport but \(\beta, J_1\) depend only on \(E\) and the two-component factorization.
- The Round-34 premium is a cost of *forcing a declared localized representation to be 4NF/box-separable*: with one component every relation is a box, so the premium measures the interaction between the global compatibility relation and the chosen interface decomposition, not a coordinate-free causal quantity. Likewise the scalar premium values (\(+3\) states, \(+1\) bit, \(+21\) entries) are metric-dependent; only nonzeroness within the declared class is robust.

**Consequence for "necessary structure".** No representation-independent factorization invariant survives unrestricted re-factorization: the one-block partition trivializes boxness, and the scalar \(\beta_{\min}\) over all partitions is always \(1\). A meaningful intrinsic compatibility invariant must fix a class of **admissible interfaces** (bounds on component size, arity, interface dimension, or operational roles) before minimizing. Without such a declared class, \(\operatorname{ord},\beta,\mathrm{TC}\), tensor rank, and cohomology are diagnostics of a presentation, not laws of the fabric.

## 5. Consequences for the central question, limits, and open problems

1. **Coherence is weaker than local determinacy.** A fabric can contain a globally coherent compatibility class (\(E\ne\varnothing\)) whose global sections are not recoverable from any proper \(r\)-wise marginals (parity \(E_k\), Round-32 \(E_5\)); and forcing recoverability can require strictly larger local resources (Round-34 \((3,3)\to(6,3)\)). Irreducible global compatibility can *resolve* a contradiction that local marginals would manufacture (Round-32 pair \((2,2)\)). This is a structural resource trade-off inside a declared realization class, not an unconditional necessity claim.
2. **No reading as spacetime.** None of the invariants here forces a dimension, metric, curvature, Lorentzian order, or even a causal orientation. The "geometry" in factorization geometry is a lattice/algebraic geometry of projections and decompositions; the "premium" is a resource cost of a separable presentation. Any physical or geometric interpretation requires additional axioms not present in the data.
3. **Generativity remains undefined by these invariants.** A non-box fiber is static; a box fiber may support arbitrarily rich dynamics; a singleton section set is a rigidity boundary, not proof of sterility. Defining generativity by \(\operatorname{ord}>1\), \(\beta>1\), or nonzero TC would reward static correlation—exactly the proxy trap `DIRECTION.md` warns against. The present results supply only a compatibility boundary condition: any generative operation must act on a fabric whose global sections remain coherent under the declared resource/interface class.
4. **Open problems.** (a) Is there a non-trivial factorization-independent invariant under a natural admissible-interface class (bounded arity, fixed number of components, bounded local state)? (b) Can the Round-34 premium be bounded below by a function of the corner/cover obstruction, and can it grow unboundedly relative to minimal unrestricted peak? (c) Does sheaf cohomology refine the join defect \(J_1\setminus E\), or is an MVD/4NF obstruction theory the right one? (d) Do the separations extend to non-functional refinements, private actions, infinite/locally finite fabrics, and indefinite-order/process-matrix models (where global sections may be empty)? (e) Can the Round-32/34 incidence be derived directly from local relationships before any state-machine charting (charter §F)?

## 6. Evidence ledger (external literature and exact provenance)

**Primary sources fetched and read in this pass (not merely snippets):**
1. R. Fagin (1977), *Multivalued Dependencies and a New Normal Form for Relational Databases*, ACM TODS 2(3):262–278. PDF: https://www.comp.nus.edu.sg/~lingtw/papers/fagin.pdf. Read: §2 definition of MVD (p. 265); **Theorem 1** p. 266 (MVD iff join of projections); generalized MVD \(X\twoheadrightarrow Y_1|\cdots|Y_k\) and multiway join pp. 266–267; 4NF definition p. 267; **Theorem 3** p. 268 (nonloss 4NF decomposition); **Proposition 3** p. 271 (tuple exchange/corner condition).
2. S. Abramsky, S. Mansfield, R. Soares Barbosa (2012), *The Cohomology of Non-Locality and Contextuality*, EPTCS 95:1–14, doi:10.4204/EPTCS.95.1; arXiv:1111.3620. PDF read (14 pp.): coefficient presheaf \(F_{\mathbb Z}S_e\) p. 5; **Proposition 4.1**, **4.2** p. 5; **4.3** p. 6; Hardy false positive p. 6; **§8 Limitations** p. 12 (nonvanishing sufficient, not necessary; strongly contextual false positive also exists).
3. A. Atserias, Ph. G. Kolaitis (2023), *Consistency of Relations over Monoids*, arXiv:2312.02023; PDF: https://www.cs.upc.edu/~atserias/papers/consistencymonoids/consistencymonoids.pdf. Read: abstract; §2 definitions of positive commutative monoids and \(K\)-relations (pp. 4–5); **Definition 1** \(k\)-wise consistency p. 7; **Theorem 1** (BFMY Thm 3.4) p. 8; **Theorem 2** p. 9 (acyclicity necessary for all \(K\)); **Definition 4** transportation problem p. 16; **Theorem 3** p. 18 (four equivalent conditions); \(N_2\) truncated monoid §3.2; **Example 13** p. 40 (\(P_3\) fails for \(N_2\); \(R(AC),S(BC)\) inner-consistent but inconsistent).
4. T. Chan, A. Grant (2008), *Non-linear Information Inequalities*, Entropy 10(4):765–775, doi:10.3390/e10040765; https://www.mdpi.com/1099-4300/10/4/765. Read: **Theorem 1** (Matúš infinite family), **Theorem 2** and **Implication 2** (quadratic inequality already implies \(\overline{\Gamma_n^*}\) is not polyhedral for \(n\ge4\)); references to Matúš ISIT 2007 pp. 41–44 and Zhang–Yeung IEEE TIT 44(4):1440–1452.
5. Web searches run (leads and corroboration): "Fagin 1977 multivalued dependencies new normal form join dependency theorem 1 Proposition 3 tuple exchange"; "Boolean rank rectangle covering number minimum number of combinatorial rectangles cover relation support"; "Atserias Kolaitis Consistency of Relations over Monoids transportation property truncated monoid N2 path P3"; "Matus infinitely many information inequalities non-polyhedral entropy region n=4"; "Vamos matroid not almost entropic Zhang-Yeung inequality Matus 2018"; "Abramsky Mansfield Barbosa cohomology non-locality contextuality obstruction sufficient not necessary Hardy". Search corroborated Vámos/Matúš 2018 p. 5 and the Boolean-rank definition, but these two were not re-fetched as full primary text in this pass.

**Verified in Wave-1 C1–C4 (not re-fetched here; cited as prior lane evidence):**
- BFMY 1983, *On the Desirability of Acyclic Database Schemes*, JACM 30(3):479–513, Theorem 3.4 p. 492 and triangle Fig. 4 p. 486 (C3 §2).
- Abramsky–Brandenburger 2011, *The Sheaf-Theoretic Structure of Non-Locality and Contextuality*, New J. Phys. 13:113036, arXiv:1102.0264, Theorem 8.1 pp. 23–24; Prop. 6.1/6.4/7.1 (C4 §6).
- Atserias–Bulatov–Dalmau 2007, *On the Power of k-Consistency*, ICALP 2007, LNCS 4596:279–290, Thms 1–2 p. 7, Lemmas 1–2 pp. 8–10 (C3 §2.4).
- F. Matúš (2007), *Infinitely Many Information Inequalities*, ISIT 2007 pp. 41–44; F. Matúš (2018), *Classes of matroids closed under minors and principal extensions*, Combinatorica 38:935–954, §3 p. 8 eqs. (5)–(6) (Vámos violates Zhang–Yeung, not almost entropic), Thms 1–2, Cor. 1; Abbe–Spirkl 2019; Lněnička–Matúš 2007; Boege et al. 2018 (679 gaussoids, 629 representable, 50 not; Remark 4.3) (C2 §§1–3).
- Tensor/asymptotic spectrum: Christandl–Vrana–Zuiddam 2018 (arXiv:1709.07851, Theorem 1.1); Wigderson–Zuiddam 2025, *Asymptotic spectra*, Chapter 12, Defs. 12.1, 12.6, Thms 12.17, 12.20–12.23 (C1 §5); Kruskal 1977; Landsberg 2012; Verstraete–Murg–Cirac 2008 (C1 §4).
- Round-32/34 certified artifacts: `notes/round26_round32_counterexample_errata.md`; `experiments/round26_round32/data/counterexample_certificate.json`; `experiments/round26_round32/round33/data/projection_certificate.json`; `notes/round26_round32_round33_round34_manuscript.md`; `experiments/round26_round32/round33/round34/data/synthesis_certificate.json`. All Round-32/34 numbers quoted here were re-derived from the JSON certificates with an independent Python check (parity closures/box covers/ranks/E5; incidence defect \(|J_1^{\mathrm{cov}}\setminus E|=1\); layout sum \(133{,}956\); cost deltas).

**Novelty.** No claim of mathematical novelty is made for MVD/4NF corner conditions, acyclicity, transportation property, sheaf cohomology, entropy non-polyhedrality, tensor rank/asymptotic spectra, or the parity examples. The candidate contribution of T9 is (a) the unified obstruction profile \((J_r,\operatorname{ord},\beta,h_E,\text{ranks},\gamma)\) with exact finite separations among its members, (b) the explicit complete-fabric reinterpretation of the Round-32 corner and Round-34 premium as join-geometry and separable-representation costs rather than dynamical or spacetime facts, and (c) the factorization-vs-causation separation and the observation that unrestricted re-factorization trivializes box invariants.

**Residual risks.**
- Round-34 budget theorem is scoped to finite two-component all-shared-action functional realizations; private-action/partial-participation and non-functional/infinite cases are open. Necessary lossless filters are not sufficient; the exclusion uses exhaustive search plus operational DFS (and the auditor regression shows first-witness-only search can miss a lossless realization).
- Boolean-rank terminology and the Vámos/Matúš 2018 pinpoint were corroborated via search plus C2's prior primary read, not re-fetched as full text here (Matúš PDF fetch failed in this pass). The mathematical use of \(\beta\) rests on the elementary definition and direct computations, not on an unverified external theorem.
- Entropy-polymatroid claims concern uniform distributions on supports and the cited general entropy region; no claim is made that uniform-support entropies exhaust all distributions or all realization classes.
- No physical/geometric interpretation is asserted; "factorization geometry" is a lattice/algebraic description geometry, distinct from causal geometry.
