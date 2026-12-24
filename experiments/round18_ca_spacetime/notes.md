# Round-18 lane `ca_spacetime` — extensive causal realization-cost separation for matched complete boundary spectra

Owner: `round18-ca-spacetime` (claim prefix `R18CA-`). Owned paths:
`experiments/round18_ca_spacetime/`, `tests/test_round18_ca_spacetime.py`.
Runner: `python3 -m experiments.round18_ca_spacetime.run_all`.
Test: `python3 -m pytest -q tests/test_round18_ca_spacetime.py`.

All central arithmetic is exact: Python integers, GF(2) bit-mask cyclic
polynomials, exact rational Gaussian elimination (`fractions.Fraction`), exact
integer characteristic polynomials (Faddeev-LeVerrier over `Z`), and exact BFS
in finite unit groups. **No floating point, no randomness, no wall clock, no
sibling-lane import.** Bounded scans certify finite caps only; every all-`n`
statement is proved analytically. Status labels: **proved**, **independently
reproduced**, **numerically supported**, **conjectural**, **refuted**.

Startup web search response ids: `my0rrwuu8istqy`, `my0rs0n5scrtxh`.
Follow-up searches: `my0rsfgect3x5f`, `my0rwsni875jxe`, `my0rww7yuicaq9`.
Primary source fetches: `my0rslyprs3506` (HSMR2019 PDF), `my0rx0vhuiak7n`
(Piroli–Cirac v3), `my0rs3jb7gpyy5` (Shi–Duan–Vidal v2),
`my0rsi9tvygysn` (Wolfram NKS inverse-rule note), `my0rs3droq5ixb` (Piroli v3
earlier response).

---

## 0. What is new relative to Round-17 `ca`, `ca_level5` and `inverse`

`round17_ca` proved that additive ring-CA boundary tensors have flat complete
labeled spectra determined by the matroid connectivity `lambda`, that code
duality gives matched-spectrum pairs, and that Rule-150 pairs have different
minimal radius-one depth (`T` vs `d(N)-T`). `round17_ca_level5` proved (for
additive presentations) the support-spread/wire bound `rho(p_C) <= sum R_s` and
`Wire >= 2N(rho+tau)`, gave exact finite Rule-150 resource tables with caps
`tau<=16`, and proved no `B`-factorizable causal bridge. `round17_inverse`
proved tree-geometry exactness and cut-LP bounds.

This lane adds a genuinely **extensive** (all-`n`, linear-in-`n`) causal
separation and a sharp bridge/no-go pair:

1. **All-`n` closed-form inverse support radius (R18CA-02).** For every
   `n >= 4` with `3` not dividing `n`, the Rule-150 inverse on the `n`-ring is
   `P_n^{-1}=D_k(S^3)` (`n=3k+r`, `r in {1,2}`) with support exactly
   `{e in [0,n-1] : e mod 3 in {0, n mod 3}}` and exact signed support radius
   `rho(P_n^{-1}) = floor((n-1)/2)`, while `rho(P_n)=1`. The closed form matches
   HSMR2019 Theorem 4; the exact support-radius theorem and its causal
   consequences are proved here self-containedly.
2. **All-`n` matched complete labeled spectra (R18CA-03)** for the distinct
   pair `T_{P_n}`, `T_{P_n^{-1}}` (code duality + flat spectrum lemma, all
   `2^{2n}-2` labeled cuts).
3. **Dependency-cone bridge for ALL deterministic presentations (R18CA-04)**,
   not only additive ones: any deterministic layered presentation of a graph
   tensor `T_P` (additive or nonlinear local rules) satisfies
   `sum_s R_s >= rho(P)`, hence lower bounds on causal area, range-capped depth,
   communication volume, etc. This extends R17CA5-01 from additive Laurent
   support to arbitrary Boolean layers via causal-cone containment.
4. **Exact causal-cost identification and extensive separation (R18CA-05):**
   `A_min(T_P) := min_C max_s R_s * tau(C) = rho(P)` exactly, minimum one-layer
   radius `= rho(P)`, and `Omega_min(T_P) = n(2rho(P)+1) for P!=1 (Omega_min(T_1)=0)` exactly. For the
   matched pair, causal area is `1` vs `floor((n-1)/2)`, minimum one-layer
   radius `1` vs `floor((n-1)/2)`, range-capped depth lower bound
   `ceil(floor((n-1)/2)/R0)` vs `1`, and communication volume `3n` vs
   `n(2floor((n-1)/2)+1)`; all ratios diverge as `n` grows.
5. **Quantitative spectral-blindness no-go (R18CA-06):** any function of the
   complete labeled boundary spectrum agrees on the pair; sharp statements on
   what spectral lower/upper bounds can certify are proved.
6. **Exact bounded certificates**, including exhaustive cuts at `n=5,7`,
   exact Gram/charpoly spots, and exact BFS additive radius-one depths extending
   beyond the Round-17 `tau<=16` cap (e.g. `n=11` depth `30`, `n=13` depth
   `20`), with all-deterministic minimum depth pinned exactly to `rho` for
   `n in {5,8,16,32,64}`.

**Honest central limits.** Without a range cap, spacetime volume `n*tau` and
peak interlayer memory tie (both attained at depth 1). The exact BFS depths are
exact within additive GF(2)-linear radius-one layers; nonlinear layers might be
shorter than the additive BFS value (never below `rho`). No geometric-price
separator is delivered, and no quantum/SR/physics claim is made.

---

## 1. Declared model G and exact conventions

Machine-readable in `data/results.json["conventions"]`.

| axiom | declaration |
|---|---|
| G1 | periodic ring `Z_n` of `n >= 2` binary cells; indices mod `n` |
| G2 | presentation `C=(n; R_0,...,R_{tau-1}; f_0,...,f_{tau-1})`, `tau >= 0` synchronous layers, each `f_s` a deterministic Boolean map on the circular interval `{i-R_s,...,i+R_s} mod n` applied translation-invariantly; `0 <= R_s <= floor(n/2)` |
| G3 | `T(C) = sum_{x in {0,1}^n} |x>_{x_0..x_{n-1}} tensor |Phi_C(x)>_{y_0..y_{n-1}}`, amplitudes `1` over `Q`, `Phi_C = f_{tau-1} o ... o f_0`; `tau=0` is the identity map |
| G4 | graph tensor `T_P` for `P in M_n(F_2)` is `T(C)` for `Phi(x)=Px`; graph code `C_P={(x,Px)}`; circulant `P` corresponds to a GF(2)-linear ring CA polynomial in `R_n=GF(2)[S]/(S^n-1)` |
| G5 | exact integer costs: depth `tau`; max radius `R(C)=max_s R_s`; radius sum `Sigma(C)=sum_s R_s`; causal area `A(C)=R(C)*tau`; communication volume `Omega(C)=n*sum_s(2R_s+1)=n*(2Sigma+tau)`; spacetime volume `V(C)=n*tau`; peak interlayer memory `M_peak(C)=n` if `tau>=2` else `0`; cumulative interlayer storage `M_cum(C)=n*max(tau-1,0)` |
| G6 | minima over declared deterministic presentations: `A_min(T)`, `Omega_min(T)`, one-layer minimum radius `min{R(C): tau(C)=1}`, `D_R0(T)=min{tau(C): R(C)<=R0}`; additive/nonlinear scope qualified per theorem |
| G7 | boundary legs labeled `x_0..x_{n-1}, y_0..y_{n-1}`; dihedral cell relabeling and simultaneous cyclic shift transport presentations and costs; `B(T)` is the labeled family over all nonempty proper subsets, invariant under complement |

Fields: GF(2) for rules/codes, `Q` for amplitudes/spectra. Rule-150 polynomial:
`P_n = 1 + S + S^{-1}` (bits `0,1,n-1`), circulant row `i` bit `j` iff bit
`(j-i) mod n` is set. `3` does not divide `n` is necessary and sufficient for
`P_n` to be invertible (gcd of `1+S+S^2` with `S^n-1`).

Definitions:

* `lambda_C(A)=r_C(A)+r_C(A^c)-r_C(E)` for a binary linear code `C <= GF(2)^E`;
* `B(T)` = for every nonempty proper labeled subset `A` of the `2n` legs, the
  exact eigenvalue multiset of `rho_A(T)=Tr_{A^c}|T><T|/<T,T>`, including zeros
  and multiplicities; `<T,T>=2^n` for a graph tensor;
* `rho(p)=max_e min(e,n-e)` over support exponents of circulant polynomial
  `p` (`0` for the identity); equals the causal dependency radius `dep(P)` of
  `T_P` (max circular distance between output `i` and input `j` with `P_{ij}=1`).

Declared caps (`data/results.json["conventions"]["caps"]`): rho formula
`4 <= n <= 60` (`3∤n`); exhaustive cuts `n in {5,7}`; small-side sampled cuts
`n in {8,10,11,13,14,16}` (`min(|A|,2n-|A|)<=2`); Gram spots `n in {5,7}`
(small side `<=2` plus 6 cuts of side `3` per `n`, 172 cuts total); exact BFS
`n in {5,7,8,10,11,13,14,16,17,20,31,32,64}`; resource table `n` in
`{5,7,8,10,11,13,14,16,32,64}`.

---

## 2. Theorem R18CA-02 (proved, all `n`): closed-form Rule-150 inverse, support, causal radius

**Statement.** Let `n >= 4`, `3` not dividing `n`, `n = 3k + r` with
`r in {1,2}`, and `P_n = 1 + S + S^{-1} in R_n = GF(2)[S]/(S^n-1)`. Then:

```
(i)   P_n is a unit and  P_n^{-1} = D_k(S^3) = 1 + sum_{i=1}^k (S^{3i} + S^{-3i}) ;
(ii)  supp(P_n^{-1}) = { e in [0,n-1] : e mod 3 in {0, n mod 3} }, of size 2k+1 ;
(iii) rho(P_n) = 1 and  rho(P_n^{-1}) = floor((n-1)/2) ;
(iv)  P_n != P_n^{-1} for n >= 5;  P_4 = P_4^{-1} (self-inverse, rho = 1).
```

**Proof.** (i) Put `A = D_k(S^3) = sum_{i=-k}^{k} S^{3i}`. Then in `R_n`:

```
P_n A = (1 + S + S^{-1}) sum_{i=-k}^{k} S^{3i}
      = sum_{i=-k}^{k} (S^{3i-1} + S^{3i} + S^{3i+1})
      = sum_{j=-(3k+1)}^{3k+1} S^j ,
```

because the three-term blocks `{3i-1,3i,3i+1}` are pairwise consecutive and
each exponent appears exactly once. If `n = 3k+1`, the exponent range is
`[-n,n]`: modulo `n`, residue `0` occurs three times (`-n,0,n`) and every
other residue twice (`j` and `j±n`), so the sum is `S^0=1` in characteristic
2. If `n = 3k+2`, the range is `[-(n-1),n-1]`: residue `0` occurs once and every
other residue twice, again giving `1`. Hence `P_n A = 1`: `A` is the inverse and
`P_n` is a unit. (This is exactly HSMR2019 Theorem 4, `D_k(x^3)`.)

(ii) The exponents `3i` (`1<=i<=k`) lie in `[3,3k]`, are distinct and
`≡0 mod 3`; the exponents `-3i mod n = n-3i` lie in `[n-3k,n-3]` and
`≡ n mod 3`. Since `3` does not divide `n`, these two residue classes are
disjoint and neither equals `0`; hence all `2k+1` coefficients are `1` and the
support is exactly the stated residue set.

(iii) `P_n` has support `{0,1,n-1}`, so `rho(P_n)=1`. For `Q=P_n^{-1}` let
`E={e in [0,n-1] : e ≡ 0 or n (mod 3)}`. All `e in E` have
`min(e,n-e) <= floor(n/2)`. If `n` is odd then `floor(n/2)=floor((n-1)/2)`. If
`n=2m` is even, `min(e,n-e)=m` only at the antipode `e=m`; but `2m ≡ n` mod 3
with `3∤n` gives `m ≡ 2` when `n≡1` and `m ≡ 1` when `n≡2`, so
`m not in E`; hence `min(e,n-e) <= m-1 = floor((n-1)/2)`. Conversely: if `n`
is odd, `n=2r+1`; `E` contains two of the three residue classes mod 3, and
`r, r+1` are consecutive residues, so at least one of them (hence value `r`)
lies in `E`; with `n=2m` even, `m not in E` and `m-1, m+1` occupy the other
two residue classes, so both lie in `E` and have `min = m-1`. Thus the maximum
is exactly `floor((n-1)/2)`. 

(iv) If `P_n = P_n^{-1}` then `P_n^2 = 1`. In characteristic 2,
`P_n^2 = 1 + S^2 + S^{-2}`, so `S^2 + S^{-2} = 0`, i.e. `S^4 = 1` in `R_n`.
This holds iff `S^n-1` divides `S^4-1`, iff `n | 4`. Among `n>=4` with `3∤n`
this is only `n=4`; for `n=4`, `P_4^2=1` and indeed the closed form gives
`Q_4=1+S^3+S = P_4`. For `n>=5`, `P_n != P_n^{-1}`. `square`

*Scope caveat.* This is a finite periodic-ring statement. Rule 150 is not
reversible on the infinite line; the inverse radius grows linearly with `n`
precisely because of periodic wrapping (`D_k(S^3)` uses exponents spaced by 3
modulo `n`). The infinite-line reversible ECA rules are `{15,51,85,170,204,240}`;
the NKS note records that radius-1 reversible rules on the infinite line have
inverse neighbourhood size 1. Thus our growing inverse radius is not in conflict
with infinite-line ECA theory.

**Exact certificate** (`data/results.json["rho_formula_certificates"]`):
all 38 declared `n in [4,60]` with `3∤n` verify `P_n*Q_n=1` by exact GF(2)
cyclic convolution, predicted support equality, `|supp|=2k+1`, `rho(P_n)=1`,
`rho(Q_n)=floor((n-1)/2)`, symmetry under `e -> -e`, and distinctness iff
`n>=5`; 0 failures (claim `R18CA-07`).

---

## 3. Theorem R18CA-03 (proved, all `n`): matched complete labeled boundary spectra

**Setting.** For `n>=4`, `3∤n`, `P_n=1+S+S^{-1}`, `Q_n=P_n^{-1}`; both are
symmetric circulant GF(2) matrices. Graph codes
`C_P={(x,Px) : x in F_2^n} <= F_2^{2n}` (legs `x_0..x_{n-1},y_0..y_{n-1}`).

**Lemma 1 (duality preserves `lambda`, self-contained).** For every binary
linear code `C <= F_2^E`, every `A subset E`:

```
lambda_{C^perp}(A) = lambda_C(A).
```

*Proof.* `(proj_A C^perp)^perp` inside `F_2^A` equals
`{v in F_2^A : (v,0) in C} = K_{A^c}(C)`, so
`r*(A)=|A|-dim K_{A^c}=|A|-k+r(A^c)` where `k=dim C`. Adding for `A` and `A^c`
and subtracting `r*(E)=|E|-k` gives
`|A|+|A^c|-2k+r(A)+r(A^c)-|E|+k = r(A)+r(A^c)-k = lambda_C(A)`. `square`

**Lemma 2 (duality of graph codes).** For invertible `P`,
`C_P^perp = C_{(P^T)^{-1}}`. Indeed `(u,v) in C_P^perp` iff
`u·x + v·Px = 0` for all `x`, i.e. `u = P^T v`, i.e. `v=(P^T)^{-1}u`.
Since `P_n` and `Q_n` are symmetric, `C_{P_n}^perp = C_{P_n^{-1}} = C_{Q_n}`.
Hence `lambda_{P_n}(A)=lambda_{Q_n}(A)` on every labeled cut `A`.

**Lemma 3 (flat spectra, R17CA-01 restated).** For `T_C` the equal-superposition
tensor of a code `C` (`<T,T>=2^{dim C}`) and every nonempty proper `A`,
`Spec rho_A(T_C) = (2^{-lambda(A)} with multiplicity 2^{lambda(A)}; 0 with
multiplicity 2^{|A|}-2^{lambda(A)})`. We recall the proof structure: the
flattening `M` satisfies `M M^T = 2^{dim K_A} Q` for a block all-ones matrix
`Q` with `Q^2=2^{dim K_{A^c}}Q`, giving `(M M^T)^2=2^{k-lambda} M M^T`,
rank `2^{lambda}`, nonzero eigenvalue `2^{k-lambda}`; dividing by `2^k` gives
the normalized spectrum. Consequences: `B(T_C)` is determined by `lambda_C(A)`
and vice versa (`lambda` = log2 of nonzero rank).

Therefore `B(T_{P_n})=B(T_{Q_n})` on all `2^{2n}-2` labeled cuts. For `n>=5`
the tensors are distinct because `P_n != Q_n` (a graph code determines its
matrix). `square`

*Scope.* These are exact **labeled** boundary spectra, with multiplicities and
zero eigenvalues. No unlabeled, coarse-grained, party-regrouped or reduced
statement is claimed.

**Exact certificates** (`spectrum_certificates`, `gram_spot_checks`):
* exhaustive transfer-formula comparison on all `1022` cuts at `n=5` and all
  `16382` cuts at `n=7`: `0` mismatches;
* declared small-side samples (`min(|A|,2n-|A|)<=2`) for
  `n=8,10,11,13,14,16` with `272,420,506,702,812,1056` cuts: `0` mismatches;
* 172 declared Gram spot cuts at `n=5,7` (all cuts with side `<=2` plus 6 side-3
  cuts per `n`): exact integer Gram matrices satisfy `rank_Q=2^lambda`,
  `G^2=2^{n-lambda}G`, charpoly `(x-2^{n-lambda})^{2^lambda} x^{size-2^lambda}`,
  and identical charpolys for `P` and `Q`; `0` mismatches/flat failures/rank
  failures.

---

## 4. Theorem R18CA-04 (proved, all `n`, all deterministic presentations): dependency-cone resource bridge

**Statement.** Let `P` be a circulant binary matrix and `T_P` its graph tensor
on the `n`-ring. Let `C=(n; R_0,...,R_{tau-1}; f_0,...,f_{tau-1})` be **any**
presentation in model G (each `f_s` an arbitrary deterministic Boolean map, not
necessarily linear) whose boundary function satisfies `Phi_C(x)=Px` for all `x`.
Then, writing `rho(P)=max_{e in supp(p)} min(e,n-e) = dep(P)`:

```
(i)    Sigma(C) = sum_s R_s >= rho(P) ;
(ii)   A(C) = max_s R_s * tau(C) >= rho(P) ;
(iii)  if every R_s <= R0 then tau(C) >= ceil(rho(P)/R0) ;
(iv)   if tau(C) <= tau0 then max_s R_s >= ceil(rho(P)/tau0) ;
(v)    for tau(C)>=1 (all non-identity P), Omega(C) = n * sum_s (2 R_s + 1)
       >= n * (2 rho(P) + 1); the identity tau=0 empty presentation has
       Omega=0 and is handled separately.
```

**Proof.** By induction on layers, after `s` layers the state of cell `i`
depends only on input cells at circular distance `<= S_s := sum_{t<s} R_t`
(`S_0=0`). Hence after `tau` layers output bit `y_0` depends only on inputs in
the circular ball of radius `S := Sigma(C)` around `0`. If `S >= floor(n/2)`
then `S >= rho(P)` (since `rho(P) <= floor(n/2)`) and (i) is immediate.
Otherwise `S < floor(n/2)`: the circular ball of radius `S` does not contain any
cell at circular distance `e` with `S < min(e,n-e) <= floor(n/2)`. Since
`rho(P)=dep(P)` is attained by some exponent `e*` with `P_{0,e*}=1` (or
`P_{e*,0}=1` by translation invariance; circulant), `y_0=(Px)_0` genuinely
depends on `x_{e*}` — flipping `x_{e*}` flips `y_0`. This contradicts
dependence only on the ball of radius `S < rho(P)`. Hence (i). Now
`max_s R_s * tau >= sum_s R_s` because each of the `tau` radii is at most the
maximum; this gives (ii). Under `R_s <= R0`, `rho <= Sigma <= R0*tau`, giving
(iii); under `tau <= tau0`, `rho <= tau*max R <= tau0*max R`, giving (iv).
Finally, for every presentation with `tau>=1` (in particular every
non-identity tensor) `Omega = n(2 Sigma + tau) >= n(2 rho + 1)` since
`Sigma >= rho` and `tau >= 1`. For the identity tensor the empty `tau=0`
presentation has `Omega=0`; it is a separate identity edge and must not be
substituted into the `n(2rho+1)` formula (`0 < n`). `square`

*Bridge status and scope warning.* This is an explicit bridge from the
tensor-level dependency support invariant `rho` to causal costs, valid over all
deterministic model-G presentations. It is **not** a bridge through `B(T)`:
`rho` is not determined by `B(T)` (Theorem R18CA-06). Static restriction or
entanglement obstructions are never identified with causal complexity; the
inequality here is causal-cone containment. It extends R17CA5-01 (additive
Laurent support) to arbitrary nonlinear layers for graph tensors.

---

## 5. Theorem R18CA-05 (proved, distinct matches `n>=5`): exact causal resources and extensive separation

**Part A (exact intrinsic costs of any graph tensor).** For every circulant
binary `P` with graph tensor `T_P`:

```
A_min(T_P) = rho(P) ,
minimum one-layer radius = rho(P) ,
Omega_min(T_P) = n * (2 rho(P) + 1)   (for P != 1; Omega_min(T_1)=0).
```

*Proof.* Lower bounds are R18CA-04 (i, ii, v). Upper bounds: the single layer
of radius `rho(P)` with local map
`f(z_{-rho..rho}) = sum_e p_e z_e` (GF(2)-linear) computes `Phi(x)=Px` exactly
and is a legitimate model-G presentation: depth `1`, radius `rho`, so
`A = rho`, one-layer radius `rho`, and
`Omega = n(2rho+1)` for non-identity P or tau>=1. For `P=1` (`rho=0`) the
empty presentation gives `A=0`, `Omega=0<n`; this identity edge is handled
separately and does not satisfy the non-identity lower-bound formula. `square`

**Part B (extensive separation for the matched pair).** Let `n>=5`, `3∤n`,
`P_n=1+S+S^{-1}`, `Q_n=P_n^{-1}`. By R18CA-02, `rho(P_n)=1` and
`rho(Q_n)=floor((n-1)/2)`. By R18CA-03, `B(T_{P_n})=B(T_{Q_n})`. Applying
Part A and R18CA-04:

| cost coordinate | `T_{P_n}` | `T_{Q_n}` |
|---|---|---|
| causal area `A_min` | `1` | `floor((n-1)/2)` |
| min one-layer radius | `1` | `floor((n-1)/2)` |
| depth at range cap `R0` (`R0>=1`) | `D_R0=1` | `D_R0 >= ceil(floor((n-1)/2)/R0)` |
| communication volume `Omega_min` | `3n` | `n(2floor((n-1)/2)+1)` |
| radius-sum `Sigma_min` | `1` | `floor((n-1)/2)` |

Consequently the area ratio `floor((n-1)/2)/1`, the fixed-`R0` depth ratio
`>= ceil(floor((n-1)/2)/R0)`, and the communication-volume ratio
`(2floor((n-1)/2)+1)/3` all diverge as `n` grows (exact integer formulas; no
floating point). In particular for `R0=1`:
`D_1(T_{Q_n}) >= floor((n-1)/2)` while `D_1(T_{P_n})=1`.

**Additional range-capped lower bounds (`R0=1`, all deterministic layers).**
From `Sigma>=rho_Q` and `tau>=rho_Q` (since each `R_s<=1`):
communication volume `Omega(C)=n(2Sigma+tau) >= 3n rho_Q`; spacetime volume
`V(C)=n tau >= n rho_Q` (vs `n` for `P_n`); cumulative interlayer storage
`M_cum(C)=n(tau-1) >= n(rho_Q-1)` (vs `0` for `P_n`, which has depth 1).

**Honest ties.** **Without** a range cap, `V_min(T)=n*1=n` for both (depth 1
at radius `rho`) and peak interlayer memory `M_peak=0` for both (depth 1).
Thus spacetime volume and peak memory do **not** separate in the unconstrained
model; the extensive separation lives in causal area, interaction radius,
range-capped depth, communication volume, and range-capped volume/memory.

**Exact values** (`data/results.json["resource_separation_table"]`; exact
integers for the declared `n`):

| `n` | `rho_Q` | `A_min` P vs Q | `Omega_min` P vs Q | `D_1(Q)` lower bound | `D_1(Q)` additive exact BFS |
|---|---|---|---|---|---|
| 5 | 2 | 1 vs 2 | 15 vs 25 | 2 | 2 |
| 7 | 3 | 1 vs 3 | 21 vs 49 | 3 | 6 |
| 8 | 3 | 1 vs 3 | 24 vs 56 | 3 | 3 |
| 10 | 4 | 1 vs 4 | 30 vs 90 | 4 | 5 |
| 11 | 5 | 1 vs 5 | 33 vs 121 | 5 | 30 |
| 13 | 6 | 1 vs 6 | 39 vs 169 | 6 | 20 |
| 14 | 6 | 1 vs 6 | 42 vs 182 | 6 | 13 |
| 16 | 7 | 1 vs 7 | 48 vs 240 | 7 | 7 |
| 32 | 15 | 1 vs 15 | 96 vs 992 | 15 | 15 |
| 64 | 31 | 1 vs 31 | 192 vs 4032 | 31 | 31 |

For `n in {5,8,16,32,64}` the additive BFS depth equals `rho_Q`, so the
all-deterministic radius-one minimum depth is pinned exactly to `rho_Q` by the
R18CA-04 lower bound. For other `n` the all-deterministic exact value lies in
`[rho_Q, additive BFS depth]`.

---

## 6. Theorem R18CA-06 (proved): scoped spectral-blindness no-go, quantitative

**Statement.** Let `B(T)` be the complete labeled boundary spectrum. If
`F(T)=f(B(T))` for an arbitrary function `f`, then for all `n>=4` with `3∤n`

```
F(T_{P_n}) = F(T_{Q_n}) .
```

In particular:

* any functional that intends to lower-bound the causal area on the class and
  depends only on `B` must take value `<= 1` on the common spectrum `B_n`,
  while `A_min(T_{Q_n}) = floor((n-1)/2)`;
* any `B`-based upper bound on causal area must be `>= floor((n-1)/2)` on `B_n`;
* the same statements hold for range-capped depth
  (`<=1` vs `>=ceil(floor((n-1)/2)/R0)`) and communication volume
  (`<=3n` vs `n(2floor((n-1)/2)+1)`);
* all flattening entropies `H(A)=lambda(A)` bits, all cut-determined prices
  `sum_U a_U lambda(U)` with `a_U>=0`, all CVZ quantum functionals on additive
  tensors, all exact fixed-order tensor-network/MPS bond exponents
  `max_k log_2 rank_{prefix_k} = max_k lambda(prefix_k)`, and all cut-LP
  bounds determined by flattening ranks are functions of `B` and therefore
  matched.

**Proof.** R18CA-03 gives `B(T_{P_n})=B(T_{Q_n})`, so any function of `B`
agrees. R18CA-05 gives the different values, and R18CA-02 gives the formulas.
The fixed-order tensor-network bond exponent is a function of `B` because
`rank_A(T)=2^{lambda(A)}` (Lemma 3 / R18CA-01). Cut-determined prices and CVZ
functionals are inherited as functions of `lambda` (R17CA5-03, R17REG-09 as
cited text). `square`

**Scope.** This is a no-go about the complete labeled boundary spectrum as a
sufficient statistic for causal realization costs in the declared deterministic
ring-CA class. It does **not** say causal complexity is uncomputable, that no
non-spectral invariant exists (`rho` is one), or anything about quantum,
relativistic, higher-dimensional or arbitrary network models. It does not
deliver or exclude a non-cut-determined geometric price separator (open).

---

## 7. Theorem R18CA-10 (proved): composition and repeated execution

**Statement.**

1. For circulant polynomials `A,B in R_n`, `rho(AB) <= rho(A)+rho(B)`.
2. For `n>=4`, `3∤n`, `P_n=1+S+S^{-1}`, and `1 <= k <= floor((n-1)/2)`:
   `rho(P_n^k) = k`, hence `A_min(T_{P_n^k}) = k` is exactly linear under
   `k`-fold repeated execution.
3. For every `k>=1`, the graph code of `P_n^k` has dual
   `C_{(P_n^k)^{-1}} = C_{Q_n^k}`, so
   `B(T_{P_n^k}) = B(T_{Q_n^k})` at every power.

**Proof.** (1) Every exponent of a reduced product is `e=f+g mod n` with `f`
in the first support and `g` in the second; the circular metric on `Z_n`
satisfies `min(e,n-e) <= min(f,n-f)+min(g,n-g) <= rho(A)+rho(B)`. (2) Before
reduction, `P_n^k` has support in `[-k,k]`, and the coefficient of `S^k` is `1`
(all `k` factors choose `S`). Since `2k <= n-1 < n`, the exponents in `[-k,k]`
are pairwise incongruent mod `n`, so the coefficient of `S^k` remains `1` on
the ring. Every other exponent has signed distance `<= k`; and
`min(k,n-k)=k` because `k <= (n-1)/2 < n/2`. Hence `rho(P_n^k)=k`; Part A of
R18CA-05 gives `A_min=k`. (3) Lemma 2 applied to `P_n^k` (for `k <=` order; at
any `k`, `(P_n^k)^T = (P_n^T)^k`, and its inverse is `(P_n^{-1})^k = Q_n^k`).
`square`

**Bounded exact certificate** (`power_execution_certificates`): for all
declared `n`, `1<=k<=floor((n-1)/2)` checks `rho(P_n^k)=k` with 0 failures;
first powers list `rho(Q_n^k)` for `k<=6` (e.g. `n=7`: `rho(P^k)` for
`k=1..3` is `1,2,3` and `rho(Q^k)` is `3,2,3`). **No closed form is claimed
for `rho(Q_n^k)` for `k>1`**; this remains open (O6).

---

## 8. Honest negatives, ties, nonlinear scope, non-claims

1. **Ties without range cap.** Minimum spacetime volume (`n`) and peak
   interlayer memory (`0`) tie for the pair: both are attained at depth 1
   (at radii `1` and `floor((n-1)/2)`). They are recorded as tie coordinates,
   not hidden.
2. **Nonlinear layers.** The lower bound `rho` applies to all deterministic
   model-G layers (R18CA-04), but exact BFS depths are exact only in the
   additive GF(2)-linear radius-one class. For `n` where additive BFS exceeds
   `rho` (e.g. `n=7`: `rho=3`, additive `6`; `n=11`: `rho=5`, additive `30`),
   the all-deterministic exact minimum lies in `[rho, additive depth]` and a
   shorter nonlinear presentation is not excluded. (R17CA-06 as cited text
   reports exhaustive 256-rule scans at `n<=8`; not re-run here.)
3. **No geometric-price separation.** Every delivered separation is a causal
   cost separation in the declared model. Whether a non-cut-determined
   geometric price separates a matched-spectrum CA pair remains open.
4. **Finite caps.** Bounded certificates never imply unbounded statements; the
   all-`n` theorems are proved analytically.
5. **No quantum/SR/physics, biological/agency or completed-theory claims.**
   Quantum/tensor-network references are background only.
6. **Ring/model scope.** One-dimensional abelian periodic ring, deterministic
   translation-invariant layers; general `P`, nonlinear/partitioned CA, finite
   state transducers and higher dimensions are not claimed.
7. **No static-causal identification.** `rho` is a tensor dependency-support
   invariant, not a spectral/entanglement obstruction. Static restriction
   obstructions from prior rounds are not identified with causal complexity.

---

## 9. Bounded exact certificates

* **R18CA-07** (`rho_formula_certificates`): 38 declared `n in [4,60]`,
  `3∤n`, `0` failures (exact convolution inverse identity, support mask,
  `rho` formula, symmetry, distinctness).
* **R18CA-08** (`spectrum_certificates`, `gram_spot_checks`):
  exhaustive all cuts `n=5` (`1022`) and `n=7` (`16382`), sampled small-side
  cuts for `n=8,10,11,13,14,16` (`272,420,506,702,812,1056` cuts), 0 lambda
  mismatches; 172 exact Gram spot cuts with 0 lambda mismatches, 0 flat
  failures, 0 rank failures, identical exact integer charpolys.
* **R18CA-09** (`depth_certificates`): exact BFS additive radius-one depths on
  `n in {5,7,8,10,11,13,14,16,17,20,31,32,64}`, `0` failures; all depths
  `>= rho_Q`; pinned all-deterministic exact cases `{5,8,16,32,64}`.
* **R18CA-10** (`power_execution_certificates`): exact `rho(P_n^k)=k` checks
  for all `k <= floor((n-1)/2)` on declared `n`, `0` failures.

---

## 10. Obstruction and gap register (O1–O8)

Machine-readable in `data/results.json["obstruction_register"]`.

* **O1 (proved scoped no-go).** No function of `B(T)` can witness the
  causal-area/depth/communication separation; sharp quantitative spectral
  bounds (R18CA-06).
* **O2 (proved resource bridge).** R18CA-04 causal-cone lower bound applies to
  all deterministic model-G presentations; not through `B`.
* **O3 (honest tie).** Without a range cap, spacetime volume and peak
  interlayer memory tie.
* **O4 (honest gap).** Exact all-deterministic radius-one depth not pinned when
  additive BFS exceeds `rho`; nonlinear shorter presentations not excluded
  above `rho`.
* **O5 (bounded caps).** All finite scans capped as declared; no bounded scan
  promoted to an unbounded theorem.
* **O6 (open).** No closed form for `rho(Q_n^k)` (`k>1`); no general
  nonlinear/partitioned/transducer separation theorem; non-additive matched
  pairs open.
* **O7 (scope warning).** `rho` is not spectral; no static-causal
  identification.
* **O8 (external/conditional scope).** Quantum tensor-network/CQA literature is
  background only; no quantum/SR/physics claims; Euclidean/GP prices not
  evaluated.

Open questions: non-cut-determined geometric price separator; nonlinear shorter
radius-one presentations above `rho`; closed form `rho(P_n^{-k})` for `k>1`;
matched-spectrum pairs with equal tensor rank and different causal area;
higher-dimensional/non-abelian partitioned generalisations.

---

## 11. Primary sources and provenance

Exact records are in `data/results.json["sources"]`.

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, "A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
  *Applied Mathematics and Computation* **357** (2019) 23–34,
  DOI `10.1016/j.amc.2019.03.060`. Repository PDF fetched in full (response
  `my0rslyprs3506`): Theorem 1 (inverse transition dipolynomial
  `D_b/N(x^N)`), Theorem 2 (explicit dipolynomial), Theorem 3 (case
  `n=Nk+r`, `R<=r<N`), Corollary 4 (case `r=R, R+1`),
  **Theorem 4** (Rule 150, `(n,3)=1`: inverse `D_k(x^3)=1+sum_{i=1}^k
  (x^{3i}+x^{-3i}) mod x^n-1`, `n=3k+r`, local rule
  `sum_{l=-k}^k s_{i+3l}`), Table 2 and Example 2. Caveat: original `R=1`
  attribution to Encinas & del Rey (2007) was not independently fetched.
* **MOW1984** — O. Martin, A. M. Odlyzko, S. Wolfram, "Algebraic Properties of
  Cellular Automata", *Comm. Math. Phys.* **93**(2) (1984) 219–258,
  DOI `10.1007/BF01223745` (search response `my0rwsni875jxe`). Background:
  additive CA polynomial representation in `GF(2)[x]/(x^n-1)`, Rule-150
  polynomial `x+1+x^{-1}`, invertibility `gcd(T(x),x^n-1)=1`. Caveat: full PDF
  exceeded fetch size; details verified from search/Wolfram snippets; no
  theorem number claimed; our identity is proved self-containedly.
* **PIROLI2020** — L. Piroli, J. I. Cirac, "Quantum Cellular
  Automata, Tensor Networks, and Area Laws", *Phys. Rev. Lett.* **125**, 190402
  (2020), DOI `10.1103/PhysRevLett.125.190402`, arXiv:2007.15371v3 (fetched
  abstract response `my0rx0vhuiak7n`). Background only: QCA as simple tensor
  networks (PEPU) with system-size-independent bond dimension and area laws;
  non-unitary causal channels may violate them. No quantum claim made here.
* **SHIDUANVIDAL2006** — Y. Shi, L.-M. Duan, G. Vidal, "Classical simulation of
  quantum many-body systems with a tree tensor network", *Phys. Rev. A* **74**,
  022320 (2006), DOI `10.1103/PhysRevA.74.022320`, arXiv:quant-ph/0511070v2
  (response `my0rs3jb7gpyy5`). Background: canonical tree tensor networks with
  bond dimension equal to edge Schmidt rank; supports the statement that
  fixed-layout tensor-network bond costs are spectral/cut-rank determined.
* **HEDLUND1969** — G. A. Hedlund, "Endomorphisms and automorphisms of the
  shift dynamical system", *Math. Systems Theory* **3**(4) (1969) 320–375,
  DOI `10.1007/BF01691062` (search response `my0rwsni875jxe`). Background:
  reversible CA are shift-commuting automorphisms with finite-radius inverse.
  Caveat: infinite-line setting; our growing finite-ring inverse radius does
  not contradict it.
* **WOLFRAM1984** — S. Wolfram, "Universality and Complexity in Cellular
  Automata", *Physica D* **10**(1–2) (1984) 1–35,
  DOI `10.1016/0167-2789(84)90245-8` (response `my0rrwuu8istqy`). Background
  for ECA rule numbering only.
* **WOLFRAM_NKS_INVERSE** — Wolfram NKS online note "Inverse [cellular
  automaton] rules", `wolframscience.com/nks/notes-9-2--inverse-cellular-automaton-rules/`
  (fetched response `my0rsi9tvygysn`). Background: inverse neighbourhoods may
  grow; for `k=2, r=1` reversible infinite-line rules have inverse neighbourhood
  size 1, whereas our periodic-ring Rule-150 inverse radius grows with `n`.

**Novelty statement.** The literature search found HSMR2019's closed form
`D_k(x^3)` for the Rule-150 inverse but no source reporting the exact signed
support-radius formula `rho(P_n^{-1})=floor((n-1)/2)`, the causal area/cone
lower bound for arbitrary deterministic layers, the exact resource separation
theorem, or the quantitative spectral-blindness no-go. We make no stronger
priority claim than "not found in the consulted sources".

**Internal lineage (cited as committed text, never imported).**
`experiments/round17_ca/notes.md` (flat spectrum/matroid connectivity,
duality, depth separation, Frobenius blocking, frame tradeoff);
`experiments/round17_ca_level5/notes.md` (Model L5, additive support-spread,
wire bound, B-factorizable no-go, Rule-150 finite table);
`experiments/round17_inverse/notes.md` (network cut bound, exact tree
geometries, `R(M_2)` bus separation); `experiments/round17_regular/notes.md`
(cited via R17REG-09). No prior claim is corrected or refuted; the all-`n`
radius formula recovers the finite values in the R17CA5 table
(`rho=2,3,3,4,5,6` for `n=5,7,8,10,11,13`).

---

## 12. Reproduction, caps, residual risks

```
python3 -m experiments.round18_ca_spacetime.run_all          # writes data/results.json + manifest.json (~2 s)
python3 -m pytest -q tests/test_round18_ca_spacetime.py      # exact assertions on results and core
```

`manifest.json` records `lane`, `owner`, `round=18`, `prefix=R18CA-`,
`command`, `test_command`, `results_file`, `results_sha256`, `results_bytes`,
`source_sha256` over every owned source, `notes.md`, `claims.tsv` and the test,
`claim_count`, `check_count` and parameters/caps. Deterministic reruns
reproduce `data/results.json` byte for byte.

**Residual risks.**
1. Bounded certificates cover only declared caps; the all-`n` theorems are
   analytic and separated from finite checks in claims/notes.
2. Exact radius-one depths from BFS are additive-linear; nonlinear shorter
   presentations above `rho` are not excluded (O4).
3. Without a range cap, spacetime volume and peak memory tie; the separation
   depends on the declared causal/range/communication coordinates.
4. `rho` is a tensor dependency invariant; the no-go is only for functions of
   the complete labeled boundary spectrum on the declared deterministic class.
5. HSMR2019 Theorem 4 was verified from the fetched repository PDF; the
   earlier Encinas–del Rey 2007 attribution and some literature metadata were
   verified only from search snippets/DOIs (documented in `sources`).
6. No geometric-price separation, no quantum/SR/physics claim, no asymptotic
   claim beyond proved identities.
