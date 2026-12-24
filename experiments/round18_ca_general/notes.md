# Round-18 lane `round18_ca_general` — general cyclic polynomial inverse pairs, layout invariants, repeated execution and multi-rule CA causal costs

Owner: `round18-ca-general` (claim prefix `R18CAG-`) · Round 18 · base commit `3aad83f`.
Owned paths: `experiments/round18_ca_general/**` and
`tests/test_round18_ca_general.py`.
Runner: `python3 -m experiments.round18_ca_general.run_all`.
Test: `python3 -m pytest -q tests/test_round18_ca_general.py`.

All central arithmetic is exact: Python integers, GF(2) bit-mask polynomials in
`R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1)`, extended Euclid over GF(2)[S],
exact GF(2) Gaussian elimination, exact integer ranks/group BFS and exact
integer combinatorics. **No floating point, no randomness, no wall clock, no
third-party library and no sibling-lane import.** Bounded scans certify only
their declared caps; every all-`n` statement is proved analytically. Status
labels: **proved**, **independently reproduced**, **conjectural**, **refuted**.

Startup web activity before lane edits:
* `web_search` response ids `my0yc85gzlt1tx` (MOW/invertibility/gcd) and
  `my0ycbqiul072a` (HSMR/del Rey closed-form inverse);
* `fetch_content` response id `my0ych3qdtfs16` (HSMR2019 repository PDF, full
  text) and `my0ycmcovujbef` (del Rey 2013 PDF, full text). The MOW1984 PDF at
  the Wolfram URL exceeded the 20 MB fetch limit and is recorded as
  search-snippet/metadata only.

---

## 0. What is new relative to `round18_ca_spacetime`, `round18_ca_nonlinear`, `round18_ca_bridge` and the audits

Prior lanes treated almost exclusively the Rule-150 pair `(P_n, P_n^{-1})`
in the fixed standard layout. The wave-3 audit and heterodox critique showed
that the standard-coordinate radius gap `1 vs floor((n-1)/2)` is partly a
layout artifact: unit decimation `S -> S^m` (`m in (Z/n)^*`) maps
`supp(P_n^{-1})` to a ball of radius `floor((n-1)/3)`, and for odd `n`
Frobenius powers collapse layout-minimized radii. This lane generalizes the
inverse/duality/cost theory to **arbitrary cyclic polynomials and arbitrary
units** in `R_n`, and answers the layout-invariance question with exact
statements and explicit negatives:

1. **General units and inverses (R18CAG-02).** For every `n >= 2`,
   `p in R_n` is a unit iff `gcd(p, S^n+1)=1`; inverses are computed by
   extended Euclid (Bezout coefficient reduced mod `S^n+1`) and independently
   cross-checked by exact GF(2) circulant linear solve. **No inverse is found
   by searching over `2^n` candidate `q`.** Exact unit count
   `|U(R_n)| = 2^{(2^a-1)m} prod_i(2^{d_i}-1)` for `n=2^a m`, `m` odd, with
   `S^m+1 = prod f_i` of degrees `d_i`. Full census `2 <= n <= 14` (13,824
   units, 538 fixed, 6,643 distinct matched pairs, 0 failures).
2. **Duality involution `tau(p)=rev(p^{-1})` (R18CAG-03).** `tau` is an
   order-2 group automorphism of `U(R_n)` commuting with every unit decimation
   `sigma_m`; code duality `C_p^perp = C_{tau(p)}` and
   `lambda_{C^perp}=lambda_C` give `B(T_p)=B(T_{tau(p)})` on all labeled cuts
   for every unit `p`. Fixed subgroup `Fix(tau)={p: p rev(p)=1}`; distinct
   matched pairs start at `n=5`; **`n=4` is completely degenerate** (all 8
   units fixed, `P_4=Q_4`, 0 pairs); `n=2,3` also have 0 pairs. Exhaustive
   lambda-profile certificate on all canonical cuts for **all** distinct pairs
   at `n=5,6,7` (186,848 cuts, 0 mismatches).
3. **Layout-invariant invariants and causal bridge (R18CAG-04).** Define
   `rho_circ(p)=min_{m in U_n} rho(sigma_m(p))` and
   `rho_span(p)=min_{m in U_n, c in Z_n} rho(S^c sigma_m(p))`. Then
   `rho_span <= rho_circ <= rho` and
   `rho_circ(p) >= ceil((|supp(p)|-1)/2)`. For **any deterministic layered
   presentation in any cyclic labeling**, `Sigma(C) >= rho(sigma_m p) >=
   rho_circ(p)`, and a single radius-`rho_circ` linear layer in an optimal
   layout attains equality. Thus `A_min^circ(T_p)=rho_circ(p)`,
   one-layer-min-radius`^circ=rho_circ(p)`, and
   `Omega_min^circ(T_p)=n(2rho_circ(p)+1)` for `p != 1`; the identity `p=1`
   has the `tau=0` empty presentation with all costs 0. Optional output-twist
   variant gives `A_min^span(T_p)=rho_span(p)`.
4. **All-`n` extensive layout-invariant separation (R18CAG-05)** beyond the
   standard coordinate, for the same matched Rule-150 pair `n >= 5, 3 not
   dividing n`: `rho_circ(P_n)=1`, `rho_circ(Q_n)=floor((n-1)/3)`,
   `rho_span` equal to the same, and support sizes `3` vs `2k+1`
   (`k=floor((n-1)/3)`). Slope `1/3` in radius, `2/3` in support; ratios
   diverge. Exact certificate all 38 `n in [4,60]` with `3 not dividing n`.
5. **Shared-layout no-go (R18CAG-06).** If one insists on the **same** unit
   decimation `m` for both pair members, the radius gap
   `|rho(sigma_m P_n)-rho(sigma_m Q_n)|` has minimum **0** for `n=1 mod 3`
   and **1** for `n=2 mod 3` (attained at `m0=3^{-1} mod n`); maximum
   `floor((n-1)/2)-1` at `m=1`. So the extensive separation is not a
   shared-layout invariant; it requires per-tensor layout minimization.
6. **Fixed-layout repeated execution (R18CAG-07).** For every unit `p` and
   `k >= 1` with `2 k rho(p) < n`, `rho(p^k)=k rho(p)` exactly (unwrapped
   support has no wrap collisions and extreme coefficient 1). Fixed-layout
   causal area `A_min(T_{p^k})=k rho(p)` is linear in `k` in this regime.
   Certificate: 9,834 checks over all units `2 <= n <= 14`, 0 failures.
7. **Layout-invariant repeated-execution no-go (R18CAG-08).** In
   characteristic 2, `p^{2^a}=sigma_{2^a}(p)` for every `p` and `a >= 0`; for
   odd `n`, `sigma_{2^a}` is a ring automorphism, hence
   `rho_circ(p^{2^a})=rho_circ(p)` and `|supp(p^{2^a})|=|supp(p)|` for all
   `p,a`. Layout-invariant cost cannot grow along Frobenius powers even though
   the fixed-layout radius can grow as `2^a rho(p)`. In the finite linear
   regime `n <= 12`, 183 of 2,611 checks have strict reduction
   `rho_circ(p^k) < k rho_circ(p)`. For Rule-150 powers the layout gap is
   preserved at `2^a` powers but can **reverse** at other `k` (6 exact
   reversals in the declared table, e.g. `n=13,k=5`: `P^5` layout radius 4 vs
   `Q^5` layout radius 1).
8. **Multi-rule radius-one causal depth (R18CAG-09).** Radius-one unit masks
   are `{1,S,S^{-1}}` when `3|n` and `{1,S,S^{-1},P_n}` when `3 not dividing
   n`. If `3|n`, every product is a shift, so every non-monomial unit has
   `D1=infinity` at every depth (**proved no-go**; exact at `n=3,6,9,12`).
   When `3 not dividing n`, the generated subgroup is `tau`-invariant
   (`tau(S)=S^{-1}`, `tau(P_n)=Q_n=P_n^{ord(P_n)-1}`), so reachability does
   not separate matched pairs (0 mixed pairs in the `n <= 12` census); finite
   gaps exist (max 29 at `n=11`). Layout-minimized `D1_circ` reduces standard
   depths (`n=11: 30->15`, `n=13: 20->5`, `n=5: 2->1` tie).
9. **Composition algebra and non-subadditivity negative (R18CAG-10).**
   `tau(ab)=tau(a)tau(b)`, `rho(ab)<=rho(a)+rho(b)`, `tau(a^k)=tau(a)^k`,
   `B(T_{a^k})=B(T_{tau(a)^k})`. **However `rho_circ` and `rho_span` are NOT
   subadditive**: exact counterexamples are `n=7, a=2, b=25, ab=50` with
   `rho_circ(a)+rho_circ(b)=2 < 3=rho_circ(ab)`, and `n=8`, span witness
   `a=7,b=37,ab=251` with `2<3`. Thus layout-minimized radii are not
   compositional resource monotones.
10. **Degeneracies and honest ties (R18CAG-11).** Identity `p=1` costs 0 via
    `tau=0`; `n=4` all units self-dual; `n=2,3` no distinct pairs;
    unconstrained depth/spacetime volume/peak memory tie; shared-layout gap
    collapses; layout-invariant repeated cost is Frobenius-bounded; multi-rule
    reachability does not separate; `rho_circ`/`rho_span` are static
    support-bandwidth invariants connected to causal costs only through the
    declared layout-minimized coordinate. No geometric-price, quantum/SR,
    physics or nonlinear matched-pair claims.

---

## 1. Declared conventions, fields, caps

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| ring | `R_n = GF(2)[S]/(S^n - 1) = GF(2)[S]/(S^n + 1)`; bit `e` is coefficient of `S^e`, `0 <= e < n` |
| cyclic product | bit-mask convolution reduced mod `S^n+1` |
| circulant `P_p` | row `i` bit `j` iff bit `(j-i) mod n` of `p` is set |
| boundary tensor | `T_p` graph tensor of `C_p={(x,P_p x)}` over `Q`, amplitudes 1, `2n` legs `(x_0..x_{n-1}, y_0..y_{n-1})` |
| `rho(p)` | `max_{e in supp(p)} min(e,n-e)`, `rho(1)=0` |
| `sigma_m` | exponent map `e -> m e mod n`; for `m in U_n=(Z/n)^*` it is a ring automorphism and a cell relabeling |
| `rev(p)` | exponent map `e -> -e mod n` |
| `tau(p)` | `rev(p^{-1})` on units; order-2 group automorphism, commutes with `sigma_m` |
| `rho_circ(p)` | `min_{m in U_n} rho(sigma_m(p))` |
| `rho_span(p)` | `min_{m in U_n, c in Z_n} rho(S^c sigma_m(p))` (optional output-twist variant) |
| `D1(p)` | shortest nonnegative word length in the unit radius-one mask library (`1,S,S^{-1}` or `+P_n`) |
| `B(T)` | complete labeled boundary spectrum over all nonempty proper labeled leg subsets, including multiplicity |
| model `G` | periodic ring, deterministic layered translation-invariant Boolean layers of radii `R_s`, exact integer costs `tau,R,Sigma,A,Omega,V,M_peak,M_cum` (same conventions as `R18CA-`/`R18CAB-`, cited as committed text) |
| exact arithmetic | int, GF(2) bit masks, extended Euclid, GF(2) elimination, exact group BFS, exact integer combinatorics |
| no float/RNG/clock/third-party/sibling import | all declared `True` |

Declared caps (`results.json["conventions"]["caps"]`):

* unit census `2 <= n <= 14`;
* extended-Euclid vs linear-solve cross-check: all units `n <= 12`, all
  polynomials `n <= 10`;
* exhaustive duality lambda spectrum: all distinct pairs at `n=5,6,7`;
* Rule-150 layout/shared-gap rows: `4 <= n <= 60`, `3` not dividing `n` (38 rows);
* fixed-layout power law: all units `2 <= n <= 14`;
* Rule-150 power/layout table: `n in {5,7,8,10,11,13,14}`, `1 <= k <= floor((n-1)/2)`;
* Frobenius identity: all units `2 <= n <= 12`; odd-`n` layout-radius
  invariance `n <= 11`; strict-reduction rows `2 <= n <= 12`;
* multi-rule BFS census: all units `2 <= n <= 12`;
* layout-minimized `D1_circ`: `n in {5,7,8,10,11,13,14}`;
* composition certificates: `n in {5,7,8,10,11}`, first-factor cap 50 when the
  unit group size exceeds 50;
* layout non-subadditivity search: `4 <= n <= 8` first counterexample in
  lexicographic order (exhaustive when `None`).

---

## 2. Theorem R18CAG-02 (proved, all `n >= 2`): general unit/inverse theory and exact unit counts

**Statement.** In `R_n = GF(2)[S]/(S^n+1)`:

```
(i)   p in R_n is a unit  <=>  gcd(p, S^n+1) = 1 in GF(2)[S] ;
(ii)  if g=1, extended Euclid gives s*p + t*(S^n+1)=1, and
      p^{-1} = s mod (S^n+1) is the unique q in R_n with p*q=1 ;
(iii) equivalently q is the unique solution of the GF(2) linear system
      M_p q = e_0, where (M_p)_{i,j} = p_{(i-j) mod n} ;
(iv)  for n=2^a m with m odd, S^n+1 = (S^m+1)^{2^a}; if
      S^m+1 = prod_i f_i is the squarefree factorization into irreducibles
      of degrees d_i over GF(2), then
      |U(R_n)| = 2^{(2^a-1)m} * prod_i (2^{d_i}-1) .
```

**Proof.** (i) `R_n` is a quotient of the PID `GF(2)[S]`; the image of `p` is a
unit iff `p` is coprime to the modulus `S^n+1`, i.e. `gcd(p,S^n+1)=1`.
(ii) Bezout gives `s p + t(S^n+1)=1`; reducing mod `S^n+1` gives `s p = 1`.
Conversely if `p q=1`, uniqueness follows because `p(q-q')=0` and `p` is a
unit. (iii) The coefficient of `S^i` in `p q` is
`sum_j p_{(i-j) mod n} q_j`, which is row `i` of `M_p` applied to `q`; `pq=1`
iff `M_p q = e_0`. When `gcd(p,S^n+1)=1`, multiplication by `p` is a bijection
on `R_n`, so `M_p` is invertible and has a unique solution. (iv) In
characteristic 2, `S^n+1 = (S^m+1)^{2^a}` by Frobenius. Since `m` is odd,
`S^m+1` is squarefree; let `S^m+1 = prod_i f_i` with distinct irreducibles of
degrees `d_i`. By CRT, `R_n ≅ prod_i GF(2)[S]/(f_i^{2^a})`. An element of
`GF(2)[S]/(f^{2^a})` is a unit iff `f` does not divide it; the number of
non-units is the size of the ideal `(f)`, namely `2^{deg f * (2^a-1)}`, out of
`2^{deg f * 2^a}` elements. Thus the unit count in that factor is
`2^{d_i(2^a-1)}(2^{d_i}-1)`; multiplying over `i` gives
`2^{(2^a-1) sum d_i} prod_i(2^{d_i}-1)` and `sum d_i = m`. `square`

**Exact certificates.**

* `unit_inverse_census` (`2 <= n <= 14`): for every `p in 1..2^n-1` the inverse
  is computed by extended Euclid (`inverse_ext_gcd`); when a unit is returned
  the code verifies `p*q=1` in `R_n` and `gcd(p,S^n+1)=1`; no candidate `q` is
  searched. 13,824 units verified, 0 failures. Unit counts match the exact
  factor-degree formula in all 13 rows:

| `n` | units | formula | fixed by `tau` | distinct pairs | max gap `rho` | max gap `rho_circ` | max gap `rho_span` | max gap support |
|---|---|---|---|---|---|---|---|---|
| 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| 3 | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| 4 | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 0 |
| 5 | 15 | 15 | 5 | 5 | 1 | 0 | 0 | 0 |
| 6 | 24 | 24 | 12 | 6 | 1 | 1 | 0 | 0 |
| 7 | 49 | 49 | 7 | 21 | 2 | 1 | 1 | 2 |
| 8 | 128 | 128 | 32 | 48 | 2 | 2 | 1 | 2 |
| 9 | 189 | 189 | 27 | 81 | 2 | 1 | 1 | 2 |
| 10 | 480 | 480 | 40 | 220 | 3 | 3 | 2 | 4 |
| 11 | 1023 | 1023 | 33 | 495 | 4 | 3 | 2 | 4 |
| 12 | 1536 | 1536 | 192 | 672 | 4 | 4 | 2 | 4 |
| 13 | 4095 | 4095 | 65 | 2015 | 5 | 4 | 3 | 6 |
| 14 | 6272 | 6272 | 112 | 3080 | 5 | 5 | 3 | 6 |

* `linear_solve_crosscheck`: for all units `2 <= n <= 12` the extended-Euclid
  inverse equals the exact GF(2) Gaussian-elimination solution (and `M_p` has
  rank `n`); for all polynomials `2 <= n <= 10`, `p` is a unit iff
  `rank(M_p)=n`; 0 mismatches and 0 rank-criterion failures.
* Example factor degrees used by the formula: `m=1:[1]`, `3:[1,2]`,
  `5:[1,4]`, `7:[1,3,3]`, `9:[1,2,6]`, `11:[1,10]`, `13:[1,12]`.

**Scope caveat.** The enumeration over the `2^n` polynomials `p` for `n <= 14`
is only to classify units/counts; inverse computation per `p` is polynomial
extended Euclid/linear solve. MOW1984 and HSMR2019 state the gcd criterion as
background; the proof here is self-contained.

---

## 3. Theorem R18CAG-03 (proved, all units): duality involution `tau`, matched complete spectra, degeneracies

**Statements.**

1. `tau(p)=rev(p^{-1})` is an order-2 group automorphism of `U(R_n)`:
   `tau(ab)=tau(a)tau(b)`, `tau^2=id`, and `tau(sigma_m(p))=sigma_m(tau(p))`
   for every `m in U_n`.
2. For every unit `p`, `B(T_p)=B(T_{tau(p)})` on every labeled boundary cut.
3. The fixed set `Fix(tau)={p: p rev(p)=1}` is a subgroup of `U(R_n)`
   containing `1` and all shifts `S^s`; distinct matched pairs are exactly
   `{p,tau(p)}` with `tau(p) != p`.
4. `p=1` is the identity (`tau=0`); `n=4` has all 8 units fixed (`P_4=Q_4`,
   0 distinct pairs); `n=2,3` also have 0 distinct pairs; distinct pairs first
   occur at `n=5`.

**Proof.** `rev` is a ring automorphism (it sends `S` to `S^{-1}` and preserves
addition/multiplication since `R_n` is commutative); inversion is an
automorphism of the abelian unit group, so `tau=rev o inv` is a group
automorphism; `tau^2(p)=rev((rev(p^{-1}))^{-1})=rev(rev(p))=p`. It commutes
with `sigma_m` because `rev` and `sigma_m` commute (`sigma_m(S^{-e}) = S^{-me}
= rev(sigma_m(S^e))`) and inversion commutes with every ring automorphism. For
the graph code `C_p={(x,P_p x)}`, a vector `(u,v)` is orthogonal to all
`(x,P_p x)` iff `u^T x + v^T P_p x=0` for all `x`, i.e. `u=P_p^T v`, i.e.
`v=(P_p^T)^{-1} u`. For circulant `P_p`, `P_p^T` is the circulant of
`rev(p)`, so `(P_p^T)^{-1}` is the circulant of `rev(p)^{-1}=tau(p)`. Thus
`C_p^perp = C_{tau(p)}`. The projection-rank identity
`lambda_{C^perp}(A)=lambda_C(A)` (proved in `R18CA-03`, restated in-lane for
the certificate) gives equal `lambda` on every labeled cut; the flat-spectrum
lemma (`R18CA-01/03` cited as committed text) then gives identical complete
labeled boundary spectra. `Fix(tau)` is the kernel of the involution `p ->
p^{-1} rev(p)^{-1}` or the fixed subgroup of a group automorphism of order 2,
hence a subgroup. `1` and shifts `S^s`: `tau(S^s)=rev(S^{-s})=S^s`. At `n=4`,
direct exact enumeration shows all 8 units are fixed (verified in the census);
`n=2,3` have 2 and 3 units all fixed. For `n>=5` Rule 150 gives distinct pairs
when `3` does not divide `n`; `n=6,9,12` census gives distinct pairs as well.
`square`

**Exact certificates.** Exhaustive canonical-cut `lambda` equality for all
distinct `tau` pairs at `n=5,6,7` (via exact GF(2) projection ranks):

| `n` | distinct pairs | canonical cuts per pair | cuts checked | max `lambda` | mismatches |
|---|---|---|---|---|---|
| 5 | 5 | 511 | 2,555 | 5 | 0 |
| 6 | 6 | 2,047 | 12,282 | 6 | 0 |
| 7 | 21 | 8,191 | 172,011 | 7 | 0 |

Total **186,848 cuts, 0 mismatches**. Census invariants: `tau^2=id` and
`tau`-decimation commutation checked on all units (commutation `n<=10`);
0 failures. Note: the flat-spectrum identity itself is an inherited theorem
(restated, with a new projection-rank certificate), not a new discovery.

**Scope.** The converse (equal complete `B` implies `tau`-related) is **not**
claimed; the census groups units by `tau` by construction. All results are for
the additive graph-tensor class on the periodic ring.

---

## 4. Theorem R18CAG-04 (proved, all `n`): layout invariants and layout-invariant causal bridge

**Definitions.** For `p in R_n` and `U_n=(Z/n)^*`:

```
rho_circ(p) = min_{m in U_n} rho(sigma_m(p))
rho_span(p) = min_{m in U_n} min_{c in Z_n} rho(S^c sigma_m(p))
```

**Statement.**

```
(i)    rho_span(p) <= rho_circ(p) <= rho(p) ;
(ii)   rho_circ(p) >= ceil((|supp(p)|-1)/2)  and same for rho_span ;
(iii)  sigma_m is a ring automorphism and a cell relabeling: T_{sigma_m(p)}
       is obtained from T_p by the cell permutation i -> m^{-1} i on both
       boundaries, hence has the same labeled-cut spectrum up to the induced
       leg relabeling;
(iv)   for any deterministic model-G presentation C of T_{sigma_m(p)} in any
       cyclic labeling, Sigma(C) >= rho(sigma_m(p)) >= rho_circ(p);
(v)    equality is attained in an optimal layout: for p != 1,
       A_min^circ(T_p)=rho_circ(p), one-layer-min-radius^circ=rho_circ(p),
       Omega_min^circ(T_p)=n(2rho_circ(p)+1);
       for p=1 the empty tau=0 presentation gives 0 in all three coordinates;
(vi)   the output-twist variant (quotienting output-boundary translations S^c)
       gives A_min^span(T_p)=rho_span(p) with the same identity exception.
```

**Proof.** (i)-(ii) are immediate from taking minima and from the fact that
every ball of radius `R < n/2` in `Z_n` has `2R+1` points; for even `n` and
`R=n/2` the ball is all `n` points, which is still `>= ceil((|supp|-1)/2)`
for `|supp|<=n`, so the bound holds in all cases. (iii) A ring automorphism
`sigma_m` maps the translation operator `S^e` to `S^{me}`; conjugating a
translation-invariant presentation by the cell permutation `i -> m^{-1} i`
transforms the same local computation with offsets multiplied by `m`, so the
boundary map is `sigma_m(p)` (and costs change only through the new circular
distances). The boundary tensor is transported by the same cell permutation on
both input and output legs. (iv) The causal-cone induction of `R18CA-04`
applies in every cyclic labeling: after layers with radii `R_s`, output cell
`i` depends only on inputs in the circular ball of radius `Sigma(C)`. If
`Sigma < rho(sigma_m p)`, an output bit at an attaining support offset
genuinely depends on an input outside the cone (flipping that input flips the
output), contradiction. Since `rho(sigma_m p) >= rho_circ(p)`, the lower bound
holds in every layout. (v) A single linear layer of radius `rho_circ(p)` in an
optimal layout computes `T_p` (with the corresponding decimated local rule)
and attains `Sigma=rho_circ`, `A=rho_circ`, `Omega=n(2rho_circ+1)`; lower
bounds match. For `p=1`, `rho_circ=0` and the empty `tau=0` presentation has
`A=Sigma=Omega=0` (the formula `n(2rho+1)=n` is restricted to `p != 1`, an
explicit edge case inherited from the spacetime audit D7). (vi) The same
argument with `c` minimizing `rho(S^c sigma_m p)` gives the span variant; note
that output shifts are only a boundary-leg twist, not a physical ring
relabeling, and are reported separately. `square`

**Bridge status and scope warning.** This is a causal-cone bridge for arbitrary
deterministic layers (linear or nonlinear) but the cost coordinate is a
**declared coordinate-wise layout minimum** over `U_n` (or over `U_n` plus
output twists). It is not a layout-free operational cost and not a function of
`B(T)`.

---

## 5. Theorem R18CAG-05 (proved, all `n >= 5`, `3` not dividing `n`): extensive layout-invariant separation

**Statement.** Let `n >= 5`, `3` not dividing `n`, `k=floor((n-1)/3)`,
`P_n=1+S+S^{-1}`, `Q_n=P_n^{-1}=D_k(S^3)` (HSMR2019 Theorem 4, proved
self-containedly in `R18CA-02` as committed text). Then

```
rho_circ(P_n)=1,   rho_circ(Q_n)=k,
rho_span(P_n)=1,   rho_span(Q_n)=k,
|supp(P_n)|=3,     |supp(Q_n)|=2k+1,
rho(P_n)=1,        rho(Q_n)=floor((n-1)/2)  (fixed standard layout) .
```

Consequently the layout-invariant causal coordinates of Theorem R18CAG-04 are:

| coordinate | `T_{P_n}` | `T_{Q_n}` |
|---|---|---|
| layout-invariant causal area `A_min^circ` | 1 | `k=floor((n-1)/3)` |
| layout-invariant one-layer radius | 1 | `k` |
| layout-invariant communication volume `Omega_min^circ` | `3n` | `n(2k+1)` |
| layout-invariant support size | 3 | `2k+1` |
| fixed-layout causal area `A_min` | 1 | `floor((n-1)/2)` |
| fixed-layout communication volume | `3n` | `n(2floor((n-1)/2)+1)` |

**Proof.** `supp(P_n)={0,1,n-1}` has size 3 and radius 1. By the residue
description of `Q_n`, `supp(Q_n)={e in [0,n-1]: e mod 3 in {0,n mod 3}}` of
size `2k+1`. Let `m0=3^{-1} mod n` (exists since `3` does not divide `n`);
`sigma_{m0}(D_k(S^3)) = D_k(S)` because `3 m0 = 1 mod n`, i.e. the ball of
radius `k` (explicitly `n=3k+r`, `r in {1,2}`, `m0=2k+1` if `r=1` and
`m0=k+1` if `r=2`, both giving `3 m0 = 1 mod n`). Hence
`rho_circ(Q_n) <= rho(D_k(S))=k`. Conversely every decimation preserves support
size `2k+1`; a set of `2k+1` points in `Z_n` has radius at least `k` because a
ball of radius `R` has at most `2R+1` points. Thus `rho_circ(Q_n)=k`. For
`P_n`, support size 3 gives `rho_circ(P_n)>=1` and `m=1` attains 1. The span
variant gives the same values because after decimation `Q_n` is already the
ball of radius `k` centered at 0 (so `c=0` attains `k`), and `P_n` is already
radius 1. Fixed-layout radii `1` and `floor((n-1)/2)` are the `R18CA-02`
result. Ratios `k/1 -> infinity` and `(2k+1)/3 -> infinity`; slope `1/3` in
radius and `2/3` in support size. The case `n=4` has `k=1` and `P_4=Q_4`, so
the "pair" is a single tensor with both layout radii 1. `square`

**Exact certificate (`rule150_layout_certificate`).** All 38 `n in [4,60]`
with `3` not dividing `n` verify inverse identity `P_n Q_n=1`, support
masks/sizes, `rho` formulas, `rho_circ`, `rho_span`, shared-layout gaps and
`ok` flags: **0 failures**. Selected rows:

| `n` | `k` | `rho` P/Q | `rho_circ` P/Q | `rho_span` P/Q | `|supp(Q)|` | shared min gap | gap at `m0` | shared max gap |
|---|---|---|---|---|---|---|---|---|
| 4 | 1 | 1/1 | 1/1 | 1/1 | 3 | 0 | 0 | 0 |
| 5 | 1 | 1/2 | 1/1 | 1/1 | 3 | 1 | 1 | 1 |
| 7 | 2 | 1/3 | 1/2 | 1/2 | 5 | 0 | 0 | 2 |
| 8 | 2 | 1/3 | 1/2 | 1/2 | 5 | 1 | 1 | 2 |
| 10 | 3 | 1/4 | 1/3 | 1/3 | 7 | 0 | 0 | 3 |
| 11 | 3 | 1/5 | 1/3 | 1/3 | 7 | 1 | 1 | 4 |
| 13 | 4 | 1/6 | 1/4 | 1/4 | 9 | 0 | 0 | 5 |
| 16 | 5 | 1/7 | 1/5 | 1/5 | 11 | 0 | 0 | 6 |
| 32 | 10 | 1/15 | 1/10 | 1/10 | 21 | 1 | 1 | 14 |

**Honest note.** The extensive separation lives in the layout-minimized
radius/support/communication coordinates (and fixed-layout radius/area); it is
not an unbounded-depth or unbounded-spacetime-volume separation (depth 1 and
`V=n` tie; inherited honest ties).

---

## 6. Theorem R18CAG-06 (proved, all `n >= 5`, `3` not dividing `n`): shared-layout no-go

**Statement.** For the Rule-150 pair,

```
min_{m in U_n} |rho(sigma_m(P_n)) - rho(sigma_m(Q_n))|
    = 0  if n = 1 (mod 3),
    = 1  if n = 2 (mod 3),
```

attained at `m0 = 3^{-1} mod n`; moreover
`max_{m in U_n} |...| = floor((n-1)/2)-1` attained at `m=1`.

**Proof.** For any unit `m`, `sigma_m(P_n)` has support `{0, +/- m}`, so
`rho(sigma_m(P_n)) = ||m||_n := min(m, n-m)`. Let
`E_n = {e in [0,n-1]: e mod 3 in {0, n mod 3}}` be the support of `Q_n`; then
`supp(sigma_m(Q_n)) = {m e mod n : e in E_n}`. For `n=1 mod 3`, `E_n` has
residues `{0,1}`; at `m0=3^{-1}` with `n=3k+1` we have `m0=2k+1` (signed rep
`-k`) and `sigma_{m0}(Q_n)=D_k(S)` is the ball of radius `k`;
`sigma_{m0}(P_n)` has support `{0, ±k}` and radius `k`, so the gap is 0. For
`n=2 mod 3`, `n=3k+2`, `m0=3^{-1}=k+1`, and `sigma_{m0}(Q_n)=D_k(S)` has
radius `k` while `rho(sigma_{m0}(P_n))=||k+1||=k+1`, so gap 1. To show no `m`
gives gap 0: `rho(sigma_m(Q_n)) = ||m||` would require some `e in E_n` with
`||m e|| = ||m||`, i.e. `m e ≡ ± m mod n`, i.e. `e ≡ ± 1 mod n` (since `m` is
a unit). But for `n=2 mod 3`, `E_n` has residues `{0,2}`, so neither `+1` nor
`-1` lies in `E_n`; hence `||m e|| != ||m||` for every `e in E_n`, and the
maximum over `e in E_n` cannot equal `||m||`. Thus the gap is at least 1 for
every `m` and equals 1 at `m0`. For the maximum: at `m=1`, `rho(P_n)=1` and
`rho(Q_n)=floor((n-1)/2)`, giving gap `floor((n-1)/2)-1`; exact rows for the
declared 38 `n` confirm no `m` exceeds this (the row field `shared_max_gap`
matches; note `m=1` witnesses the maximum in every declared row). `square`

**Interpretation.** The pair's radius discrepancy is highly layout-sensitive:
a single shared layout chosen to minimize the discrepancy collapses the gap to
0 or 1, while `m=1` displays the large standard gap. The layout-invariant
per-tensor invariants `rho_circ(P_n)=1` and `rho_circ(Q_n)=k` remain
extensive; claims must say precisely that extensive separation requires
**coordinate-wise per-tensor layout minimization**, not a shared layout.

---

## 7. Theorem R18CAG-07 (proved, all units): fixed-layout repeated execution is exactly linear

**Statement.** Let `p in U(R_n)` and `k >= 1` with `2 k rho(p) < n`. Then

```
rho(p^k) = k * rho(p) .
```

Hence fixed-layout causal area `A_min(T_{p^k}) = k rho(p)` exactly in the
declared regime, and `B(T_{p^k}) = B(T_{tau(p)^k})` for all `k >= 0`.
Also `rho(ab) <= rho(a)+rho(b)` for all units `a,b`.

**Proof.** Let `r=rho(p)`. Choose signed representatives of support exponents
in `[-floor(n/2), floor(n/2)]`; by definition of `rho` all lie in `[-r,r]`
(and for `r=n/2`, `k=1` is the only value with `2kr<n`, for which the claim is
trivial). In the unwrapped product `p^k` (ordinary GF(2)[S] product before
reduction mod `S^n+1`), every exponent is a sum of `k` numbers in `[-r,r]`,
hence lies in `[-kr,kr]`. Because `2kr<n`, the residues mod `n` of the
integers in `[-kr,kr]` are pairwise distinct, so reduction mod `S^n+1` cannot
cancel terms with different sums. Since some support exponent attains
`|e|=r` (i.e. signed representative `+r` or `-r`), the coefficient of the
extreme monomial `S^{kr}` (or `S^{-kr}`) receives exactly the all-extreme
product and equals 1. Its circular distance from 0 is `min(kr,n-kr)=kr` since
`kr<n/2`; so `rho(p^k)>=kr`. Conversely every exponent sum has circular
distance `<= k r` by the triangle inequality on the circular metric, so
`rho(p^k)=kr`. Subadditivity `rho(ab)<=rho(a)+rho(b)` follows from
`min((f+g) mod n, n-(f+g) mod n) <= min(f,n-f)+min(g,n-g)` for every pair of
support exponents; equivalently the same unwrapped argument without the
injectivity condition. `square`

**Exact certificate (`fixed_layout_power_certificate`).** All units
`2 <= n <= 14`, all powers `k` with `2k rho(p)<n`: **9,834 checks, 0
failures** (excluding `p=1` with `rho=0` and the wrapped regime recorded as
`excluded_flat_or_wrapped`). Composition certificate (`composition_certificate`)
verifies `rho(ab)<=rho(a)+rho(b)`, `tau(ab)=tau(a)tau(b)`, `tau(a^k)=tau(a)^k`
on the declared caps with 0 failures.

**Open gap.** No closed form is claimed for `rho(Q_n^k)` at `k>1` (values
recorded in the declared table only) nor for `rho_circ(p^k)` in general.

---

## 8. Theorem R18CAG-08 (proved): layout-invariant repeated-execution no-go via Frobenius

**Statement.**

```
(i)  For every p in R_n and every a >= 0, p^{2^a} = sigma_{2^a}(p)
     in R_n (Frobenius in characteristic 2).
(ii) For odd n and every a >= 1, 2^a in U_n, so sigma_{2^a} is a ring
     automorphism; hence rho_circ(p^{2^a})=rho_circ(p) and
     |supp(p^{2^a})|=|supp(p)| for every p in R_n.
(iii) Consequently layout-invariant causal costs (A_min^circ, Omega_min^circ)
      do not grow along Frobenius powers, while the fixed-layout radius
      rho(p^{2^a}) can grow as 2^a rho(p) when 2*2^a rho(p) < n (R18CAG-07).
(iv) There exist p,k in the fixed-layout linear regime with
     rho_circ(p^k) < k rho_circ(p): exact census n<=12 finds 183 strict
     reductions out of 2,611 linear-regime checks.
(v)  For Rule-150 powers k <= floor((n-1)/2), the layout-circ gap
     rho_circ(Q_n^k)-rho_circ(P_n^k) is preserved at Frobenius powers
     2^a (odd n) but can reverse sign at other k (6 reversals in the
     declared table, e.g. n=13,k=5: 4 vs 1).
```

**Proof.** (i) In characteristic 2, `(sum_e p_e S^e)^{2^a} = sum_e p_e S^{2^a e}`
because all binomial cross terms vanish by Frobenius (`(x+y)^2=x^2+y^2`).
The right side is exactly `sigma_{2^a}(p)` with XOR accumulation on colliding
exponents; reducing mod `S^n+1` preserves the identity. (ii) For odd `n`,
`gcd(2^a,n)=1`, so `sigma_{2^a}` permutes exponents and is a ring
automorphism. Thus `rho_circ(p^{2^a}) = min_m rho(sigma_m(sigma_{2^a} p)) =
min_{m'} rho(sigma_{m'} p) = rho_circ(p)` (as `m -> m 2^a` permutes `U_n`), and
support size is permutation-invariant. (iii) Immediate from (ii) and the
bridge. (iv)-(v) exact finite certificates (declared caps); the reversal
example is read directly from the exact row. `square`

**Scope warning.** The statement applies to layout-minimized `rho_circ`; the
standard fixed-layout law remains R18CAG-07. For even `n`, `2^a` is not a unit
and `sigma_{2^a}` is not an automorphism (collisions occur), so the
layout-radius invariance is stated only for odd `n`; the algebraic Frobenius
identity (i) holds for all `n`. Exact certificates: `frobenius_certificate`
identity checks all units `2 <= n <= 12` (0 failures), odd-layout checks all
units odd `n <= 11` (0 failures), strict reductions 183/2,611 at `n<=12`; the
Rule-150 power table `rule150_power_layout_table` has 29 rows, 0 failures and
6 reversed gap examples.

**Selected Rule-150 power layout rows** (`rho` fixed / `rho_circ`):

| `n` | `k` | `rho(P^k)` | `rho(Q^k)` | `rho_circ(P^k)` | `rho_circ(Q^k)` | Frobenius check |
|---|---|---|---|---|---|---|
| 5 | 1 | 1 | 2 | 1 | 1 | true |
| 5 | 2 | 2 | 1 | 1 | 1 | true |
| 7 | 1 | 1 | 3 | 1 | 2 | true |
| 7 | 2 | 2 | 2 | 1 | 2 | true |
| 7 | 3 | 3 | 3 | 2 | 1 | – (reversed) |
| 11 | 1 | 1 | 5 | 1 | 3 | true |
| 11 | 2 | 2 | 5 | 1 | 3 | true |
| 11 | 3 | 3 | 4 | 3 | 4 | – |
| 11 | 4 | 4 | 3 | 1 | 3 | true |
| 11 | 5 | 5 | 5 | 4 | 2 | – (reversed) |
| 13 | 1 | 1 | 6 | 1 | 4 | true |
| 13 | 2 | 2 | 6 | 1 | 4 | true |
| 13 | 4 | 4 | 4 | 1 | 4 | true |
| 13 | 5 | 5 | 3 | 4 | 1 | – (reversed) |
| 14 | 5 | 5 | 6 | 5 | 4 | – (reversed) |
| 14 | 6 | 6 | 6 | 4 | 2 | – (reversed) |

**Honest negative.** Fixed-layout repeated-execution separation is extensive
(`rho(P_n^k)=k` vs `rho(Q_n^k)` generally larger), but it is NOT a
layout-invariant law; at Frobenius powers the layout-min radii return to the
`k=1` values, and at some other `k` the layout ordering even reverses. Any
claim of "repeated execution amplifies causal cost" must specify the declared
fixed labeling.

---

## 9. Theorem R18CAG-09 (proved, all `n`): multi-rule radius-one depth, reachability no-go and layout minimisation

**Statements.**

1. The radius-one masks (support in `{0,1,n-1}`) that are units in `R_n` are
   exactly `{1, S, S^{-1}}` when `3|n`, and `{1, S, S^{-1}, P_n}` when `3`
   does not divide `n`.
2. If `3|n`, every product of radius-one unit layers is a shift `S^s`;
   therefore every non-monomial unit `p` has `D1(p)=infinity` at every depth.
3. If `3` does not divide `n`, the subgroup `G_n=<1,S,S^{-1},P_n>` is
   `tau`-invariant: `tau(S)=S^{-1}` and
   `tau(P_n)=rev(P_n^{-1})=Q_n=P_n^{ord(P_n)-1} in <P_n>` (since `Q_n` is a
   positive power of `P_n`). Hence `D1(p)<infinity iff D1(tau(p))<infinity`;
   no matched distinct pair has mixed finite/infinite reachability.
4. `D1(p) >= rho(p)` for every unit `p` (each radius-one factor adds at most
   one to `rho`); finite `D1` gaps exist, and layout-minimized
   `D1_circ(p)=min_m D1(sigma_m(p))` can be strictly smaller than `D1(p)`.

**Proof.** A radius-one mask is supported in `{0,1,n-1}`; the 8 masks are
`0,1,S,S^{-1},1+S,1+S^{-1},S+S^{-1},1+S+S^{-1}`. Over GF(2), `1+S`,
`1+S^{-1}` and `S+S^{-1}` have the root `S=1`, and `1+S+S^{-1}=S^{-1}(S^2+S+1)`
has roots of order 3; since `S^n+1` has root 1 always and roots of order 3 iff
`3|n`, the non-monomial unit candidate is exactly `1+S+S^{-1}` when `3` does
not divide `n`. When `3|n` every unit radius-one mask is a monomial shift,
products are shifts, and a non-monomial unit is unreachable. When `3` does not
divide `n`, `tau` maps generators into the generated subgroup as above, and
`tau` is a group automorphism, so reachability is invariant. `D1>=rho` is the
triangle inequality for products of radius-one masks (`rho(1)=0`,
`rho(S^{±1})=1`, `rho(P_n)=1`). `square`

**Exact certificates.**

* `multi_rule_depth_certificate` (all units `2 <= n <= 12`, exact BFS on the
  finite unit subgroup): for `3|n` (`n=3,6,9,12`) reachable units equal the
  `n` shifts and non-monomial reachable = 0; total mixed reachability pairs =
  0; 0 failures. Summary:

| `n` | `3|n`? | unit generators | reachable/total units | pairs both finite `D1` | both infinite | mixed | max finite `D1` gap |
|---|---|---|---|---|---|---|---|
| 5 | no | `{1,S,S^{-1},P_5}` | 15/15 | 5 | 0 | 0 | 1 |
| 6 | yes | `{1,S,S^{-1}}` | 6/24 | 0 | 6 | 0 | 0 |
| 7 | no | `{1,S,S^{-1},P_7}` | 49/49 | 21 | 0 | 0 | 5 |
| 8 | no | `{1,S,S^{-1},P_8}` | 32/128 | 8 | 40 | 0 | 2 |
| 9 | yes | `{1,S,S^{-1}}` | 9/189 | 0 | 81 | 0 | 0 |
| 10 | no | `{1,S,S^{-1},P_10}` | 60/480 | 20 | 200 | 0 | 4 |
| 11 | no | `{1,S,S^{-1},P_11}` | 341/1023 | 165 | 330 | 0 | 29 |
| 12 | yes | `{1,S,S^{-1}}` | 12/1536 | 0 | 672 | 0 | 0 |

  The `n=11` max gap witness is `p=7` vs `tau(p)=1754` with `D1=2 vs 31`.
* `rule150_layout_depth_table` (exact BFS then min over `m in U_n`):

| `n` | standard `D1(P)` | standard `D1(Q)` | layout-min `D1(P)` | layout-min `D1(Q)` | finite layouts P/Q | tie? |
|---|---|---|---|---|---|---|
| 5 | 1 | 2 | 1 | 1 | 4/4 | yes |
| 7 | 1 | 6 | 1 | 3 | 6/6 | no |
| 8 | 1 | 3 | 1 | 3 | 2/2 | no |
| 10 | 1 | 5 | 1 | 5 | 2/2 | no |
| 11 | 1 | 30 | 1 | 15 | 10/10 | no |
| 13 | 1 | 20 | 1 | 5 | 12/12 | no |
| 14 | 1 | 13 | 1 | 13 | 2/2 | no |

**Honest negatives.** At `n=5` the layout-minimized depth ties (`1 vs 1`); the
standard `n=11` gap 30 shrinks to 15 and `n=13` 20 shrinks to 5. For even `n`
not dividing 3, only some layouts are reachable (`m=±1` in the table), so
layout minimization gives no improvement. No all-`n` slope theorem for
`D1_circ` is proved; the all-`n` result is the reachability/no-go theorem.

---

## 10. Theorem R18CAG-10 (proved): composition algebra and non-subadditivity of layout radii

**Statement.** For units `a,b in R_n`:

```
tau(ab)=tau(a)tau(b),   rho(ab)<=rho(a)+rho(b),
tau(a^k)=tau(a)^k,      B(T_{a^k})=B(T_{tau(a)^k}) for all k>=0 .
```

Composition of presentations concatenates `tau, V, Omega` and takes max for
`R`; tensor-level minima are subadditive. Exact pair certificates on declared
`n in {5,7,8,10,11}` with first-factor cap 50 when the unit group is larger
than 50: 0 failures for the `tau`/`rho` laws.

**Non-subadditivity of layout radii (proved negative).** The
layout-minimized radii `rho_circ` and `rho_span` are **not** subadditive:

```
n=7:  a=2 (mask 0b10), b=25 (mask 0b11001), ab=50 (mask 0b110010)
      rho_circ(a)=1, rho_circ(b)=1, rho_circ(ab)=3 > 2 = 1+1 .
n=8:  a=7, b=37, ab=251  (rho_span)
      rho_span(a)=1, rho_span(b)=1, rho_span(ab)=3 > 2 = 1+1 .
```

Exhaustive pair scans for `4 <= n <= 6` find no `rho_circ` counterexample;
`n=8` also has a `rho_circ` counterexample at `(a,b)=(2,8)` with product `16`
and `rho_circ=4`. This is recorded as a genuine obstruction: only the
fixed-layout `rho` is a compositional subadditive resource; layout-minimized
static radii are not resource monotones. Exact certificate
(`layout_subadditivity_report`) records the first lexicographic counterexample
for each `n` and each invariant.

**Proof of the positive part.** `tau` is a group automorphism (R18CAG-03),
giving product/power identities; `rho` subadditivity is the circular-metric
triangle inequality (R18CAG-07); `B(T_{a^k})=B(T_{tau(a)^k})` follows by
applying R18CAG-03 to the unit `a^k`. The negative part is witnessed by exact
integer evaluation in the declared counterexample rows. `square`

---

## 11. Degeneracies, honest ties and non-claims (R18CAG-11)

1. **Identity `p=1`, `tau=0`.** `rho(1)=0`, `rho_circ(1)=rho_span(1)=0`.
   The empty `tau=0` presentation is the identity map and has `A=Sigma=Omega=0`
   (`M_cum` at `tau=0` is `0` under `max(tau-1,0)`; the raw `n(tau-1)` from
   the earlier spacetime model would be `-n`, so we use the nonnegative
   convention). The formula `Omega_min=n(2rho_circ+1)` is restricted to
   `p != 1`, matching the spacetime audit D7.
2. **`n=4` degeneracy.** `P_4=Q_4` is self-inverse; in fact **all 8 units are
   `tau`-fixed**, so there are 0 distinct matched pairs and every separation
   coordinate ties trivially. `n=2,3` also have 0 distinct pairs.
3. **Honest ties in existing coordinates.** Unconstrained depth is 1 at radius
   `rho` for every non-identity tensor; unconstrained spacetime volume `V=n`
   and peak interlayer memory `0` tie for the matched pair (depth 1). The
   separation is in layout-minimized/standard causal area, one-layer radius,
   range-capped depth, communication volume, and support size.
4. **Shared-layout collapse.** R18CAG-06 shows the radius gap is not a
   shared-layout invariant; extensive separation requires per-tensor layout
   minimization.
5. **Layout-invariant repeated-execution collapse.** R18CAG-08 shows
   Frobenius squaring preserves the layout orbit; layout-minimized repeated
   cost is bounded along `2^a` powers.
6. **Non-compositional layout radius.** R18CAG-10 gives counterexamples to
   subadditivity of `rho_circ` and `rho_span`.
7. **Reachability no-go.** R18CAG-09 shows multi-rule radius-one reachability
   cannot separate a matched pair.
8. **Scope of the layout-invariant bridge.** `rho_circ` is a static
   support-bandwidth invariant; `A_min^circ=rho_circ` is a declared
   coordinate-wise layout-minimized cost, not a layout-free operational cost.
   No geometric-price separator, no nonlinear matched-spectrum causal
   separation, no matrix-multiplication/`omega>2` claim, no quantum or
   special-relativity or physical-spacetime claim, and no completed-theory
   claim is made.

---

## 12. Obstruction and gap register (O1-O11)

Machine-readable in `data/results.json["obstruction_register"]`.

* **O1 (proved no-go, shared layout).** Rule-150 shared-layout min gap is
  0 (`n=1 mod 3`) or 1 (`n=2 mod 3`); max gap at `m=1` is
  `floor((n-1)/2)-1`.
* **O2 (proved no-go, repeated execution).** Frobenius `p^{2^a}=sigma_{2^a}(p)`
  preserves the layout orbit for odd `n`; layout-invariant radius/support do
  not grow along `2^a` powers.
* **O3 (proved no-go, multi-rule reachability).** If `3|n`, radius-one unit
  layers are shifts and all non-monomial units have `D1=infinity`; if `3∤n`,
  `tau`-invariance forbids mixed finite/infinite matched pairs.
* **O4 (honest tie / degeneracy).** Identity `p=1` has `Omega_min=0` via
  `tau=0`; `n=4` all units fixed; `n=2,3` no distinct pairs; unconstrained
  depth/spacetime volume/peak memory tie.
* **O5 (proved bridge, declared layout coordinate).**
  `A_min^circ=rho_circ` for all deterministic model-G presentations in the
  layout-minimized coordinate; this is not an unlabeled/layout-free cost.
* **O6 (honest gap, open).** General fibre rigidity beyond `tau` and `n<=14`
  is open; no closed form for `rho(Q_n^k)` or `rho_circ(p^k)`; no general
  nonlinear matched-spectrum cost separation.
* **O7 (scope warning).** `rho_circ`/`rho_span` are static support-bandwidth
  invariants; no static-causal identification without the declared bridge.
* **O8 (caps).** All finite scans capped as declared; bounded checks never
  promoted to unbounded theorems.
* **O9 (non-claim).** No quantum, SR, physical-spacetime, biological/agency,
  matrix-multiplication or completed-theory claim.
* **O10 (non-claim, converse).** Duality gives `B(T_p)=B(T_{tau(p)})`; the
  converse (equal `B` implies `tau`-related) is not proved.
* **O11 (proved negative, non-monotone layout radius).** `rho_circ` and
  `rho_span` fail subadditivity (exact counterexamples `n=7` and `n=8`);
  they are not compositional resource monotones.

Open questions are listed in `data/results.json["obstruction_register"]["open_questions"]`.

---

## 13. Bounded exact certificates and reproducible checks

The runner executes **16 checks** (`data/results.json["checks"]`, all `true`):

| check | contents |
|---|---|
| C01 declarations/hygiene | exact-arithmetic flags, startup/fetch ids, source records |
| C02 unit inverse census | `2<=n<=14`, 13,824 units, 0 failures |
| C03 linear-solve cross-check | all units `n<=12`, rank all polynomials `n<=10`, 0 mismatches |
| C04 unit-count formula | exact factor degrees match enumeration `n=2..14` |
| C05 tau involution/commutation | 0 failures on declared caps |
| C06 duality spectrum | 186,848 cuts for all distinct pairs `n=5,6,7`, 0 mismatches |
| C07 Rule-150 layout | 38 rows `n in [4,60]`, 0 failures |
| C08 shared-layout no-go | min gap 0/1 and attained at `m0` on all rows |
| C09 fixed-layout power law | 9,834 checks `n<=14`, 0 failures |
| C10 Rule-150 power layout | 29 rows, 0 failures, 6 reversed-gap examples |
| C11 Frobenius orbit | identity `n<=12`, odd layout `n<=11`, 0 failures; 183 strict reductions / 2,611 |
| C12 multi-rule depth | BFS `n<=12`, 0 failures, 0 mixed reachability pairs |
| C13 Rule-150 layout depth | 7 rows, 0 failures |
| C14 composition | declared `n`, 0 failures |
| C15 provenance hashes | 9 root/sibling text files hashed read-only |
| C16 layout non-subadditivity | exact counterexamples `n=7` (`rho_circ`) and `n=8` (`rho_span`), exhaustive no-cex for `4<=n<=6` |

```
python3 -m experiments.round18_ca_general.run_all      # writes data/results.json + manifest.json (~12 s)
python3 -m pytest -q tests/test_round18_ca_general.py   # exact assertions on results and core (~13 s)
```

`manifest.json` records `lane`, `owner`, `round`, `prefix`, `command`,
`test_command`, `results_file`, `results_sha256`, `results_bytes`,
`source_sha256` over every owned source plus the test, `claim_count`,
`check_count`, `checks_passed`, `all_checks_passed`, `caps` and
`theorem_index`. Deterministic reruns reproduce `data/results.json` byte for
byte; `data/results.json` contains no floating-point values (tested).

---

## 14. Primary sources and provenance

Exact records (URLs, DOIs, response ids, normalized quote SHA-256, caveats) are
in `data/results.json["sources"]`. Read-only lineage texts are SHA-256 hashed
in `data/results.json["provenance_sha256"]` (never imported or executed).

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, "A closed formula
  for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
  *Applied Mathematics and Computation* **357** (2019) 23–34,
  DOI `10.1016/j.amc.2019.03.060`, repository PDF fetched in full (response
  `my0ych3qdtfs16`; search `my0ycbqiul072a`). Confirmed from the extracted
  text: abstract and Theorem 4 state `(n,3)=1` and
  `T~_n(x) ≡ D_k(x^3)=1+sum_{i=1}^k(x^{3i}+x^{-3i})` for `n=3k+r`,
  `r in {1,2}`; Theorem 1, Theorem 2, Theorem 3, Corollary 4, Table 2 and
  Example 2 (`n=10`) are present. Caveats: repository PDF copy; Section 5.1
  has an apparent typo `n ≡ 0 (mod 3)` while abstract/Theorem 4 use
  `(n,3)=1`; the `R=1` attribution to Encinas–del Rey (2007) was not
  independently fetched. Used as provenance/background; our unit/layout
  theorems are proved self-containedly.
* **DELREY2013** — A. Martín del Rey, "A Note on the Reversibility Of
  Elementary Cellular Automaton 150 With Periodic Boundary Conditions",
  *Romanian Journal of Information Science and Technology* **16**(4) (2013)
  365–372, no DOI in fetched PDF; URL
  `https://www.romjist.ro/content/pdf/08-amdelrey.pdf`, response
  `my0ycmcovujbef`. Confirmed from the extracted text: Proposition 1 state
  "The ECA (150) is reversible if and only if n ≠ 0 (mod 3)"; Theorem 2
  recalls the 2007 dipolynomial formula; Theorem 3/Corollary 4 give the
  circulant-matrix inverse. Caveats: journal article without recorded DOI;
  2007 attribution not independently fetched; no result depends on it.
* **MOW1984** — O. Martin, A. M. Odlyzko, S. Wolfram, "Algebraic Properties of
  Cellular Automata", *Comm. Math. Phys.* **93**(2) (1984) 219–258,
  DOI `10.1007/BF01223745`, URL
  `https://content.wolfram.com/sw-publications/2020/07/algebraic-properties-cellular-automata.pdf`,
  search response `my0yc85gzlt1tx`. Used as background for the polynomial
  representation `A^{(t+1)}(x) ≡ T(x)A^{(t)}(x) mod x^N-1`, the invertibility
  criterion `gcd(T(x),x^N-1)=1`, and the Rule-90 example
  `T(x)=x+x^{-1}`, `xT(x)=(x+1)^2` (never invertible). Caveat: the PDF
  exceeded the 20 MB fetch limit, so only search snippets/metadata were read;
  no theorem number is claimed and all statements used here are proved
  self-containedly in-lane.

**Novelty statement.** The consulted literature gives the gcd invertibility
criterion for additive CA on periodic rings and the Rule-150 inverse closed
form (HSMR2019 Theorem 4, del Rey 2013). It was not found to contain: the
general unit-group/duality involution `tau` package with exact unit-count
formula, the layout invariants `rho_circ`/`rho_span` and layout-invariant
causal bridge, the all-`n` shared-layout no-go (`min gap 0/1`), the exact
fixed-layout power law `rho(p^k)=k rho(p)` for general units, the Frobenius
layout-orbit no-go, or the exact radius-one reachability no-go when `3|n`.
We make no priority claim beyond "not found in the consulted sources".

**Internal lineage (committed text, never imported).**
`experiments/round18_ca_spacetime/notes.md` (model G, `R18CA-02/03/04/05/06/10`,
Rule-150 pair and honest ties); `experiments/round18_ca_nonlinear/notes.md`
(nonlinear dependency cone, transducer state counts, partitioned no-go);
`experiments/round18_ca_bridge/notes.md` (Model K, semigroup BFS, composition
laws, `D_1` values); `experiments/round18_ca_bridge_audit/notes.md` (D1/D2
corrections, sparse offsets, reversible-linear refutation); and
`experiments/round18_heterodox3/notes.md` (§5 CA layout/unit decimation,
shared-coordinate gaps and the call for a layout-invariant operational cost).
This lane answers the heterodox critique by proving the layout-minimized
bridge and its exact shared-layout, Frobenius and non-subadditivity limits.

---

## 15. Reproduction, caps, residual risks

```
python3 -m experiments.round18_ca_general.run_all      # ~12 s
python3 -m pytest -q tests/test_round18_ca_general.py   # ~13 s
```

**Residual risks.**
1. Bounded certificates cover only declared caps; all-`n` theorems are
   analytic and kept separate in claims/notes.
2. The layout-invariant bridge `A_min^circ=rho_circ` is a declared
   coordinate-wise layout-minimized cost, not a layout-free operational
   spacetime-volume/depth cost; unconstrained depth and volume still tie.
3. `rho_circ`/`rho_span` are not subadditive and are not resource monotones;
   general fibre rigidity beyond `tau` and `n<=14` is open.
4. The census enumerates `2^n` polynomials for `n<=14` to classify units/counts
   (inverses themselves are always computed by extended Euclid/linear solve);
   the exhaustive spectrum certificate covers `n=5,6,7` only.
5. MOW1984 was read from search snippets only (PDF over the fetch limit);
   HSMR2019 Section 5.1 has a typo; background sources do not affect any
   proof or certificate.
6. No geometric-price separation, no nonlinear matched-pair separation, no
   quantum/SR/physics/biological/matrix-multiplication claim.
