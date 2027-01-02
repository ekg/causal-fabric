# T5 — Dimension Dictionary and Resource Forcing for Sustained Organization (Wave 3)

**Program:** *Computation as Spacetime*, Wave 3, lane T5.
**Timebox:** strict 20 min. **Evidence labels:** `[P]` primary source read (full text or substantial body); `[A]` abstract/metadata only; `[R]` bibliographic record/secondary summary; `[H]` proved here, self-contained; `[I]` inherited from a prior lane note whose proof was read in full.

**Read before writing (in full unless noted):** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md`; Wave-2 `T2_resource_forcing_geometry.md`, `L1_ca_spacetime.md`, `SYNTHESIS_WAVE2.md`; Wave-1 `D2-dimension-separators.md`, `H3-forced-geometry.md`; targeted excerpts of Wave-2 `FALSIFICATION_PROGRAM_WAVE2.md` (H-GEO-N, H-GEO-B, H-GEO-G). External check this pass: Surya (2019) Living Reviews HTML (HKMM Theorem 2.1, §2 history, §4.1 estimators, §4.7 interval abundance) `[P]`; Rideout–Wallden (2009) arXiv abstract `[A]`. Malament (1977) original not read `[R]`; HKMM (1976) original not read `[R]`. This note creates only itself; no other edits; no commit.

---

## 0. Orientation record (required by `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What does sustained, generative organization require of the causal fabric? Specifically: is "dimension" one invariant, and does requiring an organization to persist, be repaired and regenerate impose geometric constraints beyond one-shot computation?
2. **Alternatives, competing formulations, assumptions.** (i) Dimension as an intrinsic combinatorial invariant of the order (order dimension, height, width, interval growth). (ii) Dimension as a computed property of a supplied or cover-graph metric (growth, doubling, embedding, separator, diameter). (iii) Dimension as an operational scaling exponent under a declared communication/observation model. (iv) Dimension as a statistical estimator of an underlying manifold under explicit continuum/sprinkling assumptions. (v) The deflationary option: no single dimension; only a vector of profiles, several of which are independent. Sustained organization is formalized below as *epoch records + deletion tolerance + local regeneration* (with generativity kept as a separate, lexical requirement), not as a scalar.
3. **What counts as an advance, boundary result, or failure.** Advance: a canonical dictionary fixing which invariant is meant and which structure is supplied, plus a sharp conditional bound for sustained organization with matching witnesses. Boundary: a counterexample showing the bound is not a bound on behavior, or that one dimension notion is finite while another is infinite, or that a Malament-type conclusion needs axioms not present in a discrete fabric. Failure: presenting a supplied metric exponent as an emergent spatial dimension, equating fast global communication (low diameter) with low dimension, or counting lemmas/estimators as progress on the central question.
4. **How the stage avoids substitute progress.** The deliverable is not a longer list of estimators. It is (a) a decision-grade dictionary in which every "dimension" symbol is tied to a carrier, a quantifier and a supplied/derived status, and (b) an exact theorem-and-boundary package for sustained organization showing which currency (radius, depth, state bits, redundancy, alphabet, density, doubling dimension, separator) absorbs the cost.
5. **Unresolved / redirect.** No experiment is run here (timebox); the matched-budget predictions are analytic and pre-registerable for `FALSIFICATION_PROGRAM_WAVE2.md` H-GEO-G. Binary-alphabet achievability for the repair bound is not settled (coding-theoretic gap). No claim is made that sustained organization *forces* any particular geometry; the result is a tradeoff and non-forcing statement.

---

## 1. Canonical dimension-notion dictionary

Notation: `G=(V,E)` is a graph (finite or infinite, locally finite unless stated) with shortest-path metric `d_G`; `(X,d)` is a metric space; `(P,≺)` is a poset; `F=(E,≺, local rules)` is a causal fabric as in T2 §1.1; `λ` is a doubling constant and `δ := log₂ λ`.

### 1.1 The dictionary

| ID | Invariant (symbol) | Definition | Carrier / relative to | Supplied, intrinsic, or estimator? | What it does **not** determine |
|---|---|---|---|---|---|
| **D1** | Order dimension `dim_OM(P)` | least number of linear orders whose intersection is `≺` (Dushnik–Miller 1941 `[R]`; proof of standard example in H3 Lemma 3.2 `[I]`) | poset; combinatorial, no metric | intrinsic to `≺` | spatial/metric dimension; `dim_OM` of standard example `S_n` is `n`, chain is `1`, antichain `2`; a central coordinator realizing all `a_i≺b_j` drops `dim_OM` to `2` |
| **D1′** | Height `h`, width `w` | longest chain / largest antichain | poset | intrinsic | geometry; antichain `w=n` coexists with any metric |
| **D2** | Growth dimension (ball-growth exponents) | `d̄_growth(v)=limsup log|B(v,r)|/log r`, `d̲_growth`, and uniform `sup_v`/`inf_v` variants | graph or supplied metric | intrinsic to a chosen metric; trivial (=0) on a fixed finite graph | local doubling (see spiked ray); diameter |
| **D3** | Doubling / Assouad dimension | `dim_dbl(X)=log₂ λ`, least `λ` covering every ball by `λ` half-radius balls; Assouad `dim_A(X)=inf{s: N_r(B(x,R))≤C(R/r)^s ∀x,0<r<R}`; iterate ⇒ `dim_dbl` and `dim_A` agree up to additive constant; `dim_dbl≤4 dim_KR` for KR counting dimension `log₂K` with `|B(x,2r)|≤K|B(x,r)|`, converse fails (annulus plus origin) (Gupta–Krauthgamer–Lee 2003 `[P]`, D2 §1.1 `[I]`) | metric space (and counting measure for KR) | representation-relative to a supplied/metric carrier | topology, order dimension, separators |
| **D4** | Separator profile `s_G(β)` and separator exponent `σ`, `δ_sep` | `s_G(β)` = least `|S|` with every component of `G−S` of size `≤βn`, `β∈(½,1)`; for a family, `σ:=inf{α: s(n)=O(n^α)}`; define `δ_sep:=1/(1−σ)` if `σ<1`, `∞` if `σ=1` | graph | intrinsic to graph family; model-independent for vertex separators | doubling dimension (binary tree: `s=1`, `dim_dbl=Θ(log n)`); diameter |
| **D5** | Interval dimension / interval profile | for locally finite poset, order interval `I(p,q)={r:p≺r≺q}`; `d_int` defined by `|I(p,q)| ≍ ℓ(p,q)^{d_int}` where `ℓ` is longest-chain link length (Brightwell–Gregory scaling in sprinklings, eq. (22) of Surya 2019 `[P]`); also interval-abundance distribution `N_m^d` (Surya §4.7 `[P]`) | locally finite poset; no metric | intrinsic order profile **on a manifold-like family**; estimator when used to infer a continuum `d` | graph ball growth of the Hasse diagram; not the same as ordering-fraction dimension (KR posets: §1.5) |
| **D6** | Operational dimension / profile | for a declared communication model: `τ_ε(G)=min{t: |B(v,t)|≥εn ∀v}` (LOCAL model, Linial 1992 `[P]`); or regeneration depth `t(n)`; or cut capacity across down-sets (T2 Thm 3.2 `[I]`). If `τ_ε≍(εn)^{1/d_op}`, read `d_op=1/β` from fitted exponent `β` | protocol model (sync/async, unbounded vs bounded messages, bandwidth) | model-relative; depends on architecture and observation semantics | any graph metric exponent; LOCAL allows unbounded messages, so cut capacity does not apply there (D2 §4.3 `[I]`) |
| **D7** | Statistical order estimators | ordering fraction `r=2R/(n(n−1))`, Myrheim–Meyer inversion `⟨R⟩/⟨n⟩²=f_0(d)`, `f_0(d)=Γ(d+1)Γ(d/2)/(4Γ(3d/2))` (eqs. (14),(17)–(18) Surya `[P]`); `k`-chain ratios; longest-chain `⟨ℓ⟩/(ρ_c V)^{1/d}→m_d`, `1.77≤m_d≤2.62` (eqs. (21)–(22) `[P]`); interval abundance `N_m^d`; spectral dimension | finite poset + ensemble/embedding assumptions | **estimator**, not an intrinsic invariant of one finite poset; requires manifold-likeness, sprinkling, scale window, ensemble averaging (Surya §4.1, §5.4 `[P]`; D2 §2.4 `[I]`) | exact dimension; two estimators can disagree on the same family |
| **D8** | Embedding dimension `dim_c`, `dim_1` | least `d` with a (1+`c`)-distortion embedding into `ℓ_p^d` (or normed space), `dim_1` for isometry (Linial–London–Rabinovich 1995 Def. 2.1 `[P]`; D2/H3 `[I]`) | supplied host normed space | representation-relative | doubling dimension or graph topology; LLR Prop. 5.5: isometric normed dimension `d` ⇒ degree `≤3^d−1` |
| **D9** | Asymptotic dimension `asdim` | coarsely: for all `R`, a uniformly bounded cover of multiplicity `≤n+1` with `R`-disjoint families (Gromov) | coarse metric space | intrinsic coarse invariant | **all finite fabrics have `asdim=0`**; only informative for infinite/uniform families |
| **D10** | Topological dimension | covering dimension of a chosen topology on events | topological space | representation choice | anything order-theoretic unless a topology is supplied |
| **X** | *Not dimension notions*: degree `Δ`, diameter `D`, vertex/edge connectivity `κ`, expansion `h`, treewidth, girth, Betti number | graph/matroid parameters | graph | — | none is a dimension; they constrain volume–diameter tradeoffs but are independent of D2–D9 (table §2) |

### 1.2 Decision rules for using the word "dimension"

Every occurrence must specify: (i) the symbol from D1–D10; (ii) the carrier (order / cover graph / supplied metric / host space / statistical ensemble); (iii) supplied vs derived vs estimator; (iv) quantifier and scale (`inf_v`/`sup_v`, `liminf`/`limsup`, radius window, ensemble); (v) whether it is being claimed as necessary, recoverable, intrinsic, or emergent. If any item is missing, the claim is under-specified. In particular: `dbl`-dimension of a finite fabric is obtained from its **cover-graph metric**, not from a tuple of local degrees; on a fixed finite fabric `D2`, `D9` are trivial and `D7` is estimator-only.

### 1.3 Agreement conditions (when the notions co-vary)

- **Uniform two-sided ball growth ⇔ bounded doubling (exponent level).** If `c r^d ≤ |B(v,r)| ≤ C r^d` for all `v,r≥1`, then `d ≤ dim_dbl ≤ d log₂5 + log₂(C/c)` (D2 Prop. D2.2 `[I]`). Bounded doubling alone gives only the upper bound.
- **Bounded degree + bounded doubling ⇒ strongly sublinear separators.** D2 Prop. D2.3 `[I]`, via Dvořák–Norin: `∇_k(G)=O(k^d)` and balanced separators `O(n^{1−1/(4d+3)})`. Exponent not tight.
- **On `ℤ^d` (and periodic lattices):** `d_growth=d_dbl=d_A=dim_c=dim_1=asdim=d`, `δ_sep=d`, `s(n)=Θ(n^{1−1/d})`, `τ_ε=Θ((εn)^{1/d})` (D2 §2.3, LLR Cor. 5.12 `[I]`). All notions agree on this specialization; this is a supplied-lattice fact, not a premise.
- **Manifold-like causal sprinkling:** D7 estimators and D5 longest-chain scaling converge to the same continuum `d` only under manifold-likeness (faithful Poisson sprinkling + assumption that `C` is well approximated by a `d`-dimensional spacetime), large intervals and ensemble averaging; estimators are scale-dependent (Surya §4.1, §5.4 `[P]`; D2 §2.4 `[I]`).

### 1.4 Independence witnesses (which pairs of notions fail to determine each other)

1. **Spiked ray** (infinite locally finite tree; ray with `k` spikes of length `k` at vertex `v_k`): growth exponent `3` at every basepoint, `dim_dbl=∞`, `asdim=1`, separators `O(1)`, treewidth `1` (D2 §3.4 `[I]`). Kills: `growth(d)<∞ ⇒ dim_dbl<∞`; `small separators/asdim ⇒ growth≡0`.
2. **3-regular expander family:** bounded degree, diameter `Θ(log n)`, exponential local growth until half-size, `dim_dbl=Ω(log n)`, no sublinear balanced separator, requires `Ω(log²n)` embedding dimension for constant distortion, `Ω(log n)` distortion in every `ℓ_p` (D2 §3.2; T2 Prop. 4.2–4.3 `[I]`, LLR 1995 `[P]`). Kills: `low diameter + bounded degree ⇒ low dimension`.
3. **Star `K_{1,n−1}`:** diameter `2`, `dim_dbl=Θ(log n)`, unit-ball density `M=n`; not in bounded-density geometric class. Kills: `low diameter ⇒ low dimension` without density/degree bounds.
4. **Complete binary tree of height `h` (`n=2^{h+1}−1`, `Δ=3`):** diameter `Θ(log n)`, `dim_dbl=Θ(h)=Θ(log n)`, balanced separator `1`, `asdim=1` infinite/`0` finite. Kills: `small separators ⇒ bounded doubling`; reinforces diameter ≠ dimension.
5. **Kleitman–Rothschild posets** (asymptotically almost all `n`-element posets; three layers, `≈n/4` bottom, `n/2` middle, `n/4` top): ordering fraction `R/n²∈[1/8,3/16]`, so the Myrheim–Meyer inversion returns a finite `d∈(2,3)` (`f_0(2)=1/4`, `f_0(3)≈0.114`), while every chain has at most 3 elements so `ℓ≤2` and the longest-chain scaling returns `d_eff→∞` (D2 §3.5 `[I]`, using Surya §3.1 `[P]` and eqs. (18),(21)). Kills: estimator agreement without manifold-likeness.
6. **Annulus plus origin** in `ℤ²`: bounded doubling/Assouad dimension but KR dimension `Θ(log n)`; adding one point destroys bounded KR dimension (Gupta et al. §1.3 `[P]`, D2 §3.6 `[I]`). Kills: robustness of counting-measure dimension under submetrics.
7. **Order dimension vs spacetime dimension:** `dim_OM(S_n)=n` (H3 Lemma 3.2 `[I]`); chain `dim_OM=1` but `1+0`-causal order; antichain `dim_OM=2` with no causal relations; only for `d=2` do `d`-orders correspond to Minkowski diamonds — for `d>2` `d`-orders embed in "light-cubes" (Surya §6.4 `[P]`, D2 §5 `[I]`). Kills: order dimension = causal/spacetime dimension.
8. **Finite CA fabrics (L1):** shell-growth exponents `1.0` (Rule 90), `1.0` (Rule 110), `2.0` (Life), `1.0843` (radius-4 1D template), `1.1162` (block CNOT) — finite-`H` bias means these are **estimates on a declared finite window**, not recovered spatial dimensions (L1 `[I]`, `SYNTHESIS_WAVE2 §2.4`).

---

## 2. Matched-local-budget comparison: grids, trees, expanders, low-diameter fabrics

**Matched budget** means: same per-event alphabet `b=1` bit, same fan-in/out (degree) bound `Δ=4`, same event count `N`, and causal-template/DAG realizations of the same kind of task (one-shot `n`-input gather, and below, sustained state/repair). No metric is *assumed* except where a row says supplied/cover-graph metric.

| Fabric (size `N`, matched `b,Δ`) | Cover diameter `D` | Gather depth `t(n)` for `n=Θ(N)` inputs (T2 Thm 3.1/Prop. 2.4 `[I]`) | Doubling `dim_dbl` (cover metric) | Separator `δ_sep` | Vertex connectivity `κ` | Density/degree caveat |
|---|---|---|---|---|---|---|
| Path `P_N` | `N−1` | `Θ(N)` | `1` | `1` | `1` | in bounded-density class |
| 2-D torus `L×L`, `N=L²` | `Θ(√N)` | `Θ(√N)` | `Θ(2)` | `2` | `4` (≤Δ) | in class, `M=O(1)` |
| 3-D grid, `N=L³` | `Θ(N^{1/3})` | `Θ(N^{1/3})` | `Θ(3)` | `3` | `6` (degree 6; with `Δ=4` variant bounded ≤4) | in class, `M=O(1)` |
| Balanced binary tree | `Θ(log N)` | `Θ(log N)` | `Θ(log N)` | `1` | `1` | in class (cover metric) |
| 4-regular expander family | `Θ(log N)` | `Θ(log N)` | `Ω(log N/log log N)` (unbounded with `N`; T2 Prop. 4.3 `[I]`) | `∞` (linear separators) | `≤4=Δ` | in class; low diameter is expansion |
| Star `K_{1,N−1}` | `2` | `1` (into hub) | `Θ(log N)` | `1` | `1` | unbounded degree/density (`M=N`) |
| One-event hub (`C_U`) | `0` | `0` | `0` | `0` | — | unbounded alphabet `B=Θ(N)`; outside bounded budget |

**What the table proves (non-forcing).** Under matched `(b,Δ,N)` the same one-shot gather task is realized by rows with every `(D, dim_dbl, δ_sep)` profile; no row is preferred by behavior alone (T2 Prop. 2.4, Thm 5.1 `[I]`). What changes is the resource profile: grids have bounded `dim_dbl` and polynomial depth; trees/expanders have logarithmic depth and unbounded `dim_dbl`; trees additionally have `O(1)` separators; stars pay unbounded degree; the hub pays unbounded alphabet.

**A clean volume–diameter corollary in the supplied-metric class.** Let `F∈C_G(δ,M)` (supplied metric `d_E`, direct steps of length `≤1`, every unit ball `≤M` events, doubling constant `2^δ`) with a connected cover graph on `N` events and cover-graph diameter `D`. Since cover-graph steps have metric length `≤1`, all events lie within metric distance `D` of any anchor, so
`N ≤ |B(a,D)| ≤ M(2D)^δ`, hence `D ≥ ½ (N/M)^{1/δ}`. `[H, immediate from T2 Thm 4.1 with t=D]`
Thus **no bounded-density family with bounded doubling dimension and bounded alphabet can have `O(log N)` diameter**; logarithmic diameter at fixed `Δ` and `M` forces `δ=Ω(log N/log log N)`. This is just the one-shot bound in diameter form (cf. LLR Lemma 5.6 `[P]`), and it is why expanders/trees are "non-geometric low-diameter" fabrics.

---

## 3. Sustained organization: formalization and the analogue theorem

### 3.1 Definitions (deliberately explicit; no supplied clock or metric in the base definitions)

Let `F` be a finite local fabric with causal DAG generating `≺`, per-event alphabet `Σ_e` with `|Σ_e|≤2^b`, fan-in/out `≤Δ`. A **sustained organization** on `F` is a sequence of **epochs** `r=0,…,R`, each with a designated **organization region** `K_r⊆E` (a set of events; in a layered presentation, a cut), together with a finite **state set** `S` (`|S|=2^n`), such that:

- **(SO-record)** for each `r` there is an injective record map `c_r:S→∏_{e∈K_r}Σ_e` (distinguishable states have distinct event-state tuples on `K_r`); "state" means operational state in the sense of T1 Def. 3 `[I]`, and the record map is the identity of the configuration family restricted to `K_r`.
- **(SO-persistence)** consecutive epochs are connected by the causal order: for each `x∈S`, the events of `K_{r+1}` are computed by the local rules from predecessors in the causal past of `K_r` (replacement/derivation, not a supplied clock).
- **(SO-repair, tolerance `f`)** for every `r` and every deletion set `D⊆K_r` with `|D|≤f` (adversarial, excluding any externally designated fault-free boundary), the surviving record `c_r|K_r\D` is still injective on `S`, and there is an admissible completion in which epoch `r+1` exists (i.e. repair/regeneration succeeds).
- **(SO-confinement, optional, metric)** under a supplied metric `d_E` on `F`, all `K_r` lie within distance `R_conf` of an anchor `a_r` (e.g. an embedded observer or designated regeneration site).
- **(SO-generativity, kept separate)** there are unboundedly many epochs with operationally distinct types in the sense of T1's `CG` `[I]`; mere periodic persistence or duplication does **not** satisfy this.

The base definitions use only order and local rules; the metric confinement is an added axiom, named where used.

### 3.2 Theorem S1 (confined sustained-state volume bound) `[H]`

**Hypothesis.** `F∈C_G(δ,M)`: supplied metric `d_E`, direct causal steps of length `≤1`, every unit ball contains at most `M` events, doubling constant `λ=2^δ≥2`; per-event alphabet `≤2^b`. At epoch `r`, `K_r` records `2^n` states and tolerates deletion of any `f` events (SO-record, SO-repair); `K_r⊆B(a,R)` for some anchor `a` and `R≥1`.

**Conclusion.**
`n/b + f ≤ |K_r| ≤ |B(a,R)| ≤ M λ^{⌈log₂ R⌉} ≤ M(2R)^δ`,
and hence
`R ≥ ½ ((n/b + f)/M)^{1/δ}`.
Equivalently `n + b f ≤ b M (2R)^δ`.

**Proof.** (i) For every `D⊆K_r`, `|D|≤f`, the map `c_r|K_r\D:S→∏_{e∈K_r\D}Σ_e` is injective. The code `C={c_r(x):x∈S}⊆∏_{e∈K_r}Σ_e` therefore has minimum Hamming distance `≥f+1`. The Singleton bound gives `|C|=2^n ≤ (2^b)^{|K_r|−f}=2^{b(|K_r|−f)}`, i.e. `|K_r|≥f+n/b`. (ii) Every direct step has metric length `≤1`; any event in `K_r` is at metric distance `≤R` from `a`, so `K_r⊆B(a,R)`. (iii) Doubling: iterating the cover `λ`-fold at `⌈log₂R⌉` halvings gives `|B(a,R)|≤Mλ^{⌈log₂R⌉}≤M(2R)^δ` (T2 Thm 4.1 proof `[I]`). Combine. ∎

**Remarks.**
- **This is the sustained analogue of depth–volume–doubling.** In the one-shot theorem, `n` distinct influencing inputs must lie in a causal cone of depth `t`, giving `n≤M(2t)^δ`. Here the persistent state `n` **plus** its fault redundancy `f` must lie in a confined region of supplied radius `R`, giving `n/b+f≤M(2R)^δ`. Persistence in a bounded region is bounded by geometric volume; radius, dimension, density, alphabet and redundancy are the five currencies.
- **Grid sharpness (volume term).** For the `d`-dimensional grid with its cover metric, `M=Θ(2^d)`, `δ=Θ(d)`, `|B(a,R)|=Θ_d(R^d)`: the bound reads `n/b+f≤Θ_d(R^d)`, matching `|K_r|≤Θ_d(R^d)`. For `f=0`, `n=b|K_r|` is achieved by the identity record; for `f>0` with fixed `b`, the volume term is tight but the redundancy term is the Singleton bound, attained by MDS codes only when the alphabet grows with `|K|` (see §7 residual gap).
- **No geometry is forced by saying "sustained".** If `R` grows, the bound weakens; if `δ` is dropped, it disappears; if `M` grows, all states can be colocated at one event. It is a conditional tradeoff in `C_G(δ,M)`, not a derivation of `d_E` or `δ`.

### 3.3 Theorem S2 (local regeneration depth bound) `[H]`

**Hypothesis.** At epoch `r+1` an anchor event `a` must determine the state `∈S` (`|S|=2^n`) from the surviving record events `e_1,…,e_s` of the previous epoch (i.e. there is a decoding function `∏_{i}Σ_{e_i}→S`), each `e_i` has a directed causal path of length `≤t` to `a`, and `F∈C_G(δ,M)` as above with per-event alphabet `≤2^b`.

**Conclusion.** `s≥n/b` (since `2^n≤∏_i|Σ_{e_i}|≤2^{bs}`) and every `e_i∈B(a,t)`, so `n/b≤s≤M(2t)^δ`; hence
`t ≥ ½ (n/(bM))^{1/δ}`.
In particular, with `b,M` fixed: (i) `t=O(log n)` forces `δ=Ω(log n/log log n)`; (ii) fixed `δ` forces `t=Ω(n^{1/δ})`.

**Proof.** Decoding surjectivity onto `S` gives `2^n≤∏_i|Σ_{e_i}|`; each path of length `≤t` with steps `≤1` puts `e_i` in `B(a,t)`; doubling caps `|B(a,t)|`; combine. ∎

This is T2 Thm 4.1 (`[I]`) with `s≥n/b` inputs; the "sustained" content is that every epoch must pay regeneration depth `t` again, and repair under deletion can only remove candidate paths, never shorten the causal cone.

### 3.4 Theorem S3 (repair connectivity and its ceiling at bounded degree) `[H]`

**(a)** If a distinction is recoverable at `a` after deletion of any `f` events, then for every pair of down-sets separating its record from `a`, the boundary capacity is at least `f+1` bits-events; in particular, if the record is a single event `e` with out-degree `≤d`, then `f+1≤d`, and if it is a set `A` with boundary capacity `≤Δ|A|`, then `f+1≤Δ|A|` (T2 Thm 3.4 and Thm 3.2 `[I]`). **(b)** Every graph of maximum degree `Δ` has vertex connectivity `κ≤Δ`; hence expansion does not provide unbounded fault tolerance: a bounded-degree expander tolerates at most `Δ` (or `O(f)` degree for tolerance `f`) adversarial event deletions if the organization must remain causally connected to a single anchor. Unbounded `f`-fault repair therefore forces unbounded local degree/density, unbounded distributed record size `|A|` (replication), or replacement of observer-recoverability by fabric-existence somewhere ("some copy survives in some component") — the `DIRECTION.md` distinction between event existence and observer access. `[H, (a) from T2; (b) elementary κ≤Δ]`

### 3.5 Theorem S4 (generativity is a lexical bound before it is a geometric one) `[H] / [I]`

T1 Theorem 1 `[I]` (bounded interface: alphabet `q`, interface bound `m`, `N_m=1+q+…+q^m`): operational types inject into subsets of a set of size `N_m²`, so every strict progressive (`CG`) chain between states has length at most `2^{N_m²}`. This bound mentions no topology, metric, degree or dimension. Consequently:

1. Any realization class with fixed `(q,m)` — hence also any class with fixed `(b,Δ,δ,M)` — contains **no** unbounded strict progressive type chain; sustained *generative* organization in the T1 sense is impossible in that class, whatever the geometry. Geometry cannot purchase generativity under a fixed interface.
2. Conversely, in any class where generativity is possible (unbounded interface/alphabet/rule description or external description), the extra freedom also trivializes geometric forcing: central collapse realizes any finite relation (T2 Prop. 2.1 `[I]`), and the same generative protocol can be hosted on grids, trees or expanders at different `(δ, depth, separator)` profiles (no geometry is necessary; cf. FALSIFICATION H-GEO-G). 
3. In a geometric class `C_G(δ,M)` with fixed `(δ,M,b,Δ)` and a **bounded confinement radius** `R`, there are only `≤M(2R)^δ` events in `K_r`, hence at most `2^{M(2R)^δ}` possible record supports and states per epoch; an unboundedly progressive chain would need unbounded `R` (unbounded causal volume) or unbounded interface/alphabet. It does not force `δ` to grow.

So sustained generativity neither forces a dimension nor is forced by one; the two obstructions are different currencies.

### 3.6 Matched-budget consequences for sustained organization

Take `b=1`, `Δ=4`, `N` events, state size `n=Θ(N)` bits (or state `Θ(1)` and redundancy `f`), and confinement/regeneration radius `R` or depth `t`:

- **2-D torus:** `dim_dbl=2`, `κ=4` ⇒ tolerates `f≤3` single-anchor deletions; confined radius for `n` bits `R=Ω(√n)`; regeneration depth `t=Ω(√n)`; separator `Θ(√N)`. Sustains `Θ(N)` bits locally, but every global repair/readout is polynomial.
- **Balanced binary tree:** `dim_dbl=Θ(log N)`, `κ=1` ⇒ **no** single-anchor `f≥1` repair (deleting a cut vertex isolates the anchor from a whole subtree); yet `Θ(N)` bits can be recorded within cover radius `Θ(log N)` and regenerated in `Θ(log N)` if no deletion hits a separator; separator `1`.
- **4-regular expander:** `dim_dbl=Ω(log N/log log N)` (unbounded), `κ≤4` ⇒ `f≤3`; `Θ(N)` bits within radius `Θ(log N)`; regeneration depth `Θ(log N)`; separator `Θ(N)` (linear). Logarithmic regeneration is bought with unbounded doubling dimension and absence of sublinear separators.
- **Star / hub:** logarithmic/constant radius only by unbounded degree (`M=N`) or unbounded alphabet; outside the bounded budget.

**Verdict.** Under matched local budget there is no fabric that has simultaneously (i) bounded doubling dimension, (ii) bounded density/degree, (iii) logarithmic confinement or regeneration radius for `Θ(N)` persistent bits, and (iv) super-constant fault tolerance with single-anchor recoverability. Grids, trees, expanders and stars each fail a different clause; sustained organization selects a **profile tradeoff**, not a dimension.

---

## 4. Extra axioms for geometric or Malament-type claims

### 4.1 The exact HKMM statement (as stated in a primary review read this pass)

Surya (2019), §2 and Theorem 2.1 (HKMM) `[P]`: Let `(M_1,g_1)` and `(M_2,g_2)` be two `d`-dimensional spacetimes (`d>2`); suppose both are future- and past-distinguishing (`I^±(p)=I^±(q)⇒p=q`; footnote 5) and without closed causal curves. If `f_b:M_1→M_2` is a **chronological bijection**, i.e. a bijection with `x≺≺_1 y ⇔ f_b(x)≺≺_2 f_b(y)` for all `x,y∈M_1` (eq. (2)), then the spacetimes are **conformally isometric**: `f_b,f_b^{-1}` are smooth (relative to the supplied manifold topology and differentiable structure) and `f_* g_1=λ g_2` for a smooth strictly positive `λ`.

According to Surya §2 `[P]`, Hawking–King–McCarthy (1976) proved the strong-causality version; Malament (1977) generalized it to future- and past-distinguishing spacetimes. Original papers not read this pass `[R]`: D. Malament, *J. Math. Phys.* **18**(7), 1399–1404 (1977), DOI 10.1063/1.523436; S. W. Hawking, A. R. King, P. J. McCarthy, *J. Math. Phys.* **17**, 174–181 (1976). Meta-level literature label: `[P]` for the review statement, `[R]` for the originals.

### 4.2 What the theorem does and does not supply

Supplied by the theorem's hypotheses, **not derived**: (M1) the event sets `M_1,M_2` are *already* `d`-dimensional smooth manifolds with Lorentzian metrics `g_1,g_2` — dimension, topology, differentiable structure are premises; (M2) `d>2`; (M3) future and past distinguishing (strong causality in the original HKM version); (M4) the full continuum chronological relation and a bijection onto all events of both spacetimes; (M5) equality of the two dimensions `d`. Derived: conformal isometry, i.e. metric up to a smooth positive conformal factor `λ`. **Not derived**: the dimension value `d` from the order (both sides must already have equal `d`), the conformal factor/scale (hence any duration, volume or length scale), any discrete/finite order, or manifold-likeness of a discrete poset. Zeeman's (1964) theorem in `M^d`, `d>2`, similarly reconstructs the chronological automorphism group as inhomogeneous Lorentz + dilations from the supplied continuum chronological poset (Surya §2 `[P]`).

### 4.3 Consequences for any causal-fabric claim

A "Malament-type" conclusion from a causal fabric therefore requires, at minimum, the following extra axioms beyond the Wave-2/3 carrier `(E,≺, local rules)`:

1. **Continuum/manifold axiom:** the event set is (or is intertranslatable with) the event set of a smooth Lorentzian manifold of dimension `d>2`; the fabric's discrete events are not themselves the carrier of HKMM.
2. **Chronological completeness:** the order used is the chronological relation `≺≺` (or causal relation with the hypotheses of the precise theorem) on *all* points, with a **bijection** preserving it in both directions — not a finite poset, not a locally finite causal set, not a coarse-grained quotient.
3. **Causal-condition axiom:** future and past distinguishing (at least strong causality in HKM 1976), no closed causal curves.
4. **Dimension-supply axiom:** equal `d>2` is given, not inferred. No theorem here returns the number `d` from order alone.
5. **Scale is never recovered:** only conformal class; any statement about metric intervals, volumes, proper time or curvature requires an additional volume/scale axiom (e.g. a measure or sprinkling density `ρ_c`).

For a **discrete** causal set `C`, the route is different and only statistical: one assumes `C` is **manifold-like**, i.e. generated by a faithful Poisson sprinkling into a `d`-dimensional spacetime at density `ρ_c`; one fixes an order estimator (D5/D7), a scale window and an ensemble/averaging convention; then the estimator converges to `d` as `ρ_c→∞` (Myrheim–Meyer, `k`-chains, longest-chain `m_d`, interval abundance; Surya §4.1, §4.3, §4.7 `[P]`). No exact recovery theorem holds; the Hauptvermutung is open, estimator fluctuations and small-scale dimensional running are documented (Surya §4.1, §5.4 `[P]`; D2 §2.4 `[I]`). Spacelike distance additionally requires a non-order prescription (Rideout–Wallden 2009 `[A]`: proposes definitions reproducing spatial distance in finite Minkowski regions with numerical evidence, conjectural for curved spacetimes). Nor may a finite-valency graph skeleton be used to carry this geometry: Bombelli–Henson–Sorkin Theorem 1 and corollary (H3 §5.4, T2 §5.2 `[I]`/`[P]`) forbid a Lorentz-equivariant direction/finite-neighbour selection for `d>1`; bounded degree is an extra symmetry-breaking axiom, not a consequence of Lorentzian geometry. Boundary evidence that estimators are not intrinsic: the Kleitman–Rothschild family gives finite MM dimension but divergent longest-chain dimension (§1.4; D2 §3.5 `[I]`).

**Exact extra-axiom summary for a Malament-type claim:** manifold of dimension `d>2` + future-and-past-distinguishing (or strong causality) + chronological bijection on the whole continuum event set ⇒ conformal isometry; **dimension `d`, manifold structure, scale, discreteness and computational generativity are all separate inputs, none supplied by the conclusion.**

---

## 5. Synthesis against `DIRECTION.md` and Wave-3 T5

1. **Dictionary.** "Dimension" names at least ten different invariants (D1–D10) plus six non-dimension graph parameters. They agree on periodic Euclidean lattices (`ℤ^d`) and co-vary under bounded degree + bounded doubling, but separate on explicit counterexamples (spiked ray, expander, tree, star, KR posets, annulus+origin, finite CA windows). Any claim must name the invariant, carrier, quantifier, scale and supplied structure; a single scalar dimension of an arbitrary fabric does not exist.
2. **Sustained analogue.** The sustained-organization analogue of the one-shot depth–volume–doubling bound is the pair **Theorem S1** `n/b+f≤M(2R)^δ` (confined persistent state plus redundancy) and **Theorem S2** `t≥½(n/(bM))^{1/δ}` (per-epoch regeneration depth), with **Theorem S3** (fault tolerance is cut capacity, capped by degree `κ≤Δ`) and **Theorem S4** (generativity is bounded lexically by interface/alphabet before geometry enters). These are elementary consequences/reformulations of T2 Thm 4.1, T2 Thm 3.2/3.4 and T1 Thm 1 in the new "epoch + repair" vocabulary; no new external theorem is claimed and the proofs are self-contained under the stated hypotheses.
3. **Matched budget.** Grids, trees, expanders and stars under matched `(b,Δ,N)` realize the same one-shot behavior and the same local regeneration task with pairwise incompatible profiles: grids bounded `δ` + polynomial radius; trees bounded degree + logarithmic diameter but `dim_dbl=Θ(log N)` and `κ=1`; expanders logarithmic diameter + linear separators but `dim_dbl=Ω(log N/log log N)` and `κ≤Δ`; stars/hubs pay degree/alphabet. No fixed geometry, dimension, separator exponent or diameter is forced; the only robust statement is the tradeoff inequality in `C_G(δ,M)` and its repair/generativity companions.
4. **Malament-type claims.** HKMM recovers conformal geometry only under manifold + `d>2` + distinguishing + continuum chronological bijection axioms; it supplies neither `d`, nor scale, nor discrete geometry. Any physical-lift claim from a Wave-2/3 fabric must add these explicitly and must not read dimension or curvature from graph connectivity.
5. **What would change the picture.** (i) An intrinsic (metric-free) definition of a growth/interval exponent that agrees with D2/D3 on a nontrivial class of fabrics and is invariant under subdivision and retiming; (ii) a binary-alphabet achievability result closing Theorem S1's coding gap; (iii) a theorem ruling out *all* bounded-resource sustained-generative implementations, or a certified expander/tree construction realizing T1's `CG`/`UA` at matched budget (H-GEO-G), which would decide whether generativity adds any geometric constraint at all; (iv) a causal-fabric fibration/Malament bridge theorem specifying the exact coarse-graining/continuum limit.

---

## 6. Open problems

1. **Scale-invariant intrinsic dimension.** `dim_dbl`/`D2` are metric-relative; `dim_OM` is intrinsic but not spatial; interval profiles `D5` are intrinsic but estimator-dependent. Is there a coarse-graining-invariant growth exponent definable from `(E,≺,local interfaces)` alone that is non-trivial on locally finite fabrics and reduces to `d` on manifold-like causal sets? (Would require a canonical interval/volume structure, not supplied in the base carrier.)
2. **Coding at matched alphabet.** Theorem S1 is the Singleton bound; for `b=1` binary records the achievable relation between `(n,f,N)` is governed by binary code bounds (Hamming/Plotkin/LP), so the exact sustained-repair boundary at matched budget is open here.
3. **Intrinsic schema/epoch selection.** Epochs `K_r` are supplied in §3.1; can they be selected intrinsically (e.g. canonical cuts/levels) rather than from an external schedule? T8's schema-selection problem reappears.
4. **Local repair with distributed observers.** Theorem S3 distinguishes fabric-existence from observer-access; characterize repair when no single anchor sees the whole organization but a network of observers can each maintain a local fragment (a distributed-repair analogue of T5's observer taxonomy).
5. **Generativity × geometry.** Execute H-GEO-G analytically or experimentally: either prove a bounded-resource obstruction that includes geometry (unlikely given S4), or exhibit matched-budget `CG`-chains on expander/tree/torus with explicit interfaces and controls, preserving T1's W7 caveat that `CG` admits preprogrammed towers.
6. **Exact Malament bridge.** Formulate a precise coarse-graining map from locally finite posets to spacetimes under which the HKMM hypotheses hold in the limit, and state which quantitative dimension estimator (D5/D7) is consistent with it; no such theorem exists in the sources read.

---

## 7. Residual risks and caveats

- **Timebox; no new experiments.** The matched-budget predictions in §2/§3.6 are analytic; H-GEO-G laboratory execution is a Wave-3 priority not performed here.
- **Primary-source scope.** HKMM statement read from Surya (2019) Theorem 2.1 `[P]`; Malament (1977) and HKM (1976) originals not read `[R]` — exact original theorem numbers/pages unverified here, though D2/T2 also relied on the review. Rideout–Wallden read as abstract only `[A]`. Myrheim–Meyer/`k`-chain/longest-chain/interval-abundance equations copied from D2's primary reading and re-verified this pass against the Surya HTML (§4.1, §4.7).
- **Derived results.** Theorems S1–S4 are elementary rearrangements/strengthenings of T2/T1/standard coding and graph facts; they are self-contained but not independently audited or formalized. No novelty is claimed for the packaging; the confined-sustained-state formulation appears elementary in the literature but was not searched as a named object.
- **Estimator caveats.** `f_0(d)` inversion on KR posets `[1/8,3/16]` gives `d∈(2,3)` only up to the large-`n` approximation `r≈2f_0(d)` and omitted constants in the KR sublayer sizes (D2's derivation `[I]`); treat as an order-of-magnitude separation, not a precision estimate.
- **Binary coding gap** flagged above; **no-staged-files** confirmed (only this file written, no commit).

---

## 8. References (exact records as read)

1. `[P]` S. Surya, "The causal set approach to quantum gravity," *Living Reviews in Relativity* **22**, 5 (2019), arXiv:1903.11544v2. Read this pass from HTML: §2 (history; Zeeman 1964; HKM 1976; Malament 1977; eqs. (1)–(2); footnote 5 on distinguishing; Theorem 2.1 HKMM); §4.1 (ordering fraction eq. (14), Myrheim–Meyer eqs. (17)–(18), longest-chain eqs. (21)–(22)); §4.7 (interval abundance eq. (51)). URL: https://arxiv.org/html/1903.11544v2. (Also used in D2/H3/L1.)
2. `[A]` D. Rideout, P. Wallden, "Spacelike distance from discrete causal order," *Class. Quantum Grav.* **26**, 155013 (2009), arXiv:0810.1768v3. Abstract read: spacelike distance prescription for causal sets, numerical evidence in finite Minkowski regions, Hauptvermutung conjecture. URL: https://arxiv.org/abs/0810.1768.
3. `[R]` D. B. Malament, "The class of continuous timelike curves determines the topology of spacetime," *Journal of Mathematical Physics* **18**(7), 1399–1404 (1977), DOI 10.1063/1.523436. Original not read; statement via Surya `[P]`; bibliographic record verified by web search.
4. `[R]` S. W. Hawking, A. R. King, P. J. McCarthy, "A new topology for curved space–time which incorporates the causal, differential, and conformal structures," *J. Math. Phys.* **17**, 174–181 (1976). Original not read; cited via Surya `[P]`.
5. `[P]` A. Gupta, R. Krauthgamer, J. R. Lee, "Bounded geometries, fractals, and low-distortion embeddings," *Proc. 44th IEEE FOCS* (2003), pp. 1–11. Read via D2 `[I]`: doubling constant/dimension p. 1, Prop. 1.1 p. 3, Prop. 1.2 and annulus-plus-origin p. 3.
6. `[P]` N. Linial, E. London, Y. Rabinovich, "The Geometry of Graphs and Some of Its Algorithmic Applications," *Combinatorica* **15**(2), 215–245 (1995). Read via D2/T2 `[I]`: Def. 2.1 p. 4; Prop. 4.2 p. 12; Prop. 5.5, Lemma 5.6 p. 14; Cor. 5.12 p. 15; Thm 6.1 p. 16.
7. `[P]` N. Linial, "Locality in Distributed Graph Algorithms," *SIAM J. Comput.* **21**(1), 193–201 (1992). Read via D2/H3 `[I]`: p. 194 (t-round view = labeled t-ball; O(diameter) upper bound).
8. `[P]` L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry breaking: a theorem," *Mod. Phys. Lett. A* **24** (2009) 2579–2587, arXiv:gr-qc/0605006. Read via H3 `[I]`: Theorem 1 p. 4, finite-valency corollary p. 5.
9. `[R]` B. Dushnik, E. W. Miller, "Partially Ordered Sets," *Am. J. Math.* **63**(3), 600–610 (1941), DOI 10.2307/2371374; standard-example bound proved inline in H3 Lemma 3.2 `[I]`.
10. `[I]` Internal Wave-1/2 notes read in full this pass: `D2-dimension-separators.md`; `H3-forced-geometry.md`; `T2_resource_forcing_geometry.md`; `L1_ca_spacetime.md`; `SYNTHESIS_WAVE2.md`; `FALSIFICATION_PROGRAM_WAVE2.md` (H-GEO-N/B/G sections).
