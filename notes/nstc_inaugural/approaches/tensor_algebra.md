# Tensor/Algebra/Combinatorics Approach — Foundational Memo (NSTC Inaugural, Wave 1)

Lane: **Tensor geometry, algebra and combinatorics** (roster row "Tensor/algebra/combinatorics
approach"). Owned path: `notes/nstc_inaugural/approaches/tensor_algebra.md` (this file only).
Base commit at time of writing: `fd78f10`. Sibling lanes are read as committed text only and are
never edited here.

## 0. Scope, method, and honesty ledger

This memo is a **foundational formulation**, not a theorem paper. Its deliverables are:

1. Precise definitions of the candidate algebraic/combinatorial bridges between *static
   behavior* and *causal-resource realization* (§2).
2. A certified inventory of what is already exact — inherited committed results (cited with
   paths, to be independently audited before load-bearing reuse) and **three new exact pilots
   run in this lane** (§3, scripts and outputs in §9).
3. A precise accounting of **what information is destroyed by forgetting causal structure**
   (§4), with certified instances at each destruction level.
4. Candidate bridge hypotheses `TA-H1..H7` (§5) and **exact finite candidate
   models/experiments `TA-E1..E12`** (§6) — the executable programme of this lane.
5. Explicit nonclaims and limitations (§7).
6. A verified prior-art map with exact URLs/DOIs/theorem labels from fresh `web_search`
   verification runs (§8), keeping the program's distinctions among established literature,
   independent rediscovery, new formulation, and speculation.

Arithmetic discipline: all lane computations are exact (Python `int`, `fractions.Fraction`,
GF(2) bit operations; exact sign comparison in the Q-span of log-primes via unique
factorization). No floating point, no randomness, no wall clock, no third-party libraries.
**What I ran:** the three pilots `TA-P1`, `TA-P2`, `TA-P2c` (§9). **What I only inspected as
committed text:** all Round-16..37 results cited with paths. Committed numbers are labeled
`[committed]` and were not re-verified here except where explicitly stated.

---

## 1. The lane question and the bridge thesis

The program asks which properties of spacetime are deducible from the computations that must
occur within it. This lane's slice of that question:

> **Lane question (LQ).** A *causal presentation* is a concrete machine: wiring, layout,
> scheduling, local state, local transitions. A *static behavior* is what an observer can
> measure without access to the presentation's causal interior: input–output tables, supports,
> correlation/entropy data, cut spectra of boundary tensors, asymptotic rates. Which
> algebraic/combinatorial structures (tensor factorizations and networks, algebraic geometry,
> asymptotic spectra, matroids, polymatroids, entropy regions, process tensors) form
> *precise bridges* between the two — i.e., which static invariants determine, bound, or
> provably fail to determine which causal resources?

The bridge thesis, to be attacked rather than assumed:

> **Thesis (T).** Causal realization *is* factorization: a causal presentation of a behavior
> is a factorization of the behavior object (table / tensor / process tensor / power series)
> through intermediate objects subject to causal constraints (order, locality, memory,
> communication). Static invariants are then coordinates on the quotient of presentations by
> the "forgets-causal-structure" equivalence, and each algebraic theory above is a candidate
> coordinate system. The scientifically decisive facts are (i) *determinacy theorems* — where
> the quotient map is injective on resources; (ii) *blindness theorems* — where entire
> invariant classes provably cannot see a resource; and (iii) *fiber characterizations* —
> exactly how much causal structure the static data leaves undetermined.

Both directions already have certified anchors in this repository. Blindness: the committed
Round-18 pair — two ring machines with identical complete labeled boundary spectra on all
`2^{2n}-2` cuts (even local-unitary equivalent) but radius `1` vs `⌊(n−1)/2⌋`, communication
`3n` vs `Θ(n²)`, streaming memory `4` vs `2^{2⌊(n−1)/2⌋}` (`manuscript_cellular_spacetime.md`).
Determinacy: the classical realization theorems (Kalman/Ho, Carlyle–Paz, ε-machines,
Curtis–Hedlund–Lyndon, QCA localizability; §2.4, §8). The lane's job is to convert this
polarization into a general theory of *where* the boundary between rigid and loose sectors
runs.

---

## 2. Definitions

All models are finite and exact unless stated. Every definition names its resource conventions
and hidden assumptions (per `ASSUMPTIONS.md` ledger discipline).

### 2.1 Static side: behavior objects and their invariants

**D1 (Behavior table / boundary tensor).** Fix finite sets: input wire-index set `W_in`,
output set `W_out`, alphabet `Σ`. A *behavior table* is `T : Σ^{W_in} → Σ^{W_out}` (deterministic
map) or, with probabilities, a stochastic kernel. The *boundary tensor* of a linear map
`M : F^n → F^n` over `F = GF(2)` is the graph tensor `T_M = Σ_{x∈F^n} |x⟩⊗|Mx⟩ ∈ (F^2)^{⊗2n}`,
equivalently the indicator of the *graph code* `C_M = {(x, Mx) ⊆ F^{2n}}` — a binary linear
code with `dim C_M = n` when `M` invertible. (Committed form: `experiments/matroids/notes.md`
L2-001–L2-003; Round-16 `round16_ca_lab`.)

**D2 (Complete labeled cut spectrum and λ).** For a subset `U ⊆ W` of the `2n` boundary wires
(`W = W_in ⊔ W_out`), the *flattening* `M_U` of `T_M` across `U | W∖U` has rank over `F`
determined by the *matroid connectivity function*
`λ_M(U) = r_M(U) + r_M(W∖U) − r_M(W)`,
where `r_M(S) = dim proj_S C_M` is the rank function of the binary matroid represented by
`C_M`. For graph codes the committed flattening identity gives `log_2 rank(M_U) = λ_M(U)` with
flat spectra `2^{−λ}` (L2-001). The *complete labeled spectrum* is the function
`U ↦ λ_M(U)` (all cuts), plus, in the committed Round-18 model, the flat Gram spectra. Two
behaviors are *spectrally indistinguishable* iff their complete labeled spectra coincide.
Standard matroid fact used throughout: `λ_{M*}(U) = λ_M(U)` for the dual matroid
`r_{M*}(S) = |S| − r_M(W) + r_M(W∖S)`.

**D3 (Support, mask, and the cyclic algebra).** On the ring `Z_n` over GF(2), a *mask* is a
polynomial `p ∈ GF(2)[S]/(S^n−1)` with support `supp p ⊆ Z_n`; the transfer matrix
`M_p` acts by `(M_p x)_i = Σ_{e∈supp p} x_{i+e}`. Rule 150 is `p = 1+S+S^{−1}`; for `3 ∤ n`,
`p` is a unit and `q = p^{−1} = 1 + Σ_{i=1}^{k}(S^{3i}+S^{−3i})` (`n = 3k+r`, `r∈{1,2}`)
[committed Round-18, `round18_ca_spacetime`; independently re-derived at `n=5,7` in TA-P1].

**D4 (Tensor factorization and networks).** For `T ∈ V_1⊗⋯⊗V_m`, *tensor rank* `R(T)` is the
minimal number of simple tensors summing to `T`; *border rank* `R̄(T)` is the minimal `r` with
`T` in the closure of the set of rank-`r` tensors (secant-variety membership; Landsberg GSM 128,
Comon–Golub–Lim–Mourrain 2008 for the symmetric case). A *tensor network* is a multigraph `G`
with bond dimensions `r_e` and local tensors; it *realizes* `T` if contracting `G` yields `T`.
The *bond profile* `(r_e)` is a resource vector: bonds across a causal cut are communication;
bonds along a time direction are memory. Contraction cost is governed by treewidth
(Markov–Shi 2008: simulation cost `T^{O(1)}·e^{O(treewidth)}`).

**D5 (Polymatroids and the entropy region).** A function `ρ : 2^{[n]} → ℝ_{≥0}` is a
*polymatroid* if `ρ(∅)=0`, monotone, submodular. The *entropy region* `Γ*_n` is the set of
entropic vectors `(H(X_S))_{S⊆[n]}`; its closure `Γ̄*_n` is a closed convex cone containing the
*linear rank region* (subspace arrangements, `ρ(S)=dim Σ_{i∈S} V_i`). `Γ_n ⊇ Γ̄*_n` is the
polyhedral *Shannon cone* (elementary inequalities). Established structure: `Γ̄*_n` is strictly
smaller than `Γ_n` for `n≥4` (Zhang–Yeung 1998 non-Shannon inequality); `Γ̄*_n` is **not
polyhedral** for `n≥4` (Matúš 2007: infinitely many independent linear information
inequalities); Ingleton's inequality separates linear-rank from entropic for `n≥4`
(Ingleton 1971); entropic ↔ group inequalities (Chan–Yeung 2002).

**D6 (Asymptotic spectrum / Strassen preorder).** On a commutative semiring `S` of behavior
objects with preorder `≥` (realizability with padding, Strassen 1988: tensor restriction
`T' ⊴ T`), the *asymptotic preorder* is `T' ≳ T iff ∃N: (T')^N ⊒ T^N` up to subexponential
slack. Strassen's spectral theorem: the preorder is exactly characterized by evaluation at all
points of the *asymptotic spectrum* `X(S)` — additive, monotone, `⊔`/`⊗`-multiplicative
functionals; `R̃(T) = max_x x(T)`, `Q̃(T) = min_x x(T)`. Established instances and
generalizations: universal points via quantum functionals (Christandl–Vrana–Zuiddam, JAMS
2023); connectedness of the spectrum (Zuiddam, arXiv:2611.34664, unrefereed v1); abstract
Strassen-preordered-semiring theory (Fritz arXiv:1810.08667; Vrana, Order 2021); the graph
spectrum / Shannon-capacity instance (Zuiddam, Combinatorica 2019).

**D7 (Process tensors / combs — multi-time static behavior).** For a process observed at `K`
ordered interfaces, the *process tensor* (Pollock et al., PRA 97, 012127 (2018)) or *quantum
comb* (Chiribella–D'Ariano–Perinotti, PRL 101, 060401 (2008)) is the single tensor `J_{K:0}`
such that any preparation at the interfaces yields the joint statistics by contraction with
control operations. Classically it is the complete multi-time conditional table
`P(y_0..y_K | x_0..x_K)`. It is the maximal static behavioral object: it forgets *which causal
order* generated it (cf. process matrices without definite causal order, Oreshkov–Costa–Brukner
2012 — sibling lane `prior_art/causal_inference_contextuality.md`).

**D8 (Static shadows).** For a machine with residual set `R`, actions `A`, per-residual
outputs `O(q)∈Σ^2` and availability masks `mask_q ⊆ A` (the committed Round-26+ spec format),
define observable random variables on the uniform residual space: `X_a(q) = 1[a ∈ mask_q]`,
`O_i(q)`. The **level-0 static shadow** is the partition of `R` generated by all `X_a, O_i`.
Its invariants: class counts `c(S)` (integer, "organization cost units" of Round-19) and the
exact entropy vector `H(S)` (entropic units).

### 2.2 Causal side: presentations and resources

**D9 (Cyclic presentations and their resources).** A *presentation* of a ring machine is a
mask `p` plus a layout. Resources [committed Round-18 model]: fixed-layout causal radius
`ρ(p)` (max cyclic distance of `supp p`); layout-minimized radius `ρ_circ(p)` (minimum of
`ρ` over the `Aff(Z_n)` orbit `S ↦ S^a`, `gcd(a,n)=1`); one-layer depth; nearest-neighbor
range-capped depth; fixed-layout communication volume `Ω = n(2ρ+1)` [committed convention,
matching `manuscript_cellular_spacetime.md` Table]; per-cell read count `n·|supp p|`; causal
streaming memory `q_min` (Myhill–Nerode residuals, model T4). All are charged to declared
parties; no clock is assumed beyond the declared layered model.

**D10 (Two-component operational networks).** The committed Round-26..37 model: components
`i∈{0,1}` with `n_i` local states, shared actions `A`, per-state local outputs, per-state
local transition tables, support families `X_s, Y_t ⊆ R` (distinct, output-constant, covering,
initial-support and target-closure conditions), guard equation
`mask_a(q) = ready_0(s,a) ∧ ready_1(t,a)`, functional refinement, reachability from `(q0,0,0)`,
and the *lossless* fiber-box condition `E_q = A_q × B_q`. Resource: profile `(n_0,n_1)`,
peak `max`, total `Σ`. [Committed: `experiments/round26_round30` (exact tuple solver),
Round-32 counterexample errata, Round-34 lossless synthesis, Round-37 width hierarchy.]

**D11 (SSR — Static Snapshot Realizability; new declared relaxation, this memo).** Drop from
D10 everything temporal: keep only per-residual snapshot equations. An *SSR witness* at
profile `(n_0,n_1)` is: assignments `s : R → [n_0]`, `t : R → [n_1]`, output functions
`out_i`, guard functions `ready_i(·,a) ∈ {0,1}`, such that for every residual `q`:
`out_0(s(q)) = O_0(q)`, `out_1(t(q)) = O_1(q)`, and for every action `a`:
`ready_0(s(q),a) ∧ ready_1(t(q),a) = X_a(q)`. **No step table, no transitions, no refinement,
no reachability.** SSR is deliberately weaker than the committed operational semantics; every
SSR necessary condition transfers to D10, and every D10 realization restricts to an SSR witness.
SSR is the exact formalization of "the observer who can see one complete configuration
snapshot (outputs + availability) but no dynamics."

**D12 (Resource functionals and the forgetful map).** Let `P` be the class of causal
presentations, `B` static behaviors, `β : P → B` the behavior map, `I : B → V` a static
invariant (spectrum, entropy vector, matroid, class counts, asymptotic spectrum). Resource
functionals `ρ : P → ℕ^k`. Define the *fiber spread*
`Δ_I(ρ) = sup{ρ(p)/ρ(p') : I(β(p)) = I(β(p'))}` (value `∞` allowed).
`I` *determines* `ρ` iff `Δ_I(ρ) = 1`; `I` is *blind* to `ρ` iff `Δ_I(ρ)` is unbounded.
This memo's certified instances: `Δ_spectrum(ρ) = ⌊(n−1)/2⌋` on the committed Round-18 class
(radius units; `[committed]`, re-instantiated TA-P1), and `Δ_shadow(total states) = 6/5`
on the Round-32 witness (level-0 shadow vs committed operational minimum; TA-P2/P2c).

### 2.3 Resource conventions (declare per experiment)

| Resource | Unit | Charged to | Convention source |
|---|---|---|---|
| Causal radius `ρ`, `ρ_circ` | cells | layout owner | Round-18 |
| Communication `Ω` | bits-crossings/layer | wiring owner | Round-18 `n(2ρ+1)` |
| Local states `n_i` | states (peak/total) | components | Round-26+ |
| Streaming memory `q_min` | residual classes | transducer | Round-18 T4 |
| Message size | `log2` class counts | edge | Round-19 |
| Bond dimension `r_e` | integers (exact ranks) | network owner | D4 |
| Clock/phase | explicit bits | declared party | G1/A3 census |

### 2.4 The determinacy counter-hierarchy (rigid sectors)

Established theorems where behavior *does* determine causal structure (all verified §8):
linear systems: minimal state dimension = rank of the block-Hankel matrix of Markov
parameters (Kalman 1963; Ho–Kalman 1966); stochastic processes: realizable by a finite
probabilistic automaton iff the word-probability function has finite "rank" (Carlyle–Paz 1971;
Jaeger's OOMs 2000 re-derive the linear-algebraic characterization); predictive machines: the
ε-machine (causal states = equivalence classes of histories with equal future conditionals)
is the minimal unifilar predictor and is a function of behavior (Crutchfield–Young 1989);
symbolic dynamics: shift-commuting continuous maps *are* local sliding-block rules
(Curtis–Hedlund–Lyndon; Hedlund 1969); quantum: unitarity + bounded-speed causality on a graph
forces a local quantum-circuit form (Arrighi–Nesme–Werner, arXiv:0711.3975); automata: every
finite machine decomposes as a cascade (wreath product) of prime groups and resets determined
by its transformation semigroup (Krohn–Rhodes 1965). These are the *positive* bridge theorems;
the program's nonlinear/coordination sectors (D10, D11) are where fibers explode.

---

## 3. Certified bridge inventory

### 3.1 Inherited committed results (cite; independent re-audit pending — do not reuse load-bearing without audit)

| # | Fact | Status | Path |
|---|---|---|---|
| C1 | Rule-150 pair `P_n/Q_n`: identical complete labeled spectra on all `2^{2n}−2` cuts; H^{⊗2n} LU-equivalence; radius `1` vs `⌊(n−1)/2⌋`; `ρ_circ` `1` vs `⌊(n−1)/3⌋`; `Ω` `3n` vs `Θ(n²)`; streaming memory `4` vs `2^{2⌊(n−1)/2⌋}` | committed | `manuscript_cellular_spacetime.md` |
| C2 | Graph-code flattening identity `log2 rank = λ_M`, flat spectra `2^{−λ}` | committed | `experiments/matroids/notes.md` L2-001 |
| C3 | CA additive cut formula `rank_Q = 2^{λ_M(U)}` and locality bound (211,440 cuts, 0 violations) | committed | STATUS.md Round-16 `round16_ca_lab` |
| C4 | Matched-profile tensor pairs with rank separation: `D_2/U_2` (ranks 2/3, identical complete profiles), `Y_3/U_3` (3/4) | committed | STATUS.md Round-16/17 |
| C5 | Linear factorization theorem (rowspace/ker forms), representable-polymatroid realization, field-dependent representability (`U_{2,4}`), 8-point Ingleton-violating class-count witness, "flattening ranks are not a polymatroid", "log class-count submodularity lost for nonlinear partitions" | committed | `experiments/round19_algebra/notes.md` |
| C6 | Causal compatibility memory law `S ≥ q^{2D}`, capacity `M_q(D) = (q+1)q^D` with saturation analysis | committed | `manuscript_round25_memory.md` |
| C7 | Round-32 counterexample: `k=2, R=7, A=7` witness; marginal minima `(3,3)`; `pair_count=4, gc_pairs=0, joint=True` — joint realizability without all-pair GC; support intersections strictly larger than realized joint residuals; retraction of minimal-profile factorization necessity | committed | `notes/round26_round32_counterexample_errata.md` |
| C8 | Round-34: for the C7 witness, unrestricted feasible iff `b1≥3 ∧ b2≥3` (min `(3,3)`, total 6); lossless iff `(b1≥6,b2≥3)` or `(3,6)` (min total 9); correlation-elimination premium `+3` states; Lean necessary filters (pairwise intersections ≤1, initial singleton, all-pair GC) | committed | `notes/round26_round32_round33_round34_manuscript.md` |
| C9 | Round-37: arbitrary-width consistency; survivor counts widths 0..4 = `937/835/833/833/825`; least benchmark-sufficient width 4; Lean `accept_arbitrary_width_nesting`, full-width acceptance ⇒ genuine lossless realizability | committed | `notes/...round37_manuscript.md` |
| C10 | Asymptotic-spectra prior art internally verified (CVZ JAMS Theorem 1.1, gauge points, Prop 1.6 `Q̃=min/R̃=max`; DM18 maxrank/ncrank; Landsberg 111-algebra Thm 7.4; VZ26 connectedness) | committed | `experiments/round18_spectral_no_go3/notes.md` §8 |

### 3.2 New exact pilots run in this lane

**TA-P1 — Dual-code mechanism and causal divergence at `n=5,7`** (self-contained; scripts §9.1).

Setup: `p = 1+S+S^{−1}` on `Z_n` over GF(2); `q` computed by brute-force inverse over all
`2^n` polynomials (independently re-deriving the committed inverse formula at `n=5,7`).

Results (all exact, machine-checked):

| quantity | `n=5` (`p` / `q`) | `n=7` (`p` / `q`) |
|---|---|---|
| `p·q = 1` in `GF(2)[S]/(S^n−1)` | verified | verified |
| `supp` | `{0,1,4}` / `{0,2,3}` | `{0,1,6}` / `{0,1,3,4,6}` |
| `M_p, M_q` symmetric | yes / yes | yes / yes |
| dual-code identity `C_{M_q} = C_{M_p}^⊥` (`M_q^T M_p = I`) | verified | verified |
| `λ_p(U) = λ_q(U)` all wire subsets | 1023/1023 equal | 16383/16383 equal |
| fixed-layout radius `ρ` | `1` / `2` (= `⌊4/2⌋`) | `1` / `3` (= `⌊6/2⌋`) |
| `ρ_circ` (min over units `a`) | `1` / `1` (= `⌊4/3⌋`; best `a∈{2,3}`) | `1` / `2` (= `⌊6/3⌋`; best `a∈{2,5}`) |
| mask weight `|supp|` | `3` / `3` (equal!) | `3` / `5` |
| per-cell read count `n·|supp|` | `15` / `15` (equal!) | `21` / `35` |
| committed `Ω = n(2ρ+1)` | `15` / `25` | `21` / `49` |

Findings:

- **One-line proof of the committed spectral blindness, in cut-rank form.** Since `M_p` is
  symmetric and `M_q = M_p^{−1}`, `C_{M_p}^⊥ = {(M_p v, v)} = {(x, M_q x)} = C_{M_q}`; and
  `λ` is dual-matroid invariant. Hence the complete labeled cut spectra coincide for **every**
  `n` with `3 ∤ n` — an independent re-derivation of C1's spectral half in the linear-code
  cut-rank form, machine-checked at `n=5,7`. This identifies the exact algebraic mechanism:
  *inversion is matroid duality*. (C1's stronger Q-level LU statement remains the committed
  reference.)
- **New observation:** at `n=5` the pair is blind even to *wiring counts*: equal mask weight
  (3) and equal per-cell read count (15), yet fixed-layout radius `1` vs `2`. The geometry of
  wiring — not its amount — carries the causal cost. At `n=5` `ρ_circ` also coincides
  (`1`/`1`); the layout-invariant separation first appears at `n=7` (`1` vs `2`), matching
  the committed `1` vs `⌊(n−1)/3⌋` law.
- Committed causal streaming memory (`4` vs `2^{2⌊(n−1)/2⌋}`) is `[committed]`, not recomputed.

**TA-P2 — Level-0 static shadow of the certified Round-32 witness** (scripts §9.2–9.3).
Using the committed raw fields `MASKS=(126,62,62,94,94,30,31)`,
`OUTPUTS=((1,1),(0,1),(0,1),(1,0),(1,0),(0,0),(0,0))` (`experiments/round26_round32/counterexample.py`,
read-only):

1. **Class collapse.** The joint observable (outputs + availability bits, no step table)
   partitions the 7 residuals into **5 classes** `{0}, {1,2}, {3,4}, {5}, {6}`. Exactly the
   pairs `{1,2}` and `{3,4}` are statically indistinguishable — and these are exactly the
   residuals the committed marginal lower-bound argument separates *dynamically* (action
   successors; C7 errata). The joint-observable entropy is exactly
   `H = log2 7 − 4/7` (class sizes 1,2,2,1,1), verified in the exact basis
   `(1, log2 3, log2 5, log2 7)` = `(−4/7, 0, 0, 1)`.
2. **GF(2) linear shadow.** rank of the 7×7 availability matrix = 4; adjoining outputs
   leaves rank 4 (outputs add no GF(2)-linear information).
3. **Exact entropic tests** (exact sign comparison via `2^a 3^b 5^c 7^d vs 1`, unique
   factorization): submodularity over 63,765 intersecting subset pairs — **0 failures**
   (sanity); Ingleton over all 3024 ordered quadruples — **0 violations**; Zhang–Yeung 1998
   inequality `2I(C;D) ≤ I(A;B)+I(A;CD)+3I(C;D|A)+I(C;D|B)` over all 3024 quadruples —
   **0 violations**. The witness's static shadow has only 3 distinct informative variables
   (`X0 = 1{q=6}`, `X5 = O1`, `X6 = O0`; `X1..X4` constant), so its entropic shadow lies in a
   degenerate slice: **no non-Shannon-type static structure is present here**. Non-Shannon
   machinery is *not* needed to certify this witness's memory gap — the gap is dynamical.
4. **Class-count (cost-unit) shadow.** In `log2` class-count units the same shadow is *not* a
   polymatroid: 729 submodularity failures over 25,650 intersecting pairs, and genuine
   integer-product Ingleton violations, e.g. `(A,B,C,D)=(X0,X5,X6,O1)`:
   `c(AB)c(AC)c(AD)c(BC)c(BD) = 3·3·3·4·2 = 216 < 240 = c(A)c(B)c(CD)c(ABC)c(ABD)`.
   This echoes and extends C5 (class counts lose submodularity; Ingleton witness) *on the
   certified dynamic witness's own static data*: the availability correlation, in
   organization-cost units, is certifiably not linear-representable — no subspace arrangement
   has it as its rank profile.

**Methodological bug-discovery (recorded honestly).** The first implementation of TA-P2
compared entropy forms *componentwise* in the log-prime basis — an unsound sufficient-only
test that produced false "violations" (9063 spurious submodularity failures, hundreds of
spurious Ingleton/ZY violations). The sanity check (submodularity must hold for any genuine
entropy function) caught it. Correct procedure: exact sign of `a + b log2 3 + c log2 5 +
d log2 7` equals sign of `2^a 3^b 5^c 7^d − 1` (monotone transform, unique factorization).
**Requirement for all lane entropy experiments:** exact sign tests via prime factorization;
never componentwise coefficient comparison.

**TA-P2c — SSR (D11) feasibility of the Round-32 witness** (script §9.4). Constructed and
machine-checked an explicit SSR witness at profile **`(n_0,n_1) = (2,3)`**: `s(q) = O0(q)`;
`t = (0,0,0,1,1,1,2)` for `q=0..6`; guards
`ready_0(0,·)=(1,1,1,1,1,1,0), ready_0(1,·)=(0,1,1,1,1,1,1)`;
`ready_1(0,·)=(0,1,1,1,1,1,1), ready_1(1,·)=(0,1,1,1,1,0,1), ready_1(2,·)=(1,1,1,1,1,0,0)`;
outputs `out_0=(0,1)`, `out_1=(1,0,0)`. **All 7×7 availability equations and all output
equations check exactly (0 errors)**; exactly 5 distinct local pairs are used, refining the
5-class observable. Counting exclusion: `(2,2)` gives `n_0 n_1 = 4 < 5` classes → SSR
infeasible; `n_i ≥ 2` since both output components are non-constant.

Combined with committed C8 (operational unrestricted minimum `(3,3)`, total 6; lossless
minimum `(6,3)/(3,6)`, total 9), this certifies a sharp **destruction accounting** on the
witness:

| model | min total states | what it sees |
|---|---|---|
| SSR (D11, dynamics-free) | **5** at `(2,3)/(3,2)` | outputs + availability per residual |
| Operational unrestricted (C8) | **6** at `(3,3)` | + step table (successors), refinement, reachability |
| Operational lossless (C8) | **9** at `(6,3)/(3,6)` | + fiber-box `E_q = A_q × B_q` |

Forgetting the step table destroys exactly `+1` total state (the third state per component:
the committed `n_i ≥ 3` lower bound is *dynamical* — statically `n_i ≥ 2` suffices);
forgetting the correlation/lossless structure destroys `+3` more (the committed premium).
This locates, on a certified witness, precisely which parts of the committed memory lower
bounds live in which algebraic layer.

---

## 4. What information is destroyed by forgetting causal structure

The destruction hierarchy (each level forgets more; resources determined at each level):

| Level | Forgets | Kept | Certified consequence |
|---|---|---|---|
| L0 presentation | — | everything | all resources determined (trivially) |
| L1 scheduling | endogenous order/phase | trace-equivalent behavior | clock/phase cost can be hidden in scheduler unless charged (G1/A3 census) |
| L2 layout | spatial addressing (`Aff(Z_n)` orbit) | abstract masks | `ρ → ρ_circ` drops `⌊(n−1)/2⌋→⌊(n−1)/3⌋`; `Ω` ratio `Θ(n²)→Θ(n)` [committed C1; TA-P1 recomputes `ρ_circ` at `n=5,7`] |
| L3 wiring | which output reads which input | boundary behavior (spectra, correlations) | radius, depth, `Ω`, streaming memory all unboundedly underdetermined [C1; TA-P1 mechanism: inversion = matroid duality; at `n=5` even mask weight is equal] |
| L4 dynamics | step table | per-residual observables (masks, outputs) | 5-class collapse on the R=7 witness; SSR min 5 vs operational 6; third state invisible [TA-P2, TA-P2c vs C7/C8] |
| L5 correlation structure | joint-vs-marginal support/fiber data | marginal projections | C7: support intersections strictly larger than realized joint residuals; GC fails at marginal minima; C8 premium `+3` |
| L6 order of observations | slot order of multi-time table | process tensor values | process-matrix ambiguity (OCB 2012); which causal orders realize a given table becomes nontrivial (D7) |

And the anti-direction (no destruction, rigid sectors): in linear/Hankel sectors behavior
determines minimal state (Kalman/Ho); in finite-rank stochastic sectors behavior determines
minimal realization dimension (Carlyle–Paz; Jaeger); for unifilar predictors behavior
determines the ε-machine (Crutchfield–Young); for shift-commuting continuous maps behavior
determines locality (Hedlund); for unitary bounded-speed maps behavior determines a local
circuit form (Arrighi–Nesme–Werner). **Destroyed-information units** — concretely, on the
certified instances: (i) cyclic *distances* of dependencies (L2/L3: `{0,1,4}` vs `{0,2,3}` —
same weight, same matroid connectivity, different geometry); (ii) successor functions
(L4: `step[1]≠step[2]`, `step[3]≠step[4]` while all per-residual observables agree); (iii)
joint support residuals (L5: the pair `(2,2)` has marginal support intersection `{5,6}` but
realized joint residual `6` only); (iv) observation order (L6). Recovery observations that
restore determinacy: labeled wiring readout (one-step perturbation responses), multi-time
process tensors, declared layouts. These define the *price of recovery* — the minimal added
observation that collapses a given fiber (a target quantity for TA-E8).

---

## 5. Candidate bridges (hypotheses)

Each hypothesis names its model, status, and experiment. None is claimed proved except where
a committed result or a TA-P pilot supplies the certificate.

**TA-H1 (Entropy-cone relaxation of causal feasibility).** *Model:* D10 networks; message and
observable variables as in D8. *Statement:* every feasible realization induces a vector in
`Γ̄*_n` (almost-entropic cone) on the observable+guard variables satisfying the network's
local tightness equations; hence every linear information inequality (Shannon-type, then
non-Shannon-type) yields a certified lower bound on profile resources, and the LP value is a
static-computable relaxation of the operational minimum. *Status:* linear/rank case is
committed (C5: representable polymatroid realization with tightness
`ρ(In ∪ {e}) = ρ(In)`); general case open. The witness TA-P2 shows the entropic shadow can be
*exactly tight or fully silent* — its entropic shadow is Ingleton/ZY-satisfying and the
memory gap is invisible to it. *Experiment:* TA-E4. *Blindness boundary conjecture:* the
entropy cone sees at most the L4/L5 static data and never the step table (cf. TA-P2c:
SSR-min 5 < operational 6 while entropic data identical), because entropy functions of
per-residual observables cannot encode successor relations. To *see* dynamics entropically
one must include multi-time variables (process tensors, D7) — TA-H5.

**TA-H2 (Matroid connectivity as a communication floor).** *Statement:* for graph-code
behaviors, `λ_M(U)` lower-bounds per-layer cut communication of any causal realization whose
layout is compatible with `U` (committed C3: `rank_Q = 2^{λ}`, locality bound, 0 violations
over 211,440 cuts), and `λ` is invariant under the exact static equivalences that destroy
cost information (TA-P1: `C_q = C_p^⊥`, `λ` dual-invariant). *Consequence (proved here in
cut-rank form):* **matroid-level data cannot determine radius-class resources**; the
cut-communication floor and the radius are orthogonal coordinates. *Experiment:* TA-E7
(determinacy table).

**TA-H3 (Asymptotic spectra of behavior families as causal exponents).** *Formulation:* the
program's "possible universes for a behavior, with resource conversions between them" is
exactly a Strassen-preordered semiring (D6): objects = behavior families `(B_t)_{t≥1}`,
preorder = realizability with padding (composition of layers, block padding of rings),
monoid = parallel composition. Causal resource exponents — streaming-memory growth, depth
growth, communication growth under composition — are additive monotone functionals, hence
points of (or bounded by) the asymptotic spectrum of that semiring (machinery: Strassen 1988;
Fritz arXiv:1810.08667; Vrana Order 2021). *Status:* formulation only; **no spectrum is
computed here**. *Certified negative:* GL-invariant spectra are *inherited-blind*: since the
Round-18 pair is H^{⊗2n}-equivalent (C1), every restriction/degeneration-invariant functional
— ranks, border ranks, all asymptotic spectral points — coincides on the pair, while causal
exponents diverge. Hence asymptotic spectra must be taken over families with growing
*presentations* (e.g. `(p^t)` as `t→∞` on growing rings), not single tensors. *Experiments:*
TA-E5. *Nonclaim:* no `ω`-type statement, no field-lifting claim (GF(2) vs C — see §7).

**TA-H4 (Degenerations as approximate causality).** Border rank = closure of exact
factorizations = "schedules with vanishing error". Question: are there behaviors realizable
only in the limit (arbitrarily good low-cost presentations, no exact low-cost one)? Finite-`n`
layout minima always attain (finite orbits); the open content is in families: committed
Round-20 repair found unbounded linear `R_circ/R_tw` subadditivity defects — composition
regimes where cost additivity fails — an asymptotic-tradeoff phenomenon. *Experiment:* TA-E5.

**TA-H5 (Process tensors: the maximal static object and order-forgetting).** *Statement:* the
complete multi-time process tensor (D7) is the strongest static behavioral invariant; causal
order becomes a *labeling choice* on its slots; the fiber of causal structures per static
table is the exact content of "indefinite causal order" (OCB 2012; combs/process-tensor
literature). For the program this is the precise bridge from "static behavior" to "causal
realization" in the stochastic setting, and it is where multi-time entropy methods
(directed information, Massey 1990) attach. *Experiment:* TA-E10. *Status:* established
framework (cited), new only as a lane formulation.

**TA-H6 (Capacity/subrank analogy for streaming).** *Formulation:* committed C6 defines the
collision capacity `M_q(D) = (q+1)q^D` and proves the state law `S ≥ q^{2D}` at saturation.
Formally, `M_q(D)` behaves like a *subrank* of the encoder's behavior family (max number of
independent decodable streams), and `q^{2D}` like a *rank* cost; the saturation analysis is a
flat-spectrum/equality-condition argument reminiscent of flattening identities (C2). *Status:*
analogy, made precise as an open question: define an exact restriction/subrank pair for
streaming encoder families for which `M_q(D) ≤ subrank ≤ rank ≤ S`. *Experiment:* TA-E9.

**TA-H7 (Consistency hierarchies as relaxation chains).** *Statement:* the committed Round-37
width hierarchy (C9: survivor counts `937/835/833/833/825`, least sufficient width 4) and the
entropy-cone relaxation hierarchy (TA-H1) are both finite, sound relaxation chains from
static data toward causal feasibility. Question: do they interleave, and is there a *common*
refinement (a "static-to-causal" hierarchy) with provable level gaps? *Experiment:* TA-E12.

---

## 6. Exact finite candidate models and experiments

All experiments: exact arithmetic only, declared caps, deterministic, replayable, finite
certificates only (no bounded scan promoted to an all-`n` claim). Status marks: `[run]`
(done here), `[committed-echo]` (re-derives a committed value independently),
`[proposed]` (not run in this memo).

**TA-E1 (Fiber census over static-equivalence classes).** Model: D3 masks on `Z_n`, `n ≤ 8`
(cap `2^8` masks; units filtered to invertible masks for duality). Procedure: partition masks
by complete labeled cut spectrum (`λ` function, exact GF(2)); within each class compute the
spread of `ρ`, `ρ_circ`, `Ω`, weight. Question: typical fiber spread? Is the Round-18 pair
extremal or generic? Deliverable: exact histograms + extracted witness pairs. `[proposed]`
(TA-P1 supplies the class-construction mechanism and two members at `n=5,7`).

**TA-E2 (Static-shadow gap census over the committed benchmark).** Model: the committed 1182
two-component layouts (Round-37 baseline). Procedure: for each spec compute (i) the level-0
class count and SSR-min (D11; exact small search — SSR is NP-ish but tiny here), (ii) the
committed operational minimum profile (read-only runs of committed solvers), and the gap.
Question: is `SSR-min < operational-min` typical, bounded, or degenerate? Deliverable:
per-layout certificate table; first witnesses with gap ≥ 2. `[proposed]` (TA-P2c certifies
gap 1 on the Round-32 witness).

**TA-E3 (Entropic shadow census: Ingleton/ZY boundary for machine shadows).** Model: small
two-component machines (caps `R ≤ 7, A ≤ 7`), uniform-residual static shadows (D8).
Procedure: exact entropy vectors via log-prime basis; exact Ingleton and ZY98 tests over all
quadruples (sign test per TA-P2 methodology). Question: does *any* benchmark machine's static
shadow violate Ingleton (certifying inherently nonlinear static correlation), and can an
Ingleton-violating shadow coexist with an operational realization (it must, since entropic
shadows exist for all machines — the interesting cell is ZY-satisfying-but-Ingleton-violating)?
Deliverable: exact census + first witnesses. `[proposed]`; TA-P2 gives the negative instance
(Round-32 witness: 0 violations).

**TA-E4 (Non-Shannon memory lower bounds).** Model: Round-32 witness + benchmark; variables =
guards, outputs, local states, *and* step-successor indicators. Procedure: exact rational LP
over the Shannon cone with network tightness constraints (TA-H1); then re-run with ZY98 (and
Matúš-style additional inequalities) added; compare certified memory lower bounds with the
committed exact minima (C8). Question: does the non-Shannon level strictly increase any
certified bound? Deliverable: LP certificates (vertex-exact, Fraction arithmetic). `[proposed]`

**TA-E5 (Asymptotic spectra of cyclic behavior families).** Model: families `B_t = M_{p^t}`
(`t = 1..T` cap, rings `n ≤ 16`), exact ranks via committed gcd law (C5-adjacent: L2-011
`rank = n − deg gcd(p^t, S^n+1)`), mask radius growth of `p^t` (exact convolution), streaming
memory growth (committed Myhill–Nerode), communication `Ω(p^t)`. Procedure: compute exact
exponents; test which are additive under composition (subadditivity defects committed in
Round-20 repair); formalize the semiring of TA-H3 on these families and compute the first
nontrivial spectral points (support-based monotones are computable). Question: is there a
spectral point separating `p`-family from `q`-family at the *family* level (they are
GL-equivalent at every finite level, so separation, if any, must come from
presentation-growing structure)? Deliverable: exact exponent table + a proved non-separation
for GL-invariant points. `[proposed]`

**TA-E6 (Causal vs. unrestricted tensor-network realization of boundary tensors).** Model:
the `n=5,7` boundary tensors as order-`2n` tensors over Q (exact integer entries).
Procedure: compute (i) unrestricted minimal bond profile = tree decomposition of the support
hypergraph (exact DP, treewidth ≤ `2n`); (ii) *causal-constrained* minimal bond profile where
network edges must respect the declared partial order (inputs→outputs, layered locality).
Question: does causality strictly increase minimal bond dimension, and by how much (relate to
Markov–Shi treewidth and the committed λ)? Deliverable: exact small-`n` certificates.
`[proposed]`

**TA-E7 (Invariant→resource determinacy table).** Model: committed matched pairs (C1 P/Q;
C4 `D_2/U_2`, `Y_3/U_3`; group/cocycle four-party pairs) + TA-P1 pairs. Procedure: for each
invariant class {complete labeled spectrum, λ-matroid, weight, dual-matroid class, entropic
shadow, class-count shadow, asymptotic GL-invariants} × resource {radius, `ρ_circ`, `Ω`,
streaming memory, profile, rank, border rank}: certify *determines*, *bounds*, or *blind*
with the pair as witness. Deliverable: the lane's bridge table, every cell carrying a
certificate path. `[partially run]` (several cells certified via TA-P1/P2 and C1/C4).

**TA-E8 (Blinded spectrum→resource prediction).** Model: generator produces (a) static
equivalence twins (by matroid duality / LU construction, TA-P1 mechanism) and (b)
non-equivalent controls; inferrer receives only complete labeled spectra and must predict
`ρ_circ` within the class. Question: is any spectrum-computable predictor nontrivially
better than the class spread? (C1 implies failure on the committed class.) This is the
tensor-lane contribution to the blinded observability lab
(`experiments/nstc_inaugural/observability_lab/`, sibling lane) — generator-side model only,
no duplication of their inference protocol. `[proposed]`

**TA-E9 (Streaming subrank).** Model: C6 encoder families at prime-power `q ≤ 5`, `D ≤ 2`
(exact projective constructions). Procedure: make TA-H6 precise — define candidate
restriction/subrank functionals on length-`(D+1)` output-word tensor families; test
`M_q(D) ≤ candidate ≤ S_min` with exact arithmetic; check equality cases against the
committed saturation analysis. Deliverable: either a proved sandwich or a refutation of the
specific candidate functionals. `[proposed]`

**TA-E10 (Classical process-tensor order fibers).** Model: classical process tensors with
`K ≤ 3` slots, binary alphabets (caps `2^{2K}` tables), all causal orders (fixed orders,
then convex mixtures). Procedure: enumerate tables realizable by each order class; compute
the fiber (set of orders realizing a given table) exactly. Question: size distribution of
order fibers; minimal table realizable by an indefinite but no definite order (classical
analog of OCB). Deliverable: exact census; interface to sibling causal/contextuality lane.
`[proposed]`

**TA-E11 (Matroid intersection for guard correlation).** Model: D10 two-component supports.
Question: is all-pair GC feasibility exactly a matroid-intersection/SDR condition on the
support families for `k=2` (C7's counterexample would then be a transversal obstruction)?
Procedure: formalize GC as a bipartite matching condition; test on the 4 committed marginal
option pairs and the benchmark. Deliverable: proved equivalence or a second counterexample.
`[proposed]`

**TA-E12 (Consistency vs. entropy hierarchies).** Model: committed Round-37 benchmark.
Procedure: run the width-0..4 consistency filters and the Shannon/ZY LP relaxations on the
same specs; compare survivor sets and infeasibility certificates. Question: do the
hierarchies interleave (each width-k filter implied by / implying an entropy level)?
Deliverable: exact implication table (TA-H7). `[proposed]`

---

## 7. Nonclaims and limitations

1. **No new asymptotic-spectrum computation** (TA-H3 is a formulation; the machinery is
   Strassen/Fritz/Vrana/CVZ, cited). No `ω` claims; no quantum-functional claims beyond
   committed internal verification C10.
2. **No claim that entropy regions characterize causal memory.** TA-P2 certifies the opposite
   direction on one witness: the entropic shadow is submodular/Ingleton/ZY-satisfying while
   the memory gap (SSR 5 vs operational 6 vs lossless 9) is real. The entropy cone is a
   relaxation machinery, not a characterization; `Γ̄*_n` non-polyhedralness (Matúš 2007)
   moreover implies no finite static-entropic axiomatization exists at all.
3. **SSR (D11) is a new declared relaxation defined here**, weaker than the committed
   Round-26+ operational semantics. TA-P2c conclusions are about SSR only; they do not modify,
   reinterpret, or retract any committed claim (C7/C8 stand as committed; TA-P2c locates which
   part of their lower bounds is dynamical).
4. **The class-count Ingleton violations (TA-P2.4)** are properties of the `log2`-class-count
   profile (non-entropic cost units). They do *not* assert that the operational machine is
   "nonlinear" in the committed sense (the committed nonlinear-vs-linear separation is
   Round-19's AND-partition example, C5).
5. **TA-P1 is a cut-rank-level re-derivation.** The dual-code identity proves `λ`-equality on
   all cuts for every `n` with `3 ∤ n` in the binary graph-code model; the committed C1
   statement (flat Gram spectra over Q, H^{⊗2n} LU equivalence on the boundary tensors) is
   stronger and remains the reference. TA-P1's exhaustive checks cover `n=5,7` only; the
   one-line duality proof covers all `n` at the `λ` level. Field caveat: the committed LU map
   lives over Q (`H` is singular mod 2); GF(2) and Q levels must not be conflated — the
   duality mechanism is exactly what relates them.
6. **Committed numbers are cited, not re-verified** (except the specific recomputations
   listed in TA-P1/TA-P2: inverse masks, symmetry, dual identity, `λ` equality at `n=5,7`,
   radii, `ρ_circ`, weights, `Ω` at `n=5,7`, witness class counts/entropy/SSR). Independent
   re-audit of inherited results remains an obligation before load-bearing reuse.
7. **All pilots are finite certificates.** No bounded scan here is promoted to an asymptotic
   theorem. The all-`n` content of TA-P1 comes from the algebraic one-line proof, not from
   the scans.
8. **No physics claims.** Tensor networks, MERA/holography references (Vidal 2007; Swingle
   2012) are analogies from the literature about *physical* spacetime; nothing here derives
   physical spacetime, and no identification of "bond dimension" with physical geometry is
   claimed. Quantum references (combs, process tensors, QCA localizability, OCB) are used as
   *mathematical* models of multi-time behavior and causal order, not as claims about
   nature.
9. **Exact-arithmetic requirement** (methodological, from the TA-P2 bug): entropy-region
   computations in this lane must use exact sign tests via prime factorization; componentwise
   log-prime-basis comparison is unsound and produced false violations in the first pilot
   implementation (recorded in §3.2).
10. **No priority/novelty claims** over cited authors or over committed sibling lanes
    (matroids, geometry, round18_spectral_no_go3, round19_algebra already contain pieces of
    the bridge inventory; this memo's new contributions are the destruction hierarchy with
    certified per-level instances, the SSR relaxation and its witness, the
    inversion-is-matroid-duality mechanism statement, and the lane programme TA-E1..E12).
11. **No global clock, lattice, or synchronization assumption** enters any model here beyond
    the declared layered/operational conventions of the committed models cited (D9, D10);
    SSR explicitly contains no temporal structure at all.

---

## 8. Verified prior-art map

Fresh `web_search` verification (response ids: `my652hv5n4x3x0`, `my652ewltzenlm`,
`my652srbqgbnt3`, `my652ul5bvuvk4`, `my6539ms7ypi77`, `my65392ld8nu9v`, `my653oan8c9x19`,
`my653m3aw03b5s`, `my653zuso6bvzf`, `my654alqevoi9v`, `my657nkleclbp1`). Statuses:
established / formulation / speculative.

### 8.1 Established (verified bibliographic data)

| id | source (exact) | used for | caveat |
|---|---|---|---|
| STRASSEN88 | V. Strassen, *The asymptotic spectrum of tensors*, J. reine angew. Math. **384** (1988) 102–152, DOI 10.1515/CRLL.1988.384.102 | TA-H3 semiring machinery | established |
| CVZ17/23 | M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the asymptotic spectrum of tensors*, arXiv:1709.07851; JAMS **36**(1) (2023) 31–79, DOI 10.1090/jams/996 | universal spectral points (quantum functionals); also internally verified as C10 | established |
| VZ26 | J. Zuiddam, *The asymptotic spectrum of tensors is connected*, arXiv:2611.34664v1 (25 Nov 2026) | spectrum connectedness; interval `[Q̃,R̃]` per fixed tensor | **unrefereed v1 preprint** |
| ZG19 | J. Zuiddam, *The asymptotic spectrum of graphs and the Shannon capacity*, Combinatorica **39**(5) (2019) 1173–1184, arXiv:1807.00169 | graph-spectrum instance (Shannon capacity dual characterization, Lovász θ as spectral point) | established |
| FRITZ18 | T. Fritz, *A generalization of Strassen's Positivstellensatz*, arXiv:1810.08667 (2020) | Strassen-preordered semirings (abstract spectra) | preprint/Positivstellensatz line; used as formulation support |
| VRANA21 | P. Vrana, *A generalization of Strassen's theorem on preordered semirings*, Order (2021), DOI 10.1007/s11083-021-09570-7 | same | established |
| ZY98 | Z. Zhang, R. W. Yeung, *On characterization of entropy function via information inequalities*, IEEE Trans. IT **44**(4) (1998) 1440–1452, DOI 10.1109/18.681320 | first non-Shannon inequality; exact form used in TA-P2: `2I(C;D) ≤ I(A;B)+I(A;CD)+3I(C;D|A)+I(C;D|B)` | established; exact form re-verified via multiple secondary sources |
| MATUS07 | F. Matúš, *Infinitely many information inequalities*, IEEE ISIT 2007, pp. 41–44 | `Γ̄*_n` not polyhedral for `n ≥ 4` | established |
| INGLETON71 | A. W. Ingleton, *Representation of matroids*, in Combinatorial Mathematics and its Applications (D. J. A. Welsh, ed.), Academic Press (1971) 149–167 | Ingleton inequality; linear-rank vs entropic separation | established |
| CHAN-YEUNG02 | T. H. Chan, R. W. Yeung, *On a relation between information inequalities and group theory*, IEEE Trans. IT **48**(7) (2002), DOI 10.1109/TIT.2002.1013138 | entropic ↔ group inequalities | established |
| DFZ07 | R. Dougherty, C. Freiling, K. Zeger, *Networks, Matroids, and Non-Shannon Information Inequalities*, IEEE Trans. IT **53**(6) (2007) 1949–1969, DOI 10.1109/TIT.2007.896862 | matroidal networks; linear vs general coding regions | established |
| DFZ05 | R. Dougherty, C. Freiling, K. Zeger, *Insufficiency of linear coding in network information flow*, IEEE Trans. IT **51**(8) (2005) 2745–2759 | nonlinear strictly beyond linear network codes | established (verified via scholar records) |
| MARKOV-SHI08 | I. L. Markov, Y. Shi, *Simulating Quantum Computation by Contracting Tensor Networks*, SIAM J. Comput. **38**(3) (2008) 963–981, DOI 10.1137/050644756, arXiv:quant-ph/0511069 | treewidth governs contraction/communication (TA-E6) | established |
| NW95 | N. Nisan, A. Wigderson, *On the complexity of bilinear forms*, STOC '95, pp. 723–732, DOI 10.1145/225058.225290 | rank/log-rank lower-bound bridge for bilinear (tensor) complexity | established |
| LANDSBERG12 | J. M. Landsberg, *Tensors: Geometry and Applications*, GSM 128, AMS (2012), DOI 10.1090/gsm/128, ISBN 978-0-8218-6907-9 | rank/border rank/secant geometry (TA-H4) | established |
| CGLM08 | P. Comon, G. Golub, L.-H. Lim, B. Mourrain, *Symmetric Tensors and Symmetric Tensor Rank*, SIAM J. Matrix Anal. Appl. **30**(3) (2008) 1254–1279, DOI 10.1137/060661569 | symmetric decomposition subtleties | established |
| KALMAN63 | R. E. Kalman, *Mathematical Description of Linear Dynamical Systems*, J. SIAM Ser. A Control **1**(2) (1963) 152–192, DOI 10.1137/0301010; with B. L. Ho, *Effective construction of linear state-variable models from input/output functions* (1966) (Ho–Kalman) | behavior determines minimal state (Hankel rank) — rigid-sector anchor | established |
| CARLYLE-PAZ71 | J. W. Carlyle, A. Paz, *Realizations by stochastic finite automata*, J. Comput. System Sci. **3**(1) (1971), DOI 10.1016/s0022-0000(71)80005-3 | finite-rank characterization of stochastic realizability | established |
| JAEGER00 | H. Jaeger, *Observable Operator Models for Discrete Stochastic Time Series*, Neural Computation **12**(6) (2000) 1371–1398, DOI 10.1162/089976600300015411 | OOMs; HMMs ⊂ linearly dependent processes | established |
| CRUTCHFIELD-YOUNG89 | J. P. Crutchfield, K. Young, *Inferring statistical complexity*, Phys. Rev. Lett. **63** (1989) 105–108, DOI 10.1103/PhysRevLett.63.105 | ε-machines: causal states from behavior | established |
| NERODE58 | A. Nerode, *Linear automaton transformations*, Proc. AMS **9** (1958) 541–544, DOI 10.1090/s0002-9939-1958-0135681-9 | Myhill–Nerode residual classes (committed streaming-memory model's classical root) | established |
| HEDLUND69 | G. A. Hedlund, *Endomorphisms and automorphisms of the shift dynamical system*, Math. Systems Theory **3** (1969) 320–375, DOI 10.1007/BF01691062 | Curtis–Hedlund–Lyndon: static shift-map = local rule | established |
| KROHN-RHODES65 | K. Krohn, J. Rhodes, *Algebraic theory of machines. I. Prime decomposition theorem for finite semigroups and machines*, Trans. AMS **116** (1965) 450–464 | cascade (wreath) decomposition determined by behavior | established |
| BENNETT89 | C. H. Bennett, *Time/Space Trade-Offs for Reversible Computation*, SIAM J. Comput. **18**(4) (1989) 766–776, DOI 10.1137/0218053 | reversible simulation cost — prior art for the cost of inverses (the Round-18 `Q_n` phenomenon sits in this tradition: pebbling arguments for inverse maps) | established |
| MASSEY90 | J. L. Massey, *Causality, feedback and directed information*, Proc. ISITA '90 (1990) 303–305 | directed information: time-respecting information flow | established |
| LIND-MARCUS95 | D. Lind, B. Marcus, *An Introduction to Symbolic Dynamics and Coding*, CUP (1995) (Ch. 2–3: SFTs, sofic shifts) | static shift spaces vs local (finite-type) causal constraints | established |
| CDP08 | G. Chiribella, G. M. D'Ariano, P. Perinotti, *Quantum Circuit Architecture*, Phys. Rev. Lett. **101** (2008) 060401, DOI 10.1103/PhysRevLett.101.060401, arXiv:0712.1325 | combs: causal structure carried by tensor rank-structure of multi-slot objects | established |
| POLLOCK18 | F. A. Pollock, C. Rodríguez-Rosario, T. Frauenheim, M. Paternostro, K. Modi, *Non-Markovian quantum processes: Complete framework and efficient characterization*, Phys. Rev. A **97** (2018) 012127, DOI 10.1103/PhysRevA.97.012127 | process tensor = maximal multi-time static object (D7) | established |
| OCB12 | G. Oreshkov, F. Costa, Č. Brukner, *Quantum correlations with no causal order*, Nature Commun. **3** (2012) 1092, DOI 10.1038/ncomms2076, arXiv:1105.4464 | order-forgetting fiber (L6) | established; deeper treatment belongs to sibling lane `prior_art/causal_inference_contextuality.md` |
| ANW07 | P. J. Arrighi, V. Nesme, R. F. Werner, *Unitarity plus causality implies localizability*, arXiv:0711.3975 | unitary + bounded-speed ⇒ local circuit form (rigid-sector anchor) | cited at arXiv level; published-version details not re-verified here |
| WJ08 | M. J. Wainwright, M. I. Jordan, *Graphical Models, Exponential Families, and Variational Inference*, Found. Trends Mach. Learn. **1**(1–2) (2008) 1–305, DOI 10.1561/2200000001 | entropy-cone outer bounds vs entropic reality in graphical-model inference (TA-H1 context) | established |

### 8.2 Speculative/analogy (marked, not load-bearing)

| id | source | note |
|---|---|---|
| VIDAL07 | G. Vidal, *Entanglement Renormalization*, PRL **99** (2007) 220405, DOI 10.1103/PhysRevLett.99.220405 | MERA: tensor networks with scale structure — analogy only for "network geometry from behavior" |
| SWINGLE12 | B. Swingle, *Entanglement Renormalization and Holography*, PRD **86** (2012) 065007, DOI 10.1103/PhysRevD.86.065007, arXiv:0905.1317 | emergent-geometry analogy; no physical claim here |

### 8.3 Repo-internal inherited (audit before reuse)

C1–C10 with paths (§3.1). These are committed results of this repository through Round 37,
preserved additively; nothing in this memo rewrites them.

---

## 9. Reproducibility: scripts, commands, outputs

Environment: Python 3.12.3, Linux, no third-party libraries; run from repo root
`/home/erikg/causal-fabric` via `python3 - <<'EOF'` heredocs (no files created outside this
memo). All three pilots are self-contained and deterministic; total runtime < 1 min.

### 9.1 TA-P1 (n=5,7 dual-code and causal coordinates)

Core (abridged; full logic as run):

```python
def gf2_rank(rows):                       # packed GF(2) rank
    basis = []
    for r in rows:
        x = r
        for b in basis: x = min(x, x ^ b)
        if x: basis.append(x); basis.sort(reverse=True)
    return len(basis)
def polymul(a, b, n):
    c = [0]*n
    for i in range(n):
        if a[i]:
            for j in range(n):
                if b[j]: c[(i+j) % n] ^= 1
    return c
def polinv_bruteforce(a, n):              # brute force over 2^n polynomials
    for m in range(1, 1 << n):
        b = [(m >> i) & 1 for i in range(n)]
        prod = polymul(a, b, n)
        if prod[0] == 1 and not any(prod[1:]): return b
def circ_matrix(T, n):                    # (M x)_i = sum_{e in T} x_{(i+e) mod n}
    return [sum(1 << ((i+e) % n) for e in T) for i in range(n)]
# p = 1+S+S^{-1}; q = polinv(p); G = [I | M]; lambda_U = rank(proj_U G)+rank(proj_Uc G)-n
# dual identity: rows of [I | M_q] orthogonal to rows of [I | M_p]  <=>  M_q^T M_p = I
# radius: max over e in T of min(e mod n, -e mod n); rho_circ: min over units a of radius(a*T)
```

Recorded output (exact):

```
n=5: p=[0,1,4] q=[0,2,3]; p*q=1 verified; M_p,M_q symmetric; C_q=C_p^perp: True
  lambda_p(U)=lambda_q(U) over all 1023 nonempty wire subsets: mismatches=0
  radius fixed-layout: p=1, q=2 (=floor(4/2)); rho_circ: p=1, q=1 (=floor(4/3)); best units for q: [2,3]
  mask weights: p=3, q=3; read counts: 15, 15; radius-ball Omega n(2r+1): 15, 25
n=7: p=[0,1,6] q=[0,1,3,4,6]; C_q=C_p^perp: True; lambda equality over 16383 subsets: mismatches=0
  radius: p=1, q=3 (=floor(6/2)); rho_circ: p=1, q=2 (=floor(6/3)); best units: [2,5]
  weights: 3, 5; read counts: 21, 35; Omega: 21, 49
```

### 9.2 TA-P2 (static shadow, exact entropy tests)

Method note (the load-bearing fix): `sign(a + b·log2 3 + c·log2 5 + d·log2 7)` is computed as
`sign(2^a·3^b·5^c·7^d − 1)` with exact `Fraction` arithmetic (common denominators; prime
factorization). Entropies: `H(S) = log2 7 − Σ_v (n_v/7)·log2 n_v` over class sizes `n_v` of
the joint observable on subset `S`, represented exactly in the basis
`(1, log2 3, log2 5, log2 7)`.

Recorded output:

```
joint observable classes: [[0],[1,2],[3,4],[5],[6]]  count = 5
statically indistinguishable groups: [[1,2],[3,4]]
|O0 values|=2, |O1 values|=2  -> n_i >= 2,2 ; joint classes: n0*n1 >= 5
GF(2) rank of 7x7 availability matrix: 4; of [availability|outputs]: 4
exact entropic submodularity: checked 63765 intersecting pairs, failures = 0
exact entropic Ingleton violations: 0     (3024 ordered quadruples)
exact entropic Zhang-Yeung (1998 form) violations: 0
informative variables: X0, X5, X6, O0, O1; duplicate pairs: (X5,O1), (X6,O0)
H(full observable) = (-4/7, 0, 0, 1) == log2(7) - 4/7 : True
log2 class-count submodularity: checked 25650 pairs, failures = 729
Ingleton (integer class-count product form) violations include (X0,X5,X6,O1):
  3*3*3*4*2 = 216 < 240 = 2*2*4*5*3   [genuine; hand-verified]
```

First-iteration negative control (recorded for methodology, §7.9): componentwise comparison in
the log-prime basis produced 9063 false submodularity failures and hundreds of false
Ingleton/ZY violations; caught by the submodularity sanity check; fixed as above.

### 9.3 TA-P2 witness fields (read-only source)

`MASKS=(126,62,62,94,94,30,31)`, `OUTPUTS=((1,1),(0,1),(0,1),(1,0),(1,0),(0,0),(0,0))`,
`STEP=((0,1,2,3,4,0,0),(1,1,1,5,6,0,1),(2,2,2,5,5,2,2),(3,5,5,3,3,3,3),(4,6,5,4,4,4,0),
(5,5,5,5,5,5,5),(6,6,6,6,6,6,6))` — from `experiments/round26_round32/counterexample.py`
(committed; not modified). TA-P2 uses only MASKS/OUTPUTS; the step table is used solely to
confirm the dynamically separated pairs `{1,2}`,`{3,4}` differ as rows.

### 9.4 TA-P2c (SSR witness at (2,3))

```python
def s_of(q): return OUTPUTS[q][0]
T = {0:0, 1:0, 2:0, 3:1, 4:1, 5:1, 6:2}
out0 = {0:0, 1:1}; out1 = {0:1, 1:0, 2:0}
ready0 = {0:{0:1,1:1,2:1,3:1,4:1,5:1,6:0}, 1:{0:0,1:1,2:1,3:1,4:1,5:1,6:1}}
ready1 = {0:{0:0,1:1,2:1,3:1,4:1,5:1,6:1}, 1:{0:0,1:1,2:1,3:1,4:1,5:0,6:1},
          2:{0:1,1:1,2:1,3:1,4:1,5:0,6:0}}
# check: for all q, all a: out0[s(q)]==O0(q); out1[t(q)]==O1(q);
#        ready0[s(q),a] & ready1[t(q),a] == X_a(q)
```

Recorded output:

```
SSR witness at (2,3): equation errors: []
distinct (s,t) pairs used: [(0,0),(0,1),(0,2),(1,0),(1,1)] count: 5
joint observable class count: 5  ->  (2,2) infeasible (4 < 5); (2,3) feasible (witness)
```

### 9.5 Commands run in this lane

| command | result | summary |
|---|---|---|
| TA-P1 heredoc (n=5,7; ~2 s) | passed | inverse masks, dual-code identity, exhaustive λ equality (1023 + 16383 subsets), radii/ρ_circ/weights/Ω |
| TA-P2 heredoc v1 (buggy comparison) | failed-as-test | caught unsound componentwise sign test via submodularity sanity check |
| TA-P2 heredoc v2 (exact sign) | passed | 0 submod failures (63765 pairs), 0 Ingleton, 0 ZY violations; class counts; H = log2 7 − 4/7 |
| TA-P2c heredoc | passed | SSR witness (2,3), 0 equation errors; (2,2) counting exclusion |

---

## 10. Discoveries note

### Findings

1. **Inversion is matroid duality** (TA-P1): `C_{M_p}^⊥ = C_{M_q}` for the Rule-150 pair
   (`M_p` symmetric, `M_q = M_p^{−1}`), giving a one-line proof that the complete labeled cut
   spectra coincide for all `n` with `3 ∤ n`, machine-checked at `n=5,7`. This is the exact
   algebraic mechanism behind the committed Round-18 spectral blindness — and it shows the
   blindness extends to *every* GL-invariant, hence to all asymptotic spectral points
   (TA-H3 negative anchor).
2. **Geometry, not amount, of wiring carries causal cost** (TA-P1): at `n=5` the matched pair
   has *equal* mask weight (3) and equal per-cell read count (15), yet radius `1` vs `2`;
   layout-invariant `ρ_circ` first separates at `n=7` (`1` vs `2`).
3. **Destruction accounting on a certified witness** (TA-P2/P2c vs C7/C8): the dynamics-free
   static snapshot relaxation (SSR, declared here) realizes the Round-32 witness at total 5
   states `(2,3)` — machine-checked witness; committed operational truth is 6 `(3,3)`
   (unrestricted) and 9 `(6,3)/(3,6)` (lossless). The third state and the correlation premium
   are *dynamical* information: per-residual observables collapse residuals `{1,2}` and
   `{3,4}`, exactly the pairs the committed lower-bound argument separates via successors.
4. **Entropic shadow silence** (TA-P2): the witness's static shadow has only 3 informative
   variables; its exact entropic profile is submodular (0/63765 failures), Ingleton- and
   ZY-satisfying — non-Shannon machinery is *not* what certifies its memory gap. In
   `log2`-class-count units, the same shadow is not even a polymatroid (729/25650 failures)
   and violates Ingleton in integer product form (216 < 240 on `(X0,X5,X6,O1)`) — echoing the
   committed Round-19 findings on the certified witness's own data.
5. **Methodological**: exact entropy-region work requires sign tests via prime factorization;
   componentwise log-prime comparison is unsound (documented bug iteration).

### Surprises

- The equal-weight matched pair at `n=5`: even crudest "amount of wiring" statistics coincide
  while fixed-layout radius doubles — a cleaner blindness instance than expected.
- The entropic shadow of the witness is so degenerate (3 informative variables, two of them
  output duplicates: `X5≡O1`, `X6≡O0`) that essentially *no* entropy-region phenomenon can
  attach to it at level L4 — reinforcing that the decisive static object for causality must
  be multi-time (process tensors), not per-snapshot entropy.
- The `GF(2)` rank of the availability matrix (4) equals the rank of `[availability|outputs]`
  (4): outputs are GF(2)-linearly contained in availability data on this witness.

### Open questions

1. Is there a *behavior class* for which some computable static invariant does determine
   `ρ_circ` (or any layout-class resource) — or is spectral blindness a theorem for all
   GL-invariant invariants (TA-E1/TA-E7)?
2. Does any benchmark two-component machine have an Ingleton-violating *entropic* static
   shadow (TA-E3), and can a non-Shannon inequality ever strictly raise a certified causal
   memory lower bound (TA-E4)?
3. Can SSR-min and operational-min diverge by ≥ 2 states on some committed witness
   (TA-E2), and is SSR-min computable in polynomial time for fixed `k` (a matroid/SDR
   question, TA-E11)?
4. Does the Round-37 consistency hierarchy interleave with the Shannon→ZY entropy hierarchy
   on the same specs (TA-E12/TA-H7)?
5. Is there a family-level asymptotic-spectral point separating the `p`-family from the
   `q`-family despite their finite-level GL-equivalence (TA-E5/TA-H3), or does
   family-blindness also hold — and if so, by what mechanism (the orbits grow with `n`)?
6. Process-tensor order fibers: what is the minimal *classical* multi-slot table with a
   definite-order fiber strictly smaller than the indefinite-order fiber (TA-E10)?
7. Does the subrank analogy for streaming capacity (TA-H6/TA-E9) yield a proved sandwich
   `M_q(D) ≤ subrank ≤ rank ≤ S`?

---

*This memo is additive: it creates `notes/nstc_inaugural/approaches/tensor_algebra.md` and
modifies no other file. Committed artifacts and historical claims are preserved and cited,
never rewritten.*
