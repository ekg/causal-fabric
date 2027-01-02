# Wave-5 T15 — Generativity Semantics and Effective Presentability

*Research-worker note, Wave 5. Strict 18-minute timebox. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `WAVE5_BRIEF.md`, Wave-4 `T1_encoding_free_generativity.md`, `T2_uniform_rule_generativity_obstruction.md`, and `SYNTHESIS_WAVE4.md` §1–2, §11. Only this file created; no other edits; no commit; no staged files.*

**Evidence tags.** **[P]** primary text fetched/read this pass (quotes/theorem numbers/pages verified); **[B]** bibliographic data or inherited primary read, not re-fetched; **[D]** definition, theorem, proof or counterexample of this note; **[OPEN]** unresolved.

---

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Sustained generativity—continued construction of organization that survives and accumulates rather than one-shot computation, copying, or noise—must be a property of a *causal fabric*, not of a supplied encoding, observer, or schedule. Wave 4 left two live formal defects: (i) `GA`/`NGA` were used under an unqualified existential semantics while T2 C4 (free binary tree) showed the uniform-rule obstruction is false existentially; (ii) `NGA` was declared only for effectively presentable operational types, without an exact effective-presentability/equivalence-decidability condition, and the T1 density no-go was proved only for trace predicates. This note settles the semantics, gives the presentability condition, and locates exactly where the trace density theorem does and does not generalize.
2. **Alternatives and assumptions tested.** (a) Existential `∃` over maximal histories; (b) conflict-robust `∀` over infinite maximal histories with `∃` chain in each; (c) deterministic/unique history (the T2 U2 semantics); (d) actual-history pointed semantics `(F,h)`, either as a two-place predicate or after canonicalization; (e) trace predicates vs pointed-fabric predicates; (f) effective presentation with decidable semantic equivalence vs arbitrary quotient presentations; (g) density under effective extension property (EEP) vs failure via a Kleene tree. Assumptions declared: classical-definite event structures (H1), progressive chains (H2), effective type syntax (H3), finitely branching/finite-code local rules where stated, no global clock except the declared CA specialization.
3. **Advance / boundary / failure.** Advance: exact quantifier matrix and collapse/separation theorems (Prop. 1, Thms S1–S2, and the semantics verdict); the presentability criterion (EP1)–(EP3) with decidable equivalence `~`, giving a normal form, an injective acceptable numbering, and exact `Π^0_3` complexity for `NGA` (Prop. EP1, Cor. EP1.1, Thm. EP2, Prop. EP3); a general EEP density criterion (Thm G1), positive cases for trace and unpointed fabrics (Thm G2), and a pointed-fabric counterexample from the Kleene tree (Thm G3–Cor. G4). Boundary/corrections: T1 Prop. 2.2 ("`NGA` false on all finite presentations") holds for pointed presentations with a computable designated chain, not for an unpointed finite-rule fabric; conflict-robust `NGA` is satisfiable by a computable Kleene-tree fabric, so it is not a finite-description obstruction; plain existential semantics is refuted. Failure would be claiming a fabric-level density theorem for pointed predicates, or claiming `NGA` certifies external structure under nondeterministic semantics.
4. **Avoiding proxy progress.** The load-bearing content is one semantic separation (det/effective-history vs `∃∃`/`∀∞∃`) and one exact obstruction (failure of effective König's lemma). No theorem count, table row, lab score, or Lean count is treated as progress on the central question.
5. **Unresolved / redirection.** Whether a finite-description fabric can satisfy conflict-robust `GA^{∀∞∃}` is left open; `Π^0_3`-completeness of `NGA` is not claimed; decidability of full contextual/intervention operational equivalence is not established; the EEP characterization of restricted fabric classes is not exhausted. The semantic findings redirect the next stage: any Wave-5/6 claim of the form "finite uniform rule cannot generate" must state which quantifier and which presentation notion (pointed vs unpointed, det vs `∀∞∃`) it uses, and any density claim must state EEP or stay trace-determined.

---

## 1. Carrier and exact semantic variants

We inherit the classical-definite carrier of Wave-2 T1, Wave-3 T1, and Wave-4 T1/T2.

**D1 (Carrier).** A causal fabric is a stable labelled event structure `F=(E, Con, ⊢, λ)`. `Conf(F)` is the set of configurations (consistent secured sets), `Max(F)` the maximal configurations. Modules, strict constructional extension `⊏`, and operational type `τ(M)` are as in Wave-2 T1 Defs. 1–4 and T1 D1. An **infinite progressive chain** in `x` is a sequence `A=(A_0, A_1, …)` with `A_i ⊏ A_{i+1}`, each `A_i` a module contained in `x`, and all `τ(A_i)` declared; `Ch(F,x)` denotes the set of such chains. A **maximal infinite configuration** is an `x∈Max(F)` admitting an infinite progressive chain (`Ch(F,x)≠∅`); `Max_∞(F)⊆Max(F)` denotes this subset. (If `Max_∞(F)=∅`, the fabric has no sustained history; conflict-robust predicates below include a non-vacuity conjunct.) Hypothesis **(H2)** (progressive chain, pairwise distinct types) and **(H1)** (classical-definite carrier) are assumed throughout; **(M)** `Max_∞(F)≠∅` where needed.

**D2 (Trace and the two trace properties).** For `x∈Max_∞(F)` and `A∈Ch(F,x)`, the **trace** is `t(F,A)=(τ(A_0), τ(A_1), …)`. Fix an effectively presented type class `(Syn, ⟦·⟧, ~)` as in §3 (or, provisionally, an acceptable numbering `ν` as in T1 D2). Then
\[
\mathrm{Comp}:=\{t:\exists\text{ total computable }f\ \forall n\ \nu(f(n))=t_n\},
\]
\[
\Theta_{\mathrm{NGA}}:=\{t:t\notin\mathrm{Comp}\},\qquad
\Theta_{\mathrm{GA}}:=\{t:\liminf_n K_e(t_0\#\cdots\#t_n)/n>0\}
\]
for a declared computable encoding `e` (T1 D2, D5–D6; T2 D-G). `GA` is encoding-relative; `NGA` is the encoding-free candidate on an effectively presented type class.

**D3 (Semantics `Q`).** For a trace property `Θ⊆U_eff^N` and a fabric `F`, define:
\[
\begin{aligned}
\Theta^{\exists\exists}(F) &\ :⇔\ \exists x\in\mathrm{Max}_\infty(F)\ \exists A\in\mathrm{Ch}(F,x):\ t(F,A)\in\Theta,\\
\Theta^{\forall\infty\exists}(F) &\ :⇔\ \mathrm{Max}_\infty(F)\neq\varnothing\ \land\ \forall x\in\mathrm{Max}_\infty(F)\ \exists A\in\mathrm{Ch}(F,x):\ t(F,A)\in\Theta,\\
\Theta^{\exists\forall}(F) &\ :⇔\ \exists x\in\mathrm{Max}_\infty(F)\ \forall A\in\mathrm{Ch}(F,x):\ t(F,A)\in\Theta,\\
\Theta^{\forall\infty\forall}(F) &\ :⇔\ \mathrm{Max}_\infty(F)\neq\varnothing\ \land\ \forall x\in\mathrm{Max}_\infty(F)\ \forall A\in\mathrm{Ch}(F,x):\ t(F,A)\in\Theta .
\end{aligned}
\]
- **Deterministic (`det`).** If `F` has a unique maximal infinite configuration `Max_∞(F)={x*}` and a designated (or canonical) chain `A*∈Ch(F,x*)`, set `Θ^{det}(F):=[t(F,A*)∈Θ]`; if only uniqueness of `x*` is assumed, set `Θ^{det}(F):=Θ^{\exists\exists}(F)`, which equals `Θ^{∀∞∃}(F)`.
- **Actual-history (`act`).** A pointed fabric is `(F,h)` with `h∈Max_∞(F)` designated (actual history). Define
\[
\Theta^{act}(F,h):⇔ h\in\mathrm{Max}_\infty(F)\ \land\ \exists A\in\mathrm{Ch}(F,h):\ t(F,A)\in\Theta .
\]
If the actual history is a designated chain `A_h` rather than a maximal configuration, `Θ^{act}(F,A_h):=[t(F,A_h)∈Θ]`.

The labels `∃∃`, `∀∞∃`, `∃∀`, `∀∞∀`, `det`, `act` are used below as `NGA^{Q}` and `GA^{Q}`. The Wave-4 T1 variant `NGA_B` (directed lower ideal with a coherent chain) is a separate quantifier, not identical to any of these, and is not settled here.

**Proposition 1 (quantifier facts).** Assume (H1), (H2).
1. `Θ^{∀∞∀} ⇒ Θ^{∀∞∃} ⇒ Θ^{∃∃}` and `Θ^{∀∞∀} ⇒ Θ^{∃∀} ⇒ Θ^{∃∃}`.
2. If `Max_∞(F)={x*}` (so `Ch(F,x*)≠∅` by D1), then `Θ^{∀∞∃}(F) ⇔ Θ^{∃∃}(F)`; if in addition all chains in `Ch(F,x*)` have the same trace (in particular if `Ch(F,x*)` has a unique element), then `Θ^{∀∞∃}=Θ^{∃∃}=Θ^{∃∀}=Θ^{∀∞∀}=Θ^{det}`. (If a cofinal chain is designated but other chains may have different traces, only the designated-chain `det` value is determined.)
3. `Θ^{∃∃}(F) ⇔ ∃h∈Max_∞(F) Θ^{act}(F,h)` and `Θ^{∀∞∃}(F) ⇔ (Max_∞(F)≠∅ ∧ ∀h∈Max_∞(F) Θ^{act}(F,h))`. Thus existential and conflict-robust semantics are the two projections of the two-place actual-history predicate over `Max_∞(F)`.
4. `Θ^{∃∀}` and `Θ^{∀∞∃}` are incomparable in general: for `Θ=Θ_NGA`, a single compatible maximal configuration containing a computable tower and an oracle tower satisfies `∀∞∃` but not `∃∀` (there is a computable chain), while a fabric with a maximal configuration all of whose chains are noncomputable and another with a computable chain satisfies `∃∀` but not `∀∞∃`.
5. `Θ^{∃∀}` and `Θ^{∀∞∀}` are **chain-family sensitive**: changing which modules are admitted into `Ch(F,x)` changes the verdict even when `x` is unchanged. They are therefore not used as the primary conflict-robust notion; `∀∞∃` only requires existence of one witnessing chain per infinite maximal configuration.

*Proof.* Immediate from the definitions; (2) is the collapse of the `∀x/∃x` quantifier when `Max_∞` is a singleton, plus equality of traces; (3) is rewriting `∃x∈Max_∞`/`∀x∈Max_∞` using the definition of `act`; (4) is the indicated two-configuration witness. `□`

**Remark (empty `Max_∞`).** Without the non-vacuity conjunct, a finite fabric would satisfy `Θ^{∀∞∃}` and `Θ^{∀∞∀}` vacuously. The conjunct is part of the definition, not a theorem. T1's `UA`/`CG` non-vacuity considerations are inherited.

---

## 2. Semantics settlement: what survives determinism, what survives conflict-robustness, what fails existentially

The central semantic question is: under which `Q` does a finite description (finite uniform rule + finite seed/data, no external stream) imply a generativity obstruction? The answer is not uniform across `Q`.

**Theorem S1 (deterministic / effectively generated history: obstruction survives).** Assume (H1), (H2), (H3) and that `(F,A)` is a pointed fabric with `Max_∞(F)={x*}`, designated chain `A*∈Ch(F,x*)` (or a canonical chain), and a finite description `π` that computes the fabric, the chain, and the sequence of finite type presentations `c=(c_n)`. Assume `(Syn, ⟦·⟧, ~)` satisfies EP1–EP2 of §3 (so `~` is decidable). Then:
1. `NGA^{det}(F)` is **false**: `c` is computable, so `c∈\mathrm{Comp}` (take `f(n)=c_n`).
2. `GA^{det}(F)` is **false**: `K(T_n) ≤ L + 2 log n + O(1)`, hence `liminf_n K(T_n)/n=0` (T2 U2 proof, verbatim hypotheses).
Consequently, under deterministic or effectively generated actual-history semantics, finite descriptions satisfy neither `GA` nor `NGA`.

*Proof.* (1) is immediate from computability of `c` and EP2 (or T1 Prop. 2.2 for the pointed trace). (2) is T2 U2: a universal machine with `π` and a self-delimiting code of `n` simulates the rule to stage `n`, applies `e`, prints `T_n`; length `L+K(n)+O(1)`. `□`

**Theorem S2 (existential and conflict-robust semantics: the finite-description obstruction fails for `NGA`, and the T2 C4 refutation transfers).** Assume (H1), (H2), and the growing-interface finite-table type class of §3 (EP1–EP2 satisfied; every finite port table has a code).
1. **(Free binary tree; T2 C4.)** Let `C4` be the uniform binary-branching event structure on `{0,1}^{<ω}` with sibling conflict and label `λ(wb)=b`, no oracle. Then:
   - `GA^{∃∃}(C4)` is true (an incompressible path gives positive rate) and `NGA^{∃∃}(C4)` is true (some path is noncomputable).
   - `GA^{∀∞∃}(C4)` and `NGA^{∀∞∃}(C4)` are false (the all-zero path has computable trace and zero rate).
   - Hence existential semantics is refuted for the T2 U2 claim (as recorded in T2 C4), and existential `NGA` is satisfied by a finite rule with no external stream.
2. **(Kleene-tree fabric; conflict-robust `NGA`.)** Let `T⊆{0,1}^{<ω}` be an infinite computable binary tree with no computable infinite path (Bauer 2006, Thm 3.5, p. 7; Kleene 1952; equivalently `[T]` is a nonempty `Π^0_1` class with no computable member, e.g. `DNC_2`, Patey §3.3 Thm 3.7). Let `π_T` be a finite program deciding `T`. Define `E_T`: events are nodes `w∈T`; `wb` is enabled by `{w}` iff `wb∈T`; sibling subtrees conflict; `λ(wb)=b` (last bit). For an infinite path `p∈[T]` and `n≥1`, let `A_n(p)` be the causal past of `p↾n` together with `n` output ports carrying the bits `p↾(n)`; its operational type is the finite constant-vector table `p↾(n)` in the growing-interface class. Then:
   - `Max_∞(E_T) = {p : p∈[T]}` and every `p∈[T]` is noncomputable.
   - For every `p∈[T]`, the chain `A(p)=(A_1(p), A_2(p), …)` is progressive and its trace computes `p`; hence `t(E_T,A(p))∈Θ_NGA`. Therefore `NGA^{∀∞∃}(E_T)` holds.
   - `E_T` is finitely described: the tree `T` is computable and the event structure is generated by the finite program `π_T`; at the uniform-rule level, the T2 C2/C3 compilation (Rule 110 universal simulation from a finite seed, with free branch bits and deadlock on rejected prefixes) gives a finite `q,a,L` realization with unbounded interface/volume and **no external stream**.
   - `NGA^{act}(E_T,p)` holds for every `p∈[T]`, but the pointing `p` is noncomputable extra data; no pointed presentation `(E_T,p)` is finitely presentable.
   - **Dead ends:** a computable binary tree in which every node has a child admits a computable path by choosing the least child in the tree; hence any computable tree with no computable path has dead-end nodes. These are finite maximal configurations of `E_T`, excluded from `Max_∞`. If one quantifies over *all* maximal configurations (the unqualified variant without `Max_∞`), the corresponding conflict-robust `NGA` fails on those dead ends; this is why the infinite-history qualifier `Max_∞` (or a designated infinite history) is essential. The dead-end caveat does not affect `NGA^{∃∃}` or `NGA^{act}(E_T,p)` for infinite `p`.
3. **(Actual history is two-place.)** `GA^{act}(C4,0^\infty)` is false while `GA^{act}(C4,p)` is true for an incompressible path `p`; `NGA^{act}(E_T,p)` is true for every `p∈[T]`. Thus `act` alone is not a fabric-level property; it becomes one only after determinism/canonicalization or quantification over histories (Prop. 1(3)).
4. **(Consequences.)**
   - Under `∃∃`, `NGA` and `GA` are both satisfied by finitely described free-branching fabrics; neither is a certificate of non-effective structure or external streams.
   - Under `∀∞∃`, `NGA` is still satisfied by the finitely described Kleene-tree fabric `E_T`; conflict-robust `NGA` is therefore **not** a finite-description obstruction. Only deterministic/effectively generated-history `NGA` (Theorem S1) has that reading.
   - Under `∀∞∃`, whether a finite-description fabric can satisfy `GA^{∀∞∃}` is **[OPEN]** here: the T2 U2 bound only controls computable histories, and a computable tree can have only noncomputable branches. (The deterministic `K(T_n)` bound does not apply to noncomputable branches.)
   - T1 Prop. 2.2's statement "`NGA` is false on all finite presentations" is exact for **pointed finite presentations with a computable designated chain** (T1 D3); the unpointed `E_T` is finitely presentable and satisfies `NGA^{∃∃}` and `NGA^{∀∞∃}`. This is a scope correction, not a refutation of T1's trace theorems.

*Proof.* (1) C4 construction is T2 C4; incompressible path exists by counting (T1 Thm 3); all-zero path is computable. (2) `E_T` event relations are decidable because `T` is computable; `[T]≠∅` by König's lemma (Bauer Lemma 2.1, p. 2); `[T]` has no computable member (Bauer Thm 3.5, p. 7); the port table of `A_n(p)` is finite and computes `p↾(n)`, so a computable enumeration of the trace would compute `p`, contradiction. Unpointed finite presentation: `π_T` computes `E_T` (events `w∈T` and the decidable enabling/conflict relations). Uniform-rule compilation via T2 C2/C3. The dead-end observation is the one-line least-child argument. (3) immediate from the definitions and (1)–(2). (4) from (1)–(3) and T1 D3. `□`

**Exact verdict on `GA`/`NGA` semantics.** Let `Q` range over the six semantics. Then:
- `NGA^Q` is **false on all effectively presented pointed fabrics** for `Q∈{det, act with computable h}`; it is **not** a finite-description obstruction for `Q∈{∃∃, ∀∞∃, act with arbitrary h}` (C4, `E_T`).
- `GA^Q` is **false on finite descriptions** for `Q∈{det, act with computable h}` (T2 U2); it is **false** for `Q=∃∃` (C4) and for `Q=∀∞∃` on C4; its status for `Q=∀∞∃` on general finite-description fabrics is **[OPEN]**.
- Therefore the only semantics under which T2's "finite uniform rule without a stream cannot generate" is a fabric-level theorem is **deterministic** or **effectively generated actual-history** (or `act` with a history supplied by the rule). A non-effectively-generated actual history is extra data, and should be named as such.
- For a one-place fabric-level *universal* property under nondeterminism, use `∀∞∃`; but it must be paired with a property that is not automatically supplied by a computable tree with no computable paths. `NGA` fails this test; `GA` is the natural candidate but its finite-description status is open.
- For encoding-free trace generativity, T1's `NGA` remains exact as a **trace** predicate on a designated chain; for a fabric-level reading matching T1's intended exclusion of preprogramming, it is the `det`/effective-history predicate, not the `∃∃`/`∀∞∃` one.

---

## 3. Effective presentability and equivalence decidability for `NGA`

T1 H7 declared `NGA` only for chains whose types lie in `U_eff`, and T1 O3 asked whether operational equivalence can be decidable on a useful class so that `NGA` is arithmetical rather than undefined. We now make the condition exact.

**D4 (Presented type class).** A **presented type class** is a pair `(Syn, ⟦·⟧)` where `Syn⊆N` is a computable set of finite syntactic codes for operational interfaces/modules and `⟦·⟧:Syn→U` is a surjection onto the operational types under the declared intervention semantics. Write `c~c' :⇔ ⟦c⟧=⟦c'⟧`. A **coded chain** in a fabric `F` is a sequence `c=(c_n)∈Syn^N` with `⟦c_n⟧=τ(A_n)` for each `n`. A pointed fabric `(F,A)` is **effectively presented** if a finite program computes `F`, the chain `A`, and a code map `n↦c_n`.

**Conditions.**
- **(EP1) Effective syntax.** `Syn` is computable, decoding a code to its finite presentation is computable, and `⟦·⟧` is surjective onto the operational types realized in the class `𝔽_*` of pointed fabrics under study.
- **(EP2) Equivalence decidability, (ED).** `~` is decidable on `Syn`: there is a total computable `eq:Syn×Syn→{0,1}` with `eq(c,c')=1 ⇔ c~c'`.
- **(EP3) Code map.** Every `(F,A)∈𝔽_*` comes with a coded chain `c(F,A)∈Syn^N` (not assumed computable). This is the formal content of T1 H7; it is a declared domain condition, not an encoding choice.
- **(EP4) Effective recoding.** An effective recoding is a computable bijection `ρ:Syn→Syn` with computable inverse that preserves `~` (`c~c' ⇒ ρ(c)~ρ(c')`), inducing a map on classes. `NGA` is required to be invariant under all such recodings and under computable translations between two presented type classes.

**Proposition EP1 (normal form; sharpness of ED).** Let `Syn` be computable and `~` an equivalence relation on `Syn`. The following are equivalent:
(i) `~` is decidable (EP2);
(ii) there is a total computable `nf:Syn→Syn` such that for all `c,c'`,
\[
nf(c)\sim c\qquad\text{and}\qquad (c\sim c'\ \Leftrightarrow\ nf(c)=nf(c')).
\]
*Proof.* (i)⇒(ii): set `nf(c)=μd\,[d\sim c]`, the least code equivalent to `c`. Decidability of `~` makes the search computable and it halts at `d=c`; if `c~c'` the least equivalent code is the same, and conversely `nf(c)=nf(c')` gives `c~nf(c)=nf(c')~c'`. (ii)⇒(i): decide `c~c'` by comparing `nf(c)` and `nf(c')`. `□`

**Corollary EP1.1 (numbering and invariance).** Under EP1–EP3 and ED:
1. `NF={c:nf(c)=c}` is decidable; its increasing enumeration is a computable bijection `ν:N→NF`, hence an injective acceptable numbering of the quotient `U_eff=Syn/~`.
2. For any two presented type classes `(Syn,⟦·⟧,~)` and `(Syn',⟦·⟧',~')` with computable translations `t:Syn→Syn'`, `t':Syn'→Syn` satisfying `⟦t(c)⟧'=⟦c⟧`, `⟦'t'(c')⟧=⟦c'⟧`, the predicate `Comp` and hence `NGA` are invariant (compose enumerating functions with `t` and `t'`).
3. Any two acceptable numberings related by computable translations are related by a computable bijection (Rogers's acceptable numbering theorem for partial computable functions, as recorded in Rodenburg §20 p. 2; for the quotient see (1)); thus T1's "encoding-free modulo acceptable numbering" is realized by EP1–EP2.

**Theorem EP2 (exact arithmetical level of `NGA`).** Assume EP1–EP3 and ED. For an oracle point `c=(c_n)∈Syn^N`, define
\[
\mathrm{Comp}(c):⇔\exists e\ [\varphi_e\text{ total}\ \land\ \forall n\ (\varphi_e(n)\sim c_n)],\qquad \mathrm{NGA}(c):⇔\neg\mathrm{Comp}(c).
\]
Then:
1. **(Representative independence.)** If `c_n~c'_n` for all `n`, then `NGA(c)⇔NGA(c')`.
2. **(Effective recoding.)** `NGA(ρ(c))⇔NGA(c)` for every effective recoding `ρ`.
3. **(Complexity.)** `Comp(c)` is `Σ^0_3(c)` and `NGA(c)` is `Π^0_3(c)`.
4. **(Effective presentations.)** If `c` is computable — in particular if `(F,A)` is effectively presented — then `NGA(c)` is false.
5. **(No finite certificate.)** On any presented type class with infinitely many classes, `NGA` is neither open nor closed in the trace topology and is not decidable (T1 Prop. 2.5 and Thm. 4 carry over verbatim).
*Proof.* (1) If `f` enumerates `c` up to `~`, it enumerates `c'` up to `~`; the condition `∀n (φ_e(n)~c_n)` depends only on the `~`-classes. (2) `ρ` is computable with computable inverse, so `φ_e` enumerates `ρ(c)` iff `ρ^{-1}∘φ_e` enumerates `c`. (3) `Tot(e)` is `Π^0_2`; with `~` decidable, `∀n∃s(T(e,n,s)∧out(s)∼c_n)` is `Π^0_2`; their conjunction is `Π^0_2`, and `∃e` gives `Σ^0_3(c)`; complement is `Π^0_3(c)`. (4) take `f(n)=c_n`. (5) T1 Prop. 2.5/Thm 4. `□`

**Proposition EP3 (what fails without ED).** If `~` is not decidable, then:
1. There is no total computable normal form `nf` satisfying Prop. EP1(ii) (contrapositive of Prop. EP1). Hence the quotient `U_eff=Syn/~` need not have a computable injective numbering or a computable transversal; a computable quotient presentation by a noncomputable equivalence relation is the general case (Godziszewski–Hamkins 2017, Definition 1.1; Observation 1 and Thm 2 show how the complexity of the quotient equality can carry the structure).
2. `NGA` can still be *stated* relative to `~` by `¬∃` total computable `f ∀n (f(n)~c_n)`, but it is only arithmetical relative to an oracle deciding `~`: if `A` decides `~`, `Comp` is `Σ^0_3(A)` and `NGA` is `Π^0_3(A)`. If `~` is not arithmetical, `NGA` is not arithmetical in `c`.
3. For the underlying semantic equivalence, this is not a technicality: full contextual/intervention equivalence "same behavior under all contexts/interventions" over an unbounded context class can be as hard as program equivalence; no decidability is claimed. Without a declared decidable refinement (e.g., bounded interfaces/tables) or an oracle for `~`, there is no absolute effective `NGA` predicate.
*Proof.* (1) Prop. EP1. (2) The oracle for `~` decides the matrix `φ_e(n)↓ ∧ out(s)~c_n`; the quantifier count of Thm EP2(3) relativizes. (3) A standard observation about unbounded-context equivalence; no theorem about a specific calculus is claimed. `□`

**Useful EP+ED classes (non-vacuity and prices).**
1. **Bounded static-port class** (T2 D-T): finite `Γ`, fixed interface bound `m`, type = behavior relation `Beh(M)⊆Γ^{≤m}×Γ^{≤m}`; `~` is equality of finite relations, decidable; the type set is finite (`≤2^{N_m^2}`, `N_m=Σ_{j=0}^m |Γ|^j`, T2 U1), so every progressive chain of distinct types is finite and `NGA` is **false/empty** on this class. ED holds but `NGA` is vacuous.
2. **Growing-interface static-port class:** `m` unbounded; a type is a finite port-indexed behavior table (canonicalized by sorting port names); `~` is decidable equality of canonical tables; `Syn` is the computable set of finite tables; `U_eff` is countably infinite and contains infinite progressive chains (e.g., `n`-port constant-0 tables, all distinct). `NGA` is `Π^0_3` and non-vacuous as a trace predicate. This is the natural home for the W8 oracle tower and for `E_T`'s port-vector modules.
3. **Bounded-support structural/timing class:** type = isomorphism class of finite labelled event structures of support size `≤V` (with a declared interface/readout), `V` unbounded; finite isomorphism is decidable, so EP2 holds; `Syn` computable via canonical finite codes; `U_eff` countably infinite. `NGA` is `Π^0_3`. This class makes the structural/timing reading of T2 precise, at the price that the "type" records the whole finite support.
4. **Full observational equivalence (unbounded contexts):** EP1 may hold if there is a computable syntax and surjection `⟦·⟧`, but EP2 is generally not known/expected; only oracle-relative `NGA` or a decidable-approximation/refinement is available. This is the exact open boundary of T1 O3.

**Exact presentability condition (C-EP).** `NGA` is an absolute, effective, encoding-free trace predicate on a class `𝔽_*` of pointed fabrics with designated chains **exactly when** there exist `(Syn,⟦·⟧)` and a code map `c(F,A)` satisfying (EP1)–(EP3) and `~` is decidable (EP2/ED). Under (C-EP), `NGA` is `Π^0_3` in `c`, invariant under effective recodings and acceptable numberings, and false on every effectively presented pointed fabric. Without ED only the oracle-relative version exists; without (EP1)/(EP3) `NGA` is undefined (T1 H7). This answers T1 O3.

---

## 4. General fabric-level density: EEP criterion, positive cases, and the pointed Kleene-tree counterexample

T1's density no-go is a theorem about the **trace space** `T_prog`. It says: every nonempty cylinder `[s]` (finite progressive type prefix) contains a computable trace, so no nonempty open trace predicate excludes all preprogrammed towers. The question (T1 O1) is whether a *fabric-level* version holds for predicates on pointed fabrics.

**D5 (Finite-diagram topology).** Fix a class `𝔽` of fabrics, possibly equipped with a finite rule code `π∈Π` from a computable set and possibly with a pointed infinite maximal history `h∈Max_∞(F)`. A **finite pointed diagram** is a tuple `D=(π, D_0, s)` where `π` is a finite rule code (optional), `D_0` is a finite labelled partial event structure (events, labels, enabling, conflict, with an induced-substructure embedding), and `s` is a finite initial segment of the designated history (optional). Define the cylinder
\[
[D]:=\{(F,h)\in\mathbb{F}: D_0\hookrightarrow F\text{ as an induced finite subdiagram},\ \pi\text{ is a rule code of }F,\ h\text{ extends }s\}.
\]
Open sets are arbitrary unions of cylinders. For unpointed fabrics omit `h,s`. The **trace topology** is the special case in which cylinders constrain only a finite prefix `s` of the type trace.

**Definition EEP (effective extension property).** `𝔽` has EEP if every nonempty cylinder `[D]` contains a fabric that is effectively presentable in `𝔽` (for pointed fabrics: a finite program computes `F`, `h`, and the designated chain; for unpointed: a finite program computes `F`).

**Theorem G1 (EEP density criterion).** In the finite-diagram topology:
1. If `𝔽` has EEP, every nonempty open predicate `P⊆𝔽` contains an effectively presentable member of `𝔽`.
2. Conversely, if `𝔽` fails EEP at a nonempty cylinder `[D]`, then `P=[D]` is a nonempty open predicate containing no effectively presentable member.
Thus EEP is necessary and sufficient for the density conclusion in a cylinder topology.

*Proof.* (1) Choose `(F,h)∈P`; by openness there is `[D]` with `(F,h)∈[D]⊆P`; by EEP pick an effectively presentable member of `[D]`. (2) `[D]` is open by definition and nonempty by assumption; no effectively presentable member by failure of EEP. `□`

**Theorem G2 (positive cases).**
1. **Trace topology.** Assume (H3) in the form: `U_eff` has infinitely many pairwise distinct effective types, so every finite progressive prefix `s` can be extended by fresh types. Then EEP holds for the trace topology: given `s`, enumerate pairwise distinct effective types not occurring in `s` and append them (T1 Prop. 2.5/Lemma 1); the resulting trace is computable, realized by a preprogrammed tower `W7(f)`. Hence every nonempty open trace predicate contains a computable trace; this is exactly T1 Thm. 1. It applies to any trace property `Θ` (including `GA` and `NGA`) as long as the predicate is trace-cylinder open; conflict-robust predicates are not trace-cylinder open.
2. **Unpointed finite-rule fabrics.** Suppose `𝔽` is the class of unpointed fabrics generated by finite rule codes (or is closed under disjoint union with a computable progressive specimen `W7`), and cylinders may include the finite rule code. Then EEP holds: for `D=(π, D_0)` (with `π` including any finite seed/initial data) let `F_π` be the canonical full event structure of all finite derivations of `π`; since `π` is finite and its local transition relation is finite, `F_π` is computable and contains `D_0` whenever `[D]≠∅`. (In the disjoint-union-closed case, take `F_D=D_0⊔W7`, computable if `D_0` is finite and `W7` is the computable specimen.) Hence every nonempty open unpointed fabric predicate contains a computable unpointed fabric.
3. **What is not claimed.** `NGA^{∃∃}` and `NGA^{∀∞∃}` are not open in this unpointed finite-diagram topology (a finite diagram cannot certify that no computable trace/branch exists), so Theorem G2(2) does not contradict the fact that the computable unpointed Kleene-tree fabric `E_T` satisfies them. Density guarantees a computable member in every nonempty *finitely positively witnessed* class; it does not say every fabric property is finitely positively witnessed.

**Theorem G3 (counterexample: pointed density fails).** Let `T` be the Kleene tree of Bauer Thm. 3.5 (an infinite computable binary tree with no computable infinite path; `[T]≠∅` by König's lemma, Bauer Lemma 2.1). Let `π_T` be a finite program deciding `T`, and let `E_T` be the event structure of Theorem S2(2). Let `𝔽_*` be the class of pointed uniform-rule fabrics `(F,h)` with rule code `π_T` and `h∈Max_∞(F)`. Then:
1. The cylinder `[π_T, ε]` (rule `π_T`, no prefix beyond the root, designated history infinite) is nonempty: each `p∈[T]` gives `(E_T,p)`.
2. Every `h` in any `(F,h)∈[π_T,ε]` is an infinite path through `T`, hence noncomputable (Bauer Thm. 3.5). Thus every member of `[π_T,ε]` has noncomputable actual trace; in particular `[π_T,ε]⊆NGA^{act}`, and the unpointed fabric of every member satisfies `NGA^{∀∞∃}`.
3. No `(F,h)∈[π_T,ε]` is effectively presentable as a pointed fabric: a finite program computing `h` would compute an infinite path `p∈[T]`, contradicting Bauer Thm. 3.5.
4. Therefore `[π_T,ε]` is a nonempty finitely positively witnessed pointed-fabric predicate with no effectively presentable pointed member. EEP fails for `𝔽_*`, and the pointed-fabric density theorem is false. The same holds for `[π_T,s]` for any finite prefix `s∈T`.
5. **Not trace-determined.** The finite type prefix along the initial modules of `E_T` is trivial (e.g. one port with label `ε`); the rule code `π_T` is what forbids computable continuations. Any trace cylinder `[s']` containing a branch trace also contains computable traces by T1 Lemma 1, but those traces are not realized by any fabric with rule `π_T`. Thus Theorem G3 does not contradict T1's trace theorem; it identifies the exact extra ingredient (a finite rule code in the finite diagram) absent from the trace topology.

*Proof.* (1) `[T]≠∅` by König's lemma since `T` is infinite and finitely branching. (2) A maximal configuration of a tree event structure with sibling conflict is a chain of prefixes, hence an infinite path `p∈[T]`; no such `p` is computable. (3) A finite presentation of `(F,h)` supplies a program enumerating `h` and its labels; from it one reads `p`, contradiction. (4) immediate. (5) as stated. `□`

**Corollary G4 (the trace theorem does not generalize to pointed fabric predicates).** The T1 density no-go generalizes to (i) all trace-cylinder open predicates (Theorem G2(1)) and (ii) unpointed finite-rule/disjoint-union-closed fabric predicates satisfying EEP (Theorem G2(2)); it **fails** for pointed fabric predicates with finite rule constraints on the designated infinite history (Theorem G3). The exact dividing hypothesis is EEP, whose failure is equivalent here to the existence of an infinite computable finitely branching tree with no computable infinite path — the failure of effective König's lemma (Bauer Thm. 3.5; Patey Thm. 3.7 for the `Π^0_1` form). If finite diagrams are forbidden to include rule codes, EEP can be restored for disjoint-union-closed classes (Theorem G2(2)); thus the statement "the density theorem generalizes" is topology-dependent, not only predicate-dependent.

**Corrections to T1/T2 and answers to T1 O1–O3.**
- **T1 Prop. 2.2.** "`NGA` false on all finite presentations" is exact for *pointed* finite presentations with a computable designated chain (T1 D3). The unpointed `E_T` is finitely presentable and satisfies `NGA^{∃∃}` and `NGA^{∀∞∃}`; no contradiction, but the phrase needs the pointed/designated-chain qualifier.
- **T1 O1.** Answered negatively for pointed predicates (Thm. G3) and conditionally positively for unpointed/trace predicates (Thms. G1–G2); the exact extra hypothesis is EEP.
- **T1 O2.** Conflict-robust `NGA` is definable (`NGA^{∀∞∃}`) and is realized by the computable Kleene-tree fabric `E_T`; hence it is not a finite-description obstruction. The obstruction survives only in `det`/effective-history semantics (Thm. S1). A general compactness/cofinality criterion for the directed-lower-ideal variant `NGA_B` remains open.
- **T1 O3.** Answered by (C-EP): EP1–EP3 plus decidable `~`; normal form/injective numbering (Prop. EP1), `Π^0_3` level (Thm. EP2), and the ED-failure boundary (Prop. EP3).
- **T2 U2.** Its exact semantic scope is deterministic or effectively generated actual history; it does not extend to `∃∃` (T2 C4) or to `∀∞∃` for `NGA` (`E_T`), and its extension to `∀∞∃` for `GA` is open.

---

## 5. Exact claims / hypotheses ledger

| Claim | Statement | Exact hypotheses | Status |
|---|---|---|---|
| Q1 | Six semantics `∃∃, ∀∞∃, ∃∀, ∀∞∀, det, act` and implication/collapse/projection laws (Prop. 1) | (H1) event structures, (H2) progressive chains, `Max_∞` nonempty where stated | [D] |
| Q2 | Deterministic/effectively generated history: finite description ⇒ `NGA^{det}` false and `GA^{det}` false | (H1)–(H3), unique `x*`/designated chain, finite `π` computing type code sequence, EP2 | [D] from T2 U2 |
| Q3 | Free binary tree C4: `GA^{∃∃}` and `NGA^{∃∃}` true, `∀∞∃` false | free binary branching, unbounded interface/volume, finite uniform schema, no oracle | [D] (T2 C4) |
| Q4 | Kleene tree `E_T`: `NGA^{∀∞∃}` true from finite rule, no external stream; dead-end nodes exist; `Max_∞` needed for conflict-robust reading | computable infinite finitely branching `T` with no computable path (Bauer Thm 3.5); growing-interface finite tables; free branching; unbounded interface/volume | [D] |
| Q5 | `act` is two-place; only deterministic/effectively generated `act`, or quantification over histories, gives a fabric-level predicate | pointed `(F,h)`, `h∈Max_∞(F)` | [D] |
| Q6 | EP1–EP3 + ED ⇒ computable normal form, injective numbering, invariance, `NGA` `Π^0_3(c)`, false on effectively presented pointed fabrics | computable `Syn`, surjective `⟦·⟧`, code maps `c(F,A)`, decidable `~` | [D] |
| Q7 | Without ED no computable normal form; `NGA` only oracle-relative/possibly non-arithmetical | `~` undecidable/non-arithmetical | [D] |
| Q8 | Bounded static ports: finite type set, `NGA` empty; growing-interface tables and finite-support isomorphism: EP+ED, countably infinite, `NGA` `Π^0_3` | declared type semantics (T2 D-T) | [D] |
| Q9 | EEP ⇒ density; failure of EEP ⇒ nonempty open predicate without effectively presentable member | finite-diagram topology (rule codes optional) | [D] |
| Q10 | Trace topology and unpointed finite-rule/disjoint-union classes satisfy EEP; trace density is T1 Thm 1 | (H3) fresh effective types; finite rule code; closure/disjoint specimen | [D] |
| Q11 | Pointed uniform-rule fabrics fail EEP at `[π_T,ε]`; trace theorem does not generalize to pointed rule-constrained predicates | Kleene tree `T`, finite rule code in finite diagram, designated infinite history, free branching | [D] |
| Q12 | Corrections: T1 Prop. 2.2 needs "pointed/designated-chain"; T2 U2 is det/effective-history only; `E_T` realizes conflict-robust `NGA` | as in Q4, Q6 | [D] |
| O-A | Finite-description `GA^{∀∞∃}` existence | finite rule, free branching, `Max_∞` | [OPEN] |
| O-B | `Π^0_3`-completeness of `NGA` | EP1–EP3 + ED; standard completeness reduction not supplied | [OPEN] |
| O-C | Decidability of full observational/contextual operational equivalence on a useful unbounded class | unbounded intervention contexts | [OPEN] |
| O-D | General characterization of EEP beyond trace/unpointed/pointed examples; `NGA_B` under `Max_∞` | arbitrary fabric classes | [OPEN] |

**Quantifier notes.** (a) `Max_∞` is the set of maximal infinite configurations, not all maximal configurations; finite dead ends in a Kleene-tree event structure are why this matters. (b) `∀∞∃` is the weak conflict-robust form ("every infinite maximal history admits a witnessing chain"); `∀∞∀` is stronger and chain-family sensitive (Prop. 1(5)) and is not claimed for `E_T`. (c) No probability, prior, observer, metric, dimension, or physical lift is used anywhere in this note.

---

## 6. Literature and prior-art ledger (verified this pass)

*External items below were fetched and read this pass at the stated locations; inherited internal Wave-4 items are marked [B]. No novelty claim is made for the ingredients; the contributions of this note are the semantic settlement (Prop. 1, Thms S1–S2 and the semantics verdict), the presentability criterion (EP1–EP4, Prop. EP1, Cor. EP1.1, Thm. EP2, Prop. EP3), and the EEP density criterion/counterexample (Thms G1–G3, Cor. G4).*

- **[P] Andrej Bauer, "König's Lemma and Kleene Tree," note, 3 May 2006, 8 pp.** URL `https://math.andrej.com/wp-content/uploads/2006/05/kleene-tree.pdf`. Fetched and read this pass. Verified statements: Lemma 2.1 (König: an infinite binary tree contains an infinite path, p. 2); Theorem 3.2 (no computable enumeration of total computable functions, p. 5); Theorem 3.3 (existence of a partial computable diagonal `d` such that every total computable `f` differs from `d` somewhere, p. 5); **Theorem 3.5 (Kleene [Kle52])** "There exists an infinite computable tree without a computable infinite path," p. 7, with explicit construction of the Kleene tree `K` and proof that every computable infinite `α` has a prefix not in `K`; Theorem 3.6 (computable open cover of the computable Cantor space with no finite subcover, p. 8). Original source cited there: S. C. Kleene, "Recursive functions and intuitionistic mathematics," *Proceedings of the International Congress of Mathematicians, Cambridge, Mass., 1950*, Vol. 1, AMS 1952, pp. 679–685. Relevance: exact negative answer to "every nonempty computable finitely branching tree has a computable branch"; supplies the tree `T` for Theorem G3 and the `E_T` construction; also Theorem 3.2 is the standard countability/non-effective-enumeration backdrop.
- **[P] Ludovic Patey, *Computability Theory* lecture notes, lesson "Computable members" (`Π^0_1` classes).** URL `https://learning.ludovicpatey.com/courses/pi01-classes/computable-members/`. Fetched and read this pass. Verified statements: Proposition 3.1 (Kreisel basis theorem: every nonempty `Π^0_1` class has a member computable in `∅'`, §3.1); Proposition 3.4 (every isolated member of a `Π^0_1` class is computable); Corollary 3.6 (every countable nonempty `Π^0_1` class has a computable member; a nonempty `Π^0_1` class without a computable member is perfect and has continuum many members); **Theorem 3.7 (`DNC_2` is a nonempty `Π^0_1` class without a computable member)**; **Exercise 3.9** (the index set of computable trees `T_e` such that `[T_e]` has a computable member is `Σ^0_3`). Relevance: confirms existence of a nonempty `Π^0_1` class with no computable member (alternative to Bauer's Kleene tree) and the standard `Σ^0_3` count matching Theorem EP2(3) (our complexity is for the code sequence of a presented trace, not the tree index set).
- **[P] Pieter Rodenburg, *Recursion Theory* notes (University of Hamburg), §20 p. 2.** URL `https://www.math.uni-hamburg.de/home/khomskii/recursion/notes6.pdf`. Fetched and read this pass. Verified: §20 "Acceptable numberings" defines a numbering `ρ:ω→P` of partial computable functions as acceptable if there are computable `f,g` with `φ_{f(x)}=ρ_x` and `ρ_{g(x)}=φ_x` for all `x`, and states the **Acceptable Numbering Theorem (Rogers)**: for any acceptable numbering `ρ` there is a computable permutation `h` with `ρ_{h(e)}=φ_e` for all `e`. Original book: Hartley Rogers Jr., *Theory of Recursive Functions and Effective Computability*, McGraw-Hill, 1967 (bibliographic data only [B]; page in book not independently verified). Relevance: the invariance clause of Cor. EP1.1(3); T1 already invoked Rogers for acceptable numberings.
- **[P] Michał Tomasz Godziszewski and Joel David Hamkins, "Computable quotient presentations of models of arithmetic and set theory," arXiv:1702.08350v1 (27 Feb 2017).** URL `https://arxiv.org/html/1702.08350v1`. Fetched and read this pass. Verified: definition of a **computable quotient presentation** = a computable structure on `ℕ` plus an equivalence relation `E` on `ℕ`, *not necessarily computable*, which is a congruence and whose quotient is isomorphic to the given structure; Observation 1 (every consistent c.e. theory in a functional language admits a computable quotient presentation by an equivalence relation of low Turing degree); Theorem 2 (no nonstandard model of arithmetic has a computable quotient presentation by a c.e. equivalence relation). Relevance: confirms that quotients by noncomputable equivalence relations are the general case and that the complexity of quotient equality is substantive; motivates EP2 (ED) as the exact condition for computable normal forms and absolute `NGA`.
- **[B, internal / inherited] Wave-4 `T1_encoding_free_generativity.md`** (D1–D7, H1–H7, Lemma 1, Thm 1–4, Prop. 2.2, 2.5, O1–O3), **Wave-4 `T2_uniform_rule_generativity_obstruction.md`** (D-U, D-T, D-G, U0–U3, C1–C4), **`SYNTHESIS_WAVE4.md` §1–2, §11.16–17, §14.1(b)**. Internal reports, not external primary evidence; used for definitions, resource tuple, and inherited results. Wave-4 T1's K-trivial strictness remark is not used or re-verified here.
- **Search queries this pass:** "computable infinite binary tree with no computable path Kleene tree Π01 class"; "nonempty Π01 class with no computable members completions of PA DNR"; "computable points Baire space Sigma^0_3 complete descriptive complexity"; "computable quotient presentation equivalence relation decidable numbering Rogers acceptable numbering"; "pruned computable tree no computable path"; "set of computable reals Sigma^0_3 complete". Result: Bauer PDF, Patey notes, Rodenburg notes, Godziszewski–Hamkins HTML fetched as primary/lecture texts; the rest were leads only and are not relied on. No exact prior statement of the pointed EEP/Kleene-tree density counterexample or of the EP+ED `Π^0_3` criterion was found; no broad novelty claim is made beyond this lane's exact formulations.

---

## 7. Residual risks, open problems, validation, manifest

**Residual risks.**
1. **Semantics dependence is now explicit and cannot be dropped.** Any reader who quotes T1's "`NGA` false on all finite presentations" or T2's "finite uniform rule cannot generate" without `det`/effective-history or without the pointed/designated-chain qualifier will overstate the result. The exact corrected statements are Q2, Q4, Q12.
2. **The Kleene-tree fabric `E_T` uses free nondeterminism and unbounded interface/volume.** It is a finite description of an event structure (and compiles to a finite uniform CA + finite seed via T2 C2/C3), but it is not a bounded-interface, bounded-volume fabric; T2 U1/U0 are untouched. Its `NGA^{∀∞∃}` truth rests on every *infinite* branch being noncomputable; dead-end branches are finite and excluded by `Max_∞`.
3. **The uniform-rule compilation of `E_T`** is via T2's Rule-110/oracle-boundary architecture with the finite program `π_T` in the seed and free branch bits; no hand-enumerated small transition table is supplied. The event-structure version is exact and sufficient for all theorems here; the CA-table version is inherited architecture, not re-verified this pass.
4. **Arithmetical level.** Theorem EP2(3) proves the `Σ^0_3`/`Π^0_3` upper bound under decidable `~`. `Π^0_3`-completeness is not claimed; no reduction is supplied. If `~` is only oracle-decidable, complexity relativizes as in Prop. EP3; no general arithmetical classification is claimed for non-arithmetical semantic equivalence.
5. **`GA^{∀∞∃}` is not settled.** Whether a finitely described fabric can have every infinite maximal branch positive-rate (e.g. a `Π^0_1` class consisting only of positive-rate sequences) is left open. This does not affect the `NGA` or presentability/density conclusions.
6. **`∀∞∀` and `∃∀` are chain-family sensitive.** Their truth depends on which modules are admitted into `Ch(F,x)`; they are defined for completeness of the quantifier matrix but are not used as the primary conflict-robust semantics. A future note should fix a module/observation class before asserting any `∀∞∀` result.
7. **Density theorem scope.** EEP is necessary and sufficient for cylinder topologies. For non-cylinder topologies (e.g. compactness or closure conditions, homogeneous classes not closed under disjoint union), the characterization of EEP is not exhaustive. The trace density theorem remains exact and unaffected.
8. **Literature.** Bauer PDF, Patey notes, Rodenburg notes, Godziszewski–Hamkins HTML were fetched and read this pass. Rogers 1967 is bibliographic only; Kleene 1952 is cited through Bauer; `K`-trivial strictness from Wave-4 T1 is not used. No novelty claim is made for standard computability facts (Kleene tree, `DNC_2`, acceptable numberings, quotient presentations).

**Open problems.**
- (O-T15-1) Is there a finitely described uniform-rule fabric with `GA^{∀∞∃}` (every infinite maximal history admits a positive-rate chain)? Equivalently, can a nonempty `Π^0_1` class consist only of sequences of positive `K`-rate, and be realized by a finite rule? **[OPEN]**
- (O-T15-2) `Π^0_3`-completeness of `NGA` on the growing-interface static-port class; supply a many-one reduction. **[OPEN]**
- (O-T15-3) Decidability of full intervention/contextual operational equivalence on a useful unbounded class; or a sharp no-go. T1 O3 is answered only conditionally via EP2 (decidable refinement) or requiring an oracle. **[OPEN]**
- (O-T15-4) Exact EEP characterization for restricted classes (bounded-degree, homogeneous, connected, fixed-rule classes), and the status of `NGA_B` (T1's directed-lower-ideal quantifier) under `Max_∞`. **[OPEN]**
- (O-T15-5) Relative consistency/strength of the Kleene-tree construction in a constructive/type-theoretic setting is not studied; all results here are classical computability-theoretic. **[OPEN]**

**Validation.** Hand proofs only; no code, process, or Lean was run for this note. The construction of `E_T` and the cylinder `[π_T,ε]` use only the standard Kleene-tree theorem (Bauer Thm. 3.5) and König's lemma (Bauer Lemma 2.1), both read this pass. The normal-form equivalence (Prop. EP1), the `Σ^0_3` quantifier count (Thm. EP2(3)), and the EEP criterion (Thm. G1) are elementary and checked by hand. No finite computation is claimed or needed. If a reviewer wants a machine check, the finite-prefix extension in Theorem G2(1) and the dead-end least-child argument in Theorem S2(2) are finitely checkable toy facts; they illustrate syntax, not the computability/complexity claims.

**Changed files.** Created `notes/computation_as_spacetime/wave5/T15_generativity_semantics_presentability.md`; no other file modified; no commit; no staged files.

**Structure check.** §0 orientation; §1 carrier and six semantics; §2 semantic settlement theorems; §3 effective presentability/equivalence decidability and `Π^0_3` level; §4 general density criterion, positive cases, and pointed Kleene-tree counterexample; §5 exact claims/hypotheses table; §6 verified literature; §7 risks/open/validation/manifest.
