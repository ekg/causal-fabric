# T3 (Wave 3) — Configuration-Local Ancestry, Forcing, and Effective Influence

*Wave-3 Theory lane T3. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md`, and Wave-2 T2/T3/T6/L8/AUDIT_WAVE2 (plus Wave-1 J1 and Wave-1 CANDIDATE_FOUNDATIONS as cited). Timeboxed note only; no code, no Lean, no commit. Evidence labels: `[H]` derived/proved here; `[I]` inherited from prior internal notes; `[P-inherited]` primary-source passage verified in a prior lane and cited by exact locator, **not re-fetched in this timebox**; `[O]` open/interpretive.*

## 0. Orientation record (per `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what organization a causal fabric must possess for coherent, extended, generative computation, with exact theorems and boundary counterexamples. The Wave-3 priority is layer 2: generalize influence–ancestry and effective-dependence results from finite acyclic DAGs to rooted/hereditary configuration structures, event structures, disjunctive causes, and an explicit intervention algebra; prove exact configuration-local implication theorems; separate forcing order from production/cause; and state where indefinite-order/contextual fabrics fail.
2. **Alternatives and assumptions.** (a) A rooted **possibility complex** `(E, C)` that is hereditary (downward closed under arbitrary subsets); (b) a rooted **configuration structure** in the van Glabbeek–Plotkin sense, not assumed hereditary; (c) an **event structure** `(E, ≤, #)` or pure event structure `(E, ⊢)`; (d) a **local production fabric** adding finite mechanism scopes and relations to `(E, C)`; (e) a **contextual sheaf/process** object with possibly no global section and no definite causal order. No global clock, foliation, metric, lattice or supplied spatial order is assumed. The main theorems are classical-definite and finite/grounded; the non-classical and infinite boundaries are stated in §6.
3. **Advance / boundary / failure.** Advance: an exact formula for configuration-local forcing in terms of minimal realized pasts, an intersection-versus-union separation between forcing and production, an explicit intervention algebra, and a local influence⇒production-ancestry theorem with a sharp conjunctive corollary. Boundary: hereditary families make forcing trivial (so passive `C` cannot supply ancestry), disjunctive causes make influence exceed local forcing, contextuality/indefinite order removes the single-history domain of the theorem. Failure would be equating forcing with production, treating a declared scope as a realized cause, or extending the theorem silently to empty global sections or process matrices.
4. **Avoiding proxy progress.** No theorem count, finite-witness count or checklist is offered as progress. The load-bearing content is the carrier distinction (§1), the exact forcing formula (Theorem 1), the three-layer separation (§3), the intervention algebra and local implication theorem (Theorem 2 / Corollary 2a), and the explicit failure boundaries (§6). The finite witnesses are included only where each separates a named layer.
5. **Unresolved.** A complete equational axiomatization and representation theorem for intervention algebras; stochastic/quantum intervention semantics; non-well-founded/cyclic support semantics; canonical factorization for arbitrary relational fabrics; compactness for infinite locally finite fabrics; whether any of this yields a non-vacuous generativity predicate. Findings redirect attention from "derive order from `C`" to "declare production structure and intervention algebra explicitly, then test what forcing still recovers."

---

## 1. Carriers, forcing, and the hereditary collapse

### 1.1 Configuration structures and two forcing orders

**[DEF-1 Rooted configuration structure.]** A *rooted configuration structure* is `(E, C)` with `E` a set of event occurrence tokens, `∅ ∈ C ⊆ P(E)`, and `C` nonempty. An event `e` *occurs* if `e ∈ ⋃C`. `(E, C)` is **hereditary** if `C ∈ C` and `D ⊆ C` imply `D ∈ C` (a rooted possibility complex). It is **coincidence-free** if no two distinct occurring events belong to exactly the same configurations.

Event tokens are occurrences, not event types. No order, time, graph or metric is primitive.

**[DEF-2 Global and configuration-local forcing.]**
- *Global forcing*: `u ⊑ v` iff for every `C ∈ C`, `v ∈ C ⇒ u ∈ C` ("`v` cannot occur without `u`").
- For a base configuration `C ∈ C`, let `C↓C := {D ∈ C : D ⊆ C}`. The *configuration-local forcing preorder at `C`* is
  \[
  u \sqsubseteq_C v \iff \forall D\in\mathcal C\ (D\subseteq C,\ v\in D \Rightarrow u\in D).
  \]
- Write `u ⊏_C v` for `u ⊑_C v` and not `v ⊑_C u`; write `u ≡_C v` for mutual local forcing. Define the *local strict past* `p_C(v) := {u : u ⊏_C v}` (including only events other than `v`).
- `u ⊑ v` implies `u ⊑_C v` for every `C` containing `v`, but not conversely. Local forcing can be strictly stronger than global forcing because it quantifies over fewer histories; it can also weaken as `C` grows.

This is the configuration-local relation used in Wave-2 T3 and the L8 oracle (`d <_C e`), indexed here by `C↓C` rather than by all of `C`.

**[PROP-1 Basic forcing facts.]** `[H]`
1. `⊑` and each `⊑_C` are reflexive and transitive preorders; mutual forcing is an equivalence relation and the quotient is a partial order.
2. Every `D ∈ C` is a lower set for `⊑` and, when `D ⊆ C`, for `⊑_C`.
3. *Downward monotonicity of local forcing:* if `D ∈ C` and `D ⊆ C`, then `u ⊑_C v ⇒ u ⊑_D v` (fewer subconfigurations, more forcing). Local forcing is therefore **not monotone under context extension**: a dependence true in a branch can disappear in a larger branch containing an alternative.
4. If `C` is finite, `⊑_C` is a partial order on its coincidence classes; strict local forcing is automatically acyclic because a forcing cycle collapses into `≡_C`.

*Proof.* Reflexivity and transitivity are immediate quantifier manipulations; (2) is DEF-2; (3) is inclusion of quantifier domains; (4) quotienting a preorder by mutual entailment gives a partial order. `∎`

**[PROP-2 Hereditary collapse.]** `[H]` Let `(E, C)` be rooted and hereditary and let every event occur. Then for distinct occurring events `u ≠ v`:
\[
u \not\sqsubseteq v,\qquad u \not\sqsubseteq_C v \quad\text{for every } C\in\mathcal C \text{ with } v\in C.
\]
Consequently both global and configuration-local strict forcing are empty on distinct events.

*Proof.* Since `v` occurs and `C` is hereditary, `{v} ∈ C`. For any `C ∈ C` with `v ∈ C`, also `{v} ⊆ C` and `{v} ∈ C`; `{v}` contains `v` but not `u ≠ v`. Hence the defining universal quantifier for `u ⊑ v` or `u ⊑_C v` fails. `∎`

**Consequence (load-bearing).** A rooted hereditary possibility complex cannot encode nontrivial ancestry or enabling order in its passive family. Every nontrivial ancestry claim on such a carrier must come from a supplied production/mechanism structure (as in Wave-2 T6 Theorem 1's declared scopes `X_v`), not from `C`. Equivalently, the useful passive carrier for forcing-recovery results is the **rooted non-hereditary** configuration structure (event structures are the basic examples); heredity must be recorded separately, as in the L8 oracle ("equating them would destroy the forcing recovery of a causal order").

**[PROP-3 Prime event structures recover causal order.]** `[I/P-inherited]` Let `(E, ≤, #)` be a prime event structure (Winskel 1987; van Glabbeek–Plotkin 2009), with `C` the conflict-free down-sets. Then for occurring `u, v`:
1. `u ⊑ v` iff `u ≤ v` (global forcing equals causal order).
2. For `C ∈ C`, `⊑_C` is the restriction of `≤` to `C`; in particular `p_C(v) = {u ∈ C : u < v}`.

*Proof.* Every configuration containing `v` is a down-set and hence contains every `u ≤ v`. Conversely, if `u ≰ v` and `v` occurs, the principal down-set `↓v` is conflict-free (Winskel's conflict heredity: if `x # y ≤ v`, then `x # v`, contradicting occurrence of `v`) and is a configuration containing `v` but not `u`. For local forcing the same argument applies to any subconfiguration of `C`: `↓v ⊆ C` when `v ∈ C`. `∎`

Thus prime/stable event structures are the exact event-structure class where the finite-DAG influence–ancestry intuition survives, once production scopes are read as causal antecedents.

---

## 2. Exact forcing–enabling correspondence at a configuration

The following is purely about the passive family `C` and is exact for finite configurations; it makes precise the difference between "forced in every branch" and "a possible branch-local precursor."

**[DEF-3 Realized minimal pasts.]** For `C ∈ C` finite and `v ∈ C`, define
\[
\mathcal X_C(v):=\min_{\subseteq}\{\,D\setminus\{v\} : D\in\mathcal C,\ D\subseteq C,\ v\in D\,\},
\]
where `min` selects minimal elements under inclusion. Call `X ∈ \mathcal X_C(v)` a *realized minimal enabling past of `v` in `C`*. (It is a past of a realized configuration `D = X ∪ {v}`, not merely a syntactic scope.) Define the *local enabling multiplicity* `κ_C(v) := |\mathcal X_C(v)|`. For global forcing use `\mathcal X(v) := \min{D\setminus\{v\} : D\in C, v\in D}`.

**[THEOREM 1 Exact configuration-local forcing/enabling formula.]** `[H]` Let `(E, C)` be rooted, `C ∈ C` finite, `v ∈ C`, and `u ∈ C` with `u ≠ v`. Then:
1. Every `D ∈ C` with `D ⊆ C` and `v ∈ D` contains `X ∪ {v}` for some `X ∈ \mathcal X_C(v)`.
2. **Forcing is intersection of branch pasts:**
   \[
   u \sqsubseteq_C v \iff u \in \bigcap_{X\in\mathcal X_C(v)} X .
   \]
3. **Possible direct branch precursor is union of branch pasts:**
   \[
   u \text{ is a member of some realized minimal past iff } u \in \bigcup_{X\in\mathcal X_C(v)} X .
   \]
4. `κ_C(v) = 1`, say `\mathcal X_C(v) = \{X\}`, iff `D_0 = X ∪ {v}` is the unique least configuration in `C↓C` containing `v`; then `p_C(v) = X` and `u ⊑_C v ⇔ u ∈ X`.
5. If `κ_C(v) > 1`, the union can strictly contain the intersection; an event can be a possible branch precursor without being forced in `C`.

*Proof.* (1) Among configurations `D' ∈ C` with `D' ⊆ D` and `v ∈ D'`, choose `D'` minimal under inclusion. If `D'\{v}` properly contained some `X' ∈ \mathcal X_C(v)`, then `X' ∪ {v} ∈ C` would be a strictly smaller such configuration contained in `C`, contradiction. Hence `D'\{v} ∈ \mathcal X_C(v)` and `X ∪ {v} ⊆ D`.

(2) If `u` lies in every `X ∈ \mathcal X_C(v)`, every `D` containing `v` contains some `X ∪ {v} ⊆ D` and hence `u`; thus `u ⊑_C v`. Conversely, if `u ∉ X_0` for some `X_0 ∈ \mathcal X_C(v)`, then `X_0 ∪ {v}` is itself a configuration in `C↓C` containing `v` but not `u`, so `u` is not forced.

(3) Immediate from the definition of `\mathcal X_C(v)` (each `X∪{v}` is realized).

(4) If `\mathcal X_C(v)=\{X\}`, part (1) puts `X ∪ {v} ⊆ D` for every `D ∈ C↓C` containing `v`, and `X∪{v}` itself is a configuration; hence it is the unique least one and equals `p_C(v)∪{v}`. Conversely a unique least `D_0` has `D_0\{v}` as the unique minimal past. (5) Take two incomparable minimal pasts `X_1, X_2`: `u ∈ X_1\X_2` lies in the union but not the intersection. `∎`

**Immediate corollaries.**
- In a **prime event structure**, `κ_C(v)=1` for every `C` containing `v` and `\mathcal X_C(v)` is the immediate causal past; `⊑_C` recovers `≤` on `C` (Prop. 3).
- In a **stable event structure**, `κ_C(v)=1` within each configuration `C` (unique local least past `[v]_C`), but `[v]_C` may differ across configurations; the complete-prime multiplicity `β(v)>1` (Wave-2 T3 Counterexample 6) means there is no single global past and no global causal partial order on the original events.
- In a **non-stable/disjunctive** structure, `κ_C(v)` can exceed `1` even in one configuration; then forcing is strictly weaker than branch precursorhood.
- In a **hereditary** family, `{v} ∈ C↓C` for every `v ∈ C`, hence `\mathcal X_C(v)=\{\emptyset\}`, `κ_C(v)=1`, `p_C(v)=∅`: Theorem 1 reproduces the hereditary collapse (Prop. 2) as a special case.

**Scope of Theorem 1.** It is finite and purely passive: it says nothing about whether a member of `⋃\mathcal X_C(v)` actually *produces* `v` under an intervention, nor whether an optional input not needed for occurrence can influence `v`'s value when it happens to be present (see §3–§4). Those require declared production scopes and an intervention algebra.

---

## 3. Forcing is not production and not cause

Three relations must be kept distinct:

1. **Forcing** (`⊑`, `⊑_C`): a passive necessitation relation read from `C`; transitive, acyclic on coincidence classes, and equivalent to intersection of realized minimal pasts (Theorem 1). A forced event may be a mere background presupposition or an inert enabling condition.
2. **Production support / branch ancestor** (`▷_C`): a declared or realized local enabling relation; "`u` is among the inputs that can support `v` in this branch." It is union-like across disjunctive alternatives, and not equivalent to forcing when alternatives coexist.
3. **Effective influence** (`⇝`): a comparison of feasible outcomes after interventions; context-relative, intervention-algebra-relative, and not transitive in general (§4–§5).

### 3.1 Exact finite witnesses separating the layers

**W1 — Stable disjunctive causes: no global order, branch-local forcing.** `[I/P-inherited]` Let `E = {0,1,2}`, `C = {∅,{0},{1},{0,1},{0,2},{1,2}}`, with enablings `{0} ⊢ 2` and `{1} ⊢ 2` (Winskel 1987 Example 1.2.2/1.2.7, LNCS pp. 331–333, as recorded in Wave-2 T3). Then:
- global forcing on occurring events is discrete (`0 ⋢ 2`, `1 ⋢ 2`), since `{1,2}` omits `0` and `{0,2}` omits `1`;
- locally, `0 ⊏_{0,2} 2` and `1 ⊏_{1,2} 2` (Theorem 1 gives `κ_{0,2}(2)=κ_{1,2}(2)=1`);
- `β(2)=2` complete primes in the configuration domain: one event has two causally distinct pasts;
- there is no partial order on `{0,1,2}` whose restriction to both branches is the branch-local order: `{2}` would have to be a configuration if neither `0<2` nor `1<2` held. This is the exact stable disjunctive boundary.

**W2 — Coexisting disjunctive causes: influence without configuration-local forcing.** `[H]` Take `E={a,b,c}`, `C = P(E) \setminus \{\{c\}\}` (rooted, not hereditary), with mechanisms: `a` and `b` are initially enabled; `c` is supported by `a` alone, by `b` alone, or by both with output `a ∨ b`. Then:
- in `C_full = {a,b,c}`, the subconfigurations containing `c` are `{a,c}`, `{b,c}`, `{a,b,c}`; hence `\mathcal X_{C_full}(c)=\{\{a\},\{b\}\}`, `κ=2`;
- by Theorem 1, `p_{C_full}(c)=\{a\}\cap\{b\}=\emptyset`: neither `a` nor `b` is configuration-locally forced by `c`;
- yet in the value fabric, if `b=0`, the mechanism intervention `do(a:=0)` forces `c=0` while `do(a:=1)` forces `c=1` (both with `C_full` and fixed `b=0`). Thus `a` effectively influences `c` inside `C_full` with **no** configuration-local forcing `a ⊑_{C_full} c`.

This is the sharpest finite counterexample to any naive generalization "effective influence ⇒ configuration-local forcing." The correct upper bound is the **union** of realized/declared production supports, not the intersection (Theorem 2 below). It also witnesses instability: `{a,c} ∩ {b,c} = {c} ∉ C` while `{a,c},{b,c} ⊆ C`; the configuration domain is not prime-algebraic (Winskel Theorem 1.3.3; Wave-2 T3 Counterexample 7).

**W3 — Background precondition: forcing without production/cause.** `[H]` Let `E={p,a}`, `C={∅,{p},{p,a}}` (rooted, non-hereditary), with a production presentation in which `a` has unique scope `{p}` but its local relation `R_a` is *constant* in the value of `p` (e.g. `a` outputs a fixed value when `p` is present). Then:
- `\mathcal X_C(a)=\{\{p\}\}`, `κ=1`, so `p ⊏_C a` and `p` is forced in every history containing `a`;
- nevertheless any value intervention `do(p:=0)` vs `do(p:=1)` leaves `a`'s value unchanged, because `R_a` does not depend on `p`. Forcing tracks an enabling *presupposition*; it does not certify value causation;
- an occurrence intervention that disables `p` would remove `a`, so even here "influence" must specify whether it is occurrence-enabling or value-changing (DEF-6 below). Forcing corresponds to occurrence necessity, not to effective value dependence.

The same phenomenon is the T6 fictitious-port/canalization distinction (Rule 204, Rule 110 at `(0,1,0)`, Life dead-cell contexts) lifted from local rules to event structures: scope membership is neither forcing nor effective influence.

**W4 — Coincidence: forcing collapses tokens.** `[I]` `E={a,b,c}`, `C={∅,{a,b},{a,b,c}}` (J1 Prop. 3.6). Then `a ≡ b` globally and locally; the forcing quotient identifies `a` and `b`, and no temporal order on the raw tokens can extend forcing antisymmetrically. A production/intervention presentation may still distinguish their mechanisms; forcing alone cannot. Every forcing theorem below therefore holds on the coincidence quotient or assumes coincidence-freeness (as prime event structures do).

**W5 — Higher-order conflict: pairwise forcing/conflict cannot recover the fabric.** `[I/P-inherited]` `C=P({d,e,f})\setminus\{\{d,e,f\}\}` (van Glabbeek–Plotkin Example 1, arXiv p. 3; L8 correction). It is rooted hereditary, all pairs are compatible, there is no binary conflict, and forcing is discrete; yet the triple is inadmissible. This is an `S_2`-closure failure (vGP Def. 5.2, Cor. 16; Rensink's non-hereditary example 19 at p. 36 fails `S_2` whereas this ternary conflict is hereditary). It separates "configuration compatibility" from both forcing and binary event-structure representability, but is not itself a failure of Theorem 1, which is stated per realized `C`.

Summary:
\[
\boxed{\text{forcing in }C = \bigcap \text{realized minimal pasts},\qquad
\text{production candidates in }C = \bigcup \text{declared/realized supports}}
\]
with equality only under uniqueness (`κ=1` and tight scopes). Forcing is transitive and read from `C`; production and influence are not determined by `C` (§5, Prop. 4).

---

## 4. Local production fabrics and an explicit intervention algebra

### 4.1 Local production fabrics

**[DEF-4 Local production fabric.]** A *local production fabric* is
\[
\mathfrak F=(E,(\Omega_e)_{e\in E},(\mathcal S(e))_{e\in E},(R_{e,X})_{e\in E,\,X\in\mathcal S(e)}),
\]
where `E` is a set of event tokens, each `\Omega_e` is a finite local state space, each `\mathcal S(e)` is a finite family of finite *mechanism scopes* `X ⊆ E\setminus\{e\}`, and `R_{e,X} ⊆ \Omega_e × ∏_{x∈X}\Omega_x` is the local relation/rule at `e` with scope `X`. A *supported history* is `(C, a, σ)` where `C ⊆ E` is finite, `a: C → ⋃_e \Omega_e` with `a(e)∈\Omega_e`, and `σ` chooses for each `e ∈ C` a scope `σ(e) ∈ \mathcal S(e)` with `σ(e) ⊆ C` and `(a(e), a|_{\sigma(e)}) ∈ R_{e,\sigma(e)}`. Projection to `C` gives the *configuration support* `C_\mathfrak F`. A history is *grounded* if the selected scopes admit a rank `r:C→N` with `r(x)<r(e)` for every `x∈σ(e)`; a fabric is *grounded* if every supported history is.

The local semantics is deliberate: there are no global side constraints; admissibility is conjunction of per-event factors. A disjunctive event is modelled by several scopes in `\mathcal S(e)` (e.g. `{0}` and `{1}` for `2`, optionally `{0,1}` for a joint factor). A hereditary support family requires empty-scope/default factors for every occurring event and closure under arbitrary removal; a non-hereditary family arises when an event has no default factor (e.g. `c` supported only by `{a}` or `{b}`).

**[DEF-5 Declared production ancestry at `C`.]** For `C ∈ C_\mathfrak F`, put `\mathcal S_C(e):=\{X∈\mathcal S(e): X⊆C\}` and define `\mathrm{Anc}_C(v)` as the least subset of `C` such that
\[
v\in \mathrm{Anc}_C(v),\qquad
e\in \mathrm{Anc}_C(v)\ \Rightarrow\ \bigcup_{X\in\mathcal S_C(e)} X \subseteq \mathrm{Anc}_C(v).
\]
This is the transitive closure, within `C`, of all declared scopes available in `C`. It over-approximates actual influence (it includes alternatives and inert ports) but is the correct general upper bound. For a specific grounded history `h` with selected scopes `σ`, the *actual lineage* `\mathrm{Anc}_h(v)` is the same closure using only `\sigma(e)`; then `\mathrm{Anc}_h(v) ⊆ \mathrm{Anc}_C(v)`.

### 4.2 Intervention algebra

Interventions are not determined by passive `C` (Prop. 4). We therefore make them explicit operations on a local production fabric.

**[DEF-6 Intervention algebra.]** An *intervention algebra* on `\mathfrak F` is a partial algebra `\mathcal I=(\mathcal P, \circ, \mathbf 1, \partial)` where `\mathcal P` is a set of *programs* (finite words over generators), `\circ` is partial sequential composition, `\mathbf 1` is the empty program, and `\partial:\mathcal P→P_{\mathrm{fin}}(E)` is a finite support. Generators:
- **Mechanism replacement** `do(e←a)`, `e∈E`, `a∈\Omega_e`: replace the local factor(s) at `e` by the constant relation `{(a,u): u∈∏\Omega_x}` (equivalently cut all incoming ports at `e`); every other event's factor is unchanged.
- **Clamping** `clamp(e=a)`: leave all factors unchanged and restrict histories to those with `a(e)=a`.
- **Probe** `probe(S,r)`: adjoin a fresh event `p∉E` with a finite interface `S⊆E` and deterministic readout `r` recording the restriction of the history to `S`; no existing event or factor is removed.
- **Programs** are generated by finite sequential composition and fallback/overriding; programs are *well-formed* only when every targeted event exists and every value lies in its alphabet. The semantics is `(D,a,σ) ⊨ I` by sequential application of the corresponding operations.

The intended algebra obeys the following identities (partial where meaning is undefined). They are the explicit axioms under which Theorem 2 is proved:
- **(A1 Semantics/associativity)** `\mathbf 1 \circ I = I`, `I \circ \mathbf 1 = I`, and `(I\circ J)\circ K = I\circ(J\circ K)` whenever defined.
- **(A2 Locality)** If `e∉\partial(I)`, then `I` leaves every factor `R_{e,X}` unchanged; only selection/restriction of histories may occur. Specifically `do(e←a)` changes no factor `R_{e',X}` for `e'≠e`.
- **(A3 Mechanism idempotence/override)** `do(e←a)\circ do(e←a) = do(e←a)`, and for `e≠f`, `do(e←a)\circ do(f←b) = do(f←b)\circ do(e←a)` as factor replacements.
- **(A4 Clamping logic)** `clamp(e=a)\circ clamp(e=a)=clamp(e=a)`; `clamp(e=a)\circ clamp(e=b)` is empty for `a≠b`; clamps at distinct events commute.
- **(A5 Absorption)** On nonempty histories, `do(e←a)\circ clamp(e=a) = do(e←a)`; clamping after a mechanism replacement at the same event selects the already-constant value.
- **(A6 Probe conservativity)** `probe(S,r)` preserves all old events and factors; reads commute with interventions outside `S`; probes do not create ancestry edges among old events except through the declared interface readout.
- **(A7 Finite support)** `\partial` is finite, `\partial(I\circ J)⊆\partial(I)∪\partial(J)`, and a probe's support includes its interface and fresh event.

This is an operational/program algebra, not a Boolean algebra of event sets: `do` changes a local rule, `clamp` filters histories, and `probe` adds a control/readout event. Their inequivalence is part of the result, not an ambiguity.

**[DEF-7 Response sets and effective influence at a configuration.]** Fix a finite base `C∈C_\mathfrak F`, a readout event `v∈C`, and a contingency set `W⊆C\setminus\{v\}`. For a well-formed program `I` and a feasible assignment `w` on `W`, define
\[
\mathrm{Occ}(v\mid C,I,w):=\{D\subseteq C : \exists a,σ\ (D,a,σ)\models I,\ v\in D,\ a|_W=w\},
\]
\[
\Omega(v\mid C,I,w):=\{a(v): \exists D\subseteq C,\, a,σ\ (D,a,σ)\models I,\ v\in D,\ a|_W=w\},
\]
where `C` fixes the local context (`D⊆C`) and `I` is evaluated by DEF-6. Say `u` **effectively influences** `v` at context `C` under contingencies `W` if there exist `a≠a'∈\Omega_u` and a feasible `w` such that the occurrence sets or value sets differ:
\[
(\mathrm{Occ}(v\mid C,do(u←a)\circ\mathrm{clamp}(W=w)),\ \Omega(v\mid C,\dots))
\neq
(\mathrm{Occ}(v\mid C,do(u←a')\circ\mathrm{clamp}(W=w)),\ \Omega(v\mid C,\dots)).
\]
Write `u \rightsquigarrow_W^C v`. If `W=∅`, write `u \rightsquigarrow^C v`. This generalizes Wave-2 T6 DEF-7 from finite acyclic DAGs to any finite local production fabric and any well-formed program of the algebra. One may restrict to `\mathrm{Occ}` (occurrence influence) or `\Omega` (value influence); both are bounded by the theorem below. A single realized history shows values, not influence; comparison across interventions is required.

**Scope note.** The definition is relative to the declared scopes/factors and to `\mathcal I`. It is isomorphism-invariant (bijections preserving event identities, alphabets, scopes, relations and transported programs preserve all response sets), by the same argument as T6 PROP-1. It does not assume a global clock, coordinates or a total order.

---

## 5. Exact implication theorems and non-identifiability

**[THEOREM 2 Configuration-local influence ⇒ production ancestry.]** `[H]` Let `\mathfrak F` be a local production fabric, `\mathcal I` an intervention algebra satisfying (A1)–(A7), and `C∈C_\mathfrak F` finite. Suppose `u \rightsquigarrow_W^C v` for some `W⊆C\setminus\{v\}` (a value or occurrence change; probes and arbitrary well-formed programs allowed). Then
\[
u \in \mathrm{Anc}_C(v).
\]
More strongly: for any well-formed program `I` whose support is disjoint from `\mathrm{Anc}_C(v)` (and which does not add a fresh event whose declared interface enters `\mathrm{Anc}_C(v)`), the response sets `\mathrm{Occ}(v\mid C,I,w)` and `\Omega(v\mid C,I,w)` are independent of `I`'s action outside `\mathrm{Anc}_C(v)`.

*Proof.* Let `A:=\mathrm{Anc}_C(v)`. By DEF-5, for every `e∈A` and every `X∈\mathcal S_C(e)` one has `X⊆A`; in particular no factor at an event of `A` has an input in `C\setminus A`. Assume `I` is supported in `C\setminus A` (or outside `C`) and preserves all factors at events in `A` (A2; probes outside the interface of `A` by A6). Let `(D,a,σ)` be any supported history under `I` with `D⊆C` and `v∈D`. Consider the selected scopes `σ(e)` for `e∈A∩D`. Because `D⊆C`, each `σ(e)∈\mathcal S_C(e)` and hence `σ(e)⊆A`; all its elements lie in `D∩A`. The selected subhistory `(D∩A, a|_{D∩A}, σ|_{D∩A})` is therefore supported (all factors for events in `D∩A` only read `D∩A`), and its factors are unchanged by `I`. Conversely any supported history `(D',a',σ')` of the restricted fabric on `A` with `v∈D'` extends (by adding any supported history on the remaining events, or simply as a subconfiguration readout) to a response witness with the same `a'(v)`. More directly, `v`'s feasible values in any subconfiguration `D⊆C` are computed by induction on a grounded rank in `A`: if `σ(v)=∅`, `a(v)` is determined solely by `R_{v,∅}`, untouched; if `σ(v)=X≠∅`, every `x∈X` has lower rank and, by induction, its feasible values are unchanged by `I`; `R_{v,X}` is unchanged because `v∉\partial(I)` as `v∈A` and `\partial(I)∩A=∅`. Hence `\mathrm{Occ}` and `\Omega` at `v` are unchanged. Taking `I=do(u←a)` versus `do(u←a')` with `u∉A`, both leave all factors on `A` unchanged; no response difference is possible. Contrapositive gives `u∈A`. The grounded rank is used only for the inductive evaluation; the autonomy of `A` already suffices for the restricted subhistory argument if one defines semantics by supported histories. `∎`

**Remarks on the hypotheses (load-bearing).**
- *Locality (A2) and per-event factors (DEF-4):* if a global constraint couples events outside `\mathrm{Anc}_C(v)` to `v`, or a probe adds a global readout that constrains `A`, the proof fails and influence can occur without local ancestry.
- *Groundedness / finite pasts:* needed for the induction; cyclic/self-supporting scopes (§6.4) can make `\mathrm{Anc}_C(v)` a cyclic component and render the bound vacuous or require fixed-point semantics.
- *`C` finite:* `\mathcal S_C(e)` and minimal pasts are finite; infinite histories require compactness/local-finiteness assumptions (§6.4).
- *Intervention target distinct from `v`:* trivially `v∈\mathrm{Anc}_C(v)`; the statement is nontrivial when `u∉\{v\}`.

**[COROLLARY 2a Conjunctive/tight case: influence ⇒ configuration-local forcing.]** `[H]` Assume the hypotheses of Theorem 2 and, in addition, that for every `e∈\mathrm{Anc}_C(v)`:
1. every declared scope `X∈\mathcal S_C(e)` is a realized minimal past of `e` in `C` (tight presentation), and
2. `\mathcal S_C(e)=\{X_e\}` has exactly one element (local conjunctivity / stable or prime branch), and selected scopes are grounded.

Then
\[
\mathrm{Anc}_C(v)\setminus\{v\}
= p_C(v)
= \{u\in C : u\sqsubset_C v\},
\]
so `u \rightsquigarrow_W^C v` implies `u ⊏_C v`.

*Proof.* By (1)–(2), `\mathcal X_C(e)=\{X_e\}` for every `e∈A`. By induction on grounded rank, `A\setminus{v}` is exactly the set of events that occur in every `D∈C` with `D⊆C, v∈D`: every such `D` contains `X_v∪{v}`, hence contains `X_e∪{e}` for each `e` already forced, and conversely for `u∉A`, `A` itself is a supported subconfiguration of `C` containing `v` but not `u`. By Theorem 1(4), that set is `p_C(v)`. Theorem 2 then gives the claim. `∎`

**Specializations.**
- **Prime event structure:** `\sqsubset_C` is the restriction of the global causal order `≤` (Prop. 3); hence effective influence implies global causal ancestry in every configuration where `v` occurs. This is the exact event-structure analogue of T6 Theorem 1(1).
- **Stable event structure with `β(v)>1`:** each configuration `C` has a unique local past `[v]_C`, so influence in `C` implies branch-local forcing `\sqsubset_C`; but `p_C(v)` differs across branches, global `⊑` is only the intersection, and there is no single global causal order on the original events (W1). Local forcing is the right notion; global partial order is not.
- **General/unstable disjunctive fabric:** Corollary 2a fails by W2; only Theorem 2's union ancestry bound survives. In `C={a,b,c}` with `c=a∨b`, `a` influences `c` in `C` while `a` is not in `p_C(c)`.
- **Hereditary possibility complex with tight scopes:** `\mathcal X_C(e)=\{\emptyset\}`, `\mathrm{Anc}_C(v)=\{v\}`; Theorem 2 says no distinct event can influence another under tight scopes. If an actual fabric on a hereditary carrier has optional declared scopes (e.g. `v` reads `u` only when `u` is present), then `\mathrm{Anc}_C(v)` includes those optional scopes and can be nontrivial while all forcing is empty (Prop. 2). Thus forcing is not the ancestry bound on hereditary carriers; declared production is.
- **Declared scope not equal to realized minimal past:** even in a non-hereditary family, a mechanism may have an optional port `u` not required for occurrence. Then `u∉\bigcup\mathcal X_C(v)` but `u∈\mathrm{Anc}_C(v)` by DEF-5, and influence is possible without forcing. Theorem 2 uses declared scopes precisely to cover this; conversely declared scopes can be padded/fictitious, so `\mathrm{Anc}` is an upper bound, not an equivalence.

**[THEOREM 3 Non-transitivity and context-dependence survive the generalization.]** `[H]/[I]`
1. *Non-transitivity.* There is a finite grounded acyclic local production fabric with events `u,v,w` such that `u \rightsquigarrow^{\{u,v,w\}} v`, `v \rightsquigarrow^{\{u,v,w\}} w`, and `u` does **not** effectively influence `w` at the context. Witness: one-dimensional Rule 90 at two steps (`t=0` at `x=0`, `t=1` at `x=1`, `t=2` at `x=0`), with `x_i^{t+1}=x_{i-1}^t⊕x_{i+1}^t` over `𝔽_2`. A mechanism intervention at `(0,0)` changes `(1,1)` and `(-1,1)` together; `x_0^2=x_{-1}^1⊕x_1^1` is unchanged because both terms flip and cancel mod 2. A mechanism intervention directly at `(1,1)` (with `(-1,1)` and `(0,0)` fixed appropriately) changes `x_0^2`. Exact coefficients are `[\Phi(S)^t]_i` with `\Phi=S^{-1}+S` (T6 Theorem 3; `(S^{-1}+S)^2=S^{-2}+S^2` has zero coefficient at `i=0`). The event tokens and down-set configurations of the finite spacetime DAG form a grounded acyclic local production fabric, and `u∈\mathrm{Anc}(w)` while cancellation blocks effective influence. Thus influence is neither transitive nor equal to ancestry.
2. *Context dependence.* Take the three-input Boolean rule `f(p,q,r)=0` if `p=0`, and `f(p,q,r)=q` if `p=1`, in an acyclic local fabric with events `p,q,r` as inputs and `e` as output. Then `q \rightsquigarrow_{\{p=1,r\}} e` but `q` does not influence `e` when `p=0` is clamped. Canalization restricts effective influence to a contingency region; syntactic scope and production ancestry are context-independent upper bounds (T6 Theorem 2 and Life table). Local forcing `p ⊑ e` in an event structure is likewise branch-dependent when alternatives coexist (W1/W2).

*Proof.* (1) Direct evaluation over `𝔽_2`: `∂x_0^2/∂x_0^0 = [S^0](S^{-1}+S)^2 = 0` while `∂x_1^1/∂x_0^0=1` and `∂x_0^2/∂x_1^1=1` in the appropriate contingency. (2) The two clamped contexts differ in whether the canalizing input `p` takes `0` or `1`; in the `p=0` slice `f` is constant in `q`. `∎`

**[PROP-4 Passive configuration structure and full histories do not determine production or influence.]** `[H]` There exist two local production fabrics `\mathfrak F_B` (broadcast) and `\mathfrak F_C` (chain-with-fallback) on the same event set `E={U,x_1,x_2}` and same alphabets `\Omega=\{0,1\}` having:
1. the same supported configuration family `C_0=\{∅\}\cup\{C⊆E: U∈C\}` (all subsets containing `U`, plus `∅`);
2. the same set of supported value histories on every configuration: every occurring event takes the same value as `U` (all-equal on each `C`);
3. different intervention responses: after `do(x_1←1)` with `U=0` clamped (and context `E`), `\mathfrak F_B` forces `x_2=0` via `x_2=U`, while `\mathfrak F_C` has feasible `x_2∈\{0,1\}` via its fallback factor `x_2=U` or its chain factor `x_2=x_1=1`;
4. consequently different effective influence: `x_1` effectively influences `x_2` in `\mathfrak F_C` at `E` but not in `\mathfrak F_B`.

*Construction.* `U` has empty scope and free relation `{0,1}` in both fabrics. In `\mathfrak F_B`, each `x_i` has the single scope `{U}` with relation `x_i=U`. In `\mathfrak F_C`, each `x_i` has two scopes: `{U}` with relation `x_i=U` (fallback) and, for `i=2`, `{x_1}` with relation `x_2=x_1` (and for `i=1`, `{U}` only). Supported configurations are exactly `C_0` in both. For any supported configuration, the fallback factors already force all occurring `x_i` to equal `U`; the chain factor is satisfied consistently with that, so no new value histories are added. Under `do(x_1←1)` and `U=0`, broadcast retains `x_2=U=0`; chain-with-fallback may choose `{x_1}` for `x_2` and obtain `x_2=1`, or fallback and obtain `x_2=0`. `∎`

**Consequences.**
- The passive configuration family `C`, and even the full passive value-history support on every configuration, are strictly weaker than the production/mechanism factorization. This is the config-structure version of T6 PROP-3 (XOR-cycle broadcast vs chain); here the *same* supported configuration family and same value histories are retained by using fallback scopes.
- Clamping alone cannot substitute for mechanism intervention: `clamp(x_1=1)` filters to all-equal `1` histories (forcing `x_2=1`,`U=1`), whereas `do(x_1←1)` in `\mathfrak F_B` leaves `U` and `x_2` at their prior values. `do`, `clamp` and `probe` are genuinely different operations in the algebra (A4–A6); an "influence" claim must name which one is used.
- Therefore no theorem of the form "effective influence is recoverable from `C` alone" is possible; the declared factorization `\mathcal S,R` and algebra `\mathcal I` are part of the data. This is a result, not a defect.

---

## 6. Where indefinite-order and contextual fabrics fail

The theorem and its corollaries are classical-definite: they quantify over a nonempty family of supported finite histories inside a single base `C`, with local factors and an intervention algebra. The following classes fall outside, for different reasons; they must not be silently included.

### 6.1 Contextual/sheaf fabrics with no global section

Take the **parity triangle** (Wave-2 T3 §4; `[H]` elementary): observables `A,B,C∈{0,1}` with three contexts `AB`, `BC`, `AC` and supports `S_AB={(0,0),(1,1)}`, `S_BC={(0,1),(1,0)}`, `S_AC={(0,0),(1,1)}`. Every context is nonempty and adjacent contexts agree on overlaps (each variable takes both values), yet a global assignment would require `a=b`, `b≠c`, `a=c`, hence `0=1`; no global section exists. In sheaf terms this is failure of a global section for the assignment presheaf (Abramsky–Brandenburger 2011 Theorem 8.1; `[P-inherited]`), and a nonzero Čech `H¹` class is a sound obstruction (Abramsky–Mansfield–Barbosa 2012 Prop. 4.1; `[P-inherited]`), though not complete — Hardy's model has vanishing class despite no global extension (`[P-inherited]` AMB §5, §8; Abramsky et al. 2015 hierarchy).
- There is **no single `C` (or global history)** containing all observables. Configuration-local forcing can be computed separately on each context cover, but the resulting relations need not glue to a global forcing order and cannot serve as `p_C(v)` for a global `v`.
- Response sets `\mathrm{Occ}(v\mid C,I,w)` and `\Omega(v\mid C,I,w)` are empty for every global `C∈C` and every intervention if `C` has no global section; comparisons `(∅=∅)` are vacuous or undefined. Influence must be defined cover-relatively (local sections after local interventions), and the implication theorem must be stated per context with no global ancestry claim.
- This is not a counterexample to Theorem 2 inside its domain; it is a failure of the domain's existence hypothesis (a global derived history). A fabric may also have well-behaved local outcome-event configurations (allowed pairs per context) while the obstruction lives at the restriction/gluing layer. The separation between configuration closure (`S_2`/`T_•`) and global-section existence is exact (Wave-2 T3 §4).

### 6.2 Indefinite causal order and process matrices

A bipartite quantum process matrix `W_{A_1A_2B_1B_2}` satisfies `W≥0` and normalization over local CPTP maps; *causally separable* processes are convex combinations `q W^{B≼A}+(1-q)W^{A≼B}` (Oreshkov–Costa–Brukner 2012, eqs. (4)–(6), p. 4; `[P-inherited]` via J1/T3). The decomposition need not be unique; causally nonseparable processes violate a causal inequality (eqs. (7)–(8), p. 5), while all classical pointer-diagonal processes are causally separable (Appendix F). In `[I]` Wave-2 T4, this is recorded as a distinct axis: indefinite causal order is not the same as contextuality or higher-order conflict.
- A process matrix is a multilinear operator/functional, not a family of subsets of a fixed event set. There is no event-occurrence token `e` with an enabling scope and no `C` such that local interventions are factor replacements at events of `C`. Theorem 2 has no direct statement.
- In a causally nonseparable process there is **no definite partial order** (not even a global branching configuration family) on the laboratories; effective "influence" between local operations is constrained by the process, and causal inequalities can be violated. The classical pointer-diagonal causal-separable sector is the only sector where a configuration/event-structure representation is available, and there the theorem applies only after passing to that representation.
- Combining contextuality, indefinite order and nonlocal constraints shows three independent axes: (i) no global **valuation** (contextuality), (ii) no global **causal order** (indefinite order), (iii) no **local factor presentation** (operator/process). None is captured by the intersection/union formulas of Theorems 1–2, and none should be reported as a refutation or confirmation of them without a declared embedding.

### 6.3 Cycles, self-support and non-well-founded ancestry

DEF-4 allows a supported history `C={a,b}` with scopes `σ(a)={b}`, `σ(b)={a}` and compatible constant relations; the configuration is admissible though ungrounded. Then `\mathrm{Anc}_C(a)=\mathrm{Anc}_C(b)={a,b}` and `a≡_C b`: the forcing quotient collapses them, and the grounded rank required for the induction in Theorem 2 does not exist. In a finite cyclic component every event is an ancestor of every other, so the ancestry bound is vacuous. One must either (i) restrict to grounded/acyclic productions, (ii) pass to the coincidence quotient and fixed-point semantics, or (iii) model the cycle as a genuinely nonrecursive structural equation system (Halpern–Pearl Appendix A.4 extends actual causation nonrecursively; `[P-inherited]`, but the present theorem does not rely on it). The finite-acyclic hypothesis of Wave-2 T6 Theorem 1 is therefore not cosmetic: it is exactly what makes the induction and non-vacuous ancestry possible.

### 6.4 Infinite/locally finite fabrics and finite-witness failures

For infinite `C`, `\mathcal X_C(v)` may have no minimal elements and the definitions `min`, `∩`, `∪` require compactness/finite-past assumptions. Even with finite configurations, local-to-global compactness can fail: van Glabbeek–Plotkin Example 20 (`E=N∪{e}`, enablings `{n}⊢{n+1}` and `{e}⊢{n+1}`; `[P-inherited]` vGP Example 20 p. 37) has every event reachable and every finite subset satisfiable in the intended sense, but `N` is not a configuration, so bounded-intersection closure fails and there is no finite witness (Wave-2 T3 Boundary 4). Halpern–Pearl Example A.4 shows minimal-cause conjunction can fail with infinitely many variables and motivates AC3′ (`[P-inherited]` pp. 36–37). The finite formulas and the `u∈\mathrm{Anc}_C(v)` theorem are not automatically valid for such infinite fabrics; localized finite support of interventions (A7) must be paired with an explicit compactness/finite-cause axiom.

### 6.5 Latent/omitted events and nonlocal intervention semantics

- **Hidden common causes / omitted events.** Effective influence between observed events can be mediated by events outside an observed subfabric; summing over latent events removes the local ancestry inside the observed set (Eberhardt 2013 PM1/PM2/PM3, pp. 9–13; T6 §4.3). In the present language, deleting latent events from `E` while retaining response sets can make `u` influence `v` with no path in the restricted `Anc_C(v)`; the theorem holds only in the enriched fabric that includes the mediators. Observed-variable experiments alone may even fail to identify the structure.
- **Nonlocal constraints or global interventions.** If admissibility includes a global constraint not assigned to a local factor of some event (e.g. a parity constraint on all events in `C`), or if an intervention is allowed to modify a global constraint or add a probe whose readout couples `v` to events outside `\mathrm{Anc}_C(v)`, then (A2)/(DEF-4) fail and Theorem 2's conclusion can fail. One must then include the constraint as a factor event with all its variables in its scope (e.g. the 3-ary even-parity event of T6 §3.3), or restrict to local interventions.

---

## 7. Ledger: what survives on which carrier

| Carrier / hypotheses | Passive global forcing | Config-local forcing | Influence ⇒ ? | Status |
|---|---|---|---|---|
| Finite acyclic DAG, deterministic local rules, finite scopes (T6) | transitive ancestry = reachability | reductions to `C↓C` agree | effective influence ⇒ syntactic ancestry; not converse | `[I]` T6 Thm 1 |
| Rooted hereditary configuration structure, every event occurring | trivial (Prop. 2) | trivial (`κ=1, X=∅`) | no nontrivial statement from passive `C`; must use declared scopes | `[H]` Prop. 2 |
| Rooted non-hereditary configuration structure, finite `C` | preorder; intersection of global minimal pasts | `u ⊑_C v ⇔ u ∈ ⋂ X∈\mathcal X_C(v) X` | needs declared production scopes; influence ⊆ `Anc_C` | `[H]` Thm 1, Thm 2 |
| Prime event structure | equals causal `≤` (Prop. 3) | restriction of `≤` | under tight grounded scopes: influence ⇒ `u <_C v` = causal ancestry | `[I/H]` Prop. 3, Cor. 2a |
| Stable event structure, disjunctive (`β>1`) | intersection of branch pasts, may be strict | unique local past `[v]_C` per branch | branch-local forcing in `C`; no global order | `[H]` W1, Cor. 2a |
| Unstable/general disjunctive, `κ_C(v)>1` | weaker than union | intersection may be empty | influence ⇒ union production ancestry, **not** local forcing | `[H]` W2, Thm 2 |
| Local production fabric with optional/inert ports or background preconditions | forcing includes presuppositions | exact for occurrence only | influence ⇒ declared-scope ancestry; forcing ≠ value cause | `[H]` W3, Thm 2 |
| Coincidence `a≡b` | quotient partial order | quotient | raw-token forcing cannot distinguish; intervention may | `[I]` W4 |
| Higher-order conflict `κ` / `S_2` failure | may be discrete | realized pasts still exact per `C` | no binary event-structure recovery of family | `[I]` W5 |
| Contextual/sheaf, no global section | not defined / cover-relative | per-context only | no global `C`; response sets empty; must use local sections | `[P-inherited/H]` §6.1 |
| Indefinite-order process matrix | no definite order | none | no event ancestry; classical separable sector only | `[P-inherited/H]` §6.2 |
| Cyclic/self-supporting / infinite non-compact | preorder on quotient | may be vacuous | grounded induction fails; finite theorem not extended | `[O]` §6.3–6.4 |

**Open problems.**
1. Complete equational/representation theory for intervention algebras (A1–A7 are sufficient for Theorem 2 but not claimed necessary/complete); characterize which monotone/closure operators on `C` arise as mechanism replacement versus clamping.
2. Stochastic and quantum local production fabrics: replace feasibility sets by post-intervention distributions/channels; does a distributional influence⇒ancestry theorem hold under local interventions, and what is the analogue of `Anc_C` for process matrices?
3. Infinite locally finite fabrics: compactness/finite-past conditions under which minimal realizations exist and `Anc` is finite; relation to AC3′ and vGP Example 20.
4. Canonical factorization: when does a passive `C` admit a maximal/minimal set of production presentations, and which influence signatures are common to all? Prop. 4 shows not all.
5. Generativity: no connection to Wave-2 T1's `CG`/`UA` is claimed here; the present theorem is static/one-shot. Whether branch-local forcing plus production repair yields a non-vacuous generativity predicate is a separate target.

---

## 8. Evidence, prior art, and novelty qualification

**Primary-source locators inherited from prior lanes (not independently re-fetched here).**
- **van Glabbeek, R. J. and Plotkin, G. D. (2009).** "Configuration structures, event structures and Petri nets." *Theoretical Computer Science* **410**(41), 4111–4159; DOI `10.1016/j.tcs.2009.06.014`; arXiv:0912.4023. Configuration structures Def. 1.1; pure event structures Def. 1.3, Thm 2; direct causality Def. 4.1; closure properties Def. 5.2; coincidence-free Def. 5.4/Prop. 5.3; Cor. 14–17; Example 1 p. 3 (ternary conflict); Example 6 p. 7; Example 19 p. 36 (Rensink); Example 20 p. 37. Locators as recorded in Wave-2 T3 and L8; L8 corrects the misattribution of ternary conflict to Example 19.
- **Winskel, G. (1987).** "Event structures." LNCS **255**, Springer, 325–392. Def. 1.2.1 p. 331; Example 1.2.2 pp. 331–332; Prop. 1.2.6 p. 332; Example 1.2.7 p. 333; Thm 1.3.3 p. 334. Locators as recorded in Wave-2 T3.
- **Pearl, J. (2003).** "Statistics and Causal Inference: A Review." *Test* **12**(2), 101–165, pp. 104–120; `do(x)` as equation replacement p. 116. Locator as recorded in Wave-2 T6.
- **Halpern, J. Y. and Pearl, J. (2005).** "Causes and Explanations: A Structural-Model Approach. Part I: Causes." *BJPS* **56**(4), 843–887; arXiv:cs/0011012v3; Def. 3.1, non-transitivity p. 1, infinite-variable Example A.4 pp. 36–37. Locator as recorded in Wave-2 T6.
- **Oreshkov, O., Costa, F. and Brukner, Č. (2012).** "Quantum correlations with no causal order." *Nature Communications* **3**, 1092. Process-matrix eqs. (4)–(6) p. 4; nonseparable eqs. (7)–(8) p. 5; classical separability Appendix F. Locator as recorded in Wave-1 J1 and Wave-2 T3.
- **Abramsky, S. and Brandenburger, A. (2011).** "The sheaf-theoretic structure of non-locality and contextuality." *New J. Phys.* **13**, 113036; Thm 8.1 (global section ↔ factorizable hidden-variable model). **Abramsky, Mansfield, Barbosa (2012).** *EPTCS* **95**, 1–14; Prop. 4.1, §5, §8. **Abramsky, Barbosa, Kishida, Lal, Mansfield (2015).** *CSL 2015*, LIPIcs **41**, 211–228; liar cycle p. 6, hierarchy Thm 21. Locators as recorded in Wave-2 T3.
- **Shmulevich, I. and Kauffman, S. A. (2004).** "Activities and Sensitivities in Boolean Network Models." *Phys. Rev. Lett.* **93**, 048701; Boolean derivative Eq. (1), activity Eqs. (2)–(4). Locator as recorded in Wave-2 T6.
- **Eberhardt, F. (2013).** "Experimental Indistinguishability of Causal Structures." *Philosophy of Science* **80**(5), 684–696; PM1/PM2 pp. 9–10, PM3 pp. 12–13, worst-case Appendix 1 p. 15. Locator as recorded in Wave-2 T6.

**Internal prior.** Wave-1 J1 (forcing order, heredity, coincidence, examples), Wave-1 CANDIDATE_FOUNDATIONS D1/D2/D7, Wave-2 T2 (ancestry/reachability, centralized collapse), T3 (configuration/event-structure closure, disjunctive examples, parity triangle), T6 (local fabric, DEF-1–DEF-8, Theorem 1, Boolean/additive-CA exactness), L8 (rooted vs hereditary, forcing-oracle, disjunctive witness), AUDIT_WAVE2 (corrections on hereditary/disjunctive Lean witness and L8 wording).

**Novelty qualification.** The configuration-structure/event-structure framework, forcing/direct-causality relation, stable/prime classes, disjunctive witnesses, `do`-intervention semantics, causal nonseparability, sheaf contextuality, and Boolean derivatives are established results; no novelty is claimed for them. The derived packaging offered here is: (i) the explicit hereditary-collapse proposition separating passive forcing from production on possibility complexes; (ii) Theorem 1's exact intersection/union formula and `κ_C` multiplicity for finite configuration-local forcing; (iii) the local production-ancestry theorem (Theorem 2) and its tight conjunctive corollary for event structures, with the union-versus-intersection boundary for disjunctive causes; (iv) the intervention algebra (A1–A7) and the broadcast/fallback non-identifiability witness with the *same* configuration family and passive value histories; (v) the consolidated failure ledger for contextual, indefinite-order, cyclic and infinite fabrics. No external literature search was performed in this timebox; all external claims are inherited verified locators, and prior-art completeness for (i)–(v) is not claimed.

**Local validation.** No executable code was added. All finite constructions were checked by hand:
- W1 configurations: `∅,{0},{1},{0,1},{0,2},{1,2}`; local minima `{0},{1}`; no global order.
- W2 `C=P({a,b,c})\{c}`: subconfigs containing `c` are `{a,c},{b,c},{a,b,c}`; `\mathcal X={ {a},{b} }`; intersection empty; `do(a←0/1)` changes `a∨b` when `b=0`.
- W3: `C={∅,{p},{p,a}}`; unique minimal past `{p}`; constant-in-`p` factor gives forcing without value influence.
- Prop. 4 broadcast/fallback: supported configurations are exactly `∅` and subsets containing `U` in both fabrics; all value histories are all-equal; `do(x_1←1)` gives `x_2=0` in broadcast and `x_2∈{0,1}` in chain-with-fallback with `U=0`.
- Rule 90: `(S^{-1}+S)^2=S^{-2}+S^2` has zero offset-0 coefficient; two-step cancellation exact.
- Parity triangle: `a=b, b≠c, a=c` is inconsistent mod 2.

**Residual risks.** (1) Timeboxed synthesis, no fresh primary source fetch; locators/page numbers are inherited from prior readings and should be spot-checked if published. (2) No Lean formalization or exhaustive enumeration; finite witnesses are hand-checked. (3) The local production-fabric semantics (DEF-4) is a declared model class, not a universal representation theorem for all configuration families or all relational constraints; nonlocal constraints are excluded by hypothesis and treated only as a boundary. (4) A1–A7 are sufficient conditions for Theorem 2, not a claim of algebraic completeness or independence. (5) The broadcast/fallback construction uses nondeterministic relation semantics; under a stricter single-factor deterministic semantics a different but analogous non-identifiability witness may be needed. (6) Physical/quantum-gravity lifts are not addressed and no claims about curvature, dimension or agency are made.

---

## 9. Quick-reference conclusions

- **Hereditary rooted families collapse forcing:** every singleton `{v}` is a configuration, so no distinct event forces another, globally or in any `C↓C` (Prop. 2). Ancestry on such carriers must come from declared production scopes, not passive `C`.
- **Exact event-structure forcing:** in a finite `C`, `u ⊑_C v` iff `u` lies in the intersection of all realized minimal pasts `\mathcal X_C(v)`; possible branch precursors are their union; `κ_C(v)=1` is the unique-past/prime condition (Theorem 1).
- **Forcing ≠ production ≠ cause:** forcing is intersection/necessitation; production is union of declared/enabled supports; influence is an intervention-dependent comparison of response sets. Background preconditions give forcing without value influence; coexisting disjunctive alternatives give influence without local forcing (W2, W3).
- **Influence–ancestry on local production fabrics:** under local factors and A1–A7, `u ⇝_W^C v` implies `u ∈ Anc_C(v)`, where `Anc_C(v)` is the closure of all declared scopes available in `C` (Theorem 2). Under tight, unique-scope, grounded conditions, `Anc_C(v)\setminus{v}=p_C(v)`, so influence implies configuration-local forcing; for prime event structures this is the global causal order restricted to `C` (Cor. 2a, Prop. 3).
- **Influence remains non-transitive and context-dependent:** Rule 90 cancellation and canalizing rules give exact witnesses (Theorem 3). Declared production ancestry is an upper bound, not an equivalence.
- **Passive `C` cannot determine influence:** broadcast vs chain-with-fallback share the same supported configuration family and the same passive value histories but have different intervention responses (Prop. 4). Clamping, mechanism replacement and probing are distinct algebra operations.
- **Failure boundaries:** contextual/sheaf fabrics have no global section so global response sets are empty and forcing is cover-relative; indefinite-order process matrices have no event/configuration carrier and no definite causal order; cyclic/ungrounded and infinite non-compact fabrics break the finite grounded induction. Hidden common causes require including the latent events in `E`.

*One file written (`notes/computation_as_spacetime/wave3/T3_configuration_ancestry_influence.md`); no other edits; no commit.*
