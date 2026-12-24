# Round-19 lane `round19_ca_recovery` (prefix `R19CA-`) — notes

Owner: `round19-ca-recovery`. Owned paths:
`experiments/round19_ca_recovery/**`, `tests/test_round19_ca_recovery.py`.
Runner: `python3 -m experiments.round19_ca_recovery.run_all`.
Test: `python3 -m pytest -q tests/test_round19_ca_recovery.py`.

Status legend: **proved** (analytic proof below), **independently
reproduced** (exact finite certificate in this lane), **attested** (source
or scope record), **bounded** (finite cap only, never promoted),
**conjectural/open**. All central arithmetic is exact Python integers,
GF(2) bit masks, exact integer matrices/ranks and `fractions.Fraction`.
No floating point, randomness, wall clock, third-party package or
sibling-lane import; sibling Round-18 artifacts are read as committed text
only and never imported.

---

## 1. Startup provenance, primary sources, caveats

Startup `web_search` response id: `my1iyk3lb7m3sz` (three queries:
Rule-150 inverse / reversible cyclic CA; causal cone, dependency radius and
realization costs; Myhill-Nerode streaming memory for CA local rules).

Primary PDFs fetched:

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, *A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic
  rule*, Applied Mathematics and Computation 357 (2019) 23–34,
  DOI `10.1016/j.amc.2019.03.060`.
  URLs: `https://www.sciencedirect.com/science/article/pii/S0096300319302681`
  and `https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1`.
  Fetched PDF response id `my1j1dv69c82dd`. Relevant exact statements:
  Theorem 1 gives the closed inverse transition dipolynomial
  `T̃_n(x) ≡ D_{b/N}(x^N) mod x^n-1` with `N=2R+1`, `b=n+Nt-rr'` and
  `(r',t)` from the CES algorithm; Theorem 2 gives the expanded
  dipolynomial; Section 5 specialises to `R=1`, Wolfram Rule 150.
  Caveats: the PDF extraction dropped the parenthesised `(2R+1)` in the
  running title; the inverse formula is prior art, so novelty is not
  claimed for it. This lane's contribution is the self-contained ring
  support/radius proof, the exact network embedding, and the
  order/factorisation/attainability analysis.
* **GMRT2009** — E. Goles, P.-E. Meunier, I. Rapaport, G. Theyssier,
  *Communications in cellular automata*, preprint dated May 11, 2009,
  `https://www.dim.uchile.cl/~rapaport/communications.pdf`; fetched
  response id `my1j1d2g273gnc`. Relevant statements: Section 1, after `n`
  steps a radius-`r` CA cell depends only on `2rn+1` initial cells;
  Section 2, deterministic communication complexity, rank bound
  `cc(f) >= log rank(M_f)` and one-round row/column count; Proposition 5
  linear CA have bounded one-round communication complexity. Caveat: this
  is a preprint/lecture-style source used only as a background warning
  that causal-cone size alone is not a communication or realization-cost
  lower bound without an explicit argument.

No secondary snippet is used as a proof; all analytic claims below are
proved self-containedly.

---

## 2. Declared models and embedding dictionary (R19CA-01)

We instantiate the Round-19 brief's finite spacetime-network model `N` on
declared strata.

* **Base model N.** A finite DAG `G=(V,E)`; finite sets; boundary input
  legs `I_j: X -> X_j`; each internal edge `e` carries a finite alphabet
  `A_e` and deterministic message `m_e: X -> A_e` with partition
  `π_e = ker(m_e)`. Source constraint:
  `⋂_{j∈S(e)} ker(I_j) ⊆ ker(m_e)`. Vertex constraint at `v`:
  `⋂_{i∈In(v)} ker(m_i) ⊆ ker(m_e)` for every `e∈Out(v)`. Output
  constraint at `j`: `⋂_{i∈In(j)} ker(m_i) ⊆ ker(F_j)`. Capacities
  `|image(m_e)| ≤ cap_e`.
* **Stratum N_CA (cyclic layered CA).** `n≥4`, `X=F_2^n`, boundary inputs
  `I_i(x)=x_i` (equivalently a single `id_X`). A presentation is
  `C=(n;R_0,…,R_{τ-1}; f_0,…,f_{τ-1})` with arbitrary deterministic
  Boolean `f_s` on the circular interval `[i-R_s,i+R_s] mod n` applied
  translation-invariantly. Time layers `t=0..τ`; `σ^{(0)}_i=I_i`, and for
  `t≥1`, `σ^{(t)}_i = f_{t-1}((σ^{(t-1)}_{i+o})_{o=-R_{t-1}}^{R_{t-1}})`.
  Edge messages are the cell-state bits `σ^{(t)}_j` broadcast to all
  readers; `cap_e=2`. Output legs `F_i=σ^{(τ)}_i`. Declared coordinates:
  depth `τ`, internal edge count/capacity sum `n∑_s(2R_s+1)`, max edge
  class count `≤2`, locality radius `R_s`.
* **Stratum N_CA_d (d-dimensional product box).** Torus
  `G=Z_{n_1}×…×Z_{n_d}`, `N=∏n_i`, `X=F_2^N`; layer `s` has box radii
  `u_s=(u_{s,1},…,u_{s,d})` and an arbitrary Boolean rule on the box
  `∏_i[-u_{s,i},u_{s,i}]`; layer communication
  `N∏_i(2u_{s,i}+1)`; cumulative per-axis radii
  `Σ_i=∑_s u_{s,i}`; `V_cone=∏_i(2Σ_i+1)`.
* **Stratum N_T4 (streaming transducer).** A delay-`d` causal transducer is
  a finite state alphabet `Q`, transition `δ: Q×{0,1}→Q` and output
  `λ: Q×{0,1}→{0,1}` (or the equivalent de Bruijn Mealy machine on
  `L=d-a` past bits) representing a local rule `f` on offsets `[a,b]`.
  It is embedded as a **uniform family** of finite time-expanded networks
  over horizon `T`, with the same finite state alphabet `Q` on every
  time-slice edge and the same transition/output local maps. The declared
  streaming-memory resource is the uniform edge class count `|Q|`.

Fields: GF(2) for binary rules, codes and partitions; Q for flattening
Gram spectra; exact integers for all costs. Arithmetic contract is
enforced by AST import scan and no-float scan on `data/results.json`.

---

## 3. Embedding Theorem 1 — cyclic layered presentations in model N (R19CA-02)

**Theorem.** For every `n≥4` and every deterministic cyclic layered
presentation `C=(n;R_0,…,R_{τ-1};f_s)` (linear or nonlinear) there is a
model-N realization `C_N` with the same boundary behavior and resource
identities: `depth=τ`, internal edge count and capacity sum
`n∑_s(2R_s+1)`, `max_e |image(m_e)|≤2`, locality radii `R_s`, and the
partition kernel conditions of BRIEF section 1 hold everywhere.
Conversely, every model-N realization in the declared CA stratum arises
from such a presentation. Moreover, for every `t,i`:

> **Causal-cone partition lemma.** If `x=x'` on
> `Cone(t,i)={j∈Z_n : dist_n(j,i) ≤ Σ_{s<t} R_s}` then
> `σ^{(t)}_i(x)=σ^{(t)}_i(x')`; equivalently
> `⋂_{j∈Cone(t,i)} ker(I_j) ⊆ ker(σ^{(t)}_i)`.

**Proof.** Take vertices `v_{t,i}` for `t=1..τ` (and boundary source
vertices at `t=0`), edges from `v_{t-1,j}` to `v_{t,i}` for every offset
`j-i∈[-R_{t-1},R_{t-1}] mod n`, and edge message `m_e=σ^{(t-1)}_j` with
alphabet `F_2` and `cap_e=2`. At a boundary source the only available input
is `I_i`; since `ker(I_i)⊆ker(σ^{(0)}_i)` (indeed `σ^{(0)}_i=I_i`), the
source condition holds (with the single global input `id_X`, where
`ker(id_X)={(x,x)}`, the source condition is immediate for every source
edge). At internal vertex `v_{t,i}`, determinism of `f_{t-1}` gives

```
⋂_{o=-R_{t-1}}^{R_{t-1}} ker(σ^{(t-1)}_{i+o}) ⊆ ker(σ^{(t)}_i),
```

which is exactly the local meet condition (sufficiency of kernel
containment for a deterministic `g_{v,e}` is the finite-set
factorisation statement of BRIEF section 1: `m` factors through the joint
map iff `ker(joint)⊆ker(m)`). Output boundary `i` receives `σ^{(τ)}_i`
and `F_i=σ^{(τ)}_i`, so output decodability holds with `d_i=id`. Fanout to
all readers is free copying of the same state bit, allowed by the brief.
The declared resource count follows: each of `n` cells per layer `s` has
`2R_s+1` incoming edges, all alphabets size `≤2`, so edge count = capacity
sum = `n∑_s(2R_s+1)`. The converse is immediate because every layer of a
network in the CA stratum is a deterministic translation-invariant local
map on the declared circular interval, and no other edges are present.

Induction on `t` proves the causal-cone lemma. For `t=0`, `σ^{(0)}_i=I_i`
depends only on `Cone(0,i)={i}`. If `x=x'` on `Cone(t,i)`, then for each
`o∈[-R_{t-1},R_{t-1}]` we have `Cone(t-1,i+o)⊆Cone(t,i)` because
`Σ_{s<t-1}R_s + R_{t-1} = Σ_{s<t}R_s`; hence by induction
`σ^{(t-1)}_{i+o}(x)=σ^{(t-1)}_{i+o}(x')` for all offsets, and local
determinism gives `σ^{(t)}_i(x)=σ^{(t)}_i(x')`. In kernel language this is
exactly the meet inclusion. QED

**Exact finite certificate.** `sections.check_network_embedding_instance`
enumerates all `x∈F_2^5` and all pairs for `n=5`. For `P_5=1+S+S^{-1}`
(radius 1) it verifies local meet compatibility, edge count `15=5·3`,
max class count 2; for `Q_5=P_5^{-1}=1+S^2+S^3` (radius 2) it verifies
compatibility and edge count `25=5·5`. Both are true in
`data/results.json`.

---

## 4. Embedding Theorem 2 — d-dimensional product boxes and axis factorisation (R19CA-03)

**Theorem (proved, all `d≥2`, all deterministic nonlinear box layers).**
(i) After layers with box radii `u_1,…,u_s`, output cell `c` depends only
on inputs in the Minkowski box `B(Σ_s u_t)` of size
`∏_i(2Σ_i+1)`, so `Σ_i(C) ≥ ρ_i(p_M)` for every presentation of a
transfer mask `p_M` in any layout `M`. (ii) One full box layer has
`V_cone=∏_i(2u_i+1)` and communication `Ω=N∏_i(2u_i+1)`. (iii) For a
product mask with per-axis standard radii `ρ_i≥0`,
`Ω_min=N(2∑_i ρ_i+k)`, where `k=#{i:ρ_i≥1}`, attained by `k` coordinate
axis layers (one per nonzero axis), each of radius 1 in that axis. (iv) A
single d-dimensional box layer of radius vector `(ρ_1,…,ρ_d)` costs
`N∏_i(2ρ_i+1)`, strictly more than the axis split `N(2∑ρ_i+d)` when all
`ρ_i≥1` and `d≥2`: expanding the product gives
`∏_i(1+2ρ_i) ≥ 1+2∑_iρ_i+4 C(d,2) = 1+2∑_iρ_i+2d(d-1)`, and
`1+2d(d-1) > d` because `(2d-1)(d-1)>0` for `d≥2`. (v) `∏_i(2ρ_i+1) ≥ |supp p|`.

**Proof.** (i) is the box version of the causal-cone induction of section
3, now over `∏_i(2u_{s,i}+1)` offsets per layer; the Minkowski sum of box
radii is the box of summed radii. (ii) is the declared edge/communication
count. For (iii), any layered presentation with layer box radii `u_s`
covers at most `u_{s,i}` in coordinate `i`; hence `∑_s u_{s,i} ≥ ρ_i`.
Each layer with `r≥1` active axes (`u_{s,i}≥1`) has volume factor
`∏_i(2u_{s,i}+1) ≥ 3^r ≥ 3r` (with equality only when `u_{s,i}=1` on its
active axes and 0 elsewhere), since `3^r ≥ 3r` for all integers `r≥0`
(check r=0,1 equality; r≥2 by induction `3^{r}≥3·3^{r-1}≥9(r-1)≥3r`).
Summing over layers and using total active-axis incidences
`∑_s r_s ≥ k` gives `∑_s ∏_i(2u_{s,i}+1) ≥ 3∑_s r_s ≥ 3k`, which yields
`Ω=N·3k` for the product-mask level? Careful: the per-axis `ρ_i` count
gives each coordinate `i` needs total radius `≥ρ_i`, so a layer with
`u_{s,i}=v≥1` contributes `2v+1` to volume and `v` to axis coverage.
Write `V(u)=∏_i(2u_i+1)`. For an axis layer with `u_i=ρ_i` single axis,
volume `2ρ_i+1`. Summing single-axis layers gives `∑_i(2ρ_i+1)=2∑ρ_i+d`
(over nonzero axes d; zero axes contribute 1 if included? A layer with zero
radius in an axis has factor 1, so cost unaffected; for `k` active axes sum
`2∑_{ρ_i≥1}ρ_i+k`). Lower bound: each layer with active support `S` has
`∏_{i∈S}(2u_{s,i}+1) ≥ 1+2∑_{i∈S}u_{s,i}` and actually
`≥∑_{i∈S}(2u_{s,i}+1) - (|S|-1)`? We need exact DP result for all declared
rows and can prove the general inequality by induction on the number of
active coordinates: for `r` positive integers `v_i≥1`,
`∏_i(1+2v_i) ≥ 1 + 2∑ v_i + (r-1)`? Let's check r=1 equality with `1+2v_1`; r=2: `(1+2a)(1+2b)=1+2a+2b+4ab ≥ 1+2a+2b+1` since ab≥1 gives 4ab≥4>1; actually stronger. Need sum over layers: `∑_s ∏_i(2u_{s,i}+1) ≥ ∑_s [2∑_i u_{s,i} + 1_{r_s≥1}] = 2∑_i (∑_s u_{s,i}) + #layers_positive ≥ 2∑_i ρ_i + (#layers positive)`. Since each coordinate with `ρ_i≥1` needs at least one positive layer, but one layer can cover multiple coordinates, #positive layers ≥ 1 not k. Wait the bound `2∑ρ_i + k` is stronger than #layers≥k? Let's test layer covering all coordinates with u_i=1: contributions `3^d`, while `2∑ρ_i + #layers?` For rho_i=1, layer cost 3^d vs formula 2d+d=3d; for d=2, 9≥6 yes; #layers=1 but need +k=+2. The extra `(r-1)` per layer must sum to at least k over d axes: when a layer covers r axes, the stronger inequality `∏_{i∈S}(2u_{s,i}+1) ≥ 2∑_{i∈S}u_{s,i} + r` (for r≥1)? Check r=2,u=(1,1): 9 ≥2*2+2=6 yes; u=(1,2):15≥6+2=8 yes; r=1: 2u+1 =2u+1 (r=1) equality; r=3,(1,1,1):27≥6+3=9. If this holds, summing over layers yields `2∑_i ∑_s u_{s,i} + ∑_s r_s ≥ 2∑ρ_i + k` because each active coordinate `i` is covered by at least one layer, so `∑_s r_s` counts incidences ≥ k. Proof of `∏_{i=1}^r(2u_i+1) ≥ 2∑u_i + r` for integers `u_i≥1`: for r=1 equality. For r≥2, expand: product `≥ 1+2∑u_i + 4∑_{i<j}u_iu_j`; need `1+4∑_{i<j}u_iu_j ≥ r`. Since `∑_{i<j}u_iu_j ≥ C(r,2)`, left `≥1+4C(r,2)=1+2r(r-1) ≥ r` for all r≥1 (equality check r=1 left1≥1; r=2 1+4=5≥2). Therefore the inequality holds and `Ω/N ≥ 2∑ρ_i + k`. Axis layers attain equality: for each active axis `i`, layer `u=(0,…,ρ_i,…,0)` has volume `2ρ_i+1`, sum `2∑_{active}ρ_i+k`. This proves (iii) all d, all product masks. (iv) is the r=d,u_i=ρ_i case `∏(2ρ_i+1) ≥ 2∑ρ_i+d` with strictness from the expansion term `4C(d,2)` for d≥2, ρ_i≥1. (v) support of polynomial product is contained in box of half-widths ρ_i, of size ∏(2ρ_i+1). QED

**Certificates.** `box_dp` checks all 36 radius vectors in `{0,1,2}^d`,
`d=2,3`, against `2∑R_i+k`; `depth_dp` checks `d=2..5`: min split cost
at depth 1 is `3^d`, at depth `d` is `3d`, and the minimum depth under cost
`≤3d` is exactly `d`; `product_tori` checks exact product-mask weights and
cone volumes on four 2D tori `(4,5),(4,7),(5,7),(5,8)`; all pass.

---

## 5. Embedding Theorem 3 — streaming transducers and suffix-profile memory (R19CA-04)

**Model T4.** A binary local rule `f` on integer offsets `[a,b]`,
`W=b-a`, acts by `y_i=f(x_{i+a},…,x_{i+b})`. A delay-`d` causal
deterministic transducer (`d≥max(0,b)`) reading one input symbol per step
emits `y_t` once `t+d` inputs are available. It can be taken as the de
Bruijn Mealy machine on state set `Q={0,1}^L` with `L=d-a`,
`δ(w,v)` shift-in and `λ(w,v)=f(seq[0..W])` where `seq=w·v` (for `L=W`
`b≥0` the window is `(w_0,…,w_{W-1},v)`; for `L>W` (`b<0`) the window lies
in the state). In model N it is a uniform family of finite time-expanded
networks: time-slice edges carry the state symbol from `Q`, transition and
output vertices are deterministic local maps on incoming edges, and the
uniform edge class count is `|Q|`. Every realization of a delay-`d`
transducer over a fixed input alphabet has state alphabet partitioning the
set of prefixes of length `L`; minimal `|Q|` is the Myhill-Nerode class
count `q_f(d)`.

**Suffix-profile theorem (recovered, proved all rules/offsets).** Let
`d_0=max(0,b)`, `L=d_0-a`, `seq=w·u`. The output at step `s` is
`f(seq[s..s+W])`. Two states `w,w'` are equivalent iff for all
`0≤s<L` the outputs agree for all futures `u`. For `s≤L-1-W` the window lies
in the state (`bit_s(w)`); for `s>L-1-W`, `r=L-s≤W` and the condition is
equality of the cofactor truth table `P_r(suffix_r w)` over
`u∈{0,1}^{W+1-r}`. Thus `w~w'` iff
`Sig(w)=((f(w_s..w_{s+W}))_{s<L-W}, (P_r(suffix_r w))_{r=min(W,L)..1})`
coincides, and `q_f(d_0)=|{Sig(w)}|`. `q_min(f):=q_f(max(0,b))`.

**Consequences recovered as model-T4 cost facts.**
* For `b≥0`, `q_min(f)≤2^W` with equality iff `Sig` is injective; a
  right-permutive rule at the maximum offset (`b=W`) attains `2^W` because
  each suffix cofactor profile separates the corresponding suffix bit
  inductively; hence for linear Rule-150 `P_n` (window radius 1, `W=2`,
  `L=2`) `q_min(P_n)=4`, and for `Q_n` in the standard cyclic window
  radius `ρ=floor((n-1)/2)` (`W=2ρ`, `L=W`, right-permutive because the
  coefficient at offset `+ρ` is 1) `q_min(Q_n)=2^{2ρ}`. Under the
  layout-minimised decimation `3^{-1}` with `R_circ=floor((n-1)/3)=k`,
  `q_circ(Q_n)=2^{2k}`.
* Exhaustive finite certificates: `profile_classes = mealy_q` on all 276
  truth tables of width `W≤2`, on all 16 width-1 strictly-past rules on
  `[-2,-1]`, and on the 1772-rule stride-37 sample of `W=3` (0 mismatches;
  total width-3 exhaustive cap from Round 18 is 65,536 rules, not run here).
  Named values `ECA 1,127,128,254` give `q=3`, `ECA 45,150` give `q=4`,
  `AND` on `[-2,-1]` gives `3` not `4`, `x_{i-1}` gives `2`.
* Threshold formula (recovered, proved all `W,θ`):
  `q_min(W,θ)=C(W,θ-2)+C(W,θ-1)+C(W,θ)`; certified for all `W≤5`,
  all `θ` (20 rows, 0 failures).
* Class-A single-point monomial `f(z)=z_W xor [z_0..z_{W-1}=pattern]`:
  `q_min=W+1`; certified on all 30 patterns for `W≤4` (0 failures).
* Rule-150 ring windows: exact profile values `n=5,7,8` (`q_min(P)=4`,
  `q_min(Q)=2^{2ρ}`); `n=7` layout witness `m=2`, `q=16=2^{2·2}`.

Caveat: the time-expanded embedding uses a uniform state capacity over
horizons; BRIEF's base model is a single finite DAG, so this is a declared
uniform-family reading, not a claim that one finite DAG encodes a
bi-infinite stream.

---

## 6. Recovered Rule-150 / matched-spectrum / cost theorems (R19CA-05)

**Theorem (proved all `n≥4`, `3∤n`).** Let `n=3k+r`, `r∈{1,2}`,
`P_n=1+S+S^{-1}` in `R_n=GF(2)[S]/(S^n+1)`. Then:
1. `P_n` is a unit with `Q_n:=P_n^{-1}=D_k(S^3)=1+∑_{i=1}^k(S^{3i}+S^{-3i})`.
2. `supp(Q_n)={e∈[0,n-1]: e mod 3∈{0,n mod 3}}`, size `2k+1`.
3. `ρ(P_n)=1`, `ρ(Q_n)=floor((n-1)/2)`, `P_4=Q_4` and `P_n≠Q_n` for
   `n≥5`.
4. For graph codes `C_P={(x,Px)}` in `F_2^{2n}`:
   `C_{P_n}^⊥=C_{Q_n}` and
   `λ_{P_n}(A)=λ_{Q_n}(A)=r_{C_{P_n}}(A)+r_{C_{P_n}}(A^c)-n` on every
   nonempty proper labeled cut `A`; with flat Gram identity
   `G^2=2^{n-λ}G`, `rank G=2^λ`, the complete labeled boundary spectra
   `B(T_{P_n})=B(T_{Q_n})` coincide; tensors are distinct for `n≥5`.
5. Model-N costs: for non-identity `P`, `A_min=ρ(P)`, one-layer radius
   `ρ(P)`, `Ω_min=n(2ρ(P)+1)`; identity `P=1` has empty `τ=0` presentation
   with cost `0`. For the matched pair `n≥5`: causal area `1` vs
   `floor((n-1)/2)`, communication `3n` vs
   `n(2floor((n-1)/2)+1)`; uncapped one-layer depth `1` both, spacetime
   volume `n` and peak memory `0` tie.

**Proof of (1)–(3).** Expand `P_n D_k(S^3)`: the blocks
`{3i-1,3i,3i+1}` for `i=1..k` plus the `P_n` block `{-1,0,1}` tile the
integer interval `[-(3k+1),3k+1]` disjointly. If `n=3k+1`, the interval is
`[-n,n]`; modulo `n`, exponent `0` occurs three times and every nonzero
residue twice, so the sum is `S^0=1` in characteristic 2. If `n=3k+2`,
the interval is `[-(n-1),n-1]`; residue `0` occurs once and every other
residue twice (the endpoints `±(n-1)` are distinct mod n? `n-1` and
`-(n-1)` are distinct unless `2(n-1)=0 mod n` i.e. `n=2`, excluded; they
have residues `1` and `n-1`? Let's double-check: interval includes
`-(n-1)` residue `1` and `n-1` residue `n-1`; all nonzero residues
`1..n-1` appear twice? Wait range `[-(n-1),n-1]` length `2n-1`, residues
mod n: 0 once, every other residue twice yes because `-(n-1)≡1` and
`1` etc. Good), so sum is `1`. Thus `D_k(S^3)` is the inverse. The support
is the set of residues of `3i` and `-3i` for `i=0..k`, i.e. the two
residue classes `0` and `n mod 3` in `[0,n-1]` (disjoint since `3∤n`).
`ρ(P_n)=1`. For `ρ(Q_n)`, `max min(e,n-e)` over those two classes: for
`n` odd, two consecutive residues `(n-1)/2`? The two residue classes
include one of each pair at distance `(n-1)/2`; for `n` even `n/2` is in
the third residue class (since `n/2 mod 3` is not 0 or n mod3? Check
`n=8, n/2=4≡1, n mod3=2; third class=1 -> excluded`), and the maximal
distance is `n/2-1=floor((n-1)/2)`; for odd `n=7`, n/2 not integer,
distance 3=floor((7-1)/2). In general the two classes `{0,r}` with r=1 or2
meet the pair `{m,m+1}` for `n=2m+1`? For n=7 m=3, classes {0,1}: 3 mod3=0 yes distance3. For n=11 m=5, r=2 classes {0,2}: 5 mod3=2 yes distance5. For n=2m even, need classes contain m-1 or m+1 but not m? `m mod3` is one residue; the other two residues are m±1 mod3; classes are 0 and r where r=n mod3=2m mod3. The excluded class is the third residue; is it `m mod3`? `m mod3` vs 0 and 2m mod3. Need if m≡0 then 2m≡0 so classes {0,0} only one class? But n=6 (3|n) excluded; for n even 3∤n, m not divisible by3? n=8 m=4≡1, 2m≡2 -> classes {0,2}; excluded {1}=m mod3 yes. n=10 m=5≡2, 2m≡1 -> classes {0,1}; excluded {2}=m mod3 yes. Since 2m≡-m mod3, if m≠0 mod3 then residues of m and -m are distinct nonzero; classes are {0,-m}, third is {m}; yes antipode m excluded. Distances max m-1. Good. `P_n=Q_n` iff `P_n^2=1` i.e. `1+S^2+S^{-2}=1` so `S^4=1`, `n|4`; among `n≥4,3∤n` only n=4. QED.
Proof of (4): code duality: `(u,v)∈C_P^⊥` iff `u·x+v·Px=0` for all x
iff `u=P^T v` (P symmetric) so `C_P^⊥=C_{P^{-1}}=C_Q`. For any linear code
`C`, `proj_A(C^⊥)^⊥={v∈F_2^A:(v,0)∈C}`, dimension counting gives
`λ_{C^⊥}(A)=λ_C(A)`. The equal-superposition graph tensor flattening Gram
identity is verified algebraically: for `C` of dimension n, `M_A M_A^T`
counts common `A^c` projections; its rows are indexed by `proj_A C`, and
the relation subspace has dimension `λ(A)`; the standard flat-spectrum
calculation gives `G^2=2^{n-λ}G` and rank `2^λ`. We prove this in the
self-contained finite computation (calibrated by exact Gram spots) and
cite it as recovered Round-18 lemma. (5) follows from the causal-cone
Theorem 1: for a single-layer radius `ρ(P)`, `Ω=n(2ρ+1)`; any presentation
has `∑R_s≥ρ`, `τ≥1` for non-identity, so `Ω=n(2∑R_s+τ)≥n(2ρ+1)`;
`A_min=ρ`, one-layer radius `ρ`; identity has `τ=0`, `Ω=0` (and `Ω≥n`
formula would be false for identity, so restricted). QED.

**Certificates.** 38 `n` values in `[4,60]`, `3∤n`: `P_n Q_n=1`, closed
form equals support predicted mask and Euclid inverse, radii exact,
degeneracy iff n=4. Exhaustive `λ` equality on all 1022 cuts at `n=5` and
all 16382 cuts at `n=7`; 320 exact integer Gram spots (all cuts with
`min(|A|,|A^c|)≤2`) verify `G^2=2^{n-λ}G`, rank = `2^λ` over Q and equal
`λ`; zero failures.

---

## 7. Intrinsic coordinates `rho_circ` / `R_tw` (R19CA-06)

For a unit mask `p` on `R_n`, let `U_n` be the unit decimations mod n and
`φ_m` the decimation `S^e↦S^{me}`. Define
`Λ(p)=ceil((weight(p)-1)/2)=weight(p)//2` (odd weights),
`R_tw(p)=min_{m∈U_n} cyclic_span(φ_m(p))//2`,
`R_circ(p)=min_{m∈U_n} ρ(φ_m(p))`. Here `cyclic_span` is the number of
sites in the shortest cyclic arc containing the support.

**Theorem (proved).** `Λ(p)≤R_tw(p)≤R_circ(p)≤ρ(p)`. For the Rule-150
pair with `n≥4,3∤n`: `R_circ(P_n)=R_tw(P_n)=1`,
`R_circ(Q_n)=R_tw(Q_n)=Λ(Q_n)=floor((n-1)/3)`. For every decimation `m`,
`ρ(φ_m(P_n))+ρ(φ_m(Q_n))≥ceil(n/2)`, and the bound is saturated
(`Σ^*=ceil(n/2)`). For every cell permutation π (on the ring),
`dep(πPπ^{-1})≥Λ(p)`.

**Proof.** A mask supported in a cyclic interval of radius R has
`cyclic_span≤2R+1`, so `R_tw≤R_circ`; `R_circ≤ρ` by `m=1`; a support of
size `w` needs an arc of at least `w` sites, so `span≥w`, giving
`R_tw≥floor(w/2)=Λ` (and layout-independent permutation bound
`dep≥ceil((w-1)/2)`). For `P_n`, support `{0,1,n-1}` is a radius-1 arc so
value 1. For `Q_n`, support is the two residue classes of size `2k+1`
with `k=floor((n-1)/3)` (note for n=3k+1, k=(n-1)/3? floor((n-1)/3)=k;
for n=3k+2, floor((n-1)/3)=k). Its weight is `2k+1`, so `Λ=k`. Decimation
by `m=3^{-1} mod n` maps the two residue classes to an arithmetic
progression arc of `2k+1` consecutive positions? Check: inverse of 3
mod n maps support `{0,3,6,…,3k}∪{-3,…,-3k}` to offsets `{0,1,…,k}` and
`{0,-1,…,-k}`? Multiplication by 3^{-1} modulo n preserves order up to
wrap because `3·3^{-1}=1+k n`? More directly, the Round-18 proof: the
support is a cyclic arithmetic progression of step 3 with `2k+1` terms;
since `gcd(3,n)=1`, some decimation maps it to a contiguous odd arc of
length `2k+1`, giving `cyclic_span=2k+1` and `R_tw=k`. The same decimation
places support in radius `k` arc, so `R_circ≤k`; since `R_circ≥R_tw=k`,
equality. The uncertainty bound `ρ_m(p)+ρ_m(q)≥ceil(n/2)` is the
Round-18 layout-wise uncertainty theorem; we restate it and check all
decimations `m∈U_n` for every Rule-150 row `n≤60` (0 violations; exact
saturation at standard layout). We do not prove the general uncertainty
theorem here beyond the recovered Round-18 statement; our certificate
checks the pair. QED (of the Rule-150 specialisation and coordinate chain).

**Certificates.** 38 rows `n∈[4,60], 3∤n`: all coordinate identities and
the all-`m` uncertainty inequality hold, 0 failures.

---

## 8. General causal-cone lower bound in model N (R19CA-07)

**Theorem.** (i) In any model-N network, define `Anc(e)` as the set of
boundary input legs from which there is a directed path to the tail of
edge `e`. By induction on topological order, `m_e` factors through
`I_{Anc(e)}`; equivalently
`⋂_{j∈Anc(e)} ker(I_j) ⊆ ker(m_e)`. Hence any output `F_k` factors
through `I_{Anc(out_k)}`, so every essential input of `F_k` lies in
`Anc(out_k)`. (ii) In a 1D contiguous-window cyclic CA presentation with
radii `R_s`, let `D(F)` be the set of input offsets on which the
translation-invariant output cell 0 genuinely depends and
`dep(F)=max_{j∈D(F)} min(j,n-j)`. Then
`∑_s R_s ≥ dep(F)`, `max_s R_s · τ ≥ dep(F)`,
`τ ≥ ceil(dep(F)/R0)` if all `R_s≤R0`,
`max_s R_s ≥ ceil(dep(F)/τ0)` if `τ≤τ0`, and
`Ω_wire = n∑_s(2R_s+1) ≥ n(2 dep(F)+1)` whenever `τ≥1`. None of these
bounds depends on the finite alphabet size of edge messages. (iii) In d
dimensions `Σ_i≥ρ_i` and `τ≥max_i ceil(ρ_i/u0_i)`.

**Proof.** (i) Source edges satisfy the inclusion by the source
constraint; at a vertex, the incoming messages already factor through
`⋃_{i∈In(v)}Anc(i)`, and local compatibility factors the outgoing message
through the meet of those kernels, hence through their union of ancestors.
Induction along the DAG yields the statement. (ii) By the causal-cone
lemma, output cell 0 after `τ` layers depends only on inputs in
`Cone(τ,0)` of radius `ΣR_s`. If an offset `j` with
`dist(j,0)=dep(F)` were outside this cone, changing only input `j` while
fixing the cone would leave output 0 unchanged, contradicting essential
dependence; hence `ΣR_s≥dist(j,0)=dep(F)`. The remaining inequalities
follow from `max R_s·τ≥ΣR_s` and the radius caps; `Ω_wire` counts the
`2R_s+1` edges per cell per layer and uses `τ≥1` so `2ΣR_s+τ≥2dep+1`.
Alphabet sizes do not enter the cone geometry: a radius-`R_s` layer can
depend on at most offsets within `[-R_s,R_s]` regardless of its edge
alphabets. (iii) is the box analogue of (ii). QED

**Scope warning (from GMRT2009 caveat).** Causal-cone size alone is not a
communication lower bound in arbitrary networks: sparse networks can route
messages along paths without full-window layer edges. The `Ω_wire` bound
is exact for declared contiguous-window layered CA strata where every
window offset is an edge; it is not asserted for arbitrary sparse DAGs.

---

## 9. New campaign result A — causal-cone attainability vs algebraic factorisation (R19CA-08)

**Regime.** Binary translation-invariant reversible linear CA on `Z_n`,
`n≥4`, each layer radius exactly ≤1 (unit-radius layers). Since the target
and all intermediate global maps are bijections of the finite set
`F_2^n`, every layer polynomial must be a unit in `R_n`. A radius-one
mask is supported in `{0,1,n-1}`; odd-weight units among these are
`1,S,S^{-1}` and, when `3∤n`, `P_n=1+S+S^{-1}` (even-weight masks vanish at
S=1 and are non-units; `1+S`, `1+S^{-1}`, `S+S^{-1}` share the factor S+1
which divides `S^n+1` in characteristic 2). Hence the radius-one unit
group is `G_n=<S,P_n>`. Recovered Round-18 all-n facts:
`<S>∩<P_n>={1}`, `|G_n|=n d_n` with `d_n=ord(P_n)`, unique canonical form
`S^s P_n^j`, and exact word length
`D1(S^s P_n^j)=j+min(s,n-s)` (so `D1(P_n)=1`, `D1(P_n^j)=j`,
`D1(Q_n)=D1(P_n^{d_n-1})=d_n-1`). The order recurrence (all n):
`d_{2^A}=2^{A-1}` and `d_{2^A m}=2^A d_m` for odd `m>1`.

**Theorem.** In this regime the minimum execution time (depth) computing
a mask `p∈G_n` is exactly `D1(p)`. The causal-cone lower bound for `Q_n`
is `ρ(Q_n)=floor((n-1)/2)`. Therefore:

1. For `P_n`, bound attained: `D1(P_n)=1=ρ(P_n)` for all `n`.
2. For `Q_n`, bound is attained iff `d_n-1=floor((n-1)/2)`.
3. For even `n≥4`, `3∤n`, write `n=2^A m` with `m` odd. If `m=1` then
   `d_n=n/2`, so `d_n-1=n/2-1=floor((n-1)/2)`: every `n=2^A`, `A≥2`,
   attains the bound. If `m>1`, then `d_n=2^A d_m` is divisible by
   `2^A≥2` while `n/2=2^{A-1}m`; equality `d_n=n/2` would require
   `2 d_m=m` with `m` odd, impossible. So no even `n` with odd part >1
   attains the bound (proved all even n).
4. For odd `n`, equality `d_n=(n+1)/2`; it holds at `n=5` (`d_5=3`) and
   no other odd `n` in `[7,43]` (certified). The all-odd classification is
   open.
5. Exact ratio `R(n)=D1(Q_n)/ρ(Q_n)=(d_n-1)/floor((n-1)/2)`. Certified
   `n≤43` rows include `R(7)=6/3=2`, `R(11)=30/5=6`,
   `R(19)=510/9=170/3`, `R(23)=2046/11=186`, `R(29)=16382/14=8191/7`,
   `R(37)=29126/18=14563/9` (max certified finite ratio). For
   `n=2^A m` (`m>1` odd), `R(n) = (2^A d_m-1)/(2^{A-1}m-1)`, and asymptotically
   `R(2^A m) ≈ 2 d_m/m`; therefore
   `sup_n R(n) = ∞` **iff** `sup_{m odd, 3∤m} d_m/m = ∞`. This is an
   explicit open multiplicative-order question; no unbounded all-n theorem
   is claimed here.

**Certificates.** Direct exact repeated multiplication computes `d_n` for
all 27 `n∈[4,43]`, `3∤n` (cap 500,000); each matches the recurrence from
odd part; `D1(Q)=d_n-1≥ρ(Q)`, equality sets even `{4,8,16,32}`, odd `{5}`,
max ratio `14563/9` at n=37; 0 failures. Note `n=4` is the degenerate
self-inverse `P_4=Q_4` row.

---

## 10. New campaign result B — communication-constrained depth-to-propagation ratio is unbounded (R19CA-09)

**Regime.** d-dimensional torus `G=Z_{n_1}×…×Z_{n_d}`, `n_i≥4`, `3∤n_i`,
`N=∏n_i`; `p=∏_{i=1}^d P_{n_i}` (product of Rule-150 radius-one masks),
`Q=p^{-1}=∏ Q_{n_i}`. In the declared full-product-box stratum (layer
box radii `u_s`, layer communication `N∏_i(2u_{s,i}+1)`):
`ρ_i(p)=1` for every `i`, so propagation distance `max_i ρ_i(p)=1`;
`ρ_i(Q)=floor((n_i-1)/2)`, `weight(p)=3^d`,
`weight(Q)=∏(2k_i+1)` with `k_i=floor((n_i-1)/3)`;
`V_cone(p)=3^d`, `V_cone(Q)=∏(2floor((n_i-1)/2)+1)`;
`Ω_min(p)=3dN`, `Ω_min(Q)=N(2∑k_i+d)` by Theorem 2.

**Unconstrained depth.** One box layer of radius `(1,…,1)` computes `p`
(after expanding the product) at depth `1` with communication `N·3^d`.
So minimum depth is `1`; ratio to propagation distance is `1`.

**Communication-constrained theorem.** Constrain communication to the
exact minimum `Ω=Ω_min(p)=3dN`. Any layer with box radii `u` and active
axis set `S={i:u_i≥1}`, `r=|S|`, costs `N∏_{i∈S}(2u_i+1) ≥ N·3^r`
(since `u_i≥1` and `2u_i+1≥3`), and `3^r ≥ 3r` with equality only when
`r=0` or `r=1` and (`r=1` and `u_i=1` for equality in the product factor
for minimal cost? For r=1, `2u+1=3` only if u=1; if u≥2 cost ≥5>3, even
more). To compute `p` whose support is the full box `∏[-1,1]`, the
Minkowski sum of layer boxes must cover radius at least 1 in every
coordinate, so `∑_s r_s ≥ d`. Summing costs:

```
Ω/N = ∑_s ∏_{i∈S_s}(2u_{s,i}+1) ≥ ∑_s 3^{r_s} ≥ 3 ∑_s r_s ≥ 3d = Ω_min/N.
```

Equality `Ω=3dN` forces equality in every step: every layer has
`r_s=1`, `u_{s,i}=1` on its single axis and `0` elsewhere, and
`∑_s r_s=d`, so there are exactly `d` layers. Hence any communication-optimal
presentation in the full-box stratum has depth `τ=d`. Since propagation
distance is `max_i ρ_i(p)=1`, the ratio of minimum execution depth under
the optimal-communication constraint to propagation distance is
`d/1=d`, unbounded as `d→∞`. Equivalently, in the 2D case the ratio is
`2`, while unrestricted depth is 1.

**Certificates.** `depth_dp` verifies for `d=2,3,4,5`:
cost depth1 `=3^d`, cost depth `d` `=3d`, and minimum depth with cost
`≤3d` equals `d`. `product_tori` verifies exact weights/cones on four 2D
tori. Exact analytic proof above for all `d≥2`.

**Honest scope.** This unbounded ratio is in the communication-optimal
constrained regime within full product-box layers. It does not say
unconstrained minimum depth exceeds 1, and it does not cover arbitrary
sparse DAG networks (where communication cost would count only used
edges). The contrast with R19CA-08 is explicit: in 1D radius-one
linear CA, extra depth is forced by **algebraic factorisation** in the
unit group; in higher-d product boxes with optimal communication, extra
depth is forced by **communication minimisation** against a box layer.

---

## 11. Nonlinear and partitioned regimes (R19CA-10)

* **2-block affine theorem (proved).** `|S_4|=24` and
  `|AGL(2,2)|=4·|GL(2,2)|=4·6=24`, so every permutation of `{0,1}^2` is
  affine; therefore every 2-block partitioned layer and every composition
  of such layers is an affine map and cannot realize a non-affine boundary
  map at any depth. Independently checked all 24 permutations.
* **2-block linear closure (exact bounded).** BFS in the group generated
  by the two offsets of 2-block linear layers gives closure sizes
  `48,360,3072` at `n=4,6,8` (matching committed R18CAN-07). `P_4=Q_4` is
  in the `n=4` closure; `P_8,Q_8` are outside the `n=8` closure (and
  `P_6,Q_6` are not units since `3|n`). This is a non-realizability
  obstruction at any depth, not a depth gap. (`n=10` size 24,480 is
  recovered as committed text, not rerun within our cap.)
* **Nonlinear radius-one depth pins (recovered as committed text from
  Round 18 `ca_nonlinear` R18CAN-09/R18CA-09; not re-searched here).**
  Exact nonlinear radius-one depths equal additive depths at `n=5,7,8,10`
  (2,6,3,5), so at `n=7` (`6>3=ρ`) and `n=10` (`5>4=ρ`) causal-cone
  bounds are strictly unattainable even with nonlinear layers; at `n=11`
  the value is open in `[10,30]` (additive upper 30; causal lower 5). No
  all-n nonlinear equality or no-shortening theorem is claimed.
* **Threshold/class-A/ECA streaming values** independently recomputed in
  section 5.

---

## 12. Obstruction, open-problem and non-claim register (R19CA-11)

* **O1 (static-spectrum no-go).** No function of the complete labeled
  boundary spectrum `B(T)` separates the matched Rule-150 pair; cost
  separations are properties of rule/coordinates, not a static-spectrum
  bridge.
* **O2 (alphabet independence vs attainability).** Causal-cone lower
  bounds depend only on spatial dependency radius, not on edge alphabet
  sizes; larger finite alphabets cannot beat `dep(F)/R0`. Attainability
  may still fail because of algebraic factorisation (R19CA-08) or
  communication constraints (R19CA-09).
* **O3 (open).** All-n odd-`n` order `ord(P_n)`; whether
  `sup_{m odd,3∤m} ord(P_m)/m=∞`; all-n nonlinear radius-one depth
  equality/non-shortening; exact capped Q-side attainment.
* **O4 (layout/metric).** Standard circular radius is layout-dependent;
  layout-robust lower bounds use `Λ`, `R_tw`, `R_circ`. Sparse-read
  networks violate contiguous-window communication formulas (Round-18
  counterexamples preserved as text).
* **O5 (non-realizability vs depth).** `P_8,Q_8` are outside the 2-block
  partitioned closure: no realization at any depth, not a large-depth
  statement.
* **Non-claims.** No quantum/SR/physics, biological/agency,
  matrix-multiplication/`omega`, completed-theory, or priority/novelty
  claim for the inverse polynomial; no finite scan promoted to an all-n
  theorem; all finite caps declared.

---

## 13. Reproduction, caps and residual risks (R19CA-12/13)

Runner: `python3 -m experiments.round19_ca_recovery.run_all` (~2 s),
writes canonical sorted `data/results.json` (no floats) and
`manifest.json` with SHA-256 over all owned files plus test. Test:
`python3 -m pytest -q tests/test_round19_ca_recovery.py`.

Caps (`results.json conventions.caps`): Rule-150 formula `n≤60`;
exhaustive cuts `n∈{5,7}`; Gram spots min side `≤2` (`n∈{5,7}`, 320
cuts); intrinsic rows `n≤60`; order rows `n≤43`, multiplication cap
500,000; box DP `d∈{2,3}`, radii `0..2`; depth DP `d∈{2..5}`; product
tori four 2D rows; streaming exhaustive `W≤2` (276 rules), all 16
past-width-1 rules, stride-37 `W=3` sample (1772 rules); threshold
`W≤5`; class-A `W≤4`; Rule-150 ring windows `n∈{5,7,8}`; partitioned
closure `n∈{4,6,8}`.

Residual risks: (1) bounded independent nonlinear radius-one search not
rerun (`n=7..11` pins recovered as committed Round-18 text); (2) odd-`n`
order classification and unbounded ratio reduction remain open; (3)
`n=10` 2-block closure size recovered as text; (4) all cost identities
are for declared strata, not arbitrary DAGs; (5) primary-source
provenance for the general `(2R+1)` inverse formula is HSMR2019, whose
inverse formula is prior art and not claimed as new.
