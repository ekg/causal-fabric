# Round-18 Wave-10 lane `round18_ca_2d` — exact cellular-spacetime costs on 2D tori

Owner `round18-ca-2d` · round 18 · claim prefix **`R18CA2D-`** · base commit
`4718877` · owned paths `experiments/round18_ca_2d/**` and
`tests/test_round18_ca_2d.py`.

```
python3 -m experiments.round18_ca_2d.run_all          # ~11 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round18_ca_2d.py
```

All central arithmetic is exact: Python integers, GF(2) bit-mask polynomials
and GF(2) linear algebra, exact integer Gram matrices, exact integer
characteristic polynomials (Faddeev–LeVerrier over `Z`), exact enumeration of
`Aut(Z_m x Z_n)`. **No floating point, no randomness, no wall clock, no
third-party import, no sibling-lane import** (static AST scan, check `C11`).
Bounded scans certify only the declared caps
(`data/results.json["conventions"]["caps"]`); every all-`m`/all-`n` statement is
proved analytically below. Status labels: **proved**, **certified (bounded
exact)**, **conjectural**, **refuted**, **open**.

Startup `web_search` response ids: `my102yfohztp1j`, `my102x2ffv99el`,
`my103av1nv3mwu`, `my103h3e1iozb8`, `my103xymu73ji0`, `my1044uux4d514`,
`my104j5xb8pwux`. Primary-source `fetch_content` response ids:
`my103nvghgbbc0` (Kari 2024 notes), `my103mzvjzipur` (arXiv:2611.33216v1),
`my1048vcexp8dx` (Béaur–Kari MFCS 2020), `my104odg6yxhi5` (HSMR2019 PDF).

---

## 0. Position: what this lane adds beyond the 1D lanes

The committed Round-18 CA lanes treat a **1D periodic ring** `Z_n`: `R18CA-`
(Rule-150 matched-spectrum pair, cone bridge, exact costs), `R18CAN-`
(nonlinear / partitioned / transducer), `R18CAB-` (bridge and composition),
`R18CAG-` (general cyclic polynomial inverse pairs), `R18CAA-`/`R18CI2-`
(layout-invariant / intrinsic coordinates), `R18CP2-` (generalised s-window
process family). Their explicit scope statements leave 2D open (for example
`R18CI2-14`: "no higher-dimensional/product-ring claim").

This lane moves the programme to **2D tori** `Z_m x Z_n` and establishes:

1. **2D dependency-cone bridge and exact intrinsic costs (`R18CA2D-02`)** for
   *arbitrary deterministic* rectangular-box layers (linear or nonlinear):
   coordinatewise cones `Sigma_u >= rho_rows`, `Sigma_v >= rho_cols`, exact
   minima for the one-layer rectangle, the radius sum and the
   **dependency-cone volume** `V_cone = (2 Sigma_u+1)(2 Sigma_v+1)`, and a
   *sharp* communication-volume minimum that reveals a genuinely new 2D
   phenomenon: **one rectangle layer is not communication-volume optimal**.
   For a product rule `q(S) r(T)` with both radii `>= 1`,
   `Omega_min = N(2 rho_rows + 2 rho_cols + 2)`, attained by two
   *axis-aligned* layers and strictly cheaper than
   `N(2 rho_rows+1)(2 rho_cols+1)`.
2. **2D transfer algebra (`R18CA2D-03`)**: `R_{m,n} = R_m (x) R_n`; the
   product unit criterion; coarsening homomorphisms (row/column projection);
   dilation lifts; `Aut(Z_m x Z_n)` equivariance; the CRT cyclic reduction for
   `gcd(m,n) = 1`; and the local-ring criterion for 2-power sides.
3. **Matched complete labeled boundary spectra in 2D (`R18CA2D-04`)** for
   every invertible symmetric `N x N` GF(2) matrix, hence for the 2D product
   pair, with self-contained duality + flat-Gram proofs and exhaustive
   `2^{16}-2 = 65534`-cut certificates at `N = 8`.
4. **2D row/column uncertainty (`R18CA2D-05`)** in the fixed layout, sharp on
   the product family, with a certified non-implication for `Aut`-minimised
   radii.
5. **Extensive 2D separation with layout-invariant coordinates
   (`R18CA2D-06`)**: exact `Aut`-minimised volumes (`Vol_aut = |supp p|`
   attained), the relabeling-robust volume bound `(2r_1+1)(2r_2+1) >= |supp p|`
   (valid for *all* relabelings), and honest ties plus an honest negative: the
   communication-volume separation is only **linear** in the torus side and,
   after `Aut` minimisation, numerically *identical* to the 1D-reducible lifted
   pair.
6. **A 2D dimension dichotomy (`R18CA2D-07`)**: 1D-reducible rules
   (coordinate-independent after a torus automorphism, including the diagonal
   dilation lifts) reduce exactly to 1D cost vectors; the product rule is
   provably not reducible (generating-set argument) and its
   dependency-cone-volume separation grows quadratically in the torus side.
7. **Repeated execution in 2D (`R18CA2D-08`)**: exact product power law,
   matched spectra at every power, and an all-`n` Frobenius no-go for
   *intrinsic* linear amplification (all `Aut`-invariant coordinates are
   constant along `k = 2^a` for odd sides).

**Honest central limits.** Without a scale cap depth (`1`), spacetime volume
(`N`) and depth-1 peak interlayer memory (`0`) tie; the communication-volume
coordinate is only linear in the torus side and gives no quadratic gain over
the lifted 1D family; exact `Omega_min` is a min-cost factorisation problem
with a closed form only for product masks; no nonlinear 2D matched pair, no 2D
partitioned result and no exact 2D radius-one depth theorem is delivered; no
quantum/SR/physics, matrix-multiplication or geometric-price claim is made.
A previous draft of this lane claimed `Omega_min = N(2rho_1+1)(2rho_2+1)` and a
quadratic `Omega` gain; that claim was **refuted by this lane's own two-layer
axis split** and is recorded as a negative finding (§9, §11).

---

## 1. Declared model G2 and exact conventions (claim `R18CA2D-01`)

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| torus | `Z_m x Z_n`, `m, n >= 2`, `N = m n` binary cells, indices mod `m` and mod `n` |
| ring | `R_{m,n} = GF(2)[S,T]/(S^m+1, T^n+1)`; bit `i n + j` of a mask is the coefficient of `S^i T^j` |
| transfer matrix | `(P_p x)_{(i,j)} = sum_{(a,b) in supp p} x_{(i+a, j+b)}`; row `(i,j)` of `P_p` has bit `(i+a, j+b)` set for `(a,b) in supp p`; `P_p` is circulant over `Z_m x Z_n` |
| product/sum | GF(2) group-ring product on `Z_m x Z_n` (coefficients XORed); composition of translation-invariant rules is ring multiplication |
| tensor | `T_p = sum_{x in {0,1}^N} |x>_{x_0..x_{N-1}} tensor |P_p x>_{y_0..y_{N-1}}`, amplitudes `1` over `Q`; graph code `C_P = {(x, P x)} ⊆ GF(2)^{2N}` |
| layer | synchronous *deterministic* layer of **box radius** `(u, v)`: cell `(i,j)` reads `{(i+a, j+b) : min(a,m-a) <= u, min(b,n-b) <= v}` with an arbitrary Boolean local rule, applied translation-invariantly; `0 <= u <= floor(m/2)`, `0 <= v <= floor(n/2)`; `tau = 0` is the identity |
| presentation | `C = (m, n; (u_0,v_0),...,(u_{tau-1},v_{tau-1}); g_0,...,g_{tau-1})` |
| coordinates | depth `tau`; `U = max_s u_s`, `V = max_s v_s`; `Sigma_u = sum_s u_s`, `Sigma_v = sum_s v_s`; `V_cone = (2 Sigma_u+1)(2 Sigma_v+1)`; `Vol = sum_s (2u_s+1)(2v_s+1)`; `Omega = N Vol` (communication volume = wire count); `V_st = N tau` (spacetime volume); `M_peak = N` if `tau >= 2` else `0` |
| radii | `rho_rows(p) = max_{(i,j) in supp p} min(i, m-i)`, `rho_cols(p) = max_{(i,j) in supp p} min(j, n-j)`, `rho_iso = max(rho_rows, rho_cols)` |
| relabeling-robust | `Lambda_vol(p) = |supp p|`, invariant under *every* permutation of the cells |
| layout group | `Aut(Z_m x Z_n) = {phi(i,j) = (A i + C j mod m, B i + D j mod n)}`; cell translations act trivially on circulant matrices, so the cell-relabeling orbit of `T_p` is `{T_{phi_hat(p)} : phi in Aut}` (no shifts); rule translations `S^a T^b` are output-leg twists and are **not** used |
| intrinsic | `R_aut_row/R_aut_col/R_aut_iso/Vol_aut` = minima over `Aut(Z_m x Z_n)` of `rho_rows`, `rho_cols`, `max(rho_rows, rho_cols)` and `(2 rho_rows+1)(2 rho_cols+1)` |
| profile `B(T)` | for every nonempty proper labeled leg subset `A` of the `2N` legs, the exact eigenvalue multiset of `rho_A(T) = Tr_{A^c}|T><T|/<T,T>` over `Q`, zeros and multiplicities included |
| arithmetic | Python `int` bit masks, GF(2) Gaussian elimination, exact integer Gram matrices and Faddeev–LeVerrier characteristic polynomials; `fractions.Fraction` only for reducing integer ratios; no float literal, RNG, clock, third-party or sibling import |

**Neighbourhood convention.** Our box neighbourhood is the product (Moore)
neighbourhood of Kari's notes: in `d = 2` the radius-`r` Moore neighbourhood
`M^2_r` has `(2r+1)^2` cells (`KARI2024` §1.4), and our layer with
`(u,v) = (r,r)` is `M^2_r`. The von Neumann neighbourhood `V^2_r` is not
modelled; using it would change `V_cone` but not the coordinatewise cone
inequalities (which use the box hull).

**Degeneracies (explicitly computed).**
* `m = 2` (or `n = 2`): `S^{-1} = S`, so `P_2 = 1 + S + S^{-1} = 1`; the
  Rule-150 factor degenerates. Product-family statements are therefore stated
  for `m, n >= 4`.
* `3 | m` (or `3 | n`): `P_m` is a zero divisor (`1+S+S^2 | S^m+1`), so the
  product rule is not a unit.
* `m = n = 4`: `P_4 = Q_4` is self-inverse, so the matched pair is a single
  tensor (marked `degenerate_self_inverse` in every table).
* `m = n` and `p = 1`: the empty `tau = 0` presentation has all additive costs
  `0`; the formula `Omega_min = N(2rho_1+2rho_2+2)` is stated for non-identity
  product masks with both radii `>= 1`.

---

## 2. Theorem R18CA2D-02 (proved, all `m, n >= 2`, all deterministic layers)

**Setting.** `p in R_{m,n}` a mask, `D = supp p ⊆ Z_m x Z_n`, graph tensor
`T_p` (so `(P_p x)_{(0,j)} = sum_{(a,b) in D} x_{(a, j+b)}`). For a mask `q`,
`rho_rows(q) = max_{(a,b) in supp q} min(a, m-a)` and similarly
`rho_cols(q)`. A layout `M in Aut(Z_m x Z_n)` replaces `p` by `phi_hat_M(p)`
(its support is `M(D)`), and every presentation in layout `M` realizes
`T_{phi_hat_M(p)}`.

**Lemma 1 (box cone containment).** After `s` layers of a presentation `C`,
the state of cell `(i,j)` depends only on the inputs in the box
`B(S_s^u, S_s^v)` of radii `S_s^u = sum_{t<s} u_t`, `S_s^v = sum_{t<s} v_t`
around `(i,j)`, where `B(r_1,r_2) = {(a,b) : min(a,m-a) <= r_1, min(b,n-b) <= r_2}`
(read as the whole torus in a coordinate once the radius reaches `floor(./2)`).

*Proof.* Induction on `s`. `s = 0`: `S_0 = (0,0)`, the state is the input.
Step: `x^{(s+1)}_{i,j} = g_s(x^{(s)}_{i+a, j+b} : (a,b) in B(u_s,v_s))`. By
induction each `x^{(s)}_{i+a,j+b}` depends only on inputs in
`(i+a,j+b) + B(S_s^u, S_s^v)`. Since the circular metric satisfies the
triangle inequality, `B(u_s,v_s) + B(S_s^u,S_s^v) ⊆ B(u_s+S_s^u, v_s+S_s^v)`,
so the union of dependencies is contained in the box of radii
`(S_{s+1}^u, S_{s+1}^v)` around `(i,j)`. `square`

**Lemma 2 (dependency cone lower bound).** Let `C` be any presentation in
layout `M` realizing `T_{phi_hat_M(p)}` (equivalently: whose boundary map `Phi`
commutes with torus translations and satisfies `Phi = P_{phi_hat_M(p)}`).
Then

```
Sigma_u(C) >= rho_rows(phi_hat_M(p)) ,   Sigma_v(C) >= rho_cols(phi_hat_M(p)) .
```

*Proof.* Write `q = phi_hat_M(p)`, `D' = supp q`. The output bit at cell
`(0,j)` is `sum_{(a,b) in D'} x_{(a,j+b)}`, so it genuinely depends on
`x_{(a, j+b)}` for every `(a,b) in D'` (flipping that single input bit flips
the output bit, because the coordinates are independent). Pick
`(a*,b*) in D'` with `min(a*, m-a*) = rho_rows(q)` and set `b' = b*`. If
`Sigma_u(C) < rho_rows(q)` then `B(S_τ^u, S_τ^v)` around `(0, j)` (any `j`)
does not contain `(a*, b')`, because `min(a*, m-a*) = rho_rows(q) > S_τ^u`
and `S_τ^u < rho_rows(q) <= floor(m/2)` (so the `u`-coordinate of the box is a
proper sub-ball). By Lemma 1 the output at `(0,j)` depends only on inputs in
that box, so flipping `x_{(a*,b')}` cannot change it — contradiction. The
`v`-coordinate is identical. `square`

**Theorem (exact intrinsic cost coordinates, all `m,n`).**

```
(i)    Sigma_u >= rho_rows(q),  Sigma_v >= rho_cols(q)   for every presentation;
(ii)   tau >= max( ceil(rho_rows(q)/u0), ceil(rho_cols(q)/v0) )   if every
       layer satisfies u_s <= u0 and v_s <= v0; hence
       V_st = N tau >= N * max(ceil(rho_rows/v0)... ) = N * max(ceil(rho_rows/u0), ceil(rho_cols/v0));
(iii)  min over presentations of V_cone = (2 Sigma_u+1)(2 Sigma_v+1) is exactly
       (2 rho_rows(q)+1)(2 rho_cols(q)+1); the minimum one-layer rectangle is
       coordinatewise (rho_rows(q), rho_cols(q)); Sigma_min = rho_rows+rho_cols;
       the minimum depth is 1 (0 iff p = 1) and the minimum spacetime volume is N;
(iv)   Omega(C) = N * sum_s (2u_s+1)(2v_s+1) >= N (2 rho_rows + 2 rho_cols + 1)
       for every presentation; if p = q_1(S) q_2(T) is a PRODUCT rule with
       rho_rows(q), rho_cols(q) >= 1 then
            Omega_min(T_p) = N (2 rho_rows + 2 rho_cols + 2) ,
       attained by the two axis-aligned layers (row layer then column layer),
       and strictly smaller than one rectangle layer N (2rho_rows+1)(2rho_cols+1);
(v)    (2 rho_rows(q)+1)(2 rho_cols(q)+1) >= |supp q| = |supp p| (invariant
       under every relabeling of the cells).
```

*Proof.* (i) is Lemma 2. (ii): `Sigma_u = sum_s u_s <= tau * max_s u_s = tau U`
and similarly for `v`; under the cap `Sigma_u <= tau u0`, so
`tau >= ceil(rho_rows/u0)` and symmetrically. (iii): `(2Sigma_u+1)(2Sigma_v+1)`
is monotone in each argument and `Sigma_u >= rho_rows`, `Sigma_v >= rho_cols`
by (i), giving the lower bound
`(2 rho_rows+1)(2 rho_cols+1)`; a single layer of radius
`(rho_rows, rho_cols)` with the XOR local rule computes `p` exactly (its box
contains `D`), so the bound is attained and also gives the one-layer sentence,
`Sigma_min` and (with `tau = 1`; `tau = 0` only for `p = 1`) the depth and
spacetime-volume values.

(iv) Lower bound: `(2u+1)(2v+1) = 4uv + 2u + 2v + 1 >= 2u + 2v + 1` for
nonnegative integers, with equality iff `u = 0` or `v = 0`. Summing over the
`tau >= 1` layers gives
`Vol >= 2 Sigma_u + 2 Sigma_v + tau >= 2 rho_rows + 2 rho_cols + 1`.
For a product rule `p = q_1(S) q_2(T)` the two masks `lift_row(q_1)` (support in
row 0, box `(rho_rows, 0)`) and `lift_col(q_2)` (box `(0, rho_cols)`) multiply
to `p`, giving `Vol <= (2rho_rows+1) + (2rho_cols+1) = 2rho_rows+2rho_cols+2`.
Sharpness: if `tau = 1` the single layer has
`Vol = (2u+1)(2v+1) >= (2rho_rows+1)(2rho_cols+1) = 4rho_rows rho_cols + 2rho_rows + 2rho_cols + 1 > 2rho_rows+2rho_cols+2`
whenever `rho_rows rho_cols >= 1`; if `tau >= 2` then
`Vol >= 2rho_rows + 2rho_cols + tau >= 2rho_rows + 2rho_cols + 2`. Hence the
two-layer axis split attains the exact minimum.
(Note the two-layer presentation is legitimate: a row layer is a box layer with
`(u,0)`, and composition of translation-invariant layers is ring
multiplication.)

(v) `D` is contained in the box `B(rho_rows, rho_cols)`, which has
`(2rho_rows+1)(2rho_cols+1)` cells; and `|supp p|` is the row weight of `P_p`,
preserved by any cell relabeling (conjugation by a permutation matrix). `square`

**Corollary (scope).** (v) is a **relabeling-robust** lower bound: it holds for
*every* permutation of the cells, so a `Vol >= |supp p|` gap cannot be removed
by any renaming. `Aut`-minimisation can reduce `(2rho_1+1)(2rho_2+1)` at most
down to `|supp p|`, and it does so exactly for the product family (§6, §10).

**Bounded certificates** (`cone_bridge`): 913 weight–volume checks (all masks
on the `4x2` and `2x4` tori plus all weight `<= 2` masks on `4x3` and `5x5`);
32768 unit-pair and 1296 light-mask pair cone-subadditivity checks
(`rho_x(pq) <= rho_x(p)+rho_x(q)`, the algebraic form of cone additivity);
all two-layer axis splits verified equal to the product masks with the exact
`Omega` values; 0 failures.

---

## 3. Theorem R18CA2D-03 (proved, all `m, n >= 2`): 2D transfer algebra

**(i) Tensor-product factorisation.** `R_{m,n} = R_m (x)_{GF(2)} R_n` as
GF(2)-algebras (both have the basis `{S^i T^j}` and `S^m = T^n = 1`), and
`GF(2)[Z_m x Z_n] = GF(2)[Z_m] (x) GF(2)[Z_n]`.

**Proposition (product unit criterion).** For `q in R_m`, `r in R_n`:

```
q(S) r(T) is a unit of R_{m,n}  <=>  q is a unit of R_m and r is a unit of R_n,
and then (q(S) r(T))^{-1} = q^{-1}(S) r^{-1}(T) .
```

*Proof.* Let `L_x` denote multiplication by `x`. Under the identification
`R_{m,n} = R_m (x) R_n` one has `L_{q (x) r} = L_q (x) L_r` as GF(2)-linear
maps (because `(q (x) r)(x_1 (x) x_2) = (q x_1) (x) (r x_2)`). In a
finite-dimensional algebra `x` is a unit iff `L_x` is invertible, and over a
field `rank(A (x) B) = rank(A) rank(B)`, so `L_{q (x) r}` is invertible iff
both factors are. `square`

Consequences (all exact): `supp(q r) = supp(q) x supp(r)` (distinct
monomials, no cancellation), so `|supp| = |supp q| |supp r|`;
`rho_rows(q r) = rho(q)` and `rho_cols(q r) = rho(r)`;
`rho_rows((q r)^{-1}) = rho(q^{-1})`, `rho_cols((q r)^{-1}) = rho(r^{-1})`.

**(ii) Coarsening (projection) homomorphisms.** Let `phi: Z_m x Z_n -> Z_d` be
any group homomorphism. Then
`rho_phi: R_{m,n} -> R_d`, `p |-> sum_{(i,j)} p_{ij} S^{phi(i,j)}` is a
unital GF(2)-algebra homomorphism, so
`rho_phi(p^{-1}) = rho_phi(p)^{-1}` and `p` unit `=>` `rho_phi(p)` unit.
Special cases: the **row projection** `phi(i,j) = i` (`T |-> 1`,
coefficients XORed over the row) and the **column projection** `phi(i,j) = j`.
Moreover `supp rho_row(p) ⊆ {i : exists j, (i,j) in supp p}`, hence
`rho(rho_row(p)) <= rho_rows(p)`, and symmetrically for columns.

*Proof.* `phi` induces a group homomorphism `Z_m x Z_n -> Z_d` of abelian
groups, hence an additive map on `Z_m x Z_n`; the extension to the group
algebras preserves sums (XOR, since coefficients are in GF(2) and each cell
maps to a single cell — collisions cancel, which is exactly the XOR) and
products (since `phi` is additive), and `1` maps to `1`. A unital ring
homomorphism preserves units and inverses. The support statement is immediate.
`square`

**(iii) Dilation lifts.** Let `iota: Z_d -> Z_m x Z_n` be a group
homomorphism, i.e. `iota(e) = (a e mod m, b e mod n)` where well-definedness is
`m | d a` and `n | d b`; for instance `d = lcm(m,n)`, `a = b = 1`. Then
`psi_iota: R_d -> R_{m,n}`, `S^e |-> S^{ae} T^{be}` is a unital GF(2)-algebra
homomorphism, so `psi_iota(q)` is a unit iff `q` is, with
`psi_iota(q)^{-1} = psi_iota(q^{-1})` and `|supp psi_iota(q)| = |supp q|`.
*Proof.* Same argument as (ii), in the opposite direction: `iota` is additive
and `psi_iota(S^e S^{e'}) = psi_iota(S^{e+e'})`. `square`

**(iv) `Aut` equivariance.** For `phi in Aut(Z_m x Z_n)` the induced
`phi_hat` is a GF(2)-algebra automorphism of `R_{m,n}` with `phi_hat(1) = 1`,
preserving weight, units and inverses; `T_{phi_hat(p)}` is the tensor `T_p`
with the `N` cells (and both legs of each cell) permuted simultaneously, so
`B(T_{phi_hat(p)}) = B(T_p)` and all `Aut`-minimised coordinates are layout
invariants.

**(v) CRT cyclic reduction.** If `gcd(m,n) = 1` then `Z_m x Z_n ~= Z_{mn}` is
cyclic; `R_{m,n} ~= R_{N}` and every 2D circulant rule is a 1D rule under the
CRT relabeling of cells. Consequently *no genuinely 2D phenomenon exists when
the sides are coprime*; the 2D box metric is simply a different metric on the
same 1D ring (`rho_iso` and the 1D `rho` differ: certified examples in
`transfer_algebra.crt_rows`, e.g. `mask = 2` at `(5,6)`: `rho_iso = 1` but
`rho_1D = 5`).

**(vi) Local ring for 2-power sides.** If `m = 2^a`, `n = 2^b` then
`S^m+1 = (S+1)^m`, `T^n+1 = (T+1)^n`, so `R_{m,n}` is a local ring with
maximal ideal `(S+1, T+1)`; hence a mask is a unit iff `p(1,1) = 1` iff its
total weight is odd. Certified on `(2,2)`, `(4,2)`, `(2,4)`.

**Certificates** (`transfer_algebra`): product unit criterion exhaustive on 7
tori (2115 pairs, 0 failures); 1353 projected units on 8 tori with
`rho_phi(p^{-1}) = rho_phi(p)^{-1}` and radius order, 0 failures; dilation
census on 5 tori (73 units), 0 failures; `Aut` homomorphism/inverse census for
`|Aut| = 8, 96, 480, 2016, 1536`, 0 failures; 5 CRT tori with 2304 products
each, 0 failures; local-ring check, 0 failures. **Bounded observation (not a
claim):** at the declared tori no non-unit had *both* projections a unit
(`non_units_with_unit_projections = 0`); the converse of (ii) is false in
general (e.g. `1+T` in `R_{4,4}` is a non-unit whose row projection is a
non-unit too, and units are exactly odd-weight masks there by (vi)).

---

## 4. Theorem R18CA2D-04 (proved, all `N = m n`): matched complete labeled spectra in 2D

**Setting.** `E` the `2N` labeled legs `x_0..x_{N-1}, y_0..y_{N-1}`;
`C_P = {(x, P x) : x in F_2^N} ⊆ F_2^E` for an `N x N` matrix `P` over GF(2);
`r_C(A) = dim proj_A(C)` for `A ⊆ E`;
`lambda_C(A) = r_C(A) + r_C(A^c) - r_C(E)`;
`L_A := {v in F_2^A : (v, 0) in C}`.

**Lemma 1 (duality preserves `lambda`).** For every binary linear code
`C ⊆ F_2^E` and every `A ⊆ E`, `lambda_{C^perp}(A) = lambda_C(A)`.

*Proof.* Inside `F_2^A`, `(proj_A C^perp)^perp` equals
`{v in F_2^A : (v, 0) in C} = L_A`, so
`r^*(A) := r_{C^perp}(A) = |A| - dim L_A`. Also
`{c in C : c|_{A^c} = 0}` has dimension `N - r_C(A^c)` (`N = dim C`) and maps
injectively onto `L_A` (a codeword supported in `A` is determined by its
`A`-part), so `dim L_A = N - r_C(A^c)`. Then
`lambda_{C^perp}(A) = r^*(A) + r^*(A^c) - r^*(E) =
(|A| - N + r_C(A^c)) + (|A^c| - N + r_C(A)) - (|E| - N) = r_C(A) + r_C(A^c) - N`,
using `|A| + |A^c| = |E| = 2N`. `square`

**Lemma 2 (graph-code duality).** `C_P^perp = C_{(P^T)^{-1}}` for invertible
`P`. *Proof.* `(u,v) in C_P^perp` iff `u·x + v·Px = 0` for all `x`, i.e.
`u = P^T v`, i.e. `v = (P^T)^{-1} u`. Hence `(u,v) = (P^T w, w)` with
`w = (P^T)^{-1} u`, i.e. `C_P^perp = {(P^T w, w)} = C_{(P^T)^{-1}}`
(identifying `(u,v)` with `(u, (P^T)^{-1}u)`). `square`

For symmetric invertible `P` we get `C_P^perp = C_{P^{-1}}`, hence
`lambda_{C_P} = lambda_{C_{P^{-1}}}` on **all** `2^{2N}-2` labeled cuts
(Lemma 1 + 2).

**Lemma 3 (exact flat Gram spectrum).** Let `M_A` be the flattening of
`T_P` (rows indexed by `A`-configurations, columns by `A^c`-configurations,
`M_A[(a)][(b)] = 1` iff `(a,b) in C_P`). Then, as integers,

```
(M_A M_A^T)[a][a'] = 2^{N - r_C(A)} * [ a in proj_A C, a' in proj_A C, a + a' in L_A ] ,
(MM^T)^2 = 2^{N - lambda_C(A)} (MM^T) ,   rank_Q(MM^T) = 2^{lambda_C(A)} ,
```

so `rho_A(T) = MM^T / <T,T> = MM^T / 2^N` has spectrum `2^{-lambda}` with
multiplicity `2^{lambda}` and `0` with multiplicity `2^{|A|} - 2^{lambda}`.

*Proof.* `(MM^T)[a][a'] = #{b : (a,b) in C_P, (a',b) in C_P}`. The fiber over
`a` is empty unless `a in proj_A C`, and otherwise has `2^{N - r_C(A)}`
elements (rank–nullity); for nonempty fibers, `(a,b), (a',b) in C_P` is
equivalent to `(a + a', 0) in C_P`, i.e. `a + a' in L_A`. Writing
`Q[a][a'] = [a, a' in proj_A C, a + a' in L_A]`, which is the sum of the
all-ones blocks of the cosets of `L_A` inside `proj_A C`, we get
`Q^2 = |L_A| Q = 2^{N - r_C(A^c)} Q` and `rank Q = |proj_A C| / |L_A| =
2^{r_C(A) - N + r_C(A^c)} = 2^{lambda}`. Hence
`(MM^T)^2 = 2^{2(N-r_C(A))} 2^{N-r_C(A^c)} Q = 2^{2N - r_C(A) - r_C(A^c)}(MM^T) = 2^{N - lambda}(MM^T)`.
`square`

**Theorem.** For every invertible symmetric `N x N` matrix `P` over GF(2),
`B(T_P) = B(T_{P^{-1}})` exactly on all `2^{2N}-2` labeled cuts, and
`T_P != T_{P^{-1}}` whenever `P != P^{-1}` (a graph code determines its
matrix). In particular for the 2D product family with `3` not dividing `m, n`
(`P_m (x) P_n` is symmetric circulant and invertible by `R18CA2D-03`),
`B(T_{P_m (x) P_n}) = B(T_{Q_m (x) Q_n})`.

**Certificates** (`matched_spectra`): exhaustive all-65534-cut duality
verified on genuinely 2D units (at `(4,2)` mask `7` = `1 + S + T`, non-symmetric,
`rho = (1,1)`; at `(2,4)` mask `26`, self-inverse and symmetric — note that at
`N = 8` no symmetric genuinely 2D unit with `P != P^{-1}` exists, which is why
the exhaustive certificate is for the duality *lemma*), 0 mismatches; sampled
small-side labeled cuts for the matched product pairs: `1640` cuts at `(4,5)`,
`2550` at `(5,5)`, `3192` at `(4,7)` (both complement orientations), 0
mismatches; `1364` exact integer Gram matrices (`536` at `(4,4)`, `828` at
`(4,5)`, all side `<= 2` plus 8 declared side-3 cuts) with identical integer
characteristic polynomials for `P` and `P^{-1}`, `rank = 2^lambda` and the
predicted flat characteristic polynomial
`x^{2^{|A|}-2^{lambda}} (x - 2^{N-lambda})^{2^{lambda}}`, 0 failures.

*Scope.* Labeled cuts, amplitudes `1`, exact multiplicities. For non-symmetric
units the partner is `(P^T)^{-1}` and labeled equality is **not** claimed
(certified failure at `N = 4` in committed `R18CAA-04`; not re-run here).

---

## 5. Theorem R18CA2D-05 (proved, all `m, n`): 2D row/column uncertainty

**Statement.** Let `p` be a unit of `R_{m,n}` with inverse `p^{-1}`.

```
if rho_row(p) in R_m is non-monomial:  rho_rows(p) + rho_rows(p^{-1}) >= ceil(m/2) ,
if rho_col(p) in R_n is non-monomial:  rho_cols(p) + rho_cols(p^{-1}) >= ceil(n/2) .
```

**Proof.** By `R18CA2D-03` (ii), `rho_row(p)` and `rho_row(p^{-1})` are
inverse units of `R_m`, and `rho(rho_row(p)) <= rho_rows(p)`. Let `P, Q` be
Laurent lifts of `rho_row(p), rho_row(p^{-1})` with signed supports in
`[-R,R]`, `[-R',R']`, `R = rho(rho_row p)`, `R' = rho(rho_row p^{-1})`. Since
`PQ ≡ 1 mod S^m+1`, `PQ + 1 = h(S)(S^m+1)` with `h != 0` (if `h = 0` then
`P, Q` are units of the Laurent ring, hence monomials, contradicting the
non-monomial hypothesis). With `alpha = min supp h`, `beta = max supp h`, the
terms `alpha` and `beta + m` of `h + S^m h` are extreme and cannot cancel, so
`width(supp(PQ+1)) >= (beta + m) - alpha >= m`. On the other hand
`supp(PQ+1) ⊆ [-(R+R'), R+R']` has width `<= 2(R+R')`, hence
`R + R' >= ceil(m/2)`, and `rho_rows(p) + rho_rows(p^{-1}) >= R + R'`.
Columns symmetrically. `square`

**Sharpness (all `m, n >= 4`, `3` not dividing `m, n`).** For the product pair
`p = P_m(S)P_n(T)`, `q = p^{-1}`: `rho_rows(p) = 1`,
`rho_rows(q) = floor((m-1)/2)` and `1 + floor((m-1)/2) = ceil(m/2)` exactly;
likewise for columns. All 15 declared product rows are sharp (`sharp_row` and
`sharp_col` both `True`).

**Honest non-implication (`O8`).** The `Aut`-minimised version is **false**:
`R_aut_row(p) + R_aut_row(q) = 2` at `(5,5)` (bound `3`), `3` at `(7,7)` and
`(8,8)` (bound `4`). Certified in
`uncertainty.aut_variant_non_implication`. This is the 2D analogue of the
committed 1D non-implication (`R18CAA-06`/`R18CI2-06`): the uncertainty is a
*common-layout* statement.

**Certificates**: 1353 units on 8 tori, 0 violations; 80 layout-fixed sharp
units; 15 product sharpness rows; 7 non-implication rows.

---

## 6. Theorem R18CA2D-06 (proved, all `m, n >= 4`, `3` not dividing `m, n`): extensive 2D separation and layout-invariant coordinates

**Setting.** `P_L = 1 + S + S^{-1} in R_L` (`3` not dividing `L`),
`Q_L = P_L^{-1} = D_k(S^3)` (`|supp Q_L| = 2k+1`, `k = floor((L-1)/3)`,
`rho(Q_L) = floor((L-1)/2)`, intrinsic 1D decimation radius `k`; re-proved
1D facts, see the bottom of this section). Product masks
`p = P_m(S) P_n(T)`, `q = Q_m(S) Q_n(T)` on `Z_m x Z_n`.

**Theorem.** By `R18CA2D-03` (i) and `R18CA2D-02`:

| coordinate (fixed standard layout) | `T_{p}` | `T_{q}` |
|---|---|---|
| `supp` | `9` | `(2k_m+1)(2k_n+1)` |
| `(rho_rows, rho_cols)` | `(1, 1)` | `(floor((m-1)/2), floor((n-1)/2))` |
| min one-layer rectangle | `(1,1)` | `(rho_rows, rho_cols)` |
| `V_cone_min` | `9` | `(2rho_rows+1)(2rho_cols+1)` |
| `Omega_min` | `6N` | `N(2rho_rows+2rho_cols+2)` |
| `Sigma_min` | `2` | `rho_rows+rho_cols` |
| depth (`cap (u0,v0)`) | `1` | `>= max(ceil(rho_rows/u0), ceil(rho_cols/v0))` |
| `V_st`, `M_peak` (uncapped) | `N`, `0` | `N`, `0` (tie) |

**Layout-invariant (`Aut`-minimised) coordinates.**

```
Vol_aut(p) >= |supp p|  for every mask (bound valid for ALL relabelings), and
Vol_aut(p) = 9,  Vol_aut(q) = (2k_m+1)(2k_n+1)   (attained, all declared rows);
on a square torus (m = n = L):  R_aut_iso(p) = 1,  R_aut_iso(q) = k_L  exactly,
because (2r+1)^2 >= |supp q| = (2k_L+1)^2 forces r >= k_L.
```

**Ratios (exact integers).** `V_cone` ratio `(2k_m+1)(2k_n+1)/9 ~ 4mn/81`, i.e.
`Theta(N)`, quadratic in the torus side. `Omega` ratio
`(2rho_rows+2rho_cols+2)/6 ~ (m+n)/9`, i.e. only **linear** in the side; after
`Aut` minimisation it is `(4k+2)/6 = (2k+1)/3` on a square torus, which is
*identical* to the intrinsic `Omega` ratio of the 1D-reducible lifted pair
(§7) — **no quadratic `Omega` separation** (honest negative).

**Honest ties.** Without a scale cap: depth `1` for both sides, spacetime
volume `N` for both, depth-1 peak interlayer memory `0` for both.

**1D inputs (re-proved here self-containedly, all `L >= 4`, `3` not dividing `L`).**
* Unit criterion: `P_L = 1+S+S^{-1}` is a unit iff `gcd(1+S+S^2, S^L+1) = 1`;
  `1+S+S^2` is irreducible over GF(2) with roots of order 3, which divide
  `S^L+1` iff `3 | L` (`HSMR2019` Theorem 4 recovers the same criterion).
* Inverse: with `L = 3k + r`, `r in {1,2}`, `Q_L = D_k(S^3) = sum_{i=-k}^{k} S^{3i}`
  and `P_L Q_L = sum_{j=-(3k+1)}^{3k+1} S^j = 1` in `R_L` (the three-term blocks
  `{3i-1,3i,3i+1}` are pairwise consecutive; if `r = 1` the range is `[-L,L]`
  in which residue `0` occurs three times and every other residue twice, if
  `r = 2` the range is `[-(L-1), L-1]` where residue `0` occurs once and every
  other residue twice — both reduce to `1` in characteristic 2).
* Support: `supp Q_L = {e in [0,L-1] : e ≡ 0 or L (mod 3)}`, of size `2k+1`
  (the residue classes are disjoint because `3` does not divide `L`).
* Radii: `rho(P_L) = 1`; `rho(Q_L) = floor((L-1)/2)`; the decimation
  `m = 3^{-1} mod L` maps `supp Q_L` onto the ball of radius `k`, so the
  intrinsic decimation radius is `k` (`Lambda = |supp|//2 = k` gives the
  matching lower bound).
* Fixed-layout powers: `rho(P_L^k) = k` for `1 <= k <= floor((L-1)/2)`, because
  before reduction `P_L^k` has support in `[-k,k]` with coefficient `1` at
  `S^k`, and `2k <= L-1 < L` makes the exponents distinct modulo `L`.

**Certificates** (`separation`): 15 product rows up to `(13,13)`, 7 `Aut` rows
(`|Aut| = 8, 12, 24, 96, 480, 1536, 2016`), 0 failures.

---

## 7. Theorem R18CA2D-07 (proved, all `m, n`): 2D dimension dichotomy

**Definition.** A unit `p in R_{m,n}` is **1D-reducible** if
`min_{M in Aut} rho_rows(phi_hat_M(p)) = 0` or
`min_{M in Aut} rho_cols(phi_hat_M(p)) = 0`.

**(i)** `rho_cols(q) = 0` iff `supp q ⊆ Z_m x {0}`; then `q = lift_row(q_1)` for
a 1D polynomial `q_1 in R_m` (a rule that depends only on the row
coordinate), which is a unit iff `q` is (the row projection `T |-> 1` returns
`q_1`), and all 2D coordinates reduce to 1D coordinates at ring size `m`:
`rho_rows = rho(q_1)`, `rho_cols = 0`, `V_cone = 2 rho(q_1)+1`,
`Omega_min = N (2 rho(q_1)+1) = n * Omega_1D(q_1)`. Symmetrically
`rho_rows(q) = 0` iff `supp q ⊆ {0} x Z_n` iff `q = lift_col(q_2)` for
a unit `q_2 in R_n`.

**(ii) Diagonal dilation lifts are 1D-reducible.** On the `L x L` torus the
dilation lift `psi_iota(q)` with `iota(e) = (e,e)` (support on the diagonal) is
mapped by the explicit torus automorphism `(A,B,C,D) = (1,1,0,1)`, i.e.
`phi(i,j) = (i, i+j)` (which sends `(e,0)` to `(e,e)`), to `lift_row(q)`:
verified as an exact mask equality for `L in {4,5,7,8}` with the explicit
witness `[1,1,0,1]`, and the diagonal rule's `Aut` profile has
`R_aut_col = 0`, `R_aut_iso = rho(q)`, `Vol_aut = |supp q|`. Hence diagonal
Rule-150-like rules carry **no new 2D cost**.

**(iii) The product rule is not 1D-reducible (all `m, n >= 2`).** `supp(P_m (x) P_n)`
contains `(1,0)` and `(0,1)`, which generate `Z_m x Z_n`. If some
`phi in Aut` mapped the support into `{0} x Z_n`, then (as `phi` is a
homomorphism) `phi` would map the generated subgroup — all of `Z_m x Z_n` — into
the proper subgroup `{0} x Z_n`, so `phi` would not be surjective: contradiction.
Hence `R_aut_row = R_aut_col = 1 > 0` for all `m,n >= 2`; exact `Aut`
enumeration confirms `1` at the 7 declared tori.

**(iv) Separation strength.** On an `L x L` torus (`k = floor((L-1)/3)`):
`V_cone` ratio `(2k+1)/3 = Theta(L) = Theta(sqrt N)` for 1D-reducible pairs
versus `(2k+1)^2/9 = Theta(L^2) = Theta(N)` for the product pair; `Omega` ratio
`(2k+1)/3` for both. Thus the **dependency-cone volume** is the coordinate
that separates the two dimension classes.

*Scope.* The general statement "every primitive-direction dilation lift is
`Aut`-equivalent to a lifted 1D rule" (which needs transitivity of `GL_2` on
primitive vectors) is **not** proved here; only the explicit diagonal witness is
used. `3 | m` or `3 | n` or a side `2` excludes the Rule-150 family (`P_2 = 1`,
`P_m` a zero divisor when `3 | m`).

**Certificates** (`dichotomy`): 15 lifted rows (with
`Omega_2D = n * Omega_1D` and `rho_cols = 0`), 4 diagonal rows (all with an
explicit `Aut` witness), 7 irreducibility rows, 4 strength rows, 0 failures.

---

## 8. Theorem R18CA2D-08 (proved, all `m, n >= 4`, `3` not dividing): repeated execution

**(i)** `(q(S) r(T))^k = q^k(S) r^k(T)` (the tensor product is a ring
isomorphism, `R18CA2D-03` (i)); for the product pair `p^k q^k = 1` and `p^k` is
symmetric, so `B(T_{p^k}) = B(T_{q^k})` at every `k >= 1` (`R18CA2D-04`).

**(ii)** In the fixed standard layout `rho_rows(p^k) = rho(P_m^k)` and
`rho_cols(p^k) = rho(P_n^k)` (the support of `q^k(S) r^k(T)` is
`supp(q^k) x supp(r^k)`, so the row radius is the 1D radius of the row
factor). On the **linear regime** `k <= min(floor((m-1)/2), floor((n-1)/2))`
one has `rho(P_m^k) = rho(P_n^k) = k`, so `V_cone_min = (2k+1)^2` grows exactly
linearly and `V_st = N`, `Omega_min = N(4k+2)`. Outside this regime the values
are non-monotone and Frobenius-driven (certified at `(4,5)`: for `k = 1..4`,
`rho_rows = 1, 0, 1, 0` and `rho_cols = 1, 2, 0, 1`); no closed form is claimed
for general `k`.

**(iii) Frobenius no-go (all odd `m, n`).** In characteristic 2,
`p^{2^a}` is obtained by squaring every exponent, i.e. the `(2^a, 2^a)`
decimation `S^i T^j |-> S^{2^a i} T^{2^a j}`, which is the `Aut` element
`diag(2^a, 2^a)` because `2^a in U_m x U_n` for odd `m, n`. Hence **every
`Aut`-invariant coordinate is constant along the Frobenius sequence
`k = 2^a`**: no intrinsic linear repeated-execution amplification theorem can
hold in 2D (the 2D transfer of committed `R18CI2-09`).

**Certificates** (`powers`): 16 power rows (4 tori, `k <= 4`) verifying
`p^k = P_m^k (x) P_n^k`, `p^k q^k = 1` and the linear regime; 6 power-spectra
rows (`k = 1,2,3` at `(4,5)` and `(5,5)`, `1640`/`2550` cuts each, 0
mismatches); 3 Frobenius tori (`(5,5)`, `(5,7)`, `(7,7)`, `a <= 2`, exact
decimation identity and `Aut` profile invariance), 0 failures.

---

## 9. Honest negatives, ties, non-claims

1. **Refuted draft claim (this lane, corrected).** The initial design claimed
   `Omega_min(T_p) = N(2rho_rows+1)(2rho_cols+1)` and hence a *quadratic*
   communication-volume separation `(2k+1)^2/9`. That is **false**: the two
   axis-aligned layers `lift_row(q_1)` then `lift_col(q_2)` realize any product
   rule at cost `N(2rho_rows+2rho_cols+2)`, strictly less than
   `N(2rho_rows+1)(2rho_cols+1)` whenever both radii are positive. The
   corrected theorem (`R18CA2D-02` (iv)) is proved, certified (explicit axis
   splits), and the resulting intrinsic `Omega` ratio `(2k+1)/3` coincides with
   the 1D-reducible lifted pair's ratio.
2. **Ties without a cap.** Depth `1`, spacetime volume `N`, and depth-1 peak
   interlayer memory `0` tie for both sides of the matched pair (as in 1D).
3. **Uncertainty is layout-fixed only** (§5, `O8`).
4. **`gcd(m,n) = 1` gives no 2D phenomenon** (§3 (v)); **2-power sides make the
   ring local** (§3 (vi)) so the Rule-150 factor degenerates at a side `2`.
5. **1D-reducible classes carry no new cost** (§7): the diagonal dilation lift
   is `Aut`-equivalent to the lifted 1D rule.
6. **No nonlinear 2D matched pair**, no 2D partitioned/Margolus result, no 2D
   radius-one depth theorem, no exact `Omega_min` for non-product masks (open).
7. **No static-to-causal identification.** `B(T)` alone cannot witness any
   delivered separation (`O1`); the cone bridge is a causal-containment
   inequality.
8. **No quantum/SR/physics, biological/agency, matrix-multiplication or
   completed-theory claim**; no geometric-price separator.

---

## 10. Bounded exact certificates (counts, claim `R18CA2D-09`)

`data/results.json` check list `C01`–`C12`, all passing:

* weight–volume checks `913`; unit-pair cone-subadditivity `32768`; light-mask
  cone-subadditivity `1296`;
* product unit criterion exhaustive `2115` mask pairs on 7 tori; projected units
  `1353` on 8 tori; dilation census `73` units on 5 tori; `Aut` census on 5
  tori (`|Aut|` up to `2016`); CRT `5` tori × `2304` product checks; local-ring
  check on 3 tori;
* exhaustive all-`65534`-cut duality at `N = 8` (2 genuinely 2D units);
* sampled labeled cuts for matched product pairs: `1640`, `2550`, `3192`;
* exact integer Gram matrices: `1364` (`536` at `(4,4)`, `828` at `(4,5)`);
* separation: `15` product rows, `7` `Aut`-minimised rows; dichotomy: `15`
  lifted, `4` diagonal, `7` irreducibility, `4` strength rows; powers: `16`
  power rows, `6` power-spectra rows, `3` Frobenius rows;
* uncertainty: `1353` unit checks, `80` sharp units, `15` product sharpness
  rows, `7` non-implication rows.

Every all-`m`/all-`n` statement above is proved analytically and never promoted
from a bounded scan; the largest computed objects are listed in `CAPS`
(`manifest.json`).

**Uncomputed / open** (declared, not silently omitted): tori with `mn > 64` for
`Aut` enumeration; sampled cuts for `N > 28`; exact `Omega_min` for
non-product masks; `R_aut_iso` on unbalanced tori; nonlinear 2D matched pairs;
2D partitioned CA; 2D radius-one depth.

---

## 11. Obstruction and open register (`O1`–`O10`, claim `R18CA2D-10`)

Machine-readable in `data/results.json["obstructions"]`.

* **O1** proved scoped no-go: any function of `B(T)` agrees on the matched 2D
  product pairs while every causal coordinate differs.
* **O2** proved bridge, not through `B`: the 2D cone bridge holds for arbitrary
  deterministic layers.
* **O3** honest ties: depth 1, spacetime volume `N`, peak memory 0.
* **O4** proved no-go: `gcd(m,n) = 1` makes the torus cyclic (CRT), no genuine
  2D phenomenon.
* **O5** proved no-go: 1D-reducible rules (including the diagonal dilation)
  reduce to 1D cost vectors; `V_cone` separation is `Theta(sqrt N)` for them
  versus `Theta(N)` for the product rule.
* **O6** open: exact `Aut`-minimised radius on unbalanced tori; exact
  layout-invariant minimum over the full symmetric group of cells.
* **O7** open: nonlinear 2D matched pairs; 2D partitioned CA; 2D radius-one
  depth; exact `Omega_min` for non-product masks (min-cost factorisation).
* **O8** proved non-implication: the fixed-layout 2D uncertainty fails for
  `Aut`-minimised radii.
* **O9** bounded caps only.
* **O10** scope warning: no quantum/SR/physics, no geometric-price separator,
  no matrix-multiplication connection, no static-to-causal identification.

Open questions: (1) exact `Aut`-minimised radius on unbalanced tori; (2) causal
costs of general 2D circulant units beyond product, dilation and lifted
families; (3) nonlinear 2D matched pairs; (4) 2D block/partitioned CA; (5) 2D
radius-one depth for `Q_m (x) Q_n`; (6) exact intrinsic 2D minimum of `Omega`
over all non-identity units; (7) whether any 2D geometric price separates a
matched-spectrum pair.

---

## 12. Primary sources and provenance (claim `R18CA2D-11`)

Exact records (URLs, DOIs, response ids, caveats) in
`data/results.json["sources"]`.

* **HSMR2019** — D. Hernández Serrano, A. Martín del Rey, "A closed formula for
  the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
  *Applied Mathematics and Computation* **357** (2019) 23–34, DOI
  `10.1016/j.amc.2019.03.060`; GREDOS PDF fetched (response `my104odg6yxhi5`).
  Used: Theorem 1 / Theorem 2 — for `N = 2R+1`, `n = Nk+r`, `(N,n) = 1`, the
  inverse transition dipolynomial is `D^N_b(x^N) mod x^n - 1`; the `R = 1`
  specialisation is the Rule-150 inverse. Caveat: repository copy; the 1D
  radii facts are re-proved self-containedly in §6 and do not depend on it.
* **BEAURKARI2020** — P. Béaur, J. Kari, "Decidability in Group Shifts and
  Group Cellular Automata", MFCS 2020, LIPIcs **170**, Art. 12, pp. 12:1–12:13,
  DOI `10.4230/LIPIcs.MFCS.2020.12` (response `my1048vcexp8dx`). Background:
  group cellular automata over finite (abelian) groups in arbitrary dimension
  with decidable injectivity/surjectivity (Theorem 21 in the paper's
  numbering), Corollary 20 (injectivity implies surjectivity), in contrast with
  undecidable reversibility for general 2D CA (Kari 1990, cited there).
* **KARI2024** — J. Kari, "Cellular Automata" lecture notes, University of
  Turku, Spring 2024,
  `https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf`
  (response `my103nvghgbbc0`). Used: §1.4 Moore neighbourhood `M^d_r` of size
  `(2r+1)^d`, von Neumann `V^d_r`, minimal neighbourhood (Proposition 2),
  §2.2 reversible CA, §4.1–4.2 partitioned CA / Margolus. Caveat: unrefereed
  notes, infinite-shift setting.
* **BOJIC2026** — A. Bojić, "Semisimple–Unipotent Decomposition and the Exact
  Order of a Linear Cellular Automaton over F_2", arXiv:2611.33216v1,
  `https://borowiecki.dev/pdf/2611.33216` (response `my103mzvjzipur`).
  Cross-check only: quotient-ring representation (Theorem 4.7), invertibility
  iff `gcd(G, x^n-1) = 1` (Theorem 5.1), Rule-150 criterion `3` not dividing
  `n` (Theorem 5.2). Caveat: unrefereed single-author preprint, 1D only.
* **MOW1984** — O. Martin, A. M. Odlyzko, S. Wolfram, "Algebraic Properties of
  Cellular Automata", *Comm. Math. Phys.* **93**(2) (1984) 219–258, DOI
  `10.1007/BF01223745`. Background only; **the PDF exceeds the 20 MB fetch limit**
  (fetch failed), so no theorem or quote is attributed to it (metadata from
  search responses `my102yfohztp1j` / `my1044uux4d514`).

**Novelty statement.** The consulted literature gives the 1D inverse closed
forms (HSMR2019) and general group-ring/decidability background for group CA in
arbitrary dimension (Béaur–Kari), but no source was found reporting: the 2D
dependency-cone coordinate theorem with the axis-split communication-volume
minimum `N(2rho_1+2rho_2+2)`; the 2D product transfer of matched complete
labeled spectra; the 2D dimension dichotomy (`1D-reducible` versus genuinely
2-dimensional rules); or the 2D layout-invariant `Aut`-minimised separation
with the attained relabeling-robust volume bound. We make no priority claim
beyond "not found in the consulted sources".

**Internal lineage (committed text, never imported).**
`experiments/round18_ca_spacetime/notes.md` (Model G, Rule-150 pair, R18CA-02/03/04/05/06),
`round18_ca_nonlinear/notes.md` (nonlinear cone bridge, transducer memory),
`round18_ca_bridge/notes.md`, `round18_ca_general/notes.md` (layout invariants),
`round18_ca_analytic/notes.md` and `round18_ca_intrinsic2/notes.md`
(`R_circ`/`R_tw`, dilation, Frobenius), `round18_ca_process2/notes.md`
(s-window family). No prior claim is corrected; the 2D radii recover the 1D
values on the degenerate lifts (`m = 1`-like slices).

---

## 13. Reproduction, caps, residual risks (claim `R18CA2D-12`)

```
python3 -m experiments.round18_ca_2d.run_all          # ~11 s
python3 -m pytest -q tests/test_round18_ca_2d.py
```

`manifest.json` records `lane`, `owner`, `round`, `prefix` (`R18CA2D-`),
`command`, `test_command`, `results_file`, `results_sha256`, `results_bytes`,
`source_sha256` over every owned source, `notes.md`, `claims.tsv` and the test,
`claim_count`, `check_count`, `caps`, `coordinates` and `theorem_index`.
Deterministic reruns reproduce `data/results.json` byte for byte.

**Residual risks.**
1. Bounded certificates cover only the declared caps; all all-`m`/all-`n`
   statements are analytic.
2. `Omega_min` has a closed form only for product masks with both radii
   positive; the general `Omega_min` is a min-cost factorisation problem.
3. The 2D uncertainty is fixed-layout only (certified failure of the
   `Aut`-minimised variant).
4. No nonlinear 2D matched pair, no 2D partitioned result, no 2D radius-one
   depth theorem; the exact `Aut`-minimised radius on unbalanced tori is open.
5. Exhaustive all-cut spectra certificates are only possible at `N = 8`; larger
   tori use sampled small-side cuts.
6. The dimension-dichotomy statement for *general* primitive dilation
   directions is not proved (only the explicit diagonal witness and the product
   rigidity are).
7. No quantum/SR/physics claim, no geometric-price separator, no static-to-
   causal identification through `B(T)`.
