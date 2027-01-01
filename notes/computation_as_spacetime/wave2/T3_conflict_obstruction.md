# T3 — Conflict, Disjunctive Causation, and Obstruction Theory for Branching Causal Fabrics

*Wave-2 Theory lane T3. Timeboxed synthesis; labels: `[P]` primary-source verified, `[D]` derived here, `[O]` open/interpretive.*

## 0. Orientation (per `DIRECTION.md`)

- **Question.** `DIRECTION.md` asks what organization a fabric must support for coherent, extended, generative computation, and demands exact constructions with boundary counterexamples. Wave 1 displaced the single conflict-free causal poset: branching, ternary conflict, disjunctive causation, and contextual or indefinite-order models must be represented or explicitly scoped out (Wave-2 brief, Redirect 1 and 5). This note asks what replaces binary conflict and a global causal order, and what an exact obstruction to global compatibility should be.
- **Alternatives.** (i) A single actual partial order (declared specialization); (ii) a configuration structure `(E,C)` or pure event structure `(E,⊢)` with higher-order consistency/enabling; (iii) a sheaf/presheaf of local histories whose global section may be empty (J4's obstruction-first picture); (iv) a domain of configurations ordered by inclusion (Winskel). These are not equivalent; the note states their exact relationships.
- **Advance / boundary / failure.** An advance would be exact closure conditions separating event-structure classes, invariants naming what fails, and a specification of what a cohomological or domain-theoretic obstruction can and cannot detect. A boundary result is a finite counterexample showing pairwise compatibility, local event-structure validity, or a vanishing cohomology class is insufficient. Failure would be treating a cohomology group or theorem count as a complete scalar test.
- **Proxy avoidance.** No scalar "coherence" or "generativity" measure is proposed. The load-bearing results are exact local-to-global equivalences, minimal finite obstructions, and a false-positive theorem for cohomology. What remains unresolved is a full obstruction theory for *dynamics* and for gluing non-classical process data.

---

## 1. Higher-order conflict and enabling: exact definitions

A **configuration structure** is `(E,C)` with `C ⊆ P(E)`; it is *rooted* if `∅∈C`, *finitary* if all configurations are finite, *coincidence-free* if for distinct events occurring in a configuration some subconfiguration contains one but not the other, and *irredundant* if every event occurs in a configuration. A **pure event structure** is `(E,⊢)` with `⊢ ⊆ P(E)×P(E)` and `X∩Y=∅` whenever `X⊢Y`; its **left-closed configurations** are

`L(E) = { X : ∀Y⊆X ∃Z⊆X (Z⊢Y) }`.

**Fact 1 (universality of pure event structures).** For *every* set system `(E,C)`, the associated `E(C)` with `X⊢Y ⇔ X∩Y=∅ ∧ X∪Y∈C` is pure and `L(E(C))=C` [P: van Glabbeek–Plotkin 2009, Def. 1.3–1.6 and Theorem 2, arXiv pp. 3–4]. Thus "every configuration family is an event structure" is true only at this maximally weak level. The substantive question is which closure properties select **binary-conflict / coherent / stable / prime** event structures.

Higher-order data appear in two distinct places:
1. **Higher-order consistency/conflict.** A finite consistency predicate `Con` need not be determined by a binary relation `#` on events. Equivalently, the minimal non-configurations (minimal non-faces when `C` is hereditary) can have arity `≥3`. `C=P({d,e,f})\setminus\{\{d,e,f\}\}` is the minimal **ternary conflict**: every pair is configurable, the triple is not [P: vGP Example 1, p. 3].
2. **Higher-order enabling.** Enablings may have multi-event consequents (`X⊢Y`, `|Y|≥2`) or a single event may have incomparable minimal enablings. The latter is **disjunctive causation**: event `c` is enabled by `{a}` or by `{b}` [P: vGP Example 6; Winskel 1987 Example 1.2.2, pp. 331–332].

Every configuration structure can be written as a Boolean constraint theory [P: vGP Theorem 1 and §1.2]:
- **conflict** `∧F ⇒ ⊥` for minimal forbidden `F`;
- **enabling** `∧X ⇒ ∨Y` for `X⊢Y`;
- **disjunctive cause** `x_c ⇒ (x_a ∨ x_b)`.

So the exact obstruction object is a hypergraph Boolean CSP. Conflict clauses are negative; enabling clauses are Horn only when `|Y|=1` and become non-Horn (disjunctive) when `|Y|≥2` or when several minimal enablings are present.

---

## 2. Exact local-to-global conditions for event-structure classes

Let `C` be a configuration structure. Recall the exact closure properties [P: vGP Def. 5.2, p. 26]:
- `S` (bounded unions): `A⊆C ∧ Cn(∪A) ⇒ ∪A∈C`, where `Cn(X) ⇔ ∃z∈C (X⊆z)`.
- `S_f` / `S_2`: unions of families that are finitely consistent / pairwise consistent are in `C`.
- `T^•` (nonempty intersections): `∅≠A⊆C ⇒ ∩A∈C`.
- `T_•` (bounded nonempty intersections): `∅≠A⊆C ∧ Cn(∪A) ⇒ ∩A∈C`.
- *coherence*: unions of pairwise compatible configurations are in `C`; *finite-completeness*: unions of finitely compatible configurations are in `C`.

**Theorem 2 (vGP characterization; exact conditions).** [P: vGP Corollaries 14–17, arXiv pp. 35–36; vGP Prop. 5.1–5.2]
1. `C` is the secured configuration family of a Winskel-1987 general event structure iff it is rooted, finitary, coincidence-free, and finite-complete. For **stable** event structures add `T_•`-closure (bounded nonempty intersections).
2. `C` is the secured configuration family of a Winskel-1989 event structure iff it is rooted, finitary, coincidence-free, and **`S_2`-closed**. For **stable** event structures add `T_•`-closure.
3. `C` is the configuration family of a **prime** event structure of Winskel 1987 iff rooted, finitary, coincidence-free, finite-complete, irredundant, and `T^•`-closed; for the 1989 class, finitary, coincidence-free, coherent, irredundant, and `T^•`-closed.

**Reading.** `S_2`-closure is precisely the local-to-global condition that **no higher-order conflict exists**: any family of local histories whose union is pairwise consistent must have its union as a global history. `T_•`-closure is the condition that **compatible minimal pasts intersect in a minimal past**, i.e. each event in each configuration has a unique minimal enabling set. Prime adds global uniqueness of causal past without renaming events.

**Derived Proposition 3 (hereditary finite case: conflict order).** [D] Let `C` be finite and hereditary (downward-closed), and let `N(C)` be its minimal non-faces. Then `C` has binary conflict in the sense of vGP Def. 5.2.5 iff `S_2`-closed iff every `F∈N(C)` has `|F|≤2`. Define the **conflict order** `ρ(C)=max{|F|: F∈N(C)}`. Then `ρ=2` is binary conflict, `ρ=3` ternary, and `ρ<∞` is finite conflict. *Proof:* if `F` minimal has `|F|≥3`, then `F` is a pairwise-consistent union of proper configurations absent from `C` (failure of `S_2`); conversely a minimal pairwise-consistent family with non-member union yields a non-face all of whose pairs are faces. ∎
This invariant is exact for representability by a binary-conflict event structure (together with coincidence-freeness). It is not a complete invariant of the event structure, only of the obstruction to binary-conflict representability.

**Boundary 4 (non-local witnesses).** For infinite fabrics no finite-witness compactness follows. vGP Example 20 (`E=N∪{e}`, `{n}⊢{n+1}`, `{e}⊢{n+1}`) has every event reachable as a set but `N` is not a configuration, so the reachable family fails bounded-intersection closure [P: vGP Ex. 20, p. 37]. Hence "local-to-global" under infinite configurations is not equivalent to checking finite subsets.

**Boundary 5 (coherence is insufficient).** Rensink's example `C={∅,{a},{b},{a,b},{a,c},{b,c}}` on `{a,b,c}` is rooted, finitary, coincidence-free, `T_•`-closed and coherent, but not `S_2`-closed (the pairwise-consistent family `{a,b},{a,c},{b,c}` has missing union `{a,b,c}`) [P: vGP Example 19, p. 36]. It therefore cannot be the configuration family of a Winskel-1989 event structure. This is the sharpest small witness that **pairwise compatibility of configurations does not imply global compatibility**.

---

## 3. Disjunctive causation: two finite counterexamples and their invariants

**Counterexample 6 (stable disjunctive causes without a global causal order).** Let `E={0,1,2}`, `Con` generated by `{0,1},{0,2},{1,2}` (so `{0,1,2}` is inconsistent), and enablings `∅⊢0`, `∅⊢1`, `{0}⊢2`, `{1}⊢2` [P: Winskel 1987 Example 1.2.2, pp. 331–332]. Configurations are `∅,{0},{1},{0,1},{0,2},{1,2}`. Event 2 has two minimal enablings `{0}` and `{1}`. The structure is stable because `{0}∪{1}∪{2}` is inconsistent, so the stability premise for the two enablings is vacuous. In configuration `{0,2}`, the local causal order has `0<2`; in `{1,2}`, it has `1<2`; no global partial order on `{0,1,2}` restricts to both (if neither `0<2` nor `1<2`, `{2}` would be a configuration) [P: Winskel Example 1.2.7, p. 333].

Invariant: for a stable event structure, let `[e]_x = ∩{y∈C: y⊆x, e∈y}` be the least configuration in `x` containing `e` (a complete prime of the configuration domain) [P: Winskel Prop. 1.2.6, p. 332; Theorem 1.3.3, p. 334]. Define the **prime multiplicity** `β(e)=|{[e]_x : x∈C, e∈x}|`. Then `β(e)=1` for all `e` iff the event has a unique causal past across all configurations (the stable structure is prime on the same events); in Counterexample 6, `β(2)=2` while `β(0)=β(1)=1` [D]. Disjunctive causation with mutually exclusive alternatives is therefore a *branching of causal roles*, not a failure of stability; it is invisible to any single global partial order but visible in the complete-prime structure.

**Counterexample 7 (unstable disjunctive causes with coexisting alternatives).** Let `E={a,b,c}` and `C=P(E)\setminus\{\{c\}\}`, with enablings `{a}⊢{c}`, `{b}⊢{c}`, `∅⊢X` for `X≠{c}` [P: vGP Example 6, p. 7]. Here `{a,c},{b,c},{a,b,c}∈C`, so the two minimal enablings coexist and `{c}` is not a configuration even though every subset of `{a,b,c}` is consistent. The family fails `T_•`-closure: `{a,c}∩{b,c}={c}∉C` while `{a,c}∪{b,c}={a,b,c}∈C`. This is exactly **instability**. In the configuration domain, the element `{a,b,c}` is not a complete prime; the domain is not prime algebraic/distributive [P: Winskel Theorem 1.3.3, p. 334].

**Domain-theoretic formulation.** [P: Winskel Theorems 1.1.16, 1.2.3, 1.3.3, 1.3.7] The configurations of a finitary event structure ordered by inclusion form a finitary Scott domain; configurations of a stable event structure form a finitary prime-algebraic domain (equivalently, a finitary distributive domain / dI-domain), with complete primes `[e]_x`; conversely a finitary prime-algebraic domain determines a prime event structure. Thus:
- failure of stability = failure of distributivity/prime-algebraicity of the configuration domain;
- failure of a global causal order on the *original* events = splitting of one event into several complete primes (`β(e)>1`);
- the **domain-theoretic obstruction** to "one event = one prime" is exactly the mismatch between raw events and prime intervals.

---

## 4. Parity/contextuality: a different obstruction level

It is essential not to identify every global incompatibility with an `S_2` failure or a higher-order conflict.

**Parity triangle.** [D] Let `A,B,C∈{0,1}` with contexts `AB`, `BC`, `AC` and local supports
`S_AB={(0,0),(1,1)}`, `S_BC={(0,1),(1,0)}`, `S_AC={(0,0),(1,1)}`.
Restrictions to shared single variables agree pairwise (each variable takes both values in adjacent contexts). Yet a global section `(a,b,c)` would have to satisfy `a=b`, `b≠c`, `a=c`, which summed mod 2 gives `0=1`; no global section exists. Equivalently, in ℤ-linear form: `a+b=0`, `b+c=1`, `a+c=0` has no solution. This is a Čech/`H¹`-type cycle obstruction (a length-3 "Liar cycle"; general length `n` is treated in [P: Abramsky, Barbosa, Kishida, Lal, Mansfield 2015, arXiv:1502.03097, p. 6]).
Crucially, the family of *pairwise compatible local sections* (each context's outcomes) is locally fine; the failure is not a pair of mutually exclusive events but a **cycle of overlap constraints**. The induced configuration structure on outcome-events with maximal configurations the six allowed pairs may be a perfectly well-behaved binary-conflict (even prime) event structure: its maximal elements are small partial assignments, not global sections selecting one outcome per measured variable. Contextuality is an obstruction to **surjectivity/coverage of the restriction map from global histories to local contexts**, not to closure of the configuration family; it requires the sheaf/context-cover layer in addition to `(E,C)`.

**Sheaf formulation and cohomological obstruction.** [P: Abramsky–Brandenburger 2011, NJP 13:113036; arXiv:1102.0264, Theorem 8.1 and §2.2; Abramsky–Mansfield–Barbosa 2012, EPTCS 95:1–14; arXiv:1111.3620]
- The assignment presheaf `E` (partial outcome assignments on subsets) is a sheaf; local compatibility does not imply existence of a global section, and contextuality/non-locality is exactly failure of global-section existence [AB Theorem 8.1; AMB §2].
- For a cover `U={C_1,…,C_n}` and a support presheaf `F` (free abelian group on local sections), compatible families correspond to `H⁰` (cocycles) [AMB Prop. 3.2]. Fixing a local section `s_1∈F(C_1)` and extending to a cochain `c`, the coboundary `z=δ⁰c` is a cocycle in the relative presheaf, defining `γ(s_1)=[z]∈Čech H¹(U, \bar F_{C_1})` [AMB Prop. 4.1]. If `γ(s_1)≠0`, no global section extending `s_1` exists.
- **Not complete.** Vanishing `γ` does not imply extendability. The Hardy model has `γ(s_1)=0` despite no compatible family of actual sections extending `s_1` [AMB §5; §8]. More generally cohomological contextuality implies logical contextuality but not conversely [P: Abramsky et al. 2015, Prop. 19; Theorem 21 gives the strict hierarchy `AvN_R ⇒ SC(Aff) ⇒ CSC_R ⇒ CSC_Z ⇒ SC`]. Thus a nonzero `H¹` class is a **sound certificate**, not an exact obstruction.

**Exact obstruction versus relaxation.** The exact obstruction is the nonemptiness of the global-section set `Γ(F)` / satisfiability of the Boolean CSP (all enabling and conflict clauses). This is decidable for finite `E` (NP-complete in general), and pairwise/finite consistency suffices only in restricted structural regimes (acyclic/join-tree constraint hypergraphs; bounded treewidth with sufficient `k`-consistency) [P: Beeri–Fagin–Maier–Yannakakis 1983, Theorem 3.4; Atserias–Bulatov–Dalmau 2007; as recorded in C3]. Sheaf cohomology is a computable linear-algebraic relaxation of a set-valued extension problem.

---

## 5. What a general obstruction should satisfy

A sheaf/cohomological or domain-theoretic obstruction for branching fabrics should meet the following adequacy conditions.

### 5.1 Cohomological/sheaf obstruction
1. **Relative form.** It should obstruct *extension of a specified local section* `s`, not merely report global non-existence; `γ(s)` should depend on `s` and produce a witness family.
2. **Soundness.** `γ(s)≠0 ⇒` no global section/continuation extends `s`; the class must be a cocycle, well-defined up to coboundary, and vanish on every global section.
3. **Naturality and invariance.** Compatible with restriction maps and morphisms of covers; invariant under refinement (direct limit), with cover-relative versus intrinsic distinctions stated explicitly. Čech classes on one cover are diagnostics, not intrinsic fabric invariants.
4. **Declared coefficient system and semantics.** Must specify whether sections are sets/supports, ℤ-linear combinations, probabilities, or operator objects; soundness/completeness differ (Hardy/GHZ/KS; AB Theorem 8.1; AMB §8). It must distinguish absence of a deterministic global assignment (strong contextuality), absence of a global probability distribution, and mere non-uniqueness of extension.
5. **Exactness on a declared class (or explicit incompleteness).** Vanishing must be proved sufficient on a stated structural class (e.g. acyclic contexts, Leray cover, treewidth bound); outside it a false-positive theorem is required, not hidden.
6. **Higher degree and higher arity.** It must allow `H^q` for `q>1` and hypergraph covers, so that obstructions of arity `≥3` (ternary conflict, parity, contextuality) are not reduced to pairwise data.
7. **Computability and finite witnesses.** On finite data the invariant should be computable, and nonzero should have a finite cochain certificate; infinite fabrics may lack finite witness compactness (vGP Ex. 20).
8. **Separation of levels.** It must not conflate (a) existence of a global section in a context cover, (b) closure of a configuration family under `S_2`/`T_•`, and (c) dynamic continuation/repair. These are different obstructions (parity triangle vs Rensink/ternary conflict vs generativity).

### 5.2 Domain-theoretic obstruction
1. **Order-theoretic, label-free.** Use the configuration domain `(C,⊆)` and prime intervals rather than supplied event names; event tokens are recovered as complete primes/prime-interval classes.
2. **Exact characterization of the target class.** Finitary Scott domain ↔ general event structure; finitary prime-algebraic/distributive ↔ stable event structure; prime event structure ↔ unique complete-prime realization. Obstructions are failures of algebraicity, distributivity, coherence (bounded joins), or coincidence-freeness.
3. **Causal-role multiplicity.** The complete-prime map `e ↦ {[e]_x}` measures global causal uniqueness; `β(e)=1` for all `e` is the condition that disjunctive causes can be represented by a prime event structure on the original events.
4. **Functoriality and witnesses.** Compatible with event-structure morphisms and finite presentation; a failed condition should exhibit a finite configuration/prime-interval witness where finitary.
5. **No scalar proxy.** Domain-theoretic properties (distributivity, prime algebraicity, coincidence-freeness) are structural and multi-faceted; no single number (theorem count, height, width, homology rank) is an adequate substitute.

---

## 6. Finite counterexample ledger

| # | Witness | What it refutes | Evidence |
|---|---|---|---|
| 1 | Ternary conflict `C=P({d,e,f})\\{def}` | pairwise compatibility ⇒ joint compatibility; binary conflict suffices | [P] vGP Ex. 1, p. 3; Prop. 3 above |
| 2 | Winskel `{0,1,2}` stable, `{0}⊢2`, `{1}⊢2` | stable disjunctive causes ⇒ global causal partial order; prime on same events | [P] Winskel Ex. 1.2.2/1.2.7, pp. 331–333 |
| 3 | `c⇒(a∨b)` with `C=P({a,b,c})\\{c}` | coexisting disjunctive causes ⇔ stable/T_• closed; configuration domain prime algebraic | [P] vGP Ex. 6, p. 7; Winskel Thm 1.3.3 |
| 4 | Rensink `C={∅,{a},{b},{a,b},{a,c},{b,c}}` | coherence + bounded intersections + coincidence-freeness ⇒ event-structure representability (`S_2` failure) | [P] vGP Ex. 19, p. 36 |
| 5 | Parity triangle on `(A,B,C)` with contexts `AB,BC,AC` | local overlaps compatible ⇒ global section; bounded-degree/`H¹`-free cohomology completeness | [D]; cf. [P] Abramsky et al. 2015 liar cycle |
| 6 | Hardy model | nonvanishing `γ` is necessary for contextuality (false-positive vanishing) | [P] AMB §5, §8 |
| 7 | vGP Ex. 20 (`N` limit) | finite/local checks suffice for infinite configuration families | [P] vGP Ex. 20, p. 37 |

---

## 7. Open problems and residual risks

1. **Dynamic obstruction theory.** All exact closure results above are static. An obstruction to *continuation*, *repair*, or *generativity* under interventions is not captured by `S_2`/`T_•` or a static Čech class. J1/J4's obstruction-first presheaf needs a time/history-presheaf version whose obstruction object distinguishes deadlock from branching and from mere non-gluing.
2. **Cohomology for non-distributive/Boolean-CSP data.** `H¹` over free abelian groups is sound but incomplete. Whether an exact obstruction functor exists for the category of configuration structures (beyond nonemptiness of `Γ`) is open; likely it is a set-valued sheaf cohomology or a CSP/algebraic-topology invariant, not a single group.
3. **Quantum/indefinite order.** Process matrices and presheaves may have empty global section or multiple causal readings (J1 Prop. 3.9, J4 §3). The present results are classical-definite: they assume a set `E` of events and Boolean valuations. A general obstruction theory must either extend to operator-valued sections or state a discipline restricting to classical histories.
4. **Infinite/compactness boundary.** vGP Ex. 20 shows finite-witness compactness fails; no general theorem covering locally finite infinite fabrics is established here.
5. **Prior art.** Closure conditions and domain equivalences are published (vGP 2009; Winskel 1987, 1989; NPW 1981). The derived contributions here are the conflict-order/prime-multiplicity packaging, the level separation between `S_2` conflict and context-cover cohomology, and the adequacy list. No novelty claim is made for the primary theorems.

---

## 8. Primary sources verified

- **Nielsen, Plotkin, Winskel (1981).** "Petri nets, event structures and domains, Part I." *Theoretical Computer Science* 13(1), 85–108. DOI:10.1016/0304-3975(81)90112-2. Event structures with conflict (pp. 99–101); domains.
- **Winskel (1987).** "Event structures." In *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS 255, Springer, pp. 325–392. Verified from PDF `cl.cam.ac.uk/~gw104/Winskel1987_Chapter_EventStructures.pdf`: Def. 1.2.1 p. 331 (stability); Example 1.2.2 pp. 331–332; Theorem 1.2.3 p. 332; Def. 1.2.4; Prop. 1.2.6 p. 332; Example 1.2.7 p. 333; Theorem 1.3.2 p. 334; Theorem 1.3.3 p. 334; Theorem 1.3.7 p. 335; Theorem 1.1.16 p. 330.
- **Winskel (1989).** "An introduction to event structures." LNCS 354, Springer, pp. 364–397 (cited as [Wi89] in vGP).
- **van Glabbeek, Plotkin (2009).** "Configuration structures, event structures and Petri nets." *Theoretical Computer Science* 410(41), 4111–4159. DOI:10.1016/j.tcs.2009.06.014; arXiv:0912.4023v1. Verified from arXiv PDF/source: Def. 1.1–1.6 pp. 2–4; Examples 1–3 p. 3; Theorem 2 p. 4; Example 6 p. 7; Definition 5.2 p. 26; Prop. 5.1–5.2 pp. 27–28; Cor. 14–17 pp. 35–36; Example 19 (Rensink) p. 36; Example 20 p. 37.
- **Abramsky, Brandenburger (2011).** "The sheaf-theoretic structure of non-locality and contextuality." *New Journal of Physics* 13, 113036. DOI:10.1088/1367-2630/13/11/113036; arXiv:1102.0264. Theorem 8.1 (global section ↔ factorizable hidden-variable model); §2.2 event sheaf.
- **Abramsky, Mansfield, Barbosa (2012).** "The Cohomology of Non-Locality and Contextuality." *EPTCS* 95, 1–14. DOI:10.4204/EPTCS.95.1; arXiv:1111.3620. Prop. 3.2 (compatible families ↔ H⁰); Prop. 4.1 (cocycle/obstruction class); §5 Hardy false positive; §8 limitations.
- **Abramsky, Barbosa, Kishida, Lal, Mansfield (2015).** "Contextuality, Cohomology and Paradox." *CSL 2015*, LIPIcs 41, 211–228; arXiv:1502.03097. Liar cycle p. 6; Prop. 16; Prop. 19; Theorem 21 (contextuality hierarchy).
- **Beeri, Fagin, Maier, Yannakakis (1983).** "On the desirability of acyclic database schemes." *JACM* 30(3), 479–513. Theorem 3.4 (as recorded in C3).
- **Atserias, Bulatov, Dalmau (2007).** "On the power of k-consistency." *ICALP 2007*, LNCS 4596, 279–290 (as recorded in C3).

## 9. Local validation

- No executable code added. All finite examples were checked by hand/enumeration against definitions:
  - ternary conflict: proper subsets configurable, triple not;
  - Winskel Ex. 1.2.2: configurations `∅,{0},{1},{0,1},{0,2},{1,2}`; no global order (`{2}` missing);
  - Ex. 6: `{a,c}∩{b,c}={c}∉C`, `{a,c}∪{b,c}={a,b,c}∈C`;
  - parity triangle: `a=b`, `b≠c`, `a=c` inconsistent; mod-2 sum `0=1`;
  - Rensink: pairwise union of the three 2-configs is `{a,b,c}` but every pair has union `{a,b,c}`? Note: each pair union is `{a,b,c}` and is not pairwise consistent—`S_2` tests `Cn_2(∪A)`, and every 2-element subset of `{a,b,c}` is in a configuration, while union is not.
