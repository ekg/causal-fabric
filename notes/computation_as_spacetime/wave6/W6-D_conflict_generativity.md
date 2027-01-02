# W6-D — Conflict-Robust Generativity and Presentability

*Wave-6 lane D. Read `DIRECTION.md`, `notes/computation_as_spacetime/wave6/WAVE6_BRIEF.md`, Wave-5 `T3`, `T15`, `T12`, `R13`, Wave-4 `T1`, `T2`, and Wave-3 `T1`, `T2` in full before writing. Only this file and the lab under `experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity/` were created/edited; no prior file was modified; no commit; no staged files.*

**Evidence tags.** **[P]** primary text fetched and read in this pass (pages/theorem numbers verified); **[P→]** prior lane's verified primary source cited as such, not re-fetched this pass; **[W5]/[W4]/[W3]** result recorded in a prior-wave note read in this pass, not independently re-fetched; **[D]** definition, theorem, proof or counterexample of this note; **[E]/[H]** exact finite computation in the lab / independent test recomputation; **[O]** open.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What does a causal fabric need in order for computation to be *sustained and generative*—continued construction that survives interventions and accumulates new operational organization—rather than one-shot computation, static persistence, copying, universal simulation of a supplied program, or noise? Wave-5 left two concrete defects in the generativity programme: (i) the conflict-robust positive-rate predicate `GA^{∀∞∃}`/`GA^{∀max}` had neither an example nor an impossibility proof, and the analogous question was phrased as whether a nonempty Π⁰₁ class can consist only of positive-K-rate sequences; (ii) `NGA` was claimed to be `Π⁰₃` under a decidable type equivalence but neither completeness nor the status of presentability without decidable equivalence was settled. This note decides (i) affirmatively for the corrected `∀∞∃` semantics and negatively for the literal all-maximal-histories `∀max` semantics on tree fabrics; gives exact `Π⁰₃` bounds/completeness statements; and separates the roles of conflict order, prime multiplicity, branching and effective dimension of the branch space.
2. **Alternatives and assumptions held open.** (a) Six semantics: existential `∃∃`, conflict-robust over maximal infinite histories `∀∞∃`, existential-all-`∃∀`, universal-all-`∀∞∀`, deterministic/actual-history `det`/`act`, and the T3 all-maximal-histories `∀max`. (b) Tree event structures vs. arbitrary rooted configuration structures; free nondeterminism vs. deterministic uniform rule; finite description vs. determined/computable history. (c) Branch spaces: computable singleton, full binary tree (C4), Kleene tree, perfect thin Π⁰₁ class (Martin–Pour-El), and the complement of a universal Martin-Löf test level. (d) Presented type classes: decidable `~`, c.e./co-c.e./Π⁰₂ `~` (equality of c.e. sets), non-arithmetical `~`. Assumptions: rooted configuration/stable event-structure carrier, no global clock, foliation, metric, lattice or dimension; operational types are the declared growing-interface static-port tables of Wave-5 `T15` §3 (or a declaratively equivalent effective presentation). Where a uniform finite local-rule (ULRF) realization is mentioned, the inherited universal-simulation compilation [W5 T15 §2, W4 T2 §3] is used as architecture and is flagged as not hand-enumerated.
3. **What counts as advance, boundary, or failure.** Advance: an exact positive witness for finite-description conflict-robust positive-rate `GA^{∀∞∃}` (every infinite branch Martin-Löf random, innovation rate 1), settling the Wave-5 open problem; an exact negative theorem for the T3 `GA^{∀max}` over all maximal histories in tree fabrics; a robust strict separation `NGA^{∀∞∃} ⇏ GA^{∀∞∃}` via a perfect thin Π⁰₁ class; a sharp correction of the `Π⁰₃`-completeness question (trace spaces vs. index sets of presented trees); exact arithmetical bounds for `NGA` without decidable `~` plus a collapse counterexample showing `NGA_~` loses semantic meaning without a computable normal form. Boundary/failure: no computable tree fabric satisfies T3 `GA^{∀max}`; `NGA ⊆ Syn^N` is not `Π⁰₃`-complete for all `Π⁰₃` sets under computable continuous reductions; without decidable `~` there is no computable normal form and `NGA_~` can be false on a noncomputable semantic trace; the Becher–Grigorieff effective-Wadge hardness of the computable sets does not transfer to trace codes by the naive argument.
4. **Avoiding proxy progress.** No theorem count, table row, test count or "innovation number" is progress. The load-bearing content is: the random-test-complement construction and its exact rate computation; the dead-end/greedy-path boundary showing why `∀max` and `∀∞∃` differ; the perfect-thin-class separation; the exact quantifier/complexity statements; and the explicit separation of conflict order `ρ`/prime multiplicity `β`/branch cardinality from effective dimension of the branch Π⁰₁ class. Finite lab checks only verify finite combinatorial/syntactic facts and do not substitute for the computability proofs.
5. **Unresolved, and whether findings redirect the work.** Still open: `Π⁰₃`-completeness of `NGA` on the restricted class of trace-space `Π⁰₃` sets containing no computable points; tightness of the arithmetical upper bounds for `Σ⁰₂`/`Π⁰₃` type equivalences; complexity of the index set for `GA^{∀∞∃}`; whether any *non-tree* finitely presented rooted configuration structure can satisfy T3 `GA^{∀max}`; and a hand-enumerated ULRF transition table for the random-complement fabric. The positive `∀∞∃` result redirects the programme away from a blanket "finite description cannot be innovative" obstruction: that obstruction survives only for determined/computable histories (`det`/`act`), not for free-branching fabrics quantified conflict-robustly over infinite maximal histories.

---

## 1. Carrier and exact quantifiers

### 1.1 Rooted configuration structures and tree fabrics

**D1 (rooted configuration structure; inherited).** A rooted configuration structure is `C=(E,𝓒)` with `∅∈𝓒⊆P(E)` (van Glabbeek–Plotkin Def. 1.1 p. 2, Def. 1.8 p. 4 via [W5 T3]; vGP 2009 Def. 1.1 p. 2, Def. 1.15 p. 6 via [W3 T2]). `𝓒` is not assumed hereditary or closed under directed unions. A **history** is `x∈𝓒`; a **maximal history** is a maximal element of `(𝓒,⊆)`; `Max(𝓒)` denotes the set of maximal histories. A **maximal infinite history** is an `x∈Max(𝓒)` that admits an infinite progressive chain; `Max_∞(𝓒)⊆Max(𝓒)` denotes this subset (Wave-5 `T15` D1). The non-vacuity conjunct `Max_∞(𝓒)≠∅` is part of the conflict-robust definitions below. The finite-height version `CG_∀max` is inherited from Wave-3 T2.

**D2 (tree event structure `F_T`).** Let `T⊆2^{<ω}` be a binary tree containing the root `ε=""`. The tree event structure `F_T` has:
- events `E_T=T`;
- enabling: `σb` is enabled by `{σ}` if `σb∈T` (`b∈{0,1}`); `ε` is root-enabled;
- conflict: `σ#τ` iff neither is a prefix of the other;
- labels `λ(σb)=b`.

A configuration is a prefix chain `{ε,σ↾1,…,σ}` (finite, for `σ∈T`) or an infinite prefix chain `C_p={p↾n:n∈ω}` for `p∈[T]`, plus the empty configuration `∅`. This is a rooted stable event structure (tree enabling has unique minimal predecessors). Its finite maximal configurations are `C_σ` for leaves `σ` of `T` (nodes with no child in `T`); its infinite maximal configurations are `C_p` for `p∈[T]`. Hence
\[
  \mathrm{Max}_\infty(F_T)=\{C_p:p\in[T]\},\qquad
  \mathrm{Max}(F_T)=\{C_p:p\in[T]\}\cup\{C_\sigma:\sigma\text{ a leaf of }T\}.
\]
`Max_∞(F_T)≠∅` iff `[T]≠∅`; for a binary tree this is equivalent to `T` being infinite (König).

### 1.2 Operational type, trace, innovation rate

**D3 (canonical growing-interface type; Wave-5 T15 §3 class 2).** For `p∈[T]` and `n≥1`, let `A_n(p)` be the module supported on the prefix chain `{p↾0,…,p↾n}` with `n` output ports carrying the bits `p(0),…,p(n-1)` (equivalently the constant-vector behavior table `p↾n` on a canonically sorted `n`-port interface). The operational type `τ(A_n(p))` is the canonical `n`-port finite table `v_{p↾n}`. The class `Syn` of canonical finite tables has decidable equality `~` (two tables are equivalent iff their sorted canonical forms are equal); `Syn` is countably infinite and every type has a finite code. Write `A_0(p)` for the root/empty-prefix module (or start at `n=1`; the shift changes `ι` by 0). The canonical chain is `A(p)=(A_1(p),A_2(p),…)`.

Assuming the declared intervention semantics of Wave-3 T1/Wave-5 T15 (interventions on ports alter the output coords; old ports are retained), `A_n(p)⊏A_{n+1}(p)` strictly and `τ(A_n(p))≠τ(A_m(p))` for `n≠m` (different arities/tables). The **trace** is `t(p)=(v_{p↾1},v_{p↾2},…)`.

**D4 (encoding, innovation rate).** Fix a computable prefix-free encoding `e` of `Syn` into `2^{<ω}` (e.g. `e(v_{p↾n})=1^n0\,p↾n`) and a universal prefix machine `U`; `K=K_U`. For `t=(t_0,t_1,…)` put
\[
  T_n=e(t_0)\#e(t_1)\#\cdots\#e(t_n),\qquad
  \iota(t):=\liminf_{n\to\infty} \frac{K(T_n)}{n}.
\]
With the D3 trace indexing `t_i=v_{p↾(i+1)}`, `T_n` is the concatenation of the `n+1` blocks `e(v_{p↾1}),…,e(v_{p↾(n+1)})`; hence for canonical traces `T_n` determines `p↾(n+1)` (not `p↾n`), and the exact identity used below is `K(T_n)=K(p↾(n+1))+O(1)`. If one reindexes the trace to start at the empty root table `t_0=v_{p↾0}`, the same formula reads `K(T_n)=K(p↾n)+O(1)`; the rate `ι` is unchanged because `(n+1)/n→1`. The `#` delimiters are redundant since `e` is prefix-free (removing them changes `K` by `O(1)`).

If `t=t(p)` is the canonical trace of a branch `p∈2^ω`, we write `ι(p):=ι(t(p))`. The **effective Hausdorff dimension** of `p` is `dim(p)=liminf_n K(p↾n)/n` (Lutz; Mayordomo; Lempp–Miller–Ng–Turetsky–Weber p. 1 **[P]**).

### 1.3 Exact semantics `Q`

For a fabric `F` with trace/type declarations and a predicate `P` on chains (here `P=GA`: `ι>0`, or `P=NGA`: trace noncomputable), define:

* **Existential `∃∃`:**
  \[
    P^{\exists\exists}(F):\iff \exists x\in\mathrm{Max}_\infty(F)\ \exists A\in\mathrm{Ch}(F,x):P(A).
  \]
* **Conflict-robust over maximal infinite histories `∀∞∃`:**
  \[
    P^{\forall\infty\exists}(F):\iff
    \mathrm{Max}_\infty(F)\neq\varnothing\ \land\
    \forall x\in\mathrm{Max}_\infty(F)\ \exists A\in\mathrm{Ch}(F,x):P(A).
  \]
* **T3 all-maximal-histories `∀max`:**
  \[
    P^{\forall\mathrm{max}}(F):\iff
    \mathrm{Max}(F)\neq\varnothing\ \land\
    \forall x\in\mathrm{Max}(F)\ \exists A\in\mathrm{Ch}(F,x):P(A).
  \]
  Thus a finite maximal configuration refutes `∀max` for either `GA` or `NGA` (neither predicate can hold without an infinite chain).
* **Actual-history `act`:** for a pointed fabric `(F,h)` with `h∈Max_∞(F)`, `P^{act}(F,h):⇔∃A∈Ch(F,h):P(A)`; two-place, not a fabric-level predicate unless quantified or determinised (Wave-5 T15 Prop. 1).

**Immediate quantifier facts [D].**
1. `P^{∀∞∃}(F) ⇒ P^{∃∃}(F)`. `P^{∀max}(F) ⇒ P^{∀∞∃}(F)` when `Max(F)=Max_∞(F)`; in general `∀max` can fail solely because a finite maximal configuration exists.
2. `GA^{∀∞∃}(F) ⇒ NGA^{∀∞∃}(F)` (assuming chain types are in the effective class and the encoding is computable): a chain with `ι>0` has noncomputable trace, since a computable trace `t` satisfies `K(T_n)≤K(n)+O(1)≤2\log n+O(1)`, hence `ι(t)=0` (Wave-4 T1 Theorem 2 bound / Wave-5 T15 Theorem S1).
3. `GA^{∃∃}(F) ⇒ NGA^{∃∃}(F)` for the same reason.
4. `∀∞∀` and `∃∀` are chain-family sensitive (Wave-5 T15 Prop. 1(5)); they are not used as the primary conflict-robust semantics.

---

## 2. The positive theorem: finite-description `GA^{∀∞∃}`

### 2.1 Complement of a universal Martin–Löf test level

**Theorem 2.1 (random-test complement fabric) [D].** Fix a universal Martin–Löf test `(U_i)_{i≥1}`, a computable sequence of c.e. open sets with `μ(U_i)≤2^{-i}` and `⋂_i U_i` exactly the non-random reals (Downey–Miller p. 3 **[P]**; Martin-Löf 1966). Let
\[
  P:=2^\omega\setminus U_1.
\]
Then `P` is a nonempty `Π⁰₁` class and **every** `X∈P` is Martin–Löf random. Moreover there is a computable binary tree `T` with `[T]=P`, and the tree fabric `F_T` satisfies:
\[
  \mathrm{Max}_\infty(F_T)\neq\varnothing,\qquad
  \forall p\in[T]:\quad \iota(p)=1,
\]
so `GA^{∀∞∃}(F_T)` holds (with the canonical n-port prefix types of D3), even with the uniform statement: for every `ε<1` and every `p∈[T]` there is `N_p` with `K(T_n)≥ε n` for all `n≥N_p`.

*Proof.*
1. `U_1` is c.e. open, hence `P=2^ω\U_1` is `Π⁰₁`; `μ(U_1)≤1/2`, so `μ(P)≥1/2` and `P≠∅`. If `X∉P` then `X∈U_1`; but every non-random real lies in `⋂_i U_i⊆U_1` (Downey–Miller p. 3 **[P]**), so every `X∈P` is random. Downey–Miller p. 1 states the same standard fact: "there is a nonempty Π⁰₁ class which contains only 1-random reals. In particular, consider the complement of one of the Σ⁰₁ classes in a universal Martin-Löf test." **[P]**
2. **Computable tree.** Write `U_1=⋃_{σ∈S}[σ]` with `S` c.e., and let `S_s` be the strings enumerated by stage `s`. Define
   \[
     T:=\{\sigma\in 2^{<ω}:\text{no prefix }\tau\sqsubseteq\sigma\text{ belongs to }S_{|\sigma|}\}.
   \]
   `T` is decidable (for `σ` of length `n`, check the finitely many prefixes against `S_n`), downward closed, and `[T]=P`: if `X∈P`, no prefix of `X` is in `S`, so every prefix is in `T`; if `X∉P`, some prefix `τ∈S_s`, and then `X↾n∉T` for every `n≥max(|τ|,s)` (this is the standard effective-closedness characterization; cf. Brodhead–Cenzer Numbering 2 p. 4 **[P]**).
3. **Rate.** By D3, `e` is injective and, with the displayed indexing `t_i=v_{p↾(i+1)}`, the concatenation `T_n=e(t_0)#…#e(t_n)` determines the last table `p↾(n+1)` and all preceding ones; conversely `p↾(n+1)` computes all shorter prefixes and hence `T_n`. Thus the exact identity is
   \[
     K(p↾(n+1))-O(1)\ \le\ K(T_n)\ \le\ K(p↾(n+1))+O(1),
   \]
   i.e. `K(T_n)=K(p↾(n+1))+O(1)` (the constants depend on `e`, not on `n`; with a reindexed trace `t_0=v_{p↾0}` of the empty root table this reads `K(T_n)=K(p↾n)+O(1)`). Since `p` is Martin–Löf random, the Chaitin–Levin/Schnorr characterization gives `K(p↾m)≥m-c` for all `m` and a constant `c` (Barmpalias–Lewis–Ng p. 389 **[P]**; Schnorr 1971 via Becher–Grigorieff 2007 p. 194 **[P]**); taking `m=n+1`, `K(T_n)≥n+1-c-O(1)`. Also `K(p↾(n+1))≤n+1+K(n+1)+O(1)≤n+1+O(\log n)`. Hence `K(T_n)/n→1` (lower bound `≥1-o(1)`, upper bound `≤1+o(1)`), in particular `liminf_n K(T_n)/n=1=ι(p)`. Taking `N_p` large enough gives `K(T_n)≥εn` for every `ε<1`. `∎`

**Corollary 2.2 (resolution of Wave-5 O-T15-1 / Wave-5 T3 §4(4)) [D].** There exists a finitely presented (computable tree, hence finite program) fabric with `GA^{∀∞∃}`: the conflict-robust positive-rate predicate is satisfiable with no external stream, no oracle labels, and a finite description whose branch space is a nonempty `Π⁰₁` class every member of which has positive Kolmogorov rate (indeed rate 1). This answers the open question of Wave-5 `T15` §7 (O-T15-1) and Wave-5 `T3` §4(4) affirmatively.

**Remarks.**
- The source of the earlier uncertainty was an implicit assumption that a `Π⁰₁` class with no computable paths must contain a low-rate path. That is false: the complement of `U_1` has no computable members (computable reals are non-random) and all its members have rate 1. What is true is the weaker structural fact that a *computable pruned* binary tree has a computable path (Proposition 2.4 and Theorem 2.5 below); `T` is necessarily not pruned.
- The fabric is nondeterministic/free-branching: at a node with two children in `T`, both extensions are enabled and conflict. No branch is selected. The conflict-robust `∀∞∃` quantifier ranges over all maximal infinite histories, which is exactly what removes the C4 selector loophole.
- `P` has measure at least `1/2`, hence continuum many branches; it has no computable member, hence no isolated point (every isolated member of a computably bounded `Π⁰₁` class is computable, Cenzer–Remmel Cor. 2.2.16 p. 65 **[P]**), so the branch space `P` is perfect. No measure is used in the generativity predicate itself (unlike the supplied-measure `a.s.` semantics of Wave-5 T3 §2).

### 2.2 Finite description, preprogrammed towers, and the ULRF caveat

**Proposition 2.3 (finite description vs. determined history) [D].** `F_T` in Theorem 2.1 is finitely presented: a finite program (an index for the fixed universal Martin–Löf test, plus the stage rule of `T`) decides the event set, enabling and conflict of `F_T` and computes the type code of each canonical module. No external noncomputable stream, oracle-labelled event or supplied selector is part of the description.
1. **No contradiction with Wave-4 T2 U2 / Wave-3 T1 Theorem 2.** Those theorems assume a *determined/computable history* (a unique maximal history, or a designated chain computed from the finite description). `F_T` has no computable maximal infinite history, and the finite program computes the branching tree, not a branch. The hypotheses of U2 (a computable type trace along a determined history) fail. A preprogrammed tower `W7` is a fabric with a computable branch and `ι=0`; it is not `F_T`.
2. **Preprogrammed-tower issue.** The density theorem of Wave-4 T1 Theorem 1 / Wave-5 T15 Theorem G2 is a statement about the *trace topology*: every cylinder `[s]` in the space of traces contains a computable trace. It does not say that every fabric realizing a prefix also realizes a computable branch. The trace set realized by `F_T` is a specific `Π⁰₁`-like set of random traces with no computable point, and lies outside every cylinder's computable points. Thus the density no-go and Theorem 2.1 are compatible.
3. **ULRF caveat.** The event-structure presentation is exact and computable. Compiling the finite program for `T` into a single *uniform finite local-rule fabric* (fixed finite alphabet and transition table plus finite seed) uses the universal-simulation architecture of Wave-4 T2 §3 C2/C3 (Rule 110 / universal rewriting simulation of a finite program, with free branch bits and deadlock on rejected prefixes). As in Wave-5 `T15` Theorem S2(2) and Residual Risk 3, the compiled small transition table is inherited architecture, not hand-enumerated or verified in this pass. The exact theorem is for the finite-program computable rooted configuration structure `F_T` (and for tree event structures with a decidable `T`). No bounded-alphabet, bounded-interface, bounded-volume ULRF is claimed; in fact D3 uses unbounded interface arity `n`, consistent with Wave-4 T2 U1.

### 2.3 Dead ends and the exact failure of T3 `GA^{∀max}`

**Proposition 2.4 (dead ends are necessary) [D].** Let `T` be a computable binary tree with `[T]∩Comp=∅` (no computable infinite path). Then `T` has a dead-end node (a node with no child in `T`). Consequently the tree fabric `F_T` has a finite maximal configuration, and T3's `GA^{∀max}` (quantifying over all maximal histories) fails on `F_T`.

*Proof.* If `T` had no dead-end node, every node would have at least one child in `T`; choosing the `0`-child if present, otherwise the `1`-child, computes an infinite path through `T` from the empty string, contradicting `[T]∩Comp=∅`. `∎`

**Theorem 2.5 (impossibility of T3 `GA^{∀max}` for computable tree fabrics) [D].** Let `T` be a computable binary tree with `[T]≠∅`. Then the tree fabric `F_T` does **not** satisfy `GA^{∀max}` (all maximal histories) under the canonical prefix coding.
- If `T` has a dead-end node, the associated finite maximal configuration `C_σ` admits no infinite progressive chain, so `GA^{∀max}` fails.
- If `T` has no dead-end node, the greedy leftmost path `p*∈[T]` is computable; its canonical trace is computable, so `K(T_n)≤K(n)+O(1)=o(n)` and `ι(p*)=0`; `GA^{∀max}` fails on `C_{p*}`.

Hence `GA^{∀∞∃} ⇏ GA^{∀max}` even in the finitely presented tree class, and the positive conflict-robust statement in Theorem 2.1 is sharpest in the `∀∞∃` semantics. The hypothesis "tree fabric with decidable `T`" is essential to this negative proof; whether a non-tree finitely presented rooted configuration structure can satisfy T3 `GA^{∀max}` is left **[O]** (a general obstruction would need a different argument than the greedy leftmost path).

**Proposition 2.6 (rate calibration) [D].** In the canonical n-port prefix coding, for every `p∈[T]`, `K(T_n)=K(p↾(n+1))+O(1)≤n+1+O(\log n)`, so `ι(p)≤1`. Theorem 2.1 attains `ι(p)=1` for every branch. Thus `1` is the optimal uniform rate in this coding. This upper bound is coding-relative: if the type at stage `n` is allowed to record superlinearly many bits (superlinear interface growth or table descriptions), no universal upper bound on `ι` across all presentations exists; see the Wave-4 T2 resource ledger.

---

## 3. Branching, conflict order `ρ`, prime multiplicity `β`, and innovation

### 3.1 Exact dictionary for tree fabrics

For a computable tree `T` with `[T]≠∅`, write `δ(p)=dim(p)=liminf_n K(p↾n)/n` for the effective Hausdorff dimension (`K` prefix-free).

**Theorem 3.1 (tree dictionary) [D].** Let `F_T` be the tree fabric of D2 with the canonical prefix coding. Then:
1. `Max_∞(F_T)` is in bijection with `[T]`; `Max(F_T)` is `[T]` together with the finite leaf chains.
2. `β(σ)=1` for every event `σ∈T` (each event has the unique causal past of its prefix chain).
3. `ρ_literal=1` if `T` has any non-root event (the minimal non-faces of the literal rooted family are the singletons `{σ}`, `σ≠ε`); `ρ_hereditary=2` if `T` has two incomparable nodes, and `0` otherwise (the minimal non-faces of the hereditary closure are exactly the incompatible pairs).
4. For canonical traces:
   \[
     \begin{aligned}
       GA^{\exists\exists}(F_T)&\iff \exists p\in[T]\ \delta(p)>0,\\
       GA^{\forall\infty\exists}(F_T)&\iff \forall p\in[T]\ \delta(p)>0,\\
       NGA^{\exists\exists}(F_T)&\iff \exists p\in[T]\ (p\text{ noncomputable}),\\
       NGA^{\forall\infty\exists}(F_T)&\iff \forall p\in[T]\ (p\text{ noncomputable}).
     \end{aligned}
   \]
5. The infinite branch spectrum is `b_∞(F_T)=|[T]|`; the all-maximal spectrum is `b(F_T)=|[T]|+\#\{\text{leaves of }T\}`.

*Proof.* (1)–(3) are the definitions plus the tree conflict structure; (2) holds because the least configuration containing `σ` is its prefix chain in every configuration containing `σ`. (4): `K(T_n)=K(p↾(n+1))+O(1)` (Theorem 2.1 proof) and `p` is computable iff `K(p↾n)≤K(n)+O(1)`. `δ(p)>0` implies `p` is noncomputable (if `p` computable then `δ(p)=0`). (5) immediate from D2. `∎`

### 3.2 Strict robust separation `NGA^{∀∞∃} ⇏ GA^{∀∞∃}`

**Theorem 3.2 (perfect thin class separation) [D].** There exists a computable binary tree `T_MP` such that the tree fabric `F_{T_MP}` satisfies `NGA^{∀∞∃}` but not `GA^{∀∞∃}` and not even `GA^{∃∃}`.

*Proof.* Let `P_MP` be the Martin–Pour-El perfect thin `Π⁰₁` class with no computable member (Cenzer–Remmel, *Effectively Closed Sets* draft, §2.8 Theorem 2.8.1 p. 87 **[P]**). Let `T_MP` be a computable tree with `[T_MP]=P_MP`.
- `P_MP` is perfect and nonempty, so `[T_MP]≠∅`; no member is computable, so `NGA^{∀∞∃}(F_{T_MP})` holds by Theorem 3.1(4).
- Thin `Π⁰₁` classes are *diminutive*: they contain no complex element (Binns, "Π⁰₁ classes with complex elements", §3 and Corollary 3.7/Theorem 3.8/Theorem 3.9 pp. 7–8; Theorem 2.13 pp. 5–6 **[P]**). Binns Lemma 2.10 p. 5 **[P]** shows `dim_H(P)>0` implies `P` has a complex element; contrapositively, if `P` has no complex element then `dim_H(P)=0`, where `dim_H(P)=sup_{X∈P} dim(X)` (Binns Def. 2.9 p. 4 and Def. 2.5 p. 4; effective dimension uses `liminf C(X↾n)/n`, and Binns notes prefix-free `K` may be used instead. If needed, the conversion is explicit: from `C(σ)≤ε|σ|` at infinitely many `n`, a prefix-free description of the plain program length gives `K(σ)≤C(σ)+2\log|σ|+O(1)≤ε n+O(\log n)` infinitely often, so the prefix-`K` lower rate is 0). Hence every `X∈P_MP` has `liminf_n K(X↾n)/n=0`.
- Therefore `δ(p)=0` for every `p∈[T_MP]`, so `GA^{∃∃}(F_{T_MP})` fails, and a fortiori `GA^{∀∞∃}` fails. `∎`

**Corollary 3.3 (robust and existential hierarchy) [D].** With `GA^{∀∞∃}⇒NGA^{∀∞∃}` and `GA^{∃∃}⇒NGA^{∃∃}`:
- `NGA^{∀∞∃}∧¬GA^{∀∞∃}` is realized by `T_MP` (and then also `NGA^{∃∃}∧¬GA^{∃∃}`).
- `GA^{∃∃}∧¬GA^{∀∞∃}` and `NGA^{∃∃}∧¬NGA^{∀∞∃}` are realized by the free binary tree C4 (full binary tree: the all-zero branch is computable with `ι=0`, while an incompressible branch has `ι=1`; Wave-4 T2 C4, Wave-5 T3 §2).
- `GA^{∀∞∃}` (hence also `NGA^{∀∞∃}`) is realized by `T_MLR` from Theorem 2.1.
- `¬GA^{∃∃}∧¬NGA^{∃∃}` is realized by any computable singleton tree (or `W7`).
No combination `GA^Q∧¬NGA^Q` is possible (implication above). This strictly extends the Wave-5 T3 table, which had `GA^{∃∃}` true but no robust `GA` example.

### 3.3 `ρ`/`β`/branch cardinality blindness

**Proposition 3.4 (no `(ρ,β,|Max_∞|)` determination of innovation) [D].** All four tree fabrics `F_T` below have hereditary conflict order `ρ=2` (whenever branching) and prime multiplicity `β≡1`, and the last three have continuum many infinite branches `|Max_∞|=2^{ℵ₀}`:

| Fabric | `ρ_her` | `β` | `|Max_∞|` | `GA^{∃∃}` | `GA^{∀∞∃}` | `NGA^{∃∃}` | `NGA^{∀∞∃}` |
|---|---|---|---|---|---|---|---|
| computable singleton tree | 0 | 1 | 1 | no | no | no | no |
| C4 full binary tree | 2 | 1 | `2^{ℵ₀}` | yes | no | yes | no |
| `T_MP` (perfect thin, Martin–Pour-El) | 2 | 1 | `2^{ℵ₀}` | no | no | yes | yes |
| `T_MLR` (Theorem 2.1) | 2 | 1 | `2^{ℵ₀}` | yes | yes | yes | yes |

Consequently none of `ρ`, `β` or the cardinal/continuum branch spectrum determines innovation: C4, `T_MP` and `T_MLR` share `(ρ=2,β=1,|Max_∞|=2^{ℵ₀})` and realize three distinct innovation profiles. The controlling invariant is the effective dimension structure of the `Π⁰₁` path space `[T]` (and the canonical type coding), not conflict order, prime multiplicity or branch cardinality. One exact cardinality implication does hold: if `NGA^{∀∞∃}(F_T)`, then `[T]` has no computable member; every isolated member of a computably bounded `Π⁰₁` class is computable (Cenzer–Remmel, *Effectively Closed Sets*, Corollary 2.2.16 p. 65 **[P]**), so `[T]` has no isolated points and is perfect, hence `|[T]|=2^{ℵ₀}`. Thus continuum branching is *necessary* for robust `NGA` (and hence for robust `GA`) in the tree class but not sufficient (C4). This sharpens Wave-5 T3 Prop. 5.1–5.2; the earlier table could separate `ρ` and `β` from **existential** generativity, but could not exhibit a robust `GA` witness. The finite lab `[E,H]` recomputes `ρ` (literal and hereditary), `β`, dead ends and maximal configurations on the finite examples `C4` depth 3, the singleton chain, a comb tree, `T_MLR` truncated at depth 4 from a toy c.e. open set, and the Winskel disjunctive-cause example (`β(2)=2`, 6 configurations, 3 maximal histories).

---

## 4. `NGA`: `Π⁰₃` bounds, the trace-space correction, and index-set completeness

### 4.1 `Π⁰₃` upper bound and the trace-space non-completeness

Fix a presented type class `(Syn,⟦·⟧,~)` with `Syn` computable and `~` decidable (EP1–EP3 and ED of Wave-5 T15 §3). For a code sequence `c=(c_n)∈Syn^N`, define (Wave-5 T15 Theorem EP2):
\[
  \mathrm{Comp}(c):\iff \exists e\ \big[\varphi_e\text{ total}\ \land\ \forall n\ (\varphi_e(n)\sim c_n)\big],
  \qquad
  \mathrm{NGA}(c):\iff \neg\mathrm{Comp}(c).
\]

**Proposition 4.1 (`Π⁰₃` upper bound; restated from Wave-5 T15 EP2) [D/W5].** Under decidable `~`, `Comp(c)` is `Σ⁰₃` in the oracle `c` and `NGA(c)` is `Π⁰₃(c)`. If `c` is computable, `NGA(c)` is false. Hence the set `NGA⊆Syn^N` contains no computable sequence.

**Theorem 4.2 (no trace-space `Π⁰₃`-completeness under computable continuous reductions) [D].** Let `NGA⊆Syn^N` (equivalently `ω^ω` after a computable coding) be as above. Under computable continuous many-one reductions `F:ω^ω→ω^ω`, `NGA` is **not** `Π⁰₃`-complete for the class of all `Π⁰₃` sets. Indeed, for every computable continuous `F` and every computable `α`, `F(α)` is computable, hence `F(α)∉NGA`; therefore
\[
  F^{-1}(\mathrm{NGA})\cap\mathrm{Comp}=\varnothing .
\]
In particular no `Π⁰₃` set containing a computable point (for example the full space `ω^ω`) reduces to `NGA`.

*Proof.* A computable continuous functional computes `F(α)(n)` from finitely many oracle queries `α↾u_n` in finite time. If `α` is computable, simulate the functional using a program for `α`; this yields a total computable program for `F(α)`, so `F(α)∈Comp`. Thus every point of `F^{-1}(NGA)` is noncomputable. `∎`

**Remark 4.3 (why Becher–Grigorieff effective-Wadge hardness does not transfer to trace codes) [P/D].** Becher–Grigorieff, JSL 74(1) (2009) 124–156, prove:
- Definition 5.1 p. 136: `A⊆2^ω` is effectively Wadge reducible to `O⊆P(N)` if there is a computable total map `F:2^ω→P(N)` with `A=F^{-1}(O)`; `O` is effectively Wadge hard for a class `C` if every `A∈C` reduces to `O`.
- Theorem 7.6 pp. 144–145: if `O⊂P(N)` is countable and contains all cofinite subsets of `N`, then `O` is effectively almost-everywhere Wadge hard for `Σ⁰₃(2^ω)`; if moreover no `X∈O` computes `∅'`, then `O` is effectively Wadge hard for `Σ⁰₃(2^ω)`.
- Theorem 7.7(1) p. 145: the families of cofinite sets and of **computable sets** are effectively Wadge hard for `Σ⁰₃(2^ω)`.
The maps `F` here are *monotone-machine computable* (Definition 2.1 p. 128 **[P]**): `F(α)` is enumerated monotonically, so for computable `α` the output `F(α)` is only `α`-c.e., not necessarily computable. Proposition 2.5 p. 128 **[P]** explicitly states that `F(α)` is `α`-c.e. and that if `A` is not c.e. then `F^{-1}({A})` has measure zero. Thus a computable input `α` can map to a noncomputable c.e. set and belong to a `Σ⁰₃` preimage of `REC`; the preimage need not avoid computable points. This is exactly what fails for total oracle functionals into trace code sequences in Theorem 4.2.
*Failed transfer route:* Given `F` from Theorem 7.6 and an `α`-c.e. set `F(α)`, encode `F(α)` as an `α`-computable trace `c(α)` by recording the stage-by-stage enumeration. This is α-computable, but enumerating a *computable* set can still have noncomputable timing (the oracle `α` can affect when elements appear), so `c(α)` need not be computable when `F(α)` is; the required equivalence `c(α) computable ⇔ F(α) computable` fails in general. Whether some different total oracle coding of `P(N)`-outputs yields a reduction from all `Π⁰₃` sets avoiding computable points to `NGA` is **[O]**.

### 4.2 Exact `Π⁰₃`-completeness on presented tree fabrics

**Theorem 4.4 (index-set `Π⁰₃`-completeness of nonvacuous robust `NGA`) [P/D].** Let `(P_e)_{e∈ω}` be a standard effective enumeration of the `Π⁰₁` classes, `P_e=[T_e]` (Brodhead–Cenzer §§2–3 numbering; transfer to binary-tree numberings is by the standard effective coding of `Π⁰₁` classes as binary trees). Then:
1. `{e:P_e has a computable member}` is `Σ⁰₃`-complete (Brodhead–Cenzer, "Effectively Closed Sets and Enumerations", p. 2 **[P]**, citing Cenzer–Remmel, *Index Sets for Π⁰₁ Classes*, APAL 93 (1998) 3–61).
2. Hence `A_NGA:={e:P_e∩Comp=∅}` is `Π⁰₃`-complete.
3. The nonvacuous index set
   \[
     A^{\ne\emptyset}_{NGA}:=\{e:P_e\ne\emptyset\ \land\ P_e\cap\mathrm{Comp}=\varnothing\}
   \]
   is also `Π⁰₃`-complete.
4. Under the canonical prefix coding of Theorem 3.1, `A^{\ne\emptyset}_{NGA}` is exactly the index set of tree fabrics `F_{T_e}` satisfying the nonvacuous conflict-robust predicate `NGA^{∀∞∃}` (for the induced standard numbering of computable binary trees).

*Proof.* (1) is the cited `Σ⁰₃`-completeness; its complement gives (2) (membership `P_e∩Comp=∅` is `Π⁰₃`, because "has a computable member" is `Σ⁰₃`). For (3), nonemptiness of `[T_e]` for a finitely branching computable tree is `Π⁰₁` (`∀n ∃σ∈T_e, |σ|=n` with a bounded search over `2^n` strings), so `A^{\ne\emptyset}_{NGA}∈Π⁰₃`. For hardness, fix a nonempty `Π⁰₁` class `K` with no computable member (e.g. the Martin–Pour-El class `P_MP` or a Kleene-tree class). Map an index `e` to an index for the disjoint union `Q_e=0^{P_e}∪1^{K}` (Brodhead–Cenzer p. 4 **[P]** for the computable disjoint-union tree operation). Then `Q_e` is nonempty (it contains `1^K`), and `Q_e` has a computable member iff `P_e` has one (since `0^p` is computable iff `p` is, `1^y` is computable iff `y` is, and `K` has none). Thus `e∈A_NGA ⇔ e'∈A^{\ne\emptyset}_{NGA}`; (2) gives hardness. (4) by Theorem 3.1(4) and `Max_∞(F_{T_e})≠∅ ⇔ [T_e]≠∅`. `∎`

**Exact reading for the open problem.** Wave-5 `T15` O-T15-2 ("`Π⁰₃`-completeness of `NGA`; supply a many-one reduction") splits into two inequivalent statements:
- As a subset of the trace code space under computable continuous reductions, `NGA` is `Π⁰₃` but **not** `Π⁰₃`-complete for all `Π⁰₃` sets (Theorem 4.2). The proposed transfer from Becher–Grigorieff fails at the monotone-output/total-functional difference (Remark 4.3).
- As an index set of presented tree fabrics (equivalently, `NGA^{∀∞∃}` of the canonical tree fabric), nonvacuous `NGA` is `Π⁰₃`-complete (Theorem 4.4). This is the true and meaningful `Π⁰₃`-completeness statement.

---

## 5. Effective presentability without decidable type equivalence

### 5.1 What survives without `~` decidability

Let `Syn` be a computable syntax and `~` an arbitrary equivalence relation on `Syn` (not assumed decidable). For `c=(c_n)∈Syn^N`, define
\[
  \mathrm{Comp}_\sim(c):\iff \exists e\ \big[\varphi_e\text{ total}\ \land\ \forall n\ (\varphi_e(n)\sim c_n)\big],
  \qquad
  \mathrm{NGA}_\sim(c):\iff\neg\mathrm{Comp}_\sim(c).
\]
(For arithmetical `~` the complexity of `NGA_~` is bounded in Theorem 5.3. For non-arithmetical `~`, this *defining formula* is not an arithmetic formula in `c`, because it invokes the non-arithmetical relation `~`; no lightface non-arithmeticity of the resulting set `{c:NGA_~(c)}` is claimed here: that would require a reduction/proof and is not established by the syntax of the displayed definition.)

**Proposition 5.1 (representative independence and recoding invariance without ED) [D / W5 EP3].**
1. Representative independence is definitional: if `c_n~c'_n` for all `n`, then `Comp_~(c)⇔Comp_~(c')` and `NGA_~(c)⇔NGA_~(c')` (an enumeration of `c` up to `~` is an enumeration of `c'` up to `~`).
2. If `ρ:Syn→Syn` is computable with computable inverse and `x~y ⇔ ρ(x)~ρ(y)`, then `NGA_~(ρ(c))⇔NGA_~(c)`.
3. No decidability of `~` is needed for `NGA_~` to be well-defined or invariant in this sense. Decidability is needed for the existence of a computable normal form and for the semantic reading below.

**Proposition 5.2 (computable normal form is equivalent to ED; Wave-5 T15 Prop. EP1) [W5/D].** Let `Syn` be computable and `~` an equivalence relation. The following are equivalent:
(i) `~` is decidable;
(ii) there is a total computable `nf:Syn→Syn` with `nf(c)~c` and `c~c' ⇔ nf(c)=nf(c')`.
Under (ii) (hence under ED), `NF={c:nf(c)=c}` is decidable, its increasing enumeration is an injective acceptable numbering of the quotient, and `Comp_~(c)⇔Comp_=(nf∘c)` and `NGA_~(c)⇔NGA_=(nf∘c)`. In particular, the semantic type sequence is computable up to `~` iff its normal-form sequence is computable, so `NGA` captures noncomputability of the semantic trace. Without ED there is no computable normal form and no computable transversal of the quotient: any computable `r` with `r(c)~c` and `c~c'⇒r(c)=r(c')` decides `~` by comparing `r(c),r(c')`.

### 5.2 Exact arithmetical bounds for arithmetical `~`

**Theorem 5.3 (upper bounds without ED) [D].** Let `~` be arithmetical (possibly with an oracle `A`).
1. If `~` is `Δ⁰₁(A)` (decidable in `A`), then `Comp_~∈Σ⁰₃(A)` and `NGA_~∈Π⁰₃(A)`.
2. If `~` is `Π⁰_k(A)` with `k≥1`, then `NGA_~∈Π⁰_{\max(3,k+1)}(A)`.
3. If `~` is `Σ⁰_k(A)` with `k≥1`, then `NGA_~∈Π⁰_{\max(3,k+2)}(A)`.

In particular: decidable, c.e. (`Σ⁰₁`), co-c.e. (`Π⁰₁`) and `Π⁰₂` equivalence relations all keep `NGA_~` at the `Π⁰₃(A)` level as an upper bound; a `Σ⁰₂(A)` equivalence relation gives a `Π⁰₄(A)` upper bound; and for non-arithmetical `~` the defining formula is not an arithmetic formula in `c` (it invokes `~`), so Theorem 5.3 does not apply and no lightface non-arithmeticality of the resulting set is claimed without a reduction/proof (if an oracle for `~` is allowed, the defining formula is arithmetic relative to that oracle).

*Proof sketch.* Use the shape
\[
  \mathrm{Comp}_\sim(c)\iff \exists e\ \big[\underbrace{\forall n\exists s\,\varphi_{e,s}(n)\downarrow}_{\mathrm{Tot}(e)\in\Pi^0_2(A)}
  \ \land\ \forall n\ \sim(\varphi_e(n),c_n)\big].
\]
For `~∈Π⁰_k(A)`, write `~(u,v)⇔∀y_1∃y_2∀y_3\cdots Q_k y_k R(u,v,\bar y)`. Prepend `∀n` (which merges with `∀y_1`); the convergence witness `∃s` is independent of all variables and can be placed in the first existential block. This gives a `Π⁰_{max(2,k)}(A)` condition on `(e,c)` (for `k=1`, `∀n∀y_1∃s` is `Π⁰₂`; for `k≥2`, the `∃s` merges with the first existential block and the prefix has `k` alternating blocks). Conjoining `Tot(e)∈Π⁰₂(A)` keeps `Π⁰_{max(2,k)}(A)`, and `∃e` gives `Σ⁰_{max(2,k)+1}(A)=Σ⁰_{max(3,k+1)}(A)`. For `~∈Σ⁰_k(A)`, prepending `∀n` adds one universal block before `∃y_1`; the convergence witness merges into the first existential block, giving `Π⁰_{k+1}(A)`; conjoining `Tot` and adding `∃e` gives `Σ⁰_{max(2,k+1)+1}(A)=Σ⁰_{max(3,k+2)}(A)`. `Δ⁰₁(A)` is the direct decision case. Complementing gives `NGA_~`. `∎`

*Sharpness qualification.* These are upper bounds only. For decidable `~` the `Π⁰₃` upper bound is sharp as an index-set statement (Theorem 4.4) but not as a trace-space Wadge completeness statement (Theorem 4.2). For `Π⁰₂` equivalence the upper bound is `Π⁰₃` (Theorem 5.3(2)); lower bounds in the trace space are constrained by the no-computable-point argument of Theorem 4.2. Tightness for `Σ⁰₂` equivalence and higher levels is **[O]**.

### 5.3 Collapse counterexample without ED: equality of c.e. sets

**Theorem 5.4 (semantic collapse without decidable equivalence; typed bitmask/index presentation) [D].** Let `Syn = BITMASK ⊔ INDEX` be a two-sorted computable syntax with sort tags (e.g. tag `0` for BITMASK, tag `1` for INDEX, each carrying a natural number). Interpret `b∈BITMASK` as a canonical finite bitmask coding a finite set `F_b⊆N` (binary expansion with finitely many `1`s; `0` codes `∅`), and interpret `e∈INDEX` as the `e`-th c.e. set `W_e` in a standard enumeration of c.e. subsets of `N`. Define `~` by
\[
  b\sim b' :\iff F_b=F_{b'},\qquad
  e\sim e' :\iff W_e=W_{e'},\qquad
  b\sim e :\iff W_e=F_b\ \ (\text{symmetric in }e\sim b).
\]
Then:
1. `~` is an equivalence relation on `Syn` (its classes are the c.e. sets: a class contains all indices of `W` and, if `W` is finite, its canonical bitmask). It is `Π⁰₂` and `Π⁰₂`-hard via its index-index restriction (equality of c.e. sets is `Π⁰₂`-complete; standard recursion theory, Rogers 1967 / Soare 1987, not re-fetched this pass), hence undecidable; by Proposition 5.2 there is no computable normal form or computable transversal of the quotient.
2. `NGA_~` is `Π⁰₃` in the code sequence as an upper bound (Theorem 5.3(2), since `~` is `Π⁰₂`).
3. Let `K⊆N` be any noncomputable c.e. set (e.g. the halting set, represented as a subset of `N`). Let `c_n := b(K∩[0,n]) ∈ BITMASK` be the canonical bitmask of the finite set `K∩[0,n]`. Then:
   - the sequence `c=(c_n)` is **not computable** as a sequence in `Syn` (if it were, `K` would be decidable: `m∈K` iff bit `m` of `c_{m+1}` is `1`, since `F_{c_{m+1}}=K∩[0,m+1]`);
   - nevertheless there is a total computable `f:N→INDEX` with `f(n)~c_n` for all `n` (take `f(n)` to be an index, obtained by the s-m-n theorem applied to the fixed c.e. enumeration of `K`, of the program that outputs the elements of `K` that are `≤n`, so `W_{f(n)}=K∩[0,n]=F_{c_n}`);
   - hence `Comp_~(c)` holds (the computable sequence `f` enumerates the `~`-class of `c_n` at each `n`) and `NGA_~(c)` is **false**, even though the canonical *bitmask code* sequence `c` is noncomputable. The *semantic* sequence `n↦[c_n]_~=[K∩[0,n]]` is computably presentable by the c.e. indices `f(n)`; what fails is only the computability of the chosen canonical bitmask codes.

*Proof.* (1) `~` is an equivalence relation by construction. Deciding `b~e` is `∀x(x∈F_b↔x∈W_e)`, which is `Π⁰₂` (since `x∈W_e` is `Σ⁰₁` and `x∈F_b` is decidable); deciding `e~e'` is `Π⁰₂`; `b~b'` is decidable. Equality of c.e. sets is `Π⁰₂`-complete (standard; not re-fetched this pass), so `~` is undecidable and its index-index restriction is `Π⁰₂`-hard. (2) from Theorem 5.3. (3) as explained; `n↦f(n)` is total computable by s-m-n applied to the fixed enumeration of `K`. `∎`

**Alternative repair (explicit padded index sequence).** Keeping `Syn=ω` with `e~f⇔W_e=W_f` is also repairable, but only by replacing `c_n` by a padded index `c_n=p(f(n),h(n))` where `p` is a computable padding function preserving `W` and injective on its second argument, and `h` is a noncomputable sequence; then `c` is noncomputable and `f(n)~c_n`. The single-sorted presentation cannot use a bitmask as an index, and a canonical c.e.-index sequence for the uniformly c.e. finite sets `K∩[0,n]` is computable, which was the conflation in the original proof.

**Interpretation (revised).** Without a decidable `~` (equivalently, a computable normal form), `NGA_~` is a well-defined and often arithmetical predicate, but it no longer certifies noncomputability of the *semantic* type sequence in a canonical-code sense: it certifies only that no total computable sequence of *codes* enumerates the given `~`-classes. Here the canonical bitmask sequence is noncomputable, yet a computable sequence of c.e. indices enumerates the same quotient classes; a coarse or non-canonical coding can supply computable representatives for a noncomputable semantic sequence. This is the exact content of "effective presentability without decidable type equivalence": one can present a class and state `NGA_~`, but the semantic interpretation and the normal-form/injective-numbering theory require ED; if one wants `NGA` to mean noncomputability of the quotient trace, one must either have decidable `~` (EP1–EP3+ED, Wave-5 T15 C-EP) or restrict to a computable sub-syntax of canonical representatives on which the code map lands. Note that a computable retraction onto canonical representatives would itself decide `~` (Prop. 5.2), so nontrivial quotient collapse cannot be repaired by a computable representative choice.

---

## 6. Failed routes, boundary ledger, and what is not claimed

**F1. "A finitely presented fabric cannot satisfy `GA^{∀∞∃}` because its branch space is a `Π⁰₁` class and every `Π⁰₁` class has a computable/low-rate path."** False: `2^ω\U_1` is a nonempty `Π⁰₁` class with no computable members and rate-1 paths (Theorem 2.1). What is true is the pruned-computable-tree lemma (Prop. 2.4); non-pruned `Π⁰₁` classes can avoid all computable and low-rate paths.

**F2. "Conflict order `ρ`, prime multiplicity `β`, or branch cardinality controls innovation."** False even robustly: C4, `T_MP` and `T_MLR` have `(ρ,β,|Max_∞|)=(2,1,2^{ℵ₀})` and different innovation profiles (Prop. 3.4). The controlling object is the effective dimension/randomness structure of `[T]`.

**F3. "T3 `GA^{∀max}` over all maximal histories is achievable in a finitely presented tree fabric."** False: dead ends give finite maximal configurations; no dead ends give a computable greedy path of rate 0 (Theorem 2.5). The positive result must use `∀∞∃` (or another declared restriction to infinite histories).

**F4. "`NGA^{∀∞∃}` implies `GA^{∀∞∃}`."** False: the Martin–Pour-El perfect thin class has no computable members (so `NGA^{∀∞∃}`) but every member has effective dimension 0 (so `GA^{∃∃}` and `GA^{∀∞∃}` fail), Theorem 3.2.

**F5. "Becher–Grigorieff's effective-Wadge hardness of the computable sets transfers to `NGA` on trace codes."** Blocked: their maps are monotone enumerations into `P(N)`, and computable inputs may map to noncomputable c.e. sets (Prop. 2.5); total oracle functionals into trace codes map computable inputs to computable outputs (Theorem 4.2, Remark 4.3). The correct `Π⁰₃`-completeness is the index-set statement of Theorem 4.4.

**F6. "Without decidable `~`, `NGA` is either undefined or necessarily exceeds `Π⁰₃`."** Partly false: `NGA_~` is definable and invariant without ED, and for `Σ⁰₁`, `Π⁰₁`, or `Π⁰₂` equivalence it remains within `Π⁰₃` as an upper bound (Theorem 5.3); however, without ED it can collapse semantically (Theorem 5.4, typed repair), and for non-arithmetical `~` the defining formula is not arithmetic in `c` (no lightface non-arithmeticity of the resulting set is claimed without a reduction/proof). The exact dividing line for the normal-form/injective-numbering theory is ED (Prop. 5.2).

**F7. "The preprogrammed-tower obstruction excludes every finite-description conflict-robust positive-rate fabric."** False for `∀∞∃`: U2/T1 Thm 2 require a determined/computable history; `F_T` has a finite description but no computable maximal infinite history, and all its infinite branches are innovative (Theorem 2.1, Prop. 2.3). The deterministic/effective-actual-history obstruction survives unchanged.

**Preserved boundaries.**
- C4 (Wave-4 T2; Wave-5 T3 §2): existential `GA`/`NGA` true, robust `∀∞∃` false (all-zero branch). It refutes only existential no-gos and shows free branching is an implicit selector.
- Kleene tree (Bauer Thm 3.5 via [W5 T3 §4]): a computable tree with no computable infinite path; gives `NGA^{∀∞∃}` without a stream but not necessarily `GA^{∀∞∃}`; our `T_MLR` realizes both, and `T_MP` realizes `NGA` without `GA`.
- Dead ends / `Max_∞`: `∀∞∃` needs the `Max_∞` qualifier and non-vacuity, because any computable tree with no computable paths has dead ends (Prop. 2.4).
- Preprogrammed towers W7/W5: computable branches with `ι=0`; they are excluded from `T_MLR` and remain the boundary for `det`/`act` with computable actual histories.
- No physical, quantum, curvature, dimensional, selection or agency claim; no claim that `T_MLR` is a biological or physical model.

---

## 7. Evidence ledger (primary sources and prior internal records)

**Primary sources fetched and read this pass [P].**
1. **R. Downey and J. S. Miller, "A basis theorem for Π⁰₁ classes of positive measure and jump inversion for random reals," *Proceedings of the American Mathematical Society* 134(1) (2006), 283–288.** PDF fetched from `https://people.math.wisc.edu/~jsmiller8/Papers/jump-inversion.pdf`. Read p. 1 (preprint pagination): "It is well known that there is a nonempty Π⁰₁ class which contains only 1-random reals. In particular, consider the complement of one of the Σ⁰₁ classes in a universal Martin-Löf test." Read p. 3: definition of Martin-Löf test; "there is a Martin-Löf test `{U_i}` such that `⋂_i U_i` is exactly the class of non-random reals. In particular, `2^ω \ U_1` is a nonempty Π⁰₁ class containing only 1-random reals." Used for Theorem 2.1.
2. **S. Lempp, J. S. Miller, K. M. Ng, D. D. Turetsky, R. Weber, "Lowness for effective Hausdorff dimension," preprint dated 11 December 2014.** PDF fetched from `https://people.math.wisc.edu/~jsmiller8/Papers/lowdim.pdf`. Read p. 1: definition `dim(A)=liminf_{n→∞} K(A↾n)/n` (Lutz; Mayordomo; Ryabko). Used for D4.
3. **S. Binns, "Π⁰₁ classes with complex elements."** PDF fetched from `https://math.dartmouth.edu/~frg/branch-preprint.pdf` (13 pp.). Read: Definition 2.5 p. 4 (complex: computable lower bound on `C(X↾n)`; "Alternatively, we could have used the prefix-free complexity `K`"); Lemma 2.10 p. 5 (`dim_H(P)>0 ⇒ P` has a complex element; not complex ⇒ effective dimension 0); Theorem 2.13 pp. 5–6 (complex element ⇔ wtt-cover ⇔ computably perfect Π⁰₁ subclass); §3 pp. 7–8 (thin classes are diminutive; Corollary 3.7 p. 8 no thin class contains a computably perfect subclass; Theorem 3.8 p. 8 every thin class is e.p.h.i.; Theorem 3.9 p. 8 e.p.h.i. classes contain no computably perfect subclass). Used for Theorem 3.2.
4. **D. Cenzer and J. B. Remmel, *Effectively Closed Sets. Π⁰₁ Classes*, draft dated 3 May 2017.** PDF fetched from `https://people.clas.ufl.edu/cenzer/files/Closed-Sets-Book-2017.pdf`. Read Corollary 2.2.16 p. 65 ("Any isolated element of a computably bounded Π⁰₁ class is computable"); §2.8 p. 87: definition of thin class ("for every Π⁰₁ subclass `Q` of `P`, there is a clopen set `U` such that `Q=U∩P`"); Theorem 2.8.1 (Martin–Pour-El): "There exists a perfect thin Π⁰₁ class with no computable member"; proof pp. 87–89. Used for the perfect-branch implication in Prop. 3.4, for `T_MP` in Theorem 3.2, and as a fixed nonempty `Π⁰₁` class with no computable member in Theorem 4.4.
5. **V. Becher and S. Grigorieff, "From index sets to randomness in `∅^n`: random reals and possibly infinite computations. Part II," *Journal of Symbolic Logic* 74(1) (2009), 124–156.** PDF fetched from `https://staff.dc.uba.ar/becher/papers/jsl2.pdf`. Read Definition 2.1 p. 128 (computable total maps via monotone Turing machines); Proposition 2.5 p. 128 (`F(α)` is `α`-c.e.; preimage of a non-c.e. `A` has measure zero); Definition 5.1 p. 136 (effective Wadge reducibility/hardness); Theorem 7.6 pp. 144–145 (countable `O` containing all cofinite sets; if no member computes `∅'` then effective Wadge hard for `Σ⁰₃(2^ω)`; proof by interval-parity coding of `α'`); Theorem 7.7 p. 145(1) (computable sets and cofinite sets are effectively Wadge hard for `Σ⁰₃(2^ω)`). Used in Remark 4.3 and the lab's finite interval-parity check.
6. **P. Brodhead and D. Cenzer, "Effectively Closed Sets and Enumerations," preprint (Archive for Mathematical Logic).** PDF fetched from `https://people.clas.ufl.edu/cenzer/files/n78.pdf` (19 pp.). Read p. 2: "For example, `{e:P_e has a computable member}` is a `Σ⁰₃` complete set. See [7] for many more results on index sets." (Ref. [7] = Cenzer–Remmel, *Index Sets for Π⁰₁ Classes*, APAL 93 (1998) 3–61.) Read pp. 3–4 (numberings, disjoint-union tree construction, effective closedness). Used in Theorem 4.4.
7. **G. Barmpalias, A. E. M. Lewis, K. M. Ng, "The importance of Π⁰₁ classes in effective randomness," *Journal of Symbolic Logic* 75(1) (2010), 387–400.** PDF fetched from `https://personal.ntu.edu.sg/kmng/Files/Papers/minpal23sept_Submit.pdf`. Read p. 389: "Martin-Löf randomness is equivalent to the so-called Chaitin-Levin randomness ... `K(X↾n) ≥ n−c` for all `n`"; and "a set is Chaitin-Levin random if its initial segments all have high K-complexity." Used for Theorem 2.1's rate lower bound.
8. **V. Becher and S. Grigorieff, "Random reals à la Chaitin with or without prefix-freeness," *Theoretical Computer Science* 385 (2007), 193–201.** PDF fetched from `https://www.cs.auckland.ac.nz/~cristian/Compsci750/old/reading_stuff/BecherGrigoTCS2007.pdf`. Read p. 194: "Schnorr's characterization [15] of random sequences of `2^ω` via the prefix-free (also called self-delimited) variant `K` of Kolmogorov complexity (Chaitin [5] and Levin [11])." Used as corroboration for the ML-random/K characterization.

**Prior internal and inherited primary records (not re-fetched this pass).**
- Wave-5 `T3_conflict_generativity_boundary.md` §1–§5 (semantic ladder S1–S5; C4 census; König promotion; Kleene-tree boundary; `ρ`/`β` blind table; Prop. 5.2); Wave-5 `T15_generativity_semantics_presentability.md` §1–§5 (six semantics; Theorem S1–S2; EP1–EP4; Prop. EP1; Theorem EP2 `Π⁰₃`; Prop. EP3; EEP; pointed Kleene-tree counterexample; O-T15-1–O-T15-2); Wave-5 `T12_dynamic_cofinal_obstructions.md` (infinite/cofinal predicates; finite-witness boundaries); Wave-5 `R13_cofinal_dynamic_obstructions.md` (finite/cofinal check discipline).
- Wave-4 `T1_encoding_free_generativity.md` (NGA; density no-go; recoding boundary; maximality); Wave-4 `T2_uniform_rule_generativity_obstruction.md` (U0–U3; C1–C4; resource ledger; Rule 110/von Neumann citations); Wave-3 `T1_generativity_obstruction.md` (GA, W5/W7/W8, Theorems 1–4); Wave-3 `T2_conflict_generativity.md` (configuration structures, `CG`/`CBG`/`CG_∀max`, directed-union collapse).
- [P→] van Glabbeek–Plotkin, "Configuration Structures" (1995) / "Configuration structures, event structures and Petri nets" (TCS 410 (2009) 4111–4159; arXiv:0912.4023): Def. 1.1, 1.8, 1.15, Example 1, Theorem 2, Defs. 5.1–5.3, Example 19, Cor. 16 as recorded in Wave-5 T3 and Wave-3 T2. [P→] Winskel (1987) event structures / disjunctive cause as recorded in Wave-3 T2. [P→] Bauer (2006) "König's Lemma and Kleene Tree," Lemma 2.1 p. 2, Theorem 3.5 p. 7, as recorded in Wave-5 T3/T15. [P→] Patey, *Computability Theory* notes, Prop. 3.1, 3.4, Cor. 3.6, Thm 3.7 as recorded in Wave-5 T15.

**Search queries this pass.** "every nonempty Π⁰₁ class contains member effective Hausdorff dimension zero"; "Π⁰₁ class positive lower Kolmogorov complexity rate"; "set of computable reals Σ⁰₃-complete"; "index set computable trees no computable path Π⁰₃-complete"; "perfect thin Π⁰₁ class no computable members"; "computable points Σ⁰₃ complete"; "Becher Grigorieff index sets to randomness". Results led to the primary sources above; many search summaries were contradictory or wrong and were not used. No broad novelty claim is made for the ingredients (Martin–Löf tests, complement-of-`U_1`, effective dimension, thin classes, effective Wadge hardness, index-set completeness, tree event structures).

**Candidate contributions of this lane.** (i) The explicit finite-description witness `F_{T_MLR}` for `GA^{∀∞∃}` with rate 1 and its exact `K(T_n)=K(p↾(n+1))+O(1)` calculation under the displayed D3/D4 indexing (Theorem 2.1, Cor. 2.2; equivalently `K(p↾n)+O(1)` after reindexing the trace to the empty root table); (ii) the dead-end/greedy-path impossibility of T3 `GA^{∀max}` for computable tree fabrics (Theorems 2.4–2.5); (iii) the robust `NGA^{∀∞∃}⇏GA^{∀∞∃}` separation via the Martin–Pour-El perfect thin class (Theorem 3.2, Cor. 3.3); (iv) the `(ρ,β,|Max_∞|)` blindness table with three continuum examples (Prop. 3.4); (v) the exact correction of `Π⁰₃`-completeness: trace-space non-completeness (Theorem 4.2) and index-set `Π⁰₃`-completeness (Theorem 4.4), with the Becher–Grigorieff transfer obstruction (Remark 4.3); (vi) arithmetical upper bounds for `NGA_~` without ED and the c.e.-set-equality collapse counterexample (Theorems 5.3–5.4). No priority claim is made for the individual ingredients.

---

## 8. Residual risks, open problems, files, and commands

**Residual risks.**
1. **ULRF compilation.** Theorem 2.1 is exact for the computable tree event structure `F_T` (decidable `T` given by a finite program). The translation to a single finite uniform local-rule table uses inherited universal-simulation architecture and is not hand-enumerated or machine-checked here. The finite-interface/volume resource tuple is unbounded (`m` grows with stage), consistent with Wave-4 T2 U1.
2. **Canonical type coding.** The rate computation `K(T_n)=K(p↾(n+1))+O(1)` (or `K(p↾n)+O(1)` after reindexing to the empty root table) uses the canonical `n`-port prefix tables and the declared encoding. Other type presentations (coarser `~`, larger tables, timing encodings) can change `ι` and even collapse `NGA` as Theorem 5.4 (typed presentation) shows. No encoding-free rate claim is made.
3. **`Max_∞` and dead ends.** `GA^{∀∞∃}` is defined over maximal infinite histories with a non-vacuity conjunct. Over all maximal histories (T3 `GA^{∀max}`) the tree fabric fails necessarily (Theorem 2.5). A reader quoting a robust result must state which quantifier and which `Max`/`Max_∞` convention is used.
4. **Trace-space vs. index-set completeness.** `NGA⊆Syn^N` is not `Π⁰₃`-complete for all `Π⁰₃` sets under computable continuous reductions; the `Π⁰₃`-completeness theorem (Theorem 4.4) is for the index set of presented trees / tree fabrics, and depends on the standard numbering convention (Brodhead–Cenzer p. 2). The restricted question for trace-space `Π⁰₃` sets avoiding all computable points is open.
5. **Undecidable equivalence upper bounds.** Theorem 5.3 gives upper bounds; tightness for `Σ⁰₂` and higher equivalences is not established. Theorem 5.4 uses a specific `Π⁰₂` equivalence (equality of c.e. sets) and a c.e. noncomputable set; it does not classify all undecidable `~`.
6. **Thin-class dimension.** The use of Binns/Cenzer–Remmel for `T_MP` relies on the theorem that thin `Π⁰₁` classes are diminutive (no complex element) and Binns's Lemma 2.10; plain `C`-dimension 0 converts to prefix-`K` dimension 0 by `K(σ)≤C(σ)+2\log|\sigma|+O(1)`. No machine check of randomness/dimension is possible.
7. **No physical/quantum/agency claim.** Nothing here asserts geometry, dimension, curvature, quantum structure, selection or a biological interpretation.

**Open problems.**
- (O-W6D-1) Is `NGA⊆Syn^N` `Π⁰₃`-complete for the restricted class of `Π⁰₃` sets containing no computable points under computable continuous reductions? (Theorem 4.2 shows this is the only possible completeness class in trace space.)
- (O-W6D-2) Complexity of the index set `{e: [T_e]≠∅ and ∀X∈[T_e] dim(X)>0}` (the `GA^{∀∞∃}` index set). Is it `Π⁰₃`, `Π⁰₄`, or higher/complete? Not settled here.
- (O-W6D-3) Are the upper bounds of Theorem 5.3 tight for `Σ⁰₂` or higher arithmetical `~`? Does any natural operational-equivalence class realize `Σ⁰₂`-complete `~` with a `Π⁰₄`-complete `NGA_~`?
- (O-W6D-4) Can a non-tree finitely presented rooted configuration structure satisfy T3 `GA^{∀max}` (all maximal histories), or does a general no-go hold beyond tree fabrics?
- (O-W6D-5) Hand-enumerated small ULRF transition table (bounded `q`, fixed rule) realizing `F_{T_MLR}` with a finite seed and free branch bits; and the precise resource cost of the universal-simulation compilation.
- (O-W6D-6) General compactness/cofinality criterion for `∀∞∃` on non-finite-branching fabrics beyond the tree class.

**Files and commands.**
- Created `notes/computation_as_spacetime/wave6/W6-D_conflict_generativity.md` (this file).
- Created `experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity/README.md`.
- Created `experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity/w6d_lab.py`.
- Created `experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity/results.json` (producer output).
- Created `experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity/tests/test_w6d_lab.py` (independent checker).
- Commands run:
  - `cd experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity && python3 w6d_lab.py` — exit 0; wrote `results.json`.
  - `cd experiments/computation_as_spacetime/wave6/W6_D_conflict_generativity && python3 -m unittest discover -s tests -v` — 11 tests, all `ok`.
- No prior file modified; no commit; no staged files.
- **Amended 2027-01-02** by the adversarial-review correction pass (findings HIGH-3, HIGH-4, MEDIUM-9): dated correction block §9 appended; old wording preserved there. Lab `w6d_lab.py`/`results.json`/tests were not changed; the lab README indexing note was clarified only.

**Lab validation summary [E,H].** `results.json` records: full binary tree depth 3 (`15` events, `16` configurations, `8` maximal chains of size `4`, `71` hereditary minimal non-faces all of size `2`, `β≡1`); singleton chain depth 3 (`4` events, `5` configurations, `1` maximal, `3` literal minimal non-faces, `0` hereditary non-faces); comb depth 3 (`2` maximal, `2` dead ends, `6` incompatible pairs); toy complement tree depth 4 from `S={00:1,01:1}` (`17` events, `18` configurations, `9` finite-truncation maximal configurations, `86` hereditary minimal non-faces; depth-boundary leaves are truncation artifacts); Winskel (`6` configurations, `3` maximal, `β(2)=2`); complement-tree identity checks on three finite c.e.-open specifications (`semantic_paths_all_in_tree = true`, `tree_depth_paths_equal_semantic = true`, measures `1/2, 5/8, 1/2`); interior dead ends `1,0,2` reflecting the compactness/dead-end phenomenon; trace parser and injectivity for all binary prefixes up to length 10 (`parser_ok = true`, `length_formula_ok = true`, `injective_at_each_n = true`, length `n(n+2)`); all 676 depth-3 downward-closed binary trees enumerated, 255 with no dead ends, greedy path succeeds on all 255; all 15 partitions of a 4-element set satisfy the normal-form equivalence; 15-node/14-step finite interval-parity core check `invariants_ok = true`. The lab computes no Kolmogorov complexity, no randomness, and no infinite limit; all infinite/complexity claims remain hand proofs with the primary sources above.

---

## 9. Dated correction block (2027-01-02; adversarial review HIGH-3, HIGH-4, MEDIUM-9)

*This block records and preserves the superseded wording from the original Wave-6 lane note. The live text above has been corrected in place; the original wording is quoted here for the historical record. No theorem of the lane is retracted except the invalid single-sorted proof of Theorem 5.4(3) and the unproved lightface non-arithmeticity readings flagged in HIGH-3; the intended qualitative conclusions stand after the repairs.*

### 9.1 HIGH-3 — non-arithmetical `~` (syntax vs lightface set complexity)

**Original wording (preserved):**
- §5.1: “(The formula uses only `~`; if `~` is non-arithmetical, `NGA_~` is defined set-theoretically but is not arithmetical in `c`.)”
- §5.2: “... and non-arithmetical `~` makes `NGA_~` non-arithmetical in `c` (unless an oracle for `~` is allowed).”
- §6 F6: “... and for non-arithmetical `~` it is not arithmetical.”

**Correction.** For non-arithmetical `~`, only the *defining formula* `¬∃e[Tot(e) ∧ ∀n (φ_e(n) ~ c_n)]` is non-arithmetic in `c` (it invokes `~`). No lightface non-arithmeticity of the resulting set `{c : NGA_~(c)}` is claimed: proving that would require a reduction or other argument, and the note provides none (the undecidable arithmetical collapse example of Theorem 5.4 shows that an undecidable `~` can still yield an arithmetical/collapsing `NGA_~`). For arithmetical `~`, Theorem 5.3 supplies the upper bounds (decidable/c.e./co-c.e./`Π⁰₂` `~` give `Π⁰₃(A)` upper bounds; `Σ⁰₂(A)` gives `Π⁰₄(A)`). The live text at §5.1, §5.2 and F6 has been qualified accordingly.

### 9.2 HIGH-4 — Theorem 5.4 bitmask/c.e.-index conflation

**Original wording (preserved).** “**Theorem 5.4 (semantic collapse without decidable equivalence) [D].** Let `Syn=ω`, let `W_e` be the standard enumeration of c.e. subsets of `N`, and let `e∼f :⇔ W_e=W_f`. Then: (1) `~` is `Π⁰₂`, and indeed `Π⁰₂`-complete ..., hence undecidable; ... (2) `NGA_~` is `Π⁰₃` ... (3) Let `K⊆N` be any noncomputable c.e. set ... Let `c_n` be the canonical binary code of the finite set `K∩[0,n]`. Then: the sequence `c=(c_n)` is **not computable** (if it were, `K` would be decidable: `m∈K` iff bit `m` of `c_{m+1}` is `1`); nevertheless there is a total computable `f:N→N` with `f(n)~c_n` for all `n` (take `f(n)` to be an index of the program that runs the fixed c.e. enumeration of `K` and outputs elements `≤n`, so `W_{f(n)}=K∩[0,n]`); hence `Comp_~(c)` holds and `NGA_~(c)` is **false**, despite the canonical semantic sequence being noncomputable.” “*Proof.* ... (3) as explained; the map `n↦f(n)` is computable by the s-m-n theorem applied to the fixed enumeration of `K`.”

**Why the original proof fails.** In the single-sorted presentation `Syn=ω`, `e~f :⇔ W_e=W_f`, a bitmask `c_n` is not an index: `W_{c_n}` is the `c_n`-th c.e. set, not the finite set coded by the bitmask, so `f(n)~c_n` does not follow. Conversely, if `c_n` is taken to be a c.e. index of `K∩[0,n]`, the s-m-n map `n↦f(n)` is total computable and yields a computable canonical index sequence, contradicting the claim that `c` is noncomputable. The two bullets cannot both hold in that single-sorted presentation.

**Correction (live Theorem 5.4 above).** Use the two-sorted computable syntax `Syn = BITMASK ⊔ INDEX`, with `b~b'` iff equal finite set, `e~e'` iff `W_e=W_{e'}`, and `b~e` iff `W_e=F_b`. Then `c_n = b(K∩[0,n]) ∈ BITMASK` is noncomputable (read bit `m` of `c_{m+1}`), `f(n)∈INDEX` obtained by s-m-n from the fixed c.e. enumeration of `K` is total computable and satisfies `f(n)~c_n`, and `~` remains `Π⁰₂`/undecidable. Hence `Comp_~(c)` holds and `NGA_~(c)` is false. The semantic sequence of finite sets `K∩[0,n]` is uniformly c.e. and has the computable index sequence `f`; it is the canonical bitmask *code* sequence that is noncomputable, not the quotient/semantic sequence. An alternative single-sorted repair requires an explicit padded index sequence `p(f(n),h(n))` with noncomputable `h` and `W`-preserving padding `p`; it is recorded in the live §5.3. The live theorem, proof and interpretation have been rewritten accordingly.

### 9.3 MEDIUM-9 — off-by-one `K(T_n)`

**Original wording (preserved):** “By D3, `e` is injective and the concatenation `T_n` determines the last block `p↾n`; conversely `p↾n` computes all shorter prefixes and hence `T_n`. Thus `K(p↾n)-O(1) ≤ K(T_n) ≤ K(p↾n)+O(1)`, i.e. `K(T_n)=K(p↾n)+O(1)` ...”. The same identity appeared in Proposition 2.6, Theorem 3.1's proof, the candidate-contribution list and residual risk 2.

**Correction.** With the D3/D4 indexing `t_i=v_{p↾(i+1)}`, `T_n=e(t_0)#…#e(t_n)` encodes `p↾(n+1)`, so the exact identity is `K(T_n)=K(p↾(n+1))+O(1)`; equivalently, reindexing the trace to start at the empty root table `t_0=v_{p↾0}` gives `K(T_n)=K(p↾n)+O(1)`. The limit statements `liminf_n K(T_n)/n=1`, `ι(p)≤1`, and `GA^{∀∞∃}⇔∀p δ(p)>0` are unchanged because `(n+1)/n→1`. Propagated to Theorem 2.1 proof, Proposition 2.6, Theorem 3.1 proof, candidate contributions and residual risk 2 in the live text above.
