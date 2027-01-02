# Wave-4 T7 — Schema/Scale Selection, Conflict-Fabric Fibrations, Minimum Base, and Repair Closure

*Research-worker note, Wave 4. Strict 18-minute timebox. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `WAVE4_BRIEF.md`, Wave-3 `T6_objects_schema_fibration.md`, and Wave-2 `T5_observer_bootstrapping.md` / `T8_objects_identity_replacement.md` (plus Wave-3 `T2_conflict_generativity.md` and `SYNTHESIS_WAVE3.md` for carrier definitions). Only this file created; no other edit; no commit.*

**Evidence labels.** **[P]** primary source fetched and read in this pass (locators below); **[W3]/[W2]** result recorded in a Wave-2/3 note read here; **[D]** definition, derivation, proof or counterexample of this note; **[C]** exact finite computation run inline in this pass (ephemeral `/tmp`, not committed); **[OPEN]** unresolved.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** What structure must a causal fabric carry for sustained generative organization? T7 closes the Wave-3 T6 gaps: does a conflict/branching fabric admit a lifting notion with nontrivial connected covers and a minimum-base theorem; can schema/scale be selected intrinsically; and how do repair closure and generativity separate on exact small conflict fabrics?
2. **Alternatives and assumptions.** (a) Fibration lifting as *existence* of lifts (Baldan–Raffaetà foldings) vs *uniqueness anchored at a nonempty configuration* (this note) vs *local in-isomorphism of histories* (proper version). (b) Acyclic carrier as poset event structure (families of finite posets, Baldan–Raffaetà Def. 2) vs set-only rooted configuration structure (T2 DEF-B1). Local order is retained where it changes the answer. (c) Schema intrinsic in the four T5/T6 senses (Aut-invariant, natural, epistemically recoverable, necessary), plus the minimum-base quotient as a candidate canonical schema. (d) Repair closure as independent maintenance; exact vs functional restoration; local-record vs anchored observers.
3. **Advance / boundary / failure.** Advance: an exact connected 2-fold conflict covering twin \(P\to B\) with disjunctive reconvergence; proof that weak unique-lift configuration fibrations fail minimum-base uniqueness (two non-isomorphic prime bases), while adding local-history isomorphism and poset consistency restores uniqueness in the tested example; conflict-specific repair/generativity separation. Boundary: no general minimum-base theorem; no contentful intrinsic schema/scale. Failure: importing graph-fibration uniqueness without local in-isomorphism; treating rooted posets as covering all acyclic conflict fabrics; treating redundancy as exact repair.
4. **Avoiding proxy progress.** Counts are evidence only for the exact exhaustiveness claims. The load is carried by the definitions, the \(P/B/V\) theorems, the weak-vs-proper distinction, and the exact counterexamples.
5. **Unresolved / redirection.** General prime-base uniqueness under proper configuration fibrations; conflict/infinite locally finite versions; observer-architecture recoverability of minimum base; homogeneous-rule realization of repair-closed conflict towers. These remain open rather than new ladder targets.

---

## 1. Carriers and fibration definitions

**D1 (poset event structure; inherited).** A *finite poset event structure* is \(\mathcal E=(E,\mathrm{Conf}(\mathcal E),\lambda)\) where \(\mathrm{Conf}(\mathcal E)\) is a coherent, prefix-closed family of finite labelled posets on subsets of \(E\) [P: Baldan–Raffaetà arXiv:1907.07042v1 Def. 2 p. 4; prefix order Def. 1 p. 4]. A *rooted configuration structure* is the set-only specialization \((E,\mathcal C)\) with \(\varnothing\in\mathcal C\) (T2 DEF-B1 / vGP, `[W3]`). Neither carrier supplies a clock, foliation, metric or coordinates.

**D2 (anchored configuration fibration, ACF).** Let \(\mathcal P=(E_P,\mathrm{Conf}_P,\lambda_P)\) and \(\mathcal B=(E_B,\mathrm{Conf}_B,\lambda_B)\) be poset event structures. A map \(p:E_P\to E_B\) is a **configuration fibration** if:
1. **(strong configuration morphism)** \(\lambda_B\circ p=\lambda_P\); for every \(C\in\mathrm{Conf}_P\), \(p\) is injective on \(C\) and the induced poset \(p(C)\) (order \(p(x)\le_{p(C)}p(y)\iff x\le_C y\)) belongs to \(\mathrm{Conf}_B\) (cf. [P: Baldan–Raffaetà Def. 13 p. 10]);
2. **(order well-definedness)** if \(p(C)=p(C')\) as event sets, the induced local orders coincide;
3. **(base coverage)** every \(D\in\mathrm{Conf}_B\) equals \(p(C)\) for some \(C\in\mathrm{Conf}_P\), and \(p(E_P)=E_B\);
4. **(unique anchored extension lifting, UEL)** for every nonempty \(C\in\mathrm{Conf}_P\) and every \(b\in E_B\setminus p(C)\) with \(p(C)\cup\{b\}\in\mathrm{Conf}_B\), there is a **unique** \(e\in E_P\setminus C\) with \(p(e)=b\) and \(C\cup\{e\}\in\mathrm{Conf}_P\).

The set-only version (drop local orders and condition 2) is the **weak ACF**. A **proper configuration fibration** additionally requires
5. **(local-history in-isomorphism)** for all \(x,y\in E_P\) with \(p(x)=p(y)\), the sets of principal past histories \(\mathrm{Hist}(x)=\{C[x]:C\in\mathrm{Conf}_P,\ x\in C\}\) and \(\mathrm{Hist}(y)\) are in root- and label-preserving poset isomorphism (\(C[x]=\{z\in C:z\le_C x\}\); cf. [P: Def. 3 p. 5]).
A **base** of \(P\) is a target of an ACF; a **minimum base** has least event count. A proper fibration is the configuration-level analogue of a Boldi–Vigna epimorphic graph fibration with local in-isomorphism [P: Def. 2.1 p. 6, Thm. 2.1 p. 6].

**D3 (relation to foldings and graph fibrations; prior art).**
- A **folding** (Baldan–Raffaetà Def. 15 p. 10) is a strong morphism \(f\) whose graph is a hereditary history-preserving bisimulation: every base transition \(f(C)\xrightarrow{x'}C'\) has *some* source transition \(C\xrightarrow{x}C_2\) with \(f(C_2)=C'\) (Lemma 17 p. 11). Existence, not uniqueness, of lifts.
- Every ACF is a folding with **unique transition lifts** (UEL gives existence, and base coverage handles \(C=\varnothing\)); the converse fails (foldings may have several lifts). So ACF is a strict strengthening of folding, not the same quotient notion.
- Boldi–Vigna graph fibrations have unique arc lifting at every node and a local in-isomorphism property (Def. 2.1, Thm. 2.1); their minimum base is unique: Thm. 4.1 p. 18 (existence of prime base), Cor. 4.1 p. 18, Thm. 4.2 p. 18 (prime bases with same universal total graphs are isomorphic), Thm. 4.3 pp. 18–19 (all minimal fibrations have the same codomain up to isomorphism, called the minimum base) [P]. They also warn that this uniqueness does **not** extend to (symmetric) coverings (pp. 18–20) [P]. Our §3 tests which hypotheses are responsible.

---

## 2. A connected nontrivial conflict covering twin

### 2.1 The four-event branching base \(B\)

Let \(B\) have events \(\{r,b,c,e\}\), label \(\lambda\) the role name, and configurations (as posets)
\[
\varnothing,\quad \{r\},\quad \{r<b\},\quad \{r<c\},\quad \{r<b<e\},\quad \{r<c<e\}.
\]
This is a rooted poset event structure (prefix-closed and coherent verified in `[C]`). Read: \(r\) is the unique least event; \(b,c\) are conflicting alternatives; \(e\) has **disjunctive causes** \(b\) or \(c\) (Winskel flow/disjunctive pattern; T2 §2.3 `[W3]`). It is not a prime event structure because \(e\) has two minimal causes in conflict. It is not conflict-free; it has no global order putting both \(b,c<e\).

### 2.2 The eight-event cover \(P\)

Let \(P\) have events \(\{r_i,b_i,c_i,e_i:i=0,1\}\) with labels \(\lambda(r_i)=r\), \(\lambda(b_i)=b\), \(\lambda(c_i)=c\), \(\lambda(e_i)=e\), and configurations (posets)
\[
\begin{aligned}
&\varnothing,\ \{r_i\}\ (i=0,1),\ \{r_i<b_i\},\ \{r_i<c_i\}\quad(i=0,1),\\
&\{r_0<b_0<e_0\},\quad \{r_1<b_1<e_1\},\quad \{r_1<c_1<e_0\},\quad \{r_0<c_0<e_1\}.
\end{aligned}
\]
Define \(p:P\to B\) by \(p(r_i)=r,\ p(b_i)=b,\ p(c_i)=c,\ p(e_i)=e\).

> **Theorem 1 (exact connected conflict covering twin) [D, C].** The map \(p:P\to B\) is a **proper configuration fibration**. Moreover:
> 1. \(P\) and \(B\) are finite rooted acyclic poset event structures, \(|P|=8>4=|B|\), with all fibres of size \(2\);
> 2. the co-occurrence graph of \(P\) is connected, so \(P\) is a connected 2-sheeted cover;
> 3. for every \(x\in P\), \(\mathrm{Hist}_P(x)\cong\mathrm{Hist}_B(p(x))\); every event of \(P\) has the same rooted-history profile as its image (singleton root, 2-chain below a branch event, 3-chain below a consequence event);
> 4. \(P\) has a sheet-swap automorphism \(\sigma\) exchanging \(i=0\leftrightarrow1\) on every event and preserving all configurations and labels; hence the two sheets are not distinguishable by any event-local history.
> *Proof.* Conditions 1–2 of D2 are immediate from the listed configurations; the four triple configurations map to the two base triples with the same local orders. Every base configuration is an image (coverage). For UEL, check the only nonempty extensions: from \(\{r_i\}\) by \(b\) or \(c\) the unique lift is \(b_i\) or \(c_i\); from \(\{r_0,b_0\}\) (resp. \(\{r_0,c_0\},\{r_1,b_1\},\{r_1,c_1\}\)) by \(e\) the unique lift is \(e_0\) (resp. \(e_1,e_1,e_0\)). No other base extension is a configuration. Local histories are: \(\mathrm{Hist}(r_0)=\mathrm{Hist}(r_1)=\{(\{r\},\varnothing)\}\cong \mathrm{Hist}_B(r)\); \(\mathrm{Hist}(b_0)=\mathrm{Hist}(b_1)=\mathrm{Hist}(c_0)=\mathrm{Hist}(c_1)=\{\{r<b\}\}\cong \mathrm{Hist}_B(b)\); \(\mathrm{Hist}(e_0)=\mathrm{Hist}(e_1)=\{\{r<b<e\}\}\) (one isomorphism class, realized via either branch) \(\cong \mathrm{Hist}_B(e)\). The co-occurrence graph has paths \(r_0-b_0-e_0-c_1-r_1\) and \(r_0-c_0-e_1-b_1-r_1\), so it is connected. \(\sigma\) is directly checked on the list. \(\square\)

*Qualification of T6 Theorem 8.* T6 proved rooted **posets** have no nontrivial causal order-fibration. Theorem 1 shows this is a fact about the **conflict-free order carrier**, not about rootedness in general: the rooted conflict fabric \(B\) has a connected proper configuration cover because the disjunctive consequence \(e\) lets lifts route across sheets (\(e_0\) sits above \(b_0\) and \(c_1\); \(e_1\) above \(b_1\) and \(c_0\)). This is the missing conflict analogue of T6's 4-crown/8-crown pair. It also refines T6 Prop. 12: naive disjoint duplication of \(B_{\mathrm{conf}}\) fails connectedness, but a reconvergent disjunctive event makes a connected \(2\)-cover possible.

---

## 3. Minimum base: weak non-uniqueness and proper restoration

### 3.1 Weak ACF has no unique minimum base

Let \(V\) be the 3-event V-poset: events \(\{u,v,w\}\), only relations \(u<v,\ u<w\), with configurations \(\varnothing,\{u\},\{u<v\},\{u<w\},\{u<v,w\}\). It is a rooted poset event structure (and conflict-free).

> **Theorem 2 (no minimum-base uniqueness for weak configuration fibrations) [C, D].** Let \(P\) be the 8-event cover of Theorem 1.
> 1. In the set-only weak ACF, \(P\) has two non-isomorphic **weak-prime** bases: \(B\) (4 events) and \(V\) (3 events). The map to \(V\) is
> \[
> p_V=(r_0,r_1,b_0,b_1,c_0,c_1,e_0,e_1)\mapsto(0,0,1,2,2,1,2,1),
> \]
> with fibres \(\{r_0,r_1\}\), \(\{b_0,c_1,e_1\}\), \(\{b_1,c_0,e_0\}\).
> 2. \(B\) and \(V\) are each weak-prime (their only weak base is themselves), so the Boldi–Vigna Thm. 4.3 uniqueness conclusion fails for weak ACF.
> 3. In the poset-event-structure carrier, \(p_V\) is **not** a configuration morphism: the source configurations \(\{r_0<b_0<e_0\}\) and \(\{r_1<b_1<e_1\}\) both map to the same target event set \(\{0,1,2\}\), but induce opposite local orders \(0<1<2\) and \(0<2<1\). Hence condition 2 of D2 excludes \(V\).
> 4. Under **proper** ACF on poset event structures, exhaustive partition search [C] gives:
>    - \(P\) has proper bases of sizes \(4,5,6,7,8\) with respectively \(1,2,3,3,1\) isomorphism classes; hence its unique minimum proper base has size \(4\) and is \(B\);
>    - \(B\) has only itself as a proper base (proper-prime; one class at size \(4\));
>    - \(V\) has only itself as a proper base (proper-prime; one class at size \(3\)).
> *Method.* Inline Python (`/tmp`, stdlib only) represented configurations as `(event set, local-order relation)`, enumerated all set partitions of the 8 source events (Bell \(B_8=4140\); \(B_4=15\); \(B_3=5\)), induced the target family and local orders, and tested D2 conditions 1–5. Set-only counts for \(P\) by size were \(\{3:1,4:3,5:4,6:5,7:3,8:1\}\); for \(B\) only \(\{4:1\}\); for \(V\) only \(\{3:1\}\). The sheet-swap automorphism and full prefix-closure/coherence checks were also run (`P`/`B` both coherent over all subsets) [C].

*Reading.* The natural conflict lifting notion (UEL) is too weak: it permits arbitrary identification of events across incompatible histories as long as single-event extensions lift uniquely. Local-history in-isomorphism and well-defined local order rule out the 3-event collapse in this example. However, no general proof of minimum-base uniqueness for proper ACF is given here: the quotient by equal local-history profiles need not be configuration-injective (the diamond \(x<z_1,z_2<y\) has equal profiles on \(z_1,z_2\) that co-occur in a configuration), so the graph-fibration proof does not transfer verbatim. **General minimum-base uniqueness is [OPEN].** The exact contribution is the separation: weak ACF false (Theorem 2), proper ACF true in the first nontrivial conflict twin.

### 3.2 Minimum base is not automatically an intrinsic schema

Even where a proper minimum base is unique, it is a **declared-class quotient**, not a schema forced by the fabric:
- it may be trivial (\(B\) and \(V\) are proper-prime; their minimum base is themselves);
- it is not recoverable by a single-event observer: by Theorem 1(3), every event of \(P\) has the same rooted-history profile as its image in \(B\), so an event-local record cannot distinguish the 8-event cover from its 4-event base, or distinguish the two sheets;
- it depends on the chosen morphism/lifting class: under weak ACF the minimum base of \(P\) is \(V\) (3 events), under proper ACF it is \(B\) (4 events). Declaring "the minimum base" without the class does not determine an answer.

---

## 4. Can schema or scale be intrinsic? (inherited obstruction plus conflict refinement)

**Inherited exact separation [W3: T6 Props. 1–4].** (i) Weak \(\operatorname{Aut}\)-invariant selection always exists via a canonical encoding of convex partitions, so it is conventional and cannot break symmetry. (ii) No nontrivial natural convex decomposition under induced order embeddings (4-chain into 5-chain witness). (iii) Scale is non-unique: height and interval cardinality disagree on the diamond \(D_k\); bounded subdivision of one event into a 2-chain or 2-antichain gives the same macro-presentation with different order-complex homotopy. (iv) Schema selection is not recoverable across view-equivalent fabrics (horizon pair; 4-crown/8-crown).

**Conflict refinements [D].**
1. **Conflict adds no intrinsic grain.** In \(B\), \(\operatorname{Aut}(B)\) permutes the conflicting branches \(b,c\) (as unlabelled structures; labels fixed, the branch events have different roles only if labels distinguish them). Any rule selecting "the continuation" or "the cause of \(e\)" can at best select the orbit \(\{b,c\}\); selecting one requires a supplied label, an anchor, or a symmetry-breaking prior. In \(P\), the sheet-swap automorphism \(\sigma\) is a further symmetry: no weak intrinsic rule can select a sheet.
2. **Branch-relative scale.** For the conflict-branch antichain W6 (root \(r\) plus mutually conflicting finite branches of lengths \(n\); T2 §2.3 `[W3]`), the maximum configuration cardinality is unbounded while every configuration is finite and no infinite configuration exists; "size", "height", and "number of events" scale differently across branches. A single order-invariant number therefore cannot serve as an intrinsic duration or epoch count on conflict fabrics.
3. **Minimum base is not a universal intrinsic schema** (§3.2): non-unique under weak ACF, class-dependent, possibly trivial, not event-locally recoverable.

**Verdict.** Schema and scale can be selected *intrinsically* only in the weak isomorphism-invariant sense (always available, conventional) or relative to a declared morphism/observer/budget class; no unique contentful schema, scale, or minimum-base quotient is forced by an acyclic branching/conflict fabric alone. The genuine fabric invariants remain order/history isomorphism, conflict order \(\rho\), forcing structure, and (where defined) the proper-fibration equivalence class — all reportable, none a complete object ontology.

---

## 5. Repair closure vs generativity: exact small conflict theorems

**Inherited [W3: T6 Props. 5–7; T1 Thm. 4].** Repair closure and generativity are logically independent: a static redundant design is repair-closed without generativity; an infinite fragile labelled tower has `CG`/`UA` without exact repair. Under exact restoration from a surviving deterministic record of at most \(2^r\) values, a progressive chain with \(n+1\) pairwise distinct stage types requires \(n+1\le 2^r\). Repair is interface-, damage- and schema-relative.

**New conflict-specific small results [D].**

> **Theorem 3 (branch repair: functional succeeds, exact branch identity fails) [D].** In \(B\), the two admissible histories \(H_b=\{r<b<e\}\) and \(H_c=\{r<c<e\}\) realize the same progressive schema type \(r\Rightarrow x\Rightarrow e\) (with \(x\) the conflicting branch role), and both reach the common consequence \(e\). The principal history of \(e\) is a 3-chain in both cases. Hence:
> 1. **functional repair** of the consequence role after deletion of the chosen branch event can succeed (both surviving histories realize the same declared type);
> 2. **exact restoration** of which branch occurred (with branch labels \(b,c\) distinguished) is impossible from any record that factors through the rooted history at \(e\): the two records are isomorphic 3-chains, so a deterministic decoder would have to output both \(b\) and \(c\) from the same record (T8 Prop. 3.3 `[W3]`).
> The failure is exact and label-relative: if \(b,c\) are unlabelled, "which branch" is not a fabric-distinguishable target.

> **Theorem 4 (covering redundancy is not exact repair) [D, C].** For the proper cover \(P\to B\) of Theorem 1, the sheet-swap automorphism \(\sigma\) preserves all labels and configurations, and every event-local history is \(\sigma\)-invariant. Therefore:
> 1. no deterministic repair decoder whose record factors through the rooted history of one event can determine the sheet; exact restoration of a declared sheet label after sheet-erasing damage is impossible;
> 2. the 2-sheeted covering provides functional redundancy for the base roles (both sheets realize the same base schema), but not exact restoration of an absolute sheet.
> This ties repair closure to the fibration: covering fibres are precisely the equivalence classes hidden from local records.

> **Theorem 5 (repair closure without generativity on a conflict fabric) [W3, D].** \(B\) is functionally repair-closed for the \(e\)-role against deletion of the branch event in a realized history (the other branch may substitute functionally), yet \(B\) is finite with bounded configuration size \(3\) and has no unbounded progressive chain. Conversely, the infinite conflict-branch antichain W6 (`CG`, no infinite configuration; T2 §2.3 `[W3]`) fails \(\Delta\)-repair closure when \(\Delta\) deletes the unique root \(r\): no nonempty configuration survives and no future realization of any branch type exists. Thus neither predicate implies the other on rooted branching fabrics.

**Consequence for sustained organization.** As in T6, keep the two axes separate: \((\text{generativity predicates}),(\Delta\text{-repair closure with record bound }r)\). Conflict branching gives *functional* redundancy across alternative histories but cannot create exact records that the local histories do not contain; repair closure still couples to generativity only through surviving record capacity and redundancy (T6 Prop. 6). The conflict cover \(P\) shows that a fibration can duplicate a fabric without making exact sheet identity locally repairable.

---

## 6. Answers to the four assigned questions

1. **Conflict-fabric fibration/lifting notion.** Define **anchored configuration fibration** (D2): strong morphism of poset event structures with configuration-injectivity, well-defined local order, base coverage, and **unique extension lifting from every nonempty configuration**; **proper** adds root/label-preserving local-history isomorphism. This is a strict unique-lift strengthening of Baldan–Raffaetà foldings (which lift existentially) and the conflict analogue of Boldi–Vigna graph fibrations.
2. **Lifting/minimum-base theorems.** Exact connected 2-fold conflict cover \(P\to B\) exists (Theorem 1), refuting any unrestricted rooted-rigidity claim beyond conflict-free posets [qualifies T6 Thm. 8]. Under weak ACF, minimum-base uniqueness fails: \(P\) has two non-isomorphic weak-prime bases \(B\) (4 events) and \(V\) (3 events) (Theorem 2). Requiring local-history isomorphism and local-order consistency excludes \(V\); exhaustive check gives unique minimum proper base \(B\) for \(P\). General uniqueness remains open.
3. **Intrinsic schema/scale.** Only weak Aut-invariant selection is always available and is conventional; natural selection fails, scale measures disagree, conflict adds branch-relative scale and symmetries, and the minimum-base quotient is class-dependent, possibly trivial, and not event-locally recoverable. No unique contentful intrinsic schema/scale is established. Any claim must declare the morphism/lifting class, observer architecture, or budget.
4. **Repair closure vs generativity.** Logically independent (Theorems 3–5; T6 Props. 5–7). Functional branch repair can succeed while exact branch/sheet restoration fails from locally indistinguishable histories; sheet redundancy does not yield exact repair; the exact-restoration record bound \(n+1\le 2^r\) survives conflict; W6 gives conflict generativity without root-deletion repair.

---

## 7. Open gaps and residual risks

- **General proper minimum-base theorem.** No proof that proper ACF unique-minimum-base holds for all finite acyclic conflict fabrics; the diamond shows the naive equal-local-history quotient is not a morphism, and no counterexample to uniqueness was searched beyond \(P,B,V\).
- **Configuration-injective vs behaviour-preserving.** Our ACF is stronger than hhp-folding (unique lifts). Whether a weaker "unique over each fibre choice" condition suffices for folding-like minimal quotients is open; Baldan–Raffaetà show minimal quotients are unique for poset event structures/prime event structures but not for asymmetric/flow ones [P: Prop. 23 p. 12; §4.2 p. 15–16, Fig. 6], so "minimum base" and "minimal folding quotient" must not be identified.
- **Infinite/locally finite conflict fabrics.** Theorems here are finite; whether a connected infinite proper cover of \(B\) can be prime/fibre-uniform and whether minimum proper bases exist in general are open.
- **Observer-relative base recovery.** Whether any nondegenerate observer architecture can recover the proper base (not just the local history) across all covers is untested; Theorem 1 shows single-event histories cannot.
- **Computational scope.** Exhaustive checks are over set partitions of the fixed finite structures \(P,B,V\), not a classification over all fabrics; code was inline `/tmp` and is not committed, so independent rerun requires the described enumeration (configuration families, induced local orders, D2 tests).
- **No novelty claim.** Graph fibration definitions/minimum-base theorems and event-structure folding/quotient results are prior art ([P] below); this note's contribution is their conflict/configuration adaptation and the exact \(B,P,V\) witnesses, subject to independent audit.

---

## 8. Primary-source evidence (fetched and read in this pass)

**[P1] P. Boldi and S. Vigna, "Fibrations of Graphs," *Discrete Mathematics* 243 (2002) 21–66; revised PDF dated 24 December 2026, 42 pp., fetched from `https://vigna.di.unimi.it/ftp/papers/FibrationsOfGraphs.pdf`.** Read: Def. 2.1 (graph fibration; unique arc lift at every node; fibres) p. 6; local in-isomorphism property and Thm. 2.1 p. 6; Prop. 2.2 (covering projection with connected base has constant fibre cardinality) p. 8; Prop. 4.1 (events in same fibre have isomorphic universal total graphs) p. 17; Thm. 4.1 (existence of prime base from universal-total-graph equivalence) p. 18; Cor. 4.1 p. 18; Thm. 4.2 (prime bases with same universal total graphs are isomorphic, unique node component) p. 18; Def. 4.2 and Thm. 4.3 (all minimal fibrations share codomain up to isomorphism; minimum base) pp. 18–19; Thm. 4.4 (minimum-base algorithm) p. 20; warning that minimum covering bases need not be isomorphic (pp. 18–20, Fig. 5). Pagination is the revised PDF; the published journal pagination may differ.

**[P2] P. Baldan and A. Raffaetà, "Minimisation of Event Structures," arXiv:1907.07042v1 (16 July 2019), 33 pp.; FSTTCS 2019, LIPIcs 150, 30:1–30:15, DOI 10.4230/LIPIcs.FSTTCS.2019.30; PDF fetched from `https://arxiv.org/pdf/1907.07042`.** Read: Def. 1 (family of posets, prefix order, coherence) p. 4; Def. 2 (poset event structure: coherent prefix-closed family of finite posets) p. 4; Def. 3 (history \(C[x]\)) p. 5; Def. 6–7 (prime event structure/configuration) p. 6; Def. 10–11 (flow event structures/configuration, disjunctive causes) pp. 8–9; Def. 13 (strong morphism: injective on each configuration and \(f(C)\in\mathrm{Conf}(E')\)) p. 10; Def. 15 (folding = morphism whose graph is a hhp-bisimulation) p. 10; Lemma 17 (lifting criterion) p. 11; Prop. 21 (join of foldings) p. 11; Prop. 23 (complete lattice of folding equivalences; unique minimal quotient for poset event structures) p. 12; Prop. 32 (characterisation of pes foldings) p. 14; §4.2 and Fig. 6 (asymmetric/flow event structures do not admit a unique minimal quotient; two minimal foldings without a join) pp. 15–16. Note: abstract at `https://arxiv.org/abs/1907.07042` also checked; DOI landing page gives LIPIcs metadata.

**Inherited, not re-fetched this pass:** van Glabbeek–Plotkin configuration structures and T2 DEF-B1/B2 (via Wave-3 T2 `[W3]`); T6's 4-crown/8-crown and rooted-poset rigidity (via Wave-3 T6 `[W3]`); T1/T8 repair record bound and view-indistinguishability (via Wave-3 T2/T6 and Wave-2 T8 `[W3]/[W2]`). No claim of novelty for graph fibrations, event-structure morphisms/foldings, or configuration structures.

---

## 9. Reproducibility note

All exact computations were run inline with Python 3 standard library in `/tmp` (`w4t7.py`, `w4t7b.py`), not committed. They:
1. constructed the listed configuration families as sets and as `(event set, local-order pairs)`, checked prefix-closure and coherence for `B` and `P` over all subsets;
2. verified `P→B` and `P→V` under the set-only weak ACF and under the poset proper ACF tests (local injectivity; induced target family and local-order consistency; base coverage; UEL over all nonempty source configurations; local-history isomorphism via canonical marked-poset encoding);
3. enumerated all set partitions of `P` (Bell 8 = 4140), `B` (15) and `V` (5), reporting base isomorphism-class counts by size as in Theorem 2;
4. checked the sheet-swap automorphism of `P` on all configurations. No numerical result beyond these finite counts is claimed.
