# T4 (Wave 4) — Finite-Dimensional Classical/Quantum Observer Bridge: Embedding, Retraction Obstructions, and Invariant Transfer

*Wave-4 theory angle T4 (exact classical/quantum observer bridge). Timeboxed synthesis.*

**Evidence tags.** **[P]** primary text read in this pass (section/equation/theorem/page stated); **[P-A]** primary abstract or excerpt only; **[A]** abstract/metadata only, inherited; **[W2]/[W3]** Wave-2/Wave-3 report read in this pass, primary trail inherited; **[D]** derived statement/proof of this note; **[OPEN]** unresolved. No novelty is claimed for diagonal embedding/pinching, process matrices, causal witnesses, the Mermin square, or the sheaf formulation of contextuality; those are standard. The derived packaging is Theorem 2 (Hadamard non-functoriality), Theorem 3 (Mermin-square non-landing), Definition 4 (observer substructure), and Theorem 4 (transfer/failure ledger).

## 0. Orientation record (per `AGENTS.md`)

1. **Conceptual question (`DIRECTION.md`).** What must a causal fabric possess for coherent, extended, generative computation, and which properties are compatible with local computational relationships? This note asks the bridge question squarely: is the classical definite possibility fabric a specialization/retract of an operator-valued process/presheaf layer, and what happens to embedded observers and Wave-2/3 invariants when causal order is indefinite or the global Boolean section is empty?

2. **Alternatives and assumptions.** Candidates compared: (i) classical definite possibility fabric `(E, C)` with hereditary configurations and a selected history; (ii) its diagonal image inside finite-dimensional process matrices; (iii) general finite-dimensional process matrices (OCB); (iv) presheaves of local operator sections over a site of contexts (Abramsky–Brandenburger; Gogioso–Pinzani); (v) indefiniteness via process-matrix causal nonseparability and via empty Boolean global section. Declared hypotheses: finite local alphabets and finite-dimensional Hilbert spaces; a declared laboratory/context partition; a chosen pointer basis or local joint eigenbasis. No global clock, foliation, metric, dimension or spacetime geometry is assumed. Finite labs only; infinite-dimensional/C*-algebraic extensions are outside the proved statements.

3. **What counts as advance, boundary, failure.** Advance: an explicit finite-dimensional retraction theorem on the diagonal definite-order sector (Theorem 1); an exact functorial obstruction (Theorem 2); a state-independent contextual obstruction to landing in global classical sections (Theorem 3); an operational definition of an observer substructure in indefinite-order/contextual models (Definition 4); and a proved transfer/failure ledger for kernel, causal horizon, influence-ancestry, finite-state bound, and generativity flags (Theorem 4). Boundary: the bridge is *partial and non-canonical*. Failure: claiming that all diagonal processes are definite-order (fails for ≥3 parties), that pinching is a channel functor (fails), that contextual models retract to global classical histories (fails), or that finite Hilbert dimension yields a finite operational-type set (fails).

4. **Avoiding proxy progress.** No theorem count or checklist is progress. The measure is whether the bridge changes what an embedded observer can record and which Wave-2/3 invariants are safe. Where a statement is standard linear algebra (pinching) or a direct application of a cited theorem, it is labelled as such; the load-bearing content is the four obstructions and the transfer ledger.

5. **Unresolved and redirection.** No encoding-free/canonical bridge; no non-vacuous process-level generativity predicate; no operator-valued fibration/covering-twins theorem; no infinite-dimensional/finite-witness theorem. These are recorded as [OPEN] in §6 rather than converted into further targets.

## 1. The two carriers and the finite-dimensional bridge

### 1.1 Classical definite possibility fabric

**D1.** A *finite classical definite possibility fabric* is \(\mathcal F=(E,\mathcal C,O,\mathrm{Op})\), where \(E\) is finite, \(\mathcal C\subseteq\mathcal P(E)\) is a rooted hereditary family of configurations (Winskel-style; W2 T3/L8), \(O\) is a finite local alphabet, and \(\mathrm{Op}\) is a declared set of classical local operations (stochastic maps or deterministic maps). Its event presheaf is
\[
F_{\mathcal C}(U)=\{C\cap U:C\in\mathcal C\},\qquad \Gamma(F_{\mathcal C})\cong\mathcal C .
\]
A *definite history* is a selected \(h\in\mathcal C\); the full possibility fabric retains all conflicting histories, so conflict means no single valuation contains all events, not \(\Gamma=\varnothing\) (W3 T8 §2.1; W2 T4 §2.1).

### 1.2 Finite-dimensional operator-valued process/presheaf layer

**D2.** Fix \(N\) local laboratories \(A^1,\dots,A^N\), each with finite-dimensional input/output Hilbert spaces \(\mathcal H^{i_I},\mathcal H^{i_O}\), and pointer bases. A *process matrix* is a Hermitian operator
\[
W\in \bigotimes_{i=1}^N \mathcal B(\mathcal H^{i_I}\otimes\mathcal H^{i_O})
\]
satisfying \(W\ge 0\) and \(\operatorname{Tr}[W(M^1\otimes\cdots\otimes M^N)]=1\) for all local CPTP Choi operators \(M^i\) (OCB Eqs. (4)–(5), arXiv:1105.4464v3; Araújo et al. Eqs. (4)–(6), arXiv:1506.03776v2). The probability rule for local instruments is OCB Eq. (3). A *finite-dimensional operator-valued presheaf* is a site \(\mathscr C\) of local contexts/laboratories \(U\) with finite-dimensional algebras \(\mathcal A(U)\cong M_{d_U}\) and restriction maps (partial trace or algebra restriction), together with a global state/process object and local sections; a presheaf of contexts in the sense of Abramsky–Brandenburger and Gogioso–Pinzani is the scalar/Boolean or probabilistic shadow of this layer.

### 1.3 Diagonal embedding and pinching

**D3.** Fix a rank-one product pointer basis \(\{|\lambda\rangle\}\) of the total operator space. Define
\[
E:\text{classical tables}\longrightarrow\{\text{diagonal operators}\},\qquad
\Pi(X)=\sum_\lambda |\lambda\rangle\langle\lambda|\,X\,|\lambda\rangle\langle\lambda| .
\]
On one local alphabet \(O\), \(E:\ell^\infty(O)\hookrightarrow\mathcal B(\mathbb C^{|O|})\), \(f\mapsto\sum_o f(o)|o\rangle\langle o|\), and \(\Pi(X)=(\langle o|X|o\rangle)_{o\in O}\) is the pinching (conditional expectation). Extend both to product bases on all laboratories.

## 2. Exact transfer and obstruction theorems

### Theorem 1 (diagonal retraction on states, effects and process tables). [D; standard pinching]

1. **Local.** \(E\) is a unital \(*\)-homomorphism; \(\Pi\) is CPTP, self-adjoint, and \(\Pi\circ E=\mathrm{id}\). On states/effects, \(\Pi_*(E_*(p))=p\), and \(E,\Pi\) are adjoint with respect to the Born pairing: \(\operatorname{Tr}[E(p)\rho]=\langle p,\Pi(\rho)\rangle\).
2. **Processes.** If \(W\) is a valid finite-dimensional process matrix, then \(\Pi(W)\ge0\) is a valid diagonal process matrix, and for every product of diagonal local CPTP instruments \(M=M^1\otimes\cdots\otimes M^N\),
   \[
   \operatorname{Tr}[\Pi(W)M]=\operatorname{Tr}[W\Pi(M)]=\operatorname{Tr}[W M].
   \]
   Conversely, every diagonal classical process table embeds via \(E\) as a valid process matrix reproducing the same statistics on all diagonal instruments. Hence \(\Pi\circ E=\mathrm{id}\) on the diagonal sector.
3. **Definite histories.** A deterministic diagonal definite-order history (a rank-one diagonal process on an acyclic causal network) is fixed by \(\Pi\); a classical stochastic process mixture over configurations is diagonal and fixed pointwise.
4. **Non-canonicity and non-injectivity.** \(E,\Pi\) depend on the pointer basis, the product decomposition, and the laboratory partition. \(\Pi\) is many-to-one: off-diagonal coherences, entanglement and causal nonseparability are invisible to it. \(E\) is not full on the operator layer.
5. **Presheaf form.** On a site with compatible local pointer bases, \(\Pi\) is a map on local sections compatible with restrictions, and \(E\) is a presheaf morphism into operator sections. It is a retraction only on the diagonal subpresheaf. It need **not** land in global sections \(\Gamma(F_{\mathcal C})\) (Theorem 3).

*Proof.* (1) is the standard diagonal conditional expectation. (2) \(\Pi\) is CP, so \(\Pi(W)\ge0\). Since \(M\) is diagonal, \(\Pi(M)=M\); by self-adjointness \(\operatorname{Tr}[\Pi(W)M]=\operatorname{Tr}[W\Pi(M)]=\operatorname{Tr}[WM]=1\). Normalization for all diagonal CPTP maps is exactly the OCB/Araújo process condition restricted to diagonal operations. For the converse, if \(W_{\rm cl}\) is diagonal and valid, then for arbitrary CPTP \(M\), \(\operatorname{Tr}[W_{\rm cl}M]=\operatorname{Tr}[W_{\rm cl}\operatorname{diag}(M)]\), where \(\operatorname{diag}(M)\) is a classical stochastic operation; normalization and positivity follow from the classical process conditions. (3)–(5) are immediate from the definitions and the fact that \(\Pi\) sets all off-diagonal entries to zero. \(\square\)

**Scope note.** Theorem 1 is a statement about **states/effects/process tables and their compatible restrictions**, not a functor on the full channel category; Theorem 2 shows the latter fails.

### Theorem 2 (no pointer-adequate functorial retraction). [D]

Let \(\mathbf{CPTP}_2\) be the category of qubit channels and \(\mathbf{Stoch}_2\) classical \(2\times2\) stochastic maps. There is no functor \(R:\mathbf{CPTP}_2\to\mathbf{Stoch}_2\) that both (a) retracts the diagonal embedding, \(R(E(f))=f\) for every \(f\in\mathbf{Stoch}_2\), and (b) is pointer-readout adequate: for every channel \(\Phi\),
\[
R(\Phi)_{j|i}=\langle j|\Phi(|i\rangle\langle i|)|j\rangle .
\]
*Proof.* Let \(H=\frac1{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix}\) be the Hadamard channel in the pointer basis \(\{|0\rangle,|1\rangle\}\). Pointer adequacy forces \(R(H)=U\) with \(U_{j|i}=1/2\) for all \(i,j\), so \(U^2=U\). Functoriality would give
\[
R(H\circ H)=R(H)\circ R(H)=U\circ U=U.
\]
But \(H\circ H=\mathrm{id}\), and (a) gives \(R(\mathrm{id})=I_2\neq U\), a contradiction. \(\square\)

**Consequence.** The pinching map \(\Pi\) is a retraction on process tables against diagonal instruments, but the classical layer is not a **functorial retract** of the quantum channel category even for one qubit. The failure is not an artifact of a particular formula: any pointer-adequate retraction fails. Dropping (b) permits functors that no longer preserve the operational content of the embedded classical fabric; dropping functoriality permits the pinching table map. This is the exact sense in which the bridge is "table-level, not category-level."

### Theorem 3 (contextual non-landing: the Mermin square). [P: Mermin 1990, p. 3374, Eq. (4); D]

Let the site have six contexts \(R_1,R_2,R_3,C_1,C_2,C_3\) given by the rows and columns of the two-qubit Mermin square
\[
\begin{array}{ccc}
X\otimes I & I\otimes X & X\otimes X\\
I\otimes Y & Y\otimes I & Y\otimes Y\\
X\otimes Y & Y\otimes X & Z\otimes Z
\end{array}
\]
whose row products are \(+I,+I,+I\) and whose column products are \(+I,+I,-I\). Each context is a maximal commuting set of three \(\pm1\) observables generating a maximal abelian subalgebra \(\mathcal A(U)\cong\mathbb C^4\); an observable shared by a row and a column generates \(\mathbb C^2\). Then:

1. **No global classical section.** There is no assignment \(v\) of \(\pm1\) values to all nine observables satisfying the six context product constraints: each \(v(O)\) appears exactly twice on the left of the six identities, so the product of the left sides is \(1\), while the product of the right sides is \((+1)^5(-1)=-1\). This is Mermin's state-independent Kochen–Specker argument [P: PRL **65**(27):3373–3376, 1990, Eq. (4), p. 3374].
2. **Nonempty compatible local sections.** For each context \(U\), the local support \(S_U=\{s\in\{\pm1\}^3:\prod s_i=\text{sign}(U)\}\) is nonempty (4 elements). Overlaps agree because every observable takes both values in every context. Thus \(\{S_U\}\) is a compatible family of local sections of the event presheaf with \(\Gamma=\varnothing\) (Abramsky–Brandenburger, arXiv:1102.0264v7, abstract and §3; Thm 8.1 as cited in W2 T4).
3. **Operator object exists; the pinched data do not glue.** Take the two-qubit algebra \(M_4\) and the maximally mixed state \(\rho=I/4\). For each context \(U\), \(\rho_U=\rho|_{\mathcal A(U)}=(1/4)\sum_{s\in S_U}|s\rangle\langle s|\) is supported exactly on \(S_U\), and the overlaps agree. The local pinched distributions \(\Pi_U(\rho_U)\) are compatible local sections of the distribution presheaf, but their supports are the \(S_U\), which admit no global section. Hence \(\Pi\) applied to a global operator object yields compatible local classical data that do **not** lie in \(\Gamma(F_{\mathcal C})\) of any classical definite possibility fabric; the square \(\Gamma(\Pi_*P)\) is empty while \(\Pi_*(\text{global operator})\neq\varnothing\).

**Consequence.** There is no retraction from contextual operator-valued models to classical definite global sections. The obstruction is finite, exact and state-independent; it is not an infinite-dimensional or asymptotic phenomenon. This also shows why \(\Pi\) is a map into *compatible families*, not into the global-section layer of a classical definite fabric.

### Corollary 3.1 (the sector ladder, corrected). [D; P: OCB Appendix .6; P: Baumeler–Wolf]

For finite-dimensional process matrices:
\[
\begin{aligned}
&\text{deterministic diagonal definite history}\\
\subset{}&\text{diagonal causally separable (classical stochastic mixture of orders)}\\
\subset{}&\text{all diagonal logical-consistent classical processes}\\
\subset{}&\text{causally separable process matrices}\\
\subset{}&\text{general process matrices}.
\end{aligned}
\]
- For **two parties**, every diagonal process matrix is causally separable [P: OCB, Appendix ".6 Casual order in the classical limit", Eqs. (28)–(43): diagonal processes decompose as \(W=\frac{1}{d_{A_1}d_{B_1}}(\rho^{A_1A_2B_1}+\rho^{A_1B_1B_2})\) into two valid one-way processes].
- For **three or more parties**, the third inclusion is strict for the classical (diagonal) layer: logically consistent classical processes without predefined order exist that are not achievable in any predefined ordering [P: Baumeler–Wolf, arXiv:1507.01714v2, abstract, §I, Def. 3, Theorems 1–3; the paper models the set as a polytope]. Thus diagonalization does not restore definite history in the multipartite case; the classical definite fabric is not even a retract of the diagonal class there.
- For **general process matrices**, the last inclusion is strict: causal nonseparability occurs (OCB's \(p_{\rm succ}=(2+\sqrt2)/4>3/4\) process, arXiv:1105.4464v3 Eq. (8); quantum switch, Araújo et al. §IV–V, Theorem 4). The quantum switch is causally nonseparable yet cannot violate any causal inequality [P: Araújo et al., arXiv:1506.03776v2, Theorem 4 and §VI.2].

**Bridge obstruction summary.** A full embedding-retraction between the classical definite possibility fabric and the operator-valued layer cannot exist: it fails (i) functorially already for one qubit (Theorem 2), (ii) globally at the contextual boundary (Theorem 3), (iii) already within the diagonal classical layer for \(N\ge3\) (Baumeler–Wolf), and (iv) on the quantitiative type layer because finite-dimensional quantum interfaces have continuum operational statistics (Theorem 4(4)–(5)). What survives is a non-canonical retraction on the finite-dimensional diagonal definite-order/commutative sector.

## 3. Observer substructures in indefinite-order and contextual models

**D4 (embedded observer substructure).** Let an operator model consist of a finite set \(L\) of laboratories, local finite-dimensional Hilbert spaces, and a global process matrix \(W\) (or a context site with local algebras \(\mathcal A(U)\) and a global state \(\rho\)). An *embedded observer substructure* is a tuple
\[
\mathcal O=(S,M,J,r,\mathrm{Acc})
\]
where:
1. \(S\subseteq L\) is a nonempty set of laboratories forming the observer's body (its internal operations are sequentially composed quantum instruments; local causal order inside \(S\) is thus definite);
2. \(M\) is a finite-dimensional memory system with a designated preparation and a memory-update/readout instrument \(J\) on \(S\) (or a POVM/effect \(r_U\) on \(\mathcal A(U)\) in a context model);
3. \(r\) maps the operational data generated at \(S\) by \(J\) to a record \(x\in X\) (a finite or measurable record set);
4. \(\mathrm{Acc}\subseteq L\) is the *operational accessibility set*: \(j\in\mathrm{Acc}\) iff there exist local instruments at \(j\) and at \(S\) such that varying the instrument at \(j\) changes the record statistics at \(S\) (signalling), or, in a context site, \(j\in\mathrm{Acc}(U)\) iff contexts \(U,j\) are jointly measurable (overlap);
5. the *accessible view* \(V_{\mathcal O}(W)\) is the collection of probability functionals obtained by contracting \(W\) with all \(S\)-local instruments and all instruments on \(\mathrm{Acc}\), with the designated readout; the *record* is \(r(V_{\mathcal O}(W))\);
6. the *\(\mathcal O\)-horizon* is the fibre
   \[
   \mathcal H_{\mathcal O}(W)=\{W'\in\mathcal W_{\rm valid}: V_{\mathcal O}(W')=V_{\mathcal O}(W)\}.
   \]

**D5 (sector specializations).** (a) In a causally ordered comb with order \(\prec\), \(\mathrm{Acc}\) is the comb causal past of \(S\), and \(\mathcal H_{\mathcal O}\) is the usual view-equivalence class; G1's downset picture is recovered. (b) In a context site, \(V_{\mathcal O}(\rho)=\rho|_{\mathcal A(U)}\) and the horizon is the set of global states with the same restriction; observables outside the commutative algebra of \(U\) are not jointly accessible with \(U\). (c) In a general process matrix, \(\mathrm{Acc}\) need not be a partial order and may be symmetric or branch-dependent; there is no global downset.

**Remark (why this is the right generalization).** G1's observer stage \((O,B,\mathcal A)\) uses a conflict-free constitutive set and downsets \(\downarrow b\). In an indefinite-order process there is no global event set or downset; what remains is (i) a local laboratory with definite internal order, (ii) an operational accessibility/signalling relation, and (iii) the observation fibre. Definition 4 keeps exactly these three and drops the global order. It reduces to G1 in the definite-order sector.

## 4. Wave-2/3 invariant transfer theorem

### Theorem 4 (transfer/failure ledger). [D]

Let \(S\) be the state/process space of a finite-dimensional operator model, \(r:S\to X\) an observer readout, and \(\mathcal O\) as in Definition 4.

1. **Kernel / recoverability — transfers verbatim.**
   A property \(P:S\to Y\) is \(\mathcal O\)-recoverable from the full accessible record iff \(P\) factors through \(r\): \(P=\widehat P\circ r\) (equivalently, \(P\) is constant on every fibre \(r^{-1}(x)\)). If \(r\) and \(P\) are linear functionals (e.g. \(r(W)=(\operatorname{Tr}[W M_k])_{k=1}^m\), \(P(W)=\operatorname{Tr}[W X]\)), then \(P\) is recoverable iff \(X\) lies in the span of the \(M_k\) modulo the process subspace, equivalently \(\ker r\subseteq\ker P\). *Proof.* Set-theoretic factorization; linear version by elementary linear algebra. This is the categorical content of W2 T5 §1–2 and W3 T8 §3.2, and it does not use a global order.

2. **Causal horizon — fails globally; survives in the definite-order comb sector as a fibre theorem.**
   In a causally ordered process, no instrument outside the comb past of \(S\) can affect \(S\)'s statistics (no-signalling in the comb order); hence the G1 downset horizon transfers there. In a general process matrix there is no global partial order; a "complement of \(\downarrow S\)" is undefined, and the correct replacement is the fibre \(\mathcal H_{\mathcal O}(W)\) of Definition 4. The fibre can contain physically inequivalent process matrices; e.g. for an observer at \(A\), the maximally entangled state and the maximally mixed state on \(AB\) have the same \(A\)-marginal (both \(I/2\)) and hence the same record, so the horizon contains both despite no event-set difference. A classical mixture \(\frac12 W^{A\prec B}+\frac12 W^{B\prec A}\) has no single causal past of \(A\) (it differs between branches), so G1's global horizon theorem fails already at the causally separable mixture level. *Proof.* Comb no-signalling is the defining comb condition (Araújo et al. Eqs. (23)–(28)); the mixture example follows by taking the two branches with opposite orders.

3. **Influence-ancestry — fails globally; survives in the diagonal definite-order sector.**
   In a finite acyclic classical definite fabric with tight grounded scopes, effective influence implies causal ancestry (W3 T3 Theorem 2/Cor. 2a; W2 T6 Theorem 1). This transfers to the diagonal definite-order sector: if \(W_{\rm cl}\) is a diagonal process on a finite DAG \(G\), then an intervention at \(u\) that changes \(v\)'s distribution requires a directed path \(u\to v\) in \(G\); otherwise \(v\)'s mechanism is conditionally independent of \(u\) given its parents. In a general process matrix there is no global DAG or ancestry relation: the quantum switch is causally nonseparable [P: Araújo et al. §IV–V] and a bipartite mixture of opposite orders admits influence in both directions across branches, so the influence relation is not a partial order. In a contextual model, forcing/ancestry is definable only contextwise; there is no global event set (W3 T3 §6.1–6.2; Theorem 3 above). *Proof.* DAG parent-mechanism argument; switch/mixture witnesses as cited.

4. **Finite-state bound — classical pigeonhole fails; dimension/Holevo bound replaces it, and only in the sequential definite-order sector.**
   W2 T5 Prop. 4 assumes a sequential deterministic reader with \(m\) internal states on an unmarked constant-input chain; pigeonhole forces a cycle of period \(p\le m\), so exact unbounded counting is impossible without unbounded memory/depth. In finite-dimensional quantum theory, a finite-dimensional memory has a continuum of states, so no cycle/pigeonhole argument applies; a qubit can store a continuum. The exact replacement is: if a \(d\)-dimensional memory must output \(N\) *perfectly distinguishable* exact records on a fixed readout, then \(N\le d\). *Proof.* Perfect distinguishability by a POVM requires the \(N\) record states to have pairwise orthogonal supports; in dimension \(d\) there are at most \(d\) mutually orthogonal nonzero positive operators. Thus finite-dimensional quantum memory does not yield a finite-state period bound but does yield a dimension/Holevo bound for exact discrete records. The premise of a global sequential tick chain also fails in indefinite-order models; the bound applies only to an observer with a definite internal sequence (comb or local-round model). W2 T5 Prop. 4's cardinality bound on operational types also fails: finite Hilbert dimension still gives a continuum of probability vectors.

5. **Generativity flags — sector-dependent; none transfers globally.**
   Use the Wave-2/3 flags \(P,D,U,SR,CG,UA,GA,OED^{O}\) (W2 T1 Defs. 1–8; W3 T1 D4–D9).
   - **\(P,D,U,SR\):** transfer in the diagonal definite-order sector via \(E\) (classical histories and stochastic operations are preserved). In general operator models they require restatement relative to a declared operational type/test class; exact copying/duplication of unknown quantum records is obstructed by no-cloning (Wootters–Zurek 1982; Dieks 1982, cited via W2 J4/T8), though diagonal/known-state records survive. Indefinite-order processes have no global history to persist.
   - **\(CG\)/\(UA\):** defined by a progressive construction chain inside a single configuration (or across configurations) and a cofinal infinite history. In indefinite-order/contextual models there is no global configuration or history; \(CG/UA\) are undefined globally and do not transfer. In the diagonal definite-order sector they transfer by \(E\). For a causally separable process, one may define them termwise on definite-order comb terms, but that is representation-relative to the decomposition; for causally nonseparable processes there is no decomposition. For contextual models, only the cover-relative/local-section version (W3 T1 D9) is available, and Mermin/parity examples show local towers can exist with no global history.
   - **\(GA\):** requires a declared computable encoding of operational types and a cofinal chain with positive Kolmogorov-complexity rate. It transfers only in the diagonal definite-order sector with finite alphabets, where the Wave-3 finite-description obstruction (W3 T1 Theorem 2) and oracle escape (Theorem 3) apply termwise. In a general finite-dimensional process model the operational type is a quantitative behavior functional over a continuum; there is no canonical finite/countable encoding without a finite-resolution or coarse-graining budget, so \(GA\) is not defined as a fabric-invariant. The finite-type obstruction of W2 T1 Theorem 1 does **not** transfer to quantum process types (continuum probability vectors).
   - **\(OED^{O}\):** observer-relative novelty/learnability requires an observer with a record sequence indexed by accessible stages. Definition 4 supplies such a sequence whenever the observer has a definite internal sequence (comb or local-round process); an observer-relative \(OED^{O}_{\rm proc}\) can then be defined relative to a model class and loss. It does not transfer as a fabric-intrinsic predicate, and it is undefined without a local sequential record structure.

**Transfer table.**

| Invariant | Classical definite fabric | Diagonal definite-order operator sector | General process/presheaf layer |
|---|---|---|---|
| Kernel / recoverability | native | **transfers** (Theorem 1 + fibre factorization) | **transfers** (Theorem 4(1)) |
| Causal horizon | downset theorem | **transfers** in comb order | **fails globally**; replaced by restriction/signalling fibre; mixture witness |
| Influence-ancestry | DAG ancestry | **transfers** for diagonal DAG processes | **fails globally**; switch/mixture; contextwise only |
| Finite-state bound | pigeonhole period \(p\le m\) | **transfers** as \(N\le d\) quantum dimension bound (not period) | **fails as stated**; only dimension/Holevo for exact sequential records |
| \(P,D,U,SR\) | native | **transfer** via \(E\) | restated/obstructed (no-cloning for unknown records; no global history) |
| \(CG,UA\) | native | **transfer** via \(E\) | **undefined globally**; termwise in separable decompositions or cover-relative |
| \(GA\) | native (with encoding) | **transfers** termwise | **undefined without encoding**; continuum types defeat finite-type obstruction |
| \(OED^{O}\) | observer-relative | **transfers** in local-round/comb case | only observer-relative along a definite local record sequence |

## 5. Verdict: stratified specialization, not co-equal pluralism

**Verdict.** Classical definite histories are a **proper, non-canonical specialization** of the finite-dimensional operator-valued layer, not a co-equal carrier and not a universal quotient of it:

1. **Specialization.** On the diagonal definite-order/commutative sector there is an exact retraction \(\Pi\circ E=\mathrm{id}\) at the level of states, effects and process tables (Theorem 1). In this operational sense the classical definite possibility fabric is a sector of the operator layer.
2. **Not co-equal.** The specialization is asymmetric and partial: \(\Pi\) is non-canonical (pointer basis/lab partition), many-to-one, non-functorial (Theorem 2), does not land in global classical sections for contextual models (Theorem 3), and fails even on the diagonal classical layer for \(N\ge3\) (Baumeler–Wolf). The operator layer contains phenomena — contextuality with empty Boolean global section, causal nonseparability, multipartite classical noncausality, continuum operational types — with no classical definite counterpart.
3. **Plural nonclassical residual.** The nonclassical side is itself plural: process matrices, presheaves of contexts, and operator-algebra nets are not nested (W2 T4 §2.3; W3 T8 §1). There is no single "quantum" carrier into which all operator models embed. Thus the accurate picture is **stratified specialization with a plural nonclassical residual**, not "classical is one of several co-equal carriers" and not "classical is the fundamental layer."

This verdict is compatible with the `DIRECTION.md` guidance: the classical definite history is a declared specialization and a control, while the general question concerns what organization the wider class of operator-valued fabrics permits.

## 6. What is not claimed; open problems

- No claim of a canonical/encoding-free bridge; no claim that the diagonal embedding is unique.
- No claim for infinite-dimensional local algebras, type-III nets, or non-trace-class operator sections; the proofs use finite-dimensional pinching and finite process matrices.
- No claim that finite-dimensional quantum processes have a finite set of operational types; the opposite is shown.
- No geometry, dimension, curvature, Lorentz invariance or quantum-gravity claim; process-matrix/indefinite-order motivations in the cited papers are treated as motivation only.
- **Open.** (O1) A sheaf-level construction with separate predicates for contextuality (empty Boolean section) and causal nonseparability (no definite-order decomposition) and a proved functorial bridge on the common definite-order sector. (O2) An operator-valued observer-as-substructure theory with a non-trivial classification of which process matrices admit an observer with a given horizon. (O3) A non-vacuous process-level generativity predicate with a finite-resolution/encoding budget, or a no-go. (O4) Infinite-dimensional finite-witness criteria and C*-algebraic extensions. (O5) Operator analogues of covering twins / minimal fibration base.

## 7. Evidence ledger and novelty qualification

**Local files read in this pass.** `DIRECTION.md` (full); `COMPUTATION_AS_SPACETIME_PROGRAM.md` (full); `notes/computation_as_spacetime/wave4/WAVE4_BRIEF.md`; `notes/computation_as_spacetime/wave3/T8_quantum_observer_generativity.md` (full); `notes/computation_as_spacetime/wave3/T4_infinite_cofinal_obstructions.md` (§§1–5); `notes/computation_as_spacetime/wave2/T4_quantum_indefinite_boundary.md` (§§2–3); `notes/computation_as_spacetime/wave2/T5_observer_bootstrapping.md` (key definitions/propositions); `notes/computation_as_spacetime/wave3/T3_configuration_ancestry_influence.md` (key definitions/theorems/failure ledger); `notes/computation_as_spacetime/wave2/T1_generativity_predicate.md` and `notes/computation_as_spacetime/wave3/T1_generativity_obstruction.md` (definitions/theorem statements). Wave-2/3 attributions are inherited from those reports unless marked [P].

**Primary sources fetched/read in this pass.**

1. **[P]** O. Oreshkov, F. Costa, Č. Brukner, "Quantum correlations with no causal order," *Nature Communications* **3**, 1092 (2012); arXiv:1105.4464v3. Read via arXiv HTML: process-matrix probability rule Eq. (3), validity conditions Eqs. (4)–(5), causal separability Eq. (6), causal inequality \(p_{\rm succ}\le 3/4\) Eq. (2), quantum value Eq. (8); §"Classical processes are causally separable" and Appendix ".6 Casual order in the classical limit" Eqs. (28)–(43) proving every bipartite diagonal process matrix is causally separable. URL: https://arxiv.org/abs/1105.4464.
2. **[P]** M. Araújo, C. Branciard, F. Costa, A. Feix, C. Giarmatzi, Č. Brukner, "Witnessing causal nonseparability," *New J. Phys.* **17**, 102001 (2015); arXiv:1506.03776v2. Read via arXiv HTML: process-matrix conditions Eqs. (4)–(6), causal separability Eq. (22), causal witness Eq. (32), tripartite comb conditions Eqs. (23)–(28), Theorem 4 and §VI.2 (quantum switch causally nonseparable but cannot violate any causal inequality), §IV–V quantum switch. URL: https://arxiv.org/abs/1506.03776.
3. **[P]** Ä. Baumeler, S. Wolf, "The space of logically consistent classical processes without causal order," *New J. Phys.* **18**, 013036 (2016); arXiv:1507.01714v2. Read via arXiv HTML: abstract and §I (three-or-more-party classical processes exceed predefined-order set; polytope), Def. 3 (logical consistency), Theorem 1 (environment is a stochastic process), Theorems 2–3 (total probability/non-negativity), §II.4 classical limit/diagonal. URL: https://arxiv.org/abs/1507.01714.
4. **[P]** N. D. Mermin, "Simple unified form for the major no-hidden-variables theorems," *Phys. Rev. Lett.* **65**(27), 3373–3376 (1990). Read full PDF: nine-observable two-spin proof, six product constraints Eq. (4) on p. 3374, product-of-left-sides \(=1\) vs product-of-right-sides \(=-1\). URL: https://www2.unicamp.br/~chibeni/textosdidaticos/mermin-1990.pdf; DOI:10.1103/PhysRevLett.65.3373.
5. **[P-A]** S. Abramsky, A. Brandenburger, "The sheaf-theoretic structure of non-locality and contextuality," *New J. Phys.* **13**, 113036 (2011); arXiv:1102.0264v7. Read abstract and §3 excerpt: contextuality/non-locality as obstruction to global sections; presheaf of events is a sheaf. Theorem 8.1 (pp. 23–24) and Prop. 3.1 (p. 10) are inherited from W2 T4/T8, not re-read in full in this pass. URL: https://arxiv.org/abs/1102.0264.
6. **[P-A]** S. Gogioso, N. Pinzani, "The Topology of Causality," arXiv:2303.07148v2 (2023). Read Definition 2.22 (presheaf of causal functions) via search/HTML excerpt; abstract/§1 inherited from W3 T8. URL: https://arxiv.org/abs/2303.07148.
7. **[A]** C. Giarmatzi, F. Costa, "Witnessing quantum memory in non-Markovian processes," *Quantum* **5**, 440 (2021), arXiv:1811.03722v5; T. Hoffreumon, O. Oreshkov, "The Multi-round Process Matrix," *Quantum* **5**, 384 (2021), arXiv:2005.04204v2; P. A. Guérin, Č. Brukner, "Observer-dependent locality of quantum events," *New J. Phys.* **20**, 103031 (2018), arXiv:1805.12429v4; Z. Liu, O. Oreshkov, "Local causal consistency as a foundational principle for indefinite causal order," arXiv:2512.08635v4. Abstract-level only, inherited from W3 T8 (used for local causal consistency/memory context, not load-bearing in the proofs here).
8. **[W2/W3 inherited]** Wootters–Zurek 1982 and Dieks 1982 no-cloning (via W2 J4/W3 T8); Abramsky–Brandenburger Theorem 8.1/Prop. 3.1 (via W2 T4); W2 T5 Propositions 1–7; W2 T1 Theorems 1–2 and W0–W7; W3 T1 Theorems 1–4; W3 T3 Theorem 2/Cor. 2a; W3 T4 operator-section finite-witness results. These were not re-fetched in this pass.

**Web searches performed (leads only, used to locate primary texts).** Queries on: Oreshkov–Costa–Brukner process matrix; Araújo et al. causal witness/Theorem 4; Baumeler–Wolf classical processes; Abramsky–Brandenburger global sections; Mermin 1990 magic square; Gogioso–Pinzani presheaf of causal functions; process-matrix embedded observer/indefinite causal order; OCB diagonal/classical limit. Results included arXiv/DOI entries above and additional leads (e.g. Oreshkov, "Time-delocalized quantum subsystems and operations," *Quantum* 2019; Vilasini–Renner, "Embedding cyclic causal structures in acyclic spacetimes: no-go results for process matrices"; Baumann et al. arXiv:2105.02304). None was used for a load-bearing theorem except those listed as [P]/[P-A]/[A]; the observer-substructure literature lead (time-delocalized subsystems, Page–Wootters) is contextual only.

**Novelty qualification.** The diagonal embedding/pinching, the conditional expectation, the process-matrix formalism, causal witnesses, the Mermin square and the sheaf-theoretic global-section criterion are established results. The specific packaging here — Theorem 2's one-qubit Hadamard obstruction to a pointer-adequate functorial retraction, Theorem 3's explicit Mermin-square demonstration that pinching does not land in global classical sections, Definition 4's observer substructure, and Theorem 4's transfer/failure ledger — was not found stated in the searches above; no priority claim is made, and the components are standard or inherited.

## 8. Manifest

- **Created:** `notes/computation_as_spacetime/wave4/T4_quantum_observer_bridge.md` (this file).
- **Modified:** no other files; no commit.
- **Validation:** hand-checked finite-dimensional proofs and examples; a quick Python check verified the Mermin square row products (+I,+I,+I), column products (+I,+I,-I), pairwise commutation inside every row/column, and the Hadamard identities H^2=I, U^2=U, I != U. Text-level cross-checks with W2 T4/T5/T1 and W3 T4/T8/T3/T1. No Lean or experiments run.
- **Residual risks:** (1) Mermin square row/column operator assignment is the standard one; I verified all row/column products and commutators by a Python check, but did not re-derive all six Mermin constraints from the OCR-damaged PDF (the six-constraint product contradiction is explicit in Mermin's text). (2) The process-matrix -> diagonal classical process correspondence is cited for the bipartite case from OCB; the multipartite diagonal/classical correspondence is cited from Baumeler–Wolf at the level of abstract/§I/Def. 3/Thm 1/§II.4, not all polytope theorems. (3) The causal horizon transfer in arbitrary comb orders is argued from the comb no-signalling conditions rather than proved for a general \(N\)-party comb; the explicit tripartite comb conditions are cited from Araújo et al. (4) The generativity-flag transfer is a sector/definitional analysis, not a new theorem about quantum process generativity; no non-vacuous process-level predicate is claimed. (5) Several observer/memory citations are abstract-only and inherited from W3 T8. (6) Finite-dimensional only; no infinite-dimensional or C*-algebraic claims.
