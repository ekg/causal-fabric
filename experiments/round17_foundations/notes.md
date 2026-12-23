# Round-17 Wave-1 lane `foundations` — complete and correct Round 16

Owner `round17-foundations` · round 17 · claim prefix `R17FOUND-` ·
command `python3 -m experiments.round17_foundations.run_all` ·
test command `python3 -m pytest -q tests/test_round17_foundations.py`.

All central computations in this lane use exact `fractions.Fraction`
arithmetic. Floating point appears only in fields explicitly named
`decimal_support_only` and is never used for a central claim. No randomness,
wall clock, environment variable or sibling-lane import is used. Bounded scans
certify only their declared range; unbounded statements are proved
symbolically in this file.

Field/ring declarations: geometric-price claims are over real planar convex
bodies in `R^2` (and planar subspaces of `R^n`/`R^3` for the higher-dimensional
section); finite tensor-spectrum claims are over `Q` amplitudes for the
explicit tensors `Y_d, U_d`; the higher-dimensional obstruction is exact over
`Q` in `R^3`. Status labels: **proved**, **independently reproduced**,
**numerically supported**, **conjectural**, **refuted**.

---

## 0. Summary of results

1. **Conjecture F is proved for the stated abstract Minkowski-additive price
   class** by independently verifying every step of the proposed
   difference-body + convex-union support-function proof. Weakest sufficient
   hypotheses: (A1) translation invariance, (A2) Minkowski additivity, (A5)
   segment law and the universal triangle bound `f(T) <= half_perimeter(T)` for
   all planar triangles/placements; Hausdorff continuity (A3) or inclusion
   monotonicity (A6) is added only to extend equality from convex polygons to
   all compact convex bodies. Monotonicity is not used for triangles/polygons.
   Central reflection/rotation invariance, joint convexity and four-point axioms
   are not needed. The proof does **not** establish existence of a genuine
   tensor spectral point or the Euclidean flat law; those remain separate
   conditional questions.
2. **Higher-dimensional status:** the planar proof does not generalize
   directly. On every affine 2-plane `P` the restriction of `f` satisfies the
   planar theorem and equals planar half-perimeter on planar bodies. In `R^3`,
   the difference body of a tetrahedron is a cuboctahedron with
   non-centrally-symmetric triangular facets, hence not a zonotope and not a
   Minkowski sum of segments; the 3-segment identity and internal-triangle
   triangulation fail. This lanes claims no unconditional 3D classification;
   the later lane `round17_higherdim` proves `f=W_2` for every `n>=2` under
   A1,A2,A5,TB+HL/A6 by cosine/Funk injectivity on even measures and
   hyperplane moments, retaining the tetrahedral obstruction only against
   the direct segment-decomposition proof.
3. **`d=25` overclaim corrected:** `d^3 > 27(d-1)^2` is a sufficient
   inequality for the wire-upper-bound certificate proving
   `H_E(Y_d) > H_E(U_d)`; its first integer solution is `d=25`. It is **not**
   proof of the actual first tensor-price separation threshold. Rigorous
   conditional bounds are `(3/2) log2 d = H_E(Y_d)` and
   `max(1, log2(d-1)) <= H_E(U_d) <= (1/2) log2(27(d-1)^2)`. The lower bound
   never excludes separation; the certificate is inconclusive for
   `2 <= d <= 24`; the actual threshold is open. At `d=3` all labeled bipartite
   normalized spectra coincide (`(1/3,1/3,1/3)`), so `d=3` is a sharp test case.
   A 27-entry correction matrix for Round-16 files is recorded in
   `data/results.json` under `correction_matrix` and summarized in §8.
4. **Entropy corrected and audited:** `U_2` has normalized squared Schmidt
   spectrum `(1/3, 2/3)`, entropy `log2 3 - 2/3` bits, and
   `log2 3 - 2/3 < 1` is exactly `27 < 32`; numerically
   `0.918295834054489` bits, strictly less than the `1` bit of `Y_2`. The
   Round-16 note saying `d=2: U_2 has larger entropy` is false and is corrected.
   For all integer `d >= 2`, `H(Y_d) > H(U_d)` except equality at `d=3`, proved
   exactly by
   `4 d^3 - 27(d-1)^2 = (d-3)^2(4d-3)`. Uniform spectra maximize entropy at
   fixed dimension. No erroneous “U_2 has 1 bit” text was found in Round-16
   files; normalization is stated explicitly everywhere.
5. **Functional classification audited:** the signed Radon representation
   holds under (A1),(A2),(A5) plus sup-norm Lipschitz continuity on the
   support-function span (HL), or under inclusion monotonicity (A6), which
   implies (HL) with constant `f(B)`. Bare Hausdorff continuity (A3) alone is
   **not** shown sufficient by the proof and is recorded as a proof gap. The
   converse produces `f` satisfying A1,A2,A3,A4,A5,(HL); it satisfies A6 iff
   `mu >= 0`. Exact counterexamples are given. Round-16 synthesis wording is
   corrected without silent weakening.
6. **Novelty audit:** support-function/signed-measure representation, mixed
   volumes, difference bodies, the planar hexagon/zonotope identity,
   convex-union valuations and cosine-transform injectivity on even functions
   are classical. No broad priority claim is made. Exact primary URLs and
   verified snippets are recorded in `data/results.json` (`source_audit`).

---

## 1. Conjecture F: step-by-step proof verification

Let `K_2` be the set of nonempty compact convex subsets of `R^2`. A functional
`f: K_2 -> R` is considered under:

- **(A1)** translation invariance `f(K+t)=f(K)`;
- **(A2)** Minkowski additivity `f(K+L)=f(K)+f(L)`;
- **(A5)** segment law `f([x,y])=|x-y|` for every segment (including points);
- **(TB)** universal triangle bound
  `f(conv{a,b,c}) <= (|a-b|+|b-c|+|c-a|)/2 = W_2(conv{a,b,c})`
  for every triple and every placement;
- **(A3)** Hausdorff continuity, or **(A6)** inclusion monotonicity
  (`K subseteq L => f(K) <= f(L)`), used only for extension from polygons to
  all compact convex sets.

`W_2(K)=(1/2) int_0^{2pi} h_K(theta) dtheta = (1/2) perimeter(K)` is the
normalized mean width; `W_2` of a segment is its length and of a point is `0`.

### Step F1 — difference-body decomposition (proved)

Let `T=conv{p_0,p_1,p_2}` (possibly degenerate), `u=p_1-p_0`, `v=p_2-p_0`.
Define `Z=[0,u]+[0,v]+[0,v-u]`. Claim:
`Z = (T-T) + v = (T+(-T)) + v` as sets, hence by (A1),(A2)

```
f(Z) = f(T+(-T)) = f(T) + f(-T).
```

Proof. For a direction `w in S^1`, put `x=u.w`, `y=v.w`. The support function
of the segment sum is

```
h_Z(w) = max(0,x) + max(0,y) + max(0,y-x).
```

The support function of `T-T` is the width of `T`:
`h_{T-T}(w)=max(0,x,y)-min(0,x,y)`. We need
`h_Z(w) = h_{T-T}(w) + y`. This is verified by the following complete case
split on the signs of `x,y`:

- `x>=0, y>=0`: LHS `= x+y+max(0,y-x)`. If `y>=x`, LHS `=2y`; RHS
  `= max(x,y)-0+y = y+y=2y`. If `y<x`, LHS `=x+y`; RHS `=x+y`.
- `x<=0, y<=0`: LHS `=max(0,y-x)`. If `y>=x`, LHS `=y-x`; RHS
  `=0-min(x,y)+y= -x+y`. If `y<x`, LHS `=0`; RHS `= -y+y=0`.
- `x>=0, y<=0`: `y-x<=0`, so LHS `=x`; RHS `=max(0,x,y)-min(0,x,y)+y=x-y+y=x`.
- `x<=0, y>=0`: LHS `= y+(y-x)=2y-x`; RHS `=y-x+y=2y-x`.

Thus `h_Z=h_{T-T}+w.v` on `S^1`. Support functions of compact convex sets
determine the set uniquely, so `Z=(T-T)+v`. Degenerate collinear triples are
covered by the same case split. The exact checks cover six rational triangles
(including degenerate same-direction and opposite-direction collinear cases)
and verify both vertex-set equality and the support identity on 14 rational
directions (`conjecture_F.exact_checks.triangles`, `all_pass=true`).

Note: if one uses the oriented boundary edge vectors `(u, v-u, -v)` (summing to
zero), one gets `[0,u]+[0,v-u]+[0,-v]=T-T` with no translation. The brief's
`[0,u]+[0,v]+[0,v-u]` is a translate of `T-T` by `v`; translation invariance
(A1) is exactly what makes the two versions equivalent.

### Step F2 — perimeter value (proved)

By F1, (A2) and (A5):

```
f(T)+f(-T) = f(T-T) = f(Z) = f([0,u])+f([0,v])+f([0,v-u])
           = |u|+|v|+|v-u| = perimeter(T).
```

For a nondegenerate triangle `conv{p_0,p_1,p_2}` this is the usual perimeter;
for a collinear triple it equals twice the diameter of the convex hull, which
is the Cauchy perimeter of the segment. Exact checks verify
`|u|+|v|+|v-u| = poly_perimeter(T)` for all six rational triangles.

### Step F3 — triangle bound forces equality (proved)

Apply (TB) to `T` and to `-T` (which is also a planar triple and the bound is
universal over placements):

```
f(T) <= perimeter(T)/2,      f(-T) <= perimeter(-T)/2 = perimeter(T)/2.
```

Adding and using F2 gives `perimeter(T) <= perimeter(T)`, hence both
inequalities are equalities:

```
f(T) = f(-T) = perimeter(T)/2 = W_2(T).
```

This proves Conjecture F on all planar triangles without monotonicity or
continuity. Note that (TB) is inconsistent with every nonzero Fourier-3 mode
`mu_eps=(1/2+eps cos3theta)dtheta`: for the 3-4-5 triangle
`W_2=6`, `int h_T cos3theta = 18/25`, so `f_{1/2}(T)=159/25>6` and the central
reflection has `C_3=-18/25`, so `eps=-1/2` also violates (TB) on one
orientation. The exact sector integration independently reproduces Round-16
values `(C_m,S_m)` for `m=3,5,7,9,11`.

### Step F4 — convex-union valuation identity (proved)

**Lemma.** Let `K,D` be nonempty compact convex sets such that `A=K union D` is
convex (so `A=conv(K union D)`), and let `B=K intersection D`. Then

```
A + B = K + D          and          h_A + h_B = h_K + h_D.
```

Proof of set equality. Since `K,D subseteq A` and `B subseteq K,D`,
`K+B subseteq K+D` and `D+B subseteq D+K`, so `A+B = (K+B) union (D+B) subseteq K+D`.
Conversely let `k in K`, `d in D`. If `k in D`, write `k+d = d+k` with
`d in A`, `k in B`; similarly if `d in K`. Otherwise `k in K\D` and
`d in D\K`. Since `A` is convex, the segment `[k,d]` lies in `A`. Define
`S_K={t in [0,1]: p(t)=(1-t)k+t d in K}` and
`S_D={t in [0,1]: p(t) in D}`. Both are closed nonempty subsets of `[0,1]`
(`0 in S_K`, `1 in S_D`) whose union is `[0,1]`. Since `[0,1]` is connected,
there is `t_0 in S_K intersection S_D`; put `b=p(t_0) in B`. Then

```
a := (1-t_0)d + t_0 k = p(1-t_0) in [k,d] subseteq A
```

and `a+b = ((1-t_0)d+t_0 k) + ((1-t_0)k+t_0 d) = k+d`. Hence
`K+D subseteq A+B`, proving equality.

Support functions turn Minkowski sum into addition and set equality into
function equality: `h_A+h_B = h_{A+B} = h_{K+D} = h_K+h_D`. Also
`h_A(w)=max(h_K(w),h_D(w))` because `A=conv(K union D)`, so `h_B=min(h_K,h_D)`.
Because `f(A+B)=f(A)+f(B)` and `f(K+D)=f(K)+f(D)` by (A2), and `A+B=K+D` as
sets, we obtain the valuation identity

```
f(A)+f(B)=f(K)+f(D).
```

Edge cases explicitly included: nested `K subseteq D` (`B=K`, `A=D`), identical
bodies, intersection a segment, collinear overlapping segments, a point inside
a body, a segment inside a body; full-dimensional splits of rectangles and
triangles by rational lines. All 8 exact cases pass vertex/support checks
(`convex_union.all_pass=true`).

### Step F5 — triangulation induction (proved)

Let `P=conv{v_0,...,v_{m-1}}` be a convex polygon in cyclic order and fan
triangulate from `v_0`: `T_k=conv{v_0,v_k,v_{k+1}}`, `k=1,...,m-2`. Put
`P_k=conv{v_0,...,v_{k+1}}`. Then `P_k=P_{k-1} union T_k` is convex and
`P_{k-1} intersection T_k=[v_0,v_k]` is a segment (for `k=2,...,m-2`). F4
with `K=P_{k-1}`, `D=T_k`, `A=P_k`, `B=[v_0,v_k]` gives

```
f(P_k) = f(P_{k-1}) + f(T_k) - |v_0-v_k|.
```

Starting from `P_1=T_1` and using F3 (`f(T_k)=half_perimeter(T_k)`) and (A5)
for the diagonals, induction gives

```
f(P) = sum_k half_perimeter(T_k) - sum_internal |diagonal| = (1/2) perimeter(P) = W_2(P).
```

Each internal diagonal occurs in two triangle half-perimeters and is
subtracted once; each boundary edge occurs once. Exact checks on the
Pythagorean rectangles `3x4`, `5x12`, `8x15` verify the identity for `W_2`
and also for the odd-mode functional `f=W_2+(1/2) int h cos3theta dtheta`
(`triangulation.all_pass=true`). For `eps=1/2` the measure
`(1/2+(1/2)cos3theta)dtheta` is positive, and the check is an exact test of
the valuation identity for a non-W Fourier component.

### Step F6 — Hausdorff continuity extension (proved)

**Monotonicity gives Lipschitz.** Assume (A1),(A2),(A6). Translation
invariance gives `f({0})=0` (since `{0}={0}+{0}`); monotonicity gives
`f(K)>=0` after translating any point of `K` to `0`. For the Euclidean unit
disk `B`, if `d_H(K,L)<=delta` then `K subseteq L+delta B` and
`L subseteq K+delta B`. Monotonicity and additivity yield

```
f(K) <= f(L+delta B) = f(L) + delta f(B),
```

and symmetrically, so `|f(K)-f(L)| <= f(B) d_H(K,L)`. Thus `f` is
`f(B)`-Lipschitz in Hausdorff distance. Rational exact verification uses the
square body `[-1,1]^2` (`W_2=4`), for which `W_2(L+delta B_sq)=W_2(L)+4 delta`
exactly (`hausdorff_continuity.all_pass=true`).

**Polygon squeeze.** Every compact convex `K` is the Hausdorff limit of
inscribed polygons `P_n` (convex hulls of finite `1/n`-nets in `K`):
`d_H(P_n,K) <= 1/n`. Both `f` (by A3 or by the Lipschitz bound) and `W_2`
are Hausdorff continuous; `|W_2(K)-W_2(L)| <= pi d_H(K,L)` because
`W_2=(1/2) int h dtheta`. Since `f(P_n)=W_2(P_n)` by F5, passing to the limit
gives `f(K)=W_2(K)` for every nonempty compact convex planar body.

### Weakest sufficient hypotheses

- **Triangles/polygons:** (A1),(A2),(A5),(TB). No monotonicity, continuity,
  homogeneity, reflection/rotation symmetry, joint convexity or four-point
  axiom is needed.
- **All compact convex bodies:** add (A3) Hausdorff continuity, or (A6)
  inclusion monotonicity (stronger; implies A3 and Lipschitz with constant
  `f(B)`). Positive homogeneity in degree 1 follows from (A2)+(A3)/(A6).
- **Scope separation:** this is a theorem about abstract Minkowski-additive
  functionals on planar convex bodies. It does not construct a tensor spectral
  point, does not verify the source Euclidean flat law or preprint Theorem 5.3,
  and does not assert any causal/nearest-neighbour realization. Whether the
  source universal triple bound holds for a genuine spectral price is a
  separate conditional hypothesis.

---

## 2. Higher-dimensional status and obstruction

### 2.1 Planar subspaces (proved)

For any affine 2-plane `P` in `R^n` (or `R^3`), restricting `f` to compact
convex subsets of `P` gives a functional on planar convex bodies satisfying
A1,A2,A5, monotonicity/continuity (if assumed in ambient space) and the planar
triangle bound. By §1, `f(K)=half_perimeter_P(K)` for every compact convex
`K subseteq P`. This is an exact consequence of the planar theorem and is
elementary; it does not determine genuinely 3-dimensional bodies.

### 2.2 Tetrahedron difference-body obstruction (proved)

Take the regular tetrahedron in `R^3` with vertices
`(1,1,1), (1,-1,-1), (-1,1,-1), (-1,-1,1)`. Its 12 nonzero pairwise
differences are the vertices of a cuboctahedron. For the direction
`n=(1,1,1)`, the support value on `T-T` is `3-(-1)=4`; the exposed face is

```
{ (1,1,1) - v : v in T, n.v = -1 } = { (0,2,2), (2,0,2), (2,2,0) },
```

a nondegenerate triangle. Its centroid is `(4/3,4/3,4/3)`; reflecting
`(0,2,2)` through the centroid gives `(8/3,2/3,2/3)`, not a vertex of the face.
Hence the face is not centrally symmetric.

Every face of a zonotope (Minkowski sum of segments) is itself a zonotope and
therefore centrally symmetric. Thus `T-T` is **not** a zonotope and cannot be
written as a Minkowski sum of segments. In particular the planar identity
`T-T+v=[0,u]+[0,v]+[0,v-u]` has no 3-dimensional analogue, and the proposed
proof F1-F5 cannot generalize via segment decompositions. A tetrahedron also
cannot be filled by a triangulation using 2D triangles, so F5 does not apply.

### 2.3 What triangle bounds alone force or fail to force

- **Proved:** planar triangle bounds force `f=half_perimeter_P` on every
  planar compact convex body in every 2-plane.
- **Not proved by the proposed proof:** determination of `f` on genuinely
  3D bodies such as tetrahedra from triangle bounds alone. The difference-body
  route is genuinely 2D (the three edge vectors of a triangle sum to zero).
- **Superseded by `round17_higherdim` (post-Wave-1 result):** under the same
  A1,A2,A5,TB plus HL (or A6) hypotheses, `f=W_2` holds on all compact convex
  bodies in every dimension `n>=2`. The proof uses the signed-measure
  representation, planar F1-F6 on every 2-plane, the fact that odd planar
  support functions span all odd 1-homogeneous functions, hyperplane moment
  annihilation, and injectivity of the Funk transform on even measures (the
  required spherical cosine/Radon injectivity motivating the former open
  item). This lane's tetrahedral non-zonotope obstruction remains valid only
  as an obstruction to the direct segment-decomposition proof route.

Source priority: `Delta`-zonotopes for higher-dimensional simplices are
discussed in Živaljević arXiv:1307.5138; the cuboctahedron triangular-facet
fact is elementary. No novelty is claimed for the geometric facts, only for
their exact use here as an obstruction to the proposed Round-17 generalization.

---

## 3. `d=25` correction and actual threshold analysis

### 3.1 Exact inequality result (proved)

Let `g(d)=d^3-27(d-1)^2`. Exact integer arithmetic:

- `g(24)=13824-14283=-459 < 0`;
- `g(25)=15625-15552=73 > 0`;
- `g(d+1)-g(d)=3d^2-51d+28`, positive for all `d>=17` (positive root
  `(51+sqrt(2265))/6 ~ 16.43`), so `g(d)>0` for every `d>=25`;
- scan `d=2..64` confirms no solution below 25 and all `d>=25` positive.

Thus `d=25` is the first integer solution of the inequality
`d^3 > 27(d-1)^2`.

### 3.2 What the inequality does and does not prove

On the unit equilateral triangle, conditional on the source Euclidean flat law
for shared-label wires (`H_E(Y_d)=(3/2)log2 d`) and the ordinary-sum upper
bound:

```
H_E(U_d) <= (3/2)log2 3 + log2(d-1) = (1/2)log2(27(d-1)^2).
```

Therefore `H_E(Y_d) > (1/2)log2(27(d-1)^2)` whenever
`d^3 > 27(d-1)^2`, which **certifies** `H_E(Y_d) > H_E(U_d)` for all `d>=25`.
This is a sufficient condition using an upper bound on `H_E(U_d)`; it does
not compute `H_E(U_d)` and does not rule out separation for `d<=24`.

### 3.3 Rigorous lower bounds and open range

Restriction monotonicity gives two lower bounds:

- projecting party `A` onto `|0>` gives the pair wire
  `T_BC=sum_j |0>_A |j>_B |j>_C` of dimension `d-1`, so
  `H_E(U_d) >= H_E(T_BC) = log2(d-1)`;
- project onto a 2-level subspace `{0,j}` at all parties to get the 3-qubit
  `W_2` tensor; project `A` onto `|1>` to get a 2-dimensional EPR pair on
  `B,C`, so `H_E(U_d) >= H_E(W_2) >= 1`.

Hence, conditional on the source wire prices,

```
max(1, log2(d-1)) <= H_E(U_d) <= (1/2) log2(27(d-1)^2),
H_E(Y_d) = (3/2) log2 d.
```

For every integer `d>=2`, the lower bound is strictly below `H_E(Y_d)`:
`log2(d-1) < (3/2)log2 d` iff `(d-1)^2 < d^3` (true), and
`1 < (3/2)log2 d` iff `4 < d^3` (true). Therefore the rigorous lower bound
never implies non-separation. The upper-bound certificate is inconclusive for
`2<=d<=24`. The actual first separation threshold is an **open** integer in
`{2,...,25}`; it is not proved to be 25.

### 3.4 `d=3` spectral coincidence (proved exact)

The party-A Gram matrices are:

- `Y_3`: `I_3`, normalized spectrum `(1/3,1/3,1/3)`;
- `U_3`: `diag(2,2,2)`, normalized spectrum `(1/3,1/3,1/3)`.

All three labeled party bipartitions of both tensors have the same normalized
spectrum `(1/3,1/3,1/3)` and entropy `log2 3`. `H_E(Y_3)=(3/2)log2 3` is
exact (conditional wire price); the rigorous interval is
`1 <= H_E(U_3) <= (3/2)log2 3 + 1`, so whether the geometric price also
coincides at `d=3` is open. `d=3` is therefore a direct sharp test of the
central Round-17 question: identical full labeled bipartite spectra and
entropies with unknown geometric-price equality.

---

## 4. Entropy audit

### 4.1 Exact normalization and `U_2`

For a 3-party tensor `T`, `rho_A = Tr_{A^c}|T><T|/<T,T>` has normalized
squared Schmidt spectrum summing to 1. Von Neumann entropy is base-2:
`H(rho_A)=-sum_i p_i log2 p_i`. It equals `log2(flattening_rank)` only when
the spectrum is flat (uniform).

For `U_d = sum_{j=1}^{d-1}(|0,j,j>+|j,0,j>+|j,j,0>)`:
party-A Gram is `diag(d-1,2,...,2)`, trace `3(d-1)`, normalized spectrum

```
p(U_d) = (1/3, 2/(3(d-1)), ..., 2/(3(d-1)))   (d-1 copies of 2/(3(d-1))).
```

For `Y_d=sum_j |j,j,j>` the normalized spectrum is `(1/d,...,1/d)`.

At `d=2`:

```
p(U_2)=(1/3,2/3),   H(U_2) = -(1/3)log2(1/3) -(2/3)log2(2/3) = log2 3 - 2/3.
```

Exact inequality `log2 3 - 2/3 < 1`:

```
log2 3 - 2/3 < 1  <=>  log2 3 < 5/3  <=>  3 < 2^(5/3)  <=>  27 < 32,
```

true. Decimal support only: `0.918295834054489` bits, whereas
`H(Y_2)=1` bit from `(1/2,1/2)`.

### 4.2 General `d` and exact sign

```
H(Y_d) = log2 d,
H(U_d) = log2 3 - 2/3 + (2/3) log2(d-1),
H(Y_d)-H(U_d) = (1/3) log2(4 d^3 / (27(d-1)^2)).
```

The sign is the sign of

```
4 d^3 - 27(d-1)^2 = (d-3)^2 (4d-3),
```

which is strictly positive for every integer `d>=2` except `d=3`, where it is
zero and both spectra are uniform `(1/3,1/3,1/3)`. Thus `H(Y_d) > H(U_d)` for
all integer `d>=2`, `d != 3`, equality iff `d=3`. Asymptotically
`H(Y_d)-H(U_d) = (1/3)log2 d - (log2 3 - 2/3) + o(1)`, so `U_d` has smaller
entropy with leading deficit `~(1/3)log2 d`, matching Round-16's large-`d`
statement.

### 4.3 Uniform maximum and audit findings

Uniform maximizes entropy on `d` outcomes: `H(p) <= log2 d` with equality iff
`p_i=1/d` (Gibbs/Jensen). The only erroneous Round-16 entropy statement found
is `experiments/round16_separations/notes.md` lines 183-184:

> `e.g. d=2: U_2 has larger entropy`

It is corrected to: `U_2` has **smaller** entropy
`log2 3 - 2/3 ~ 0.918296 < 1 = H(Y_2)`. No explicit “`U_2` has 1 bit” claim
was found in the Round-16 files. Correct Round-16 statements preserved:
`Delta_4`/`M_2` flat spectrum `1/4` entropy `(2,2,2)` bits; `Y_d`/`U_d` spectra
differ for `d!=3` and coincide at `d=3`; entropy normalization conventions.
Full correction entries are in `correction_matrix` (`CM-ENT-01..04`).

---

## 5. Functional classification and signed-Radon hypothesis audit

### 5.1 Exact repaired theorem (proved)

Let `f` be a real-valued functional on nonempty compact convex subsets of
`R^2` satisfying:

- (A1) translation invariance;
- (A2) Minkowski additivity;
- (A5) segment law;
- (HL) sup-norm Lipschitz on the support-function span: there is `C<infinity`
  such that `|f(K)-f(L)| <= C ||h_K-h_L||_infinity` for all compact convex
  `K,L`; **or** (A6) inclusion monotonicity, which implies (HL) with
  `C=f(B)` for any fixed compact convex `B` (proof in §1 F6).

Then there is a unique finite signed Radon measure `mu` on `S^1` with zero
barycentre `int u dmu(u)=0` such that

```
f(K) = int_{S^1} h_K(u) dmu(u)      for every compact convex K.
```

The even part is forced to `mu_e=(1/2)dtheta`, so
`f = W_2 + L_nu` with `nu=mu-mu_e` odd and zero-barycentre. Positive
homogeneity (degree 1), Hausdorff continuity and uniqueness of `mu` follow.
The converse:

- every finite signed Radon `mu` with zero barycentre and even part
  `(1/2)dtheta` defines `f(K)=int h_K dmu` satisfying (A1),(A2),(A5),(HL)
  with `C=|mu|(S^1)`, and automatically (A3),(A4);
- it satisfies (A6) monotonicity **iff** `mu >= 0`.

### 5.2 Role of each hypothesis and the A3 gap

- A1 gives zero barycentre once representation is known; equivalently the
  segment law for all placements also forces zero barycentre via varying the
  segment midpoint.
- A2 gives additivity and rational homogeneity; A2+HL/A3 gives real positive
  homogeneity.
- A5 pins the even part using the Fourier coefficients of `|cos|`:
  `I_0=2`, `I_{2k}=(-1)^{k-1}2/(4k^2-1) !=0` for all `k>=1`, `I_{2k+1}=0`
  for `k>=1`; `I_1=pi/2` is nonzero and is removed by zero barycentre, not by
  `|cos|`. Thus the cosine transform is injective on finite even signed
  measures and `mu_e=(1/2)dtheta`.
- Support functions span a dense subset of `C(S^1)`: for smooth `g` and large
  `C`, `x -> |x|(g(x/|x|)+C)` is convex because spherical curvature
  `g''+g+C>=0`, so `g+C` is a support function and `C` is the support of the
  disk `CB`.
- Extending `phi(h_K)=f(K)` linearly to the span and applying Riesz requires
  boundedness in the sup norm on the span. (HL) supplies it; (A6) implies (HL).
  **Bare (A3) Hausdorff continuity on compact convex bodies is not shown by
  this proof to supply that bound.** The functions
  `h_n(theta)=2+(1/n^2)cos(n theta)` are valid support functions for every
  `n>=2` because `h_n''+h_n = 2-(1-1/n^2)cos(ntheta) >= 1 > 0`, and converge
  uniformly to the constant `2` with `||h_n-2||_infinity=1/n^2 -> 0`, while
  their curvature amplitude does not vanish: this is a sup-norm non-control
  of curvature witness, *not* an empty-interior witness. An explicit
  outside-the-cone witness is `g_n(theta)=2+(3/n^2)cos(n theta)`, for which
  `g_n''+g_n = 2-3(1-1/n^2)cos(ntheta)` has minimum `-1+3/n^2 < 0` at
  `cos(ntheta)=1` for every `n>=2`, while `||g_n-2||_infinity=3/n^2 -> 0`.
  This is a proof-gap witness, not a construction of a pathological A3-only
  functional; no counterexample to the possible existence of an A3-only
  representation theorem is claimed.
  Round-16 synthesis must either keep (A6)/HL or mark A3-only as unresolved.

### 5.3 Exact counterexamples

1. **Zero barycentre alone is insufficient:** `mu=cos(3theta)dtheta` has zero
   barycentre and even part `0 != (1/2)dtheta`; every segment has
   `f([x,y])=0 != |x-y|`.
2. **Even part correct but signed -> not monotone:**
   `mu_9=(1/2+9 cos(3theta))dtheta` has zero barycentre, even part
   `(1/2)dtheta`, and satisfies A1,A2,A5,(HL): on the 3-4-5 triangle
   `C_3=18/25`, `W_2=6`; on its reflection `C_3=-18/25` and
   `f(-T)=6-9*(18/25)=-12/25<0`. The point `(0,0)` is a vertex of `-T` and has
   `f({(0,0)})=0 > -12/25=f(-T)`, violating monotonicity. The density is
   negative where `cos3theta=-1`: `1/2-9=-17/2<0`. This refutes any reading of
   the converse that includes A6 without `mu>=0`.
3. **Round-16 atomic witness independently recomputed:**
   `nu=sum_{v in {(1,0),(0,1),(-1,-1)}}(delta_v-delta_{-v})` gives
   `F_nu(T)=3`, `F_nu(-T)=-3`, `F_nu(segment)=0`.
4. **Monotonicity iff `mu>=0`:** if `mu>=0`, pointwise `h_K<=h_L` gives
   monotonicity; conversely monotonicity on support functions plus density of
   `g+C` support functions gives `int g dmu>=0` for every nonnegative smooth
   `g`, so `mu>=0`.

### 5.4 Synthesis corrections

Round-16 phrases such as “continuous translation-invariant Minkowski-additive
planar segment-law prices are exactly `f(K)=int h_K dmu`” omit the proof's
monotonicity/span-Lipschitz hypothesis. Required wording: add “with inclusion
monotonicity (or sup-norm Lipschitz on the support-function span)”; for the
converse add “signed `mu` defines A1,A2,A3,A4,A5,(HL), and A6 iff `mu>=0`”.
Correction entries `CM-FUNC-01..05` give exact file/location/current/required
text. No silent weakening is allowed.

---

## 6. Conjecture F status and spectral-realization distinction

- The abstract convex-geometry theorem is **proved** under A1,A2,A5,(TB) and
  continuity/monotonicity for all bodies. The Round-16 status `conjectural`
  in `experiments/round16_invariants/claims.tsv` row 14 is superseded; its
  odd-harmonic reduction is no longer needed for the proof, though the exact
  finite `m=3,5,7,9,11` checks remain valid independent supporting evidence.
- The theorem is a **geometric characterization** of abstract
  Minkowski-additive prices with the triangle bound. It does **not** prove that
  a genuine tensor spectral space realizes `W_2`, that a spectral point
  exists, or that the source preprint flat law/Theorem 5.3 is correct. Those
  remain conditional/unverified and separate from this lane.

---

## 7. Source/novelty audit

Primary/current source entries with exact URLs and verified snippets are in
`data/results.json` under `source_audit`:

- Schuster–Wannerer, *Minkowski valuations and generalized valuations*,
  J. Eur. Math. Soc. 20 (2018), 1851–1884, DOI 10.4171/JEMS/801, URL
  `https://ems.press/content/serial-article-files/32306`: definition of
  valuation and center-of-mass-zero signed finite Borel measures
  `M_o(S^{n-1})`.
- Goodey–Weil, *Centrally symmetric convex bodies and the spherical Radon
  transform*, J. Differential Geom. 35 (1992), 675–688, DOI
  `10.4310/jdg/1214448262`: spherical Radon/cosine transform and central
  symmetry; equatorial characterizations in odd but not even dimensions.
- Zhang, *Centered Bodies and Dual Mixed Volumes*, Trans. AMS (1994), DOI
  `10.1090/s0002-9947-1994-1254193-9`: cosine transform injective on even
  functions.
- Schneider, *Convex Bodies: The Brunn–Minkowski Theory*, 2nd ed. 2014,
  Cambridge: Ch. 1.7 support functions, Ch. 1.8 Hausdorff metric, Ch. 5
  mixed volumes (exact theorem numbers not independently fetched; recorded
  as chapter/section locations only).
- Rogers–Shephard 1957 DOI `10.1007/bf01899997`; Chakerian 1967 DOI
  `10.1090/s0002-9939-1967-0218972-8`: difference-body theory.
- Živaljević arXiv:1307.5138: `Delta`-zonotopes as higher-dimensional
  analogues of the planar symmetric hexagon.
- OpenAI tensor-geometry preprints as recorded in `sources/round16_sources.md`
  Theorem 1.1 / Section 5.1 / Theorem 5.3: conditional premises only; no new
  verification claimed.

**Novelty verdict:** the representation theorem, mixed volumes, difference
bodies, convex-union valuations, cosine-transform injectivity on even
measures and the planar triangle zonotope are classical convex geometry. This
lane contributes the step-by-step proof audit of the proposed Conjecture F
argument, its weakest-hypothesis extraction, the tetrahedral non-zonotope
obstruction, the corrected `d=25` scope and threshold bounds, the exact
entropy correction `U_2=(1/3,2/3)`, and the exact signed-Radon hypothesis audit
with counterexamples. No broad priority or completed-theory claim is made.

---

## 8. Correction matrix (summary; full 27 entries in `data/results.json`)

All corrections are proposals for the coordinator to apply to Round-16 files;
this lane does not edit Round-16 files.

| area | entries | key required correction |
|---|---|---|
| `d=25` | `CM-D25-01..14` (report, GOAL_SPEC, STATUS, README, coordinator, separations, arithmetic_geom, tensor_foundations, adv, spec_adv) | `d^3>27(d-1)^2` is a sufficient upper-bound-certificate inequality, first integer `d=25`; actual tensor-price separation threshold is open (could be any `d in {2,...,24}` or 25; `d=3` unresolved). Rename threshold fields, add `actual_price_threshold_status="open"`, update iff/threshold wording. |
| `entropy` | `CM-ENT-01..04` | Correct `round16_separations/notes.md` “`d=2: U_2 has larger entropy`” to smaller `log2 3-2/3~0.918296<1=H(Y_2)` (exact `27<32`); add normalization note (entropy base-2 of normalized squared spectrum; equals log2 rank only if flat); record no erroneous `U_2=1 bit` text found. |
| `functional` | `CM-FUNC-01..05` | Add monotonicity (or support-function-span sup-norm Lipschitz) to classification premises; state converse gives A1,A2,A3,A4,A5,(HL) and A6 iff `mu>=0`; mark bare A3 as proof gap; no silent weakening. |
| `Conjecture F` | `CM-CF-01..02` | Change Round-16 status from conjectural/open to proved for the abstract class under A1,A2,A5+triangle bound (+A3/A6 for all bodies); retain finite odd-harmonic checks as independent evidence; distinguish abstract characterization from spectral-point existence. |
| `higher_dim` | `CM-HD-01` | Record tetrahedron difference-body non-zonotope obstruction; do not claim the planar proof extends; the contemporaneous Round-16 open/conditional status is superseded by `round17_higherdim` all-dimensional theorem under HL/A6 (obstruction remains only against the direct segment-decomposition proof). |
| `spectral_realization` | `CM-SP-01` | Keep separate geometric characterization from existence of genuine tensor spectral points/Euclidean flat law; no causal/nearest-neighbour realization claimed. |

---

## 9. Limitations, open questions, and honest negative findings

1. **No actual tensor-price threshold resolution:** conditional bounds leave
   `2<=d<=24` and `d=3` open. No matching lower bound or exact `H_E(U_d)` is
   proved. `d=25` is only the inequality threshold.
2. **A3-only functional representation gap:** the support-function-span proof
   needs (HL) or (A6); a bare-continuity representation theorem is neither
   proved nor refuted here. The support-cone witness shows the density argument
   alone does not supply the uniform bound.
3. **Higher-dimensional classification superseded:** the planar difference-body
   proof fails in `R^3` (tetrahedron cuboctahedron obstruction), but the
   later `round17_higherdim` lane proves the all-dimensional theorem under
   HL/A6 using the signed-measure representation, cosine/Funk injectivity on
   even measures and hyperplane moments. The obstruction remains only against
   the direct segment-decomposition proof; bare A3 remains a proof gap.
4. **Spectral existence remains separate:** Conjecture F is proved for
   abstract prices, not for existence of tensor spectral points or the source
   Euclidean flat law; the source triple bound is a conditional premise.
5. **Bounded evidence:** all exact scans (`d=2..64`, finite triangles,
   finite polygons, Hensel-free rational arithmetic) are supporting
   certificates; unbounded statements are proved in the text and are not
   inferred from the scans.
6. **Correction application:** Round-16 source files must actually be edited
   and manifests/claims rebuilt by the coordinator; until then the Round-16
   overclaims remain in those files. This lane records the exact matrix but
   does not apply edits outside its owned paths.

---

## 10. Reproduction

From repository root:

```bash
python3 -m experiments.round17_foundations.run_all
python3 -m pytest -q tests/test_round17_foundations.py
```

`run_all.py` writes canonical `data/results.json` and `manifest.json` with
`results_sha256`, `results_bytes`, `source_sha256` for all owned source/test
files, `command`, `test_command`, `lane`, `owner`, `round`, `prefix` and
`parameters.caps`. Manifest hashes are verified by
`python3 tools/verify_manifests.py` (`round17_hashes`).
