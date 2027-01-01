# F1 — Contact-process, stochastic-CA and dynamic-network reference for our feedback active-connectivity-maintenance model

*Round 2, Program F (infinite and asymptotic systems). Additive reference note.
Orientation follows `DIRECTION.md`, `AGENTS.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/orientation.md` and
`OPERATOR_DIRECTIVE.md`. No audit loop. Primary-source locators and
read-status are in §7. The concise report is §8 (≤250 words).*

## 0. Orientation record (AGENTS.md)

1. **Question from `DIRECTION.md` / operator directive.** Under what conditions
   can a causal fabric maintain and develop the connectivity and activity
   needed for its own continuation? Specifically, what do established results
   on contact processes, stochastic cellular automata and dynamic networks
   establish about survival, extinction, thresholds and scaling, and where does
   our feedback active-connectivity-maintenance (FACM) model differ?
2. **Alternatives and assumptions.** Apparent persistence can come from a
   static graph, state-independent dynamic edges, state-dependent adaptive
   edges, supplied potential connectivity, a well-mixed mean-field limit, a
   chosen threshold definition (invasion vs persistence vs metastable
   lifetime), a chosen process measure, or a finite-size crossover mistaken
   for a phase transition. Here we compare only after naming graph dynamics,
   rates, order of limits and the threshold observable.
3. **Advance, boundary, failure.** Advance: an exact map from primary
   theorem conditions to the FACM model, with explicit non-transfer boundaries.
   Boundary: finite-graph a.s. extinction coexisting with growing lifetimes;
   dynamic networks that help or immunise; adaptive networks with
   non-monotonicity and first-order transitions. Failure: importing Harris or
   directed-percolation thresholds to FACM, reading mean-field bistability as a
   finite-`N` or infinite-volume theorem, or claiming novelty for adaptive
   bistability/feedback.
4. **Avoiding count/checklist progress.** Cited theorems and exact finite-`N`
   values are reference points and controls, not progress measures. The
   conceptual question is whether feedback between activity and maintained
   connectivity changes survival/extinction mathematics.
5. **Unresolved.** No rigorous infinite-volume or growing-family threshold and
   scaling class is known for the FACM model. Whether the mean-field
   saddle-node survives stochastic fluctuations, whether a local finite-degree
   FACM belongs to directed percolation or another class, and how maintenance
   benefits compare under matched costs remain open. These findings should
   direct Program F toward explicit FACM asymptotics rather than more static
   threshold citation.

## 1. What "our feedback active-connectivity-maintenance model" is

Two internal constructions share the FACM feedback structure; neither is a
static contact process.

### 1.1 Lane-C finite local-event precursor

`experiments/spontaneous_organization/lanes/c_self_maintenance/c_world.py`
(Lane-C, Round 1):
- `n` nodes with binary activity; a **supplied potential pair set `P`**
  (`K4`, `C4`, `P4`, `2K2` in the reported study); one edge-lifetime register
  per pair in `{0,…,L}` (main `L=2`), initially `0`.
- One-site-write events: `grow_{ij}` (exactly one active endpoint, edge
  register `0`) writes lifetime `1`; `conduct_{a→b}` (active source, inactive
  target, edge lifetime `>0`) activates the target; `renew_{ij}` (both
  endpoints active, `0<lifetime<L`) restores lifetime `L`; `decay_node_i`
  writes `0`; `decay_edge_{ij}` decrements lifetime.
- Feedback: active endpoints maintain an existing pathway (`renew`); a live
  pathway enables activation (`conduct`); boundary pathways can be created
  (`grow`) but cannot be renewed until both endpoints are active. Active
  connectivity `E(s)⊆P` is generated and starts empty.
- The all-inactive/all-zero state is absorbing. `notes/spontaneous_organization/round2/A2_general_extinction_classes.md`
  gives a finite-state extinction obstruction and rank certificate
  (`V=Σ nodes + Σ edge lifetimes`, `M=n+mL`, uniform-enabled-event
  `ε≥1/(n+5m)`) yielding a.s. extinction with a crude geometric tail. Lane-C's
  exact finite witnesses show single-node decay repair `8/8` on the 4-ring
  `S_cycle` and failure boundaries (all-node decay unrecoverable). No
  asymptotic threshold, no lattice limit; the potential pair set `P` is
  supplied rather than generated from an open rule family.

### 1.2 F2 stochastic active-connectivity-maintenance model

`experiments/spontaneous_organization/round2/f_infinite_asymptotic/f2_core.py`
and `f2_study.py` (results in `results.json`; Round 2 F2):
- `N` labelled sites, active/inactive. Active links form a **matching** on
  active sites. Micro state `(M,A)` with `endpoints(M)⊆A`; exact lumping by
  `(a,d)` = (unpaired active sites, active links), `a+2d≤N` (verified against
  the labelled micro chain at `N=4,5`).
- Rates (`δ_A,δ_D,ω,β,λ₀` positive unless stated):
  1. baseline contact infection: each inactive site becomes active at rate
     `λ₀ A/N` (total `λ₀ A(N-A)/N`) with `A=a+2d`;
  2. active-pair formation: each unordered pair of unpaired active sites at
     rate `β/N`;
  3. link dissociation: each active link removed at rate `ω`;
  4. unpaired-active death: rate `δ_A`;
  5. paired-active death: each endpoint deactivates at rate `δ_D`, the link
     is removed, and the survivor remains active/unpaired.
  `δ_D<δ_A` is the **assumed maintenance benefit**. `(0,0)` is absorbing for
  all parameter values; it is the only closed class when `ω>0` and `δ_A>0`
  (the main parameters have `ω=1`). The model is an adaptive/coevolutionary
  network in the Gross–Blasius sense (state depends on topology and topology
  on state).
- Mean-field drift (`x=a/N`, `y=d/N`, `A=x+2y`):
  `dx/dt = λ₀A(1-A)-δ_Ax-βx²+2(ω+δ_D)y`,
  `dy/dt = (β/2)x²-(ω+2δ_D)y`.
  Dimensionless `λ=λ₀/δ_A`, `δ=δ_D/δ_A`,
  `κ=(ω+2δ_D)/β`, `u=βx/(ω+2δ_D)`, `A=κu(1+u)`. Symbolic algebra in F2
  gives:
  - empty-state invasion threshold `λ=1`, **independent of** `β,ω,δ_D`;
  - interior equilibria governed by
    `F(u)=λ-1+[λ(1-κ)-δ]u-2κλu²-κλu³`;
  - saddle-node/bistability iff `κ<1-δ` and `λ_SN<λ<1`; tricritical point at
    `(λ=1, κ=1-δ)`; at `λ=1` the active density jump is
    `(1-δ)-√(κ(1-δ))`;
  - main example `δ=0, κ=1/10` (`δ_A=1,δ_D=0,β=10,ω=1`):
    `λ_SN=(-46+31√31)/205≈0.617564`, jump density `1-√10/10≈0.683772`.
  This is **mean-field ODE algebra**, not a theorem about the finite or
  infinite stochastic chain.
- Exact finite-`N` controls (F2 `results.json`):
  - `β=0` is exactly the complete-graph contact process with per-pair rate
    `λ₀/N` and recovery `δ_A` (mean-field threshold `λ=1`).
  - `δ_D=δ_A` is the neutral pairing control: total active count is a closed
    fixed-CP birth–death chain; F2 verified exact equality of all state times
    for `N=6,8,10`.
  - Exact rational expected extinction times exist for `N=6..16` at
    `λ∈{1/2,4/5,1,3/2}`; e.g. at `λ=1,N=6`,
    `E₁=54505/8748≈6.2306` versus fixed CP `1645/972≈1.6924`; at `λ=1/2`,
    `E₁` decreases slightly from `N=6` to `16`, while at `λ=1` and `3/2` it
    increases strongly. The larger-`N` sparse solve is numerical and F2
    flags some diagnostics as not reliable; no asymptotic scaling law is
    claimed here.
- Boundary: if `ω=0` and `δ_D=0` with a pair present, a paired active class
  is closed; finite a.s. extinction then fails because the all-inactive state
  is not the only closed class. The main parameters `ω=1,δ_D=0` exclude this.

### 1.3 How FACM differs from a contact process on a dynamic graph

In F2, infection is a **well-mixed all-pairs baseline**; active links are
matching **protection/maintenance** pairs, not the transmission routes. In
Lane-C, edge registers are both transmission and maintenance pathways, but on
a supplied finite potential pair set with no infinite-volume limit. Hence
static/dynamic contact-process theorems are **reference points and controls**
(F2 `β=0`; finite-state extinction; threshold/scaling questions), not directly
applicable results for FACM.

## 2. Static contact process: exact theorem conditions and scaling

Rate convention: infected sites recover independently at rate `1`; each
infected–healthy edge transmits at per-edge rate `λ` (so an infected site with
`k` infected neighbors infects at rate `kλ`). All sections keep this convention
unless stated.

### 2.1 Infinite lattice `Z^d`

- **Harris (1974), Ann. Probab. 2(6):969–988, Thm (as restated in Valesin
  notes Thm 2.1 and Mountford et al. p. 2).** Let
  `λ_c(Z^d)=sup{λ: P_λ(ξ_t^{{0}}≠∅ for all t)=0}`. Then
  `0<λ_c(Z^d)<∞`; for `λ<λ_c` a finite initial infection dies out a.s.; for
  `λ>λ_c` it survives forever with positive probability. The process is
  attractive and additive (Valesin notes §2.2); for `λ>λ_c` it survives
  strongly (each vertex is infected at arbitrarily large times with positive
  probability; Mountford et al. p. 2) and has a nontrivial stationary limit
  started from full occupancy (Huang–Durrett §1, citing Harris/Liggett). No
  closed-form `λ_c(Z)` is known; numerically `λ_c(Z)≈1.6488`. Mean-field on
  `Z` predicts `λ_c^MF=1/(2d)` (for `d=1`, `1/2`), so fluctuations shift the
  threshold substantially.
- **Bezuidenhout & Grimmett (1990), Ann. Probab. 18(4):1462–1482.** The
  critical contact process (`λ=λ_c`) dies out almost surely; in `d≥2` the
  critical value coincides with the limit of slab thresholds. This closes the
  `λ=λ_c` gap in Harris's dichotomy. The PDF available is a JSTOR scan
  without text layer; abstract read and theorem restated in Valesin notes
  §2.3 and Mountford et al. p. 2.

### 2.2 Finite graphs and growing families

- **Every finite graph absorbs a.s.** Mountford–Mourrat–Valesin–Yao (2016),
  p. 2: for any finite graph and any `λ>0`, the all-healthy state is reached
  a.s. Thus "persistence" in a finite graph is always metastable lifetime, not
  positive survival probability.
- **Boxes of `Z^d` (Mountford et al. introduction, citing Durrett–Liu,
  Durrett–Schonmann, Schonmann, Mountford; Huang–Durrett §1.3).** For boxes
  `B_n` of side `n` (`|B_n|=(2n+1)^d`):
  - `λ<λ_c`: `τ_{B_n}/log n → c(λ)` in probability (subcritical logarithmic
    lifetime);
  - `λ=λ_c`: `τ_{B_n}/n→∞` and `τ_{B_n}/n^4→0` in probability;
  - `λ>λ_c`: `log E[τ_{B_n}]/|B_n| → C(λ)` and
    `τ_{B_n}/E[τ_{B_n}]⇒Exp(1)` (metastability).
- **Bounded-degree trees / graphs with bounded-degree spanning trees
  (Mountford et al., Thms 1.1–1.3, pp. 3–4).** For any `d≥2` and
  `λ>λ_c(Z)`, there is `c>0` such that uniformly over `n`-vertex trees of
  degree `≤d`:
  `log E[τ_T]/n ≥ c` (Thm 1.1); for graphs in `G(n,d)` (having such a
  spanning tree) `τ_{G_n}/E[τ_{G_n}]⇒Exp(1)` (Thm 1.2); and
  `inf_T P[τ_T≥e^{cn}]→1` (Thm 1.3). Attractiveness extends this to graphs
  containing such a spanning tree. The hypothesis `λ>λ_c(Z)` and a
  bounded-degree spanning tree are essential: these are not finite-`n`
  transition statements.
- **Power-law NSW random graphs (Mountford et al. Thm 1.4).** For any `λ>0`
  there is `c>0` with `P[τ_{G_n}≥e^{cn}]→1`; heavy-tailed degree removes a
  positive infinite-volume threshold in this growing-family sense. Proof is
  given for `a>3` and stated true for `a>2`.
- **Random `d`-regular graphs (Lalley–Su 2017; Mourrat–Valesin 2016; as stated
  in Schapira–Valesin §1.1 and Valesin notes Thm 4.1).** For `d≥3`, the
  random `d`-regular graph converges locally to the `d`-regular tree `T_d`
  (here `T_d` means `d`-regular; this differs from Pemantle's `n+1`-neighbor
  notation); `λ<λ_c(T_d)` gives `E[τ]≤C log n`; `λ>λ_c(T_d)` gives
  `E[τ]≥e^{cn}`.
- **Star graph: exact Eyring–Kramers law and threshold caution.**
  - Jo (2025), Thm 2.1: for `S_N` (one hub, `N` leaves), any `ε>0`, and
    `x∈{0,1}×[εN,N]`,
    `E_x τ_{(0,0)} = κ_λ N^{-1/(1+2λ)}((1+λ)^2/(1+2λ))^N(1+o(1))`,
    uniformly in `x`, with
    `κ_λ=((1+λ)/λ)^{2/(1+2λ)} Γ(2(1+λ)/(1+2λ))`; hence
    `(1/N)log E_x τ_{(0,0)}→2log(1+λ)-log(1+2λ)`. This makes the star
    exponential reservoir explicit.
  - Huang & Durrett (2020), §1.1 and eq. (4): for
    `K=λN/(λ+1)` and any `ε>0`,
    `E_{K,1}T_{0,0}≤(log N)e^{(1+ε)λ²N}`; when `λ=α/√N`,
    `E_{K,1}T_{0,0}≤e^{2α²}log N`, which is only `O(log N)` survival, not
    `e^{cN}`. Thus the spectral/nonlinear `λ_c(N)~1/Λ(N)~1/√N` threshold is
    not the threshold for exponential-scale persistence; an `N`-independent
    `λ>0` is needed for `e^{cN}`. They also show `λ_c(N)~1/Λ(N)` is accurate
    for power-law but fails for stretched-exponential degrees (§1.4).
- **Complete graph `K_N`: exact birth–death (standard recurrence; Round 1
  Lane F exact values).** With per-neighbor infection rate `λ` (total birth
  `λ k(N-k)`) and recovery `1`, the active count is a birth–death chain with
  `b_k=λ k(N-k)`, `d_k=k`. Under the natural scaling `λ=c/N`, backward
  differences are `Δ_k=1/k+(c/N)(N-k)Δ_{k+1}`, `Δ_N=1/N`, and
  `E_1=Σ_{k=1}^N Δ_k`. Then `c<1` gives `E_1→-log(1-c)/c`; `c=1` gives
  `E_1=Θ(log N)`; `c>1` gives `(1/N)log E_1→log c-1+1/c` (approached
  slowly; Round 1 F exact values, e.g. `c=2,N=120:0.1810` vs limit
  `0.1931`). In F2's convention the per-neighbor rate is `λ₀/N`, so F2's
  parameter `λ=λ₀/δ_A` plays the role of `c`; the fixed-CP threshold is
  `λ=1`. This is the exact control for F2's `β=0` and neutral
  `δ_D=δ_A` cases.
- **Infinite trees (Pemantle 1992, Ann. Probab. 20(4):2089–2116).** On the
  infinite homogeneous tree where each vertex has `n+1` neighbors (`n>2`),
  Thm 2.1: `0<λ_1<λ_2<∞` (for `n=2` the middle inequality may not be
  strict); Definitions 1.1 distinguish survival (`λ_1`), root recurrence
  (`λ_a`), and strong recurrence (`λ_2`). Thm 2.2 proves `0<λ_1<λ_a` and
  gives bounds, including `1/n≤λ_1<1/(n-1)`, `1/(2√n)≤λ_a`, and
  `limsup √n λ_2≤e`; the abstract summarizes `λ_1≈1/n` and places the
  second transition in `(1/(2√n), e/√n)` for large `n`. Thus there is an
  intermediate weak-survival regime between `λ_1` and `λ_a`; `λ_2` is not a
  simple branching-process mean. For Galton–Watson trees with subexponential
  offspring, Huang–Durrett Thm 3 gives `λ_2=0`.

### 2.3 What this does and does not give for FACM

- **Gives:** the finite-graph fact (no sharp finite-`N` transition); the exact
  fixed-CP control (`β=0` or neutral `δ_D=δ_A`); the threshold-definition
  caution (invasion vs persistence/metastability vs positive-density
  equilibrium); the star/hub warning (a high-degree reservoir can make
  exponential lifetimes with `N`-independent `λ`, while `1/√N` spectral
  scaling gives only logarithmic survival); and the finite-size scaling
  quantities to target.
- **Does not give:** any threshold or exponent for FACM. Mountford et al.
  require a fixed graph (or a fixed bounded-degree spanning-tree family) and
  `λ>λ_c(Z)`; F2's active links are state-dependent and matching-limited, and
  F2's infection baseline is all-to-all. Harris/BG are infinite-lattice
  results. Jo's star formula is for a static star. None applies directly to
  adaptive pairing.

## 3. Stochastic cellular automata and absorbing-state universality

- **Domany–Kinzel (DK) model (Domany & Kinzel 1984; definitions from Lübeck
  2006 §3).** On a `1+1`-dimensional diagonal lattice with `n_t∈{0,1}`, a
  site at `t+1` is occupied with probability `p_2` if both backward neighbors
  are occupied, `p_1` if exactly one is occupied, and `0` if none is occupied;
  synchronous parallel update, `p_0=0` (no spontaneous creation). It contains
  bond directed percolation on the line `p_2=p_1(2-p_1)`, site directed
  percolation on `p_1=p_2`, and Wolfram rule 18 at `p_2=0`.
- **Phase diagram and exact/CDP line (Lübeck 2006 §§3–4; Domany & Kinzel).**
  Mean-field gives critical line `p_{1,c}=1/2`. In `1+1` dimensions the
  transition line is shifted; numerical estimates in Lübeck Table 1 include
  bond DP `(p_{1,c},p_{2,c})≈(0.644700185,0.873762052)` and site DP
  `≈(0.70548515,0.70548515)`. All critical points along the line except its
  termination point `(p_1,p_2)=(1/2,1)` belong to the directed-percolation
  (DP) class. At `p_2=1`, the model has **two symmetric absorbing states**
  (empty and fully occupied) and belongs to the compact directed percolation
  (CDP)/voter class; exact exponents `β=0, β′=1, ν_∥=2, ν_⊥=1`, upper
  critical dimension `d_{c,CDP}=2`, and particle–hole symmetry. This is a
  sharp counterexample to assuming DP from an absorbing state alone.
- **DP universality conditions (Hinrichsen 2000, p. 49).** Janssen and
  Grassberger conjectured DP universality when: (1) a continuous phase
  transition from a fluctuating active phase into a **unique** absorbing
  state; (2) a positive **one-component** order parameter; (3) only
  short-range dynamic rules; (4) no additional symmetries or quenched
  randomness. The conjecture is not proved rigorously and has exceptions; DP
  exponents become mean-field above `d_c=4`. Finite-size scaling replaces
  sharp finite-`N` transitions (Hinrichsen §3.3). Spontaneous particle
  creation (`p_0>0`, `∅→A`) destroys the absorbing state and its transition.
- **Relation to FACM.** F2's mean-field diagram has a first-order/bistable
  region for `κ<1-δ`, which violates condition (1) (continuous transition);
  its pair density `y` is an additional dynamic field, so condition (2) is not
  automatic; and the F2 baseline is well-mixed, not short-range. Therefore no
  DP-class claim is made for FACM. A local finite-degree FACM version
  (Lane-C stochastic rates on path/cycle/grid, not yet constructed) would need
  to verify the four conditions, including whether `(a,d)` or activity alone
  is the order parameter, before DP could be conjectured.

## 4. Dynamic networks: state-independent and adaptive

### 4.1 State-independent dynamic percolation on `Z` (Linker & Remenik 2020)

Model: `Z` edges open at rate `vp` and close at rate `v(1-p)` (stationary
Bernoulli(`p`) environment); infection spreads at rate `λ` times the number of
infected open neighbors, recovers at rate `1`. Let `λ_0(v,p)` be the survival
critical value. Exact results (EJP 25, article 80; arXiv:1905.02641v3):
- Prop. 2.1: `v^{-1}λ_0(v,p)` is non-increasing in `v` (not `λ_0` itself).
- Prop. 2.2: `λ̄≤λ_0≤λ̂`, where `λ̄=λ_c(Z)` and
  `β(λ,v,p)=½(λ+v-√((λ+v)^2-4λvp))`; `λ̂` is explicit.
- Thm 2.3: `lim_{v→∞}λ_0(v,p)=λ̄/p` (fast environment averages to rate `λp`).
- Thm 2.4(a): for every `p∈[0,1)`, `lim_{v→0}λ_0(v,p)=∞`; for small `v` the
  network is **immune** (dies out for every `λ`). (b) For small `v`,
  `E[τ_ext|η_0]≤β_0 log|η_0|+β_1`.
- Thm 2.5: for every `v>0` there is `p_0(v)∈(0,1)` with
  `λ_0(v,p)=∞` for `p<p_0(v)` (small edge density immunises), with a
  log-bound on extinction time. Thm 2.6/Cor. 2.7: there is `p_1∈(0,1)` such
  that for `p>p_1`, `λ_0(v,p)<∞` for all `v>0`, while for `p<p_1` some `v`
  gives immunity.
- Thm 2.8: all results except Thm 2.4 extend to infinite vertex-transitive
  regular finite-degree graphs (replacing `λ̄` by the static graph threshold).
- Lesson: state-independent edge dynamics is **not monotone in its speed**
  and can either hurt (slow/ sparse environment) or approximate a rescaled
  static CP (fast environment). Dynamic connectivity is not automatically
  favorable.

### 4.2 State-independent dynamic `d`-regular graphs (Baptista da Silva, Oliveira & Valesin 2021; Schapira & Valesin 2023)

Model: uniform random `d`-regular graph on `N` vertices (`d≥3`); each edge
switch occurs at rate `v/(Nd)` (any fixed edge updated at approximate rate
`v`); contact process runs on the evolving graph. For each `v>0` there is a
threshold `λ̄(v)∈(0,λ_c(T_d))` (herds-process threshold):
- Schapira & Valesin, Thm 1.2: `λ>λ̄(v)` ⇒ `P[τ(G_t)>e^{cN}]→1`;
  `λ<λ̄(v)` ⇒ `P[τ(G_t)>C log N]→0`. Thm 1.3:
  `v↦λ̄(v)` is **strictly decreasing**.
- Herds process (Def. 2.3): contact process on copies of the `d`-regular tree;
  active tree edges split at rate `v`; subcritical extinction tail is
  exponential (Schapira & Valesin abstract/§1.4). `dSOV21` Thm 1.1 first
  proved exponential survival for some `λ̄(v)<λ_c(T_d)`.
- Lesson: in this model, state-independent edge switching **strictly helps**
  survival and lowers the threshold below the static tree threshold—the
  opposite qualitative direction from Linker–Remenik's immunity region. The
  lesson across §4.1–4.2 is that "dynamic edges" has no universal sign; the
  topology, switching law and scaling matter.

### 4.3 Dynamic scale-free networks (Jacob–Linker–Mörters 2019; abstract-level)

Finite scale-free networks with stationary vertex-neighborhood updates at
rates increasing with vertex strength; the abstract describes four survival
strategies, fast extinction when none succeeds and slow extinction otherwise,
and phase diagrams for the metastable density decay exponent. Relevant
caution (also recorded in Valesin notes §1.1): the "always supercritical"
behavior of static scale-free graphs can be destroyed by fast enough network
dynamics. Full text not read here; treat as an abstract-level lead, not a
theorem used for FACM.

### 4.4 State-dependent adaptive networks

- **Gross, D'Lima & Blasius (2006), adaptive SIS.** Fixed `N,K`, mean degree
  `⟨k⟩=2K/N`; SI transmission probability `p`, recovery `r`; each SI link
  rewires at probability `w` to a random susceptible. Exact mean-field
  threshold formula (Eq. 1): `p*=w/[⟨k⟩(1-e^{-w/r})]` (no rewiring `w=0`
  gives `r/⟨k⟩`; fast rewiring gives `w/⟨k⟩`). Pair-approximation ODEs
  (Eqs. 2–4) and bifurcation analysis: without rewiring a single continuous
  transition; with rewiring, a saddle-node persistence threshold and a
  transcritical invasion threshold, giving **first-order transitions,
  bistability and hysteresis**, with Hopf/limit cycles at high `w`. Rewiring
  has opposing effects: local removal of SI links suppresses infection, but
  the resulting dense susceptible cluster promotes persistence. This is the
  closest qualitative precedent for F2's mean-field first-order diagram
  (`λ_SN<λ<1`), though the mechanism differs (susceptible avoidance plus
  clustering vs direct pairing protection).
- **Fernley, Mörters & Ortgiese (2023/2025), adaptive contact process.**
  Dynamic Erdős–Rényi graph with mean degree `β`; infection rate `λ`,
  recovery `1`; in the **adaptive** model each vertex updates (deletes all
  incident edges and reconnects with probability `β/N`) at rate `κ` only if
  it has an infected neighbor (negative feedback trying to prevent the
  epidemic). Definitions 2.1–2.3 use the historically infected set
  `|I^{(N)}_∞|` for sub/supercriticality. Thm 2.4(a): `λβ<0.21` or
  `(2β-1)λ<κ` ⇒ subcritical (the sequence is tight); Thm 2.4(b): an explicit inequality
  (2.2) ⇒ supercritical, with simpler sufficient condition
  `λβ>1+2κ+λ`. Thm 2.5: non-adaptive model has threshold `λβ≈1` for large
  `κ`; adaptive threshold increases roughly linearly with `κ`; simulations
  give slope `λβ/κ≈0.7005±0.0001` in `1≪β≪κ`. Large `κ` can prevent
  epidemics for arbitrarily large `λ`. The authors stress loss of
  monotonicity and self-duality (extra edge can trigger an update and hinder
  spread) and use a contact-process-on-evolving-forest/Galton–Watson
  approximation rather than static-CP monotonicity. This is the closest
  rigorous adaptive-CP phase-transition result, but its feedback is
  **negative** and its observable is historical infection set size, not
  extinction-time scaling.
- **Activity-driven networks (Perra et al. 2012).** State-independent
  activity rates `a_i`; at each step active nodes create `m` links, all edges
  deleted next step. Mean-field SIS threshold (Eq. 10)
  `λ/μ>1/[m(⟨a⟩+√⟨a²⟩)]` (equivalently Eq. 4 with
  `β=λ⟨k⟩`). No feedback from infection to activity; illustrates that
  time-aggregated static descriptions can badly misstate thresholds. Not a
  FACM analogue except as a state-independent control.

### 4.5 Comparison summary with FACM

- **Sign of feedback.** F2 (`δ_D<δ_A`) and Lane-C (`renew` by active
  endpoints) have *positive* maintenance feedback: activity protects or
  sustains the links that sustain activity. Gross et al. also obtain
  first-order/bistability from adaptive rewiring, showing even negative local
  rewiring can promote persistence topologically. Fernley et al. show negative
  feedback can instead suppress epidemics at any `λ` for large `κ`. There is
  no universal sign law; each adaptive model requires its own analysis.
- **Threshold definitions.** Static CP distinguishes invasion threshold
  (Harris/complete graph), persistence/metastable lifetime, and infinite-volume
  survival. F2's mean field has the same split: invasion `λ=1`, saddle-node
  persistence `λ_SN<1` for `κ<1-δ`. Contact-process finite-size results
  (log vs exp lifetime; star `1/√N` vs fixed-`λ`) show why the observable must
  be named. F2's finite-`N` chain (main parameters) always absorbs; mean-field
  bistability is a prediction for metastability/rounding, not a finite-`N`
  phase.
- **No transfer from dynamic-network theorems.** Linker–Remenik and
  Schapira–Valesin concern state-independent edge environments with
  transmission along edges. Fernley et al. concern state-dependent negative
  rewiring and historical-infection fractions. F2's links are matching
  protection pairs and infection is global; Lane-C is a finite local-event
  world. None of these theorems establishes a FACM threshold, scaling law or
  universality class.
- **Hub/degree caution.** F2's matching constrains each active site to at
  most one maintenance link, so it cannot build high-degree reservoirs; Lane-C
  edge registers are on a declared potential graph. Static-CP star results
  (Jo 2025; Huang–Durrett 2020) show that high-degree hubs can produce
  exponential lifetimes even when spectral scaling would suggest only
  logarithmic survival. A multi-link or degree-heterogeneous FACM could
  behave very differently; low-diameter/well-mixed models must not be
  conflated with spatial lattices or with hub-rich networks.
- **Costs.** F2 assumes a maintenance benefit (`δ_D<δ_A`) without charging a
  separate memory/communication/renewal cost. Lane-C charges events (renew,
  conduct, grow) but has a supplied potential graph and only finite `n=4`
  analyses. Dynamic-network and adaptive-network models similarly take rates
  as primitives. A claim that active maintenance improves persistence under
  matched costs is not established by any of these references; this is a
  Program B/F intersection still open.

## 5. Where FACM could genuinely differ (questions, not claims)

1. **Stochastic fate of the mean-field saddle-node.** F2's `λ_SN<λ<1`
   bistability is mean-field. Does the finite/growing-`N` stochastic chain
   show a genuine first-order transition or crossover, bimodal
   quasi-stationary distributions, or does noise destroy it? Exact finite-`N`
   expected times exist only for small `N`; rigorous asymptotics are open.
2. **Growing-family scaling class.** For fixed `δ_D<δ_A` and `ω+δ_D>0`,
   every finite chain absorbs. Is `E[τ]` logarithmic, polynomial or
   exponential in `N` below/above `λ_SN` and `λ=1`? Does matching protection
   change the complete-graph `λ=c/N` scaling class, and if so how?
3. **Local vs well-mixed.** Construct a stochastic finite-degree version of
   Lane-C on path/cycle/grid and compare with complete/star controls. Check
   Janssen–Grassberger conditions (continuous transition? unique absorbing
   state? one-component order parameter? short range? extra symmetry?) before
   any DP claim; a locally coupled FACM may belong to a different class than
   its mean-field version.
4. **Infinite-volume survival.** Does an infinite-volume local FACM have a
   Harris-like threshold `λ_c∈(0,∞)` for self-generated connectivity, or can
   maintenance/edge formation make survival possible at arbitrarily small
   baseline activation with suitable rates? Linker–Remenik immunity and
   Fernley et al. prevention show the answer is rate/topology-dependent; no
   such theorem exists for FACM.
5. **Threshold and measure sensitivity.** Name invasion, persistence,
   metastable-lifetime and positive-density thresholds; test word/event/site
   vs continuous-time laws. F2's `λ=1` is an invasion threshold independent
   of pair parameters; finite-`N` extinction-time crossings are not phase
   transitions.
6. **Matched-cost maintenance.** Separate the assumed benefit `δ_D<δ_A` from
   the cost of forming/renewing links; compare fixed vs adaptive connectivity
   at matched cost and low-diameter/geometric controls.

## 6. No novelty claim

The contact-process phase transition, critical extinction, finite-graph
exponential metastability, star Eyring–Kramers law, complete-graph exact
birth–death scaling, DK/DP universality, dynamic-percolation immunity, dynamic
regular-graph threshold monotonicity, activity-driven thresholds, and
adaptive-network first-order/bistability phenomena are established
literature. The internal F2 model/mean-field algebra and exact finite-`N`
computations are a model-specific calibration, not new general mathematics.
Feedback between node state and network topology is the established subject of
adaptive/coevolutionary networks (Gross & Blasius 2008). This note claims only
a precise reference map and explicit non-transfer boundaries; no priority,
no FACM phase-transition theorem, and no physical/quantum/gravity lift is
claimed.

## 7. Primary-source ledger and read-status

Labels: **[P]** primary full text/PDF read; **[P-abs]** primary abstract or
metadata read, full text not machine-readable/blocked; **[S]** expository or
secondary source read; **[A]** abstract/secondary only, used qualitatively.
Page/theorem numbers refer to the read version.

1. **[P-abs/S] T. E. Harris (1974).** “Contact interactions on a lattice.”
   *Annals of Probability* 2(6):969–988. DOI
   [10.1214/aop/1176996493](https://doi.org/10.1214/aop/1176996493).
   Project Euclid PDF blocked by Incapsula; theorem statement read from
   Valesin notes Thm 2.1 and Mountford et al. p. 2; abstract confirms
   existence of critical value and extinction/survival dichotomy.
2. **[P-abs/S] C. Bezuidenhout & G. Grimmett (1990).** “The critical contact
   process dies out.” *Annals of Probability* 18(4):1462–1482. DOI
   [10.1214/aop/1176990627](https://doi.org/10.1214/aop/1176990627).
   Abstract read (finite-box slab criterion; critical process dies out;
   `d≥2` critical value equals limit of slab thresholds). The PDF at
   `statslab.cam.ac.uk/~grg1000/papers/aop18-1462.pdf` is a JSTOR scan with no
   machine-readable text; theorem also restated in Mountford et al. p. 2 and
   Valesin notes §2.3.
3. **[P] R. Pemantle (1992).** “The contact process on trees.” *Annals of
   Probability* 20(4):2089–2116. DOI
   [10.1214/aop/1176989541](https://doi.org/10.1214/aop/1176989541);
   [arXiv:math/0404046](https://arxiv.org/abs/math/0404046). Read PDF §§1–2,
   Definitions 1.1, Theorems 2.1–2.2 (`0<λ_1<λ_a` and bounds) and abstract
   (two transitions; `λ_1≈1/n`, second in `(1/(2√n), e/√n)`).
4. **[P] T. Mountford, J.-C. Mourrat, D. Valesin & Q. Yao (2016).**
   “Exponential extinction time of the contact process on finite graphs.”
   *Stochastic Processes and their Applications* 126(7):1974–2013. DOI
   [10.1016/j.spa.2016.01.001](https://doi.org/10.1016/j.spa.2016.01.001);
   [arXiv:1203.2972](https://arxiv.org/abs/1203.2972). Read PDF p. 2
   (finite graphs die out), Theorems 1.1–1.4 pp. 3–4, and introduction
   (box scaling).
5. **[P] X. Huang & R. Durrett (2020).** “The contact process on random graphs
   and Galton–Watson trees.” *ALEA* 17:159–182;
   [arXiv:1810.06040v3](https://arxiv.org/abs/1810.06040). Read PDF §§1.1–1.4:
   star upper bounds, `λ=α/√n` gives `O(log n)` survival, `λ>0` independent of
   `N` needed for `e^{cN}`, random-graph/configuration-model thresholds and
   cautions, finite-interval `τ/log n` and `log τ/n` scaling.
6. **[P] Y. Jo (2025).** “The Eyring–Kramers law for the extinction time of
   the contact process on stars.” *Electronic Journal of Probability* 30:1–36.
   DOI [10.1214/25-EJP1393](https://doi.org/10.1214/25-EJP1393);
   [arXiv:2405.09501v3](https://arxiv.org/abs/2405.09501). Read PDF
   Introduction and Theorem 2.1 eqs. (2.1)–(2.2): exact prefactor and
   exponent `2log(1+λ)-log(1+2λ)`.
7. **[P] A. Linker & D. Remenik (2020).** “The contact process with dynamic
   edges on `Z`.” *Electronic Journal of Probability* 25, article 80. DOI
   [10.1214/20-EJP480](https://doi.org/10.1214/20-EJP480);
   [arXiv:1905.02641v3](https://arxiv.org/abs/1905.02641). Read PDF §§2.1–2.3:
   model, Propositions 2.1–2.2, Theorems 2.3–2.8, Corollary 2.7.
8. **[P-abs/S] G. Leite Baptista da Silva, R. I. Oliveira & D. Valesin
   (2021).** “The contact process over a dynamical `d`-regular graph.”
   [arXiv:2111.11757](https://arxiv.org/abs/2111.11757). Abstract read and
   Theorem 1.1 quoted in Schapira–Valesin (2023); full PDF not independently
   read here. Establishes `\bar λ(v)<λ_c(T_d)` and exponential survival above
   `\bar λ(v)`.
9. **[P] B. Schapira & D. Valesin (2023).** “The contact process on dynamic
   regular graphs: monotonicity and subcritical phase.”
   [arXiv:2309.17040](https://arxiv.org/abs/2309.17040). Read PDF abstract,
   §§1.1–1.4, Theorems 1.1–1.3, herds process Definition 2.3 and §2.2:
   log vs exponential extinction dichotomy; `v↦\bar λ(v)` strictly decreasing.
10. **[S] D. Valesin (2024).** “The contact process on dynamic graphs.”
    Mini-course notes, Frankfurt Summer School.
    <https://www.math.cit.tum.de/fileadmin/w00ccg/math/_my_direct_uploads/Lecture_notes_Valesin.pdf>.
    Read all 40 pp. as an expository synthesis of static/dynamic CP results
    (Thm 2.1 Harris, §2.3 critical, Thm 2.4 box scaling, Thms 3.1–3.6
    dynamic percolation, Thms 4.1–4.4 dynamic regular graphs/herds). Where it
    is the only source, it is labelled secondary.
11. **[P] T. Gross, C. J. Dommar D'Lima & B. Blasius (2006).** “Epidemic
    dynamics on an adaptive network.” *Physical Review Letters* 96:208701.
    DOI [10.1103/PhysRevLett.96.208701](https://doi.org/10.1103/PhysRevLett.96.208701);
    [arXiv:q-bio/0512037v2](https://arxiv.org/abs/q-bio/0512037). Read PDF:
    Eq. (1) threshold `p*=w/[⟨k⟩(1-e^{-w/r})]`, Eqs. (2)–(4) pair ODEs,
    bifurcation results (first-order transitions, bistability, hysteresis,
    oscillations).
12. **[P partial] T. Gross & B. Blasius (2008).** “Adaptive coevolutionary
    networks: a review.” *Journal of the Royal Society Interface*
    5(20):259–271. DOI
    [10.1098/rsif.2007.1229](https://doi.org/10.1098/rsif.2007.1229);
    [arXiv:0709.1858](https://arxiv.org/abs/0709.1858). Read PDF abstract and
    §§I–IV: adaptive network definition as state–topology feedback loop;
    robust topological self-organization and complex dynamics; not used for a
    specific threshold.
13. **[P] N. Perra, B. Gonçalves, R. Pastor-Satorras & A. Vespignani
    (2012).** “Activity driven modeling of time varying networks.”
    *Scientific Reports* 2:469. DOI
    [10.1038/srep00469](https://doi.org/10.1038/srep00469);
    [arXiv:1203.5351v4](https://arxiv.org/abs/1203.5351). Read PDF
    activity-driven definitions and §I.C, Eqs. (3)–(10): mean-field SIS
    threshold `λ/μ>1/[m(⟨a⟩+√⟨a²⟩)]` and time-aggregation biases.
14. **[P] J. Fernley, P. Mörters & M. Ortgiese (2023/2025).** “The contact
    process on a graph adapting to the infection.”
    [arXiv:2312.06251](https://arxiv.org/abs/2312.06251); published in
    *Stochastic Processes and their Applications* 183:104596 (2025), DOI
    [10.1016/j.spa.2025.104596](https://doi.org/10.1016/j.spa.2025.104596).
    Read PDF §§1–4, Defs. 2.1–2.3, Theorems 2.4–2.5: adaptive negative
    rewiring; subcritical condition `λβ<0.21` or `(2β-1)λ<κ`; explicit
    supercritical bound; non-adaptive threshold `λβ≈1` for large `κ`;
    simulations slope `0.7005±0.0001`; loss of monotonicity/self-duality.
15. **[P-abs] E. Domany & W. Kinzel (1984).** “Equivalence of cellular
    automata to Ising models and directed percolation.” *Physical Review
    Letters* 53(4):311–314. DOI
    [10.1103/PhysRevLett.53.311](https://doi.org/10.1103/PhysRevLett.53.311).
    Abstract/metadata read (APS PDF 401); exact automaton rules and special
    lines read from Lübeck (2006), including `p_2=p_1(2-p_1)`; exact CDP
    exponents are read from Lübeck (2006).
16. **[P] S. Lübeck (2006).** “Crossover scaling in the Domany–Kinzel cellular
    automaton.” *Journal of Statistical Mechanics: Theory and Experiment*
    2006(09):P09009. DOI
    [10.1088/1742-5468/2006/09/P09009](https://doi.org/10.1088/1742-5468/2006/09/P09009);
    [arXiv:cond-mat/0608369](https://arxiv.org/abs/cond-mat/0608369). Read PDF
    §§2–4, DK definition (p. 4), bond/site lines, Table 1, `p_2=1` CDP
    exponents and `d_{c,CDP}=2`.
17. **[P partial] H. Hinrichsen (2000).** “Non-equilibrium critical phenomena
    and phase transitions into absorbing states.” *Advances in Physics*
    49(7):815–958. DOI
    [10.1080/00018730050198152](https://doi.org/10.1080/00018730050198152);
    [arXiv:cond-mat/0001070v2](https://arxiv.org/abs/cond-mat/0001070).
    Read PDF abstract, contents, introduction, §2–3 (first 100 pp.); exact DP
    conjecture four conditions read at printed p. 49 (PDF p. 50); `d_c=4` at
    multiple locations (§3.3–3.5).
18. **[A] E. Jacob, A. Linker & P. Mörters (2019).** “Metastability of the
    contact process on fast evolving scale-free networks.” *Annals of Applied
    Probability* 29(5):2654–2699;
    [arXiv:1807.09863](https://arxiv.org/abs/1807.09863). Abstract read;
    used qualitatively only (slow vs fast extinction; four survival
    strategies; dynamics can destroy always-supercritical behavior).
19. **Internal (not external literature).**
    - Round-2 F2 model/study/results:
      `experiments/spontaneous_organization/round2/f_infinite_asymptotic/f2_core.py`,
      `f2_study.py`, `results.json`.
    - Round-2 A2 finite extinction:
      `notes/spontaneous_organization/round2/A2_general_extinction_classes.md`
      and `experiments/spontaneous_organization/round2/a_persistence_and_extinction/general_extinction.py`.
    - Round-1 Lane-C world:
      `experiments/spontaneous_organization/lanes/c_self_maintenance/c_world.py`
      and `notes/spontaneous_organization/programs/C_self_maintenance_team1.md`.
    - Round-1 Lane-F complete-graph/contact-process exact computations:
      `experiments/spontaneous_organization/lanes/f_statistical/README.md`
      and `results.json`; `notes/spontaneous_organization/programs/F_statistical_team1.md`.

## 8. Report (≤250 words)

This reference review extracted primary-source conditions for survival and
extinction in contact processes, stochastic cellular automata and dynamic
networks, and compared them with our feedback
active-connectivity-maintenance (FACM) model. Static contact processes give
a.s. extinction on every finite graph, a genuine infinite-volume threshold
(Harris; critical extinction by Bezuidenhout–Grimmett), logarithmic versus
exponential finite-size lifetimes (Mountford et al.; Huang–Durrett), an exact
star Eyring–Kramers exponent (Jo), and two tree thresholds (Pemantle).
Domany–Kinzel theory supplies the DP conditions (continuous transition,
unique absorbing state, one-component order parameter, short range, no extra
symmetry/quenched disorder; Hinrichsen) and the exact two-absorbing-state
`p_2=1` compact-DP exception. State-independent dynamic edges can immunise
(Linker–Remenik) or strictly lower a threshold (Schapira–Valesin); adaptive
networks show first-order/bistable transitions (Gross et al.) and
negative-feedback prevention with loss of monotonicity/self-duality (Fernley
et al.). Our F2 model's mean-field invasion threshold `λ=1` is the static
complete-graph threshold; its maintenance pairing adds a saddle-node
`λ_SN<1` for `κ<1-δ` and a tricritical point, resembling adaptive-network
first-order behaviour, but it is mean-field algebra, not a stochastic
phase-transition theorem. F2's links protect matched sites rather than
transmit infection, so dynamic-network and contact-process thresholds do not
transfer. All finite FACM chains with positive decay/dissociation absorb almost
surely (A2 obstruction); asymptotic lifetime classes, rigorous thresholds, local
finite-degree versions and DP classification remain open. No novelty is
claimed for the literature results or for feedback/bistability; the
contribution is the reference map and explicit non-transfer boundaries.
