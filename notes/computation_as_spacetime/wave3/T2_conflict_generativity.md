# T2 — Generativity without a Single Actual History: Branching, Conflict, Contextuality and Indefinite Process Order

*Wave-3 Theory lane T2. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md`, and Wave-2 `T1_generativity_predicate.md`, `T3_conflict_obstruction.md`, `T4_quantum_indefinite_boundary.md`, `T8_objects_identity_replacement.md`, `SYNTHESIS_WAVE2.md` in full. Strict 20-minute timebox. Only this file created; no other edit; no commit.*

**Evidence tags.** **[P]** primary text fetched and read in this pass (PDF extracted, cited pages verified); **[W2]** primary-source result recorded in a Wave-2 note read in this pass, not independently re-fetched here; **[D]** definition, derivation, proof or counterexample of this note; **[OPEN]** unresolved.

---

## 0. Orientation record (per `DIRECTION.md` / `AGENTS.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for *sustained generative* computation, and which constraints survive when a fabric has no single actual history? Wave-2 `T1` defined constructional generativity (`CG`/`UA`) inside the classical-definite sector by quantifying over **configurations** (one possible history) of a stable labelled event structure. `T4` left open: what replaces the configuration quantifier when there is no global order or no global Boolean section? T2 answers that question for three distinct regimes: branching/conflict, contextuality, and indefinite process order.
2. **Alternative explanations and competing formulations.** (i) One actual global history or poset (T1 specialization); (ii) a *possibility fabric* of many conflicting finite histories with no selected actual one, where quantifiers range over configurations, directed branches/ideals, or maximal histories; (iii) a *contextual presheaf* of local outcome sections with no global Boolean section, where quantifiers range over matching families/global sections; (iv) an *operator-valued process* with no definite causal order or definite-order decomposition, where the only global object is the process and operational types are functionals on local instruments; (v) probabilistic ensembles over histories. These are not nested; the note keeps them distinct.
3. **What counts as advance / boundary / failure.** Advance: exact replacements for the configuration quantifier in each regime, with a uniform "fibration/section" schema and explicit finite witnesses. Boundary: impossibility theorems naming exactly when branch-limit or context-local generativity collapses to single-history generativity or cannot glue globally. Failure: defining generativity by a scalar, by unbounded local activity, or by an unglued family of local witnesses; conflating *possibility configurations* with *global value sections*; treating causal nonseparability as a history ensemble.
4. **Avoiding proxy progress.** No theorem count, counterexample count or certificate count is treated as progress. The load-bearing content is: the four quantifier replacements, Theorems 1–3 with explicit hypotheses, and the exact finite witnesses (ternary conflict, winskel disjunctive cause, Rensink family, parity triangle, finite-prefix branch, OCB process).
5. **Unresolved / redirection.** A canonical intrinsic choice among branches/sections is not supplied; process-relative generativity remains factorization-relative; no physical or quantum-gravity lift is claimed. These are recorded in §7.

---

## 1. The problem: what fails when the quantifier `∃ configuration x` is removed?

In `T1`, the predicates are:

- `CG`: for every \(n\) there is a configuration \(x_n\) containing a progressive strict constructional chain \(A_0\sqsubset\cdots\sqsubset A_n\) with \(A_i\Rightarrow_{x_n}A_{i+1}\) and pairwise distinct operational types.
- `UA`: there is a **single** configuration \(x\) containing an infinite such chain.
- Operational type \(\tau(M)\): behavior under all admissible interventions/contexts, quantifying over ambient configurations.

When no single actual history exists, there are four different failures, which must not be conflated:

| Failure | Where the quantifier breaks | What is still available |
|---|---|---|
| **No selected actual history, but a configuration family exists** (branching/conflict) | `UA` (one configuration) and any talk of "the" causal past | rooted configuration structure \((E,\mathcal C)\); configuration-local causal order; directed branches/ideals |
| **Pairwise local histories do not glue** (ternary/higher-order conflict; Rensink) | finite-completeness / directedness of a compatible family | configurations individually; exact arity of the obstruction is 3 |
| **No global Boolean value section** (parity/contextuality) | global outcome section \(h\in\Gamma(E)\); any global "actual value" history | local sections on contexts; matching families; sheaf descent; obstruction cohomology/CSP |
| **No definite causal order** (indefinite process) | definite-order configurations/histories at all; any mixture of them for nonseparable \(W\) | operator-valued process \(W\); operational statistics on local instruments; lab-factorization-relative flags |

The central replacement is the same in all four regimes:

> **[DEF-A (fibration/section schema, derived).]** A **history fibration** is a functor \(\pi:\mathcal H\to\mathcal K\) whose base \(\mathcal K\) is a declared index category (a singleton for one actual history; the configuration domain for branching; a context cover poset for contextuality; a declared lab-flag class for process order) and whose fiber \(\mathcal H_k\) is the set of local histories/operational data at \(k\). A **global section** is a section \(s:\mathcal K\to\mathcal H\) of \(\pi\) (a matching family), not a single fiber element. Generativity is then defined on **towers** of such sections: for every \(n\), a section whose fibers carry a progressive chain of length \(n\), with restriction-compatible embeddings. Configuration quantification is the special case \(|\mathcal K|=1\).

We now instantiate this in the three non-definite regimes, with exact definitions, finite witnesses and boundary theorems.

---

## 2. Regime B — Branching and conflict fabrics (possibility fabric, no selected actual history)

### 2.1 Carrier and configuration-relative construction

**[DEF-B1 (configuration structure).]** A **rooted configuration structure** is a set system \(\mathcal C=(E,\mathcal C)\) with \(\varnothing\in\mathcal C\subseteq\mathcal P(E)\) (van Glabbeek–Plotkin 2009, Def. 1.1 p. 2; rooted Def. 1.15 p. 6 **[P]**). We do **not** assume \(\mathcal C\) is hereditary unless stated: left-closed configuration families of event structures are down-closed in causal order but not closed under arbitrary subsets (a singleton `{e}` of a causally enabled event need not be a configuration). A **configuration** is one possible history; *all* events, including conflicting alternatives, remain in \(E\). A **maximal history** is a maximal element of \((\mathcal C,\subseteq)\) (when it exists). No actual history is selected.

For \(x\in\mathcal C\), define the **configuration-local causal order** \(e<_{x}f\) iff every enabling of \(f\) within \(x\) uses events causally prior to \(e\) (for pure event structures, the transitive closure of enabling restricted to \(x\); c.f. `T3` §1–2 and `L8` forcing quotient **[W2]**). Define \(e\le_x f\) accordingly; \(e,f\) may be incomparable in one configuration and ordered in another (Winskel disjunctive cause below).

**[DEF-B2 (configuration-relative module, type, essential construction).]** A **module realization in \(x\)** is \(M=(R,\partial R,\mathrm{In},\mathrm{Out},x)\) with \(R\subseteq x\) finite, boundary/ports in \(\partial R\subseteq R\). Its **operational type** is the *fiberwise* family
\[
\tau_x(M)=\{\,\mathrm{Beh}_y(R)\ :\ y\in\mathcal C,\ R\subseteq y\,\},
\]
the behavior relation on ports over all configurations \(y\) containing the same support \(R\), under the declared intervention class. (If a global actual history were selected, this family would degenerate to one member; in general it does not.) For \(A,B\), write \(A\Rightarrow_x B\) if in \(x\): (i) constitutive events of \(B\) are in the configuration-local causal future of \(A\)'s locus, with \(B\)'s organization absent strictly upstream; (ii) intervention on \(A\) (within \(x\)'s contextual alternatives) changes/eliminates \(\tau_x(B)\); (iii) the relation holds in every admissible extension of the enabling set within the branch through \(x\). Strict extension \(A\sqsubset_x B\) is Def-4 of `T1` relativized to \(x\). A chain is **progressive** if all operational types along it are pairwise distinct.

**[DEF-B3 (disjunctive construction).]** If event/module \(B\) has minimal enabling sets \(E_1,\dots,E_k\) (Winskel's disjunctive causation), write \(\bigvee_i E_i \Rightarrow_x B\) when each \(E_i\) yields an essential construction witness \(E_i\Rightarrow_x B\) in the configurations \(x\) where \(E_i\cup B\subseteq x\) and no single \(E_i\) is present in every such \(x\). A disjunctive construction is a cover of branch-local construction witnesses; it is not a global partial order on events.

### 2.2 Generativity predicates for branching fabrics

All predicates are properties of the complete configuration structure, not of a selected history.

1. **`CG` (capacity, T1).** For every \(n\), some configuration \(x_n\) contains a progressive \(n\)-chain.
2. **`CBG` (coherent-branch / limit generativity; replaces `UA` without a single actual history).** There is a nonempty **directed lower ideal** \(I\subseteq\mathcal C\) (downward closed; every \(x,y\in I\) have \(z\in I\) with \(x\cup y\subseteq z\)) and a *coherent* progressive sequence of module embeddings such that for every \(n\), some \(x_n\in I\) realizes \(A_0\sqsubset\cdots\sqsubset A_n\), with the embeddings of each \(A_i\) agreeing on overlaps across the \(x_n\). \(I\) is **principal** if it has a greatest element \(x\) (then \(I=\downarrow x\)).
3. **`CG_∀max` (robust / inevitable generativity).** For every maximal history \(x\) (resp. maximal directed ideal) and every \(n\), \(x\) contains a progressive \(n\)-chain. Vacuously true if there are no maximal histories; its non-vacuous use requires existence of maximal histories.
4. **`CG_∃max`.** For every \(n\), some maximal history contains a progressive \(n\)-chain.
5. **`UA`.** There is a single configuration \(x\in\mathcal C\) containing an infinite progressive chain (T1).

Immediate implications: `UA` \(\Rightarrow\) `CBG` (take the principal ideal \(\downarrow x\)); `CBG` \(\Rightarrow\) `CG`; `CG_∃max` \(\Rightarrow\) `CG`; `CG_∀max` \(\Rightarrow\) `CG_∃max` when maximal histories exist. The converses fail exactly on the witnesses below or under the extra closure hypothesis of Theorem 1.

### 2.3 Boundary theorem for branching: directed-union closure collapses branch-limit generativity

Recall van Glabbeek–Plotkin's closure properties **[P]**: \(\mathcal C\) is **closed under bounded unions** \((\bigcup)\) if \(A\subseteq\mathcal C\land\mathrm{Cn}(\bigcup A)\Rightarrow\bigcup A\in\mathcal C\) (Def. 5.2.1 p. 26); **closed under directed unions** \((\bigcup^{\uparrow})\) if for every nonempty \(A\subseteq\mathcal C\) with \(\forall x,y\in A\,\exists z\in A:x\cup y\subseteq z\), one has \(\bigcup A\in\mathcal C\) (Def. 5.3.4′ p. 27). Here \(\mathrm{Cn}(X)\iff\exists z\in\mathcal C: X\subseteq z\) (Def. 5.1 p. 26).

> **Theorem 1 (branch-collapse theorem; derived).** Let \(\mathcal C=(E,\mathcal C)\) be a rooted configuration structure, with configuration-relative operational types as in Def-B2.
> 1. If \(\mathcal C\) is closed under directed unions, then for every directed ideal \(I\subseteq\mathcal C\), \(\bigcup I\in\mathcal C\) and \(I\subseteq\downarrow(\bigcup I)\); moreover \(\mathrm{Cn}(\bigcup I)\) always holds for directed \(I\).
> 2. Consequently `CBG` \(\Rightarrow\) `UA`: any coherent-branch progressive chain is contained in the single configuration \(x=\bigcup I\).
> 3. If \(\mathcal C\) is in addition **finitary** (all configurations finite), then no infinite directed ideal exists and `CBG` is false for every infinite progressive sequence; hence `CG` and `CBG` separate only through either non-directed families or failure of directed-union closure.
> 4. Conversely, if \(\mathcal C\) is not closed under directed unions, `CBG` without `UA` is possible: the finite-prefix chain \(\mathcal C_0=\{\varnothing,\{0\},\{0,1\},\{0,1,2\},\dots\}\) on \(E=\mathbb N\) has directed ideal \(I=\mathcal C_0\) with \(\bigcup I=\mathbb N\notin\mathcal C_0\), while a progressive tower is realized in every finite prefix. (When \(\mathcal C_0\) is represented as a pure event structure via vGP Thm 2 p. 4 **[P]**, the events are sequentially enabled; \(\mathcal C_0\) fails \(\bigcup^{\uparrow}\), i.e. reaches beyond its finitary/closure class.)
> 5. **Sharpness of directedness: ternary conflict and Rensink.** In the ternary-conflict family \(\mathcal C_{\mathrm{tern}}=\mathcal P(\{d,e,f\})\setminus\{\{d,e,f\}\}\) (vGP Example 1 p. 3 **[P]**), each pair of events is jointly configurable, but the three pair-configurations \(\{d,e\},\{d,f\},\{e,f\}\) have **no common upper bound** in \(\mathcal C_{\mathrm{tern}}\), so they do not form a directed ideal; replacing "directed branch" by "pairwise-compatible family of local witnesses" is unsound. Rensink's family \(\mathcal C_R=\{\varnothing,\{a\},\{b\},\{a,b\},\{a,c\},\{b,c\}\}\) (vGP Example 19 p. 36 **[P]**) is rooted, finitary, coincidence-free, closed under bounded intersections and coherent, but not \(\bigcup_2\)-closed (the identity-map closure fails on the three maximal 2-configurations); there is no global \(\bigcup_2\) history although every event occurs in a maximal history. The minimal obstruction arity at both levels is **3**.

**Proof.** (1) Let \(I\) be directed. Any finite \(F\subseteq\bigcup I\) meets finitely many elements of \(I\); directedness gives a single \(x\in I\) containing \(F\), so \(\mathrm{Cn}(\bigcup I)\). Directed-union closure gives \(\bigcup I\in\mathcal C\). Since \(I\) is downward closed, every \(x\in I\) satisfies \(x\subseteq\bigcup I\in I\), so \(\bigcup I\) is greatest. (2) All supports of the coherent chain lie in \(\bigcup I\); since \(\bigcup I\in\mathcal C\), T1's `UA` holds. (3) If all configurations are finite and \(\bigcup I\in\mathcal C\), then \(\bigcup I\) is finite; a directed ideal with no greatest element would have infinite union, contradiction; any infinite progressive chain (finitely supported modules) needs infinitely many events. (4) \(\mathcal C_0\) is rooted and directed (finite initial segments are linearly ordered); \(\bigcup\mathcal C_0=\mathbb N\notin\mathcal C_0\); the tower modules \(A_n=[0,n]\) give progressive chain witnesses in each prefix, so the ideal \(I=\mathcal C_0\) satisfies `CBG` while no single configuration contains an infinite chain. (5) Direct enumeration: \(\{d,e\}\cup\{d,f\}=\{d,e,f\}\notin\mathcal C_{\mathrm{tern}}\); every pair of events occurs in a configuration; for Rensink, all pairs of events occur, every union of two distinct maximal configurations is \(\{a,b,c\}\notin\mathcal C_R\), while \(\mathrm{Cn}_2(\{a,b,c\})\) holds; vGP Cor. 16 p. 36 **[P]** states such a family cannot arise from a Winskel-1989 event structure. \(\square\)

**Disjunctive causation boundary.** Winskel's stable disjunctive cause \(E=\{0,1,2\}\), \(\mathcal C=\{\varnothing,\{0\},\{1\},\{0,1\},\{0,2\},\{1,2\}\}\) with minimal enablings \(\{0\}\vdash 2\) and \(\{1\}\vdash 2\) (Winskel 1987 Example 1.2.2 pp. 331–332, Example 1.2.7 p. 333 **[W2]**) has \(\beta(2)=2\): the least configuration containing \(2\) is \(\{0,2\}\) in one history and \(\{1,2\}\) in the other **[D; recomputed §8]**. Configuration-local order has \(0<_{x}2\) in \(x=\{0,2\}\) and \(1<_{y}2\) in \(y=\{1,2\}\), but \(\{0,1,2\}\notin\mathcal C\); no prime event structure on the same three events with a single global causal past represents both histories, and no global partial order on events restricts to both configuration-local orders while keeping the configurations down-closed. **Consequence for T2:** `A`/`B` modules that use the same event token \(2\) are not globally typed; the correct object is the pair \((\text{complete prime }[e]_x,\ x\text{-local module})\), i.e. event \(2\) splits into two prime pasts. `CG` may be witnessed in either branch; `CBG` requires a directed branch; `CG_∀max` requires the property in both; no global "the past of 2" exists. Definition Def-B2's fiberwise \(\tau\) is the exact replacement for the single-history \(\tau\) here.

**Conflict-branch separation.** In the conflict-branch antichain W6 of `T1` (root \(r\) plus mutually conflicting finite branches \(a_{n,1}<\cdots<a_{n,n}\)), `CG` holds (arbitrary finite heights across configurations) while `CBG` fails (every ideal is inside one finite branch) and `UA` fails (all configurations finite); this is the exact branching analogue of `CG` \(\not\Rightarrow\) `UA`. It is not a failure of our definitions: it shows that *existential capacity across conflicting histories* and *coherent branch accumulation* are different predicates, and Wave-3 should report both rather than a single "unbounded generativity" verdict.

**What T2 adds to T1 here.** Replace `UA` by the pair (`CBG`, `CG_∀max`) when there is no selected actual history; replace `x`-relative type by the fiberwise family \(\tau_x\); replace single-enabling construction by disjunctive construction \(\bigvee_iE_i\Rightarrow_x B\); and require directedness (not pairwise event compatibility) for any branch-limit claim. None of these requires a selected actual history, and Theorem 1 says they collapse to T1 exactly in directed-union-closed fabrics.

---

## 3. Regime C — Parity/contextuality: no global Boolean section

### 3.1 Local sections, sheaf, and the two levels

Fix a finite set of measurements \(X\), outcome set \(O\), and a **measurement cover** \(\mathcal M\) (antichain of maximal compatible contexts covering \(X\)). The **event sheaf** \(E(U)=O^U\) with restriction maps is a sheaf (Abramsky–Brandenburger 2011 §2.2 p. 5 **[P]**). A **global section** is a function \(h:X\to O\), \(h\in E(X)\); it is a deterministic hidden variable assigning a context-independent outcome to every measurement. An empirical model is a compatible family of local distributions \(e_C\in D_R E(C)\); contextuality/non-locality is exactly the obstruction to the existence of a global section (Abramsky–Brandenburger abstract p. 1; §3 p. 9; Theorem 8.1 pp. 23–24 **[P abstract/§3; Thm 8.1 via W2 T4]**). **Strong contextuality** is non-existence of global sections in the support (abstract p. 1 **[P]**).

Two levels must be kept apart (cf. `T3` §4; `SYNTHESIS_WAVE2` §2.6):

- **Value level \(E(X)\):** a global outcome section \(h\). \(\Gamma(E)\) may be empty.
- **Possibility/support level \(\mathcal C_{\mathrm{ev}}\):** configurations of locally admissible outcome events (partial assignments contained in some allowed local context section). This rooted configuration family can be perfectly nonempty and even binary-conflict/prime while \(\Gamma(E)=\varnothing\) (parity triangle: six maximal 2-variable configurations, no 3-variable configuration).

Thus "conflict" and "contextuality" are different obstructions: the former is non-closure/choice within one possibility family; the latter is failure of a global section over a cyclic cover. `T1`'s `CG` applied to \(\mathcal C_{\mathrm{ev}}\) is a support-level predicate and may hold while no global value section exists. A global actual-value generativity must be defined at the section level.

### 3.2 Contextual generativity definitions

Let \(\mathcal T_n(U)\) be the set of pairs \((s,\gamma)\) where \(s\in E(U)\) is a local outcome section over context \(U\) and \(\gamma\) is a progressive \((n+1)\)-stage construction chain supported in the local scenario over \(U\); restriction maps send \((s,\gamma)\mapsto(s|_V,\gamma|_V)\) for \(V\subseteq U\). Define:

1. **Context-local generativity \(\mathrm{CG}_{\mathrm{loc}}\):** for every context \(U\in\mathcal M\) and every \(n\), \(\mathcal T_n(U)\neq\varnothing\).
2. **Global (descent) generativity \(\mathrm{CG}_{\Gamma}\):** for every \(n\), the presheaf \(\mathcal T_n\) has a global section, i.e. \(\Gamma(\mathcal T_n)\neq\varnothing\): a matching family of local outcome sections and progressive construction chains agreeing on all overlaps.
3. **Actual-section generativity relative to a global section \(h\in\Gamma(E)\):** the chain is realized along \(h\)'s local restrictions \(h|_U\); this is \(\mathrm{CG}_{\Gamma}\) with the underlying section fixed to \(h\). If \(\Gamma(E)\) has several sections, the natural predicates are **existential** (\(\exists h\in\Gamma(E)\)) and **universal** (\(\forall h\in\Gamma(E)\)); neither is canonical without a selection principle, and they can differ (sections can support different local chain heights).
4. **Local-to-global obstruction predicate:** \(\mathrm{Obs}_n=\varnothing\) iff \(\Gamma(\mathcal T_n)\neq\varnothing\); the **generativity obstruction profile** is the sequence of nonemptiness sets of \(\Gamma(\mathcal T_n)\). By the sheaf axiom, a matching family over a cover glues uniquely to a global section, so \(\Gamma(\mathcal T_n)\) is equivalent to a compatible choice over all contexts.

**[DEF-C (what replaces \(\exists\) configuration \(x\)).]** In a contextual fabric the quantifier \(\exists x\) is replaced by **\(\exists\) a global section of the construction-type presheaf over the declared cover**; the operational type of a module is not a single behavior but a compatible family of local behavior relations (a section of the behavior presheaf over contexts containing it). When \(\Gamma(E)=\varnothing\), **no absolute global generativity predicate exists**; only context-local (\(\mathrm{CG}_{\mathrm{loc}}\)), subcover-relative, or obstruction-profile statements are well-defined. This is not a definitional dodge: Theorem 2 proves that local generativity cannot be promoted to global generativity when the section space is empty.

### 3.3 Boundary theorem: no global section blocks every global generative tower

> **Theorem 2 (no-global-section descent boundary; derived, with [P] inputs).** Let \(\mathcal M\) be a finite measurement cover, \(E\) the event sheaf, and suppose \(\Gamma(E)=\varnothing\) (no global outcome section; parity triangle is an instance). Let \(\mathcal T_n\) be any construction-type presheaf with a natural forgetful map \(\pi_n:\mathcal T_n\to E\) (each local construction witness includes its local outcome section; restriction-compatible). Then:
> 1. \(\Gamma(\mathcal T_n)=\varnothing\) for every \(n\): no global section of any construction tower exists, regardless of how large local chain heights are. In particular no actual-section generativity exists.
> 2. Context-local generativity is not sufficient: there is a parametric finite family (parity triangle \(\times\) a length-\(n\) tower) in which \(\mathrm{CG}_{\mathrm{loc}}\) holds at every context for arbitrary \(n\), every proper 2-context subcover has matching families, yet \(\Gamma(E)=\varnothing\) and \(\Gamma(\mathcal T_n)=\varnothing\) for all \(n\).
> 3. The exact obstruction is the nonemptiness of the global-section set / satisfiability of the associated Boolean CSP, not a cohomology class: nonzero Čech \(H^1\) is a sound but incomplete certificate (Hardy model false positive; `T3` §4, `T4` §3 **[W2]**; Abramsky–Mansfield–Barbosa 2012 Props. 3.2, 4.1, §§5, 8 **[W2]**).
> 4. Minimal cover arity for the failure is **3** (a cycle of three contexts): every cover whose intersection graph is acyclic (join tree) has the pairwise-consistency-to-global-section property (Beeri–Fagin–Maier–Yannakakis 1983 Thm. 3.4, as recorded in `T3`/`L4` **[W2]**); parity triangle is the minimal cyclic cover.

**Proof.** (1) If \(s\in\Gamma(\mathcal T_n)\), then \(\pi_n\circ s\in\Gamma(E)\), contradicting \(\Gamma(E)=\varnothing\). (2) Take the parity-triangle cover \(\mathcal M=\{AB,BC,AC\}\) with local supports \(S_{AB}=\{(0,0),(1,1)\}\), \(S_{BC}=\{(0,1),(1,0)\}\), \(S_{AC}=\{(0,0),(1,1)\}\). The constraints \(a=b\), \(b\ne c\), \(a=c\) give \(0=1\) mod 2; \(\Gamma(E)=\varnothing\). Every variable has full support \(\{0,1\}\) locally, and each 2-context subcover has exactly 2 matching families (validated §8). Fiber with a shared deterministic tower of length \(n\) whose local chain variables are defined in every context: the tower coordinates have local sections of arbitrarily large height, so \(\mathcal T_m(U)\ne\varnothing\) for every \(U,m\le n\), while any global section would project to a parity-triangle global section, which does not exist; hence \(\Gamma(\mathcal T_m)=\varnothing\) for all \(m\ge1\). (3)–(4) are the cited primary/W2 results; the cohomology incompleteness means no cohomological vanishing argument can replace \(\Gamma(E)\neq\varnothing\). \(\square\)

**Finite counterexample ledger for Regime C.**

| Witness | Local data | Global obstruction | What it refutes |
|---|---|---|---|
| **Parity triangle** on \(A,B,C\) (contexts \(AB,BC,AC\)) | each context has 2 supported pairs; each variable takes both values; every 2-context subcover has 2 matchings | 0 global sections; mod-2 equations \(a=b,b\ne c,a=c\) inconsistent | local consistency/pairwise overlap ⇒ global section; "every local context has a generative section" ⇒ global generativity |
| **Parity triangle \(\times\) \(n\)-tower** | local chain height \(n\) in every context | 0 global sections for every \(n\) | context-local unbounded generativity ⇒ global generativity; resource growth does not cure descent failure |
| **Hardy model** (`T3` #6; `T4` **[W2]**) | support-level global sections exist | nonzero Čech class vanishes for some local section | \(H^1\) as an exact/complete generativity obstruction |
| **Rensink** (Regime B) | three maximal 2-configs, every event occurs | no global configuration of all three | pairwise compatibility of maximal local histories ⇒ a single history |

**Support-level possibility vs value-level generativity (exact).** For parity triangle, \(\mathcal C_{\mathrm{ev}}\) on outcome events has six maximal 2-variable configurations and no 3-variable configuration; it is a rooted, finitary, coincidence-free configuration structure that (by vGP Cor. 16 p. 36 **[P]**) cannot arise from a Winskel-1989 event structure. A definition using only \(\mathcal C_{\mathrm{ev}}\) quantifiers (`CG` on possibility configurations) can report unbounded local heights from the tensor tower while the value-level global section set is empty. Therefore Wave-3 must explicitly state whether a generativity claim is **possibility-level** (support) or **value-level** (section); they are separated by parity triangle at arity 3.

---

## 4. Regime I — Indefinite process order: no definite-order history exists

### 4.1 Operational process carrier

A finite \(N\)-party **process matrix** \(W^{A^1_IA^1_O\cdots A^N_IA^N_O}\) is Hermitian, \(W\ge0\), and satisfies \(\operatorname{Tr}[W(M^{A^1_IA^1_O}\otimes\cdots\otimes M^{A^N_IA^N_O})]=1\) for all local CPTP maps \(M\) (Oreshkov–Costa–Brukner 2012 Eqs. (4)–(5), p. 4 **[P]**); outcomes are given by Eq. (3) p. 4 **[P]**:
\[
P(M^{A^1_i},\dots,M^{A^N_j})=\operatorname{Tr}[W(M^{A^1_i}\otimes\cdots\otimes M^{A^N_j})].
\]
A bipartite process is **causally separable** iff \(W=qW^{B\npreceq A}+(1-q)W^{A\npreceq B}\), \(0\le q\le1\) (Eq. (6), p. 4 **[P]**); this is the most general process realizable in closed labs embedded in a definite causal structure. The OCB process
\[
W^{A_1A_2B_1B_2}=\tfrac14\Big[\mathbb 1_{A_1A_2B_1B_2}+\tfrac1{\sqrt2}\big(\sigma^{A_2}_z\sigma^{B_1}_z+\sigma^{A_1}_z\sigma^{B_1}_x\sigma^{B_2}_z\big)\Big]
\]
(Eq. (7), p. 5 **[P]**) is valid, violates the causal inequality with \(p_{\rm succ}=(2+\sqrt2)/4>3/4\) (Eq. (8), p. 5 **[P]**), and is causally nonseparable. **Classical limit:** operations diagonal in a fixed pointer basis yield diagonal process matrices, and every diagonal process is causally separable (p. 5 and Appendix §F p. 11 **[P]**; "all correlations are causally ordered in the classical limit").

**[DEF-I1 (operational presentation and process-relative generativity).]** Fix a finite lab set \(L\), local instrument sets \(\mathcal I_i\) (\(i\in L\)), and a process \(W\) on \(L\). Its **operational type** is the functional \(p_W:\prod_i\mathcal I_i\to[0,1]\), \(p_W(\{M_i\})=\operatorname{Tr}[W(\bigotimes_i M_i)]\); two process presentations are type-equivalent iff they agree on all allowed local instruments (process-matrix gauge equivalence). A **declared restriction class** \(\mathcal R\) is a class of partial maps \(r:L'\to L\) (e.g. in the causally ordered quantum-comb sector: discard outputs and trace out labs in a definite order; in the general process-matrix sector a restriction may not exist or may be defined only relative to a declared instrument/conditioning). A **process flag of length \(n\)** is a sequence \((L_1\subset\cdots\subset L_n;\,W_1,\dots,W_n)\) with \(W_k\) a \(\mathcal R\)-restriction of \(W_{k+1}\) (or \(W_{k+1}\) a \(\mathcal R\)-extension of \(W_k\)) and pairwise inequivalent operational types under all allowed local instruments. Define
\[
\mathrm{CG}_{\mathrm{proc}}^{\mathcal R}:\quad\forall n\ \exists\text{ a process flag of length }n .
\]
This predicate is **factorization- and restriction-indexed**: changing the lab partition or the class \(\mathcal R\) can change it (cf. `T4` H4; `SYNTHESIS_WAVE2` §1.6). It does not require a global definite order at any stage. For a single process \(W\) with fixed finite lab set and no declared nested restrictions, only a one-stage type exists; "generativity" is then a property of a *family/flag of processes*, not of one process alone.

**[DEF-I2 (ensemble predicates on the definite-order sector).]** If \(W\) is causally separable, \(W=qW^{B\prec A}+(1-q)W^{A\prec B}\), one may represent it by a probability measure \(\mu\) on definite-order histories/processes. Define:
- \(\mathrm{CG}_{\mathrm{supp}}(\mu)\): for all \(n\), \(\mu(\{h:\ h\text{ realizes a progressive }n\text{-chain}\})>0\).
- \(\mathrm{CG}_{\mathrm{a.s.}}(\mu)\): for all \(n\), \(\mu(\{h:\ h\text{ realizes a progressive }n\text{-chain}\})=1\).
- \(\mathrm{CG}_{\mathrm{exp}}(\mu)\): expected accessible chain height \(=\infty\).

These separate exactly: a finite mixture \(\mu=0.9\,\delta_{h_0}+0.1\,\delta_{h_{100}}\) with \(h_0\) sterile and \(h_{100}\) containing a 100-stage progressive chain satisfies \(\mathrm{CG}_{\mathrm{supp}}\) for \(n\le100\) and fails \(\mathrm{CG}_{\mathrm{a.s.}}\) for every \(n\ge1\). Support-generativity is an existential capacity over histories; almost-sure generativity is a property of the realized history ensemble. Neither is intrinsic to the complete fabric without the measure, and the measure itself is an additional supplied object (cf. `DIRECTION.md` on justifying a distribution over possible worlds).

### 4.2 Boundary theorem: no history-distribution representation for causally nonseparable processes

> **Theorem 3 (no-history-section boundary; derived from [P] OCB).** Let \(W\) be a causally nonseparable finite process matrix (e.g. the OCB process Eq. (7), p. 5). Then:
> 1. There is no probability distribution \(\mu\) over **deterministic definite-order classical histories** (diagonal process matrices associated with definite causal orders) whose operational statistics equal \(p_W\).
> 2. More generally, there is no probability distribution over **definite-order quantum processes** (causally ordered combs) whose mixture is \(W\).
> 3. Consequently any generativity predicate whose witnesses are configurations, directed branches, distributions over definite-order histories, or convex mixtures of definite-order processes has **empty witness set on \(W\)**: `CG`, `CBG`, `CG_Γ` and `CG_supp`/`CG_a.s.` over definite-order histories all fail / are undefined there. The operator-valued process \(W\) is the only global object; the replacement for `∃ configuration x` is a declared process flag with local operational interfaces, i.e. Def-I1, not a hidden global history.
> 4. **Interpretive qualification (from `T4`).** Causal nonseparability is relative to a declared lab factorization, and the quantum switch admits a fixed-spacetime time-delocalized realization on a larger system (Barrett–Lorenz–Oreshkov 2021 **[W2 T4]**). Hence Theorem 3 is an operational/sector boundary, not a claim that the physical world has no spacetime or no history; it says that *history-quantifier generativity definitions cannot be exported to this sector*.

**Proof.** (1) A deterministic diagonal classical process is causally separable by OCB Appendix §F p. 11 **[P]** ("all diagonal processes are causally separable", and all classical correlations are causally ordered). The set of causally separable processes is convex by Eq. (6) p. 4 **[P]**; a convex mixture of diagonal processes is therefore causally separable (indeed diagonal). \(W\) is causally nonseparable because its protocol achieves \(p_{\rm succ}=(2+\sqrt2)/4>3/4\) (Eq. (8) p. 5 **[P]**). Contradiction. (2) By definition Eq. (6), a causally separable process is precisely a convex mixture of causally ordered processes \(W^{A\preceq B}\) and \(W^{B\preceq A}\); \(W\) admits no such mixture. (3) Immediate: each of the listed definitions quantifies over precisely the objects shown in (1)–(2) to have empty witness set. (4) From `T4` §2.2, §3, §5 **[W2]**. \(\square\)

**Finite witnesses for Regime I.**

| Witness | Facts | What it separates/refutes |
|---|---|---|
| **OCB process Eq. (7), p. 5** (`[P]`) | valid 2-party 4-qubit process; violates causal inequality \(p_{\rm succ}=0.8536>0.75\); causally nonseparable | "every operational process admits a mixture of definite causal orders"; history/ensemble generativity in indefinite sector |
| **Quantum switch / causally ordered combs** (`[W2 T4]`, BLP 2021; Araújo et al. 2015) | causally nonseparable; fixed-spacetime time-delocalized realization exists | nonseparability ≠ distinct spacetime; process-relative, not fabric-intrinsic |
| **Mixture \(0.9\,\delta_{\text{sterile}}+0.1\,\delta_{\text{tower,100}}\)** (derived) | support CG true \(n\le100\), a.s. CG false \(n\ge1\) | "support over histories" = "almost-sure generativity" |
| **Causally ordered quantum comb positive control** (`[P]` OCB; `[W2 T4]`) | definite-order decomposition exists; process flag via restriction | Def-I1 non-vacuous on the causally separable/definite-order sector |

**What replaces configuration quantifiers in Regime I (exact answer).** Not a hidden global section: Theorem 3 proves that no history ensemble can reproduce a causally nonseparable process. The replacement is **operator-valued operational quantification**: types are functionals \(p_W\) on local instrument tuples; generativity is a tower property of a *declared process flag* \((L_k,W_k,\mathcal R)\); if only a single process is given, only a one-step type and its causal-separability predicate are defined. This is the only honest option unless one adds a definite-order decomposition axiom, which is exactly the causally separable sector.

---

## 5. Cross-regime synthesis: the quantifier dictionary and the uniform obstruction schema

| Regime | No global actual... | Replacement for `∃ configuration x` | Operational type | Exact obstruction | Minimal finite witness |
|---|---|---|---|---|---|
| **D. Definite** (T1) | nothing missing (selected actual history) | configuration \(x\) / single history | behavior over contexts | none | — |
| **B. Branching/conflict** | unique maximal history | directed ideal/branch \(I\subseteq\mathcal C\) for `CBG`; family of maximal histories for `CG_∃max`/`CG_∀max`; configurations for `CG` | fiberwise family \(\tau_x\), indexed by branch/prime | failure of directed-union closure; non-directed pairwise families; β(e)>1 prime splitting | ternary conflict; Winskel disjunctive cause; Rensink; finite-prefix chain; W6 |
| **C. Contextual** | global Boolean value section | global section of construction-type presheaf \(\Gamma(\mathcal T_n)\) over a context cover; matching family | compatible family of local behavior relations | \(\Gamma(E)=\varnothing\) / unsat CSP; H¹ sound but incomplete | parity triangle (3 contexts); parity×tower |
| **I. Indefinite process** | definite causal order and any definite-order decomposition | declared process flag \((L_k,W_k,\mathcal R)\); operator functional \(p_W\) | functional on local instrument tuples | causal nonseparability: no convex mixture of definite-order processes | OCB process Eq. (7), p. 5 |

**Uniform reading.** All four are instances of DEF-A: generativity is a **tower of global sections of a declared history fibration**, with three independent choices: (a) the index category (point, configuration domain, context cover, lab flag); (b) the fiber notion of operational type; (c) the restriction/descent class. The quantifier `∃ x` is safe only when the index category is a point (definite history) or when the section space is nonempty and the two levels (support vs value, local vs global, definite vs indefinite) are declared. When the section space is empty, only fiberwise (context-/branch-/lab-relative) generativity or the obstruction profile is definable; no absolute global generativity predicate exists in that sector without additional axiom/selection structure.

**Resource bounds survive, they do not disappear.** `T1` Theorem 1 (bounded alphabet \(q\), interface \(m\) ⇒ at most \(2^{N_m^2}\) operational types) applies fiberwise in every regime: if each context/lab has bounded local alphabet and arity, local chain height is bounded by `T1`'s finite bound (Theorem 1 of `T1`), and no global tower can exceed it. Thus dropping a single actual history does not create generativity from bounded local resources; the parity×tower and finite-prefix witnesses already require unbounded local arity/alphabet or non-closure. Likewise `T1` Theorem 2's finite causal-horizon bound applies to every branch prefix and every observer-accessible region. The converse direction (unbounded interface/arity ⇒ generativity) remains false, as `T1` W1/antichain shows.

**No scalar proxy survives either.** The gadget-inflation lemma of `T1` applies separately to every regime's witness family; e.g. disjoint unions of sterile \(\mathcal C_{\mathrm{loc}}\)-unbounded or sterile process banks can make any monotone statistic unbounded without generativity. In contextual and indefinite sectors there is the additional non-identifiability: the same operational statistics may be produced by different supports/measures (H4), so no statistic of observed probabilities is a one-sided certificate of generativity.

---

## 6. Literature, prior art, and provenance

*All load-bearing external statements below were checked this pass either against the primary text fetched here or against a Wave-2 note that records a primary-source read; labels are explicit. No novelty is claimed for the imported theorems; the new contributions here are the T2 packaging (fiberwise types, CBG, process flags) and Theorems 1–3 as boundary statements.*

1. **[P, fetched/read this pass] R. J. van Glabbeek and G. D. Plotkin (2009), "Configuration structures, event structures and Petri nets," Theoretical Computer Science 410(41), 4111–4159; arXiv:0912.4023v1.** Verified from the PDF: Def. 1.1 p. 2 (set system/configurations); Def. 1.15 p. 6 (rooted); Example 1 p. 3 (ternary conflict \(E=\{d,e,f\}\)); Theorem 2 p. 4 (\(L(E(C))=C\) for pure event structures); Def. 5.1 p. 26 (consistent, finitely/pairwise consistent); Def. 5.2 p. 26 (bounded unions \((\bigcup)\), binary conflict, etc.); Def. 5.3 p. 27 (directed unions \((\bigcup^\uparrow)\), coherence, weak coherence); Prop. 5.1 p. 27; Prop. 5.2 p. 28; Example 19 p. 36 (Rensink family); Example 20 p. 37; Cor. 14–17 pp. 35–36 (event-structure class characterizations). Used for the exact closure definitions and witnesses in Theorem 1.
2. **[P, fetched/read this pass] O. Oreshkov, F. Costa, Č. Brukner (2012), "Quantum correlations with no causal order," Nature Communications 3, 1092; arXiv:1105.4464v3.** Verified: process-matrix definition Eqs. (4)–(5) p. 4; Born rule Eq. (3) p. 4; causal separability Eq. (6) p. 4; nonseparable process Eq. (7) p. 5; causal-inequality violation Eq. (8) p. 5; classical-limit statement p. 5 and Appendix §F p. 11 ("all diagonal processes are causally separable"/classical operations causally ordered). Used for Theorem 3 and Def-I1/I2.
3. **[P, fetched/read this pass] S. Abramsky and A. Brandenburger (2011), "The sheaf-theoretic structure of non-locality and contextuality," New Journal of Physics 13, 113036; arXiv:1102.0264v7.** Verified: event sheaf \(E(U)=O^U\) and sheaf condition §2.2 p. 5; global-section definition and hidden-variable reading §3 p. 9; abstract p. 1 (contextuality/non-locality exactly obstruction to global sections; strong contextuality = non-existence of global sections in support). Theorem 8.1 (global section ⇔ factorizable HV model) attributed through `T3`/`T4` (primary read there) as **[W2]**, pp. 23–24.
4. **[W2] Winskel (1987), "Event structures," LNCS 255, 325–392.** Example 1.2.2 pp. 331–332 (stable disjunctive cause), Prop. 1.2.6 p. 332, Example 1.2.7 p. 333, Thm. 1.3.3 p. 334: as primary-checked in Wave-2 `T3`; I did not re-fetch this chapter. Recomputed configuration facts and β(2)=2 independently §8.
5. **[W2] S. Abramsky, S. Mansfield, R. Soares Barbosa (2012), "The cohomology of non-locality and contextuality," EPTCS 95, 1–14; arXiv:1111.3620.** Props. 3.2, 4.1; Hardy false positive §5/§8; as recorded in `T3`/`T4`.
6. **[W2] J. Barrett, R. Lorenz, O. Oreshkov (2021), "Cyclic quantum causal models," Nature Communications 12, 885; arXiv:2002.12157.** Unitarily extendible bipartite processes causally separable; quantum switch fixed-spacetime time-delocalized realization; via `T4` primary read.
7. **[W2] Beeri–Fagin–Maier–Yannakakis (1983), Theorem 3.4** (acyclic scope hypergraphs: pairwise consistency ⇒ global section), via `T3` §4 and `L4`/`T9`.
8. **Prior-art search.** Web-search queries this pass: "configuration structures event structures van Glabbeek Plotkin bounded union closure S-closed definition"; "causal separability process matrix convex mixture definite causal order classical limit"; "sheaf theoretic contextuality global section Abramsky Brandenburger no global section theorem"; "open-ended generativity branching histories event structures construction predicate prior art". The first three returned the primary/standard sources above; the fourth returned event-structure/branching-history literature and **no exact prior formal predicate matching T1/T2 generativity in branching or indefinite-order fabrics**. Conclusion: no novelty claim for the ingredients; the T2 definitions/thms are offered as this lane's synthesis and should be re-searched before manuscript promotion.

**Relation to Wave-2 notes.** `T1` left the contextual/indefinite extension open (T1 §7 open problem 6) and `T4` listed "no definition of generativity without global order" as its strongest Wave-3 redirect (`T4` §6). This note supplies definitions and boundary theorems for both, plus the branching quantifier refinement (`CBG`) and the exact two-level distinction (support/possibility vs value/section) that `SYNTHESIS_WAVE2` §2.6 flagged as an easy conflation. It does **not** solve T1's W7 preprogrammed-tower gap, and it does not establish any geometric consequence.

---

## 7. Open problems and residual risks

1. **Intrinsic branch/section selection.** `CBG`, `CG_Γ` and `CG_proc^R` are indexed to a declared ideal/cover/flag class. No canonical choice of branch, cover or lab factorization is derived; this matches `T5`/`T8`'s supplied-schema limitation rather than repairing it. Any claim of intrinsic generativity without such a parameter is unsupported.
2. **Infinite-fabric compactness.** Theorem 1 is exact for directed ideals under \(\bigcup^\uparrow\). For general non-closed infinite families, cofinal/limit definitions may require `T7`'s cofinality/Cowen boundary; combining Theorem 1 with `T7` Counterexamples 7–8 (noncompact local state, infinitary cofinal constraints) is open.
3. **Quantum cost model.** Def-I1 uses no quantum resource bound; a bounded-dimensional/Hilbert-space analogue of `T1` Thm 1 (e.g. bound on operational types by instrument-discrimination capacity) is not proved here.
4. **Observer inside a process matrix/presheaf.** T2 defines fabric- and process-level predicates only; no embedded observer internal to an indefinite-order process or to a contextual presheaf is constructed (`T4` open problem 2 remains open).
5. **Cohomology and generativity towers.** Whether a single characteristic class (in a suitable degree) can codify all \(\Gamma(\mathcal T_n)\) obstructions is open and probably false in general given the Hardy false positive; only the exact section-set/CSP formulation is claimed.
6. **Physical interpretation.** No curvature, dimension, spacetime emergence, quantum-gravity or agency claim is made. Causal nonseparability is factorization-relative and has fixed-spacetime realizations (BLP); contextuality occurs in definite-order scenarios.
7. **Validation gaps.** The finite checks in §8 are inline Python enumerations (not committed; `T8`-style reproducibility gap). The OCB PSD check was not completed in this timebox (my NumPy Pauli-kron product raised a shape error); I rely on OCB's primary verification for Eqs. (4)–(8) and did not independently diagonalize \(W\). The Winskel disjunctive example and Rensink/ternary/parity facts were independently recomputed.

---

## 8. Local validation (inline Python, not committed)

Commands executed in the repository root (no files written):

- Ternary conflict \(\mathcal C_{\mathrm{tern}}=\mathcal P(\{d,e,f\})\setminus\{\{d,e,f\}\}\): output showed 7 configurations, all three event pairs jointly consistent, triple absent, no common upper bound for the three pair-configurations, and all three pairwise unions absent. Verified.
- Winskel disjunctive cause \(\mathcal C=\{\varnothing,\{0\},\{1\},\{0,1\},\{0,2\},\{1,2\}\}\): output showed \(\beta(0)=\beta(1)=1\), \(\beta(2)=2\); \(\{0,2\},\{1,2\}\in\mathcal C\), \(\{0,1,2\}\notin\mathcal C\). Verified.
- Parity triangle: full-cover matching families `0`; each of the three 2-context subcovers `2`; per-variable supports `{0,1}` for \(A,B,C\). Verified.
- Rensink family: configurations as listed; all event pairs consistent; full union absent. Verified.
- Finite-prefix chain (truncated to lengths 0–7): directedness true; unique maximal prefix of length 7; the exact ideal over \(\mathbb N\) is analytically directed with union \(\mathbb N\notin\mathcal C_0\) (Theorem 1(4)). Verified as a finite illustration only.
- OCB process PSD/validity numerical check: **not-run/completed** (NumPy kron shape error). Primary text Eqs. (4)–(8) read and used instead; no numerical claim about \(W\)'s spectrum is made.
- Mixture support-vs-a.s.: arithmetic example stated, not run.

**Residual summary.** The core deliverables are (i) three exact definitions replacing the configuration quantifier in branching, contextual and indefinite-order regimes; (ii) Theorem 1 (branch collapse under directed-union closure + ternary/Rensink/β boundary), Theorem 2 (no-global-section descent boundary + parity-triangle witness), and Theorem 3 (no definite-order history ensemble for causally nonseparable processes); (iii) separation of support/possibility generativity from value/section generativity and of support from almost-sure ensemble generativity. No non-vacuous intrinsic generativity predicate for W7 preprogrammed towers or a geometry/quantum-gravity consequence is claimed.
