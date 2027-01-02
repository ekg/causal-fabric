# W6-B — Positive Cofinal / Accumulation Theory: Constructive Criteria, Obstructions, Finite Descriptions and Preprogramming

*Wave-6 lane W6-B, independent research-worker note. Timeboxed cycle. Only new Wave-6 files written; no prior file modified; no commit.*

**Evidence tags.** **[P]** primary/lecture source fetched and read in full or at the cited locators in this pass; **[P→]** prior lane's verified primary ledger cited as such (not re-fetched); **[D]** definition, theorem, proof or counterexample of this note; **[E]** exact finite computation in `experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/results.json`; **[S]** search lead only; **[O]** unresolved/interpretive.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what a causal fabric must possess for *sustained, generative organization*: persistence through interventions, repair, accumulation of new organization, not merely one-shot computation or endless noise. Wave-5 T12/R13 settled **negative** finite-witness theorems for viability obstructions on closed history/task classes (`¬Live_T`, repair obstruction, `E∉T`, non-gluing) and established that no positive finite certificate exists for cofinal accumulation under compactness. This lane asks the constructive other half: when does cofinal accumulation have a positive *constructive* or exact characterization; can any *positive* finite certificate exist under named closedness/cofinality conditions; and can the structural accumulation predicate be separated from preprogrammed towers and from raw noise without a scalar proxy?
2. **Alternatives / assumptions held open.** (i) Carrier of Wave-5 T12: event set `E` (arbitrary), history family `C⊆2^E`, task/good class `T⊆C`; no clock, foliation, metric, dimension, topology or graph supplied. (ii) Carrier of Wave-5 T3/T15 for *branch-relative* accumulation: rooted configuration structures with modules, progressive chains `Ch(F,x)`, operational types `τ`, trace type codes; the qualitative trace property used is Martin-Löf randomness (effective null-test avoidance), not a scalar. (iii) `E` finite/countable/uncountable; `T` possibly closed/finitary, countably-union-closed, finitely-grounded, directed, empty, or without top. (iv) Two distinct notions of cofinal accumulation are kept separate from the start: **global** `CofAcc_T` (one `ω`-chain in `T` whose union is the whole `E`, W5 T12) and **branch-relative** `GA^{∀∞∃}` (every infinite maximal history admits a progressive chain with positive trace complexity, W5 T3/T15). (v) Classical ZFC set theory / classical computability; countable choice/DC where used is flagged.
3. **Advance / boundary / failure.** Advance **[D]**: exact characterization `CofAcc_T ⇔ CofScheme_T` (countable directed proper cofinal family); two explicit constructive criteria (Thm 2: finite proper approximation + proper directedness for countable `E`; Thm 3: countable-union closure + proper progressiveness for countable `E`); sharp closed/finitary obstructions (O2 disjoint-tail incomparability for countable `E`; O3 initial segments of `ω_1` for uncountable cofinality; E7 jump; P_fin non-closure) and a closed example showing proper directedness is sufficient but not necessary; no finite positive datum forces `CofAcc` or its negation (Thm 5, checked on all 22 datums of size ≤2); and a **positive resolution** of W5 T15 O-T15-1 / W5 T3 §4.1(4): for large `c`, `R_c={A:∀n K(A↾n)≥n−c}` is a nonempty `Π⁰₁` class of Martin-Löf randoms, yielding a computable-configuration manageable fabric `E_{R_c}` on which `GA^{∀∞∃}` and `NGA^{∀∞∃}` hold with no external stream and no computable cofinal chain. Boundary: that positive witness is a free-branching tree whose “innovation” is incompressible branch bits — it excludes preprogrammed towers but is **not** an organization/generativity criterion; and `NoCompCof` still does not distinguish generated novelty from supplied noncomputable data unless effective presentability is imposed. Failure would be claiming a tracerate or noncomputability predicate as generative organization, or reading a finite window as an infinite witness.
4. **Avoiding proxy progress.** No scalar obstruction count, theorem count, test count, or “generativity score” is offered as progress. The load-bearing content is the exact `CofAcc ⇔ CofScheme` characterization, the three sharp obstructions (incomparability, cofinality, jump), the finite-datum no-certificate theorem, the `Π⁰₁`-class resolution of the W5 open question, and the separation table `Pre / NoCompCof / EffPres / MLR-cof`. The finite lab verifies only finite windows, completions, and toy Kraft/tree syntax; every infinite claim is symbolic and separately labelled.
5. **Unresolved / redirection.** (a) “Genuine innovation of organization” remains without a structural definition; the W6-B positive/negative results show that trace-complexity predicates (even Martin-Löf randomness on all cofinal branches) are satisfied by free noise, so they cannot be the central criterion. (b) The `R_c` witness is a finite-program presentation of a rooted configuration structure; compilation to a fixed uniform finite local-rule table (ULRF) is inherited architecture (W5 T2 C2/C3, T15), not constructed here. (c) Whether *organized* cofinal accumulation (accumulation of interacting/functional structure, closure under repair/intervention) has a positive finite-program finite witness is open and redirects the next cycle toward structural predicates rather than trace complexity.

---

## 1. Carrier and exact definitions

We use two carriers and keep them explicitly separate.

### 1.1 Global family carrier (W5 T12 continuation)

Let `E` be a set of events and `T⊆2^E` a family of *good/task histories* (we take `C=2^E` when the history family plays no role; all statements below depend only on `T`). Write `X⊊E` for `X⊆E` and `X≠E`. No topology, order or label on `E` is assumed.

**Definition 1.1 (global cofinal accumulation and its witness format).** [D]
- **(CofAcc)** `CofAcc_T` holds iff there is a sequence `(h_n)_{n<ω}` with
  `∀n (h_n∈T)` , `∀n (h_n ⊊ h_{n+1})` , `⋃_{n<ω} h_n = E` .
- **(CofScheme)** `CofScheme_T` holds iff there is a **nonempty** countable `S⊆T` such that
  `E∉S` , `S` is directed under `⊆` (`∀x,y∈S ∃z∈S: x∪y⊆z`), and `⋃S = E`.
- **(CofHist)** `CofHist_T` is `E∈T` (a single admissible task history contains all events). `CofHist_T` is *weaker* than `CofAcc_T`: `E∈T` need not admit a strict `ω`-chain (E7 below).
- **(FPA) finite proper approximation:** `∀F∈[E]^{<ω} ∃g∈T: F⊆g⊊E`.
- **(PD) proper directedness:** `∀g,h∈T (g⊊E ∧ h⊊E ⇒ ∃k∈T: g∪h⊆k⊊E)`.
- **(SC) countable-union closure:** for every nondecreasing sequence `(h_n)_{n<ω}` in `T`, `⋃_n h_n ∈ T`. (For countable `E`, closedness of `T` in `2^E` implies SC.)
- **(PP) proper progressiveness:** `∀h∈T ∃k∈T: h⊊k⊊E`.

`E` is the whole event set; “cofinal” means `⋃_n h_n = E` (or `⋃S=E`). Note that if `h_n=E` for some `n`, strict increase is impossible, so every term of a `CofAcc` chain is proper.

**Definition 1.2 (Domain-theoretic reading, optional).** [D]/[P→] If `T` is closed under directed unions (a dcpo with top `E` when `E∈T`), then `CofAcc_T` says that `E` is the supremum of a countable directed family of proper elements and `E∉{h_n}`. In Abramsky–Jung terminology, `x≪y` (`y` way-below) means every directed set with sup `≥y` contains a member `≥x`; `x` compact means `x≪x` **[P→: Abramsky–Jung, Def. 2.2.1 p. 18, via W5 T12]**. `E` compact immediately forbids `CofAcc_T`; but the converse fails, since `E` may fail to be compact through an uncountable directed family (O3). Thus `CofAcc` is the *countable* cofinality property, not full compactness; we do not rely on domain theory for the proofs below.

### 1.2 Branch-relative carrier (W5 T3/T15 semantics)

We adopt verbatim the carrier of Wave-5 T15 §1: a rooted configuration structure `F` (events, configurations `Conf(F)`, maximal configurations `Max(F)`, `Max_∞(F)` those maximal configurations with an infinite progressive chain), modules `A_0⊏A_1⊏...` in `Ch(F,x)` with declared operational types `τ(A_n)`, a computable type encoding `e` and prefix-free Kolmogorov complexity `K=K_U`. For a chain `A∈Ch(F,x)`, its trace is `t(F,A)=(τ(A_0),τ(A_1),…)` and its innovation rate is `ι_x(A)=liminf_n K(e(τ(A_0))#…#e(τ(A_n)))/n` (a scalar only reported as a boundary quantity; it is not the definition of organization). We use the two qualitative predicates:

**Definition 1.3 (branch-relative accumulation and preprogramming).** [D] Let `CoCh(F)` be the set of infinite progressive chains `A∈Ch(F,x)` lying in infinite maximal histories `x∈Max_∞(F)`; below, a *branch-relative cofinal chain* means a member of `CoCh(F)`.
- **(Progressive accumulation)** `UA^{∀∞∃}(F)` (W5 T3 `UA^∀max` with T15's `Max_∞` correction): `Max_∞(F)≠∅` and `∀x∈Max_∞(F) ∃A∈Ch(F,x)` infinite progressive. `CG^{∀∞∃}` similarly with a progressive `n`-chain for every `n`.
- **(GA^{∀∞∃})** `Max_∞(F)≠∅` and `∀x∈Max_∞(F) ∃A∈Ch(F,x): ι_x(A)>0` (W5 T15 O-T15-1 / T3 §4.1(4)). A scalar corollary predicate, not a criterion of organization.
- **(NGA^{∀∞∃})** `Max_∞(F)≠∅` and `∀x∈Max_∞(F) ∃A∈Ch(F,x)` whose type-code trace is not the sequence of an effectively presented code (no total computable `f` enumerates the trace types up to the declared decidable `~`; W5 T15 Thm EP2).
- **(EffPres)** `F` has a finite program presentation (computable event/configuration relations, in particular a computable rooted configuration structure or computable tree event structure).
- **(Pre)** `Pre(F)` holds iff there is `A∈CoCh(F)` with a *pointed effective presentation*: `F`, the chain `A`, and the type-code sequence `n↦c_n` are all computed by a finite program (W5 T15 EP1–EP3+ED). Informally a **preprogrammed tower**.
- **(NoCompCof)** every `A∈CoCh(F)` has noncomputable type-code trace (no total computable enumeration of its types up to `~`). Then `Pre ⇒ ¬NoCompCof` by definition.
- **(MLR-cof)** every `A∈CoCh(F)` has trace real `X_A∈2^ω` (fixed computable encoding of the type-code stream) that is Martin-Löf random. Since every Martin-Löf random real is noncomputable, `MLR-cof ⇒ NoCompCof`.

**Proposition 1.4 (global vs branch-relative cofinality are different).** [D]
(a) `CofAcc_T` is a property of a single increasing chain of subsets whose union is all of `E`; `GA^{∀∞∃}` is a property quantified over every infinite maximal configuration with a chain *inside that configuration*.
(b) `C4` (the full binary tree event structure on `{0,1}^{<ω}`, W5 T3 §2) has no global cofinal chain covering all of `E` (every configuration is a finite prefix chain; the union of nested configs is a single path `≠E`), yet every maximal configuration is an infinite path and contains an infinite progressive chain (`UA^{∀∞∃}`). Thus branch-relative accumulation does not imply global cofinal accumulation.
(c) `P_fin(ω)` (example 3.4) has global `CofAcc_T` with `T=C=P_fin(ω)` but no maximal configurations at all.

*Proof.* (a) Immediate from the definitions; the quantifier domains and union targets differ. (b) Nested finite prefix chains lie in a single branch; the whole binary tree `E` includes incompatible siblings, so no configuration contains all events; each infinite path supplies a progressive chain. (c) `[n]={0,…,n−1}` is a strict cofinal chain; `C=P_fin(ω)` has no maximal elements. `∎`

---

## 2. Positive structural theory: exact characterization and constructive criteria

### 2.1 The exact witness format

**Theorem 1 (CofAcc ⇔ CofScheme).** [D] For every set `E` and every family `T⊆2^E`:
`CofAcc_T ⇔ CofScheme_T`. Moreover the implication `CofScheme_T ⇒ CofAcc_T` is constructive from a sequence enumerating `S` and a function choosing directed upper bounds in `S`.

*Proof.*
(⇒) If `(h_n)` is a strict `ω`-cofinal `T`-chain, put `S={h_n:n<ω}`. Then `S⊆T` is countable, `E∉S` (each `h_n⊊E`), `S` is directed because for `n≤m`, `h_n∪h_m=h_m∈S`, and `⋃S=E`.
(⇐) Let `s:ω→S` be a surjection onto a countable directed `S⊆T` with `E∉S`, `⋃S=E`. (If `E=∅` then `⋃S=∅` forces `S={∅}` since `S⊆2^∅`, contradicting `E∉S`; and `CofAcc` is impossible, so the equivalence holds; assume `E≠∅`.) Define `c_0=s_0` and, using directedness, choose `c_{n+1}∈S` with `c_n∪s_{n+1}⊆c_{n+1}`. Then `c_n∈S⊆T`, `c_n⊆c_{n+1}`, `c_n⊊E`, and `⋃_n c_n ⊇ ⋃_n s_n = E`, so `⋃_n c_n=E`. The sequence cannot be eventually constant: if `c_n=c_N` for all `n≥N`, then `E=⋃c_n=c_N⊊E`, contradiction. Let `m_0=0` and `m_{k+1}=` the least `m>m_k` with `c_m≠c_{m_k}`; since `c` is nondecreasing, `c_{m_k}⊊c_{m_{k+1}}`, and `(c_{m_k})_{k<ω}` is a strict `T`-chain with union `E`. `∎`

**Remark.** `CofScheme` is the honest “constructive witness” for `CofAcc`: a countable directed proper cofinal family. It is *not* finite data (Thm 5). The equivalence is elementary; its role is to pin down the exact witness format and to make the obstructions below precise: for `E≠∅`, `CofAcc_T` fails iff no nonempty countable directed proper `S⊆T` has `⋃S=E`.

### 2.2 Constructive criteria under named finite-approximation / closedness conditions

**Theorem 2 (finite-proper-approximation + proper directedness on countable `E`).** [D]
Let `E` be countably infinite and `T⊆2^E`. Assume
- **(FPA)** `∀F∈[E]^{<ω} ∃g∈T (F⊆g⊊E)`;
- **(PD)** `∀g,h∈T (g⊊E ∧ h⊊E ⇒ ∃k∈T (g∪h⊆k⊊E))`.
Then `CofAcc_T`. An explicit witness is obtained from any bijection `e:ω→E`: put `F_n={e_0,…,e_n}`, choose `g_n∈T` with `F_n⊆g_n⊊E`, and recursively `h_0=g_0`, `h_{n+1}∈T` proper with `h_n∪g_{n+1}⊆h_{n+1}`. Then `(h_n)` is nondecreasing in `T` with all `h_n⊊E` and `⋃_n h_n=E`; the strict-increase subsequence is the required chain.

*Proof.* Existence of `g_n` and `h_{n+1}` is FPA and PD, by countable choice/DC. Every `h_n` is proper. `⋃_n h_n ⊇ ⋃_n F_n=E` and `⊆E`. As in Thm 1, the sequence is not eventually constant, and its strict-increase subsequence is a strict `ω`-chain with union `E`. `∎`

**Corollary 2.1 (finite-union-closed finite grounding).** [D] Let `E` be countably infinite and `T⊆2^E`. If
- **(FG)** `∀F∈[E]^{<ω} ∃g∈T (g∈[E]^{<ω} ∧ F⊆g)` (finite grounding), and
- **(FU)** `g,h∈T ⇒ g∪h∈T` (finite-union closure),
then `CofAcc_T`, with the explicit chain `h_n=⋃_{i≤n} g_i` where `g_i∈T` is a finite member supplied by FG with `F_i⊆g_i` for an enumeration `F_i={e_0,…,e_i}`. In particular, if `E` is countably infinite and `P_fin(E)⊆T⊆2^E` with `T` finite-union-closed, then `CofAcc_T`. This criterion does not require `E∈T` or closedness.

*Proof.* `FPA` holds because finite `g∈T` is proper when `E` is infinite. We do **not** claim `PD` for arbitrary `T`: `T=2^E` is finite-union-closed and contains all finite sets, yet `E`-sums such as `g∪h=E` have no proper upper bound. Instead construct directly: choose finite `g_i∈T` with `F_i⊆g_i`; each `h_n=⋃_{i≤n}g_i` is a finite union of finite members, hence finite and in `T` by FU, and `h_n⊊E`; `h_n⊆h_{n+1}` and `⋃_n h_n⊇⋃_n F_n=E`. The strict-increase subsequence is a strict `ω`-chain in `T` with union `E`. `∎`

**Corollary 2.2 (effective positive criteria yield a preprogrammed tower).** [D] Under the hypotheses of Thm 2 (or under Cor. 2.1 with finite grounding and finite-union choices replaced by computable ones), suppose additionally that a finite program computes `E`'s enumeration, the finite-approximation choices `F↦g_F` (and the PD choices `(g,h)↦k` in the Thm 2 case, or the finite-union choices in the Cor. 2.1 case), and membership/properness in `T` (all on finite codes, as in an effectively presented rooted family). Then the sequence `n↦(h_n,c_n)` — configurations and, in an effectively presented type class with `~` decidable (W5 T15 EP1–EP3+ED), their type codes — is total computable. Hence `CofAcc_T` has a **preprogrammed** cofinal witness: `Pre` holds, `NoCompCof` fails, and along this chain `K(c_0#…#c_n)≤L+2log n+O(1)`, so the innovation rate is `0` and `NGA` fails (W5 T2 U2 / T15 Thm S1, transposed). Therefore every *effective* constructive theorem of Thm 2 type certifies capacity, not innovation.

*Proof.* The recursive definitions of `h_n` are primitive recursion over computable functions; the type-code sequence is computable because `τ(h_n)` is effectively presented and `(h_n)` is computed. The `K` bound is standard: simulate the finite program for `n` steps with a self-delimiting description of `n` (length `K(n)≤2log n+O(1)` for a computable encoding). `∎`

**Theorem 3 (countable-union closure + proper progressiveness on countable `E`).** [D]
Let `E` be countably infinite and `T⊆2^E`, `T≠∅`. Assume
- **(SC)** every nondecreasing sequence `(h_n)` in `T` has `⋃_n h_n ∈ T`;
- **(PP)** `∀h∈T ∃k∈T: h⊊k⊊E`.
Then `CofAcc_T`.

*Proof (transfinite recursion of length `ω_1`).* Choose `h_0∈T`. Recursively for `α<ω_1`: at a successor `α+1`, use PP to choose `h_{α+1}∈T` with `h_α⊊h_{α+1}⊊E`. At a countable limit `λ<ω_1`, choose a strictly increasing cofinal sequence `β_0<β_1<…<λ` (every countable limit ordinal has cofinality `ω`), put `U_λ=⋃_n h_{β_n}`. Since `(h_{β_n})` is nondecreasing in `T`, SC gives `U_λ∈T`. If `U_λ=E`, then `(h_{β_n})` is a strict `ω`-chain in `T` with union `E` (strictness inherited from the transfinite chain; no term equals `E` because each term is followed by a strict extension), and `CofAcc_T` holds. Otherwise set `h_λ=U_λ⊊E` and continue. If the recursion never produced `E` at a limit, we obtain a strictly increasing chain `{h_α:α<ω_1}` of subsets of `E`; choosing `e_α∈h_{α+1}\setminus h_α` gives an injection `ω_1→E` (distinctness because `e_α∈h_{α+1}⊆h_β` for `β>α` while `e_β∉h_β`), contradicting that `E` is countable. Hence a limit stage hits `E` and gives `CofAcc_T`. `∎`

**Corollary 3.1 (closed + properly progressive ⇒ CofAcc for countable `E`).** [D] If `E` is countably infinite, `T≠∅` is closed in `2^E`, and PP holds, then `CofAcc_T`. (Closedness implies SC, because an increasing union is the pointwise limit of the sequence.) This is a **named closedness + cofinality (progressiveness) condition** yielding positive cofinal accumulation. It gives no *finite* certificate: both SC and PP are global.

**Remark (choice).** The proof of Thm 3 uses dependent choice and countable choice for cofinal sequences; Thm 2 uses countable choice. The finite lab does not model these. No claim is made about choice-free versions.

### 2.3 Sharp obstructions and examples

All families below are specified on an infinite `E`; “closed” means closed in the product topology `2^E` (equivalently definable by a family of finitary Boolean constraints on finite scopes, W5 T12 §2). Set `C=2^E`; only `T` matters for `CofAcc`.

**O1 / E7 — top jump (jump obstruction).** [D] `E` infinite, `T={∅,E}`. `T` is closed (all-equal finitary clauses), rooted, `CofHist_T` holds (`E∈T`), every finite `F⊆E` is contained in `E∈T`, but FPA/PP fail: for `{e}` the only `g∈T` containing `{e}` is `E`. No strict `ω`-chain in `T` exists (any strict chain has the single step `∅⊂E`). So `CofHist_T` and even `E∈T` do not imply `CofAcc_T`, and FPA/PP are not removable. *(W5 T12 E7; finite window check in lab.)*

**O2 — disjoint-tail incomparability (directedness obstruction on countable `E`).** [D] Let `E=ω` and partition `ω` into pairwise disjoint infinite sets `D_n` with every element of `D_n` greater than `n` (e.g. `D_n={2^n(2k+1):k∈ω}`). Define
`A_n = {0,…,n} ∪ D_n`, `T = {∅, E} ∪ {A_n : n∈ω}`.
Then:
1. **`T` is closed** in `2^ω`: if `x≠E`, choose `k∉x`; any `A_n` with `n≥k` contains `k` (since `{0,…,n}⊆A_n`), hence any net in `T` converging to `x` is eventually in the finite set `F_k={∅}∪{A_n:n<k}` (members `A_n` with `n≥k` and `E` all contain `k`, so they cannot occur eventually); a convergent net eventually in a finite discrete set converges to a member of that set. So `x∈T`.
2. **FPA holds**: given finite `F⊆ω`, let `N=max(F)`; then `F⊆{0,…,N}⊆A_N⊊E` (proper because e.g. any element of `D_{N+1}` is outside `{0,…,N}∪D_N`).
3. **Pairwise incomparability**: for `m>n`, `D_n` has an element `d>m` (infinite unbounded); `d∉A_m` (since `d>m` and `D_n∩D_m=∅`), so `A_m⊉A_n`; and `D_m∩A_n=∅` (elements of `D_m` exceed `m>n` and blocks are disjoint), so `A_n⊉A_m`. Hence no `A_n` is comparable to another, and the only strict chains in `T` are `∅⊂A_n⊂E`, of length `2` steps.
4. **PD fails** (`A_0,A_1` have no common upper bound in `T` other than `E`), and **`CofAcc_T` fails**.

Thus closedness + countability + FPA are insufficient for `CofAcc_T`; proper directedness is genuinely needed in Thm 2. *(Lab: N=48, K=6 exact window; pairwise incomparability of all 15 pairs, FPA on `2^{[0,4]}`, longest strict chain 3 elements; small N=6 window has 19 minimal forbidden patterns, 13 of size 2 and 6 of size 3. Boundary artifact: on too small a window (e.g. N=6, K=4) truncation can create spurious inclusions `A_1⊂A_3`; the N=48 window avoids them, and the symbolic proof handles all `n,m`.)*

**O3 — uncountable cofinality obstruction.** [D] Let `E=ω_1` (or any uncountable set with a well-order of uncountable cofinality) and let `T={X⊆ω_1 : X is an initial segment of the ordinal ω_1}` (including `α<ω_1` and `E=ω_1`). Then:
1. `T` is closed (pointwise limit of initial segments is an initial segment: if `ξ` is eventually in and `η<ξ`, then `η` is eventually in) and finitary-definable by the two-variable clauses `(β∈X ∧ α<β ⇒ α∈X)`.
2. `T` is closed under finite unions and countable unions; `FPA` holds: finite `F` is contained in the initial segment `max(F)+1<ω_1`, which is proper; `PD` holds (union of two initial segments `max+1` is an initial segment `<ω_1`); `SC` and `PP` hold (`α⊊α+1⊊ω_1`).
3. **`CofAcc_T` fails**: every strictly increasing `ω`-sequence of elements of `T` consists of countable ordinals, and every countable union of countable ordinals is a countable ordinal `<ω_1`, so its union cannot be `E=ω_1`. (`E∈T` holds.)

Thus none of closedness, finite-union closure, SC, FPA, PD, PP suffices to derive `CofAcc` without the **countability/cofinality** hypothesis (in Thms 2 and 3 the countability of `E` is used exactly here). O3 is also the sharp separation between `E≪E` (compactness) and the *countable* cofinality property `CofAcc`: `E` is not compact in the dcpo `T` (the family of all proper initial segments is directed with supremum `E`), yet no countable directed proper family has supremum `E`. *(Symbolic only; no finite window can represent `ω_1`.)*

**O4 — P_fin(ω): non-closed escape.** [D] `E=ω`, `T=C=P_fin(ω)`. `T` is not closed (the chain `[n]` converges to `ω∉T`), is rooted but has no top, but `FPA` holds (`g=F` for finite `F`), `PD` holds (`g∪h` finite), `E∉T`, and `CofAcc_T` holds with `h_n={0,…,n}`. Thus neither `CofHist_T` nor closedness is necessary for `CofAcc_T`; the closed-limit consequence `CofAcc_T ⇒ E∈T` (valid when `T` is closed) fails without closedness. *(Lab window N=6: `|T|=64`, chain strict, reaches window top; the failure of the global union `ω∈T` is invisible in the window — boundary artifact recorded.)*

**O5 — PD is sufficient but not necessary for `CofAcc_T`.** [D] `E=ω`, `T={∅}∪{h_n:n∈ω}∪{g,h,E}` with `h_n={0,…,n}`, `g=` even numbers, `h=` odd numbers. `T` is closed: for `x≠E` choose `k∉x`; members omitting `k` form a finite set (`∅`, finitely many `h_n` with `n<k`, and at most one of `g,h`), so any convergent net is eventually in a finite discrete set and converges to a member of `T`. `FPA` holds (`h_n` contains finite `F` for `n≥max F`), `CofAcc_T` holds via `(h_n)`, but `PD` fails: `g∪h=E` and the only common upper bound of `g,h` in `T` is `E`, not proper. So Thm 2's PD is a sufficient, not necessary, condition; O2 shows it is not removable.

**Summary table.**

| family | `E` | closed? | FPA | PD | SC | PP | `E∈T` | `CofAcc_T` | role |
|---|---|---|---|---|---|---|---|---|---|
| E7 `{∅,E}` | infinite | yes (finitary) | no | yes | yes | no | yes | **no** | jump; `E∈T` insufficient |
| O2 disjoint-tail | `ω` | yes (finitary) | yes | **no** | yes | no | yes | **no** | incomparability; PD sharp |
| O3 initial segs `ω_1` | `ω_1` | yes (finitary) | yes | yes | yes | yes | yes | **no** | uncountable cofinality sharp |
| P_fin(ω) | `ω` | **no** | yes | yes | no | yes | no | **yes** | non-closed escape; `E∉T` |
| O5 chain+g,h | `ω` | yes | yes | **no** | yes | no | yes | **yes** | PD not necessary |
| initial segs `ω` | `ω` | yes | yes | yes | yes | yes | yes | **yes** | positive Thm 2/3 specimen |

**Corollary 2.3 (closure limit).** [D] If `T` satisfies SC and `CofAcc_T`, then `E=⋃_n h_n∈T`. Since closed `T` satisfies SC, closedness of `T` gives `CofAcc_T ⇒ E∈T`, and `E∉T` with `T` closed implies no `CofAcc_T`. In `P_fin(ω)`, SC fails and `E∉T` while `CofAcc` holds, so neither SC nor `E∈T` is implied by `CofAcc`.

---

## 3. No positive finite certificate: exact finite-datum obstruction

Wave-5 T12 Theorem 1 gave finite witnesses for **negative existential** obstructions on closed classes. The positive predicate has the opposite behaviour: not only is it not finitely certified by compactness, but no finite positive datum forces it (or its negation), even in the class of closed rooted infinite families.

**Definition 3.1 (finite positive datum, realization, certificate).** [D] A *finite positive datum* is a pair `(E_0,T_0)` with `E_0` finite and `T_0⊆2^{E_0}` finite (a finite list of configurations declared good). A family `(E,T)` *realizes* `(E_0,T_0)` if `E_0⊆E` and `T_0⊆T`. A class `K` of families has a **finite positive certificate** for a predicate `P` if `∃` finite datum `D` such that every `(E,T)∈K` realizing `D` satisfies `P`.

**Theorem 5 (no finite positive certificate for `CofAcc` or `¬CofAcc`).** [D]
1. In the class of all rooted families (finite or infinite), no finite positive datum forces `CofAcc`: any datum `D=(E_0,T_0)` is realized by the rooted finite completion `(E_0,P(E_0))` (or `(E_0,T_0∪{∅})`), and a finite set has no infinite strictly increasing chain.
2. Even in the class of **infinite closed rooted** families, no finite positive datum `D=(E_0,T_0)` forces `CofAcc` and none forces `¬CofAcc`. In fact for every `D` there exist closed rooted infinite families `F_chain(D)`, `F_incomp(D)` both realizing `D`, with `CofAcc` true in `F_chain(D)` and false in `F_incomp(D)`.

*Proof.* Fix `D=(E_0,T_0)` (assume consistent, i.e. `T_0⊆2^{E_0}`; if `T_0` is a list, duplicate removal harmless).
**(Free `CofAcc` completion `F_chain(D)`.)** Let `E=E_0 ⊔ {c_n:n∈ω}` and set
`T = P(E_0) ∪ { E_0∪{c_0,…,c_{n-1}} : n<ω } ∪ {E}` (with `n=0` giving `E_0`).
Then `T_0⊆P(E_0)⊆T`, so `D` is realized. `∅∈T` (rooted); `E∈T`. The sequence `h_n=E_0∪{c_0,…,c_{n-1}}` is strictly increasing in `T` and `⋃_n h_n=E`, so `CofAcc_T` holds.
`T` is closed in `2^E`: let a net `(x_i)` in `T` converge to `x`. If `x` contains all `c_j`, then since any `P(E_0)`-member has no `c_j` and any `h_n` has only finitely many `c_j`, the net is eventually among the `h_n` with `n→∞` (or already `E`), and each `e∈E_0` is eventually `1` (all `h_n` contain `E_0`), so `x=E∈T`. If `x` omits some `c_j`, then eventually `x_i(c_j)=0`; the members of `T` omitting `c_j` are `P(E_0)` and `{h_n:n≤j}` — a finite set because `E_0` is finite (`h_n=E_0∪{c_0,…,c_{n-1}}`); so the net is eventually in a finite discrete set, and its limit is that member `∈T`. Hence `T` closed.
**(Free `¬CofAcc` completion `F_incomp(D)`.)** Let `E=E_0 ⊔ A` with `A≅ω`, and let `T_A={∅,A}∪{A_n:n∈ω}` be the O2 family on `A` (closed by O2(1)). Set `T=P(E_0) ∪ T_A` (all sets are subsets of one of the two disjoint blocks; identify them with masks over `E`). Then `T_0⊆P(E_0)⊆T`, so `D` is realized; `∅∈T`, `E` infinite. `T` is closed: a convergent net in `T` has, on the `E_0`-coordinates, a limit which is either the limit of a net in the finite discrete `P(E_0)` (a member of `P(E_0)`) or `∅` (if eventually elements of `T_A` and no `E_0` bits appear); on the `A`-coordinates, either `A` or a member of `T_A` (by O2 closedness) or `∅`; a mixed nonempty limit meeting both blocks cannot occur because `E_0`-bits are `0` on `T_A` and `A`-bits are `0` on `P(E_0)`, and eventually-`0`/eventually-`1` convergence forces one block's coordinates to vanish. More formally, for each coordinate the eventual value is fixed; if the limit has some `e∈E_0` and some `a∈A` both `1`, then cofinally terms have `e=1` (forcing terms in `P(E_0)` eventually) and cofinally terms have `a=1` (forcing terms in `T_A` eventually), contradiction. So the limit is a subset of one block and belongs to `T`.
`¬CofAcc_T`: any strict chain in `T=P(E_0)∪T_A` cannot mix a nonempty subset of `E_0` with a nonempty subset of `A` (no member meets both blocks; consecutive members of a chain are subsets of one another, and the only common subset of the two blocks is `∅`). Hence an infinite strict chain would have to lie (up to `∅`) either in the finite lattice `P(E_0)` or in `T_A`; the former has no infinite chain, the latter has no `ω`-chain by O2(3). If `E_0=∅` then `T=T_A` directly. Thus `¬CofAcc_T`. `∎`

**Corollary 5.1.** [D] In the finite-datum topology (positive information only), `CofAcc` is neither open nor closed; indeed every finite positive datum has both a closed infinite model with `CofAcc` and one without. Consequently:
- No **positive finite theorem** of the form “finite datum `D` ⇒ `CofAcc`” exists.
- What survives positively are *global-axiom* theorems with an unbounded witness (Thms 1–3: `CofScheme`, or FPA+PD, or SC+PP), whose hypotheses quantify over all finite subsets or all sequences and are not finite data.
- Effective versions of those global-axiom theorems yield computable witnesses (Cor. 2.2), hence preprogrammed towers.

**Lab check [E].** `all_finite_datums(2)` enumerates all `22` finite datums `(E_0,T_0)` with `|E_0|≤2` (`2+4+16`). For every one, the rooted finite completion `(E_0,P(E_0))` (or `(E_0,T_0∪{∅})`) has no infinite chain; note that `(E_0,T_0)` itself need not be rooted if `∅∉T_0`, which is why the rooted completion is used in Theorem 5(1). The chain completion window (events `E_0⊔{c_0,…,c_4}`, `T=P(E_0)∪chain∪{E}`) realizes `T_0`, has a strict chain reaching the window top; the incomparable completion window (events `E_0⊔A`, `M=16`) realizes `T_0`, has no member meeting both blocks, and its longest strict chain has 3 elements. All 22 checks pass. The infinite closedness and the absence of a global `ω`-chain in `F_incomp` are symbolic (proof above); the windows verify realization and comparability only.

**Remark (negative information).** If a finite datum is allowed negative membership/membership-exclusion statements on `E_0`, the two completions can be adjusted by deleting the (finitely many) forbidden subsets from `P(E_0)`; the same case analysis for closedness applies because the `E_0`-part is finite discrete and no mixed limits meet both blocks. We did not machine-check this refinement; it is recorded as a routine extension of the proof. The core statement (positive data) is exact as proved.

---

## 4. Separating preprogrammed towers from “innovation”: the `Π⁰₁` resolution and its limits

### 4.1 The positive finite-program construction

We first state the arithmetic facts read this pass.

**Fact A (Martin-Löf tests; Cholak [P]).** A Martin-Löf test is a computable sequence of `Σ⁰₁` classes `{V_i}` with `μ(V_i)≤2^{-i}` (Def. 31, p. 8); `X` is `1-random`/Martin-Löf random iff `X∉⋂_i V_i` for every test (Def. 32, p. 8); a universal test `{U_i}` exists with `⋂V_i⊆⋂U_i` for every test `{V_i}` (Thm 34, p. 9).

**Fact B (bounded-deficiency classes are `Π⁰₁` and consist of randoms; Cholak [P], Downey [P]).** Theorem 81 (Schnorr), Cholak pp. 22–23: `X` is `1-random iff ∃c ∀n K(X↾n)≥n−c`. Cholak §9 p. 24: “The set of 1-randoms is a `Σ⁰₂` class of measure 1. If `⋂U_c` is a universal ML test, then `⋃\bar U_c` is `Σ⁰₂` and so `\bar U_c` is a `Π⁰₁` class of 1-randoms. In fact, if we let `P_k={A:∀n(K(A↾n)≥n−k)}= {A:∀n∀s(K_s(A↾n)≥n−k)}`, then `P_k` is a `Π⁰₁` class of 1-randoms with explicit definitions.” Downey, Definition 3.2 p. 24 (Levin–Schnorr–Chaitin random: `∀n K(A↾n)≥n−O(1)`), Theorem 3.4 p. 24 (Schnorr: LC-random iff Martin-Löf random), and p. 25: “`R=⋃_c R_c` where `R_c={A:∀n(K(A↾n)≥n−c)}` is the `Σ⁰₂` class of all Martin-Löf random reals. From some `c` onwards, the classes `R_c` are nonempty `Π⁰₁` classes of reals.” (Also Thm 3.1 p. 23 universal tests.) Each `R_c` is contained in MLR: if `A∈R_c` then `A` is LC-random, hence Martin-Löf random by Schnorr's theorem. For large `c`, `R_c` is nonempty (indeed `μ(R_c)↑μ(MLR)=1`, since the `R_c` increase with `c` and each is closed).

**Theorem 6 (positive finite-program realization of conflict-robust incompressible accumulation).** [D] Fix `c` with `R_c≠∅` as in Fact B, and let `T_c` be a **computable** binary tree with `[T_c]=R_c` (Patey [P]: every `Π⁰₁` class is the path set of a computable binary tree). `T_c` need not be pruned — indeed part 5 shows it cannot be computably pruned. One explicit computable tree is `T_c={σ: ∀n≤|σ| ∀s≤|σ| (K_s(σ↾n)≥n−c)}` (Cholak's stage form, p. 24): if `X∉R_c`, some `n,s_0` violates the bound and every sufficiently long prefix of `X` is excluded; the lab's `rk_tree` toy check illustrates the syntax of such closed prefix trees with a toy `K` (not the stage bound). Let `E_{R_c}` be the rooted tree event structure on `T_c`: events are nodes `σ∈T_c`; `σb` is enabled by `{σ}` iff `σb∈T_c`; incomparable nodes conflict; configurations are finite root-to-node chains; infinite maximal configurations are in bijection with `[T_c]=R_c`; finite dead-end nodes are maximal finite configurations. Give the branch `p∈R_c` the progressive chain `A_n(p)` whose module at stage `n` is the causal past of `p↾n` together with `n` output ports carrying `p↾n`, in the growing-interface static-port class of W5 T15 §3 (EP1–EP3, decidable `~`, infinite type set). Then:
1. `E_{R_c}` is **effectively presentable** (`T_c` is computable; enabling/conflict are decidable; the port tables are finite and canonical).
2. For every `p∈R_c`, the trace code `e(τ(A_n(p)))` computes `p↾n`; hence `K(e(τ(A_0))#…#e(τ(A_n))) ≥ K(p↾n)−O(1) ≥ n−c−O(1)` and `ι_p(A(p)) ≥ 1`.
3. Every `p∈R_c` is Martin-Löf random (Fact B), hence noncomputable; therefore **no cofinal chain is computable** (`NoCompCof`), `Pre` fails, and `MLR-cof` holds. (A branch-relative cofinal chain in an infinite maximal history `p` uses configurations of unbounded prefix length and its port-table types therefore compute `p`; finite dead-end histories are excluded by `Max_∞`.)
4. `Max_∞(E_{R_c})=R_c≠∅` and every infinite maximal history admits the positive-rate chain `A(p)`; hence **`GA^{∀∞∃}(E_{R_c})` and `NGA^{∀∞∃}(E_{R_c})` both hold**, with no external stream and a finite program presentation.
5. **Dead ends are unavoidable.** Any computable *pruned* binary tree has a computable path (at each node choose the least child in the tree; pruned means every child in the tree is extendible). Since no `p∈R_c` is computable, every computable tree with path set `R_c` has dead-end nodes (finite maximal configurations). Hence the quantifier `∀∞∃` over infinite maximal histories (T15) is essential: an unqualified `GA` over *all* maximal configurations fails at finite dead ends. (This is the W5 T15 caveat, made exact here.)

*Proof.* (1) `R_c` is Π⁰₁ by Fact B, hence `[T]=R_c` for a computable tree `T` (Patey, Π⁰₁ characterisations). (2) From the canonical finite port table of `A_n(p)` one decodes `p↾n` (the construction of W5 T15 Thm S2(2)/T15 §3); a prefix-free description of the concatenated code yields a description of `p↾n` with `O(1)` overhead, so `K(p↾n)≤K(T_n)+O(1)`. `p∈R_c` gives `K(p↾n)≥n−c`. (3) `A_n(p)` types are distinct because the port count grows; `R_c⊆MLR` by Fact B; ML-randoms are noncomputable (if `p` computable then `K(p↾n)≤O(log n)`, contradicting `K(p↾n)≥n−c`). A branch-relative cofinal chain inside an infinite maximal history `p∈R_c` has unbounded prefix configurations, and its port-table types therefore compute `p`; hence its trace is noncomputable. (4) Immediate from (2)–(3) and the definitions of `Max_∞`, `Ch`, `GA^{∀∞∃}`, `NGA^{∀∞∃}`. (5) As stated; a pruned computable tree gives a computable path by primitive recursion (decide `σ0∈T`; if yes take 0 else take 1, which is in `T` by prunedness). `∎`

**Correction / resolution of W5 T15 O-T15-1 and W5 T3 §4.1(4).** The question “can a nonempty `Π⁰₁` class consist only of sequences of positive Kolmogorov rate?” has the affirmative answer `R_c` (indeed every member has `K(X↾n)≥n−c`, rate `≥1`); `MLR` itself is `Σ⁰₂` (not `Π⁰₁`), but each bounded-deficiency level `R_c` is `Π⁰₁` and contained in MLR. Consequently a finite-program-presented rooted configuration structure satisfies `GA^{∀∞∃}` with no external stream, and hence `NGA^{∀∞∃}` as well. This closes the open question **at the level of finite-program presentation of a rooted configuration structure** (the carrier of W5 T15's `E_T` architecture), with the dead-end/`Max_∞` caveat made explicit. The compilation of `E_{R_c}` to a fixed finite uniform local-rule table (ULRF) is inherited only via W5 T2 C2/C3's universal-simulation architecture and is **not** constructed or verified here; the claim is for computable rooted configuration structures. [D]/[O]

### 4.2 Separation table (no scalar proxy)

Let `Pre` = some branch-relative cofinal chain `A∈CoCh(F)` has a pointed effective presentation (computable type-code sequence); `NoCompCof` = every `A∈CoCh(F)` has noncomputable type-code trace; `EffPres` = fabric has a finite program presentation; `MLR-cof` = every `A∈CoCh(F)` has Martin-Löf random trace real; `W8` = oracle tower (deterministic chain with noncomputable type stream supplied by an oracle, W5 T3 §4). Consistency: `Pre ⇒ ¬NoCompCof`, `MLR-cof ⇒ NoCompCof`, and `NoCompCof ⇒ ¬Pre`.

| fabric | `EffPres` | `Pre` (computable branch-relative cofinal witness) | `NoCompCof` | `MLR-cof` | external stream |
|---|---|---|---|---|---|
| `W7` preprogrammed tower | yes | yes | no | no | no |
| `C4` free binary tree | yes | yes (`0^ω` branch) | no | no (but some branches ML-random) | no |
| `E_T` Kleene tree | yes | no | yes | not claimed (branches noncomputable; rate may be 0) | no |
| `E_{R_c}` of Thm 6 | yes | no | yes | **yes** | no |
| `W8` oracle chain | no (rule depends on oracle) | no | yes | depends on oracle | yes |

**Theorem 8 (separation; finite observation vs finite rule).** [D]
- **(S1) Preprogramming exclusion.** `NoCompCof` excludes all preprogrammed towers: `Pre ⇒ ¬NoCompCof`. `E_{R_c}` therefore excludes every preprogrammed cofinal witness: no cofinal chain is computable, indeed every cofinal trace is Martin-Löf random.
- **(S2) `EffPres` does not imply `Pre`.** The Kleene-tree fabric `E_T` (W5 T15 Thm S2(2), Bauer Thm 3.5 [P→]) and `E_{R_c}` are computably presentable (`EffPres`) with no computable path (`¬Pre`). Thus finite *presentation* of a fabric is not preprogramming of a history.
- **(S3) `NoCompCof` does not imply `EffPres`.** The oracle chain `W8` has a unique noncomputable cofinal chain (`NoCompCof`) but its rule/types depend on an oracle, so it is not effectively presentable. Thus `NoCompCof` alone cannot distinguish a finite description forcing noncomputability from supplied noncomputable data; `EffPres ∧ NoCompCof` does exclude the supplied-oracle deterministic case.
- **(S4) Finite program ≠ finite observation certificate.** `EffPres ∧ NoCompCof` is satisfiable with no external stream (`E_T`, `E_{R_c}`). Yet no finite *type-prefix observation* can certify `NoCompCof`: by W5 T1 Thm 1 / T15 Thm G2(1), every nonempty finite type-prefix cylinder contains a computable (preprogrammed) trace; appending fresh effective types to any finite prefix yields a computable trace realized by a preprogrammed tower. Hence no nonempty trace-cylinder-open predicate can force every cofinal trace to be noncomputable (or ML-random): every nonempty cylinder contains a computable trace. The relevant finite object is a **rule code** (finite program) whose path space is restricted by a `Π⁰₁` closedness condition, not a finite local observation.
- **(S5) No generativity criterion is claimed.** `GA^{∀∞∃}`, `NGA^{∀∞∃}`, and even `MLR-cof` are satisfied by `E_{R_c}`, a tree whose type at stage `n` is just the branch prefix `p↾n`: `n` fresh port bits with no relational content beyond the prefix order. The predicate is satisfied by incompressibility of that raw bit stream. This is exactly the “endlessly noisy” behaviour `DIRECTION.md` warns against (“avoid defining complex organization by a single scalar that rewards static or endlessly noisy behaviour”). Therefore these predicates must not be presented as criteria of organized generativity; they are *necessary* exclusions of preprogrammed cofinal witnesses (when `NoCompCof` is imposed) and are insufficient for organization. In particular the positive answer to O-T15-1 closes a recursion-theoretic question but does **not** supply a generativity criterion, and we do not claim one.

**Remark (rate is a corollary, not the separation).** `K(X↾n)≥n−c` implies `ι≥1`, so `E_{R_c}` also satisfies the scalar corollary `GA^{∀∞∃}`. But the separation above uses the qualitative property `MLR-cof` (avoidance of every effective null test), not a threshold scalar; the rate computation only shows the quantitative consequence. The free-noise caveat applies to both.

---

## 5. Exact quantifier ledger and what survives of finite combinatorial theorems

**Quantifiers.** Let `ω={0,1,2,…}`; `[E]^{<ω}` finite subsets; `⊊` strict inclusion; `Ch(F,x)` progressive chains in maximal `x`; `t(F,A)` type trace; `ι` as in Def. 1.3.

| Claim | Exact formula / quantifier | Hypotheses | Status |
|---|---|---|---|
| `CofAcc_T` | `∃(h_n)_{n∈ω} [∀n(h_n∈T ∧ h_n⊊h_{n+1}) ∧ ⋃_n h_n=E]` | none | [D] |
| `CofScheme_T` | `∃S⊆T [S≠∅ ∧ E∉S ∧ (∀x,y∈S ∃z∈S: x∪y⊆z) ∧ ⋃S=E ∧ S countable]` | none | [D] |
| Thm 1 | `CofAcc_T ⇔ CofScheme_T` | none | [D] |
| Thm 2 | `(|E|=ℵ_0) ⇒ ((FPA) ∧ (PD) ⇒ CofAcc_T)` | `E` countably infinite; countable choice | [D] |
| Cor. 2.2 | `(computable FPA+PD or computable FG+FU, + EP1–EP3+ED) ⇒ ∃ computable cofinal chain ⇒ Pre ∧ ¬NoCompCof` | effective presentation | [D] |
| Thm 3 | `(|E|=ℵ_0 ∧ T≠∅ ∧ SC ∧ PP) ⇒ CofAcc_T` | `E` countably infinite; DC+CC | [D] |
| Cor. 3.1 | `(|E|=ℵ_0 ∧ T closed ∧ T≠∅ ∧ PP) ⇒ CofAcc_T` | closedness ⇒ SC | [D] |
| Thm 5 | `¬∃D ∀(E,T)⊇D CofAcc_T` and `¬∃D ∀(E,T)⊇D ¬CofAcc_T` (even closed rooted infinite; `D=(E_0,T_0)` finite positive) | finite positive datum | [D]; 22 small datums [E] |
| Thm 6 | `∃c>0 ∃ computable tree T_c: [T_c]=R_c ⊆ MLR ∧ ∀p∈[T_c] ∀n K(p↾n)≥n−c`; with port-table types: `EffPres ∧ Max_∞≠∅ ∧ ∀x∈Max_∞ ∃A∈Ch(F,x) with ι(A)≥1 ⇒ GA^{∀∞∃} ∧ NGA^{∀∞∃} ∧ NoCompCof ∧ MLR-cof` | Schnorr + `R_c` `Π⁰₁` (Cholak/Downey); growing-interface class; `Max_∞` domain | [D]; finite syntax toy [E] |
| (dead ends) | no computable pruned tree has `[T]⊆MLR`; hence `∀` over all maximal configurations fails at finite dead ends | classical | [D] |
| Thm 8(a) | every nonempty trace cylinder `[s]` contains a computable trace ⇒ no trace-cylinder-open `P` implies `NoCompCof` | W5 T1 Thm 1/T15 G2; fresh effective types | [D] from W5 [P→] |
| Thm 8(b) | finite rule code can force `NoCompCof` (`E_T`, `E_{R_c}`) and `MLR-cof` (`E_{R_c}`) while `EffPres` | `Π⁰₁` tree `R_c`, computable presentation | [D] |

**What survives positively.**
1. **Exact characterization** `CofAcc_T ⇔ CofScheme_T` (unbounded witness format).
2. **Two constructive global-axiom theorems** (Thm 2 with FPA+PD; Thm 3/Cor. 3.1 with SC+PP or closedness+PP), both requiring countability/cofinality and either directedness or proper progressiveness — all global hypotheses, no finite certificate.
3. **Sharp closed obstructions** O2 (incomparability/PD), O3 (uncountable cofinality), E7 (jump/FPA), P_fin/O5 (non-closure and PD-not-necessary).
4. **No finite positive certificate** for `CofAcc` or its negation (Thm 5), complementing W5 T12's negative-existential finite witnesses: the negative existential side is finitely witnessed on closed classes; the positive side is not finitely witnessed even by finite data over closed infinite classes, and its effective versions are preprogrammed.
5. **Positive finite-program existence of incompressible conflict-robust accumulation** (Thm 6): `R_c` resolves W5 O-T15-1 affirmatively for `GA^{∀∞∃}` at finite-program event-structure level; but the witness is free noise, so this is a boundary about trace complexity, not organization.

**What does not survive / is refuted or corrected.**
- Any reading of W5 T15 O-T15-1 as an obstruction: it has an affirmative answer via the standard `R_c` classes (correcting the open status; the equivalent “nonempty Π⁰₁ all positive rate” class is `R_c`, not `MLR`, which is `Σ⁰₂`).
- Any reading of `E∈T` or closedness alone as sufficient for `CofAcc` (E7, O2, O3).
- Any claim that PD is necessary (O5), or that closedness/`E∈T` is necessary (P_fin).
- Any claim that a positive finite *observation* certificate can exclude preprogramming (trace density; Thm 8).
- Any claim that `NGA^{∀∞∃}`, `GA^{∀∞∃}`, or `MLR-cof` is a criterion of organized generativity (free-noise witness `E_{R_c}`).

---

## 6. Failures, limits, open problems

1. **No organization criterion.** The central unresolved item is constructive: none of the trace-complexity predicates measures *organized* accumulation (interacting/functional structure, repair closure, functional dependence among successive types). `E_{R_c}` satisfies the strongest available trace predicates while being pure independent-bit branching. A positive theory of organized generativity must define a structural relation on modules/types (e.g. new type functionally determined by, or interacting with, prior structure) and prove a finite-program witness; that is beyond W6-B. [O]
2. **ULRF compilation.** Thm 6 is proved for rooted configuration structures with computable trees and the growing-interface port-table type class. A fixed finite uniform local-rule table realizing `E_{R_c}` requires the W5 T2 C2/C3 universal-simulation architecture; no hand-enumerated rule or verified ULRF is supplied here. [O]
3. **Dead ends and quantifier domain.** `GA^{∀∞∃}` (over infinite maximal histories) holds for `E_{R_c}`; `GA` over *all* maximal configurations (including finite dead ends) fails, and dead ends are provably unavoidable in any computable tree presentation of `R_c` (Thm 6(5)). The uniform-rule analog may have additional finite maximal configurations (halting computations); the same domain restriction is required. [D]
4. **Choice strength.** Thm 1 uses countable choice; Thm 2 uses countable choice; Thm 3 uses DC+CC and the fact that countable limit ordinals have cofinality ω. No choice-free or reverse-mathematical strength is claimed. [O]
5. **Finite windows mask cofinal obstructions.** Exact lab windows are diagnostics only: P_fin's window chain reaches the window top though the global union `ω∉C`; O2's small window creates spurious truncation inclusions `A_1⊂A_3`; O3 (`ω_1`) has no finite window representation at all. All such artifacts are recorded in `results.json` and the note. [E]
6. **Negative finite-data refinement not machine-checked.** Thm 5 proof is for positive finite data; the extension to finite negative membership constraints on `E_0` is sketched but not enumerated in the lab. [O]
7. **Compute base / coding dependence.** `GA`/`NGA`/`MLR-cof` depend on the declared computable type encoding and `K` machine (up to `O(1)`; ML-randomness invariant under computable recoding of bits up to a constant, W5 T15 EP4). The qualitative `NoCompCof` is invariant under effective recoding but not encoding-free in a stronger sense. [O]
8. **What would redirect.** A structural notion of cofinal accumulation of *organization* (e.g. a chain `A_n` whose types/relations are generated by successive **interaction/repair** constraints, not free bits) with a finite-program witness and an obstruction theorem excluding preprogrammed and free-noise towers. This is the natural next objective suggested by the W6-B boundary. [O]

---

## 7. Evidence ledger

**Fetched and read this pass [P].**
- **Peter Cholak, *Lectures on Effective Randomness*** (Notre Dame, fall 2006, 66 pp.), `https://academicweb.nd.edu/~cholak/papers/topics1.pdf`. Verified: Def. 31 p. 8 (Martin-Löf test, `μ(V_i)≤2^{-i}`); Def. 32 p. 8 (`1-random` iff avoids `⋂V_i` for every test); Thm 34 p. 9 (universal test); §9 p. 24: MLR is `Σ⁰₂` of measure 1, `\bar U_c` is a `Π⁰₁` class of 1-randoms, and `P_k={A:∀n(K(A↾n)≥n−k)}` is a `Π⁰₁` class of 1-randoms; Thm 81 pp. 22–23 (Schnorr: 1-random iff LC-random). Note: the sentence on p. 9 about `⋃U_i` “contains all and only the 1-random reals” is not used; we use only Def. 31–32, Thm 34, §9 p. 24 and Thm 81.
- **Rod Downey, *Five Lectures on Algorithmic Randomness*** (IMS NUS, 26 June 2006, 91 pp.), `https://homepages.ecs.vuw.ac.nz/~downey/publications/Singapore.pdf`. Verified: Definition 3.2 p. 24 (Levin–Schnorr–Chaitin randomness `∀n K(A↾n)≥n−O(1)`); Theorem 3.4 (Schnorr) p. 24 (LC-random ⇔ Martin-Löf random); p. 25: `R=⋃_c R_c`, `R_c={A:∀n(K(A↾n)≥n−c)}` is `Σ⁰₂` and from some `c` onwards the `R_c` are nonempty `Π⁰₁` classes; Theorem 3.1 p. 23 (universal test); Theorem 3.5 p. 25 (low randoms, context only).
- **Ludovic Patey, *Computability Theory* lecture notes, `Π⁰₁` classes / computable members**, `https://learning.ludovicpatey.com/courses/pi01-classes/computable-members/`. Verified: Prop. 3.1 (Kreisel basis), Prop. 3.4 (isolated points computable), Cor. 3.6 (countable nonempty `Π⁰₁` has computable member; otherwise perfect, continuum), Thm 3.7 (`DNC_2` nonempty `Π⁰₁` with no computable member), Exercise 3.9 (`Σ⁰₃` index set), and the course's `Π⁰₁` characterizations (`Π⁰₁ = [T]` for computable tree). Used for the Kleene/DNC₂ alternative and the no-computable-member landscape; Thm 6 uses the characterisation `R_c=[T_c]` for a computable tree.
- **Ludovic Patey, *Π⁰₁ classes and PA degrees* cheat sheet**, `https://www.ludovicpatey.com/media/cheat-sheets/trees.pdf`. Verified: `Π⁰₁` class `P=[T]` for a computable binary tree; closure under finite unions and uniform countable intersections; König's lemma statement. (Used only as a compact cross-check of the `Π⁰₁` tree characterisation; the primary definitions are in the course notes.)
- **Conidis, *Effective packing dimension of Π⁰₁-classes*** (`https://www.math.csi.cuny.edu/~conidis/papers/CONIDIS_EPD.pdf`) was fetched and read but is **not** load-bearing; only context on `Π⁰₁` classes and effective dimension.

**Prior internal evidence reused [P→] (not re-fetched).**
- W5 T12 `T12_dynamic_cofinal_obstructions.md` and R13: definitions of history presheaf, `Live_T`, `Dead_C`, `Sterile_T`, Max-branching, repair, `CofHist_T`, `CofAcc_G`, E7/E8/P_fin dichotomy; negative finite-witness theorems; `2^E` compactness/BPI and Cowen; Abramsky–Jung Def. 2.2.1 p. 18/2.2.6 p. 19 (way-below/compact).
- W5 T3 `T3_conflict_generativity_boundary.md`: `S1–S5` semantics, `C4`, `GA/NGA`, `Max_∞`, `T_prog`, Kleene-tree boundary, Theorems 3.1–3.2, 4.1, §4.1(4) open question.
- W5 T15 `T15_generativity_semantics_presentability.md`: EP1–EP3/ED, Thm EP2, Thm S1/S2, Thm G1–G3 (EEP/density), O-T15-1 open question, dead-end caveat.
- W5 T1/T2 (via T15's verified ledger): trace density, `K(T_n)=O(log n)` for effectively presented chains, `C4` and `E_T` architecture.
- Bauer, *König's Lemma and Kleene Tree*, Thm 3.5 p. 7 (Kleene tree), Lemma 2.1 p. 2 (König) — verified in W5 T3/T15; not re-fetched.
- Abramsky–Jung, *Domain Theory*, Def. 2.2.1 p. 18 (way-below), Def. 2.2.6 p. 19 — verified in W5 T12; not re-fetched.

**Search leads only [S] (not load-bearing).**
- Adams, Zenil et al., “Formal Definitions of Unbounded Evolution and Innovation Reveal Universal Mechanisms for Open-Ended Evolution in Dynamical Systems,” *Scientific Reports* 7 (2017), DOI `10.1038/s41598-017-00810-8` (`https://www.nature.com/articles/s41598-017-00810-8`): abstract/search-level context; not used for any theorem.
- Banzhaf et al., “Defining and simulating open-ended novelty: requirements, guidelines, and challenges” (2016), `https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf`: search-level context on novelty measures being representation-relative; not used.
- Domain-theory search cross-check (`Abramsky–Jung` way-below definition; Jung habilitation p. 47 on compact top not implying countable basis): only terminology context; our proofs do not use these results.

**No novelty claim** is made for `Π⁰₁` classes, the universal Martin-Löf test, Schnorr's theorem, `R_c`, Kleene's tree, DNC₂, König's lemma, compactness/BPI, countable directed cofinal families, or domain-theoretic way-below. Candidate contributions of this lane: the `CofAcc ⇔ CofScheme` characterization and Thms 2–3 constructive criteria; obstructions O2/O3; the finite-datum no-certificate theorem (Thm 5); the exact separation table `Pre/NoCompCof/EffPres/MLR-cof`; and the explicit resolution of W5 O-T15-1 via `R_c` together with the free-noise boundary showing trace predicates are not organization criteria.

---

## 8. Local validation and exact commands

All finite claims are in `experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/results.json`, deterministically regenerated.

Commands run (from repo root / lab dir):
```bash
cd experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation
python3 w6b_cofinal.py
python3 -m unittest discover -s tests -v
```

Results (this pass):
- `w6b_cofinal.py`: `all_checks_pass: True`; `results.json` SHA-256 `c58a85cb37dc80402aafb8f423ecfaf39dc35c5bd076d174b5a15053ae44222e` (`results.json.sha256`).
- `tests/test_w6b.py`: **10 unittest methods**, all `ok` (independent recomputation of O2 window/N=48 K=6 pairwise incomparability 15/15, FPA on `2^{[0,4]}`, longest chain 3; small-window minimal forbidden patterns 19 = 13 of size 2 + 6 of size 3; E7; P_fin; all 22 finite datums with both window completions; toy Kraft `255/256` and toy `R_c`-syntax tree with dead-node behavior k=0 size 119/56 leaves vs k≥4 size 127/64; separation consistency; producer determinism and hash).
- No other files changed; no staged files; no commit.

**Boundary artifacts recorded in lab.** P_fin window chain reaches window top (global union failure invisible); O2 small window N=6,K=4 has spurious inclusion `A_1⊂A_3` due to truncation, avoided at N=48,K=6 with pairwise incomparability; toy `R_c` tree at k=0..3 has dead nodes (prefixes with no leaf extension), illustrating Thm 6(5)'s dead-end phenomenon; toy K is not Kolmogorov complexity.

---

## 9. Manifest

**Created (new Wave-6 files only):**
- `notes/computation_as_spacetime/wave6/W6-B_cofinal_accumulation.md` (this file).
- `experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/w6b_cofinal.py`
- `experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/tests/test_w6b.py`
- `experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/results.json`
- `experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/results.json.sha256`
- `experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/README.md`

**Modified:** no prior file; no commit; no staged files. **Amended 2027-01-02** by the adversarial-review correction pass (finding MEDIUM-10): dated correction block §10 appended; only Theorem 5(1) and the lab-check sentence were corrected in the live text (the lab code `w6b_cofinal.py`/`results.json`/tests were not changed; their finite no-infinite-chain checks are unaffected).

**Residual risks (summary).** (1) Infinite claims are symbolic, not machine-checked; windows can mask cofinal obstructions (flagged). (2) Thm 3 uses DC+CC; Thm 2 uses countable choice; no reverse-mathematical calibration. (3) Thm 6 claim is for computable rooted configuration structures, not a verified fixed ULRF; dead-end/`Max_∞` quantifier is essential. (4) `GA^{∀∞∃}`, `NGA^{∀∞∃}`, `MLR-cof` are trace predicates satisfied by free-noise branching; no organization/generativity criterion is claimed and the free-noise witness shows no such claim follows. (5) Thm 5 handles positive finite data; negative finite constraints are sketched only. (6) Primary source page/line statements from lecture notes were read at the fetches recorded; book-only citations are inherited, not re-verified. (7) MLR `Σ⁰₂` vs `Π⁰₁` distinction: we use `R_c` `Π⁰₁` (Cholak p.24; Downey p.25) and do **not** assert `MLR` is `Π⁰₁`.

---

## 10. Dated correction block (2027-01-02; adversarial review MEDIUM-10)

**Original wording (preserved):**
- Theorem 5(1): “any datum `D=(E_0,T_0)` is realized by the finite family `(E_0,T_0)`, and a finite set has no infinite strictly increasing chain.”
- Lab check: “For every one, the finite completion `(E_0,T_0)` has no infinite chain”.

**Reason.** A finite positive datum `(E_0,T_0)` may have `∅∉T_0`, so `(E_0,T_0)` need not be a rooted family and hence need not belong to the class in Theorem 5(1). The conclusion is unchanged: use the rooted finite completion `(E_0,P(E_0))` (or `(E_0,T_0∪{∅})`), which realizes `D` (since `T_0⊆P(E_0)`), is rooted (`∅∈P(E_0)`), and has no infinite strictly increasing chain because `E_0` is finite. The live Theorem 5(1) and lab-check sentence now use this rooted completion; the lab's finite no-infinite-chain checks and all other results are unaffected.

*End of note.*
