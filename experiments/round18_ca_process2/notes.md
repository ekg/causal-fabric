# Round-18 lane `round18_ca_process2` — generalized cyclic process family, layout-invariant cost vectors, streaming memory and all-n extensive separations

Owner: `round18-ca-process2` (claim prefix `R18CP2-`) · Round 18 · base commit `d82f2b9`.
Owned paths: `experiments/round18_ca_process2/**` and
`tests/test_round18_ca_process2.py`.
Runner: `python3 -m experiments.round18_ca_process2.run_all`.
Test: `python3 -m pytest -q tests/test_round18_ca_process2.py`.

All central arithmetic is exact: Python integers, GF(2) bit-mask polynomials in
`R_n = GF(2)[S]/(S^n + 1)`, extended Euclid over `GF(2)[S]`, exact GF(2)
Gaussian elimination, exact integer support/radius/window statistics. **No
floating point, randomness, wall clock, third-party library or sibling-lane
import is used.** Bounded certificates certify only their declared caps; every
all-`n` statement is proved analytically. Status labels: **proved**,
**independently reproduced**, **conjectural**, **refuted**.

Startup web activity before lane edits:
* `web_search` response id `my0z3k3ak7vvrb` (three queries on HSMR2019, Rule-150
  finite-ring inverses, and finite-cyclic group-algebra uncertainty principles);
* `fetch_content` response ids `my0z3qmqvhrxik` (HSMR2019 repository PDF, full
  extracted text), `my0z3ntvkjz6r6` (MDPI 2019 radius-3 null-boundary paper),
  `my0z3ycj7tvfuj` (del Rey 2013 Rule-150 periodic PDF), `my0z3xfm5ymzjx`
  (Borello–Willems arXiv:2202.12621 ar5iv HTML).

---

## 0. What is new relative to `round18_ca_spacetime`, `round18_ca_nonlinear`, `round18_ca_bridge` and `round18_ca_general`

The existing lanes treated the Rule-150 pair `(P_n, P_n^{-1})` (the `h=1`
member of the family below) in the standard or layout-minimised coordinates,
and `round18_ca_general` treated arbitrary units with the layout invariants
`rho_circ`, `rho_span`, shared-layout no-go, fixed-layout power law, Frobenius
no-go, multi-rule reachability and layout non-subadditivity. This lane replaces
the single Rule-150 example by an **infinite all-`n` family of
`(2h+1)`-cyclic ball/inverse pairs** and proves exact all-`n` theorems for the
full layout-invariant intrinsic cost vector:

1. **Generalized ball family (R18CP2-02, all odd `h>=1`).** Let `d=2h+1`,
   `B_h = sum_{a=-h}^{h} S^a`, and `Q_{h,k}=D_k(S^d)=sum_{i=-k}^{k} S^{di}`.
   Then `B_h` is a unit in `R_n` iff `gcd(d,n)=1`. For every `n = d k + r`
   with `k>=1` and `r in {h,h+1}` (`gcd(d,n)=1` automatically because
   `gcd(d,h)=gcd(d,h+1)=1`), `B_h^{-1}=Q_{h,k}`; support sizes are `2h+1`
   and `2k+1`; both are symmetric, so `tau(B_h)=Q_{h,k}`; and `B_h=Q` iff
   `(h,k,n)=(1,1,4)`. The `h=1` case is exactly Rule 150
   (`P_n=1+S+S^{-1}`, `n=3k+1,3k+2`), recovering `R18CA-02`/`R18CAG-05`.
2. **Exact layout-invariant cost vector and all-`n` separation (R18CP2-03).**
   For every family row:
   `rho(B_h)=h`, `rho(Q)=floor((n-h)/2)`,
   `rho^circ(B_h)=h`, `rho^circ(Q)=k`,
   `supp` sizes `2h+1` vs `2k+1`,
   `span^circ` `2h` vs `2k`,
   `q^circ=2^{span^circ}` `2^{2h}` vs `2^{2k}`,
   `A^circ=h vs k`, one-layer layout-min radius `h vs k`,
   `Omega^circ=n d vs n(2k+1)`.
   For fixed `h` (fixed `d`), as `k -> infinity` (hence `n -> infinity` in the
   two declared residue classes), `k/h -> infinity` (slope `1/d`), support and
   communication ratios `(2k+1)/(2h+1) -> infinity` (slope `2/d`), and streaming
   memory `q^circ` separates exponentially (`2^{2(k-h)}`). This is an exact
   all-`n` extensive separation for an infinite family, not just Rule 150.
3. **Dependency-cone bridge under named class D (R18CP2-04).** For **arbitrary
   deterministic layered translation-invariant Boolean layers (linear or
   nonlinear)**, `Sigma>=dep(f)`, `A>=dep(f)`, `D_{R0}>=ceil(dep(f)/R0)`,
   `Omega>=n(2dep(f)+1)` for `tau>=1`; for graph tensors `dep(P_p)=rho(p)` in
   every layout, so `A^circ(T_p)=rho^circ(p)`, one-layer radius `=rho^circ(p)`,
   `Omega^circ=n(2rho^circ(p)+1)` (`p!=1`). Nonlinear layers cannot beat the
   bound; equality is attained by one linear layer.
4. **Layout-minimised causal streaming memory (R18CP2-05).** For a GF(2)-linear
   local rule with signed support interval `[a,b]`, any causal deterministic
   streaming transducer of delay `d>=max(0,b)` has `|Q|>=2^{d-a}` and the
   sliding-window machine attains `q_min(p)=2^{W(p)}`, `W(p)=max(0,b)-a`.
   Hence `q_min(B_h)=2^{2h}`, `q_min(Q)=2^{2 floor((n-h)/2)}` and the
   layout-minimised memory is `q^circ(B_h)=2^{2h}`, `q^circ(Q)=2^{2k}`.
   This upgrades the fixed-standard-layout Rule-150 memory result of
   `R18CAN-04` to the full family and to a layout-invariant coordinate.
5. **Duality, matched spectra and layout-relabeling invariance (R18CP2-06).**
   `C_p^perp=C_{tau(p)}`, `lambda_{C^perp}=lambda_C`, flat spectrum lemma ⇒
   `B(T_{B_h})=B(T_Q)` on every labelled cut, while the cost vector differs
   whenever `k!=h`. The maps `sigma_m` (`m in U_n`) and `rev` are ring
   automorphisms/cell relabelings; layout-minimised coordinates are invariant.
6. **Repeated execution/composition (R18CP2-07).** Fixed-layout
   `rho(B_h^m)=m h` exactly whenever `2mh<n` (linear causal area); in
   characteristic 2 `p^{2^a}=sigma_{2^a}(p)`, so for odd `n` the entire
   layout-invariant cost vector is constant along Frobenius powers for **every**
   `h` (all-`n` no-go for layout-invariant repeated execution);
   `tau(ab)=tau(a)tau(b)`, `rho(ab)<=rho(a)+rho(b)`, matched pairs close under
   composition; layout-minimised radii fail subadditivity (exact `n=7` and
   `n=8` witnesses independently reproduced).
7. **Degeneracies and honest ties (R18CP2-08).** Identity `p=1` has the
   `tau=0` empty presentation with all additive costs `0` and streaming state
   count `1`; `n=4` (`h=1,k=1,r=1`) is self-inverse (`B_1=Q_4`, one tensor, no
   distinct pair, all 8 units of `R_4` `tau`-fixed); the diagonal `k=h` gives
   infinitely many distinct matched pairs (`n=2h(h+1)` and `2h(h+1)+1`,
   `h>=1`, except the `n=4` self-inverse) where **all layout-invariant
   coordinates tie** while fixed-layout `rho` can differ; for `k<h` the
   layout ordering reverses (`rho^circ(B_h)=h > k=rho^circ(Q)`); unconstrained
   depth (`1`), spacetime volume (`n`) and depth-1 peak memory (`0`) tie;
   the shared-layout minimum gap is `0/1` for `h=1` but **not** uniformly so
   for `h>=2` (exact witness `h=2,n=12`, shared min gap `3`).
8. **Extremal radius-one classification and negative findings (R18CP2-09).**
   The only radius-one unit masks are `{1,S,S^{-1}}` if `3|n` and
   `{1,S,S^{-1},B_1}` otherwise, so `B_1` (`h=1`) is the unique non-monomial
   radius-one unit orbit. In contrast, layout-invariant separation is **not**
   an all-units phenomenon: exact census `n<=12` finds non-monomial inverse
   pairs with `|supp(p)|=|supp(p^{-1})|=3` and product `9<n` at `n=10,12`
   (`n=10: p=21,q=276`; `n=12: p=67,q=3088`), distinct non-fixed `tau`-pairs
   with equal support and equal `rho^circ` (e.g. `n=5: p=7, tau(p)=26`), and
   layout ties/reversals generally. The standard group-algebra uncertainty
   bound `|supp(f)|*rank T_f >= |G|` is trivial for units (`rank=n`) and gives
   no support-product lower bound.
9. **Spectral-blindness no-go and scope (R18CP2-10).** Any function of `B(T)`
   is matched on the family, while costs differ by `|k-h|` / `2^{2(k-h)}`;
   any `B`-factorisable estimator has worst-case error `>= |k-h|/2`. No
   geometric-price, nonlinear matched-pair all-`n`, quantum/SR/physics,
   matrix-multiplication or completed-theory claim is made.

---

## 1. Declared model P2, coordinates and caps

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| ring | `R_n = GF(2)[S]/(S^n+1)`; bit `e` = coefficient of `S^e`, `0<=e<n` |
| cyclic product | GF(2) convolution reduced mod `S^n+1` (`ring_mul`) |
| circulant `P_p` | row `i` bit `j` iff bit `(j-i) mod n` of `p` is set; `(p*x)_i = sum_e p_e x_{i-e}` |
| `sigma_m` | exponent map `e -> m e mod n`; for `m in U_n=(Z/n)^*` a ring automorphism and cell relabeling `i -> m^{-1} i` |
| `rev`, `tau` | `rev(e)=-e mod n`; `tau(p)=rev(p^{-1})` on units, order 2, commutes with `sigma_m` |
| `rho(p)` | `max_{e in supp(p)} min(e,n-e)`, `rho(1)=0` |
| `rho^circ(p)` | `min_{m in U_n} rho(sigma_m(p))` |
| `W(p)` | `max(0,b)-a` for signed representatives of `supp(p)` in `(-n/2,n/2]` (even antipode `n/2` maps to `+n/2`) |
| `span^circ(p)` | `min_{m in U_n} W(sigma_m(p))` |
| `q_min`, `q^circ` | for a GF(2)-linear local rule `q_min(p)=2^{W(p)}`, `q^circ(p)=2^{span^circ(p)}` |
| family | `h>=1`, `d=2h+1`, `B_h=sum_{a=-h}^{h} S^a`, `Q_{h,k}=D_k(S^d)=sum_{i=-k}^{k} S^{di}`; declared `n=dk+h` or `dk+h+1`, `k>=1` |
| class D | all deterministic layered translation-invariant Boolean presentations on `Z_n`, arbitrary local Boolean layers of radius `R_s` (linear or nonlinear), boundary map `f` |
| presentation costs | `tau`, `R=max_s R_s`, `Sigma=sum_s R_s`, `A=R*tau`, `Omega=n*sum_s(2R_s+1)`, `V=n*tau`, `M_peak=0` if `tau<=1` else `n`, `M_cum=n*max(tau-1,0)` |
| tensor minima | coordinate-wise minima over presentations; layout-minima additionally over `m in U_n` of the relabeled tensor `T_{sigma_m(p)}` |
| boundary spectrum `B(T)` | exact eigenvalue multiset of `Tr_{A^c}|T><T|/<T,T>` over `Q` for every nonempty proper labeled leg subset `A` of the `2n` legs, including zeros/multiplicities |
| identity / `tau=0` | `p=1` has empty presentation with all additive costs `0`, `q_min(1)=1`; `Omega^circ=n(2rho^circ+1)` stated for `p!=1` |
| exact arithmetic | Python `int`, GF(2) bit masks, extended Euclid, GF(2) elimination, exact integer combinatorics; no float/RNG/clock/third party/sibling import |

Declared caps (`results.json["conventions"]["caps"]`):

* family rows: `h=1..5`, `k=1..12`, `r in {h,h+1}`, plus `h=1`, `k=13..30`,
  `r in {1,2}` (156 rows total);
* unit criterion `gcd(d,n)=1`: `h=1..4`, `n=2..60` (236 checks);
* exhaustive labelled-cut `lambda` spectra: family pairs at `n in {4,5,7,8}`
  (6 pairs, 82,554 canonical cuts);
* shared-layout table `h=1..3`, `k=1..5`, `r in {h,h+1}` (30 rows);
* layout relabeling invariance `h=1..3`, `k=1..3`, `r in {h,h+1}`, all `m in U_n`;
* fixed-layout power law `h=1..4`, `k=1..8`, `r`, `m=1..4` (217 rows);
* Frobenius identity/layout invariance `h=1..4`, `k=1..6`, `r`, `a=1..3`
  (odd `n` only; 144 rows); inverse-power table `h=1..3`, `k=1..4`, `r`,
  `m=1..3` (72 rows);
* composition `n in {7,8,10,11,12,13}`, `h,h'<=3` (39 rows) plus exact `n=7`
  and `n=8` non-subadditivity witnesses;
* radius-one classification `3 <= n <= 40` (38 rows);
* unit inverse census `2 <= n <= 12` (3,457 units, 361 fixed, 1,548 distinct
  pairs);
* dependency-cone truth-table bridge: 12 family maps at `n<=8` plus ECA rule 30
  at `n=5,6,7`;
* degeneracy/tie rows `h=1..5` (`k=h`) and reversals `h=2,3` (`k=1`).

---

## 2. Theorem R18CP2-02 (proved, all odd `h>=1`): unit criterion, inverse closed form, distinctness

**Setting.** `h>=1`, `d=2h+1`, `B_h = sum_{a=-h}^{h} S^a` in
`R_n=GF(2)[S]/(S^n+1)`. Put `P_d=sum_{i=0}^{d-1}S^i`; then
`B_h = S^{-h} P_d` and `(S+1)P_d = S^d+1` in `GF(2)[S]`.

**Lemma (interval sum).** For `L>=0`,
`sum_{j=-L}^{L} S^j = 1` in `R_n` whenever `L ≡ 0` or `L ≡ n-1 (mod n)`.

*Proof.* Write `sum_{j=-L}^{L}S^j = S^{-L} sum_{k=0}^{2L}S^k`.
If `L=qn`, the exponents `k=0..2qn` hit residue `0` `2q+1` times (odd) and
every nonzero residue `2q` times (even); the outer `S^{-L}=1` gives `1`.
If `L=qn+n-1=(q+1)n-1`, the exponents `k=0..2(q+1)n-2` hit residues
`0..n-2` `2(q+1)` times and residue `n-1` `2(q+1)-1` times; the inner sum is
`S^{n-1}` and `S^{-L}=S^{(q+1)n-(n-1)}=S^1`, hence product `S^n=1`. A direct
residue-parity count gives the converse. `square`

**Unit criterion.** `B_h` is a unit iff `gcd(d,n)=1`.

*Proof.* `S^{-h}` is a monomial unit, so `B_h` is a unit iff
`gcd(P_d,S^n+1)=1`. In characteristic 2, if `n=2^a m` with `m` odd then
`S^n+1=(S^m+1)^{2^a}`; `P_d` is squarefree (its roots are the simple
nontrivial `d`-th roots, since `d` is odd and the derivative of `S^d+1` is
`S^{d-1}`). A common nontrivial root of `P_d` and `S^m+1` has order `>1`
dividing `gcd(d,m)=gcd(d,n)` (as `d` odd); such a root exists iff this gcd is
`>1`. Hence `gcd(P_d,S^n+1)=1` iff `gcd(d,n)=1`. `square`

**Inverse theorem.** Let `k>=1` and `n=dk+r` with `r in {h,h+1}`. Then
`gcd(d,n)=gcd(d,r)=1` (because `gcd(d,h)=gcd(2h+1,h)=1` and
`gcd(d,h+1)=gcd(2h+1,h+1)=1`), and

```
B_h * Q_{h,k} = 1 ,   Q_{h,k} := sum_{i=-k}^{k} S^{di} ,
supp(B_h) has size 2h+1,  supp(Q_{h,k}) has size 2k+1 .
```

*Proof.* For each `i in [-k,k]`, the `d=2h+1` exponents
`{di-h, ..., di+h}` form a block of `d` consecutive integers; block `i+1`
starts at `d(i+1)-h = di+d-h = di+h+1`, so consecutive blocks are adjacent and
non-overlapping. Thus the product is

```
sum_{i=-k}^{k} sum_{a=-h}^{h} S^{di+a}
  = sum_{j=-L}^{L} S^j ,   L = dk+h .
```

If `r=h` then `L=n`; if `r=h+1` then `L=n-1`. The interval lemma gives
product `1`. Since `B_h` is a unit, `Q_{h,k}` is its unique inverse.
Exponents `di mod n` for `|i|<=k` are distinct because `gcd(d,n)=1` and, if
`d(i-j)≡0 mod n`, then `n | (i-j)` while `|i-j|<=2k<n` (indeed
`n=dk+r >= 3k+1 > 2k`). Similarly `2h<n` (`n>=d+h=3h+1>2h`), so `B_h` has
`2h+1` nonzero coefficients. `square`

**Symmetry, pairing and distinctness.** Both supports are invariant under
`e -> -e`, so `B_h` and `Q_{h,k}` are fixed by `rev`; hence
`tau(B_h)=rev(B_h^{-1})=rev(Q)=Q` and `tau(Q)=B_h`.

`B_h = Q_{h,k}` iff `(h,k,n)=(1,1,4)`.

*Proof.* If `k != h`, the support sizes `2h+1` and `2k+1` differ. If `k=h`,
equality implies `B_h^2=1` in `R_n`.
* `h=1`: `n=4` gives `B_1={0,±1} mod 4={0,1,3}` and
  `Q=D_1(S^3)={0,±3} mod 4={0,1,3}`, equal; `n=5` gives `B_1={0,1,4}` and
  `Q={0,2,3}`, distinct.
* `n` odd (`n=2h(h+1)+1`): Frobenius gives
  `B_h^2 = sum_{a=-h}^{h} S^{2a} = D_h(S^2)`; `2` is invertible mod `n` and
  `2h<n`, so this has support size `2h+1>1` and is not `1`.
* `n` even (`n=2h(h+1)`): for `h>=2`, the exponents `2a` (`-h<=a<=h`) are
  pairwise distinct mod `n` because `0<|2(a-a')|<=4h<2h(h+1)=n`; again
  support size `2h+1>1`, so `B_h^2 != 1`.
Thus equality only at `(1,1,4)`. `square`

*Exact certificate (`family_certificate`).* 156 rows (`h=1..5,k=1..12` plus
`h=1,k=13..30`), each verifying unit criterion, extended-Euclid inverse
equality `B_h^{-1}=Q`, product `1`, exact supports, symmetry, `tau` pairing,
all cost formulas below, explicit decimation `m0=d^{-1} mod n` mapping
`Q` to the ball of radius `k`, and distinctness; **0 failures**.
`unit_criterion_certificate`: 236 `(h,n)` pairs (`h=1..4,n=2..60`) confirm
`is_unit(B_h) <=> gcd(d,n)=1`; **0 failures**.

---

## 3. Theorem R18CP2-03 (proved, all family rows): exact layout-invariant cost vector and all-`n` extensive separation

**Definitions.** For a mask `p`:
`||e||_n=min(e mod n,n-(e mod n))`,
`rho(p)=max_{e in supp(p)}||e||_n`,
`rho^circ(p)=min_{m in U_n} rho(sigma_m(p))`.
For a presentation `C` in class D, layout-minimised costs are the minima over
`m in U_n` of the costs of presentations of `T_{sigma_m(p)}`. Define
`A^circ(T_p)=rho^circ(p)` by R18CP2-04 below; `Omega^circ=n(2rho^circ+1)` for
`p!=1`; signed window `W(p)` and `span^circ` as in §1.

**Theorem.** For `h>=1`, `d=2h+1`, `k>=1`, `n=dk+r`, `r in {h,h+1}`:

| coordinate | `T_{B_h}` | `T_{Q_{h,k}}` |
|---|---|---|
| support size | `2h+1` | `2k+1` |
| standard `rho` | `h` | `floor((n-h)/2)` |
| layout-min `rho^circ` | `h` | `k` |
| layout-min one-layer radius | `h` | `k` |
| layout-min causal area `A^circ` | `h` | `k` |
| signed window `W` (standard layout) | `2h` | `2 floor((n-h)/2)` |
| layout-min streaming window `span^circ` | `2h` | `2k` |
| layout-min streaming memory `q^circ` | `2^{2h}` | `2^{2k}` |
| layout-min communication volume `Omega^circ` | `n(2h+1)=nd` | `n(2k+1)` |
| fixed-layout communication volume | `nd` | `n(2floor((n-h)/2)+1)` |

**Proof.**

* *Support-radius lower bound lemma.* A support of circular radius `R` lies in
  a ball of radius `R` with at most `min(n,2R+1) <= 2R+1` points, so
  `R >= ceil((s-1)/2)` for support size `s`.

* `rho(B_h)=h`: `supp(B_h) subset [-h,h]` contains `±h` and `2h<n`.
  `rho^circ(B_h)=h`: `m=1` attains `h`; lower bound from `s=2h+1` gives `>=h`.

* `rho^circ(Q)=k`: `m0=d^{-1} mod n` (exists since `gcd(d,n)=1`) maps
  `d i -> i`, so `sigma_{m0}(Q)=D_k(S)` is the ball `{-k..k}` of radius `k`
  (as `2k<n`); `s=2k+1` gives the lower bound `>=k`.

* `rho(Q)=floor((n-h)/2)`: write `n=dk+r` and let
  `f(i)=min(di,n-di)` for `1<=i<=k` (no wrap since `di<=dk<n`); by symmetry
  `rho(Q)=max_{1<=i<=k} f(i)`. Since `n/(2d)=k/2+r/(2d)` with
  `0<r/(2d)<1/2`:
  - `k=2m` (`m>=1`): `f` increases up to `i=m` and decreases from `i=m+1`;
    max is `dm=(n-r)/2`. If `r=h` this is `(n-h)/2`; if `r=h+1` then
    `floor((n-h)/2)=floor(dm+1/2)=dm`.
  - `k=2m+1`: `n/(2d) in (m+1/2,m+1)`; `f` increases for `i<=m` and
    decreases for `i>=m+1`; `f(m)=dm`, `f(m+1)=n-d(m+1)=dm+r>dm`, so max is
    `dm+r`. Since `n-h=2dm+d+r-h=2dm+h+1+r`, this equals `floor((n-h)/2)`
    both for `r=h` (`2h+1` odd) and `r=h+1` (`2h+2` even). For `k=1` (`m=0`)
    the max is `f(1)=min(d,r)=r`, matching the same arithmetic. `square`

* Signed window: signed representatives of `supp(B_h)` are `-h..h`, giving
  `W(B_h)=2h`. For symmetric `supp(Q)` with maximal circular distance
  `rho(Q)`, signed representatives range over `[-rho(Q),rho(Q)]`, giving
  `W(Q)=2rho(Q)=2floor((n-h)/2)`. For any mask with support size `s`, the
  signed representatives are distinct integers, so `W(p)>=max-min>=s-1`
  (also `max(0,b)-a >= b-a`). Hence `span^circ(B_h)>=2h`,
  `span^circ(Q)>=2k`; equality is attained by the standard layout for `B_h`
  and by `m0` for `Q`, giving `span^circ` `2h` vs `2k`.

* Streaming memory `q^circ=2^{span^circ}` follows from R18CP2-05.

* Layout-min causal area, one-layer radius and communication volume follow
  from R18CP2-04 (bridge) plus the single-layer linear presentations attaining
  `rho^circ`; the identity is excluded (`p!=1` here since `h>=1`).

**Extensive separation.** Fix `h` (equivalently `d=2h+1`); then `n=dk+r` and
`k -> infinity` forces `n -> infinity`. The exact ratios are
`rho^circ(Q)/rho^circ(B_h) = k/h` (linear, slope `1/d`),
`supp(Q)/supp(B_h) = Omega^circ(Q)/Omega^circ(B_h) = (2k+1)/(2h+1)` (slope
`2/d`), and `q^circ(Q)/q^circ(B_h)=2^{2(k-h)}` (exponential). All diverge for
fixed `h`; for `k<h` they are below one (see §8). The `h=1` subfamily is the
matched Rule-150 pair with `k=floor((n-1)/3)`, recovering `R18CA-05` and
`R18CAG-05` as a special case (not claimed as new).

**Selected exact rows** (`family_certificate`, all 156 rows pass):

| `h` | `k` | `r` | `n` | `rho` P/Q (std) | `rho^circ` P/Q | `span^circ` P/Q | `q^circ` P/Q | supp P/Q |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 4 | 1/1 | 1/1 | 2/2 | 4/4 | 3/3 (self-inverse, tie) |
| 1 | 2 | 1 | 7 | 1/3 | 1/2 | 2/4 | 4/16 | 3/5 |
| 1 | 4 | 1 | 13 | 1/6 | 1/4 | 2/8 | 4/256 | 3/9 |
| 1 | 10 | 1 | 31 | 1/15 | 1/10 | 2/20 | 4/1048576 | 3/21 |
| 2 | 1 | 3 | 7 | 2/2 | 2/1 | 4/2 | 16/4 | 5/3 (sign reversed) |
| 2 | 2 | 2 | 12 | 2/5 | 2/2 | 4/4 | 16/16 | 5/5 (distinct tie) |
| 2 | 3 | 2 | 17 | 2/7 | 2/3 | 4/6 | 16/64 | 5/7 |
| 3 | 2 | 3 | 17 | 3/7 | 3/2 | 6/4 | 64/16 | 7/5 (reversed) |
| 3 | 4 | 3 | 31 | 3/14 | 3/4 | 6/8 | 64/256 | 7/9 |
| 4 | 5 | 4 | 49 | 4/22 | 4/5 | 8/10 | 256/1024 | 9/11 |
| 5 | 10 | 5 | 115 | 5/55 | 5/10 | 10/20 | 1024/1048576 | 11/21 |

---

## 4. Theorem R18CP2-04 (proved, all `n`; class D): dependency-cone resource bridge

**Class D.** A presentation `C=(n; R_0,...,R_{tau-1}; f_0,...,f_{tau-1})`,
`tau>=0`, where each `f_s` is an arbitrary deterministic Boolean map on the
circular interval `{i-R_s,...,i+R_s} mod n`, applied translation-invariantly;
`0<=R_s<=floor(n/2)`; boundary map `f=f_{tau-1} o ... o f_0`; `tau=0` is the
identity. Dependency set `D(f)={j: exists x with f(x)_0 != f(x xor e_j)_0}`,
`dep(f)=max_{j in D(f)} min(j,n-j)` (`0` if empty).

**Theorem.** For every `C` in class D computing `f`:

```
(i)   Sigma(C) = sum_s R_s >= dep(f) ;
(ii)  A(C) = max_s R_s * tau(C) >= dep(f) ;
(iii) if all R_s <= R0 then tau(C) >= ceil(dep(f)/R0) ;
(iv)  if tau(C) <= tau0 then max_s R_s >= ceil(dep(f)/tau0) ;
(v)   for tau>=1: Omega(C) = n sum_s (2R_s+1) >= n(2 dep(f)+1) .
```

Moreover for a graph tensor `T_p` (`P_p` circulant), `dep(P_p)=rho(p)` in
the standard layout, and in layout `m` `dep(P_{sigma_m(p)})=rho(sigma_m(p))`.
Taking minima over `m in U_n` and over all presentations:

```
A^circ(T_p) = rho^circ(p) ,
minimum layout-min one-layer radius = rho^circ(p) ,
Omega^circ(T_p) = n(2rho^circ(p)+1)  (p != 1; identity tau=0 gives 0) .
```

**Proof.** Induct on layers: after `s` layers output cell `i` depends only on
inputs in the circular ball of radius `S_s=sum_{t<s}R_t`; a radius-`R_s` layer
adds at most `R_s` by the triangle inequality, so after `tau` layers output
cell `0` depends only on the ball of radius `Sigma`. If `Sigma < dep(f)`, pick
`j in D(f)` with circular distance `dep(f)`; a witnessing configuration
`f(x)_0 != f(x xor e_j)_0` contradicts dependence on the ball (if
`Sigma>=floor(n/2)` then `Sigma>=dep(f)` automatically). This gives (i).
Then `max_s R_s * tau >= sum_s R_s` gives (ii); bounding `Sigma` by `tau R0`
or `tau0 max R` gives (iii),(iv); `Omega=n(2Sigma+tau)>=n(2dep+1)` for
`tau>=1` gives (v). For `T_p`, output bit `y_0` is
`sum_j p_j x_j`, so `D(P_p)=supp(p)` and `dep=rho(p)` (and `sigma_m` simply
relabels cells/exponents). The single linear layer of radius `rho^circ` in an
attaining layout `m*` computes the map and attains equality in all three
coordinates; for `p=1` the empty `tau=0` presentation has costs `0`. `square`

**Bridge status and scope warning.** This is a rule-level causal-cone bridge
for arbitrary deterministic layers, **not** a bridge through `B(T)`.
`rho^circ` is not determined by the complete labeled boundary spectrum: the
family pairs have `B(T_{B_h})=B(T_Q)` but `rho^circ` differs by `k-h`.
Static restriction/entanglement obstructions are never identified with causal
complexity. (For arbitrary nonlinear local rules the streaming-state lower
bound can fail; see R18CP2-05 scope and inherited `R18CAN-05`.)

**Exact certificate (`bridge_certificate`).** For all 12 family maps at `n<=8`
the dependency set of cell `0` is computed from the full truth table
(`2^n` inputs, bit flips) and equals `supp(p)`, so `dep=rho(p)`; plus ECA rule
30 (nonlinear) at `n=5,6,7` has dependency set `{0,1,n-1}` and `dep=1`;
**0 failures**.

---

## 5. Theorem R18CP2-05 (proved, all `n`; GF(2)-linear local rules): layout-minimised streaming-transducer memory

**Model T.** A causal deterministic streaming transducer reads a bi-infinite
binary input `x in {0,1}^Z`, has finite state set `Q`, transition
`delta:Q x {0,1}->Q`, output `g:Q x {0,1}->{0,1}`, state trajectory
`q_{i+1}=delta(q_i,x_i)`, and declared causal delay `d>=0` emitting
`e_i=g(q_i,x_i)=y_{i-d}` where `y` is the local-rule output stream; cost is
`|Q|` (rule-intrinsic, independent of ring size).

**Theorem.** Let `p` be a GF(2)-linear local rule with signed support offsets
`supp(p) subset (-n/2,n/2]` (our family has no antipode offset), let
`a=min supp(p)`, `b=max supp(p)` and `W(p)=max(0,b)-a`. Any causal streaming
transducer realizing `p` with delay `d>=max(0,b)` has

```
|Q| >= 2^{d-a} ;
```

the sliding-window machine of width `L=d-a` attains `|Q|=2^{d-a}`; hence

```
q_min(p) = 2^{max(0,b)-a} = 2^{W(p)} ,   q^circ(p) = 2^{span^circ(p)} .
```

**Proof (self-contained injection).** Put `L=d-a`. Fix time `0` and let `w`
range over all `2^L` past windows `x_{-L},...,x_{-1}`. For each `w` choose a
bi-infinite input `x_w` with that window and `x_t=0` for all `t>=0`; let
`q(w)` be the state at time `0` along a realizing trajectory. Suppose
`q(w)=q(w')` for distinct windows. Let `p_idx` be the largest window index at
which they differ; it corresponds to absolute position `pos=p_idx-L`. Put
`j=pos-a`. The required output `y_j` uses offset-`a` input `x_{j+a}=x_pos`
with coefficient `1`; its emission time is
`t=j+d=(p_idx-L)-a+d=p_idx in [0,L-1]`. For every other support offset
`off>a`, the input position `j+off=pos+(off-a)>pos`: if negative its window
index is `>p_idx` (so it agrees), if nonnegative it is `0` for both inputs;
no offset `<a` exists. Hence the required outputs at time `t=p_idx>=0` differ,
while the two inputs agree from time `0` onward and the state at time `0` is
equal; determinism forces identical future outputs, contradiction. Thus
`w -> q(w)` is injective and `|Q|>=2^L`. Conversely store the last `L` input
bits in `{0,1}^L`, shift on each step and emit `y_{i-d}` computed from the
register and current input; `d>=max(0,b)` gives causality and the `L`-bit
window contains all offsets `a..d`. Minimising `2^{d-a}` over
`d>=max(0,b)` gives `d=max(0,b)` and `q_min=2^{W(p)}`. For layout-min, apply
the same to `sigma_m(p)` and minimise over `m in U_n`: `q^circ=2^{span^circ}`.
`square`

**Family values.** For `B_h`, signed support is `[-h,h]`, `W=2h`, so
`q_min(B_h)=2^{2h}`. For `Q_{h,k}`, standard signed support is symmetric with
maximal circular distance `rho(Q)=floor((n-h)/2)`, so
`q_min(Q)=2^{2 floor((n-h)/2)}`; layout `m0=d^{-1}` maps it to the ball
`[-k,k]`, with `W=2k`, and the support-size lower bound
`W>=s-1=2k` (proved in §3) gives `span^circ(Q)=2k`, hence
`q^circ(Q)=2^{2k}`. Thus the layout-minimised streaming memory separates
exponentially for the whole family (`2^{2k}` vs `2^{2h}`).

**Scope.** (i) `q_min` is a rule-intrinsic streaming state cost of the lifted
local rule, not an arbitrary ring-specific transition-table state count.
(ii) It is not the fixed-order tensor-network/MPS cut bond dimension, which is
`B`-determined and matches (inherited `R18CA-06`); it is the sequential causal
streaming dimension. (iii) It is not a function of `B(T)`: matched pairs differ.
(iv) The lower bound uses unconditional dependence of the minimal offset; for
**nonlinear** rules it can fail (inherited exact counterexample `R18CAN-05`:
ECA rule 1 has 3 states vs `2^2=4`); no nonlinear `q_min` formula is claimed.
(v) All checks in `family_certificate` verify `q_min`/`q^circ` on 156 rows
with 0 failures; `repeated_execution_certificate` checks the inverse-power
table with 0 failures.

---

## 6. Theorem R18CP2-06 (proved, all `n`): duality, matched complete labelled spectra, layout relabeling

**Duality of graph codes and `lambda`.**

1. For any binary linear code `C <= GF(2)^E` of dimension `k` and any
   `A subset E`, with `r_C(A)=dim proj_A C`, `lambda_C(A)=r_C(A)+r_C(A^c)-k`:
   `(proj_A C^perp)^perp = K_{A^c}(C) := {v in GF(2)^A : (v,0) in C}`, so
   `r_{C^perp}(A)=|A|-dim K_{A^c}=|A|-k+r_C(A^c)`. Adding for `A` and `A^c`
   and subtracting `r_{C^perp}(E)=|E|-k` gives
   `lambda_{C^perp}(A)=lambda_C(A)`.
2. For invertible circulant `P_p`, `(u,v) in C_p^perp` iff
   `u·x+v·P_p x=0` for all `x`, iff `u=P_p^T v`, iff
   `v=(P_p^T)^{-1}u`. `P_p^T` is the circulant of `rev(p)`, so
   `C_p^perp=C_{rev(p)^{-1}}=C_{tau(p)}`. Hence
   `lambda_{C_p}(A)=lambda_{C_{tau(p)}}(A)` on every labelled cut.

**Flat-spectrum lemma (inherited, restated).** For the graph tensor `T_C` of a
binary linear code `C` of dimension `n` and every nonempty proper labelled
`A`, the exact normalized spectrum of `Tr_{A^c}|T_C><T_C|/<T_C,T_C>` is
`2^{-lambda_C(A)}` with multiplicity `2^{lambda_C(A)}` and `0` with
multiplicity `2^{|A|}-2^{lambda_C(A)}` (the flattening satisfies
`M M^T = 2^{dim K_A} Q` with `Q^2=2^{dim K_{A^c}}Q`, giving
`(M M^T)^2=2^{n-lambda} M M^T`). Therefore `B(T_p)` is determined by the
labelled function `lambda_{C_p}`.

**Consequences.** For `p=B_h`, `tau(p)=Q_{h,k}`, so
`B(T_{B_h})=B(T_{Q_{h,k}})` on all `2^{2n}-2` labelled cuts, including exact
eigenvalue multiplicities and zeros. The tensors are distinct except
`(h,k,n)=(1,1,4)` by R18CP2-02.

**Layout relabeling invariance.** `sigma_m` (`m in U_n`) is a ring automorphism
of `R_n`; the cell permutation `pi(i)=m^{-1} i` conjugates the circulant
`P_p` to `P_{sigma_m(p)}` (row `i` bit `j` maps `(j-i)` to
`m^{-1}(j-i)`? equivalently `pi^{-1}(j)-pi^{-1}(i)=m(j-i)` corresponding to
`p_{m(j-i)}`), so `T_{sigma_m(p)}` is the same abstract boundary tensor under
a simultaneous permutation of input and output legs. The standard circular
metric is not preserved by a general `m`, which is why the layout-minimised
coordinates take the minimum over the `U_n`-orbit; by construction
`rho^circ`, `span^circ`, `q^circ`, `A^circ`, `Omega^circ` and support size are
invariant under every `sigma_m` and under `rev`. `tau` commutes with
`sigma_m` because inversion and `rev` commute with every ring automorphism:
`tau(sigma_m p)=sigma_m(tau p)`. The labelled spectrum is transported by the
induced leg permutation; equality `B(T_{B_h})=B(T_Q)` holds cut-by-cut in the
standard labeling.

**Exact certificate (`duality_spectrum_certificate`).** Exhaustive exact
GF(2) projection-rank comparison on all canonical cuts (complement-paired,
`2^{2n-1}-1` per pair) for all 6 family pairs at `n in {4,5,7,8}`:
**82,554 canonical cuts, 0 mismatches** (`lambda` and `max lambda` recorded;
`n=4` has max `lambda=4`, `n=5` 5, `n=7` 7, `n=8` 8).
`layout_invariance_certificate`: all `m in U_n`, 36 family member rows,
support/`rho^circ`/`span^circ`/`tau`-commutation/reflection checked, **0
failures**. `unit_inverse_census` independently reproduces `tau^2=id` on all
3,457 units for `n<=12` (0 failures).

---

## 7. Theorem R18CP2-07 (proved, all `n`): repeated execution and composition

**(a) Fixed-layout repeated execution of `B_h`.** For every integer `m>=1`
with `2mh<n`:

```
rho(B_h^m) = m h  exactly, hence fixed-layout A_min(T_{B_h^m}) = m h .
```

*Proof.* In the unwrapped `GF(2)[S]` product `B_h^m`, every exponent lies in
`[-mh,mh]`; the coefficient of `S^{mh}` is `1` (only the all-`+h` choice
sums to `mh`). Since `2mh<n`, the residues of `[-mh,mh]` modulo `n` are
pairwise distinct, so no cancellation occurs; the coefficient at circular
distance `mh` is `1` and every exponent has circular distance `<=mh` by the
triangle inequality. Hence `rho(B_h^m)=mh`. `square`

*(Exact certificate: `repeated_execution_certificate`, 217 rows, 0 failures.)*

**(b) Frobenius layout-orbit no-go (all `h`, all odd `n`).** In characteristic
2, for every polynomial `p` and `a>=0`:

```
p^{2^a} = sigma_{2^a}(p) in R_n        (Frobenius)
```

because `(sum_e p_e S^e)^{2^a}=sum_e p_e S^{2^a e}`. If `n` is odd, `2^a in
U_n`, so `sigma_{2^a}` is a ring automorphism; multiplying `U_n` by `2^a`
permutes `U_n`, hence

```
rho^circ(p^{2^a}) = rho^circ(p),  span^circ(p^{2^a}) = span^circ(p),
|supp(p^{2^a})| = |supp(p)|,  q^circ(p^{2^a}) = q^circ(p) .
```

Therefore the entire layout-invariant cost vector of `B_h` and of `Q_{h,k}`
is constant along `2^a` powers, even though the fixed-layout radius of `B_h`
grows as `2^a h` while `2*2^a h<n`. This is an all-`n`, all-`h` no-go for
"repeated execution amplifies layout-invariant cost". For even `n`, `2^a` is
not a unit and the orbit-invariance statement is restricted to the algebraic
Frobenius identity.

*(Certificate: 144 Frobenius rows on odd family rings, 0 failures; inverse-power
table `Q^m` 72 rows verifying `tau(B^m)=Q^m`, with `rho`/`rho^circ` recorded;
no closed form for `Q^m` claimed.)*

**(c) Composition algebra.** For units `a,b` in `R_n`:

```
tau(ab) = tau(a) tau(b) ,
rho(ab) <= rho(a) + rho(b) ,
B(T_{a^m}) = B(T_{tau(a)^m})   for all m>=0 ,
```

and the matched-spectrum relation is closed under composition because `tau` is
a group automorphism and `rev` a ring automorphism. Fixed-layout `rho` is
subadditive (circular-metric triangle inequality); the layout-minimised
radii `rho^circ` and streaming window `span^circ` are **not** subadditive:

```
n=7: a=2, b=25, ab=50   -> rho^circ: 1, 1, 3  (1+1 < 3)
n=8: a=7, b=37, ab=251  -> span^circ: 2, 2, 7 (2+2 < 7)
```

(These independently reproduce the `R18CAG-10` negative for `rho^circ` and
record a parallel exact negative for `span^circ`; note `R18CAG-10`'s
`rho_span` additionally quotients output translations and has witnesses
`1,1,3`.) Exact composition certificate: 39 rows over declared `n`, checking
`tau(ab)=tau(a)tau(b)` and `rho` subadditivity; **0 failures**, and both
non-subadditivity witnesses verified. Layout-minimised radii are therefore not
compositional resource monotones.

---

## 8. Theorem R18CP2-08 (proved, all `n`): degeneracies, ties, reversals, shared-layout sensitivity

1. **Identity `p=1`, `tau=0`.** `rho(1)=0`, `rho^circ(1)=0`, support size `1`,
   `W(1)=0`, `span^circ(1)=0`, `q_min(1)=q^circ(1)=1` (one state). The empty
   `tau=0` presentation has depth, radius sum, causal area, communication
   volume, spacetime volume and memory all `0`. The formula
   `Omega^circ=n(2rho^circ+1)` is restricted to `p!=1` (`0 < n` at `p=1`).
   Identity is not in the family (`h>=1`).
2. **`n=4` degeneracy.** `h=1,k=1,r=1`: `n=4`, `B_1=1+S+S^{-1}=1+S+S^3`,
   `Q=D_1(S^3)=1+S^3+S= B_1`; `B_1` is self-inverse, `tau`-fixed, one tensor
   rather than a distinct pair. All 8 units of `R_4` are `tau`-fixed and the
   distinct-pair count is 0 (census, matching `R18CAG-03`).
3. **Diagonal ties `k=h`.** For every `h>=1`, the two rings
   `n=2h(h+1)` and `n=2h(h+1)+1` have `k=h`; for `(h,n)=(1,4)` the pair is
   self-inverse, otherwise (including `n=5` at `h=1` and both rings for
   `h>=2`) the pair is distinct but **every layout-invariant coordinate ties**:
   support `2h+1`, `rho^circ=h`, `span^circ=2h`, `q^circ=2^{2h}`,
   `A^circ=h`, `Omega^circ=nd`. The standard fixed-layout `rho` can still
   differ (e.g. `h=2,n=12`: `rho(B)=2`, `rho(Q)=5`), showing that layout
   minimisation can erase a fixed-layout gap. (Certificate: 10 diagonal rows,
   0 failures.)
4. **Sign reversal `k<h`.** For fixed `h>=2` and `k in {1,...,h-1}` the layout
   ordering reverses: `rho^circ(B_h)=h > k=rho^circ(Q)`. Examples
   `h=2,k=1,n in {7,8}`: `2 vs 1`; `h=3,k=1,n in {10,11}`: `3 vs 1`.
   Thus the extensive separation is one-sided in `k` (the inverted tensor has
   the larger layout-minimised cost once `k>h`), not an intrinsic asymmetry
   between a map and its inverse; `tau` is an involution and reverses the
   comparison. (4 reversal rows, 0 failures.)
5. **Shared-layout sensitivity.** If one insists on the *same* `m in U_n` for
   both pair members, the minimum gap
   `min_m |rho(sigma_m B_h)-rho(sigma_m Q)|`:
   * for `h=1` is `0` when `n=3k+1` (`r=1`) and `1` when `n=3k+2` (`r=2`),
     attained at `m0=3^{-1}`, recovering `R18CAG-06` (proof: `rho(sigma_m B_1)=||m||_n`;
     equality would require `3i ≡ ±1 mod n` for `|i|<=k`, which is impossible
     when `n=3k+2`; `m0` gives `k` for `Q` and `k` or `k+1` for `B_1`);
   * for `h>=2` is **not** uniformly `0` or `1`: exact `h=2,n=12` has
     minimum shared gap `3` (at `m=1`: `rho(B_2)=2`, `rho(Q)=5`; `m0=5`
     gives gap `3` too; no `m in U_{12}={1,5,7,11}` improves it). Table
     (`shared_layout_certificate`, 30 rows) includes gaps `0,1,2,3`.
   Hence the extensive separation genuinely requires per-tensor layout
   minimisation; no all-`n` shared-layout formula for `h>=2` is claimed
   (O7).
6. **Unconstrained coordinates tie.** Without a range cap, single-layer depth
   is `1` for both members of every family pair; unbounded spacetime volume
   `V_min=n` and depth-1 peak interlayer memory `0` tie. The separation lives
   in layout-minimised (or fixed-layout) circular radius, causal area,
   one-layer radius, range-capped depth, communication volume, support size
   and streaming memory. Cumulative storage at depth 1 is `M_cum=0` as well.

---

## 9. Theorem R18CP2-09 (proved and bounded negative): radius-one extremality and limits of support-size separation

**Radius-one unit classification.** The radius-one masks (support contained
in `{0,1,n-1}`) are the 8 masks `0,1,S,S^{-1},1+S,1+S^{-1},S+S^{-1},B_1`.
Over GF(2), `1+S`, `1+S^{-1}=S^{-1}(1+S)` and
`S+S^{-1}=S^{-1}(1+S)^2` are divisible by `S+1`, which divides `S^n+1` for
every `n`, hence are non-units. `B_1=S^{-1}(1+S+S^2)=S^{-1}(S^3+1)/(S+1)`
has roots the primitive 3rd roots, so it is a unit iff `3` does not divide
`n`. Therefore the unit mask set is `{1,S,S^{-1}}` if `3|n` and
`{1,S,S^{-1},B_1}` otherwise (`radius_one_certificate`, 38 values `3<=n<=40`,
0 failures). Consequently `B_1` is the unique non-monomial radius-one unit
orbit, and its inverse layout radius is `k=floor((n-1)/3)` by R18CP2-03.

**No all-units support-size separation (exact census negative).** The exact
unit census for `2<=n<=12` (3,457 units, 361 `tau`-fixed, 1,548 distinct
`tau`-pairs; 0 product failures, 0 `tau`-involution failures) finds:

* non-monomial inverse pairs with `|supp(p)|=|supp(p^{-1})|=3` and
  `|supp(p)|*|supp(p^{-1})|=9 < n`:
  `n=10: p=21 (bits 0,2,4), q=276 (bits 2,4,8)` and
  `n=12: p=67 (bits 0,1,6), q=3088`;
* distinct non-fixed `tau`-pairs with equal support and equal `rho^circ`, e.g.
  `n=5: p=7, tau(p)=26`, both support `3` and `rho^circ=2` (their
  `span^circ` differ: `2` vs `3`, so the full streaming-memory vector is not
  tied; this is a support/radius tie, not a full-vector tie);
* many layout-radius ties and reversals in the full census.

Hence "inverse pairs separate in layout-invariant cost" is false for general
units; our extensive separation is a structural property of the tiled ball
family. The standard group-algebra uncertainty bound
`|supp(f)|*rank_K(T_f) >= |G|` (Borello–Willems Theorem 2.4 / Meshulam)
is trivial for a unit `f` because `rank(T_f)=|G|`; it gives no support-product
lower bound for `p` and `p^{-1}`, consistent with the exact `n=10,12`
counterexamples. `negative_findings` verifies these rows (0 failures).

---

## 10. Theorem R18CP2-10: spectral-blindness no-go, obstruction register and non-claims

**Spectral blindness.** If `F(T)=f(B(T))` for an arbitrary function `f`, then
for every family pair `F(T_{B_h})=F(T_{Q_{h,k}})` by R18CP2-06. In particular
every flattening entropy `lambda(A)`, every cut-determined nonnegative price
`sum_U a_U lambda(U)`, every CVZ quantum functional on additive tensors, and
every fixed-order tensor-network/MPS cut-bond exponent is matched. For any
estimator `g(F(T))` of a layout-invariant coordinate `c` (e.g. `A^circ`),
`|c(T_1)-g(F)|+|c(T_2)-g(F)| >= |c(T_1)-c(T_2)| = |k-h|` by the triangle
inequality, so the worst-case error on the pair is at least `|k-h|/2`
(recorded exactly as integers in `spectral_blindness_table`, e.g. `h=1,k=4,n=13`:
`delta A^circ=3`, half-bound `1.5`/ceil `2`; streaming memory delta `2^{8}-2^{2}=252`).
The no-go is scoped to functions of the complete labelled boundary spectrum on
the declared class; it does not claim causal complexity is uncomputable, that
no non-spectral invariant exists (`rho^circ` is one), or anything about
quantum/relativistic/higher-dimensional models.

**Obstruction/gap register O1–O11** (machine-readable in
`results.json["obstruction_register"]`):

* O1 bridge scope warning: bridge is rule-level, not through `B(T)`.
* O2 proved no-go: spectral blindness with estimator error `>= |k-h|/2`.
* O3 proved no-go: layout-invariant repeated execution is Frobenius-bounded
  for all `h`, odd `n`.
* O4 honest negative: no all-units support-size separation (support-3 inverse
  pairs at `n=10,12` with product `9<n`).
* O5 degeneracy/tie: identity `tau=0`; `n=4` self-inverse; diagonal `k=h`
  layout ties; `k<h` sign reversal.
* O6 open gap: general CES residues outside `{h,h+1}`; `rho^circ(Q^m)` at
  general `m`; all-`n` nonlinear matched-pair cost separation.
* O7 layout sensitivity: shared-layout min gap not uniformly `0/1` for
  `h>=2` (witness `h=2,n=12`, gap `3`).
* O8 caps: bounded certificates only.
* O9 non-claim: no geometric-price separator, no nonlinear matched-pair
  all-`n`, no quantum/SR/physics/biology/agency/matrix-multiplication or
  completed-theory claim; no static-to-causal identification.
* O10 provenance caveat: HSMR2019 general CES formula encompasses our two
  uniform residue classes; MDPI2019R3 is null-boundary only; Borello–Willems
  rank bound trivial for units.
* O11 transducer scope: `q_min=2^W` for GF(2)-linear local rules only;
  nonlinear rules can need fewer states (`R18CAN-05`).

Open questions are listed in `results.json["obstruction_register"]["open_questions"]`.

---

## 11. Bounded exact certificates, checks and reproducibility

The runner executes **16 checks** (`results.json["summary"]["checks"]`, all
`true`):

| check | contents |
|---|---|
| C01 declarations/hygiene/sources | exact-arithmetic flags, startup/fetch ids, quote hashes, source records |
| C02 family inverse/cost theorem | 156 family rows, all formulas, 0 failures |
| C03 unit criterion gcd(d,n) | 236 `(h,n)` pairs, 0 failures |
| C04 duality spectrum | 82,554 canonical cuts over 6 family pairs at `n<=8`, 0 mismatches |
| C05 shared-layout gap table | 30 rows, h=1 0/1 rule and h=2 n=12 gap 3 witness, 0 failures |
| C06 layout relabeling invariance | 36 member rows, all `m in U_n`, 0 failures |
| C07 repeated execution | 217 fixed-layout rows, 144 Frobenius rows, 72 `Q`-power rows, 0 failures |
| C08 composition | 39 rows plus exact non-subadditivity witnesses (`rho^circ` n=7, `span^circ` n=8), 0 failures |
| C09 streaming memory | `q_min`/`q^circ` formulas verified in every family row |
| C10 unit inverse census | `n<=12`: 3,457 units, 361 fixed, 1,548 distinct pairs, 0 product/tau failures |
| C11 radius-one classification | 38 `n` values, 0 failures |
| C12 dependency cone bridge | 12 family truth-table maps + ECA rule 30 spots, 0 failures |
| C13 degeneracies/ties/reversals | identity, n=4, 10 diagonal rows, 4 reversal rows, 0 failures |
| C14 negative findings | 6 support-product rows (`< n`), 6 distinct layout ties, 0 failures |
| C15 provenance hashes | 12 read-only lineage files SHA-256 hashed |
| C16 no-float / deterministic serialisation | recursive no-float walk of results; canonical JSON round-trip |

```
python3 -m experiments.round18_ca_process2.run_all      # writes data/results.json + manifest.json (~1.3 s)
python3 -m pytest -q tests/test_round18_ca_process2.py   # exact assertions on results and core (~1-2 s)
```

`manifest.json` records `lane`, `owner`, `round`, `prefix`, `command`,
`test_command`, `results_file`, `results_sha256`, `results_bytes`,
`source_sha256` over every owned source plus the test, `claim_count`,
`check_count`, `checks_passed`, `all_checks_passed`, `caps` and
`theorem_index`. Deterministic reruns reproduce `data/results.json` byte for
byte; `data/results.json` contains no floating-point values (tested).
`data/results.json` is compact canonical JSON (`sort_keys=True`, indent=2,
trailing newline; see manifest for bytes/sha256).

---

## 12. Primary sources, provenance and novelty statement

Exact records (URLs, DOIs where verified, response ids, normalized quote
SHA-256, caveats) are in `data/results.json["sources"]`. Read-only lineage
texts are SHA-256 hashed in `data/results.json["provenance_sha256"]` (never
imported or executed).

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, "A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
  *Applied Mathematics and Computation* **357** (2019) 23–34, DOI
  `10.1016/j.amc.2019.03.060`, repository PDF fetched in full (response
  `my0z3qmqvhrxik`; search `my0z3k3ak7vvrb`). Confirmed from the extracted
  text: the abstract states a closed formula for the inverse rule for any
  neighbourhood radius `R`; Lemma 1(b,c) gives `D_n=D_{n-1}=1` in `R_n`;
  Proposition 1 states
  `D_a(x) D_{b/(2a+1)}(x^{2a+1}) = D_{a+b}(x)`; Theorem 1 states the inverse
  formula `D_b/N(x^N)` with `b=n+Nt-r r'` under `N=2R+1`, `n=Nk+r`, `r<=R`,
  `(N,n)=1`; Theorem 2 gives the explicit dipolynomial; the CES algorithm
  computes the `r'`, `t`. Caveat: repository PDF copy, spacing normalized in
  quotes; the paper's general formula covers our two residue classes
  (`r=h=R` and `r=h+1`, where the ceiling sequence is trivial); our lane
  proves the subclass and all cost theorems self-containedly. Attribution of
  the `R=1` formula to Encinas–del Rey (2007) was not independently fetched.
* **DELREY2013** — A. Martín del Rey, "A Note on the Reversibility of
  Elementary Cellular Automaton 150 With Periodic Boundary Conditions",
  *Romanian Journal of Information Science and Technology* **16**(4) (2013)
  365–372, no DOI in fetched PDF, URL
  `https://www.romjist.ro/content/pdf/08-amdelrey.pdf`, response
  `my0z3ycj7tvfuj`. Confirmed: the paper states the reversibility of ECA(150)
  depends on `n`, Proposition 1 (reversible iff `n not 0 mod 3`), the
  transition-matrix inverse construction, and Corollary 4 giving the
  circulant inverse first rows for `n=3k+1`, `n=3k+2`. Caveats: journal PDF
  without recorded DOI; 2007 attribution not independently fetched; used as
  provenance/background for the `h=1` member only.
* **MDPI2019R3** — A. Martín del Rey, R. Casado Vara, D. Hernández Serrano,
  "Reversibility of Symmetric Linear Cellular Automata with Radius r = 3",
  *Mathematics* **7**(9) (2019) 816, URL
  `https://www.mdpi.com/2227-7390/7/9/816`, response `my0z3ntvkjz6r6`.
  Confirmed Theorem 1 is about **null boundary conditions** (`n=7k` or
  `7k+1`), not periodic; recorded as background delimiting the literature
  and **not used** for any periodic-ring claim. DOI not asserted because not
  independently resolved from fetched metadata.
* **BORELLO_WILLEMS** — M. Borello, W. Willems, "On ideals in group
  algebras: an uncertainty principle and the Schur product",
  arXiv:2202.12621 (ar5iv HTML), response `my0z3xfm5ymzjx`. Confirmed the
  abstract/introduction link to Meshulam's 1992 uncertainty principle and
  Theorem 2.4 `|supp(f)|*rank_K(T_f) >= |G|`. Case: for a unit in `R_n`,
  `rank_K(T_f)=n`, so the bound is `|supp(f)|*n >= n`, trivial; it yields no
  product lower bound on supports of `p` and `p^{-1}`. Caveat: ar5iv HTML of
  an arXiv preprint, version/referee status unresolved; background only.
* **Unfetched/carried:** Encinas–del Rey (2007) cited inside HSMR2019 only;
  Martin–Odlyzko–Wolfram 1984 and Siap–Akin–Koroglu 2013 are referenced via
  HSMR2019 metadata/text, not independently fetched here. No theorem number
  or priority claim rests on unfetched sources.

**Internal lineage (committed text, never imported).**
`experiments/round18_ca_spacetime/notes.md` (Rule-150 inverse radius
`floor((n-1)/2)`, matched spectra, dependency-cone bridge, exact intrinsic
costs, honest ties);
`experiments/round18_ca_nonlinear/notes.md` (nonlinear dependency-cone bridge,
local-unitary gauge, streaming-transducer state theorem, nonlinear rule-1
3-state counterexample);
`experiments/round18_ca_bridge/notes.md` (Model K, `W_R_min`, unit-radius BFS,
composition, `N=2^m` family);
`experiments/round18_ca_general/notes.md` (general units, `tau`,
`rho_circ`/`rho_span`, shared-layout no-go, fixed-layout power law, Frobenius
no-go, multi-rule reachability, non-subadditivity);
`experiments/round18_heterodox3/notes.md` and
`experiments/round18_heterodox4/notes.md` (layout/generator dependence of CA
radii, shared-coordinate gaps, call for layout-invariant operational cost and
non-extensive unweighted resources).

**Novelty statement.** The consulted literature gives the general closed-form
inverse for the `(2R+1)`-cyclic rule (HSMR2019 Theorem 1/Theorem 2,
Proposition 1) and the `R=1` Rule-150 matrix inverse (del Rey 2013). It was not
found to contain: the layout-invariant cost vector theorem for the whole
`(2h+1)` family (exact `rho`, `rho^circ`, `span^circ`, `q^circ`, `A^circ`,
`Omega^circ` with all-`n` extensive ratios), the layout-minimised
streaming-transducer memory theorem `q_min(p)=2^{W(p)}` and its application
to the family, the exact diagonal-tie/reversal/family degeneracy statements,
the shared-layout `h>=2` negative, or the exact census/uncertainty scoping
of support-product separation. We make no priority claim beyond "not found
in the consulted sources".

---

## 13. Residual risks and open gaps

1. Bounded certificates cover only declared caps; all-`n` theorems are proved
   analytically and separated from finite checks in claims/notes. The
   `q^circ` exponential and `Omega^circ` ratios are exact integer formulas;
   no floating-point asymptotics are used.
2. The two uniform residue classes `n=dk+h, dk+h+1` are a strict subclass of
   all reversible `(2h+1)`-cyclic rings; HSMR2019's CES algorithm handles
   general residues where `r'`/`t` are nontrivial. Our layout cost formulas
   for those general residues are open (O6).
3. Layout-minimised coordinates are coordinate-wise minima over `U_n` and are
   not simultaneously attained with fixed-layout minimisation; `rho^circ` and
   `span^circ` are not subadditive (exact `n=7,8` counterexamples) and are not
   resource monotones under composition.
4. Unconstrained depth, spacetime volume and depth-1 memory tie; shared-layout
   minimum gaps do not preserve the extensive separation, and for `h>=2`
   are not uniformly `0/1` (exact witness `h=2,n=12`, gap `3`).
5. `q_min=2^W` is for GF(2)-linear local rules only; nonlinear rules can require
   fewer states (inherited `R18CAN-05`), and no nonlinear matched-spectrum
   all-`n` cost separation is constructed.
6. The bridge is rule-level dependency-cone, not through `B(T)`; no geometric
   price separator is delivered, and no quantum/SR/physics, biological/agency,
   matrix-multiplication or completed-theory claim is made.
7. HSMR2019 was read from a repository PDF copy with normalized quote spacing;
   the 2007 attribution and some cited literature were not independently
   fetched. MDPI2019R3 is null-boundary only; Borello–Willems is an arXiv
   ar5iv copy and its uncertainty bound is trivial for units.
