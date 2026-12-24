# Round-20 lane `round20_ca_nonlinear` (prefix `R20CAN-`) — notes

Owner: `round20-ca-nonlinear`. Owned paths:
`experiments/round20_ca_nonlinear/**` and
`tests/test_round20_ca_nonlinear.py`.

Commands:

```bash
python3 -m experiments.round20_ca_nonlinear.run_all
python3 -m pytest -q tests/test_round20_ca_nonlinear.py
```

Status labels used below: **proved** (analytic proof in this file),
**independently reproduced** (exact finite certificate in this lane),
**bounded** (finite cap only, never promoted), **open**, **attested**.
All central arithmetic is exact Python integers, GF(2) bit masks, finite maps,
integer/rational matrices and `fractions.Fraction` (serialized as `[num, den]`
in JSON). No floating point, randomness, wall clock, third-party package or
sibling-lane import occurs in owned evidence modules. Sibling lanes are never
imported; prior committed artifacts are cited only as text/provenance.

## 1. Startup scope, sources and caveats

This lane is a Round-20 follow-on to Round-19 Theorem 7.2 and the Round-18
cellular-spacetime lanes. No new external web retrieval was performed here.
Primary-source metadata are inherited as committed text:

* HSMR2019 (Hernandez Serrano, Martin del Rey, Applied Mathematics and
  Computation 357 (2019) 23–34, DOI `10.1016/j.amc.2019.03.060`): general
  cyclic inverse formula, Rule 150 as the `R=1` specialization. Prior art;
  no novelty is claimed for `Q_n`.
* KARI2024 (Kari lecture notes): background definitions and Wolfram ECA
  numbering.
* BEAURKARI2020 (Beaur, Kari, MFCS 2020 LIPIcs 170 Art. 12, DOI
  `10.4230/LIPIcs.MFCS.2020.12`): background group-CA decidability only.

Everything claimed below is either proved here or certified by the exact
finite computations committed in `data/results.json`.

## 2. Declared models and exact conventions (R20CAN-01)

* **R1 (fixed binary state ring layers).** State space `{0,1}^n` on the ring
  `Z_n`, `n>=4`. A presentation is `(n; R_0,...,R_{tau-1}; f_0,...,f_{tau-1})`
  with arbitrary deterministic translation-invariant Boolean maps `f_s` on the
  circular radius `R_s` window. Linear rules are represented by a mask `p` in
  `R_n = GF(2)[S]/(S^n+1)` and act by `y_i = XOR_{e in supp(p)} x_{i+e}`.
  Exact integer costs: depth `tau`, radius sum `sum_s R_s`, communication
  `n sum_s (2R_s+1)`, dependency radius `dep(f)`.
* **Reversible submodel.** Every layer map is required bijective. R20CAN-03
  shows this is automatic for any bijective target.
* **W (linear radius-one word metrics).** `P_n = 1+S+S^{-1}` (ECA 150), `S`
  (ECA 170, `y_i=x_{i+1}`), `S^{-1}` (ECA 240, `y_i=x_{i-1}`).
  `G_n=<S,P_n>` is abelian with canonical form `S^s P_n^j`,
  `0<=s<n`, `0<=j<d_n=ord(P_n)`.
  * Two-sided radius-one metric: generators `{S,S^{-1},P_n}`;
    `D_1(S^s P_n^j)=j+min(s,n-s)`.
  * One-sided forward-shift-plus-`P_n` metric: generators `{S,P_n}` only;
    depth `s+j` in canonical form.
* **L1 (charged-layout radius-one layers).** A layout is a cell decimation
  `m in Z_n^*` (translations of `Z_n` commute with every translation-invariant
  rule and act trivially on it, so they are omitted). A radius-one layer of
  `R in {S,S^{-1},P_n}` used in layout `m` acts in the laboratory frame as
  `phi_{m^{-1}}(R)`, where `phi_m: S^e |-> S^{me mod n}`. A presentation is a
  chronological list of `(layout, lab-frame layer)` pairs. Costs are
  `(tau, kappa)`: one per layer; one per change of layout between consecutive
  layers. The first layout choice is free and no final relayout is required.
  Declared unit price `lambda=1` gives total `tau+kappa`; the Pareto frontier
  lets any other price be applied.
* **L2 (charged-layout arbitrary-radius layers).** A layer in layout `m`
  implementing `p` has signed radius `rho_m(p)=rho(phi_m(p))`. A split
  realization of `(p,q)` uses layouts `m1,m2` with cost
  `rho_{m1}(p)+rho_{m2}(q)+lambda*[m1!=m2]`; the shared fixed-layout cost is
  `min_m (rho_m(p)+rho_m(q))`. This is an abstract declared cost model, not a
  physical nearest-neighbor wire-routing or swap-network cost.
* **T (streaming memory).** For a binary local rule with reduced genuine
  dependency interval `[a,b]`, `d0=max(0,b)`, state length `L=d0-a`, the
  canonical sliding-window Mealy machine has `q_min` = number of
  Myhill-Nerode equivalence classes at delay `d0`. `q_min` is rule-intrinsic
  on bi-infinite streams, not a ring-size or tensor-bond count.
* **d (product tori).** `R_{n1..nd}=tensor_i R_{n_i}`; product masks and box
  radii as in Round-18/19; exact 2-torus certificates for coprime pairs
  `(4,5),(4,7),(5,7),(5,8)`.

All finite caps are listed in `data/results.json["conventions"]["caps"]` and
`manifest.json`.

## 3. Exact arithmetic and finite-check method (R20CAN-01, R20CAN-13)

Every certificate is deterministic: integer GF(2) cyclic polynomial
multiplication, exact finite-map composition/inversion, exhaustive enumeration
of the 256 ECA local rules on declared rings, exact Moore/Myhill-Nerode
partition refinement, exact integer/rational Gaussian ranks for graph codes
and Gram spots, and state-space BFS/DP with backtracking for charged layouts.
No computation uses floating point, random choices or wall-clock time. Bounded
enumerations certify only the declared caps.

## 4. Rule-150 inverse, order, duality and word metric (R20CAN-02)

**Theorem R20CAN-02 (proved, all `n>=4`, `3` not dividing `n`).**
`P_n=1+S+S^{-1}` is a unit with

```
Q_n = P_n^{-1} = D_k(S^3) = sum_{i=-k}^{k} S^{3i},   n=3k+r, r in {1,2},
```

support size `2k+1`, `rho(P_n)=1`, `rho(Q_n)=floor((n-1)/2)`, and
`P_n=Q_n` iff `n=4`. `G_n=<S,P_n>` has unique canonical form
`S^s P_n^j` (`0<=s<n`, `0<=j<d_n`) and the two-sided radius-one word metric
is `D_1(S^s P_n^j)=j+min(s,n-s)`. The duality involution
`tau(p)=rev(p)^{-1}` (`rev: S^e |-> S^{-e}`) satisfies
`tau(S^s P_n^j)=S^s P_n^{d_n-j}` for `j>0` and `tau=S^s` for `j=0`; hence
`D_1(tau p)-D_1(p)=d_n-2j` for `j>0` (maximum `d_n-2` at `j=1`), and
matched pairs `(P_n^j,P_n^{-j})` have gap `|d_n-2j|`. Code duality
`C_{P_n}^perp=C_{(P_n^T)^{-1}}=C_{Q_n}` with `P_n^T=P_n` gives matching
`lambda` on every labeled cut and matching flat Gram spectra.

*Proof.* Expanding `P_n D_k(S^3)` gives the constant-1 sum over
`[-(3k+1), 3k+1]` in characteristic 2; reducing modulo `S^n+1` leaves `1`
for `n=3k+1` and `n=3k+2` (residue `0` appears three times / once, every
other residue twice). Support, radii and `P_n=Q_n` only at `n=4` follow as in
the committed Round-18 proof: `P_n=P_n^{-1}` implies `S^4=1`. Both `S` and
`P_n` are polynomials in `S`, so `G_n` is abelian; a word of length `k` adds
the shift exponent modulo `n` and the `P` exponent modulo `d_n`, giving the
canonical rectangle and `D_1`. `tau` is a composition of the ring
automorphism `rev` and inversion, hence an involution and anti-automorphism;
the canonical exponent maps `j -> (-j) mod d_n`. The graph-code duality and
flat Gram identity are the standard projector/dual-rank calculation already
proved in Round 18; the lane re-verifies them exactly. QED

Exact certificates:

* 38 inverse rows for `n=4..60`, `3` not dividing `n`: `P_n Q_n=1`, closed
  support and radii, `P_n=Q_n iff n=4`, symmetry.
* Exact canonical group/tau/gap tables for `n=4,5,7,8,10,11,13` (group sizes
  8,15,49,32,60,341,273): formula equals BFS for every element; `tau` is an
  involution; anti-homomorphism checked on all pairs for `n<=10`; gap law and
  maximum gap verified.
* Exhaustive `lambda` equality on all cuts at `n=5` (1,022 cuts) and `n=7`
  (16,382 cuts), `0` mismatches; structured cut families at `n=8,10,11,13`
  with `0` mismatches; exact flat Gram spots at `n=5,7`.

## 5. Reversible layers, affine layers and the linear word metric
(R20CAN-03, R20CAN-04)

**Lemma R20CAN-03 (proved, all finite `X`).** If
`F=f_{tau-1} o ... o f_0` is bijective on finite `X`, then every layer `f_s`
is bijective. Proof: if some `f_s` is not injective, `F` is not injective; a
non-injective map has strictly smaller image, and pre/post-composition cannot
restore cardinality. For finite sets, injective implies bijective. Thus for
bijective targets (`P_n`, `Q_n`, shifts) arbitrary deterministic layers
reduce at every depth to permutation/bijective layers. Exhaustive 3-ring
check: over all pairs `(non-bijective f, arbitrary g)`, no composition
`f o g` is bijective (`bad_pairs=0`).

**Theorem R20CAN-04 (proved, `3` not dividing `n`).** The bijective affine
radius-one ECA layers have linear parts in `{I,S,S^{-1},P_n}` and output
constant in `{0,1^n}`. For every linear bijective target `p in G_n`, the
minimum depth over bijective affine radius-one layers equals `D_1(p)`.
*Proof.* Each affine layer is `x |-> Lx + b*1^n` with
`L in {I,S,S^{-1},P_n}` and `b in {0,1}` (all linear parts fix `1^n`).
Linear parts multiply; constants propagate as `b*1^n`. The target is linear
with constant `0`. Any presentation must realize the target linear part as a
product of the layer linear parts, so its length is at least the shortest word
length in `{S,S^{-1},P_n}` (ignoring the identity factor `I`), namely `D_1`.
Choosing all constants `b=0` attains `D_1` with the same linear parts. QED

Certified exhaustive affine group checks: `n=4,8,10` (all canonical linear
targets in `G_n` match `D_1`, 0 mismatches), and `n=6` (`3|n`; shift-only
linear parts, 0 mismatches). Combining with R20CAN-05 for even `n<=10`, the
minimum depth over *all* arbitrary nonlinear radius-one layers equals `D_1`
for those `n`; extending this to all even `n` is open (O2).

## 6. Exact bijective radius-one ECA classification (R20CAN-05)

Exact enumeration of all 256 ECA global maps on `Z_n` for `n in
{4,5,6,7,8,9,10,11}` gives:

| n | bijective count | affine | nonlinear |
|---|---|---|---|
| 4 | 8 | 8 | 0 |
| 5 | 16 | 8 | 8 |
| 6 | 6 | 6 | 0 |
| 7 | 16 | 8 | 8 |
| 8 | 8 | 8 | 0 |
| 9 | 14 | 6 | 8 |
| 10 | 8 | 8 | 0 |
| 11 | 16 | 8 | 8 |

Even `n`: only affine rules (the full 8 when `3` not dividing `n`; the 6
shift/identity/complement rules when `3` divides `n`). Odd `n` with `3` not
dividing `n`: the 8 affine rules plus exactly
`{45,75,89,101,154,166,180,210}`. At `n=9` (`3|n`), 6 affine plus the same 8
nonlinear rules. Each nonlinear rule has local and global ANF degree 2 and
exactly one unconditionally dependent extreme variable (one-sided permutive;
`45,75,180,210` left-unconditional, `89,101,154,166` right-unconditional).
All-n classification is open; the table is a finite certificate only.

## 7. Nonlinear radius-one depth of `Q_n` (R20CAN-06, R20CAN-10)

For a bijective target, R20CAN-03 forces every layer bijective, so the search
space is the 8 or 16 bijective ECA rules for each declared `n`. Results:

| n | rho(Q_n) | additive `D_1(Q_n)` | nonlinear exact/bound |
|---|---|---|---|
| 4 | 1 | 1 | 1 exact |
| 5 | 2 | 2 | 2 exact |
| 7 | 3 | 6 | 6 exact |
| 8 | 3 | 3 | 3 exact |
| 10 | 4 | 5 | 5 exact |
| 11 | 5 | 30 | `[9,30]` (cap 8: no depth <=8) |

For `n=4,8,10` the exact value follows from exhaustive affine-group BFS plus
the fact that all bijective radius-one layers are affine (Section 6). For
`n=5,7,11` we use exhaustive meet-in-the-middle over the 16 bijective maps
(balls `B`, `C=B o B`, `D2=C o C`; e.g. `n=7`: `|B|=16, |C|=90,
|D2|=2326`; `n=11`: `|C|=90, |D2|=2338`). Every exact witness is a
chronological rule list re-composed and checked equal to `Q_n`'s global map.
The `n=11` abort at cap 8 certifies only `depth >= 9`; no all-n shortcut
theorem is claimed.

Ten-cell enumeration (`n=10`, R20CAN-10): all 256 ECA rules were enumerated.
Bijective rules: exactly 8, all affine, with linear labels
`{204:I, 170:S, 240:S^{-1}, 150:P}` and complements
`{51:I+1, 85:S+1, 15:S^{-1}+1, 105:P+1}`. Local dependency-offset
distribution: `{():2, (-1,):2, (0,):2, (1,):2, (-1,0):10, (0,1):10,
(-1,1):10, (-1,0,1):218}`; local ANF degree distribution
`{0:2, 1:14, 2:112, 3:128}`; `q_min` distribution `{1:6, 2:22, 3:88,
4:140}`. Ring dependency offsets equal local dependency offsets for all 256
rules (0 mismatches). Nonlinear radius-one depth of `Q_10` is exactly 5.

Four-site facts (`n=4`, R20CAN-10): `S = ECA 170`, `S^{-1} = ECA 240`,
`P_4 = Q_4 = ECA 150` (`P_4` mask `11`). `ord(S)=4`, `ord(P_4)=2`;
`P_4` is not a shift power. Two-sided radius-one group has size 8 with
`D_1(S^s P^j)=j+min(s,4-s)`: `D_1(S^{-1})=1`, `D_1(P_4)=1`,
`D_1(S^2)=2`. In the one-sided forward-shift-plus-`P_4` metric,
`D_1^+(S^{-1})=3`, `D_1^+(S^2)=2`, `D_1^+(P_4)=1`; the distinction is the
declared generator set. Only 8 bijective layers exist, all affine; nonlinear
depth of `Q_4` is 1.

## 8. Unbounded `D_1/dep` and the open `sup ord(P_m)/m` (R20CAN-07)

Let `d_n=ord(P_n)`, `dep(Q_n)=floor((n-1)/2)`, `D_1(Q_n)=d_n-1`, and
`R(n)=(d_n-1)/floor((n-1)/2)` for `3` not dividing `n`.

**Lemma (proved, all `n`).** In `R_{2n}`, `P_{2n}^2 = 1+S^2+S^{-2} = P_n(S^2)`
and `S^2` generates a subring isomorphic to `R_n`; hence the order of
`P_{2n}^2` equals `d_n`. Therefore `d_{2n}` is either `d_n` or `2 d_n`; in
particular `d_{2n} <= 2 d_n`.

**Lemma (proved, odd `m`).** For odd `m`, `S^m+1` is squarefree over GF(2)
(derivative `m S^{m-1}=S^{m-1}`), so `R_m` is a product of finite fields
`GF(2^{d_i})`. Every unit of a finite field has odd order (`2^{d_i}-1`), so
the order `d_m` of any unit, in particular `P_m`, is odd.

**Reduction (proved).**
`sup_n R(n) = infinity` iff `sup_{m odd>1, 3 not dividing m} d_m/m = infinity`.
*Proof.* If `d_m/m` is unbounded for odd `m`, take `n=m`: for `m>=5`,
`R(m)=2(d_m-1)/(m-1) >= d_m/m` (since `d_m>=2`), so `R` is unbounded.
Conversely, write `n=2^A m` with `m` odd. If `m=1` (so `3` not dividing `n`
means `A>=2`), the inequality `d_{2n}<=2d_n` and `d_4=2` give
`d_{2^A}<=2^{A-1}`, hence `R(n)<=1`. For `m>1` odd, `d_n<=2^A d_m`, and for
`A>=1`, `floor((n-1)/2)=2^{A-1}m-1 >= 2^{A-2}m` for `m>=5`; thus
`R(n) <= 2^A d_m / (2^{A-2}m)=4 d_m/m`. For `A=0` (odd `n=m`),
`R(n)=2(d_m-1)/(m-1) <= (5/2) d_m/m` for `m>=5`. Hence a finite supremum of
`d_m/m` bounds `R`. QED

Exact rows for `n=4..46`, `3` not dividing `n` (29 rows; order multiply cap
500,000): the recurrence `d_{2^A m}=2^A d_m` holds for every row (`m>1`),
and `d_{2^A}=2^{A-1}` for `m=1`. Equality `D_1=dep` occurs exactly at
`n in {4,5,8,16,32}`. Maximum ratio is `14563/9` at `n=37`
(`d_37=29127`, `dep=18`, `D_1=29126`). Over odd certified `m`, the maximum
`d_m/m` is `29127/37` at `m=37`, giving certified lower bound
`sup_{m odd} d_m/m >= 29127/37`.

**Open status preserved.** Infiniteness (or finiteness) of
`sup_{m odd>1,3 not dividing m} ord(P_m)/m` is **open**; equivalently
unbounded `D_1/dep` is open. Finite rows provide lower bounds only. The
all-n recurrence `d_{2n}=2d_n` is also not proved (only `d_{2n} in
{d_n,2d_n}`).

## 9. Charged-layout L1 (R20CAN-08)

Limited exact DP over `(group element, layout)` states with backtracking.
Charged unit price `lambda=1`; fixed-layout comparison chooses the best
single layout (still free initial choice) and also reports the standard
layout `m=1` depth.

| n | standard m=1 depth of Q_n | best fixed layout depth (layouts) | charged min `tau+kappa` (Pareto) |
|---|---|---|---|
| 5 | 2 | 1 ({2,3}) | 1 (`tau=1,kappa=0`) |
| 7 | 6 | 3 ({3,4}) | 3 (`tau=2,kappa=1` or `3,0`) |
| 8 | 3 | 3 ({1,7}) | 3 (`tau=3,kappa=0`) |
| 10 | 5 | 5 ({1,9}) | 4 (`tau=3,kappa=1`) |
| 11 | 30 | 15 ({5,6}) | 7 (`tau=6,kappa=1`; also `4,3` and `5,2`) |
| 13 | 20 | 5 ({3,10}) | 3 (`tau=2,kappa=1`) |

Examples of verified chronological witnesses (layout, lab-frame generator):
`n=10`: `[(3,137),(3,137),(1,515)]` (`137=phi_7(P_10)`, `515=P_10`), one
layout change, product equals `Q_10`; `n=13`: `[(4,1033),(3,529)]`, one
change; `n=7`: `[(3,37),(2,25)]`, one change. For `n=8`, layouts `3,5,7`
do not reach `Q_8` by that layout's generator subgroup (recorded as
unreachable); `n=10` layouts `3,7` likewise. L1 pair conflict (`n=8`):
`P_8=131` and `S^5=32` have shared fixed-layout depth sum 4 and changed
cost 3 (`2+1`). All layout-change prices are abstract declared units; no
physical routing model is claimed.

## 10. Charged-layout L2 and layout conflict (R20CAN-09)

Exhaustive unit-pair search at `n=8` (128 units) and `n=10` (480 units)
minimizes the shared fixed-layout radius sum against split intrinsic radii
plus unit layout-change price.

* `n=8` witness: `p=P_8=131` (`R_circ=1`, layouts `{1,7}`), `q=S^5=32`
  (`R_circ=1`, layouts `{3,5}`), `pq=112`. Layout-wise radii
  `rho_m(P_8)=(1,3,3,1)` and `rho_m(S^5)=(3,1,1,3)` for
  `m=(1,3,5,7)`. Shared minimum `4`; split `1+1+1=3`; `R_circ(pq)=4`.
  Thus even charging one layout change beats every single-layout realization.
* `n=10` witness (known non-subadditivity pair): `p=7` (`R_circ=2`, layouts
  `{1,9}`), `q=73` (`R_circ=2`, layouts `{3,7}`), `pq=511`; shared minimum
  `6`; split `2+2+1=5`; `R_circ(pq)=5`.
* Search best rows at `n=8,10` both have `gain_over_shared >= 1`; the exact
  rows are in `data/results.json`.

These finite witnesses show layout conflict is real once layout changes are
charged; they do not establish an all-n conflict theorem or physical cost.

## 11. Streaming memory (R20CAN-11)

For a GF(2)-linear local rule with genuine signed support interval `[a,b]`
and extreme coefficients 1, Myhill-Nerode distinguishability of the `L=d-a`
past window gives `q_min = 2^{max(0,b)-a}`. Hence:
`q_min(P_n)=2^{2}=4`; `q_min(Q_n)=2^{2 floor((n-1)/2)}` (odd `n`: `2^{n-1}`,
even `n`: `2^{n-2}`). Exact Mealy refinement rows for `n=5,7,8,10,11` match:
`P`: 4; `Q`: 16,64,64,256,1024. Layout-minimized `Q_n` decimation has
exponent `2 floor((n-1)/3)`, giving `q_circ=4,16,16,64,64` at
`n=5,7,8,10,11` (still exponential vs `P`).

All 256 ECA rules at reduced minimal causal delay have `q_min` distribution
`{1:6, 2:22, 3:88, 4:140}`. Nonlinear bijective rules split: `89,101,154,166`
have `q_min=3`, while `45,75,180,210` have `q_min=4`. NOR/AND rules
`1,127,128,254` have `q_min=3`; rules `45,150` have `q_min=4`. For contrast,
the fixed declared delay `d=1` full `[-1,1]`-window machine has distribution
`{1:4,2:12,3:96,4:144}`; this is not `q_min` because dummy offsets and
non-minimal delay are retained. Both are recorded; only `q_min` is the
declared streaming-memory coordinate. General nonlinear `q_min` beyond the
declared classes remains open.

## 12. Higher-dimensional scope (R20CAN-12)

For `d=2` product pairs on coprime tori `(4,5),(4,7),(5,7),(5,8)` (exact,
bounded): product inverse holds; `weight(P)=9`; `weight(Q)=prod_i(2k_i+1)`
(`9,15,15,15`); torus order equals `lcm(d_{n1},d_{n2})`
(`6,14,21,12`); one-box vs axis communication for `Q` is
`300 vs 160`, `588 vs 280`, `1225 vs 420`, `1400 vs 480` (axis strictly
smaller); `Aut(Z_{n1} x Z_{n2})=Z_{n1}^* x Z_{n2}^*` has sizes
`8,12,24,16`, and `Vol_aut(P)=9`, `Vol_aut(Q)=weight(Q)`; graph-code
`lambda` comparison on the deterministic structured cut family
(`122,163,194,217` cuts) has `0` mismatches.

Analytic `d`-dimensional statements: by the Minkowski-box cone induction,
any layered presentation with cumulative radii `Sigma_i` satisfies
`Sigma_i >= rho_i` and communication `Omega >= N(2 sum_i rho_i + k)` for
product masks; one box layer `N prod_i(2rho_i+1)` is strictly more costly
than axis layers when at least two coordinates are active, and for
`rho_i>=1`, `prod_i(2rho_i+1) > 2 sum_i rho_i + d` (since
`prod_i(1+2rho_i) >= 1+2 sum_i rho_i + 4 C(d,2)` and
`(2d-1)(d-1)>0`). Open: non-product masks, nonlinear matched pairs, 2D
streaming memory, and `d`-dimensional charged-layout costs.

## 13. Ten-cell and four-site exact facts (summary)

See Section 7 for the full tables and labels. The ten-cell certificate also
verifies for all 256 rules that ring dependency offsets (evaluating output
cell 0 on all `2^{10}` inputs and single-bit flips) equal local dependency
offsets. The four-site certificate records the full canonical two-sided and
one-sided depth table; `S^{-1}` has two-sided depth 1 and one-sided forward
depth 3; `P_4=Q_4` has depth 1 and order 2; `S` has order 4 and is not a
power of `P_4`.

## 14. Obstruction/open register and non-claims (R20CAN-13)

| id | kind | statement |
|---|---|---|
| O1 | open | all-n nonlinear radius-one shortcut exclusion; even-n certified n<=10, odd-n exact n=5,7, n=11 in `[9,30]` |
| O2 | open | all-even-n/general bijective radius-one ECA layer classification; certified n<=11 |
| O3 | open | `sup_{m odd>1,3∤m} ord(P_m)/m` and unbounded `D_1/dep`; certified lower bound `29127/37` |
| O4 | open | all-n recurrence `d_{2n}=2d_n`; only `d_{2n} in {d_n,2d_n}` proved; recurrence certified n<=46 |
| O5 | scope | L1/L2 layout-change prices are abstract declared units, not physical routing/swap costs |
| O6 | honest negative | no static-spectrum causal bridge; matched `T_{P_n}`, `T_{Q_n}` have different causal costs |
| O7 | open | general nonlinear `q_min` and nonlinear delay monotonicity |
| O8 | open | higher-dimensional non-product minima, nonlinear matched pairs, 2D streaming and d-dim layout costs |
| O9 | scope | HSMR2019 prior art for the cyclic inverse formula; no priority claimed; no new external retrieval here |
| O10 | scope | no floats/RNG/clock/third-party/sibling imports; finite caps not promoted to asymptotics or physics/quantum claims |

Determinism/reproducibility: `run_all` builds `data/results.json` with sorted
JSON keys and writes SHA-256 hashes of all owned sources and the test file in
`manifest.json`; `run_all.main()` rebuilds and checks byte equality before
writing.
