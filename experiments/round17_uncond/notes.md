# Round-17 remediation lane `uncond` — unconditional separation of a published universal spectral point on a B-matched pair, finite spectral-space geometric price, and 3-qubit determination dichotomy

Owner: `round17-uncond` · round 17 · lane `uncond` · claim prefix `R17UNCOND-`.
Owned paths: `experiments/round17_uncond/`, `tests/test_round17_uncond.py`.
Command: `python3 -m experiments.round17_uncond.run_all`.
Test command: `python3 -m pytest -q tests/test_round17_uncond.py`.

All arithmetic in the core is exact: Python integers, `fractions.Fraction` and
the real quadratic field `Q(sqrt(2))`. No floating point, no randomness, no
wall clock and no sibling-lane import. Bounded exact computations certify
finite witnesses and samples only; every central claim is a symbolic/algebraic
proof or cites a named published theorem.

---

## 0. Headline results (one-paragraph answer)

The central Round-17 question ("does `B(T)=B(S)` imply `P_X(T)=P_X(S)` for
every admissible geometric tensor price?") has a **no** in a fully explicit,
unconditional setting. The 3-qubit pair

```
D_2 = |000> + sqrt(2)|111>   (locally GL-equivalent to GHZ_3 = <2>),
U_2 = |011> + |101> + |110>  (the W state, CVZ CW_1),
```

has identical complete labeled bipartition profile
`B(D_2)=B(U_2) = {1/3, 2/3}` on every one of the three labeled cuts (the
one-body Grams are literally the same matrix `diag(1,2)`). Nevertheless:

1. **Unconditional spectral-point separation (published spectral point, no
   unverified preprint).** The Christandl–Vrana–Zuiddam (CVZ) quantum
   functional `F_theta` at the uniform distribution `theta=(1/3,1/3,1/3)` is a
   universal spectral point (CVZ Corollary 3.31, JAMS 36 (2023) 31–79) with
   `F_theta(D_2)=2` and `F_theta(U_2)=3*2^(-2/3) < 2` (`(= 27/4)^(1/3)`); the
   ratio cubed is `32/27 > 1` and the exact log gap is `5/3 - log2 3 > 0`
   (`2^(5/3) > 3 <=> 32 > 27`). This is unconditional; it uses only published
   literature and exact algebra.
2. **Exact entanglement-polytope proof.** By Sawicki–Walter–Kuś (SWK)
   Proposition 1, the W-class entanglement polytope is
   `{x in [0,1/2]^3 : x_i <= x_j+x_k, x_1+x_2+x_3 <= 1}`. By CVZ Theorem 3.30
   and concavity/monotonicity of the binary entropy `h`, the maximum of
   `(1/3) sum_i h(x_i)` over this polytope is exactly `h(1/3) = log2 3 - 2/3
   < 1` (attained at `(1/3,1/3,1/3)`); hence `F_theta(U_2)=3*2^(-2/3) < 2`.
   This proof is independent of the CVZ free-tensor computation (CVZ
   Theorem 4.20 + Example 4.22) which gives the same value. A compactness
   argument with the Cayley hyperdeterminant gives a third, independent strict
   bound `E_theta(U_2)<1`.
3. **Admissible finite spectral-space price (unconditional in the Round-16
   spectral-space axiomatization).** For any strictly interior probability
   vector `theta` and `e>0`, the 3-point metric space
   `K_theta = ({p_1,p_2,p_3}, d(p_i,p_j)=e(theta_i+theta_j))` with prices
   `H(T;x) = e log2 F_theta(T_x)` (grouping legs at sites) satisfies all
   Round-16 spectral-space axioms: binary wire price = distance, compatibility
   under trivial slots, one spectral point per finite `S` (`F_K=F_theta`, and
   the normalized two-site restriction `F_theta^{1/(theta_i+theta_j)}` is
   exactly the flattening rank — a genuine spectral point), singleton zero
   price, transport inequality and positive scaling. On the placement with one
   leg per site, `H(D_2)=1` and `H(U_2)=log2 3 - 2/3`, so
   `P_X(D_2) != P_X(U_2)` while `B(D_2)=B(U_2)`. The metric is isometric to a
   Euclidean triangle with side lengths `d_ij` and half-perimeter
   `e = delta(K_theta)`, and to the leaf metric of a metric tripod with arm
   lengths `e theta_i`.
4. **Level-II asymptotic-spectrum separation.** Since `F_theta` is monotone
   under restriction, `F_theta(D_2) > F_theta(U_2)` proves unconditionally that
   `D_2^{otimes n}` is **not** restrictable from
   `U_2^{otimes (n+o(n))}` for large `n`: `U_2` cannot asymptotically simulate
   `D_2`.
5. **Determination theorems.** All bipartite B-matched pairs are local-unitary
   equivalent (SVD), so `B` determines every spectral point and geometric price
   there (unconditional). For all 3-qubit tensors, `B(T)=B(S)` yields a complete
   dichotomy: either `T,S` are GL/SLOCC-equivalent (both `Det!=0`, single GHZ
   orbit) or LU-equivalent (both `Det=0`, SWK Theorem 2), in which case every
   spectral point and every geometric price agrees; or `T,S` are a mixed
   GHZ-class/W-class pair, in which case they are restriction-incomparable and
   `F_theta` separates them (exactly the `D_2/U_2` pair realizes the shared
   profile `{1/3,2/3}`).
6. **Unconditional D_d/U_d threshold for the quantum functional.** For every
   `d>=2`, `F_theta(D_d)=d` and `F_theta(U_d)=3((d-1)/2)^(2/3)`; the exact
   polynomial identity `4d^3 - 27(d-1)^2 = (d-3)^2(4d-3)` gives strict
   separation for **all** `d>=2`, `d != 3`, and equality exactly at `d=3`. This
   does not settle the separate, conditional Euclidean-price threshold.
7. **Honest negatives.** `Delta_3, U_3, A_3` (3-qutrit, balanced, ranks 3,4,5)
   and `Delta_4, M_2` (balanced, ranks 4 vs >=5) and the 4-party families
   `D_4/Q_8` and the `OA/AME(4,4)` phase pair are blind to every CVZ quantum
   functional, support functional and flattening-rank spectral point; no
   universal spectral point separates them in this lane. A universal spectral
   point separating `Delta_4` and `M_2` exists iff `omega>2` (conditional on
   classical Strassen facts, `omega` symbolic).

---

## 1. Definitions, fields, axioms, caps

**Fields.** Tensors `D_2` over `Q(sqrt(2)) subset R subset C`, `U_2` over `Q`;
all central Gram/hyperdeterminant computations are exact in `Q` or
`Q(sqrt(2))`. CVZ quantum functionals are defined over `C` (published CVZ).
`B(T)` is computed from normalized reduced density matrices; all central
spectra are rational `(1/3, 2/3)` (and `1/3` flat, `1/4` flat, `1/8` flat for
other families).

**Labeled bipartition profile.** For nonzero `T in V_1 (x) ... (x) V_n`,
`rho_A(T) = Tr_{A^c}|T><T| / <T,T>` and
`B(T) = (Spec rho_A(T))_{empty != A != [n]}` including multiplicities, zero
eigenvalues and labeled cuts. For 3-party pure tensors the three cuts are the
three one-party marginals; for 3-qubit tensors `B` is encoded by the normalized
one-body Gram characteristic polynomials (all rational here).

**Spectral point (Strassen; CVZ Sec. 1.2).** A map `F` on nonzero tensors with
`F(0)=0`, `F(<1>)=1` (equivalently `F(<n>)=n` on the diagonal unit tensor),
monotone under restriction, multiplicative under tensor product and additive
under direct sum.

**Spectral space (Round-16 axiomatization,
`experiments/round16_tensor_foundations/notes.md` Sec. 1.1).** A metric space
`K` with prices `H(T;x)` for all finite placements over `k`, compatible under
trivial slots, binary wire price equal to distance, and such that on each
finite `S` of positive diameter all prices have the form
`H(T;x) = delta(S) log_2 F_S(T)` for one spectral point `F_S` on `S`, where
`delta(S)=H(Delta_S(2))`. In this lane an **admissible geometric tensor price**
is the price of such a spectral space (finite metric spaces are admitted by
the definition).

**CVZ quantum functionals.** `H_theta(psi) = sum_i theta_i H(Tr_i |psi><psi| /
<psi|psi>)` (CVZ Def. 3.15),
`E_theta(t) = sup_{A_i in GL} H_theta((A_1(x)...(x)A_k)t)` (Def. 3.16),
`F_theta(t)=2^{E_theta(t)}` (`F_theta(0)=0`). For
`theta in P_s(B)` (probability distributions supported on one-party
bipartitions `{{j}, complement}`; for `k=3` all distributions on the three
parties) `F^theta=F_theta` and `F_theta` is a universal spectral point (CVZ
Thm 3.30, Cor 3.31). `E_theta` is normalized, monotone, multiplicative and
additive for such `theta` (combine Thm 3.5 sub-additivity, Thm 3.19
super-additivity, Thm 3.30 equality).

**Restriction preorder / GL gauge.** `S <= T` iff `S=(tensor_i A_i)T` for
local linear maps; `SLOCC`/GL-equivalence is mutual restriction by invertible
maps. Spectral points are GL-invariant: if `T=(tensor_i A_i)S` with all `A_i`
invertible then `F(T)=F(S)` (monotonicity both ways). Nonzero scalar multiples
are mutually restrictable (`cI` on one party), so `F(cT)=F(T)`.

**Caps (`parameters.caps`).** `Q(sqrt2)` field; D_d table `d=2..12` plus
symbolic all-`d` identity; 2 spectral-space instances (uniform and a weighted
`theta`); group tensors of order 8 (`D_4`, `Q_8`); OA at `d=4`; finite
3-qubit pair over `Q(sqrt2)`. Bounded computations are supporting certificates
only.

---

## 2. The exact B-matched pair `D_2, U_2`

```
T := D_2 = |000> + sqrt(2)|111>        (entries in Q(sqrt2))
S := U_2 = |011> + |101> + |110>       (entries in Q; the W state tensor)
```

**Proposition 2.1 (identical complete labeled profile).** The three one-body
Gram matrices of `D_2` and of `U_2` are all equal to `diag(1,2)` (in the
labeled basis `|0>,|1>`; trace 3, determinant 2), so the normalized spectra are
`{1/3, 2/3}` on every labeled cut and `B(D_2)=B(U_2)`. Exact certificates:
`pair_core.T/S.b_profile` in `data/results.json` (normalized charpoly
`x^2 - x + 2/9` on all three cuts; all flattening ranks = 2).

**Proposition 2.2 (exact tensor ranks).** `R_C(D_2)=2` (2-term decomposition;
flattening rank 2 lower bound). `R_C(U_2)=3`: `U_2` has the 3-term
decomposition and its party-0 slice space is
`M_0 = [[0,0],[0,1]]`, `M_1 = [[0,1],[1,0]]`; for the general combination
`alpha M_0 + beta M_1 = [[0,beta],[beta,alpha]]`, `det = -beta^2` (exact
quadratic `(A,B,C)=(0,0,-1)`). The rank-one locus is `beta=0`, i.e. the single
line `span(M_0)`; a rank-2 decomposition with flattening rank 2 would require
the 2-dimensional slice space to be spanned by two linearly independent
rank-one matrices, impossible. Hence `R_C(U_2)>=3`, and `<=3` from the
decomposition.

**Proposition 2.3 (not GL/SLOCC-equivalent, restriction-incomparable).** The
Cayley hyperdeterminant satisfies
`Det((A(x)B(x)C)t) = (det A)^2(det B)^2(det C)^2 Det(t)` (exact checks on six
rational filter triples per tensor). `Det(D_2)=2` and `Det(U_2)=0`; hence the
two tensors are not GL/SLOCC-equivalent. Both have all flattening ranks equal
to the full local dimension 2; if `S=(A(x)B(x)C)T` with local maps, then
`rank(fl_p S) = rank(A fl_p(T)(B(x)C)^T) <= rank(A)` forces `rank(A)=2`, and
similarly `rank(B)=rank(C)=2`; thus any restriction between them would make all
three maps invertible, contradicting `Det(D_2)!=0, Det(U_2)=0`. Hence they are
not restriction-comparable in either direction.

**Proposition 2.4 (`D_2 ~_GL <2>` up to nonzero scalar).** With
`D = diag(2^(1/6), 1)`, `D^{otimes 3} D_2 = 2^(1/2)(|000>+|111>) = sqrt(2)<2>`
(exact base-2 exponent certificate: both output coefficients have exponent
`1/2`; `det D` has exponent `3*(1/6)=1/2 != 0`). Hence `D_2` and `<2>` are
GL-equivalent and every spectral point satisfies `F(D_2)=F(<2>)=2`.

---

## 3. CVZ quantum functionals: exact separation and proofs

### 3.1 `F_theta(D_2)=2`

`D_2 ~_GL <2>` and `<2>` is the diagonal unit tensor `Delta(2)`; every
spectral point is normalized `F(<n>)=n`, so `F_theta(D_2)=2` for every
`theta in P_s(B)` (in particular uniform `theta`).

### 3.2 `F_theta(U_2)=3*2^(-2/3)` at uniform `theta`

**Proof A (CVZ free-tensor evaluation; published).** `U_2 = |011>+|101>+|110>`
is (up to the scalar `1/sqrt(3)`) `CW_1`, the easy Coppersmith–Winograd tensor
at `q=1`; `CW_1` equals the type tensor `D_{(2,1)}`, the W state (CVZ Example
4.8, Example 4.22). It is free (any two distinct support tuples differ in at
least two coordinates) and tight/oblique. CVZ Theorem 4.20 gives
`rho^{theta'}(CW_1)=E^{theta'}(CW_1)=E_{theta'}(CW_1)` for `theta' in P_s`, and
Example 4.22 computes the uniform value
`E_uniform(CW_q) = (2/3)log2 q + h(1/3)`, hence at `q=1`
`E_uniform(U_2) = h(1/3) = log2 3 - 2/3` and `F_uniform(U_2)=3*2^(-2/3)`.
(Spectral points are invariant under nonzero scalars, so the `1/sqrt(3)`
normalization of `CW_1` is immaterial.)

**Proof B (entanglement polytope + entropy concavity; independent).** By SWK
Proposition 1, the Kirwan polytope of the W orbit closure `X_W` is the
tetrahedron `conv{v_SEP, v_B1, v_B2, v_B3}` with
`v_SEP=(0,0,0)`, `v_B1=(0,1/2,1/2)`, `v_B2=(1/2,0,1/2)`,
`v_B3=(1/2,1/2,0)` in coordinates `p_i =` minimal eigenvalue of `rho_i`
(`p_i <= 1/2`). Equivalently (verified exactly on a rational barycentric grid
in `data/results.json`):

```
Psi(X_W) = { x in [0,1/2]^3 : x_i <= x_j + x_k for all i,  x_1+x_2+x_3 <= 1 }.
```

Let `x=(x_1,x_2,x_3) in Psi(X_W)`. By CVZ Theorem 3.30 (for `theta in P_s`),
the uniform quantum functional is the maximum over `Psi(X_W)` of
`(1/3) sum_i h(x_i)`, where `h` is the binary entropy (the marginal
eigenvalues are `(x_i, 1-x_i)`). The function `h` is concave and increasing on
`[0,1/2]`. Therefore:

```
(1/3) sum_i h(x_i) <= h((x_1+x_2+x_3)/3) <= h(1/3) = log2 3 - 2/3,
```

where the first inequality is Jensen (the average lies in `[0,1/2]`) and the
second uses `x_1+x_2+x_3 <= 1` and monotonicity of `h`. Equality is attained at
`x=(1/3,1/3,1/3)`, which is in `Psi(X_W)` (the triangular face `sum=1`) and is
the identity-filter one-body spectrum of `U_2`; hence
`E_uniform(U_2)=h(1/3)`, `F_uniform(U_2)=2^(h(1/3))=3*2^(-2/3)`.

Exact arithmetic: `h(1/3)<1` is `log2 3 - 2/3 < 1 <=> 27 < 32`; the comparison
of `F_uniform(D_2)=2` and `F_uniform(U_2)=3*2^(-2/3)` is
`(2 / (3*2^(-2/3)))^3 = 32/27 > 1`. Boundary sample check:
`x=(1/2,1/4,1/4) in Psi(X_W)` has average entropy `5/3 - (1/2)log2 3 < h(1/3)`
by `3^9 = 19683 > 16384 = 2^14`.

**Proof C (compactness + hyperdeterminant; independent strict bound).** For
any invertible local filter `g`, every one-body marginal of `g.S` has rank 2
(rank of flattening is invariant under invertible local maps) and entropy `<=1`
with equality iff the marginal is `I_2/2`. If `E_uniform(S)` reached 1, then
some sequence of normalized filtered tensors would approach a limit `T*` with
all three marginals `I_2/2` (compact unit sphere, continuous marginals); `T*`
would be balanced, hence LU-equivalent to `GHZ_3` (Acin normal form / balanced
lane claim 05), so `Det(T*)!=0`. But `Det(g.S)=0` for all filters because
`Det(S)=0` and `Det` is a relative invariant, so by continuity `Det(T*)=0`, a
contradiction. Compactness of the closed spectrum set and continuity of entropy
therefore give `E_uniform(S)<1` and `F_uniform(S)<2`. (The exact value
`h(1/3)` from Proofs A/B is stronger.)

### 3.3 Level-II asymptotic-spectrum separation

For every universal spectral point `F` and any tensors `X,Y`, if
`X^{otimes n} <= Y^{otimes (n+o(n))}` for large `n`, then monotonicity gives
`F(X)^n <= F(Y)^{n+o(n)}`, hence `F(X)<=F(Y)`. Taking `X=D_2, Y=U_2` and
`F=F_uniform` contradicts `F_uniform(D_2)=2 > 3*2^(-2/3)=F_uniform(U_2)`.
Therefore `D_2` is not asymptotically restricted from `U_2`:
`D_2^{otimes n} ≰ U_2^{otimes (n+o(n))}` for large `n` (`U_2` cannot
asymptotically simulate `D_2`). The opposite asymptotic direction
`U_2^{otimes n} <= D_2^{otimes (n+o(n))}` is not decided by `F_theta`
(`F(U_2)<F(D_2)` is compatible with it); exact restriction is incomparable
(ranks 3 vs 2).

### 3.4 All `D_d` and `U_d` (`d >= 2`): unconditional quantum-functional threshold

With `D_d = sqrt(d-1)|000> + sqrt(2) sum_{j=1}^{d-1}|jjj>` and
`U_d = sum_{j=1}^{d-1}(|0jj>+|j0j>+|jj0>)`:
`D_d = (diag(sqrt(d-1), sqrt(2), ..., sqrt(2)) (x) I (x) I) Y_d` is
GL-equivalent to `Y_d = <d>` (positive diagonal determinant
`(d-1) 2^{d-1} > 0`), so `F_theta(D_d)=F_theta(Y_d)=d` for every spectral
point (in particular uniform `theta`). `U_d = CW_{d-1}` (up to nonzero scalar;
verified coefficient-for-coefficient in Round-17 `cw` lane) is free, so CVZ
Theorem 4.20 + Example 4.22 give at uniform `theta`, `q=d-1`:
`F_uniform(U_d) = (27(d-1)^2/4)^(1/3) = 3((d-1)/2)^(2/3)`.
Comparing cubes, `4 d^3 - 27(d-1)^2 = (d-3)^2(4d-3)` (exact polynomial
identity, coefficient lists verified equal), which is `>=0` for all `d`, zero
exactly at `d=3`, and strictly positive otherwise. Hence

```
F_uniform(D_d) > F_uniform(U_d)   for every integer d>=2 with d != 3,
F_uniform(D_3) = F_uniform(U_3) = 3.
```

The first strict `d` is `d=2` (the pair `D_2,U_2` above). This is the exact
threshold for the CVZ quantum functional and is unconditional; at `d=3` the
two tensors are balanced and all CVZ quantum/support functionals agree. The
separate **Euclidean price** `H_E` uses an unspecified spectral point `F_S`;
whether `F_S` separates `D_d,U_d` below `d=25` remains open (the conditional
ordinary-sum bound only certifies `d>=25`).

### 3.5 Support functionals

`U_2=CW_1` and `U_d=CW_{d-1}` are tight and oblique, so Strassen support
functionals are spectral points on this oblique subfamily; at uniform `theta`
`rho_theta = rho^theta = E_theta` (CVZ Example 4.22 / Theorem 4.20) and their
values are the same `3((d-1)/2)^(2/3)`. The universal separation of
`D_2,U_2`, however, uses the CVZ quantum functional `F_theta`, because `D_2` is
not oblique in the canonical basis (its support `{(0,0,0),(1,1,1)}` is a
chain).

---

## 4. Finite spectral-space realization and admissible geometric-price counterexample

**Construction (Theorem C).** Let `theta=(theta_1,theta_2,theta_3)` with
`theta_i>0`, `sum theta_i=1`, and `e>0`. Let
`K_theta = {p_1,p_2,p_3}` with `d(p_i,p_j)=e(theta_i+theta_j)` (strictly
positive; triangle inequalities hold because `d(i,j)=e(theta_i+theta_j)`).
For a finite placement `x` of a complex tensor `T` into `K_theta`, let `T_x`
be `T` with all legs at each site grouped (tensor product of local spaces;
1-dimensional trivial spaces at empty sites), viewed as a tensor on the
3-site party set. Define

```
H_{theta,e}(T;x) := e * log_2 F_theta(T_x),      H(0;x) = -infinity.
```

**Axiom verification (exact certificates in
`data/results.json -> spectral_space`).**

1. *Metric:* symmetry, positivity and triangle inequalities (strict for
   `theta_i>0`); `delta(K_theta) := H(Delta_K(2)) = e` because
   `F_theta(Delta_3(2)) = 2`.
2. *Binary wire price equals distance:* for the two-party diagonal
   `Delta_{ij}(q)` with trivial third site,
   `E_theta(Delta_{ij}(q)) = (theta_i+theta_j) log2 q` (rank `q`, entropy
   `log2 q` achieved by balancing; rank invariant under GL) so
   `F_theta(Delta_{ij}(q))=q^{theta_i+theta_j}` and
   `H(Delta_{ij}(2))=e(theta_i+theta_j)=d(p_i,p_j)`; for general `q`,
   `H(Delta_{ij}(q))=d(p_i,p_j) log2 q`.
3. *One spectral point per finite `S`:* for `S=K_theta` (`diam>0`),
   `delta(K_theta)=e` and `F_K=F_theta` is a spectral point on 3 parties; for
   a 2-point subset `S={p_i,p_j}`, `delta(S)=d(p_i,p_j)`, and for every
   two-party tensor `X` (with trivial third site),
   `F_theta(X)=rank(X)^{theta_i+theta_j}` (Lemma 4.1 below), so the normalized
   spectral point is exactly `F_S = rank`, a genuine spectral point on 2
   parties (monotone under local restrictions, multiplicative under Kronecker
   product, additive under block direct sum, normalized `rank(Delta_2(q))=q`).
   For a singleton, `delta=0` and `F_theta(vector)=1` (`H=0`).
4. *Normalization on subsets:* `(F_theta restricted to {p_i,p_j})^{1/(theta_i+theta_j)}
   = rank`, so the Round-16 normalization theorem is satisfied explicitly
   without any direct-sum-additivity gap (this is the point that can fail for
   an arbitrary spectral point, and it is checked exactly here).
5. *Trivial slots compatibility:* adding a 1-dimensional factor at a site does
   not change `F_theta` (its marginal entropy is 0); prices are unchanged.
6. *Transport inequality (sample and derived):* moving a `q`-dimensional leg
   between sites `i,j` is bounded by `d(i,j) log2 q`; derived from
   multiplicativity/monotonicity of `F_theta` and verified exactly on the
   diagonal sample (`difference = theta_k log2 q <= (theta_i+theta_k) log2 q`).
7. *Positive scaling equivariance:* replacing `e` by `lambda e` multiplies all
   distances and prices by `lambda`.

**Lemma 4.1 (two-party normalized restriction).** For a two-party tensor `X`
placed on sites `i,j` with weights `theta_i,theta_j` (third site trivial),
`E_theta(X) = (theta_i+theta_j) log2 rank(X)`, so
`F_theta(X)^{1/(theta_i+theta_j)} = rank(X)`. Proof: local invertible maps
preserve the flattening rank; each bipartite marginal has entropy
`<= log2 rank(X)`; `GL x GL` acts transitively on matrices of fixed rank
(bring `X` to `[I_r 0;0 0]`), where both marginals are flat `I_r/r` and entropy
`log2 r`. Exact samples (ranks 1,2 and a `4x2` rank-2 matrix) are recorded.

**Theorem C (unconditional finite-spectral-space counterexample).** With
`theta=(1/3,1/3,1/3)`, `e=1`, the construction above is an admissible
Round-16 spectral-space price on the 3-point metric geometry `K_theta`
(isometric to an equilateral Euclidean triangle of side `2/3`, half-perimeter
`1`; also to the leaf metric of a metric tripod with arms `1/3,1/3,1/3`). For
the placement `x` with one leg of `D_2` and of `U_2` at each of `p_1,p_2,p_3`:

```
B(D_2) = B(U_2) = {1/3, 2/3} on all three labeled cuts,
H(D_2;x) = log2 2 = 1,
H(U_2;x) = log2(3*2^(-2/3)) = log2 3 - 2/3,
H(D_2;x) - H(U_2;x) = 5/3 - log2 3 = (1/3) log2(32/27) > 0.
```

This is an unconditional `B`-matched separation by an admissible spectral-space
price (no unverified preprint). The same construction separates for every
interior `theta` (since `F_theta(D_2)=2 > F_theta(U_2)` strictly for interior
`theta`; for non-uniform interior `theta` an exact value is not needed, only
the compactness strict bound of Proof C, which applies to every interior
`theta` because `(1/2,1/2,1/2) not in Psi(X_W)`).

**Scope / honest blocker (recorded in claims and results).** `K_theta` is a
finite 3-point metric space (discrete, not geodesic). The Round-16 definition of
spectral space admits any metric space, so Theorem C is unconditional in that
axiomatization. If "admissible geometry" is strengthened to require the price
to be defined on all finite placements in a geodesic/CAT(0)/Hilbert continuum
(the geodesic tripod with arms `e theta_i`, or `R^2`), the finite construction
does not establish that extension: it would require assigning compatible
spectral points `F_S` to every finite subset `S` of the continuum. The tripod
shared-label lower bound does not contradict the extension: for arms
`a_i=e theta_i`, Round-16's `D_*(a)=sum a_i - (sum a_i^{-1})^{-1} <= e =
delta(K_theta)` (verified: at uniform `theta`, `D_*=8e/9<e`; in general
`sum theta_i^{-1}>=9` by Cauchy). The existence of a geodesic/continuous
extension of `F_theta`, and the value of the specific Round-16 Euclidean price
`H_E` on `U_2` (only `H_E(D_2)=3/2` on the unit equilateral triangle is known,
from `D_2~_GL<2>` and `H(Delta(q))=W log2 q`), remain open.

---

## 5. Determination theorems

### 5.1 All bipartite tensors (unconditional)

For nonzero matrices `T,S` with the same labeled local dimensions,
`B(T)=B(S)` gives the same Schmidt spectrum (squared singular values). SVD
gives local unitaries `U,V` with `T = (U(x)V)S` up to a nonzero scalar; hence
`T,S` are mutually restrictable by invertible maps, so every spectral point
and every restriction-monotone geometric price agrees. Exact sample:
`M=diag(2,1)` and `M2=U M V^T` with rational orthogonal `U,V` (`det=1`) have
equal normalized charpolys and are LU-equivalent (`determination.bipartite_theorem`).

### 5.2 All 3-qubit tensors: B-fiber determination/separation dichotomy

**Theorem (conditional only on published classification inputs).** Let
`T,S in (C^2)^{otimes 3}` be nonzero with `B(T)=B(S)` (equal one-body spectra
on the three labeled cuts). Then exactly one of:

**(I) Single-class fiber (all prices agree).**
* If both `Det(T)=Det(S)=0` (both in `X_W`), then `T,S` are LU-equivalent by
  SWK Theorem 2 (`mu_W` separates `K`-orbits inside
  `X_W={Det=0}`), so every spectral point and every geometric price agrees.
* If both `Det(T)!=0` and `Det(S)!=0` (both in the GHZ SLOCC class, which is a
  single GL orbit, tensor rank 2), then `T,S` are GL/SLOCC-equivalent, so all
  spectral points and geometric prices agree by mutual restriction.
* If some one-party marginal has rank `<=1` (necessarily both, since `B` fixes
  the spectra and hence the ranks), then `Det=0` and the state factors across a
  bipartition; `B` determines the remaining bipartite Schmidt spectrum, so
  `T,S` are LU-equivalent. Exact sample
  `|0>_A (x) (|00>+2|11>)` vs `|1>_A (x) (|00>+2|11>)` (ranks `(1,2,2)`,
  equal `B`, mapped by local `X` on party A).

**(II) Mixed fiber (separation).** Otherwise all one-party marginals have
rank 2 and `T,S` lie in different full-local-rank SLOCC classes: one is
GHZ-class (`Det!=0`, tensor rank 2) and the other W-class (`Det=0`, tensor rank
3). Then they are restriction-incomparable (equal full flattening ranks force
invertible local maps; `Det` forbids GL-equivalence), and for every interior
`theta` the CVZ quantum functional satisfies the exact uniform separation
`F_theta(GHZ-class)=2 > 3*2^(-2/3)=F_theta(W-class)`. The exact pair
`D_2,U_2` realizes the shared profile `{1/3,2/3}` in this mixed fiber; the
meta-fiber is the intersection of the GHZ-class B-image with
`Psi(X_W)`.

**SWK coordinates of the exact mixed profile.** `p_i =` minimal eigenvalue
`= 1/3` (`p=(1/3,1/3,1/3)`). This point satisfies the full Kirwan polytope
inequalities strictly (`1/3 < 2/3`, `1/3 < 1/2`), and lies on the boundary face
`p_1+p_2+p_3=1` of `Psi(X_W)=conv{0,(0,1/2,1/2),(1/2,0,1/2),(1/2,1/2,0)}` with
barycentric coordinates `(1/3,1/3,1/3,0)`; SWK Theorem 2 gives the unique
`K`-orbit in `X_W` (the W orbit), while the GHZ class inside this fiber is a
positive-dimensional family of LU orbits but a single GL orbit. All coordinates
and barycentric reconstructions are verified exactly.

**Inputs and status.** SWK arXiv:1207.3849v3 (J. Phys. A 46 (2013) 055304)
Sec. 2.1 six SLOCC orbits, Sec. 2.2 `X_W={Det=0}`, Theorem 2 (and Proposition
1 / Fact 6 for the polytope); Dür–Vidal–Cirac PRA 62 (2000) 062314 (GHZ/W
classes); Acín et al. PRL 85 (2000) 1560 (normal form, balanced case);
CVZ Cor. 3.31 (quantum functionals are universal spectral points). The
dichotomy itself is a consequence of these published statements plus exact
3-qubit linear algebra; no unverified preprint is used. Strongest objection:
the classification inputs are cited literature rather than re-proved here; if
one refuses them, only the explicit `D_2,U_2` separation and the elementary
samples remain unconditional.

### 5.3 Related determination classes (reconciled, not re-proved)

* Balanced 3-qubit tensors are all LU-equivalent to `GHZ_3` (Acin normal form;
  `balanced` lane claim 05) → `B` determines every price there.
* Qubit stabilizer tensors: `B` equality iff LC-equivalent ⇒ LU ⇒ all
  restriction-monotone prices agree (`stabilizer` lane Theorem 3, conditional
  on Van den Nest–Dehaene–De Moor 2004 and Bouchet 1991/1993).
* Shared-label products: `B` determines exactly the cut-span additive prices
  and leaves a `2^{n-1}-n`-dimensional undetermined quotient (`functionals`
  lane claim 04/05); at `n=3` existence of a non-cut universal spectral point
  is equivalent to `omega>2` (`functionals` lane claim 13/`balanced` claim 11);
  no unconditional determination for all shared-label products.

---

## 6. Elementary spectral points on the other B-matched families

**`Delta_3, U_3, A_3` (three qutrits, balanced).** Exact one-body Grams are
`I_3` for `Delta_3` (`norm^2=3`, scalar 1) and `2 I_3` for `U_3` and `A_3`
(`norm^2=6`, scalar 2); normalized marginals are all `I_3/3`, so
`B(Delta_3)=B(U_3)=B(A_3)` (all cuts flat `1/3`, rank 3). For every
`theta in P_s`, `F_theta = 3` (rank 3, entropy `log2 3` achieved at identity;
upper bound by rank invariance); the same for the oblique support functional
(`A_3` support is an antichain). All flattening ranks are 3. Exact ranks are
`3, 4` (`rank_C`), `5` (`balanced`/`cw` lanes), but tensor rank is not a
spectral point (not multiplicative), so no spectral-point separation follows;
no known universal spectral point separates them (open).

**`Delta_4, M_2` (3 parties, local dim 4, balanced).** `Delta_4` one-body Gram
`I_4`, `M_2` one-body Gram `2 I_4` (`norm^2=8`), normalized `I_4/4`; all three
flattening ranks 4; `B` equal. Every `F_theta=4` and every support functional
is 4 (`balanced` lane claim 07/11). A universal spectral point `F` with
`F(M_2)!=F(Delta_4)` exists iff `omega>2` (using `Q_tilde(M_2)=4`,
`R_tilde(M_2)=2^omega`, `F(Delta_4)=4`; `omega` symbolic, no unverified
`9/4` used). Open.

**`D_4, Q_8` (4-party group tensors, local dim 8).** Exact group tables
verified (associativity/identity/inverses, 8 elements); support size 512; for
every group of order 8 each one-party marginal entry is
`|{g_1g_2g_3 = g_0^{-1}}| = 64`, so the one-body Gram is `64 I_8` and the
normalized marginals are `I_8/8` (balanced). Hence all CVZ one-party quantum
functionals equal 8 for both. All 14 labeled cuts are isospectral (`isospectral`
lane claim 04: `1|3` and aligned `2|2` flat `1/8` rank 8, crossing `2|2` rank
20). Tensor ranks lie in `[11,36]` conditional (`isospectral` lane claim 07).
No elementary spectral point separates them; open.

**`OA/AME(4,4)` phase pair `T_+, T_-`.** Explicit GF(4) orthogonal array
`(i,j,i+j,i+omega j)` (all six column pairs bijective; verified) gives support
16; `T_+` all `+1`, `T_-` phase `-1` on row `(0,0,0,0)`. Direct exact
flattenings show all 14 labeled cuts are flat for both, with ranks 4 on `1|3`
and `3|1` cuts and 16 on all `2|2` cuts; `B(T_+)=B(T_-)` and both are balanced
(`4 I_4`, normalized `I_4/4`). Both have `F_theta=4` for all `theta`. The
degree-4 LU invariant separates them (`isospectral` lane claim 10: 256 vs 208),
so they are not LU-equivalent, but no elementary spectral point/geometric price
separation is established; open.

---

## 7. Honest negatives, blockers, next blocker decision

* **Continuum / Euclidean-price gap.** Theorem C is a genuine admissible
  spectral-space price on a finite 3-point metric geometry. It does **not**
  prove a separation for the specific Round-16 Euclidean price `H_E` (whose
  spectral point `F_S` is unspecified) nor for a geodesic/CAT(0)/Hilbert
  continuum geometry requiring prices on all finite placements. The geodesic
  tripod with arms `e theta_i` has the same leaf distances and its tropical
  lower bound is compatible (`D_*<=e`); extending `F_theta` to the continuum is
  the precise next blocker.
* **Euclidean `H_E` on `U_2`.** Only `H_E(D_2)=3/2` on the unit equilateral
  triangle is known (diagonal `D_2~_GL<2>`, `W=3/2`). The conditional wire bound
  gives only `H_E(U_2)<=(3/2)log2 3`, which does not separate; whether the
  Round-16 Euclidean spectral point coincides with (or is dominated by)
  `F_theta` is open.
* **Balanced tripartite `d>=3`.** All CVZ quantum/support functionals and
  flattening ranks are constant on the balanced class; a non-quantum spectral
  point is required. `Delta_4` vs `M_2` is equivalent to `omega>2`.
* **Three-qubit classification assumptions.** The dichotomy uses published
  SLOCC classification and SWK Theorem 2; only the explicit pair and the
  degenerate/GHZ sample certificates are self-contained.
* **Asymptotic direction.** `F_theta` forbids `D_2^{otimes n} <= U_2^{otimes
  (n+o(n))}` (W cannot asymptotically simulate GHZ) but does not decide
  `U_2^{otimes n} <= D_2^{otimes (n+o(n))}`.
* **Next decisive experiments.** (i) Extend the finite spectral-space price to
  a geodesic tripod or prove an obstruction; (ii) determine whether the
  Round-16 Euclidean `F_S` can be chosen as a convex combination of CVZ
  quantum functionals or whether `H_E(U_2)` can be computed/bounded below
  `3/2`; (iii) find a non-quantum universal spectral point (or prove none)
  separating the balanced `d>=3` and 4-party families; (iv) classify all mixed
  3-qubit B-fibers; (v) explore 3-qutrit non-balanced B-matched pairs.

---

## 8. Sources, status, novelty

Established literature (used with exact versions/theorem numbers):

* M. Christandl, P. Vrana, J. Zuiddam, *Universal points in the asymptotic
  spectrum of tensors*, arXiv:1709.07851v3 (2018-05-26), J. Amer. Math. Soc.
  36(1) (2023) 31–79, DOI 10.1090/jams/996. Used: Def. 3.3/3.15/3.16
  (quantum functionals), Thm 3.5/3.19/3.30, Cor. 3.31 (universal spectral
  point for `theta in P_s(B)`), Thm 4.20 (free tensors), Ex. 4.8 (`D_{(k-1,1)}`
  W state), Ex. 4.22 (`CW_q` free; uniform value `(2/3)log2 q + h(1/3)`,
  `CW_1` = W, uniform value `h(1/3)`). Appendix `P_s(B)` = distributions on
  one-party bipartitions.
* A. Sawicki, M. Walter, M. Kuś, *When is a pure state of three qubits
  determined by its single-particle reduced density matrices?*,
  arXiv:1207.3849v3 (2012-12-21), J. Phys. A 46 (2013) 055304, DOI
  10.1088/1751-8113/46/5/055304. Used: six SLOCC orbits (Sec. 2.1); Fact 6
  (polygonal inequalities); Prop. 1 (`Psi(X_W)` tetrahedron); Sec. 2.2
  `X_W={Det=0}`; Thm 2 (`mu_W` separates `K`-orbits in `X_W`); Thm 1/Cor. 1
  (interior 2-parameter family).
* W. Dür, G. Vidal, J. I. Cirac, *Three qubits can be entangled in two
  inequivalent ways*, Phys. Rev. A 62 (2000) 062314, DOI
  10.1103/PhysRevA.62.062314, arXiv:quant-ph/0005115 (GHZ/W classes).
* A. Acín, A. Andrianov, L. Costa, E. Jané, J. I. Latorre, R. Tarrach,
  *Generalized Schmidt Decomposition and Classification of Three-Quantum-Bit
  States*, Phys. Rev. Lett. 85 (2000) 1560–1563, DOI
  10.1103/PhysRevLett.85.1560, arXiv:quant-ph/0003050 (normal form; balanced
  case `GHZ_3`).
* V. Strassen, support functionals / asymptotic spectrum (CVZ Sec. 2; Strassen
  1991, DOI 10.1515/crll.1991.413.127); Round-16 `spectral space` definition
  (`experiments/round16_tensor_foundations/notes.md` Sec. 1.1); Round-17
  `balanced` claim 11 and `functionals` claims 04/13 (reconciled).

**Status of items in this lane.** *Proved/independently reproduced:* exact
Grams/charpolys and `B` equality; ranks 2 vs 3 and slice-space proof;
hyperdeterminant values and scaling law samples; `D_2 ~_GL <2>`; exact quantum
functional values and comparisons (both via CVZ Ex. 4.22 and via SWK Prop. 1 +
CVZ Thm 3.30 + Jensen); entanglement polytope equivalence; compactness strict
bound; spectral-space axiom verification; finite spectral-space counterexample;
`D_d/U_d` all-`d` threshold for `F_uniform`; bipartite determination; 3-qubit
dichotomy (conditional on cited classification); SWK coordinates; OA/group/
balanced family computations; tripod compatibility `D_*<=e`. *Open/
conjectural:* continuum/geodesic realization; Euclidean `H_E(U_2)` value and
Euclidean-price separation for `2<=d<=24`; balanced `d>=3` non-quantum
separator; `omega>2` equivalence; exact ranks of `D_4/Q_8`; asymptotic
direction `U_2 <=_asy D_2`.

**Novelty (honest).** Every building block (CVZ quantum functionals and their
values, SWK polytope/classification, SLOCC classes, `D_d/U_d` Gram identities,
B-matched pair `weighted GHZ/W`) is published or prior repo work. This lane's
narrow contributions are: (i) packaging the exact unconditional `F_theta`
separation of `D_2/U_2` (and all `D_d/U_d`, `d!=3`) with exact certificates
and two independent proofs (CVZ free-tensor and SWK polytope + Jensen);
(ii) the explicit finite 3-point spectral-space realization (including the
exact pair-restriction normalization to `rank`, resolving the `F^{1/e}`
additivity caveat in this case) yielding an unconditional counterexample under
the Round-16 spectral-space definition; (iii) the all-3-qubit B-fiber
determination/separation dichotomy and its SWK coordinates; (iv) Level-II
asymptotic-spectrum obstruction; (v) exact negative/equality audit for the
balanced/group/OA families and the precise continuum blocker. No broad novelty
claim is made.

---

## 9. Reproduction and test coverage

```bash
python3 -m experiments.round17_uncond.run_all
python3 -m pytest -q tests/test_round17_uncond.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic canonical `data/results.json` and
`manifest.json` (SHA-256 of results and of every owned source file, including
`notes.md`, `claims.tsv` and `tests/test_round17_uncond.py`). The test suite
checks schema, hashes, determinism, no-float/no-sibling-import hygiene, claim
ledger format, and every exact certificate above. Bounded computations are
certificates/samples only; unbounded statements are symbolic or cite named
published theorems.
