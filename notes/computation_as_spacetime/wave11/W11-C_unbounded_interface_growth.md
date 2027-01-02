# W11-C — Finite-seed retaining term-grammar closure: unbounded token-count structural growth, budget-indexed roles, and an exact fixed-interface ceiling (not semantic novelty or an anti-spectator escape)


**Headline qualification (audit-fix E3, post-review).** W11-C is a **finite-seed retaining term-grammar closure**, not a supplied-structure-free semantic-novelty or anti-spectator world. Its supplied data are the constructor basis `{e,s,p}` (one leaf `e`, unary `s`, binary `p`), the finite seed `{e:2}`, and the declared depth-truncation interface semantics. Every firing retains its inputs and increases token count by one, so the unbounded type set is paid for by an **unbounded token-count/retention cost** (no non-increasing additive valuation; W9-J Thm 4 blocks conserved finite-resource growth). The reachable types are exactly the free term algebra over the supplied constructors (large Schröder counts `[1,2,6,22,90,…]`), i.e. a standard grammar closure, not new symbols/roles created from consumptive interactions. At every fixed interface budget `b`, roles are capped at `q_b = 1+q_{b−1}+q_{b−1}^2` (`1,3,13,183,33673,1133904603,…`); the unbounded role hierarchy is only budget-indexed. Deleting one leaf is repairable (one remains), but deleting **both seed leaves is a two-token absorbing failure**. The trace is computable and gadget-like relative to a fixed semantic structure: it fails `¬Comp`/`Nov`, does not refute W10-B Lemma 3.1 or W10-J Theorem 1, and is **not** an anti-spectator or W10-B escape. The surviving positive content is structural/interface growth with single-token repair and an exact fixed-budget cap, with the retention and growing-observer-budget qualification carried whenever the lane is summarized.

*Wave-11 lane W11-C, independent research-worker note. Read `DIRECTION.md` in full, `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`, W10-B, W10-J, W9-J, W8-E and the W10-B lab limitations before writing. This lane is a **finite-seed retaining term-grammar closure with unbounded token count/retention cost, supplied constructor basis `{e,s,p}`, fixed-budget role cap `q_b`, and two-token absorbing failure**; it is **not** semantic novelty, an anti-spectator witness, or a W10-B/W10-J escape. Only new Wave-11 files under `notes/computation_as_spacetime/wave11/` and `experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface/` were created; no prior file modified; no commit; no staged files. Timeboxed ~20 min.*

**Evidence labels.** **[D]** definition, theorem, proof or judgment of this note; **[H]** hand proof; **[E]** exact finite computation in the W11-C lab (`results.json`, checker, tests); **[I]** inherited prior result read here, not re-proved unless restated; **[P]** primary external page read this pass (locator stated); **[P-abs]** abstract read this pass; **[P-snip]** search snippet only, not primary-read and not load-bearing; **[S]** declared supplied hypothesis; **[B]** boundary/obstruction; **[O]** open.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* organization—distinctions maintained through interventions, transformations continuing, new organization arising and interacting without annihilation—and what can a finite local seed generate through its own interactions without a global clock, oracle or external stream? W10-B proved the staged semantic ceiling and reduced infinite-rank fixed-program carriers to programmable gadgets over noise; W10-J proved that a deterministic well-founded fabric with `b` supplied bits has at most `2^{2^b}` binary roles and that absolute anti-spectator is vacuous. This lane attacks the W10-B/W10-J finite-support ceiling **constructively**: can a local causal world grow its own *type/interface/record universe* through interactions, with persistence and repair, and what exactly separates that growth from external supply and random noise?

2. **Alternative explanations and assumptions held open.** (a) W10-B's fixed semantic implementation structures `𝒮=(𝔅_s,Π,⊩)`, C2 ceiling, gadget classes `𝒢_fs`/`𝒢_prog` and external-stream `T_R`; (b) W10-J's finite-DAG supporter/role-cap theorem and its two escape conditions (growing supplied support or unbounded observation interface); (c) W9-J's finite-valuation bound for finite reaction fabrics and its support-level invisibility boundary; (d) an asynchronous, unclocked local assembly fabric on finite terms, with retention/duplication rules, a finite seed `{e:2}`, a declared observation/interface truncation semantics, damage = single-token deletion, and repair by replaying the same constructors; (e) comparison controls: external-stream atoms, preprogrammed tower, conserved-resource consumptive fabric, and fixed-interface observer. No global clock, foliation, metric, dimension, lattice, topology, physical substrate, quantum-gravity/curvature/agency/selection claim or observer frame is installed. Every claim names its seed, rule schema, interface budget, damage class and encoding.

3. **What counts as advance, boundary or failure.** *Advance:* a concrete local world from a finite seed with fixed finite local rules (no oracle/stream) in which (i) the type/record universe and the operational role hierarchy grow unboundedly through interactions, (ii) old types persist and single-token damage is locally repairable, and (iii) new types give genuinely new operational distinctions under an endogenous interface, together with an exact characterization of what is and is not supplied. *Boundary:* an exact fixed-interface cap `q_b` (every budget `b` sees finitely many roles; unbounded role complexity requires unbounded interface budget) and an exact separation from external-supply/random-noise worlds (endogenous derivability + compressibility + repair vs fresh atoms/incompressible stream/no repair). *Failure:* claiming unbounded semantic novelty at a fixed interface/supporter budget; claiming the family is an anti-spectator or W7-F `Nov` witness (its trace is computable); claiming unlimited growth in a conserved finite-resource reaction world; or treating theorem/lab counts as conceptual progress.

4. **Avoiding proxy progress.** The load-bearing tests are: (i) Is the type universe genuinely generated by interactions from a finite seed, rather than selected from an external stream or fixed external tower? (ii) Do new types produce new operational roles or only new names? (iii) Do persistence and repair hold under the same rules, without a separate repair template? (iv) What exactly caps the role diversity at fixed supporter/interface budget? (v) What separates this from random noise/external supply? The lab enumerates finite terms and finite checks; those counts certify finite instances only and are not the claim.

5. **Unresolved and redirection.** The family below shows that the right place to formulate finite-support growth is an **expanding-interface / expanding-type profile**, not a binary anti-spectator predicate. Fixed-interface semantic novelty remains capped (`q_b`); unbounded role complexity in the family is paid for by an expanding interface (generated internally) plus non-conservation/retention (a finite rule that copies/reuses records). The trace is computable, so the old `¬Comp`/`Nov` route is not satisfied; the family is not an anti-spectator witness. Whether a genuinely non-effectively presented or branch-dependent interface can evade both the fixed-interface cap and the gadget reduction remains `[O]`; the constructive finding is a positive cumulative organization family with an exact boundary, not a resolution of the overall program.

---

## 1. The local assembly world `TreeWorld`

### 1.1 Types, seed, rules, locality

**Definition 1.1 (term universe) [D].** Let `T` be the set of finite rooted ordered terms over one leaf `e` and constructors `s` (unary) and `p` (binary):
\[
  T ::= e \mid s(t) \mid p(t_1,t_2).
\]
The **size** `|t|` is the number of constructor nodes (`|e|=0`, `|s(t)|=1+|t|`, `|p(t_1,t_2)|=1+|t_1|+|t_2|`).

**Definition 1.2 (`TreeWorld` fabric) [D].** A state is a finite multiset `μ:T→ℕ`. The finite seed is
\[
  \mu_0 = \{e:2\}
\]
(two leaf tokens). The fixed finite local rule schema `R` has two rule forms, for any `x,y∈T`:
\[
  \mathsf{s}(x):\ x \longrightarrow x + s(x), \qquad
  \mathsf{p}(x,y):\ x + y \longrightarrow x + y + p(x,y).
\]
A **firing/event** consumes at most two tokens and produces at most three, all from its inputs plus one wrapper; it is therefore a bounded-arity local causal event. A **history** is a finite sequence of enabled firings from `μ0`; an **infinite history** has infinitely many firings. There is no global clock, scheduler, precedence from a metric, or external input: the complete fabric is the collection of all firing histories, and a state's support is an observable of the current multiset (existence in the fabric is separate from an embedded observer's accessibility). `TreeWorld` is **non-consuming/retaining** (every input is reproduced); the only resource growth is retention/reuse of existing records, and token count increases by 1 at every firing. Damage class `𝔇` for this lane is **single-token deletion**: delete one token of one type from a state.

**Remark 1.3 (locality and no hidden supply) [D].** Each rule is a local binary/ternary reaction on co-present tokens; no event reads the whole state or a global count. The rule schema is finite and independent of stage `n` and of any target object. The seed, alphabet and rule schema are the entire supplied content `[S]`; no type `t≠e` is supplied. Asynchronous firing order is not an information source: different firing orders may yield different intermediate multisets, but the type universe reachable by arbitrary finite histories is the closure generated below.

### 1.2 Derived type universe and first exact facts

Let `T_n := {t∈T : |t|≤n}` and `a_n := |{t∈T : |t|=n}|`.

**Theorem 1.1 (exact enumeration and reachability) [D]/[H]/[E].**
1. `T` is the least set containing `e` and closed under `s` and `p`; every `t∈T` is generated from `μ0` by at most `|t|` firings of `R`. (`|t|` is a structural size, not in general the minimum firing count: retention can share a retained token, e.g. `p(s(s(e)),s(e))` has size `4` and is derivable in `3` firings.)
2. For all `n≥0`,
   \[
     a_0=1,\qquad a_n = a_{n-1}+\sum_{i=0}^{n-1} a_i\,a_{n-1-i}.
   \]
   Hence `a_1=2, a_2=6, a_3=22, a_4=90, a_5=394, …`; `|T_n| = Σ_{k≤n} a_k` (`121` for `n=4`), and `a_n ≥ 2·3^{n-1}` for `n≥1`, so the type universe is infinite and grows exponentially in size.
3. From `μ0={e:2}` the state
   \[
     C_n := \{e:2\} \cup \{t:1 : t∈T_n,\ t≠e\}
   \]
   is reachable by legal firings of `R` alone.

*Proof.* (1) Structural induction gives the upper bound `|t|`: derive the child(ren) (retention keeps all previously present tokens) and fire the wrapper. No lower-bound equality with `|t|` is asserted (sharing via retained tokens can shorten derivations). (2) A term of size `n≥1` has root either `s(x)` with `|x|=n−1` (`a_{n-1}` choices) or `p(x,y)` with `|x|+|y|=n−1` (`Σ a_i a_{n-1-i}` choices); these cases are disjoint. This is the large Schröder recurrence (OEIS A006318: `1,2,6,22,90,394,…`, where the entry records unary-rooted unary-binary trees) `[P]`. The lower bound: for `n≥2`, the sum includes `i=0` and `i=n−1`, so `a_n ≥ a_{n-1} + a_{n-1} + a_{n-1} = 3a_{n-1}`, with `a_1=2`; induction gives `a_n ≥ 2·3^{n−1}`. (3) Order `T_n` by nondecreasing size. To add `t=s(x)`, a copy of `x` is present by induction and one `s(x)` firing retains `x` and adds `t`. To add `t=p(x,y)`: if `x≠y`, copies of `x` and `y` are present and one `p(x,y)` firing retains both and adds `t`; if `x=y`, two tokens of type `x` are needed. If `x=e`, the seed has two leaf tokens (each firing retains its inputs, so the leaf multiplicity is never reduced below 2); if `x≠e`, recursively derive an extra copy of `x` from its components (same construction, smaller size), then fire `p(x,x)`. All previously present types are retained. `□`

`[E]` the lab generates all terms up to `N=4` independently by the recurrence and by iterative closure: `[1,2,6,22,90]`, total `121`; constructing `C_4` from `{e:2}` took `122` firings, ending with `124` tokens, `2` leaves and all `121` types present. The symbolic statements for all `n` are the proof above; `N=4` is a bounded check only.

---

## 2. Cumulative organization: interface roles, growth, repair, separation

### 2.1 Declared depth-truncation interface budget and role profiles

The finite seed alone does not make distinctions visible: an observer needs an interface through which records are read. The interface itself is built from the same constructor grammar (probe terms); the lane declares an explicit depth-budget observational semantics, which the lab can count exactly.

**Definition 2.1 (interface truncation `trunc_b`) [D].** For `b≥0` and `t∈T`, define `trunc_b(t)` recursively:
\[
  \mathrm{trunc}_0(t) = ?;\qquad
  \mathrm{trunc}_b(e)=e,\quad
  \mathrm{trunc}_b(s(x))=s(\mathrm{trunc}_{b-1}(x)),\quad
  \mathrm{trunc}_b(p(x,y))=p(\mathrm{trunc}_{b-1}(x),\mathrm{trunc}_{b-1}(y))
\]
for `b≥1`. Thus `trunc_b(t)` displays all constructor nodes at depth `< b` from the root and replaces the frontier below depth `b−1` by `?`. An **interface budget `b`** is the number of constructor levels an embedded reader/probe can traverse; it is the declared observer interface, not a global clock or metric. Define the `b`-**role profile** `π_b(t):=trunc_b(t)`, and `t ≡_b u` iff `π_b(t)=π_b(u)`. A **new distinction at budget `b+1`** is a pair `(t,u)` with `t≠u`, `t≡_b u`, and `t≢_{b+1} u`.

**Theorem 2.1 (exact fixed-interface role cap and its attainment) [D]/[H]/[E].**
1. Let `V_b` be the set of possible values of `trunc_b`. Then
   \[
     q_0:=|V_0|=1,\qquad q_b:=|V_b| = 1 + q_{b-1} + q_{b-1}^2\quad(b≥1).
   \]
   Values: `q_0=1, q_1=3, q_2=13, q_3=183, q_4=33673, q_5=1133904603, …`.
2. For every finite stage `n` and every budget `b`, the number of `b`-roles visible in `T_n`, `R(b,n):=|{π_b(t): t∈T_n}|`, satisfies `R(b,n) ≤ q_b`; in particular no observer with fixed budget `b` can distinguish more than `q_b` roles among any number of generated records.
3. The full infinite universe attains the cap: `R(b,∞):=|{π_b(t):t∈T}| = q_b` for every `b≥0`.

*Proof.* (1) `V_0={`?`}`. For `b≥1`, a value is either `e` (a visible leaf), `s(v)` for `v∈V_{b-1}`, or `p(v,w)` with `v,w∈V_{b-1}`; these three cases are disjoint, giving `1+q_{b-1}+q_{b-1}^2`. (2) immediate from `π_b(t)∈V_b`. (3) By structural induction on `v∈V_b`, replace every `?` at the frontier by `e` (or any leaf) to obtain a finite term `t_v`; because `trunc_b` replaces nodes at depth `b` by `?` before inspecting whether they are leaves (the `b≤0` clause precedes the leaf clause), `trunc_b(t_v)=v`. Hence all `q_b` values occur. `□`

`[E]` For all terms of size `≤4` (`121` terms) the lab computes distinct profile counts for `b=0..5` as `[1,3,13,67,121,121]`. The caps hold at every `b`; `b=1` and `b=2` attain the cap exactly (`3` and `13`), while `b=3,4` are limited by the size-`4` enumeration (symbolically the infinite universe attains `q_b` for every `b`).

### 2.2 Unbounded new operational distinctions (cumulative role hierarchy)

**Theorem 2.2 (unbounded role refinement family) [D]/[H]/[E].** For every `b≥1`, define
\[
  u_b := s^{\,b-1}(p(e,e)),\qquad
  v_b := s^{\,b-1}(p(s(e),e)).
\]
Then:
1. `u_b, v_b ∈ T`, with `|u_b|=b` and `|v_b|=b+1`; both lie in `T_{b+1}`.
2. `u_b ≡_b v_b` and `u_b ≢_{b+1} v_b`. Equivalently, the minimum interface budget that distinguishes them is exactly `b+1`.
3. Hence for every `b` there is a pair of generated types that are operationally indistinguishable at interface budget `b` but are operationally distinct at budget `b+1`; the minimum distinguishing budget of generated distinctions is unbounded.

*Proof.* `u_b` has `b−1` unary wrappers above `p(e,e)`; at depth `b−1` both terms have root `p`, and all nodes at depth `b` and below are replaced by `?` by `trunc_b`, so `trunc_b(u_b)=s^{b-1}(p(?,?))=trunc_b(v_b)`. At budget `b+1`, nodes at depth `b` become visible: `u_b` has `p(e,e)` (a leaf at depth `b`), while `v_b` has `p(s(?),e)` (the root at depth `b` is `s`, distinct from leaf `e`); hence `trunc_{b+1}(u_b)≠trunc_{b+1}(v_b)`. For any `k≤b`, `trunc_k` is a further coarsening of `trunc_b`, so equality at `b` implies equality at `k`; the minimum is exactly `b+1`. `□`

`[E]` The lab verifies the pairs `u_b,v_b` for `b=1,2,3` (all in closure, sizes `(1,2),(2,3),(3,4)`, equal at budget `b`, distinct at `b+1`, minimum distinguishing budget `b+1`) and reports counts of distinct profiles `[1,3,13,67,121,121]` for size `≤4`, with new distinct classes added by raising budget `[2,10,54,54,0]` for `b=0..4` (the final `0` is the size-`4` truncation saturation, not a symbolic claim). Symbolically, in the full infinite universe the profile classes at budget `b` are `q_b`, strictly increasing, so every budget increase produces new distinctions `q_{b+1}−q_b > 0`.

**Definition 2.3 (cumulative organization profile relative to seed and supporter budget) [D].** For this declared world, define the profile of a finite stage `n` by the tuple of exact quantities:
- **Endogenous derivability:** every `t∈T_n` has a finite derivation from `μ0` under `R` of length at most `|t|≤n`; no fresh symbol occurs (`§2.4`).
- **Structural type growth:** `|T_n|=Σ_{k≤n} a_k`, strictly increasing and unbounded (`a_n≥2·3^{n−1}`), with `T_n⊂T_{n+1}` (`Theorem 1.1`).
- **Role refinement:** for each `b≤n−1`, the pair `(u_b,v_b)` is indistinguishable at budget `b` and distinguishable at `b+1`; `R(b,n)` is bounded by `q_b` and `R(b,∞)=q_b` (`Theorem 2.1`, `2.2`).
- **Persistence and repair:** `C_n` is reachable and every single-token deletion from `C_n` is repairable by `R` alone (`Theorem 2.3`).
- **Compressibility / non-noise:** the stage-`n` frontier has a uniform finite description from `n` (`§2.4`), and no external atom is required.

These are deliberately multi-dimensional: unbounded structural/interface novelty is not collapsed into a single scalar, and fixed-budget role count is separated from unbounded-budget role complexity.

### 2.3 Persistence and single-token repair from the same rules

**Theorem 2.3 (closure reachability and single-token repair) [D]/[H]/[E].** Let `C_n` be the closure state of Theorem 1.1(3).
1. `C_n` is reachable from `μ0={e:2}` using only `R`.
2. For every token `x` in `C_n`, deleting one token of type `x` yields a state `C_n−x` from which `R` alone can reach a state containing at least one token of every type in `T_n`. The repair uses at most `|x|≤n` further firings for non-leaf `x` (and `0` firings for a deleted leaf, since one of the two seed leaves remains and every other type is present). No external template, oracle or repair-specific rule is used: every repair firing is the same constructor rule that generates the type.
3. Qualification `[B]`: restoring *two* leaf copies after deleting one leaf is impossible because no rule creates `e` from other types. The appropriate persistence invariant is "at least one leaf and at least one of every type in `T_n`"; if both seed leaves are deleted (a two-token damage), the fabric has no leaf and cannot construct any non-leaf type (the empty-support absorbing failure).

*Proof.* (1) is Theorem 1.1(3). (2) If `x=e`, `C_n−e` still has one `e` and all other types, so the target already holds. If `x=s(y)`, `y` is still present; fire `s(y)` to recreate `s(y)`. If `x=p(y,z)` with `y≠z`, fire `p(y,z)` to recreate `p(y,z)` (both components present). If `x=p(y,y)`: if `y=e`, the two leaves are present and one firing `p(e,e)` recreates `x`; if `y≠e`, first derive one extra token of `y` from its immediate components (recursively, the same argument with strictly smaller size), then fire `p(y,y)`. The recursive extra-copy derivation costs at most `|y|` firings, so the total is at most `|y|+1≤|x|`. Every firing retains its inputs, so all other types remain present and no type is lost during repair. (3) `e` is the only source of leaves; under `R`, `s`/`p` outputs contain `e` only as a retained input, and no rule produces a token of type `e` unless one was already consumed and returned. Deleting both leaves leaves no possible firing (all rule premises require a term token, and any remaining term was itself built from `e` but cannot be turned into `e`). `□`

`[E]` `N=4` (`121` types): the lab's constructive planner repairs all `121` single-token deletions with `0` failures, maximum `2` firings, total `122` repair firings; `N=2` (`9` types): independent exhaustive BFS over multiplicity-capped states finds the target reachable after every deletion (`0` steps for `e`, `1` step for each of the other `8` types). The all-`n` statement is the symbolic proof above; the two finite checks are bounded certificates.

### 2.4 Endogenous derivability and exact separation from external supply/random noise

**Definition 2.4 (external-stream control world) [D].** Given a sequence of fresh symbols `(a_n)` with `a_n∉T` and no derivation by `R`, define a stream-enriched world by adjoining at stage `n` an external supply event that introduces `a_n` (and rules that may consume it). This is the declared analogue of W10-B's `T_R`/external-primitive regime, with `a_n` treating fresh tokens as supplied data. The sequence may be computable (a preprogrammed tower) or incompressible (an external random stream).

**Theorem 2.4 (separation of endogenous closure growth from external supply/noise) [D]/[H].** For `TreeWorld` and the stream control:
1. **No fresh symbol / derivability.** Every `t∈T` is built from the sole seed symbol `e` by a finite term in `s,p`; no `a_n` belongs to `T`, and no rule of `R` has an `a_n` in any output unless it was supplied in an input. Thus `TreeWorld` has no external primitive at any stage; the stream control violates endogenous derivability already at stage 0 (the first fresh atom is not derivable from `μ0` and `R`).
2. **Compressibility vs incompressibility.** Let `X_n` be a canonical encoding of the stage-`n` frontier (e.g. the sorted list of `enc(t)` for `t∈T_n`, or `u_n`/`v_n`). A fixed program depending only on `R` and `n` enumerates `T_n` from `e`; hence, in any standard prefix-free Kolmogorov/description model, `K(X_n) ≤ K(n)+O(1) = O(log n)` (with a self-delimiting `n`; if `n` is given as an explicit counter, `O(log n)` bits suffice). For a stream control whose first `n` fresh atoms encode an incompressible `n`-bit string (e.g. a Martin–Löf random stream, so `K(a_0…a_{n−1})≥n−O(1)`), every encoding of the stage-`n` frontier that contains those atoms has `K≥n−O(1)`, which cannot be `O(log n)` for large `n`. Thus the endogenous frontier is highly compressible and predictable from the finite rule/seed; an incompressible external stream is not.
3. **Repair separation.** If a supplied atom `a_n` is deleted, no rule of the base schema can regenerate it from surviving terms; repair requires external resupply. `TreeWorld` repairs every single-token deletion from surviving components (`Theorem 2.3`), with no supply.
4. **No scheduler-as-info.** The growth of `T` does not depend on a selected branch or random firing order: `T` is the closure of `μ0` under `R`, and any fair-enough infinite history that keeps firing constructors reaches unboundedly many types; a specific schedule can change which states are visited, not the derivability of types from the seed. The stream control's new atoms are not in this closure under any schedule.

*Proof.* (1) structural induction on term formation and rule outputs. (2) The generating program is described in Theorem 1.1; standard invariance of Kolmogorov complexity under fixed programs gives `K(X_n)≤K(n)+O(1)`; the stream claim is the defining property of incompressible/ML-random streams (elementary counting: a program of length `≤log n+c` cannot cover `2^n` possible streams for large `n`). (3) `R` has no rule whose output is `a_n` without an `a_n` input; terms built from `e` never contain `a_n`. (4) reachability is the least closure; firing order affects only the multiset path, not membership in `T`. `□`

**Reading.** This gives the exact separation asked for: `TreeWorld`'s unbounded type/interface growth is neither an external stream nor random noise—it is endogenously derivable, compressible, repair-closed and schedule-independent in its type closure. But it is also not noncomputable novelty: the type universe is countable and computably enumerable (a fixed grammar), and `¬Comp` fails. In W7-F/W10-B language, this is a programmable generative grammar, not an external-stream witness; its positive content is the *structural/interface* growth and repair closure, not a violation of the old effectiveness/Nov ceiling.

**Remark 2.5 (conservation boundary) [D]/[I].** W9-J Theorem 4 (`[I]`) states that a finite reaction fabric with an additive valuation `ν:T→ℕ_{>0}` non-increasing on every rule has finite reachable state space. `TreeWorld` has no such valuation: each firing has one more output token than input (`s`: 1→2, `p`: 2→3), so `ν≡1` strictly increases; retention duplicates records. Consequently, **unbounded structural type growth from a finite seed requires non-conservation (retention/copying) or an infinite/generative rule schema**: under finite rules and any non-increasing additive resource valuation, only finitely many types can ever appear. The finite schema in `TreeWorld` achieves unbounded type growth precisely by retaining inputs (copying/reuse), which is a declared resource assumption, not a supplied oracle. A consumptive variant with `s(x): x→s(x)` and `p(x,y):x+y→p(x,y)` satisfies `ν≡1` non-increasing and can reach only finitely many types from `μ0` (indeed no new tokens beyond the seed budget; the lab does not need to simulate this, it is W9-J Theorem 4 `[I]`). This locates the exact resource price of the positive family.

---

## 3. Relation to W10-B and W10-J: what this constructive lane does and does not refute

### 3.1 Against W10-B's semantic ceiling and gadget reduction

- W10-B's Lemma 3.1 `[I]`: for any semantic implementation structure `𝒮=(𝔅_s,Π,⊩)` satisfying (I1)–(I5), any finite `P_0`, and any C2 sequence `β_{n+1}∈ℳ(P_0∪{β_0,…,β_n})`, we have `β_n∈ℳ(P_0)` and `⊕P_0⪰β_n`. **`TreeWorld` does not violate this.** If one fixes the semantic structure with behaviors as terms and protocols generated by the fixed constructors `P_0={e,s,p}`, every term is in `ℳ(P_0)`; no term lies strictly above the fixed top, and no new implementation power appears. The staged construction uses no external primitive outside the fixed constructor algebra.
- W10-B's Theorem 3.6/3.7 `[I]`: an infinite-rank carrier whose selector/observation/repair is a fixed finite program is a programmable gadget `F_T⊗G_prog` and reduces to `GA(F_T)`. `TreeWorld` is deterministic and computable, so it is not a counterexample to that theorem; it has no random branch `T` and fails `¬Comp`. Its type universe is an infinite computably enumerable set, exactly the kind of object W10-B classified as a gadget/semantic closure, not as a refutation.
- **What changes:** W10-B's framework assumes a *fixed* `𝔅_s`, fixed protocol class `Π` and fixed observation semantics. `TreeWorld` makes the set of record types and the interface/probe terms themselves grow through the same local constructors. Inside a fixed semantic structure this is syntactic infinite rank (already under W10-B's ceiling); relative to an expanding interface budget it produces genuinely new operational distinctions (`Theorem 2.2`). Thus the constructive escape is not from `ℳ(P_0)` but from a *fixed observation/interface universe*. If an anti-spectator claim is about pure behavior from fixed primitives, W10-B's ceiling remains intact; if it is about endogenous type/interface growth, the right object is the expanding-interface profile, and its cost is explicit: retention/non-conservation plus a growing interface budget.

### 3.2 Against W10-J's finite-supporter role cap

- W10-J Theorem 1 `[I]`: a deterministic well-founded finite-interface fabric with `b` binary supplied support bits has at most `2^{2^b}` binary role functions. `TreeWorld`'s seed has one binary symbol `e` with multiplicity `2`; at fixed interface budget `b` its role count is `R(b,∞)=q_b` (exact finite, `q_1=3, q_2=13, q_3=183, …`), far below `2^{2^{O(b)}}` and in particular **finite for every fixed `b`**. So the fixed-budget cap is not violated; the growth in `b` comes from the observer's interface budget, not from new functions of a fixed `b`-bit boundary.
- W10-J §5.3(2) `[I]` predicted exactly this: infinite-rank semantic closure can at best produce a *relative* witness where the declared interface is unbounded or the law class is restricted; an unbounded observation interface is itself supporter content. `TreeWorld` confirms that prediction constructively: the interface/probe terms are generated by the same local rules (so they are not an external oracle or stream), but an observer using only a fixed budget `b` cannot see the unbounded hierarchy; its role diversity is capped at `q_b`.
- **What changes:** the negative `2^{2^b}` cap is not the end of the constructive story: a finite seed plus a retaining local grammar can generate an unbounded record/type universe and unbounded *budget-indexed* roles with persistence and repair, without oracle/stream. The price is (i) a growing interface budget for the observer (though the probe structures are endogenous), (ii) non-conservation/retention (Remark 2.5), and (iii) computability/compressibility (no noncomputable `Nov`). This is a positive family of *cumulative structural/interface organization*, not a positive anti-spectator witness.

### 3.3 Exact boundary statement B (what is and is not separated)

**Boundary B [D]/[H].** In `TreeWorld`:
1. **Unbounded structural/interface growth from a finite seed is possible** with persistence and single-token repair, using only a finite local rule schema and no external oracle/stream (`Theorems 1.1, 2.2, 2.3, 2.4`).
2. **Unbounded semantic novelty at a fixed supporter/interface budget is impossible**: for every fixed `b`, roles are capped at `q_b`, and there are generated pairs indistinguishable at `b` yet distinct at `b+1` (`Theorem 2.1, 2.2`). So the unbounded role hierarchy is not visible to any fixed finite interface.
3. **Unbounded structural growth in a conserved finite-resource reaction world is impossible** under W9-J's additive non-increasing valuation; `TreeWorld` needs retention/non-conservation (Remark 2.5).
4. **Growth is separated from external supply/random noise** by endogenous derivability, compressibility `O(log n)`, local repairability and schedule-independent type closure, versus fresh atoms, incompressibility `≥n−O(1)` (for a random stream), irreparability and external resupply (`Theorem 2.4`).
5. **No anti-spectator / W7-F `Nov` claim:** `TreeWorld` is deterministic and its type/state enumeration is computable, so `¬Comp` and positive-rate `Nov` fail; it is not a non-vacuous anti-spectator witness against `𝒢_prog`/oracle/stream classes. The new object is a multi-dimensional cumulative-organization profile, not a binary escape from the old ceiling.

---

## 4. Exact finite lab evidence `[E]`

Lab directory: `experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface/`.

| file | role |
|---|---|
| `w11c_lab.py` | deterministic stdlib producer; closure terms up to `N=4`, closure state, trunc profiles/caps, witness pairs, repair planner/BFS, external control; writes `results.json` |
| `check_w11c.py` | independent checker (does not import producer); iterative closure recomputation, profiles/caps/witnesses/BFS/digest; `43/43` checks pass |
| `test_w11c.py` | 6 stdlib `unittest` tests, all pass |
| `results.json` | deterministic exact output; canonical digest `7d21fb99ecfcd546243768b480afeff677990d9a928616444f6ad035bd0e2f3b`; file SHA-256 `d7944b0a442bde39e65909e8e805dffd9c11910f28361991e6e0b97cddc0e7ee` |
| `README.md` | scope, commands, limits |

Commands run (from lab directory; or with relative paths from repository root):

```bash
cd experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface
python3 w11c_lab.py results.json
python3 check_w11c.py results.json
python3 -m unittest -v test_w11c.py
PYTHONHASHSEED=1 python3 w11c_lab.py r1.json
PYTHONHASHSEED=2 python3 w11c_lab.py r2.json
cmp -s r1.json results.json && cmp -s r2.json results.json
sha256sum results.json
```

Observed in this pass: producer exits 0; independent checker prints `43 total, 43 passed, 0 failed`, `ALL W11-C INDEPENDENT CHECKS PASSED`; unittest `Ran 6 tests ... OK`; two `PYTHONHASHSEED` reruns byte-identical to `results.json` (`DETERMINISTIC_OK`). Key exact outputs:

- Closure counts by size `[1,2,6,22,90]`, total `121` terms up to size `4`; recurrence and iterative-closure check agree.
- Closure state from `{e:2}`: `122` firings, `124` tokens, `2` leaves, all `121` types present.
- Truncation profile distinct counts for `b=0..5`: `[1,3,13,67,121,121]`; caps `[1,3,13,183,33673,1133904603]`; cap holds at every `b`; `b=1` and `b=2` attain exactly; new distinct classes `[2,10,54,54,0]` for `b=0..4`.
- Witness pairs `u_b,v_b` for `b=1,2,3`: in closure, sizes `(b,b+1)`, `trunc_b` equal, `trunc_{b+1}` distinct, minimum distinguishing budget `b+1`.
- Repair `N=4`: all `121` single-token deletions repaired, `0` failures, max `2` firings, total `122`; `N=2` BFS: all `9` deletions reachable (`e`: `0` steps; other `8`: `1` step).
- External control: no fresh atom `a_0,a_1,a_2` in closure; `endogenous_derivability=true`.

**What is not computed.** Kolmogorov complexity values, prefix-free machine invariance constants, ML-randomness, infinite histories, infinite `T`, `q_b` attainment for all `b`, symbolic repair for all `n`, and the separations in `Theorem 2.4` are hand proofs or definitions, not finite lab outputs. The lab certifies finite combinatorial facts only; bounded enumeration at `N=4` is not promoted to an all-parameter claim.

---

## 5. Primary/prior-literature check (bounded search, exact qualification)

Searches run: `assembly theory selection evolution Copy number assembly index Sharma Nature 2023 primary paper`; `open-endedness novelty cumulative generative systems formal definition survey`; `"Evolutionary Innovations and Where to Find Them" arXiv 1806.01883 authors Taylor Dorn`. Snippets were leads only; the following were opened.

**Primary-read `[P]`:**
1. **OEIS Foundation Inc., sequence A006318, "Large Schröder numbers (or large Schroeder numbers, or big Schroeder numbers)," `https://oeis.org/A006318` (fetched and read in this pass).** Verified: sequence `1, 2, 6, 22, 90, 394, 1806, 8858, 41586, …`; comment by John Bodeen (May 29 2017): *"a(n) is the number of unary-rooted size n unary-binary trees (each node has either 1 or 2 degree out)"*; recurrence `a(n) = a(n-1) + Sum_{k=0..n-1} a(k) a(n-1-k)` and g.f. `(1-x-sqrt(1-6x+x^2))/(2x)`. Used only as prior-art identification of the exact count `[1,2,6,22,90,394,…]` for our unary/binary term grammar; no novelty claim is made for the enumeration or its generating function.

**Abstract-only read `[P-abs]`:**
2. **Tim Taylor, "Evolutionary Innovations and Where to Find Them: Routes to Open-Ended Evolution in Natural and Artificial Systems," arXiv:1806.01883v4 (21 Feb 2019), to appear in *Artificial Life* 25(2), 2019, DOI 10.1162/artl_a_00290; `https://arxiv.org/abs/1806.01883` (abstract page read).** Abstract distinguishes *exploratory*, *expansive* and *transformational* open-endedness in relation to the search space of phenotypic behaviours; notes that expansive/transformational open-endedness depends on factors such as "multiple domains of behaviour, transdomain bridges, and non-additive compositional systems" and on "the nature of the building blocks ... and the laws and properties of the environment". Relevance: prior-art conceptual distinction between new states within a fixed space and changes to the space/interface; our `TreeWorld` is an exact local-combinatorial instance of expanding record/role space relative to a fixed interface budget, not a claim to a new general definition of open-endedness. Only the abstract was read; no body theorem is cited.
3. **Search-result lead (not opened; local fetch of `https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf` aborted):** Banzhaf et al., "Defining and simulating open-ended novelty: requirements, guidelines, and challenges" (2016). Search snippets report a variation/innovation/emergence distinction and model-relative novelty; record as **snippet-only, not primary-read**, not load-bearing.
4. **Search-result lead (not opened):** Sharma et al., "Assembly theory explains and quantifies selection and evolution," *Nature* 622 (2023) 321–328, DOI 10.1038/s41586-023-06600-9; search snippet describes assembly index as minimum recursive joining steps plus copy number, high-index repeated objects as evidence of selection. Record as **snippet-only**; no theorem or definition from it is used here. (Our `TreeWorld` uses a recursive joining grammar and size=minimum joining/construction steps; the analogy to assembly index is noted as context only, not as a claim of equivalence or novelty.)

**Novelty/priority qualification.** The term enumeration is standard large Schröder combinatorics; the depth-truncation role counts `q_b` are elementary finite-state counting; the retention/repair argument is elementary induction; the open-endedness vocabulary is prior art. The contribution claimed here is internal and modest: an exact locally specified finite-seed family with unbounded endogenous type/interface growth and single-token repair, its exact fixed-interface cap `q_b`, its compressibility/repair separation from external supply, and its explicit reconciliation with the W10-B/W10-J ceilings. No priority or novelty claim beyond this framework is made; a bounded search cannot establish priority.

---

## 6. Failures, limits, hidden assumptions, open problems

- **Declared specialization, not a theory of all fabrics.** `TreeWorld` is an asynchronous multiset reaction fabric over a single free unary-binary term algebra, with a declared depth-truncation observation semantics. It is not an event-token configuration family with observer architecture, conflict, or geometry; it abstracts from physical substrate, conservation laws, noise and timing.
- **Retention/non-conservation is load-bearing `[B]`.** Every firing increases token count by 1; the rules copy/reuse inputs. Under any additive non-increasing valuation, W9-J Theorem 4 forces a finite reachable type set; so unbounded growth is impossible in a conserved finite-resource version (Remark 2.5). The "supporter budget" therefore includes the free-retention schema; if one counts copying as resource cost, the family's token count grows linearly with firings and unbounded growth requires unbounded total tokens/events (though only finite seed/schema is supplied, no external per-token supply).
- **Seed `e` is a special supplied primitive.** The seed has two leaf copies; no rule creates `e`. Deleting one leaf leaves organization intact; deleting both is an absorbing failure. `e` (and the choice of `s,p` as the constructor basis) is supplied `[S]`; a different basis/encoding changes the grammar and its counts. The role cap `q_b` is relative to the declared truncation semantics; changing the observer interface changes the profile (consistent with W10-J's observer-relative qualification).
- **No fixed-budget semantic novelty.** The family does not contradict W10-B Lemma 3.1 or W10-J Theorem 1; the unbounded role hierarchy is indexed by a growing interface budget. A reader must not cite this note as an anti-spectator, `Nov`, non-effective, or oracle-escape witness. The trace is computable; `¬Comp` fails; and `TreeWorld` is a fixed finite program's closure, so it is exactly the kind of programmable/infinite-rank structure W10-B classifies as gadget-like relative to a fixed semantic structure.
- **No Kolmogorov-complexity computation.** The `O(log n)` / `≥n−O(1)` claims are symbolic statements in a standard description model, not computed values; they depend on machine/encoding invariance up to `O(1)` and on the standard definition of an incompressible/ML-random stream. No finite lab output computes `K`, randomness or infinite behavior.
- **Finite lab bounds.** Enumeration is `N=4`; repair planner checks all 121 single-token deletions at `N=4`; exact BFS is only `N=2`; witness pairs are checked for `b=1,2,3`. The symbolic proofs cover all `n,b`; bounded checks are not all-parameter claims.
- **Liveness/fairness not formalized.** The existence of an infinite history with unbounded types requires continued firing; the note asserts existence and schedule-independent derivability, not a fairness theorem for every infinite history or an observer-accessibility notion in the complete fabric. An infinite history that stops firing after finitely many steps reaches only `T_n` for finite `n`; persistence is not automatic from existence of rules.
- **Unresolved `[O]`.** (i) A genuinely non-effective or branch-dependent expanding-interface world with a proved non-gadget invariant (combining this lane with W10-B's case (d)); (ii) a conserved-resource world with an *infinite* finite-presentation rule schema/generative grammar that grows types without retention—`TreeWorld` uses retention; (iii) quantitative resource/interface tradeoffs (minimal token growth per new role, minimal interface depth vs type size); (iv) observational semantics other than truncation (probe contexts as terms, interaction outcomes, observer access with bounded memory); (v) whether an expanding-interface profile can yield a non-vacuous *relative* anti-spectator criterion after declaring the interface budget as supporter content (W10-J §5.3(2)–(5)).
- **No physical/quantum-gravity/curvature/dimension/selection claim.** All objects are finite terms and local multiset reactions; no geometry, spacetime, metric, lattice, dimension, quantum or agency/evolution claim is made.

---

## 7. Files, commands, manifest, residual risks

**Created (only Wave-11 lane W11-C outputs; no prior file modified; no commit; no staged files):**
- `notes/computation_as_spacetime/wave11/W11-C_unbounded_interface_growth.md` (this note)
- `experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface/w11c_lab.py`
- `experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface/check_w11c.py`
- `experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface/test_w11c.py`
- `experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface/results.json`
- `experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface/README.md`

**Commands run (exact, from repository root or lab directory; results in §4):**
```bash
cd experiments/computation_as_spacetime/wave11/W11_C_unbounded_interface
python3 w11c_lab.py results.json
python3 check_w11c.py results.json
python3 -m unittest -v test_w11c.py
PYTHONHASHSEED=1 python3 w11c_lab.py r1.json
PYTHONHASHSEED=2 python3 w11c_lab.py r2.json
cmp -s r1.json results.json && cmp -s r2.json results.json
sha256sum results.json
```

**Readback evidence:** `results.json` canonical digest `7d21fb99ecfcd546243768b480afeff677990d9a928616444f6ad035bd0e2f3b`; file SHA-256 `d7944b0a442bde39e65909e8e805dffd9c11910f28361991e6e0b97cddc0e7ee`; independent checker `43/43`; unittest `6/6`; deterministic across two hash seeds; closure `[1,2,6,22,90]`, total `121`; profiles `[1,3,13,67,121,121]`; caps `[1,3,13,183,33673,1133904603]`; repair all `121` deletions at `N=4`, BFS all `9` at `N=2`.

**Residual risks.** (1) The positive "unbounded role complexity" is budget-indexed and not anti-spectator; a reader may over-read it as refuting W10-B/W10-J—§3 is explicit that it does not. (2) The role cap `q_b` is for the declared depth-truncation observation semantics; other observation interfaces (probe interaction, equality tests, richer labels) can change constants and counts, though any finite interface has a finite outcome alphabet and a finite cap by the same counting principle. (3) The compressibility claims are symbolic standard-Kolmogorov statements, not machine-checked; no exact `K` values are claimed. (4) The repair theorem depends on the closure state containing all types and on retention; from an arbitrary reachable state or under multi-token damage, reachability/repair is not established. (5) Literature search was bounded; Banzhaf PDF fetch failed and Sharma/Banzhaf are snippet-only; OEIS and Taylor abstract were read. Overall program remains open; this lane supplies a constructive family and exact fixed-interface boundary, not a resolution of sustained generative organization or emergent geometry.
