# Round-16 lane A4 — arithmetic tensor geometry and simultaneous adelic comparison

Owner: `round16-arithmetic-geom` (Stage A, dedicated understanding phase).
Owned paths: `experiments/round16_arithmetic_geom/`, `tests/test_round16_arithmetic_geom.py`.

This lane reconstructs the arithmetic tensor-geometry and simultaneous
adelic-comparison preprints from their released LaTeX sources, separates the
exact arithmetic foundations from the unverified analytic/spectral machinery,
and tests whether mixed approximation or adelic phenomena are forced by
Boolean/ECA computation. All computations in `core.py` are exact
(integers, `fractions.Fraction`, modular arithmetic over `F_p`, and explicit
complex rationals). No floating point is used.

Labels follow the Round-16 convention: `proved`, `independently reproduced`,
`numerically supported`, `conjectural`, `refuted`. Claims about the content of
the preprints below are direct source reconstruction, not independent proof
validation of those preprints.

---

## 0. Source provenance and verification status

Retrieved 2026-12-23 from the OpenAI math release repository (`main` branch);
full LaTeX sources were accessible, so no abstract-only reconstruction was
needed.

| Source | URL | SHA-256 | Bytes |
|---|---|---|---:|
| OpenAI, *Arithmetic tensor geometry* (Dec 11, 2026) `build/main.tex` | `raw.githubusercontent.com/openai/math/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex` | `e2535996d9b9d318fd527f56fff8e0480a20027220c37a196bc02f98a44dee23` | 428909 |
| OpenAI, *Simultaneous adelic comparison and arithmetic tensor geometry* (Dec 14, 2026) `build/main.tex` | `raw.githubusercontent.com/openai/math/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex` | `78ff160248ae96732f1a6a4c3867ff9fd77dc1ef1d1c607d367c2d4595332d98` | 571409 |
| OpenAI, *Adelic comparison for tensors and Hodge filtrations* (Dec 11, 2026) `build/main.tex` (antecedent) | `raw.githubusercontent.com/openai/math/main/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex` | `d64a5cd89ef50873c2619a3e85d5bc05fe3cc1f5b1ad7ab1a95e39b751949f9c` | 864284 |
| Lean scope 382 | `raw.githubusercontent.com/openai/math/main/lean/docs/382.md` | — | 7353 |
| Lean scope 385 | `raw.githubusercontent.com/openai/math/main/lean/docs/385.md` | — | 1968 |

Theorem numbers quoted below are the compiled numbers obtained by tracking the
source environment counters in the LaTeX files. This matches the cross-citations
inside the Dec-14 paper for Arithmetic Theorems `8.1`, `16.4`, `A.1`, `B.1`.
One bibliographic mismatch is recorded: the Dec-14 paper cites `[Adelic, Theorem A.1]`
for the comparison laws over totally imaginary number fields, while the Dec-11
`Adelic comparison for tensors and Hodge filtrations` source labels that result
as `Theorem 1.1` (`thm:Aprices`). The mathematical content is the same
comparison theorem; the citation label discrepancy is preserved rather than
silently normalised.

Formalization/validation status (source-audited):

- `lean/docs/382.md` states that the Comparator statements **do not cover**
  the papers' general tensor bounds or the adelic comparison of Hodge
  filtrations.
- `lean/docs/385.md` states that the formalization **does not cover the main
  results** of the simultaneous adelic comparison paper (only Beal/Fermat
  results are covered).
- No independent proof verification of either main tensor theorem was found in
  this lane. The arithmetic paper's proof depends on the earlier OpenAI
  Euclidean-geometry results (e.g. Theorems 1.1 and 5.3 there), and Part III
  (modular spectral flats) is a long contradiction/compression argument that
  this lane reconstructs but does not validate step by step.
- Consequently all statements of the preprints are reported as
  **reconstructed preprint claims**, with our own exact finite consequences
  checked separately and labelled exact.

---

## 1. Reconstruction: *Arithmetic tensor geometry* (Dec 11, 2026)

### 1.1 Objects and definitions

- **Placed tensor, format.** A tensor has one finite-dimensional vector space
  at each point of a finite set `S` of points in a plane (`R^2` in the
  arithmetic paper), with specified bases. Legs at one point are grouped, and
  the local map at a point may act on all legs there jointly.
- **Restriction and direct sum on `S`.** `X <= Y` iff a product of linear maps,
  one at each point, sends `Y` to `X` (`Def. 1.1` of the Dec-14 paper gives the
  same definition with integrality variants). The direct sum on `S` uses
  disjoint blocks at *every* point of `S`; importantly, contracting two legs at
  one point is allowed only when the legs are at the same point.
- **Shared label / wire.** For nonempty `I` and `d >= 1`,
  `D_I(d) = sum_{j=1}^d tensor_{x in I} e_j`.
  For `|I|=2` it is called a *wire*. A product of shared indices is
  `Y = tensor_nu D_{I_nu}(d_nu)`.
- **Half-perimeter / mean width.** `Delta(I)` is half the perimeter of the
  convex hull of `I` (length of a segment for two points, zero for a point).
  The arithmetic paper states the equivalent Gaussian form
  `Delta(I) = sqrt(2 pi) E max_{x in I} g.x` for a standard planar Gaussian
  `g`; the Dec-14 paper writes
  `W(S) = (1/2) int_0^{2pi} h_S(n) d theta`, `h_S(n) = max_{x in S} n.x`,
  which equals half the perimeter (a segment counted twice). For a pair,
  `Delta = W` is the Euclidean distance; for three points it is the half
  perimeter `(d12+d23+d31)/2`.
- **Weighted wire length.** `w(Y) = sum_nu Delta(I_nu) log d_nu`.
- **Geometric tensor functional.** A compatible family of ordinary spectral
  functionals `H` on complex tensors at finite planar sets with a fixed
  placement, homogeneous of degree one under positive dilation, and satisfying
  `H(D_I(d)) = Delta(I) log d` for every shared label. The arithmetic paper
  defines `P` as the pointwise supremum over all such complex systems on the
  whole plane and shows `P(Y) = w(Y)` on products of shared labels.

### 1.2 The two-error theorem (`Theorem 1.1`, `thm:geometric-cost`)

**Statement (reconstructed).** There exist compatible ordinary spectral
functionals `H` on complex tensors at every nonempty finite planar `S` with
`H(D_I(d)) = Delta(I) log d`. For `Delta(S) > 0`, `H(T) = Delta(S) log phi_S(T)`
on `S`, where `phi_S` is nonnegative, equals `1` on nonzero simple tensors and
`0` on zero, is monotone under tensor restrictions, multiplicative under
tensor products, additive on direct sums using separate blocks at every point,
and unchanged by adjoining/deleting trivial factors; compatibly,
`phi_S(V tensor 1_{S\I}) = phi_I(V)^{Delta(I)/Delta(S)}`. Let `P = P_2` be
the pointwise supremum over all complex systems.

For a product `Y` of shared indices on `S`, if `Y = Z + G + L` entrywise with
`Z in 2^{-b} Z`, `G in 2^q Z` (`b >= 0`, `q >= 1`), and
`alpha = log(1 + 3 ||L||_F / ||Y||_F)`, `beta = b/(b+q)`, then whenever
`alpha + beta < 1`:

```
(1 - alpha - beta) (P(Y) - P(Z))
    <= (alpha + beta) diam(S) log D_Y + Delta(S) log 3,
```

where `D_Y` counts all entries of `Y` including zeros. Equivalently, storing
`b` denominator bits and `q` congruence bits with `b/q -> 0` forces a
per-copy lower bound `liminf P(Z_n)/n >= w(Y)` if `||L_n||_F/||Y||_F^n -> 0`.

**Corollary 1.2 (`cor:no-saving`).** If `Z_n` is a sum of `2^{o(n)}` tensor
restrictions of products of wires, some wire product has weighted wire length
at least `n w(Y) - o(n)`. For `n` bits shared among the vertices of a unit
equilateral triangle this is `3n/2 - o(n)` bits.

**Interpretation of the two errors.** `b` controls binary fractional places;
`q` controls divisibility of the "high" error `G`. `L` is an `l2` small
residual; `G` may be arbitrarily large. The proof needs both separately because
a field trace produces an integer divisible by a high power of two while the
archimedean approximation corrections contribute small norms.

### 1.3 Proof construction: cut ranks and where they stop (`Section 2`)

**Theorem 2.1 (`thm:robust-cut-rank`).** For a product `Y` of shared labels,
flattening across a cut has rank `r = product` of crossing label dimensions.
If `Y = Z + G + E` with `Z in 2^{-b}Z`, `G in 2^q Z`, and
`||E||_F <= epsilon ||Y||_F` (`0 <= epsilon < 1`), then the flattening rank `R`
of `Z` satisfies

```
R >= (1 - epsilon^2) r *
       (q - log_2(1 + epsilon / sqrt(1 - epsilon^2))) / (q + b).
```

Proof mechanics reconstructed:

1. The flattening of `Y` is an all-ones block matrix tensored with an identity
   block `I_r` (after zero-row/column deletion), with `r` identity blocks.
2. Averaging the squared norm over blocks gives one identity block whose error
   restriction `E_0` has `||E_0||_F^2 <= epsilon^2 r`. Writing
   `B = Z_0 + G_0 = I_r - E_0`, the kernel of `B` gives
   `s = rank(B) >= (1 - epsilon^2) r`.
3. Let `D` be a nonzero `s x s` minor of `B`, and let `R = rank(Z_0)`.
   Expand `D` multilinearly into rows from `Z_0` and `G_0`: terms using more
   than `R` rows from `Z_0` vanish; every remaining term is an integer multiple
   of `2^{q(s-j)-bj}`. Hence `|D| >= 2^{q(s-R)-bR}`.
4. Singular-value/root-mean-square upper bound:
   `|D| <= (1 + epsilon sqrt(r/s))^s`.
5. Compare and substitute `s >= (1-epsilon^2) r`.

The cut-rank integral over a Gaussian direction equals `w(Y)`. This is a
spatial interpretation: integrate the base-two log flattening rank over
threshold cuts with the normalised Gaussian average; each shared index on `I`
contributes the projection width `max g.x - min g.x`, whose expectation is
`Delta(I)`. For three points, the projected range is half the sum of the three
pairwise absolute differences, giving half the perimeter.

**Exact obstruction to using the cut integral for a trace.** The log rank of a
sum is at most `1 + max(log ranks)` pointwise, but the maximiser can depend on
the cut. Integrating the pointwise max need not be the max of the integrals.
The paper's example: points `0,1,2` on a line, a size-`d` label joining the
first two and one joining the last two each have integral `log_2 d`; their
direct sum has rank `d+1` on each of the two crossing intervals, giving
`2 log_2(d+1) > log_2 d + 2`. This is why the trace bound needs a functional
that is additive before taking logarithms (the spectral-point direct-sum rule),
not merely the cut integral.

### 1.4 Modular comparison, spectral flats, and the two-error bound

- **Modular preorder `X <=_M Y` (`Definition 5.1`).** For dyadic tensors `X,Y`
  on the same finite set, for every `epsilon > 0` and integer `c`, all
  sufficiently large `n` admit a restriction `P_n` of at most `2^{epsilon n}`
  direct copies of `Y^n` with
  `X^n = P_n + G_n + L_n`, `(G_n)_i in 2^{cn} Z`, `|(L_n)_i| <= 2^{-cn}`,
  and dyadic map entries of height `O_{X,Y,c,epsilon}(n)`.
  Lemma 5.2 establishes semiring preorder and flattening-rank monotonicity.
- **Modular spectral spaces/flats (`Proposition 5.7`, `Theorem 5.8`).**
  Every finite modular spectral space embeds into a complete geodesic CAT(0)
  modular spectral space; a modular line exists; absence of a modular
  `(k+1)`-flat would uniformly separate unit-cube corner distance matrices.
  Existence of modular `d`-flats for every `d` is proved by contradiction:
  assume `k+1` is the first missing dimension, derive a two-error wire lower
  bound in a `k`-flat (`Sections 6-8`), then use cube exclusion to compress
  contractions and route permutations (`Sections 9-14`) to violate that bound.
  **This compression/induction part is reconstructed as a proof architecture
  only; this lane does not verify it.**
- **Corollary 5.9.** Existence of compatible modular spectral functionals on
  every real Hilbert space, depending only on the labelled leg distances,
  jointly convex and positively homogeneous, with wire value equal to Euclidean
  length.
- **Theorem 6.1 (`modular:thm:diagonals`).** High-precision lower bound:
  if `Y_m` has `O(m)` bits and value `w_m`, `A_m` has spectral bound `c_m`,
  and `||Y_m - A_m||_inf = 2^{-omega(m)}`, then `c_m >= w_m - o(m)`.
  In the lattice-error form `Y_m = A_m + P_m + N_m` with
  `P_m in D^{ceil(lambda_m m)} Z`, `||N_m||_inf <= D^{-lambda_m m}`, and
  denominator exponent `h_m`, one obtains
  `c_m + Delta(S) log_2(2 + h_m) >= w_m - o(m)`.
  The paper's illustrative example `J = 2^m`, `L = D^{m^2}`,
  `A_{ij} = L^{i-j}` exhibits a rank-one matrix with small `L`-error and
  denominator exponent `h_m = m^2(J-1)`, showing the logarithmic denominator
  term alone can supply the leading lower bound.
- **Theorem 8.1 (`modular:thm:modular-hyper`).** Main finite-dimensional
  two-error bound. If a modular spectral `k`-flat exists, `Y = Z + L + G`
  with `Z in D^{-B} Z`, `G in D^Q Z`, and
  `epsilon = ||L||_F/||Y||_F`, `alpha = log_2(1+3 epsilon)`,
  `beta = B/(B+Q)`, `theta = 1-alpha-beta > 0`, then

  ```
  theta (w - P_k(Z)) <= alpha K_L + beta K_G
                          + Delta(S) h(theta, alpha, beta),
  ```

  with `K_A = max(0, P_k(A) - w)` and binary Shannon entropy
  `h(theta, alpha, beta)`. A geometric upper bound for `K_L, K_G` is
  `chi = min_o sum_nu (log_2 q_nu) sum_{x in P_nu} ||x-o|| - w`.
  In particular `P_k(Z) >= w` for every integer `Z` congruent to `Y` mod 2.
  The proof uses auxiliary wire *probes* to test bounds on all nonexpansive
  images and pointed ultralimits, then expands the error in the lattice box.
- **Theorem 8.3 (`modular:thm:hyperedge`).** Correlation version: for
  `X` in the same format as `Y` with absolute Frobenius cosine
  `gamma = |<X,Y>|/(||X||_F||Y||_F) > 0`,
  `P_k(X) + Delta(S) log_2(gamma^{-2}) >= w(Y)`.
  The construction averages over independent alphabet permutations and
  diagonal sign matrices (first `|P_nu|-1` legs random signs, last leg product
  of signs); the average is the orthogonal projection onto the line spanned by
  `Y`. Then tensor powers and variance reduction (`~ gamma^{-2b}` samples)
  replace norm closeness by average closeness. Corollary 8.4 packages one
  probability measure over spectral functionals for all finite tests.
- **Corollary 8.5 (`modular:cor:coordinate-barrier`).** For binary wires
  joining opposite coordinate terminals, denominator `B` with
  `log_2(B+1) = o(E)` gives `P_k(Z) >= 2E - O_k(1 + log_2(1+B/E))`;
  the entropy coefficient cannot be replaced by `log_2 3` without losing the
  sharper bound.

### 1.5 Arithmetic transfer (`Section 16`)

- **Definition 16.1 (polynomial certificate).** `V` is represented as
  `Phi(z)` for a polynomial tensor `Phi` over `Z`; a bound `u` on `P(Phi(z'))`
  holds for **every** complex assignment `z'`; degrees, coefficient `l1` norms,
  and assigned parameter sizes are polynomial/superpolynomial controlled as
  specified.
- **Lemma 16.3 (modular obstruction).** Codifies the forbidden decomposition
  `X^{t} = Z + G + L` with `G in 2^q Z`, `||L||_F = J^{-omega(1)}`,
  `Z` a sum of `m` products with `log m <= t g/100 + poly + O(log t)` and
  sum of certificate bounds at most `t(w - g/2)`.
- **Theorem 16.4 (Archimedean transfer).** Under size/precision bounds
  (`1/poly <= g = o(1)`, `P <= H <= 2^{poly}`), no sequence of tensors `T`
  over a number field `K` can simultaneously have: (i) certificate bound
  `w+1` at every embedding; (ii) `||iota(T) - X||_F <= 2^{-P^{1/5}}` at one
  special embedding; (iii) approximations to `Q` bits by bound-`w-g`
  certificates at archimedean places of total weight `rho>0`, with
  `rho Q >= H/g^4`. A congruence variant replaces (ii) by an integer tensor
  `Y` with `Y == X mod 2^q`, `||Y||_F <= 2^{H_0}`, and
  `||iota(T) - Y||_F <= 2^{-H_0/g^4}`.
- **Theorem 16.7 (`thm:A3`, transfer through a finite prime).** Under
  superpolynomial `Q/P`, no sequence `T` can have: (i) closeness `2^{-P^{1/5}}`
  to `X` at a special embedding; (ii) a set `Sigma` of places above a fixed
  `p` of weight `>= 1/poly` with `||T - F_v(theta_v)||_v <= 2^{-Q}` for
  polynomial tensors `F_v` of degree `<= P`; (iii) on every complex embedding
  and a subset of at least half the base measure, polynomial evaluations
  approximable to `Q J^C` bits by bound-`w-g` certificates.
- **Corollary 16.9 (`cor:line-transfer`)** makes the same statements using
  only a modular spectral line. Corollary 16.8 (`cor:finite-cut-transfer`)
  replaces the flat supremum by a single flattening rank via Theorem 2.1.
- **Proof construction (reconstructed).** Take the field trace of `xi T^t`,
  choosing `xi in K` by a covering lemma so that: finite places outside the
  selected set preserve divisibility by `2^q`; selected finite places allow a
  large multiplier to absorb local polynomial approximations; the special
  archimedean place preserves the contribution (multiplier near `1/e_iota`);
  other archimedean places have tiny radius to suppress contributions. Expand
  the powered polynomial family in a fixed monomial basis modulo the chart
  equation, lift scalar coefficients to `K`, correct the trace to make it
  divisible by `2^q`, and recover the coefficient tensors at other complex
  sheets by interpolation on a positive-measure subset (Lemma 16.6:
  `O((D+1) log((D+2)/lambda))` multiplier growth). The resulting decomposition
  is forbidden by Lemma 16.3 as `t = ceil(J^B)` and `B` vary.

### 1.6 What our lane checked exactly for this source

All exact checks are listed in `data/results.json` (`checks`); key items:

- Planar mean width exact values: segment `1`, collinear `0,1,2` gives `2`,
  right triangle `3-4-5` gives `6`, unit equilateral triangle gives `3/2`
  (by the exact three-distance half-perimeter formula; the Gaussian integral
  identity itself is cited from the source).
- Coppersmith-Winograd example (`Section 1`): for `d=2..8`, `Y=D_S(d)` and `U`
  both have exact flattening rank `d` across all three cuts; `U` is exactly the
  sum of three fixed-vector wires of dimension `d-1`; the exact comparison
  `w(Y) > log_2(d-1) + (3/2) log_2 3` against the wire upper bound is equivalent to
  `d^3 > 27(d-1)^2`, first true at `d=25` and matched through `d=64`. This is
  the upper-bound-certificate inequality threshold only; it does not prove
  `P(U)` equals the wire upper bound, and the actual tensor-price separation
  threshold for `2 <= d <= 24` (including `d=3`) is open (`results.json`
  `coppersmith_winograd.actual_price_threshold_status = "open"`).
- Group-averaging projection identity of Theorem 8.3 checked exactly for
  `d=2` over `Q`: 32 group elements on a single support, exact average equals
  `<X,Y>/<Y,Y> * Y` for a deterministic test tensor.
- Theorem 6.1 example checked exactly for `m=1..4`: rank-one `A_{ij}=L^{i-j}`,
  diagonal identity, divisibility below diagonal, magnitude above diagonal,
  `h_m = m^2(J-1)`, and `2 + h_m >= 2^m`.
- Divisibility bound of Theorem 2.1 checked on an explicit dyadic/decomposable
  block: `det = 2` and lower bound `2^{q(s-R)-bR} = 2`; plus the `R=0` case
  `det(2^q M) = 2^{q s} det M`.

---

## 2. Reconstruction: *Simultaneous adelic comparison and arithmetic tensor geometry* (Dec 14, 2026)

### 2.1 Definitions (`Section 1`)

- **Placed tensor over a valued field `k`.** Finite array with each leg
  assigned to a point of `R^2`; format specifies points and positive
  dimensions. Grouping, leg permutation, and insertion/removal of
  one-dimensional legs are allowed.
- **Valuation.** `k` carries a real additive nonarchimedean valuation `val`,
  possibly trivial, with `val(0) = +infinity`. Integral means nonnegative
  valuation locally.
- **Definition 1.1 (restriction and direct sum on `S`).** A restriction is
  `(tensor_{x in S} f_x) T`; it is integral if all map entries are integral.
  A map at a point acts at only that point. Direct sum on `S` uses disjoint
  blocks at every point of `S`.
- **Normalized mean width.** `W(S) = (1/2) int_0^{2pi} h_S(n) d theta`,
  `h_S(n) = max_{x in S} n.x`; equals half the convex-hull perimeter (segment
  counted twice). `soft_w(a_1,...,a_m) = w log sum_j exp(a_j/w)`,
  `soft_0 = max`.
- **Definition 1.2 (tensor functional).** `Pi` assigns a real value to every
  nonzero placed tensor and `-infinity` to zero, obeying:
  1. values add under tensor products and `Pi(c) = -val(c)` for scalars;
  2. an integral map at a point cannot increase the value;
  3. a direct sum on `S` has value `soft_{W(S)}` of the summand values.
- **Local functional at `v` of scale `lambda`.** Uses valuation
  `-lambda log |.|_v` (with `|p|_v = p^{-1}`), and scalar value
  `lambda log |c|_v`. A geometric functional uses trivial valuation and is
  homogeneous of degree one under positive dilation.
- **Weights and height.** For a number field `K`,
  `n_v = [K_v : Q_{v0}]/[K:Q]` including infinity;
  `h_infinity(T) = (1/[K:Q]) sum_{sigma: K->C} log ||sigma T||_F`.
- **Scale change (equation 1.3).** `P_lambda(T;x) = lambda P_1(T; x/lambda)`.

### 2.2 Main theorem (`Theorem 1.3`, `thm:A3`)

**Statement (reconstructed).** There is a geometric tensor functional `H`
over `Qbar` and, for every prime `p`, a Borel probability law on pairs
`(v, P_1)` of a place `v | p` of `Qbar` and a scale-one local tensor functional.
On every number field `K`, the induced place has distribution `(n_w)_{w|p}`.
For every pair in the support, formula (1.3) gives a scale-`lambda` local
functional continuous in `lambda`, and for every nonzero integral placed tensor
`T` and every `lambda > 0`:

```
P_lambda(T) <= H(T),
sum_p E_{lambda,p}[ H(T) - P_lambda(T) ] <= lambda * h_infinity(T).
```

The first inequality holds on the entire support at each prime, simultaneously
for all `T` and `lambda`.

- **Opening matrix example.** For an integer matrix with nonzero Smith factors
  `d_1,...,d_q`, placing the two indices at distance one gives `H(T) = log q`
  and, at a finite place above `p`, `P_lambda(T) = log sum_{j=1}^q |d_j|_p^lambda`.
  The theorem's inequality becomes exactly

  ```
  sum_p log( q / sum_j |d_j|_p^lambda ) <= lambda log ||T||_F.
  ```

  For a scalar (`q=1`) this is the product formula. For `diag(1, p^m)` the loss
  at `p` is `log(2/(1+p^{-m lambda}))`, increasing in `m`, while the rank
  modulo `p` stays one.
- **Record cost.** Recording a function `f` of assignment at a point gives a
  new tensor `T' = sum_x S(x) tensor [f(x)]_a` and cost
  `c_Pi = Pi(T') - Pi(T) >= 0`; if `f` is already at the same point copying is
  free, and a wire bounds copying elsewhere. For integral `T,T'` the losses
  satisfy
  `sum_p E |c_{P_lambda} - c_H| <= lambda (h_infinity(T) + h_infinity(T'))`.

### 2.3 Antecedent: *Adelic comparison for tensors and Hodge filtrations* (Dec 11)

Theorem 1.1 (`thm:Aprices` in the source; cited by Dec-14 as Theorem A.1)
constructs, over a totally imaginary number field `K`:

- a geometric functional `H` (scalar-invariant, homogeneous of degree one,
  product-additive, restriction-monotone, direct sum `soft_{W(S)}`);
- for each `lambda > 0` and place `v`, a translation-invariant Borel probability
  law on local functionals `P_v` (product-additive, `lambda log|c|_v` on
  scalars, contraction at a point, direct sum `soft_{W(S)+lambda/2}` at
  infinity and `soft_{W(S)}` at finite places, continuous/exponential
  continuity and plurisubharmonicity at infinity);
- for every nonzero `T` over `K`:
  `P_v(T) <= H(T) + lambda log F_v(T)` and
  `sum_v n_v (E P_v(T) - H(T)) >= 0`;
- a uniform-increase bound `a + lambda log ||L||_v` for `K`-linear operations.

The gap is `H(T) + lambda log F_v(T) - P_v(T) >= 0`, and
`sum_v n_v E[gap] <= lambda sum_v n_v log F_v(T) = lambda * height`.
Dec-14 passes these laws to `Qbar` by compactness and Prokhorov limits.

### 2.4 Proof architecture of Dec-14 (reconstructed)

1. **Comparison over one field:** apply the Dec-11 theorem at scale one;
   move finite-place terms using integrality; derive
   `sum_{finite} n_v (H - E P_v) <= h_infinity(T)` for integral `T`.
2. **Pass to `Qbar`:** exhaust by totally imaginary number fields; spaces of
   tensor functionals are compact metrizable by entry bounds (equation
   `(1.4)`); extract diagonal convergent subsequences for `H` and for the laws
   at every prime; closed compatibility conditions pass to the limit; support
   has full measure; domination holds on the whole support.
3. **All scales:** rescale one sample; use homogeneity and
   `lambda soft_{w/lambda}(a_j) = soft_w(lambda a_j)`.
4. **Convexity and coefficient extraction:** Lemma 2.1 joint convexity in
   positions; weighted Gauss valuation `val_t(sum a_e U^e) = min_e(val(a_e)+t.e)`
   (`Definition 2.3`); Gauss extension (`Proposition 2.5`) with error
   `(W(S)/n) log binomial(nD+d, d)`; weighted geometric value (`Definition 2.6`);
   Newton cuts / deformation budget (`Definitions 2.7-2.9`) and height
   inequality (`Theorem 2.11`) using predicates of the form
   `C_i + w_i . (e/n) <= C - delta`; simultaneous approximation of scalars
   (`Lemma 2.12`).
5. **Directional measurement theory:** sectors, cone values, probe calculus,
   angular additivity; Bose law `nu = 2 sum_{m>=1} Law(X/m)` with `X` the planar
   projection of a uniform-direction vector with radial density `t e^{-t}`
   (`Theorem 7.12`), producing capacity density
   `d omega(n) dr/r` with `d omega(n) = (n.e) d theta/2`; windows
   `W_a[f]` with capacity `int (f-a) d mu_*` and defect `int (g-f)_+ d mu_*`
   (`Theorem 10.3`); finite-field folding over a period `log q` using
   `x^q = x` in `F_q` (`Theorem 10.12`); polynomial window increments
   (`Theorem 13.7`):
   for `P(X) = sum_nu c_nu X^nu` with rescaled coefficient valuations
   `k(c_nu)` and `beta = min_{nu != 0} k(c_nu)`,
   `C_P(F) = int_{I x (0,infinity)} (F(xi) - beta/r)_+ d omega(n) dr/r`.
   The rectangular example in the source (`F=1` on `1<=r<=8`, `beta=2`)
   has rational part `log 4 - 3/4`, i.e. `-3/4` plus `log 4`.
6. **Higher-order readings:** Witt jets / Frobenius collisions; not
   reconstructed in detail in this lane.

### 2.5 Proof status and gaps

- Main theorem (`Theorem 1.3`) not covered by Lean comparator docs 385.
- Depends on Dec-11 antecedent, itself not covered by docs 382.
- The local measurement calculus (Sections B-N) is long; we reconstruct its
  definitions and principal formulas but do not independently check the
  probabilistic/ultrafilter constructions.
- The only independently exact thing this lane verifies is the deterministic
  matrix case (Smith normal form inequality, scalar equality, diagonal growth)
  and the elementary formal identities (`soft`, product formula, scale).

---

## 3. Exact arithmetic foundations

### 3.1 Product formula and valuations

- For nonzero rational `x`, with `|x|_p = p^{-v_p(x)}` for finite primes and
  `|x|_infinity = |x|`, exact checks give
  `|x|_infinity * prod_p |x|_p = 1` for `x = 2, 6, 12, -15, 7/12`.
- For `Z[i]` we implemented the place decomposition with weights
  `n_v = [K_v:Q_p]/[K:Q]`: unique complex place weight `1`,
  `|x|_v = sqrt(N(x))`; ramified `p=2` (`e=2,f=1`), split `p == 1 mod 4`
  (two places, each weight `1/2`, valuations computed by Hensel root lift),
  inert `p == 3 mod 4` (`f=2`). Squared contributions multiply to `1` exactly
  for `1+i`, `2+i`, `1+2i`, `3+2i`, `2-i`, `4`, and `3` (an inert example at
  `p=3`, `N=9`, `f=2`, `v_v=1`). E.g. `2+i` has `N=5`, split
  root `2 mod 5`; `2+i` is a unit at the `r=2` place and has valuation `1` at
  the other, contributing `5^{-1/2}` with weight `1/2`; the complex place
  contributes `sqrt(5)`; product `1`.
- For the function-field analogue `F_p(z)` we verify
  `sum_{P irreducible} deg(P) v_P(f/g) + (deg g - deg f) = 0` on six exact
  examples over `F_2` and `F_3`. This is the natural adelic-type product
  formula for the Laurent-polynomial representation of additive CA, and it is
  discrete/exact: it involves no archimedean norm or approximation error.

### 3.2 Place-dependent tensor rank: quadratic multiplication tensors

For `A_k = k[r]/(r^2 - d)` (`d != 0`) in basis `(1, r)`, the multiplication
tensor `T_d` has entries `(0,0,0)=1`, `(1,1,0)=d`, `(0,1,1)=1`, `(1,0,1)=1`
(indices input1, input2, output). Its three flattening ranks are `2` over every
field tested (`Q`, `F_2`, `F_3`, `F_5`, `F_7`, `F_11`). Tensor rank, however,
depends on the base field/place:

- **Rank 2 iff `A_k` splits as `k x k`.** For odd `p`, `d != 0 mod p`:
  `T_d` has rank 2 over `F_p` exactly when `d` is a nonzero square in `F_p`;
  explicit rank-2 witness via idempotents
  `e_+ = (1 + r/s)/2`, `e_- = (1 - r/s)/2`, characters `phi_+(a,b)=a+bs`,
  `phi_-(a,b)=a-bs`. Rank 2 is also realized over `C` and over `Q_p` when
  `d` has a square root in the local field (Hensel), and over `Q(s)`.
- **Rank >= 3 when `A_k` is a field (elementary proof).** Suppose
  `xy = sum_{l=1}^2 f_l(x) g_l(y) w_l`. Since left multiplication by `1` is the
  identity (rank 2), `f_1, f_2` must be linearly independent. Pick nonzero `x`
  with `f_1(x) = 0`; then `f_2(x) != 0` and left multiplication by `x` has
  image contained in `span{w_2}` of rank at most `1`, contradicting
  invertibility of left multiplication by nonzero `x` in a division algebra.
  Thus rank >= 3. Karatsuba gives an explicit rank-3 decomposition
  `m_1=ac, m_2=be, m_3=(a+b)(c+e)` over every ring, so rank is exactly `3`.
- **Double-root/ramified cases.** For `p | d` (odd) the reduction is
  `k[r]/(r^2)` (dual numbers), and for `p=2` the reduction is
  `F_2[r]/((r+1)^2)` (or `F_2[r]/(r^2)`); exhaustive rank-2 search over `F_p`
  confirms rank > 2, and Karatsuba confirms rank 3. Exhaustive search over
  all `(p-1)(p+1)^3` nonzero rank-1 `2x2x2` arrays was run for
  `p in {2,3,5,7,11}`, with cardinality formula checked in every case.

Exact table from `data/results.json`:

| `d` | `p=2` | `p=3` | `p=5` | `p=7` | `p=11` | `Q` | `C` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `-1` | 3 | 3 | 2 | 3 | 3 | 3 | 2 |
| `2` | 3 | 3 | 3 | 2 | 3 | 3 | 2 |
| `3` | 3 | 3 | 3 | 3 | 2 | 3 | 2 |

Over `Q_p`, the same split/non-split criterion applies: `x^2+1` splits for
`p == 1 mod 4`; `x^2-2` splits for `p == +-1 mod 8`; at `p=2` and at primes
dividing `d` the reduction has a double root (exhaustive rank-2 search over
`F_p` gives rank 3), while over `Q_p` the algebra is a field when `d` is a
nonsquare in `Q_p` (including ramified `x^2-d` Eisenstein at `p | d`) and
again has rank 3 by the same division-algebra argument.

This is a genuine **place-dependent tensor-rank gap** (2 vs 3) that is
invisible to all three flattening ranks (constant 2). It is exact arithmetic
tensor geometry for tensors whose entries are structure constants of a
quadratic order. It is *not* an instance of the Dec-14 simultaneous comparison
law; it is an elementary place-dependence of tensor rank over local fields and
finite reductions.

### 3.3 SNF criterion for place-dependent flattening ranks

For an integer matrix `M`, the flattening rank over `F_p` is strictly smaller
than over `Q` iff `p` divides every maximal nonzero minor, equivalently some
Smith invariant factor is divisible by `p`. Exact witness:
`M = [[1,1,0],[1,0,1],[0,1,1]]` has `SNF = [1,1,2]`, `rank_Q = 3`,
`rank_F2 = 2`. This criterion is used in Section 4.

### 3.4 Place-wise ranks, asymptotic spectra, and simultaneous approximation

A precise obstruction linking the exact examples to asymptotic spectra:

- **Cut/flattening blindness.** For `T_d` the three flattening ranks are `2`
  over `Q` and over every tested `F_p`, so every invariant computed from a
  single cut (cut rank, cut integral `int log rank`, entropy/matroid rank of a
  cut, MPO bond profile across a fixed bipartition) is place-independent. The
  place-dependent tensor rank `2` vs `3` is invisible to all of them.
- **Splitting criterion.** For a quadratic algebra `k[r]/(r^2-d)` over a field
  `k` of characteristic not 2, the tensor rank drops to `2` exactly when `d`
  is a nonzero square in `k` (equivalently the algebra splits as `k x k`);
  otherwise the algebra is a field and the elementary division-algebra argument
  gives rank at least 3, matched by Karatsuba. This is a sharp local/place
  criterion: it distinguishes primes by the Legendre symbol of `d` (plus the
  ramified/double-root and characteristic-2 cases), and it distinguishes `R`
  from `C` at the archimedean place (`R` nonsquare for `d<0` vs `C` square).
- **Asymptotic spectrum contrast.** Strassen's spectral points are
  restriction-monotone semiring homomorphisms over a fixed base field; their
  characterization of restriction via subexponential direct sums is
  field-dependent. Flattening ranks are spectral points, but the exact `T_d`
  calculation shows they do not separate the two rank behaviors; a non-flattening
  spectral point or exact tensor rank bound is required. The arithmetic paper's
  geometric functional `H` is one particular spectral point of the planar
  placement; it is not claimed here to be determined by tensor rank alone, and
  its value on `T_d` over different local fields is left open.
- **Simultaneous approximation obstruction.** The two-error statements
  (Arithmetic Theorems 1.1, 16.4, 16.7; Adelic Theorem 1.3) quantify over a
  sequence of decompositions with `b_n/q_n -> 0`, norm errors, congruence
  errors, and placewise certificates. An exact tensor with no approximation
  family satisfies the exact case trivially (`Z = T`, `G = L = 0`, `b = 0`) and
  yields no nontrivial gap; a finite computation can verify the algebraic
  inequalities but cannot establish the asymptotic hypotheses. Any application
  to computation must supply a natural family with the required denominators
  and divisibility; no such family is generated by deterministic ECA graph
  tensors (Section 4).

---

## 4. Boolean/ECA computation: mixed-model definition and exact tests

### 4.1 What a mixed approximation model would mean for CA spacetime

A deterministic ECA rule `f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1` on a ring of
`N` cells and `t` steps defines an unnormalised graph tensor
`T_F = sum_x |x>|F^t(x)>` with entries in `{0,1}` on `2N` binary legs
(leg order `x_0,y_0,x_1,y_1,...`). It has:

- exact integer entries with no denominators (`b_n = 0` naturally);
- no number field `K`, no conjugates, no archimedean norm, no set of places;
- no sequence of approximations: the tensor is finite and exact.

A **mixed approximation model** for CA spacetime tensors would have to add
externally:

1. a number field `K` (or `Qbar`) and a lifting of the `0/1` tensor to `K`;
2. a decomposition `T^{tensor n} = Z_n + G_n + L_n` (or a sum of restrictions
   of wire products) with `Z_n` dyadic denominator `2^{-b_n}`,
   `G_n` entrywise in `2^{q_n} O_K`, and `L_n` small in the relevant
   archimedean norm;
3. a scale/place selection (`Q_lambda` and `rho Q >= H/g^4` or finite-prime
   polynomial certificates) matching Theorems 16.4/16.7;
4. a nontrivial lower-bound demand: some wire product in `Z_n` must have
   weighted length at least `n w(T) - o(n)` with `b_n/q_n -> 0`.

None of (1)-(4) is part of the CA definition. For an exact CA tensor the trivial
decomposition `Z = T`, `G = L = 0` has `b_n = 0` and zero error, and the
arithmetic lower bound reduces to the tautology `w(T) >= w(T)`; there is no
approximation saving to rule out. Conversely, constructing an external
approximation family with a genuine saving and checking that the forbidden
theorem applies would be a separate hypothesis about an external computation
(such as a field-trace or a circuit approximation), not a property of Boolean
CA dynamics.

### 4.2 Exact ECA flattening-rank SNF atlas (bounded negative result)

We scanned:

- ring `N=3`, `t=1,2,3`, **all 256 ECA rules**, **all 31 nontrivial leg
  bipartitions** (6 binary legs): `3 * 7936 = 23808` matrices;
- ring `N=4`, `t=1`, **all 256 ECA rules**, **all 127 nontrivial leg
  bipartitions** (8 binary legs): `32512` matrices;
- party cuts on the `N=6,t=2` three-block format (three contiguous blocks of
  `t=2` cells) for Rules `90,102,170,30,110`: matrices `16 x 256`.

**Exact result:** for every scanned matrix the Smith normal form has **all
invariant factors equal to 1**. Therefore, for every scanned cut and every
prime `p`,

```
rank_{F_p}(flattening) = rank_Q(flattening).
```

In particular, over the entire scanned ECA atlas there is **no place-dependent
flattening-rank gap** between `GF(2)`/modular reductions and rational/complex
amplitudes. This is a bounded exact statement; it does not prove persistence
for larger `N` or `t`.

Observed rank histograms (from `data/results.json`):

- `N=3,t=1`: ranks `1..8`; counts `{1:80, 2:1634, 3:762, 4:3588, 5:1062,
  6:468, 7:216, 8:126}` (sum `7936`).
- `N=3,t=2`: `{1:692, 2:1808, 3:942, 4:3246, 5:708, 6:180, 7:216, 8:144}`.
- `N=3,t=3`: `{1:1028, 2:1616, 3:924, 4:3066, 5:744, 6:216, 7:216, 8:126}`.
- `N=4,t=1`: ranks `1..14` and `16` (no rank `15`); total `32512`.
- `N=6,t=2` party cuts: Rules `90,102,170,30` rank `16`; Rule `110` rank `14`
  on all three party cuts, still with SNF all 1.

The `0/1` witness in Section 3.3 shows that a single matrix *can* have a
mod-2 rank drop, so the negative result is informative: deterministic graph
tensors did not realize that phenomenon in the scanned range.

### 4.3 Additive CA Laurent-polynomial formalism (exact checks)

On `F_2[z,z^{-1}]/(z^N - 1)`, with coefficient at `z^i` equal to cell `i`,
multiplication by `z` shifts `(x_{i-1})` and `z^{-1}` shifts `(x_{i+1})`:

- Rule 90: `y_i = x_{i-1} + x_{i+1}` -> multiplier `z + z^{-1}`.
- Rule 102: `y_i = x_i + x_{i+1}` -> multiplier `1 + z^{-1}`.
- Rule 170: `y_i = x_{i+1}` -> multiplier `z^{-1}`.

For `N=3,4,5,6` and `t=1,2,3` the multiplication matrix of the multiplier
power matches direct ECA simulation on every basis vector exactly over `F_2`.
The char-2 Frobenius identity
`(z + z^{-1})^{2^k} = z^{2^k} + z^{-2^k} mod (z^N - 1)` is checked for
`N=3,5,7`, `k=0..3`. Over `F_2`, `z^3 + 1 = (z+1)(z^2+z+1)` and the two
factors are coprime (exact polynomial arithmetic). This is the exact
polynomial/Laurent foundation for additive CA; it is arithmetic over a
function field, with its own product formula (Section 3.1), not the number-field
adelic machinery of the tensor-comparison papers.

### 4.4 Applicability verdict

**The adelic/arithmetic two-error machinery is not forced by Boolean/ECA
computation.** Exact reasons:

1. Boolean CA tensors are exact `0/1` tensors: no archimedean size, no
   denominators, no field trace, no conjugates.
2. The two-error theorem needs a decomposition with `b_n/q_n -> 0` and both a
   small `l2` error and a `2^{q_n}`-divisible error; this is a property of an
   externally supplied approximation family, not of the CA tensor.
3. In the entire exact SNF atlas, `GF(2)` support dynamics and rational/complex
   amplitudes agree on every flattening rank; place-dependence of ranks only
   appeared for a genuine arithmetic tensor (quadratic multiplication), whose
   entries are structure constants of a quadratic order, not Boolean dynamics.
4. The additive CA Laurent formalism lives over `F_2[z]/(z^N-1)`; its product
   formula is the discrete function-field one, and it gives no archimedean
   approximation or two-error trade-off.

This is a negative/no-application result for the lane's question 3, recorded
honestly rather than fabricating an adelic CA claim.

---

## 5. Open questions and next steps

1. **Persistent ECA SNF question (resolved in Round 16 integration).** Is every
   flattening matrix of a deterministic graph tensor on a ring totally
   unimodular (all invariant factors 1)? The Stage-A scan covered `N<=4` (and
   selected `N=6,t=2` party cuts). **Resolved negatively for nonlinear rules:**
   Stage-B B1-11 and the C1 adversarial audit exhibit ring Rule 22 `N=4,T=2`
   dense flattening SNF `[1,1,1,1,1,1,1,1,2]` (`rank_Q=9`, `rank_GF2=8`) and
   causal-cone Rule 110 `T=2` with an even invariant factor (`rank_Q=5`,
   `rank_GF2=4`). Conversely for every additive/linear CA graph tensor (binary
   linear code) the flattening SNF is all ones for all `N,T`: after coset
   ordering and duplicate-row elimination the matrix is
   `I_{2^lambda} ⊗ 1_{1×q}`. Extending the nonlinear atlas to `N=5`/
   open boundaries remains an empirical question, and tensor rank vs
   flattening rank over `Q` vs `F_2` remains open.
2. **Tensor rank vs flattening rank for CA graph tensors over `Q` vs `F_2`.**
   The scanned atlas only controls flattenings. Compute or bound exact tensor
   rank of small `4x4x4` and `16x16x16` CA graph tensors over `Q` and `F_2`.
   Does the tensor rank ever drop or increase after reduction mod 2, and can
   an exact finite certificate settle it? The `Z[i]`-like quadratic example
   shows field-dependent tensor rank is possible for arithmetic tensors.
3. **Place-dependent local tensor laws.** For the Dec-14 Theorem 1.3, the
   probability laws on local functionals are nonconstructive. Determine
   whether, for a concrete integral tensor such as a diagonal matrix or a
   graph tensor, the support of `P_lambda` at different places can realize
   genuinely different values (beyond the deterministic Smith/diagonal case
   checked here), and whether a computable lower/upper envelope exists.
4. **A non-vacuous mixed approximation model from computation.** Construct a
   natural computational model (integer arithmetic circuit or field-trace
   computation) whose output tensor decomposition satisfies the hypotheses of
   Theorem 16.4/16.7 with `b_n/q_n -> 0` and gives a nontrivial lower bound
   not implied by exact rank/Smith data. Conversely, prove an obstruction
   showing that no such family can be generated by deterministic ECA
   spacetime regions.
5. **Independent verification of the analytic/spectral core.** The arithmetic
   paper's Part III (existence of modular spectral flats by dimension
   induction/compression) and Part IV transfer theorems, and the Dec-14
   measurement calculus, have no independent verification in this lane and are
   excluded from Lean comparator docs 382/385. A focused audit of the
   cube-exclusion/compression chain and the quadratic-form/height inequalities
   is the highest-value next step; without it, the two-error theorem remains an
   unverified preprint claim.
6. **Arithmetic geometry of local ranks and asymptotic spectra.** For a
   number field `K` and quadratic order `O_K`, the rank gap at a place is
   controlled by whether `d` is a local square. Is there an analogous local
   invariant for tripartite graph tensors/tensor spectra (e.g. a local
   splitting criterion for a 2x2x2 or 3-party tensor) that characterizes all
   place-dependent rank/spectral jumps and compares them with the mean-width
   functional `H`? This would connect arithmetic geometry places to effective
   computational geometry rather than only to finite-dimensional algebra.

---

## 6. Limitations and preserved negative results

- The preprints are recent (Dec 11/14, 2026) and not independently verified;
  our reconstruction does not assert their analytic theorems are true. Only
  exact finite algebraic corollaries and definitions are checked here.
- The ECA SNF atlas is a bounded exact computation (`N<=4`, selected `N=6`);
  it never proves an asymptotic or all-`N` statement.
- No mixed approximation model is claimed for Boolean CA. The exact negative
  reason is that the two-error/adelic hypotheses require externally imposed
  number-field data absent from deterministic CA graph tensors.
- The arithmetic tensor rank example (`Q` vs `F_p` for `k[r]/(r^2-d)`) is a
  finite-dimensional algebra fact, not a new asymptotic spectral invariant and
  not a CA runtime bound.
- No price is assigned to arbitrary nonlinear tensors from a wire picture; no
  causal/operational interpretation of the arithmetic two-error bound is made.

---

## 7. Reproduction

From the repository root:

```bash
python3 -m experiments.round16_arithmetic_geom.run_all
python3 -m pytest -q tests/test_round16_arithmetic_geom.py
```

`run_all` writes `experiments/round16_arithmetic_geom/data/results.json` and
`manifest.json` deterministically. Expected test count is reported by pytest;
all exact checks in `results.json` must have `check_failures = 0`.
