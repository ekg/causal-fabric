# W8-A — Constructional Dependence as a Second Relation: trace-level no-go, interventional repair dependence, and the task-implementation boundary

*Wave-8 lane W8-A, independent research-worker note. Read `DIRECTION.md` in full, `notes/computation_as_spacetime/wave8/WAVE8_BRIEF.md`, `notes/computation_as_spacetime/wave7/SYNTHESIS_WAVE7.md`, `W7-B`, `W7-F`, `W7-J`, `notes/computation_as_spacetime/wave6/W6-J_fresh_synthesis.md` §§4–5, and `W6-D` §§1–3 before writing. Only this file and the lab under `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/` were created; no prior file was modified; no commit; no staged files.*

**Evidence labels.** **[P]** primary text read in this pass (section/page stated); **[P→]** prior lane's verified primary-source ledger cited as such, not re-fetched; **[I]** internal prior note read in this pass (not re-proved unless restated); **[D]** definition, theorem, proof or judgment of this note; **[H]** hand proof; **[E]** exact finite computation in the W8-A lab; **[B]** boundary/counterexample; **[S]** search lead only (not load-bearing); **[O]** open. **Audit revision:** edited after the independent Wave-8 adversarial review to correct Lemma 2.6(b) (single-block-erasure hypothesis and multi-block counterexample), the `≼_impl` orientation in Theorem 4.2/Corollary 4.3, and the hypotheses/qualifications of Propositions 1.1–1.2; see `W8_AUDIT_FIXES.md`.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* organization — distinctions maintained, transformations continuing, new organization arising and interacting without annihilation — rather than one-shot computation, static persistence, preprogrammed towers or endless noise? Wave 7 concluded that the behavior-indexed realization relation `R` and its fiber constancy are a grammar, not a criterion; W7-F's `OG_0` is satisfied by a spectator-hardened version `H(T)` of *any* tree fabric including noise (`OG_0(H(T)) ⇔ GA^{∀∞∃}(F_T)`), and W7-F's `Const_1` was left as an undefined open option. W8-A asks the question W7-L redirected the cycle to: **what should a second relation `C`, beyond realization `R`, be so that "computation constructing computation" is exact and spectator hardening/raw noise are excluded — and what exact no-go or witness exists for the natural candidates?**

2. **Alternatives and assumptions held open.** (a) The W7-B/W6-J realization-fiber structure `(𝔅, ℜ, R, Obs, c)` with face-indexed behaviors (W7-J limit (1)); (b) W7-F's rooted tree-fabric carrier, `OG_0^{∀∞∃}`, `Pers`, `Rep^{loc}`, `Const_0` and damage/repair datum; (c) W7-J's task-first chromatic protocol-complex formulation and HKR task implementation; (d) a realization-level **interventional** relation defined from a declared damage/repair semantics (repair dependence); (e) a behavior-level **task refinement / black-box implementation preorder**; (f) Fontana–Wagner–Buss's strongly vs weakly constructive distinction and Mossio–Bich–Moreno's closure of constraints as conceptual prior art, not imported as definitions. No primitive global clock, foliation, metric, dimension, lattice, topology, physical substrate, quantum-gravity claim or observer frame is installed. The classical tree carrier and one-round protocol complexes are declared finite specializations. All encoding/cost/damage conventions are explicit.

3. **What counts as advance, boundary, or failure.** Advance: an exact obstruction showing why a natural second relation cannot do the job, or an exact witness separating spectator hardening and raw noise from a genuine two-relation organization. Boundary: an exact no-go naming the dropped hypothesis, the admissible encoding class, or the cost/damage convention. Failure: renaming `OG_0` or one of its components as `C`; claiming a second relation "captures organization" while it is a computable bolt-on or an encoding-dependent predicate; counting lab checks or theorems as progress on the central question; reading a supplied repair code, task or encoding as emergent.

4. **Avoiding proxy progress.** No scalar "organization score," theorem count, test count or bit-rate is offered as progress. The load-bearing tests applied below are: (i) is `C` a genuine relation on a different sort than `R` (behaviors-to-behaviors or module-roles-to-module-roles), not a functional of the type trace? (ii) is `C` non-vacuous (actual strict/incomparable witnesses)? (iii) does `C` exclude the W7-F controls `H(T)`, `F_B`, `E_{R_c}`, `W7`? (iv) is `C` robust under the computable recodings that defeated `OG_0`, or does it fail for a precisely located reason? (v) does the result respect the W7-F no-gos (`TotCont` vs novelty; full-stage repair vs novelty)?

5. **Unresolved and redirection.** The trace-level reading of `Const_1` is refuted as a robust criterion (Proposition 1.1–1.2), the interventional repair-dependence relation is non-vacuous and rigid but bolt-on-able (Theorem 3.5), and the task-implementation preorder is semantic but power-nonincreasing along a single-oracle chain (Theorem 4.2). The open target is now sharper: a **semantic** second relation that (a) is not preserved by finite product attachment, (b) can express joint use of two or more prior modules/resources, and (c) is paired with meaningful regularity or a restricted constructor class; or an exact no-go for that declared class. No claim of a completed criterion is made.

---

## 1. The W7-F boundary and two obstructions to trace-level `Const_1`

### 1.1 What W7-F left open (restated, not new)

Use W7-F's generativity datum: carrier modules `A_n` with types `τ(A_n)`, canonical prefix tables `v_{p↾n}`, restriction maps `res_n` with `Pers`: `res_n(τ(A_{n+1})) = τ(A_n)` and `A_n ⊏ A_{n+1}`; a constructor `Φ` with fresh symbols `θ_n ∈ Γ^{≤b}` (`Const_0`: `A_{n+1} ∈ Φ(A_n, θ_n)`); a damage family `𝔇` and a uniform local repair map `ρ` (`Rep^{loc}_{𝔇,𝒯}`); and novelty `Nov_e` = pairwise distinct types + positive rate `ι > 0` + non-preprogramming `¬Comp`, under the quantifier `∀∞∃` over `Max_∞`. `OG_0^{∀∞∃}` is the five-conjunct conjunction `Max_∞ ≠ ∅ ∧ ∀x ∈ Max_∞ ∃A [Pers ∧ Rep^{loc} ∧ Const_0 ∧ Nov_e]`. W7-F proved:

- `F_B = H(E_{R_c})` (3-replica block-hardened random-test stack) satisfies `OG_0^{∀∞∃}`, with `ι = 1`, `MLR-cof`, `Rep` for at most one (or two) deletions per block;
- spectator hardening `H` sends every computable tree `T` to a block-hardened stack with `OG_0(H(T)) ⇔ GA^{∀∞∃}(F_T)`, so `OG_0` accepts the hardened version of every positive-rate tree, including pure noise;
- `TotCont` + effective tree ⇒ computable greedy branch and `ι = 0` (W7-F Thm 5.2); full-stage local repair + observational Markov ⇒ fresh-input independence and computable trace (W7-F Thm 5.5); trilemma and dead-end necessity (W7-F Cor. 5.7);
- `Const_1` was named only as an option: *"requires infinitely many `n` at which the stage-`n+1` type is not decomposable as `(old type, fresh θ_n)` in the declared product decomposition—i.e., some component depends jointly on prior modules and `θ_n`"* (W7-F §2.2), with its exact encoding-independent form explicitly left `[O]` (W7-F §8.2).

**Question.** Is any trace-level reading of `Const_1` robust, and if not, what second relation can be exact?

### 1.2 Proposition 1.1 (nested-type collapse: multi-module dependence is type-invisible under `Pers`) `[D]`/`[H]`

Let `(A_n)` be any `Pers`-satisfying progressive chain, so that the declared restriction maps satisfy `res_n(τ(A_{n+1})) = τ(A_n)`. Write `res_{i,n} := res_i ∘ … ∘ res_{n-1}` for `i < n`. Then:

1. For every `i ≤ n`, `τ(A_i) = res_{i,n}(τ(A_n))`; the type sequence is a nested chain and every earlier type is a total computable function of the latest type (where `res_{i,n}` is part of the declared encoding).
2. Let `F` be any declared constructor expression at stage `n+1` that is a function of finitely many prior module types `τ(A_{i_1}), …, τ(A_{i_k})` and the fresh input `θ_n`. Then there is a function `G` such that
   \[
     F(\tau(A_{i_1}),\dots,\tau(A_{i_k}),\theta_n) \;=\; G(\tau(A_n),\theta_n)
   \]
   on every `Pers`-satisfying chain, namely `G(x,\theta) := F(\mathrm{res}_{i_1,n}(x),\dots,\mathrm{res}_{i_k,n}(x),\theta)`. If the declared constructor syntax is allowed to call the restriction maps `res_{i,n}` (which are part of the declared encoding), `G` is a syntactic constructor expression with the same declared operations. If the constructor syntax cannot call `res_{i,n}`, then `G` is only an **extensional** function on realized type values, outside that restricted syntax; the collapse remains true extensionally but not syntactically.
3. Consequently, **no condition on a stage transition that is a function of type values alone can distinguish "depends on several prior modules" from "depends on the latest type and the fresh input."** In particular, a `Const_1` clause whose content is "the new type is not a function of `(τ(A_n), θ_n)`" is false on every `Const_0` construction; and one whose content is "the new type depends on at least two earlier module types" is extensionally identical to one that depends on `τ(A_n)` alone.

*Proof.* (1) induction on `n − i`. (2) immediate substitution of (1). (3) a function of `(τ(A_n), θ_n)` is already a function of `(τ(A_n),θ_n)`; a constructor that reads extra prior types reads values that are computable from `τ(A_n)`. ∎

**Reading.** Proposition 1.1 is a structural consequence of `Pers`, not an encoding accident. It says: because maintenance requires earlier organization to survive *as a restriction of the current type*, information about any earlier module is already present in the latest type. A second relation that is meant to record "which prior modules are actually used" therefore cannot be defined as a functional of the observed type chain; it must be structural (on module occurrences or the repair/constructor map) or semantic (on task behavior). This is the first exact obstruction to W7-F's `Const_1` as a trace clause.

### 1.3 Proposition 1.2 (joint-checksum padding no-go for trace-level `Const_1`) `[D]`/`[H]`

Let a staged generativity datum have observed-type sets `T_n`, fresh-symbol sets `Θ_n`, and realized updates `(τ_n, θ_n) ↦ τ_{n+1}`, with a fixed declaration of which type coordinates are "old" and which are "new" (in the canonical table, old ports `1..n` and new port `n+1`).

**Definition (coordinate-separable presentation).** A stage transition is *coordinate-separable* if its new-stage type coordinates can be partitioned into `I_old ⊔ I_fresh` such that every coordinate in `I_old` is a function of the prior type `τ_n` alone and every coordinate in `I_fresh` is a function of the fresh symbol `θ_n` alone. `Const_1^{sep}` holds at stage `n` if no such coordinate partition exists. This is one exact formalization of W7-F's `Const_1` under a declared product decomposition; different formalizations are discussed below.

**Definition (joint-checksum transform `J`, recursive form).** Fix a computable `h: T × Θ → C` (e.g. for binary canonical tables, `h(τ,θ) = parity(τ) ⊕ θ`). The parent datum has realized updates `τ_{n+1} = Φ(τ_n, θ_n)`. Define the transformed types **inductively** by
\[
  \sigma_0 := \tau_0,\qquad b_m := (\theta_{m-1},\, h(\tau_{m-1},\theta_{m-1}))\ (m\ge1),\qquad
  \sigma_n := (\tau_n,\, b_1,\dots,b_n)\ (n\ge1).
\]
The stage-`(n+1)` update appends `(τ_{n+1}, b_{n+1})`; the restriction `res^J_n` drops the newest block `b_{n+1}` and restricts the parent component `τ_{n+1}` to `τ_n` using the parent restriction map, so `res^J_n(σ_{n+1}) = (τ_n, b_1,...,b_n) = σ_n` (the older `h`-blocks are kept). Let `J(X)` denote the staged datum obtained by applying this inductive transform at every stage, with the extra checksum coordinate protected by a 3-replica repair layer (so `Rep` is preserved under the declared damage class; if the parent already has local repair, the new checksum block gets its own independent replica repair).

**Hypotheses used below.** Say `X` is *branch-rich at every stage* if, for every stage `n` (with realized pair set `R_n ⊆ T_n × Θ_n`):
- **(N1)** some realized prior type `τ` co-occurs with two realized fresh symbols `θ ≠ θ'` for which `h(τ,θ) ≠ h(τ,θ')` (for the parity `h` and binary `θ`: both `0` and `1` occur for some `τ`, and the two `h` values differ);
- **(N2)** for each realized `θ`, there are realized prior types `τ, τ'` with `h(τ,θ) ≠ h(τ',θ)` (for the parity `h`: prior types of both parities occur with each `θ`).
Say `X` is *θ-recoverable* if **(R1)** every `θ_n` is computable from `τ_{n+1}` (as in canonical prefix tables, where `θ_n` is the newly appended port and all earlier types are restrictions).

**Proposition 1.2 (joint-checksum padding no-go; restricted form)**. Let `X` be a staged datum with computable `Φ` and computable restriction maps, satisfying (N1)–(N2) and (R1), with prefix-free encoding `e` (and `e_J` the computable encoding of the `J`-types), and let `h` satisfy the nondegeneracy in (N1)–(N2). Then:

1. `J(X)` is `Pers`-consistent: `res^J_n(σ_{n+1}) = σ_n`.
2. `Const_0` holds for `J(X)` with the same fresh-input bound `b` (the constructor computes `τ_{n+1}` and appends `(θ_n, h(τ_n,θ_n))`; computable).
3. `Rep^{loc}` holds for `J(X)` for the damage family consisting of the parent damage family plus at most one deleted copy per checksum block.
4. `Max_∞(J(X))` is in bijection with `Max_∞(X)` and finite dead ends correspond; `J` is computable and injective on type codes.
5. `K_{e_J}(\sigma_n) = K_e(\tau_n) + O(1)` under (R1) (the constant depends on the computable encodings, not on `n`): `σ_n` determines `τ_n` by projection, while (R1) and the computable restriction maps make `b_1,...,b_n` computable from `τ_n`, so the two type codes are mutually computable. Without (R1), appending `θ_n` at every stage can add `Θ(n)` bits and the `O(1)` identity can fail. Hence, under (R1), `J` preserves `ι > 0`, noncomputability of the trace and `¬Comp`; if `X` satisfies `OG_0^{∀∞∃}`, so does `J(X)`.
6. **`Const_1^{sep}` holds at every stage of `J(X)`** under (N1)–(N2): the checksum coordinate `h(τ_n, θ_n)` is neither old-determined (by (N1), fix `τ_n` and vary `θ_n`; `h` takes at least two values) nor fresh-determined (by (N2), fix `θ_n` and vary `τ_n`; `h` takes at least two values). Every coordinate partition into old/fresh blocks must place this coordinate on one side, so no partition exists.

In particular, for branch-rich `X = H(T)` (for example the canonical `R_c`-based witness, where every extendible prefix has both one-bit extensions realized; not every positive-rate tree automatically satisfies (N1)–(N2) at every stage, so this is a hypothesis on the chosen witness), `J(H(T))` satisfies `OG_0^{∀∞∃}` and `Const_1^{sep}` at every stage, while `OG_0(J(H(T)))` is equivalent to `OG_0(H(T))`, hence to `GA^{∀∞∃}(F_T)` by W7-F Prop. 4.4. Therefore **`OG_0 + Const_1^{sep}` still reduces to `GA^{∀∞∃}` on this padded family and accepts a spectator-hardened noise tree**; trace-level non-separability is achieved by a computable recoding and does not exclude spectator organization.

*Proof.* (1)–(3) are immediate from the recursive definition and the parent hypotheses. (4) each branch `p` yields one `J`-type sequence, and the type determines `p` via projection; injectivity on parent type codes follows from the projection to `τ_n`. (5) the finite map `(τ,θ) ↦ (τ,θ,h(τ,θ))` and the mutual computability of `τ_n` and `(b_1,...,b_n)` under (R1) give the Kolmogorov identity for prefix-free encodings. (6) by (N1), for some realized `τ` both `θ` values occur and `h(τ,θ)` differs across them, so the coordinate is not old-determined; by (N2), for each realized `θ`, realized `τ` with two `h`-values occur, so it is not fresh-determined. A coordinate partition assigns every coordinate to one side, contradiction. The `H(T)` statement combines (1)–(6) with W7-F Prop. 4.4. ∎

**Qualification (exact reading and role of the hypotheses).** Proposition 1.2 is a no-go for an **encoding-relative** clause: it says that if the admissible class of type encodings is closed under computable joint checksums (as is usual for "canonical tables" with extra ports or auxiliary coordinates), then `Const_1^{sep}` is satisfied by a recoding of a spectator stack. If the type class is frozen to exactly the canonical prefix tables `v_{p↾n}` (no extra coordinates), then `J(X)` is a different type class and `Const_1^{sep}` is simply false on `F_B` in that frozen class. So the theorem has exactly the content W7-F §7.6 predicted for its encoding-relative predicates: no encoding-independent trace-level `Const_1`. It does not say that `Const_1^{sep}` is unachievable within a fixed restricted presentation; it says such achievement is not evidence of non-spectator organization. The hypotheses are not automatic for arbitrary `X`: without (N1)–(N2), a single-branch deterministic `T` (one realized `(τ_n,θ_n)` per stage) makes every coordinate constant and hence both old- and fresh-determined, so `Const_1^{sep}` fails despite adding `h`; without (R1), padding `θ_n` can cost `Θ(n)` Kolmogorov bits. The canonical `R_c`-based `H(T)`/`F_B` witnesses (where every extendible prefix has both one-bit extensions realized) have the needed branch richness and θ-recoverability (canonical prefix tables), but the general statement is only for the declared hypotheses.

**Other trace-level readings.** (i) "new type not decomposable as `P(u(τ_n), v(θ_n))` for *arbitrary* maps `u,v`" is satisfiable by taking `u(τ)=τ`, `v(θ)=θ`, `P = J`; it is vacuous for every deterministic update. (ii) "new type not a product `τ_n × θ_n` with `τ_n` a retract" is impossible for any `Pers`-satisfying datum because `res_n` makes `τ_n` a retract of `τ_{n+1}`. (iii) "some new coordinate is not a function of `θ_n` alone" is exactly `Const_1^{sep}`-type and is defeated by `J`. So none of the natural trace-level readings gives a robust non-spectator condition.

### 1.4 Corollary 1.3 (what a second relation must be) `[D]`

A second relation `C` that can serve W8-A's purpose cannot be:
- a functional of `(R, Obs, c)` alone (it would not see the structural/repair facts), or
- a predicate on the observed type sequence `(τ(A_n))` (defeated by Proposition 1.1/1.2).

It must be either:
- **(Mode II, interventional/structural)** a relation on module occurrences defined from the declared damage/repair semantics (or constructor support), not read off the type trace; or
- **(Mode I, semantic)** a relation on behaviors/tasks defined independently of any one realization (e.g. HKR task implementation or carried-map refinement), which is not preserved by recoding.

Sections 2–3 formalize Mode II and construct an exact witness and its obstruction; Section 4 formalizes Mode I on W7-J's protocol complexes and proves its boundary.

---

## 2. Two-relation structures and exact axioms

### 2.1 Mode I: behavior-level implementation/refinement preorder

**Definition 2.1 (two-relation realization structure, behavior-level mode) `[D]`.** A tuple
\[
  \Sigma_{\mathrm{impl}} = (\mathfrak B, \mathfrak R, R, \mathsf{Obs}, c, \preceq)
\]
is a *two-relation realization structure* if `(𝔅, ℜ, R, Obs, c)` is a fibered realization structure as in W7-B §1.1 and `≼ ⊆ 𝔅 × 𝔅` satisfies:

- **(C0) Sort discipline.** `≼` is a relation on behaviors/tasks and is defined without reference to a chosen realization `r ∈ ℜ`.
- **(C1) Preorder.** `≼` is reflexive and transitive.
- **(C2) Implementation soundness.** For every declared model slice `ℜ^M ⊆ ℜ`, `(b ≼ b' ∧ ℜ^M_b ≠ ∅) ⇒ ℜ^M_{b'} ≠ ∅`. (A solver of `b` in model `M` yields a solver of `b'` in `M`.)
- **(C3) Strictness and incomparability.** There exist `b ≺ b'` (`b ≼ b'` and not `b' ≼ b`) and `b, b'` incomparable; `≼` is neither equality nor universal.
- **(C4) Non-reducibility to `R`/`Obs`.** There exist `b, b'` with `ℜ^M_b ≠ ∅` and `ℜ^M_{b'} ≠ ∅` and `b ≺ b'`; and `≼` is not determined by the fiber-status or observation data alone (there exist two pairs with the same fiber/nonemptiness and observation pattern but different `≼`-order, or a strict pair with identical full-edge observation data).
- **(C5) Constructive composition.** `≼` is witnessed by a declared composition/reduction operation: witnesses for `b ≼ b'` and `b' ≼ b''` compose to a witness for `b ≼ b''`.

**Definition 2.2 (task refinement preorder `≼_ref`) `[D]`.** For a finite process set `Π`, finite chromatic input complex `I`, and tasks `b = (I, O, Δ)`, `b' = (I, O', Δ')` in the sense of W7-J D2, define
\[
  b \preceq_{\mathrm{ref}} b'
  \iff
  \exists\ \text{color-preserving simplicial } f: O \to O'
  \text{ with } f(\Delta(\sigma)) \subseteq \Delta'(\sigma)
  \ \forall \sigma \in \mathcal C(I).
\]
Direction: `b` is *at least as strong as* `b'`; every carried decision map for `b` composes with `f` to one for `b'`.

**Proposition 2.3 `[H]`.** `≼_ref` satisfies (C0), (C1), (C2), (C5). *Proof.* Reflexivity by identity; transitivity by composition `g ∘ f`; soundness: if `δ: P → O` is a chromatic simplicial map carried by `Δ` (`δ(Ξ(σ)) ⊆ Δ(σ)`), then `f ∘ δ` is color-preserving simplicial and `f(δ(Ξ(σ))) ⊆ f(Δ(σ)) ⊆ Δ'(σ)`; constructive composition is composition of the witnesses `f`. ∎

**Relation to HKR black-box implementation.** Read directly from the 2011 draft of Herlihy–Kozlov–Rajsbaum, §3.7 p. 40: *"We say a task T implements a task S in a particular model if one can construct a protocol for S using read-write memory and a finite number of 'black boxes' solving T. If T implements S, but not vice-versa, then we say that S is weaker than T. Otherwise, they are equivalent."* In the published book §9.4 (locators verified by W7-J [P→]): set agreement implements weak symmetry-breaking (Thm 9.4.3 p. 256), not conversely (Thm 9.4.4 p. 260; Cor. 9.4.5), and the Moebius task separates them (2011 draft Theorem 3.7.5 p. 43 and Corollary 3.7.6 p. 44). Let `≼_impl` denote this relation oriented as "at least as strong as" (`b ≼_impl b'` iff a protocol for `b'` uses finitely many black boxes solving `b`). Then `≼_ref ⊆ ≼_impl`: given `f` and a `b`-black box, solve `b` and post-compose with `f`. Note that failure of a refinement map does **not** imply failure of general black-box implementation; `≼_ref` is a sufficient, exactly checkable subrelation.

### 2.2 Mode II: realization-level interventional repair dependence

**Definition 2.4 (repair-dependence datum) `[D]`.** A *finite block repair datum* is a tuple `(S, Q, W, obs, 𝔇, ρ)` where:
- `S` is a finite set of block roles (e.g. `S = {0, \dots, k-1}`);
- `Q` is a finite block alphabet (we use `Q = Σ = {0,1}^2 = {0,1,2,3}`);
- `W ⊆ Q^S` is a nonempty set of valid pristine block configurations, with observed-type map `obs: W → O` (types are behaviors; `obs` may be many-to-one in general, injective in our examples);
- `𝔇 ⊆ P(S)` is a damage family of block-erasure sets with `∅ ∈ 𝔇`;
- `ρ` maps each admissible survivor `u = w|_{S\setminus D}` (`w ∈ W`, `D ∈ 𝔇`) to a codeword `ρ(u) ∈ W` such that
  \[
    \rho(u)|_{S\setminus D} = u
    \qquad\text{and}\qquad
    obs(\rho(u)) = obs(w)\ \text{ for every }w\in W\text{ with }w|_{S\setminus D}=u.
  \]
  (`ρ` is deterministic and receives only the survivor `u` and the public rule; no target type, stage index or hidden oracle—the block-level form of W7-F's `Rep^{loc}`.)

**Definition 2.5 (repair-dependence relation `Dep_ρ`) `[D]`.** For `i ∈ S`,
\[
  \mathrm{Dep}_\rho(i) :=
  \left\{\, j \in S\setminus\{i\} :
  \begin{array}{l}
    \exists D \in \mathfrak D \text{ with } i \in D,\ j \notin D,\ \exists w,w' \in W:\\
    w|_{S\setminus(D\cup\{j\})} = w'|_{S\setminus(D\cup\{j\})}
    \ \land\ \
    \rho(w|_{S\setminus D})|_i \neq \rho(w'|_{S\setminus D})|_i
  \end{array}
  \,\right\}.
\]
Write `j \in Dep_ρ(i)` as `i \triangleleft_ρ j` (read: "repair of block `i` depends on block `j`"). Thus `Dep_ρ` is a directed relation on block roles; `j ∈ Dep_ρ(i)` means two admissible survivors for a damage erasing `i` and preserving `j` can agree on every other surviving block yet differ at `j`; the repaired content of `i` changes.

**Axioms (D0)–(D4) for Mode II `[D]`.**
- **(D0) Realization-side datum.** `(S,Q,W,obs,𝔇,ρ)` is part of the realization datum (or the grading `c`), not of `Obs`.
- **(D1) Irreflexivity.** `Dep_ρ(i) ⊆ S\setminus\{i\}` for all `i`.
- **(D2) Functional locality.** `Dep_ρ` is determined by `(W, 𝔇, ρ)` via survivor variation; it is invariant under block-role relabeling and alphabet relabeling, and uses no target oracle.
- **(D3) Factorability boundary.** If `ρ` is block-coordinatewise (each output block `ρ(u)_i` depends only on `u_i`), then `Dep_ρ(i) = ∅` for all `i`. If `W` is coordinate-injective (every single-block projection `π_i: W → Q` is injective—a *replication presentation*) **and the damage family contains only single-block erasures (`|D| ≤ 1`, `|S| ≥ 3`)**, then `Dep_ρ(i) = ∅` for every `i` and every deterministic type-restoring `ρ`. For multi-block damage the unrestricted claim is false; see the exact counterexample in Lemma 2.6(b).
- **(D4) Non-identifiability and non-vacuity.** `Dep_ρ` is not determined by `(R, Obs)`, block count, observed type set or damage family: the parity and replica three-block codes of Lemma 2.7 have the same observed type set, block count, block alphabet and damage family, but `Dep = K3` vs `∅`. `Dep_ρ ≠ ∅` is realizable (K3), and the minimum block count for a block of dependence degree `≥ 2` is three (Theorem 3.1–Corollary 3.2).

**Orientation/closure reading.** `i \triangleleft_ρ j` means `j`'s surviving content constrains the repair of `i`. A *mutual repair-dependence cycle* is a directed cycle in `Dep_ρ`; a *jointly dependent* organization is one where some block has `|Dep_ρ(i)| ≥ 2` (or every block in a strongly connected component has in- and out-degree at least 1, hence `≥ 2` when the component has size 3). This is a finite, interventional analogue of Mossio–Bich–Moreno's closure of constraints: read directly from the primary paper (Erkenntnis 78 (Suppl 2) 2013, DOI 10.1007/s10670-013-9507-7, p. 14), *"A system realizes closure if and only if it contains a set of structures C1, …, Cn acting as constraints ... such that, for each constraint Ci (at least some of) the boundary conditions required for the maintenance of the relevant emergent property Mi are determined by the causal action of another constraint Cj ..., whose maintenance depends in turn on the action of Ci."* The abstract similarly states a *"mutual dependence among them, and ... collectively able to self-maintain."* `Dep_ρ` is a formal repair-channel analogue of this mutual-dependence condition; it is not imported as the biological definition, and it is not claimed to capture self-maintenance in the full biological sense. Fontana–Wagner–Buss (Artificial Life 1 (1994), pp. 214, 216) distinguish weakly constructive systems (new agents appear stochastically) from strongly constructive systems (the encounter of two agents specifies a third, internal transformation); `Dep_ρ` is at most a formal repair-channel condition, and our positive witness `F_Δ` remains weakly constructive with respect to its novelty bits (Section 3).

**Lemma 2.6 (triviality under coordinatewise presentations or single-block-erasure coordinate-injective presentations) `[H]`.** (a) If `ρ` is block-coordinatewise, then for any `i` and `D \ni i`, `u_i = u'_i = \bot`, so `ρ(u)_i = ρ(u')_i`; hence `Dep_ρ(i) = ∅`. (b) **Single-block-erasure hypothesis.** Suppose `W` is coordinate-injective and `𝔇` consists only of damage sets with `|D| ≤ 1` (and `|S| ≥ 3`). Then `Dep_ρ(i) = ∅` for every `i` and every deterministic type-restoring `ρ`: for any `D ∈ 𝔇` with `i ∈ D` and `j ∉ D`, two admissible survivors `u, u'` agreeing outside `D ∪ {j}` agree on every block `t ∉ D ∪ {j}`; since `|D ∪ {j}| ≤ 2 < |S|`, at least one such `t` exists, and injectivity of `π_t` forces `u = u'`, hence `ρ(u) = ρ(u')` and no variation. (For `|S| = 2` and `|D| ≤ 1`, the single surviving-block case `D ∪ {j} = S` can occur; then `Dep_ρ(i) = {j}` with degree `1` only, as in Corollary 3.2(1).)

**Counterexample to the unrestricted multi-block statement `[H]`/`[E]`.** Without `|D| ≤ 1` the coordinate-injective conclusion is false. Take `S = {0,1,2}`, `Q = {0,1}`, `W = {(0,0,0), (1,1,1)}` (three-replica code; every single-block projection `π_i` is injective and `obs(w) = w_0` is injective), damage family `𝔇` containing `D = {0,1}` (e.g. all `D` with `|D| ≤ 2`), and `ρ` the unique replica completion. For `i = 0`, `j = 2`, `D = {0,1}`: the two survivors `u = (\bot,\bot,0)` and `u' = (\bot,\bot,1)` agree outside `D ∪ {j} = S` vacuously, while `ρ(u)|_0 = 0 \ne 1 = ρ(u')|_0`; hence `2 \in Dep_ρ(0)`. Exactly: for the family consisting of `D = {0,1}` alone, `Dep_ρ = {0:[2], 1:[2], 2:[]}`; for all `D` with `|D| ≤ 2`, `Dep_ρ = K3`; with only the single-block family `𝔇 = {∅,{0},{1},{2}}`, `Dep_ρ = ∅`. The parity-vs-replica Lemma 2.7 and the three-block rigidity Theorem 3.1 use only `𝔇 = {∅,{0},{1},{2}}`, so they are unaffected; the lab Part A records this exact counterexample and the empty single-block boundary. ∎

**Lemma 2.7 (parity vs replica: `Dep` is not determined by `(R, Obs)` or by block/type counts) `[H]`/`[E]`.** Let `Q = {0,1,2,3}` (each symbol is a pair of bits), `S = {0,1,2}`, `𝔇 = {∅, {0}, {1}, {2}}`, and let the observed type set be `{0,1,2,3}`.
- Parity code `W_par = {(a,b,a⊕b): a,b ∈ {0,1}}` (viewed in `Q^3` with symbols `0,1`), `obs_par(w) = 2w_0 + w_1`. The unique extension of any two-block survivor is the parity completion; `ρ` restores `obs`. Then `Dep_{ρ_par}(0) = {1,2}`, `Dep_{ρ_par}(1) = {0,2}`, `Dep_{ρ_par}(2) = {0,1}` (`K3`).
- Replica code `W_rep = {(s,s,s): s ∈ {0,1,2,3}}`, `obs_rep(w) = w_0`. Then `Dep_{ρ_rep}(i) = ∅` for all `i`.
Both codes have three blocks over the same declared block alphabet, the same observed type set `{0,1,2,3}`, the same damage family and deterministic type-restoring repairs. So no function of `(R, Obs)` (or of block count/type-set/damage family) determines `Dep_ρ`. (The parity realizations use only a two-symbol subalphabet `{0,1}`; that is part of the block encoding and hence of the declared cost data, not of `Obs`. The non-identifiability claim is exactly that `Dep_ρ` requires the block encoding, i.e. realization data beyond `R`/`Obs`.) ∎

**Definition 2.8 (strengthened criterion `OG_1^{dep}`) `[D]`.** Let `𝒢_{dep} = (𝔅, ℜ, R, Obs, c, Dep_ρ, …)` extend W7-F's generativity datum by a declared block partition, damage family and local repair map. Define
\[
  OG_1^{dep,\forall\infty\exists}(r,\mathcal G)
  \;:\iff\;
  OG_0^{\forall\infty\exists}(r,\mathcal G)
  \ \land\
  \forall^{\infty} n\ \exists i\in S_n:\ |\mathrm{Dep}_{\rho_n}(i)| \ge 2
\]
(more precisely: for infinitely many stages `n`, the stage repair-dependence digraph has a block with at least two dependence targets; in our witness every stage has the complete `K3`). `∀^∞` here abbreviates "for infinitely many stages"; it is part of the declared criterion and is distinct from the `∀∞∃` quantifier over maximal branches (written out explicitly when ambiguity is possible). This is a two-relation criterion with a conjunction, not a scalar score, and each conjunct names its damage/repair/encoding convention.

---

## 3. Three-block rigidity and the mutual-dependence witness

### 3.1 Theorem 3.1 (three-block rigidity for binary single-erasure repair) `[D]`/`[H]`/`[E]`

Let `S = {0,1,2}`, `W ⊆ {0,1}^3`, `|W| = 4`, `obs: W → O` injective, and suppose a deterministic local repair `ρ` restores `obs` after every single-block erasure (`D ∈ {{0},{1},{2}}`). Then:

1. For each `i`, the projection `π_{S\setminus\{i\}}: W → {0,1}^2` is injective on `W`; equivalently every two distinct codewords differ in at least two coordinates (`d_min(W) ≥ 2`).
2. `W` is a coset of the even-weight code: either `W = {000,110,101,011}` or `W = {111,001,010,100}` (the two parity cosets).
3. The repair is forced on admissible survivors (unique codeword extension), and
   \[
     \mathrm{Dep}_ρ(0) = \{1,2\},\quad
     \mathrm{Dep}_ρ(1) = \{0,2\},\quad
     \mathrm{Dep}_ρ(2) = \{0,1\}.
   \]

*Proof.* (1) If two distinct codewords agreed on the two coordinates outside `i`, the survivor after erasing block `i` would be the same for both, but their observed types differ (injectivity), so no deterministic repair could restore both. (2) XOR every codeword with an arbitrary `w_0 ∈ W`; Hamming distances and the single-erasure-repair property are preserved, and `000 ∈ W'`. The other three codewords of `W'` have weight at least 2 (since distance from `000` is ≥ 2). The weight-≥2 words of `{0,1}^3` are `110, 101, 011, 111`. The word `111` has distance 1 from each of `110, 101, 011`, so it cannot coexist with any of them under distance ≥ 2. Hence `W' = {000,110,101,011}`, the even-weight code; undoing the translation gives the two cosets. (3) The single-erasure repair fixes `ρ(u)` to the unique codeword extending the two surviving blocks. For the even-weight code and erasure `i = 0`, a survivor `(⊥, x_1, x_2)` has `x_0 = x_1 ⊕ x_2`; for `j = 1`, fix `x_2` and vary `x_1`; the two valid completions `(0,0,0)` and `(1,1,0)` (agreeing on `x_2 = 0`) give different repaired `x_0` (`0` vs `1`), so `1 ∈ Dep_ρ(0)`; similarly `j = 2` via `(0,0,0)` and `(1,0,1)`, so `2 \in Dep_ρ(0)`. Permuting coordinates and applying the affine translation gives the other cases. ∎

**Exact lab check `[E]`.** Enumerating all `70` four-element subsets of `{0,1}^3`: exactly `2` admit single-erasure repair, namely `{0,3,5,6}` (even parity) and `{1,2,4,7}` (odd parity); both have `Dep = K3`. This is an exhaustive finite verification of (2) for `|W| = 4`; the general argument is the proof above.

### 3.2 Corollary 3.2 (two-block and replica bounds) `[D]`/`[E]`

1. If `|S| = 2`, then `|Dep_ρ(i)| ≤ 1` for both blocks: no block can have dependence degree `≥ 2`. The two binary two-codeword codes with single-erasure repair are `{00,11}` and `{01,10}`; each has `Dep_ρ(0) = {1}` and `Dep_ρ(1) = {0}` (a degree-1 mutual 2-cycle).
2. If `|S| = 3` and `|W| = 2`, the four binary two-codeword codes with single-erasure repair are the complement pairs `{x, \bar{x}}` (`x ∈ {0,1}^3`); each is coordinate-injective and has `Dep_ρ = ∅` (Lemma 2.6(b)).
3. Hence the minimum block count for `|Dep_ρ(i)| ≥ 2` is `3`, and at `|S| = 3` with binary blocks and four distinct observed types the unique (up to coset) code attaining it is the 2-of-3 parity code. More generally a `t`-erasure-correcting code on `k` blocks carrying `m` information bits requires the Singleton bound `k ≥ m + t`; the 2-of-3 code has `(m,t,k) = (2,1,3)`, which is tight, and cannot tolerate two erasures at a stage (one surviving block carries one bit < two). This is why the witness's declared damage family `𝔇_Δ` excludes the full-stage deletion and respects W7-F Thm 5.5.

**Exact lab check `[E]`.** `length3_size2`: 4 codes, all `Dep = ∅`; `length2_size2`: 2 codes, max degree `1`. Concatenated per stage, a pair-staged code has dependence `K3` inside each stage triple and no cross-stage edges (Part C).

### 3.3 The witness `F_Δ` and Theorem 3.3 (`OG_0 + Dep = K3`) `[D]`/`[H]`/`[E]`

**Construction of `F_Δ`.** Fix a computable binary tree `T ⊆ {0,1}^{<ω}` with `[T]` nonempty, no computable path and all members Martin–Löf random (e.g. `[T] = 2^ω \ U_1` of W6-D Thm 2.1 or `R_c` of W6-B Thm 6; inherited `[I]`). Group branch bits in pairs: stage `n ≥ 1` sees the fresh pair `(a_n, b_n) = (p(2n−2), p(2n−1))`. The stage-`n` block triple is the 2-of-3 parity code
\[
  (A_n, B_n, C_n) = (a_n,\, b_n,\, a_n \oplus b_n)
\]
over `Q = {0,1,2,3}` (symbols `0,1` used for bits, as in the lab). A finite configuration of depth `n` is the concatenation of the `n` stage triples for the prefix `p↾2n ∈ T`, and its observed type is the canonical table `v_{p↾2n}` (equivalently the pair tuple `((a_1,b_1),…,(a_n,b_n))`). Repetition of the same prefix with different replica symbols is not used; the blocks are functional (no `r` replicas).

- **Persistence `Pers`.** `res_n` drops the newest triple and restricts the table to the first `2n` ports; `τ(A_{n+1})` restricted to `2n` ports is `τ(A_n)`. `A_n ⊏ A_{n+1}` strictly.
- **Constructor `Const_0`.** `Φ` takes the depth-`n` configuration and two fresh symbols `(a,b) ∈ {0,1}^2`, computes `(a,b,a⊕b)` and appends the triple: `b = 2` in W7-F's convention. `Φ` is computable, uniform, has no oracle.
- **Damage family `𝔇_Δ` and repair `Rep^{loc}`.** `𝔇_Δ` consists of all block sets `D` such that in each stage triple at most one of its three blocks is erased (any number of stages may be hit, at most one block each). For each damaged survivor, the missing block of each affected triple is the unique parity completion of the two surviving blocks; `ρ` reads only the surviving block labels and values, is deterministic, has no target oracle, restores the observed type `v_{p↾2n}` and avoids `D`. Non-vacuity: `𝔇_Δ` contains `{A_n}` etc. and is not `{∅}`.
- **Novelty `Nov_e`.** The `n`-stage type code determines `p↾2n` and conversely; with a computable prefix-free encoding `e`, `K(T_n) = K(p↾2n) + O(1)`. Since `p ∈ [T]` is ML-random, `K(p↾2n) ≥ 2n − c`, so the per-stage innovation rate is `ι = liminf_n K(T_n)/n = 2` (or `ι = 1` if the trace is indexed by bits rather than stages; both are positive and coding-relative). If a total computable `f` enumerated the type sequence, it would compute `p`, contradicting `p` noncomputable; hence `¬Comp`. All types are pairwise distinct (different arities/table lengths).
- **Repair-dependence `Dep_ρ`.** At each stage the three block roles form a parity triple; by Theorem 3.1(3) each block has `Dep` equal to the other two. Summing over stages, the final-history `Dep_ρ` is a disjoint union of one `K3` per stage, with no cross-stage edges (lab Part C: roles `0..5` have `Dep(0)=[1,2]`, …, `Dep(5)=[3,4]`).

**Theorem 3.3 `[D]`.** For `T` with `[T]` ML-random and nonempty:
\[
  OG_0^{\forall\infty\exists}(F_\Delta)
  \quad\text{and}\quad
  \forall n\ \forall i\in S_n:\ |\mathrm{Dep}_{\rho_n}(i)| \ge 2
  \ (\text{in fact }K3\text{ at every stage}).
\]
In particular `F_Δ` satisfies `OG_1^{dep}`.

*Proof.* The five `OG_0` components are verified in the construction bullets; `Nov` follows from the canonical encoding identity and ML-randomness exactly as in W7-F Thm 4.1; `Dep = K3` is Theorem 3.1 applied stagewise (the parity code is the same three-block code at every stage; damage to one stage's triple does not affect other triples). ∎

**What `F_Δ` preserves from W7-F's no-gos `[I]`/`[B]`.**
- `T` has an interior dead end (W7-F Prop. on dead ends / Thm 5.2), so `F_Δ` is **not** `TotCont`; `∀max` fails. `F_Δ` has `Nov` and is a computable tree fabric, so W7-F Thm 5.2's contrapositive applies: no continuation-total finite-program tree can have `Nov`.
- `𝔇_Δ` does **not** contain the full-stage deletion (all three blocks of a stage), and a two-block deletion leaves only one bit for a two-bit stage, so full-stage repair is impossible at this code; W7-F Thm 5.5's hypothesis fails, so no contradiction with `Nov`.
- Interface arity grows with stage (`2n` ports); `F_Δ` uses no bounded-interface or ULRF realization; no meaningful low-complexity regularity is created (the type codes are the canonical prefix tables, whose structure function is the noise structure function of W7-F §6; inherited `[I]`).

### 3.4 Proposition 3.4 (separation from `H(T)`, `F_B` and raw noise, without renaming `OG_0`) `[D]`/`[E]`

Define the *replica pair-staged analogue* `F_rep(T)` by replacing each stage triple with three replicated copies of the symbol carrying the two-bit pair (`W_rep = {(s,s,s): s ∈ {0,1,2,3}}`, `obs(w) = w_0`), with the same pair-staged tree, same damage family `𝔇_Δ` and the replica repair (copy a surviving block). Then:

1. `F_rep(T)` satisfies `OG_0^{∀∞∃}` iff `GA^{∀∞∃}(F_T)` (with the pair-staging recoding; all structural conjuncts hold unconditionally), and `Dep_{ρ_rep} = ∅` at every stage (Lemma 2.6(b)/Theorem 3.1's replica case).
2. `F_Δ(T)` satisfies `OG_0^{∀∞∃}` iff `GA^{∀∞∃}(F_T)` (structural conjuncts unconditional; `Dep = K3` unconditional).
3. `F_Δ(T)` and `F_rep(T)` have the **same** branch space `[T]`, the same set of observed types `{0,1}^{2n}` at each stage, the same number of stages/blocks and damage patterns, the same repair-restoration campaign success (`16/16` damage patterns per config in the finite depth-4 truncation; lab Part C), and the same `ι`/noncomputability/`MLR-cof` status. They differ in `Dep_ρ` (`K3` vs `∅`) and in whether the block projections are coordinate-injective.
4. `H(T)`/`F_B` (W7-F's one-bit-per-stage replica stack) satisfies `OG_0 ⇔ GA` and, **under the declared single-copy-per-block damage family `𝔇_1` (`|D| ≤ 1`)**, satisfies `Dep = ∅` (coordinate-injective/replica presentation and Lemma 2.6(b) with `|D| ≤ 1`); raw noise `E_{R_c}` has no repair map (`Rep` fails, W7-F Prop 3.1), so it fails `OG_0` and has no `Dep_ρ`; the preprogrammed tower `W7` and the static 3-copy block fail `Nov` (`Pre`, `ι = 0` / bounded types; W7-F Props 3.3–3.4).

**Consequence (non-renaming).** `F_Δ` and `F_rep` are both `OG_0` witnesses with identical `Nov`, repair-campaign and type-set data; `OG_1^{dep}` holds for the first and fails for the second. So `Dep_ρ` is not a rename of any `OG_0` conjunct or of the trace/rate/repair proxies; it separates two `OG_0`-indistinguishable realizations in the declared un-padded class. In the finite lab the separation is exact (`K3` vs `∅`, `16/16` repair pairs in both).

### 3.5 Theorem 3.5 (bolt-on no-go: `Dep` is a finite attachable layer) `[D]`/`[H]`

Let `T` be any computable binary tree. The fabric `F_Δ(T)` of Theorem 3.3 is obtained from the **noise-encoded pair-staged tree** by a uniform computable construction: each stage's two fresh bits are stored in the parity triple instead of any other encoding, and the repair is the parity completion. The structural conjuncts `Pers`, `Rep^{loc}_{𝔇_Δ}`, `Const_0(b=2)` and `Dep = K3` hold for every computable `T`; the only conjunct that depends on `T` is `Nov`, and `Nov` holds iff `GA(F_T)` (with pair-staging). Therefore
\[
  OG_1^{dep,\forall\infty\exists}(F_\Delta(T))
  \ \iff\
  GA^{\forall\infty\exists}(F_T).
\]
Since `GA^{∀∞∃}(F_T)` holds for the random-test complement tree and fails for a tree with a computable branch, `OG_1^{dep}` accepts a uniformly generated parity-hardened noise fabric and rejects its computable-branch control; it does not distinguish "organization" from "noise plus a fixed 2-of-3 repair gadget."

**General bolt-on observation.** Let `𝒫` be any structural property of a generativity datum that is (i) satisfied by a fixed finite gadget `G` at every stage and (ii) preserved under stagewise product attachment `X ↦ X ⊗ G` (same branch space, blocks of `G` adjoined per stage, repair componentwise). Then for every computable `T` with `GA(F_T)`, `X(T) ⊗ G` satisfies `OG_0` (if `X(T)` does) and `𝒫`, so `OG_0 ∧ 𝒫` has no anti-spectator content beyond `GA`. The only escapes are: (a) `𝒫` is semantic and not preserved by finite attachment (Section 4's task implementation preorder); (b) the admissible constructor/encoding class is restricted so the gadget is not admissible; or (c) `Nov` itself is strengthened from raw branch incompressibility to meaningful regularity (W7-F §6), which we do not solve here.

**What this does and does not claim.** Theorem 3.3 gives a **non-vacuous witness** in the declared un-padded class: `F_Δ` satisfies `OG_1^{dep}` and excludes `H(T)`, `F_B` and `E_{R_c}` by an exact interventional relation. Theorem 3.5 shows that this exclusion is **presentation-relative**: the same `Dep = K3` is achieved by a finite bolt-on to any noise tree, so `OG_1^{dep}` is not a robust anti-spectator criterion. Both are recorded; neither is presented as a complete solution.

---

## 4. Task implementation/refinement as a second relation: W7-J test and boundary

### 4.1 Definition and W7-J testbed

Use W7-J's definitions directly: finite process set `Π`, chromatic simplicial complexes, tasks `(I,O,Δ)` with face-indexed carrier maps, protocols `(I,P,Ξ)`, and decision maps `δ: P → O` carried by `Δ` (W7-J D1–D5; primary HKR 2013 Thm 11.2.1 p. 291 [P→], HS 1999 Thm 3.1 p. 875 [P→]). Define `≼_ref` as in Definition 2.2 on a fixed `I`.

**Theorem 4.1 (strict refinement chain and non-reducibility to `R`; exact finite check) `[D]`/`[E]`.**

Let `I` be the two-process binary input 4-cycle, `P = Ch(I)` its one-round immediate-snapshot protocol complex (`12` vertices, `12` edges; independently recomputed). Consider the tasks over `I`:
- `consensus`: `O_cons` = two disjoint edges `{(P,0),(Q,0)}` and `{(P,1),(Q,1)}`;
- `quasi-consensus`: `O_quasi` = the three-edge path adding `{(P,1),(Q,0)}` (forbids `{(P,0),(Q,1)}`);
- `constant-0`: `O_const` = one edge `{(P,0),(Q,0)}` with `Δ_const(σ)` = the subcomplex of `O_const` on the names of `σ`.

Then:
1. **Carried-map counts (`R`-fibers over `P`):** `consensus`: `0/16`; `quasi-consensus`: `3/16`; `constant-0`: `1/1` (these reproduce W7-J Prop. 5's `0/16` and `3/16` exactly; `constant-0` is a new one-round control).
2. **Strict refinement chain:**
   \[
     \text{consensus} \ \prec_{\mathrm{ref}}\ \text{quasi-consensus} \ \prec_{\mathrm{ref}}\ \text{constant-0}.
   \]
   Forward refinement maps exist (inclusion `O_cons ↪ O_quasi`; collapse `O_quasi → O_const`), and exhaustive search finds no reverse carried refinement map (`quasi → consensus`: `0` of `16` candidate maps; `const → quasi`: `0` of `4`).
3. **Not determined by `R`/`Obs`:** `quasi-consensus` and `constant-0` both have nonempty `R`-fibers over `P` (`3` and `1` carried maps) and are strictly ordered by `≼_ref`; `consensus` has an empty fiber yet is strictly above `quasi-consensus`. Thus the strict pair straddles both equal-fiber-status and different-fiber-status cases; no function of `R`-fiber nonemptiness/observation data determines `≼_ref`.
4. **Face-indexed carrier data (W7-J's Task A/B):** on the fixed mixed input edge `{P0,Q1}` with `O = O_cons`, Task A (singletons `{P0} → (P,0)`, `{Q1} → (Q,1)`, edge `→ O_cons`) has `0/4` carried maps on `Ch(edge)`; Task B (singletons `{P0} → (P,0)`, `{Q1} → (Q,0)`, same edge output) has `1/4`. Both have the same output complex and the same full-edge allowed output, yet
   \[
     A \prec_{\mathrm{ref}} B
   \]
   strictly: there is exactly `1` carried refinement `A → B` (the collapse `(Q,1) ↦ (Q,0)` plus identity) and `0` carried refinements `B → A`. So `≼_ref` sees the singleton-face data that the total full-edge I/O table does not, exactly as W7-J limit (1) predicts. (This also corrects an initial expectation that A and B would be incomparable; the computed relation is strict one-way.)

*Proof/evidence.* All counts are exhaustive finite enumerations of colour-preserving vertex maps satisfying the vertexwise carrier condition and the simplexwise carried condition (lab Part E; independent tests recompute the same values). The refinement relation is checked by enumerating all colour-preserving simplicial maps `O → O'` and testing `f(Δ(σ)) ⊆ Δ'(σ)` for every input simplex; totals and valid counts are recorded. ∎

**Axioms satisfied.** `≼_ref` satisfies (C0), (C1), (C2), (C5) by Proposition 2.3, and (C3), (C4) by Theorem 4.1 in the finite class. `≼_impl` (HKR black-box implementation) satisfies (C0), (C1), (C2) (by definition/composition) and (C3) by the primary strict separation set agreement vs weak symmetry-breaking (HKR 2013 Thm 9.4.3/9.4.4, Cor. 9.4.5; 2011 draft Cor. 3.7.6). So Mode I is a genuine second relation distinct from `R` and not a renamed predicate.

### 4.2 Theorem 4.2 (oracle-implementation power is non-increasing along a single-prior chain) `[D]`/`[H]`

Orient `b ≼_impl b'` as "`b` implements `b'`" (equivalently, `b` is at least as strong as `b'`; Definition 2.2): a protocol for `b'` exists using read-write memory and finitely many black boxes solving `b`. Suppose a staged construction has behaviors `b_0, b_1, b_2, …` and at each stage `n+1` the protocol/constructor for `b_{n+1}` uses only read-write memory and finitely many black boxes solving `b_n` (plus perhaps fresh inputs that do not change the task semantics). Then by the definition of implementation,
\[
  b_n \preceq_{\mathrm{impl}} b_{n+1}
  \qquad\text{and hence}\qquad
  b_0 \preceq_{\mathrm{impl}} b_1 \preceq_{\mathrm{impl}} b_2 \preceq_{\mathrm{impl}} \cdots
\]
(power non-increasing in the index `n`: `b_n` is at least as strong as `b_{n+1}`). In particular a strict upward step `b_{n+1} \prec_{\mathrm{impl}} b_n` (`b_{n+1}` strictly stronger than `b_n`) **cannot** be obtained by an oracle protocol from `b_n`-boxes alone: if such a protocol existed, it would witness `b_n ≼_impl b_{n+1}` by definition. Strict upward movement in implementation power requires a newly supplied primitive, task or external resource not constructible from the prior black boxes.

*Proof.* Immediate from the definition of `≼_impl` and transitivity (chain the protocols). The contrapositive of the strictness clause gives the upward impossibility. ∎

**Corollary 4.3 (no ascending chain in a single-oracle-closed class) `[D]`.** Let `ℳ(b_0)` be the class of tasks solvable in the model with read-write memory and `b_0`-black boxes. Every `b ∈ ℳ(b_0)` satisfies `b_0 ≼_impl b` (the protocol solving `b` from `b_0`-boxes is exactly the implementation witness: `b_0` is at least as strong as `b`). Hence a staged construction whose every stage is a protocol in `ℳ(b_n)` cannot reach a behavior strictly above `b_0` in implementation power. Task implementation is a **resource/reduction order**, not an ascending constructional-accumulation order.

**Important caveat `[O]`.** Theorem 4.2 does not rule out that **two incomparable prior resources** `b_n, b'_n` used *jointly* in one protocol solve a behavior `c` that neither implements alone. Such a joint-implementation separation would be a semantic "computation constructing computation" from multiple prior modules (it cannot be produced by a finite recoding or a block gadget, because it changes the set of realizable tasks). We do not construct or refute such a witness in W8-A; it is the sharpest remaining positive target for a semantic second relation.

### 4.3 What survives for W7-J's formulation

- `≼_ref` is an exact, finite-checkable, non-degenerate second relation on tasks; the strict chain `consensus ≺ quasi ≺ const` and the strict `A ≺ B` witness show that task refinement carries content not in `R`/`Obs`, and it respects `R`-solvability monotonicity.
- HKR task implementation (`≼_impl`) supplies the strict separation set agreement `≻` weak symmetry-breaking (primary read; 2011 draft §3.7 p. 40, Cor. 3.7.6 p. 44; 2013 book §9.4 [P→]). It is the right *semantic* type of relation (not bolt-on-able), but as Theorem 4.2 shows it is a **downward** reduction order and cannot by itself express accumulating new computational power.
- W7-J's own conclusion survives and sharpens: a single `R` plus fiber constancy cannot state "computation constructing computation"; a second relation is needed, but the two natural behavior-level candidates have an exact boundary (task implementation non-increasing) and the structural repair-dependence candidate is bolt-on-able. Neither yields a completed anti-spectator organized-generativity criterion.

---

## 5. Synthesis: what a second relation can and cannot be

### 5.1 Three candidate second relations and their exact status

| Candidate `C` | Sort | Exact axioms/hypotheses | Non-vacuous witness `[E]`/`[H]` | Excludes `H(T)`/noise? | Obstruction |
|---|---|---|---|---|---|
| `Const_1^{sep}` (trace-level non-separability) | unary predicate on observed stage transition | coordinate partition of declared type; `Pers`, `Const_0` | `J(H(T))`: joint checksum `(τ,θ,h(τ,θ))`; lab Part D | No: `J(H(T))` satisfies it with `OG_0`; `H(T)` fails it only in the unrecoded presentation | **Prop. 1.1** nested-type collapse (`Pers`); **Prop. 1.2** joint-checksum padding; reduces to `GA` |
| `Dep_ρ` (interventional repair dependence) | binary relation on module roles, from `(W,𝔇,ρ)` | (D0)–(D4); `Dep_ρ(i)⊆S∖{i}`; parity vs replica non-identifiability; coordinate-injective `Dep=∅` only for single-block damage (`|D|≤1`, `|S|≥3`) | `F_Δ`: parity stages, `Dep=K3` every stage; `OG_0` + `OG_1^{dep}`; lab Part A–C | Yes in the un-padded class under single-copy-per-block damage (`H(T)`/`F_B` have `Dep=∅` for `𝔇_1`; `E_{R_c}` has no `ρ`) | **Thm 3.5** bolt-on: `OG_1^{dep}(F_Δ(T)) ⇔ GA(F_T)`; `OG_0` holds for both `F_Δ` and `F_rep` → not a rename of `OG_0`, but not robustly anti-spectator |
| `≼_ref` / `≼_impl` (task refinement/implementation preorder) | binary relation on behaviors/tasks | (C0)–(C5); refinement soundness; HKR implementation | strict chain `consensus ≺ quasi ≺ const`; `A ≺ B`; HKR set agreement `≻` WSB; lab Part E | Not a generativity criterion; not bolt-on-able (semantic) | **Thm 4.2** oracle power non-increase; strict upward steps need new primitives; single-chain cannot accumulate power |

**Bottom line.**
1. W7-F's `Const_1`, if read on observed types/coordinates, is not a robust second relation: `Pers` makes multi-prior type dependence redundant (Prop. 1.1), and a computable joint checksum `J` defeats coordinate-separability (Prop. 1.2). `Const_1` must be replaced by a structural or semantic relation.
2. The interventional repair-dependence relation `Dep_ρ` is a genuine, exact, non-vacuous second relation. It has a rigid minimal realization (2-of-3 parity, `K3`, Theorem 3.1), is not determined by `(R,Obs)` (Lemma 2.7), and separates `F_Δ` from `H(T)`/`F_B`/noise in the un-padded class under single-copy-per-block damage (Theorem 3.3/Prop. 3.4) while preserving all W7-F limits. However it is a finite attachable layer: `F_Δ(T)` is a uniform parity hardening of any computable tree, and `OG_1^{dep}` still accepts `GA`-positive noise trees (Theorem 3.5).
3. Task implementation/refinement is the natural *semantic* second relation and gives exact finite strictness witnesses (Theorem 4.1) and the HKR separation; but oracle implementation is power-nonincreasing along any single-prior chain (Theorem 4.2), so it expresses reductions, not ascending constructional accumulation.
4. No candidate gives a complete anti-spectator organized-generativity criterion in the declared classes. The remaining positive target is a semantic relation combining **two or more prior modules/resources** so that joint implementation strictly exceeds each component (not ruled out by Theorem 4.2), or a restricted constructor/encoding class excluding attachable gadgets, or a meaningful-regularity strengthening of `Nov` (W7-F §6).

### 5.2 Relation to `DIRECTION.md`

- **Supplied vs derived.** The block alphabet, code `W`, damage family `𝔇`, repair map `ρ`, task specification and encoding are all supplied data. `Dep_ρ` is derived from them, but it is *not* recoverable from `Obs` or from the behavior fiber alone (Lemma 2.7); it is a realization-side relation, like W7-B's cost/representation data. No intrinsic geometry, metric, dimension, physical substrate or selection mechanism is derived.
- **Sustained organization vs persistence/repair.** `F_Δ` is a partial positive witness for *mutual repair dependence*: every stage's repair of any block requires the content of the other two, so the stage's maintenance is not block-factorable and not pure replication. But it is still a coding layer over raw branch noise: its novelty (`Nov`) remains raw incompressibility, its type codes have no low-complexity regular structure (W7-F §6), and its `Dep` is bolt-on-able. This matches `DIRECTION.md`'s warning against mistaking a single scalar or endlessly noisy behavior for organization. The formal closure analogy (Mossio–Bich–Moreno 2013, p. 14) and the weakly/strongly constructive contrast (Fontana–Wagner–Buss 1994, pp. 214, 216) are used as conceptual comparators, not as established biological or evolutionary claims.
- **Computation constructing computation.** W7-J's task implementation is a real reduction/construction relation (`set agreement` implements weak symmetry-breaking; not conversely), and our finite refinement chain gives exact small instances. But reduction runs *downward* in implementation power; "new organization" in the sense of genuinely new computational capability is not captured by oracle composition (Theorem 4.2) and remains `[O]`.
- **No physical/quantum-gravity claim.** All statements are about finite block codes, tree fabrics, finite chromatic complexes and declared cost/damage/encoding conventions.

---

## 6. Evidence ledger, commands, validation

### 6.1 Primary sources read in this pass

1. **[P] M. Herlihy, D. Kozlov, S. Rajsbaum, *Combinatorial Topology and Distributed Computing* (draft, February 22 2011), Chapter 3: "Manifolds, Impossibility, and Separation."** PDF fetched from `https://www.cmi.ac.in/activities/lecture-series/herlihy/notes/manifoldsonly.pdf` (32 pages; draft of the 2013 Morgan Kaufmann book). Read: §3.1–3.2 definitions of pseudomanifolds/immediate snapshots pp. 25–33; §3.4 set agreement/Sperner pp. 34–38; §3.6 weak symmetry-breaking pp. 39–40; **§3.7 "Anonymous Set Agreement versus Weak Symmetry Breaking" pp. 40–44**: the task-implementation definition (p. 40, quoted above), the set-agreement-to-WSB protocol (p. 40–42), the Moebius task construction (p. 43), Theorem 3.7.5 (p. 43) and **Corollary 3.7.6 (p. 44)**: "Set agreement implements weak symmetry breaking but not vice-versa." This is a draft; the published 2013 book §9.4 locators (Thm 9.4.3 p. 256; Thm 9.4.4 p. 260; Cor. 9.4.5) are inherited via W7-J's verified primary ledger `[P→]`.
2. **[P] M. Mossio, L. Bich, A. Moreno, "Emergence, Closure and Inter-level Causation in Biological Systems," *Erkenntnis* 78 (Suppl 2) (2013) 153–178, DOI 10.1007/s10670-013-9507-7.** PDF fetched from `https://www.ias-research.net/wp-content/uploads/2018/02/mossio_bich_moreno_2013.pdf` (26 pages). Read: abstract p. 1 (organizational closure as a regime of mutual dependence and collective self-maintenance); §6 formal characterization, PDF p. 14: *"A system realizes closure if and only if it contains a set of structures C1,…,Cn acting as constraints ... such that, for each constraint Ci (at least some of) the boundary conditions required for the maintenance of the relevant emergent property Mi are determined by the causal action of another constraint Cj ..., whose maintenance depends in turn on the action of Ci."* Used as conceptual comparator only.
3. **[P] W. Fontana, G. Wagner, L. W. Buss, "Beyond Digital Naturalism," *Artificial Life* 1 (1994) 211–227.** PDF fetched from `https://static1.squarespace.com/static/60230b4f13f2b910c21b0b95/t/604161d75b97b50af76b1863/1614897625586/Fontana-et-al-1994.pdf` (17 pages). Read: p. 214 ("An organization is a set of entities that continuously regenerates itself by transformation pathways internal to the set"); p. 216 (weakly constructive = new agents constructed in an unspecific/stochastic fashion; strongly constructive = "the encounter of two agents implies a specific third one"; "An organization is defined in terms of a strongly constructive model: a system of transformations"); p. 217 ("computation is inherently constructive ... symbolic structures to build further symbolic structures"). Conceptual comparator only.
4. **[S] Montévil & Mossio, "Biological organisation as closure of constraints," *J. Theor. Biol.* 372 (2015) 179–191.** Search snippets quote a dependent/generative condition (each constraint depends on another and is generative for another). The PDF at `montevil.org/assets/pdf/2015-MM-Organisation-Closure-Constraints.pdf` returned HTTP 404 in this pass, so no primary text was read and no claim rests on it. The 2013 Mossio–Bich–Moreno paper above supplies the primary closure characterization actually used.
5. **[P→] HKR 2013 *Distributed Computing through Combinatorial Topology* §§3.6.3, 8.2.1, 8.4.1–8.4.2, 9.4, 10.1.1, 11.2.1, 11.4.22**, as verified by W7-J with exact page locators (`W7-J_fresh_alternative.md` §7). Inherited only for the published theorem numbers; the 2011 draft read directly here is the same definitions/statements in draft form.

### 6.2 Internal sources read in this pass

`DIRECTION.md`; `notes/computation_as_spacetime/wave8/WAVE8_BRIEF.md`; `notes/computation_as_spacetime/wave7/SYNTHESIS_WAVE7.md`; `W7-B_realization_fibers_nonforcing.md`; `W7-F_organized_generativity.md`; `W7-J_fresh_alternative.md`; `notes/computation_as_spacetime/wave6/W6-J_fresh_synthesis.md` §§4–5; `W6-D_conflict_generativity.md` §§1–3. Inherited results are cited as `[I]`/`[P→]`, not re-proved except where restated in this note.

### 6.3 Lab evidence `[E]`

Files:
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/w8a_lab.py` — deterministic stdlib producer.
- `results.json` — exact output; **56/56 checks pass**, SHA-256 `81298092fec6f5bc48d943ec171c73f81c32536e8d91893c5821c4e628a72740` (two `PYTHONHASHSEED` runs byte-identical).
- `tests/test_w8a_lab.py` — independent unittest checker; does not import the producer; 8 tests pass.
- `README.md`.

Exact commands:
```bash
cd /home/erikg/causal-fabric/experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence
python3 w8a_lab.py results.json
python3 -m unittest discover -s tests -v
sha256sum results.json
```
Observed: producer `checks: 56/56`, `all_checks_pass: true`; independent tests `Ran 8 tests ... OK`; hash above; two `PYTHONHASHSEED` runs byte-identical.

Summary of exact lab values:
- **Part A** — parity code `Dep = {0:[1,2],1:[0,2],2:[0,1]}` (`K3`); replica code `Dep = {0:[],1:[],2:[]}`; both repairable, same type-set size `4`, same block count `3`; replica coordinate-injective, parity not. **Multi-block counterexample:** `W={(0,0,0),(1,1,1)}` is coordinate-injective with `obs(w)=w_0`; under damage `D={0,1}` only, `Dep={0:[2],1:[2],2:[]}` (so `2∈Dep(0)`); under all `|D|≤2`, `Dep=K3`; under single-block `𝔇={∅,{0},{1},{2}}`, `Dep=∅`. These are the six added checks (56 total).
- **Part B** — `70` four-subsets of `{0,1}^3`: exactly `2` repairable (`[0,3,5,6]`, `[1,2,4,7]`), both `K3`; `4` length-3 size-2 repair codes, all `Dep=∅`; `2` length-2 size-2 repair codes, max degree `1`.
- **Part C** — tree depth 4, `16` leaves, `2` stages of two bits, `6` block roles, `16` damage patterns per configuration; both parity and replica restore `16×16 = 256/256` config-damage pairs exactly; same 16 observed types; parity final `Dep` = `{0:[1,2],1:[0,2],2:[0,1],3:[4,5],4:[3,5],5:[3,4]}`; replica final `Dep` all empty.
- **Part D** — `J(x,θ)=(x,θ,parity(x)⊕θ)` injective on 8 pairs, same image size as `F_B`, mixed coordinate depends on both; `J` has `0` coordinate-separable partitions, `F_B` has exactly `1` (`[0,1]` old, `[2]` fresh).
- **Part E** — `Ch(C4)` `12` vertices, `12` edges; carried maps `consensus 0/16`, `quasi 3/16`, `const 1/1`; strict refinement chain `consensus ≺ quasi ≺ const` (`1` forward vs `0` reverse for both links); Task A/B on `Ch(edge)`: `A 0/4`, `B 1/4`, `A ≺ B` strictly (`1` forward, `0` reverse).

### 6.4 What the lab certifies and what it does not

The lab certifies finite combinatorial/repair/refinement facts exactly. It does **not** compute Kolmogorov complexity, Martin–Löf randomness, infinite branches, `ι`, `GA^{∀∞∃}` or `OG_0`; those are symbolic claims in §1 and §3 inherited from W6-D/W7-F and proved by hand. It does not prove the general three-block rigidity theorem, Lemma 2.6, or Theorems 3.5/4.2; those are hand proofs with finite illustrations. **Part D is a single-step full-cross-product check (`|X|=4, |Θ|=2`, `8` realized pairs) only:** it does not check the recursive `J` definition, stagewise `Pers`/restriction, branch-richness (N1)–(N2), `θ`-recoverability (R1), or Kolmogorov preservation. Bounded enumerations are stated as such (e.g. the `70`/`2`/`4` counts, the depth-4 truncation) and are not promoted to all-parameter claims.

---

## 7. Failures, limits, open problems

1. **Trace-level `Const_1` is not robust** (Props. 1.1–1.2). Any future use of `Const_1` must specify a structural or semantic relation and a restricted encoding/constructor class; a bare "not decomposable" clause on type values is either vacuous or defeated by a computable joint checksum.
2. **`Dep_ρ` is bolt-on-able** (Thm 3.5). `OG_1^{dep}` is non-vacuous and separates `F_Δ` from `H(T)`/`F_B`/`E_{R_c}` in the un-padded class under single-copy-per-block damage (`H(T)`/`F_B` have `Dep=∅` for `𝔇_1`; coordinate-injective `Dep=∅` fails for multi-block damage by the Lemma 2.6(b) counterexample), but `F_Δ(T)` is a uniform parity hardening of any tree with `OG_1^{dep}(F_Δ(T)) ⇔ GA(F_T)`. It is not a complete anti-spectator criterion.
3. **Task implementation does not accumulate power** (Thm 4.2). A single-prior oracle chain is non-increasing in implementation power; strict upward steps need new primitives. Joint implementation from two incomparable oracles is not ruled out and is left `[O]`.
4. **Encoding/cost relativity.** `Dep_ρ` depends on the declared block alphabet, block partition, damage family and repair map; the parity and replica codes differ in symbol usage (parity uses two symbols of the declared four-symbol alphabet). `Nov` and `GA` depend on `e`, `U` and interface growth. No encoding-free organization predicate is constructed.
5. **W7-F no-gos preserved.** `F_Δ` is a computable tree fabric with `Nov`; by W7-F Thm 5.2 it cannot be continuation-total (`TotCont` fails; dead ends exist), and by construction `𝔇_Δ` excludes full-stage deletion (W7-F Thm 5.5 does not apply). No claim contradicts the trilemma.
6. **No meaningful regularity.** `F_Δ`'s type codes are canonical prefix tables, so it has the same low-complexity structure-function profile as noise (W7-F §6 inherited). The weakly/strongly constructive distinction (Fontana–Wagner–Buss) remains unsolved at the type level.
7. **Task side finite only.** Theorem 4.1's refinement computations are one-round on `Ch(C4)`/`Ch(edge)`; HKR's general implementation theorem is cited, not reproved; the HKR 2011 draft page numbers differ from the 2013 book and both are labelled. No infinite-process, quantum, Byzantine or probabilistic task classes are treated.
8. **What would count as failure for this lane.** Showing that every non-vacuous second relation in a declared class is either a bolt-on or power-nonincreasing would strengthen our negative conclusion; constructing a semantic joint-implementation witness that escapes Thm 4.2 would be a positive advance. We did not find such a witness. We also did not resolve W7-F's `OG_0` or ULRF questions.

---

## 8. Manifest and residual risks

**Created files (W8-A only; no prior file modified; no commit; no staged files).**
- `notes/computation_as_spacetime/wave8/W8-A_constructional_dependence.md` (this file).
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/w8a_lab.py`.
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/results.json`.
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/tests/test_w8a_lab.py`.
- `experiments/computation_as_spacetime/wave8/W8_A_constructional_dependence/README.md`.

**Residual risks.**
1. The `Const_1` no-go is explicitly encoding-relative; within a frozen canonical table class it states that `F_B` fails the condition, while `J(F_B)` lies in an enlarged class. It should not be cited as an absolute impossibility for every conceivable trace predicate.
2. `Dep_ρ` is a repair-channel relation, not a full definition of biological/organizational closure; the Mossio–Bich–Moreno and Fontana–Wagner–Buss citations are conceptual comparators. The Montévil–Mossio 2015 formal condition is `[S]` only (PDF 404).
3. The three-block rigidity theorem is proved for binary length-3 codes with `|W| = 4` and injective `obs`; general `t`-erasure/MDS/other alphabets are only sketched via the Singleton bound, not classified.
4. The HKR 2011 draft is a draft; the published theorem numbers are inherited via W7-J's verified ledger, not re-read in the published PDF in this pass (the book PDF extraction available here covered only the first 100 pages).
5. `F_Δ`'s rate `ι = 2` is under the pair-staged convention (two fresh bits/stage); under a bit-indexed trace it is `ι = 1`. This is coding-relative and does not affect `Nov` positivity.
6. The one-round finite refinement computations do not extend automatically to multi-round protocols, general task implementation or infinite process sets.
7. No physical, quantum-gravity, curvature, Lorentzian, dimension-emergence, agency, selection or novelty/priority claim is made.

---

*W8-A narrows the second-relation question: trace-level `Const_1` is not robust; an exact interventional repair-dependence relation is non-vacuous and rigid but bolt-on-able; and task implementation is semantic but power-nonincreasing along a single-oracle chain. The next cycle's sharpest positive target is a semantic joint construction from multiple prior modules/resources that strictly exceeds each component and is not a finite attachment.*
