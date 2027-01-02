# Wave-3 T6 — Intrinsic Schema/Scale Selection, Repair Closure, and Causal-Fabric Fibrations for Acyclic Branching/Conflict Fabrics

*Research-worker note, Wave 3, recovered missing T6. Strict 12-minute timebox. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `WAVE3_BRIEF.md`, Wave-2 `T5_observer_bootstrapping.md`, `T8_objects_identity_replacement.md`, `L3_objects_gliders.md`, `L6_observer_views.md`, and Wave-3 `T1_generativity_obstruction.md`, `T2_conflict_generativity.md`, `R4_repair_lineages.md`, `T5_dimension_dictionary_sustained_geometry.md`, `T10_adversarial_wave2_critique.md` (W3-C6/C9). Minimal web: the graph-fibration template is inherited as `[W2]` from T5/T2/L6 (Boldi–Vigna 2001 theorem locators there); not re-fetched. Only this file created; no other edits; no commit.*

**Evidence labels.** **[D]** definition/derivation/proof or counterexample of this note; **[C]** exact finite computation run in this pass (inline Python, not committed); **[W2]** verified result recorded in a Wave-2 note read here; **[W3]** Wave-3 internal result read here; **[OPEN]** unresolved.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** What must a causal fabric possess for sustained generative organization rather than one-shot computation? T6 addresses three residual Wave-2 gaps (priority 6): (a) can object schema/scale be *selected intrinsically* rather than supplied; (b) is repair closure part of generativity or a separate maintenance condition; (c) what is the causal-fabric analogue of graph fibrations/minimum base for *acyclic* branching/conflict fabrics?
2. **Alternatives and assumptions.** (i) Schema selection as automorphism-invariant choice vs selection natural under a morphism class vs observer-recoverable selection vs required in all realizations (T5 §3 four readings). (ii) Scale as intrinsic order-invariant function vs supplied presentation. (iii) Repair closure as a conjunct of generativity vs an independent resource-indexed predicate. (iv) For fibrations: graph/Hasse-DAG covers vs order/configuration-local covers; rooted (unique minimal event) vs unrooted branching fabrics; conflict-free posets vs conflict/configuration structures. Carrier: finite labelled posets for exact results; rooted configuration structures noted for conflict; no global clock, foliation, metric, lattice or dimension.
3. **Advance / boundary / failure.** Advance: exact separation of "intrinsic" readings (weak invariance is conventional; natural/recoverable selection fails in general); repair closure shown logically independent of generativity but budget-coupling under exact restoration; exact acyclic covering twins (4-crown base, 8-crown cover), rooted-rigidity theorem, and unique minimum base for the 8-crown. Boundary: rooted fabrics have no nontrivial causal covers; conflict lifting unresolved. Failure: calling an Aut-invariant convention "intrinsic", folding maintenance into generativity, or importing graph covers without checking configuration lifting.
4. **Avoiding proxy progress.** No theorem/example count or certificate is progress. Load is carried by the four-way intrinsic taxonomy, the two independence witnesses for repair, and the exact fibration statements/counterexamples.
5. **Unresolved / redirection.** No unique contentful intrinsic schema or scale; no general minimum-base uniqueness theorem for arbitrary unrooted acyclic posets; no conflict-fabric fibration definition with lifting; repair-closure realization in a homogeneous fixed-rule CA remains open. These redirect Wave-3 synthesis rather than add targets.

---

## 1. Carrier and definitions

**D1 (acyclic causal fabric, view).** A *finite labelled poset* is \(P=(E,\le,\ell)\); histories are its downsets. Its *event view* is the rooted past \(v_P(e)=(\downarrow e,\le,\ell\upharpoonright\downarrow e)\). A *rooted configuration structure* is \(\mathcal C=(E,\mathcal C)\) with \(\varnothing\in\mathcal C\subseteq\mathcal P(E)\) (T2 DEF-B1); configurations are possible histories, all events remain. Neither carrier supplies a clock, coordinates or a preferred foliation.

**D2 (schema family and selection rule).** Fix a class of fabrics \(\mathfrak F\). A *schema selection rule* is a map \(S\) assigning to each \(P\in\mathfrak F\) a schema family \(\mathcal O(P)\) (or a single grain/schema). It is:
- **weakly intrinsic** if \(S(\alpha P)=S(P)\) up to structural equivalence for every \(\alpha\in\operatorname{Aut}(P)\) (T5 "absolutely intrinsic");
- **natural** over a declared morphism class \(\mathsf M\) (here embeddings) if every \(f:P\hookrightarrow Q\) in \(\mathsf M\) carries selected supports to selected supports;
- **epistemically intrinsic** relative to an architecture \(\alpha\) if an \(\alpha\)-record map \(o\) factors \(S\) (i.e. \(S(P)\) depends only on \(o(P)\));
- **necessary** if every fabric in the class carries the selected structure.

**D3 (causal fibration and base).** Let \(p:P\to B\) be a surjective map of labelled posets. It is a *causal fibration* if (i) \(x\le y\Rightarrow p(x)\le p(y)\) and labels are preserved; (ii) *(unique lower lift)* for every \(x\in P\) and \(b\le p(x)\) there is a unique \(x'\le x\) with \(p(x')=b\); (iii) *(unique upper lift)* for every \(x\in P\) and \(b\ge p(x)\) there is a unique \(x'\ge x\) with \(p(x')=b\). A *base* of \(P\) is a target \(B\) of a causal fibration; a *minimum base* is a base of least cardinality. This is the poset analogue of the Boldi–Vigna graph fibration/minimum base (`[W2]` T5 §5, T2 §6: Def. 1 p. 6, Lifting Lemma p. 8, Thm. 1 p. 9), with the local bijection condition specialized to lower and upper order lifting.

**D4 (repair closure, inherited).** Damage class \(\Delta\), repair specification \(L\), replacement via interface \(j:\partial O\hookrightarrow\mathcal F\) (T8 D4–D5); a progressive chain is \(\Delta\)-repair-closed if after every \(\delta\in\Delta\) at every stage there is a future replacement restoring the stage's type (functional) or support type (exact) with no external constructor (T1 D7 `[W3]`).

---

## 2. Can schema or scale be selected intrinsically rather than supplied?

**Proposition 1 (weak intrinsic selection is always available and therefore conventional) [D].**
For every finite fabric \(P\), there exists an \(\operatorname{Aut}(P)\)-invariant selection of a nontrivial convex decomposition whenever any proper nonempty convex subset exists: enumerate all partitions of \(E\) into convex blocks, encode each block as an induced labelled subposet up to isomorphism, encode the multiset partition lexicographically, and select the least code. The code is an isomorphism invariant, so its blocks are \(\operatorname{Aut}(P)\)-orbits as a set and the selection is weakly intrinsic.
*Consequence.* Weak \(\operatorname{Aut}\)-invariance cannot distinguish an "intrinsic" object decomposition from an arbitrary supplied lexicographic convention; it is non-vacuous but not contentful. What can fail is *uniqueness/orbit-level selection*: in the Y-poset \(p<q,\ p<r,\ q\parallel r\) (T8 §3.2), \(\operatorname{Aut}\cong C_2\) swaps \(q,r\), so no weakly intrinsic rule selects one successor; it can only select the pair \(\{q,r\}\) (if a two-event schema is allowed) or neither. The same holds for the two-copy fabric where copies are in one orbit (T8 §3.2, R4).

**Proposition 2 (no nontrivial natural convex decomposition under embeddings) [D].**
Suppose a selection rule is natural for induced order embeddings and every selected support must be convex in every host fabric. Then it cannot select any proper nontrivial support containing a comparable pair. *Proof/witness.* In the 4-chain \(a<b<c<d\), any proper convex block with a comparable pair has a cover relation between two of its elements. Embed the 4-chain into the 5-chain \(a<x<b<c<d\) by \(a\mapsto a,b\mapsto b,c\mapsto c,d\mapsto d\); this is an induced order embedding (the image induces the 4-chain and \(x\) lies outside it, creating no new comparabilities among image events). Naturality transports the selected support to \(\{a,b\}\) in the host, but \(a<x<b\) makes \(\{a,b\}\) non-convex. So no natural family of proper convex supports containing a comparable pair survives all induced order extensions; antichain blocks are not ruled out by this witness, but no duration/order-bearing object is naturally selectable. \(\square\)

**Proposition 3 (scale is not uniquely intrinsic) [W2, D].**
1. The diamond \(D_k=\{x<z_i<y: i=1,\dots,k\}\) has height \(2\) for all \(k\) but interval cardinality \(|[x,y]|=k+2\) (T5 Prop. 2). Height and cardinality are both order-defined (hence invariant under poset automorphisms) and disagree on the same fabric: a height clock and a cardinality clock give different "durations"; neither is privileged without a metric/scale axiom.
2. The one-event fabric is refined by a bounded subdivision to either the 2-chain \(u<v\) or the 2-antichain \(u\parallel v\); both project to the same one-event macro-presentation, but their order complexes are contractible vs \(S^0\) (T8 Prop. 4.1(2), E2 C7). A macro-presentation plus "same scale" does not determine micro causal structure. Conversely rescaling/simulation is a declared relation \((m,t,z)\), not a canonical block decomposition (Nesme–Theyssier, T8 §4.1(4)).
Hence there is no unique intrinsic scale selection; intrinsic scale functions exist (height, width, cardinality, dimension exponents) but are non-unique and can disagree. A cost/limit criterion or observer architecture must be supplied.

**Proposition 4 (recoverable schema selection fails across view-equivalent fabrics) [W2, D].**
Let \(o\) factor through the rooted event view \(v_P(e)\) (or through a depth-\(h\) accessible past). (i) *Horizon pair:* a finite chain ending at \(b\) and the same past extended by one future event have isomorphic \(\downarrow b\); no architecture reading only \(\downarrow b\) can select the future object or decide finiteness (T5 Prop. 3, G1 Thm. 5.5). (ii) *Causal covering twins:* the 4-crown and 8-crown of Theorem 9 are non-isomorphic finite acyclic posets with the same rooted-past view types; a single-event observer whose record is its past view cannot distinguish them, so no architecture-uniform selection can return the fabric's true size/grain on both. Thus schema selection is neither class-uniform recoverable nor necessary across these fabrics; only weakly intrinsic relative to a fixed class.

**Verdict (schema/scale).** A schema/scale can be "selected intrinsically" only in the weak automorphism-invariant sense, which is always possible via a canonical encoding but is convention-laden and cannot break symmetry. No unique contentful schema or scale is forced by the fabric alone. The genuine canonical fabric-level decompositions remain those of T8 Criterion 4.2 (parallel components, ordinal factors, unique strong-module tree), and they may be trivial or too coarse. Any object or scale claim must therefore declare at least one of: a morphism/naturality class, an observer architecture, or a resource/limit budget.

---

## 3. Decomposition and repair closure: part of generativity or independent maintenance?

**Proposition 5 (repair closure and generativity are logically independent) [W3, D].**
1. *Repair closure without generativity.* A static redundant design such as the state set \(\{000,111\}\) under single-bit erasure is exactly repairable from the surviving two bits by majority (records \(00\) vs \(11\) are distinct), yet there is no progressive constructional chain and no new operational type. At the fabric level, R4's `redundant_repair` poset has exact one-arm repair within threads \(L_0,L_1\) and no progressive chain of distinct types (`[W3]` R4 §4 all counts recomputed there). Hence \(\Delta\)-repair closure \(\not\Rightarrow CG\)/\(GA\).
2. *Generativity without repair closure.* Take an infinite linear fabric \(e_0<e_1<\cdots\) with pairwise distinct labels \(\ell_i\), and let modules \(A_n=(e_0<\dots<e_n)\) be the progressive chain with distinct types (distinct length/labels). It has \(CG\) and \(UA\) (one configuration contains the infinite chain), but for the damage class \(\Delta\) containing deletion of \(e_0\) (or of any unique labelled stage event), no future realization of \(A_n\) or of its labelled type exists: exact restoration fails. Hence \(CG\)/\(UA\) \(\not\Rightarrow \Delta\)-repair closure. \(\square\)

**Proposition 6 (repair closure adds a record-cost axis, not novelty) [W3].**
Let a progressive chain have distinct stage types \(\tau(A_0),\dots,\tau(A_n)\) and let \(\delta\in\Delta\) leave only a deterministic surviving record \(r(A_i)\) of at most \(r\) bits from which exact restoration (or functional restoration targeting the stage as a distinct design-set member) must succeed. Then \(r\) is injective on the \(n+1\) stage types, so \(n+1\le 2^r\), i.e. \(n\le 2^r-1\) (T1 Theorem 4 `[W3]`, from T8 Prop. 3.3). Corollary: if a growing progressive chain is to be repair-closed against such damage, its surviving-record capacity must grow at least logarithmically in the stage count; repair closure never increases algorithmic innovation \(\iota\), and can be imposed on a \(\iota=0\) computable tower (T1 W5/W7) as well as on a \(\iota>0\) oracle tower (T1 W8 adds redundant record copies). Thus repair closure is an *independent maintenance predicate* coupling to generativity only through cost \((n,r,\text{redundancy})\); the natural object is the product predicate \((\text{generativity}),(\Delta\text{-repair closure with record bound }r)\), not a single collapsed predicate.

**Proposition 7 (repair closure is interface- and schema-relative; ties to decomposition) [W3].**
1. Under T8 D4 replacement through boundary \(j:\partial O\hookrightarrow\mathcal F\), any damage \(\delta\) that deletes an interface event of \(j\) admits no repair step through \(j\) unless an undamaged duplicate of the boundary exists. So repair closure is only defined relative to a declared damage class preserving the interface (or containing a backup interface).
2. Repair reachability need not respect decomposition into replacement threads: in R4's `redundant_repair` under all nonempty damage, the bare boundary record \(\{s\}\) is shared by all four realizations across types \(L_0,L_1\), so existential repair connectivity collapses to one component while strict replacement threads are two (R4 §4; `[C]` there). Deterministic exact repair fails though existential candidates exist.
3. Which substructures count as repair units inherits the schema-grain non-uniqueness of §2 and T8 Criterion 4.2 (strong modules may be trivial, e.g. rigid prime \(N\); two minimal separators are ambiguous in a ladder). Thus "repair decomposition" is not fabric-intrinsic.
\(\square\)

**Verdict (repair).** Repair closure is not part of generativity; it is an independent maintenance condition. It is logically orthogonal to novelty/innovation (Prop. 5), resource-couples to it under exact restoration (Prop. 6), and is relative to the declared interface, damage class, schema and grain (Prop. 7). Folding it into generativity would either make generativity imply maintenance (false by Prop. 5(2)) or make maintenance imply generativity (false by Prop. 5(1)). Sustained organization may require both, but the theory should keep them as separate axes and report the resource cost of their conjunction.

---

## 4. Causal-fabric fibrations and minimum base for acyclic branching/conflict fabrics

### 4.1 Rooted rigidity

**Theorem 8 (rooted acyclic fabrics have no nontrivial causal covers) [D].**
Let \(P\) be a poset with a least element \(0\). Then every causal fibration \(p:P\to B\) is an isomorphism. The same holds if \(P\) has a greatest element.
*Proof.* Surjectivity makes \(p(0)\) least in \(B\): for every \(y\in P\), \(0\le y\Rightarrow p(0)\le p(y)\). Given \(y\in P\), let \(b=p(y)\ge p(0)\). By unique upper lifting there is a unique \(y'\ge 0\) with \(p(y')=b\); since \(y\ge0\) and \(p(y)=b\), uniqueness gives \(y'=y\). Hence if \(p(y_1)=p(y_2)\), both equal the unique lift of that value above \(0\), so \(y_1=y_2\). A surjective injective local isomorphism is an isomorphism. \(\square\)
*Corollary 8.1.* A rooted event structure with a least causal event has no nontrivial event-level causal covering, even if it has branching/conflict after the root; nontrivial covers require at least two minimal events (or cycles/non-poset structure). This proves and sharpens the T5 §5 caveat: the absence of covers is a *rootedness* fact, not merely acyclicity.

### 4.2 Exact acyclic covering twins: the crown pair

**Theorem 9 (4-crown / 8-crown covering twins) [C, D].**
Let \(B\) be the 4-element crown poset: minima \(x_0,x_1\), maxima \(y_0,y_1\), with \(x_i<y_j\) for all \(i,j\in\{0,1\}\). Let \(P\) be the 8-element crown: minima \(x_0,\dots,x_3\), maxima \(y_0,\dots,y_3\), with \(x_i<y_i\) and \(x_i<y_{i-1}\) (indices mod 4). Define \(p(x_i)=x_{i\bmod 2}\), \(p(y_i)=y_{i\bmod 2}\). Then:
1. \(p:P\to B\) is a surjective causal fibration with fibres of size 2;
2. \(P\) and \(B\) are non-isomorphic finite acyclic conflict-free posets (\(|P|=8>4=|B|\)), both of height 2;
3. for every event \(e\in P\), \((\downarrow e,\le,\ell)\cong(\downarrow p(e),\le,\ell)\) (local pasts: singleton for minima, a 3-element V for maxima), and dually for futures.
*Proof.* Every event of \(P\) has its two lower or upper neighbours mapped bijectively to the two lower/upper neighbours of its image: for \(y_0\) lower \(\{x_0,x_3\}\mapsto\{x_0,x_1\}\), for \(y_1\) lower \(\{x_1,x_0\}\mapsto\{x_1,x_0\}\), etc., and symmetrically for upper sets of \(x_i\). Transitivity is vacuous beyond height 2, and the dictionary check in `[C]` verifies all lower/upper lift conditions. Labels are the two order-theoretic roles. \(\square\)
*Interpretation.* This is an exact acyclic analogue of the anonymous-network \(C_3/C_6\) covering twins (T5 Prop. 3(2), L6 §5): no observer whose passive record factors through the rooted past of one accessible event can distinguish the 4-crown from the 8-crown, yet they differ in event count and in the number of maximal histories. It qualifies T5 §5 and Wave-2 synthesis §"T5/L6 live in anonymous graph specialization": *unrooted* acyclic posets with nontrivial order-complex topology do admit finite connected causal covers. The 4-crown's order complex is the 1-dimensional flag circle \(S^1\), which is why a 2-fold cover exists; rooted posets (contractible cone point) do not (Theorem 8).

**Note on fibration choice.** The diamond poset \(x<z_1<x_2<y\) (with \(x<y\), \(z_1\parallel z_2\)) has a 2-fold **Hasse-DAG graph cover** by the 8-cycle orientation, but that map is *not* a causal fibration: a lift of \(y\) would have two lifts of the common cause \(x\) below it, violating unique lower lifting. Thus "acyclic cover" must name the lifting class; graph-Hasse covers and order/configuration fibrations differ.

### 4.3 Minimum base and the view-quotient pitfall

**Theorem 10 (minimum base of the 8-crown is the 4-crown, uniquely) [C].**
Among all labelled posets with at most 4 elements, the 4-crown is the unique (up to isomorphism) target admitting a surjective causal fibration from the 8-crown; no poset with \(\le3\) elements is a base.
*Method.* Inline exhaustive check: enumerated all 1, 3, 19 and 219 labelled posets on \(1,2,3,4\) elements (reflexive-transitive closures of all subsets of ordered pairs) and all surjective maps \(\{0,\dots,7\}\to\{0,\dots,k-1\}\), testing weak monotonicity and unique lower/upper lifting; counts of base isomorphism classes: \(k=1:0,\ k=2:0,\ k=3:0,\ k=4:1\) (the 4-crown). The 4-crown itself has no smaller base, so \(\Omega(P)=B\) is minimum and unique for this fabric. This is the first exact causal-fabric minimum base constructed here; a general theorem for all finite unrooted acyclic posets remains open.

**Proposition 11 (naive view quotient is not always a fibration/base) [D].**
Let \(Q\) be the diamond \(x<z_1,z_2<y\). The rooted-past view classes are \([x]\), \([z_1]=[z_2]\), \([y]\). The quotient by view class is the 3-chain \([x]<[z]<[y]\), but the quotient map is not a causal fibration: \(x\) has two upper events \(z_1,z_2\) over \([z]\), violating unique upper lifting. Hence a minimum causal base is not in general the quotient by rooted-view equivalence; extra quotient structure or a different equivalence is needed. (This parallels the graph-fibration fact that the minimum base is finer than the raw equal-view partition in general.)

### 4.4 Conflict fabrics: exact obstacle and open definition

**Proposition 12 (naive conflict duplication fails connectivity or locality) [D, OPEN].**
In the rooted configuration structure \(B_{\mathrm{conf}}=(\{r,a,b\},\{\varnothing,\{r\},\{r,a\},\{r,b\}\})\) (root \(r\) enables mutually exclusive \(a,b\)), the naive 2-fold copy \(P=B_{\mathrm{conf}}\sqcup B_{\mathrm{conf}}\) is a fibration with trivial fibres *if disconnected covers are allowed*, but it is disconnected and hence not the causal analogue of a connected covering. Any attempt to connect the copies by identifying their roots collapses the fibre over \(r\) to size 1 (mixing fibre sizes), and adding pointwise cross-conflicts between copies changes the configuration family in a way that is not captured by event-level lifting of the order alone. Therefore a conflict-fabric fibration needs a declared lifting condition for *configurations* (existence/transport of alternative histories), not only order or binary conflict; we do not construct a connected nontrivial conflict covering twin here.
*Status.* Exact: the 4-crown/8-crown theorem resolves the acyclic conflict-free case; the conflict case is open. The natural candidate definitions are (i) a **configuration fibration**: surjective \(p:E\twoheadrightarrow E'\) such that every finite configuration \(X'\) in the base lifts uniquely along a path of causal extensions once a lift of one event is chosen, with conflicts lifted as alternative extensions (configuration-local, T2 DEF-A); or (ii) an **event-structure folding** (Baldan–Raffaetà, T8 §4.2) with fibre constraint, which is behaviour-preserving but not a part decomposition. Neither yields a minimum-base theorem in this pass. Rooted conflict structures are covered by Theorem 8 at the order level (no order-fibration twins with a least event).

---

## 5. Answers to the three questions

1. **Intrinsic schema/scale selection?** Only weakly (automorphism-invariant), and then always via a conventional encoding; no unique contentful schema or scale is selected by the fabric. Symmetry (Y-poset, copies), embedding naturality, scale measures (height vs cardinality; subdivision), and view-equivalent fabrics (4-crown/8-crown; horizon pairs) give exact obstructions. The only canonical fabric-level decompositions are parallel/ordinal factors and the strong-module tree (T8 4.2), which can be trivial or coarse. Declare a morphism class, observer architecture, or budget.
2. **Repair closure: generativity or maintenance?** Independent maintenance. Exact witnesses show repair without generativity (redundant designs) and generativity without repair (fragile labelled tower). Under exact restoration, repair closure imposes a separate record-capacity bound \(n\le 2^r-1\) (T1 Thm 4); it is interface/damage/schema-relative and can collapse canonical replacement threads under catastrophic damage (R4). Keep generativity and \(\Delta\)-repair closure as separate axes; report joint resource cost.
3. **Fibrations/minimum base for acyclic branching/conflict fabrics?** Exact causal order-fibration theory exists for the conflict-free case: rooted posets are rigid (Theorem 8); unrooted 4-crown has the 8-crown as a connected 2-fold covering twin with identical rooted past views (Theorem 9); the 4-crown is the unique minimum base of the 8-crown (Theorem 10, exhaustive). View quotient is not always a base (Prop. 11). Conflict lifting is open, with an explicit connectivity/fibre-size obstruction to naive duplication (Prop. 12).

---

## 6. Open gaps and residual risks

- **General minimum-base uniqueness** for arbitrary finite unrooted acyclic posets under causal fibrations; whether every fibration is outperformed by a unique least base analogous to Boldi–Vigna Thm 1 (only the 8-crown and rooted class are proved here).
- **Configuration/conflict fibration:** a definition that lifts branching, disjunctive causes and conflict, with connected covering twins or a no-go theorem. The conflict carrier of D1 (rooted configuration structure) is not covered beyond Prop. 12.
- **Infinite locally finite fabrics:** rooted-rigidity (Theorem 8) holds without finiteness, but minimum base/covering theory and view isomorphism for infinite fabrics are not developed (T8 open (b)).
- **Intrinsic selection under a resource bound:** whether a computable/local selection rule satisfying a declared budget selects a non-trivial grain on a meaningful class, or whether a no-go theorem holds (only the weak/natural/recoverable separations are proved).
- **Repair in fixed local rules:** the independence result is at schema/fabric level; a homogeneous finite-rule CA realization of a repair-closed progressive tower with growing record is open (T1 residual).
- **Evidence scope:** finite theorem 10 uses exhaustive search over labelled posets with \(\le4\) elements and surjective maps; not committed as code, so independent re-run requires the described enumeration. All other results are symbolic proofs or inherited `[W2]/[W3]` results. No web source was fetched this pass; no novelty claim for graph-fibration concepts (Boldi–Vigna 2001 as recorded in T5/T2) or for strong-module/folding results (T8). The 4-crown/8-crown construction, rooted-rigidity proof and T6 integrations are this note's `[D]` contribution.

---

## 7. Reproducibility note (for the exact computation)

Inline Python (stdlib only) built the 8-crown and 4-crown Boolean order matrices, tested weak monotonicity plus unique lower and upper lifting for \(p(x_i)=x_{i\bmod2},p(y_i)=y_{i\bmod2}\) (result: True), then enumerated all posets on \(k\le4\) elements as transitively closed irreflexive relations and all \(k^8\) maps, reporting base iso-class counts \(0,0,0,1\) for \(k=1,2,3,4\) and the 4-crown matrix as the sole class. Command was a here-document to `python3` in `/tmp`; no files were written to the repository.
