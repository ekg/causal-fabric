# W7-F — Organized Generativity beyond Free Randomness and Preprogrammed Towers

*Wave-7 lane W7-F, independent research-worker note. Read `DIRECTION.md`, `WAVE7_BRIEF.md`, W5 `T3`/`T15`/`T12`, W6-B, W6-D, and W6-J §§4–5 in full before writing. Only this file and the lab under `experiments/computation_as_spacetime/wave7/W7_F_organized_generativity/` were created; no prior file was modified; no commit; no staged files.*

**Evidence tags.** **[P]** primary text fetched and read in this pass (locators verified); **[P→]** prior lane's verified primary ledger cited as such, not re-fetched; **[W5]/[W6-B]/[W6-D]/[W6-J]** result recorded in a prior note read in this pass; **[D]** definition, theorem, proof or counterexample of this note; **[E]/[H]** exact finite computation in the lab / independent test recomputation; **[O]** open; **[S]** search lead only.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What does a causal fabric need for *sustained, generative organization*: persistence through interventions, recovery and repair, constructional closure, and accumulation of genuinely new organization—rather than one-shot computation, static persistence, endless noise, or a preprogrammed tower? Wave 6 answered the recursion-theoretic half (`GA^{∀∞∃}`/`NGA^{∀∞∃}` have finite-program witnesses; W6-B Thm 6, W6-D Thm 2.1), but both witnesses are free-branching ensembles whose “innovation” is incompressible branch bits, while effective cofinal criteria produce computable preprogrammed towers (W6-B Cor. 2.2). W6-B §6(1), W6-J §5.1–5.2, and `manuscript_causal_fabric.md` §15.6 (“ULRF compilation and an organized-generativity criterion”) leave the organized criterion open. This lane asks whether an exact **multi-component** criterion in the realization-fiber language can separate organization from noise/towers, and what boundary theorems limit any such criterion.
2. **Alternatives and assumptions held open.** (a) Six generativity semantics from W5 T15 (`∃∃`, `∀∞∃`, `∃∀`, `∀∞∀`, `det`, `act`); we use conflict-robust `∀∞∃` over `Max_∞`. (b) Carrier: classical rooted configuration structures, with tree fabrics `F_T` as the special class where W6-B/W6-D proved the positive results; no global clock, foliation, metric, dimension, lattice, topology, or physical substrate is assumed. (c) Realization-fiber schema of W6-J §4.2 as the top-level notation: `(𝔅, ℜ, R, Obs, c)`, fibers `ℜ_b`, obstruction = fiber emptiness, forcing = constancy on a fiber, generativity = progressive path/family with declared novelty and quantifier. (d) Effective presentability: finite program, computable tree `T`, canonical growing-interface port tables of W6-D D3, decidable type equivalence `~`; ULRF/bounded-interface realizations are **not** assumed. (e) Damage/repair: W5 T12 Def. 1.4 extended to a declared damage family and a local repair map; we keep *regenerative* repair (restore same type) separate from *productive* repair (new stage/type). (f) Constructor: Fontana–Wagner–Buss “strongly constructive” vs “weakly constructive” distinction **[P]** and the biological closure-of-constraints notion **[P]** are used as conceptual prior art, not imported as definitions.
3. **Advanced / boundary / failure.** Advance **[D]**: an exact initial realization-fiber criterion `OG_0^{∀∞∃}` (persistence + local repair + bounded constructional closure + novelty rate + non-preprogramming, all quantifier-explicit, no scalar aggregate); a non-vacuous positive witness `F_B` (block-hardened random-test stack) satisfying `OG_0^{∀∞∃}`; exact counterexamples showing W6's positive trace predicates accept pure noise (`E_{R_c}`) while W6's cofinal/effective criteria accept preprogrammed towers (`W7`); and two no-go theorems: (i) computable tree continuation-totality contradicts conflict-robust novelty (dead ends are forced); (ii) full-stage local repair forces fresh-input independence and, in the observationally Markov class, contradicts novelty. Corollary: in the stated effective tree/observationally-Markov finite-stage classes, total continuation, full-stage repair and conflict-robust novelty cannot all hold. **Boundary/failure:** `OG_0` is still satisfied by a spectator stack—a hardened version `H(F_T)` of *any* fabric, including pure noise—and `F_B` fails full-stage repair and has dead ends; a truly anti-spectator “interactional” strengthening is defined only as an open option; no finite-program witness for it is built. Claiming `OG_0` (or `GA`/`NGA`/`MLR-cof`) as a criterion of genuine organization would be failure.
4. **Avoiding proxy progress.** No scalar “organization score,” theorem count, test count, or conflict/entropy statistic is offered as progress. The load-bearing content is the component-wise criterion and its quantifier/resource ledger, the exact separation of noise/tower/static repair by named components, the positive construction, and the two no-go theorems with their dropped hypotheses named. Finite lab checks verify only finite tree/block/repair/encoding facts; all infinite/complexity claims are symbolic.
5. **Unresolved / redirection.** The weak criterion `OG_0` does not distinguish a spectator repair stack from an integrated organization; the open problem is an exact non-factorization/interaction condition that is not merely encoding-relative and still has a non-vacuous witness. Also open: non-tree configuration structures, infinite alphabets, external-stream classes, a ULRF/bounded-interface version, and an algorithmic-statistics meaningful-regularity condition. This redirects the next cycle toward interaction/meaningfulness rather than more trace-complexity variants.

---

## 1. Inherited boundary and the acceptance problem

### 1.1 What Wave 6 established (restated, not new)

We use W6-D's carrier (§1.1–1.4) and W6-B's branch-relative predicates (§1.2). For a rooted configuration structure `F`, `Max_∞(F)` is the set of maximal configurations admitting an infinite progressive chain, `Ch(F,x)` the progressive chains in `x`; a chain has operational types `τ(A_n)`, trace `t(F,A)=(τ(A_0),τ(A_1),…)`, encoding `e`, prefix Kolmogorov complexity `K=K_U`, and innovation rate

\[
  \iota_x(A)=\liminf_{n\to\infty} K_U(T_n)/n,\qquad T_n=e(\tau(A_0))\#\cdots\#e(\tau(A_n)).
\]

`GA^{∀∞∃}` and `NGA^{∀∞∃}` are the conflict-robust predicates (nonempty `Max_∞`, and for every `x∈Max_∞` there exists a chain in `x` with `ι>0`, respectively noncomputable trace). `Pre` means some branch-relative cofinal chain has a computable type-code sequence; `EffPres` is finite-program presentation; `MLR-cof` means every cofinal trace real is Martin-Löf random (W6-B Def. 1.3).

Inherited facts used below:

- **(I1) Finite-program `GA^{∀∞∃}`/`NGA^{∀∞∃}` witnesses.** `E_{R_c}` with `[T]=R_c={A:∀n K(A↾n)≥n−c}` (W6-B Thm 6) and `F_T` with `[T]=2^ω\U_1` (W6-D Thm 2.1) are computable tree fabrics with `Max_∞≠∅`, every infinite branch Martin–Löf random, `ι=1`, `GA^{∀∞∃}`, `NGA^{∀∞∃}`, `MLR-cof`, and `¬Pre`; no external stream. With D3/D4 indexing `K(T_n)=K(p↾(n+1))+O(1)`; reindexing the trace at the empty root table gives `K(T_n)=K(p↾n)+O(1)` and the same limits (W6-D §9.3 correction).
- **(I2) Dead ends are forced in any computable tree with no computable path.** W6-D Prop. 2.4 / W6-B Thm 6(5): a computable tree in which every node has a child has a computable path (greedy least child); hence a computable tree with `[T]∩Comp=∅` has a dead-end node. `∀max` over all maximal histories fails (W6-D Thm 2.5); `∀∞∃` is essential.
- **(I3) The current positive predicates accept noise.** W6-B Thm 8(S5) and §6(1); W6-D Thm 2.1/Prop. 2.3(3) keep the finite-program vs stream boundary: `E_{R_c}` is free branching whose types at stage `n` are just the branch prefix `p↾n`; incompressibility of raw branch bits satisfies `GA^{∀∞∃}`, `NGA^{∀∞∃}` and even `MLR-cof`. W6-B explicitly says these predicates are necessary exclusions of preprogrammed cofinal witnesses, not a criterion of organized generativity.
- **(I4) Effective constructive criteria yield preprogrammed towers.** W6-B Cor. 2.2: effective FPA+PD / FG+FU criteria produce computable cofinal witnesses with `Pre`, `¬NoCompCof`, and `ι=0`. W6-B Thm 1 gives the exact witness format `CofAcc_T ⇔ CofScheme_T`.
- **(I5) Trace-incompressibility/rate is not organization.** W6-J §4.2 proposes “generativity = a progressive path/family in `R` with a declared novelty predicate and quantifier”; W6-J §5.1(1) asks for repair-closed accumulation/constructional novelty under budget; §5.1(2) discusses the open ULRF/organization boundary. No component for repair, constructional dependence, or spectator exclusion is present in W6-B/W6-D.

### 1.2 What an organized-generativity criterion must not be

`DIRECTION.md` says: “Avoid defining complex organization by a single scalar that rewards static or endlessly noisy behaviour”; “sustained, generative organization is the central phenomenon: persistence through interventions, recovery, repair, closure, reproduction, and accumulation of new organization”; and “distinguish logical viability/exclusion from evolutionary selection.” Externally, the same warning is explicit: Gell-Mann’s effective complexity is near zero both for almost-completely random and completely regular strings **[P]**; Fontana–Wagner–Buss distinguish weakly constructive (stochastic mutation, no specific product logic) from strongly constructive organization and define an organization as a strongly constructive transformation system **[P]**; Mossio–Bich–Moreno define closure as mutual dependence among constraints each maintaining boundary conditions required by another **[P]**; Banzhaf et al. distinguish variation, innovation and emergence relative to a model/meta-model and call open-endedness model-relative **[P]**; Sharma et al. state that an assembly index alone cannot detect selection but copy number combined with it can **[P]**. Consequently our criterion is a **conjunction of named components with distinct quantifiers**, not a score, and every component names its observation, encoding, damage class, and budget.

---

## 2. Realization-fiber formulation and the structural criterion

### 2.1 Generativity datum (following W6-J §4.2)

**Definition 2.1 (generativity datum) [D].** A *generativity datum* is a tuple

\[
  \mathcal G=(\mathfrak B,\mathfrak R,R,\mathsf{Obs},c,\sqsubseteq,\mathfrak D,\mathcal T,\Phi,\Gamma,b,e,\sim)
\]

consisting of:
- a class `𝔅` of operational behaviors/tasks and a nonempty class `ℜ` of realizations;
- a realization relation `R ⊆ ℜ × 𝔅`; fibers `ℜ_b := {r∈ℜ : (r,b)∈R}`; the *budget subfiber* `ℜ_b^{≤c_0}` is defined by the declared grading `c:ℜ→Cost`;
- an observation/access map `𝖮𝖻𝗌:ℜ→O` and a declared restriction map on observations (`res` for substructures);
- a constructional preorder `⊑` on `ℜ` (substructure/extension) and a declared construction schema `Φ` from finite descriptions and fresh symbols in a finite alphabet `Γ` to realizations, with bounded fresh input `b∈ω` per stage (`b` part of `c`);
- a declared damage family `𝔇` of partial maps `δ:ℜ⇀2^E` (or subsets of the event support) with support `supp(δ)`; a task/good class `𝒯⊆ℜ`;
- a type encoding `e:Syn→2^{<ω}` and a decidable equivalence `~` on `Syn` (W5 T15 EP1–EP3+ED), with the coding/interface growth part of `c`.

Nothing in `ℜ` is required to be an event fabric; the tree-carrier instance is specified in §2.4. For `b∈𝔅`, the fiber `ℜ_b` is the set of realizations with behavior `b`; obstruction is `ℜ_b^{≤c_0}=∅`; forcing is constancy on the fiber.

**Definition 2.2 (fiber paths and conflict-robust witness domain) [D].** A *fiber path* is a sequence `P=((r_n,b_n))_{n<ω}` with `(r_n,b_n)∈R`, `r_n⊑r_{n+1}`, and `r_n≠r_{n+1}` (strict constructional progress). A realization `r∈ℜ` is a complete history-bearing fabric (or carries a declared history family); let `Max_∞(r)` be its declared set of *infinite maximal realized histories* (`Max_∞(r)≠∅` is a conjunct), and for `x∈Max_∞(r)` let `Ch_r(x)` be the declared set of progressive witness chains in `x` (mirroring W5 T15 D1 and W6-D §1.3). When a realization is fixed by context we write `Max_∞(𝒢)`, `Ch_𝒢(x)`. We write `∀∞∃` for the quantifier pattern `Max_∞(r)≠∅ ∧ ∀x∈Max_∞(r) ∃A∈Ch_r(x)`. The `∀max` variant replaces `Max_∞` by all maximal histories, including finite dead ends; it is strictly stronger and fails on all computable tree fabrics with dead ends (I2).

### 2.2 The component predicates

Fix parameters `(𝔇,𝒯,Φ,Γ,b,e,~)` from `𝒢`. For `x∈Max_∞` and `A∈Ch(x)` with finite modules `A_n` and types `τ(A_n)`, write `b_n` for the type/behavior code of the stage-`n` module and `r_n` for the associated finite realization stage.

- **(Pers) Persistence / observational retention [D].**
  `Pers(x,A)` holds iff for all `n`, `A_n` is a substructure of `A_{n+1}` (`A_n⊏A_{n+1}`) and `res_{n}(τ(A_{n+1}))=τ(A_n)`: earlier types and constraints remain realized, not merely replaced by an unrelated later structure. This bans “cut-and-replace” accumulations where no prior organization survives.
- **(Rep) Local damage repair [D].**
  `Rep^{loc}_{𝔇,𝒯}(𝒢)` holds iff there is a total map
  \[
    \rho:\{\text{damaged survivors }r_n\setminus\mathsf{supp}(\delta):\delta\in\mathfrak D,\ \mathsf{supp}(\delta)\subseteq r_n\}\longrightarrow\mathfrak R
  \]
  such that for every `x,A,n` and every `δ∈𝔇` with `supp(δ)⊆r_n`:
  1. `r_n\setminus\mathsf{supp}(\delta) ⊑ ρ(r_n\setminus\mathsf{supp}(\delta))`, `ρ(r_n\setminus\mathsf{supp}(\delta))∈𝒯`, and `ρ(r_n\setminus\mathsf{supp}(\delta))∩\mathsf{supp}(\delta)=∅` (a repair exists in the task class avoiding the damage, using only events of the declared realization/event pool; no external event creation);
  2. `ρ(r_n\setminus\mathsf{supp}(\delta))∈ℜ_{b_n}` (the operational type/fiber is restored);
  3. **locality / no target oracle:** `ρ` is a function of the declared finite presentation of the damaged survivor and the public rule only; it is not given the undeleted target realization, the fiber index `b_n`, or the stage `n`. (Equivalently, two damaged survivors with the same declared presentation must receive equivalent repairs; a repair cannot “look up” the desired answer.)
  We also require the datum to declare a **non-vacuous damage family**: for every `n`, some `δ∈𝔇` has nonempty support inside the stage-`n` module, so repair is not made trivial by choosing `𝔇={∅}`.
- **(Const_0) Bounded constructional closure [D].**
  `Const_0(x,A;Φ,Γ,b)` holds iff there is `(θ_n)_{n<ω}∈(Γ^{≤b})^{ω}` such that for all `n`
  \[
    r_{n+1}\in\Phi(r_n,\theta_n)
  \]
  (or `b_{n+1}\in\Phi(b_0,\dots,b_n,\theta_n)` when types are the stated behavior codes), where `Φ` is computed by the declared finite program and `b` is the declared per-stage fresh-symbol bound. The fresh symbols `θ_n` are explicitly the only allowed non-deterministic/noise input; the bound `b` is part of the cost grading `c`.
  *Stronger option (open, not used as a theorem hypothesis):* **interactional closure `Const_1`** requires infinitely many `n` at which the stage-`n+1` type is not decomposable as `(old type, fresh θ_n)` in the declared product decomposition—i.e., some component depends jointly on prior modules and `θ_n` (a non-“spectator” condition). We leave its exact encoding-independent form open (§8).
- **(Nov) Novelty rate + non-preprogramming [D].**
  `Nov_e(x,A)` holds iff:
  1. the types `τ(A_n)` are pairwise non-equivalent under `~` (strict progressive novelty);
  2. `ι_x(A)>0` under the declared encoding `e` and declared interface growth (the *rate* component, coding-relative);
  3. there is no total computable `f:ω→Syn` such that `f(n)` codes a type equivalent to `τ(A_n)` for all `n` (`¬Comp`, the *non-preprogramming* component). This is included separately from (2) because rate and non-preprogramming can diverge under coarse/non-decidable `~` (W6-D Thm 5.4; W5 T15 Thm EP2).
  Both (2) and (3) are required; neither alone is `Nov`.

### 2.3 The criterion

**Definition 2.3 (organized generativity, weak/initial form) [D].** For a realization `r∈ℜ` with generativity datum `𝒢`,

\[
  OG_0^{\forall\infty\exists}(r,\mathcal G)
  \;:\iff\;
  \mathrm{Max}_\infty(r)\neq\varnothing\ \land\
  \forall x\in\mathrm{Max}_\infty(r)\ \exists A\in\mathrm{Ch}_r(x):
  \big[\mathrm{Pers}(x,A)\land \mathrm{Rep}^{loc}_{\mathfrak D,\mathcal T}(\mathcal G)
  \land \mathrm{Const}_0(x,A;\Phi,\Gamma,b)\land \mathrm{Nov}_e(x,A)\big].
\]

This is a **five-conjunct** predicate (non-vacuity + `Pers` + `Rep` + `Const_0` + `Nov`, where `Nov` itself has three named clauses and `Rep` has locality and non-vacuity clauses). No scalar aggregation is used; `ρ` must be the same map across the fiber family (uniform repair), and every conjunct carries its declared parameters. `OG_0^{∀max}` is the same formula with `Max_∞` replaced by all maximal histories; it fails whenever dead ends exist. `OG_1` replaces `Const_0` by `Const_1` (optional, open). The cost/encoding ledger `c` exposes: alphabet, interface arity growth, type encoding `e`, machine `U`, fresh-input bound `b`, damage class `𝔇`, and the observation/restriction maps. We write `OG_0^{∀∞∃}(r)` when the datum is clear from context. A result with a different `c`, `e`, `𝔇`, or quantifier is a different claim.

### 2.4 Tree-fabric instantiation (the carrier of W6-B/W6-D)

For a tree `T⊆{0,1}^{<ω}` containing `ε`, the tree fabric `F_T` of W6-D D2 has events `T`, configurations the prefix chains `C_σ` and `C_p` (`p∈[T]`) plus `∅`; for `p∈[T]` the canonical module `A_n(p)` has `n` output ports carrying `p↾n` and type `v_{p↾n}` in the canonical growing-interface class, with `K(T_n)=K(p↾n)+O(1)` after the root reindexing (I1). We identify the fiber reading as follows: `𝔅` = canonical finite port tables/traces, `ℜ_b` = chains/modules realizing `b`, `Obs` = type table, `r_n` = `A_n(p)` (or a history containing it), `⊑` = strict module/history extension, `e(v_{p↾n})=1^n0(p↾n)` (the W6-D lab encoding), `~` = equality of canonical tables, `Φ` = declared constructor from the finite program during finitely presented constructions. We use the same notation `Rep^{loc}_{𝔇}` for a damage class `𝔇` on finite histories/modules. The `∀∞∃` quantifier is exactly W6-D §1.3's `∀ x∈Max_∞ ∃A∈Ch(F,x)`.

---

## 3. Counterexamples: current predicates accept noise, towers, and static repair

### 3.1 Noise: `E_{R_c}` satisfies every current trace predicate and fails local repair

**Proposition 3.1 (free random branching is not organized) [D].** Let `F_T` be the tree fabric of W6-B Thm 6 (`[T]=R_c` for large `c`) or W6-D Thm 2.1 (`[T]=2^ω\U_1`), with canonical types. Then:
1. `F_T` satisfies `EffPres`, `GA^{∀∞∃}`, `NGA^{∀∞∃}`, `MLR-cof`, `¬Pre`; every infinite branch has `ι=1` and no computable trace (I1).
2. Let `𝔇_sing={{e}: e∈T, e≠ε}` (single-event deletions from the canonical module/history). Then `F_T` fails `Rep^{loc}_{𝔇_sing,𝒯}` (for any declared task class `𝒯` containing the canonical configurations the repair would have to land in): for every `x=C_p` (`p∈[T]`) and every `n≥1`, damage deleting `p↾n` has no repair in the fiber `ℜ_{v_{p↾n}}` (and deleting an interior `p↾i`, `i<n`, has no repair into any configuration avoiding the damage).
3. Its construction is spectator-factorized: `v_{p↾n}` restricts on the first `n−1` ports to `v_{p↾(n−1)}` and its only new coordinate is the fresh branch bit `p(n−1)`, with no operation combining two prior modules. It satisfies `Pers` (restriction coherence) and `Const_0` with `b=1`, but neither the `Rep` nor an interactional closure condition.

*Proof.* (1) is W6-B Thm 6 / W6-D Thm 2.1 and W6-D Thm 3.1. (2) If `i<n`, the survivor contains the descendant event `p↾(i+1)`; every configuration of the tree fabric is a prefix chain, so any configuration containing `p↾(i+1)` contains `p↾i`, violating `k∩D=∅`. If `i=n`, the survivor is `C_{p↾(n−1)}`. Any configuration containing it is either `C_{p↾(n−1)}` itself (type `v_{p↾(n−1)}`) or a prefix chain through a child `p↾(n−1)b∈T`. The only chain whose stage-`n` type is `v_{p↾n}` contains the deleted event `p↾n`; a sibling child gives a different type. Hence no `k∈ℜ_{v_{p↾n}}` contains the survivor and avoids `D`. (The same argument applies to `C_p` since it contains the deleted event.) (3) Immediate from the canonical table definition and W6-D D3/D4. `∎`

**Remark 3.2 (what this shows).** This is not a defect of `E_{R_c}` as a recursion-theoretic witness; it is exactly its intended boundary (W6-B Thm 8(S5)). The `GA/NGA/MLR` predicates are **satisfied by raw independent-bit branching**: the n-port table records the branch prefix, with no interaction, no repair of an internal event, and no constructional dependence beyond “append the fresh bit.” Therefore none of those predicates can be a criterion of organized generativity, even under the conflict-robust `∀∞∃` quantifier.

### 3.2 Preprogrammed tower: persistence and cofinal capacity without novelty

**Proposition 3.3 (`W7` tower) [D].** Let `W7` be the preprogrammed tower of W5 T3/T15/W6-B (a deterministic chain of strictly distinct types, generated by a finite program). Then `W7` satisfies `EffPres`, `Pers`, `Const_0` with `b=0` (deterministic `Φ`), and its global family satisfies `CofAcc`/`CofScheme` (W6-B Thm 1); nevertheless `Pre` holds, `ι=0`, the trace is computable, and `Nov_e` fails. In the tree reading `T_w={ε,0,00,…}` is dead-end-free and greedy-computable (I2).
*Proof.* Immediate from W5 T15 Thm S1 / W6-B Cor. 2.2: a finite program computes the chain and type code sequence; `K(T_n)≤L+K(n)+O(1)=o(n)`; `Comp` holds. `∎`

### 3.3 Static repair without novelty

**Proposition 3.4 (regenerative block loop) [D].** A single 3-copy repetition block for one bit satisfies `Pers` and `Rep^{loc}` for its declared bounded damage class (`≤1` or `≤2` copies per block deleted; see §4), and `Const_0` with `b=0`, but has a finite/bounded type set (and an eventually periodic trace), so `ι=0` and `Nov_e` fails.
*Proof.* The 3-copy majority repair is checked in the finite lab (`64` patterns for ≤1 deletion per block, `343` for ≤2) and the type set is a single type; a W7-type deterministic repetition is a special case. `∎`

### 3.4 Separation table

| fabric | `EffPres` | `Pers` | `Rep^{loc}` | `Const_0` | `Nov` (`ι>0` + `¬Comp`) | current trace predicates | dead ends / `TotCont` |
|---|---|---|---|---|---|---|---|
| `W7` preprogrammed tower | yes | yes | n/a (static; no new damage) | yes, `b=0` | **no** (`Pre`, `ι=0`) | `CofAcc`, `Pre`; `GA/NGA` no | none / yes |
| static 3-copy block | yes | yes | **yes** (`𝔇_1`) | yes, `b=0` | **no** (bounded types) | `NGA^{∃∃}` no; `GA` no | none / yes |
| `E_{R_c}` noise tree | yes | yes (prefix) | **no** (`𝔇_sing`) | yes, `b=1` | **yes** (`ι=1`, `¬Comp`) | `GA^{∀∞∃}`, `NGA^{∀∞∃}`, `MLR-cof`, `¬Pre` | dead ends (I2) / **no** |
| `F_B` block-hardened stack (§4) | yes | yes | **yes** (`𝔇_1`) | yes, `b=1` | **yes** (`ι=1`, `¬Comp`) | all of the above | dead ends / **no** |
| total-continuation finite-program tree | yes | yes | full-stage ⇒ trace computable (Thm 5.5) | yes | **no by Thm 5.2** (computable greedy branch) | `GA/NGA` no | none / yes |

This table is a separation by *named components*, not a scalar ordering: the `E_{R_c}` row and the `F_B` row have identical trace predicates and identical `ι`/randomness status, and differ only in the declared local repair/task structure; the `W7` and static rows satisfy persistence/construction but fail novelty. No listed scalar (event count, type count, branch cardinality, conflict order, entropy, rate) separates all rows; §4.4 gives a formal padding/spectator reduction.

---

## 4. A non-vacuous positive example for the weak criterion

### 4.1 Construction of `F_B` (block-hardened random-test stack)

Fix a computable binary tree `T⊆{0,1}^{<ω}` with `[T]=P=2^ω\U_1` (W6-D Thm 2.1) or `[T]=R_c` (W6-B Thm 6); let `[T]` be nonempty and contain no computable path, hence all its members are Martin–Löf random. We construct a rooted configuration structure `F_B` with the same branch space `[T]` and a three-copy repair block for every stage bit.

**Events.** Let
\[
  E \;=\; \{\,b(\tau,j,r) : \tau\in T\setminus\{\varepsilon\},\ j\in\{0,1,2\},\ r\in\omega\,\}.
\]
Each block `τ` has infinitely many replica triples indexed by `r` (`j` selects the copy).

**Finite organizations.** For `σ∈T\setminus\{\varepsilon\}` and a function `f` assigning to each nonempty prefix `τ⊆σ` a 3-element set `f(τ)⊆{0,1,2}×ω`, define
\[
  h(σ;f) \;=\; \{\,b(\tau,j,r): \tau\subseteq \sigma,\ \tau\neq\varepsilon,\ (j,r)\in f(\tau)\,\}.
\]
Thus `h(σ;f)` contains exactly three replica events for each block `τ` on the prefix chain of `σ`; `|h(σ;f)|=3|σ|`.

**Configurations.** Let
\[
  \mathcal C_{F_B} = \{\varnothing\}\ \cup\ \{h(σ;f):σ\in T\setminus\{\varepsilon\}, f\}\ \cup\ \{x(p;f):p\in[T], f\text{ coherent}\},
\]
where `x(p;f)=⋃_{n≥1}h(p↾n;f↾n)` for a coherent choice of 3-element sets `f(τ)` for every nonempty prefix `τ` of `p` (each block gets its own triple; coherence only requires the same `f(τ)` to be used at every stage containing `τ`). This is a rooted configuration structure (`∅∈𝓒`); `h(σ;f)` are finite organizations, `x(p;f)` are infinite histories.

**Types, observations, persistence.** Assign
\[
  \tau(h(σ;f)) = v_σ,\qquad \tau(A_n(p;f)) = v_{p↾n},\quad A_n(p;f)=h(p↾(n),f↾n),
\]
the canonical `n`-port tables of the branch prefix (replica indices are internal and unobserved). The chain `A(p;f)=(A_1,A_2,…)` is progressive, `A_n⊂A_{n+1}`, and restricting `v_{p↾(n+1)}` to the first `n` ports gives `v_{p↾n}`; so `Pers` holds. `F_B` has a finite program: `T` is decidable; `E`, event membership, finite organization membership and type assignment are computable from `T` and the finite tuple descriptions; infinite histories are presented by the computable tree as in W6-D Prop. 2.3. Thus `EffPres` holds.

**Construction schema.** Let `Φ(h(σ;f),a)` be defined iff `σa∈T`, in which case it returns `h(σa;g)` with `g` extending `f` and `g(σa)={(0,0),(1,0),(2,0)}`. It uses one fresh bit `a∈{0,1}` and is computable. Hence `Const_0` holds with `b=1`, for every branch `p∈[T]` with `θ_n=p(n)`.

**Repair map.** Let `𝔇_1` be the declared damage family: a finite set `D` of events such that for every block `τ`, `|D∩block(τ)|≤1` (at most one copy removed from each block). For a damaged survivor `s`, group its events by block prefix `τ`; for each block with at least one surviving event, add fresh events `b(τ,j,r)` with new `r` (and a free `j`) until the block has three events; for blocks with no surviving event, do not create one. Call the result `ρ(s)`. This map uses only `s` and the public rule (it reads the local event labels `τ` present in the survivor; no target type, no stage index, no branch identity), is computable, and for `D∈𝔇_1` returns a valid `h(σ;g)` with same `σ` and the same three-copy block set; thus `s⊆ρ(s)`, `ρ(s)∩D=∅`, `ρ(s)∈𝓒∩𝒯_B`, and `τ(ρ(s))=v_σ`, so `Rep^{loc}_{𝔇_1,𝒯_B}` holds. The construction also works for damage with at most two deleted copies per block (each block retains at least one event, and the label `τ` is still present); with all three copies of a block deleted, `ρ(s)` cannot recreate that block from the survivor alone—this is exactly the boundary used in Theorem 5.5 and checked in the lab.

**Task class `𝒯_B`.** Let `𝒯_B` be the class of finite and infinite configurations whose every block has exactly three replica events (all `h(σ;f)` and `x(p;f)`), plus `∅`; repair returns to `𝒯_B`.

### 4.2 Theorem: `F_B` satisfies `OG_0^{∀∞∃}`

**Theorem 4.1 (non-vacuous weak organized generativity) [D].** For `F_B` with the datum described above (`𝔇=𝔇_1`, `b=1`, canonical encoding),
\[
  OG_0^{\forall\infty\exists}(F_B)
\]
holds. Specifically:
1. `Max_∞(F_B)≠∅` and its infinite histories are in bijection with `[T]` (and coherent replica assignments).
2. For every `x(p;f)∈Max_∞(F_B)` there is a witness chain `A(p;f)` with `Pers`, `Rep^{loc}_{𝔇_1,𝒯_B}`, `Const_0` (`b=1`), and `Nov_e`: all types `v_{p↾n}` are pairwise distinct; `K(T_n)=K(p↾n)+O(1)` because the table determines the prefix and conversely; `p∈[T]` is Martin–Löf random, so `K(p↾n)≥n−c` and `ι=1`; and if a total computable `f` enumerated the type sequence, it would compute `p` (`p↾n` is recoverable from the `n`-th table), contradicting `p` noncomputable. Thus `Nov_e` holds on every infinite branch.
3. `F_B` is `EffPres`, conflict-robust (`∀∞∃`), and `∀max` fails (below).

*Proof.* (1) A maximal finite configuration `h(σ;f)` has extensions iff `σ` has a child in `T`; an infinite maximal configuration is an increasing union of `h(p↾n;f↾n)` for `p∈[T]`; conversely every infinite branch gives such a history. (2) `Pers` and `Const_0` are checked by construction; `Rep^{loc}` as above; `Nov_e` from W6-D D4 identity and ML-randomness of `R_c`/`2^ω\U_1` (I1). (3) `EffPres` as above; dead ends of `T` (I2) are maximal finite histories of `F_B` (any `h(σ;f)` with `σ` a dead end has no proper extension in `𝓒`), so `∀max` fails. `∎`

**Corollary 4.2.** `OG_0^{∀∞∃}` is non-vacuous in the finite-program rooted-configuration-structure class: it has a witness with `EffPres`, `ι=1`, `MLR-cof`, conflict-robust novelty, monotone persistence, bounded-local regenerative repair, and a one-bit-per-stage effective constructor. This does **not** claim a ULRF realization, bounded interface, or `∀max`; the interface arity grows with stage and finite dead ends remain.

### 4.3 What `F_B` is not (honest limitations)

1. **Dead ends.** By I2/Thm 5.2, `T` has an interior dead end unless `[T]` has a computable path. In the finite toy truncation (`S={"00":1,"01":1}`, depth 5) the tree has 33 nodes, 1 interior dead end `"0"`, 16 depth-boundary nodes, and the greedy path stalls at `"0"` [E]. Thus `F_B` is **not continuation-total**: some finite admissible organization cannot be extended. `∀∞∃` ignores these dead ends; `∀max` fails.
2. **Spectator factorization.** `F_B` extends types by a direct product with one fresh block: `v_{p↾(n+1)}` restricted to the old ports is `v_{p↾n}`, and the new block is an independent 3-copy copy of the new bit. No operation combines two prior modules. So `F_B` fails the optional `Const_1`/interactional strengthening; indeed `F_B=H(E_{R_c})` for the spectator-hardening functor `H` below.
3. **Full-stage repair fails.** Deleting all three copies of the latest block leaves the survivor `h(p↾(n−1);f)` which is shared by two branches `p↾(n−1)0` and `p↾(n−1)1` when both are in `T`; no deterministic map from that survivor can restore both target types. The finite lab checks the explicit pair `100`/`101`: identical `6`-event survivors, two different 9-event histories, and the local repair returns only the 6-event prior history [E]. This is Theorem 5.5's boundary.
4. **No meaningful algorithmic regularity in the type code.** The type codes are canonical prefix tables; their structure function (below, §6) has meaningful information `o(n)` at low model complexity, exactly as for raw noise. `F_B` adds redundancy to the repair channel, not a simple model of a complex regularity. `OG_0` is the **initial weak criterion**, not a solution to genuine organization.

### 4.4 Spectator hardening reduction

**Definition 4.3 (spectator hardening `H`) [D].** Given a computable binary tree `T` (presented by an index), let `H(T)` be the block-hardened stack construction of §4.1 over the same `T` (3 replica copies per stage, canonical types `v_{p↾n}`, local repair `ρ`, constructor `Φ` with `b=1`). The map `T↦H(T)` is computable on tree indices and uniform in the finite program.

**Proposition 4.4 (reduction of `GA^{∀∞∃}` to `OG_0`) [D].** For every computable binary tree `T`,
\[
  OG_0^{\forall\infty\exists}(H(T)) \iff GA^{\forall\infty\exists}(F_T),
\]
and `H(T)` is `EffPres` with `Pers`, `Rep^{loc}_{𝔇_1,𝒯_B}`, `Const_0(b=1)` on all infinite branches. Consequently `OG_0` is at least as hard as the (open) index-set problem for `GA^{∀∞∃}` (W6-D O-W6D-2), and it is satisfied by the hardened version of *every* positive-rate tree fabric, including a tree with no internal organization. In particular:
- every trace/rate/randomness predicate is identical on `E_{R_c}` and `F_B=H(E_{R_c})`; `OG_0` distinguishes them only through the added repair component, not through novelty; and it accepts `H(F_T)` for every positive-rate tree fabric regardless of internal organization;
- if one weakens `Nov` to noncomputability alone (`OG_0^{qual}`), the same reduction gives `OG_0^{qual}(H(T)) ⇔ NGA^{∀∞∃}(F_T)`; by W6-D Thm 4.4 the `NGA` index set is `Π⁰₃`-complete, so the weak qualitative criterion is `Π⁰₃`-hard even without the rate clause. (This is a comparison boundary, not a claim about the main rate criterion.)

*Proof.* `H(T)` satisfies `Pers`, `Rep`, `Const_0` by §4.1–4.2; its infinite histories are in bijection with `[T]` and its canonical type at stage `n` is `v_{p↾n}`. Thus every infinite branch has `Nov_e` iff `p` is noncomputable and `ι(p)>0` for every `p∈[T]`, which is exactly `GA^{∀∞∃}(F_T)` by W6-D Thm 3.1 (positive rate implies noncomputability). For `OG_0^{qual}`, replace `Nov_e` by noncomputability; W6-D Thm 3.1 gives iff `NGA^{∀∞∃}(F_T)`, and W6-D Thm 4.4 gives `Π⁰₃`-completeness of the index set of nonempty presented trees with no computable member. `∎`

**Interpretation.** Proposition 4.4 is a negative result about the weak criterion: without a non-factorization/meaningfulness component, "organized generativity" reduces to "`GA`-branching plus a padding layer that is locally repairable." It explains why `DIRECTION.md`'s warning cannot be met by adding repair alone.

---

## 5. No-go theorems and the trilemma

### 5.1 Continuation totality versus conflict-robust novelty

**Definition 5.1 (continuation totality) [D].** In the tree carrier, let the nodes of the computable construction tree `T` be the finite admissible organizations (or finite histories in the fiber with canonical types), and let an edge `σ→σa` be one admissible strict construction step. `TotCont(T)` holds iff every `σ∈T` has at least one child `σa∈T` (no admissible finite organization is a dead end). In the abstract datum, `TotCont` says every finite stage `r_n` has an admissible strict extension `r_{n+1}` in the same task class/fiber path.

**Theorem 5.2 (continuation–novelty no-go for computable tree fabrics) [D].** Let `T⊆Γ^{<ω}` be a nonempty downward-closed tree over a computable well-ordered finite alphabet `Γ`, with `T` decidable (or c.e.) and let `τ:T→Syn` be a total computable type assignment. If `TotCont(T)` holds, then there is a total computable infinite branch `p∈[T]` with computable type trace `n↦τ(p↾n)`. Therefore:
1. `Pre` holds (the greedy branch is computed from the finite program);
2. under any computable prefix-free type encoding, `K(T_n)≤L+K(n)+O(1)=o(n)`, so `ι(p)=0` and `Comp` holds;
3. `GA^{∀∞∃}(F_T)` and `NGA^{∀∞∃}(F_T)` both fail, and no conflict-robust `Nov` can hold.

Contrapositive: if `F_T` satisfies `NGA^{∀∞∃}` or `GA^{∀∞∃}`, then `T` has an interior dead-end node. Hence no finite-program tree fabric satisfies `TotCont ∧ OG_0^{∀∞∃}` (even `TotCont ∧` conflict-robust `Nov`).

*Proof.* Define `p(0)=ε` and `p(n+1)=p(n)a*` where `a*` is the least `a∈Γ` with `p(n)a∈T`; `a*` exists by `TotCont` and is computable because `Γ` is finite/well-ordered and `T` is decidable (if `T` is c.e., dovetail enumeration of children and take the first found). Induction gives total computability. The trace is `n↦τ(p↾n)`, computable from the finite program for `τ` and `T`. A program can simulate `p` up to `n` and print `T_n`, giving `K(T_n)≤L+K(n)+O(1)`; hence `ι=0`. `Comp` holds because `n↦τ(p↾n)` is total computable. Thus the universal clauses over all infinite branches fail at `p`. `∎`

**Corollary 5.3 (dead-end necessity; organizational reading).** In any computable tree fabric with conflict-robust `Nov` (hence `NGA^{∀∞∃}`), some finite admissible organization has no admissible one-step extension: the fabric cannot be total in its continuation/repair-by-extension structure. This is W6-D Prop. 2.4 restated in fiber/organization terms; it shows that the `Max_∞` restriction is not a technicality but the price of finite-program conflict-robust novelty.

**Scope.** The proof uses the tree/one-step-child form and an effective type assignment. For non-tree rooted configuration structures, infinite alphabets without effective enumeration, or non-effective `τ`, no general no-go is claimed here (open; cf. W6-D O-W6D-4 for the related `∀max` question).

### 5.2 Full-stage repair versus novelty

**Definition 5.4 (full-stage damage; observationally Markov construction) [D].** Let `G` be a generativity datum with finite-stage realizations `r_n`, observed types `b_n=Obs(r_n)`, an effective constructor `Φ` with `r_{n+1}∈Φ(r_n,θ_n)` (`θ_n∈Γ^{≤b}`), and a computable initial stage `r_0`/type `b_0`. Say `𝔇` contains the **full-stage deletion** if for every `n≥1` there is `δ_n∈𝔇` whose support is exactly the set of events introduced between `r_{n-1}` and `r_n` (so the damaged survivor is `r_{n-1}`). Call the construction **observationally Markov** if there is a total computable `Φ_obs` such that for every realized finite stage `r_n` and every `θ∈Γ^{≤b}` and every `r'∈Φ(r_n,θ)`,
\[
  \mathsf{Obs}(r')=\Phi_{\mathrm{obs}}(\mathsf{Obs}(r_n),\theta).
\]
(In `F_B`, `Φ(h(σ;f),a)` returns histories with observed type `v_{σa}`, so `Φ_obs(v_σ,a)=v_{σa}`; the observed transition depends on the fresh bit `a`.)

**Theorem 5.5 (full-stage local repair versus fresh-input dependence) [D].** Let `G` be a finite-stage generativity datum with computable seed `r_0`, observation `Obs`, an observationally Markov effective construction `Φ` (`Φ_obs` total computable, `b_0` computable), and a damage family `𝔇` containing the full-stage deletion `δ_n` for every `n`. Suppose `Rep^{loc}_{𝔇,𝒯}` holds with a deterministic repair map `ρ` that receives only the finite presentation of the damaged survivor and the public rule (no target fiber index, no stage index, no hidden store). Then:
1. **(No fresh-input dependence at the realized stage.)** For every realized finite stage `r_n` and all `θ,θ'∈Γ^{≤b}` and all `r'∈Φ(r_n,θ)`, `r''∈Φ(r_n,θ')`, we have `Obs(r')=Obs(r'')`; otherwise `r_n` is the same full-stage survivor of two admissible stage-`n+1` realizations with different target types, and the single map `ρ(r_n)` cannot lie in both fibers.
2. In the observationally Markov form this gives `Φ_obs(b_n,θ)=Φ_obs(b_n,θ')` for all realizable `b_n` and all `θ,θ'`. Picking a fixed `θ_0∈Γ^{≤b}`, the map `ψ(b):=Φ_obs(b,θ_0)` is total computable and, for every realized branch, `b_{n+1}=ψ(b_n)`; hence `b_n=ψ^{∘n}(b_0)` is computable from the finite data. Thus `Comp` holds and `ι=0` under any computable encoding; `Nov` fails.
3. Consequently, in the effective observationally Markov finite-stage class, full-stage local repair is incompatible with conflict-robust novelty. At the practical level, full-stage repair forces the constructor to ignore the fresh input at the observed type level; `F_B` escapes only because `𝔇_1` does **not** contain the full-stage deletion.

*Proof.* (1) Suppose `Obs(r')=b≠b'=Obs(r'')` for `r'∈Φ(r_n,θ)`, `r''∈Φ(r_n,θ')`. Deleting the stage-`n+1` events from either realization leaves the same survivor `r_n`; `Rep^{loc}` demands `ρ(r_n)∈ℜ_b∩ℜ_{b'}`, impossible for `b≠b'` (fibers `ℜ_b` are disjoint when `~` is decidable/canonical). (2) By (1) and observationally Markov, `Φ_obs(b_n,θ)` is independent of `θ`. `ψ` is total computable; induction on `n` computes `b_n` from `b_0` via `ψ`. A program prints the trace from the finite data with `K(T_n)≤L+K(n)+O(1)`, so `ι=0` and `Comp` holds. `∎`

**Remark 5.6 (why `F_B` escapes; non-Markov caveat).** In `F_B`, `𝔇_1` deletes at most one copy per block, so the full-stage deletion `δ_n` (all three copies of the latest block) is **not** in `𝔇_1`. With `𝔇_1` the repair map `ρ` uses the surviving block label `τ` (two copies remain) and restores the triple; with full-stage deletion, two branches `p↾(n−1)0` and `p↾(n−1)1` produce the same survivor but different targets, so no deterministic `ρ` restores both (lab: `100`/`101` witness). If the construction is not observationally Markov—i.e., the observed type `b_n` depends on hidden realization state not determined by `b_{n-1}` and `θ_n`—the fresh-input impossibility in (1) still holds at the realized-state level, but the type sequence need not be computable from `b_0` alone; such a hidden-state construction would have to carry its hidden dependence through earlier stages and is excluded from Theorem 5.5's conclusion by the explicit Markov hypothesis (open in general). This is the exact information-theoretic price of novelty: if the repair channel can erase the entire new distinction, the distinction cannot be recovered from the survivor; if one also wants an observed-type trace that depends on the fresh input, one must retain it outside the damage class.

### 5.3 The trilemma

**Corollary 5.7 (trilemma in the effective finite-stage/tree class) [D].** Consider the three conditions:
- **(T) Total continuation:** every finite admissible organization has an admissible strict extension (`TotCont`).
- **(R) Full-stage local repair:** `Rep^{loc}` for a damage family containing the full-stage deletion at every stage.
- **(N) Conflict-robust novelty:** on every infinite maximal history, `Nov_e` holds (positive rate + non-preprogramming), under `∀∞∃`.

Then:
1. `T ∧ N` is impossible in the computable tree-fabric class (Theorem 5.2).
2. `R ∧ N` is impossible in the effective observationally Markov finite-stage class with computable seed (Theorem 5.5).
3. `T ∧ R` with a computable seed is compatible with a preprogrammed tower/static repair, but then the trace is computable and `N` fails (Theorem 5.5 / W6-B Cor. 2.2).
Thus **no effective finite-stage realization in the stated classes satisfies all three**; `N` forces abandoning total continuation (dead ends are unavoidable in the tree class) and abandoning full-stage repair (some novelty witness must remain outside the damage budget). The positive `F_B` has `Nov` + bounded regenerative repair + persistence + bounded constructor, with `¬T` and `¬R_full`; it is the maximal weak package in this class.

*Proof.* Combine 5.2, 5.5, and the tower/static constructions. `∎`

**Remark 5.8 (productive vs regenerative repair).** W5 T12 Def. 1.4's repair is `<T>`-task preservation; in a tree fabric a repair can restore a previous shorter configuration (regressive) or require a strict extension (productive). Our Theorem 5.2 concerns productive continuation totality; Theorem 5.5 concerns erasing the entire newest stage. Regenerative repair of *old* structure can coexist with novelty (F_B); it just does not generate new types and cannot restore deleted novel information. This is the exact distinction between persistence/maintenance and generativity.

---

## 6. Algorithmic-statistics boundary: rate is not regularity

### 6.1 Structure function and meaningful information

Let `x` be a finite binary string of length `m`; let `h_x(α)=min{log|S| : x∈S⊆2^m, K(S)≤α}` be Kolmogorov's structure function (models are finite sets; `K(S)` is a shortest prefix program enumerating `S`). Vereshchagin–Vitányi define `h_x(α)` as Def. II.8 on p. 3269 and prove the two-part inequality `K(x)≤K(S)+log|S|+O(1)` (II.9) **[P]**. Equivalently, for every `S∋x` with `K(S)≤α`,
\[
  m-O(1)\le K(x)\le \alpha+\log|S|+O(1),
\]
so, whenever a model with `K(S)≤α` exists, `log|S|≥m−α−O(1)` and the *meaningful information* satisfies `m−h_x(α)≤α+O(1)`. If `x` is Martin–Löf random (`K(x)≥m−c`) and the model budget is `α=o(m)`, then any simple finite-set model containing `x` must be almost the entire space; meaningful information is `o(m)`. This is the exact formal core of Gell-Mann's informal statement that both a completely random string and a completely regular string have effective complexity near zero, with high effective complexity only in an intermediate regime **[P]**; Bennett's logical depth likewise separates “random/gibberish” (shallow, print program) and “trivial” from buried computation **[P]**.

### 6.2 Application to `E_{R_c}` and `F_B`

1. **Raw noise.** For `p∈[T]=R_c` or `2^ω\U_1`, the stage-`n` type code is the prefix `p↾n` (or a computable table encoding it). `K(p↾n)≥n−c`. For any low-complexity finite-set model budget `α=o(n)`, the inequality gives `h_{p↾n}(α)≥n−α−O(1)`, so meaningful information is `o(n)`: there is no simple non-trivial regularity in the type code. The positive rate `ι=1` is entirely raw incompressibility, not a low-complexity model structure. `E_{R_c}` therefore satisfies W6's strongest trace predicates while failing any meaningful-regularity test at `α=o(n)`.
2. **`F_B`.** `F_B`'s type codes are exactly the same `v_{p↾n}` (blocks are internal replica copies, not type coordinates), so the same inequality applies: adding the 3-copy repair layer does not create algorithmic regularities in the type code. This is consistent with its spectator description: `F_B` is `H(E_{R_c})`.
3. **Static regularity.** A fixed repetition pattern `0^n`, or a static block loop, has `h_x(α)=O(1)` for `α=O(1)` (the singleton-like model of the fixed pattern), so meaningful information is large in the bits-constrained sense but effective complexity is low because the model is trivial. This is why neither `K`-rate nor `meaningful bits` alone is a criterion of organization; both need a declared model class and a structural/task component.

### 6.3 Prior art on scalar measures; why a multi-component criterion is used

- **Assembly index** (Sharma et al. 2023): the assembly index is the shortest number of recursive construction steps from chosen building blocks; it is relative to the chosen building blocks/operations and “assembly index on its own cannot detect selection, but copy number combined with the assembly index can” (Nature 622, p. 322) **[P]**. This supports both the `Const_0` declaration (`Φ`/building blocks) and the refusal of a single assembly scalar.
- **Logical depth** (Bennett 1988): `depth_s(x)` is least time to compute `x` by a program compressible by at most `s` bits; the slow-growth law says deep objects cannot be produced quickly from shallow ones by deterministic processes (abstract p. 1) **[P]**. This is a dynamic-history measure, not a replacement for repair/closure; using it alone would privilege slow computation, not organization.
- **Effective complexity** (Gell-Mann 1995): algorithmic content of the regularities (the set of shared patterns), near zero for both random and completely regular, high in between (PDF pp. 2–3) **[P]**; model class/regularity choice is external. It gives a diagnostic target for a stronger "meaningful regularity" clause, not a decision procedure.
- **Open-endedness** (Banzhaf et al. 2016): variation (type-0, within model), innovation (type-1, changes model), emergence (type-2, changes meta-model); open-ended event/system definitions (Theory Biosci. 135, p. 153) **[P]**; novelty is explicitly relative to model and meta-model. This matches our requirement to declare `𝔅`, `Obs`, and `e` rather than claim an encoding-free score.
- **Organizational closure** (Mossio–Bich–Moreno 2013, §6, PDF p. 14) **[P]**: closure requires a set of constraints such that the boundary conditions required for another constraint's maintenance are determined by a constraint whose maintenance depends in turn on the first; this is the biological analogue of `Pers+Rep` coupling, but it is a qualitative mutual-dependence condition (not an algorithmic predicate). Fontana–Wagner–Buss's `strongly constructive` systems (Artificial Life 1, p. 216) **[P]** likewise distinguish specific construction from stochastic mutation; our `Const_0/Const_1` is a formal analogue, and `Rep` is the analogue of closure/repair.

### 6.4 Does `OG_0` meet the `DIRECTION.md` warning?

Partially. It refuses a single scalar (`Nov` splits into type-distinctness + rate + `¬Comp`; `Rep` and `Const_0` have separate quantifiers; `Pers` is structural), and it is satisfied by `F_B` while refuted by `E_{R_c}`, `W7` and static blocks. But it still admits spectator padding `H(F_T)` (Prop. 4.4), and its positive example has no meaningful regularity. Thus it is an exact boundary/diagnostic, not a completed criterion. A stronger criterion would add an explicit `Const_1`/relevance/meaningful-regularity conjunct; whether that class has a finite-program witness is open.

---

## 7. Encoding, resource, quantifier and non-claim ledger

1. **Carrier.** Rooted configuration structures / tree fabrics with decidable `T` and binary (or finite) alphabet; `Max_∞` per W5 T15 D1/W6-D §1.3; infinite configurations are declared histories, not limit points of a topology. No global clock, foliation, metric, dimension, lattice, topology, or event ontology beyond the declared configuration family.
2. **Types/encoding.** Canonical growing-interface static-port tables (W6-D D3) with unbounded interface arity `n`; `e(v_{p↾n})=1^n0(p↾n)`; `K=K_U` prefix complexity; `~` equality of canonical tables (conditional on EP1–EP3+ED); `GA`/`Nov` rate coding-relative; `NGA` noncomputability representative-independent under effective recoding (W5 T15 EP2/EP3). No encoding-free rate or organization claim.
3. **Interface/resource.** Interface arity grows with stage; no bounded-alphabet, bounded-interface, bounded-volume, or ULRF claim. `F_B` uses infinite replica indices `r∈ω`; the finite lab truncates at 3 blocks and bounded depths. Cost includes `T` decidability, `e`, machine `U`, fresh-bit bound `b=1`, damage class `𝔇_1` (≤1 per block), and repair copies `3`.
4. **Quantifier.** `∀∞∃` over `Max_∞` with non-vacuity; finite dead-end histories are excluded by definition but counted in the lab and in `TotCont` no-go. `∀max` fails on `F_T`/`F_B` because dead ends exist. `∃∃` is weaker; `det/act` with computable pointed history is excluded by W5 T15 Thm S1. Almost-sure semantics with a supplied measure is not used.
5. **Repair.** `Rep^{loc}` is a uniform deterministic map from the damaged survivor and public rule to `𝒯∩ℜ_{b_n}`; no target-fiber oracle. `𝔇_1` = at most one deletion per block; the map also works for ≤2; `𝔇_full` (all three copies of the latest block) is not repairable by a survivor-only map and triggers Thm 5.5. Regenerative repair of old structure is not productive novelty.
6. **Construction.** `Const_0` allows `b` fresh symbols per stage from a finite alphabet and an effective schema `Φ` computed from the finite program; `b=0` deterministic yields preprogrammed traces (W6-B Cor. 2.2). `Const_1` (interactional) and meaningful-regularity clauses are optional/open and are not claimed for `F_B`.
7. **Choice.** No choice principle beyond classical recursion theory; greedy path is explicit primitive recursion; König's lemma only inherited where cited (I2). No BPI/Tychonoff claim in this lane (the T12 compactness results are not used).
8. **Not claimed:** any ULRF table; any bounded-interface or finite-alphabet local-rule realization of `F_B`; any physical, quantum-gravity, curvature, dimension, biological agency or selection claim; any claim that `OG_0` is a complete criterion of organization; any novelty/priority claim for standard ingredients (tree fabrics, Kolmogorov complexity, structure function, assembly index, closure).

---

## 8. Failures, limits, open problems

1. **Weak criterion admits spectator stacks.** Prop. 4.4: `OG_0(H(T))⇔GA^{∀∞∃}(F_T)`; `H(E_{R_c})=F_B` satisfies all components. So `OG_0` is a boundary/diagnostic, not sufficient for non-spectator organization. Failure to note this would be a conceptual overclaim.
2. **Interactional closure is not settled.** `Const_1`/`Rel` needs an encoding-independent definition of “the new type depends jointly on prior modules and the fresh input” and a non-vacuous witness. Our `F_B` is spectator-factorized; no finite-program `OG_1` witness is built. It is also unclear whether any `Const_1` witness avoids the no-gos; it must still accept dead ends or non-effective data by Thms 5.2/5.5.
3. **No-go scope.** Thm 5.2 is for computable tree fabrics with effective type maps; non-tree rooted configuration structures, infinite alphabets, non-effective `T`/`τ`, or oracle-labelled types are outside its proof (W6-D O-W6D-4 remains open for the analogous `∀max` question). Thm 5.5 is for finite-stage effective constructions that are observationally Markov with a computable seed and a repair map without hidden memory; a non-Markov hidden-state construction, an external stream or a noncomputable seed/controller can violate it (and is explicitly non-intrinsic).
4. **ULRF/bounded interfaces.** No uniform finite local-rule table, bounded alphabet, bounded interface or bounded volume realization is constructed; `F_B` uses `n` output ports at stage `n` and infinite replica indices. The inherited universal-simulation architecture of W5 T15/W6-D is not hand-verified. ULRF compilation remains `[O]`.
5. **Meaningful organization.** The structure-function inequality (§6) formalizes why `GA`-rate and `F_B` are not low-complexity regularities; but defining a *multi-component* condition that combines meaningful regularity with persistence/repair without collapsing to a scalar or to a trivial skeleton is open. The finite/infinite gap in `h_x(α)` and the choice of model class are not resolved here.
6. **Encoding dependence.** `Nov` and `GA` are relative to `e` and interface growth; `NGA` needs decidable `~` (W5 T15 EP1–EP2) and can collapse without it (W6-D Thm 5.4). The criterion is therefore not encoding-free; a representation-invariant organization predicate remains open.
7. **This lane's redirection.** Given Prop. 4.4 and the no-gos, further work on trace complexity or single proof layers is unlikely to settle organization; the productive target is an exact interaction/meaningfulness condition with a non-vacuous witness and a matching boundary, compared across realization classes (including non-tree and operator-valued).
8. **What would count as failure for this lane.** Showing that every finite-program `OG_0` witness is spectator-factorized (we have shown every *hardened* one is; not every one); or that `OG_0` is equivalent to `GA^{+}` under a fixed padding; or that `Const_1` is vacuous/encoding-dependent for all non-trivial definitions; or that our no-go proofs assume away the only non-trivial cases. These are recorded risks, not resolved.

---

## 9. Evidence ledger

**Primary sources fetched and read in this pass [P].**
1. **N. K. Vereshchagin and P. M. B. Vitányi, “Kolmogorov’s Structure Functions and Model Selection,” *IEEE Transactions on Information Theory* 50(12) (December 2004), 3265 ff., DOI 10.1109/TIT.2004.838346.** PDF fetched from `https://www.cwi.nl/documents/199319/structure.pdf` (also arXiv cs/0204037). Read: abstract/§I p. 3265 (structure function, model selection); §II-D “Meaningful Information” pp. 3267–3268; Definition II.1 (prefix Kolmogorov complexity) p. 3267; random deficiency II.6 p. 3268; Definition II.8 (structure function `h_x(α)`) p. 3269; two-part inequality II.9 p. 3269. Used in §6.1.
2. **M. Gell-Mann, “What is Complexity?” *Complexity* 1(1) (1995), reprint, 9 pp.** PDF fetched from `https://www.cs.unm.edu/~wjust/CS523/S2018/Readings/Gell-Mann.pdf`. Read: PDF p. 2 (AIC of random string maximal, not a good complexity measure; “something almost entirely random…effective complexity near zero”); PDF p. 3 (“So would something completely regular…”; “Effective complexity can be high only a region intermediate between total order and complete disorder”; effective complexity = AIC of description of regularities); PDF p. 5 logical depth context. Used in §1.2, §6.1–6.3.
3. **C. H. Bennett, “Logical Depth and Physical Complexity,” in *The Universal Turing Machine — A Half-Century Survey*, ed. R. Herken, Oxford University Press (1988), pp. 227–257.** PDF fetched from `https://web.cs.ucdavis.edu/~doty/papers/LogicalDepthAndPhysicalComplexity.pdf`. Read: abstract p. 1 (depth definition and slow-growth law); §1 pp. 2–5 (algorithmic information, depth vs randomness/regularity). Used in §6.3.
4. **W. Fontana, G. Wagner, and L. W. Buss, “Beyond Digital Naturalism,” *Artificial Life* 1 (1994), 211–227.** PDF fetched from `https://static1.squarespace.com/static/60230b4f13f2b910c21b0b95/t/604161d75b97b50af76b1863/1614897625586/Fontana-et-al-1994.pdf`. Read: p. 214 (organization as set continuously regenerating itself by internal transformation pathways; self-maintenance vs reproduction); p. 216 (weakly constructive = stochastic mutation vs strongly constructive = specific construction; “An organization is defined in terms of a strongly constructive model: a system of transformations”). Used in §1.2, §6.3.
5. **M. Mossio, L. Bich, and A. Moreno, “Emergence, Closure and Inter-level Causation in Biological Systems,” *Erkenntnis* (2013), DOI 10.1007/s10670-013-9507-7.** PDF fetched from `https://www.ias-research.net/wp-content/uploads/2018/02/mossio_bich_moreno_2013.pdf`. Read: §6 and the formal closure characterization, PDF p. 14 (a set of constraints such that the boundary conditions required for maintenance of one are determined by another whose maintenance depends in turn on the first; collective self-maintenance). Bibliographic reference to Mossio & Moreno (2010), *History and Philosophy of the Life Sciences* 32(2–3):269–288, verified via search record only (not full-text read). Used in §1.2, §6.3.
6. **W. Banzhaf et al., “Defining and simulating open-ended novelty: requirements, guidelines, and challenges,” *Theory in Biosciences* 135(3) (2016), 131–161, DOI 10.1007/s12064-016-0229-7.** PDF fetched from `https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf`. Read: abstract p. 131; pp. 132–136 (model/meta-model relativity); summary p. 153 (variation type-0, innovation type-1, emergence type-2; open-ended event/system); pp. 154–157 discussion and challenges. Used in §1.2, §6.3.
7. **A. Sharma, D. Czégel, M. Lachmann, C. P. Kempes, S. I. Walker, and L. Cronin, “Assembly theory explains and quantifies selection and evolution,” *Nature* 622 (2023), 321 ff., DOI 10.1038/s41586-023-06600-9.** PDF fetched from `https://www.nature.com/articles/s41586-023-06600-9.pdf`. Read p. 321 abstract/introduction; p. 322 (assembly index = shortest number of recursive construction steps from chosen building blocks; “assembly index on its own cannot detect selection, but copy number combined with the assembly index can”). Used in §1.2, §6.3.
8. **Search leads only [S], not load-bearing:** Gell-Mann & Lloyd 1996 DOI; Mossio & Moreno 2010 full text; Montévil & Mossio 2015 closure-of-constraints PDF (fetch returned 404; search excerpt quoted the formal dependent/generative conditions but is not used as primary evidence). No claim rests on these leads.

**Inherited internal records read in this pass [W5]/[W6].** `DIRECTION.md`; `WAVE7_BRIEF.md`; W5 `T3_conflict_generativity_boundary.md` (semantic ladder, C4, `GA^∀max` open boundary); W5 `T15_generativity_semantics_presentability.md` (six semantics, `Max_∞`, `Pre`, `NGA`, EP1–EP3/ED, density/EEP); W5 `T12_dynamic_cofinal_obstructions.md` (Def. 1.4 repair, finite witnesses); W6-B `W6-B_cofinal_accumulation.md` (Thm 1, Cor. 2.2, Thm 5, Thm 6, Thm 8); W6-D `W6-D_conflict_generativity.md` (D2–D4, Thm 2.1, Prop. 2.4, Thm 2.5, Thm 3.1, Thm 3.2, Thm 4.4, Thm 5.4, §9.3 correction); W6-J `W6-J_fresh_synthesis.md` §§4–5 and §8 reconciliation; W6 synthesis status lines for context. No prior-wave file modified.

**Search queries this pass [S].** Structure function/meaningful information; effective complexity; organizational closure Mossio–Moreno; Fontana–Buss construction/closure; open-ended novelty Banzhaf; Bennett logical depth; assembly index Sharma; self-maintenance repair closure. Search results were leads only; primary PDFs above were fetched and read at the stated locators.

---

## 10. Files, commands, validation, manifest

**Created files.**
- `notes/computation_as_spacetime/wave7/W7-F_organized_generativity.md` (this file).
- `experiments/computation_as_spacetime/wave7/W7_F_organized_generativity/w7f_lab.py` (deterministic stdlib producer).
- `experiments/computation_as_spacetime/wave7/W7_F_organized_generativity/results.json` (producer output, deterministic).
- `experiments/computation_as_spacetime/wave7/W7_F_organized_generativity/tests/test_w7f_lab.py` (independent unittest checker).
- `experiments/computation_as_spacetime/wave7/W7_F_organized_generativity/README.md`.

**Commands run.**
```bash
cd experiments/computation_as_spacetime/wave7/W7_F_organized_generativity
python3 w7f_lab.py
python3 -m unittest discover -s tests -v
```
Producer exit 0; `results.json` has `all_checks_pass: true` and SHA-256 `151569318e460ede22467994132caaba3abc9bde342a7a77a1a9d8bd45ec5edd`; two runs under `PYTHONHASHSEED=1` and `PYTHONHASHSEED=2` were byte-identical; independent checker passes 8 tests (`test_toy_tree_structure`, `test_greedy_no_go_census_depth3`, `test_block_stack_census`, `test_repair_budgets`, `test_full_stage_deletion_ambiguous`, `test_separation_equal_proxies`, `test_self_delimiting_trace`, `test_results_json_summary`).

**Lab evidence summary [E].** Toy complement tree `S={"00":1,"01":1}` depth 5: `33` nodes, `34` configurations (empty + 33 chains), `1` interior dead end `"0"`, `16` depth-5 boundary nodes, greedy path stalls at `"0"`. All `676` depth-≤3 downward-closed binary trees enumerated; `255` have no interior dead end; greedy path reaches depth in all `255` (`0` violations). Block-stack over the toy tree: `33` nodes/configurations, `96` events, `17` maximal finite configurations, persistence step check passes on every tree edge, `1` fresh bit per step. Repair: all `64` patterns with ≤1 deletion per block and all `343` patterns with ≤2 deletions per block repaired; full deletion of the latest block gives identical `6`-event survivor for `100` and `101` with distinct `9`-event histories and local repair does not restore either (`deterministic_map_can_restore_both=false`). Trace encoding `e(p)=1^{|p|}0p` injective, parser passes all prefixes to length `10`, `n`-block length formula `n(n+2)`. All checks pass. The lab computes **no** Kolmogorov complexity, randomness, infinite path or `h_x(α)`; those claims are hand proofs in §§3–6 with the primary sources above.

**Residual risks.** (1) `OG_0` is weak and admits spectator stacks (Prop. 4.4); it must not be cited as a complete organization criterion. (2) `Const_1`/relevance is only an open option; no exact definition or witness. (3) No-gos are for tree/staged effective classes; non-tree/infinite-alphabet/oracle cases not covered. (4) No ULRF/bounded-interface realization; `F_B` uses unbounded interface arity and infinite replica sets. (5) Encoding/cost dependence is explicit; no encoding-free claim. (6) No physical/biological/agency/selection claim; Fontana/Mossio/Banzhaf are conceptual prior art only.

**Manifest.** No prior file modified; no commit; no staged files. New Wave-7 note + lab only. (During this pass the working tree also carried concurrent Wave-7 Lean edits under `proofs/lean/CausalFabric/` from another lane; they were not read, edited or staged by this lane and are outside this manifest.)
