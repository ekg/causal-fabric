# Wave-5 T3 — Conflict-Generativity Boundary and Semantics

**Evidence tags.** **[P]** primary text fetched and read in this pass (pages verified); **[W2]/[W3]/[W4]** result recorded in a prior wave note read in this pass, not independently re-fetched; **[D]** definition, theorem, proof or counterexample of this note; **[OPEN]** unresolved.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks which forms of organization make computation *sustained and generative*, and insists that worlds incapable of generating new organization may be excluded only by an exact viability criterion, not by a definition that quietly builds in an external selector. A generativity predicate that is satisfied by a possible branch which nothing selects, or that is refuted only by a possible sterile branch, has not yet stated what generativity of a *world* means. This note fixes the semantics and locates the exact boundary.
2. **Alternatives held open.** (a) Existential/possibility semantics: some configuration contains an innovative tower. (b) Actual-history/deterministic semantics: a selected history (deterministic rule or supplied selector) carries the tower. (c) Conflict-robust/inevitable semantics: every maximal history carries it. (d) Almost-sure semantics: a supplied measure gives probability one. (e) Coherent-branch/local-section semantics (`CBG`/`D9`, Wave-3 T2): a directed ideal or cover of contexts, without a selected history. Assumptions: rooted configuration structure `(E,C)` not assumed hereditary (van Glabbeek–Plotkin Def. 1.1, 1.8 **[P]**), possibly infinite; declared computable type encoding `e` and universal prefix machine `U` for Kolmogorov complexity (Wave-3 T1 A3); no global clock, metric, dimension, lattice or physical substrate.
3. **Advance / boundary / failure.** Advance: an exact semantic implication lattice (§1); a complete resolution of the Wave-4 C4 binary-tree escape by showing which semantics it refutes and which it does not (§2); exact promotion/failure theorems for local branch generativity using König compactness on the progressive-chain tree (§3); a Kleene-tree boundary showing conflict-robust *noncomputability* does **not** require an external stream while conflict-robust *positive innovation rate* remains open (§4); an exact dictionary separating conflict order `ρ`, prime multiplicity `β`, and branch divergence (§5). Boundary: the unqualified existential uniform-rule obstruction is false; no finite-witness certificate exists for `GA`/`NGA`; no uniform-rule realization of the Kleene tree is constructed in full. Failure would be reading C4 as refuting deterministic/conflict-robust no-go theorems, equating `β=1` with determinism, or treating an almost-sure statement under a supplied measure as a property of the local rule.
4. **Avoiding proxy progress.** The load-bearing items are the semantic quantifier distinctions, the C4 resolution, the promotion equivalence, and the `ρ`/`β`/branch-spectrum separation. No theorem count, test count, or scalar novelty statistic is offered as conceptual progress; the small finite checks in §8 verify only finite prefix counts and minimal non-faces.
5. **Unresolved / redirection.** Whether a finitely presented fabric can satisfy conflict-robust `GA` (positive rate on *every* maximal branch) is **[OPEN]**; the exact realizability of an infinitely branching promotion-failure witness by a uniform local-rule fabric is **[OPEN]**; the encoding dependence of `GA` is inherited and not removed.

---

## 1. Carrier and the semantic ladder

### 1.1 Carrier and types

**D1 (rooted configuration fabric).** A **rooted configuration structure** is `C=(E,𝓒)` with `E` a set of events and `∅∈𝓒⊆P(E)` (van Glabbeek–Plotkin Def. 1.1 p. 2 and Def. 1.8 p. 4 **[P]**). We do **not** assume `𝓒` is hereditary, finitary, or closed under directed unions. A **history** is `x∈𝓒`; a **maximal history** is a maximal element of `(𝓒,⊆)`. `Max(𝓒)` denotes the set of maximal histories; the **branch spectrum** is the cardinal `b(C)=|Max(𝓒)|`. For `x∈𝓒`, let `𝓒_x={y∈𝓒:y⊆x}`.

**D2 (branch-relative type, chain, trace).** For a module `M⊆x`, its operational type in history `x` is the fiberwise type `τ_x(M)` of Wave-3 T2 Def-B2 (a compatible family of local behavior relations over contexts/complete primes inside `x`). A **progressive chain in `x`** is a sequence `A_0⊏A_1⊏⋯` of finite modules with `A_i⊆x` and pairwise distinct types `τ_x(A_i)`. Writing `T_n=e(τ_x(A_0))#⋯#e(τ_x(A_n))` for a declared computable encoding `e` and `K=K_U` for prefix Kolmogorov complexity (Wave-3 T1 D3–D6; Wave-4 T1 D1), its **innovation rate** is
\[
  \iota_x(\mathcal A)=\liminf_{n\to\infty} K_U(T_n)/n .
\]
A chain is **innovative** if `ι_x(𝒜)>0`; its trace is **noncomputable** if no total computable `f` enumerates `τ_x(A_n)`.

### 1.2 Four generativity semantics

Let `P` be a property of a progressive chain in a history: `P=Hgt` (infinite chain with pairwise distinct types), `P=GA` (`ι_x>0`), `P=NGA` (noncomputable trace), or finite-height `P_n` (chain of length `n`).

- **S1 — Existential/possibility** `Gen^∃(P)`:
  \[
    \exists x\in\mathcal C\ \exists \text{ progressive chain }\mathcal A\subseteq x \text{ with } P(\mathcal A).
  \]
  `CG` is `∀n ∃x ∃` progressive `n`-chain; `UA` is `∃x` containing an infinite progressive chain; Wave-3 T1 `GA` is `Gen^∃(GA)`. This quantifier reads the *complete possibility fabric*, as Wave-3 T2 requires, but does not select an actual history.
- **S2 — Maximal-existential** `Gen^{∃max}(P)`: `P` holds in some `x∈Max(𝓒)`.
- **S3 — Deterministic/actual-history** `Gen^{act}_σ(P)`: one selects an actual history `x_σ` by a **selection structure** `σ` (a deterministic rule, a choice sequence, or an externally supplied history `x_*`), and `P` must hold in `x_σ`. If `σ` is computed from the finite description of the fabric, we call it **effective actual-history**; otherwise it is a **supplied selector/stream**. A deterministic uniform rule with fixed initial datum determines a unique history (or a unique orbit), so S3 collapses to S1 on that determined history.
- **S4 — Conflict-robust/inevitable** `Gen^{∀max}(P)`:
  \[
    \mathrm{Max}(\mathcal C)\ne\varnothing \quad\text{and}\quad \forall x\in\mathrm{Max}(\mathcal C):\ P \text{ holds in } x .
  \]
  The finite-height version is Wave-3 T2 `CG_∀max`: `∀x∈Max ∀n`, `x` contains a progressive `n`-chain. We write `GA^∀max`, `NGA^∀max`.
- **S5 — Almost-sure** `Gen^{a.s.}_μ(P)`: given a probability measure `μ` on `Max(𝓒)`, `μ({x:P(x)})=1`. The measure is extra supplied structure; it is not generated by the local rule.

**Immediate lattice [D].**
\[
  \mathrm{Gen}^{∀max}(P)\ \Longrightarrow\ \mathrm{Gen}^{a.s.}_\mu(P)\ \text{(for every measure with }\mu(\mathrm{Max})=1\text{)},\qquad
  \mathrm{Gen}^{∀max}(P)\ \Longrightarrow\ \mathrm{Gen}^{act}_\sigma(P)
\]
for every selector `σ` landing in `Max(𝓒)`, and `Gen^{act}_σ(P) ⇒ Gen^{∃max}(P) ⇒ Gen^∃(P)`. Almost-sure is independent of both S1 and S4: `μ=δ_{0^\infty}` on C4 gives `¬GA^{a.s.}` while `GA^∃` holds; fair coin on C4 gives `GA^{a.s.}` while `GA^{∀max}` fails (§2). None of the reverse implications in the first display holds without extra hypotheses; §3 gives exact conditions.

**D3 (progressive-chain tree).** `T_prog(𝓒)` has nodes finite progressive chains `(A_0,…,A_n)` realized in some configuration, ordered by extension. `T_prog(x)` is the subtree of chains lying in `x`. A history `x` is **chain-locally finite** if every node of `T_prog(x)` has finitely many one-step progressive children; `C` is chain-locally finite if every `x∈𝓒` is. This is a property of the type-extension relation, **not** of conflict order `ρ` (§5).

---

## 2. Resolution of the C4 binary-tree escape

**C4 (Wave-4 T2 §3, restated as a rooted configuration structure).** Let `E={0,1}^{<ω}` (empty word `r` the root). Enabling: `wb` is enabled by `{w}` for `b∈{0,1}`. Conflict: events extending `w0` conflict with events extending `w1`; siblings conflict. A configuration is a finite prefix chain `{r,p↾1,…,p↾n}` of a binary path `p` (together with `∅`). Every maximal history is the full prefix chain of an infinite path `p∈{0,1}^ω`, so `Max(𝓒)={p:p∈{0,1}^ω}`, `b(C)=2^{ℵ_0}`. The local rule is finite and uniform (`Γ={0,1}`, every event has two conflicting extensions labelled `0` and `1`), and no oracle is supplied.

**Proposition 2.1 (C4 census) [D; finite prefix check §8].**
1. In the literal rooted family, the minimal non-faces are the singletons `{w}` for every non-root event `w` (because the family is not hereditary: a causal prefix without `r` is not a configuration), so literal `ρ=1`. In the hereditary closure, every minimal non-face is a sibling pair (or any pair of prefix-incompatible events), so the hereditary **conflict order is `ρ=2`** (binary conflict).
2. Every event `w` has a unique causal past `{r,w↾1,…,w↾|w|}`; the prime multiplicity is `β(w)=1` for all `w`. C4 is a **prime event structure** on its events.
3. Every maximal history contains an infinite progressive chain (its own prefix chain with growing output ports), so `CG_∀max` and `UA^∀max` hold.
4. `GA^∃` and `NGA^∃` hold: choose `p` incompressible, i.e. `K(p↾n)≥n−c` for all `n` (standard counting over `2^n` strings). With `A_n` the causal past of `p↾n` plus `n` output ports carrying the prefix, `A_0⊏A_1⊏⋯` and `K(T_n)≥K(p↾n)−O(1)≥n−O(1)`, so `ι_p≥1`.
5. `GA^{∀max}` and `NGA^{∀max}` **fail**: the all-zero branch `p=0^ω` is a maximal history whose types are computable from `n` (ports carry zeros), hence `ι=0` and trace computable.
6. `GA^{a.s.}_μ` holds for the fair-coin measure `μ` on `{0,1}^ω` (μ-a.e. path is Martin-Löf random, `K(p↾n)≥n−O(1)`; standard, inherited **[W3]**), and fails for `μ=δ_{0^ω}`.

**Theorem 2.2 (C4 resolution) [D].**
(a) C4 is a counterexample to the **unqualified existential** finite-rule no-go `¬GA^∃` under finite `(q,a,L)` and no oracle; that no-go statement is **false**.
(b) C4 is **not** a counterexample to the deterministic/actual-history obstruction: the rule does not determine a path. If the actual path is selected by a computable selector included in the finite description, Wave-4 T2 U2 applies and `ι=0`; if the selector is noncomputable (as every innovative branch of C4 must be, since `ι_p>0` implies `p` noncomputable), the selector is an external stream in the sense of Wave-4 T2 C3. There is no third case for a finitely presented fabric.
(c) C4 is **not** a counterexample to the conflict-robust obstruction: `GA^∀max` fails on the computable zero branch. In general `GA^∀max` implies every maximal history has a noncomputable progressive trace, so any computable maximal history whose types are effective refutes it.
(d) C4 under a fair-coin measure satisfies `GA^{a.s.}`, but the measure is an additional supplied resource, not a property forced by the local rule; this does not reopen the deterministic/actual or robust no-go.

**Exact reading.** C4 separates **possibility** from **actuality** and **inevitability**, not determinism from nondeterminism: it is a prime, binary-conflict, finitely rule-described fabric with a continuum of maximal histories, of which a measure-one set (relative to a supplied coin) is innovative, a comeagre set in `2^ω` is innovative (incompressibility is comeagre), but a computable maximal history exists. Nothing in the finite local rule selects an innovative branch.

---

## 3. Exact promotion and failure of local branch generativity

**Theorem 3.1 (König promotion for structural capacity) [D].**
Let `x∈𝓒`.
1. If `T_prog(x)` is finitely branching, then `x` contains an infinite progressive chain iff for every `n`, `x` contains a progressive `n`-chain.
2. If `C` is chain-locally finite and every configuration extends to a maximal history:
   - `CG` (`∀n ∃` configuration with `n`-chain) `⇒` there is a maximal history containing an infinite progressive chain (`UA^∀max`);
   - `CG_∀max` `⇒` every maximal history contains an infinite progressive chain (`UA^∀max`); equivalently `CG_∀max ⇔ UA^∀max`.
3. Without chain-local finiteness the implication `CG_∀max ⇒ UA^∀max` can fail: in the tree of finite chains, an infinitely branching root with arbitrarily long finite child chains has a node of every depth and no infinite branch. The standard global witnesses are W6 (root plus mutually conflicting finite branches of lengths `n`: `CG` holds, `UA` fails, `CG_∀max` fails) and the finite-prefix family `C_0` (directed, `CBG` holds, `⋃C_0=ℕ∉C_0`, no configuration contains an infinite chain; Wave-3 T2 Theorem 1).

*Proof.* (1) The tree of finite progressive chains inside `x` is finitely branching and has a node of every depth; König's lemma (Bauer 2006 Lemma 2.1 p. 2 **[P]**) gives an infinite branch. The reverse direction takes prefixes. (2) Apply (1) inside a maximal extension, using that every finite chain is realized in some configuration which extends to a maximal one; for the second clause apply (1) to each `x∈Max`. (3) The infinitely branching tree is the combinatorial obstruction; W6 and `C_0` realize the failure in rooted configuration structures. `∎`

**Theorem 3.2 (exact conflict-robust innovation criterion) [D].**
Fix `x∈Max(𝓒)` and assume `T_prog(x)` is finitely branching. For the declared encoding `e` and machine `U`, define a finite progressive chain `A_0⊏⋯⊏A_n` to be **(ε,c)-hereditarily innovative** iff
\[
  K_U(T_k)\ge \varepsilon k-c \quad\text{for every }1\le k\le n.
\]
Then:
\[
  x\text{ contains an infinite chain with }\iota_x>0
  \iff
  \exists\varepsilon>0\,\exists c\ge 0\,\forall n\,\exists\text{ a progressive }n\text{-chain in }x\text{ that is }(\varepsilon,c)\text{-hereditarily innovative}.
\]
Consequently, if `C` is chain-locally finite,
\[
  \mathrm{GA}^{∀max}\ \iff\ \forall x\in\mathrm{Max}(\mathcal C)\ \exists\varepsilon_x>0\,\exists c_x\,\forall n\ \exists\text{ an }(\varepsilon_x,c_x)\text{-hereditarily innovative }n\text{-chain in }x .
\]

*Proof.* (⇒) If `ι_x≥ε>0`, then for all sufficiently large `k`, `K(T_k)≥εk`; enlarging `c` to absorb the finitely many small `k` gives `K(T_k)≥εk−c` for all `k≥1`. Prefixes of the infinite chain are then `(ε,c)`-hereditarily innovative for every `n`. (⇐) Let `T` be the tree of finite progressive chains in `x` satisfying `K(T_k)≥εk−c` for all `k≤n`. By hypothesis `T` has a node at every depth `n`; it is finitely branching because `T_prog(x)` is. König gives an infinite branch `A_0⊏A_1⊏⋯` all of whose prefixes satisfy the bound, so `ι_x≥ε`. The global clause is the per-maximal-history statement. `∎`

**Corollaries and exact failure modes.**
- **Capacity does not promote to innovation.** C4 is chain-locally finite and satisfies `CG_∀max` and `UA^∀max` in every maximal history, yet `GA^∀max` fails. The hypothesis of Theorem 3.2 is strictly stronger than arbitrary height: it requires hereditary innovation at *every* stage, not merely unbounded structural length. This is the precise content of the wave-4 observation that the binary tree is an escape only for existential semantics.
- **Branch-local innovation promotes to global open-ended innovation exactly under chain-local finiteness.** Without chain-local finiteness, hereditarily innovative finite chains of every length can coexist with no infinite chain (infinitely branching tree of finite chains); the tree-level witness is exact, and its realization by a uniform local-rule fabric is **[OPEN]**.
- **Divergent-branch promotion fails without conflict-robust quantification.** `CG` (existential across branches) does not imply `UA` even when every finite branch is finitely branching: W6 has infinitely many finite branches. The missing condition is either `CG_∀max` (every maximal branch unbounded) or directed-union closure (Wave-3 T2 Theorem 1), together with chain-local finiteness.
- **`NGA` has no finite-witness promotion criterion.** `NGA` is not finitary: every finite trace prefix is computable. So no analogue of Theorem 3.2 with `εk−c` replaced by a finite noncomputability predicate can exist; `NGA^∃` holds on C4 exactly because a *noncomputable entire branch* exists, and `NGA^∀max` fails because a computable branch exists.

---

## 4. Kleene-tree boundary: noncomputability versus positive innovation

Wave-4 T1 §4 left conflict-robust `NGA` **[OPEN]** and Wave-4 T2 §6 stated that conflict-robust `GA` requires an incompressible oracle on every cofinal branch. That phrasing must be split.

**Theorem 4.1 (Kleene-tree boundary) [D; primary Kleene fact [P]].**
(1) There exists an infinite computable binary tree `T⊆2^{<ω}` with no computable infinite path (Kleene; Bauer 2006 Theorem 3.5 p. 7 **[P]**, citing Kleene 1952).
(2) Let `C_T` be the rooted configuration structure with events the nodes of `T`, configurations the finite root-to-node chains of `T`, and conflict inherited from incompatibility. `C_T` has a computable presentation, `Max(C_T)=[T]` is nonempty, and **every maximal history has a noncomputable trace**; hence `C_T` satisfies conflict-robust `NGA` with no external stream and no oracle.
(3) Therefore `NGA^∀max` does **not** require an external stream: a finite program can present a fabric with no computable maximal branch.
(4) Whether a finitely presented (or uniform local-rule) fabric can satisfy `GA^∀max` — positive innovation rate `ι>0` on **every** maximal branch — is **[OPEN]** in this note. If every maximal branch of such a fabric is ML-random (which would give `ι≥1`), `GA^∀max` would hold; the question is whether the branch space of a finitely presented fabric can be a nonempty `Π^0_1` class all of whose members have positive Kolmogorov rate. This is not settled here.

**Proof sketch.** (1)–(2): `T` is computable, so `C_T` is computably presented; its maximal configurations are exactly the infinite paths through `T`; by (1) none is computable, so every maximal trace is noncomputable. (3) Immediate. (4) The `Π^0_1`-class formulation is a translation of "maximal histories of a finitely branching finitely presented fabric"; it is recorded as an open recursion-theoretic boundary, not claimed. **Qualification.** `C_T` is a computable rooted configuration structure; compiling its decidable tree membership into a *uniform finite local-rule* fabric (ULRF) via a universal CA/rewriting simulation is a finite-program construction in the sense of Wave-4 T2 C2, but the full compilation is not written out here. The claim in (3) is for finite-program presentation, not for a verified ULRF table.

**Consequence for the semantics.** Conflict-robust `NGA` is weaker than conflict-robust `GA` and can be achieved by effective branching without selecting any branch; `GA^∀max` requires positive rate on every branch. C4 satisfies neither robust predicate (computable zero branch), the Kleene fabric satisfies robust `NGA` (no computable branch) but its branches need not have positive innovation rate, and no example of conflict-robust `GA` without a noncomputable stream is constructed here. The Wave-4 statement "conflict-robust `GA` needs an incompressible oracle on every cofinal branch or unbounded description across branches" remains **unproved for GA** and is **refuted for NGA**.

---

## 5. Conflict order `ρ`, prime multiplicity `β`, and branch divergence

**Definitions (inherited).** For a configuration family `𝓒`, `N(𝓒)={F⊆E:F∉𝓒, and every proper subset of F lies in 𝓒}`; the **conflict order** is `ρ(𝓒)=sup{|F|:F∈N(𝓒)}` in the finite/hereditary case (Wave-2 T3 Prop. 3; vGP Def. 5.2.5 inherited **[W2]**), and may be reported relative to the literal rooted family or its hereditary closure (the Rensink distinction; Wave-4 R10). For a stable event structure, `[e]_x` is the least configuration in `x` containing `e` when it exists, and the **prime multiplicity** is `β(e)=|{[e]_x:x∈𝓒,e∈x}|` (Wave-2 T3; Wave-3 T3 Theorem 1). `β(e)=1` for all `e` is the prime/unique-past condition.

**Proposition 5.1 (order/multiplicity blindness to generativity) [D].**

| Fabric | `ρ` (hereditary) | `β` | `|Max|` | max branch height | `CG_∀max` | `GA^∃` | `GA^∀max` |
|---|---|---|---|---|---|---|---|
| C4 binary tree | `2` | `1` everywhere | `2^{ℵ_0}` | infinite | yes | yes (incompressible path) | no (zero branch) |
| W6 conflict-branch antichain | `2` | `1` everywhere | `ω` | finite, unbounded across branches | no | no infinite chain | no |
| Winskel disjunctive cause (3 events) | `2` | `β(2)=2`, `β(0)=β(1)=1` | `3` | finite | no | no | no |
| Parity triple literal configuration family | `3` | `1` everywhere | finite | finite | no | no | no |

*Sources/checks.* C4 literal/hereditary counts and `β≡1` were checked on the depth-3 truncation (§8) and follow directly for the full tree; W6 counts checked on `n≤3`; Winskel values recomputed (`|Max|=3`, `β(2)=2`); parity values are Wave-4 R10 (`6` literals, `23` configurations, `7` minimal forbidden sets of sizes `2` and `3`, `ρ=3`, `β=1`).

**Corollaries.**
1. **`ρ` does not bound branching or generativity.** `ρ=2` is compatible with `2^{ℵ_0}` maximal histories and unbounded height (C4), with infinitely many finite branches (W6), and with zero generativity (Winskel finite). High `ρ=3` can coexist with `β=1` and no generativity (parity). The generativity-relevant multiplicity is the **branch spectrum** and the structure of `T_prog`, not conflict order.
2. **`β` does not bound future divergence.** `β` counts *convergent* role branching (distinct causal pasts of the same event token across histories). C4 has `β=1` everywhere but continuum many *divergent* futures; the Winskel structure has `β(2)=2` with finitely many histories. Hence `β=1` (prime event structure) does not imply determinism, unique maximal history, or conflict-robust generativity. What `β(e)>1` does control is **type coherence**: the same token `e` has distinct complete primes `[e]_x`, so no single global causal past or global module type exists; conflict-robust semantics must quantify over the fiberwise types `τ_x` (Wave-3 T2 Def-B2), and `β(e)=1` is necessary for a global type on the original token, not for generativity.
3. **Conflict order controls finite-arity gluing, but not branch height.** For finite hereditary `S_2`-closed families, `ρ≤2` is equivalent to: every finite set all of whose 2-subsets are configurations is itself a configuration (Wave-2 T3 Prop. 3 **[W2]**). Thus at `ρ≤2` and coherence, pairwise-compatible local modules glue; at `ρ≥3` they need not. The parity triple is the minimal witness: three local modules pairwise agree on overlaps and every pair of underlying events is compatible, but the triple is not a configuration (Wave-3 T2 Theorem 2; Wave-4 R10). Promotion of branch-local generativity on a finite pairwise cover therefore succeeds under `ρ≤2`+coherence+chain-local finiteness and fails at `ρ=3` through a finite minimal obstruction. By contrast, C4/W6 show that failure of *height* promotion occurs already at `ρ=2`, driven by infinite branch divergence or infinitely branching chain trees, not by finite conflict arity. This separates the two obstructions exactly.

**Proposition 5.2 (no `(ρ,β)` promotion theorem) [D].** There is no implication, in either direction, between `(ρ,β)` and `GA^∀max`/`CG_∀max` within rooted configuration structures: C4 (`ρ=2,β≡1`) has `CG_∀max ∧ ¬GA^∀max`; parity (`ρ=3,β≡1`) and Winskel (`ρ=2,β(2)=2`) have no generativity; and the table shows `ρ` and `β` are independent of one another (`ρ=2,β>1`; `ρ=3,β=1`). Any claim that generativity is controlled by conflict order or prime multiplicity is therefore false without further hypotheses.

---

## 6. Literature, prior art, and provenance

- **[P] van Glabbeek, R. J. and Plotkin, G. D., "Configuration Structures" (1995; PDF).** URL `https://homepages.inf.ed.ac.uk/gdp/publications/Conf_Struct.pdf`. Fetched and read this pass: Def. 1.1 p. 2 (set system/configuration structure), Def. 1.5 p. 3 (`L(E)` left-closed and `S(E)` secured configurations), Def. 1.8 p. 4 (rooted iff `∅∈C`), Def. 1.9 p. 4 (finitary iff all configurations finite). Used for carrier definitions and the non-hereditary/rooted distinction; no novelty claimed.
- **[P] Bauer, A., "König's Lemma and Kleene Tree" (3 May 2006).** URL `https://math.andrej.com/wp-content/uploads/2006/05/kleene-tree.pdf`. Fetched and read this pass: Lemma 2.1 p. 2 (König: every infinite binary tree contains an infinite path), Theorem 3.5 p. 7 (Kleene [Kle52]: there exists an infinite computable tree without a computable infinite path; proof by diagonalizing a partial computable function against all total computable functions, pp. 5–7). Used for the Kleene-tree boundary in §4; no novelty claimed.
- **[W2] Winskel, G., "Event Structures" (1987), and Wave-2 T3.** Disjunctive causation/stable event structures, prime multiplicity `β`; Winskel Example 1.2.2 pp. 331–332 and Example 1.2.7 p. 333 as recorded in Wave-3 T2; vGP Def. 5.2.5 `S_2`/conflict order `ρ` via Wave-2 T3 Prop. 3. Inherited through prior-wave notes (not re-fetched this pass); locators retained with that qualification.
- **[W3]/[W4] Internal results used.** Wave-3 T1 D3–D6 (`GA`, innovation rate, finite-description U2), D8 (conflict-robust `CG`), Theorem 1–3; Wave-3 T2 Def-B2 (fiberwise types), §2.2 (`CG`, `CBG`, `CG_∀max`, `UA`), Theorem 1 (directed-union collapse), Theorem 2 (parity global-section obstruction); Wave-4 T2 U0–U3 and C4; Wave-4 T1 D1–D7 (`NGA`, quantifier table, conflict-robust `NGA` marked OPEN); Wave-4 R10 (parity literal dictionary `ρ=3,β=1`).
- **[S] Search lead only, not load-bearing.** Adams, Zenil et al., "Formal Definitions of Unbounded Evolution and Innovation Reveal Universal Mechanisms for Open-Ended Evolution in Dynamical Systems," *Scientific Reports* 7 (2017), DOI `10.1038/s41598-017-00810-8`, abstract-level lead distinguishing unbounded evolution from innovation; not read in full and not used for any theorem. Banzhaf et al. (2016) open-endedness as model-relative novelty is inherited from Wave-3 T1 **[W3]**.

**Novelty assessment.** Configuration structures, event structures, König's lemma, Kleene trees, Kolmogorov innovation, and the parity/local-section obstruction are prior or inherited. Candidate contributions of this note: (i) the explicit five-level semantic ladder S1–S5 and its separation by W6/C4; (ii) the full C4 resolution as an *existence-yes / actual-no / robust-no / a.s.-under-supplied-measure-yes* boundary; (iii) Theorem 3.1–3.2, the exact König promotion criterion for structural capacity and the hereditary-innovation criterion for conflict-robust `GA`; (iv) the Kleene-tree split between conflict-robust `NGA` (achievable by a computable fabric without stream) and conflict-robust `GA` (open) for finitely presented fabrics; (v) Proposition 5.1–5.2 separating `ρ`, `β`, branch spectrum, and generativity. No broad literature-first claim is made.

---

## 7. Residual risks, open problems, and manifest

**Residual risks.**
1. `GA` and `NGA` depend on a declared computable type encoding `e`, universal machine `U`, and (for `τ`) an operational equivalence that can be effectively presented (Wave-3 T1 A3). All quantifier statements in §1–§4 are relative to those declarations; no encoding-free generativity predicate is claimed.
2. Theorem 3.2 uses a uniform `(ε_x,c_x)` per maximal history `x`; this is exactly what `ι_x>0` gives, and no uniform-in-`x` constant is asserted. `GA^∀max` does not require a common `ε` across branches.
3. The Kleene fabric `C_T` is a computable rooted configuration structure; its compilation to a uniform finite local-rule fabric (ULRF) with a fixed finite rule table is only argued in the finite-program sense (via universal simulation), not constructed or verified as a ULRF. The conflict-robust `NGA` conclusion is stated for finitely presented rooted configuration structures.
4. The failure of the converse of Theorem 3.2 without chain-local finiteness is exact at the level of progressively-typed chain trees, but realization of the infinitely branching tree witness by a uniform local-rule fabric satisfying `CG_∀max` is **[OPEN]**.
5. The fair-coin almost-sure statement for C4 uses the standard Martin-Löf randomness fact (μ-a.e. sequence has `K(prefix)≥n−O(1)`); it is inherited context and not load-bearing for the no-go resolution. The measure itself is supplied structure.
6. Conflict order is reported both literally and relative to hereditary closure; the literal rooted C4 family has minimal non-faces of size 1 (down-closedness of configurations is not heredity), while its hereditary closure has `ρ=2`. The table's `ρ` column is the hereditary value, following Wave-2 T3 Prop. 3's hypothesis.
7. No geometry, dimension, emergent object, quantum, or quantum-gravity claim is made. The note addresses semantics and finite combinatorial conditions only.

**Open problems.**
- Is there a finitely presented (or ULRF) fabric with `GA^∀max` (positive innovation rate on every maximal branch) and no external stream? Equivalently, can the branch space of a finitely presented fabric be a nonempty `Π^0_1` class every member of which has positive Kolmogorov rate? (The Kleene tree settles the analogous question for `NGA` negatively, i.e. no stream needed.)
- Does a conflict-robust `NGA` fabric with a *uniform finite local rule* and no state-dependent oracle exist without a finite-program universal simulation? (Finite-program presentation suffices by §4.)
- Sharp relation of the hereditary-innovation tree to the conflict order of the *type-extension* family (not the event-conflict family); in C4 the type-extension tree is binary and `ρ_event=2`, size coincidence is not a theorem.

**Changed files.** Created `notes/computation_as_spacetime/wave5/T3_conflict_generativity_boundary.md`; no other file modified; no commit; no staged files.

---

## 8. Local validation (inline Python, not committed)

`python3` enumeration of the depth-3 C4 truncation and the `n≤3` W6 truncation, plus recomputation of Winskel `β`:

- C4 depth `≤3` (including root `r`): `|E|=15`, `|C|=16`, `|Max|=8`; literal minimal non-faces `14` of size `{1}` (all non-root singletons); hereditary-closure minimal non-faces `71` of size `{2}`; `β(w)=1` for every event.
- W6 `n≤3`: literal minimal non-faces sizes `{1}`; hereditary-closure minimal non-faces `11` of size `{2}`; `|Max|=3` (branches `n=1,2,3`; the full family has `ω` maximal histories all finite).
- Winskel 6-configuration example: `|Max|=3`, `β(0)=β(1)=1`, `β(2)=2`.

These checks certify only the finite prefix counts, `β` values, and minimal non-faces; the infinite statements are hand proofs as recorded above.
