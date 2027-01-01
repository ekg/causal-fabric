# Program C3 — Sheaves, joins, and algebraic varieties of global compatibility

*Wave 1 independent angle. Scope: the compatibility layer only. No prior internal dialectic or round notes were read.*

## Orientation record (per AGENTS.md)

1. **Question from `DIRECTION.md`.** What properties must a causal fabric possess for coherent, extended, generative computation to exist within it? This note addresses the compatibility sub-question: when do local computational descriptions glue into a global description, what obstructs this, when is the global description unique, and which of these properties are intrinsic rather than artifacts of a chosen cover or value algebra.
2. **Alternative explanations, competing formulations, assumptions.** (a) Local-to-global triviality (acyclicity/treewidth, no genuine global constraint); (b) genuine global constraints or cohomological obstructions (contextuality/parity) as either pathology or resource; (c) lossless local reconstruction versus incomplete local projections; (d) dependence on the coefficient algebra (Boolean relations, bags, \(\mathbb Z\)-linear combinations, positive monoids, probabilities). Assumptions: a finite set \(X\) of local sites/variables and a finite hypergraph cover \(\{U_i\}\); local supports are given; no global clock, order, metric, dimension, spatial lattice, or causal topology is assumed. The algebraic-variety formulation assumes a field/domain and is stated as a derived translation, not as a prior-art claim. Only static compatibility is modeled; dynamics and interventions are outside this note.
3. **What counts as advance, boundary, failure.** Advance: a precise separation of (i) pairwise consistency of supports, (ii) existence of a compatible family/global section, (iii) lossless reconstruction of a given global relation, (iv) uniqueness of global sections, and (v) cover-relative versus intrinsic obstruction invariants. Boundary: the triangle parity counterexample, the Hardy vanishing-obstruction counterexample, the \(N_2/P_3\) monoid counterexample, and singleton solution sets as a rigidity boundary. Failure: treating cohomology as a complete test, treating acyclicity as necessary for every coherent cyclic instance, or restating database theorems without connecting them to the fabric/generativity question.
4. **Avoiding proxy metrics.** The twelve equivalent conditions of the BFMY theorem are one structural criterion, not twelve discoveries; theorem and citation counts are not progress. The measure is whether the compatibility requirements of a generative fabric are sharpened and whether boundary counterexamples change the picture.
5. **Unresolved / possible redirection.** Static compatibility is necessary but not sufficient for generativity. Missing: composition/operations on the section space, causal order and dependence, interventions, repair, and a measure of generativity beyond non-singleton solution sets. Findings here should redirect the next objective toward a dynamic/compositional layer rather than more equivalences of the same acyclicity theorem.

## 1. Local descriptions and global compatibility

### 1.1 The assignment sheaf and local supports

Let \(X\) be a finite set of local sites (which could later be events, regions, or variables), and let \(\mathcal U=\{U_1,\dots,U_m\}\) be a finite family of nonempty subsets with \(\bigcup_i U_i=X\). This is a hypergraph \(H=(X,\mathcal U)\). No order, clock, metric, or geometry is assumed on \(X\).

For each \(x\in X\) fix a set \(D_x\) of possible local values. Define the **assignment presheaf**
\[
\mathcal E(U)=\prod_{x\in U} D_x,\qquad
\rho_{V\subseteq U}:\mathcal E(U)\to\mathcal E(V),\quad s\mapsto s|_V .
\]
It is an actual **sheaf** on the poset \((\mathcal P(X),\subseteq)\): if \(\{U_i\}\) covers \(U\) and sections \(s_i\in\mathcal E(U_i)\) satisfy \(s_i|_{U_i\cap U_j}=s_j|_{U_i\cap U_j}\) for all \(i,j\), then there is a unique \(s\in\mathcal E(U)\) with \(s|_{U_i}=s_i\) for all \(i\) (glue graphs of partial functions). This is the sheaf of events of Abramsky–Brandenburger [AB11, §2.2, p. 5].

A **local description** is a relation (support) \(R_i\subseteq\mathcal E(U_i)\). Define the **compatible families**
\[
\operatorname{Compat}(R_\bullet)
=\{ (s_i)\in\prod_i R_i : s_i|_{U_i\cap U_j}=s_j|_{U_i\cap U_j}\ \forall i,j\}
\]
and the **global compatibility set**
\[
\Gamma(R_\bullet)
=\{ s\in\mathcal E(X) : s|_{U_i}\in R_i\ \forall i\}.
\]
Restriction \(s\mapsto (s|_{U_i})\) is a bijection \(\Gamma(R_\bullet)\cong\operatorname{Compat}(R_\bullet)\), by the sheaf property of \(\mathcal E\). Moreover
\[
\Gamma(R_\bullet)=\mathop{\bowtie}_i R_i,
\]
the natural join of the local relations. Thus a global assignment exists exactly when a compatible family exists.

Two elementary distinctions are load-bearing.

- **Gluing is automatic; existence is not.** Any compatible family that exists glues uniquely in \(\mathcal E\). The obstruction is that \(\operatorname{Compat}(R_\bullet)\) (equivalently \(\Gamma(R_\bullet)\)) may be empty.
- **Pairwise consistency of supports is weaker than existence of a compatible family.** Define database-style pairwise consistency by
  \[
  \rho_{U_i\cap U_j}(R_i)=\rho_{U_j\cap U_i}(R_j)\quad\forall i,j.
  \]
  This says projections match as sets; it does not say that one can choose tuples \(s_i\in R_i\) simultaneously agreeing on all overlaps. Section 2.1 gives an explicit counterexample.

The two dual local-to-global questions should not be conflated:

| Problem | Given | Global object | Failure mode |
|---|---|---|---|
| **Constraint compatibility** (this note) | local supports \(R_i\) | \(\Gamma=\mathop{\bowtie}_i R_i\) | \(\Gamma=\varnothing\) although pairwise projections agree |
| **Lossless database decomposition** | global \(R\) and \(R_i=\rho_{U_i}(R)\) | \(\mathop{\bowtie}_i R_i\supseteq R\) | strict inclusion (spurious tuples): local projections lose global correlations |
| **Universal relation** | local \(R_i\) | any \(S\) with \(\rho_{U_i}(S)=R_i\) | none exists, or non-unique; the join is the largest candidate |

The database facts are from Abramsky [AB13, Prop. 2.1–2.3]: natural join is left adjoint to the pair of projections; \(R(A\cup B)\subseteq R|_A\bowtie R|_B\) with equality iff lossless; an instance has a gluing condition iff it has a universal relation; the join is the largest universal relation, but universal relations need not exist or be unique. Aho–Beeri–Ullman [ABU79] give the lossless-join definition and an \(O(n^4)\) test with functional dependencies (Theorem 1); for two relations \(R\triangleleft S\) is lossless iff \(R\cap S\to R\) or \(R\cap S\to S\) (Corollary 1).

### 1.2 Algebraic variety formulation

Suppose \(D_x=k\) is a field (or embed the finite \(D_x\) in a field) and each local description is given by polynomial equations \(f_{ij}(x_{U_i})=0\). Then
\[
V=\{x\in k^X : f_{ij}(x_{U_i})=0\ \forall i,j\}
=\operatorname{Spec}\!\left(k[X]/\textstyle\sum_i I_i k[X]\right)(k)
\]
is an algebraic set (affine variety when the ideal is radical). The local projections \(V_i=\pi_{U_i}(V)\) are constructible in general; their Zariski closures are cut out by the elimination ideals \(I(V)\cap k[U_i]\). The join of the local projections is defined by the ideal generated by those local equations, \(\sum_i (I(V)\cap k[U_i])k[X]\). Therefore
\[
V=\mathop{\bowtie}_i \pi_{U_i}(V)
\]
(losslessness) holds exactly when the global ideal is generated by its local elimination ideals; strict failure means there are **global equations not visible in any local projection**. The set \(\Gamma\) above is precisely the \(k\)-point set \(V\). Every finite-domain CSP is a special case: any finite relation is cut out by polynomial equations over a sufficiently large field via Lagrange interpolation. This algebraic dictionary is derived here as a standard translation and is not claimed as a new result.

A simple witness is the parity relation on \(X=\{A,B,C\}\) over \(\mathbb F_2\):
\[
S=\{000,011,101,110\}=\{A+B+C=0\}.
\]
Its projections on \(AB\) and \(BC\) are full \(\{0,1\}^2\); the join of those projections is all eight tuples. Thus the decomposition of the full relation \(R=\{0,1\}^3\) onto \(AB,BC\) is lossless (\(R\) is the join), while \(S\) has the same projections and is a proper subset, carrying a genuine global constraint. Conversely, if \(S\) itself is the intended global behavior, the local projections are an incomplete description.

## 2. Obstructions, cohomology, and counterexamples

### 2.1 Pairwise consistency does not imply global consistency: the triangle

Let \(X=\{A,B,C\}\), with contexts \(AB,BC,AC\). Put
\[
R_1=\{(0,0),(1,1)\}\text{ on }AB,\qquad
R_2=\{(0,0),(1,1)\}\text{ on }BC,\qquad
R_3=\{(0,1),(1,0)\}\text{ on }AC.
\]
All three pairwise projections on the shared attribute are \(\{0,1\}\), so the instance is pairwise consistent. Yet
\[
R_1\bowtie R_2\bowtie R_3=\varnothing:
\]
\(R_1\) forces \(A=B\), \(R_2\) forces \(B=C\), and \(R_3\) forces \(A\ne C\). Equivalently, over \(\mathbb F_2\) the local equations \(A+B=0\), \(B+C=0\), \(A+C=1\) sum to \(0=1\). The cover \(\{AB,BC,AC\}\) has the nerve of a 3-cycle, so its \(H^1\) has a cycle class; the XOR contradiction is the concrete 1-cocycle.

This is the standard counterexample in Beeri–Fagin–Maier–Mendelzon–Ullman–Yannakakis [BFMY81, §IV, p. 358] and Beeri–Fagin–Maier–Yannakakis [BFMY83, p. 486, Fig. 4]; Atserias–Kolaitis [AK25, §4, p. 7] use the relabeled version \(R_1=\{(0,0),(1,1)\}\), \(R_2=\{(0,1),(1,0)\}\), \(R_3=\{(0,0),(1,1)\}\). The triangle is \(\alpha\)-cyclic (not conformal; [AK25, p. 9]).

### 2.2 Structural sufficient condition: acyclicity

For standard relations, the BFMY theorem characterizes when pairwise consistency is sufficient for global consistency. Beeri–Fagin–Maier–Yannakakis [BFMY83, Theorem 3.4, p. 492] prove the equivalence of twelve conditions, including:

1. \(R\) is an acyclic hypergraph;
2. \(R\) is closed-acyclic;
3. \(R\) is chordal and conformal;
4. Graham's reduction succeeds;
5. the join dependency \(\bowtie R\) is equivalent to a set of multivalued dependencies;
6. \(\bowtie R\) is equivalent to a conflict-free set of multivalued dependencies;
7. every pairwise consistent database over \(R\) is globally consistent;
8. every database over \(R\) has a full reducer;
9. \(R\) has a join tree;
10. \(R\) has the running intersection property;
11. \(R\) has a monotone join expression;
12. \(R\) has a monotone, sequential join expression.

The STOC version [BFMY81, Theorem 1, p. 358] lists nine equivalent conditions; Atserias–Kolaitis [AK23, Theorem 1] and [AK25, Theorem 1] restate five of them. Thus, on an acyclic schema, pairwise consistency is equivalent to global consistency, and a join tree gives a witness. Acyclicity is testable in polynomial time (Graham reduction / GYO). In contrast, deciding whether a given database instance is globally consistent is NP-complete in general (Honeyman et al., cited in [BFMY83, p. 486]).

Qualifications: acyclicity is a property of the **schema**, so a cyclic schema can still have a particular globally consistent instance; conversely, if a schema has the local-to-global property for all standard relations, it must be acyclic ([BFMY83, Theorem 3.4]; restated as necessity in [AK23, Theorem 2]). For binary schemas, all hypergraph acyclicity notions reduce to ordinary graph acyclicity [Fagin83, pp. 515, 530]; treewidth \(1\) is the corresponding graph notion used below.

Fagin [Fagin83, Theorem 6.1, p. 528] refines this with a strict hierarchy:
\[
\text{Berge-acyclic}\ \Longrightarrow\ \gamma\text{-acyclic}\ \Longrightarrow\ \beta\text{-acyclic}\ \Longrightarrow\ \alpha\text{-acyclic},
\]
with none of the converses holding. \(\alpha\)-acyclicity is the BFMY criterion above. Stronger degrees control stronger properties: \(\gamma\)-acyclicity is equivalent to seven properties including uniqueness of every \(X\)-relationship for every consistent database and monotonicity of every connected join expression [Fagin83, Theorem 8.1, p. 538]. This hierarchy is central to the uniqueness discussion.

### 2.3 The Čech-cohomological obstruction

Abramsky–Mansfield–Barbosa [AMB12] turn compatible-family extension into a cohomology class. For a cover \(\mathcal U=\{C_1,\dots,C_n\}\) and an abelian presheaf \(F\), the Čech cochain complex
\[
C^q(\mathcal U,F)=\prod_{\sigma\in N(\mathcal U)_q}F(|\sigma|),
\qquad
\delta^q:C^q\to C^{q+1}
\]
with the usual alternating restriction formula satisfies \(\delta^{q+1}\delta^q=0\) (Proposition 3.1). Its zeroth cohomology is in bijection with compatible families (Proposition 3.2); the relative version for a context appears in Proposition 3.3 [AMB12, §3, pp. 3–4].

For a support presheaf \(S_e\) of an empirical model, let \(F=F_{\mathbb Z}S_e\) be the free abelian-group presheaf generated by local sections. Fix \(s_1\in S_e(C_1)\) and choose \(s_i\in S_e(C_i)\) agreeing with \(s_1\) on \(C_1\cap C_i\); put \(c=(s_1,\dots,s_n)\) and \(z=\delta^0 c\). Then:

- \(z\) is a cocycle in the relative presheaf \(\bar F_{C_1}\), so it defines \(\gamma(s_1)=[z]\in H^1(\mathcal U,\bar F_{C_1})\) [AMB12, Proposition 4.1].
- \(\gamma(s_1)=0\) iff there is a compatible family \(\{r_i\in F(C_i)\}\) of **\(\mathbb Z\)-linear combinations** of local sections with \(r_1=s_1\) [AMB12, Proposition 4.2].
- If \(s_1\) is possibilistically extendable to a compatible family of actual sections, then \(\gamma(s_1)=0\) [AMB12, Proposition 4.3].

Hence **nonvanishing \(\gamma\) is a sound certificate that no compatible family/global section extending \(s_1\) exists**. The converse fails. In the Hardy model [AMB12, §5, p. 6], \(\gamma(s_1)=0\) is witnessed by the formal combination \(r_1=s_1\), \(r_2=s_6+s_7-s_8\), \(r_3=s_{11}\), \(r_4=s_{15}\), although no compatible family of actual sections extends \(s_1\). The authors explicitly note that the cohomological condition is sufficient but not necessary, and that vanishing can be a false positive for extendability even in strongly contextual models [AMB12, §8, pp. 12–13].

In the probabilistic setting, Abramsky–Brandenburger [AB11, Theorem 8.1, pp. 23–24] prove that an empirical model has a realization by a factorizable hidden-variable model iff it has a global section; contextuality/non-locality is exactly failure of global-section existence. Their Proposition 6.4 identifies maximal contextuality with unsatisfiability of the associated CSP, and Proposition 7.1 gives the GCD parity condition (for a global section, \(\gcd\{|\mathcal M(m)|\mid m\in X\}\) must divide \(|\mathcal M|\)). This shows that the same sheaf formalism covers deterministic/Boolean, possibilistic, probabilistic, and \(\mathbb Z\)-linear readings; the obstruction tests are not equally complete across them.

Ó Conghaile [ÓC22] adapts the cohomological construction to CSP. Let \(H_k(A,B)\) be the presheaf of partial homomorphisms from \(A\) to \(B\) with domain size at most \(k\). Then \((A,B)\in\mathrm{CSP}\) iff \(H_k(A,B)\) has a global section for \(k\) at least the maximum relation arity (Lemma 2; Observation 1 for the full presheaf). \(k\)-consistency corresponds to a nonempty flasque subpresheaf of \(H_k(A,B)\) (Proposition 3), and the cohomological test is **\(\mathbb Z\)-extendability**: compatible families of formal \(\mathbb Z\)-linear combinations satisfy a polynomial-size linear system, decidable in polynomial time [ÓC22, §4.2, p. 8]. A local section is \(\mathbb Z\)-extendable iff its cohomological obstruction vanishes; non-\(\mathbb Z\)-extendability is a sound obstruction, while \(\mathbb Z\)-extendability is necessary but not sufficient in general (Observation 21; Observation 20; Appendix C). The resulting cohomological \(k\)-consistency is strictly stronger than classical \(k\)-consistency and decides every finite-ring-representable CSP for some \(k\) [ÓC22, Theorem 8, pp. 11, 23–24; Theorem 23–24].

Two cautions are essential for Program C3:

1. The class \(\gamma(s_1)\in H^1(\mathcal U,\bar F_{C_1})\) is **cover- and coefficient-relative**. It lives on the chosen cover and depends on the linearization \(F_{\mathbb Z}S_e\). It is not a complete invariant of extendability.
2. The genuine set-valued extension relation—does a compatible family of actual local sections exist?—is the primitive notion. Cohomology is a computable linear relaxation/certificate.

### 2.4 Parity obstructions beyond acyclicity: \(k\)-consistency and treewidth

Atserias–Bulatov–Dalmau [ABD07] characterize exactly when \(k\)-consistency solves a CSP instance family. In their convention (partial solutions of size at most \(k+1\); §3, p. 5):

- **Theorem 1** ([ABD07, p. 7], quoting [6]): if \(\operatorname{core}(A)\) has treewidth at most \(k\), then \(A\) has \(k\)-width (i.e., \(k\)-consistency solves \(\mathrm{CSP}(A,*)\)).
- **Theorem 2** ([ABD07, p. 7]): if \(A\) has \(k\)-width, then \(\operatorname{core}(A)\) has treewidth at most \(k\).

The converse proof is a structural parity obstruction. For a core \(A\) with Gaifman graph \(G\) of treewidth at least \(k+1\), define \(B(A)\): a vertex is a pair \((a,(b_e))\) assigning \(0/1\) values to the edges incident to \(a\), with even parity at every \(a\ne a_0\) and odd parity at a distinguished \(a_0\); relations enforce agreement on shared edges. There is no homomorphism \(A\to B(A)\): summing all vertex parity equations gives \(2\sum_e x_e\equiv 1\pmod 2\) [ABD07, Lemma 1, pp. 8–9]. Yet \(k\)-consistency accepts: a bramble of order at least \(k+2\) lets Duplicator win the \((k+1)\)-pebble game (Lemma 2 and proof, pp. 9–10). This is the graph/parity analogue of the triangle and of the GCD/parity proofs in [AB11, Proposition 7.1].

For binary schemas, treewidth \(1\) is ordinary graph acyclicity; the triangle of §2.1 is the smallest cyclic obstruction. For general CSP scopes, treewidth is the appropriate quantitative refinement, not the hypergraph \(\alpha\)-acyclicity of BFMY.

### 2.5 Coefficient algebra matters: from Boolean relations to monoids and witness functions

The clean BFMY equivalence is not invariant under arbitrary changes of value algebra. Atserias–Kolaitis [AK23] study \(K\)-relations where annotations come from a positive commutative monoid \(K=(\!K,+ ,0)\), with marginalization using \(+\).

- **Theorem 2** [AK23, p. 9]: for every positive commutative monoid \(K\), if a hypergraph \(H\) has the local-to-global consistency property for \(K\)-relations, then \(H\) is acyclic. So acyclicity is always necessary.
- **Theorem 3** [AK23, p. 18]: the following are equivalent: (1) \(K\) has the **transportation property** (every balanced \(m\times n\) transportation problem over \(K\) has a solution); (2) \(K\) has the inner consistency property; (3) every acyclic hypergraph has the local-to-global consistency property for \(K\)-relations; (4) the path-of-length-three hypergraph \(P_3\) has it. The Boolean monoid \(\mathbb B\), the bag monoid \(\mathbb N\), \(\mathbb R_{\ge0}\), min/max, power-set and free commutative monoids have the transportation property; the truncated monoid \(N_2=(\{0,1,2\},\oplus,0)\) with \(1\oplus1=2\) does not. For \(N_2\), the acyclic path \(P_3\) already fails local-to-global (Proposition 1, p. 14).
- **Theorem 4** [AK23]: acyclicity is equivalent to local-to-global consistency up to the free cover for all positive commutative monoids \(K\).

The recent follow-up [AK25] generalizes \(\gamma\)-acyclicity to annotated relations. A **consistency witness function** \(W\) takes two \(K\)-relations \(R,S\) to a \(K\)-relation \(W(R,S)\) that is a consistency witness whenever \(R,S\) are consistent; standard join is a consistency witness function for \(\mathbb B\) but not for bags [AK23, §1; AK25, §3]. For **\(c\)-join expressions** built from a witness function:

- if every connected sequential \(c\)-join expression over \(H\) is monotone on \(K\), then \(H\) is \(\gamma\)-acyclic [AK25, Theorem 7];
- if \(K\) has the transportation property and \(H\) is \(\gamma\)-acyclic, then every connected sequential \(c\)-join expression is strongly monotone on \(K\) [AK25, Theorem 8];
- this gives an equivalence [AK25, Corollary 2], and the transportation property is itself characterized by monotonicity of connected sequential \(c\)-join expressions over acyclic schemas (the path \(P_3\) suffices) [AK25, Theorem 9].

Consequence for C3: "lossless join" and "local-to-global consistency" are not single representation-independent properties. They are relative to the algebra of local descriptions and to the chosen consistency-witness/join operation. The Boolean set-relation case is the best-behaved; bags/probabilities/provenance monoids require extra conditions (transportation) or weaker conclusions (free-cover consistency).

## 3. Uniqueness of global assignments

There are four distinct uniqueness notions; conflating them is a common error.

1. **Uniqueness of gluing (sheaf separation).** For the assignment sheaf \(\mathcal E\), a compatible family on a cover has at most one gluing, and any global section is determined by its restrictions. If \(\Gamma(R_\bullet)\neq\varnothing\), every compatible family corresponds to exactly one global assignment. This is automatic and does not say \(\Gamma\) is a singleton.
2. **Uniqueness of extension of a given local section.** A local section \(s_i\in R_i\) may have zero, one, or many global extensions. Logical contextuality is the zero case [AB11; AMB12]; uniqueness of extension is the one case; ambiguity is the many case. This is a pointwise property, not a property of \(\Gamma\) as a whole.
3. **Canonical/largest universal relation versus unique universal relation.** Given local \(R_i\), the join \(\bowtie_i R_i\) is the largest relation with those projections; if a universal relation exists, the join is one [AB13, Proposition 2.3]. But the universal relation need not be unique even when the join is lossless: for \(X=ABC\), \(R=\{0,1\}^3\) is losslessly reconstructed from its full \(AB\) and \(BC\) projections, while the parity subset \(S=\{000,011,101,110\}\) of §1.2 has the same projections and is a proper universal relation. So "the intended global relation equals the join" does not imply "there is a unique global relation with those projections."
4. **Unique global section (\(|\Gamma(R_\bullet)|=1\)).** This is the CSP/compatibility-variety notion: the local supports admit exactly one global assignment. In the algebraic formulation over an algebraically closed field, this means the vanishing ideal \(I(V)\) is maximal (the quotient coordinate ring is \(k\)); dimension \(0\) is weaker (for example \(x^2-1=0\) has two points). A singleton \(\Gamma\) is a rigidity boundary: there is no static diversity of globally compatible assignments. Whether coherent generative computation requires \(|\Gamma|>1\), or only a family of sheaves/operations, is a hypothesis for the next layer, not a theorem established here.

Fagin's \(\gamma\)-acyclicity sits at the level of "unique relationships," not "unique universal relation" and not "unique global section." [Fagin83, Theorem 8.1, p. 538] proves equivalence of: (1) \(\gamma\)-acyclicity; (2) every connected join expression monotone; (3) every connected sequential join expression monotone; (4) the join dependency implies every connected subset has a lossless join; (5) there is a unique relationship among each set of attributes for each consistent database; (6) loop-free Bachman diagram; (7) unique minimal connection among each set of nodes. Because \(\gamma\)-acyclicity is strictly stronger than \(\alpha\)-acyclicity ([Fagin83, Theorem 6.1]), \(\alpha\)-acyclic schemes can violate the uniqueness of relationships property; Fagin's Figure 13 example (supplier–part–project connection trap, [Fagin83, p. 534]) is \(\alpha\)-acyclic but \(\gamma\)-cyclic. The work/home-city example [Fagin83, p. 535] shows two distinct \(\{EMP,CITY\}\) relationships in a scheme with duplicated attribute names, removed by renaming to distinguish work city from home city. These are concrete boundaries for uniqueness claims.

## 4. Representation-independent and representation-relative invariants

| Candidate invariant | Definition | Dependence on presentation | Primary source |
|---|---|---|---|
| Global-section set \(\Gamma(R_\bullet)\) | solutions/global assignments | intrinsic to the constraint system; independent of a chosen cover only when the same sheaf/constraints are used | [AB11, §2.2]; [AMB12, Prop. 3.2] |
| Nonemptiness of \(\Gamma\); extendability of a local section | existence of compatible family | intrinsic (with fixed local constraints and value algebra) | [BFMY83, Thm 3.4]; [AB11, §3] |
| \(|\Gamma|\), dimension/components of the variety | number/shape of global sections | intrinsic to \(V\) over the chosen field/domain; dimension \(0\not\Rightarrow|\Gamma|=1\) | derived; standard algebraic geometry |
| Intrinsic sheaf cohomology \(H^q(X,F)\) | right derived functors of global sections; \(H^0=\Gamma\) | independent of chosen cover (for a sheaf) | [Stacks, Tag 03OW, 03OY]; [HG19, Thm 3.1] for cellular case |
| Čech cohomology \(\check H^q(\mathcal U,F)\) and class \(\gamma(s)\) | cochains on a fixed cover | cover-relative; direct limit over refinements is intrinsic; equality with sheaf cohomology on Leray/acyclic covers; nonzero \(\gamma\) is sound but incomplete | [AMB12, §3–5, §8]; [Stacks, Tag 03OW] |
| Acyclicity degree (\(\alpha,\beta,\gamma\), Berge) | hypergraph/hypergraph-presentation property | combinatorial invariant of the chosen local-scope hypergraph; not invariant under arbitrary recoding of locality; strict hierarchy | [Fagin83, Thm 6.1]; [BFMY83, Thm 3.4] |
| Lossless-join defect | strict inclusion \(R\subsetneq\bowtie_i\rho_{U_i}(R)\) | property of \((R,\mathcal U)\); changes under cover change | [ABU79, Thm 1]; [AB13, Prop. 2.1–2.3] |
| Transportation property of coefficient algebra \(K\) | every balanced transportation instance over \(K\) solvable | invariant of \(K\) (not of the schema); decides when acyclicity \(\Leftrightarrow\) local-to-global | [AK23, Thm 3]; [AK25, Thm 9] |
| Cellular sheaf Laplacian spectrum | \(L_{\mathcal F}^k=(\delta^k)^*\delta^k+\delta^{k-1}(\delta^{k-1})^*\); \(\ker\Delta_k\cong H^k\) | invariant under weighted sheaf isomorphism; not complete: non-isomorphic sheaves can share a Laplacian | [HG19, Def. 2.4–2.5, Thm 3.1, Fig. 3.1] |

The practical conclusion is:

- The **primitive intrinsic objects** are the global-section set \(\Gamma\) (or the algebraic variety \(V\)) and the extension relation for local sections. Nonemptiness, cardinality/dimension (over a fixed domain), and the intrinsic cohomology of the associated sheaf are candidate representation-independent invariants.
- **Cover-relative data** include Čech \(\check H^q(\mathcal U,F)\), the obstruction class \(\gamma(s)\) as computed on one cover, the graph/hypergraph acyclicity degree of a chosen locality presentation, and the lossless-join defect of a chosen decomposition. These are useful diagnostics and certificates, not intrinsic laws of the fabric.
- Passing to refinements/direct limits, or using a Leray cover, is the standard way to obtain intrinsic cohomology from Čech data; for a sheaf, degree-zero cohomology always agrees with global sections (compatible families glue uniquely). The Stacks Project comparison is stated for sites/sheaves; the finite cover complex above is the same construction [Stacks, Tag 03OW, 03OY].
- A spectral invariant (sheaf Laplacian) is not complete either: Hansen–Ghrist's Figure 3.1 gives two non-isomorphic sheaves with the same Laplacian, so one cannot "hear the shape of a sheaf" [HG19, Fig. 3.1]. For a causal-fabric theory, this is a warning against using a single spectral or scalar invariant as a proxy for the organization.

## 5. Consequences for the central question (Program C3 hypothesis)

Subject to the qualifications above, the compatibility layer imposes the following requirements on a causal fabric capable of coherent, extended, generative computation.

1. **Locality presentation.** The fabric must support some cover/site of overlapping local contexts with restriction maps, without presupposing a global clock, foliation, spatial lattice, or metric. In this note that is an unordered hypergraph \(\mathcal U=\{U_i\}\); local computational descriptions are supports \(R_i\) on these contexts.
2. **Coherence/existence.** At least one global section must exist for any admissible family of local descriptions that the fabric claims to realize jointly. Local checks (pairwise projections, \(k\)-consistency) are sufficient only in restricted structural regimes: acyclic schemas for standard relations [BFMY83, Thm 3.4], or cores of treewidth \(\le k\) for \(k\)-consistency [ABD07, Thms 1–2]. Outside these regimes, parity/cohomological obstructions can prevent coherent global realization even when every local context is individually consistent (§2.1, §2.4).
3. **Losslessness versus hidden global structure.** If the fabric's global computation is to be recovered from its local descriptions, the decomposition must be lossless (\(R=\bowtie_i \rho_{U_i}(R)\)); otherwise there are global constraints not visible in any local projection. But such global constraints are not automatically defects: they can be the resource that supports non-local coordination, memory, or contextuality. The sheaf formalism is designed to distinguish "local descriptions are incomplete" from "local descriptions are inconsistent." A cyclic fabric with a nonempty global section can be coherent; a cyclic fabric with empty \(\Gamma\) is obstructed.
4. **Generativity beyond static coherence.** Existence of a global section is necessary but static. A singleton \(\Gamma\) is a rigidity boundary; a nontrivial space of global sections, or a family of compatible sheaves with admissible local interventions and composition, is a more plausible locus for generativity. This note does not establish a sufficient condition; it isolates what must be added.
5. **Representation independence.** Properties attributed to the fabric itself must be formulated on \(\Gamma\)/the solution variety and the associated sheaf, not on a chosen cover or a chosen coefficient algebra. In particular, \(\alpha/\beta/\gamma\) acyclicity and cover-level cohomology classes are presentation-relative diagnostics; the coefficient algebra's transportation property controls when acyclicity is even sufficient for local-to-global consistency (§2.5). Any claimed necessary property of causal fabrics should specify its invariance class.

Competing interpretations that remain open: (i) local-to-global triviality (acyclic/tree-like dependency) as the organizing principle; (ii) genuine global constraints/cohomology as the source of coherent computation; (iii) contextuality/parity as a resource rather than a pathology. The triangle, Hardy, \(N_2/P_3\), and parity-homomorphism examples show that these alternatives are mathematically distinct and cannot be collapsed into a single scalar "compatibility" measure.

What remains unresolved: the relation of this static compatibility layer to causal order, composition of computations, interventions, repair, and sustained generativity; whether cyclic global constraints can support extended computation; and how to define a representation-independent generativity invariant that does not reward static or endlessly noisy behavior. These are the next objectives rather than conclusions of this note.

## 6. Literature-search provenance (neighboring fields and citation trail)

Searches included: "sheaf theory relational databases lossless join", "cellular sheaves cohomology obstruction global sections", "acyclic database schemes lossless join Beeri Fagin Maier Yannakakis", "local consistency global consistency constraint satisfaction bounded width", "sheaf-theoretic contextuality cohomology obstruction", "algebraic variety globally compatible assignments constraint satisfaction", "gamma acyclicity annotated relations consistency witness functions", "consistency relations over monoids", and "generalized hypertree width local consistency". Adjacent fields checked: quantum contextuality (Abramsky–Brandenburger), finite model theory/CSP approximations (Atserias–Bulatov–Dalmau; Ó Conghaile), universal algebra/annotated databases (Atserias–Kolaitis), cellular sheaf spectral theory (Hansen–Ghrist), and algebraic geometry of polynomial constraint systems.

Citation trail followed backward and forward: [AB11] → [AMB12] → [ÓC22] → [ABD07]; [BFMY81] → [BFMY83] → [Fagin83] → [AK23] → [AK25]; [ABU79] → [BFMY83]. Access failures: the journal PDF for [BFMY83] was read from an author/IBM-hosted copy; `cse.unl.edu` and `upf.edu` links returned 403, so the verified copies used were the IBM S3 mirror for BFMY83/Fagin83 and the author's UPC copy for [ABD07]. No claim of novelty is made for the algebraic-variety translation; the prior-art claims are the cited theorems and counterexamples.

## 7. Bibliography (primary sources read)

1. **Aho, A. V., Beeri, C., Ullman, J. D.** (1979). "The Theory of Joins in Relational Databases." *ACM Transactions on Database Systems* 4(3): 297–314. Consulted extended abstract PDF: `https://harrymoreno.com/assets/greatPapersInCompSci/7.1_-_The_theory_of_joins_in_relational_databases-A._V._Aho%2C_C._Beeri%2CJ.D._Ullman.pdf` (Theorems 1–2, Corollary 1, Theorem 5, pp. 107–112).
2. **Beeri, C., Fagin, R., Maier, D., Mendelzon, A. O., Ullman, J. D., Yannakakis, M.** (1981). "Properties of Acyclic Database Schemes." *Proceedings of the 13th Annual ACM Symposium on Theory of Computing (STOC 1981)*, pp. 355–362. URL: `https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-stoc81.pdf` (Theorem 1; §IV triangle counterexample).
3. **Beeri, C., Fagin, R., Maier, D., Yannakakis, M.** (1983). "On the Desirability of Acyclic Database Schemes." *Journal of the ACM* 30(3): 479–513. URL: `https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-jacm83a.pdf` (Theorem 3.4, p. 492; triangle Fig. 4, p. 486; NP-completeness remark p. 486).
4. **Fagin, R.** (1983). "Degrees of Acyclicity for Hypergraphs and Relational Database Schemes." *Journal of the ACM* 30(3): 514–550. URL: `https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-jacm83b.pdf` (Theorem 4.1; Theorem 6.1, p. 528; Theorem 7.1; Theorem 8.1, p. 538; Figures 13–21 examples).
5. **Maier, D.** (1983). *The Theory of Relational Databases*, Chapter 13 "Acyclic Database Schemes." Computer Science Press. URL: `https://web.cecs.pdx.edu/~maier/TheoryBook/MAIER/C13.pdf` (Theorem 13.2 listing ten equivalent conditions; secondary restatement).
6. **Abramsky, S., Brandenburger, A.** (2011). "The Sheaf-Theoretic Structure of Non-Locality and Contextuality." *New Journal of Physics* 13: 113036. DOI: `10.1088/1367-2630/13/11/113036`; arXiv: `1102.0264` (v7). §2.2 event sheaf; Theorem 8.1; Proposition 6.4; Proposition 7.1.
7. **Abramsky, S., Mansfield, S., Barbosa, R. S.** (2012). "The Cohomology of Non-Locality and Contextuality." *EPTCS* 95: 1–14. DOI: `10.4204/EPTCS.95.1`; arXiv: `1111.3620`. §3 Propositions 3.1–3.3; §4 Propositions 4.1–4.3; §5 Hardy false positive; §8 limitations.
8. **Abramsky, S.** (2013). "Relational Databases and Bell's Theorem." In *In Search of Elegance in the Theory and Practice of Computation: Essays Dedicated to Peter Buneman*, pp. 13–35. arXiv: `1208.6416`. §2.2–2.3 Propositions 2.1–2.3; natural join as left adjoint; relational presheaf not a sheaf; universal relations.
9. **Atserias, A., Bulatov, A. A., Dalmau, V.** (2007). "On the Power of k-Consistency." *ICALP 2007*, LNCS 4596, pp. 279–290. DOI: `10.1007/978-3-540-73420-8_26`. URL: `https://www.cs.upc.edu/~atserias/papers/abd07-k-width/abd07-k-width.pdf` (Theorem 1, Theorem 2; proof of Theorem 2 with parity structure \(B(A)\), Lemmas 1–2, pp. 8–10).
10. **Ó Conghaile, A.** (2022). "Cohomology in Constraint Satisfaction and Structure Isomorphism." *MFCS 2022*, LIPIcs 241, pp. 75:1–75:16. DOI: `10.4230/LIPIcs.MFCS.2022.75`; arXiv: `2206.15253`. Observation 1; Lemma 2; Proposition 3; §4.2; Observation 21; Theorem 8; Theorems 23–25.
11. **Atserias, A., Kolaitis, Ph. G.** (2023). "Consistency of Relations over Monoids." arXiv: `2312.02023`; *Journal of the ACM* 72(3), Article 18 (2025). Theorem 1; Theorem 2, p. 9; Theorem 3, p. 18; Theorem 4; Proposition 1, p. 14; §3.2.
12. **Atserias, A., Kolaitis, Ph. G.** (2025). "Gamma Acyclicity, Annotated Relations, and Consistency Witness Functions." arXiv: `2509.19621`; to appear in *ICDT 2026*. Theorem 1; Theorem 2; Theorem 7; Theorem 8; Corollary 2; Theorem 9; §4 triangle example p. 7.
13. **Hansen, J., Ghrist, R.** (2019). "Toward a Spectral Theory of Cellular Sheaves." *Journal of Applied and Computational Topology* 3: 315–358; arXiv: `1808.01513`; DOI: `10.1007/s41468-019-00038-7`. Definitions 2.4–2.5; Theorem 3.1; Figure 3.1 ("one cannot hear the shape of a sheaf").
14. **The Stacks Project.** Tags `03OW` (Theorem 59.19.2, Čech-to-sheaf spectral sequence) and `03OY` (Theorem 59.22.4, comparison of cohomology on sites; Lemma 59.22.3 locality). URLs: `https://stacks.math.columbia.edu/tag/03OW`, `https://stacks.math.columbia.edu/tag/03OY`.
