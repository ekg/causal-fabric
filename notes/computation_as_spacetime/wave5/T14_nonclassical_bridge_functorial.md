# Wave-5 T14 — Non-classical bridge beyond tables: functorial common sector, sheaf separation, process generativity, pointer-free impossibility

*Wave-5 theory angle T14. Timeboxed synthesis. No quantum-gravity, geometric, or physical claim is made.*

**Evidence tags.** **[P]** primary text read in this pass (section/equation/page stated); **[P-A]** primary abstract/excerpt only in this pass; **[W4]** result and primary trail read in `wave4/T4_quantum_observer_bridge.md` / `wave4/SYNTHESIS_WAVE4.md` §3, not independently re-fetched in this pass; **[T9]** verified locator inherited from Wave-4 T9; **[D]** definition, theorem, proof or counterexample of this note; **[OPEN]** unresolved. No novelty is claimed for the diagonal embedding, pinching, process matrices, causal nonseparability, the Abramsky–Brandenburger sheaf, or dephasing-covariant channels. The derived contributions here are: the strict symmetric-monoidal isomorphism `Stoch ≅ Q_B` onto a *declared dephasing-covariant common sector* (§1); the two-layer value/order sheaf separation of contextuality from causal nonseparability with four independence witnesses (§2); the finite-resolution + description-length no-go for process-level positive-rate generativity and the exact remaining weak predicate (§3); and the equivariance/common-sector no-go for pointer-free classicalization (§4).

## 0. Orientation record (per `AGENTS.md`)

1. **Conceptual question (`DIRECTION.md`).** Which structures let sustained, generative organization exist, and which non-classical operational theories are compatible with composition, intervention, limited access and persistence? Wave-4 T4 proved that the classical-definite/operator bridge is **table-level and non-canonical**: pinching is not a channel functor, does not land in global classical sections for contextual models, and fails on diagonal processes for three or more parties. T14 asks what remains **beyond tables**: a functor on a declared common sector, a sheaf that keeps contextuality and causal nonseparability distinct, a process-level generativity predicate under an explicit resolution/encoding budget, and an exact statement of the pointer-free impossibility.
2. **Alternatives and assumptions.** Carriers compared: finite classical stochastic processes/combs with fixed lab order and fixed product pointer basis; finite-dimensional CPTP channels/process matrices (OCB); operator-valued context presheaves (Abramsky–Brandenburger; Gogioso–Pinzani) with a set-valued Boolean/support shadow and a convex order-decomposition layer. Declared hypotheses throughout: finite laboratory sets, finite-dimensional local Hilbert spaces, finite outcome alphabets, a supplied lab partition, a supplied maximal abelian (pointer) basis at each laboratory for §1 and §4, and a declared class of definite-order combs for causal separability. Infinite-dimensional/C*-algebraic extensions, non-convex general probabilistic theories, and geometric/physical interpretations are outside the proved statements.
3. **What would count as advance, boundary, failure.** Advance: a genuine functorial isomorphism (not a table retraction) onto a precisely declared common sector; a rigorous separation theorem showing contextuality and causal nonseparability are independent obstructions of different categorical type (set-valued gluing versus convex-hull non-membership); a non-vacuous process-level generativity predicate or an exact no-go; a clean statement of what "pointer-free" can and cannot mean. Boundary: witnesses showing neither obstruction implies the other; a fixed-resolution finite-type theorem; a no-go for positive-rate generativity from finite descriptions. Failure would be claiming a canonical pointer-free bridge, claiming the diagonal sector is a retract of all CPTP, or reading the convex order obstruction as a set-sheaf cohomology class.
4. **Avoiding proxy progress.** No theorem count, test count or scalar certificate is offered as progress. The load-bearing items are the exact categorical status of the common sector, the logical independence of the two non-classical obstructions, the budget/no-go statement for process generativity, and the triviality of the basis-independent intersection. The only finite computations cited are inherited Mermin-square and process-matrix values already checked in Wave 4; no new lab or Lean run was performed in this timebox.
5. **Unresolved and redirection.** A canonical pointer-free bridge is **impossible** in the precise senses of §4; what remains is a basis-relative sector and a context-relative sheaf. A positive-rate process-level generativity predicate is **no-go** for finitely described computable process families under effective presentability; whether a general-layer process analogue of Wave-4 T1's full topological density/trichotomy holds outside the diagonal sector is **[OPEN]**. Whether some non-diagonal common sector (e.g. a fixed maximally entangled resource theory) admits a functorial isomorphism to a classical category is **[OPEN]**.

## 1. A functorial construction on the declared dephasing-covariant common sector

### 1.1 Categories

**D1 (classical stochastic category).** Let `Stoch` be the symmetric monoidal category whose objects are finite sets `n = {1,…,n}` (with `0 = ∅`) and whose morphisms `S: m → n` are row-stochastic matrices `S = (S_{j|i})_{j∈n, i∈m}`, `S_{j|i} ≥ 0`, `∑_j S_{j|i} = 1`. Composition is matrix product; the monoidal product is Cartesian product of index sets with `(S⊗T)_{(j,k)|(i,l)} = S_{j|i} T_{k|l}`; identities are `id_n = (δ_{ij})`.

**D2 (basis-relative quantum sector).** Fix a finite-dimensional Hilbert space `H = C^n` and an orthonormal pointer basis `B = {|b_1⟩,…,|b_n⟩}`. Let `D_B: B(H) → B(H)` be the pinching/dephasing conditional expectation
\[
  D_B(X) = \sum_{i=1}^n |b_i\rangle\langle b_i|\,X\,|b_i\rangle\langle b_i|,
  \qquad
  \mathcal A_B = \operatorname{span}\{|b_i\rangle\langle b_i|\} .
\]
Let `Q_B` be the category with objects `(C^n, B)` for all finite `n` and morphisms the CPTP maps `Φ: B(C^m) → B(C^n)` satisfying
\[
  \Phi = D_B \circ \Phi \circ D_B
\]
(where on the input side `D_B` is the pinching of the input basis), with **identity morphism `D_B`** on object `(C^n,B)` and composition ordinary channel composition. `Q_B` is closed under composition because `D_B Φ D_B = Φ` and `D_B Ψ D_B = Ψ` imply `D_B(ΦΨ)D_B = ΦΨ`; it is symmetric monoidal because `D_{B⊗B'}(Φ⊗Ψ)D_{B⊗B'} = Φ⊗Ψ`.

**D3 (diagonal embedding).** Define on objects `E_B(n) = (C^n,B)` and on stochastic matrices
\[
  E_B(S)(\rho) = \sum_{i=1}^n \langle b_i|\rho|b_i\rangle
                   \sum_{j=1}^n S_{j|i}\,|b_j\rangle\langle b_j|
  \qquad (\rho \in \mathcal D(C^m)).
\]
`E_B(S)` is measure-and-prepare in `B`: measure the input in `B` and prepare `|b_j⟩` with probability `S_{j|i}`.

### 1.2 Theorem 1 (functorial isomorphism onto the common sector). [D]

1. `E_B: Stoch → Q_B` is a strict symmetric monoidal **functor** and a **bijection on morphisms**; its inverse `R_B: Q_B → Stoch` is `R_B(Φ)_{j|i} = ⟨b_j|Φ(|b_i⟩⟨b_i|)|b_j⟩`.
2. Consequently `E_B` is **fully faithful and essentially surjective**, and `R_B ∘ E_B = id_Stoch`, `E_B ∘ R_B = id_{Q_B}`. In particular `E_B` is not a retraction of all CPTP; it is an isomorphism of categories onto the declared sector `Q_B`, whose identity morphisms are the pinchers `D_B`.
3. `Q_B` is exactly the class of CPTP maps that (i) kill all off-diagonal input blocks in the basis `B` and (ii) have output in the diagonal algebra `A_B`; equivalently the CPTP maps commuting with `D_B` on both sides.

*Proof.* (1) `E_B(S)` is CPTP: it is the composition of the CPTP measure-and-prepare map `ρ ↦ ∑_i ⟨b_i|ρ|b_i⟩ |b_i⟩⟨b_i|` with the stochastic matrix `S` acting on the diagonal. It satisfies `D_B E_B(S) D_B = E_B(S)`. Preservation of composition:
\[
  E_B(S_2)\circ E_B(S_1)(\rho)
   = \sum_i \langle b_i|\rho|b_i\rangle \sum_{k,j} S^{(2)}_{j|k} S^{(1)}_{k|i} |b_j\rangle\langle b_j|
   = E_B(S_2 S_1)(\rho).
\]
Moreover `E_B(id_n) = D_B`, which is the identity morphism of `(C^n,B)` in `Q_B`; and `E_B(S_1 ⊗ S_2) = E_B(S_1) ⊗ E_B(S_2)`. (2) For `Φ ∈ Q_B`, `Φ(ρ) = Φ(D_B ρ) = ∑_i ⟨b_i|ρ|b_i⟩ Φ(|b_i⟩⟨b_i|)`, and `D_B Φ D_B = Φ` forces `Φ(|b_i⟩⟨b_i|) = ∑_j R_B(Φ)_{j|i} |b_j⟩⟨b_j|`; hence `Φ = E_B(R_B(Φ))`. Faithfulness is immediate from matrix elements. (3) is the definition of `Q_B`, using `D_B Φ D_B = Φ` to see that off-diagonal input blocks are annihilated and the output is diagonal. ∎

**Corollary 1.1 (definite-order processes/combs). [D]** Replacing `Stoch` by the symmetric monoidal category of classical stochastic combs with a fixed laboratory order and fixed interface cardinalities, and replacing local channels by `Q_B`, the same formulas define a functorial isomorphism between the classical fixed-order comb category and the **diagonal definite-order quantum comb sector**. Link-product composition is preserved because `E_B` preserves ordinary composition and tensor product; the inverse `R_B` acts by diagonal readout at each interface. **Scope.** This is a functorial construction on a *declared* sector—(i) fixed lab order, (ii) fixed product pointer bases, (iii) dephasing-covariant local operations—not a retraction of all process matrices. For two parties every diagonal process is causally separable `[W4; P: OCB arXiv:1105.4464v3 Appendix §.6 Eqs. (28)–(43)]`; for three or more parties the set of diagonal processes is strictly larger than fixed-order classical processes `[W4; P: Baumeler–Wolf arXiv:1507.01714v2 Def. 3, Thms 1–3]`, so restricting to fixed order is essential even inside the diagonal layer.

### 1.3 What fails beyond the sector (inherited, restated exactly)

**Theorem 2 (no pointer-adequate functorial retraction; W4 T4 Theorem 2). [W4]** There is no functor `R: CPTP_2 → Stoch_2` with (a) `R(E_B(f)) = f` for every stochastic `f` and (b) pointer adequacy `R(Φ)_{j|i} = ⟨b_j|Φ(|b_i⟩⟨b_i|)|b_j⟩`. *Proof.* Put `H = (X+Z)/√2` in the pointer basis `{|0⟩,|1⟩}`. Pointer adequacy forces `R(H) = U` with all entries `1/2`, so `U² = U`; functoriality and `H² = I` give `R(I_2) = R(H²) = U² = U`, while (a) gives `R(I_2) = I_2 ≠ U`. ∎

**Corollary 2.1. [D]** No functor `R` as in Theorem 2 can have a domain containing both `E_B(Stoch_2)` and the Hadamard channel; hence the functorial sector of Theorem 1 cannot be enlarged to a functorial retraction of the full channel category. `Q_B` is a proper common sector, not a universal quotient. The same obstruction lifts to definite-order combs by inserting `H` and `H² = I` in a fixed causal slot.

## 2. A two-layer sheaf separation of contextuality from causal nonseparability

### 2.1 Site and the value layer

**D4 (context site).** Let `𝒮` be a finite site whose objects are contexts `U` (finite sets of jointly compatible local instruments/effects, or process fragments) with restriction maps to subcontexts; a cover `{U_α}` of a scenario `Σ` is a finite family of contexts whose overlaps agree on shared observables. A **section** over `U` is a local assignment of outcome/effect data (or operator-valued local data) satisfying the local operational constraints; a **compatible family** is a family `(s_α ∈ \mathcal V(U_α))` whose restrictions agree on all overlaps; a **global section** is an element of `Γ(\mathcal V)` restricting to the family.

**Definition (value layer `𝒱`).** `𝒱(U)` is the set of local value/support assignments on `U` (the Abramsky–Brandenburger event presheaf and its Boolean/support shadow; alternatively the operator-valued local section presheaf of W4 T4). For an empirical/operator model `M`, `M` is **non-contextual** if every compatible family of local sections glues to a global section `s ∈ Γ(𝒱(M))`; it is **contextual** if some cover has compatible local sections but `Γ(𝒱(M)) = ∅`. `[P-A: Abramsky–Brandenburger arXiv:1102.0264 abstract: "contextuality, and non-locality as a special case, correspond exactly to obstructions to the existence of global sections"; "maximal contextuality ... non-existence of global sections in the support". Locators Thm 8.1 pp. 23–24 (factorizable HV ⇔ global section), Prop. 6.4 p. 20 (maximal contextuality ⇔ CSP unsat), Prop. 3.1 p. 10 (event presheaf is a sheaf) are inherited verified locators from T9 [T9]; not re-read in full this pass.]`

**D5 (order layer `ℳ_W`, convex-valued).** Fix a finite set `V` of laboratories and a process matrix `W ∈ 𝒫(V)` in a declared class (OCB process matrices, or a declared physical-theory generalization). For `U ⊆ V` let `W|_U` be the reduced process obtained by partial trace over `V∖U` (composition with the identity, a CPTP map, at discarded labs; standard reduced-process operation `[W4; P: OCB arXiv:1105.4464v3]`). Let `Comb(U)` be the declared set of definite-order combs on `U`, and define
\[
  \mathcal M_W(U) = \Bigl\{\text{convex decompositions } W|_U = \sum_{k} \lambda_k W_k,\ \lambda_k \ge 0,\ \sum_k \lambda_k = 1,\ W_k \in \mathrm{Comb}(U)\Bigr\},
\]
a convex set of decompositions, with restriction maps given by pushing partial trace through the decomposition. A **global section** of `ℳ_W` is an element of `ℳ_W(V)`, i.e. a convex decomposition of `W` into definite-order combs.

**Definition (causal separability/nonseparability). [W4; P: Araújo et al. arXiv:1506.03776v2 Eq. (22); P: OCB arXiv:1105.4464v3 Eq. (6)]**
\[
  \mathrm{CNS}(W) :\iff \Gamma(\mathcal M_W) = \varnothing
  \quad\Longleftrightarrow\quad
  W \notin \operatorname{conv}\{\mathrm{Comb}(V)\}.
\]
Thus contextuality is **failure of gluing of a set-valued value presheaf**, whereas causal nonseparability is **emptiness of the fiber over `W` of a convex-valued decomposition presheaf**. The two layers live over the same site and the same operator object `W`:

- the operator object `W` always gives a global section of the operator-valued local-section presheaf (it exists globally);
- its **support/Boolean shadow** may have no global section (`CTX`), a set-theoretic gluing obstruction (T4 Theorem 3 Mermin witness);
- its **convex order fiber** may be empty (`CNS`), a convex-hull non-membership condition, while local order fibers on proper subsets are nonempty (`ℳ_W(U) ≠ ∅` for all proper `U` whenever `W` is a reduced process that is locally separable; in particular every single-lab reduced process is trivially a comb).

### 2.2 Theorem 3 (logical independence of the two obstructions). [D]

In the declared class of finite-dimensional process models with a declared comb class and declared context covers:

1. **`CTX` does not imply `CNS`.** Take the single-laboratory (single-party) Mermin-square scenario: six contexts `R_1,R_2,R_3,C_1,C_2,C_3` of three commuting `±1` observables on two qubits (row products `+I,+I,+I`, column products `+I,+I,−I`), with the process `W_0 = I/4` (or any state; Mermin's argument is state-independent) and trivial order on the one laboratory. Local supports `S_U = {s ∈ {±1}³ : ∏ s_i = sign(U)}` are nonempty on every context and agree on overlaps, while `Γ(𝒱(W_0)) = ∅` (product of six constraints gives `1 = −1`) `[W4 T4 Theorem 3; P: Mermin, PRL 65:3374, 1990, Eq. (4)]`. On one laboratory there is no inter-laboratory order to decompose; the only definite-order comb on one laboratory is the single-lab process itself, so `ℳ_{W_0}(V) = {(1,W_0)} ≠ ∅` and `CNS(W_0)` is false. Hence `CTX ∧ ¬CNS`.
2. **`CNS` does not imply `CTX`.** Take a two-laboratory scenario with a **single context**: one fixed local instrument (one binary effect) at each laboratory, and the OCB process `W_{OCB}` with `p_succ = (2+√2)/4 > 3/4` `[W4; P: OCB arXiv:1105.4464v3 Eqs. (2), (8)]`. With one context the value presheaf has a single local section (the Born joint distribution of that context), which is a global section; there is no incompatible pair of contexts, so `CTX` is false (`Γ(𝒱) ≠ ∅`). Yet `W_{OCB}` violates the causal inequality `p_succ ≤ 3/4`, so it is not in the convex hull of causally ordered processes: `CNS(W_{OCB})` is true. The quantum switch gives a second witness with `CNS` true even though it cannot violate any causal inequality `[W4; P: Araújo et al. arXiv:1506.03776v2 Theorem 4, §VI.2]`. Hence `CNS ∧ ¬CTX`.
3. **Neither.** Every diagonal definite-order process `E_B(W_cl)` (Corollary 1.1) has a global value section (a classical definite history/valuation) and a one-term order decomposition `(1, W_cl)`; `¬CTX ∧ ¬CNS`.
4. **Both (on independent subsystems).** Take the tensor product of the Mermin single-lab scenario (`CTX`, `¬CNS`) with the single-context OCB scenario (`CNS`, `¬CTX`) on disjoint subsystems. Any definite-order decomposition of the product process would, by partial trace/conditioning on the Mermin subsystem, yield one for `W_{OCB}`; and any global value section of the product scenario would restrict to one for the Mermin factor. Hence `CTX ∧ CNS`. (This witness is block-wise; it does not assert a single irreducible mechanism generating both.)

*Proof.* (1) is the Mermin product contradiction and the absence of inter-lab order in a one-lab comb. (2) is the definition of causal separability and the OCB value; the single-context support presheaf is always nonempty and glues because a single normalized distribution is a global section. (3) is immediate from the diagonal embedding. (4) uses that both obstructions are preserved under restriction to a tensor factor (partial trace is a positive linear map sending combs to combs; value sections restrict along the factor projection), so a product process lacking one of the two decompositions would inherit a contradiction in that factor. ∎

### 2.3 Why no single set-valued order sheaf can replace the convex layer. [D]

Let `𝒪_W(U)` be the *set* of definite-order comb fragments on `U` (no weights). The global section set `Γ(𝒪)` is either the set of pure definite-order combs (if one requires consistency of a single order across all labs) or, if one takes the disjoint union over all orders, nonempty for every finite lab set. Neither decides `CNS(W)`:

- A pure order section ignores the convex coefficients of `W`; causal separability is a property of the *point* `W` in the convex body `conv(Comb)`, not of the existence of an order label.
- The map from convex combinations to processes, `μ: Δ(Comb(V)) → 𝒫(V)`, has `CNS(W) ⇔ μ^{-1}(W) = ∅`. This is emptiness of a **fiber of a linear map on measures**, not emptiness of the global-section set of a set-valued sheaf. Convex hulls are not preserved by arbitrary inverse limits/pullbacks, so no set-valued sheaf built from order labels alone encodes convex membership.

Thus the accurate separation is: **contextuality = set-sheaf gluing obstruction on the support/value layer; causal nonseparability = convex-fiber emptiness on the order-decomposition layer.** They are independent by Theorem 3. `[Open: a single unified cohomology theory for both is not constructed here; the convex layer is not a sheaf of abelian groups, and no claim is made that Čech `H¹` detects either.]`

**Consistency with W4 T4.** T4 Theorem 1 (pinching retraction on tables, diagonal processes) and Theorem 3 (Mermin pinched data not landing in global classical sections) are the table-level shadows of Theorem 1 and Theorem 3(1) here. No contradiction: the functorial isomorphism of §1 holds only on `Q_B`; the sheaf separation of §2 holds on the full operator layer.

## 3. Process-level generativity: finite-resolution budget and no-go

### 3.1 Budgeted operational types

**D6 (declared operational menu and resolution).** Fix a declared class `𝒫` of finite-dimensional process models (finite labs, finite-dimensional local Hilbert spaces, finite outcome sets, declared instrument menus). An **operational test menu** `T` is a finite set of local instrument profiles; for `W ∈ 𝒫` let `p_W(T) = (p_W(x))_{x∈T}` be the resulting finite family of probability distributions. A **finite-resolution quantizer** `q_k` of resolution `k ∈ N` bits maps each probability vector to a cell of a finite rational grid of mesh `≤ 2^{-k}` (with a fixed computable tie-breaking rule and a computable enumeration of cells). A **k-type** of `W` relative to `T` is `τ_{k,T}(W) = q_k(p_W(T))`. Write `N(k,T)` for the number of possible `k`-types.

**D7 (progressive process chain and trace).** A **process chain** is a sequence `W_0, W_1, …` in `𝒫` together with a declared extension relation `W_n ⊑ W_{n+1}` (e.g. increasing laboratory number, interface dimension, circuit depth, or causal stages) and effective menus `T_n`, resolutions `k_n`. It is **progressively typed** if the `k_n`-types `τ_n = τ_{k_n,T_n}(W_n)` are pairwise distinct. For a declared computable encoding `e` of the grid cells (an acceptable numbering of finite strings), the **trace** is `T_n = e(τ_0)#⋯#e(τ_n)` and its **innovation rate** is
\[
  \iota = \liminf_{n\to\infty} \frac{K_U(T_n)}{n},
\]
with `K_U` prefix Kolmogorov complexity. A **process-level generativity predicate `PGA`** (positive-rate form) holds iff there is a progressively typed chain with `ι > 0`. A **weak process generativity predicate `WPG`** holds iff there is a progressively typed chain with `sup_n K_U(T_n) = ∞` (no rate requirement).

Both definitions are **explicitly budgeted**: the resolution `k_n` and menu `T_n` are part of the data; an encoding `e` and a universal machine `U` are declared. No claim is made that `PGA`/`WPG` are fabric-intrinsic.

### 3.2 Fixed-budget finiteness. [D]

**Theorem 4 (fixed resolution/menu).** For every finite menu `T` and fixed resolution `k`, the type set is finite:
\[
  N(k,T) \le \bigl(\lceil 2^{k+1}\rceil+1\bigr)^{\sum_{x\in T}(|O_x|-1)} < \infty
\]
(if `T` has profiles `x` with outcome alphabets `O_x`), and every sequence of processes contains a repetition of a `k`-type after at most `N(k,T)` steps. Consequently no infinite progressively typed chain exists at fixed `(k,T)`; `PGA` and `WPG` require `k_n` or `|T_n|` (or outcome counts) to grow without bound.

*Proof.* A probability distribution on `O_x` is a point of the `(|O_x|−1)`-simplex; rounding each of its `|O_x|−1` coordinates to a grid of step `2^{-(k+1)}` yields at most `(2^{k+1}+2)^{|O_x|−1}` cells. Multiplying over the finite menu and applying the pigeonhole principle gives the bound and eventual repetition. ∎

This is the exact process-level counterpart of the classical finite-type bound (U1 in W4 T2), and it shows why the *continuum* of quantum probability vectors defeats only the cardinality bound when resolution is allowed to grow, not the finite-resolution statement at fixed budget.

### 3.3 Finite-description no-go. [D]

**Theorem 5 (no positive-rate process generativity for finitely described computable families).** Assume effective presentability: the process chain `(W_n)`, the menus `T_n`, resolutions `k_n`, quantizer `q_k`, encoding `e` and extension relation are computable from a single finite description `σ` of length `L`, so that a fixed universal prefix machine computes the cell sequence `(τ_0,…,τ_n)` on input `(σ,n)`. Then
\[
  K_U(T_n) \le L + 2\log n + O(1)
  \qquad\text{for all } n,
\]
and therefore `liminf_n K_U(T_n)/n = 0`. In particular `PGA` is **false for every finitely described computable process chain**, regardless of Hilbert-space dimension, entanglement, or the uncountability of the state space. More strongly: if `ι > 0`, then the trace `(T_n)` is noncomputable; any realization of `PGA` requires a noncomputable parameter, a noncomputable external stream, or a free nondeterministic branch selection not determined by the finite description (the process-level analogue of the Wave-4 C4 loophole `[W4 T2 §3; W5 T3 §2]`).

*Proof.* The program for `U` consists of `σ` plus a self-delimiting encoding of `n` (`2 log n + O(1)` bits); it simulates the computable chain to stage `n`, computes each `p_{W_m}(T_m)` to resolution `k_m`, applies `q_m`, and outputs `T_n`. The invariance theorem for prefix Kolmogorov complexity gives the bound. A computable sequence has `K(prefix) ≤ L + 2 log n + O(1)`, so `liminf K/n ≤ 0`; positive `ι` impossible. If `ι > 0`, no finite program computes the trace, so the chain's operational data are not computable from `σ` alone. ∎

### 3.4 What remains: weak predicate, exact no-go, and open lift

**Corollary 5.1 (trichotomy at process level). [D]** For finitely described computable process chains:
1. **Fixed finite resolution and finite menu:** only finitely many `k`-types; no unbounded progressive chain (Theorem 4).
2. **Unbounded resolution/menu, finite description, effective presentability:** unbounded type complexity is possible (`sup_n K_U(T_n) = ∞`; `WPG` can be true), but the innovation rate is always `0`; `PGA` is false (Theorem 5).
3. **Positive-rate `PGA`:** possible only with noncomputable/ external data or free selection; it is not certified by, and is not a predicate of, a finite fabric description alone.

**Explicit non-vacuous witness for `WPG`. [D]** One qubit in a basis `B` with a fixed computable irrational rotation `R_θ`, `cos θ = 3/5` (so `θ/π` is irrational by Niven's theorem, and `θ` is computable), with the fixed single-qubit projective menu `{Z}` (one binary effect). The probabilities `p_n = cos²(nθ)` are pairwise distinct and dense in `[0,1]`; using resolutions `k_n = ⌊log₂ n⌋`, the `k_n`-types change at infinitely many stages, so `WPG` holds, while `K_U(T_n) = O(log n + k_n) = O(log n)` has `ι = 0`. The chain is finitely described and computable: it is a *preprogrammed analytic tower*, not positive-rate generativity. Thus `WPG` is non-vacuous but does not separate preprogrammed towers from genuine innovation; `PGA` is the conceptually right rate predicate but is subject to Theorem 5.

**Remark (relation to W4 and the T1 density no-go).** In the diagonal definite-order sector `Q_B`, the classical preprogrammed towers embed via `E_B` and remain dense at every finite resolution in the single-context probability simplex; so Wave-4 T1's trace-level density/clopen no-go transfers to the diagonal sector as a *sector-relative* statement (any finitely witnessed encoding-free predicate on diagonal process traces accepts a preprogrammed tower). In the full general process layer, diagonal processes are **not** dense (Mermin contextuality; causal nonseparability), so the ambient topological density lift of T1 does not transfer as stated. The general-layer analogue (which predicate on general process traces is encoding-free, excludes preprogrammed towers, and is finitely witnessed?) is **[OPEN]**. What is proved here is the budgeted no-go (Theorems 4–5) and the existence of a weak non-vacuous predicate (`WPG`); no claim is made that `PGA` or `WPG` is representation-invariant or fabric-intrinsic.

## 4. Pointer-free and basis-independent impossibility

### 4.1 Three exact obstructions

**Proposition 6 (pinching is determined by a pointer basis). [D]** Let `Π: B(C^d) → B(C^d)` be a CPTP idempotent (`Π² = Π`) with range a maximal abelian von Neumann algebra `A` and `Π(a) = a` for `a ∈ A`. Then `A = A_B` for a unique orthonormal basis `B` (up to phases and permutation), and `Π = D_B` is the pinching conditional expectation in `B`. Its state action is the diagonal distribution `ρ ↦ ∑_i ⟨b_i|ρ|b_i⟩ |b_i⟩⟨b_i|`.

*Proof.* A maximal abelian subalgebra of `M_d` is the commutant of a complete set of `d` mutually orthogonal rank-one projections, hence diagonal in a basis `B` unique up to phases/permutation. A CPTP idempotent with range `A` and fixing `A` is the unique `A`-bimodule conditional expectation (pinching) onto `A`; in the matrix units of `B` it maps `X` to `∑_i |b_i⟩⟨b_i| X |b_i⟩⟨b_i|`. ∎

**Proposition 7 (no nontrivial unitarily equivariant classicalization). [D]** Let `Φ` be a CPTP map from `B(C^d)` into a commutative von Neumann algebra with the covariance property `Φ(UρU†) = UΦ(ρ)U†` for all `U ∈ U(d)` and all states `ρ`. Then `Φ(ρ) = Tr(ρ) I/d` for all `ρ`; the only unitarily covariant classicalization of quantum states is the completely depolarizing (trivial) channel. In particular no nontrivial basis-independent pointer-free classical readout exists.

*Proof.* The range `A = ran Φ` is invariant under conjugation by every `U` (for every `a = Φ(ρ)` and all `U`, `UaU† = Φ(UρU†) ∈ A`). The only `U(d)`-invariant von Neumann subalgebra of `M_d` is `C·I` (the commutant of the irreducible defining representation is scalars). Thus `Φ(ρ) = f(ρ) I`; trace preservation forces `f(ρ) = Tr(ρ)/d`. In particular `Φ` erases all non-scalar distinctions; if no trace preservation is imposed, `f` is a scalar functional. ∎

**Proposition 8 (trivial common sector across pointer bases). [D]**
1. For states, `⋂_{B} A_B = C·I`; the only states diagonal in every basis are the maximally mixed `I/d`.
2. For channels, `⋂_{B} Q_B = {Φ_dep}`, where `Φ_dep(ρ) = Tr(ρ) I/d` is the completely depolarizing channel. Hence there is no nontrivial channel sector that is simultaneously dephasing-covariant in every pointer basis.

*Proof.* (1) A matrix diagonal in every orthonormal basis is scalar. (2) If `D_B Φ D_B = Φ` for every `B`, then `Φ(ρ) ∈ ⋂_B A_B = C·I` for all `ρ` (output is diagonal in every `B`), so `Φ(ρ) = f(ρ) I`; off-diagonal annihilation in every basis forces `f` to depend only on `Tr ρ` and be linear, so `Φ(ρ) = c Tr(ρ) I`; trace preservation gives `c = 1/d`. ∎

### 4.2 Clarification of "pointer-free"

**Corollary 9 (exact sense of the impossibility). [D]**
1. **No canonical pointer-free classicalization.** Any nontrivial classicalization to a commutative algebra selects a maximal abelian subalgebra, i.e. a pointer basis (Proposition 6); a covariant one is trivial (Proposition 7); the common sector over all bases is trivial (Proposition 8). Therefore the Wave-4/5 `E, Π` and `Q_B` are necessarily **basis-relative**; no claim of a canonical pointer-free bridge is made or possible in this operational model.
2. **No contradiction with the functorial result of §1.** `E_B: Stoch ≅ Q_B` is functorial precisely because `Q_B` is basis-relative and excludes all channels not dephasing-covariant; it is not a functor on all of `CPTP` (Theorem 2). Changing `B` conjugates the sector and the functor, but `⋂_B Q_B` is trivial.
3. **What "pointer-free" can mean positively.** A pointer-free analysis is available only as a **context sheaf**: take all measurement contexts (or all maximal abelian algebras/pointer bases) as the site `𝒮` of §2 and assign local classical sections to each; the collection is covariant under basis changes. This does not yield a single global classical process: contextuality is exactly the obstruction to gluing those local sections (`CTX`), and causal nonseparability is the orthogonal convex obstruction on the order layer (`CNS`). Thus the non-existence of a pointer-free *global* classicalization is not a defect of the sheaf construction—it is the sheaf-theoretic content of contextuality.
4. **Operational, not physical.** All statements are about the operational objects (states, channels, process matrices, effects, contexts). No pointer basis is derived from a physical environment, gravitational field, or spacetime; no quantum-gravity reading is asserted.

## 5. What is not claimed; open items

- No canonical or unique choice of pointer basis, lab partition, context cover, comb class, resolution grid, or encoding; all are supplied/declared.
- No claim that `Q_B` is a maximal subcategory of `CPTP` on which some retraction functor exists; the proved statement is that no functorial sector contains both `E_B(Stoch)` and Hadamard, and that `⋂_B Q_B` is trivial.
- No claim that the convex order presheaf is a sheaf of sets or that Čech cohomology detects causal nonseparability; indeed §2.3 argues set-valued order sheaves cannot encode CNS.
- No claim that `PGA`/`WPG` are encoding-free or fabric-intrinsic; Theorem 5 is a relative no-go under effective presentability, and `WPG` is deliberately weak (it accepts computable analytic towers).
- No general-layer topological density/trichotomy for process traces; only the diagonal-sector conditional transfer is stated.
- **[OPEN]** (O1) Non-diagonal common sector with a functorial isomorphism to a classical category (if any). (O2) Unified obstruction theory containing both set-gluing contextuality and convex non-membership, beyond the two-layer construction. (O3) Process-level generativity under non-effective or continuous encodings without a supplied selector. (O4) Infinite-dimensional/C*-algebraic and infinite-menu versions of Theorems 4–5. (O5) Operational lift of the order presheaf to general physical theories beyond process matrices.
- No geometry, dimension, curvature, Lorentz invariance, quantum-gravity, agency, or physical-substrate claim; quantum claims are operational and finite-dimensional.

## 6. Evidence ledger

### 6.1 Local files read in this pass

`DIRECTION.md` (full, required first action); `COMPUTATION_AS_SPACETIME_PROGRAM.md` (full); `notes/computation_as_spacetime/wave5/WAVE5_BRIEF.md` (full); `notes/computation_as_spacetime/wave4/T4_quantum_observer_bridge.md` (full); `notes/computation_as_spacetime/wave4/SYNTHESIS_WAVE4.md` §3 (plus §0–§2, §4, §11–§13 consulted for status); `notes/computation_as_spacetime/wave5/T3_conflict_generativity_boundary.md` (orientation and §1–§2 excerpt); `notes/computation_as_spacetime/wave5/ALT_FRAMEWORK_G.md` (header and §1–§2 excerpt).

### 6.2 Primary sources and exact status

1. **S. Abramsky, A. Brandenburger**, "The sheaf-theoretic structure of non-locality and contextuality," *New J. Phys.* **13**, 113036 (2011), arXiv:1102.0264v7. **[P-A this pass]** arXiv abstract fetched via `fetch_content` (https://arxiv.org/abs/1102.0264): exact quoted sentences that contextuality and non-locality correspond exactly to obstructions to global sections, and maximal contextuality to non-existence of global sections in the support. Exact internal statements (Theorem 8.1 pp. 23–24, Proposition 3.1 p. 10, Proposition 6.4 p. 20) are **[W4]/[T9] inherited verified locators**, not re-extracted in this pass.
2. **O. Oreshkov, F. Costa, Č. Brukner**, "Quantum correlations with no causal order," *Nature Communications* **3**, 1092 (2012), arXiv:1105.4464v3. **[W4]** Read in Wave-4 T4 via arXiv HTML: process-matrix conditions Eqs. (4)–(5); causal separability Eq. (6); causal inequality `p_succ ≤ 3/4` Eq. (2); quantum value `p_succ=(2+√2)/4` Eq. (8); Appendix §.6 diagonal classical processes Eqs. (28)–(43). URL: https://arxiv.org/abs/1105.4464. Not re-fetched this pass.
3. **M. Araújo, C. Branciard, F. Costa, A. Feix, C. Giarmatzi, Č. Brukner**, "Witnessing causal nonseparability," *New J. Phys.* **17**, 102001 (2015), arXiv:1506.03776v2. **[W4]** Read in Wave-4 T4: process conditions Eqs. (4)–(6); causal separability Eq. (22); causal witness Eq. (32); tripartite comb conditions Eqs. (23)–(28); Theorem 4 and §VI.2 (quantum switch causally nonseparable but cannot violate any causal inequality). URL: https://arxiv.org/abs/1506.03776.
4. **Ä. Baumeler, S. Wolf**, "The space of logically consistent classical processes without causal order," *New J. Phys.* **18**, 013036 (2016), arXiv:1507.01714v2. **[W4]** Abstract/§I/Def. 3/Thms 1–3/§II.4 read in Wave-4 T4: three-party classical processes exceed predefined-order set; polytope. URL: https://arxiv.org/abs/1507.01714.
5. **N. D. Mermin**, "Simple unified form for the major no-hidden-variables theorems," *Phys. Rev. Lett.* **65**(27), 3373–3376 (1990). **[W4]** Full PDF read in Wave-4 T4; six-observable product constraints Eq. (4) p. 3374, contradiction product-left `=1` vs product-right `=−1`. DOI:10.1103/PhysRevLett.65.3373. Local row/column product check inherited from Wave-4 T4 validation.
6. **S. Gogioso, N. Pinzani**, "The Sheaf-Theoretic Structure of Definite Causality," arXiv:2103.13771 (2021); "The Topology of Causality," arXiv:2303.07148v2 (2023). **[P-A/W4]** Search snippets/abstracts this pass and Wave-4 T4 Definition 2.22 inheritance. These works extend the AB sheaf framework to arbitrary causal orders and input histories (causal functions, empirical models, causaltopes). They are direct prior art for a sheaf/categorical treatment of causality and are flagged so that no novelty is claimed for the general programme.

### 6.3 Web searches this pass (leads only)

Three queries via `web_search`: (i) "sheaf theoretic causal nonseparability process matrices global section"; (ii) "category theoretic process matrices causal order functor"; (iii) "basis independent classicalization pinching quantum channel no-go". Returned leads, read only at title/snippet/abstract level unless listed in §6.2: Pinzani PhD thesis "The Topology and Geometry of Causality"; Gogioso–Pinzani arXiv:2103.13771 and arXiv:2303.07148; Gogioso–Pinzani causaltopes arXiv:2303.09017; Oreshkov–Giarmatzi "Causal and causally separable processes" arXiv:1506.05449; "Process matrices on generalised theories" arXiv:2610.40448; "A categorical semantics for causal structure" (LICS 2017); "Indefinite Causal Order from Failure-to-Glue: Contextual Semantics and Parametric Time" arXiv:2601.16494; "Picturing Indefinite Causal Structure" arXiv:1701.00659; "Higher-Order Quantum Objects are Strong Profunctors" arXiv:2603.11221; "The Classical Boundary of Quantum Computation: History-Resolved Causal Stochastic Machines and the Cost of Classicalization" arXiv:2610.22750 (snippet contains a "Theorem 12 (No-free-classicalization)" with a dephased stochastic sector alternative); "Generalized Quantum Stein's Lemma ... Classical-Quantum Channels" arXiv:2509.13280 (pinching convention). **None of these leads was read in full; none is used for a load-bearing theorem; the no-free-classicalization snippet is noted as adjacent prior art and no priority claim is made for any no-go in §4.**

**Novelty qualification.** The diagonal embedding/pinching, dephasing-covariant channels, process matrices, causal separability, the AB sheaf criterion, and the Mermin square are standard. The particular packaging here — `Stoch ≅ Q_B` as a functorial isomorphism onto a declared basis-relative common sector, the two-layer value/order separation with the four independence witnesses, the finite-resolution + description-length process-generativity no-go, and the equivariance/common-sector pointer-free no-go — was not found stated verbatim in the limited searches above; no priority claim is made.

## 7. Manifest

- **Created:** `notes/computation_as_spacetime/wave5/T14_nonclassical_bridge_functorial.md` (this file).
- **Modified:** no other files.
- **Commit:** none.
- **Validation:** hand-checked categorical identities (composition and identity in `Q_B`, full/faithful inverse), the four independence witnesses, the pigeonhole bound, the prefix-complexity bound, and Propositions 6–8. Primary fetches/searches as recorded in §6. No Lean, Python, lab, or file-level replication was run in this pass (timebox; per parent steering).
- **Residual risks:** (1) AB internal locators are inherited from Wave-4 T9, not re-read this pass; (2) the reduced-process partial-trace construction of `ℳ_W(U)` is used at the level of standard OCB/Araújo process operations and is not re-derived from scratch; (3) `PGA`/`WPG` are budget- and encoding-relative and not fabric-intrinsic; (4) the full general-layer density/trichotomy is left open; (5) the searches returned adjacent prior art (Gogioso–Pinzani causal sheaves; arXiv:2601.16494 failure-to-glue; arXiv:2610.22750 no-free-classicalization) that was not read and could overlap parts of §§2 and 4; (6) finite-dimensional, finite-menu scope only.
