# Round-18 lane `round18_ca_characterization` — characterization of cellular-spacetime realization costs

Owner `round18-ca-characterization` · Round 18 · claim prefix **`R18CACH-`** ·
base commit `c90de8a` · owned paths `experiments/round18_ca_characterization/**`
and `tests/test_round18_ca_characterization.py`.

```
python3 -m experiments.round18_ca_characterization.run_all          # ~2 s, 12/12 checks
python3 -m pytest -q tests/test_round18_ca_characterization.py
```

All central arithmetic is exact: Python `int` bit masks in
`R_n = GF(2)[S]/(S^n+1)`, extended Euclid over `GF(2)[S]`, GF(2) Gaussian
elimination, exact integer support geometry, exact `fractions.Fraction`
Gaussian elimination for partial-transpose ranks, exact Myhill-Nerode
partition refinement and exact finite model enumeration. No floating point, no
randomness, no wall clock, no third-party import, no sibling-lane import (AST
scan, check `C11`). Bounded scans certify only their declared caps
(`data/results.json["conventions"]["caps"]`); every all-`n` statement is proved
analytically below. Committed sibling CA lanes are read as text only and never
imported or edited.

---

## 0. Core organizing question and new results in one paragraph

What properties of boundary transducer / rule / transfer-algebra data determine
the minimum spacetime realization cost, and what obstructions prevent
determination from static boundary spectra?

This lane proves a precise cost-determination theorem for deterministic
translation-invariant cyclic and d-dimensional CA models (`R18CACH-02`),
a sharp separation theorem between boundary-only data and causal data
(`R18CACH-03`), an exact Myhill-Nerode/signature characterization of streaming
transducer memory with all-width family formulas and exact nonlinear
counterexample pairs (`R18CACH-04`), an algebraic characterization of what
graph-code, dual `tau`, support/decimation-orbit and slice data do and do not
determine (`R18CACH-05`), and records a machine-readable determination /
obstruction / open-conjecture ledger (`R18CACH-06`).

---

## 1. Declared models, conventions and caps (`R18CACH-01`)

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| ring | `R_n = GF(2)[S]/(S^n+1)`, `n>=2`; bit `e` coefficient of `S^e`; `(p x)_i = sum_e p_e x_{i+e}` |
| graph tensor | `T_p = sum_{x in {0,1}^n} |x> tensor |P_p x>`, amplitudes `1` over `Q`; graph code `C_p = {(x,P_p x)}` on `2n` labeled legs |
| model `G_cyc` | `tau` deterministic translation-invariant layers of radius `R_s` on `Z_n`, arbitrary Boolean local rule; `R=max R_s`, `Sigma=sum R_s`, `A=R tau`, `Omega=n(2 Sigma+tau)`, `V=n tau`, `M_peak=n` if `tau>=2` else `0`; `tau=0` identity has all additive costs `0` |
| dependency | `D(f)` offsets on which output cell 0 genuinely depends; `dep(f)=max_{j in D(f)} min(j,n-j)` (`0` if empty) |
| model `G_d` | torus `G=Z_{n_1} x ... x Z_{n_d}`, `N=prod n_i`; box layer `B(u)`, `Sigma_i`, `U_i`, `V_cone=prod_i(2 Sigma_i+1)`, `A=tau prod_i(2 U_i+1)`, `Omega=N sum_s prod_i(2 u_{s,i}+1)`, `V_st=N tau`; `rho_i(p)=max_{c in supp p} min(c_i,n_i-c_i)`, `k=#{i:rho_i>=1}`, `Lambda_vol=|supp p|`, `Vol_aut=min_{M in Aut(G)} prod_i(2 rho_i(M p)+1)` |
| layout groups | cyclic cell-relabeling orbit `U_n` (`phi_m(S^e)=S^{m e}`); 2D `Aut(Z_m x Z_n)={(A,B,C,D)}`; translations `S^t` are output-leg twists, reported separately (`R_tw`) and not cell relabelings (`R_circ`) |
| coordinates | `rho`, `R_circ=min_{m in U_n} rho(phi_m p)`, `R_tw=min_m ell(phi_m p)//2`, `Lambda=weight//2`, `Omega_circ=n(2R_circ+1)`, `Omega_tw=n(2R_tw+1)`, `sigma^*=min_{m,t} signed_span(S^t phi_m p)`, `q_min`, `q_circ` |
| model `T_rule` | binary local rule on offsets `[a,b]`, delay `d>=max(0,b)`, state length `L=d-a`; `q_f(d)` Myhill-Nerode classes of `L`-bit past windows; `q_min=q_f(max(0,b))`; `q_min(linear p)=2^{signed_span(p)}`, `q_circ=2^{min_m signed_span(phi_m p)}` |
| boundary data | complete labeled spectrum `B(T)` (exact eigenvalue multiset of every reduced operator on every nonempty proper labeled leg subset); partial-transpose rank on declared leg subsets; cut rank `r_C(A)=dim proj_A C`; `lambda_C(A)=r_C(A)+r_C(A^c)-N`; labeled slice data `r_C(A)`; support/decimation orbit; dual `tau(p)=rev(p^{-1})` |
| arithmetic | Python `int`, GF(2) elimination, exact `Fraction` PT rank; no float/RNG/clock/third-party/sibling import |

**Caps.** coordinate census `n<=8`; all 256 rules on `[0,2]`; family formulas
`W<=6`; partial-transpose ranks `n in {5,7}`, 4 subsets each; exhaustive cut
ranks `n in {5,7}`; sampled cuts `n in {8,10,11,13}`; separation `n<=64`;
2D `Aut` tori `(4,4),(4,5),(5,5),(4,7)`; range caps `R0 in {1,2,3}`.

**Prior caveats preserved.** `n=4` Rule-150 pair is self-inverse `P_4=Q_4`
(identity edge, no separation); distinct pairs start `n>=5`; `n=5` is a
degenerate `(1,1)` tie (`Q_5` is a decimation of `P_5`); `3|n` has no
Rule-150 unit; layout/permutation scope is the declared `U_n`/`Aut(G)` orbit;
nonlinear orientation asymmetry is explicit (`left-permutive 2^W` vs
`right-permutive AND-shift W+1`); 2D/higher-d blocks use product/axis-split
formulas and CRT gives no genuinely d-dimensional phenomenon.

---

## 2. Cost-determination theorem (`R18CACH-02`, proved)

### 2.1 Cyclic theorem (proved, all `n>=2`, all deterministic layers)

**Theorem.** Let `f` be a deterministic translation-invariant boundary map of
the cyclic ring `Z_n` with dependency set `D(f)` and `dep(f)=rho_D(f)` (the
circular radius of `D(f)`). Let `R_circ(f)=min_{M in U_n} dep(M f)` be the
layout-minimized dependency radius over the declared cell-relabeling orbit.
Then, for non-identity `f`:

```
(i)   every model-G_cyc presentation C of f has Sigma(C)=sum_s R_s >= dep(f),
      hence A(C)=R(C) tau(C) >= dep(f),  tau(C)>=1,  V(C)>=n;
(ii)  min one-layer radius = dep(f);  A_min = dep(f);  Omega_min = n(2 dep(f)+1);
(iii) over all layouts, A_min^orb = Omega_min^orb(n) = R_circ(f) and
      Omega_min^orb = n(2 R_circ(f)+1);  the layout-minimized one-layer radius
      is R_circ(f);
(iv)  range cap R0>=1: D_star_R0 >= ceil(R_circ(f)/R0),
      V_star_R0 >= n ceil(R_circ(f)/R0),
      Omega_star_R0 >= n(2 R_circ(f)+ceil(R_circ(f)/R0)),
      A_star_R0 >= R_circ(f); if R_circ(f)<=R0 the single optimal layer attains
      (D,V,Omega,A)=(1,n,n(2R_circ+1),R_circ);
(v)   the identity f=id has the empty tau=0 presentation with all additive
      costs 0.
```

**Proof.** (i) Induct on `s`: after `s` layers cell `i` depends only on inputs
in the circular ball `B(sum_{t<s} R_t)` because the circular metric is
subadditive. Since `f` genuinely depends on every offset in `D(f)`, the final
ball must contain `D(f)`, so `Sigma>=max_{d in D(f)} dist(0,d)=dep(f)`; for
non-identity `f`, `dep(f)>=1` and `tau>=1`; `A=R tau >= Sigma >= dep(f)`;
`V=n tau>=n`. (ii) A single layer of radius `dep(f)` with the true local rule
attains `tau=1`, `R=Sigma=A=dep(f)`, `Omega=n(2dep(f)+1)`; the
one-layer inequality `Omega=n sum_s(2R_s+1) >= n(2 Sigma+1) >= n(2dep(f)+1)`
gives the minimum. (iii) Apply (i)-(ii) to `M f`; `f -> M f` is a ring
automorphism action on the declared orbit, so taking minima gives the orbit
formulas. (iv) With every `R_s<=R0`, `dep(M f)<=Sigma<=tau R0` gives
`tau>=ceil(dep(M f)/R0)>=ceil(R_circ/R0)`; `V=n tau`; and
`Omega=n(2 Sigma+tau)>=n(2 dep(M f)+tau)`. `A=R tau>=Sigma>=dep>=R_circ`.
If `R_circ<=R0`, the optimal layout has one layer of radius `R_circ`, giving
equality. (v) Empty presentation. `square`

**Certificates (`C02`).** Rule-150 family rows for `n in {4,5,7,8,10,11,13,
16,32,64}` (`10` rows): `R_circ(P)=R_tw(P)=1`,
`R_circ(Q)=R_tw(Q)=floor((n-1)/3)`, `A_min=R_circ`,
`Omega_circ(P)=3n`, `Omega_circ(Q)=n(2 floor((n-1)/3)+1)`, `P_4=Q_4` at
`n=4`, `P!=Q` for `n>=5`, `0` failures. Coordinate order
`Lambda<=R_tw<=R_circ<=rho` over all `224` units for `4<=n<=8`, `0`
violations. Range-capped rows: `21` (`n in {5,7,8,10,11,13,16}`, `R0 in
{1,2,3}`), all lower-bound identities exact.

### 2.2 d-dimensional theorem (proved, all `d>=2`, all deterministic box layers)

**Theorem.** On the torus `G=Z_{n_1} x ... x Z_{n_d}`, `N=prod n_i`, for any
layered presentation `C` of the graph tensor in a layout `M in Aut(G)`:

```
(i)   after s layers output cell c depends only on inputs in the Minkowski
      box B(u_1+...+u_s); hence Sigma_i(C) >= rho_i(M p) for every i;
(ii)  V_cone(C) >= prod_i(2 rho_i(M p)+1); fixed-layout V_cone_min is exactly
      prod_i(2 rho_i(p)+1); Sigma_min=sum_i rho_i(p);
(iii) layer-volume inequality: prod_i(2u_i+1) >= 2 sum_i u_i + k(u) >= 1+2 sum_i u_i,
      where k(u)=#{i:u_i>=1}; hence Omega(C)/N >= 2 sum_i rho_i(M p)+k(rho(M p))
      and for every product mask p=prod_i q_i(S_i) with k_i=#{i:rho_i>=1},
      Omega_min(product mask) = N(2 sum_i rho_i + k_i), attained by k_i
      coordinate-axis layers, strictly below one d-dimensional box layer
      N prod_i(2 rho_i+1) whenever at least two radii are >=1;
(iv)  layout-minimized values are the declared orbit minima over Aut(G):
      V_cone_min^orb=min_M prod_i(2rho_i(M p)+1), etc.;
(v)   range cap u0: tau(C) >= max_i ceil(rho_i(M p)/u0_i),
      V_st(C) >= N max_i ceil(rho_i(M p)/u0_i), A(C) >= tau prod_i(2U_i+1);
(vi)  prod_i(2 rho_i(M p)+1) >= |supp p| for every layout (relabeling-robust).
```

**Proof.** (i) Induction as in §2.1 using componentwise triangle inequality
for circular distance; (ii) pick a support point achieving each `rho_i`; (iii)
expand `prod_i(1+2u_i) = 1+2 sum u_i + sum_{|I|>=2} 4 prod_{i in I} u_i` and
observe the double sum is `>= k(u)-1` (indeed each unit radius contributes at
least 1 in a cross term), giving the stated inequality; sum over layers and
minimize over presentations (axis layers attain); (iv) group action; (v)-(vi)
immediate from (i)-(ii) and support containment. `square`

**Certificates (`C02`).** `12` 2D product rows on tori up to `(7,7)` and `8`
3D symbolic product rows on `(4,4,4),(4,4,5),(5,5,5),(4,5,7)`:
`V_cone_min>=weight`, axis split strictly cheaper for all-positive radius
vectors, `0` failures. `Aut` enumeration exact on `(4,4),(4,5),(5,5),(4,7)`
(`|Aut|=...` computed in runner), `8` rows: `Vol_aut=|supp p|` for both
`P`-product and `Q`-product sides, `0` failures. Cone checks: `25` masks on
`n=2..4` and `16` Boolean rule compositions on `Z_4`, `0` failures.

---

## 3. Sharp separation theorem: boundary-only data vs causal data (`R18CACH-03`, proved)

**Setting.** For `n>=4` with `3` not dividing `n`, let
`P_n = 1+S+S^{-1}`, `Q_n = P_n^{-1} = D_k(S^3)` with
`k=floor((n-1)/3)`, `|supp Q_n|=2k+1`. Both are symmetric units; the tensors
are distinct for `n>=5` (`P_4=Q_4` identity edge; `n=5` is the degenerate
`(1,1)` tie).

**Theorem (all `n>=7`, `3` not dividing `n`).**

```
(i)   B(T_{P_n}) = B(T_{Q_n}) on all 2^{2n}-2 nonempty proper labeled cuts;
      lambda_{P_n}(A) = lambda_{Q_n}(A) pointwise; the flat Gram spectrum is
      x^{2^{|A|}-2^{lambda}}(x-2^{n-lambda})^{2^{lambda}}.
(ii)  Partial-transpose ranks coincide on every declared leg subset (and more
      generally on the declared labeled families; certified at n=5,7).
(iii) Every single-leg reduced boundary spectrum / LU-invariant built from B
      coincides; the tensors are distinct.
(iv)  Intrinsic one-layer radius: R_circ(P_n)=R_tw(P_n)=1 vs
      R_circ(Q_n)=R_tw(Q_n)=k;
      A_min: 1 vs k;
      Omega_circ: 3n vs n(2k+1);
      range-capped R0=1: P side attains (D,V,Omega)=(1,n,3n), Q side lower
      bounds (k, nk, 3nk) (strictly larger for k>=2);
      streaming memory (fixed layout): q_min(P_n)=4 vs
      q_min(Q_n)=2^{2 floor((n-1)/2)}; layout-minimized q_circ(P_n)=4 vs
      q_circ(Q_n)=2^{2k}.
(v)   Hence no function of B(T), and no function of the declared tuple
      (B(T), partial-transpose rank profile, single-leg LU invariants),
      determines any of these costs on the declared model class.
(vi)  The LU orbit is not itself a cost invariant on the ambient tensor space:
      a single-leg X gate preserves B and LU orbit but leaves the
      translation-invariant model class; within model G the LU subgroup
      preserving translation-invariant graph tensors is the complement
      subgroup, which preserves dep and all intrinsic costs.
```

**Proof.** (i) For symmetric invertible `P`, `C_P^perp = C_{P^{-1}}=C_{Q}`
(duality lemma: `(u,v) in C_P^perp` iff `u=P^T v`, hence
`(u,v)=(P^T w,w)`); `lambda_{C^perp}(A)=lambda_C(A)` for every labeled `A`
(standard rank-nullity on projections), and the Gram spectrum of the uniform
graph tensor depends only on `lambda(A)` and is flat with nonzero eigenvalue
`2^{-lambda}` of multiplicity `2^{lambda}`. Thus `B` is equal. (ii) The exact
rational ranks are computed from the partial transpose of `|T><T|`; the
explicit family rows certify equality at `n=5,7`. (iii) Immediate from (i).
(iv) The `P` formulas are elementary (`supp P` is a radius-1 ball); the `Q`
radius `k` follows from the `D_k(S^3)` structure and the ball-counting lower
bound `Lambda(Q)=k`; streaming `q_min` follows from the linear signed-span
formula (`2^{span}`) and the decimation minimizing the span to `2k`; capped
bounds follow from §2.1(iv). For `n=5` the pairs are in the same
`Aff(Z_5)`-decimation orbit and tie (`R=1` both sides). (v)-(vi) Logical
consequence and the defined scope of Model G. `square`

**Exact certificate table** (`data/results.json["separation"]["rows"]`;
selection; full `9` rows `n in {5,7,8,10,11,13,16,32,64}`):

| `n` | `k` | `R_circ` P/Q | `Omega_circ` P/Q | `q_min` fixed P/Q | `q_circ` P/Q | `R0=1` `D` Q lower |
|---|---|---|---|---|---|---|
| 5 | 1 | 1 / 1 (tie) | 15 / 15 | 4 / 16 | 4 / 4 | 1 (tie) |
| 7 | 2 | 1 / 2 | 21 / 42 | 4 / 64 | 4 / 16 | 2 |
| 8 | 2 | 1 / 2 | 24 / 48 | 4 / 64 | 4 / 16 | 2 |
| 10 | 3 | 1 / 3 | 30 / 90 | 4 / 256 | 4 / 64 | 3 |
| 11 | 3 | 1 / 3 | 33 / 99 | 4 / 1024 | 4 / 64 | 3 |
| 13 | 4 | 1 / 4 | 39 / 156 | 4 / 4096 | 4 / 256 | 4 |
| 16 | 5 | 1 / 5 | 48 / 240 | 4 / 16384 | 4 / 1024 | 5 |
| 32 | 10 | 1 / 10 | 96 / 960 | 4 / 2^30 | 4 / 2^20 | 10 |
| 64 | 21 | 1 / 21 | 192 / 4032 | 4 / 2^62 | 4 / 2^42 | 21 |

Duplicate labeled-cut certificates: exhaustive `1022` cuts at `n=5` and
`16382` cuts at `n=7`, `0` lambda mismatches; sampled `31,39,43,51` cuts at
`n=8,10,11,13`, `0` mismatches. Partial-transpose ranks exact on `4` leg
subsets at `n=5` and `n=7` (`8` rows), all equal (`0` failures). Note that the
*labeled* cut-rank slice data `r_C(A)` is **not** equal on the pair (it
separates the tensors and supports; e.g. `r_C` differences at `n=5,7`), which
is why the obstruction is for `B`/`lambda`/multiset slice data, not for the
full labeled slice rank function.

---

## 4. Transducer memory: Myhill-Nerode signature vs dep/width (`R18CACH-04`, proved)

**Model T_rule.** A reduced binary local rule on finite offsets `[a,b]`
(`a=min D`, `b=max D`, width `W=b-a`) is realized at declared causal delay
`d>=max(0,b)` by a deterministic streaming transducer with `L=d-a` bits of
state. Two `L`-bit past windows are Myhill-Nerode equivalent iff they emit
identical output sequences for every common future continuation; `q_f(d)` is
the class count, `q_min=q_f(max(0,b))` (delay monotonicity is proved in
committed `R18CM3-02` as text; our exact enumeration agrees on all declared
rules). The **suffix-profile signature** of a state `w` is the tuple of
cofactor truth tables of its suffixes, `Sig(w)=((P_r(suffix_r w))_{r=min(W,L)..1},
(present-window outputs when L>W))`; `q_min=|{Sig(w)}|`.

**Theorem.** `q_f(d)` (equivalently `q_min`) is exactly the number of distinct
Myhill-Nerode residual signatures; it is determined by the full rule truth
table and dependency window, and **not** determined by dependency interval,
dependency radius, or width alone. In particular:

```
(a)  every rule on the fixed window [0,2] (all 256) has profile_q = Mealy q
     at d0=2, with window-[0,2] distribution {1:4, 2:12, 3:96, 4:144}; the
     four q_min=1 rules are tt in {0,85,170,255}. Restricting all 256 rules
     to their dependency hull gives the hull census {1:8,2:20,3:88,4:140}
     (hull widths {0:8,1:20,2:228}, so 28/256 are not reduced in the declared
     hull sense);
(b)  reduced nonlinear counterexample pair at identical full dependency set
     {0,1,2} and width W=2: NOR3 (tt=1) has q_min=3 while tt=6 has q_min=4.
     On the unreduced declared window [0,2], tt=3 gives q_min=3 vs tt=60
     q_min=4, but tt=60 is linear and at their dependency hull [0,1] both
     have q_min=2, so this second pair is only a fixed-window illustration,
     not a reduced-rule nonlinear counterexample;
(c)  left-permutive rules f=z_0 xor g(z_1..z_W) have q_min=2^W for all W
     (all 20 rules with W<=2 certified);
(d)  AND-shift f_W=z_W xor z_0...z_{W-1} and OR-shift
     f_W=z_W xor prod(1-z_j) have q_min=W+1 for all W>=1;
(e)  threshold rules F(k)=[k>=theta] on [0,W] have
     q_min=C(W,theta-2)+C(W,theta-1)+C(W,theta), certified W<=6 all theta.
```

**Proof of (c) (left-permutive).** Fix delay `d0=max(0,b)=W`, so `L=W`. For
any state `w`, the cofactor profile at suffix length `r` is the truth table of
`u -> f(suffix_r(w) · u)`. If `f` is permutive in the first offset `a=0`, then
flipping the first bit of the suffix flips the cofactor; the suffix-profile
recovers `w` bit by bit from the family of cofactor tables, so `Sig` is
injective and `q_min=2^W`. Conversely non-permutive rules can also attain
`2^W` (e.g. many nonlinear rules in the 256-rule census), so permutivity is
sufficient not necessary. **Proof of (d) (AND/OR-shift).** For
`f_W=z_W xor prod_{j<W} z_j`, at suffix length `r` the cofactor is
`z_W xor (prod of remaining W-r variables)` if `suffix_r(w)=1^r`, and
`z_W` (an affine function of the newest bit) if `suffix_r(w)` contains a `0`.
Thus the full signature is determined solely by the number `t in {0,...,W}`
of trailing `1` bits in `w`; all `W+1` values are distinguished by the first
position where a `0` appears, so `q_min=W+1`. The OR-shift proof is the same
with `0` and `1` interchanged. **Proof of (e) (threshold).** Decompose the
states into absorbing low (`k<theta-1`) and high (`k>=theta`) classes and
exact/proximate boundary classes; the exact class count sums to
`C(W,theta-2)+C(W,theta-1)+C(W,theta)` by the hockey-stick identity. (Only
the `W<=6` rows are certified here; the proof is self-contained.)
`square`

**Exact bounded certificates (`C04`).** All `256` rules on the fixed window
`[0,2]` (hull census `{1:8,2:20,3:88,4:140}`; fixed-window census
`{1:4,2:12,3:96,4:144}`): `0`
profile-vs-Mealy failures; distribution above; `2` full-dependency
counterexample pairs. Family rows `W=1..6`: AND/OR-shift `q=W+1`, left-permutive
samples `q=2^W`, all threshold rows match the binomial formula, `0` failures.
All `20` left-permutive rules on `W<=2` have `q=2^W`. The four rules with
`q_min=1` on the fixed window `[0,2]` are `tt in {0,85,170,255}` (the two
constants and the two rules depending only on the newest input).

---

## 5. Algebraic boundary-data characterization (`R18CACH-05`, proved)

**Labeled-slice convention.** The separating labeled slice data is the
cut-rank vector `r_C(A)` over all labeled cuts; the labeled `lambda` vector
alone is coarser (at `n=5` it has only 10 classes for 15 units, five
singletons), and the complete spectrum `B` is coarser still on the matched
pair. For `T_C` the partial-transpose rank on a cut `A` is
`rank(PT_B(|T><T|))=2^{2 lambda_C(A)}`: the bipartite operator has Schmidt
rank `2^{lambda_C(A)}` and PT rank is its square, so equality follows from
`lambda` equality on every audited subset/all cuts (exhaustively `n=5`,
1022 subsets; structurally all `n`).

**Theorem (dual graph-code identity; all units `p in R_n`).** Define
`tau(p)=rev(p^{-1})` (`rev(S^e)=S^{-e}`). Then:

```
(i)   C_{tau(p)} = C_p^perp  as subspaces of GF(2)^{2n};
(ii)  tau(tau(p)) = p and tau(pq)=tau(q) tau(p) (involutive anti-automorphism);
(iii) tau maps symmetric p to p^{-1}; weight is NOT preserved in general
      (Rule-150 P_n/Q_n weights 3 vs 2k+1);
(iv)  the labeled graph code C_P determines P uniquely: for every input basis
      e_i there is a unique y with (e_i,y) in C_P, and y=Pe_i; each column
      recovers the rule mask p.
```

**Proof.** `(u,v) in C_P^perp` iff `u·x+v·Px=0` for all `x`, i.e.
`u=P^T v`, i.e. `(u,v)=C_{(P^T)^{-1}}`. Since `P^T` is the circulant of
`rev(p)`, `(P^T)^{-1}` is the circulant of `rev(p)^{-1}=rev(p^{-1})=tau(p)`.
(ii) `rev` is an involutive automorphism of `R_n` and inversion is an
anti-automorphism, so `tau^2=id` and `tau(pq)=rev(q^{-1})rev(p^{-1})=tau(q)tau(p)`.
(iii) If `p=rev(p)` then `P^T=P`, so `tau(p)=p^{-1}`; weight can change because
`rev(p^{-1})` need not have the same support size as `p`. (iv) The graph of a
linear map is a function: each input `x` has a unique output `Px`, in
particular each basis vector recovers one column. `square`

**What is determined by what.**

* **Support/decimation orbit** determines `R_circ`, `R_tw`, `Lambda`, hence
  `Omega_circ`, `Omega_tw`; the affine orbit (with translations) determines
  `sigma^*`. Certified on `788` unit/orbit checks `n<=8`, `0` failures.
* **Weight alone does NOT determine `R_circ`:** in `R_5`, `p=19` (`P_5`) and
  `p=7` both have weight `3`, `Lambda=1`, `R_tw=1`, but `R_circ=1` vs `2`
  and `Omega_circ=15` vs `25`.
* **Unlabeled multiset of cut ranks does NOT determine `R_circ`:** exact
  `n=5` census: one multiset slice class of size `10` contains masks
  `{7,11,13,14,19,21,...}` with `R_circ in {1,2}` (e.g. `19` vs `7`), while
  the full *labeled* cut-rank vector `(r_C(A))_A` is all-singleton at
  `n=4,5` (`8/8`, `15/15` classes) — a bounded observation only; whether it
  determines the support orbit for all `n` is open (`Q1`).
* **Boundary spectrum `B(T)` / `lambda`** does not determine the support
  orbit or any causal cost (§3).
* **Bounded census `4<=n<=8`** (`224` units, `788` orbit checks, `0`
  failures): labeled graph code recovers every unit; dual pairs
  `(p,tau(p))` counted; decimation orbit counts and cost-tuple counts
  recorded in `algebraic.census_rows`; weight classes with multiple
  `R_circ` occur already at `n=5`.

---

## 6. Machine-readable characterization ledger (`R18CACH-06`)

`data/results.json["characterization_ledger"]` contains `8` determination
laws `D1..D8`, `6` obstructions `O1..O6` and `5` open conjectures `Q1..Q5`:

* **Laws** `D1..D3`: cost determination (§2); `D4..D5`: transducer memory and
  all-width formulas (§4); `D6..D7`: dual graph code, support orbit and
  negative counterexamples (§5); `D8`: boundary-spectrum obstruction (§3).
* **Obstructions**: `O1` spectral blindness; `O2` partial-transpose/LU
  invariant blindness; `O3` layout/twist scope; `O4` degeneracies (`n=4`,
  `n=5`, `3|n`, `n=2`); `O5` nonlinear orientation asymmetry; `O6` dD
  axis-split and CRT no-go.
* **Open / conjectural**: `Q1` whether labeled cut-rank slice data determines
  support orbit/costs for all `n`; `Q2` common-layout uncertainty sharpness
  (inherited open set); `Q3` general nonlinear `q_min` beyond proved classes;
  `Q4` exact `Omega_min` for non-product dD masks; `Q5` whether any finer
  LU-invariant boundary functional determines cost.

No universal characterization is claimed; the ledger records precise proved
laws, explicit obstructions, and the exact unresolved conjectures.

---

## 7. Provenance, certificates, reproduction, residual risks (`R18CACH-07`)

**Primary provenance (`data/results.json["sources"]`).**
* **CULIK1987** — Karel Culik II, "On Invertible Cellular Automata",
  *Complex Systems* 1 (1987) 1035–1044, PDF
  `https://wpmedia.wolfram.com/sites/13/2018/02/01-6-1.pdf`, fetched
  (`my1b6f9lizcp0a`): Theorem 2 decidable invertibility for 1D CA, Theorem 3
  inverse rule iff invertible. Context only; no cost/boundary theorem
  imported.
* **WEBSEARCH_CONTEXT** `my1b64ku73d0le`: local unitaries preserve
  partial-transpose spectrum; Myhill-Nerode residual characterization;
  graph cut-rank/entanglement background; snippets only, no theorem imported.
* **Committed sibling text only** (never imported/edited):
  `round18_ca_spacetime`, `nonlinear`, `bridge`, `general`, `analytic`,
  `intrinsic2`, `process2`, `memory3`, `nonlinear3`, `2d`, `multirule`,
  `composition4`, `nonlinear4`, `higherdim`, `bridge_audit`.

**Certificate inventory (`C01-C12`).** Cost theorem: `10` cyclic rows, `224`
unit order checks, `20` dD product rows, `8` Aut rows, `25` cone masks,
`16` Boolean compositions, `21` capped rows. Separation: `9` family rows
`n<=64`, exhaustive `1022` + `16382` labeled cuts, `31+39+43+51` sampled
cuts, `8` exact rational PT rank rows, `3` output-complement LU checks.
Transducer: `256` rules `[0,2]`, `2` counterexample pair classes, `6` family
rows (`W<=6`), `20` left-permutive rules. Algebra: `5` census rows `224`
units, `788` orbit checks, graph-code recovery `224/224`, `n=5` slice
multiset collapse, labeled cut-rank classes `8/8` and `15/15`. All 12 checks
pass; runner ~2 s; `data/results.json` no floats; deterministic reruns
byte-identical; manifest hashes all owned files plus test.

**Residual risks / honest limits.**
1. Bounded scans certify only declared caps; all-`n` statements are the
   analytic theorems of §§2–5 and are kept separate from finite certificates.
2. `n=4` is the identity edge (`P_4=Q_4`); `n=5` is a degenerate `(1,1)` tie
   (`Q_5` in the decimation orbit of `P_5`); strict separation starts `n>=7`
   (the theorem statement says `n>=7`, rows include `n=5` marked tie).
3. The boundary/PT/LU-invariant obstruction is for the declared invariant
   profile (complete `B`, lambda, PT ranks, single-leg reduced spectra); the
   **labeled** slice rank function `r_C(A)` can separate the pair, and whether
   it determines costs for all `n` is open (`Q1`).
4. `tau` does **not** preserve weight (draft assumption refuted; Rule-150
   weights `3` vs `2k+1`).
5. Nonlinear `q_min` has closed forms only for left-permutive, AND/OR-shift
   and threshold classes; general nonlinear rules remain open.
6. `Omega_min` for d-dimensional non-product masks is open; only product
   masks have the exact axis-split formula in a fixed layout.
7. No quantum/SR/physics, biological/agency, matrix-multiplication/`omega>2`
   or completed-theory claim; no static-to-causal bridge beyond the proved
   obstructions.
