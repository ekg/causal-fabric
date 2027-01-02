# T10 — Composition-First Resources, Geometry and Generativity

*Wave-5 theory lane T10 (missing Wave-4 lane). Timeboxed pass; only this file created; no commit. Builds on Wave-2 T10 (`T10_composition_first_axioms.md`), Wave-1 D2/H2/H3, Wave-2 ALT-FRAMEWORK-B, Wave-3 T7, Wave-4 T6/T8 and `SYNTHESIS_WAVE4.md`. Labels: **[P]** proved/primary-checked under stated hypotheses, **[D]** derived here, **[B]** boundary/counterexample, **[C]** conditional, **[M]** metadata/search-snippet only, **[O]** open.*

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question (`DIRECTION.md`).** What must a causal fabric possess for coherent, extended, *generative* computation, and given local compositional relationships which global structures are compatible or inevitable? This note asks the narrower missing question: once composition-first carriers (trace monoid, causal category, operad, port algebra) are equipped with explicit bounded-arity, bounded-local-state, bounded-interface and resource axioms, what invariant or counterexample follows, and what remains underivable without order/acyclicity/terminal/freeness axioms?
2. **Alternatives and assumptions held open.** Four distinct carriers are kept separate: trace monoids (single history, supplied dependence `D`); causal categories (`caucat`; type-level partial tensor and connectedness); operads (operations and substitution; tree topology only in free/derived presentations); port algebras (graphs modulo join/closure; presentation-dependent). Resource tuple `(q,a,K,B)`: `q` finite alphabet/type/generator budget, `a` bounded arity/ports, `K` bounded number of interface types, `B` bounded local state. No metric, dimension, lattice, clock, topology, or physical/quantum-gravity claim is assumed.
3. **What counts as advance / boundary / failure.** Advance: an exact conditional composition-first invariant with a proof (trace width and interval-growth collapse under finite alphabet and reflexive dependence) and exact locality-radius lower bounds for bounded-arity port/operad presentations. Boundary: bounded resources do not force geometry or generativity; explicit counterexamples when the reflexivity/acyclicity/freeness/terminal hypotheses are removed. Failure: presenting a bounded-degree growth bound as emergent dimension, or a finite-cardinality type bound as generativity, or a presentation invariant as an invariant of a port-algebra element.
4. **How this avoids proxy progress.** The note does not count theorems, labs, Lean constants or checklist items. It states one sharp positive invariant, two sharp counterexample pairs, and an exact list of axioms that cannot be omitted. No new lab or formalization is claimed.
5. **Unresolved / redirection.** No asymptotic geometry theorem for caucat event presentations, no separator theorem from trace width (only cover-degree/locality bounds), no non-trivial operational generativity predicate, no conflict inside a trace monoid. These are recorded as `[O]`; the trace invariant is a *negative* constraint on what a trace-presented world can look like, not a derivation of spacetime.

---

## 1. Resource-bounded composition-first axioms

| Carrier | Primitive | Added resource axioms (this note) | Derived object | Boundary if removed |
|---|---|---|---|---|
| **Trace monoid** | finite `Σ`, symmetric irreflexive independence `I`, words modulo commutation | (T1) `|Σ| ≤ q`; (T2) reflexive symmetric dependence `D=(Σ×Σ)\I`; (T3) finite word `w` with positions as occurrence tokens (supplies acyclic order) | trace poset `P(w)` on positions, `i<_D j` iff `i<j` and `(a_i,a_j)∈D` | reflexive `D` dropped ⇒ q=1 antichain of size n; acyclicity dropped ⇒ cyclic "order" |
| **Caucat** | symmetric strict partial monoidal category, terminal unit `I`, tensor iff both hom-sets disconnected, every object has a state | (C1) `≤K` non-unit isomorphism classes; (C2) asymmetry (C5) and transitivity (C6) of connectedness; (C3) free/faithful or history-retaining diagram presentation for occurrences, arity `≤a` | type order `A≺B` on *distinct isomorphism classes*; diagram event poset only after (C3) | drop (C5) ⇒ intertwined 2-cycle; drop (C6) ⇒ non-transitive 3-loop; drop terminal unit/partiality ⇒ FdHilb/Mix> collapse; drop (C3) ⇒ event order presentation-relative |
| **Operad** | colours, operations, associative symmetric substitution | (O1) finite signature with `≤q` labels; (O2) max arity `≤a`; (O3) use the **free** operad (terms are rooted trees) or retain trees via dendroidal history | rooted labelled tree; height `h`, internal-node count `n` | quotient operad erases parenthesization; cycles/feedback outside free operad; unbounded arity trivializes locality |
| **Port algebra** | operations with finite port profiles, join `∘`, closure `cl` | (P1) finite generator set `|G|≤q`; (P2) every generator has `≤a` ports; (P3) a chosen connected graph presentation with max port-incidence degree `≤a` | finite multigraph presentation; event = vertex of chosen presentation | unbounded arity represents every finite topology (ALT B Prop. 3); `e²=e` identifies 1- and 2-vertex presentations |

These are declarations, not derivations. In particular, the graph presentation in (P3), the word in (T3), the free tree in (O3) and the diagram/carving in (C3) are supplied history presentations; the literature warning is exact (Wave-2 T10 §1–3; `SYNTHESIS_WAVE4.md` §11.17–22).

---

## 2. Theorem 1 — Trace width and interval-growth invariant `[P/D]`

**Setup.** Let `Σ` be finite with `|Σ|=q`, `I⊆Σ×Σ` symmetric and irreflexive, `D=(Σ×Σ)\I` (hence reflexive), and `w=a_1…a_n` a finite word. Let `P(w)` be the labelled trace poset on occurrence positions `{1,…,n}`: `i≺j` iff `i<j` and `(a_i,a_j)∈D`, transitively closed. (The word positions already supply the acyclic strict order; this is T10.1's trace–poset correspondence.) Write `width(P)` for maximum antichain size and `height(P)` for maximum chain size.

**Theorem 1.** For every word `w` over `(Σ,I)`:

1. **Width bound.** `width(P(w)) ≤ q`. Consequently, for every finite order interval `J=[x,y]` of `P(w)` with `N=|J|` and longest chain length `ℓ=height(J)`,
   \[
   \ell \le N \le q\,\ell .
   \]
   Hence, whenever an interval family has unbounded `ℓ`, the interval-growth ratio satisfies
   \[
   1 \le \frac{\log N}{\log \ell} \le 1+\frac{\log q}{\log\ell}\longrightarrow 1,
   \]
   so the interval-growth dimension `d_int = lim log N / log ℓ` (D2 §1.2) is **1** for every infinite/unbounded interval family in a finite-alphabet trace.

2. **Local radius and cover degree.** In the Hasse (cover) graph of any interval `J=[x,y]` with `x<y`, every element has at most `q` immediate predecessors and at most `q` immediate successors, hence maximum degree at most `2q`. If `J` has `N` elements and `r` is the cover-graph radius seen from a vertex, then for `q≥2`
   \[
   N \le 1+2q\sum_{i=0}^{r-1}(2q-1)^i=1+2q\,\frac{(2q-1)^r-1}{2q-2},
   \]
   so `r ≥ log_{2q-1}\!\bigl(1+\tfrac{(2q-2)(N-1)}{2q}\bigr)`. For `q=1` the cover graph has degree `≤2` and `r ≥ (N-1)/2`.

3. **Sharpness and failure without reflexivity/acyclicity.** The bounds are sharp in the stated class: `q=1` with `D={(a,a)}` gives a chain (`N=ℓ`, width `1`, `d_int=1`); a `q`-letter word with all distinct letters mutually independent gives an antichain of size `q` (width exactly `q`). If one instead allows same-letter independence (i.e. takes `I` reflexive, or drops the reflexive self-dependence in `D`), then `q=1`, word `a^n` has `P(w)` an antichain of size `n`: width `n`, height `1`, `N≤qℓ` fails, and trace equivalence identifies histories differing only in order. Thus the trace invariant depends on **both** the finite alphabet and the irreflexivity of `I` (reflexivity of `D`); it is not a consequence of composition alone.

**Proof.**
(1) Suppose `A⊆P(w)` is an antichain. If two occurrences `i<j` carried the same letter `a`, then `(a,a)∈D` because `I` is irreflexive, so `i≺j` and they are comparable—a contradiction. Hence labels on `A` are injective into `Σ`, so `|A|≤q`. Width is monotone under taking subposets, so every interval `J` has width `≤q`. By Dilworth's theorem, `J` is a union of `m≤q` chains; each chain has at most `height(J)=ℓ` elements, so `N≤qℓ`; and a longest chain gives `ℓ≤N`. The growth ratio follows by taking logarithms.
(2) Immediate predecessors of any element form an antichain: if `u≺v` and both were immediate predecessors of `z`, then `u≺v≺z` would prevent `u` covering `z`. Hence there are `≤q`; dually `≤q` immediate successors. Maximum cover-graph degree is therefore `≤2q` (and `≤2` when `q=1` because there is only one chain). A ball of radius `r` in a graph of maximum degree `Δ=2q` has at most `1+Δ∑_{i=0}^{r-1}(Δ-1)^i` vertices; requiring this to cover the connected interval `J` (the cover graph of an interval is connected: each element lies on a maximal chain from `x` to `y`) gives the stated lower bound. For `q=1`, `Δ=2`, the bound is `1+2r`.
(3) Direct check. ∎

**Consequences.** `[D]` Under a finite local alphabet, a *single trace history* cannot have unbounded concurrency width, and its order-interval growth exponent is pinned to `1`; this is a genuine composition-first conditional invariant, independent of any supplied metric and unlifted by changing word length. It is also a severe limitation: a trace is one history with no conflict, branching, or rewriting, and a finite-alphabet trace cannot represent a `d>1` Minkowski-like interval-growth profile (which requires unbounded antichains/width; cf. D2 §2.4, where sprinklings have `d_int=d`). `[O]` A separator theorem for width-`q` trace cover graphs is not proved here; bounded width alone is not claimed to bound treewidth or balanced separators. `[B]` The result does **not** say finite-alphabet traces force low spatial dimension—`d_int=1` is an order-interval exponent for a single history, not a necessary geometry of computation.

---

## 3. Theorem 2 — Bounded-arity locality radius for ports/operads and a matched counterexample pair `[D/B]`

### 3.1 Port presentations

**Axioms (P1)–(P3) of §1.** Let `G_pres=(V,E)` be a connected graph presentation of a closed port-algebra history with `n=|V|` event vertices, each vertex carrying an operation with at most `a` ports; each port is matched to one edge half-edge or boundary leg, so vertex degree (with a self-loop counted twice) is `≤a`.

**Proposition 2.1 (radius–size lower bound).** If `a≥2` and `G_pres` is connected, then for every vertex `v`,
\[
|B(v,r)|\le 1+a\sum_{i=0}^{r-1}(a-1)^i=1+a\frac{(a-1)^r-1}{a-2}\quad(a\ge3),
\qquad |B(v,r)|\le 1+2r\quad(a=2),
\]
so any connected `n`-vertex presentation satisfies
\[
\operatorname{diam}(G_pres)\ge r_a(n):=\log_{a-1}\!\Bigl(1+\frac{a-2}{a}(n-1)\Bigr)\quad(a\ge3),
\qquad \operatorname{diam}\ge \lfloor n/2\rfloor\quad(a=2).
\]
For `a=1`, connected `n≤2`. In particular, bounded arity and finite generators force **unbounded radius for unbounded event count**; no connected bounded-arity port presentation of unbounded size has bounded locality radius. `[P/D]` (elementary Moore bound; the same bounded-degree locality logic underlies the LOCAL model, Linial 1992 Thm 2.1 p. 195.)

**Boundary / non-forcing.**
- `[B]` Presentation dependence: in a two-port algebra with `e²=e`, closing `e` at one vertex and joining two copies of `e` then closing give the same closed element (ALT B §2.1). Hence degree, diameter, radius, interval growth and separator profile are properties of the chosen presentation, **not** invariants of the port-algebra element; (P3) must be retained as explicit history structure (free/faithful presentation or retained graph history).
- `[B]` No geometry is selected by `(q,a)`: with finite generators and `a=4`, the same resource budget admits a 6×6 torus, a 4-regular random/rewired fabric, and a 4-regular tree. Wave-4 T6/R3 records matched `b=1, Δ=4, N=36` families with different radius/doubling/separator profiles (torus radius 6 vs random/rewired 4; ball `r=2` 13 vs 14.5–15.7; separators path/cycle/tree 1/2/1) under one symmetric rule. Bounded arity gives only the radius lower bound above, not a dimension or topology. Unbounded arity is worse: every finite graph topology is representable in a rootless port algebra (ALT B Prop. 3), so bounded arity is load-bearing but still insufficient.

### 3.2 Free-operad terms

**Axioms (O1)–(O3).** Let `T` be a rooted tree term of the free operad on a finite signature whose operations have arity `≤a`, with `n` internal nodes (operation occurrences) and height `h` (maximum number of internal nodes on a root-to-leaf path).

**Proposition 2.2 (tree height–size tradeoff).** If `a≥2`, then
\[
n\le \sum_{i=0}^{h-1}a^i=\frac{a^h-1}{a-1},
\qquad\text{hence}\qquad
h\ge \log_a\bigl((a-1)n+1\bigr).
\]
A unary chain (if a unary operation is present) attains `h=n`; a full `a`-ary tree attains the lower bound up to `+1`.

**Counterexample pair `[B]`.** Take one binary operation and one unary operation as the finite signature (`q=2` labels, arity bound `a=2`). The unary chain of `n` operations and the full binary tree of `n` internal binary nodes are both lawful free-operad terms with the same resource budget. The chain has height `n`, diameter `n`; the binary tree has height `⌈log_2(n+1)⌉` and exponentially growing subtrees. Thus bounded arity + finite local labels permits both a linear-depth and a logarithmic-depth causal profile; no dimension, hyperbolicity constant or growth exponent is forced. `[B]` In a quotient operad, associativity identifies tree parenthesizations, so height is lost; retaining height requires the free operad or dendroidal/history structure (T10 §3.2 O8). `[O]` Compatibility of an operadic tree height with a persistent-organization task is not established.

---

## 4. Theorem 3 — Caucat type-order ceiling and the exact extra axioms `[P/D/B]`

**Setup.** A causal category (caucat) is a symmetric strict partial monoidal category with terminal tensor unit `I`, whose tensor `A⊗B` exists iff `C(A,B)` and `C(B,A)` are disconnected (all morphisms factor through `I`), and every object has at least one state `I→A` (Coecke–Lal Def. 31, pp. 26–27). A morphism is *connected* if not disconnected; define `A≺B` iff `A≠B` and `C(A,B)` contains a connected morphism. Add axioms (C5) asymmetry for distinct objects and (C6) transitivity (T10.2), plus type budget (C1).

**Theorem 3.** Assume (C5) and (C6). Then:
1. `≺` is a strict partial order on distinct non-unit isomorphism classes (`|C|_nonunit≤K`), with every chain and every order interval having at most `K` elements. Consequently no unbounded interval-growth dimension, local radius, or separator profile is definable from the type order alone; the type-level "geometry" is a finite poset ceiling.
2. Every non-unit object `A` has a self-loop `C(A,A)` connected (if `A⊗A` existed, `1_A` would be disconnected and terminality would force `A≅I`; Coecke–Lal Prop. 38), and isomorphic non-unit objects cannot be causally ordered or space-like separated (Prop. 36). Repeated occurrences of one non-unit type therefore collapse at the type level; an event-level poset exists only in a chosen string diagram/carving.
3. For any finite acyclic string diagram over a caucat with boxes labelled by atomic events and no compact/traced feedback, reachability on boxes is a strict partial order; it descends to the morphism only in a free/faithful presentation (or with retained history). In a category with extra equations (terminal unit, compact/dagger, trace), connected composites can equal disconnected morphisms (Coecke–Lal Cor. 19), so the box order is presentation-relative (T10.3(4)).

**Proof.** (1) Irreflexivity on distinct objects is definitional; (C5) gives asymmetry; (C6) gives transitivity as in T10.2. A strict partial order on `≤K` types has chains/intervals of size `≤K`. (2) Coecke–Lal Prop. 36, 38; identical types cannot supply distinct order elements. (3) T10.3; acyclicity of the diagram is the hypothesis that makes reachability a strict order; equations can identify diagrams with different box orders. ∎

**Necessity of the omitted axioms (witnesses).**
- Drop **terminal unit**: d`agger-compact `FdHilb` has many effects and post-selected signaling; terminality is what makes effects unique/local states well-defined (T10 §2.2; Coecke–Lal Thm. 17, Props. 39–40).
- Drop **partiality of tensor**: in `Mix>` every pair of objects is connected while tensor exists, so no space-like/temporal distinction exists (Coecke–Lal Ex. 11).
- Drop **(C5)**: a 2-cycle `A↔B` (via the carving construction) has both hom-sets connected; incomparability no longer coincides with space-like separation (intertwined pair; Coecke–Lal Rem. 13).
- Drop **(C6)**: Coecke–Lal Ex. 10 is a 3-loop `A→B→C→A` with connected composites disconnected, so `A≺B`, `B≺C` but not `A≺C`.
- Drop **acyclicity of the occurrence diagram**: directed cycles or self-loops (ALT B §2.2) yield no temporalization/strict order.
Thus the type-level causal order is genuinely conditional on terminal unit, partial tensor, (C5), (C6), and event-level order additionally on acyclicity plus freedom/history retention.

**Boundary `[B]`.** Finite type budget `K` does not imply finite event structure: a single non-unit type with a connected endomorphism admits string diagrams with arbitrarily many repeated boxes (and arbitrary finite acyclic shapes) under bounded box arity. Hence event-scale locality/geometry is not a function of the caucat axioms; it must be supplied by a carving/graph presentation. No wave-5 claim of emergent dimension from caucats is made.

---

## 5. Generativity under the resource tuple `[C/B]`

**Claim 4 (no composition-first generativity from bounded resources).** Fix `(q,a,K,B)` and any finite-interface operational type notion `τ` factoring through at most `m` ports and alphabet size `q`. Then:
1. **Finite type ceiling.** `|T|≤2^{N_m^2}` with `N_m=∑_{j=0}^{m}q^j` (Wave-4 T2 U1; no uniformity or spatial extent needed). A trace, operad, caucat or port algebra under these budgets cannot exhibit unboundedly many distinct bounded-interface operational types. Unbounded *syntactic* term trees in a free operad/trace word length are not unbounded new operational types.
2. **Finite-volume dynamics.** In a finite deterministic presentation with `q` local states and volume `V`, at most `q^V` global configurations exist; orbits are eventually periodic (`μ+λ≤q^V`), and a finite rule description `L` yields `K(T_n)≤L+2log n+O(1)` and zero algorithmic rate (T2 U0–U2). This bounds configuration/description accumulation, not the historical record of the complete fabric; events remain in the fabric (program mandate).
3. **No internal generativity without extra structure.** None of the four composition-first carriers in §1 has a primitive dynamics, rewriting step, conflict/branching relation, repair or reproduction operation. Trace words are static; free-operad terms are static syntax; port algebras have join/closure only; caucats have composition only. Generativity requires adding a reaction/rewrite rule (bigraphs, CDU surgery, term rewriting) plus a conflict or branching semantics, and then T2 U0–U2 apply unless interface/volume or external stream grows. The only unbounded-`GA` escapes found in Wave 4 are an explicit external incompressible stream with growing interface (T2 U3/C3) or free nondeterministic branch selection (T2 C4 binary tree loophole); both are additional axioms or external selectors, not consequences of composition.

**Boundary `[B]`.** Structural unboundedness is not generativity: Rule 254/110 and von Neumann's constructor produce unbounded structural/constructional history with `GA=0` (T2 C1/C2; T4/E4). Conversely, the C4 uniform binary event tree satisfies unqualified existential `GA` with no oracle, so any negative generativity statement must declare deterministic/actual-history/conflict-robust semantics. `[O]` No composition-first axiom set deriving a non-vacuous sustained-generativity predicate is known; any such proposal must name the intervention semantics, interface/context class, and type syntax (Wave-3 T10 CE6; Wave-4 T1/T2).

---

## 6. What cannot be derived without explicit order / acyclicity / terminal / freeness axioms

| Target | Required extra axiom(s) | What fails if omitted (exact witness) |
|---|---|---|
| Strict causal precedence on occurrences | Acyclic order presentation: trace word positions (T3) or acyclic string diagram; port temporalization orientation; operad rooted tree | Cycles/self-loops (ALT B §2.2); caucat 2-cycles/3-loops; SMC equations reverse/identify box order (Coecke–Lal Cor. 19) |
| Type-level causal order | Terminal unit + partial tensor + (C5) asymmetry + (C6) transitivity | `Mix>` collapse; FdHilb/dagger effects; intertwined 2-cycle; Ex. 10 non-transitive 3-loop |
| Space-like separation | Partial tensor existence (caucat) or incomparability after temporalization (port/trace); no metric | Tensor existence misidentifies temporal/space-like in `Mix>`; orientation reversal flips port order; trace antichain depends on reflexive `D` |
| Interval-growth dimension | Supplied volume/number measure and interval definition; trace requires reflexive `D` and finite alphabet for `N≤qℓ` | Without reflexive `D`, `q=1` antichain has `width n`, `N/ℓ=n`; without a number measure, order alone gives no volume; D2 §3–4 |
| Locality radius / separator profile | Bounded arity/degree + connectedness for radius lower bound; a bandwidth model for separator–communication; graph presentation (not element) | Unbounded arity represents every finite topology (ALT B Prop. 3); `e²=e` collapses presentations; bounded degree alone allows torus/tree/expander with different profiles (T6/R3) |
| Generativity / sustained organization | Dynamics/rewriting + conflict/branching semantics + unbounded interface/volume or external stream/selector; intervention/type syntax | Statis of all four carriers; finite type ceiling `2^{N_m^2}`; finite-state periodicity; C4 loophole makes unqualified existential `GA` true without resources |
| Faithful transfer to arbitrary SMC | Free/faithful presentation or retained history (dendroidal/string-diagram carving) | Non-free equations identify connected/disconnected morphisms; port element presentations differ in event count |

**Geometry verdict.** Under the added bounded-arity/local-state/interface/resource axioms, one gets exact *combinatorial constraints and tradeoffs* (trace width `≤q`, interval-growth `d_int=1`, port/operad radius lower bounds `Ω(log n)`, caucat type-order size `≤K`), but **no metric, dimension, separator profile, manifoldlikeness, Lorentzian signature, or emergent geometry**. Geometry remains supplied, recoverable only from a chosen presentation plus extra metric/density/continuum axioms, or necessary only as a conditional lower-bound tradeoff. This matches Wave-4 T6 U1–U5 and its non-forcing verdict; the new content here is the composition-first invariant/radius package and the precise omission ledger above.

---

## 7. Ledger update (Wave-5 T10)

| Claim | Status | Exact boundary |
|---|---|---|
| Finite-alphabet trace width `≤q` and `N≤qℓ` on every order interval | **[P/D]** | `Σ` finite, `I` irreflexive symmetric, `D` reflexive, word occurrence order; no conflict/branching |
| Trace interval-growth exponent pinned to `1` when unbounded | **[D]** | follows from `N≤qℓ`; for a single history only; no separator claim |
| Trace cover graph degree `≤2q`; locality radius `Ω(log_{2q-1} n)` | **[D]** | connected interval; `q=1` path case `Ω(n)`; cover graph, not spacetime geometry |
| Port presentation max degree `≤a` ⇒ radius `Ω(log_{a-1} n)` | **[P/D]** | (P1)–(P3) declared; presentation-relative (`e²=e` shows non-invariance of the element) |
| Free-operad tree height `≥log_a((a-1)n+1)`; chain vs binary tree counterexample | **[D/B]** | free/rooted tree with arity `≤a`; associativity quotient erases height |
| Caucat type order finite (`≤K` types) under terminal unit, partial tensor, (C5),(C6) | **[P/D]** | type isomorphism classes only; event order needs free/faithful carving |
| Bounded `(q,a,K,B)` gives finite operational types and no generativity | **[C/B]** | T2 U1/U0/U2 plus absence of dynamics; escapes T2 C3/C4 require stream/free branching; generativity semantics declared |
| No geometry/metric/dimension derived from composition + resources | **[B]** | exact omission ledger §6; D2 divergence examples; T6 non-forcing |
| Trace separator profile from width `q` | **[O]** | not proved; no claim |
| Asymptotic caucat event-presentation geometry | **[O]** | not proved; presentation dependence blocks a type-level theorem |

---

## 8. References and evidence status

**Primary sources checked in this pass (search-level / prior verified locators):**
- **V. Diekert and A. Muscholl**, *Trace Theory* (2011), PDF: https://www2.informatik.uni-stuttgart.de/fmi/ti/veroeffentlichungen/pdffiles/DiekertMuscholl2011.pdf. Search-record quote confirms finite alphabet `Σ`, symmetric irreflexive independence `I`, complement `D=(Σ×Σ)\I` symmetric and reflexive; the 2006 IJAC version at https://www2.informatik.uni-stuttgart.de/fmi/ti/veroeffentlichungen/pdffiles/DiekertMuschollIJAC2006.pdf gives the same convention. Exact page not independently read in full; **[M]**. The consequence "same-letter occurrences are dependent" is immediate from `(a,a)∈D` for irreflexive `I`; no theorem number is claimed for the width bound.
- **A. Mazurkiewicz**, *Concurrent Program Schemes and their Interpretations* (1977), DOI 10.7146/dpb.v6i78.7691, p. 1/snippet: independence requires `a≠b`; **[M]**.
- **B. Coecke and R. Lal**, *Causal categories: relativistically interacting processes*, arXiv:1107.6019v1 (2011); *Found. Phys.* 43 (2013) 458–501. Def. 31 (pp. 26–27) confirmed by search snippet at arXiv PDF p. 26; Thm. 17, Thm. 25, Cor. 27, Prop. 36, Prop. 38, Prop. 39, Prop. 40, Ex. 10, Ex. 11, Cor. 19, Def. 43, Rem. 13 and carving are the verified locators recorded in Wave-2 T10 §6 (fetched full text in that pass); **[P]** for those declarations, with the caveat that this pass re-confirmed Def. 31 only at search-snippet level.
- **L. Lamport**, *Time, clocks, and the ordering of events in a distributed system*, Commun. ACM 21(7) (1978) 558–565, §2 (happens-before irreflexive/transitive; concurrent = incomparable); inherited verified locator, **[P/M]**.
- **N. Linial**, *Locality in distributed graph algorithms*, SIAM J. Comput. 21(1) (1992) 193–201; Thm. 2.1 p. 195 (LOCAL model: `t` rounds = radius-`t` ball), via Wave-1 D2 §1.3 and Wave-4 T9 verified list; **[P/M]**.
- **S. Surya**, *The causal set approach to quantum gravity*, Living Rev. Relativ. 22 (2019) 5, arXiv:1903.11544v2, causal-set conditions p. 12, HKMM p. 9, interval ordering fraction/estimators pp. 27–32; via Wave-1 D2 and Wave-2 T10 §6; **[P/M]**.
- **Gupta–Krauthgamer–Lee** doubling and **Dvořák–Norin** separator bounds: locators in Wave-1 D2 §1.1–2.2 (arXiv:1504.04821; FOCS 2003), used only as background for the non-forcing comparison; **[P]** as recorded there, not re-fetched.

**Internal evidence (this repository, read this pass):**
- `notes/computation_as_spacetime/wave2/T10_composition_first_axioms.md` (§1–4: trace/caucat/operad/bigraph primitives; T10.1–T10.3; O1–O10; (C5)/(C6), terminal unit and partiality witnesses).
- `notes/computation_as_spacetime/wave2/ALT_FRAMEWORK_B.md` (§1–2: port algebra, graph presentation, temporalization, `e²=e` presentation equivalence; Prop. 3 every finite topology representable with unbounded arity).
- `notes/computation_as_spacetime/wave1/D2-dimension-separators.md` (§1.1–1.3 growth/doubling/separator/order-interval definitions; §2.2 bounded doubling + degree ⇒ sublinear separators; §3 divergence; §4 agreement conditions).
- `notes/computation_as_spacetime/wave3/T7_factorization_invariants.md` (Thm A bounded-arity parity invariants `ord=⌈n/A⌉`, `β=2^{⌈n/A⌉-1}`; independent corroboration that bounded interface classes support canonical, unbounded invariants, and that unrestricted re-factorization trivializes them).
- `notes/computation_as_spacetime/wave4/SYNTHESIS_WAVE4.md` (§2 T2 U0–U3/C4; §5 T6 U1–U5; §11 ledger; §12 incomplete lanes: Wave-4 T10 was missing).
- `notes/computation_as_spacetime/wave5/WAVE5_BRIEF.md` (target 2: fill deliberate omissions with substantive work, composition-first resources T10).

**Novelty disclaimer.** The trace width bound (`width≤|Σ|`) and the Moore-bound locality radii are elementary consequences of standard definitions; no claim of novelty is made for them. The packaging as a resource-indexed composition-first invariant/boundary ledger, the explicit caucat type-budget ceiling, and the table of what cannot be derived without the listed axioms are the contribution of this note. No external source was found (or searched under a priority claim) for the exact combined ledger; this is not a literature-completeness claim.

---

## 9. Validation record

- This pass is theory-only; no new lab, test, formalization, or commit was produced.
- Checked repository state and file scope: `notes/computation_as_spacetime/wave5/` contained only `WAVE5_BRIEF.md` before this write; only this T10 note is created. `git status --short` shows pre-existing unrelated Wave-4/Wave-5/Lean working-tree entries; none were staged or modified by this note.
- Proofs in §§2–4 are self-contained finite combinatorics/elementary order theory; §3 uses the standard Moore bound. No numerical certificate or asymptotic simulation is claimed.
- Residual risks: the width/interval bound depends on the declared trace convention (reflexive `D`); separator/treewidth claims are deliberately left open; `caucat` event-level geometry is presentation-dependent and not formalized; the search-level trace/caucat locators were not re-fetched in full this pass (prior Wave-2 T10 pass recorded full verification for Coecke–Lal and trace literature); no generativity predicate is established.
