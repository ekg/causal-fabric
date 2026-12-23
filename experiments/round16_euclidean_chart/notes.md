# Round-16 Stage-A lane A3: Euclidean chart (`round16_euclidean_chart`)

Owner: `round16-euclidean-chart` · round 16 · command
`python3 -m experiments.round16_euclidean_chart.run_all` · test command
`python3 -m pytest -q tests/test_round16_euclidean_chart.py`.

Dedicated understanding phase. No fabricated positive discovery: this lane
reconstructs definitions, proofs and constructions of the Euclidean-chart /
asymptotic-spectrum formalism from the committed source audit and the existing
geometry lane, verifies every algebraic identity that can be stated exactly over
`Q` (or `Q(sqrt(3))`), and records precisely where proofs stop.

All exact results below are `Fraction` or exact `Quad3` arithmetic. The only
floating point appears in the support-function quadrature section and is
explicitly labelled **numerically supported** (tolerance sweep, not a
certificate). Source theorems are cited with field/hypothesis scope; nothing in
this lane silently promotes a preprint statement to an unconditional theorem
about arbitrary tensors.

Conventions: planar points in `R^2`, `W(S)` normalized mean width; tensor
amplitudes over `Q` in the explicit checks; support-code/GF(2) supports are
never conflated with rational amplitudes. Euclidean-chart price statements are
static tensor-price statements, not causal/nearest-neighbour realization costs
and not physical energy.

---

## 1. Definitions and hypotheses (reconstructed)

### 1.1 Euclidean chart and normalized mean width

A finite **Euclidean chart** is a finite set `S ⊂ R^d` of sites in a
finite-dimensional Euclidean space (the source also treats a convex chart in a
CAT(0) space; see §8 for the proof gap). Put `V = span(S - s0)` and
`d_aff = dim V`.

The **normalized mean width** (source Theorem 1.1 notation `W(S)`) has two
equivalent definitions:

1. Gaussian definition: `W(S) = sqrt(2*pi) * E max_{s in S} <g,s>`, where `g` is
   a standard Gaussian in `V`.
2. Support-function definition (derived below): for `d_aff >= 1`,
   ```
   W_d(S) = Gamma((d+1)/2) * pi^((1-d)/2) * integral_{S^{d-1}} h_S(u) dsigma(u),
   ```
   where `h_S(u) = max_{s in S} <u,s>` and `sigma` is the surface measure.

Properties: `W(S)` is translation invariant (because `E<g,t> = 0`), positively
homogeneous (`W(tS) = t W(S)` for `t >= 0`, dilating about the origin or any
point by translation invariance), monotone under inclusion `S ⊂ S'`, convex and
jointly convex in the site coordinates (max of linear functions), and invariant
under `S -> conv(S)`. Also `W({u,v}) = ||u-v||` (a segment), `W({u}) = 0`, and
`W(K+L) = W(K)+W(L)` for Minkowski sums (support functions add linearly).

**Hypotheses / scope.**
- Field: the tensor price theorem (source Theorem 1.1) is stated for **any
  field** and any real Hilbert space. Our exact geometric checks are over
  Euclidean `R^d` with rational / rational-plus-`sqrt(3)` coordinates.
- Dimension: finite-dimensional chart; the infinite-dimensional real Hilbert
  extension is **unformalized** in source Lean (`docs/379` per
  `sources/lane4_sources.md`).
- Convexity/normalization: `W` is computed on the convex hull; `S` finite;
  normalization uses the span of `S - s0` (so a planar set embedded in `R^3` has
  `d_aff = 2` and the same `W`).

### 1.2 Prices

A logarithmic price assigns numbers to tensors placed at sites with:
- **wire cost**: a binary wire shared between sites `u,v` costs `||u-v||`;
- **shared label (diagonal) price**: the diagonal tensor
  `Delta_S(q) = sum_{j<q} |j,...,j>` on site set `S` has price `W(S) log2 q`
  (source Theorem 1.1);
- **additivity under grouped tensor products**: `H(T ⊗ T') = H(T) + H(T')`
  (site-wise grouped legs);
- **monotonicity under restriction**: `S <= T` (meaning
  `S = (⊗ local linear maps) T`) implies `H(S) <= H(T)`;
- a price inequality is an obstruction to conversion, not a protocol.

Spectral point convention (CVZ/Strassen, `sources/round3_sources.md`): a spectral
point is restriction-monotone, **multiplicative under tensor products**, and
**additive under direct sums** (and normalized on `⟨n⟩`). The source Theorem 1.1
factorizes `H(T;x) = W(S) log2 F_S(T)` with a spectral point `F_S`; on diagonals
`F_S(Delta_S(q)) = q`, which matches `H = W log2 q`. Note the price `H` itself is
**not** additive under direct sums (`log(q+q') != log q + log q'`); only `F_S`
is. This distinction is essential in §7.

---

## 2. Elementary theory, proved and verified

### 2.1 Gaussian ↔ support-function formula (proved)

Write `g = r u` with `r >= 0` (chi distribution with `d = dim V` degrees of
freedom) and `u` uniform on `S^{d-1}`, independent. Then
`max_{s in S} <g,s> = r h_S(u)`, so
`W(S) = sqrt(2*pi) E[r] * avg_{S^{d-1}} h_S`. Using
`E[r] = sqrt(2) Gamma((d+1)/2)/Gamma(d/2)` and
`|S^{d-1}| = 2 pi^{d/2}/Gamma(d/2)` gives the support-function formula above.
Special cases:
- `d=1`: prefactor `2`, `S^0 = {±1}`, so `W = h(1)+h(-1) = width = length` of a
  segment; for collinear sets `W = diameter`. Exact (`Fraction`) checks:
  `W({(0,0),(3,0)}) = 3`, `W({(0,0),(2,0),(5,0)}) = 5`.
- `d=2`: prefactor `pi`, and `W = (1/2) ∫_0^{2pi} h dtheta = (1/2) perimeter(hull)`
  (Cauchy; see §2.2). Exact checks: right triangle 3-4-5 (`W=6`), rectangle 3x4
  (`W=7`), translated/dilated copies, interior point no change.
- `d=3`: prefactor `4`. For the box `[0,a]x[0,b]x[0,c]`,
  `h(u) = a max(u1,0)+b max(u2,0)+c max(u3,0)` and
  `avg_{S^2} max(u_i,0) = (1/2)avg|u_i| = 1/4`, hence `W_3 = a+b+c` exactly
  (unit cube `W=3`, `1x2x3` box `W=6`). Checked in
  `definitions_and_basic_theory.cube_box_formula`; coarse spherical quadrature
  agrees to `1.0e-4` and is labelled numerical only.

`Quad3` exact arithmetic verifies `2 < 3 < 2*sqrt(3) < 4` (squares
`4 < 9 < 12 < 16`) etc.

### 2.2 Planar half-perimeter / Cauchy identity

For a convex polygon with edges `e_i` of lengths `L_i` and outward normals
`n_i`, the support function is achieved at a vertex on each angular sector
between consecutive edge normals; the telescoping computation gives
`∫_0^{2pi} h_S(theta) dtheta = perimeter(conv S)`, hence
`W_2(S) = (1/2)∫_0^pi width(theta) dtheta = perimeter/2`. For a segment the
degenerate hull has perimeter `2L`, half = `L`. We verify all rational-edge
cases exactly (`Fraction`) and support the integral identity numerically by
midpoint quadrature for segment, 3-4-5 triangle, collinear triple, 3x4
rectangle, equilateral side 2 (errors decrease on doubling `n`, all `< 1e-3`
at `n = 4000`; **numerically supported**, not a certificate).

### 2.3 Diagonal price normalization: what additivity + monotonicity force

From `H(Delta_S(2)) = W(S)` (binary wire/diagonal), additivity gives
`H(Delta_S(2^k)) = k W(S)` exactly. For any integer `q` with
`2^k <= q <= 2^{k+1}`, restriction monotonicity (project onto `2^k`
coordinates / embed into `2^{k+1}`) gives
`k W(S) <= H(Delta_S(q)) <= (k+1) W(S)`. Applying this to `q^n` and squeezing
`n -> infinity` yields the exact asymptotic rate
`lim_{n} H(Delta_S(q^n))/n = W(S) log2 q`.
The source Theorem 1.1 asserts the exact pointwise value
`H(Delta_S(q)) = W(S) log2 q`; our squeeze shows the **rate** is forced by the
two price axioms alone, which is what the calibration comparisons use.

For a product of shared labels on sets `S_l` with values `d_l` (weights
`w_l = log2 d_l`), additivity gives `H(⊗_l Delta_{S_l}(d_l)) = sum_l W(S_l) w_l`.
Linearly extended to rational weights, this is checked exactly in
`shared_label_products` (grid of `4^4` rational weight tuples with a 3-4-5
triangle; mismatch 0). For the EPR/GHZ normal forms it recovers the geometric
identity of §3.

---

## 3. Calibration pair negative control

### 3.1 Normal form and exact identity

EPR/GHZ normal form counts `(e_AB,e_BC,e_CA; g)`, local Schmidt ranks (log2
flattening ranks) `s_A = e_AB+e_CA+g`, `s_B = e_AB+e_BC+g`,
`s_C = e_BC+e_CA+g`, and inverse
`e_AB = (s_A+s_B-s_C-g)/2` (cyclic).

For Euclidean distances `d_AB,d_BC,d_CA` and planar triple `W({A,B,C}) = (d_AB+d_BC+d_CA)/2`,
```
H = sum_{i<j} e_ij d_ij + g W({A,B,C})
  = sum_{i<j} d_ij (s_i + s_j - s_k)/2 .
```
The equality is an **identity of rational linear forms** in
`(e_AB,e_BC,e_CA,g)`: the coefficient of `e_ij` is `d_ij` on both sides and
the coefficient of `g` is `(d_AB+d_BC+d_CA)/2` on both sides. Verified for
`e,g in {0,1,2,3}` and six rational distance triples `(2,2,2),(3,4,5),(2,3,5),
(6,8,10),(1/2,3/5,7/10),(1,2,3)` = 1536 exact checks, 0 mismatches.

Consequence: for fixed sites the Euclidean price depends only on
`(s_A,s_B,s_C)` and the distances.

### 3.2 Blindness criterion (proved here; new concise lemma)

Along the null direction `(e_AB,e_BC,e_CA; g) -> (e_AB+u, e_BC+u, e_CA+u; g-2u)`
the ranks `s_i` are invariant. For general pair costs `d_ij` and triple rate `D`
(the value assigned to `Delta_{ABC}(2)`),
```
H_after - H_before = u * (d_AB + d_BC + d_CA - 2D).
```
Proof: `u(d_AB+d_BC+d_CA) - 2u D`. Thus the null direction is invisible **iff**
`D = (d_AB+d_BC+d_CA)/2`, i.e. exactly when the shared-triple rate is the
Euclidean half-perimeter. On the unit-arm tripod leaves (pairwise distance 2,
sum 6), the Euclidean flat has `D = 3` (blind) while the contact tripod has
`D = 8/3` (not blind, change `u(6-16/3) = 2u/3`). This is why "Euclidean price
cannot distinguish the calibration pair" is a statement about the Euclidean
half-perimeter value, not about pairwise distances alone.

### 3.3 Calibration pair

- Rule 90 at `t=1`: `GHZ^2 = Delta_4`, counts `(0,0,0; 2)`.
- Rule 102 at `t=1`: EPR triangle `T_2 = <2,2,2>`, counts `(1,1,1; 0)`.
- These differ by the null direction with `u=1`. At `t` copies:
  `(0,0,0; 2t)` vs `(t,t,t; 0)`, both with `s=(2t,2t,2t)` and equal Euclidean
  price `t(d_AB+d_BC+d_CA)` for every distance triple; checked for `t=1..16`
  and six rational triples (`per_t` in `calibration_pair`).
- Exact party-cut spectra (`calibration_cut_spectrum`, `t=1,2`): both tensors
  have flattening rank `4^t` and normalized Gram-squared spectrum flat
  `1/4^t` over `Q`; Gram matrices are scalar multiples of the identity
  (`Delta`: `G=I`, trace `4^t`; `T_2^{⊗t}`: `G=2^t I`, trace `8^t`). Thus
  rank/entropy/cut baselines do not distinguish the pair either.

### 3.4 Where the proof stops

- **W-state vs GHZ**: both have local flattening rank 2 at every party
  (`s=(1,1,1)`), but GHZ has tensor rank 2 and W has tensor rank 3; W is not a
  product of pair/triple diagonal labels. The normal-form price formula cannot
  be applied to W from local ranks alone; its Euclidean price needs the
  unspecified spectral point `F_S`.
- **Hadamard / support pictures**: local Hadamard transforms change classical
  cut probabilities/support but not local ranks; the Euclidean price is a
  tensor-local-equivalence object, not a function of a GF(2) support graph.
- **Cut-integral heuristic**: matches diagonal/wire prices but its induced
  spectral-like point fails direct-sum additivity (exact obstruction in §7).
- **Higher parties**: the tripartite stabilizer normal-form classification does
  not extend to `n >= 4` (`sources.md`). Only the product-of-shared-labels
  formula is proved.

---

## 4. Metric tripod / contact functional (conditional algebra)

Source statement (`prop:tripod`, `sec:boundary`, `sec:contact` per
`sources/lane4_sources.md`): over an algebraically closed field, with three tips
at pairwise distances `a_i+a_j`, the common-label rate `D(a)` satisfies
```
D(a) >= D_*(a) := a_1 + a_2 + a_3 - (1/a_1 + 1/a_2 + 1/a_3)^(-1)
```
(reciprocal term 0 if some `a_i = 0`); if the defect `D(a)-D_*(a)` vanishes at
one positive triple (or tends to 0 along one long arm), it vanishes at every
positive triple. At `(1,1,1)`, `D_* = 3 - 1/3 = 8/3`.

Exact checks (`tripod_contact`, rational grid of 216 arm triples):
`D_*` is homogeneous of degree 1, symmetric, monotone increasing in each arm,
`D_* <= a_1+a_2+a_3`, and `D_* >=` sum of the two largest arms. For the unit
tripod (`a_i=1`): pair price `a_i+a_j = 2`, triple contact rate `8/3`, Euclidean
flat value `3` (half perimeter of equilateral leaf triangle of side 2; defect
`1/3`).

With pair price 2 and triple rate `8/3`,
```
P_tripod = 2 (e_AB+e_BC+e_CA) + (8/3) g = s_A+s_B+s_C - g/3
```
and generally `p sum e + c g = (p/2) s_sum + (c - 3p/2) g`. Verified for all
`e,g in {0,1,2,3}` (256 checks, 0 mismatches); `p=2,c=3` cancels the `g`
coefficient (Euclidean blindness, §3.2).

Scaled predictions for `t=1..16`:
| quantity | Rule 90 (`g=2t`) | Rule 102 (`e=(t,t,t)`) | gap |
|---|---:|---:|---:|
| tripod price | `16t/3` | `6t` | `2t/3` raw |
| normalized by `8/3` | `2t` | `9t/4` | `t/4` |

**Conditionality (preserved).** The value `D(1,1,1)=8/3` is produced inside the
matrix-multiplication paper's proof by contradiction:
`thm:sync` assumes `omega_F < 9/4` → `thm:motion` (moving family forces exact
rank `>= n^{9/4}`) → `sec:boundary` (product tensor at tripod tips has price
`6 log n`; rank-`r` decomposition from a shared label of rate `D` gives
`r >= n^{6/D}`) → `sec:contact` (`D(1,1,1)=8/3`) → contradiction. It is **not**
an unconditional Euclidean functional: pairwise leaf distances alone do not
select it (Euclidean flat `D=3` vs contact tripod `D=8/3`; a branch point at
distance 1 from all three tips plus radial homogeneity is required and does not
exist in the Euclidean plane since the circumradius `2/sqrt(3) > 1`).

**Parameterization by `omega`.** For any monotone additive price with pair rate
2 and triple rate `D`, monotonicity on `T_n <= Delta(r)` gives
`r >= n^{6/D}`, hence `omega >= 6/D`. Since `D >= D_*(1,1,1)=8/3` (tripod
principle) and `D <= 3` (triangle-wire extraction, §5), `6/D in [2, 9/4]`.
Equality `9/4` requires contact `D=8/3`; the trivial endpoint `D=3` reproduces
the flattening/asymptotic-subrank bound `omega >= 2`. Source audit status: the
upper bound `9/4` has independent expositions; the lower bound `omega_F >= 9/4`
and pointwise `ceil(n^{9/4}/2)` circuit bound are **unverified preprint claims**;
Lean formalizes only the division-free square exponent, not the pointwise
bound.

---

## 5. Diagonal extraction from triangle wires (Section 5.1 construction)

Three identity wires of dimension `n` on a triangle of sites
`A=(i,k), B=(i,j), C=(j,k)` give the tensor
`sum_{i,j,k in [n]} |i,k>_A |i,j>_B |j,k>_C`. For a 3-AP-free set
`B subset [n]` (no nontrivial `b+c=2a` in `B`), apply local projections:
- at `A` retain `(i, i+2a)`, at `B` retain `(i, i+a)`, at `C` retain
  `(i+a, i+2a)` for `a in B`, `0 <= i < n-2a`.

For any support tuple, `j-i = b in B`, `k-j = c in B`, `k-i = 2a` with `a in B`;
`b+c=2a` and 3-AP-freeness force `b=c=a`. Each retained local state at each
site is in bijection with `(i,a)`, so the restricted tensor is exactly
`Delta_{ABC}(q)` with `q = sum_{a in B} (n-2a)`.

Exact finite verification over `Q` (`triangle_extraction`): 14 `(n,B)` cases
for `n=4..10`, including `n=10, B=[1,2,4]` giving `q=16`; in every case
dictionary equality with the relabeled diagonal and injectivity of the three
local state sets hold (`all_exact_equal=true`). With a 3-AP-free
`B subset [n/3]` of size `n^{1-o(1)}` (Roth/Behrend; cited external result,
not proved here), `q = n^{2-o(1)}`; the three wires cost
`(d_AB+d_BC+d_CA) log2 n` and the rate per extracted bit tends to
`(d_AB+d_BC+d_CA)/2 = W_2({A,B,C})`, matching the Euclidean half-perimeter.
The finite table is exact; the asymptotic rate relies on the cited 3-AP-free
lower bound and is labelled accordingly.

---

## 6. Incremental copying (Proposition 5.2): reconstruction gap

Source statement (quoted in `sources/lane4_sources.md`): appending a copy at
`z` costs at most `(W(S ∪ {z}) - W(S)) log2 q`.

We could not reconstruct an exact tensor construction from the excerpts, and we
prove a **no-free-copy lemma** that rules out the most naive monotonicity
reading when the increment is zero:

- For any tensor `T` with no nontrivial leg at `z` (trivial `z`-leg, dimension
  1, possibly with a product local ancilla at `z`), the `z`-flattening rank is
  at most 1. A local map at `z` cannot increase flattening rank:
  `rank(M_z X) <= rank(X)`.
- `Delta_{S ∪ {z}}(q)` has `z`-flattening rank `q` (`=2` for `q=2`), so for
  `q >= 2` it cannot be obtained by local restriction from tensors supported on
  `S`. In particular when `z` lies inside `conv(S)` the mean-width increment is
  `0` (exact example `A=(-1,0), B=(1,0), z=(0,0)`: `W(AB)=W(ABz)=2`,
  increment `0`), while `Delta_{ABz}(2)` has `z`-rank 2; any single pair-wire
  copy `z <- p` costs `d(p,z) log2 q > 0`.

So a zero-increment "free copy" is **not** a consequence of restriction
monotonicity. Proposition 5.2 must either use the unspecified spectral point
`F_S` / a spectral-space operation, or a construction not captured by our
excerpts. Recorded as a precise open reconstruction gap for source audit
(`incremental_copying_gap`).

---

## 7. Hyperplane-cut integral: exact matching and exact obstruction

For a planar tensor placement `S`, define
```
C_S(T) = (1/2) ∫_0^pi ∫_R log2 rank_Q(flattening across hyperplane cut at (theta,t)) dt dtheta.
```
For collinear sites at integer positions `x_1 < ... < x_m` this reduces exactly
to `C_S(T) = sum_i (x_{i+1}-x_i) log2 rank(prefix cut {1..i}|{i+1..m})`; with
integer gaps we represent `2^{C} = prod_i rank_i^{gap_i}` as an exact integer.

**Proved matching on generators (`cut_integral`).**
- Diagonal `Delta_S(q)` on collinear sites: every prefix cut rank is `q`,
  `2^C = q^{diameter}`, i.e. `C = diameter * log2 q = W(S) log2 q`. Exact
  checks `q=2,3,4,5` on sites `0,1,2`.
- Pair-wire products on `0,1,2` (wire lengths 1): prefix ranks `(q1,q2)`,
  `2^C = q1 q2`, i.e. `C = log2 q1 + log2 q2 = sum length*log2 q = wire price`.
  Exact checks `(q1,q2)=(2,2),(2,3),(3,4)`.
- `C` is **monotone under local restriction** (every flattening rank is
  nonincreasing) and **additive under grouped tensor products** (flattening
  ranks multiply; exact example `T` ranks `(2,4)` times a wire ranks `(2,1)`
  gives product ranks `(4,4)`, `2^C: 8*2=16`, additive).

**Exact direct-sum obstruction.** Let `T` have local dims `(2,2,4)` with support
`(0,0,0),(0,1,1),(1,0,2),(1,1,3)` (prefix ranks `(2,4)`) and `T'` dims
`(4,2,2)` with support `(0,0,0),(1,0,1),(2,1,0),(3,1,1)` (prefix ranks
`(4,2)`). Computed by exact `Q` Gaussian elimination:
- direct sum `T ⊕ T'` has prefix ranks `(6,6)` (rank additive under direct sum);
- `2^{C(T)} = 8`, `2^{C(T')} = 8`, `2^{C(T⊕T')} = 36`.

Prices `H = W log2 F_S` are themselves *not* direct-sum additive, so the
relevant object is the induced candidate spectral point
`F_S(T) = 2^{C_S(T)/W(S)}`. For `W(S)=2` (collinear `0,1,2`):
`F(T)^2 = 8`, `F(T')^2 = 8`, `F(T⊕T')^2 = 36`, while direct-sum additivity
`F(T⊕T') = F(T)+F(T')` would require `(2*sqrt(2)+2*sqrt(2))^2 = 32`. Exact
integer mismatch `36 != 32`. Thus `F_S` is:
- on diagonals `F_S(Delta_S(q)) = q` (normalized);
- multiplicative under tensor products;
- monotone under restriction;

but **not additive under direct sums**, violating the CVZ spectral-point axiom
recorded in `sources/round3_sources.md`. (On diagonal tensors alone
`Delta_3(2)+Delta_3(4)=Delta_3(6)` and `F(2)+F(4)=6=F(6)`, so the failure is
invisible on the diagonal family and needs general tensors.) Therefore the
cut-integral heuristic does not produce a valid spectral point on general
tensors, and no theorem identifies it with the Euclidean price
`H(T;x)=W(S) log2 F_S(T)`. This matches the source's statement that a
cut-integral heuristic proves the mean width for diagonal tensors but fails
additivity for general tensors; our witness makes the mechanism exact.

---

## 8. Extension beyond three parties and convexity obstruction

### 8.1 Four-party rectangle counterexample (proved)

Take the rational rectangle `A(0,0), B(3,0), C(3,4), D(0,4)` (all pairwise
distances rational: sides 3,4,3,4; diagonals 5,5). `W(ABCD) = 7` exactly.
Using the product-of-shared-labels price formula:
| tensor | local ranks | Euclidean price |
|---|---|---:|
| `Delta_ABCD(2)` | `(2,2,2,2)` | `7` |
| `EPR_AB ⊗ EPR_CD` | `(2,2,2,2)` | `3+3=6` |
| `EPR_AC ⊗ EPR_BD` | `(2,2,2,2)` | `5+5=10` |

All three have the same local entropies `(1,1,1,1)` bits and the same site
pairwise distances, but different Euclidean prices (6, 10, 7). Exact
all-bipartition flattening ranks over `Q` are also recorded and differ (e.g.
cut `AC|BD`: `Delta` rank 2, `EPR_AB x EPR_CD` rank 4, `EPR_AC x EPR_BD` rank 1).
So no function of local entropies and site pairwise distances alone recovers the
four-party price; the incidence geometry of shared labels matters. The naive
three-party pair-sum formula does not extend.

Also refuted exactly: a symmetric shape-independent linear formula
`W(S) = c * sum_{i<j} d_ij` for four points. Collinear `0,1,2,3` gives `W=3`,
`sum d=10`, `c=3/10`; the unit square gives `W=2`, `sum d = 4+2*sqrt(2)`,
`c=(2-sqrt(2))/2`; `3/10 > (2-sqrt(2))/2` iff `5*sqrt(2) > 7` iff `50 > 49`.

### 8.2 Convexity / monotonicity do not force `W` (proved obstruction)

Consider any nonnegative function `d` on finite site configurations that:
(i) agrees with pair distances `d({u,v})=||u-v||`, (ii) is translation
invariant, (iii) positively homogeneous of degree 1, (iv) monotone under
inclusion, and (v) jointly convex. Then for the equilateral leaf triple (side 2):
```
2 = diam <= d <= G = 2*sqrt(3),     while W = 3.
```
- **Lower witness** `diam(S) = max_{i<j}|s_i-s_j|`: convex (max of convex
  functions), homogeneous, translation invariant, monotone, equals distance on
  pairs; equilateral value `2 < 3 = W`. So a price smaller than `W` is
  compatible with these axioms.
- **Upper witness** (conical-decomposition gauge / Fermat point sum / Steiner
  tree length) `G(S) = inf{sum_k |u_k-v_k| : S = sum_k (2-point configs)}`
  equals `min_x sum_i |s_i-x|` for three sites; by width subadditivity
  `W(S) <= G(S)`, and for the equilateral side-2 triangle the Fermat point is
  the centroid, distance `2/sqrt(3)` to each vertex, sum `2*sqrt(3) > 3`.
  Exact `Quad3` arithmetic verifies `2 < 3 < 2*sqrt(3) < 4` (squares
  `4 < 9 < 12 < 16`). For the 3-4-5 triangle, `G^2 = 25+12*sqrt(3) > 36 = W^2`
  since `12*sqrt(3) > 11` iff `432 > 121`.

On collinear sets all three agree with the diameter (`5` on `{0,2,5}`). Hence
joint convexity + homogeneity + translation invariance + monotonicity + pair
values admit both strictly smaller and strictly larger extensions than `W`.
Any reconstruction of the flat law (source Theorem 5.3) must use additional
spectral-system compatibility beyond these conditions. **Caveat:** the source
Lean scope phrase "convex Euclidean chart in a CAT(0) space with jointly convex
diagonal prices" may encode a stronger condition; our obstruction precisely
identifies the gap to audit in the Lean statement.

---

## 9. Claim ledger summary (see `claims.tsv`, 17 rows)

**Proved in this lane (elementary / exact).**
- Mean-width definitions and properties; Gaussian/support formula; planar
  half-perimeter; segment/singleton/collinear/rectangle/box values.
- Diagonal-price rate forcing by additivity + monotonicity; products of shared
  labels linearity.
- EPR/GHZ normal-form Euclidean price identity; blindness criterion
  `D = half-perimeter` for the null direction; calibration pair equality for all
  distance triples and all `t`; flat identical party-cut spectra.
- Tripod `D_*` algebra and properties (`8/3` at (1,1,1)); `P_tripod` identity;
  scaled bounds `6t vs 16t/3`, `9t/4 vs 2t` (conditional on contact).
- Conditional `omega >= 6/D in [2, 9/4]` from price monotonicity and the source
  boundary argument; `omega` kept symbolic.
- Triangle-wire diagonal extraction exact finite equality and injectivity.
- No-free-copy lemma / incremental-copying obstruction.
- Cut-integral matching on diagonal and wire products; tensor additivity;
  induced-point direct-sum obstruction (`36 != 32`).
- Four-party local-entropy/pairwise-distance non-universality; symmetric linear
  pairwise-formula refutation.
- Convexity non-uniqueness (diam vs Steiner gauge).

**Conditional / cited (source status preserved).**
- Source Theorem 1.1/1.2/5.3, spectral-flat existence, Prop 5.2, tripod
  principle/contact, `omega=9/4`: cited preprint results with source caveats
  (community revision only attribution; Lean not human-checked; lower bound
  unverified).
- 3-AP-free asymptotic extraction rate uses Roth/Behrend (cited, not proved).

**Refuted natural candidates (recorded).**
- `W` is a specifiable convex monotone homogeneous extension of pair distances
  (both lower and upper strict witnesses).
- Cut-integral induces a CVZ spectral point on general tensors.
- Four-party pair-sum / local-entropy-only price formula.
- Universal symmetric linear pairwise-distance formula for four points.

**Conjectural / open (Stage B targets).**
1. **Characterizing axiom for `W`**: find the minimal additional condition (e.g.
   Minkowski additivity `W(K+L)=W(K)+W(L)`, packet/support-measure convexity, or
   an incremental-copying axiom) that selects `W` uniquely from pair distances
   on a Euclidean chart. Conjecture: joint convexity + monotonicity +
   translation invariance + homogeneity + pair values + Minkowski additivity
   may force `W`; our witnesses show Minkowski additivity is not implied by the
   other axioms (diameter is not Minkowski additive: orthogonal unit segments
   sum to a square with diameter `sqrt(2) < 2`). Needs proof or counterexample.
2. **Exact meaning of Proposition 5.2**: reconstruct the tensor/spectral-space
   operation behind incremental copying and whether a zero-increment interior
   copy is realizable (our no-free-copy lemma says not by restriction from
   tensors supported on `S`).
3. **Corrected cut-integral spectral point**: determine whether replacing `log
   rank` by a direct-sum-additive invariant (or an asymptotic-spectrum
   functional) yields a canonical `F_S` matching the Euclidean price for all
   tensors; our `F=2^{C/W}` is an explicit monotone tensor-multiplicative map
   separating the direct-sum axiom.
4. **Four-party calibration analogue**: find (or prove none in the
   product-of-shared-labels class) two four-party tensors with identical
   all-bipartition ranks/spectra and local entropies but different Euclidean
   price. Tripartite `GHZ^2` vs EPR triangle works because the null direction is
   invisible when `D = half-perimeter`; for four parties the incidence structure
   can change `W` values (6,10,7 above) while cut profiles change — a matched
   four-party witness is open.
5. **Mean width of higher-dimensional simplices**: closed form for `W_3` of a
   tetrahedron in edge lengths involves solid angles (`arccos(1/3)` for regular
   tetrahedron); exact rational linear formula is refuted for four points.
6. **Source/Lean audit**: pin the exact hypotheses of "convex Euclidean chart in
   a CAT(0) space with jointly convex diagonal prices" and whether they include
   more than our §8.2 axioms; independently verify `omega_F >= 9/4` and tripod
   contact.

---

## 10. Limitations and reproduction

- Exact checks are finite/symbolic; no bounded computation proves an asymptotic
  or unbounded statement. Asymptotic statements (3-AP-free extraction, source
  Theorem 1.1 for arbitrary fields/Hilbert spaces, `omega=9/4`) remain cited /
  conditional.
- Tensor exact checks are over `Q`; GF(2) support codes and complex Hadamard
  amplitudes are never conflated with rational amplitudes.
- No causal/nearest-neighbour realization claim is made; all prices are static
  tensor-conversion obstructions.
- `results.json` contains all exact evidence and explicitly labelled numerical
  quadrature rows; SHA-256 provenance of the read-only source files is recorded
  in `results.json["provenance_sha256"]`.

Reproduce from repo root:
```bash
python3 -m experiments.round16_euclidean_chart.run_all
python3 -m pytest -q tests/test_round16_euclidean_chart.py
python3 tools/verify_manifests.py
```
