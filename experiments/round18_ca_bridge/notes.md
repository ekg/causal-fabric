# Round-18 lane `round18_ca_bridge` — causal resource bridge and composition / repeated-execution cost theory for cellular spacetime

Owner `round18-ca-bridge` · Round 18 · claim prefix `R18CAB-` · owned paths
`experiments/round18_ca_bridge/`, `tests/test_round18_ca_bridge.py` ·
runner `python3 -m experiments.round18_ca_bridge.run_all` ·
tests `python3 -m pytest -q tests/test_round18_ca_bridge.py`.

All central arithmetic is exact: Python integers, GF(2) bit-mask polynomials in
`GF(2)[Z_N] = GF(2)[S]/(S^N - 1)`, exact integer Gram matrices, exact
rational/integer linear algebra (`Fraction`), exact integer characteristic
polynomials (Faddeev-LeVerrier) and exact BFS over finite multiplicative
semigroups. There is **no floating point, no randomness, no wall clock and no
sibling-lane import**. Bounded scans certify finite caps only; the asymptotic
results (R18CAB-04, R18CAB-07, R18CAB-09) are proved analytically. Status
labels: **proved**, **independently reproduced**, **numerically supported**
(unused), **conjectural**, **refuted**.

Startup `web_search` response id: **`my0ruedlhsbhyo`**. Follow-up novelty
searches: **`my0rvmbik4mqrw`** (static-spectrum vs minimal-depth/wire
separation), **`my0rva4n4jvfc7`** (Curtis-Hedlund-Lyndon finite propagation).
Primary-source records are listed in §12 and in
`data/results.json["provenance"]`.

---

## 0. What this lane establishes

The target is a **bridge between static boundary tensor spectra and physical
realization costs for cellular spacetime**, with exact resource vectors,
composition/repeated-execution laws and rigorous scoped no-gos. The lane
delivers:

1. **Model K** (`R18CAB-01`): a declared layered uniform Boolean CA model on the
   `N`-ring with nine axioms K1-K9 and exact integer presentation-level cost
   coordinates `tau, R, V, G, W_R, W_a, delta, X_A, p, M_stream`, tensor-level
   coordinate-wise minima `D_1, W_R_min, W_a_min, V_min`, and an exact
   composition algebra.
2. **Universal dependence-radius / minimal-wire theorem** (`R18CAB-02`, all
   `N`, **all Boolean CA including nonlinear**): `delta(Phi) <= sum_s R_s`,
   `W_R >= 2N(delta+tau) >= 2N(delta+1)` and
   **`W_R_min(T_Phi) = 2N(delta(Phi)+1)` exactly**. Depth with unbounded range
   is trivial (`= 1` for every non-identity tensor) — an important honest
   negative.
3. **Additive ring-CA bridge formulas** (`R18CAB-03`): `delta = rho(P)`,
   `W_R_min = 2N(rho+1)`, the exact depth-conditioned Pareto curve
   `W_R_min(tau) = 2N(rho+tau)`, `tau*R >= rho`, the exact contiguous-cut
   formula `X_A = sum_s 2R_s(R_s+1)` and `V*X_A >= 2N rho(rho+1)` for full-window contiguous-arc presentations (sparse-offset counterexamples in audit D2), and **exact
   unit-radius depth `D_1` via BFS over the radius-one multiplicative
   semigroup `S_N`** (including exact `D_1 = infinity` for unreachable masks).
4. **All-`m` analytic asymptotic static-vs-causal separation** (`R18CAB-04`):
   on `N = 2^m`, `m >= 3`, the Rule-150 tensor `T_P` and its duality partner
   `T_{P^{-1}}` have **identical complete labelled spectra** yet
   `D_1 = 1` vs `N/2 - 1` and `W_R_min = 4N` vs **`N^2` exactly** (wire ratio
   `N/4 -> infinity`). The order `d = N/2` and the inverse polynomial
   `P^{-1}` are given in closed form and proved for all `m`.
5. **Static-spectrum fiber / bridge-envelope theorem** (`R18CAB-05`): the
   complete labelled profile `B` determines the causal cost up to the exact
   fiber `{P, rev(P^{-1})}` (exact exhaustive census for all circulant
   matrices at `N <= 7`), with exact gap tables; `Delta_W = 2N Delta_rho`
   exactly while `Delta_D1` is an independent coordinate; reversible
   (permutation) fibers are singletons (`Delta = 0`).
6. **Two scoped no-gos** (`R18CAB-06`, `R18CAB-07`): no cut-determined /
   `B`-factorizable functional can estimate a causal coordinate to better than
   `Delta_c/2`, unbounded on the `N = 2^m` family; no unlabeled /
   leg-permutation-invariant functional can see the exact factor-2 frame-depth
   tradeoff. Plus an exact affine-coset separation (identity vs output
   complement: identical `B`, `W_R_min = 0` vs `2N`).
7. **Permutation-shift subclass exact bridge with zero gap** (`R18CAB-08`,
   corrected scope): singleton `B`-fibers `{S^s}` and `Delta=0` for shifts;
   general reversible linear circulant CA are not zero-gap (audit D1:
   Rule-150 mask 131/167 vs inverse 109 at N=8 gives `D_1=1 vs3`,
   `W_R_min=32 vs64`; the earlier general reversible-linear claim is refuted).
8. **Partitioned / blocked CA tradeoff** (`R18CAB-09`): exact Frobenius
   decoupling identity for every linear radius-one rule; for Rule 150 the same
   tensor has three declared presentations with exact cost vectors and exact
   coordinate-wise minima `D_1 = q`, `V_min = N`, `W_R_min = 2N(q+1)`,
   `W_a_min = 4N` (not simultaneously attained).
9. **Transducer / sequential streaming-state positive bridge** (`R18CAB-10`):
   the minimal exact state dimension is `2^{M_stream(T)}` with
   `M_stream(T) = min_pi max_k lambda_T(cell prefix_k)`, an exactly
   `B`-determined coordinate; it is strictly coarser than the complete leg
   profile.
10. **Composition and repeated-execution theory** (`R18CAB-11`): exact laws,
    closure of matched-spectrum duality pairs under composition, subadditivity,
    and exact linear amplification on the `N = 2^m` Rule-150 family while the
    static profile folds as `B(T) = B(d-T)`.

**Honest central limits** are preserved in §11 (`O1-O8`): no geometric-price
separator is delivered; every causal and non-cut-determined static separation
here is a declared-model resource separation; general-`N` fiber rigidity is
conjectural; nonlinear matched-spectrum separations are absent beyond the
affine identity/complement coset.

---

## 1. Declared conventions, fields, caps

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| tensor field | `Q`; boundary tensors are 0/1 indicator tensors of a Boolean map, amplitudes 1, unnormalised |
| ring | periodic `Z_N`, `N >= 2`, binary cells, cell `i` is bit `i` |
| ECA rule | `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` |
| ring polynomial | `GF(2)[Z_N] = GF(2)[S]/(S^N - 1)`; mask bit `k` = coefficient of `S^k`; `p_{(j-i) mod N}` is the circulant entry of row `i`, bit `j`; composition = multiplication mod `S^N - 1` |
| boundary tensor | `T = sum_{x in {0,1}^N} |x>_{x_0..x_{N-1}} tensor |Phi(x)>_{y_0..y_{N-1}}`, `2N` legs in order `(x_0..x_{N-1}, y_0..y_{N-1})` |
| complete profile `B(T)` | `Spec rho_A(T)` over all nonempty proper labelled leg subsets `A`, multiplicities and cut labels included; for a pure tensor the two sides of a complement pair have the same nonzero spectrum and rank, so equality of the min-side characteristic polynomial on every complement pair is equivalent to equality of `B` |
| signed radius `rho` | `rho(p) = max_{k in supp(p)} min(k, N-k)` for `p` in `GF(2)[Z_N]`, `rho(1) = 0` |
| dependence radius `delta` | smallest `d >= 0` such that every output `y_i` depends only on inputs `x_j` with ring distance `<= d`; `delta(Phi)` is a tensor invariant |
| central arithmetic | integers, `Fraction`, GF(2) bit masks, exact integer Gram matrices, integer characteristic polynomials, exact BFS semigroups |
| no floating point / randomness / wall clock / sibling import | all `True` |

Declared caps (also in `data/results.json["conventions"]["caps"]`):

* dependence scan: all 256 rules, `N=3` `T=1..3`, `N=4` `T=1..2`;
* nonlinear complete labelled spectra: `N=3`, `T=1`, all 256 rules, 31 canonical cuts;
* Rule-150 families `N in {5,7,8,10,11,13}`; exhaustive cuts at `N=5,7,8`; deterministic LCG-sampled 400 cuts for `N=10,11,13`;
* Gram flat spot cuts: `N=5` side `<= 3` (175 cuts), `N=7` side `<= 2` (105 cuts);
* circulant fiber census `N=2..7` (all `2^N` matrices);
* unit-radius BFS semigroup exact for `N <= 13`;
* asymptotic family `m=3..7` (`N=8..128`);
* partitioned presentations `(N,k) in {(6,1),(10,1),(12,1),(12,2)}`, Frobenius checks `N in {4,6,8}`;
* streaming DP `N in {2..8,10,11,13}`;
* composition pair samples `<= 120` per `N`;
* affine coset `N=2..8`; frame-depth `N=8..13`, `k=0,1`.

---

## 2. Model K (`R18CAB-01`)

### 2.1 Axioms K1-K9

* **K1** ring `Z_N`, `N >= 2`, binary cells.
* **K2** presentation `C = (N; (O_0,f_0),...,(O_{tau-1},f_{tau-1}))`: `tau`
  synchronous layers; layer `s` has a finite nonempty read-offset set
  `O_s subset Z_N`, arity `a_s = |O_s| >= 1`, and a Boolean local rule
  `f_s : {0,1}^{O_s} -> {0,1}` applied uniformly at every cell:
  `y_i = f_s((x_{i+o})_{o in O_s})`. `O_s` need not contain `0` (a pure shift
  layer has `O_s = {1}`).
* **K3** boundary tensor `T(C)` over `Q` with amplitudes 1; the graph of
  `Phi_C` determines `Phi_C` uniquely.
* **K4** classes: `U` all uniform Boolean CA presentations; `A` additive
  GF(2)-affine (`f_s` affine, `p_s(S) = sum_{o in O_s} S^o`,
  `p_C = prod_s p_s mod (S^N - 1)`, offset `b_C`); `R` reversible
  (`Phi_C` bijective; linear `R`: `P_C` a permutation matrix); `P` partitioned
  (some layer has `O_s` in a coset of a proper subgroup `h Z_N`, `h > 1`);
  `W` window (`O_s = {-R_s..R_s} mod N`).
* **K5** exact integer coordinates (below).
* **K6** tensor-level coordinates are minima over all presentations of `T`
  (coordinate-wise minima and Pareto set; every minimum below is attained by an
  explicit presentation).
* **K7** `B(T)` as declared; for additive graph tensors `B(T_P)` is determined
  by the labelled connectivity function `lambda_P` and conversely (flat
  spectrum; inherited `R17CA-01/02` and re-certified here).
* **K8** every cost coordinate is invariant under ring dihedral relabeling and
  leg-permutation covariant.
* **K9** any tensor product of invertible single-leg linear maps (in
  particular bit flips on output legs) leaves `B(T)` unchanged exactly.

### 2.2 Coordinates and composition

| coordinate | exact formula / meaning |
|---|---|
| `tau` | depth = number of layers |
| `R` | `max_s R_s`, `R_s = max_{o in O_s} min(o mod N, N - (o mod N))` (`R=0` iff every `O_s={0}`) |
| `V` | `N * tau` cell-updates (`G = N * tau` gate evaluations) |
| `W_R` | radius-window wire cost `N * sum_s (2 R_s + 2)` |
| `W_a` | actual-read wire cost `N * sum_s (a_s + 1)` |
| `X_A` | directed cut reads across `A subset Z_N`: `sum_s sum_i #{o in O_s : 1_A(i+o) != 1_A(i)}` |
| `p` | number of connected components of the co-dependency graph on input cells |
| `M_stream` | `max_k lambda_T(cell prefix_k)` for an ordering `pi`; tensor value = min over `pi` |
| `D_1` | shortest length `tau` of a product of `tau` radius-one masks equal to `P` (tensor-level) |

Composition algebra (exact): concatenating presentations adds `tau`, `V`, `G`,
`W_R`, `W_a`, `X_A`; `R` takes the maximum; `delta` and `rho` are
subadditive; tensor-level minima `D_1, W_R_min, W_a_min, V_min` are
subadditive. Exact `N=5` certificate (`model_K.exact_composition_example`):
Rule-150 layer `(tau=1, R=1, a=3)` composed with itself gives
`tau=2, V=10, W_R=40, W_a=40, X_A(cut m=2) = 8`, transfer `P^2`.

---

## 3. Universal dependence-radius theorem (`R18CAB-02`, all Boolean CA)

**Theorem.** For every presentation `C` in class `U` (any local rules, nonlinear
included) on `Z_N` with layer radii `R_s` and boundary map `Phi = Phi_C`:

```
(i)   delta(Phi) <= sum_s R_s ;
(ii)  W_R(C) = N sum_s (2R_s+2) >= 2N(delta(Phi) + tau) >= 2N(delta(Phi)+1) ;
(iii) tau * R(C) >= delta(Phi) ;   D_R(T_Phi) >= ceil(delta(Phi)/R) ;
(iv)  W_R_min(T_Phi) = 2N(delta(Phi)+1) exactly for every non-identity T_Phi ;
(v)   the minimum depth over unbounded-range presentations is 1 for every
      non-identity T_Phi ;  V_min(T_Phi) = N for every non-identity T_Phi ;
(vi)  W_a >= N(2 tau + 1) for every non-constant non-permutation map.
```

**Proof.** (i) Induct on layers: after `s` layers an output depends only on
inputs within ring distance `sum_{r<s} R_r`; one more radius-`R_s` layer
expands this to `sum_{r<=s} R_r` (ring distance never exceeds unwrapped
displacement). (ii) `W_R = 2N(sum_s R_s + tau) >= 2N(delta+tau) >= 2N(delta+1)`
since a non-identity map has `tau >= 1`. (iv) Since `Phi` is a uniform
translation-invariant map with dependence radius `delta`, the single window
layer `O = {-delta..delta}` with local rule `g(w) = (Phi(x))_0` for any
completion `x` of `w` (well-defined by the dependence condition) realises
`T_Phi` with `W_R = N(2 delta + 2) = 2N(delta+1)`; with (ii) equality follows.
(iii) `R_s <= R` gives `tau R >= sum_s R_s >= delta`. (v) same single layer;
`V_min = N * 1`. (vi) a layer of arity 1 is a one-bit Boolean function: either
constant (which forces the whole map constant) or a permutation, so a
non-constant non-permutation map has at least one layer with `a_s >= 2` and all
others `>= 1`, giving `sum a_s >= tau + 1` and `W_a = N(tau + sum a_s) >=
N(2 tau + 1)`. `square`

**Bounded exact certificates** (`dependence_theorem.certificates`, 0 failures):

| `N` | `T` cap | rule-T pairs | unique maps | min-depth histogram | `delta` histogram | single-layer radius-`delta` reconstructions |
|---|---|---|---|---|---|---|
| 3 | 3 | 768 | 256 | `{1:256}` | `{0:76, 1:692}` | 768/768 |
| 4 | 2 | 512 | 457 | `{1:256, 2:201}` | `{0:16, 1:264, 2:232}` | 512/512 |

Every rule-T pair satisfies `delta <= T`, `4NT >= 2N(delta+T)` and
`W_R_min`-attainment in the declared scan; the `N=3` unique-map count `256`
and the `N=4` histogram `{1:256, 2:201}` independently reproduce
`R17CA5-05`. **Honest triviality:** (v) shows that "minimal depth" as a
tensor functional without a range budget carries no information; only the
unit-radius depth `D_1`, the range-capped depth `D_R`, the radius-window wire
`W_R`, the actual-read wire `W_a` and the cut communication `X_A` have content.

---

## 4. Additive ring-CA exact bridge formulas (`R18CAB-03`)

For an additive presentation with transfer polynomial `p_C in GF(2)[Z_N]`:

```
delta(Phi_C) = rho(p_C) <= sum_s R_s ;
W_R(C) >= 2N(rho + tau) >= 2N(rho + 1) ;
W_R_min(T_P) = 0 for P = 1 (identity) and 2N(rho(P)+1) exactly for P != 1 ;
W_R_min over depth-tau presentations (tau >= 1) = 2N(rho(P)+tau) ;
tau * R(C) >= rho(P) ;
full-window contiguous arc A of size m, R_s <= min(m, N-m):
    X_A(C) = sum_s 2 R_s (R_s + 1) ;   V(C) X_A(C) >= 2N rho(rho+1) ;
D_1(T_P) = shortest word length of P in the semigroup S_N = <radius-one masks> ;
D_1(T_P) >= rho(P) with equality iff P is a product of rho(P) radius-one masks.
```

**Proof sketch.** `delta = rho` because output `i` depends on input `j` iff
`P[i,j] = 1`. Before reduction mod `S^N-1` a layer polynomial of radius `R_s`
is supported in `[-R_s, R_s]`; products are supported in
`[-sum R_s, sum R_s]`, and reduction mod `N` never increases signed distance,
giving `rho(p_C) <= sum R_s`. Then `W_R = 2N(sum R_s + tau)`, and a single
layer with `O` = signed support of `P` attains `2N(rho+1)` (padding with
zero-radius identity layers attains `2N(rho+tau)`). For a full-window contiguous arc of
size `m` with `O_s={-R_s..R_s}` and `R_s <= min(m, N-m)`, each signed offset `d = 1..R_s` contributes
exactly `4d` directed crossing reads, so the layer contributes
`sum_{d=1}^{R_s} 4d = 2R_s(R_s+1)`; Cauchy-Schwarz gives
`X_A >= 2( (sum R_s)^2/tau + sum R_s )` and hence
`V X_A = N tau X_A >= 2N rho (rho + tau) >= 2N rho(rho+1)`. Since a unit-radius
presentation is a product of radius-one masks, `tau >= rho(P)`; exact shortest
word BFS over `S_N` gives `D_1` or detects `P not in S_N` (`D_1 = infinity`).
`rev` maps radius-one masks to radius-one masks and `q^{-1}` of an invertible
radius-one mask is a power of `q`, so `S_N` is reversal-closed and its unit
subgroup is inversion-closed; the duality involution `rev o inv` therefore
preserves `S_N`. `square`

### 4.1 Exact certificates

* **Gram flat-spectrum certificates** (`additive_bridge.gram_flat_certificates`):
  `N=5` all canonical cuts with side `<= 3` (`175`) and `N=7` all with side
  `<= 2` (`105`) for both Rule-150 pair members: **280 cuts, 0 mismatches**
  (exact `rank_Q = 2^lambda`, `G^2 = 2^{N-lambda} G`, `trace = 2^N`).
* **Contiguous-cut formula**: 48 exact checks (`N in {5,7,8,10,11,13}`,
  `0 <= R <= min(m,N-m)`), **0 failures**.
* **Rule-150 families** (`N in {5,7,8,10,11,13}`): exhaustive `lambda` equality
  on all canonical cuts for `N=5` (511), `N=7` (8191), `N=8` (32767); 400
  deterministic LCG-sampled cuts for `N=10,11,13`; transfer identities
  `P^T * P^{d-T} = 1` and `P^d = 1`; **every row has `D_1 = T` and
  `W_R_min = 2N(rho+1)`** (exact, no cap):

| `N` | `d` | `T=1` `(rho, D_1, W_R_min)` | partner `T=d-1` `(rho, D_1, W_R_min)` |
|---|---|---|---|
| 5 | 3 | `(1, 1, 20)` | `(2, 2, 30)` |
| 7 | 7 | `(1, 1, 28)` | `(3, 6, 56)` |
| 8 | 4 | `(1, 1, 32)` | `(3, 3, 64)` |
| 10 | 6 | `(1, 1, 40)` | `(4, 5, 100)` |
| 11 | 31 | `(1, 1, 44)` | `(5, 30, 132)` |
| 13 | 21 | `(1, 1, 52)` | `(6, 20, 182)` |

* **Unit-radius reachability semigroup `S_N`** (exact BFS, `N <= 13`;
  `additive_bridge.unit_radius_reachability`):

| `N` | `|S_N|` | max word length | units | unreachable units | reversal-closed | inversion-closed | mixed duality pairs |
|---|---|---|---|---|---|---|---|
| 2 | 4 | 2 | 2 | 0 | yes | yes | 0 |
| 3 | 8 | 2 | 3 | 0 | yes | yes | 0 |
| 4 | 16 | 3 | 8 | 0 | yes | yes | 0 |
| 5 | 30 | 4 | 15 | 0 | yes | yes | 0 |
| 6 | 40 | 4 | 24 | 18 | yes | yes | 0 |
| 7 | 98 | 9 | 49 | 0 | yes | yes | 0 |
| 8 | 112 | 7 | 128 | 96 | yes | yes | 0 |
| 9 | 198 | 11 | 189 | 180 | yes | yes | 0 |
| 10 | 240 | 10 | 480 | 420 | yes | yes | 0 |
| 11 | 682 | 35 | 1023 | 682 | yes | yes | 0 |
| 12 | 292 | 9 | 1536 | 1524 | yes | yes | 0 |
| 13 | 1092 | 26 | 4095 | 3822 | yes | yes | 0 |

**Consequence (honest negative).** Unit-radius realizability is a strong
restriction: e.g. on `Z_8` only 32 of 128 invertible masks are unit-radius
reachable (96 have `D_1 = infinity`), while `W_R_min = 2N(rho+1)` remains
finite for every mask. No matched-spectrum pair is mixed (duality preserves
`S_N`), so the `D_1` gap on a fiber is either finite for both members or
`infinity` for both.

---

## 5. All-`m` analytic asymptotic separation (`R18CAB-04`)

**Theorem.** Let `N = 2^m`, `m >= 3`, `P = 1 + S + S^{-1}` (Rule 150) in
`GF(2)[Z_N]`, `U = sum_{k=0}^{N-1} S^k`, and `R_j = sum_{0<=k<N, k = j mod 3} S^k`.
Then:

```
(a) ord(P) = d = N/2 = 2^{m-1} ;
(b) P^{-1} = U + R_j  with j = 2 if m is even and j = 1 if m is odd ;
(c) rho(P) = 1,  rho(P^{-1}) = N/2 - 1 = d - 1 ;
(d) rho(P^T) = T  for 1 <= T <= d - 1 ;
(e) B(T_P) = B(T_{P^{-1}}) on all 2^{2N}-2 labelled cuts, T_P != T_{P^{-1}} ;
(f) D_1(T_P) = 1, D_1(T_{P^{-1}}) = d - 1 (exact) ;
    W_R_min = 4N vs N^2 (ratio exactly N/4 -> infinity) ;
    tau*R = 1 vs N/2 - 1 ;  V*X_A lower-bound (full-window contiguous-arc presentations only) 4N vs N^2(N/2 - 1) (sparse-offset counterexamples audit D2).
```

**Proof.** (a) char-2 Frobenius:
`P^{2^{m-1}} = 1 + S^{2^{m-1}} + S^{-2^{m-1}} = 1` because
`2^{m-1} = -2^{m-1} mod 2^m`; `P^{2^{m-2}} = 1 + S^{2^{m-2}} + S^{3*2^{m-2}}`
has three distinct monomials for `m >= 3`, so the order is exactly `2^{m-1}`.
(b) verified by residue-class multiplication: `N mod 3 = 1` (`m` even) or `2`
(`m` odd); in both cases `P(U + R_j) = 1`. (c) `N/2 mod 3` is `2` for `m` even
(excluded from support because `j = 2`) and `1` for `m` odd (excluded because
`j = 1`), while `N/2 - 1` is in the support, so `rho(U + R_j) = N/2 - 1`.
(d) the unwrapped support of `(1+S+S^{-1})^T` is in `[-T,T]` and contains
`+T` with coefficient 1; for `T <= N/2 - 1 < N/2` the signed radius is `T`.
(e) `P` is symmetric, so `P^T = P`; code duality gives
`B(T_P) = B(T_{rev(P^{-1})}) = B(T_{P^{-1}})` (proved in §6); distinctness from
`P^2 != 1` since `d >= 4`. (f) `D_1 >= rho` (R18CAB-03) and the explicit
realisations `P^1 = P`, `P^{d-1} = P^{-1}` give `D_1(P) <= 1`,
`D_1(P^{-1}) <= d-1`, hence equality; `W_R_min = 2N(rho+1)` gives
`4N` vs `2N(N/2) = N^2`; `V*X_A` from R18CAB-03(iv) for full-window contiguous-arc presentations (sparse-offset counterexamples audit D2). `square`

**Exact certificate rows** (`asymptotic_separation.rows`, 0 failures):

| `m` | `N` | `d` | `rho(P^{-1})` | `W_A` | `W_B` | `W_B/W_A` | `D_1` pair | spectrum |
|---|---|---|---|---|---|---|---|---|
| 3 | 8 | 4 | 3 | 32 | 64 | 2 | `(1, 3)` | exhaustive all 65536 labelled cuts (32767 canonical pairs), 0 mismatches |
| 4 | 16 | 8 | 7 | 64 | 256 | 4 | `(1, 7)` | analytic duality + transfer identity |
| 5 | 32 | 16 | 15 | 128 | 1024 | 8 | `(1, 15)` | analytic duality + transfer identity |
| 6 | 64 | 32 | 31 | 256 | 4096 | 16 | `(1, 31)` | analytic duality + transfer identity |
| 7 | 128 | 64 | 63 | 512 | 16384 | 32 | `(1, 63)` | analytic duality + transfer identity |

For each row: `P^d = 1`, `P^{d/2} != 1`, `P * P^{-1} = 1`, the residue-class
inverse formula holds bitwise, `rho(P^T) = T` for all `1 <= T <= d-1`, and
`T_P != T_{P^{-1}}`. **No finite catalogue is used as an asymptotic proof**:
the all-`m` statements (a)-(f) are proved above; the table is a certificate
over `m = 3..7`.

---

## 6. Static-spectrum fiber / bridge-envelope theorem (`R18CAB-05`)

**Setting.** In the additive ring-CA class the boundary tensor is the graph
tensor `T_P` of the graph code `C_P = {(x, Px)}` of a circulant transfer matrix
`P`, and `rank_A(T_P) = 2^{lambda_P(A)}` with
`lambda_P(A) = r_P(A) + r_P(A^c) - N` (flat spectrum, inherited theorem; the
280 Gram certificates of §4 re-certify it here). Hence `B(T_P)` is determined
by the labelled function `lambda_P` and conversely.

**Duality theorem.** For any invertible `P`, `C_P^perp = C_{(P^T)^{-1}}` and
`lambda_{C^perp} = lambda_C` pointwise:
`r_{C^perp}(A) = |A| - k + r_C(A^c)` and hence
`lambda_{C^perp}(A) = r(A) + r(A^c) - k = lambda_C(A)`. For a circulant `P`,
`(P^T)^{-1} = rev(P^{-1})`, so

```
B(T_P) = B(T_{P^T}) = B(T_{rev(P^{-1})})     (pointwise on all labelled cuts).
```

**Fiber census** (`fiber_bridge.census`, exhaustive over all `2^N` circulant
matrices, `N = 2..7`; canonical cuts of all `2N` legs):

| `N` | matrices | classes | class-size histogram | size-2 pairs | all duality? | max `Delta_rho` | max `Delta_D1` | max `Delta_W` |
|---|---|---|---|---|---|---|---|---|
| 2 | 4 | 4 | `{1:4}` | 0 | – | 0 | 0 | 0 |
| 3 | 8 | 8 | `{1:8}` | 0 | – | 0 | 0 | 0 |
| 4 | 16 | 16 | `{1:16}` | 0 | – | 0 | 0 | 0 |
| 5 | 32 | 27 | `{1:22, 2:5}` | 5 | yes | 1 | 1 | 10 |
| 6 | 64 | 58 | `{1:52, 2:6}` | 6 | yes | 1 | `D_1=inf` both | 12 |
| 7 | 128 | 107 | `{1:86, 2:21}` | 21 | yes | 2 | 5 | 28 |

* Every size-2 fiber is exactly `{P, rev(P^{-1})}` (0 non-duality pairs).
* Every permutation mask `S^s` has a singleton fiber.
* `Delta_W = 2N Delta_rho` exactly (because `W_R_min = 2N(rho+1)`).
* **`Delta_D1` is an independent coordinate and need not equal `Delta_rho`**:
  e.g. `N=5` pair `{11,28}` has `rho = (2,2)` but `D_1 = (4,3)`; `N=7` pair
  `{14,110}` has `rho = (3,3)` but `D_1 = (3,8)`; `N=7` pair `{67,91}` is Rule
  150 vs its dual: `rho = (1,3)`, `D_1 = (1,6)`, `Delta_W = 28`.
* **All six `N=6` duality pairs have both members unit-radius unreachable**
  (`D_1 = infinity` for both: `S_6` contains only shifts among units), yet
  their `W_R_min` gaps are exact (`12` for four pairs; `0` for two).
* **Composition closure and subadditivity**: 249 pair checks
  (`N=3`: 9, `N=5`: 120, `N=7`: 120): `rev((PQ)^{-1}) = rev(P^{-1})rev(Q^{-1})`,
  `rho(PQ) <= rho(P)+rho(Q)`, `W_R_min(PQ) <= W_R_min(P)+W_R_min(Q)` —
  **0 failures**.
* Asymptotic gap: on the `N = 2^m` family `Delta_rho = N/2 - 2 -> infinity`,
  `Delta_D1 = N/2 - 2`, `Delta_W = N(N-4)`.

**Scope.** The fiber classification is exhaustive only for `N <= 7`; general
`N` is conjectural (inherited `R17CA-16(i)`), beyond the analytic `N=2^m` and
permutation families.

---

## 7. No-gos and the reversible class

### 7.1 No-go 1: cut-determined / `B`-factorizable class (`R18CAB-06`)

Let `F` factor through the labelled connectivity profile (this includes every
`F = f(B(T))`, every nonnegative linear price `sum_A a_A lambda_T(A)`, and
every CVZ quantum functional on additive tensors, since the spectrum is flat
and `E_theta = sum theta(b) lambda(b)`). Then `F(T_A) = F(T_B)` on every
complete-spectrum-matched pair, while the causal coordinates of R18CAB-04
differ. For any estimator `g(F(T))` of a coordinate `c`:

```
|c(T_A) - g(F(T_A))| + |c(T_B) - g(F(T_B))| >= |c(T_A) - c(T_B)| = Delta_c,
```

so the worst-case error on the pair is at least `Delta_c/2`:

| `N` | `Delta_D1` | error bound `D_1` | `Delta_W_R` | error bound `W_R` | `Delta_{V X}` lower |
|---|---|---|---|---|---|
| 8 | 2 | 1 | 32 | 16 | 160 |
| 16 | 6 | 3 | 192 | 96 | 1728 |
| 32 | 14 | 7 | 896 | 448 | 15232 |
| 64 | 30 | 15 | 3840 | 1920 | 126720 |
| 128 | 62 | 31 | 15872 | 7936 | 1031680 |

No cut-determined proxy has finite worst-case error on the additive ring-CA
class.

**Affine-coset separation (all `N >= 2`).** The identity tensor `T_id` and the
output-complement coset `T_{x -> x+1}` have `B(T_id) = B(T_{x -> x+1})` (K9:
bit-flip on every `y_i` leg is a local permutation), while `T_id` has the
depth-0 cost-0 presentation (`V_min = W_R_min = 0`) and any presentation of the
complement tensor has `tau >= 1`, `arity >= 1`, so `W_R >= 2N`, `V >= N`,
attained by the radius-0 complement layer (`tau=1, R=0, a=1, W_R=W_a=2N`).
Certificates: all 16 affine radius-one rules at `N=3` match their linear parts
on all 31 canonical cuts (496 exact characteristic-polynomial comparisons, 0
mismatches); identity vs complement B-difference 0 on 7..136 cuts for
`N=2..8`; `Delta_W = 2N = 4..16`.

### 7.2 No-go 2: unlabeled / leg-permutation transport class (`R18CAB-07`)

Exact char-2 Frobenius identity (`P_90 = S + S^{-1}`, `P_102 = I + S^{-1}`):

```
P_90^{2^k} = S^{2^k} + S^{-2^k} = S^{2^k} P_102^{2^{k+1}} ,
T_{90,N,2^k}[x,y] = T_{102,N,2^{k+1}}[x, y'] ,   y'_j = y_{j + 2^k}.
```

The two tensors are related by an output-leg permutation, so every
leg-permutation-invariant functional (unlabeled spectra, frame-orbit data) is
equal on them, while in the regime `4 * 2^k <= N`:

```
rho(T_{90,N,2^k}) = 2^k = D_1 ,   rho(T_{102,N,2^{k+1}}) = 2^{k+1} = D_1 ,
```

so the exact unit-radius depths differ by the factor 2. Certificates (`N=8..13`,
`k=0,1`; 12 rows, 0 failures): matrix identity holds, unlabeled `lambda`
multisets equal on all sampled cuts (side `<= 3`), the labelled profiles differ
on 32..52 of those cuts, and `rho = D_1` equals `1 vs 2` (`k=0`) and `2 vs 4`
(`k=1`). Since labelled-matched pairs are trivially matched by unlabeled
functionals, the same no-go applies to the whole R18CAB-04 family. Presentation
transport (ring dihedral relabeling) leaves all cost coordinates invariant by
K8: no separation can come from transport, only from structural resources.

### 7.3 Permutation-shift subclass: exact bridge, zero gap (`R18CAB-08` corrected)

For a permutation transfer matrix `P = S^s`, `rev(P^{-1}) = S^s = P`, so the
duality partner is `P` itself and the `B`-fiber is the singleton `{S^s}`. The
labelled profile determines `s`; exact certificates: pairwise distinct
profiles for all `N` shifts on 511 (`N=5`), 8191 (`N=7`), 32767 (`N=8`)
canonical cuts, with an explicit distinguishing cut recorded. Costs:
`D_1(T_{S^s}) = rho(S^s) = min(s, N-s)` exactly (BFS; `s=0` gives 0) and
`W_R_min = 0` for `s=0` (identity tensor) and `2N(rho+1)` for `s != 0`. Hence
inside the **permutation-shift subclass** the static-to-causal bridge has
**gap 0** and no two distinct shifts are matched. **Historical correction:**
the earlier claim that the entire reversible linear class has zero gap was
refuted by audit D1 exact counterexamples (N=8 Rule-150 mask 131/inverse 109:
identical complete spectra, `D_1=1 vs 3`, `W_R_min=32 vs 64`; N=5 masks
19/13: `D_1=1 vs 2`, `W_R_min=20 vs 30`). General reversible linear circulant
CA are not zero-gap.

---

## 8. Partitioned / blocked CA tradeoff (`R18CAB-09`)

**Frobenius decoupling theorem.** For every linear radius-one rule `R` on
`N = 2^k m`:

```
P_R^{2^k} = sum_{o in supp(p_R)} S^{2^k o} ;
T_{R,N,2^k} = tensor_{a=0}^{2^k-1} T_{R_dec,m,1}
    under x_{a + 2^k b} <-> (a,b),  y_{a + 2^k b} <-> (a,b),
where (p_{R_dec})_d = parity of #{o in supp(p_R) : o = d mod m} .
```

Certificates: 32 checks (`N in {4,6,8}`, `k=1,2`, the 8 linear radius-one
masks including the zero map): matrix Frobenius identity and all-input tensor
factorization hold, **0 failures**.

**Rule-150 three-presentation tradeoff** (`m >= 3`, `q = 2^k`, `N = q m`; `m=2`
is degenerate because `P_150^{N/2} = 1`): the same tensor `T_{150,N,q}` has

| presentation | `tau` | `R` | arity | `V` | `W_R` | `W_a` | `p` |
|---|---|---|---|---|---|---|---|
| P1 connected unit-radius | `q` | 1 | 3 | `Nq` | `4Nq` | `4Nq` | 1 |
| P2 blocked/partitioned (offsets `{0,+-q}`) | 1 | `q` | 3 | `N` | `2N(q+1)` | `4N` | `q` |
| P3 direct window (offsets `-q..q`) | 1 | `q` | `2q+1` | `N` | `2N(q+1)` | `N(2q+2)` | 1 |

Exact coordinate-wise minima: `D_1 = q`, `V_min = N`,
`W_R_min = 2N(q+1)`, `W_a_min = 4N`, attained by different presentations (not
simultaneously). Certificates `(N,k) = (6,1),(10,1),(12,1),(12,2)`:
P2 and P3 realise the same tensor on all `2^N` inputs; `p = q` exactly for P2;
12 `W_a >= N(2 tau+1)` checks pass. Why `W_a_min = 4N`: a single layer must
read at least the 3 distinct dependent offsets `{0, +-q}` (arity `>= 3`), and
any `tau >= 2` presentation has `W_a >= N(2 tau+1) >= 5N` by R18CAB-02(vi).
This is a **range / read-set / patch-count tradeoff inside class U**, not a
separation of models.

---

## 9. Transducer / sequential streaming-state positive bridge (`R18CAB-10`)

For a sequential exact realization of `T` with a `q`-state register cut after
each prefix `S_k` of a cell ordering `pi`, the Schmidt-rank bound gives
`q >= rank_{A(prefix_k)}(T) = 2^{lambda_T(A(prefix_k))}` with
`A(S) = {x_i : i in S} union {y_i : i in S}`. The canonical exact left-nested
row-space contraction attains `q = 2^{lambda}` simultaneously at all cuts.
Hence

```
minimal state dimension = 2^{M_stream(T)},
M_stream(T) = min_pi max_k lambda_T(A(prefix_k)) ,
```

which depends only on the party-regrouped labelled spectrum, hence on `B(T)`:
a **positive exact bridge with gap 0**.

Certificates:

* 15/15 exact prefix-rank certificates at `N=5` cell subsets of side `<= 2`
  (`rank_Q` of the Gram flattening `= 2^{lambda}`, 0 failures).
* Exact subset-DP `M_stream` for every circulant matrix `N <= 7` and for the
  Rule-150 pairs at `N=5,7,8,10,11,13`: both members of every Rule-150 pair
  have the same `M_stream` (as forced by `B`-equality), e.g. `N=5`: `4` vs
  `4` with `sum_stream_min = 12`; `N=7`: `4` vs `4` with `sum = 20`; `N=11`:
  `4` vs `4` with `sum = 36`; `N=13`: `4` vs `4` with `sum = 44`.
* **Strict coarsening:** `N=5` Rule 150 has `M_stream = 4` while the maximum
  over all labelled leg cuts is `5`; `N=7` Rule 150 has `M_stream = 4` while
  the max labelled leg cut is `7`. More strongly, the shift `S` at `N=7` has
  `M_stream = 2` while its maximum over *cell* cuts is `6` (the best cell
  ordering strictly beats the worst cell cut: matroid-pathwidth phenomenon) and
  its max over all leg cuts is `7`. Across the census, `M_stream <` max
  cell-cut `lambda` in 8, 47, 91 fibers at `N=5,6,7` and `<` max all-leg
  `lambda` in 25, 51, 105 fibers.

**Scope.** This is a bridge for the state/memory coordinate only; delay, depth
and wire of a streaming transducer are not `B`-determined.

---

## 10. Composition and repeated-execution cost theory (`R18CAB-11`)

* Exact composition laws of §2.2 (additive `tau, V, G, W_R, W_a, X_A`; `R` max;
  subadditive `delta, rho`).
* **Closure of matched-spectrum pairs under composition**: in the commutative
  ring `GF(2)[Z_N]`, `rev((PQ)^{-1}) = rev(P^{-1}) rev(Q^{-1})`; certified on
  249 pairs (`N=3,5,7`) with 0 closure failures and 0 `rho`/`W_R`
  subadditivity failures.
* Tensor-level coordinates `D_1, W_R_min, W_a_min, V_min` are subadditive
  under sequential composition (exact `N=5` example: `tau`, `V`, `W_R`, `W_a`,
  `X_A` additive; transfer `P^2`).
* **Repeated execution on the `N = 2^m` Rule-150 family**: for
  `1 <= T <= d-1`:

```
rho(P^T) = T ,   D_1(T_{150,N,T}) = T ,   W_R_min = 2N(T+1) ,   V_min = N ,
B(T_{150,N,T}) = B(T_{150,N,d-T})       (static folding) .
```

Certificates `m=3..6`: every `T` row has `D_1 = T`, `rho = T`,
`W_R_min = 2N(T+1)`; exhaustive static folding at `N=8` (0 mismatches on all
32767 canonical cuts for all `T`). The causal cost vector grows **linearly in
`T`** while the static profile depends only on `min(T, d-T)`; the maximal fold
gap is `T = 1` vs `d-1`, with `D_1` ratio `d-1 -> infinity` and `W_R` ratio
exactly `N/4 -> infinity`.

---

## 11. Obstruction and gap register (`R18CAB-12`)

* **O1 (no-go, scoped).** Cut-determined / `B`-factorizable functionals cannot
  distinguish the R18CAB-04 pairs; estimator error `>= Delta_c/2`, unbounded.
* **O2 (no-go, scoped).** Leg-permutation-invariant (unlabeled/transport)
  functionals cannot distinguish the exact factor-2 frame-depth pair.
* **O3 (proved negative, corrected scope).** Permutation-shift `B`-fibers are
  singletons; `Delta = 0`; no separation in the permutation-shift subclass.
  The historical claim for all reversible linear circulant CA is refuted by
  audit D1 counterexamples (N=8 masks 131/109; N=5 masks 19/13).
* **O4 (scope warning).** Depth without a range budget is trivial (`= 1` for
  every non-identity uniform CA tensor); use `D_1`, `D_R`, `W_R`, `W_a`, `X_A`.
* **O5 (scope warning).** Cost is presentation-dependent (partitioned
  tradeoff); coordinate-wise minima are not simultaneously attained; tensor
  cost vectors must be read as coordinate-wise minima or Pareto data.
* **O6 (honest gap).** General-`N` circulant `lambda`-fiber rigidity (size `<=
  2`, duality) is open beyond the `N=2^m` and permutation families.
* **O7 (honest gap).** Nonlinear matched-spectrum causal separations are not
  delivered beyond the affine identity/complement coset: at `N=3, T=1` the
  72 classes `{2:16, 4:56}` (independently reproduced) contain exactly **one**
  class with differing causal coordinates, namely `{51, 204}` (identity vs
  complement: `D_1 = 0 vs 1`, `W_R_min = 0 vs 6`, `delta = 0 vs 0`); all other
  matched pairs have equal `(delta, D_1, W_R_min)`; `N=4, T<=2` has no
  cross-depth matched complete spectrum (inherited, re-checked).
* **O8 (scope / conditional).** Everything is about the declared uniform CA /
  transducer model on a periodic ring with exact integer costs; no geometric
  price, no physical spacetime, no quantum statement; `D_R >= ceil(delta/R)` is
  not known to be tight for general Boolean CA.

Open questions: general-`N` fiber rigidity and `Delta_rho(N)`; non-cut-determined
static invariants separating matched-spectrum CA pairs; nonlinear matched pairs
at `N >= 5` or deeper; nonlinear reversible rules; tightness of `D_R`; 2D /
Cayley-graph analogues.

---

## 12. Provenance and novelty audit

Full records in `data/results.json["provenance"]`; read-only sibling notes are
hashed (as text) in `provenance_sha256`.

* Startup `web_search` id `my0ruedlhsbhyo`; novelty searches `my0rvmbik4mqrw`,
  `my0rva4n4jvfc7`. No consulted source reports the exact fiber/gap bridge
  formulas, the all-`m` `N=2^m` Rule-150 separation with `W_R_min = N^2`, or
  the universal `W_R_min(T_Phi) = 2N(delta+1)` theorem. No priority claim beyond
  "not found in the consulted sources".
* **Martin, Odlyzko, Wolfram (1984)**, "Algebraic properties of cellular
  automata", Comm. Math. Phys. 93(2) 219-258, DOI `10.1007/BF01223745`
  (search id `my0rv083nfkp7s`): background for the polynomial representation of
  finite additive CA on a periodic ring and the multiplicative-order view of
  the period. Caveat: publisher page / PDF not fetched (paywall; the 20+ MB
  Wolfram CDN PDF exceeded the fetch size limit); metadata/abstract level only,
  no theorem number quoted, no result depends on it.
* **Hedlund (1969)**, "Endomorphisms and automorphisms of the shift dynamical
  system", Math. Systems Theory 3, 320-375 (MaRDI review fetched, response id
  `my0rve8ohw739e`; search id `my0rva4n4jvfc7`): Curtis-Hedlund-Lyndon theorem
  (shift-commuting continuous maps = finite-neighbourhood block maps;
  automorphisms have finite local rules) — cited for the finite-propagation /
  reversibility convention only.
* **Morita, Harao (1989)**, IEICE Trans. E-72(6) 758-762 (search id
  `my0rupopjogn53`; direct fetch HTTP 405): background on partitioned CA as the
  standard reversible-CA device. Not used for any claim.
* **Morita, Imai (2001)**, RAIRO ITA 35(3) 239-258 (Numdam page fetched,
  response id `my0ruwl9k43jzm`): number-conserving reversible partitioned CA;
  background only.
* **Kashyap (2007)**, arXiv:0705.1384v1 (abstract fetched, response id
  `my0rui9hj7ciu7`): minimum trellis state complexity = matroid pathwidth,
  NP-hard — background for `M_stream`; no hardness claim made here.
* **Piroli, Cirac (2020)**, arXiv:2007.15371v3, PRL 125 190402, DOI
  `10.1103/PhysRevLett.125.190402` (abstract fetched, response id
  `my0rusflacrmn5`): tensor-network perspective on CA spacetime — background
  only; this lane is entirely classical and makes no quantum/physics claim.
* Internal precursors are cited as text, never imported: `round17_ca`
  (`R17CA-01/02/04/05/06/07/08/14/15`), `round17_ca_level5`
  (`R17CA5-01/02/03/04/05`), `round17_inverse` (Theorems 1, 3, 6, 7, 11),
  `round17_regular` (`R17REG-09`), `round16_ca_lab` (ring conventions).
  Independent reproductions: flat spectrum certificates; Rule-150 depth/cost
  tables; `N=3` nonlinear histogram `{2:16,4:56}`; `N=4` min-depth histogram
  `{1:256,2:201}` and 457 unique maps.

---

## 13. Reproduction

```
python3 -m experiments.round18_ca_bridge.run_all     # writes data/results.json (~16 s)
python3 -m pytest -q tests/test_round18_ca_bridge.py # exact assertions
```

`manifest.json` records `lane`, `owner`, `round`, `prefix`, `command`,
`test_command`, `caps`, `theorem_index`, `results_file`,
`results_sha256`, `results_bytes` and `source_sha256` over every owned file
plus the test. Deterministic reruns reproduce `data/results.json` byte for
byte; `results.json` contains no floating-point values.
