# Wave-3 T1 — A Sharp Generativity Obstruction and Matching Boundary

*Research-worker note, Wave 3. Strict 20-minute timebox. Only this file created; no other edits; no commit. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `WAVE3_BRIEF.md`, Wave-2 T1/T7/T8/T4, `SYNTHESIS_WAVE2.md`, `AUDIT_WAVE2.md`, and `manuscript_causal_fabric.md` §9 before writing.*

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** What must a causal fabric possess for *generative* computation—construction of further organization—rather than one-shot computation, persistence, copying, universal computation or noise? Wave 2 left `CG`/`UA` admitting the preprogrammed tower W7; the target is a non-vacuous predicate excluding W7, cyclic noise, duplication and gadget inflation without collapsing to observer-relative novelty.
2. **Alternatives tested.** (i) Purely structural constructional progress (`CG`/`UA`); (ii) observer-relative open-endedness (`OED^O`, Hughes et al.); (iii) *algorithmic innovation* of the operational-type trace—positive Kolmogorov-complexity rate not computable from a finite seed; (iv) repair-closed accumulation; (v) conflict-robust and local-section versions for conflict/indefinite-order fabrics. The conclusion is that (iii) is the sharp fabric-level strengthening, but it is **description-relative, not observer-relative**, and forces a dichotomy: any predicate excluding every finite-description tower can hold only of noncomputable type histories or acknowledges an external resource.
3. **Advance / boundary / failure.** Advance: an exact dichotomy theorem (finite presentation ⇒ zero innovation rate; incompressible oracle ⇒ positive rate with a matching progressive construction) plus a repair-record bound and conflict/indefinite-order definitions. Boundary: the escape is exactly noncomputable/incompressible external input or unbounded description/record resource. Failure: a predicate that admits W7, mistakes interface growth (W5) for generativity, or hides an observer model.
4. **Avoiding proxy progress.** No theorem count, scalar certificate, or checklist is progress. The load-bearing content is the pair (Theorem 2, Theorem 3), the repair bound (Theorem 4), and the explicit counterexample table.
5. **Unresolved.** No encoding-free intrinsic predicate exists; no uniform-local-rule realization of the oracle construction; no non-classical process-matrix generativity predicate; finite-prefix certification is impossible (the predicate is asymptotic).

---

## 1. Setting and inherited definitions

We keep the classical-definite carrier of Wave-2 T1 (event structures; configurations are possible histories; no supplied clock, foliation, metric, lattice or dimension).

**D1 (Fabric).** A causal fabric is a stable labelled event structure \(\mathcal F=(E,\mathrm{Con},\vdash,\lambda)\), with \(\mathrm{Con}\subseteq\mathrm{Fin}(E)\) hereditary and \(\vdash\subseteq\mathrm{Con}\times E\) enabling; a configuration \(x\subseteq E\) is consistent and secured (Winskel 1987, Def. 1.1.2, via T1). All events, including conflicting alternatives, remain in \(\mathcal F\). Causal dependence within \(x\) is induced by enabling, written \(e<_{x}f\).

**D2 (Module, operational type).** A module is \(M=(R,\partial R,\mathrm{In},\mathrm{Out})\) with \(R\subseteq E\), finite boundary \(\partial R\subseteq R\), finite port sets \(\mathrm{In},\mathrm{Out}\subseteq\partial R\). Its behavior in context is the relation \(\mathrm{Beh}_x(M)\subseteq \Lambda^{\mathrm{In}}\times\Lambda^{\mathrm{Out}}\) over admissible interventions on input ports and contexts. \(M\equiv N\) iff they agree under all admissible interventions and common contexts; \(\tau(M)=[M]_{\equiv}\). (T1 Defs. 2.)

**D3 (Essential construction; strict extension).** \(A\Rightarrow_x B\) iff \(A,B\) embed in one configuration \(x\), every constitutive event of \(B\) is causally downstream of \(A\) or \(A\)'s output boundary, the organization of \(B\) is not present strictly upstream of \(A\)'s locus, an admissible intervention on \(A\) changes or eliminates \(\tau(B)\) while interventions outside \(A\)'s influence leave it invariant, and the relation is reproduced in every admissible completion supplying the same enabling events. \(A\sqsubset B\) iff a module equivalent to \(A\) is a sub-organization of \(B\), \(B\setminus A\) is causally downstream and essentially constructed using \(A\), and \(B\) realizes an interface behavior or module type not realized by \(A\) in that context. (T1 Defs. 3–4; semantic, relative to a declared intervention algebra.)

**D4 (Progressive chain; CG; UA).** A progressive constructional chain in \(x\) is \(A_0\sqsubset A_1\sqsubset\cdots\sqsubset A_n\) with \(A_i\Rightarrow_{x}A_{i+1}\) and \(\tau(A_i)\) pairwise distinct. A fabric has *constructional generativity* \(CG\) if such chains exist for every \(n\) in some configuration \(x_n\); it has *unbounded accumulation* \(UA\) if one configuration contains an infinite progressive chain. (T1 Defs. 6–7.)

---

## 2. Strengthened predicates

### 2.1 Algorithmic generativity

Fix a computable prefix-free encoding \(e\) of operational types into finite binary strings (when \(\tau\) is not computably encodable, the predicate below is simply defined relative to a declared encoding or left undefined; this is an explicit parameter). Fix a universal prefix machine \(U\); \(K=K_U\) is prefix-free Kolmogorov complexity. For a chain \(\mathcal A=(A_0,A_1,\ldots)\) write
\[
T_n=e(\tau(A_0))\,\#\,e(\tau(A_1))\,\#\cdots\#\,e(\tau(A_n)).
\]

**D5 (Innovation rate).** \(\iota(\mathcal A):=\liminf_{n\to\infty} K(T_n)/n\).

**D6 (Algorithmic generativity, \(GA\)).** A fabric has \(GA\) if it has a configuration containing an infinite progressive chain \(\mathcal A\) with \(\iota(\mathcal A)>0\) (equivalently, some \(\varepsilon>0\) has \(K(T_n)>\varepsilon n\) for all sufficiently large \(n\)). We call a chain with \(\iota>0\) *innovative*. A fabric has *finite-horizon algorithmic generativity* \(GA_N\) if some chain prefix has \(K(T_n)>2\log n+N\); the asymptotic version is the intended predicate.

**Why not observer novelty.** \(GA\) refers to no observer model, predictor, loss or prior; `OED^O` does. It is invariant under changing the universal machine and under any computable recoding with computable inverse up to \(O(\log n)\): \(K_{U'}(T_n)\le K_U(T_n)+O(1)\) and recoding changes each type word by a computable map, so \(\iota\) is unchanged. It is **not** encoding-free: no algorithmic complexity is. Thus \(GA\) is fabric-level relative to a declared type encoding, not observer-relative.

### 2.2 Repair closure

**D7 (Damage/repair).** Fix a damage class \(\Delta\) of operations on regions (T8 D5) and a repair specification \(L\). A progressive chain is *\(\Delta\)-repair-closed* if for every stage \(A_i\) and every \(\delta\in\Delta\), there is a repair replacement in the causal future of the surviving record whose result realizes \(\tau(A_i)\) (functional repair) or is structurally equivalent to \(A_i\) (exact restoration), using only a declared repair module and no external constructor. (T8 D4–D5.)

### 2.3 Conflict-robust and local-section versions

**D8 (Conflict-robust generativity).** For a conflict fabric \(\mathcal F=(E,\mathrm{Con},\vdash,\lambda)\), say \(\mathcal F\) has *conflict-robust \(CG\)* if (i) every \(n\) has a configuration containing a progressive chain of length \(n\), and (ii) every maximal configuration contains progressive chains of unbounded length (or, in a countable fabric, there is a cofinal directed family of configurations whose progressive heights are unbounded). Condition (ii) is what W6 lacks.

**D9 (Local-section generativity).** For an obstruction-first presheaf/context fabric described by a cover \(\{C_i\}_{i\in I}\) of contexts (possibly with empty global section), say it has *local-section generativity* if for every context \(C_i\), every \(n\), and every \(i\in I\) there is a local section (a consistent local history in \(C_i\)) containing a progressive chain of length \(n\); and for every overlap \(C_i\cap C_j\) and every \(n\), there are local sections of height \(n\) whose restrictions to the overlap have the same operational-type prefix. No single global section is required. This is a cover-relative capacity, not a statement about one actual history.

---

## 3. The separations

| Fabric | CG | UA | \(\Delta\)-repair | conflict-robust | innovation \(\iota\) | GA | Why |
|---|---|---|---|---|---|---|---|
| W0 2-cycle / periodic | – | – | maybe | maybe | 0 | – | finite type set; K bounded |
| W1 random antichain | – | – | – | – | (undefined, no chain) | – | no module/construction |
| W2 pure duplication tree | – | – | ✓ | ✓ | 0 | – | all types equal |
| W3 isolated universal enumerator | – | – | – | – | 0 on any chain (none) | – | no incorporation |
| W4 von Neumann self-reproducer | – | – | ✓ | ✓ | 0 | – | type-preserving fixed point |
| W5 parity interface tower (finite schema) | ✓ | ✓ | maybe | ✓ | 0 | – | type trace computable from \(n\); **interface growth alone is preprogrammed** |
| W6 conflict-branch antichain | ✓ | – | – | – | 0 | – | finite maximal branches; violates D8(ii) |
| W7 preprogrammed tower | ✓ | ✓ | maybe | ✓ | 0 | – | finite seed computes every type |
| **W8 oracle-input tower** (Theorem 3) | ✓ | ✓ | ✓ | ✓ | \(>0\) | ✓ | incompressible oracle stream; unbounded interface/record |
| **W9 bounded-record repair chain** | up to \(2^r-1\) | – | ✓ up to bound | ✓ | 0 | – | Theorem 4 record bound |

**Proposition 2.1 (component locality; no gadget inflation).** If \(\mathcal F\sqcup\mathcal G\) is a disjoint union with no construction edge crossing components, then \(GA(\mathcal F\sqcup\mathcal G)\iff GA(\mathcal F)\lor GA(\mathcal G)\). *Proof.* A progressive chain lies in one component, and its operational types, encoding and \(K(T_n)\) are unaffected by disjoint sterile components. \(\square\) Thus no monotone scalar of the union and no collection of sterile gadgets creates \(GA\). Periodic noise, duplication, universal output enumeration and fixed-point reproduction fail already at \(CG\); W5 fails only at \(GA\), which is the sharpened separation.

**Proposition 2.2 (GA vs OED\(^{O}\)).** \(GA\) and \(OED^{O}\) are independent. \(GA\) does not imply \(OED^{O}\): the oracle tower W8 can be presented to an observer who knows the oracle through the stage (or to an encoding that reveals the oracle) with zero prediction loss, so novelty fails for that observer while \(\iota>0\). \(OED^{O}\) does not imply \(GA\): for a bounded observer with a fixed finite predictor, a computable tower W5 or W7 can produce novelty and learnability while \(\iota=0\) (this is exactly the Wave-2 H-GEN-O expectation). Hence neither predicate collapses into the other.

---

## 4. Resource-indexed obstructions

### Theorem 1 (finite-interface / finite-volume type bound)

**Hypotheses.** (H1) finite observation alphabet \(\Sigma\), \(q=|\Sigma|<\infty\); (H2) every designated module has at most \(m<\infty\) input and output ports; (H3) operational type is determined by behavior on those ports under the declared intervention semantics, so \(\tau(M)\subseteq\Sigma^{\le m}\times\Sigma^{\le m}\); (H4) every step of a progressive chain strictly changes type and types are pairwise distinct.

Then \(|\mathcal T|\le 2^{N_m^2}\) with \(N_m=1+q+\cdots+q^m\), so every progressive chain has length at most \(2^{N_m^2}\). (This is Wave-2 T1 Theorem 1; repeated here as the base resource case.)

**Corollary 1.1 (finite causal volume).** If additionally every support has at most \(V<\infty\) events, local labels come from a finite set of size \(q\), and the internal structure is an event structure on those \(V\) events, then the number of isomorphism classes of labelled supports (and hence of structural module types) is at most \(q^V\,2^{2V^2}\) (one label per event, at most a binary causal relation and a binary conflict relation on \(V\) events). Hence any progressive chain of pairwise non-isomorphic supports inside bounded volume has length at most \(q^V 2^{2V^2}\). *Proof.* Encode the support injectively by its event set cardinality \(v\le V\), labels, and the two binary relations on \(v\) indices. \(\square\)

**Escape.** Unbounded interface \(m\) (W5), unbounded alphabet \(q\), unbounded volume \(V\), or a structural notion of type that pays in internal organization. Theorems 1/1.1 say nothing about *algorithmic* innovation when those resources are unbounded.

### Theorem 2 (finite-description algorithmic obstruction)

**Hypotheses.** (A1) There is a program \(\pi\) of length \(L<\infty\) that computes the complete labelled causal fabric (or at least the designated chain's sequence of operational types under the admissible encoding \(e\)); (A2) \(e\) is computable; (A3) \(T_n\) is the prefix of pairwise distinct operational types of a progressive chain.

Then for every \(n\),
\[
K_U(T_n)\le L+K_U(n)+O(1)\le L+2\log n+O(1).
\]
Consequently \(\limsup_{n}K_U(T_n)/n=0\) and \(\liminf_n K_U(T_n)/n=0\): no chain in an \(L\)-describable fabric has positive innovation rate; \(GA\) fails. In particular the obstruction applies to W7, W5, W3, W4, every fixed-rule cellular automaton (Rule 110, Life), every computable universal constructor, and every computable progressive tower, regardless of unbounded interface, volume or causal depth.

*Proof.* The machine that on input \(\pi\) and a self-delimiting encoding of \(n\) simulates the enumerator for \(\pi\) until the \(n\)-th chain stage, applies the computable encoding \(e\) to each operational type, and outputs \(T_n\). Its description has length \(L+|n|_{\mathrm{sd}}+O(1)\); a self-delimiting encoding of \(n\) costs at most \(2\log n+O(1)\) bits. Take the shortest such description. \(\square\)

**Corollary 2.1 (no computable novelty predicate excluding W7).** Let \(P\) be a property of pointed fabrics that is invariant under computable presentation and computable relabelling/recoding and depends only on the chain's operational-type trace (or on computable causal data of the pointed fabric). If \(P\) excludes every preprogrammed tower (every finite program hardwiring a computable type trace), then no fabric with a computable type trace satisfies \(P\). *Proof.* Given a chain with computable type trace \(T\), a finite program \(\pi_T\) hardwires an isomorphic tower realizing \(T\); invariance gives \(P(\mathcal F)\iff P(\mathcal F_{\pi_T})\); the right side is false by hypothesis. Hence \(P(\mathcal F)\) is false. \(\square\)

**Consequence.** Any predicate that both excludes W7 and admits an explicitly specified fabric must distinguish computable from noncomputable type histories. The only non-observer-relative route we can state is to pay in **description/innovation resource** (noncomputable/incompressible input or unbounded rule description). This is not an appeal to observer novelty; it is an algorithmic-information boundary.

### Theorem 4 (repair-record bound)

**Hypotheses.** Let \(A_0\sqsubset\cdots\sqsubset A_n\) be a progressive chain along one repair lineage; let \(\Delta\) contain a damage operation \(\delta\) whose effect leaves only a surviving record \(r(A_i)\) from which a deterministic repair procedure must restore the stage's operational type (functional repair for the design set of the \(n+1\) stage types, or exact restoration). Then the record map \(r\) must be injective on \(\{\tau(A_0),\ldots,\tau(A_n)\}\): if \(r(A_i)=r(A_j)\) for \(i\ne j\), a deterministic repair output cannot equal both distinct types. Hence the record range has at least \(n+1\) values; if the surviving record capacity is at most \(r\) bits, \(n+1\le 2^r\), i.e. the chain length is at most \(2^r-1\). *Proof.* Direct from T8 Proposition 3.3 (damage-record injectivity); pigeonhole on a record of \(r\) bits. \(\square\)

**Qualification.** If repair is only required to restore *some* member of a design set (e.g. a canonical functional state), distinct stage types need not be separated and the bound does not apply. The bound is for exact restoration or for a design set containing the stage types as distinct targets. In a conservative affine token model (T1 Prop. 3, T8 Cor. 3.4), redundancy or external resource is then necessary.

---

## 5. Matching boundary constructions

### Theorem 3 (incompressible-oracle constructional tower)

There exists a classical-definite fabric \(\mathcal F_\Omega\) satisfying \(CG\), \(UA\), \(\Delta\)-repair closure and \(GA\), with no finite program computing its operational-type trace.

**Construction.** Let \(\xi=\xi_0\xi_1\cdots\in\{0,1\}^{\mathbb N}\) satisfy \(K(\xi\!\upharpoonright\! m)\ge m-O(1)\) for all \(m\). Such \(\xi\) exists by a counting argument: for a fixed \(c\), the measure of sequences with some \(n\) and \(K(\xi\!\upharpoonright\! n)<n-c\) is at most \(\sum_n 2^{n-c}2^{-n}=\sum_n 2^{-c}\); for \(c\ge2\) this is \(<1\), so some sequence has \(K(\xi\!\upharpoonright\! n)\ge n-c\) for all \(n\). (Equivalently one may use the bits of Chaitin's \(\Omega\).)

Events: oracle/source events \(o_1,o_2,\ldots\) labelled by the prefix \(\xi\!\upharpoonright\!n\) at stage \(n\), and construction events \(c_1,c_2,\ldots\). Causal order: \(c_{n+1}\) is enabled by \(c_n\) and \(o_{n+1}\); the structure is conflict-free. Define modules \(A_n\) with boundary consisting of \(n+1\) output ports carrying the prefix \(\xi\!\upharpoonright\!(n+1)\) (the behavior relation is the constant prefix function), and let \(A_{n+1}\) incorporate a copy of \(A_n\), the fresh event \(o_{n+1}\), and \(c_{n+1}\), adding one output port. All of \(A_{n+1}\setminus A_n\) is causally downstream of \(A_n\) and \(o_{n+1}\), and an intervention on \(A_n\) changes the old output coordinates of \(A_{n+1}\); thus \(A_n\Rightarrow A_{n+1}\) and \(A_n\sqsubset A_{n+1}\). The chain lives in one configuration, so \(CG\) and \(UA\) hold.

Encoding \(e\) maps \(\tau(A_n)\) to the prefix \(\xi\!\upharpoonright\!(n+1)\) with an arity marker. Since \(\tau(A_n)\) is recoverable from \(T_n\) and \(\xi\!\upharpoonright\!(n+1)\) is recoverable from \(\tau(A_n)\), \(K(T_n)\ge K(\xi\!\upharpoonright\!(n+1))-O(1)\ge n-O(1)\). Hence \(\iota(\mathcal A)\ge1>0\) and \(GA\) holds.

Repair: include in each \(A_n\) two disjoint record copies of \(\xi\!\upharpoonright\!(n+1)\) and a repair constructor that rebuilds the stage from either surviving copy; let \(\Delta\) erase at most one copy. Then every stage is exactly repairable after \(\delta\in\Delta\) from a surviving record that separates all stage types (T8 Prop. 3.3 is satisfied), and the record capacity grows linearly with \(n\). \(\square\)

**What this shows.** The escape from Theorem 2 is exact: a finite schema plus a noncomputable/incompressible label stream yields unbounded progressive operational extension, repair closure and positive innovation rate. The price is an external noncomputable/incompressible resource (or an unbounded local alphabet/interface/record). The construction is a hand-checked event-structure schema, not a homogeneous finite-rule CA; embedding it in a fixed local rule is open (a fixed rule cannot generate a noncomputable stream without an oracle boundary).

**Bounded-interface variant.** If the interface arity is kept \(m=1\) and the local alphabet is allowed to grow, put the \(n+1\)-bit prefix on one port whose alphabet is \(\{0,1\}^{n+1}\). Then Theorem 1's hypothesis fails on alphabet size while \(GA\) still holds. Conversely, if \(q,m\) are bounded and \(\iota>0\), this is impossible by Theorem 1; the two obstructions combine into the resource column \((q,m,L,V,r)\).

**Weak-generativity boundary.** Replace \(\xi\) by a computable sequence (e.g. parity of the first \(n\) bits, or any explicit tower). Then \(CG\), \(UA\) and repair can still hold, but Theorem 2 gives \(\iota=0\), so \(GA\) fails. This is exactly the preprogrammed W5/W7 boundary.

---

## 6. Conflict and indefinite histories

### 6.1 Conflict fabrics

W6 (root plus mutually conflicting finite branches of lengths \(1,\ldots\)) satisfies \(CG\) in the existential-across-configurations sense but not \(UA\) and not conflict-robust \(CG\) (D8): every maximal configuration is one finite branch with bounded progressive height. D8 excludes this "conflict inflation": a fabric cannot satisfy conflict-robust \(CG\) merely by offering arbitrarily tall alternative finite branches. If every branch has unbounded height (e.g. a rooted infinite tree where every maximal branch is infinite), conflict-robust \(CG\) can hold without a single configuration containing all heights; the directed-family clause of D8 is the compactness condition (T7 Thm 4: unbounded height plus finite upper branching yields an infinite branch). The algorithmic obstruction of Theorem 2 applies *configuration by configuration*: if a finite program generates each branch's type trace, each branch has \(\iota=0\); unbounded branching adds no innovation. To get conflict-robust \(GA\), one needs either an incompressible oracle on every cofinal branch or unbounded description across branches.

### 6.2 Presheaf/context fabrics with empty global section

A presheaf of contexts can have local sections in every \(C_i\) and no global section (T3/T9 parity triangle). D9 abstracts the correct residual: local-section generativity is a cover-relative property, not a claim that one global history exists. It is non-vacuous: take the parity triangle with three pairwise contexts, each pair satisfiable but the triple unsatisfiable, and attach to each context a disjoint local tower (of height \(n\) for arbitrary \(n\)) whose labels are fresh local events. Each context has sections containing arbitrary-height progressive chains and overlaps agree on shared bit values, but there is no global configuration containing a chain. This shows that "no global section" and "local generativity" are independent; it also shows that D9 alone does not select a single actual history. Theorem 2 applies contextwise: if every context's tower is generated by a finite description of length \(\le L\), local innovation is zero; unbounded innovation requires unbounded total description or a noncomputable oracle in the contexts. The conflict-robust strengthening can be imposed on covers where contexts overlap.

### 6.3 Indefinite causal order (processes)

In a process-matrix/presheaf-of-operators fabric (T4), there is no global configuration and no definite causal order; the event-structure definitions of \(\Rightarrow_x\) and \(CG\) do not apply globally. The conservative statements are:

1. **Causally separable sector.** If a process is a mixture/convex combination of definite-order combs, each definite-order term is a classical-definite sub-fabric to which Theorems 1–4 apply termwise. Generativity of the process can be defined as existence of a term with a progressive chain of unbounded height; innovation is measured on that term's type trace. This is representation-relative to the decomposition, as required by T4.
2. **Non-causally-separable sector (quantum switch, etc.).** No definite-order decomposition exists; each intervention context assigns an order to the controls, and different contexts disagree. A global chain predicate is undefined. A local-section predicate can be defined over the process's intervention contexts (D9): each context has local chains, and overlaps need only agree on operational-type prefixes; no global order is required. Whether this yields a non-vacuous "indefinite generativity" predicate, and which resource measure (Hilbert dimension, channel capacity, record capacity) bounds it, is **open** (T4 O1–O3). The finite-state and algorithmic obstructions do not transfer naively because finite-dimensional quantum systems have continuum states, while accessible records remain finite (T4 survival table).

---

## 7. Exact assumptions, counterexamples, and open problems

### Assumptions used

- **A1 (Classical definite histories).** Theorems 1–4 and W8 use labelled event structures with hereditary configurations. D9/§6.3 are extensions by declaration; no theorem is claimed for indefinite processes.
- **A2 (Operational/intervention semantics).** \(CG\), \(GA\) and repair are relative to a declared intervention algebra and operational equivalence (T1 A2); without a concrete algebra they are semantic predicates.
- **A3 (Encoding and universal machine).** \(GA\) requires a computable encoding \(e\) of operational types and a fixed universal prefix machine \(U\); \(\iota\) is invariant under admissible computable recoding and machine change up to \(O(\log n)/O(1)\), but is not encoding-free. It does not use an observer model or loss.
- **A4 (Resources named).** \(q,m,V,L,r\) are distinct resource currencies. Theorem 1 uses \(q,m\); Cor. 1.1 adds \(V\); Theorem 2 uses description length \(L\); Theorem 4 uses record capacity \(r\). No bound transfers silently between currencies.
- **A5 (Noncomputable boundary).** Theorem 3 assumes the existence of a sequence with \(K(\xi\!\upharpoonright\!n)\ge n-O(1)\); existence is proved by counting (no large-cardinal or physical assumption). The construction is an infinite schema; finite prefixes are finite witnesses only.
- **A6 (No physical lift).** Nothing here forces geometry, dimension, curvature, quantum structure, or a physical interpretation.

### Counterexamples and exclusions (summary)

- **W7 preprogrammed tower.** Satisfies \(CG/UA\), fails \(GA\) by Theorem 2 (\(\iota=0\)); this is the main sharpening over Wave 2.
- **W5 parity tower.** Satisfies \(CG/UA\); its type trace is computable from \(n\) (arity/parity), so \(\iota=0\) and it is excluded by \(GA\). Interface growth is not sufficient.
- **W0/W2/W4.** Periodic, duplication and self-reproduction fail \(CG\) (type-constant); their \(K(T_n)\) is bounded anyway.
- **W1/W3.** No construction chain; \(W3\) has unbounded output diversity but \(CG\) fails; gadget inflation fails by Prop. 2.1.
- **W6.** Conflict inflation: \(CG\) holds across finite branches, \(UA\) and conflict-robust \(CG\) fail; no innovation if each branch is computable.
- **Contextual parity triangle + local towers.** D9 holds, global section and global chain fail; local innovation requires unbounded description.

### Open problems

1. **Encoding-free intrinsic predicate.** Prove or refute that no encoding-free, observer-free predicate can exclude W7 and admit a finite-schema construction; Cor. 2.1 gives the computable-presentation obstruction, but a noncomputable encoding could shift \(\iota\). A category-theoretic invariant (e.g. minimal description length of the type functor) is open.
2. **Homogeneous local-rule realization of the boundary.** Theorem 3 is an event-structure schema with oracle labels; realize it in a fixed finite-alphabet local rule with an explicit oracle boundary, or prove impossible.
3. **Repair-closed generativity beyond the record bound.** Theorem 4 is a pigeonhole bound under deterministic exact restoration; integrate with approximate/functional repair, redundancy codes, and the affine resource model quantitatively.
4. **Conflict/indefinite-order generativity.** Make D9 conflict-robust and prove a compactness theorem for local-section chains; define a process-matrix generativity predicate without a definite-order decomposition and a quantum resource bound.
5. **Finite certificates.** \(GA\) is asymptotic and undecidable in general; characterize the largest decidable finite-horizon fragment \(GA_N\) and its relation to observer-relative \(OED^O\).
6. **Geometry.** Determine whether \(GA\) or repair-closed accumulation forces depth/separator/dimension tradeoffs under a named cost model; Wave-2 T2/T7 and `manuscript_causal_fabric.md` §9 W3-P2 leave this open.

---

## 8. Literature and prior-art ledger

*All external items below were checked in this session at the level stated; T1's earlier primary reads are cited as inherited and marked. No novelty claim is made for the ingredients; the intended contribution is the sharp \(GA\) predicate, the finite-description obstruction (Thm 2), the oracle boundary (Thm 3), the repair-record bound (Thm 4), and the conflict/local-section integration.*

- **[P, primary fetched] Banzhaf et al. (2016), "Defining and simulating open-ended novelty: requirements, guidelines, and challenges," *Theory in Biosciences* 135:131–161, DOI 10.1007/s12064-016-0229-7.** URL `https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf`. Verified: p. 141 "Open-endedness is the continual generation of novelty" and "novelty/OE identified is relative to some model and meta-model"; p. 141 Type-0 variation; p. 142 Type-1 innovation (novelty that changes the model) and Type-2 emergence (changes the meta-model); p. 143 "Two of these types, innovation and emergence, we define as open-ended events"; p. 143 "Open-ended system: a system with the ability to continually produce open-ended events"; p. 143 "A continual production of novelty would require physical systems that are unbounded in space, time, and combinatorial possibilities"; pp. 143–144 theoretical vs effective open-endedness; p. 144 "one can conjecture that a finite discrete system cannot be theoretically open-ended." Relevance: their finite-discrete conjecture is here made exact under the algorithmic predicate (Thm 2), and their model/meta-model relativity is kept distinct from \(GA\) (which is description-relative, not observer-model-relative). Evidence: primary PDF read.

- **[P, primary fetched] B. Corominas-Murtra, L. F. Seoane, R. Solé (2018), "Zipf's law, unbounded complexity and open-ended evolution," *Journal of the Royal Society Interface* 15(149):20180395, DOI 10.1098/rsif.2018.0395, published 12 December 2018.** URL `https://pmc.ncbi.nlm.nih.gov/articles/PMC6303796/`. Verified: §3 Axiom 3.1 (open-ended if \(K(\Sigma(t))/t\le K(\Sigma(t+1))/(t+1)\) for all \(t\)); Axiom 3.2 (unbounded complexity: for any \(N\in\mathbb N\) there is \(t\) with \(K(\Sigma(t))/t>N\)); Axiom 3.3 (heredity: minimize \(S(\Sigma(t)\to\Sigma(t+1))\equiv K(\Sigma(t+1)\mid\Sigma(t))\)); §3 summary: "our working definition of open-endedness implies that the size of the algorithm describing the history of the system does not converge in time. Therefore, even if every evolutionary stage accepts a finite algorithm as a description, the evolutionary path is asymptotically uncomputable." Relevance: their asymptotic-uncomputability consequence is the direct anchor for Thm 2 and the oracle boundary Thm 3; their per-time normalization is stronger than our \(\liminf K/n>0\), and our Theorem 2 actually gives \(K(T_n)\le L+2\log n\), so their unbounded condition fails for every finitely described fabric. Evidence: primary PMC full text read; authors/venue verified via search and search-result metadata (PMC authors listed as B.C.-M., L.F.S., R.S.; exact authors confirmed by Royal Society/UPF records).

- **[A, abstract/search only] S. Hernández-Orozco, F. Hernández-Quiroz, H. Zenil (2018), "Undecidability and Irreducibility Conditions for Open-Ended Evolution and Emergence," *Artificial Life* 24(1):56–70 (arXiv:1606.01810; earlier ALife XV 2016).** Verified only abstract and search metadata: they define OEE for computable dynamical systems via complexity increase \(C(S(M_0,t))<C(S(M_0,t'))\), discuss sophistication/coarse sophistication and busy-beaver logical depth, and state that decidability imposes limits to stable complexity growth, with undecidability claimed as a condition. The full PDF/HTML extraction failed in this timebox, so theorem numbers and exact hypotheses are **not** verified and are not relied on for any proof here. Relevance: independent abstract-level corroboration that finite/computable dynamics face complexity-growth limits; Thm 2 is proved directly and does not depend on this source.

- **[S, search lead/secondary] M. Montévil and M. Mossio (2015), "Biological organisation as closure of constraints," *Journal of Theoretical Biology* 372:179–191.** URL lead `https://montevil.org/assets/pdf/2015-MM-Organisation-Closure-Constraints.pdf` (404 in this session); search-result excerpt records "the distinction between limiting and generative constraints" and "closure of constraints". Used only as qualitative motivation for treating repair/maintenance as a generative constraint rather than a separate add-on; no formal definition from this source is load-bearing. Wave-2 T8's D5/Prop. 3.3 are the formal repair anchors used in Theorem 4.

- **[P inherited from Wave-2 T1] E. Hughes et al. (2024), "Position: Open-Endedness is Essential for Artificial Superhuman Intelligence," ICML/PMLR 235, §2.1 pp. 2–3.** Observer-relative novelty/learnability; T1 Def. 8 and the \(OED^{O}\) comparison in Prop. 2.2 are inherited from that primary read; not re-fetched here.

- **[P inherited from Wave-2 T1] C. H. Bennett (1988), "Logical Depth and Physical Complexity," in *The Universal Turing Machine—A Half-Century Survey*, ed. R. Herken, Oxford University Press, pp. 227–257.** Definition 1, Theorem 1 (Slow Growth Law) pp. 17–18, and §5 pp. 25–29 as recorded in T1; used only as background that computational work/depth is resource-limited, not as a definition of \(GA\).

- **[P inherited] G. Winskel (1987), "Event Structures," LNCS 255, pp. 325–392, Defs. 1.1.1–1.1.2.** Event structure/configuration presentation; inherited via Wave-2 T1.

- **[Internal]** Wave-2 T1 (`T1_generativity_predicate.md`), T4 (`T4_quantum_indefinite_boundary.md`), T7 (`T7_infinite_locally_finite.md`, Counterexample 8, Thms 4–5), T8 (`T8_objects_identity_replacement.md`, D4–D5, Prop. 3.3, Cor. 3.4), `SYNTHESIS_WAVE2.md` §1.3/§5.1, `AUDIT_WAVE2.md` M-01–M-05 (audit findings are about Wave-2 artifacts and do not affect the present note), and `manuscript_causal_fabric.md` §9. These are internal reports, not external primary evidence.

- **[Self-contained proof]** Theorem 3's existence of a sequence with \(K(\xi\!\upharpoonright\!n)\ge n-O(1)\) follows directly from the standard counting bound for prefix-free programs (at most \(2^{m}\) programs of length \(<m\)); no external citation is required.

**Novelty assessment.** The component ideas are prior: constructional strict extension (Wave-2 T1), open-endedness as unbounded algorithmic complexity (Corominas-Murtra et al. 2018), finite-discrete limits (Banzhaf et al. 2016), repair-record injectivity (Wave-2 T8), finite-state/finite-interface collapse (Wave-2 T1 and Lean core). The present note's additions are the explicit \(GA\) predicate, the finite-description obstruction with explicit \(L+2\log n\) bound (Thm 2), the computable-presentation corollary (Cor. 2.1), the incompressible-oracle boundary construction with repair (Thm 3), the repair-record bound (Thm 4), and the conflict/local-section formulations. No literature-first claim is made for the packaging.

---

## 9. Residual risks and manifest

- **Main result.** Generativity cannot be certified by unbounded structural type novelty alone: every finite-description fabric, including preprogrammed towers, universal CA and computable universal constructors, has zero asymptotic algorithmic innovation (Thm 2). Requiring positive innovation (\(GA\)) excludes W7/W5/W0–W4/W6 and is attained exactly by adding a noncomputable/incompressible external stream (Thm 3). Repair closure adds a record-capacity bound \(n\le 2^r-1\) (Thm 4). Conflict/indefinite fabrics require conflict-robust (D8) and local-section (D9) formulations; no claim is made for non-causally-separable processes.
- **Risks.** (i) \(GA\) is semantic and depends on a declared computable encoding \(e\); it is description-relative, not encoding-free, and no finite prefix certifies it. (ii) W8 is an event-structure schema with oracle labels, not a homogeneous local-rule realization; embedding in a fixed local rule with an oracle boundary is open. (iii) Theorem 4 is a deterministic exact-restoration pigeonhole bound; functional/approximate repair escapes it. (iv) D9 is intentionally weak and can be satisfied by contextwise disjoint towers; a stronger conflict-robust local-section theory is open. (v) No geometry, dimension, quantum or physical lift is claimed. (vi) External source verification: Banzhaf, Corominas-Murtra et al., and Banzhaf's page numbers were read in this session; Hernández-Orozco et al. only at abstract/search level; Montévil–Mossio only at search-snippet level; Hughes/Bennett/Winskel inherited from Wave-2 T1 primary reads.
- **Changed files.** Created `notes/computation_as_spacetime/wave3/T1_generativity_obstruction.md`; no other file modified; no commit.
- **Validation.** No code or Lean run in this timebox; all theorem proofs are hand proofs; the only arithmetic bounds are the explicit cardinalities in Thm 1/Cor. 1.1 and the \(2^r\) pigeonhole in Thm 4.
