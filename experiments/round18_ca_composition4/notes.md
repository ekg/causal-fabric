# Round-18 Wave-15 lane `round18_ca_composition4` — exact intrinsic CA composition and tradeoff theory

Owner `round18-ca-composition4` · Round 18 · claim prefix **`R18CC4-`** · base
commit `e64e0f4` · owned paths `experiments/round18_ca_composition4/**` and
`tests/test_round18_ca_composition4.py`.

```
python3 -m experiments.round18_ca_composition4.run_all      # ~13 s, 13/13 checks
python3 -m pytest -q tests/test_round18_ca_composition4.py   # exact assertions
```

All central arithmetic is exact: Python integers, GF(2) bit-mask polynomials
in `R_n = GF(2)[S]/(S^n+1)`, extended Euclidean algorithm over `GF(2)[S]`,
exact integer radii / interval lengths / word lengths / group enumeration and
exact GF(2) convolution on `Z_m x Z_n`. **No floating point, no randomness, no
wall clock, no third-party import, no sibling-lane import** (static AST scan,
check `C12`). Bounded scans certify only their declared caps
(`data/results.json["conventions"]["caps"]`); every all-`n` statement is
proved analytically below. Status labels: **proved**, **proved+certified**,
**certified**, **open**, **conditional**.

Startup web activity before lane edits: `web_search` response id
**`my123r43zyyr12`**; primary-source `fetch_content` response id
**`my123w7nlt7ble`** (`HSMR2019` repository PDF full text, `DELREY2013` PDF
full text). Exact URLs/DOIs/theorem numbers/quote hashes/caveats are in
`data/results.json["sources"]` and §12. Sibling lanes are read only as
committed text, never imported or edited.

---

## 0. Position: what this lane adds

Committed Round-18 CA lanes established the Rule-150 and `(2h+1)`-ball matched
pairs, the intrinsic `R_circ`/`R_tw` calculus, the s-window inverse theorem,
the generalized process family, the radius-one word metric `D1` on
`G_n = <S,P_n>` (including `D1(S^sP^j)=j+|s|_n`), the good decimation set
`D_n`, 1D radius/word layout conflicts, the Frobenius repeated-execution
no-gos, and 2D torus cone/volume/communication costs. Remaining composition
questions included: the exact defect law of the only exactly subadditive
coordinate `D1`, the exact maximum additive defect of layout-wise `rho_m`,
whether the subadditivity defect of `R_circ`/`R_tw` is unbounded or only
bounded, whether twist-optimal and tensor-orbit-optimal layouts can be
provably disjoint, how reachability interacts with layout optima, and which
2D product cost formulas hold for all tori.

This lane supplies:

1. **Exact word-metric composition law and optimal defect** (`R18CC4-03`):
   for canonical `p=S^sP^j`, `q=S^tP^k` in `G_n`,
   `D1(pq)=D1(p)+D1(q)-d_n floor((j+k)/d_n) - (|s|_n+|t|_n-|s+t|_n)`;
   the maximum additive defect over ordered pairs is `d_n+n` (even `n`) or
   `d_n+n-1` (odd `n`) for `d_n>=2`, and `n`/`n-1` when `3|n`.
2. **Word-metric repeated execution and matched powers** (`R18CC4-04`):
   `D1(p^k)=(k j mod d_n)+|k s|_n` is periodic and bounded by
   `d_n-1+floor(n/2)` (no amplification), with matched word gap
   `0` if `k j=0 mod d_n` else `d_n-2(k j mod d_n)` and maximum absolute gap
   `d_n-2` for `p=P_n`.
3. **A linear all-`n` subadditivity defect family for `R_circ` and `R_tw`**
   (`R18CC4-05`): for every `n` divisible by 4, `n>=8`, `3` not dividing `n`,
   `p=P_n`, `q=phi_{n/2-1}(P_n)` have `R_circ=R_tw=1` on both factors, while
   `supp(pq)` has weight 7 and
   `R_circ(pq)=R_tw(pq)=n/4+1` (`8|n`) or `n/4+2` (`n=4 mod 8`); the
   additive defect is `n/4-1` or `n/4`, **growing linearly**. Hence
   subadditivity fails by an unbounded amount, and a fixed weight-7 mask has
   intrinsic radius `Theta(n)` (no weight-only upper bound).
4. **Disjoint twist/orbit optimal layouts** (`R18CC4-06`): for every odd
   `n>=7` with `3` not dividing `n`, `p=S^{(n-1)/2}P_n` has `R_tw=1` with
   argmin decimations exactly `{1,n-1}`, and `R_circ=2` (`n=7`) or `3`
   (`n>=11`) with every `R_circ`-argmin outside `{1,n-1}`. Communication-volume
   optima `Omega_tw=3n` and `Omega_circ=n(2R_circ+1)` therefore also require
   disjoint layouts.
5. **Exact optimal defect bounds** (`R18CC4-07`): layout-wise subadditive
   `rho_m` has exact maximum defect `n` (even `n`) or `n-1` (odd `n`);
   `Omega_m` has exact maximum defect `2n(n+1)` (even) or `2n^2` (odd);
   `R_circ` has universal upper bound `floor(n/2)-2`, sharp for every `n`
   divisible by 4 via `S*S^{n/2-1}=S^{n/2}`; exact `R_circ` maxima over all
   unit pairs for `n<=14` are `0,0,0,1,2,1,2,2,4,3,4`.
6. **Reachability vs layout tradeoff** (`R18CC4-08`): exact `D_n` cap
   (`D_n={1,n-1}` for even `n`, `D_n=+-<2>` for odd `n`, with declared skips
   `n=29,37`), and for the seven even linear-witness rings `8,16,20,28,32,40,44`
   the product `E=pq` has an orbit **disjoint from `G_n`** (no reachable
   layout), so the linear defect is invisible to the radius-one word metric.
7. **2D product volume-bound attainment for all tori** (`R18CC4-09`):
   `Vol_aut(P_m(x)P_n)=9` and `Vol_aut(Q_m(x)Q_n)=(2k_m+1)(2k_n+1)=|supp|`
   for all `m,n>=4`, `3` not dividing `mn`.
8. **2D product composition law** (`R18CC4-10`): for product units with all
   factors and products non-monomial,
   `Omega_min(a)+Omega_min(b)-Omega_min(ab)=2N(delta_u+delta_v+1)>=2N`;
   in the linear regime `Omega_min(p^k)=N(4k+2)` and every split has defect
   exactly `2N`.

**Honest limits.** The exact maximum `R_tw` defect over non-monomial units is
open (between the linear lower bound and `floor(n/2)-2`); exact `R_circ`
maxima for `n=2 mod 4` and odd `n` are open (bounded census `n<=14`);
`D_n` is certified only within the cap; the 2D `Omega` separation remains
linear (no quadratic gain, as already shown in `R18CA2D`); uncapped depth `1`,
spacetime volume `N` and depth-1 peak memory `0` still tie; no nonlinear 2D
matched pair or non-product 2D composition formula is proved; no function of
`B(T)` is claimed to see any cost; no static-to-causal bridge through `B`.

---

## 1. Declared conventions, models and caps (`R18CC4-01`)

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| ring | `R_n = GF(2)[S]/(S^n+1)`, `n>=2`; bit `e` is coefficient of `S^e` |
| transfer/composition | `(P_p x)_i = sum_{e in supp p} x_{i+e}`; composition of translation-invariant GF(2)-linear rules is ring multiplication `(pq)_e` |
| Rule 150 | `P_n = 1 + S + S^{-1}` (support `{0,1,n-1}`); inverse `Q_n = P_n^{-1}` |
| decimation | `phi_m(S^e)=S^{m e mod n}` for `m in U_n = (Z/n)^*`; `phi_m(pq)=phi_m(p)phi_m(q)` |
| translation | `S^t p` is an output-leg twist, not a cell relabeling; reported separately |
| `rho(p)` | `max_{e in supp p} min(e,n-e)`, `rho(1)=0` |
| `ell(S)` | cells of the shortest cyclic interval containing `supp p`; `ell^*=min_m ell(phi_m p)` |
| `R_tw(p)` | `min_{m in U_n} ell(phi_m(p))//2 = min_{m,t} rho(S^t phi_m(p))` (boundary-shift twisted) |
| `R_circ(p)` | `min_{m in U_n} rho(phi_m(p))` (untwisted tensor-orbit intrinsic range) |
| `Lambda(p)` | `ceil((|supp p|-1)/2)=weight//2`, invariant under all cell permutations `S_n` |
| `sigma^*`, `states^*` | `sigma^*=min_{m,t} span(S^t phi_m(p))` with signed representatives in `(-n/2,n/2]`; `states^*=2^{sigma^*}`; inherited `ell^*-1 <= sigma^* <= 2R_tw` (`R18CAA` L3) |
| costs | `Omega_circ(p)=n(2R_circ(p)+1)`, `Omega_tw(p)=n(2R_tw(p)+1)` for non-identity `p`; identity `p=1` has the empty `tau=0` presentation with all additive costs `0` |
| radius-one library | unit masks supported in `{0,1,n-1}`: `{1,S,S^{-1}}` plus `P_n` when `3` does not divide `n`; `G_n=<S,P_n>`; `D1(p)` shortest word length |
| `d_n`, canonical form | `d_n=ord(P_n)` (`d_n=1` when `3|n`); `G_n` elements uniquely `S^sP^j`, `0<=s<n`, `0<=j<d_n` (committed `R18CMR-02/03`, re-verified in-lane) |
| `tau` | `tau(p)=rev(p^{-1})`; `tau(S^sP^j)=S^sP^{-j}`; matched complete labeled spectrum partner (inherited `R18CAA-04`/`R18CA-03` as text) |
| 2D | `R_{m,n}=GF(2)[S,T]/(S^m+1,T^n+1)`, bit `i*n+j <-> S^i T^j`; box radii `rho_rows`, `rho_cols`; `(2rho_rows+1)(2rho_cols+1)>=|supp p|` for every cell relabeling; `Omega_min=N(2rho_rows+2rho_cols+2)` for product masks with both radii `>=1` |
| arithmetic | Python `int` bit masks, extended Euclid over `GF(2)[S]`, exact integer radii/word lengths/group tables/2D convolution; `Fraction` only for reduced integer ratios; no float/RNG/clock/third-party/sibling import |

**Why two 1D range coordinates.** As in `R18CI2`, the circulant `P_p` is
translation-invariant so the cell-relabeling orbit of `T_p` under decimations
is `{T_{phi_m(p)}: m in U_n}` (no shifts); its minimum causal radius is
`R_circ`. Translating the rule polynomial changes an output-leg twist and
gives `R_tw <= R_circ`. All support/communication/streaming statements below
are stated for both where they coincide and the difference is analysed in
`R18CC4-06`.

**Degeneracies.** `p=1` identity: all costs `0` via `tau=0`; `p=S^t` (`t!=0`):
`R_circ(S^t)=gcd(t,n)`, `R_tw(S^t)=0`; `n=4`: `P_4=Q_4` self-inverse; `n=5`:
`Q_5` is a decimation of `P_5`; `3|n`: `P_n` is not a unit and `G_n=<S>`
(`d_n=1`); `n=2`: `P_2=1`.

**Declared caps** (`results.json["conventions"]["caps"]`): Rule-150 rows
`n<=64`; order table `n<=28`; D1 BFS `n<=14`; word-metric composition
`n<=17`; word-metric powers `n<=17`, `k<=40`; linear-defect family `n<=100`
with `4|n` and `3` not dividing `n` (16 rows); layout incompatibility odd
`7<=n<=101`, `3` not dividing `n` (32 rows); monomial defect witnesses
`n<=80`; full-pair `R_circ` defect census `n<=14`; reachability even
`n<=44`, odd `n<=43`, `order_cap=6000`, `group_size_cap=150000` (skips
`n=29,37`); 2D volume 14 tori up to `(13,13)`; 2D composition `bmul` on three
tori (subset 4), `Omega` on `(4,5),(5,5)`, defect full on `(4,5),(5,5)` and
subset 6 on `(5,7),(7,7)`, linear powers 17 rows; runner ~13 s.

---

## 2. Core identities (`R18CC4-02`)

**Rule 150 unit criterion and inverse (self-contained proof).**
`(S+1)P_n = S^n+1` in `GF(2)[S]` (centred form differs by the monomial
`S^{-1}`). In characteristic 2,
`gcd(S^3+1, S^n+1) = S^{gcd(3,n)}+1`; dividing out `S+1` gives
`gcd(1+S+S^2, S^n+1) = (S^{gcd(3,n)}+1)/(S+1)`, which is `1` iff
`3` does not divide `n`. Hence `P_n` is a unit iff `3` does not divide `n`.
When `3` does not divide `n`, write `n=3k+r`, `r in {1,2}`. The inverse is the
centred dipolynomial `Q_n = sum_{i=-k}^{k} S^{3i}` modulo `n` (equivalently
support `{e: e mod 3 in {0,r}}`, weight `2k+1`), because the blocks
`{3i-1,3i,3i+1}` telescope to `sum_{j=-(3k+1)}^{3k+1} S^j`, which is `1` in
`GF(2)[S]/(S^n+1)` for both residues (direct residue-parity count). The
support/residue signs and the two residue cases are prior art (`HSMR2019`
Theorem 4 / Corollary 4; `DELREY2013` Proposition 1/Corollary 4); the proof
here is self-contained and used only as background.

Radii: `rho(P_n)=1`; `Lambda(P_n)=1` so `R_circ(P_n)=R_tw(P_n)=1`. For `Q_n`,
the decimation `m=3^{-1} mod n` maps `supp(Q_n)` onto `{-k,...,k}`, giving
`R_circ(Q_n)<=k`; every decimation preserves weight `2k+1`, and a cyclic ball
of radius `r` has `<=2r+1` cells (a ball of radius `<n/2` has exactly `2r+1`),
so `R_circ(Q_n)>=Lambda(Q_n)=k`; similarly `ell^*=2k+1` and
`R_tw(Q_n)=k`.

**Canonical forms of `G_n` (inherited `R18CMR-02/03`, re-verified).**
`<S> cap <P_n> = {1}`: if `P_n^j=S^s`, symmetry `rev(P_n^j)=P_n^j` forces
`S^s=S^{-s}`; the `(S+1)`-valuation argument in committed `R18CMR-03`
(using `P_n+1=S^{-1}(S+1)^2`) rules out `s=n/2` for even `n` and `s!=0` for
odd `n`. Hence `G_n ~= Z_n x Z_{d_n}` with `|G_n|=n d_n` and unique canonical
forms `S^sP^j`. For `3|n`, `P_n` is not a unit and `G_n=<S>` (`d_n=1`).
Our lane re-verifies distinctness/count and exact products for `n<=28`
(Rule-150 rows `n<=64`, order table, BFS `n<=14`: 0 failures).

**Word metric formula (`R18CMR-04`, re-verified).** Any word with `a` copies
of `P_n^{+-1}` and `b` shift letters evaluates to `S^sigma P_n^a`; to equal
`S^sP^j` need `a == j (mod d_n)` and `sigma == s (mod n)`, so `a>=j` and
`b>=|s|_n`; `P_n^j` followed by `|s|_n` shifts attains `j+|s|_n`. Exact BFS
on the declared radius-one library for `n=4..14` agrees on every reachable
element (`0` failures).

---

## 3. Theorem R18CC4-03 (proved, all `n`): exact word-metric composition law and maximum defect

**Statement.** Let `p=S^sP^j`, `q=S^tP^k` be canonical elements of `G_n`
(`0<=s,t<n`, `0<=j,k<d_n`). Then

```
(i)   D1(p)=j+|s|_n,  D1(q)=k+|t|_n,
      D1(pq) = ((j+k) mod d_n) + |(s+t) mod n|_n ;
(ii)  D1(pq) = D1(p)+D1(q) - d_n*floor((j+k)/d_n)
              - (|s|_n+|t|_n-|s+t|_n) ;
      both subtracted terms are nonnegative integers, so D1 is subadditive;
(iii) max over ordered pairs in G_n of the additive defect
      D1(p)+D1(q)-D1(pq) equals d_n+n (n even) or d_n+n-1 (n odd)
      when d_n>=2, and n (n even) or n-1 (n odd) when d_n=1 (i.e. 3|n);
(iv)  the maximum is attained by a p,q with pq=1 (an inverse pair with
      D1(p)+D1(q)=D1(p)+D1(p^{-1})).
```

**Proof.** (i) `G_n` is abelian and `d_n P_n=0` in the exponent; the canonical
product is `S^{s+t}P^{j+k}` reduced to `S^{(s+t) mod n}P^{(j+k) mod d_n}`.
The word formula gives (i). (ii) `j+k = ((j+k) mod d_n) + d_n floor((j+k)/d_n)`
and `|s|_n+|t|_n-|s+t|_n >= 0` is the circular triangle inequality (the norm
`min(u,n-u)` is subadditive). (iii) The `P`-wrap term is
`d_n floor((j+k)/d_n)`; with `0<=j,k<d_n`, the largest is `d_n` when `d_n>=2`
(attained at `j+k=d_n`, e.g. `j=1,k=d_n-1`) and `0` when `d_n=1`. The shift
wrap term is maximized by `s+t==0 mod n` with `|s|_n+|t|_n` as large as
possible: `s=t=n/2` for even `n` gives `n`; for odd `n`, `s=(n-1)/2`,
`t=(n+1)/2` gives `n-1`; these are upper bounds since `|s|_n<=floor(n/2)`.
Both maxima can be achieved simultaneously: choose `j+k=d_n` (so the product
`P`-coordinate is `0`) and `s+t=n` (so product `S`-coordinate is `0`), which
makes `pq=1`; the defect is then `D1(p)+D1(q)` with the two maxima summing as
claimed. (iv) follows from the construction. `square`

**Certificate** (`word_metric_composition.rows`, check `C03`): all ordered
pairs in `G_n` for `4<=n<=17` (sum `318,435` pairs; 0 bad pairs, exact
formula and maximum defect matched every row):

| `n` | `d_n` | `|G_n|` | ordered pairs | max defect | predicted |
|---|---|---|---|---|---|
| 4 | 2 | 8 | 64 | 6 | 6 |
| 5 | 3 | 15 | 225 | 7 | 7 |
| 6 | 1 | 6 | 36 | 6 | 6 |
| 7 | 7 | 49 | 2401 | 13 | 13 |
| 8 | 4 | 32 | 1024 | 12 | 12 |
| 9 | 1 | 9 | 81 | 8 | 8 |
| 10 | 6 | 60 | 3600 | 16 | 16 |
| 11 | 31 | 341 | 116281 | 41 | 41 |
| 12 | 1 | 12 | 144 | 12 | 12 |
| 13 | 21 | 273 | 74529 | 33 | 33 |
| 14 | 14 | 196 | 38416 | 28 | 28 |
| 15 | 1 | 15 | 225 | 14 | 14 |
| 16 | 8 | 128 | 16384 | 24 | 24 |
| 17 | 15 | 255 | 65025 | 31 | 31 |

**Interpretation.** The radius-one word metric is the *only* exactly
subadditive radius/word coordinate in this lane, and its composition defect is
bounded (not linear in `n`): it is an exact `P`-wrap plus `S`-wrap sum. The
boundedness depends on staying inside the reachable subgroup `G_n` and the
declared library; outside `G_n` the layout-minimised radii can have linear
defect (`R18CC4-05`).

---

## 4. Theorem R18CC4-04 (proved, all `n`, `k>=1`): repeated execution and matched powers for the word metric

**Statement.** For `p=S^sP^j in G_n` and `k>=1`:

```
(i)   p^k = S^{k s mod n} P^{k j mod d_n},
      D1(p^k) = (k j mod d_n) + |k s|_n ;
(ii)  D1(p^k) is periodic in k with period dividing
      lcm(d_n/gcd(j,d_n), n/gcd(s,n)), and
      D1(p^k) <= d_n - 1 + floor(n/2) for all p,k ;
(iii) tau(p)=S^sP^{-j}, and for the matched partner at power k, with
      r = k j mod d_n:
        D1(tau(p)^k)-D1(p^k) = 0 if r=0, else d_n - 2r ;
      the maximum absolute gap over p,k is d_n-2, attained for p=P_n at
      k=1 (or k=d_n-1);
(iv)  max over p in G_n of D1(p)+D1(p^{-1}) is d_n+n (n even) or
      d_n+n-1 (n odd) when d_n>=2, and n (even) or n-1 (odd) when d_n=1.
```

**Proof.** (i) `G_n` is abelian of exponent dividing `n d_n`, and the
coordinates add: `(S^sP^j)^k = S^{ks}P^{kj}` reduced mod `n` and `d_n`; apply
the word formula. (ii) `(k j mod d_n)` has period `d_n/gcd(j,d_n)`,
`|k s|_n` has period `n/gcd(s,n)`; both are bounded by their maxima, giving
the stated bound. (iii) `tau` is the group automorphism fixing `S` and
inverting `P_n` (committed `R18CMR-05`, re-verified exactly in
`word_metric_powers.rows`); `tau(p)^k=S^{ks}P^{-kj}`, so the difference is
`((-kj) mod d_n)-(kj mod d_n)`, which is `0` if `r=0` and `d_n-2r` otherwise;
its absolute value is maximized over `r in {1,...,d_n-1}` at `r=1` or
`d_n-1`, giving `d_n-2` (for `p=P_n`, `j=1`). (iv) `p^{-1}=S^{-s}P^{-j}`,
sum `=d_n+|s|_n+|n-s|_n`, maximized as in `R18CC4-03` (the `d_n` term is
present only when `d_n>=2`, since `P^{-j}` has `P`-coordinate `(d_n-j) mod
d_n`, which is zero for `d_n=1`). `square`

**Certificates** (`word_metric_powers`, `C04`): `n<=17`, `k<=40` (depending on
`d_n`), all `p in G_n`, exact `p^k` by repeated squaring and lookup in the
canonical table; `tau` commutation, power formula, periodicity, signed gap,
inverse-pair maxima; `0` failures. Rule-150 gap rows for all `3` not dividing
`n<=17` (`k` up to `min(d_n,12)`): maximum absolute gap `d_n-2` in every row
(0 failures). Examples: `n=11, d_n=31`, `P_11^k` gaps `29,25,21,...`; `n=7,
d_n=7`, gaps `5,3,1,1,3,5,0`.

**Scope.** `D1` here is the declared radius-one word metric on the reachable
subgroup. It is not the layout-minimised radius and not a function of the
complete labeled spectrum `B(T)`. Matched complete spectra of `(T_{p^k},
T_{q^k})` are inherited duality/flat-spectrum facts (`R18CAA-04`,
`R18CA-03` as text); this lane certifies the word-metric coordinate only.

---

## 5. Theorem R18CC4-05 (proved, all `n` divisible by 4, `n>=8`, `3` not dividing `n`): linear subadditivity defect family

**Setting.** `n=2M`, `M` even, `M>=4`, `3` not dividing `n`. Let
`p=P_n=1+S+S^{-1}`, `m=M-1=n/2-1`, `q=phi_m(P_n)=1+S^m+S^{-m}`.

**Lemma (support and units).** `m` is a unit mod `2M`, `m^2=1 mod 2M`:
`m` is odd and if an odd prime `p|M` then `m=M-1=-1 mod p`, so
`gcd(m,2M)=1`; `m^2=(M-1)^2=M^2-2M+1 ≡ 1 mod 2M` because `M` is even so
`2M | M^2`. Both `p` and `q` are units (monomial/decimation of the unit
`P_n`). `R_circ=R_tw=1` on both: `p` is a ball of radius 1 and
`Lambda(p)=1`; `q=phi_m(p)` is mapped by `phi_m` back to `p` (`m^2=1`), and
`Lambda(q)=1`. The product support is exactly

```
supp(pq) = {0, +-1, M-1, M+1, M-2, M+2} mod 2M   (7 distinct weights)
```

because the nine products `1,S^{±1},S^{M-1},S^{-(M-1)},S^{M},S^{2-M},S^{M-2},
S^{-M}` have `S^M` twice (cancelling); `M-2>=2`, `M+2<=2M-2` for `M>=4`, so
the remaining seven residues are distinct. Hence `Lambda(pq)=7//2=3`.

**Piecewise max-gap lemma.** For any unit `u mod 2M`, `u` is odd; put
`v=min(u mod 2M, 2M-(u mod 2M))` in `[1,M-1]` (odd, `v!=M`), and note the
support
`u*supp(pq) = {0, +-u, M+-u, M+-2u}`. Since `E_{-u}=E_u` and
`E_{M-v}=E_v` (the latter exchanges `M+-v` with `+-v` and maps `M+-2v` to
`M-+2v`), this set equals `E_w={0,+-w,M+-w,M+-2w}` with
`w=min(v,M-v)` odd and `1<=w<=M/2-1` (for `M>=4`; `w=M/2` is impossible
because `M/2` is not a unit when `M=2 mod 4` and is even when `M=0 mod 4`).
`w` cannot equal `M/3` because `M` is even and `3|M` would make `M/3` even,
while `w` is odd. Sorting the seven residues on the cycle gives:

* if `w < M/3`: `E_w` in cyclic order
  `0, w, M-2w, M-w, M+w, M+2w, 2M-w`, with gaps
  `w, M-3w, w, 2w, w, M-3w, w`; max gap `g(w)=max(2w, M-3w)`;
* if `M/3 < w < M/2`: order
  `0, M-2w, w, M-w, M+w, 2M-w, M+2w`, with gaps
  `M-2w, 3w-M, M-2w, 2w, M-2w, 3w-M, M-2w`; max gap
  `g(w)=max(2w, M-2w)`.

For every odd `w in [1,M/2-1]`, `g(w)<=M-2`: in the first branch `2w<2M/3<=M-2`
for `M>=6` (and `M=4,w=1` gives `2=M-2`) and `M-3w<=M-3`; in the second
`2w<=M-2` and `M-2w<=M-2`. Equality `g(w)=M-2` requires `w=M/2-1`
(`2w=M-2`); it is not possible through `M-3w=M-2` or `M-2w=M-2`.
Now `w*=M/2-1` is odd exactly when `M=0 mod 4` (i.e. `8|n`); in that case it
is a unit (`w*` odd and any odd prime `p|M` gives `w*≡-1 mod p`). If
`M=2 mod 4` (i.e. `n=4 mod 8`), `w*` is even and cannot be a unit, so
`g(w)<=M-3` for units; `w=1` attains `g(1)=max(2,M-3)=M-3` for `M>=6`
(and `M=6` gives `3`). Therefore

```
max over units u of maxgap(u*supp(pq)) = M-2  if 8|n,
                                        = M-3  if n=4 mod 8 (n>=12).
```

Since `ell=2M-maxgap+1` and `R_tw = floor(ell^*/2)`, we get
`ell^*=M+3=2r+1` with `r=M/2+1` when `8|n`, and `ell^*=M+4=2r` with
`r=M/2+2` when `n=4 mod 8`; in both cases
`R_tw(pq)=r = n/4+1` (`8|n`) or `n/4+2` (`n=4 mod 8`).

**Untwisted `R_circ`.** For `E_w` the maximum distance from `0` is
`max(w, M-w, |M-2w|)=M-w` (as `w<=M/2-1`). Minimizing over unit `w` means
maximizing unit `w<=M/2-1`: the largest is `M/2-1` when `8|n`
(`R_circ=M/2+1`) and `M/2-2` when `n=4 mod 8` (`R_circ=M/2+2`), because
`w=M/2-2` is odd and coprime to `2M` for `M=4k+2`
(`gcd(2k-1,2(2k+1))=gcd(2k-1,2)=1`). Thus `R_circ(pq)=R_tw(pq)=r` exactly.

**Signed span and counts.** By `R18CAA` Lemma L3 (restated: for a mask `x`,
`signed representatives in (-n/2,n/2] give span >= ell^*-1`), we have
`sigma^*>=ell^*-1`; translating an optimal interval to `[-r,r]` (`ell^*=2r+1`)
or `[-r,r-1]` (`ell^*=2r`) stays strictly inside `(-M,M)` for `M>=4`
(`r<=M/2+2<M`) and gives `sigma^*<=ell^*-1`. Hence
`sigma^*(pq)=ell^*-1` and `states^*=2^{ell^*-1}`. Also `sigma^*(p)=
sigma^*(q)=2`, so the factor state count is `4` while the product count is
`2^{ell^*-1}` with `ell^*>=3` growing linearly. `Omega_circ(pq)=n(2r+1)`.
Finally `pq` has weight 7 and `Lambda=3` while `R_circ=Theta(n)`: `R_circ`
has no weight-only upper bound.

**Subadditivity defect.** `R_circ(pq)-R_circ(p)-R_circ(q)=r-2` equals
`n/4-1` when `8|n` and `n/4` when `n=4 mod 8`; the same for `R_tw`. Both are
**linear in `n`**, so the additive defect of the two intrinsic range
coordinates is unbounded.

**Exact certificate** (`linear_defect_family.rows`, `C05`, 16 rows `n<=100`,
0 failures):

| `n` | `M` | `R=r` | `ell^*` | `sigma^*` | defect `r-2` | `Omega_circ(pq)` |
|---|---|---|---|---|---|---|
| 8 | 4 | 3 | 7 | 6 | 1 | 56 |
| 16 | 8 | 5 | 11 | 10 | 3 | 176 |
| 20 | 10 | 7 | 14 | 13 | 5 | 300 |
| 28 | 14 | 9 | 18 | 17 | 7 | 532 |
| 32 | 16 | 9 | 19 | 18 | 7 | 608 |
| 40 | 20 | 11 | 23 | 22 | 9 | 920 |
| 44 | 22 | 13 | 26 | 25 | 11 | 1188 |
| 52 | 26 | 15 | 30 | 29 | 13 | 1612 |
| 56 | 28 | 15 | 31 | 30 | 13 | 1736 |
| 64 | 32 | 17 | 35 | 34 | 15 | 2240 |
| 68 | 34 | 19 | 38 | 37 | 17 | 2652 |
| 76 | 38 | 21 | 42 | 41 | 19 | 3268 |
| 80 | 40 | 21 | 43 | 42 | 19 | 3440 |
| 88 | 44 | 23 | 47 | 46 | 21 | 4136 |
| 92 | 46 | 25 | 50 | 49 | 23 | 4692 |
| 100 | 50 | 27 | 54 | 53 | 25 | 5500 |

**Honest scope.** The proof uses `M` even (i.e. `4|n`) and `3` not dividing
`n` (so `P_n` is a unit). For odd `n` the analogous products of radius-one
decimations grow more slowly; no exact all-`n` formula is claimed here. The
family does not contradict `R18CC4-03`: its factors `q=phi_{n/2-1}(P_n)` lie
outside the reachable subgroup `G_n` on even rings in the certified
`D_n={1,n-1}` cap (`R18CC4-08`), so `D1` cannot even be evaluated on `q` or
`pq`.

---

## 6. Theorem R18CC4-06 (proved, all odd `n>=7`, `3` not dividing `n`): disjoint twist/orbit optimal layouts

**Statement.** Put `t=(n-1)/2` and `p=S^t P_n` (a unit, support
`{t-1,t,t+1}`). Then

```
(i)   R_tw(p)=1, and the R_tw-optimal decimations are exactly {1,n-1};
(ii)  R_circ(p)=2 for n=7 and 3 for every odd n>=11;
(iii) every R_circ-optimal decimation lies outside {1,n-1}; for n>=11,
      m=2 and m=n-2 attain R_circ=3;
(iv)  rho(p)=t=(n-1)/2; Omega_tw(p)=3n, Omega_circ(p)=n(2R_circ+1);
      the twist-optimal and orbit-optimal layout sets (and hence the
      communication-volume optima) are disjoint.
```

**Proof.** (i) For any unit `m`, `m*supp(p) = mt + {0,+-m}`; translation does
not change `ell`, so `ell(m*supp p)=ell({0,+-m})`. The shortest interval
containing three distinct cells has length `>=3`, and `R_tw=ell//2`; hence
`R_tw=1` iff `ell({0,+-m})=3`, i.e. `{0,m,-m}` is three consecutive residues
`{a,a+1,a+2}`. Their sum is `3(a+1)==0 mod n`; since `3` does not divide `n`,
`a+1==0 mod n`, so the set is `{-1,0,1}` and `m=+-1`. Thus the argmin set is
exactly `{1,n-1}`. (ii) `R_circ = min_m rho(m*supp p) = min_m max` circular
norm of `{m(t-1), mt, m(t+1)} = mt + {0,+-m}`.
*Upper bound*: `m=2` (`2` is a unit for odd `n`), `2t=n-1==-1 mod n`, so
`2*supp p = {-3,-1,1}` modulo `n`; all three have circular norm `<=3` for
`n>=7` (at `n=7`, `-3=4` has norm `3`), giving `R_circ<=3` (and `<=3` for
`n=7`; the smaller value `2` at `n=7` is checked directly by `m=3`:
`3*{2,3,4}={6,2,5}` has norms `1,2,2`).
*Lower bound `R_circ>=3` for `n>=11`*: suppose `rho(m*supp p)<=2`; then the
support lies in the ball `B(0,2)` of five consecutive residues, so every
pairwise difference has circular norm `<=4`; the differences are `m,2m`, so
`||m||_n<=4` and `||2m||_n<=4`. For `n>=13`, writing `d=||m||_n in
{1,2,3,4}`, `||2m||_n=min(2d,n-2d)`; `d=3` gives `>=6>4` and `d=4` gives
`>=5>4` (`n=13` gives `5`), so `d<=2`. Then `m=+-1` or `+-2`. For `m=+-1`
the point `mt=+-t` has norm `(n-1)/2>=6>2`; for `m=+-2`, `2t=-1` and the
point `2t+2=1` and `2t-2=-3` has norm `3>2`. Contradiction. For `n=11` the
only extra allowed case is `d=4` (`m=+-4`); `4t=20=-2`, points `-2+-4` are
`2` and `-6==5`, the latter having norm `5>2`; contradiction. Hence
`R_circ>=3` for `n>=11`. For `n=7`, `R_circ>=2` because `rho<=1` would put
the three AP points in `{-1,0,1}`; their sum `3mt=9m==2m` would have to be
`0 mod 7`, impossible for a unit `m`. (iii) At `m=+-1` the support is
`{t-1,t,t+1}` with `rho=t`; for `n>=11` this is `>=5>3=R_circ`, so `+-1` is
not an `R_circ`-argmin; `m=2` attains `R_circ=3`. For `n=7` the printed
argmin is `{3,4}` (neither is `+-1`). (iv) `rho(p)=t` because `t` is the
support centre and `t<= (n-1)/2`; `Omega` formulas are the declared
communication costs. `square`

**Certificate** (`layout_incompatibility.rows`, `C06`, 32 odd rows up to 101,
0 failures). Examples:

| `n` | `R_tw` | argmin `R_tw` | `R_circ` | argmin `R_circ` | `rho` | `Omega_tw` | `Omega_circ` |
|---|---|---|---|---|---|---|---|
| 7 | 1 | `{1,6}` | 2 | `{3,4}` | 3 | 21 | 35 |
| 11 | 1 | `{1,10}` | 3 | `{2,5,6,9}` | 5 | 33 | 77 |
| 13 | 1 | `{1,12}` | 3 | `{2,11}` | 6 | 39 | 91 |
| 17 | 1 | `{1,16}` | 3 | `{2,15}` | 8 | 51 | 119 |
| 23 | 1 | `{1,22}` | 3 | `{2,21}` | 11 | 69 | 161 |
| 41 | 1 | `{1,40}` | 3 | `{2,39}` | 20 | 123 | 287 |
| 101 | 1 | `{1,100}` | 3 | `{2,99}` | 50 | 303 | 707 |

**Interpretation.** `R_tw` and `R_circ` are different declared coordinates
(twisted vs untwisted). The theorem shows not merely that they differ on a
mask, but that no single decimation can minimize both: minimizing over the
output-leg twist and minimizing over the cell-relabeling orbit are
incompatible on an all-`n` family. Consequently `Omega_tw` and `Omega_circ`
optima are also realized by disjoint layouts. This does not contradict
`R18CC4-05` (where `R_circ=R_tw` on the product family); it complements it.

---

## 7. Theorem R18CC4-07 (proved+certified): optimal defect bounds

**(a) Layout-wise subadditive coordinates (proved, all `n`).** Let `p,q` be
units and `m` any decimation. The circular metric is subadditive, so
`rho_m(pq)<=rho_m(p)+rho_m(q)`. Over unit pairs the maximum defect
`rho_m(p)+rho_m(q)-rho_m(pq)` is exactly `n` (n even) or `n-1` (n odd),
attained by inverse monomial pairs:
* even `n`: `p=q=S^{n/2}` has `rho=n/2` each and `pq=1`, defect `n`;
* odd `n`: `p=S^{(n-1)/2}`, `q=S^{(n+1)/2}=p^{-1}` has `rho=(n-1)/2` each
  and `pq=1`, defect `n-1`.
Upper bound: `rho<=floor(n/2)`, `rho(1)=0`; if `pq!=1` then `rho(pq)>=1`
gives even defect `<=n-1` and odd `<=n-2`, so the identity-product pairs give
the global maximum. For communication volume `Omega_m(x)=n(2rho_m(x)+1)`
(`x!=1`, empty `tau=0` cost `0` at `x=1`), the same pair gives defect
`2n(n+1)` (even) or `2n^2` (odd), and no pair can exceed it since
`2rho_m+1<=n+1` (even) or `n` (odd) and `Omega_m(pq)>=0`.

**(b) `R_circ` upper bound and sharpness.** `R_circ(x)=0` iff `x=1`: some
decimation maps the support into `{0}`, so the weight is `1` and
`phi_m(x)=1`, hence `x=1` (decimations fix `1`). Thus for units `p,q,pq`
non-identity, `R_circ(p),R_circ(q)>=1` and `R_circ(pq)<=floor(n/2)`, giving
defect `<=floor(n/2)-2`. For `n` divisible by 4 take `p=S` (`R_circ=1`) and
`q=S^{n/2-1}`; `gcd(n/2-1,n)=1` for `4|n` (if odd `p|n` then `p|n/2`, so
`n/2-1==-1 mod p`; and `n/2-1` is odd), so `R_circ(q)=1`; `pq=S^{n/2}` has
`R_circ=n/2`. Hence defect `=n/2-2=floor(n/2)-2`. Here we used the exact
monomial formula `R_circ(S^a)=gcd(a,n)`: upper bound by the choice of unit
`m` lifting `(a/g)^{-1} mod (n/g)` (`g=gcd(a,n)`) to a unit mod `n` via CRT
over primes `p|n` with `p` not dividing `n/g`; lower bound because every
nonzero multiple of `g` has circular norm `>=g`.

**(c) `R_tw` partial bounds.** `R_tw(x)=0` iff `x` is a monomial
(`ell(phi_m x)=1` for some `m` iff weight `1`), and `R_tw(x)<=R_circ(x)<=
floor(n/2)`. A monomial factor gives zero defect (translation invariance of
`R_tw`); for non-monomial `p,q` with positive defect, `R_tw(p),R_tw(q)>=1`,
so defect `<=floor(n/2)-2`. The linear family `R18CC4-05` gives a lower
bound `n/4-1` (`8|n`) or `n/4` (`n=4 mod 8`). Exact maximum is open.

**(d) Bounded `R_circ` census (`n<=14`).** Exact enumeration of all unit
pairs using the pruning lemma: any pair with positive defect and
`R_circ(pq)<=floor(n/2)` must satisfy `R_circ(p)+R_circ(q)<=floor(n/2)-1`;
pairs with a larger sum cannot improve over the initial `0` defect. The
census examined `7,13,27,130,415,509,2175,10561,6471,78013,74698` pairs for
`n=4..14` (0 failures), getting exact maxima
`0,0,0,1,2,1,2,2,4,3,4` over `n=4..14`. For `n=4,8,12` (divisible by 4)
these equal `floor(n/2)-2` (`0,2,4`); for `n=6,10,14` they are
`floor(n/2)-3` (`0,2,4`); odd maxima are `1,1,2,3` for `n=7,9,11,13`.
The census is finite; the only all-`n` sharp statement claimed is for `n`
divisible by 4.

---

## 8. Reachability vs layout tradeoff (`R18CC4-08`, certified cap)

Let `D_n={m in U_n: phi_m(P_n) in G_n}={m: phi_m(G_n)=G_n}` (committed
`R18CMR-06`; equality of the two descriptions is immediate because
`phi_m(S)=S^m in G_n`). The committed lemma proves inclusions
`{1,n-1} subset D_n` for even `n` and `+-<2> subset D_n` for odd `n`; the
exact classifications are open all-`n`. This lane computes exact `G_n` tables
and `D_n` for every even `n<=44`, `3` not dividing `n` (14 rows) and every odd
`n<=43`, `3` not dividing `n` within caps (`order_cap=6000`,
`group_size_cap=150000`): `D_n={1,n-1}` in all 14 even rows, and
`D_n=+-<2>` in all 12 computed odd rows (n=29,37 skipped and declared). All
row checks pass (`decimation_rows`, 0 failures).

**Linear-witness orbits.** For the seven even rings
`n in {8,16,20,28,32,40,44}` of `R18CC4-05`, the factors are `p=P_n in G_n`,
`q=phi_{n/2-1}(P_n)` with `n/2-1 not in D_n={1,n-1}` (`n>=8`), so `q not in
G_n`; exact orbit enumeration gives `|{c in U_n: phi_c(pq) in G_n}|=0` for
every listed `n` (so `pq` itself is not in `G_n` either), while
`R_circ(pq)=R_tw(pq)` matches the linear formula. Thus the linear defect
family lies outside the radius-one reachable subgroup on these even rings:
the word metric `D1` (which is subadditive with bounded defect inside `G_n`)
cannot witness it. We do **not** claim this orbit-disjointness all-`n`; it is
certified for the seven rings and left open; even under an all-`n`
`D_n={1,n-1}` proof an extra argument would be needed to exclude accidental
orbit intersection.

**Odd witness orbits.** For the nine computed odd witness rings
`{7,11,13,17,19,23,25,31,43}`, the incompatibility mask `p=S^tP_n` is in
`G_n` (it is a product of reachable generators), the optimal decimation `2`
is in `D_n=+-<2>`, and `R_circ`-argmins exclude `{1,n-1}`. So on odd rings the
layout conflict is fully visible inside the reachable world, unlike the even
linear-defect family.

---

## 9. 2D product volume-bound attainment (`R18CC4-09`, proved all `m,n`)

Let `m,n>=4` with `3` not dividing `mn`, `k_m=floor((m-1)/3)`,
`k_n=floor((n-1)/3)`, `p=P_m(S)P_n(T)` and `q=Q_m(S)Q_n(T)`.

**Weight lower bound (any labeling).** For a mask `x` in any cell labeling,
its support lies in its bounding box of radii `(rho_rows,rho_cols)`, which
has at most `(2rho_rows+1)(2rho_cols+1)` cells (when a radius reaches
`floor(m/2)` the ball is the whole torus and the bound is still valid).
Thus `(2rho_rows+1)(2rho_cols+1)>=|supp x|` for every relabeling. In
particular the `Aut`-minimised box volume `Vol_aut(x)` is at least `|supp x|`.

**Attainment.** `Aut(Z_m x Z_n)` contains the diagonal decimation
`(i,j)->(3^{-1} i mod m, 3^{-1} j mod n)` (a unit multiplier in each
coordinate; its inverse uses the inverses mod `m` and `n`). It maps the AP
support `supp(Q_m)` to `{-k_m,...,k_m}` and `supp(Q_n)` to
`{-k_n,...,k_n}`, so the decimated `q` has box radii `(k_m,k_n)` and volume
`(2k_m+1)(2k_n+1)`. Since `|supp q|=|supp Q_m||supp Q_n|=(2k_m+1)(2k_n+1)`,
the lower bound is attained:
`Vol_aut(q)=(2k_m+1)(2k_n+1)=|supp q|`. Similarly `supp(p)` is a `3x3`
box `{0,+-1} x {0,+-1}` of radii `(1,1)` and weight 9, so
`Vol_aut(p)=9`. The 14 declared tori up to `(13,13)` verify weights, decimated
radii and exact volumes (0 failures); e.g. `(7,11)`-type rows give
`Vol_aut(q)=(2k_m+1)(2k_n+1)` and ratios `(2k_m+1)(2k_n+1)/9`.

This upgrades the committed bounded `Vol_aut` check (`R18CA2D-06` certified on
7 tori) to an all-`m,n` theorem for the product family. It does not claim
exact `R_aut_row` or `R_aut_col` on unbalanced tori (open in `R18CA2D`).

---

## 10. 2D product composition and linear-regime powers (`R18CC4-10`)

**Exact 2D product formulas (from `R18CA2D-02`, re-proved here).** For a
product mask `a=u(S)v(T)` with `rho(u),rho(v)>=1`:

```
rho_rows(a)=rho(u),  rho_cols(a)=rho(v),
Omega_min(a)=N(2rho(u)+2rho(v)+2)   (N=mn).
```

Upper bound: the two axis-aligned layers `lift_row(u)` `(rho(u),0)` and
`lift_col(v)` `(0,rho(v))` compose to `a` with `Vol=(2rho(u)+1)+(2rho(v)+1)
=2rho(u)+2rho(v)+2`. Lower bound: for a layer of box radii `(u_s,v_s)`,
`(2u_s+1)(2v_s+1)=4u_s v_s+2u_s+2v_s+1 >= 2u_s+2v_s+1` with equality iff
`u_s=0` or `v_s=0`. Summing over `tau>=1` layers gives
`Vol >= 2Sigma_u+2Sigma_v+tau >= 2rho(u)+2rho(v)+1`. If `tau=1`, the single
rectangle has `Vol=(2u+1)(2v+1) >= (2rho(u)+1)(2rho(v)+1) =
4rho(u)rho(v)+2rho(u)+2rho(v)+1 > 2rho(u)+2rho(v)+2` for
`rho(u)rho(v)>=1`; if `tau>=2`, `Vol>=2rho(u)+2rho(v)+tau >=
2rho(u)+2rho(v)+2`. Hence the two-layer cost is the exact minimum.

**Composition defect theorem (proved, all `m,n`, product units).** Let
`a=u(S)v(T)`, `b=u'(S)v'(T)` be units with all four factors and both
products `uu'`, `vv'` non-monomial (so all three `Omega_min` formulas apply).
With the exact 1D circular subadditivity
`delta_u=rho(u)+rho(u')-rho(uu')>=0`, `delta_v=rho(v)+rho(v')-rho(vv')>=0`,

```
Omega_min(a)+Omega_min(b)-Omega_min(ab)
   = N[(2rho(u)+2rho(v)+2)+(2rho(u')+2rho(v')+2)
        -(2rho(uu')+2rho(vv')+2)]
   = 2N(delta_u+delta_v+1) >= 2N .
```

Thus every 2D product composition saves at least `2N` wires; the slack is
exactly `2N` when both factor compositions have zero wrap defect. Exact
formula verified on 43,080 valid ordered pairs over `(4,5),(5,5)` and
deterministic subsets of `(5,7),(7,7)` (0 failures; equality counts
`42,49,5,25`; min defect exactly `2N` in every row). Actual 2D convolution
`b_mul` equals the componentwise product on 3 tori × 4-element subsets (0
failures); `Omega_min` identity verified on all non-monomial product masks of
`(4,5)` and `(5,5)` (`98` and `196` masks, 0 failures).

**Linear-regime powers and matched inverse powers.** For `p=P_m(x)P_n` and
`q=Q_m(x)Q_n` with `3` not dividing `mn`, in the linear regime
`1<=k<=min(floor((m-1)/2),floor((n-1)/2))` (so `2k<m,n`),

```
p^k = P_m^k (x) P_n^k ,   q^k = Q_m^k (x) Q_n^k ,   p^k q^k = 1 ,
rho_rows(p^k) = rho_cols(p^k) = k ,   Omega_min(p^k) = N(4k+2) ,
```

because `P_L^k` (unwrapped) has support in `[-k,k]` with coefficient `1` at
`+-k` (`2k<L` makes exponents distinct mod `L`), and the product tensor is
symmetric. Hence for every split `a+b=k`, `Omega_min(p^a)+Omega_min(p^b)-
Omega_min(p^{a+b})=2N` exactly. `p^k` is symmetric and `q^k` its inverse, so
the inherited 2D graph-code duality + flat-spectrum theorem (`R18CA2D-04` as
committed text) gives matched complete labeled boundary spectra
`B(T_{p^k})=B(T_{q^k})` on all `2^{2N}-2` labeled cuts at every such `k`.
The lane certifies product closure, symmetry, radii, `Omega_min` and split
defects (17 power rows on 8 tori; 0 failures); spectra are not recomputed.

**Honest 2D limits.** The intrinsic `Omega` separation is only linear in the
torus side (`(2rho_rows+2rho_cols+2)/6 ~ (m+n)/9`); no quadratic `Omega` gain
exists for the product family (as already established by the axis-split
refutation in `R18CA2D`). Uncapped depth `1`, spacetime volume `N` and
depth-1 peak memory `0` tie. No non-product `Omega_min` closed form, no
nonlinear 2D matched pair and no 2D partitioned result is proved here.

---

## 11. Obstruction, negative and open register (`R18CC4-11`)

Machine-readable in `data/results.json["obstructions"]`.

* **O1 (proved+certified).** `R_circ` and `R_tw` are not subadditive; the
  defect is unbounded (linear family, `n/4-1` or `n/4`).
* **O2 (proved+certified).** `R_circ` defect upper bound `floor(n/2)-2`,
  sharp for every `4|n`; `R_tw` same upper bound for non-monomials.
* **O3 (proved+certified).** Disjoint twist-optimal and orbit-optimal
  decimations (and communication optima) for all odd `n>=7`, `3` not dividing
  `n`.
* **O4 (proved+certified).** `D1` is exactly subadditive with exact defect and
  bounded max defect; periodic in powers; no repeated-execution amplification.
* **O5 (certified + open all-n).** Reachability `D_n` cap; even linear-witness
  orbits disjoint from `G_n`; all-n classification open.
* **O6 (proved+certified).** 2D product composition slack `2N(delta_u+
  delta_v+1)>=2N`; linear-regime split defect exactly `2N`.
* **O7 (proved+certified).** 2D relabeling-robust volume bound attained for
  all product pairs.
* **O8 (honest negative/tie).** 2D `Omega` separation only linear; uncapped
  depth/volume/peak memory tie.
* **O9 (open).** Exact `R_tw` maximum non-monomial defect; exact `R_circ`
  maxima for `n=2 mod 4` and odd `n` beyond `n<=14`.
* **O10 (open).** All-n `D_n`; closed forms for `R_tw(p^k)`, `R_circ(p^k)`,
  `span^*(p^k)`; general `sigma^*=ell^*-1`.
* **O11 (scope warning).** Coordinates are static support/geometry or declared
  model costs; no function of complete `B(T)` sees them; no static-to-causal
  identification through `B`.
* **O12 (non-claims).** No quantum, SR, physical-spacetime, biological/agency,
  matrix-multiplication (`omega>2`) or completed-theory claim; no nonlinear 2D
  matched pair; no priority claim beyond consulted sources.

Eight open questions are listed in `obstructions["open_questions"]`.

---

## 12. Primary sources, provenance and novelty statement (`R18CC4-12`)

Startup `web_search` response id **`my123r43zyyr12`**; primary
`fetch_content` response id **`my123w7nlt7ble`**; exact records in
`data/results.json["sources"]`.

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, "A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic
  rule", *Applied Mathematics and Computation* **357** (2019) 23–34, DOI
  `10.1016/j.amc.2019.03.060`, GREDOS repository PDF
  `https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1`
  fetched in full (`my123w7nlt7ble`, urlIndex 0). Confirmed from extracted
  text: **Theorem 1** general inverse `T~_n(x) = D^N_b(x^N) mod x^n-1` with
  `N=2R+1`, `n=Nk+r`, `(N,n)=1`, `b=n+Nt-r r'`; **Corollary 4** for
  `r=R,R+1`: `T~_n(x)=1+sum_{l=1}^k(x^{Nl}+x^{-Nl})=D_k(x^N)`; **Theorem 4**
  Rule 150 `(n,3)=1` inverse `D_{(n-r)/3}(x^3)`; also Proposition 1, Lemma 1,
  Theorem 2 present. Quote hashes: Theorem 1
  `f79c07f76cc17852482e0eff8ec97756b5c6533b31185614b0a0e1488cd9bef3`,
  Corollary 4
  `f4e2a16218f81e31b418d4e4be4d245f4d6b6ca8a3ecdd529e6e46c4a1484185`,
  Theorem 4
  `6c847e025e6551cd2f437c041bd28fce719d03c50c81483027c3619b55e375e1`.
  Use: provenance/background for the Rule-150 unit criterion and inverse
  support/residue formula and for the general `(2R+1)`-cyclic inverse
  dipolynomial; **no novelty claimed** for those formulas. Caveats:
  repository PDF copy, normalized extracted spacing; Section 5.1 has an
  apparent `n≡0 (mod 3)` typo versus the abstract and Theorem 4; no proof
  depends on the theorem.
* **DELREY2013** — A. Martín del Rey, "A Note on the Reversibility Of
  Elementary Cellular Automaton 150 With Periodic Boundary Conditions",
  *Romanian Journal of Information Science and Technology* **16**(4) (2013)
  365–372, no DOI recorded in the PDF, URL
  `https://www.romjist.ro/content/pdf/08-amdelrey.pdf`, fetched in full
  (`my123w7nlt7ble`, urlIndex 1). Confirmed: **Proposition 1** ECA(150) is
  reversible iff `n` is not `0 mod 3`; Theorem 2 and Corollary 4 inverse
  circulant rows. Quote hash (Proposition 1, normalized)
  `794f04f76f7a246e149e4c993e0da7a55217f5358cda8ce92a0ed7d5c0b46ec8`.
  Caveats: journal PDF without recorded DOI; PDF extraction renders the
  negated congruence as text; background only.
* **SEARCH_CONTEXT** — response `my123r43zyyr12`; located the two primary
  PDFs and background framing for additive CA composition as polynomial
  multiplication with radius subadditivity (also elementary and re-proved in
  notes).

**Internal lineage (committed text, never imported).**
`experiments/round18_ca_analytic/notes.md` (`R18CAA-` intrinsic cost
calculus, s-window theorem, L3 span/ell inequalities, width uncertainty,
non-subadditivity witnesses); `experiments/round18_ca_intrinsic2/notes.md`
(`R18CI2-`: `R_circ` vs `R_tw`, monomial `R_circ(S^t)=gcd(t,n)`, dilation
functor, Frobenius powers, non-subadditivity, communication uncertainty);
`experiments/round18_ca_process2/notes.md` (`R18CP2-` generalized ball
family, cost vector, `q_min=2^W`, composition/Frobenius); `experiments/round18_ca_memory3/notes.md`
(`R18CM3-` delay monotonicity, extreme-permutive memory, 256-ECA
classification, composition/submultiplicativity negatives);
`experiments/round18_ca_general/notes.md` (`R18CAG-` general units, `tau`,
layout invariants, fixed-layout power law, Frobenius no-go, non-subadditivity);
`experiments/round18_ca_multirule/notes.md` (`R18CMR-02/03/04/05/06/07/08`
order/intersection, canonical forms, `D1` formula, word gap, good decimations
`D_n`, layout conflicts); `experiments/round18_ca_2d/notes.md` (`R18CA2D-02/04/06/08`
2D cone bridge, axis-split `Omega_min`, matched spectra, `Aut` minima,
linear-regime powers, Frobenius no-go); `experiments/round18_heterodox3/notes.md`
§5 and `round18_heterodox4/notes.md` (layout/gen namespace critique and call
for layout-invariant operational cost). No prior claim is corrected or
refuted; the lane supplies new all-`n` composition/tradeoff theorems and
bounded exact certificates.

**Novelty statement.** The consulted literature gives the Rule-150 and
`(2R+1)`-cyclic inverse closed forms (`HSMR2019` Theorems 1/4/Corollary 4;
`DELREY2013` Proposition 1/Corollary 4) and elementary polynomial
composition/radius subadditivity for additive CA. It was not found to
contain: the exact word-metric composition defect law and maximum defect
`d_n+n`/`d_n+n-1`; the periodic word-metric power/gap formulas; the linear
`R_circ`/`R_tw` subadditivity defect family `p=P_n`, `q=phi_{n/2-1}(P_n)`
with exact slope `1/4` and weight-7 `Theta(n)` radius; the all-odd disjoint
twist/orbit optimal-layout family; the exact layout-wise `rho_m`/`Omega_m`
maximum defects and sharp `R_circ` `floor(n/2)-2` defect for `4|n`; the
reachability/layout orbit tradeoff cap; the all-`m,n` 2D product volume-bound
attainment; or the exact 2D product composition slack
`2N(delta_u+delta_v+1)`. We make no priority claim beyond "not found in the
consulted sources".

---

## 13. Reproduction, caps, residual risks (`R18CC4-13`)

```
python3 -m experiments.round18_ca_composition4.run_all      # ~13 s, 13/13
python3 -m pytest -q tests/test_round18_ca_composition4.py   # exact assertions
```

`manifest.json` records `lane`, `owner`, `round`, `prefix`, `base_commit`,
`command`, `test_command`, `results_file`, `results_sha256`,
`results_bytes`, `source_sha256` over every owned file plus the test,
`claim_count`, `claim_ids`, `check_count`, `failed_checks`, `caps`,
`theorem_index`. Re-running reproduces `data/results.json` byte for byte
(deterministic integer arithmetic only; no floats anywhere, checked
recursively).

**Residual risks.**

1. Bounded certificates certify only the declared caps (n<=17 for word
   pairs/powers, n<=14 for full `R_circ` pair census, n<=100/101 for the two
   all-`n` family certificates, caps for `D_n`); all all-`n` claims are proved
   analytically and never promoted from scans.
2. The word-metric theorems use the inherited canonical decomposition
   `G_n ~= Z_n x Z_{d_n}` (`R18CMR-02/03` committed text, independently
   certified in-lane); the closed form of `d_n` for odd `n` is open.
3. `D_n={1,n-1}` (even) and `D_n=+-<2>` (odd) are certified only up to the
   declared caps with skips `n=29,37`; the even orbit-disjointness of the
   linear-defect witness is certified on seven rings, not proved all-`n`.
4. Exact maximum `R_tw` defect and exact `R_circ` maxima for `n=2 mod 4` and
   odd `n` beyond `n<=14` are open; the linear family proves unboundedness but
   not optimality.
5. 2D `Omega` separation is linear only; uncapped depth/volume/peak memory
   tie; complete labeled spectrum matching for 2D powers is inherited
   (`R18CA2D-04` as text), not recomputed; nonlinear 2D matched pairs,
   non-product 2D `Omega_min`, partitioned CA and radius-one 2D depth are
   open.
6. `Omega`/`R_tw`/`R_circ` are declared static support/geometry coordinates;
   `sigma^*=ell^*-1` is proved for the linear family and the Rule-150 interval
   family but general equality remains open; no function of `B(T)` is claimed
   to see any coordinate and no static-to-causal bridge through `B` is made.
7. Primary sources are repository/journal PDF copies with normalized quote
   spacing; HSMR2019 has an apparent Section 5.1 typo; DELREY2013 has no DOI.
   No proof depends on a source theorem beyond background confirmation.
8. No quantum, SR, physical-spacetime, biological/agency,
   matrix-multiplication (`omega>2`) or completed-theory claim; no priority
   claim beyond consulted sources.
