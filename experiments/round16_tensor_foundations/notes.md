# Round-16 Stage-A lane A1 — Tensor foundations

Owner: `round16-tensor-foundations` (lane A1, dedicated understanding phase).
Owned path: `experiments/round16_tensor_foundations/`, `tests/test_round16_tensor_foundations.py`.

This lane is a **mathematics-first reconstruction/exposition** of the Euclidean
and arithmetic tensor-geometry proofs, definitions, invariant inventory and
prioritized open-problem map. It makes **no fabricated positive discovery**.
Every local exact identity in `core.py` is a supporting check for the
reconstruction, not a substitute for it. Source claims are reconstructed with
their original hypotheses, fields and conditionality; source-audit lane A2 owns
the independent priority/version ledger (`sources/round16_*`).

Primary-source provenance (URLs and SHA-256 of the fetched `.tex`/`.md` files)
is recorded in `data/results.json` under `source_provenance`. The fetched files
are not committed. Repo context read: `context.md`, `ROUND16_BRIEF.md`,
`LANE_BOARD_ROUND16.md`, `BRIEF.md`, `sources.md`,
`sources/lane4_findings.md`, `sources/lane4_sources.md`,
`sources/round3_findings.md`, `experiments/geometry/notes.md`,
`experiments/geometry/round2_notes.md`, `experiments/geometry/*.py`,
`report.md`, `report_round3.md`.

Status labels used here: **proved** (exact local algebra/identity or explicit
finite certificate checked in `core.py`), **independently reproduced**
(re-derived from definitions/source statements), **numerically supported**
(labelled floating-point evidence; not used here for central claims),
**conjectural** (conditional/unverified/opened), **refuted** (explicit
counterexample or exact obstruction).

---

## 1. Asymptotic spectrum and restriction foundations

### 1.1 Tensors, placements, restriction, direct sum

Fix a field `k` and a finite set `J` of at least two parties. A tensor has one
finite-dimensional `k`-vector space at each party; bases are fixed and
contraction is bilinear. Restriction is the preorder
`S <= T` iff `S = (⊗_{j∈J} f_j) T` for local linear maps `f_j` (not required
invertible). Two operations combine tensors on `J`:

- **tensor product**: group corresponding factors at each party;
- **direct sum**: take the direct sum of local spaces at *every* party, so
  summands occupy disjoint blocks at every party (not the same as ordinary
  addition in fixed spaces).

Up to mutual restriction these operations make tensors a commutative semiring
([Euclidean paper `prices.tex`, §2.1], `\label{sec:spectra}`). The integer `r`
of the semiring is the diagonal tensor
`Δ_J(r) = ∑_{s=1}^r ⊗_{j∈J} e_s`; a nonzero tensor `T` of rank `R(T)` satisfies
`1 <= T <= R(T)`.

A **spectral point** `F` assigns a nonnegative real to every tensor and obeys:

1. `F(0)=0`, `F(1)=1`;
2. monotonicity: `S <= T => F(S) <= F(T)`;
3. multiplicativity: `F(X⊗Y)=F(X)F(Y)`;
4. direct-sum additivity: `F(X⊕Y)=F(X)+F(Y)`.

In particular `F(Δ_J(r))=r`. Matrix rank after flattening across a fixed
nontrivial cut of `J` is one example. The **price** is `H(T)=log_2 F(T)`
(with `H(0)=-∞`). Prices add under tensor products and cannot increase under
restriction. The spectral points form a compact space in the topology of
pointwise convergence (`prices.tex`, §2.1).

A **placement** `x=(x_1,…,x_r)` assigns the indices of `T` to sites/parties.
Write `H(T;x)` after grouping indices at each site. For a nonempty `S ⊆ J`,
`Δ_S(q)` is the diagonal sharing a `q`-valued label among parties in `S`, with
one-dimensional spaces elsewhere. For `a != b`, the two-party diagonal
`E_{ab}(q)=Δ_{\{a,b\}}(q)` is a **wire** of dimension `q`. Define
`δ(S)=H(Δ_S(2))`, `d(a,b)=H(E_{ab}(2))`. Comparing powers of `q` with powers
of two gives `H(Δ_S(q)) = δ(S) log_2 q` (`proved` from restriction comparing
diagonal sizes; `prices.tex` §2.2).

For every spectral point, `d` is a pseudometric: the triangle inequality comes
from joining two wires at a common endpoint. A diagonal restricts to a wire
between any two of its parties. Conversely a tree joining the sites of `S`
(possibly through auxiliary vertices) produces `Δ_S(2)` from binary wires by
local label-equality maps, giving the basic span-price bounds
`diam(S) <= δ(S) <= ∑_{ab in tree} d(a,b)`.

Moving the `i`-th index from `x_i` to `y_i` by a wire of dimension `q_i` and
contracting both ends gives the transport inequality
`|H(T;x)-H(T;y)| <= ∑_i d(x_i,y_i) log_2 q_i`. Sites at zero distance may be
identified; a nonzero tensor with all indices at one site has price zero.

A **spectral space** is a metric space with prices `H(T;x)` for all finite
placements over `k`, compatible under trivial slots, with binary wire price
equal to distance, and such that on each finite `S` of positive diameter all
prices have the form `H(T;x)=δ(S) log_2 F_S(T)` for one spectral point `F_S`
on `S`. Multiplying prices/distances by a positive constant gives another
spectral space.

**Normalization on subsets** (`prices.tex`, §2.3): if `F` is a spectral point
on `J` and `S⊆J` has `e=δ(S)>0`, then `G^{1/e}` (where `G` extends `F` by
trivial slots) is a spectral point on `S`; `e=0` forces `G(T)=1` for nonzero
`T`. The proof for additivity passes through `(U⊕V)^{⊗n}` grouped by the
number of `U`-factors and lets `n→∞`. This is the normalization used to
compare a price with `δ(S) log_2 F_S(T)`.

**Ordinary sums** (`prices.tex`, eq. `eq:price-ordinary-sum`): if several
tensors `T_i` with identical output spaces are added in the output space, then
`H(∑_i T_i) <= δ(S) log_2 ∑_i 2^{H(T_i)/δ(S)} <= max_i H(T_i) + δ(S) log_2 m`.
This estimate is crucial for graph tensors and arithmetic geometry.

**Closure at fixed placement** (Lemma `lem:spectral-closure` /
`lem:border-test`): if `H(U;x)<=B` on a set `A` of tensors in a fixed format,
the same holds on the Zariski closure; proof expands `T^{⊗n}` in monomials
and applies the ordinary-sum bound. The passage between strict spectral
inequality and restrictions is Strassen's comparison theorem (Lemma
`lem:spectral-comparison`): if `F(X)<F(Y)` at every spectral point, then
`K Y^m >= X^m` for every `m` and some fixed `K`. This is the abstract engine of
the asymptotic spectrum.

### 1.2 Flattenings, matrix multiplication, rank hierarchy

For a nonzero tensor `T` and a nontrivial cut `U|V` of its parties/legs, the
**flattening** is the matrix with rows indexed by a basis of the `U` space and
columns by a basis of the `V` space. Its rank is a spectral point on the fixed
party set (`prices.tex`, §2.1). For a linear subspace `C <= GF(2)^n` of
dimension `k`, with `T_C = ∑_{x∈C} |x>` (0/1 amplitudes supported on `C`),
the cut genus is the binary-matroid connectivity function
`log_2 rank(T_{C,U|V}) = dim proj_U C + dim proj_V C - k = λ_M(U)`
(Oxley Def. 8.1.1; Van den Nest–Dür–Vidal–Briegel special case; proof in
`sources/lane4_findings.md` F6). Fields must not be conflated: the support
code is over GF(2) while flattening matrix rank is over C/Q.

**Matrix multiplication tensor** (`mm_intro.tex`):
`T_n = ∑_{i,j,k=1}^n e_{ij} ⊗ e_{jk} ⊗ e_{ki}`. Grouping corresponding
factors gives `T_n^{⊗j} ≃ T_{n^j}`. Exact rank `R(T_n)` is the minimum number
of products in a bilinear algorithm; geometric **border rank** allows `T` to
lie in the Zariski closure over `\overline F` of tensors of rank at most `r`;
**asymptotic rank** over `F` is `R_asy(T) = lim_j R_F(T^{⊗j})^{1/j}` (the
limit exists by submultiplicativity). These are distinct: at `t=1`,
`R(T_2)=7` (Strassen 1969 upper, Winograd 1971 lower), border rank
`\underline R(T_2)=7` (Landsberg 2006), while `R_asy(T_2)=2^{ω_F}` and known
algorithms give `ω_F < log_2 7`, so asymptotic rank is strictly smaller than
exact/border rank. `ω_F = inf{s : T_n computable in O(n^s)}`.

A **graph tensor** is the product of edge wires on a graph with specified edge
dimensions. In the Euclidean price its price is exactly the sum of edge
lengths times `log_2` of the dimension (`euclid_intro.tex` §1.1). This is the
bridge from networks to Euclidean geometry.

### 1.3 Strassen support functionals, quantum functionals, slice rank

Strassen introduced the asymptotic spectrum and support functionals to study
asymptotic restriction (`prices.tex` §1, `intro.tex` §1.3; Strassen 1988,
1991). CVZ (2017/2023) constructed quantum functionals `F_θ(T)=2^{E_θ(T)}`
over C, which are universal spectral points; `\tilde R` and `\tilde Q` are the
max/min of spectral points (CVZ Theorem 1.1, Prop 1.6; `sources/lane4_sources.md`
S17). **Slice rank** is a non-multiplicative upper/lower-rank-related quantity
used in cap-set/slice-rank methods; asymptotic slice rank relates to quantum
functionals. `QMF/QMC` (Cui–Freedman–Sattath–Stong–Vazirani) shows tensor
network cut bounds are not always tight; `QMF=QMC` when all edge capacities are
powers of a common integer. None of these sources gives a computable spectral
point on a general tensor; the Euclidean construction is different in that it
produces a compatible price system with a prescribed metric law.

---

## 2. Euclidean tensor geometry

### 2.1 Normalized mean width and planar formula

For a finite nonempty `S` in a real Hilbert space `K`, let `W(S)` be the
**normalized mean width** of its convex hull: the average projection length
over uniformly distributed directions in the affine span, scaled so that a
segment has its own length and a singleton has width zero. Equivalently, for a
standard Gaussian `g` in the finite-dimensional span of `S`,
`W(S) = sqrt(2π) E max_{s∈S} <g,s>` (translation invariant; Gaussian
expression unchanged by isometric embedding into higher dimension). Equivalently,
for a convex planar polygon, `W(S) = (1/2) ∫_0^π width_θ(S) dθ = half the
perimeter of `conv(S)`. For a triangle this is `(d_AB+d_BC+d_CA)/2`; for a
segment it is its length; for a singleton it is 0. These definitions and
normalizations are from `euclid_intro.tex` and `euclid_ew.tex` §5.2.

Our exact supporting code verifies on 5 rational polygons that the
half-perimeter formula agrees with the exact Cauchy edge-projection integral,
verifies the antiderivative breakpoint identity `(a²+b²)/r = r` via squarefree
radicals for 7 rational edge vectors, and checks translation invariance,
positive dilation equivariance, hull-inclusion monotonicity and intersecting
submodularity. All are exact, not quadrature.

### 2.2 Formal statements and hypotheses

**Theorem 1.1 (Euclidean prices; `\label{thm:main}`).** Let `k` be any field and
`K` any real Hilbert space. There is a compatible assignment `H(T;x)` to every
tensor over `k` and every placement `x` of its indices in `K` such that:

1. a binary wire between `u` and `v` costs `||u-v||`; more generally
   `H(Δ_S(q)) = W(S) log_2 q` for every nonempty finite `S⊂K` and integer
   `q>=1`;
2. for each finite `S⊂K` of positive diameter there is a spectral point `F_S`
   with `H(T;x) = W(S) log_2 F_S(T)` for every tensor placed in `S` (grouping
   indices at each site and adjoining 1-dimensional factors at unused sites);
   compatibility means enlarging `S` leaves `H(T;x)` unchanged;
3. for each nonzero `T`, the price depends on `x` only through the labeled
   distances `||x_i-x_j||`, and `H(T;t x) = t H(T;x)` for `t>=0`.

**Theorem 1.2 (Existence of spectral flats; `\label{thm:flats}`).** Over every
field there is a spectral flat of every positive finite dimension. (A spectral
flat is a copy of `R^d` with compatible spectral prices whose binary wires
cost Euclidean lengths.)

Supporting numbered results in the same paper:

- **Theorem 3.1 (Exact extension; `\label{thm:extension}`)**: given a spectral
  point `F` on `J` and `a!=b`, any `λ_a,λ_b>=0` with
  `λ_a+λ_b=d_F(a,b)` extends to a new party `p` with `d(a,p)=λ_a,d(p,b)=λ_b`;
  moreover `g_F(w)=min_{F' extends F} ∑_i w_i d_{F'}(p,i)` for width profiles
  `w`. This is the interpolation/star principle.
- **Proposition (joint convexity of placement; `\label{prop:joint-convexity}`)**
  and **Corollary (geodesic extension; `\label{cor:spectral-geodesic}`)**:
  moving indices along geodesics makes the price jointly convex in the
  positions.
- **Theorem 4.3 (Curvature; `\label{thm:geometry}`)**: every complete geodesic
  spectral space is CAT(0) (nonpositive curvature in the Alexandrov sense);
  every spectral space embeds with prices into such a Hadamard spectral space.
  Proof uses shifted crossing identity (`thm:crossing`), norm rigidity
  (`lem:norm`), Busemann convexity of distances and the squared midpoint
  inequality `d(z,x)^2+d(z,y)^2 >= 2d(z,m)^2 + (1/2)d(x,y)^2`.
- **Lemma 5.1 (`lem:homogenization`)**: every spectral flat admits a
  compatible system with the same wire distances that is translation
  invariant, jointly convex and positively homogeneous.
- **Proposition 5.2 (Copying a common label; `lem:submod`)**: if `T` carries
  the same `q`-valued basis label at every site of finite nonempty `I` and
  `T'` appends a copy at `z∉I`, then
  `H(T') <= H(T) + (δ(I∪{z}) - δ(I)) log q`. In particular `δ` is submodular
  on intersecting finite sets (`δ(A∪B)+δ(A∩B) <= δ(A)+δ(B)` for
  `A∩B != ∅`). Proof: extend to an algebraic closure, construct
  `T'⊗Δ_I(q)` from `T⊗Δ_{I∪{z}}(L)` with `L=2r(q-1)+1` by coefficient
  extraction/interpolation, impose `g=h+∑_{j>=2}v_j-(r-1)v_1`, then use two
  localized Laurent degenerations (`(g-h)^2` and
  `∑_{j>=2}v_j²-(r-1)v_1²`) and the spectral closure lemma; tensor-power and
  `q^m` asymptotics turn `log L ~ log q` into the bound.
- **Theorem 5.3 (Mean width of a shared label; `thm:flatlaw`)**: if `R^D`
  embeds isometrically in a spectral space, then for every nonempty finite
  `V⊂R^D`, `δ(V)=W(V)`, and the price of a common `q`-valued label is
  `(log_2 q) W(V)`.
- **Theorem 6.1 (`thm:hilbert`, isometry-invariant spectral prices on Hilbert
  space)**: assuming spectral flats in every finite dimension, for every real
  Hilbert space `K` there is a compatible system with wire distance the Hilbert
  distance, jointly convex and homogeneous, depending on labeled distances
  only.
- **Section 5.1 diagonal extraction**: three identity wires of dimension `n`
  around a triangle supply a diagonal of size `n^{2-o(1)}` using a
  3-AP-free set `B⊂[floor(n/3)]` of size `n^{1-o(1)}` (Behrend): retain
  coordinate pairs with `j-i ∈ B`, `k-j ∈ B`, `k-i ∈ 2B`; the two consecutive
  differences must be equal and each surviving triple is determined by any
  pair. This yields `2δ({a,b,z}) <= d(a,b)+d(b,z)+d(z,a)`.

### 2.3 Proof architecture and scope boundaries

**Part I — geometry from algebra.** Wire prices of any spectral point satisfy
the triangle inequality (join wires). Exact extension (Theorem 3.1) inserts a
new site at a prescribed point along an interval. Exterior-algebra
calculations (`eq:wire-exterior`, `eq:wire-binomial`, `lem:wire-one-index`)
show joint convexity in a common parameter. A shifted crossing identity
(`thm:crossing`) bounds wire prices in a quadrilateral and gives nonpositive
curvature (Theorem 4.3), via rank rigidity and a squared midpoint inequality;
this supports the Hadamard spectral extension.

**Flat law (Theorem 5.3) proof structure.** (i) Copying at one point makes the
price of a convex-hull vertex set independent of an extra leg inside the hull;
write `δ(K)` for a polytope `K`. (ii) Homogenization and Minkowski
subadditivity give Lipschitz continuity in Hausdorff distance. (iii) Segment
additivity `δ(K+[0,v])=δ(K)+||v||` from `lem:submod` telescoping and
subadditivity. (iv) For a triangle `T`, the wire extraction gives
`δ(T)<=per(T)/2=W(T)`, and
`δ(K)+2W(T)=δ(K+T-T) <= δ(K+T)+W(T) <= δ(K)+2W(T)` gives
`δ(K+T)=δ(K)+W(T)`. (v) Triangle support functions are uniformly dense in
`C(S^{D-1})` (`lem:triangle-density`), so arbitrary polytopes reduce to
Minkowski sums of scaled triangles; Hausdorff Lipschitz continuity and
homogenization identify `δ=W` at scale 1 (and both endpoints of
`δ(tK)/t`). The factor `log q` follows from diagonal scaling.

**Theorem 1.1 / Hilbert construction.** Theorem 1.2 supplies spectral flats in
arbitrarily large finite dimensions `N`. On each flat, Lemma 5.1 gives
translation-invariant homogeneous prices and the transport bound bounds
`|H_N(T;x)-H_N(T;y)|` by `∑ b_i ||x_i-y_i||`. For any finite family of
congruent-placement comparisons in a finite-dimensional subspace `E⊂K`, a
Gaussian `N×m` matrix `A=G/sqrt(N)` gives prices with variance `O(1/N)` (via a
rotating-Gaussian variance identity) and polar factor `J=A(A^*A)^{-1/2}` nearly
isometric; for large `N` a single `J` makes all comparisons within `ε`.
Passing through a subnet over an increasing family of comparisons and
`1/q` tolerances yields one price system `H` on `K`; compactness and
Theorem 5.3 give the spectral-point axiom on each `S` (by exponentiating
`H/W(S)` and closedness of the spectrum under pointwise limits).

**Where the proof stops for general tensors.** The explicit formula
`H(Δ_S(q))=W(S)log q` holds for diagonals and, by additivity, for tensor
products of wires and shared labels. For a general tensor `T`, Theorem 1.1
only gives `H(T;x)=W(S) log_2 F_S(T)` for an unspecified spectral point `F_S`.
The natural **cut-integral heuristic** — average `log_2` flattening rank over
hyperplane cuts (or thresholds of a Gaussian direction) — computes wire
lengths and mean width for diagonal/wire tensors, but **fails additivity for
direct sums**: for `U` a horizontal wire and `V` a vertical wire at the four
corners of a square, the vertical and horizontal cut log-ranks are `(2,1)` and
`(1,2)`; each geometric mean is `sqrt(2)`, but on `U⊕V` it is
`sqrt(3·3)=3 != 2 sqrt(2)` (`euclid_intro.tex` §1.1). Hence the cut integral
is refuted as a general spectral point. The construction of `F_S` is
nonconstructive (spectral flats, CAT(0), concentration); no wire/geometry
formula for an arbitrary nonlinear tensor follows.

**Formalization scope (Lean docs 379).** Lean constructs prices over every
field for indices in finite-dimensional Euclidean space; a bit shared by two
sites costs their distance; on a **finite-dimensional convex Euclidean chart
in a CAT(0) space with jointly convex diagonal prices**, Lean proves that a bit
shared among a nonempty finite set costs the normalized mean width of their
convex hull (half the perimeter for three sites). The paper's extension to
**infinite-dimensional real Hilbert spaces remains unformalized**. The
mathcommunity page explicitly warns that nobody has checked whether the Lean
statements say what the papers claim. Thus:
- proved/formalized: finite-dimensional convex CAT(0) chart mean-width law and
  wire costs;
- unformalized: full Theorems 1.1/1.2/5.3, infinite-dimensional extension,
  spectral-flats construction, nonpositive-curvature proof from scratch.

### 2.4 Exact negative control and supporting checks

For the tripartite EPR/GHZ normal form with `e_ij` pair bits and `g` triple
bits, the local Schmidt ranks are `s_A=e_AB+e_CA+g` (cyclic). The Euclidean
price on a placement with distances `d_ij` is
`∑_{i<j} e_ij d_ij + g(d_AB+d_BC+d_CA)/2 = ∑_{i<j} d_ij (s_i+s_j-s_k)/2`.
This is verified exactly (`proved`) for all 256 count grids in
`{0,1,2,3}^4` and 4 rational distance triples. Therefore the Euclidean price is
a function of `(s_A,s_B,s_C)` and distances only; the null direction
`(e_AB,e_BC,e_CA;g) -> (e+u,e+u,e+u;g-2u)` preserves all `s_i`, all Euclidean
prices, and changes the tripod price by `2u/3` (`proved`). At scale `t`:
Rule 90 (`g=2t,e=0`) and Rule 102 (`e=(t,t,t),g=0`) both have
`s=(2t,2t,2t)` and Euclidean price `6t` for leaf distances 2, so Euclidean
geometry cannot separate them. This is the central negative control preserved
here.

The general identity with arbitrary pair/triple prices
`p∑e + c g = (p/2)∑s + (c-3p/2)g` is exact (`proved`); it explains why
`c=3` cancels the `g` dependence while `c=8/3` leaves `-g/3`.

---

## 3. Matrix multiplication and the tripod construction

### 3.1 The nine-fourths preprint claim and rank corollaries

The Nov 24, 2026 preprint `The matrix multiplication exponent is nine fourths`
states (Theorem 1.1, `\label{thm:square}`): over every field `F`, for formal
arithmetic circuits (inputs independent variables, constants in `F`, gates
add/subtract/multiply/divide by nonzero rational functions, outputs formal
identities over rational functions), the square exponent is `ω_F=9/4`. It
claims a matching lower bound: every `n>=2` requires at least
`ceil(n^{9/4}/2)` multiplication or division gates, even with linear
operations free. Corollary `cor:tight`: geometric border rank of `T_n` is at
least `n^{9/4}` and asymptotic rank over `F` equals `n^{9/4}`. Corollary
`cor:rectangular`: border and asymptotic rank of `T_{a,b,c}` at least
`max{ab,bc,ca,(abc)^{3/4}}`, and `1/2 <= α_F <= 2/3`.

The `9/4` **upper bound** was independently exposited over C by OpenAI
(Oct 2, 2026) and over every field by Amanov–van den Berg–Zuiddam, following
Lü's characteristic-free separation step; Pass and Doğan give independent
upper-bound expositions; Li's ECCC report and diaries cover the upper bound.
The `9/4` **lower bound** was not independently verified in the sources
audited by lane 4. Keep all `9/4`-specific numerical claims conditional or
parameterized by `ω_F`.

**Lean scope (docs 107, 379).** Lean proves the exact square exponent
`ω(F;1,1,1)=9/4`, dual `α(F)=1/2`, the rectangular formula, that allowing
division preserves the square exponent, and that any circuit has at least half
the tensor rank in multiplication/division gates. The pointwise
`ceil(n^{9/4}/2)` gate bound at each `n` remains unformalized. Mathcommunity
again warns statements have not been human-checked.

### 3.2 Tripod principle, `D_*(a)`, and extra structure

**Proposition (`prop:tripod`, Tripod principle).** Over an algebraically closed
field, place three sites at pairwise distances `a_i+a_j` (`i!=j`, `a_i>=0`).
Their common-label rate `D(a)` satisfies
`D(a) >= D_*(a) := a_1+a_2+a_3 - (a_1^{-1}+a_2^{-1}+a_3^{-1})^{-1}`,
with the reciprocal term zero when any `a_i=0`. If three infinite rays in a
spectral space form a metric tripod with origin `O` and prices are homogeneous
under radial dilation, and site `i` is placed on ray `i` at distance `a_i`
from `O`, then: if `D(a)-D_*(a)` vanishes at one positive triple, it vanishes
at every positive triple; the same holds if the defect tends to zero as one
arm tends to infinity with the other two fixed positive.

At `(1,1,1)`: `D_*=3-1/3=8/3`. For comparison, the Euclidean mean width of
the three leaves (pairwise distances 2, equilateral side 2 triangle) is
`3`. Thus the extra structure is a **metric tripod** with a branch point at
distance 1 from each tip plus radial price homogeneity; pairwise leaf
distances alone do not select the functional. In the Euclidean plane there is
no point at distance 1 from all three vertices of the side-2 equilateral
triangle (circumradius `2/sqrt(3)>1`). The Euclidean flat and the tripod have
the same three leaf distances but different spectral extensions (`D=3` vs
`D=8/3`). Our exact algebra verifies `D_*=sum(a)-h` with
`h=(∑a_i^{-1})^{-1}=1/3` at `(1,1,1)`, strict `D_*<W_E=sum a_i` for rational
positive triples, homogeneity, and the rectangular decoder chain
`c+(3/4)(a+b) <= c+a+b-ab/(a+b) <= D_*(c,a,b)`.

The normalization for `T_n`: three tips of a unit-arm tripod are at pairwise
distance 2, and each of the three matrix indices is shared by two tips, so
`T_n` has price `6 log n`. A rank-`r` decomposition supplies it from a shared
label with `r` values; if that label price is `D=8/3`, monotonicity gives
`(8/3) log r >= 6 log n`, hence `r >= n^{9/4}`. Equivalently the ratio
`6/(8/3)=9/4` is the lower-bound exponent.

### 3.3 Conditionality / proof architecture of contact

The equality `D(1,1,1)=8/3` is **not** an independent Euclidean functional and
is **not** an unconditional basic inequality from `prop:tripod`. The first
assertion of `prop:tripod` is only a *lower bound* `D >= D_*`; to turn it into
a rank lower bound `r >= n^{6/D}` one needs an upper bound `D <= 8/3`, i.e.
contact/equality. The preprint obtains contact inside a **proof by
contradiction**:

1. `thm:square` assumes `ω_F < 9/4`.
2. `thm:sync` (Synchronization; `sync.tex`): under `ω_F<9/4`, for polynomial
   tensor families `U_1,…,U_a` with common base/openings, the generic assisted
   costs with independent parameters `s_i` agree with the diagonal parameter
   `s` (`β_H^{gen}(⊗ U_i(s_i)) = β_H^{gen}(⊗ U_i(s))`). Proof pins parameters
   above one residue using Gauss lifts and a valued price, then shows a
   nonconstant minimizing-site motion would contradict `thm:motion`.
3. `thm:motion` (Rigidity of analytic motion; `motion.tex`): a nonconstant
   analytic family of minimizing sites satisfying disk comparisons forces
   exact rank `>= n^{9/4}` for each `n`.
4. `sec:boundary` (decoder with short rows, `lem:secondary`) produces the
   rectangular lower bound and boundary behaviour; `sec:contact`
   (`thm:profile-rigidity`, energy/radial contraction, directional integral
   comparison) propagates the boundary equality/zero-defect to the homogeneous
   tripod and yields `D(1,1,1)=8/3` (`\label{sec:contact}`), contradicting
   `ω_F<9/4`.

Thus the status is:

- `ω_F <= 9/4`: independently exposited upper bound (over every field).
- `ω_F >= 9/4` and `D(1,1,1)=8/3` as a spectral contact value: preprint claim
  produced by contradiction; **conditional / not independently verified** in
  our sources. After accepting Theorem 1.1's spectral-space construction, it
  would be an unconditional value in that constructed spectral space.
- All calibration comparisons must be parameterized by `ω_F` (or explicitly
  labeled conditional); the `t=1` exact rank comparison `4` vs `7` and the
  asymptotic comparison `2` vs `ω_F` are the correct statements.

Our supporting code verifies the exact rational algebra of `D_*`, the defect
`1/3` at unit arms, the chain in the decoder, `6/(8/3)=9/4`, and calibration
tripod/Euclidean prices at `t=1..6`, while keeping the contact/omega status
explicitly conditional in claims and notes.

---

## 4. Arithmetic tensor geometry and simultaneous adelic comparison

### 4.1 Arithmetic tensor geometry (`Arithmetic-tensor-geometry`, Dec 11, 2026)

**Model.** Place tensor factors at points of a plane. A shared index has cost
half the perimeter of the convex hull of its points times `log_2` of the number
of possible values; a wire between two points costs their distance; costs add
under tensor product. For a product `Y` of shared indices, write `w(Y)` for this
weighted wire length. Fix `Y` and write
`Y^{⊗n} = Z_n + G_n + L_n`, where `Z_n` is a sum of `2^{o(n)}` tensor
restrictions of products of wires on `S`, the entries of `Z_n` are integer
multiples of `2^{-b_n}` (`b_n>=0`), `G_n` has entries in `2^{q_n}Z`
(`q_n>=1`), `b_n/q_n -> 0`, and `||L_n||_F/||Y||_F^n -> 0`. Then some product
has weighted wire length at least `n w(Y)-o(n)`. For `n` bits shared among the
vertices of a unit equilateral triangle this is at least `3n/2-o(n)` bits of
wire capacity in some summand.

**Numbered results (labels in `arith_main.tex`).**

- **Theorem 1.1 / `thm:geometric-cost` (`prop:planar-cost`) — Planar spectral
  functionals and the two-error bound.** There exist compatible ordinary
  spectral functionals `H` on complex tensors at nonempty finite sets `S` in
  the Euclidean plane with `H(D_I(d)) = Δ(I) log d` for `∅!=I⊆S`. For
  `Δ(S)>0`, `H` on `S` has the form `Δ(S) log φ_S`, where `φ_S` equals one on
  nonzero simple tensors, zero on the zero tensor, is monotone under
  restriction, multiplicative under tensor product, additive on direct sums
  with separate blocks, and obeys the normalized restriction relation with
  `Δ(I)/Δ(S)` exponents. `P=P_2` is the pointwise supremum over all such
  complex systems on the whole plane. For `Y=Z+G+L` as above,
  `(1-α-β)(P(Y)-P(Z)) <= (α+β) diam(S) log D_Y + Δ(S) log 3` whenever
  `α+β<1`, where `D_Y` counts all entries, `α=log(1+3||L||_F/||Y||_F)`,
  `β=b/(b+q)`.
- **Corollary `cor:no-saving` — Lower bound per copy.** Under the stated
  asymptotic regime `b_n/q_n->0` and `||L_n||/||Y||^n->0`,
  `liminf_n P(Z_n)/n >= w(Y)`. If `Z_n` is a sum of `2^{o(n)}` restrictions of
  wire products, the largest weighted wire length is at least
  `n w(Y)-o(n)`.
- **Theorem `thm:robust-cut-rank` — Rank under a norm error and a divisible
  error.** For `Y=Z+G+E` with `Z∈2^{-b}Z`, `G∈2^qZ`, `||E||_F <= ε||Y||_F`
  (`0<=ε<1`), and a cut with flattening rank `r` of `Y`, the flattening rank
  `R` of `Z` satisfies
  `R >= (1-ε²) r (q - log_2(1+ε/sqrt(1-ε²)))/(q+b)`. Proof finds an identity
  block with small relative error, separates divisible contributions via a
  nonzero minor expansion, and compares a divisibility lower bound with a
  singular-value upper bound.
- **Theorem `spatial:thm:flatlaw` — Flat diagonal law.** If a convex subset of
  `R^D` embeds isometrically in a spectral space, then on every nonempty finite
  `V` in it, `δ(V)=Δ(V)=W(V)=sqrt(2π) E max_{v∈V} G·v`. The proof uses first
  variations at relative interior points, an ultralimit (`prop:plane`) and
  Theorem 5.3 of the Euclidean paper; reverse direction by copying from nearby
  hull points and a Gaussian maximizer/tie-null-set argument. This is an
  independent reconstruction of the planar/mean-width law for arithmetic
  functionals.
- **Lemma `spatial:lem:triangle-upper`**: even for three points in a general
  spectral space, `2 δ({a,b,c}) <= d(a,b)+d(b,c)+d(c,a)`, by the coherent
  diagonal extraction from three wires with Behrend progression-free sets.
- **Theorem `modular:thm:diagonals` — Lower bound at high precision.** If a
  modular `k`-flat exists and `Y_m` is a product of shared labels on fixed
  terminals with `O(m)` bits and value `w_m`, and `A_m` has spectral bound
  `c_m` on terminals with `||Y_m-A_m||_∞=2^{-ω(m)}`, then `c_m >= w_m-o(m)`.
  For `Y_m=A_m+P_m+N_m` with `P_m∈D^{ceil(λ_m m)}Z`, `||N_m||_∞<=D^{-λ_m m}`,
  `D^{h_m}N_m` integral, `c_m + Δ(S) log_2(2+h_m) >= w_m-o(m)`. The
  denominator term is necessary: the rank-one example `A_{ij}=L^{i-j}` has
  small error with `h_m=m²(J-1)`, giving the full leading term.
- **Little Coppersmith–Winograd comparison.** On the unit equilateral triangle
  `Y=D_{\{x,w,y\}}(d)` and
  `U = ∑_{j=2}^d (e_1⊗e_j⊗e_j + e_j⊗e_1⊗e_j + e_j⊗e_j⊗e_1)`, both `Y` and
  `U` have rank `d` across every nontrivial cut (rows at any one point are
  nonzero and have disjoint supports). `U` is a sum of three wires with a fixed
  vector at the third point, so the ordinary-sum bound gives
  `P(U) <= log_2(d-1)+(3/2)log_2 3`, while `w(Y)=(3/2)log_2 d`. Our exact
  supporting check verifies the cut ranks `=d` for `d∈{3,4,5,25}`, the explicit
  `3(d-1)`-term decomposition, and that the strict inequality
  `27(d-1)^2 < d^3` first holds at **d=25**. Thus cut ranks miss the mean-width
  obstruction; the separation is asymptotic (`d` large), with upper-bound-certificate
  comparison inequality threshold `d=25` for this epsilon-free price comparison.
  This is NOT the actual tensor-price separation threshold: the comparison does
  not prove `P(U)` equals the wire upper bound, and the actual separation
  threshold for `2 <= d <= 24` (including `d=3`) is open.

**Higher-dimensional extension obstruction (recorded correction).** The planar
classification/proof route does not extend automatically to `d>=3`: the
difference body `T-T` of a tetrahedron is a cuboctahedron whose exposed face
in direction `(1,1,1)` is a non-centrally-symmetric triangle; every face of a
zonotope is centrally symmetric, so `T-T` is not a zonotope and cannot be a
Minkowski sum of segments. Hence the planar 3-segment identity has no 3D
analogue and a tetrahedron cannot be triangulated internally by 2D triangles.
What is proved is the planar-subspace restriction (`f=half_perimeter_P` on every
affine 2-plane `P` inside `R^n`); classification on genuinely 3D convex bodies
remains open/conditional on an additional spherical cosine/Radon injectivity
and density lemma. The planar proof is not claimed to extend to `n>=3`.

**Hypotheses/gaps.** The arithmetic theorem is an asymptotic lower bound for
approximating a *product of shared labels* by a *sum of subexponentially many
wire-product restrictions* under **two simultaneous errors** (dyadic
denominator bits and entrywise divisibility), with either a small relative
Frobenius error or a high-precision infinity-norm error plus a denominator-term
`h_m`. It gives no formula for an arbitrary nonlinear tensor; the ordinary-sum
bound only bounds `P` on the sum of three wires. The two-error model is
stronger/different from ordinary approximation; no general reduction from
exact rank/flattening bounds to it is given. Formalization scope (Lean 382):
Lean proves Schanuel/period/transcendence and subspace theorem results; the
Comparator statements **do not cover the papers' general tensor bounds or
adelic comparison of Hodge filtrations**.

### 4.2 Simultaneous adelic comparison (`Simultaneous-adelic-comparison...`, Dec 14, 2026)

**Definitions.** Fix `\overline Q`. A **geometric tensor functional** uses the
trivial valuation and is homogeneous of degree one under positive dilation of
the points. For a prime `p` and scale `λ>0`, a **local tensor functional** at a
place `v|p` uses the valuation `-λ log|·|_v`, with `|p|_v=p^{-1}`. For a
number field `K` and a place `v` over `v_0` of `Q`, use weights
`n_v=[K_v:Q_{v_0}]/[K:Q]`, including at infinity. The archimedean size is
`h_∞(T) = (1/[K:Q]) ∑_{σ:K↪C} log ||σ T||_F` (invariant under enlarging `K`).
A **tensor functional** `Π` assigns a real to each nonzero placed tensor and
`-∞` to zero, obeys:

1. values add under products, `Π(c)=-val(c)` for scalars;
2. an integral map at a point cannot increase the value;
3. direct sum on `S` has value `soft_{W(S)}` of the summand values, where
   `soft_w(a_1,…,a_m)=w log ∑ e^{a_j/w}`, `soft_0=max`.

**Theorem `thm:A3` (Simultaneous adelic comparison).** There is a geometric
tensor functional `H` over `\overline Q` and, for each prime `p`, a Borel
probability law on pairs `(v,P_1)` of a place `v|p` and a local functional of
scale one. On every number field `K` the induced place has distribution
`(n_w)_{w|p}`. For each pair in the support, the scaling formula
`P_λ(T;x)=λ P_1(T;x/λ)` gives a local functional of scale `λ`, continuous in
`λ` for pointwise convergence. For every nonzero integral placed tensor `T`
and every `λ>0`:

- `P_λ(T) <= H(T)` on the entire support at each prime, simultaneously for all
  `T` and `λ`;
- `∑_p E_{λ,p}[H(T)-P_λ(T)] <= λ h_∞(T)`.

For an integral scalar `c!=0`, loss is `-λ log|c|_v`, giving equality in the
sum by the product formula (our exact formal check verifies finite/archimedean
prime-log coefficients sum to zero on 5 rationals).

**Example `diag(1,p^m)`.** Place the two indices of the opening matrix at
distance 1. Unimodular row/column maps and inverses are integral at every
prime; projecting off zero rows/columns integrally leaves a direct sum of the
`d_j`. Thus `H(T)=log q` and `P(T)=log ∑_j |d_j|_p^λ`, proving the bound.
`diag(1,p^m)` with `m>0` has loss `log(2/(1+p^{-mλ}))` at `p` even though its
entries are relatively prime. Our exact check verifies this rational
inside-log identity for three local examples.

**Gaps/scope.** The adelic theorem is for nonzero tensors with algebraic
integer entries over number fields and all places simultaneously; the Lean
scope 385 explicitly does **not** cover the main results of the adelic /
Hodge-filtration paper (Lean 385 only proves Beal's conjecture and FLT), and
scope 382 does not cover the general tensor bounds. The theorem does not yield
a finite algorithm for a specific tensor's height loss beyond the stated
inequality, and no proof is given that this comparison is necessary for any
computational model.

### 4.3 Does a cellular automaton or computational model need adelic machinery?

Honest answer: **no plausible Boolean CA model requires it**. The calibration
CA rules (90, 102, 170) are linear over GF(2); their graph tensors have exact
0/1 rational amplitudes and finite support, and their normal forms are
computed by exact finite linear algebra / Laurent polynomials. A Boolean CA
provides neither an archimedean norm nor a family of p-adic valuations nor a
two-error approximation `Y=Z+G+L` with dyadic denominator and divisibility
bits. Applying `soft_{W(S)}`, heights, or adelic laws to a Boolean CA would
introduce arbitrary embeddings/height choices not present in the model.

Polynomial/Laurent formalisms *do* apply to additive CA: represent the state as
`A(x)∈GF(2)[x]/(x^N-1)`; Rules 90/102/170 act by multiplication with Laurent
polynomials `x+x^{-1}`, `1+x`, `x`; in characteristic two, Frobenius powers
factor `(S^{-1}+S)^{2^k}=S^{-2^k}+S^{2^k}`. This explains the `t=2^k`
normal-form factorization and the output-shift equivalence between Rules 90 and
102 (`Rule 90^t = S^t Rule 102^t` for `N=3t`, `t=2^k`). This is exact algebra
over GF(2), not arithmetic tensor geometry. If a mixed approximation model
were desired, it would have to be built explicitly from integer-arithmetic
circuits with dyadic error and divisibility, not inferred from a Boolean CA.

---

## 5. Invariant inventory and proof-gap register

The machine-readable inventory is in `data/results.json`
(`invariant_inventory`, 12 entries; `proof_gap_register`, 12 entries). Summary
table:

| invariant / price | object | monotonicity/additivity | main limitation |
|---|---|---|---|
| restriction preorder / asymptotic restriction | `S <= (⊗ local maps)T`; `S \lesssim T` via powers | preorder; monotone prices | strict price inequality needs all spectral points; not a protocol |
| exact rank `R(T)` | min rank-1 terms | monotone, submultiplicative; `R(M_2)=7` | NP-hard; not asymptotic rank; `R_2=7>2^ω` |
| border rank | Zariski closure rank | monotone; closedness lemma | not exact rank; field/algebraic-closure hypotheses |
| asymptotic rank | `lim R(T^{⊗n})^{1/n}` | multiplicative in limit | unknown in general; `ω=9/4` conditional |
| flattening rank spectral point | rank across fixed cut | normalized, monotone, multiplicative, additive (checked) | one cut weak; average log ranks not additive |
| matroid connectivity / entropy | `λ_M(U)=dim proj_U+dim proj_V-k` | exact 0/1 flattening log-rank; submodular | GF(2) support vs C/Q amplitudes; block ranks miss `g` |
| Euclidean mean-width price | `H(Δ_S(q))=W(S)log q` | additive, restriction-monotone, homogeneous; `W` half perimeter in plane | general `T` only `W(S)log F_S(T)` with `F_S` unspecified |
| incremental copying bound | `H(T')<=H(T)+(δ(I∪z)-δ(I))log q` | submodular `δ` on intersecting sets | upper bound only; not protocol |
| support / quantum / slice / subrank | Strassen support functionals, CVZ quantum functionals, slice rank, asymptotic subrank | spectral points over C (quantum); bounds | no exact general computation; no metric flat law known |
| tripod functional / `D_*` | `D(a)>=D_*(a)`, contact `8/3` at unit arms | homogeneous; `D_*<` Euclidean `W` | contact conditional on `ω_F<9/4` contradiction; pairwise distances don't select tripod |
| arithmetic two-error functional | planar spectral functionals + dyadic/divisibility error | monotone, multiplicative; two-error bound | only products of shared labels/wire sums; no arbitrary tensor; mixed error model |
| adelic comparison | `H`, local `P_λ`, laws over places, height | `P_λ<=H`; sum losses `<=λ h_∞` | algebraic-integer tensors; formalization gap; no CA model |
| graph tensors / cut-integral | product of wires; Gaussian cut integral | graph tensor Euclidean price = edge sum | naive cut integral fails direct-sum additivity |

**Proof-gap register (short form; full details in results):**
G1 `F_S` nonconstructive for general tensors; G2 naive cut-integral formula
refuted by square direct sum; G3 tripod contact `8/3` conditional on
`ω_F<9/4` proof-by-contradiction; G4 lower bound `D>=D_*` alone weakens rank
bound (needs `D<=8/3` contact); G5 Euclidean `3` vs tripod `8/3` geometry
separation; G6 arithmetic two-error model absent for Boolean CA; G7 adelic
formalization gaps (Lean 382/385 do not cover general tensor/Hodge bounds);
G8 Lean 379 finite chart vs infinite-dimensional unformalized and human-check
caveat; G9 Euclidean price equals cut-rank/distance function on EPR/GHZ normal
forms (negative control); G10 little CW wire-upper-bound comparison inequality threshold `d=25` (actual tensor-price threshold open); G11
stabilizer/tripod price algebraically determined by `(s_i,g)`; G12 no bridge
from static prices to causal/operational decisions beyond MPO/causal-state
baselines.

---

## 6. Prioritized open-problem map

Full machine-readable entries (exact definitions, why difficult, progress
criterion, first decisive experiment) are in `data/results.json`
(`open_problems`, 18 entries P1–P18). The prioritization, emphasizing
extending tensor geometry itself over finite catalogues/definitions:

- **P1 (highest): Constructive/computable spectral points on a finite
  placement.** Compute or construct `F_S(T)` on non-diagonal tensors; all
  explicit points are flattenings/support/quantum special case. Progress:
  explicit formula/algorithm on a nontrivial small family or a lower-bound
  no-go. First experiment: screen small 4×4×4 rational/support tensors and
  compare all explicit points; try extension/star theorem on 2×2×2.
- **P2: Unconditional tripod contact `D(1,1,1)=8/3` and `ω_F>=9/4`.**
  Determine whether contact can be proved outside the `ω_F<9/4` contradiction
  or is equivalent to the unverified lower bound; characterize homogeneous
  metric tripod spectral spaces.
- **P3: Generalize tripod principle to general metric graphs/networks.**
  Proved inequality for a 4-valent star/cycle or no-go beyond Euclidean mean
  width; first decoder chain on k-leg stars.
- **P4: Inverse problem — reconstruct point geometry from spectral prices.**
  Does `δ(V)` for all subsets determine the distance matrix/configuration?
  Test 4/5-point mean-width collisions; small rational exact search.
- **P5: Characterize tensors with geometric (wire/cut) Euclidean price.**
  Beyond graph tensors/stabilizer normal forms; find non-graph tensor with same
  cut/edge data but different Euclidean price.
- **P6: Port bundling and free frame transformations.** Exact frame-group
  taxonomy and invariant/no-go; all set partitions of 6 legs for calibration
  pair, price separation under local GL/dihedral/all permutations.
- **P7: Quantitative Hilbert-extension concentration rates.** Explicit
  `N(ε,T,S)`/variance bounds for congruent-placement prices.
- **P8: Which computational models realize arithmetic two-error model?**
  Encode integer-arithmetic/circuit tensors into `Y=Z+G+L`; else no-go.
- **P9: Exact threshold/asymptotics of cut-rank vs mean-width separation.**
  Exact `P(U)` lower bound beyond the ordinary-sum upper bound; determine the
  actual tensor-price separation threshold (open for `2<=d<=24`, including
  `d=3`; `d=25` is only the wire-upper-bound comparison inequality threshold)
  and the sharp minimal `d` for the strongest separating functional.
- **P10: Classify homogeneous CAT(0) spectral spaces.** Euclidean cones,
  trees, products; can branching/spheres occur? Finite metric-space embedding
  obstructions.
- **P11: Quantum/support functionals vs Euclidean mean width.** Evaluate on
  shared labels/triangles; relation on graph tensors.
- **P12: Graph-tensor asymptotic rank from geometric prices.** Relate edge
  sums to MaxCut/conic bounds; small graph tensors `K_4,C_4`, trees.
- **P13: Non-Euclidean metric embeddings and CAT(0)/four-point obstructions**
  from explicit finite tensor families; smallest Euclidean-vs-tripod witness.
- **P14: Exact/border/asymptotic rank separations via geometric invariants**
  beyond `M_2`; small graph/stabilizer tensors with known ranks.
- **P15: Gaussian cut integral — failure and additivity repairs.** Quantify
  `|J(T)-H(T)|` and identify classes where `J` is spectral.
- **P16: Operational/decision interpretation of static price obstructions.**
  Prove a concrete task/advantage or a no-go against MPO/causal-state/linear
  observability baselines.
- **P17: Are adelic/mixed-approximation invariants ever needed for finite
  GF(2)/Boolean computation?** No-go or faithful encoding; test lifted small
  GF(2) graph tensors.
- **P18: Leg-order/grouping gauge — exact invariance class of Euclidean
  price.** Normal form under zero-distance identification/local isometries;
  counterexample under nonlocal leg permutations.

Ranking rationale: P1–P3 target the missing constructive/geometric
foundations of asymptotic-spectrum prices and the conditional tripod theorem;
P4–P7 target the core Round-16 goals (inverse problem, network geometry, frame
dependence, quantitative Hilbert); P8–P12 bridge to arithmetic/computational
models and graph tensors; P13–P18 are further separations, invariants,
operational interpretation and gauge questions. Finite catalogues and
definitional restatements are explicitly not prioritized.

---

## 7. Exact supporting checks implemented in `core.py`

All checks are exact and deterministic; see `data/results.json` `checks` for 31
named items (0 failures at commit). Highlights:

- **Planar mean width (`planar_mean_width_checks`)**: 5 rational polygons
  (segment, 3-4-5 triangle, square, collinear triple, translated triangle)
  have exact half-perimeter equal to the Cauchy edge-projection integral
  `(1/4)∑ Edges ∫|e·u| dθ`; exact squarefree-radical breakpoint identity for 7
  edge vectors; translation/dilation; monotonicity; intersecting submodularity.
  Exact unit equilateral triangle value `3/2`.
- **Pricing and tripod (`pricing_checks`)**: 256 EPR/GHZ count grids × 4
  rational distance triples verify the Euclidean identity and general
  `p∑e+c g` form; null direction preserves `s` and Euclidean price and shifts
  tripod by `2/3`; `D_*(1,1,1)=8/3`, defect `1/3`; `D_*=sum(a)-h`, decoder
  chain and strict `D_*<` Euclidean leaf width on 3 rational triples;
  homogeneity; `6/(8/3)=9/4`; calibration tripod/Euclidean prices for
  `t=1..6`; rounding thresholds `min_pow2_bits`, `min_diagonal_values`.
- **Tensors/spectral sanity (`tensor_checks`)**: exact Strassen 7-term and
  `diag_4` 4-term reconstructions; party flattening ranks `[4,4,4]`; exact
  cellwise maps `Rule 102 -> <2,2,2>` and `Rule 90 -> 4 diag_4`; flat party
  spectra Gram `2 I_4` (`1/4` normalized each); explicit restrictions
  `EPR_AB⊗EPR_AC -> GHZ` and `GHZ -> EPR_AB`; flattening-rank and price
  monotonicity; spectral-point axioms for flattening rank (normalization,
  restriction monotonicity, tensor-product multiplicativity, direct-sum
  additivity).
- **Matroid connectivity (`matroid_flattening_checks`)**: 4 binary codes
  (including graph code `[I|F]`), 60 unordered cuts; exact `Q` flattening rank
  equals `2^{dim proj_U + dim proj_V - k}`.
- **Arithmetic/adelic (`arithmetic_checks`)**: unit triangle `W=3/2`; little
  CW `U(d)` and `diag_d` cut ranks `=d` for `d=3,4,5,25`; explicit
  `3(d-1)`-term decomposition for `d=2..5`; exact `d=25` wire-upper-bound comparison inequality threshold for
  `27(d-1)^2<d^3`; formal product formula coefficients sum to zero on 5
  rationals; local `diag(1,p^m)` loss identity for 3 examples.

These are supporting algebraic checks; they do not establish source theorem
validity, asymptotic/unbounded statements, or any new positive discovery.

---

## 8. Limitations, non-claims and next steps

**Limitations.**
- We did not re-prove the Euclidean paper's full Theorems 1.1/1.2/5.3,
  especially the spectral-flats construction, CAT(0) crossing argument and
  infinite-dimensional concentration; those are reconstructed from the
  fetched source text and Lean scopes.
- We did not verify the Nov 24 `ω_F>=9/4`/contact lower bound independently;
  `9/4`-specific numbers are conditional. Exact `R(M_2)=7` uses the cited
  Winograd lower bound (we verify the explicit 7-term upper decomposition and
  flattening lower bound 4 locally).
- Arithmetic/adelic theorems are reconstructed from paper source; their
  general tensor/Hodge formalization is explicitly unformalized in Lean
  382/385.
- No Boolean CA or causal/operational application of adelic/two-error
  machinery is established; the CA calibration is exact GF(2) and uses neither
  archimedean nor p-adic approximation.
- Source theorem numbering is cited via source labels and `sources.md`; A2
  owns the final primary-source version/theorem-number audit.

**Non-claims.** This lane asserts no new positive theorem/discovery, no new
matrix multiplication algorithm, no `ω=9/4` proof, no causal CA runtime bound,
no physical/quantum/SR/agency/biological/completed-theory claim, no price for
arbitrary nonlinear tensors from wire pictures, and no adelic requirement for
Boolean CA.

**Stage-B handoff.** P1–P3 are the highest-leverage mathematical targets for
Stage B `invariants`/`euclidean-chart`; P4/P6/P18 feed the inverse-problem and
frame lanes (`inverse`, `frames`); P5/P9/P12/P14/P15 are candidate
separations/invariants for `separations`/`invariants`; P8/P17 connect to
`arithmetic_geom` and `ca_lab`; P16 is the operational-baseline question that
must be answered before claiming any causal advantage (compare exact minimal
contiguous MPO bond dimensions, causal-state quotient, linear observability
rank, query caching).

---

## 9. Reproduction

From repository root:

```bash
python3 -m experiments.round16_tensor_foundations.run_all
python3 -m pytest -q tests/test_round16_tensor_foundations.py
python3 tools/verify_manifests.py
```

`run_all` writes deterministic `data/results.json` and `manifest.json`
(SHA-256 hashes of all owned files). Expected: 31 checks, 0 failures; tests
green; manifest hashes verify. No floating point, randomness, wall clock or
sibling-lane imports.
