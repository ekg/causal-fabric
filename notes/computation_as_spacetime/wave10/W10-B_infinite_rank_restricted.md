# W10-B — Infinite-rank semantic closure, restricted constructors, and non-effective/external primitives: exact extension and failure of the W7-F/W8-A/W9-A no-go

*Wave-10 lane W10-B, independent research-worker note. Read `DIRECTION.md` in full, `notes/computation_as_spacetime/wave10/WAVE10_BRIEF.md`, `W9-A_joint_construction.md`, `W7-F_organized_generativity.md`, and `W8-A_constructional_dependence.md` before writing. Only this file and the lab under `experiments/computation_as_spacetime/wave10/W10_B_infinite_rank/` were created; no prior file was modified; no commit; no staged files.*

**Evidence labels.** **[P]** primary text fetched and read in this pass (locator verified); **[I]** internal prior note read in this pass (inherited, not re-proved unless restated); **[D]** definition, theorem, proof, judgment or boundary of this note; **[H]** hand proof; **[E]** exact finite computation in the W10-B lab; **[O]** open. Counts of checks or theorems are audit evidence only, not progress on the central question.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* organization—distinctions maintained, transformations continuing, new organization arising and interacting without annihilation under resource/intervention constraints—rather than static persistence, preprogrammed towers or endless noise? Wave 9 formalized semantic joint construction from incomparable resources, proved the join collapse and finite-primitive ceiling, constructed exact finite Boolean and non-monotone turnover witnesses, and proved a class-indexed obstruction (W9-A Theorem 5.3) for effective carriers with finite semantic closure or a fixed finite template. W9-A left five escape routes; Wave 10 attacks them. This lane (W10-B) attacks the remaining semantic/effectivity ones: **infinite-rank semantic closure, restricted constructor/syntax classes, and non-effective/external primitives**. The sharp question is whether these notions are genuinely different routes to anti-spectator organization, or whether the W7-F/W8-A/W9-A no-gos extend exactly and the apparent escapes merely change the computability/description class of the noise carrier.

2. **Alternative explanations and assumptions held open.** (a) W7-F's generativity datum and `OG_0^{∀∞∃}`, `Pers`, `Rep^{loc}`, `Const_0`, `Nov`, with the effective tree-fabric carrier. (b) W8-A's task-implementation and repair-dependence second relations, and its open joint-implementation target. (c) W9-A's semantic implementation structures `𝒮 = (𝔅_s, Π, ⊩)` with axioms (I1)–(I5), `J_dom`/`J_sep`, the finite ceiling, and the finite-gadget/template obstruction. (d) Four notions that are often conflated and are separated here: **finite-program effectiveness** (computable T, constructor, observation, repair, no oracle); **external oracle/stream** (a fixed possibly noncomputable oracle O or infinite stream s supplies data/queries; computations are O-relative); **unbounded semantic closure / infinite rank** (finitely many primitives generate an infinite behavior class, e.g. unbounded-arity monotone Boolean functions; a property of `ℳ(P_0)`, orthogonal to computability); **restricted constructor/syntax class** (a syntactic admissibility restriction 𝕊 on stage programs, e.g. bounded arity, finite-state, no auxiliary lanes). A fifth notion, **unbounded external semantic primitives** (a supplied sequence p_n ∉ ℳ(prior) infinitely often), is a violation of the W9-A semantic realizability clause, not a construction from prior organization. No primitive global clock, foliation, metric, dimension, lattice, topology, physical substrate, quantum-gravity claim or observer frame is installed. All encodings, gadget classes, damage classes and cost conventions are declared.

3. **What counts as advance, boundary, or failure.** *Advance:* an exact theorem or counterexample that changes what can be claimed about the escape routes—an explicit non-vacuous witness separating organization from noise, or a proof that the W9-A obstruction extends to a named infinite-rank/restricted/non-effective class and an exact identification of the boundary where it fails. *Boundary:* an exact enough characterization of four notions to show one is a gadget-class relabeling, one breaks effectiveness but not organization, and one is vacuous or encoding-relative. *Failure:* renaming `J_sep`/`GA`/`H(T)`/`OG_0` as a solution; accepting an ad hoc syntactic class that excludes the noise counterexample by fiat; presenting an external stream as emergent novelty; presenting the abstract infinite-rank model as a physical or intrinsic claim; counting lab checks/theorems as progress. What would count as failure for this lane is: no exact separation, no extension theorem, and no clear statement of what remains open.

4. **Avoiding proxy progress.** The load-bearing tests applied below are: (i) Does infinite rank create unbounded implementation power, or is the fixed top `⊕P_0` still binding? (ii) Is an infinite-rank carrier with `J_sep` genuinely anti-spectator, or is it a fixed programmable gadget attached to a noise tree? (iii) Does an external oracle/stream refute W7-F/W9-A, and if so what exactly is refuted? (iv) Does a restricted syntax class exclude gadgets extensionally or only by excluding the comparison class? (v) Do the answers separate all four notions with exact statements rather than a single scalar? Nothing below is counted as progress merely for being a theorem, a check, or a lane.

5. **Unresolved and redirection.** We prove: (i) the W9-A semantic ceiling and top bound are computability-independent and persist verbatim for infinite-rank and non-effectively presented semantic structures (Lemma 3.1); (ii) infinite rank with fixed computable selector is a fixed finite-program gadget extension, so the W9-A no-go extends (Theorems 3.6–3.7); (iii) an infinite-rank Boolean monotone clone gives an infinite family of non-separable `J_sep` witnesses and a genuine infinite-rank carrier satisfying unrelativized `OG_0` + `J_sep`, but it reduces to `GA(F_T)` and is not anti-spectator against programmable gadgets (Theorems 3.4–3.6); (iv) restricted syntax is caught in a dilemma: closed under gadget attachment ⇒ no-go extends, excludes gadget attachment ⇒ anti-spectator exclusion is vacuous or ad hoc; bounded arity/finite state returns to finite closure or fails `Nov` (Theorem 4.2); (v) external oracle/stream breaks the *effectiveness* legs of the W7-F trilemma: an external-stream datum `T_R` outside `R_eff` can satisfy unrelativized `TotCont` + `Nov`, while relative to `O=R` its trace is `O`-computable so `Nov^O` fails; the witness is literally stream noise plus a repair gadget, and the semantic ceiling and relativized gadget no-go persist (Theorem 5.2, Theorem 6.1(1)–(2)(a)); (vi) external semantic primitive supply violates W9-A's C2 by declaration and cannot be distinguished from an external stream by stagewise structural data without a provenance/meaningfulness condition (Theorem 5.5). The meaningful-regularity route (W10-A) and an alternative anti-spectator notion remain the live conceptual targets; a genuinely non-effective, branch-dependent semantic template with a proved non-gadget invariant is left `[O]`. The overall program is not completed.

---

## 1. Inherited boundary and exact targets

### 1.1 W7-F, W8-A and W9-A in one paragraph each (restated, not new)

- **W7-F** (`[I]`) defined the five-conjunct weak criterion `OG_0^{∀∞∃}` (non-vacuous `Max_∞`, `Pers`, `Rep^{loc}_{𝔇,𝒯}`, `Const_0(b,Φ,Γ)`, `Nov_e` = pairwise distinct types + `ι>0` + `¬Comp`), constructed the non-vacuous block-hardened witness `F_B` with `ι=1`, `MLR-cof`, bounded repair, and proved: `OG_0(H(T)) ⇔ GA^{∀∞∃}(F_T)` for spectator hardening `H` (Prop. 4.4); `TotCont ∧ Nov` impossible in computable tree fabrics (Thm 5.2); full-stage local repair plus observational Markov plus computable seed forces fresh-input independence and `Nov` failure (Thm 5.5); the trilemma `¬(T ∧ R ∧ N)` in the effective finite-stage class (Cor. 5.7); `Const_1` left `[O]`. The no-gos use computability of `T`, `τ`, `Φ`, `ρ` essentially (greedy least child; computable trace).
- **W8-A** (`[I]`) proved trace-level `Const_1^{sep}` is defeated by nested-type collapse (`Pers`) and joint-checksum recoding `J`; constructed exact interventional repair dependence `Dep_ρ` with rigid 2-of-3 parity (`K3`) witness `F_Δ` and proved the bolt-on reduction `OG_1^{dep}(F_Δ(T)) ⇔ GA(F_T)`; proved task implementation/refinement is semantic but power-nonincreasing along a single-prior oracle chain (Thm 4.2); left open joint implementation from two or more incomparable prior resources.
- **W9-A** (`[I]`) formalized semantic implementation structures with (I1)–(I5), the two joint relations `J_dom` and `J_sep`, join collapse (`J_dom` witnesses are product-equivalent), closure idempotence and finite top `⊕P_0`, and the staged semantic ceiling: under C2 (`β_0∈ℳ(P_0)`, `β_{n+1}∈ℳ(P_0∪{β_0,…,β_n})`) all `β_n∈ℳ(P_0)` and `⊕P_0 ⪰ β_n`; constructed exact 3-variable Boolean witnesses `J_sep(AND,OR;MAJ)` (no constants) and `J_dom` with constants; constructed the non-monotone turnover CAF `J(T)` with `Joint^{res}` and control `U(T)`; proved the class-indexed obstruction Theorem 5.3 for effective carriers with finite `ℳ(P_0)` or fixed finite template; listed five escape routes, of which routes 2–4 are this lane's target: (2) infinite-rank semantic closure, (3) restricted constructor/encoding class, (4) non-effective/unbounded-primitive carriers; route 1 (meaningful regularity) is W10-A and route 5 (alternative anti-spectator notion) is not solved here.

### 1.2 Exact targets of W10-B

Define and separate four classes `R_eff`, `R_oracle`, `R_rank`, `R_syn(𝕊)` (plus `R_ext` for unbounded external primitives), then establish exact extension/failure:

- **T1.** Does the W9-A semantic ceiling depend on finiteness of `ℳ(P_0)` or on computability of the semantic/protocol data?
- **T2.** Does infinite-rank closure with a branch-dependent `J_sep` construction give a non-vacuous anti-spectator witness, or is it a fixed programmable gadget over noise?
- **T3.** Do restricted constructor/syntax classes permit a non-vacuous anti-spectator witness, or is the restriction either no-go-extending or vacuous/encoding-relative?
- **T4.** What exactly happens to the W7-F/W8-A/W9-A no-gos under an external oracle/stream and under unbounded external semantic primitives?
- **T5.** State precisely what remains open and what would refute the conclusions.

---

## 2. Definitions

### 2.1 Semantic implementation structures and staged carriers (W9-A restated)

**Definition 2.1 (semantic implementation structure, W9-A Def. 2.1) [I]/[D].** `𝒮 = (𝔅_s, Π, ⊩)` with `P ⊩ b` meaning: some protocol in `Π` solves `b` using finitely many black boxes for behaviors in finite `P ⊆ 𝔅_s`, satisfying:

- **(I1) Resource monotonicity:** `P ⊩ b` and `P ⊆ Q` ⇒ `Q ⊩ b`.
- **(I2) Identity:** `{b} ⊩ b`.
- **(I3) Substitution/composition:** `P ⊩ a_i` (`i=1..k`) and `{a_1,…,a_k} ⊩ b` ⇒ `P ⊩ b`.
- **(I4) Parallel product:** for all `a,b`, some `a⊕b` with `{a,b} ⊩ a⊕b`, `{a⊕b} ⊩ a`, `{a⊕b} ⊩ b`.
- **(I5) Finitarity:** if `P ⊩ b` then some finite `P_0 ⊆ P` has `P_0 ⊩ b`.

`ℳ(P) := {b : P ⊩ b}`, `a ⪰ b :⇔ {a} ⊩ b`, `a ≡ b` iff both directions, `a,b` incomparable iff neither. `𝒮` is *finite-rank* at `P_0` if `ℳ(P_0)` is finite; *infinite-rank* otherwise. Note: (I1)–(I5) contain no computability, arity bound, or finiteness-of-closure assumption.

**Definition 2.2 (staged joint-construction carrier, W9-A Def. 2.4) [I]/[D].** `𝒲 = (𝒢, 𝒮, β, 𝖩𝗈𝗂𝗇𝗍, 𝗍𝗎𝗋𝗇)`: `𝒢` a W7-F generativity datum on a tree/configuration carrier; `𝒮` a semantic implementation structure; `β` maps each realized stage module `A_n` to a behavior `β_n∈𝔅_s`; `𝖩𝗈𝗂𝗇𝗍` is `J_dom(β_i,β_j;β_{n+1})` or `J_sep(β_i,β_j;β_{n+1})` at stage `n+1` from two prior resources/behaviors `i,j≤n` (or realization-level `Joint^{res}`); `𝗍𝗎𝗋𝗇` a declared non-monotone/turnover condition. The **semantic realizability clause** (C2) is `β_0∈ℳ(P_0)` and `β_{n+1}∈ℳ(P_0∪{β_0,…,β_n})` for all `n`, where `P_0⊆𝔅_s` is the declared initial primitive set. The combined criterion:
\[
  OG^{joint} := OG_0^{\forall\infty\exists} \wedge \forall^\infty n\ \exists i,j\le n\ \mathsf{Joint}_n(i,j;n+1).
\]
`J_sep(a,b;c)` means: `a,b` incomparable; `{a,b} ⊩ c`; `c∉ℳ({a})` and `c∉ℳ({b})`. `J_dom(a,b;c)` means `a,b` incomparable, `{a,b}⊩c`, `c⪰a,b`, and `a,b⋡c`.

### 2.2 Gadget classes and anti-spectator exclusion

**Definition 2.3 (stagewise gadget attachment `X ⊗ G`) [D].** Let `X` be a staged carrier with finite stage records `r_n` and fresh inputs `θ_n∈Γ^{≤b}`. A *stage gadget* `G` is a rule that adjoins to each stage `n` an auxiliary record `g_n` computed from `(r_0,…,r_n, θ_0,…,θ_n)` (or from the current observed stage and fresh input) and extends damage/repair/observation componentwise. `X⊗G` has the same branch space/fresh inputs as `X`, stage records `(r_n,g_n)`, and any declared derived behavior/observation computed from them. Three gadget classes are distinguished:

- **`𝒢_fs` (finite-state/template gadgets):** `G` is a fixed finite-state transducer with a fixed finite record alphabet/layout and bounded per-stage output; its local rule is one of finitely many templates (this is the literal reading of W9-A Theorem 5.3(2)(ii)'s "fixed finite template").
- **`𝒢_prog` (finite-program gadgets):** `G` is a fixed finite Turing-machine program (no oracle) with unbounded time/memory and stage-dependent output size, independent of the branch/tree `T`. The supremum of output lengths may grow with `n`; the description length is a fixed finite constant. This is the natural class containing unbounded-arity constructors and truth-table encodings.
- **`𝒢_prog^O` (oracle-programmed gadgets):** a fixed finite program with oracle `O` (unbounded state), independent of the branch beyond oracle answers and fresh inputs.

**Definition 2.4 (gadget exclusion, parameterized W9-A Def. 5.2) [D].** Let `𝒩` be a declared class of noise carriers `X(T)` (no internal organization; e.g., canonical tree fabrics `F_T` with branch space `[T]` and `GA^{∀∞∃}(F_T)`) and `𝒢` a gadget class. A predicate `𝒫` on staged carriers *excludes `(𝒩,𝒢)`-gadgets* iff (i) `𝒫` holds on some intended witness `W`, and (ii) for every `X∈𝒩` with `GA^{∀∞∃}` and every `G∈𝒢` such that `X⊗G` is in the declared carrier class, `𝒫(X⊗G)` fails. W9-A Definition 5.2 is the case `𝒢=𝒢_fs`/finite-object templates. The parameterization matters: a predicate can exclude `𝒢_fs` while accepting a `𝒢_prog` gadget; that is a gadget-class relocation, not an anti-spectator achievement (Theorem 4).

### 2.3 The five semantic/effectivity regimes

**Definition 2.5 (regimes) [D].**

1. **`R_eff` (finite-program effectiveness).** `T` is computable (or c.e.), and the type map `τ`, observation `Obs`, constructor `Φ`, encoding `e`, restriction maps and repair `ρ` are computable from finite presentations; `𝔇` and task class are declared; no oracle/external stream. This is W9-A's `𝒞_eff`/W7-F's effective class.
2. **`R_oracle` (external oracle/stream).** There is a fixed oracle `O⊆ℕ` (equivalently a real `s∈2^ω`) such that `T`, `Φ`, `τ`, `Obs`, `ρ` are `O`-computable (finite programs with oracle queries); or an external stream directly supplies the fresh symbols `θ_n`. `O` need not be computable. `R_eff ⊆ R_oracle` (take `O=∅`). `O`-relative effectiveness is *not* finite-program effectiveness in W7-F's sense.
3. **`R_rank` (unbounded semantic closure / infinite rank).** `P_0` is finite and `ℳ(P_0)` is infinite (e.g., unbounded-arity behaviors). No computability assumption is built into the definition; a carrier may lie in `R_rank ∩ R_eff` or `R_rank ∩ R_oracle`. `R_rank` is a property of the semantic closure, not of time/memory bounds.
4. **`R_syn(𝕊)` (restricted constructor/syntax class).** A declared syntactic class `𝕊` of admissible constructor programs/stage rules (e.g., arity ≤ `A`; finite-state; bounded record layout; no auxiliary lanes; a fixed finite grammar). The carrier's stage programs must belong to `𝕊`. `𝕊` restricts descriptions/programs, not directly the extensional closure `ℳ(P_0)`.
5. **`R_ext` (unbounded external semantic primitives).** There is a supplied sequence `(p_n)` with `p_n∉ℳ(P_0∪{p_0,…,p_{n-1}})` for infinitely many `n` (or `p_n` outside the declared closure). This violates W9-A C2 by design. It contains computable preprogrammed towers and incompressible external primitive streams as special cases.

A carrier with `R_eff`, `R_rank`, `R_syn(𝕊)` simultaneously is possible (Theorem 4); the regimes are not a partition but independent axes. The central separation table is §6.

---

## 3. Infinite-rank semantic closure

### 3.1 The semantic ceiling is independent of rank and effectivity

**Lemma 3.1 (ceiling without finiteness or effectivity) [D]/[H].** Let `𝒮=(𝔅_s,Π,⊩)` satisfy (I1)–(I4), let `P_0⊆𝔅_s` be finite and nonempty, and let `(b_n)` satisfy the W9-A C2 clauses `b_0∈ℳ(P_0)`, `b_{n+1}∈ℳ(P_0∪{b_0,…,b_n})` for all `n`. Then for every `n`:
\[
  b_n \in \mathcal M(P_0) \quad\text{and}\quad \bigoplus P_0 \succeq b_n .
\]
The conclusion uses no finiteness of `ℳ(P_0)`, no computability of `T`, `τ`, `Φ`, `ρ` or of the protocol class, and no arity bound. In particular, infinite-rank and non-effective semantic structures cannot produce implementations strictly stronger than the fixed top `⊕P_0` by staged construction from `P_0`.

*Proof.* Induction as in W9-A Theorem 3.3: `b_0∈ℳ(P_0)`. If `b_0,…,b_n∈ℳ(P_0)`, the protocol for `b_{n+1}` uses finitely many prior behaviors (I5 or the finite listed set `{b_0,…,b_n}`), each implementable from `P_0`-boxes; substitution (I3) gives `b_{n+1}∈ℳ(P_0)`. For the top, iterate (I4) over the finite set `P_0` to get `{⊕P_0}⊩p` for each `p∈P_0`, and `P_0⊩⊕P_0`; if `b_n∈ℳ(P_0)` is realized by a protocol over some finite `Q⊆P_0`, substitute the projections `{⊕P_0}⊩q` for `q∈Q` via (I3) to get `{⊕P_0}⊩b_n`, i.e. `⊕P_0⪰b_n`. ∎

**Corollary 3.2 (failure clause without effectivity) [D]/[H].** If `(b_n)` violates the C2 conclusion with least stage `k` such that `b_k∉ℳ(P_0)` (`k=0` if `b_0∉ℳ(P_0)`), then a protocol for `b_k` must use a resource `p∉ℳ(P_0)` (if `k≥1`, otherwise (I3) plus induction would put `b_k∈ℳ(P_0)`), or `b_0` itself is such a primitive. This is W9-A Theorem 3.3(4) and also assumes no computability. Thus an unbounded strict ascent beyond `ℳ(P_0)` requires external semantic primitives at or before some finite stage, independently of effectivity.

### 3.2 An abstract infinite-rank structure with strict chains below a fixed top

**Proposition 3.3 (abstract infinite-rank model; exact finite-segment check) [D]/[H]/[E].** Let `𝔅_s = ℕ ∪ {⊤}` and define, for finite nonempty `P⊆𝔅_s` and `b∈𝔅_s`,
\[
  P \Vdash b \iff \max P \ge b, \qquad \max\varnothing := 0,
\]
with the usual order `0<1<2<…<⊤`; let `a⊕b := max(a,b)`. Then `(𝔅_s,⊩)` satisfies (I1)–(I5). Taking `P_0={⊤}` (finite):
1. `ℳ(P_0)=𝔅_s` is infinite and `⊤` is a top element: `⊤⪰b` for all `b`;
2. `0≺1≺2≺…≺⊤` is an infinite strictly ascending chain in the implementation preorder, all below the fixed top `⊤=⊕P_0`;
3. every two distinct behaviors are comparable (the preorder is total), so there are no incomparable pairs and no `J_sep` witness.

*Proof.* (I1) monotone in `P`; (I2) `max{b}≥b`; (I3) if `max P ≥ a_i` for all `i` and `max_i a_i ≥ b` then `max P ≥ b`; (I4) `max{a,b}=a⊕b`, `{a,b}⊩max` and `{max}⊩a,b`; (I5) every subset here is finite. The remaining claims are immediate. The finite segment `{0,…,6,⊤}` with `N=6` is checked exhaustively (`256` subsets, all axioms, `M({⊤})` all `8` elements, `0` incomparable ordered pairs; lab Part B). ∎

**Reading.** This exact model shows two things. First, the W9-A finite-top conclusion is not a disguised finiteness assumption: a finite `P_0` can generate an infinite `ℳ(P_0)` with an infinite strict chain *below* the top, while still forbidding anything above `⊕P_0`—which is precisely the distinction between *infinite rank* and *unbounded implementation power*. Second, a total preorder cannot host `J_sep` because incomparability is required; an infinite-rank joint-construction carrier needs both unbounded closure and a non-total implementation order (such as a clone of monotone Boolean functions).

### 3.3 Infinite-rank Boolean monotone realization and an infinite `J_sep` family

**Theorem 3.4 (unbounded-arity monotone clone gives infinitely many `J_sep` witnesses) [D]/[H]/[E].** Let `𝔅_s` be the set of all monotone Boolean functions of all finite positive arities, `Π` the class of positive formulas (projections and finite composition), and `P_0={AND_2, OR_2}` where `AND_2(x_0,x_1)=x_0∧x_1`, `OR_2(x_0,x_1)=x_0∨x_1`. Then:
1. `ℳ(P_0)` is exactly the set of monotone `f` with `f(0,…,0)=0` and `f(1,…,1)=1`, a countably infinite class of unbounded rank; the top `AND_2⊕OR_2` exists and bounds every member.
2. `AND_2` and `OR_2` are incomparable: `AND_2∉ℳ({OR_2})` and `OR_2∉ℳ({AND_2})`.
3. For every `n≥1` and prefix `p∈{0,1}^n`, with variables `x_0,…,x_{n+1}`, define
   \[
     P_p := \{0\}\cup\{i+2: p_i=1\},\qquad
     f_p := \Big(\bigvee_{i\in P_p} x_i\Big)\wedge\Big(\bigvee_{j\notin P_p} x_j\Big).
   \]
   Then `f_p∈ℳ(P_0)`, `f_p∉ℳ({AND_2})`, `f_p∉ℳ({OR_2})`; hence `J_sep(AND_2,OR_2; f_p)` holds. The map `p↦f_p` is injective (on all prefixes of all lengths when arity is recorded).
4. `f_p` is explicitly constructed from `AND_2, OR_2` and projections: it is the conjunction of two disjunctions of projections.

*Proof.* (1) Positive formulas are monotone and preserve `0`/`1`; conversely a monotone `f` with `f(0)=0,f(1)=1` is the disjunction of the conjunctions over its minimal true sets (all nonempty), so it is in `ℳ(P_0)`; unbounded arity gives countably infinite. (2) `ℳ({OR_2})` consists of disjunctions of nonempty sets of variables (minimal true sets are singletons), so it excludes `AND_2(x_0,x_1)` whose unique minimal true set is `{0,1}`; dually `ℳ({AND_2})` consists of conjunctions (unique minimal true set), excluding `OR_2`. (3) `P_p` contains `0` and excludes the marker `1`, so both sides of the cut are nonempty (the complement contains `1`), and `f_p` is monotone; its minimal true sets are exactly the pairs `{i,j}` with `i∈P_p, j∉P_p` (the conjunction `(∨_{P_p})(∨_{comp})` expands as the disjunction of all cross pairs). A conjunction has exactly one minimal true set; `f_p` has `|P_p|\cdot|\text{comp}|≥2` distinct minimal true sets (the graph is complete bipartite with both sides nonempty, and variables number `n+2≥3`), so `f_p∉ℳ({AND_2})`. A disjunction has only singleton minimal true sets; `f_p`'s are pairs, so `f_p∉ℳ({OR_2})`. Injectivity: from the set of minimal true pairs one recovers the complete bipartite graph on variables `0,…,n+1`, which is connected; its bipartition `{P_p, comp}` is unique, and `0∈P_p`, `1∉P_p` fix the side, so `P_p` and hence `p` are recovered. (4) is the displayed formula. Exact finite checks (`n≤3`, all `2+4+8=14` prefixes, monotonicity, not-conjunction, not-disjunction, construction from `AND_2/OR_2`, and pairwise distinctness) are in lab Part A; Dedekind counts `[2,3,6,20,168]` for `m=0..4` in Part C. The 3-variable fragments with constants `{9,9,20,20}` reproduce W9-A Theorem 3.7; the present construction is its unbounded-arity extension. ∎

**Reading and caution.** The infinite family `{f_p}` supplies infinitely many distinct non-separable `J_sep` witnesses inside the *fixed* closure `ℳ(P_0)` below the fixed top. It does not supply unbounded implementation power (indeed every `f_p ≤ AND_2⊕OR_2`), and it is not itself a temporal construction: `f_p` is a function of the prefix code `p`. Whether a staged carrier using these behaviors is anti-spectator is decided in Theorem 3.5, and the answer is negative for programmable gadgets.

### 3.4 The infinite-rank carrier `B_inf(T)` is a fixed programmable gadget

**Definition 3.5 (infinite-rank monotone carrier `B_inf(T)`) [D].** Let `T⊆{0,1}^{<ω}` be a computable nonempty binary tree (or the W6-D/W7-F random-complement tree). Let `F_T` be the W7-F tree fabric with canonical prefix tables `v_{p↾n}` and the 3-replica block-hardened repair layer (`𝔇_1`: at most one block copy deleted per stage; W7-F §4). Define `B_inf(T)` by adjoining to each finite stage `n≥1` the semantic behavior `β_n(p):=f_{p↾n}` of Theorem 3.4 (with `β_0` the projection `x_0`), computed by the fixed program `G_inf` described below; observed types remain the canonical prefix tables `v_{p↾n}` (or, equivalently, the pair `(v_{p↾n}, ⌜f_{p↾n}⌝)`; including the behavior code preserves the Kolmogorov identity up to `O(1)` because `p↾n` and `⌜f_{p↾n}⌝` are computable from one another). Define `G_inf` as the fixed finite program: read the prefix `p` from the stage record, compute `P_p`, output the truth table of `f_p` by evaluating `(∨_{P_p} x_i)∧(∨_{comp} x_j)`, and attach the 3-replica repair records.

**Theorem 3.6 (exact status of the infinite-rank carrier) [D]/[H]/[E].** For every computable `T` as above:
1. `B_inf(T)` satisfies `Pers`, `Rep^{loc}_{𝔇_1,𝒯}`, `Const_0` with `b=1`, non-vacuous `Max_∞` in bijection with `[T]`, and `J_sep(AND_2,OR_2; β_n)` at every stage `n≥1`.
2. `OG_0^{∀∞∃}(B_inf(T))` iff `GA^{∀∞∃}(F_T)` (equivalently, `Nov` holds on every infinite branch iff the branch is ML-random with positive rate; all other conjuncts are branch-independent).
3. `B_inf(T) = F_T ⊗ G_inf` where `G_inf` is a fixed finite program independent of `T` and stage; hence for every `T` with `GA^{∀∞∃}(F_T)`, `OG_0 ∧ ∀∞J_sep` holds on the gadget-enriched noise carrier `F_T⊗G_inf`.
4. Consequently, against the gadget class `𝒢_prog` (fixed finite programs), `OG_0 ∧ J_sep` fails anti-spectator exclusion: it accepts `F_T⊗G_inf` for all positive-rate `T`. It can exclude `𝒢_fs` (finite-state templates) only because `f_p` has unbounded truth-table size and arity, i.e. by moving to a larger gadget class; the `𝒢_fs`-exclusion is a gadget-class relocation, not an intrinsic anti-spectator property.

*Proof.* (1) `Pers` and `Rep` are inherited from the block-hardened tree fabric; `Const_0` uses the fresh branch bit to extend the prefix and the fixed program to compute `f_p`; `J_sep` is Theorem 3.4(3) at every stage (the prior resources `AND_2,OR_2 ∈ P_0` are the consumer's declared initial resources; each `f_p` is not in either single resource's closure). The exact finite lab verifies monotonicity, non-membership in the AND-only and OR-only clones, construction from `AND_2/OR_2`, injectivity, and restriction coherence for all 14 nodes of the depth-3 toy tree (`12` edges, `8` branch traces; Part D). (2) Observed types are canonical prefix tables, and `K(v_{p↾n}) = K(p↾n)+O(1)` as in W6-D/W7-F; if the behavior code is included in the observed type, the injection and computability of `p↦f_p` and the recovery of `p` from `f_p` (Theorem 3.4) preserve the identity up to `O(1)`. Therefore `Nov` and `OG_0` reduce to `GA(F_T)` exactly as W7-F Prop. 4.4. (3) The computation `p↦f_p` truth table, the prefix table update, and the replica repair are a single computable rule with a fixed finite description independent of `T` and `n`; `G_inf∈𝒢_prog`. (4) Apply the bolt-on observation below (Theorem 3.7) with `G=G_inf`; the non-finite-state nature of `G_inf` only means `G_inf∉𝒢_fs`. If one chose `𝒢=𝒢_fs`, then `B_inf(T)` would not be of the form `F_T⊗G` for `G∈𝒢_fs`, but the noise carriers `F_T⊗G_fs` for finite-state repair/parity gadgets still exist and satisfy `OG_0`, so the predicate would have to reject them while accepting `B_inf(T)`; this is possible only by making `𝒫` depend on the unbounded truth-table/arity property, i.e. by choosing the gadget class to exclude `G_inf`—a definitional relocation. Under the more natural `𝒢_prog` (fixed finite description, unbounded output), no escape occurs. ∎

**Theorem 3.7 (programmable-gadget extension of the W9-A bolt-on no-go) [D]/[H].** Let `X(T)` be a computable tree fabric with canonical prefix types, non-vacuous `Max_∞`, `Pers`, and a branch-uniform local repair `Rep^{loc}` for a damage family `𝔇` (e.g., block-hardened `F_T`). Let `G∈𝒢_prog` be any fixed finite program that adjoins stage auxiliary data/behaviors computed from the prior stage records and fresh symbols, with computable repair, independent of `T`. Let `𝒫` be any predicate on staged carriers that is (i) satisfied by `G`'s auxiliary structure uniformly at every stage (e.g., `J_sep`, a turnover condition, a finite repair-dependence pattern) and (ii) preserved under stagewise product attachment. Then for every computable `T`,
\[
  OG_0^{\forall\infty\exists}(X(T)\otimes G)\wedge \forall^\infty\mathcal{P}(X(T)\otimes G)
  \;\Longleftrightarrow\;
  GA^{\forall\infty\exists}(F_T).
\]
In particular, every fixed finite program template—including infinite-rank semantic closures and unbounded-arity behavior tables—is a programmable gadget and does not defeat the W9-A reduction. This extends W9-A Theorem 5.3(2) from a finite semantic behavior set/finite template to `𝒢_prog`: finiteness of `ℳ(P_0)` was not needed, only a fixed finite description independent of `T`.

*Proof.* The structural conjuncts `Pers`, `Rep`, `Const_0`, `∀∞𝒫` depend only on the fixed program `G` and the branch-uniform tree fabric; `Max_∞` is in bijection with `[T]`; only `Nov` depends on branch incompressibility. Hence `OG_0^{∀∞∃}` holds iff every infinite branch has positive rate and noncomputable trace, which is `GA^{∀∞∃}(F_T)` (W7-F Prop. 4.4/W6-D Thm 3.1). ∎

**Corollary 3.8 (bounded-arity restricted semantics returns to finite rank) [D]/[E].** If the behavior class is restricted to Boolean functions of arity `≤A` over a finite alphabet, then `ℳ(P_0)` is finite, so W9-A Theorem 5.3(1)–(2) applies with its original finite-closure argument (`A=3`: `20` monotone functions, W9-A Thm 3.7; `A=4`: `168` monotone functions; total monotone functions arity `≤3`: `31`; lab Part C). The unbounded-arity construction of Theorem 3.4 therefore cannot be compressed into any finite-arity restricted class; its escape is exactly unbounded rank (which remains a programmable gadget).

---

## 4. Restricted constructor/syntax classes

**Definition 4.1 (syntax class 𝕊 and gadget-closure) [D].** A *constructor/syntax class* `𝕊` is a declared class of admissible stage programs/templates (e.g., arity ≤A; finite-state; bounded record alphabet/layout; no auxiliary lane/record types; a fixed finite grammar with bounded halting-time or bounded recursion depth). Say `𝕊` is **closed under stagewise attachment of `𝒢`** if `X∈𝕊` and `G∈𝒢` implies `X⊗G∈𝕊` (with the declared syntax of `G`). Say `𝕊` **excludes `𝒢`** if no `F_T⊗G` with `G∈𝒢` is in `𝕊`.

**Theorem 4.2 (restricted-syntax dilemma) [D]/[H].** Let `𝒩` be a noise class containing a computable tree family `F_T` with `GA^{∀∞∃}` at some `T` and let `𝒢` be a gadget class containing a `G` satisfying the branch-uniform structural predicate `𝒫` used on an intended witness. Then:
1. If `𝕊` is closed under stagewise attachment of `𝒢` and contains `F_T` for some `T` with `GA^{∀∞∃}`, then `F_T⊗G∈𝕊` for every `G∈𝒢`, and by Theorem 3.7 (or its `𝒢_fs` analogue) `𝒫` holds on `F_T⊗G` whenever the base structural clauses hold; hence `(𝒩,𝒢)`-exclusion (Definition 2.4) fails for every predicate `𝒫` that is satisfiable on a gadget-extended carrier in `𝕊`.
2. If `𝕊` excludes every `F_T⊗G` with `G∈𝒢`, then the universal quantifier in Definition 2.4 is empty on `𝕊` (modulo noise carriers in `𝕊`): an "anti-spectator" predicate can be satisfied by any intended witness in `𝕊` without ever being tested against a noise-gadget comparison object. Such exclusion is syntactic/vacuous, not an organization-theoretic separation.
3. Hence a restricted syntax class can satisfy W9-A Definition 5.2 only by (a) being gadget-closed, in which case the no-go extends and no positive anti-spectator witness exists, or (b) excluding the comparison gadget/noise carriers by fiat, in which case the exclusion carries no extensional content beyond the syntactic restriction itself.

*Proof.* (1) immediate from closure and Theorem 3.7. (2) immediate from Definition 2.4's universal quantifier over `X∈𝒩`, `G∈𝒢` with `X⊗G` in the declared class. (3) dichotomy of (1)/(2). ∎

**Proposition 4.3 (three concrete restricted syntaxes) [D]/[H]/[E].**
1. **Bounded arity `≤A`.** Finite `ℳ(P_0)` of monotone functions (`A=3`: 20 with constants; `A=4`: 168; `A=2`: 6; lab exact). W9-A finite-closure no-go and `Nov` pairwise-distinct-type pigeonhole apply (only finitely many types); no infinite carrier with pairwise distinct types.
2. **Finite-state stage constructor with a fixed finite record alphabet and bounded per-stage output.** The set of possible observed stage records is finite (or bounded per stage by a finite-state output alphabet), so an infinite history cannot have pairwise non-equivalent types by pigeonhole; `Nov` fails (W9-A Prop 4.1 / W7-F); no positive witness.
3. **No-auxiliary-lane syntax on the canonical tree fabric.** If the syntax forbids auxiliary per-stage record blocks/lanes and the observed type is the canonical prefix table (no redundancy added to the type), then deleting the newest port event leaves a survivor shared by the two children; no deterministic local repair restores both target types (W7-F Prop. 3.1(2)); `Rep^{loc}` fails for the non-vacuous single-event damage family. If redundancy is added *inside* the observed type, that is a type recoding (W8-A Prop. 1.2-style), i.e. the forbidden gadget has merely been renamed as part of the type; this is an encoding-relative move, not an intrinsic syntax restriction. Exact finite support: the 2-of-3 parity/full-stage ambiguity and the block-repair counts are inherited from W9-A/W8-A `[I]`; the bounded-arity counts are computed in lab Part C.
4. **Unbounded arity with a fixed program.** Falls under `𝒢_prog` and Theorem 3.7; not anti-spectator. Thus none of the natural restricted syntaxes produces a non-vacuous anti-spectator witness: the only syntax that excludes `G_inf` is one that forbids unbounded-output programs (but that also excludes `B_inf`, returning to finite type sets) or forbids auxiliary lanes (which removes the repair witness or relocates redundancy into the type). ∎

**Reading.** Restricted syntax is thus not an independent escape route: it either imposes a finite closure (W9-A no-go) or finite type set (`Nov` fails), or it excludes the gadget by an ad hoc syntactic condition whose exclusion is vacuous. A genuinely principled syntax class would need an independent justification of why the restricted class is the class of admissible worlds; nothing in the W7-F/W8-A/W9-A data supplies one. This matches W9-A's escape-route 3 caution `[I]`.

---

## 5. Non-effective/external primitives: oracle, stream, unbounded supply

### 5.1 Relativized effectiveness and the failure of the W7-F trilemma legs

**Definition 5.1 (O-effectivity and relativized criteria) [D].** For an oracle `O⊆ℕ`, a carrier is `O`-effective if `T` and the constructor `Φ`, type map `τ`, observation `Obs`, restriction maps, and repair `ρ` are computable by Turing machines with oracle `O`; `K^O` is prefix Kolmogorov complexity relative to `O`; `Nov^O` replaces `¬Comp` by `O`-noncomputability (no `O`-computable enumerator of the type sequence) and `ι^O` by `K^O` rate. `R_eff` is the case `O=∅`. Write `OG_0^O` and `GA^O` for the criterion `OG_0` and the tree predicate `GA` with all effective/observation/repair data interpreted `O`-relativistically (`Nov^O`, `ι^O`, `K^O`). Unqualified `Nov`, `OG_0` and `GA` always mean the original W7-F unrelativized effective-data predicates (`O=∅`), which are defined only when the datum `T,τ,Φ,ρ` is finite-program effective; a *stream datum* `T_R` with noncomputable `R` is by definition outside `R_eff`.

**Theorem 5.2 (relativized greedy no-go and oracle-stream failure) [D]/[H].**
1. **Relativized W7-F Thm 5.2.** If `T` is `O`-computable (or `O`-c.e.) and `TotCont(T)` holds, the greedy least-child branch `p` is `O`-computable, its trace `n↦τ(p↾n)` is `O`-computable, and `K^O(T_n) ≤ K^O(n)+O(1)=o(n)`; hence `ι^O(p)=0`, `Comp^O` holds, and no `O`-effective conflict-robust `Nov^O` can hold. The proof is W7-F Thm 5.2 verbatim with `O`-decidability in the greedy step and `K^O` in the complexity bound.
2. **Failure with a noncomputable oracle/stream.** Let `O=R∈2^ω` be Martin–Löf random, and let `T_R={R↾n:n∈ω}` be the single-branch tree (an `R`-computable tree). Then `T_R` is `O`-computable and `TotCont(T_R)` holds (every node has a unique child). As an external-stream datum, the branch `R` is not computable, unrelativized `K(R↾n)≥n−c`, `ι=1`, and no total computable function enumerates the type sequence `v_{R↾n}`; hence the **unrelativized** `Nov` (and unrelativized `OG_0` with the 3-replica block repair) holds on this stream datum. This datum is NOT in `R_eff` (its tree/observation is supplied by the oracle/stream, not by a finite program), so the original unrelativized W7-F `TotCont ∧ Nov` no-go, whose hypothesis is computability of `T`, is not contradicted: it applies only to effective data. Relativized to `O=R`, `T_R` is `O`-effective and its trace is `O`-computable (`K^O(T_n)=O(1)`), so `Nov^O` fails and the `O`-relativized criterion `OG_0^O` does not hold; Theorem 5.2(1) is consistent with `R` being noncomputable. Thus the external stream breaks only the effectiveness legs, not the relativized no-go.
3. **Relative gadget no-go persists.** For fixed `O` and any `O`-computable tree `T`, attaching an `O`-programmed gadget `G^O∈𝒢_prog^O` (e.g., block hardening or `B_inf`) gives
   \[
     OG_0^{O}(X^O(T)\otimes G^O) \wedge \mathcal P \;\Longleftrightarrow\; GA^{O}(F_T),
   \]
   where `GA^O` is the `O`-relative positive-rate/noncomputability predicate. The external oracle relativizes the noise class and the complexity notion; it does not create anti-spectator organization. In particular, the single-branch `T_R` witness is literally a stream `R` plus a finite repair gadget—an external stream carrier, not a constructed organization.

*Proof.* (1) is the relativized greedy argument. (2) `T_R` is `O`-computable by deciding membership `σ∈T_R` via comparing `σ` with the first `|σ|` oracle bits; `TotCont` is immediate; the trace types `v_{R↾n}` encode `R↾n`, so unrelativized `K(T_n)=K(R↾n)+O(1)≥n−c` and unrelativized `ι=1`; unrelativized `¬Comp` holds because a computable enumerator would compute `R`; hence unrelativized `Nov`/`OG_0` holds on the stream datum `T_R`, which is outside `R_eff`. Relative to `O=R`, the same trace is `O`-computable (the greedy path is the unique path), so `Comp^O` holds and `Nov^O` fails—consistent with (1). Block repair for at most one copy per block is oracle-free; full-stage deletion would require oracle-dependent repair and is excluded from `𝔇_1` (or allowed only in the `O`-relative repair class—either way it is qualified). (3) is Theorem 3.7 with all computations and complexity relativized to `O`; the branch/`Nov` dependence is again the only `T`-dependent clause, and `GA^O(F_T)` is exactly the condition. ∎

**Corollary 5.3 (external stream does not give anti-spectator) [D].** A pure external stream carrier `X_stream(s)` (single branch supplied by `s`, plus a fixed block repair gadget) satisfies `TotCont` and, when `s` is ML-random, the **unrelativized** `Nov` with `ι=1` as a stream datum outside `R_eff`; relative to `O=s`, its trace is `s`-computable so `Nov^O` fails and `OG_0^O` does not hold. It is the limit case `F_T` of the noise class itself (`T={s↾n}`) with a repair gadget. Any predicate that accepts `X_stream(s)` as organized while rejecting `F_T⊗G` for noise/gadget failures must distinguish the stream from a noise tree by something other than its staged structure and novelty—e.g. a meaningful-regularity or semantic-provenance clause. No such clause is supplied by effectivity alone; this is exactly W10-A's target and W9-A escape route 1, not a W10-B success.

### 5.2 Unbounded external semantic primitives

**Definition 5.4 (external primitive supply `R_ext`) [D].** A staged carrier is in `R_ext` if there is a supplied sequence `(p_n)` (not computed from `P_0` and earlier stage behaviors by protocols in `Π`) such that `p_n∉ℳ(P_0∪{p_0,…,p_{n-1}})` for infinitely many `n` (or `p_n` is declared a new primitive at infinitely many stages). This includes (i) computable preprogrammed towers, (ii) incompressible external primitive streams, and (iii) oracle-supplied task/oracle gates outside `ℳ(P_0)`.

**Theorem 5.5 (external supply is either a tower or a relabeled stream; it does not extend organization) [D]/[H].**
1. **C2 violation and ceiling by declaration.** By Corollary 3.2, once `p_n∉ℳ(P_0∪prior)` is supplied, W9-A's semantic realizability clause (C2) fails by construction at or before that stage. Any strict ascent beyond `ℳ(P_0)` in a `R_ext` carrier is therefore due to the supplied primitive, not to construction from prior organization. If the supply sequence is computable (finite program), the carrier is a preprogrammed tower and `¬Comp`/`Nov` fails (W7-F Prop. 3.3); if the sequence is incompressible, `Nov` may hold with positive rate but the rate is entirely the supply sequence's complexity.
2. **Provenance is not a stagewise structural property.** Suppose a predicate `𝒫` on staged carriers is a function only of the finite stage records, observed types, declared relations (`Pers`, `Rep`, `Joint`, etc.) and structural properties of the rules, and `𝒫` holds on an `R_ext` carrier `W` with supplied primitives `(p_n)`. Construct `W'` with the same stage records and type codes, where the primitives are replaced by tags computed from an external stream `s` with the same code (or the same bit sequence); the finite staged structure is isomorphic, so `𝒫(W')` holds. If `s` is an arbitrary/ML-random stream, `W'` is an external-stream noise carrier (`R_oracle` class, Corollary 5.3). Therefore no purely stagewise structural predicate can separate "externally supplied semantic primitive" from "external stream data with the same record structure": either `𝒫` depends on semantic provenance/meaningfulness (outside the declared stagewise structure, and not established here), or it accepts an external-stream noise carrier and fails anti-spectator exclusion.
3. **Non-effective semantic structure without external supply.** If `𝒮` is non-effective (no computable presentation of `Π`, `⊩`, `β`) but the C2 semantic realizability clause holds from a finite `P_0` with no external primitives, Lemma 3.1 still gives `b_n∈ℳ(P_0)` and `⊕P_0⪰b_n`. Thus non-effectivity alone cannot create unbounded semantic ascent; it can only change the syntactic expressibility or the observer's access (outside the W9-A `C_eff` class), and any strict ascent requires external supply by Corollary 3.2.

*Proof.* (1) Corollary 3.2 plus W7-F Prop. 3.3 for computable towers; ML-random supply gives `K(T_n)≥n−O(1)`. (2) the construction of `W'` preserves all finite record/type observations by hypothesis; the only difference is the provenance/interpretation of `p_n`, which is not a declared stagewise structural property. (3) Lemma 3.1/Corollary 3.2 use only (I1)–(I5) and C2. ∎

**Reading.** `R_ext` is the one regime where the W9-A semantic ceiling is genuinely escaped, but only by *violating* its hypothesis (finite primitives plus semantic realizability); it is not a construction from prior organization and is exactly a tower/stream. This matches W7-F's preprogrammed-tower counterexample and W9-A Theorem 3.3(4)'s failure clause. Non-effectivity without external supply does not escape the ceiling.

---

## 6. Main separation and verdict

### 6.1 The four regimes: exact status

| Regime | Semantic ceiling / top `⊕P_0` | W7-F `TotCont∧Nov` / full-stage no-go | Gadget no-go / anti-spectator | Non-vacuous positive witness? |
|---|---|---|---|---|
| `R_eff` finite program (finite closure or fixed template) | holds (W9-A Thm 3.3; Lemma 3.1) | holds (W7-F Thms 5.2, 5.5, Cor. 5.7) | holds for `𝒢_fs` (W9-A Thm 5.3) and `𝒢_prog` (Thm 3.7) | No (W9-A; Theorem 4.2) |
| `R_rank` infinite rank + fixed computable selector `∈R_eff` | holds (Lemma 3.1; top still finite `⊕P_0`); infinite strict chains below top possible (Prop. 3.3) | holds if carrier effective/tree | fails `𝒢_prog` exclusion: `B_inf(T)=F_T⊗G_inf`, `OG_0∧J_sep ⇔ GA(F_T)` (Thm 3.6); can exclude `𝒢_fs` only by gadget-class relocation | No non-vacuous anti-spectator witness; genuine infinite `J_sep` family but gadget-reducible |
| `R_oracle` external oracle/stream (e.g. ML-random `O`) | holds relative to finite `P_0` (no oracle can beat `⊕P_0`; Lemma 3.1) | unrelativized `TotCont∧Nov` holds only on the external-stream datum `T_R` (outside `R_eff`); relative to `O=R` the trace is `O`-computable so `Nov^O` fails and `TotCont∧Nov^O` is still impossible (Thm 5.2(1)–(2)) | relativized `𝒢_prog^O` no-go: `X^O(T)⊗G^O` reduces to `GA^O(F_T)` (Thm 5.2(3)); stream witness is noise+repair | No; external stream is spectator noise plus repair, not organization |
| `R_syn(𝕊)` restricted syntax | bounded arity/finite state ⇒ finite `ℳ(P_0)`, W9-A no-go; unbounded arity ⇒ `𝒢_prog` case | finite-state/bounded type set fails `Nov`; no-auxiliary canonical tree fails `Rep` | closed under gadgets ⇒ no-go; excludes gadgets ⇒ exclusion vacuous/ad hoc (Thm 4.2) | No natural non-vacuous witness; only syntactic fiat |
| `R_ext` unbounded external semantic primitives | **violated by design** (C2 fails; Cor. 3.2); supplied primitives outside `ℳ(P_0)` | tower: `Nov` fails if computable; stream: unrelativized `Nov` can hold on a stream datum, but `Nov^O` fails relative to `O`; rate is external supply | not distinguishable from external stream by stagewise structure (Thm 5.5(2)); provenance/meaningfulness needed | No anti-spectator witness; external tower/stream |

### 6.2 Main theorem

**Theorem 6.1 (W10-B dichotomy / exact extension-failure) [D]/[H].** For a staged carrier `𝒲` in the declared framework with finite `P_0` and semantic structure `𝒮` satisfying (I1)–(I5):
1. **Extension (ceiling).** If C2 holds for finite `P_0` and `𝒮` satisfies (I1)–(I5), then `β_n∈ℳ(P_0)` and `⊕P_0⪰β_n` for all `n` (Lemma 3.1), whether `ℳ(P_0)` is finite- or infinite-rank, bounded- or unbounded-arity, and effectively or non-effectively presented; this step uses no computability or presentation of `𝒮`. **Extension (gadget reduction).** If in addition the non-novelty stage structure (constructor/selector, observation, repair, joint mapping) is computed by a fixed finite program independent of the branch/tree `T`, and the base tree fabric `F_T` with its observation/repair is an effective datum (e.g. computable `T`), then `𝒲` is a programmable-gadget extension `X(T)⊗G_prog`; consequently unrelativized `OG_0∧Joint` reduces to `GA^{∀∞∃}(F_T)` and fails `(𝒩,𝒢_prog)`-exclusion. Non-effectivity of the *presentation of `ℳ(P_0)`* alone does not impede either step: the ceiling needs only (I1)–(I5)+C2, and the reduction needs only a fixed finite stage program, not an effective presentation of the whole semantic closure. Infinite rank, unrestricted arity and non-effective semantic presentation do **not** by themselves escape the W7-A/W9-A obstruction. What is **not** established here is the gadget reduction for a branch-dependent non-effective stage template whose selector/observation/repair is not a fixed finite program (case (d) below); for such a carrier only the ceiling holds.
2. **Where the obstruction fails exactly.** It fails only in one of the following declared senses, each with a price:
   - **(a) External oracle/stream:** the effectiveness legs of W7-F fail: an external-stream datum `T_R` outside `R_eff` can satisfy unrelativized `TotCont` + `Nov` (Theorem 5.2(2)); relative to `O=R` its trace is `O`-computable so `Nov^O` fails and `OG_0^O` does not hold. The semantic ceiling persists and the relativized gadget no-go holds; the witness is an external stream (noise) plus a fixed repair gadget, not anti-spectator organization.
   - **(b) Restricted syntax excluding gadgets:** the universal gadget-exclusion quantifier becomes vacuous or ad hoc (Theorem 4.2(2)); bounded-arity/finite-state restrictions return to finite closure or fail `Nov`; no natural principled class gives a positive witness.
   - **(c) External semantic primitive supply:** W9-A C2 is violated by design; the carrier is a preprogrammed tower or incompressible external stream, and stagewise structure cannot separate it from an external stream (Theorem 5.5).
   - **(d) Non-effective branch-dependent template outside `R_eff∪R_oracle` with a proved non-gadget invariant:** not constructed here; this is the exact remaining `[O]` class (together with W10-A's meaningful-regularity clause and W9-A escape route 5's alternative notion of anti-spectator).
3. **No free anti-spectator witness.** No non-vacuous anti-spectator organized-generativity witness is constructed in `R_rank`, `R_syn(𝕊)` or `R_oracle`/`R_ext`; every attempted escape either relocates the gadget class, externalizes the novelty source, or vacates the exclusion condition. For computable `T`, the `B_inf(T)` carrier is a genuine non-vacuous witness for unrelativized `OG_0 ∧ ∀∞J_sep` and infinite-rank semantic content, but not anti-spectator.

*Proof.* Combine Lemma 3.1, Theorem 3.6/3.7, Theorem 4.2/Proposition 4.3, Theorem 5.2, Theorem 5.5, and the definitions. ∎

### 6.3 Direct tests against prior no-gos

| Prior result | W10-B test | Verdict |
|---|---|---|
| W7-F Prop. 4.4 (`OG_0(H(T))⇔GA(F_T)`) | `B_inf(T)` (infinite rank) and `F_T⊗G_prog` | survives and extends to `𝒢_prog` (Thm 3.7); infinite rank is a programmable gadget |
| W7-F Thm 5.2 (`TotCont` vs `Nov` in computable trees) | `O`-effective single-branch `T_R` with noncomputable `O=R` | original unrelativized theorem applies only to effective data: `T_R` is an external-stream datum outside `R_eff` satisfying unrelativized `TotCont`+`Nov`; relative to `O=R` the trace is `O`-computable so `Nov^O` fails (Thm 5.2(1)–(2)); effectiveness is the load-bearing hypothesis |
| W7-F Thm 5.5 (full-stage repair vs `Nov`) | full-stage deletion in `O`-effective single-branch carrier; no-auxiliary syntax | Theorem 5.5's effective observationally-Markov hypothesis fails with noncomputable `O` or with only one realized child; natural restricted syntaxes either fail `Rep` or relocate redundancy; no contradiction |
| W8-A Thm 3.5 (`Dep_ρ` bolt-on) | `B_inf(T)` has parity/repair gadget and `J_sep` behavior gadget | same bolt-on shape; extends to programmable gadgets |
| W8-A Thm 4.2 (single-prior oracle non-increase) | `J_sep` with `AND,OR` incomparable and `f_p` not in either closure | joint implementation is real (as W8-A left open), but W9-A ceiling keeps it inside `ℳ(P_0)` and gadget-reducible |
| W9-A Thm 3.3 (finite-primitive ceiling) | infinite-rank `ℳ(P_0)` and non-effective `𝒮` | survives without finiteness/effectivity (Lemma 3.1); only `R_ext` violates C2 |
| W9-A Thm 5.3 (finite closure/fixed template) | `B_inf(T)`, bounded arity, `R_prog` | extends to `𝒢_prog`; bounded arity returns to finite closure; syntax excluding gadget is vacuous |
| W9-A escape routes 2–4 | infinite rank, restricted syntax, non-effective/oracle | no positive anti-spectator witness; exact failures and prices located (Theorem 6.1); routes 1 and 5 remain open |

**What emerged vs what was supplied.** *Supplied:* the semantic structures (`ℕ∪{⊤}`, unbounded-arity monotone functions), `P_0={AND_2,OR_2}`, the cut formula `f_p`, the tree `T`, the block repair, the gadget classes `𝒢_fs/𝒢_prog/𝒢_prog^O`, the syntax class `𝕊`, the oracle `O`, the stream and primitive supply. *Derived:* the ceiling persistence (Lemma 3.1), the abstract infinite-rank model's exact properties (Prop. 3.3), the infinite `J_sep` family and injectivity (Thm 3.4), the exact reduction of `B_inf(T)` to `GA` and gadget status (Thm 3.6/3.7), the syntax dilemma (Thm 4.2), the relativized no-go and its failure (Thm 5.2), the external-supply non-separation (Thm 5.5), and the dichotomy (Thm 6.1). *Not established:* any physical/spacetime/quantum-gravity/curvature/dimension/agency/selection claim; any encoding-free organization predicate; any positive anti-spectator witness; any non-effective branch-dependent template outside `R_eff∪R_oracle`; any resolution of W7-F's meaningful-regularity problem.

**Relation to `DIRECTION.md`.** The note starts from operational distinctions (behaviors, protocols, black boxes, resources, damage, observation), not from a supplied clock/metric/lattice/physical substrate; it separates supply, realization and representation (semantic preorder vs computability/oracle vs syntactic class vs observed trace); it distinguishes finite-program effectiveness, external oracle/stream, unbounded closure, restricted syntax and external primitive supply with exact definitions; and it records boundary results and open escape routes rather than claiming completion. No low-diameter/dimension or physical claim is made.

---

## 7. Evidence and lab

### 7.1 Primary external source read in this pass `[P]`

1. **M. Thomas and H. Vollmer, "Complexity of Non-Monotonic Logics," *Bulletin of the EATCS* 102 (October 2010), pp. 53–82 (arXiv:1009.1990).** PDF fetched from `https://www.uni-ulm.de/fileadmin/website_uni_ulm/iui.inst.190/Mitarbeiter/toran/beatcs/column102.pdf` (32 PDF pages; journal pp. 53–82). Read in this pass: §2 "Post's Lattice", PDF p. 2 (journal p. 54): *"In 1941, Post showed that the sets of Boolean functions closed under projections and arbitrary composition, called clones, form a lattice containing only countably infinite such closed sets, and he identified a finite base for each of them [55]."*; PDF p. 3 (journal p. 55): definition of clone as closed under projections and arbitrary composition, `[B]` the smallest clone containing `B`, `B` a base; PDF p. 4 (journal p. 56): Table 1 "List of all clones with definition and bases": `M` monotone base `{x∧y,x∨y,0,1}`, `M_2=M∩R_2` base `{x∧y,x∨y}`, `E` constant or conjunction base `{x∧y,0,1}`, `V` constant or disjunction base `{x∨y,0,1}`, `D_2=D∩M` base `{(x∧y)∨(x∧z)∨(y∧z)}`, and the infinite families `S^n_0,S^n_1` etc. Used only for: clones are countably infinite with finite bases; the `M,M_2,E,V,D_2` rows identify the finite 3-variable fragments matching W9-A Theorem 3.7 and our bounded-arity table. The original Post 1941 paper was not read; W9-A's verified primary ledger for it is inherited `[I]`. We make no claim about whether Post's lattice has infinite ascending or descending chains beyond the primary statement above; the abstract model of Proposition 3.3 is an (I1)–(I5) semantic structure, not a Boolean clone, and demonstrates that (I1)–(I5) alone do not force a finite-rank/ACC lattice.

**Search record.** External searches run in this pass (snippets were leads only; the fetched BECTS primary source above is the only external text relied upon): `web_search` "Post's lattice Boolean clones countably infinite ascending chains clones generated by majority Dedekind numbers"; `web_search` "\"Post's lattice\" \"infinite\" chains Boolean clones ascending descending"; `web_search` "Boolean clones Post lattice every clone finitely generated no infinite ascending chain proof survey"; `web_search` "relativized computability oracle Martin-Löf randomness computable relative to oracle theorem". Search snippets on relativized Martin–Löf randomness were mutually inconsistent and were **not** used; the elementary relativization facts needed in Theorem 5.2 are proved directly (greedy path with oracle, `K^O` bound, and if `O=R` is ML-random then `R` is not computable, since a computable enumerator would give a computable path). No priority/novelty claim is made for clones, Post's lattice, Dedekind numbers, oracle computability, or Kolmogorov complexity.

### 7.2 Lab evidence `[E]`

Lab directory: `experiments/computation_as_spacetime/wave10/W10_B_infinite_rank/`.

Files created:
- `w10b_lab.py` — deterministic stdlib producer; writes `results.json`.
- `check_w10b.py` — independent checker (does not import producer); `87` independent checks.
- `tests/test_w10b_lab.py` — independent unittests; `6` tests.
- `results.json` — exact output.
- `README.md` — scope, commands, hashes.

Commands (run from the lab directory):
```bash
cd experiments/computation_as_spacetime/wave10/W10_B_infinite_rank
python3 w10b_lab.py results.json
python3 check_w10b.py results.json
python3 -m unittest discover -s tests -v
PYTHONHASHSEED=1 python3 w10b_lab.py r1.json
PYTHONHASHSEED=2 python3 w10b_lab.py r2.json
cmp -s r1.json results.json && cmp -s r2.json results.json
sha256sum results.json
```
Observed:
- `w10b_lab.py`: `checks: 114/114`, `all_checks_pass: True`.
- `check_w10b.py`: `ALL CHECKS PASSED (87 independent checks)`.
- unittests: `Ran 6 tests ... OK`.
- deterministic: two `PYTHONHASHSEED` runs byte-identical to `results.json`.
- `results.json` SHA-256: `51b0352ce981268d7baefa68b94f57b91fcc01110972deca5851dcd0a1bed015`.

What is computed `[E]`:
- **Part A (unbounded-arity cut functions).** For `n=1,2,3` and all `2^n` prefixes (`2+4+8=14`), `f_p` truth tables: monotone, not a positive conjunction, not a positive disjunction, equal to the explicit `AND_2/OR_2` construction, injective on prefixes of each length, and distinct across arities. `AND_2,OR_2` truth tables are incomparable w.r.t. the AND-only/OR-only clones.
- **Part B (abstract infinite-rank model).** Domain `{0,…,6,⊤}` (`N=6`, `TOP=7`), all `256` subsets enumerated: (I1), (I2), (I3) for pairs, (I4) for max/product, finitarity on the finite segment, `ℳ({⊤})` is all `8` elements, `0≺1≺…≺6≺⊤`, and `0` incomparable ordered pairs.
- **Part C (bounded arity).** Exact monotone function counts (Dedekind numbers) `[2,3,6,20,168]` for `m=0..4`; monotone functions of arity `≤3` total `2+3+6+20=31`; arity-2 monotone functions (`6`) exclude the two stage-1 cut functions (arity `3`) — illustrating that a bounded-arity syntax class excludes the unbounded-rank witness by its type-arity restriction.
- **Part D (depth-3 `B_inf` toy carrier).** All `14` nonroot nodes of the full depth-3 binary tree: `f_p` monotone, not conjunction/disjunction, constructed from `AND_2/OR_2`; all `14` behavior codes `(arity, truth table)` distinct; restriction fixing the newest variable to `0` is coherent on all `12` tree edges; the `8` branch behavior traces are distinct.
- **Part E (total-continuation census).** All `676` downward-closed binary trees of depth `≤3` enumerated; `624` are total up to depth-2 (every node of depth `<2` has a child); the greedy least-child path reaches depth-2 in all `624` (`0` violations); `15` single-path trees (`()` plus all paths of length `1,2,3`) satisfy total-continuation up to their boundary and are the finite analogue of an external stream; the finite analogue illustrates that a noncomputable stream can pick a single path—the relativized theorem is symbolic.

**Not computed.** `K`, `ι`, Martin–Löf randomness, `K^O`, infinite branches, `GA`, `Nov`, `OG_0`, `OG^{joint}`, the reduction `OG_0(B_inf(T))⇔GA(F_T)`, W7-F Thm 5.2/5.5, W8-A/W9-A reductions, the full infinite-rank semantic structure, and the oracle/stream theorems. These are hand proofs or inherited results `[I]`. The lab certifies finite combinatorial facts only; bounded enumerations are not promoted to all-parameter claims.

---

## 8. Failures, limits, open problems

1. **No positive anti-spectator witness.** `B_inf(T)` is a genuine infinite-rank `OG_0 ∧ ∀∞J_sep` carrier but reduces to `GA(F_T)` and is `F_T⊗G_inf` with a fixed finite program; it fails `(𝒩,𝒢_prog)`-exclusion. `R_oracle`/`R_ext` carriers are external-stream/tower carriers. No non-vacuous anti-spectator organized-generativity witness is constructed.
2. **Gadget-class relativity is explicit and unavoidable in the statement.** Against `𝒢_fs` (probably the literal reading of W9-A's finite template), `B_inf(T)` is not itself a finite-state gadget, so one could define a predicate that accepts it and rejects `F_T⊗G_fs`; but that predicate merely excludes `𝒢_fs` by type arity/truth-table size while accepting `𝒢_prog`. We state this as a gadget-class relocation, not a solution. If the intended anti-spectator class is `𝒢_fs` only, the conclusion is: infinite rank defeats *that* class but not programmable gadgets; whether `𝒢_fs` or `𝒢_prog` is the right class is a modeling decision requiring justification (not supplied here).
3. **Restricted syntax is unresolved beyond the dilemma.** Theorem 4.2 shows closure gives no-go and exclusion gives vacuous/ad hoc exclusion, but does not classify every conceivable syntactic class; a principled restricted class with an independent world-admissibility justification could still be proposed. Proposition 4.3 only covers bounded arity, finite-state, no-auxiliary and unbounded-arity fixed-program cases.
4. **Non-effectivity without oracle/stream.** Lemma 3.1 covers the semantic ceiling for arbitrary (even non-effectively presented) `𝒮` under C2; the gadget reduction in Theorem 6.1(1) needs only a fixed finite stage program, not an effective presentation of `ℳ(P_0)`. But W7-F Thm 5.2/5.5 are not proved for arbitrary non-effective trees/templates in general. A branch-dependent non-effective *stage template* (selector/observation/repair not a fixed finite program) with C2 and a proved non-gadget invariant remains `[O]`; it is the exact class not covered by Theorem 6.1(2)(a)–(c).
5. **Oracles/streams and ML-randomness.** Theorem 5.2 uses the standard relativized greedy argument and the unrelativized fact that an ML-random real is noncomputable (`K(R↾n)≥n−c`). It does not claim any specific oracle/randomness result beyond those elementary facts; search snippets on relativized ML-randomness were unreliable and were not used. The single-branch witness `T_R` with `O=R` is idealized (noncomputable oracle); no effective construction of such an oracle is claimed. `T_R` satisfies unrelativized `Nov`/`OG_0` only as a stream datum outside `R_eff`; relative to `O=R`, `Nov^O` fails.
6. **External primitive supply non-separation.** Theorem 5.5(2) says stagewise structural predicates cannot distinguish supplied semantic primitives from external stream data with the same records; this is a statement about the declared structural language. A predicate that explicitly requires `p_n∉ℳ(prior)` *can* distinguish supply from construction-by-closure, but then it accepts external supply by definition and is not an organization criterion; a meaningfulness/provenance predicate lies outside this lane.
7. **What would count as failure for this lane.** Showing that the W9-A ceiling fails for some infinite-rank or non-effective semantic structure satisfying (I1)–(I5) and finite `P_0` with C2 without external primitives (would refute Lemma 3.1); constructing a `𝒢_prog`-excluded anti-spectator carrier in `R_eff`/`R_rank` with `OG_0`/`J_sep` and no external stream (would refute Theorem 6.1(1)); or showing that a natural restricted syntax class, not ad hoc, contains a positive witness satisfying Definition 2.4 (would refute Theorem 4.2's dilemma as a complete classification). None was found.
8. **No physical/quantum-gravity/curvature/dimension/agency/selection claim.** All statements concern finite semantic structures, tree fabrics, monotone Boolean functions, syntactic classes and oracles/streams. No spacetime or physical structure is asserted.

---

## 9. Manifest, commands, residual risks

**Created files (W10-B only; no prior file modified; no commit; no staged files).**
- `notes/computation_as_spacetime/wave10/W10-B_infinite_rank_restricted.md` (this file).
- `experiments/computation_as_spacetime/wave10/W10_B_infinite_rank/w10b_lab.py`.
- `experiments/computation_as_spacetime/wave10/W10_B_infinite_rank/check_w10b.py`.
- `experiments/computation_as_spacetime/wave10/W10_B_infinite_rank/tests/test_w10b_lab.py`.
- `experiments/computation_as_spacetime/wave10/W10_B_infinite_rank/results.json`.
- `experiments/computation_as_spacetime/wave10/W10_B_infinite_rank/README.md`.

**Residual risks.**
1. The conclusion "infinite rank does not escape" depends on the gadget class `𝒢_prog` (fixed finite program with unbounded output). Against `𝒢_fs` strictly, `B_inf(T)` is not a `𝒢_fs` gadget; we explicitly identify that as a gadget-class relocation, and the choice of gadget class needs independent justification.
2. The abstract model `ℕ∪{⊤}` is not a Boolean clone and is used only to separate "infinite ℳ(P_0)" from "unbounded implementation power"; it should not be cited as a claim about Post's lattice chains (we only cite the primary BECTS statement that clones are countably infinite with finite bases).
3. The lab verifies `f_p` and the depth-3 `B_inf` structure exactly; it does not compute Kolmogorov complexity, randomness, infinite branches or oracle theorems. The reductions and `GA`/`Nov` claims are symbolic/inherited.
4. The external-source read covers Thomas–Vollmer §2/Table 1 only; Post 1941 is inherited via W9-A's ledger, not re-read. Search snippets on relativized ML-randomness were inconsistent and were discarded; the relativization facts used are elementary and proved in-line.
5. The notion "external semantic primitive" in Theorem 5.5 is formalized via `p_n∉ℳ(prior)` and is specific to semantic implementation structures; other notions of non-effective primitive/agency are not covered.
6. Overall program: not completed; no intrinsic organized-generativity criterion, no anti-spectator positive witness, no physical spacetime result.

---

*W10-B formalizes four separated regimes—finite-program effectiveness, external oracle/stream, unbounded/infinite-rank semantic closure, and restricted constructor syntax (plus unbounded external semantic primitives)—and proves that the W9-A semantic ceiling is computability- and rank-independent; that unbounded-arity monotone clones give an infinite non-separable `J_sep` family and a genuine infinite-rank `OG_0∧J_sep` carrier that is nevertheless a fixed programmable gadget reducing to `GA(F_T)`; that restricted syntax is caught between gadget-closure (no-go extends) and gadget-exclusion (vacuous/ad hoc); and that a noncomputable oracle/stream breaks the effectiveness legs of the W7-F trilemma only by realizing an external stream (noise plus repair), while the semantic ceiling and relativized gadget no-go persist. No non-vacuous anti-spectator organized-generativity witness is found in these classes; the live targets remain meaningful regularity and a genuinely non-effective branch-dependent semantic template or alternative anti-spectator notion.*
