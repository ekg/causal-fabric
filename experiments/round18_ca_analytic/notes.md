# Round-18 Wave-5 lane `round18_ca_analytic` — layout-invariant (intrinsic) cellular-spacetime realization-cost separation

Owner `round18-ca-analytic` · round 18 · claim prefix **`R18CAA-`** · base
commit `30b6ffb` · owned paths `experiments/round18_ca_analytic/**` and
`tests/test_round18_ca_analytic.py`.

```
python3 -m experiments.round18_ca_analytic.run_all      # ~3 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round18_ca_analytic.py
```

All central arithmetic is exact: Python integers, GF(2) bit-mask cyclic
polynomials in `R_n = GF(2)[S]/(S^n+1)`, exact GF(2) cut ranks, exact integer
Gram matrices and exact integer characteristic polynomials (Faddeev–LeVerrier),
exact integer window-equivalence enumeration. **No floating point, no
randomness, no wall clock, no third-party import, no sibling-lane import**
(static AST scan, check `C10`). Bounded scans certify only their declared caps
(`data/results.json["conventions"]["caps"]`); every all-`n` statement is proved
analytically below. Status labels: **proved**, **independently reproduced**,
**bounded exact certificate**, **conjectural**, **refuted**, **open**.

Startup `web_search` response id **`my0y8c7jf83miw`**; primary-source
`fetch_content` response id **`my0y8h1zl3phgp`** (`TAO2005`, `MESHULAM2005`,
`RIVEST2011`, `CHOI_HUR2021`). Exact URLs/DOIs/uses/caveats in
`data/results.json["sources"]`. Sibling lanes are read only as committed text.

---

## 0. Position: what this lane adds

The committed Round-18 CA lanes (`R18CA-`, `R18CAN-`, `R18CAB-`) proved
matched-complete-spectrum Rule-150 separations in *layout-fixed* coordinates
(`rho`, `W_R`, `X_A`, `D_1`, `q_min`). Two committed audits identified the
decisive weakness:

* `round18_ca_bridge_audit` (D1, D2) refuted the reversible-linear no-gap
  theorem and the sparse-offset `X_A` formula;
* `round18_heterodox3` §5 showed that **unit decimation** moves
  `supp(P_n^{-1})` to a ball of radius `floor((n-1)/3)`, that the `n=5` pair is
  the *same abstract tensor* under cell relabeling (`1 vs 2` is a coordinate
  artifact), that for `n=11` the ordering even flips, and concluded that
  *"a meaningful causal theorem needs a layout-invariant operational cost
  definition and a lower-bound theorem there"* (its Q4).

This lane supplies exactly that, and pushes past the Rule-150 example:

1. **A declared layout-invariant (intrinsic) cost calculus** (`R18CAA-01/05`):
   costs of a tensor class `[T]` are the minima over the declared relabeling
   group `Aff(Z_n) = {i -> m i + t : gcd(m,n)=1}` of the exact model-G /
   model-T values. The intrinsic one-layer range `R^*(p)`, intrinsic causal
   area, radius sum, communication volume, range-capped depth, streaming memory
   and a **relabeling-robust** bound `Lambda(p)` (invariant under *all*
   permutations `S_n`) are given by exact closed formulas, with matching
   causal-cone / Myhill–Nerode lower-bound theorems (`R18CAA-05`, lemmas L1–L4).
2. **A general all-`n` inverse theorem for the whole *s-window* family**
   (`R18CAA-02`), `p_s = 1 + S + ... + S^(s-1)`, odd `s >= 3`, `gcd(s,n)=1`:
   a closed-form inverse, its support is an **arithmetic-progression arc** of
   exact length `L in {t, n-t}` (`t = s^-1 mod n`) selected by the parity of
   `k = (st-1)/n`, and `R^*(p_s) = (s-1)/2`, `R^*(q_s) = (L-1)/2` **exactly**
   (both equal to the relabeling-robust bound `Lambda`). Rule 150 is `s = 3`.
3. **A complete classification of intrinsic range 0 and 1** (`R18CAA-03`):
   `R^* = 0` iff `p` is a monomial (identity/shift orbit, `tau = 0`, cost 0);
   `R^* = 1` iff `p` is an `Aff(Z_n)`-translate of `1 + S^m + S^(-m)`, i.e.
   **exactly the Rule-150 orbit**, existing iff `3` does not divide `n`. Hence
   **there is no other "cheap" family beyond Rule 150** at small side `1`, and
   its inverse radius `floor((n-1)/3)` is the sharp maximal intrinsic
   separation attainable with `R^*(p) = 1`.
4. **Matched complete labeled spectra, re-proved self-containedly and
   sharpened** (`R18CAA-04`): for *symmetric* circulant units
   `lambda_p = lambda_{p^{-1}}` pointwise on all `4^n - 2` labeled cuts;
   conversely, exhaustively at `n = 4, 5`, **every** non-symmetric unit fails
   labeled equality (the duality partner is matched only up to the leg swap
   `sigma: x_i <-> y_i`).
5. **A sharp layout-wise inverse-pair uncertainty relation** (`R18CAA-06`):
   for every non-monomial inverse pair and every decimation `m`,
   `rho_m(p) + rho_m(q) >= ceil(n/2)`; the Rule-150 pair saturates it in the
   standard layout for every `n` with `3` not dividing `n`. Its layout-invariant
   common-layout form `Sigma^*(p,q) = min_m (rho_m(p)+rho_m(q)) >= ceil(n/2)` is
   proved and certified to equal `ceil(n/2)` exactly on the Rule-150 family.
   The relation **does not** transfer to independently minimized radii
   (`R^*(P_64) + R^*(Q_64) = 22 < 32`) — recorded as an honest non-implication.
6. **Honest negatives on composition** (`R18CAA-07`): the layout-wise radius is
   subadditive (`0` violations in `82122` exact checks), but **`R^*` is not
   subadditive**: exact counterexamples with `R^*(pq) > R^*(p) + R^*(q)`
   (`n = 8`: `1 + 1 -> 3`; `n = 10`: `1 + 1 -> 4`; `n = 12`: `2 + 2 -> 5`).
   Minimizing over layouts destroys the composition law ("layout conflict").
7. **Repeated execution** (`R18CAA-08`): matched at every power
   (`T_{p^k}` vs `T_{q^k}`), but `R^*(P_n^k)` is **not** monotone: `P_11^4` is
   a decimation of `P_11`, so `R^*(P_11^4) = 1` (a `4 -> 1` collapse relative
   to linear growth).
8. **Intrinsic streaming memory** (`R18CAA-09`): `sigma^*(p) = ell^*(p) - 1`
   (certified for all units with `n <= 12`), intrinsic minimal causal
   transducer states `2^{sigma^*(p)}`, giving `4` vs `2^{2 floor((n-1)/3)}`
   for the Rule-150 pair — an **exponential** intrinsic memory separation, with
   the nonlinear caveat (ECA rules 1/127/128/254 need only 3 states).
9. **Bounded exact certificates** for a small, declared cap set
   (`R18CAA-09/10`): all-units census `n <= 12`, `R^*` classification
   `n <= 12`, uncertainty `19992` (unit, layout) checks, exhaustive `lambda`
   equality at `n = 5, 7, 8`, `210..528` sampled small-side cuts at
   `n = 10, 11, 13, 14, 16`, `160` exact Gram/characteristic-polynomial spots,
   s-window rows for `s in {3,5,7}`, `n <= 40`, `82` rows, 0 failures.

**Central honest limits.** (a) Intrinsic depth (`1` for every non-identity
tensor), spacetime volume (`n`) and depth-1 peak memory (`0`) still tie — the
separation lives in range/area, communication volume, range-capped depth and
streaming memory. (b) `R^*` is not subadditive, so there is no intrinsic
additive composition law. (c) No function of the complete boundary spectrum
`B(T)` can witness any of these separations (inherited `R18CA-06`). (d) The
nonlinear/partitioned/transducer scope is limited: the lower bounds hold for
arbitrary deterministic nonlinear layers, but exact intrinsic minima are
attained by linear single-layer rules; no intrinsic nonlinear matched pair is
constructed. (e) No quantum/SR/physics, biological/agency or
completed-theory claim; no static-to-causal bridge through `B`.

---

## 1. Declared objects (`R18CAA-01`)

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| ring | `R_n = GF(2)[S]/(S^n-1) = GF(2)[S]/(S^n+1)`, `n >= 2`; mask bit `e` is the coefficient of `S^e` |
| transfer polynomial | circulant `P` with `P[i][j] = p[(j-i) mod n]`, i.e. `(Px)_i = sum_e p_e x_{i+e}`; `(p q)_e` is composition of rules |
| tensor | `T_P = sum_{x in {0,1}^n} |x>_{x_0..x_{n-1}} tensor |P x>_{y_0..y_{n-1}}`, amplitudes `1` over `Q` |
| complete profile `B(T)` | for every nonempty proper labeled leg subset `A` of the `2n` legs, the exact eigenvalue multiset of `rho_A(T) = Tr_{A^c}|T><T|/<T,T>`, zeros and multiplicities included |
| units | `p` is a unit (bijective rule, reversible CA) iff `gcd(p, S^n+1) = 1` in `GF(2)[S]` |
| layout groups | `D_n = {i -> +-i+t}` (cycle-graph automorphisms), `Aff(Z_n) = {i -> m i + t : gcd(m,n)=1}` (declared **intrinsic** group), `S_n` (all permutations, used only for the robust bound) |
| decimation | ring automorphism `phi_m(S^e) = S^(m e)` for `m in Z_n^*`; `phi_m(pq) = phi_m(p) phi_m(q)`, so units and inverses are preserved |
| signed radius | `rho(p) = max_{e in supp p} min(e, n-e)` (layout-fixed causal dependency radius) |
| interval length | `ell(S)` = number of cells of the shortest cyclic interval containing `S`; `ell^* = min_{m in Z_n^*} ell(m*supp p)` |
| intrinsic radius | `R^*(p) = min_{m in Z_n^*} ell(m*supp p)//2 = min_m ceil((ell-1)/2)`; translation-invariant |
| robust bound | `Lambda(p) = ceil((|supp p|-1)/2) = |supp p|//2`, invariant under all of `S_n` |
| causal span | `span(p) = max(0, max signed supp) - min signed supp`, representatives in `(-n/2, n/2]`; `sigma^*(p) = min_{Aff(Z_n)} span` |
| intrinsic costs | `A^* = R^*` (area = radius sum), `Omega^* = n(2R^*+1)` for non-monomials else `0`, `D^*_{R0} = ceil(R^*/R0)`, `states^* = 2^{sigma^*}`, `Lambda <= R^*` |
| definition | for a tensor class `[T] = Aff(Z_n)`-orbit, every intrinsic coordinate is `min` over the orbit of the exact model-G/model-T value |

**Why `Aff(Z_n)` and why `S_n`.** A periodic ring has no preferred cell
name, so the layout of a realization can be relabeled. `D_n` preserves the
unit-wire metric and leaves `rho` (hence `A_min = rho`, inherited `R18CA-04/05`)
invariant. `Aff(Z_n)` additionally allows group automorphisms (unit
decimation), which relabel `Z_n` as a cyclic group; `R^*` is invariant under
the whole of `Aff(Z_n)`. `Lambda` is invariant under *arbitrary* relabelings
and is a lower bound for every one of them (Lemma L1), so a `Lambda`-gap
cannot be removed by **any** renaming of cells. We report `rho` (fixed layout),
`R^*` (`Aff`-intrinsic) and `Lambda` (`S_n`-robust) side by side; no claim
hides the dependence on the declared group.

**Degeneracies** (explicitly computed, `intrinsic_separation.degeneracies`).

* **Identity / `tau = 0`**: `p = 1` (and every monomial `S^t`, which is the
  same `Aff` orbit) has `R^* = Lambda = 0`, realized by the empty presentation:
  cost `0`. The formula `Omega = n(2R^*+1)` gives `n` there and is therefore
  **declared valid only for non-monomials** (repo audit finding D7 respected).
* **`n = 4`**: `P_4 = Q_4` is self-inverse (`P_4^2 = 1`), so the matched pair is
  one tensor; `R^* = 1` on both sides, all coordinates tie, `same_affine_orbit`
  true.
* **`n = 5`**: `R^*(P_5) = R^*(Q_5) = 1`; `Q_5 = phi_2^{-1}(P_5)`, so
  `T_{Q_5}` and `T_{P_5}` are the **same abstract tensor** under the decimation
  `i -> 2i` (`same_affine_orbit` true). The layout-fixed row `1 vs 2` is a
  coordinate artifact; the intrinsic rows tie. First nontrivial intrinsic
  separation: `n = 7`.
* **`3 | n`** (`n = 6, 9, 12`): `P_n` is a zero divisor (`1+S+S^2` divides
  `S^n+1`), no `R^* = 1` unit exists at all (`R_star_1_count = 0`).
* **even `n`**: `R^*(Q_n) = floor((n-1)/3)` still holds (e.g. `n = 8 -> 2`,
  `n = 16 -> 5`, `n = 64 -> 21`).

---

## 2. Lemmas (all proved here, self-contained)

### L1 (relabeling-robust lower bound)

For every mask `p` and every permutation `pi` of the `n` cells (applied to both
the input and output legs): `dep(pi P pi^-1) >= Lambda(p)`, where
`dep(M) = max{ d(i,j) : M_ij = 1 }` is the causal dependency radius of the graph
tensor `T_M` and `d(i,j) = min(|i-j|, n-|i-j|)`. Consequently
`Lambda(p) <= R^*(p) <= rho(phi(p))` for every `Aff(Z_n)`-relabeling `phi`.

*Proof.* `pi P pi^-1` has the same row degrees as `P`; a circulant row of `p`
has degree `w = |supp p|`. For a cell `i`, the ball of radius `r` contains
`2r+1` cells, so `w` nonzeros cannot all lie in the ball of radius `r` when
`2r+1 < w`, i.e. `r < (w-1)/2`. Hence `dep >= ceil((w-1)/2) = w//2 = Lambda(p)`.
For the second chain: `R^* = min_m ell(m supp p)//2` and `ell(S) >= |S| = w`,
giving `R^* >= Lambda`; and Lemma L2 bounds every presentation below by
`dep`, so `A_min(T_{phi(p)}) = rho(phi(p)) >= Lambda`. `square`

### L2 (dependency-cone bridge, layout-free and nonlinear)

Let `Phi: {0,1}^n -> {0,1}^n` be *any* deterministic boundary map and
`C = (n; R_0,...,R_{tau-1}; f_0,...,f_{tau-1})` any presentation by
translation-invariant Boolean layers of circular read radius `R_s`
(arbitrary nonlinear `f_s`). Then

```
Sigma(C) = sum_s R_s >= dep(Phi) ,
A(C) = max_s R_s * tau(C) >= dep(Phi) ,
if every R_s <= R0:  tau(C) >= ceil(dep(Phi)/R0) ,
Omega(C) = n * sum_s (2 R_s + 1) >= n * (2 dep(Phi) + 1)   (tau >= 1) .
```

*Proof.* Induction on layers: after `s` layers output cell `i` depends only on
inputs within circular distance `<= S_s = sum_{t<s} R_t` (`S_0 = 0`). So after
`tau` layers output `i` depends only on the ball of radius `S = Sigma(C)`
around `i`. If `S >= floor(n/2)` then `S >= dep(Phi)` since `dep <= floor(n/2)`.
Otherwise `S < floor(n/2)`; by definition of `dep(Phi)` there are cells
`i, j` with `d(i,j) = dep(Phi) > S` and `Phi_i` genuinely depending on `x_j`;
the ball of radius `S` around `i` does not contain `j`, contradiction. The
other three inequalities follow from `max_s R_s * tau >= sum_s R_s`, `Sigma <=
tau R0`, and `Omega = n(2 Sigma + tau) >= n(2 dep + 1)` for `tau >= 1`.
`square`

(Consistency: for circulant `T_P` one has `dep(P) = rho(P)`.)

### L3 (intrinsic causal span vs intrinsic interval length)

For every mask `p`: `ell^*(p) - 1 <= sigma^*(p) <= 2 R^*(p)`. Moreover if the
support of `p` is (an affine image of) a cyclic interval of odd length `L <= n`,
then `sigma^*(p) = L - 1 = 2 R^*(p)` exactly.

*Proof.* For each affine relabeling the signed support is contained in the
integer interval `[a,b]` with `b - a >= ell - 1 >= ell^* - 1`, and
`span = max(0,b) - a >= b - a`, giving the lower bound. Placing the support in
the centred ball `[-R^*, R^*]` gives `a = -R^*`, `b = R^*` and `span = 2R^*`.
If the support is a translate of an interval of odd length `L`, then
`ell^* = L`, `R^* = (L-1)/2`, and the centred placement has span `L-1`, matching
the lower bound `ell^*-1`. `square`

### L4 (streaming transducer lower bound, GF(2)-linear rules)

Let `p` be a GF(2)-linear local rule whose signed support in a fixed layout is
contained in `[a,b]`, with `a` the minimal and `b` the maximal offset (all
coefficients `1`). Every causal deterministic transducer (state set `Q`,
`q_{t+1} = delta(q_t, x_t)`, output `g(q_t,x_t)`) with declared delay
`d >= max(0,b)` realizing `p` on all bi-infinite inputs has `|Q| >= 2^{d-a}`,
and the sliding-window machine of width `L = d-a` attains `|Q| = 2^{d-a}`.

*Proof.* Fix time `0`, let `w` range over the `2^L` windows
`(x_{-L},...,x_{-1})`, extend each by zeros from time `0` on, and let `q(w)`
be the realizing state at time `0`. If `q(w) = q(w')` for `w != w'`, take the
largest window index `j` at which they differ (absolute position `pos = j-L`).
The output required at time `t = j` is `y_{t-d} = sum_{o in [a,b]} x_{t-d+o}`,
whose `o = a` term reads `x_{t-d+a} = x_pos` (differing), while every `o > a`
reads a position `> pos`, which agrees between `w, w'` (either a later window
bit, by maximality of `j`, or a `0` future bit). The two required outputs at
time `t >= 0` therefore differ, contradicting determinism from the common state
and identical future. So `w -> q(w)` is injective and `|Q| >= 2^L`. The
register machine storing the last `L` bits attains `2^L`. `square`

**Corollary (intrinsic streaming memory).** `min` over `Aff(Z_n)` relabelings
and declared delays of the exact minimal state count is `2^{sigma^*(p)}`. For
an `s`-window or its inverse (`L` odd) this is `2^{L-1}` exactly (L3).

---

## 3. Theorem R18CAA-02 (proved, all `n`): the s-window inverse theorem

**Statement.** Let `s >= 3` be odd, `n >= s`, `gcd(s,n) = 1`, and
`p_s = sum_{e=0}^{s-1} S^e in R_n`. Put `t = s^{-1} mod n in [1,n-1]` and
`k = (s t - 1)/n in {1,...,s-1}`. Then

```
(i)    p_s is a unit in R_n, and with A = sum_{j=0}^{t-1} S^{s j}:
         q_s = p_s^{-1} = A            if k is even,
         q_s = A + U (the complement of supp A in Z_n; U=sum_{e=0}^{n-1}S^e) if k is odd;
(ii)   |supp q_s| = L = t (k even) or n - t (k odd); L is odd; supp(q_s) is an
       arithmetic-progression arc {s j mod n : j in J}, J a cyclic interval;
(iii)  R^*(p_s) = (s-1)/2 = Lambda(p_s),  R^*(q_s) = (L-1)/2 = Lambda(q_s);
(iv)   p_s is a unit iff gcd(s,n) = 1;
(v)    sigma^*(p_s) = s-1, sigma^*(q_s) = L-1, so intrinsic minimal streaming
       states are 2^{s-1} and 2^{L-1}.
```

**Proof.**

*(iv)* `(S+1) p_s = S^s + 1` in `GF(2)[S]` (telescoping). In characteristic 2,
`gcd(S^s+1, S^n+1) = S^{gcd(s,n)}+1 = S^g+1`. Dividing both by `S+1`,
`gcd(p_s, S^n+1) = (S^g+1)/(S+1)` (with the convention that this is `1` when
`g = 1`). So `p_s` is invertible in `R_n` iff `g = 1`.

*(i)–(ii)* Over the Laurent ring `GF(2)[S,S^{-1}]`, before reduction,

```
p_s * A = sum_{i=0}^{s-1} sum_{j=0}^{t-1} S^{i + j s} = sum_{m=0}^{s t - 1} S^m
        = sum_{m=0}^{k n} S^m ,
```

because every `m in [0, st-1]` has the unique representation `m = j s + i` with
`0 <= i < s`, and `st = 1 + k n`. Reducing mod `S^n + 1` in characteristic 2,
the residue `0` receives `k+1` terms (`m = 0, n, ..., kn`) and every residue
`r in [1, n-1]` receives `k` terms (`m = r, r+n, ..., r+(k-1)n`). With
`U = sum_{r=0}^{n-1} S^r` and writing `(x)_2 = x mod 2`:

```
p_s * A = (k+1)_2 * 1 + (k)_2 * (U + 1) = 1 + (k)_2 * U .
```

If `k` is even, `p_s A = 1`, so `q_s = A` and `|supp q_s| = t`
(`gcd(s,n)=1` makes the exponents `s j`, `0 <= j < t`, pairwise distinct). If
`k` is odd, `p_s A = 1 + U`; since `|supp p_s| = s` is odd, `p_s(1) = 1` and
`p_s U = U`, hence `p_s (A + U) = 1 + U + U = 1` and `q_s = A + U`, the
indicator of the complement of `supp(A)` of size `n - t`. In both cases the
support is `{s j mod n : j in J}` for a contiguous index interval `J` (of length
`t`, resp. the complementary arc of length `n-t`), i.e. an AP arc. `L` is odd:
augmenting `p_s q_s = 1` at `S = 1` gives `(s mod 2)(|supp q_s| mod 2) = 1`.

*(iii)* By L1, `R^* >= Lambda`; `Lambda(p_s) = s//2 = (s-1)/2` and
`Lambda(q_s) = L//2 = (L-1)/2` (`L` odd). Upper bounds: `p_s` is supported in
the interval `[0, s-1]`, whose translate by `-(s-1)/2` lies in the ball of
radius `(s-1)/2`, so `R^*(p_s) <= (s-1)/2`. For `q_s`, the decimation
`phi_t` (`t = s^{-1}`) maps `supp(q_s) = {s j : j in J}` onto the index interval
`J` of `L` consecutive cells, whose radius is `(L-1)/2`; hence
`R^*(q_s) <= (L-1)/2`. Equality follows.

*(v)* Apply L3 to the interval supports of `p_s` (length `s`) and `phi_t(q_s)`.

**Specialisation `s = 3` (Rule 150).** `p_3 = 1+S+S^2` is the translate
`S * P_n` of `P_n = 1+S+S^{-1}`. For `n = 3m+1`: `t = 2m+1`, `k = 2` (even),
`L = t = 2m+1`; for `n = 3m+2`: `t = m+1`, `k = 1` (odd), `L = n - t = 2m+1`.
In both cases `L = 2 floor((n-1)/3) + 1`, so

```
R^*(P_n) = 1 ,   R^*(Q_n) = floor((n-1)/3) ,   Lambda(Q_n) = floor((n-1)/3) ,
sigma^*(P_n) = 2 , sigma^*(Q_n) = 2 floor((n-1)/3) .
```

The `s = 3` special case recovers HSMR2019 Theorem 4 (read as committed sibling
text; not re-fetched here) for the inverse polynomial, and adds the exact
intrinsic radius/arc/parity statements proved above.

**Generality of the extensive separation.** For any odd `s >= 3` and any `n`
with `gcd(s,n) = 1`, `R^*(p_s) = (s-1)/2` is *constant in `n`* while
`R^*(q_s) = (L-1)/2` with `L in {t, n-t}`. Taking `k = 1`, i.e.
`n = j s - 1` (`j >= 1`; `gcd(s, js-1) = 1` automatically), gives
`t = (n+1)/s` and

```
L = n - t = ((s-1) n - 1)/s ,   R^*(q_s) = ((s-1) n - (s+1)) / (2 s) ,
R^*(q_s) / R^*(p_s) = ((s-1) n - (s+1)) / (s (s-1))  ->  infinity in n .
```

Maximising the absolute slope `(L-1)/2 ~ (1 - 1/s) n / 2` wants large `s`, while
maximising the ratio wants `s = 3`; the `s = 5, k = 1` row (`R^* = 2` vs
`(2n-3)/5`) attains `R^*(q) = 23` at `n = 59` and `25` at `n = 64`, larger in
absolute terms than Rule 150 (`19`, `21`).

**Bounded certificate** (`s_window_theorem`, `C02`): `82` rows for
`s in {3,5,7}`, `4 <= n <= 40`, `gcd(s,n)=1`, `s <= n`; every row verifies
`p_s q_s = 1`, the arc/complement rule for `q_s`, `q_s(1+S^s) = 1+S`, that
`supp(q_s)` is an AP arc, `L_actual = L_predicted`, `L` odd,
`R^*(p_s) = (s-1)/2`, `R^*(q_s) = (L-1)/2`, and `R^* = Lambda` on both sides —
**0 failures**. The `rule150_intrinsic_radius_rows` verify
`R^*(Q_n) = floor((n-1)/3)` for the 16 declared `n in {5,...,64}` with `3` not
dividing `n` — **0 failures**.

---

## 4. Theorem R18CAA-03 (proved, all `n`): intrinsic range 0 and 1

**Statement.** Let `p in R_n` be a unit, `n >= 4`.

```
(i)   R^*(p) = 0  <=>  p is a monomial S^t (the identity/shift Aff-orbit:
                     tau = 0, all intrinsic costs 0);
(ii)  R^*(p) = 1 and p non-monomial  <=>  p = S^t (1 + S^m + S^{-m}) for some
      unit m and some t  <=>  p lies in the Aff(Z_n)-orbit of 1+S+S^{-1};
(iii) such p is a unit iff 3 does not divide n, and then exactly
      n |Z_n^*| / 2 masks have R^* = 1;
(iv)  R^*(p) = 1  =>  R^*(p^{-1}) = floor((n-1)/3) and Lambda(p^{-1}) =
      floor((n-1)/3)  (the pair is Rule 150).
```

**Proof.** (i) `R^* = 0` means `ell(m supp p) = 1` for some unit `m`, i.e.
`|supp p| = 1`. (ii) `R^* = 1` means some `Aff` relabeling puts the support in a
ball of radius 1, i.e. in `{-1, 0, 1}`, which has `3` cells; a unit has odd
weight (`p(1) = |supp| mod 2 = 1`, otherwise `S+1` divides `p`), and the weight
is `> 1` by (i), so weight `3` and the support is exactly `{-1, 0, 1}`; undoing
the relabeling gives `p = S^t(1 + S^m + S^{-m})` with `m` a unit. Conversely
each such `p` has `R^* = 1` since `phi_{m^{-1}}` maps it to a translate of
`1+S+S^{-1}`. (iii) `phi_{m^{-1}}` sends `p` to a translate of
`1+S+S^{-1}`, which is a unit iff `(S^n+1)` misses the roots of
`1+S+S^2` iff `3` does not divide `n`; the count is the orbit size
`n |Z_n^*| / 2` (`m` and `-m` give the same mask; the `n` translates are
distinct). (iv) Apply Theorem R18CAA-02 with `s = 3` (the decimation and
translation do not change `R^*` or `Lambda`). `square`

**Consequence (no "beyond Rule 150" at small side 1).** Any matched-spectrum
inverse pair `(T_p, T_{p^{-1}})` with `R^*(p) = 1` is the Rule-150 pair, and its
intrinsic gap is exactly `floor((n-1)/3)`. So `R^* = 1` pairs are *completely
classified*, and the maximal intrinsic separation with small side `1` is
`floor((n-1)/3)`. Larger small-sides (`R^* = 2`: the `s = 5` window and its
decimations, plus non-window 5-interval shapes) are covered by Theorem
R18CAA-02 and the bounded census only; their full classification is open (O6).

**Bounded certificate** (`classification`, `C03`): exhaustive over all `2^n`
masks for `4 <= n <= 12`: `R^* = 0` iff monomial (all `n`), the `R^* = 1` set
equals the `n|Z_n^*|/2` Rule-150 orbit masks exactly, `R^* >= Lambda` always —
**0 failures**.

---

## 5. Theorem R18CAA-04 (proved, all `n`): matched complete labeled spectra

**Setting.** `p` a unit in `R_n`, `C_p = {(x, Px)} <= GF(2)^{2n}` the graph code
on legs `x_0..x_{n-1}, y_0..y_{n-1}` (generator `[I | P]`),
`lambda_p(A) = r_p(A) + r_p(A^c) - n`.

**Lemma (duality preserves `lambda`, self-contained).** For every binary linear
code `C <= GF(2)^E` and every `A subset E`: `lambda_{C^perp}(A) = lambda_C(A)`.
*Proof.* `(proj_A C^perp)^perp = {v in GF(2)^A : (v,0) in C} = K_{A^c}(C)`, so
`r^*(A) = |A| - k + r(A^c)` with `k = dim C`; adding the formula for `A^c` and
subtracting `r^*(E) = |E| - k` gives
`|E| - 2k + r(A) + r(A^c) - (|E| - k) = r(A) + r(A^c) - k = lambda_C(A)`.
`square`

**Lemma (code duality).** `C_p^perp = C_{(p^T)^{-1}}`; the dual of `[I | P]` is
`[P^T | I]`, which is the leg-swapped picture of `C_{P^T}`. Hence
`lambda_p(A) = lambda_{(p^T)^{-1}}(A)` pointwise on all labeled cuts.

**Theorem.** Let `p` be a **symmetric** circulant unit (`p_e = p_{-e}`, i.e.
`p^T = p`). Then

```
lambda_p(A) = lambda_{p^{-1}}(A) for all A subset {x_i, y_i},
B(T_p) = B(T_{p^{-1}}) on all 4^n - 2 nonempty proper labeled cuts,
T_p != T_{p^{-1}} iff p != p^{-1}   (for Rule 150 iff n >= 5).
```

*Proof.* `p^T = p` gives `C_p^perp = C_{p^{-1}}`, so the two lemmas give
`lambda_p = lambda_{p^{-1}}` pointwise. Flat-spectrum lemma (re-proved in the
committed `R18CA-03` and re-certified here): for every nonempty proper `A`,
`Spec rho_A(T_p) = (2^{-lambda(A)} with multiplicity 2^{lambda(A)}; 0 with
multiplicity 2^{|A|} - 2^{lambda(A)})`, so `B(T)` is determined by `lambda` and
vice versa. Distinctness: `T_p` determines the map `x -> Px`, hence `p`.
`square`

**Sharpness for non-symmetric units (bounded, exhaustive).** At `n = 4` all `4`
non-symmetric units and at `n = 5` all `12` non-symmetric units **fail**
pointwise labeled equality `lambda_p = lambda_{p^{-1}}`; the duality partner of
a non-symmetric `p` is matched to `T_p` only after the leg swap
`sigma: x_i <-> y_i` (since `C_{p^{-1}} = sigma(C_p)`). Symmetry is therefore
the correct hypothesis for *labeled* equality, and all matched pairs used in
this lane are symmetric representatives (`P_n = 1+S+S^{-1}`; for the s-window
family the centred representative `sum_{e=-(s-1)/2}^{(s-1)/2} S^e`, which is a
translate of `p_s` and whose inverse is a translate of `q_s`; `R^*` and
`Lambda` are translation invariant).

**Bounded certificates** (`spectra`, `C04`).
* exhaustive `lambda` equality on all cuts: `n = 5` (`1022`), `n = 7`
  (`16382`), `n = 8` (`65534`) — **0 mismatches**; tensors distinct;
* sampled small-side cuts (`|A| <= 2`): `n = 10` (`210`), `11` (`253`),
  `13` (`351`), `14` (`406`), `16` (`528`) — **0 mismatches**;
* `160` exact Gram spots (`n = 5`: `55`, `n = 7`: `105` cuts with `|A| <= 2`):
  exact integer Gram `G = M M^T`, `rank_Q G = 2^lambda`,
  `G^2 = 2^{n-lambda} G`, characteristic polynomial
  `(x - 2^{n-lambda})^{2^lambda} x^{2^{|A|} - 2^lambda}`, and identical
  characteristic polynomials for `p` and `p^{-1}` — **0 failures**;
* non-symmetric sharpness: `n = 4` (`4/4` fail), `n = 5` (`12/12` fail),
  symmetric units `0` failures.

---

## 6. Theorem R18CAA-05 (proved, all `n`): intrinsic coordinates and the extensive separation

**Part A (exact intrinsic costs).** For a non-monomial circulant unit `p`:
`A^* = R^*(p)`, intrinsic radius sum `= R^*(p)`, intrinsic one-layer range
`= R^*(p)`, `Omega^* = n(2 R^*(p) + 1)`, `D^*_{R0} = ceil(R^*(p)/R0)`,
`states^* = 2^{sigma^*(p)}`, and `Lambda(p) <= R^*(p)` with `dep(pi P pi^-1)
>= Lambda(p)` for every permutation `pi`. For monomials all of these are `0`.

*Proof.* Lower bounds: L2 for any presentation in any layout gives
`Sigma(C) >= dep >= Lambda` and `A(C) >= dep(Phi) >= R^*` (using the optimal
layout), `Omega >= n(2 dep + 1)`; the range-capped bound `Sigma <= tau R0` gives
`tau >= ceil(dep/R0) >= ceil(R^*/R0)`; L4 gives `states >= 2^{span}` per layout,
hence `>= 2^{sigma^*}`. Upper bounds: in the layout attaining `R^*`, the single
translation-invariant GF(2)-linear layer of radius `R^*` computes the map
exactly (`tau = 1`, radius `R^*`), so `A = R^*`, `Sigma = R^*`,
`Omega = n(2R^*+1)`, `D_{R0} = 1 <= ceil(R^*/R0)`; the register machine of L4
attains `2^{sigma^*}`. `square`

**Part B (extensive intrinsic separation, Rule 150).** For every `n >= 7` with
`3` not dividing `n`, the matched-spectrum pair `(T_{P_n}, T_{Q_n})`
(Theorem R18CAA-04) has, in every intrinsic coordinate:

| coordinate | `T_{P_n}` | `T_{Q_n}` |
|---|---|---|
| intrinsic range / area / radius sum `R^*` | `1` | `floor((n-1)/3)` |
| intrinsic communication volume `Omega^*` | `3n` | `n(2 floor((n-1)/3)+1)` |
| intrinsic range-capped depth `D^*_{R0}` | `1` | `ceil(floor((n-1)/3)/R0)` |
| intrinsic streaming memory `states^*` | `4` | `2^{2 floor((n-1)/3)}` |
| relabeling-robust bound `Lambda` | `1` | `floor((n-1)/3)` |
| *ties*: depth, spacetime volume, depth-1 peak memory | `1`, `n`, `0` | `1`, `n`, `0` |

Ratios (exact integers, no floats): `floor((n-1)/3)` for range/area/`Lambda`,
`(2 floor((n-1)/3)+1)/3` for `Omega^*`, `4^{floor((n-1)/3)-1}` for memory; all
diverge as `n -> infinity`. Because `R^* = Lambda` on both sides, **no
relabeling of the cells — affine or arbitrary — can remove the separation**,
while `B(T_{P_n}) = B(T_{Q_n})` and therefore no function of the complete
labeled spectrum can see it (inherited `R18CA-06`).

**Exact values** (`intrinsic_separation.rows`; also records the layout-fixed
`rho` row for comparison, and the layout-invariant joint range):

| `n` | `R^*` P / Q | `Lambda` Q | `Omega^*` P / Q | `D^*_{1}` Q | `sigma^*` Q | `states^*` Q | `rho` P / Q (fixed layout) |
|---|---|---|---|---|---|---|---|
| 5 | 1 / 1 | 1 | 15 / 15 | 1 | 2 | 4 | 1 / 2 |
| 7 | 1 / 2 | 2 | 21 / 35 | 2 | 4 | 16 | 1 / 3 |
| 8 | 1 / 2 | 2 | 24 / 40 | 2 | 4 | 16 | 1 / 3 |
| 10 | 1 / 3 | 3 | 30 / 70 | 3 | 6 | 64 | 1 / 4 |
| 11 | 1 / 3 | 3 | 33 / 77 | 3 | 6 | 64 | 1 / 5 |
| 13 | 1 / 4 | 4 | 39 / 117 | 4 | 8 | 256 | 1 / 6 |
| 14 | 1 / 4 | 4 | 42 / 126 | 4 | 8 | 256 | 1 / 6 |
| 16 | 1 / 5 | 5 | 48 / 176 | 5 | 10 | 1024 | 1 / 7 |
| 19 | 1 / 6 | 6 | 57 / 247 | 6 | 12 | 4096 | 1 / 9 |
| 23 | 1 / 7 | 7 | 69 / 345 | 7 | 14 | 16384 | 1 / 11 |
| 25 | 1 / 8 | 8 | 75 / 425 | 8 | 16 | 65536 | 1 / 12 |
| 32 | 1 / 10 | 10 | 96 / 672 | 10 | 20 | 1048576 | 1 / 15 |
| 47 | 1 / 15 | 15 | 141 / 1457 | 15 | 30 | `2^30` | 1 / 23 |
| 53 | 1 / 17 | 17 | 159 / 1855 | 17 | 34 | `2^34` | 1 / 26 |
| 59 | 1 / 19 | 19 | 177 / 2301 | 19 | 38 | `2^38` | 1 / 29 |
| 64 | 1 / 21 | 21 | 192 / 2752 | 21 | 42 | `2^42` | 1 / 31 |

`R^*(P_n) = Lambda(P_n) = 1`, so the forward process is *already* optimal in
the robust sense; the inverse process `Q_n` misses `Lambda` by zero (Theorem
R18CAA-02 (iii)) and misses the layout-fixed `rho` by a factor growing like
`3/2`, showing that the intrinsic statement is strictly stronger than the
fixed-layout one. The layout witness table (`intrinsic_layout_witness`) exhibits
the explicit decimation `m = k` (`n = 3k+1`) or `m = k+1` (`n = 3k+2`) with
`t = 0` attaining `rho = R^*` for every listed `n` (`n = 5, 7, 8, 10, 11, 13,
14, 16`).

**General `s`-window family.** For every odd `s >= 3` the pairs
`(T_{p_s}, T_{q_s})` (centred representatives) are matched-spectrum pairs with
`R^*(p_s) = (s-1)/2` and `R^*(q_s) = (L-1)/2`, `states^*` `2^{s-1}` vs
`2^{L-1}`, and `Omega^*` `n(s)` vs `n(L)`; e.g. `s = 5, n = 59`
(`k = 1`): `R^* = 2` vs `23`, `states^* = 16` vs `2^{46}`, `Omega^* = 295` vs
`2773`.

**Honest ties (preserved).** Intrinsic depth is `1` for every non-identity
tensor (unbounded range), intrinsic spacetime volume is `n` (depth `1` at the
optimal radius for both), and depth-1 peak interlayer memory is `0` for both.
The separation lives in range/area, communication volume, range-capped depth
and streaming memory — the same honest tie set as the committed `R18CA-05`, now
in intrinsic coordinates.

---

## 7. Theorem R18CAA-06 (proved, all `n`): layout-wise inverse-pair uncertainty

**Statement.** Let `p, q in R_n` be inverse units (`pq = 1`) and suppose `p` is
not a monomial. Then for **every** decimation `m in Z_n^*`

```
rho(phi_m(p)) + rho(phi_m(q)) >= ceil(n/2) .
```

Consequently the layout-invariant common-layout joint range
`Sigma^*(p,q) := min_{m in Z_n^*} (rho(phi_m(p)) + rho(phi_m(q))) >= ceil(n/2)`.
The Rule-150 pair saturates both: in the standard layout
`rho(P_n) + rho(Q_n) = 1 + floor((n-1)/2) = ceil(n/2)` for every `n >= 4` with
`3` not dividing `n`, so `Sigma^*(P_n, Q_n) = ceil(n/2)` exactly.

**Proof.** Lift to Laurent polynomials `P, Q in GF(2)[S,S^{-1}]` with signed
supports in `[-R, R]`, `[-R', R']`, `R = rho(phi_m(p))`, `R' = rho(phi_m(q))`.
Their product lies in `R_n`-class `1`, so `P Q + 1 = h (S^n + 1)` for a unique
Laurent `h`. If `h = 0` then `PQ = 1` in the Laurent ring, whose units are
exactly the monomials `S^k`; then `p` and `q` are monomials, contradicting the
hypothesis. So `h != 0`; let `alpha = min supp h`, `beta = max supp h`. In
`h(S^n+1) = S^n h + h` the term `alpha` occurs only in `h` and `beta + n` only
in `S^n h` (both extremes cannot be cancelled), so the width of `supp(PQ+1)` is
at least `(beta+n) - alpha >= n`. On the other hand
`supp(PQ+1) <= [-(R+R'), R+R']`, whose width is `2(R+R')`. Hence
`2(R+R') >= n`, i.e. `R + R' >= n/2`; integrality gives `>= ceil(n/2)`.
Sharpness for Rule 150 is a direct computation (`R18CAA-02` gives
`rho(Q_n) = floor((n-1)/2)` in the standard layout; `1 + floor((n-1)/2) =
ceil(n/2)`). `square`

**Non-implication (honest).** The relation does **not** descend to
independently minimized radii: `R^*(P_64) + R^*(Q_64) = 1 + 21 = 22 < 32 =
ceil(64/2)`, because the minimising layouts differ (`m = 1` vs `m = 21`). The
correct layout-invariant survivor is the common-layout quantity `Sigma^*`,
which is *not* a pair-cost separation (it is a lower bound), and its
certificate here is the sharpness statement `Sigma^*(P_n,Q_n) = ceil(n/2)` on
all 16 separation rows (`C06`).

**Bounded certifications** (`C06`): `19992` exact (unit, layout) checks over
all non-monomial units for `2 <= n <= 12`, `0` violations; `Lambda <= R^*` for
all units (`0` violations); `sigma^* = ell^* - 1` for all units (`0`
violations); `joint_range_star_equals_ceil_n_over_2` true on every separation
row.

---

## 8. Theorem R18CAA-07 (proved): composition law — layout-wise yes, intrinsic no

**Statement.**

```
(i)   for every decimation m and all p, q in R_n: rho(phi_m(pq)) <=
      rho(phi_m(p)) + rho(phi_m(q))   (layout-wise subadditivity);
(ii)  the intrinsic radius is NOT subadditive: there are units p, q with
      R^*(pq) > R^*(p) + R^*(q);
(iii) what survives intrinsically is R^*(pq) <= min_{m in Z_n^*} (rho(phi_m(p))
      + rho(phi_m(q)))   (a common-layout bound).
```

*Proof.* (i) `phi_m(pq) = phi_m(p) phi_m(q)`; before reduction the product of
polynomials supported in `[-R, R]` and `[-R', R']` is supported in
`[-(R+R'), R+R']`, and reduction mod `n` cannot increase the signed distance
`min(e, n-e)`. (iii) follows from (i) and `R^*(x) <= rho(phi_m(x))`.
(ii) exact witnesses (re-verified in the lane):

| `n` | `p` | `q` | `R^*(p)` | `R^*(q)` | `R^*(pq)` |
|---|---|---|---|---|---|
| 8 | `0b111` (`1+S+S^2`) | `0b100101` | 1 | 1 | **3** |
| 10 | `0b111` | `0b1001001` | 1 | 1 | **4** |
| 11 | `0b111` | `0b10101` | 1 | 1 | **3** |
| 12 | `0b1011` | `0b10001001` | 2 | 2 | **5** |

**Interpretation.** Minimising the layout separately for each factor makes the
composition cost exceed the sum of the intrinsic factor costs: the optimal
layouts of `p` and `q` **conflict**. The layout-fixed radius is subadditive;
the layout-minimised radius is not. Any "intrinsic composition law" must
therefore be stated for a *common* layout, and the intrinsic per-tensor
coordinate is only subadditive through (iii). This is a genuine obstruction to
`R^*`-based composition theorems and is recorded as `O4`.

**Bounded certificates** (`C07`): full pair enumeration for `4 <= n <= 9`
(`n = 9`: `35721` pairs) `128` intrinsic violations in total (all at `n = 8`:
`128`), `0` violations of `(i)` over `82122` layout-wise checks for `4 <= n <= 8`,
and the four explicit witnesses above verified exactly.

---

## 9. Theorem R18CAA-08 (proved): repeated execution / powers

**Statement.**

```
(i)    for symmetric units p, T_{p^k} and T_{q^k} are matched on all labeled
       cuts for every k >= 1 (R18CAA-04 applied to p^k, which is symmetric,
       with inverse q^k);
(ii)   rho(p^k) <= k rho(p) in any fixed layout, and R^*(p^k) >= 1 for every
       non-monomial unit p^k;
(iii)  R^*(p^k) is NOT monotone in k and can collapse: P_11^4 = phi_3(P_11)
       is a decimation of P_11, so R^*(P_11^4) = 1 = R^*(P_11) whereas linear
       growth would give 4; R^*(P_n^k) = 0 iff p^k = 1.
```

*Proof.* (i) `p^k` is symmetric when `p` is (`rev` is a ring automorphism), and
`(p^k)^{-1} = q^k`. (ii) `R^* >= Lambda >= 1` for non-monomials by L1.
(iii) `P_11^4 = (1+S+S^{-1})^4 = 1 + S^4 + S^{-4}` in characteristic 2
(Frobenius), and `4 * 3 = 12 = 1 mod 11`, so `phi_3(P_11^4) = P_11`; the
statement follows. `square`

**Exact bounded table** (`powers.rows`, `k <= 6`, `R^*` of `P_n^k` / `Q_n^k`):

| `n` | `k = 1..6` for `P_n^k` | `k = 1..6` for `Q_n^k` |
|---|---|---|
| 5 | 1, 1, 0, 1, 1, 0 | 1, 1, 0, 1, 1, 0 |
| 7 | 1, 1, 2, 1, 2, 2 | 2, 2, 1, 2, 1, 1 |
| 8 | 1, 2, 2, 0, 1, 2 | 2, 2, 1, 0, 2, 2 |
| 10 | 1, 2, 3, 2, 3, 0 | 3, 2, 3, 2, 1, 0 |
| 11 | 1, 1, 3, 1, 4, 3 | 3, 3, 4, 3, 2, 4 |
| 13 | 1, 1, 3, 1, 4, 3 | 4, 4, 5, 4, 1, 5 |
| 14 | 1, 2, 3, 2, 5, 4 | 4, 4, 5, 4, 4, 2 |
| 16 | 1, 2, 3, 4, 5, 4 | 5, 4, 5, 4, 3, 2 |

Read-out: the pair is matched at every power (so `B` folds as `B(T_{p^k}) =
B(T_{q^k})`), `R^*(P_n^k)` stays small while `R^*(Q_n^k)` is already
`Omega(n)` at `k = 1`; but the intrinsic repeated-execution cost is **not**
linear (`n = 11`: `1, 1, 3, 1, 4, 3`) and can drop to `1` when a power is a
decimation of the base rule. A closed form for `R^*(P_n^k)` is open (O6).

---

## 10. Theorem R18CAA-09 (proved): intrinsic streaming memory

**Statement.** For a circulant unit `p` let `sigma^*(p)` be the minimum over
`Aff(Z_n)` relabelings of the causal span of L4. Then the intrinsic minimal
number of states of a causal deterministic streaming transducer realizing the
(lifted) local rule is exactly `2^{sigma^*(p)}`; if `supp(p)` is an affine
image of an interval of odd length `L` then `sigma^* = L - 1` and the count is
`2^{L-1}`. For the Rule-150 family: `4` states for `P_n`, `2^{2 floor((n-1)/3)}`
states for `Q_n`.

*Proof.* L4 gives `|Q| >= 2^{d-a}` in each layout, minimized at
`d = max(0,b)` and `L = d-a = span`, so the minimum over layouts is
`2^{sigma^*}`; L3 evaluates `sigma^*`. `square`

**Bounded certificates** (`transducer`, `C09`):
* exact window-equivalence classes (Myhill–Nerode, finite depth, all `2^L`
  continuations, class-transition well-definedness) for `P_n`, `Q_n` at
  `n = 5, 7, 8`: classes equal `2^{span}` exactly (`4` for `P_n`; `16`, `64`,
  `64` for `Q_5, Q_7, Q_8`); `n = 10` standard-layout span `8` exceeds the
  declared class cap `L <= 6` and is **not** computed (marked open, cap);
* sliding-window machine realizing `P_n`, `Q_n` on all `2^n` ring words for
  `n = 5, 7, 8`: `0` output mismatches;
* the intrinsic optimal layout gives `sigma^* = 2, 4, 4, 6` for
  `Q_n, n = 5, 7, 8, 10` (states `4, 16, 16, 64`), i.e. the layout optimisation
  reduces the streaming state count exponentially in `n`;
* **nonlinear caveat (re-verified)**: exact window classes for radius-one ECA
  rules at declared delay `d = 1`: rules `1` (NOR), `127`, `128`, `254` have
  `3` classes (`{1,1,2}` sizes), while the nonlocal-linear-span rules `45` and
  `150` have `4`. So the `2^{span}` formula is a **linear-rule** theorem;
  nonlinear rules can need fewer states (consistent with the committed
  `R18CAN-05` counterexample).

---

## 11. Obstruction and gap register (O1–O6 + scope)

Machine-readable in `data/results.json["obstructions"]`.

* **O1 (no-go).** No function of the complete labeled boundary spectrum `B(T)`
  separates the matched pairs (inherited `R18CA-06`, restated for the s-window
  family). `R^*`, `rho`, `Lambda` are support/geometry invariants, not spectral
  obstructions.
* **O2 (proved relabeling no-go).** `Lambda(p) <= dep(pi P pi^{-1})` for every
  `pi in S_n`; no renaming of cells can beat `Lambda` (Lemma L1).
* **O3 (proved uniqueness no-go).** `R^* = 0` forces a monomial (identity
  orbit); `R^* = 1` forces the Rule-150 `Aff(Z_n)` orbit (exists iff
  `3` does not divide `n`). No other "cheap" inverse family exists at small
  side `1`, so `floor((n-1)/3)` is the sharp maximal separation there.
* **O4 (honest negative).** `R^*` is not subadditive under composition; only
  the layout-wise `rho_m` is. Minimising layouts separately creates layout
  conflict (exact witnesses in §8).
* **O5 (honest ties).** Intrinsic depth (`1`), spacetime volume (`n`) and
  depth-1 peak memory (`0`) tie; separation uses range/area, communication
  volume, range-capped depth and streaming memory.
* **O6 (open).** Classification of `R^*(p^{-1})` for arbitrary units, the
  general-`n` maximal intrinsic ratio, whether both `R^*(p), R^*(p^{-1})` can
  be `o(n)`, a closed form for `R^*(P_n^k)`, and the standard-layout window
  class count at `n >= 10` are all open. Bounded caps are never promoted to
  unbounded theorems.
* **Scope.** No quantum/SR/physics, biological/agency or completed-theory
  claim. No static-to-causal bridge through `B`; the bridges are explicit
  rule-level inequalities (L1, L2, L4). The lower bounds hold for arbitrary
  nonlinear deterministic layers, but exact intrinsic minima are attained by
  linear single-layer rules; no intrinsic nonlinear matched pair is built here
  (the committed `R18CAN-12` bounded `n = 4` power pair is the only known
  nonlinear witness and is cited as text, not imported).

Open questions are listed in `obstructions["open_questions"]`.

---

## 12. Primary sources and provenance

Exact records in `data/results.json["sources"]`; startup search response id
`my0y8c7jf83miw`, fetch response id `my0y8h1zl3phgp`.

* **TAO2005** — T. C. Tao, "An uncertainty principle for cyclic groups of prime
  order", *Math. Res. Lett.* 12 (2005) 121–127, `arXiv:math/0308286`: complex
  support-size uncertainty `|supp f| |supp f-hat| >= |G|` and its sharpening for
  prime cyclic groups. **Used as background only**: our relation R18CAA-06 is a
  different statement (width of a unit and its inverse in `GF(2)[Z_n]`), proved
  self-containedly with a Laurent-polynomial degree argument. Caveat: complex
  fields, prime order; no theorem number relied on.
* **MESHULAM2005** — R. Meshulam, "An uncertainty inequality for finite abelian
  groups", `arXiv:math/0312407` (abstract-level fetch). Background only.
* **RIVEST2011** — R. L. Rivest, "On the invertibility of the XOR of rotations
  of a binary word" (author preprint): for `n` a power of two, an XOR of
  rotations is invertible iff the number of rotations is odd — the unit
  criterion in `R_n` at `n = 2^m`. Background; our unit criteria are proved
  from `gcd(p, S^n+1) = 1` and `gcd(s,n) = 1`.
* **CHOI_HUR2021** — J.-O. Choi, Y. Hur, "Invertibility of circulant matrices of
  arbitrary size", `arXiv:2106.13584` (abstract-level fetch). Background on
  GF(2) circulant invertibility.
* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, *Appl. Math. Comput.*
  357 (2019) 23–34, DOI `10.1016/j.amc.2019.03.060`: Theorem 4 gives the
  Rule-150 inverse `D_k(x^3)` for `(n,3) = 1`, which is the `s = 3`
  specialisation of R18CAA-02. **Not re-fetched here**; read as committed text
  from the `round18_ca_spacetime` / `round18_ca_bridge_audit` notes.
* **KARI2024** — J. Kari, "Cellular Automata" lecture notes (Univ. Turku):
  background on reversible/partitioned CA terminology; read as committed text.

**Novelty statement.** The consulted sources and committed sibling lanes
contain the Rule-150 inverse closed form (HSMR2019 Thm 4), the finite
Rule-150/`N = 2^m` separations in fixed-layout coordinates (`R18CA-*`,
`R18CAB-*`), the unit-decimation observation and its critique
(`round18_heterodox3` §5), and complex-field uncertainty principles (Tao,
Meshulam). We found no source reporting the intrinsic (`Aff(Z_n)`-invariant)
cost calculus with the `S_n`-robust bound, the general s-window inverse theorem
with the `k`-parity arc rule and exact `R^* = (L-1)/2`, the range-0/1
classification, the layout-wise width uncertainty relation `rho_m(p) +
rho_m(q) >= ceil(n/2)`, the intrinsic non-subadditivity counterexamples, or the
`P_11^4` collapse. We make no priority claim beyond "not found in the consulted
sources".

**Internal lineage (committed text, never imported).**
`experiments/round18_ca_spacetime/notes.md` (`R18CA-02/03/04/05/06/09`: Rule-150
fixed-layout separation, dependency-cone bridge, spectral-blindness no-go);
`experiments/round18_ca_nonlinear/notes.md` (`R18CAN-04` streaming states
`2^{d-a}`, `R18CAN-05` 3-state nonlinear counterexample, `R18CAN-02` nonlinear
bridge); `experiments/round18_ca_bridge/notes.md` (Model K cost vector,
`W_R_min`, additive bridge); `experiments/round18_ca_bridge_audit/notes.md`
(D1/D2/D7 corrections respected: monomial `Omega` handled separately, sparse
offsets not claimed, reversible-linear class not restricted to shifts);
`experiments/round18_heterodox3/notes.md` §5 (unit decimation, `n = 5`
degeneracy, Q4 "layout-invariant operational cost"). No prior claim is
corrected or refuted; the intrinsic normalisation *explains* the `n = 5`
artifact and *sharpens* `R18CA-05` from `1 vs floor((n-1)/2)` to the
relabeling-robust `1 vs floor((n-1)/3)`.

---

## 13. Reproduction, caps, residual risks

```
python3 -m experiments.round18_ca_analytic.run_all          # ~3 s, 10/10 checks
python3 -m pytest -q tests/test_round18_ca_analytic.py      # exact assertions
```

`manifest.json` records `lane`, `owner`, `round`, `prefix`, `base_commit`,
`command`, `test_command`, `results_file`, `results_sha256`, `results_bytes`,
`source_sha256` over every owned file plus the test, `claim_count`,
`claim_ids`, `check_count`, `failed_checks`, `caps`, `theorem_index`.
Re-running reproduces `data/results.json` byte for byte (deterministic integer
arithmetic only; `results.json` contains no floats, checked recursively).
Declared caps: s-window rows `s in {3,5,7}`, `n <= 40` (`s <= n`,
`gcd(s,n)=1`); Rule-150 radius/table `16` values of `n <= 64`; classification
and all-units census `n <= 12`; uncertainty `n <= 12`; full-pair subadditivity
`n <= 9`; layout-wise subadditivity `n <= 8`; exhaustive `lambda` `n = 5,7,8`;
sampled small-side cuts `n <= 16`; Gram spots `n = 5,7`; non-symmetric check
`n = 4,5`; window classes `span <= 6` (so `Q_10` standard-layout span `8` is
left open); powers `k <= 6`; word checks `n = 5,7,8`.

**Residual risks.**

1. Bounded exact scans certify only the declared caps; all all-`n` statements
   (R18CAA-02/03/04/05/06, L1–L4) are proved analytically and kept separate.
2. The intrinsic coordinates are defined as minima over the declared group
   `Aff(Z_n)`; under the weaker `D_n` the fixed-layout `rho` values apply
   (reported in the table). Only `Lambda` is `S_n`-robust.
3. `R^*` is not subadditive; composition statements need a common layout
   (`O4`). No intrinsic additive composition law is claimed.
4. Ties: intrinsic depth, spacetime volume and depth-1 peak memory do not
   separate (`O5`).
5. `sigma^* = ell^* - 1` is proved in general only up to the inequalities of L3
   and certified exhaustively for `n <= 12`; the general equality is open.
6. Exact intrinsic minima are attained by linear single-layer rules; nonlinear
   layers only inherit the lower bounds (`O8`).
7. No geometric-price separator, no quantum/SR/physics claim, no
   static-to-causal bridge through `B`.
8. `HSMR2019`, `KARI2024` were read as committed sibling text, not re-fetched
   in this lane; `TAO2005`/`MESHULAM2005`/`RIVEST2011`/`CHOI_HUR2021` were
   fetched only at abstract/preprint level and no proof depends on them.

---

## Post-audit s-window correction (coordinator, from round18_ca_intrinsic2)

Two corrections: (i) for odd `k`, the inverse is `q_s=A+U` (complement of `supp A`), not `1+A`; (ii) HSMR2019 Theorem 1 already gives the general `(2R+1)`-cyclic inverse dipolynomial, so the inverse formula is not novel; this lane's contribution is the layout-invariant intrinsic cost/Myhill-Nerode analysis and exact arc/radius formulas.  The refined two-coordinate calculus in `round18_ca_intrinsic2` distinguishes untwisted tensor-orbit `R_circ` from boundary-shift twisted `R_tw=R^*`; they agree on all s-window/dilation/Rule-150 matched pairs, so no separation conclusion changes.
