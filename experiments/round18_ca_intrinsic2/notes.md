# Round-18 Wave-8 lane `round18_ca_intrinsic2` — refined intrinsic (layout-invariant) cellular-spacetime cost calculus

Owner `round18-ca-intrinsic2` · round 18 · claim prefix **`R18CI2-`** · base
commit `47a5794` · owned paths `experiments/round18_ca_intrinsic2/**` and
`tests/test_round18_ca_intrinsic2.py`.

```
python3 -m experiments.round18_ca_intrinsic2.run_all        # ~3 s, 12/12 checks
python3 -m pytest -q tests/test_round18_ca_intrinsic2.py    # exact assertions
```

All central arithmetic is exact: Python integers, GF(2) bit-mask cyclic
polynomials in `R_n = GF(2)[S]/(S^n+1)`, exact extended Euclid over GF(2)[S],
exact integer enumeration, exact GF(2) cut ranks. **No floating point, no
randomness, no wall clock, no third-party import, no sibling-lane import**
(static AST scan, check `C11`). Bounded scans certify only their declared caps
(`data/results.json["conventions"]["caps"]`); every all-`n` statement is
proved analytically below. Status labels: **proved**, **certified (bounded
exact)**, **open**, **corrected/attested**.

Startup `web_search` response id **`my0zfjuy5h6hbh`**; primary-source
`fetch_content` response id **`my0zfpf0cs3dw8`** (`HSMR2019` repository PDF
full text, `TAO2005` abstract). Exact URLs/DOIs/theorem numbers/caveats in
`data/results.json["sources"]` and §12. Sibling lanes are read only as
committed text, never imported or edited.

---

## 0. Position: what this lane adds and what it corrects

The committed Wave-5 lane `round18_ca_analytic` (`R18CAA-`) defined an
intrinsic cost calculus with `R^*(p) = min_m ell(m*supp p)//2`, `Lambda(p) =
w//2`, proved the s-window inverse theorem (`R18CAA-02`), the radius-0/1
classification, the layout-wise width uncertainty `rho_m(p)+rho_m(q) >=
ceil(n/2)`, intrinsic non-subadditivity of `R^*`, the `P_11^4` collapse and
intrinsic streaming memory `2^{sigma^*}`. The general lane
`round18_ca_general` (`R18CAG-`) separately distinguished `rho_circ` (no
output twist) from `rho_span` (output twist allowed) and proved
`rho_span <= rho_circ <= rho`, layout-invariant repeated-execution
(Frobenius) collapse and non-subadditivity of `rho_circ`/`rho_span`.

This lane refines the intrinsic calculus and pushes it into the open
questions listed by `R18CAA` (`O6`) and the heterodox audits (`Q4`):

1. **Two exact intrinsic range coordinates (`R18CI2-01/02`, `R18CI2-11`).**
   `R_circ(p) = min_{m in U_n} rho(phi_m(p))` is the exact minimum causal
   dependency radius over the *cell-relabeling orbit* of the graph tensor
   `T_p`; `R_tw(p) = min_{m in U_n, t in Z_n} rho(S^t phi_m(p)) =
   min_m ell(m*supp p)//2` adds a boundary output shift `S^t` and is exactly
   the committed `R18CAA` `R^*`. We prove
   `Lambda(p) <= R_tw(p) <= R_circ(p) <= rho(p)`,
   `R_circ(S^t) = gcd(t,n)` for monomials (`0` for `t=0`), `R_tw(S^t)=0`,
   and show the two coordinates differ on a large fraction of masks
   (`6,12,16,42,94,128,376` masks for `n = 4,...,10`). Only the identity
   `p=1` has an empty `tau=0` presentation of cost `0` in the untwisted
   coordinate; the committed "all monomials cost 0" convention holds only
   under the twist `R_tw=0`. **No separation in `R18CAA` is affected**:
   `R_circ = R_tw` on every s-window / dilation / Rule-150 pair used there
   (certified `s in {3,5,7}, n<=40`, all 16 Rule-150 rows).
2. **s-window / AP-arc certificates + prior-art correction (`R18CI2-03`,
   `R18CI2-12`).** The committed `R18CAA-02` statement wrote `q_s = 1 + A`
   for `k` odd; the correct mask is `q_s = A xor U` where `U` is the full
   mask `sum_{e=0}^{n-1} S^e` (as in `R18CAA`'s own proof and code). The
   primary source fetch shows **HSMR2019 Theorem 1 already gives the inverse
   dipolynomial of every `(2R+1)`-cyclic rule** with `(N,n)=1` (our `p_s`
   up to centering), so the committed novelty statement for the general
   s-window inverse polynomial is narrowed to the intrinsic/layout content.
   We re-certify 82 s-window rows and the `R_circ=R_tw` coincidence.
3. **Dilation functor (`R18CI2-04`).** For every divisor `d | n`, `M=n/d`,
   the endomorphism `phi_M(S^e)=S^{Me}` lifts polynomial identities modulo
   `S^d+1` to modulo `S^n+1`. This produces new *all-n* matched pairs in
   rings with `3 | n` (where Rule 150 is not a unit), with exact
   `ell^*_n(phi_M x) = M(ell^*_d(x)-1)+1`,
   `R_circ_n(phi_M x)= M R_circ_d(x)`,
   `R_tw_n(phi_M x)= floor((M(ell^*_d(x)-1)+1)/2)`, ratio
   `floor((d-1)/3)` for the Rule-150 base, maximal dilation ratio
   `floor((d_max-1)/3)` with `d_max = n/3^{v_3(n)}`, and exact common-layout
   scaling `Sigma^*_n(phi_M p, phi_M q) = M Sigma^*_d(p,q)`. Hence
   `Sigma^*_n = ceil(n/2)` whenever `d` is even and `3` does not divide `d`
   (all-n equality family for `n=12,24,30,36,42,48,60,...`).
4. **Radius-1 classification sharpened (`R18CI2-05`).** `R_circ(p)=1` iff
   `p = 1+S^m+S^{-m}` (no translate), count `|U_n|/2`; `R_tw(p)=1` iff a
   translate of such, count `n|U_n|/2`; both exist iff `3` does not divide
   `n`; the inverse radius is `floor((n-1)/3)`; no pair has both sides `1`
   for `n>=6` (`n=4,5` are degenerate `(1,1)` pairs). Minimum sum with a
   side of range `1` is exactly `1+floor((n-1)/3)`.
5. **Width-uncertainty sharpness (`R18CI2-06`).** The inherited lower bound
   `Sigma^* = min_m (rho_m(p)+rho_m(q)) >= ceil(n/2)` is **not sharp** at
   `n in {6,9,15,18}` (exact minima `4,6,9,10` vs `3,5,8,9`, gap `1`,
   verified by an exhaustive early-stop enumeration for `n=4..24` whose
   exhaustiveness is proved). Equality holds at all other `n<=24`, including
   `n=12,21,24`; `n=21` attains equality by a non-dilation pair. The
   general characterization is open.
6. **Communication-volume uncertainty (`R18CI2-07`).**
   For every common layout `m`, `Omega_m(p)+Omega_m(q) >= n(2ceil(n/2)+2)`
   (`n(n+2)` even, `n(n+3)` odd), sharp for Rule 150 (`3∤n`) and for all
   even-`d` dilation pairs; 3776 layout checks, 0 violations.
7. **Composition non-subadditivity is not a layout artifact (`R18CI2-08`).** `R_circ`, `R_tw`, `Lambda` (**relabeling-robust,
   `S_n`-invariant**), `Omega_circ`, `Omega_tw`, `sigma^*`/states^* all fail
   subadditivity, with one universal non-monomial witness `n=10, p=7, q=73,
   pq=511` (`R_circ 2+2->5`, `R_tw 1+1->4`, `Lambda 1+1->4`, `sigma 2+2->8`,
   `Omega_circ 60<90`, `Omega_tw 60<90`). The simplest witness is a monomial
   shift `S*S^3=S^4` in `R_8`: `R_circ 1+1->4=gcd(4,8)`. Layout-wise
   `rho_m` stays subadditive (82122 checks, 0 violations); the positive law
   `Lambda(pq) <= floor(w(p)w(q)/2) <=
   floor((2Lambda(p)+1)(2Lambda(q)+1)/2)` survives (55371 checks, 0
   failures). `R_circ`/`R_tw` have **no** weight-only upper bound
   (`R_circ(S^4)=4 > w//2=0` in `R_8`).
8. **Repeated execution: all-n Frobenius formula (`R18CI2-09`).** In characteristic 2, `P_n^{2^a} = 1+S^{2^a}+S^{-2^a}`.
   Writing `n=2^e m` (`m` odd, `3` not dividing `n`):
   - if `m=1` (`n=2^e`): `R_circ=R_tw=2^a` for `0<=a<=e-2` and
     `P_n^{2^a}=1` (collapse to identity, cost `0`) for `a>=e-1`;
   - if `m>1`: `R_circ=R_tw=2^a` for `a<e` and `R_circ=R_tw=2^e` for `a>=e`;
   - for odd `n` (`e=0, m=n>1`): `R_circ(P_n^{2^a})=1` and
     `R_circ(Q_n^{2^a})=floor((n-1)/3)` for **all** `a>=0`.
   Hence every intrinsic coordinate is periodic along `k=2^a`; no intrinsic
   linear repeated-execution amplification theorem can hold.
9. **Range-capped coordinates break the uncapped tie (`R18CI2-10`).**
   Uncapped depth `1`, spacetime volume `n` and depth-1 peak memory `0` tie.
   For any range cap `R0>=1`, the model-G causal cone gives
   `D_star_R0 >= ceil(R_circ/R0)`,
   `V_star_R0 >= n ceil(R_circ/R0)`,
   `Omega_star_R0 >= n(2R_circ+ceil(R_circ/R0))` and `A_star_R0 >= R_circ`.
   When `R_circ <= R0` a single layer attains `D=1, V=n, Omega=n(2R+1),
   A=R^circ`. For the Rule-150 pair (`3∤n`), the `P_n` side attains
   `(1, n, 3n)` exactly for all `R0>=1`, while the `Q_n` side lower bounds
   `(ceil(k/R0), n ceil(k/R0), n(2k+ceil(k/R0)))` (`k=floor((n-1)/3)`)
   strictly exceed the `P` side for `n>=7`. Range-capped depth, spacetime
   volume and communication volume therefore separate extensively; exact
   `Q`-side attainment is open (radius-1 depth `D_1` can be much larger).
10. **Honest negatives preserved.** Bare support-product uncertainty
    `|supp p||supp q| >= n` is **false** (`n=12`: `3*3=9<12`); `R^*` and
    `Lambda` are not resource monotones; `sigma^* = ell^*-1` is certified
    only for units `n<=10`; `R^*=2` is not classified; no nonlinear intrinsic
    matched pair, no higher-dimensional/product-ring claim; no quantum/SR/
    physics or `B`-based static-to-causal bridge.

---

## 1. Declared conventions, refined coordinates, caps (`R18CI2-01`)

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| ring | `R_n = GF(2)[S]/(S^n-1) = GF(2)[S]/(S^n+1)`, `n>=2`; mask bit `e` is coefficient of `S^e` |
| transfer polynomial | circulant `P` with `P[i][j]=p[(j-i) mod n]`, `(Px)_i = sum_e p_e x_{i+e}`; `(pq)_e` is rule composition |
| tensor | `T_P = sum_{x in {0,1}^n} |x>_{x_0..x_{n-1}} tensor |P x>_{y_0..y_{n-1}}`, amplitudes `1` over `Q` |
| complete profile `B(T)` | exact eigenvalue multiset of `rho_A(T)=Tr_{A^c}|T><T|/<T,T>` on every nonempty proper labeled leg subset `A` of the `2n` legs |
| model G costs | `tau`, `R=max R_s`, `Sigma=sum R_s`, `A=R*tau`, `Omega=n(2Sigma+tau)`, `V=n*tau`, `M_peak=n` if `tau>=2` else `0` (inherited `R18CA`/`R18CAA` declaration, cited as text) |
| `rho(p)` | `max_{e in supp p} min(e,n-e)`; layout-fixed causal dependency radius (`rho(1)=0`) |
| `R_circ(p)` | `min_{m in U_n} rho(phi_m(p))`; **untwisted** tensor-orbit intrinsic range |
| `R_tw(p)` | `min_{m in U_n, t in Z_n} rho(S^t phi_m(p)) = min_m ell(m*supp p)//2`; **boundary-shift twisted** intrinsic range (equals `R18CAA` `R^*`) |
| `Lambda(p)` | `ceil((|supp p|-1)/2)=weight//2`; invariant under all `S_n` |
| `ell(S)` | cells of shortest cyclic interval containing `S`; `ell^* = min_m ell(m*supp p)` |
| `sigma^*` | min over `(m,t)` of Model-T causal span `max(0,max signed)-min signed`; `ell^*-1 <= sigma^* <= 2R_tw` (inherited `R18CAA` L3); certified `sigma^* = ell^*-1` for units `n<=10` (`C11` remark) |
| range-capped | `D_star_R0 >= ceil(R_circ/R0)`, `V_star_R0 >= n ceil(R_circ/R0)`, `Omega_star_R0 >= n(2R_circ+ceil(R_circ/R0))`, `A_star_R0 >= R_circ`; equality `D=1,V=n,Omega=n(2R+1),A=R` attained whenever `R_circ<=R0`; `R0<R_circ` attainment open |
| monomials | `R_circ(S^t)=gcd(t,n)` (`0` if `t=0`), `R_tw(S^t)=0`; only `p=1` has empty `tau=0` presentation, all costs `0`, in the untwisted coordinate |
| dilation | for `d|n`, `M=n/d`: `phi_M(S^e)=S^{Me}` endomorphism of `R_n`, `phi_M(S^d+1)=S^n+1` |
| arithmetic | Python `int` bit masks, `math.gcd`, extended Euclid over GF(2)[S], exact integer enumeration/cut ranks; no float/RNG/clock/third-party/sibling import |

**Why two coordinates.** The rank-one circulant `P` is conjugation-invariant
under cell translations `i -> i+t`, so the *tensor* relabeling orbit of
`T_p` under `Aff(Z_n)` is `{T_{phi_m(p)} : m in U_n}` (no shifts); its
minimum causal radius is `R_circ`. Translating the *rule* polynomial
`p -> S^t p` multiplies `P` by a cyclic output shift, i.e. it is a
boundary-leg twist, not a cell relabeling; allowing it gives
`R_tw <= R_circ`. The committed `R18CAA` coordinate `R^*` is `R_tw`. We
report both everywhere and prove all new separation statements for `R_circ`
(hence also for `R_tw` where they coincide).

**Degeneracies.**
* `p=1` (identity): empty `tau=0` presentation, all costs `0` in both
  coordinates.
* `p=S^t` (`t!=0`): `R_circ=gcd(t,n)>=1` untwisted, `R_tw=0` twisted; a
  non-identity shift is *not* the identity tensor.
* `n=4`: `P_4=Q_4`, self-inverse; `R_circ=R_tw=1` both sides; `(1,1)` pair.
* `n=5`: `Q_5` is a decimation of `P_5`, both `R_circ=R_tw=1`; layout-fixed
  `rho(P_5)=1`, `rho(Q_5)=2` is a coordinate artifact.
* `3 | n`: `P_n` is not a unit; no `R_circ/R_tw = 1` unit exists.

**Declared caps** (`results.json["conventions"]["caps"]`):
coordinate census `n<=10`; s-window `s in {3,5,7}, n<=40`; dilation
`n<=60`; general-s dilation `s in {3,5,7}`, `d<=16`, `M in {2,3}`;
dilation sampled spectra `n in {12,15,20,21,24,30}` (`|A|<=2` for `n<=16`,
`|A|<=1` otherwise); radius-1 census `n<=12`; uncertainty min table
`n=4..24`; communication-volume all-unit checks `n<=10`; composition
exhaustive `n<=8`; positive bounds `n<=9`; Frobenius formula 21 `n` values
`<=64`, `a<=6`; power tables `n in {5,7,8,10,11,13,14,16}`, `k<=6`;
range-capped 16 `n` values.

---

## 2. Coordinate theorem and census (`R18CI2-02`)

**Theorem (proved, all masks).** For every `p in R_n`:

```
(i)    Lambda(p) <= R_tw(p) <= R_circ(p) <= rho(p) ;
(ii)   R_tw(p) = min_{m in U_n} min_{t in Z_n} rho(S^t phi_m(p))
               = min_{m in U_n} ell(m*supp p)//2 ;
(iii)  for p = S^t:  R_circ(S^t) = 0 if t=0 else gcd(t,n) ;  R_tw(S^t)=0 ;
(iv)   R_circ(p)=0 iff p=1 ;  R_tw(p)=0 iff p is a monomial S^t ;
(v)    R_circ and R_tw are U_n-decimation invariant; R_tw is also
       translation invariant, R_circ is not.
```

**Proof.**
(i) For any mask `x` of weight `w`, a cyclic ball of radius `R` contains at
most `2R+1` cells, so `rho(x) >= ceil((w-1)/2) = w//2 = Lambda(x)`; weight
is preserved by every `phi_m`, so the same bound holds for every term of the
minima defining `R_circ`, `R_tw`, giving `Lambda <= R_circ` and
`Lambda <= R_tw`. `R_tw <= R_circ` because `t=0` is allowed; `R_circ <= rho`
because `m=1` is allowed.
(ii) First, for any nonempty support `S` with shortest cyclic interval length
`ell`: `min_t rho(S+t) = ell//2`. Upper bound: translate the interval to the
centred position `{-r,...,r}` (`ell=2r+1`) or `{-r,...,r-1}` (`ell=2r`),
giving radius `r = ell//2`. Lower bound: a translate of radius `<=R` is
contained in a ball of `2R+1` cells, so `2R+1 >= ell` when `ell<n` (and
`R>=floor(n/2)=ell//2` when `ell=n`), hence `R >= ceil((ell-1)/2)=ell//2`.
Combining with the definition of `R_tw` gives (ii).
(iii) `supp(S^t)={t}`; for any unit `m`, `supp(phi_m(S^t))={mt mod n}` is a
singleton, so `ell=1` and `R_tw=0`. For `R_circ`, `rho(phi_m(S^t)) =
||mt||_n`; for `t!=0` with `d=gcd(t,n)`, the residues `mt mod n` (`m in U_n`)
are exactly the residues with gcd `d` (surjectivity of `U_n -> U_{n/d}`:
given a unit `a mod n/d`, choose `t_p mod p` avoiding one residue for each
prime `p|n, p∤n/d`, CRT, and set `b=a+(n/d)t`), so the minimum circular norm
is `d*1 = d` (`u=1`). For `t=0` the mask is `1` and `rho=0`.
(iv) `R_tw=0` iff `ell(m*supp p)=1` for some `m`, iff `|supp p|=1`, i.e.
`p` is a monomial `S^t`. `R_circ=0` iff `rho(phi_m p)=0` for some `m`, iff
`supp(phi_m p) subset {0}`; weight is preserved, so weight `1` and support
`{0}`, hence `phi_m p = 1` and `p=1` (a nonzero monomial `S^t`, `t!=0`, has
`rho(phi_m S^t)=gcd(t,n)>=1` by (iii)).
(v) Immediate from the group action (`m -> mm'` permutes `U_n`) and
translation invariance of `ell`; `R_circ(S^4)=4` vs `R_circ(S^3)=1` in `R_8`
shows `R_circ` is not translation invariant. `square`

**Bounded certificate (`C02`).** All units for `4<=n<=10` satisfy the order
`Lambda <= R_tw <= R_circ <= rho`, the twist formula (ii), and the monomial
formulas (iii); 0 failures. Difference counts `R_circ != R_tw`:

| `n` | units | `R_circ != R_tw` | first non-monomial example |
|---|---|---|---|
| 4 | 8 | 6 | `p=7`: `R_circ=2`, `R_tw=1` |
| 5 | 15 | 12 | `p=7`: `2 vs 1` |
| 6 | 24 | 16 | `p=11`: `3 vs 2` |
| 7 | 49 | 42 | `p=7`: `2 vs 1` |
| 8 | 128 | 94 | `p=7`: `2 vs 1` |
| 9 | 189 | 128 | `p=11`: `3 vs 2` |
| 10 | 480 | 376 | `p=7`: `2 vs 1` |

`sigma^* = ell^*-1` was additionally certified for all units `n<=10`
(`898` checks, 0 violations; this is the same relation as `R18CAA`'s
`n<=12` certificate, re-run here without importing the sibling lane).

---

## 3. s-window / AP-arc pairs and `R_circ = R_tw` (`R18CI2-03`, `R18CI2-12`)

**Setting.** `p_s = 1+S+...+S^{s-1}` (odd `s>=3`, `gcd(s,n)=1`, `s<=n`),
`t=s^{-1} mod n in [1,n-1]`, `k=(st-1)/n in {1,...,s-1}`. Centred
representative `p_s^{sym} = sum_{e=-(s-1)/2}^{(s-1)/2} S^e = S^{-(s-1)/2}
p_s`; it is symmetric (`p_e=p_{-e}`).

**Theorem (all `n`, restatement of `R18CAA-02` with correction).**

```
(i)   p_s is a unit iff gcd(s,n)=1 ;
(ii)  with A = sum_{j=0}^{t-1} S^{s j}:
        q_s = A                      if k is even,
        q_s = A xor U (complement)   if k is odd,  U = sum_{e=0}^{n-1} S^e ;
(iii) |supp q_s| = L = t (k even) or n-t (k odd); L odd; supp(q_s) is an
      arithmetic-progression arc {s j mod n : j in J} (J a cyclic interval) ;
(iv)  R_tw(p_s^{sym})=(s-1)/2, R_tw(q_s^{sym})=(L-1)/2 ;
(v)   R_circ(p_s^{sym})=(s-1)/2, R_circ(q_s^{sym})=(L-1)/2 for the declared
      s in {3,5,7}, n<=40 (bounded certificate), and for all n when s=3
      or when the pair is a dilation of a smaller s-window pair (§4) ;
(vi)  for s=3 (Rule 150): L=2 floor((n-1)/3)+1,
      R_circ=R_tw=(1, floor((n-1)/3)) for all n>=4 with 3 not dividing n ;
      P_n^{sym}=1+S+S^{-1}, Q_n=P_n^{-1} symmetric, matched spectra.
```

**Proof.** (i) `(1+S)p_s = 1+S^s` telescopes; `gcd(1+S^s,S^n+1)=S^{gcd(s,n)}+1`,
so `p_s` is coprime to `S^n+1` iff `gcd(s,n)=1` (dividing out `1+S`).
(ii) Over `GF(2)[S,S^{-1}]`, `p_s A = sum_{i=0}^{s-1} sum_{j=0}^{t-1}
S^{i+js} = sum_{m=0}^{st-1} S^m = sum_{m=0}^{kn} S^m` since every `m` has the
unique representation `i+js` (`0<=i<s`). Reducing mod `S^n+1` in
characteristic 2: residue `0` gets `k+1` terms and each `r in [1,n-1]` gets
`k` terms, so `p_s A = (k+1 mod 2)*1 + (k mod 2)*(U+1) = 1 + (k mod 2) U`.
If `k` is even, `p_s A=1`; if `k` is odd, `p_s A=1+U` and `p_s U = p_s(1)U =
U` (weight `s` odd), so `p_s(A xor U)=1+U+U=1`. (iii) The exponents `s j`
(`0<=j<t`) are pairwise distinct since `gcd(s,n)=1`; `supp A` has size `t`;
for `k` odd, `A xor U` is the complement of size `n-t`. In both cases
`supp(q_s)={s j mod n : j in J}` with `J` a cyclic interval (of length `t` or
`n-t`); `L` is odd because `p_s(1)q_s(1)=1` and `p_s(1)=1`. (iv) `Lambda`
lower bound gives `R_tw >= Lambda`; `p_s^{sym}` has support in the ball
`[-(s-1)/2,(s-1)/2]`, so `R_tw <= (s-1)/2`, giving equality; for `q_s^{sym}`
the decimation `phi_t` maps `supp(q_s)` onto the interval `J` of length `L`,
whose centred translate has radius `(L-1)/2` (Lemma in §2(ii)); `Lambda(q_s)=
L//2=(L-1)/2`, giving equality. (v) For s-window pairs the centred
representative already attains `rho(p_s^{sym})=(s-1)/2` and a decimation
attains `rho(q_s^{sym})=(L-1)/2` (verified over the declared cap); for
`s=3`, `P_n` is centred and `Q_n` is a decimation of the ball of radius `k`;
lower bound `R_circ >= Lambda = k` gives equality for all n; dilations in §4
preserve equality. (vi) For `s=3` substitute `k=(3t-1)/n`; solving
`3t = 1+kn` gives `L=2m+1` with `m=floor((n-1)/3)` in both residue classes
`n=3m+1` (`t=2m+1`, `k=2`, `L=t=2m+1`) and `n=3m+2` (`t=m+1`, `k=1`,
`L=n-t=2m+1`). Symmetry of `P_n` and `Q_n`: `P_n` visible; `P_n Q_n=1` and
`P_n^{T}=P_n` imply `Q_n^{T}=(P_n^{-1})^{T}=(P_n^{T})^{-1}=Q_n`. `square`

**Correction of notation.** The committed `R18CAA-05` claim/notes summary
wrote `q_s = 1+A` for `k` odd; `1+A` would only toggle exponent `0` and
would not be the complement. The correct formula is `A xor U` (the all-ones
mask `U`), which is what the `R18CAA` proof and code actually use. No
numerical result changes.

**Prior-art correction (HSMR2019 Theorem 1).** The fetched primary source
(Hernández Serrano & Martín del Rey, *Appl. Math. Comput.* 357 (2019)
23–34, DOI `10.1016/j.amc.2019.03.060`) proves in **Theorem 1**: for
`N=2R+1`, `n=Nk+r`, `r<=R`, `(N,n)=1`, the inverse transition dipolynomial
is `T~_n(x) = D^N_b(x^N) mod x^n-1` with `b=n+Nt-r r'` from their CES
algorithm (and Corollary 4 the `r=R,R+1` case, Theorem 4 the Rule-150 case
`D_k(x^3)`). This covers every `(2R+1)`-cyclic rule, i.e. our s-window
`p_s` up to centering/translation. Hence the inverse-polynomial closed form
for general `s` is **prior art**; our new content is the equivalent k-parity
AP-arc description, the exact intrinsic radii `(s-1)/2` and `(L-1)/2`, the
`R_circ=R_tw` coincidence on the family, and the dilation/uncertainty/
composition/power results.

**Bounded certificate (`C03`).** `82` rows `s in {3,5,7}`, `4<=n<=40`,
`gcd(s,n)=1`, `s<=n`: `p_s q_s=1`, `q_s` equals `A` or `A xor U`, support
size `L`, `q_s(1+S^s)=1+S` (annihilator identity), `R_circ=R_tw=(s-1)/2`
and `(L-1)/2` — 0 failures. Rule-150 rows for the 16 `n in {5,7,8,10,11,
13,14,16,19,23,25,32,47,53,59,64}`: `R_circ=R_tw=(1, floor((n-1)/3))` —
0 failures. Example rows: `s=3,n=11`: `t=4, k=1, L=7, R=(1,3)`;
`s=5,n=19`: `t=4,k=1,L=15,R=(2,7)`; `s=5,n=37`: `t=15,k=2,L=15,R=(2,7)`
(so the `s=5` pair has `R_circ` sum `9 < 13 = 1+floor(36/3)` of Rule 150 at
`n=37`; see §6 open note); `s=7,n=20`: `t=3, k=1, L=17, R=(3,8)`.

**Bare support-product uncertainty is false.** There is no valid
`|supp p| |supp q| >= n` bound: in `R_12` the pair `p=67=(1+S+S^6)`,
`q=3088` (`3088 = S^4+S^5+S^11`? verified `pmul(p,q,12)=1`) has
`3*3 = 9 < 12`; generally `w(pq)` can be much smaller than `n` because
`GF(2)` coefficients cancel mod 2. (Consistent with Tao/Meshulam being
complex Fourier statements.)

---

## 4. Dilation functor (`R18CI2-04`)

**Definition.** For `d | n` and `M=n/d`, `phi_M: R_n -> R_n`,
`phi_M(S^e)=S^{Me mod n}`. It is a ring endomorphism (exponent map is additive
and multiplicative mod `n`) and `phi_M(S^d+1)=S^{Md}+1=S^n+1`.

**Lemma (identity lifting).** If `a b = 1 + h(S)(S^d+1)` in `GF(2)[S]`, then
`phi_M(a) phi_M(b) = 1 + h(S^M)(S^n+1) ≡ 1 mod S^n+1`. In particular any
inverse pair / unit in `R_d` maps to an inverse pair / unit in `R_n`.
Symmetry is preserved: `phi_M` commutes with `rev` because
`M(d-e) ≡ -Me mod n`.

**Lemma (unit surjectivity).** For `d | n` the reduction map
`U_n -> U_d` is surjective. Given `a` coprime to `d`, for each prime
`p | n` with `p ∤ d` choose `t_p mod p` with `a + d t_p ≢ 0 mod p` (possible
since `d` is invertible mod `p`); for `p | d`, `a + d t ≡ a ≢ 0 mod p` for
every `t`. CRT over the primes `p | n, p ∤ d` gives `t` and `b=a+d t`
coprime to `n` with `b ≡ a mod d`.

**Theorem (proved, all `d|n`).** Let `x in R_d` (read as a polynomial in
`R_n` via the same mask), `y = phi_M(x)`.

```
(i)   ell^*_n(y) = M (ell^*_d(x) - 1) + 1 ;
(ii)  R_circ_n(y) = M * R_circ_d(x) ;
(iii) R_tw_n(y) = floor( (M (ell^*_d(x) - 1) + 1) / 2 ) ;
(iv)  Sigma^*_n(y_p, y_q) = M * Sigma^*_d(p, q)  for any inverse pair
      p,q in R_d.
```

**Proof.** (i) Write `S_0 = supp(x) ⊂ Z_d` and `gaps` in `Z_d`; the gaps of
`phi_M(S_0)` in `Z_n` are exactly `M` times the gaps of `S_0` (since `Md=n`).
`ell_n = n - maxgap_n + 1 = Md - M maxgap_d + 1 = M(ell_d - 1)+1`. This
holds for every decimation `phi_c` (`c in U_d`), and by unit surjectivity the
set of `m mod d` with `m in U_n` is all of `U_d`; taking minima gives (i).
(ii) `rho_n(phi_M(x)) = max_{e in supp x} min(Me, n-Me) = M max_e
min(e,d-e) = M rho_d(x)`; then `R_circ_n(phi_M x) = min_{m in U_n}
rho_n(phi_m phi_M x) = min_{m in U_n} M rho_d(phi_{m mod d} x) = M
min_{c in U_d} rho_d(phi_c x) = M R_circ_d(x)` by surjectivity.
(iii) `R_tw = min_m floor((M(ell_d(m supp x)-1)+1)/2)`; the function
`ell -> floor((M(ell-1)+1)/2)` is nondecreasing, so the minimum is attained
at `ell^*_d(x)`. (iv) Same computation for the common-layout sum:
`min_m [rho_n(phi_m y_p)+rho_n(phi_m y_q)] = M min_{c in U_d}
[rho_d(phi_c p)+rho_d(phi_c q)]`. `square`

**Corollary (dilated Rule-150 pairs).** Let `d>=4`, `3∤d`, `M=n/d`, and
`P_d=1+S+S^{-1}` in `R_d`, `Q_d=P_d^{-1}` with
`R_circ_d=R_tw_d=(1, k_d)`, `k_d=floor((d-1)/3)`. Then in `R_n`:

```
R_circ_n(phi_M P_d) = R_tw_n(phi_M P_d) = M ,
R_circ_n(phi_M Q_d) = R_tw_n(phi_M Q_d) = M k_d ,
ell^*_n(phi_M P_d) = 2M+1 ,  ell^*_n(phi_M Q_d) = 2M k_d + 1 ,
ratio = k_d = floor((d-1)/3) (independent of M) .
```

`phi_M P_d` and `phi_M Q_d` are symmetric, hence matched complete labeled
spectra by the committed `R18CAA-04` duality+flat-spectrum theorem (cited as
text; sampled exact `lambda` cuts at `n=12,15,20,21,24,30` give 0
mismatches). **These pairs exist even when `3 | n`** (e.g. `n=21, d=7, M=3`,
`R_circ=(3,6)`), where Rule 150 itself is not a unit. The maximal dilation
ratio available in `R_n` is `floor((d_max-1)/3)` with
`d_max = n / 3^{v_3(n)}` (the largest divisor of `n` not divisible by `3`;
`0` if `d_max < 4`), since `k_d` increases with `d`. Thus `n=6,9,18` have no
dilation pair from an s-window base (`d_max=1` or `2`), while `n=15` gives
ratio `1`, `n=21` ratio `2`, `n=60` ratio `6`, etc.

**Sigma^* equality family.** Since `Sigma^*_d(P_d,Q_d)=ceil(d/2)` (Rule 150,
`3∤d`) and `Sigma^*_n = M Sigma^*_d`, we get
`Sigma^*_n = M ceil(d/2) = ceil(Md/2) = ceil(n/2)` iff `d` is even
(for `d` odd and `M>1`, `M(d+1)/2 > (Md+1)/2`). Hence **all even `n` with
`d_max = n/3^{v_3(n)}` even and `>=4`** (equivalently even `n` not of the
form `2*3^a`) attain the width-uncertainty bound; smallest are
`n=12,24,30,36,42,48,60,...` (`C07`, 7 rows `<=60`, all attained).

**Certificates (`C04`).** `105` `(n,d)` rows for `4<=n<=60` with `d|n`,
`d>=4`, `3∤d`: inverse identity, symmetry, `R_circ`, `R_tw`, `ell^*`,
`Sigma^*` scaling and equality-predicate — 0 failures. `40` general-s
dilation rows (`s in {3,5,7}`, `d<=16`, `M in {2,3}`): `ell^*` and `R_tw`
formulas — 0 failures. `6` sampled-spectra rows (`300,465,40,42,48,60`
exact `lambda` cuts) — 0 mismatches. Max-ratio rows `n=4..60` all match
`floor((d_max-1)/3)`.

---

## 5. Intrinsic radius 1 classification (`R18CI2-05`)

**Theorem (proved, all `n>=4`).** Let `p` be a non-monomial unit.

```
(i)    R_circ(p)=1  <=>  p = 1 + S^m + S^{-m} for some m in U_n (no translate);
       count |U_n|/2 distinct masks ;
(ii)   R_tw(p)=1  <=>  p is a translate S^t(1+S^m+S^{-m}) of such ;
       count n|U_n|/2 distinct masks ;
(iii)  such p is a unit iff 3 does not divide n ; at n=4,5 the two sides of
       the Rule-150 pair form a (1,1) pair ; for n>=6 there is no inverse
       pair with both sides 1 ;
(iv)   for any such p:  R_circ(p^{-1}) = R_tw(p^{-1}) = Lambda(p^{-1})
       = floor((n-1)/3) , and R_circ(p)+R_circ(p^{-1}) = 1+floor((n-1)/3) .
```

**Proof.** (i) `R_circ(p)=1` means some `m in U_n` has `rho(phi_m p)=1`,
i.e. `supp(phi_m p) ⊆ {-1,0,1}`. A unit has odd weight (`p(1)=1`, otherwise
`1+S | p`); non-monomial gives weight `>1`, hence weight `3` and support
exactly `{-1,0,1}`. So `phi_m p = P_n = 1+S+S^{-1}` and `p = 1+S^{m'}+S^{-m'}`
with `m'=m^{-1} in U_n`. Distinctness: `a` and `-a` give the same mask and no
other collision since `a` is a unit, so `|U_n|/2` masks. (ii) Translate by
the same argument with `S^t phi_m p`; the affine action on the 3-term AP has
stabilizer exactly `{id, (m=-1,t=0)}` when `3∤n` (if an affine map with
multiplier `m` of order 3 acted as a 3-cycle on `{-a,0,a}`, eliminating
`t,m` gives `3a ≡ 0`, impossible since `a` is a unit and `3∤n`), so the orbit
size is `n|U_n|/2` (verified exactly for `n<=12` in `C05`; also checked
`4<=n<=120`, 0 discrepancies in a longer exploratory scan). (iii) `P_n =
1+S+S^{-1}` is a unit iff `gcd(1+S+S^2, S^n+1)=1`; `S^2+S+1` has roots of
order 3, which divide `S^n+1` iff `3|n`. Decimations/translations preserve
unit-ness, so the set is empty iff `3|n`. If `R_circ(p)=1`, then
`p^{-1}` is a decimation of `Q_n` (no translate for `R_circ`; a translate
for `R_tw`), and `R_circ(Q_n)=R_circ(Q_n^{sym})=floor((n-1)/3)` (the
decimation `m=3^{-1} mod n` maps `supp(Q_n)` to the radius-`k` ball, giving
`<=k`, and `Lambda>=k` since `|supp Q_n|=2k+1`, giving `=k`). For `n>=6`,
`floor((n-1)/3)>=2`, so no `(1,1)` pair; at `n=4`, `Q_4=P_4`; at `n=5`,
`Q_5` is a decimation of `P_5`. (iv) Immediate from (iii) and
`Lambda(Q_n)=(2k+1)//2=k`. `square`

**Bounded certificate (`C05`).** Exhaustive over all units `n=4..12`:
`R_circ=1` set equals `{1+S^m+S^{-m} : m in U_n}` (counts `1,2,0,3,2,0,2,5,0`
for `n=4,...,12`), `R_tw=1` set equals its `n`-translate closure (counts
`4,10,0,21,16,0,20,55,0`), inverse radii all `floor((n-1)/3)`, no `(1,1)`
pair for `n>=6`, and `n=4,5` degenerate pairs detected — 0 failures.

---

## 6. Width-uncertainty sharpness and communication volume (`R18CI2-06`, `R18CI2-07`)

**Width uncertainty (inherited lower bound, restated).** Let `p,q` be inverse
units in `R_n`, `p` non-monomial, and `m in U_n`. Then
`rho(phi_m p)+rho(phi_m q) >= ceil(n/2)`, hence
`Sigma^*(p,q)=min_m(rho_m(p)+rho_m(q)) >= ceil(n/2)`.

*Proof.* Lift `phi_m p, phi_m q` to Laurent polynomials `P,Q in
GF(2)[S,S^{-1}]` with signed supports in `[-R,R]`, `[-R',R']`. `PQ ≡1 mod
S^n+1` gives `PQ+1 = h(S^n+1)` with `h in GF(2)[S,S^{-1}]`. If `h=0` then
`P,Q` are units of the Laurent ring, hence monomials, contradicting
non-monomial `p`. So `h!=0`; with `alpha=min supp h`, `beta=max supp h`,
the terms `alpha` (only in `h`) and `beta+n` (only in `S^n h`) are extreme
and cannot cancel, so the width of `supp(PQ+1)` is at least
`(beta+n)-alpha >= n`. On the other hand `supp(PQ+1) subset [-(R+R'),R+R']`
has width `<= 2(R+R')`. Hence `R+R' >= ceil(n/2)`. `square`

**Global minimum table (`C06`).** Because `(phi_m p, phi_m q)` ranges over
all inverse pairs as `(p,q)` does,
`min_{p,q} Sigma^*(p,q) = min_{p,q} (rho(p)+rho(q))` over non-monomial
inverse pairs. We compute this exactly for `n=4..24` by enumerating masks in
increasing exact `rho` levels and stopping once the best sum `S <= 2R`
(exhaustiveness proof: any better pair has a smaller-side radius
`<= S'/2 <= R`, so its mask is already enumerated, and its inverse is
computed exactly; no search over candidate inverses).

| `n` | exact min `Sigma^*` | `ceil(n/2)` | gap | witness `(p,q; rho_p,rho_q)` |
|---|---|---|---|---|
| 4 | 2 | 2 | 0 | `(11,11; 1,1)` |
| 5 | 3 | 3 | 0 | `(19,13; 1,2)` |
| **6** | **4** | **3** | **1** | `(19,19; 2,2)` |
| 7 | 4 | 4 | 0 | `(67,91; 1,3)` |
| 8 | 4 | 4 | 0 | `(131,109; 1,3)` |
| **9** | **6** | **5** | **1** | `(131,314; 2,4)` |
| 10 | 5 | 5 | 0 | `(515,731; 1,4)` |
| 11 | 6 | 6 | 0 | `(1027,877; 1,5)` |
| 12 | 6 | 6 | 0 | `(521,521; 3,3)` (dilation of `P_4`) |
| 13 | 7 | 7 | 0 | `(4099,5851; 1,6)` |
| 14 | 7 | 7 | 0 | `(8195,7021; 1,6)` |
| **15** | **9** | **8** | **1** | `(8195,21415; 2,7)` |
| 16 | 8 | 8 | 0 | `(32771,46811; 1,7)` |
| 17 | 9 | 9 | 0 | `(65539,56173; 1,8)` |
| **18** | **10** | **9** | **1** | `(196615,42281; 2,8)` |
| 19 | 10 | 10 | 0 | `(262147,374491; 1,9)` |
| 20 | 10 | 10 | 0 | `(524291,449389; 1,9)` |
| 21 | 11 | 11 | 0 | `(131095,1851480; 4,7)` (non-dilation) |
| 22 | 11 | 11 | 0 | `(2097155,2995931; 1,10)` |
| 23 | 12 | 12 | 0 | `(4194307,3595117; 1,11)` |
| 24 | 12 | 12 | 0 | `(2097161,295489; 3,9)` (dilation of `P_8`) |

**Findings.**
* The bound `ceil(n/2)` is **not sharp** at `n in {6,9,15,18}` up to 24
  (all multiples of 3 with `d_max < 4`, except `n=21` which attains equality
  by a non-dilation pair). Dilation proves equality for the all-n family
  `n=M d` with `d` even, `4<=d`, `3∤d`; at `n=21` equality is sporadic (the
  dilation pair gives 12, the pair `(131095,1851480)` attains 11).
* Independently minimized radii `R_circ` sum to much less than `Sigma^*`
  (bounded exact `min (R_tw(p)+R_tw(q))` and `min (R_circ(p)+R_circ(q))`
  for `n<=12` are both `2,2,4,3,3,5,4,4,4`, while `Sigma^*` minima are
  `2,3,4,4,4,6,5,6,6`), the layout conflict quantified in `R18CAA-06`.
* Rule 150 is **not** the extremal minimizer of the intrinsic radius sum at
  fixed `n` in general: at `n=37` the `s=5` window pair has
  `R_circ=(2,7)` sum `9 < 13 = 1+floor(36/3)` (Rule 150). This is a bounded
  observation; an all-n formula for the minimum is open.

**Communication-volume uncertainty (proved, all `n`).** For every
non-monomial inverse pair `(p,q)` and every common layout `m`:

```
Omega_m(p)+Omega_m(q) = n(2(rho_m(p)+rho_m(q))+2) >= n(2ceil(n/2)+2)
    = n(n+2)  if n even,   n(n+3)  if n odd .
```

Sharpness: Rule 150 in the standard layout attains it for every `n` with
`3∤n` (`3n + n(2floor((n-1)/2)+1) = n(n+2)` or `n(n+3)`); the even-`d`
dilation pairs attain it too (`C07`). Bounded certificate: `3776` exact
`(pair, layout)` checks for non-monomial units `n<=10`, 0 violations; 16
sharpness rows all attain the bound exactly. Caveat: this is a *common-layout*
statement; independently minimized `Omega_circ` is not subject to it and is
not subadditive (§7).

---

## 7. Composition: non-subadditivity of every intrinsic/robust coordinate (`R18CI2-08`)

**Positive laws (proved, all `n`).**

```
(i)    rho_m(pq) <= rho_m(p) + rho_m(q)   for every layout m (subadditive);
(ii)   Lambda(pq) <= floor(w(p) w(q) / 2)
                  <= floor((2 Lambda(p)+1)(2 Lambda(q)+1) / 2) ;
(iii)  no weight-based upper bound exists for R_circ or R_tw
       (R_circ(S^4)=4 > w//2=0 in R_8; R_circ(S^4)=gcd(4,8)=4).
```

*Proof.* (i) `supp(pq) ⊆ supp(p)+supp(q)`; circular distance satisfies the
triangle inequality. (ii) `w(pq) <= |supp(p)+supp(q)| <= w(p)w(q)` (the
coefficient of `S^e` is the parity of the number of representations
`e=a+b`), and `Lambda=w//2`; `w <= 2 Lambda+1` gives the second inequality.
(iii) the displayed monomial example. `square`

**Non-subadditivity (proved by exact witnesses).** Every minimized or
robust coordinate fails subadditivity:

| witness | `n` | `p,q,pq` | `R_circ` | `R_tw` | `Lambda` | `rho` | `sigma` | `Omega_circ` | `Omega_tw` |
|---|---|---|---|---|---|---|---|---|---|
| universal non-monomial | 10 | `7,73,511` | `2+2 -> 5` | `1+1 -> 4` | `1+1 -> 4` | `2+4 -> 5` | `2+2 -> 8` | `50+50=100 < 110` | `30+30=60 < 90` |
| Lambda/sigma | 8 | `7,37,251` | `2+2 -> 4` (tie) | `1+1 -> 3` | `1+1 -> 3` | `2+3 -> 4` (tie) | `2+2 -> 6` | `40+40=80 > 72` (tie) | `24+24=48 < 56` |
| R_circ/Omega | 7 | `2,25,50` | `1+1 -> 3` | `0+1 -> 1` (tie) | `0+1 -> 1` (tie) | `1+3 -> 3` (tie) | `0+2 -> 2` (tie) | `21+21=42 < 49` | `7+21=28 > 21` (tie) |
| monomial shift | 8 | `2,8,16` (`S*S^3=S^4`) | `1+1 -> 4` | `0+0 -> 0` | `0+0 -> 0` | `1+3 -> 4` (tie) | `0+0 -> 0` | `24+24=48 < 72` | `8+8=16 > 8` (tie) |

Exact numbers are in `data/results.json["composition"]["witness_rows"]`
(the table above matches those records; `tie` marks a comparison that does
not violate subadditivity). In particular:
* `R_circ` fails already via monomial shifts: `gcd(a+b,n) > gcd(a,n)+gcd(b,n)`
  (e.g. `S*S^3=S^4` in `R_8`, `gcd(4,8)=4 > 1+1`).
* **`Lambda` fails subadditivity too** (`n=8`: `Lambda(7)=Lambda(37)=1`,
  `Lambda(251)=3`), so intrinsic non-subadditivity is **not** an artifact of
  layout minimization: even the `S_n`-robust, permutation-invariant lower
  bound is not a resource monotone.
* `Omega_circ = n(2R_circ+1)` fails subadditivity iff `R_circ` does (on
  non-identity products); `sigma^*`/`states^*` fail at `n=8` (`2+2 -> 6`,
  `16 < 64`).

**Exhaustive violation counts `n=4..8`** (`C08`, ordered pairs of units):

| `n` | pairs | `R_circ` | `R_tw` | `Lambda` | `sigma` | `Omega_circ` |
|---|---|---|---|---|---|---|
| 4 | 64 | 0 | 0 | 0 | 0 | 0 |
| 5 | 225 | 0 | 0 | 0 | 0 | 0 |
| 6 | 576 | 0 | 0 | 0 | 0 | 0 |
| 7 | 2401 | 12 | 0 | 0 | 0 | 12 |
| 8 | 16384 | 86 | 128 | 256 | 128 | 86 |

Layout-wise subadditivity of `rho_m`: `82122` checks `n=4..8`, 0 violations.
Positive `Lambda` support-product bounds: `55371` checks `n=4..9`, 0
failures.

---

## 8. Repeated execution: all-n Frobenius-power formula (`R18CI2-09`)

**Theorem (proved, all `n>=4`, all `a>=0`).** In characteristic 2,

```
P_n^{2^a} = 1 + S^{2^a} + S^{-2^a}   in R_n .
```

Write `n = 2^e m` with `m` odd and `3` not dividing `n` (so `P_n` is a unit).
Then for `X_{k}=1+S^k+S^{-k}` (`k=2^a`):

```
(A)  m = 1 (n = 2^e):
       R_circ(X_k) = R_tw(X_k) = 2^a   for 0 <= a <= e-2 ,
       X_k = 1 (identity, R_circ=R_tw=0) for a >= e-1 ;
(B)  m > 1:
       R_circ(X_k) = R_tw(X_k) = 2^a   for a < e ,
       R_circ(X_k) = R_tw(X_k) = 2^e   for a >= e ;
(C)  for odd n (e=0, m=n>1):
       R_circ(P_n^{2^a}) = R_tw(P_n^{2^a}) = 1   for all a>=0 ;
       R_circ(Q_n^{2^a}) = R_tw(Q_n^{2^a}) = floor((n-1)/3)  for all a>=0 ;
       Q_n^{2^a} = phi_{2^a}(Q_n) is a decimation of Q_n .
```

**Proof.** Frobenius in characteristic 2: `(sum p_e S^e)^{2^a} = sum p_e
S^{2^a e}`, so `P_n^{2^a}=1+S^{2^a}+S^{-2^a}` (collisions XOR). Let
`g = gcd(k,n) = 2^{min(a,e)}`. In case (A) `m=1`:
* `a >= e-1`: `k=2^a` satisfies `k ≡ -k mod n` (for `a=e-1`, `k=n/2`; for
  `a>=e`, `k≡0`), so the two terms cancel and `X_k=1`;
* `a <= e-2`: `X_k = k*{0,±1}` in `Z_n` with `n/k=2^{e-a} >= 4`. For any
  unit `u` (odd), `rho({0,±uk}) = k * min(j, 2^{e-a}-j)*...` is at least `k`
  (a nonzero multiple of `k` has circular norm `>=k`), and `u=1` attains
  `k`; hence `R_circ=k`. For `R_tw`, the three gaps in units of `k` of
  `{0,m_0,2^{e-a}-m_0}` (`m_0` odd) have maximum at least `2^{e-a}-2` for
  `m_0=1` (giving `ell=2k+1` and `R_tw=k`), and any larger gap configuration
  gives `ell >= 2k+1`, so `R_tw=k`.
In case (B) `m>1`:
* `a<e`: `g=2^a`, and `X_k = 2^a*{0,±1}` in `Z_n` with `n/2^a = 2^{e-a}m`
  even; `min_{u in U_n} rho({0,±u 2^a}) = 2^a * 1` (`u=1`) and
  `R_tw = (2^a*2+1)//2 = 2^a`;
* `a>=e`: `g=2^e`, and `X_k = 2^e*{0,±w}` where `w = u 2^{a-e} mod m`
  ranges over `U_m` (unit surjectivity `U_n -> U_m` plus multiplication by
  the unit `2^{a-e} mod m`). Now `rho_n = 2^e rho_m({0,±w})` and
  `min_{w in U_m} rho_m({0,±w}) = 1` (`w=1`), giving `R_circ=2^e`; the
  same `ell` argument gives `R_tw = (2^e*2+1)//2 = 2^e`.
(C) For odd `n`, `e=0`, `m=n>1`, so case (B) gives `R(P_n^{2^a})=2^0=1`.
`Q_n` is a unit (only when `3∤n`); `2^a` is a unit mod `n`, so
`Q_n^{2^a}=phi_{2^a}(Q_n)`, and decimation invariance gives
`R(Q_n^{2^a})=R(Q_n)=floor((n-1)/3)`. `square`

**Consequences.**
* Every intrinsic coordinate (`R_circ`, `R_tw`, `Lambda`, `Omega`, `sigma`,
  `states`) is **periodic** along `k=2^a` for odd `n`; no intrinsic linear
  amplification theorem can hold. (At `n=8,16` the power-of-two collapse
  gives `P_n^{2^{e-1}}=1`, zero cost; at `n=10,14,20,...` the formula
  stabilizes at `2^e`.)
* The general-`k` behaviour remains non-monotone with no closed form; the
  committed `R18CAA` `R_tw` table for `k<=6` is reproduced here for both
  coordinates:

| `n` | `R_circ(P_n^k), k=1..6` | `R_circ(Q_n^k), k=1..6` |
|---|---|---|
| 5 | `1,1,0,1,1,0` | `1,1,0,1,1,0` |
| 7 | `1,1,2,1,2,2` | `2,2,1,2,1,1` |
| 8 | `1,2,2,0,1,2` | `2,2,1,0,2,2` |
| 10 | `1,2,3,2,3,0` | `3,2,3,2,1,0` |
| 11 | `1,1,3,1,4,3` | `3,3,4,3,2,4` |
| 13 | `1,1,3,1,4,3` | `4,4,5,4,1,5` |
| 14 | `1,2,3,2,5,4` | `4,4,5,4,4,2` |
| 16 | `1,2,3,4,5,4` | `5,4,5,4,3,2` |

  (`R_circ` equals `R_tw` on these Rule-150 powers; verified.)
* Collapse witness: `P_11^4 = 1+S^4+S^{-4} = phi_4(P_11)` is a decimation of
  `P_11`, so `R_circ(P_11^4)=1`.
* Certificate (`C09`): 21 `n` values (`<=64`), `a<=6`, Frobenius identity,
  formula (A)/(B)/(C), and odd-`n` `Q`-invariance: 0 failures.

---

## 9. Range-capped intrinsic coordinates (`R18CI2-10`)

Uncapped model-G minima for the Rule-150 pair (`3∤n`) tie: depth `1` for
both (single layer of radius `rho_m`), spacetime volume `V=n` for both, and
depth-1 peak interlayer memory `0` for both. The intrinsic causal area is
`A_star = R_circ` (attained by the single optimal layer), which separates
(`1` vs `k=floor((n-1)/3)`).

**Theorem (proved lower bounds).** Let `R=R_circ(p)` and `R0>=1`. For any
model-G presentation `C` of `T_p` in any cell relabeling, with all layer
radii `R_s <= R0`:

```
D_star_R0(p)     >= ceil(R / R0) ,
V_star_R0(p)     >= n * ceil(R / R0) ,
Omega_star_R0(p) >= n * (2 R + ceil(R / R0)) ,
A_star_R0(p)     >= R .
```

If `R <= R0`, the single layer of radius `R` in the optimal layout attains
all of them (`D=1`, `V=n`, `Omega=n(2R+1)`, `A=R`).

**Proof.** In the layout of `C` the boundary map has dependency radius
`dep = rho(phi_m p) >= R_circ(p)`; the causal-cone induction (committed
`R18CA-04`/`R18CAN-02`, restated) gives `Sigma = sum R_s >= dep` and, for
non-identity maps, `tau>=1`. If every `R_s<=R0` then `dep <= Sigma <=
tau R0`, so `tau >= ceil(dep/R0) >= ceil(R/R0)`. `V = n tau` and
`Omega = n(2 Sigma + tau) >= n(2 dep + tau)` give the bounds; `A = R(C) tau
>= Sigma >= dep >= R`. When `R<=R0`, take the optimal layout (some `m` with
`rho(phi_m p)=R`) and the single translation-invariant linear layer of radius
`R` computing the local rule; it has `tau=1`, `R(C)=R`, `Sigma=R`,
`Omega=n(2R+1)`, `V=n`, `D=1`. `square`

**Capped separation for the Rule-150 pair (`C10`, 16 rows).** For
`R0>=1`:
* `P_n` side: `R_circ=1<=R0` for every `R0>=1`, hence **exact**
  `D_star_R0=1`, `V_star_R0=n`, `Omega_star_R0=3n`.
* `Q_n` side: `R_circ=k=floor((n-1)/3)`; lower bounds `D >= ceil(k/R0)`,
  `V >= n ceil(k/R0)`, `Omega >= n(2k+ceil(k/R0))`. For `n>=7`, `k>=2`, so
  at `R0=1` the lower bounds are `(k, nk, 3nk)`, all strictly exceeding the
  exact `P_n` values `(1, n, 3n)`. Thus **range-capped depth, spacetime
  volume and communication volume separate extensively**, resolving the
  uncapped tie of `O5` in the capped regime.
* **Honest open item:** exact `Q_n` side attainment of `ceil(k/R0)` layers
  is not proved (linear factorisations can need more layers; e.g. the
  radius-1 depth `D_1(Q_11)=30` from the committed `R18CAG-09` is far above
  `k=3`). The separation uses only the P-side exact attainment and the
  Q-side lower bound, both rigorous.

Example rows (exact integers):

| `n` | `R_P`,`R_Q` | capped `R0=1` `D` P/Q (Q lower) | `V` P/Q (Q lower) | `Omega` P/Q (Q lower) |
|---|---|---|---|---|
| 5 | 1,1 | 1/1 | 5/5 | 15/15 (tie) |
| 7 | 1,2 | 1/2 | 7/14 | 21/42 |
| 8 | 1,2 | 1/2 | 8/16 | 24/48 |
| 10 | 1,3 | 1/3 | 10/30 | 30/90 |
| 11 | 1,3 | 1/3 | 11/33 | 33/99 |
| 13 | 1,4 | 1/4 | 13/52 | 39/156 |
| 16 | 1,5 | 1/5 | 16/80 | 48/240 |
| 32 | 1,10 | 1/10 | 32/320 | 96/960 |
| 64 | 1,21 | 1/21 | 64/1344 | 192/4032 |

---

## 10. Obstruction and open register (`R18CI2-14`)

Machine-readable in `data/results.json["obstructions"]`.

* **O1 (inherited no-go, `R18CA-06` cited as text).** No function of the
  complete labeled boundary spectrum `B(T)` separates matched pairs; all
  coordinates here are support/geometry invariants.
* **O2 (proved relabeling no-go).** `Lambda(p) <= R_tw(p) <= R_circ(p) <=
  rho(p)`; no relabeling reduces causal dependency radius below `Lambda`.
* **O3 (proved classification + correction).** `R_circ=1` iff
  `p=1+S^m+S^{-m}` (no translate); `R_tw=1` iff a translate; inverse radius
  `floor((n-1)/3)`; no `(1,1)` pair for `n>=6`; monomial shift costs
  `R_circ(S^t)=gcd(t,n)`, `R_tw=0`.
* **O4 (bounded refutation of sharpness).** `Sigma^* >= ceil(n/2)` is not
  sharp at `n in {6,9,15,18}` (exact minima `4,6,9,10`); dilation equality
  all-n for even `d>=4`, `3∤d`; `n=21` sporadic non-dilation equality; all-n
  characterization open.
* **O5 (proved non-subadditivity, all coordinates).** `R_circ`, `R_tw`,
  `Lambda` (S_n-robust!), `Omega_circ`, `Omega_tw`, `sigma`/`states` all
  fail subadditivity; only layout-wise `rho_m` and the `Lambda`
  support-product laws survive. Not a layout artifact.
* **O6 (proved repeated-execution no-go).** All-n Frobenius formula:
  intrinsic coordinates are periodic/constant along `k=2^a` for odd `n`;
  power-of-two collapse; no intrinsic linear amplification.
* **O7 (honest tie / capped separation).** Uncapped depth 1, `V=n`,
  depth-1 memory 0 tie; range-capped lower bounds separate, P-side exact,
  Q-side attainment open.
* **O8 (scope).** No quantum/SR/physics claim, no static-to-causal bridge
  through `B`, no nonlinear intrinsic matched pair, no higher-dimensional or
  product-ring claim, no `omega>2` claim, all bounded scans capped.

**Open questions.**
1. Characterize all `n` with `Sigma^* = ceil(n/2)` (failures `{6,9,15,18}`
   up to 24; `n=21` non-dilation equality; dilation family even `d`).
2. All-n formula for `min` over non-monomial inverse pairs of
   `R_circ(p)+R_circ(p^{-1})` (Rule 150 not extremal at `n=37`, where the
   `s=5` pair gives `9 < 13`).
3. Complete classification of `R_circ=2` and `R_tw=2` masks and their
   inverse radii (weight-3 orbit types `{0,1,3}`, `{0,1,4}`, `{0,2,4}` plus
   the 5-window; `R_circ=2` values for `n<=50` are recorded in an
   exploratory table, not claimed as a theorem).
4. Exact range-capped depth `D_R0` and spacetime volume `V_R0` for `Q_n`.
5. Closed form for `R^*(P_n^k)` at general `k` and even `n`.
6. Higher-dimensional rings `Z_n^d`, product rings `Z_a x Z_b` (CRT
   decomposition and dilation structure).
7. Nonlinear / partitioned intrinsic matched pairs.

---

## 11. Honest limits and scope

* The intrinsic coordinates are minima over declared finite/affine groups;
  `R_circ` is the true tensor-orbit minimum causal radius, `R_tw` adds an
  output-leg shift. All new separation statements are proved for `R_circ`
  and coincide with `R_tw` on the s-window/dilation/Rule-150 families.
* `R_circ` and `Lambda` are not resource monotones (composition can beat
  subadditivity); only the layout-wise `rho_m` is subadditive.
* `R_circ=2` and general powers `k` are not classified; bounded scans
  certify finite facts only.
* Range-capped separation is a lower-bound separation on the `Q_n` side;
  exact attainment is open.
* No statement about `B`-factorizable functionals beyond the inherited
  `R18CA-06` no-go; no geometric-price separator; no quantum, special
  relativity, physical spacetime, biological/agency or completed-theory
  claim.
* No sibling lane is imported or edited; all sibling results are cited as
  committed text.

---

## 12. Primary sources and provenance

Exact records (URLs, DOIs, response ids, theorem numbers, caveats) in
`data/results.json["sources"]`. Startup `web_search` response id
`my0zfjuy5h6hbh`; `fetch_content` response id `my0zfpf0cs3dw8`.

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, "A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic
  rule", *Applied Mathematics and Computation* **357** (2019) 23–34, DOI
  `10.1016/j.amc.2019.03.060`, repository PDF
  `https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1`
  fetched in full (`my0zfpf0cs3dw8`, urlIndex 0). Confirmed from extracted
  text: **Theorem 1** (general `(2R+1)`-cyclic inverse
  `T~_n(x)=D^N_b(x^N) mod x^n-1`, `N=2R+1`, `b=n+Nt-r r'`), **Corollary 4**
  (`r=R,R+1` case), **Theorem 4** (`(n,3)=1`, Rule 150 inverse `D_k(x^3)`),
  Proposition 3/Corollary 5 (reciprocity). **Use:** prior-art correction —
  Theorem 1 already covers the general s-window inverse polynomial; our
  contribution is narrowed to intrinsic/layout content. Caveats: repository
  copy; Section 5.1 has an apparent `n ≡ 0 (mod 3)` typo while abstract/
  Theorem 4 use `(n,3)=1`; no proof depends on the source.
* **TAO2005** — T. C. Tao, "An uncertainty principle for cyclic groups of
  prime order", *Math. Res. Lett.* 12 (2005) 121–127,
  `https://arxiv.org/abs/math/0308286`, fetched abstract
  (`my0zfpf0cs3dw8`, urlIndex 1). Background only: complex Fourier support
  uncertainty; our GF(2) inverse-unit width/communication-volume relations
  are proved self-containedly. Caveat: complex field, prime order.
* **MOW1984** — O. Martin, A. M. Odlyzko, S. Wolfram, "Algebraic Properties
  of Cellular Automata", *Comm. Math. Phys.* **93**(2) (1984) 219–258, DOI
  `10.1007/BF01223745`, PDF at
  `https://content.wolfram.com/sw-publications/2020/07/algebraic-properties-cellular-automata.pdf`.
  Search snippets/metadata only (`my0zfjuy5h6hbh` queryIndex 0; PDF over the
  20 MB fetch limit as recorded in siblings). Background for the
  `GF(2)[x]/(x^n-1)` representation and gcd criterion; no theorem number
  claimed.
* **RIVEST2011** — R. L. Rivest, "On the invertibility of the XOR of
  rotations of a binary word" (preprint), cited as committed text from
  `R18CAA` sources; not re-fetched.
* **DELREY2013** — A. Martín del Rey, "A Note on the Reversibility Of
  Elementary Cellular Automaton 150 With Periodic Boundary Conditions",
  *Romanian J. Inform. Sci. Technol.* 16(4) (2013) 365–372,
  `https://www.romjist.ro/content/pdf/08-amdelrey.pdf`, search snippet
  (`my0zfjuy5h6hbh` queryIndex 2). Background `ECA 150 reversible iff
  n != 0 mod 3`; no DOI in snippet.

**Novelty statement.** The consulted literature gives the gcd invertibility
criterion for additive CA on periodic rings (MOW1984; snippets only) and the
inverse closed forms for `(2R+1)`-cyclic rules and Rule 150 (HSMR2019
Theorems 1 and 4; del Rey 2013). The committed sibling lanes give the
intrinsic `R_tw` calculus, the s-window theorem, the width uncertainty,
layout-wise subadditivity/no-subadditivity of `R_tw`, the `P_11^4` collapse
and intrinsic streaming memory (`R18CAA-`), and `rho_circ`/`rho_span`,
Frobenius and non-subadditivity of layout radii (`R18CAG-`). We found no
source reporting the untwisted `R_circ` vs twisted `R_tw` refinement with the
monomial `R_circ(S^t)=gcd(t,n)` formula, the dilation functor with exact
`ell^*`/`R_circ`/`R_tw`/`Sigma^*` scaling and `3|n` embedded pairs, the
exact minimum common-layout uncertainty table showing non-sharpness at
`{6,9,15,18}`, the communication-volume uncertainty
`n(2ceil(n/2)+2)`, the `S_n`-robust `Lambda` non-subadditivity witnesses,
or the all-n Frobenius-power formula for `R_circ(P_n^{2^a})`. We make no
priority claim beyond "not found in the consulted sources".

**Internal lineage (committed text, never imported).**
`experiments/round18_ca_analytic/notes.md` (`R18CAA-01..14`: intrinsic `R^*`
calculus, s-window theorem, radius-0/1 classification, width uncertainty,
non-subadditivity, powers, streaming memory);
`experiments/round18_ca_general/notes.md` (`R18CAG-04` `rho_circ` vs
`rho_span`, `R18CAG-05` layout-invariant Rule-150 separation, `R18CAG-08`
Frobenius no-go, `R18CAG-09` radius-1 depth, `R18CAG-10`
non-subadditivity); `experiments/round18_ca_spacetime/notes.md`
(`R18CA-02/03/04/05/06`: Rule-150 closed form, matched spectra, dependency
cone, spectral blindness); `experiments/round18_ca_nonlinear/notes.md`
(`R18CAN-02` nonlinear cone, `R18CAN-04/05` transducer states);
`experiments/round18_ca_bridge/notes.md` (Model K, full-window `X_A`);
`experiments/round18_heterodox3/notes.md` §5 and `round18_heterodox4/notes.md`
(unit decimation, layout invariance, Q4).

---

## 13. Reproduction, caps, residual risks

```
python3 -m experiments.round18_ca_intrinsic2.run_all        # ~3 s, 12/12
python3 -m pytest -q tests/test_round18_ca_intrinsic2.py    # exact assertions
```

`manifest.json` records `lane`, `owner`, `round`, `prefix`, `base_commit`,
`command`, `test_command`, `results_file`, `results_sha256`,
`results_bytes`, `source_sha256` over every owned file plus the test,
`claim_count`, `claim_ids`, `check_count`, `failed_checks`, `caps`,
`theorem_index`. Re-running reproduces `data/results.json` byte for byte
(deterministic integer arithmetic only; `results.json` contains no floats,
checked recursively). Runner writes `results.json` of `249068` bytes
(sha256 `8cdf792f5efbd698aee22307304de29a90d28c6980a998d087005abe12ecd224`;
both recorded in `manifest.json`, which hashes the final `notes.md`,
`claims.tsv`, owned sources and test).

**Residual risks.**

1. Bounded exact scans certify only their declared caps; all all-`n`
   statements (`R18CI2-02/03/04/05/07/09/10`, the `R18CI2-06` lower bound,
   and the proved parts of `R18CI2-08`) are analytic and kept separate from
   the finite certificates.
2. `R_circ` vs `R_tw` differ on many general masks; only `R_circ` is a
   tensor-orbit invariant. Every separation statement reports both; the
   coincidence on s-window/dilation/Rule-150 families is certified (bounded
   for `s in {5,7}`; all-`n` for `s=3` and dilations).
3. `R_circ`, `R_tw`, `Lambda` (and therefore `Omega`, `sigma`) are not
   subadditive resource monotones; only layout-wise `rho_m` and the `Lambda`
   support-product laws survive.
4. Width-uncertainty sharpness failures `{6,9,15,18}` are a bounded
   certificate (`n<=24`); the all-n characterization and the all-n minimum
   of `R_circ(p)+R_circ(p^{-1})` are open.
5. Range-capped separation is a lower-bound separation on `Q_n`; exact
   `Q_n` capped attainment is open.
6. `R_circ=2` classification, general `k` powers, higher-dimensional/product
   rings and nonlinear intrinsic pairs are open.
7. HSMR2019 was fetched from a repository copy (journal PDF); MOW1984 was
   read from search snippets only; del Rey 2013 was a snippet. No proof
   depends on non-fetched sources.
8. No quantum/SR/physics, biological/agency, matrix-multiplication/`omega>2`
   or completed-theory claim; no static-to-causal bridge through `B`.
