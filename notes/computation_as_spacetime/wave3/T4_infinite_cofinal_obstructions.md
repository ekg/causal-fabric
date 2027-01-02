# T4 — Finite Witnesses beyond Finite-Valued Finitary CSPs: Rooted/Non-Hereditary Configuration Families, Infinite Local State, Cofinal Constraints, and Operator-Valued Sections

*Wave-3 Theory lane T4. 20-minute timeboxed synthesis; labels: `[P]` primary source inspected, `[D]` derived/proved here, `[O]` open/interpretive.*

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what a causal fabric must possess for coherent, extended, generative computation, and insists on exact constructions with sharp boundaries rather than a ladder of small targets. Wave-2 T7 proved finite-witness compactness for finite-valued finitary constraint systems and noted that infinite local state, cofinal/infinitary constraints, and maximality escape it (T7 §§4.3, 5). Wave-2 T3 gave conflict/enabling/configuration obstructions, and T9 gave the compatibility-geometry profile `(J_r, ord, β, h_E, ranks, γ)`. This note asks: **for which local-to-global section problems does a no-global-section obstruction have a finite witness, and how do the T3, T7 and T9 obstruction languages translate into one another?**
2. **Alternatives and assumptions.** (i) Finitary finite-domain CSP (compact by BPI/CCT); (ii) compact Hausdorff local section spaces with closed finitary constraints (compact by Tychonoff/Banach–Alaoglu); (iii) non-compact or non-closed local data (infinite discrete state, open constraints, unbounded operators); (iv) cofinal/maximality conditions (not determined by any finite stage); (v) operator-valued sections (states/density matrices, channels, arbitrary operators). Assumptions are stated per theorem; no global clock, metric, lattice, dimension or physical lift is assumed. Configuration families are abstract `(E,C)`; "global section" is specialized explicitly for each language.
3. **What counts as advance / boundary / failure.** Advance: one finite-witness criterion covering the T3/T7/T9 languages, an exact statement that **maximal extensions of closed finitary families exist even when the family is non-hereditary**, and a counterexample ledger separating the three failure mechanisms. Boundary: finite witnesses survive compact infinite local state (including quantum state spaces) and fail for non-compact/non-closed or cofinal constraints; parity/box/cohomology are finite diagnostics on finite data but a nonzero cohomology class is not a complete obstruction. Failure would be treating "finite witness" as equivalent to "finite local state" or treating `S_2`/`T_•` closure as the same question as nonemptiness of a global section.
4. **Proxy avoidance.** No scalar obstruction count is offered. The load-bearing content is the exact hypothesis table (compactness + closedness + finitarity), the closure-vs-existence separation, and counterexamples each violating exactly one hypothesis.
5. **Unresolved / redirection.** Generativity is still not defined by any invariant here; a finite-witness theorem is a boundary condition on compatibility, not a generativity predicate. The operator-algebraic case for *unbounded* operator variables and for *pure* states remains open (non-compact/non-closed section sets).

---

## 1. The unified section problem and the finite-witness property

Let `E` be a set of events/variables/roles, and for each finite `S ⊆ E` let `F(S)` be a set of local sections. A **section problem** consists of `(E,F,𝓘)` where `𝓘` is a family of admissibility conditions (constraints, conflict/enabling clauses, or overlap compatibility conditions). A **global section** is a choice `x ∈ ∏_{e∈E} F({e})` whose restriction to every finite scope satisfies the conditions in `𝓘` (for configuration families, `x` is a characteristic function `1_X`, `X⊆E`).

**Definition 1.1 (finite-witness property, FWP).** A class `𝒦` of section problems has the *finite-witness property* if for every unsatisfiable instance `I∈𝒦` there is a finite subset `I_0 ⊆ I` of its conditions (involving finitely many events) that is already unsatisfiable. Equivalently, if every finite subinstance of `I` is satisfiable then `I` has a global section.

For a configuration structure `(E,C)` (`C⊆P(E)`), the relevant section problems are:

- **EXT(A):** exists `X∈C` with `A⊆X` (extension of a required finite set `A`);
- **ALL:** `E∈C` (all events can co-occur);
- **MAX(A):** exists an inclusion-maximal `X∈C` with `A⊆X`.

These are not the same problem. `ALL` is generally not finitary; `MAX` is second-order over `E`. Section 2 shows exactly which survive compactness.

**The three obstruction languages.**

| Language | Objects | "no global section" | Finite witness means |
|---|---|---|---|
| **T3 configuration/event structure** | `(E,C)`, enablings `X⊢Y`, conflicts, `S_2`/`T_•`/coherence | no configuration containing `A`; no maximal config; `E∉C`; failure of `S_2`/`T_•` | a finite set of events/clauses already obstructs |
| **T7 CSP / compactness** | variables `e∈E`, domains `A_e`, constraints `R_i` on finite scopes | no `x∈∏ A_e` satisfying all `R_i`; another solution; prescribed finitary local section | a finite subfamily of constraints is unsatisfiable |
| **T9 compatibility geometry / sheaf** | cover `Q`, local section sets `F(q)`, restrictions on overlaps; relation `E⊆∏ S_i` | `Γ(F)=∅`; or `J_r(E)⊋E` (join defect); or nonzero Čech `γ(s)` | finite sub-cover / finite incidence / finite cochain certifies the obstruction |

T9's `J_r`, `ord(E)`, `β(E)` are *finite-data diagnostics*; they answer reconstruction/box questions, not existence of a global section. Keeping "existence" (row 1 of T9 §2) separate from "reconstruction" (row 2) is essential throughout.

---

## 2. Exact finite-witness theorems

### Theorem 1 (topological finite-witness criterion). [D; standard compactness]

Let `{X_e}_{e∈E}` be compact Hausdorff spaces. Let `𝓘 = {C_i}_{i∈I}` be a family of **closed** subsets `C_i ⊆ ∏_{e∈E} X_e`, each depending on only **finitely many** coordinates (a cylinder condition; more generally, any closed condition is permitted, since compact products are compact). Then the family has nonempty intersection iff every finite subfamily does:
`⋂_{i∈I} C_i ≠ ∅ ⇔ ∀ finite I_0⊆I, ⋂_{i∈I_0} C_i ≠ ∅`.

*Proof.* `∏_e X_e` is compact (Tychonoff; for finite `X_e`, the same is the compactness of `∏_e X_e` provable in ZF + BPI). The sets `C_i` are closed; finite intersection property gives nonempty intersection by the finite-intersection form of compactness. ∎

**Corollary 1.1 (Cowen CCT; finitary finite-valued CSP).** If every `X_e` is finite and every condition is a finitary relation on a finite scope, then every unsatisfiable instance has a finite unsatisfiable subinstance. Equivalently, the class has FWP. This is Cowen (1998), Theorem 3.1, p. 99; it is equivalent over ZF to the Boolean Prime Ideal Theorem (Cowen Theorems 3.4–3.5, pp. 100–101). [P: Cowen 1998]

**Corollary 1.2 (compact infinite local state is still finitely witnessed).** FWP does **not** require finite local state. It requires that the local section spaces be compact and the constraints closed. Examples: finite-dimensional density operators (compact convex set), the state space `S(A)` of any unital C*-algebra in the weak* topology (compact convex by Banach–Alaoglu), and `[0,1]`-valued variables with closed equations/inequalities. [D; Banach–Alaoglu: Marcoux notes Theorem 1.27, p. 7]

**Counter-boundary 1.3 (why compactness, not finiteness, is the dividing line).**
(a) Non-compact discrete state: the T7 decrement problem on `(N,<)`, `q_{n+1}=q_n−1`, is finite-interface and every finite causal interval is satisfiable, but no global `N`-valued section exists [P/T7 Counterexample 7].
(b) Non-closed constraint on compact state: `x∈(0,1]` and constraints `x<1/n` for all `n≥1`. Every finite subset is satisfiable (choose `0<x<1/max n`), but no `x∈(0,1]` satisfies all. Here the local space is non-compact; equivalently, `(0,1]` with the single open constraint `x>0` plus closed `x≤1/n`. On `[0,1]` the closed constraints alone would be satisfiable at `x=0`; adding the open condition destroys FWP. [D]

Thus "infinite local state breaks finite witnesses" is too coarse: **compact infinite local state preserves FWP; non-compact or open constraints can break it.**

### Theorem 2 (configuration families: finitarity gives closedness, FWP, and maximal extensions — even non-hereditarily). [D]

Let `C⊆2^E` be the solution set of a family of finitary Boolean constraints (each clause involves finitely many events). Give `2^E` the product topology. Then:

1. **Closedness and FWP.** `C` is a closed subset of `2^E`. Hence for every `A⊆E`: if every finite `F⊆A` is contained in some `X∈C`, then some `X∈C` contains `A`. In particular, `ALL` (`E∈C`) and every `EXT(A)` are finitely witnessed.
2. **Maximal extensions exist.** For every `X_0∈C`, the set `C_{≥X_0} = {X∈C : X⊇X_0}` is nonempty and closed; every chain in `C_{≥X_0}` has its union in `C_{≥X_0}` (the characteristic functions of a chain converge pointwise to the union, and closedness passes to the limit). By Zorn's lemma, every configuration extends to an inclusion-maximal configuration. This holds **without heredity and without coherence/`S_2` closure**.
3. **Non-heredity is not the obstruction.** The enabling family `C=P({a,b,c})\setminus\{\{c\}\}` (T3 Counterexample 7; clauses `a⇒c`-free, `b⇒c`-free, i.e. `{c}⇒(a∨b)` with `a,b` free) is rooted, non-hereditary, finite, and has maximal configuration `{a,b,c}`. More generally, finitary Boolean clauses define a closed non-hereditary `C` and Theorem 2(2) still gives maximal configurations.
4. **What is not finitary.** Membership in `C` is finitary here, but the predicate "`X` is maximal in `C`" is not a finitary constraint: the set of maximal elements of a closed `C` need not be closed (e.g. `C={∅}∪{{n}:n∈N}` is closed in `2^N`; its maximal elements are the singletons, and the sequence `{n}→∅∉max(C)`). Existence of maximal elements nevertheless follows from compactness+Zorn; specifying that a *given limit* is maximal, or asking for a unique maximal/top configuration, does not.

**Correction/qualification to T7 §5.** T7's remark "maximality is not finitary" is correct as a statement about the *predicate* (and about non-closed families), but must not be read as "finitary finite-domain families can lack maximal configurations." By Theorem 2(2) they cannot: finitary Boolean CSP solution sets are compact and chain-closed, so maximal extensions always exist. Failure of maximality requires a non-closed (non-finitary) family, as in Counterexample 3.5 below.

### Theorem 3 (operator-valued sections: states vs arbitrary operators). [D]

1. **States/density matrices.** Let `A` be a unital C*-algebra and `S(A)` its state space (positive unital functionals), with the weak* topology. `S(A)` is weak*-compact and convex (Banach–Alaoglu applied to the dual unit ball; positivity and `φ(1)=1` are weak*-closed). Let constraints be weak*-closed conditions on finitely many local restrictions (e.g. prescribed reduced states on finite subsystems, expectation values, or partial traces). Then every finite subset of constraints satisfiable by a global state implies the whole family is satisfiable by a global state. **Finite-dimensional fully quantum marginal problems therefore have FWP at the existential level.** For a fixed finite family, infeasibility is certified by a finite convex-separation/dual certificate: Hermitian `W = ∑_k W_k⊗I` with `W⪰0` and `∑_k Tr(W_k σ_k)<0`. [D; Banach–Alaoglu: Marcoux Theorem 1.27 p. 7; SDP consistency problem: Liu 2006 abstract and §3]
2. **Pairwise consistency is not global consistency, but the obstruction is still a finite joint witness.** Three qubits with each of the three pair-marginals prescribed as the pure singlet state: every overlap is maximally mixed, so all pairwise overlap checks pass, yet no global 3-qubit state exists (monogamy). The obstruction is the finite set of three pair constraints, which is jointly infeasible; convex separation yields a finite witness `W`. This is a finite witness that is *not* a pairwise overlap check — it has arity three at the level of constraint subsets. [D; monogamy standard; consistency complexity QMA-complete: Liu 2006]
3. **Arbitrary (unbounded) operator variables fail FWP.** Let the variable be a bounded operator `T∈B(ℓ²(N))` with constraints `T e_n = n e_n` for all `n`. Every finite subset is satisfied by a diagonal operator with finite nonzero block, but no bounded operator satisfies all (its spectrum would contain all `n`). The solution set is empty and not closed in any compact section space; the local state `B(ℓ²(N))` is non-compact in norm and unbounded. Thus "operator-valued" alone does not give FWP; compactness of the section space (states, contractive operators in WOT with WOT-continuous closed constraints) or boundedness/uniformity is the exact additional hypothesis. [D]

4. **Pure states caveat.** The pure state space is not closed in `S(A)` in general; a family of constraints every finite subfamily of which has a pure solution need not have a global pure solution. Existence of *mixed* solutions is covered by Theorem 3(1); purity must be checked separately (non-closed section set). [O/D; standard non-closedness of pure states]

---

## 3. Counterexample ledger: each failure of FWP violates exactly one hypothesis

| # | Object | Hypothesis violated | Every finite subset satisfiable? | Global section? | Source |
|---|---|---|---|---|---|
| 3.1 | `q_{n+1}=q_n−1` on `(N,<)`, `q_n∈N` | compact local state | yes (finite intervals) | no | T7 Counterexample 7 [P] |
| 3.2 | `x∈(0,1]`, constraints `x<1/n` ∀n | closed constraint / compactness | yes | no | [D] |
| 3.3 | `T e_n = n e_n`, `T∈B(ℓ²(N))` | bounded/compact operator section space | yes (finite diagonal blocks) | no | [D] |
| 3.4 | `x_n∈{0,1}`, `x_n=1` ∀n, plus `FIN` ("finitely many 1s") | finitary constraint (cofinal condition) | yes | no | T7 Counterexample 8 [P] |
| 3.5 | `C={∅}∪{[n]:n∈N}` on `E=N`, `[n]={0,…,n−1}` | closedness / non-hereditary family not finitarily definable | every finite config extends; every finite subset of events lies in some config | no maximal config; no `ALL` | [D] |
| 3.6 | `C=P_fin(N)` (all finite subsets) | closedness (non-finitary), though hereditary and rooted | every finite config extends | no maximal config; `E∉C` | T7/T3 style [D] |
| 3.7 | `C=P({a,b,c})\setminus\{\{c\}\}` | none (finite rooted non-hereditary) | yes | maximal `{a,b,c}` exists | T3 Counterexample 7 [P: vGP Ex. 6] |
| 3.8 | three-qubit pair-singlet marginals (all overlap restrictions agree) | none at existential level (finite SDP) | **no**: two of the pair constraints already infeasible; finite dual `W`; no single overlap check detects it | no | [D]; Liu 2006 [P] |
| 3.9 | ZF without BPI, finite-domain finitary CSP | choice/BPI | possible | can fail | Cowen Thm 3.5 p. 101 [P] |

**Reading.** 3.1–3.4 are the four genuine escapes from Corollary 1.1/Theorem 1 beyond finite-valued finitary CSP. 3.5–3.6 show that *rootedness and heredity do not rescue* a non-closed configuration family: the missing object is a cofinal limit (`N` or all finite sets), not a finite obstruction. 3.7 shows that non-heredity itself is compatible with finite witnesses and maximal configurations (Theorem 2). 3.8 shows that quantum/operator-valued local data can fail pairwise-overlap consistency while still having a finite witness at the level of constraint subsets. 3.9 records the set-theoretic caveat: FWP even for finite domains is not provable in ZF alone.

**Cycle/parity vs cofinality.** The T3/T9 parity triangle (`a=b`, `b≠c`, `a=c`) is unsatisfiable on a finite set of variables and is a finite witness. An **infinite** parity-like construction with every finite subset satisfiable cannot exist in the finite-valued finitary setting by Corollary 1.1; to force an infinite-only obstruction one must use an infinitary/cofinal condition such as `FIN`, or a growing non-compact local state. This is the exact sense in which "parity/contextuality obstructions are finite" inside the finitary finite-valued class.

---

## 4. Closure obstructions `S_2`, `T_•`, coherence: finite vs infinite witnesses

The T3 language has two questions that must not be conflated with FWP:

1. **Existence of some configuration** (`EXT`/`ALL`). For finitary Boolean clauses this is covered by Theorem 2: finite witness.
2. **Closure of the family under unions/intersections** (`S_2`, `T_•`, coherence, bounded unions). These are properties of the *whole family* `C`, not of a single section. Even when `C` is closed/finitary, closure can fail with a finite witness (ternary conflict `C=P({d,e,f})\setminus\{def\}`: finite; Rensink's 6-element example: finite) but can also fail only at infinity: `C=P_fin(N)` is hereditary and rooted and every finite subfamily of the family of singletons is pairwise compatible (union finite in `C`), yet the union of the whole family `N∉C` — no finite witness. Similarly vGP Example 20 has an infinite reachable family failing bounded-intersection closure while every event is reachable in a finite configuration [P: vGP Example 20 p. 37, as recorded in T3 Boundary 4]. Thus:

**Proposition 4.1. [D]** Let `C` be specified by finitary Boolean clauses (so `C` is product-closed). Then:
(a) failure of `EXT`/`ALL` is finitely witnessed (Theorem 2(1));
(b) **failure of `S_2` is finitely witnessed.** If `A⊆C` is pairwise compatible but `U=∪A∉C`, then some finite `A_0⊆A` has `∪A_0∉C`. *Proof.* Otherwise every finite union `U_0` lies in `C`; the net of finite unions converges pointwise to `U`, and closedness gives `U∈C`, contradiction. [D]
(c) **finite `T_•` plus closedness implies full `T_•`.** If finite intersections of a bounded family `A⊆C` lie in `C`, then `∩A` is the pointwise limit of the net of finite intersections (it suffices to intersect finitely many members, and `A` is directed by finite subsets), so `∩A∈C` by closedness. Hence, for finitary Boolean `C`, failure of `T_•` is also finitely witnessed.
(d) **Infinite-only closure failure requires non-closed `C`.** `C=P_fin(N)` is hereditary and rooted, and the family of all singletons is pairwise compatible with union `N∉C`; every finite subfamily has finite union in `C`, so this `S_2` failure has no finite witness. `P_fin(N)` is not product-closed, so it is outside the finitary Boolean class of (b)–(c). Similarly vGP Example 20 has an infinite reachable family failing bounded-intersection closure while every event is reachable in a finite configuration [P: vGP Example 20 p. 37, as recorded in T3 Boundary 4].

The exact finite/infinite boundary for the event-structure classes is thus the T3 theorem suite plus product-closedness: finite `E` makes every obstruction finite; infinite `E` requires the vGP closure hypotheses (`S`, `S_2`, `T_•`, etc.) as explicit axioms [P: vGP Def. 5.2, Cor. 14–17].

---

## 5. Connecting the three obstruction languages

### 5.1 T3 ↔ T7: exact translation

Every configuration structure `(E,C)` is a Boolean constraint theory [P: vGP Theorem 1, §1.2; T3 §1]:
- conflict `∧F ⇒ ⊥` for minimal forbidden `F`;
- enabling `∧X ⇒ ∨Y` for `X⊢Y`;
- disjunctive cause `x_c ⇒ (x_a∨x_b)`.

If `E` is finite (or if `C` is specified by finitary clauses on `{0,1}`-valued variables), this is a finite-valued finitary CSP, and Corollary 1.1 applies. Conversely, any finite-valued finitary CSP is a configuration family on its variable set with configurations = satisfying assignments (identifying `x` with `{e:x_e=1}`); its solution family is closed (Theorem 2). Therefore:

**Proposition 5.1. [D]** For the class of finitary finite-domain CSPs, the T3 and T7 languages have exactly the same finite-witness behaviour: a no-global-section obstruction has a finite witness iff the CSP is unsatisfiable, which by Cowen CCT is detected by a finite subinstance. The T3 non-hereditary families arising from disjunctive enablings (e.g. `{c}⇒(a∨b)`) are already inside this class; non-heredity is encoded by the clause `¬x_c∨x_a∨x_b`, not by any failure of Boolean compactness.

### 5.2 T9 compatibility geometry: finite diagnostics and their infinite shadows

T9's invariants are defined on a finite incidence `E⊆Q×∏ S_i`:
- `J_r(E)` (r-wise marginal closure), `ord(E)`, `β(E)` (box-cover number), entropy `h_E`, tensor ranks, and Čech `γ(s)`.
- On finite `E`, all these are finite combinatorial objects; every assertion `J_r(E)⊋E`, `ord(E)>r`, `β(E)>m` has a finite witness (the finite incidence itself). The parity family `E_k` has `ord=k`, `β=2^{k-1}`, and is a finite witness for every finite `k`; total correlation is constant `1` bit while `ord,β` grow [T9 §1.2].
- For **infinite** component index or infinite covers, the relation `E=J_r(E)` is a condition on all `Q`-tuples and may become infinitary/non-closed. The finite-witness question is no longer answered by T9's finite profile: one must ask whether `E` is specified by finitary constraints with compact (finite) local values (then Corollary 1.1 applies) or by an infinitary/cofinal condition (then 3.4 shows failure). A concrete non-finite box/join obstruction is the cofinal pair `FIN` ∧ `INF` on `2^N`: every finite marginal projection is full (`J_r` trivial at every finite stage), yet no global tuple satisfies both conditions. This is not a parity/Čech phenomenon but a cofinal admissibility failure.
- T9's Čech class `γ(s)∈Čech H¹(U,\bar F)` is a **computable linear relaxation**: nonzero is sound, not complete (Hardy false positive) [P: AMB Prop. 4.1–4.3 pp. 5–6, §8 p. 12; T9 §2]. A nonzero class on a finite cover is a finite cochain certificate; on an infinite cover, the obstruction to a global section is still the CSP, and absence of a finite subcover certificate (or a nonzero class supported on infinitely many overlaps) is not excluded by T9's finite diagnostics. The exact object remains `Γ(F)=∅` / the T7 CSP.

### 5.3 Operator-valued sections

An **operator-valued section problem** is a section problem whose local fibre `F(U)` is a set of operators (states, effects, channels, process operators) and whose restrictions are completely positive/linear maps on overlaps.

- **Finite-dimensional quantum states/density matrices:** compact convex fibres, closed linear (partial-trace/expectation) constraints ⇒ Theorem 1 gives FWP; a finite dual witness `W` certifies each finite infeasibility [Liu 2006; standard convex duality]. This is the operator-valued analogue of Cowen CCT and connects to T9's finite `E` row-1 obstruction: local-section non-gluing is a finite-dimensional semidefinite feasibility obstruction, not a new infinite phenomenon.
- **Infinite-dimensional states:** `S(A)` is weak*-compact for any unital C*-algebra; finitary weak*-closed local constraints still have FWP (Theorem 3(1)). The "infinite local state" escape 3.1 is specifically the **discrete non-compact** `N`-state, not an operator state space.
- **Unbounded/arbitrary operator variables:** no compact section space; FWP fails (3.3). This is the exact operator-valued boundary.
- **Pure states / non-closed operator sets:** purity is not weak*-closed; the finite-witness argument does not apply. This remains open for a sharp characterization.

### 5.4 Master table

| Obstruction | T3 form | T7 form | T9 form | Finite witness? |
|---|---|---|---|---|
| Finite inconsistency (parity triangle, ternary conflict) | finite clause set unsat | finite subinstance unsat | finite incidence obstruction, nonzero finite cocycle | **yes** |
| Compact infinite-valued obstruction | finitary clauses over compact values (e.g. density states) | closed constraints on compact product | finite-dimensional SDP dual / compact section space | **yes** (Theorem 1) |
| Infinite non-compact local state | infinitely many value alternatives | decrement `q_{n+1}=q_n−1` | infinite-dimensional unbounded operator fibres | **no** (3.1, 3.3) |
| Cofinal/infinitary constraint | non-closed `C`, e.g. `P_fin(N)` | `FIN`; unbounded arity | infinite `J_r`/box condition; `FIN∧INF` | **no** (3.4–3.6) |
| Maximality extension | `MAX(A)` in closed finitary `C` | Zorn/compactness | maximal compatible family | **yes** for closed finitary; **no** for non-closed (3.5); predicate not finitary |
| Non-hereditary enabling | `{c}⇒(a∨b)` family | Horn-like Boolean clause | non-hereditary local support | **yes** (finite; 3.7) |
| Closure `S_2`/coherence/`T_•` | whole-family closure failure | not a CSP satisfiability question | join defect `J_r⊋E` | finite on finite `E`; infinite may lack finite witness (Prop. 4.1) |
| Cohomological relaxation | Čech `γ(s)` | linear relaxation | nonzero `H¹` class | finite cochain on finite cover; nonzero not necessary |

---

## 6. Consequences, open problems, and primary-source ledger

### 6.1 Consequences for Wave-3 T4 / `DIRECTION.md`

1. **The finite-witness boundary is topological, not cardinal.** The correct hypothesis is compact local section spaces + closed finitary constraints (Theorem 1), not finite local state. This strengthens T7's Corollary 9 and corrects the reading that only finite-valued CSPs are compact.
2. **Configuration families do not provide an escape by non-heredity.** Finitary Boolean clauses (including disjunctive causes) yield closed `C`, FWP for `EXT`/`ALL`, and maximal extensions by Zorn (Theorem 2). Escapes require non-closed/cofinal conditions (3.4–3.6).
3. **Operator-valued sections split.** States/density matrices are compact and finitely witnessed; unbounded operator variables and pure-state constraints are not. This gives an exact boundary for the "operator-valued sections" leg of Wave-3 priority 3.
4. **No generativity claim.** FWP tells us when a static compatibility obstruction is finite; it says nothing about sustained generation, repair, or accumulation. Those remain open orientation targets.

### 6.2 Open problems

- Characterize FWP for **unbounded** operator variables under natural topologies (e.g. graph-closed operators, affiliated operators, or norm-bounded families) and for **pure** states.
- Determine whether infinite covers with finite overlaps and finite local section sets always have FWP when the cover is not finitely branching (the topological theorem gives yes if patching is a closed condition; what if compatibility on an infinite overlap is only finitary in a weaker sense?).
- Relate T9's infinite-component `J_r`/`ord`/`β` to T7's cofinal constraints exactly; in particular, characterize when an infinite compatibility relation has a nonempty global section whose proper marginals are all full. (By Corollary 1.1, this requires infinite local state or infinitary constraints.)
- Extend the finite-witness analysis to process matrices/indefinite causal order where no single actual history is selected: the operator-valued state-space compactness argument applies to the underlying operator space, but the "global section" may be a **set** of process operators with non-closed consistency conditions. [O]

### 6.3 Primary sources and exact provenance

- **[P]** R. Cowen, "A compactness theorem for infinite constraint satisfaction," *Reports on Mathematical Logic* 32 (1998), 97–107. URL https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf. Theorem 3.1 p. 99 (CCT); Theorems 3.4 p. 100, 3.5 p. 101 (equivalence with BPI). Re-used from T7; exact statement re-checked from T7's primary-read ledger.
- **[P]** Y.-K. Liu, "Consistency of Local Density Matrices is QMA-complete," arXiv:quant-ph/0604166v3 (2006), RANDOM 2006. URL https://arxiv.org/abs/quant-ph/0604166. Abstract; §3 Theorem 2 (in QMA) and §4 Theorem 3 (QMA-hard); read full HTML in this pass. Establishes the finite-dimensional local-density-matrix consistency problem as a convex/SDP feasibility problem; used only for context, not for a theorem-numbered uniqueness claim.
- **[P]** L. W. Marcoux, *An introduction to Banach algebras and operator algebras*, lecture notes, University of Waterloo, 30 April 2021. URL https://www.math.uwaterloo.ca/~lwmarcou/notes/pmath810.pdf. Theorem 1.27 p. 7 (Banach–Alaoglu). State-space weak* compactness is then immediate from positivity/`φ(1)=1` being weak*-closed; no claim about a specific later theorem number is made.
- **[P]** R. van Glabbeek, G. Plotkin, "Configuration structures, event structures and Petri nets," *Theoretical Computer Science* 410(41) (2009), 4111–4159; arXiv:0912.4023. Theorem 1 (Boolean constraint theory), Def. 5.2, Cor. 14–17, Examples 6, 19, 20 — cited as verified in T3; used for the T3↔T7 translation and closure boundaries.
- **[P]** S. Abramsky, S. Mansfield, R. Soares Barbosa, "The Cohomology of Non-Locality and Contextuality," EPTCS 95 (2012), 1–14; arXiv:1111.3620. Props. 4.1–4.3 pp. 5–6; §8 p. 12 — cited as verified in T3/T9; nonzero Čech class sound but not complete.
- **[P]** G. Winskel, "Event structures," in *Petri Nets: Applications and Relationships to Other Models of Concurrency*, LNCS 255 (1987), 325–392. Examples 1.2.2/1.2.7 pp. 331–333; Theorem 1.3.3 p. 334 — cited as verified in T3; for non-hereditary disjunctive-cause configurations.
- **[P]** Wave-2 internal evidence: T7 `T7_infinite_locally_finite.md` §5 (Theorem 8, Corollary 9, Counterexamples 7–8; Cowen page numbers); T3 `T3_conflict_obstruction.md` §§1–2, 4, 6; T9 `T9_compatibility_geometry.md` §§1.2, 2, 3.
- **[D]** All results labelled `[D]` above (Theorems 1–3, Proposition 4.1 and 5.1, counterexamples 3.2–3.3, 3.5–3.6, monogamy finite witness) are elementary consequences of compactness, Zorn, or explicit constructions proved/described here; no literature novelty is claimed for standard compactness, Banach–Alaoglu, CCT, or event-structure facts.

### 6.4 Local validation

- Theorem 1 hypotheses: finite `X_e` ⇒ compact; finite-domain finitary constraints are clopen cylinders ⇒ closed; hence CCT is a special case.
- Counterexample 3.2: for any finite `n_1<...<n_k`, choose `x=1/(2 n_k)<1/n_i` and `x>0`; global requires `0<x≤0`, contradiction.
- Counterexample 3.3: for any finite set of indices `F`, define `T` diagonal with `T e_n = n e_n` on `F` and `0` on `E\F`; bounded with norm `max F`; no bounded global `T` because `‖T e_n‖=n`.
- Counterexample 3.5: `C={∅}∪{[n]:n≥1}` is not closed in `2^N`; `[n]→N` pointwise; `N` absent; no maximal element because `[n]⊂[n+1]`; non-hereditary because `{1}∉C` while `{0,1}=[2]∈C`.
- Counterexample 3.7: `C=P({a,b,c})\setminus\{\{c\}\}`; `{a,b,c}` is maximal; `{a,c}` and `{b,c}` are configurations while `{c}` is not.
- Monogamy: three pair-singlets have reduced states `I/2` on each qubit, mutually consistent on overlaps; no global state can have all three pairs pure singlets. In fact, the pure marginal on one pair forces the global state to be `|ψ_AB⟩⟨ψ_AB|⊗ρ_C`, whose `BC` marginal is `(I/2)_B⊗ρ_C`, not a singlet; so even any two pair-singlet constraints are jointly infeasible. This is a finite witness (not a single-overlap check).

*End of note. No files other than this note were edited; no commit was made.*
