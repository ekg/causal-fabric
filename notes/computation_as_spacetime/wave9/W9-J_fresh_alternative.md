# W9-J — Fresh independent alternative: construction fabrics, support-level antimatroids, and the boundary of constructional dependence

*Wave-9 lane W9-J. Independent derivation from `DIRECTION.md`, the program charter and foundational problem statements, before reading Wave-6/7/8 synthesis, the living manuscript's carrier/fiber schema, or any W9-A artifact. Comparison to the prevailing schema and to the W9-A joint-construction target is confined to §4, after the formulation and results §§1–3 were fixed.*

**Evidence labels.** **[P]** primary text read directly in this pass (locator stated); **[I]** internal prior note read in this pass; **[D]** definition, theorem, proof or judgment of this note; **[H]** hand proof; **[E]** exact finite computation in the W9-J lab; **[B]** boundary/counterexample; **[O]** open.

**Audit-fix note.** This note was corrected in the Wave-9 audit-fixes pass for adversarial finding E3: the stale §2.4/l.188/l.248 tiny-net census numbers (`8` unit rules, `74` nets, `30` capped, `44` finite, `15` rooted) were replaced by the current `results.json`/§3 values (17 candidate rules, 308 nets, 225 capped, 83 finite, 33 rooted antimatroids 33/33, 50 non-rooted). See `W9_AUDIT_FIXES.md`.

**Independence protocol actually followed.** Read in full: `DIRECTION.md`, `notes/computation_as_spacetime/orientation.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `WAVE9_BRIEF.md`. Derived and wrote a timestamped scratch draft of the formulation and result list (`/tmp/w9j/derivation_draft.md`, 2027-01-02T07:37:30Z) **before** opening `manuscript_causal_fabric.md`, any `notes/computation_as_spacetime/wave6-8/` synthesis/status/verification file, or any Wave-8 lane note. Primary literature on antimatroids and chemical organizations was consulted before fixing §§1–3 (it is prior art, not Wave synthesis). Only after §§1–3 were fixed did §4 read the manuscript Draft 0.8 (§§2.1, 16–17), `W8-A_constructional_dependence.md`, `W8-K_fresh_alternative.md`, and check for a W9-A artifact. No W9-A note existed in the tree at that time (`notes/computation_as_spacetime/wave9/` contained only `ORCHESTRATION_LOG.md`, `W9-I_lean_wave8.md`, `WAVE9_BRIEF.md`; see §4.3 timestamp). No prior file was edited; no commit; no staged files.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* organization — distinctions maintained through interventions, transformations continuing, new organization arising without annihilation — and which structures are forced by construction possibilities rather than supplied by a representation? This lane asks a deliberately more primitive sub-question than the carrier/fiber program: **what mathematical object is the *construction* of distinctions from prior distinctions, what does its monotone (spectator-retaining) form force, and what exactly does a consumptive/non-monotone fabric add?**
2. **Alternative explanations and assumptions held open.** The formulation below takes *resource-sensitive production among distinction types* as primitive: a type set `T`, multiset-rewrite rules `I → O`, an initial multiset and its firing histories. It is compared after the fact against: event-token configuration families and the layered carrier `𝔉=(E,𝒞,ℓ,𝓘,O,Obs)`; behavior-indexed realization fibers `(𝔅,ℜ,R,Obs,c)`; chemical organization theory and catalytic production fabrics (W8-K); antimatroid/learning-space/Horn-rule theory; and disjunctive event structures. Assumptions named explicitly: finite rule sets except where stated; finite multisets; *support-level* observables (`H` = reachable support family) unless multiplicity is explicitly discussed; monotone rules retain inputs; antimatroid enumeration exhaustive only for `n ≤ 4`. No primitive global clock, foliation, spatial lattice, metric, dimension, graph topology, observer frame, physical substrate, or quantum/gravity claim is installed. Distinguish viability/exclusion from evolutionary selection; distinguish an event's existence in the complete fabric from an observer's accessibility.
3. **What would count as advance, boundary, or failure for this lane.** *Advance*: an exact criterion connecting construction possibilities to causal order, an exact obstruction/repair or resource theorem, or a crisp boundary for the constructional-dependence program that changes what can be claimed next. *Boundary*: an exact no-go or counterexample naming the dropped hypothesis, the semantics (support vs multiplicity/history), or the resource-accounting convention. *Failure*: restating classical antimatroid facts as if new; presenting a one-rule joint-construction witness as evidence of generativity; counting checks, theorems or files as progress; claiming that a supplied semantics or a preprogrammed rule table is emergent.
4. **Avoiding proxy progress.** The load-bearing questions here are: (i) when do construction possibilities admit a *global causal partial order* (and when is the causal structure irreducibly disjunctive)? (ii) can a repair-robust organization carry constructional dependencies in a purely conjunctive order (no); (iii) when is consumption *invisible* at the support/history level (exact criterion); (iv) when is unbounded novelty possible under finite resources (exact bound); (v) what does "joint construction from two incomparable resources" require, and what is the minimal witness? Lab check counts certify only finite instances.
5. **Unresolved questions and redirection.** The support-level semantics is shown to underdetermine consumption (Theorem 5), and the minimal consumptive joint witness is a single preprogrammed rule (E1). Hence a non-vacuous *organized generativity* criterion must either (a) add multiplicity/stoichiometric/valuation structure and a uniformity/constructor restriction, or (b) move to a richer notion of organization than reachable support (e.g., self-maintaining flux in chemical organization theory). The lane redirects away from "joint reachability" as the discriminating notion: conjunctive joint dependence is already monotone (E2); what needs explanation is *repairable, non-spectator, generative turnover*.

---

## 1. Independent formulation: construction fabrics

### 1.1 Why begin with resource-sensitive production

`DIRECTION.md` starts from operational distinctions: something can be distinguished, transformations occur, transformations depend on one another and compose. A distinction can be *present* and can be *produced* from other distinctions; producing one may use up another. This is the minimal setting in which "computation constructing computation", maintenance, repair, and loss are all meaningful without a global clock or a supplied space.

A history is a finite sequence of firings. There is no global present; the complete fabric associated with a fabric `F` is the collection of all firing histories (equivalently their event unfoldings where an event consumes the tokens produced by earlier events). A state support is an *observable* of the current multiset, not the ontology of the fabric; as in the program charter, an event remains part of the complete fabric even if later consumption removes its token.

### 1.2 Definitions

**Definition 1.1 (construction fabric).** A *construction fabric* is `F = (T, R, μ₀)` where:

- `T` is a set of **types** (distinction or role types);
- `R` is a set of **rules**, each a pair `I → O` of finite multisets over `T` (written `I` inputs/consumed, `O` outputs/produced);
- `μ₀` is a finite **initial multiset** over `T` (the initially available resources).

A **state** is a finite multiset `μ : T → ℕ`. A **step** `μ → μ'` exists iff some `(I→O) ∈ R` satisfies `I ≤ μ` pointwise and `μ' = μ − I + O`. A **history** is a finite chain `μ₀ → μ₁ → … → μₙ`; a history is *infinite* if it has infinitely many steps. Let `Reach(F)` be the set of reachable states, and let `supp(μ) = {t : μ(t) > 0}`.

- **History-support family:** `H(F) := { supp(μ) : μ ∈ Reach(F) }`.
- **Co-occurrence complex (derived):** `Δ(F) := { S ⊆ T : ∃ S' ∈ H(F), S ⊆ S' }`, the downward closure of `H(F)` (a simplicial complex). `Δ` forgets which subsets are actually reachable states and is a further coarsening; the theorems below use `H`.
- **Consumptive / non-consuming:** a rule is *consumptive* if `I ⊈ O` as multisets (some token is used without being reproduced), and *non-consuming (monotone)* if `I ≤ O`. `F` is *non-consuming* if all rules are; *consumptive* otherwise.
- **Elementary monotone:** every rule has the form `I → I + 1_x` with `x ∉ supp(I)` (retains all inputs and adds exactly one type).
- **Rooted antimatroid (at base `B`):** a finite family `H ⊆ 2^T` with `B ∈ H`, `B ⊆ S` for all `S ∈ H`, `H` closed under binary union, and *accessible relative to `B`*: every `S ∈ H`, `S ≠ B`, has `x ∈ S \ B` with `S \ {x} ∈ H`. (Equivalently `{S \ B : S ∈ H}` is an antimatroid on `T \ B` in the standard sense: contains `∅`, union-closed, accessible.)
- **Additive valuation:** a function `ν : T → ℕ_{>0}` extended additively to states by `ν(μ) = Σ_t ν(t) μ(t)`. It is *non-increasing* on `F` if every rule satisfies `Σ_{t∈I} ν(t) ≥ Σ_{t∈O} ν(t)`.
- **Deletion-robust feasible set:** for an antimatroid `F` (family of sets), `S ∈ F` is *deletion-robust* if `S \ {x} ∈ F` for every `x ∈ S`. An element `x` is *primitive* if `{x} ∈ F`.
- **Forcing order of an antimatroid:** `x ≼_F y` iff every `S ∈ F` containing `y` also contains `x` (this is the family-local notion of necessitation; it is a preorder).

**Definition 1.2 (interventional seeds and joint construction).** Given `F = (T,R,·)`, for a seed multiset `A` write `Seed(A)` for the fabric with initial state `A`. Type `b` is *producible from `A`* if some state reachable from `A` contains `b`. Write `A ⊢ b` for producibility. Then:

- `a` and `b` are *incomparable resources* (relative to the base seed `A₀`, or from nothing) if `{a} ⊬ b` and `{b} ⊬ a`;
- `c` is *jointly constructible from `{a,b}`* if `{a,b} ⊢ c` while `{a} ⊬ c` and `{b} ⊬ c`;
- `c` is *irredundantly joint* if the previous holds and both `a,b` are needed (no single one suffices); it is *spectator-free* if a state with `supp(μ) = {c}` is reachable;
- in an antimatroid `F`, `c` *conjunctively requires* `{a,b}` if every `S ∈ F` containing `c` contains both `a` and `b`, while `a,b` are incomparable in `≼_F` (neither `a ≼_F b` nor `b ≼_F a`).

*Note.* None of these definitions installs a time coordinate: "producible from" is reachability in a firing graph; "joint" compares three reachability sets; an antimatroid is a static family of constructible combinations. The firing histories are a derived presentation. The two readings of "joint" must not be conflated: in a reaction fabric with fixed rules, `A ⊢ b` is reachability from seed multiset `A`; in an antimatroid family `F`, the relevant notion is the *conjunctive prerequisite* (`c` requires `{a,b}` iff every `S ∈ F` containing `c` contains `a,b`, with `a,b` incomparable in `≼_F`). In the antimatroid presentation, primitives are constructed from nothing (source rules or a fresh base marker), so seed reachability from `{a}` can still add an independent primitive `b`; single-resource exclusion there is expressed through `≼_F`/conjunctive requirement, not through `Seed({a})` reachability.

### 1.3 What the formulation deliberately does not assume

It does not assume that reachable support determines the fabric (Theorem 5 shows it does not), that consumption is needed for joint construction (E2 shows it is not), that a fixed causal partial order exists (Theorem 2 shows it need not), or that finite resources permit unbounded novelty (Theorem 4 bounds it). It does not assume a notion of observer; accessibility to an embedded observer is a separate layer not formalized here.

---

## 2. Exact results

### 2.1 Monotone normal form and support-level invisibility

**Theorem 1 (monotone normal form / rooted antimatroids).** `[D]`/`[H]`/`[E]`
For a finite family `H ⊆ 2^T` and `B ⊆ T`:

1. If `(H,B)` is a rooted antimatroid, then there is an elementary monotone construction fabric `M` with `H(M) = H` on `T` when `B ≠ ∅` (initial state with one token of each type in `B`), and with `H(M) = { S ∪ {•} : S ∈ H }` on `T ∪ {•}` when `B = ∅` (one fresh base token `•` as initial state).
2. Conversely, if `F` is an elementary monotone fabric and `B = supp(μ₀)`, then `H(F)` is a rooted antimatroid at `B`.

*Proof.* (1) Let `b₀ := •` if `B = ∅` and `b₀` be absent otherwise; in either case write `Ĥ := { S ∪ {b₀} : S ∈ H }` when `B = ∅` and `Ĥ := H` when `B ≠ ∅`, with base `B₀ := {b₀}` or `B` respectively. For every `S ∈ Ĥ` and `x ∉ S` with `S ∪ {x} ∈ Ĥ`, include the elementary monotone rule `r(S,x) : S → S ∪ {x}` (inputs retained; adds `x`); initial state has support `B₀` (one token per `B₀` type). *No over-generation:* if a reachable support is `S' ∈ Ĥ` and `r(S,x)` fires, then `S ⊆ S'`, so the new support is `S' ∪ {x} = S' ∪ (S∪{x})`; since `S' ∈ Ĥ` and `S∪{x} ∈ Ĥ`, union-closure gives `S' ∪ {x} ∈ Ĥ`. *Every set reached:* accessibility of `H` relative to `B` yields a chain `B = S₀ ⊂ S₁ ⊂ … ⊂ S_k = S` with `S_i ∈ H` and `S_i = S_{i-1}∪{x_i}`; the rule `r(S_{i-1}, x_i)` exists and is enabled at `S_{i-1}` (with `•` adjoined in the `B=∅` case), so `S` is reachable. (When `B ≠ ∅` the rules `S → S∪{x}` have inputs already containing `B`, so no fresh marker is needed; when `B = ∅` there is no token to start from, hence the marker.)
(2) `B = supp(μ₀) ∈ H(F)`; elementary monotone rules never remove tokens, so `B ⊆ S` for every `S ∈ H(F)`. *Union-closed:* if `S₁, S₂ ∈ H(F)` are reached by histories `h₁, h₂` from `μ₀`, run `h₁` and then the same rule sequence `h₂` from the resulting state: because rules retain all inputs and only add, every enabling condition of `h₂` remains satisfied (states dominate `μ₀` coordinatewise), and the final support is `S₁ ∪ S₂`. *Accessible relative to `B`:* take a shortest history reaching `S ≠ B`; its last step adds some `x ∈ S\B` (if it added a type already in the support, drop that step for a shorter history reaching the same support), so `S\{x}` is reachable and in `H(F)`; iterate. ∎

*Lab verification `[E]`.* The construction was instantiated for **all 511 full antimatroids on `n ≤ 4`** (`1+3+22+485`); the reachable-support family of the generated elementary monotone fabric equals the input family in **511/511** cases (`elementary_support_closure`; `fabric_lab.py`, check `T1_normal_form_realizes_all_antimatroids_n_le_4`).

**Corollary 1.1 (support-level invisibility of consumption).** `[D]`/`[B]` If `H(F)` is a rooted antimatroid at `B = supp(μ₀)`, then there exists an elementary monotone fabric `M` whose reachable-support family equals `H(F)` on `T` (up to at most one fixed fresh marker in the `B=∅` case). Hence **no predicate of the reachable-support family `H` alone can separate a consumptive fabric from a non-consuming one on this fiber.**

Explicit witness (E3 `[E]`): `F` with `T = {a,x,y}`, `μ₀ = {a}` and rules `a → a+x` (monotone) and `x → y` (consumptive: consumes `x` without reproducing it) has
`H(F) = { {a}, {a,x}, {a,y}, {a,x,y} }`,
which equals `H(M)` for the elementary monotone `M` with `μ₀ = {a}` and rules `a → a+x`, `a → a+y`; here `H(F)` is a rooted antimatroid at `{a}`. The consumptive rule is real; the support-level behavior cannot see it because the monotone rule `a → a+x` can regenerate `x` arbitrarily often.

**Corollary 1.2 (monotone hull over-approximates, not preserves).** `[D]`/`[B]`/`[E]` Given `F`, let `F⁺` be obtained by replacing every rule `I → O` with `I → I + O` (retaining inputs). Then every `F`-history has a matching `F⁺`-history whose support contains every support of the `F`-history at the corresponding step (by induction: `μ' ≥ μ` is maintained; if `I ≤ μ ≤ μ'` then `F⁺` can fire and its state dominates `μ − I + O`). However `F⁺` can produce types `F` cannot: with `a → b`, `a → c`, `b+c → d` from `{a}` (E4 `[E]`), `F` reaches only supports `{a},{b},{c}` and never `d`, while `F⁺` reaches `{a,b,c,d}` because two alternative consumptions of the same token `a` can be performed together in the hull. Thus the monotone hull is an over-approximation, not an equivalent spectator presentation.

**Corollary 1.3 (co-occurrence/branch incompatibility).** `[D]`/`[E]` For E1 (`a+b → c` from `{a,b}`), `H(F) = {{a,b},{c}}`; `{a,b} ∪ {c} = {a,b,c} ∉ H(F)` (in fact `{a,b,c}` is in no reachable support). `H(F)` fails union-closure and the rooted condition. The pair `{a,b}`, `{c}` is a minimal *support-incompatibility* witness: two reachable supports whose union is not reachable.

### 2.2 When construction possibilities admit a global causal order

**Theorem 2 (global causal order criterion).** `[D]`/`[H]`/`[E]`/`[P]` Let `F ⊆ 2^X` be a finite **full** antimatroid (`∅ ∈ F`, `X ∈ F`, accessible, union-closed). The following are equivalent:

1. `F` is closed under binary intersection;
2. `F` is the family of down-sets (order ideals) of some partial order on `X` (a *poset antimatroid*);
3. `F = Down(≼_F)` where `≼_F` is the forcing preorder `x ≼_F y ⟺ ∀S ∈ F (y ∈ S ⇒ x ∈ S)`.

The rooted version follows by passing from `H` to `{S \ B}`.

*Proof.* (2)⇒(1): down-sets are closed under intersection. (3)⇒(2): the preorder is reflexive and transitive; accessibility makes it antisymmetric (otherwise a shelling of `X`, which adds one element at a time, would at some step add `x` before an equivalent `y`, giving a feasible set containing `x` but not `y`, contradicting `y ≼_F x`), so `≼_F` is a partial order and `F = Down(≼_F)` is its down-set family. (1)⇒(3): `F ⊆ Down(≼_F)` by definition. Conversely let `D` be a down-set. For `y ∈ X` put `m(y) := ∩{S ∈ F : y ∈ S}`; this is in `F` by intersection-closure, and for `x ∈ X`, `x ∈ m(y) ⟺ x ≼_F y`. Hence for `D` a down-set, `D = ∪_{y∈D} m(y)`: `⊇` is clear and `⊆` holds because any `x ≼_F y ∈ D` lies in `D` since `D` is a down-set; each `m(y) ∈ F`, so union-closure gives `D ∈ F`. ∎

*Prior art `[P]`.* The equivalence (1)⟺(2) for antimatroids is classical: Cardinal, Doignon and Merckx, *On the shelling antimatroids of split graphs*, DMTCS 19:1 (2017) #7, p. 1–2 (arXiv:1512.06073v3), states the antimatroid axioms (AM0)–(AM2) and: "Poset antimatroids are the only antimatroids closed under intersection (Korte et al. [21])", together with the Birkhoff representation theorem for their distributive lattices. The third clause (forcing preorder recovers the order) is verified exhaustively by the lab for `n ≤ 4` (below); I do not claim novelty for (1)⟺(2).

*Lab verification `[E]`.* Exhaustive enumeration `n = 1,2,3,4`:

| `n` | full antimatroids | labeled posets | distinct down-set families | intersection-closed | non-poset |
|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 1 | 0 |
| 2 | 3 | 3 | 3 | 3 | 0 |
| 3 | 22 | 19 | 19 | 19 | 3 |
| 4 | 485 | 219 | 219 | 219 | 266 |

and for every intersection-closed antimatroid the down-sets of `≼_F` equal `F` (0 mismatches at every `n ≤ 4`; independent checker re-computes both sides). Counts are exact and agree with the known sequence of labeled antimatroids (`1,3,22,485`) and labeled posets (`1,3,19,219`).

**Smallest disjunctive witness (W3 `[D]`/`[E]`).** On `X = {0,1,2}`,
`F_W3 = { ∅, {0}, {1}, {0,1}, {0,2}, {1,2}, {0,1,2} }`.
It is accessible and union-closed, but not intersection-closed: `{0,2} ∩ {1,2} = {2} ∉ F_W3`. Its forcing preorder `≼_F` is the **identity** (every element is individually constructible, and `{0,2}` shows `1 ⋠ 2`, `{1,2}` shows `0 ⋠ 2`, etc.). Nevertheless element `2` has a genuine **disjunctive prerequisite**: every feasible set containing `2` meets `{0,1}` — the Horn rule `2 ⇒ (0 ∨ 1)`. No partial order on `{0,1,2}` has `F_W3` as its down-sets (the identity order's down-sets include `{2}`; any order with `0<2` or `1<2` removes `{0,2}` or `{1,2}`). This is a monotone, conflict-free constructional analogue of disjunctive causation: `2` can be constructed after `0` **or** after `1`; neither `0` nor `1` is necessary (so the forcing order is blind to the dependence), and both alternatives are jointly compatible, yet no fixed global causal order exists.

*Prior art for disjunctive prerequisites `[P]`.* Yoshikawa, Hirai and Makino, *A representation of antimatroids by Horn rules and its application to educational systems*, J. Math. Psych. 77 (2017) 82–93 (arXiv:1508.05465v4), §1: an antimatroid is represented by Horn rules `(A,q)` accepting `X` iff `q ∈ X ⇒ X ∩ A ≠ ∅` — exactly disjunctive prerequisites ("if `q` is present then at least one of `A` is present"); §2.3 relates this to Korte–Lovász rooted sets `(C,r)` ("`r` needs at least one earlier element of `C`"). A poset antimatroid uses only singleton antecedents `{a}` (conjunctive unit prerequisites: `q ⇒ a` for every lower `a`). Thus the general antimatroidal prerequisite is disjunctive/OR; only the intersection-closed (poset) case is conjunctive/AND.

### 2.3 Repair under single deletion requires disjunction

**Theorem 3 (repair vs conjunctive order).** `[D]`/`[H]`/`[E]` Let `F` be a finite full antimatroid and `S ∈ F` a deletion-robust feasible set. If `F` is a poset antimatroid (equivalently intersection-closed, by Theorem 2), then every element of `S` is primitive; equivalently, no two elements of `S` are comparable in the poset, so `S` carries **no constructional dependency**.

*Proof.* Let `F = Down(P)` and let `S ∈ F` be deletion-robust. If `S` contains `x < y` (in `P`), then `S\{x}` still contains `y` but omits its prerequisite `x`, so `S\{x} ∉ F`, contradicting robustness. Hence `S` is an antichain; since `S` is a down-set, every element of `S` must be minimal, i.e. `{z} ∈ F` for all `z ∈ S` (primitive). ∎

*Converse false (W4 `[D]`/`[E]`).* On `X = {0,1,2,3}`, the family
`F_W4 = { ∅, {0}, {0,1}, {0,2}, {0,1,2}, {0,1,3}, {0,2,3}, {0,1,2,3} }`
is a non-poset antimatroid: element `3` requires `0` **and** (`1` or `2`), and `{0,1,3} ∩ {0,2,3} = {0,3} ∉ F_W4`. Its only primitives are `{0}`, and its only deletion-robust feasible sets are `∅` and `{0}` — no robust non-primitive set. So disjunction alone does not guarantee a repair-robust dependency; an unavoidable conjunctive prerequisite (`0` for `3`) blocks repair. Lab counts (`n ≤ 4`): poset antimatroids with a robust non-primitive set: **0**; non-poset antimatroids with one: `n=3`: 3/3; `n=4`: 194/266; non-poset without one: `n=4`: 72/266.

**Smallest repair-with-dependency witness (W3 again `[E]`).** In `F_W3`, the full set `{0,1,2}` is deletion-robust: deleting `2` leaves `{0,1}` (feasible); deleting `0` leaves `{1,2}` (feasible; `2` still supported by `1`); deleting `1` leaves `{0,2}` (feasible). It is deletion-robust and contains the dependent element `2 ∉` primitives `{0,1}`. Thus **repair via an alternative route is exactly what a disjunctive (non-poset) prerequisite supplies; a conjunctive causal order cannot carry a dependency through an arbitrary single loss.**

### 2.4 Finite resources bound novelty

**Theorem 4 (finite-valuation bound).** `[D]`/`[H]`/`[E]` Let `F = (T,R,μ₀)` have a finite rule set `R` and an additive valuation `ν : T → ℕ_{>0}` that is non-increasing on every rule. Let `T' ⊆ T` be the finite set of types occurring in `μ₀` or in some rule (if `T` is infinite, no other type can ever appear). Then every reachable state `μ` satisfies `ν(μ) ≤ ν(μ₀)`, and
`|Reach(F)| ≤ #{ c ∈ ℕ^{T'} : Σ_{t∈T'} ν(t) c_t ≤ ν(μ₀) }`.
In particular `Reach(F)` is finite; every infinite history repeats a state; there is no infinite sequence of pairwise distinct states. If `ν ≡ 1`, the bound is the stars-and-bars count `C(ν(μ₀) + |T'|, |T'|)`.

*Proof.* Non-increase is preserved by induction over steps. The reachable state set injects into the count-vectors with weighted sum `≤ ν(μ₀)`; the number is finite by the displayed formula (computed exactly by dynamic programming in the lab). For `ν≡1`, the number of vectors in `ℕ^{k}` with sum `≤ V` is `C(V+k, k)`. ∎

*Consequences.* (i) If `Reach(F)` is infinite, then either `R` is infinite (or a rule schema/type algebra supplies infinitely many rules), or no additive non-increasing valuation exists. (ii) With finite `R`, the reachable type set `T'` is finite; unbounded *qualitative* novelty (infinitely many distinct types) therefore requires an infinite rule set / generative type schema, not merely a consumptive rule. (iii) Unbounded multiplicity growth on a finite type set (e.g. `a → a+b` or a successor schema `t_n → t_{n+1}` with infinitely many rules) is compatible with a constant valuation only in the schema case; it gives quantitative/repetitive growth or a preprogrammed tower, not new organization. This matches the W8-K absorption boundary (monotone fixed-type closure cannot strictly expand) and sharpens it: under a positive non-increasing valuation, *no* finite rule set — monotone or consumptive — has an infinite reachable state space.

*Lab `[E]`.* E5: `a+b → c`, `ν(a)=ν(b)=1, ν(c)=2`, `ν(μ₀)=2`: `|Reach| = 2`, exact multiset bound `7`, `ν≡1` binomial bound `C(5,3)=10`. Exhaustive tiny-net census (`17` candidate rules on `{a,b}` — inputs ≤ 1 token, outputs ≤ 2 tokens, total ≤ 3, including monotone additions such as `a → a+b`; `max_rules=2`, 2 initial states, cap 120): 308 nets total, 225 capped (excluded), 83 finite; all 33 rooted-antimatroid cases (33/33) match the normal form; 50 non-rooted. (Petri-net coverability/unboundedness is classical: Karp–Miller coverability tree; see Esparza lecture notes / the certified Karp–Miller formalization; no claim of novelty for the boundedness principle, only for its role here.)

### 2.5 Boundary: what support-level semantics cannot see

**Theorem 5 (boundary of support-level constructional dependence).** `[D]`/`[B]`/`[E]`

1. **(Support-invisible consumption.)** By Corollary 1.1, whenever `H(F)` is a rooted antimatroid there is a non-consuming elementary monotone `M` with `H(M) = H(F)`. The fiber of `H` therefore contains both consumptive and monotone fabrics (E3 `[E]`: consumptive `a→a+x, x→y` vs monotone `a→a+x, a→a+y`; equal `H`). No property of `H` alone can decide whether the realizing fabric consumes.
2. **(Support-invisible stoichiometric turnover.)** Multiplicity dynamics can be entirely invisible to `H`. E6 `[E]`: `T = {a,b}`, `μ₀ = {a:2, b:2}`, rules `2a → a+b` and `2b → b+a` (both consumptive, both valuation-non-increasing for `ν≡1`). Reachable states are `{(2,2),(1,3),(3,1)}` (3 distinct multiplicity states) but `H = { {a,b} }` — identical to the trivial monotone fabric with initial `{a,b}` and no rules (1 state). Support-level semantics sees neither the consumption nor the sustained turnover.
3. **(Minimal consumptive joint witness is preprogrammed at the rule level.)** E1 `[E]`: `T = {a,b,c}`, `μ₀ = {a,b}`, single rule `a+b → c`. `H = { {a,b}, {c} }`: `a,b` are incomparable resources (`{a} ⊬ b`, `{b} ⊬ a`), `c` is irredundantly joint (`{a,b} ⊢ c`, `{a} ⊬ c`, `{b} ⊬ c`), and the final state `{c}` is spectator-free. Yet the entire synergy is the single rule `a+b→c`; there is no structural property of the reachable support family that distinguishes this "preprogrammed" rule from any other one-rule rule table. E1 fails the rooted-antimatroid condition (`{c}` does not contain the initial base, `H` not union-closed), so it is genuinely non-monotone at support level: in fact no non-consuming fabric (elementary or not) has this `H`, because all supports of a monotone fabric contain `supp(μ₀)`, so `supp(μ₀) ⊆ {a,b} ∩ {c} = ∅`, which forces the initial empty state support `∅` into `H`, contradiction. But the non-monotonicity is visible only as a support-incompatibility (`{a,b}` vs `{c}`), not as organized generativity.
4. **(Jointness does not require non-monotonicity.)** E2 `[E]`: take `F = Down(P)` for the poset `a < c`, `b < c`: `F = {∅,{a},{b},{a,b},{a,b,c}}`. Then `c` conjunctively requires the incomparable `a` and `b` (every `S ∋ c` contains both; neither `a ≼ b` nor `b ≼ a`), so the precondition for `c` strictly exceeds what either single resource supplies in the `≼_F`/conjunctive sense. It is realized by the elementary monotone fabric with source rules adding `a` and `b` (or a fresh base marker `•` plus marker-retaining rules) and the conjunctive rule `{a,b} → {a,b,c}`; all parents remain as spectators. Thus **a joint conjunctive requirement on incomparable resources is a monotone, antimatroidal (poset) phenomenon in the prerequisite sense (not single-seed reachability exclusion: source rules add primitives in any context); non-monotonicity is required for *spectator-free/consumptive* joint construction and for sustained turnover.**

**Boundary statement B (for the constructional-dependence program).** If constructional dependence is defined as a predicate of the reachable-support family `H` (or its downward closure `Δ`), then: (i) it cannot distinguish consumptive from monotone realizations whenever `H` is a rooted antimatroid (Theorem 5.1); (ii) it cannot distinguish stoichiometric turnover from a static state (Theorem 5.2); (iii) the minimal consumptive joint witness is a single rule (Theorem 5.3). To make constructional dependence non-vacuous one must add at least one of: multiplicity/stoichiometric state (not just supports), an additive valuation/resource budget, a history/damage semantics, or a uniformity/constructor-class restriction on the rule table (which is not a property of `H`). This is an exact boundary, not a claim that no such enrichment can work.

### 2.6 What is classical and what is new here

- **Classical prior art `[P]`.** Antimatroids, accessibility/union-closure, poset antimatroids = intersection-closed (Korte et al.; Cardinal–Doignon–Merckx 2017; also the Birkhoff representation); Horn-rule/rooted-set representation with disjunctive prerequisites (Yoshikawa–Hirai–Makino 2017); chemical organizations as closed + self-maintaining sets in reaction networks (Dittrich & Speroni di Fenizio, Bull. Math. Biol. 69(4):1199–1231, 2007 / arXiv:q-bio/0501016; definitions of closed, self-maintaining, organization in §Static Analysis); Petri-net coverability/boundedness (Karp–Miller). No novelty is claimed for these.
- **This note's contribution `[D]`.** The *support-family* formulation of construction fabrics, the monotone normal-form criterion (Theorem 1) and its use as an invisibility boundary (Theorem 5), the forcing-order recovery clause of Theorem 2 and its disjunctive interpretation, the repair–disjunction implication and its converse counterexample (Theorem 3), the finite-valuation bound phrased for arbitrary finite reaction fabrics (Theorem 4), and the joint-construction dichotomy (Theorem 5.4). These are elementary-to-moderate applications of antimatroid theory to the program's constructional-dependence question; they do not build an organized-generativity criterion.

---

## 3. Exact lab evidence

Directory: `experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative/`.

- `fabric_lab.py` (810 lines, stdlib only): exhaustive antimatroid/poset enumeration `n ≤ 4`; normal-form realization; reaction examples E1–E6; bounded tiny-net census; writes `results.json`. Producer: **28/28 checks pass**, `all_checks_pass: true`.
- `independent_check.py` (310 lines, stdlib only, does not import the producer): re-implements subset-mask antimatroid enumeration, Floyd–Warshall poset enumeration/down-sets, Counter-based reaction BFS, and an E5 generating-function count; compares to `results.json`. **72/72 checks pass**, prints `INDEPENDENT CHECK PASSED`.
- `README.md`: scope, commands, what is and is not checked.

Exact headline numbers (`results.json`):

- Full antimatroids `n = 1..4`: `1, 3, 22, 485`; labeled posets and down-set families: `1, 3, 19, 219`; intersection-closed antimatroids: `1, 3, 19, 219`; non-poset antimatroids: `0, 0, 3, 266`.
- Robust non-primitive sets: poset antimatroids having one: `0` at all `n ≤ 4`; non-poset with one: `n=3: 3`, `n=4: 194`; non-poset without one: `n=4: 72`. Witnesses recorded: W3 smallest non-poset (`n=3`), W4 non-poset without robust dependency (`n=4`).
- Normal form realizes `511/511` antimatroids (`n ≤ 4`).
- E1: `H = [['a','b'],['c']]`; rooted false (`support_does_not_contain_base`); union-closed false; co-occurrence defect 1, minimal union `{a,b,c}`; synergy true; spectator-free true; valuation non-increasing.
- E2: poset down-sets `a<c, b<c`; `c_joint` true; `a_b_incomparable` true; neither `c` without `a` nor `c` without `b` feasible; intersection-closed true; robust sets `{a},{b},{a,b}` (all primitive); normal-form `H` matches.
- E3: consumptive `H` equals monotone `H` (`[[a],[a,x],[a,y],[a,x,y]]`); rooted antimatroid at `{a}`; consumptive rule present; monotone rules true; support computation capped at 4 tokens, all four supports reached; unbounded multiplicities (capped).
- E4: `F` supports `{a},{b},{c}`; no `d`; monotone hull contains `{a,b,c,d}`; every `F` support dominated by a hull support.
- E5: reachable state count 2; exact multiset bound 7; all-ones binomial bound 10; valuation non-increasing.
- E6: 3 reachable states `(1,3),(2,2),(3,1)`; single support `{a,b}`; rooted trivial; rules consumptive (`2a→a+b` etc.) and valuation non-increasing.
- Tiny-net census: 17 candidate rules (inputs ≤ 1 token, outputs ≤ 2 tokens, total ≤ 3; includes monotone additions such as `a → a+b`), `max_rules=2`, 2 initial states (`{a}`, `{a,b}`), cap 120: 308 nets total, 225 capped (excluded), 83 finite; 33 rooted antimatroids (33/33 normal-form matches), 50 non-rooted; 0 rooted *effectively consumptive* inside this toy class (E6 is outside it since it uses a 2-token input).

Determinism: `python3 fabric_lab.py` run twice produced byte-identical `results.json`. SHA-256:

- `results.json` `f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40`
- `fabric_lab.py` `100896f30dad59fe9b7fae09a90997e23040bcab6c2d5fde9348a792653ee53f`
- `independent_check.py` `d6427cfca31cf8361ede79a97f9cd4ff0e3104d60eac3a6c8cdbe9bcebc1db16`

Boundedness and timebox: antimatroid/poset enumeration is exhaustive only for `n ≤ 4` (`n=5` not attempted; full brute force at `n=5` is `2^32` families and was out of scope; known counts were not relied on); the tiny-net census is bounded and explicitly excludes 225 capped nets; E3/E4/E6 use documented caps or support-level fixed points. No unbounded or exponential search was run beyond the `n ≤ 4` exact enumeration (~0.5 s producer, ~0.2 s independent check).

---

## 4. After-the-fact comparison (written after §§1–3 were fixed)

*Sources read for this section:* `manuscript_causal_fabric.md` Draft 0.8 §2.1 (layered carrier), §16.2/16.4 (fiber schema, OG_0/spectator reduction), §17.2 (W8-A), §17.12–17.13 (W8-K, W8-L question), §17.15; `W8-A_constructional_dependence.md` §§1–4; `W8-K_fresh_alternative.md` §§1–1.2; W9 brief lanes. No Wave-6/7/8 synthesis was read before the derivation in §§1–3 (wrote `/tmp/w9j/derivation_draft.md` before opening them).

### 4.1 Against the prevailing carrier/fiber schema

The manuscript's layered carrier is `𝔉 = (E, 𝒞, ℓ, 𝓘, O, Obs)` (`§2.1`): event-occurrence tokens `E`, a rooted family `𝒞` of admissible histories, finite local interfaces `ℓ`, interventions `𝓘`, an embedded observer `O`, and an observation map. The Wave-7 realization-fiber reformulation is `(𝔅, ℜ, R, Obs, c)`: necessity = constancy on a realization fiber over a declared behavior, obstruction = fiber emptiness, generativity = a progressive path in the fiber (`§16.1`). The two-relation framework adds a construction/task-implementation preorder `≼` beyond `R`.

- **Where my objects sit.** `F = (T,R,μ₀)` is *not* an event-token configuration family `(E,𝒞)`, and `H(F)` is not an observation map `Obs`. It is a generator-level resource-sensitive production structure: a candidate for the "generation mechanism for `𝒞`" that the manuscript says the rewriting/process-first competitor supplies (§2.3: rewriting/process-first "supplies generation mechanism for `𝒞`"), and a special case of the manuscript's own statement that a complete fabric need not be presented as a configuration family. The mapping is: each firing history of `F` yields an event dependency structure (events = rule firings, causal order = token production/consumption ancestry); `H(F)` is a derived coarse behavior; `Reach(F)` is the state graph; `Δ(F)` is the co-occurrence complex. I do not claim `F` subsumes the layered carrier or `𝔉`; it is a different carrier suited to construction/consumption questions and blind to observer architecture, conflicts among alternative events beyond reachability, and geometric structure.
- **Fiber reading of my results.** If one takes the behavior `b = H(F)` (reachable support family), then the realization fiber `ℜ_b` is the set of construction fabrics with that `H`. Corollary 1.1 says: when `b` is a rooted antimatroid, `ℜ_b` contains an elementary monotone fabric, and in fact the consumptive status of a realization is **not constant on the fiber** (E3 gives a consumptive and a monotone fabric in the same fiber). E6 gives two realizations (trivial monotone, balanced consumptive cycle) with the same `H = {{a,b}}` but different multiplicity dynamics. This is an exact instance of the manuscript's general point that necessity is fiber constancy: any "consumption" or "joint-construction" claim read off `H` alone is either constant by tautology or false on part of the fiber. To get necessity claims that are not tautological, the behavior must include multiplicity/history (or a valuation/intervention architecture) — which is the program's own "declared behavior/observation/budget" discipline applied to a new carrier.
- **Competitors table (§2.3).** The antimatroidal family `H` is an *order-first/closure* structure (feasible combinations, union-closed, accessible). Theorem 2's intersection-closed case recovers an order-first causal partial order ("forcing order recovers poset only when family is the downset family" — the manuscript's competitor-table line for order-first causal sets is literally the same condition). The general non-poset case is a **closure/learning-space structure** with disjunctive prerequisites, which is not in the manuscript's competitor table as a separate carrier; the closest listed item is "obstruction-first presheaf / process" and the T3 disjunctive-causation/event-structure work. My formulation suggests a distinct small item: *monotone constructional closure families with OR-prerequisites* (antimatroids/convex geometries), which are neither event structures nor composition-first algebras. This is a formulation-level addition, not a new theorem about the carrier.
- **What survives.** The discipline "state the realization class, observation semantics, cost/budget, encoding" transfers verbatim: my theorems are each relative to a declared `(T,R,μ₀)`, support-level observable `H`, and — for Theorem 4/5.2 — the multiplicity state and additive valuation. The distinction between existence in the complete fabric and observer accessibility survives: `Reach(F)` records reachable states (existence in the presented history family), not what an embedded observer can see; I have not formalized an observer. No global clock, foliation, metric or dimension is used. The event/configuration carrier remains the more general language for conflict, interventions, observers and geometry; my construction fabric is a specialization to resource-sensitive construction and provides exact boundaries, not a replacement.

### 4.2 Against W8-A constructional dependence

W8-A (`W8-A_constructional_dependence.md`; manuscript §17.2) bounds three natural second-relation candidates: trace-level `Const_1` is refuted as robust (nested-type collapse Proposition 1.1; joint-checksum padding Proposition 1.2), interventional repair dependence `Dep_ρ` is exact/rigid but bolt-on-able (Theorem 3.5: `Dep` is a finite attachable layer), and the task-implementation preorder `≼_impl` is downward along a single-prior chain (Theorem 4.2: `b₀ ≼_impl b₁ ≼_impl ⋯`; a strict upward step `b_{n+1} ≺_impl b_n` needs a newly supplied primitive). W8-A then names the next target: **semantic joint construction from ≥ 2 incomparable prior resources in a non-monotone carrier, strictly exceeding either component, non-factorizable, not merely behavior-reachable.**

My results hit the same wall from a different primitive (multiset reaction fabric rather than typed staged trees):

- **Convergence on no transparency of observable behavior.** W8-A's Proposition 1.1/1.2 show that no function of the observed type trace distinguishes "depends on several prior modules" from "depends on the latest type + fresh input"; my Theorem 5.1/5.2 show that no function of the reachable support family distinguishes consumptive from monotone, nor stoichiometric turnover from static. Both are instances of *observable underdetermination*: the construction relation must be structural/semantic/resource-accounted, not read off the coarse observable. W8-A's remedy (Mode I behavior-level semantic preorder or Mode II interventional structural relation) corresponds in my setting to moving from `H` to `Reach`/multiplicity/valuation or imposing a constructor class; my boundary adds the exact criterion for when `H` alone is enough (rooted antimatroid) and when it fails.
- **New exact content not in W8-A.** (i) Theorem 2: recovery of a global causal partial order from construction possibilities holds **iff** the family is intersection-closed; `F_W3` is an exact monotone construction with disjunctive prerequisites and no global order; the forcing preorder is trivial even though `2` depends on `{0∨1}`. This is a precise statement about causal structure from construction possibilities that W8-A does not contain. (ii) Theorem 3: repair under single deletion cannot carry a dependency in a poset antimatroid; disjunctive alternatives are needed; with an exact 3-element witness and 4-element counterexample to the converse. This connects W8-A's repair-dependence theme to a structural necessity. (iii) Theorem 4: an exact finite-resource bound valid for arbitrary finite rule sets (not only tree/effective constructions). (iv) Theorem 5.4: *a joint conjunctive requirement on an incomparable pair is monotone-realizable* (E2), so joint-prerequisite strength alone is not enough to force a non-monotone carrier; W9-A must independently justify the non-monotone/spectator-free clause (and must state whether its joint clause is prerequisite-strength or single-seed exclusion, since the two diverge in an antimatroid presentation).
- **Difference of scope.** W8-A is about behavior-indexed task implementation and repair codes over finite trees/protocol complexes; its `Dep_ρ` relies on a declared damage family and coding structure. My framework has no observers, no damage family, no task preorder; it has types, multiplicity, rules and reachability. The two are complementary: W8-A's `Dep_ρ` is a second relation on module occurrences; my antimatroidal prerequisites are a second structure *inside* a single realization of a monotone fabric. Neither supplies the missing non-spectator semantic relation.

### 4.3 Against W9-A's declared joint-construction target

*Status at write time.* No W9-A artifact existed in `notes/computation_as_spacetime/wave9/` or `experiments/computation_as_spacetime/wave9/` when this section was written (checked 2027-01-02T07:44:47Z after the lab passed; the tree contained `ORCHESTRATION_LOG.md`, `W9-I_lean_wave8.md`, `W9-J_fresh_alternative.md`, `WAVE9_BRIEF.md` and lab dirs `W9_G_dynamical_coupling`, `W9_H_blinded_round4`, `W9_J_fresh_alternative`). The comparison below is therefore to the **declared W9-A target in the brief** and to W8-A's open question; it should be re-checked if a W9-A note appears.

The brief's W9-A target: "semantic joint construction from at least two incomparable prior resources/modules … inside a **non-monotone** production/turnover/construction carrier … Construct a non-vacuous witness satisfying persistence/repair/conflict-robust novelty that excludes spectator hardening/finite spectator gadget attachment and preprogrammed towers, or prove an exact no-go/obstruction for a declared class."

What this lane supplies:

1. **The minimal consumptive joint witness (E1).** `a+b → c` from `{a,b}` meets every purely *reachability-level* joint-construction clause: incomparable resources, synergy, irredundant, spectator-free final state, non-monotone at support level (`H` fails union-closure and rootedness). It is a one-rule preprogrammed gadget: there is no declared uniformity or restricted-constructor class in which it could be non-vacuous. Therefore any W9-A witness of the same reachability type will be attacked by the same "preprogrammed rule" objection; non-vacuity must come from a *constructor-class/uniformity* condition (e.g. a family of rules indexed uniformly over stages/sizes with no target-specific rule) or a *regularity/meaningful-information* condition. This is an independent confirmation of the W8-A/W8-L caveat.
2. **A boundary on "non-monotone".** A conjunctive joint requirement on incomparable resources is monotone-realizable (E2): in the poset antimatroid `a<c, b<c`, every feasible set containing `c` contains both `a` and `b`, so the prerequisite is jointly stronger than either resource alone, yet the fabric is monotone and all parents are spectators. (Qualification: because primitives are constructed from nothing in the antimatroid presentation, this is prerequisite-strength, not single-seed reachability exclusion; if W9-A's exact semantic clause is single-seed exclusion in a fixed background constructor, E2 does not automatically satisfy that clause.) The point stands that W9-A's `non-monotone` requirement is doing real work only if paired with *spectator-free/consumptive* semantics or turnover, not merely with a joint prerequisite/implementation-strength clause. This is the cleanest correction this lane offers to the W9-A target statement.
3. **A boundary on support-level observables.** If W9-A's "semantic direct construction relation" is defined on reachable supports (or co-occurrence), it cannot see consumption at all whenever the support family is a rooted antimatroid (Theorem 5.1; E3) and cannot see turnover at all (E6). A W9-A witness must specify whether its carrier is multiset/stoichiometric (so consumption has state-level consequences) or support-level; in the latter case "consumption" is only a syntactic rule property and is removable within the same behavior fiber.
4. **A boundary on unbounded novelty.** Under finite rules and any additive non-increasing valuation, any carrier — monotone or consumptive — has a finite reachable state space (Theorem 4). A W9-A witness claiming persistence/repair plus *novelty* over unbounded stages therefore needs either an infinite/generative rule schema (not a finite table), a valuation-violating amplification cycle, or an unbounded type universe. This matches W8-K's absorption conclusion and W8-B/W9-B's "computable tree index ≠ verified finite local table" worry.
5. **A positive structural lead for repair.** The one genuinely positive necessity result here is Theorem 3: a repair-robust dependent organization needs disjunctive alternative routes (a non-poset antimatroid; W3 is the minimal witness). If W9-A wants persistence/repair plus joint construction, its carrier must contain such alternatives; a purely conjunctive production structure (poset/AND) cannot support a dependent element through an arbitrary single deletion. This points at *redundant alternative construction routes* as a design principle for a W9-A witness and at non-distributive antimatroidal structure as the minimal monotone home of repair.

### 4.4 What survives and what changes

**Survives:** (a) the carrier/fiber grammar's discipline that every claim names its realization class, observation semantics and budget; (b) existence in the complete fabric vs observer accessibility (kept separate; my `Reach` is existence-level); (c) no primitive global clock/metric/dimension/lattice; (d) the negative verdict on support/trace-level constructional dependence; (e) W8-K's finite-type absorption and W8-A's downward single-prior implementation: my Theorem 4 is consistent with and sharpens the former; (f) the spectator/encoding caveats: my monotone normal form is itself a spectator presentation (one base token `•` plus retained parents), so it cannot be used to claim that spectators are unnecessary.

**Changes / qualifications:**
1. **Causal order from construction is not a partial order in general.** A fixed global causal order is recoverable exactly in the intersection-closed (poset-antimatroid) case; disjunctive prerequisites are monotone-realizable and force a *preorder that can be trivial* while genuine constructional dependencies remain (W3). Hence the right invariant of construction possibilities is the antimatroid/convex-geometry structure (or Horn/rooted-set system), not a partial order. The manuscript's D5 forcing order is exactly this `≼_F`; it is strictly weaker than constructional prerequisite and cannot by itself express "requires `0` or `1`". This does not contradict T3's disjunctive causation; it provides a monotone, conflict-free exact family realizing disjunctive enablers.
2. **"Non-monotone carrier" is not entailed by joint implementation power.** E2 separates joint conjunction (monotone, spectators) from consumptive joint construction (E1) and from turnover (E6). The next-cycle question should ask specifically for *spectator-free or repairable* joint construction in a resource-accounted (multiplicity/valuation) carrier, not merely "strictly exceeding single-resource implementation".
3. **Repair forces disjunction.** Theorem 3 is a new structural necessity: in any conjunctive (poset) construction order, deletion-robust sets cannot carry dependencies; any repair-robust dependency requires an OR-route. This connects DIRECTIONS's persistence/repair/closure cluster to non-distributive antimatroidal structure and gives a concrete design target for a W9-A witness (alternative routes), while W4 shows disjunction is not sufficient if a mandatory conjunctive bottleneck remains.
4. **Support-level behavior is provably too coarse.** The boundary B above should be recorded in the reconciled gap list alongside W8-A's trace-level no-go: an additional, independent observable-underdetermination result.

### 4.5 What this lane does not claim

No novelty claim for antimatroid/poset-antimatroid/Horn-rule/chemical-organization/Karp–Miller facts (all cited `[P]`); no claim to have found a non-vacuous semantic joint-construction witness or an organized-generativity criterion; no claim that `F = (T,R,μ₀)` replaces the layered carrier or the fiber schema; no W9-A comparison beyond the declared brief target (no W9-A artifact existed when checked); no physical, quantum, gravity, curvature, dimension, Lorentzian, agency, selection or emergence claim; no extrapolation from `n ≤ 4` or the bounded tiny-net census to all finite structures (the general statements are hand proofs; the lab checks only finite instances).

---

## 5. Failures, limits, unresolved items

- **Limits of the formulation.** Support-level semantics is too coarse for consumption/turnover (Theorem 5); multiplicity dynamics is only touched via two examples and the valuation bound, not a general theory; observers, interventions, damage, conflict, geometry and differing encodings are absent; `T` finite in enumeration but general theorems allow infinite `T` with finite rules only where stated.
- **Limits of the proofs / lab.** Theorems 1–5 are hand proofs; the lab certifies `n ≤ 4` enumeration (masks over `2^{16}` families), the six examples and a tiny bounded net census (17 candidate rules, ≤2 rules, cap 120; 308 nets, 225 capped, 83 finite, 33 rooted antimatroids 33/33, 50 non-rooted) only. The theorem `intersection-closed ⟺ poset antimatroid` is prior art, not re-proved from scratch except for the forcing-preorder clause; my direct proof of (1)⇒(3) is included above. E3/E4/E6 support claims rely on explicit caps or support-level fixed points and are individually argued; no general Petri-net reachability claim is made. No `n=5` enumeration, no unbounded search.
- **Open questions this lane leaves.**
  1. Define a *multiplicity-sensitive* (or stoichiometric) observable for which the monotone/consumptive separation is non-vacuous, and characterize its fibers; combine with W8-K's chemical-organization flux semantics.
  2. Characterize repair-robust antimatroids (when does a deletion-robust set with a dependency exist?) beyond the `n ≤ 4` enumeration and the sufficient condition "no mandatory conjunctive bottleneck + disjunctive route".
  3. A uniformity/constructor-class condition on reaction rules that excludes single-rule preprogramming (E1) without collapsing to a computable-index/tower triviality (cf. W9-B / W8-B).
  4. Whether the monotone normal form's forced base spectator `•` can be eliminated using a self-maintaining organization (chemical-organization style) rather than a base token; this is where consumption and renewability interact.
  5. Compare `≼_F` (forcing order) with the manuscript's D5 forcing order and D6 configuration-local enabling order on a common event-structure translation; the antimatroid formulation suggests the causal invariant is a Horn/rooted-set system rather than a partial order.
- **Redirection.** The most useful output for the next cycle is the pair (Theorem 2/3: causal-order criterion + repair-requires-disjunction) and the boundary B (support-level invisibility), not the witness E1, which is only the minimal preprogrammed base case.

---

## 6. File list, commands, manifest

**Created files (new only; no prior file edited; no commit; no staged files):**

- `notes/computation_as_spacetime/wave9/W9-J_fresh_alternative.md` (this note)
- `experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative/derivation_draft_pre_comparison.md` (the timestamped pre-comparison scratch derivation, copied verbatim)
- `experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative/fabric_lab.py`
- `experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative/independent_check.py`
- `experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative/results.json`
- `experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative/README.md`

**Exact commands run:**

```bash
cd experiments/computation_as_spacetime/wave9/W9_J_fresh_alternative
python3 fabric_lab.py            # writes results.json; 28/28 checks; all_checks_pass True
python3 independent_check.py     # 72/72 checks; INDEPENDENT CHECK PASSED
python3 fabric_lab.py            # rerun: results.json byte-identical
sha256sum fabric_lab.py independent_check.py results.json
# 100896f30dad59fe9b7fae09a90997e23040bcab6c2d5fde9348a792653ee53f  fabric_lab.py
# d6427cfca31cf8361ede79a97f9cd4ff0e3104d60eac3a6c8cdbe9bcebc1db16  independent_check.py
# f2914a2f6bc4aaf62eea2575567da4d7c43b1ede3c9118cfbf599a4e86361b40  results.json
```

**Primary sources read `[P]` (this pass):**

- Cardinal, J.-P. Doignon, K. Merckx, "On the shelling antimatroids of split graphs", *Discrete Mathematics & Theoretical Computer Science* 19:1 (2017) #7, arXiv:1512.06073v3, pp. 1–2 (definitions (AM0)–(AM2); statement that poset antimatroids are the only antimatroids closed under intersection, citing Korte et al.; Birkhoff representation). Read via the DMTCS PDF.
- H. Yoshikawa, H. Hirai, K. Makino, "A representation of antimatroids by Horn rules and its application to educational systems", *Journal of Mathematical Psychology* 77 (2017) 82–93, arXiv:1508.05465v4, §1 (Horn rules `(A,q)` accepting `X` iff `q∈X ⇒ X∩A≠∅`), §2.3 (rooted sets `(C,r)`). Read abstract and HTML sections.
- P. Dittrich, P. Speroni di Fenizio, "Chemical organization theory: towards a theory of constructive dynamical systems", *Bull. Math. Biol.* 69(4) (2007) 1199–1231, arXiv:q-bio/0501016v1 (organization = closed + mass-maintaining/self-maintaining; constructive = production of novelty; Definitions 2, 4, 7). Read HTML/abstract.
- Karp–Miller coverability/boundedness: consulted via search/lecture-note summaries only (`[S]` for exact page locators; standard result, not load-bearing for any proof here).

**Secondary / search-only leads `[S]`:** Kempner–Levit "Geometry of poset antimatroids", *Electron. Notes Discrete Math.* 40 (2013) 169–173 (search metadata only; not read); Falmagne–Doignon learning spaces (search snippet only); Esparza Petri-net lecture notes (search snippet only).

**Residual risks:** (1) Priority/novelty of the support-family formulation and Theorems 1/4/5 was not exhaustively checked against the Petri-net/antimatroid literature; only antimatroid and chemical-organization anchors were verified. (2) The `n ≤ 4` enumeration and tiny census are bounded and not extrapolated; the general theorems are hand proofs. (3) E3/E6 rely on caps/support fixed points as documented. (4) No W9-A artifact existed at comparison time; §4.3 compares to the brief target only. (5) The lab is stdlib Python 3.12; not formalized in Lean; no hash pre-registration was required for this lane.
